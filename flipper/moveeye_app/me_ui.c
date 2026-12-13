/* MoveEye für den Flipper Zero – Bildschirme (siehe me_ui.h).
 * Die Flipper-Schriften kennen nur ASCII: Texte darum ohne Umlaute (ae / oe / ue), Schweizer «ss». */
#include "me_ui.h"

#include <stdio.h>
#include <string.h>

#define W 128
#define H 64

/* ---------------------------------------------------------------- kleine Symbole */

/* Bluetooth-Rune, 5 × 9 px, links oben bei (x, y) */
static void sym_bt(Canvas* c, int32_t x, int32_t y) {
    canvas_draw_line(c, x + 2, y, x + 2, y + 8);
    canvas_draw_line(c, x + 2, y, x + 4, y + 2);
    canvas_draw_line(c, x + 4, y + 2, x, y + 6);
    canvas_draw_line(c, x, y + 2, x + 4, y + 6);
    canvas_draw_line(c, x + 4, y + 6, x + 2, y + 8);
}

/* Signal: 4 Balken, unten bündig bei y + 8 */
static void sym_signal(Canvas* c, int32_t x, int32_t y, int8_t balken, bool verbunden) {
    if(!verbunden) {
        /* kleines «x»: nicht verbunden */
        canvas_draw_line(c, x, y + 3, x + 4, y + 7);
        canvas_draw_line(c, x + 4, y + 3, x, y + 7);
        return;
    }
    for(int i = 0; i < 4; i++) {
        int32_t h = 2 + i * 2;
        int32_t bx = x + i * 3;
        if(balken < 0 || i < balken)
            canvas_draw_box(c, bx, y + 9 - h, 2, h);
        else
            canvas_draw_dot(c, bx, y + 8);
    }
}

/* Akku 13 × 7 mit Füllung; Blitz beim Laden */
static void sym_akku(Canvas* c, int32_t x, int32_t y, int16_t prozent, int8_t laedt) {
    canvas_draw_frame(c, x, y, 12, 7);
    canvas_draw_box(c, x + 12, y + 2, 1, 3);
    if(prozent != ME_UNBEKANNT && prozent >= 0) {
        int32_t w = (prozent * 10 + 50) / 100;
        if(w > 10) w = 10;
        if(w < 1 && prozent > 0) w = 1;
        if(w > 0) canvas_draw_box(c, x + 1, y + 1, w, 5);
    }
    if(laedt == 1) {
        /* Blitz, XOR damit er auf voll und leer sichtbar ist */
        canvas_set_color(c, ColorXOR);
        canvas_draw_line(c, x + 7, y + 1, x + 5, y + 3);
        canvas_draw_line(c, x + 5, y + 3, x + 7, y + 3);
        canvas_draw_line(c, x + 7, y + 3, x + 5, y + 5);
        canvas_set_color(c, ColorBlack);
    }
}

/* Grad-Zeichen (die Schrift hat keins): kleiner Kreis, Text-Grundlinie y */
static int32_t sym_grad(Canvas* c, int32_t x, int32_t y) {
    canvas_draw_circle(c, x + 1, y - 5, 1);
    return x + 4;
}

/* Text zeichnen und das x danach zurückgeben */
static int32_t txt(Canvas* c, int32_t x, int32_t y, const char* s) {
    canvas_draw_str(c, x, y, s);
    return x + canvas_string_width(c, s);
}

/* Text kürzen, bis er in «breite» passt (mit «..») */
static void kuerzen(Canvas* c, char* s, uint16_t breite) {
    size_t n = strlen(s);
    if(canvas_string_width(c, s) <= breite) return;
    while(n > 2) {
        n--;
        s[n] = 0;
        s[n - 1] = '.';
        s[n - 2] = '.';
        if(canvas_string_width(c, s) <= breite) return;
    }
}

/* ---------------------------------------------------------------- Kopf- und Fusszeile */

