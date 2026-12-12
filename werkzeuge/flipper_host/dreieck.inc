/* canvas_draw_triangle wie in applications/services/gui/canvas.c (Firmware 1.5.1) */
void canvas_draw_triangle(Canvas* canvas, int32_t x, int32_t y, size_t base, size_t height, CanvasDirection dir) {
    int32_t b = (int32_t)base / 2, h = (int32_t)height - 1;
    if(dir == CanvasDirectionBottomToTop) {
        canvas_draw_line(canvas, x - b, y, x + b, y);
        canvas_draw_line(canvas, x - b, y, x, y - h);
        canvas_draw_line(canvas, x, y - h, x + b, y);
    } else if(dir == CanvasDirectionTopToBottom) {
        canvas_draw_line(canvas, x - b, y, x + b, y);
        canvas_draw_line(canvas, x - b, y, x, y + h);
        canvas_draw_line(canvas, x, y + h, x + b, y);
    } else if(dir == CanvasDirectionRightToLeft) {
        canvas_draw_line(canvas, x, y - b, x, y + b);
        canvas_draw_line(canvas, x, y - b, x - h, y);
        canvas_draw_line(canvas, x - h, y, x, y + b);
    } else if(dir == CanvasDirectionLeftToRight) {
        canvas_draw_line(canvas, x, y - b, x, y + b);
        canvas_draw_line(canvas, x, y - b, x + h, y);
        canvas_draw_line(canvas, x + h, y, x, y + b);
    }
}
