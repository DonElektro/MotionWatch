// Grafik «Bäume nah» (21.12.2026): the sway of a single branch, the same for the bark (rinde.gdshader) and the leaf cards
// (baum_karten.gdshader) - continuous in space, so a card stays on its branch. p = point (world), c = centre of the crown,
// a = wind / 60 (km/h), d = wind direction (x, z), aw = beat of the wind (pf_w() / 60, pflanzen_wind.gdshaderinc: include that first). The tips of long branches bob and swing more than the parts near the trunk.
vec3 ast_sway(vec3 p, vec3 c, float a, vec2 d, float aw) {
	vec2 r = p.xz - c.xz;
	float rl = length(r);
	float amp = a * 0.14 * clamp(rl / 2.5, 0.0, 1.4);
	float ph = dot(p, vec3(0.61, 0.37, 0.53)) * 1.3;
	float s = sin(2.1 * pf_t() + aw + ph) + 0.5 * sin(3.7 * pf_t() + aw + ph * 1.7);
	vec2 rd = rl > 0.01 ? r / rl : vec2(0.0);
	return vec3(rd.x * 0.3 + d.x * 0.5, 0.8, rd.y * 0.3 + d.y * 0.5) * s * amp;
}
