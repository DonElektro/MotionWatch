#!/usr/bin/env python3
"""Protokoll in der gewählten Sprache (Besitzer 22.12.2026): Texte der log_event-Aufrufe sammeln und mit der Tabelle vergleichen.

Das Protokoll bleibt englisch gespeichert; übersetzt wird nur beim Anzeigen (Teil 639zzzzzzzzzzzzzzp). Dieses Werkzeug liest quelle/
(ast, auch die …_PY-Literale) und macht aus jedem log_event-Aufruf ein Muster:

  {0} {1} …   eingesetzter Wert (Name, Zahl, Fehlertext) - bleibt, wie er ist
  {a} {b} …   Baustein: ein Stück mit festen Möglichkeiten («, mirrored», «on» / «off», Absender «web») - wird einzeln übersetzt;
              die Bausteine stehen als eigene Einträge in der Tabelle (Art «+»)

  python3 werkzeuge/protokoll_sprache.py                 Abdeckung je Sprache, fehlende und nicht mehr benutzte Muster
  python3 werkzeuge/protokoll_sprache.py --fehlt [de]    fehlende Muster, fertig zum Ausfüllen und Einfügen in PRT_TAB
  python3 werkzeuge/protokoll_sprache.py --einfuegen D   ausgefüllte Blöcke aus Datei D in PRT_TAB einsortieren (Teil neu schreiben)

Fehlt eine Übersetzung, ist das nur ein HINWEIS (Exit 0): die Zeile erscheint dann im Original. Exit 1 nur, wenn eine
Übersetzung kaputt ist (Platzhalter fehlen / zu viel, unbekanntes Zeichen am Zeilenanfang).
"""
import argparse
import ast
import glob
import os
import re
import string
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
TEIL = os.path.join(REPO, "quelle", "639zzzzzzzzzzzzzzp_protokoll_sprache.py")
SPR = ("de", "fr", "it", "rm")
# Werte, die MoveEye selbst als festes englisches Wort einsetzt (Absender, Grund, Zustand): als Baustein behandeln
WORT = {"who", "who_", "src", "source", "why", "why_", "by", "reason", "how", "cause", "err", "error", "msg", "msg_", "note", "txt", "text", "what",
        "mode", "state", "status", "where", "auto", "back", "kind_txt", "label_", "tail", "extra", "hint", "res_txt", "lost"}
# keine Texte: Kennungen, Dateinamen, Adressen («push.short_text», «/api/mode», «min_area», «photo_{0}.jpg», «http://{0}»)
KENNUNG = re.compile(r"^(?:https?:|\{a\}://|srv:|/|--)|^[^\s«»]*[A-Za-z0-9{}][._=][A-Za-z{][^\s«»]*$|^[a-z]+\d$|^help:")
PRINTF = re.compile(r"%(?:\((\w+)\))?[-+ #0]*(?:\d+|\*)?(?:\.\d+)?([sdrfgixXc%])")


def quelltexte():
    for f in sorted(glob.glob(os.path.join(REPO, "quelle", "*.py"))):
        if f == TEIL:
            continue
        name = os.path.basename(f)
        with open(f, encoding="utf-8") as fh:
            t = ast.parse(fh.read(), f)
        yield name, t
        for n in ast.walk(t):
            if isinstance(n, ast.Constant) and isinstance(n.value, str) and "log_event(" in n.value and "\n" in n.value:
                try:
                    yield name + "#", ast.parse(n.value)
                except SyntaxError:
                    pass                                    # eine Web-Seite oder Text, kein Programm


def aufrufname(n):
    f = n.func
    return f.id if isinstance(f, ast.Name) else f.attr if isinstance(f, ast.Attribute) else ""


def schluessel(n):
    """UPD["msg"] -> «UPD[msg]»"""
    if isinstance(n, ast.Subscript) and isinstance(n.value, ast.Name) and isinstance(n.slice, ast.Constant) and isinstance(n.slice.value, str):
        return n.value.id + "[" + n.slice.value + "]"
    return ""


