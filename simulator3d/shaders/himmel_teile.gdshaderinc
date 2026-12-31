// Gemeinsame Teile des neuen Himmels (himmel.gdshader): Farbe des Himmels, Dämmerung, Sonne, Mond, Sterne, Milchstrasse.
// Aus sky.gdshader übernommen, damit der Himmel hinter den neuen Wolken gleich hell und gleich gefärbt bleibt.
uniform vec3 top_color : source_color = vec3(0.25, 0.45, 0.8);
uniform vec3 horizon_color : source_color = vec3(0.7, 0.78, 0.88);
uniform vec3 ground_color : source_color = vec3(0.1, 0.12, 0.08);
uniform float energy = 1.0;
uniform float cloud_cover = 0.3;
uniform float night = 0.0;
uniform float moon_phase = 0.5;
uniform vec3 moon_dir = vec3(0.0, -1.0, 0.0);
uniform float moon_vis = 0.0;
uniform float star_vis = 0.0;
uniform float star_lim = 1.0;
uniform mat3 star_rot = mat3(1.0);
uniform float milky = 0.0;
uniform float dusk_band = 0.0;
uniform float atmo = 1.0;
uniform float dunst = 0.3;
uniform vec3 sonne_dir = vec3(0.0, 1.0, 0.0);
uniform vec3 sonne_licht : source_color = vec3(1.0);              // Farbe der Sonne in der Höhe der Wolken
uniform vec3 sonne_farbe : source_color = vec3(1.0);              // Farbe der Sonnenscheibe (das Licht der Szene)
uniform float sonne_an = 0.0;                                     // Stärke der Sonnenscheibe

float hash3(vec3 p) {
	p = fract(p * 0.3183099 + vec3(0.71, 0.113, 0.419));
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float hash2(vec2 p) {
	return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453);
}

float vnoise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	f = f * f * (3.0 - 2.0 * f);
	float a = hash2(i), b = hash2(i + vec2(1.0, 0.0)), c = hash2(i + vec2(0.0, 1.0)), d = hash2(i + vec2(1.0, 1.0));
	return mix(mix(a, b, f.x), mix(c, d, f.x), f.y);
}

float fbm(vec2 p) {
	float s = 0.0, a = 0.5;
	for (int i = 0; i < 5; i++) {
		s += a * vnoise(p);
		p = p * 2.03 + vec2(1.7, 9.2);
		a *= 0.5;
	}
	return s;
}