static void kopfzeile(Canvas* c, const MeUi* ui, const char* titel) {
    const MeStatus* st = &ui->d->st;
    canvas_set_font(c, FontSecondary);
    sym_bt(c, 0, 0);
    sym_signal(c, 7, 0, ui->signal, ui->verbunden);
    canvas_draw_str_aligned(c, 64, 8, AlignCenter, AlignBottom, titel);
    /* Akku von MoveEye rechts */
    char t[8];
    if(st->akku != ME_UNBEKANNT)
        snprintf(t, sizeof(t), "%d%%", st->akku);
    else
        snprintf(t, sizeof(t), "-");
    sym_akku(c, W - 13, 1, st->akku, st->laedt);
    canvas_draw_str_aligned(c, W - 16, 8, AlignRight, AlignBottom, t);
    canvas_draw_line(c, 0, 10, W - 1, 10);
}

/* Fusszeile: links / rechts kurze Hinweise, Seitenpunkte in der Mitte */
static void fusszeile(Canvas* c, const char* links, const char* rechts, int punkt, int punkte) {
    canvas_set_font(c, FontSecondary);
    canvas_draw_line(c, 0, 53, W - 1, 53);
    if(links) canvas_draw_str(c, 0, 63, links);
    if(rechts) canvas_draw_str_aligned(c, W, 63, AlignRight, AlignBottom, rechts);
    for(int i = 0; i < punkte; i++) {
        int32_t x = 64 - (punkte * 6) / 2 + i * 6 + 2;
        if(i == punkt)
            canvas_draw_disc(c, x, 59, 2);
        else
            canvas_draw_circle(c, x, 59, 2);
    }
}

static void hinweis(Canvas* c, const char* text) {
    if(!text) return;
    canvas_set_font(c, FontSecondary);
    uint16_t w = canvas_string_width(c, text) + 8;
    int32_t x = (W - w) / 2;
    canvas_set_color(c, ColorWhite);
    canvas_draw_rbox(c, x, 40, w, 13, 2);
    canvas_set_color(c, ColorBlack);
    canvas_draw_rframe(c, x, 40, w, 13, 2);
    canvas_draw_str_aligned(c, 64, 50, AlignCenter, AlignBottom, text);
}

/* ---------------------------------------------------------------- Startseite */

static void seite_start(Canvas* c, const MeUi* ui) {
    const MeStatus* st = &ui->d->st;
    kopfzeile(c, ui, "MoveEye");

    /* Modus */
    canvas_set_font(c, FontSecondary);
    canvas_draw_str(c, 0, 23, "Modus");
    canvas_set_font(c, FontPrimary);
    const char* m = st->gueltig ? me_modus_text(st->modus) : "...";
    char roh[14];
    if(st->gueltig && st->modus == MeModusUnbekannt && st->modus_roh[0]) {
        snprintf(roh, sizeof(roh), "%s", st->modus_roh);
        m = roh;
    }
    uint16_t mw = canvas_string_width(c, m) + 10;
    if(st->gueltig && (st->modus == MeModusWach || st->modus == MeModusVoll)) {
        canvas_draw_rbox(c, 32, 13, mw, 13, 3);
        canvas_set_color(c, ColorWhite);
        canvas_draw_str(c, 37, 23, m);
        canvas_set_color(c, ColorBlack);
    } else {
        canvas_draw_rframe(c, 32, 13, mw, 13, 3);
        canvas_draw_str(c, 37, 23, m);
    }
    if(!ui->frisch && ui->verbunden) {
        canvas_set_font(c, FontSecondary);
        canvas_draw_str_aligned(c, W, 23, AlignRight, AlignBottom, "alt?");
    }

    /* letzte Meldung */
    canvas_set_font(c, FontSecondary);
    canvas_draw_str(c, 0, 36, "Letzte Meldung");
    if(st->letzte_art == MeArtKeine) {
        canvas_draw_str(c, 0, 48, st->gueltig ? "keine" : "warte auf MoveEye");
    } else {
        canvas_set_font(c, FontPrimary);
        int32_t x = txt(c, 0, 48, me_art_text(st->letzte_art));
        canvas_set_font(c, FontSecondary);
        char vor[20] = "";
        if(st->letzte_vor_s >= 0) me_vor_text(vor, sizeof(vor), st->letzte_vor_s + (int32_t)ui->seit_st_s);
        uint16_t vw = canvas_string_width(c, vor);
        if(st->letzte_richtung[0]) {
            char r[ME_DIR_LEN + 2];
            snprintf(r, sizeof(r), "%s", st->letzte_richtung);
            int32_t platz = W - vw - 4 - (x + 4);
            if(platz > 8) {
                kuerzen(c, r, (uint16_t)platz);
                canvas_draw_str(c, x + 4, 48, r);
            }
        }
        canvas_draw_str_aligned(c, W, 48, AlignRight, AlignBottom, vor);
    }
    fusszeile(c, "OK Bedienen", "Mehr >", 0, 2);
}

