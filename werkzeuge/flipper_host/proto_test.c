/* gcc-Test für flipper/moveeye_app/me_proto.c (läuft über werkzeuge/flipper_app_test.py). Exit 0 = alles gut. */
#include "me_proto.h"

#include <stdio.h>
#include <string.h>

static int fehler = 0;
#define PRUEFE(bed)                                                           \
    do {                                                                      \
        if(!(bed)) {                                                          \
            fprintf(stderr, "FEHLER Zeile %d: %s\n", __LINE__, #bed);         \
            fehler++;                                                         \
        }                                                                     \
    } while(0)
#define GLEICH(a, b)                                                                   \
    do {                                                                               \
        if(strcmp((a), (b)) != 0) {                                                    \
            fprintf(stderr, "FEHLER Zeile %d: «%s» statt «%s»\n", __LINE__, (a), (b)); \
            fehler++;                                                                  \
        }                                                                              \
    } while(0)

static MeZeile lies(MeDaten* d, const char* z) {
    return me_zeile_lesen(d, z, strlen(z));
}

static void test_st(void) {
    MeDaten d;
    me_daten_init(&d);
    PRUEFE(d.cf_status_s == 5 && d.cf_alarm_ms == 1500); /* ab Werk: Alarm unter 2 s */
    PRUEFE(!d.st.gueltig && d.st.akku == ME_UNBEKANNT);
    PRUEFE(lies(&d, "ST|wach|78|1|3.5|12.5|3|Gewitter|Kamera,Servo|1|0|1|tier|Zelt|180\r") == MeZeileST);
    PRUEFE(d.st.gueltig && d.st.modus == MeModusWach);
    PRUEFE(d.st.akku == 78 && d.st.laedt == 1 && d.st.solar_dw == 35 && d.st.temp_dc == 125 && d.st.co_ppm == 3);
    GLEICH(d.st.wetter, "Gewitter");
    GLEICH(d.st.stoerungen, "Kamera,Servo");
    PRUEFE(d.st.aufn == 1 && d.st.gaeste == 0 && d.st.licht == 1);
    PRUEFE(d.st.letzte_art == MeArtTier);
    GLEICH(d.st.letzte_richtung, "Zelt");
    PRUEFE(d.st.letzte_vor_s == 180);

    /* «-» = unbekannt, negative Temperatur, Komma */
    PRUEFE(lies(&d, "ST|aus|-|-|-|-4,5|-|-|-|-|-|-|-|-|-") == MeZeileST);
    PRUEFE(d.st.modus == MeModusAus && d.st.akku == ME_UNBEKANNT && d.st.laedt == -1);
    PRUEFE(d.st.solar_dw == ME_UNBEKANNT && d.st.temp_dc == -45 && d.st.co_ppm == ME_UNBEKANNT);
    PRUEFE(d.st.wetter[0] == 0 && d.st.stoerungen[0] == 0 && d.st.aufn == -1);
    PRUEFE(d.st.letzte_art == MeArtKeine && d.st.letzte_richtung[0] == 0 && d.st.letzte_vor_s == -1);

    /* ältere MoveEye: fehlende Felder am Ende */
    PRUEFE(lies(&d, "ST|voll|50") == MeZeileST);
    PRUEFE(d.st.modus == MeModusVoll && d.st.akku == 50 && d.st.licht == -1 && d.st.letzte_vor_s == -1);

    /* unbekannter Modus bleibt als Text, kaputte Zahlen = unbekannt */
    PRUEFE(lies(&d, "ST|nacht|120|x|abc|12.5.3|7e|-|-|2|-|-|vogel|-|-5") == MeZeileST);
    PRUEFE(d.st.modus == MeModusUnbekannt);
    GLEICH(d.st.modus_roh, "nacht");
    PRUEFE(d.st.akku == ME_UNBEKANNT && d.st.laedt == -1 && d.st.solar_dw == ME_UNBEKANNT);
    PRUEFE(d.st.temp_dc == ME_UNBEKANNT && d.st.co_ppm == ME_UNBEKANNT && d.st.aufn == -1);
    PRUEFE(d.st.letzte_art == MeArtAndere && d.st.letzte_vor_s == -1);

    /* Umlaute und zu lange Texte */
    PRUEFE(lies(&d, "ST|wach|1|0|0|0|0|Sturmb\xc3\xb6\x65n \xc3\xbc\x62\x65r 80 km/h und noch viel mehr Text dazu|-|0|0|0|mensch|Gr\xc3\xbcnes Tor am Bach|5") == MeZeileST);
    PRUEFE(strncmp(d.st.wetter, "Sturmboeen ueber 80", 19) == 0);
    PRUEFE(strlen(d.st.wetter) == ME_TXT_LEN - 1);
    PRUEFE(strlen(d.st.letzte_richtung) == ME_DIR_LEN - 1);
    PRUEFE(strncmp(d.st.letzte_richtung, "Gruenes Tor", 11) == 0);
}

static void test_al_cf_dirs(void) {
    MeDaten d;
    me_daten_init(&d);
    PRUEFE(lies(&d, "AL|a17|mensch|Weg|Person am Zelt") == MeZeileAL);
    GLEICH(d.al.id, "a17");
    PRUEFE(d.al.art == MeArtMensch);
    GLEICH(d.al.richtung, "Weg");
    GLEICH(d.al.text, "Person am Zelt");
    PRUEFE(d.st.letzte_art == MeArtMensch && d.st.letzte_vor_s == 0); /* Alarm = letzte Meldung */
    GLEICH(d.st.letzte_richtung, "Weg");
    PRUEFE(lies(&d, "AL|") == MeZeileUnbekannt); /* ohne id */
    PRUEFE(lies(&d, "AL|b1") == MeZeileAL && d.al.art == MeArtAndere && d.al.text[0] == 0);

    PRUEFE(lies(&d, "CF|10|800") == MeZeileCF);
    PRUEFE(d.cf_status_s == 10 && d.cf_alarm_ms == 800);
    PRUEFE(lies(&d, "CF|0|5") == MeZeileCF); /* ausserhalb: bleibt */
    PRUEFE(d.cf_status_s == 10 && d.cf_alarm_ms == 800);
    PRUEFE(lies(&d, "CF|-|1900") == MeZeileCF && d.cf_status_s == 10 && d.cf_alarm_ms == 1900);

    PRUEFE(lies(&d, "DIRS|Zelt, Feuer ,,Weg,Bach") == MeZeileDIRS);
    PRUEFE(d.dirs_n == 4);
    GLEICH(d.dirs[0], "Zelt");
    GLEICH(d.dirs[1], "Feuer");
    GLEICH(d.dirs[2], "Weg");
    GLEICH(d.dirs[3], "Bach");
    PRUEFE(lies(&d, "DIRS|a,b,c,d,e,f,g,h,i,j,k,l,m,n") == MeZeileDIRS && d.dirs_n == ME_DIRS_MAX);
    PRUEFE(lies(&d, "DIRS") == MeZeileDIRS && d.dirs_n == 0);
    PRUEFE(lies(&d, "DIRS|Feuerstelle am Bach unten") == MeZeileDIRS && d.dirs_n == 1);
    PRUEFE(strlen(d.dirs[0]) == ME_DIR_LEN - 1);

    PRUEFE(lies(&d, "PING") == MeZeilePING);
    PRUEFE(lies(&d, "PONG\r\n") == MeZeilePONG);
    PRUEFE(lies(&d, "OK|a17") == MeZeileOK);
    GLEICH(d.ok_id, "a17");
    PRUEFE(lies(&d, "") == MeZeileUnbekannt);
    PRUEFE(lies(&d, "XYZ|1|2") == MeZeileUnbekannt);
    PRUEFE(lies(&d, "st|wach") == MeZeileUnbekannt); /* Gross-/Kleinschreibung zählt */

    /* über 200 Byte: verworfen */
    char lang[260];
    memset(lang, 'x', sizeof(lang));
    memcpy(lang, "AL|z9|tier|", 11);
    lang[201] = 0;
    PRUEFE(me_zeile_lesen(&d, lang, 201) == MeZeileUnbekannt);
    lang[200] = 0;
    PRUEFE(me_zeile_lesen(&d, lang, 200) == MeZeileAL);
}

static void test_puffer(void) {
    MePuffer p;
    me_puffer_init(&p);
    char z[ME_LINE_MAX + 2];
    const char* a = "ST|wach|5";
    PRUEFE(me_puffer_feed(&p, (const uint8_t*)a, strlen(a)) == strlen(a));
    PRUEFE(me_puffer_zeile(&p, z, sizeof(z)) == -1); /* noch keine ganze Zeile */
    const char* b = "0\r\nPING\nAL|1|tier|Zelt|";
    me_puffer_feed(&p, (const uint8_t*)b, strlen(b));
    PRUEFE(me_puffer_zeile(&p, z, sizeof(z)) == 10);
    GLEICH(z, "ST|wach|50");
    PRUEFE(me_puffer_zeile(&p, z, sizeof(z)) == 4);
    GLEICH(z, "PING");
    PRUEFE(me_puffer_zeile(&p, z, sizeof(z)) == -1);
    me_puffer_feed(&p, (const uint8_t*)"Fuchs\n", 6);
    PRUEFE(me_puffer_zeile(&p, z, sizeof(z)) > 0);
    GLEICH(z, "AL|1|tier|Zelt|Fuchs");

    /* zu lange Zeile in kleinen Stücken: verworfen, die nächste kommt durch */
    me_puffer_init(&p);
    uint8_t x[50];
    memset(x, 'x', sizeof(x));
    for(int i = 0; i < 20; i++) {
        size_t off = 0;
        while(off < sizeof(x)) {
            off += me_puffer_feed(&p, x + off, sizeof(x) - off);
            while(me_puffer_zeile(&p, z, sizeof(z)) >= 0) PRUEFE(0); /* nichts Ganzes */
        }
    }
    const char* c = "\nPONG\n";
    me_puffer_feed(&p, (const uint8_t*)c, strlen(c));
    PRUEFE(me_puffer_zeile(&p, z, sizeof(z)) == 4);
    GLEICH(z, "PONG");

    /* ein grosses Paket (486 Byte wie ein BLE-Paket) mit vielen Zeilen: nichts geht verloren */
    me_puffer_init(&p);
    char gross[600] = "";
    int n = 0;
    const char* eine = "ST|voll|12|0|1.5|20|-|-|-|0|0|0|-|-|-\n";
    while(strlen(gross) < 480) {
        strcat(gross, eine);
        n++;
    }
    size_t len = strlen(gross), off = 0;
    int gefunden = 0;
    while(off < len) {
        off += me_puffer_feed(&p, (const uint8_t*)gross + off, len - off);
        int l;
        while((l = me_puffer_zeile(&p, z, sizeof(z))) >= 0) {
            gefunden++;
            PRUEFE((size_t)l == strlen(eine) - 1);
        }
    }
    PRUEFE(gefunden == n);
}

static void test_bauen(void) {
    char z[ME_LINE_MAX + 2];
    PRUEFE(me_baue_hi(z, sizeof(z)) > 0);
    GLEICH(z, "HI|" ME_APP_VERSION "\n");
    me_baue_mode(z, sizeof(z), MeModusWach);
    GLEICH(z, "CMD|MODE|wach\n");
    me_baue_mode(z, sizeof(z), MeModusAus);
    GLEICH(z, "CMD|MODE|aus\n");
    me_baue_mode(z, sizeof(z), MeModusVoll);
    GLEICH(z, "CMD|MODE|voll\n");
    PRUEFE(me_baue_mode(z, sizeof(z), MeModusUnbekannt) == 0);
    me_baue_licht(z, sizeof(z));
    GLEICH(z, "CMD|LICHT\n");
    me_baue_gaeste(z, sizeof(z));
    GLEICH(z, "CMD|GAESTE\n");
    me_baue_kopf(z, sizeof(z), -1, 0);
    GLEICH(z, "CMD|KOPF|-1|0\n");
    me_baue_kopf(z, sizeof(z), 5, 1);
    GLEICH(z, "CMD|KOPF|1|1\n");
    PRUEFE(me_baue_kopf(z, sizeof(z), 0, 0) == 0);
    me_baue_ziel(z, sizeof(z), "Feuer");
    GLEICH(z, "CMD|ZIEL|Feuer\n");
    me_baue_ziel(z, sizeof(z), "a|b");
    GLEICH(z, "CMD|ZIEL|a b\n"); /* «|» darf nie in ein Feld */
    PRUEFE(me_baue_ziel(z, sizeof(z), "") == 0);
    me_baue_get(z, sizeof(z));
    GLEICH(z, "GET\n");
    me_baue_ok(z, sizeof(z), "a17");
    GLEICH(z, "OK|a17\n");
    me_baue_ping(z, sizeof(z));
    GLEICH(z, "PING\n");
    me_baue_pong(z, sizeof(z));
    GLEICH(z, "PONG\n");
    char klein[5];
    PRUEFE(me_baue_licht(klein, sizeof(klein)) == 0); /* passt nicht */
}

static void test_texte(void) {
    char t[32];
    me_vor_text(t, sizeof(t), 3);
    GLEICH(t, "gerade eben");
    me_vor_text(t, sizeof(t), 45);
    GLEICH(t, "vor 45 Sek.");
    me_vor_text(t, sizeof(t), 180);
    GLEICH(t, "vor 3 Min.");
    me_vor_text(t, sizeof(t), 7200);
    GLEICH(t, "vor 2 Std.");
    me_vor_text(t, sizeof(t), 3 * 86400);
    GLEICH(t, "vor 3 Tg.");
    me_vor_text(t, sizeof(t), -1);
    GLEICH(t, "-");
    me_zehntel_text(t, sizeof(t), 125);
    GLEICH(t, "12.5");
    me_zehntel_text(t, sizeof(t), -45);
    GLEICH(t, "-4.5");
    me_zehntel_text(t, sizeof(t), 40);
    GLEICH(t, "4");
    me_zehntel_text(t, sizeof(t), ME_UNBEKANNT);
    GLEICH(t, "-");
    const char* u = "\xc3\x84pfel, Gr\xc3\xb6\xc3\x9f\x65, Caf\xc3\xa9 \xc2\xb0 \xe2\x82\xac|x\ty";
    me_ascii(t, sizeof(t), u, strlen(u));
    GLEICH(t, "Aepfel, Groesse, Cafe  ? x y");
    me_ascii(t, 6, "abcdefgh", 8);
    GLEICH(t, "abcde");
    me_ascii(t, 4, "\xc3\xa4\xc3\xa4", 4); /* «aeae» passt nicht ganz: nur ganze Ersetzungen */
    GLEICH(t, "ae");
    GLEICH(me_modus_text(MeModusWach), "Wachsam");
    GLEICH(me_modus_wort(MeModusWach), "wach");
    GLEICH(me_art_text(MeArtTier), "Tier");
}

int main(void) {
    test_st();
    test_al_cf_dirs();
    test_puffer();
    test_bauen();
    test_texte();
    if(fehler) {
        fprintf(stderr, "%d Fehler\n", fehler);
        return 1;
    }
    printf("Protokoll: alles gut\n");
    return 0;
}
