#!/usr/bin/env python3
"""Test «Passwort & Benutzer» einklappbar im Pi-Fenster (Tkinter; Teil 573 + 570, MoveEye 4.95.1).

Entscheide des Besitzers (Codewort 15.12.2026 12:08): im Desktop-Fenster die Seite «Passwort & Benutzer» genau wie in der Webseite
4.94.0 einklappbar – gleiche sechs Bereiche (Verschlüsselte Verbindung, Web-Passwort, Benutzer (n), Vertrauenswürdige Geräte (n),
App-Schlüssel (n), Sicherheits-Check), jeder mit ▸ / ▾-Kopfzeile, beim Start alle zu, Zähler nur bei Listen; das Fenster merkt sich
den Zustand NICHT (nach Neustart alles zu). Nichts entfernen.

  python3 werkzeuge/sicherheit_klappen_fenster_test.py [--datei X.py] [--bilder ORDNER]

Echtes tkinter unter Xvfb (startet selbst einen Xvfb, wenn kein DISPLAY da ist); ohne tkinter / Xvfb: «übersprungen» (Exit 0, laut).
  1. sechs Klappen in der Reihenfolge der Webseite, alle zu (Inhalt nicht gepackt), ▸
  2. Titel mit Anzahl nur bei Benutzer (3), Vertrauenswürdige Geräte (2), App-Schlüssel (2) – in allen 5 Sprachen übersetzt
  3. Klick öffnet (▾, Inhalt da: Passwort-Knöpfe, Benutzer-Zeilen, Geräte, Schlüssel, «Jetzt prüfen», Hinweis https), Klick schliesst
  4. neu gebaut (= Neustart) wieder alles zu, nichts in den Einstellungen gemerkt (ui_open unverändert)
  5. Benutzer / Schlüssel dazu: Titel zählt mit, die Klappe bleibt offen; Bedienermodus: nur Verbindung + Check (wie bisher)
"""
import argparse
import glob
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

import ausgelassen

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEHLER = []


def ok(c, was):
    print(("  ✓ " if c else "  ✗ ") + was, flush=True)
    if not c:
        FEHLER.append(was)
    return c


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