/* ---------------------------------------------------------------- 2. Seite */

static void schalter(Canvas* c, int32_t x, int32_t w, const char* text, int8_t an) {
    /* an = gefüllt, aus = Rahmen, unbekannt = gestrichelt */
    const int32_t y = 54, h = 10;
    if(an == 1) {
        canvas_draw_rbox(c, x, y, w, h, 2);
        canvas_set_color(c, ColorWhite);
        canvas_draw_str_aligned(c, x + w / 2, y + 8, AlignCenter, AlignBottom, text);
        canvas_set_color(c, ColorBlack);
    } else {
        if(an == 0)
            canvas_draw_rframe(c, x, y, w, h, 2);
        else
            for(int32_t i = x + 1; i < x + w - 1; i += 2) {
                canvas_draw_dot(c, i, y);
                canvas_draw_dot(c, i, y + h - 1);
            }
        canvas_draw_str_aligned(c, x + w / 2, y + 8, AlignCenter, AlignBottom, text);
    }
}

static void seite_mehr(Canvas* c, const MeUi* ui) {
    const MeStatus* st = &ui->d->st;
    kopfzeile(c, ui, "MoveEye");
    canvas_set_font(c, FontSecondary);
    char z[64], a[12];

    /* Temperatur + CO */
    int32_t x = txt(c, 0, 19, "Temp ");
    me_zehntel_text(a, sizeof(a), st->temp_dc);
    x = txt(c, x, 19, a);
    if(st->temp_dc != ME_UNBEKANNT) {
        x = sym_grad(c, x + 1, 19);
        txt(c, x, 19, "C");
    }
    if(st->co_ppm != ME_UNBEKANNT)
        snprintf(z, sizeof(z), "CO %d ppm", st->co_ppm);
    else
        snprintf(z, sizeof(z), "CO -");
    canvas_draw_str_aligned(c, W, 19, AlignRight, AlignBottom, z);

    /* Wetter */
    snprintf(z, sizeof(z), "Wetter: %s", st->wetter[0] ? st->wetter : "keine Warnung");
    kuerzen(c, z, W);
    canvas_draw_str(c, 0, 28, z);

    /* Akku + Laden / Solar */
    if(st->akku != ME_UNBEKANNT)
        snprintf(z, sizeof(z), "Akku %d%%%s", st->akku, st->laedt == 1 ? " laedt" : "");
    else
        snprintf(z, sizeof(z), "Akku -");
    canvas_draw_str(c, 0, 37, z);
    me_zehntel_text(a, sizeof(a), st->solar_dw);
    if(st->solar_dw != ME_UNBEKANNT)
        snprintf(z, sizeof(z), "Solar %s W", a);
    else
        snprintf(z, sizeof(z), "Solar -");
    canvas_draw_str_aligned(c, W, 37, AlignRight, AlignBottom, z);

    /* Störungen */
    if(st->stoerungen[0]) {
        snprintf(z, sizeof(z), "Stoerung: %s", st->stoerungen);
        kuerzen(c, z, W - 8);
        canvas_draw_str(c, 8, 46, z);
        /* Warnzeichen */
        canvas_draw_line(c, 0, 46, 3, 39);
        canvas_draw_line(c, 3, 39, 6, 46);
        canvas_draw_line(c, 0, 46, 6, 46);
        canvas_draw_dot(c, 3, 42);
        canvas_draw_dot(c, 3, 43);
    } else {
        canvas_draw_str(c, 0, 46, st->gueltig ? "Keine Stoerungen" : "Stoerungen: -");
    }

    /* Symbole Aufnahme / Gäste / Licht */
    schalter(c, 0, 46, "Aufnahme", st->aufn);
    schalter(c, 48, 40, "Gaeste", st->gaeste);
    schalter(c, 90, 38, "Licht", st->licht);
}

