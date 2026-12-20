// unsichtbar (Fell-Schalen von maggie_modell.gd: Nase und Augen bekommen keine Schale)
shader_type spatial;
render_mode unshaded, cull_back, depth_draw_never, shadows_disabled;

void fragment() {
	discard;
}
