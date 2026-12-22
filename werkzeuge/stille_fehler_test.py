#!/usr/bin/env python3
"""Stille Fehler (5.23.0): `except …: pass` / `continue` in quelle/ (auch im Programmtext der Zusatz-ZIP, …_PY).

    python3 werkzeuge/stille_fehler_test.py            # prüft (nur Quelltext lesen, ohne Browser, ~20 s)
    python3 werkzeuge/stille_fehler_test.py --neu      # Obergrenzen auf den heutigen Stand setzen (nur bewusst)
    python3 werkzeuge/stille_fehler_test.py --liste    # alle stillen Stellen zeigen

Eine Stelle ist «still», wenn ein Fehler abgefangen wird und nichts geschieht. Wichtige Stellen rufen log_quiet (Teil 020).
Wer eine Stelle bewusst still lässt, schreibt den Grund dazu: `pass  # quiet: temp file` - sie zählt dann nicht.

1. Je Bereich (erstes «#@ Thema» im Kopf des Teils) nicht mehr stille Stellen ohne Grund als in stille_fehler_grenzen.json.
2. Teile von Alarm / Push / Speichern (STRENG): 0 stille Stellen ohne Grund.
3. Jeder Ort log_quiet("…") kommt nur einmal vor (die Drossel gilt pro Ort).
4. Verklemmung: log_event nimmt LOCK (020, kein RLock). Darum unter «with LOCK:» kein log_event / log_quiet und kein zweites
   «with LOCK:», auch nicht in einer gerufenen Funktion. Aufrufe nur nach Namen (keine Methoden). Der echte Ablauf über
   /api/state: werkzeuge/state_haenger_test.py.
"""
import ast
import collections
import glob
import json
import os
import re
import sys

WURZEL = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GRENZEN = os.path.join(WURZEL, "werkzeuge", "stille_fehler_grenzen.json")
STRENG = ("020", "040", "050", "060", "065", "066", "067", "100", "105", "130", "135", "163a", "410", "635b", "635d", "639zy",
          "639zzzzp", "639zzzzq", "639zzzzu", "639zzzzz")


def programmteile():
    """(Datei, Nummer, Bereich, Zeilen, Baum, Versatz) - der Teil selbst und jeder Programmtext in einem Literal"""
    for p in sorted(glob.glob(os.path.join(WURZEL, "quelle", "*.py"))):
        with open(p, encoding="utf-8") as f:
            txt = f.read()
        name = os.path.basename(p); zeilen = txt.split("\n")
        m = re.search(r"^#@ Thema:\s*([^,\n]+)", txt, re.M)
        kopf = (name, name.split("_")[0], (m.group(1).strip() if m else "?"), zeilen)
        baum = ast.parse(txt)
        yield kopf + (baum, 0)
        for c in ast.walk(baum):
            if isinstance(c, ast.Constant) and isinstance(c.value, str) and "def " in c.value and len(c.value) > 400:
                try:
                    yield kopf + (ast.parse(c.value), c.lineno - 1)
                except (SyntaxError, ValueError):         # kein Programmtext (Seite, JavaScript …)
                    continue


def still(h):
    return all(isinstance(b, (ast.Pass, ast.Continue)) or (isinstance(b, ast.Expr) and isinstance(b.value, ast.Constant)) for b in h.body)