/* ---------------------------------------------------------------- Listen */

static void titel(Canvas* c, const char* t) {
    canvas_set_font(c, FontPrimary);
    canvas_draw_str(c, 0, 9, t);
    canvas_draw_line(c, 0, 11, W - 1, 11);
}

/* Liste mit Auswahl; zeigt 4 Zeilen, Bildlaufleiste rechts */
static void liste(Canvas* c, const char* const* zeilen, uint8_t n, uint8_t pos, uint8_t markiert) {
    canvas_set_font(c, FontSecondary);
    const uint8_t sichtbar = 4;
    uint8_t erste = 0;
    if(pos >= sichtbar) erste = pos - sichtbar + 1;
    for(uint8_t i = 0; i < sichtbar && erste + i < n; i++) {
        uint8_t k = erste + i;
        int32_t y = 13 + i * 12;
        char z[40];
        snprintf(z, sizeof(z), "%s%s", k == markiert ? "* " : "", zeilen[k]);
        kuerzen(c, z, W - 12);
        if(k == pos) {
            canvas_draw_rbox(c, 0, y, W - 5, 11, 2);
            canvas_set_color(c, ColorWhite);
            canvas_draw_str(c, 3, y + 8, z);
            canvas_set_color(c, ColorBlack);
        } else {
            canvas_draw_str(c, 3, y + 8, z);
        }
    }
    if(n > sichtbar) {
        /* Bildlaufleiste */
        canvas_draw_line(c, W - 2, 13, W - 2, 62);
        int32_t h = 50 * sichtbar / n;
        if(h < 4) h = 4;
        int32_t y = 13 + (50 - h) * pos / (n - 1);
        canvas_draw_box(c, W - 3, y, 3, h);
    }
}

static void seite_menu(Canvas* c, const MeUi* ui) {
    const MeStatus* st = &ui->d->st;
    titel(c, "Bedienung");
    static char z_modus[24], z_licht[20], z_gaeste[24];
    snprintf(z_modus, sizeof(z_modus), "Modus: %s  >", st->gueltig ? me_modus_text(st->modus) : "?");
    snprintf(z_licht, sizeof(z_licht), "Licht: %s", st->licht == 1 ? "an" : st->licht == 0 ? "aus" : "?");
    snprintf(
        z_gaeste, sizeof(z_gaeste), "Gaeste erwartet: %s", st->gaeste == 1 ? "ja" : st->gaeste == 0 ? "nein" : "?");
    const char* zeilen[MeMenuAnzahl] = {
        z_modus, z_licht, z_gaeste, "Kopf steuern  >", "Kopf zu Ziel  >", "Funk-Klingeln  >", "Info  >"};
    liste(c, zeilen, MeMenuAnzahl, ui->menu_pos, 255);
}

static void seite_modus(Canvas* c, const MeUi* ui) {
    titel(c, "Modus");
    const char* zeilen[3] = {"Aus", "Wachsam", "Voll"};
    uint8_t aktiv = 255;
    if(ui->d->st.gueltig && ui->d->st.modus != MeModusUnbekannt) aktiv = (uint8_t)(ui->d->st.modus - MeModusAus);
    liste(c, zeilen, 3, ui->modus_pos, aktiv);
    canvas_set_font(c, FontSecondary);
    canvas_draw_str_aligned(c, W - 6, 63, AlignRight, AlignBottom, "OK = setzen");
}

