#!/usr/bin/env python3
"""Test «📦 Pakete» (Teil 639zzzzzzzzzzzp): zentrale Liste aller optionalen Pakete, «Alle laden» / «Ausgewählte laden».

Nie echtes Internet: die Lade-Funktionen der Pakete werden im Test nachgestellt (gleicher Ablauf wie die echten: Fortschritt im
Download-Wörterbuch, «stop» = anhalten, danach «geladen» oder eine Meldung).

  A) im eigenen Prozess: Liste vollständig (jede Lade-Funktion `def …_download(` in quelle/ ist eingetragen oder begründet
     weggelassen), Stand-Anzeige (✅ / ⬆ / ⬜ / ⏳) über die echten Einträge, Summe und Platzprüfung (zu wenig Platz = kein Start),
     Reihenfolge (Liste, nicht Klick-Reihenfolge), Fehler eines Pakets hält die anderen nicht auf, Pause bei Alarm (anhalten,
     danach weiter), Abbrechen, Hinweis nach der Erst-Einrichtung genau einmal (Umzug: eingerichtete Geräte ohne Hinweis), Texte
     in 5 Sprachen, Selbsttest-Funktion.
  B) über HTTP: Rechte (Familie / Gast / Kind / App-Schlüssel 403), Stand, nichts zu laden = 400, Hinweis «brief» genau einmal;
     --browser: Einstellungen › Pakete (Handy 390 px + iPad), Gruppen eingeklappt, Hinweis oben auf der Startseite mit ×.

  python3 werkzeuge/pakete_test.py [--datei X.py] [--browser] [--bilder ORDNER] [--nur a,b]
"""
import argparse
import glob
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok
APPKEY = "me_pktest_0123456789abcdef"

# Lade-Funktionen in quelle/, die bewusst NICHT in der Liste stehen (mit Grund)
NICHT_PAKET = {
    "species_install": "Tierarten-Modell: eigene Adresse des Besitzers, kein festes Paket",
    "_vh_download": "Videos von GitHub: laufender Abgleich mit Schlüssel, kein Paket",
    "ccx_download": "Claude-Dateien: Datei aus einem Gespräch, kein Paket",
    "fqt_download": "FOTAQ-Test für iPad: Prüfwerkzeug, kein Paket",
    "tc_senxor_download": "Treiber der Wärmebildkamera: Programm, kein Paket",
    "host_ai_download": "nur Host-Demo",
    "geh6_download": "Gehäuse v6 Beta: Druckdateien für zu Hause, nicht für unterwegs",
    "geh7_download": "Gehäuse v7 Beta: Druckdateien für zu Hause, nicht für unterwegs",
}

