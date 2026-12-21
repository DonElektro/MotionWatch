#@ MoveEye – Teil 639zzzzzzzzzzzzzy: das Pi-Fenster (Tk) zieht die Neuerungen der Webseite nach (Besitzer 21.12.2026, freigegeben) –
#@   Stil «Apple» im Fenster (Farben, System-Schrift, flache Flächen ohne Rahmen, grössere Abstände, Blöcke wie ST_BREAKS, iPhone-Schalter,
#@   Reiter blau statt Kasten, grosser Seitentitel), LED-Farbauswahl mit blinkendem Punkt + Muster (wie 639zzzzzzzzzzzzzw), Zeile
#@   «✨ Stil» im ☰ des Fensters. Die kompakte Leiste (🎓 / 🔍 rund) steht direkt in 570 (_mwbar, _rbtn). Klassisch bleibt unverändert.
#@   Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: fenster, programm, hardware
#@ Einstieg: TK_AP (Farben), _ap_theme() (THEME_HOOKS), _ap_style() (TK_STYLE_HOOKS: ttk-Stile, Schrift, <Map>-Durchgang _ap_map),
#@   _lpk_tk_enum() (TK_ENUM_HOOKS), lpk_level(), _ap_kopf_row() (KOPF_GEN_HOOKS); Teile mit Apple-Zweig: 570 (Toggle, Seg, _panel,
#@   _card, _paint_tabs, _mwbar / _rbtn, Suchfeld), 639zzzg (_ms_tk_rows, _ms_fill, _ms_paint)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: tkap_selftest, werkzeuge/leiste_test.py (Fenster-Teil), werkzeuge/mehrstil_test.py (Fenster-Teil)
#@ Entscheide: Pi-Fenster zieht Leiste kompakt, LED-Punkte und Stil «Apple» nach (Besitzer 21.12.2026, Auftrag an Claude hier) – unten
# ----------------------------------------------------------------------------
# Auftrag (Besitzer 21.12.2026, freigegeben): «Das Pi-Fenster soll die Neuerungen der Webseite nachziehen, die bisher bewusst nur im
#   Web gebaut wurden»: 1. Leiste kompakt (5.17.0), 2. LED-Farbauswahl mit blinkendem Punkt + Muster (5.17.0), 3. Spielen (falls das
#   Fenster eine Spielen-Ansicht hat), 4. Stil «Apple» im Fenster, wenn er gewählt ist («Unschärfe / echte Rundungen gehen in Tk nicht –
#   annähern, ohne neue Abhängigkeiten. Klassisch bleibt unverändert.»)
# Umsetzung:
#   * Ein Wert für alle: «mw-stil» in web_ui (wie «mw-icons»). Die Webseite stellt ihn um (Einstellungen › Darstellung › Stil), das
#     Fenster zusätzlich im ☰ unter «Allgemein». Das Fenster merkt eine Änderung von der Webseite nach höchstens 2 s und baut neu.
#   * Farben: der Satz von 639zzzzzzzzzzzzzv (iOS dunkel / hell) über THEME_HOOKS; die Rotlicht-Ansicht (578) liegt weiter darüber.
#   * Schrift: die Schrift des Systems (SF Pro / Inter / Piboto (Pi OS) / Roboto / Noto Sans / Cantarell … – die erste, die da ist)
#     statt «DejaVu Sans»; jedes Element bekommt sie beim ersten Zeigen (<Map>, ein Durchgang ohne Hülle), dabei fallen die grauen
#     Rahmen (highlightbackground = Linienfarbe) weg – farbige Rahmen (Abzeichen) bleiben.
#   * Spielen: das Fenster hat keine eigene Spielen-Ansicht mehr (Mehr → «⭐ Spielen» öffnet /play im Browser, dort stehen die zwei
#     Kacheln schon) – nichts zu tun.
# ----------------------------------------------------------------------------

