#@ MoveEye – Teil 639zzzzzzzzzzzzzm: «🔏 Verstecktes im Kanal» im «Digitalen Rucksack» (/tausch/versteck, nur Administrator) – einen ntfy-Kanal
#@   ansehen und den unsichtbar versteckten Ort (Kurzbefehl am iPhone, 48 Nullbreite-Zeichen) gleich lesen, auf der Offline-Karte zeigen,
#@   kopierte Nachrichten lesen, selbst Verstecktes senden. Wird von werkzeuge/bauen.py mit den anderen Teilen zusammengesetzt.
#@ Thema: rucksack, programm
#@ Einstieg: _639zzzzzzzzzzzzzm_routes() (ROUTE_HOOKS: /tausch/versteck, /api/versteck (POST)), _ra_639zzzzzzzzzzzzzm() (ROLE_HOOKS),
#@   _pf_639zzzzzzzzzzzzzm() (PAGE_FILTERS: Zeile im Rucksack), VK_CORE_JS (window.VK: lesen / verstecken), vk_relay()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/versteck_test.py, werkzeuge/schliessen_test.py, vk_selftest
#@ Entscheide: Besitzer 22.12.2026 12:06 (Codewort): Kanal und geheime Zahlen nur im Browser; nur was der Server hat, MoveEye speichert
#@   nichts; nur Administrator; Ort auf der Karte, kopierte Nachricht einfügen, selbst senden (Ort: Karte, MoveEye-Gerät, Handy nur mit https)
# ----------------------------------------------------------------------------
# Format (genau wie der Kurzbefehl des Besitzers): (Breite + geheime Zahl A) × 10000 und (Länge + geheime Zahl B) × 10000, je gerundet,
#   zusammen 12 Ziffern; jede Ziffer 4 Bit; 0 = U+200B, 1 = U+200C; die 48 Zeichen stehen mitten in einem gewöhnlichen Satz.
#   Das ist gut versteckt, aber KEINE starke Verschlüsselung (steht auch auf der Seite).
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
# ----------------------------------------------------------------------------
import http.client as _vk_http
import ipaddress as _vk_ipaddress
import ssl as _vk_ssl

VK_PATHS = ("/tausch/versteck", "/tausch/versteck/", "/api/versteck")
VK_PORT = 443
VK_MAX = 4_000_000                                           # bytes of one answer
VK_SHOW = 300                                                # the newest messages of the relay
VK_TEXT_MAX = 3800                                           # bytes; ntfy turns longer messages into a file
VK_TIMEOUT = 12
APPKEY_DENY_PATHS.update(VK_PATHS)
LOCK_DENY_PATHS.update(VK_PATHS)


def _ra_639zzzzzzzzzzzzzm(role, path, method, d, perms=None):   # only the administrator (/tausch/ alone would let «files_view» in)
    if role != "admin" and path in VK_PATHS:
        return False
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzzzzzzzm)


class VkError(Exception):
    """a text for the page (English key) - never with the server, the channel or a message in it"""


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


def vk_request(server, topic, text=None):
    """one request to the ntfy server: read what it has (text None) or send one message. -> bytes. Follows no redirect, logs nothing"""
    host = vk_host(server)
    topic = str(topic or "")
    if not re.fullmatch(r"[A-Za-z0-9_-]{1,64}", topic):
        raise VkError("The name of the channel is not valid.")
    con = _VkConn(host, vk_ips(host))
    try:
        if text is None:
            con.request("GET", "/" + topic + "/json?poll=1&since=all", headers={"User-Agent": "MoveEye"})
        else:
            con.request("POST", "/" + topic, body=text.encode("utf-8"),
                        headers={"User-Agent": "MoveEye", "Content-Type": "text/plain; charset=utf-8"})
        r = con.getresponse()
        if r.status != 200:
            raise VkError("The server refused it.")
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


def vk_relay(d):
    """{"action": "poll" | "send", "server", "topic", "text"} -> the answer for the page"""
    a = d.get("action")
    if a == "poll":
        return {"ok": True, "messages": vk_messages(vk_request(d.get("server"), d.get("topic")))}
    if a == "send":
        tx = d.get("text")
        if not isinstance(tx, str) or not tx.strip() or len(tx.encode("utf-8", "replace")) > VK_TEXT_MAX:
            raise VkError("The text is empty or too long.")
        vk_request(d.get("server"), d.get("topic"), tx.encode("utf-8", "replace").decode("utf-8"))
        return {"ok": True}
    raise VkError("invalid value")


