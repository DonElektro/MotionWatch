#@ MoveEye – Teil 639zzzzzzzzzzzzzm: «🔏 Verstecktes im Kanal» im «Digitalen Rucksack» (/tausch/versteck, nur Administrator) – einen ntfy-Kanal
#@   ansehen und den unsichtbar versteckten Ort (Kurzbefehl am iPhone, 48 Nullbreite-Zeichen) gleich lesen, auf der Offline-Karte zeigen,
#@   kopierte Nachrichten lesen, eigene Knöpfe und freien Text senden (Automationen am iPhone auslösen), die Antwort abwarten (Ort, Akku,
#@   fester Text), geheimer Text mit Passwort; dazu «🔑 Geheimen Text lesen» (/tausch/geheim) für die Familie. Wird von werkzeuge/bauen.py mit den anderen Teilen zusammengesetzt.
#@ Thema: rucksack, programm
#@ Einstieg: _639zzzzzzzzzzzzzm_routes() (ROUTE_HOOKS: /tausch/versteck, /tausch/geheim, /api/versteck (POST)), _ra_639zzzzzzzzzzzzzm() (ROLE_HOOKS),
#@   _pf_639zzzzzzzzzzzzzm() (PAGE_FILTERS: Zeile im Rucksack), VK_CORE_JS (window.VK: lesen / verstecken), VK_SECRET_JS (window.VKS: geheimer Text), vk_relay(),
#@   vk_topic() (die vier Push-Themen aus 635d, nur lesen), VK_CSS (Aussehen nach der Vorlage)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/versteck_test.py, werkzeuge/schliessen_test.py, vk_selftest
#@ Entscheide: Besitzer 22.12.2026 12:06 (Codewort): Kanal und geheime Zahlen nur im Browser; nur was der Server hat, MoveEye speichert
#@   nichts; nur Administrator; Ort auf der Karte, kopierte Nachricht einfügen, selbst senden (Ort: Karte, MoveEye-Gerät, Handy nur mit https)
#@   · Besitzer 22.12.2026 17:17 (Codewort): eigene Knöpfe (ein Tipp sendet, ohne Nachfrage), freier Text mit Vorschau, Antwort 2 Min. abwarten,
#@   Akkustand / eigene feste Texte als Antwort, geheimer Text (Passwort nur im Browser), Lese-Seite für die Familie ohne Kanal und Orte
#@   · Besitzer 22.12.2026 22:03 (Codewort, freigegebene Vorlage): fünf Kanäle oben (Mein Kanal, Alarm, Info, Gerät, Claude), der gewählte
#@   leuchtet blau; Knöpfe und Gruppen Senden / Lesen / Einrichten nur bei «Mein Kanal»; Mehr / Weniger zeigen; einzelne Nachrichten
#@   ausblenden statt löschen; Karte unter ihrer Nachricht, nur eine offen; Aussehen folgt dem Stil Klassisch / Apple – unten wörtlich
#@   · Besitzer 22.12.2026 23:05 (Codewort): auch die Lese-Seite /tausch/geheim im gleichen Aussehen; Statuszeile, graue Zusatzzeilen und
#@   «Weniger zeigen» nur am Listenende bleiben so
# ----------------------------------------------------------------------------
# Format (genau wie der Kurzbefehl des Besitzers): (Breite + geheime Zahl A) × 10000 und (Länge + geheime Zahl B) × 10000, je gerundet,
#   zusammen 12 Ziffern; jede Ziffer 4 Bit; 0 = U+200B, 1 = U+200C; die 48 Zeichen stehen mitten in einem gewöhnlichen Satz.
#   Das ist gut versteckt, aber KEINE starke Verschlüsselung (steht auch auf der Seite).
# Kurze Antwort (22.12.2026): 3 Ziffern = 12 Zeichen mit derselben Tabelle; 000-100 = Akkustand in %, 101-199 = eigener fester Text (die
#   Liste steht nur im Browser), alles andere = unbekannt. Unterschieden wird an der Länge (48 / 12).
# Geheimer Text: Kennung U+2060 U+2063 U+2060 U+2063, dann 4 Zeichen = 2 Bit je Zeichen (U+200B, U+200C, U+2060, U+2063 = 0, 1, 2, 3):
#   2 Byte Länge + 16 Byte Zufalls-Salz + AES-256-GCM (Text UTF-8, Prüfwert 16 Byte). Schlüssel = PBKDF2-HMAC-SHA256(Passwort in NFC,
#   «MoveEye-Kanal-v1» + Salz, 200000 Runden) wie in 639zzzzc; das Salz ist jedes Mal neu, darum ist auch der Schlüssel jedes Mal neu und
#   der feste IV sicher. Die Länge ist mit geprüft (AAD). Ohne WebCrypto (http im WLAN / Hotspot) rechnet derselbe Code AES-GCM und PBKDF2
#   selbst: überall DASSELBE Format, sonst könnte ein Handy über http eine über https geschriebene Nachricht nicht lesen.
#   Ort und kurze Antwort enthalten U+2060 / U+2063 nie, der geheime Text beginnt immer damit: Verwechslung ausgeschlossen.
# Knöpfe und feste Texte stehen in «versteck-knoepfe», ein gemerktes Passwort in «versteck-passwort» - beide ohne «mw-» (siehe unten).
# Wo die Geheimnisse sind: Server, Kanal und die zwei Zahlen stehen NUR im localStorage dieses Browsers, Schlüssel «versteck-kanal».
#   ACHTUNG: absichtlich OHNE «mw-» am Anfang – alles mit «mw-…» gleicht MoveEye mit dem Pi und den anderen Geräten ab (470
#   ui_seed_script → /api/ui → CFG["web_ui"]). Der Name darf nie mit «mw-» beginnen (Selbsttest).
# Abruf: zuerst direkt vom Browser zum ntfy-Server (MoveEye erfährt nichts). Geht das nicht (der Server erlaubt fremde Seiten nicht, das
#   Handy hat kein Internet), holt MoveEye es: POST /api/versteck, Server und Kanal nur im Körper, nichts wird protokolliert oder
#   gespeichert. Die geheimen Zahlen gehen auch dann nie an MoveEye. Gesendet wird auf dem Weg, der beim Lesen ging, und nie von selbst
#   ein zweites Mal (sonst käme die Nachricht vielleicht doppelt an).
# Weiterleitung sicher: nur https, Port 443, nur ntfy-Server (push_url_is_ntfy), jede Adresse des Namens muss öffentlich sein,
#   verbunden wird mit genau der geprüften Adresse (kein DNS-Wechsel dazwischen), keine Umleitungen, höchstens VK_MAX Bytes.
# Fremde Nachrichten sind fremde Eingabe: nur textContent.
# Umbau nach der Vorlage (Besitzer 22.12.2026, wörtlich, gekürzt):
#   21:49 «dass alle alten Nachrichten zu sehen sind … Es geht aber keine Tasten, um das Ganze zuschliessen … auch die anderen vier Konten»
#   21:53 «dass ich von den anderen vier Kanälen nur eine einfache Ansicht brauche … auf dem Handy gut und übersichtlicher aussieht.
#          Gegebenenfalls halt noch Gruppen machen die dann zusätzlich zugeklappt werden können»
#   21:55 «alle löschen das brauch ich nicht. Ich will nur einzelne Nachrichten ausblenden lassen können. … Wo bist du und Akku nur wenn mein
#          Kanal angewählt ist» · 21:57 «den jeweiligen Kanal, den ich angewählt. Habe blau leuchten im Stil vom Rest»
#   21:58 «Mache es so wie dein Apple Stil» · 22:00 «auf mein kanal auch noch Bilder von der Karte» · 22:02 «wirklich so umgesetzt … wie ich
#          es jetzt hier gesehen habe. Natürlich darf farbliche Nuancen noch an den Stil vom Rest angepasst werden» · 22:03 Codewort
# Die vier Push-Themen (635d): der Browser nennt nur alarm / info / geraet / claude, MoveEye kennt den Namen und holt die Texte mit denselben
#   Prüfungen (vk_request); der Name steht nie in Seite, Antwort oder Protokoll. Nur lesen, gesendet wird dort nie.
# Ausblenden: nur in MoveEye und nur in diesem Browser («versteck-ausgeblendet»: je Kanal höchstens 300 Kennungen mit Zeitpunkt; was der
#   Server nicht mehr hat, fällt nach 7 Tagen weg). Der ntfy-Server erfährt nichts, 6 Sekunden «Rückgängig».
# ----------------------------------------------------------------------------
import http.client as _vk_http
import ipaddress as _vk_ipaddress
import ssl as _vk_ssl

VK_PATHS = ("/tausch/versteck", "/tausch/versteck/", "/api/versteck")
VK_READ_PATHS = ("/tausch/geheim", "/tausch/geheim/")        # the reading page of the family: no channel, no places, asks MoveEye nothing
VK_PORT = 443
VK_MAX = 4_000_000                                           # bytes of one answer
VK_SHOW = 300                                                # the newest messages of the relay
VK_TEXT_MAX = 3800                                           # bytes; ntfy turns longer messages into a file
VK_TIMEOUT = 12
APPKEY_DENY_PATHS.update(VK_PATHS + VK_READ_PATHS)
LOCK_DENY_PATHS.update(VK_PATHS)


def vk_may_read(role, perms=None):
    """the reading page: administrator, family, children; own rights only with «files_view»; friends, «view only» and guests not"""
    return ROLE_OLD.get(role, role) in ("admin", "family", "kid") or (role == "custom" and "files_view" in set(perms or ()))


def _ra_639zzzzzzzzzzzzzm(role, path, method, d, perms=None):   # only the administrator (/tausch/ alone would let «files_view» in)
    if role != "admin" and path in VK_PATHS:
        return False
    if path in VK_READ_PATHS:
        return method in ("GET", "HEAD") and vk_may_read(role, perms)
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzzzzzzzm)


class VkError(Exception):
    """a text for the page (English key) - never with the server, the channel or a message in it. status = what the ntfy server
    answered (5.22.1: the page says why it was not sent, instead of «Unsicher»)"""
    status = 0


def vk_host(server):
    """the host of «https://ntfy.example» or VkError: only https, only the standard port, only ntfy servers, no path / login"""
    m = re.fullmatch(r"https://([A-Za-z0-9.-]{1,253})/?", str(server or "").strip())
    if not m or not push_url_is_ntfy("https://" + m.group(1)):
        raise VkError("MoveEye only fetches from ntfy servers with https.")
    return m.group(1).lower()


def vk_ips(host):
    """the addresses of the host; VkError as soon as ONE of them is not public (home network, this device, …)"""
    try:
        ips = list(dict.fromkeys(x[4][0] for x in socket.getaddrinfo(host, VK_PORT, type=socket.SOCK_STREAM)))
    except (OSError, UnicodeError):
        raise VkError("The server cannot be reached.") from None
    for ip in ips:
        a = _vk_ipaddress.ip_address(ip.split("%")[0])
        a = getattr(a, "ipv4_mapped", None) or a
        if not a.is_global or a.is_multicast or a.is_reserved:
            raise VkError("MoveEye only fetches from ntfy servers with https.")
    if not ips:
        raise VkError("The server cannot be reached.")
    return ips


def vk_ssl():
    return _vk_ssl.create_default_context()


class _VkConn(_vk_http.HTTPSConnection):
    """https to exactly the checked address; the certificate must fit the name"""
    def __init__(self, host, ips):
        super().__init__(host, VK_PORT, timeout=VK_TIMEOUT, context=vk_ssl())
        self._vk_ips = ips

    def connect(self):
        err = None
        for ip in self._vk_ips[:4]:
            try:
                s = socket.create_connection((ip, self.port), self.timeout)
            except OSError as e:
                err = e
                continue
            try:
                self.sock = self._context.wrap_socket(s, server_hostname=self.host)
            except BaseException:
                s.close()
                raise
            return
        raise err or OSError("no address")


def vk_request(server, topic, text=None, since=0):
    """one request to the ntfy server: read what it has (text None) or send one message. -> bytes. Follows no redirect, logs nothing"""
    host = vk_host(server)
    topic = str(topic or "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", topic):
        raise VkError("The name of the channel is not valid.")
    con = _VkConn(host, vk_ips(host))
    try:
        if text is None:
            con.request("GET", "/" + topic + "/json?poll=1&since=%s" % (since or "all"), headers={"User-Agent": "MoveEye"})
        else:
            con.request("POST", "/" + topic, body=text.encode("utf-8"),
                        headers={"User-Agent": "MoveEye", "Content-Type": "text/plain; charset=utf-8"})
        r = con.getresponse()
        if r.status != 200:
            e = VkError("The server refused it.")
            e.status = r.status
            raise e
        raw = r.read(VK_MAX + 1)
        if len(raw) > VK_MAX:
            raise VkError("The channel has too much in it.")
        return raw
    except (OSError, _vk_http.HTTPException):
        raise VkError("The server cannot be reached.") from None
    finally:
        con.close()


def vk_messages(raw):
    """the messages of the answer (one JSON object per line), only the fields the page shows, newest first"""
    out = []
    for ln in raw.decode("utf-8", "replace").split("\n"):
        try:
            m = json.loads(ln)
        except (ValueError, RecursionError):
            continue
        if not isinstance(m, dict) or m.get("event") != "message":
            continue
        tm = m.get("time")
        out.append({"id": str(m.get("id") or "")[:40], "time": tm if isinstance(tm, int) and 0 < tm < 1 << 40 else 0,
                    "title": str(m.get("title") or "")[:300], "message": str(m.get("message") or "")[:5000]})
    out.sort(key=lambda x: -x["time"])
    return out[:VK_SHOW]


def vk_topic(cat):
    """(server, topic) of one of the four push topics of MoveEye (635d) or VkError; the name stays here: not in the answer, not in the log"""
    if cat not in NT_CATS:
        raise VkError("invalid value")
    if ntfy_base() is None or not (CFG.get("notify_type") == "ntfy" or push_url_is_ntfy(str(CFG.get("notify_url") or ""))):
        raise VkError("Push messages over ntfy are not set up.")
    if not ntfy_topics_active():
        raise VkError("The push topics are switched off (Protection → Push messages).")
    return ntfy_base()[0], ntfy_topic_name(cat)


def vk_relay(d):
    """{"action": "topic", "k": "alarm" | "info" | "geraet" | "claude"} -> the messages of a push topic (only reading), or {"action": "poll" | "send", "server", "topic", "text", "since" (seconds, only newer ones)} -> the answer for the page"""
    a = d.get("action")
    if a == "topic":                                         # (the page only knows «alarm» / «info» / «geraet» / «claude»)
        return {"ok": True, "messages": vk_messages(vk_request(*vk_topic(d.get("k"))))}
    if a == "poll":
        n = d.get("since")
        n = n if isinstance(n, int) and not isinstance(n, bool) and 0 < n < 1 << 40 else 0
        return {"ok": True, "messages": vk_messages(vk_request(d.get("server"), d.get("topic"), since=n))}
    if a == "send":
        tx = d.get("text")
        if not isinstance(tx, str) or not tx.strip() or len(tx.encode("utf-8", "replace")) > VK_TEXT_MAX:
            raise VkError("The text is empty or too long.")
        sent = vk_messages(vk_request(d.get("server"), d.get("topic"), tx.encode("utf-8", "replace").decode("utf-8")))
        return dict({"ok": True}, **({k: sent[0][k] for k in ("id", "time")} if sent else {}))   # (so the page knows its own message)
    raise VkError("invalid value")


def _639zzzzzzzzzzzzzm_routes(app, reply, body):             # /tausch/versteck, /api/versteck (550 calls ROUTE_HOOKS once)
    from flask import Response

    @app.route("/tausch/versteck")
    @app.route("/tausch/versteck/")
    def versteck_page():
        if kq_role() != "admin":
            return sx_err(403, "error")
        return Response(vk_page(), mimetype="text/html", headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})

    @app.route("/tausch/geheim")
    @app.route("/tausch/geheim/")
    def geheim_page():
        from flask import g
        p = tausch_who(g)["perms"]
        if not vk_may_read(kq_role(), p):
            return sx_err(403, "error")
        return Response(vk_read_page("files_view" in p), mimetype="text/html", headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})

    @app.route("/api/versteck", methods=["POST"])
    def api_versteck():
        d = body()
        L = norm_lang(d.get("lang") or CFG.get("lang"))
        if kq_role() != "admin":
            return reply({"ok": False, "error": tr("not allowed for your user", L)}, 403)
        try:
            return reply(vk_relay(d))
        except VkError as e:
            return reply({"ok": False, "error": tr(str(e), L), "status": e.status, "sure": str(e) != "The server cannot be reached."}, 400)
        except Exception:                                    # nothing of it into the log (the text could name the channel)
            return reply({"ok": False, "error": tr("The server cannot be reached.", L)}, 500)


ROUTE_HOOKS.append(_639zzzzzzzzzzzzzm_routes)

