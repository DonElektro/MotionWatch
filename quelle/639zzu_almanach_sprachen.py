#@ MoveEye – Teil 639zzu_almanach_sprachen: Überlebens-Almanach in fr / it / rm / en – Sprache der Seite, übersetzte Kapitel, Artikel, Bilder und Texte, Rückfall Deutsch. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, rucksack
#@ Einstieg: alm_lang() (Sprache einer Anfrage), alm_daten() (Kapitel -> Artikel in einer Sprache), alm_seite() (/almanach, Route in 550),
#@    alm_bilder_tx() (/almanach/bilder, 639zzt), alm_tx() (Tabellen ALM_TX_FR / _IT / _RM / _EN der Teile 639zzu_almanach_tx_*)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/almanach_test.py, werkzeuge/almanach_vorlesen_test.py, alm_sprachen_selftest
#@ Entscheide: ganzer Almanach in fr / it / rm / en, Übersetzungen in der Zusatzdatei, Sprache von MoveEye auch für Gäste, Rückfall Deutsch,
#@    Rumantsch mit Hinweis «Übersetzung ohne Prüfung – im Notfall gilt die deutsche Fassung» (Besitzer 18.12.2026 18:16)
# ----------------------------------------------------------------------------
# The almanac is written in German (630, 639zzu). The translations are plain literals in the parts 639zzu_almanach_tx_<l>
# (ALM_TX_FR, ALM_TX_IT, ALM_TX_RM, ALM_TX_EN) - bauen.py moves them into the data zip, the program file stays small. Each:
#   {"kap": {chapter key: name}, "art": {German title: (title, text)}, "w": {German text: text}}
# «w» holds everything else that is shown: captions, the labels in the pictures, the source lines, the texts of the page
# (buttons, boxes) and the texts that /almanach/live sends (weather trend, moon, stars). Missing = German (per article, per text).
# The page keeps the German title of an article as its key (third field): the pictures and the source lines are found by it.
# Without the data zip there is no translation (and no page: 630 shows the chapter «Notfall» in German).
# ----------------------------------------------------------------------------
ALM_TX_LANGS = ("fr", "it", "rm", "en")


def alm_tx(lang):
    """the translation table of a language ({} for German, an unknown language or without the data zip)"""
    L = str(lang or "")
    if L not in ALM_TX_LANGS:
        return {}
    t = globals().get("ALM_TX_" + L.upper())
    return t if isinstance(t, dict) else {}


def alm_lang(request=None, lang=None):
    """the language of the almanac: ?lang= of the address, else the language of MoveEye (CFG) - for guests too"""
    L = lang
    if L is None and request is not None:
        L = request.args.get("lang") or ""
    L = str(L or "").lower()[:2]
    return L if L in LANGS else norm_lang(CFG.get("lang"))


def alm_daten(lang):
    """ALMANAC in a language: [(key, icon, name, [(title, text, German title)])]; German = ALMANAC itself"""
    tx = alm_tx(lang)
    if not tx:
        return ALMANAC
    kap, art = tx.get("kap") or {}, tx.get("art") or {}
    out = []
    for key, icon, name, arts in ALMANAC:
        rows = []
        for a in arts:
            t = art.get(a[0])
            ok_ = isinstance(t, (tuple, list)) and len(t) == 2 and str(t[0]).strip() and str(t[1]).strip()
            rows.append((t[0], t[1], a[0]) if ok_ else (a[0], a[1], a[0]))
        out.append((key, icon, kap.get(key) or name, rows))
    return out


def alm_w(lang):
    return dict(alm_tx(lang).get("w") or {})


def alm_seite(lang):
    """the page /almanach in a language (the page itself is in the data zip)"""
    L = lang if lang in LANGS else "de"
    data = json.dumps(alm_daten(L), ensure_ascii=False).replace("</", "<\\/")
    tx = json.dumps(alm_w(L), ensure_ascii=False).replace("</", "<\\/")
    # 5.25.0: the shared parts and the style «Apple» (ui_look); a guest without a choice of the own gets the style of the device
    stil = (CFG.get("web_ui") or {}).get("mw-stil"); stil = stil if stil in ("apple", "kacheln") else "classic"
    page = ku_look(ui_look(ALM_PAGE).replace("var s=localStorage.getItem('mw-stil')", "var s=localStorage.getItem('mw-stil')||'%s'" % stil, 1))
    return (page.replace('<html lang="de">', '<html lang="%s">' % L, 1).replace("__TX__", tx, 1).replace("__DATA__", data, 1))


_ALM_SVG_TEXT = re.compile(r"(<text\b[^>]*>)([^<]+)(</text>)")


def alm_bilder_tx(figs, lang):
    """the pictures of an article in a language: caption and the labels inside the drawing (German if missing)"""
    w = alm_w(lang)
    if not w:
        return figs
    import html as _h

    def lab(m):
        t = _h.unescape(m.group(2))
        return m.group(1) + _h.escape(w.get(t, t), quote=False) + m.group(3)
    return [dict(f, svg=_ALM_SVG_TEXT.sub(lab, f["svg"]), cap=w.get(f.get("cap") or "", f.get("cap") or "")) for f in figs]


def alm_tip(lang=None):
    """«Tipp des Abends» (TV view) in a language: the same article as in German, its title / chapter / first lines translated"""
    tip = almanac_tip()
    L = alm_lang(lang=lang)
    if L == "de" or not alm_tx(L):
        return tip
    try:
        arts = [(c[1], c[2], a[0], a[1]) for c in alm_daten(L) for a in c[3]]
        ic, ch, t, x = arts[tip["i"]]
        first = " ".join(("• " + l_[2:]) if l_.startswith("- ") else l_ for l_ in x.split("\n\n")[0].split("\n"))
        return {"i": tip["i"], "icon": ic, "chapter": ch, "title": t, "text": first[:400]}
    except Exception:
        return tip


def alm_sprachen_selftest():
    """every language: all chapters, no empty article, the same number of articles as German (with the data zip)"""
    n = sum(len(c[3]) for c in ALMANAC)
    msg = []
    for L in ALM_TX_LANGS:
        tx = alm_tx(L)
        if not tx:
            continue
        d = alm_daten(L)
        assert [c[0] for c in d] == [c[0] for c in ALMANAC] and sum(len(c[3]) for c in d) == n, L
        assert all(a[0].strip() and a[1].strip() for c in d for a in c[3]), L
        miss = [a[0] for c in ALMANAC for a in c[3] if a[0] not in (tx.get("art") or {})]
        msg.append("%s %d/%d" % (L, n - len(miss), n))
    return "almanac languages: " + (", ".join(msg) or "German only (no data zip)")


SELFTEST_EXTRA.append(("Almanac in fr / it / rm / en: chapters, articles, fallback German (639zzu_almanach_sprachen)", alm_sprachen_selftest))
