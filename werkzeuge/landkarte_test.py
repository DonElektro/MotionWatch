#!/usr/bin/env python3
"""Test der Code-Landkarte (werkzeuge/landkarte.py -> LANDKARTE.md): deterministisch, aktuell, Inhalt pro Teil, --pruefen.

Arbeitet auf einer Kopie von quelle/ + werkzeuge/landkarte.py in einem Temp-Ordner (das Repository bleibt unberührt).

  python3 werkzeuge/landkarte_test.py
"""
import os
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


def main():
    print("Landkarte", flush=True)
    sys.path.insert(0, HIER)
    import landkarte as LK
    ok_, msg = LK.schreiben(nur_pruefen=True)
    ok(ok_, "LANDKARTE.md im Repository passt zu quelle/ (%s)" % msg)
    tmp = tempfile.mkdtemp(prefix="mw_lk_")
    try:
        for d in ("quelle", "werkzeuge", "games", os.path.join("simulator3d", "scripts")):
            src = os.path.join(REPO, d)
            if d == "werkzeuge":
                os.makedirs(os.path.join(tmp, d)); shutil.copy(os.path.join(src, "landkarte.py"), os.path.join(tmp, d))
                shutil.copy(os.path.join(src, "bauen.py"), os.path.join(tmp, d))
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
        ok(i > 0 and "`pa_run_claude`" in blk and "/api/piclaude (POST)" in blk, "Funktionen aus dem Programmtext-Literal …_PY und Routen darin")
        i = a.find("### `020_einstellungen.py`")
        ok("- Einstellungen: `" in a[i:a.find("\n### ", i + 5)], "Einstellungs-Schlüssel aus CFG")
        ok("## werkzeuge/" in a and "`landkarte.py` – Test der" not in a and "`landkarte.py` –" in a and "## simulator3d/" in a, "Kurzübersicht werkzeuge/ und simulator3d/")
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
