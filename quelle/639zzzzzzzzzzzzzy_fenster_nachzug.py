#@ MoveEye – Teil 639zzzzzzzzzzzzzy: das Pi-Fenster (Tk) zieht die Neuerungen der Webseite nach (Besitzer 21.12.2026, freigegeben) –
#@   Stil «Apple» im Fenster (Farben, System-Schrift, flache Flächen ohne Rahmen, grössere Abstände, Blöcke wie ST_BREAKS, iPhone-Schalter,
#@   Reiter blau statt Kasten, grosser Seitentitel), LED-Farbauswahl mit blinkendem Punkt + Muster (wie 639zzzzzzzzzzzzzw), Zeile
#@   «✨ Stil» im ☰ des Fensters. Die kompakte Leiste (🎓 / 🔍 rund) steht direkt in 570 (_mwbar, _rbtn). Klassisch bleibt unverändert.
#@   Stil «Kacheln» im Fenster (Besitzer 25.12.2026, Vorlage F «ohne Glas»): dritter Wert «kacheln» von «mw-stil»; sichtbare Namen
#@   «Klassisch» / «Liste» (intern weiter «apple») / «Kacheln»; deckende runde Felder, Themen als Felder in 2–4 Spalten, runde Knöpfe.
#@   Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: fenster, programm, hardware
#@ Einstieg: TK_AP / TK_KA (Farben Liste / Kacheln), TK_STIL_NAMEN, _ka_ms_gruppe() (Themen als Felder, von 639zzzg _ms_fill), _ka_knoepfe()
#@   (runde ttk-Knöpfe), _ka_spalten(), _ap_theme() (THEME_HOOKS), _ap_style() (TK_STYLE_HOOKS: ttk-Stile, Schrift, <Map>-Durchgang _ap_map),
#@   _lpk_tk_enum() (TK_ENUM_HOOKS), lpk_level(), _ap_kopf_row() (KOPF_GEN_HOOKS); Teile mit Apple-Zweig: 570 (Toggle, Seg, _panel,
#@   _card, _paint_tabs, _mwbar / _rbtn, Suchfeld), 639zzzg (_ms_tk_rows, _ms_fill, _ms_paint)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: tkap_selftest, werkzeuge/kacheln_fenster_test.py, werkzeuge/leiste_test.py (Fenster-Teil), werkzeuge/mehrstil_test.py (Fenster-Teil)
#@ Entscheide: Pi-Fenster zieht Leiste kompakt, LED-Punkte und Stil «Apple» nach (Besitzer 21.12.2026, Auftrag an Claude hier) – unten
#@   Stil «Kacheln» (Besitzer 25.12.2026, 00:17 / 00:20 / 00:22, Codewort): «Mir gefällt die Version F mit den Kacheln am besten … es gibt dann den
#@   alten Apple Stil … und diesen neuen Stil … ganz klar auch namentlich voneinander trennen … Apple muss nicht dabei sein.» Namen: «Kacheln»,
#@   bisher «Apple» heisst sichtbar «Liste»; kein Milchglas (24.12., 23:54); «Klassisch» bleibt vorerst und ab Werk (fällt erst in Paket 5 weg).
#@   Im Fenster: Einstellungs-Seite eines Themas = EIN rundes Feld (nicht je Schalter ein Feld wie im Web-Entwurf), Auswahllisten / Regler eckig.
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
# Stil «Kacheln» (Besitzer 25.12.2026, Vorlage F «ohne Glas»): deckende runde Felder, viel Luft - die Farben des Entwurfs variante_f.css
# (--f-grund / --f-karte / --f-text / --f-text2 / --f-feld / --f-pfeil / --f-aus / --f-akzent / --f-akzent-t / --f-sym-farbe); ka_* nur fürs Fenster
TK_KA = {
    "dark": dict(TK_AP["dark"], bg="#0b0b0c", panel="#232326", line="#38383c", txt="#ffffff", mut="#b1b1b7", acc="#1f6feb", field="#38383c",
                 knob_off="#66666d", ap_ic="#232326", ap_chev="#8e8e95", ap_sel="#66666d", ka_an="#1f6feb", ka_akz="#74b3ff", ka_sym="#ffb469"),
    "light": dict(TK_AP["light"], bg="#e9e9ed", panel="#ffffff", line="#dadade", txt="#111113", mut="#56565d", acc="#1f6feb", field="#dadade",
                  knob_off="#85858d", ap_ic="#ffffff", ap_chev="#66666c", ap_sel="#ffffff", ka_an="#1f6feb", ka_akz="#1250b5", ka_sym="#a84500"),      # (ka_sym a little darker than the draft: 4.5 : 1 also on the ground)
}
# the names of the three styles in the window (owner 25.12.2026: «Apple» is shown as «Liste», the new one is «Kacheln»); «List» is in 639zzc
TK_STIL_NAMEN = {"classic": "Classic", "apple": "List", "kacheln": "Tiles"}
_HX_KA = {"Tiles": ("Kacheln", "Tuiles", "Riquadri", "Quadrels")}
hx_register(_HX_KA)


