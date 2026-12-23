// Bach mit Strömung (grafik_natur.gd, «5 Wasser», 21.12.2026; nicht in Lite): die Wellen wandern bachab (schneller, wo es
// steil ist), Schaum über Stufen und am Ufer, im Flachen der Grund (Steine), in der Mitte tiefer und dunkler grünlich.
// UV = (quer in m, längs in m), UV2 = (-1 linkes Ufer … 1 rechtes Ufer, steil 0 … 1). Winter: Eis und Schnee wie bisher (grau-weiss, matt).
shader_type spatial;
render_mode cull_disabled;

uniform sampler2D noise_tex : repeat_enable, filter_linear_mipmap;
uniform sampler2D wellen : hint_normal, repeat_enable, filter_linear_mipmap;
uniform float winter = 0.0;
uniform vec3 tiefe_farbe = vec3(0.05, 0.1, 0.085);   // Kapitel 7: türkiser
uniform float tempo = 1.0;
uniform float spiegel = 0.0;          // (nicht mehr gebraucht; grafik_natur.gd setzt es weiter)
uniform float gl = 1.0;
uniform vec3 sonne_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 sonne_licht : source_color = vec3(0.0);
uniform int helfer_ebene = 128;       // main.HELPER_LAYER: nur die grosse Ansicht sieht sie -> nur dort fliesst der Bach
uniform vec3 sky_top : source_color = vec3(0.25, 0.45, 0.8);
uniform vec3 sky_hor : source_color = vec3(0.7, 0.78, 0.88);

varying vec2 rs;

void vertex() {
	rs = UV2;
}

