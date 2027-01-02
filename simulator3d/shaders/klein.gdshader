// Kleine Objekte (Nr. haeuser-4, scripts/klein_netz.gd, klein_streu.gd): Steine, Zapfen, Laub, Blumen, Schilf, Töpfe. Alles mit einem
// Schattierer, damit je Art nur ein Zeichenaufruf nötig ist.
// Vertex-Farbe (sRGB, mal Farbe der Instanz), Alpha = Höhe im Wind (0 = steht still); UV.x = 1 Pflanze, 0 fest (Schnee liegt obenauf); UV.y = so viel weniger Schnee.
// Am Rand der Sichtweite werden die Dinge einzeln kleiner, im tiefen Schnee verschwinden Pflanzen einzeln.
shader_type spatial;
render_mode cull_disabled;
#include "res://shaders/pflanzen_wind.gdshaderinc"
#include "res://shaders/schnee_teile.gdshaderinc"

uniform sampler2D noise_tex : repeat_enable;
uniform float fade_far = 30.0;
uniform vec2 morph = vec2(4.0, 7.0);     // m: dazwischen wird die feine Form zur groben (CUSTOM0), kein Sprung
uniform float wind = 3.0;
uniform float schnee_zeit = 0.0;         // Bergtal im Winter: Schnee liegt dort ohne Wetter-Wert
uniform float snow_amount = 0.0;
uniform float wet = 0.0;
varying vec3 wp;
varying vec3 wn;

void vertex() {
	vec3 w = (MODEL_MATRIX * vec4(0.0, 0.0, 0.0, 1.0)).xyz;
	float rnd = fract(sin(dot(w.xz, vec2(12.9898, 78.233))) * 43758.5453);
	float weg = length(w - CAMERA_POSITION_WORLD);
	VERTEX = mix(VERTEX, CUSTOM0.xyz, smoothstep(morph.x, morph.y, weg));
	float th = smoothstep(fade_far * 0.6, fade_far, weg);
	VERTEX *= smoothstep(th * 1.25 - 0.2, th * 1.25 + 0.0001, rnd * 0.95 + 0.05);
	float s = sin(1.6 * pf_t() + 0.04 * pf_w() + w.x * 0.7 + w.z * 0.5) * (0.02 + 0.004 * pf_ruhe(wind)) * COLOR.a * 4.0 * pflanzen_wind.z;
	VERTEX.x += s;
	VERTEX.z += s * 0.6;
	float sd = schnee_deckung(CAMERA_VISIBLE_LAYERS) * UV.x;
	if (sd > 0.0) {
		VERTEX *= 1.0 - smoothstep(rnd * 0.45, rnd * 0.45 + 0.5, sd);
	}
	wp = (MODEL_MATRIX * vec4(VERTEX, 1.0)).xyz;
	wn = normalize((MODEL_MATRIX * vec4(NORMAL, 0.0)).xyz);
}

void fragment() {
	if (!FRONT_FACING) {
		NORMAL = -NORMAL;                 // beide Seiten gleich hell
	}
	float f = texture(noise_tex, wp.xz * 1.9 + wp.y * 0.9).r;
	float g = texture(noise_tex, wp.xz * 0.37 + wp.y * 0.21).r;
	// heller als die Farbe selbst und die Seiten etwas nach oben gewendet (wie fels_objekt.gdshader): sonst stünden kleine Dinge bei hoher
	// Sonne fast schwarz im hellen Gras
	vec3 c = pow(COLOR.rgb, vec3(2.2)) * mix(1.5 * (0.72 + 0.35 * f + 0.25 * g), 1.75 * (0.9 + 0.2 * f), UV.x);
	NORMAL = normalize(NORMAL + (VIEW_MATRIX * vec4(0.0, 0.9, 0.0, 0.0)).xyz);
	// (auch an den Seiten etwas Schnee: Steine und Holz standen sonst schwarz im Weissen)
	float oben = mix(0.3 + 0.7 * smoothstep(0.35, 0.7, wn.y + (g - 0.5) * 0.3), 0.8, UV.x) * (1.0 - UV.y);
	ALBEDO = mix(min(c, vec3(0.7)) * (1.0 - 0.35 * wet), vec3(0.9, 0.92, 0.95), max(snow_amount, schnee_zeit) * oben);
	ROUGHNESS = mix(0.95, 0.55, wet);
	SPECULAR = 0.15;
	BACKLIGHT = c * 0.35 * UV.x;
}
