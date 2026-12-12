/* MoveEye für den Flipper Zero – Bildschirme (128 × 64 px).
 *
 * Nur Zeichnen, keine Logik: dieselbe Datei läuft auf dem Flipper und im Vorschau-Werkzeug
 * (werkzeuge/flipper_vorschau.py zeichnet sie mit u8g2 und den Flipper-Schriften als PNG).
 */
#pragma once

#include <gui/canvas.h>
#include "me_proto.h"

#ifdef __cplusplus
extern "C" {
#endif

typedef enum {
    MeSeiteStart = 0, /* Modus, letzte Meldung, Akku, Bluetooth */
    MeSeiteMehr, /* ▶: Temperatur, CO, Wetter, Akku/Solar, Störungen, Symbole */
    MeSeiteMenu, /* OK: Bedienung */
    MeSeiteModus,
    MeSeiteKopf, /* Steuerkreuz Schritt für Schritt */
    MeSeiteZiele, /* feste Richtungen aus DIRS */
    MeSeiteInfo,
    MeSeiteAnzahl,
} MeSeite;

typedef enum {
    MeMenuModus = 0,
    MeMenuLicht,
    MeMenuGaeste,
    MeMenuKopf,
    MeMenuZiel,
    MeMenuInfo,
    MeMenuAnzahl,
} MeMenuPunkt;

typedef struct {
    const MeDaten* d;
    MeSeite seite;
    bool verbunden; /* Bluetooth verbunden */
    bool frisch; /* Daten nicht älter als die Frist */
    int8_t signal; /* 0..4 Balken, -1 = unbekannt */
    uint32_t seit_st_s; /* Sekunden seit der letzten ST-Zeile */
    uint8_t menu_pos;
    uint8_t modus_pos;
    uint8_t ziel_pos;
    int8_t kopf_dx, kopf_dy; /* zuletzt gedrückte Richtung (Anzeige) */
    bool alarm_offen;
    uint32_t alarm_vor_s;
    bool getrennt; /* Fenster «Keine Verbindung» */
    const char* hinweis; /* kurzer Hinweis unten («Gesendet»), NULL = keiner */
} MeUi;

void me_ui_draw(Canvas* canvas, const MeUi* ui);

#ifdef __cplusplus
}
#endif
