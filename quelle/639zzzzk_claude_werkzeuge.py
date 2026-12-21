#@ MoveEye – Teil 639zzzzk_claude_werkzeuge: «Chatten mit Claude» – Werkzeuge NUR für den Rucksack-Ordner «🤖 Claude» (auflisten, lesen, NEUE Dateien anlegen; überschreiben nur nach «So sei es», löschen nie) und Code-Ausführung in der Sandbox von Anthropic (nie auf dem Pi; Dateien hin über die Files API, Ergebnisse als neue Dateien in den Ordner). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm
#@ Einstieg: _639zzzzk_claude_werkzeuge_routes() (ROUTE_HOOKS: /api/claude/tools (POST)), ccf_tool_defs(), ccf_view(), ccf_view_all() + Haken-Liste CC_VIEW_HOOKS, ccf_act(),
#@    Haken-Liste CC_TOOL_HOOKS (weitere Werkzeuge: ccf_hook_tools(), Ausführung am Ende von ccf_run_tool)
#@ Überschreibt: _cc_call_once (639zzzzk_claude_chat), cc_ask (639zzzzk_claude_chat), cc_call (639zzzzk_claude_chat),
#@    cc_delete (639zzzzk_claude_chat), cc_load (639zzzzk_claude_chat), cc_messages (639zzzzk_claude_chat), cc_state (639zzzzk_claude_sprache),
#@    tausch_list (639zzzn), tausch_mkdir (639zzc), tausch_rmdir (639zzc)
#@ Startet: –
#@ Tests: werkzeuge/claude_ordner_test.py, werkzeuge/claude_regeln_test.py, werkzeuge/claude_vorschau_test.py, werkzeuge/claude_werkzeuge_test.py,
#@    werkzeuge/dateimanager_test.py, werkzeuge/schliessen_alle_test.py, bkfrag_selftest, bks_selftest, ccf_selftest
#@ Entscheide: Ordner «🤖 Claude» im Rucksack und Werkzeuge für den Chat, nur Administrator (Besitzer 03.12.2026, Stufen 5 und 6)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (03.12.2026, Stufen 5 und 6 von «Chatten mit Claude»):
#  Ordner     im Digitalen Rucksack (Teil 639zzc) unter «Für alle»: «🤖 Claude», Unterordner als «🤖 Claude › a › b» (der Rucksack kennt
#             eine Ebene Ordner; der Name zeigt den Pfad). Ab Werk angelegt (sobald der Rucksack geöffnet oder ein Werkzeug benutzt wird).
#             Grenzen: claude_files_mb (ab Werk 500 MB) für alle Dateien darin, claude_file_mb (ab Werk 10 MB) pro Datei, dazu die
#             Grenzen des Rucksacks (_tz_extra_room). Dateien von Claude: Besitzer «admin», Name «Claude», Protokoll «web».
#  Werkzeuge  (Text-Chat und Sprache, nur Administrator wie der ganze Chat): backpack_list, backpack_read (Text, PDF als Text mit
#             pdftotext, Bilder als Bild - nur Format Anthropic), backpack_write (nur .txt / .md / .csv, nur NEUE Dateien; gibt es die
#             Datei schon, merkt sich MoveEye den Auftrag und überschreibt erst, wenn die NÄCHSTE Nachricht des Benutzers in diesem
#             Gespräch die Formel ist - blinki_confirm, ab Werk «So sei es» - geprüft im Code, nie von der Cloud). Löschen gibt es
#             nicht. Pfade: nur relative Teile ohne «..», «.», «\», «/» am Anfang, Steuerzeichen; jeder Teil muss den Namensregeln
#             des Rucksacks genügen (tausch_clean_name ändert nichts); die Datei auf der Karte darf kein Symlink sein und muss in
#             <Rucksack>/f liegen. Keine anderen Ordner, keine MoveEye-Daten, keine Steuerung.
#  Code       Schalter claude_code_on (ab Werk an; nur Format «Anthropic Messages», sonst ausgegraut): Werkzeug code_execution
#             (CCX_TOOL_TYPES, neueste zuerst; lehnt der Dienst sie ab, die nächste, dann ohne). Kein Beta-Kopf nötig (Doku 12/2026);
#             die Files API geht ebenso ohne «files-api-2025-04-14» (der Kopf wählt nur noch die alten Antwortformen). Container
#             pro Gespräch weiter (c["container"]; abgelaufen = ohne nochmals). pause_turn: die Antwort unverändert zurück, weiter.
#             backpack_to_sandbox lädt eine Datei des Ordners hoch (POST /v1/files) und hängt sie als container_upload an; am Ende
#             der Antwort löscht MoveEye seine eigenen Uploads wieder (DELETE /v1/files/<id>). Dateien, die der Code in
#             $OUTPUT_DIR legt (file_id im Ergebnis), holt MoveEye (GET /v1/files/<id>, /content) und legt sie als NEUE Dateien in
#             «🤖 Claude» (Grenzen, Programme abgelehnt wie im Rucksack). Im Chat aufklappbar: Code, Ausgabe, Fehler, Dateien.
#  Kosten     nur ein Hinweis mit Link zur Doku (keine Zahlen im Programm).
#  Denken     (03.12.2026, Fehler 400 «messages.N.content.0.thinking: each thinking block must contain thinking»): Claude 5 denkt ab
#             Werk (display «omitted»: thinking leer, der Inhalt steckt verschlüsselt in «signature», die als signature_delta kommt).
#             MoveEye sammelte nur text / input_json und schickte in der Werkzeug-Schleife thinking-Blöcke ohne signature zurück.
#             Jetzt: thinking + thinking_delta + signature_delta und redacted_thinking (data) vollständig gesammelt und unverändert in
#             derselben Antwort zurück (ccf_clean_blocks); fehlt einem Block etwas (abgebrochener Stream), gehen ALLE thinking-Blöcke
#             dieser Nachricht weg (nie nur ein Teil), leere Text-Blöcke auch. Frühere Antworten gehen nur als Text mit (erlaubt).
#             ccf_clean_msgs prüft vor jeder Anfrage alles, cc_load repariert gespeicherte Blöcke.
#  Paare      (4.40.x, Fehler 400 beim Besitzer «messages.19: `bash_code_execution` tool use with id … was found without a corresponding
#             result», davor «Code ausführen geht mit diesem Modell nicht» mit claude-sonnet-5-5): nach pause_turn kam die Fortsetzung
#             als ZWEITE Assistenten-Nachricht in den Verlauf (der server_tool_use in der ersten, sein Ergebnis in der zweiten); die
#             API verlangt beide in derselben Nachricht. Der Fehlertext enthält «code_execution» - darum hielt MoveEye ihn für «diese
#             Werkzeug-Version geht nicht», fiel auf die ältere Version und dann ganz ohne Code zurück (falscher Hinweis), der Verlauf
#             blieb kaputt. Jetzt: die Fortsetzung wird an die pausierte Nachricht angehängt (_ccx_add_assistant); vor JEDER Anfrage
#             (_cc_call_once) prüft ccx_fix_msgs alle Paare: aufeinanderfolgende Assistenten-Nachrichten zusammen, server_tool_use ohne
#             Ergebnis (ausser am Ende der letzten, pausierten Nachricht) und Ergebnisse ohne Aufruf -> kurzer Text, tool_use ohne
#             tool_result in der nächsten Nachricht ebenso; Server-Werkzeug-Blöcke eines Werkzeugs, das nicht mehr mitgeht (Code / Web
#             abgelehnt), oder nach einem Wechsel der Code-Version -> Text-Zusammenfassung. Zurückfallen nur, wenn der Dienst das
#             Werkzeug selbst nennt (Typ «code_execution_…» oder «tools.N»); ein 400 zu fehlenden Ergebnissen = einmal reparieren
#             und nochmals. cc_load repariert gespeicherte Blöcke ebenso.
# Test: werkzeuge/claude_werkzeuge_test.py (Ersatz-Cloud mit tool_use / server_tool_use / *_tool_result / pause_turn, Files API),
#       werkzeuge/claude_vorschau_test.py (thinking + tool_use, leere Blöcke = 400 wie die echte API).
# ----------------------------------------------------------------------------
_CCF_KEYS = {"claude_files_on": True, "claude_files_mb": 500, "claude_file_mb": 10, "claude_code_on": True}
USER_SETTINGS_DENY.update(_CCF_KEYS); APPKEY_DENY_KEYS.update(_CCF_KEYS)
CLAUDE_WERKZEUGE_PY = r'''import base64 as _ccfb64
CCF_DEF = dict(_CCF_KEYS)
for _k, _v in CCF_DEF.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v)
    if "FACTORY_CFG" in globals():
        FACTORY_CFG.setdefault(_k, _v)
CCF_ROOT = "🤖 Claude"
CCF_SEP = " › "
CCF_WRITE_EXT = ("txt", "md", "csv", "svg", "json")
CCF_TEXT_EXT = {"txt", "md", "csv", "tsv", "json", "log", "xml", "yaml", "yml", "ini", "toml", "conf", "cfg", "gpx", "kml", "html", "htm", "srt", "vtt",
                "svg", "css", "js", "py", "sh", "geojson", "ics", "vcf", "sql", "rst", "tex"}
CCF_IMG = {"jpg": "image/jpeg", "jpeg": "image/jpeg", "png": "image/png", "gif": "image/gif", "webp": "image/webp"}
CCF_TEXT_CHARS = 100000                     # what one read gives Claude at most
CCF_READ_MAX = 25 * 1024 * 1024             # a file MoveEye reads at all (PDF)
CCF_ROUNDS = 10                             # requests for one answer (tools, pause_turn)
CCF_PENDING_S = 300.0                       # an open «overwrite?» waits this long for the phrase
CCF_DEPTH = 8                               # subfolders below «🤖 Claude»
CCF_TRASH = "🗑"                             # «🤖 Claude/🗑»: what Claude deletes lands here; only the owner empties it (in the backpack)
CCF_PENDING_MAX = 20                        # actions one «So sei es» confirms
CCF_FOLDER_MAX = 240                        # whole folder name «🤖 Claude › a › b» (the API takes 300)
CCX_TOOL_TYPES = ("code_execution_20260521", "code_execution_20250825")
CCX_FILES_BETA = ""                         # the Files API needs no beta header any more (12/2026)
CCX_PRICE_URL = "https://platform.claude.com/docs/en/agents-and-tools/tool-use/code-execution-tool"
_CCX_FID = re.compile(r"^[A-Za-z0-9_\-]{6,120}$")
CCF = {"lock": threading.RLock(), "pending": {}}
CCF_SYS = (" You have tools for ONE folder of the user's digital backpack, «🤖 Claude» (list, read, create new text files, create subfolders; "
           "move / rename and delete; paths like «notes/2026/list.md»). These tools reach no other folder (other tools may read more, if switched on) and cannot control MoveEye. Overwriting, "
           "moving and deleting happen only after the user confirms with a phrase in the next message; deleted files go to the trash «🗑» "
           "(you can restore them with backpack_move, but never empty the trash). Read text files (also SVG, JSON, HTML, code) "
           "directly with backpack_read. After using tools, always finish the SAME answer with the actual result - never stop after only "
           "announcing what you will do.")
CCF_MAX_TOKENS = 16000                      # one request with tools (thinking + code + files count too; 4096 cut answers after the code)
CCX_SYS = (" You can run code in Anthropic's sandbox (code_execution). To give the user a file, save it in $OUTPUT_DIR: MoveEye stores it "
           "as a new file in the folder «🤖 Claude» (or in the subfolder chosen with backpack_output_folder). backpack_to_sandbox loads a file of that folder into the sandbox - only when "
           "code must process it; use the sandbox only to compute or to make files.")
CCF_PATHS = ("/api/claude/tools",)
CC_PATHS = tuple(CC_PATHS) + CCF_PATHS
APPKEY_DENY_PATHS.update(CCF_PATHS)
LOCK_DENY_PATHS.update(CCF_PATHS)


def ccf_on():
    return bool(CFG.get("claude_files_on", True)) and bool(CFG.get("tausch_on", True))


def ccx_on():
    return bool(CFG.get("claude_code_on", True)) and blinki_cloud_fmt() == "anthropic"


def ccf_mb(key, lo, hi):
    try:
        return max(lo, min(hi, int(CFG.get(key) or CCF_DEF[key])))
    except (TypeError, ValueError):
        return CCF_DEF[key]


# ---- the folder in the backpack -----------------------------------------------------------------------------------------------------
def ccf_is_mine(folder):
    folder = str(folder or "")
    return folder == CCF_ROOT or folder.startswith(CCF_ROOT + CCF_SEP)


def ccf_folder(dirs):
    n = CCF_ROOT + "".join(CCF_SEP + d for d in dirs)
    return n if len(n) <= CCF_FOLDER_MAX else None


def ccf_split(path, want_file=True):
    """a path of Claude -> ([folders], file name or "") or (None, English reason). Only inside «🤖 Claude», nothing else"""
    raw = str(path if path is not None else "")
    if len(raw) > 300 or any(ord(ch) < 32 or ord(ch) == 127 for ch in raw) or "\\" in raw:
        return None, "This path is not allowed."
    p = raw.strip()
    for pre in (CCF_ROOT + "/", "Claude/", "./"):
        if p.startswith(pre):
            p = p[len(pre):]
    if p in (CCF_ROOT, "Claude", "."):
        p = ""
    if p.startswith(("/", "~")) or re.match(r"^[A-Za-z]:", p):
        return None, "Only paths inside the folder «🤖 Claude» are allowed."
    p = p.rstrip("/") if not want_file else p
    segs = p.split("/") if p else []
    for s in segs:
        if s in ("", ".", "..") or "›" in s:
            return None, "This path is not allowed."
        n, _why = tausch_clean_name(s)
        if n != s:
            return None, "This path is not allowed."
    if want_file:
        if not segs:
            return None, "The path needs a file name."
        dirs, name = segs[:-1], segs[-1]
    else:
        dirs, name = segs, ""
    if len(dirs) > CCF_DEPTH or ccf_folder(dirs) is None:
        return None, "The folder path is too long."
    return (dirs, name), ""


def ccf_ensure():
    """the folder «🤖 Claude» exists in the backpack (made by the administrator)"""
    if not ccf_on():
        return False
    root = _tz_load()
    if root is None:
        return False
    with TZ["lock"]:
        if any(x["name"] == CCF_ROOT for x in TZ["folders"]):
            return True
        if len(TZ["folders"]) >= TZ_MAX_FOLDERS:
            return False
        TZ["folders"].append({"name": CCF_ROOT, "by": "admin", "by_name": "Claude", "t": int(time.time())})
        TZ["folders"].sort(key=lambda x: x["name"].lower())
        _tz_folders_save(root)
    log_event("web", "Digital backpack: folder «%s» created" % CCF_ROOT)
    return True


def _ccf_mkdirs(root, dirs, who="Claude"):
    for k in range(1, len(dirs) + 1):
        n = ccf_folder(dirs[:k])
        if n is None:
            return "The folder path is too long."
        if not any(x["name"] == n for x in TZ["folders"]):
            if len(TZ["folders"]) >= TZ_MAX_FOLDERS:
                return "Too many folders in the digital backpack."
            TZ["folders"].append({"name": n, "by": "admin", "by_name": who, "t": int(time.time())})
    TZ["folders"].sort(key=lambda x: x["name"].lower())
    _tz_folders_save(root)
    return ""


def ccf_mkdir(path, who="Claude"):
    """(ok, English message, shown path) - a subfolder of «🤖 Claude» (parents are made); an existing one is fine"""
    if not ccf_on():
        return False, "The folder «🤖 Claude» is switched off.", ""
    r, why = ccf_split(path, want_file=False)
    if r is None:
        return False, why, ""
    dirs = r[0]
    if not dirs:
        return False, "The path needs a folder name.", ""
    if dirs[:1] == [CCF_TRASH]:
        return False, "Only the owner empties the trash «🗑» - nothing can be put into it.", ""
    ccf_ensure()
    root = _tz_load()
    if root is None:
        return False, "The digital backpack is not available (storage missing).", ""
    show = ccf_show(dirs)
    with TZ["lock"]:
        if any(x["name"] == ccf_folder(dirs) for x in TZ["folders"]):
            return True, "exists", show
        err = _ccf_mkdirs(root, dirs, who)
    if err:
        return False, err, ""
    log_event("web", "Digital backpack: %s created the folder «%s/%s»" % (who, CCF_ROOT, show))
    return True, "created", show


def ccf_plan_move(path, to):
    """(ok, English message, info {src, dst}) - only checked, nothing changes (that comes after «So sei es»)"""
    if not ccf_on():
        return False, "The folder «🤖 Claude» is switched off.", {}
    r1, why = ccf_split(path)
    if r1 is None:
        return False, why, {}
    r2, why = ccf_split(to)
    if r2 is None:
        return False, why, {}
    if r2[0][:1] == [CCF_TRASH]:
        return False, "Use backpack_delete to put a file into the trash.", {}
    if tausch_blocked(r2[1]):
        return False, "Programs and scripts are not stored (rule of the digital backpack).", {}
    if _tz_load() is None:
        return False, "The digital backpack is not available (storage missing).", {}
    src, dst = ccf_show(*r1), ccf_show(*r2)
    if ccf_find(ccf_folder(r1[0]), r1[1]) is None:
        return False, "No such file in «🤖 Claude».", {}
    old = ccf_find(ccf_folder(r2[0]), r2[1])
    if old is not None and src.lower() != dst.lower():
        return False, "There is already a file with this name - choose another one.", {}
    if src == dst:
        return False, "The file is already there.", {}
    return True, "", {"src": src, "dst": dst}


def ccf_do_move(path, to, who="Claude"):
    ok_, msg, info = ccf_plan_move(path, to)
    if not ok_:
        return ok_, msg, info
    (d1, n1), (d2, n2) = ccf_split(path)[0], ccf_split(to)[0]
    root = _tz_load()
    with TZ["lock"]:
        m = ccf_find(ccf_folder(d1), n1)
        e2 = _ccf_mkdirs(root, d2, who) if d2 else ""
        if m is None or e2:
            return False, e2 or "No such file in «🤖 Claude».", {}
        m.update(folder=ccf_folder(d2), name=n2)
        m.pop("trash_from", None)
        try:
            _tz_write_json(os.path.join(root, "f", m["id"] + ".json"), m)
        except OSError as e:
            return False, "The storage cannot be written to (%s)." % e.__class__.__name__, {}
    log_event("web", "Digital backpack: %s moved «%s/%s» to «%s/%s»" % (who, CCF_ROOT, info["src"], CCF_ROOT, info["dst"]))
    return True, "moved", dict(info, fid=m["id"], link="/tausch/dl/" + m["id"])


def ccf_plan_delete(path):
    """(ok, English message, info {kind: file|dir, path}) - a file (not in the trash) or an EMPTY subfolder; only checked"""
    if not ccf_on():
        return False, "The folder «🤖 Claude» is switched off.", {}
    raw = str(path or "").strip()
    r, why = ccf_split(raw.rstrip("/"), want_file=False)
    if r is None:
        return False, why, {}
    dirs = r[0]
    if _tz_load() is None:
        return False, "The digital backpack is not available (storage missing).", {}
    if dirs[:1] == [CCF_TRASH]:
        return False, "Only the owner empties the trash «🗑» (in the digital backpack).", {}
    if dirs and not raw.endswith("/") and ccf_find(ccf_folder(dirs[:-1]), dirs[-1]) is not None:
        return True, "", {"kind": "file", "path": ccf_show(dirs[:-1], dirs[-1])}
    fo = ccf_folder(dirs)
    with TZ["lock"]:
        if not dirs or not any(x["name"] == fo for x in TZ["folders"]):
            return False, "No such file or folder in «🤖 Claude».", {}
        if _ccf_has_subs(fo) or any(m["area"] == "all" and m.get("folder") == fo for m in TZ["files"].values()):
            return False, "The folder is not empty - only empty folders can be deleted.", {}
    return True, "", {"kind": "dir", "path": ccf_show(dirs)}


def ccf_do_delete(path, who="Claude"):
    ok_, msg, info = ccf_plan_delete(path)
    if not ok_:
        return ok_, msg, info
    root = _tz_load()
    segs = info["path"].split("/")
    with TZ["lock"]:
        if info["kind"] == "dir":
            fo = ccf_folder(segs)
            TZ["folders"] = [x for x in TZ["folders"] if x["name"] != fo]
            _tz_folders_save(root)
            log_event("web", "Digital backpack: %s deleted the empty folder «%s/%s»" % (who, CCF_ROOT, info["path"]))
            return True, "deleted", info
        m = ccf_find(ccf_folder(segs[:-1]), segs[-1])
        e2 = _ccf_mkdirs(root, [CCF_TRASH], who)
        if m is None or e2:
            return False, e2 or "No such file in «🤖 Claude».", {}
        tf = ccf_folder([CCF_TRASH])
        n = _tz_unique(m["name"], "all", tf, "admin")
        m.update(folder=tf, name=n, trash_from=info["path"], trash_t=int(time.time()))
        try:
            _tz_write_json(os.path.join(root, "f", m["id"] + ".json"), m)
        except OSError as e:
            return False, "The storage cannot be written to (%s)." % e.__class__.__name__, {}
    log_event("web", "Digital backpack: %s moved «%s/%s» to the trash «%s/%s»" % (who, CCF_ROOT, info["path"], CCF_ROOT, CCF_TRASH + "/" + n))
    return True, "trash", dict(info, dst=CCF_TRASH + "/" + n, fid=m["id"], link="/tausch/dl/" + m["id"])


def ccf_ask(j, item):
    """remember an action for «So sei es» (one list per conversation, at most CCF_PENDING_MAX)"""
    with CCF["lock"]:
        lst = CCF["pending"].get(j["cid"])
        if not isinstance(lst, list) or (lst and time.time() - lst[0]["t"] > CCF_PENDING_S):
            lst = []
        if len(lst) >= CCF_PENDING_MAX:
            return False
        lst.append(dict(item, t=time.time()))
        CCF["pending"][j["cid"]] = lst
    return True


def ccf_ask_say(j, what):
    ph = bks_phrase_say(j.get("lang")) if "bks_phrase_say" in globals() else "So sei es"
    return ("NOTHING was %s yet. MoveEye does it only if the user's next message is exactly the phrase «%s». Tell the user this in one short "
            "sentence (several actions can wait for the same phrase)." % (what, ph))


def ccf_find(folder, name):
    with TZ["lock"]:
        return next((m for m in TZ["files"].values() if m["area"] == "all" and m.get("folder", "") == folder and m["name"].lower() == name.lower()), None)


def ccf_bin(root, m):
    """the file on the card - None when it is a link or lies outside the backpack"""
    fdir = os.path.join(root, "f")
    p = os.path.join(fdir, m["id"] + ".bin")
    try:
        if os.path.islink(fdir) or os.path.islink(p) or not os.path.isfile(p):
            return None
        if os.path.realpath(p) != os.path.join(os.path.realpath(fdir), m["id"] + ".bin"):
            return None
    except OSError:
        return None
    return p


def ccf_usage():
    with TZ["lock"]:
        return sum(m["size"] for m in (TZ["files"] or {}).values() if m["area"] == "all" and ccf_is_mine(m.get("folder")))


def ccf_room(n):
    """"" = n more bytes fit (file, folder, backpack)"""
    if n > ccf_mb("claude_file_mb", 1, 200) * 1024 * 1024:
        return "The file is too big for the folder «🤖 Claude»."
    if ccf_usage() + n > ccf_mb("claude_files_mb", 10, 20000) * 1024 * 1024:
        return "The folder «🤖 Claude» is full."
    return _tz_extra_room(n, "admin", "en")


def ccf_show(dirs, name=""):
    return "/".join(list(dirs) + ([name] if name else []))


def ccf_list(path):
    if not ccf_on():
        return False, "The folder «🤖 Claude» is switched off."
    r, why = ccf_split(path, want_file=False)
    if r is None:
        return False, why
    dirs, _n = r
    ccf_ensure()
    if _tz_load() is None:
        return False, "The digital backpack is not available (storage missing)."
    fo = ccf_folder(dirs)
    with TZ["lock"]:
        if fo != CCF_ROOT and not any(x["name"] == fo for x in TZ["folders"]):
            return False, "This folder does not exist."
        pre = fo + CCF_SEP
        subs = sorted({x["name"][len(pre):].split(CCF_SEP)[0] for x in TZ["folders"] if x["name"].startswith(pre)})
        files = sorted((m for m in TZ["files"].values() if m["area"] == "all" and m.get("folder", "") == fo), key=lambda m: m["name"].lower())
    out = ["Folder «%s»:" % ("/".join([CCF_ROOT] + dirs))]
    out += ["  %s/" % s for s in subs]
    out += ["  %s (%d bytes, %s)" % (m["name"], m["size"], time.strftime("%Y-%m-%d %H:%M", time.localtime(m.get("ed_t") or m.get("t") or 0))) for m in files]
    if not subs and not files:
        out.append("  (empty)")
    return True, "\n".join(out[:400])


def ccf_read(path, fmt):
    """(ok, content for the tool result - text or [blocks], English reason / note)"""
    if not ccf_on():
        return False, "The folder «🤖 Claude» is switched off."
    r, why = ccf_split(path)
    if r is None:
        return False, why
    dirs, name = r
    root = _tz_load()
    m = ccf_find(ccf_folder(dirs), name) if root else None
    if m is None:
        return False, "No such file in «🤖 Claude»: %s" % ccf_show(dirs, name)
    p = ccf_bin(root, m)
    if p is None:
        return False, "This file cannot be read."
    if m["size"] > CCF_READ_MAX:
        return False, "This file is too big to read."
    ext = tausch_ext(m["name"])
    if ext in CCF_IMG:
        if fmt != "anthropic":
            return False, "Pictures can only be read with the format «Anthropic Messages»."
        with open(p, "rb") as f:
            raw = f.read()
        typ = CCF_IMG[ext]
        if len(raw) > 3 * 1024 * 1024 or not raw.startswith(CC_IMG_TYPES.get(typ, b"")):
            a = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
            if a is None:
                return False, "The picture could not be read."
            k = min(1.0, 1568.0 / max(a.shape[:2]))
            if k < 1.0:
                a = cv2.resize(a, (max(1, int(a.shape[1] * k)), max(1, int(a.shape[0] * k))), interpolation=cv2.INTER_AREA)
            raw = cv2.imencode(".jpg", a, [int(cv2.IMWRITE_JPEG_QUALITY), 85])[1].tobytes(); typ = "image/jpeg"
        return True, [{"type": "image", "source": {"type": "base64", "media_type": typ, "data": _ccfb64.b64encode(raw).decode()}},
                      {"type": "text", "text": "Picture «%s»" % ccf_show(dirs, name)}]
    if ext == "pdf":
        exe = pdf_which("pdftotext") if "pdf_which" in globals() else shutil.which("pdftotext")
        if not exe:                                       # 639zzzzzzzp: a clear note for Claude + the card «Set up PDF reading» in the chat
            return False, pdf_missing_note() if "pdf_missing_note" in globals() else "PDF needs pdftotext on the device (sudo apt install poppler-utils)."
        try:
            rr = subprocess.run([exe, "-layout", "-l", "200", p, "-"], capture_output=True, timeout=90, stdin=subprocess.DEVNULL)
        except (OSError, subprocess.SubprocessError):
            return False, "The PDF could not be read."
        txt = (rr.stdout or b"").decode("utf-8", "replace")
        if rr.returncode != 0 and not txt.strip():
            return False, "The PDF could not be read."
    elif ext in CCF_TEXT_EXT:
        with open(p, "rb") as f:
            txt = f.read(CCF_TEXT_CHARS * 4 + 1).decode("utf-8", "replace")
    else:
        return False, "This file type cannot be read (text, PDF and pictures only)."
    cut = len(txt) > CCF_TEXT_CHARS
    txt = txt[:CCF_TEXT_CHARS]
    return True, "File «%s»%s:\n%s" % (ccf_show(dirs, name), " (only the beginning)" if cut else "", txt)


def ccf_write(path, content, overwrite_ok=False, who="Claude"):
    """(ok, English message, info) - only .txt / .md / .csv; an existing file only with overwrite_ok (after the phrase); info {fid, path, link, exists}"""
    if not ccf_on():
        return False, "The folder «🤖 Claude» is switched off.", {}
    r, why = ccf_split(path)
    if r is None:
        return False, why, {}
    dirs, name = r
    if dirs[:1] == [CCF_TRASH]:
        return False, "Only the owner empties the trash «🗑» - nothing can be put into it.", {}
    if tausch_ext(name) not in CCF_WRITE_EXT:
        return False, "Only .txt, .md, .csv, .svg and .json files can be written.", {}
    if not isinstance(content, str):
        return False, "invalid value", {}
    enc = content.encode("utf-8")
    ccf_ensure()
    root = _tz_load()
    if root is None:
        return False, "The digital backpack is not available (storage missing).", {}
    fo = ccf_folder(dirs)
    old = ccf_find(fo, name)
    show = ccf_show(dirs, name)
    if old is not None and not overwrite_ok:
        return False, "exists", {"exists": True, "path": show}
    err = ccf_room(len(enc) - (old["size"] if old else 0))
    if err:
        return False, err, {}
    with TZ["lock"]:
        e2 = _ccf_mkdirs(root, dirs)
        if e2:
            return False, e2, {}
        try:
            if old is not None:
                p = ccf_bin(root, old)
                if p is None:
                    return False, "This file cannot be written.", {}
                tmp = p + ".tmp"
                with open(tmp, "wb") as f:
                    f.write(enc)
                os.replace(tmp, p)
                old.update(size=len(enc), ed_name=who, ed_t=int(time.time()), ver=int(old.get("ver") or 1) + 1)
                _tz_write_json(os.path.join(root, "f", old["id"] + ".json"), old)
                m = old
            else:
                fid = secrets.token_hex(8)
                m = {"id": fid, "name": name, "area": "all", "folder": fo, "owner": "admin", "owner_name": who, "size": len(enc),
                     "t": int(time.time()), "kind": tausch_type(name)[1], "thumb": False, "ver": 1}
                with open(os.path.join(root, "f", fid + ".bin"), "wb") as f:
                    f.write(enc)
                _tz_write_json(os.path.join(root, "f", fid + ".json"), m)
                TZ["files"][fid] = m
        except OSError as e:
            return False, "The storage cannot be written to (%s)." % e.__class__.__name__, {}
    log_event("web", "Digital backpack: %s %s «%s/%s» (%d bytes)" % (who, "overwrote" if old is not None else "created", CCF_ROOT, show, len(enc)))
    return True, ("overwritten" if old is not None else "created"), {"fid": m["id"], "path": show, "link": "/tausch/dl/" + m["id"]}


def ccf_save_bytes(name, data, who="Claude", dirs=()):
    """a file the sandbox made -> a NEW file in «🤖 Claude» (a free name; programs refused like in the backpack)"""
    n, why = tausch_clean_name(name or "datei")
    if n is None:
        return False, why, {}
    if tausch_blocked(n) or tausch_magic_exec(data[:8]):
        return False, "Programs and scripts are not stored (rule of the digital backpack).", {}
    err = ccf_room(len(data))
    if err:
        return False, err, {}
    ccf_ensure()
    root = _tz_load()
    if root is None:
        return False, "The digital backpack is not available (storage missing).", {}
    dirs = list(dirs or [])
    fo = ccf_folder(dirs) or CCF_ROOT
    with TZ["lock"]:
        if fo != CCF_ROOT and not any(x["name"] == fo for x in TZ["folders"]):
            e2 = _ccf_mkdirs(root, dirs, who)
            if e2:
                return False, e2, {}
        n = _tz_unique(n, "all", fo, "admin")
        fid = secrets.token_hex(8)
        m = {"id": fid, "name": n, "area": "all", "folder": fo, "owner": "admin", "owner_name": who, "size": len(data),
             "t": int(time.time()), "kind": tausch_type(n)[1], "thumb": None if tausch_type(n)[1] in ("image", "video", "pdf") else False, "ver": 1}
        try:
            with open(os.path.join(root, "f", fid + ".bin"), "wb") as f:
                f.write(data)
            _tz_write_json(os.path.join(root, "f", fid + ".json"), m)
        except OSError as e:
            return False, "The storage cannot be written to (%s)." % e.__class__.__name__, {}
        TZ["files"][fid] = m
    if m["thumb"] is None:
        try:
            tausch_thumb_queue(fid)
        except Exception:
            pass
    log_event("web", "Digital backpack: %s created «%s/%s» (%d bytes, from the sandbox)" % (who, CCF_ROOT, ccf_show(dirs, n), len(data)))
    return True, "created", {"fid": fid, "path": ccf_show(dirs, n), "link": "/tausch/dl/" + fid}


# ---- the Files API of Anthropic (only uploads of MoveEye, only downloads of what the sandbox made) -------------------------------------
def ccx_api(method, path, body=None, ctype="", limit=0):
    from urllib.parse import urlsplit
    u = urlsplit(str(CFG.get("blinki_cloud_url") or ""))
    base = (u.path or "").rstrip("/")
    full = (base + path[3:]) if base.endswith("/v1") else (base + path)
    tls = u.scheme == "https"
    hdr = {"x-api-key": str(CFG.get("blinki_cloud_key") or ""), "anthropic-version": "2023-06-01", "Connection": "close"}
    if CCX_FILES_BETA:
        hdr["anthropic-beta"] = CCX_FILES_BETA
    if ctype:
        hdr["Content-Type"] = ctype
    c = (_cchttp.HTTPSConnection if tls else _cchttp.HTTPConnection)(u.hostname, u.port or (443 if tls else 80), timeout=60)
    try:
        c.request(method, full, body, hdr)
        r = c.getresponse()
        data = r.read((limit or 4 * 1024 * 1024) + 1)
        return r.status, data
    finally:
        c.close()


def ccx_upload(name, data):
    bd = "----ccx" + os.urandom(8).hex()
    safe = re.sub(r'["\r\n\\]', "_", name)
    body = (f'--{bd}\r\nContent-Disposition: form-data; name="file"; filename="{safe}"\r\nContent-Type: application/octet-stream\r\n\r\n').encode() \
        + data + f"\r\n--{bd}--\r\n".encode()
    st, raw = ccx_api("POST", "/v1/files", body, "multipart/form-data; boundary=" + bd)
    if st != 200:
        raise RuntimeError("the Files API answered %d" % st)
    fid = str(json.loads(raw).get("id") or "")
    if not _CCX_FID.match(fid):
        raise RuntimeError("the Files API sent no id")
    return fid


def ccx_delete(fid):
    try:
        return ccx_api("DELETE", "/v1/files/" + fid)[0] in (200, 204, 404)
    except (OSError, _cchttp.HTTPException):
        return False


def ccx_download(fid):
    """(name, bytes) of a file the sandbox made (only within the size of the folder)"""
    if not _CCX_FID.match(str(fid or "")):
        raise RuntimeError("invalid file id")
    st, raw = ccx_api("GET", "/v1/files/" + fid)
    meta = json.loads(raw) if st == 200 else {}
    if st != 200:
        raise RuntimeError("the Files API answered %d" % st)
    lim = ccf_mb("claude_file_mb", 1, 200) * 1024 * 1024
    if int(meta.get("size_bytes") or 0) > lim:
        raise RuntimeError("The file is too big for the folder «🤖 Claude».")
    st, data = ccx_api("GET", "/v1/files/%s/content" % fid, limit=lim)
    if st != 200:
        raise RuntimeError("the Files API answered %d" % st)
    if len(data) > lim:
        raise RuntimeError("The file is too big for the folder «🤖 Claude».")
    return str(meta.get("filename") or "datei"), data


# ---- the tools -------------------------------------------------------------------------------------------------------------------------
CCF_TOOLS = (
    ("backpack_list", "List the files and subfolders of the folder «🤖 Claude» in the user's digital backpack (only this folder). "
                      "path: a subfolder like «notes/2026», empty for the top.", {"path": {"type": "string"}}, []),
    ("backpack_read", "Read a file of the folder «🤖 Claude»: text files, PDF (as text) and pictures. path relative to the folder, e.g. «notes/list.md».",
     {"path": {"type": "string"}}, ["path"]),
    ("backpack_write", "Create a NEW text file (.txt, .md, .csv, .svg or .json) in the folder «🤖 Claude»; subfolders are made. An existing file is never "
                       "overwritten silently: set overwrite=true and MoveEye asks the user to confirm in the next message.",
     {"path": {"type": "string"}, "content": {"type": "string"}, "overwrite": {"type": "boolean"}}, ["path", "content"]),
)
CCF_MOVE_TOOL = ("backpack_move", "Move or rename a file inside «🤖 Claude» (e.g. «a.md» → «notes/b.md»; also to restore a file from the trash "
                 "«🗑»). Nothing happens at once: MoveEye asks the user to confirm with the phrase in the next message.",
                 {"path": {"type": "string"}, "to": {"type": "string"}}, ["path", "to"])
CCF_DEL_TOOL = ("backpack_delete", "Delete a file of «🤖 Claude» (it goes to the trash «🗑», the user can get it back) or an EMPTY subfolder. "
                "Only after the user confirms with the phrase in the next message. You can never empty the trash or delete anything in it.",
                {"path": {"type": "string"}}, ["path"])
CCF_MKDIR_TOOL = ("backpack_mkdir", "Create a subfolder in the folder «🤖 Claude» (parents are made too), e.g. «notes/2026». "
                  "Only inside «🤖 Claude», at most %d levels." % CCF_DEPTH, {"path": {"type": "string"}}, ["path"])
CCX_OUT_TOOL = ("backpack_output_folder", "Choose the subfolder of «🤖 Claude» where the files of the code sandbox ($OUTPUT_DIR) are stored "
                "for this answer (made if missing); empty = the top of «🤖 Claude».", {"path": {"type": "string"}}, [])
CCX_UP_TOOL = ("backpack_to_sandbox", "Load a file of the folder «🤖 Claude» into the code sandbox (it arrives as a container upload). Only when code "
               "must process it - to just read a text file (SVG, JSON …) use backpack_read.",
               {"path": {"type": "string"}}, ["path"])


# Haken-Liste statt Hülle (21.12.2026, Auftrag «MoveEye-Wissen»): CC_TOOL_HOOKS = [{"tool": (name, description, properties, required),
# "on": f() -> bool, "run": f(j, args, fmt) -> (content, is_error)}] - weitere Werkzeuge ohne neue Hülle um ccf_tool_defs / ccf_run_tool.
# Ein Fehler in einem Haken bricht die Antwort nie ab (nur Protokoll, «The tool failed»).
CC_TOOL_HOOKS = []


def ccf_hook_tools():
    """the tools of CC_TOOL_HOOKS that are switched on: [(name, description, properties, required)]"""
    out = []
    for h in CC_TOOL_HOOKS:
        try:
            if h["on"]():
                out.append(tuple(h["tool"]))
        except Exception as e:
            log_event("sys", "Chat with Claude: tool hook %s (%s)" % (str((h.get("tool") or ("?",))[0])[:40], type(e).__name__))
    return out


def ccf_tool_defs(fmt):
    lst = (list(CCF_TOOLS) + [CCF_MKDIR_TOOL, CCF_MOVE_TOOL, CCF_DEL_TOOL]) if ccf_on() else []
    if ccf_on() and fmt == "anthropic" and ccx_on():
        lst += [CCX_UP_TOOL, CCX_OUT_TOOL]
    lst += ccf_hook_tools()                                    # CC_TOOL_HOOKS (z. B. 📚 knowledge_search, 639zzzzk_claude_zzzzzzzzzz_nachschlagen)
    if fmt == "anthropic":
        return [{"name": n, "description": d, "input_schema": {"type": "object", "properties": p, "required": r}} for n, d, p, r in lst]
    return [{"type": "function", "function": {"name": n, "description": d, "parameters": {"type": "object", "properties": p, "required": r}}} for n, d, p, r in lst]


def ccf_act(j, **a):
    m = str(a.get("msg") or "")
    for pre in ("No such file in «🤖 Claude»", "Upload failed", "The storage cannot be written to", "the Files API answered"):
        if m.startswith(pre):
            a["msg"] = pre + "."                               # a fixed text: the chat translates it (639zzzzk_claude_chat_seite)
    if m.startswith("This file exists already and was NOT changed"):
        a["msg"] = "This file exists already."
    j.setdefault("acts", []).append(a)
    if len(j["acts"]) > 60:
        del j["acts"][:-60]


def ccf_run_tool(j, name, args, fmt):
    """one tool call of Claude -> (content for the result, is_error)"""
    args = args if isinstance(args, dict) else {}
    path = str(args.get("path") or "")
    if name == "backpack_list":
        ok_, out = ccf_list(path)
        ccf_act(j, k="file", op="list", path=path or "/", ok=ok_, msg="" if ok_ else out)
        return out, not ok_
    if name == "backpack_read":
        ok_, out = ccf_read(path, fmt)
        fid = ""
        if ok_:
            r = ccf_split(path)[0]
            m = ccf_find(ccf_folder(r[0]), r[1]) if r is not None else None
            fid = m["id"] if m is not None else ""
        ccf_act(j, k="file", op="read", path=path, ok=ok_, msg="" if ok_ else out, fid=fid)
        return out, not ok_
    if name == "backpack_write":
        ok_, msg, info = ccf_write(path, args.get("content"))
        if not ok_ and info.get("exists"):
            if not args.get("overwrite"):
                ccf_act(j, k="file", op="write", path=info["path"], ok=False, msg="This file exists already.")
                return "This file exists already and was NOT changed. Use another name, or set overwrite=true to ask the user.", True
            if not ccf_ask(j, {"op": "write", "path": path, "content": str(args.get("content") or "")}):
                return "Too many open actions - wait for the user's answer.", True
            ccf_act(j, k="file", op="ask", path=info["path"], ok=True, msg="")
            return "The file exists. " + ccf_ask_say(j, "overwritten"), False
        ccf_act(j, k="file", op="write", path=info.get("path") or path, ok=ok_, msg="" if ok_ else msg, link=info.get("link", ""), fid=info.get("fid", ""))
        return ("Created «%s» in «🤖 Claude»." % info["path"]) if ok_ else msg, not ok_
    if name == "backpack_move":
        to = str(args.get("to") or "")
        ok_, msg, info = ccf_plan_move(path, to)
        if ok_ and not ccf_ask(j, {"op": "move", "path": path, "to": to}):
            ok_, msg = False, "Too many open actions - wait for the user's answer."
        ccf_act(j, k="file", op="ask_move" if ok_ else "move_no", path=("%s → %s" % (info["src"], info["dst"])) if ok_ else (path + " → " + to), ok=ok_, msg="" if ok_ else msg)
        return (ccf_ask_say(j, "moved") if ok_ else msg), not ok_
    if name == "backpack_delete":
        ok_, msg, info = ccf_plan_delete(path)
        if ok_ and not ccf_ask(j, {"op": "delete", "path": path}):
            ok_, msg = False, "Too many open actions - wait for the user's answer."
        ccf_act(j, k="file", op="ask_delete" if ok_ else "delete_no", path=info.get("path") or path, ok=ok_, msg="" if ok_ else msg)
        return (ccf_ask_say(j, "deleted (a file goes to the trash «🗑»)") if ok_ else msg), not ok_
    if name == "backpack_mkdir":
        ok_, msg, show = ccf_mkdir(path)
        ccf_act(j, k="file", op="mkdir", path=show or path, ok=ok_, msg="" if ok_ else msg)
        return (("Folder «%s» is ready in «🤖 Claude»." % show) if ok_ else msg), not ok_
    if name == "backpack_output_folder" and ccx_on() and fmt == "anthropic":
        if ccf_split(path, want_file=False)[0] and ccf_split(path, want_file=False)[0][0][:1] == [CCF_TRASH]:
            return "Only the owner empties the trash «🗑» - nothing can be put into it.", True
        if not path.strip().strip("/"):
            j["_outdir"] = []
            ccf_act(j, k="file", op="outdir", path="/", ok=True, msg="")
            return "Files of the sandbox go to the top of «🤖 Claude».", False
        ok_, msg, show = ccf_mkdir(path)
        if ok_:
            j["_outdir"] = ccf_split(path, want_file=False)[0][0]
        ccf_act(j, k="file", op="outdir", path=show or path, ok=ok_, msg="" if ok_ else msg)
        return (("Files of the sandbox go to «%s»." % show) if ok_ else msg), not ok_
    if name == "backpack_to_sandbox" and ccx_on() and fmt == "anthropic":
        r, why = ccf_split(path)
        root = _tz_load()
        m = ccf_find(ccf_folder(r[0]), r[1]) if r is not None and root else None
        p = ccf_bin(root, m) if m is not None else None
        if p is None:
            ccf_act(j, k="file", op="upload", path=path, ok=False, msg=why or "not found")
            return why or "No such file in «🤖 Claude».", True
        if m["size"] > ccf_mb("claude_file_mb", 1, 200) * 1024 * 1024:
            return "The file is too big for the folder «🤖 Claude».", True
        try:
            with open(p, "rb") as f:
                fid = ccx_upload(m["name"], f.read())
        except (OSError, RuntimeError, ValueError, _cchttp.HTTPException) as e:
            ccf_act(j, k="file", op="upload", path=path, ok=False, msg=blinki_scrub(str(e))[:100])
            return "Upload failed: " + blinki_scrub(str(e))[:100], True
        j.setdefault("_uploads", []).append(fid); j.setdefault("_cupload", []).append(fid)
        log_event("web", "Chat with Claude: «%s/%s» loaded into the sandbox" % (CCF_ROOT, ccf_show(r[0], r[1])))
        ccf_act(j, k="file", op="upload", path=ccf_show(r[0], r[1]), ok=True, msg="")
        return "MoveEye attached «%s» to this turn as a container upload; find it in the sandbox (e.g. find / -name '%s' 2>/dev/null)." % (m["name"], m["name"]), False
    for h in CC_TOOL_HOOKS:                                    # Haken-Liste (21.12.2026): weitere Werkzeuge
        if (h.get("tool") or ("",))[0] != name:
            continue
        try:
            if not h["on"]():
                return "REFUSED: switched off.", True
            return h["run"](j, args, fmt)
        except Exception as e:
            log_event("sys", "Chat with Claude: tool %s %s" % (name[:40], type(e).__name__))
            return "The tool failed (%s)." % type(e).__name__, True
    return "This tool does not exist.", True


# ---- the answer with tools: rounds over the stream of 639zzzzk_claude_chat ------------------------------------------------------------
def _ccf_collector(st):
    def f(ev):
        if not isinstance(ev, dict):
            return
        t = ev.get("type")
        if t == "message_start":
            c = (ev.get("message") or {}).get("container")
            if isinstance(c, dict) and c.get("id"):
                st["container"] = str(c["id"])
        elif t == "content_block_start":
            i = ev.get("index"); b = dict(ev.get("content_block") or {})
            if b.get("type") in ("tool_use", "server_tool_use"):
                st["json"][i] = ""
            if b.get("type") == "text":
                b = {"type": "text", "text": str(b.get("text") or "")}
            elif b.get("type") == "thinking":                  # 4.37.x: thinking (Claude 5: on by default, text empty) - signature comes as a delta
                b = {"type": "thinking", "thinking": str(b.get("thinking") or ""), "signature": str(b.get("signature") or "")}
            st["blocks"][i] = b; st["order"].append(i)
        elif t == "content_block_delta":
            i = ev.get("index"); d = ev.get("delta") or {}; b = st["blocks"].get(i)
            if b is not None and d.get("type") == "text_delta":
                b["text"] = b.get("text", "") + str(d.get("text") or "")
            elif b is not None and d.get("type") == "input_json_delta":
                st["json"][i] = st["json"].get(i, "") + str(d.get("partial_json") or "")
            elif b is not None and d.get("type") == "thinking_delta":
                b["thinking"] = b.get("thinking", "") + str(d.get("thinking") or "")
            elif b is not None and d.get("type") == "signature_delta":
                b["signature"] = b.get("signature", "") + str(d.get("signature") or "")
        elif t == "content_block_stop":
            i = ev.get("index")
            st.setdefault("done", set()).add(i)
            if i in st["json"] and i in st["blocks"]:
                try:
                    st["blocks"][i]["input"] = json.loads(st["json"][i] or "{}")
                except ValueError:
                    st["blocks"][i]["input"] = {}
        elif t == "message_delta":
            c = (ev.get("delta") or {}).get("container") or ev.get("container")
            if isinstance(c, dict) and c.get("id"):
                st["container"] = str(c["id"])
        ch = ev.get("choices")
        if isinstance(ch, list) and ch and isinstance(ch[0], dict):
            for tc in (ch[0].get("delta") or {}).get("tool_calls") or []:
                k = int(tc.get("index") or 0)
                o = st["oa"].setdefault(k, {"id": "", "name": "", "args": ""})
                o["id"] = tc.get("id") or o["id"]
                fn = tc.get("function") or {}
                o["name"] = fn.get("name") or o["name"]
                o["args"] += str(fn.get("arguments") or "")
    return f


def ccf_think_ok(b):
    """a thinking block the API takes back: thinking with its signature (the text may be empty: display «omitted»), redacted with data"""
    if b.get("type") == "thinking":
        return isinstance(b.get("signature"), str) and bool(b["signature"]) and isinstance(b.get("thinking"), str)
    if b.get("type") == "redacted_thinking":
        return isinstance(b.get("data"), str) and bool(b["data"])
    return True


def ccf_clean_blocks(blocks, done=None):
    """the content of an assistant message as the API wants it back (docs 12/2026, «Preserving thinking blocks»): thinking /
    redacted_thinking complete and unchanged, in their order. One block incomplete (no signature, cut stream) = ALL thinking blocks of
    this message go (never a part: the API then answers without thinking instead of 400). Empty text blocks go too."""
    out = [b for k, b in enumerate(blocks) if isinstance(b, dict) and not (b.get("type") == "text" and not str(b.get("text") or ""))]
    th = [b for b in out if b.get("type") in ("thinking", "redacted_thinking")]
    bad = [b for b in th if not ccf_think_ok(b)]
    if done is not None:
        bad += [b for b in th if b.get("_i") is not None and b["_i"] not in done]
    if bad:
        out = [b for b in out if b.get("type") not in ("thinking", "redacted_thinking")]
    return [{k: v for k, v in b.items() if k != "_i"} for b in out]


def ccf_clean_msgs(msgs):
    """every assistant message with blocks, just before sending (also what came from a saved conversation): ccf_clean_blocks;
    -> how many messages were repaired"""
    n = 0
    for m in msgs:
        if m.get("role") == "assistant" and isinstance(m.get("content"), list):
            c2 = ccf_clean_blocks(m["content"])
            if c2 != m["content"]:
                m["content"] = c2 or [{"type": "text", "text": "…"}]
                n += 1
    return n


def ccf_think_bound(body):
    """Claude 5.6 (21.12.2026): 400 «… bound to a different conversation» - system text, tools or an earlier message changed before a
    thinking block that goes back (e.g. another tool version, a repaired history)"""
    return "bound to a different conversation" in str(body or "").lower()


def ccf_drop_think(msgs):
    """ALL thinking blocks out of the history (never a part) -> how many; the answer goes on without the earlier reasoning"""
    n = 0
    for m in msgs:
        if m.get("role") == "assistant" and isinstance(m.get("content"), list):
            c2 = [b for b in m["content"] if not (isinstance(b, dict) and b.get("type") in ("thinking", "redacted_thinking"))]
            if len(c2) != len(m["content"]):
                n += len(m["content"]) - len(c2)
                m["content"] = c2 or [{"type": "text", "text": "…"}]
    return n


# ---- pairs: every server tool call with its result in the SAME message, every tool_use with its tool_result next ------------------------
CCX_FAMILY = {"code_execution": "code_execution", "bash_code_execution": "code_execution", "text_editor_code_execution": "code_execution",
              "web_search": "web_search", "web_fetch": "web_fetch"}
CCX_NOCODE = set()                                          # models the service really refused code execution for (this run)


def _ccx_fam(name):
    n = str(name or "")
    return CCX_FAMILY.get(n) or CCX_FAMILY.get(n.replace("_tool_result", "")) or n


def _ccx_is_res(b):
    ty = str(b.get("type") or "")
    return ty.endswith("_tool_result") and ty != "tool_result"


def _ccx_text(u, r):
    """a server tool step as plain text (the API takes it back as text in any case)"""
    name = str((u or {}).get("name") or str((r or {}).get("type") or "").replace("_tool_result", "") or "tool")
    inp = (u or {}).get("input") or {}
    what = str(inp.get("command") or inp.get("code") or inp.get("query") or inp.get("url") or inp.get("path") or "")[:600]
    out = ""
    c = (r or {}).get("content")
    if isinstance(c, dict):
        bits = []
        if c.get("return_code") is not None:
            bits.append("rc %s" % c.get("return_code"))
        for k in ("stdout", "stderr", "content"):
            if isinstance(c.get(k), str) and c[k].strip():
                bits.append("%s: %s" % (k, c[k].strip()[:1500]))
        if str(c.get("type") or "").endswith("_error"):
            bits.append("error: %s" % (c.get("error_code") or "error"))
        out = "\n".join(bits)
    elif r is not None:
        out = "result not kept"
    return "[MoveEye: earlier step %s%s%s]" % (name, (" `%s`" % what) if what else "", (" -> " + out) if out else " -> no result")


def ccx_fix_msgs(msgs, fams=None, flat=()):
    """the history just before sending (Anthropic Messages): (1) consecutive assistant messages become one (a pause_turn continuation
    belongs to the paused message); (2) a server_tool_use without its result in the same message (except at the end of the last,
    paused message), a result without its call, a tool_use without tool_result in the next message, a tool_result without its call
    -> plain text / left out; (3) server tool blocks of a family not sent any more (fams: the families of body_more["tools"]) or named
    in flat -> plain text. -> how many changes (0 = nothing done)"""
    n = 0
    k = 1
    while k < len(msgs):                                       # (1)
        a, b = msgs[k - 1], msgs[k]
        if a.get("role") == "assistant" and b.get("role") == "assistant":
            ca = a["content"] if isinstance(a.get("content"), list) else ([{"type": "text", "text": a["content"]}] if a.get("content") else [])
            cb = b["content"] if isinstance(b.get("content"), list) else ([{"type": "text", "text": b["content"]}] if b.get("content") else [])
            a["content"] = ca + cb
            del msgs[k]; n += 1
            continue
        k += 1
    last = len(msgs) - 1
    for k, m in enumerate(msgs):                               # (2) + (3) server tools
        if m.get("role") != "assistant" or not isinstance(m.get("content"), list):
            continue
        bl = m["content"]
        uses = {b.get("id"): b for b in bl if isinstance(b, dict) and b.get("type") == "server_tool_use"}
        ress = {b.get("tool_use_id"): b for b in bl if isinstance(b, dict) and _ccx_is_res(b)}
        out, ch = [], False
        for i, b in enumerate(bl):
            if not isinstance(b, dict):
                ch = True; continue
            if b.get("type") == "server_tool_use":
                fam = _ccx_fam(b.get("name"))
                gone = (fams is not None and fam not in fams) or fam in flat
                open_end = k == last and b.get("id") not in ress and all(not (isinstance(x, dict) and x.get("type") in ("text", "tool_use")) for x in bl[i + 1:])
                if gone or (b.get("id") not in ress and not open_end):
                    out.append({"type": "text", "text": _ccx_text(b, ress.get(b.get("id")))}); ch = True
                    continue
            elif _ccx_is_res(b):
                u = uses.get(b.get("tool_use_id"))
                fam = _ccx_fam((u or {}).get("name") or b.get("type"))
                if u is None or (fams is not None and fam not in fams) or fam in flat:
                    if u is None:
                        out.append({"type": "text", "text": _ccx_text(None, b)})
                    ch = True
                    continue
            out.append(b)
        if ch:
            m["content"] = out or [{"type": "text", "text": "…"}]; n += 1
    for k, m in enumerate(msgs):                               # (2) client tools: tool_use -> tool_result in the next message
        if m.get("role") != "assistant" or not isinstance(m.get("content"), list):
            continue
        ids = [b.get("id") for b in m["content"] if isinstance(b, dict) and b.get("type") == "tool_use"]
        if not ids:
            continue
        nx = msgs[k + 1] if k + 1 < len(msgs) else None
        got = {b.get("tool_use_id") for b in (nx.get("content") if nx and nx.get("role") == "user" and isinstance(nx.get("content"), list) else [])
               if isinstance(b, dict) and b.get("type") == "tool_result"}
        miss = [i for i in ids if i not in got]
        if miss:
            m["content"] = [({"type": "text", "text": "[MoveEye: tool %s was not run]" % b.get("name")} if isinstance(b, dict) and b.get("type") == "tool_use"
                             and b.get("id") in miss else b) for b in m["content"]]
            n += 1
    for k, m in enumerate(msgs):                               # tool_result without its tool_use just before
        if m.get("role") != "user" or not isinstance(m.get("content"), list):
            continue
        pv = msgs[k - 1] if k > 0 else None
        ids = {b.get("id") for b in (pv.get("content") if pv and pv.get("role") == "assistant" and isinstance(pv.get("content"), list) else [])
               if isinstance(b, dict) and b.get("type") == "tool_use"}
        c2 = [b for b in m["content"] if not (isinstance(b, dict) and b.get("type") == "tool_result" and b.get("tool_use_id") not in ids)]
        if fams is not None and "code_execution" not in fams:
            c2 = [b for b in c2 if not (isinstance(b, dict) and b.get("type") == "container_upload")]
        if c2 != m["content"]:
            m["content"] = c2 or [{"type": "text", "text": "…"}]; n += 1
    return n


def ccx_fix_blocks(blocks):
    """one saved list of blocks: server tool calls only with their result, results only with their call"""
    if not isinstance(blocks, list):
        return blocks
    tmp = [{"role": "assistant", "content": list(blocks)}, {"role": "user", "content": "."}]
    ccx_fix_msgs(tmp)
    return tmp[0]["content"]


def _ccx_add_assistant(msgs, blocks):
    """the blocks of one request into the history: a continuation after pause_turn goes into the paused message (one assistant turn)"""
    if msgs and msgs[-1].get("role") == "assistant" and isinstance(msgs[-1].get("content"), list):
        msgs[-1]["content"] = msgs[-1]["content"] + list(blocks)
    else:
        msgs.append({"role": "assistant", "content": list(blocks)})


def _ccx_fams(j):
    return {_ccx_fam(re.sub(r"_\d{8}$", "", str(t.get("type"))))
            for t in ((j.get("body_more") or {}).get("tools") or []) if str(t.get("type") or "") not in ("", "custom")}


def ccx_missing_pair(body):
    """a 400 about the history (a call without its result) - never a reason to drop a tool"""
    low = str(body or "").lower()
    return "without a corresponding" in low or "corresponding `" in low or ("tool_use_id" in low and "found" in low) or "tool_result block" in low


def ccx_refuses(body, cx, tools):
    """the service really refuses THIS tool: it names its type or its place in «tools»"""
    b = str(body or "")
    if ccx_missing_pair(b):
        return False
    if cx.get("type") and cx["type"] in b:
        return True
    try:
        i = tools.index(cx)
    except ValueError:
        return False
    return re.search(r"\btools\.%d\b" % i, b) is not None


_cc_call_once_ccx = _cc_call_once


# wraps: _cc_call_once (639zzzzk_claude_chat) - every attempt (also the retries of 639zzzzk_claude_y_internet) with a repaired history
def _cc_call_once(j, drop):                                    # + 639zzzzk_claude_werkzeuge
    if callable(j.get("_ccf_reset")):
        j["_ccf_reset"]()                                      # a retry starts a fresh collection (nothing of the refused try)
    if blinki_cloud_fmt() == "anthropic" and j.get("body_more") is not None:
        msgs = (j.get("messages") or {}).get("anthropic")
        if isinstance(msgs, list):
            fl = ("code_execution",) if j.get("_ccx_flat") else ()
            if ccx_fix_msgs(msgs, _ccx_fams(j), fl):
                log_event("sys", "Chat with Claude: tool steps without their partner repaired before sending")
    return _cc_call_once_ccx(j, drop)


_cc_load_ccf = cc_load


# wraps: cc_load (639zzzzk_claude_chat)
def cc_load(cid):                                              # + 639zzzzk_claude_werkzeuge: blocks of a saved conversation repaired
    c = _cc_load_ccf(cid)
    if c is not None:
        for m in c["msgs"]:
            for k in ("content", "blocks"):
                if isinstance(m, dict) and isinstance(m.get(k), list):
                    m[k] = ccx_fix_blocks(ccf_clean_blocks(m[k]))
    return c


def _ccf_code_acts(j, blocks):
    """what the sandbox did: code, output, errors, files -> j["acts"]; -> [file_id] to fetch"""
    uses, fids = j.setdefault("_ccx_uses", {}), []
    for b in blocks:
        if b.get("type") == "server_tool_use":
            uses[b.get("id")] = b
    for b in blocks:
        ty = str(b.get("type") or "")
        if not ty.endswith("_tool_result") or ty == "tool_result":
            continue
        u = uses.get(b.get("tool_use_id")) or {}
        inp = u.get("input") or {}
        code = str(inp.get("command") or inp.get("code") or "")
        if inp.get("file_text") is not None or inp.get("path"):
            code = ("%s %s\n%s" % (inp.get("command") or "", inp.get("path") or "", inp.get("file_text") or "")).strip()
        c = b.get("content") or {}
        if isinstance(c, list):
            c = {"content": c}
        err = str(c.get("stderr") or "")
        if str(c.get("type") or "").endswith("_error"):
            err = (err + " " + str(c.get("error_code") or "error")).strip()
        for x in (c.get("content") if isinstance(c.get("content"), list) else []):
            if isinstance(x, dict) and x.get("file_id"):
                fids.append(str(x["file_id"]))
        out = c.get("stdout")
        if out is None and isinstance(c.get("content"), str):
            out = c["content"]
        ccf_act(j, k="code", tool=str(u.get("name") or ty.replace("_tool_result", "")), code=code[:4000], out=str(out or "")[:4000],
                err=err[:2000], rc=c.get("return_code"))
    return fids


def _ccf_fetch(j, fids):
    for fid in fids:
        if fid in j.setdefault("_got", []):
            continue
        j["_got"].append(fid)
        try:
            nm, data = ccx_download(fid)
            ok_, msg, info = ccf_save_bytes(nm, data, dirs=j.get("_outdir") or ())
        except (OSError, RuntimeError, ValueError, _cchttp.HTTPException) as e:
            ok_, msg, info, nm = False, blinki_scrub(str(e))[:120], {}, fid
        ccf_act(j, k="file", op="saved", path=info.get("path") or nm, ok=ok_, msg="" if ok_ else msg, link=info.get("link", ""), fid=info.get("fid", ""))


def _ccf_round(j, fmt):
    """one request (with the refusal rules of cc_call): an old tool version / an expired container -> once more without"""
    drop, fixed = {}, False
    for _n in range(6):
        try:
            return _cc_call_once(j, drop)
        except BlinkiEngineError as e:
            body = str(e.body or "")
            bm = j.get("body_more") or {}
            if e.status == 400 and not j["stop"]:
                if fmt == "anthropic" and ccf_think_bound(body) and ccf_drop_think(j["messages"][fmt]):   # 5.6: once more without the
                    log_event("sys", "Chat with Claude: earlier thinking no longer fits the conversation - left out, once more")   # old thinking
                    continue
                if ccx_missing_pair(body):                     # the history, not the tool: repair once (all code steps as text), again
                    if fixed:
                        raise RuntimeError(blinki_cloud_err(e.status, e.body, j.get("lang")))
                    fixed = True; j["_ccx_flat"] = True
                    log_event("sys", "Chat with Claude: the service found a tool step without its result - history repaired, once more")
                    continue
                if bm.get("container") and "container" in body.lower():
                    bm.pop("container", None); j["_container_new"] = True; continue
                tl = bm.get("tools") or []
                cx = next((t for t in tl if str(t.get("type") or "").startswith("code_execution")), None)
                if cx is not None and ccx_refuses(body, cx, tl):     # only when the service names THIS tool (type or «tools.N»)
                    k = CCX_TOOL_TYPES.index(cx["type"]) + 1 if cx["type"] in CCX_TOOL_TYPES else len(CCX_TOOL_TYPES)
                    j["_ccx_flat"] = True                      # other version / without code: earlier code steps go back as text
                    if k < len(CCX_TOOL_TYPES):
                        cx["type"] = CCX_TOOL_TYPES[k]
                        log_event("sys", "Chat with Claude: the service refuses %s - %s" % (CCX_TOOL_TYPES[k - 1], cx["type"]))
                    else:
                        bm["tools"] = [t for t in tl if t is not cx]
                        bm.pop("container", None)
                        if not bm["tools"]:
                            bm.pop("tools", None)
                        CCX_NOCODE.add(str(j.get("model") or ""))
                        log_event("sys", "Chat with Claude: the service refuses code execution for this model (%s)" % blinki_cloud_reason(body)[:120])
                        ccf_act(j, k="note", msg="code execution is not available for this model")
                    continue
                k2 = blinki_cloud_refused(e.body, e.sent) if e.sent else ""
                if k2 and k2 not in drop and not (k2 == "max_tokens" and "max_completion_tokens" not in blinki_cloud_reason(e.body)):
                    if k2 == "max_tokens":
                        drop["max_completion_tokens"] = e.sent["max_tokens"]
                    drop[k2] = None
                    continue
            raise RuntimeError(blinki_cloud_err(e.status, e.body, j.get("lang")))
    raise RuntimeError("no answer")


def _ccf_unfinished(j, rnd, t0, why):
    """the answer ended without a result after tools (only text BEFORE the tools, cut at the length limit, no reason): a note with «Continue ›»"""
    if j.get("stop"):
        return
    did = any(a.get("k") in ("file", "code", "web") for a in j.get("acts") or [])
    if (rnd > 0 or did) and (why in ("max_tokens", "") or not j["text"][t0:].strip()):
        ccf_act(j, k="note", msg="Claude stopped before giving a result.", more=True)
        log_event("web", "Chat with Claude: answer ended without a result after tools (%s)" % (why or "no reason"))


_cc_call_ccf = cc_call


# wraps: cc_call (639zzzzk_claude_chat)
def cc_call(j):                                                # + 639zzzzk_claude_werkzeuge: tools of the folder «🤖 Claude», code in the sandbox
    cc_system_hooks(j)                                         # 21.12.2026: CC_SYSTEM_HOOKS also with tools (the rounds below call _cc_call_once directly,
    fmt = blinki_cloud_fmt()                                   # without the base cc_call - «📚 Projektwissen» was missing as soon as a tool was on)
    tools = ccf_tool_defs(fmt)
    if fmt == "anthropic" and ccx_on():
        tools.append({"type": CCX_TOOL_TYPES[0], "name": "code_execution"})
    if not tools:
        return _cc_call_ccf(j)
    c0 = cc_load(j["cid"]) or {}
    j["body_more"] = {"tools": tools}
    if fmt == "anthropic" and ccx_on() and c0.get("container"):
        j["body_more"]["container"] = c0["container"]
    j["max_tokens"] = max(int(j.get("max_tokens") or 0), CCF_MAX_TOKENS)
    j["system"] = j["system"] + (CCF_SYS if ccf_on() else "") + (CCX_SYS if fmt == "anthropic" and ccx_on() else "")
    msgs = j["messages"][fmt]
    orig = j.get("on_event")
    try:
        for _r in range(CCF_ROUNDS):
            st = {"blocks": {}, "order": [], "json": {}, "oa": {}, "container": ""}
            col = _ccf_collector(st)
            j["_ccf_reset"] = lambda st=st: st.update(blocks={}, order=[], json={}, oa={}, done=set())

            def both(ev, col=col):
                col(ev)
                if orig is not None:
                    orig(ev)
            j["on_event"] = both
            j["why_end"] = ""
            t0 = len(j["text"])
            if fmt == "anthropic" and ccf_clean_msgs(msgs):
                log_event("sys", "Chat with Claude: incomplete thinking blocks left out")
            _ccf_round(j, fmt)
            if j["stop"]:
                return
            if st["container"]:
                j["body_more"]["container"] = st["container"]
                if st["container"] != c0.get("container"):
                    with CC["lock"]:
                        c1 = cc_load(j["cid"])
                        if c1 is not None:
                            c1["container"] = st["container"]; cc_save(c1)
                    c0["container"] = st["container"]
            why = j.get("why_end") or ""
            if fmt == "anthropic":
                blocks = [dict(st["blocks"][i], _i=i) for i in st["order"] if i in st["blocks"]]
                blocks = ccf_clean_blocks(blocks, st.get("done", set()))
                fids = _ccf_code_acts(j, blocks)
                if fids:
                    _ccf_fetch(j, fids)
                if why == "pause_turn":
                    _ccx_add_assistant(msgs, blocks)          # the continuation comes into the SAME message (pairs stay together)
                    if j["text"] and not j["text"].endswith("\n"):
                        j["text"] += "\n\n"
                    continue
                calls = [b for b in blocks if b.get("type") == "tool_use"]
                if why != "tool_use" or not calls:
                    _ccf_unfinished(j, _r, t0, why)
                    return
                res = []
                for b in calls:
                    out, bad = ccf_run_tool(j, str(b.get("name") or ""), b.get("input"), fmt)
                    r_ = {"type": "tool_result", "tool_use_id": b.get("id"), "content": out}
                    if bad:
                        r_["is_error"] = True
                    res.append(r_)
                res += [{"type": "container_upload", "file_id": f} for f in j.pop("_cupload", [])]
                _ccx_add_assistant(msgs, blocks)
                msgs.append({"role": "user", "content": res})
            else:
                calls = [st["oa"][k] for k in sorted(st["oa"]) if st["oa"][k]["name"]]
                if not calls:
                    _ccf_unfinished(j, _r, t0, why)
                    return
                msgs.append({"role": "assistant", "content": j["text"][t0:] or None,
                             "tool_calls": [{"id": o["id"] or "call_%d" % k, "type": "function", "function": {"name": o["name"], "arguments": o["args"] or "{}"}}
                                            for k, o in enumerate(calls)]})
                for k, o in enumerate(calls):
                    try:
                        a = json.loads(o["args"] or "{}")
                    except ValueError:
                        a = {}
                    out, _bad = ccf_run_tool(j, o["name"], a, fmt)
                    msgs.append({"role": "tool", "tool_call_id": o["id"] or "call_%d" % k, "content": out if isinstance(out, str) else json.dumps(out)[:2000]})
            if j["text"] and not j["text"].endswith("\n"):
                j["text"] += "\n\n"
        ccf_act(j, k="note", msg="too many steps - the answer stops here", more=True)
    finally:
        j["on_event"] = orig
        j.pop("_ccf_reset", None); j.pop("_ccx_uses", None)
        for fid in j.pop("_uploads", []):                      # only the own uploads, after the answer
            ok_ = ccx_delete(fid)
            log_event("web", "Chat with Claude: sandbox upload %s" % ("deleted again" if ok_ else "could not be deleted"))


_cc_messages_ccf = cc_messages


def ccf_acts_note(acts):
    out = []
    for a in acts or []:
        if a.get("k") == "file":
            out.append("%s «%s»%s" % (a.get("op"), a.get("path") or "/", "" if a.get("ok") else " (failed)"))
        elif a.get("k") == "code":
            out.append("ran code (%s, rc %s)" % (a.get("tool") or "code", a.get("rc")))
    return ("[MoveEye: tools used in this answer: " + "; ".join(out[-12:]) + "]") if out else ""


# wraps: cc_messages (639zzzzk_claude_chat): an old answer also says what its tools did (otherwise only the text before the tools is left)
def cc_messages(c, fmt):                                       # + 639zzzzk_claude_werkzeuge
    try:
        msgs = []
        for m in c.get("msgs") or []:
            n = ccf_acts_note(m.get("acts")) if m.get("role") == "assistant" and not m.get("err") else ""
            msgs.append(dict(m, text=((m.get("text") or "").rstrip() + "\n\n" + n).strip()) if n else m)
        c = dict(c, msgs=msgs)
    except Exception:
        pass
    return _cc_messages_ccf(c, fmt)


# ---- «So sei es»: the next message of the user in this conversation, checked here (never by the cloud) ---------------------------------
def ccf_phrase_ok(q):
    if "bks_confirm_ok" in globals():
        return bool(bks_confirm_ok(q))
    return ccv_norm(q) == ccv_norm("So sei es") if "ccv_norm" in globals() else str(q or "").strip().lower().rstrip(".!") == "so sei es"


def ccf_local(cid, q, text, L, acts, model=""):
    """an answer MoveEye gives itself (no cloud): saved in the conversation, as a finished job for the page and the voice"""
    with CC["lock"]:
        c = cc_load(cid)
        if c is None:
            return None, tr("unknown conversation", L)
        now = time.time()
        c["msgs"].append({"role": "user", "text": q, "files": [], "t": now})
        c["msgs"].append({"role": "assistant", "text": text, "t": now, "model": "MoveEye", "err": "", "stopped": False, "cut": False, "acts": acts})
        c["t"] = now
        cc_save(c)
        j = {"id": os.urandom(6).hex(), "cid": cid, "t": now, "lang": L, "model": "MoveEye", "system": "", "left": 0, "messages": None, "text": text,
             "state": "done", "err": "", "stop": False, "t_first": now, "t_end": now, "n_tok": 0, "why_end": "", "acts": acts, "fin": True}
        CC["jobs"][j["id"]] = j; CC["order"].append(j["id"])
    return j, ""


def ccf_confirm(lst, L, who="Claude (confirmed by the administrator)"):
    """run the open actions (after «So sei es»): (acts, lines) - also used by 639zzzzk_claude_z_regeln"""
    if isinstance(lst, dict):
        lst = [dict(lst, op="write")]
    acts, lines = [], []
    for p in lst or []:
        if p["op"] == "write":
            ok_, msg, info = ccf_write(p["path"], p["content"], overwrite_ok=True, who=who)
            acts.append({"k": "file", "op": "write", "path": info.get("path") or p["path"], "ok": ok_, "msg": "" if ok_ else msg, "link": info.get("link", ""), "fid": info.get("fid", "")})
            lines.append(trf("Done: «{path}» was overwritten.", L, path=info.get("path") or p["path"]) if ok_ else tr("Not overwritten:", L) + " " + tr(msg, L))
        elif p["op"] == "move":
            ok_, msg, info = ccf_do_move(p["path"], p["to"], who)
            sh = ("%s → %s" % (info["src"], info["dst"])) if ok_ else p["path"]
            acts.append({"k": "file", "op": "move" if ok_ else "move_no", "path": sh, "ok": ok_, "msg": "" if ok_ else msg, "link": info.get("link", ""), "fid": info.get("fid", "")})
            lines.append(trf("Done: «{a}» moved to «{b}».", L, a=info["src"], b=info["dst"]) if ok_ else tr("Not done:", L) + " " + tr(msg, L))
        elif p["op"] == "delete":
            ok_, msg, info = ccf_do_delete(p["path"], who)
            trash = ok_ and info.get("kind") == "file"
            acts.append({"k": "file", "op": ("trash" if trash else "rmdir") if ok_ else "delete_no", "path": info.get("path") or p["path"], "ok": ok_, "msg": "" if ok_ else msg,
                         "link": info.get("link", ""), "fid": info.get("fid", "")})
            lines.append((trf("Done: «{path}» is in the trash «🤖 Claude/🗑».", L, path=info["path"]) if trash else
                          trf("Done: the empty folder «{path}» was deleted.", L, path=info["path"])) if ok_ else tr("Not done:", L) + " " + tr(msg, L))
    return acts, lines


_cc_ask_ccf = cc_ask


# wraps: cc_ask (639zzzzk_claude_chat)
def cc_ask(cid, q, files, model, lang=None, voice=False):        # + 639zzzzk_claude_werkzeuge: the open «overwrite?»
    L = norm_lang(lang)
    with CCF["lock"]:
        lst = CCF["pending"].pop(cid, None) if cid else None
    if isinstance(lst, dict):
        lst = [dict(lst, op="write")]
    if lst and time.time() - lst[0]["t"] <= CCF_PENDING_S:
        if ccf_phrase_ok(q) and not files:
            acts, lines = ccf_confirm(lst, L)
            return ccf_local(cid, str(q or "").strip(), "\n".join(lines), L, acts)
        log_event("web", "Chat with Claude: %d action(s) not confirmed - nothing changed" % len(lst))
    return _cc_ask_ccf(cid, q, files, model, lang, voice)


_cc_delete_ccf = cc_delete


# wraps: cc_delete (639zzzzk_claude_chat)
def cc_delete(cid):                                            # + 639zzzzk_claude_werkzeuge: the open question goes too
    with CCF["lock"]:
        CCF["pending"].pop(cid, None)
    return _cc_delete_ccf(cid)


# ---- the backpack shows the folder from the start --------------------------------------------------------------------------------------
_tausch_list_ccf = tausch_list


# wraps: tausch_list (639zzc)
def tausch_list(who, area="all", folder="", lang=None):         # + 639zzzzk_claude_werkzeuge: «🤖 Claude» exists from the start
    if area == "all" and not folder:
        try:
            ccf_ensure()
        except Exception:
            pass
    out = _tausch_list_ccf(who, area, folder, lang)
    try:
        if isinstance(out, dict) and out.get("ok") and area == "all":
            ccf_nest(out, who, folder)
    except Exception:
        pass
    return out


def _ccf_has_subs(name):
    pre = name + CCF_SEP
    return any(x["name"].startswith(pre) for x in TZ["folders"] or [])


def ccf_nest(out, who, folder):
    """subfolders of «🤖 Claude» show inside their parent (not all at the top); a folder with subfolders is not deleted"""
    if not folder:
        out["folders"] = [d for d in out.get("folders") or [] if not d["name"].startswith(CCF_ROOT + CCF_SEP)]
        for d in out["folders"]:
            if d["name"] == CCF_ROOT and _ccf_has_subs(CCF_ROOT):
                d["rm"] = False
        return
    if not ccf_is_mine(folder) or "files_view" not in who.get("perms", ()):
        return
    pre = folder + CCF_SEP
    with TZ["lock"]:
        subs = [x for x in TZ["folders"] if x["name"].startswith(pre) and CCF_SEP not in x["name"][len(pre):]]
        files = list(TZ["files"].values())
        lst = []
        for x in subs:
            inside = [m for m in files if m["area"] == "all" and m.get("folder") == x["name"]]
            lst.append({"name": x["name"], "n": len(inside), "size": sum(m["size"] for m in inside), "t": x.get("t", 0), "by": x.get("by_name", ""),
                        "rm": bool(who.get("admin")) and not _ccf_has_subs(x["name"])})
    out["folders"] = sorted(lst, key=lambda d: d["name"].lower())
    out["sub"] = True


# ---- the owner makes subfolders of «🤖 Claude» in the backpack; a folder with subfolders is never deleted -------------------------------
_tausch_mkdir_ccf = tausch_mkdir


# wraps: tausch_mkdir (639zzc)
def tausch_mkdir(who, name, lang=None, parent=""):             # + 639zzzzk_claude_werkzeuge: subfolders inside «🤖 Claude»
    parent = str(parent or "")
    n0, _w = tausch_clean_name(name, folder=True)
    if not parent:
        if n0 and n0 != CCF_ROOT and (ccf_is_mine(n0) or CCF_SEP.strip() in n0):
            return False, tr("This path is not allowed.", lang)
        return _tausch_mkdir_ccf(who, name, lang)
    if not ccf_is_mine(parent) or not who.get("admin") or "files_up" not in who.get("perms", ()):
        return False, tr("You may not create folders.", lang)
    if n0 is None:
        return False, tr(_w, lang)
    if CCF_SEP.strip() in n0:
        return False, tr("This path is not allowed.", lang)
    dirs = [d for d in parent[len(CCF_ROOT):].split(CCF_SEP) if d] + [n0]
    with TZ["lock"]:
        if parent != CCF_ROOT and not any(x["name"] == parent for x in TZ["folders"] or []):
            return False, tr("This folder does not exist.", lang)
    r, why = ccf_split("/".join(dirs), want_file=False)
    if r is None:
        return False, tr(why, lang)
    with TZ["lock"]:
        if any(x["name"].lower() == ccf_folder(dirs).lower() for x in TZ["folders"] or []):
            return False, tr("This folder exists already.", lang)
    ok_, msg, show = ccf_mkdir("/".join(dirs), who=who.get("name") or "admin")
    return (True, "") if ok_ else (False, tr(msg, lang))


_tausch_rmdir_ccf = tausch_rmdir


# wraps: tausch_rmdir (639zzc)
def tausch_rmdir(who, name, force=False, lang=None):           # + 639zzzzk_claude_werkzeuge: subfolders first
    if ccf_is_mine(name):
        with TZ["lock"]:
            if _ccf_has_subs(str(name)):
                return False, tr("Delete the subfolders first.", lang)
    return _tausch_rmdir_ccf(who, name, force, lang)


# ---- the page: state and settings ------------------------------------------------------------------------------------------------------
def ccf_view():
    return {"files_on": bool(CFG.get("claude_files_on", True)), "backpack": bool(CFG.get("tausch_on", True)), "folder": CCF_ROOT,
            "files_mb": ccf_mb("claude_files_mb", 10, 20000), "file_mb": ccf_mb("claude_file_mb", 1, 200), "used": ccf_usage() if TZ.get("files") else 0,
            "code_on": bool(CFG.get("claude_code_on", True)), "code_ok": blinki_cloud_fmt() == "anthropic", "price": CCX_PRICE_URL}


# Haken-Liste statt Hülle (Besitzer 21.12.2026 02:02): CC_VIEW_HOOKS = [f(v)] ergänzen die fertige Sicht von «⚙️ Werkzeuge» (nach allen
# Hüllen um ccf_view, z. B. einen Eintrag in v["more"]); ein Fehler in einem Haken fällt weg (nur Protokoll).
CC_VIEW_HOOKS = []


def ccf_view_all():
    v = ccf_view()
    for h in CC_VIEW_HOOKS:
        try:
            h(v)
        except Exception as e:
            log_event("sys", "Chat with Claude: tools view %s (%s)" % (getattr(h, "__name__", "?"), type(e).__name__))
    return v


_cc_state_ccf = cc_state


# wraps: cc_state
def cc_state():                                                # + 639zzzzk_claude_werkzeuge
    st = _cc_state_ccf()
    st["tools"] = ccf_view_all()
    return st


CCF_SET = {"claude_files_on": ("bool",), "claude_code_on": ("bool",), "claude_files_mb": ("int", 10, 20000), "claude_file_mb": ("int", 1, 200)}

def _639zzzzk_claude_werkzeuge_routes(app, reply, body):       # + 639zzzzk_claude_werkzeuge: /api/claude/tools
    from flask import g

    @app.route("/api/claude/tools", methods=["POST"])
    def ccf_api_tools():
        d = body(); L = norm_lang(d.get("lang") or CFG.get("lang"))
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only the administrator can chat with Claude (not with an app key, not in operator mode).", L)}, 403)
        k, ok_, err = str(d.get("key") or ""), True, ""
        if d.get("action") == "set":
            sp = CCF_SET.get(k)
            v = d.get("value")
            if sp is None:
                ok_, err = False, "unknown setting"
            elif sp[0] == "bool":
                CFG[k] = bool(v)
            elif sp[0] == "domains":                           # 639zzzzk_claude_y_internet: blocked domains
                v2 = ccw_domains(v) if "ccw_domains" in globals() else None
                if v2 is None:
                    ok_, err = False, "Only bare domains like example.com (optionally with a path), at most 50."
                else:
                    CFG[k] = v2
            else:
                try:
                    v = int(v)
                except (TypeError, ValueError):
                    v = None
                if v is None or not sp[1] <= v <= sp[2]:
                    ok_, err = False, "invalid value"
                else:
                    CFG[k] = v
            if ok_:
                save_settings()
                log_event("sys", "Chat with Claude: setting %s = %s" % (k, CFG[k]))
        return reply({"ok": ok_, "error": tr_err(err, L) if err else None, "tools": ccf_view_all()}, 200 if ok_ else 400)


ROUTE_HOOKS.append(_639zzzzk_claude_werkzeuge_routes)     # Phase 2 (P8a): the web routes of this part, in part order (550)


# ---- texts ------------------------------------------------------------------------------------------------------------------------------
CCF_TX = {
    "Done: «{path}» was overwritten.": ("Erledigt: «{path}» wurde überschrieben.", "C’est fait : «{path}» a été remplacé.", "Fatto: «{path}» è stato sovrascritto.",
                                         "Fatg: «{path}» è vegnì surscrit."),
    "Not overwritten:": ("Nicht überschrieben:", "Pas remplacé :", "Non sovrascritto:", "Betg surscrit:"),
    "Tools": ("Werkzeuge", "Outils", "Strumenti", "Utensils"),
    "Folder «🤖 Claude» in the digital backpack": ("Ordner «🤖 Claude» im Digitalen Rucksack", "Dossier «🤖 Claude» dans le sac à dos numérique",
        "Cartella «🤖 Claude» nello zaino digitale", "Ordinatur «🤖 Claude» en il satgados digital"),
    "Claude may list and read the files there (also in subfolders), create new ones (.txt, .md, .csv, .svg, .json) and make subfolders. Overwriting, moving and deleting only after your phrase; deleted files go to the trash «🗑», only you empty it. No other folders, no data of MoveEye.": (
        "Claude darf dort Dateien auflisten und lesen (auch in Unterordnern), neue anlegen (.txt, .md, .csv, .svg, .json) und Unterordner machen. Überschreiben, verschieben und löschen nur nach deiner Formel; Gelöschtes kommt in den Papierkorb «🗑», leeren kannst nur du. Keine anderen Ordner, keine Daten von MoveEye.",
        "Claude peut y lister et lire les fichiers (aussi dans les sous-dossiers), en créer de nouveaux (.txt, .md, .csv, .svg, .json) et créer des sous-dossiers. Remplacer, déplacer et supprimer seulement après ta formule ; ce qui est supprimé va dans la corbeille «🗑», toi seul la vides. Aucun autre dossier, aucune donnée de MoveEye.",
        "Claude può elencare e leggere i file (anche nelle sottocartelle), crearne di nuovi (.txt, .md, .csv, .svg, .json) e creare sottocartelle. Sovrascrivere, spostare ed eliminare solo dopo la tua formula; ciò che è eliminato va nel cestino «🗑», solo tu lo svuoti. Nessun’altra cartella, nessun dato di MoveEye.",
        "Claude po glistar e leger las datotecas (er en sutordinaturs), crear novas (.txt, .md, .csv, .svg, .json) e far sutordinaturs. Surscriver, spustar e stizzar mo suenter tia formla; quai ch’è stizzà va en il chanaster «🗑», mo ti al svidas. Nagins auters ordinaturs, naginas datas da MoveEye."),
    "Space in total (MB)": ("Platz gesamt (MB)", "Place totale (Mo)", "Spazio totale (MB)", "Plaz total (MB)"),
    "Per file (MB)": ("Pro Datei (MB)", "Par fichier (Mo)", "Per file (MB)", "Per datoteca (MB)"),
    "used": ("belegt", "utilisé", "occupato", "occupà"),
    "Run code": ("Code ausführen", "Exécuter du code", "Esegui codice", "Exequir code"),
    "Claude runs code in Anthropic’s sandbox (never on this device) and can make files (charts, CSV …) - they land in «🤖 Claude».": (
        "Claude führt Code in der Sandbox von Anthropic aus (nie auf diesem Gerät) und kann Dateien machen (Diagramme, CSV …) – sie landen in «🤖 Claude».",
        "Claude exécute du code dans le bac à sable d’Anthropic (jamais sur cet appareil) et peut créer des fichiers (graphiques, CSV …) – ils arrivent dans «🤖 Claude».",
        "Claude esegue codice nella sandbox di Anthropic (mai su questo dispositivo) e può creare file (grafici, CSV …) – finiscono in «🤖 Claude».",
        "Claude exequescha code en la sandbox d’Anthropic (mai sin quest apparat) e po crear datotecas (diagrams, CSV …) – ellas arrivan en «🤖 Claude»."),
    "Only with the format «Anthropic Messages».": ("Nur mit dem Format «Anthropic Messages».", "Seulement avec le format «Anthropic Messages».",
                                                   "Solo con il formato «Anthropic Messages».", "Mo cun il format «Anthropic Messages»."),
    "Costs: running code is billed by Anthropic by time - see the documentation.": (
        "Kosten: Code ausführen rechnet Anthropic nach Zeit ab – siehe Dokumentation.", "Coûts : Anthropic facture l’exécution de code au temps – voir la documentation.",
        "Costi: Anthropic fattura l’esecuzione del codice a tempo – vedi la documentazione.", "Custs: Anthropic quinta l’execuziun da code tenor il temp – guarda la documentaziun."),
    "Prices": ("Preise", "Prix", "Prezzi", "Pretschs"),
    "Code": ("Code", "Code", "Codice", "Code"),
    "Output": ("Ausgabe", "Sortie", "Output", "Output"),
    "Error": ("Fehler", "Erreur", "Errore", "Errur"),
    "listed": ("aufgelistet", "listé", "elencato", "glistà"),
    "read": ("gelesen", "lu", "letto", "legì"),
    "created": ("angelegt", "créé", "creato", "creà"),
    "asks to overwrite (say the phrase)": ("will überschreiben (Formel sagen)", "veut remplacer (dire la formule)", "vuole sovrascrivere (di’ la formula)",
                                           "vul surscriver (dir la formla)"),
    "loaded into the sandbox": ("in die Sandbox geladen", "chargé dans le bac à sable", "caricato nella sandbox", "chargià en la sandbox"),
    "saved": ("gespeichert", "enregistré", "salvato", "memorisà"),
    "The folder «🤖 Claude» is switched off.": ("Der Ordner «🤖 Claude» ist ausgeschaltet.", "Le dossier «🤖 Claude» est désactivé.", "La cartella «🤖 Claude» è disattivata.",
                                               "L’ordinatur «🤖 Claude» è deactivà."),
    "The file is too big for the folder «🤖 Claude».": ("Die Datei ist zu gross für den Ordner «🤖 Claude».", "Le fichier est trop grand pour le dossier «🤖 Claude».",
                                                        "Il file è troppo grande per la cartella «🤖 Claude».", "La datoteca è memia gronda per l’ordinatur «🤖 Claude»."),
    "The folder «🤖 Claude» is full.": ("Der Ordner «🤖 Claude» ist voll.", "Le dossier «🤖 Claude» est plein.", "La cartella «🤖 Claude» è piena.", "L’ordinatur «🤖 Claude» è plain."),
    "This path is not allowed.": ("Dieser Pfad ist nicht erlaubt.", "Ce chemin n’est pas autorisé.", "Questo percorso non è consentito.", "Quest percurs n’è betg permess."),
    "Only paths inside the folder «🤖 Claude» are allowed.": ("Nur Pfade im Ordner «🤖 Claude» sind erlaubt.", "Seuls les chemins dans le dossier «🤖 Claude» sont autorisés.",
        "Sono consentiti solo percorsi nella cartella «🤖 Claude».", "Mo percurs en l’ordinatur «🤖 Claude» èn permess."),
    "Only .txt, .md, .csv, .svg and .json files can be written.": ("Nur .txt-, .md-, .csv-, .svg- und .json-Dateien lassen sich schreiben.",
        "Seuls les fichiers .txt, .md, .csv, .svg et .json peuvent être écrits.", "Si possono scrivere solo file .txt, .md, .csv, .svg e .json.",
        "Mo datotecas .txt, .md, .csv, .svg e .json pon vegnir scrittas."),
    "Programs and scripts are not stored (rule of the digital backpack).": ("Programme und Skripte werden nicht gespeichert (Regel des Digitalen Rucksacks).",
        "Les programmes et scripts ne sont pas enregistrés (règle du sac à dos numérique).", "Programmi e script non vengono salvati (regola dello zaino digitale).",
        "Programs e scripts na vegnan betg memorisads (regla dal satgados digital)."),
    "The digital backpack is not available (storage missing).": ("Der Digitale Rucksack ist nicht verfügbar (Speicher fehlt).",
        "Le sac à dos numérique n’est pas disponible (stockage absent).", "Lo zaino digitale non è disponibile (memoria mancante).",
        "Il satgados digital n’è betg disponibel (memoria manca)."),
    "Too many folders in the digital backpack.": ("Zu viele Ordner im Digitalen Rucksack.", "Trop de dossiers dans le sac à dos numérique.",
        "Troppe cartelle nello zaino digitale.", "Memia blers ordinaturs en il satgados digital."),
    "This file cannot be written.": ("Diese Datei lässt sich nicht schreiben.", "Ce fichier ne peut pas être écrit.", "Questo file non può essere scritto.",
                                     "Questa datoteca na po betg vegnir scritta."),
    "This file exists already.": ("Diese Datei gibt es schon.", "Ce fichier existe déjà.", "Questo file esiste già.", "Questa datoteca exista gia."),
    "code execution is not available for this model": ("Code ausführen geht mit diesem Modell nicht", "l’exécution de code n’est pas disponible pour ce modèle",
        "l’esecuzione del codice non è disponibile per questo modello", "exequir code na va betg cun quest model"),
    "too many steps - the answer stops here": ("zu viele Schritte – die Antwort endet hier", "trop d’étapes – la réponse s’arrête ici",
        "troppi passaggi – la risposta si ferma qui", "memia blers pass – la resposta finescha qua"),
    "Open": ("Öffnen", "Ouvrir", "Apri", "Avrir"),
    "Pictures can only be read with the format «Anthropic Messages».": ("Bilder lassen sich nur mit dem Format «Anthropic Messages» lesen.",
        "Les images ne se lisent qu’avec le format «Anthropic Messages».", "Le immagini si leggono solo con il formato «Anthropic Messages».",
        "Maletgs pon vegnir legids mo cun il format «Anthropic Messages»."),
    "The PDF could not be read.": ("Das PDF liess sich nicht lesen.", "Le PDF n’a pas pu être lu.", "Il PDF non è stato letto.", "Il PDF n’ha betg pudì vegnir legì."),
    "The path needs a file name.": ("Der Pfad braucht einen Dateinamen.", "Le chemin a besoin d’un nom de fichier.", "Il percorso ha bisogno di un nome di file.",
                                    "Il percurs dovra in num da datoteca."),
    "The picture could not be read.": ("Das Bild liess sich nicht lesen.", "L’image n’a pas pu être lue.", "L’immagine non è stata letta.", "Il maletg n’ha betg pudì vegnir legì."),
    "This file cannot be read.": ("Diese Datei lässt sich nicht lesen.", "Ce fichier ne peut pas être lu.", "Questo file non può essere letto.", "Questa datoteca na po betg vegnir legida."),
    "This file is too big to read.": ("Diese Datei ist zu gross zum Lesen.", "Ce fichier est trop grand pour être lu.", "Questo file è troppo grande da leggere.",
                                      "Questa datoteca è memia gronda per leger."),
    "This file type cannot be read (text, PDF and pictures only).": ("Diesen Dateityp kann Claude nicht lesen (nur Text, PDF und Bilder).",
        "Ce type de fichier ne peut pas être lu (texte, PDF et images seulement).", "Questo tipo di file non può essere letto (solo testo, PDF e immagini).",
        "Quest tip da datoteca na po betg vegnir legì (mo text, PDF e maletgs)."),
    "This tool does not exist.": ("Dieses Werkzeug gibt es nicht.", "Cet outil n’existe pas.", "Questo strumento non esiste.", "Quest utensil n’exista betg."),
    "invalid value": ("ungültiger Wert", "valeur invalide", "valore non valido", "valur nunvalida"),
    "invalid file id": ("ungültige Datei-Kennung", "identifiant de fichier invalide", "ID file non valido", "identificaziun da datoteca nunvalida"),
    "the Files API sent no id": ("die Files API schickte keine Kennung", "l’API Files n’a envoyé aucun identifiant", "l’API Files non ha inviato un ID",
                                 "l’API Files n’ha tramess nagina identificaziun"),
    "No such file in «🤖 Claude».": ("Diese Datei gibt es in «🤖 Claude» nicht.", "Ce fichier n’existe pas dans «🤖 Claude».", "Questo file non esiste in «🤖 Claude».",
                                     "Questa datoteca n’exista betg en «🤖 Claude»."),
    "Upload failed.": ("Hochladen fehlgeschlagen.", "Échec de l’envoi.", "Caricamento non riuscito.", "Chargiar si ha betg reussì."),
    "The storage cannot be written to.": ("Der Speicher lässt sich nicht beschreiben.", "Impossible d’écrire sur le stockage.", "Impossibile scrivere sulla memoria.",
                                          "Impussibel da scriver sin la memoria."),
    "the Files API answered.": ("die Files API meldete einen Fehler.", "l’API Files a signalé une erreur.", "l’API Files ha segnalato un errore.",
                                "l’API Files ha annunzià in sbagl."),
    "not found": ("nicht gefunden", "introuvable", "non trovato", "betg chattà"),
    "Claude stopped before giving a result.": ("Claude hat aufgehört, bevor ein Ergebnis kam.", "Claude s’est arrêté avant de donner un résultat.",
        "Claude si è fermato prima di dare un risultato.", "Claude ha smess avant che dar in resultat."),
    "Continue": ("Weiter", "Continuer", "Continua", "Vinavant"),
    "Done: «{a}» moved to «{b}».": ("Erledigt: «{a}» nach «{b}» verschoben.", "C’est fait : «{a}» déplacé vers «{b}».", "Fatto: «{a}» spostato in «{b}».",
                                     "Fatg: «{a}» spustà en «{b}»."),
    "Done: «{path}» is in the trash «🤖 Claude/🗑».": ("Erledigt: «{path}» liegt im Papierkorb «🤖 Claude/🗑».", "C’est fait : «{path}» est dans la corbeille «🤖 Claude/🗑».",
        "Fatto: «{path}» è nel cestino «🤖 Claude/🗑».", "Fatg: «{path}» è en il chanaster «🤖 Claude/🗑»."),
    "Done: the empty folder «{path}» was deleted.": ("Erledigt: der leere Ordner «{path}» wurde gelöscht.", "C’est fait : le dossier vide «{path}» a été supprimé.",
        "Fatto: la cartella vuota «{path}» è stata eliminata.", "Fatg: l’ordinatur vid «{path}» è vegnì stizzà."),
    "Not done:": ("Nicht ausgeführt:", "Pas fait :", "Non eseguito:", "Betg fatg:"),
    "asks to move (say the phrase)": ("will verschieben (Formel sagen)", "veut déplacer (dire la formule)", "vuole spostare (di’ la formula)", "vul spustar (dir la formla)"),
    "asks to delete (say the phrase)": ("will löschen (Formel sagen)", "veut supprimer (dire la formule)", "vuole eliminare (di’ la formula)", "vul stizzar (dir la formla)"),
    "moved": ("verschoben", "déplacé", "spostato", "spustà"),
    "moved to the trash": ("in den Papierkorb gelegt", "mis à la corbeille", "spostato nel cestino", "mess en il chanaster"),
    "not moved": ("nicht verschoben", "pas déplacé", "non spostato", "betg spustà"),
    "not deleted": ("nicht gelöscht", "pas supprimé", "non eliminato", "betg stizzà"),
    "folder deleted": ("Ordner gelöscht", "dossier supprimé", "cartella eliminata", "ordinatur stizzà"),
    "Only the owner empties the trash «🗑» - nothing can be put into it.": ("Den Papierkorb «🗑» leert nur der Besitzer – hinein kann nichts gelegt werden.",
        "Seul le propriétaire vide la corbeille «🗑» – on ne peut rien y mettre.", "Solo il proprietario svuota il cestino «🗑» – non vi si può mettere nulla.",
        "Mo il possessur svida il chanaster «🗑» – i na po vegnir mess nagut lien."),
    "Only the owner empties the trash «🗑» (in the digital backpack).": ("Den Papierkorb «🗑» leert nur der Besitzer (im Digitalen Rucksack).",
        "Seul le propriétaire vide la corbeille «🗑» (dans le sac à dos numérique).", "Solo il proprietario svuota il cestino «🗑» (nello zaino digitale).",
        "Mo il possessur svida il chanaster «🗑» (en il satgados digital)."),
    "Use backpack_delete to put a file into the trash.": ("In den Papierkorb nur über «löschen».", "Dans la corbeille seulement via «supprimer».",
        "Nel cestino solo tramite «elimina».", "En il chanaster mo cun «stizzar»."),
    "There is already a file with this name - choose another one.": ("Eine Datei mit diesem Namen gibt es schon – anderen wählen.",
        "Un fichier de ce nom existe déjà – choisis-en un autre.", "Esiste già un file con questo nome – scegline un altro.", "I dat gia ina datoteca cun quest num – tscherna in auter."),
    "The file is already there.": ("Die Datei ist schon dort.", "Le fichier y est déjà.", "Il file è già lì.", "La datoteca è gia là."),
    "No such file or folder in «🤖 Claude».": ("Diese Datei oder diesen Ordner gibt es in «🤖 Claude» nicht.", "Ce fichier ou dossier n’existe pas dans «🤖 Claude».",
        "Questo file o cartella non esiste in «🤖 Claude».", "Questa datoteca u quest ordinatur n’exista betg en «🤖 Claude»."),
    "The folder is not empty - only empty folders can be deleted.": ("Der Ordner ist nicht leer – nur leere Ordner lassen sich löschen.",
        "Le dossier n’est pas vide – seuls les dossiers vides peuvent être supprimés.", "La cartella non è vuota – si possono eliminare solo cartelle vuote.",
        "L’ordinatur n’è betg vid – mo ordinaturs vids pon vegnir stizzads."),
    "Too many open actions - wait for the user's answer.": ("Zu viele offene Aktionen – auf die Antwort warten.", "Trop d’actions en attente – attendre la réponse.",
        "Troppe azioni in sospeso – attendere la risposta.", "Memia bleras acziuns avertas – spetgar la resposta."),
    "folder ready": ("Ordner bereit", "dossier prêt", "cartella pronta", "ordinatur pront"),
    "code results go here": ("Code-Ergebnisse kommen hierher", "les résultats du code arrivent ici", "i risultati del codice arrivano qui",
                             "ils resultats dal code arrivan qua"),
    "The path needs a folder name.": ("Der Pfad braucht einen Ordnernamen.", "Le chemin a besoin d’un nom de dossier.", "Il percorso ha bisogno di un nome di cartella.",
                                      "Il percurs dovra in num d’ordinatur."),
    "The folder path is too long.": ("Der Ordnerpfad ist zu lang.", "Le chemin du dossier est trop long.", "Il percorso della cartella è troppo lungo.",
                                     "Il percurs da l’ordinatur è memia lung."),
    "This folder does not exist.": ("Diesen Ordner gibt es nicht.", "Ce dossier n’existe pas.", "Questa cartella non esiste.", "Quest ordinatur n’exista betg."),
    "Delete the subfolders first.": ("Zuerst die Unterordner löschen.", "Supprime d’abord les sous-dossiers.", "Elimina prima le sottocartelle.",
                                     "Stizza l’emprim ils sutordinaturs."),
}
hx_register(CCF_TX)
_CC_DE.update({_k: DE.get(_k, _k) for _k in CCF_TX})

_HELP_CCF = {
    "de": ('<section id="claude-werkzeuge" data-icon="🧰"><h2>Claude: Ordner und Code</h2><ul>'
           '<li><b>Ordner «🤖 Claude»</b> im Digitalen Rucksack (ab Werk da, Unterordner als «🤖 Claude › …»): Claude darf dort Dateien auflisten, lesen '
           '(Text auch SVG, JSON, HTML, Code; PDF als Text; Bilder) und <b>neue</b> Text-Dateien anlegen (.txt, .md, .csv, .svg, .json). Eine bestehende Datei überschreibt MoveEye nur, wenn '
           'deine <b>nächste</b> Nachricht die Formel ist (ab Werk «So sei es», wie bei Blinki). Verschieben / umbenennen und löschen ebenfalls nur nach der Formel (mehrere Aktionen warten auf dieselbe Formel): eine gelöschte Datei kommt in den <b>Papierkorb «🤖 Claude/🗑»</b> (bei gleichem Namen mit Nummer) und lässt sich zurückholen; leere Ordner darf Claude löschen, volle nie. Den Papierkorb leerst nur du im Rucksack (Ordner «🗑» löschen), Claude nie. Keine anderen Ordner, keine '
           'Daten von MoveEye. <b>Unterordner</b> (bis 8 Ebenen): Claude legt sie selbst an (auch für Code-Ergebnisse) und liest, listet und schreibt darin '
           'nach denselben Regeln; du legst sie im Rucksack mit «📁+ Neuer Ordner» an, während du in «🤖 Claude» bist. Pfade ausserhalb von «🤖 Claude» '
           '(«..», «/…») lehnt MoveEye ab. Ein Ordner mit Unterordnern lässt sich erst löschen, wenn sie weg sind. Grenzen: 500 MB gesamt, 10 MB pro Datei (einstellbar). Jede Datei von Claude steht im Protokoll und als Link im Chat.</li>'
           '<li><b>PDF lesen</b> braucht pdftotext (Paket poppler-utils). Fehlt es, sagt Claude es, und im Chat (und in der Selbstdiagnose, Zeile «PDF lesen») '
           'erscheint der Knopf «📄 PDF-Lesen einrichten» – MoveEye installiert es mit apt (braucht Internet, nie während eines Alarms). Nach einem Update '
           'versucht MoveEye es einmal still im Hintergrund. Auf dem Webspace installiert MoveEye nichts.</li>'
           '<li><b>Code ausführen</b> (ab Werk an, nur Format «Anthropic Messages»): Claude rechnet in der Sandbox von Anthropic, nie auf dem Gerät. '
           'Dateien aus «🤖 Claude» lädt Claude bei Bedarf hoch, MoveEye löscht diese Uploads nach der Antwort wieder; Ergebnisse (Diagramme, CSV …) '
           'legt MoveEye als neue Dateien in «🤖 Claude». Im Chat zeigt «Code» (aufklappbar) den Code, die Ausgabe und Fehler. Kosten rechnet Anthropic nach Zeit ab '
           '(Link in den Einstellungen des Chats).</li>'
           '<li>Beides gilt im Text-Chat und am Gerät per Sprache; einstellen unter «⚙️ Werkzeuge» im Chat (nur Administrator).</li>'
           '</ul></section>\n'),
    "en": ('<section id="claude-werkzeuge" data-icon="🧰"><h2>Claude: folder and code</h2><ul>'
           '<li><b>Folder «🤖 Claude»</b> in the digital backpack (there from the start, subfolders as «🤖 Claude › …»): Claude may list and read files '
           '(text incl. SVG, JSON, HTML, code; PDF as text; pictures) and create <b>new</b> text files (.txt, .md, .csv, .svg, .json). MoveEye overwrites an existing file only if your <b>next</b> '
           'message is the phrase («So sei es» by default, as with Blinki). Moving / renaming and deleting also only after the phrase (several actions wait for the same phrase): a deleted file goes to the <b>trash «🤖 Claude/🗑»</b> (same name: with a number) and can be restored; Claude may delete empty folders, never full ones. Only you empty the trash in the backpack (delete the folder «🗑»), never Claude. No other folders, no data of MoveEye. <b>Subfolders</b> '
           '(up to 8 levels): Claude makes them itself (also for code results) and lists, reads and writes in them by the same rules; you make them in the '
           'backpack with «📁+ New folder» while you are in «🤖 Claude». Paths outside «🤖 Claude» («..», «/…») are refused. A folder with subfolders can '
           'only be deleted once they are gone. Limits: '
           '500 MB in total, 10 MB per file (adjustable). Every file of Claude is in the log and linked in the chat.</li>'
           '<li><b>Reading PDFs</b> needs pdftotext (package poppler-utils). If it is missing, Claude says so and the chat (and the self-check, line «PDF reading») '
           'shows the button «📄 Set up PDF reading» – MoveEye installs it with apt (needs internet, never during an alarm). After an update MoveEye '
           'tries it once quietly in the background. On a web space MoveEye installs nothing.</li>'
           '<li><b>Run code</b> (on by default, only format «Anthropic Messages»): Claude computes in Anthropic’s sandbox, never on the device. Claude '
           'uploads files of «🤖 Claude» when needed, MoveEye deletes these uploads after the answer; results (charts, CSV …) become new files in '
           '«🤖 Claude». In the chat «Code» (fold-out) shows the code, the output and errors. Anthropic bills the time (link in the chat settings).</li>'
           '<li>Both work in the text chat and by voice at the device; settings under «⚙️ Tools» in the chat (administrator only).</li>'
           '</ul></section>\n'),
    "fr": ('<section id="claude-werkzeuge" data-icon="🧰"><h2>Claude : dossier et code</h2><ul>'
           '<li>Dossier «🤖 Claude» du sac à dos numérique : Claude peut lister, lire (texte, PDF, images) et créer de <b>nouveaux</b> fichiers texte '
           '(.txt, .md, .csv, .svg, .json). Remplacer seulement si ton message suivant est la formule («So sei es»), déplacer et supprimer aussi seulement après la formule ; un fichier supprimé va dans la corbeille «🤖 Claude/🗑», toi seul la vides. Sous-dossiers (8 niveaux) : Claude les crée lui-même, toi avec «📁+ Nouveau dossier» dans «🤖 Claude». 500 Mo au total, 10 Mo par fichier. PDF : il faut pdftotext (poppler-utils) – bouton «📄 Configurer la lecture PDF» dans la discussion.</li>'
           '<li>Exécuter du code (format Anthropic) : dans le bac à sable d’Anthropic, jamais sur l’appareil ; les résultats arrivent dans «🤖 Claude». '
           'Le code, la sortie et les erreurs sont visibles dans la discussion. Coûts selon Anthropic (lien dans les réglages).</li>'
           '</ul></section>\n'),
    "it": ('<section id="claude-werkzeuge" data-icon="🧰"><h2>Claude: cartella e codice</h2><ul>'
           '<li>Cartella «🤖 Claude» dello zaino digitale: Claude può elencare, leggere (testo, PDF, immagini) e creare <b>nuovi</b> file di testo '
           '(.txt, .md, .csv, .svg, .json). Sovrascrivere solo se il tuo messaggio successivo è la formula («So sei es»), spostare ed eliminare anche solo dopo la formula; un file eliminato va nel cestino «🤖 Claude/🗑», solo tu lo svuoti. Sottocartelle (8 livelli): Claude le crea da sé, tu con «📁+ Nuova cartella» in «🤖 Claude». 500 MB in totale, 10 MB per file. PDF: serve pdftotext (poppler-utils) – pulsante «📄 Configura la lettura PDF» nella chat.</li>'
           '<li>Esegui codice (formato Anthropic): nella sandbox di Anthropic, mai sul dispositivo; i risultati finiscono in «🤖 Claude». Codice, output ed '
           'errori sono visibili nella chat. Costi secondo Anthropic (link nelle impostazioni).</li>'
           '</ul></section>\n'),
    "rm": ('<section id="claude-werkzeuge" data-icon="🧰"><h2>Claude: ordinatur e code</h2><ul>'
           '<li>Ordinatur «🤖 Claude» dal satgados digital: Claude po glistar, leger (text, PDF, maletgs) e crear <b>novas</b> datotecas da text '
           '(.txt, .md, .csv, .svg, .json). Surscriver mo sche tes proxim messadi è la formla («So sei es»), spustar e stizzar er mo suenter la formla; ina datoteca stizzada va en il chanaster «🤖 Claude/🗑», mo ti al svidas. Sutordinaturs (8 nivels): Claude als fa sez, ti cun «📁+ Nov ordinatur» en «🤖 Claude». 500 MB total, 10 MB per datoteca. PDF: dovra pdftotext (poppler-utils) – buttun «📄 Endrizzar la lectura PDF» en il chat.</li>'
           '<li>Exequir code (format Anthropic): en la sandbox d’Anthropic, mai sin l’apparat; ils resultats arrivan en «🤖 Claude». Code, output ed '
           'errurs èn visibels en il chat. Custs tenor Anthropic (link en ils parameters).</li>'
           '</ul></section>\n'),
}


def _help_ccf(doc, lang):
    if 'id="claude-werkzeuge"' in doc or not _HELP_CCF.get(lang):
        return doc
    i = doc.find('<section id="tips"')
    return doc[:i] + _HELP_CCF[lang] + doc[i:] if i >= 0 else doc


_hp_en_ccf = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_ccf > 0:
    HELP_PAGE = _help_ccf(HELP_PAGE[:_hp_en_ccf], "de") + _help_ccf(HELP_PAGE[_hp_en_ccf:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_ccf(HELP_X[_L], _L)


def ccf_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in CCF_TX), "texts in 5 languages"
    assert not any("ß" in v[0] for v in CCF_TX.values()), "Swiss German: no ß"
    for r in ("view", "family", "kid", "custom"):
        assert not role_allows(r, "/api/claude/tools", "POST", {}), "only the administrator"
    for bad in ("../x.md", "/etc/passwd", "a/../../b.md", "a\\b.md", "C:/x.md", "~/x.md", ".hidden.md", "a/./b.md", "x\x00.md", "a›b/c.md", "a//b.md"):
        assert ccf_split(bad)[0] is None, bad
    assert ccf_split("notes/2026/liste.md")[0] == (["notes", "2026"], "liste.md") and ccf_split("🤖 Claude/x.csv")[0] == ([], "x.csv")
    assert ccf_split("", want_file=False)[0] == ([], "") and ccf_split("a/b/c/d/e.md")[0] is not None and ccf_split("/".join("d%d" % k for k in range(9)) + "/e.md")[0] is None, "depth"
    assert ccf_is_mine(CCF_ROOT) and ccf_is_mine(CCF_ROOT + CCF_SEP + "a") and not ccf_is_mine("🤖 Claudette") and not ccf_is_mine("")
    names = [t["name"] for t in ccf_tool_defs("anthropic")] + [t["function"]["name"] for t in ccf_tool_defs("openai")]
    assert "backpack_delete" in names and not any(("empty" in n or "remove" in n or "purge" in n) for n in names), "delete only to the trash, no tool to empty it"
    assert "never empty the trash" in CCF_SYS and CCF_TRASH == "🗑"
    assert 'id="claude-werkzeuge"' in HELP_PAGE and CCX_TOOL_TYPES[0].startswith("code_execution_")
    return "only the administrator, paths strictly inside «🤖 Claude» (no .., no absolute, no other folder), delete only into the trash, texts"


SELFTEST_EXTRA.append(("Chat with Claude: folder «🤖 Claude» and code in the sandbox (639zzzzk_claude_werkzeuge)", ccf_selftest))
'''
zd_exec(CLAUDE_WERKZEUGE_PY, '639zzzzk_claude_werkzeuge.py')