void fragment() {
	vec2 p = UV;
	float mid = 1.0 - abs(rs.x);                           // 0 Ufer … 1 Mitte
	float steil = rs.y;
	// natürliches Ufer: ausgefranster Rand statt gerader Kante (das Band ist dafür etwas breiter)
	float ufer = texture(noise_tex, p * 0.21 + vec2(0.17)).r * 0.34 + texture(noise_tex, p * 0.9).r * 0.12;
	if (mid < ufer - 0.1) {
		discard;
	}
	// weiches Ufer: aussen ein nasser dunkler Rand (Erde, Kies), dann ganz flaches Wasser mit sichtbarem Grund
	float nass = 1.0 - smoothstep(ufer - 0.1, ufer + 0.02, mid);
	mid = clamp((mid - ufer + 0.02) * 1.35, 0.0, 1.0);
	if (winter > 0.5) {
		float n = texture(noise_tex, p * 0.3).r;
		ALBEDO = mix(vec3(0.62, 0.67, 0.7), vec3(0.86, 0.9, 0.93), smoothstep(0.3, 0.7, n));
		ROUGHNESS = 0.55;
	} else {
		// die Kameras von MoveEye sehen den Bach still (keine künstliche Bewegung im Bild, wie bisher): Zeit nur in der grossen Ansicht
		float tz = (int(CAMERA_VISIBLE_LAYERS) & helfer_ebene) != 0 ? TIME : 0.0;
		float v = tempo * (0.9 + 3.2 * steil);             // m/s bachab
		// zwei Phasen (nichts dehnt sich mit der Zeit): jede Welle lebt eine Weile und blendet über
		float ph = fract(tz * 0.12);
		float ph2 = fract(tz * 0.12 + 0.5);
		float wa = abs(ph * 2.0 - 1.0);
		vec2 o1 = vec2(0.0, -ph * v * 8.3);
		vec2 o2 = vec2(0.37, -ph2 * v * 8.3 + 0.61);
		// Wellen: zwei Oktaven, gegeneinander verschoben und verschieden schnell, entlang der Strömung gestreckt; dazu feine
		// Kräusel quer dazu - nichts wiederholt sich als gleich grosse Flecken
		vec2 dv = (texture(noise_tex, p * 0.07).rg - 0.5) * 0.9;                // die Stromlinien schlängeln leicht
		vec2 pa = p + dv;
		vec3 n1 = mix(texture(wellen, (pa + o1) * vec2(0.23, 0.071)).rgb, texture(wellen, (pa + o2) * vec2(0.23, 0.071)).rgb, wa);
		vec3 n2 = mix(texture(wellen, (pa * 1.0 + o1 * 1.6) * vec2(0.61, 0.19) + vec2(0.31, 0.57)).rgb,
				texture(wellen, (pa * 1.0 + o2 * 1.6) * vec2(0.61, 0.19) + vec2(0.31, 0.57)).rgb, wa);
		vec3 n3 = texture(wellen, (p + vec2(o1.y * 0.11, o1.y * 0.6)) * vec2(1.37, 0.83) + vec2(0.7, 0.13)).rgb;
		vec3 nm = normalize((n1 + n2 * 0.8 + n3 * 0.45) / 2.25 * 2.0 - 1.0);
		float nk = (0.55 + 1.1 * steil) * (1.0 - 0.7 * nass);     // (Band ohne Tangenten: Normale direkt, liegt flach)
		vec3 nw = normalize(vec3(nm.x * nk, 1.0, nm.y * nk));
		NORMAL = normalize((VIEW_MATRIX * MODEL_MATRIX * vec4(nw, 0.0)).xyz);
		// der Grund: Steine und Kies, durch die Wellen leicht verschoben (Brechung); nasser Stein ist dunkler und satter
		vec2 pg = p + nm.xy * 0.12;
		// (Ursache der «Kacheln», Runde 3: der Grund war ein Schwellwert auf EINEM Rauschen = zweifarbige, gleich grosse Zellen.
		// Jetzt stufenlos aus drei verschieden grossen, gegeneinander gedrehten Lagen, längs gestreckt, wenig Kontrast)
		float st = texture(noise_tex, pg * vec2(0.93, 0.31)).r;
		float st2 = texture(noise_tex, vec2(pg.x * 0.8 + pg.y * 0.6, pg.y * 0.8 - pg.x * 0.6) * vec2(2.3, 0.9) + vec2(0.3)).r;
		float st3 = texture(noise_tex, pg.yx * vec2(1.7, 5.1) + vec2(0.61, 0.17)).r;
		float sk = st * 0.45 + st2 * 0.35 + st3 * 0.2;
		vec3 bed = mix(vec3(0.13, 0.12, 0.1), vec3(0.24, 0.225, 0.19), sk) * (0.9 + 0.2 * st3);
		float deep = smoothstep(0.1, 0.9, mid);
		// klares Bergwasser: im Flachen sieht man den Grund, in der Mitte wird es grünlich und dunkler (nie schwarz)
		vec3 w = mix(bed * vec3(0.8, 0.9, 0.82), tiefe_farbe, deep * 0.62);
		// Schaum: über Stufen in langen Fäden, die mitziehen; schmale Säume am Ufer; kleine Schleppen hinter Steinen
		float f = mix(texture(noise_tex, (p + o1 * 1.15) * vec2(1.6, 0.11)).r, texture(noise_tex, (p + o2 * 1.15) * vec2(1.6, 0.11)).r, wa);
		float f2 = mix(texture(noise_tex, (p * 1.4 + o1 * 1.4 + vec2(0.5, 0.0)) * vec2(1.1, 0.16)).r, texture(noise_tex, (p * 1.4 + o2 * 1.4 + vec2(0.5, 0.0)) * vec2(1.1, 0.16)).r, wa);
		float ff = f * 0.6 + f2 * 0.4;
		float foam = smoothstep(0.64 - 0.14 * steil, 0.84 - 0.12 * steil, ff) * smoothstep(0.08, 0.55, steil) * 0.8;
		foam += smoothstep(0.14, 0.0, mid) * smoothstep(0.52, 0.72, f2) * 0.45;             // am Ufer
		foam += smoothstep(0.66, 0.8, st2) * smoothstep(0.5, 0.7, f) * 0.3 * (1.0 - deep * 0.5);   // hinter Steinen
		foam = clamp(foam, 0.0, 1.0);
		foam *= 1.0 - nass;
		vec3 rand = vec3(0.075, 0.066, 0.052) * (0.7 + 0.6 * st2);     // nasse Erde und Kies am Rand
		ALBEDO = mix(mix(w, vec3(0.86, 0.89, 0.9), foam), rand, nass);
		ROUGHNESS = mix(mix(0.06, 0.6, foam), 0.5, nass);           // glatt: kleine funkelnde Glanzlichter statt heller Flächen
		SPECULAR = 0.5;                                        // der Himmel im Spiegel kommt von der Umgebung (flach gesehen hell)
		// etwas Himmelslicht im Wasser selbst (nicht schwarz im Schatten)
		EMISSION = w * (sky_hor * 0.3 + sky_top * 0.2) * 0.4 * (1.0 - foam) * (1.0 - nass);
	}
	METALLIC = 0.0;
}
