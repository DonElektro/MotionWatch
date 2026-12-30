#@ MoveEye – Teil 639zzzzzzzzzz: Menü-Umbau Fenster (Besitzer 06.12.2026, Auftrag menue-fenster) – das Pi-Fenster zeigt unter «Einstellungen» dieselben Gruppen, Reihenfolge, Namen und Zeilen wie die Web-Seite, aus EINER Quelle (simulator3d/ui_gemeinsam.json «einstellungen» / «subs»); «Fragen & Assistenten» (Blinki, Blinki steuern, Claude, Cloud & Modell) und Homepage mit den Setzern von /api/zentral, «Darstellung & Sprache», Web-eigene Zeilen mit «🌐 Im Browser öffnen». Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: fenster, programm
#@ Einstieg: mf_groups(), mf_open_row()
#@ Überschreibt: App._blinki_win (639zzzzk_blinki_web), App._build_section (639zzzzzzzzx)
#@ Startet: –
#@ Tests: mf_selftest
#@ Entscheide: Pi-Fenster zeigt dieselben Gruppen, Reihenfolge und Namen wie das Web (Besitzer 06.12.2026, Auftrag menue-fenster)
# ----------------------------------------------------------------------------
# * TK_GROUPS bleibt die innere Liste (IDs und Namen = Web GROUPS 530 = ui_gemeinsam.json «groups», Prüfung 639p; viele Teile hängen
#   ihre Abschnitte dort an). Sichtbar ist - wie im Web der Mehr-Stil (639zzzg MS_PAGES «settings») - die Liste «einstellungen»:
#     sec:<Abschnitt>   -> dieser Abschnitt            grp:<id>  -> alle Abschnitte der TK-Gruppe      ~grp:<id> -> deren Rest
#     z:<Karte>         -> Karte von /api/zentral (MZ_ITEMS, die Setzer der Teile; Geheimnisse nur hinein)
#     Web-Karte         -> der Fenster-Teil (MF_CARD), Web-eigene Zeilen -> eine Seite mit «🌐 Im Browser öffnen»
#   Was keine Zeile hat (neue Teile), kommt in die letzte Gruppe (wie bisher «System»). Reiter «Schutz» und «Simulator»: wie bisher.
# * Unterabschnitte «Name ▸» in den Teilen: 639c (_menu_tk_subs, tk_sub_of); KI-Modell / Tierart aus demselben Feld (unten).
# ----------------------------------------------------------------------------
MF_CARD = {"source": "Video source", "batt": "Battery", "wifi": "Wi-Fi / hotspot", "guest": "Guest access", "relayset": "Relays",
           "tune": "Improve detection", "system": "_System", "#wt-card": "_Walk test", "g2:setup": "_Setup", "#mwb-icons-card": "_Look",
           "#fx-card": "_Look", "@cams": "@cams", "@log": "@log", "applehome": "applehome"}
MF_SKIP = ("th:",)                                         # the three thermal cards of the web page: the window shows the whole part «Thermal camera»
MF_PAGES = {"@cams": ("Cameras", "▣", "/cams"), "@log": ("Log", "☰", "/log"), "applehome": ("Apple Home", "⌂", "/settings#s=applehome")}
MF_Z = {"blinki": ("Blinki", "☺", "/blinki"), "bsteuern": ("Blinki: control", "⚙", "/blinki/steuern"), "claude": ("Claude", "✎", "/claude"),
        "cloud": ("Cloud & model", "☁", "/claude/kosten"), "homepage": ("Homepage", "⌂", "/homepage")}   # title, symbol, page (without the zip)
MF_PSEUDO = {"_Walk test": ("Walk test", "➜"), "_Setup": ("Setup & factory settings", "⊕"), "_Look": ("Colours, language, symbols", "◐")}
TK_PSEUDO.update(MF_PSEUDO)
TK_PSEUDO.update(MF_PAGES)
TK_PSEUDO.update("z:" + k for k in MF_Z)
for _k, (_t, _ic) in MF_PSEUDO.items():
    TK_ROW_TITLES[_k] = _t; TK_SUB_ICONS[_k] = _ic
