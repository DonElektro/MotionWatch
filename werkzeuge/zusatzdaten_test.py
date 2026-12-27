#!/usr/bin/env python3
"""Test der Zusatzdatei moveeye_daten_X_Y_Z.zip und der schlanken Hauptdatei (Paket «Schlank», für 3.59.0).

  python3 werkzeuge/zusatzdaten_test.py                  # neuste gebaute webcam_bewegung_*.py im Repository (mit ihrer ZIP)
  python3 werkzeuge/zusatzdaten_test.py --datei X.py

Prüft (ohne Netz, ohne den echten Schlüssel - ein Test-Schlüssel wird jedes Mal neu erzeugt):
  1. Quelle: zd_source() der gebauten Datei + ZIP ergibt Byte für Byte das Programm aus quelle/ (bauen.zusammensetzen()).
  2. Gleiches Programm: der Syntaxbaum der schlanken Datei = der ohne «Schlank» (nur die Docstrings sind leer).
  3. ZIP gültig / verändert / fehlt / andere Version: nur die richtige wird genommen (ZD_SHA256 in der Hauptdatei).
  4. Signatur in versions.json (make_manifest mit Test-Schlüssel): Programm und ZIP richtig signiert; eine veränderte
     ZIP, ein fremder Schlüssel und ein fehlender Eintrag fallen durch.
  5. Ohne ZIP: MoveEye lädt (Kern), Deutsch bleibt, die Web-Seite zeigt den Hinweis mit «Jetzt nachladen», die
     Fehler-Hilfe DATA_MISSING ist da.
  6. Grössen-Grenze von bauen.py: Warnung ab 4 MiB, Abbruch ab 5 MiB.
  7. «Auslagern» (16.12.2026): zehn Teile stehen als Programmtext NAME_PY in der ZIP (Entwickler-Kopie, Wärmebild prüfen, Bestimmen,
     Flight of the Amazon Queen, Online-Spiel, Vorlesen, Funk-Protokoll, Mehrton, Radio, Nacht-Testlauf). Mit ZIP sind sie da; ohne
     ZIP startet MoveEye, nur sie fehlen: Einstellungen und Sperrlisten (Schlüssel) bleiben, die Haken an Alarm / Sirene / Mikrofon
     laufen ohne Fehler, die Ersatz-Funktionen (Wecker, Spielecke, Funnel, Tasten, Almanach) antworten verständlich.
"""
import argparse
import ast
import glob
import hashlib
import io
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import bauen  # noqa: E402

FEHLER = []


def ok(bed, text):
    print(("  ok   " if bed else "  FEHLER ") + text)
    if not bed:
        FEHLER.append(text)


LADEN = r'''
import json, os, sys
ns = {"__name__": "mw_zd_test", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(open(sys.argv[1], encoding="utf-8").read(), sys.argv[1], "exec"), ns)
'''


def im_programm(datei, code, home, extra=()):
    """run <code> after loading <datei> as a module (namespace ns) in an own Python; -> (returncode, stdout+stderr)"""
    env = dict(os.environ, MOTIONWATCH_HOME=home)
    r = subprocess.run([sys.executable, "-c", LADEN + code, datei] + list(extra), capture_output=True, text=True, env=env,
                       timeout=300, cwd=os.path.dirname(datei))
    return r.returncode, r.stdout + r.stderr


# 7. «Auslagern» (16.12.2026): je Teil ein Name, der nur im Programmtext der ZIP steht
AUSGELAGERT = {"639zzzzzzzt_entwickler_kopie": ("dk_start", "dk_api"), "639zzzzzx_waermebild_pruefen": ("tc_config_path", "TC"),
               "639zzd_bestimmen": ("bio_infer", "BIO"), "639zzg_fotaq": ("fotaq_download", "FOTAQ_FILES"),
               "343_spiel_vergleich_online": ("GINV_DENY", "GINV_TEXTS"), "639zzzzv_vorlesen": ("vl_saetze", "VL"),
               "639zzzf_funk": ("funk_on", "FunkRx"), "639zzzi_mehrton": ("mfsk_on", "MfskRx"),
               "639zzzzd_radio": ("radio_play", "RADIO"), "579b_nacht_testlauf": ("nacht_start", "nacht_api")}

