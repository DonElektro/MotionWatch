extends RefCounted
## «7 Licht Ultra» (Besitzer 21.12.2026, Idee 9): die Stufe über «Hoch», nur für starke PCs mit Vulkan. grafik_hoch.gd schaltet
## zuerst alles von Hoch ein und ruft dann apply(); remove_high() nimmt alles wieder zurück (Werte über h._keep, die globalen
## Einstellungen des RenderingServer hier in remove()). Normal (HP) und Lite (Pi) bleiben unverändert.
##
## Ultra gegenüber Hoch:
##   * globale Beleuchtung (SDFGI) in voller Auflösung, 6 statt 4 Kaskaden (reicht weiter), feinere Zellen, mehr Strahlen
##   * bessere Schatten: Schattenkarte 8192, weichste Filter (PCSS), Schatten bis 400 m statt 150 m
##   * Volumen-Nebel feiner (Gitter 160 × 128 statt 64 × 64) und bis 400 m statt 120 m, mit Filter; Dunst über dem Tal
##     (grafik_natur.gd) und Lichtstrahlen in der Dämmerung
##   * SSAO / SSIL «Ultra», Spiegelungen mit 128 Schritten und rauen Flächen in hoher Qualität
##   * höhere Sichtweite: alles mit Sichtweite (Bäume, Steine, Gelände-Stufen) 1,6 × weiter, feinere Modell-Stufen (LOD)
##   * Kanten: MSAA 4× + TAA in der grossen Ansicht (die Kamerabilder für MoveEye bleiben wie bei Hoch)

const WEIT := 1.6                      # Sichtweite × (Bäume, Steine, Gelände)

static var _vis := {}                  # GeometryInstance3D-ID -> [WeakRef, begin, end]
static var _scene := ""
static var _on := false


static func apply(h, env: Environment, viewport: Viewport) -> void:
	_on = true
	var main = h.main
	h._keep(env, "sdfgi_cascades", 6)
	h._keep(env, "sdfgi_min_cell_size", 0.2)
	h._keep(env, "sdfgi_y_scale", Environment.SDFGI_Y_SCALE_100_PERCENT)
	h._keep(env, "sdfgi_bounce_feedback", 0.55)
	RenderingServer.gi_set_use_half_resolution(false)
	RenderingServer.environment_set_sdfgi_ray_count(RenderingServer.ENV_SDFGI_RAY_COUNT_64)
	h._keep(env, "volumetric_fog_length", 400.0)
	h._keep(env, "volumetric_fog_detail_spread", 1.6)
	h._keep(env, "volumetric_fog_anisotropy", 0.65)
	RenderingServer.environment_set_volumetric_fog_volume_size(160, 128)
	RenderingServer.environment_set_volumetric_fog_filter_active(true)
	RenderingServer.environment_set_ssao_quality(RenderingServer.ENV_SSAO_QUALITY_ULTRA, true, 0.5, 2, 50.0, 300.0)
	RenderingServer.environment_set_ssil_quality(RenderingServer.ENV_SSIL_QUALITY_ULTRA, true, 0.5, 4, 50.0, 300.0)
	RenderingServer.environment_set_ssr_roughness_quality(RenderingServer.ENV_SSR_ROUGHNESS_QUALITY_HIGH)
	h._keep(env, "ssr_max_steps", 128)
	var sun: DirectionalLight3D = main.sun
	h._keep(sun, "directional_shadow_max_distance", 400.0)
	h._keep(sun, "directional_shadow_split_1", 0.05)
	h._keep(sun, "directional_shadow_split_2", 0.15)
	h._keep(sun, "directional_shadow_split_3", 0.4)
	h._keep(sun, "directional_shadow_fade_start", 0.9)
	RenderingServer.directional_shadow_atlas_set_size(8192, true)
	RenderingServer.directional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_ULTRA)
	RenderingServer.positional_soft_shadow_filter_set_quality(RenderingServer.SHADOW_QUALITY_SOFT_ULTRA)
	h._keep(viewport, "msaa_3d", Viewport.MSAA_4X)
	h._keep(viewport, "mesh_lod_threshold", 0.5)
	_weiter(main)


static func remove(_h) -> void:
	if not _on:
		return
	_on = false
	RenderingServer.environment_set_sdfgi_ray_count(int(ProjectSettings.get_setting("rendering/global_illumination/sdfgi/probe_ray_count", 1)))
	RenderingServer.environment_set_volumetric_fog_volume_size(int(ProjectSettings.get_setting("rendering/environment/volumetric_fog/volume_size", 64)),
			int(ProjectSettings.get_setting("rendering/environment/volumetric_fog/volume_depth", 64)))
	RenderingServer.environment_set_volumetric_fog_filter_active(bool(ProjectSettings.get_setting("rendering/environment/volumetric_fog/use_filter", true)))
	RenderingServer.environment_set_ssao_quality(int(ProjectSettings.get_setting("rendering/environment/ssao/quality", 2)), true, 0.5, 2, 50.0, 300.0)
	RenderingServer.environment_set_ssil_quality(int(ProjectSettings.get_setting("rendering/environment/ssil/quality", 2)), true, 0.5, 4, 50.0, 300.0)
	RenderingServer.environment_set_ssr_roughness_quality(int(ProjectSettings.get_setting("rendering/environment/screen_space_reflection/roughness_quality", 1)))
	RenderingServer.directional_shadow_atlas_set_size(4096, true)
	_zurueck()


static func tick(h, env: Environment, twilight: float, gf: float, weather_fog: float) -> void:
	"""alle 0,5 s nach Hoch: etwas mehr Luft (Lichtstrahlen in der Dämmerung); neue Szene = Sichtweite neu"""
	# der Nebel reicht 400 m statt 120 m: pro Meter dünner, sonst ist schon mittags die halbe Ferne weiss (Bild 22.12.2026)
	env.volumetric_fog_density = 0.0005 + 0.002 * twilight + weather_fog * 0.3 + 0.004 * gf
	if str(h.main.scene) != _scene:
		_weiter(h.main)


static func _weiter(main) -> void:
	"""Sichtweite: Anfang und Ende jedes Sichtbereichs × WEIT (Paare aus nah / fern bleiben so lückenlos)"""
	_zurueck()
	_scene = str(main.scene)
	for n in main.find_children("*", "GeometryInstance3D", true, false):
		var g := n as GeometryInstance3D
		if g.visibility_range_end <= 0.0 and g.visibility_range_begin <= 0.0:
			continue
		_vis[g.get_instance_id()] = [weakref(g), g.visibility_range_begin, g.visibility_range_end]
		g.visibility_range_begin *= WEIT
		g.visibility_range_end *= WEIT


static func _zurueck() -> void:
	for k in _vis:
		var e: Array = _vis[k]
		var g = e[0].get_ref()
		if g != null:
			g.visibility_range_begin = e[1]
			g.visibility_range_end = e[2]
	_vis.clear()


static func info() -> Dictionary:
	return {"an": _on, "weiter": _vis.size()}
