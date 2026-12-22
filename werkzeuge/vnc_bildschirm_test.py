#!/usr/bin/env python3
"""Test «🖥 Pi-Bildschirm (VNC)» (Teil 639zzzzzzzzzzzzb, noVNC aus 639zzzzzzzzzzzza).

Nie ein echter VNC-Dienst, nie apt: im PATH liegt ein nachgestelltes «wayvnc» (Python, ein kleiner RFB-3.8-Server ohne Passwort, der
jede Maus-, Tasten- und Zwischenablage-Nachricht in eine Datei schreibt und auf Wunsch eine Pi-Zwischenablage schickt); die
Wayland-Sitzung ist ein Unix-Socket in einem Test-Ordner (MW_TEST_VNC_RUNTIME), «Port 5900 offen» kommt aus einer nachgestellten
/proc/net/tcp (MW_TEST_VNC_PROCNET), die Tastatur aus MW_TEST_VNC_KBD, apt schreibt nur in MW_TEST_APT_LOG.

  A) im eigenen Prozess: Erkennung (Wayland vor X11, X11, kein Desktop, Programm fehlt), Befehl (nur 127.0.0.1:5911, -C eigene
     Datei, -k ch-de, x11vnc -localhost), Sperren (Gast, App-Schlüssel, Host-Modus, ohne Web-Passwort), Einmal-Schein (60 s, nur
     dieser Benutzer, einmal), falsches VNC-Passwort -> nach 5 Mal warten, Installieren nur wayvnc / x11vnc.
  B) über HTTP + WebSocket: Rechte (Gast / Kind / Familie / App-Schlüssel 403), ab Werk aus, ein -> Dienst hört, Protokoll (wer, nie
     das Passwort), fremde Herkunft / ohne Schein abgelehnt, echte Weiterleitung (RFB-Begrüssung kommt durch), aus -> Verbindung zu.
  C) Browser (Playwright, Handy 390 px mit Touch + iPad + Hülle): Seite mit ×, Eintrag unter Mehr › Werkzeuge und Einstellungen ›
     Entwickler, verbinden über noVNC; Gesten mit nachgestellten Touch-Ereignissen (Tippen = links, zwei Finger = rechts, lange
     drücken + ziehen, zwei Finger wischen = Rad, spreizen = Zoom + 1:1), Touchpad-Modus (relativ), Tastaturleiste (Esc, Ctrl+C,
     klebendes Ctrl), Handy-Eingabefeld (ä als Keysym), Zwischenablage in beide Richtungen (mit und ohne Clipboard-API), Vollbild
     (echt und Pseudo-Vollbild wie auf dem iPhone, × immer sichtbar), keine JS-Fehler, keine waagrechte Bildlaufleiste.
     Tastatur offen auf Handy / iPad (Besitzer 21.12.2026): eine schmale Zeile (⌨, Ganz, …, Trennen, ×), Sondertasten halbdurchsichtig
     über dem unteren Bildrand, Zoom 2× beim ersten Mal auf die Stelle des Zeigers (quer: Breite füllen, Besitzer 21.12.2026 20:09), gemerkte Stufe, hoch und quer, Tastatur zu = wie vorher.

  python3 werkzeuge/vnc_bildschirm_test.py [--datei X.py] [--ohne-browser] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import hashlib
import json
import os
import re
import socket
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok
APPKEY = "me_vnctest_0123456789abcdef"
VNC_PW = "vnc-test-pw-7"

FAKE_WAYVNC = r'''#!PY
"""MW_FAKE_VNC: a tiny RFB 3.8 server (security None) that logs what the viewer sends"""
import json, os, socket, struct, sys, threading, time
D = os.path.dirname(os.path.abspath(__file__))
if "--help" in sys.argv:
    print("Usage: wayvnc [options] [address [port]]\n  -C,--config=<path>\n  -S,--socket=<path>\n  -r,--render-cursor\n  -k,--keyboard=<layout>")
    sys.exit(0)
with open(os.path.join(D, "args.json"), "w") as f:
    json.dump({"argv": sys.argv[1:], "wd": os.environ.get("WAYLAND_DISPLAY"), "rd": os.environ.get("XDG_RUNTIME_DIR")}, f)
if os.path.exists(os.path.join(D, "fail")):
    sys.stderr.write("ERROR: Failed to connect to the wayland display\n"); sys.exit(1)
addr, port = sys.argv[-2], int(sys.argv[-1])
LOG = os.environ.get("MW_FAKE_VNC_LOG") or os.path.join(D, "events.jsonl")
W, H = 640, 400
def log(d):
    with open(LOG, "a") as f:
        f.write(json.dumps(d) + "\n")
def exact(c, n):
    b = b""
    while len(b) < n:
        x = c.recv(n - len(b))
        if not x:
            raise OSError("closed")
        b += x
    return b
def client(c):
    try:
        c.sendall(b"RFB 003.008\n"); exact(c, 12)
        c.sendall(b"\x01\x01"); exact(c, 1); c.sendall(struct.pack(">I", 0))
        exact(c, 1)
        name = b"fake-pi"
        c.sendall(struct.pack(">HH", W, H) + bytes([32, 24, 0, 1]) + struct.pack(">HHH", 255, 255, 255) + bytes([16, 8, 0, 0, 0, 0])
                  + struct.pack(">I", len(name)) + name)
        log({"t": "hello"})
        bpp = 4; c.settimeout(0.2)
        while True:
            cut = os.path.join(D, "cut.txt")
            if os.path.exists(cut):
                txt = open(cut, "rb").read(); os.remove(cut)
                c.sendall(b"\x03\x00\x00\x00" + struct.pack(">I", len(txt)) + txt); log({"t": "servercut"})
            try:
                ty = exact(c, 1)[0]
            except socket.timeout:
                continue
            c.settimeout(None)
            if ty == 0:
                pf = exact(c, 19); bpp = max(1, pf[3] // 8)
            elif ty == 2:
                _p, n = struct.unpack(">BH", exact(c, 3)); exact(c, 4 * n)
            elif ty == 3:
                inc, x, y, w, h = struct.unpack(">BHHHH", exact(c, 9))
                if not inc:
                    c.sendall(b"\x00\x00" + struct.pack(">H", 1) + struct.pack(">HHHHi", 0, 0, W, H, 0) + b"\x40" * (W * H * bpp))
            elif ty == 4:
                down, _p, ks = struct.unpack(">BHI", exact(c, 7)); log({"t": "key", "down": down, "ks": ks})
            elif ty == 5:
                m, x, y = struct.unpack(">BHH", exact(c, 5)); log({"t": "ptr", "m": m, "x": x, "y": y})
            elif ty == 6:
                exact(c, 3); n = struct.unpack(">i", exact(c, 4))[0]
                data = exact(c, abs(n)); log({"t": "cut", "ext": n < 0, "text": data.decode("latin-1") if n >= 0 else ""})
            else:
                log({"t": "unknown", "ty": ty}); return
            c.settimeout(0.2)
    except OSError:
        pass
    finally:
        c.close()
s = socket.socket(); s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1); s.bind((addr, port)); s.listen(4)
while True:
    c, _a = s.accept()
    threading.Thread(target=client, args=(c,), daemon=True).start()
'''


def make_env(tmp):
    """fake wayvnc in PATH, a Wayland socket, /proc/net/tcp with 5900 open, keyboard ch-de"""
    b = os.path.join(tmp, "vbin"); os.makedirs(b, exist_ok=True)
    p = os.path.join(b, "wayvnc")
    with open(p, "w") as f:
        f.write(FAKE_WAYVNC.replace("#!PY", "#!" + sys.executable, 1))
    os.chmod(p, 0o755)
    rd = os.path.join(tmp, "run"); os.makedirs(rd, exist_ok=True)
    ws = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    sp = os.path.join(rd, "wayland-0")
    if os.path.exists(sp):
        os.remove(sp)
    ws.bind(sp)
    pn = os.path.join(tmp, "procnet"); os.makedirs(pn, exist_ok=True)
    with open(os.path.join(pn, "tcp"), "w") as f:
        f.write("  sl  local_address rem_address   st\n   0: 00000000:170C 00000000:0000 0A\n")
    kb = os.path.join(tmp, "keyboard")
    with open(kb, "w") as f:
        f.write('XKBMODEL="pc105"\nXKBLAYOUT="ch"\nXKBVARIANT="de"\n')
    env = {"PATH": b + os.pathsep + os.environ.get("PATH", ""), "MW_TEST_VNC_RUNTIME": rd, "MW_TEST_VNC_PROCNET": pn, "MW_TEST_VNC_KBD": kb,
           "MW_TEST_VNC_X11": os.path.join(tmp, "nox11"), "MW_TEST_APT_LOG": os.path.join(tmp, "apt.log"),
           "MW_FAKE_VNC_LOG": os.path.join(b, "events.jsonl")}
    return b, env, ws


def events(b):
    try:
        return [json.loads(x) for x in open(os.path.join(b, "events.jsonl")).read().splitlines() if x.strip()]
    except OSError:
        return []


def port_free(port=5911):
    with socket.socket() as s:
        try:
            s.bind(("127.0.0.1", port)); return True
        except OSError:
            return False


TEIL_A = r'''
import json, os, sys, time
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_vnc_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, V = ns["CFG"], ns["VNC"]
T = os.environ["KI_TMP"]
class G: pass
def g(role="admin", user="admin", appkey=None):
    x = G(); x.role = role; x.user = user
    if appkey: x.appkey = appkey
    return x
ok(C["vnc_on"] is False and ns["DEFAULTS"]["vnc_on"] is False, "ab Werk aus")
d = ns["vnc_detect"]()
ok(d["session"] == "wayland" and d["prog"] == "wayvnc" and d["path"].endswith("wayvnc") and d["system_vnc"], "Wayland erkannt, wayvnc da, Port 5900 offen gemeldet (%s)" % d)
cmd, env = ns["vnc_cmd"](d)
cfg = open(cmd[cmd.index("-C") + 1]).read()
ok(cmd[-2:] == ["127.0.0.1", "5911"] and "-k" in cmd and cmd[cmd.index("-k") + 1] == "ch-de" and "-r" in cmd and "-S" in cmd
   and "address=127.0.0.1" in cfg and "enable_auth=false" in cfg and env["WAYLAND_DISPLAY"] == "wayland-0", "wayvnc: nur 127.0.0.1:5911, eigene Datei, Tastatur ch-de (%s)" % cmd)
# X11 only when there is no Wayland socket
os.makedirs(os.path.join(T, "x11"), exist_ok=True); open(os.path.join(T, "x11", "X0"), "w").close(); os.makedirs(os.path.join(T, "leer"), exist_ok=True)
rt = os.environ["MW_TEST_VNC_RUNTIME"]; os.environ["MW_TEST_VNC_RUNTIME"] = os.path.join(T, "leer"); os.environ["MW_TEST_VNC_X11"] = os.path.join(T, "x11")
d2 = ns["vnc_detect"]()
c2, e2 = ns["vnc_cmd"](dict(d2, path="/usr/bin/x11vnc"))
ok(d2["session"] == "x11" and d2["display"] == ":0" and d2["prog"] == "x11vnc" and "-localhost" in c2 and c2[c2.index("-rfbport") + 1] == "5911"
   and e2["DISPLAY"] == ":0", "X11: x11vnc -localhost -rfbport 5911 (%s)" % c2)
os.environ["MW_TEST_VNC_X11"] = os.path.join(T, "nichts")
d3 = ns["vnc_detect"]()
s3 = ns["vnc_state"]("de")
ok(d3["session"] == "" and s3["session"] == "" and ns["vnc_set"](True, "admin", "de") == (False, "Auf dem Pi läuft kein Desktop.") and C["vnc_on"] is False,
   "kein Desktop: einschalten abgelehnt, mit Grund")
os.environ["MW_TEST_VNC_RUNTIME"] = rt
# rights
C["web_password"] = "x-test-pw-1"
ok(ns["vnc_guard"](g()) is None, "Administrator mit Web-Passwort: erlaubt")
ok(ns["vnc_guard"](g("view", "gast")) and ns["vnc_guard"](g("custom", "x")) and ns["vnc_guard"](g(appkey="k1")), "Gast / eigene Rechte / App-Schlüssel: gesperrt")
ns["HOST"]["on"] = True
ok(ns["vnc_guard"](g()) == "not available on the host", "Host-Modus (Demo beim Host): gesperrt")
ns["HOST"]["on"] = False
C["web_password"] = ""; C["web_pw_hash"] = ""
ok("web password" in (ns["vnc_guard"](g()) or ""), "ohne Web-Passwort: gesperrt (sonst wäre jeder Administrator)")
C["web_password"] = "x-test-pw-1"
ok(ns["role_allows"]("view", "/vnc", "GET", {}) is False and ns["role_allows"]("family", "/api/vnc", "POST", {}) is False
   and ns["role_allows"]("admin", "/vnc", "GET", {}) is True, "Rollen: nur der Administrator")
ok(ns["appkey_denied"]("/api/vnc", "POST", {}) and ns["appkey_denied"]("/vnc/ws", "GET", None), "App-Schlüssel: /api/vnc und /vnc/ws verboten")
# tickets and the VNC password
ok(ns["vnc_ticket"]("admin", "", "1.2.3.4") == (None, "VNC is off"), "Schein nur, wenn VNC läuft")
ok(ns["vnc_set"](True, "admin", "de")[0] and ns["vnc_listening"](), "einschalten: der Dienst hört auf 127.0.0.1:5911")
ok(ns["vnc_pw_set"]("kurz", "admin")[0] is False and ns["vnc_pw_set"]("Grüezi-123", "admin")[0] is False, "Passwort: zu kurz / Umlaute abgelehnt")
ok(ns["vnc_pw_set"]("geheim-123", "admin")[0] and C["vnc_pw_hash"].startswith("pbkdf2$") and "geheim" not in json.dumps(C), "Passwort: nur ein Hash")
for _i in range(5):
    r5 = ns["vnc_ticket"]("admin", "falsch", "9.9.9.9")
ok(r5 == (None, "wrong VNC password") and ns["vnc_ticket"]("admin", "geheim-123", "9.9.9.9")[0] is None, "5 falsche Passwörter: diese Adresse wartet")
tk, _e = ns["vnc_ticket"]("admin", "geheim-123", "1.2.3.4")
ok(tk and not ns["vnc_ticket_take"](tk, "andere") and not ns["vnc_ticket_take"](tk, "admin"), "Schein nur für diesen Benutzer (und danach weg)")
tk, _e = ns["vnc_ticket"]("admin", "geheim-123", "1.2.3.4")
ok(ns["vnc_ticket_take"](tk, "admin") and not ns["vnc_ticket_take"](tk, "admin"), "Schein gilt genau einmal")
tk, _e = ns["vnc_ticket"]("admin", "geheim-123", "1.2.3.4"); V["tickets"][tk]["t"] -= 61
ok(not ns["vnc_ticket_take"](tk, "admin"), "Schein nach 60 s abgelaufen")
ok(ns["vnc_install"]("bash", "admin") == (False, "unknown package"), "installieren: nur wayvnc / x11vnc")
ok(ns["vnc_install"]("wayvnc", "admin")[0], "installieren: wayvnc gestartet")
t0 = time.time()
while V["job"]["state"] == "running" and time.time() - t0 < 10:
    time.sleep(0.1)
ok(V["job"]["ok"] and open(os.environ["MW_TEST_APT_LOG"]).read().strip() == "wayvnc", "installieren: apt-get install wayvnc (nachgestellt)")
ok(ns["vnc_set"](False, "admin", "de")[0] and not ns["vnc_listening"](), "ausschalten: Dienst weg")
log = open(ns["LOG_FILE"], encoding="utf-8").read()
ok("VNC: switched on by admin" in log and "VNC: switched off by admin" in log and "VNC: password set by admin" in log and "geheim-123" not in log,
   "Protokoll: wer ein / aus / Passwort, nie das Passwort")
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: Erkennung, Befehl, Sperren, Schein, Passwort, Installieren", flush=True)
    b, env_v, ws = make_env(os.path.join(tmp, "a"))
    env = dict(K.env_for(tmp, os.path.join(tmp, "ahome")), KI_HIER=HIER, KI_TMP=os.path.join(tmp, "a"), **env_v)
    env["PATH"] = env_v["PATH"]
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=300)
    ws.close()
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stdout or "")[-2000:], (p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


def ws_open(base, path, origin, user="admin", pw=K.PW, proto="binary"):
    """a raw WebSocket handshake -> (status line, socket)"""
    host = base.split("//", 1)[1]
    h, p = host.split(":")
    s = socket.create_connection((h, int(p)), timeout=10)
    key = base64.b64encode(os.urandom(16)).decode()
    req = ("GET %s HTTP/1.1\r\nHost: %s\r\nUpgrade: websocket\r\nConnection: Upgrade\r\nSec-WebSocket-Key: %s\r\nSec-WebSocket-Version: 13\r\n"
           "Sec-WebSocket-Protocol: %s\r\nAuthorization: Basic %s\r\n%s\r\n"
           % (path, host, key, proto, base64.b64encode((user + ":" + pw).encode()).decode(), ("Origin: %s\r\n" % origin) if origin else ""))
    s.sendall(req.encode())
    resp = b""
    while b"\r\n\r\n" not in resp and len(resp) < 8192:
        x = s.recv(4096)
        if not x:
            break
        resp += x
    head, _x, rest = resp.partition(b"\r\n\r\n")
    return head.decode("latin-1"), s, rest


def ws_read(s, rest, n=12, t=5):
    """the payload of binary frames until n bytes"""
    s.settimeout(t); buf = rest; out = b""
    end = time.time() + t
    while len(out) < n and time.time() < end:
        while len(buf) >= 2:
            ln = buf[1] & 0x7F; i = 2
            if ln == 126:
                ln = int.from_bytes(buf[2:4], "big"); i = 4
            if len(buf) < i + ln:
                break
            out += buf[i:i + ln]; buf = buf[i + ln:]
        if len(out) >= n:
            break
        try:
            x = s.recv(65536)
        except socket.timeout:
            break
        if not x:
            break
        buf += x
    return out


def wait_ev(b, f, s=8):
    t0 = time.time()
    while time.time() - t0 < s:
        ev = events(b)
        if f(ev):
            return ev
        time.sleep(0.1)
    return events(b)


KB_LAYOUT_JS = r"""() => { const q = s => { const r = document.querySelector(s).getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; };
  const c = document.querySelector('#vnc-screen canvas').getBoundingClientRect(), V = MWVNC, kb = document.querySelector('#vnc-keys button');
  const bg = getComputedStyle(kb).backgroundColor, m = bg.match(/rgba?\(([^)]+)\)/), a = m && m[1].split(',').length > 3 ? parseFloat(m[1].split(',')[3]) : 1;
  return {kb: document.getElementById('vnc-wrap').classList.contains('vnc-kb'), bar: document.querySelector('.vnc-bar').getBoundingClientRect().height,
    vis: Array.from(document.querySelectorAll('.vnc-bar > *')).filter(e => e.offsetParent !== null && e.getBoundingClientRect().width > 0).map(e => e.id),
    keys: q('#vnc-keys'), view: q('#vnc-view'), wrap: q('#vnc-wrap'), alpha: a, fg: getComputedStyle(kb).color, Z: V.Z,
    ptr: [c.left + V.ux * c.width, c.top + V.uy * c.height], cw: c.width}; }"""

TOUCH_JS = r"""
window.__tp = function (type, pts) {
  const el = document.getElementById("vnc-touch");
  const mk = (p, i) => new Touch({identifier: i, target: el, clientX: p[0], clientY: p[1], radiusX: 5, radiusY: 5, force: 1});
  const all = pts.map(mk);
  const ev = new TouchEvent(type, {touches: type === "touchend" ? [] : all, targetTouches: type === "touchend" ? [] : all,
                                   changedTouches: all, bubbles: true, cancelable: true});
  el.dispatchEvent(ev);
};
"""


def teil_bc(datei, tmp, browser, bilder):
    print("B) über HTTP + WebSocket" + (" · C) Browser" if browser else ""), flush=True)
    b, env_v, ws_sock = make_env(os.path.join(tmp, "b"))
    keep = dict(os.environ)
    os.environ.update(env_v)
    cfg = {"armed": False,
           "users": [{"name": "gast", "hash": K.pwhash("gast-pw-123"), "role": "view"}, {"name": "kind", "hash": K.pwhash("kind-pw-123"), "role": "kid"},
                     {"name": "familie", "hash": K.pwhash("familie-pw-123"), "role": "family"}],
           "app_keys": [{"id": "abc123", "name": "test", "h": hashlib.sha256(("mw-appkey|" + APPKEY).encode()).hexdigest(), "scope": ""}]}
    try:
        p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    finally:
        os.environ.clear(); os.environ.update(keep)
    logf = os.path.join(tmp, "bcfg", "motionwatch.log")
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c, r = api("/api/vnc?lang=de")
        ok(c == 200 and r["on"] is False and r["session"] == "wayland" and r["have"] and r["system_vnc"] and not r["blocked"],
           "GET /api/vnc: ab Werk aus, Wayland, wayvnc da, Hinweis Port 5900 (%s)" % {k: r.get(k) for k in ("on", "session", "have", "system_vnc", "blocked")})
        codes = []
        for u, pw in (("gast", "gast-pw-123"), ("kind", "kind-pw-123"), ("familie", "familie-pw-123")):
            codes.append(api("/api/vnc", {"action": "on"}, u, pw)[0]); codes.append(api("/api/vnc?lang=de", None, u, pw)[0])
            rq = __import__("urllib.request").request.Request(base + "/vnc", headers={"Authorization": "Basic " + base64.b64encode((u + ":" + pw).encode()).decode()})
            try:
                codes.append(op.open(rq, timeout=20).status)
            except Exception as e:
                codes.append(getattr(e, "code", 0))
        import urllib.request as ur
        for path, data in (("/api/vnc", b'{"action": "on"}'), ("/vnc/novnc.js", None)):
            rq = ur.Request(base + path, data=data, headers={"X-MoveEye-Key": APPKEY, "Content-Type": "application/json"})
            try:
                codes.append(op.open(rq, timeout=20).status)
            except ur.HTTPError as e:
                codes.append(e.code)
        ok(all(x == 403 for x in codes) and not events(b) and not os.path.exists(os.path.join(b, "args.json")),
           "Gast / Kind / Familie / App-Schlüssel: 403, nichts gestartet (%s)" % codes)
        c, r = api("/api/vnc", {"action": "on", "lang": "de"})
        ok(c == 200 and r["on"] and r["running"] and r["listening"], "einschalten: Dienst läuft und hört (%s)" % r.get("error"))
        a_ = json.load(open(os.path.join(b, "args.json")))
        ok(a_["argv"][-2:] == ["127.0.0.1", "5911"] and a_["wd"] == "wayland-0", "Dienst nur auf 127.0.0.1:5911 (%s)" % a_["argv"])
        c, r = api("/api/vnc", {"action": "pw", "pw": VNC_PW})
        ok(c == 200 and r["pw_set"], "VNC-Passwort gesetzt")
        c, r = api("/api/vnc", {"action": "ticket", "pw": "falsch", "lang": "de"})
        ok(c == 400 and r.get("error") == "falsches VNC-Passwort" and not r.get("ticket"), "falsches VNC-Passwort: kein Schein")
        c, r = api("/api/vnc", {"action": "ticket", "pw": VNC_PW}); tk = r.get("ticket")
        hd, s, _rest = ws_open(base, "/vnc/ws?t=" + tk, "http://boese.example")
        ok(" 403" in hd.splitlines()[0], "fremde Herkunft (anderer Web-Seite): abgelehnt (%s)" % hd.splitlines()[0]); s.close()
        hd, s, _rest = ws_open(base, "/vnc/ws", base)
        ok(" 403" in hd.splitlines()[0], "ohne Schein: abgelehnt"); s.close()
        hd, s, rest = ws_open(base, "/vnc/ws?t=" + tk, base)
        hello = ws_read(s, rest, 12)
        ok(hd.startswith("HTTP/1.1 101") and "Sec-WebSocket-Protocol: binary" in hd and hello == b"RFB 003.008\n",
           "Weiterleitung: 101 + «binary», RFB-Begrüssung des Dienstes kommt durch (%r)" % hello)
        hd2, s2, _rest = ws_open(base, "/vnc/ws?t=" + tk, base)
        ok(" 403" in hd2.splitlines()[0], "derselbe Schein ein zweites Mal: abgelehnt"); s2.close()
        c, r = api("/api/vnc?lang=de")
        ok(r["conns"] == 1, "eine Verbindung gezählt")
        s.close(); time.sleep(1.5)
        log = open(logf, encoding="utf-8").read() if os.path.exists(logf) else ""
        ok("VNC: switched on by admin" in log and "VNC: admin connected from" in log and "VNC: admin disconnected" in log
           and "VNC: wrong VNC password (admin" in log and VNC_PW not in log, "Protokoll: ein, verbunden, getrennt, falsches Passwort – nie das Passwort")
        if browser:
            teil_c(base, b, bilder, logf)
        c, r = api("/api/vnc", {"action": "off"})
        ok(c == 200 and not r["on"] and not r["running"] and port_free(), "ausschalten: Dienst weg, Port frei")
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()
        ws_sock.close()


def teil_c(base, b, bilder, logf):
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server"])
        # ---- phone: gestures, keyboard, clipboard with the API, pseudo full screen (like an iPhone) ----
        ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme="dark",
                             http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
        ctx.grant_permissions(["clipboard-read", "clipboard-write"], origin=base)
        ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
        ctx.add_init_script("try{localStorage.setItem('mw-tours-seen','[\"live\",\"settings\",\"protect\",\"more\",\"tools\"]');localStorage.setItem('mw-lang','de')}catch(e){}")
        ctx.add_init_script("Object.defineProperty(Element.prototype,'requestFullscreen',{value:undefined,configurable:true});"
                            "Object.defineProperty(Element.prototype,'webkitRequestFullscreen',{value:undefined,configurable:true});"
                            "Object.defineProperty(Document.prototype,'fullscreenEnabled',{get:()=>false,configurable:true});")
        ctx.add_init_script(TOUCH_JS)
        pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("dialog", lambda d: d.accept())
        pg.goto(base + "/tools", wait_until="domcontentloaded"); K.weg(pg)
        ok(pg.locator('a.tli[data-k="vnc"]').count() == 1 and "Pi-Bildschirm (VNC)" in (pg.locator('a.tli[data-k="vnc"]').text_content() or ""),
           "Mehr › Werkzeuge: Eintrag «Pi-Bildschirm (VNC)»")
        html = pg.request.get(base + "/").text()
        ok('["🖥", "Pi screen (VNC)", "/vnc"]' in html, "Einstellungen › Entwickler: Link «Pi-Bildschirm (VNC)» (devExtras)")
        pg.goto(base + "/vnc", wait_until="domcontentloaded"); K.weg(pg)
        pg.wait_for_function("() => window.MWVNC && MWVNC.s && MWVNC.s.listening", timeout=30000)
        txt = pg.inner_text("main")
        ok("Pi-Bildschirm (VNC)" in txt and "VNC läuft" in txt and "Port 5900" in txt and "VNC-Passwort" in txt, "Seite: Titel, «VNC läuft», Hinweis 5900, Passwort")
        pg.screenshot(path=os.path.join(bilder, "vnc_handy_status.png"))
        pg.fill("#vnc-pw", VNC_PW); pg.click("#vnc-connect")
        pg.wait_for_function("() => /verbunden/.test(document.getElementById('vnc-cs').textContent) && document.querySelector('#vnc-screen canvas')", timeout=30000)
        pg.wait_for_timeout(800)
        ok(wait_ev(b, lambda e: any(x["t"] == "hello" for x in e))[-1]["t"] in ("hello", "ptr", "key"), "verbunden über noVNC")
        box = pg.evaluate("() => { const r = document.querySelector('#vnc-screen canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
        cx, cy = box[0] + box[2] / 2, box[1] + box[3] / 2
        n0 = len(events(b))
        def new(f):
            return [x for x in events(b)[n0:] if f(x)]
        # tap = left click at the middle (640 × 400 -> about 320, 200)
        pg.evaluate("([x, y]) => { __tp('touchstart', [[x, y]]); __tp('touchend', [[x, y]]); }", [cx, cy])
        ev = wait_ev(b, lambda e: any(x["t"] == "ptr" and x["m"] == 1 for x in e[n0:]))
        pr = [x for x in ev[n0:] if x["t"] == "ptr"]
        down = [x for x in pr if x["m"] == 1]
        ok(down and abs(down[0]["x"] - 320) <= 6 and abs(down[0]["y"] - 200) <= 6 and pr[-1]["m"] == 0, "Tippen = Linksklick an der Stelle (%s)" % pr[-3:])
        # two fingers tap = right click
        n0 = len(events(b))
        pg.evaluate("([x, y]) => { __tp('touchstart', [[x - 30, y]]); __tp('touchstart', [[x - 30, y], [x + 30, y]]); __tp('touchend', [[x - 30, y], [x + 30, y]]); }", [cx, cy])
        ev = wait_ev(b, lambda e: any(x["t"] == "ptr" and x["m"] == 4 for x in e[n0:]))
        ok(any(x["t"] == "ptr" and x["m"] == 4 for x in ev[n0:]), "zwei Finger tippen = Rechtsklick (Maske 4)")
        # two fingers move up = wheel (scroll down: mask 16)
        n0 = len(events(b))
        pg.evaluate("""([x, y]) => { __tp('touchstart', [[x - 30, y]]); __tp('touchstart', [[x - 30, y], [x + 30, y]]);
          for (let i = 1; i <= 8; i++) __tp('touchmove', [[x - 30, y - 15 * i], [x + 30, y - 15 * i]]); __tp('touchend', [[x - 30, y - 120], [x + 30, y - 120]]); }""", [cx, cy])
        ev = wait_ev(b, lambda e: any(x["t"] == "ptr" and x["m"] in (8, 16) for x in e[n0:]))
        ok(any(x["t"] == "ptr" and x["m"] == 16 for x in ev[n0:]) and not any(x["t"] == "ptr" and x["m"] in (1, 4) for x in ev[n0:]),
           "zwei Finger nach oben wischen = Rad (Maske 16), kein Klick")
        # long press + drag = drag with the left button
        n0 = len(events(b))
        pg.evaluate("([x, y]) => __tp('touchstart', [[x, y]])", [cx - 60, cy])
        pg.wait_for_timeout(700)
        pg.evaluate("([x, y]) => { for (let i = 1; i <= 6; i++) __tp('touchmove', [[x + 20 * i, y]]); __tp('touchend', [[x + 120, y]]); }", [cx - 60, cy])
        ev = wait_ev(b, lambda e: [x["m"] for x in e[n0:] if x["t"] == "ptr"][-1:] == [0] and any(x["t"] == "ptr" and x["m"] == 1 for x in e[n0:]))
        pr = [x for x in ev[n0:] if x["t"] == "ptr"]
        held = [x for x in pr if x["m"] == 1]
        ok(len(held) >= 2 and held[-1]["x"] - held[0]["x"] > 60 and pr[-1]["m"] == 0, "lange drücken + ziehen = Ziehen mit gedrückter Taste (%d Schritte)" % len(held))
        # spread = zoom of the view, 1:1 back
        pg.evaluate("""([x, y]) => { __tp('touchstart', [[x - 20, y]]); __tp('touchstart', [[x - 20, y], [x + 20, y]]);
          for (let i = 1; i <= 8; i++) __tp('touchmove', [[x - 20 - 10 * i, y], [x + 20 + 10 * i, y]]); __tp('touchend', [[x - 100, y], [x + 100, y]]); }""", [cx, cy])
        z = pg.evaluate("() => MWVNC.Z")
        tr_ = pg.evaluate("() => document.querySelector('#vnc-screen canvas').style.transform")
        ok(z > 1.5 and "scale" in tr_ and pg.is_visible("#vnc-z1"), "zwei Finger spreizen = Zoom der Ansicht (%.2f), «1:1» sichtbar" % z)
        # a tap while zoomed: still the right place of the Pi screen
        n0 = len(events(b))
        r2 = pg.evaluate("() => { const r = document.querySelector('#vnc-screen canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
        px, py = r2[0] + r2[2] * 0.5, r2[1] + r2[3] * 0.5
        vr = pg.evaluate("() => { const r = document.getElementById('vnc-view').getBoundingClientRect(); return [r.left, r.top, r.right, r.bottom]; }")
        px, py = min(max(px, vr[0] + 5), vr[2] - 5), min(max(py, vr[1] + 5), vr[3] - 5)
        expx = (px - r2[0]) / r2[2] * 640; expy = (py - r2[1]) / r2[3] * 400
        pg.evaluate("([x, y]) => { __tp('touchstart', [[x, y]]); __tp('touchend', [[x, y]]); }", [px, py])
        ev = wait_ev(b, lambda e: any(x["t"] == "ptr" and x["m"] == 1 for x in e[n0:]))
        dn = [x for x in ev[n0:] if x["t"] == "ptr" and x["m"] == 1]
        ok(dn and abs(dn[0]["x"] - expx) <= 8 and abs(dn[0]["y"] - expy) <= 8, "gezoomt: Tippen trifft die richtige Stelle (%s statt %.0f/%.0f)" % (dn[:1], expx, expy))
        pg.click("#vnc-z1")
        ok(pg.evaluate("() => MWVNC.Z") == 1 and not pg.is_visible("#vnc-z1"), "«1:1» setzt den Zoom zurück")
        # touchpad: relative movement, tap at the pointer
        pg.click("#vnc-mode")
        ok(pg.evaluate("() => MWVNC.mode") == "touchpad" and pg.is_visible("#vnc-cur") and "Touchpad" in pg.inner_text("#vnc-mode"), "Schalter Direkt / Touchpad: Zeiger sichtbar")
        c0 = pg.evaluate("() => [MWVNC.cx, MWVNC.cy]")
        pg.evaluate("([x, y]) => { __tp('touchstart', [[x, y]]); for (let i = 1; i <= 5; i++) __tp('touchmove', [[x + 8 * i, y]]); __tp('touchend', [[x + 40, y]]); }", [box[0] + 20, box[1] + 20])
        c1 = pg.evaluate("() => [MWVNC.cx, MWVNC.cy]")
        n0 = len(events(b))
        pg.evaluate("([x, y]) => { __tp('touchstart', [[x, y]]); __tp('touchend', [[x, y]]); }", [box[0] + 10, box[1] + 10])
        ev = wait_ev(b, lambda e: any(x["t"] == "ptr" and x["m"] == 1 for x in e[n0:]))
        dn = [x for x in ev[n0:] if x["t"] == "ptr" and x["m"] == 1]
        expx = (c1[0] - box[0]) / box[2] * 640
        ok(abs((c1[0] - c0[0]) - 64) < 2 and dn and abs(dn[0]["x"] - expx) <= 6, "Touchpad: Finger 40 px -> Zeiger 64 px, Tippen klickt beim Zeiger (%s)" % dn[:1])
        pg.click("#vnc-mode")
        # keyboard open on a phone (Besitzer 21.12.2026, Variante C): one thin bar, keys over the picture, zoom 2× on the pointer
        pg.evaluate("() => localStorage.removeItem('mw-vnc-kbzoom')")
        r0 = pg.evaluate("() => { const r = document.querySelector('#vnc-screen canvas').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }")
        pg.evaluate("([x, y]) => { __tp('touchstart', [[x, y]]); __tp('touchend', [[x, y]]); }", [r0[0] + r0[2] * 0.85, r0[1] + r0[3] * 0.85])
        pg.wait_for_timeout(200)
        bar0 = pg.evaluate("() => document.querySelector('.vnc-bar').getBoundingClientRect().height")
        z_before = pg.evaluate("() => [MWVNC.Z, MWVNC.tx, MWVNC.ty]")
        pg.click("#vnc-kbd"); pg.set_viewport_size({"width": 390, "height": 500}); pg.wait_for_timeout(500)   # the phone keyboard takes the rest
        L = pg.evaluate(KB_LAYOUT_JS)
        ok(L["kb"] and L["bar"] <= 44 and L["bar"] < bar0 and L["vis"] == ["vnc-kbd", "vnc-zfit", "vnc-more", "vnc-disc", "vnc-x"],
           "Tastatur offen: eine schmale Zeile (%.0f statt %.0f px) mit ⌨, Ganz, …, Trennen, × (%s)" % (L["bar"], bar0, L["vis"]))
        ok(abs(L["keys"][3] - L["view"][3]) <= 2 and L["keys"][1] > L["view"][1] + 40 and L["alpha"] < 0.9 and L["fg"] == "rgb(255, 255, 255)",
           "Sondertasten halbdurchsichtig über dem unteren Bildrand (Tasten %s, Bild %s, Deckkraft %.2f)" % (L["keys"], L["view"], L["alpha"]))
        ok(L["wrap"][3] <= 501 and L["view"][3] - L["view"][1] > 300, "Tastatur offen: Bild füllt die sichtbare Höhe (%s)" % L["view"])
        ok(abs(L["Z"] - 2) < 0.01 and L["view"][0] - 1 <= L["ptr"][0] <= L["view"][2] + 1 and L["view"][1] - 1 <= L["ptr"][1] <= L["keys"][1] + 1,
           "Tastatur offen: beim ersten Mal 2×, die Stelle des Zeigers bleibt über den Sondertasten sichtbar (Zeiger %s)" % L["ptr"])
        pg.screenshot(path=os.path.join(bilder, "vnc_handy_tastatur_hoch.png"))
        n0 = len(events(b))
        pg.evaluate("([x, y]) => { __tp('touchstart', [[x, y]]); __tp('touchend', [[x, y]]); }", L["ptr"])
        ev = wait_ev(b, lambda e: any(x["t"] == "ptr" and x["m"] == 1 for x in e[n0:]))
        dn = [x for x in ev[n0:] if x["t"] == "ptr" and x["m"] == 1]
        ok(dn and abs(dn[0]["x"] - 0.85 * 640) <= 8 and abs(dn[0]["y"] - 0.85 * 400) <= 8, "Tastatur offen, 2×: Tippen trifft weiter die richtige Stelle (%s)" % dn[:1])
        ok(pg.is_visible("#vnc-keys") and all(pg.locator('#vnc-keys [data-k="%s"]' % k).count() == 1
                                                for k in ("esc", "tab", "ctrl", "alt", "left", "up", "down", "right", "enter", "ctrlc", "ctrlv", "paste", "fromPi")),
           "⌨: Sondertasten Esc, Tab, Ctrl, Alt, Pfeile, Enter, Ctrl+C, Ctrl+V, 📋 Einfügen, 📋 Vom Pi")
        n0 = len(events(b))
        pg.click('#vnc-keys [data-k="esc"]'); pg.click('#vnc-keys [data-k="ctrlc"]')
        pg.click('#vnc-keys [data-k="ctrl"]'); pg.click('#vnc-keys [data-k="left"]')
        pg.locator("#vnc-in").focus(); pg.keyboard.insert_text("aä")
        ev = wait_ev(b, lambda e: sum(1 for x in e[n0:] if x["t"] == "key") >= 16)
        ks = [(x["down"], x["ks"]) for x in ev[n0:] if x["t"] == "key"]
        ok(ks[:2] == [(1, 0xff1b), (0, 0xff1b)], "Esc: Keysym ff1b (%s)" % ks[:2])
        ok(ks[2:6] == [(1, 0xffe3), (1, 0x63), (0, 0x63), (0, 0xffe3)], "Ctrl+C: Ctrl gedrückt, c, Ctrl los (%s)" % ks[2:6])
        ok(ks[6:10] == [(1, 0xffe3), (1, 0xff51), (0, 0xff51), (0, 0xffe3)] and not pg.evaluate("() => MWVNC.ctrl"), "klebendes Ctrl + ← (einmal, dann aus)")
        ok((1, 0x61) in ks[10:] and (1, 0xe4) in ks[10:], "Handy-Eingabefeld: a und ä als Keysyms (%s)" % ks[10:])
        # clipboard phone -> Pi (API)
        n0 = len(events(b))
        pg.evaluate("() => navigator.clipboard.writeText('Grüezi\\n')")
        pg.click('#vnc-keys [data-k="paste"]')
        ev = wait_ev(b, lambda e: any(x["t"] == "cut" for x in e[n0:]) and sum(1 for x in e[n0:] if x["t"] == "key") >= 14)
        cut = [x for x in ev[n0:] if x["t"] == "cut"]
        kd = [x["ks"] for x in ev[n0:] if x["t"] == "key" and x["down"]]
        ok(cut and (cut[0]["ext"] or cut[0]["text"] == "Grüezi\n") and kd[:7] == [0x47, 0x72, 0xfc, 0x65, 0x7a, 0x69, 0xff0d],
           "📋 Einfügen: VNC-Zwischenablage + getippt, ü als Keysym, Zeilenende = Enter (%s)" % kd[:8])
        # clipboard Pi -> phone (API)
        with open(os.path.join(b, "cut.txt"), "wb") as f:
            f.write("vom Pi: äöü 42".encode("latin-1"))
        pg.wait_for_function("() => MWVNC.clip === 'vom Pi: äöü 42'", timeout=15000)
        pg.click('#vnc-keys [data-k="fromPi"]'); pg.wait_for_timeout(400)
        ok(pg.evaluate("() => navigator.clipboard.readText()") == "vom Pi: äöü 42", "📋 Vom Pi: Text auf dem Handy in der Zwischenablage")
        # zoom level remembered per device, «Ganz», keyboard closed = as before
        pg.evaluate("""() => { const r = document.getElementById('vnc-view').getBoundingClientRect(), x = r.left + r.width / 2, y = r.top + r.height / 3;
          __tp('touchstart', [[x - 20, y]]); __tp('touchstart', [[x - 20, y], [x + 20, y]]);
          for (let i = 1; i <= 8; i++) __tp('touchmove', [[x - 20 - 2 * i, y], [x + 20 + 2 * i, y]]); __tp('touchend', [[x - 36, y], [x + 36, y]]); }""")
        z_kb = pg.evaluate("() => MWVNC.Z")
        pg.click("#vnc-more"); pg.wait_for_timeout(150)
        ok(pg.is_visible("#vnc-full") and pg.is_visible("#vnc-mode"), "«…»: Vollbild und Direkt / Touchpad erreichbar")
        pg.click("#vnc-more")
        pg.click("#vnc-kbd"); pg.set_viewport_size({"width": 390, "height": 844}); pg.wait_for_timeout(400)
        bar1 = pg.evaluate("() => document.querySelector('.vnc-bar').getBoundingClientRect().height")
        ok(not pg.evaluate("() => document.getElementById('vnc-wrap').classList.contains('vnc-kb')") and not pg.is_visible("#vnc-keys")
           and abs(bar1 - bar0) < 1 and pg.evaluate("() => [MWVNC.Z, MWVNC.tx, MWVNC.ty]") == z_before and pg.is_visible("#vnc-full"),
           "Tastatur zu: zwei Leisten und Ansicht wie vorher (%s)" % pg.evaluate("() => [MWVNC.Z, MWVNC.tx, MWVNC.ty]"))
        saved = pg.evaluate("() => parseFloat(localStorage.getItem('mw-vnc-kbzoom'))")
        ok(z_kb > 2.3 and abs(saved - z_kb) < 0.06, "Zoom-Stufe gemerkt (%.2f -> %s)" % (z_kb, saved))
        pg.click("#vnc-kbd"); pg.set_viewport_size({"width": 390, "height": 500}); pg.wait_for_timeout(400)
        ok(abs(pg.evaluate("() => MWVNC.Z") - saved) < 0.01, "Tastatur wieder offen: die gemerkte Stufe (%s)" % pg.evaluate("() => MWVNC.Z"))
        pg.click("#vnc-zfit"); pg.wait_for_timeout(100)
        ok(pg.evaluate("() => MWVNC.Z") == 1 and pg.evaluate("() => localStorage.getItem('mw-vnc-kbzoom')") == "1", "«Ganz»: zurück auf 1× (gemerkt)")
        pg.click("#vnc-kbd"); pg.set_viewport_size({"width": 390, "height": 844}); pg.wait_for_timeout(300)
        pg.evaluate("() => localStorage.removeItem('mw-vnc-kbzoom')")
        # landscape with the keyboard (844 × 390, keyboard leaves about 190 px)
        pg.set_viewport_size({"width": 844, "height": 390}); pg.wait_for_timeout(300)
        pg.click("#vnc-kbd"); pg.set_viewport_size({"width": 844, "height": 190}); pg.wait_for_timeout(500)
        L = pg.evaluate(KB_LAYOUT_JS)
        ok(L["kb"] and L["bar"] <= 44 and L["view"][3] - L["view"][1] >= 140 and L["view"][1] - 1 <= L["ptr"][1] <= L["keys"][1] + 1
           and abs(L["cw"] - (L["view"][2] - L["view"][0])) < 6 and 1 <= L["Z"] <= 5,
           "quer mit Tastatur: eine Zeile, Bild %.0f px hoch, beim ersten Mal füllt es die Breite (%.0f / %.0f px, %.2f×), Zeiger über den Sondertasten (%s)"
           % (L["view"][3] - L["view"][1], L["cw"], L["view"][2] - L["view"][0], L["Z"], L["ptr"]))
        pg.screenshot(path=os.path.join(bilder, "vnc_handy_tastatur_quer.png"))
        pg.click("#vnc-kbd"); pg.set_viewport_size({"width": 390, "height": 844}); pg.wait_for_timeout(400)
        ok(pg.evaluate("() => [MWVNC.Z, MWVNC.tx, MWVNC.ty]") == z_before, "quer: Tastatur zu = Ansicht wie vorher")
        # pseudo full screen (no Fullscreen API like the iPhone): everything else hidden, × visible and goes back
        pg.click("#vnc-full"); pg.wait_for_timeout(300)
        bx = pg.locator("#vnc-x").bounding_box()
        ok(pg.evaluate("() => document.body.classList.contains('vnc-full')") and not pg.is_visible("header") and not pg.is_visible("#vnc-card")
           and bx and bx["x"] >= 0 and bx["y"] >= 0 and bx["x"] + bx["width"] <= 390 and bx["y"] + bx["height"] <= 844,
           "⛶ Pseudo-Vollbild (iPhone): nur das Pi-Bild, × sichtbar (%s)" % bx)
        vv = pg.locator("#vnc-view").bounding_box()
        ok(vv and vv["height"] > 500, "Vollbild: das Pi-Bild füllt den Bildschirm (%s)" % vv)
        pg.screenshot(path=os.path.join(bilder, "vnc_handy_vollbild.png"))
        pg.click("#vnc-x"); pg.wait_for_timeout(200)
        ok(not pg.evaluate("() => document.body.classList.contains('vnc-full')") and pg.is_visible("#vnc-card") and pg.evaluate("() => !!MWVNC.rfb"),
           "× beendet das Vollbild, die Verbindung bleibt")
        w = pg.evaluate("() => document.documentElement.scrollWidth")
        ok(w <= 390, "Handy: keine waagrechte Bildlaufleiste (%d)" % w)
        pg.screenshot(path=os.path.join(bilder, "vnc_handy_verbunden.png"), full_page=True)
        pg.click("#vnc-disc")
        pg.wait_for_function("() => !MWVNC.rfb", timeout=10000)
        ok(not errs, "Handy: keine JS-Fehler %s" % errs[:2])
        ctx.close()
        # ---- iPad: real full screen API, clipboard without API (fields), inside the MoveEye shell ----
        ctx = br.new_context(viewport={"width": 820, "height": 1180}, device_scale_factor=1, is_mobile=True, has_touch=True, color_scheme="light",
                             http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
        ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
        ctx.add_init_script("try{localStorage.setItem('mw-tours-seen','[\"live\",\"settings\",\"protect\",\"more\",\"tools\"]');localStorage.setItem('mw-lang','de')}catch(e){}")
        ctx.add_init_script("try{Object.defineProperty(Navigator.prototype,'clipboard',{get:()=>undefined,configurable:true})}catch(e){}")
        pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.on("dialog", lambda d: d.accept())
        pg.goto(base + "/vnc", wait_until="domcontentloaded"); K.weg(pg)
        pg.wait_for_function("() => window.MWVNC && MWVNC.s && MWVNC.s.listening", timeout=30000)
        pg.fill("#vnc-pw", VNC_PW); pg.click("#vnc-connect")
        pg.wait_for_function("() => /verbunden/.test(document.getElementById('vnc-cs').textContent)", timeout=30000)
        pg.click("#vnc-kbd"); n0 = len(events(b))
        pg.click('#vnc-keys [data-k="paste"]')
        ok(pg.is_visible("#vnc-clipbox") and pg.is_visible("#vnc-clip-send") and "hineinkleben" in pg.inner_text("#vnc-clip-msg"), "ohne Clipboard-API: Feld zum Hineinkleben")
        pg.fill("#vnc-clip-ta", "xy"); pg.click("#vnc-clip-send")
        ev = wait_ev(b, lambda e: sum(1 for x in e[n0:] if x["t"] == "key" and x["down"]) >= 2)
        ok([x["ks"] for x in ev[n0:] if x["t"] == "key" and x["down"]][:2] == [0x78, 0x79] and not pg.is_visible("#vnc-clipbox"), "Feld: Text auf dem Pi getippt")
        with open(os.path.join(b, "cut.txt"), "wb") as f:
            f.write(b"Pi-Text")
        pg.wait_for_function("() => MWVNC.clip === 'Pi-Text'", timeout=15000)
        pg.click('#vnc-keys [data-k="fromPi"]'); pg.wait_for_timeout(200)
        ok(pg.is_visible("#vnc-clipbox") and pg.input_value("#vnc-clip-ta") == "Pi-Text" and not pg.is_visible("#vnc-clip-send"), "ohne Clipboard-API: Pi-Text markiert zum Kopieren")
        kb_ = pg.locator("#vnc-keys").bounding_box(); cb_ = pg.locator("#vnc-clipbox").bounding_box()
        pg.click("#vnc-clip-close")
        ok(pg.evaluate("() => document.getElementById('vnc-wrap').classList.contains('vnc-kb')") and kb_ and cb_ and kb_["y"] + kb_["height"] <= cb_["y"] + 2,
           "iPad, Tastatur offen: eine Zeile, Sondertasten über dem Feld der Zwischenablage (%s / %s)" % (kb_, cb_))
        pg.screenshot(path=os.path.join(bilder, "vnc_ipad_tastatur.png"))
        pg.click("#vnc-more"); pg.click("#vnc-full"); pg.wait_for_timeout(500)
        real = pg.evaluate("() => !!document.fullscreenElement")
        bx = pg.locator("#vnc-x").bounding_box()
        ok((real or pg.evaluate("() => document.body.classList.contains('vnc-full')")) and bx and bx["y"] >= 0, "iPad: ⛶ Vollbild (%s), × sichtbar" % ("echt" if real else "Pseudo"))
        pg.screenshot(path=os.path.join(bilder, "vnc_ipad_vollbild.png"))
        pg.click("#vnc-x"); pg.wait_for_timeout(300)
        ok(not pg.evaluate("() => !!document.fullscreenElement || document.body.classList.contains('vnc-full')"), "iPad: × beendet das Vollbild")
        pg.click("#vnc-kbd"); pg.wait_for_timeout(200)
        ok(not pg.evaluate("() => document.getElementById('vnc-wrap').classList.contains('vnc-kb')") and pg.is_visible("#vnc-full"), "iPad: Tastatur zu = zwei Leisten wie vorher")
        pg.click("#vnc-disc"); pg.wait_for_function("() => !MWVNC.rfb", timeout=10000)
        # in the MoveEye shell (MWFX frame from Mehr › Werkzeuge)
        pg.goto(base + "/tools", wait_until="domcontentloaded"); K.weg(pg)
        pg.evaluate("() => document.querySelector('a.tli[data-k=\"vnc\"]').click()"); pg.wait_for_timeout(2000)   # its group card may be closed
        fr = next((f for f in pg.frames if "/vnc" in f.url), None)
        ok(fr is not None or pg.url.endswith("/vnc"), "Mehr › Werkzeuge öffnet die Seite (Hülle oder ganze Seite: %s)" % (fr.url if fr else pg.url))
        if fr is not None:
            fr.wait_for_function("() => window.MWVNC && MWVNC.s", timeout=30000)
            ok(pg.locator(".fx-win button").filter(has_text=re.compile("[×✕]")).count() >= 1 or pg.locator(".fx-x").count() >= 1, "Hülle: × der Hülle da")
        pg.screenshot(path=os.path.join(bilder, "vnc_ipad_huelle.png"))
        ok(not errs, "iPad: keine JS-Fehler %s" % errs[:2])
        ctx.close()
        br.close()
    log = open(logf, encoding="utf-8").read() if os.path.exists(logf) else ""
    ok("Grüezi" not in log and "vom Pi" not in log and "Pi-Text" not in log and VNC_PW not in log, "Protokoll: nie die Zwischenablage, nie das Passwort")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei")
    ap.add_argument("--ohne-browser", action="store_true")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "vnc_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
    if not port_free():
        sys.exit("Port 5911 ist belegt – der Test braucht ihn (der Dienst von MoveEye)")
    with tempfile.TemporaryDirectory() as tmp:
        teil_a(datei, tmp)
        teil_bc(datei, tmp, not a.ohne_browser, a.bilder)
    print("Bilder:", a.bilder)
    if FEHLER:
        print("FEHLER (%d):" % len(FEHLER)); [print("  -", f) for f in FEHLER]
        sys.exit(1)
    print("vnc_bildschirm_test: alles gut")


if __name__ == "__main__":
    main()