static void seite_ziele(Canvas* c, const MeUi* ui) {
    titel(c, "Kopf zu Ziel");
    const MeDaten* d = ui->d;
    if(!d->dirs_n) {
        canvas_set_font(c, FontSecondary);
        canvas_draw_str(c, 0, 26, "Keine Ziele von MoveEye.");
        canvas_draw_str(c, 0, 37, "Ziele in MoveEye festlegen");
        canvas_draw_str(c, 0, 48, "(Kopf > feste Richtungen).");
        return;
    }
    const char* zeilen[ME_DIRS_MAX];
    for(uint8_t i = 0; i < d->dirs_n; i++) zeilen[i] = d->dirs[i];
    liste(c, zeilen, d->dirs_n, ui->ziel_pos, 255);
}

/* Steuerkreuz: ein Druck = ein Schritt */
static void pfeil(Canvas* c, int32_t cx, int32_t cy, int dx, int dy, bool aktiv) {
    /* Feld 15 × 15 um (cx, cy), Dreieck darin */
    int32_t x = cx - 7, y = cy - 7;
    if(aktiv)
        canvas_draw_rbox(c, x, y, 15, 15, 2);
    else
        canvas_draw_rframe(c, x, y, 15, 15, 2);
    if(aktiv) canvas_set_color(c, ColorWhite);
    CanvasDirection dir = dx < 0 ? CanvasDirectionRightToLeft :
                          dx > 0 ? CanvasDirectionLeftToRight :
                          dy < 0 ? CanvasDirectionBottomToTop :
                                   CanvasDirectionTopToBottom;
    /* Dreieck: Spitze in Pfeilrichtung */
    int32_t bx = cx - dx * 2, by = cy - dy * 2;
    canvas_draw_triangle(c, bx, by, 7, 4, dir);
    canvas_set_color(c, ColorBlack);
}

static void seite_kopf(Canvas* c, const MeUi* ui) {
    titel(c, "Kopf steuern");
    const int32_t cx = 26, cy = 38;
    pfeil(c, cx, cy - 16, 0, -1, ui->kopf_dy < 0);
    pfeil(c, cx, cy + 16, 0, 1, ui->kopf_dy > 0);
    pfeil(c, cx - 16, cy, -1, 0, ui->kopf_dx < 0);
    pfeil(c, cx + 16, cy, 1, 0, ui->kopf_dx > 0);
    canvas_draw_disc(c, cx, cy, 2);
    canvas_set_font(c, FontSecondary);
    canvas_draw_str(c, 54, 24, "Pfeil = 1 Schritt");
    canvas_draw_str(c, 54, 35, "Halten = weiter");
    canvas_draw_str(c, 54, 46, "OK = Ziele");
    canvas_draw_str(c, 54, 57, "Zurueck = fertig");
}

static void seite_info(Canvas* c, const MeUi* ui) {
    const MeDaten* d = ui->d;
    titel(c, "Info");
    canvas_set_font(c, FontSecondary);
    char z[40];
    snprintf(z, sizeof(z), "App %s", ME_APP_VERSION);
    canvas_draw_str(c, 0, 22, z);
    snprintf(z, sizeof(z), "Bluetooth: %s", ui->verbunden ? "verbunden" : "wartet");
    canvas_draw_str(c, 0, 32, z);
    snprintf(z, sizeof(z), "Status alle %u s", (unsigned)d->cf_status_s);
    canvas_draw_str(c, 0, 42, z);
    char a[12];
    me_zehntel_text(a, sizeof(a), (int32_t)((d->cf_alarm_ms + 50) / 100));
    snprintf(z, sizeof(z), "Alarm in unter %s s", a);
    canvas_draw_str(c, 0, 52, z);
    canvas_draw_str(c, 0, 62, "Einstellen in MoveEye");
}

/* ---------------------------------------------------------------- Funk-Klingeln (Paket 2) */

