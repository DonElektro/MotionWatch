#@ MoveEye – Teil 639zzzzk_blinki_namen: Eigennamen in der Spracherkennung – Hinweis an whisper.cpp / Cloud (MoveEye, Blinki, Claude, Rucksack) und eine vorsichtige Korrektur danach («Movie», «Move Eye» → MoveEye, «Blinky» → Blinki, «Klaut» → Claude), erweiterbar im Experten-Modus. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm
#@ Einstieg: stn_fix(), stn_check(), stn_prompt()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/dateimanager_test.py, werkzeuge/namen_sprache_test.py, werkzeuge/schliessen_alle_test.py, werkzeuge/videos_holen_test.py,
#@    bkfrag_selftest, bks_selftest, stn_selftest
#@ Entscheide: Namen in der Spracherkennung korrigieren (MoveEye, Blinki, Claude; Besitzer 06.12.2026)
# ----------------------------------------------------------------------------
# Wunsch des Besitzers (06.12.2026): die Spracherkennung (Whisper am Gerät, 🎙 im Chat / Handy, Blinki) macht aus «MoveEye» oft
# «Move Eye», «Movie», «Mofa», «Moviey», «Muvi», «Move I»; aus «Blinki» «Blinky / Blinkie»; aus «Claude» «Klaut / Clod / Klo».
#  Hinweis    whisper-cli bekommt «--prompt» (geprüft in whisper.cpp v1.9.5, examples/cli/cli.cpp: initial prompt), die Cloud
#             (OpenAI /audio/transcriptions) das Feld «prompt». Kurz: «MoveEye, Blinki, Claude, Rucksack.» (Sprache der Seite) + die
#             eigenen Namen. Gibt Whisper bei Stille nur den Hinweis zurück, gilt das als «nichts verstanden». Vosk kennt keinen
#             Hinweis (nur die Korrektur).
#  Korrektur  stn_fix(text, lang) nach jeder Erkennung (blinki_stt_pcm: Blinki am Gerät / Handy, Claude-Sprache, Gespräch per QR,
#             🎙 im Chat) und für Text aus der Spracherkennung des Browsers (Claude-Führer: «voice» im Auftrag), serverseitig vor
#             Claude / Blinki. Nur ganze Wörter / Wortgruppen, Gross / Klein egal:
#               sicher   «Move Eye», «Move-Eye», «moveeye» (= der Name mit Leerzeichen / Bindestrich / anderer Schreibweise): immer.
#               sonst    nur, wenn der Satz sonst MoveEye-Bezug hat (Kamera, Einstellung, Alarm, Gerät, Rucksack, Blinki … in
#                        de / fr / it / rm / en), am Satzanfang, als Anrede («Hallo Movie», «…, Movie?») – und nie nach «ein / einen /
#                        a / the / un / una …» oder «ins / aufs / im …» («einen Movie schauen», «aufs Klo» bleiben), nie in Adressen /
#                        Dateinamen («movie.mp4»), nie mit Bindestrich weiter («Movie-Abend»).
#               «Klaut» / «Klo» (gewöhnliche deutsche Wörter): nicht nur weil sie am Satzanfang stehen – nur mit Bezug oder als Anrede.
#  Einstellung stn_names (Mikrofon, nur Experte, nur Administrator): eigene Namen «Ziel: Variante, Variante; …», z. B.
#             «MoveEye: Moovie; Zelti: Zeltie» – gilt wie die mitgelieferten (die bleiben immer).
#  Regel      «🤖 Claude/📏 Regeln/Namen.md» (Teil 639zzzzk_claude_z_regeln, ccm_names_rule): einmal angelegt, nie überschrieben.
# Test: werkzeuge/namen_sprache_test.py.
# ----------------------------------------------------------------------------
CFG.setdefault("stn_names", ""); DEFAULTS.setdefault("stn_names", "")
if "FACTORY_CFG" in globals():
    FACTORY_CFG.setdefault("stn_names", "")
