#@ MoveEye – Teil 639zzzzzzzzzzzzzn: Netzwerk-Kamera löschen = überall weg (Besitzer 20.12.2026: gelöschte Netzwerk-Kameras tauchten in «Alle Kameras» weiter auf) – ein Löschen über Einstellungen › Kameras (✕ auf der Karte, 440 cams_remove), über die Kamerawahl in den Einstellungen (530 «Netzwerk-Kamera entfernen», 210 source_remove) oder im Pi-Fenster (570) nimmt die Kamera aus ALLEN Listen (ip_sources, extra_cams, extra_cams_off, cam_paused, cam_names, cam_fov, cam_head, cam_turn, sim_prev_cams, source / sim_prev_source → auto, kopf_ov / thermal_source → leer); dazu einmalig beim ersten Start dieser Version alle Netzwerk-Kameras auf dem Gerät entfernen (CFG_MIGRATIONS, Marke ipcam_wipe_515_done). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, erkennung
#@ Einstieg: ip_cam_forget() (aufgerufen von 210 source_remove und 440 cams_remove), IP_CAM_REFS (spätere Teile hängen (Schlüssel, Art) an), _um_ipcam_wipe (CFG_MIGRATIONS)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/netzkamera_loeschen_test.py, ipcam_forget_selftest
#@ Entscheide: Löschen einer Netzwerk-Kamera nimmt sie aus allen Listen; einmalig alle Netzwerk-Kameras entfernen beim ersten Start der neuen Version (Besitzer 20.12.2026)
# ----------------------------------------------------------------------------
# Fehler (Besitzer 20.12.2026): Der ✕ auf der Karte einer Zusatzkamera (Einstellungen › Kameras, 520 → /api/cams remove → 440
# cams_remove) nahm eine Netzwerk-Kamera nur aus extra_cams - in ip_sources blieb sie, also zeigte die Kamerawahl (639zzi, Liste
# aus ip_sources) sie weiter unter «Alle Kameras». Umgekehrt nahm «Netzwerk-Kamera entfernen» (530 → /api/source remove → 210
# source_remove, Pi-Fenster 570) sie nur aus ip_sources, nicht aus extra_cams (die Zusatzkamera lief weiter) und den anderen Listen.
# Jetzt rufen beide ip_cam_forget(): eine Netzwerk-Kamera «url:<id>» verschwindet aus jeder Liste in IP_CAM_REFS.
# Listen statt Hüllen: ein späterer Teil, der eine Kamera unter ihrem Namen «url:<id>» speichert, hängt (Schlüssel, Art) an
# IP_CAM_REFS an - Art: "list" (Liste von Namen), "dict" (Name -> Wert), "auto" (einzelner Name -> "auto"), "empty" (-> ""),
# "prev" (sim_prev_cams {"cams": [...], "off": [...]}).
# Einmalig (Besitzer 20.12.2026, 19:36): beim ersten Start dieser Version ALLE Netzwerk-Kameras auf dem Gerät entfernen (mit allen
# Verweisen) - die alten Einträge waren nicht mehr sauber zu löschen. Marke ipcam_wipe_515_done (ab Werk True: ein neues Gerät hat
# nichts zu löschen; eine ältere Einstellungsdatei hat die Marke nicht). Danach neu eingerichtete Kameras bleiben.
# Hinweis: Eine exportierte Einstellungsdatei aus einer Version vor dieser hat die Marke ebenfalls nicht - beim Importieren werden
# ihre Netzwerk-Kameras deshalb auch entfernt (gleiche Regel).
# ----------------------------------------------------------------------------
IP_CAM_REFS = [("extra_cams", "list"), ("extra_cams_off", "list"), ("cam_paused", "list"), ("cam_names", "dict"),
               ("cam_fov", "dict"), ("cam_head", "dict"), ("cam_turn", "dict"), ("sim_prev_cams", "prev"),
               ("source", "auto"), ("sim_prev_source", "auto"), ("kopf_ov", "empty"), ("thermal_source", "empty")]