vec3 himmel_grund(vec3 d) {
	float h = d.y;
	vec3 col;
	if (h >= 0.0) {
		col = mix(horizon_color, top_color, pow(clamp(h, 0.0, 1.0), 0.45));
	} else {
		col = mix(horizon_color, ground_color, clamp(-h * 5.0, 0.0, 1.0));
	}
	if (dusk_band > 0.001) {
		float toward = sonne_an > 0.001 ? 0.55 + 0.45 * max(dot(normalize(d.xz + vec2(1e-4)), normalize(sonne_dir.xz + vec2(1e-4))), 0.0) : 0.7;
		vec3 dusk = mix(vec3(1.0, 0.78, 0.4) * (0.55 + 0.45 * toward), vec3(0.36, 0.43, 0.54), smoothstep(0.0, 0.4, max(h, 0.0)));
		col = mix(col, dusk * max(energy, 0.25) * 0.9, dusk_band * 0.85 * step(-0.02, h));
	}
	vec3 atmo_add = vec3(0.0);                               // (nach «energy» dazu: Glühen, blaue Stunde)
	if (atmo > 0.001) {
		// Himmelsfarbe nach dem Sonnenstand: tagsüber am Horizont heller Dunst, um die Sonne Glanz (Mie); in der Dämmerung über
		// der Sonne Gelb-Orange-Rot, gegenüber der rosa Gürtel über dem blaugrauen Erdschatten
		vec3 sd3 = normalize(sonne_dir);
		float se = sd3.y;
		float hp = max(h, 0.0);
		float toward = 0.5 + 0.5 * dot(normalize(d.xz + vec2(1e-5)), normalize(sd3.xz + vec2(1e-5)));
		float tw = smoothstep(0.3, 0.02, se) * smoothstep(-0.2, -0.03, se);           // Dämmerung (Sonne ~ -11° … 17°)
		float dayk = smoothstep(-0.1, 0.15, se);
		vec3 a0 = col;
		vec3 g0 = vec3(0.0);
		// Dunst am Horizont (tagsüber weisslich, abends warm)
		vec3 haze = mix(vec3(0.78, 0.84, 0.9), vec3(1.0, 0.72, 0.45), tw) * dayk * max(energy, 0.2);
		a0 = mix(a0, haze, dunst * exp(-hp * 9.0) * 0.55 * (1.0 - cloud_cover * 0.6));
		if (se < 0.3) {                       // nur Dämmerung: am Tag ist alles davon 0
		// Glühen über der Sonne: unten rot, darüber orange, gelb
		float low = exp(-hp * mix(9.0, 4.0, toward));
		vec3 glow = mix(vec3(0.95, 0.28, 0.08), vec3(1.0, 0.62, 0.25), smoothstep(0.0, 0.12, hp));
		glow = mix(glow, vec3(1.0, 0.85, 0.55), smoothstep(0.1, 0.35, hp));
		g0 += glow * tw * pow(toward, 2.5) * low * 0.75 * (1.0 - cloud_cover * 0.75) * smoothstep(-0.2, -0.08, se) * step(-0.02, h);
		// blaue Stunde: der Himmel oben bleibt nach Sonnenuntergang noch tiefblau
		g0 += vec3(0.04, 0.08, 0.19) * smoothstep(-0.2, -0.03, se) * smoothstep(0.12, -0.02, se) * (0.5 + 0.5 * hp) * (1.0 - cloud_cover * 0.6) * step(-0.02, h);
		// Gegendämmerung: rosa Gürtel (Venusgürtel) über dem Erdschatten, nur knapp vor / nach dem Sonnenuntergang
		float anti = pow(1.0 - toward, 2.0);
		float belt_h = 0.05 + 0.25 * clamp(-se * 3.0, 0.0, 0.6);
		float belt = smoothstep(belt_h - 0.06, belt_h, hp) * (1.0 - smoothstep(belt_h + 0.02, belt_h + 0.2, hp));
		float shade = 1.0 - smoothstep(0.0, belt_h - 0.03, hp);
		float tw2 = smoothstep(0.12, 0.0, se) * smoothstep(-0.16, -0.01, se);
		g0 += vec3(0.32, 0.17, 0.22) * belt * anti * tw2 * 0.8 * (1.0 - cloud_cover * 0.7);
		a0 = mix(a0, vec3(0.2, 0.24, 0.36) * max(energy, 0.3), shade * anti * tw2 * 0.45 * (1.0 - cloud_cover * 0.7));
		}
		// Glanz um die Sonne (auch tagsüber, Dunst)
		float sdot = max(dot(d, sd3), 0.0);
		if (sdot > 0.4) {
			a0 += sonne_licht * (pow(sdot, 12.0) * 0.12 + pow(sdot, 90.0) * 0.18) * dunst * (1.0 - cloud_cover * 0.8) * step(-0.05, h);
		}
		col = mix(col, a0, atmo);
		atmo_add = g0 * atmo;
	}
	if (sonne_an > 0.0) {
		float sd = dot(d, normalize(sonne_dir));
		if (sd > 0.2) {
		float disk = smoothstep(0.99955, 0.99975, sd);
		float halo = pow(max(sd, 0.0), 300.0) * 0.8 + pow(max(sd, 0.0), 24.0) * 0.18;
		float hz = pow(max(sd, 0.0), 6.0) * 0.25 * (1.0 - clamp(h * 3.0, 0.0, 1.0));
		col += sonne_farbe * (disk * 12.0 + halo + hz) * sonne_an * (1.0 - cloud_cover * 0.85);
		}
	}
	col *= energy;
	col += atmo_add;
	col += vec3(0.010, 0.016, 0.034) * night * (0.4 + 0.6 * clamp(h * 2.0, 0.0, 1.0)) * (1.0 - cloud_cover * 0.5);
	return col;
}

