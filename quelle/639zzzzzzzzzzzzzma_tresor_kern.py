#@ MoveEye – Teil 639zzzzzzzzzzzzzma: «🔐 Tresor» im Digitalen Rucksack, der Kern – Verschlüsselung, Ablage auf dem Laufwerk, Öffnen mit
#@   Passwort oder Notfall-Code, Sitzungen (5 Min.), Wartezeit nach falschen Versuchen, Papierkorb, Sicherungsdatei. Wird von werkzeuge/bauen.py mit den anderen Teilen zusammengesetzt.
#@ Thema: rucksack, programm
#@ Einstieg: trs_setup(), trs_open(), trs_get(), trs_up_start() / trs_up_chunk() / trs_up_finish(), trs_read(), trs_backup_parts(), trs_import_open()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/tresor_test.py, tresor_selftest
#@ Entscheide: Besitzer 24.12.2026 00:17 (Codewort): alle sehen den Tresor, öffnen nur mit Passwort (mind. 10 Zeichen) oder Notfall-Code auf
#@   Papier (darf alles wie der Besitzer, jede Benutzung Push + Protokoll); schliesst nach 5 Min. ohne Tun; Papierkorb 30 Tage; nie Namen, Anzahl oder Grösse zeigen
# ----------------------------------------------------------------------------
# Dateiformat und Verfahren: docs/tresor/FORMAT.md. Dasselbe Format liest werkzeuge/tresor_oeffnen.py ohne MoveEye – wer hier etwas am
#   Format ändert, ändert beide und die Nummer (TRS_V). Der Test öffnet jede Sicherung auch mit dem Hilfsprogramm.
# Nur Bekanntes, nichts Eigenes: scrypt (Passwort → Schlüssel), HKDF-SHA256 (ein eigener Schlüssel je Datei und je Schreiben), AES-256-GCM in
#   Stücken nach dem STREAM-Verfahren (Nonce = Stück-Nummer + «letztes Stück»). Weil jede Datei einen neuen Zufalls-Salt und damit einen
#   neuen Schlüssel hat, kommt nie eine Nonce mit demselben Schlüssel zweimal vor.
# Der Tresorschlüssel (256 Bit Zufall) steht nur eingepackt auf dem Laufwerk und offen nur im Arbeitsspeicher der Sitzung, die geöffnet hat.
#   Die Sitzung ist ein Zufallswert, den nur diese eine offene Seite kennt (Kopfzeile X-Tresor, nie Cookie, nie Adresse).
# Grenze (steht auch in der Anleitung): Wer das laufende Gerät als root beherrscht, WÄHREND der Tresor offen ist, kann mitlesen. Und wer die
#   Speicherkarte hat, sieht Anzahl und ungefähre Grösse der verschlüsselten Dateien, nie Namen oder Inhalt.
# ----------------------------------------------------------------------------
TRESOR_PY = r'''
import hashlib as _trs_hash, hmac as _trs_hmac, secrets as _trs_rand, struct as _trs_struct, tarfile as _trs_tar, unicodedata as _trs_uni

TRS_V = 1
TRS_CHUNK = 1024 * 1024                                     # plain bytes of one piece
TRS_TAG = 16
TRS_MAGIC = b"MWT1"
TRS_HEAD = 56                                               # magic 4, kind 1, piece size (log2) 1, zero 2, id 16, salt 32
TRS_IDLE = 300.0                                            # s without doing anything: closed
TRS_TRASH = 30 * 86400
TRS_REMIND = 91 * 86400
TRS_SNAPS = 5
TRS_PW_MIN = 10
TRS_KDF = {"n": 1 << 17, "r": 8, "p": 1}                    # 128 MB memory, about half a second on a Pi 5
TRS_KDF_MEM = 128 << 20                                     # the most a head may ask for (what TRS_KDF needs): a prepared backup cannot eat the memory
TRS_NF_MAX = 64                                             # so many counters of the emergency code are kept
TRS_FREE = 3                                                # so many wrong tries without a wait
TRS_WAIT_MAX = 900.0
TRS_ALPH = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"               # Crockford Base32: no I, L, O, U
TRS_CODE_N = 26                                             # 130 bits
TRS_NOTE_MAX = 200000
TRS_ITEMS_MAX = 4000
TRS_IDX_MAX = 32 * 1024 * 1024
TRS_ID = re.compile(r"^[0-9a-f]{32}$")
TRS = {"lock": threading.RLock(), "try": threading.Lock(), "ses": {}, "idx": None, "idx_dir": "", "ups": {}, "sweep": False, "tick": {}, "pin": 0,
       "imp": None, "fails": None, "late": set()}


class TrsErr(Exception):
    """a clear text for the page (English key); fmt = values for {…}, more = further fields of the answer"""
    def __init__(self, key, status=400, fmt=None, **more):
        Exception.__init__(self, key)
        self.key, self.status, self.fmt, self.more = key, status, fmt or {}, more


# ---- cryptography --------------------------------------------------------------------------------------------------------------------
def trs_gcm(key):
    from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    return AESGCM(bytes(key))


def trs_ready():
    try:
        import cryptography.hazmat.primitives.ciphers.aead  # noqa: F401
        return True
    except Exception:
        return False


def trs_hkdf(key, salt, info):
    """HKDF-SHA256 (RFC 5869), 32 bytes"""
    prk = _trs_hmac.new(salt, bytes(key), _trs_hash.sha256).digest()
    return _trs_hmac.new(prk, info + b"\x01", _trs_hash.sha256).digest()


def trs_scrypt(secret, k):
    n, r, p = int(k["n"]), int(k["r"]), int(k["p"])
    if n & (n - 1) or not 1 << 14 <= n or not 1 <= r <= 8 or p != 1 or 128 * n * r > TRS_KDF_MEM:
        raise TrsErr("The vault file is damaged.")
    try:
        return _trs_hash.scrypt(secret, salt=bytes.fromhex(k["salt"]), n=n, r=r, p=p, maxmem=128 * n * r + 64 * 1024 * 1024, dklen=32)
    except (MemoryError, ValueError):
        raise TrsErr("Not enough memory to open the vault - close other things and try again.", 503)


def trs_pw(pw):
    return b"pw|" + _trs_uni.normalize("NFC", str(pw)).encode("utf-8")


def _trs_code_sum(body):
    h = int.from_bytes(_trs_hash.sha256(b"MoveEye-Notfall|" + body.encode()).digest()[:2], "big")
    return TRS_ALPH[(h >> 5) & 31] + TRS_ALPH[h & 31]


def trs_code_new():
    b = "".join(_trs_rand.choice(TRS_ALPH) for _ in range(TRS_CODE_N))
    return "-".join((b + _trs_code_sum(b))[i:i + 4] for i in range(0, TRS_CODE_N + 2, 4))


def trs_code_clean(s):
    """the emergency code as typed (spaces, hyphens, small letters, O for 0, I / L for 1) -> 28 characters; "" = cannot be right"""
    s = _trs_uni.normalize("NFKC", str(s or "")).upper()
    s = "".join(ch for ch in s if ch.isalnum()).translate(str.maketrans("OIL", "011"))
    if len(s) != TRS_CODE_N + 2 or any(ch not in TRS_ALPH for ch in s) or _trs_code_sum(s[:TRS_CODE_N]) != s[TRS_CODE_N:]:
        return ""
    return s


def _trs_wrap_aad(vid, kind, k):
    return ("MoveEye-Tresor/%d|%s|%s|%d|%d|%d|%s" % (TRS_V, vid, kind, k["n"], k["r"], k["p"], k["salt"])).encode()


def trs_wrap(mk, vid, kind, secret):
    k = dict(TRS_KDF, salt=_trs_rand.token_hex(32))
    nonce = _trs_rand.token_bytes(12)
    ct = trs_gcm(trs_scrypt(secret, k)).encrypt(nonce, bytes(mk), _trs_wrap_aad(vid, kind, k))
    return dict(k, nonce=nonce.hex(), key=ct.hex())


def trs_unwrap(head, kind, secret):
    """the vault key, or None = wrong password / code"""
    w = head[kind]
    kek = trs_scrypt(secret, w)
    try:
        return bytearray(trs_gcm(kek).decrypt(bytes.fromhex(w["nonce"]), bytes.fromhex(w["key"]), _trs_wrap_aad(head["id"], kind, w)))
    except Exception:
        return None


def trs_blob_head(kind, fid):
    return TRS_MAGIC + kind + bytes([20, 0, 0]) + bytes.fromhex(fid) + _trs_rand.token_bytes(32)


def trs_blob_key(mk, vid, head):
    return trs_hkdf(mk, head[24:56], b"MoveEye-Tresor/1 Datei|" + bytes.fromhex(vid) + head[4:5] + head[8:24])


def _trs_piece(n, last):
    return bytes(7) + _trs_struct.pack(">IB", n, 1 if last else 0)


def trs_seal(gcm, head, n, last, data):
    nc = _trs_piece(n, last)
    return gcm.encrypt(nc, bytes(data), head + nc)


def trs_unseal(gcm, head, n, last, data):
    nc = _trs_piece(n, last)
    try:
        return gcm.decrypt(nc, bytes(data), head + nc)
    except Exception:
        raise TrsErr("This entry is damaged or was changed.", 422)


def trs_pack(mk, vid, kind, fid, data):
    """a whole small thing (the list) as one encrypted file in memory"""
    head = trs_blob_head(kind, fid)
    g_, out, n = trs_gcm(trs_blob_key(mk, vid, head)), [head], 0
    while True:
        a, b = n * TRS_CHUNK, (n + 1) * TRS_CHUNK
        last = b >= len(data)
        out.append(trs_seal(g_, head, n, last, data[a:b]))
        if last:
            return b"".join(out)
        n += 1


def trs_stream(f, total, mk, vid, kind, fid):
    """the plain pieces of an open encrypted file of total bytes; every change, exchange, cut or addition raises"""
    head = f.read(TRS_HEAD)
    if len(head) != TRS_HEAD or head[:4] != TRS_MAGIC or head[4:5] != kind or head[5] != 20 or (fid and head[8:24] != bytes.fromhex(fid)):
        raise TrsErr("This entry is damaged or was changed.", 422)
    g_, left, n = trs_gcm(trs_blob_key(mk, vid, head)), total - TRS_HEAD, 0
    while True:
        k = min(left, TRS_CHUNK + TRS_TAG)
        c = f.read(k)
        if len(c) != k or k < TRS_TAG:
            raise TrsErr("This entry is damaged or was changed.", 422)
        left -= k
        yield trs_unseal(g_, head, n, left == 0, c)
        if left == 0:
            return
        n += 1


def trs_wipe(b):
    try:
        for i in range(len(b)):
            b[i] = 0
    except TypeError:
        pass                                                 # quiet: not a changeable buffer (bytes)


# ---- the drive -----------------------------------------------------------------------------------------------------------------------
def trs_base():
    """(folder beside the backpack, problem "" / "missing" / "ro")"""
    root, _k, prob = tausch_root()
    if not root:
        return "", prob or "missing"
    return os.path.dirname(os.path.abspath(root)), prob


def trs_dir():
    b, prob = trs_base()
    if not b or prob == "missing":
        raise TrsErr("The chosen drive is not plugged in - the vault is on it.", 503)
    return os.path.join(b, "tresor")


def _trs_sync_dir(d):
    try:
        fd = os.open(d, os.O_RDONLY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
    except OSError:
        pass                                                 # quiet: a drive without folder sync (exFAT)


def _trs_open_new(p):
    return os.fdopen(os.open(p, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600), "wb")


def trs_write(p, data, keep=""):
    """write, fsync, rename: after a power cut there is the old or the new file, never half a one. keep = the old one stays under this name"""
    tmp = p + ".neu"
    with _trs_open_new(tmp) as f:
        f.write(data); f.flush(); os.fsync(f.fileno())
    if keep and os.path.exists(p):
        os.replace(p, keep)
    os.replace(tmp, p)
    _trs_sync_dir(os.path.dirname(p))


def trs_head_ok(h):
    try:
        return (h["app"] == "MoveEye-Tresor" and h["v"] == TRS_V and bool(TRS_ID.match(h["id"]))
                and all(len(bytes.fromhex(h[k][x])) == n for k in ("pw", "nf") for x, n in (("salt", 32), ("nonce", 12), ("key", 48)))
                and all(isinstance(h[k][x], int) for k in ("pw", "nf") for x in ("n", "r", "p")))
    except Exception:
        return False


def trs_head(d):
    """the head of the vault in folder d (wrapped keys), None = there is no vault"""
    seen = False
    for n in ("tresor.json", "tresor.json.neu", "tresor.json.alt"):
        try:
            with open(os.path.join(d, n), encoding="utf-8") as f:
                h = json.load(f)
            seen = True
            if trs_head_ok(h):
                return h
        except FileNotFoundError:
            continue                                         # quiet: the other copies of the file are tried
        except (OSError, ValueError):
            seen = True
    if seen:
        raise TrsErr("The vault file is damaged.", 500)
    return None


def trs_head_save(d, h):
    trs_write(os.path.join(d, "tresor.json"), json.dumps(h, indent=1).encode(), keep=os.path.join(d, "tresor.json.alt"))


def trs_exists():
    b, prob = trs_base()
    if not b or prob == "missing":
        return False
    with TRS["lock"]:
        _trs_heal(b)
    d = os.path.join(b, "tresor")
    return any(os.path.exists(os.path.join(d, n)) for n in ("tresor.json", "tresor.json.neu", "tresor.json.alt"))


def _trs_heal(b):
    """a power cut between the two renames of «play back a backup»: the checked new one takes its place. A power cut before the first
    one: the present vault stays, the unfinished copy goes (else it would come up when the present one is put aside)"""
    d, n = os.path.join(b, "tresor"), os.path.join(b, "tresor.bereit")
    if os.path.isdir(n) and not os.path.isdir(d):
        try:
            os.rename(n, d); _trs_sync_dir(b)
        except OSError as _qe:
            log_quiet("tresor.heal", _qe)
    elif os.path.isdir(n) and os.path.exists(os.path.join(d, "tresor.json")):
        shutil.rmtree(n, ignore_errors=True)


def _trs_can_write():
    b, prob = trs_base()
    if prob == "ro":
        raise TrsErr("The memory card is write-protected - nothing can be saved in the vault now.", 503)
    trs_dir()


# ---- the list (names, notes, logins, bin) - always encrypted as a whole --------------------------------------------------------------
def _trs_idx_new():
    return {"v": 1, "rev": 0, "items": [], "snaps": [], "log": [], "paper": False, "used": 0, "old": 0}


def _trs_idx_load(d, vid, mk):
    """the list. «old» (time) = an older one had to be taken: this stays in the list for good - then no file is ever deleted by itself, because
    it may belong to an entry that only the lost list knew, and the page warns"""
    bad = False
    for n in ("liste.mwt", "liste.mwt.neu", "liste.mwt.alt"):
        p = os.path.join(d, n)
        try:
            z = os.path.getsize(p)
            if z > TRS_IDX_MAX:
                raise TrsErr("The vault file is damaged.")
            with open(p, "rb") as f:
                x = json.loads(b"".join(trs_stream(f, z, mk, vid, b"L", "")).decode("utf-8"))
            if isinstance(x, dict) and isinstance(x.get("items"), list):
                x = dict(_trs_idx_new(), **x)
                if bad or n.endswith(".alt"):                # (only «.neu» is there: a power cut between the two renames, it is the newest)
                    x["old"] = x["old"] or int(time.time())
                return x
            bad = True
        except FileNotFoundError:
            continue                                         # quiet: the other copies of the list are tried
        except (TrsErr, OSError, ValueError):
            bad = True
    raise TrsErr("The list of the vault is damaged - play back a backup.", 500)


def _trs_idx_save(s):
    """(under the lock) write the list; it counts only when it is safely on the drive"""
    x = TRS["idx"]
    x["rev"] += 1
    data = json.dumps({k: v for k, v in x.items() if not k.startswith("_")}, ensure_ascii=False, separators=(",", ":")).encode("utf-8")
    if len(data) > TRS_IDX_MAX - 65536:
        raise TrsErr("The vault is full.")
    p = os.path.join(TRS["idx_dir"], "liste.mwt")
    trs_write(p, trs_pack(s["mk"], s["vid"], b"L", _trs_rand.token_hex(16), data), keep=p + ".alt")


class trs_change:
    """with trs_change(s) as x: … changes the list; an error (also of the drive) leaves everything as it was"""
    def __init__(self, s):
        self.s = s

    def __enter__(self):
        _trs_can_write()
        TRS["lock"].acquire()
        try:
            if TRS["idx"] is None or self.s.get("dead"):
                raise TrsErr("The vault is closed.", 401, closed=True)
            self.copy = json.dumps(TRS["idx"])
            return TRS["idx"]
        except BaseException:
            TRS["lock"].release()
            raise

    def __exit__(self, et, ev, tb):
        try:
            if et is None:
                try:
                    _trs_idx_save(self.s)
                except OSError:
                    TRS["idx"] = json.loads(self.copy)
                    raise TrsErr("Could not be saved on the drive.", 500)
                except BaseException:
                    TRS["idx"] = json.loads(self.copy)
                    raise
            else:
                TRS["idx"] = json.loads(self.copy)
        finally:
            TRS["lock"].release()
        return False


def trs_log(x, what, who):
    x["log"] = ([{"t": int(time.time()), "a": what, "w": str(who)[:40]}] + x["log"])[:60]


def _trs_f(d, fid):
    if not TRS_ID.match(str(fid or "")):
        raise TrsErr("not found", 404)
    return os.path.join(d, "f", fid + ".mwt")


def _trs_rm(d, ids):
    """(after the list was saved) the files of deleted entries; while a backup is being downloaded they stay until later"""
    with TRS["lock"]:
        if TRS["pin"]:
            TRS["late"].update((d, i) for i in ids)
            return
    for i in ids:
        try:
            os.remove(_trs_f(d, i))
        except OSError:
            pass                                             # quiet: already gone; else the next opening tidies up


def _trs_tidy(s):
    """after opening: the bin after 30 days, files that belong to nothing (a power cut in the middle of an upload)"""
    d, now = TRS["idx_dir"], time.time()
    x = TRS["idx"]
    if x["old"]:
        return
    gone = [i for i in x["items"] if i.get("del") and now - i["del"] > TRS_TRASH]
    if gone:
        with trs_change(s) as x:
            x["items"] = [i for i in x["items"] if i not in gone]
        _trs_rm(d, [i["id"] for i in gone if i["k"] == "file"])
    with TRS["lock"]:
        have = {i["id"] for i in TRS["idx"]["items"]} | {i["id"] for i in TRS["idx"]["snaps"]}
        busy = {u["id"] for u in TRS["ups"].values()}
        if TRS["pin"]:
            return
        try:
            for n in os.listdir(os.path.join(d, "f")):
                fid, p = n.split(".")[0], os.path.join(d, "f", n)
                if fid not in busy and (n.endswith(".teil") or (n.endswith(".mwt") and TRS_ID.match(fid) and fid not in have)) \
                        and now - os.path.getmtime(p) > (3600 if n.endswith(".teil") else 86400):
                    os.remove(p)
        except OSError as _qe:
            log_quiet("tresor.tidy", _qe)


# ---- wrong tries: a growing wait per person, also after a restart; never for ever ---------------------------------------------------------
# The emergency code has its own counter: whoever keeps guessing passwords cannot keep the owner with the paper out. Without a web password
#   everybody is the same person, so its counter is then also per address (130 bits cannot be guessed, whatever the number of addresses).
def trs_nf_key(who, ip=""):
    """the counter of the emergency code; ip = the real address of the connection, never one from a header line. IPv6: the network (/64)"""
    try:
        import ipaddress
        a = ipaddress.ip_address(str(ip).split("%")[0])
        a = getattr(a, "ipv4_mapped", None) or a
        ip = str(a) if a.version == 4 else str(ipaddress.ip_network((int(a), 64), strict=False).network_address)
    except ValueError:
        ip = ""
    return "nf|%s|%s" % (who, ip)


def _trs_fail_file():
    return os.path.join(DATA_DIR, "tresor_versuche.json")


def _trs_fails():
    if TRS["fails"] is None:
        F = {}
        try:
            with open(_trs_fail_file(), encoding="utf-8") as f:
                for k, v in json.load(f).items():
                    F[str(k)[:60]] = {"n": max(0, min(99, int(v["n"]))), "t": float(v["t"])}
        except FileNotFoundError:
            pass                                             # quiet: no wrong try yet
        except Exception as _qe:
            log_quiet("tresor.fails", _qe)
        TRS["fails"] = F
    return TRS["fails"]


def _trs_fails_save():
    try:
        trs_write(_trs_fail_file(), json.dumps(TRS["fails"]).encode())
    except OSError as _qe:
        log_quiet("tresor.fails_save", _qe)


def trs_wait(key, now=None):
    """seconds this person still has to wait (0 = may try). The wait of one person never locks out another one."""
    now = time.time() if now is None else now
    e = _trs_fails().get(key)
    if not e:
        return 0
    if now < e["t"]:                                         # the clock was set back: the wait starts now, at most once in full
        e["t"] = now
    if now - e["t"] > 86400:
        _trs_fails().pop(key, None)
        return 0
    w = 0.0 if e["n"] < TRS_FREE else min(TRS_WAIT_MAX, 5.0 * 2 ** min(20, e["n"] - TRS_FREE))
    return max(0, int(math.ceil(e["t"] + w - now)))


def trs_try(key, fn, note=None):
    """one try at a time: count first (a power cut or many requests at once gain nothing), then calculate; right = forget the count"""
    if not TRS["try"].acquire(timeout=20):
        raise TrsErr("The vault is busy - try again in a moment.", 429, wait=3)
    try:
        w = trs_wait(key)
        if w:
            raise TrsErr("Too many wrong tries - wait {n} seconds.", 429, {"n": w}, wait=w)
        F = _trs_fails()
        now = time.time()
        for k in [k for k, v in F.items() if k != key and now - v["t"] > 86400]:
            F.pop(k)
        nf = sorted((k for k in F if k.startswith("nf|") and k != key), key=lambda k: F[k]["t"])
        for k in nf[:max(0, len(nf) - TRS_NF_MAX + 1)]:      # (never one of a password: those are as many as there are users)
            F.pop(k)
        e = F.setdefault(key, {"n": 0, "t": 0.0})
        e.update(n=e["n"] + 1, t=time.time())
        n = e["n"]
        _trs_fails_save()
        try:
            r = fn()
        except TrsErr:                                       # (damaged, no memory: nobody guessed)
            e["n"] = n - 1
            _trs_fails_save()
            raise
        if r is not None:
            F.pop(key, None)
            _trs_fails_save()
            return r
        if note and n % 5 == 0:
            note(n)
        raise TrsErr("Wrong password or code.", 403, wait=trs_wait(key))
    finally:
        TRS["try"].release()


# ---- sessions: only in memory ---------------------------------------------------------------------------------------------------------
def _trs_th(token):
    return _trs_hash.sha256(str(token or "").encode()).hexdigest()


def _trs_end(h):
    """(under the lock) forget a session; with the last one also the decrypted list"""
    s = TRS["ses"].pop(h, None)
    if s:
        s["dead"] = True
        for uid in [k for k, u in TRS["ups"].items() if u["h"] == h]:
            _trs_up_drop(uid)
        trs_wipe(s["mk"])
    if not TRS["ses"]:
        TRS["idx"], TRS["idx_dir"] = None, ""


def _trs_expire(now=None):
    now = time.monotonic() if now is None else now
    with TRS["lock"]:
        for h in [k for k, s in TRS["ses"].items() if now - s["last"] > TRS_IDLE]:
            _trs_end(h)
        return bool(TRS["ses"])


def trs_sweep():
    while True:
        time.sleep(2)
        with TRS["lock"]:
            if not _trs_expire():
                TRS["sweep"] = False
                return


def trs_get(token, who, touch=True):
    """the open session of this page (and only of the person who opened it) or «closed»"""
    _trs_expire()
    with TRS["lock"]:
        s = TRS["ses"].get(_trs_th(token)) if token else None
        if not s or s["who"] != who:
            raise TrsErr("The vault is closed.", 401, closed=True)
        if touch:
            s["last"] = time.monotonic()
        return s


def trs_left(s):
    return max(0, int(math.ceil(TRS_IDLE - (time.monotonic() - s["last"]))))


def trs_close(token):
    with TRS["lock"]:
        _trs_end(_trs_th(token))


def _trs_session(d, vid, mk, who, name, mode):
    with TRS["lock"]:
        if TRS["idx"] is None or TRS["idx_dir"] != d:
            for h in list(TRS["ses"]):                       # (another drive: the open ones belong to the old one)
                _trs_end(h)
            TRS["idx"] = _trs_idx_load(d, vid, mk)
            TRS["idx_dir"] = d
        tok = _trs_rand.token_urlsafe(32)
        s = {"mk": bytearray(mk), "vid": vid, "who": who, "name": name, "mode": mode, "last": time.monotonic(), "h": _trs_th(tok)}
        TRS["ses"][s["h"]] = s
        if not TRS["sweep"]:
            TRS["sweep"] = True
            threading.Thread(target=trs_sweep, daemon=True, name="tresor").start()
    trs_wipe(mk)
    return tok, s


def trs_pw_check(pw):
    if not isinstance(pw, str) or len(_trs_uni.normalize("NFC", pw)) < TRS_PW_MIN:
        raise TrsErr("The password needs at least {n} characters.", 400, {"n": TRS_PW_MIN})
    if len(pw) > 500:
        raise TrsErr("invalid value")


def trs_setup(pw, who, name):
    """a new, empty vault -> (token, session, emergency code)"""
    trs_pw_check(pw)
    _trs_can_write()
    d = trs_dir()
    with TRS["try"]:
        if trs_exists():
            raise TrsErr("There is already a vault.", 409)
        if tausch_disk_free(trs_base()[0]) < tausch_limits()["min_free"]:
            raise TrsErr("Not enough free space on the storage.")
        mk, vid, code = bytearray(_trs_rand.token_bytes(32)), _trs_rand.token_hex(16), trs_code_new()
        h = {"app": "MoveEye-Tresor", "v": TRS_V, "id": vid, "t": int(time.time()), "pw": trs_wrap(mk, vid, "pw", trs_pw(pw)),
             "nf": trs_wrap(mk, vid, "nf", b"nf|" + trs_code_clean(code).encode())}
        x = _trs_idx_new()
        trs_log(x, "new", name)
        try:
            os.makedirs(os.path.join(d, "f"), mode=0o700, exist_ok=True)
            trs_write(os.path.join(d, "liste.mwt"), trs_pack(mk, vid, b"L", _trs_rand.token_hex(16), json.dumps(x).encode()))
            trs_head_save(d, h)                              # last: only now there is a vault
        except OSError:
            raise TrsErr("Could not be saved on the drive.", 500)
        tok, s = _trs_session(d, vid, mk, who, name, "pw")
    return tok, s, code


def trs_open(pw, code, who, name, note=None, ip="", used=None):
    """open with the password or the emergency code -> (token, session). used() = the emergency code was right (also if the list is damaged then)"""
    d = trs_dir()
    if not trs_exists():
        raise TrsErr("There is no vault yet.", 404)
    h = trs_head(d)
    kind = "nf" if code else "pw"
    if code:
        c = trs_code_clean(code)
        if not c:                                            # (a typing mistake: no try, no wait)
            raise TrsErr("The emergency code has a typing mistake - compare every group with the paper.")
        secret = b"nf|" + c.encode()
    else:
        if not isinstance(pw, str) or not pw or len(pw) > 500:
            raise TrsErr("Enter the password.")
        secret = trs_pw(pw)
    mk = trs_try(trs_nf_key(who, ip) if code else who, lambda: trs_unwrap(h, kind, secret), note)
    if code and used:
        used()
    tok, s = _trs_session(d, h["id"], mk, who, name, kind)
    try:
        with trs_change(s) as x:
            trs_log(x, "open_" + kind, name)
            if kind == "nf":
                x["used"] = int(time.time())
    except TrsErr:
        pass                                                 # quiet: a full or protected drive must not keep anybody out (reading works)
    try:
        _trs_tidy(s)
    except (TrsErr, OSError) as _qe:
        log_quiet("tresor.tidy_open", _qe)
    return tok, s


def trs_pw_change(s, old, new, note=None):
    """a new password: only the wrapped key changes, no file is written again. Opened with the emergency code: without the old one"""
    trs_pw_check(new)
    _trs_can_write()
    d = TRS["idx_dir"]
    h = trs_head(d)
    if s["mode"] != "nf":
        mk = trs_try(s["who"], lambda: trs_unwrap(h, "pw", trs_pw(old or "")), note)
        trs_wipe(mk)
    w = trs_wrap(s["mk"], s["vid"], "pw", trs_pw(new))
    with TRS["lock"]:
        if s.get("dead"):
            raise TrsErr("The vault is closed.", 401, closed=True)
        try:
            trs_head_save(d, dict(trs_head(d), pw=w))
            os.remove(os.path.join(d, "tresor.json.alt"))    # the old password must not open anything any more
        except FileNotFoundError:
            pass                                             # quiet: there was no older copy
        except OSError:
            raise TrsErr("Could not be saved on the drive.", 500)
        for k in [k for k in TRS["ses"] if k != s["h"]]:
            _trs_end(k)
    with trs_change(s) as x:
        trs_log(x, "pw", s["name"])


def trs_code_make(s):
    """a new emergency code; it counts (and the old one ends) only after trs_code_ok"""
    code = trs_code_new()
    s["code"] = code
    return code


def trs_code_ok(s):
    """the paper is printed and put away: the new code counts, the old one does not any more"""
    code = s.get("code")
    if code:
        _trs_can_write()
        w = trs_wrap(s["mk"], s["vid"], "nf", b"nf|" + trs_code_clean(code).encode())
        with TRS["lock"]:
            if s.get("dead"):
                raise TrsErr("The vault is closed.", 401, closed=True)
            d = TRS["idx_dir"]
            try:
                trs_head_save(d, dict(trs_head(d), nf=w))
                os.remove(os.path.join(d, "tresor.json.alt"))
            except FileNotFoundError:
                pass                                         # quiet: there was no older copy
            except OSError:
                raise TrsErr("Could not be saved on the drive.", 500)
        s.pop("code", None)
    with trs_change(s) as x:
        x["paper"], x["used"] = True, 0
        trs_log(x, "code" if code else "paper", s["name"])


# ---- entries -----------------------------------------------------------------------------------------------------------------------------
_TRS_CTRL = re.compile("[\x00-\x08\x0b-\x1f\x7f\u202a-\u202e\u2066-\u2069]")


def trs_text(v, n, line=True):
    v = _TRS_CTRL.sub("", _trs_uni.normalize("NFC", str(v if v is not None else "").replace("\r\n", "\n")))
    return (v.replace("\n", " ") if line else v)[:n]


def trs_find(x, iid, kinds=None):
    for i in x["items"]:
        if i["id"] == iid and (kinds is None or i["k"] in kinds):
            return i
    raise TrsErr("not found", 404)


def trs_list(s):
    """what the page shows; passwords and the text of the notes come only when asked for (trs_secret)"""
    with TRS["lock"]:
        x = TRS["idx"]
        if x is None or s.get("dead"):
            raise TrsErr("The vault is closed.", 401, closed=True)
        out = []
        for i in x["items"]:
            e = {k: i[k] for k in ("id", "k", "n", "t", "del") if k in i}
            if i["k"] == "file":
                e["z"] = i["z"]; e["ext"] = tausch_ext(i["n"])[:8]; e["kind"] = tausch_type(i["n"])[1]
            elif i["k"] == "login":
                e["u"], e["url"], e["pw"] = i.get("u", ""), i.get("url", ""), bool(i.get("p"))
            out.append(e)
        f = os.path.join(TRS["idx_dir"], "stand.json")
        return {"items": out, "snaps": [{k: a.get(k) for k in ("id", "t", "ver", "z", "why")} for a in x["snaps"]], "log": x["log"][:30],
                "paper": bool(x["paper"]), "used": x["used"], "mode": s["mode"], "old": bool(x["old"]),
                "backup": trs_stand(f).get("backup", 0), "due": trs_due(f), "ups": tausch_limits()["file"]}


def trs_secret(s, iid):
    with TRS["lock"]:
        i = trs_find(TRS["idx"], iid, ("note", "login"))
        return {"text": i.get("x", ""), "p": i.get("p", ""), "u": i.get("u", ""), "url": i.get("url", ""), "n": i["n"]}


def trs_entry(s, d):
    """save a note or a login (new without id)"""
    k = d.get("k")
    if k not in ("note", "login"):
        raise TrsErr("invalid value")
    e = {"n": trs_text(d.get("n"), 160).strip(), "x": trs_text(d.get("x"), TRS_NOTE_MAX + 1, False)}
    if len(e["x"]) > TRS_NOTE_MAX:
        raise TrsErr("The text is too long.")
    if k == "login":
        e.update(u=trs_text(d.get("u"), 300), p=trs_text(d.get("p"), 1000), url=trs_text(d.get("url"), 600).strip())
    if not e["n"]:
        raise TrsErr("Please enter a name.")
    with trs_change(s) as x:
        if d.get("id"):
            i = trs_find(x, d["id"], (k,))
        else:
            if len(x["items"]) >= TRS_ITEMS_MAX:
                raise TrsErr("The vault is full.")
            i = {"id": _trs_rand.token_hex(16), "k": k}
            x["items"].insert(0, i)
        i.update(e, t=int(time.time()))
        return {"id": i["id"]}


def trs_rename(s, iid, name):
    n = tausch_clean_name(name)[0]
    if not n:
        raise TrsErr("Please enter a name.")
    with trs_change(s) as x:
        trs_find(x, iid, ("file",))["n"] = n


def trs_trash(s, iid, back=False):
    with trs_change(s) as x:
        i = trs_find(x, iid)
        if back:
            i.pop("del", None)
        else:
            i["del"] = int(time.time())


def trs_purge(s, iid=None):
    """out of the bin for good: one entry or all of them"""
    with trs_change(s) as x:
        d = TRS["idx_dir"]
        gone = [i for i in x["items"] if i.get("del") and (iid is None or i["id"] == iid)]
        if iid is not None and not gone:
            raise TrsErr("not found", 404)
        x["items"] = [i for i in x["items"] if i not in gone]
    _trs_rm(d, [i["id"] for i in gone if i["k"] == "file"])
    return len(gone)


# ---- files: encrypted piece by piece while they arrive ----------------------------------------------------------------------------------------
def trs_usage():
    n = 0
    try:
        with os.scandir(os.path.join(trs_dir(), "f")) as it:
            for e in it:
                n += e.stat().st_size
    except OSError:
        pass                                                 # quiet: no file yet
    return n


def trs_room(size, limit=True):
    L = tausch_limits()
    if limit and size > L["file"]:
        raise TrsErr("Too big: at most {n} per file.", 400, {"n": tausch_fmt(L["file"])})
    rest = sum(u["size"] - u["have"] for u in TRS["ups"].values())
    if limit and trs_usage() + rest + size > L["total"]:
        raise TrsErr("The vault is full.")
    if tausch_disk_free(trs_base()[0]) - rest - size < L["min_free"]:
        raise TrsErr("Not enough free space on the storage.")


def _trs_up_drop(uid):
    u = TRS["ups"].pop(uid, None)
    if u:
        try:
            u["f"].close()
        except OSError:
            pass                                             # quiet: the half file is removed anyway
        try:
            os.remove(u["path"])
        except OSError:
            pass                                             # quiet: gone, or the next opening tidies up


def trs_up_start(s, name, size, kind="file", more=None):
    name = tausch_clean_name(name)[0]
    if not name or not isinstance(size, int) or isinstance(size, bool) or size < 0:
        raise TrsErr("invalid value")
    _trs_can_write()
    with TRS["lock"]:
        if TRS["idx"] is None or s.get("dead"):
            raise TrsErr("The vault is closed.", 401, closed=True)
        if len(TRS["idx"]["items"]) >= TRS_ITEMS_MAX or sum(1 for u in TRS["ups"].values() if u["h"] == s["h"]) >= 4:
            raise TrsErr("The vault is full." if len(TRS["idx"]["items"]) >= TRS_ITEMS_MAX else "The vault is busy - try again in a moment.")
        trs_room(size)
        fid, uid = _trs_rand.token_hex(16), _trs_rand.token_hex(16)
        p = _trs_f(TRS["idx_dir"], fid)[:-4] + ".teil"
        head = trs_blob_head(b"F", fid)
        try:
            os.makedirs(os.path.dirname(p), mode=0o700, exist_ok=True)
            f = _trs_open_new(p)
            f.write(head)
        except OSError:
            raise TrsErr("Could not be saved on the drive.", 500)
        TRS["ups"][uid] = {"h": s["h"], "id": fid, "f": f, "path": p, "head": head, "g": trs_gcm(trs_blob_key(s["mk"], s["vid"], head)),
                           "size": size, "have": 0, "n": 0, "name": name, "kind": kind, "more": more or {}, "lock": threading.Lock()}
        return {"up": uid, "chunk": TRS_CHUNK}


def trs_up_chunk(s, uid, off, data):
    with TRS["lock"]:
        u = TRS["ups"].get(uid)
        if not u or u["h"] != s["h"]:
            raise TrsErr("The upload was interrupted - start again.", 404)
    with u["lock"]:
        if off < u["have"]:
            return u["have"]                                 # sent twice: it is already here
        last = off + len(data) == u["size"]
        if off != u["have"] or u["have"] + len(data) > u["size"] or (len(data) != TRS_CHUNK and not last) or (not data and u["size"]):
            raise TrsErr("invalid value")
        if u.get("last"):
            return u["have"]
        try:
            u["f"].write(trs_seal(u["g"], u["head"], u["n"], last, data))
        except (OSError, ValueError):
            with TRS["lock"]:
                _trs_up_drop(uid)
            raise TrsErr("Could not be saved on the drive.", 500)
        u["n"] += 1; u["have"] += len(data); u["last"] = last
        return u["have"]


def trs_up_finish(s, uid):
    with TRS["lock"]:
        u = TRS["ups"].get(uid)
        if not u or u["h"] != s["h"]:
            raise TrsErr("The upload was interrupted - start again.", 404)
        if u["size"] == 0 and not u.get("last"):
            trs_up_chunk(s, uid, 0, b"")
        if not u.get("last"):
            raise TrsErr("The upload was interrupted - start again.", 409)
        d = TRS["idx_dir"]
        try:
            u["f"].flush(); os.fsync(u["f"].fileno()); u["f"].close()
            os.replace(u["path"], _trs_f(d, u["id"]))
            _trs_sync_dir(os.path.join(d, "f"))
        except (OSError, ValueError):
            _trs_up_drop(uid)
            raise TrsErr("Could not be saved on the drive.", 500)
        TRS["ups"].pop(uid, None)
        e = {"id": u["id"], "t": int(time.time()), "z": u["size"]}
        old = []
        try:
            with trs_change(s) as x:
                if u["kind"] == "snap":
                    x["snaps"].insert(0, dict(e, **u["more"]))
                    old = [] if x["old"] else [a["id"] for a in x["snaps"][TRS_SNAPS:]]
                    del x["snaps"][TRS_SNAPS:]
                else:
                    x["items"].insert(0, dict(e, k="file", n=u["name"]))
        except TrsErr:
            _trs_rm(d, [u["id"]])
            raise
    _trs_rm(d, old)
    return {"id": u["id"]}


def trs_up_abort(s, uid):
    with TRS["lock"]:
        u = TRS["ups"].get(uid)
        if u and u["h"] == s["h"]:
            _trs_up_drop(uid)


def trs_read(s, iid, snap=False):
    """(entry, pieces) of a file; every piece is checked before it goes out, and doing this counts as using the vault"""
    with TRS["lock"]:
        x = TRS["idx"]
        if x is None or s.get("dead"):
            raise TrsErr("The vault is closed.", 401, closed=True)
        i = next((a for a in x["snaps"] if a["id"] == iid), None) if snap else trs_find(x, iid, ("file",))
        if i is None:
            raise TrsErr("not found", 404)
        p = _trs_f(TRS["idx_dir"], iid)
        mk = bytearray(s["mk"])
    try:
        f = open(p, "rb")
        z = os.fstat(f.fileno()).st_size
    except OSError:
        raise TrsErr("This entry is damaged or was changed.", 422)

    def gen():
        try:
            for c in trs_stream(f, z, mk, s["vid"], b"F", iid):
                if s.get("dead"):
                    raise TrsErr("The vault is closed.", 401, closed=True)
                s["last"] = time.monotonic()
                yield c
        finally:
            f.close(); trs_wipe(mk)
    return dict(i), gen()


# ---- the backup file: a plain tar with only encrypted things ----------------------------------------------------------------------------------
def trs_stand(p):
    try:
        with open(p, encoding="utf-8") as f:
            x = json.load(f)
        return x if isinstance(x, dict) else {}
    except (OSError, ValueError):
        return {}


def trs_stand_set(**kv):
    p = os.path.join(trs_dir(), "stand.json")
    with TRS["lock"]:
        try:
            trs_write(p, json.dumps(dict(trs_stand(p), **kv)).encode())
        except OSError as _qe:
            log_quiet("tresor.stand", _qe)


def trs_due(f, now=None):
    """is a backup due (none for three months)?"""
    now = time.time() if now is None else now
    x = trs_stand(f)
    t0 = max(float(x.get("backup") or 0), float(x.get("later") or 0))
    if not t0:
        try:
            with open(os.path.join(os.path.dirname(f), "tresor.json"), encoding="utf-8") as g_:
                t0 = float(json.load(g_).get("t") or 0)
        except (OSError, ValueError):
            return False
    return now - t0 > TRS_REMIND


def trs_backup_parts():
    """(size, pieces) of the backup: head, list and files as they are on the drive - no key is needed"""
    d = trs_dir()
    with TRS["lock"]:
        h = json.dumps(trs_head(d), indent=1).encode()
        try:
            with open(os.path.join(d, "liste.mwt"), "rb") as f:
                idx = f.read()
            fs = sorted((n, os.path.getsize(os.path.join(d, "f", n))) for n in os.listdir(os.path.join(d, "f"))
                        if n.endswith(".mwt") and TRS_ID.match(n[:-4]))
        except OSError:
            raise TrsErr("Could not be read from the drive.", 500)
        TRS["pin"] += 1                                      # nothing is deleted until the download is over
    pad = lambda z: (512 - z % 512) % 512
    size = sum(512 + z + pad(z) for z in [len(h), len(idx)] + [z for _n, z in fs]) + 1024
    box = {"open": True}

    def free():
        with TRS["lock"]:
            if not box["open"]:
                return
            box["open"] = False
            TRS["pin"] -= 1
            late = [] if TRS["pin"] else list(TRS["late"])
            if late:
                TRS["late"].clear()
        for a, b in late:
            _trs_rm(a, [b])

    def head(name, z):
        t = _trs_tar.TarInfo(name)
        t.size, t.mode, t.mtime = z, 0o600, int(time.time())
        return t.tobuf(_trs_tar.USTAR_FORMAT)

    def gen():
        try:
            for n, b in (("tresor.json", h), ("liste.mwt", idx)):
                yield head(n, len(b)) + b + bytes(pad(len(b)))
            for n, z in fs:
                yield head("f/" + n, z)
                with open(os.path.join(d, "f", n), "rb") as f:
                    left = z
                    while left:
                        c = f.read(min(left, TRS_CHUNK))
                        if not c:
                            raise OSError("short file")
                        left -= len(c)
                        yield c
                yield bytes(pad(z))
            yield bytes(1024)
            trs_stand_set(backup=int(time.time()))
        finally:
            free()
    return size, gen(), free


def trs_imp_dir():
    return os.path.join(trs_base()[0], "tresor.ein")


def trs_imp_start(size):
    _trs_can_write()
    if not isinstance(size, int) or isinstance(size, bool) or not 2048 < size < 1 << 42:
        raise TrsErr("This is not a backup of the vault.")
    with TRS["lock"]:
        trs_imp_drop()
        trs_room(size * 2, limit=False)                      # the file and the unpacked vault
        try:
            os.makedirs(trs_imp_dir(), mode=0o700, exist_ok=True)
            TRS["imp"] = {"f": _trs_open_new(os.path.join(trs_imp_dir(), "datei.tar")), "size": size, "have": 0, "t": time.time(), "id": _trs_rand.token_hex(16)}
        except OSError:
            raise TrsErr("Could not be saved on the drive.", 500)
        return {"up": TRS["imp"]["id"], "chunk": TRS_CHUNK}


def trs_imp_drop():
    with TRS["lock"]:
        i, TRS["imp"] = TRS["imp"], None
        if i:
            try:
                i["f"].close()
            except OSError:
                pass                                         # quiet: it is thrown away
        shutil.rmtree(trs_imp_dir(), ignore_errors=True)


def trs_imp_chunk(uid, off, data):
    with TRS["lock"]:
        i = TRS["imp"]
        if not i or i["id"] != uid:
            raise TrsErr("The upload was interrupted - start again.", 404)
        if off < i["have"]:
            return i["have"]
        if off != i["have"] or not data or i["have"] + len(data) > i["size"]:
            raise TrsErr("invalid value")
        try:
            i["f"].write(data)
        except (OSError, ValueError):
            trs_imp_drop()
            raise TrsErr("Could not be saved on the drive.", 500)
        i["have"] += len(data)
        return i["have"]


def trs_imp_open(pw, code, who, name, note=None, ip="", used=None):
    """check the uploaded backup completely (every piece of every file), then it becomes the vault; the present one stays beside it"""
    with TRS["lock"]:
        i = TRS["imp"]
        if not i or i["have"] != i["size"]:
            raise TrsErr("The upload was interrupted - start again.", 409)
        i["f"].flush()
    bad = TrsErr("This is not a backup of the vault.")
    b = trs_base()[0]
    src, neu = os.path.join(trs_imp_dir(), "datei.tar"), os.path.join(trs_imp_dir(), "neu")
    parts = {}
    try:
        with open(src, "rb") as f:                           # (only plain entries, header by header: a prepared long name is never read)
            pos = 0
            while True:
                f.seek(pos)
                b_ = f.read(512)
                if len(b_) < 512 or not any(b_):
                    break
                m = _trs_tar.TarInfo.frombuf(b_, "utf-8", "surrogateescape")
                ok = m.name in ("tresor.json", "liste.mwt") or (m.name.startswith("f/") and m.name.endswith(".mwt") and TRS_ID.match(m.name[2:-4]))
                if not m.isreg() or not ok or m.size < 0 or m.name in parts or len(parts) > 3 * TRS_ITEMS_MAX:
                    raise bad
                parts[m.name] = (pos + 512, m.size)
                pos += 512 + (m.size + 511) // 512 * 512
        if parts["tresor.json"][1] > 65536 or parts["liste.mwt"][1] > TRS_IDX_MAX:
            raise bad
        with open(src, "rb") as f:
            f.seek(parts["tresor.json"][0])
            h = json.loads(f.read(parts["tresor.json"][1]))
        if not trs_head_ok(h):
            raise bad
    except (KeyError, ValueError, OSError, _trs_tar.TarError):
        raise bad
    kind = "nf" if code else "pw"
    c = trs_code_clean(code) if code else ""
    if code and not c:
        raise TrsErr("The emergency code has a typing mistake - compare every group with the paper.")
    mk = trs_try(trs_nf_key(who, ip) if code else who, lambda: trs_unwrap(h, kind, b"nf|" + c.encode() if code else trs_pw(pw or "")), note)
    if code and used:
        used()
    dmg = TrsErr("The backup is damaged or incomplete - nothing was changed.", 422)
    try:
        shutil.rmtree(neu, ignore_errors=True)
        os.makedirs(os.path.join(neu, "f"), mode=0o700)
        with open(src, "rb") as f:
            def take(nm, kd, fid):
                f.seek(parts[nm][0])
                return b"".join(trs_stream(f, parts[nm][1], mk, h["id"], kd, fid)) if kd == b"L" else sum(
                    len(c_) for c_ in trs_stream(f, parts[nm][1], mk, h["id"], kd, fid))
            x = json.loads(take("liste.mwt", b"L", "").decode("utf-8"))
            want = {e["id"]: e["z"] for e in list(x["items"]) + list(x["snaps"]) if e.get("k", "file") == "file"}
            for fid, z in want.items():
                if "f/%s.mwt" % fid not in parts or take("f/%s.mwt" % fid, b"F", fid) != z:
                    raise dmg
            for nm, (a, z) in parts.items():
                if nm.startswith("f/") and nm[2:-4] not in want:
                    continue
                f.seek(a)
                with _trs_open_new(os.path.join(neu, *nm.split("/"))) as o:
                    left = z
                    while left:
                        c_ = f.read(min(left, TRS_CHUNK))
                        if not c_:
                            raise dmg
                        o.write(c_); left -= len(c_)
                    o.flush(); os.fsync(o.fileno())
        with TRS["lock"]:
            d, ready = os.path.join(b, "tresor"), os.path.join(b, "tresor.bereit")
            shutil.rmtree(ready, ignore_errors=True)
            os.rename(neu, ready); _trs_sync_dir(b)
            for k in list(TRS["ses"]):
                _trs_end(k)
            trs_aside(ready=True)
            os.rename(ready, d); _trs_sync_dir(b)
    except (KeyError, TypeError, ValueError):
        trs_wipe(mk)
        raise dmg
    except TrsErr as e:
        trs_wipe(mk)
        raise (dmg if e.status == 422 else e)
    except OSError:
        trs_wipe(mk)
        raise TrsErr("Could not be saved on the drive.", 500)
    trs_imp_drop()
    tok, s = _trs_session(d, h["id"], mk, who, name, kind)
    with trs_change(s) as x:
        trs_log(x, "import", name)
        if kind == "nf":
            x["used"] = int(time.time())
    trs_stand_set(backup=int(time.time()))
    return tok, s


def trs_aside(ready=False):
    """the present vault goes aside (a folder tresor.alt-<time> on the drive): it is never deleted. ready = a played back one takes its place"""
    with TRS["lock"]:
        d = trs_dir()
        for k in list(TRS["ses"]):
            _trs_end(k)
        if not ready:
            _trs_heal(os.path.dirname(d))
        if os.path.isdir(d):
            n = d + ".alt-" + datetime.now().strftime("%Y%m%d-%H%M%S")
            while os.path.exists(n):
                n += "x"
            os.rename(d, n); _trs_sync_dir(os.path.dirname(d))
'''
zd_exec(TRESOR_PY and "\n" * 20 + TRESOR_PY, "639zzzzzzzzzzzzzma_tresor_kern.py")   # the line numbers are those of this file