# ---- the secret text (both pages; werkzeuge/versteck_test.py checks it in node against the Python package «cryptography») ----------------
VK_SECRET_JS = r"""
(function (root) {
  "use strict";
  const S = ["\u200b", "\u200c", "\u2060", "\u2063"], MARK = S[2] + S[3] + S[2] + S[3], MAX = 3800, HEAD = 2 + 16 + 16;   // length, salt, tag
  const FIX = new TextEncoder().encode("MoveEye-Kanal-v1"), IV = new TextEncoder().encode("MoveEyeKanal"), ROUNDS = 200000;
  const bytes = s => new TextEncoder().encode(s), strip = s => String(s == null ? "" : s).replace(/[\u200b\u200c\u2060\u2063]/g, "");
  const cat = (...a) => { const o = new Uint8Array(a.reduce((n, x) => n + x.length, 0)); let p = 0; a.forEach(x => { o.set(x, p); p += x.length; }); return o; };
  const subtle = () => !root.VKS_OWN && root.crypto && root.crypto.subtle || null;   // (VKS_OWN: the test wants the own way)

  // ---- without WebCrypto (http in the home network): SHA-256, PBKDF2 and AES-256-GCM, the same numbers ----
  const K = [], H0 = [];
  for (let n = 2, c = 0; c < 64; n++) { let p = true; for (let i = 2; i * i <= n; i++) if (n % i === 0) { p = false; break; }
    if (p) { const f = x => ((x - Math.floor(x)) * 4294967296) | 0; if (c < 8) H0.push(f(Math.sqrt(n))); K.push(f(Math.cbrt(n))); c++; } }
  const W = new Int32Array(64);
  function press(h, w) {                                       // one block (16 words) into the state h
    let i, a = h[0], b = h[1], c = h[2], d = h[3], e = h[4], f = h[5], g = h[6], q = h[7], x, y, t;
    for (i = 0; i < 16; i++) W[i] = w[i];
    for (; i < 64; i++) { x = W[i - 15]; y = W[i - 2];
      W[i] = (W[i - 16] + W[i - 7] + ((x >>> 7 | x << 25) ^ (x >>> 18 | x << 14) ^ x >>> 3) + ((y >>> 17 | y << 15) ^ (y >>> 19 | y << 13) ^ y >>> 10)) | 0; }
    for (i = 0; i < 64; i++) {
      t = (q + ((e >>> 6 | e << 26) ^ (e >>> 11 | e << 21) ^ (e >>> 25 | e << 7)) + (e & f ^ ~e & g) + K[i] + W[i]) | 0;
      q = g; g = f; f = e; e = (d + t) | 0;
      t = (t + ((a >>> 2 | a << 30) ^ (a >>> 13 | a << 19) ^ (a >>> 22 | a << 10)) + (a & b ^ a & c ^ b & c)) | 0; d = c; c = b; b = a; a = t; }
    h[0] += a; h[1] += b; h[2] += c; h[3] += d; h[4] += e; h[5] += f; h[6] += g; h[7] += q;
  }
  function sha(m, h, n0) {                                      // the rest m after n0 bytes that are already in h -> h
    const l = ((m.length + 8 >> 6) + 1) * 64, b = new Uint8Array(l), v = new DataView(b.buffer), w = new Int32Array(16);
    b.set(m); b[m.length] = 128; v.setUint32(l - 4, (n0 + m.length) * 8);
    for (let p = 0; p < l; p += 64) { for (let i = 0; i < 16; i++) w[i] = v.getInt32(p + i * 4); press(h, w); }
    return h;
  }
  const words = b => { const v = new DataView(b.buffer, b.byteOffset), w = new Int32Array(b.length / 4); for (let i = 0; i < w.length; i++) w[i] = v.getInt32(i * 4); return w; };
  const unword = h => { const o = new Uint8Array(32), v = new DataView(o.buffer); for (let i = 0; i < 8; i++) v.setInt32(i * 4, h[i]); return o; };
  async function pbkdf2(pw, salt, rounds) {                     // the first 32 bytes; gives the page some air in between
    if (pw.length > 64) pw = unword(sha(pw, Int32Array.from(H0), 0));
    const pad = x => { const b = new Uint8Array(64).fill(x); pw.forEach((v, i) => { b[i] ^= v; }); const h = Int32Array.from(H0); press(h, words(b)); return h; };
    const I = pad(0x36), O = pad(0x5c), h = new Int32Array(8), w = new Int32Array(16);
    let u = sha(unword(sha(cat(salt, new Uint8Array([0, 0, 0, 1])), Int32Array.from(I), 64)), Int32Array.from(O), 64);
    const r = Int32Array.from(u); w[8] = 0x80000000 | 0; w[15] = 96 * 8;
    for (let n = 1; n < rounds; n++) {
      w.set(u); h.set(I); press(h, w); w.set(h); h.set(O); press(h, w); u.set(h);
      for (let i = 0; i < 8; i++) r[i] ^= h[i];
      if (n % 20000 === 0) await new Promise(f => setTimeout(f, 0));
    }
    return unword(r);
  }
  const BOX = new Uint8Array(256);
  for (let p = 1, q = 1, i = 0; i < 255; i++) { p = (p ^ p << 1 ^ (p & 128 ? 0x11b : 0)) & 255; q ^= q << 1; q ^= q << 2; q ^= q << 4; q &= 255; if (q & 128) q ^= 9;
    const r = n => (q << n | q >> 8 - n) & 255; BOX[p] = q ^ r(1) ^ r(2) ^ r(3) ^ r(4) ^ 99; }
  BOX[0] = 99;
  function aes(key) {                                           // -> one block encrypted (GCM needs no more)
    const w = new Uint8Array(240); w.set(key); let rc = 1;
    for (let i = 32; i < 240; i += 4) { let t = [w[i - 4], w[i - 3], w[i - 2], w[i - 1]];
      if (i % 32 === 0) { t = [BOX[t[1]] ^ rc, BOX[t[2]], BOX[t[3]], BOX[t[0]]]; rc <<= 1; } else if (i % 32 === 16) t = t.map(x => BOX[x]);
      for (let k = 0; k < 4; k++) w[i + k] = w[i - 32 + k] ^ t[k]; }
    const x2 = a => (a << 1 ^ (a & 128 ? 0x11b : 0)) & 255;
    return b => { let s = b.map((v, i) => v ^ w[i]);
      for (let r = 1; r < 15; r++) { const o = new Uint8Array(16);
        for (let i = 0; i < 16; i++) o[i] = BOX[s[(i + (i % 4) * 4) % 16]];
        if (r < 14) for (let c = 0; c < 16; c += 4) { const a = o.slice(c, c + 4), e = a[0] ^ a[1] ^ a[2] ^ a[3]; for (let i = 0; i < 4; i++) o[c + i] = a[i] ^ e ^ x2(a[i] ^ a[(i + 1) % 4]); }
        s = o.map((v, i) => v ^ w[r * 16 + i]); }
      return s; };
  }
  function gcm(key, iv, data, aad, back) {                      // back = open: data is the ciphertext. -> [bytes, tag]
    const E = aes(key), h = words(E(new Uint8Array(16))), y = new Int32Array(4), out = new Uint8Array(data.length), ctr = new Uint8Array(16), v = new DataView(ctr.buffer); ctr.set(iv);
    for (let p = 0, n = 2; p < data.length; p += 16) { v.setUint32(12, n++); const k = E(ctr); for (let i = 0; i < 16 && p + i < data.length; i++) out[p + i] = data[p + i] ^ k[i]; }
    const mix = b => { for (let p = 0; p < b.length; p += 16) { const c = new Uint8Array(16); c.set(b.subarray(p, p + 16)); const w = words(c), z = [0, 0, 0, 0], m = Array.from(h);
      for (let i = 0; i < 4; i++) y[i] ^= w[i];
      for (let i = 0; i < 128; i++) { if (y[i >> 5] >>> 31 - i % 32 & 1) for (let k = 0; k < 4; k++) z[k] ^= m[k];
        const l = m[3] & 1; for (let k = 3; k > 0; k--) m[k] = m[k] >>> 1 | m[k - 1] << 31; m[0] = m[0] >>> 1 ^ (l ? 0xe1000000 : 0); }
      for (let i = 0; i < 4; i++) y[i] = z[i]; } };
    const len = new Uint8Array(16), lv = new DataView(len.buffer); lv.setUint32(4, aad.length * 8); lv.setUint32(12, data.length * 8);
    mix(aad); mix(back ? data : out); mix(len); v.setUint32(12, 1);
    const g = new Uint8Array(16), gv = new DataView(g.buffer); for (let i = 0; i < 4; i++) gv.setInt32(i * 4, y[i]);
    return [out, E(ctr).map((x, i) => x ^ g[i])];
  }

  // ---- one way for everybody ----
  async function key(pw, salt, use) {
    const p = bytes(String(pw).normalize("NFC")), s = cat(FIX, salt), C = subtle();
    if (!C) return pbkdf2(p, s, ROUNDS);
    return C.deriveKey({name: "PBKDF2", hash: "SHA-256", salt: s, iterations: ROUNDS}, await C.importKey("raw", p, "PBKDF2", false, ["deriveKey"]), {name: "AES-GCM", length: 256}, false, [use]);
  }
  async function seal(pw, text, salt) {                         // -> length + salt + ciphertext + tag
    const m = bytes(text), n = new Uint8Array([m.length >> 8, m.length & 255]), C = subtle();
    if (!salt) { salt = new Uint8Array(16); root.crypto.getRandomValues(salt); }
    const k = await key(pw, salt, "encrypt");
    return cat(n, salt, C ? new Uint8Array(await C.encrypt({name: "AES-GCM", iv: IV, additionalData: n, tagLength: 128}, k, m)) : cat(...gcm(k, IV, m, n, false)));
  }
  async function unseal(pw, b) {                                // -> text, or null (wrong password or changed - not to be told apart)
    try {
      const n = b.subarray(0, 2), salt = b.slice(2, 18), c = b.slice(18), C = subtle(), k = await key(pw, salt, "decrypt"); let m;
      if (C) m = new Uint8Array(await C.decrypt({name: "AES-GCM", iv: IV, additionalData: n, tagLength: 128}, k, c));
      else { const [o, tag] = gcm(k, IV, c.subarray(0, -16), n, true); let d = 0; tag.forEach((x, i) => { d |= x ^ c[c.length - 16 + i]; }); if (d) return null; m = o; }
      return new TextDecoder("utf-8", {fatal: true}).decode(m);
    } catch (e) { return null; }
  }
  const signs = b => { let s = MARK; b.forEach(x => { for (let k = 6; k >= 0; k -= 2) s += S[x >> k & 3]; }); return s; };
  // -> {none: true} | {err: "incomplete"} | {data}
  function find(t) {
    t = String(t == null ? "" : t); const i = t.indexOf(MARK); if (i < 0) return {none: true};
    const r = /^[\u200b\u200c\u2060\u2063]*/.exec(t.slice(i + 4))[0], b = new Uint8Array(r.length >> 2);
    for (let k = 0; k < b.length; k++) for (let j = 0; j < 4; j++) b[k] = b[k] << 2 | S.indexOf(r[k * 4 + j]);
    const n = b.length < 2 ? Infinity : (b[0] << 8 | b[1]) + HEAD;
    return b.length < n ? {err: "incomplete"} : {data: b.slice(0, n)};
  }
  const cut = t => String(t == null ? "" : t).replace(/\u2060\u2063\u2060\u2063[\u200b\u200c\u2060\u2063]*/g, "");   // the text without its secret part
  const room = vis => Math.floor((MAX - bytes(strip(vis).trim()).length - 12) / 12) - HEAD;     // bytes of secret text that still fit
  // where signs go: between two letters nearest to «at», never inside an emoji or an accented letter
  function gap(C, at) {
    const join = /^[\u200d\ufe0e\ufe0f\u20e3\p{M}\u{1f3fb}-\u{1f3ff}\u{e0020}-\u{e007f}]$/u, ri = /^[\u{1f1e6}-\u{1f1ff}]$/u, L = /^\p{L}$/u;
    let best = -1, bs = 1e9;
    for (let i = 1; i < C.length; i++) {
      let n = 0; while (n < i && ri.test(C[i - 1 - n])) n++;                   // a flag = two signs: only between whole flags
      if (join.test(C[i]) || C[i - 1] === "\u200d" || (n % 2 && ri.test(C[i]))) continue;
      const s = Math.abs(i - at) + (L.test(C[i]) && L.test(C[i - 1]) ? 0 : 1e6);
      if (s < bs) { bs = s; best = i; }
    }
    return best;
  }
  // -> {text} or {err: "short" | "long" | "empty"}; near the end, so the sentence stays readable if an app cuts a long message
  async function hide(vis, pw, text, salt) {
    const C = Array.from(strip(vis).trim()), i = gap(C, C.length); text = String(text == null ? "" : text).trim();
    if (!text || !pw) return {err: "empty"}; if (i < 0) return {err: "short"}; if (bytes(text).length > room(vis)) return {err: "long"};
    return {text: C.slice(0, i).join("") + signs(await seal(pw, text, salt)) + C.slice(i).join("")};
  }
  root.VKS = {strip, cut, find, room, gap, hide, seal, unseal, bytes, MAX};
})(typeof window !== "undefined" ? window : globalThis);
"""

# ---- the format, without the page (werkzeuge/versteck_test.py runs it in node against the reader of the owner) ------------------------
VK_CORE_JS = r"""
(function (root) {
  "use strict";
  const N0 = "\u200b", N1 = "\u200c", T = root.VKS;
  // «3,1234» or «3.1234» -> number, everything else NaN
  const num = s => { s = String(s == null ? "" : s).trim().replace(",", "."); return /^-?\d{1,3}(\.\d{1,8})?$/.test(s) ? parseFloat(s) : NaN; };
  // the hidden signs: a run of exactly 48 (place) or 12 (short answer) wins (other text may have single ones), otherwise all of them together
  function bits(t) { const R = T.cut(t).match(/[\u200b\u200c]+/g) || []; return R.find(r => r.length === 48) || R.find(r => r.length === 12) || R.join(""); }
  // -> {la, lo} or {n: 0 … 999} (short answer) or {none: true} or {err: "incomplete" (n) | "digits" | "secret" | "range"}
  function read(t, a, b) {
    const s = bits(t); if (!s) return {none: true};
    if (s.length !== 48 && s.length !== 12) return {err: "incomplete", n: s.length};
    let y = "";
    for (let i = 0; i < s.length; i += 4) { let v = 0; for (let k = 0; k < 4; k++) v = v * 2 + (s[i + k] === N1 ? 1 : 0); if (v > 9) return {err: "digits"}; y += v; }
    if (y.length === 3) return {n: +y};
    if (!isFinite(a) || !isFinite(b)) return {err: "secret"};
    const la = +(y.slice(0, 6) / 1e4 - a).toFixed(4) || 0, lo = +(y.slice(6) / 1e4 - b).toFixed(4) || 0;
    return Math.abs(la) > 90 || Math.abs(lo) > 180 ? {err: "range"} : {la, lo};
  }
  const code = z => String(z).replace(/\d/g, d => (+d).toString(2).padStart(4, "0")).replace(/0/g, N0).replace(/1/g, N1);   // digits -> signs
  const put = (t, z) => { const C = Array.from(T.strip(t).trim()), i = T.gap(C, C.length / 2); return i < 0 ? {err: "short"} : {text: C.slice(0, i).join("") + code(z) + C.slice(i).join("")}; };
  // -> {text} or {err: "secret" | "place" | "numbers" | "short"}
  function hide(t, la, lo, a, b) {
    if (!isFinite(a) || !isFinite(b)) return {err: "secret"};
    if (!isFinite(la) || !isFinite(lo) || Math.abs(la) > 90 || Math.abs(lo) > 180) return {err: "place"};
    const x = Math.round((la + a) * 1e4), y = Math.round((lo + b) * 1e4);
    if (x < 0 || x > 999999 || y < 0 || y > 999999) return {err: "numbers"};
    const h = put(t, String(x).padStart(6, "0") + String(y).padStart(6, "0")); if (h.err) return h;
    const r = read(h.text, a, b);
    return Math.abs(r.la - la) < 1.1e-4 && Math.abs(r.lo - lo) < 1.1e-4 ? h : {err: "numbers"};
  }
  // the short answer 0 … 999 in a sentence; the tables for the shortcut (JSON: digit -> 4 signs, battery level -> 12 signs)
  const short = (t, n) => put(t, String(n).padStart(3, "0"));
  const digits = () => JSON.stringify(Object.fromEntries([...Array(10).keys()].map(d => [d, code(d)])));
  const battery = () => JSON.stringify(Object.fromEntries([...Array(101).keys()].map(n => [n, code(String(n).padStart(3, "0"))])));

  // ---- the buttons: what is really sent, and where a loop or a double reaction could come from ----
  const norm = s => T.strip(s).toLowerCase().replace(/\s+/g, " ").trim();
  const wordy = s => " " + norm(s).replace(/[^\p{L}\p{N}]+/gu, " ").trim() + " ";
  // always with a full stop / question mark at the end, the name before it: so «Where are you?» is never part of «Where are you, Anna?»
  function sentence(b) {
    const m = /^([\s\S]*?)\s*([.!?…]*)$/.exec(T.strip(b.s).replace(/\s+/g, " ").trim()), to = String(b.to || "").trim();
    return m[1] ? m[1] + (to && !wordy(m[1]).includes(wordy(to)) ? ", " + to : "") + (m[2] || ".") : "";
  }
  // D = {k: buttons, a: {number: fixed text}, c: the sentence around a fixed text}, msgs = newest first, own = ids sent from here -> [[kind, a, b], …]
  function loops(D, msgs, own) {
    const out = [], S = D.k.map(sentence), Q = S.map(norm);
    Q.forEach((q, i) => { if (!q) return;
      Q.forEach((p, j) => { if (i !== j && p.includes(q) && (p !== q || i < j)) out.push(["both", S[i], S[j]]); });
      Object.values(D.a).concat(D.c || []).forEach(x => { if (norm(x).includes(q)) out.push(["fixed", S[i], x]); });
      if ((msgs || []).slice(0, 30).some(m => { const v = norm(m.message); return !(own && own.has(m.id)) && v.includes(q) && (!read(m.message, 0, 0).none || !Q.includes(v)); })) out.push(["answer", S[i], ""]); });
    return out;
  }
  // foreign or old input -> a clean list (null = not a list)
  function clean(x) {
    if (!x || typeof x !== "object" || Array.isArray(x) || (x.k !== undefined && !Array.isArray(x.k))) return null;
    const c = (v, n) => T.strip(typeof v === "string" ? v : "").replace(/\s+/g, " ").trim().slice(0, n), D = {k: [], a: {}, c: c(x.c, 200)};
    (x.k || []).slice(0, 24).forEach(b => { if (b && typeof b === "object" && c(b.s, 200)) D.k.push({i: Array.from(c(b.i, 16)).slice(0, 8).join("") || "💬", n: c(b.n, 40) || c(b.s, 40), s: c(b.s, 200), to: c(b.to, 30), w: b.w !== false}); });
    if (x.a && typeof x.a === "object") for (let n = 101; n < 200; n++) if (c(x.a[n], 200)) D.a[n] = c(x.a[n], 200);
    return D;
  }
  root.VK = {num, read, hide, short, digits, battery, sentence, loops, clean};
})(typeof window !== "undefined" ? window : globalThis);
"""

# the look of the approved draft (owner 22.12.2026 22:02): sizes and distances from it; colours «Classic» = the ones of MoveEye, «Apple» = ST_CSS
VK_CSS = r"""
#vk{--s:var(--panel);--ic:var(--btn2);--ch:var(--mut);--fill:var(--panel);--in:color-mix(in srgb,var(--field) 45%,transparent);--un:var(--btn2);--bw:1px;font-size:16px;letter-spacing:-.01em}
html.mw-apple #vk{--ic:var(--ap-ic);--ch:var(--ap-chev);--fill:var(--ap-fill);--in:rgba(44,44,46,.25);--un:#2c2c2e;--bw:0px}
html.mw-apple body.light #vk{--in:rgba(118,118,128,.06);--un:#fff}
html.mw-fenster #vk>.vk-back{display:none}
#vk h2{display:flex;align-items:center;gap:12px;font-weight:500;font-size:19px;margin:6px 0 0}
#vk .bl{background:var(--s);border:var(--bw) solid var(--line);border-radius:12px;overflow:hidden}
#vk .ic{width:30px;height:30px;flex:none;border-radius:7px;background:var(--ic);display:flex;align-items:center;justify-content:center;font-size:17px;line-height:1}
#vk :where(.ks button,.bu,.vk-k,.mw){all:unset;box-sizing:border-box;cursor:pointer;-webkit-tap-highlight-color:transparent}
#vk :is(button,summary,a):focus-visible{outline:2px solid var(--acc);outline-offset:-2px}
#vk .rw{display:flex;align-items:center;gap:12px;width:100%;min-height:52px;padding:6px 12px;position:relative;font-size:16px;line-height:1.25;font-weight:400;color:var(--txt);text-decoration:none;list-style:none}
#vk summary.rw{cursor:pointer}#vk summary.rw::-webkit-details-marker{display:none}
#vk :is(summary.rw,a.rw)::after{content:"›";margin-left:auto;color:var(--ch);font-size:22px;font-weight:500;line-height:1;transition:transform .2s}
#vk .vl{margin-left:auto;color:var(--mut);font-size:15px}#vk .vl+*{margin-left:0}#vk .gr>summary.rw::after{margin-left:0}
#vk details[open]>summary.rw::after{transform:rotate(90deg);color:var(--acc)}
#vk .gr+.gr>.rw::before,#vk .bd>.rw::before,#vk .it>.rw::before{content:"";position:absolute;top:0;right:0;left:54px;border-top:.5px solid var(--line)}
#vk .bd{background:var(--in)}#vk .bd .rw{padding-left:24px}#vk .bd .ic{width:26px;height:26px;font-size:15px}
#vk .in{padding:2px 12px 14px;font-size:14px;letter-spacing:0}
#vk .in :is(input:not([type=checkbox]),textarea){background:var(--field);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:10px;font:inherit;font-size:16px;width:100%;box-sizing:border-box}
#vk .in textarea{min-height:76px;resize:vertical}html.mw-apple #vk .in :is(input:not([type=checkbox]),textarea){background:var(--ap-fill);border:0}
#vk .ks{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:4px;margin-top:6px;background:var(--fill);border:var(--bw) solid var(--line);border-radius:14px;padding:4px}
#vk h2:not(.fx-hide)+.ks{margin-top:16px}
#vk .ks button{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:3px;min-height:58px;border-radius:11px;font-size:11px;line-height:normal;text-align:center;color:color-mix(in srgb,var(--txt) 82%,var(--bg))}
#vk .ks span{font-size:20px;line-height:1.1}
#vk .ks button[aria-pressed=true]{background:var(--acc);color:#fff;font-weight:500;box-shadow:0 0 14px 2px color-mix(in srgb,var(--acc) 60%,transparent)}
#vk .vk-ks{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px;margin-top:16px}#vk .vk-ks:empty{display:none}
#vk .vk-k{min-height:50px;padding:6px 8px;border:var(--bw) solid var(--line);border-radius:12px;background:var(--s);color:var(--acc);display:flex;align-items:center;justify-content:center;text-align:center;font-weight:500;line-height:1.25}
#vk .vk-k:disabled{opacity:.5}#vk .vk-k small{display:block;color:var(--mut);font-size:13px;font-weight:400}
#vk .vk-pad{padding:12px;margin-top:16px}
#vk .ub{display:flex;align-items:center;gap:12px;font-size:13px;line-height:1.3;color:var(--mut);margin:14px 12px 0;min-height:40px}#vk .ub>span{min-width:0}#vk .ub small{display:block;font-size:11px}
#vk .ub .bu{margin-left:auto;font-size:14px}
#vk .bu{color:var(--acc);font-size:15px;line-height:18px;padding:12px 0;white-space:nowrap;flex:none}#vk .bu:disabled{opacity:.5}
#vk .rw>.bu{margin-left:auto}#vk #vk-un .bl{margin-top:10px;background:var(--un)}#vk #vk-un .bu{font-weight:500}
#vk .nw>.rw{min-height:64px;padding:10px 12px}#vk .nw+.nw,#vk .mw{border-top:.5px solid var(--line)}#vk .mw{color:var(--acc);display:flex;justify-content:center;min-height:52px;align-items:center;font-size:16px;width:100%}
#vk .tx{min-width:0;flex:1}#vk .tx small{display:block;color:var(--mut);font-size:13px;line-height:1.25}#vk .tx .vk-t{margin:0}#vk .tx .vk-bad{font-size:13px}
#vk .kk{margin-left:auto;display:flex;gap:14px;flex:none}#vk .vk-no{color:var(--mut)}
#vk .kt,#vk .vk-sq{padding:0 12px 12px}#vk .kt .vk-map{height:180px;min-height:0;margin:0;border:0;border-radius:10px}
#vk .vk-sq{font-size:14px}#vk .vk-sq input{background:var(--field);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:10px;font-size:16px;min-width:0}
#vk #vk-ksm:not(:empty){margin-top:8px;font-size:14px}
#vk #vk-gp{margin-top:22px}
#vk .vg-bl{margin-top:6px}#vk h2:not(.fx-hide)+.vg-bl{margin-top:16px}#vk .vg-bl .in{padding:12px}#vk .vg-n{margin:10px 12px 0}
"""