AUSGELAGERT_MIT = r'''
weg = %r
print("MIT " + json.dumps({"zd": ns["ZD"]["ok"], "fehlt": [n for v in weg.values() for n in v if n not in ns],
                           "leser": [f.__name__ for f, _ in ns.get("AUDIO_TONE_READERS", [])],
                           "chunk": ns["AudioMonitor"]._chunk is ns["_funk_audio_chunk"]}))
''' % (AUSGELAGERT,)

AUSGELAGERT_OHNE = r'''
import time
weg = %r
r = {"zd": ns["ZD"]["ok"], "weg": [n for v in weg.values() for n in v if n in ns]}
C = ns["CFG"]
keys = ("devcopy_dir", "devcopy_gh_token", "senxor_cs", "senxor_rst", "senxor_drdy", "tausch_bio", "game_invites", "vl_volume", "morse_fmt",
        "morse_key", "morse_mf_pid", "morse_mf_custom", "radio_stations", "radio_volume", "radio_last", "nacht_restore", "nacht_auto_on")
r["cfg"] = [k for k in keys if k not in C or k not in ns["DEFAULTS"]]
r["sperre"] = [k + "/" + lst for k, lst in (("devcopy_gh_token", "USER_SETTINGS_DENY"), ("devcopy_gh_token", "APPKEY_DENY_KEYS"),
               ("devcopy_gh_token", "LOCK_DENY_KEYS"), ("morse_key", "USER_SETTINGS_DENY"), ("morse_key", "APPKEY_DENY_KEYS"),
               ("radio_stations", "USER_SETTINGS_DENY"), ("radio_stations", "APPKEY_DENY_KEYS"), ("tausch_bio", "USER_SETTINGS_DENY"))
               if k not in ns[lst]] + [p for p in ("/api/devcopy",) if p not in ns["APPKEY_DENY_PATHS"] or p not in ns["LOCK_DENY_PATHS"]]
# saved values survive a load + save without the zip (apply_settings drops unknown keys)
st = [{"id": "x1", "name": "Test", "url": "http://192.0.2.1/s"}]
ns["apply_settings"]({"cfg": {"radio_stations": st, "morse_key": "geheim", "devcopy_gh_token": "tok", "vl_volume": 33, "morse_mf_pid": 3,
                              "nacht_restore": {"armed": False}}})
d = ns["settings_data"]()["cfg"]
r["behalten"] = (d.get("radio_stations") == st and d.get("morse_key") == "geheim" and d.get("devcopy_gh_token") == "tok"
                 and d.get("vl_volume") == 33 and d.get("morse_mf_pid") == 3 and d.get("nacht_restore") == {"armed": False})
C["nacht_restore"] = {}
pairs = ns["text_choice_pairs"]("senxor_cs")
r["pins"] = bool(pairs) and "7" in [p[0] for p in pairs] and ns["TEXT_SPECS"].get("senxor_cs") == ("enum", "senxor_gpio")
r["dk"] = (isinstance(ns["dk_platform"](), str) and isinstance(ns["dk_check_dir"]("~/Desktop/Claude/X"), tuple) and isinstance(ns["dk_free"]("/"), int)
           and isinstance(ns["dk_quiet"](), bool) and ns["dk_min_free"]() > 0 and ns["_dk_t"]("Folder", "de") and isinstance(ns["DK"], dict)
           and ns["DK_SECTION"] == "Developer copy" and ns["dk_push"]("x") in (True, False))
try:
    ns["radio_yield"]("sound"); ns["radio_yield"]("voice")
    xb = ns["xbtn_do"]("radio")
    r["radio"] = (ns["radio_wake_sound"]("radio:pilatus", time.time()) is False and ns["radio_wake_end"]() is None
                  and xb[0] is False and "additional data" in xb[1] and "play" in ns["RADIO_PLAY_ACTIONS"])
except Exception as e:
    r["radio"] = repr(e)
try:
    calls = []
    ns["_nacht_person_before"] = lambda *a: calls.append("person") or "ALT"
    ns["_nacht_prealarm_before"] = lambda *a: calls.append("pre") or False
    ns["NACHT"]["live"] = {"T0": time.time(), "off": 0, "alarms": [], "moments": []}
    a1 = ns["_nacht_person"](None, 1, None, None); a2 = ns["_nacht_prealarm"](None, None, "warm")
    ns["NACHT"]["live"] = None
    ns["push_alert"]("person", "Test"); ns["push_alert"]("noise", "Test")
    r["alarm"] = a1 == "ALT" and a2 is False and calls == ["person", "pre"]
except Exception as e:
    r["alarm"] = repr(e)
try:
    seen = []
    ns["_morse_audio_chunk"] = lambda self, data: seen.append("morse")
    ns["AudioMonitor"]._chunk(None, b"\0\0" * 160)
    r["mikro"] = ns["AudioMonitor"]._chunk is ns["_funk_audio_chunk"] and ns["AUDIO_TONE_READERS"] == [] and seen == ["morse"]
except Exception as e:
    r["mikro"] = repr(e)
try:
    done = []
    ns["disarm"] = lambda *a, **k: done.append("disarm"); ns["arm"] = lambda *a, **k: done.append("arm")
    C["armed"] = True; C["notify_on"] = False
    ns["_nacht_restore"]({"armed": False, "notify_on": True})
    r["nacht"] = (done == ["disarm"] and C["notify_on"] is True and C["nacht_restore"] == {} and callable(ns["_nacht_boot"])
                  and ns["nacht_may"]("admin", False) and not ns["nacht_may"]("family", False) and ns["_nacht_role"]() == "admin")
except Exception as e:
    r["nacht"] = repr(e)
try:
    fs, fa = ns["fotaq_state"](), ns["fotaq_action"]("fotaq_install", {})
    gs = ns["ginv_state"]("http://192.168.1.2:8080")
    r["ersatz_info"] = [fa, sorted(gs)[:4]]
    r["ersatz"] = (isinstance(fs, dict) and fa[0] is False and ns["_ginv_routes_base"](None, None, None) is None
                   and gs.get("ok") is True and gs.get("invites") == [] and ns["VL_PLAYER_JS"] == "" and ns["GINV_HOURS"]
                   and callable(ns["ginv_create"]) and callable(ns["ginv_url"]))
except Exception as e:
    r["ersatz"] = repr(e)
ws = ns["WebStream"](None)
ns["GAMESRV"]["port"] = 1
ns["CFG"]["https_extra"] = False
ws._serve = lambda app, ctx: None
ws.start()
c = ws.app.test_client()
r["web"] = [c.get("/api/party").status_code, c.get("/almanach/vorlesen").status_code, c.get("/almanach/vorlesen/ton?i=0&s=0").status_code]
print("OHNE " + json.dumps(r, ensure_ascii=False, default=str))
''' % (AUSGELAGERT,)


