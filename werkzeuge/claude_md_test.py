#!/usr/bin/env python3
"""CLAUDE.md bleibt kurz und stimmt (Besitzer 12.12.2026): Kurzfassung oben, Einzelheiten in docs/regeln/.

Prüft: CLAUDE.md höchstens 15 KB (ROT darüber, damit jede Sitzung schnell startet); der Block «Die wichtigsten Regeln» steht
oben; jede genannte Datei unter docs/regeln/ existiert und jede Datei dort ist in CLAUDE.md genannt; abgelaufene «bis
TT.MM.JJJJ»-Fristen in CLAUDE.md / docs/regeln/ / CLAUDE_PI.md = WARNUNG (toter Text: nachführen oder entfernen, Besitzer fragen).
"""
import datetime
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRENZE = 15 * 1024
fehler, warnungen = [], []


def lesen(rel):
    with open(os.path.join(REPO, rel), encoding="utf-8") as f:
        return f.read()


def main(heute=None):
    heute = heute or datetime.date.today()
    s = lesen("CLAUDE.md")
    n = len(s.encode("utf-8"))
    (fehler if n > GRENZE else []).append("CLAUDE.md ist %d Bytes (höchstens %d): Einzelheiten nach docs/regeln/ verschieben" % (n, GRENZE))
    kopf = s[:3000]
    if "## Die wichtigsten Regeln" not in kopf:
        fehler.append("CLAUDE.md: «## Die wichtigsten Regeln» fehlt am Anfang")
    genannt = set(re.findall(r"docs/regeln/([\w\-]+\.md)", s))
    da = {f for f in os.listdir(os.path.join(REPO, "docs", "regeln")) if f.endswith(".md")}
    for f in sorted(genannt - da):
        fehler.append("CLAUDE.md nennt docs/regeln/%s, die Datei fehlt" % f)
    for f in sorted(da - genannt):
        fehler.append("docs/regeln/%s ist in CLAUDE.md nicht genannt" % f)
    dateien = ["CLAUDE.md", "CLAUDE_PI.md"] + ["docs/regeln/" + f for f in sorted(da)]
    for rel in dateien:
        for m in re.finditer(r"\bbis (?:\w+ )?(\d{1,2})\.(\d{1,2})\.(\d{4})", lesen(rel)):
            try:
                d = datetime.date(int(m.group(3)), int(m.group(2)), int(m.group(1)))
            except ValueError:
                continue
            if d < heute:
                warnungen.append("%s: Frist «%s» ist abgelaufen – nachführen oder (nach Nachfrage) entfernen" % (rel, m.group(0)))
    return n


def selbsttest():
    """the date rule on a fixed day (the real files may hold any date)"""
    global fehler, warnungen
    alt_f, alt_w = fehler, warnungen
    fehler, warnungen = [], []
    main(datetime.date(2099, 1, 1))
    hat_frist = any("Frist" in w for w in warnungen)
    fehler, warnungen = alt_f, alt_w
    return hat_frist


if __name__ == "__main__":
    n = main()
    frist_ok = selbsttest()
    for w in warnungen:
        print("WARNUNG:", w)
    for f in fehler:
        print("FEHLER:", f)
    if not frist_ok:
        print("FEHLER: die Fristen-Prüfung erkennt nichts (im Jahr 2099 müsste «bis 20.12.2026» abgelaufen sein)")
        fehler.append("x")
    print("CLAUDE.md: %d Bytes (Grenze %d) · docs/regeln/: %d Dateien" % (n, GRENZE, len(os.listdir(os.path.join(REPO, "docs", "regeln")))))
    print("ALLES GUT" if not fehler else "ROT")
    sys.exit(1 if fehler else 0)