def _639zzzzzzzzzzzzzm_routes(app, reply, body):             # /tausch/versteck, /api/versteck (550 calls ROUTE_HOOKS once)
    from flask import Response

    @app.route("/tausch/versteck")
    @app.route("/tausch/versteck/")
    def versteck_page():
        if kq_role() != "admin":
            return sx_err(403, "error")
        return Response(vk_page(), mimetype="text/html", headers={"Cache-Control": "no-store", "Referrer-Policy": "no-referrer"})

    @app.route("/api/versteck", methods=["POST"])
    def api_versteck():
        d = body()
        L = norm_lang(d.get("lang") or CFG.get("lang"))
        if kq_role() != "admin":
            return reply({"ok": False, "error": tr("not allowed for your user", L)}, 403)
        try:
            return reply(vk_relay(d))
        except VkError as e:
            return reply({"ok": False, "error": tr(str(e), L)}, 400)
        except Exception:                                    # nothing of it into the log (the text could name the channel)
            return reply({"ok": False, "error": tr("The server cannot be reached.", L)}, 500)


ROUTE_HOOKS.append(_639zzzzzzzzzzzzzm_routes)

# ---- the format, without the page (werkzeuge/versteck_test.py runs it in node against the reader of the owner) ------------------------
VK_CORE_JS = r"""
(function (root) {
  "use strict";
  const N0 = "\u200b", N1 = "\u200c";
  // «3,1234» or «3.1234» -> number, everything else NaN
  const num = s => { s = String(s == null ? "" : s).trim().replace(",", "."); return /^-?\d{1,3}(\.\d{1,8})?$/.test(s) ? parseFloat(s) : NaN; };
  // the hidden signs: a run of exactly 48 wins (other text may have single ones), otherwise all of them together
  function bits(t) { const R = String(t == null ? "" : t).match(/[\u200b\u200c]+/g) || []; return R.find(r => r.length === 48) || R.join(""); }
  // -> {la, lo} or {none: true} or {err: "incomplete" (n) | "digits" | "secret" | "range"}
  function read(t, a, b) {
    const s = bits(t); if (!s) return {none: true};
    if (s.length !== 48) return {err: "incomplete", n: s.length};
    let y = "";
    for (let i = 0; i < 48; i += 4) { let v = 0; for (let k = 0; k < 4; k++) v = v * 2 + (s[i + k] === N1 ? 1 : 0); if (v > 9) return {err: "digits"}; y += v; }
    if (!isFinite(a) || !isFinite(b)) return {err: "secret"};
    const la = +(y.slice(0, 6) / 1e4 - a).toFixed(4) || 0, lo = +(y.slice(6) / 1e4 - b).toFixed(4) || 0;
    return Math.abs(la) > 90 || Math.abs(lo) > 180 ? {err: "range"} : {la, lo};
  }
  // where the signs go: between two letters near the middle, never inside an emoji or an accented letter
  function gap(C) {
    const join = /^[\u200d\ufe0e\ufe0f\u20e3\p{M}\u{1f3fb}-\u{1f3ff}\u{e0020}-\u{e007f}]$/u, ri = /^[\u{1f1e6}-\u{1f1ff}]$/u, L = /^\p{L}$/u;
    let best = -1, bs = 1e9;
    for (let i = 1; i < C.length; i++) {
      let n = 0; while (n < i && ri.test(C[i - 1 - n])) n++;                   // a flag = two signs: only between whole flags
      if (join.test(C[i]) || C[i - 1] === "\u200d" || (n % 2 && ri.test(C[i]))) continue;
      const s = Math.abs(i - C.length / 2) + (L.test(C[i]) && L.test(C[i - 1]) ? 0 : 1e6);
      if (s < bs) { bs = s; best = i; }
    }
    return best;
  }
  // -> {text} or {err: "secret" | "place" | "numbers" | "short"}
  function hide(t, la, lo, a, b) {
    if (!isFinite(a) || !isFinite(b)) return {err: "secret"};
    if (!isFinite(la) || !isFinite(lo) || Math.abs(la) > 90 || Math.abs(lo) > 180) return {err: "place"};
    const x = Math.round((la + a) * 1e4), y = Math.round((lo + b) * 1e4);
    if (x < 0 || x > 999999 || y < 0 || y > 999999) return {err: "numbers"};
    const C = Array.from(String(t == null ? "" : t).replace(/[\u200b\u200c]/g, "").trim()), i = gap(C);
    if (i < 0) return {err: "short"};
    const z = (String(x).padStart(6, "0") + String(y).padStart(6, "0")).replace(/\d/g, d => (+d).toString(2).padStart(4, "0")).replace(/0/g, N0).replace(/1/g, N1);
    const text = C.slice(0, i).join("") + z + C.slice(i).join(""), r = read(text, a, b);
    return Math.abs(r.la - la) < 1.1e-4 && Math.abs(r.lo - lo) < 1.1e-4 ? {text} : {err: "numbers"};
  }
  root.VK = {num, read, hide};
})(typeof window !== "undefined" ? window : globalThis);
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
.vk-top{display:flex;align-items:center;gap:10px}.vk-top>span{flex:1;min-width:0;color:var(--mut);font-size:13px}.vk-top button{min-height:44px;flex:none}
.vk-m{border-top:1px solid var(--line);padding:10px 0}.vk-m:first-child{border-top:0}
.vk-m small{color:var(--mut)}.vk-t{white-space:pre-wrap;overflow-wrap:anywhere;margin:3px 0}
.vk-p{display:flex;align-items:center;gap:10px;flex-wrap:wrap}.vk-p b{font-variant-numeric:tabular-nums;-webkit-user-select:all;user-select:all}.vk-p button{min-height:44px}
.vk-bad{color:var(--red);font-size:13.5px}.vk-ok{color:var(--grn);font-size:13.5px}
.vk-map{position:relative;height:min(46vh,420px);min-height:240px;border-radius:12px;overflow:hidden;border:1px solid var(--line);background:#e2dfd6;margin:10px 0 0;touch-action:none}
body:not(.light) .vk-map{background:#1d2125}.vk-map>div:first-child{position:absolute;inset:0}
.vk-pre{border:1px solid var(--acc);border-radius:12px;padding:10px 12px;margin-top:10px}
.vk-bub{background:var(--field);border-radius:14px;padding:10px 12px;margin:6px 0;white-space:pre-wrap;overflow-wrap:anywhere}
[hidden]{display:none!important}
</style></head><body>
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
  <h2>🔏 <span data-i18n="Hidden in the channel">Hidden in the channel</span></h2>
  <details class="vk-c" id="vk-set"><summary>⚙️ <span data-i18n="Channel and secret numbers">Channel and secret numbers</span></summary>
    <div class="vk-g">
      <label class="vk-f"><span data-i18n="Server">Server</span><input id="vk-srv" type="url" autocomplete="off" autocapitalize="off" spellcheck="false" placeholder="https://ntfy-me.com"></label>
      <label class="vk-f"><span data-i18n="Channel">Channel</span><input id="vk-top" type="text" autocomplete="off" autocapitalize="off" autocorrect="off" spellcheck="false"></label>
      <label class="vk-f"><span data-i18n="Secret number latitude">Secret number latitude</span><input id="vk-a" type="text" inputmode="decimal" autocomplete="off"></label>
      <label class="vk-f"><span data-i18n="Secret number longitude">Secret number longitude</span><input id="vk-b" type="text" inputmode="decimal" autocomplete="off"></label>
    </div>
    <div class="vk-b"><button type="button" id="vk-save"></button><button type="button" class="sec" id="vk-del"></button></div>
    <div id="vk-smsg" role="status"></div>
    <p class="vk-n" data-i18n="vk-note-store"></p>
  </details>
  <section class="vk-c">
    <div class="vk-top"><span id="vk-st" role="status"></span><button type="button" class="sec" id="vk-re"></button></div>
    <div class="vk-map" id="vk-map" hidden></div>
    <div id="vk-list"></div>
    <div class="vk-b" id="vk-moreb" hidden><button type="button" class="sec" id="vk-more"></button></div>
  </section>
  <details class="vk-c" id="vk-paste"><summary>📋 <span data-i18n="Paste a copied message">Paste a copied message</span></summary>
    <textarea id="vk-in" style="margin-top:8px"></textarea>
    <div class="vk-b"><button type="button" id="vk-go"></button></div>
    <div id="vk-out" role="status" style="margin-top:8px"></div>
    <div class="vk-map" id="vk-map3" hidden></div>
  </details>
  <details class="vk-c" id="vk-send"><summary>📤 <span data-i18n="Send something hidden">Send something hidden</span></summary>
    <label class="vk-f" style="margin-top:8px"><span data-i18n="Visible text">Visible text</span><textarea id="vk-txt" maxlength="800"></textarea></label>
    <div class="vk-f" style="margin-top:8px"><span data-i18n="Place to hide">Place to hide</span></div>
    <div class="vk-b" id="vk-how"></div>
    <div id="vk-qw" hidden style="margin-top:8px"><div><input id="vk-q" type="search" enterkeyhint="search" autocomplete="off"></div></div>
    <div class="vk-map" id="vk-map2" hidden></div>
    <div id="vk-place" role="status" style="margin-top:8px"></div>
    <div class="vk-b"><button type="button" id="vk-look"></button></div>
    <div class="vk-pre" id="vk-pre" hidden></div>
    <div id="vk-smg" role="status" style="margin-top:8px"></div>
  </details>
  <p class="vk-n" data-i18n="vk-note-weak"></p>
</main>
<script>
/*COMMON*/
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
  set("vk-save", t("Save")); set("vk-del", "🗑 " + t("Delete from this browser")); set("vk-re", "↻ " + t("Refresh")); set("vk-more", t("Show more"));
  set("vk-go", "🔎 " + t("Read")); set("vk-look", "👁 " + t("Preview")); id("vk-txt").value = t("All good here, see you later!");
  id("vk-q").placeholder = t("Search a place …");

  // ---- the settings: only in this browser ----
  let S = {};
  const load = () => { try { S = JSON.parse(localStorage.getItem(KEY) || "{}") || {}; } catch (e) { S = {}; } };
  const ready = () => !!(S.server && S.topic), A = () => VK.num(S.a), B = () => VK.num(S.b);
  const fill = () => { id("vk-srv").value = S.server || "https://ntfy-me.com"; id("vk-top").value = S.topic || ""; id("vk-a").value = S.a || ""; id("vk-b").value = S.b || ""; };
  load(); fill(); id("vk-set").open = !ready();
  id("vk-save").onclick = () => {
    let sv = id("vk-srv").value.trim().replace(/\/+$/, ""), tp = id("vk-top").value.trim();
    const m = /^(https:\/\/[^/\s]+)\/([A-Za-z0-9_-]+)\/?$/.exec(tp) || /^(https:\/\/[^/\s]+)\/([A-Za-z0-9_-]+)$/.exec(sv);   // the whole address of the channel in one field
    if (m) { sv = m[1]; tp = m[2]; }
    if (sv && !/^[a-z]+:\/\//i.test(sv)) sv = "https://" + sv;
    if (!/^https:\/\/[A-Za-z0-9.-]+(:\d{1,5})?$/.test(sv)) return say("vk-smsg", t("The server needs an address with https."), true);
    if (!/^[A-Za-z0-9_-]{1,64}$/.test(tp)) return say("vk-smsg", t("The name of the channel is not valid."), true);
    const a = id("vk-a").value.trim(), b = id("vk-b").value.trim();
    if ((a || b) && !(isFinite(VK.num(a)) && isFinite(VK.num(b)))) return say("vk-smsg", t("Both secret numbers are needed, for example 3.1234."), true);
    S = {server: sv, topic: tp, a, b}; WAY = ""; MSG = []; closePre();
    let kept = true; try { localStorage.setItem(KEY, JSON.stringify(S)); } catch (e) { kept = false; }
    fill(); say("vk-smsg", kept ? "✓ " + t("Saved in this browser") : t("This browser saves nothing - it works until you close the page."), !kept);
    if (kept) id("vk-set").open = false; refresh();
  };
  id("vk-del").onclick = () => { try { localStorage.removeItem(KEY); } catch (e) {} S = {}; WAY = ""; MSG = []; TURN++; closePre(); fill(); paint(); say("vk-out", ""); id("vk-map3").hidden = true;
    say("vk-smsg", "✓ " + t("Deleted from this browser")); set("vk-st", t("Enter the channel first.")); id("vk-re").disabled = false; };

  // ---- the way to the server: directly from this browser, otherwise MoveEye fetches it ----
  let WAY = "", MSG = [], SHOW = 15, TURN = 0;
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
  async function poll() {                                      // -> {list} or {error}
    if (WAY !== "pi") {
      let r = null; try { r = await direct("/json?poll=1&since=all"); } catch (e) {}
      if (r) { if (!r.ok) return {error: t("The server refused it.") + " (" + r.status + ")"}; WAY = "direct"; return {list: parse(r.text)}; }
    }
    const j = await viaPi({action: "poll"});
    if (!j.ok) { WAY = ""; return {error: j.error === "connection" ? t("No connection") : j.error || t("The server cannot be reached.")}; }
    WAY = "pi"; return {list: j.messages || []};
  }
  async function refresh() {
    if (!ready()) { set("vk-st", t("Enter the channel first.")); paint(); return; }
    const n = ++TURN; id("vk-re").disabled = true; set("vk-st", "… " + t("Loading"));
    const r = await poll(); if (n !== TURN) return; id("vk-re").disabled = false;
    if (r.error) { set("vk-st", "⚠ " + r.error); return; }
    MSG = r.list; SHOW = 15; paint();
    set("vk-st", (MSG.length ? t("{n} messages").replace("{n}", MSG.length) : t("No messages on the server right now.")) + " · "
      + new Date().toLocaleTimeString("de-CH", {hour: "2-digit", minute: "2-digit"}) + " · " + (WAY === "pi" ? t("fetched by MoveEye") : t("directly from the server")));
  }
  id("vk-re").onclick = refresh; id("vk-more").onclick = () => { SHOW += 15; paint(); };

  // ---- maps: the offline map of MoveEye ----
  const MAPS = {};
  function mapIn(box) {                                         // -> Promise of the map, or null without the offline map
    box = id(box); box.hidden = false;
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
    d.append("📍", el("b", "", fmt(r)));
    if (!inBox(r)) { d.append(el("small", "", t("outside the map of Switzerland"))); return d; }
    const b = el("button", "sec", "🗺 " + t("On the map")); b.type = "button";
    b.onclick = () => { mark(box, r); id(box).scrollIntoView({block: "nearest", behavior: "smooth"}); }; d.append(b); if (open) mark(box, r);
    return d;
  }
  const when = s => { const d = new Date(s * 1000); return s ? d.toLocaleDateString("de-CH", {day: "2-digit", month: "2-digit"}) + " " + d.toLocaleTimeString("de-CH", {hour: "2-digit", minute: "2-digit"}) : ""; };
  function paint() {
    const L = id("vk-list"); L.textContent = ""; let first = true;
    MSG.slice(0, SHOW).forEach(m => {
      const r = VK.read(m.message, A(), B()), c = el("div", "vk-m"); c.append(el("small", "", when(m.time)));
      if (m.title) c.append(el("div", "", m.title)); c.append(el("div", "vk-t", m.message));
      const l = line(r, "vk-map", first && r.la !== undefined && inBox(r)); if (l) { c.append(l); if (r.la !== undefined && inBox(r)) first = false; } L.append(c); });
    if (first) id("vk-map").hidden = true;
    id("vk-moreb").hidden = MSG.length <= SHOW;
  }

  // ---- a copied message ----
  id("vk-go").onclick = () => { const r = VK.read(id("vk-in").value, A(), B()), o = id("vk-out"); o.className = ""; o.textContent = ""; id("vk-map3").hidden = true;
    const l = line(r, "vk-map3", r.la !== undefined && inBox(r)); if (l) o.append(l); else say("vk-out", t("Nothing hidden found."), true);
    if (r.err === "secret") id("vk-set").open = true; };

  // ---- send ----
  let P = null, HOW = "", OUT = "";
  function closePre() { OUT = ""; id("vk-pre").hidden = true; id("vk-pre").textContent = ""; }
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
  id("vk-txt").oninput = closePre;
  id("vk-look").onclick = () => {
    closePre(); say("vk-smg", "");
    if (!ready() || !isFinite(A()) || !isFinite(B())) { id("vk-set").open = true; return say("vk-smg", t("Enter the channel and the two secret numbers first (at the top)."), true); }
    if (!P) return say("vk-smg", t("Choose a place first."), true);
    const h = VK.hide(id("vk-txt").value, P.la, P.lo, A(), B());
    if (h.err) return say("vk-smg", h.err === "short" ? t("Write a normal sentence.") : t("This place cannot be hidden with your secret numbers."), true);
    if (new TextEncoder().encode(h.text).length > 3800) return say("vk-smg", t("The text is empty or too long."), true);
    const r = VK.read(h.text, A(), B()), b = id("vk-pre"); OUT = h.text;
    const y = el("button", "", "📤 " + t("Send now")), n = el("button", "sec", t("Cancel")), w = el("div", "vk-b"); y.type = n.type = "button"; y.id = "vk-yes"; n.onclick = closePre; w.append(y, n);
    b.append(el("small", "", t("This is what everybody sees:")), el("div", "vk-bub", h.text), el("div", "", "🔏 " + t("Hidden in it:") + " " + fmt(r)), el("div", "", "📨 " + t("Goes to:") + " " + S.topic + " · " + S.server.replace("https://", "")), w);
    b.hidden = false; y.onclick = () => send(y); b.scrollIntoView({block: "nearest", behavior: "smooth"});
  };
  async function send(btn) {
    const tx = OUT; if (!tx) return; OUT = ""; btn.disabled = true; say("vk-smg", "… " + t("Sending"));
    if (!WAY) { const q = await poll(); if (q.error) { closePre(); return say("vk-smg", t("Not sent:") + " " + q.error, true); } }   // first find the way: never send twice
    let ok = false, why = "";
    if (WAY === "direct") { try { const r = await direct("", {method: "POST", body: tx}); ok = r.ok; if (!ok) why = t("Not sent:") + " " + t("The server refused it.") + " (" + r.status + ")"; } catch (e) {} }
    else { const j = await viaPi({action: "send", text: tx}); ok = !!j.ok; }
    closePre();
    if (ok) say("vk-smg", "✓ " + t("Sent")); else say("vk-smg", why || t("Not sure if it arrived - look at the messages before you send again."), true);
    refresh();
  }
  refresh();
})();
</script>
</body></html>
"""

