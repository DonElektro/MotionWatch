#!/usr/bin/env python3
"""Code-Landkarte: schreibt LANDKARTE.md im Wurzelordner des Repositorys (Besitzer 05.12.2026, «mobile Entwicklung»).

Für Claude (auch Claude Code auf dem Pi, CLAUDE_PI.md): wo steht was? Pro Teil in quelle/: Thema (Kopfzeile «#@»), Funktionen /
Klassen (auch im Programmtext-Literal «…_PY», Teil 639zzzzk_blinki_kern), Flask-Routen, Einstellungs-Schlüssel (CFG, …_DEF,
DEFAULTS, TOGGLES / SLIDERS / TEXTS), welche anderen Teile er aufruft und wie viele Teile ihn aufrufen. Dazu eine Kurzübersicht
von games/, werkzeuge/ und simulator3d/scripts/.

Deterministisch: gleiche Eingabe -> Byte für Byte gleiche Datei (sortiert, keine Zeit, kein Rechnername). werkzeuge/bauen.py
schreibt sie bei jedem Bau; «bauen.py --pruefen» bricht ab, wenn der Teil «quelle/» nicht mehr stimmt, und warnt nur, wenn die
Kurzübersicht (games/, werkzeuge/, simulator3d/) veraltet ist – so bleibt ein reiner Simulator- oder Werkzeug-Release grün.

  python3 werkzeuge/landkarte.py            # LANDKARTE.md schreiben
  python3 werkzeuge/landkarte.py --pruefen  # Exit 1, wenn der Teil quelle/ nicht aktuell ist (Exit 0 + Hinweis bei der Übersicht)
"""
import ast
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
DATEI = "LANDKARTE.md"
TRENNER = "<!-- ab hier: Kurzübersicht (bauen.py --pruefen warnt nur) -->"
MAX_NAMEN = 80               # functions / classes listed per part
MAX_EINST = 60               # settings keys listed per part
MAX_ROUTEN = 40
UEBERALL = 25                # a function that more than this many parts call is «everywhere» (tr, log_event …): not listed per part
MAX_NUTZT = 8                # parts listed under «nutzt»
MAX_NUTZT_NAMEN = 4

_KOPF = re.compile(r"^#@\s*(?:Motion Watch|MoveEye)\s*[–-]\s*Teil\s+[^:]+:\s*")
_FUSS = re.compile(r"\s*Wird von werkzeuge/bauen\.py.*$")
_ROUTE = re.compile(r"""@\w+\.route\(\s*["']([^"']+)["'](?:\s*,\s*methods\s*=\s*[\[(]([^\])]*)[\])])?""")
_URLRULE = re.compile(r"""add_url_rule\(\s*["']([^"']+)["']""")
_EINST_LISTEN = ("TOGGLES", "SLIDERS", "TEXTS")
_EINST_DICT = re.compile(r"^(CFG|DEFAULTS|FACTORY_CFG|_?[A-Z0-9_]*_DEF|_[A-Z0-9_]*_KEYS)$")
_KEY = re.compile(r"^[a-z][a-z0-9_]{1,60}$")


def teile():
    q = os.path.join(REPO, "quelle")
    return sorted(f for f in os.listdir(q) if f.endswith(".py") and f[:3].isdigit())


def _lesen(p):
    with open(p, encoding="utf-8", newline="") as f:
        return f.read()


def thema(text):
    z = text.split("\n", 1)[0]
    if not z.startswith("#@"):
        return ""
    z = _FUSS.sub("", _KOPF.sub("", z)).strip()
    return z if len(z) <= 400 else z[:399].rstrip() + "…"


def _baeume(text, name):
    """the tree of the part and of every top-level program literal NAME_PY = r'''…''' (zd_exec)"""
    try:
        t = ast.parse(text, name)
    except SyntaxError:
        return []
    out = [t]
    for nd in t.body:
        if isinstance(nd, ast.Assign) and len(nd.targets) == 1 and isinstance(nd.targets[0], ast.Name) and nd.targets[0].id.endswith("_PY") \
                and isinstance(nd.value, ast.Constant) and isinstance(nd.value.value, str):
            try:
                out.append(ast.parse(nd.value.value, name + ":" + nd.targets[0].id))
            except SyntaxError:
                pass
    return out


