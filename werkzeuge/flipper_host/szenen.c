/* Zeichnet alle Bildschirme der Flipper-App MoveEye mit Beispiel-Daten (aus echten Protokoll-Zeilen).
 *   szenen [ordner]   ohne Ordner: nur zeichnen und Warnungen zählen; mit Ordner: je Bildschirm <name>.bin (1024 Byte,
 *                     Seiten wie das Flipper-Display) – werkzeuge/flipper_vorschau.py macht daraus PNG.
 * Exit 0 = keine Warnung (nichts ragt hinaus, nur ASCII). */
#include <gui/canvas.h>
#include "me_proto.h"
#include "me_ui.h"

#include <stdio.h>
#include <string.h>

static int fehler = 0;

static void zeile(MeDaten* d, const char* z) {
    if(me_zeile_lesen(d, z, strlen(z)) == MeZeileUnbekannt) {
        fprintf(stderr, "Zeile nicht erkannt: %s\n", z);
        fehler++;
    }
}

static void szene(const char* ordner, const char* name, const MeUi* ui) {
    Canvas* c = host_canvas_neu();
    me_ui_draw(c, ui);
    int w = host_canvas_warnungen(c);
    if(w) {
        fprintf(stderr, "%s: %d Warnung(en)\n", name, w);
        fehler += w;
    } else {
        printf("%s: ok\n", name);
    }
    if(ordner) {
        char pfad[512];
        snprintf(pfad, sizeof(pfad), "%s/%s.bin", ordner, name);
        FILE* f = fopen(pfad, "wb");
        if(!f || fwrite(host_canvas_puffer(c), 1, 1024, f) != 1024) {
            fprintf(stderr, "kann %s nicht schreiben\n", pfad);
            fehler++;
        }
        if(f) fclose(f);
    }
    host_canvas_frei(c);
}