class Sammler:
    def __init__(self):
        self.muster, self.teile, self.stellen = {}, {}, 0      # Muster -> Fundstelle · Baustein -> Fundstelle · Zahl der Aufrufe
        self.ohne = []
        self.frei = 0                                          # Aufrufe ohne festen Text (nur Werte)
        self.setzt, self.rufe, self.fns, self.listen, self.baeume = {}, {}, {}, {}, []

    def lesen(self):
        for name, t in quelltexte():
            alle = []
            stapel = [(t, None)]                               # jeder Knoten kennt die innerste Funktion, in der er steht
            while stapel:
                n, fn = stapel.pop()
                fn = n if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) else fn
                n.__dict__["_fn"] = fn
                alle.append(n)
                stapel += [(k, fn) for k in ast.iter_child_nodes(n)][::-1]
            self.baeume.append((name, alle))
            for n in alle:
                if isinstance(n, ast.FunctionDef):
                    self.fns.setdefault(n.name, n)
                if isinstance(n, ast.Assign):
                    for z in n.targets:
                        k = schluessel(z)
                        if k:
                            self.setzt.setdefault(k, []).append(n.value)
                if isinstance(n, ast.Call):
                    an = aufrufname(n)
                    if "selftest" not in getattr(getattr(n, "_fn", None), "name", ""):
                        self.rufe.setdefault(an, []).append(n)
                    if an == "update" and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Name):
                        for kw in n.keywords:
                            if kw.arg:
                                self.setzt.setdefault("%s[%s]" % (n.func.value.id, kw.arg), []).append(kw.value)
        for name, alle in self.baeume:
            for n in alle:
                if isinstance(n, ast.Call) and aufrufname(n) == "log_event" and len(n.args) > 1:
                    if getattr(getattr(n, "_fn", None), "name", "") == "log_event" or "selftest" in getattr(getattr(n, "_fn", None), "name", ""):
                        continue
                    self.stellen += 1
                    self.ort = "%s:%d" % (name, n.lineno)
                    self.gefunden = False
                    self.ganz(n.args[1], n)
                    if not self.gefunden:
                        self.frei += 1
                        self.ohne.append(self.ort + "  " + ast.unparse(n.args[1])[:80])
        for t in FEST:
            self.muster.setdefault(t, "fest")
        for t in FEST_TEILE:
            self.teile.setdefault(t, "fest")
        for t in list(self.teile):                             # gleich wie eine ganze Zeile: nur einmal übersetzen
            if t in self.muster:
                del self.teile[t]
        return self

    # -- Ausdruck -> Folge von ("L", Text) / ("V",) / ("A", [Ausdruck, …])
    def folge(self, n, fn, tiefe=0):
        if isinstance(n, ast.Constant):
            if not isinstance(n.value, str):
                return [("V",)]
            out, p = [], 0
            for m in re.finditer(r"\{\w+(?::[^{}]*)?\}", n.value):     # «… {pct} %» für str.format
                out += [("L", n.value[p:m.start()]), ("V",)]; p = m.end()
            return out + [("L", n.value[p:])]
        if isinstance(n, ast.JoinedStr):
            out = []
            for v in n.values:
                if isinstance(v, ast.FormattedValue):
                    out += self.folge(v.value, fn, tiefe) if v.format_spec is None or isinstance(v.value, ast.Constant) else [("V",)]
                else:
                    out += self.folge(v, fn, tiefe)
            return out
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Add):
            return self.folge(n.left, fn, tiefe) + self.folge(n.right, fn, tiefe)
        if isinstance(n, ast.BinOp) and isinstance(n.op, ast.Mod):
            links = self.folge(n.left, fn, tiefe)
            werte = list(n.right.elts) if isinstance(n.right, ast.Tuple) else [n.right]
            out = []
            for x in links:
                if x[0] != "L":
                    out.append(x); continue
                p = 0
                for m in PRINTF.finditer(x[1]):
                    out.append(("L", x[1][p:m.start()])); p = m.end()
                    if m.group(2) == "%":
                        out.append(("L", "%")); continue
                    if m.group(1) is not None or not werte:
                        out.append(("V",)); continue
                    w = werte.pop(0)
                    out += self.folge(w, fn, tiefe) if m.group(2) == "s" else [("V",)]
                out.append(("L", x[1][p:]))
            return out
        if isinstance(n, ast.IfExp):
            return [("A", [n.body, n.orelse])]
        if isinstance(n, ast.BoolOp):
            return [("A", list(n.values))]
        if isinstance(n, ast.Subscript):
            if isinstance(n.slice, ast.Slice):
                return self.folge(n.value, fn, tiefe)          # abgeschnitten [:200]
            if isinstance(n.value, ast.Dict):
                return [("A", list(n.value.values))]
            k = schluessel(n)
            if k and self.setzt.get(k) and tiefe < 3 and k.split("[")[1][:-1] in WORT | {"install", "job", "last", "why", "mode", "err"}:
                return [("A", list(self.setzt[k]))]
            return [("V",)]
        if isinstance(n, ast.Call):
            an = aufrufname(n)
            if an in ("strip", "rstrip", "replace") and isinstance(n.func, ast.Attribute):
                return self.folge(n.func.value, fn, tiefe)
            if an in ("str", "tr", "blinki_scrub", "h8_scrub") and n.args:
                return self.folge(n.args[0], fn, tiefe)
            if an == "get" and isinstance(n.func, ast.Attribute) and isinstance(n.func.value, ast.Dict):
                return [("A", list(n.func.value.values) + n.args[1:])]
            if an == "join" and isinstance(n.func, ast.Attribute) and n.args:
                a = n.args[0]
                if isinstance(a, (ast.GeneratorExp, ast.ListComp)):
                    f = self.folge(a.elt, fn, tiefe)
                    if any(x[0] == "A" or x[0] == "L" and re.search(r"[A-Za-z]{2}", x[1]) for x in f):
                        return [("A", [a.elt])]
                if isinstance(a, ast.Name) and fn is not None:
                    quellen = [fn] + [self.fns[aufrufname(k.value)] for k in ast.walk(fn) if isinstance(k, ast.Assign)     # did = xy_migrate(…)
                                      and isinstance(k.value, ast.Call) and aufrufname(k.value) in self.fns
                                      and any(isinstance(z, ast.Name) and z.id == a.id for z in k.targets)]
                    if a.id == "did" and a.id not in self.listen:
                        self.listen[a.id] = [k for ks in self.rufe.get("append", []) for k in ks.args if isinstance(ks.func.value, ast.Name)
                                             and ks.func.value.id == a.id]                                               # did = _f() aus einer Liste
                        self.listen[a.id] += [x for nm, f_ in self.fns.items() if nm.endswith("_migrate") for k in ast.walk(f_)
                                              if isinstance(k, ast.Return) and isinstance(k.value, ast.List) for x in k.value.elts]
                    if len(quellen) > 1 or a.id in self.listen:
                        q = [k.args[0] for f_ in quellen[1:] for k in ast.walk(f_) if isinstance(k, ast.Call) and aufrufname(k) == "append" and k.args]
                        q = [x for x in q + self.listen.get(a.id, []) if self.hat_text(x)]
                        if q:
                            return [("A", q)]
                    dazu = [k.args[0] for k in ast.walk(fn) if isinstance(k, ast.Call) and aufrufname(k) == "append" and k.args
                            and isinstance(k.func, ast.Attribute) and isinstance(k.func.value, ast.Name) and k.func.value.id == a.id]
                    if dazu:
                        return [("A", dazu)]
            return [("V",)]
        if isinstance(n, ast.Name) and tiefe < 3:
            w = self.zuweisungen(n.id, fn)
            if w:
                return [("A", w)]
            if n.id in WORT:
                return [("A", [])]
        if isinstance(n, ast.Attribute) and n.attr in WORT:
            return [("A", [])]
        return [("V",)]

    def zuweisungen(self, name, fn):
        """was dieser Name in seiner Funktion sein kann: feste Texte (auch als Argument eines Aufrufs von fn)"""
        if fn is None:
            return []
        out = []
        if "_zuw" not in fn.__dict__:
            fn.__dict__["_zuw"] = [k for k in ast.walk(fn) if isinstance(k, ast.Assign)]
        for k in fn.__dict__["_zuw"]:
            for z in k.targets:
                if isinstance(z, ast.Name) and z.id == name:
                    out.append(k.value)
                if isinstance(z, ast.Tuple) and isinstance(k.value, ast.Tuple) and len(z.elts) == len(k.value.elts):
                    out += [v for a, v in zip(z.elts, k.value.elts) if isinstance(a, ast.Name) and a.id == name]
        a = fn.args
        pos = [x.arg for x in a.posonlyargs + a.args]
        alle = pos + [x.arg for x in a.kwonlyargs]
        if name in alle:
            if name in pos and len(pos) - pos.index(name) <= len(a.defaults):
                out.append(a.defaults[pos.index(name) - len(pos)])
            i = pos.index(name) if name in pos else -1
            meth = bool(pos and pos[0] == "self")
            for r in self.rufe.get(fn.name, []):
                j = i - (1 if meth else 0)
                if 0 <= j < len(r.args) and not any(isinstance(x, ast.Starred) for x in r.args[:j + 1]):
                    out.append(r.args[j])
                out += [kw.value for kw in r.keywords if kw.arg == name]
        return [x for x in out if self.hat_text(x)]

    @staticmethod
    def hat_text(x):
        return any(isinstance(k, ast.Constant) and isinstance(k.value, str) and re.search(r"[A-Za-z]{2}", k.value)
                   for k in ast.walk(x)) if isinstance(x, (ast.Constant, ast.JoinedStr, ast.BinOp, ast.IfExp, ast.BoolOp)) else False

    def text(self, folge, fn, tiefe):
        """Folge -> Muster; die Möglichkeiten eines Bausteins kommen als eigene Einträge in self.teile"""
        s, v, b = "", 0, 0
        for x in folge:
            if x[0] == "L":
                s += x[1].replace("{", "(").replace("}", ")") if "{" in x[1] or "}" in x[1] else x[1]
            elif x[0] == "V":
                s += "{%d}" % v; v += 1
            else:
                s += "{%s}" % string.ascii_lowercase[b]; b += 1
                for w in x[1]:
                    self.baustein(w, tiefe + 1)
        return " ".join(s.split("\n"))

    def baustein(self, n, tiefe):
        if tiefe > 4:
            return
        fn = getattr(n, "_fn", None)
        f = self.folge(n, fn, tiefe)
        if len(f) == 1 and f[0][0] == "A":
            for w in f[0][1]:
                self.baustein(w, tiefe + 1)
            return
        t = self.text(f, fn, tiefe).strip()
        if fester(t) and not KENNUNG.match(t):
            self.teile.setdefault(t, self.ort)
            self.gefunden = True

    def ganz(self, n, ruf, tiefe=0):
        fn = getattr(ruf, "_fn", None) if tiefe == 0 else getattr(n, "_fn", None)
        f = self.folge(n, fn, tiefe)
        while f and f[0] == ("L", ""):
            f.pop(0)
        if f and f[0][0] == "A" and tiefe < 4:                 # der Anfang hat Möglichkeiten: je ein eigenes Muster
            rest = f[1:]
            for w in f[0][1]:
                fw = self.folge(w, getattr(w, "_fn", None), tiefe + 1)
                if rest or not (len(fw) == 1 and fw[0][0] == "A"):
                    self.eintrag(fw + rest, fn, tiefe)
                else:
                    self.ganz(w, ruf, tiefe + 1)
            if f[0][1]:
                return
        self.eintrag(f, fn, tiefe)

    def eintrag(self, f, fn, tiefe):
        t = self.text(f, fn, tiefe).strip()
        if fester(t):
            self.muster.setdefault(t, self.ort)
            self.gefunden = True