def _oben(tree):
    """top-level statements, also inside if / try / for at the top (parts guard definitions like that)"""
    st = list(tree.body)
    while st:
        nd = st.pop(0)
        yield nd
        if isinstance(nd, (ast.If, ast.Try, ast.For, ast.While, ast.With)):
            for feld in ("body", "orelse", "finalbody"):
                st[0:0] = list(getattr(nd, feld, []) or [])
            for h in getattr(nd, "handlers", []) or []:
                st[0:0] = list(h.body)


def _str(nd):
    return nd.value if isinstance(nd, ast.Constant) and isinstance(nd.value, str) else None


def analyse(name, text):
    """{thema, zeilen, defs [names], klassen {name: n methods}, routen, einst, aufrufe {name}}"""
    a = {"thema": thema(text), "zeilen": text.count("\n") + (0 if text.endswith("\n") else 1), "defs": [], "klassen": {}, "routen": [],
         "einst": [], "aufrufe": set()}
    seen_d, seen_e = set(), set()

    def einst(k):
        if isinstance(k, str) and _KEY.match(k) and k not in seen_e:
            seen_e.add(k); a["einst"].append(k)

    for tree in _baeume(text, name):
        for nd in _oben(tree):
            if isinstance(nd, (ast.FunctionDef, ast.AsyncFunctionDef)) and nd.name not in seen_d:
                seen_d.add(nd.name); a["defs"].append(nd.name)
            elif isinstance(nd, ast.ClassDef) and nd.name not in a["klassen"]:
                a["klassen"][nd.name] = sum(isinstance(x, (ast.FunctionDef, ast.AsyncFunctionDef)) for x in nd.body)
            elif isinstance(nd, ast.Assign) and len(nd.targets) == 1 and isinstance(nd.targets[0], ast.Name):
                n = nd.targets[0].id
                if _EINST_DICT.match(n) and isinstance(nd.value, ast.Dict):
                    for k in nd.value.keys:
                        einst(_str(k))
                elif n in _EINST_LISTEN and isinstance(nd.value, (ast.List, ast.Tuple)):
                    for e in nd.value.elts:
                        if isinstance(e, ast.Tuple) and len(e.elts) > 1:
                            einst(_str(e.elts[1]))
        for nd in ast.walk(tree):
            if isinstance(nd, ast.Call) and isinstance(nd.func, ast.Attribute) and isinstance(nd.func.value, ast.Name):
                obj, meth = nd.func.value.id, nd.func.attr
                if obj in ("CFG", "DEFAULTS", "FACTORY_CFG") and meth == "setdefault" and nd.args:
                    einst(_str(nd.args[0]))
                elif obj in _EINST_LISTEN and meth in ("append", "insert", "extend"):
                    for arg in nd.args:
                        for e in (arg.elts if isinstance(arg, (ast.List, ast.Tuple)) and not (len(arg.elts) > 1 and _str(arg.elts[0]) is not None
                                                                                              and _str(arg.elts[1]) is not None) else [arg]):
                            if isinstance(e, ast.Tuple) and len(e.elts) > 1:
                                einst(_str(e.elts[1]))
            elif isinstance(nd, ast.Assign) and len(nd.targets) == 1 and isinstance(nd.targets[0], ast.Subscript) \
                    and isinstance(nd.targets[0].value, ast.Name) and nd.targets[0].value.id in ("DEFAULTS", "FACTORY_CFG"):
                einst(_str(nd.targets[0].slice))
            elif isinstance(nd, ast.Name) and isinstance(nd.ctx, ast.Load):
                a["aufrufe"].add(nd.id)
    for m in _ROUTE.finditer(text):
        meth = ",".join(sorted({x.strip().strip("'\"").upper() for x in (m.group(2) or "").split(",") if x.strip()} - {"GET"}))
        r = m.group(1) + (" (" + meth + ")" if meth else "")
        if r not in a["routen"]:
            a["routen"].append(r)
    for m in _URLRULE.finditer(text):
        if m.group(1) not in a["routen"]:
            a["routen"].append(m.group(1))
    return a


def _liste(xs, cap):
    xs = list(xs)
    return ", ".join("`%s`" % x for x in xs[:cap]) + (" … (+%d)" % (len(xs) - cap) if len(xs) > cap else "")


