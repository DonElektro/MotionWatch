#@ MoveEye – Teil 137: «Neu in dieser Version» – kurze Info nach jedem Update (Webseite und Fenster). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, web
#@ Einstieg: news_state(), news_tick(), news_seen(), NEWS_NOTES (einmalige Hinweise späterer Teile), news_href(), changes_doc() (die Änderungsliste, auch für 584)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/neu_in_test.py, werkzeuge/neu_fenster_test.py
#@ Entscheide: 4.97.1 (Besitzer 15.12.2026 19:04): «Neu in …» nach Updates wieder da – eine gemeinsame Funktion für die Änderungsliste;
#@   grosse Neuerungen mit Link und ✓, wieder da bis alles gesehen oder OK, für alle Geräte gemeinsam (Besitzer 23.12.2026 15:24)
# ----------------------------------------------------------------------------
# 2.96.3 (Wunsch Besitzer, während dem grossen Makeover): nach jedem Update erscheint am PC einmal eine kurze Info - was neu ist
# (aus der Änderungsliste am Dateianfang, alle Versionen seit der zuletzt gesehenen) und was als Nächstes kommt
# (MAKEOVER_NEXT, wird bei jeder Makeover-Version nachgeführt). Abschaltbar mit «news_popup».
# Ab 5.27.0 (Besitzer 23.12.2026 15:24): was gesehen wurde, gilt für alle Geräte und das Pi-Fenster zusammen (unten «Grosse Neuerungen»).
# ----------------------------------------------------------------------------
# the makeover list (Besitzer, 28.10.2026): number, title - what is still to come (done ones are taken out)
MAKEOVER_ALL = [
    (1, "Ein gemeinsames Erscheinungsbild (Web, Fenster, Simulator)"), (2, "Simulations-Modus sichtbar (oranger Streifen «SIMULATION»)"),
    (3, "Startseite mit Simulator-Kachel"), (4, "Kachel-Steuerung des Simulators auf dem Handy"), (5, "Kino-Modus (Vollbild für TV / Beamer)"),
    (6, "Einheitliche Ereignis-Symbole"), (7, "Simulator-Zentrale in MoveEye"), (8, "«Was wäre wenn …?» bei echten Alarmen"),
    (9, "Dein Platz (Ort, Winkel, Zonen, Patrouille)"), (10, "Zonen im Simulator sehen"), (11, "Erkennung live in der 3D-Ansicht"),
    (12, "Automatische Trainings-Nacht"), (13, "Einstellungs-Vergleich A/B"), (14, "Benachrichtigungen testen (Test-Kanal)"),
    (15, "Akku-, Wetter- und WLAN-Ausfall üben"), (16, "Mehrere MoveEye-Geräte im Simulator"), (17, "Mover voll integriert"),
    (18, "Tagebuch-Statistik aus dem Simulator"), (19, "Versionen vergleichen (Kurve)"), (20, "Ein-Klick-Demo"),
    (21, "Fehlalarm-Lernen"), (22, "Karte der blinden Flecken"), (23, "Nacht-Generalprobe vor dem Einschalten des Schutzes"),
    (24, "Schwellen automatisch einstellen"), (25, "Erkennungs-Check jede Woche"),
]
MAKEOVER_DONE = set(range(1, 26))                                # numbers already delivered (nachführen)


def _news_vt(v):
    try:
        return tuple(int(x) for x in str(v).split("."))
    except ValueError:
        return (0,)


# 4.97.1 (Besitzer 15.12.2026 19:04: «Neu in …» kam nach Updates nicht mehr; «Über MoveEye» zählte 0 Versionen): the list of changes is
# the docstring of part 000 (012 puts the whole list back from the ZIP). A later part runs a program text with zd_exec that has its own
# docstring (639we: WP_PACKEN_PY, «Druckplatte zusammenstellen») - exec in these globals replaces the module __doc__ with it.
# So keep a copy now (this part is loaded right after 012) and use ONE function for the list: changes_doc() (news here, 584 numbers).
_CHANGES_RX = re.compile(r"^  \* (\d+\.\d+\.\d+): ", re.M)
CHANGES_DOC = globals().get("__doc__") or ""


def changes_doc():
    """the list of changes (lines «  * X.Y.Z: …», newest on top): the copy made at the start (with the ZIP: all versions; without:
    the newest of the file), else the module __doc__"""
    return CHANGES_DOC if _CHANGES_RX.search(CHANGES_DOC) else (globals().get("__doc__") or "")