def tresor_selftest():
    assert trs_ready(), "cryptography missing"
    c = trs_code_new()
    assert trs_code_clean(c.lower().replace("-", " ").replace("0", "o").replace("1", "l")) == c.replace("-", "") and len(c) == 34
    assert not trs_code_clean(c[:-1] + ("0" if c[-1] != "0" else "1")) and not trs_code_clean("")
    mk, vid, fid = bytes(range(32)), "11" * 16, "22" * 16
    import io
    for n in (0, 1, TRS_CHUNK, TRS_CHUNK + 1):
        b = trs_pack(mk, vid, b"F", fid, b"x" * n)
        assert b"".join(trs_stream(io.BytesIO(b), len(b), mk, vid, b"F", fid)) == b"x" * n
    b = trs_pack(mk, vid, b"F", fid, b"y" * (TRS_CHUNK + 5))
    for bad in (b[:-1], b[:TRS_HEAD + TRS_CHUNK + 16], b + b"z", b[:100] + bytes([b[100] ^ 1]) + b[101:]):
        try:
            list(trs_stream(io.BytesIO(bad), len(bad), mk, vid, b"F", fid))
        except TrsErr:
            continue                                         # quiet: (self-test) refused, as it should be
        raise AssertionError("a changed file was accepted")
    return "code, pieces, changed / cut files refused"


SELFTEST_EXTRA.append(("«Vault»: cryptography (639zzzzzzzzzzzzzma)", tresor_selftest))
