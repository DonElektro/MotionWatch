#@ MoveEye – Teil 639zzzzk_claude_zzz_modelle: «Chatten mit Claude» – Modell aus einer Liste wählen statt eintippen: die Modelle des Dienstes (GET /v1/models, 24 h gemerkt) mit Preis aus der Kostentabelle und ob Code / Internet geht; «Anderes …» für eine eigene Eingabe. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm
#@ Einstieg: ccml_file(), ccml_sig(), ccml_load()
#@ Überschreibt: cc_state (639zzzzk_claude_zz_gesicht)
#@ Startet: –
#@ Tests: werkzeuge/claude_modelle_test.py, werkzeuge/dateimanager_test.py, werkzeuge/schliessen_alle_test.py, bkfrag_selftest, bks_selftest,
#@    ccml_selftest
#@ Entscheide: Modell-Auswahlliste statt Textfeld, Liste vom Dienst, nie der Schlüssel gespeichert (Besitzer 05.12.2026)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (05.12.2026, Wunsch nach 4.40.0):
#  Liste      Zeile «🧠 Modell» im Chat: Auswahlliste statt Textfeld. Die Modelle holt MoveEye mit dem hinterlegten Schlüssel beim Dienst
#             (Anthropic Messages: GET /v1/models mit x-api-key, bis 5 Seiten à 100; OpenAI-kompatibel: GET …/models mit Bearer) im
#             Hintergrund, nie während die Seite wartet; das Ergebnis gilt 24 h (Speicher + DATA_DIR/claude_modelle.json, 0600, nur
#             Namen, nie der Schlüssel; ein anderer Dienst / Schlüssel = neu holen). Fällt die Liste aus: bekannte Namen (Kostentabelle,
#             Einstellung, Modelle der Gespräche), mit Hinweis im Titel.
#  Anzeige    «Sonnet 5.5 · $2/$10 · 🧪🌐» – Name (display_name des Dienstes oder aus der Kennung), Preis Eingabe / Ausgabe pro 1 Mio.
#             Tokens aus der Kostentabelle (639zzzzk_claude_zz_kosten, ohne Preis nichts), 🧪 Code / 🌐 Internet nur, wenn bekannt
#             (Claude 4 / 5 mit Anthropic Messages; lehnt der Dienst Code für ein Modell wirklich ab, fällt 🧪 weg).
#  Wahl       pro Gespräch gemerkt (wie bisher, /api/claude/conv action model); ein neues Gespräch beginnt mit dem Modell der
#             Einstellungen. «Anderes …» öffnet das bisherige Textfeld (gleiche Prüfung _bk_cfg_model).
#  Texte      de / fr / it / rm / en.
# Test: werkzeuge/claude_modelle_test.py (Ersatz-Cloud /v1/models + /models, Zwischenspeicher, Ausfall -> bekannte Namen, Preise,
#       Browser 390 px + PC: Auswahl, «Anderes …», Wahl pro Gespräch, Eingabezeile mit 🙂 ohne Überlauf).
# ----------------------------------------------------------------------------
# Programmtext: ein Literal (zd_exec) - nichts davon gehört zu Start, Schutz, Alarm, Update oder Reparatur.
CLAUDE_MODELLE_PY = r'''import hashlib as _ccmlh
CCML_TTL = 24 * 3600.0                                       # the list of the service is good for 24 h
CCML_FAIL_S = 600.0                                          # after a failure: the next try at the earliest after 10 min
CCML = {"lock": threading.RLock(), "file": "", "data": None, "busy": False, "fail": (0.0, "")}
CCML_CAPS = re.compile(r"^claude-(opus|sonnet|haiku|fable|mythos)-(4|5)(\b|-)")


def ccml_file():
    return CCML["file"] or os.path.join(DATA_DIR, "claude_modelle.json")


def ccml_sig():
    """which service the list belongs to (address, format, key) - only a short hash, never the key"""
    s = "%s|%s|%s" % (CFG.get("blinki_cloud_url") or "", blinki_cloud_fmt(), CFG.get("blinki_cloud_key") or "")
    return _ccmlh.sha256(s.encode("utf-8", "replace")).hexdigest()[:16]


def ccml_load():
    with CCML["lock"]:
        if CCML["data"] is None:
            try:
                with open(ccml_file(), encoding="utf-8") as f:
                    d = json.load(f)
            except (OSError, ValueError):
                d = {}
            CCML["data"] = d if isinstance(d, dict) else {}
        return CCML["data"]


def ccml_save(d):
    with CCML["lock"]:
        CCML["data"] = d
        try:
            p = ccml_file(); tmp = p + ".tmp"
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False)
            os.replace(tmp, p)
        except OSError as _qe:
            log_quiet("claude.models_save", _qe)


def ccml_fetch():
    """the models of the service -> [{"id", "name"}] (raises on errors)"""
    from urllib.parse import urlsplit, quote
    u = urlsplit(str(CFG.get("blinki_cloud_url") or ""))
    if u.scheme not in ("http", "https") or not u.hostname:
        raise ValueError("no cloud service set up")
    fmt, key = blinki_cloud_fmt(), str(CFG.get("blinki_cloud_key") or "")
    base = (u.path or "").rstrip("/")
    if fmt == "anthropic":
        path = base + "/models" if base.endswith("/v1") else base + "/v1/models"
        hdr = {"x-api-key": key, "anthropic-version": "2023-06-01"}
    else:
        path = base + "/models"
        hdr = {"Authorization": "Bearer " + key}
    out, after = [], ""
    for _p in range(5):
        q = path + ("?limit=100" + ("&after_id=" + quote(after, safe="") if after else "") if fmt == "anthropic" else "")
        c = (_cchttp.HTTPSConnection if u.scheme == "https" else _cchttp.HTTPConnection)(u.hostname, u.port or (443 if u.scheme == "https" else 80), timeout=15)
        try:
            c.request("GET", q, headers=dict(hdr, Accept="application/json"))
            r = c.getresponse()
            raw = r.read(2 * 1024 * 1024)
        finally:
            c.close()
        if r.status != 200:
            raise RuntimeError("HTTP %d" % r.status)
        d = json.loads(raw.decode("utf-8", "replace"))
        for m in (d.get("data") if isinstance(d, dict) else None) or []:
            if isinstance(m, dict) and m.get("id") and _bk_cfg_model(str(m["id"]))[0]:
                out.append({"id": str(m["id"])[:80], "name": str(m.get("display_name") or "")[:60]})
        if not (fmt == "anthropic" and d.get("has_more") and d.get("last_id")):
            break
        after = str(d["last_id"])
    return out[:300]


def _ccml_run(sig):
    try:
        lst = ccml_fetch()
        if not lst:
            raise RuntimeError("empty list")
        ccml_save({"sig": sig, "t": time.time(), "models": lst})
        CCML["fail"] = (0.0, "")
        log_event("sys", "Chat with Claude: list of models fetched (%d)" % len(lst))
    except Exception as e:                                   # never the key: only the kind of error
        CCML["fail"] = (time.time(), blinki_scrub(str(e))[:100])
        log_event("sys", "Chat with Claude: list of models not available (%s)" % CCML["fail"][1])
    finally:
        CCML["busy"] = False


def ccml_cached(start=True):
    """(models or None, source): «api» fresh, «old» older than 24 h (fetched again), None = not (yet) there"""
    if not cc_cloud_ok():
        return None, "none"
    sig = ccml_sig()
    d = ccml_load()
    ok_ = d.get("sig") == sig and isinstance(d.get("models"), list) and d["models"]
    fresh = ok_ and time.time() - float(d.get("t") or 0) < CCML_TTL
    if not fresh and start and not CCML["busy"] and time.time() - CCML["fail"][0] > CCML_FAIL_S:
        CCML["busy"] = True
        threading.Thread(target=_ccml_run, args=(sig,), daemon=True, name="claude-models").start()
    if ok_:
        return d["models"], "api" if fresh else "old"
    return None, "wait" if CCML["busy"] else "known"


def ccml_name(mid, name=""):
    """«Sonnet 5.5» from «claude-sonnet-5-5(-20261201)»; other services: the id"""
    if name:
        return name.replace("Claude ", "", 1) if name.startswith("Claude ") else name
    m = re.match(r"^claude-([a-z]+)((?:-\d{1,2})*)(?:-\d{8})?$", mid)
    if not m:
        return mid
    return (m.group(1).capitalize() + " " + ".".join(x for x in m.group(2).split("-") if x)).strip()


def _ccml_num(x):
    return ("%.2f" % x).rstrip("0").rstrip(".") if x else "0"


def ccml_entry(mid, name=""):
    fmt = blinki_cloud_fmt()
    e = {"id": mid, "name": ccml_name(mid, name), "price": "", "code": None, "web": None}
    row = ck_price_for(mid) if "ck_price_for" in globals() else None
    if row:
        e["price"] = "$%s/$%s" % (_ccml_num(row[0]), _ccml_num(row[1]))
    if fmt == "anthropic" and CCML_CAPS.match(mid):
        e["code"] = mid not in globals().get("CCX_NOCODE", ())
        e["web"] = True
    elif fmt != "anthropic":
        e["code"] = False
    return e


def ccml_view(extra=()):
    """the list for the page -> {"list": [...], "src": api | old | wait | known | none}"""
    models, src = ccml_cached()
    seen, out = set(), []
    if models:
        for m in models:
            if m["id"] not in seen:
                seen.add(m["id"]); out.append(ccml_entry(m["id"], m.get("name") or ""))
    else:
        known = [k for k in (ck_prices() if "ck_prices" in globals() else {}) if blinki_cloud_fmt() == "anthropic" and k.startswith("claude-")]
        for k in known:
            if k not in seen:
                seen.add(k); out.append(ccml_entry(k))
    for k in [str(CFG.get("blinki_cloud_model") or "")] + list(extra):
        if k and k not in seen:
            seen.add(k); out.insert(0 if k == CFG.get("blinki_cloud_model") else len(out), ccml_entry(k))
    return {"list": out[:300], "src": src}


_cc_state_ccml = cc_state


# wraps: cc_state (639zzzzk_claude_chat, 639zzzzk_claude_werkzeuge): the list of models for «🧠 Model»
def cc_state():                                                # + 639zzzzk_claude_zzz_modelle
    st = _cc_state_ccml()
    try:
        v = ccml_view([c.get("model") or "" for c in st.get("convs") or []])
        st["mlist"], st["msrc"] = v["list"], v["src"]
    except Exception as e:                                   # the chat works without the list (text field)
        log_event("sys", "Chat with Claude: list of models: %s" % blinki_scrub(str(e))[:100])
    return st


# ---- texts -----------------------------------------------------------------------------------------------------------------------------
CCML_TX = {
    "Other …": ("Anderes …", "Autre …", "Altro …", "Auter …"),
    "default": ("Standard", "par défaut", "predefinito", "standard"),
    "Models of the service (updated every 24 h)": ("Modelle des Dienstes (alle 24 h neu)", "Modèles du service (mis à jour toutes les 24 h)",
                                                   "Modelli del servizio (aggiornati ogni 24 h)", "Models dal servetsch (actualisà mintga 24 h)"),
    "Known models - the service gave no list": ("Bekannte Modelle – der Dienst gab keine Liste", "Modèles connus – le service n’a pas donné de liste",
                                                "Modelli noti – il servizio non ha dato un elenco", "Models enconuschents – il servetsch n’ha betg dà ina glista"),
    "Price per 1 million tokens (input/output) · 🧪 code · 🌐 internet": (
        "Preis pro 1 Mio. Tokens (Eingabe/Ausgabe) · 🧪 Code · 🌐 Internet", "Prix par million de tokens (entrée/sortie) · 🧪 code · 🌐 internet",
        "Prezzo per 1 milione di token (input/output) · 🧪 codice · 🌐 internet", "Pretsch per 1 milliun tokens (endataziun/output) · 🧪 code · 🌐 internet"),
    "Model name": ("Name des Modells", "Nom du modèle", "Nome del modello", "Num dal model"),
}
hx_register(CCML_TX)
_CC_DE.update({_k: DE.get(_k, _k) for _k in CCML_TX})

# ---- the manual: one point in «Chat with Claude» ------------------------------------------------------------------------------------
_HELP_CCML = {
    "de": '<li id="claude-modelle"><b>Modell wählen</b> (Zeile «🧠 Modell»): eine Liste der Modelle deines Dienstes (MoveEye holt sie mit deinem Schlüssel, alle 24 h neu) mit Preis pro 1 Mio. Tokens (Eingabe/Ausgabe, aus der Kostentabelle) und 🧪 Code / 🌐 Internet, wenn bekannt. «Anderes …» für einen eigenen Namen. Die Wahl gilt für das Gespräch; ein neues beginnt mit dem Modell der Einstellungen. Gibt der Dienst keine Liste, stehen die bekannten Namen da.</li>',
    "en": '<li id="claude-modelle"><b>Choose the model</b> (row «🧠 Model»): a list of the models of your service (MoveEye fetches it with your key, again every 24 h) with the price per 1 million tokens (input/output, from the price table) and 🧪 code / 🌐 internet when known. «Other …» for a name of your own. The choice holds for the conversation; a new one starts with the model of the settings. If the service gives no list, the known names are shown.</li>',
    "fr": '<li id="claude-modelle"><b>Choisir le modèle</b> (ligne «🧠 Modèle») : la liste des modèles de ton service (MoveEye la récupère avec ta clé, toutes les 24 h) avec le prix par million de tokens (entrée/sortie, tableau des prix) et 🧪 code / 🌐 internet si connu. «Autre …» pour un nom à toi. Le choix vaut pour la conversation ; une nouvelle commence avec le modèle des réglages. Sans liste du service, les noms connus s’affichent.</li>',
    "it": '<li id="claude-modelle"><b>Scegliere il modello</b> (riga «🧠 Modello»): l’elenco dei modelli del tuo servizio (MoveEye lo recupera con la tua chiave, ogni 24 h) con il prezzo per 1 milione di token (input/output, dalla tabella prezzi) e 🧪 codice / 🌐 internet se noto. «Altro …» per un nome tuo. La scelta vale per la conversazione; una nuova inizia con il modello delle impostazioni. Senza elenco del servizio compaiono i nomi noti.</li>',
    "rm": '<li id="claude-modelle"><b>Tscherner il model</b> (lingia «🧠 Model»): la glista dals models da tes servetsch (MoveEye la prenda cun tia clav, mintga 24 h) cun il pretsch per 1 milliun tokens (endataziun/output, da la tabella da pretschs) e 🧪 code / 🌐 internet, sch’enconuschent. «Auter …» per in agen num. La tscherna vala per il discurs; in nov cumenza cun il model dals parameters. Senza glista dal servetsch cumparan ils nums enconuschents.</li>',
}


def _help_ccml(doc, lang):
    if 'id="claude-modelle"' in doc or not _HELP_CCML.get(lang):
        return doc
    i = doc.find('<section id="claude-chat"')
    k = doc.find("</ul>", i) if i >= 0 else -1
    return doc[:k] + _HELP_CCML[lang] + doc[k:] if k > 0 else doc


_hp_en_ccml = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_ccml > 0:
    HELP_PAGE = _help_ccml(HELP_PAGE[:_hp_en_ccml], "de") + _help_ccml(HELP_PAGE[_hp_en_ccml:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_ccml(HELP_X[_L], _L)


# ---- self-test (no network) -----------------------------------------------------------------------------------------------------------
def ccml_selftest():
    assert ccml_name("claude-sonnet-5-5") == "Sonnet 5.5" and ccml_name("claude-opus-4-1-20250805") == "Opus 4.1" and ccml_name("gpt-5") == "gpt-5"
    assert ccml_name("x", "Claude Haiku 5.5") == "Haiku 5.5" and _ccml_num(2.5) == "2.5" and _ccml_num(10.0) == "10"
    assert 'id="cc-model-sel"' in CLAUDE_CHAT_PAGE and 'id="cc-face-in"' in CLAUDE_CHAT_PAGE and 'id="claude-modelle"' in HELP_PAGE
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in CCML_TX), "texts in 5 languages"
    return "names, prices, page, texts"


SELFTEST_EXTRA.append(("Chat with Claude: list of models (639zzzzk_claude_zzz_modelle)", ccml_selftest))
'''
zd_exec(CLAUDE_MODELLE_PY, '639zzzzk_claude_zzz_modelle.py')