def news_entries():
    """{version: text} from the list of changes at the top of the file (changes_doc)"""
    out, cur = {}, None
    for ln in changes_doc().splitlines():
        m = re.match(r"^  \* (\d+\.\d+\.\d+): (.*)$", ln)
        if m:
            cur = m.group(1)
            out[cur] = m.group(2).strip()
        elif cur and ln.startswith("    ") and ln.strip():
            out[cur] += " " + ln.strip()
        elif not ln.strip():
            cur = None
    return out


def news_next(n=5):
    return [{"n": k, "t": t} for k, t in MAKEOVER_ALL if k not in MAKEOVER_DONE][:n]


# ---- Links zu Neuerungen (Wunsch Besitzer, 01.11.2026) ------------------------------------------------------------------------
# Bei jeder Neuerung ein kleiner Link, der direkt zur Funktion springt. Die Ziele stehen für beide Programme in
# simulator3d/ui_gemeinsam.json «neu_ziele» (Version -> {seite, anker, einstellung, sim_einstellung, sim_menue, sim_aktion}).
# Schalter «Links zu Neuerungen» (news_links auto | on | off, Entwickler-Bereich, Teil 639zc, mit dem Simulator geteilt);
# «auto» folgt dem Projektschalter «projekt_veroeffentlicht» (ui_gemeinsam.json): false = an, true = aus.
def news_links_on():
    v = str(CFG.get("news_links") or "auto")
    if v in ("on", "off"):
        return v == "on"
    return not bool((globals().get("UI_GEMEINSAM") or {}).get("projekt_veroeffentlicht"))


def news_target(v):
    z = ((globals().get("UI_GEMEINSAM") or {}).get("neu_ziele") or {}).get(str(v))
    return z if isinstance(z, dict) else None


def news_href(z):
    """the page of MoveEye for a target ('' = none): /settings?setting=K (open and mark a setting), ?open=grp:x / sec:x, #anchor"""
    if not isinstance(z, dict):
        return ""
    page, a, k = str(z.get("seite") or ""), str(z.get("anker") or ""), str(z.get("einstellung") or "")
    if not (page or a or k):
        return ""
    if not page.startswith("/"):
        page = "/settings" if (a or k) else "/"
    from urllib.parse import quote
    if k:
        return page + "?setting=" + quote(k)
    if a.startswith(("grp:", "sec:")):
        return page + "?open=" + quote(a)
    return page + ("#" + quote(a) if a else "")


def news_hint(k, lang=None):
    h = ((globals().get("UI_GEMEINSAM") or {}).get("hint") or {}).get(k) or {}
    L = lang or cur_lang()
    return str(h.get(L) or h.get("en") or h.get("de") or k)


def news_link_item(it, lang=None):
    """an item {v, t} + «href» (a link in MoveEye) or «where»: «sim» (only in the simulator)"""
    z = news_target(it.get("v")) if news_links_on() else None
    if z:
        h = news_href(z)
        if h:
            it["href"] = h
        elif any(z.get(x) for x in ("sim_einstellung", "sim_menue", "sim_aktion")):
            it["where"] = "sim"
    return it


# ---- Grosse Neuerungen (Besitzer 23.12.2026 15:24) ----------------------------------------------------------------------------
# Texte und Ziele: simulator3d/ui_gemeinsam.json «neu_punkte» -> «moveeye» (Version X.Y.0 -> punkte / klein oder keine). Jeder Punkt ist
# eine Zeile: antippen öffnet das Ziel und setzt ein ✓ (news_tick, gemerkt als «Version:id» in news_ticks). Das Fenster kommt auf der
# Hauptseite wieder, bis alle Zeilen ein ✓ haben oder OK getippt ist (news_seen); «Später» merkt nichts. Gilt für alle Geräte und das
# Pi-Fenster zusammen: es zählt der neuere der beiden alten Merker (news_seen_web / news_seen_tk), geschrieben werden beide.
CFG.setdefault("news_ticks", []); DEFAULTS.setdefault("news_ticks", [])
NEWS_MAX = 6                                                 # so many versions X.Y in the window at most
NEWS_NOTES = []                                              # one-time notices of later parts: (id, CFG key «pending», CFG key «seen», symbol, text, setting)


