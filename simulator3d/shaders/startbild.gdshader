shader_type canvas_item;
// Startbildschirm «Zwei Welten» (gamen_start.gd, Nr. sim-70): zwei Bilder, schräg geteilt, in einem Zug gemalt.
// Links Abendrot mit ziehendem Nebel und Funken, rechts die Nacht mit laufenden Messkreisen. zeit steht auf schwachen Geräten still.

uniform sampler2D links : source_color, filter_linear;
uniform sampler2D rechts : source_color, filter_linear;
uniform bool da_l = false;             // sonst nur Farbverläufe (Fassungen ohne die Bilder)
uniform bool da_r = false;
uniform vec4 feld_l = vec4(0.0, 0.0, 1.0, 1.0);   // Ausschnitt des Schirms für dieses Bild (Ort, Grösse; 0 … 1)
uniform vec4 feld_r = vec4(0.0, 0.0, 1.0, 1.0);
uniform vec4 bild_l = vec4(0.0, 0.0, 1.0, 1.0);   // welcher Teil des Bildes dort liegt
uniform vec4 bild_r = vec4(0.0, 0.0, 1.0, 1.0);
uniform vec2 schirm = vec2(1280.0, 720.0);
uniform bool hoch = false;             // hochkant: übereinander
uniform float teil = 0.5;              // wo geteilt wird
uniform float schraeg = 0.10;
uniform float wahl = 0.5;              // 0 = links gewählt, 1 = rechts
uniform vec2 auge = vec2(0.75, 0.42);  // Mitte der Messkreise (Schirm, 0 … 1)
uniform vec4 ziel = vec4(0.0);          // Rahmen um den erkannten Besuch (Ort, Grösse; 0 … 1), Grösse 0 = keiner
uniform float zeit = 0.0;

float zufall(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float rauschen(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(zufall(i), zufall(i + vec2(1.0, 0.0)), f.x), mix(zufall(i + vec2(0.0, 1.0)), zufall(i + vec2(1.0, 1.0)), f.x), f.y);
}

vec3 abend(vec2 uv, float an) {
	vec2 q = (uv - feld_l.xy) / feld_l.zw;
	vec3 c = mix(vec3(0.24, 0.16, 0.36), vec3(0.96, 0.52, 0.22), smoothstep(0.0, 0.75, q.y));
	if (da_l) {
		c = texture(links, bild_l.xy + q * bild_l.zw).rgb;
	}
	float h = schirm.x / schirm.y;
	float n = rauschen(vec2(uv.x * h * 2.2 - zeit * 0.05, uv.y * 5.0)) * 0.6 + rauschen(vec2(uv.x * h * 5.0 - zeit * 0.09, uv.y * 11.0)) * 0.4;
	c = mix(c, vec3(1.0, 0.80, 0.62), smoothstep(0.42, 0.9, n) * smoothstep(0.30, 0.62, q.y) * (1.0 - smoothstep(0.70, 1.0, q.y)) * 0.42);
	for (int k = 0; k < 2; k++) {                          // Funken steigen auf
		float g = 9.0 + float(k) * 5.0;
		vec2 p = vec2(uv.x * h, uv.y) * g + vec2(sin(zeit * 0.4 + uv.y * 6.0) * 0.15, zeit * (0.35 + float(k) * 0.2));
		vec2 z = floor(p);
		float r = zufall(z + float(k) * 17.0);
		vec2 m = vec2(0.5) + (vec2(zufall(z + 3.1), zufall(z + 7.7)) - 0.5) * 0.7;
		float d = length(fract(p) - m);
		c += vec3(1.0, 0.62, 0.25) * step(0.80, r) * smoothstep(0.07, 0.0, d) * (0.55 + 0.45 * sin(zeit * 2.0 + r * 40.0)) * smoothstep(0.15, 0.6, q.y) * (0.5 + 0.5 * an);
	}
	return c;
}

vec3 nacht(vec2 uv, float an) {
	vec2 q = (uv - feld_r.xy) / feld_r.zw;
	vec3 c = mix(vec3(0.03, 0.06, 0.16), vec3(0.07, 0.15, 0.27), q.y);
	if (da_r) {
		c = texture(rechts, bild_r.xy + q * bild_r.zw).rgb;
	}
	vec2 v = (uv - auge) * schirm / min(schirm.x, schirm.y);
	float d = length(v);
	float ring = 0.0;
	for (int k = 0; k < 3; k++) {                          // drei Kreise laufen hinaus
		float r = fract(zeit * 0.12 + float(k) / 3.0);
		ring += smoothstep(0.006, 0.0, abs(d - 0.06 - r * 0.55)) * (1.0 - r) * 0.8;
	}
	float w = atan(v.y, v.x);
	float s = fract((w - zeit * 0.6) / 6.2831853);
	ring += smoothstep(0.80, 1.0, s) * 0.16 * (1.0 - smoothstep(0.45, 0.61, d)) * smoothstep(0.04, 0.10, d);
	c += vec3(0.35, 0.78, 1.0) * ring * (0.45 + 0.55 * an);
	if (ziel.z > 0.0) {
		vec2 mitte = ziel.xy + ziel.zw * 0.5;
		vec2 zu = (mitte - auge) * schirm;                 // Lichtkegel vom Auge zum Besuch
		vec2 p = (uv - auge) * schirm;
		float l = dot(p, normalize(zu)) / length(zu);
		float quer = abs(dot(p, vec2(-normalize(zu).y, normalize(zu).x)));
		float breit = ziel.w * schirm.y * 0.55 * l;
		c += vec3(0.30, 0.62, 0.85) * step(0.05, l) * smoothstep(1.15, 0.95, l) * smoothstep(breit, breit * 0.6, quer) * (0.10 + 0.12 * an);
		vec2 r = abs(uv - mitte) * schirm - ziel.zw * schirm * 0.5;      // vier grüne Ecken
		float rand = max(r.x, r.y);
		float dick = max(2.0, schirm.y * 0.0032);
		vec2 ecke = abs(uv - mitte) / (ziel.zw * 0.5);
		float an_ecke = step(0.55, ecke.x) * step(0.72, ecke.y);
		c = mix(c, vec3(0.30, 0.95, 0.45), step(abs(rand), dick) * an_ecke * (0.6 + 0.4 * an) * (0.85 + 0.15 * sin(zeit * 3.0)));
	}
	return c;
}

void fragment() {
	vec2 uv = UV;
	float l = hoch ? uv.y - teil - schraeg * (0.5 - uv.x) : uv.x - teil - schraeg * (0.5 - uv.y);
	float px = (hoch ? schirm.y : schirm.x);
	float seite = smoothstep(-0.75, 0.75, l * px);
	float an_l = 1.0 - wahl;
	vec3 c;
	if (l * px < 0.75) {
		c = abend(uv, an_l) * mix(0.52, 1.08, an_l);
	}
	if (l * px > -0.75) {
		vec3 r = nacht(uv, wahl) * mix(0.52, 1.12, wahl);
		c = l * px > 0.75 ? r : mix(c, r, seite);
	}
	c = mix(c, vec3(1.0), smoothstep(3.0, 1.5, abs(l * px)) * 0.95);           // die Trennlinie
	c *= 1.0 - 0.35 * smoothstep(0.62, 1.0, uv.y) - 0.25 * smoothstep(0.16, 0.0, uv.y);   // oben und unten dunkler: Schrift lesbar
	COLOR = vec4(c, 1.0);
}