def de_zugriffe():
    """[«part:line function: expression»] - reads DE[k] / TRX[…][k] in the program (not Prüf-Code, not …_PY: both are in the zip) without
    a check of the same table in the same function / statement («k in DE», «DE.get(…)») and not over a table of texts of its own"""
    offen, pruef = [], bauen.pruefcode_namen()
    for n in bauen.teile():
        tree = ast.parse(bauen.lesen(n), n)
        eigen = {ast.unparse(st.value.args[0]) for st in tree.body if isinstance(st, ast.Expr) and isinstance(st.value, ast.Call)
                 and ast.unparse(st.value.func) == "hx_register" and st.value.args}
        for st in tree.body:
            name = getattr(st, "name", "")
            if name in pruef or name == "self_test":       # only «--self-test», which needs the zip
                continue
            schutz, schleife = set(), {}
            for x in ast.walk(st):
                if isinstance(x, ast.Compare) and any(isinstance(o, ast.In) for o in x.ops):
                    schutz |= {(ast.unparse(c), ast.unparse(x.left)) for c in x.comparators}
                elif isinstance(x, ast.Call) and isinstance(x.func, ast.Attribute) and x.func.attr == "get" and x.args:
                    schutz.add((ast.unparse(x.func.value), ast.unparse(x.args[0])))
                elif isinstance(x, ast.comprehension):
                    schleife.setdefault(ast.unparse(x.target), set()).add(ast.unparse(x.iter))
            for x in ast.walk(st):
                if isinstance(x, ast.Subscript) and isinstance(x.ctx, ast.Load):
                    tab, k = ast.unparse(x.value), ast.unparse(x.slice)
                    if ((tab == "DE" or tab.startswith("TRX[")) and (tab, k) not in schutz
                            and not (schleife.get(k) and schleife[k] <= eigen)):
                        offen.append("%s:%d %s: %s" % (n, x.lineno, name, ast.unparse(x)))
    return offen