int main(int argc, char** argv) {
    const char* ordner = argc > 1 ? argv[1] : NULL;
    static MeDaten d;
    me_daten_init(&d);
    zeile(&d, "CF|5|1500");
    zeile(&d, "DIRS|Zelt,Feuer,Weg,Bach,Auto");
    zeile(&d, "ST|wach|78|1|3.5|12.5|3|Gewitter ab 22 Uhr|-|1|0|1|tier|Zelt|180");

    MeUi ui;
    memset(&ui, 0, sizeof(ui));
    ui.d = &d;
    ui.verbunden = true;
    ui.frisch = true;
    ui.signal = 3;

    ui.seite = MeSeiteStart;
    szene(ordner, "1_startseite", &ui);
    ui.seite = MeSeiteMehr;
    szene(ordner, "2_mehr", &ui);

    /* 2. Seite mit Störungen, ohne Wetter, Mensch */
    static MeDaten d2;
    me_daten_init(&d2);
    zeile(&d2, "ST|voll|23|0|0|-4.5|-|-|Waermebild,Servo Neigen|0|1|0|mensch|Feuerstelle|4000");
    MeUi ui2 = ui;
    ui2.d = &d2;
    ui2.signal = 1;
    ui2.seite = MeSeiteStart;
    szene(ordner, "1b_startseite_mensch", &ui2);
    ui2.seite = MeSeiteMehr;
    szene(ordner, "2b_mehr_stoerung", &ui2);

    ui.seite = MeSeiteMenu;
    ui.menu_pos = 1;
    szene(ordner, "3_bedienung", &ui);
    ui.menu_pos = 5;
    szene(ordner, "3b_bedienung_unten", &ui);
    ui.seite = MeSeiteModus;
    ui.modus_pos = 2;
    szene(ordner, "4_modus", &ui);
    ui.seite = MeSeiteKopf;
    ui.kopf_dx = 1;
    szene(ordner, "5_kopf", &ui);
    ui.kopf_dx = 0;
    ui.seite = MeSeiteZiele;
    ui.ziel_pos = 1;
    szene(ordner, "6_ziele", &ui);
    ui.seite = MeSeiteInfo;
    szene(ordner, "7_info", &ui);

    /* Alarm (mit Umlauten vom Pi: werden zu ae / oe / ue) */
    zeile(&d, "AL|a17|tier|Feuer|Fuchs n\xc3\xa4hert sich");
    ui.seite = MeSeiteStart;
    ui.alarm_offen = true;
    ui.alarm_vor_s = 4;
    szene(ordner, "8_alarm", &ui);
    ui.alarm_offen = false;

    /* Verbindung weg */
    ui.verbunden = false;
    ui.getrennt = true;
    szene(ordner, "9_keine_verbindung", &ui);

    /* noch nichts empfangen */
    static MeDaten leer;
    me_daten_init(&leer);
    MeUi ui3;
    memset(&ui3, 0, sizeof(ui3));
    ui3.d = &leer;
    ui3.signal = -1;
    ui3.verbunden = true;
    szene(ordner, "0_warten", &ui3);
    ui3.seite = MeSeiteMehr;
    szene(ordner, "0b_warten_mehr", &ui3);
    ui3.seite = MeSeiteZiele;
    szene(ordner, "0c_keine_ziele", &ui3);

    /* Hinweis unten */
    ui.verbunden = true;
    ui.getrennt = false;
    ui.seite = MeSeiteMenu;
    ui.hinweis = "Gesendet";
    szene(ordner, "3c_gesendet", &ui);

    /* Funk-Klingeln (Paket 2) */
    static MeKlingeln kl;
    me_rf_init(&kl);
    me_rf_dazu(&kl, "k1", "Haustuere", 433920000UL, "Princeton");
    me_rf_dazu(&kl, "k2", "Garten", 868350000UL, "Princeton");
    me_rf_dazu(&kl, "k3", "Werkstatt hinten lang", 433920000UL, "CAME");
    ui.hinweis = NULL;
    ui.kl = &kl;
    ui.seite = MeSeiteMenu;
    ui.menu_pos = 5;
    szene(ordner, "3d_bedienung_klingeln", &ui);
    ui.seite = MeSeiteKlingeln;
    ui.kl_pos = 0;
    szene(ordner, "a1_klingeln", &ui);
    ui.kl_pos = 3;
    szene(ordner, "a2_klingeln_neu", &ui);
    ui.kl_pos = 0;
    ui.hinweis = "Klingel: laeutet";
    szene(ordner, "a3_klingel_laeutet", &ui);
    ui.hinweis = NULL;
    static MeKlingeln keine;
    me_rf_init(&keine);
    ui.kl = &keine;
    szene(ordner, "a4_klingeln_leer", &ui);
    ui.kl = &kl;
    ui.seite = MeSeiteLernen;
    ui.lern_name = "Klingel 4";
    ui.lern_freq = 868350000UL;
    ui.lern_rest_s = 42;
    szene(ordner, "b1_anlernen", &ui);
    ui.seite = MeSeiteKlingeln;
    ui.kl_pos = 3;
    ui.hinweis = "Gelernt: Klingel 4";
    szene(ordner, "b2_gelernt", &ui);
    ui.hinweis = NULL;
    ui.rf_fehler = MeRfErrRolling;
    ui.rf_detail = "KeeLoq";
    szene(ordner, "b3_rolling_code", &ui);
    ui.rf_fehler = MeRfErrTimeout;
    ui.rf_detail = NULL;
    szene(ordner, "b4_nichts_gehoert", &ui);
    ui.rf_fehler = MeRfErrRegion;
    ui.rf_detail = "Princeton";
    szene(ordner, "b5_region", &ui);
    ui.rf_fehler = MeRfOk;
    /* ohne Verbindung: Klingeln gehen trotzdem (kein Fenster «Keine Verbindung» darüber) */
    ui.verbunden = false;
    ui.getrennt = true;
    ui.kl_pos = 1;
    szene(ordner, "b6_klingeln_ohne_moveeye", &ui);

    if(fehler) {
        fprintf(stderr, "FEHLER: %d\n", fehler);
        return 1;
    }
    return 0;
}
