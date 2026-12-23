#!/usr/bin/env python3
"""Liste aller gesprochenen Sätze der Kapitel 1–7 und welche davon noch stumm sind -> simulator3d/docs/stimmen/LISTE.md.
Quellen: kit_k*_daten.gd (Dialog «text»/«sag», Hinweise, Hilfe im Nebel, Fotos) und kit_*.gd (kit.sag im Code).
    python3 werkzeuge/stimmen/liste.py [--json datei] [--nur-zahlen]
Schlüssel = Dateiname wie in stimmen.py: sha1("wer|gezeigter Text")[:12]; je Rolle (Grossvater/Vater) ein eigener, wenn der Satz sich ändert."""
import collections
import glob
import hashlib
import json
import os
import re
import sys

R = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
S = os.path.join(R, "simulator3d", "scripts")
WER = "erzaehler|grossvater|lia|figur|blinki|toni|maggie"
Q = r'"((?:[^"\\]|\\.)*)"'
KAP_CODE = {"kit_kammer.gd": "5", "kit_schlucht.gd": "2", "kit_spaet.gd": "3–5"}


def saetze():
    """[(Kapitel, Art, wer, Text)] ohne Doppelte (gleiche Figur + gleicher Text)"""
    out = []
    for p in sorted(glob.glob(os.path.join(S, "kit_*.gd"))):
        n = os.path.basename(p)
        src = re.sub(r"(?m)^\s*#.*$", "", open(p, encoding="utf-8").read())
        m = re.match(r"kit_k(\d)", n)
        kap = m.group(1) if m else KAP_CODE.get(n, "alle")
        fund = []
        if n.endswith("_daten.gd"):
            fund += [(m.start(), "Dialog", m.group(1), m.group(2)) for m in re.finditer(r'"k": *"sag", *"wer": *"(%s)", *"text": *%s' % (WER, Q), src)]
            fund += [(m.start(), "Dialog", m.group(2), m.group(1)) for m in re.finditer(r'"sag": *%s, *"wer": *"(%s)"' % (Q, WER), src)]
            fund += [(m.start(), "Dialog", "erzaehler", m.group(1)) for m in re.finditer(r'"sag": *%s(?!, *"wer")' % Q, src)]
            fund += [(m.start(), "Hinweis", m.group(2), m.group(1)) for m in re.finditer(r'\[[\d.]+, *%s, *"(%s)"\]' % (Q, WER), src)]
            fund += [(m.start(), "Hinweis", m.group(2), m.group(1)) for m in re.finditer(r'": *\[%s, *"(%s)"\]' % (Q, WER), src)]
            for m in re.finditer(r"(?m)^\s*\[%s, *-?[\d.]+, *-?[\d.]+, *%s, *%s, *%s, " % (Q, Q, Q, Q), src[src.index("const FOTOS"):] if "const FOTOS" in src else ""):
                fund.append((src.index(m.group(0)), "Foto", "blinki", m.group(4)))
        else:
            for m in re.finditer(r"\bsag\(", src):
                i, tiefe, s = m.end(), 1, False
                while tiefe:                                    # bis zur passenden Klammer
                    c = src[i]
                    if c == '"' and src[i - 1] != "\\":
                        s = not s
                    elif not s:
                        tiefe += (c == "(") - (c == ")")
                    i += 1
                a = src[m.end():i - 1]
                w = re.search(r'"(%s)"(?: if .* else "(%s)")?\s*$' % (WER, WER), a)
                if not w:
                    continue
                txt = re.findall(Q, a[:w.start()])
                wer = [w.group(1), w.group(2) or w.group(1)]
                if w.group(2) and "i > 0" in a and "i == 0" in a:   # kit_k4: Text und Figur mit umgekehrter Bedingung
                    wer.reverse()
                for j, t in enumerate(t for t in txt if len(t) > 3 and t != "zeichen"):
                    fund.append((m.start(), "Code", wer[min(j, 1)], t))
            fund += [(m.start(), "Hinweis", "blinki", m.group(1)) for m in re.finditer(r'\[[\d.]+, *%s, *"blinki"\]' % Q, src)]
            fund += [(m.start(), "Code", "blinki", m.group(1)) for m in re.finditer(r'(?:_nass\(|\bstop = )%s' % Q, src) if m.group(1)]
        for _pos, art, wer, t in sorted(fund):
            out.append((kap, art, wer, t))
    gesehen, res = set(), []
    for z in out:
        if (z[2], z[3]) not in gesehen:
            gesehen.add((z[2], z[3]))
            res.append(z)
    return sorted(res, key=lambda z: z[0])                      # (stabil: Reihenfolge der Datei bleibt)