# ---- texts (English key: Deutsch, français, italiano, rumantsch) ----------------------------------------------------------------------
_HX_VK = {
    "Hidden in the channel": ("Verstecktes im Kanal", "Caché dans le canal", "Nascosto nel canale", "Zuppà en il chanal"),
    "Read a push channel and see the hidden places": (
        "Einen Push-Kanal lesen und die versteckten Orte sehen", "Lire un canal push et voir les lieux cachés",
        "Leggere un canale push e vedere i luoghi nascosti", "Leger in chanal push e vesair ils lieus zuppads"),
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
        "Gut versteckt, aber keine starke Verschlüsselung: Wer den Trick kennt und genug Nachrichten hat, kann den Ort herausfinden.",
        "Bien caché, mais pas un chiffrement fort : qui connaît l’astuce et a assez de messages peut trouver le lieu.",
        "Ben nascosto, ma non è una cifratura forte: chi conosce il trucco e ha abbastanza messaggi può trovare il luogo.",
        "Bain zuppà, ma betg ina criptadi ferma: tgi che enconuscha il tric ed ha avunda messadis po chattar il lieu."),
    "The server needs an address with https.": ("Der Server braucht eine Adresse mit https.", "Le serveur a besoin d’une adresse en https.",
                                               "Il server ha bisogno di un indirizzo https.", "Il server dovra ina adressa cun https."),
    "The name of the channel is not valid.": ("Der Name des Kanals ist ungültig.", "Le nom du canal n’est pas valable.", "Il nome del canale non è valido.",
                                              "Il num dal chanal n’è betg valaivel."),
    "Both secret numbers are needed, for example 3.1234.": ("Es braucht beide geheimen Zahlen, zum Beispiel 3.1234.", "Il faut les deux nombres secrets, par exemple 3.1234.",
                                                            "Servono entrambi i numeri segreti, per esempio 3.1234.", "I dovra omadus numers secrets, per exempel 3.1234."),
    "Enter the channel first.": ("Trage zuerst den Kanal ein.", "Saisis d’abord le canal.", "Inserisci prima il canale.", "Endatescha l’emprim il chanal."),
    "Enter the channel and the two secret numbers first (at the top).": (
        "Trage zuerst oben den Kanal und die zwei geheimen Zahlen ein.", "Saisis d’abord en haut le canal et les deux nombres secrets.",
        "Inserisci prima in alto il canale e i due numeri segreti.", "Endatescha l’emprim survart il chanal ed ils dus numers secrets."),
    "The server refused it.": ("Der Server hat es abgelehnt.", "Le serveur a refusé.", "Il server ha rifiutato.", "Il server ha refusà."),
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
    "Send something hidden": ("Selbst Verstecktes senden", "Envoyer quelque chose de caché", "Inviare qualcosa di nascosto", "Trametter insatge zuppà"),
    "Visible text": ("Sichtbarer Text", "Texte visible", "Testo visibile", "Text visibel"),
    "Place to hide": ("Ort, der versteckt wird", "Lieu à cacher", "Luogo da nascondere", "Lieu da zuppar"),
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
}
_VK_EN = {"vk-note-store": "Channel and numbers stay in this browser only - enter them once on every device. MoveEye stores none of it.",
          "vk-note-weak": "Well hidden, but no strong encryption: whoever knows the trick and has enough messages can find out the place."}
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
}
hx_register(_HX_VK2)


