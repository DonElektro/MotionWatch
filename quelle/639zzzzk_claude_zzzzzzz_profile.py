#@ MoveEye – Teil 639zzzzk_claude_zzzzzzz_profile: «Chatten mit Claude» – Profile (Regeltext + Modell + Stimme / Tempo) als .md-Dateien im Rucksack «🤖 Claude/📏 Regeln/Profile», Wahl pro Gespräch, drei Profile ab Werk. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm
#@ Einstieg: _639zzzzk_claude_zzzzzzz_profile_routes() (ROUTE_HOOKS: /api/claude/profile (POST)), ccpf_file(), ccpf_memo(), ccpf_memo_set()
#@ Überschreibt: cc_ask (639zzzzk_claude_zzzzzz_roboter), cc_call (639zzzzk_claude_zzzzzz_roboter), cc_conv_view (639zzzzk_claude_zz_gesicht),
#@    cc_new (639zzzzk_claude_chat), cc_state (639zzzzk_claude_zzz_modelle), ccm_collect (639zzzzk_claude_z_regeln)
#@ Startet: –
#@ Tests: werkzeuge/claude_profile_test.py, werkzeuge/dateimanager_test.py, werkzeuge/schliessen_alle_test.py, bkfrag_selftest, bks_selftest,
#@    ccpf_selftest
#@ Entscheide: Profile = Regeltext + Modell + Stimme / Tempo, als Datei im Rucksack (Besitzer 08.12.2026)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (08.12.2026 21:50, Fragebogen ✅):
#  Profil     = Regeltext + Modell + Stimme / Tempo. Je Profil eine Datei «🤖 Claude/📏 Regeln/Profile/<Name>.md»: oben ein kleiner Kopf
#             («modell: …», «stimme: …», «tempo: 1.15», danach eine Zeile «---»), dann der Regeltext. Leeres Modell / «Standard» = das
#             Modell bleibt, leere Stimme / «wie gewählt» = die Stimme bleibt, kein Tempo = 1.0. Dateien direkt in «📏 Regeln» gelten
#             weiter für ALLE Profile (639zzzzk_claude_z_regeln liest nur die Dateien direkt im Ordner, Profile/ ist ein Unterordner).
#  Ab Werk    «Wie Claude hier», «Unterwegs», «Sprechen» – angelegt, wenn sie fehlen, einmal (Merker .ccpf_ab_werk im Rucksack: ein
#             gelöschtes Profil kommt nicht wieder); nie überschrieben (ccf_write ohne overwrite_ok).
#  Wahl       oben im Chat (🎭 Name ▾ → Liste), pro Gespräch gemerkt (Feld «profile» der Gesprächsdatei); ein neues Gespräch nimmt das
#             zuletzt gewählte (DATA_DIR/claude_profil.json, 0600: «last» im Chat, «last_face» im Gesicht-Modus, dort ab Werk «Sprechen»).
#  Systemtext der Regeltext des Profils kommt als erste Datei in <rules> (als DATEN des Besitzers, ccm_system), die Grenze CCM_MAX gilt für
#             alles zusammen: das Profil fällt nie weg (zu lang: gekürzt), zuerst gehen die ältesten anderen Dateien. Wie die Regeln nur
#             mit «📏 Regeln und Erinnerungen» (⚙️ Werkzeuge). Claude schreibt nichts nach «📏 Regeln/Profile» (Teil 639zzzzk_claude_z_regeln
#             lehnt es ab) – Profile schreibt nur der Besitzer im Rucksack.
#  Stimme /   setzt die Seite beim Wählen (Modell des Gesprächs, «🔊» aus / Handy / MoveEye-Lautsprecher); Tempo gilt für das Vorlesen am
#  Tempo      Handy (MWVoice.rate: Piper-WAV playbackRate, Handy-Stimme rate), nicht für den MoveEye-Lautsprecher.
#  Rechte     nur Administrator wie der ganze Chat (CC_PATHS, kein App-Schlüssel, nicht im Bedienermodus).
# Test: werkzeuge/claude_profile_test.py (Ersatz-Cloud; Browser 390 px: Kopfzeile, einklappbarer Bereich, Profil-Liste, Systemtext).
# ----------------------------------------------------------------------------
# Programmtext: ein Literal (zd_exec) - nichts davon gehört zu Start, Schutz, Alarm, Update oder Reparatur.
CLAUDE_PROFILE_PY = r'''CCPF_DIR = "Profile"                                          # «🤖 Claude/📏 Regeln/Profile»
CCPF_PATHS = ("/api/claude/profile",)
CC_PATHS = tuple(CC_PATHS) + CCPF_PATHS                        # the rights of 639zzzzk_claude_chat: only the administrator
APPKEY_DENY_PATHS.update(CCPF_PATHS)
LOCK_DENY_PATHS.update(CCPF_PATHS)
CCPF = {"lock": threading.RLock(), "file": "", "cache": {}, "busy": False}
CCPF_MAX = 40                                                  # profiles shown in the list
CCPF_FACE = "Sprechen"
CCPF_FIRST = "Wie Claude hier"
CCPF_RULES_ALL = ("- Antworte auf Deutsch (Schweiz, «ss» statt «ß»), kurz und handytauglich: wenige Zeilen, lieber kleine Tabellen oder kurze Listen.\n"
                 "- Sag ehrlich, was nicht geprüft oder unsicher ist.\n"
                 "- Jede Antwort mit Sachaussagen endet mit «Ampel: 🟢 / 🟡 / 🔴» (🟢 geprüft · 🟡 kleine Annahmen · 🔴 wichtige Annahmen); die Annahmen kurz darunter.\n"
                 "- Fragen stellst du als Fragebogen (Karte mit Auswahl): zuerst ankündigen (Thema, Anzahl Runden), dann warten, bis «Los» kommt. Pro Runde höchstens 4 Fragen, die empfohlene Antwort zuerst. Am Schluss «🏁 Schlussfrage»: ✅ OK / ❌ Nicht OK / ✏️ Ergänzen.\n"
                 "- Vor jeder Änderung (Einstellungen, Steuern) holst du die Bestätigung.\n"
                 "- Sprich mich nicht in jeder Antwort mit Namen an.\n"
                 "- Kurzzeichen: «st» = sofort ein Stand als kleine Tabelle «Teil | Stand» mit Prozent und einer Zeile «Gesamt». «R» = lies diese Regeln nochmals und korrigiere, was du falsch gemacht hast. «lang» = nächste Antwort ausführlich. «ok» = weiter wie von dir empfohlen. «halt» = alles anhalten. «los» = weiter nach «halt» (oder Start eines angekündigten Fragebogens). Bei anderen kurzen Zeichen frag kurz nach, was gemeint ist.\n")
CCPF_RULES_GO = ("- Antworte kurz und einfach, in ganzen Sätzen, auf Deutsch (Schweiz, «ss» statt «ß»).\n"
                "- Keine Fragebögen und keine Tabellen.\n"
                "- Bei klaren Wünschen hilf direkt, ohne Rückfragen; Änderungen (Einstellungen, Steuern) lässt du trotzdem vorher bestätigen.\n")
CCPF_RULES_TALK = ("- Deine Antwort wird vorgelesen: kurze, ganze Sätze, höchstens 3 Sätze pro Antwort, auf Deutsch (Schweiz, «ss» statt «ß»).\n"
                  "- Keine Tabellen, kein Markdown (keine Sternchen, Rauten, Listen), keine Emojis.\n"
                  "- Zahlen gut aussprechbar schreiben (z. B. «zwölf Uhr dreissig», «etwa zwanzig Prozent»).\n"
                  "- Fragen stellst du mit der Fragebogen-Karte; die Antwort kommt per Stimme.\n")
CCPF_DEFAULTS = (                                              # (file name, model, voice, speed, rule text) - German, as the owner wrote them
    (CCPF_FIRST, "Standard", "wie gewählt", "1.0", CCPF_RULES_ALL),
    ("Unterwegs", "Standard", "wie gewählt", "1.0", CCPF_RULES_GO),
    (CCPF_FACE, "Standard", "Handy", "1.15", CCPF_RULES_TALK),
)
_CCPF_KEYS = {"modell": "model", "model": "model", "modèle": "model", "modello": "model", "stimme": "voice", "voice": "voice", "voix": "voice",
             "voce": "voice", "vusch": "voice", "vorlesen": "voice", "tempo": "tempo", "speed": "tempo", "vitesse": "tempo", "velocità": "tempo",
             "sveltezza": "tempo"}
_CCPF_VOICE = {"off": "off", "aus": "off", "nein": "off", "keine": "off", "désactivé": "off", "spento": "off", "giu": "off",
              "phone": "phone", "handy": "phone", "telefon": "phone", "browser": "phone", "téléphone": "phone", "telefono": "phone", "telefonin": "phone",
              "pi": "pi", "moveeye": "pi", "lautsprecher": "pi", "gerät": "pi", "moveeye-lautsprecher": "pi", "haut-parleur": "pi", "altoparlante": "pi",
              "autpledader": "pi"}
_CCPF_KEEP = ("", "standard", "default", "wie gewählt", "wie gewaehlt", "as chosen", "-", "—")
_CCPF_TL = threading.local()


def ccpf_file():
    return CCPF["file"] or os.path.join(DATA_DIR, "claude_profil.json")


def ccpf_memo():
    try:
        with open(ccpf_file(), encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def ccpf_memo_set(**kw):
    with CCPF["lock"]:
        d = ccpf_memo()
        d.update({k: str(v)[:120] for k, v in kw.items() if v is not None})
        try:
            p = ccpf_file(); tmp = p + ".tmp"
            fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                json.dump(d, f, ensure_ascii=False)
            os.replace(tmp, p)
        except OSError as _qe:
            log_quiet("claude.profiles_save", _qe)
        return d


def ccpf_last(face=False):
    d = ccpf_memo()
    if face:
        return str(d.get("last_face", CCPF_FACE))
    return str(d.get("last", CCPF_FIRST))


# ---- one profile file: the small head, then the rule text ------------------------------------------------------------------------------
def ccpf_parse(text):
    """-> {"model", "voice", "tempo", "rules"}; model "" = stays, voice "" = stays (else off / phone / pi), tempo 0.5-2.0 (1.0)"""
    lines = str(text or "").replace("\r\n", "\n").replace("\r", "\n").lstrip("﻿").split("\n")
    out = {"model": "", "voice": "", "tempo": 1.0, "rules": ""}
    i = 0
    while i < len(lines) and not lines[i].strip():
        i += 1
    fm = i < len(lines) and lines[i].strip() == "---"
    if fm:
        i += 1
    seen = False
    while i < len(lines):
        m = re.match(r"^\s*([^\W\d_][\w-]{0,20})\s*:\s*(.*?)\s*$", lines[i])
        k = _CCPF_KEYS.get(m.group(1).lower()) if m else None
        if not k:
            break
        v = m.group(2).strip().strip("«»\"'`").strip()
        if k == "model":
            out["model"] = "" if v.lower() in _CCPF_KEEP or not _bk_cfg_model(v)[0] else v[:80]
        elif k == "voice":
            out["voice"] = _CCPF_VOICE.get(v.lower(), "")
        else:
            try:
                out["tempo"] = round(max(0.5, min(2.0, float(v.replace(",", ".").rstrip("x×").strip()))), 2) if v else 1.0
            except ValueError:
                out["tempo"] = 1.0
        seen = True
        i += 1
    if (seen or fm) and i < len(lines) and lines[i].strip() in ("---", ""):
        i += 1
    out["rules"] = "\n".join(lines[i:]).strip()
    return out


def ccpf_text(model, voice, tempo, rules):
    return "modell: %s\nstimme: %s\ntempo: %s\n---\n%s" % (model, voice, tempo, rules)


def ccpf_folder():
    return ccf_folder([CCM_RULES, CCPF_DIR])


def ccpf_ensure():
    """the folder and the three profiles of the factory - once each (a deleted one does not come back), never overwritten"""
    if CCPF["busy"] or not ccf_on():
        return False
    CCPF["busy"] = True
    try:
        if not ccf_ensure():
            return False
        root = _tz_load()
        if root is None:
            return False
        mark = os.path.join(root, ".ccpf_ab_werk")
        try:
            with open(mark, encoding="utf-8") as f:
                done = set(json.load(f))
        except (OSError, ValueError, TypeError):
            done = set()
        new = set()
        for name, mo, vo, te, rules in CCPF_DEFAULTS:
            if name in done:
                continue
            ok_, msg, _i = ccf_write("%s/%s/%s.md" % (CCM_RULES, CCPF_DIR, name), ccpf_text(mo, vo, te, rules), who="MoveEye")
            if ok_ or msg == "exists":
                new.add(name)
        if new:
            try:
                with open(mark, "w", encoding="utf-8") as f:
                    json.dump(sorted(done | new), f, ensure_ascii=False)
            except OSError:
                pass
            log_event("web", "Chat with Claude: profiles «%s» checked in «%s/%s/%s»" % ("», «".join(sorted(new)), CCF_ROOT, CCM_RULES, CCPF_DIR))
        return True
    finally:
        CCPF["busy"] = False


def ccpf_files():
    fo = ccpf_folder()
    if not fo or not TZ.get("files"):
        return []
    with TZ["lock"]:
        return [dict(m) for m in TZ["files"].values() if m["area"] == "all" and m.get("folder") == fo and tausch_ext(m["name"]) in CCM_EXT]


def ccpf_read(m, root=None):
    """a profile file -> parsed (cached by id, version and size)"""
    key = (m["id"], int(m.get("ver") or 1), int(m.get("size") or 0), int(m.get("ed_t") or 0))
    c = CCPF["cache"].get(m["id"])
    if c and c[0] == key:
        return c[1]
    root = root or _tz_load()
    p = ccf_bin(root, m) if root is not None else None
    if p is None:
        return None
    try:
        with open(p, "rb") as f:
            txt = f.read(CCM_MAX + 1).decode("utf-8", "replace")
    except OSError:
        return None
    d = ccpf_parse(txt)
    CCPF["cache"][m["id"]] = (key, d)
    return d


def ccpf_list():
    """[{name, model, voice, tempo, desc, n}] sorted: the three of the factory first, then by name"""
    if not ccf_on():
        return []
    try:
        ccpf_ensure()
    except Exception as e:
        log_event("sys", "Chat with Claude: profiles not made (%s)" % type(e).__name__)
    root = _tz_load()
    if root is None:
        return []
    order = [x[0] for x in CCPF_DEFAULTS]
    out = []
    for m in ccpf_files():
        d = ccpf_read(m, root)
        if d is None:
            continue
        name = re.sub(r"\.(md|txt)$", "", m["name"], flags=re.I)
        first = next((ln.strip(" -*#\t") for ln in d["rules"].split("\n") if ln.strip(" -*#\t")), "")
        out.append({"name": name, "file": m["name"], "model": d["model"], "voice": d["voice"], "tempo": d["tempo"],
                    "desc": first[:90] + ("…" if len(first) > 90 else ""), "n": len(d["rules"].encode("utf-8"))})
    out.sort(key=lambda x: (order.index(x["name"]) if x["name"] in order else len(order), x["name"].lower()))
    return out[:CCPF_MAX]


def ccpf_get(name):
    """the profile by its name -> (shown name, parsed) or None"""
    name = str(name or "").strip()
    if not name or not ccf_on():
        return None
    for m in ccpf_files():
        if re.sub(r"\.(md|txt)$", "", m["name"], flags=re.I).lower() == name.lower():
            d = ccpf_read(m)
            return (m["name"], d) if d is not None else None
    return None


def ccpf_view():
    return {"list": ccpf_list(), "last": ccpf_last(False), "last_face": ccpf_last(True), "on": bool(ccm_on()), "folder": "%s/%s/%s" % (CCF_ROOT, CCM_RULES, CCPF_DIR)}


def ccpf_clean(name):
    s = re.sub(r"[\x00-\x1f\x7f]+", " ", str(name or "")).strip()[:120]
    return re.sub(r"\.(md|txt)$", "", s, flags=re.I)


def ccpf_set(cid, name, face=False):
    """the profile of a conversation (and the one for the next new conversation) -> (ok, English reason)"""
    name = ccpf_clean(name)
    if name and ccpf_get(name) is None:
        return False, "This profile does not exist (any more)."
    if cid:
        with CC["lock"]:
            c = cc_load(cid)
            if c is None:
                return False, "unknown conversation"
            c["profile"] = name
            ok_, why = cc_save(c)
            if not ok_:
                return False, why
    ccpf_memo_set(**({"last_face": name} if face else {"last": name}))
    return True, ""


# ---- the question: which profile -----------------------------------------------------------------------------------------------------
def ccpf_req():
    """(profile name or None, face) from the JSON of a request to /api/claude/… (None = the page sent none)"""
    try:
        from flask import has_request_context, request
        if has_request_context() and request.path.startswith("/api/claude/"):
            d = request.get_json(force=True, silent=True)
            if isinstance(d, dict):
                p = d.get("profile")
                return (ccpf_clean(p) if isinstance(p, str) else None), bool(d.get("face"))
    except Exception:
        pass
    return None, False


_cc_new_ccpf = cc_new


# wraps: cc_new (639zzzzk_claude_chat): a new conversation takes the chosen profile (or the last one)
def cc_new(model=""):                                          # + 639zzzzk_claude_zzzzzzz_profile
    c, why = _cc_new_ccpf(model)
    if c is not None:
        p = getattr(_CCPF_TL, "new", None)
        if p is None:
            p = ccpf_last(bool(getattr(_CCPF_TL, "face", False)))
        c["profile"] = p
        cc_save(c)
    return c, why


_cc_ask_ccpf = cc_ask


# wraps: cc_ask (639zzzzk_claude_chat … 639zzzzk_claude_zz_gesicht): the profile of the page for this conversation
def cc_ask(cid, q, files, model, *a, **k):                    # + 639zzzzk_claude_zzzzzzz_profile
    p, face = ccpf_req()
    face = bool(k.get("face")) if k.get("face") is not None else face
    if p is not None and p and ccpf_get(p) is None:
        p = ""                                                 # a profile that is gone: only the general rules
    if p is not None and cid:
        with CC["lock"]:
            c = cc_load(cid)
            if c is not None and c.get("profile") != p:
                c["profile"] = p
                cc_save(c)
    _CCPF_TL.new, _CCPF_TL.face = p, face
    try:
        return _cc_ask_ccpf(cid, q, files, model, *a, **k)
    finally:
        _CCPF_TL.new, _CCPF_TL.face = None, False


_ccm_collect_ccpf = ccm_collect


# wraps: ccm_collect (639zzzzk_claude_z_regeln): the rule text of the profile first; CCM_MAX for all together (the profile stays)
def ccm_collect():                                             # + 639zzzzk_claude_zzzzzzz_profile
    rules, mems, left = _ccm_collect_ccpf()
    pr = getattr(_CCPF_TL, "prof", None)
    if not pr or not pr[1]["rules"].strip():
        return rules, mems, left
    txt = pr[1]["rules"].strip()
    enc = txt.encode("utf-8")
    if len(enc) > CCM_MAX:
        txt = enc[:CCM_MAX].decode("utf-8", "ignore")
        enc = txt.encode("utf-8")
    it = {"kind": "rule", "name": "%s/%s" % (CCPF_DIR, pr[0]), "t": int(time.time()), "text": txt, "n": len(enc), "profile": True}
    total = len(enc) + sum(i["n"] for i in rules + mems)
    for x in sorted(rules + mems, key=lambda i: (i["t"], i["name"].lower())):
        if total <= CCM_MAX:
            break
        (rules if x in rules else mems).remove(x)
        left.append(x); total -= x["n"]
    return [it] + rules, mems, left


_cc_call_ccpf = cc_call


# wraps: cc_call (… 639zzzzk_claude_z_regeln): reads the profile of the conversation for the system text (ccm_collect, same thread)
def cc_call(j):                                                # + 639zzzzk_claude_zzzzzzz_profile
    pr = None
    try:
        c = cc_load(j.get("cid") or "")
        name = (c or {}).get("profile") or ""
        pr = ccpf_get(name) if name else None
        j["profile"] = name if pr else ""
    except Exception as e:
        log_event("sys", "Chat with Claude: profile not read (%s)" % type(e).__name__)
    _CCPF_TL.prof = pr
    try:
        return _cc_call_ccpf(j)
    finally:
        _CCPF_TL.prof = None


_cc_conv_view_ccpf = cc_conv_view


# wraps: cc_conv_view: the profile of the conversation for the page (None = made before profiles existed)
def cc_conv_view(c):                                           # + 639zzzzk_claude_zzzzzzz_profile
    v = _cc_conv_view_ccpf(c)
    v["profile"] = c.get("profile") if isinstance(c.get("profile"), str) else None
    return v


_cc_state_ccpf = cc_state


# wraps: cc_state: the profiles for the page
def cc_state():                                                # + 639zzzzk_claude_zzzzzzz_profile
    st = _cc_state_ccpf()
    try:
        st["profiles"] = ccpf_view()
    except Exception as e:
        log_event("sys", "Chat with Claude: profiles: %s" % type(e).__name__)
    return st


def _639zzzzk_claude_zzzzzzz_profile_routes(app, reply, body):  # + 639zzzzk_claude_zzzzzzz_profile: /api/claude/profile
    from flask import request, g

    @app.route("/api/claude/profile", methods=["GET", "POST"])
    def ccpf_api():
        d = body() if request.method == "POST" else {}
        L = norm_lang((d or {}).get("lang") or request.args.get("lang") or CFG.get("lang"))
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only the administrator can chat with Claude (not with an app key, not in operator mode).", L)}, 403)
        if request.method == "POST":
            if str(d.get("action") or "") != "set":
                return reply({"ok": False, "error": tr("unknown action", L)}, 400)
            ok_, err = ccpf_set(str(d.get("cid") or ""), d.get("name"), bool(d.get("face")))
            if not ok_:
                return reply({"ok": False, "error": tr(err, L)}, 400)
            log_event("web", "Chat with Claude: profile «%s» chosen" % (ccpf_clean(d.get("name")) or "-"))
        return reply({"ok": True, "profiles": ccpf_view()})


ROUTE_HOOKS.append(_639zzzzk_claude_zzzzzzz_profile_routes)  # Phase 2 (P8a): the web routes of this part, in part order (550)


# ---- texts (Deutsch, Français, Italiano, Rumantsch) ---------------------------------------------------------------------------------
CCPF_TX = {
    "Profile": ("Profil", "Profil", "Profilo", "Profil"),
    "Close": ("Schliessen", "Fermer", "Chiudi", "Serrar"),
    "Like Claude here": ("Wie Claude hier", "Comme Claude ici", "Come Claude qui", "Sco Claude qua"),
    "On the go": ("Unterwegs", "En route", "In giro", "Sin via"),
    "Speaking": ("Sprechen", "Parler", "Parlare", "Discurrer"),
    "No profile": ("Ohne Profil", "Sans profil", "Senza profilo", "Senza profil"),
    "Only the general rules": ("Nur die allgemeinen Regeln", "Seulement les règles générales", "Solo le regole generali", "Mo las reglas generalas"),
    "Choose the profile": ("Profil wählen", "Choisir le profil", "Scegli il profilo", "Tscherner il profil"),
    "Chat settings": ("Chat-Einstellungen", "Réglages de la discussion", "Impostazioni della chat", "Parameters dal chat"),
    "Show model, voice, tools and credit": ("Modell, Stimme, Werkzeuge und Guthaben zeigen", "Afficher modèle, voix, outils et crédit",
                                            "Mostra modello, voce, strumenti e credito", "Mussar model, vusch, utensils e credit"),
    "Fold away": ("Einklappen", "Replier", "Chiudi", "Serrar"),
    "Reading speed": ("Tempo", "Vitesse de lecture", "Velocità di lettura", "Sveltezza da leger"),
    "This profile does not exist (any more).": ("Dieses Profil gibt es (nicht mehr).", "Ce profil n’existe pas (plus).", "Questo profilo non esiste (più).",
                                                "Quest profil n’exista betg (pli)."),
    "Your own profiles: a .md file in the backpack «🤖 Claude/📏 Regeln/Profile» (head: modell, stimme, tempo, then ---, then the rules). Files directly in «📏 Regeln» apply to all profiles.": (
        "Eigene Profile: eine .md-Datei im Rucksack «🤖 Claude/📏 Regeln/Profile» (Kopf: modell, stimme, tempo, dann ---, dann die Regeln). Dateien direkt in «📏 Regeln» gelten für alle Profile.",
        "Tes propres profils : un fichier .md dans le sac à dos «🤖 Claude/📏 Regeln/Profile» (en-tête : modell, stimme, tempo, puis ---, puis les règles). Les fichiers directement dans «📏 Regeln» valent pour tous les profils.",
        "Profili tuoi: un file .md nello zaino «🤖 Claude/📏 Regeln/Profile» (intestazione: modell, stimme, tempo, poi ---, poi le regole). I file direttamente in «📏 Regeln» valgono per tutti i profili.",
        "Agens profils: ina datoteca .md en il satgados «🤖 Claude/📏 Regeln/Profile» (chau: modell, stimme, tempo, lura ---, lura las reglas). Datotecas directamain en «📏 Regeln» valan per tut ils profils."),
    "The rule text of a profile goes to Claude only with «📏 Rules and memories» (⚙️ Tools).": (
        "Der Regeltext eines Profils geht nur mit «📏 Regeln und Erinnerungen» (⚙️ Werkzeuge) an Claude.",
        "Le texte des règles d’un profil n’est envoyé à Claude qu’avec «📏 Règles et souvenirs» (⚙️ Outils).",
        "Il testo delle regole di un profilo va a Claude solo con «📏 Regole e ricordi» (⚙️ Strumenti).",
        "Il text da reglas d’in profil va mo cun «📏 Reglas e regordientschas» (⚙️ Utensils) a Claude."),
    "Profiles need the folder «🤖 Claude» in the digital backpack.": (
        "Profile brauchen den Ordner «🤖 Claude» im Digitalen Rucksack.", "Les profils nécessitent le dossier «🤖 Claude» dans le sac à dos numérique.",
        "I profili richiedono la cartella «🤖 Claude» nello zaino digitale.", "Ils profils dovran l’ordinatur «🤖 Claude» en il satgados digital."),
}
hx_register(CCPF_TX)
_CC_DE.update({_k: DE.get(_k, _k) for _k in CCPF_TX})

# ---- the manual: one point in «Chat with Claude» ------------------------------------------------------------------------------------
_HELP_CCPF = {
    "de": ('<li id="claude-profile"><b>Oben im Chat</b>: ☰ Gespräche und ＋ neues Gespräch links, ⛶ Vollbild und 🙂 Gesicht unten in der Knopfreihe. '
           'Die Zeile <b>«▸ 🧠 Modell · 💰 %»</b> klappt Modell, Vorlesen, Code / Internet, «Geht an …», Guthaben, «Sprache am Gerät» und '
           '«Werkzeuge» auf und zu (ab Werk zu, der Browser merkt es sich); zugeklappt stehen dort das Modell und das Guthaben mit kleinem Balken. '
           '<b>Profile</b> (🎭 Name ▾): ein Profil ist ein Regeltext mit Modell und Stimme / Tempo. Ab Werk «Wie Claude hier» (kurz, Ampel, '
           'Fragebögen, Kurzzeichen), «Unterwegs» (kurz, ganze Sätze, keine Fragebögen und Tabellen) und «Sprechen» (für das Gesicht, dort ab Werk '
           'gewählt: höchstens 3 kurze Sätze, kein Markdown, Tempo 1.15). Die Wahl gilt pro Gespräch, ein neues Gespräch nimmt die letzte. '
           'Eigene Profile: eine .md-Datei im Rucksack «🤖 Claude/📏 Regeln/Profile» mit einem kleinen Kopf (<code>modell: …</code>, '
           '<code>stimme: aus / Handy / Lautsprecher</code>, <code>tempo: 1.15</code>, dann <code>---</code>) und darunter den Regeln. '
           '«Standard» / «wie gewählt» lässt Modell / Stimme, wie sie sind. Dateien direkt in «📏 Regeln» gelten für alle Profile. Der Regeltext '
           'geht wie die Regeln mit «📏 Regeln und Erinnerungen» an Claude (zuerst, 20 KB zusammen); das Tempo gilt fürs Vorlesen am Handy.</li>'),
    "en": ('<li id="claude-profile"><b>At the top of the chat</b>: ☰ conversations and ＋ new conversation on the left, ⛶ full screen and 🙂 face '
           'below in the row of buttons. The row <b>«▸ 🧠 model · 💰 %»</b> folds model, reading aloud, code / internet, «Sent to …», credit, '
           '«Voice at the device» and «Tools» open and closed (closed by default, the browser remembers it); closed, it shows the model and the '
           'credit with a small bar. <b>Profiles</b> (🎭 name ▾): a profile is a rule text with a model and voice / speed. From the factory: «Wie '
           'Claude hier» (like Claude here: short, traffic light, questionnaires, short codes), «Unterwegs» (on the go: short, whole sentences, no '
           'questionnaires or tables) and «Sprechen» (speaking: for the face, chosen there by default – at most 3 short sentences, no Markdown, speed '
           '1.15). The choice holds per conversation, a new one takes the last. Own profiles: a .md file in the backpack «🤖 Claude/📏 Regeln/Profile» '
           'with a small head (<code>modell: …</code>, <code>stimme: aus / Handy / Lautsprecher</code>, <code>tempo: 1.15</code>, then '
           '<code>---</code>) and the rules below. «Standard» / «wie gewählt» leaves model / voice as they are. Files directly in «📏 Regeln» apply '
           'to all profiles. The rule text goes to Claude like the rules with «📏 Rules and memories» (first, 20 KB together); the speed applies to '
           'reading aloud on the phone.</li>'),
    "fr": ('<li id="claude-profile"><b>En haut</b> : ☰ et ＋ à gauche, ⛶ et 🙂 en bas dans la rangée de boutons. La ligne «▸ 🧠 modèle · 💰 %» '
           'replie modèle, voix, outils et crédit (replié par défaut, mémorisé). <b>Profils</b> (🎭 nom ▾) : texte de règles + modèle + voix / '
           'vitesse ; par défaut «Wie Claude hier», «Unterwegs» et «Sprechen» (pour le visage, vitesse 1.15). Choix par conversation. Profils à toi : '
           'fichier .md dans «🤖 Claude/📏 Regeln/Profile» (en-tête <code>modell</code>, <code>stimme</code>, <code>tempo</code>, puis '
           '<code>---</code>). Les fichiers directement dans «📏 Regeln» valent pour tous les profils.</li>'),
    "it": ('<li id="claude-profile"><b>In alto</b>: ☰ e ＋ a sinistra, ⛶ e 🙂 in basso nella fila dei pulsanti. La riga «▸ 🧠 modello · 💰 %» '
           'chiude e apre modello, voce, strumenti e credito (chiusa di serie, memorizzata). <b>Profili</b> (🎭 nome ▾): testo di regole + modello '
           '+ voce / velocità; di serie «Wie Claude hier», «Unterwegs» e «Sprechen» (per il volto, velocità 1.15). Scelta per conversazione. Profili '
           'tuoi: file .md in «🤖 Claude/📏 Regeln/Profile» (intestazione <code>modell</code>, <code>stimme</code>, <code>tempo</code>, poi '
           '<code>---</code>). I file direttamente in «📏 Regeln» valgono per tutti i profili.</li>'),
    "rm": ('<li id="claude-profile"><b>Sura</b>: ☰ e ＋ a sanestra, ⛶ e 🙂 sut en la retscha da buttuns. La lingia «▸ 🧠 model · 💰 %» serra ed '
           'avra model, vusch, utensils e credit (serrà da fabrica, memorisà). <b>Profils</b> (🎭 num ▾): text da reglas + model + vusch / '
           'sveltezza; da fabrica «Wie Claude hier», «Unterwegs» e «Sprechen» (per la fatscha, sveltezza 1.15). Tscherna per discurs. Agens '
           'profils: datoteca .md en «🤖 Claude/📏 Regeln/Profile» (chau <code>modell</code>, <code>stimme</code>, <code>tempo</code>, lura '
           '<code>---</code>). Datotecas directamain en «📏 Regeln» valan per tut ils profils.</li>'),
}


def _help_ccpf(doc, lang):
    if 'id="claude-profile"' in doc or not _HELP_CCPF.get(lang):
        return doc
    i = doc.find('<section id="claude-chat"')
    k = doc.find("</ul>", i) if i >= 0 else -1
    return doc[:k] + _HELP_CCPF[lang] + doc[k:] if k > 0 else doc


_hp_en_ccpf = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_ccpf > 0:
    HELP_PAGE = _help_ccpf(HELP_PAGE[:_hp_en_ccpf], "de") + _help_ccpf(HELP_PAGE[_hp_en_ccpf:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_ccpf(HELP_X[_L], _L)


# ---- self-test (no network, no backpack) ----------------------------------------------------------------------------------------------
def ccpf_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in CCPF_TX), "texts in 5 languages"
    assert not any("ß" in x for v in CCPF_TX.values() for x in v) and not any("ß" in d[4].replace("«ß»", "") for d in CCPF_DEFAULTS), "Swiss German: no ß"
    p = ccpf_parse(ccpf_text("claude-sonnet-5-5", "Handy", "1.15", "- kurz\n- ss"))
    assert p == {"model": "claude-sonnet-5-5", "voice": "phone", "tempo": 1.15, "rules": "- kurz\n- ss"}, p
    p = ccpf_parse(ccpf_text("Standard", "wie gewählt", "1.0", CCPF_RULES_ALL))
    assert p["model"] == "" and p["voice"] == "" and p["tempo"] == 1.0 and p["rules"].startswith("- Antworte auf Deutsch") and "Kurzzeichen" in p["rules"]
    assert ccpf_parse("---\nstimme: Lautsprecher\ntempo: 9\n---\nText")["voice"] == "pi" and ccpf_parse("tempo: 9\n\nText")["tempo"] == 2.0
    assert ccpf_parse("Ton: freundlich\nkurz")["rules"] == "Ton: freundlich\nkurz", "an unknown head word is rule text"
    assert ccpf_parse("modell: ../x y\n---\nA")["model"] == "", "only a valid model name"
    assert ccpf_clean("Unterwegs.md") == "Unterwegs" and ccpf_clean("a\x00b") == "a b"
    for r in ("view", "family", "kid", "custom"):
        assert not role_allows(r, "/api/claude/profile", "GET", {}), "only the administrator"
    assert "/api/claude/profile" in APPKEY_DENY_PATHS and "/api/claude/profile" in LOCK_DENY_PATHS
    assert 'id="cc-prof-btn"' in CLAUDE_CHAT_PAGE and 'id="cc-sum"' in CLAUDE_CHAT_PAGE and 'id="cc-face-btn"' not in CLAUDE_CHAT_PAGE \
        and 'id="cc-full"' not in CLAUDE_CHAT_PAGE and 'id="claude-profile"' in HELP_PAGE
    return "profile files (head, rules), three of the factory, rights, page, texts"


SELFTEST_EXTRA.append(("Chat with Claude: profiles (639zzzzk_claude_zzzzzzz_profile)", ccpf_selftest))
'''
zd_exec(CLAUDE_PROFILE_PY, '639zzzzk_claude_zzzzzzz_profile.py')