def fassungen(text):
    res = []
    for bezug, jahr, lia in (("Grossvater", "1974", "Enkelin"), ("Vater", "2000", "Tochter")):
        t = text.replace("{bezug}", bezug).replace("{jahr}", jahr).replace("{lia_bezug}", lia).replace("{jahr_kurz}", jahr[2:])
        if t not in res:
            res.append(t)
    return res


def schluessel(wer, t):
    return hashlib.sha1(("%s|%s" % (wer, t)).encode("utf-8")).hexdigest()[:12]


def stumm():
    karte = json.load(open(os.path.join(R, "simulator3d", "klang", "stimmen", "stimmen.json"), encoding="utf-8"))["zeilen"]
    res = []
    for kap, art, wer, t in saetze():
        f = [x for x in fassungen(t) if not (x in karte and karte[x]["wer"] == wer)]
        if f:
            res.append({"kapitel": kap, "art": art, "wer": wer, "text": t, "fassungen": f, "keys": [schluessel(wer, x) for x in f]})
    return res


def main():
    L = stumm()
    if "--json" in sys.argv:
        json.dump(L, open(sys.argv[sys.argv.index("--json") + 1], "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    z = collections.Counter((x["wer"], "Dialog" if x["art"] == "Dialog" else "Rest") for x in L)
    wer_l = ["figur", "blinki", "toni", "maggie", "lia", "erzaehler", "grossvater"]
    kopf = ["| Figur | Dialog | Hinweise, Fotos, Code | zusammen |", "|---|---|---|---|"]
    for w in wer_l:
        kopf.append("| %s | %d | %d | %d |" % (w, z[(w, "Dialog")], z[(w, "Rest")], z[(w, "Dialog")] + z[(w, "Rest")]))
    kopf.append("| **alle** | %d | %d | %d |" % (sum(v for k, v in z.items() if k[1] == "Dialog"), sum(v for k, v in z.items() if k[1] == "Rest"), len(L)))
    print("\n".join(kopf))
    print("Sätze insgesamt: %d · stumm: %d" % (len(saetze()), len(L)))
    if "--nur-zahlen" in sys.argv:
        return
    p = os.path.join(R, "simulator3d", "docs", "stimmen", "LISTE.md")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    o = ["# Stumme Sätze der Kapitel 1–7", "", "Geschrieben von `werkzeuge/stimmen/liste.py` (nicht von Hand ändern). «figur» = die Hauptfigur. «Dialog» = in den Szenen fest",
         "eingeplant; «Hinweis», «Foto», «Code» kommen nur in bestimmten Lagen. Schlüssel = Dateiname in `klang/stimmen/` (zwei, wenn der Satz",
         "je nach Rolle «Grossvater» oder «Vater» sagt).", ""] + kopf
    kap = None
    for x in L:
        if x["kapitel"] != kap:
            kap = x["kapitel"]
            o += ["", "## " + ("In allen Kapiteln (gemeinsamer Code)" if kap == "alle" else "Kapitel " + kap), "", "| Figur | Art | Text | Schlüssel |", "|---|---|---|---|"]
        o.append("| %s | %s | %s | %s |" % (x["wer"], x["art"], x["text"].replace("|", "\\|"), " · ".join("`%s`" % k for k in x["keys"])))
    open(p, "w", encoding="utf-8").write("\n".join(o) + "\n")


if __name__ == "__main__":
    main()