def quelle_teil():
    """the part «quelle/» of the map (checked strictly)"""
    namen = teile()
    A = {n: analyse(n, _lesen(os.path.join(REPO, "quelle", n))) for n in namen}
    wo = {}                                                   # function / class -> first part that defines it
    for n in namen:
        for d in A[n]["defs"] + list(A[n]["klassen"]):
            wo.setdefault(d, n)
    wer = {}                                                  # name -> parts that use it (not the defining one)
    for n in namen:
        for x in A[n]["aufrufe"]:
            if x in wo and wo[x] != n:
                wer.setdefault(x, set()).add(n)
    ueberall = sorted(x for x, s in wer.items() if len(s) > UEBERALL)
    benutzt = {}                                              # part -> number of other parts that use one of its names
    for x, s in wer.items():
        benutzt.setdefault(wo[x], set()).update(s)
    L = ["## quelle/ – %d Teile" % len(namen), "",
         "Reihenfolge = Reihenfolge in der gebauten Datei. «nutzt» = Funktionen / Klassen aus anderen Teilen (ohne die überall "
         "gebrauchten), «genutzt von» = so viele andere Teile rufen etwas aus diesem Teil auf.", "",
         "Überall gebraucht (mehr als %d Teile): %s" % (UEBERALL, _liste(ueberall, 200)), ""]
    for n in namen:
        a = A[n]
        L.append("### `%s` · %d Zeilen" % (n, a["zeilen"]))
        if a["thema"]:
            L.append(a["thema"])
        if a["defs"]:
            L.append("- Funktionen: " + _liste(a["defs"], MAX_NAMEN))
        if a["klassen"]:
            L.append("- Klassen: " + ", ".join("`%s` (%d Methoden)" % (k, v) for k, v in a["klassen"].items()))
        if a["routen"]:
            L.append("- Routen: " + _liste(a["routen"], MAX_ROUTEN))
        if a["einst"]:
            L.append("- Einstellungen: " + _liste(a["einst"], MAX_EINST))
        nutzt = {}
        for x in a["aufrufe"]:
            if x in wo and wo[x] != n and x not in ueberall:
                nutzt.setdefault(wo[x], []).append(x)
        if nutzt:
            top = sorted(nutzt.items(), key=lambda kv: (-len(kv[1]), kv[0]))[:MAX_NUTZT]
            L.append("- nutzt: " + "; ".join("%s (%s)" % (t[:-3], ", ".join(sorted(xs)[:MAX_NUTZT_NAMEN]) + (" …" if len(xs) > MAX_NUTZT_NAMEN else ""))
                                             for t, xs in top) + (" · +%d Teile" % (len(nutzt) - MAX_NUTZT) if len(nutzt) > MAX_NUTZT else ""))
        if benutzt.get(n):
            L.append("- genutzt von: %d Teilen" % len(benutzt[n]))
        L.append("")
    return "\n".join(L)


def _erste_zeile_py(p):
    try:
        t = ast.parse(_lesen(p))
        d = ast.get_docstring(t) or ""
    except (SyntaxError, ValueError, OSError, UnicodeDecodeError):
        d = ""
    if not d:
        try:
            for z in _lesen(p).splitlines()[:12]:
                if z.startswith("#") and not z.startswith("#!") and len(z.strip("# -=")) > 3:
                    return z.lstrip("# ").strip()
        except (OSError, UnicodeDecodeError):
            pass
    return d.strip().split("\n", 1)[0].strip()


def _erste_zeile_kommentar(p, zeichen=("#", "##")):
    try:
        for z in _lesen(p).splitlines()[:15]:
            s = z.strip()
            if s.startswith("#!") or s.startswith("extends") or s.startswith("class_name") or not s:
                continue
            if s.startswith(zeichen) and len(s.strip("# -=")) > 3:
                return s.lstrip("#").strip()
    except (OSError, UnicodeDecodeError):
        pass
    return ""


def _kurz(s, n=160):
    s = " ".join(str(s).split())
    return s if len(s) <= n else s[:n - 1].rstrip() + "…"


