#!/usr/bin/env python3
"""Test «Neu in …» nach einem Update (Teil 137 + 584, MoveEye 4.97.1, Besitzer 15.12.2026 19:04, Codewort).

Entscheid des Besitzers: «Nach einem Update erscheint das Fenster «Neu in …» seit einiger Zeit nicht mehr, obwohl «Nach Update zeigen,
was neu ist» (news_popup) an ist … EINE robuste gemeinsame Funktion für die Änderungsliste (für news_entries und info_numbers), Test:
nach Versionswechsel (news_seen_web = ältere Version) liefert news_state show=True mit Einträgen; Zähler > 0. Fenster (news_seen_tk)
mitprüfen.»
Ursache (nachgestellt mit 4.97.0): Teil 639we führt WP_PACKEN_PY mit zd_exec in den Globals aus; dessen eigener Docstring ersetzt das
Modul-__doc__ (die Änderungsliste) – news_entries() und info_numbers() fanden 0 Einträge.

  python3 werkzeuge/neu_in_test.py [--datei X.py]

Im Prozess (gebaute Datei mit Zusatz-ZIP):
  1. changes_doc() hat alle Versionen aus quelle/000 (auch wenn __doc__ überschrieben ist); news_entries() und info_numbers() > 0
  2. Web: news_seen_web = ältere Version -> show True mit Einträgen (neueste zuerst, die aktuelle dabei); gleiche Version -> nichts;
     news_popup aus -> show False
  3. Fenster: news_seen_tk gleich; die Web-Route /api/news (falls da) liefert show True
"""
import argparse
import glob
import os
import re
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []


def ok(c, was):
    print(("  ✓ " if c else "  ✗ ") + was, flush=True)
    if not c:
        FEHLER.append(was)
    return c


def neueste():
    return max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")),
               key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    print("«Neu in …» · " + os.path.basename(datei), flush=True)
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_neuin_")
    ns = {"__name__": "mw_neuin_test", "__file__": datei}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    CFG, cur = ns["CFG"], ns["APP_VERSION"]
    soll = set(re.findall(r"^  \* (\d+\.\d+\.\d+): ", open(os.path.join(REPO, "quelle", "000_kopf_aenderungen.py"), encoding="utf-8").read(), re.M))
    have = set(re.findall(r"^  \* (\d+\.\d+\.\d+): ", ns["changes_doc"](), re.M))
    ok(have == soll and len(have) > 500, "changes_doc(): %d Versionen (quelle/000: %d)" % (len(have), len(soll)))
    print("    (Modul-__doc__ beginnt mit: %r)" % (ns.get("__doc__") or "")[:40], flush=True)
    ns["__doc__"] = "ein anderer Docstring"                    # what 639we's zd_exec does
    ok(len(ns["news_entries"]()) == len(soll), "news_entries() auch mit überschriebenem __doc__ (%d)" % len(ns["news_entries"]()))
    ok(ns["info_numbers"]()["versions"] == len(soll), "info_numbers(): %d Versionen (> 0)" % ns["info_numbers"]()["versions"])
    ok(cur in ns["news_entries"](), "die laufende Version %s steht in der Liste" % cur)
    CFG["news_popup"] = True
    for who in ("web", "tk"):
        CFG["news_seen_" + who] = "4.90.0"
        s = ns["news_state"](who)
        vs = [x["v"] for x in s["items"]]
        ok(s["show"] and vs and vs[0] == cur and all(x.get("t") for x in s["items"]),
           "[%s] nach Versionswechsel 4.90.0 → %s: show, %d Einträge (%s …)" % (who, cur, len(vs), ", ".join(vs[:3])))
        CFG["news_seen_" + who] = cur
        ok(not ns["news_state"](who)["show"], "[%s] schon gesehen: nichts" % who)
    CFG["news_seen_web"] = "4.90.0"; CFG["news_popup"] = False
    ok(not ns["news_state"]("web")["show"], "«Nach Update zeigen, was neu ist» aus: nichts")
    CFG["news_popup"] = True
    ns["CHANGES_DOC"] = ""                                      # no list kept (without the ZIP): this file still gives the newest entries
    ok(cur in ns["news_entries"](), "ohne Liste: die neuesten Einträge aus der Datei")
    print("\n%s" % ("OK" if not FEHLER else "FEHLER: %d\n  - %s" % (len(FEHLER), "\n  - ".join(FEHLER))))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
