/* Leinwand mit u8g2 und den echten Flipper-Schriften (Vorschau, werkzeuge/flipper_vorschau.py).
 * Gleiche Aufrufe wie applications/services/gui/canvas.c der Firmware 1.5.1 (Schriften: helvB08 / haxrcorp4089 /
 * profont11 / profont22, Text mit u8g2_DrawUTF8, Ausrichtung über Breite und Ascent). Braucht lib/u8g2 der Firmware. */
#include <gui/canvas.h>
#include <u8g2.h>

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

struct Canvas {
    u8g2_t fb;
    int warn;
};

static const u8x8_display_info_t anzeige = {
    .tile_width = 16,
    .tile_height = 8,
    .default_x_offset = 0,
    .flipmode_x_offset = 4,
    .pixel_width = 128,
    .pixel_height = 64};

static uint8_t anzeige_cb(u8x8_t* u8x8, uint8_t msg, uint8_t arg_int, void* arg_ptr) {
    (void)arg_int;
    (void)arg_ptr;
    if(msg == U8X8_MSG_DISPLAY_SETUP_MEMORY) u8x8_d_helper_display_setup_memory(u8x8, &anzeige);
    return 1;
}

static uint8_t nichts_cb(u8x8_t* u8x8, uint8_t msg, uint8_t arg_int, void* arg_ptr) {
    (void)u8x8; (void)msg; (void)arg_int; (void)arg_ptr;
    return 1;
}

static uint8_t puffer[1024];

Canvas* host_canvas_neu(void) {
    Canvas* c = calloc(1, sizeof(Canvas));
    u8g2_SetupDisplay(&c->fb, anzeige_cb, u8x8_cad_001, nichts_cb, nichts_cb);
    u8g2_SetupBuffer(&c->fb, puffer, 8, u8g2_ll_hvline_vertical_top_lsb, U8G2_R0);
    u8g2_ClearBuffer(&c->fb);
    canvas_set_color(c, ColorBlack);
    canvas_set_font(c, FontSecondary);
    return c;
}
const uint8_t* host_canvas_puffer(Canvas* c) { return u8g2_GetBufferPtr(&c->fb); }
int host_canvas_warnungen(Canvas* c) { return c->warn; }
void host_canvas_frei(Canvas* c) { free(c); }

void canvas_clear(Canvas* c) { u8g2_ClearBuffer(&c->fb); }
void canvas_set_color(Canvas* c, Color color) { u8g2_SetDrawColor(&c->fb, color); }

void canvas_set_font(Canvas* c, Font font) {
    u8g2_SetFontMode(&c->fb, 1);
    if(font == FontPrimary) u8g2_SetFont(&c->fb, u8g2_font_helvB08_tr);
    else if(font == FontSecondary) u8g2_SetFont(&c->fb, u8g2_font_haxrcorp4089_tr);
    else if(font == FontKeyboard) u8g2_SetFont(&c->fb, u8g2_font_profont11_mr);
    else if(font == FontBigNumbers) u8g2_SetFont(&c->fb, u8g2_font_profont22_tn);
    else abort();
}

static void pruefe_text(Canvas* c, int32_t x, int32_t y, const char* s) {
    int32_t w = u8g2_GetUTF8Width(&c->fb, s);
    int32_t a = u8g2_GetAscent(&c->fb);
    for(const unsigned char* p = (const unsigned char*)s; *p; p++)
        if(*p > 0x7e) {
            c->warn++;
            fprintf(stderr, "  Zeichen ausserhalb ASCII (fehlt in der Flipper-Schrift): «%s»\n", s);
            break;
        }
    if(x < 0 || x + w > 129 || y - a < 0 || y > 64) {
        c->warn++;
        fprintf(stderr, "  Text ragt hinaus: «%s» bei %d,%d (Breite %d)\n", s, (int)x, (int)y, (int)w);
    }
}

void canvas_draw_str(Canvas* c, int32_t x, int32_t y, const char* s) {
    if(!s) return;
    pruefe_text(c, x, y, s);
    u8g2_DrawUTF8(&c->fb, x, y, s);
}

void canvas_draw_str_aligned(Canvas* c, int32_t x, int32_t y, Align h, Align v, const char* s) {
    if(!s) return;
    if(h == AlignRight) x -= u8g2_GetUTF8Width(&c->fb, s);
    else if(h == AlignCenter) x -= u8g2_GetUTF8Width(&c->fb, s) / 2;
    else if(h != AlignLeft) abort();
    if(v == AlignTop) y += u8g2_GetAscent(&c->fb);
    else if(v == AlignCenter) y += u8g2_GetAscent(&c->fb) / 2;
    else if(v != AlignBottom) abort();
    pruefe_text(c, x, y, s);
    u8g2_DrawUTF8(&c->fb, x, y, s);
}

uint16_t canvas_string_width(Canvas* c, const char* s) {
    if(!s) return 0;
    return u8g2_GetUTF8Width(&c->fb, s);
}

void canvas_draw_dot(Canvas* c, int32_t x, int32_t y) { u8g2_DrawPixel(&c->fb, x, y); }
void canvas_draw_box(Canvas* c, int32_t x, int32_t y, size_t w, size_t h) { u8g2_DrawBox(&c->fb, x, y, w, h); }
void canvas_draw_frame(Canvas* c, int32_t x, int32_t y, size_t w, size_t h) { u8g2_DrawFrame(&c->fb, x, y, w, h); }
void canvas_draw_rbox(Canvas* c, int32_t x, int32_t y, size_t w, size_t h, size_t r) {
    u8g2_DrawRBox(&c->fb, x, y, w, h, r);
}
void canvas_draw_rframe(Canvas* c, int32_t x, int32_t y, size_t w, size_t h, size_t r) {
    u8g2_DrawRFrame(&c->fb, x, y, w, h, r);
}
void canvas_draw_line(Canvas* c, int32_t x1, int32_t y1, int32_t x2, int32_t y2) {
    u8g2_DrawLine(&c->fb, x1, y1, x2, y2);
}
void canvas_draw_circle(Canvas* c, int32_t x, int32_t y, size_t r) {
    u8g2_DrawCircle(&c->fb, x, y, r, U8G2_DRAW_ALL);
}
void canvas_draw_disc(Canvas* c, int32_t x, int32_t y, size_t r) { u8g2_DrawDisc(&c->fb, x, y, r, U8G2_DRAW_ALL); }

#include "dreieck.inc"