static void seite_klingeln(Canvas* c, const MeUi* ui) {
    titel(c, "Funk-Klingeln");
    static char z[ME_RF_MAX + 1][ME_RF_NAME_LEN + 8];
    const char* zeilen[ME_RF_MAX + 1];
    uint8_t n = ui->kl ? ui->kl->n : 0;
    for(uint8_t i = 0; i < n; i++) {
        const MeKlingel* k = &ui->kl->k[i];
        /* Band dazu: 433 / 868 */
        snprintf(z[i], sizeof(z[i]), "%s  %lu", k->name, (unsigned long)(k->freq / 1000000UL));
        zeilen[i] = z[i];
    }
    zeilen[n] = "+ Neu anlernen";
    liste(c, zeilen, n + 1, ui->kl_pos > n ? n : ui->kl_pos, 255);
    if(n == 0) {
        canvas_set_font(c, FontSecondary);
        canvas_draw_str(c, 0, 37, "Noch keine Klingel.");
        canvas_draw_str(c, 0, 48, "OK = Klingel anlernen");
        canvas_draw_str(c, 0, 59, "(nur fester Code)");
    } else if(n < 3) {
        canvas_set_font(c, FontSecondary);
        canvas_draw_str_aligned(c, W - 6, 63, AlignRight, AlignBottom, "OK = laeuten");
    }
}

static void seite_lernen(Canvas* c, const MeUi* ui) {
    titel(c, "Klingel anlernen");
    canvas_set_font(c, FontSecondary);
    char z[40];
    snprintf(z, sizeof(z), "Neu: %s", ui->lern_name && ui->lern_name[0] ? ui->lern_name : "-");
    kuerzen(c, z, W);
    canvas_draw_str(c, 0, 22, z);
    canvas_set_font(c, FontPrimary);
    canvas_draw_str(c, 0, 34, "Taste der Klingel");
    canvas_draw_str(c, 0, 45, "jetzt druecken");
    canvas_set_font(c, FontSecondary);
    char f[16];
    me_rf_freq_text(f, sizeof(f), ui->lern_freq);
    /* «Funkwellen» neben der Frequenz, damit man sieht: er hört */
    snprintf(z, sizeof(z), "hoert %s", f);
    canvas_draw_str(c, 0, 55, z);
    uint8_t phase = (uint8_t)(ui->lern_rest_s % 3);
    for(uint8_t i = 0; i <= phase; i++) canvas_draw_circle(c, W - 8, 50, 2 + i * 3);
    snprintf(z, sizeof(z), "noch %u s", (unsigned)ui->lern_rest_s);
    canvas_draw_str(c, 0, 63, z);
    canvas_draw_str_aligned(c, W, 63, AlignRight, AlignBottom, "Zurueck=Abbruch");
}

static void fenster_rf(Canvas* c, const MeUi* ui) {
    canvas_set_color(c, ColorWhite);
    canvas_draw_rbox(c, 2, 4, W - 4, 56, 3);
    canvas_set_color(c, ColorBlack);
    canvas_draw_rframe(c, 2, 4, W - 4, 56, 3);
    canvas_set_font(c, FontPrimary);
    char z[40];
    snprintf(z, sizeof(z), "%s", me_rf_err_text(ui->rf_fehler));
    kuerzen(c, z, W - 10);
    canvas_draw_str_aligned(c, 64, 16, AlignCenter, AlignBottom, z);
    canvas_set_font(c, FontSecondary);
    const char* a = "";
    const char* b = "";
    switch(ui->rf_fehler) {
    case MeRfErrRolling:
        a = "Wechselnder Code: die";
        b = "Firmware sendet ihn nicht";
        break;
    case MeRfErrNoSend:
        a = "Diesen festen Code kann";
        b = "die Firmware nicht senden";
        break;
    case MeRfErrRegion:
        a = "Band in deiner Region";
        b = "nicht erlaubt";
        break;
    case MeRfErrTimeout:
        a = "Naeher hin, Taste";
        b = "laenger druecken";
        break;
    default:
        break;
    }
    canvas_draw_str_aligned(c, 64, 27, AlignCenter, AlignBottom, a);
    canvas_draw_str_aligned(c, 64, 37, AlignCenter, AlignBottom, b);
    if(ui->rf_detail && ui->rf_detail[0]) {
        snprintf(z, sizeof(z), "(%s)", ui->rf_detail);
        kuerzen(c, z, W - 10);
        canvas_draw_str_aligned(c, 64, 47, AlignCenter, AlignBottom, z);
    }
    canvas_draw_str_aligned(c, 64, 57, AlignCenter, AlignBottom, "OK = verstanden");
}

