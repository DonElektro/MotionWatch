/* MoveEye – Fernbedienung und Alarm-Empfänger für den Flipper Zero (offizielle Firmware 1.5.1, API 88.x).
 *
 * Paket 1 (Besitzer 12.12.2026): Verbindung nur, solange die App offen ist. Bluetooth über das Serial-Profil der
 * Firmware (dasselbe wie für die Flipper-Handy-App, Dienst 8fe5b3d5-2e7f-4a98-2a48-7acc60fe0000): der Pi verbindet
 * sich als Zentrale, schreibt Zeilen auf RX (…fe62…) und bekommt Zeilen als Indication auf TX (…fe61…).
 * Beim Beenden wird das Standard-Profil wiederhergestellt (wie die App «Remote» / hid_ble).
 *
 * Paket 2 (Besitzer 13.12.2026, App 0.2.0): Funk-Klingeln 433 / 868 MHz anlernen (MoveEye oder Menü «Funk-Klingeln») und
 * läuten (Alarm von MoveEye, Testknopf, Menü) – nur feste Codes, nur über die Firmware-API (me_rf.c, Region gilt).
 *
 * Aufbau: me_proto.c (Zeilen, ohne Firmware), me_ui.c (Zeichnen), me_rf.c (Sub-GHz), diese Datei (Bluetooth, Tasten,
 * Vibration).
 * Protokoll: flipper/PROTOKOLL.md
 */
#include <furi.h>
#include <furi_hal_bt.h>
#include <gui/gui.h>
#include <gui/view_port.h>
#include <input/input.h>
#include <notification/notification_messages.h>
#include <bt/bt_service/bt.h>
#include <profiles/serial_profile.h>
#include <storage/storage.h>

#include "me_proto.h"
#include "me_ui.h"
#include "me_rf.h"

#define TAG "MoveEye"

/* eigene Kopplungen, damit die Kopplung mit dem Handy (Flipper-App) erhalten bleibt – wie hid_ble */
#define ME_BT_KEYS_NAME ".moveeye.keys"
#define ME_RX_PUFFER    1024 /* Bytes zwischen Bluetooth-Faden und App */
#define ME_HINWEIS_MS   1200
#define ME_KOPF_MS      250 /* so lange leuchtet der gedrückte Pfeil */
#define ME_RSSI_MS      2000
#define ME_RF_Q         8 /* so viele «läuten» warten höchstens */

typedef enum {
    MeEvTaste,
    MeEvDaten, /* Bytes im Empfangspuffer */
    MeEvStatus, /* Bluetooth-Zustand geändert */
    MeEvRfTreffer, /* beim Anlernen einen Code gehört */
} MeEvArt;

typedef struct {
    MeEvArt art;
    InputEvent taste;
    BtStatus status;
} MeEv;

typedef struct {
    FuriMutex* mutex; /* schützt daten + ui (Zeichnen läuft im GUI-Faden) */
    FuriMessageQueue* queue;
    FuriStreamBuffer* rx;
    FuriSemaphore* tx_frei; /* nächste Indication erst nach der Bestätigung der vorigen */
    ViewPort* view_port;
    Gui* gui;
    NotificationApp* notifications;
    Bt* bt;
    FuriHalBleProfileBase* profil;

    MeDaten daten;
    MeUi ui;
    MePuffer puffer;
    bool verbunden;
    bool gehoert; /* seit dem Verbinden etwas von MoveEye gehört (sonst HI nochmals, 0.1.1) */
    bool war_verbunden; /* für «Verbindung verloren» (nicht beim Start vibrieren) */
    bool getrennt_weg; /* Fenster «Keine Verbindung» mit Zurück geschlossen */
    uint32_t t_rx; /* Tick der letzten empfangenen Zeile */
    uint32_t t_st; /* Tick der letzten ST-Zeile */
    uint32_t t_ping;
    uint32_t t_alarm;
    uint32_t t_hinweis;
    uint32_t t_kopf;
    uint32_t t_rssi;
    bool stumm_gewarnt; /* «keine Daten mehr» schon gemeldet */
    char hinweis[24];

    /* Funk-Klingeln (Paket 2) */
    MeRf* rf;
    MeKlingeln kl;
    char lern_name[ME_RF_NAME_LEN];
    bool lern_pi; /* von MoveEye gestartet (Ergebnis geht sowieso an MoveEye, wenn verbunden) */
    uint32_t t_lern;
    char rf_detail[ME_RF_PROTO_LEN];
    char rf_q[ME_RF_Q][ME_RF_ID_LEN]; /* warten aufs Läuten (der Reihe nach) */
    uint8_t rf_q_n;
} MeApp;

