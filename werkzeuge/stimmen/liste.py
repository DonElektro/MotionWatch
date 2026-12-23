#!/usr/bin/env python3
"""Liste aller gesprochenen Sätze der Kapitel 1–7 und ihre Stimme -> simulator3d/docs/stimmen/LISTE.md.
Quellen: kit_k*_daten.gd (Dialog «text»/«sag», Hinweise, Hilfe im Nebel, Fotos) und kit_*.gd (kit.sag im Code).
    python3 werkzeuge/stimmen/liste.py [--nur-zahlen | --pruefen]
Schlüssel = Dateiname wie in stimmen.py: sha1("wer|gezeigter Text")[:12]; je Rolle (Grossvater/Vater) ein eigener, wenn der Satz sich ändert."""
import collections
import glob
import hashlib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import sprechfassung  # noqa: E402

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
                w = re.search(r'"(%s)"(?: if .* else "(%s)")?(?:, *[\d.]+(?:, *"\w+")?)?\s*$' % (WER, WER), a)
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


MARKEN = (("I", "G"), ("II", "+"), ("III", "T"))               # kit_k3_daten.gd SEEBLOCK «marken»: die drei Zeichen


def fassungen(text):
    if text.count("%s") == 2:
        return [text % m for m in MARKEN]
    res = []
    for bezug, jahr, lia in (("Grossvater", "1974", "Enkelin"), ("Vater", "2000", "Tochter")):
        t = text.replace("{bezug}", bezug).replace("{jahr}", jahr).replace("{lia_bezug}", lia).replace("{jahr_kurz}", jahr[2:])
        if t not in res:
            res.append(t)
    return res


def schluessel(wer, t):
    return hashlib.sha1(("%s|%s" % (wer, t)).encode("utf-8")).hexdigest()[:12]


def stimmen_von(wer):
    """die Hauptfigur hat zwei Stimmen: die Rolle bestimmt das Geschlecht"""
    return ["figur_w", "figur_m"] if wer == "figur" else [wer]


def karte():
    j = json.load(open(os.path.join(R, "simulator3d", "klang", "stimmen", "stimmen.json"), encoding="utf-8"))
    return j["zeilen"], j.get("figuren", {}), j.get("muster", {})


def auftraege():
    """alles, was seit 23.12.2026 dazukommt (nicht in «zeilen», nicht Maggie): [{stimme, text, sprich, key, muster, kapitel, art}]"""
    alt = karte()[0]
    res = []
    for kap, art, wer, t in saetze():
        if wer == "maggie":
            continue                                           # sie bellt selbst (kit_abenteuer.gd sag), Beschreibungen bleiben stumm
        for f in fassungen(t):
            if f in alt and alt[f]["wer"] == wer:
                continue
            for st in stimmen_von(wer):
                res.append({"stimme": st, "text": f, "sprich": sprechfassung.sprich(f), "key": schluessel(st, f),
                            "muster": sprechfassung.muster(f), "kapitel": kap, "art": art})
    return res


def fehlend():
    _a, fig, mu = karte()
    return [a for a in auftraege() if not (any(m[:2] == a["muster"] for m in mu.get(a["stimme"], [])) if a["muster"] else a["text"] in fig.get(a["stimme"], {}))]


def behalten():
    """zu jeder Stimme die Import-Datei «keep» (Godot packt die Datei roh ein)"""
    d = os.path.join(R, "simulator3d", "klang", "stimmen")
    for f in os.listdir(d):
        if f.endswith(".ogg") and not os.path.exists(os.path.join(d, f + ".import")):
            open(os.path.join(d, f + ".import"), "w", encoding="utf-8").write('[remap]\n\nimporter="keep"\n')