TEIL_A = r'''
import json, os, re, sys, threading, time
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_pk_a", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, PK, LED = ns["CFG"], ns["PK"], ns["LED"]
C.update(lang="de")
ns["PK_TICK_S"] = 0.05
ns["save_settings"] = lambda *a, **k: None
NICHT = json.loads(os.environ["PK_NICHT"])
# ---- 1. the list is complete: every download function of quelle/ is in PAKETE_PY or left out with a reason
q = os.path.join(os.environ["PK_REPO"], "quelle")
dl = set()
for f in os.listdir(q):
    if f.endswith(".py") and not f.startswith("639zzzzzzzzzzzp"):
        dl.update(re.findall(r"^\s*def ([a-z_][a-z0-9_]*_download)\(", open(os.path.join(q, f), encoding="utf-8").read(), re.M))
reg = ns["PAKETE_PY"]
miss = sorted(n for n in dl if '"' + n + '"' not in reg and n not in NICHT)
ok(not miss, "Liste vollständig: jede Lade-Funktion eingetragen oder begründet weggelassen (fehlt: %s)" % miss)
ok(all(n in dl for n in ("kq_download", "kh_download", "op_download", "wc_download", "bk_download", "piper_download", "blinki_stt_download",
                         "ai_model_download", "own_ai_download", "bio_download", "blinki_download", "fs_download", "fotaq_download")),
   "die bekannten Lade-Funktionen gibt es in quelle/")
ids = [e["id"] for e in ns["PAKETE"]]
ok(len(ids) == len(set(ids)) and [g for g in ("maps", "voices", "ai", "games") if any(e["grp"] == g for e in ns["PAKETE"])] == ["maps", "voices", "ai", "games"],
   "Ids eindeutig, Gruppen Karten / Stimmen / KI / Spiele (%d Pakete)" % len(ids))
# ---- 2. state shown through the real entries (map: missing / older / loaded / not released)
E = ns["pk_by_id"]("karte_ch")
st = lambda: ns["pk_stand"](ns["pk_by_id"]("karte_ch"))
ok(st() == "fehlt" and ns["pk_rest"](E) == ns["kq_total"]() > 1e9, "Offline-Karte: ⬜ fehlt, Rest = kq_total (%s)" % ns["pk_fmt"](ns["pk_rest"](E)))
ns["kq_on"] = lambda: True
ok(st() == "upd", "Karte da, aber nicht die neue Fassung: ⬆ Update")
ns["kq_installed"] = lambda: True
ok(st() == "ok" and ns["pk_rest"](E) == 0, "Karte geladen: ✅, Rest 0")
_kp = ns["kq_pinned"]; ns["kq_installed"] = lambda: False; ns["kq_on"] = lambda: False; ns["kq_pinned"] = lambda: False
ok(st() == "spaeter", "noch nicht freigegeben: ⏳ kommt mit einem Update")
ns["kq_pinned"] = _kp
s = ns["pk_state"]("de")
it = {x["id"]: x for g in s["groups"] for x in g["items"]}
ok(it["karte_ch"]["ic"] == "⬜" and it["karte_ch"]["stand_t"] == "fehlt" and "Offline-Karte Schweiz" == it["karte_ch"]["name"],
   "Anzeige: Symbol, Text, Name auf Deutsch")
ok(it.get("piper_it_IT-paola-medium", {}).get("stand") in (None, "spaeter"), "italienische Stimme gesperrt (Besitzer 07.11.2026)")
ok(s["todo"] >= 15 and s["todo_size"] > 3e9, "Summe aller fehlenden Pakete: %d Pakete, %s" % (s["todo"], s["todo_t"]))
# owner 19.12.2026 00:47: the two AI models are not ticked, never in «Load all», with a note
pa = [e["id"] for e in ns["pk_plan"]("all")[0]]
pc = [e["id"] for e in ns["pk_plan"](["ki_personen", "ki_eigen", "hoehen"])[0]]
ok("ki_personen" not in pa and "ki_eigen" not in pa and "bioclip" in pa and pc == ["hoehen", "ki_personen", "ki_eigen"],
   "KI-Modell / eigenes Modell nicht in «Alle laden», nur angehakt (%s)" % pc)
ok(it["ki_personen"]["optin"] and it["ki_eigen"]["optin"] and not it["bioclip"]["optin"]
   and it["ki_personen"]["note"] == "schaltet nach dem Laden die KI-Erkennung ein" == it["ki_eigen"]["note"],
   "beide mit Hinweis «schaltet nach dem Laden die KI-Erkennung ein»")
ok(all(ns["tr"]("switches on the AI detection after loading", L) != "switches on the AI detection after loading" for L in ("de", "fr", "it", "rm")),
   "Hinweis in de / fr / it / rm")
# ---- 3. fake packages: order, error, pause at alarm, cancel, space
LOG = []
def fake(pid, size, fail="", slow=0.0, can_stop=True):
    D = {"running": False, "got": 0, "total": 0, "msg": "", "stop": False}
    H = {"ok": False, "starts": 0}
    def load():
        if H["ok"]:
            return True, ""
        D.update(running=True, got=0, total=size, msg="", stop=False); H["starts"] += 1; LOG.append(pid)
        def work():
            try:
                n = 0
                while n < 10:
                    if D["stop"] and can_stop:
                        D["msg"] = "cancelled"; return
                    time.sleep(slow / 10.0); n += 1; D["got"] = size * n // 10
                if fail:
                    D["msg"] = fail; return
                H["ok"] = True
            finally:
                D["running"] = False
        threading.Thread(target=work, daemon=True).start()
        return True, ""
    prog = lambda: {"running": D["running"], "f": D["got"] / max(1, D["total"]), "msg": D["msg"]}
    stop = (lambda: D.__setitem__("stop", True) or True) if can_stop else None
    e = ns["pk_entry"](pid, "maps", "Offline map of Switzerland", load, lambda: H["ok"], size, prog, stop)
    return e, H
fa, Ha = fake("a", 1000, slow=0.3)
fb, Hb = fake("b", 2000, fail="server answered 404", slow=0.2)
fc, Hc = fake("c", 3000, slow=0.3)
REAL = list(ns["PAKETE"])
ns["PAKETE"][:] = [fa, fb, fc]
ns["pk_free"] = lambda: 10 ** 12
r = ns["pk_start"](["c", "a", "b"], wait=True)
ok(r[0] and LOG == ["a", "b", "c"], "Reihenfolge der Liste, nicht der Auswahl (%s)" % LOG)
ok(Ha["ok"] and Hc["ok"] and PK["fail"] and PK["fail"][0][0] == "b" and "404" in PK["fail"][0][1] and PK["msg"] == "done with errors",
   "ein Fehler hält die anderen nicht auf, Grund gemeldet (%s)" % PK["fail"])
s = ns["pk_state"]("de")
ok(s["run"]["done"] == 2 and "Nicht geladen" in s["t"]["errors"] and "404" in s["run"]["fail"][0]["msg"],
   "Stand nach dem Lauf: 2 geladen, 1 Fehler")
r = ns["pk_start"]("all", wait=True)
ok(r[0] and LOG[-1] == "b" and Hb["starts"] == 2, "«Alle laden»: nur was fehlt (b noch einmal, a / c nicht)")
fo, Ho = fake("o", 1000, slow=0.1)
fo["optin"] = True
ns["PAKETE"][:] = [fa, fc, fo]
LOG.clear()
r = ns["pk_start"]("all", wait=True)
ok(not r[0] and not LOG and not Ho["ok"], "nicht vorgewähltes Paket: «Alle laden» lässt es aus (%s)" % (r,))
r = ns["pk_start"](["o"], wait=True)
ok(r[0] and LOG == ["o"] and Ho["ok"], "angehakt + «Ausgewählte laden»: lädt es")
ns["PAKETE"][:] = [fa, fb, fc]
ok(ns["pk_start"](["a", "c"])[1].startswith("Nothing to load"), "nichts zu laden: kein Start")
# space: the sum + reserve
fd, Hd = fake("d", 5 * 10 ** 9, slow=0.1)
ns["PAKETE"][:] = [fd]
ns["pk_free"] = lambda: 6 * 10 ** 9
ns["pk_reserve"] = lambda: 2 * 10 ** 9
LOG.clear()
r = ns["pk_start"]("all", wait=True)
ok(not r[0] and r[1].startswith("Not enough free space") and r[2]["need"] == "5 GB" and not LOG, "zu wenig Platz (5 GB + 2 GB Reserve > 6 GB): kein Start (%s)" % (r[2],))
ok(ns["trf"](r[1], "de", **r[2]).startswith("Zu wenig Platz: braucht 5 GB"), "Meldung auf Deutsch")
ns["pk_free"] = lambda: 10 ** 12
# pause at alarm: the running package is stopped and started again afterwards, the next one waits
fe, He = fake("e", 1000, slow=1.5)
ff, Hf = fake("f", 1000, slow=0.2)
ns["PAKETE"][:] = [fe, ff]
LOG.clear()
ns["pk_start"]("all")
time.sleep(0.4)
LED["alarm"] = True
t0 = time.time()
while not PK["paused"] and time.time() - t0 < 5:
    time.sleep(0.05)
time.sleep(0.6)
paused, starts_e, log_mid = PK["paused"], He["starts"], list(LOG)
s = ns["pk_state"]("de")
ok(paused and starts_e == 1 and log_mid == ["e"] and not He["ok"] and s["run"]["paused"] and "Pausiert" in s["t"]["paused"],
   "Alarm: laufendes Paket angehalten, das nächste wartet (%s)" % log_mid)
LED["alarm"] = False
t0 = time.time()
while PK["running"] and time.time() - t0 < 15:
    time.sleep(0.05)
ok(He["ok"] and Hf["ok"] and He["starts"] == 2 and LOG == ["e", "e", "f"] and not PK["paused"], "nach dem Alarm: e neu gestartet, dann f (%s)" % LOG)
# cancel
fg, Hg = fake("g", 1000, slow=3.0)
fh, Hh = fake("h", 1000, slow=0.1)
ns["PAKETE"][:] = [fg, fh]
LOG.clear()
ns["pk_start"]("all"); time.sleep(0.3); ns["pk_cancel"]()
t0 = time.time()
while PK["running"] and time.time() - t0 < 10:
    time.sleep(0.05)
ok(not PK["running"] and PK["msg"] == "cancelled" and LOG == ["g"] and not Hg["ok"] and not Hh["ok"], "Abbrechen: stoppt das laufende, startet kein weiteres")
# another download of the same kind is running (opened at its place): wait, then load
D2 = {"busy": True}
fi, Hi = fake("i", 1000, slow=0.1)
_li = fi["load"]
fi["load"] = lambda: (False, "already running") if D2["busy"] else _li()
ns["PAKETE"][:] = [fi]
LOG.clear()
ns["pk_start"]("all"); time.sleep(1.5); D2["busy"] = False
t0 = time.time()
while PK["running"] and time.time() - t0 < 10:
    time.sleep(0.05)
ok(Hi["ok"] and not PK["fail"], "läuft am eigenen Ort schon: warten, dann laden")
ns["PAKETE"][:] = REAL
# ---- 5b. the window (Tkinter) with a stand-in tkinter: list, buttons, «Load all» asks first
TXT = []
class Wd:
    def __init__(self, parent=None, **kw):
        self.kw = dict(kw); self.kids = []; self.alive = True; self.st = set()
        if isinstance(parent, Wd):
            parent.kids.append(self)
        if "text" in kw:
            TXT.append(self)
    def pack(self, *a, **k): pass
    def pack_forget(self): pass
    def config(self, **kw): self.kw.update(kw)
    configure = config
    def state(self, s): self.st = set(s)
    def winfo_children(self): return list(self.kids)
    def destroy(self): self.alive = False
    def winfo_exists(self): return True
class Var:
    def __init__(self, value=None): self.v = value
    def get(self): return self.v
    def set(self, v): self.v = v
class TT:
    Label = Frame = Button = Checkbutton = Entry = Wd
class TK:
    BooleanVar = StringVar = Var
ASKED = []
class MB:
    @staticmethod
    def askyesno(t, m): ASKED.append(m); return False
class Root:
    def after(self, ms, f): pass
class AppX:
    root = Root()
    def _status(self, *a): pass
ns.update(ttk=TT, tk=TK, messagebox=MB)
body = Wd()
try:
    ns["_pk_tk_panel"](AppX(), body)
    texts = " | ".join(str(w.kw.get("text")) for w in TXT)
    btn = [w for w in TXT if w.kw.get("text") == "⬇ Alle laden"]
    ok("Alle laden" in texts and "Ausgewählte laden" in texts and "Offline-Karte Schweiz" in texts and "Noch zu laden" in texts and "🗺 Karten" in texts,
       "Fenster: Pakete-Abschnitt mit Gruppen, Knöpfen und Summe")
    if btn:
        btn[0].kw["command"]()
    ok(ASKED and "Pakete jetzt laden, zusammen" in ASKED[0] and not PK["running"], "Fenster: «Alle laden» fragt zuerst, «Nein» startet nichts")
except Exception as ex:
    import traceback; traceback.print_exc()
    ok(False, "Fenster: %s" % ex)
# ---- 4. the hint after the first setup: once
C.update(setup_done=True, pakete_hint="")
ok(ns["pk_hint"](), "eingerichtet, Hinweis offen, Pakete fehlen: Hinweis fällig")
ns["pk_api"]({"action": "hint_seen"}, "de")
ok(not ns["pk_hint"]() and C["pakete_hint"] == "gezeigt", "nach dem Zeigen nie mehr")
C.update(setup_done=False, pakete_hint="")
ok(not ns["pk_hint"](), "vor der Erst-Einrichtung kein Hinweis")
C["pakete_hint"] = ""
ns["_um_639zzzzzzzzzzzp"]({"setup_done": True, "lang": "de"})
ok(C["pakete_hint"] == "alt", "Umzug: schon eingerichtetes Gerät bekommt keinen Hinweis")
C["pakete_hint"] = ""
ns["_um_639zzzzzzzzzzzp"]({"setup_done": True, "pakete_hint": ""})
ns["_um_639zzzzzzzzzzzp"](None)
ok(C["pakete_hint"] == "", "neue Einstellungen / Hinweis noch offen: bleibt offen")
# ---- 5. rights outside the zip, texts, self-test
ra = ns["_ra_639zzzzzzzzzzzp_pakete"]
ok(ra("family", "/api/pakete", "GET", {}) is False and ra("view", "/api/pakete", "POST", {}) is False and ra("admin", "/api/pakete", "GET", {}) is ns["ROLE_NEXT"],
   "Rollen: nur der Administrator")
ns["HOST"]["on"] = True
ok(ns["pk_start"]("all")[1] == "not in the demo" and not ns["pk_hint"](), "Host-Demo gesperrt"); ns["HOST"]["on"] = False
for L, w in (("de", "Pakete"), ("fr", "Paquets"), ("it", "Pacchetti"), ("rm", "Pachets"), ("en", "Packages")):
    ok(ns["tr"]("Packages", L) == w, "Name in %s: %s" % (L, w))
miss = [k for k in ns["PK_T"].values() for L in ("fr", "it", "rm") if not ns["TRX"][L].get(k)] + [k for k in ns["PK_T"].values() if k not in ns["DE"]]
ok(not miss, "alle Texte in de / fr / it / rm (%s)" % miss[:3])
ok(ns["HELP_PAGE"].count('id="pk-help"') == 2 and all('id="pk-help"' in ns["HELP_X"].get(L, "") for L in ("fr", "it", "rm")),
   "Anleitung: Abschnitt in de / en / fr / it / rm")
try:
    ok(bool(ns["pk_selftest"]()), "pk_selftest")
except AssertionError as e:
    ok(False, "pk_selftest: %s" % e)
print("RESULT " + json.dumps(K.FEHLER))
'''