/* ---------------------------------------------------------------- Vibration */

/* Alarm: dreimal kräftig, Licht an, rote LED – soll den Schlafenden wecken */
static const NotificationSequence me_seq_alarm = {
    &message_display_backlight_on,
    &message_red_255,
    &message_vibro_on,
    &message_delay_500,
    &message_vibro_off,
    &message_delay_250,
    &message_vibro_on,
    &message_delay_500,
    &message_vibro_off,
    &message_delay_250,
    &message_vibro_on,
    &message_delay_500,
    &message_vibro_off,
    &message_red_0,
    NULL,
};

static uint32_t me_ms(uint32_t seit_tick) {
    return (furi_get_tick() - seit_tick) * 1000 / furi_kernel_get_tick_frequency();
}

/* ---------------------------------------------------------------- Bluetooth */

/* läuft im Bluetooth-Faden (Mutex der Firmware gehalten): nur kopieren, nichts zurückrufen */
static uint16_t me_serial_cb(SerialServiceEvent ev, void* ctx) {
    MeApp* app = ctx;
    if(ev.event == SerialServiceEventTypeDataReceived) {
        size_t n = furi_stream_buffer_send(app->rx, ev.data.buffer, ev.data.size, 0);
        if(n < ev.data.size) FURI_LOG_W(TAG, "Empfangspuffer voll, %u Byte verloren", (unsigned)(ev.data.size - n));
        MeEv e = {.art = MeEvDaten};
        furi_message_queue_put(app->queue, &e, 0);
    } else if(ev.event == SerialServiceEventTypeDataSent) {
        furi_semaphore_release(app->tx_frei);
    }
    return (uint16_t)furi_stream_buffer_spaces_available(app->rx);
}

static void me_status_cb(BtStatus status, void* ctx) {
    MeApp* app = ctx;
    if(status == BtStatusConnected && app->profil) {
        /* Die Firmware öffnet beim Verbinden eine RPC-Sitzung (für die Handy-App) und hängt sie an den Serial-Dienst.
         * Solange MoveEye offen ist, gehören die Zeilen dieser App: Rückruf übernehmen. Beim Trennen räumt die
         * Firmware ihre Sitzung selbst auf. */
        ble_profile_serial_set_event_callback(app->profil, ME_RX_PUFFER, me_serial_cb, app);
    }
    MeEv e = {.art = MeEvStatus, .status = status};
    furi_message_queue_put(app->queue, &e, 0);
}

static bool me_senden(MeApp* app, const char* zeile, size_t n) {
    if(!n || !app->verbunden || !app->profil) return false;
    /* vorige Indication abwarten (höchstens 400 ms), dann trotzdem senden */
    furi_semaphore_acquire(app->tx_frei, furi_ms_to_ticks(400));
    bool ok = ble_profile_serial_tx(app->profil, (uint8_t*)zeile, (uint16_t)n);
    if(!ok) {
        furi_semaphore_release(app->tx_frei);
        FURI_LOG_W(TAG, "Senden fehlgeschlagen: %.*s", (int)(n ? n - 1 : 0), zeile);
    }
    return ok;
}