VK_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<title>MoveEye</title>
<style>
/*BASECSS*/
main{padding:12px;max-width:980px;margin:0 auto}
.vk-back{color:var(--acc2);text-decoration:none;font-weight:600;min-height:44px;min-width:44px;display:inline-flex;align-items:center;gap:5px;white-space:nowrap}
.vk-c{border:1px solid var(--line);border-radius:var(--r);background:var(--panel);padding:12px 14px;margin:0 0 12px;box-shadow:var(--shadow)}
.vk-c>summary{cursor:pointer;font-weight:700;min-height:32px;display:flex;align-items:center;gap:8px;list-style:none}
.vk-c>summary::-webkit-details-marker{display:none}
.vk-c>summary::after{content:"›";margin-left:auto;color:var(--mut);font-size:20px}.vk-c[open]>summary::after{transform:rotate(90deg)}
.vk-g{display:grid;grid-template-columns:1fr 1fr;gap:10px;margin:8px 0}
.vk-f{display:flex;flex-direction:column;gap:5px;min-width:0;font-size:13px;color:var(--mut)}
.vk-c input,.vk-c textarea{background:var(--field);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:10px;font:inherit;font-size:16px;width:100%;box-sizing:border-box}
.vk-c textarea{min-height:76px;resize:vertical}
.vk-b{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px}.vk-b button{min-height:44px}.vk-b button.on{background:var(--acc);color:#fff}
.vk-n{font-size:12.5px;color:var(--mut);line-height:1.45;margin:8px 0 0}
.vk-t{white-space:pre-wrap;overflow-wrap:anywhere;margin:3px 0}
.vk-p{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.vk-p b{font-variant-numeric:tabular-nums;-webkit-user-select:all;user-select:all}.vk-p button{min-height:44px}
.vk-bad{color:var(--red);font-size:13.5px}.vk-ok{color:var(--grn);font-size:13.5px}
.vk-map{position:relative;height:min(46vh,420px);min-height:240px;border-radius:12px;overflow:hidden;border:1px solid var(--line);background:#e2dfd6;margin:10px 0 0;touch-action:none}
body:not(.light) .vk-map{background:#1d2125}.vk-map>div:first-child{position:absolute;inset:0}
.vk-pre{border:1px solid var(--acc);border-radius:12px;padding:10px 12px;margin-top:10px}
.vk-new{background:color-mix(in srgb,var(--grn) 14%,transparent)}
.vk-tag{background:var(--grn);color:#fff;border-radius:8px;padding:1px 7px;font-size:12px;font-weight:700;margin-left:6px}
.vk-w{display:flex;align-items:center;gap:10px;margin-top:10px;font-size:14px}.vk-w span{flex:1;min-width:0}.vk-w button{min-height:44px;flex:none}
.vk-warn{color:var(--yel);font-size:13.5px;line-height:1.4;margin-top:8px}
.vk-r{display:flex;align-items:center;gap:6px;border-top:1px solid var(--line);padding:6px 0}.vk-r>span{flex:1;min-width:0;overflow-wrap:anywhere;font-size:14px}
.vk-r>b{flex:none;font-variant-numeric:tabular-nums}.vk-r>button{min-width:44px;min-height:44px;padding:0 8px;flex:none}
.vk-x{display:flex;align-items:center;gap:10px;min-height:44px;font-size:14px;color:var(--txt)}.vk-x input{width:22px;height:22px;flex:none}
.vk-gd details{border-top:1px solid var(--line)}.vk-gd details summary{cursor:pointer;min-height:44px;display:flex;align-items:center;gap:8px;font-weight:600}
.vk-gd ol{margin:0 0 10px;padding-left:22px;line-height:1.45;font-size:14px}.vk-gd li{margin:6px 0}
.vk-bub{background:var(--field);border-radius:14px;padding:10px 12px;margin:6px 0;white-space:pre-wrap;overflow-wrap:anywhere}
[hidden]{display:none!important}
/*VKNEW*/</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main id="vk" data-mwb-skip><!-- (data-mwb-skip: «My view» 639o neither opens nor remembers these folds) -->
  <a class="vk-back" href="/tausch">‹ <span data-i18n="File exchange">Digital backpack</span></a>
  <h2><span class="ic">🔏</span> <span data-i18n="Hidden in the channel">Hidden in the channel</span></h2>
  <div class="ks" id="vk-ch"></div>
  <section id="vk-quick">
    <div class="vk-ks" id="vk-ks"></div>
    <div class="bl vk-pad" id="vk-none" hidden><p class="vk-n" style="margin-top:0" data-i18n="vk-note-none"></p>
      <div class="vk-b"><button type="button" class="sec" id="vk-ex"></button></div></div>
    <div class="vk-w" id="vk-w" hidden><span id="vk-ws" role="status"></span><button type="button" class="sec" id="vk-wx"></button></div>
    <div id="vk-ksm" role="status"></div>
    <div id="vk-loop" role="status"></div>
  </section>
  <div class="ub"><span><span id="vk-ub"></span><small id="vk-st" role="status"></small></span><button type="button" class="bu" id="vk-re"></button></div>
  <div class="bl ms" id="vk-msg"><div id="vk-list"></div><button type="button" class="rw mw" id="vk-more" hidden></button></div>
  <div id="vk-un" role="status"></div>
  <div hidden id="vk-park"><div class="vk-map" id="vk-map"></div></div>
  <div class="bl" id="vk-gp">
  <details class="gr"><summary class="rw"><span class="ic">✍️</span><span data-i18n="Send">Send</span><span class="vl">3</span></summary><div class="bd">
    <details class="it" id="vk-send"><summary class="rw"><span class="ic">✍️</span><span data-i18n="Write a message">Write a message</span></summary><div class="in">
    <label class="vk-f" style="margin-top:8px"><span data-i18n="Visible text">Visible text</span><textarea id="vk-txt" maxlength="800"></textarea></label>
    <div class="vk-f" style="margin-top:8px"><span data-i18n="Hide in it">Hide in it</span></div>
    <div class="vk-b" id="vk-mode"></div>
    <div id="vk-sec" hidden style="margin-top:8px">
      <label class="vk-f"><span data-i18n="Secret text">Secret text</span><textarea id="vk-geh" maxlength="400"></textarea></label>
      <div class="vk-n" id="vk-left" role="status" style="margin:4px 0 8px"></div>
      <label class="vk-f"><span data-i18n="Password">Password</span><input id="vk-pw" type="password" autocomplete="off"></label>
      <label class="vk-x"><input type="checkbox" id="vk-rem"><span data-i18n="Remember in this browser">Remember in this browser</span></label>
      <p class="vk-n" style="margin-top:0" data-i18n="vk-note-pw"></p>
    </div>
    <div id="vk-pl" hidden>
    <div class="vk-b" id="vk-how"></div>
    <div id="vk-qw" hidden style="margin-top:8px"><div><input id="vk-q" type="search" enterkeyhint="search" autocomplete="off"></div></div>
    <div class="vk-map" id="vk-map2" hidden></div>
    <div id="vk-place" role="status" style="margin-top:8px"></div>
    </div>
    <label class="vk-x" style="margin-top:6px"><input type="checkbox" id="vk-wt" checked><span data-i18n="Wait for the answer">Wait for the answer</span></label>
    <div class="vk-b"><button type="button" id="vk-look"></button></div>
    <div class="vk-pre" id="vk-pre" hidden></div>
    <div id="vk-smg" role="status" style="margin-top:8px"></div>
    </div></details>
    <details class="it" id="vk-edit"><summary class="rw"><span class="ic">⚡</span><span data-i18n="Edit the buttons">Edit the buttons</span></summary><div class="in">
    <div id="vk-kl"></div>
    <div class="vk-b"><button type="button" id="vk-kn"></button><button type="button" class="sec" id="vk-io"></button></div>
    <div class="vk-pre" id="vk-kf" hidden>
      <div class="vk-g" style="grid-template-columns:76px 1fr;margin-top:0">
        <label class="vk-f"><span data-i18n="Symbol">Symbol</span><input id="vk-ki" type="text" maxlength="16" autocomplete="off"></label>
        <label class="vk-f"><span data-i18n="Name">Name</span><input id="vk-kname" type="text" maxlength="40" autocomplete="off"></label></div>
      <label class="vk-f"><span data-i18n="Sentence that is sent">Sentence that is sent</span><textarea id="vk-ksz" maxlength="200" style="min-height:60px"></textarea></label>
      <label class="vk-f" style="margin-top:8px"><span data-i18n="For whom (empty = everybody)">For whom (empty = everybody)</span><input id="vk-kto" type="text" maxlength="30" autocomplete="off"></label>
      <label class="vk-x"><input type="checkbox" id="vk-kw"><span data-i18n="Wait for the answer">Wait for the answer</span></label>
      <div class="vk-n" style="margin-top:0" data-i18n="This is sent and belongs into the automation:">This is sent and belongs into the automation:</div>
      <div class="vk-bub" id="vk-kpre"></div>
      <div id="vk-km" role="status"></div>
      <div class="vk-b"><button type="button" id="vk-ks1"></button><button type="button" class="sec" id="vk-kc"></button><button type="button" class="sec" id="vk-kx"></button></div>
    </div>
    <div class="vk-pre" id="vk-iof" hidden>
      <p class="vk-n" style="margin-top:0" data-i18n="vk-note-list"></p>
      <textarea id="vk-iot" autocapitalize="off" autocorrect="off" spellcheck="false"></textarea>
      <div class="vk-b"><button type="button" class="sec" id="vk-ioc"></button><button type="button" id="vk-ioi"></button></div>
      <div id="vk-iom" role="status"></div>
    </div>
    </div></details>
    <details class="it" id="vk-fix"><summary class="rw"><span class="ic">💬</span><span data-i18n="Fixed answers of the iPhones">Fixed answers of the iPhones</span></summary><div class="in">
    <p class="vk-n" data-i18n="vk-note-fix"></p>
    <label class="vk-f" style="margin:8px 0"><span data-i18n="Visible sentence around it">Visible sentence around it</span><input id="vk-fc" type="text" maxlength="200" autocomplete="off"></label>
    <div id="vk-fl"></div>
    <label class="vk-f" style="margin-top:8px"><span data-i18n="New answer">New answer</span><input id="vk-ft" type="text" maxlength="200" autocomplete="off"></label>
    <div class="vk-b"><button type="button" id="vk-fa"></button></div>
    <div id="vk-fm" role="status"></div>
    </div></details>
  </div></details>
  <details class="gr"><summary class="rw"><span class="ic">🔑</span><span data-i18n="Read">Read</span><span class="vl">2</span></summary><div class="bd">
    <details class="it" id="vk-paste"><summary class="rw"><span class="ic">📋</span><span data-i18n="Paste a copied message">Paste a copied message</span></summary><div class="in">
    <textarea id="vk-in" style="margin-top:8px"></textarea>
    <div class="vk-b"><button type="button" id="vk-go"></button></div>
    <div id="vk-out" role="status" style="margin-top:8px"></div>
    <div class="vk-map" id="vk-map3" hidden></div>
    </div></details>
    <a class="rw" href="/tausch/geheim" id="vk-read"><span class="ic">🔑</span><span data-i18n="Read a secret text">Read a secret text</span></a>
  </div></details>
  <details class="gr"><summary class="rw"><span class="ic">⚙️</span><span data-i18n="Set up">Set up</span><span class="vl">2</span></summary><div class="bd">
    <details class="it vk-gd" id="vk-guide"><summary class="rw"><span class="ic">📱</span><span data-i18n="Set up on the iPhone">Set up on the iPhone</span></summary><div class="in">
    <p class="vk-n" data-i18n="vk-g-intro"></p>
    <div id="vk-gl" style="margin-top:8px"></div>
    <div id="vk-gm" role="status"></div>
    <p class="vk-warn" data-i18n="vk-g-lock"></p>
    </div></details>
    <details class="it" id="vk-set"><summary class="rw"><span class="ic">⚙️</span><span data-i18n="Channel and secret numbers">Channel and secret numbers</span></summary><div class="in">
    <div class="vk-g">
      <label class="vk-f"><span data-i18n="Server">Server</span><input id="vk-srv" type="url" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="https://ntfy-me.com"></label>
      <label class="vk-f"><span data-i18n="Channel">Channel</span><input id="vk-top" type="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"></label>
      <label class="vk-f"><span data-i18n="Secret number latitude">Secret number latitude</span><input id="vk-a" type="text" inputmode="decimal" autocomplete="off"></label>
      <label class="vk-f"><span data-i18n="Secret number longitude">Secret number longitude</span><input id="vk-b" type="text" inputmode="decimal" autocomplete="off"></label>
    </div>
    <div class="vk-b"><button type="button" id="vk-save"></button><button type="button" class="sec" id="vk-del"></button></div>
    <div id="vk-smsg" role="status"></div>
    <p class="vk-n" data-i18n="vk-note-store"></p>
    <p class="vk-n" data-i18n="vk-note-weak"></p>
    </div></details>
  </div></details>
  </div>
</main>
<script>
/*COMMON*/
/*VKSECRET*/
/*VKCORE*/
Object.assign(I18N.de, /*VKDE*/{});
Object.assign(I18N.en || (I18N.en = {}), /*VKEN*/{});
(async () => {
  await initAppearance();
  const KEY = "versteck-kanal";                              // NEVER «mw-…»: those go to the Pi and to the other devices (see the head of the part)
  const id = s => document.getElementById(s), K = window.KQ, BOX = [[4.5, 45.0], [11.5, 48.6]];
  const set = (n, s) => { id(n).textContent = s; };
  const say = (n, s, bad) => { const e = id(n); e.textContent = s || ""; e.className = !s ? "" : bad ? "vk-bad" : "vk-ok"; };
  const fmt = p => p.la.toFixed(4) + ", " + p.lo.toFixed(4);
  document.title = "MoveEye – " + t("Hidden in the channel");
  set("vk-save", t("Save")); set("vk-del", "🗑 " + t("Delete from this browser")); set("vk-re", t("Refresh"));
  set("vk-go", "🔎 " + t("Read")); set("vk-look", "👁 " + t("Preview")); id("vk-txt").value = t("All good here, see you later!");
  id("vk-q").placeholder = t("Search a place …");
  set("vk-ex", "✨ " + t("Insert examples")); set("vk-wx", t("Stop waiting")); set("vk-kn", "＋ " + t("New button")); set("vk-io", "⇅ " + t("List as text"));
  set("vk-ks1", t("Save")); set("vk-kc", "📋 " + t("Copy")); set("vk-kx", t("Cancel")); set("vk-ioc", "📋 " + t("Copy")); set("vk-ioi", t("Take over this list")); set("vk-fa", "＋ " + t("Add"));
  async function copy(tx, btn) {                               // (over http there is no clipboard function: the old way)
    let ok = false; try { if (navigator.clipboard && window.isSecureContext) { await navigator.clipboard.writeText(tx); ok = true; } } catch (e) {}
    if (!ok) { const a = el("textarea"); a.value = tx; a.readOnly = true; a.style.cssText = "position:fixed;left:-9999px;top:0"; document.body.append(a); a.select(); a.setSelectionRange(0, tx.length);
      try { ok = document.execCommand("copy"); } catch (e) {} a.remove(); }
    if (!btn.dataset.t) btn.dataset.t = btn.textContent; btn.textContent = ok ? "✓" : "✗ " + t("Not copied"); setTimeout(() => { btn.textContent = btn.dataset.t; delete btn.dataset.t; }, 1500);
  }
  const btn = (cls, tx, title, fn) => { const b = el("button", cls, tx); b.type = "button"; if (title) { b.title = title; b.setAttribute("aria-label", title); } b.onclick = () => fn(b); return b; };
  // a second tap within 4 s really does it
  const twice = (b, fn) => { if (b.dataset.sure) return fn(); const o = b.textContent; b.dataset.sure = "1"; b.textContent = t("Really?"); setTimeout(() => { delete b.dataset.sure; b.textContent = o; }, 4000); };

  // ---- the settings: only in this browser ----
  let S = {};
  const load = () => { try { S = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { S = {}; } };
  const ready = () => !!(S.server && S.topic), A = () => VK.num(S.a), B = () => VK.num(S.b);
  const fill = () => { id("vk-srv").value = S.server || "https://ntfy-me.com"; id("vk-top").value = S.topic || ""; id("vk-a").value = S.a || ""; id("vk-b").value = S.b || ""; };
  load(); fill();
  // a section in its group: opened from elsewhere on the page
  const openIt = n => { const d = id(n); document.querySelectorAll("#vk-gp .it").forEach(x => { x.open = x === d; }); d.closest(".gr").open = true; d.scrollIntoView({block: "nearest"}); };
  // buttons and fixed answers: their own entry, only in this browser as well
  const KEY2 = "versteck-knoepfe", KEY3 = "versteck-passwort";
  let D = VK.clean({}), PW = "";
  const loadD = () => { try { D = VK.clean(JSON.parse(localStorage.getItem(KEY2) || "{}")) || VK.clean({}); PW = localStorage.getItem(KEY3) || ""; } catch (e) {} };
  const keepD = () => { let ok = true; try { localStorage.setItem(KEY2, JSON.stringify(D)); } catch (e) { ok = false; } quick(); edit(); fixed(); return ok; };
  loadD();
  id("vk-save").onclick = () => {
    let sv = id("vk-srv").value.trim().replace(/\/+$/, ""), tp = id("vk-top").value.trim();
    const first = !ready();
    const m = /^(https:\/\/[^/\s]+)\/([A-Za-z0-9_-]+)\/?$/.exec(tp) || /^(https:\/\/[^/\s]+)\/([A-Za-z0-9_-]+)$/.exec(sv);   // the whole address of the channel in one field
    if (m) { sv = m[1]; tp = m[2]; }
    if (sv && !/^[a-z]+:\/\//i.test(sv)) sv = "https://" + sv;
    if (!/^https:\/\/[A-Za-z0-9.-]+(:\d{1,5})?$/.test(sv)) return say("vk-smsg", t("The server needs an address with https."), true);
    if (!/^[A-Za-z0-9_-]{1,64}$/.test(tp)) return say("vk-smsg", t("The name of the channel is not valid."), true);
    const a = id("vk-a").value.trim(), b = id("vk-b").value.trim();
    if ((a || b) && !(isFinite(VK.num(a)) && isFinite(VK.num(b)))) return say("vk-smsg", t("Both secret numbers are needed, for example 3.1234."), true);
    S = {server: sv, topic: tp, a, b}; WAY = ""; MSG = []; NEWEST = MO = null; stopWait(); closePre(); quick();
    let kept = true; try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { kept = false; }
    fill(); say("vk-smsg", kept ? "✓ " + t("Saved in this browser") : t("This browser saves nothing - it works until you close the page."), !kept);
    if (kept) id("vk-set").open = false; if (first) scrollTo(0, 0); refresh("mein");
  };
  id("vk-del").onclick = () => { try { [KEY, KEY3].forEach(k => localStorage.removeItem(k)); } catch (e) {} S = {}; PW = ""; id("vk-pw").value = ""; id("vk-rem").checked = false; stopWait(); WAY = ""; MSG = []; TURN.mein++; LOAD.delete("mein"); STAT.mein = ""; NEWEST = MO = null; keepHid("mein", () => []); closePre(); fill(); quick(); paint(); say("vk-out", ""); id("vk-map3").hidden = true;
    say("vk-smsg", "✓ " + t("Deleted from this browser")); if (D.k.length || Object.keys(D.a).length) id("vk-smsg").append(el("br"), btn("sec", "🗑 " + t("Also delete the buttons and answers"), "",
      () => { try { localStorage.removeItem(KEY2); } catch (e) {} D = VK.clean({}); quick(); edit(); fixed(); say("vk-smsg", "✓ " + t("Deleted from this browser")); }));
    };

  // ---- the way to the server: directly from this browser, otherwise MoveEye fetches it ----
  const FIRST = 3, OWN = new Set(), OPEN = {}; let WAY = "", MSG = [], NEW = new Set();
  async function direct(path, opt) {
    const c = new AbortController(), tm = setTimeout(() => c.abort(), 12000);
    try { const r = await fetch(S.server + "/" + S.topic + path, Object.assign({cache: "no-store", credentials: "omit", referrerPolicy: "no-referrer", redirect: "error", signal: c.signal}, opt || {}));
      return {ok: r.ok, status: r.status, text: await r.text()}; } finally { clearTimeout(tm); }
  }
  const viaPi = d => post("/api/versteck", Object.assign({server: S.server, topic: S.topic, lang: LANG}, d));
  function parse(raw) {
    const out = [];
    raw.split("\n").forEach(l => { let m; try { m = JSON.parse(l); } catch (e) { return; } if (!m || m.event !== "message") return;
      out.push({id: String(m.id || ""), time: +m.time || 0, title: String(m.title || "").slice(0, 300), message: String(m.message || "").slice(0, 5000)}); });
    return out.sort((x, y) => y.time - x.time).slice(0, 300);
  }
  async function poll(since) {                                 // -> {list} or {error}; since = only from this second on
    if (WAY !== "pi") {
      let r = null; try { r = await direct("/json?poll=1&since=" + (since || "all")); } catch (e) {}
      if (r) { if (!r.ok) return {error: t("The server refused it.") + " (" + r.status + ")"}; WAY = "direct"; return {list: parse(r.text)}; }
    }
    const j = await viaPi(since ? {action: "poll", since} : {action: "poll"});
    if (!j.ok) { WAY = ""; return {error: j.error === "connection" ? t("No connection") : j.error || t("The server cannot be reached.")}; }
    WAY = "pi"; return {list: j.messages || []};
  }
  // ---- which channel: the own one, or one of the four push topics (MoveEye fetches those: this browser never learns their names) ----
  const CHS = [["mein", "🔏", t("My channel")]].concat(/*VKCH*/[].map(([k, ic, n]) => [k, ic, n[LANG] || n.en]));
  const LIST = {}, TURN = {}, STAT = {}, LOAD = new Set(); let CH = "mein", ALL = false;
  const msgs = c => c === "mein" ? MSG : LIST[c] || [];
  const now = () => new Date().toLocaleTimeString("de-CH", {hour: "2-digit", minute: "2-digit"});
  const state = () => { STAT.mein = now() + " · " + (WAY === "pi" ? t("fetched by MoveEye") : t("directly from the server")); headline(); };
  CHS.forEach(([k, ic, n]) => { const b = el("button"); b.type = "button"; b.dataset.k = k; b.append(el("span", "", ic), n); b.onclick = () => pick(k); id("vk-ch").append(b); });
  function pick(c) {
    if (c !== CH) { CH = c; ALL = false; noUndo(); }
    document.querySelectorAll("#vk-ch button").forEach(b => b.setAttribute("aria-pressed", b.dataset.k === c ? "true" : "false"));
    id("vk-quick").hidden = id("vk-gp").hidden = c !== "mein"; paint();
    if (c !== "mein" && !LOAD.has(c)) refresh(c);
  }
  function headline() {                                            // the line above the messages
    const c = CHS.find(x => x[0] === CH), n = seen(CH).length, has = CH === "mein" ? ready() && STAT.mein : LIST[CH];
    set("vk-ub", t("Messages") + ": " + c[2] + (has ? " (" + n + ")" : "")); id("vk-re").disabled = LOAD.has(CH);
    set("vk-st", LOAD.has(CH) ? "… " + t("Loading") : STAT[CH] || "");
  }
  async function refresh(c) {                                 // (every channel has its own turn: switching in between loses nothing)
    if (c === "mein" && !ready()) { STAT.mein = ""; paint(); return; }
    const n = TURN[c] = (TURN[c] || 0) + 1; LOAD.add(c); headline();
    let r; if (c === "mein") r = await poll(); else { const j = await post("/api/versteck", {action: "topic", k: c, lang: LANG});
      r = j.ok ? {list: j.messages || []} : {error: (j.error === "connection" ? t("No connection") : j.error || t("The server cannot be reached.")) + (j.status ? " (" + j.status + ")" : "")}; }
    if (n !== TURN[c]) return; LOAD.delete(c);
    if (r.error) { STAT[c] = "⚠ " + r.error; if (c === CH) paint(); return; }
    prune(c, r.list); if (c === "mein") { MSG = r.list; newest(); state(); } else { LIST[c] = r.list; STAT[c] = now() + " · " + t("fetched by MoveEye"); }
    if (c === CH) paint();
  }
  id("vk-re").onclick = () => refresh(CH);
  id("vk-more").onclick = () => { ALL = !ALL; paint(); if (!ALL) id("vk-ub").scrollIntoView({block: "nearest"}); };

  // ---- hide single messages: only here in MoveEye and only in this browser (their ids; nothing is sent to the server) ----
  const KEY4 = "versteck-ausgeblendet", WEEK = 7 * 86400; let HID = {}, UT = 0;   // {channel: [[id, hidden at (s)], …]}
  const loadHid = () => { try { const x = JSON.parse(localStorage.getItem(KEY4) || "{}"); HID = {}; CHS.forEach(([k]) => { if (x && Array.isArray(x[k])) HID[k] = x[k].filter(e => Array.isArray(e) && typeof e[0] === "string" && isFinite(e[1])); }); } catch (e) {} };
  function keepHid(c, fn) { loadHid(); HID[c] = fn(HID[c] || []).slice(-300); try { localStorage.setItem(KEY4, JSON.stringify(HID)); } catch (e) {} }
  const seen = c => { const h = new Set((HID[c] || []).map(e => e[0])); return msgs(c).filter(m => !h.has(m.id)); };
  function prune(c, list) {                                   // what the server no longer has is forgotten after a week
    const there = new Set(list.map(m => m.id)), old = Date.now() / 1000 - WEEK, h = HID[c] || [];
    if (h.some(e => !there.has(e[0]) && e[1] < old)) keepHid(c, l => l.filter(e => there.has(e[0]) || e[1] >= old));
  }
  function noUndo() { clearTimeout(UT); id("vk-un").textContent = ""; }
  function hideMsg(m) {
    const c = CH; keepHid(c, l => l.filter(e => e[0] !== m.id).concat([[m.id, Math.round(Date.now() / 1000)]])); paint(); noUndo();
    const b = el("div", "bl"), r = el("div", "rw", t("Message hidden")); b.append(r); id("vk-un").append(b);
    r.append(btn("bu", t("Undo"), "", () => { noUndo(); keepHid(c, l => l.filter(e => e[0] !== m.id)); paint(); }));
    UT = setTimeout(noUndo, 6000);
  }
  loadHid();

  // ---- send (one way for buttons and free text), then wait for the answer ----
  let BUSY = false, W = null;
  const same = m => VKS.strip(m.message) === VKS.strip(W.text);
  const refused = n => t("Not sent:") + " " + (n === 429 ? t("The server takes no more messages for now (daily limit). Alarms of MoveEye count too.") : n === 401 || n === 403 ? t("This channel is only for reading.") : t("The server refused it.")) + " (" + n + ")";
  async function deliver(tx, wait, out) {                       // never sends twice; -> true when it surely arrived
    if (BUSY) return false; BUSY = true; NEW = new Set(); stopWait(); say(out, "… " + t("Sending"));
    try {
      const q0 = await poll(); if (q0.error) { say(out, t("Not sent:") + " " + q0.error, true); return false; }   // what is there before
      const old = new Set(q0.list.map(m => m.id)); let ok = false, why = "", me = {};
      const there = l => l.find(m => !old.has(m.id) && VKS.strip(m.message) === VKS.strip(tx));
      for (const way of WAY === "direct" ? ["direct", "pi"] : ["pi", "direct"]) {   // 5.22.1: the other way too - only when it is surely not there yet
        let w = "", sure = false; me = {};
        if (way === "direct") { try { const r = await direct("", {method: "POST", body: tx}); ok = r.ok; if (!ok) { w = refused(r.status); sure = true; } else try { me = JSON.parse(r.text) || {}; } catch (e) {} } catch (e) {} }
        else { me = await viaPi({action: "send", text: tx}) || {}; ok = !!me.ok; if (!ok && me.status) { w = refused(me.status); sure = true; } else if (!ok && me.sure) { w = t("Not sent:") + " " + me.error; sure = true; } }
        if (ok) break;
        if (!sure) {                                             // no answer: look at the channel itself
          await new Promise(f => setTimeout(f, 2500));
          const q = await poll(), m = q.list && there(q.list);
          if (m) { ok = true; me = m; break; }
          if (!q.list) { why = ""; break; }                      // cannot look: never send it a second time
          w = t("Not sent:") + " " + t("It is not in the channel. You can send it again.");
        }
        why = why && way === "direct" && !/\(\d+\)$/.test(w) ? why : w;   // (the reason with a number says more)
      }
      if (me.id) OWN.add(String(me.id));
      if (ok) say(out, "✓ " + t("Sent")); else say(out, why || t("Not sure if it arrived - look at the messages before you send again."), true);
      if (ok && wait) startWait(tx, me); else refresh("mein");
      return ok;
    } finally { BUSY = false; }
  }
  // about 2 minutes, every 5 seconds, only while the page is visible; then it stops for good
  const WAITS = 120, EVERY = 5;
  function startWait(text, me) {
    W = {text, id: String(me.id || ""), time: +me.time || 0, end: Date.now() + WAITS * 1000, last: 0, on: false, old: new Set(MSG.map(m => m.id))};
    id("vk-w").hidden = false; id("vk-wx").hidden = false; W.tm = setInterval(tick, 1000); tick();
  }
  function stopWait(tx) { if (W) clearInterval(W.tm); W = null; id("vk-wx").hidden = true; id("vk-w").hidden = !tx; set("vk-ws", tx || ""); }
  async function tick() {
    const w = W; if (!w || w.on || document.hidden) return;
    const left = Math.max(0, Math.round((w.end - Date.now()) / 1000));
    if (Date.now() - w.last >= EVERY * 1000) {
      w.on = true; w.last = Date.now(); const r = await poll(w.time ? Math.max(1, w.time - 5) : 0); w.on = false; if (w !== W) return;
      if (r.list) {
        if (!w.id) { const m = r.list.find(m => !w.old.has(m.id) && same(m)); if (m) { w.id = m.id; w.time = m.time; OWN.add(m.id); } }
        const have = new Set(MSG.map(m => m.id)), add = r.list.filter(m => !have.has(m.id));
        add.forEach(m => { if (!OWN.has(m.id) && !w.old.has(m.id) && m.time >= w.time) NEW.add(m.id); });
        if (add.length) { MSG = add.concat(MSG).sort((x, y) => y.time - x.time).slice(0, 300); newest(); state(); if (CH === "mein") paint(); }
      }
      if (!left) return stopWait(NEW.size ? "✓ " + t("New answers: {n}").replace("{n}", NEW.size) : t("No answer came within 2 minutes."));
    }
    set("vk-ws", (NEW.size ? "✓ " + t("New answers: {n}").replace("{n}", NEW.size) + " · " : "") + "⏳ " + t("waiting for the answer …") + " " + Math.floor(left / 60) + ":" + String(left % 60).padStart(2, "0"));
  }
  id("vk-wx").onclick = () => stopWait(); document.addEventListener("visibilitychange", tick);

  // ---- the buttons: one tap sends at once ----
  function quick() {
    const B0 = id("vk-ks"); B0.textContent = ""; id("vk-none").hidden = D.k.length > 0 || !ready();
    D.k.forEach(b => { const x = el("button", "vk-k"), s = el("span", "", b.i + " " + b.n); x.type = "button"; x.append(s); if (b.to) s.append(el("small", "", "→ " + b.to)); x.onclick = () => press(b); B0.append(x); });
    warn();
  }
  async function press(b) {
    if (id("vk-ks").classList.contains("off")) return;
    if (!ready()) { openIt("vk-set"); return say("vk-ksm", t("Enter the channel first."), true); }
    const lock = on => { id("vk-ks").classList.toggle("off", on); id("vk-ks").querySelectorAll("button").forEach(x => { x.disabled = on; }); };
    lock(true); const t0 = Date.now(); try { await deliver(VK.sentence(b), b.w, "vk-ksm"); } finally { setTimeout(() => lock(false), Math.max(0, 2000 - (Date.now() - t0))); }
  }
  const TXT = {both: "“{a}” is also part of “{b}” - an iPhone could react to both.", fixed: "The fixed answer “{b}” contains the sentence “{a}” - that could set it off again and again.",
    answer: "An answer in the channel contains “{a}” - that could set it off again and again. Change the sentence of the answer."};
  function warn() {
    const o = id("vk-loop"); o.textContent = "";
    VK.loops(D, MSG, OWN).slice(0, 3).forEach(([k, a, b]) => o.append(el("div", "vk-warn", "⚠ " + t(TXT[k]).replace(/\{([ab])\}/g, (m, x) => x === "a" ? a : b))));
  }
  id("vk-ex").onclick = () => { D.k = [["📍", "Where are you?", "Where are you right now?", true], ["🔋", "Battery level", "How full is your battery?", true], ["🔔", "Ring", "Please get in touch.", false], ["🔦", "Torch", "It is pretty dark here.", false]]
    .map(([i, n, s, w]) => ({i, n: t(n), s: t(s), to: "", w})); keepD(); };

  // ---- edit the buttons ----
  let AT = -1;
  const form = () => ({i: id("vk-ki").value.trim() || "💬", n: id("vk-kname").value.trim(), s: id("vk-ksz").value.trim(), to: id("vk-kto").value.trim(), w: id("vk-kw").checked});
  const show = () => { set("vk-kpre", VK.sentence(form()) || "…"); };
  ["vk-ksz", "vk-kto"].forEach(n => { id(n).oninput = show; });
  function openForm(n) {
    const b = D.k[n] || {i: "💬", n: "", s: "", to: "", w: true}; AT = D.k[n] ? n : -1; id("vk-iof").hidden = true;
    id("vk-ki").value = b.i; id("vk-kname").value = b.n; id("vk-ksz").value = b.s; id("vk-kto").value = b.to; id("vk-kw").checked = b.w; show(); say("vk-km", ""); id("vk-kf").hidden = false; id("vk-kf").scrollIntoView({block: "nearest", behavior: "smooth"});
  }
  function edit() {
    const o = id("vk-kl"); o.textContent = "";
    D.k.forEach((b, n) => { const r = el("div", "vk-r"), up = btn("sec", "↑", t("Up"), () => { D.k.splice(n - 1, 0, D.k.splice(n, 1)[0]); id("vk-kf").hidden = true; keepD(); }); up.disabled = !n;
      r.append(el("span", "", b.i + " " + b.n), up, btn("sec", "✏️", t("Edit"), () => openForm(n)), btn("sec", "🗑", t("Delete"), x => twice(x, () => { D.k.splice(n, 1); id("vk-kf").hidden = true; keepD(); }))); o.append(r); });
    id("vk-kn").disabled = D.k.length >= 24;
  }
  id("vk-kn").onclick = () => openForm(-1); id("vk-kx").onclick = () => { id("vk-kf").hidden = true; }; id("vk-kc").onclick = () => copy(VK.sentence(form()), id("vk-kc"));
  id("vk-ks1").onclick = () => {
    const b = VK.clean({k: [form()]}).k[0]; if (!b || !VK.sentence(b)) return say("vk-km", t("Write a normal sentence."), true);
    if (AT < 0) D.k.push(b); else D.k[AT] = b; const ok = keepD(); id("vk-kf").hidden = true; say("vk-ksm", ok ? "✓ " + t("Saved in this browser") : t("This browser saves nothing - it works until you close the page."), !ok);
  };
  id("vk-io").onclick = () => { id("vk-kf").hidden = true; const o = id("vk-iof"); o.hidden = !o.hidden; id("vk-iot").value = JSON.stringify(D); say("vk-iom", ""); };
  id("vk-ioc").onclick = () => copy(id("vk-iot").value, id("vk-ioc"));
  id("vk-ioi").onclick = () => { let x = null; try { x = VK.clean(JSON.parse(id("vk-iot").value)); } catch (e) {}
    if (!x || (!x.k.length && !Object.keys(x.a).length)) return say("vk-iom", t("This is not a list of buttons."), true);
    const go = () => { D = x; const ok = keepD(); id("vk-fc").value = D.c || t("All good here, see you later!"); say("vk-iom", ok ? "✓ " + t("Saved in this browser") : t("This browser saves nothing - it works until you close the page."), !ok); };
    if (D.k.length || Object.keys(D.a).length) { say("vk-iom", t("This replaces your buttons and answers here.")); twice(id("vk-ioi"), go); } else go(); };

  // ---- fixed answers 101 … 199 ----
  const carrier = () => D.c || t("All good here, see you later!");
  id("vk-fc").value = carrier(); id("vk-fc").onchange = () => { D.c = VKS.strip(id("vk-fc").value).trim(); keepD(); };
  function fixed() {
    const o = id("vk-fl"); o.textContent = "";
    Object.keys(D.a).forEach(n => { const r = el("div", "vk-r"), h = VK.short(carrier(), +n), c = btn("sec", "📋", t("Copy the sentence for the iPhone"), x => copy(h.text, x)); c.disabled = !h.text;
      r.append(el("b", "", n), el("span", "", D.a[n]), c, btn("sec", "🗑", t("Delete"), x => twice(x, () => { delete D.a[n]; keepD(); paint(); }))); o.append(r); });
  }
  id("vk-fa").onclick = () => { const v = VKS.strip(id("vk-ft").value).trim(); let n = 101; while (D.a[n]) n++; if (!v || n > 199) return say("vk-fm", t("The text is empty or too long."), true);
    D.a[n] = v; id("vk-ft").value = ""; say("vk-fm", ""); keepD(); paint(); };

  // ---- set up on the iPhone ----
  [["⚙️", "The automation", ["vk-g-a1", "vk-g-a2", "vk-g-a3"], []],
   ["📍", "Answer with the place", ["vk-g-p1", "vk-g-p2", "vk-g-p3", "vk-g-p4", "vk-g-p5", "vk-g-end"], [["Copy the table of digits", VK.digits]]],
   ["🔋", "Answer with the battery level", ["vk-g-b1", "vk-g-b2", "vk-g-b3", "vk-g-end"], [["Copy the battery table", VK.battery]]],
   ["💬", "Answer with a fixed text", ["vk-g-f1", "vk-g-f2", "vk-g-end"], []],
   ["🏠", "Ring, torch, switch things at home", ["vk-g-h1", "vk-g-h2", "vk-g-h3", "vk-g-h4"], []]].forEach(([ic, h, steps, cp]) => {
    const d = el("details"), q = el("summary", "", ic + " " + t(h)), l = el("ol"); steps.forEach(k => l.append(el("li", "", t(k)))); d.append(q, l);
    cp.forEach(([n, f]) => { const w = el("div", "vk-b"); w.style.marginBottom = "12px"; w.append(btn("sec", "📋 " + t(n), "", x => copy(f(), x))); d.append(w); }); id("vk-gl").append(d); });

  // ---- maps: the offline map of MoveEye ----
  const MAPS = {}, MAPEL = id("vk-map");                      // (one map for the list: it moves under the message that is open)
  function mapIn(box) {                                         // -> Promise of the map, or null without the offline map
    box = box === "vk-map" ? MAPEL : id(box); box.hidden = false;
    if (!K || !K.on) { if (!box.childNodes.length) { box.style.cssText = "height:auto;min-height:0;padding:12px"; box.textContent = "🗺 " + kqT("The offline map is not installed.") + " " + kqT("Install it under Settings → Location."); } return null; }
    if (!MAPS[box.id]) { const c = el("div"); box.appendChild(c); box.appendChild(K.at(el("div")));
      MAPS[box.id] = K.make(c, {center: [8.23, 46.8], zoom: 6.5, minZoom: 5, maxZoom: 19, maxBounds: BOX}).then(m => { m.addControl(new maplibregl.NavigationControl({showCompass: false}), "top-right"); return m; });
      MAPS[box.id].catch(() => { delete MAPS[box.id]; box.style.cssText = "height:auto;min-height:0;padding:12px"; box.textContent = kqT("Offline map not readable"); }); }
    return MAPS[box.id];
  }
  const inBox = p => p.lo > BOX[0][0] && p.lo < BOX[1][0] && p.la > BOX[0][1] && p.la < BOX[1][1];
  async function mark(box, p, zoom) {
    const w = mapIn(box); if (!w) return; let m; try { m = await w; } catch (e) { return; }
    m.resize(); if (!m.__vk) m.__vk = new maplibregl.Marker({color: "#f0571a"});
    m.__vk.setLngLat([p.lo, p.la]).addTo(m); m.jumpTo({center: [p.lo, p.la], zoom: zoom || 14});
  }
  // one read result as a line: the place with its map button, or why not
  function line(r, box, open) {
    if (r.none) return null;
    const d = el("div", "vk-p");
    if (r.err) { d.className = "vk-bad"; d.textContent = "🔏 " + (r.err === "incomplete" ? t("Hidden signs incomplete: {n} of 48.").replace("{n}", r.n) : r.err === "secret" ? t("A place is hidden here - enter the two secret numbers.")
      : r.err === "range" ? t("The secret numbers do not fit.") : t("The hidden signs do not fit together.")); return d; }
    if (r.n !== undefined) { d.append(el("b", "", r.n <= 100 ? "🔋 " + r.n + " %" : r.n < 200 && D.a[r.n] ? "💬 " + D.a[r.n] : "❔ " + t("unknown") + " (" + r.n + ")")); return d; }
    d.append("📍", el("b", "", fmt(r)));
    if (!inBox(r)) { d.append(el("small", "", t("outside the map of Switzerland"))); return d; }
    const b = el("button", "sec", "🗺 " + t("On the map")); b.type = "button";
    b.onclick = () => { mark(box, r); id(box).scrollIntoView({block: "nearest", behavior: "smooth"}); }; d.append(b); if (open) mark(box, r);
    return d;
  }
  const when = s => { const d = new Date(s * 1000); return s ? d.toLocaleDateString("de-CH", {day: "2-digit", month: "2-digit"}) + " " + d.toLocaleTimeString("de-CH", {hour: "2-digit", minute: "2-digit"}) : ""; };
  // a secret text: the password is asked for right there; what was opened stays open until the page is closed
  function secretLine(tx, key) {
    const f = VKS.find(tx); if (f.none) return null; const d = el("div");
    if (f.err) { d.className = "vk-bad"; d.textContent = "🔐 " + t("The secret text is incomplete - copy the whole message."); return d; }
    if (OPEN[key] !== undefined) { d.append(el("div", "vk-bub", "🔓 " + OPEN[key])); return d; }
    const p = el("div", "vk-p"), i = el("input"), m = el("div"), go = btn("sec", "🔓 " + t("Read"), "", async () => {
      if (!i.value) { i.hidden = false; i.focus(); m.className = "vk-bad"; m.textContent = t("Enter the password."); return; }
      go.disabled = true; m.className = ""; m.textContent = "… " + t("Reading …"); const x = await VKS.unseal(i.value, f.data); go.disabled = false;
      if (x === null) { i.hidden = false; m.className = "vk-bad"; m.textContent = t("Wrong password, or the message was changed."); return; }
      PW = i.value; OPEN[key] = x; d.replaceWith(secretLine(tx, key)); });
    i.type = "password"; i.autocomplete = "off"; i.placeholder = t("Password"); i.setAttribute("aria-label", t("Password")); i.value = PW; i.hidden = !!PW; i.style.flex = "1 1 150px"; i.style.width = "auto";
    p.append(el("b", "", "🔐 " + t("Secret text")), i, go); d.append(p, m); return d;
  }
  let MO = null, NEWEST = null, MAPFOR = null;                // the message with the open map (only one); the newest place opens by itself
  const placeOf = m => { const r = VK.read(m.message, A(), B()); return r.la !== undefined && inBox(r) ? r : null; };
  function newest() { const m = seen("mein").find(placeOf); if (m && m.id !== NEWEST) MO = NEWEST = m.id; }
  function row(m, mine) {
    const w = el("div", "nw"), r = el("div", "rw"), x = el("div", "tx"), k = el("div", "kk"), s = el("small", "", when(m.time)); w.dataset.id = m.id;
    if (mine && NEW.has(m.id)) { w.classList.add("vk-new"); s.append(el("span", "vk-tag", t("new"))); }
    const v = mine ? VK.read(m.message, A(), B()) : {none: true}, p = mine ? placeOf(m) : null; let big = m.title || m.message, sub = m.title ? [m.message] : [], bad = null;
    const vis = VKS.strip(m.message);                          // (read already: without the signs, they would break the line inside a word)
    if (v.err) bad = line(v);
    else if (v.la !== undefined) { big = "📍 " + t("Place found"); sub = [fmt(v) + (p ? "" : " · " + t("outside the map of Switzerland")), m.title, vis]; }
    else if (v.n !== undefined) { big = v.n <= 100 ? "🔋 " + t("Battery") + " " + v.n + " %" : v.n < 200 && D.a[v.n] ? "💬 " + D.a[v.n] : "❔ " + t("unknown") + " (" + v.n + ")"; sub = [m.title, vis]; }
    x.append(s, el("div", "vk-t", big)); sub.filter(Boolean).forEach(y => x.append(el("small", "vk-t", y))); if (bad) x.append(bad); r.append(x, k); w.append(r);
    if (p) k.append(btn("bu", MO === m.id ? t("Close map") : t("Map"), "", () => { MO = MO === m.id ? null : m.id; paint(); if (MO) MAPEL.scrollIntoView({block: "nearest", behavior: "smooth"}); }));
    if (m.id) k.append(btn("bu", t("Hide message"), "", () => hideMsg(m)));
    const q = mine && secretLine(m.message, m.id); if (q) { const z = el("div", "vk-sq"); z.append(q); w.append(z); }
    if (p && MO === m.id) { const z = el("div", "kt"); z.append(MAPEL); w.append(z); if (MAPFOR !== m.id + fmt(p)) { MAPFOR = m.id + fmt(p); mark("vk-map", p); } }
    return w;
  }
  function paint() {
    const L = id("vk-list"), mine = CH === "mein", a = seen(CH); id("vk-park").append(MAPEL); L.textContent = "";
    (ALL ? a : a.slice(0, FIRST)).forEach(m => L.append(row(m, mine)));
    if (mine && !ready()) { const r = el("div", "rw", t("Enter the channel first.")); r.append(btn("bu", t("Set up"), "", () => openIt("vk-set"))); L.append(r); }
    else if (!a.length) L.append(el("div", "rw vk-no", LOAD.has(CH) || (mine && !STAT.mein) ? "… " + t("Loading") : (STAT[CH] || "").startsWith("⚠") ? STAT[CH] : t("No messages")));
    id("vk-more").hidden = a.length <= FIRST; set("vk-more", ALL ? t("Show less") : t("Show more")); headline(); warn();
  }

  // ---- a copied message ----
  id("vk-in").oninput = () => { delete OPEN.paste; };
  id("vk-go").onclick = () => { const r = VK.read(id("vk-in").value, A(), B()), o = id("vk-out"); o.className = ""; o.textContent = ""; id("vk-map3").hidden = true;
    const l = line(r, "vk-map3", r.la !== undefined && inBox(r)); const q = secretLine(id("vk-in").value, "paste"); if (q) o.append(q);
    if (l) o.append(l); else if (!q) say("vk-out", t("Nothing hidden found."), true);
    if (r.err === "secret") { const n = id("vk-set"); n.closest(".gr").open = true; } };

  // ---- write a message: nothing, a place or a secret text in it; always with a preview ----
  let P = null, HOW = "", OUT = "", MODE = "none", PT = 0;
  [["none", "∅ " + t("Nothing")], ["place", "📍 " + t("Place")], ["secret", "🔐 " + t("Secret text")]].forEach(([k, n]) => { const b = btn("sec", n, "", () => mode(k)); b.dataset.v = k; id("vk-mode").append(b); });
  function mode(k) { MODE = k; closePre(); say("vk-smg", ""); id("vk-pl").hidden = k !== "place"; id("vk-sec").hidden = k !== "secret"; left();
    document.querySelectorAll("#vk-mode button").forEach(b => { b.classList.toggle("on", b.dataset.v === k); b.setAttribute("aria-pressed", b.dataset.v === k ? "true" : "false"); }); }
  const over = () => VKS.room(id("vk-txt").value) - VKS.bytes(id("vk-geh").value.trim()).length;
  function left() { const n = over(), e = id("vk-left"); e.style.color = n < 0 ? "var(--red)" : ""; e.textContent = n < 0 ? t("{n} characters too many").replace("{n}", -n) : t("fits about {n} characters").replace("{n}", n); }
  id("vk-geh").oninput = () => { closePre(); left(); };
  id("vk-pw").value = PW; id("vk-rem").checked = !!PW;
  const keepPw = () => { try { if (id("vk-rem").checked && id("vk-pw").value) localStorage.setItem(KEY3, id("vk-pw").value); else localStorage.removeItem(KEY3); } catch (e) {} };
  id("vk-pw").oninput = () => { closePre(); PW = id("vk-pw").value; }; id("vk-pw").onchange = id("vk-rem").onchange = keepPw;
  function closePre() { PT++; OUT = ""; id("vk-pre").hidden = true; id("vk-pre").textContent = ""; }
  function place(p, how) { P = p; closePre(); say("vk-place", "📍 " + fmt(p) + (how ? " · " + how : "")); }
  const HOWS = [["map", "🗺 " + t("Tap on the map")], ["dev", "📡 " + t("Location of MoveEye")]];
  if (window.isSecureContext && navigator.geolocation) HOWS.push(["me", "📱 " + t("My position")]);
  HOWS.forEach(([k, n]) => { const b = el("button", "sec", n); b.type = "button"; b.dataset.v = k; b.onclick = () => how(k); id("vk-how").append(b); });
  async function how(k) {
    HOW = k; P = null; closePre(); say("vk-place", ""); say("vk-smg", "");
    document.querySelectorAll("#vk-how button").forEach(b => { b.classList.toggle("on", b.dataset.v === k); b.setAttribute("aria-pressed", b.dataset.v === k ? "true" : "false"); });
    id("vk-qw").hidden = k !== "map" || !K || !K.on; id("vk-map2").hidden = k !== "map";
    if (k === "map") {
      const w = mapIn("vk-map2"); if (!w) return; let m; try { m = await w; } catch (e) { return; } m.resize();
      if (!m.__vk) { m.__vk = new maplibregl.Marker({color: "#f0571a"});
        const pick = (la, lo, z) => { const p = {la: +la.toFixed(4), lo: +lo.toFixed(4)}; m.__vk.setLngLat([p.lo, p.la]).addTo(m); if (z) m.jumpTo({center: [p.lo, p.la], zoom: z}); place(p); };
        m.on("click", e => pick(e.lngLat.lat, e.lngLat.lng)); kqSearchUI(id("vk-q"), (la, lo) => pick(la, lo, 14)); } else m.__vk.remove();
    } else if (k === "dev") {
      let G = null; try { G = await (await fetch("/api/gps", {cache: "no-store"})).json(); } catch (e) {} if (HOW !== k) return;
      const g = G && (G.gps || (G.factory ? null : G));
      if (g && isFinite(g.lat) && isFinite(g.lon)) place({la: +(+g.lat).toFixed(4), lo: +(+g.lon).toFixed(4)}, t("Location of MoveEye"));
      else say("vk-place", t("MoveEye has no location yet."), true);
    } else {
      set("vk-place", "…");
      navigator.geolocation.getCurrentPosition(p => { if (HOW === k) place({la: +p.coords.latitude.toFixed(4), lo: +p.coords.longitude.toFixed(4)}, t("My position")); },
        () => { if (HOW === k) say("vk-place", t("The phone did not give its position."), true); }, {enableHighAccuracy: true, timeout: 20000, maximumAge: 60000});
    }
  }
  id("vk-txt").oninput = () => { closePre(); left(); };
  id("vk-look").onclick = async () => {
    closePre(); say("vk-smg", ""); const n = PT, vis = id("vk-txt").value;
    if (!ready() || (MODE === "place" && !(isFinite(A()) && isFinite(B())))) { id("vk-set").closest(".gr").open = true; return say("vk-smg", t(MODE === "place" ? "Enter the channel and the two secret numbers first." : "Enter the channel first."), true); }
    let h, what;
    if (MODE === "place") { if (!P) return say("vk-smg", t("Choose a place first."), true); h = VK.hide(vis, P.la, P.lo, A(), B()); if (h.text) what = "📍 " + fmt(VK.read(h.text, A(), B())); }
    else if (MODE === "secret") { const pw = id("vk-pw").value, x = id("vk-geh").value.trim(); if (!x) return say("vk-smg", t("Write the secret text."), true); if (!pw) return say("vk-smg", t("Enter the password."), true);
      say("vk-smg", "… " + t("Working …")); h = await VKS.hide(vis, pw, x); if (n !== PT) return; say("vk-smg", ""); what = "🔐 " + x; }
    else { const x = VKS.strip(vis).trim(); h = x ? {text: x} : {err: "short"}; what = t("Nothing"); }
    if (h.err) return say("vk-smg", h.err === "short" ? t("Write a normal sentence.") : h.err === "long" ? t("The text is empty or too long.") : t("This place cannot be hidden with your secret numbers."), true);
    if (VKS.bytes(h.text).length > VKS.MAX) return say("vk-smg", t("The text is empty or too long."), true);
    const b = id("vk-pre"); OUT = h.text;
    const y = btn("", "📤 " + t("Send now"), "", () => send()), c = btn("sec", t("Cancel"), "", closePre), w = el("div", "vk-b"); y.id = "vk-yes"; w.append(y, c);
    b.append(el("small", "", t("This is what everybody sees:")), el("div", "vk-bub", h.text), el("div", "", "🔏 " + t("Hidden in it:") + " " + what), el("div", "", "📨 " + t("Goes to:") + " " + S.topic + " · " + S.server.replace("https://", "")), w);
    b.hidden = false; b.scrollIntoView({block: "nearest", behavior: "smooth"});
  };
  async function send() { const tx = OUT; if (!tx || BUSY) return; closePre(); if (await deliver(tx, id("vk-wt").checked, "vk-smg") && MODE === "secret") { id("vk-geh").value = ""; left(); } }
  // one section open at a time, so the page stays short on the phone (the groups open and close on their own)
  document.querySelectorAll("#vk-gp .it > summary").forEach(q => { q.addEventListener("click", () => { const d = q.parentNode, was = d.open;
    document.querySelectorAll("#vk-gp .it").forEach(x => { if (x !== d) x.open = false; });
    setTimeout(() => { if (!was && q.getBoundingClientRect().top < 0) d.scrollIntoView({block: "center"}); }, 0); }); });
  addEventListener("storage", e => { if (e.key === "mw-stil") document.documentElement.classList.toggle("mw-apple", e.newValue === "apple"); if (e.key === KEY4) { loadHid(); paint(); } });
  mode("none"); quick(); edit(); fixed();
  pick("mein"); refresh("mein");
})();
</script>
</body></html>
"""

# ---- «🔑 Read a secret text»: the reading page of the family. Text + password -> the secret text; no channel, no buttons, a hidden place
# is not even mentioned; the page asks MoveEye nothing --------------------------------------------------------------------------------------
VK_READ_PAGE = VK_PAGE if '<main id="vk"' not in VK_PAGE else (VK_PAGE.partition('<main id="vk"')[0] + r"""<main id="vk" data-mwb-skip>
  <a class="vk-back" id="vg-back" href="/tausch">‹ <span data-i18n="File exchange">Digital backpack</span></a>
  <h2><span class="ic">🔑</span> <span data-i18n="Read a secret text">Read a secret text</span></h2>
  <section class="bl vg-bl"><div class="in">
    <label class="vk-f"><span data-i18n="Paste the whole message">Paste the whole message</span><textarea id="vg-in" style="min-height:120px"></textarea></label>
    <label class="vk-f" style="margin-top:8px"><span data-i18n="Password">Password</span><input id="vg-pw" type="password" autocomplete="off"></label>
    <label class="vk-x"><input type="checkbox" id="vg-rem"><span data-i18n="Remember in this browser">Remember in this browser</span></label>
    <div class="vk-b"><button type="button" id="vg-go"></button><button type="button" class="sec" id="vg-x"></button></div>
    <div id="vg-out" role="status" style="margin-top:10px"></div>
  </div></section>
  <p class="vk-n vg-n" data-i18n="vk-note-read"></p>
</main>
<script>
/*COMMON*/
/*VKSECRET*/
Object.assign(I18N.de, /*VKDE*/{});
Object.assign(I18N.en || (I18N.en = {}), /*VKEN*/{});
(async () => {
  await initAppearance();
  const KEY = "versteck-passwort", id = s => document.getElementById(s);   // never «mw-…» (see the head of the part)
  if (!/*VKBAG*/true) { id("vg-back").href = "/more"; id("vg-back").textContent = "‹ " + t("More"); }
  document.title = "MoveEye – " + t("Read a secret text"); id("vg-go").textContent = "🔓 " + t("Read"); id("vg-x").textContent = t("Clear");
  const out = (tx, cls) => { const o = id("vg-out"); o.textContent = tx; o.className = cls || ""; };
  try { id("vg-pw").value = localStorage.getItem(KEY) || ""; } catch (e) {} id("vg-rem").checked = !!id("vg-pw").value;
  const keep = () => { try { if (id("vg-rem").checked && id("vg-pw").value) localStorage.setItem(KEY, id("vg-pw").value); else localStorage.removeItem(KEY); } catch (e) {} };
  id("vg-rem").onchange = id("vg-pw").onchange = keep; let N = 0;
  id("vg-in").oninput = id("vg-pw").oninput = () => { N++; out(""); };
  id("vg-x").onclick = () => { N++; id("vg-in").value = ""; out(""); };
  addEventListener("storage", e => { if (e.key === "mw-stil") document.documentElement.classList.toggle("mw-apple", e.newValue === "apple"); });
  id("vg-go").onclick = async () => {
    const f = VKS.find(id("vg-in").value), n = ++N;
    if (f.none) return out(t("No secret text found - copy the whole message."), "vk-bad");
    if (f.err) return out(t("The secret text is incomplete - copy the whole message."), "vk-bad");
    if (!id("vg-pw").value) { id("vg-pw").focus(); return out(t("Enter the password."), "vk-bad"); }
    id("vg-go").disabled = true; out("… " + t("Reading …")); const x = await VKS.unseal(id("vg-pw").value, f.data); id("vg-go").disabled = false;
    if (n !== N) return; if (x === null) out(t("Wrong password, or the message was changed."), "vk-bad"); else out("🔓 " + x, "vk-bub");
  };
})();
</script>
</body></html>
""")

# ---- texts (English key: Deutsch, français, italiano, rumantsch) ----------------------------------------------------------------------
_HX_VK = {
    "Hidden in the channel": ("Verstecktes im Kanal", "Caché dans le canal", "Nascosto nel canale", "Zuppà en il chanal"),
    "Read a push channel, send sentences and see what is hidden": (
        "Push-Kanal lesen, Sätze senden und Verstecktes sehen", "Lire un canal push, envoyer des phrases et voir ce qui est caché",
        "Leggere un canale push, inviare frasi e vedere ciò che è nascosto", "Leger in chanal push, trametter frasas e vesair quai ch’è zuppà"),
    "Channel and secret numbers": ("Kanal und geheime Zahlen", "Canal et nombres secrets", "Canale e numeri segreti", "Chanal e numers secrets"),
    "Channel": ("Kanal", "Canal", "Canale", "Chanal"),
    "Secret number latitude": ("Geheime Zahl Breite", "Nombre secret latitude", "Numero segreto latitudine", "Numer secret latituda"),
    "Secret number longitude": ("Geheime Zahl Länge", "Nombre secret longitude", "Numero segreto longitudine", "Numer secret longituda"),
    "Delete from this browser": ("In diesem Browser löschen", "Supprimer de ce navigateur", "Elimina da questo browser", "Stizzar en quest navigatur"),
    "Deleted from this browser": ("In diesem Browser gelöscht", "Supprimé de ce navigateur", "Eliminato da questo browser", "Stizzà en quest navigatur"),
    "Saved in this browser": ("In diesem Browser gespeichert", "Enregistré dans ce navigateur", "Salvato in questo browser", "Memorisà en quest navigatur"),
    "This browser saves nothing - it works until you close the page.": (
        "Dieser Browser speichert nichts – es geht, bis du die Seite schliesst.", "Ce navigateur n’enregistre rien – cela marche jusqu’à la fermeture de la page.",
        "Questo browser non salva nulla – funziona finché chiudi la pagina.", "Quest navigatur na memorisescha nagut – i va fin che ti serras la pagina."),
    "vk-note-store": (
        "Kanal und Zahlen bleiben nur in diesem Browser – auf jedem Gerät einmal eintragen. MoveEye speichert nichts davon.",
        "Le canal et les nombres restent seulement dans ce navigateur – à saisir une fois sur chaque appareil. MoveEye n’enregistre rien.",
        "Il canale e i numeri restano solo in questo browser – da inserire una volta su ogni dispositivo. MoveEye non salva nulla.",
        "Il chanal ed ils numers restan mo en quest navigatur – endatar ina giada sin mintga apparat. MoveEye na memorisescha nagut."),
    "vk-note-weak": (
        "Orte sind gut versteckt, aber nicht stark verschlüsselt: Wer den Trick kennt und genug Nachrichten hat, kann den Ort herausfinden.",
        "Les lieux sont bien cachés, mais sans chiffrement fort : qui connaît l’astuce et a assez de messages peut trouver le lieu.",
        "I luoghi sono ben nascosti, ma senza cifratura forte: chi conosce il trucco e ha abbastanza messaggi può trovare il luogo.",
        "Ils lieus èn bain zuppads, ma senza criptadi ferma: tgi che enconuscha il tric ed ha avunda messadis po chattar il lieu."),
    "The server needs an address with https.": ("Der Server braucht eine Adresse mit https.", "Le serveur a besoin d’une adresse en https.",
                                               "Il server ha bisogno di un indirizzo https.", "Il server dovra ina adressa cun https."),
    "The name of the channel is not valid.": ("Der Name des Kanals ist ungültig.", "Le nom du canal n’est pas valable.", "Il nome del canale non è valido.",
                                              "Il num dal chanal n’è betg valaivel."),
    "Both secret numbers are needed, for example 3.1234.": ("Es braucht beide geheimen Zahlen, zum Beispiel 3.1234.", "Il faut les deux nombres secrets, par exemple 3.1234.",
                                                            "Servono entrambi i numeri segreti, per esempio 3.1234.", "I dovra omadus numers secrets, per exempel 3.1234."),
    "Enter the channel first.": ("Trage zuerst den Kanal ein.", "Saisis d’abord le canal.", "Inserisci prima il canale.", "Endatescha l’emprim il chanal."),
    "Enter the channel and the two secret numbers first.": (
        "Trage zuerst den Kanal und die zwei geheimen Zahlen ein.", "Saisis d’abord le canal et les deux nombres secrets.",
        "Inserisci prima il canale e i due numeri segreti.", "Endatescha l’emprim il chanal ed ils dus numers secrets."),
    "The server refused it.": ("Der Server hat es abgelehnt.", "Le serveur a refusé.", "Il server ha rifiutato.", "Il server ha refusà."),
    "The server takes no more messages for now (daily limit). Alarms of MoveEye count too.": (
        "Der Server nimmt zurzeit keine Nachrichten mehr an (Tageslimit). Auch Alarme von MoveEye zählen mit.", "Le serveur n’accepte plus de messages pour l’instant (limite du jour). Les alarmes de MoveEye comptent aussi.",
        "Per ora il server non accetta altri messaggi (limite giornaliero). Contano anche gli allarmi di MoveEye.", "Il server na prenda per ussa nagins messadis pli (limita dal di). Era ils alarms da MoveEye dumbran."),
    "This channel is only for reading.": ("In diesem Kanal darfst du nur lesen.", "Ce canal est en lecture seule.", "Questo canale è di sola lettura.", "Quest chanal è mo per leger."),
    "It is not in the channel. You can send it again.": ("Sie ist nicht im Kanal. Du kannst sie nochmals senden.", "Il n’est pas dans le canal. Tu peux le renvoyer.",
                                                         "Non è nel canale. Puoi inviarlo di nuovo.", "El n’è betg en il chanal. Ti pos trametter el anc ina giada."),
    "The server cannot be reached.": ("Der Server ist nicht erreichbar.", "Le serveur est injoignable.", "Il server non è raggiungibile.", "Il server n’è betg cuntanschibel."),
    "The channel has too much in it.": ("Im Kanal ist zu viel.", "Il y a trop de choses dans le canal.", "C’è troppo nel canale.", "En il chanal hai memia bler."),
    "MoveEye only fetches from ntfy servers with https.": ("MoveEye holt nur von ntfy-Servern mit https.", "MoveEye ne va chercher que sur des serveurs ntfy en https.",
                                                          "MoveEye preleva solo da server ntfy con https.", "MoveEye va mo per datas tar servers ntfy cun https."),
    "The text is empty or too long.": ("Der Text ist leer oder zu lang.", "Le texte est vide ou trop long.", "Il testo è vuoto o troppo lungo.", "Il text è vid u memia lung."),
    "{n} messages": ("{n} Nachrichten", "{n} messages", "{n} messaggi", "{n} messadis"),
    "No messages on the server right now.": ("Zurzeit keine Nachrichten auf dem Server.", "Pas de messages sur le serveur pour l’instant.",
                                             "Al momento nessun messaggio sul server.", "Actualmain nagins messadis sin il server."),
    "directly from the server": ("direkt vom Server", "directement du serveur", "direttamente dal server", "directamain dal server"),
    "fetched by MoveEye": ("von MoveEye geholt", "récupéré par MoveEye", "prelevato da MoveEye", "retratg da MoveEye"),
    "Hidden signs incomplete: {n} of 48.": ("Versteckte Zeichen unvollständig: {n} von 48.", "Signes cachés incomplets : {n} sur 48.", "Segni nascosti incompleti: {n} di 48.",
                                            "Segns zuppads incumplets: {n} da 48."),
    "A place is hidden here - enter the two secret numbers.": ("Hier ist ein Ort versteckt – trage die zwei geheimen Zahlen ein.", "Un lieu est caché ici – saisis les deux nombres secrets.",
                                                               "Qui è nascosto un luogo – inserisci i due numeri segreti.", "Qua è zuppà in lieu – endatescha ils dus numers secrets."),
    "The secret numbers do not fit.": ("Die geheimen Zahlen passen nicht.", "Les nombres secrets ne correspondent pas.", "I numeri segreti non corrispondono.", "Ils numers secrets na van betg a prà."),
    "The hidden signs do not fit together.": ("Die versteckten Zeichen passen nicht zusammen.", "Les signes cachés ne vont pas ensemble.", "I segni nascosti non combaciano.",
                                              "Ils segns zuppads na van betg ensemen."),
    "outside the map of Switzerland": ("ausserhalb der Schweizer Karte", "hors de la carte de la Suisse", "fuori dalla mappa della Svizzera", "ordaifer la charta da la Svizra"),
    "On the map": ("Auf der Karte", "Sur la carte", "Sulla mappa", "Sin la charta"),
    "Paste a copied message": ("Kopierte Nachricht einfügen", "Coller un message copié", "Incollare un messaggio copiato", "Encollar in messadi copià"),
    "Nothing hidden found.": ("Nichts Verstecktes gefunden.", "Rien de caché trouvé.", "Nulla di nascosto trovato.", "Chattà nagut zuppà."),
    "Visible text": ("Sichtbarer Text", "Texte visible", "Testo visibile", "Text visibel"),
    "All good here, see you later!": ("Alles gut bei mir, bis später!", "Tout va bien ici, à plus tard !", "Tutto bene qui, a più tardi!", "Tut en urden tar mai, fin pli tard!"),
    "Tap on the map": ("Auf der Karte antippen", "Toucher la carte", "Tocca la mappa", "Tutgar la charta"),
    "MoveEye has no location yet.": ("MoveEye hat noch keinen Standort.", "MoveEye n’a pas encore d’emplacement.", "MoveEye non ha ancora una posizione.", "MoveEye n’ha anc nagin lieu."),
    "The phone did not give its position.": ("Das Handy hat seinen Standort nicht verraten.", "Le téléphone n’a pas donné sa position.", "Il telefono non ha dato la sua posizione.",
                                             "Il telefonin n’ha betg dà sia posiziun."),
    "Choose a place first.": ("Wähle zuerst einen Ort.", "Choisis d’abord un lieu.", "Scegli prima un luogo.", "Tscherna l’emprim in lieu."),
    "Write a normal sentence.": ("Schreibe einen gewöhnlichen Satz.", "Écris une phrase normale.", "Scrivi una frase normale.", "Scriva ina frasa normala."),
    "This place cannot be hidden with your secret numbers.": ("Dieser Ort geht mit deinen geheimen Zahlen nicht.", "Ce lieu ne marche pas avec tes nombres secrets.",
                                                              "Questo luogo non funziona con i tuoi numeri segreti.", "Quest lieu na va betg cun tes numers secrets."),
    "This is what everybody sees:": ("So sehen es alle:", "Voici ce que tout le monde voit :", "Così lo vedono tutti:", "Uschia vesan tuts:"),
    "Hidden in it:": ("Darin versteckt:", "Caché dedans :", "Nascosto dentro:", "Zuppà lien:"),
    "Goes to:": ("Geht an:", "Va à :", "Va a:", "Va a:"),
    "Send now": ("Jetzt senden", "Envoyer maintenant", "Invia adesso", "Trametter ussa"),
    "Not sent:": ("Nicht gesendet:", "Pas envoyé :", "Non inviato:", "Betg tramess:"),
    "Not sure if it arrived - look at the messages before you send again.": (
        "Unsicher, ob es angekommen ist – schau zuerst bei den Nachrichten, bevor du nochmals sendest.",
        "Pas sûr que ce soit arrivé – regarde d’abord les messages avant de renvoyer.", "Non è sicuro che sia arrivato – guarda prima i messaggi prima di inviare di nuovo.",
        "Betg segir sch’igl è arrivà – guarda l’emprim ils messadis avant che trametter anc ina giada."),
    "Write a message": ("Nachricht schreiben", "Écrire un message", "Scrivere un messaggio", "Scriver in messadi"),
    "Hide in it": ("Darin verstecken", "Cacher dedans", "Nascondere dentro", "Zuppar lien"),
    "Secret text": ("Geheimer Text", "Texte secret", "Testo segreto", "Text secret"),
    "Remember in this browser": ("In diesem Browser merken", "Retenir dans ce navigateur", "Ricorda in questo browser", "Memorisar en quest navigatur"),
    "vk-note-pw": (
        "Das Passwort bleibt im Browser, MoveEye sieht es nie. Nimm ein langes (12 Zeichen oder mehr) und gib es der Familie nicht über den Kanal weiter.",
        "Le mot de passe reste dans le navigateur, MoveEye ne le voit jamais. Prends-en un long (12 caractères ou plus) et ne le donne pas à la famille par le canal.",
        "La password resta nel browser, MoveEye non la vede mai. Prendine una lunga (12 caratteri o più) e non darla alla famiglia tramite il canale.",
        "Il pled-clav resta en il navigatur, MoveEye na vesa mai el. Prenda in lung (12 caracters u dapli) e na al dà betg a la famiglia sur il chanal.",
    ),
    "Wait for the answer": ("Auf Antwort warten", "Attendre la réponse", "Attendere la risposta", "Spetgar la resposta"),
    "vk-note-none": (
        "Noch keine Knöpfe. Ein Knopf schickt mit einem Tipp seinen Satz in den Kanal – das iPhone startet darauf eine Automation.",
        "Pas encore de boutons. Un bouton envoie sa phrase dans le canal d’une seule touche – l’iPhone lance alors une automatisation.",
        "Ancora nessun pulsante. Un pulsante invia la sua frase nel canale con un tocco – l’iPhone avvia allora un’automazione.",
        "Anc nagins buttuns. In buttun trametta cun in tutg sia frasa en il chanal – l’iPhone lantscha lura in’automatisaziun.",
    ),
    "Insert examples": ("Beispiele einfügen", "Insérer des exemples", "Inserire esempi", "Inserir exempels"),
    "Stop waiting": ("Aufhören", "Arrêter", "Smetti", "Chalar"),
    "New button": ("Neuer Knopf", "Nouveau bouton", "Nuovo pulsante", "Nov buttun"),
    "List as text": ("Liste als Text", "Liste en texte", "Elenco come testo", "Glista sco text"),
    "Take over this list": ("Liste übernehmen", "Reprendre cette liste", "Usa questo elenco", "Surpigliar questa glista"),
    "Not copied": ("Nicht kopiert", "Pas copié", "Non copiato", "Betg copià"),
    "Really?": ("Wirklich?", "Vraiment ?", "Davvero?", "Propi?"),
    "Also delete the buttons and answers": (
        "Auch Knöpfe und Antworten löschen",
        "Supprimer aussi les boutons et réponses",
        "Elimina anche pulsanti e risposte",
        "Stizzar era ils buttuns e las respostas",
    ),
    "New answers: {n}": ("Neue Antworten: {n}", "Nouvelles réponses : {n}", "Nuove risposte: {n}", "Novas respostas: {n}"),
    "No answer came within 2 minutes.": ("In 2 Minuten kam keine Antwort.", "Aucune réponse en 2 minutes.", "Nessuna risposta in 2 minuti.", "Nagina resposta en 2 minutas."),
    "waiting for the answer …": ("warte auf Antwort …", "j’attends la réponse …", "attendo la risposta …", "spetg la resposta …"),
    "“{a}” is also part of “{b}” - an iPhone could react to both.": (
        "«{a}» steckt auch in «{b}» – ein iPhone könnte auf beide reagieren.",
        "« {a} » est aussi dans « {b} » – un iPhone pourrait réagir aux deux.",
        "«{a}» è anche in «{b}» – un iPhone potrebbe reagire a entrambi.",
        "«{a}» è era en «{b}» – in iPhone pudess reagir sin omadus.",
    ),
    "The fixed answer “{b}” contains the sentence “{a}” - that could set it off again and again.": (
        "Die feste Antwort «{b}» enthält den Satz «{a}» – das könnte immer wieder neu auslösen.",
        "La réponse fixe « {b} » contient la phrase « {a} » – cela pourrait relancer sans fin.",
        "La risposta fissa «{b}» contiene la frase «{a}» – potrebbe riattivarsi all’infinito.",
        "La resposta fixa «{b}» cuntegna la frasa «{a}» – quai pudess lantschar adina puspè.",
    ),
    "An answer in the channel contains “{a}” - that could set it off again and again. Change the sentence of the answer.": (
        "Eine Antwort im Kanal enthält «{a}» – das könnte immer wieder neu auslösen. Ändere den Satz der Antwort.",
        "Une réponse dans le canal contient « {a} » – cela pourrait relancer sans fin. Change la phrase de la réponse.",
        "Una risposta nel canale contiene «{a}» – potrebbe riattivarsi all’infinito. Cambia la frase della risposta.",
        "Ina resposta en il chanal cuntegna «{a}» – quai pudess lantschar adina puspè. Mida la frasa da la resposta.",
    ),
    "Where are you?": ("Wo bist du?", "Où es-tu ?", "Dove sei?", "Nua es ti?"),
    "Where are you right now?": ("Wo bist du gerade?", "Où es-tu en ce moment ?", "Dove sei in questo momento?", "Nua es ti gist ussa?"),
    "Battery level": ("Akkustand", "Niveau de batterie", "Livello batteria", "Stadi da l’accu"),
    "How full is your battery?": ("Wie voll ist dein Akku?", "Ta batterie est pleine à combien ?", "Quanto è carica la tua batteria?", "Quant plain è tes accu?"),
    "Ring": ("Klingeln", "Sonner", "Suona", "Sunar"),
    "Please get in touch.": ("Bitte melde dich kurz.", "Donne-moi vite des nouvelles.", "Fatti sentire un attimo.", "T’annunzia per plaschair curtamain."),
    "Torch": ("Taschenlampe", "Lampe de poche", "Torcia", "Glischa da giaglioffa"),
    "It is pretty dark here.": ("Hier ist es ziemlich dunkel.", "Il fait assez sombre ici.", "Qui è piuttosto buio.", "Qua èsi fitg stgir."),
    "Edit the buttons": ("Knöpfe bearbeiten", "Modifier les boutons", "Modificare i pulsanti", "Modifitgar ils buttuns"),
    "Symbol": ("Symbol", "Symbole", "Simbolo", "Simbol"),
    "Sentence that is sent": ("Satz, der gesendet wird", "Phrase envoyée", "Frase inviata", "Frasa che vegn tramessa"),
    "For whom (empty = everybody)": ("Für wen (leer = alle)", "Pour qui (vide = tous)", "Per chi (vuoto = tutti)", "Per tgi (vid = tuts)"),
    "This is sent and belongs into the automation:": (
        "Das wird gesendet und gehört in die Automation:",
        "Voici ce qui est envoyé et va dans l’automatisation :",
        "Questo viene inviato e va nell’automazione:",
        "Quai vegn tramess e tutga en l’automatisaziun:",
    ),
    "vk-note-list": (
        "Für ein anderes Gerät: Text kopieren, dort einfügen und übernehmen. Enthält Knöpfe und feste Antworten, nie Kanal, Zahlen oder Passwort.",
        "Pour un autre appareil : copier le texte, le coller là-bas et reprendre. Contient les boutons et réponses fixes, jamais le canal, les nombres ou le mot de passe.",
        "Per un altro dispositivo: copia il testo, incollalo lì e conferma. Contiene pulsanti e risposte fisse, mai canale, numeri o password.",
        "Per in auter apparat: copiar il text, encollar là e surpigliar. Cuntegna buttuns e respostas fixas, mai chanal, numers u pled-clav.",
    ),
    "This is not a list of buttons.": ("Das ist keine Knopf-Liste.", "Ce n’est pas une liste de boutons.", "Non è un elenco di pulsanti.", "Quai n’è betg ina glista da buttuns."),
    "This replaces your buttons and answers here.": (
        "Das ersetzt deine Knöpfe und Antworten hier.",
        "Cela remplace tes boutons et réponses ici.",
        "Questo sostituisce i tuoi pulsanti e risposte qui.",
        "Quai remplazza tes buttuns e tias respostas qua.",
    ),
    "Fixed answers of the iPhones": ("Feste Antworten der iPhones", "Réponses fixes des iPhones", "Risposte fisse degli iPhone", "Respostas fixas dals iPhones"),
    "vk-note-fix": (
        "Im Kanal steht nur der sichtbare Satz mit einer versteckten Nummer. Was sie bedeutet, weiss nur diese Liste in diesem Browser. 📋 kopiert den fertigen Satz für den Kurzbefehl.",
        "Dans le canal il n’y a que la phrase visible avec un numéro caché. Seule cette liste dans ce navigateur sait ce qu’il veut dire. 📋 copie la phrase prête pour le raccourci.",
        "Nel canale c’è solo la frase visibile con un numero nascosto. Solo questo elenco in questo browser sa cosa significa. 📋 copia la frase pronta per il comando rapido.",
        "En il chanal stat mo la frasa visibla cun in numer zuppà. Mo questa glista en quest navigatur sa tge ch’el vul dir. 📋 copiescha la frasa pronta per il cumond curt.",
    ),
    "Visible sentence around it": ("Sichtbarer Satz dazu", "Phrase visible autour", "Frase visibile attorno", "Frasa visibla enturn"),
    "New answer": ("Neue Antwort", "Nouvelle réponse", "Nuova risposta", "Nova resposta"),
    "Copy the sentence for the iPhone": ("Satz fürs iPhone kopieren", "Copier la phrase pour l’iPhone", "Copia la frase per l’iPhone", "Copiar la frasa per l’iPhone"),
    "The secret text is incomplete - copy the whole message.": (
        "Der geheime Text ist unvollständig – kopiere die ganze Nachricht.",
        "Le texte secret est incomplet – copie tout le message.",
        "Il testo segreto è incompleto – copia tutto il messaggio.",
        "Il text secret è incumplet – copiescha l’entir messadi.",
    ),
    "No secret text found - copy the whole message.": (
        "Kein geheimer Text gefunden – kopiere die ganze Nachricht.",
        "Aucun texte secret trouvé – copie tout le message.",
        "Nessun testo segreto trovato – copia tutto il messaggio.",
        "Chattà nagin text secret – copiescha l’entir messadi.",
    ),
    "Enter the password.": ("Gib das Passwort ein.", "Saisis le mot de passe.", "Inserisci la password.", "Endatescha il pled-clav."),
    "Wrong password, or the message was changed.": (
        "Falsches Passwort, oder die Nachricht wurde verändert.",
        "Mauvais mot de passe, ou le message a été modifié.",
        "Password sbagliata, o il messaggio è stato modificato.",
        "Fauss pled-clav, u il messadi è vegnì midà.",
    ),
    "Write the secret text.": ("Schreibe den geheimen Text.", "Écris le texte secret.", "Scrivi il testo segreto.", "Scriva il text secret."),
    "Read a secret text": ("Geheimen Text lesen", "Lire un texte secret", "Leggere un testo segreto", "Leger in text secret"),
    "Paste a message and open it with the password": (
        "Nachricht einfügen und mit dem Passwort öffnen",
        "Coller un message et l’ouvrir avec le mot de passe",
        "Incollare un messaggio e aprirlo con la password",
        "Encollar in messadi ed avrir el cun il pled-clav",
    ),
    "Paste the whole message": ("Ganze Nachricht einfügen", "Coller tout le message", "Incolla tutto il messaggio", "Encollar l’entir messadi"),
    "vk-note-read": (
        "Text und Passwort bleiben auf diesem Gerät. MoveEye bekommt und speichert nichts davon.",
        "Le texte et le mot de passe restent sur cet appareil. MoveEye ne reçoit et n’enregistre rien.",
        "Testo e password restano su questo dispositivo. MoveEye non riceve e non salva nulla.",
        "Text e pled-clav restan sin quest apparat. MoveEye na survegn e na memorisescha nagut.",
    ),
    "Set up on the iPhone": ("Am iPhone einrichten", "Configurer sur l’iPhone", "Configurare sull’iPhone", "Endrizzar sin l’iPhone"),
    "The automation": ("Die Automation", "L’automatisation", "L’automazione", "L’automatisaziun"),
    "Answer with the place": ("Mit dem Ort antworten", "Répondre avec le lieu", "Rispondere con il luogo", "Respunder cun il lieu"),
    "Answer with the battery level": ("Mit dem Akkustand antworten", "Répondre avec la batterie", "Rispondere con la batteria", "Respunder cun l’accu"),
    "Answer with a fixed text": ("Mit festem Text antworten", "Répondre avec un texte fixe", "Rispondere con un testo fisso", "Respunder cun in text fix"),
    "Ring, torch, switch things at home": (
        "Klingeln, Taschenlampe, zuhause schalten",
        "Sonner, lampe, commander à la maison",
        "Suonare, torcia, comandare in casa",
        "Sunar, glischa, cumandar a chasa",
    ),
    "Copy the table of digits": ("Ziffern-Tabelle kopieren", "Copier la table des chiffres", "Copia la tabella delle cifre", "Copiar la tabella da las cifras"),
    "Copy the battery table": ("Akku-Tabelle kopieren", "Copier la table de batterie", "Copia la tabella batteria", "Copiar la tabella da l’accu"),
    "vk-g-intro": (
        "Jede Person richtet es auf ihrem iPhone selbst ein, sieht bei jeder Antwort eine Mitteilung und kann es jederzeit ausschalten. Die Namen können je nach iOS etwas anders lauten.",
        "Chaque personne le configure elle-même sur son iPhone, voit une notification à chaque réponse et peut l’arrêter à tout moment. Les noms peuvent varier selon l’iOS.",
        "Ogni persona lo configura da sé sul proprio iPhone, vede una notifica a ogni risposta e può disattivarlo in ogni momento. I nomi possono variare secondo l’iOS.",
        "Mintga persuna endrizza quai sezza sin ses iPhone, vesa in avis tar mintga resposta e po deactivar quai da tut temp. Ils nums pon variar tut tenor iOS.",
    ),
    "vk-g-lock": (
        "Türschlösser und Alarmanlagen nie so schalten: Wer den Kanal kennt, kann alles hier auslösen.",
        "Ne jamais commander ainsi serrures ou alarmes : qui connaît le canal peut tout déclencher ici.",
        "Mai comandare così serrature o allarmi: chi conosce il canale può attivare tutto questo.",
        "Mai cumandar uschia serras u alarms: tgi che enconuscha il chanal po lantschar tut quai.",
    ),
    "vk-g-a1": (
        "App «Kurzbefehle» → Automation → neu. Auslöser: Mitteilung der ntfy-App, die den Satz deines Knopfs enthält (📋 beim Bearbeiten des Knopfs).",
        "App « Raccourcis » → Automatisation → nouvelle. Déclencheur : notification de l’app ntfy qui contient la phrase du bouton (📋 en modifiant le bouton).",
        "App «Comandi Rapidi» → Automazione → nuova. Attivatore: notifica dell’app ntfy che contiene la frase del pulsante (📋 modificando il pulsante).",
        "App «Cumonds curts» → Automatisaziun → nova. Lantschader: avis da l’app ntfy che cuntegna la frasa dal buttun (📋 cun modifitgar il buttun).",
    ),
    "vk-g-a2": (
        "Als Aktion einen der Kurzbefehle unten starten, sofort und ohne Nachfrage.",
        "Comme action, lancer un des raccourcis ci-dessous, tout de suite et sans confirmation.",
        "Come azione avviare uno dei comandi rapidi qui sotto, subito e senza conferma.",
        "Sco acziun lantschar in dals cumonds curts sutvart, immediat e senza dumonda.",
    ),
    "vk-g-a3": (
        "Zuerst entsperrt ausprobieren, dann mit gesperrtem iPhone: Nicht jede Aktion läuft gesperrt.",
        "Essayer d’abord déverrouillé, puis verrouillé : toutes les actions ne marchent pas sur un iPhone verrouillé.",
        "Provare prima sbloccato, poi bloccato: non tutte le azioni funzionano con l’iPhone bloccato.",
        "Empruvar l’emprim debloccà, lura bloccà: betg mintg’acziun funcziuna cun l’iPhone bloccà.",
    ),
    "vk-g-p1": ("Aktuellen Ort abrufen.", "Obtenir la position actuelle.", "Ottenere la posizione attuale.", "Retrair il lieu actual."),
    "vk-g-p2": (
        "Breitengrad + geheime Zahl Breite, mal 10000, auf Einer runden. Dasselbe mit Längengrad und geheimer Zahl Länge.",
        "Latitude + nombre secret latitude, fois 10000, arrondir à l’unité. Pareil avec longitude et nombre secret longitude.",
        "Latitudine + numero segreto latitudine, per 10000, arrotondare all’unità. Lo stesso con longitudine e numero segreto longitudine.",
        "Latituda + numer secret latituda, giadas 10000, arrundar sin l’unitad. Il medem cun longituda e numer secret longituda.",
    ),
    "vk-g-p3": (
        "Text: beide Zahlen direkt hintereinander (12 Ziffern). Dann «Text teilen» durch jedes Zeichen.",
        "Texte : les deux nombres l’un après l’autre (12 chiffres). Puis « Scinder le texte » à chaque caractère.",
        "Testo: i due numeri uno dopo l’altro (12 cifre). Poi «Dividi testo» per ogni carattere.",
        "Text: omadus numers in suenter l’auter (12 cifras). Lura «Divider text» tar mintga caracter.",
    ),
    "vk-g-p4": (
        "Die Ziffern-Tabelle unten in eine Aktion «Text» einfügen, dann «Wörterbuch aus Eingabe abrufen». Die Werte sehen leer aus, das ist richtig.",
        "Coller la table des chiffres ci-dessous dans une action « Texte », puis « Obtenir le dictionnaire de l’entrée ». Les valeurs semblent vides, c’est normal.",
        "Incollare la tabella delle cifre qui sotto in un’azione «Testo», poi «Ottieni dizionario dall’input». I valori sembrano vuoti, è giusto così.",
        "Encollar la tabella da las cifras sutvart en in’acziun «Text», lura «Retrair il dicziunari da l’endataziun». Las valurs paran vidas, quai è correct.",
    ),
    "vk-g-p5": (
        "Mit jedem Zeichen wiederholen: Wörterbuchwert dafür abrufen. Danach «Text kombinieren», Trenner leer. Das Ergebnis mitten in ein Wort deines Antwort-Satzes setzen.",
        "Répéter avec chaque caractère : obtenir sa valeur du dictionnaire. Puis « Combiner le texte », séparateur vide. Placer le résultat au milieu d’un mot de ta phrase de réponse.",
        "Ripetere con ogni carattere: ottenere il suo valore dal dizionario. Poi «Combina testo», separatore vuoto. Mettere il risultato in mezzo a una parola della frase di risposta.",
        "Repeter cun mintga caracter: retrair sia valur dal dicziunari. Lura «Cumbinar text», separatur vid. Metter il resultat amez in pled da tia frasa da resposta.",
    ),
    "vk-g-end": (
        "Mit der ntfy-App in den Kanal senden und «Mitteilung anzeigen», zum Beispiel «Antwort geschickt». Der Antwort-Satz darf den Satz des Knopfs nicht enthalten.",
        "Envoyer dans le canal avec l’app ntfy et « Afficher la notification », par exemple « Réponse envoyée ». La phrase de réponse ne doit pas contenir la phrase du bouton.",
        "Inviare nel canale con l’app ntfy e «Mostra notifica», per esempio «Risposta inviata». La frase di risposta non deve contenere la frase del pulsante.",
        "Trametter en il chanal cun l’app ntfy e «Mussar avis», per exempel «Resposta tramessa». La frasa da resposta na dastga betg cuntegnair la frasa dal buttun.",
    ),
    "vk-g-b1": (
        "Akkustand abrufen, auf Einer runden.",
        "Obtenir le niveau de batterie, arrondir à l’unité.",
        "Ottenere il livello batteria, arrotondare all’unità.",
        "Retrair il stadi da l’accu, arrundar sin l’unitad.",
    ),
    "vk-g-b2": (
        "Die Akku-Tabelle unten in eine Aktion «Text» einfügen, dann «Wörterbuch aus Eingabe abrufen».",
        "Coller la table de batterie ci-dessous dans une action « Texte », puis « Obtenir le dictionnaire de l’entrée ».",
        "Incollare la tabella batteria qui sotto in un’azione «Testo», poi «Ottieni dizionario dall’input».",
        "Encollar la tabella da l’accu sutvart en in’acziun «Text», lura «Retrair il dicziunari da l’endataziun».",
    ),
    "vk-g-b3": (
        "Wörterbuchwert für den gerundeten Akkustand abrufen und mitten in ein Wort deines Antwort-Satzes setzen.",
        "Obtenir la valeur du dictionnaire pour le niveau arrondi et la placer au milieu d’un mot de ta phrase de réponse.",
        "Ottenere il valore del dizionario per il livello arrotondato e metterlo in mezzo a una parola della frase di risposta.",
        "Retrair la valur dal dicziunari per il stadi arrundà e metter ella amez in pled da tia frasa da resposta.",
    ),
    "vk-g-f1": (
        "Hier unter «Feste Antworten der iPhones» den Text anlegen und mit 📋 den fertigen Satz kopieren.",
        "Créer le texte ici sous « Réponses fixes des iPhones » et copier la phrase prête avec 📋.",
        "Creare il testo qui sotto «Risposte fisse degli iPhone» e copiare la frase pronta con 📋.",
        "Endrizzar il text qua sut «Respostas fixas dals iPhones» e copiar la frasa pronta cun 📋.",
    ),
    "vk-g-f2": (
        "Im Kurzbefehl in eine Aktion «Text» einfügen. Nichts daran ändern.",
        "La coller dans une action « Texte » du raccourci. Ne rien y changer.",
        "Incollarla in un’azione «Testo» del comando rapido. Non cambiare nulla.",
        "Encollar ella en in’acziun «Text» dal cumond curt. Midar nagut.",
    ),
    "vk-g-h1": (
        "Klingeln: Lautstärke einstellen, dann einen Ton abspielen. Ob es auch bei «Stumm» oder im Fokus klingelt, ausprobieren.",
        "Sonner : régler le volume, puis lire un son. Essayer si cela sonne aussi en mode silencieux ou concentration.",
        "Suonare: impostare il volume, poi riprodurre un suono. Provare se suona anche in silenzioso o con una full immersion.",
        "Sunar: regular il volumen, lura far ir in tun. Empruvar sch’i suna era en il modus silenzius u da concentraziun.",
    ),
    "vk-g-h2": (
        "Taschenlampe: Aktion «Taschenlampe einstellen», ein oder aus. Für beides je ein eigener Knopf.",
        "Lampe : action « Régler la lampe », allumée ou éteinte. Un bouton pour chacune.",
        "Torcia: azione «Imposta torcia», accesa o spenta. Un pulsante per ciascuna.",
        "Glischa: acziun «Regular la glischa», activada u deactivada. In agen buttun per mintgina.",
    ),
    "vk-g-h3": (
        "Licht oder Fernseher zuhause: Szene oder Gerät der App «Home» steuern, wenn es dort erscheint.",
        "Lumière ou télé à la maison : commander une scène ou un appareil de l’app « Maison », s’il y figure.",
        "Luce o TV in casa: comandare una scena o un dispositivo dell’app «Casa», se vi compare.",
        "Glisch u televisiun a chasa: cumandar ina scena u in apparat da l’app «Home», sch’el cumpara là.",
    ),
    "vk-g-h4": (
        "Auch hier «Mitteilung anzeigen», damit man sieht, was gelaufen ist.",
        "Ici aussi « Afficher la notification », pour voir ce qui s’est passé.",
        "Anche qui «Mostra notifica», per vedere cosa è successo.",
        "Era qua «Mussar avis», per vesair tge ch’è capità.",
    ),
}
_HX_VK3 = {                                                    # 22.12.2026: five channels, groups, hiding
    "My channel": ("Mein Kanal", "Mon canal", "Il mio canale", "Mes chanal"),
    "Place found": ("Ort gefunden", "Lieu trouvé", "Luogo trovato", "Chattà in lieu"),
    "Close map": ("Karte zu", "Fermer la carte", "Chiudi mappa", "Serrar charta"),
    "Hide message": ("Ausblenden", "Masquer", "Nascondi", "Zuppentar"),
    "Message hidden": ("Ausgeblendet", "Masqué", "Nascosto", "Zuppentà"),
    "No messages": ("Keine Nachrichten", "Pas de messages", "Nessun messaggio", "Nagins messadis"),
    "Show less": ("Weniger zeigen", "Afficher moins", "Mostra meno", "Mussar damain"),
    "Undo": ("Rückgängig", "Annuler l’action", "Annulla l’ultima", "Revocar"),
    "Map": ("Karte", "Carte", "Mappa", "Charta"), "Battery": ("Akku", "Batterie", "Batteria", "Accu"),
    "Send": ("Senden", "Envoyer", "Invia", "Trametter"), "Set up": ("Einrichten", "Configurer", "Configurare", "Configurar"),
    "Push messages over ntfy are not set up.": ("Push über ntfy ist nicht eingerichtet.", "Le push par ntfy n’est pas configuré.", "Il push tramite ntfy non è configurato.",
                                                "Il push sur ntfy n’è betg endrizzà."),
    "The push topics are switched off (Protection → Push messages).": (
        "Die Push-Themen sind ausgeschaltet (Schutz → Push-Nachrichten).", "Les sujets push sont désactivés (Protection → Messages push).",
        "I temi push sono disattivati (Protezione → Messaggi push).", "Ils temas push èn deactivads (Protecziun → Messadis push)."),
}
hx_register(_HX_VK3)
_VK_EN = {"vk-note-store": "Channel and numbers stay in this browser only - enter them once on every device. MoveEye stores none of it.",
          "vk-note-weak": "Places are well hidden, but not strongly encrypted: whoever knows the trick and has enough messages can find out the place.",
          "vk-note-pw": "The password stays in the browser, MoveEye never sees it. Take a long one (12 characters or more) and do not give it to the family over the channel.",
          "vk-note-none": "No buttons yet. A button sends its sentence into the channel with one tap - the iPhone then starts an automation.",
          "vk-note-list": "For another device: copy the text, paste it there and take it over. Contains buttons and fixed answers, never the channel, numbers or password.",
          "vk-note-fix": "The channel only shows the visible sentence with a hidden number. Only this list in this browser knows what it means. 📋 copies the finished sentence for the shortcut.",
          "vk-note-read": "Text and password stay on this device. MoveEye gets and stores none of it.",
          "vk-g-intro": "Everybody sets it up on their own iPhone, sees a notification with every answer and can switch it off at any time. The names may differ a little depending on iOS.",
          "vk-g-lock": "Never switch door locks or alarm systems this way: whoever knows the channel can set off everything here.",
          "vk-g-a1": "App “Shortcuts” → Automation → new. Trigger: a notification of the ntfy app that contains the sentence of your button (📋 when editing the button).",
          "vk-g-a2": "As the action start one of the shortcuts below, at once and without asking.",
          "vk-g-a3": "Try it unlocked first, then with a locked iPhone: not every action runs while locked.",
          "vk-g-p1": "Get the current location.",
          "vk-g-p2": "Latitude + secret number latitude, times 10000, round to ones. The same with longitude and secret number longitude.",
          "vk-g-p3": "Text: both numbers directly one after the other (12 digits). Then “Split Text” by every character.",
          "vk-g-p4": "Paste the table of digits below into a “Text” action, then “Get Dictionary from Input”. The values look empty, that is right.",
          "vk-g-p5": "Repeat with each character: get its dictionary value. Then “Combine Text” with an empty separator. Put the result in the middle of a word of your answer sentence.",
          "vk-g-end": "Send it into the channel with the ntfy app and “Show Notification”, for example “Answer sent”. The answer sentence must not contain the sentence of the button.",
          "vk-g-b1": "Get the battery level, round to ones.",
          "vk-g-b2": "Paste the battery table below into a “Text” action, then “Get Dictionary from Input”.",
          "vk-g-b3": "Get the dictionary value for the rounded battery level and put it in the middle of a word of your answer sentence.",
          "vk-g-f1": "Create the text here under “Fixed answers of the iPhones” and copy the finished sentence with 📋.",
          "vk-g-f2": "Paste it into a “Text” action of the shortcut. Change nothing in it.",
          "vk-g-h1": "Ring: set the volume, then play a sound. Try whether it also rings when muted or in a focus.",
          "vk-g-h2": "Torch: the action “Set Torch”, on or off. One button for each.",
          "vk-g-h3": "Light or TV at home: control a scene or device of the Home app, if it shows up there.",
          "vk-g-h4": "Here too “Show Notification”, so everybody sees what ran.",
          }
hx_register(_HX_VK)
# common words the page uses as well; most are there already (hx_register only fills gaps)
_HX_VK2 = {
    "Server": ("Server", "Serveur", "Server", "Server"), "Save": ("Speichern", "Enregistrer", "Salva", "Memorisar"),
    "Refresh": ("Aktualisieren", "Actualiser", "Aggiorna", "Actualisar"), "Show more": ("Mehr zeigen", "Afficher plus", "Mostra altro", "Mussar dapli"),
    "Read": ("Lesen", "Lire", "Leggi", "Leger"), "Preview": ("Vorschau", "Aperçu", "Anteprima", "Prevista"),
    "Search a place …": ("Ort suchen …", "Chercher un lieu …", "Cerca un luogo …", "Tschertgar in lieu …"),
    "Loading": ("Lade", "Chargement", "Caricamento", "Chargiar"), "Sending": ("Sende", "Envoi", "Invio", "Trametter"),
    "No connection": ("Keine Verbindung", "Pas de connexion", "Nessuna connessione", "Nagina colliaziun"),
    "Location of MoveEye": ("Standort von MoveEye", "Emplacement de MoveEye", "Posizione di MoveEye", "Lieu da MoveEye"),
    "My position": ("Mein Standort", "Ma position", "La mia posizione", "Mia posiziun"),
    "Cancel": ("Abbrechen", "Annuler", "Annulla", "Interrumper"), "Sent": ("Gesendet", "Envoyé", "Inviato", "Tramess"),
    "Password": ("Passwort", "Mot de passe", "Password", "Pled-clav"), "Name": ("Name", "Nom", "Nome", "Num"), "Copy": ("Kopieren", "Copier", "Copia", "Copiar"),
    "Add": ("Hinzufügen", "Ajouter", "Aggiungi", "Agiuntar"), "Edit": ("Bearbeiten", "Modifier", "Modifica", "Modifitgar"), "Delete": ("Löschen", "Supprimer", "Elimina", "Stizzar"),
    "Messages": ("Nachrichten", "Messages", "Messaggi", "Messadis"), "Up": ("Nach oben", "Vers le haut", "Su", "Ensi"), "Nothing": ("Nichts", "Rien", "Niente", "Nagut"), "Place": ("Ort", "Lieu", "Luogo", "Lieu"),
    "Clear": ("Leeren", "Vider", "Svuota", "Svidar"), "More": ("Mehr", "Plus", "Altro", "Dapli"), "new": ("neu", "nouveau", "nuovo", "nov"),
    "unknown": ("unbekannt", "inconnu", "sconosciuto", "nunenconuschent"), "Reading …": ("Lese …", "Lecture …", "Lettura …", "Leger …"),
    "Working …": ("Arbeite …", "Travail en cours …", "Elaborazione …", "Lavur en curs …"),
    "fits about {n} characters": ("passt noch ca. {n} Zeichen", "encore env. {n} caractères", "ancora circa {n} caratteri", "anc var. {n} caracters"),
    "{n} characters too many": ("{n} Zeichen zu viel", "{n} caractères de trop", "{n} caratteri di troppo", "{n} caracters memia bler"),
}
hx_register(_HX_VK2)


def _vk_fill(page):
    de = {k: v[0] for tab in (_HX_VK, _HX_VK2, _HX_VK3) for k, v in tab.items()}
    de["File exchange"] = tr("File exchange", "de")
    js = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    return (render_page(page, "more").replace("/*VKSECRET*/", VK_SECRET_JS, 1).replace("/*VKCORE*/", VK_CORE_JS, 1)
            .replace("/*VKDE*/{}", js(de), 1).replace("/*VKEN*/{}", js(_VK_EN), 1))


def _vk_look(out):
    """both pages: the look of the draft and the style «Apple» (639zzzzzzzzzzzzzv: its values and its class); Classic: the usual colours"""
    out = out.replace("/*VKNEW*/", VK_CSS, 1)
    if "</head>" in out:
        i = out.rfind("</body>")
        out = out[:i] + ST_CSS + out[i:]
        out = out.replace("</head>", ST_HEAD_JS + "</head>", 1)
    return out


def vk_page():
    ch = [[c, NT_ICON[c], NT_NAMES[c]] for c in NT_CATS]     # the four push topics: only kind, symbol and label, never the name of a topic
    return _vk_look(_vk_fill(VK_PAGE).replace("/*VKCH*/[]", json.dumps(ch, ensure_ascii=False), 1))


def vk_read_page(bag=True):                                  # bag False: a child without the backpack goes back to «More»
    return _vk_look(_vk_fill(VK_READ_PAGE).replace("/*VKBAG*/true", "true" if bag else "false", 1))


# ---- the row in the digital backpack (after «Message in a picture», only for the administrator; «Read a secret text» for the family) ---
VK_ROW_JS = r"""<script>
(function () {
  var hub = document.getElementById("tz-hub"), T = /*VKROW*/{}; if (!hub) return;
  try { Object.assign(I18N.de, T); } catch (e) {}
  /*VKROWS*/[].forEach(function (r) {
    var a = document.createElement("a"), i = document.createElement("span"), x = document.createElement("span"), b = document.createElement("b"),
        s = document.createElement("small"), c = document.createElement("span");
    a.className = "tz-row"; a.id = r[0]; a.href = r[1]; i.className = "ri"; i.textContent = r[2]; x.className = "rt"; c.className = "rc"; c.textContent = "›";
    b.textContent = t(r[3]); s.textContent = t(r[4]);
    x.append(b, s); a.append(i, x, c); hub.appendChild(a);
  });
})();
</script>"""


def _pf_639zzzzzzzzzzzzzm(html, active, page):
    if page is not TAUSCH_PAGE or not VK_PAGE:
        return html
    role, rows = kq_role(), []
    if role == "admin":
        rows.append(["tz-versteck", "/tausch/versteck", "🔏", "Hidden in the channel", "Read a push channel, send sentences and see what is hidden"])
    if role == "admin" or vk_may_read(role, {"files_view"}):         # (who sees this page has the right «files_view»)
        rows.append(["tz-geheim", "/tausch/geheim", "🔑", "Read a secret text", "Paste a message and open it with the password"])
    i = html.rfind("</body>")
    if i < 0 or not rows:
        return html
    tx = {k: _HX_VK[k][0] for r in rows for k in r[3:]}
    js = VK_ROW_JS.replace("/*VKROW*/{}", json.dumps(tx, ensure_ascii=False), 1).replace("/*VKROWS*/[]", json.dumps(rows, ensure_ascii=False), 1)
    return html[:i] + js + html[i:]


PAGE_FILTERS.append(_pf_639zzzzzzzzzzzzzm)

# ---- the manual: one point in the section «Digital backpack» (5 languages) -------------------------------------------------------------
_HELP_VK = {
    "de": ("🔏 Verstecktes im Kanal", "(Mehr → 🎒 Digitaler Rucksack, nur der Administrator): zeigt die Nachrichten eines ntfy-Kanals, die der Server noch hat (meist etwa 12 Stunden), und liest den Ort, den der iPhone-Kurzbefehl unsichtbar im Satz versteckt – mit Punkt auf der Offline-Karte. «📋 Kopierte Nachricht einfügen» liest auch ohne Kanal. Eigene Knöpfe schicken mit einem Tipp ihren Satz und starten damit eine Automation auf dem iPhone; MoveEye wartet etwa 2 Minuten auf die Antwort (Ort, 🔋 Akkustand oder 💬 fester Text). «✍️ Nachricht schreiben»: Satz mit Ort (Karte, Standort von MoveEye, über https auch das Handy) oder geheimem Text (Passwort, stark verschlüsselt), immer mit Vorschau. «📱 Am iPhone einrichten» zeigt die Schritte. Türschlösser nie so schalten: Wer den Kanal kennt, kann auslösen. Kanal, Zahlen, Knöpfe und Passwort stehen nur in diesem Browser: auf jedem Gerät einmal eintragen. Der Ort ist gut versteckt, aber keine starke Verschlüsselung. Oben wählst du den Kanal: «Mein Kanal» oder die vier Push-Themen 🚨 Alarm, ℹ️ Info, 🔋 Gerät und 🛠 Claude (nur ansehen, MoveEye holt sie). Zuerst stehen die drei neusten Nachrichten da, «Mehr zeigen» / «Weniger zeigen» öffnet und schliesst den Rest. «Ausblenden» nimmt eine einzelne Nachricht aus der Liste – nur in MoveEye und nur auf diesem Gerät, auf dem Server bleibt sie; 6 Sekunden lang geht «Rückgängig». Alles Weitere steckt in den Gruppen Senden, Lesen und Einrichten."),
    "en": ("🔏 Hidden in the channel", "(More → 🎒 Digital backpack, administrator only): shows the messages of an ntfy channel that the server still has (mostly about 12 hours) and reads the place that the iPhone shortcut hides invisibly in the sentence – with a point on the offline map. “📋 Paste a copied message” reads without a channel too. Your own buttons send their sentence with one tap and so start an automation on the iPhone; MoveEye waits about 2 minutes for the answer (place, 🔋 battery level or 💬 fixed text). “✍️ Write a message”: a sentence with a place (map, location of MoveEye, over https also the phone) or a secret text (password, strongly encrypted), always with a preview. “📱 Set up on the iPhone” shows the steps. Never switch door locks this way: whoever knows the channel can set it off. Channel, numbers, buttons and password are only in this browser: enter them once on every device. The place is well hidden, but no strong encryption. At the top you choose the channel: “My channel” or the four push topics 🚨 Alarm, ℹ️ Info, 🔋 Device and 🛠 Claude (only to look at, MoveEye fetches them). First you see the three newest messages, “Show more” / “Show less” opens and closes the rest. “Hide message” takes a single message off the list – only in MoveEye and only on this device, it stays on the server; for 6 seconds you can “Undo”. Everything else is in the groups Send, Read and Set up."),
    "fr": ("🔏 Caché dans le canal", "(Plus → 🎒 Sac à dos numérique, administrateur seulement) : montre les messages d’un canal ntfy que le serveur a encore (en général environ 12 heures) et lit le lieu que le raccourci iPhone cache de façon invisible dans la phrase – avec un point sur la carte hors ligne. « 📋 Coller un message copié » lit aussi sans canal. Tes propres boutons envoient leur phrase d’une seule touche et lancent ainsi une automatisation sur l’iPhone ; MoveEye attend la réponse environ 2 minutes (lieu, 🔋 batterie ou 💬 texte fixe). « ✍️ Écrire un message » : une phrase avec un lieu (carte, emplacement de MoveEye, en https aussi le téléphone) ou un texte secret (mot de passe, chiffrement fort), toujours avec aperçu. « 📱 Configurer sur l’iPhone » montre les étapes. Ne jamais commander ainsi des serrures : qui connaît le canal peut déclencher. Le canal, les nombres, les boutons et le mot de passe sont seulement dans ce navigateur : à saisir une fois sur chaque appareil. Le lieu est bien caché, mais pas un chiffrement fort. En haut, tu choisis le canal : « Mon canal » ou les quatre sujets push 🚨 Alarme, ℹ️ Info, 🔋 Appareil et 🛠 Claude (seulement à regarder, MoveEye les récupère). D’abord les trois messages les plus récents, « Afficher plus » / « Afficher moins » ouvre et ferme le reste. « Masquer » retire un seul message de la liste – seulement dans MoveEye et sur cet appareil, il reste sur le serveur ; on peut annuler pendant 6 secondes. Tout le reste est dans les groupes Envoyer, Lire et Configurer."),
    "it": ("🔏 Nascosto nel canale", "(Altro → 🎒 Zaino digitale, solo l’amministratore): mostra i messaggi di un canale ntfy che il server ha ancora (di solito circa 12 ore) e legge il luogo che il comando rapido dell’iPhone nasconde in modo invisibile nella frase – con un punto sulla mappa offline. «📋 Incollare un messaggio copiato» legge anche senza canale. I tuoi pulsanti inviano la loro frase con un tocco e avviano così un’automazione sull’iPhone; MoveEye attende la risposta circa 2 minuti (luogo, 🔋 batteria o 💬 testo fisso). «✍️ Scrivere un messaggio»: una frase con un luogo (mappa, posizione di MoveEye, con https anche il telefono) o un testo segreto (password, cifratura forte), sempre con anteprima. «📱 Configurare sull’iPhone» mostra i passi. Mai comandare così le serrature: chi conosce il canale può attivare. Canale, numeri, pulsanti e password sono solo in questo browser: da inserire una volta su ogni dispositivo. Il luogo è ben nascosto, ma non è una cifratura forte. In alto scegli il canale: «Il mio canale» o i quattro temi push 🚨 Allarme, ℹ️ Info, 🔋 Dispositivo e 🛠 Claude (solo da guardare, li preleva MoveEye). Prima vedi i tre messaggi più recenti, «Mostra altro» / «Mostra meno» apre e chiude il resto. «Nascondi» toglie un singolo messaggio dall’elenco – solo in MoveEye e solo su questo dispositivo, sul server resta; per 6 secondi si può annullare. Tutto il resto è nei gruppi Invia, Leggi e Configurare."),
    "rm": ("🔏 Zuppà en il chanal", "(Dapli → 🎒 Satgados digital, mo l’administratur): mussa ils messadis d’in chanal ntfy ch’il server ha anc (per ordinari var 12 uras) e legia il lieu ch’il cumond curt da l’iPhone zuppa nunvisiblamain en la frasa – cun in punct sin la charta offline. «📋 Encollar in messadi copià» legia era senza chanal. Tes agens buttuns tramettan lur frasa cun in tutg e lantschan uschia in’automatisaziun sin l’iPhone; MoveEye spetga la resposta var 2 minutas (lieu, 🔋 accu u 💬 text fix). «✍️ Scriver in messadi»: ina frasa cun in lieu (charta, lieu da MoveEye, cun https era il telefonin) u in text secret (pled-clav, criptadi ferma), adina cun prevista. «📱 Endrizzar sin l’iPhone» mussa ils pass. Mai cumandar uschia serras: tgi che enconuscha il chanal po lantschar. Il chanal, ils numers, ils buttuns ed il pled-clav èn mo en quest navigatur: endatar ina giada sin mintga apparat. Il lieu è bain zuppà, ma betg ina criptadi ferma. Sura tschernas ti il chanal: «Mes chanal» u ils quatter temas push 🚨 Alarm, ℹ️ Info, 🔋 Apparat e 🛠 Claude (mo per guardar, MoveEye als retira). L’emprim vesas ti ils trais messadis ils pli novs, «Mussar dapli» / «Mussar damain» avra e serra il rest. «Zuppentar» prenda in singul messadi or da la glista – mo en MoveEye e mo sin quest apparat, sin il server resta el; durant 6 secundas pos ti revocar. Tut l’auter è en las gruppas Trametter, Leger e Configurar."),
}
_HELP_VK_READ = {
    "de": ("🔑 Geheimen Text lesen", "(Mehr → 🎒 Digitaler Rucksack, Administrator und Familie): die ganze Nachricht einfügen, Passwort eingeben, lesen. Ohne Kanal und ohne Orte; Text und Passwort bleiben auf dem Gerät."),
    "en": ("🔑 Read a secret text", "(More → 🎒 Digital backpack, administrator and family): paste the whole message, enter the password, read. Without the channel and without places; text and password stay on the device."),
    "fr": ("🔑 Lire un texte secret", "(Plus → 🎒 Sac à dos numérique, administrateur et famille) : coller tout le message, saisir le mot de passe, lire. Sans canal et sans lieux ; le texte et le mot de passe restent sur l’appareil."),
    "it": ("🔑 Leggere un testo segreto", "(Altro → 🎒 Zaino digitale, amministratore e famiglia): incollare tutto il messaggio, inserire la password, leggere. Senza canale e senza luoghi; testo e password restano sul dispositivo."),
    "rm": ("🔑 Leger in text secret", "(Dapli → 🎒 Satgados digital, administratur e famiglia): encollar l’entir messadi, endatar il pled-clav, leger. Senza chanal e senza lieus; text e pled-clav restan sin l’apparat."),
}


def _help_vk(doc, lang, tab=None):
    h_, x_ = (tab or _HELP_VK)[lang]
    i = doc.find('<section id="tausch"')
    k = doc.find("</section>", i)
    if i < 0 or k < 0 or h_ in doc:
        return doc
    j = doc.rfind("</ul>", i, k)
    item = f"<b>{h_}</b> {x_}"
    return doc[:j] + "<li>" + item + "</li>" + doc[j:] if j > 0 else doc[:k] + "<p>" + item + "</p>" + doc[k:]


_hp_en_vk = HELP_PAGE.find('<div lang="en">')
if _hp_en_vk > 0:
    HELP_PAGE = (_help_vk(_help_vk(HELP_PAGE[:_hp_en_vk], "de"), "de", _HELP_VK_READ) + _help_vk(_help_vk(HELP_PAGE[_hp_en_vk:], "en"), "en", _HELP_VK_READ))
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_vk(_help_vk(HELP_X[_L], _L), _L, _HELP_VK_READ)


def vk_selftest():
    for r_ in ("family", "kid", "custom", "view"):
        for p_ in VK_PATHS:
            assert not role_allows(r_, p_, "GET", {}, {"files_view"}) and not role_allows(r_, p_, "POST", {}, {"files_view"}), (r_, p_)
    assert role_allows("admin", "/api/versteck", "POST", {}) and set(VK_PATHS) <= APPKEY_DENY_PATHS and set(VK_PATHS) <= LOCK_DENY_PATHS
    for p_ in VK_READ_PATHS:                                 # the reading page: family and children, own rights only with the backpack
        assert all(role_allows(r_, p_, "GET", {}) for r_ in ("admin", "family", "kid", "operate")) and role_allows("custom", p_, "GET", {}, {"files_view"})
        assert not any(role_allows(r_, p_, "GET", {}, {"files_view"}) for r_ in ("friend", "view", "guest")) and not role_allows("custom", p_, "GET", {}, {"live"})
        assert not role_allows("family", p_, "POST", {}) and p_ in APPKEY_DENY_PATHS
    assert vk_host("https://ntfy.beispiel.example/") == "ntfy.beispiel.example"
    for bad in ("http://ntfy.sh", "https://ntfy.sh:8443", "https://a@ntfy.sh", "https://ntfy.sh/x", "https://ntfy.sh?x", "https://beispiel.example", "", None, "file:///etc/passwd", "https://127.0.0.1"):
        try:
            vk_host(bad)
        except VkError:
            continue
        raise AssertionError("server accepted: %r" % (bad,))
    m = vk_messages(b'{"event":"open"}\nx\n[1]\n{"event":"message","id":"a","time":5,"message":"alt"}\n{"event":"message","id":"b","time":9,"title":"T","message":"neu"}\n')
    assert [x["message"] for x in m] == ["neu", "alt"] and m[0]["title"] == "T", m
    alt = {k: CFG.get(k) for k in ("notify_url", "notify_type", "ntfy_topics_on")}
    try:                                                     # the push topics: short reasons, only the four kinds
        for url_, typ_, on_, k_, why in (("", "ntfy", True, "alarm", "not set up"), ("https://ntfy.beispiel.example/test-abc", "ntfy", False, "info", "switched off"),
                                         ("https://ntfy.beispiel.example/test-abc", "ntfy", True, "feedback", "invalid"), ("https://ntfy.beispiel.example/test-abc", "ntfy", True, None, "invalid")):
            CFG.update(notify_url=url_, notify_type=typ_, ntfy_topics_on=on_)
            try:
                vk_topic(k_)
            except VkError as e:
                assert why in str(e) and "test-abc" not in str(e), str(e)
                continue
            raise AssertionError("topic accepted: %r" % (k_,))
        assert vk_topic("geraet") == ("https://ntfy.beispiel.example", "test-abc-geraet")
    finally:
        CFG.update(alt)
    if VK_PAGE:                                              # (without the extra ZIP the big literals are empty)
        ks = re.findall(r'KEY\d? = "([^"]+)"', VK_PAGE + VK_READ_PAGE)
        assert len(ks) == 5 and not any(WEB_UI_KEY.match(k) or k.startswith("mw-") for k in ks), "the secrets would be copied to the Pi"
        rp = vk_read_page()
        assert "VKS.unseal" in rp and not any(w in VK_READ_PAGE for w in ("api/versteck", "VK.read", "fetch(", "innerHTML", "console.")) and "root.VK =" not in rp, "the reading page knows no channel and no places"
        assert "innerHTML" not in VK_PAGE and "innerHTML" not in VK_ROW_JS and "console." not in VK_PAGE, "foreign text only as text"
        assert "log_event" not in "".join(str(c) for f in (vk_relay, vk_request, vk_messages) for c in f.__code__.co_names)
    return "«Verstecktes im Kanal»: nur Administrator, nur ntfy mit https, nichts auf dem Pi; Lese-Seite für die Familie ohne Kanal und Orte"


SELFTEST_EXTRA.append(("Hidden in the channel: administrator only, relay addresses, secrets only in the browser (rucksack_versteck)", vk_selftest))
