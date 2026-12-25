#!/usr/bin/env python3
"""Test Stil «Kacheln» im Pi-Fenster (Teile 570, 639zzzg, 639zzzzzzzzzzzzzy; Besitzer 25.12.2026, 00:17 / 00:20, Codewort).

Entscheide: drei Stile, sichtbar «Klassisch» / «Liste» (intern «apple») / «Kacheln»; ab Werk Klassisch; Kacheln = deckende runde Felder,
Menüs als Felder in zwei oder mehr Spalten, hell und dunkel; kein Menüpunkt geht verloren, Reihenfolge bleibt; Tippflächen ab 44 px.

  python3 werkzeuge/kacheln_fenster_test.py [--datei X.py] [--bilder ORDNER]

Echtes tkinter unter Xvfb (ohne tkinter / Xvfb: übersprungen, der Selbsttest tkap_selftest prüft Farben, Namen und Kontrast trotzdem):
  1. ab Werk Klassisch, nichts rund; ☰ «✨ Stil» schaltet Klassisch → Liste → Kacheln → Klassisch, mit den drei Namen
  2. Kacheln dunkel und hell: Farben, runde Felder, dieselben Themen in derselben Reihenfolge wie in Klassisch, in ≥ 2 Spalten,
     jede Kachel ≥ 44 px und im Fenster; Klick öffnet das Thema, «‹ Zurück» bringt alle Felder wieder; jeder Reiter lässt sich bauen
  3. zurück in Klassisch: keine Eckbilder mehr, die Knöpfe haben wieder ihr altes Layout
  4. «Mehr» (Besitzer 25.12.2026, 10:01): in allen drei Stilen und fünf Sprachen dieselben Menüpunkte (MEHR_SOLL), Klassisch / Liste
     weiter 3 Spalten Knöpfe; Kacheln 1360 × 900 und 1024 × 600: jeder Punkt genau ein rundes Feld mit Linien-Symbol in den Gruppen der
     Webseite, Texte ganz sichtbar, höchstens zwei Zeilen, ohne «…»; Wetter, System, Selbstprüfung (≥ 8 Zeilen hoch) und «Fertig bestellen»
     da (unter den Gruppen, Variante A); Rollen mit Maus-Rad und Finger bis zuunterst, Ziehen löst nichts aus, ein Tipp auf jedes Feld ruft genau seinen Befehl
  5. «Einstellungen» in jedem Stil mit dem Finger rollen: Thema, Schalter und Regler lösen beim Ziehen nichts aus, ein Tipp wirkt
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

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))


def neueste():
    return max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")), key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])


# die Knöpfe von «Mehr» im Pi-Fenster, Stand vor den Kacheln (f2fc042, 24 Stück): keiner darf fehlen; kommt einer dazu, hier ergänzen
MEHR_SOLL = ["Manual", "Game corner", "Play area", "Tools", "Feedback to the developer", "Overview", "About MoveEye", "Weather", "Follow me", "Build yourself",
             "File exchange", "Examine", "Morse mode", "Radio", "Ask Blinki", "Blinki: rights and behaviour", "Chat with Claude", "Open claude.ai",
             "Scan a sheet", "Cloud costs", "Claude guide", "Read aloud", "GoPro (Bluetooth)", "Tour video"]


# «Unterwegs» genau in dieser Reihenfolge (Besitzer 25.12.2026, 11:17: «… dass du an der Reihenfolge unterwegs nicht änderst»)
UNTERWEGS = ["Digitaler Rucksack", "Wetter", "Chatten mit Claude", "Radio", "Bauen", "Morse-Modus", "Tour-Video", "Folge mir", "Untersuchen", "GoPro (Bluetooth)"]


def finger(ns, app, up, ok):
    """5. «Einstellungen» mit dem Finger rollen (Besitzer 25.12.2026, 11:17): in jedem Stil; Ziehen löst nichts aus, ein Tipp wirkt"""
    root, CFG, Toggle = app.root, ns["CFG"], ns["Toggle"]

    def alle(w):
        return [w] + [x for c in w.winfo_children() for x in alle(c)]

    def zug(w, dx, dy, los=True):
        x, y = min(20, w.winfo_width() // 2), w.winfo_height() // 2
        w.event_generate("<ButtonPress-1>", x=x, y=y)
        for i in (1, 2, 3, 4):
            w.event_generate("<B1-Motion>", x=x + dx * i // 4, y=y + dy * i // 4, state=0x100)
        if los:
            w.event_generate("<ButtonRelease-1>", x=x + dx, y=y + dy, state=0x100)
        up(2)
    for stil in ("classic", "apple", "kacheln"):
        CFG["web_ui"] = dict(CFG.get("web_ui") or {}, **{"mw-stil": stil}); ns["apply_theme"]()
        app.tab = "settings"; app._ms_cur = None; app._rebuild(); up(6); cv = app.side_canvas; wo = "Finger, Einstellungen, %s: " % stil
        zeile = app._ms_rows[3][1].master
        zug(zeile, 0, -200); ok(cv.yview()[0] > 0 and app._ms_cur is None, wo + "Ziehen auf einem Thema rollt und öffnet nichts")
        zug(zeile, 0, 300); ok(cv.yview()[0] == 0.0, wo + "zurück nach oben")
        zug(zeile, 0, 0); up(4); ok(app._ms_cur == THEMEN[3], wo + "ein Tipp öffnet das Thema (%s)" % app._ms_cur)
        app._ms_cur = None; app._rebuild(); up(4)
        schalter = regler = None
        for sec in [r[0] for r in app._ms_rows]:
            if schalter and regler:
                break
            app._ms_cur = sec; app._rebuild(); up(3); drin = alle(app.side_canvas)
            t = next((w for w in drin if isinstance(w, Toggle) and w.winfo_ismapped() and w.winfo_height() > 10), None)
            s = next((w for w in drin if w.winfo_class() in ("TScale", "Scale") and w.winfo_ismapped() and w.winfo_width() > 60), None)
            if t is not None and not schalter:
                schalter = sec; an, rief = t.value, []; t.command = lambda v, r=rief: r.append(v)
                zug(t.cv, 0, -60); ok(t.value == an and not rief, wo + "Ziehen auf einem Schalter (%s) schaltet nicht" % sec)
                zug(t.cv, 0, 0); ok(t.value != an and len(rief) == 1, wo + "ein Tipp schaltet genau einmal")
            if s is not None and not regler:
                regler = sec; rief = []; s.configure(command=lambda v, r=rief: r.append(v)); v0 = float(s.get())
                zug(s, 0, -60); ok(float(s.get()) == v0 and not rief, wo + "hoch / runter auf einem Regler (%s) verstellt nichts" % sec)
                s.set(float(s.cget("from"))); up(1); rief.clear(); y = s.winfo_height() // 2; x0 = 8
                s.event_generate("<ButtonPress-1>", x=x0, y=y)
                for x in (30, 45, 60):
                    s.event_generate("<B1-Motion>", x=x, y=y, state=0x100)
                s.event_generate("<ButtonRelease-1>", x=60, y=y, state=0x100); up(1)
                ok(float(s.get()) != float(s.cget("from")), wo + "seitwärts verstellt den Regler")
        ok(schalter and regler, wo + "Schalter und Regler gefunden")
        app._ms_cur = None
    CFG["web_ui"] = {k: v for k, v in CFG["web_ui"].items() if k != "mw-stil"}; ns["apply_theme"](); app._rebuild(); up(3)


THEMEN = []


def mehr(ns, app, up, ok, bild):
    """4. die Seite «Mehr» in den drei Stilen"""
    from tkinter import font as tkf
    import tkinter as tk
    root, CFG, C, tr = app.root, ns["CFG"], ns["C"], ns["tr"]
    gerufen, fbtn = [], app._fbtn
    app._fbtn = lambda parent, text, cmd, *a, **k: fbtn(parent, text, lambda: gerufen.append(text), *a, **k)

    def alle(w):
        out = [w]
        for c in w.winfo_children():
            out += alle(c)
        return out

    def bauen(stil, lang="de", th="dark", geo="1360x900"):
        CFG["web_ui"] = dict(CFG.get("web_ui") or {}, **{"mw-stil": stil}); CFG["lang"] = lang; CFG["theme"] = th
        root.geometry(geo + "+0+0"); up(2); ns["apply_theme"](); app.tab = "more"; app._rebuild(); up(5)
    name = lambda t: t.partition(" ")[2].replace(" ↗", "")
    try:
        for lang in ("de", "fr", "it", "rm", "en"):
            CFG["lang"] = lang; soll = sorted(tr(x) for x in MEHR_SOLL)
            for stil in ("classic", "apple"):
                bauen(stil, lang)
                want = {"de": "Wind: ruhig", "en": "Wind: calm"}.get(lang, tr("Wind") + ": " + tr("calm"))
                ok(app.badges["b_wind"].cget("text") == want and (lang == "en" or "calm" not in want.split()), "%s, %s: «%s»" % (stil, lang, want))
                kn = [w for w in app._g2_more_bar.grid_slaves() if hasattr(w, "_fb")]
                ok(sorted(name(w._fb[0]) for w in kn) == soll, "Mehr, %s, %s: die %d Menüpunkte wie vorher" % (stil, lang, len(soll)))
                ok(len({int(w.grid_info()["column"]) for w in kn}) == 3 and app.side_canvas is None, "Mehr, %s, %s: Knöpfe in 3 Spalten wie vorher" % (stil, lang))
            for geo in ("1360x900", "1024x600"):
                bauen("kacheln", lang, geo=geo); wo = "Mehr, Kacheln, %s, %s: " % (lang, geo)
                ok(sorted(n for _g, n, _t, _l in app._ka_mehr) == soll, wo + "dieselben Menüpunkte, jeder genau einmal")
                eng = []
                for _g, n, t, l in app._ka_mehr:
                    f = tkf.Font(root=root, font=l.cget("font")); zeilen = round((l.winfo_reqheight() - 2) / f.metrics("linespace"))
                    if zeilen > 2 or l.winfo_reqwidth() > l.winfo_width() or l.winfo_reqheight() > l.winfo_height() or "…" in n \
                            or max(f.measure(x) for x in n.split()) > int(str(l.cget("wraplength"))) or t.winfo_height() < 44:
                        eng.append((n, zeilen))
                ok(not eng, wo + "Texte ganz sichtbar, höchstens zwei Zeilen %s" % (eng or ""))
                cv = app.side_canvas
                aus = [str(w.cget("text"))[:40] for w in alle(app._ka_innen) if isinstance(w, tk.Label) and w.winfo_ismapped() and w.cget("text")
                       and (w.winfo_rootx() + w.winfo_reqwidth() > cv.winfo_rootx() + cv.winfo_width() + 1 or w.winfo_reqwidth() > w.winfo_width() + 1)]
                ok(not aus, wo + "kein Text ragt hinaus %s" % (aus or ""))
        for th in ("dark", "light"):
            bauen("kacheln", th=th); cv = app.side_canvas; wo = "Mehr, Kacheln, %s: " % th
            ok([g for i, (g, *_r) in enumerate(app._ka_mehr) if i == 0 or app._ka_mehr[i - 1][0] != g] == ["travel", "ask", "play", "device"], wo + "Gruppen wie auf der Webseite")
            ok(all(getattr(t, "_ka_ecken", None) and t.cget("bg") == ns["TK_KA"][th]["panel"] and t.winfo_children()[0].winfo_children()[0].cget("image")
                   for _g, _n, t, _l in app._ka_mehr), wo + "jeder Punkt ein rundes deckendes Feld mit Linien-Symbol")
            y = lambda w: w.winfo_rooty()
            ok(max(y(t) + t.winfo_height() for _g, _n, t, _l in app._ka_mehr) <= y(app.p_rain) < y(app.h_text) < y(app._fk_more_row), wo + "oben die Gruppen, darunter Wetter, Selbstdiagnose, System, zuunterst «Fertig bestellen»")
            CFG["more_travel_order"] = ["/radio"]; app._rebuild(); up(4); cv = app.side_canvas
            ok([n for g, n, _t, _l in app._ka_mehr if g == "travel"] == UNTERWEGS, wo + "«Unterwegs» genau in der Reihenfolge des Bildes")
            CFG["more_travel_order"] = []
            zeile = tkf.Font(root=root, font=app.h_text.cget("font")).metrics("linespace")
            ok(app.h_text.winfo_height() >= 8 * zeile and app.h_text.get("1.0", "end").strip(), wo + "Selbstprüfung lesbar (%d px hoch)" % app.h_text.winfo_height())
            ok(all(w is not None and w.winfo_ismapped() for w in (app.p_rain, app.p_wind, app.l_boost, app.l_cpu, app.p_cpu, app.cpu_canvas)), wo + "Wetter und System da")
            ns["STATE"]["wifi"] = {"connected": True, "pct": 80, "dbm": -55, "ssid": ""}; app._update_wifi(); up(2)
            ok(app.wifi_canvas.winfo_ismapped() and app.l_wifi.winfo_ismapped(), wo + "WLAN-Zeile und Kurve, sobald es Daten gibt")
            ok(ns["_ka_kontrast"](str(app.l_wifi.cget("foreground")), C["panel"]) >= 4.5, wo + "WLAN-Zeile gut lesbar (%s)" % app.l_wifi.cget("foreground"))
            ns["STATE"]["wifi"] = None; app._update_wifi(); up(2)
            ok(not app.wifi_canvas.winfo_ismapped(), wo + "ohne WLAN-Daten kein leeres graues Feld")
            ok(len({l.winfo_rooty() - t.winfo_rooty() for _g, _n, t, l in app._ka_mehr}) == 1, wo + "alle Titel auf gleicher Höhe im Feld")
            ok(app.h_text.tag_cget("fx", "foreground") in ("", C["ka_akz"]), wo + "Hilfe-Links der Selbstprüfung in der gut lesbaren Farbe")
            bild("fenster_more_" + ("hell" if th == "light" else "dunkel"))
            t = app._ka_mehr[0][2]; gerufen.clear()
            t.event_generate("<Button-5>", x=5, y=5); up(2); ok(cv.yview()[0] > 0, wo + "Rollen mit dem Maus-Rad")
            cv.yview_moveto(0); up(2)
            t.event_generate("<ButtonPress-1>", x=20, y=60); t.event_generate("<B1-Motion>", x=20, y=-60); up(2)
            ok(cv.yview()[0] > 0, wo + "Rollen mit dem Finger")
            t.event_generate("<ButtonRelease-1>", x=20, y=60); up(2); ok(not gerufen, wo + "Rollen löst kein Feld aus")
            for _i in range(40):
                app._ka_mehr[0][2].event_generate("<Button-5>", x=5, y=5)
            up(2); fk = getattr(app, "_fk_more_row", None)
            ok(cv.yview()[1] >= 0.999 and fk is not None and fk.winfo_ismapped() and fk.winfo_rooty() + fk.winfo_height() <= cv.winfo_rooty() + cv.winfo_height(),
               wo + "«Fertig bestellen» zuunterst, ganz sichtbar")
            falsch = []
            for _g, n, t, l in app._ka_mehr:
                gerufen.clear(); l.event_generate("<ButtonPress-1>", x=5, y=5); l.event_generate("<ButtonRelease-1>", x=5, y=5); root.update()
                if [name(x) for x in gerufen] != [n]:
                    falsch.append((n, list(gerufen)))
            ok(not falsch, wo + "ein Tipp auf jedes Feld ruft genau seinen Befehl %s" % (falsch or ""))
            kauf = [w for w in fk.winfo_children() if hasattr(w, "_fb")][0]; gerufen.clear()
            kauf.event_generate("<ButtonPress-1>", x=5, y=5); kauf.event_generate("<ButtonRelease-1>", x=5, y=5); up(1)
            ok(gerufen == [kauf._fb[0]], wo + "«Fertig bestellen» bedienbar")
        app._tab("live"); up(3); app._tab("more"); up(4); ok(app.side_canvas is not None and len(app._ka_mehr) == len(MEHR_SOLL), "Mehr → Live → Mehr: wieder alle Felder")
    finally:
        app._fbtn = fbtn
        CFG["lang"] = "de"; CFG["theme"] = "dark"; root.geometry("1360x900+0+0"); up(2)
        CFG["web_ui"] = {k: v for k, v in CFG["web_ui"].items() if k != "mw-stil"}
        ns["apply_theme"](); app._rebuild(); up(3)


def innen(datei, bilder):
    from unittest.mock import MagicMock
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_klick_")
    sys.argv = [datei]
    ns = {"__name__": "mw_klick", "__file__": datei}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    App, CFG, C = ns["App"], ns["CFG"], ns["C"]
    ns["save_settings"] = ns["save_settings_now"] = lambda *a, **k: None
    ns["log_event"] = lambda *a, **k: None
    CFG["lang"] = "de"; CFG["ui_simple"] = False; CFG["news_popup"] = False
    App._update_video = App._update_state = App._news = lambda *a, **k: None
    ns["apply_theme"]()
    app = App(MagicMock(), web=MagicMock()); root = app.root; root.geometry("1360x900+0+0")
    from tkinter import ttk
    def up(n=4):
        for _ in range(n): root.update(); root.update_idletasks(); time.sleep(0.05)
    def ecken(w, acc=0):
        n = 1 if getattr(w, "_ka_ecken", None) else 0
        for c in w.winfo_children(): n += ecken(c)
        return n
    fehler = []
    def ok(b, was):
        print(("ok   " if b else "FEHLER ") + was); (None if b else fehler.append(was))
    lay0 = ttk.Style(root).layout("TButton")
    up(); ok(ns["tk_stil"]() == "classic" and ecken(root) == 0, "ab Werk Klassisch, keine Eckbilder")
    app.tab = "settings"; app._ms_cur = None; app._rebuild(); up(6)
    themen0 = [r[0] for r in app._ms_rows]

    def bild(name):
        if bilder:
            os.makedirs(bilder, exist_ok=True); up(4)
            subprocess.run(["import", "-window", "root", os.path.join(bilder, name + ".png")], check=False)
    namen = []
    for i in range(3):
        row = ns["_ap_kopf_row"](app); namen.append(row[1]); row[2](); up(); app._rebuild(); up()
        ok(ns["tk_stil"]() == ("apple", "kacheln", "classic")[i], "☰ «%s» schaltet auf %s" % (row[1], ns["tk_stil"]()))
        if ns["tk_stil"]() == "kacheln":
            for th in ("dark", "light"):
                CFG["theme"] = th; ns["apply_theme"](); app.tab = "settings"; app._ms_cur = None; app._rebuild(); up(6)
                ok(C["bg"] == ns["TK_KA"][th]["bg"] and ecken(root) > 20, "Kacheln %s: Farben und runde Felder (%d)" % (th, ecken(root)))
                rows = list(app._ms_rows); ok(len(rows) > 20, "Kacheln %s: %d Themen als Felder" % (th, len(rows)))
                ok([r[0] for r in rows] == themen0, "Kacheln %s: dieselben Themen in derselben Reihenfolge wie Klassisch" % th)
                ok(all(r[1].master.winfo_class() == "Frame" and getattr(r[1].master, "_ka_ecken", None) for r in rows), "Kacheln %s: jedes Thema ein rundes Feld" % th)
                ok(all(r[1].master.cget("bg") == ns["TK_KA"][th]["panel"] for r in rows), "Kacheln %s: Felder deckend in der Feldfarbe" % th)
                bild("fenster_settings_" + ("hell" if th == "light" else "dunkel"))
                sec, st = rows[2]; kachel = st.master
                ok(kachel.winfo_height() >= 44 and kachel.winfo_width() >= 150, "Kachel %dx%d (Tippfläche ab 44)" % (kachel.winfo_width(), kachel.winfo_height()))
                sp = len({r[1].master.winfo_rootx() for r in rows}); ok(sp >= 2, "Felder in %d Spalten" % sp)
                ok(max(r[1].master.winfo_rootx() + r[1].master.winfo_width() for r in rows) <= root.winfo_width(), "keine Kachel ragt aus dem Fenster")
                kachel.event_generate("<ButtonPress-1>", x=5, y=5); kachel.event_generate("<ButtonRelease-1>", x=5, y=5); up(6)
                ok(app._ms_cur == sec, "Klick auf Kachel öffnet «%s»" % sec)
                ok(ttk.Style(root).layout("TButton") != lay0, "runde Knöpfe aktiv")
                app._ms_back.invoke(); up(6); ok(app._ms_cur is None and len(app._ms_rows) == len(rows), "‹ Zurück: wieder alle Felder")
                for tab in [t for t, _ in app._tabs()]:
                    app.tab = tab; app._rebuild(); up(3)
                ok(True, "alle Reiter gebaut (%s)" % th)
            CFG["theme"] = "dark"; ns["apply_theme"](); app._rebuild(); up()
    ok(namen == ["Stil: Klassisch  →  Liste", "Stil: Liste  →  Kacheln", "Stil: Kacheln  →  Klassisch"], "die drei Namen: %s" % namen)
    for lang, want in (("fr", "Style: Classique  →  Liste"), ("it", "Stile: Classico  →  Elenco"), ("rm", "Stil: Classic  →  Glista"), ("en", "Style: Classic  →  List")):
        CFG["lang"] = lang
        ok(ns["_ap_kopf_row"](app)[1] == want, "%s: «%s»" % (lang, ns["_ap_kopf_row"](app)[1]))
        ok(ns["tr"]("Tiles") == {"fr": "Tuiles", "it": "Riquadri", "rm": "Quadrels", "en": "Tiles"}[lang], "%s: Kacheln = «%s»" % (lang, ns["tr"]("Tiles")))
    CFG["lang"] = "de"
    THEMEN[:] = themen0
    mehr(ns, app, up, ok, bild)
    finger(ns, app, up, ok)
    up(); app.tab = "settings"; app._rebuild(); up(6)
    ok(ecken(root) == 0 and ttk.Style(root).layout("TButton") == lay0 and "ka_an" not in C, "zurück in Klassisch: keine Eckbilder, Knöpfe wie vorher")
    return 1 if fehler else 0


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default=""); ap.add_argument("--bilder", default=""); ap.add_argument("--innen", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    if a.innen:
        return innen(datei, a.bilder)
    if subprocess.run([sys.executable, "-c", "import tkinter"], capture_output=True).returncode or not (os.environ.get("DISPLAY") or shutil.which("Xvfb")):
        print("übersprungen: kein tkinter oder kein Xvfb"); return 0
    env, xv = dict(os.environ), None
    if not env.get("DISPLAY"):
        n = 60 + os.getpid() % 30
        xv = subprocess.Popen(["Xvfb", ":%d" % n, "-screen", "0", "1360x900x24"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        time.sleep(1.0); env["DISPLAY"] = ":%d" % n
    try:
        rc = subprocess.run([sys.executable, os.path.abspath(__file__), "--innen", "--datei", datei, "--bilder", a.bilder], env=env, timeout=900).returncode
    finally:
        if xv:
            xv.terminate()
    print("Kacheln im Pi-Fenster: " + ("in Ordnung" if rc == 0 else "FEHLER"))
    return 1 if rc else 0


if __name__ == "__main__":
    sys.exit(main())