def zeile(out, name):
    for ln in out.splitlines():
        if ln.startswith(name + " "):
            return json.loads(ln[len(name) + 1:])
    return None


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    text = open(datei, encoding="utf-8", newline="").read()
    zf_name, zsha = re.search(r'^ZD_FILE = "([^"]*)"\s*\nZD_SHA256 = "([0-9a-f]*)"', text, re.M).groups()
    v = bauen.version(text)
    print("Datei %s (%d Bytes), ZIP %s" % (os.path.basename(datei), len(text.encode()), zf_name))
    tmp = tempfile.mkdtemp(prefix="mw_zd_test_")
    try:
        geraet = os.path.join(tmp, "geraet")
        os.makedirs(geraet)
        shutil.copy(datei, geraet)
        shutil.copy(os.path.join(os.path.dirname(datei), zf_name), geraet)
        prog = os.path.join(geraet, os.path.basename(datei))
        zpfad = os.path.join(geraet, zf_name)
        zbytes = open(zpfad, "rb").read()

        print("1. Quelle (zd_source)")
        rc, out = im_programm(prog, 'print("ZD " + json.dumps([ns["ZD"]["ok"], ns["ZD"]["miss"][:5]]))\n'
                                    'open(sys.argv[2], "w", encoding="utf-8", newline="").write(ns["zd_source"]())',
                              os.path.join(tmp, "h1"), [os.path.join(tmp, "quelle.py")])
        zd = zeile(out, "ZD")
        ok(rc == 0 and zd == [True, []], "Programm lädt mit ZIP, alle Literale da (%s)" % (zd if zd is not None else out[-800:]))
        if rc == 0 and bauen.version() == v:
            q = open(os.path.join(tmp, "quelle.py"), encoding="utf-8", newline="").read()
            soll = bauen.zusammensetzen().replace('ZD_FILE = ""', 'ZD_FILE = "%s"' % zf_name, 1).replace(
                'ZD_SHA256 = ""', 'ZD_SHA256 = "%s"' % zsha, 1)
            ok(q == soll, "zd_source() = quelle/ Byte für Byte (%d Bytes)" % len(q.encode()))
        else:
            print("  (übersprungen: quelle/ hat eine andere Version als die Datei)")

        print("2. Gleiches Programm (Syntaxbaum)")
        if bauen.version() == v:
            alt = bauen.ZD_SCHLANK
            bauen.ZD_SCHLANK = False
            try:
                voll = bauen.zusammensetzen_klein(zsha)[0]
            finally:
                bauen.ZD_SCHLANK = alt

            def baum(t):
                tr = ast.parse(t)
                for nd in ast.walk(tr):
                    if isinstance(nd, (ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)) and nd.body:
                        st = nd.body[0]
                        if isinstance(st, ast.Expr) and isinstance(st.value, ast.Constant) and isinstance(st.value.value, str):
                            st.value.value = ""
                return ast.dump(tr)
            ok(baum(voll) == baum(text), "gleicher Syntaxbaum wie ohne Schlank (ausser Docstrings)")
            ok(voll.count("\n") == text.count("\n"), "gleiche Zeilenzahl (%d) – Zeilennummern bleiben" % text.count("\n"))
            ok(len(text.encode()) < len(voll.encode()), "schlanker: %d statt %d Bytes" % (len(text.encode()), len(voll.encode())))

        print("3. ZIP gültig / verändert / fehlt / andere Version")
        chk = ('r = {}\nfor nm in sys.argv[2:]:\n    r[nm] = ns["_zd_check_bytes"](open(nm, "rb").read() if os.path.isfile(nm) else b"", '
               'ns["ZD_SHA256"], ns["APP_VERSION"])\nprint("CHK " + json.dumps(r))')
        kaputt = bytearray(zbytes)
        kaputt[len(kaputt) // 2] ^= 0x55
        open(os.path.join(tmp, "kaputt.zip"), "wb").write(bytes(kaputt))
        bio = io.BytesIO()                                   # a zip with right content shape but an other version
        with zipfile.ZipFile(io.BytesIO(zbytes)) as z, zipfile.ZipFile(bio, "w") as z2:
            d = json.loads(z.read("daten.json"))
            d["version"] = "0.0.1"
            z2.writestr("daten.json", json.dumps(d))
        open(os.path.join(tmp, "fremd.zip"), "wb").write(bio.getvalue())
        rc, out = im_programm(prog, chk, os.path.join(tmp, "h3"),
                              [zpfad, os.path.join(tmp, "kaputt.zip"), os.path.join(tmp, "fremd.zip"), os.path.join(tmp, "fehlt.zip")])
        r = zeile(out, "CHK") or {}
        ok(r.get(zpfad) == "", "richtige ZIP wird genommen")
        ok("checksum" in str(r.get(os.path.join(tmp, "kaputt.zip"))), "veränderte ZIP abgelehnt (%s)" % r.get(os.path.join(tmp, "kaputt.zip")))
        ok(bool(r.get(os.path.join(tmp, "fremd.zip"))), "ZIP mit anderem Inhalt / anderer Version abgelehnt (%s)" % r.get(os.path.join(tmp, "fremd.zip")))
        ok(r.get(os.path.join(tmp, "fehlt.zip")) == "no data file", "fehlende ZIP erkannt")
        shutil.copy(os.path.join(tmp, "kaputt.zip"), zpfad)          # the program itself with a tampered zip next to it
        rc, out = im_programm(prog, 'print("ZD " + json.dumps([ns["ZD"]["ok"], ns["ZD"]["err"][:60], len(ns["DE"])]))', os.path.join(tmp, "h3b"))
        zd = zeile(out, "ZD")
        ok(rc == 0 and zd and zd[0] is False and "checksum" in zd[1], "Programm mit veränderter ZIP: nimmt sie nicht, läuft im Kern (%s)" % (zd or out[-500:]))
        open(zpfad, "wb").write(zbytes)

        print("4. Signatur (versions.json, Test-Schlüssel)")
        key = os.path.join(tmp, "test_schluessel.txt")
        open(key, "w").write(os.urandom(32).hex())
        code = r'''
ns["make_manifest"](sys.argv[2], "https://example.invalid/mw", sys.argv[3])
if not ns["_ED"]:
    ns["_ED"].extend(ns["_ed25519_impl"]())
pub = ns["_ED"][0](bytes.fromhex(open(sys.argv[3]).read().strip())).hex()
m = json.load(open(os.path.join(sys.argv[2], "versions.json")))
e = m["versions"][0]
d = e.get("data") or {}
so = ns["sig_ok"]
res = {"prog": so(e["version"], e["file"], e["sha256"], e.get("sig"), pub),
       "data": bool(d) and so(e["version"], d["file"], d["sha256"], d.get("sig"), pub),
       "data_size": d.get("size"), "data_file": d.get("file"),
       "tampered": so(e["version"], d.get("file"), ns["hashlib"].sha256(open(sys.argv[4], "rb").read()).hexdigest(), d.get("sig"), pub),
       "other_key": so(e["version"], d.get("file"), d.get("sha256"), d.get("sig")),
       "missing": so(e["version"], d.get("file"), d.get("sha256"), None, pub),
       "swap": so(e["version"], e["file"], d.get("sha256"), d.get("sig"), pub)}
print("SIG " + json.dumps(res))
'''
        rc, out = im_programm(prog, code, os.path.join(tmp, "h4"), [geraet, key, os.path.join(tmp, "kaputt.zip")])
        r = zeile(out, "SIG") or {}
        ok(r.get("prog") is True, "Programmdatei richtig signiert")
        ok(r.get("data") is True and r.get("data_file") == zf_name and r.get("data_size") == len(zbytes),
           "ZIP mit eigener Signatur, Grösse und SHA-256 unter «data» (%s)" % ({k: r.get(k) for k in ("data", "data_file", "data_size")}))
        ok(r.get("tampered") is False, "veränderte ZIP: Signatur passt nicht")
        ok(r.get("other_key") is False, "fremder Schlüssel (der echte öffentliche): Signatur passt nicht")
        ok(r.get("missing") is False, "fehlende Signatur: abgelehnt")
        ok(r.get("swap") is False, "Signatur der ZIP gilt nicht für eine andere Datei")
        if not r:
            print(out[-1500:])

        print("5. Ohne ZIP (Kern)")
        os.remove(zpfad)
        code = r'''
ws = ns["WebStream"](None)
ns["GAMESRV"]["port"] = 1
ns["CFG"]["https_extra"] = False
ws._serve = lambda app, ctx: None
ws.start()
c = ws.app.test_client()
hx = ns["_zd_hx"]({"Tour of this page": "Rundgang durch diese Seite"})
fx = c.get("/hilfe/fehler/DATA_MISSING")
res = {"ok": ns["ZD"]["ok"], "err": ns["ZD"]["err"], "de": ns["DE"].get("Tour of this page"), "ganz": ns["_HX_GUIDE2"],
       "en_da": ns["DE"].get("For everyone"), "en_tab": list(ns["_HX_TAUSCH"].get("For everyone") or ()),
       "tr_alle": sorted({ns["tr"]("Tour of this page", x) for x in ("de", "fr", "it", "rm", "en")}),
       "de_alarm": ns["DE"].get("Buttons in the push message: False alarm · Siren · Off (needs the address of this page for links)"),
       "tr_de": ns["tr"]("Tour of this page", "de"),
       "fr": ns["tr"]("Tour of this page", "fr"), "hx": list(hx["Tour of this page"]),
       "page": "/hilfe/fehler/DATA_MISSING" in ns["ZD_PAGE"], "fx": fx.status_code,
       "fx_text": "moveeye_daten" in fx.get_data(as_text=True) or "Zusatz" in fx.get_data(as_text=True),
       "health": [x.get("id") for x in (lambda h: h.get("items") if isinstance(h, dict) else h)(ns["health_check"]("de"))
                  if isinstance(x, dict) and x.get("id") == "zusatz"],
       "cfg": len(ns["CFG"]), "de_n": len(ns["DE"]), "alm": (lambda r: [r.status_code, r.get_data(as_text=True)])(c.get("/almanach"))}
# haupt-42 (27.12.2026): the pages without the zip gave error 500 (kq_role was only in the zip)
ws.app.testing = False; ws.app.config["PROPAGATE_EXCEPTIONS"] = False
res["seiten"] = {p: c.get(p).status_code for p in ("/diary", "/more", "/messages", "/log", "/cams", "/zones", "/help", "/tools", "/tausch", "/settings", "/protect", "/recordings")}
ns["sight_load"]()
res["leer"] = [c.get("/diary?lang=" + x).get_data(as_text=True) for x in ("de", "fr", "it", "rm", "en")]
ns["SIGHT"]["list"].append({"id": "x1", "kind": "animal", "label": "cat", "img": "a_1.jpg", "start": "2026-12-01T20:00:00", "dur": 3})
res["voll"] = c.get("/diary?lang=de").get_data(as_text=True)
print("KERN " + json.dumps(res, ensure_ascii=False))
'''
        rc, out = im_programm(prog, code, os.path.join(tmp, "h5"))
        r = zeile(out, "KERN") or {}
        ok(rc == 0 and r.get("ok") is False and r.get("err") == "missing", "lädt ohne ZIP, kein Absturz (%s)" % (r.get("err") if r else out[-1200:]))
        ok(r.get("seiten") and set(r["seiten"].values()) == {200}, "ohne ZIP keine Seite mit Fehler 500 (%s)" % r.get("seiten"))
        ok([w in x and "Zusatzdaten fehlen" in x for w, x in zip(("Noch keine Einträge", "Pas encore d’entrées", "Ancora nessuna voce", "Anc naginas endataziuns", "No entries yet"),
                                                               r.get("leer") or [])] == [True] * 5, "/diary ohne ZIP: «Noch keine Einträge» (5 Sprachen) und der Hinweis")
        ok("Zusatzdaten fehlen" in r.get("voll", "") and "Noch keine Einträge" not in r.get("voll", ""), "/diary ohne ZIP mit einem Eintrag: nur der Hinweis, nie «keine Einträge»")
        alm = r.get("alm") or [0, ""]
        ok(alm[0] == 200 and "Notrufnummern" in alm[1] and "Zusatzdaten fehlen" in alm[1] and "ALMANAC_WEITER" not in alm[1],
           "/almanach ohne ZIP: das Kapitel «Notfall» als einfache Seite mit dem Hinweis (%s)" % alm[0])
        ok(re.search(r'<body><a class="z" href="/more">‹ Mehr</a>', alm[1]) and "min-height:44px" in alm[1],
           "/almanach ohne ZIP: ganz oben ein Weg zurück zu «Mehr» (44 px hoch, ein einfacher Link)")
        # Hauptdatei kleiner, dritte Runde (14.11.2026, ZD_HX_DE_ZIP): Alarm / Push / Schutz behalten ihr Deutsch in der
        # Hauptdatei (ZD_HX_DE_BLEIBT); die anderen Tabellen _HX… behalten nur die englischen Schlüssel - ohne ZIP Englisch.
        # Vierte Runde (24.12.2026, ZD_HX_GANZ): was das Programm nur mit hx_register einträgt, steht samt Schlüsseln in der ZIP. Dort
        # ist der Schlüssel nicht mehr in DE; dass trotzdem nichts abstürzt, sichert de_zugriffe() (kein ungeschütztes DE[k])
        ok(str(r.get("de_alarm", "")).startswith("Knöpfe in der Push-Nachricht"), "Deutsch der Alarm-Texte (_HX_ALARM) bleibt in der Hauptdatei")
        ok(r.get("en_da") == "For everyone" and r.get("en_tab") == ["For everyone"] * 4,
           "andere Tabellen _HX… (hier _HX_TAUSCH): ohne ZIP der Schlüssel da, Text englisch, kein Absturz (%s)" % r.get("en_da"))
        ok(r.get("ganz") == {} and r.get("de") is None and r.get("tr_de") == "Tour of this page" and r.get("tr_alle") == ["Tour of this page"],
           "nur eingetragene Tabellen (hier _HX_GUIDE2): ganz in der ZIP, ohne ZIP der Text englisch, kein Absturz (%s)" % r.get("tr_de"))
        offen = de_zugriffe()
        ok(not offen, "kein ungeschütztes DE[k] / TRX[…][k] im Betrieb (ohne ZIP fehlen Schlüssel): %s" % (offen[:5] or "0"))
        ok(r.get("fr") == "Tour of this page" and r.get("hx") == ["Rundgang durch diese Seite", "Tour of this page",
                                                                    "Tour of this page", "Rundgang durch diese Seite"],
           "Französisch / Italienisch zeigen Englisch, Romanisch Deutsch")
        ok(r.get("page") is True, "Hinweis-Seite mit «Jetzt nachladen» (/hilfe/fehler/DATA_MISSING)")
        ok(r.get("fx") == 200 and r.get("fx_text"), "Fehler-Hilfe DATA_MISSING erreichbar (%s)" % r.get("fx"))
        ok(r.get("health") == ["zusatz"], "Selbst-Check meldet die fehlende Zusatzdatei")

        print("6. Grössen-Grenze (bauen.py)")
        buf = io.StringIO()
        old = sys.stdout
        sys.stdout = buf
        try:
            a1 = bauen.groesse_pruefen("x" * int(3.9 * 1048576))
            o1 = buf.getvalue(); buf.truncate(0); buf.seek(0)
            a2 = bauen.groesse_pruefen("x" * int(4.5 * 1048576))
            o2 = buf.getvalue(); buf.truncate(0); buf.seek(0)
            a3 = bauen.groesse_pruefen("x" * (5 * 1048576 + 1))
            o3 = buf.getvalue()
        finally:
            sys.stdout = old
        ok(a1 and not o1, "3.9 MiB: ok, keine Meldung")
        ok(a2 and "WARNUNG" in o2, "4.5 MiB: Warnung")
        ok(not a3 and "ZU GROSS" in o3, "über 5 MiB: Abbruch")
        n_ = len(text.encode())                     # gleiche Grenze wie bauen.py / versionen.py: Warnung ab 4 MiB, Abbruch ab 5 MiB
        if n_ > 4 * 1048576:
            print("  Hinweis: Hauptdatei %.2f MiB - über 4 MiB (Warnung), mehr in die Zusatzdatei" % (n_ / 1048576))
        ok(n_ < 5 * 1048576, "Hauptdatei unter 5 MiB (%d Bytes, %.2f MiB)" % (n_, n_ / 1048576))

        print("7. Ausgelagerte Teile (Programmtext in der ZIP, «Auslagern» 16.12.2026)")
        rc, out = im_programm(prog, AUSGELAGERT_OHNE, os.path.join(tmp, "h7"))
        r = zeile(out, "OHNE")
        if not r:
            print(out[-2500:])
            r = {}
        ok(rc == 0 and r.get("zd") is False, "ohne ZIP: MoveEye lädt (%s)" % (r.get("zd") if r else "Absturz"))
        ok(r.get("weg") == [], "ohne ZIP fehlen die ausgelagerten Funktionen (noch da: %s)" % r.get("weg"))
        ok(r.get("cfg") == [], "ohne ZIP: ihre Einstellungen bleiben (fehlen: %s)" % r.get("cfg"))
        ok(r.get("sperre") == [], "ohne ZIP: Schlüssel / Listen nie für Benutzer, App-Schlüssel, Bedienermodus (fehlen: %s)" % r.get("sperre"))
        ok(r.get("behalten") is True, "ohne ZIP: gespeicherte Werte (Sender, Funk-Schlüssel, GitHub-Schlüssel …) gehen beim Speichern nicht verloren")
        ok(r.get("pins") is True, "ohne ZIP: Pins der Thermal-90 wählbar (ohne GPIO 6 / 16 der X1206)")
        ok(r.get("dk") is True, "ohne ZIP: Testversion findet dk_platform / dk_check_dir / dk_free / dk_quiet / dk_push / _dk_t / DK")
        ok(r.get("radio") is True, "ohne ZIP: radio_yield (Sirene 250, auch mit dem Haken von Vorlesen) läuft, Wecker nimmt die Melodie, Taste sagt «Radio fehlt»")
        ok(r.get("alarm") is True, "ohne ZIP: push_alert und Notifier.person / prealarm (Nacht-Haken) laufen ohne Fehler, zuerst der alte Ablauf")
        ok(r.get("mikro") is True, "ohne ZIP: AudioMonitor._chunk = Haken der Hauptdatei, ohne Leser wie Morse")
        ok(r.get("nacht") is True, "ohne ZIP: Schutz nach abgebrochenem Nacht-Testlauf zurück (_nacht_restore / _nacht_boot), nacht_may")
        ok(r.get("ersatz") is True, "ohne ZIP: fotaq_state / fotaq_action, ginv_routes / ginv_state, VL_PLAYER_JS = \"\" (%s)" % r.get("ersatz_info"))
        ok(r.get("web") == [200, 503, 503], "ohne ZIP: /api/party antwortet, /almanach/vorlesen sagt «Zusatzdaten fehlen» (%s)" % r.get("web"))

        open(zpfad, "wb").write(zbytes)
        rc, out = im_programm(prog, AUSGELAGERT_MIT, os.path.join(tmp, "h7b"))
        r = zeile(out, "MIT") or {}
        ok(rc == 0 and r.get("zd") is True and r.get("fehlt") == [], "mit ZIP: alle ausgelagerten Funktionen da (fehlen: %s)" % (r.get("fehlt") if r else out[-800:]))
        ok(r.get("leser") == ["funk_on", "mfsk_on"] and r.get("chunk") is True,
           "mit ZIP: Mikrofon-Leser in der Reihenfolge Funk, Mehrton (Mehrton fragt zuerst), ein Haken an AudioMonitor._chunk (%s)" % r.get("leser"))
        os.remove(zpfad)
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("\n" + ("Zusatzdaten-Test OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
