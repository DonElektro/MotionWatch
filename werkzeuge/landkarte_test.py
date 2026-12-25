#!/usr/bin/env python3
"""Test der Code-Landkarte (werkzeuge/landkarte.py -> LANDKARTE.md + quelle/THEMEN.md): deterministisch, aktuell, Inhalt pro Teil,
Abläufe (kein Name «FEHLT»), Ketten (wer überschreibt wen), startet beim Laden, Themen / Tests, THEMEN.md, Kopf-Pflichtfelder
(nur Warnung), jeder in Köpfen / quelle/LIESMICH.md / CLAUDE.md genannte Test existiert, --pruefen (streng / nur Hinweis).

Arbeitet auf einer Kopie von quelle/ + werkzeuge/landkarte.py in einem Temp-Ordner (das Repository bleibt unberührt).

  python3 werkzeuge/landkarte_test.py
"""
import os
import re
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []


def ok(bed, text):
    print(("  ok     " if bed else "  FEHLER ") + text, flush=True)
    if not bed:
        FEHLER.append(text)


def run(tmp, *a):
    r = subprocess.run([sys.executable, os.path.join(tmp, "werkzeuge", "landkarte.py")] + list(a), cwd=tmp, capture_output=True, text=True, timeout=300)
    return r.returncode, (r.stdout + r.stderr).strip()


def LK_neu(tmp):
    """LANDKARTE.md as the tool in tmp would write it now (THEMEN.md stays old)"""
    r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, 'werkzeuge'); import landkarte as L; sys.stdout.write(L.erzeugen())"],
                       cwd=tmp, capture_output=True, text=True, timeout=300)
    return r.stdout


