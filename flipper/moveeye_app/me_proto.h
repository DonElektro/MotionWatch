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

#define ME_APP_VERSION   "0.1.0"
#define ME_LINE_MAX      200 /* höchstens 200 Byte pro Zeile (ohne «\n») */
#define ME_DIRS_MAX      12 /* so viele feste Richtungen merkt sich der Flipper */
#define ME_DIR_LEN       16 /* Länge eines Richtungsnamens (mit Null) */
#define ME_TXT_LEN       40 /* kurze Texte (Wetter, Meldung) */
#define ME_STOER_LEN     48 /* Störungen (Komma-Liste) */
#define ME_UNBEKANNT     (-32768) /* Zahl fehlt («-» oder leer) */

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

typedef enum {
    MeZeileUnbekannt = 0, /* leer, kaputt oder ein Befehl, den diese Fassung nicht kennt */
    MeZeileST,
    MeZeileAL,
    MeZeileCF,
    MeZeileDIRS,
    MeZeilePING,
    MeZeilePONG,
    MeZeileOK,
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