# the colours of the style «Apple» (= the CSS values of 639zzzzzzzzzzzzzv ST_CSS, iOS dark / light); ap_* only for the window
TK_AP = {
    "dark": {"bg": "#000000", "panel": "#1c1c1e", "line": "#38383a", "txt": "#ffffff", "mut": "#8e8e93", "acc": "#0a84ff", "red": "#ff453a",
             "grn": "#30d158", "yel": "#ffd60a", "blu": "#0a84ff", "org": "#ff9f0a", "pur": "#bf5af2", "field": "#2c2c2e", "knob_off": "#39393d",
             "badge_red_bg": "#2a1512", "ap_ic": "#2c2c2e", "ap_chev": "#5b5b60", "ap_sel": "#636366"},
    "light": {"bg": "#f2f2f7", "panel": "#ffffff", "line": "#c6c6c8", "txt": "#000000", "mut": "#6c6c70", "acc": "#007aff", "red": "#ff3b30",
              "grn": "#34c759", "yel": "#a37700", "blu": "#007aff", "org": "#c96a00", "pur": "#af52de", "field": "#e9e9eb", "knob_off": "#e9e9ea",
              "badge_red_bg": "#ffecec", "ap_ic": "#e5e5ea", "ap_chev": "#c4c4c7", "ap_sel": "#ffffff"},
}
# the system font: the first one of these that the computer has (Pi OS: Piboto); none of them -> DejaVu Sans stays
TK_AP_FONTS = ("SF Pro Text", "SF Pro Display", "Inter", "Piboto", "PibotoLt", "Roboto", "Noto Sans", "Cantarell", "Ubuntu", "Helvetica Neue",
               "Helvetica", "Arial", "Liberation Sans")
_AP = {"fam": None}


def _ap_theme():
    """THEME_HOOKS (570 apply_theme): the colours of the style «Apple» over the theme (light / dark); Classic: nothing"""
    if tk_apple():
        C.update(TK_AP["light" if CFG.get("theme") == "light" else "dark"])


THEME_HOOKS.append(_ap_theme)


def _ap_family(root):
    if _AP["fam"] is None:
        fam = "DejaVu Sans"
        try:
            from tkinter import font as _tkf
            have = {f.lower(): f for f in _tkf.families(root)}
            fam = next((have[f.lower()] for f in TK_AP_FONTS if f.lower() in have), "DejaVu Sans")
        except Exception:
            pass
        _AP["fam"] = fam
    return _AP["fam"]


def _ap_font(root, spec):
    """«{DejaVu Sans} 10 bold» -> the same in the system font (other families, e.g. Mono, stay); None = nothing to do"""
    try:
        parts = list(root.tk.splitlist(spec)) if isinstance(spec, str) else list(spec)
    except Exception:
        return None
    if not parts or str(parts[0]) != "DejaVu Sans":
        return None
    fam = _ap_family(root)
    if fam == "DejaVu Sans":
        return None
    return tuple([fam] + parts[1:])


def _ap_map(e):
    """<Map> of every widget (bind_all, once): in the style «Apple» the system font, no grey frame - each widget once"""
    w = e.widget
    if not isinstance(w, tk.Misc) or getattr(w, "_ap_done", False) or not tk_apple():
        return
    try:
        w._ap_done = True
        keys = w.keys()
        if "font" in keys and w.winfo_class() not in ("TLabel", "TButton", "TEntry", "TCombobox", "TCheckbutton", "TRadiobutton"):
            f = _ap_font(w, w.cget("font"))
            if f:
                w.config(font=f)
        if "highlightthickness" in keys and w.winfo_class() in ("Frame", "Label", "Canvas") and str(w.cget("highlightthickness")) == "1" \
                and str(w.cget("highlightbackground")).lower() == str(C["line"]).lower():
            w.config(highlightthickness=0)
    except (tk.TclError, AttributeError):
        pass


