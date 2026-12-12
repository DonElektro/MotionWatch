#@ MoveEye – Teil 639zzzzk_claude_sprache: «Chatten mit Claude» per Sprache – am Gerät eine Sprach-Sitzung (Admin-QR-Karte «🤖 Gespräch mit Claude»: Mikrofon → Spracherkennung wie Blinki → Claude-Chat → Antwort mit Piper aus dem Lautsprecher → wieder zuhören), am Handy 🎙 im Chat und «Antwort vorlesen: aus / Handy / MoveEye-Lautsprecher». Unterbrechen mit «Alarm quittieren» oder 2× klatschen; Alarm hat Vorrang. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: blinki, programm, web
#@ Einstieg: _639zzzzk_claude_sprache_routes() (ROUTE_HOOKS: /api/claude/say (POST), /api/claude/hush (POST), /api/claude/voice (POST)), ccv_block(),
#@    ccv_norm(), ccv_units()
#@ Überschreibt: SoundEvents.feed (639zzzzk_blinki_z_sprache), blinki_listen (639zzzzk_blinki_z_sprache), blinki_session_start (639zzzzk_blinki_zzz_steuern),
#@    cc_state (639zzzzk_claude_chat), qrk_make_param (639zzzzk_blinki_zzz_steuern), qrk_what (639zzzzk_blinki_zzz_steuern)
#@ Startet: –
#@ Tests: werkzeuge/claude_sprache_test.py, werkzeuge/claude_sprechmodus_test.py, werkzeuge/claude_stimme_test.py, werkzeuge/dateimanager_test.py,
#@    werkzeuge/schliessen_alle_test.py, bkfrag_selftest, bks_selftest, ccv_selftest
#@ Entscheide: «Chatten mit Claude» per Sprache, Sitzung nur durch den Administrator (Besitzer 03.12.2026); Sprechmodus: beim Vorlesen keine Emojis /
#@    Symbole, keine «Ampel:»-Zeile (Besitzer 12.12.2026)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (03.12.2026): «Chatten mit Claude» per Sprache.
#  Gerät       QR-Karte «🤖 Gespräch mit Claude» (Befehl C, Karten macht nur der Administrator; Haken in 639zzp qrk_exec) oder der
#              Knopf auf /claude (nur Administrator) startet eine Sitzung: ein eigenes Gespräch «Sprache TT.MM. HH:MM» in der Chat-Liste,
#              dann immer: einen Satz zuhören (LISTEN + blinki_mic_feed von Blinki, ohne Ton dazwischen), Text (blinki_stt_pcm), Frage an
#              Claude (cc_ask mit voice=True: kurz, in gesprochenen Sätzen), Antwort Satz für Satz über tts_say (Piper), sobald sie kommt,
#              danach wieder zuhören. Ende nach Stille (claude_voice_idle, ab Werk 60 s), mit «Tschüss Claude» oder dem Knopf.
#              Status-LED wie bei Blinki «hört zu» (163a led_signals «listen» fragt CLAUDE_VOICE["on"]).
#  Handy       🎙 im Chat gedrückt halten (Aufnahme im Browser → /api/ki/stt wie bei Blinki); Schalter «Antwort vorlesen: aus · Handy ·
#              MoveEye-Lautsprecher» (pro Browser): Handy = Piper-WAV Satz für Satz (/api/claude/say → /api/ki/voice/<id>.wav), sobald
#              die Antwort kommt; Lautsprecher = dasselbe am Gerät. 🔊 pro Antwort liest eine gespeicherte Antwort vor.
#  Vorlesen    ccv_units: Markdown für die Stimme vereinfacht - Überschriften und Listenpunkte als Sätze, kleine Tabellen als kurze Sätze,
#              grössere als «Tabelle siehe Chat», Code nie («Code siehe Chat»), Links nur als Wort. Nur fertige Zeilen werden gesprochen
#              (stabil: mehr Text ändert frühere Stücke nie). Der volle Text bleibt im Chat gespeichert.
#  Unterbrechen  während Claude spricht: Taste «Alarm quittieren» ohne Alarm (Haken in 163a led_button_event, NACH dem alten Ablauf:
#              die Taste quittiert wie immer) oder 2× klatschen (eigener Klatsch-Erkenner nur während Claude spricht - der Klatschschalter
#              hört dann nicht, weil MoveEye selbst Ton macht). Danach hört MoveEye wieder zu; die Antwort schreibt im Chat fertig.
#  Alarm       Vorrang: Alarm, Sirene, Wecker, Morse- / Funk-Empfang oder Radio beenden die Sitzung sofort, ohne Ansage; spricht Claude
#              gerade, wird nur die eigene Ansage («tts») gestoppt, nie eine Sirene. Vor jedem Satz wird das geprüft (sound_play würde
#              sonst eine Sirene abbrechen).
#  Nie         keine Werkzeuge, keine MoveEye-Daten (wie der Text-Chat: cc_ask), Aufnahmen nie gespeichert (wie Blinki), nur Cloud, nur
#              Administrator. Neben einem Blinki-Gespräch (BLINKI_SES) gibt es keine Claude-Sitzung und umgekehrt.
#  Flüssig     (Auftrag 08.12.2026) jeder Satz ein Stück, schon aus der Zeile, die Claude noch schreibt (ccv_line); während ein Satz
#              spielt, rechnet Piper die nächsten (639zzb piper_ahead); am Handy Web Audio ohne Lücke (MWVoice.queue, 639zzzzk_blinki_seite);
#              Stopp leert die Warteschlange (piper_ahead_clear); gemessen in CCV_STAT (voice.stat). Test: werkzeuge/claude_stimme_test.py.
# Test: werkzeuge/claude_sprache_test.py (Ersatz-Cloud, Ersatz-Spracherkennung / -Stimme; Browser 390 px + PC).
# ----------------------------------------------------------------------------
# In der Hauptdatei bleibt nur CLAUDE_VOICE (die Status-LED und die Taste in 163a fragen danach) und der Geheimnis-Schutz des Schalters;
# der Programmtext steht in EINEM Literal (Zusatz-ZIP). Ohne ZIP gibt es keine Sitzung - nichts davon gehört zu Schutz oder Alarm.
CLAUDE_VOICE = {"on": False, "talking": False}
USER_SETTINGS_DENY.update(("claude_voice_idle",)); APPKEY_DENY_KEYS.update(("claude_voice_idle",))
CLAUDE_SPRACHE_PY = r'''import unicodedata as _ccvud
CCV = CLAUDE_VOICE
CCV.update(lock=threading.RLock(), src="", who="", cid="", L="de", t0=0.0, t_last=0.0, phase="", msg="", gen=0, sid=0, cut=False, jid="",
           heard="", n_said=0, say=0)
CCV_IDLE_MIN, CCV_IDLE_MAX = 20, 600
CCV_LISTEN_MAX_S, CCV_LISTEN_WAIT_S, CCV_LISTEN_END_S = 20.0, 6.0, 1.2
CCV_MAX_PIECES = 160                                      # spoken pieces of one answer at most (the rest stays in the chat; 08.12.2026: one sentence per piece)
CCV_PIECE = 180                                           # characters of one piece (tts_say takes 200)
CCV_ALARMS = ("alarm", "siren", "wake", "morse", "radio")
CCV_PATHS = ("/api/claude/say", "/api/claude/hush", "/api/claude/voice")
CC_PATHS = tuple(CC_PATHS) + CCV_PATHS                     # the rights of 639zzzzk_claude_chat (only the administrator) also here
APPKEY_DENY_PATHS.update(CCV_PATHS)
LOCK_DENY_PATHS.update(CCV_PATHS)
CFG.setdefault("claude_voice_idle", 60); DEFAULTS.setdefault("claude_voice_idle", 60)
if "FACTORY_CFG" in globals():
    FACTORY_CFG.setdefault("claude_voice_idle", 60)
CCV_BYE = re.compile(r"^(?:tschuss|tschus|tschau|ciao|bye|bye bye|goodbye|good bye|au revoir|adieu|a revair|arrivederci|auf wiedersehen|"
                     r"uf wiederluege|salut|stop|stopp|ende) claude$")
_CCV_SEP = re.compile(r"^\s*\|?\s*:?-+:?\s*(\|\s*:?-+:?\s*)*\|?\s*$")
_CCV_FENCE = re.compile(r"^\s*(`{3,}|~{3,})")
_CCV_CLAP = {"bg": None, "hist": [], "pend": [], "hits": []}


def ccv_norm(t):
    t = _ccvud.normalize("NFKD", str(t or "").lower()).encode("ascii", "ignore").decode()
    return re.sub(r"\s+", " ", re.sub(r"[^a-z0-9 ]+", " ", t)).strip()


def ccv_idle():
    try:
        return max(CCV_IDLE_MIN, min(CCV_IDLE_MAX, int(CFG.get("claude_voice_idle") or 60)))
    except (TypeError, ValueError):
        return 60


# ---- the answer for the voice: Markdown made simple ------------------------------------------------------------------------------
# Sprechmodus (Besitzer 12.12.2026): «im Sprechmodus will ich nicht, dass er mir solche Symbole vorliest (Ampel)». Beim Vorlesen
# (Handy und MoveEye-Lautsprecher) fallen Emojis / Symbole weg (ccv_symbols) und ab einer Zeile «Ampel: …» der ganze Rest
# (ccv_speech_cut: die Ampel steht am Schluss, die Annahmen darunter). Der volle Text bleibt im Chat (Textmodus unverändert).
_CCV_AMPEL = re.compile(r"(?im)^[ \t>*_~#\-]*(?:[^\w\n]{1,3}[ \t]*)?(?:ampel|traffic[ -]?light|feu tricolore|semaforo|semafor)[ \t*_]*:")
_CCV_AMPEL_IN = re.compile(r"(?i)[*_]*\b(?:ampel|traffic[ -]?light)\b[*_]*[ \t]*:[ \t*_]*[\U0001F534\U0001F7E0-\U0001F7EB\u26AA\u26AB]")
_CCV_KEEP_SYM = set("°")


def ccv_speech_cut(md):
    """the text up to a line «Ampel: …» (Ampel, traffic light, feu tricolore, semaforo, semafor) - that line and the rest are not read"""
    s = str(md or "")
    k = [m.start() for m in (_CCV_AMPEL.search(s), _CCV_AMPEL_IN.search(s)) if m]
    return s[:min(k)] if k else s


def ccv_symbols(t):
    """emojis and symbols away (🟢 ✅ → ★ …; kept: °), joiners / variation selectors / skin tones too"""
    out, t = [], str(t or "")
    for ch in t:
        o = ord(ch)
        if ch in _CCV_KEEP_SYM:
            out.append(ch)
        elif o in (0x200D, 0x20E3) or 0xFE00 <= o <= 0xFE0F or 0x1F3FB <= o <= 0x1F3FF or 0x2190 <= o <= 0x21FF or 0xE0020 <= o <= 0xE007F:
            out.append(" " if 0x2190 <= o <= 0x21FF else "")
        elif _ccvud.category(ch) in ("So", "Cs", "Co"):
            out.append(" ")
        else:
            out.append(ch)
    r = "".join(out)
    return r if r == t else re.sub(r"[ \t]+(?=[.,!?;:])", "", r)


def ccv_clean(t, L, head=True):
    """head=False: a later sentence of a line (the marks of a list / heading are only at the start of the line)"""
    t = ccv_symbols(t)
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", str(t or ""))
    t = re.sub(r"\[([^\]]+)\]\((?:[^()\s]|\([^()\s]*\))+\)", r"\1", t)
    t = re.sub(r"https?://\S+", tr("(link in the chat)", L), t)
    t = re.sub(r"`([^`]{1,40})`", r"\1", t)
    t = re.sub(r"`[^`]+`", tr("(code in the chat)", L), t)
    t = re.sub(r"<[^>]{1,200}>", " ", t)
    t = re.sub(r"\*+|~~|(?<!\w)_+|_+(?!\w)", "", t)
    if head:
        t = re.sub(r"^\s{0,3}(?:#{1,6}\s+|>\s?|[-*+]\s+|\d{1,3}[.)]\s+)", "", t)
    t = re.sub(r"\s+", " ", t).strip()
    return t if re.search(r"\w", t) else ""


# ---- früher anfangen (Auftrag «Roboter-Stimme flüssiger», 08.12.2026): Satz für Satz, auch aus der Zeile, die Claude noch schreibt ----
# Eine Zeile wird an Satzgrenzen (. ! ? : ; … und Leerraum) geschnitten, aber nur, wo nichts offen ist (Link [..](..), `Code`) und
# der Satz Buchstaben hat («1.» allein ist kein Satz). Jeder Satz ist ein eigenes Stück; ein langer Satz wird nach einem Komma
# (zwischen 40 und CCV_LONG Zeichen) geschnitten, ein zu langer an einem Leerzeichen. Alles hängt nur vom Text DAVOR ab: mehr Text
# ändert ein Stück nie (es kann schon gesprochen sein) - so beginnt das Sprechen mit dem ersten fertigen Satz.
CCV_LONG = 110
CCV_COLON = 30          # «:» / «;» schneidet erst, wenn davor ein ganzer Satzteil steht (nicht nach «Fragebogen:», «Zum Garten:»)
_CCV_BOUND = re.compile(r"[.!?:;…][\"'»«“”’)\]]*(\s+)")


def _ccv_closed(t):
    """nothing open in t: no link [..](..) and no `code` half done"""
    sq = lk = 0
    code = False
    i = 0
    while i < len(t):
        c = t[i]
        if c == "`":
            code = not code
        elif not code:
            if c == "[":
                sq += 1
            elif c == "]":
                sq = max(0, sq - 1)
                if t[i + 1:i + 2] == "(":
                    lk += 1; i += 1
            elif c == "(" and lk:
                lk += 1
            elif c == ")" and lk:
                lk -= 1
        i += 1
    return sq == 0 and lk == 0 and not code


def ccv_cut(s, done=True, n=CCV_PIECE):
    """one sentence -> pieces (long: after a comma, too long: at a space). done=False: the sentence is not finished - only the
    pieces that more text can no longer change"""
    out, s = [], str(s or "").strip()
    while len(s) > CCV_LONG:
        k = s.find(", ", 40, CCV_LONG)
        if k > 0:
            k += 1
        elif len(s) > n:
            k = s.rfind(" ", 0, n)
            k = k if k > 40 else n
        else:
            break
        out.append(s[:k].strip()); s = s[k:].strip()
    if done and s:
        out.append(s)
    return [x for x in out if x]


def ccv_line(l, L, done=True):
    """one line of text -> spoken pieces; done=False: the line Claude is still writing (only finished sentences)"""
    head = bool(re.match(r"^\s{0,3}#{1,6}\s", l))
    out, start, first = [], 0, True
    for m in _CCV_BOUND.finditer(l):
        seg = l[start:m.end()]
        if not _ccv_closed(seg):
            continue
        t = ccv_clean(seg, L, first)
        if not re.search(r"[^\W\d_]", t):
            continue
        if m.group(0)[0] in ":;" and len(t) < CCV_COLON:
            continue                                       # «Fragebogen: Ferien.» bleibt ein Satz (kurzes Wort vor «:» / «;»)
        out += ccv_cut(t); start = m.end(); first = False
    rest = l[start:]
    if done:
        t = ccv_clean(rest, L, first)
        if t and head and not re.search(r"[.!?:;]$", t):
            t += "."
        out += ccv_cut(t)
    else:
        k = max(rest.rfind(" "), rest.rfind("\t"))
        if k > 0 and _ccv_closed(rest[:k]):
            out += ccv_cut(ccv_clean(rest[:k], L, first), False)
    return out


def _ccv_cells(l):
    s = l.strip()
    if s.startswith("|"):
        s = s[1:]
    if s.endswith("|"):
        s = s[:-1]
    return [x.strip() for x in s.split("|")]


def ccv_table(head, rows, L):
    """a small table as short sentences, a big one only as «table: see the chat»"""
    h = [ccv_clean(x, L) for x in _ccv_cells(head)]
    if len(rows) > 4 or len(h) > 4 or not rows:
        return tr("A table - see the chat.", L)
    out = []
    for r in rows:
        c = [ccv_clean(x, L) for x in _ccv_cells(r)]
        bits = [(h[k] + " " if k < len(h) and h[k] else "") + c[k] for k in range(1, len(c)) if c[k]]
        out.append((c[0] + ": " if c and c[0] else "") + ", ".join(bits) + ".")
    return " ".join(out)


def ccv_pieces(text, n=CCV_PIECE):
    """sentences of at most n characters"""
    out, cur = [], ""
    for s in re.split(r"(?<=[.!?:;])\s+", str(text or "").strip()):
        while len(s) > n:
            k = s.rfind(" ", 0, n)
            k = k if k > 40 else n
            if cur:
                out.append(cur); cur = ""
            out.append(s[:k].strip()); s = s[k:].strip()
        if cur and len(cur) + len(s) + 1 > n:
            out.append(cur); cur = ""
        cur = (cur + " " + s).strip()
    if cur:
        out.append(cur)
    return [x for x in out if x]


def ccv_units(md, final=True, L="de"):
    """the Markdown of an answer -> [spoken pieces]. Not final: only complete lines and complete tables - more text never changes
    the pieces before (they may already have been spoken). Not final, the line still being written gives its finished sentences
    too (ccv_line) - the voice starts with the first sentence, not the first line"""
    s = ccv_speech_cut(str(md or "").replace("\r\n", "\n").replace("\r", "\n"))   # Sprechmodus: no «Ampel:» line (12.12.2026)
    tail = ""
    if not final:
        k = s.rfind("\n")
        tail = s[k + 1:]
        s = s[:k] if k >= 0 else ""
    lines = s.split("\n") if s else []
    out, i, open_ = [], 0, False
    while i < len(lines):
        l = lines[i]
        m = _CCV_FENCE.match(l)
        if m:
            out += ccv_pieces(tr("Code - see the chat.", L))
            i += 1
            while i < len(lines) and not re.match(r"^\s*" + re.escape(m.group(1)[0]) + "{%d,}\\s*$" % len(m.group(1)), lines[i]):
                i += 1
            open_ = i >= len(lines)                        # the code block is not closed yet
            i += 1
            continue
        if "|" in l and i + 1 < len(lines) and _CCV_SEP.match(lines[i + 1]) and "-" in lines[i + 1]:
            j = i + 2
            while j < len(lines) and "|" in lines[j] and lines[j].strip():
                j += 1
            if j >= len(lines) and not final:
                open_ = True
                break                                      # the table is still coming
            out += ccv_pieces(ccv_table(l, lines[i + 2:j], L))
            i = j
            continue
        if "|" in l and i + 1 >= len(lines) and not final:
            open_ = True
            break                                          # maybe the head of a table
        if re.match(r"^\s{0,3}([-*_])(\s*\1){2,}\s*$", l):
            i += 1
            continue
        out += ccv_line(l, L, True)
        i += 1
    t0 = tail.lstrip()
    if tail and not open_ and "|" not in tail and not t0.startswith(("`", "~")):
        out += ccv_line(tail, L, False)
    return out


# ---- speaking at the device --------------------------------------------------------------------------------------------------------
def ccv_block():
    """an alarm (or the siren, the wake-up alarm, Morse / radio reception) - then Claude is quiet ('' = may speak / listen)"""
    b = blinki_listen_block()
    return b if b in CCV_ALARMS else ""


def _ccv_hush_own():
    """stop only the own announcement - never a siren"""
    try:
        if SOUND.get("playing") and SOUND.get("kind") == "tts":
            sound_stop()
    except Exception:
        pass


def claude_voice_cut(why="button"):
    """the button «acknowledge» (hook in 163a), 2× clapping or the page: Claude stops speaking (the answer stays in the chat)"""
    try:
        piper_ahead_clear()                                    # the sentences computed ahead are not needed any more
    except NameError:
        pass
    with CCV["lock"]:
        if not CCV.get("talking"):
            return False
        CCV["cut"] = True; CCV["gen"] += 1; CCV["talking"] = False
    _ccv_hush_own()
    log_event("sys", "Claude: stopped speaking (%s)" % why)
    return True


CCV_AHEAD = 2                                             # sentences computed ahead while one plays (Piper, 639zzb piper_ahead)
CCV_STAT = {"first_ms": None, "gaps_ms": [], "n": 0}      # measured at the device: time to the first sound, pauses between sentences


def _ccv_ahead(units, n, L):
    try:
        return piper_ahead(units[n:min(len(units), CCV_MAX_PIECES, n + CCV_AHEAD)], L)
    except NameError:                                      # without the part 639zzb
        return 0


def ccv_say_job(j, L, sid=None):
    """read an answer aloud on the loudspeaker of the device, piece by piece as it comes; stops at a cut, an alarm or the end of
    the session (sid). While a piece plays, the next ones are computed (piper_ahead). -> number of pieces spoken"""
    with CCV["lock"]:
        CCV["gen"] += 1; gen = CCV["gen"]
        CCV["say"] += 1; me = CCV["say"]
        CCV.update(talking=True, cut=False, say_err="")
    n, t0 = 0, time.time()
    t_end = None                                           # when the last piece stopped playing (for the pause to the next)
    stat = {"first_ms": None, "gaps_ms": [], "n": 0}

    def gone():
        return CCV["cut"] or CCV["gen"] != gen or (sid is not None and (not CCV["on"] or CCV["sid"] != sid)) or bool(ccv_block())
    try:
        while not gone() and time.time() - t0 < CC_JOB_S + 120:
            fin = bool(j.get("fin"))
            units = ccv_units(j.get("text") or "", fin, L)
            if n < min(len(units), CCV_MAX_PIECES):
                ok_, e = tts_say(units[n], L)
                n += 1
                if not ok_:
                    CCV["msg"] = CCV["say_err"] = str(e)[:120]
                    log_event("sys", "Claude: reading aloud on the loudspeaker failed: %s" % CCV["msg"]); break
                _ccv_ahead(units, n, L)                    # the next sentences while this one plays
                t1 = time.time()
                while time.time() - t1 < 0.4 and not SOUND.get("playing") and not gone():
                    time.sleep(0.02)
                t_on = time.time()
                if stat["first_ms"] is None:
                    stat["first_ms"] = int((t_on - float(j.get("t_first") or t0)) * 1000)   # from the first text of Claude
                elif t_end is not None:
                    stat["gaps_ms"].append(int((t_on - t_end) * 1000))
                stat["n"] = n
                tk = time.time()
                while SOUND.get("playing") and time.time() - t1 < 60:
                    if gone():
                        _ccv_hush_own(); break
                    if not fin and time.time() - tk > 0.12:    # Claude still writes: new sentences are computed ahead too
                        tk = time.time(); fin = bool(j.get("fin"))
                        _ccv_ahead(ccv_units(j.get("text") or "", fin, L), n, L)
                    time.sleep(0.02)
                t_end = time.time()
                continue
            if fin:
                break
            time.sleep(0.05)
        if ccv_block():
            _ccv_hush_own()
    finally:
        if gone():
            try:
                piper_ahead_clear()
            except NameError:
                pass
        with CCV["lock"]:
            if CCV["say"] == me:
                CCV["talking"] = False
        CCV["n_said"] = n
        if stat["n"]:
            CCV_STAT.update(stat)
    return n


def ccv_say_text(text, L, sid=None):
    return ccv_say_job({"text": text, "fin": True}, L, sid)


# ---- 2× clapping while Claude speaks (the clap switch does not listen then: MoveEye makes sound itself) --------------------------------
def ccv_clap_feed(a, now):
    """every 0.1 s piece of the microphone while Claude speaks -> True when 2 claps came (then Claude is quiet)"""
    S = _CCV_CLAP
    if not CCV.get("talking"):
        S.update(bg=None, hist=[], pend=[], hits=[]); return False
    x = np.asarray(a, dtype=np.float32) / 32768.0
    n = x.size // 160
    if n <= 0:
        return False
    dbs = 10.0 * np.log10(np.mean(x[:n * 160].reshape(n, 160) ** 2, axis=1) + 1e-10)
    for k, db in enumerate(dbs):
        t = now - (n - k - 1) * 0.01
        db = float(db)
        prev = [d for (tt, d) in S["hist"] if t - tt <= 0.04]
        before = min(prev) if prev else db
        S["hist"] = [(tt, d) for (tt, d) in S["hist"] if t - tt <= 0.3] + [(t, db)]
        if S["bg"] is None:
            S["bg"] = db
        S["bg"] += (db - S["bg"]) * (0.05 if db < S["bg"] + 6 else 0.004)      # follows the speech slowly, not the claps
        if db > max(S["bg"] + 18.0, -35.0) and before < db - 12.0 and not S["pend"]:
            S["pend"].append((t, db))
        for p in list(S["pend"]):
            if t - p[0] >= 0.15:
                S["pend"].remove(p)
                after = [d for (tt, d) in S["hist"] if 0.10 <= tt - p[0] <= 0.15]
                if after and max(after) < p[1] - 10.0:
                    S["hits"] = [h for h in S["hits"] if p[0] - h < 1.5] + [p[0]]
        if len(S["hits"]) >= 2:
            S["hits"] = []
            claude_voice_cut("2× clapped")
            return True
    return False


_SoundEvents_feed_ccv = SoundEvents.feed


def _ccv_soundevents_feed(self, a, now):                       # + 639zzzzk_claude_sprache: claps while Claude speaks
    try:
        if CCV.get("talking"):
            ccv_clap_feed(a, now)
    except Exception:
        pass
    return _SoundEvents_feed_ccv(self, a, now)


# wraps: SoundEvents.feed (after 639zzzzk_blinki_z_sprache)
SoundEvents.feed = _ccv_soundevents_feed


# ---- listening at the device (the microphone path of Blinki) ------------------------------------------------------------------------
def ccv_stt_ok():
    return bool(blinki_stt_engine()[0] or (blinki_cloud_ready() and CFG.get("blinki_cloud_stt")))


def ccv_listen_once(L, sid):
    """one sentence -> (text, English reason); the sound is never kept (like Blinki)"""
    with LISTEN["lock"]:
        if LISTEN["on"]:
            return "", "already running"
        LISTEN.update(on=True, why="claude", phase="beep", stop=False, t0=time.time(), buf=[], speech_t=0.0, last_loud=0.0, msg="", jid="")
    try:
        while True:
            time.sleep(0.1)
            now = time.time()
            if not CCV["on"] or CCV["sid"] != sid:
                return "", "ended"
            b = blinki_listen_block()
            if b:
                return "", "stopped: " + b
            if LISTEN["phase"] == "beep" and now - LISTEN["t0"] > 5:
                return "", "no microphone sound"
            if LISTEN["phase"] != "listen":
                continue
            el = now - LISTEN["t0"]
            if not LISTEN["speech_t"] and el > CCV_LISTEN_WAIT_S:
                return "", "nothing heard"
            if LISTEN["speech_t"] and (now - LISTEN["last_loud"] > CCV_LISTEN_END_S or el > CCV_LISTEN_MAX_S):
                break
        LISTEN["phase"] = "stt"; CCV["phase"] = "stt"
        pcm = b"".join(LISTEN["buf"]); LISTEN["buf"] = []
        txt, err = blinki_stt_pcm(pcm, L)
        pcm = b""
        return txt, err
    finally:
        LISTEN["buf"] = []
        LISTEN.update(on=False, phase="")


# ---- the session --------------------------------------------------------------------------------------------------------------------
def claude_voice_start(src="device", who="", lang=None):
    """a voice conversation with Claude at the device -> (ok, English reason). Only the administrator (QR card or the page)"""
    L = norm_lang(lang or CFG.get("lang"))
    if not cc_cloud_ok():
        try:
            tts_say(tr("Claude needs the cloud service - it is not set up.", L), L)
        except Exception:
            pass
        return False, "No cloud service set up - the administrator enters address and key in «Ask Blinki» → ⚙️ Blinki settings."
    if not ccv_stt_ok():
        return False, "no speech recognition (set it up under Blinki)"
    b = blinki_listen_block()
    if b:
        return False, "not now: " + b
    if (globals().get("BLINKI_SES") or {}).get("on"):
        return False, "a conversation with Blinki is running"
    with CCV["lock"]:
        if CCV["on"]:
            return False, "a conversation with Claude is already running"
        c, why = cc_new()
        if c is None:
            return False, why
        c["title"] = tr("Voice chat", L) + " " + time.strftime("%d.%m. %H:%M")
        cc_save(c)
        now = time.time()
        CCV.update(on=True, src=src, who=who or src, cid=c["id"], L=L, t0=now, t_last=now, phase="start", msg="", cut=False, jid="", heard="",
                   sid=CCV["sid"] + 1)
        sid = CCV["sid"]
    log_event("sys", "Claude: voice conversation started (%s)" % (who or src))
    threading.Thread(target=_ccv_loop, args=(sid,), daemon=True, name="claude-voice").start()
    return True, ""


def claude_voice_end(why="button"):
    with CCV["lock"]:
        if not CCV["on"]:
            return False
        CCV.update(on=False, phase="", cut=True); CCV["gen"] += 1
        L, who = CCV["L"], CCV["who"]
    if why in CCV_ALARMS or why.startswith("button"):
        _ccv_hush_own()
    log_event("sys", "Claude: voice conversation ended (%s, %s)" % (who, why))
    if why in ("silence", "button", "no microphone"):
        try:
            tts_say(tr("Claude stops listening.", L), L)
        except Exception:
            pass
    return True


def claude_voice_qr(card):
    """the QR card «C» (hook in 639zzp qrk_exec)"""
    nm = str(card.get("name") or "")
    return claude_voice_start("device", ("QR card «%s»" % nm) if nm else "QR card", CFG.get("lang"))


def _ccv_wait_quiet(sid, s=0.6):
    t = time.time()
    while CCV["on"] and CCV["sid"] == sid:
        if SOUND.get("playing"):
            t = time.time()
        elif time.time() - t >= s:
            return True
        time.sleep(0.05)
    return False


def _ccv_loop(sid):
    L = CCV["L"]
    try:
        try:
            tts_say(tr("Claude is listening.", L), L)
        except Exception:
            pass
        while CCV["on"] and CCV["sid"] == sid:
            b = ccv_block() or ("mic" if blinki_listen_block() == "mic" else "")
            if b:
                claude_voice_end("no microphone" if b == "mic" else b); return
            if time.time() - CCV["t_last"] > ccv_idle():
                claude_voice_end("silence"); return
            if not _ccv_wait_quiet(sid):
                return
            CCV["phase"] = "listen"
            txt, err = ccv_listen_once(L, sid)
            if not CCV["on"] or CCV["sid"] != sid:
                return
            if not txt:
                if err in ("nothing heard", "nothing understood", "already running", "no microphone sound") or err.startswith("stopped: "):
                    time.sleep(0.2); continue
                CCV["msg"] = err
                claude_voice_end("error"); return
            CCV.update(t_last=time.time(), heard=txt[:200])
            if CCV_BYE.match(ccv_norm(txt)):
                with CCV["lock"]:
                    CCV.update(on=False, phase="")
                log_event("sys", "Claude: voice conversation ended (%s, bye)" % CCV["who"])
                tts_say(tr("Bye!", L), L)
                return
            CCV["phase"] = "think"
            j, err = cc_ask(CCV["cid"], txt, None, "", L, voice=True)
            if j is None:
                CCV["msg"] = err
                ccv_say_text(err, L, sid)
                if not cc_cloud_ok() or "full" in tr(err, "en") or "40" in err:
                    claude_voice_end("error"); return
                continue
            CCV.update(jid=j["id"], phase="talk")
            ccv_say_job(j, L, sid)
            t1 = time.time()
            while not j.get("fin") and CCV["on"] and CCV["sid"] == sid and not ccv_block() and time.time() - t1 < CC_JOB_S:
                time.sleep(0.1)                        # cut while Claude still writes: the answer is written to the end in the chat
            if j.get("state") == "error" and CCV["on"] and CCV["sid"] == sid:
                ccv_say_text(tr("Claude could not answer.", L) + " " + (j.get("err") or "")[:150], L, sid)
            CCV["t_last"] = time.time()
    except Exception as e:
        log_event("sys", "Claude voice: %s" % type(e).__name__)
        claude_voice_end("error")
    finally:
        if CCV["sid"] == sid and not CCV["on"]:
            CCV["phase"] = ""


# ---- Blinki waits while Claude talks (and the other way round: claude_voice_start asks BLINKI_SES) -------------------------------------
_blinki_listen_ccv = blinki_listen


# wraps: blinki_listen
def blinki_listen(why="button", beep=True):                     # + 639zzzzk_claude_sprache: not during a conversation with Claude
    if CCV.get("on"):
        return False, "a conversation with Claude is running"
    return _blinki_listen_ccv(why, beep)


if "blinki_session_start" in globals():
    _blinki_session_start_ccv = blinki_session_start

    # wraps: blinki_session_start
    def blinki_session_start(src="web", user="", client="", lang=None, name=""):   # + 639zzzzk_claude_sprache
        if CCV.get("on"):
            return False, "a conversation with Claude is running"
        return _blinki_session_start_ccv(src, user, client, lang, name)


# ---- QR card «🤖 Gespräch mit Claude» (639zzp, command C) --------------------------------------------------------------------------
QRK_CMDS["C"] = ("claude_talk", "🤖", "Conversation with Claude")
if "C" not in QRK_CMD_ORDER:
    QRK_CMD_ORDER = QRK_CMD_ORDER + "C"
_qrk_make_param_ccv = qrk_make_param
_qrk_what_ccv = qrk_what


# wraps: qrk_make_param
def qrk_make_param(cmd, d):                                    # + 639zzzzk_claude_sprache
    return ("", "") if cmd == "C" else _qrk_make_param_ccv(cmd, d)


# wraps: qrk_what
def qrk_what(card, lang=None, icon=True):                      # + 639zzzzk_claude_sprache
    if card.get("cmd") == "C":
        return ("🤖 " if icon else "") + tr("Conversation with Claude", norm_lang(lang))
    return _qrk_what_ccv(card, lang, icon)


# ---- for the page ---------------------------------------------------------------------------------------------------------------------
def ccv_view():
    now = time.time()
    return {"on": bool(CCV["on"]), "phase": CCV["phase"] if CCV["on"] else "", "cid": CCV["cid"] if CCV["on"] else "", "talking": bool(CCV["talking"]),
            "left": max(0, int(ccv_idle() - (now - CCV["t_last"]))) if CCV["on"] else 0, "idle": ccv_idle(), "stt": ccv_stt_ok(),
            "who": CCV["who"] if CCV["on"] else "", "block": ccv_block(), "blinki": bool((globals().get("BLINKI_SES") or {}).get("on")),
            "qr": bool(CFG.get("qrk_on")), "say_err": tr_err(CCV.get("say_err") or "", CFG.get("lang")) if CCV.get("say_err") else "",
            "stat": {"first_ms": CCV_STAT["first_ms"], "gaps_ms": list(CCV_STAT["gaps_ms"][-20:]), "n": CCV_STAT["n"]}}


_cc_state_ccv = cc_state


# wraps: cc_state
def cc_state():                                                # + 639zzzzk_claude_sprache: the voice
    st = _cc_state_ccv()
    st["voice"] = ccv_view()
    st["https_port"] = STATE.get("https_port")
    return st


def ccv_text_of(d):
    """(text, finished, job or None) of a running answer (job) or of a saved one (cid + index mi)"""
    j = CC["jobs"].get(str(d.get("job") or ""))
    if j is not None:
        return j.get("text") or "", bool(j.get("fin")), j
    c = cc_load(str(d.get("cid") or ""))
    try:
        mi = int(d.get("mi"))
    except (TypeError, ValueError):
        return None, True, None
    if c is None or not 0 <= mi < len(c["msgs"]) or c["msgs"][mi].get("role") != "assistant":
        return None, True, None
    return c["msgs"][mi].get("text") or "", True, None


def ccv_phone_piece(text, fin, n, L):
    """piece n as a WAV of Piper for the phone -> (ok, reason, {sid, more} | {wait} | {end})"""
    units = ccv_units(text, fin, L)[:CCV_MAX_PIECES]
    if n >= len(units):
        return (True, "", {"end": True}) if fin or n >= CCV_MAX_PIECES else (True, "", {"wait": True})
    tmp = os.path.join(blinki_dir(), "say-cc.wav")
    os.makedirs(blinki_dir(), exist_ok=True)
    ok_, err = tts_make(units[n], L, tmp)
    sid = str(TTS.get("id") or "")
    if not ok_ or not re.fullmatch(r"[0-9a-f]{20}", sid) or not os.path.isfile(piper_cache_path(sid)):
        # no voice on the device (no Piper, no old voice): the plain piece, the phone reads it with its own voice (MWVoice.speak)
        return False, err or "speech failed", {"plain": units[n], "more": n + 1 < len(units) or not fin, "n": len(units)}
    BLINKI["voices"].append(sid)
    _ccv_ahead(units, n + 1, L)                            # the phone asks for the next ones at once: they are being computed already
    return True, "", {"sid": sid, "more": n + 1 < len(units) or not fin, "n": len(units), "say": units[n]}


def _639zzzzk_claude_sprache_routes(app, reply, body):         # + 639zzzzk_claude_sprache: /api/claude/say, /hush, /voice
    from flask import g

    def guard(L):
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only the administrator can chat with Claude (not with an app key, not in operator mode).", L)}, 403)
        return None

    @app.route("/api/claude/say", methods=["POST"])
    def ccv_api_say():
        d = body(); L = norm_lang(d.get("lang") or CFG.get("lang"))
        no = guard(L)
        if no is not None:
            return no
        text, fin, j = ccv_text_of(d)
        if text is None:
            return reply({"ok": False, "error": tr("unknown action", L)}, 404)
        if d.get("where") == "pi":
            b = ccv_block()
            if b or CCV["on"]:
                return reply({"ok": False, "error": tr("The loudspeaker is busy (alarm or a voice conversation).", L)}, 409)
            if not out_selected():
                return reply({"ok": False, "error": tr_err("no loudspeaker selected", L)}, 400)
            jj = j if j is not None else {"text": text, "fin": True}
            threading.Thread(target=ccv_say_job, args=(jj, L), daemon=True, name="claude-say").start()
            return reply({"ok": True, "pi": True})
        try:
            n = max(0, int(d.get("n") or 0))
        except (TypeError, ValueError):
            n = 0
        ok_, err, x = ccv_phone_piece(text, fin, n, L)
        out = {"ok": ok_, "error": None if ok_ else tr_err(err, L)}
        out.update(x)
        return reply(out, 200 if ok_ else 400)

    @app.route("/api/claude/hush", methods=["POST"])
    def ccv_api_hush():
        d = body(); L = norm_lang(d.get("lang") or CFG.get("lang"))
        no = guard(L)
        if no is not None:
            return no
        if d.get("ahead"):                                     # the phone stops reading: only the line of sentences computed ahead
            try:
                piper_ahead_clear()
            except NameError:
                pass
            return reply({"ok": True})
        claude_voice_cut("phone")
        return reply({"ok": True})

    @app.route("/api/claude/voice", methods=["POST"])
    def ccv_api_voice():
        d = body(); L = norm_lang(d.get("lang") or CFG.get("lang")); a = str(d.get("action") or "state")
        no = guard(L)
        if no is not None:
            return no
        ok_, err = True, ""
        if a == "start":
            ok_, err = claude_voice_start("device", getattr(g, "user", "") or "admin", L)
        elif a == "end":
            ok_ = claude_voice_end("button"); err = "" if ok_ else "no conversation runs"
        elif a == "idle":
            try:
                v = int(d.get("value"))
            except (TypeError, ValueError):
                v = -1
            if not CCV_IDLE_MIN <= v <= CCV_IDLE_MAX:
                ok_, err = False, "invalid value"
            else:
                CFG["claude_voice_idle"] = v
                save_settings()
        elif a != "state":
            ok_, err = False, "unknown action"
        return reply({"ok": ok_, "error": tr_err(err, L) if err else None, "voice": ccv_view()}, 200 if ok_ else 400)


ROUTE_HOOKS.append(_639zzzzk_claude_sprache_routes)       # Phase 2 (P8a): the web routes of this part, in part order (550)


# ---- texts: (Deutsch, Français, Italiano, Rumantsch) ------------------------------------------------------------------------------
CCV_TX = {
    "Conversation with Claude": ("Gespräch mit Claude", "Conversation avec Claude", "Conversazione con Claude", "Discurs cun Claude"),
    "Voice chat": ("Sprache", "Voix", "Voce", "Vusch"),
    "(link in the chat)": ("(Link im Chat)", "(lien dans la discussion)", "(link nella chat)", "(link en il chat)"),
    "(code in the chat)": ("(Code im Chat)", "(code dans la discussion)", "(codice nella chat)", "(code en il chat)"),
    "Code - see the chat.": ("Code – siehe Chat.", "Code – voir la discussion.", "Codice – vedi la chat.", "Code – guarda il chat."),
    "A table - see the chat.": ("Eine Tabelle – siehe Chat.", "Un tableau – voir la discussion.", "Una tabella – vedi la chat.", "Ina tabella – guarda il chat."),
    "Claude is listening.": ("Claude hört zu.", "Claude écoute.", "Claude ascolta.", "Claude taidla."),
    "Claude stops listening.": ("Claude hört nicht mehr zu.", "Claude n’écoute plus.", "Claude non ascolta più.", "Claude na taidla betg pli."),
    "Bye!": ("Tschüss!", "Salut !", "Ciao!", "Adia!"),
    "Claude could not answer.": ("Claude konnte nicht antworten.", "Claude n’a pas pu répondre.", "Claude non ha potuto rispondere.", "Claude n’ha betg pudì respunder."),
    "Claude needs the cloud service - it is not set up.": ("Claude braucht den Cloud-Dienst – er ist nicht eingerichtet.",
        "Claude a besoin du service cloud – il n’est pas configuré.", "Claude ha bisogno del servizio cloud – non è configurato.",
        "Claude basegna il servetsch cloud – el n’è betg endrizzà."),
    "a conversation with Claude is already running": ("ein Gespräch mit Claude läuft schon", "une conversation avec Claude est déjà en cours",
        "una conversazione con Claude è già in corso", "in discurs cun Claude è gia en funcziun"),
    "a conversation with Claude is running": ("ein Gespräch mit Claude läuft", "une conversation avec Claude est en cours", "è in corso una conversazione con Claude",
        "in discurs cun Claude è en funcziun"),
    "a conversation with Blinki is running": ("ein Gespräch mit Blinki läuft", "une conversation avec Blinki est en cours", "è in corso una conversazione con Blinki",
        "in discurs cun Blinki è en funcziun"),
    "no conversation runs": ("es läuft kein Gespräch", "aucune conversation en cours", "nessuna conversazione in corso", "i na va nagin discurs"),
    "The loudspeaker is busy (alarm or a voice conversation).": ("Der Lautsprecher ist besetzt (Alarm oder ein Sprach-Gespräch).",
        "Le haut-parleur est occupé (alarme ou conversation vocale).", "L’altoparlante è occupato (allarme o conversazione vocale).",
        "L’autpledader è occupà (alarm u in discurs a vusch)."),
    "Read the answer aloud": ("Antwort vorlesen", "Lire la réponse", "Leggi la risposta", "Leger la resposta"),
    "off": ("aus", "désactivé", "spento", "deactivà"),
    "Phone": ("Handy", "Téléphone", "Telefono", "Telefonin"),
    "MoveEye loudspeaker": ("MoveEye-Lautsprecher", "Haut-parleur MoveEye", "Altoparlante MoveEye", "Autpledader MoveEye"),
    "Read aloud": ("Vorlesen", "Lire à voix haute", "Leggi ad alta voce", "Leger ad auta vusch"),
    "Stop reading": ("Vorlesen stoppen", "Arrêter la lecture", "Ferma la lettura", "Stop la lectura"),
    "Hold to speak": ("Gedrückt halten und sprechen", "Maintenir et parler", "Tieni premuto e parla", "Tegnair smatgà e discurrer"),
    "Speak now - let go to send": ("Jetzt sprechen – loslassen zum Senden", "Parle maintenant – relâche pour envoyer", "Parla ora – rilascia per inviare",
        "Discurra ussa – laschar liber per trametter"),
    "Hold the button while you speak.": ("Knopf gedrückt halten, solange du sprichst.", "Maintiens le bouton pendant que tu parles.",
        "Tieni premuto il pulsante mentre parli.", "Tegna smatgà il buttun durant che ti discurras."),
    "No access to the microphone.": ("Kein Zugriff aufs Mikrofon.", "Pas d’accès au micro.", "Nessun accesso al microfono.", "Nagin access al microfon."),
    "MoveEye listens to your recording …": ("MoveEye hört deine Aufnahme an …", "MoveEye écoute ton enregistrement …", "MoveEye ascolta la tua registrazione …",
        "MoveEye taidla tia registraziun …"),
    "The microphone of the browser needs a secure connection (https). iPhone: open MoveEye with https://": (
        "Das Mikrofon des Browsers braucht eine sichere Verbindung (https). iPhone: MoveEye mit https:// öffnen",
        "Le micro du navigateur a besoin d’une connexion sécurisée (https). iPhone : ouvre MoveEye avec https://",
        "Il microfono del browser richiede una connessione sicura (https). iPhone: apri MoveEye con https://",
        "Il microfon dal navigatur basegna ina colliaziun segira (https). iPhone: avrir MoveEye cun https://"),
    "Voice at the device": ("Sprache am Gerät", "Voix sur l’appareil", "Voce sul dispositivo", "Vusch sin l’apparat"),
    "Start listening at the device": ("Am Gerät zuhören", "Écouter sur l’appareil", "Ascolta sul dispositivo", "Tadlar sin l’apparat"),
    "End the conversation": ("Gespräch beenden", "Terminer la conversation", "Termina la conversazione", "Terminar il discurs"),
    "Voice conversation at the device": ("Sprach-Gespräch am Gerät", "Conversation vocale sur l’appareil", "Conversazione vocale sul dispositivo",
        "Discurs a vusch sin l’apparat"),
    "listens": ("hört zu", "écoute", "ascolta", "taidla"),
    "recognises": ("erkennt", "reconnaît", "riconosce", "renconuscha"),
    "thinks": ("denkt nach", "réfléchit", "pensa", "pensa"),
    "speaks": ("spricht", "parle", "parla", "discurra"),
    "ends after %s s of silence": ("endet nach %s s Stille", "se termine après %s s de silence", "finisce dopo %s s di silenzio", "finescha suenter %s s silenzi"),
    "End after silence (s)": ("Ende nach Stille (s)", "Fin après silence (s)", "Fine dopo silenzio (s)", "Fin suenter silenzi (s)"),
    "Start with the QR card «Conversation with Claude» or here. MoveEye listens, Claude answers from the loudspeaker, then MoveEye listens again. End: silence, «Bye Claude» or the button. Stop speaking: button «Acknowledge alarm» or clap twice.": (
        "Start mit der QR-Karte «Gespräch mit Claude» oder hier. MoveEye hört zu, Claude antwortet aus dem Lautsprecher, dann hört MoveEye wieder zu. Ende: Stille, «Tschüss Claude» oder der Knopf. Unterbrechen: Taste «Alarm quittieren» oder 2× klatschen.",
        "Démarrer avec la carte QR «Conversation avec Claude» ou ici. MoveEye écoute, Claude répond par le haut-parleur, puis MoveEye écoute à nouveau. Fin : silence, «Salut Claude» ou le bouton. Interrompre : touche «Acquitter l’alarme» ou taper 2× des mains.",
        "Avvia con la carta QR «Conversazione con Claude» o qui. MoveEye ascolta, Claude risponde dall’altoparlante, poi MoveEye ascolta di nuovo. Fine: silenzio, «Ciao Claude» o il pulsante. Interrompere: tasto «Conferma allarme» o battere 2× le mani.",
        "Cumenzar cun la carta QR «Discurs cun Claude» u qua. MoveEye taidla, Claude respunda da l’autpledader, lura taidla MoveEye puspè. Fin: silenzi, «Adia Claude» u il buttun. Interrumper: tasta «Quittar l’alarm» u 2× batter las mauns."),
    "No speech recognition yet - set it up under «Ask Blinki».": ("Noch keine Spracherkennung – unter «Blinki fragen» einrichten.",
        "Pas encore de reconnaissance vocale – à configurer sous «Demander à Blinki».", "Nessun riconoscimento vocale – configuralo in «Chiedi a Blinki».",
        "Anc nagina renconuschientscha da la vusch – endrizzar sut «Dumandar Blinki»."),
}
hx_register(CCV_TX)
_CC_DE.update({_k: DE.get(_k, _k) for _k in CCV_TX})
_CC_DE.update({_k: DE[_k] for _k in ("Listen to the answer", "The phone blocked the sound - tap «Listen to the answer».") if DE.get(_k)})

# ---- the manual: a section after «Chatten mit Claude» -------------------------------------------------------------------------------
_HELP_CCV = {
    "de": ('<section id="claude-sprache" data-icon="🎙"><h2>Mit Claude sprechen</h2><ul>'
           '<li><b>Am Handy:</b> im Chat 🎙 gedrückt halten und sprechen (wie bei Blinki; iPhone nur über https). «🔊 Antwort vorlesen: aus · Handy · '
           'MoveEye-Lautsprecher» merkt sich der Browser; die Antwort wird Satz für Satz gesprochen, sobald sie kommt. 🔊 bei einer Antwort liest sie nochmals vor.</li>'
           '<li><b>Am Gerät:</b> QR-Karte «🤖 Gespräch mit Claude» (QR-Werkstatt, nur Administrator) oder auf der Seite «🎙 Sprache am Gerät → Am Gerät zuhören». '
           'MoveEye hört zu, Claude antwortet aus dem Lautsprecher, dann hört MoveEye wieder zu; die Status-LED atmet blau. Alles steht als Gespräch '
           '«Sprache …» in der Chat-Liste. Ende nach Stille (ab Werk 60 s, einstellbar), mit «Tschüss Claude» oder dem Knopf.</li>'
           '<li><b>Vorlesen:</b> Listen und Überschriften als Sätze, kleine Tabellen als kurze Sätze, sonst «Tabelle – siehe Chat», Code wird nie vorgelesen. '
           'Der volle Text bleibt im Chat.</li>'
           '<li><b>Unterbrechen:</b> während Claude spricht, Taste «Alarm quittieren» (ohne Alarm) oder 2× klatschen. Ein Alarm hat immer Vorrang: '
           'das Gespräch endet sofort, der Lautsprecher ist frei.</li>'
           '<li>Wie im Text-Chat: nur Cloud, nur Administrator, keine Werkzeuge, keine Daten von MoveEye; Aufnahmen werden nie gespeichert.</li>'
           '<li><b>Flüssig:</b> Claude beginnt zu sprechen, sobald der erste Satz fertig geschrieben ist. Während ein Satz spielt, sind die nächsten '
           'schon berechnet; am Handy laufen sie ohne Pause hintereinander, der Mund des Gesichts folgt dem echten Ton. Stopp leert die Warteschlange '
           'sofort. Das Tempo der Stimme ist ab Werk 1,15 (Lautsprecher → Sprechtempo).</li>'
           '</ul></section>\n'),
    "en": ('<section id="claude-sprache" data-icon="🎙"><h2>Talk to Claude</h2><ul>'
           '<li><b>On the phone:</b> hold 🎙 in the chat and speak (like Blinki; iPhone only over https). «🔊 Read the answer aloud: off · phone · MoveEye '
           'loudspeaker» is kept by the browser; the answer is spoken sentence by sentence as it comes. 🔊 at an answer reads it again.</li>'
           '<li><b>At the device:</b> QR card «🤖 Conversation with Claude» (QR workshop, administrator only) or on the page «🎙 Voice at the device → Start '
           'listening at the device». MoveEye listens, Claude answers from the loudspeaker, then MoveEye listens again; the status LED breathes blue. '
           'Everything is kept as a conversation «Voice …» in the chat list. It ends after silence (60 s by default, adjustable), with «Bye Claude» or the button.</li>'
           '<li><b>Reading aloud:</b> lists and headings as sentences, small tables as short sentences, otherwise «table – see the chat», code is never read. '
           'The full text stays in the chat.</li>'
           '<li><b>Interrupt:</b> while Claude speaks, button «Acknowledge alarm» (without an alarm) or clap twice. An alarm always comes first: the '
           'conversation ends at once, the loudspeaker is free.</li>'
           '<li>As in the text chat: cloud only, administrator only, no tools, no data of MoveEye; recordings are never stored.</li>'
           '<li><b>Fluent:</b> Claude starts speaking as soon as the first sentence is written. While one sentence plays, the next ones are already '
           'computed; on the phone they play one after the other without a pause, the mouth of the face follows the real sound. Stop empties the '
           'line at once. The speed of the voice is 1.15 by default (Loudspeaker → Speech speed).</li>'
           '</ul></section>\n'),
    "fr": ('<section id="claude-sprache" data-icon="🎙"><h2>Parler avec Claude</h2><ul>'
           '<li>Téléphone : maintenir 🎙 dans la discussion et parler (iPhone seulement en https). «🔊 Lire la réponse : désactivé · téléphone · haut-parleur '
           'MoveEye», phrase par phrase dès qu’elle arrive.</li>'
           '<li>Appareil : carte QR «🤖 Conversation avec Claude» (administrateur) ou «Écouter sur l’appareil» sur la page. MoveEye écoute, Claude répond par '
           'le haut-parleur, puis MoveEye écoute à nouveau (LED bleue qui respire). Fin : silence (60 s), «Salut Claude» ou le bouton.</li>'
           '<li>Lecture simplifiée : pas de code, grands tableaux «voir la discussion» ; le texte complet reste dans la discussion. Interrompre : touche '
           '«Acquitter l’alarme» (sans alarme) ou taper 2× des mains. Une alarme a toujours la priorité. Pas d’outils, aucune donnée de MoveEye.</li>'
           '<li>Fluide : Claude parle dès que la première phrase est écrite ; les phrases suivantes sont calculées à l’avance et jouées sans pause, '
           'la bouche du visage suit le vrai son. Stop vide la file aussitôt. Vitesse de la voix par défaut : 1,15.</li>'
           '</ul></section>\n'),
    "it": ('<section id="claude-sprache" data-icon="🎙"><h2>Parlare con Claude</h2><ul>'
           '<li>Telefono: tieni premuto 🎙 nella chat e parla (iPhone solo con https). «🔊 Leggi la risposta: spento · telefono · altoparlante MoveEye», '
           'frase per frase appena arriva.</li>'
           '<li>Dispositivo: carta QR «🤖 Conversazione con Claude» (amministratore) o «Ascolta sul dispositivo» nella pagina. MoveEye ascolta, Claude '
           'risponde dall’altoparlante, poi MoveEye ascolta di nuovo (LED blu che respira). Fine: silenzio (60 s), «Ciao Claude» o il pulsante.</li>'
           '<li>Lettura semplificata: niente codice, tabelle grandi «vedi la chat»; il testo completo resta nella chat. Interrompere: tasto «Conferma '
           'allarme» (senza allarme) o battere 2× le mani. Un allarme ha sempre la precedenza. Nessuno strumento, nessun dato di MoveEye.</li>'
           '<li>Fluido: Claude parla appena la prima frase è scritta; le frasi seguenti sono calcolate in anticipo e suonano senza pausa, la bocca '
           'del volto segue il suono vero. Stop svuota subito la coda. Velocità della voce di fabbrica: 1,15.</li>'
           '</ul></section>\n'),
    "rm": ('<section id="claude-sprache" data-icon="🎙"><h2>Discurrer cun Claude</h2><ul>'
           '<li>Telefonin: tegnair smatgà 🎙 en il chat e discurrer (iPhone mo cun https). «🔊 Leger la resposta: deactivà · telefonin · autpledader '
           'MoveEye», frasa per frasa uschespert ch’ella arriva.</li>'
           '<li>Apparat: carta QR «🤖 Discurs cun Claude» (administratur) u «Tadlar sin l’apparat» sin la pagina. MoveEye taidla, Claude respunda da '
           'l’autpledader, lura taidla MoveEye puspè (LED blau che respira). Fin: silenzi (60 s), «Adia Claude» u il buttun.</li>'
           '<li>Lectura simplifitgada: nagin code, grondas tabellas «guarda il chat»; l’entir text resta en il chat. Interrumper: tasta «Quittar l’alarm» '
           '(senza alarm) u 2× batter las mauns. In alarm ha adina la precedenza. Nagins utensils, naginas datas da MoveEye.</li>'
           '<li>Fluid: Claude cumenza a discurrer uschespert che l’emprima frasa è scritta; las proximas frasas èn gia calculadas e tunan senza '
           'pausa, la bucca da la fatscha suonda il tun vair. Stop svida la colonna immediat. Tempo da la vusch da fabrica: 1,15.</li>'
           '</ul></section>\n'),
}


def _help_ccv(doc, lang):
    if 'id="claude-sprache"' in doc or not _HELP_CCV.get(lang):
        return doc
    i = doc.find('<section id="tips"')
    return doc[:i] + _HELP_CCV[lang] + doc[i:] if i >= 0 else doc


_hp_en_ccv = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_ccv > 0:
    HELP_PAGE = _help_ccv(HELP_PAGE[:_hp_en_ccv], "de") + _help_ccv(HELP_PAGE[_hp_en_ccv:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_ccv(HELP_X[_L], _L)


# ---- self-test (no network, no sound: stand-ins) --------------------------------------------------------------------------------------
def ccv_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in CCV_TX), "texts in 5 languages"
    assert not any("ß" in v[0] for v in CCV_TX.values()), "Swiss German: no ß"
    for r in ("view", "family", "kid", "custom"):
        assert not any(role_allows(r, p, "POST", {}) for p in CCV_PATHS), "only the administrator: " + r
    assert all(p in APPKEY_DENY_PATHS and p in LOCK_DENY_PATHS for p in CCV_PATHS)
    assert 'id="claude-sprache"' in HELP_PAGE and "C" in QRK_CMD_ORDER and qrk_make_param("C", {}) == ("", "") and "Claude" in qrk_what({"cmd": "C", "p": ""}, "de")
    md = ("# Wetter\n\nMorgen wird es **sonnig**, siehe [Karte](https://example.org/k).\n\n- Erstens\n- Zweitens\n\n"
          "| Tag | Temp |\n|---|---|\n| Mo | 12 |\n| Di | 14 |\n\n```python\nprint('x')\n```\n\nEnde.")
    u = ccv_units(md, True, "de")
    assert u[0] == "Wetter." and u[1] == "Morgen wird es sonnig, siehe Karte." and "Erstens" in u and "Mo: Temp 12." in " ".join(u), u
    assert "print" not in " ".join(u) and "Code – siehe Chat." in u and u[-1] == "Ende.", u
    sp = ccv_units("✅ Fertig, der Akku ist voll 🔋.\n\n**Ampel: 🟡**\n- Annahme: Ladegerät dran", True, "de")       # Sprechmodus 12.12.2026
    assert sp == ["Fertig, der Akku ist voll."], sp
    assert ccv_units("Alles gut. Ampel: 🟢", True, "de") == ["Alles gut."] and ccv_units("Es sind 20 °C → schön.", True, "de") == ["Es sind 20 °C schön."]
    assert ccv_units("Ampel: 🟢 geprüft", False, "de") == [] and ccv_units("Eins.\nAmp", False, "de") == ["Eins."]
    big = "| a | b |\n|---|---|\n" + "| 1 | 2 |\n" * 6 + "\nx"
    assert ccv_units(big, True, "de")[0] == "Eine Tabelle – siehe Chat.", ccv_units(big, True, "de")
    for k in range(1, len(md)):                                # stable: a piece that was spoken never changes
        part = ccv_units(md[:k], False, "de")
        assert part == u[:len(part)], (k, part)
    # early start: the line Claude still writes gives its finished sentences, every sentence one piece, long ones after a comma
    lng = ("Hallo! Heute scheint die Sonne, morgen regnet es. Siehe [die Karte. Gross](https://x.example/a.b) und `a. b` hier. "
           "1. Mal: Das ist ein ziemlich langer Satz mit vielen Wörtern, der nach einem Komma geschnitten wird, damit die Stimme "
           "früher anfangen kann und nicht so lange wartet, bis alles fertig ist; danach geht es weiter.")
    u2 = ccv_units(lng, True, "de")
    assert u2[:3] == ["Hallo!", "Heute scheint die Sonne, morgen regnet es.", "Siehe die Karte. Gross und a. b hier."], u2
    assert all(len(x) <= CCV_PIECE for x in u2) and any(x.endswith(",") for x in u2), u2
    assert ccv_units("Hallo! Heute", False, "de") == ["Hallo!"], "the first sentence before the end of the line"
    for k in range(1, len(lng)):
        part = ccv_units(lng[:k], False, "de")
        assert part == u2[:len(part)], (k, part)
    assert ccv_units("**1. Punkt** gut", True, "de") == ["Punkt gut"] and ccv_units("Es ist 3. Dezember.", True, "de")
    assert ccv_units("Fragebogen: Ferien. Runden: 2, Fragen: 4.", True, "de") == ["Fragebogen: Ferien.", "Runden: 2, Fragen: 4."], "short word before «:»"
    assert CCV_BYE.match(ccv_norm("Tschüss, Claude!")) and CCV_BYE.match(ccv_norm("Ciao Claude")) and not CCV_BYE.match(ccv_norm("Tschüss Claude, und das Licht"))
    old = {k: globals()[k] for k in ("tts_say", "blinki_listen_block")}
    said = []
    snd = dict(SOUND)
    try:
        globals()["tts_say"] = lambda t, L=None, save=False: (said.append(t), (True, ""))[1]
        globals()["blinki_listen_block"] = lambda: ""
        SOUND["playing"] = False
        n = ccv_say_text("Eins. Zwei. Drei.", "de")
        assert n == 3 and said == ["Eins.", "Zwei.", "Drei."], said
        said.clear()
        globals()["blinki_listen_block"] = lambda: "alarm"
        assert ccv_say_text("Nicht sprechen.", "de") == 0 and not said, "an alarm comes first"
    finally:
        globals().update(old)
        SOUND.clear(); SOUND.update(snd)
        CCV.update(talking=False, cut=False)
    return "only the administrator, Markdown for the voice (tables, code, stable pieces), «Bye Claude», QR card C, alarm first, texts"


SELFTEST_EXTRA.append(("Chat with Claude by voice: rights, reading aloud, QR card, alarm first (639zzzzk_claude_sprache)", ccv_selftest))
'''
zd_exec(CLAUDE_SPRACHE_PY, '639zzzzk_claude_sprache.py')