for _k, (_t, _ic, _p) in MF_PAGES.items():
    TK_ROW_TITLES[_k] = _t; TK_SUB_ICONS[_k] = _ic
for _k, (_t, _ic, _p) in MF_Z.items():
    TK_ROW_TITLES["z:" + _k] = _t; TK_SUB_ICONS["z:" + _k] = _ic
# the row titles of the web page (MS_PAGES «settings»: «Kopf» in three rows, «Passwort & Benutzer» …); without the zip the three of «Kopf»
TK_ROW_TITLES.update({"Camera / Servos": "Head", "Automatic head movement": "Automation", "Servo motion & safety": "Safety"})
_mf_tkg = {g[0]: [s for s in g[2] if s] for g in TK_GROUPS}
for _gk, _its in (globals().get("MS_PAGES") or {}).get("settings") or []:
    for _r in _its:
        if len(_r) > 4 and _r[4]:
            _t = _r[0][1:] if _r[0].startswith("@") and _r[0][1:5] == "sec:" else _r[0]
            if _t.startswith("sec:"):
                TK_ROW_TITLES[_t[4:]] = _r[4]
            elif _t.startswith("grp:") and len(_mf_tkg.get(_t[4:], [])) == 1:
                TK_ROW_TITLES[_mf_tkg[_t[4:]][0]] = _r[4]
            elif _t in MF_CARD and MF_CARD[_t].startswith("_"):   # 21.12.2026: a web card with its own row title (card «system» = «Pi-System»)
                TK_ROW_TITLES[MF_CARD[_t]] = _r[4]
TK_SUB_ICONS.setdefault("Automatic head movement", "✱"); TK_SUB_ICONS.setdefault("Servo motion & safety", "⚠")
for _it in globals().get("MZ_ITEMS") or []:                # 🔍: the settings of a card are found in the window too
    TK_ROW_WORDS.setdefault("z:" + _it["card"], []).append(_it["label"])

_HX_MF = {
    "Colours, language, symbols": ("Farben, Sprache, Symbole", "Couleurs, langue, symboles", "Colori, lingua, simboli", "Colurs, lingua, simbols"),
    "This is set on the web page.": ("Das stellst du auf der Web-Seite ein.", "Cela se règle sur la page web.", "Questo si imposta sulla pagina web.",
                                     "Quai vegn reglà sin la pagina web."),
    "More settings in «Expert».": ("Weitere Einstellungen in «Experte».", "Plus de réglages en «Expert».", "Altre impostazioni in «Esperto».",
                                   "Ulteriurs parameters en «Expert»."),
    "Apple Home": ("Apple Home", "Apple Home", "Apple Home", "Apple Home"),
}
hx_register(_HX_MF)
for _g in (globals().get("UI_GEMEINSAM") or {}).get("einstellungen") or []:     # the group names in 5 languages (same file as the web page)
    _n = _g.get("names") or {}
    if _n.get("en"):
        DE.setdefault(_n["en"], _n.get("de") or _n["en"])
        for _L in ("fr", "it", "rm"):
            TRX[_L].setdefault(_n["en"], _n.get(_L) or _n["en"])

# «KI-Modell» / «Tierart» (570 / 593): the keys from the same field as the web page (ui_gemeinsam.json «subs»)
_mf_ai = tuple(x[1] for x in TOGGLES + SLIDERS + TEXTS if x[0] == "AI detection" and tk_sub_of(x[1]) == "aimodel")
_mf_sp = tuple(x[1] for x in TOGGLES + SLIDERS + TEXTS if x[0] == "AI detection" and tk_sub_of(x[1]) == "species")
if _mf_ai:
    TK_AI_MODEL_KEYS = _mf_ai
if _mf_sp:
    TK_SPECIES_KEYS = _mf_sp