CFG.setdefault("ipcam_wipe_515_done", True)
DEFAULTS.setdefault("ipcam_wipe_515_done", True)


def ip_cam_forget(sid, save=True, log=True):
    """Remove the network camera <sid> («url:<sid>» or «<sid>») from ip_sources and every list in IP_CAM_REFS.
    Returns the keys changed (empty = nothing known). Re-assigns, never mutates (DEFAULTS share the lists).
    The caller (210 source_remove) switches the running main camera itself; extra cameras are re-applied here."""
    sid = str(sid or "")
    if sid.startswith("url:"):
        sid = sid[4:]
    if not sid:
        return []
    spec, changed = "url:" + sid, []
    old = [x for x in CFG.get("ip_sources") or [] if isinstance(x, dict) and x.get("id") == sid]
    if old:
        CFG["ip_sources"] = [x for x in CFG.get("ip_sources") or [] if not (isinstance(x, dict) and x.get("id") == sid)]
        changed.append("ip_sources")
    for key, kind in list(IP_CAM_REFS):
        v = CFG.get(key)
        if kind == "list" and isinstance(v, list) and spec in v:
            CFG[key] = [x for x in v if x != spec]
        elif kind == "dict" and isinstance(v, dict) and spec in v:
            CFG[key] = {k: x for k, x in v.items() if k != spec}
        elif kind == "prev" and isinstance(v, dict) and any(spec in (v.get(k) or []) for k in ("cams", "off")):
            CFG[key] = dict(v, **{k: [x for x in v.get(k) or [] if x != spec] for k in ("cams", "off") if isinstance(v.get(k), list)})
        elif kind in ("auto", "empty") and v == spec:
            CFG[key] = "auto" if kind == "auto" else ""
        else:
            continue
        changed.append(key)
    try:                                                     # 639zzi: the tile list and an open preview of it
        pv = KW["pv"].pop(spec, None)
        if pv is not None:
            pv.stop = True
        KW["list"] = ([], 0.0)
    except Exception:
        pass
    if not changed:
        return []
    if "extra_cams" in changed:
        try:
            cams_apply()
        except Exception as e:
            log_event("sys", f"Network camera removed: extra camera not stopped ({e})"[:150])
    if save:
        save_settings()
    if log:
        log_event("sys", f"Network camera removed from every list: {old[0].get('name') if old else spec}")
    return changed


def _um_ipcam_wipe(cfg_in):
    """Once (Besitzer 20.12.2026): a settings file of an older version (no «ipcam_wipe_515_done») loses every network camera."""
    try:
        if not isinstance(cfg_in, dict) or "ipcam_wipe_515_done" in cfg_in:
            return
        CFG["ipcam_wipe_515_done"] = True
        ids = [str(x.get("id")) for x in CFG.get("ip_sources") or [] if isinstance(x, dict) and x.get("id")]
        refs = set()                                         # also references to network cameras that are not in ip_sources any more
        for key, kind in IP_CAM_REFS:
            v = CFG.get(key)
            if isinstance(v, str):
                v = [v]
            elif isinstance(v, dict) and kind == "prev":
                v = list(v.get("cams") or []) + list(v.get("off") or [])
            for x in (v or []):
                if isinstance(x, str) and x.startswith("url:"):
                    refs.add(x[4:])
        for sid in ids + sorted(refs - set(ids)):
            ip_cam_forget(sid, save=False, log=False)
        CFG["ip_sources"] = []
        log_event("sys", f"Settings of an older version taken over: network cameras removed once ({len(ids)})")
        save_settings()
    except Exception as e:
        log_event("sys", f"Settings migration (639zzzzzzzzzzzzzn): {e}"[:150])


CFG_MIGRATIONS.append(_um_ipcam_wipe)