// Mond, Sterne, Milchstrasse (kommen hinter den Wolken)
vec3 himmel_nacht(vec3 d) {
	float h = d.y;
	vec3 col = vec3(0.0);
	vec3 mdir = normalize(moon_dir);
	if (moon_vis > 0.0 && mdir.y > -0.03) {
		float md = dot(d, mdir);
		float mdisk = smoothstep(0.99965, 0.9998, md);
		vec3 mr = normalize(cross(mdir, vec3(0.0, 1.0, 0.0)) + vec3(1e-4));
		vec3 mu = cross(mr, mdir);
		vec3 off = d - md * mdir;
		float mx = dot(off, mr) / 0.0195, my = dot(off, mu) / 0.0195;
		float lit = 0.5 - 0.5 * cos(moon_phase * 6.2832);              // lit part of the disk
		float edge = (1.0 - 2.0 * lit) * sqrt(max(0.0, 1.0 - my * my));
		float sx = moon_phase < 0.5 ? mx : -mx;                          // waxing: lit on the right
		mdisk *= mix(0.04, 1.0, smoothstep(edge - 0.08, edge + 0.08, sx));
		float mv = moon_vis;
		float mlit = mix(0.15, 1.0, lit);              // a thin crescent glows less round itself
		col += vec3(0.85, 0.88, 0.95) * mdisk * 1.6 * mv * (1.0 - cloud_cover) * step(-0.01, h) + vec3(0.4, 0.45, 0.6) * pow(max(md, 0.0), 120.0) * 0.12 * mv * mlit * (1.0 - 0.6 * cloud_cover);
	}
	if (h > 0.0 && star_vis > 0.002) {
		// stars: small dots that twinkle a little, only at night and where there are no clouds
		vec3 p = (star_rot * d) * 220.0;
		vec3 cell = floor(p);
		float r = hash3(cell);
		float thr = mix(0.9993, 0.993, clamp(star_lim, 0.0, 1.0));      // light pollution / twilight: only the bright ones
		float star = step(thr, r) * smoothstep(0.5, 0.0, length(fract(p) - 0.5)) * (0.35 + 2.6 * pow((r - 0.993) / 0.007, 3.0));
		// (no twinkling: a camera does not see it, and it would look like movement)
		float sv = star_vis;
		col += vec3(0.9, 0.93, 1.0) * star * sv * smoothstep(0.02, 0.2, h) * 2.2;
		if (milky > 0.01) {
			// the Milky Way: a soft band along a great circle, patchy (dust lanes), with many faint stars in it
			float bd = dot(d, normalize(vec3(0.42, 0.55, 0.72)));
			float band = exp(-bd * bd / 0.018);
			float cloud = fbm(vec2(atan(d.z, d.x) * 4.0, bd * 9.0)) ;
			float lane = smoothstep(0.35, 0.75, fbm(vec2(atan(d.z, d.x) * 7.0 + 3.0, bd * 22.0)));
			vec3 q = d * 520.0;
			float r2 = hash3(floor(q));
			float fs = step(0.975, r2) * smoothstep(0.5, 0.0, length(fract(q) - 0.5)) * 0.6;
			float mk = milky * night * (1.0 - cloud_cover) * smoothstep(0.02, 0.25, h);
			col += (vec3(0.55, 0.6, 0.75) * band * cloud * (1.0 - 0.6 * lane) * 0.05 + vec3(0.85, 0.9, 1.0) * fs * band * 1.4) * mk;
		}
	}
	return col;
}
