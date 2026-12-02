#!/usr/bin/env python3
"""Test «🔄 Homepage (Host)» – den Homepage-Ordner selbst finden (Teil 639zzzzw_hp_selbst, hs_scan / hs_resolve / hs_pick).

Nur lokale Ordnerbäume in einem eigenen Temp-Ordner (nie der echte Webspace, kein Netz: die Quelle zeigt auf einen
geschlossenen Port). Geprüft:
  1) ein Treffer (public_html/moveeye mit Startseite + Pakete/ Sim/) -> automatisch genommen, «Ordner automatisch gefunden»
     in Protokoll und Status, die Schreibprobe hinterlässt nichts und legt keine Ordner an; nach dem Neustart ohne neue Suche
  1b) Treffer ohne Startseite: Sim/index.html des Browser-Simulators + Roboter/ -> automatisch; Labor-Titel, Godot-Seite ohne
     Lader, Sim/ allein -> nicht; Startseiten-Ordner + Sim-Ordner = zwei Treffer -> Auswahl
  2) keiner: Ordner ohne Startseite / nur ein Unterordner / zu tief / versteckt / über einen Symlink -> nichts genommen, nichts
     geschrieben, Kandidaten ohne Startseite auf der Seite
  3) zwei Treffer -> nichts genommen, nichts geschrieben, beide als Kandidaten
  4) falscher Ordner (fremde index.html + Pakete/ Sim/) -> kein Treffer
  5) Vorrang: gespeicherte Wahl (per Knopf, nur über die Kennung der Suche) vor der Suche, MW_HP_ORDNER vor beidem; ein Pfad
     ausserhalb des Suchbereichs in den Einstellungen gilt nicht; Wahl aufheben
  6) nicht beschreibbar (ein Ordner liegt, wo die Probe schreibt; ohne root zusätzlich chmod 0500) -> nicht genommen, Meldung
  7) Host-Sperre: die Probe darf nur im Faden «hp-selbst» und nur im gefundenen Ordner schreiben
  8) Seite + API (nur Admin), Texte in 5 Sprachen, Formatierung in node, Dauer der Suche

  python3 werkzeuge/hp_ordner_test.py [--datei webcam_bewegung_X_Y_Z.py]
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import threading
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []
N = {"ok": 0}


def ok(cond, what):
    if cond:
        N["ok"] += 1
    else:
        FEHLER.append(what)
        print("  ✗ " + what, flush=True)


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


def lade(datei, home):
    os.environ["MOTIONWATCH_HOME"] = home
    ns = {"__name__": "mw_ho_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["DATA_DIR"] = home
    return ns


def alle_dateien(root):
    return sorted(os.path.relpath(os.path.join(d, f), root) for d, _n, fs in os.walk(root) for f in fs)


def alle_ordner(root):
    return sorted(os.path.relpath(os.path.join(d, x), root) for d, ns, _f in os.walk(root) for x in ns)


def main():
    ap = argparse.ArgumentParser(description="Homepage-Ordner selbst finden (lokale Ordnerbäume)")
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei) if a.datei else neueste()
    tmp = tempfile.mkdtemp(prefix="mw_ho_")
    try:
        lauf(datei, tmp)
    finally:
        os.environ.pop("MW_HP_ORDNER", None)
        for dp, dn, _fn in os.walk(tmp):
            for d in dn:
                try:
                    os.chmod(os.path.join(dp, d), 0o700)
                except OSError:
                    pass
        shutil.rmtree(tmp, ignore_errors=True)
    print(f"Homepage-Ordner-Test: {N['ok']} ok, {len(FEHLER)} Fehler")
    return 1 if FEHLER else 0


def lauf(datei, tmp):
    home = os.path.join(tmp, "daten")
    os.makedirs(home)
    os.environ.pop("MW_HP_ORDNER", None)
    ns = lade(datei, home)
    logs = []
    ns["log_event"] = lambda k, t: logs.append(t)
    ok("hs_scan" in ns and "hs_resolve" in ns, "Teil geladen (hs_scan / hs_resolve)")
    ok(bool(ns["hp_selbst_selftest"]()), "Selbsttest 639zzzzw_hp_selbst")
    ns.update(HS_TEST_HTTP=True, HS_QUELLE="http://127.0.0.1:9/")     # kein Netz: Port 9 ist zu
    ns["HOST"]["on"] = True
    start = ns["hp_index_html"]([], False, False).encode("utf-8")       # die echte Startseite der Homepage
    welten = [0]

    def welt():
        """ein neuer Baum: <w>/x/host/prog = Programmordner (Suche 3 Ebenen hoch bis <w>)"""
        welten[0] += 1
        w = os.path.join(tmp, "w%d" % welten[0])
        prog = os.path.join(w, "x", "host", "prog")
        os.makedirs(prog)
        with open(os.path.join(prog, "webcam_bewegung_9_9_9.py"), "w") as f:
            f.write("# Programm\n")
        ns["HS_SCAN_FROM"] = prog
        ns["CFG"]["hs_dir_pick"] = ""
        ns["HS"].update(root="", src="", probe="")
        try:
            os.remove(ns["_hs_file"]())
        except OSError:
            pass
        return w

    def hp(path, subs=("Pakete", "Sim"), index=start):
        os.makedirs(path, exist_ok=True)
        for s in subs:
            os.makedirs(os.path.join(path, s), exist_ok=True)
        if index is not None:
            with open(os.path.join(path, "index.html"), "wb") as f:
                f.write(index)
        return os.path.realpath(path)

    print("1) ein Treffer", flush=True)
    w = welt()
    p1 = hp(os.path.join(w, "public_html", "moveeye"))
    vorher_d, vorher_o = alle_dateien(w), alle_ordner(w)
    n0 = len(logs)
    st = ns["hs_run"]()
    ok(ns["HS"]["src"] == "auto" and ns["hs_dir"]() == p1 and st.get("auto_dir") == p1, f"automatisch genommen ({ns['HS']['src']}, {st.get('auto_dir')})")
    ok(any("folder found automatically: " in x and x.endswith(ns["_hs_short"](p1)) for x in logs[n0:]), f"im Protokoll: {logs[n0:]}")
    ok(st["err"] and st["err"][0].startswith("versions.json not reachable"), f"danach die normale Arbeit (hier ohne Netz: {st['err']})")
    stt = ns["hs_status"]()
    ok(stt["src"] == "auto" and stt["dir_show"] == ns["_hs_short"](p1) and stt["dir_ok"] and stt["dir_set"] and stt["cands"] == [],
       f"Status: Ordner automatisch gefunden ({stt['src']}, {stt['dir_show']})")
    nach = [f for f in alle_dateien(w) if f not in vorher_d]
    ok(nach == [] or all(f.startswith(os.path.relpath(p1, w) + os.sep) for f in nach), f"nur im gefundenen Ordner geschrieben ({nach})")
    ok(not [f for f in alle_dateien(w) if "schreibprobe" in f], "keine Probe-Datei übrig")
    ns["HS"].update(root="", src="")                          # «Neustart»: die Suche läuft nicht nochmals, der Ordner gilt weiter
    alt = ns["hs_scan"]
    ns["hs_scan"] = lambda: (_ for _ in ()).throw(AssertionError("keine neue Suche"))
    try:
        r = ns["hs_resolve"](ns["hs_state"](), scan=True)
        ok(r == (p1, "auto"), f"nach dem Neustart ohne neue Suche ({r})")
    finally:
        ns["hs_scan"] = alt
    # die Probe allein (ohne hs_run) legt keine Ordner an
    w = welt()
    p1b = hp(os.path.join(w, "www"), subs=("Sim", "Roboter"))
    r = ns["hs_resolve"](ns["hs_state"](), scan=True)
    ok(r == (p1b, "auto") and sorted(os.listdir(p1b)) == ["Roboter", "Sim", "index.html"], f"Probe: nichts angelegt ({sorted(os.listdir(p1b))})")
    os.remove(os.path.join(p1b, "index.html"))                # später keine Startseite mehr: gilt nicht mehr, neue Suche
    st = ns["hs_state"]()
    r = ns["hs_resolve"](st, scan=True)
    ok(r == ("", "") and not st.get("auto_dir"), f"Startseite weg: nicht mehr genommen ({r})")

    print("1b) Treffer über Sim/ (Simulator im Browser, ohne Startseite)", flush=True)
    def sim_seite(path, titel="MoveEye Sim 3D", teile=True):
        os.makedirs(path, exist_ok=True)
        with open(os.path.join(path, "index.html"), "w", encoding="utf-8") as f:     # wie sim_web_paket.py (Godot-Vorlage + Lader)
            f.write("<!DOCTYPE html><html><head><title>%s</title></head><body><script src=\"index.js?v=abc\"></script><script>"
                    "setStatusMode('progress');%s const PARTS = ['index_pck1.wasm'];</script></body></html>" % (titel, "\t\t/*mw-teile*/" if teile else ""))
    w = welt()
    s1 = hp(os.path.join(w, "public_html", "moveeye"), subs=("Sim", "Roboter"), index=None)
    sim_seite(os.path.join(s1, "Sim"))
    hp(os.path.join(w, "www", "nur-sim"), subs=("Sim",), index=None)                       # Sim/ allein: kein Kandidat
    sim_seite(os.path.join(w, "www", "nur-sim", "Sim"))
    l1 = hp(os.path.join(w, "www", "labor"), subs=("Sim", "Pakete"), index=None)           # Titel des Roboter-Labors: kein Treffer
    sim_seite(os.path.join(l1, "Sim"), titel="MoveEye Roboter-Labor")
    g1 = hp(os.path.join(w, "htdocs", "godot"), subs=("Sim", "Grossvater"), index=None)    # Godot-Seite ohne den Lader: kein Treffer
    sim_seite(os.path.join(g1, "Sim"), teile=False)
    st = ns["hs_run"]()
    sc = {c["p"]: c for c in st["scan"]["cands"]}
    ok(ns["HS"]["src"] == "auto" and ns["hs_dir"]() == s1 and sc[s1]["why"] == "sim", f"Sim/ + Roboter/: automatisch ({ns['HS']['src']}, {sc.get(s1)})")
    ok(sorted(sc) == sorted([s1, l1, g1]) and not sc[l1]["hit"] and not sc[g1]["hit"], f"Labor-Titel / ohne Lader / Sim allein: kein Treffer ({sc})")
    ns["HS"].update(root="", src="")
    ok(ns["hs_resolve"](ns["hs_state"](), scan=False) == (s1, "auto"), "nach dem Neustart gilt der Sim-Treffer weiter")
    pg = open(os.path.join(REPO, "simulator3d", "project.godot"), encoding="utf-8").read()
    lader = open(os.path.join(REPO, "werkzeuge", "sim_web_paket.py"), encoding="utf-8").read()
    ok('config/name="MoveEye Sim 3D"' in pg and ns["HS_SIM_MARKS"][0] == "<title>MoveEye Sim 3D</title>" and "/*mw-teile*/" in lader,
       "Markierung passt zum Simulator (config/name) und zum Lader von sim_web_paket.py")
    w = welt()
    m1 = hp(os.path.join(w, "public_html", "a"))
    m2 = hp(os.path.join(w, "public_html", "b"), subs=("Sim", "Grossvater"), index=None)
    sim_seite(os.path.join(m2, "Sim"))
    vorher = alle_dateien(w)
    st = ns["hs_run"]()
    stt = ns["hs_status"]()
    ok(st["err"][0] == "no_dir" and alle_dateien(w) == vorher and sorted((c["show"], c["why"]) for c in stt["cands"])
       == sorted([(ns["_hs_short"](m1), "start"), (ns["_hs_short"](m2), "sim")]), f"Startseite + Sim-Ordner: zwei Treffer, Auswahl ({stt['cands']})")

    print("2) kein Treffer", flush=True)
    w = welt()
    ohne = hp(os.path.join(w, "public_html", "ohne"), index=None)            # ohne Startseite: Kandidat, kein Treffer
    hp(os.path.join(w, "htdocs", "einer"), subs=("Sim",))                     # nur ein Unterordner
    hp(os.path.join(w, "a", "b", "c", "d", "tief"))                           # zu tief (Tiefe 5 unter <w>)
    hp(os.path.join(w, ".versteckt", "hp"))                                   # versteckt
    draussen = hp(os.path.join(tmp, "draussen", "hp"))                        # nur über einen Symlink erreichbar
    os.symlink(draussen, os.path.join(w, "link"))
    os.symlink(os.path.join(draussen, "Sim"), os.path.join(ohne, "Grossvater"))  # Symlink zählt nicht als Unterordner
    vorher = alle_dateien(w) + alle_dateien(draussen)
    st = ns["hs_run"]()
    stt = ns["hs_status"]()
    ok(st["err"] and st["err"][0] == "no_dir" and ns["HS"]["src"] == "", f"nichts genommen ({st['err']})")
    ok(alle_dateien(w) + alle_dateien(draussen) == vorher, "nichts geschrieben")
    ok([c["show"] for c in stt["cands"]] == [ns["_hs_short"](ohne)] and stt["cands"][0]["hit"] is False
       and stt["cands"][0]["subs"] == ["Pakete", "Sim"], f"Kandidat ohne Startseite auf der Seite ({stt['cands']})")
    ok(not stt["scan_full"] and (st["scan"]["ms"] < 2000), f"Suche schnell und vollständig ({st['scan']['ms']} ms)")

    print("3) zwei Treffer", flush=True)
    w = welt()
    a1 = hp(os.path.join(w, "public_html", "moveeye"))
    a2 = hp(os.path.join(w, "x", "web"), subs=("Roboter", "Grossvater", "Pakete"))
    vorher = alle_dateien(w)
    st = ns["hs_run"]()
    stt = ns["hs_status"]()
    ok(st["err"][0] == "no_dir" and ns["HS"]["src"] == "" and alle_dateien(w) == vorher, "zwei Treffer: nichts genommen, nichts geschrieben")
    ok(sorted(c["show"] for c in stt["cands"] if c["hit"]) == sorted(ns["_hs_short"](x) for x in (a1, a2)), f"beide als Kandidaten ({stt['cands']})")
    ok(all(re.fullmatch(r"[0-9a-f]{12}", c["id"]) and "p" not in c for c in stt["cands"]), "Kandidaten: Kennung, kein Rohpfad-Feld")

    print("4) falscher Ordner ohne Markierung", flush=True)
    w = welt()
    fremd = hp(os.path.join(w, "public_html"), index=b"<!doctype html><title>MoveEye</title><h1>Meine Seite</h1>")
    hp(os.path.join(w, "public_html", "blog"), index=start.replace(b'class="tile t-', b'class="kachel t-'))
    st = ns["hs_run"]()
    stt = ns["hs_status"]()
    ok(st["err"][0] == "no_dir" and not any(c["hit"] for c in stt["cands"]) and ns["_hs_short"](fremd) in [c["show"] for c in stt["cands"]],
       f"fremde index.html: kein Treffer ({stt['cands']})")

    print("5) Vorrang: Wahl und Umgebungsvariable", flush=True)
    w = welt()
    b1 = hp(os.path.join(w, "public_html", "moveeye"))
    b2 = hp(os.path.join(w, "www", "alt"), index=None)
    ns["hs_run"]()
    ok(ns["HS"]["src"] == "auto" and ns["hs_dir"]() == b1, "zuerst: automatisch")
    st = ns["hs_state"]()                                      # die Liste der Suche (wie auf der Seite nach «keiner / mehrere»)
    st["scan"] = ns["hs_scan"]()
    ns["hs_save"](st)
    c2 = next(c for c in st["scan"]["cands"] if c["p"] == b2)
    saved = []
    ns["save_settings"] = lambda *a, **k: saved.append(dict(ns["CFG"]))
    okk, err = ns["hs_action"]({"action": "pick", "id": c2["id"]})
    ok(okk and ns["CFG"]["hs_dir_pick"] == b2 and saved and ns["hs_dir"]() == b2, f"Wahl per Knopf gespeichert ({okk}, {err})")
    st = ns["hs_run"]()
    ok(ns["HS"]["src"] == "pick" and ns["hs_dir"]() == b2 and os.path.isdir(os.path.join(b2, "Roboter")),
       f"gespeicherte Wahl vor der Suche (die Schreibprobe legt dort die Ordner an) ({ns['HS']['src']})")
    ok(any("folder chosen by the administrator" in x for x in logs), "Wahl im Protokoll")
    okk, err = ns["hs_action"]({"action": "pick", "id": "0123456789ab"})
    ok(not okk and "not in the list" in err, f"unbekannte Kennung: abgelehnt ({err})")
    okk, err = ns["hs_action"]({"action": "pick", "id": c2["id"], "p": "/etc"})
    ok(okk and ns["CFG"]["hs_dir_pick"] == b2, "ein mitgeschickter Pfad wird nie benutzt")
    ns["CFG"]["hs_dir_pick"] = os.path.realpath(hp(os.path.join(tmp, "anderswo", "hp")))   # wie über /api/settings gesetzt
    st = ns["hs_state"]()
    r = ns["hs_resolve"](st, scan=False)
    ok(r[1] != "pick" and st["pick_bad"], f"Pfad ausserhalb des Suchbereichs: gilt nicht ({r})")
    ns["CFG"]["hs_dir_pick"] = "/proc"
    ok(ns["hs_resolve"](ns["hs_state"](), scan=False)[1] != "pick", "Systemordner: gilt nicht")
    ns["CFG"]["hs_dir_pick"] = b2
    env = hp(os.path.join(tmp, "env-hp"), index=None)
    os.environ["MW_HP_ORDNER"] = env
    try:
        ok(ns["hs_resolve"](ns["hs_state"](), scan=True) == (env, "env") and ns["hs_dir"]() == env, "MW_HP_ORDNER vor der Wahl")
        okk, err = ns["hs_action"]({"action": "pick", "id": c2["id"]})
        ok(not okk and "MW_HP_ORDNER" in err, "mit Variable: keine Wahl")
        stt = ns["hs_status"]()
        ok(stt["src"] == "env" and stt["dir_name"] == "env-hp" and stt["cands"] == [] and env not in json.dumps(stt), "Status mit Variable: nur der Ordnername")
    finally:
        os.environ.pop("MW_HP_ORDNER")
    okk, err = ns["hs_action"]({"action": "unpick"})
    ok(okk and ns["CFG"]["hs_dir_pick"] == "" and ns["hs_resolve"](ns["hs_state"](), scan=True) == (b1, "auto"), "Wahl aufheben: wieder die Suche")

    print("6) nicht beschreibbar", flush=True)
    w = welt()
    c1 = hp(os.path.join(w, "public_html", "moveeye"))
    os.makedirs(os.path.join(c1, ".moveeye-schreibprobe.tmp", "voll"))   # die Probe kann ihre Datei nicht umbenennen (auch als root)
    st = ns["hs_run"]()
    stt = ns["hs_status"]()
    ok(st["err"][0] == "no_dir" and ns["HS"]["src"] == "" and stt["auto_bad"] and stt["auto_bad"][0] == ns["_hs_short"](c1)
       and "./" in stt["auto_bad"][1], f"Treffer ohne Schreibrecht: nicht genommen, gemeldet ({stt['auto_bad']})")
    ok(sorted(os.listdir(c1)) == [".moveeye-schreibprobe.tmp", "Pakete", "Sim", "index.html"], "nichts geschrieben")
    if os.geteuid() != 0:
        shutil.rmtree(os.path.join(c1, ".moveeye-schreibprobe.tmp"))
        os.chmod(os.path.join(c1, "Sim"), 0o500)
        st = ns["hs_run"]()
        ok(ns["HS"]["src"] == "" and "Sim/" in (st.get("auto_bad") or ["", ""])[1] and "EACCES" in st["auto_bad"][1], f"chmod 0500: EACCES ({st.get('auto_bad')})")
        os.chmod(os.path.join(c1, "Sim"), 0o700)
    else:
        print("  (als root: chmod-Fall übersprungen, der Ordner-statt-Datei-Fall prüft dasselbe)")

    print("7) Host-Sperre", flush=True)
    w = welt()
    d1 = hp(os.path.join(w, "public_html", "moveeye"))
    ns["HOST"]["roots"] = (os.path.realpath(home),)
    res = {}

    def im_faden():
        res["vorher"] = ns["_host_path_ok"](os.path.join(d1, "x"))
        res["r"] = ns["hs_resolve"](ns["hs_state"](), scan=True)
        res["nachher"] = ns["_host_path_ok"](os.path.join(d1, "x"))
        res["anderswo"] = ns["_host_path_ok"](os.path.join(w, "x"))
    real_open = ns["hs_write_check"]
    seen = {}

    def wc(root, mk=True):                                     # während der Probe: nur der Kandidat ist offen
        seen["probe"] = ns["_host_path_ok"](os.path.join(root, ".p"))
        seen["anderswo"] = ns["_host_path_ok"](os.path.join(w, ".p"))
        return real_open(root, mk)
    ns["hs_write_check"] = wc
    t = threading.Thread(target=im_faden, name="hp-selbst")
    t.start(); t.join()
    ns["hs_write_check"] = real_open
    ok(res.get("r") == (d1, "auto") and res["vorher"] is False and res["nachher"] is True and res["anderswo"] is False
       and seen == {"probe": True, "anderswo": False}, f"Faden hp-selbst: Probe nur im Kandidaten ({res}, {seen})")
    ok(not ns["_host_path_ok"](os.path.join(d1, "x")) and ns["HS"]["probe"] == "", "andere Fäden: nie im Homepage-Ordner")
    ns["HOST"]["roots"] = ()

    print("8) Seite, API, Texte", flush=True)
    w = welt()
    e1 = hp(os.path.join(w, "public_html", "eins"))
    hp(os.path.join(w, "public_html", "zwei"))
    ns["hs_run"]()
    ns["CFG"].update(https_extra=False, lang="de", setup_done=True)
    PW = "Admin-" + base64.b16encode(os.urandom(6)).decode().lower()
    assert ns["web_pw_set"](PW)[0]
    okk, err = ns["users_action"]({"action": "add", "name": "Anna", "password": "anna-pass-1", "role": "family"})
    assert okk, err
    ns["HS"]["run"] = True
    ws = ns["WebStream"](None); ws._serve = lambda app, ctx: None; ws.start()
    c = ws.app.test_client(use_cookies=False)
    hd = lambda u, pw: {"Authorization": "Basic " + base64.b64encode(f"{u}:{pw}".encode()).decode()}
    H, HA = hd("admin", PW), hd("Anna", "anna-pass-1")
    j = c.get("/api/hp_selbst", headers=H).get_json()
    ok(len(j["cands"]) == 2 and j["src"] == "" and j["err"][0] == "no_dir", f"API: zwei Kandidaten ({j.get('cands')})")
    cid = next(x["id"] for x in j["cands"] if x["show"] == ns["_hs_short"](e1))
    r4 = c.post("/api/hp_selbst", json={"action": "pick", "id": cid}, headers=HA)
    ok(r4.status_code == 403 and ns["CFG"]["hs_dir_pick"] == "", "Wahl: nur der Admin")
    r3 = c.post("/api/hp_selbst", json={"action": "pick", "id": cid}, headers=H)
    j3 = r3.get_json()
    ok(r3.status_code == 200 and j3["src"] == "pick" and j3["dir_show"] == ns["_hs_short"](e1) and ns["CFG"]["hs_dir_pick"] == e1,
       f"Wahl über die API ({r3.status_code}, {j3.get('src')}, {j3.get('error')})")
    r5 = c.post("/api/hp_selbst", json={"action": "pick", "id": "ffffffffffff", "lang": "fr"}, headers=H)
    ok(r5.status_code == 400 and "liste" in (r5.get_json() or {}).get("error", "").lower(), f"unbekannte Kennung (fr): {r5.get_json().get('error')}")
    html = c.get("/hp-selbst", headers=H).get_data(as_text=True)
    ok("hs-cands" in html and "hsCand" in html and "Mögliche Homepage-Ordner" in html, "Seite: Karte mit den Kandidaten")
    js = "\n".join(re.findall(r"<script>(.*?)</script>", html, re.S))
    f = os.path.join(tmp, "seite.js")
    with open(f, "w") as fh:
        fh.write(js)
    if shutil.which("node"):
        rr = subprocess.run(["node", "--check", f], capture_output=True, text=True)
        ok(rr.returncode == 0, "JS der Seite: node --check " + rr.stderr[-300:])
        for L, want in (("de", "Ordner automatisch gefunden: "), ("fr", "Dossier trouvé automatiquement : "), ("it", "Cartella trovata automaticamente: "),
                        ("rm", "Ordinatur chattà automaticamain: "), ("en", "Folder found automatically: ")):
            D = {k: ns["tr"](k, L) for k in ns["HS_TEXTS"]} if L != "en" else {}
            code = ns["HS_FMT_JS"] + "\nconst D=" + json.dumps(D) + ",t=k=>D[k]||k;\n" \
                "console.log(JSON.stringify({a:hsSrc({src:'auto',dir_show:'~/public_html/moveeye'},t)," \
                "z:hsErr({err:['no_dir',''],env:'MW_HP_ORDNER',cands:[{hit:1},{hit:1}]},t),k:hsErr({err:['no_dir',''],env:'MW_HP_ORDNER',cands:[{hit:0}]},t)," \
                "n:hsErr({err:['no_dir',''],env:'MW_HP_ORDNER',cands:[]},t),c:hsCand({show:'~/x',hit:1,subs:['Pakete','Sim']},t)," \
                "s:hsCand({show:'~/y',hit:1,why:'sim',subs:['Sim','Roboter']},t),o:hsCand({show:'~/z',hit:0,why:'',subs:['Sim','Pakete']},t)}));"
            rr = subprocess.run(["node", "-e", code], capture_output=True, text=True)
            out = json.loads(rr.stdout or "{}")
            ok(out.get("a") == want + "~/public_html/moveeye" and len({out.get("z"), out.get("k"), out.get("n")}) == 3
               and "MW_HP_ORDNER" in out.get("n", "") and out.get("c", {}).get("subs") == "Pakete/ Sim/"
               and len({out.get(x, {}).get("line", "")[4:] for x in ("c", "s", "o")}) == 3 and "Sim/" in out.get("s", {}).get("line", "")[4:],
               f"Formatierung ({L}): {out}")
    for L in ("de", "fr", "it", "rm"):
        ok(all(ns["tr"](k, L) != k or L == "it" and k == "Homepage (host)" for k in ns["HS_TEXTS"]), f"Texte {L}")
    # jeder Text, den die Seite über t() zeigt (auch Fehler, «nie», «keiner», Paketnamen, «prüft» / «lädt»), in allen Sprachen
    keys = set(re.findall(r'\bt\("([^"]+)"\)', ns["HS_PAGE"])) | set(ns["HS_LABEL"].values()) | {"checking", "fetching", "never", "none", "Error"}
    keys |= {k for k in ns["HS_TEXTS"]}
    gleich = {("it", "Homepage (host)")}
    for L in ("de", "fr", "it", "rm"):
        fehlt = sorted(k for k in keys if ns["tr"](k, L) == k and (L, k) not in gleich)
        ok(not fehlt, f"Seite {L}: jeder Text übersetzt ({fehlt[:5]})")
    hs_de = ns["_HS_DE"]
    ok(all(hs_de.get(k) for k in keys if k in ns["HS_TEXTS"]) and "Error" in hs_de and "never" in hs_de, "Deutsch der Seite (I18N.de) vollständig")
    hl = ns["HELP_PAGE"]
    ok("Ordner automatisch gefunden" in hl and "Folder found automatically" in hl
       and all(ns["HELP_X"].get(L) is None or "MW_HP_ORDNER" in ns["HELP_X"][L] and "Grossvater/" in ns["HELP_X"][L] for L in ("fr", "it", "rm")),
       "Anleitung in 5 Sprachen")
    ok(not any(PW in x for x in logs), "kein Passwort im Protokoll")


if __name__ == "__main__":
    sys.exit(main())