def teil_a(datei, tmp):
    print("A) im eigenen Prozess: Liste, Stand, Summe/Platz, Reihenfolge, Fehler, Pause bei Alarm, Abbrechen, Hinweis, Rechte, Texte", flush=True)
    env = dict(K.env_for(tmp, os.path.join(tmp, "ahome")), KI_HIER=HIER, PK_REPO=REPO, PK_NICHT=json.dumps(NICHT_PAKET))
    p = subprocess.run([sys.executable, "-c", TEIL_A, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=600)
    print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ") and x.strip() != "ok"), flush=True)
    m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
    if not m:
        FEHLER.append("Teil A abgebrochen"); print((p.stdout or "")[-2000:], (p.stderr or "")[-4000:]); return
    FEHLER.extend(json.loads(m.group(1)))


def to_jpg(png):
    try:
        from PIL import Image
        jpg = png[:-4] + ".jpg"
        Image.open(png).convert("RGB").save(jpg, "JPEG", quality=85)
        os.remove(png)
        return jpg
    except Exception:
        return png


LK_AUF = ("addEventListener('DOMContentLoaded', () => { const f = () => { document.querySelectorAll('#ms-list details.lkm:not([open])').forEach(d => { d.open = true; });"
          " document.querySelectorAll('#ms-list .ms-aus[aria-expanded=false]').forEach(h => h.click()); };"   # 639zzzg: the drawer «Ausgeschaltet» of each group
          " f(); new MutationObserver(f).observe(document.body, {childList: true, subtree: true}); })")


def teil_b(datei, tmp, browser, bilder):
    print("B) über HTTP" + (" + Browser 390 px / iPad" if browser else ""), flush=True)
    cfg = {"armed": False, "pakete_hint": "",
           "users": [{"name": "gast", "hash": K.pwhash("gast-pw-123"), "role": "view"}, {"name": "kind", "hash": K.pwhash("kind-pw-123"), "role": "kid"},
                     {"name": "familie", "hash": K.pwhash("familie-pw-123"), "role": "family"}],
           "app_keys": [{"id": "abc123", "name": "test", "h": hashlib.sha256(("mw-appkey|" + APPKEY).encode()).hexdigest(), "scope": ""}]}
    p, base, op = K.start_mw(datei, tmp, "bcfg", cfg, model=False)
    try:
        api = lambda path, d=None, u="admin", pw=K.PW: K.http_api(op, base, path, d, u, pw)
        c, r = api("/api/pakete?lang=de")
        names = [g["title"] for g in r.get("groups", [])]
        ok(c == 200 and r.get("ok") and names[:4] == ["Karten", "Stimmen", "KI", "Spiele"] and r["todo"] > 10 and not r["run"]["running"],
           "GET /api/pakete: Gruppen %s, %s zu laden" % (names, r.get("todo_t")))
        codes = [api("/api/pakete?lang=de", None, u, pw)[0] for u, pw in (("familie", "familie-pw-123"), ("gast", "gast-pw-123"), ("kind", "kind-pw-123"))]
        codes += [api("/api/pakete", {"action": "load_all"}, "familie", "familie-pw-123")[0]]
        import urllib.request as ur
        rq = ur.Request(base + "/api/pakete", data=b'{"action": "load_all"}', headers={"X-MoveEye-Key": APPKEY, "Content-Type": "application/json"})
        try:
            codes.append(op.open(rq, timeout=20).status)
        except ur.HTTPError as e:
            codes.append(e.code)
        codes.append(api("/api/set", {"key": "pakete_hint", "value": "x"}, "familie", "familie-pw-123")[0])
        c, r = api("/api/pakete?lang=de")
        ok(all(x in (401, 403) for x in codes) and not r["run"]["running"], "Familie / Gast / Kind / App-Schlüssel gesperrt, nichts gestartet (%s)" % codes)
        c, r = api("/api/pakete", {"action": "load", "ids": ["gibt-es-nicht"], "lang": "de"})
        ok(c == 400 and "Nichts zu laden" in r.get("error", ""), "nichts zu laden: 400 mit Grund (%s)" % r.get("error"))
        c, r = api("/api/pakete", {"action": "load", "ids": "x", "lang": "de"})
        ok(c == 400 and "Mindestens ein Paket" in r.get("error", ""), "falsche Auswahl: 400")
        c, r = api("/api/pakete?brief=1&lang=de")
        ok(c == 200 and r.get("hint") and r.get("text") == "Für unterwegs: jetzt alle Pakete laden?", "Hinweis fällig (pakete_hint leer)")
        if browser:
            from playwright.sync_api import sync_playwright
            os.makedirs(bilder, exist_ok=True)
            with sync_playwright() as pw:
                br = pw.chromium.launch(args=["--no-proxy-server"])
                for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("ipad", {"width": 820, "height": 1180}, True)):
                    ctx = br.new_context(viewport=vp, device_scale_factor=2, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                         http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
                    ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda r: r.abort())
                    ctx.add_init_script(LK_AUF)
                    pg = ctx.new_page(); errs = []
                    pg.on("pageerror", lambda e: errs.append(str(e)))
                    msgs = []
                    pg.on("dialog", lambda d: (msgs.append(d.message), d.dismiss()))
                    pg.add_init_script("try{localStorage.setItem('mw-tours-seen','[\"live\",\"settings\",\"protect\",\"more\"]')}catch(e){}")
                    if name == "handy":                      # the hint: once, on top of the first page
                        pg.goto(base + "/", wait_until="domcontentloaded")
                        K.weg(pg)
                        try:
                            pg.wait_for_selector("#pk-bar", timeout=20000)
                            txt = pg.inner_text("#pk-bar")
                        except Exception:
                            txt = ""
                        ok("Für unterwegs: jetzt alle Pakete laden?" in txt and pg.locator("#pk-bar button").count() == 1,
                           "Hinweis oben auf der Seite mit × (%s)" % txt.replace("\n", " "))
                        png = os.path.join(bilder, "pakete_hinweis_handy.png"); pg.screenshot(path=png); to_jpg(png)
                        if txt:
                            pg.click("#pk-bar a")
                            try:
                                pg.wait_for_function("() => /Alle laden/.test((document.getElementById('pkpanel') || {}).innerText || '')", timeout=30000)
                                vis = True
                            except Exception:
                                vis = False
                            ok(vis, "Antippen öffnet Einstellungen › Pakete")
                        c, r = api("/api/pakete?brief=1&lang=de")
                        ok(c == 200 and not r.get("hint"), "Hinweis danach nicht mehr fällig (einmal)")
                        pg.goto(base + "/", wait_until="domcontentloaded"); pg.wait_for_timeout(2500)
                        ok(pg.locator("#pk-bar").count() == 0, "beim zweiten Aufruf kein Hinweis")
                    pg.goto(base + "/settings#sec:Packages", wait_until="domcontentloaded")
                    K.weg(pg)
                    pg.wait_for_function("() => !!document.querySelector('#pkpanel .pk-grp')", timeout=30000)
                    pg.wait_for_function("() => /Alle laden/.test((document.getElementById('pkpanel') || {}).innerText || '')", timeout=30000)
                    pg.wait_for_timeout(600)
                    txt = pg.inner_text("#pkpanel")
                    ngr, nopen = pg.evaluate("() => [document.querySelectorAll('#pkpanel .pk-grp').length, document.querySelectorAll('#pkpanel .pk-grp[open]').length]")
                    ok("Alle laden" in txt and "Ausgewählte laden" in txt and "Noch zu laden" in txt and "Frei auf der Speicherkarte" in txt
                       and ngr >= 4 and nopen == 0, "%s: Karte Pakete, %d Gruppen eingeklappt (%s)" % (name, ngr, txt[:100].replace("\n", " | ")))
                    png = os.path.join(bilder, "pakete_%s_zu.png" % name); pg.screenshot(path=png); to_jpg(png)
                    pg.click("#pkpanel .pk-grp[data-g=maps] > summary")
                    pg.wait_for_timeout(300)
                    rows = pg.locator("#pkpanel .pk-grp[data-g=maps] .pk-row").count()
                    t2 = pg.inner_text("#pkpanel .pk-grp[data-g=maps]")
                    ok(rows >= 6 and "Offline-Karte Schweiz" in t2 and "1.3 GB" in t2 and "⬜" in t2, "%s: Karten aufgeklappt, %d Pakete mit Grösse und Stand" % (name, rows))
                    pg.click("#ms-back"); pg.wait_for_timeout(300)          # moveeye-9: jede Gruppe ist eine eigene Seite, «‹ Zurück» führt zur Karte Pakete
                    pg.click("#pkpanel .pk-grp[data-g=ai] > summary"); pg.wait_for_timeout(300)
                    ki = pg.evaluate("""() => ['ki_personen', 'ki_eigen', 'bioclip'].map(i => { const r = document.querySelector('#pkpanel .pk-row[data-id=' + i + ']');
                                        return r ? [r.querySelector('input').checked, r.innerText] : null; })""")
                    ok(ki[0] and ki[1] and not ki[0][0] and not ki[1][0] and ki[2][0] and "schaltet nach dem Laden die KI-Erkennung ein" in ki[0][1]
                       and "schaltet nach dem Laden die KI-Erkennung ein" in ki[1][1], "%s: KI-Modelle nicht angehakt, mit Hinweis" % name)
                    pg.locator("#pkpanel .pk-grp[data-g=ai]").scroll_into_view_if_needed()
                    png = os.path.join(bilder, "pakete_%s_ki.png" % name); pg.screenshot(path=png); to_jpg(png)
                    pg.click("#ms-back"); pg.wait_for_timeout(300)
                    pg.locator("#pkpanel .pk-grp[data-g=maps]").scroll_into_view_if_needed()
                    png = os.path.join(bilder, "pakete_%s_karten.png" % name); pg.screenshot(path=png); to_jpg(png)
                    msgs.clear()
                    r0 = api("/api/pakete?lang=de")[1]
                    pg.click("#pkpanel .pk-all"); pg.wait_for_timeout(500)
                    ok(msgs and ("%d Pakete jetzt laden, zusammen" % r0["todo"]) in msgs[0] and "GB" in msgs[0],
                       "%s: «Alle laden» fragt zuerst mit der Summe, ohne die KI-Modelle (%s)" % (name, msgs[:1]))
                    c, r = api("/api/pakete?lang=de")
                    ok(not r["run"]["running"], "%s: «Nein» = nichts gestartet" % name)
                    w = pg.evaluate("() => document.documentElement.scrollWidth")
                    ok(w <= vp["width"], "%s: keine waagrechte Bildlaufleiste (%d)" % (name, w))
                    ok(not errs, "%s: keine JS-Fehler %s" % (name, errs[:2]))
                    ctx.close()
                br.close()
    finally:
        p.terminate()
        try:
            p.wait(20)
        except subprocess.TimeoutExpired:
            p.kill()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--nur", default="a,b")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "pakete_bilder"))
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Pakete · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_pk_")
    try:
        if "a" in a.nur:
            teil_a(datei, tmp)
        if "b" in a.nur:
            teil_b(datei, tmp, a.browser, a.bilder)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Pakete: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