def _ap_theme():
    """THEME_HOOKS (570 apply_theme): the colours of the style «Apple» over the theme (light / dark); Classic: nothing"""
    if tk_apple():
        C.update((TK_KA if tk_kacheln() else TK_AP)["light" if CFG.get("theme") == "light" else "dark"])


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
    """<Map> of every widget (bind_all, once): in the styles «Liste» (apple) and «Kacheln» the system font, no grey frame - each widget once;
    Kacheln: the field that had the frame gets round corners (tk_rund, 570)"""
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
            if tk_kacheln() and w.winfo_class() != "Canvas":  # Kacheln: what had a grey frame is a round field (cards, rows of ☰, badges)
                h, pad = w.winfo_reqheight(), 8               # (the corner pieces are small squares: never larger than the padding,
                if w.winfo_class() == "Frame":                # so they do not lie over what is in the field)
                    try:
                        pad = int(float(str(w.cget("padx"))))
                    except (ValueError, tk.TclError):
                        pad = 0
                tk_rund(w, max(4 if w.winfo_class() == "Label" else 6, min(16, pad, h // 4)))
    except (tk.TclError, AttributeError):
        pass


def _ap_style(app, s):
    """TK_STYLE_HOOKS (570 _style, every build): ttk styles of the style «Apple»; the <Map> pass; watch the value of the web page"""
    on = tk_apple()
    app._ap_last = tk_stil()
    if not getattr(app, "_ap_watch", False):                  # the web page changed «mw-stil» -> build the window again (≤ 2 s)
        app._ap_watch = True

        def watch():
            try:
                if tk_stil() != getattr(app, "_ap_last", None):
                    app._schedule_rebuild()
                app.root.after(2000, watch)
            except Exception:
                pass
        app.root.after(2000, watch)
    if not getattr(app.root, "_ap_bound", False):
        app.root._ap_bound = True
        app.root.bind_all("<Map>", _ap_map, add="+")
    _ka_knoepfe(app, s)                                       # Kacheln: round buttons; every other style: the layout as before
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
    if tk_kacheln():                                          # (the colours of the buttons: text on the round pictures of _ka_knoepfe)
        for st, fg in (("TButton", "#ffffff"), ("Sec.TButton", C["ka_akz"])):   # (the colour is in the picture; around it the field)
            s.configure(st, foreground=fg, padding=(16, 8), background=C["panel"], **flat(C["panel"]))
            s.map(st, background=[("active", C["panel"])])


def _ka_knoepfe(app, s):
    """Kacheln: ttk buttons with round corners - a picture in nine parts instead of the square frame (Tk has no round frames). The first
    time the layout of before is kept at the root window; every other style gets it back."""
    root = app.root
    try:
        if not hasattr(root, "_ka_layout"):
            root._ka_layout = s.layout("TButton")
        if not tk_kacheln():
            for st in ("TButton", "Sec.TButton"):
                s.layout(st, root._ka_layout)
            return
        hell = CFG.get("theme") == "light"
        for st, col in (("TButton", C["acc"]), ("Sec.TButton", C["field"])):
            hov = App._mix(col, "#ffffff" if st == "TButton" else C["txt"], 0.12)
            aus = App._mix(C["panel"], C["field"], 0.5)
            nm = "Ka%s%s.knopf" % (col.lstrip("#"), "h" if hell else "d")
            if nm not in s.element_names():
                s.element_create(nm, "image", tk_rund_bild(root, 12, col), ("disabled", tk_rund_bild(root, 12, aus)),
                                 ("active", tk_rund_bild(root, 12, hov)), border=12, padding=0, sticky="nsew")
            s.layout(st, [(nm, {"sticky": "nsew", "children": [("Button.padding", {"sticky": "nsew", "children": [("Button.label", {"sticky": "nsew"})]})]})])
    except Exception as e:                                    # (a Tk without picture elements: the flat buttons of «Liste» stay)
        log_quiet("ka_knoepfe", e)


def _ka_kontrast(a, b):
    """contrast of two colours #rrggbb (WCAG)"""
    def lum(c):
        v = [int(c.lstrip("#")[i:i + 2], 16) / 255 for i in (0, 2, 4)]
        v = [x / 12.92 if x <= 0.03928 else ((x + 0.055) / 1.055) ** 2.4 for x in v]
        return 0.2126 * v[0] + 0.7152 * v[1] + 0.0722 * v[2]
    x, y = sorted((lum(a), lum(b)))
    return (y + 0.05) / (x + 0.05)


def _ka_spalten(app):
    """Kacheln: how many fields side by side (draft F: two on the phone; the window is wider)"""
    w = app._win_w()
    return 4 if w >= 1200 else (3 if w >= 760 else 2)


def _ka_ms_gruppe(app, box, gid, name, secs, hit, erste):
    """639zzzg _ms_fill in the style «Kacheln»: the group = a heading on the ground (symbol, name, its first topics in grey), under it
    every topic as a round, opaque field: symbol top left, › top right, name and state at the bottom. Same topics, same order."""
    hd = tk.Frame(box, bg=C["bg"]); hd.pack(fill="x", padx=4, pady=(6 if erste else 26, 0))
    tk.Label(hd, text=MS_TK_GIC.get(gid) or TK_GROUP_ICONS.get(gid, "•"), bg=C["bg"], fg=C["mut"] if tk_icons() == "plain" else C["ka_sym"],
             font=("DejaVu Sans", 14), width=2).pack(side="left")
    tx = tk.Frame(hd, bg=C["bg"]); tx.pack(side="left", fill="x", expand=True, padx=(6, 0))
    tk.Label(tx, text=tr(name), bg=C["bg"], fg=C["txt"], font=("DejaVu Sans", 14, "bold"), anchor="w").pack(fill="x")
    tk.Label(tx, text=", ".join(ms_tk_title(x) for x in secs[:3]) + (" …" if len(secs) > 3 else ""), bg=C["bg"], fg=C["mut"], font=("DejaVu Sans", 9),
             anchor="w").pack(fill="x")
    grid = tk.Frame(box, bg=C["bg"]); grid.pack(fill="x", pady=(10, 0))
    cols = _ka_spalten(app)
    labs = []
    for n, sec in enumerate(hit):
        t = tk.Frame(grid, bg=C["panel"], cursor="hand2", padx=16, pady=14)
        t.grid(row=n // cols, column=n % cols, sticky="nsew", padx=(0, 10), pady=(0, 10))
        top = tk.Frame(t, bg=C["panel"], cursor="hand2"); top.pack(fill="x")
        ic = tk.Label(top, text=TK_SUB_ICONS.get(sec, "•"), bg=C["panel"], fg=C["mut"] if tk_icons() == "plain" else C["ka_sym"], font=("DejaVu Sans", 15),
                      cursor="hand2")
        ar = tk.Label(top, text="›", bg=C["panel"], fg=C["ap_chev"], font=("DejaVu Sans", 16, "bold"), cursor="hand2")
        ic.pack(side="left"); ar.pack(side="right")
        tl = tk.Label(t, text=ms_tk_title(sec), bg=C["panel"], fg=C["txt"], font=("DejaVu Sans", 12, "bold"), anchor="w", justify="left", wraplength=170,
                      cursor="hand2")
        tl.pack(fill="x", pady=(20, 0))
        st = tk.Label(t, text="", bg=C["panel"], fg=C["mut"], font=("DejaVu Sans", 10), anchor="w", justify="left", wraplength=170, cursor="hand2")
        st.pack(fill="x", pady=(2, 0))
        for w_ in (t, top, ic, ar, tl, st):
            w_.bind("<Button-1>", lambda e, s_=sec: app._ms_go(s_))
        tk_rund(t, 16)
        labs += [tl, st]
        app._ms_rows.append((sec, st))
    for c in range(cols):
        grid.columnconfigure(c, weight=1, uniform="ka")

    def breite(e):                                            # the text breaks inside its field (two lines at most for the usual names)
        wl = max(90, e.width // cols - 44)
        for l in labs:
            try:
                l.config(wraplength=wl)
            except tk.TclError:
                pass                                          # quiet: the field is already gone (window built again)
    grid.bind("<Configure>", breite, add="+")


TK_STYLE_HOOKS.append(_ap_style)


# ---- ☰ of the window: «✨ Stil: Klassisch / Apple» (the same value as the web page) ----------------------------------------------
def _ap_kopf_row(app):
    """KOPF_GEN_HOOKS (639t): one row under «Allgemein» - a tap switches to the next style: Klassisch → Liste → Kacheln → Klassisch
    (for every device, like the web page; «Liste» is the value «apple»)"""
    order = ("classic", "apple", "kacheln")
    nxt = order[(order.index(tk_stil()) + 1) % 3]

    def flip():
        web_ui_update({"mw-stil": nxt})
        app._schedule_rebuild()
    return ("✨", tr("Style") + ": " + tr(TK_STIL_NAMEN[tk_stil()]) + "  →  " + tr(TK_STIL_NAMEN[nxt]), flip)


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
            assert tk_stil() == "apple" and not tk_kacheln() and "ka_an" not in C, "639zzzzzzzzzzzzzy: Liste (apple) has no colours of Kacheln"
            assert _ap_kopf_row(None)[1] == tr("Style") + ": " + tr("List") + "  →  " + tr("Tiles"), "639zzzzzzzzzzzzzy: ☰ row Liste → Kacheln"
            # Kacheln (owner 25.12.2026): its own colours over the flat look, opaque (#rrggbb), readable (4.5 : 1)
            CFG["web_ui"] = dict(CFG["web_ui"], **{"mw-stil": "kacheln"})
            apply_theme()
            assert tk_stil() == "kacheln" and tk_kacheln() and tk_apple(), "639zzzzzzzzzzzzzy: Kacheln builds on the flat look"
            assert all(C[k] == v for k, v in TK_KA[th].items()) and set(TK_AP[th]) <= set(TK_KA[th]), "639zzzzzzzzzzzzzy: Kacheln colours " + th
            assert all(re.fullmatch(r"#[0-9a-f]{6}", str(v)) for v in TK_KA[th].values()), "639zzzzzzzzzzzzzy: Kacheln: opaque colours only"
            assert _ap_kopf_row(None)[1] == tr("Style") + ": " + tr("Tiles") + "  →  " + tr("Classic"), "639zzzzzzzzzzzzzy: ☰ row Kacheln → Klassisch"
            for fg, bg in (("txt", "bg"), ("txt", "panel"), ("mut", "bg"), ("mut", "panel"), ("mut", "field"), ("txt", "field"), ("ka_akz", "bg"),
                           ("ka_akz", "panel"), ("ka_akz", "field"), ("ka_sym", "bg"), ("ka_sym", "panel"), ("ap_chev", "panel")):
                want = 3.0 if fg == "ap_chev" else 4.5        # (the › is a sign, not a text)
                assert _ka_kontrast(C[fg], C[bg]) >= want, "639zzzzzzzzzzzzzy: Kacheln contrast %s on %s (%s): %.2f" % (fg, bg, th, _ka_kontrast(C[fg], C[bg]))
            assert _ka_kontrast("#ffffff", C["acc"]) >= 4.5 and _ka_kontrast("#ffffff", C["ka_an"]) >= 3.0, "639zzzzzzzzzzzzzy: Kacheln: white on blue " + th
        CFG["web_ui"] = dict(CFG["web_ui"], **{"mw-stil": "something"})
        assert tk_stil() == "classic" and not tk_apple() and _ap_kopf_row(None)[1].startswith(tr("Style") + ": " + tr("Classic") + "  →  " + tr("List")), \
            "639zzzzzzzzzzzzzy: an unknown value = Klassisch (from the factory)"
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
    for k in ("Style", "Classic", "List", "Tiles", "Expert", "on", "off", "Search all settings"):   # («Apple» is shown as «Liste», owner 25.12.2026)
        for L in ("fr", "it", "rm"):
            assert TRX[L].get(k), "639zzzzzzzzzzzzzy: text %s (%s)" % (k, L)
        assert DE.get(k), "639zzzzzzzzzzzzzy: text %s (de)" % k
    assert (DE["Classic"], DE["List"], DE["Tiles"]) == ("Klassisch", "Liste", "Kacheln") and set(TK_STIL_NAMEN) == {"classic", "apple", "kacheln"}, \
        "639zzzzzzzzzzzzzy: the three names of the styles"
    assert "mw-stil" not in (DEFAULTS.get("web_ui") or {}), "639zzzzzzzzzzzzzy: from the factory Klassisch"
    import struct, zlib
    png = tk_png(3, 2, lambda x, y: (x, y, 7, 255))
    assert png[:8] == b"\x89PNG\r\n\x1a\n" and struct.unpack(">II", png[16:24]) == (3, 2) and len(zlib.decompress(png[41:-16])) == 2 * (1 + 3 * 4), \
        "639zzzzzzzzzzzzzy: the small PNG of the round corners"
    assert _ap_style in TK_STYLE_HOOKS and callable(_ka_ms_gruppe) and callable(tk_rund) and _ka_spalten(type("A", (), {"_win_w": lambda s: 1360})()) >= 2, \
        "639zzzzzzzzzzzzzy: Kacheln: fields in two or more columns"
    assert _ap_font(None, ("DejaVu Sans Mono", 10)) is None, "639zzzzzzzzzzzzzy: Mono stays"
    return "Classic unchanged, Liste (apple) colours, Kacheln colours + contrast, LED dots in the window, ☰ «Stil» with three styles"


SELFTEST_EXTRA.append(("Pi window: style Apple, LED dots (639zzzzzzzzzzzzzy)", tkap_selftest))
