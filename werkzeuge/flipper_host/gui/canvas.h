/* Ersatz für <gui/canvas.h> der Flipper-Firmware – nur für den PC (Test und Vorschau).
 *
 * Gleiche Namen und Typen wie in applications/services/gui/canvas.h der Firmware 1.5.1, aber nur die Funktionen,
 * die flipper/moveeye_app/me_ui.c braucht. Zwei Umsetzungen:
 *   canvas_stub.c  – ohne Schriften (Text 5 px pro Zeichen), zählt Zeichnungen ausserhalb von 128 × 64 (gcc-Test)
 *   canvas_u8g2.c  – mit u8g2 und den echten Flipper-Schriften (Vorschau-PNG, werkzeuge/flipper_vorschau.py)
 */
#pragma once

#include <stdbool.h>
#include <stddef.h>
#include <stdint.h>

typedef enum {
    ColorWhite = 0x00,
    ColorBlack = 0x01,
    ColorXOR = 0x02,
} Color;

typedef enum {
    FontPrimary,
    FontSecondary,
    FontKeyboard,
    FontBigNumbers,
    FontTotalNumber,
} Font;

typedef enum {
    AlignLeft,
    AlignRight,
    AlignTop,
    AlignBottom,
    AlignCenter,
} Align;

typedef enum {
    CanvasDirectionLeftToRight,
    CanvasDirectionTopToBottom,
    CanvasDirectionRightToLeft,
    CanvasDirectionBottomToTop,
} CanvasDirection;

typedef struct Canvas Canvas;

void canvas_clear(Canvas* canvas);
void canvas_set_color(Canvas* canvas, Color color);
void canvas_set_font(Canvas* canvas, Font font);
void canvas_draw_str(Canvas* canvas, int32_t x, int32_t y, const char* str);
void canvas_draw_str_aligned(Canvas* canvas, int32_t x, int32_t y, Align horizontal, Align vertical, const char* str);
uint16_t canvas_string_width(Canvas* canvas, const char* str);
void canvas_draw_dot(Canvas* canvas, int32_t x, int32_t y);
void canvas_draw_box(Canvas* canvas, int32_t x, int32_t y, size_t width, size_t height);
void canvas_draw_frame(Canvas* canvas, int32_t x, int32_t y, size_t width, size_t height);
void canvas_draw_rbox(Canvas* canvas, int32_t x, int32_t y, size_t width, size_t height, size_t radius);
void canvas_draw_rframe(Canvas* canvas, int32_t x, int32_t y, size_t width, size_t height, size_t radius);
void canvas_draw_line(Canvas* canvas, int32_t x1, int32_t y1, int32_t x2, int32_t y2);
void canvas_draw_circle(Canvas* canvas, int32_t x, int32_t y, size_t radius);
void canvas_draw_disc(Canvas* canvas, int32_t x, int32_t y, size_t radius);
void canvas_draw_triangle(Canvas* canvas, int32_t x, int32_t y, size_t base, size_t height, CanvasDirection dir);

/* nur PC: neue Leinwand, Bildpuffer (1024 Byte, Seiten wie das Flipper-Display), Anzahl Warnungen */
Canvas* host_canvas_neu(void);
const uint8_t* host_canvas_puffer(Canvas* canvas);
int host_canvas_warnungen(Canvas* canvas);
void host_canvas_frei(Canvas* canvas);
