#@ MoveEye – Teil 639zzzzzzzzzzzzzy: das Pi-Fenster (Tk) zieht die Neuerungen der Webseite nach (Besitzer 21.12.2026, freigegeben) –
#@   Stil «Apple» im Fenster (Farben, System-Schrift, flache Flächen ohne Rahmen, grössere Abstände, Blöcke wie ST_BREAKS, iPhone-Schalter,
#@   Reiter blau statt Kasten, grosser Seitentitel), LED-Farbauswahl mit blinkendem Punkt + Muster (wie 639zzzzzzzzzzzzzw), Zeile
#@   «✨ Stil» im ☰ des Fensters. Die kompakte Leiste (🎓 / 🔍 rund) steht direkt in 570 (_mwbar, _rbtn). Klassisch bleibt unverändert.
#@   Stil «Kacheln» im Fenster (Besitzer 25.12.2026, Vorlage F «ohne Glas»): dritter Wert «kacheln» von «mw-stil»; sichtbare Namen
#@   «Klassisch» / «Liste» (intern weiter «apple») / «Kacheln»; deckende runde Felder, Themen als Felder in 2–4 Spalten, runde Knöpfe.
#@   Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: fenster, programm, hardware
#@   «Mehr» in Kacheln (Besitzer 25.12.2026, 10:01): eine rollende Seite (Maus und Finger), jeder Knopf von App._tk_more_bar ein Feld mit
#@   Linien-Symbol in den Gruppen der Webseite; Wetter, Selbstprüfung und System als volle Felder darunter, «Fertig bestellen» zuunterst.
#@   «Einstellungen» rollt in jedem Stil mit dem Finger (_fz_bereit, Bindung «MWFinger»): Ziehen löst nichts aus, ein Tipp wirkt beim Loslassen.
#@ Einstieg: _ka_mehr_seite() / _ka_mehr_felder() (570 _build_left), ka_mehr_gruppen() (KA_MEHR), ka_symbol() (KA_TK, 639zzzd), TK_AP / TK_KA (Farben Liste / Kacheln), TK_STIL_NAMEN, _ka_ms_gruppe() (Themen als Felder, von 639zzzg _ms_fill), _ka_knoepfe()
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
#@   «“Mehr” am Pi auch als Kacheln bauen, gleich wie “Einstellungen”, und den zusammengedrückten Streifen beheben. Veröffentlicht wird
#@   erst, wenn du das neue Bild gesehen hast.» (Besitzer 25.12.2026, 10:01, Codewort). Texte in Feldern höchstens zwei Zeilen, ganz sichtbar (00:21).
#@   Variante A (25.12.2026, 11:17, Codewort): die Gruppen oben, darunter Wetter, Selbstprüfung, System; Reihenfolge wie im Bild, fest.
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
                 knob_off="#66666d", ap_ic="#232326", ap_chev="#8e8e95", ap_sel="#66666d", ka_an="#1f6feb", ka_akz="#74b3ff", ka_sym="#ffb469",
                 ka_grn="#30d158", ka_yel="#ffd60a", ka_red="#ff453a"),
    "light": dict(TK_AP["light"], bg="#e9e9ed", panel="#ffffff", line="#dadade", txt="#111113", mut="#56565d", acc="#1f6feb", field="#dadade",
                  knob_off="#85858d", ap_ic="#ffffff", ap_chev="#66666c", ap_sel="#ffffff", ka_an="#1f6feb", ka_akz="#1250b5", ka_sym="#a84500",
                  ka_grn="#0d5c26", ka_yel="#6b4a00", ka_red="#a3121c"),      # (ka_sym a little darker than the draft: 4.5 : 1 also on the ground)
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
        _fz_bereit(app)
    _ka_knoepfe(app, s)                                       # Kacheln: round buttons; every other style: the layout as before
    # Kacheln: nothing to scroll -> the bar disappears in the ground (clam would draw it light grey); the other styles as before
    s.map("Vertical.TScrollbar", **{k: ([("disabled", C["bg"])] if tk_kacheln() else s.map(".", k)) for k in ("background", "arrowcolor", "bordercolor", "lightcolor", "darkcolor")})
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