USER_SETTINGS_DENY.add("stn_names"); APPKEY_DENY_KEYS.add("stn_names")
TEXTS.append(("Microphone", "stn_names", "Speech recognition: own names (name: variant, variant; …)", "str", None))
TEXT_SPECS["stn_names"] = ("str", None)
STN_MAX = 600
SET_HELP["stn_names"] = ("Speech recognition often mishears names. MoveEye already corrects «Movie», «Move Eye», «Mofa» … to MoveEye, «Blinky» to "
                         "Blinki and «Klaut» to Claude when the sentence is about the device. Add your own: «name: variant, variant», several "
                         "separated with «;», e.g. «MoveEye: Moovie; Zelti: Zeltie».", "Empty.")
_HX_STN = {
    "Speech recognition: own names (name: variant, variant; …)":
        ("Spracherkennung: eigene Namen (Name: Variante, Variante; …)", "Reconnaissance vocale : noms propres (nom : variante, variante ; …)",
         "Riconoscimento vocale: nomi propri (nome: variante, variante; …)", "Renconuschientscha da la vusch: agens nums (num: variant, variant; …)"),
    SET_HELP["stn_names"][0]:
        ("Die Spracherkennung verhört sich oft bei Namen. MoveEye macht schon aus «Movie», «Move Eye», «Mofa» … MoveEye, aus «Blinky» "
         "Blinki und aus «Klaut» Claude, wenn es im Satz um das Gerät geht. Eigene dazu: «Name: Variante, Variante», mehrere mit «;» "
         "getrennt, z. B. «MoveEye: Moovie; Zelti: Zeltie».",
         "La reconnaissance vocale entend souvent mal les noms. MoveEye corrige déjà «Movie», «Move Eye», «Mofa» … en MoveEye, «Blinky» "
         "en Blinki et «Klaut» en Claude quand la phrase parle de l’appareil. Ajoute les tiens : «nom : variante, variante», plusieurs "
         "séparés par «;», p. ex. «MoveEye: Moovie; Zelti: Zeltie».",
         "Il riconoscimento vocale capisce spesso male i nomi. MoveEye corregge già «Movie», «Move Eye», «Mofa» … in MoveEye, «Blinky» "
         "in Blinki e «Klaut» in Claude quando la frase parla del dispositivo. Aggiungi i tuoi: «nome: variante, variante», più voci "
         "separate da «;», p. es. «MoveEye: Moovie; Zelti: Zeltie».",
         "La renconuschientscha da la vusch auda savens nums fallì. MoveEye curregia gia «Movie», «Move Eye», «Mofa» … en MoveEye, «Blinky» "
         "en Blinki e «Klaut» en Claude, sch’i va en la frasa per l’apparat. Agens vinavant: «num: variant, variant», plirs separads "
         "cun «;», p. ex. «MoveEye: Moovie; Zelti: Zeltie»."),
    "Empty.": ("Leer.", "Vide.", "Vuoto.", "Vid."),
    "own names: «name: variant, variant», several with «;» (at most 600 characters)":
        ("eigene Namen: «Name: Variante, Variante», mehrere mit «;» (höchstens 600 Zeichen)",
         "noms propres : «nom : variante, variante», plusieurs avec «;» (600 caractères au plus)",
         "nomi propri: «nome: variante, variante», più voci con «;» (al massimo 600 caratteri)",
         "agens nums: «num: variant, variant», plirs cun «;» (maximalmain 600 caracters)"),
}
hx_register(_HX_STN)


def stn_check(v):
    """'' or the English reason why the own names are not valid (set_text, Teil 030)"""
    v = str(v or "")
    if len(v) > STN_MAX or any(ord(c) < 32 for c in v):
        return "own names: «name: variant, variant», several with «;» (at most 600 characters)"
    for part in (p.strip() for p in v.split(";")):
        if part and (part.count(":") != 1 or not part.split(":")[0].strip() or not part.split(":")[1].strip()):
            return "own names: «name: variant, variant», several with «;» (at most 600 characters)"
    return ""


def stn_fix(text, lang=None):                                   # without the zip: the text stays as it is
    return text


def stn_prompt(lang=None):                                      # without the zip: no hint
    return ""