# the manual: one line in the chapter «Einstellungen: alles an einem Ort» (639zzzzzzzzz, de / en in HELP_PAGE, fr / it / rm in HELP_X)
HELP_MF = {
    "de": "<li><b>Pi-Fenster:</b> die Einstellungen im Fenster haben dieselben Gruppen, Zeilen und Unterabschnitte «Name ▸» wie die Web-Seite. Blinki, "
          "Blinki steuern, Claude, Cloud &amp; Modell und Homepage stellst du dort auch ein (nur der Administrator); was nur im Browser geht (z. B. Rechte von "
          "Blinki, Preisliste, Apple Home), hat «🌐 Im Browser öffnen». Das Fenster «Blinki fragen» hat unten «⚙ Einstellungen». "
          "Was aus ist, liegt im Fenster und auf der Web-Seite zuunterst in jeder Gruppe im Fach «Ausgeschaltet». Grün läuft, gelb fehlt noch etwas, grau ist aus.</li>",
    "en": "<li><b>Pi window:</b> the settings in the window have the same groups, rows and sub-sections «Name ▸» as the web page. Blinki, Blinki control, "
          "Claude, cloud &amp; model and homepage can be set there too (only the administrator); what only works in the browser (e.g. the rights of Blinki, "
          "the price list, Apple Home) has «🌐 Open in the browser». The window «Ask Blinki» has «⚙ Settings» at the bottom. "
          "What is off lies at the bottom of each group in the drawer «Switched off», in the window and on the web page. Green is running, yellow still needs something, grey is off.</li>",
    "fr": "<li><b>Fenêtre du Pi :</b> les réglages de la fenêtre ont les mêmes groupes, lignes et sous-sections «Nom ▸» que la page web. Blinki, Claude, "
          "cloud et modèle et le site web s’y règlent aussi (seulement l’administrateur) ; ce qui ne marche que dans le navigateur a «🌐 Ouvrir dans le navigateur». "
          "Ce qui est désactivé se trouve en bas de chaque groupe dans le tiroir «Désactivés», dans la fenêtre et sur la page web. Vert : ça tourne, jaune : il manque quelque chose, gris : désactivé.</li>",
    "it": "<li><b>Finestra del Pi:</b> le impostazioni nella finestra hanno gli stessi gruppi, righe e sottosezioni «Nome ▸» della pagina web. Blinki, Claude, "
          "cloud e modello e sito web si impostano anche lì (solo l’amministratore); ciò che funziona solo nel browser ha «🌐 Apri nel browser». "
          "Ciò che è spento sta in fondo a ogni gruppo nel cassetto «Spenti», nella finestra e sulla pagina web. Verde: in funzione, giallo: manca qualcosa, grigio: spento.</li>",
    "rm": "<li><b>Fanestra dal Pi:</b> ils parameters en la fanestra han las medemas gruppas, lingias e sutsecziuns «Num ▸» sco la pagina web. Blinki, Claude, "
          "cloud e model e la pagina d’internet pon ins er reglar là (mo l’administratur); quai che va mo en il navigatur ha «🌐 Avrir en il navigatur». "
          "Tge ch’è deactivà è giudim en mintga gruppa en il truclet «Deactivads», en la fanestra e sin la pagina web. Verd funcziunescha, mellen manca anc insatge, grisch è deactivà.</li>",
}


def _help_mf(doc, lang):
    i = doc.find('<section id="einstellungen-ort"')
    j = doc.find("</ul></section>", i) if i >= 0 else -1
    if j < 0 or HELP_MF[lang][:30] in doc[i:j]:
        return doc
    return doc[:j] + HELP_MF[lang] + doc[j:]