/* ---------------------------------------------------------------- Fenster obendrauf */

static void fenster_alarm(Canvas* c, const MeUi* ui) {
    const MeAlarm* a = &ui->d->al;
    canvas_set_color(c, ColorBlack);
    canvas_draw_box(c, 0, 0, W, H);
    canvas_set_color(c, ColorWhite);
    canvas_set_font(c, FontPrimary);
    canvas_draw_str_aligned(c, 64, 10, AlignCenter, AlignBottom, "! ALARM !");
    char z[48];
    if(a->richtung[0])
        snprintf(z, sizeof(z), "%s bei %s", me_art_text(a->art), a->richtung);
    else
        snprintf(z, sizeof(z), "%s", me_art_text(a->art));
    kuerzen(c, z, W - 4);
    canvas_draw_str_aligned(c, 64, 25, AlignCenter, AlignBottom, z);
    canvas_set_font(c, FontSecondary);
    if(a->text[0]) {
        snprintf(z, sizeof(z), "%s", a->text);
        kuerzen(c, z, W - 4);
        canvas_draw_str_aligned(c, 64, 37, AlignCenter, AlignBottom, z);
    }
    me_vor_text(z, sizeof(z), (int32_t)ui->alarm_vor_s);
    canvas_draw_str_aligned(c, 64, 47, AlignCenter, AlignBottom, z);
    canvas_draw_rframe(c, 30, 51, 68, 12, 2);
    canvas_draw_str_aligned(c, 64, 60, AlignCenter, AlignBottom, "OK = gesehen");
    canvas_set_color(c, ColorBlack);
}

static void fenster_getrennt(Canvas* c) {
    canvas_set_color(c, ColorWhite);
    canvas_draw_rbox(c, 6, 14, W - 12, 38, 3);
    canvas_set_color(c, ColorBlack);
    canvas_draw_rframe(c, 6, 14, W - 12, 38, 3);
    canvas_draw_rframe(c, 7, 15, W - 14, 36, 3);
    canvas_set_font(c, FontPrimary);
    canvas_draw_str_aligned(c, 64, 27, AlignCenter, AlignBottom, "Keine Verbindung");
    canvas_set_font(c, FontSecondary);
    canvas_draw_str_aligned(c, 64, 38, AlignCenter, AlignBottom, "Warte auf MoveEye ...");
    canvas_draw_str_aligned(c, 64, 48, AlignCenter, AlignBottom, "OK = neu verbinden");
}

/* ---------------------------------------------------------------- Einstieg */

void me_ui_draw(Canvas* c, const MeUi* ui) {
    canvas_clear(c);
    canvas_set_color(c, ColorBlack);
    if(ui->alarm_offen) {
        fenster_alarm(c, ui);
        return;
    }
    switch(ui->seite) {
    case MeSeiteMehr: seite_mehr(c, ui); break;
    case MeSeiteMenu: seite_menu(c, ui); break;
    case MeSeiteModus: seite_modus(c, ui); break;
    case MeSeiteKopf: seite_kopf(c, ui); break;
    case MeSeiteZiele: seite_ziele(c, ui); break;
    case MeSeiteInfo: seite_info(c, ui); break;
    case MeSeiteKlingeln: seite_klingeln(c, ui); break;
    case MeSeiteLernen: seite_lernen(c, ui); break;
    case MeSeiteStart:
    default: seite_start(c, ui); break;
    }
    if(ui->rf_fehler != MeRfOk)
        fenster_rf(c, ui);
    else if(ui->getrennt && ui->seite != MeSeiteKlingeln && ui->seite != MeSeiteLernen)
        fenster_getrennt(c); /* Klingeln gehen auch ohne MoveEye */
    else
        hinweis(c, ui->hinweis);
}