def main():
    print("Landkarte", flush=True)
    sys.path.insert(0, HIER)
    import landkarte as LK
    ok_, msg = LK.schreiben(nur_pruefen=True)
    ok(ok_, "LANDKARTE.md im Repository passt zu quelle/ (%s)" % msg.split("\n")[0])
    d = LK.daten()
    fehlt = ["%s: %s" % (t, k) for t, _e, schritte in LK.ABLAEUFE for _s, ks in schritte for k in ks if LK.aufloesen(d, k) is None]
    ok(not fehlt, "Abläufe: jeder Name gibt es in quelle/ (sonst ABLAEUFE in werkzeuge/landkarte.py nachführen): %s" % (", ".join(fehlt) or "alle da"))
    weg = [(wo, name) for wo, name, da in LK.genannte_tests(d) if not da]
    ok(not weg, "jeder in Köpfen der Teile, quelle/LIESMICH.md, CLAUDE.md, CLAUDE_PI.md genannte Test existiert: %s"
       % (", ".join("%s nennt %s" % x for x in weg) or "ja"))
    a = open(os.path.join(REPO, "LANDKARTE.md"), encoding="utf-8").read()
    ok("## Abläufe" in a and "### Start" in a and "### Alarm / Push" in a and "### Update" in a and "### Selbsttest" in a
       and "FEHLT" not in a.split("## Ketten")[0].split("«FEHLT»")[-1], "LANDKARTE.md: Abschnitt «Abläufe» (Start, Alarm / Push, Update, Selbsttest), nichts «FEHLT»")
    ok("- `push_alert`: 020 → 163a" in a and "## Ketten" in a, "Ketten: push_alert beginnt in 020, dann 163a")
    ohne = [n for n in LK.teile() if LK.nummer(n)[:3] <= "410" and any(f not in d["A"][n]["kopf"] for f in LK.KOPF_FELDER)]
    ok(not ohne, "Teile 000–410 (erste Welle): Kopf mit allen Pflichtfeldern (%s)" % (", ".join(ohne) or "alle"))
    th = open(os.path.join(REPO, "quelle", "THEMEN.md"), encoding="utf-8").read()
    ok(LK._teile_in(th) == set(LK.teile()), "quelle/THEMEN.md nennt jeden Teil genau (%d)" % len(LK._teile_in(th)))
    ok("## Kern" in th and "## Thema hardware" in th and "werkzeuge/licht_pause_test.py" in th, "THEMEN.md: Kern, Thema hardware mit Tests")
    tmp = tempfile.mkdtemp(prefix="mw_lk_")
    try:
        for d in ("quelle", "werkzeuge", "games", os.path.join("simulator3d", "scripts")):
            src = os.path.join(REPO, d)
            if d == "werkzeuge":
                os.makedirs(os.path.join(tmp, d))
                for f in ("landkarte.py", "bauen.py", "ci_auswahl.py", "ci_lauf.py", "ci_tests.txt", "licht_pause_test.py"):
                    shutil.copy(os.path.join(src, f), os.path.join(tmp, d))
            elif os.path.isdir(src):
                shutil.copytree(src, os.path.join(tmp, d), ignore=shutil.ignore_patterns("*.zip", "*.png", "*.glb", "*.ogg"))
        rc, out = run(tmp, "--pruefen")
        ok(rc == 1 and "FEHLT" in out, "ohne LANDKARTE.md: --pruefen rot (%s)" % out)
        rc, out = run(tmp)
        a = open(os.path.join(tmp, "LANDKARTE.md"), encoding="utf-8").read()
        rc2, out2 = run(tmp)
        ok(rc == 0 and rc2 == 0 and "unverändert" in out2 and a == open(os.path.join(tmp, "LANDKARTE.md"), encoding="utf-8").read(), "zweimal erzeugt: Byte für Byte gleich")
        n = len([f for f in os.listdir(os.path.join(tmp, "quelle")) if f.endswith(".py") and f[:3].isdigit()])
        ok("## quelle/ – %d Teile" % n in a and a.count("\n### `") == n, "jeder Teil hat einen Abschnitt (%d)" % n)
        i = a.find("### `639zzzzzzzt_entwickler_kopie.py`")
        blk = a[i:a.find("\n### ", i + 5)]
        ok(i > 0 and "«Entwickler-Kopie»" in blk and "`dk_check_dir`" in blk and "/api/devcopy (POST)" in blk and "`devcopy_dir`" in blk
           and "nutzt:" in blk and "hp_quiet" in blk, "Teil 639zzzzzzzt: Thema, Funktionen, Route, Einstellungen, Aufrufe")
        i = a.find("### `639zzzzzzzt_pi_claude.py`")
        blk = a[i:a.find("\n### ", i + 5)]
        ok(i > 0 and "`_pa_poll_work`" in blk and "/api/piclaude (POST)" in blk, "Funktionen aus dem Programmtext-Literal …_PY und Routen darin")
        i = a.find("### `020_einstellungen.py`")
        ok("- Einstellungen: `" in a[i:a.find("\n### ", i + 5)], "Einstellungs-Schlüssel aus CFG")
        i = a.find("### `070_hardware_servos_licht.py`")
        blk = a[i:a.find("\n### ", i + 5)]
        ok("- wird überschrieben von:" in blk and "`light_alarm` → 162, 396" in blk and "- Themen (CI): alle (Kern)" in blk,
           "Teil 070: wird überschrieben von (light_alarm → 162, 396 …), Themen (CI)")
        i = a.find("### `163a_status_led.py`")
        blk = a[i:a.find("\n### ", i + 5)]
        ok("- überschreibt:" in blk and "`log_event` (020)" in blk and "`push_alert` (020)" in blk, "Teil 163a: überschreibt log_event / push_alert (020)")
        i = a.find("### `640_start.py`")
        blk = a[i:a.find("\n### ", i + 5)]
        ok("- startet beim Laden:" in blk and "Thread `clock_guard_loop`" in blk and "Thread `WATCH.run`" in blk, "Teil 640: startet beim Laden (Threads)")
        i = a.find("### `639zzzzzzzzl_licht_pause.py`")
        blk = a[i:a.find("\n### ", i + 5)]
        ok("- Tests: `werkzeuge/licht_pause_test.py`" in blk and "`lp_selftest`" in blk, "Teil 639zzzzzzzzl: Tests (Datei + Selbsttest)")
        ok(os.path.isfile(os.path.join(tmp, "quelle", "THEMEN.md")), "quelle/THEMEN.md geschrieben")
        # a new test that names a part: only a hint (lines «Tests» come from werkzeuge/)
        open(os.path.join(tmp, "werkzeuge", "teil070_test.py"), "w").write('"""Test (Teil 070)."""\n')
        rc, out = run(tmp, "--pruefen")
        ok(rc == 0 and "Hinweis: LANDKARTE.md – Themen / Tests" in out, "neuer Test nennt Teil 070: nur Hinweis (%s)" % out.split("\n")[0])
        os.remove(os.path.join(tmp, "werkzeuge", "teil070_test.py"))
        # head fields: missing = warning only; a head that no longer matches the code = warning; a named test must exist
        q = os.path.join(tmp, "quelle", "163a_status_led.py")
        s = open(q, encoding="utf-8").read()
        z1, rest = s.split("\n", 1)
        while rest.startswith("#@"):                       # the fields of the part (P3) are replaced
            rest = rest.split("\n", 1)[1]
        open(q, "w", encoding="utf-8").write(z1 + "\n#@ Thema: hardware\n#@ Einstieg: led_button_event\n#@ Überschreibt: log_event (020)\n"
                                             "#@ Startet: –\n#@ Tests: werkzeuge/gibt_es_nicht_test.py\n#@ Entscheide: –\n" + rest)
        q2 = os.path.join(tmp, "quelle", "411_nebel_daemmerung.py")   # since 12.12.2026 every part has its fields: take them away from one
        s2 = open(q2, encoding="utf-8").read().split("\n")
        open(q2, "w", encoding="utf-8").write("\n".join(z for z in s2 if not z.startswith("#@")))
        run(tmp)
        rc, out = run(tmp, "--pruefen")
        ok(rc == 0 and "WARNUNG: Kopf passt nicht mehr: 163a_status_led.py «Überschreibt»" in out
           and re.search(r"WARNUNG: \d+ Teile ohne alle Kopf-Pflichtfelder", out),
           "Kopf: fehlende Felder und falsches «Überschreibt» nur als WARNUNG (rc %d)" % rc)
        sys.path.insert(0, os.path.join(tmp, "werkzeuge"))
        r = subprocess.run([sys.executable, "-c", "import sys; sys.path.insert(0, 'werkzeuge'); import landkarte as L; "
                            "print([x for x in L.genannte_tests() if not x[2]])"], cwd=tmp, capture_output=True, text=True, timeout=300)
        ok("gibt_es_nicht_test.py" in r.stdout, "ein im Kopf genannter Test, den es nicht gibt, wird gefunden (%s)" % r.stdout.strip()[:120])
        a = open(os.path.join(tmp, "LANDKARTE.md"), encoding="utf-8").read()
        ok("- Einstieg (Kopf): led_button_event" in a, "Feld «Einstieg» des Kopfs steht in der Landkarte")
        # THEMEN.md without a new part: red
        open(os.path.join(tmp, "quelle", "999_neu_test_teil.py"), "w").write("#@ MoveEye – Teil 999: neu.\nX = 1\n")
        open(os.path.join(tmp, "LANDKARTE.md"), "w", encoding="utf-8").write(LK_neu(tmp))
        rc, out = run(tmp, "--pruefen")
        ok(rc == 1 and "THEMEN.md nennt nicht genau die Teile" in out, "neuer Teil fehlt in THEMEN.md: --pruefen rot (%s)" % out.split("\n")[0])
        os.remove(os.path.join(tmp, "quelle", "999_neu_test_teil.py"))
        run(tmp)
        ok("## werkzeuge/" in a and "`landkarte.py` – Test der" not in a and "`landkarte.py` –" in a and "## simulator3d/" in a, "Kurzübersicht werkzeuge/ und simulator3d/")
        # a folder that Git ignores (simulator3d/anhang/ stopped the signing of 5.34.0, 25.12.2026) is not in the map, a real one is
        subprocess.run(["git", "init", "-q", tmp], check=True, capture_output=True)
        shutil.copy(os.path.join(REPO, ".gitignore"), tmp)
        for d in ("anhang", "echt_neu"):
            os.makedirs(os.path.join(tmp, "simulator3d", d)); open(os.path.join(tmp, "simulator3d", d, "x.txt"), "w").close()
        neu = LK_neu(tmp)
        ok("`anhang/`" not in neu and "`echt_neu/`" in neu, "ein von Git ignorierter Ordner (simulator3d/anhang/) steht nicht in der Landkarte, ein echter schon")
        for d in ("anhang", "echt_neu"):
            shutil.rmtree(os.path.join(tmp, "simulator3d", d))
        # an overview change only warns, a change in quelle/ is red
        open(os.path.join(tmp, "werkzeuge", "neu_test.py"), "w").write('"""Ein neues Werkzeug."""\n')
        rc, out = run(tmp, "--pruefen")
        ok(rc == 0 and "Hinweis" in out, "neue Datei in werkzeuge/: nur Hinweis (%s)" % out)
        p = os.path.join(tmp, "quelle", sorted(f for f in os.listdir(os.path.join(tmp, "quelle")) if f.endswith(".py"))[5])
        open(p, "a", encoding="utf-8").write("\n\ndef landkarte_neu_xyz():\n    return 1\n")
        rc, out = run(tmp, "--pruefen")
        ok(rc == 1 and "UNTERSCHIED" in out, "neue Funktion in quelle/ ohne neuen Bau: --pruefen rot (%s)" % out)
        run(tmp)
        ok("`landkarte_neu_xyz`" in open(os.path.join(tmp, "LANDKARTE.md"), encoding="utf-8").read() and run(tmp, "--pruefen")[0] == 0, "nach dem Bau wieder aktuell")
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Landkarte: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