def fester(t):
    """hat das Muster festen Text (ein Wort mit mindestens zwei Buchstaben ausserhalb der Platzhalter)?"""
    return bool(re.search(r"[A-Za-zÀ-ÿ]{2}", re.sub(r"\{\w+\}", " ", t)))


# von Hand: Zeilen, die nicht als fester Text in einem log_event-Aufruf stehen
FEST = [
    "Status: {a}",                                         # status_line() (390): Stücke zwischen « · »
    "{0} does not answer on I2C {1} – {a}",                # ups_err_text (100)
    "MoveEye starter: {a} - started {0}",                  # der Starter (140)
    "Tunnel line {0}: {1} uses the code of a line that is taken ({2}) - it needs the code of the other line",   # _tun_admit (180)
    "Tunnel: a second, older simulator window ({0}) is refused - please close it",
    "Tunnel: a newer simulator window connected ({0}) - the lines of the older one are closed. Two simulators were open: close the old window.",
]
FEST_TEILE = [
    "moveeye_start.json missing or damaged - used the copy in the data folder", "not started (checksum does not match the record): {0}",
    "arming", "disarmed", "armed", "camera {a}", "Wi-Fi {0} dBm", "internet ok", "no internet", "{0} MB free", "{0} V UNDER-VOLTAGE", "battery {0} %",
    "remote: {0}", "persons today {0}", "short", "long", "connecting", "connecting…", "connection lost - reconnecting", "tool mode",
    # die Statuszeile mit dem letzten Push-Grund (STATE["notify_status"]: 060, 285, 579a, 635b, 639zzzzp, 639zzzzzg)
    "off", "paused", "paused (push pause)", "quiet hours", "not reported (level)", "guests expected", "simulation: only alarms", "sent {0} (HTTP {1})",
    "error: no Wi-Fi (simulator)", "error: no internet (simulator)", "error: {0}",
]


