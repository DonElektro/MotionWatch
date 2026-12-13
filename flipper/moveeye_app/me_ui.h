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
    MeSeiteKlingeln, /* Funk-Klingeln: Liste (OK = läuten) + «Neu anlernen» */
    MeSeiteLernen, /* hört: Taste der Klingel drücken */
    MeSeiteAnzahl,
} MeSeite;

typedef enum {
    MeMenuModus = 0,
    MeMenuLicht,
    MeMenuGaeste,
    MeMenuKopf,
    MeMenuZiel,
    MeMenuKlingeln,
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
    /* Funk-Klingeln (Paket 2) */
    const MeKlingeln* kl;
    uint8_t kl_pos; /* 0..n-1 = Klingel, n = «Neu anlernen» */
    uint32_t lern_freq; /* hört gerade auf (Hz) */
    uint16_t lern_rest_s; /* noch so viele Sekunden */
    const char* lern_name; /* Name der neuen Klingel */
    bool lern_pi; /* von MoveEye gestartet */
    MeRfErr rf_fehler; /* != MeRfOk: Fenster mit der Meldung */
    const char* rf_detail; /* z. B. Protokoll «KeeLoq» */
} MeUi;

void me_ui_draw(Canvas* canvas, const MeUi* ui);

#ifdef __cplusplus
}
#endif
