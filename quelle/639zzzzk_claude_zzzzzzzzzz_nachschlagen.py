#@ MoveEye – Teil 639zzzzk_claude_zzzzzzzzzz_nachschlagen: «Chatten mit Claude» – «MoveEye-Wissen» (eine Markdown-Datei in Kapiteln, zur Laufzeit aus den Daten der laufenden Version erzeugt: alle Funktionen, Menüs Webseite und Pi-Fenster, Anleitung, Neuerungen, Hardware und Pins, Bau, Fehlerkatalog; geschwärzt) und das Werkzeug «🔎 Wissen nachschlagen» (knowledge_search: Kapitelverzeichnis, Suche, Kapitel seitenweise, höchstens ~8000 Zeichen pro Aufruf). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm
#@ Einstieg: ckn_doc() (die Wissensdatei als Markdown), ckn_sections(), ckn_search(), ckn_run(), _ckn_sys_hook (CC_SYSTEM_HOOKS),
#@    _ckn_view_hook (CC_VIEW_HOOKS), CKN_HOOK (CC_TOOL_HOOKS)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/claude_nachschlagen_test.py, werkzeuge/claude_regeln_test.py, werkzeuge/schliessen_alle_test.py, ckn_selftest
#@ Entscheide: Claude im MoveEye-Chat soll MoveEye in- und auswendig kennen: Wissensdatei aus vorhandenen Quellen, Werkzeug «🔎 Wissen
#@    nachschlagen» ab Werk an (Auftrag des Besitzers 21.12.2026, freigegeben); moveeye_info darin aufgegangen, ein Schalter claude_info_on (Besitzer 21.12.2026 «1a2ja»)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (21.12.2026, freigegeben): «Claude» im MoveEye-Chat soll MoveEye in- und auswendig kennen.
#  Wissensdatei  «MoveEye-Wissen», Markdown in Kapiteln («## …», Abschnitte «### …»). Erzeugt ZUR LAUFZEIT aus den Daten der laufenden
#                Version (Entscheid: robuster als eine Datei beim Bauen – braucht keine Entwickler-Kopie, keine Datei in der ZIP, passt
#                immer genau zur Version; einmal pro Prozess beim ersten Nachschlagen, danach im Speicher). Nichts von Hand gepflegt:
#                  Funktionen       Liste «Alle … Funktionen» der Gästeseite (AFG / AFF in INFO_HTML_GZ, Teil 620 + fl_liste(), Teil 639zzzzeb)
#                  Menüs Webseite   Leiste und Mehr (_cci_menus, Teil 639zzzzk_claude_z_regeln: NAV_ITEMS, MORE_PAGE, MORE_GROUPS);
#                                   Einstellungen und Unterseiten aus MS_PAGES (639zzzg, = ui_gemeinsam.json «einstellungen») mit den
#                                   Karten, ihren Beschreibungen und den Einstellungen (TOGGLES / SLIDERS / TEXTS, MZ_ITEMS, Schlüssel)
#                  Pi-Fenster       Einstellungs-Gruppen TK_GROUPS (_cci_settings)
#                  Anleitung        HELP_PAGE, deutscher Teil, alle Abschnitte, ab 5.19.0 auch «Probleme lösen» (faq; Entscheid des
#                                   Besitzers 22.12.2026, CCI_SKIP_HELP in 639zzzzk_claude_z_regeln), dazu der Fehlerkatalog
#                  Neuerungen       Änderungsliste (Kopf der Programmdatei über zd_source(), neueste zuerst, CKN_NEWS Versionen, gekürzt)
#                  Hardware / Pins  gpio_belegt(), Hardware-Einstellungen (Adressen, Kanäle – keine Zugangsdaten), Abschnitt «## Hardware»
#                                   aus CLAUDE.md (nur wenn eine Entwickler-Kopie / der Programm-Ordner sie hat, cck_root), Masse und
#                                   Materialliste aus GEH_BAU (_cci_hardware); Bau und Verkabelung (_cci_build)
#                  Fehlerkatalog    FEHLER_KATALOG (simulator3d/fehler_katalog.json, Teil 639u)
#                Geschwärzt mit cck_scrub (Teil 639zzzzk_claude_zzzzzzzzz_wissen: Cloud-Schlüssel, «key / token / passwort = …», lange
#                Hex-Ketten, private claude.ai-Links).
#  Werkzeug      knowledge_search (Haken-Liste CC_TOOL_HOOKS, Teil 639zzzzk_claude_werkzeuge): ohne Eingabe das Kapitelverzeichnis;
#                query = Suchbegriffe (Abschnitte nach Treffern, die besten zuerst); chapter = Kapitel oder Abschnitt (Kapitel seitenweise,
#                page; section = die frühere MoveEye-Beschreibung cci_doc in der Sprache des Benutzers). Höchstens CKN_MAX Zeichen pro Aufruf.
#                Schalter claude_info_on (der frühere «📖 MoveEye-Beschreibung», ab Werk AN, nur Administrator) unter
#                «⚙️ Werkzeuge»; ein Satz im Systemtext (CC_SYSTEM_HOOKS): bei Fragen zu MoveEye zuerst nachschlagen. Nur lesen, keine
#                Gerätedaten (ausser den Pins / Adressen der Hardware-Einstellungen), keine Einstellungswerte sonst.
#  Zusammengelegt (Besitzer 21.12.2026, «1a2ja»): das ältere Werkzeug moveeye_info (Teil 639zzzzk_claude_z_regeln) ist in diesem
#                aufgegangen – seine Abschnitte über section (gleiche Texte, seitenweise), sein Schalter claude_info_on, Symbol 🔎.
#                «Probleme lösen» (faq) ist ab 5.19.0 dabei (Besitzer 22.12.2026), ebenso der Fehlerkatalog.
# Test: werkzeuge/claude_nachschlagen_test.py (im eigenen Prozess, ohne Cloud).
# ----------------------------------------------------------------------------
CLAUDE_NACHSCHLAGEN_PY = r'''import unicodedata as _cknud
CKN_MAX = 8000                  # characters given to Claude per call at most
CKN_NEWS = 40                   # versions of the change list (newest first)
CKN_NEWS_CHARS = 700            # characters of one version in the change list
CKN_HITS = 6                    # sections in one search answer at most
CKN_MORE = 12                   # further hits named by title only
CKN = {"lock": threading.Lock(), "doc": None, "ver": None, "secs": None, "t": 0.0, "ms": 0}
CKN_TITLE = "MoveEye-Wissen"
CKN_TOOL = ("knowledge_search",
            "Look things up about MoveEye (the camera guard on a Raspberry Pi this chat runs in), made from this very version. Call it "
            "only for questions about MoveEye, not for other topics. Two sources: "
            "(1) «MoveEye-Wissen», the knowledge file (German): all features, the menus of the web page and the Pi window (where each "
            "setting is), the manual, what is new, hardware and GPIO pins, building and wiring, the error catalogue. Without input: the "
            "list of chapters. query: search words (German works best, e.g. «Akku Stromsparen» or «GPIO 12») gives the best matching "
            "sections. chapter: a chapter or section name from the list. "
            "(2) section: the description of MoveEye in the user's language (German or English): «overview» (what MoveEye is and the "
            "list of sections), «menus», «settings», «hardware», «build» or «help:<id>» (a part of the manual, e.g. «help:alarm»). "
            "Long texts come in pages (page 1, 2 …), at most about %d characters per call." % CKN_MAX,
            {"query": {"type": "string", "maxLength": 200}, "chapter": {"type": "string", "maxLength": 120},
             "section": {"type": "string", "maxLength": 60}, "page": {"type": "integer", "minimum": 1, "maximum": 200}}, [])
CKN_SYS = (" This chat runs inside MoveEye %s (a camera guard on a Raspberry Pi for camping, house and garden). For every question about "
           "MoveEye itself (operation, features, where something is in the menus, settings, manual, what is new, hardware, pins, building, "
           "error messages) FIRST look it up with the tool knowledge_search - do not guess; then answer in the user's language and name "
           "the menu path.")
CKN_PAGES = (("settings", "Einstellungen", "/settings"), ("protect", "Schutz", "/protect"), ("history", "Verlauf", "/history"),
             ("cams", "Kameras", "/cams"), ("sim", "Simulator", "/sim"))
CKN_HW_KEYS = ("servo_driver", "pca_address", "pca_pan_ch", "pca_tilt_ch", "light_white_out", "light_ir_out", "charge_led_on", "charge_led_gpio",
               "btn_on", "btn_gpio_protect", "btn_gpio_ack", "cled_tap_gpio", "wind_gpio", "solar_on", "solar_addr", "thermal_on", "ups_type")


def ckn_on():
    """one switch for the description and the knowledge: claude_info_on (639zzzzk_claude_z_regeln, «⚙️ Werkzeuge» and Settings › Claude)"""
    return bool(CFG.get("claude_info_on", True))


def ckn_fold(s):
    """lower case without accents (ä → a, é → e, ß → ss): for the search"""
    s = _cknud.normalize("NFKD", str(s or "").lower().replace("ß", "ss"))
    return "".join(c for c in s if not _cknud.combining(c))


def _ckn_de(x):
    """a text of the program in German (the English key if there is none)"""
    x = str(x or "")
    try:
        return str(_cci_tr(x, "de")) if "_cci_tr" in globals() else str(tr(x, "de"))
    except Exception:
        return x


def _ckn_shift(md):
    """a Markdown text that has its own headings: «# x» goes (the chapter is the title), «## x» -> «### x», «### x» -> «#### x» …"""
    out = []
    for ln in str(md or "").split("\n"):
        m = re.match(r"^(#{1,5}) (.*)$", ln)
        if m:
            if len(m.group(1)) == 1:
                continue
            ln = "#" * (len(m.group(1)) + 1) + " " + m.group(2)
        out.append(ln)
    return "\n".join(out).strip()


# ---- the chapters -------------------------------------------------------------------------------------------------------------------
def _ckn_features():
    import gzip as _gz, base64 as _b64
    h = _gz.decompress(_b64.b64decode(INFO_HTML_GZ)).decode("utf-8")

    def arr(name):
        i = h.find("const %s = " % name)
        return json.JSONDecoder().raw_decode(h[i + len("const %s = " % name):])[0] if i >= 0 else []
    groups, feats = arr("AFG"), arr("AFF")
    if "fl_liste" in globals():                                # 639zzzzeb: what came since the list was packed
        feats = fl_liste(feats)
    out = ["Alle %d Funktionen, die MoveEye heute schon kann (Liste «Alle Funktionen» der Gästeseite /info/, nach Bereichen). «neu» = neu "
           "in den letzten Versionen." % len(feats)]
    for g in groups:
        mine = [f for f in feats if f and f[0] == g[0]]
        if not mine:
            continue
        out += ["", "### %s %s (%d)" % (g[1], g[2], len(mine))]
        out += ["- **%s**: %s%s" % (f[1], f[2], " (neu)" if f[-1] else "") for f in mine]
    return "\n".join(out), len(feats)


def _ckn_set_labels():
    lab = {}
    for lst in (TOGGLES, SLIDERS, TEXTS):
        for x in lst:
            lab.setdefault(x[0], []).append((str(x[2]), str(x[1])))
    return lab


def _ckn_card_lines(card, lab):
    """the settings of one card (section of the schema, group of the Pi window or card of /api/zentral)"""
    c = card.lstrip("~@")
    if c.startswith("sec:"):
        return ["  - %s (`%s`)" % (_ckn_de(l), k) for l, k in lab.get(c[4:], [])]
    if c.startswith("grp:"):
        secs = next((s for g in TK_GROUPS for s in [g[2]] if g[0] == c[4:]), [])
        titles = globals().get("MENU_TITLES") or {}
        return ["  - %s: %s" % (_ckn_de(titles.get(s, s)), ", ".join(_ckn_de(l) for l, _k in lab.get(s, [])) or "–") for s in secs if s]
    if c.startswith("z:"):
        return ["  - %s (`%s`)" % (_ckn_de(it.get("label")), it.get("key")) for it in globals().get("MZ_ITEMS") or [] if it.get("card") == c[2:]]
    return []


def _ckn_web_menus():
    """the pages with cards (MS_PAGES of 639zzzg: settings, protect, history, cams, sim) - groups, cards, descriptions, settings"""
    P = globals().get("MS_PAGES") or {}
    hx, dx = globals().get("_HX_MS") or {}, globals().get("_DX_MS") or {}
    titles = globals().get("MENU_TITLES") or {}
    lab = _ckn_set_labels()
    out = ["Die Seiten der Webseite mit ihren Gruppen und Karten (wie sie am Bildschirm stehen) – mit kurzer Beschreibung und den "
           "Einstellungen darin (Bezeichnung und `Schlüssel`). Pfad: Seite › Gruppe › Karte."]
    for pid, pname, href in CKN_PAGES:
        for gname, cards in P.get(pid) or []:
            gde = (hx.get(gname) or (None,))[0] or _ckn_de(gname)
            out += ["", "### %s › %s" % (pname, gde), "(Seite %s)" % href]
            for x in cards:
                cid = str(x[0])
                ttl = _ckn_de(x[4]) if len(x) > 4 and x[4] else ""
                if not ttl and cid.lstrip("~@").startswith("sec:"):
                    s = cid.lstrip("~@")[4:]
                    ttl = _ckn_de(titles.get(s, s))
                d = (dx.get(x[1]) or ("",))[0] if len(x) > 1 else ""
                ic = (str(x[3]) + " ") if len(x) > 3 and x[3] else ""
                head = "- %s**%s**" % (ic, ttl) if ttl else "- %s" % ic
                if d:
                    head += (": " if ttl else "") + d
                if len(x) > 5 and x[5]:
                    head += " (→ %s)" % x[5]
                out.append(head)
                if not cid.startswith("@"):
                    out += _ckn_card_lines(cid, lab)
    return "\n".join(out)


def _ckn_help():
    out = []
    for sid, title, md in _cci_help("de") if "_cci_help" in globals() else []:
        out += ["", "### %s" % title, "(Anleitung, Abschnitt «%s»: /help#%s)" % (sid, sid), _ckn_shift(re.sub(r"^\s*## [^\n]*\n", "", md, count=1))]
    return "\n".join(out).strip()


def _ckn_vkey(v):
    return tuple(int(x) for x in re.findall(r"\d+", v)[:3])


def _ckn_news():
    try:
        src = zd_source() if "zd_source" in globals() else ""
    except Exception:
        src = ""
    if '"""' not in src[:2000]:
        with open(os.path.abspath(globals().get("__file__") or sys.argv[0]), encoding="utf-8") as f:
            src = f.read(4 * 1024 * 1024)
    i = src.find('"""')
    j = src.find('"""', i + 3) if i >= 0 else -1
    head = src[i + 3:j] if j > i else ""
    by = {}
    for m in re.finditer(r"(?ms)^  \* (\d+\.\d+\.\d+)([^:\n]*):(.*?)(?=^  \* |^\S|\Z)", head):
        by.setdefault(m.group(1), []).append(re.sub(r"\s+", " ", (m.group(2) + " " + m.group(3)).strip()))
    vs = sorted(by, key=_ckn_vkey, reverse=True)
    out = ["Die Änderungen der letzten %d Versionen, neueste zuerst (aus der Änderungsliste des Programms, gekürzt). Diese Version: %s."
           % (min(CKN_NEWS, len(vs)), APP_VERSION)]
    for n, v in enumerate(vs[:CKN_NEWS]):
        t = " · ".join(by[v])
        lim = CKN_NEWS_CHARS * (3 if n < 5 else 1)             # the newest five versions longer
        if len(t) > lim:
            t = t[:lim - 1].rsplit(" ", 1)[0] + " …"
        out += ["", "### %s" % v, t]
    return "\n".join(out)


def _ckn_claude_md_hw():
    """the section «## Hardware» of CLAUDE.md (developer copy or program folder) - '' without"""
    try:
        root, _kind = cck_root() if "cck_root" in globals() else ("", "")
        t = _cck_read(os.path.join(root, "CLAUDE.md")) if root else ""
    except Exception:
        return ""
    for s in re.split(r"(?m)^(?=## )", t):
        if s.startswith("## Hardware"):
            return s.split("\n", 1)[1].strip() if "\n" in s else ""
    return ""


def _ckn_hardware():
    out = ["Pins (BCM-Nummern), Adressen und Teile dieser Version – ohne Zugangsdaten."]
    out += ["", "### GPIO-Belegung (BCM)", "Belegte bzw. reservierte GPIO (gpio_belegt; «aktiv» = jetzt in Gebrauch, «reserviert» = Bauplan / "
            "frei halten). Taste, Relais oder LED auf einen anderen Pin: in der genannten Einstellung."]
    try:
        for g, lst in sorted(gpio_belegt().items()):
            out.append("- GPIO %d: %s" % (g, "; ".join("%s (%s%s)" % (_ckn_de(n), "aktiv" if a else "reserviert", (", Einstellung `%s`" % k) if k else "")
                                                       for n, a, k in lst)))
    except Exception as e:
        out.append("- (nicht verfügbar: %s)" % type(e).__name__)
    rows = []
    sec = re.compile(r"(?i)(key|token|pass|secret|pin\b|topic|ntfy|mail|user)")
    for k in CKN_HW_KEYS:
        if k in CFG and not sec.search(k):
            rows.append("- `%s` = %s" % (k, json.dumps(CFG.get(k), ensure_ascii=False)[:60]))
    if rows:
        out += ["", "### Hardware-Einstellungen dieses Geräts", "Servo-Treiber, I2C-Adressen, Kanäle und Pins, wie sie auf diesem Gerät eingestellt sind."] + rows
    hw = _ckn_claude_md_hw()
    if hw:
        out += ["", "### Hardware-Übersicht (Projektregeln CLAUDE.md)", hw]
    if "_cci_hardware" in globals():
        out += ["", _ckn_shift(_cci_hardware("de", CCI_TXT["de"]))]
    return "\n".join(out)


def _ckn_build():
    return _ckn_shift(_cci_build("de", CCI_TXT["de"])) if "_cci_build" in globals() else ""


def _ckn_errors():
    K = globals().get("FEHLER_KATALOG") or {}
    akt = K.get("aktionen") or {}
    lst = K.get("fehler") or []
    out = ["Bekannte Fehler und Warnungen von MoveEye und dem Simulator (Fehler-Katalog, simulator3d/fehler_katalog.json) mit Erklärung und "
           "Schritten. Jede Meldung hat eine Hilfeseite /hilfe/fehler/<KENNUNG> (QR-Code neben der Meldung, Knopf «Beheben»)."]
    stufe = {"bad": "Fehler", "warn": "Warnung"}
    seite = {"mw": "MoveEye", "sim": "Simulator", "beide": "MoveEye und Simulator"}
    for f in lst:
        if not isinstance(f, dict):
            continue
        fid = str(f.get("id") or "?")
        out += ["", "### %s: %s" % (fid, _cci_l(f.get("titel"), "de"))]
        out.append("%s · %s · Hilfeseite /hilfe/fehler/%s" % (stufe.get(f.get("stufe"), f.get("stufe") or ""), seite.get(f.get("seite"), f.get("seite") or ""), fid))
        t = _cci_l(f.get("text"), "de")
        if t:
            out.append(t)
        st = f.get("schritte") or {}
        st = st.get("de") or st.get("en") or [] if isinstance(st, dict) else st
        out += ["%d. %s" % (n + 1, s) for n, s in enumerate(st if isinstance(st, list) else [])]
        a = f.get("aktion")
        if a:
            out.append("Knopf «Jetzt beheben»: %s" % (_cci_l(akt.get(a), "de") or a))
        q = f.get("quelle") or {}
        if q.get("meldung"):
            out.append("Erkannt an: %s" % ", ".join("«%s»" % m for m in q["meldung"]))
    return "\n".join(out)


def _ckn_build_doc():
    """the whole knowledge file (Markdown) - every chapter on its own, an error costs only that chapter"""
    nfeat = 0

    def feats():
        nonlocal nfeat
        t, nfeat = _ckn_features()
        return t
    parts = []
    for title, fn in (("Funktionen (alle)", feats),
                      ("Menü Webseite: Leiste und Mehr", lambda: _ckn_shift(_cci_menus("de", CCI_TXT["de"]))),
                      ("Menü Webseite: Einstellungen und Unterseiten", _ckn_web_menus),
                      ("Menü Pi-Fenster: Einstellungs-Gruppen", lambda: "Die Gruppen und Abschnitte der Einstellungen im Fenster auf dem Pi "
                                                                       "(gleiche Einstellungen wie auf der Webseite).\n\n" + _ckn_shift(_cci_settings("de", CCI_TXT["de"]))),
                      ("Anleitung", _ckn_help),
                      ("Neuerungen", _ckn_news),
                      ("Hardware und Pins", _ckn_hardware),
                      ("Bau und Verkabelung", _ckn_build),
                      ("Fehlerkatalog", _ckn_errors)):
        try:
            body = fn()
        except Exception as e:
            body = "(nicht verfügbar: %s)" % type(e).__name__
            log_event("sys", "Chat with Claude: knowledge chapter «%s» %s" % (title, type(e).__name__))
        if title.startswith("Funktionen") and nfeat:
            title = "Funktionen (alle %d)" % nfeat
        parts.append((title, body.strip()))
    head = ["# %s %s" % (CKN_TITLE, APP_VERSION), "",
            "Alles über MoveEye %s – zur Laufzeit aus den Daten dieser Version erzeugt (Funktionsliste, Menüs, Anleitung, Änderungsliste, "
            "Hardware, Bauplan, Fehler-Katalog), nichts von Hand gepflegt, ohne Schlüssel und Passwörter. MoveEye: Kamera-Wächter auf einem "
            "Raspberry Pi 5 für Camping, Haus und Garten (Webseite, Push, Schwenk-/Neigekopf, KI-Erkennung, Wärmebild)." % APP_VERSION,
            "", "## Überblick", "", "Kapitel:"]
    head += ["- %s" % t for t, _b in parts]
    doc = "\n".join(head) + "\n" + "".join("\n## %s\n\n%s\n" % (t, b) for t, b in parts)
    return cck_scrub(doc) if "cck_scrub" in globals() else doc


def ckn_doc():
    """«MoveEye-Wissen» as Markdown - made once per version (in memory)"""
    with CKN["lock"]:
        if CKN["doc"] is not None and CKN["ver"] == APP_VERSION:
            return CKN["doc"]
        t0 = time.time()
        doc = _ckn_build_doc()
        CKN.update(doc=doc, ver=APP_VERSION, secs=None, t=time.time(), ms=int((time.time() - t0) * 1000))
    log_event("sys", "Chat with Claude: knowledge file made (%d characters, %d ms)" % (len(doc), CKN["ms"]))
    return doc


def ckn_sections():
    """[{"ch": chapter, "sec": section title ('' = beginning of the chapter), "text", "f": folded text, "fh": folded titles}]"""
    doc = ckn_doc()
    with CKN["lock"]:
        if CKN["secs"] is not None:
            return CKN["secs"]
    out = []
    for chunk in re.split(r"(?m)^(?=## )", doc):
        if not chunk.startswith("## "):
            continue
        ch, _nl, body = chunk[3:].partition("\n")
        for n, s in enumerate(re.split(r"(?m)^(?=### )", body)):
            if not s.strip():
                continue
            if s.startswith("### "):
                sec, _nl2, txt = s[4:].partition("\n")
            elif n == 0:
                sec, txt = "", s
            else:
                continue
            txt = txt.strip()
            if not txt and not sec:
                continue
            out.append({"ch": ch.strip(), "sec": sec.strip(), "text": txt, "f": ckn_fold(sec + "\n" + txt), "fh": ckn_fold(ch + " " + sec)})
    with CKN["lock"]:
        CKN["secs"] = out
    return out


def _ckn_cut(t, n):
    if len(t) <= n:
        return t
    c = t[:max(0, n - 2)]
    i = c.rfind("\n")
    return (c[:i] if i > n // 2 else c).rstrip() + "\n…"


def _ckn_name(s):
    return "%s › %s" % (s["ch"], s["sec"]) if s["sec"] else s["ch"]


def ckn_toc():
    secs = ckn_sections()
    chs = []
    for s in secs:
        if not chs or chs[-1][0] != s["ch"]:
            chs.append([s["ch"], [], 0])
        if s["sec"]:
            chs[-1][1].append(s["sec"])
        chs[-1][2] += len(s["text"])
    out = ["%s %s – Kapitelverzeichnis (Kapitel mit chapter abrufen, Abschnitte mit query oder chapter = Abschnittsname):" % (CKN_TITLE, APP_VERSION)]
    for ch, subs, n in chs:
        line = "## %s (%d Abschnitte, %d Zeichen)" % (ch, len(subs), n)
        if subs:
            line += ": " + _ckn_cut(" · ".join(subs), 700 if ch == "Anleitung" else 360).replace("\n…", " …")
        out.append(line)
    return _ckn_cut("\n".join(out), CKN_MAX)


def ckn_search(query, limit=CKN_MAX):
    """the best matching sections for the search words, at most limit characters"""
    words = [w for w in re.findall(r"[\w\-./]+", ckn_fold(query)) if len(w) >= 2][:12]
    if not words:
        return ""
    phrase = ckn_fold(query).strip()
    hits = []
    for s in ckn_sections():
        have = [w for w in words if w in s["f"] or w in s["fh"]]
        if not have:
            continue
        sc = sum(min(s["f"].count(w), 12) for w in have) + sum(10 for w in have if w in s["fh"])
        if len(words) > 1 and phrase in s["f"]:
            sc += 25
        hits.append((len(have), sc, -len(s["text"]), s))
    hits.sort(key=lambda h: (h[0], h[1], h[2]), reverse=True)
    if not hits:
        return "Nichts gefunden für «%s». Andere Wörter (Deutsch) versuchen oder ohne Eingabe das Kapitelverzeichnis holen." % query[:80]
    out, left = ["Treffer in %s %s für «%s» (die besten zuerst):" % (CKN_TITLE, APP_VERSION, query[:80])], limit - 200
    shown = 0
    for n, (_k, _sc, _l, s) in enumerate(hits[:CKN_HITS]):
        cap = min(left, 4200 if n == 0 else 2400)
        if cap < 300:
            break
        block = "\n### %s\n%s" % (_ckn_name(s), s["text"])
        block = _ckn_cut(block, cap)
        out.append(block)
        left -= len(block) + 1
        shown += 1
    more = [_ckn_name(h[3]) for h in hits[shown:shown + CKN_MORE]]
    if more:
        out.append("\nWeitere Treffer (mit chapter abrufen): " + " · ".join(more))
    return _ckn_cut("\n".join(out), limit)


def ckn_chapter(name, page=1):
    """a chapter (in pages of CKN_MAX) or one section; '' if there is no such name"""
    q = ckn_fold(name).strip().strip("#").strip()
    secs = ckn_sections()
    if not q:
        return ""
    chs = []
    for s in secs:
        if s["ch"] not in chs:
            chs.append(s["ch"])
    ch = next((c for c in chs if ckn_fold(c) == q), None) or next((c for c in chs if ckn_fold(c).startswith(q)), None)
    if ch is None:
        sec = next((s for s in secs if ckn_fold(s["sec"]) == q or ckn_fold(_ckn_name(s)) == q), None) \
            or next((s for s in secs if s["sec"] and q in ckn_fold(_ckn_name(s))), None)
        if sec is None:
            ch = next((c for c in chs if q in ckn_fold(c)), None)
            if ch is None:
                return ""
        else:
            t = "### %s\n%s" % (_ckn_name(sec), sec["text"])
            return _ckn_pages(t, page, _ckn_name(sec))
    t = "\n\n".join(("### %s\n%s" % (s["sec"], s["text"])) if s["sec"] else s["text"] for s in secs if s["ch"] == ch)
    return _ckn_pages("## %s\n\n%s" % (ch, t), page, ch)


def _ckn_pages(t, page, name):
    lim = CKN_MAX - 160
    pages, rest = [], t
    while rest:
        if len(rest) <= lim:
            pages.append(rest); break
        c = rest[:lim]
        i = c.rfind("\n")
        i = i if i > lim // 2 else lim
        pages.append(rest[:i].rstrip()); rest = rest[i:].lstrip("\n")
    n = len(pages)
    p = max(1, min(int(page or 1), n))
    tail = "\n\n(Seite %d von %d von «%s»%s)" % (p, n, name, (" – weiter mit page=%d" % (p + 1)) if p < n else "") if n > 1 else ""
    return pages[p - 1] + tail


def ckn_run(j, args, fmt=None):
    """the tool knowledge_search -> (text, is_error)"""
    args = args if isinstance(args, dict) else {}
    q = str(args.get("query") or "").strip()[:200]
    ch = str(args.get("chapter") or "").strip()[:120]
    try:
        page = int(args.get("page") or 1)
    except (TypeError, ValueError):
        page = 1
    L = j.get("lang") if isinstance(j, dict) else None
    sec = str(args.get("section") or "").strip().strip("`").lower()[:60]
    if sec and "cci_doc" in globals():
        return _ckn_section(j, sec, page)
    if ch:
        out = ckn_chapter(ch, page)
        what = ch
        if not out:
            out = "Kein Kapitel / Abschnitt «%s». %s" % (ch[:80], ckn_search(ch, CKN_MAX - 200) if len(ch) > 2 else "")
            out = _ckn_cut(out.rstrip() + "\n\n" + ckn_toc(), CKN_MAX)
    elif q:
        out, what = ckn_search(q), q
    else:
        out, what = ckn_toc(), ""
    if isinstance(j, dict):
        lab = trf("Knowledge looked up: «{q}»", L, q=what[:60]) if what else tr("Knowledge: list of chapters", L)
        if "ccs_act" in globals():
            ccs_act(j, "🔎", "know", lab, True, "", "looked up knowledge «%s»" % what[:60])
        else:
            ccf_act(j, k="dev", ic="🔎", op="know", t=lab, ok=True, msg="", en=lab)
    log_event("web", "Chat with Claude: knowledge looked up (%s)" % (what[:60] or "chapters"))
    return out, False


def _ckn_section(j, sec, page):
    """section = the description of MoveEye in the user's language (before 21.12.2026 the tool moveeye_info): overview, menus, settings,
    hardware, build, help:<id> - the same texts, in pages of CKN_MAX"""
    d = cci_doc(j.get("lang") if isinstance(j, dict) else None)
    if not sec.startswith("help:") and ("help:" + sec) in d and sec not in d:
        sec = "help:" + sec
    hit = d.get(sec)
    if hit is None:
        title, txt = d["overview"][0], CCI_TXT[cci_lang(j.get("lang") if isinstance(j, dict) else None)]["unknown"] + "\n\n" + d["overview"][1]
    else:
        title, txt = hit
    if isinstance(j, dict):
        ccf_act(j, k="info", title=title[:80], sec=sec[:40] if hit is not None else "overview")
    log_event("web", "Chat with Claude: MoveEye description read (%s)" % (sec[:40] if hit is not None else "overview"))
    return _ckn_pages(txt, page, title), False


CKN_HOOK = {"tool": CKN_TOOL, "on": ckn_on, "run": ckn_run}
CC_TOOL_HOOKS.append(CKN_HOOK)                               # Haken-Liste (639zzzzk_claude_werkzeuge), keine Hülle


# CC_SYSTEM_HOOKS (639zzzzk_claude_chat): one sentence - look it up first
def _ckn_sys_hook(j):                                          # + 639zzzzk_claude_zzzzzzzzzz_nachschlagen
    return CKN_SYS % APP_VERSION if ckn_on() and "knowledge_search" not in j["system"] else ""


CC_SYSTEM_HOOKS.append(_ckn_sys_hook)


# CC_VIEW_HOOKS (639zzzzk_claude_werkzeuge): the size of the knowledge file for the switch «🔎 Look up knowledge» (claude_info_on, its row on
# the chat page, 639zzzzk_claude_chat_seite) - opening the page makes nothing
def _ckn_view_hook(v):                                         # + 639zzzzk_claude_zzzzzzzzzz_nachschlagen
    L = norm_lang(CFG.get("lang"))
    d = CKN.get("doc")
    v["ckn_extra"] = trf("Knowledge file {v}: {n} characters, at most {m} per look-up", L, v=APP_VERSION, n=len(d), m=CKN_MAX) if d else \
        tr("The knowledge file is made at the first look-up (from the data of this version).", L)


CC_VIEW_HOOKS.append(_ckn_view_hook)
CKN_NOTE = ("Claude looks things up in «MoveEye-Wissen»: all features, the menus, the manual, what is new, hardware and pins, the error "
            "catalogue – made from this version, without keys or passwords. Only when needed, at most about 8000 characters each time.")

# ---- texts (Deutsch, Français, Italiano, Rumantsch) ---------------------------------------------------------------------------------
CKN_TX = {
    "Look up knowledge": ("Wissen nachschlagen", "Consulter les connaissances", "Consultare le conoscenze", "Consultar la savida"),
    CKN_NOTE: (
        "Claude schlägt in «MoveEye-Wissen» nach: alle Funktionen, die Menüs, die Anleitung, Neuerungen, Hardware und Pins, den "
        "Fehlerkatalog – aus dieser Version erzeugt, ohne Schlüssel und Passwörter. Nur bei Bedarf, jedes Mal höchstens etwa 8000 Zeichen.",
        "Claude consulte «MoveEye-Wissen» : toutes les fonctions, les menus, le mode d’emploi, les nouveautés, le matériel et les broches, le "
        "catalogue d’erreurs – créé à partir de cette version, sans clés ni mots de passe. Seulement si nécessaire, au plus environ 8000 caractères à chaque fois.",
        "Claude consulta «MoveEye-Wissen»: tutte le funzioni, i menu, le istruzioni, le novità, l’hardware e i pin, il catalogo degli "
        "errori – creato da questa versione, senza chiavi né password. Solo se serve, ogni volta al massimo circa 8000 caratteri.",
        "Claude consulta «MoveEye-Wissen»: tut las funcziuns, ils menus, l’instrucziun, las novitads, la hardware ed ils pins, il catalog "
        "dals sbagls – fatg da questa versiun, senza clavs e pleds-clav. Mo sch’i dovra, mintga giada al pli var 8000 caracters."),
    "Knowledge file {v}: {n} characters, at most {m} per look-up": (
        "Wissensdatei {v}: {n} Zeichen, höchstens {m} pro Nachschlagen", "Fichier de connaissances {v} : {n} caractères, au plus {m} par consultation",
        "File delle conoscenze {v}: {n} caratteri, al massimo {m} per consultazione", "Datoteca da savida {v}: {n} caracters, al pli {m} per consultaziun"),
    "The knowledge file is made at the first look-up (from the data of this version).": (
        "Die Wissensdatei entsteht beim ersten Nachschlagen (aus den Daten dieser Version).",
        "Le fichier de connaissances est créé à la première consultation (à partir des données de cette version).",
        "Il file delle conoscenze viene creato alla prima consultazione (dai dati di questa versione).",
        "La datoteca da savida vegn fatga a la emprima consultaziun (da las datas da questa versiun)."),
    "Knowledge looked up: «{q}»": ("Wissen nachgeschlagen: «{q}»", "Connaissances consultées : «{q}»", "Conoscenze consultate: «{q}»",
                                   "Savida consultada: «{q}»"),
    "Knowledge looked up": ("Wissen nachgeschlagen", "Connaissances consultées", "Conoscenze consultate", "Savida consultada"),
    "Knowledge: list of chapters": ("Wissen: Kapitelverzeichnis", "Connaissances : liste des chapitres", "Conoscenze: elenco dei capitoli",
                                    "Savida: register dals chapitels"),
}
hx_register(CKN_TX)
_CC_DE.update({_k: DE.get(_k, _k) for _k in CKN_TX})

# ---- manual: «🔎 Wissen nachschlagen» in the list of the tools ----------------------------------------------------------------------
_HELP_CKN = {
    "de": ('<li id="ckn-help"><b>🔎 Wissen nachschlagen</b> (ab Werk an): Claude kennt MoveEye aus der Wissensdatei «MoveEye-Wissen», die '
           'MoveEye aus den Daten der laufenden Version selbst erzeugt – alle Funktionen, die Menüs der Webseite und des Pi-Fensters (wo welche '
           'Einstellung steht), die Anleitung, die Neuerungen, Hardware und Pins, Bau und Verkabelung und den Fehlerkatalog, ohne Schlüssel und '
           'Passwörter. Bei Fragen zu MoveEye schlägt Claude dort zuerst nach (Suchwörter oder ein Kapitel, jedes Mal höchstens etwa 8000 '
           'Zeichen) und nennt dir den Weg im Menü. Im Chat steht dann «🔎 Wissen nachgeschlagen». Darin aufgegangen ist die frühere «MoveEye-Beschreibung» (Werkzeug moveeye_info: '
           'Übersicht, Bedienung und Menüs, Einstellungen, Hardware, Bau, Teile der Anleitung – auf Deutsch oder Englisch). Ausschalten unter '
           '«⚙️ Werkzeuge» oder Einstellungen › Fragen &amp; Assistenten › Claude.</li>'),
    "en": ('<li id="ckn-help"><b>🔎 Look up knowledge</b> (on by default): Claude knows MoveEye from the knowledge file «MoveEye-Wissen» that '
           'MoveEye makes itself from the data of the running version – all features, the menus of the web page and the Pi window (where each '
           'setting is), the manual, what is new, hardware and pins, building and wiring and the error catalogue, without keys or passwords. For '
           'questions about MoveEye Claude looks it up there first (search words or a chapter, at most about 8000 characters each time) and tells '
           'you the way in the menu. The chat then shows «🔎 Knowledge looked up». The former «MoveEye description» (tool moveeye_info: overview, operation and menus, '
           'settings, hardware, building, parts of the manual – in German or English) is part of it now. Switch it off under «⚙️ Tools» or '
           'Settings › Questions &amp; assistants › Claude.</li>'),
    "fr": ('<li id="ckn-help"><b>🔎 Consulter les connaissances</b> (activé) : Claude connaît MoveEye grâce au fichier «MoveEye-Wissen», que MoveEye '
           'crée lui-même à partir de la version en cours – fonctions, menus du site et de la fenêtre du Pi, mode d’emploi, nouveautés, matériel et '
           'broches, montage et câblage, catalogue d’erreurs, sans clés ni mots de passe. Pour les questions sur MoveEye, Claude y regarde d’abord '
           '(au plus environ 8000 caractères à chaque fois). Remplace l’ancienne «Description de MoveEye» (outil moveeye_info), dont le contenu est repris. '
           'Désactiver sous «⚙️ Outils».</li>'),
    "it": ('<li id="ckn-help"><b>🔎 Consultare le conoscenze</b> (attivo): Claude conosce MoveEye grazie al file «MoveEye-Wissen», che MoveEye crea '
           'da sé dai dati della versione in uso – funzioni, menu del sito e della finestra del Pi, istruzioni, novità, hardware e pin, montaggio e '
           'cablaggio, catalogo degli errori, senza chiavi né password. Per le domande su MoveEye Claude guarda prima lì (al massimo circa 8000 '
           'caratteri ogni volta). Sostituisce la precedente «Descrizione di MoveEye» (strumento moveeye_info), il cui contenuto '
           'è ripreso. Disattivare in «⚙️ Strumenti».</li>'),
    "rm": ('<li id="ckn-help"><b>🔎 Consultar la savida</b> (activà): Claude enconuscha MoveEye da la datoteca «MoveEye-Wissen», che MoveEye fa sez '
           'da las datas da la versiun actuala – funcziuns, menus da la pagina e da la fanestra dal Pi, instrucziun, novitads, hardware e pins, '
           'construcziun e cabels, catalog dals sbagls, senza clavs e pleds-clav. Per dumondas davart MoveEye guarda Claude l’emprim là (al pli var '
           '8000 caracters mintga giada). Remplazza la pli veglia «Descripziun da MoveEye» (utensil moveeye_info), ses cuntegn è '
           'integrà. Deactivar sut «⚙️ Utensils».</li>'),
}


def _help_ckn(doc, lang):
    i = doc.find('<section id="claude-werkzeuge"')
    if i < 0 or not _HELP_CKN.get(lang) or 'id="ckn-help"' in doc:
        return doc
    j_ = doc.find("</ul></section>", i)
    return doc[:j_] + _HELP_CKN[lang] + doc[j_:] if j_ > 0 else doc


_hp_en_ckn = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_ckn > 0:
    HELP_PAGE = _help_ckn(HELP_PAGE[:_hp_en_ckn], "de") + _help_ckn(HELP_PAGE[_hp_en_ckn:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_ckn(HELP_X[_L], _L)


def ckn_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in CKN_TX), "texts in 5 languages"
    assert not any("ß" in x for v in CKN_TX.values() for x in v) and not any("ß" in v for v in _HELP_CKN.values()), "Swiss German: no ß"
    assert DEFAULTS.get("claude_info_on") is True, "on by default (one switch with the former description)"
    assert "claude_info_on" in USER_SETTINGS_DENY and "claude_info_on" in APPKEY_DENY_KEYS, "only the administrator"
    assert CCF_SET.get("claude_info_on") == ("bool",), "switch under ⚙️ Tools"
    assert CKN_HOOK in CC_TOOL_HOOKS and _ckn_sys_hook in CC_SYSTEM_HOOKS and _ckn_view_hook in CC_VIEW_HOOKS, "hook lists"
    keep = CFG.get("claude_info_on")
    try:
        CFG["claude_info_on"] = True
        names = [t.get("name") for t in ccf_tool_defs("anthropic")]
        assert "knowledge_search" in names and "moveeye_info" not in names, names
        assert any((t.get("function") or {}).get("name") == "knowledge_search" for t in ccf_tool_defs("openai")), "OpenAI format"
        CFG["claude_info_on"] = False
        assert "knowledge_search" not in [t.get("name") for t in ccf_tool_defs("anthropic")], "off: not offered"
        assert ccf_run_tool({"lang": "de", "cid": "st"}, "knowledge_search", {}, "anthropic")[1] is True, "off: refused"
    finally:
        CFG["claude_info_on"] = keep
    doc = ckn_doc()
    for ch in ("## Überblick", "## Funktionen (alle ", "## Menü Webseite: Leiste und Mehr", "## Menü Webseite: Einstellungen und Unterseiten",
               "## Menü Pi-Fenster", "## Anleitung", "## Neuerungen", "## Hardware und Pins", "## Bau und Verkabelung", "## Fehlerkatalog"):
        assert ch in doc, "chapter " + ch
    assert "(nicht verfügbar" not in doc, doc[doc.find("(nicht verfügbar") - 300:doc.find("(nicht verfügbar") + 60]
    assert APP_VERSION in doc and "### " + APP_VERSION in doc, "version and its news"
    assert "GPIO 12:" in doc and "### CAM_NONE:" in doc, "pins and error catalogue"
    assert len([s for s in ckn_sections() if s["ch"].startswith("Funktionen")]) > 10, "features in groups"
    assert "sk-ant-" not in doc and not re.search(r"\b[0-9a-f]{40,}\b", doc), "scrubbed"
    toc, _e = ckn_run({"lang": "de", "cid": "st", "acts": []}, {})
    assert "## Anleitung" in toc and len(toc) <= CKN_MAX, len(toc)
    hit, _e = ckn_run({"lang": "de", "cid": "st"}, {"query": "Akku"})
    assert "### " in hit and len(hit) <= CKN_MAX, hit[:200]
    pg, _e = ckn_run({"lang": "de", "cid": "st"}, {"chapter": "Anleitung", "page": 2})
    assert "Seite 2 von" in pg and len(pg) <= CKN_MAX, pg[-200:]
    one, _e = ckn_run({"lang": "de", "cid": "st"}, {"chapter": "CAM_NONE"})
    assert one.startswith("### Fehlerkatalog › CAM_NONE"), one[:120]
    assert "Nichts gefunden" in ckn_search("xyzzyqqq"), "no hit"
    j = {"system": "x"}
    assert "knowledge_search" in _ckn_sys_hook(j), "system text"
    v = {}
    _ckn_view_hook(v)
    assert str(len(doc)) in v["ckn_extra"], v
    ov, _e = ckn_run({"lang": "en", "cid": "st", "acts": []}, {"section": "overview"})
    assert ov.startswith("# MoveEye " + APP_VERSION) and "knowledge_search" in ov, ov[:200]
    mn, _e = ckn_run({"lang": "de", "cid": "st", "acts": []}, {"section": "alarm"})
    assert len(mn) <= CKN_MAX and "Schutz" in mn, mn[:200]
    assert 'id="ckn-help"' in HELP_PAGE and all('id="ckn-help"' in (HELP_X.get(L) or 'id="ckn-help"') for L in ("fr", "it", "rm")), "manual"
    return "knowledge file %s: %d characters in %d sections (%d ms), tool knowledge_search, switch on by default, texts, manual" % (
        APP_VERSION, len(doc), len(ckn_sections()), CKN["ms"])


SELFTEST_EXTRA.append(("Chat with Claude: «MoveEye-Wissen» and «🔎 Look up knowledge» (639zzzzk_claude_zzzzzzzzzz_nachschlagen)", ckn_selftest))
'''
zd_exec(CLAUDE_NACHSCHLAGEN_PY, '639zzzzk_claude_zzzzzzzzzz_nachschlagen.py')