def uebersicht():
    L = ["## games/ – Spiele (eigene Ordner, nicht in quelle/)", ""]
    g = os.path.join(REPO, "games")
    for n in sorted(os.listdir(g)) if os.path.isdir(g) else []:
        p = os.path.join(g, n)
        if os.path.isdir(p):
            k = len([x for x in os.listdir(p) if not x.startswith(".")])
            L.append("- `games/%s/` (%d Einträge)" % (n, k))
        elif not n.startswith("."):
            L.append("- `games/%s`" % n)
    L += ["", "## werkzeuge/ – Bauen, Prüfen, Tests (Tests stehen in `werkzeuge/ci_tests.txt`)", ""]
    w = os.path.join(REPO, "werkzeuge")
    for n in sorted(os.listdir(w)):
        p = os.path.join(w, n)
        if os.path.isdir(p):
            if not n.startswith(".") and n != "__pycache__":
                L.append("- `werkzeuge/%s/` (Ordner)" % n)
            continue
        if n.endswith(".py"):
            L.append("- `%s` – %s" % (n, _kurz(_erste_zeile_py(p)) or "–"))
        elif n.endswith((".sh", ".gd")):
            L.append("- `%s` – %s" % (n, _kurz(_erste_zeile_kommentar(p)) or "–"))
    L += ["", "## simulator3d/ – MoveEye Sim (Godot)", "",
          "Ordner: " + ", ".join("`%s/`" % n for n in sorted(os.listdir(os.path.join(REPO, "simulator3d")))
                                if os.path.isdir(os.path.join(REPO, "simulator3d", n)) and not n.startswith(".")) if os.path.isdir(os.path.join(REPO, "simulator3d")) else "–",
          "", "### simulator3d/scripts/", ""]
    s = os.path.join(REPO, "simulator3d", "scripts")
    for n in sorted(os.listdir(s)) if os.path.isdir(s) else []:
        if n.endswith(".gd"):
            L.append("- `%s` – %s" % (n, _kurz(_erste_zeile_kommentar(os.path.join(s, n))) or "–"))
    L.append("")
    return "\n".join(L)


def erzeugen():
    kopf = ["# LANDKARTE – wo steht was in MoveEye", "",
            "_Automatisch erzeugt von `werkzeuge/landkarte.py` bei jedem Bau (`python3 werkzeuge/bauen.py`) – nicht von Hand ändern._", "",
            "Bearbeitet wird in `quelle/` (nie die gebaute Datei `webcam_bewegung_X_Y_Z.py`). Alle Teile sind zusammen *ein* "
            "Programm (gemeinsame Namen, keine Importe). Suchen: `grep -n \"def name\" quelle/*.py`. Regeln: `CLAUDE.md` "
            "(Pi-Claude: `CLAUDE_PI.md`), Teile-Liste mit Kurztext: `quelle/LIESMICH.md`.", ""]
    return "\n".join(kopf) + "\n" + quelle_teil() + "\n" + TRENNER + "\n\n" + uebersicht()


def _teile_von(text):
    i = text.find(TRENNER)
    return (text, "") if i < 0 else (text[:i], text[i:])


def schreiben(nur_pruefen=False, still=False):
    """(ok, text) - nur_pruefen: compare only; the part quelle/ must match, the overview only warns"""
    neu = erzeugen()
    p = os.path.join(REPO, DATEI)
    try:
        alt = _lesen(p)
    except OSError:
        alt = None
    if nur_pruefen:
        if alt is None:
            return False, "FEHLT: %s – python3 werkzeuge/bauen.py (oder werkzeuge/landkarte.py) laufen lassen" % DATEI
        a1, a2 = _teile_von(alt)
        n1, n2 = _teile_von(neu)
        if a1 != n1:
            return False, "UNTERSCHIED: %s passt nicht zu quelle/ – python3 werkzeuge/bauen.py laufen lassen und LANDKARTE.md mitcommitten" % DATEI
        if a2 != n2:
            return True, "Hinweis: %s – die Kurzübersicht (games/, werkzeuge/, simulator3d/) ist veraltet; beim nächsten Bau neu" % DATEI
        return True, "ok: %s aktuell" % DATEI
    if alt != neu:
        with open(p, "w", encoding="utf-8", newline="") as f:
            f.write(neu)
        return True, "Landkarte: %s neu geschrieben (%d KB)" % (DATEI, len(neu.encode()) // 1024)
    return True, "Landkarte: %s unverändert" % DATEI


def main():
    pr = "--pruefen" in sys.argv[1:]
    ok_, msg = schreiben(nur_pruefen=pr)
    print(msg)
    return 0 if ok_ else 1


if __name__ == "__main__":
    sys.exit(main())
