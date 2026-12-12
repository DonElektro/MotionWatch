#@ MoveEye – Teil 639zzzzk_claude_y_internet: «Chatten mit Claude» – Internetzugang über die Werkzeuge von Anthropic (web_search, web_fetch; sie laufen bei Anthropic, nie auf dem Pi): Schalter «Im Internet suchen» (ab Werk an, nur Format «Anthropic Messages»), höchstens N Suchen pro Frage, Sperrliste von Domains, Quellen unter der Antwort, Fehler in 5 Sprachen. Nur im Claude-Chat (Text und Sprache), nicht bei Blinki. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm
#@ Einstieg: ccw_domains()
#@ Überschreibt: _cc_call_once (639zzzzk_claude_werkzeuge), _ccf_code_acts (639zzzzk_claude_werkzeuge), _ccf_collector (639zzzzk_claude_werkzeuge),
#@    cc_call (639zzzzk_claude_werkzeuge), ccf_tool_defs (639zzzzk_claude_werkzeuge), ccf_view (639zzzzk_claude_werkzeuge)
#@ Startet: –
#@ Tests: werkzeuge/claude_internet_test.py, werkzeuge/dateimanager_test.py, werkzeuge/schliessen_alle_test.py, bkfrag_selftest, bks_selftest,
#@    ccw_selftest
#@ Entscheide: Websuche und Abrufen für den Chat (Besitzer 03.12.2026)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (03.12.2026, nach Vorschau / Fehler 400):
#  Werkzeuge  web_search + web_fetch (Doku 12/2026: kein Beta-Kopf; neueste Fassung zuerst, lehnt der Dienst sie ab, die nächste,
#             zuletzt ohne - wie bei code_execution). Verlangt ein Modell «allowed_callers: ["direct"]» (ohne dynamisches Filtern),
#             setzt MoveEye das und fragt nochmals. Ist die Websuche in der Claude Console ausgeschaltet: ohne, mit Hinweis.
#             max_uses (claude_web_max, ab Werk 5) gilt für die Suche und das Abrufen je für sich. blocked_domains
#             (claude_web_block, leer = keine Sperre; nur nackte Domains mit optionalem Pfad, höchstens 50).
#  Verlauf    server_tool_use, web_search_tool_result (mit encrypted_content), web_fetch_tool_result und Text mit citations gehen in
#             derselben Antwort unverändert zurück (Teil 639zzzzk_claude_werkzeuge, auch thinking); citations_delta werden gesammelt.
#  Anzeige    im Chat «🌐 Gesucht: …» / «🌐 Seite gelesen: …», unter der Antwort «Quellen» (zitierte Seiten zuerst, nur http(s),
#             höchstens 12, Links öffnen in einem neuen Reiter). Vorlesen: die Quellen nie (stehen nicht im Text, Teil 639zzzzk_claude_sprache
#             ersetzt Links im Text ohnehin durch «Link im Chat»).
#  Kosten     nur ein Link zur Doku mit den Preisen (keine Zahlen im Programm).
# Test: werkzeuge/claude_internet_test.py (Ersatz-Cloud: server_tool_use + web_search_tool_result + citations, Fehler, ältere Fassung).
# ----------------------------------------------------------------------------
_CCW_KEYS = {"claude_web_on": True, "claude_web_max": 5, "claude_web_block": ""}
USER_SETTINGS_DENY.update(_CCW_KEYS); APPKEY_DENY_KEYS.update(_CCW_KEYS)
CLAUDE_INTERNET_PY = r'''from urllib.parse import urlsplit as _ccw_split
CCW_DEF = dict(_CCW_KEYS)
for _k, _v in CCW_DEF.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v)
    if "FACTORY_CFG" in globals():
        FACTORY_CFG.setdefault(_k, _v)
CCW_SEARCH_TYPES = ("web_search_20260318", "web_search_20260209", "web_search_20250305")
CCW_FETCH_TYPES = ("web_fetch_20260318", "web_fetch_20260309", "web_fetch_20260209", "web_fetch_20250910")
CCW_PRICE_URL = "https://platform.claude.com/docs/en/agents-and-tools/tool-use/web-search-tool"
CCW_MAX_DOMAINS = 50
CCW_MAX_SOURCES = 12
CCW_SYS = (" You can search the web (web_search) and read web pages (web_fetch) for current information; cite your sources. "
           "Never put secrets or private data of the user into a search or a web address.")
_CCW_DOM = re.compile(r"^(?=.{3,200}$)[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?(?:\.[a-z0-9](?:[a-z0-9-]{0,61}[a-z0-9])?)+(?:/[A-Za-z0-9._~%/-]*)?$")
CCW_ERR = {   # error codes of the result blocks -> English text (translated below)
    "max_uses_exceeded": "The limit of web searches for this question is reached.",
    "too_many_requests": "The web search is busy right now - try again in a moment.",
    "invalid_tool_input": "The search or web address was not valid.",
    "query_too_long": "The search was too long.",
    "request_too_large": "The search was too large (long list of blocked domains?).",
    "unavailable": "The web search is not available right now.",
    "url_not_allowed": "This web address is not allowed (blocked domain or protected address).",
    "url_not_accessible": "The page could not be loaded.",
    "url_not_in_prior_context": "Claude may only open web addresses that appeared in the chat or in a search.",
    "url_too_long": "The web address is too long.",
    "unsupported_content_type": "This kind of page cannot be read (only text, HTML and PDF).",
    "content_too_large": "The page or PDF is too large.",
}


def ccw_on():
    return bool(CFG.get("claude_web_on", True)) and blinki_cloud_fmt() == "anthropic"


def ccw_max():
    try:
        return max(1, min(20, int(CFG.get("claude_web_max") or 5)))
    except (TypeError, ValueError):
        return 5


def ccw_domains(v):
    """«a.ch, b.com/x» -> "a.ch,b.com/x" or None (an entry is not a bare domain); http(s):// and «www.» are allowed and taken off"""
    out = []
    for x in re.split(r"[\s,;]+", str(v or "").strip()):
        if not x:
            continue
        x = re.sub(r"^https?://", "", x.lower()).rstrip("/")
        if not _CCW_DOM.match(x):
            return None
        if x not in out:
            out.append(x)
    return ",".join(out) if len(out) <= CCW_MAX_DOMAINS else None


def ccw_blocked():
    return [x for x in str(CFG.get("claude_web_block") or "").split(",") if x]


def ccw_tools():
    """the two server tools (newest versions); no beta header"""
    n = ccw_max()
    s = {"type": CCW_SEARCH_TYPES[0], "name": "web_search", "max_uses": n}
    f = {"type": CCW_FETCH_TYPES[0], "name": "web_fetch", "max_uses": n, "citations": {"enabled": True}, "max_content_tokens": 50000}
    bl = ccw_blocked()
    if bl:
        s["blocked_domains"] = list(bl); f["blocked_domains"] = list(bl)
    return [s, f]


_ccf_tool_defs_ccw = ccf_tool_defs


# wraps: ccf_tool_defs (639zzzzk_claude_werkzeuge)
def ccf_tool_defs(fmt):                                        # + 639zzzzk_claude_y_internet: web_search, web_fetch (only Anthropic)
    lst = _ccf_tool_defs_ccw(fmt)
    if fmt == "anthropic" and ccw_on():
        lst = lst + ccw_tools()
    return lst


_cc_call_ccw = cc_call


# wraps: cc_call (639zzzzk_claude_werkzeuge)
def cc_call(j):                                                # + 639zzzzk_claude_y_internet: a sentence in the system text
    if ccw_on() and CCW_SYS not in j["system"]:
        j["system"] = j["system"] + CCW_SYS
    try:
        return _cc_call_ccw(j)
    finally:                                                   # nothing cited: the pages read, then the first search results
        if not any(a.get("k") == "src" for a in j.get("acts") or []):
            for u, t_ in (j.pop("_ccw_fetched", None) or []) + (j.pop("_ccw_res", None) or [])[:5]:
                _ccw_src(j, u, t_, False)
        j.pop("_ccw_fetched", None); j.pop("_ccw_res", None)


def _ccw_step(j, fam, types, body):
    """a web tool the service refuses: the next older version, then without -> True = try again"""
    bm = j.get("body_more") or {}
    tl = bm.get("tools") or []
    t = next((x for x in tl if str(x.get("type") or "").startswith(fam + "_")), None)
    if t is None:
        return False
    low = body.lower()
    if "not enabled" in low or "disabled" in low:
        bm["tools"] = [x for x in tl if x is not t]
        ccf_act(j, k="note", msg="Web search is switched off for this account (Claude Console)." if fam == "web_search" else
                "Opening web pages is switched off for this account (Claude Console).")
        return True
    k = types.index(t["type"]) + 1 if t["type"] in types else len(types)
    if k < len(types):
        t["type"] = types[k]
        if k == len(types) - 1:
            t.pop("allowed_callers", None)
    else:
        bm["tools"] = [x for x in tl if x is not t]
        ccf_act(j, k="note", msg="web search is not available for this model" if fam == "web_search" else "opening web pages is not available for this model")
    return True


_cc_call_once_ccw = _cc_call_once


# wraps: _cc_call_once (639zzzzk_claude_chat) - web tools refused: adjusted here, before the rules of 639zzzzk_claude_werkzeuge
def _cc_call_once(j, drop):                                    # + 639zzzzk_claude_y_internet
    for _n in range(10):
        try:
            return _cc_call_once_ccw(j, drop)
        except BlinkiEngineError as e:
            body = str(e.body or "")
            tl = (j.get("body_more") or {}).get("tools") or []
            if e.status != 400 or j.get("stop") or not any(str(t.get("type") or "").startswith(("web_search_", "web_fetch_")) for t in tl):
                raise
            low = body.lower()
            if "allowed_callers" in low:
                ch = False
                for t in tl:
                    if str(t.get("type") or "").startswith(("web_search_", "web_fetch_")) and t.get("allowed_callers") != ["direct"]:
                        t["allowed_callers"] = ["direct"]; ch = True
                if ch:
                    continue
            hit = False
            for fam, types in (("web_search", CCW_SEARCH_TYPES), ("web_fetch", CCW_FETCH_TYPES)):
                named = any(ty in body for ty in types) or (fam in low and re.search(r"\btools(?:\.\d+|\b)", low) is not None) \
                    or (fam.replace("_", " ") in low and ("not enabled" in low or "disabled" in low))
                if named and _ccw_step(j, fam, types, body):
                    hit = True; break
            if not hit:
                raise
    raise RuntimeError("no answer")


_ccf_collector_ccw = _ccf_collector


# wraps: _ccf_collector (639zzzzk_claude_werkzeuge): citations of the text blocks (they go back unchanged)
def _ccf_collector(st):                                        # + 639zzzzk_claude_y_internet
    f0 = _ccf_collector_ccw(st)

    def f(ev):
        f0(ev)
        if isinstance(ev, dict) and ev.get("type") == "content_block_start":
            cb = ev.get("content_block") or {}
            b = st["blocks"].get(ev.get("index"))
            if b is not None and b.get("type") == "text" and isinstance(cb.get("citations"), list) and cb["citations"]:
                b["citations"] = list(cb["citations"])
        elif isinstance(ev, dict) and ev.get("type") == "content_block_delta":
            d = ev.get("delta") or {}
            b = st["blocks"].get(ev.get("index"))
            if b is not None and d.get("type") == "citations_delta" and isinstance(d.get("citation"), dict):
                b.setdefault("citations", []).append(d["citation"])
    return f


def ccw_url_ok(u):
    try:
        p = _ccw_split(str(u or ""))
    except ValueError:
        return False
    return p.scheme in ("http", "https") and bool(p.hostname) and len(str(u)) <= 2000


def _ccw_src(j, url, title, cited):
    if not ccw_url_ok(url):
        return
    srcs = [a for a in j.get("acts") or [] if a.get("k") == "src"]
    for a in srcs:
        if a["url"] == url:
            if cited and not a.get("cited"):
                a["cited"] = True
            return
    if len(srcs) >= CCW_MAX_SOURCES:
        return
    ccf_act(j, k="src", url=str(url)[:2000], title=re.sub(r"[\x00-\x1f\x7f]+", " ", str(title or ""))[:200], cited=bool(cited))


def ccw_web_acts(j, blocks):
    """what the web tools did: searches, pages, errors, sources -> j["acts"]"""
    uses = {b.get("id"): b for b in blocks if b.get("type") == "server_tool_use" and b.get("name") in ("web_search", "web_fetch")}
    for b in blocks:
        ty = b.get("type")
        if ty not in ("web_search_tool_result", "web_fetch_tool_result"):
            continue
        u = uses.get(b.get("tool_use_id")) or {}
        inp = u.get("input") or {}
        c = b.get("content")
        err = str(c.get("error_code") or "") if isinstance(c, dict) and str(c.get("type") or "").endswith("_error") else ""
        if ty == "web_search_tool_result":
            res = [x for x in (c if isinstance(c, list) else []) if isinstance(x, dict) and x.get("type") == "web_search_result"]
            ccf_act(j, k="web", op="search", q=str(inp.get("query") or "")[:200], n=len(res), err=err)
            for x in res[:5]:
                j.setdefault("_ccw_res", []).append((x.get("url"), x.get("title")))
        else:
            url = str((c or {}).get("url") or inp.get("url") or "") if isinstance(c, dict) else str(inp.get("url") or "")
            title = ""
            if isinstance(c, dict) and isinstance(c.get("content"), dict):
                title = str(c["content"].get("title") or "")
            ccf_act(j, k="web", op="fetch", url=url[:300] if ccw_url_ok(url) else "", err=err)
            if not err:
                j.setdefault("_ccw_fetched", []).append((url, title))
    for b in blocks:
        if b.get("type") == "text":
            for ci in b.get("citations") or []:
                if isinstance(ci, dict) and ci.get("type") == "web_search_result_location":
                    _ccw_src(j, ci.get("url"), ci.get("title"), True)
                elif isinstance(ci, dict) and ci.get("type") == "char_location":
                    fx = j.get("_ccw_fetched") or []
                    k = ci.get("document_index")
                    if isinstance(k, int) and 0 <= k < len(fx):
                        _ccw_src(j, fx[k][0], fx[k][1] or ci.get("document_title"), True)


_ccf_code_acts_ccw = _ccf_code_acts


# wraps: _ccf_code_acts (639zzzzk_claude_werkzeuge): web results are no code
def _ccf_code_acts(j, blocks):                                 # + 639zzzzk_claude_y_internet
    web = [b for b in blocks if b.get("type") in ("web_search_tool_result", "web_fetch_tool_result")
           or (b.get("type") == "server_tool_use" and b.get("name") in ("web_search", "web_fetch"))]
    rest = [b for b in blocks if not any(b is w for w in web)]
    try:
        ccw_web_acts(j, blocks)
    except Exception as e:                                     # the answer must never fail on the display of the sources
        log_event("sys", "Chat with Claude: sources not shown (%s)" % type(e).__name__)
    return _ccf_code_acts_ccw(j, rest)


_ccf_view_ccw = ccf_view


# wraps: ccf_view (639zzzzk_claude_werkzeuge)
def ccf_view():                                                # + 639zzzzk_claude_y_internet
    v = _ccf_view_ccw()
    v.update(web_on=bool(CFG.get("claude_web_on", True)), web_ok=blinki_cloud_fmt() == "anthropic", web_max=ccw_max(),
             web_block=", ".join(ccw_blocked()), web_price=CCW_PRICE_URL)
    return v


CCF_SET.update({"claude_web_on": ("bool",), "claude_web_max": ("int", 1, 20), "claude_web_block": ("domains",)})


# ---- texts (Deutsch, Français, Italiano, Rumantsch) ---------------------------------------------------------------------------------
CCW_TX = {
    "Search the internet": ("Im Internet suchen", "Rechercher sur Internet", "Cerca in Internet", "Tschertgar en l’internet"),
    "Claude searches the web and reads web pages at Anthropic (never from this device) and shows the sources below the answer.": (
        "Claude sucht im Web und liest Webseiten bei Anthropic (nie von diesem Gerät aus) und zeigt die Quellen unter der Antwort.",
        "Claude cherche sur le Web et lit des pages chez Anthropic (jamais depuis cet appareil) et affiche les sources sous la réponse.",
        "Claude cerca nel Web e legge pagine presso Anthropic (mai da questo dispositivo) e mostra le fonti sotto la risposta.",
        "Claude tschertga en il web e legia paginas tar Anthropic (mai da quest apparat) e mussa las funtaunas sut la resposta."),
    "Searches per question": ("Suchen pro Frage", "Recherches par question", "Ricerche per domanda", "Tschertgas per dumonda"),
    "Blocked domains (comma-separated, e.g. example.com)": ("Gesperrte Domains (mit Komma, z. B. beispiel.ch)", "Domaines bloqués (séparés par des virgules, p. ex. exemple.ch)",
        "Domini bloccati (separati da virgole, p. es. esempio.ch)", "Domains bloccadas (cun comma, p. ex. exempel.ch)"),
    "Costs: Anthropic bills web searches per search - see the documentation.": ("Kosten: Anthropic rechnet Websuchen pro Suche ab – siehe Dokumentation.",
        "Coûts : Anthropic facture chaque recherche Web – voir la documentation.", "Costi: Anthropic fattura ogni ricerca Web – vedi la documentazione.",
        "Custs: Anthropic quinta mintga tschertga en il web – guarda la documentaziun."),
    "Sources": ("Quellen", "Sources", "Fonti", "Funtaunas"),
    "Searched": ("Gesucht", "Recherché", "Cercato", "Tschertgà"),
    "results": ("Treffer", "résultats", "risultati", "resultats"),
    "Page read": ("Seite gelesen", "Page lue", "Pagina letta", "Pagina legida"),
    "Only bare domains like example.com (optionally with a path), at most 50.": ("Nur Domains wie beispiel.ch (auf Wunsch mit Pfad), höchstens 50.",
        "Seulement des domaines comme exemple.ch (avec chemin si besoin), 50 au maximum.", "Solo domini come esempio.ch (eventualmente con percorso), al massimo 50.",
        "Mo domains sco exempel.ch (sin giavisch cun percurs), maximalmain 50."),
    "Web search is switched off for this account (Claude Console).": ("Die Websuche ist für dieses Konto ausgeschaltet (Claude Console).",
        "La recherche Web est désactivée pour ce compte (Claude Console).", "La ricerca Web è disattivata per questo account (Claude Console).",
        "La tschertga en il web è deactivada per quest conto (Claude Console)."),
    "Opening web pages is switched off for this account (Claude Console).": ("Webseiten öffnen ist für dieses Konto ausgeschaltet (Claude Console).",
        "L’ouverture de pages Web est désactivée pour ce compte (Claude Console).", "L’apertura di pagine Web è disattivata per questo account (Claude Console).",
        "Avrir paginas web è deactivà per quest conto (Claude Console)."),
    "web search is not available for this model": ("Websuche geht mit diesem Modell nicht", "la recherche Web n’est pas disponible pour ce modèle",
        "la ricerca Web non è disponibile per questo modello", "tschertgar en il web na va betg cun quest model"),
    "opening web pages is not available for this model": ("Webseiten öffnen geht mit diesem Modell nicht", "l’ouverture de pages Web n’est pas disponible pour ce modèle",
        "l’apertura di pagine Web non è disponibile per questo modello", "avrir paginas web na va betg cun quest model"),
    "The limit of web searches for this question is reached.": ("Die Grenze der Websuchen für diese Frage ist erreicht.", "La limite de recherches Web pour cette question est atteinte.",
        "Il limite di ricerche Web per questa domanda è raggiunto.", "Il limit da tschertgas en il web per questa dumonda è cuntanschì."),
    "The web search is busy right now - try again in a moment.": ("Die Websuche ist gerade ausgelastet – gleich nochmals versuchen.",
        "La recherche Web est surchargée – réessaie dans un instant.", "La ricerca Web è sovraccarica – riprova tra poco.",
        "La tschertga en il web è surchargiada – empruvar puspè en in mument."),
    "The search or web address was not valid.": ("Die Suche oder Webadresse war ungültig.", "La recherche ou l’adresse Web n’était pas valable.",
        "La ricerca o l’indirizzo Web non era valido.", "La tschertga u l’adressa web n’era betg valaivla."),
    "The search was too long.": ("Die Suche war zu lang.", "La recherche était trop longue.", "La ricerca era troppo lunga.", "La tschertga era memia lunga."),
    "The search was too large (long list of blocked domains?).": ("Die Suche war zu gross (lange Sperrliste?).", "La recherche était trop grande (longue liste de domaines bloqués ?).",
        "La ricerca era troppo grande (lungo elenco di domini bloccati?).", "La tschertga era memia gronda (lunga glista da domains bloccadas?)."),
    "The web search is not available right now.": ("Die Websuche ist gerade nicht verfügbar.", "La recherche Web n’est pas disponible pour le moment.",
        "La ricerca Web non è disponibile al momento.", "La tschertga en il web n’è betg disponibla per il mument."),
    "This web address is not allowed (blocked domain or protected address).": ("Diese Webadresse ist nicht erlaubt (gesperrte Domain oder geschützte Adresse).",
        "Cette adresse Web n’est pas autorisée (domaine bloqué ou adresse protégée).", "Questo indirizzo Web non è consentito (dominio bloccato o indirizzo protetto).",
        "Questa adressa web n’è betg permessa (domain bloccada u adressa protegida)."),
    "The page could not be loaded.": ("Die Seite liess sich nicht laden.", "La page n’a pas pu être chargée.", "Non è stato possibile caricare la pagina.",
                                      "La pagina n’ha betg pudì vegnir chargiada."),
    "Claude may only open web addresses that appeared in the chat or in a search.": ("Claude darf nur Webadressen öffnen, die im Chat oder in einer Suche vorkamen.",
        "Claude ne peut ouvrir que des adresses Web apparues dans la discussion ou dans une recherche.",
        "Claude può aprire solo indirizzi Web comparsi nella chat o in una ricerca.", "Claude dastga mo avrir adressas web ch’èn cumparidas en il chat u en ina tschertga."),
    "The web address is too long.": ("Die Webadresse ist zu lang.", "L’adresse Web est trop longue.", "L’indirizzo Web è troppo lungo.", "L’adressa web è memia lunga."),
    "This kind of page cannot be read (only text, HTML and PDF).": ("Diese Art Seite lässt sich nicht lesen (nur Text, HTML und PDF).",
        "Ce type de page ne peut pas être lu (seulement texte, HTML et PDF).", "Questo tipo di pagina non si può leggere (solo testo, HTML e PDF).",
        "Quest tip da pagina na po betg vegnir legì (mo text, HTML e PDF)."),
    "The page or PDF is too large.": ("Die Seite oder das PDF ist zu gross.", "La page ou le PDF est trop grand.", "La pagina o il PDF è troppo grande.",
                                      "La pagina u il PDF è memia gronda."),
}
hx_register(CCW_TX)
_CC_DE.update({_k: DE.get(_k, _k) for _k in CCW_TX})

_HELP_CCW = {
    "de": '<li><b>Im Internet suchen</b> (ab Werk an, nur Format «Anthropic Messages»): Claude sucht im Web und liest Webseiten – das läuft bei Anthropic, nie von diesem Gerät aus. Unter der Antwort stehen die <b>Quellen</b> (beim Vorlesen nicht). Einstellbar unter «⚙️ Werkzeuge»: Suchen pro Frage (ab Werk 5) und gesperrte Domains. Websuchen kosten bei Anthropic pro Suche (Link in den Einstellungen). Nur im Claude-Chat, nicht bei Blinki.</li>',
    "en": '<li><b>Search the internet</b> (on by default, only format «Anthropic Messages»): Claude searches the web and reads web pages – at Anthropic, never from this device. The <b>sources</b> are listed below the answer (not read aloud). Settings under «⚙️ Tools»: searches per question (5 by default) and blocked domains. Anthropic bills each web search (link in the settings). Only in the Claude chat, not for Blinki.</li>',
    "fr": '<li>Rechercher sur Internet (activé par défaut, format Anthropic) : recherche et lecture de pages chez Anthropic, jamais depuis l’appareil ; sources sous la réponse. Réglages : recherches par question (5) et domaines bloqués. Coûts selon Anthropic.</li>',
    "it": '<li>Cerca in Internet (attivo di serie, formato Anthropic): ricerca e lettura di pagine presso Anthropic, mai dal dispositivo; fonti sotto la risposta. Impostazioni: ricerche per domanda (5) e domini bloccati. Costi secondo Anthropic.</li>',
    "rm": '<li>Tschertgar en l’internet (activà da fabrica, format Anthropic): tschertgar e leger paginas tar Anthropic, mai da l’apparat; funtaunas sut la resposta. Parameters: tschertgas per dumonda (5) e domains bloccadas. Custs tenor Anthropic.</li>',
}


def _help_ccw(doc, lang):
    i = doc.find('<section id="claude-werkzeuge"')
    if i < 0 or not _HELP_CCW.get(lang) or _HELP_CCW[lang] in doc:
        return doc
    j_ = doc.find("</ul></section>", i)
    return doc[:j_] + _HELP_CCW[lang] + doc[j_:] if j_ > 0 else doc


_hp_en_ccw = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_ccw > 0:
    HELP_PAGE = _help_ccw(HELP_PAGE[:_hp_en_ccw], "de") + _help_ccw(HELP_PAGE[_hp_en_ccw:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_ccw(HELP_X[_L], _L)


def ccw_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in CCW_TX), "texts in 5 languages"
    assert all(v in CCW_TX for v in CCW_ERR.values()), "every error code has a text"
    assert not any("ß" in v[0] for v in CCW_TX.values()), "Swiss German: no ß"
    assert ccw_domains("https://www.Example.com/, b.ch/x ; c.org") == "www.example.com,b.ch/x,c.org" and ccw_domains("") == ""
    assert ccw_domains("javascript:alert(1)") is None and ccw_domains("a b c") is None and ccw_domains(",".join("d%d.ch" % k for k in range(51))) is None
    assert not ccw_url_ok("javascript:alert(1)") and ccw_url_ok("https://a.ch/x")
    assert CCW_SEARCH_TYPES[0].startswith("web_search_") and CCW_FETCH_TYPES[0].startswith("web_fetch_") and 'id="claude-werkzeuge"' in HELP_PAGE
    return "domains checked, sources only http(s), texts and error codes in 5 languages"


SELFTEST_EXTRA.append(("Chat with Claude: internet (web_search, web_fetch) (639zzzzk_claude_y_internet)", ccw_selftest))
'''
zd_exec(CLAUDE_INTERNET_PY, '639zzzzk_claude_y_internet.py')
