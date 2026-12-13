/* MoveEye für den Flipper Zero – Protokoll (Zeilen lesen / schreiben).
 *
 * Reines C ohne Firmware-Abhängigkeit: dieselbe Datei läuft auf dem Flipper und im gcc-Test
 * (werkzeuge/flipper_app_test.py). Beschreibung des Protokolls: flipper/PROTOKOLL.md.
 */
#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

#ifdef __cplusplus
extern "C" {
#endif

#define ME_APP_VERSION   "0.2.0"
#define ME_LINE_MAX      200 /* höchstens 200 Byte pro Zeile (ohne «\n») */
#define ME_DIRS_MAX      12 /* so viele feste Richtungen merkt sich der Flipper */
#define ME_DIR_LEN       16 /* Länge eines Richtungsnamens (mit Null) */
#define ME_TXT_LEN       40 /* kurze Texte (Wetter, Meldung) */
#define ME_STOER_LEN     48 /* Störungen (Komma-Liste) */
#define ME_UNBEKANNT     (-32768) /* Zahl fehlt («-» oder leer) */

/* Funk-Klingeln (Paket 2, Besitzer 13.12.2026): nur feste Codes, nur über die Firmware (Region-Bänder) */
#define ME_RF_MAX        32 /* so viele Klingeln merkt sich der Flipper */
#define ME_RF_ID_LEN     6 /* «k1» … «k999» (mit Null) */
#define ME_RF_NAME_LEN   16 /* Name einer Klingel (mit Null), nur ASCII */
#define ME_RF_PROTO_LEN  20 /* Name des Protokolls (z. B. «Princeton») */
#define ME_RF_LERN_S     60 /* so lange hört der Flipper beim Anlernen */

/* Standardwerte bis zur ersten Zeile «CF|…» (Besitzer 12.12.2026: Alarm ab Werk unter 2 Sekunden) */
#define ME_CF_STATUS_S_STD 5
#define ME_CF_ALARM_MS_STD 1500

typedef enum {
    MeModusUnbekannt = 0,
    MeModusAus,
    MeModusWach,
    MeModusVoll,
} MeModus;

typedef enum {
    MeArtKeine = 0,
    MeArtTier,
    MeArtMensch,
    MeArtAndere,
} MeArt;

/* Was MoveEye zuletzt gemeldet hat (Zeile ST) */
typedef struct {
    bool gueltig; /* mindestens eine ST-Zeile erhalten */
    MeModus modus;
    char modus_roh[12]; /* falls MoveEye einen neuen Modus schickt */
    int16_t akku; /* % oder ME_UNBEKANNT */
    int8_t laedt; /* 0 / 1, -1 = unbekannt */
    int16_t solar_dw; /* Solar in Zehntel-Watt oder ME_UNBEKANNT */
    int16_t temp_dc; /* Temperatur in Zehntel-°C oder ME_UNBEKANNT */
    int16_t co_ppm; /* ME_UNBEKANNT = kein Sensor */
    char wetter[ME_TXT_LEN]; /* leer = keine Warnung */
    char stoerungen[ME_STOER_LEN]; /* leer = keine */
    int8_t aufn, gaeste, licht; /* 0 / 1, -1 = unbekannt */
    MeArt letzte_art;
    char letzte_richtung[ME_DIR_LEN];
    int32_t letzte_vor_s; /* Sekunden beim Empfang, -1 = unbekannt */
} MeStatus;

/* Alarm (Zeile AL) */
typedef struct {
    char id[16];
    MeArt art;
    char richtung[ME_DIR_LEN];
    char text[ME_TXT_LEN];
} MeAlarm;

/* eine angelernte Klingel (Datei /ext/apps_data/moveeye/klingeln/<id>.sub) */
typedef struct {
    char id[ME_RF_ID_LEN];
    char name[ME_RF_NAME_LEN];
    uint32_t freq; /* Hz */
    char proto[ME_RF_PROTO_LEN];
} MeKlingel;

/* alle Klingeln, nach Nummer sortiert (k1, k2, … k10) */
typedef struct {
    uint8_t n;
    MeKlingel k[ME_RF_MAX];
} MeKlingeln;

/* Befehl vom Pi (Zeile RF|…) */
typedef enum {
    MeRfNichts = 0,
    MeRfLearn, /* RF|LEARN|name   anlernen (Name darf fehlen) */
    MeRfStop, /* RF|STOP         anlernen abbrechen */
    MeRfSend, /* RF|SEND|id      läuten */
    MeRfDel, /* RF|DEL|id       vergessen (Datei weg) */
    MeRfName, /* RF|NAME|id|name umbenennen */
    MeRfList, /* RF|LIST         Liste schicken */
} MeRfArt;

typedef struct {
    MeRfArt art;
    char id[ME_RF_ID_LEN];
    char name[ME_RF_NAME_LEN];
} MeRfBefehl;

/* Ergebnis beim Anlernen / Senden (Wort im Protokoll: RF|ERR|wort|…) */
typedef enum {
    MeRfOk = 0,
    MeRfErrRolling, /* «rolling»  wechselnder Code (KeeLoq …): die offizielle Firmware sendet ihn nicht */
    MeRfErrNoSend, /* «nosend»   fester Code, aber die Firmware kann dieses Protokoll nicht senden */
    MeRfErrRegion, /* «region»   Frequenz in der Region des Flippers nicht erlaubt */
    MeRfErrTimeout, /* «timeout»  nichts gehört */
    MeRfErrUnbekannt, /* «unknown»  keine solche Klingel */
    MeRfErrVoll, /* «full»     schon ME_RF_MAX Klingeln */
    MeRfErrSd, /* «sd»       SD-Karte: lesen / schreiben ging nicht */
    MeRfErrBusy, /* «busy»     Funk gerade belegt (hört schon) */
    MeRfErrTx, /* «tx»       Senden ging nicht */
    MeRfErrStop, /* «stop»     Anlernen abgebrochen */
} MeRfErr;

typedef enum {
    MeZeileUnbekannt = 0, /* leer, kaputt oder ein Befehl, den diese Fassung nicht kennt */
    MeZeileST,
    MeZeileAL,
    MeZeileCF,
    MeZeileDIRS,
    MeZeilePING,
    MeZeilePONG,
    MeZeileOK,
    MeZeileRF, /* Befehl in MeDaten.rf */
} MeZeile;

/* Alles, was der Flipper vom Pi weiss */
typedef struct {
    MeStatus st;
    MeAlarm al; /* letzter Alarm (gültig nach MeZeileAL) */
    char ok_id[16]; /* letzte Antwort «OK|id» vom Pi */
    uint16_t cf_status_s; /* so oft schickt der Pi ST */
    uint16_t cf_alarm_ms; /* so schnell soll ein Alarm da sein */
    uint8_t dirs_n;
    char dirs[ME_DIRS_MAX][ME_DIR_LEN];
    MeRfBefehl rf; /* letzter Befehl RF|… (gültig nach MeZeileRF) */
} MeDaten;

/* Startwerte (Standard-Takt, nichts empfangen) */
void me_daten_init(MeDaten* d);

/* Eine Zeile (ohne «\n», «\r» am Ende wird ignoriert) auswerten. Gibt die Art der Zeile zurück.
 * Die Zeile wird nicht verändert. Zu lange Zeilen (> ME_LINE_MAX) werden verworfen. */
MeZeile me_zeile_lesen(MeDaten* d, const char* zeile, size_t len);

/* Zeilenpuffer: sammelt empfangene Bytes und liefert ganze Zeilen.
 * me_puffer_feed gibt die Anzahl übernommener Bytes zurück (weniger als n = Puffer voll: zuerst die
 * Zeilen abholen, dann den Rest nachschieben); me_puffer_zeile kopiert die nächste
 * ganze Zeile nach «aus» (mit Null, ohne «\n») und gibt ihre Länge zurück, -1 = keine ganze Zeile. */
typedef struct {
    char buf[ME_LINE_MAX * 2 + 2];
    size_t len;
    bool verwerfen; /* aktuelle Zeile war zu lang: bis zum nächsten «\n» wegwerfen */
} MePuffer;

void me_puffer_init(MePuffer* p);
size_t me_puffer_feed(MePuffer* p, const uint8_t* daten, size_t n);
int me_puffer_zeile(MePuffer* p, char* aus, size_t aus_gr);

/* Zeilen an den Pi bauen (mit «\n»). Rückgabe: Länge ohne Null, 0 = passt nicht. */
size_t me_baue_hi(char* aus, size_t gr);
size_t me_baue_mode(char* aus, size_t gr, MeModus m);
size_t me_baue_licht(char* aus, size_t gr);
size_t me_baue_gaeste(char* aus, size_t gr);
size_t me_baue_kopf(char* aus, size_t gr, int dx, int dy);
size_t me_baue_ziel(char* aus, size_t gr, const char* name);
size_t me_baue_get(char* aus, size_t gr);
size_t me_baue_ok(char* aus, size_t gr, const char* id);
size_t me_baue_ping(char* aus, size_t gr);
size_t me_baue_pong(char* aus, size_t gr);

/* Funk-Klingeln: Zeilen an den Pi (PROTOKOLL.md) */
size_t me_baue_rf_listen(char* aus, size_t gr, uint32_t freq); /* RF|LISTEN|freq      hört (beim Wechsel der Frequenz neu) */
size_t me_baue_rf_learned(char* aus, size_t gr, const MeKlingel* k); /* RF|LEARNED|id|name|freq|proto */
size_t me_baue_rf_err(char* aus, size_t gr, MeRfErr e, const char* detail); /* RF|ERR|wort|detail */
size_t me_baue_rf_sent(char* aus, size_t gr, const char* id); /* RF|SENT|id */
size_t me_baue_rf_kl(char* aus, size_t gr, const MeKlingel* k); /* RF|KL|id|name|freq|proto (Liste) */
size_t me_baue_rf_end(char* aus, size_t gr, unsigned n); /* RF|END|n            Ende der Liste */

/* Funk-Klingeln: Liste und Prüfungen (ohne Firmware) */
void me_rf_init(MeKlingeln* kl);
bool me_rf_id_ok(const char* id); /* genau «k» + 1–3 Ziffern (sicher als Dateiname) */
int me_rf_finden(const MeKlingeln* kl, const char* id); /* Index oder -1 */
bool me_rf_neue_id(const MeKlingeln* kl, char* aus, size_t gr); /* kleinste freie Nummer, false = voll */
void me_rf_std_name(const MeKlingeln* kl, char* aus, size_t gr); /* «Klingel 3» (noch nicht vergeben) */
/* einfügen (sortiert) oder ersetzen; Name wird nach ASCII gewandelt, leer = Standardname */
bool me_rf_dazu(MeKlingeln* kl, const char* id, const char* name, uint32_t freq, const char* proto);
bool me_rf_weg(MeKlingeln* kl, const char* id);
bool me_rf_umbenennen(MeKlingeln* kl, const char* id, const char* name);
/* darf dieser Code gesendet werden? statisch = fester Code, senden = Protokoll kann senden, region = Frequenz erlaubt */
MeRfErr me_rf_pruefen(bool statisch, bool senden, bool region);
const char* me_rf_err_wort(MeRfErr e); /* Wort im Protokoll */
const char* me_rf_err_text(MeRfErr e); /* kurzer Text für den Bildschirm (ASCII) */
void me_rf_freq_text(char* aus, size_t gr, uint32_t hz); /* 433920000 -> «433.92 MHz» */

/* Hilfen für die Anzeige */
const char* me_modus_text(MeModus m); /* «Aus», «Wachsam», «Voll», «?» */
const char* me_modus_wort(MeModus m); /* Protokoll: «aus», «wach», «voll» */
const char* me_art_text(MeArt a); /* «Tier», «Mensch», «Etwas», «-» */
/* «gerade eben», «vor 45 Sek.», «vor 3 Min.», «vor 2 Std.», «vor 3 Tg.» */
void me_vor_text(char* aus, size_t gr, int32_t sekunden);
/* Zehntel als Text: 125 -> «12.5», -30 -> «-3», 40 -> «4» */
void me_zehntel_text(char* aus, size_t gr, int32_t zehntel);
/* UTF-8 nach ASCII für die Flipper-Schrift (nur ASCII): ä -> ae, ö -> oe, ü -> ue, ß -> ss,
 * é/è/ê -> e, à/â -> a … sonst «?». Steuerzeichen und «|» werden zu Leerzeichen. */
void me_ascii(char* aus, size_t gr, const char* ein, size_t len);

#ifdef __cplusplus
}
#endif
