#!/usr/bin/env python3
"""MoveEye: Faustregel für die Menüs (Besitzer 06.12.2026, Entscheid C) - ohne Browser, nur Warnungen.

  python3 werkzeuge/menue_faustregel_test.py [--datei webcam_bewegung_X_Y_Z.py] [--streng]

Lädt das gebaute Programm (mit seiner Zusatzdatei daneben) als Modul und zählt mit dem echten /api/schema (web_schema):
  1) «Einfach»: höchstens 7 offene Einträge pro Karte (Abschnitt bzw. Karte von /api/zentral). Offen = nicht in den
     «Feineinstellungen» (fine, ausser es sind nur 1-2 oder der Abschnitt zeigt alles direkt) und nicht in einem Unterabschnitt.
  2) «Experte»: höchstens 12 Einträge pro Unterabschnitt «Name ▸» (ui_gemeinsam.json «subs»); der Rest einer Karte (ohne
     Unterabschnitt) zählt wie ein Unterabschnitt.
  3) höchstens 6 Karten (Zeilen) pro Gruppe auf den Seiten im Mehr-Stil (639zzzg MS_PAGES «settings» / «protect»).
  4) Unterabschnitte: jeder Name in 5 Sprachen (sonst rot), jedes Muster trifft mindestens eine Einstellung (sonst gelb).
Verstösse gegen die Faustregel sind gelb (Warnung, Exit 0). Rot (Exit 1) nur, wenn das Programm nicht lädt oder Namen fehlen.
«--streng»: auch die Warnungen machen Exit 1 (zum Aufräumen von Hand).
"""
import argparse
import glob
import importlib.util
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER, WARN = [], []
MAX_EINFACH, MAX_EXPERTE, MAX_KARTEN = 7, 12, 6
# Abschnitte, die die Seite selbst anders zeigt (eigene Karten) - nicht nach der Faustregel gezählt
EIGEN = {"Notifications": "Push-Karten je Dienst (531a)", "Messages": "in den Push-Karten (531a)", "SMS (LTE stick)": "in den Push-Karten (531a)"}


def pruef(ok, text):
    print(("  ok   " if ok else "  ROT  ") + text)
    if not ok:
        FEHLER.append(text)


def warn(text):
    print("  gelb " + text)
    WARN.append(text)


def laden(datei):
    spec = importlib.util.spec_from_file_location("moveeye_faustregel", datei)
    m = importlib.util.module_from_spec(spec)
    sys.modules["moveeye_faustregel"] = m
    alt = os.getcwd()
    try:
        os.chdir(os.path.dirname(datei))
        spec.loader.exec_module(m)
    finally:
        os.chdir(alt)
    return m


def schema(m, simple):
    m._G2_SIMPLE.v = simple
    try:
        return m.web_schema("de")
    finally:
        m._G2_SIMPLE.v = None


def eintraege(s):
    return [x for k in ("toggles", "sliders", "texts") for x in (s.get(k) or [])]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--streng", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Menü-Faustregel: %s" % os.path.basename(datei))
    m = laden(datei)
    subs = (getattr(m, "UI_GEMEINSAM", None) or {}).get("subs") or {}
    pruef(bool(subs) and hasattr(m, "MENU_SUB"), "Unterabschnitte geladen (%d, Zusatzdatei da)" % len(subs))
    no_fine = set(getattr(m, "MENU_NO_FINE", ()))

    def name(sid):
        return ((subs.get(sid) or {}).get("names") or {}).get("de") or sid

    # ---- 4) Unterabschnitte ------------------------------------------------------------------------------------------------------
    print("Unterabschnitte")
    keys = sorted({x[1] for x in m.TOGGLES + m.SLIDERS + m.TEXTS} | {x["key"] for x in getattr(m, "MZ_ITEMS", [])})
    for sid, s in sorted(subs.items(), key=lambda kv: kv[1].get("order", 99)):
        pruef(set(s.get("names") or {}) >= {"de", "en", "fr", "it", "rm"}, "«%s ▸»: Name in 5 Sprachen" % name(sid))
        for p in s.get("keys") or ():
            if not any(k == p or (p.endswith("*") and k.startswith(p[:-1])) for k in keys):
                warn("«%s ▸»: Muster «%s» trifft keine Einstellung" % (name(sid), p))

    # ---- 1) Einfach ----------------------------------------------------------------------------------------------------------------
    print("1) Einfach: höchstens %d offene Einträge pro Karte" % MAX_EINFACH)
    n_karten = 0
    for s in schema(m, True):
        if s["id"] in EIGEN:
            continue
        xs = [x for x in eintraege(s) if not x.get("sub")]
        fine = [x for x in xs if x.get("fine")]
        offen = len(xs) - len(fine) + (len(fine) if len(fine) <= 2 or s["id"] in no_fine else 0)
        n_karten += 1
        if offen > MAX_EINFACH:
            warn("Einfach: Karte «%s» hat %d offene Einträge (höchstens %d)" % (s.get("title") or s["id"], offen, MAX_EINFACH))
    cards = getattr(m, "MZ_CARDS", None) or {}
    for cid, c in cards.items():
        if not c[3]:
            continue                                        # Karte nur in «Experte»
        offen = [x for x in m.MZ_ITEMS if x["card"] == cid and x["simple"] and not (x["sub"] or m.MENU_SUB.get(x["key"]))]
        n_karten += 1
        if len(offen) > MAX_EINFACH:
            warn("Einfach: Karte «%s» hat %d offene Einträge (höchstens %d)" % (c[1], len(offen), MAX_EINFACH))
    print("  ok   %d Karten gezählt" % n_karten)

    # ---- 2) Experte ----------------------------------------------------------------------------------------------------------------
    print("2) Experte: höchstens %d Einträge pro Unterabschnitt" % MAX_EXPERTE)
    teile = {}
    for s in schema(m, False):
        if s["id"] in EIGEN:
            continue
        for x in eintraege(s):
            teile.setdefault((s.get("title") or s["id"], x.get("sub") or ""), []).append(x["key"])
    for x in getattr(m, "MZ_ITEMS", []):
        c = cards.get(x["card"])
        if c:
            teile.setdefault((c[1], m.MENU_SUB.get(x["key"]) or ""), []).append(x["key"])
    for (karte, sid), ks in sorted(teile.items()):
        if len(ks) > MAX_EXPERTE:
            wo = "«%s ▸»" % name(sid) if sid else "ohne Unterabschnitt"
            warn("Experte: «%s» › %s hat %d Einträge (höchstens %d)" % (karte, wo, len(ks), MAX_EXPERTE))
    print("  ok   %d Teile gezählt (Karte oder Unterabschnitt)" % len(teile))

    # ---- 3) Karten pro Gruppe ------------------------------------------------------------------------------------------------------
    print("3) höchstens %d Karten pro Gruppe" % MAX_KARTEN)
    for pg in ("settings", "protect"):
        for gk, items in (getattr(m, "MS_PAGES", None) or {}).get(pg, []):
            if len(items) > MAX_KARTEN:
                warn("Gruppe: %s › «%s» hat %d Karten (höchstens %d)" % (pg, gk, len(items), MAX_KARTEN))

    print()
    if FEHLER:
        print("ROT: %d Fehler, %d Warnungen" % (len(FEHLER), len(WARN)))
        for t in FEHLER:
            print("  - " + t)
        return 1
    print("GRÜN (%d Warnungen zur Faustregel - nur zur Info)" % len(WARN))
    return 1 if (a.streng and WARN) else 0


if __name__ == "__main__":
    sys.exit(main())