# ---- die Tabelle --------------------------------------------------------------------------------------------------------------------
def tabelle_lesen(text):
    """PRT_TAB -> {Muster: [de, fr, it, rm]}, Menge der Bausteine, Fehler. Ein Block: «= Muster» (Zeile) oder «+ Baustein», danach
    «de …», «fr …», «it …», «rm …»; Leerzeile und «#» sind frei."""
    tab, teile, fehler, k = {}, set(), [], None
    for i, z in enumerate(text.split("\n"), 1):
        if not z.strip() or z.startswith("#"):
            continue
        art, rest = z[:2], z[2:].strip()
        if art in ("= ", "+ "):
            k = rest
            if k in tab:
                fehler.append("Zeile %d: doppelt: %s" % (i, k))
            tab[k] = ["", "", "", ""]
            if art == "+ ":
                teile.add(k)
        elif art in SPR and k is not None and z[2:3] in ("", " "):
            tab[k][SPR.index(art)] = rest
        else:
            fehler.append("Zeile %d: «%s»" % (i, z[:60]))
    return tab, teile, fehler


def platzhalter(t):
    return sorted(re.findall(r"\{\w+\}", t))


def teil_tabelle(pfad=TEIL):
    with open(pfad, encoding="utf-8") as f:
        t = ast.parse(f.read())
    for n in t.body:
        if isinstance(n, ast.Assign) and getattr(n.targets[0], "id", "") == "PRT_TAB":
            return n.value.value
    return ""