_hp_en_mf = HELP_PAGE.find('<div lang="en">')
if _hp_en_mf > 0:
    HELP_PAGE = _help_mf(HELP_PAGE[:_hp_en_mf], "de") + _help_mf(HELP_PAGE[_hp_en_mf:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_mf(HELP_X[_L], _L)


def mf_groups(tab, groups):
    """the visible groups of a tab of the window: «settings» = ui_gemeinsam.json «einstellungen» (like the web page), the others unchanged"""
    E = (globals().get("UI_GEMEINSAM") or {}).get("einstellungen") or []
    if tab != "settings" or not E:
        return groups
    tkg = {g[0]: [s for s in g[2] if s] for g in TK_GROUPS}
    simple = ui_simple_now()                               # 570 _build_sidebar: the choice of this tab (_G2_SIMPLE)
    zc = globals().get("MZ_CARDS") or {}
    rows = []
    for g in E:
        items = []
        for c in g.get("cards") or []:
            if c.startswith(MF_SKIP):
                continue
            if c.startswith("sec:"):
                items.append(c[4:])
            elif c.startswith("grp:"):
                items += tkg.get(c[4:], [])
                # 19.12.2026 (owner): the cards of /api/zentral of this group (Homepage in «dev») right after its rows, like the web page;
                # «dev» only with the developer area (like its sections, simple_hidden 639c)
                if c[4:] != "dev" or CFG.get("dev_area"):
                    items += ["z:" + k for k, v in zc.items() if v[0] == c[4:] and k in MF_Z and not (simple and not v[3])]
            elif c.startswith("~grp:"):
                items.append(("~", c[5:]))
            elif c.startswith("z:"):
                if c[2:] in MF_Z and not (simple and c[2:] in zc and not zc[c[2:]][3]):   # «Simple»: only the cards the web page shows there
                    items.append(c)
            elif c in MF_CARD:
                items.append(MF_CARD[c])
        rows.append((g, items))
    used = {s for _g, it in rows for s in it if isinstance(s, str)}
    out = []
    for g, items in rows:
        secs = []
        for s in items:
            for x in (tkg.get(s[1], []) if isinstance(s, tuple) else [s]):
                if (x not in used or not isinstance(s, tuple)) and x not in secs:
                    secs.append(x)
        out.append([g["id"], (g.get("names") or {}).get("en") or g["id"], secs])
    placed = {s for g in out for s in g[2]}
    other = {s for g in TK_GROUPS if TK_GROUP_TAB.get(g[0], "settings") != "settings" for s in g[2] if s} | set(TK_INSIDE)
    rest = [s for s in SECTIONS if s not in placed and s not in other]
    if rest and out:
        out[-1][2] += rest                                 # parts added later: under «System & Updates» (before: «System»)
    return out


def mf_open_row(app, sec):
    """open a row of the window settings (e.g. from the Blinki window)"""
    if getattr(app, "tab", None) == "settings":
        app._ms_go(sec)
    else:
        app._ms_next = sec
        app._tab("settings")


if GUI_OK:
    _mf_build_section_base = App._build_section

    def _mf_tk_note(sbody, text):
        ttk.Label(sbody, text=text, style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w", pady=(4, 0))

    def _mf_tk_browser(self, sbody, path, text=None):
        ttk.Button(sbody, text="🌐 " + (text or tr("Open in the browser")) + " ›", command=lambda: self._open_page(path)).pack(fill="x", pady=(6, 0))

    def _mf_tk_item(self, parent, x, err):
        """one setting of a card of /api/zentral - the setter of its part (mz_set), secrets only go in"""
        k, kind, lab = x["key"], x["kind"], tr(x["label"])

        def put(v):
            ok_, why = mz_set(k, v)
            err.config(text="" if ok_ else "⚠ " + (tr_err(why) if "tr_err" in globals() else tr(why)))
            return ok_
        if kind == "bool":
            cur = lambda: bool(mz_value(k) if "mz_value" in globals() else CFG.get(k))   # 19.12.2026: info_standard 1 / 2 = on / off
            tg = Toggle(parent, lab, cur(), lambda val: (put(val), tg.set(cur())))
            tg.pack(fill="x", pady=3)
            return
        if kind == "enum":
            pairs = [(a, tr(b)) for a, b in x["extra"]]
            back = {l_: a for a, l_ in pairs}
            ttk.Label(parent, text=lab, style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w", pady=(8, 0))
            cb = ttk.Combobox(parent, values=[l_ for _a, l_ in pairs], state="readonly")
            cb.set(dict(pairs).get(CFG.get(k), str(CFG.get(k) or ""))); cb.pack(fill="x", pady=(2, 0))
            cb.bind("<<ComboboxSelected>>", lambda e: (self.root.focus_set(), put(back.get(cb.get(), cb.get()))))
            return
        if kind not in ("num", "int", "text", "secret"):
            return                                         # «local» (this browser), «area» (price list): on the web page
        rng = (" (%s … %s)" % (x["extra"][0], x["extra"][1])) if kind in ("num", "int") and x.get("extra") else ""
        ttk.Label(parent, text=lab + rng, style="Mut.TLabel", wraplength=330, justify="left").pack(anchor="w", pady=(8, 0))
        var = tk.StringVar(value="" if kind == "secret" else str(CFG.get(k, "")))
        row = ttk.Frame(parent); row.pack(fill="x", pady=(2, 0))
        ent = tk.Entry(row, textvariable=var, show="•" if kind == "secret" else "", bg=C["field"], fg=C["txt"], insertbackground=C["txt"],
                       relief="flat", highlightthickness=1, highlightbackground=C["line"], highlightcolor=C["acc"])
        ent.pack(side="left", fill="x", expand=True)

        def save(_e=None):
            v = var.get()
            if kind == "secret":
                if v.strip() and put(v.strip()):
                    var.set(""); st.config(text="(" + tr("set") + ")")
            elif v.strip() != str(CFG.get(k, "")):
                if not put(v.strip()):
                    var.set(str(CFG.get(k, "")))
        for ev in ("<Return>", "<FocusOut>"):
            ent.bind(ev, save)
        st = ttk.Label(row, text=("(" + tr("set") + ")") if kind == "secret" and CFG.get(k) else "", style="Mut.TLabel")
        st.pack(side="left", padx=4)

    def _mf_tk_z(self, cid, sbody):
        """a card of «Fragen & Assistenten» / Homepage: what the window can set, the rest with «🌐 Im Browser öffnen»"""
        zc = (globals().get("MZ_CARDS") or {}).get(cid)
        links = zc[4] if zc else [(MF_Z[cid][0], MF_Z[cid][2])]
        if cid == "blinki" and getattr(self, "_blinki_win", None):
            ttk.Button(sbody, text="💬 " + tr("Ask Blinki") + " …", command=self._blinki_win).pack(fill="x", pady=(2, 0))
        items = [x for x in (mz_items_here() if "mz_items_here" in globals() else []) if x["card"] == cid]
        if CFG.get("lock_on"):                             # /api/zentral: only the administrator, not in the operator mode
            _mf_tk_note(sbody, "🔐 " + tr("only the administrator"))
            items = []
        simple = ui_simple_now()
        show =[x for x in items if x["kind"] in ("bool", "enum", "num", "int", "text", "secret") and (x["simple"] or not simple)]
        err = ttk.Label(sbody, text="", style="Mut.TLabel", foreground=C["red"], wraplength=330, justify="left")
        for x in show:
            if not (x.get("sub") or tk_sub_of(x["key"])):
                _mf_tk_item(self, sbody, x, err)
        S = tk_subs()
        subs = sorted({x.get("sub") or tk_sub_of(x["key"]) for x in show} - {""}, key=lambda s_: (S.get(s_) or {}).get("order", 99))
        for sid in subs:
            its = [x for x in show if (x.get("sub") or tk_sub_of(x["key"])) == sid]
            fb = _menu_tk_fold(self, sbody, tk_sub_name(sid), len(its), "sub:z:" + cid + ":" + sid, raw=True)
            for x in its:
                _mf_tk_item(self, fb, x, err)
        err.pack(anchor="w", pady=(4, 0))
        if simple and len(show) < len([x for x in items if x["kind"] != "local"]):
            _mf_tk_note(sbody, tr("More settings in «Expert»."))
        if not show:
            _mf_tk_note(sbody, tr("This is set on the web page."))
        for t_, p_ in links:
            _mf_tk_browser(self, sbody, p_, tr(t_))

    def _mf_tk_look(self, sbody):
        """«Darstellung» (bis 21.12.2026 «Darstellung & Sprache»): what the window has (light / dark, language, symbols) - the same values as the web pages"""
        ttk.Label(sbody, text=tr("Theme")).pack(anchor="w", pady=(2, 2))
        bf = ttk.Frame(sbody); bf.pack(fill="x")
        for i_, (v_, l_) in enumerate((("dark", "Dark"), ("light", "Light"))):
            ttk.Button(bf, text=("● " if CFG.get("theme") == v_ else "") + tr(l_),
                       command=lambda v_=v_: None if CFG.get("theme") == v_ else self.toggle_theme()).grid(row=0, column=i_, sticky="ew", padx=(0, 4))
            bf.columnconfigure(i_, weight=1)
        ttk.Label(sbody, text=tr("Language")).pack(anchor="w", pady=(10, 2))
        cb = ttk.Combobox(sbody, state="readonly", values=[LANG_NAMES[k] for k in LANGS]); cb.set(LANG_NAMES.get(cur_lang(), cur_lang())); cb.pack(fill="x")
        cb.bind("<<ComboboxSelected>>", lambda e: (self.root.focus_set(), self._set("lang", LANGS[cb.current()]), self._rebuild()))
        ttk.Label(sbody, text=tr("Symbols")).pack(anchor="w", pady=(10, 2))
        sf = ttk.Frame(sbody); sf.pack(fill="x")
        for i_, (v_, l_) in enumerate((("color", "🎨 " + tr("Symbols coloured")), ("plain", "◯ " + tr("plain")))):
            ttk.Button(sf, text=("● " if tk_icons() == v_ else "") + l_, command=lambda v_=v_: self._set_icons(v_)).grid(row=0, column=i_, sticky="ew", padx=(0, 4))
            sf.columnconfigure(i_, weight=1)
        _mf_tk_browser(self, sbody, "/settings#s=" + "%23fx-card", tr("Sub-pages"))

    def _mf_build_section(self, sec, sbody, settings_parent=None):
        if sec.startswith("z:") and sec[2:] in MF_Z:
            return _mf_tk_z(self, sec[2:], sbody)
        if sec in MF_PAGES:
            _mf_tk_note(sbody, tr("This is set on the web page."))
            return _mf_tk_browser(self, sbody, MF_PAGES[sec][2])
        if sec == "_Look":
            return _mf_tk_look(self, sbody)
        if sec == "_Walk test":
            return ttk.Button(sbody, text="🚶 " + tr("Walk test") + " – " + tr("How far does MoveEye see you?"), command=self._walktest).pack(fill="x", pady=(2, 0))
        if sec == "_Setup":
            ttk.Button(sbody, text="🧭 " + tr("Setup"), command=self._tk_setup_again).pack(fill="x", pady=(2, 0))
            ttk.Button(sbody, text=tr("⚠ Reset to factory settings …"), command=self._g2_factory).pack(fill="x", pady=(6, 0))
            return None
        return _mf_build_section_base(self, sec, sbody, settings_parent)

    def _mf_groups_view(self, tab, groups):
        return mf_groups(tab, groups)

    # wraps: App._build_section (after all parts: the rows of the web page that are no settings part)
    App._build_section = _mf_build_section
    App._tk_groups_view = _mf_groups_view

    if getattr(App, "_blinki_win", None):
        _mf_blinki_win_base = App._blinki_win

        def _mf_blinki_win(self):                           # + «⚙ Einstellungen» (like the web page /blinki): the card Blinki
            _mf_blinki_win_base(self)
            w = getattr(self, "_blinki_top", None)
            if w is not None and w.winfo_exists() and not getattr(w, "_mf_set", False):
                w._mf_set = True
                self._fbtn(w, "⚙ " + tr("Settings"), lambda: (w.destroy(), mf_open_row(self, "z:blinki"))).pack(side="bottom", anchor="w", padx=12, pady=(0, 6))
        # wraps: App._blinki_win
        App._blinki_win = _mf_blinki_win


def mf_selftest():
    """the window shows the groups of ui_gemeinsam.json «einstellungen» (same order and names as the web page), every settings part
    of the tab has a row, «Kopf» in three rows, «Fragen & Assistenten» with Blinki / Claude / Führer, sub-sections from «subs»"""
    E = UI_GEMEINSAM.get("einstellungen") or []
    assert E, "ui_gemeinsam.json: block «einstellungen» missing"
    keep = getattr(_G2_SIMPLE, "v", None)
    try:
        _G2_SIMPLE.v = False                                # «Expert»: every row
        G = mf_groups("settings", [])
    finally:
        _G2_SIMPLE.v = keep
    assert [g[0] for g in G] == [g["id"] for g in E], "window: the groups of «einstellungen» in the same order"
    for g, e in zip(G, E):
        for L in ("de", "fr", "it", "rm"):
            assert tr(g[1], L) == e["names"][L], "window: name of %s (%s)" % (g[0], L)
    placed = [s for g in G for s in g[2]]
    assert len(placed) == len(set(placed)), "window: a row twice " + str([s for s in placed if placed.count(s) > 1][:3])
    cam = next(g for g in G if g[0] == "camhead")[2]
    assert cam[cam.index("Camera / Servos") + 1:cam.index("Camera / Servos") + 3] == ["Automatic head movement", "Servo motion & safety"], "«Kopf» in three rows"
    ask = next(g for g in G if g[0] == "assist")[2]
    assert "z:blinki" in ask and "z:claude" in ask and ("Guide" in ask or "Guide" not in SECTIONS), "«Fragen & Assistenten» " + str(ask)
    if (globals().get("MZ_CARDS") or {}).get("homepage"):    # 19.12.2026: Homepage only in the group Entwickler, only with the developer area
        keep_d = CFG.get("dev_area")
        try:
            _G2_SIMPLE.v = False
            for on in (False, True):
                CFG["dev_area"] = on
                hp = [g[0] for g in mf_groups("settings", []) if "z:homepage" in g[2]]
                assert hp == (["system"] if on else []), "window: «Homepage» with the developer rows %s (dev_area %s)" % (hp, on)
        finally:
            _G2_SIMPLE.v = keep; CFG["dev_area"] = keep_d
    other = {s for g in TK_GROUPS if TK_GROUP_TAB.get(g[0], "settings") != "settings" for s in g[2] if s} | set(TK_INSIDE)
    miss = [s for s in SECTIONS if s not in placed and s not in other]
    assert not miss, "window: settings parts without a row " + str(miss)
    for s in placed:
        assert s in SECTIONS or s in TK_PSEUDO, "window: row without a part " + s
    assert tk_sub_of("led_col_off") == "colours" and tk_sub_of("chg_care") == "charging" and tk_sub_name("colours", "de") == "Farben", "sub-sections"
    assert "ai_model" in TK_AI_MODEL_KEYS and "species_on" in TK_SPECIES_KEYS, "KI-Modell / Tierart from «subs»"
    if 'id="einstellungen-ort"' in HELP_PAGE:
        assert HELP_MF["de"][:30] in HELP_PAGE and HELP_MF["en"][:30] in HELP_PAGE, "manual de / en: the window"
        assert all(HELP_MF[L][:30] in HELP_X.get(L, "") for L in ("fr", "it", "rm") if 'id="einstellungen-ort"' in HELP_X.get(L, "")), "manual fr / it / rm"
    for k in _HX_MF:
        assert DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")), "text " + k
    return "%d groups, %d rows in the window (same as the web page), %d sub-sections" % (len(G), len(placed), len(tk_subs()))


SELFTEST_EXTRA.append(("Menu rebuild: the window like the web page (639zzzzzzzzzz)", mf_selftest))