def _ap_style(app, s):
    """TK_STYLE_HOOKS (570 _style, every build): ttk styles of the style «Apple»; the <Map> pass; watch the value of the web page"""
    on = tk_apple()
    app._ap_last = on
    if not getattr(app, "_ap_watch", False):                  # the web page changed «mw-stil» -> build the window again (≤ 2 s)
        app._ap_watch = True

        def watch():
            try:
                if tk_apple() != getattr(app, "_ap_last", None):
                    app._schedule_rebuild()
                app.root.after(2000, watch)
            except Exception:
                pass
        app.root.after(2000, watch)
    if not getattr(app.root, "_ap_bound", False):
        app.root._ap_bound = True
        app.root.bind_all("<Map>", _ap_map, add="+")
    if not on:
        return
    fam = _ap_family(app.root)
    s.configure(".", font=(fam, 10))
    for st, spec in (("Mut.TLabel", (fam, 9)), ("Head.TLabel", (fam, 9, "bold")), ("Bold.TLabel", (fam, 12, "bold")), ("Title.TLabel", (fam, 16, "bold")),
                     ("Sub.TLabel", (fam, 9)), ("Stat.TLabel", (fam, 17, "bold"))):
        s.configure(st, font=spec)
    flat = lambda bg: dict(bordercolor=bg, lightcolor=bg, darkcolor=bg)
    s.configure("TButton", background=C["acc"], foreground="#ffffff", font=(fam, 10, "bold"), padding=(14, 7), relief="flat", **flat(C["acc"]))
    s.map("TButton", background=[("active", App._mix(C["acc"], "#ffffff", 0.12))])
    s.configure("Sec.TButton", background=C["field"], foreground=C["acc"], **flat(C["field"]))
    s.map("Sec.TButton", background=[("active", App._mix(C["field"], C["txt"], 0.08))])
    s.configure("TCombobox", padding=(8, 5), arrowcolor=C["mut"], background=C["field"], **flat(C["field"]))
    s.configure("Vertical.TScrollbar", background=C["field"], troughcolor=C["bg"], arrowcolor=C["mut"], relief="flat", **flat(C["field"]))
    s.configure("TProgressbar", troughcolor=C["field"], thickness=5, **flat(C["field"]))
    for nm in ("Wind.Horizontal.TProgressbar", "CpuG.Horizontal.TProgressbar", "CpuY.Horizontal.TProgressbar", "CpuR.Horizontal.TProgressbar"):
        s.configure(nm, troughcolor=C["field"], **flat(C["field"]))
    s.configure("Horizontal.TScale", troughcolor=C["field"], **flat(C["field"]))


TK_STYLE_HOOKS.append(_ap_style)


# ---- ☰ of the window: «✨ Stil: Klassisch / Apple» (the same value as the web page) ----------------------------------------------
def _ap_kopf_row(app):
    """KOPF_GEN_HOOKS (639t): one row under «Allgemein» - a tap switches Klassisch ↔ Apple (for every device, like the web page)"""
    def flip():
        web_ui_update({"mw-stil": "classic" if tk_apple() else "apple"})
        app._schedule_rebuild()
    return ("✨", tr("Style") + ": " + tr("Apple" if tk_apple() else "Classic") + "  →  " + tr("Classic" if tk_apple() else "Apple"), flip)


KOPF_GEN_HOOKS.append(_ap_kopf_row)


# ---- the LED colours: a dot in the colour that blinks like the LED, and the pattern in words (like 639zzzzzzzzzzzzzw on the web) --
def lpk_level(mu, t):
    """brightness 0..1 of the dot at time t for a pattern of LPK_MUSTER (the keyframes of LPK_CSS)"""
    if mu == "breathe":
        return 1 - 0.65 * (1 - math.cos(2 * math.pi * ((t % 2.4) / 2.4))) / 2
    per, on = {"flash1_10": (10.0, ((0, .03),)), "flash2": (3.0, ((0, .05), (.10, .15))), "flash2_10": (10.0, ((0, .05), (.10, .15))),
               "dot3": (3.0, ((0, .04),)), "fast": (0.33, ((0, .5),)), "alt": (1.0, ((0, .5),))}.get(mu, (0, ()))
    if not per:
        return 1.0
    p = (t % per) / per
    return 1.0 if any(a <= p < b for a, b in on) else (0.15 if mu in ("fast", "alt") else 0.45)


def _lpk_tx(m):
    v = LPK_TX.get(m) or [m]
    i = ("en", "de", "fr", "it", "rm").index(cur_lang()) if cur_lang() in ("en", "de", "fr", "it", "rm") else 0
    return v[i] if i < len(v) and v[i] else v[0]