def pruefen(s=None):
    s = s or Sammler().lesen()
    tab, teile, fehler = tabelle_lesen(teil_tabelle()) if os.path.isfile(TEIL) else ({}, set(), [])
    for k, w in tab.items():
        for l, x in zip(SPR, w):
            if x and platzhalter(x) != platzhalter(k):
                fehler.append("%s: Platzhalter anders: %s -> %s" % (l, k, x))
    alle = {**s.muster, **s.teile}
    fehlt = {l: [k for k in alle if not (tab.get(k) or [""] * 4)[i]] for i, l in enumerate(SPR)}
    return {"sammler": s, "tab": tab, "teile": teile, "fehler": fehler, "alle": alle, "fehlt": fehlt, "alt": [k for k in tab if k not in alle]}


def blatt(tab, teile):
    out = []
    for art, ks in (("=", [k for k in tab if k not in teile]), ("+", [k for k in tab if k in teile])):
        for k in sorted(ks, key=lambda x: (x.lower(), x)):
            out.append(art + " " + k)
            out += ["%s %s" % (l, w) for l, w in zip(SPR, tab[k]) if w]
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description="Protokoll-Texte sammeln und mit der Übersetzungs-Tabelle vergleichen")
    ap.add_argument("--fehlt", nargs="?", const="de", default="", choices=("",) + SPR)
    ap.add_argument("--einfuegen", default="", metavar="DATEI")
    ap.add_argument("--ohne-text", action="store_true", help="die Aufrufe zeigen, die nur einen Wert schreiben")
    a = ap.parse_args()
    if a.einfuegen:
        with open(TEIL, encoding="utf-8") as f:
            q = f.read()
        alt = teil_tabelle()
        tab, teile, f1 = tabelle_lesen(alt)
        with open(a.einfuegen, encoding="utf-8") as f:
            neu, nt, f2 = tabelle_lesen(f.read())
        for k, w in neu.items():
            tab[k] = [x or y for x, y in zip(w, tab.get(k) or [""] * 4)]
            (teile.add if k in nt else teile.discard)(k)
        text = blatt(tab, teile)
        if f1 or f2 or '"""' in text:
            sys.exit("Nicht geschrieben: " + "; ".join((f1 + f2)[:20]))
        with open(TEIL, "w", encoding="utf-8") as f:
            f.write(q.replace('PRT_TAB = r"""' + alt + '"""', 'PRT_TAB = r"""\n' + text + '\n"""', 1))
    r = pruefen()
    s, n = r["sammler"], len(r["alle"])
    if a.fehlt:
        for k in r["fehlt"][a.fehlt]:
            print(("= " if k in s.muster else "+ ") + k)
        return 1 if r["fehler"] else 0
    print("log_event-Aufrufe: %d, davon ohne festen Text: %d · Muster: %d Zeilen + %d Bausteine" % (s.stellen, s.frei, len(s.muster), len(s.teile)))
    for l in SPR:
        print("  %s: %d von %d (%.1f %%)" % (l, n - len(r["fehlt"][l]), n, 100.0 * (n - len(r["fehlt"][l])) / max(1, n)))
    for k in r["fehlt"]["de"][:30]:
        print("HINWEIS ohne Übersetzung (erscheint im Original): %s  [%s]" % (k, r["alle"][k]))
    if a.ohne_text:
        print("Aufrufe ohne festen Text:\n  " + "\n  ".join(s.ohne))
    if r["alt"]:
        print("HINWEIS nicht mehr im Quelltext gefunden (bleiben für ältere Protokolle): %d" % len(r["alt"]))
    for x in r["fehler"]:
        print("FEHLER " + x)
    return 1 if r["fehler"] else 0


if __name__ == "__main__":
    sys.exit(main())