def vk_page():
    de = {k: v[0] for tab in (_HX_VK, _HX_VK2) for k, v in tab.items()}
    de["File exchange"] = tr("File exchange", "de")
    js = lambda x: json.dumps(x, ensure_ascii=False).replace("</", "<\\/")
    return (render_page(VK_PAGE, "more").replace("/*VKCORE*/", VK_CORE_JS, 1).replace("/*VKDE*/{}", js(de), 1).replace("/*VKEN*/{}", js(_VK_EN), 1))


# ---- the row in the digital backpack (after «Message in a picture», only for the administrator) ----------------------------------------
VK_ROW_JS = r"""<script>
(function () {
  var hub = document.getElementById("tz-hub"), T = /*VKROW*/{}; if (!hub) return;
  try { Object.assign(I18N.de, T); } catch (e) {}
  var a = document.createElement("a"), i = document.createElement("span"), x = document.createElement("span"), b = document.createElement("b"),
      s = document.createElement("small"), c = document.createElement("span");
  a.className = "tz-row"; a.id = "tz-versteck"; a.href = "/tausch/versteck"; i.className = "ri"; i.textContent = "🔏"; x.className = "rt"; c.className = "rc"; c.textContent = "›";
  b.textContent = t("Hidden in the channel"); s.textContent = t("Read a push channel and see the hidden places");
  x.append(b, s); a.append(i, x, c); hub.appendChild(a);
})();
</script>"""