# ---- self-test ------------------------------------------------------------------------------------------------------------------------
def ipcam_forget_selftest():
    import copy
    keys = ["ip_sources", "ipcam_wipe_515_done"] + [k for k, _ in IP_CAM_REFS]
    keep = {k: copy.deepcopy(CFG.get(k)) for k in keys}
    calls = []
    g = globals()
    saved = {n: g[n] for n in ("save_settings", "cams_apply", "log_event")}
    try:
        g["save_settings"] = lambda *a, **k: calls.append("save")
        g["cams_apply"] = lambda *a, **k: calls.append("apply")
        g["log_event"] = lambda kind, text, *a, **k: calls.append(text)

        def setup():
            CFG.update(ip_sources=[{"id": "aa11", "name": "Tor", "url": "rtsp://u:geheim@10.0.0.9/x"},
                                   {"id": "bb22", "name": "Weg", "url": "rtsp://10.0.0.8/y"}],
                       extra_cams=["url:aa11", "usb:1", "url:bb22"], extra_cams_off=["url:aa11"], cam_paused=["url:aa11"],
                       cam_names={"url:aa11": "Tor 2", "usb:1": "U"}, cam_fov={"url:aa11": {"model": "own", "deg": 90}},
                       cam_head={"url:aa11": True}, cam_turn={"url:aa11": {"rot": "90"}},
                       sim_prev_cams={"cams": ["url:aa11", "usb:1"], "off": ["url:aa11"]}, source="url:aa11",
                       sim_prev_source="url:aa11", kopf_ov="url:aa11", thermal_source="")
        setup()
        ch = ip_cam_forget("url:aa11")
        assert [x["id"] for x in CFG["ip_sources"]] == ["bb22"], CFG["ip_sources"]
        assert CFG["extra_cams"] == ["usb:1", "url:bb22"] and CFG["extra_cams_off"] == [] and CFG["cam_paused"] == []
        assert CFG["cam_names"] == {"usb:1": "U"} and CFG["cam_fov"] == {} and CFG["cam_head"] == {} and CFG["cam_turn"] == {}
        assert CFG["sim_prev_cams"] == {"cams": ["usb:1"], "off": []}, CFG["sim_prev_cams"]
        assert CFG["source"] == "auto" and CFG["sim_prev_source"] == "auto" and CFG["kopf_ov"] == ""
        assert "save" in calls and "apply" in calls and not any("geheim" in str(c) or "10.0.0" in str(c) for c in calls), calls
        assert ip_cam_forget("aa11") == [] and ip_cam_forget("") == [], "twice / nothing: no change"
        # the migration: an old file (no mark) loses every network camera, a newer one keeps them
        setup(); calls.clear()
        _um_ipcam_wipe({"source": "url:aa11"})
        assert CFG["ip_sources"] == [] and CFG["extra_cams"] == ["usb:1"] and CFG["source"] == "auto" and CFG["ipcam_wipe_515_done"] is True
        assert any("network cameras removed once (2)" in str(c) for c in calls), calls
        setup()
        _um_ipcam_wipe({"ipcam_wipe_515_done": True})
        assert len(CFG["ip_sources"]) == 2 and "url:aa11" in CFG["extra_cams"], "second start: new cameras stay"
        _um_ipcam_wipe(None)
        assert len(CFG["ip_sources"]) == 2, "no settings file: nothing"
        assert DEFAULTS.get("ipcam_wipe_515_done") is True
        assert _um_ipcam_wipe in CFG_MIGRATIONS
    finally:
        g.update(saved)
        for k, v in keep.items():
            if v is None:
                CFG.pop(k, None)
            else:
                CFG[k] = v
    return "network camera: delete = every list; once: every network camera of an older version removed"


SELFTEST_EXTRA.append(("Network camera: delete from every list, once on update (639zzzzzzzzzzzzzn)", ipcam_forget_selftest))