def _ka_ms_gruppe(app, box, gid, name, secs, hit, erste, aus=(), auf=False):
    """639zzzg _ms_fill in the style «Kacheln»: the group = a heading on the ground (symbol, name, its first topics in grey), under it
    every topic as a round, opaque field: symbol top left, › top right, name and state at the bottom. Same topics, same order.
    aus: the topics of the drawer «Ausgeschaltet» (one wide field at the end, moveeye-4), auf: it is open"""
    hd = tk.Frame(box, bg=C["bg"]); hd.pack(fill="x", padx=4, pady=(6 if erste else 26, 0))
    tk.Label(hd, text=MS_TK_GIC.get(gid) or TK_GROUP_ICONS.get(gid, "•"), bg=C["bg"], fg=C["mut"] if tk_icons() == "plain" else C["ka_sym"],
             font=("DejaVu Sans", 14), width=2).pack(side="left")
    tx = tk.Frame(hd, bg=C["bg"]); tx.pack(side="left", fill="x", expand=True, padx=(6, 0))
    tk.Label(tx, text=tr(name), bg=C["bg"], fg=C["txt"], font=("DejaVu Sans", 14, "bold"), anchor="w").pack(fill="x")
    tk.Label(tx, text=", ".join(ms_tk_title(x) for x in secs[:3]) + (" …" if len(secs) > 3 else ""), bg=C["bg"], fg=C["mut"], font=("DejaVu Sans", 9),
             anchor="w").pack(fill="x")
    if hit:
        _ka_ms_felder(app, box, hit, 10)
    if aus:                                                   # the drawer: a wide, low field over the whole width; open: its topics as fields under it
        r = tk.Frame(box, bg=C["panel"], cursor="hand2", padx=16, pady=12); r.pack(fill="x", padx=(0, 10), pady=(0 if hit else 10, 10))
        ic = tk.Label(r, text="⏻", bg=C["panel"], fg=C["mut"], font=("DejaVu Sans", 14), cursor="hand2")
        ar = tk.Label(r, text="▾" if auf else "▸", bg=C["panel"], fg=C["ap_chev"], font=("DejaVu Sans", 13, "bold"), cursor="hand2")
        st = _ms_stand(r, 11, cursor="hand2"); mi = tk.Frame(r, bg=C["panel"], cursor="hand2")
        tl = tk.Label(mi, text=tr("Switched off"), bg=C["panel"], fg=C["mut"], font=("DejaVu Sans", 12, "bold"), anchor="w", cursor="hand2")
        kl = tk.Label(mi, text=", ".join(ms_tk_title(x) for x in aus), bg=C["panel"], fg=C["mut"], font=("DejaVu Sans", 9), anchor="w", justify="left", wraplength=600, cursor="hand2")
        ic.pack(side="left"); ar.pack(side="right"); st._feld.pack(side="right", padx=(6, 10)); mi.pack(side="left", fill="x", expand=True, padx=(10, 0)); tl.pack(fill="x"); kl.pack(fill="x")
        mi.bind("<Configure>", lambda e: kl.config(wraplength=max(120, e.width - 8)))
        for w_ in (r, ic, ar, st, st._punkt, st._feld, mi, tl, kl):
            w_.bind("<Button-1>", lambda e: _ms_auf(app, gid))
        tk_rund(r, 16)
        app._ms_faecher.append((gid, aus, st))
        if auf:
            _ka_ms_felder(app, box, aus, 0)