def pruefen():
    """jeder Satz hat seine Stimme, jede genannte Datei ist da und keine zu viel (CI)"""
    alt, fig, mu = karte()
    d = os.path.join(R, "simulator3d", "klang", "stimmen")
    genannt = {v["datei"] for v in alt.values()} | {f for t in fig.values() for f in t.values()} | {m[2] for t in mu.values() for m in t}
    da = {f for f in os.listdir(d) if f.endswith(".ogg")}
    err = ["ohne Stimme (%s): %s" % (a["stimme"], a["text"]) for a in fehlend()]
    err += ["Datei fehlt: " + f for f in sorted(genannt - da)]
    for f in sorted(da - genannt):
        print("WARNUNG Datei nirgends genannt: " + f)
    soll = {(a["stimme"], a["text"]) for a in auftraege()}
    err += ["Satz gibt es nicht mehr (%s): %s" % (st, t) for st, z in fig.items() for t in z if (st, t) not in soll]
    err += ["klang/stimmen/%s ist leer oder kein Ogg" % f for f in sorted(genannt & da) if open(os.path.join(d, f), "rb").read(4) != b"OggS"]
    # ohne «.ogg.import» mit importer="keep" wandelt Godot die Datei beim Export um: FileAccess findet sie nicht, im Paket ist es
    # still (so gefunden 23.12.2026: 67 Sätze der Kapitel 6 und 7 waren in allen Paketen stumm, in der Entwicklung nicht)
    err += ["ohne %s.import mit importer=\"keep\": im Paket stumm" % f for f in sorted(da)
            if not (os.path.exists(os.path.join(d, f + ".import")) and 'importer="keep"' in open(os.path.join(d, f + ".import"), encoding="utf-8").read())]
    for e in err:
        print("FEHLER", e)
    print("Stimmen: %d Sätze, %d Dateien, %d Fehler" % (len(saetze()), len(da), len(err)))
    return 1 if err else 0


def main():
    if "--pruefen" in sys.argv:
        sys.exit(pruefen())
    alt = karte()[0]
    fehlt = {(a["stimme"], a["text"]) for a in fehlend()}
    z = collections.Counter()
    L = []
    for kap, art, wer, t in saetze():
        fs = fassungen(t)
        if wer == "maggie":
            stand = "bellt" if t.startswith("Wuff") else "bleibt stumm"
        elif all(f in alt and alt[f]["wer"] == wer for f in fs):
            continue                                           # (schon immer mit Stimme)
        else:
            stand = "fehlt" if any((st, f) in fehlt for f in fs for st in stimmen_von(wer)) else "ja"
        z[(wer, art == "Dialog")] += 1
        L.append((kap, wer, art, t, stand, [schluessel(st, f) for f in fs for st in stimmen_von(wer)] if wer != "maggie" else []))
    kopf = ["| Figur | Dialog | Hinweise, Fotos, Code | zusammen |", "|---|---|---|---|"]
    for w in ["figur", "blinki", "toni", "maggie", "lia", "erzaehler", "grossvater"]:
        kopf.append("| %s | %d | %d | %d |" % (w, z[(w, True)], z[(w, False)], z[(w, True)] + z[(w, False)]))
    kopf.append("| **alle** | %d | %d | %d |" % (sum(v for k, v in z.items() if k[1]), sum(v for k, v in z.items() if not k[1]), len(L)))
    print("\n".join(kopf))
    print("Sätze insgesamt: %d · davon hier: %d · noch ohne Stimme: %d Dateien" % (len(saetze()), len(L), len(fehlt)))
    if "--nur-zahlen" in sys.argv:
        return
    o = ["# Die Sätze der Kapitel 1–7, die seit 23.12.2026 eine Stimme bekommen", "",
         "Geschrieben von `werkzeuge/stimmen/liste.py` (nicht von Hand ändern; `--pruefen` im CI). «figur» = die Hauptfigur, sie hat zwei Stimmen",
         "(Enkelin / Tochter und Enkel / Sohn). «Dialog» = in den Szenen fest eingeplant; «Hinweis», «Foto», «Code» kommen nur in bestimmten",
         "Lagen. Schlüssel = Dateiname in `klang/stimmen/`.", ""] + kopf
    kap = None
    for x in L:
        if x[0] != kap:
            kap = x[0]
            o += ["", "## " + ("In allen Kapiteln (gemeinsamer Code)" if kap == "alle" else "Kapitel " + kap), "", "| Figur | Art | Text | Stimme | Schlüssel |", "|---|---|---|---|---|"]
        o.append("| %s | %s | %s | %s | %s |" % (x[1], x[2], x[3].replace("|", "\\|"), x[4], " · ".join("`%s`" % k for k in x[5])))
    p = os.path.join(R, "simulator3d", "docs", "stimmen", "LISTE.md")
    os.makedirs(os.path.dirname(p), exist_ok=True)
    open(p, "w", encoding="utf-8").write("\n".join(o) + "\n")


if __name__ == "__main__":
    main()