def innen(datei, bilder):
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_seckl_tk_")
    ns = {"__name__": "mw_seckl_tk", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ok(ns["GUI_OK"], "tkinter geladen (GUI_OK)")
    import tkinter as tk
    App, CFG, C, tr = ns["App"], ns["CFG"], ns["C"], ns["tr"]
    ns["save_settings"] = ns["save_settings_now"] = lambda *a, **k: None
    ns["log_event"] = lambda *a, **k: None
    root = tk.Tk(); root.geometry("440x1400")
    try:
        ns["apply_theme"]()
    except Exception:
        pass
    a = object.__new__(App); a.root = root; a.status_labels = {}
    # 3 users, 2 trusted devices (one old), 2 app keys - like the web test (sicherheit_klappen_test.py)
    ok(ns["web_pw_set"]("geheim-123")[0], "Web-Passwort gesetzt")
    for n, r in (("Anna", "family"), ("Ben", "kid"), ("Cleo", "view")):
        ns["users_action"]({"action": "add", "name": n, "password": "", "role": r}, "test")
    now = time.time()
    CFG["trusted"] = [{"h": "a" * 64, "user": "admin", "name": "iPhone", "t0": now - 9e5, "seen": now - 3600, "ip": "192.168.1.5"},
                      {"h": "b" * 64, "user": "Anna", "name": "Firefox Linux", "t0": now - 9e6, "seen": now - 60 * 86400, "ip": "192.168.1.6"}]
    ns["appkey_create"]("Home Assistant", "test"); ns["appkey_create"]("Kurzbefehl", "test")
    ui_open0 = list(CFG.get("ui_open") or [])

    def bauen():
        for w in root.winfo_children():
            w.destroy()
        a.status_labels = {}
        fr = tk.Frame(root, bg=C["panel"]); fr.pack(fill="both", expand=True, padx=8, pady=8)
        a._build_section("Security", fr); root.update()
        return fr

    def klappen(fr):
        """[(head, arrow, title, body)] - a head is a frame with exactly ▸/▾ + title, its body the next widget that is a Frame"""
        ks = fr.winfo_children()
        out = []
        for i, h in enumerate(ks):
            c = h.winfo_children() if h.winfo_class() == "Frame" else []
            if len(c) == 2 and c[0].winfo_class() == "Label" and c[0].cget("text") in ("▸", "▾"):
                body = next((b for b in ks[i + 1:] if b.winfo_class() == "Frame" and hasattr(b, "mw_title")), None)
                out.append((h, c[0], c[1], body))
        return out

    def texte(w):
        r = []
        for c in w.winfo_children():
            try:
                t = c.cget("text")
            except Exception:
                t = ""
            if t:
                r.append(str(t))
            r += texte(c)
        return r

    def foto(name):
        if not bilder:
            return
        try:
            from PIL import ImageGrab
            root.update(); time.sleep(0.3); root.update()
            x, y = root.winfo_rootx(), root.winfo_rooty()
            ImageGrab.grab(bbox=(x, y, x + 440, y + 1400)).save(os.path.join(bilder, name + ".png"))
        except Exception as e:
            print("  (kein Bild: %s)" % e)

    for L in ("de", "en", "fr", "it", "rm"):
        CFG["lang"] = L
        fr = bauen()
        K = klappen(fr)
        soll = ["🔒 " + tr("Encrypted connection"), "🔒 " + tr("Web password"), "👥 " + tr("Users") + " (3)",
                "🔐 " + tr("Trusted devices") + " (2)", "🔑 " + tr("App keys") + " (2)", "🛡 " + tr("Security check")]
        ist = [k[2].cget("text") for k in K]
        ok(ist == soll, "[%s] sechs Klappen wie die Webseite: %s" % (L, ist))
        ok(all(k[1].cget("text") == "▸" and k[3] is not None and not k[3].winfo_manager() for k in K), "[%s] beim Start alle zu (▸)" % L)
        if L != "en":
            en = ["Encrypted connection", "Web password", "Users", "Trusted devices", "App keys", "Security check"]
            ok(all(tr(x) != x for x in en), "[%s] Titel übersetzt: %s" % (L, [tr(x) for x in en]))
            ok(tr("Rename, merge or remove devices: on the web page (Settings → Security → Trusted devices).")
               != "Rename, merge or remove devices: on the web page (Settings → Security → Trusted devices).", "[%s] Hinweis Geräte übersetzt" % L)
        if L == "de":
            foto("fenster_zu")
            # open every fold with a click on the title (like the user)
            for k in K:
                k[2].event_generate("<Button-1>")
            root.update()
            ok(all(k[1].cget("text") == "▾" and k[3].winfo_manager() == "pack" for k in K), "Klick öffnet jede Klappe (▾)")
            T = [texte(k[3]) for k in K]
            ok(any("https" in x for x in T[0]), "Verbindung: Hinweis https noch da")
            ok("Passwort setzen" in T[1] and "Passwort entfernen" in T[1], "Web-Passwort: Feld und Knöpfe noch da")
            ok(sum(x.startswith("👤 ") for x in T[2]) == 3 and any(x.startswith("+ ") for x in T[2]), "Benutzer: 3 Zeilen + «Benutzer hinzufügen»")
            ok(sum(x.startswith("📱 ") for x in T[3]) == 2 and any("Webseite" in x for x in T[3]), "Geräte: 2 Zeilen + Hinweis Webseite")
            ok(sum(x.startswith("🔑 ") for x in T[4]) == 2 and any("⛔" in x for x in T[4]), "App-Schlüssel: 2 Zeilen mit «Sperren»")
            ok(any("Jetzt prüfen" in x for x in T[5]), "Sicherheits-Check: «Jetzt prüfen» noch da")
            foto("fenster_offen")
            # a user / key more: the title counts, the fold stays open
            ns["users_action"]({"action": "add", "name": "Dora", "password": "", "role": "friend"}, "test")
            ns["_ak_tk_users"](a, K[2][3]); root.update()
            ok(K[2][2].cget("text").endswith("(4)") and K[2][3].winfo_manager() == "pack", "Benutzer dazu: Titel (4), bleibt offen")
            ns["appkey_create"]("Dritter", "test")
            kf = next(c for c in K[4][3].winfo_children() if hasattr(c, "mw_title"))
            ns["_ak_tk_keys"](a, kf); root.update()
            ok(K[4][2].cget("text").endswith("(3)"), "Schlüssel dazu: Titel (3)")
            K[0][2].event_generate("<Button-1>"); root.update()
            ok(K[0][1].cget("text") == "▸" and not K[0][3].winfo_manager(), "Klick schliesst wieder")
            # restart = built again: everything closed, nothing remembered
            K2 = klappen(bauen())
            ok(len(K2) == 6 and all(not k[3].winfo_manager() for k in K2), "neu gebaut (Neustart): wieder alles zu")
            ok(list(CFG.get("ui_open") or []) == ui_open0, "nichts in den Einstellungen gemerkt (ui_open unverändert)")
            ns["users_action"]({"action": "remove", "name": "Dora"}, "test")
            ns["appkey_revoke"](ns["appkey_list"]()[-1]["id"], "test")
    # operator mode: as before only the connection and the check (password, users, keys locked)
    CFG["lang"] = "de"; CFG["lock_on"] = True
    fr = bauen()
    ist = [k[2].cget("text") for k in klappen(fr)]
    ok(len(ist) == 2 and "Verschlüsselte" in ist[0] and "Sicherheits-Check" in ist[1] and any(tr("Operator mode is on") in x for x in texte(fr)),
       "Bedienermodus: nur Verbindung + Check, Hinweis da (%s)" % ist)
    CFG["lock_on"] = False
    # without a web password: no trusted devices (like the web page), users with the hint
    ns["web_pw_set"]("")
    ist = [k[2].cget("text") for k in klappen(bauen())]
    ok(len(ist) == 5 and not any("Vertrauens" in x for x in ist), "ohne Web-Passwort: keine Klappe Geräte (wie Webseite): %s" % ist)
    root.destroy()
    print("Innen: " + ("OK" if not FEHLER else "FEHLGESCHLAGEN (%d)" % len(FEHLER)), flush=True)
    return 1 if FEHLER else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default="")
    ap.add_argument("--innen", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    if a.bilder:
        os.makedirs(a.bilder, exist_ok=True)
    if a.innen:
        return innen(datei, a.bilder)
    if subprocess.run([sys.executable, "-c", "import tkinter"], capture_output=True).returncode != 0:
        print("übersprungen: dieses Python hat kein tkinter (%s)" % sys.executable)
        ausgelassen.melden("Pi-Fenster (ganzer Test)", "tkinter fehlt")
        return 0
    env = dict(os.environ)
    xv = None
    if not env.get("DISPLAY"):
        if not shutil.which("Xvfb"):
            print("übersprungen: kein DISPLAY und kein Xvfb")
            ausgelassen.melden("Pi-Fenster (ganzer Test)", "Xvfb fehlt")
            return 0
        n = 60 + os.getpid() % 30
        xv = subprocess.Popen(["Xvfb", ":%d" % n, "-screen", "0", "1024x1500x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0); env["DISPLAY"] = ":%d" % n
    try:
        rc = subprocess.run([sys.executable, os.path.abspath(__file__), "--innen", "--datei", datei] + (["--bilder", a.bilder] if a.bilder else []),
                            env=env, timeout=600).returncode
    finally:
        if xv is not None:
            xv.terminate()
    print("\nPasswort & Benutzer im Fenster: " + ("OK" if rc == 0 else "FEHLGESCHLAGEN"))
    return 1 if rc else 0


if __name__ == "__main__":
    sys.exit(main())