#define SENDE(app, baue, ...)                                   \
    do {                                                        \
        char _z[ME_LINE_MAX + 2];                               \
        size_t _n = baue(_z, sizeof(_z), ##__VA_ARGS__);        \
        if(!me_senden((app), _z, _n)) me_hinweis_ohne((app));   \
    } while(0)

static void me_hinweis(MeApp* app, const char* text) {
    strlcpy(app->hinweis, text, sizeof(app->hinweis));
    app->ui.hinweis = app->hinweis;
    app->t_hinweis = furi_get_tick();
}

static void me_hinweis_ohne(MeApp* app) {
    if(!app->verbunden) me_hinweis(app, "Keine Verbindung");
}

static void me_neu_verbinden(MeApp* app) {
    bt_disconnect(app->bt);
    furi_delay_ms(200);
    furi_hal_bt_start_advertising();
    app->getrennt_weg = false;
}

/* ---------------------------------------------------------------- Funk-Klingeln */

static void me_rf_treffer_cb(void* ctx) {
    MeApp* app = ctx;
    MeEv e = {.art = MeEvRfTreffer};
    furi_message_queue_put(app->queue, &e, 0);
}

static void me_rf_liste_senden(MeApp* app) {
    char z[ME_LINE_MAX + 2];
    for(uint8_t i = 0; i < app->kl.n; i++) me_senden(app, z, me_baue_rf_kl(z, sizeof(z), &app->kl.k[i]));
    me_senden(app, z, me_baue_rf_end(z, sizeof(z), app->kl.n));
}

static void me_rf_fehler_senden(MeApp* app, MeRfErr e, const char* detail) {
    char z[ME_LINE_MAX + 2];
    me_senden(app, z, me_baue_rf_err(z, sizeof(z), e, detail));
}

static void me_lernen_start(MeApp* app, const char* name, bool von_pi) {
    if(me_rf_lernt(app->rf)) {
        me_rf_fehler_senden(app, MeRfErrBusy, "-");
        return;
    }
    if(app->kl.n >= ME_RF_MAX) {
        me_rf_fehler_senden(app, MeRfErrVoll, "-");
        app->ui.rf_fehler = MeRfErrVoll;
        app->ui.rf_detail = NULL;
        return;
    }
    if(name && name[0])
        strlcpy(app->lern_name, name, sizeof(app->lern_name));
    else
        me_rf_std_name(&app->kl, app->lern_name, sizeof(app->lern_name));
    if(!me_rf_lernen_start(app->rf, me_rf_treffer_cb, app)) {
        me_rf_fehler_senden(app, MeRfErrBusy, "-");
        return;
    }
    app->lern_pi = von_pi;
    app->t_lern = furi_get_tick();
    app->ui.rf_fehler = MeRfOk;
    app->ui.seite = MeSeiteLernen;
    app->ui.lern_name = app->lern_name;
    app->ui.lern_pi = von_pi;
    app->ui.lern_freq = me_rf_lern_freq(app->rf);
    app->ui.lern_rest_s = ME_RF_LERN_S;
    notification_message(app->notifications, &sequence_blink_start_cyan);
    char z[ME_LINE_MAX + 2];
    me_senden(app, z, me_baue_rf_listen(z, sizeof(z), app->ui.lern_freq));
}

/* Anlernen fertig (Treffer gespeichert, Fehler, Zeit um oder abgebrochen): Bildschirm, Vibration, Meldung an MoveEye */
static void me_lernen_ende(MeApp* app, MeRfErr e, const MeKlingel* neu) {
    notification_message(app->notifications, &sequence_blink_stop);
    app->ui.seite = MeSeiteKlingeln;
    char z[ME_LINE_MAX + 2];
    if(e == MeRfOk && neu) {
        me_senden(app, z, me_baue_rf_learned(z, sizeof(z), neu));
        int i = me_rf_finden(&app->kl, neu->id);
        app->ui.kl_pos = i >= 0 ? (uint8_t)i : 0;
        char h[24] = "Gelernt: ";
        strlcat(h, neu->name, sizeof(h));
        me_hinweis(app, h);
        notification_message(app->notifications, &sequence_success);
    } else {
        me_rf_fehler_senden(app, e, app->rf_detail[0] ? app->rf_detail : "-");
        if(e != MeRfErrStop) {
            app->ui.rf_fehler = e;
            app->ui.rf_detail = app->rf_detail[0] ? app->rf_detail : NULL;
            notification_message(app->notifications, &sequence_error);
        }
    }
    app->lern_pi = false;
}

static void me_lernen_abbrechen(MeApp* app, MeRfErr grund) {
    if(!me_rf_lernt(app->rf)) return;
    me_rf_lernen_stop(app->rf);
    app->rf_detail[0] = 0;
    me_lernen_ende(app, grund, NULL);
}

static void me_rf_treffer(MeApp* app) {
    if(!me_rf_lernt(app->rf)) return;
    MeKlingel neu;
    memset(&neu, 0, sizeof(neu));
    MeRfErr e = me_rf_treffer_speichern(app->rf, &app->kl, app->lern_name, &neu, app->rf_detail, sizeof(app->rf_detail));
    me_lernen_ende(app, e, &neu);
}

/* «läuten» einreihen (MoveEye oder Menü); gesendet wird im Takt der App */
static bool me_rf_einreihen(MeApp* app, const char* id) {
    if(me_rf_finden(&app->kl, id) < 0) {
        me_rf_fehler_senden(app, MeRfErrUnbekannt, id);
        return false;
    }
    if(app->rf_q_n >= ME_RF_Q) {
        me_rf_fehler_senden(app, MeRfErrBusy, id);
        return false;
    }
    strlcpy(app->rf_q[app->rf_q_n++], id, ME_RF_ID_LEN);
    return true;
}

static void me_rf_befehl(MeApp* app) {
    const MeRfBefehl* b = &app->daten.rf;
    switch(b->art) {
    case MeRfLearn: me_lernen_start(app, b->name, true); break;
    case MeRfStop: me_lernen_abbrechen(app, MeRfErrStop); break;
    case MeRfSend: me_rf_einreihen(app, b->id); break;
    case MeRfDel:
        if(me_rf_finden(&app->kl, b->id) < 0) {
            me_rf_fehler_senden(app, MeRfErrUnbekannt, b->id);
            break;
        }
        me_rf_loeschen(app->rf, b->id);
        me_rf_weg(&app->kl, b->id);
        if(app->ui.kl_pos > app->kl.n) app->ui.kl_pos = app->kl.n;
        me_rf_liste_senden(app);
        break;
    case MeRfName:
        if(!me_rf_umbenennen(&app->kl, b->id, b->name)) {
            me_rf_fehler_senden(app, MeRfErrUnbekannt, b->id);
            break;
        }
        {
            int i = me_rf_finden(&app->kl, b->id);
            if(i >= 0 && !me_rf_name_speichern(app->rf, b->id, app->kl.k[i].name))
                me_rf_fehler_senden(app, MeRfErrSd, b->id);
        }
        me_rf_liste_senden(app);
        break;
    case MeRfList: me_rf_liste_senden(app); break;
    default: break;
    }
}

/* ---------------------------------------------------------------- Zeilen vom Pi */

static void me_zeile(MeApp* app, const char* z, size_t n) {
    MeZeile art = me_zeile_lesen(&app->daten, z, n);
    app->t_rx = furi_get_tick();
    app->gehoert = true;
    app->stumm_gewarnt = false;
    switch(art) {
    case MeZeileST:
        app->t_st = app->t_rx;
        break;
    case MeZeileAL: {
        /* sofort bestätigen, dann wecken */
        char ok[ME_LINE_MAX + 2];
        size_t k = me_baue_ok(ok, sizeof(ok), app->daten.al.id);
        me_senden(app, ok, k);
        app->t_st = app->t_rx; /* «vor …» der letzten Meldung zählt ab jetzt */
        app->ui.alarm_offen = true;
        app->t_alarm = app->t_rx;
        notification_message(app->notifications, &me_seq_alarm);
        break;
    }
    case MeZeilePING: {
        char p[8];
        me_senden(app, p, me_baue_pong(p, sizeof(p)));
        break;
    }
    case MeZeileDIRS:
        if(app->ui.ziel_pos >= app->daten.dirs_n) app->ui.ziel_pos = 0;
        break;
    case MeZeileRF:
        me_rf_befehl(app);
        break;
    default:
        break;
    }
}

static void me_empfangen(MeApp* app) {
    uint8_t stueck[64];
    char zeile[ME_LINE_MAX + 2];
    size_t n;
    while((n = furi_stream_buffer_receive(app->rx, stueck, sizeof(stueck), 0)) > 0) {
        size_t off = 0;
        while(off < n) {
            off += me_puffer_feed(&app->puffer, stueck + off, n - off);
            int l;
            while((l = me_puffer_zeile(&app->puffer, zeile, sizeof(zeile))) >= 0) me_zeile(app, zeile, (size_t)l);
        }
    }
    /* Gegenstelle darf wieder voll senden (Flusskontrolle des Serial-Dienstes) */
    if(app->verbunden && app->profil) ble_profile_serial_notify_buffer_is_empty(app->profil);
}

static void me_status(MeApp* app, BtStatus s) {
    bool jetzt = (s == BtStatusConnected);
    if(jetzt && !app->verbunden) {
        app->verbunden = true;
        app->war_verbunden = true;
        app->getrennt_weg = false;
        app->gehoert = false;
        me_puffer_init(&app->puffer);
        furi_semaphore_release(app->tx_frei);
        app->t_rx = app->t_ping = furi_get_tick();
        notification_message(app->notifications, &sequence_single_vibro);
        char z[ME_LINE_MAX + 2];
        me_senden(app, z, me_baue_hi(z, sizeof(z)));
        me_senden(app, z, me_baue_get(z, sizeof(z)));
        me_hinweis(app, "Verbunden");
    } else if(!jetzt && app->verbunden) {
        app->verbunden = false;
        furi_semaphore_release(app->tx_frei);
        if(app->war_verbunden) notification_message(app->notifications, &sequence_double_vibro);
        /* bei ausgeschaltetem Bluetooth wieder sichtbar werden (die Firmware wirbt sonst nur, wenn es an ist) */
        if(s == BtStatusOff) furi_hal_bt_start_advertising();
    }
}

/* ---------------------------------------------------------------- Tasten */

static void me_taste_cb(InputEvent* ev, void* ctx) {
    MeApp* app = ctx;
    MeEv e = {.art = MeEvTaste, .taste = *ev};
    furi_message_queue_put(app->queue, &e, FuriWaitForever);
}

static void me_zeichnen_cb(Canvas* canvas, void* ctx) {
    MeApp* app = ctx;
    furi_mutex_acquire(app->mutex, FuriWaitForever);
    me_ui_draw(canvas, &app->ui);
    furi_mutex_release(app->mutex);
}

/* Gibt false zurück, wenn die App enden soll */
static bool me_taste(MeApp* app, const InputEvent* ev) {
    MeUi* ui = &app->ui;
    bool kurz = ev->type == InputTypeShort;
    bool druck = ev->type == InputTypePress || ev->type == InputTypeRepeat;

    if(ev->type == InputTypeLong && ev->key == InputKeyBack) return false; /* lange Zurück = Ende, überall */

    /* Alarm-Fenster: OK oder Zurück = gesehen */
    if(ui->alarm_offen) {
        if(kurz && (ev->key == InputKeyOk || ev->key == InputKeyBack)) {
            ui->alarm_offen = false;
            notification_message(app->notifications, &sequence_reset_red);
        }
        return true;
    }
    /* Meldung der Funk-Klingeln (z. B. Rolling-Code) */
    if(ui->rf_fehler != MeRfOk) {
        if(kurz && (ev->key == InputKeyOk || ev->key == InputKeyBack)) ui->rf_fehler = MeRfOk;
        return true;
    }
    /* Anlernen: Zurück = Abbruch */
    if(ui->seite == MeSeiteLernen) {
        if(kurz && ev->key == InputKeyBack) me_lernen_abbrechen(app, MeRfErrStop);
        if(!me_rf_lernt(app->rf)) ui->seite = MeSeiteKlingeln;
        return true;
    }
    /* Fenster «Keine Verbindung» (nicht über den Klingeln: die gehen auch ohne MoveEye) */
    if(ui->getrennt && ui->seite != MeSeiteKlingeln) {
        if(kurz && ev->key == InputKeyOk) {
            me_neu_verbinden(app);
            me_hinweis(app, "Warte ...");
        } else if(kurz && ev->key == InputKeyBack) {
            app->getrennt_weg = true;
        }
        return true;
    }

    switch(ui->seite) {
    case MeSeiteStart:
        if(!kurz) break;
        if(ev->key == InputKeyRight) ui->seite = MeSeiteMehr;
        else if(ev->key == InputKeyOk) ui->seite = MeSeiteMenu;
        else if(ev->key == InputKeyUp) {
            /* Kurztaste (Besitzer 13.12.2026): Pfeil hoch = Klingel 1 laeuten, auch ohne Verbindung zu MoveEye */
            if(app->kl.n == 0)
                me_hinweis(app, "Keine Klingel");
            else if(me_rf_einreihen(app, app->kl.k[0].id))
                me_hinweis(app, "Klingel 1: laeutet");
        } else if(ev->key == InputKeyBack) return false;
        break;
    case MeSeiteMehr:
        if(!kurz) break;
        if(ev->key == InputKeyLeft || ev->key == InputKeyBack) ui->seite = MeSeiteStart;
        else if(ev->key == InputKeyOk) ui->seite = MeSeiteMenu;
        break;
    case MeSeiteMenu:
        if(druck && ev->key == InputKeyUp) ui->menu_pos = (ui->menu_pos + MeMenuAnzahl - 1) % MeMenuAnzahl;
        else if(druck && ev->key == InputKeyDown) ui->menu_pos = (ui->menu_pos + 1) % MeMenuAnzahl;
        else if(kurz && ev->key == InputKeyBack) ui->seite = MeSeiteStart;
        else if(kurz && (ev->key == InputKeyOk || ev->key == InputKeyRight)) {
            switch(ui->menu_pos) {
            case MeMenuModus:
                ui->modus_pos = (app->daten.st.gueltig && app->daten.st.modus != MeModusUnbekannt) ?
                                    (uint8_t)(app->daten.st.modus - MeModusAus) :
                                    0;
                ui->seite = MeSeiteModus;
                break;
            case MeMenuLicht:
                if(ev->key != InputKeyOk) break;
                SENDE(app, me_baue_licht);
                if(app->verbunden) me_hinweis(app, "Licht: gesendet");
                break;
            case MeMenuGaeste:
                if(ev->key != InputKeyOk) break;
                SENDE(app, me_baue_gaeste);
                if(app->verbunden) me_hinweis(app, "Gaeste: gesendet");
                break;
            case MeMenuKopf: ui->seite = MeSeiteKopf; break;
            case MeMenuZiel:
                ui->seite = MeSeiteZiele;
                if(!app->daten.dirs_n && app->verbunden) {
                    char z[8];
                    me_senden(app, z, me_baue_get(z, sizeof(z)));
                }
                break;
            case MeMenuKlingeln:
                ui->seite = MeSeiteKlingeln;
                if(ui->kl_pos > app->kl.n) ui->kl_pos = 0;
                break;
            case MeMenuInfo: ui->seite = MeSeiteInfo; break;
            default: break;
            }
        }
        break;
    case MeSeiteKlingeln: {
        uint8_t n = app->kl.n + 1; /* + «Neu anlernen» */
        if(druck && ev->key == InputKeyUp) ui->kl_pos = (ui->kl_pos + n - 1) % n;
        else if(druck && ev->key == InputKeyDown) ui->kl_pos = (ui->kl_pos + 1) % n;
        else if(kurz && ev->key == InputKeyBack) ui->seite = MeSeiteMenu;
        else if(kurz && ev->key == InputKeyOk) {
            if(ui->kl_pos >= app->kl.n)
                me_lernen_start(app, NULL, false);
            else if(me_rf_einreihen(app, app->kl.k[ui->kl_pos].id))
                me_hinweis(app, "Klingel: laeutet");
        }
        break;
    }
    case MeSeiteModus:
        if(druck && ev->key == InputKeyUp) ui->modus_pos = (ui->modus_pos + 2) % 3;
        else if(druck && ev->key == InputKeyDown) ui->modus_pos = (ui->modus_pos + 1) % 3;
        else if(kurz && ev->key == InputKeyBack) ui->seite = MeSeiteMenu;
        else if(kurz && ev->key == InputKeyOk) {
            SENDE(app, me_baue_mode, (MeModus)(MeModusAus + ui->modus_pos));
            if(app->verbunden) me_hinweis(app, "Modus: gesendet");
            ui->seite = MeSeiteMenu;
        }
        break;
    case MeSeiteKopf: {
        /* ein Druck = ein Schritt, Halten = weitere Schritte (Wiederholung der Taste) */
        int dx = 0, dy = 0;
        if(ev->key == InputKeyLeft) dx = -1;
        else if(ev->key == InputKeyRight) dx = 1;
        else if(ev->key == InputKeyUp) dy = 1; /* Protokoll: dy 1 = hoch */
        else if(ev->key == InputKeyDown) dy = -1;
        if(druck && (dx || dy)) {
            SENDE(app, me_baue_kopf, dx, dy);
            ui->kopf_dx = (int8_t)dx;
            ui->kopf_dy = (int8_t)-dy; /* Anzeige: oben = negativ */
            app->t_kopf = furi_get_tick();
        } else if(kurz && ev->key == InputKeyOk) {
            ui->seite = MeSeiteZiele;
        } else if(kurz && ev->key == InputKeyBack) {
            ui->seite = MeSeiteMenu;
        }
        break;
    }
    case MeSeiteZiele:
        if(app->daten.dirs_n) {
            if(druck && ev->key == InputKeyUp)
                ui->ziel_pos = (ui->ziel_pos + app->daten.dirs_n - 1) % app->daten.dirs_n;
            else if(druck && ev->key == InputKeyDown)
                ui->ziel_pos = (ui->ziel_pos + 1) % app->daten.dirs_n;
            else if(kurz && ev->key == InputKeyOk) {
                SENDE(app, me_baue_ziel, app->daten.dirs[ui->ziel_pos]);
                if(app->verbunden) me_hinweis(app, "Kopf: unterwegs");
            }
        }
        if(kurz && ev->key == InputKeyBack) ui->seite = MeSeiteMenu;
        break;
    case MeSeiteInfo:
        if(kurz && (ev->key == InputKeyBack || ev->key == InputKeyOk)) ui->seite = MeSeiteMenu;
        break;
    default: ui->seite = MeSeiteStart; break;
    }
    return true;
}

/* ---------------------------------------------------------------- Takt (Zeiten, Ping, Anzeige) */

static void me_takt(MeApp* app) {
    MeUi* ui = &app->ui;
    uint32_t frist_ms = (uint32_t)app->daten.cf_status_s * 3000;
    if(frist_ms < 10000) frist_ms = 10000;

    if(app->verbunden) {
        uint32_t still = me_ms(app->t_rx);
        /* nichts gehört: nachfragen (höchstens alle status_s) */
        if(still > (uint32_t)app->daten.cf_status_s * 1000 && me_ms(app->t_ping) > (uint32_t)app->daten.cf_status_s * 1000) {
            char z[ME_LINE_MAX + 2];
            if(!app->gehoert) {
                /* der erste Gruss kann verloren gehen (MoveEye hört erst nach dem Einrichten zu): nochmals (0.1.1) */
                me_senden(app, z, me_baue_hi(z, sizeof(z)));
                me_senden(app, z, me_baue_get(z, sizeof(z)));
            }
            me_senden(app, z, me_baue_ping(z, sizeof(z)));
            app->t_ping = furi_get_tick();
        }
        ui->frisch = still <= frist_ms;
        if(still > 2 * frist_ms && !app->stumm_gewarnt) {
            /* Verbindung steht, aber MoveEye antwortet nicht mehr: wie ein Abbruch behandeln und neu verbinden */
            app->stumm_gewarnt = true;
            FURI_LOG_W(TAG, "keine Daten seit %lu ms: neu verbinden", (unsigned long)still);
            notification_message(app->notifications, &sequence_double_vibro);
            me_neu_verbinden(app);
        }
        if(me_ms(app->t_rssi) > ME_RSSI_MS) {
            float rssi = furi_hal_bt_get_rssi();
            app->t_rssi = furi_get_tick();
            ui->signal = rssi == 0.0f ? -1 : rssi >= -60 ? 4 : rssi >= -70 ? 3 : rssi >= -80 ? 2 : rssi >= -90 ? 1 : 0;
        }
    } else {
        ui->frisch = false;
        ui->signal = 0;
    }
    ui->verbunden = app->verbunden;
    ui->getrennt = !app->verbunden && !app->getrennt_weg;
    ui->seit_st_s = app->daten.st.gueltig || app->daten.st.letzte_vor_s >= 0 ? me_ms(app->t_st) / 1000 : 0;
    ui->alarm_vor_s = me_ms(app->t_alarm) / 1000;
    if(ui->hinweis && me_ms(app->t_hinweis) > ME_HINWEIS_MS) ui->hinweis = NULL;
    /* Anlernen: Frequenz wechseln, Zeit */
    if(me_rf_lernt(app->rf)) {
        me_rf_takt(app->rf);
        ui->lern_freq = me_rf_lern_freq(app->rf);
        uint32_t vorbei = me_ms(app->t_lern) / 1000;
        ui->lern_rest_s = vorbei >= ME_RF_LERN_S ? 0 : (uint16_t)(ME_RF_LERN_S - vorbei);
        if(vorbei >= ME_RF_LERN_S) me_lernen_abbrechen(app, MeRfErrTimeout);
    }
    if((ui->kopf_dx || ui->kopf_dy) && me_ms(app->t_kopf) > ME_KOPF_MS) ui->kopf_dx = ui->kopf_dy = 0;
}

/* ---------------------------------------------------------------- Start / Ende */

static MeApp* me_app_neu(void) {
    MeApp* app = malloc(sizeof(MeApp));
    memset(app, 0, sizeof(MeApp));
    app->mutex = furi_mutex_alloc(FuriMutexTypeNormal);
    app->queue = furi_message_queue_alloc(16, sizeof(MeEv));
    app->rx = furi_stream_buffer_alloc(ME_RX_PUFFER, 1);
    app->tx_frei = furi_semaphore_alloc(1, 1);
    me_daten_init(&app->daten);
    me_puffer_init(&app->puffer);
    app->ui.d = &app->daten;
    app->ui.signal = -1;
    app->ui.seite = MeSeiteStart;
    uint32_t t = furi_get_tick();
    app->t_rx = app->t_st = app->t_ping = app->t_alarm = app->t_hinweis = app->t_kopf = app->t_rssi = t;

    app->view_port = view_port_alloc();
    view_port_draw_callback_set(app->view_port, me_zeichnen_cb, app);
    view_port_input_callback_set(app->view_port, me_taste_cb, app);
    app->gui = furi_record_open(RECORD_GUI);
    gui_add_view_port(app->gui, app->view_port, GuiLayerFullscreen);
    app->notifications = furi_record_open(RECORD_NOTIFICATION);
    app->bt = furi_record_open(RECORD_BT);
    app->rf = me_rf_neu();
    me_rf_laden(app->rf, &app->kl);
    app->ui.kl = &app->kl;
    return app;
}

static void me_app_weg(MeApp* app) {
    me_rf_frei(app->rf);
    gui_remove_view_port(app->gui, app->view_port);
    view_port_free(app->view_port);
    furi_record_close(RECORD_GUI);
    furi_record_close(RECORD_NOTIFICATION);
    furi_record_close(RECORD_BT);
    furi_semaphore_free(app->tx_frei);
    furi_stream_buffer_free(app->rx);
    furi_message_queue_free(app->queue);
    furi_mutex_free(app->mutex);
    free(app);
}

int32_t moveeye_app(void* p) {
    UNUSED(p);
    MeApp* app = me_app_neu();

    /* Bluetooth übernehmen (Ablauf wie hid_ble in der Firmware 1.5.1) */
    bt_disconnect(app->bt);
    furi_delay_ms(200); /* zweiter Kern schreibt die Kopplungen */
    /* löst «/data» im Faden dieser App auf und legt den Ordner an (bt_api.c) */
    bt_keys_storage_set_storage_path(app->bt, APP_DATA_PATH(ME_BT_KEYS_NAME));
    app->profil = bt_profile_start(app->bt, ble_profile_serial, NULL);
    if(!app->profil) {
        FURI_LOG_E(TAG, "Serial-Profil startet nicht");
        bt_keys_storage_set_default_path(app->bt);
        furi_check(bt_profile_restore_default(app->bt));
        me_app_weg(app);
        return 255;
    }
    furi_hal_bt_start_advertising();
    bt_set_status_changed_callback(app->bt, me_status_cb, app);

    bool weiter = true;
    MeEv ev;
    while(weiter) {
        if(furi_message_queue_get(app->queue, &ev, furi_ms_to_ticks(100)) == FuriStatusOk) {
            furi_mutex_acquire(app->mutex, FuriWaitForever);
            if(ev.art == MeEvTaste) weiter = me_taste(app, &ev.taste);
            else if(ev.art == MeEvStatus) me_status(app, ev.status);
            else if(ev.art == MeEvRfTreffer) me_rf_treffer(app);
            /* MeEvDaten: unten */
            furi_mutex_release(app->mutex);
        }
        furi_mutex_acquire(app->mutex, FuriWaitForever);
        if(!furi_stream_buffer_is_empty(app->rx)) me_empfangen(app);
        me_takt(app);
        /* höchstens eine Klingel pro Runde läuten (Senden dauert bis 1 s; die Anzeige wartet so nicht) */
        MeKlingel k;
        bool laeuten = false;
        if(app->rf_q_n && !me_rf_lernt(app->rf)) {
            int i = me_rf_finden(&app->kl, app->rf_q[0]);
            if(i >= 0) {
                k = app->kl.k[i];
                laeuten = true;
            }
            memmove(app->rf_q[0], app->rf_q[1], (size_t)(app->rf_q_n - 1) * ME_RF_ID_LEN);
            app->rf_q_n--;
        }
        furi_mutex_release(app->mutex);
        if(laeuten) {
            MeRfErr e = me_rf_senden(app->rf, &k);
            furi_mutex_acquire(app->mutex, FuriWaitForever);
            char z[ME_LINE_MAX + 2];
            if(e == MeRfOk)
                me_senden(app, z, me_baue_rf_sent(z, sizeof(z), k.id));
            else {
                me_rf_fehler_senden(app, e, k.id);
                me_hinweis(app, me_rf_err_text(e));
            }
            furi_mutex_release(app->mutex);
        }
        view_port_update(app->view_port);
    }

    /* Ende: Standard-Profil zurück (Handy-App geht wieder) */
    bt_set_status_changed_callback(app->bt, NULL, NULL);
    if(app->profil) ble_profile_serial_set_event_callback(app->profil, 0, NULL, NULL);
    bt_disconnect(app->bt);
    furi_delay_ms(200);
    bt_keys_storage_set_default_path(app->bt);
    furi_check(bt_profile_restore_default(app->bt));
    notification_message(app->notifications, &sequence_reset_red);
    me_app_weg(app);
    return 0;
}