def _ka_ms_felder(app, box, hit, oben):
    """the topics as round fields in columns"""
    grid = tk.Frame(box, bg=C["bg"]); grid.pack(fill="x", pady=(oben, 0))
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
        # the coloured point stands left of the text (moveeye-4); st stays a child of the field itself (tests and tk_rund count on it)
        zl = tk.Frame(t, bg=C["panel"], cursor="hand2"); zl.pack(fill="x", pady=(2, 0))
        pt = tk.Label(zl, text="", bg=C["panel"], fg=C["mut"], font=("DejaVu Sans", 9), padx=0, bd=0, cursor="hand2"); pt.pack(side="left", anchor="n", pady=(2, 0))
        st = tk.Label(t, text="", bg=C["panel"], fg=C["mut"], font=("DejaVu Sans", 10), anchor="w", justify="left", wraplength=150, cursor="hand2")
        st.pack(in_=zl, side="left", fill="x", expand=True, padx=(3, 0)); st._punkt = pt
        for w_ in (t, top, ic, ar, tl, zl, pt, st):
            w_.bind("<Button-1>", lambda e, s_=sec: app._ms_go(s_))
        tk_rund(t, 16)
        labs += [(tl, 0), (st, 18)]
        app._ms_rows.append((sec, st))
    for c in range(cols):
        grid.columnconfigure(c, weight=1, uniform="ka")

    def breite(e):                                            # the text breaks inside its field (two lines at most for the usual names)
        wl = max(90, e.width // cols - 44)
        for l, ab in labs:
            try:
                l.config(wraplength=wl - ab)
            except tk.TclError:
                pass                                          # quiet: the field is already gone (window built again)
    grid.bind("<Configure>", breite, add="+")


# ---- Kacheln: the page «Mehr» of the window (owner 25.12.2026, 10:01, Codewort: «“Mehr” am Pi auch als Kacheln bauen, gleich wie
# “Einstellungen”, und den zusammengedrückten Streifen beheben») ------------------------------------------------------------------
# The buttons still come from App._tk_more_bar (572 and the parts that add theirs): each one of them becomes a field, so nothing can get
# lost - a button that is not in this list stands under «Weitere» with its own sign. Groups and their order = MORE_GROUPS of the web page
# (639zzzb). The order inside a group is the one of this list, fixed (owner 25.12.2026, 11:17: «Ich möchte, dass du an der Reihenfolge
# unterwegs nicht änderst» - his picture; an order set on the web page does not change it). (group, ((English text, symbol in KA_TK), …))
KA_MEHR = (
    ("travel", (("File exchange", "rucksack"), ("Weather", "wetter"), ("Chat with Claude", "chat"), ("Radio", "radio"),
                ("Build yourself", "bauen"), ("Morse mode", "morse"), ("Tour video", "video"),
                ("Follow me", "folge"), ("Examine", "lupe"), ("GoPro (Bluetooth)", "kamera"))),
    ("ask", (("Ask Blinki", "blinki"), ("Manual", "buch"), ("Blinki: rights and behaviour", "regler"), ("Open claude.ai", "welt"),
             ("Claude guide", "roboter"), ("Show Claude guide", "roboter"), ("Cloud costs", "kosten"), ("Scan a sheet", "blatt"),
             ("Read aloud", "ton"))),
    ("play", (("Play area", "stern"), ("Game corner", "wuerfel"))),
    ("help", ()),
    ("device", (("Tools", "kasten"), ("Overview", "felder"), ("Feedback to the developer", "post"), ("About MoveEye", "info"))),
)
KA_MEHR_GSYM = {"travel": "kompass", "ask": "frage", "play": "spiel", "help": "bauen", "device": "schluessel", "other": "felder"}


def ka_symbol(root, name, col):
    """a line symbol of the web page (KA_TK, 639zzzd) as a picture in the colour «col» (kept at the root window); None = not there"""
    m = KA_TK.get(name)
    if not m:
        return None
    cache = root.winfo_toplevel().__dict__.setdefault("_ka_bilder", {})
    key = ("sym", name, str(col).lower())
    if key not in cache:
        import base64, zlib
        a, n, rgb = zlib.decompress(base64.b64decode(m)), KA_TK_SIZE, _tk_rgb(root, col)
        cache[key] = tk.PhotoImage(master=root, data=base64.b64encode(tk_png(n, n, lambda x, y: rgb + (a[y * n + x],))).decode())
    return cache[key]


def ka_mehr_gruppen(knoepfe):
    """[(text, cmd, tip)] of the buttons -> [(group id, English title, [(symbol or None, sign, title, arrow, cmd, tip, English)])] - every
    button exactly once, empty groups are left out"""
    wo = {}
    for g, items in KA_MEHR:
        for i, (en, sym) in enumerate(items):
            wo.setdefault(tr(en), (g, i, en, sym))
    titel = [(g, t) for g, t, _m in MORE_GROUPS] + [MORE_REST]
    out = {g: [] for g, _t in titel}
    for n, (text, cmd, tip) in enumerate(knoepfe):
        z, _x, name = text.partition(" ")
        pfeil = "↗" if name.endswith(" ↗") else "›"          # (the button said «opens in the browser»: the field says it too)
        name = name[:-2] if pfeil == "↗" else name
        g, i, en, sym = wo.get(name, (MORE_REST[0], n, "", None))
        out[g].append((i, n, (sym, z, name, pfeil, cmd, tip, en)))
    return [(g, t, [x[2] for x in sorted(out[g], key=lambda x: x[:2])]) for g, t in titel if out[g]]


def _ka_tipp(app, teile, cmd):
    """a tap that is not the start of scrolling: when the finger / button is let go on the same field (and nothing was scrolled)"""
    def los(e):
        w = teile[0]
        if not app._ka_zug.get("zog") and 0 <= e.x_root - w.winfo_rootx() < w.winfo_width() and 0 <= e.y_root - w.winfo_rooty() < w.winfo_height():
            cmd()
    for w in teile:
        w.bind("<ButtonRelease-1>", los)


def _ka_ziehen(app, w):
    """scroll the page «Mehr» with the finger: press and move up / down on w and everything in it (10 px: before it is a tap). The
    self-check scrolls itself first when it has more lines than it shows (Shift + mouse still marks its text)."""
    z = app._ka_zug

    def ab(e):
        z.update(y=e.y_root, zog=False, wo=app.side_canvas.yview()[0], text=app.h_text.yview()[0] if e.widget is app.h_text else None)

    def zieh(e):
        if "y" not in z or (e.widget is app.h_text and e.state & 1):
            return None
        d = z["y"] - e.y_root
        if not z["zog"] and abs(d) < 10:
            return "break" if e.widget is app.h_text else None
        z["zog"] = True
        if z["text"] is not None and app.h_text.yview() != (0.0, 1.0):
            a, b = app.h_text.yview()
            app.h_text.yview_moveto(max(0.0, z["text"] + d * (b - a) / max(1, app.h_text.winfo_height())))
        else:
            h = max(1, app._ka_innen.winfo_height())
            app.side_canvas.yview_moveto(max(0.0, z["wo"] + d / h))
        return "break"
    if not isinstance(w, ttk.Scrollbar):
        w.bind("<ButtonPress-1>", ab, add="+"); w.bind("<B1-Motion>", zieh, add="+")
    for c in w.winfo_children():
        _ka_ziehen(app, c)


def _ka_mehr_seite(app, left):
    """570 _build_left, tab «Mehr» in Kacheln: the scrolling page - title, every button of «Mehr» as a large field in the groups of the web
    page, under them the fields Wetter / Selbstprüfung / System (frame returned, filled by 570), last the hint «Fertig bestellen»
    (owner 25.12.2026, 11:17, variant A: the groups on top)"""
    aussen = tk.Frame(left, bg=C["bg"]); aussen.grid(row=0, column=0, sticky="nsew")
    cv = tk.Canvas(aussen, bg=C["bg"], bd=0, highlightthickness=0, width=200, height=120)
    sb = ttk.Scrollbar(aussen, orient="vertical", command=cv.yview); cv.configure(yscrollcommand=sb.set)
    sb.pack(side="right", fill="y"); cv.pack(side="left", fill="both", expand=True)
    inner = tk.Frame(cv, bg=C["bg"]); win = cv.create_window((0, 0), window=inner, anchor="nw")
    inner.bind("<Configure>", lambda e: cv.configure(scrollregion=(0, 0, e.width, e.height)))
    cv.bind("<Configure>", lambda e: cv.itemconfigure(win, width=e.width))
    app.right_f, app.side_canvas, app._ka_innen, app._ka_zug = aussen, cv, inner, {}
    tk.Label(inner, text=tr("More"), bg=C["bg"], fg=C["txt"], font=("DejaVu Sans", 22, "bold"), anchor="w").pack(fill="x", padx=4, pady=(0, 4))
    bar = app._tk_more_bar(inner)                             # the buttons of all parts; what is no button (639zj «Fertig bestellen») stays
    kn = sorted((w for w in bar.grid_slaves() if hasattr(w, "_fb")), key=lambda w: (int(w.grid_info()["row"]), int(w.grid_info()["column"])))
    app._ka_mehr = []
    fg = C["mut"] if tk_icons() == "plain" else C["ka_sym"]
    cols = _ka_spalten(app)
    for g, titel, felder in ka_mehr_gruppen([w._fb for w in kn]):
        hd = tk.Frame(inner, bg=C["bg"]); hd.pack(fill="x", padx=4, pady=(22, 0))
        tk.Label(hd, image=ka_symbol(app.root, KA_MEHR_GSYM.get(g, "felder"), fg), bg=C["bg"]).pack(side="left", padx=(4, 0))
        tk.Label(hd, text=tr(titel), bg=C["bg"], fg=C["txt"], font=("DejaVu Sans", 14, "bold"), anchor="w").pack(side="left", padx=(8, 0))
        grid = tk.Frame(inner, bg=C["bg"]); grid.pack(fill="x", pady=(10, 0))
        labs = []
        for n, (sym, zeichen, name, pfeil, cmd, tip, en) in enumerate(felder):
            t = tk.Frame(grid, bg=C["panel"], cursor="hand2", padx=16, pady=14)
            t.grid(row=n // cols, column=n % cols, sticky="nsew", padx=(0, 10), pady=(0, 10))
            grid.rowconfigure(n // cols, uniform="ka")
            top = tk.Frame(t, bg=C["panel"], cursor="hand2", height=30); top.pack(fill="x"); top.pack_propagate(False)   # (› and ↗: the same height)
            im = ka_symbol(app.root, sym, fg)
            ic = tk.Label(top, image=im, bg=C["panel"], cursor="hand2") if im is not None else \
                tk.Label(top, text=zeichen, bg=C["panel"], fg=fg, font=("DejaVu Sans", 15), cursor="hand2")
            ar = tk.Label(top, text=pfeil, bg=C["panel"], fg=C["ap_chev"], font=("DejaVu Sans", 16 if pfeil == "›" else 13, "bold"), cursor="hand2")
            ic.pack(side="left"); ar.pack(side="right")
            tl = tk.Label(t, text=name, bg=C["panel"], fg=C["txt"], font=("DejaVu Sans", 12, "bold"), anchor="w", justify="left", wraplength=170, cursor="hand2")
            tl.pack(fill="x", pady=(14, 0))
            _ka_tipp(app, [t, top, ic, ar, tl], cmd)
            if tip:
                Tip(t, tip)
            tk_rund(t, 16)
            labs.append(tl); app._ka_mehr.append((g, name, t, tl))
            if en == "Manual":                                # the tour of «Mehr» (585) shows this field
                app._g2_more_bar = t
                t._ins_bild = lambda t=t: _ka_ins_bild(app, t)
        for c in range(cols):
            grid.columnconfigure(c, weight=1, uniform="ka")

        def breite(e, labs=labs):
            for l in labs:
                l.config(wraplength=max(90, e.width // cols - 44))
        grid.bind("<Configure>", breite, add="+")
    mid = tk.Frame(inner, bg=C["bg"]); mid.pack(fill="x", padx=(0, 10), pady=(22, 0))
    for w in kn:
        w.destroy()
    rest = bar.grid_slaves()
    if rest:                                                  # «Fertig bestellen»: the same field, round, its text over the whole width
        bar.pack(fill="x", padx=(0, 10), pady=(22, 10)); bar.columnconfigure(0, weight=1)
        for row in rest:
            row.config(highlightthickness=0, padx=8, pady=6); tk_rund(row, 14)
            for w in row.winfo_children():
                if hasattr(w, "_fb"):
                    w.unbind("<Button-1>"); _ka_tipp(app, [w], w._fb[1])
                else:
                    row.bind("<Configure>", lambda e, w=w: w.config(wraplength=max(200, e.width - 330)), add="+")
    return mid


def _ka_ins_bild(app, w):
    """scroll the page «Mehr» so that w is in the picture (the tour, 585)"""
    i = app._ka_innen
    app.side_canvas.yview_moveto(max(0.0, (w.winfo_rooty() - i.winfo_rooty() - 60) / max(1, i.winfo_height())))
    app.root.update_idletasks()


def _ka_mehr_felder(app, mid, wx, sysf, hf):
    """the fields of 570 on the page «Mehr»: left Wetter and under it the Selbstprüfung (8 lines, more by scrolling), right System · CPU
    over the same height, its curves fill the room - no empty surface. wx / sysf = None: hidden with ☰ «Ansicht»"""
    if wx is not None:
        wx.grid_configure(row=0, column=0, sticky="nsew", padx=0)
    hf.grid(row=1, column=0, sticky="nsew", pady=(10 if wx is not None else 0, 0)); mid.rowconfigure(1, weight=1)
    mid.columnconfigure(0, weight=1, uniform="ka")
    if sysf is not None:
        sysf.grid_configure(row=0, column=1, rowspan=2, sticky="nsew", padx=(10, 0)); mid.columnconfigure(1, weight=1, uniform="ka")
        app.cpu_canvas.pack_configure(fill="both", expand=True); app.wifi_canvas.pack_configure(fill="both", expand=True)
        sysf.bind("<Configure>", lambda e: [l.config(wraplength=max(200, e.width - 40)) for l in (app.l_cpu_info, app.l_wifi) if l is not None], add="+")
        app.cpu_canvas.bind("<Configure>", lambda e: app._update_cpu(), add="+")
    tx = app.h_text
    tx.config(height=8)

    def rollt(richtung):                                      # the mouse wheel over the text: the text until its end, then the page
        a, b = tx.yview()
        return a > 0.0 if richtung < 0 else b < 1.0
    tx._ka_rollt = rollt
    tx._ins_bild = lambda: _ka_ins_bild(app, tx)
    _ka_ziehen(app, app.side_canvas)


def _ka_wlan_zeigen(app, an):
    """Kacheln «Mehr»: the line and the curve of the Wi-Fi only while there are data (else an empty grey field)"""
    c = app.wifi_canvas
    if c is None or not c.winfo_exists() or bool(c.winfo_manager()) == an:
        return
    if an:
        app.l_wifi.pack(anchor="w", pady=(6, 0)); c.pack(fill="both", expand=True, pady=(2, 0))
    else:
        app.l_wifi.pack_forget(); c.pack_forget()


# ---- «Einstellungen» with the finger (owner 25.12.2026, 11:17), every style - the look stays ----------------------------------------
# Every part of the page gets the bind tag «MWFinger» in front of its own bindings (<Map>, also what is built later). It keeps the press
# back: moved 10 px = the page scrolls and nothing is triggered; let go without moving = the press and the release are handed on, so a tap
# does exactly what it did. A slider: up / down scrolls, sideways moves it. Text fields and what has its own dragging stay as they are.
_FZ_ART = ("Frame", "Label", "Canvas", "Button", "Checkbutton", "Radiobutton", "TFrame", "TLabel", "TButton", "TCheckbutton", "TRadiobutton", "TCombobox")
_FZ_REGLER = ("TScale", "Scale")


def _fz_bereit(app):
    """once per window: the bindings of the tag «MWFinger»"""
    z = {"w": None}

    def rein(w):
        cv = app.side_canvas
        return app.tab == "settings" and cv is not None and (str(w) == str(cv) or str(w).startswith(str(cv) + ".")) and w.winfo_toplevel() is app.root

    def zeigen(e):
        w = e.widget
        if not isinstance(w, tk.Misc) or getattr(w, "_fz", False) or not rein(w):
            return
        w._fz = True
        art = w.winfo_class()
        if art in _FZ_REGLER or (art in _FZ_ART and not w.bind("<B1-Motion>") and not w.bind("<ButtonRelease-1>")):
            w.bindtags(("MWFinger",) + tuple(w.bindtags()))

    def weiter(seq, e, x, y):                                 # hand on what was kept back
        z["durch"] = True
        try:
            if e.widget.winfo_exists():
                e.widget.event_generate(seq, x=x, y=y, state=e.state & 0xff)
        finally:
            z["durch"] = False

    def ab(e):
        if z.get("durch"):
            return None
        cv = app.side_canvas
        z.update(w=e.widget, x=e.x, y=e.y, wx=e.x_root, wy=e.y_root, art="tipp", cv=cv, wo=cv.canvasy(0) if cv is not None and cv.winfo_exists() else 0)
        return "break"

    def zieh(e):
        if z.get("durch") or z["w"] is not e.widget or z["art"] == "regler":
            return None
        dx, dy = e.x_root - z["wx"], e.y_root - z["wy"]
        if z["art"] == "tipp":
            if max(abs(dx), abs(dy)) < 10:
                return "break"
            if e.widget.winfo_class() in _FZ_REGLER and abs(dx) > abs(dy):
                z["art"] = "regler"
                weiter("<ButtonPress-1>", e, z["x"], z["y"])
                return None
            z["art"] = "rollt"
        cv = z["cv"]
        if cv is not None and cv.winfo_exists():
            b = cv.bbox("all")
            if b and b[3] - b[1] > cv.winfo_height():
                cv.yview_moveto(max(0.0, (z["wo"] - dy - b[1]) / (b[3] - b[1])))
        return "break"

    def los(e):
        if z.get("durch") or z["w"] is not e.widget:
            return None
        art, z["w"] = z["art"], None
        if art == "regler":
            return None
        if art == "tipp":
            weiter("<ButtonPress-1>", e, z["x"], z["y"])
            weiter("<ButtonRelease-1>", e, e.x, e.y)
        return "break"
    app.root.bind_class("MWFinger", "<ButtonPress-1>", ab)
    app.root.bind_class("MWFinger", "<B1-Motion>", zieh)
    app.root.bind_class("MWFinger", "<ButtonRelease-1>", los)
    app.root.bind_all("<Map>", zeigen, add="+")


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
                           ("ka_akz", "panel"), ("ka_akz", "field"), ("ka_sym", "bg"), ("ka_sym", "panel"), ("ap_chev", "panel"), ("ka_grn", "panel"), ("ka_yel", "panel"), ("ka_red", "panel")):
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
    # «Mehr» in Kacheln: every button exactly once, a button nobody knows under «Weitere», every symbol is there
    alle = [en for _g, items in KA_MEHR for en, _s in items]
    assert len(set(alle)) == len(alle) and {s_ for _g, items in KA_MEHR for _e, s_ in items} | set(KA_MEHR_GSYM.values()) <= set(KA_TK), \
        "639zzzzzzzzzzzzzy: Mehr: symbols (werkzeuge/symbole_tk.py)"
    assert [g for g, _i in KA_MEHR] == [g for g, _t, _m in MORE_GROUPS], "639zzzzzzzzzzzzzy: Mehr: the groups of the web page"
    kn = [("• " + tr(en) + (" ↗" if en == "Weather" else ""), None, None) for en in alle] + [("🆕 Something new", None, None)]
    gr = ka_mehr_gruppen(kn)
    namen = [f[2] for _g, _t, fs in gr for f in fs]
    assert sorted(namen) == sorted([tr(en) for en in alle] + ["Something new"]) and gr[-1][0] == MORE_REST[0] and gr[-1][2][0][1] == "🆕", \
        "639zzzzzzzzzzzzzy: Mehr: no button is lost"
    assert [f[3] for _g, _t, fs in gr for f in fs if f[6] == "Weather"] == ["↗"], "639zzzzzzzzzzzzzy: Mehr: ↗ stays"
    assert _ap_font(None, ("DejaVu Sans Mono", 10)) is None, "639zzzzzzzzzzzzzy: Mono stays"
    return "Classic unchanged, Liste (apple) colours, Kacheln colours + contrast, LED dots in the window, ☰ «Stil» with three styles"


SELFTEST_EXTRA.append(("Pi window: style Apple, LED dots (639zzzzzzzzzzzzzy)", tkap_selftest))
