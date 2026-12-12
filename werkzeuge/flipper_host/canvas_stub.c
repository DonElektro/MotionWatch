/* Leinwand ohne Schriften für den gcc-Test (werkzeuge/flipper_app_test.py).
 * Text: 6 px (FontPrimary) bzw. 4 px (sonst) pro Zeichen, Höhe 8 bzw. 7 px – nur grob, aber genug, um Zeichnungen
 * ausserhalb von 128 × 64 und kaputte Zeiger zu finden. Jede Zeichnung ausserhalb = eine Warnung. */
#include <gui/canvas.h>

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct Canvas {
    uint8_t buf[1024];
    Color farbe;
    Font schrift;
    int warn;
};

static void warnung(Canvas* c, const char* was, int32_t x, int32_t y) {
    c->warn++;
    if(c->warn <= 20) fprintf(stderr, "  ausserhalb: %s bei %d,%d\n", was, (int)x, (int)y);
}

static void px(Canvas* c, int32_t x, int32_t y) {
    if(x < 0 || x > 127 || y < 0 || y > 63) {
        warnung(c, "Punkt", x, y);
        return;
    }
    uint8_t* b = &c->buf[(y / 8) * 128 + x];
    uint8_t m = (uint8_t)(1u << (y % 8));
    if(c->farbe == ColorBlack) *b |= m;
    else if(c->farbe == ColorWhite) *b &= (uint8_t)~m;
    else *b ^= m;
}

Canvas* host_canvas_neu(void) {
    Canvas* c = calloc(1, sizeof(Canvas));
    c->farbe = ColorBlack;
    return c;
}
const uint8_t* host_canvas_puffer(Canvas* c) { return c->buf; }
int host_canvas_warnungen(Canvas* c) { return c->warn; }
void host_canvas_frei(Canvas* c) { free(c); }

void canvas_clear(Canvas* c) { memset(c->buf, 0, sizeof(c->buf)); }
void canvas_set_color(Canvas* c, Color f) { c->farbe = f; }
void canvas_set_font(Canvas* c, Font f) {
    if(f >= FontTotalNumber) abort();
    c->schrift = f;
}

uint16_t canvas_string_width(Canvas* c, const char* s) {
    if(!s) return 0;
    return (uint16_t)(strlen(s) * (c->schrift == FontPrimary ? 6 : 4));
}

static int32_t hoehe(Canvas* c) { return c->schrift == FontPrimary ? 8 : 7; }

void canvas_draw_str(Canvas* c, int32_t x, int32_t y, const char* s) {
    if(!s) return;
    for(const unsigned char* p = (const unsigned char*)s; *p; p++)
        if(*p > 0x7e) warnung(c, "Zeichen ausserhalb ASCII", x, y);
    int32_t w = canvas_string_width(c, s);
    if(w == 0) return;
    if(x < 0 || x + w > 128 + 1 || y - hoehe(c) < -1 || y > 64) warnung(c, s, x, y);
    /* Text als Linie auf der Grundlinie (genug für den Test) */
    for(int32_t i = 0; i < w - 1; i++)
        if(x + i >= 0 && x + i < 128 && y - 1 >= 0 && y - 1 < 64) px(c, x + i, y - 1);
}

void canvas_draw_str_aligned(Canvas* c, int32_t x, int32_t y, Align h, Align v, const char* s) {
    if(!s) return;
    int32_t w = canvas_string_width(c, s);
    if(h == AlignRight) x -= w;
    else if(h == AlignCenter) x -= w / 2;
    else if(h != AlignLeft) abort();
    if(v == AlignTop) y += hoehe(c);
    else if(v == AlignCenter) y += hoehe(c) / 2;
    else if(v != AlignBottom) abort();
    canvas_draw_str(c, x, y, s);
}

void canvas_draw_dot(Canvas* c, int32_t x, int32_t y) { px(c, x, y); }

void canvas_draw_box(Canvas* c, int32_t x, int32_t y, size_t w, size_t h) {
    for(size_t j = 0; j < h; j++)
        for(size_t i = 0; i < w; i++) px(c, x + (int32_t)i, y + (int32_t)j);
}

void canvas_draw_frame(Canvas* c, int32_t x, int32_t y, size_t w, size_t h) {
    if(!w || !h) return;
    for(size_t i = 0; i < w; i++) {
        px(c, x + (int32_t)i, y);
        px(c, x + (int32_t)i, y + (int32_t)h - 1);
    }
    for(size_t j = 1; j + 1 < h; j++) {
        px(c, x, y + (int32_t)j);
        px(c, x + (int32_t)w - 1, y + (int32_t)j);
    }
}

void canvas_draw_rbox(Canvas* c, int32_t x, int32_t y, size_t w, size_t h, size_t r) {
    (void)r;
    canvas_draw_box(c, x, y, w, h);
}
void canvas_draw_rframe(Canvas* c, int32_t x, int32_t y, size_t w, size_t h, size_t r) {
    (void)r;
    canvas_draw_frame(c, x, y, w, h);
}

void canvas_draw_line(Canvas* c, int32_t x1, int32_t y1, int32_t x2, int32_t y2) {
    int32_t dx = abs(x2 - x1), sx = x1 < x2 ? 1 : -1;
    int32_t dy = -abs(y2 - y1), sy = y1 < y2 ? 1 : -1;
    int32_t err = dx + dy;
    for(;;) {
        px(c, x1, y1);
        if(x1 == x2 && y1 == y2) break;
        int32_t e2 = 2 * err;
        if(e2 >= dy) { err += dy; x1 += sx; }
        if(e2 <= dx) { err += dx; y1 += sy; }
    }
}

void canvas_draw_circle(Canvas* c, int32_t x, int32_t y, size_t r) {
    int32_t rr = (int32_t)r;
    px(c, x - rr, y); px(c, x + rr, y); px(c, x, y - rr); px(c, x, y + rr);
}
void canvas_draw_disc(Canvas* c, int32_t x, int32_t y, size_t r) {
    int32_t rr = (int32_t)r;
    canvas_draw_box(c, x - rr, y - rr, 2 * r + 1, 2 * r + 1);
}

#include "dreieck.inc"