def news_last():
    """the version seen last, on any device ('' = never: a new device)"""
    return max((str(CFG.get("news_seen_" + w) or "") for w in ("web", "tk")), key=lambda v: _news_vt(v) if v else (-1,))


def news_points(v):
    """the entry of a version in «neu_punkte» ({} = none)"""
    z = (((globals().get("UI_GEMEINSAM") or {}).get("neu_punkte") or {}).get("moveeye") or {}).get(str(v))
    return z if isinstance(z, dict) else {}


def _news_notes():
    return [n for n in NEWS_NOTES if CFG.get(n[1]) == "pending" and not CFG.get(n[2])]


def _news_groups(lang=None):
    """what is not done yet, newest first: [{v, rows: [{id, n, t, l, href, ok}], small: [text]}] - one group per X.Y (5.27.1 brings the
    points of 5.27.0 along); the one-time notices are the first rows of the newest group"""
    L = lang or cur_lang()
    tx = lambda d: str((d or {}).get(L) or (d or {}).get("en") or "")
    seen, ent, ticks = news_last(), news_entries(), set(CFG.get("news_ticks") or [])
    cur, on = _news_vt(APP_VERSION), news_links_on()
    vs = [v for v in ent if _news_vt(seen) < _news_vt(v) <= cur] if seen else [v for v in ent if v == APP_VERSION]
    out = []
    for v in sorted(vs, key=_news_vt, reverse=True):
        if not out or _news_vt(out[-1]["v"])[:2] != _news_vt(v)[:2]:
            if len(out) == NEWS_MAX:
                break
            out.append({"v": v, "rows": [], "small": []})
        g, e = out[-1], news_points(v)
        for p in e.get("punkte") or []:
            k = v + ":" + str(p.get("id"))
            g["rows"].append({"id": k, "n": tx(p.get("name")), "t": tx(p.get("text")), "l": tx(p.get("link")),
                              "href": news_href(p.get("ziel")) if on else "", "ok": k in ticks})
        g["small"].append(tx(e.get("klein")) if e.get("klein") else ent[v])
    notes = _news_notes()
    if notes and not out:
        out.append({"v": APP_VERSION, "rows": [], "small": []})
    label = {k: l for lst in (TOGGLES, SLIDERS, TEXTS) for _s, k, l, *_r in lst} if notes else {}
    for nid, _p, _s, ic, text, key in reversed(notes):
        k = "note:" + nid
        out[0]["rows"].insert(0, {"id": k, "n": (ic + " " + tr(label.get(key, ""), L)).strip(), "t": tr(text, L), "l": news_hint("neu_link", L),
                                  "href": news_href({"einstellung": key}) if on else "", "ok": k in ticks})
    return out


def news_state(who="web", lang=None, can=True):
    """can = may this user tick for everybody (POST /api/news)? Otherwise only the texts: no link, no ✓, the browser remembers its own OK"""
    gs = _news_groups(lang)
    if not can:
        for g in gs:
            for r in g["rows"]:
                r["href"] = ""
    return {"version": APP_VERSION, "show": bool(gs) and bool(CFG.get("news_popup", True)), "groups": gs, "can": bool(can),
            "next": news_next(), "fresh": not news_last(),   # 639zzs: never seen any = a new device - the browser shows no news then
            "done": len(MAKEOVER_DONE), "total": len(MAKEOVER_ALL), "links": news_links_on(),
            "lt": {k: news_hint("neu_" + k, lang) for k in ("titel", "gesehen", "klein", "ok", "spaeter")}}


def news_tick(rid):
    """one row seen; the last one = everything done. Only a row that is in the window right now counts (False = unknown)"""
    ids = [r["id"] for g in _news_groups("en") for r in g["rows"]]
    if rid not in ids:
        return False
    have = set(CFG.get("news_ticks") or []) | {rid}
    if have >= set(ids):
        news_seen()
    else:
        CFG["news_ticks"] = [k for k in ids if k in have]    # old ones go by themselves
        save_settings()
    return True


def news_seen(who="web"):
    """OK or everything ticked: this version is done, on every device and in the window of the Pi"""
    for n in _news_notes():
        CFG[n[2]] = ["tk", "web"]
    CFG["news_seen_web"] = CFG["news_seen_tk"] = APP_VERSION
    CFG["news_ticks"] = []
    save_settings()