BLINKI_NAMEN_PY = r'''
STN_BASE = (("MoveEye", ("Move Eye", "Move-Eye", "Moveeye", "Movie", "Mofa", "Moviey", "Muvi", "Move I")),
            ("Blinki", ("Blinky", "Blinkie", "Blinki")),
            ("Claude", ("Klaut", "Clod", "Klo", "Claude")))
STN_WEAK = {"klaut", "klo"}                                     # ordinary German words: never only because they start the sentence
STN_HINT = {"de": "Rucksack", "rm": "Rucksack", "fr": "sac à dos", "it": "zaino", "en": "backpack"}
# words that are never followed by the name (a noun of everyday speech: «einen Movie schauen», «aufs Klo», «a movie»)
STN_BLOCK = {"ein", "eine", "einen", "einem", "einer", "eines", "kein", "keine", "keinen", "keinem", "keiner", "ins", "aufs", "im", "zum",
             "vom", "beim", "a", "an", "the", "this", "un", "une", "le", "la", "les", "du", "una", "uno", "il", "lo", "ina", "mein",
             "dein", "ihr", "my", "your", "mon", "ton", "mio", "tuo", "mes", "per", "pour", "for", "für", "fuer", "schauen", "watch", "voir"}
STN_GREET = {"hallo", "hey", "hoi", "hi", "salü", "sali", "grüezi", "gruezi", "ciao", "salut", "bonjour", "allegra", "hello", "ok", "okay",
             "he", "bonsoir", "buongiorno", "buonasera", "bun", "di", "dear", "liebe", "lieber"}
# MoveEye context in de / fr / it / rm / en (start of a word, lower case)
STN_CTX = ("kamera", "camera", "caméra", "telecamera", "einstell", "setting", "réglage", "reglage", "paramètre", "parametre", "parameter",
           "impostaz", "alarm", "allarm", "gerät", "geraet", "device", "appareil", "dispositiv", "apparat", "schutz", "protect", "protez",
           "pushnach", "push", "wärmebild", "waermebild", "thermal", "thermique", "termic", "erkenn", "detect", "détect", "rilev",
           "menü", "menu", "rucksack", "backpack", "zaino", "servo", "akku", "batter", "lautsprech", "speaker", "haut-parleur",
           "altoparl", "mikrofon", "microphone", "microfono", "aufnahme", "recording", "enregistr", "registraz", "update", "version",
           "simulat", "sensor", "capteur", "funktion", "function", "fonction", "funzion", "nachtmodus", "zelt", "tent", "tente",
           "tenda", "blinki", "claude", "moveeye", "schalt", "switch", "licht", "light", "lumière", "luce", "wecker", "radar")
STN_CTX_EXACT = {"app", "web", "led", "ki", "ia", "ai", "wlan", "wifi", "pi"}
_STN = {"src": None, "rules": []}


def stn_rules():
    """[(target, compiled pattern, {lower variant: sure})] - the delivered names + the own ones (setting stn_names)"""
    src = str(CFG.get("stn_names") or "")
    if _STN["src"] == src:
        return _STN["rules"]
    table = {}
    order = []
    for t, vs in STN_BASE:
        table.setdefault(t, []).extend(vs); order.append(t)
    if not stn_check(src):
        for part in (p.strip() for p in src.split(";")):
            if ":" not in part:
                continue
            t, vs = part.split(":", 1)
            t = re.sub(r"\s+", " ", t).strip()[:40]
            if not t:
                continue
            key = next((o for o in order if o.lower() == t.lower()), None)
            if key is None:
                order.append(t); table[t] = []; key = t
            table[key].extend(v for v in (re.sub(r"\s+", " ", x).strip()[:40] for x in vs.split(",")) if v)
    rules = []
    for t in order:
        flat = re.sub(r"[\s\-]+", "", t).lower()
        vs = {}
        for v in table[t] + [t]:
            vs[v.lower()] = re.sub(r"[\s\-]+", "", v).lower() == flat
        alts = sorted(vs, key=len, reverse=True)
        pat = r"(?<![\w./@#\\-])(" + "|".join(r"[\s\-]+".join(re.escape(w) for w in re.split(r"[\s\-]+", a) if w) for a in alts) + r")(?![\w@]|[./\\-]\w)"
        rules.append((t, re.compile(pat, re.I), vs))
    _STN.update(src=src, rules=rules)
    return rules


def _stn_ctx(words):
    for w in words:
        if w in STN_CTX_EXACT or any(w.startswith(c) for c in STN_CTX):
            return True
    return False


def stn_fix(text, lang=None):
    """the text of a speech recognition -> the same text with the names spelt right (careful: in doubt nothing changes)"""
    text = str(text or "")
    if not text.strip():
        return text
    for target, rx, vs in stn_rules():
        out, pos = [], 0
        for m in rx.finditer(text):
            found = m.group(1)
            key = re.sub(r"[\s\-]+", " ", found).lower()
            sure = vs.get(key)
            if sure is None:
                sure = next((s for k, s in vs.items() if re.sub(r"[\s\-]+", " ", k) == key), False)
            if found == target:
                continue
            ok_ = bool(sure)
            if not ok_:
                before = text[:m.start()]
                sent = re.split(r"[.!?…]\s+|\n", before)[-1]
                prev = re.findall(r"\w+", sent.lower())
                after = text[m.end():]
                start = not sent.strip(" \t\"'«»„“‚‘-–")
                lead = prev[-1] if prev else ""
                if lead in STN_BLOCK:
                    continue
                rest_words = re.findall(r"\w+", (text[:m.start()] + " " + text[m.end():]).lower())
                voc_after = re.match(r"\s*([,?!.…:]|$)", after) is not None
                greet = bool(prev) and lead in STN_GREET and re.search(r"\w+[\s,]*$", sent) is not None and len(prev) <= 2
                voc = (start and voc_after) or (before.rstrip().endswith(",") and re.match(r"\s*([?!.…]|$)", after) is not None)
                weak = key in STN_WEAK
                ctx = _stn_ctx(w for w in rest_words if w != key)
                ok_ = ctx or greet or voc or (start and not weak)
            if ok_:
                out.append(text[pos:m.start()]); out.append(target); pos = m.end()
        if out:
            out.append(text[pos:]); text = "".join(out)
    return text


def stn_prompt(lang=None):
    """the hint for whisper: the names, in the language of the page («MoveEye, Blinki, Claude, Rucksack.»)"""
    L = norm_lang(lang or CFG.get("lang"))
    names = [t for t, _r, _v in stn_rules()]
    names.append(STN_HINT.get(L, STN_HINT["en"]))
    s = ", ".join(dict.fromkeys(names))
    return (s[:200].rsplit(",", 1)[0] if len(s) > 200 else s) + "."


def stn_is_prompt(text, lang=None):
    """whisper sometimes gives back only the hint when it hears nothing"""
    f = lambda s: re.sub(r"[\W_]+", "", str(s or "")).lower()
    return bool(text) and f(text) == f(stn_prompt(lang))


def stn_selftest():
    assert stn_fix("Movie, wie ist der Akku?", "de") == "MoveEye, wie ist der Akku?"
    assert stn_fix("wir schauen einen Movie", "de") == "wir schauen einen Movie"
    assert stn_fix("Ich muss aufs Klo", "de") == "Ich muss aufs Klo"
    assert stn_fix("Hey Blinky, wie spät ist es?", "de") == "Hey Blinki, wie spät ist es?"
    assert stn_fix("öffne movie.mp4", "de") == "öffne movie.mp4"
    assert stn_check("MoveEye: Moovie; Zelti: Zeltie") == "" and stn_check("ohne Doppelpunkt")
    assert stn_prompt("de").startswith("MoveEye, Blinki, Claude, Rucksack")
    for k in _HX_STN:
        assert DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")), k
    return "names: hint for whisper, careful correction, own names, texts in 5 languages"


SELFTEST_EXTRA.append(("Speech recognition: names MoveEye / Blinki / Claude (639zzzzk_blinki_namen)", stn_selftest))
'''
zd_exec(BLINKI_NAMEN_PY, '639zzzzk_blinki_namen.py')