def _pf_639zzzzzzzzzzzzzm(html, active, page):
    if page is not TAUSCH_PAGE or kq_role() != "admin" or not VK_PAGE:
        return html
    i = html.rfind("</body>")
    tx = {k: _HX_VK[k][0] for k in ("Hidden in the channel", "Read a push channel and see the hidden places")}
    return html if i < 0 else html[:i] + VK_ROW_JS.replace("/*VKROW*/{}", json.dumps(tx, ensure_ascii=False), 1) + html[i:]


PAGE_FILTERS.append(_pf_639zzzzzzzzzzzzzm)

# ---- the manual: one point in the section «Digital backpack» (5 languages) -------------------------------------------------------------
_HELP_VK = {
    "de": ("🔏 Verstecktes im Kanal", "(Mehr → 🎒 Digitaler Rucksack, nur der Administrator): zeigt die Nachrichten eines ntfy-Kanals, die der Server noch hat (meist etwa 12 Stunden), und liest den Ort, den der iPhone-Kurzbefehl unsichtbar im Satz versteckt – mit Punkt auf der Offline-Karte. «📋 Kopierte Nachricht einfügen» liest auch ohne Kanal. «📤 Selbst Verstecktes senden»: Satz schreiben, Ort wählen (Karte, Standort von MoveEye, über https auch das Handy), Vorschau ansehen, senden. Kanal und geheime Zahlen stehen nur in diesem Browser: auf jedem Gerät einmal eintragen. Gut versteckt, aber keine starke Verschlüsselung."),
    "en": ("🔏 Hidden in the channel", "(More → 🎒 Digital backpack, administrator only): shows the messages of an ntfy channel that the server still has (mostly about 12 hours) and reads the place that the iPhone shortcut hides invisibly in the sentence – with a point on the offline map. “📋 Paste a copied message” reads without a channel too. “📤 Send something hidden”: write a sentence, choose a place (map, location of MoveEye, over https also the phone), look at the preview, send. Channel and secret numbers are only in this browser: enter them once on every device. Well hidden, but no strong encryption."),
    "fr": ("🔏 Caché dans le canal", "(Plus → 🎒 Sac à dos numérique, administrateur seulement) : montre les messages d’un canal ntfy que le serveur a encore (en général environ 12 heures) et lit le lieu que le raccourci iPhone cache de façon invisible dans la phrase – avec un point sur la carte hors ligne. « 📋 Coller un message copié » lit aussi sans canal. « 📤 Envoyer quelque chose de caché » : écrire une phrase, choisir un lieu (carte, emplacement de MoveEye, en https aussi le téléphone), regarder l’aperçu, envoyer. Le canal et les nombres secrets sont seulement dans ce navigateur : à saisir une fois sur chaque appareil. Bien caché, mais pas un chiffrement fort."),
    "it": ("🔏 Nascosto nel canale", "(Altro → 🎒 Zaino digitale, solo l’amministratore): mostra i messaggi di un canale ntfy che il server ha ancora (di solito circa 12 ore) e legge il luogo che il comando rapido dell’iPhone nasconde in modo invisibile nella frase – con un punto sulla mappa offline. «📋 Incollare un messaggio copiato» legge anche senza canale. «📤 Inviare qualcosa di nascosto»: scrivere una frase, scegliere un luogo (mappa, posizione di MoveEye, con https anche il telefono), guardare l’anteprima, inviare. Canale e numeri segreti sono solo in questo browser: da inserire una volta su ogni dispositivo. Ben nascosto, ma non è una cifratura forte."),
    "rm": ("🔏 Zuppà en il chanal", "(Dapli → 🎒 Satgados digital, mo l’administratur): mussa ils messadis d’in chanal ntfy ch’il server ha anc (per ordinari var 12 uras) e legia il lieu ch’il cumond curt da l’iPhone zuppa nunvisiblamain en la frasa – cun in punct sin la charta offline. «📋 Encollar in messadi copià» legia era senza chanal. «📤 Trametter insatge zuppà»: scriver ina frasa, tscherner in lieu (charta, lieu da MoveEye, cun https era il telefonin), guardar la prevista, trametter. Il chanal ed ils numers secrets èn mo en quest navigatur: endatar ina giada sin mintga apparat. Bain zuppà, ma betg ina criptadi ferma."),
}