class Netz:
    """wer ruft wen (nur Funktionen auf oberster Ebene, nach Namen; _x_base = x und Listen XY_HOOKS.append(fn) dazu)"""

    def __init__(self):
        self.ruft = collections.defaultdict(set); self.heisst = collections.defaultdict(set)
        self.haken = collections.defaultdict(set); self.log = collections.defaultdict(list); self.start = []

    @staticmethod
    def namen(rumpf):
        eigene = {n.name for b in rumpf for n in ast.walk(b) if isinstance(n, ast.FunctionDef)}
        out = set(); offen = list(rumpf)
        while offen:
            c = offen.pop()
            if isinstance(c, ast.Call):
                if any(k.arg == "target" for k in c.keywords):      # eigener Faden: hält die Sperre nicht
                    continue
                if isinstance(c.func, ast.Name) and c.func.id not in eigene:
                    out.add(c.func.id)
            if isinstance(c, ast.For):
                out |= {"#" + x.id for x in ast.walk(c.iter) if isinstance(x, ast.Name) and x.id.isupper()}
            offen.extend(ast.iter_child_nodes(c))
        return out

    def lesen(self, name, baum, ab):
        for n in baum.body:
            if isinstance(n, ast.Assign) and isinstance(n.value, ast.Name):
                for z in n.targets:
                    if isinstance(z, ast.Name):
                        self.heisst[z.id].add(n.value.id)
            if isinstance(n, ast.FunctionDef):
                self.ruft[n.name] |= self.namen(n.body)
                for c in ast.walk(n):
                    if isinstance(c, ast.Call) and isinstance(c.func, ast.Name) and c.func.id in ("log_quiet", "log_event"):
                        self.log[n.name].append(f"{name}:{c.lineno + ab}")
                    if isinstance(c, ast.With) and any(ast.unparse(i.context_expr) == "LOCK" for i in c.items):
                        self.log[n.name].append(f"{name}:{c.lineno + ab} (with LOCK)")
        proben = {id(x) for n in baum.body if isinstance(n, ast.FunctionDef) and n.name.endswith("_selftest") for x in ast.walk(n)}
        for n in ast.walk(baum):
            if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "append"
                    and isinstance(n.func.value, ast.Name) and n.args and isinstance(n.args[0], ast.Name)):
                self.haken[n.func.value.id].add(n.args[0].id)
            if isinstance(n, ast.With) and id(n) not in proben and any(ast.unparse(i.context_expr) == "LOCK" for i in n.items):
                self.start.append((f"{name}:{n.lineno + ab}", self.namen(n.body)))

    def unter_lock(self):
        """{Funktion: von wo} für alles, was mit gehaltenem LOCK laufen kann"""
        da = set(self.ruft) | set(self.heisst); von = {}; offen = []
        for wo, namen in self.start:
            for x in namen:
                if x in da and x not in von:
                    von[x] = wo; offen.append(x)
        while offen:
            x = offen.pop(); weiter = set(self.heisst.get(x, ()))
            for c in self.ruft.get(x, ()):
                weiter |= self.haken.get(c[1:], set()) if c[0] == "#" else {c}
            for y in weiter:
                if y in da and y not in von:
                    von[y] = x; offen.append(y)
        return von

    @staticmethod
    def weg(von, x):
        w = [x]
        while w[-1] in von and len(w) < 14:
            w.append(von[w[-1]])
        return " < ".join(w)


def main():
    zahl = collections.Counter(); grund = 0; orte = collections.defaultdict(list); stellen = []; rot = []; netz = Netz()
    for name, nr, bereich, zeilen, baum, ab in programmteile():
        netz.lesen(name, baum, ab)
        for n in ast.walk(baum):
            if isinstance(n, ast.ExceptHandler) and still(n):
                a, b = n.lineno + ab, n.body[-1].end_lineno + ab
                if any("# quiet:" in z or "· quiet:" in z for z in zeilen[a - 1:b]):
                    grund += 1; continue
                zahl[bereich] += 1; stellen.append(f"{name}:{a}")
                if nr in STRENG:
                    rot.append(f"{name}:{a}: still ohne Grund (Alarm / Push / Speichern) - log_quiet oder «# quiet: Grund»")
            if (isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "log_quiet" and n.args
                    and isinstance(n.args[0], ast.Constant) and not str(n.args[0].value).startswith("selftest.")):
                orte[n.args[0].value].append(f"{name}:{n.lineno + ab}")
    if "--liste" in sys.argv:
        print("\n".join(stellen))
    for k, w in sorted(orte.items()):
        if len(w) > 1:
            rot.append(f"Ort «{k}» doppelt: {', '.join(w)}")
    von = netz.unter_lock()
    assert len(netz.start) > 15 and len(netz.ruft) > 5000 and "fa_ring_note" in von, "Aufrufnetz leer?"
    for fn, wo in sorted(netz.log.items()):
        if fn in von:
            rot.append(f"{', '.join(wo)}: Protokoll / LOCK unter LOCK (Verklemmung): {netz.weg(von, fn)}")
    if "--neu" in sys.argv:
        with open(GRENZEN, "w", encoding="utf-8") as f:
            json.dump(dict(sorted(zahl.items())), f, ensure_ascii=False, indent=1); f.write("\n")
    with open(GRENZEN, encoding="utf-8") as f:
        grenzen = json.load(f)
    for b in sorted(set(zahl) | set(grenzen)):
        n, g = zahl.get(b, 0), int(grenzen.get(b, 0))
        print(f"  {b:32} {n:4} still (Grenze {g})")
        if n > g:
            rot.append(f"Bereich «{b}»: {n} stille Stellen, erlaubt {g} - log_quiet (Teil 020) oder «# quiet: Grund»")
    print(f"still ohne Grund: {sum(zahl.values())}, mit Grund: {grund}, log_quiet: {len(orte)} Orte")
    if rot:
        print("\n".join("ROT  " + r for r in rot)); return 1
    print("OK  stille Fehler"); return 0


if __name__ == "__main__":
    sys.exit(main())