def _lpk_tk_enum(app, row, key, cb):
    """TK_ENUM_HOOKS (570 _build_texts): in the 21 colour choices of the LEDs a dot left of the choice and the pattern on the right"""
    mu = LPK_MUSTER.get(key)
    if not mu:
        return
    bg = row.cget("bg")
    cv = tk.Canvas(row, width=20, height=20, bg=bg, bd=0, highlightthickness=0)
    cv.pack(side="left", padx=(0, 8))
    lab = tk.Label(row, text="", bg=bg, fg=C["mut"], font=("DejaVu Sans", 9))
    lab.pack(side="right", padx=(8, 0))
    back = {l: c for c, l in text_choice_pairs(key)}
    d = {"cv": cv, "lab": lab, "mu": mu, "hex": "#888888", "off": True, "last": None, "bg": bg}

    def paint(_e=None):
        v = back.get(cb.get(), CFG.get(key))
        d["off"] = v == "off"; d["hex"] = LED_HEX.get(v, "#888888"); d["last"] = None
        cv.delete("all")
        if d["off"]:
            cv.create_oval(3, 3, 17, 17, outline=C["mut"], width=1.5)
        else:
            d["oval"] = cv.create_oval(2, 2, 18, 18, fill=d["hex"], outline=App._mix(d["hex"], "#000000", 0.4))
        lab.config(text="" if d["off"] else "· " + _lpk_tx(mu))
    paint()
    cb.bind("<<ComboboxSelected>>", paint, add="+")
    dots = app.__dict__.setdefault("_lpk_dots", [])
    dots.append(d)
    if not getattr(app, "_lpk_job", None):
        def tick():
            app._lpk_job = None
            now = time.time()
            for x in list(dots):
                try:
                    if not x["cv"].winfo_exists():
                        dots.remove(x); continue
                    if x["off"]:
                        continue
                    col = App._mix(x["bg"], x["hex"], max(0.0, min(1.0, lpk_level(x["mu"], now))))
                    if col != x["last"]:
                        x["cv"].itemconfig(x["oval"], fill=col); x["last"] = col
                except (tk.TclError, KeyError):
                    dots.remove(x)
            if dots:
                app._lpk_job = app.root.after(60, tick)
        app._lpk_job = app.root.after(60, tick)


TK_ENUM_HOOKS.append(_lpk_tk_enum)


def tkap_selftest():
    """Classic = the theme as before; Apple = the colours of the web page; hooks in their lists; LED patterns and texts"""
    old_ui, old_th, old_n = dict(CFG.get("web_ui") or {}), CFG.get("theme"), CFG.get("tk_night")
    try:
        CFG["tk_night"] = False
        for th in ("dark", "light"):
            CFG["theme"] = th
            CFG["web_ui"] = {k: v for k, v in old_ui.items() if k != "mw-stil"}
            apply_theme()
            assert all(C[k] == v for k, v in THEMES[th].items()) and "ap_ic" not in C, "639zzzzzzzzzzzzzy: Classic changed the colours"
            CFG["web_ui"] = dict(CFG["web_ui"], **{"mw-stil": "apple"})
            apply_theme()
            assert tk_apple() and all(C[k] == v for k, v in TK_AP[th].items()), "639zzzzzzzzzzzzzy: Apple colours " + th
            assert set(THEMES[th]) <= set(TK_AP[th]), "639zzzzzzzzzzzzzy: every colour of the theme in TK_AP " + th
    finally:
        CFG["web_ui"], CFG["theme"], CFG["tk_night"] = old_ui, old_th, old_n
        apply_theme()
    assert _ap_theme in THEME_HOOKS and _ap_style in TK_STYLE_HOOKS and _lpk_tk_enum in TK_ENUM_HOOKS and _ap_kopf_row in KOPF_GEN_HOOKS, \
        "639zzzzzzzzzzzzzy: hooks"
    assert len(LPK_MUSTER) == 21, "639zzzzzzzzzzzzzy: 21 LED colour choices"
    for m in set(LPK_MUSTER.values()):
        lv = [lpk_level(m, i * 0.05) for i in range(400)]
        assert all(0 <= x <= 1 for x in lv), "639zzzzzzzzzzzzzy: level " + m
        assert (max(lv) - min(lv) > 0.3) == (m not in ("steady", "steady1m")), "639zzzzzzzzzzzzzy: pattern blinks " + m
    for k in ("Style", "Classic", "Apple", "Expert", "on", "off", "Search all settings"):
        for L in ("fr", "it", "rm"):
            assert k in TRX[L] or k == "Apple", "639zzzzzzzzzzzzzy: text %s (%s)" % (k, L)
    assert _ap_font(None, ("DejaVu Sans Mono", 10)) is None, "639zzzzzzzzzzzzzy: Mono stays"
    return "Classic unchanged, Apple colours, LED dots in the window, ☰ «Stil»"


SELFTEST_EXTRA.append(("Pi window: style Apple, LED dots (639zzzzzzzzzzzzzy)", tkap_selftest))
