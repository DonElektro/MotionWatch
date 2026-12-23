#!/usr/bin/env python3
"""Kein JavaScript hinter einem //-Kommentar in derselben Zeile (23.12.2026, 5.24.0).

  python3 werkzeuge/kommentar_schluckt_test.py

Fund: beim Zusammenziehen zweier Zeilen geriet eine Anweisung hinter den Kommentar («… return; }   // empty: to the field const j =
await act(…);»). Der Browser liest das als Kommentar, der Knopf «Upload-Schlüssel setzen» tat nichts, ohne Fehler beim Laden.
Geprüft: alle Texte (Zeichenketten) in quelle/*.py, darin jede Zeile mit //, und games/web/*.js. Python selbst (// = Division) zählt
nicht. Auskommentiertes ist erlaubt, wenn der Kommentar mit der Anweisung beginnt («// foo();»); gemeldet wird nur
«Worte, dann Anweisung bis zum Ende der Zeile»."""
import ast
import glob
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
KOMMENTAR = re.compile(r"""(?<![:"'\\/`])//(?![/*])(.*)$""")
NAME = r"[A-Za-z_$][\w$]*(?:\.[A-Za-z_$][\w$]*|\[[^\]]+\])*"
ANWEISUNG = re.compile(r"[\w).:,»…–-]\s+(?:"
                       r"(?:const|let|var)\s+[\w${\[][^=;]*=(?!=).*"            # const x = …
                       r"|(?:return\s+)?await\s+" + NAME + r"\(.*"             # await f(…
                       r"|" + NAME + r"(?:\([^;]*\))?(?:\." + NAME + r")*\s*[+-]?=(?![=>])(?!\s*(?!new\b|await\b|async\b|function\b|typeof\b)\w+\s+\w)[^;]+;(?:.*[;}])?\s*$"    # a.b = …; (not «x = two words;»)
                       r"|" + NAME + r"\((?:[^;()]|\([^()]*\))*\);(?:.*[;}])?\s*$"                            # f(…);
                       r")")


def funde(text):
    """-> [(Zeile ab 0, Kommentar)]"""
    r = []
    for i, z in enumerate(text.split("\n")):
        if "//" not in z:
            continue
        m = KOMMENTAR.search(z)
        if m and not re.match(r"\s*[\w.]+\s*[,)+*-]", m.group(1)) and ANWEISUNG.search(m.group(1)):    # (Python in einem Text: n // 2, …)
            r.append((i, m.group(1).strip()))
    return r


def main():
    schlecht = ['if (!k) { f.focus(); return; }   // empty: to the field (no click) const j = await act({a: 1}, $("b"));',
                "b.innerHTML = X;   // 639zzzc: line symbol b.title = T('a'); b.setAttribute('x', T('a'));", "a();  // then b();", "x = 1; // note await foo(1);"]
    gut = ["a();   // several controllers: 1 = head, 2 = rover (changeable in the help)", 'const u = "https://x.y/z"; let v = u;', "// foo(1);", "a(); // see act() above", "// the head fills it (size from fit(): --mf-head);", "// not big = it fills the box;", "a(); // b.x = 1;",
           "fetch('//host/a'); const j = 1;"]
    rot = ["Selbsttest nicht erkannt: " + z for z in schlecht if not funde(z)] + ["Selbsttest falsch gemeldet: " + z for z in gut if funde(z)]
    n = 0
    for f in sorted(glob.glob(os.path.join(ROOT, "quelle", "*.py"))):
        for k in ast.walk(ast.parse(open(f, encoding="utf-8").read())):
            if isinstance(k, ast.Constant) and isinstance(k.value, str) and "//" in k.value:
                n += 1
                rot += ["%s (Text ab Zeile %d, dort Zeile %d): // %s" % (os.path.basename(f), k.lineno, i + 1, c[:200]) for i, c in funde(k.value)]
    for f in sorted(glob.glob(os.path.join(ROOT, "games", "web", "*.js"))):
        n += 1
        rot += ["%s:%d: // %s" % (os.path.basename(f), i + 1, c[:200]) for i, c in funde(open(f, encoding="utf-8").read())]
    for x in rot:
        print("ROT  " + x)
    print("%d Texte mit // geprüft" % n)
    print("OK  kein verschlucktes JavaScript" if not rot else "FEHLGESCHLAGEN (%d)" % len(rot))
    return 1 if rot else 0


if __name__ == "__main__":
    sys.exit(main())