def _help_vk(doc, lang):
    h_, x_ = _HELP_VK[lang]
    i = doc.find('<section id="tausch"')
    k = doc.find("</section>", i)
    if i < 0 or k < 0 or h_ in doc:
        return doc
    j = doc.rfind("</ul>", i, k)
    item = f"<b>{h_}</b> {x_}"
    return doc[:j] + "<li>" + item + "</li>" + doc[j:] if j > 0 else doc[:k] + "<p>" + item + "</p>" + doc[k:]


_hp_en_vk = HELP_PAGE.find('<div lang="en">')
if _hp_en_vk > 0:
    HELP_PAGE = _help_vk(HELP_PAGE[:_hp_en_vk], "de") + _help_vk(HELP_PAGE[_hp_en_vk:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_vk(HELP_X[_L], _L)


def vk_selftest():
    for r_ in ("family", "kid", "custom", "view"):
        for p_ in VK_PATHS:
            assert not role_allows(r_, p_, "GET", {}, {"files_view"}) and not role_allows(r_, p_, "POST", {}, {"files_view"}), (r_, p_)
    assert role_allows("admin", "/api/versteck", "POST", {}) and set(VK_PATHS) <= APPKEY_DENY_PATHS and set(VK_PATHS) <= LOCK_DENY_PATHS
    assert vk_host("https://ntfy.beispiel.example/") == "ntfy.beispiel.example"
    for bad in ("http://ntfy.sh", "https://ntfy.sh:8443", "https://a@ntfy.sh", "https://ntfy.sh/x", "https://ntfy.sh?x", "https://beispiel.example", "", None, "file:///etc/passwd", "https://127.0.0.1"):
        try:
            vk_host(bad)
        except VkError:
            continue
        raise AssertionError("server accepted: %r" % (bad,))
    m = vk_messages(b'{"event":"open"}\nx\n[1]\n{"event":"message","id":"a","time":5,"message":"alt"}\n{"event":"message","id":"b","time":9,"title":"T","message":"neu"}\n')
    assert [x["message"] for x in m] == ["neu", "alt"] and m[0]["title"] == "T", m
    if VK_PAGE:                                              # (without the extra ZIP the big literals are empty)
        k = re.search(r'const KEY = "([^"]+)"', VK_PAGE).group(1)
        assert not WEB_UI_KEY.match(k) and not k.startswith("mw-"), "the secrets would be copied to the Pi"
        assert "innerHTML" not in VK_PAGE and "innerHTML" not in VK_ROW_JS and "console." not in VK_PAGE, "foreign text only as text"
        assert "log_event" not in "".join(str(c) for f in (vk_relay, vk_request, vk_messages) for c in f.__code__.co_names)
    return "«Verstecktes im Kanal»: nur Administrator, nur ntfy mit https, nichts auf dem Pi"


SELFTEST_EXTRA.append(("Hidden in the channel: administrator only, relay addresses, secrets only in the browser (rucksack_versteck)", vk_selftest))
