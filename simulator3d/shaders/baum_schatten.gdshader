// Grafik «Bäume nah» (22.12.2026, scripts/baeume.gd): the old crown parts (cones / balls) only throw the shadow of the tree.
// Drawn smaller round their own axis, so the leaf / needle cards outside stand in the sun and only the far side and the
// inside of the crown are in its shadow (with the full size every card was inside its own shadow: black trees).
shader_type spatial;
render_mode unshaded;

uniform float k = 0.55;

void vertex() {
	VERTEX.xz *= k;
}

void fragment() {
	ALBEDO = vec3(0.0);
}
