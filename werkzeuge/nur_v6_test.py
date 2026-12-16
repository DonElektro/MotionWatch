#!/usr/bin/env python3
"""Schutz «nur noch Gehäuse v6» (Besitzer 08./09.12.2026, ohne Browser): in den SICHTBAREN Texten der Werkstatt für v6 steht kein
Gehäuse 5.x mehr (v5, v5.2, 5.3, 5.4 …).

    python3 werkzeuge/nur_v6_test.py [--datei webcam_bewegung_X_Y_Z.py]

Geprüft (alle 5 Sprachen de / en / fr / it / rm):
  A) MoveEye «Bauen» (/build) mit v6, aus der gebauten Datei: Einkauf aller Pakete (geh6_pakete: Gruppen-Namen, Teile, Händler-Nr.,
     Alternativen, Paket-Texte), v6-Daten (Hinweis, Masse, Nachmessen, Elektronik-Hinweis, Teile + «liegt», Montage, Druck-Hinweis,
     Einkauf-Hinweis), Fixfertig-Leiste (ui_gemeinsam «fertig»), die gemeinsamen Reiter Sicherheit, Verkabeln (Knoten, Pins,
     «unklar»), Software, Inbetriebnahme, Fehlersuche (Katalog), Wartung (ohne «nicht_v6»), Werkzeug; die Seite blendet bei v6 die
     Varianten-Fähnchen (⚑ v5.2 …) und «nicht_v6»-Zeilen aus (JS), die Einkaufsliste ist nach Gruppen geordnet (jede Gruppe ein
     Block, «Kopf» direkt nach «Rechner»).
  B) Bausatz (werkzeuge/bausatz.py): Bauanleitung (HTML der PDF, ohne Bilder), LIESMICH.txt und Bestelllisten (CSV) je Paket.
Erlaubt: Spannungen «5,1 V» / «5.1 V». Die Daten 5.4 bleiben im Repository (nur nicht angezeigt).
"""
import argparse
import glob
import html
import io
import json
import os
import re
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
LANGS = ("de", "en", "fr", "it", "rm")
# eine Gehäuse-Version 5.x: «v5», «v5.2», «v5-3», «5.1» … «5.4» (auch «5.4.1»), nicht «5,1 V» / «5.1 V», nicht «M2.5» / «12.5.3»
V5 = re.compile(r"(?<![A-Za-z0-9])v ?5(?![0-9])|(?<![\d.,])5[.,][1-4](?:\.\d+)?(?![\d,]|[\s-]?V\b|\.\d)")


def neueste_datei():
    c = sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")), key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])
    return c[-1]


def texte(v, L):
    """alle Texte eines Werts in Sprache L (Dicts mit Sprachen -> L, sonst alles rekursiv)"""
    if isinstance(v, dict) and set(v) >= set(LANGS):
        return [str(v.get(L) or "")]
    if isinstance(v, dict):
        return [t for k, x in v.items() if not str(k).startswith("_") for t in texte(x, L)]
    if isinstance(v, list):
        return [t for x in v for t in texte(x, L)]
    return [v] if isinstance(v, str) else []


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste_datei())
    fehler = []

    def ok(c, what):
        print(("  ✓ " if c else "  ✗ ") + what, flush=True)
        if not c:
            fehler.append(what)
        return c

    def sauber(name, liste):
        # 5.1.0: the number of the PROGRAM («Stand MoveEye 5.1.0», «…_Druck_5.1.0») is no case 5.x
        prog = lambda t: re.sub(r"(MoveEye |MoveEye_Bauanleitung_|_Druck_)\d+\.\d+\.\d+", r"\1X.Y.Z", t)
        hits = sorted({t.strip()[:160] for t in liste if isinstance(t, str) and V5.search(prog(t))})
        ok(not hits, "%s: kein Gehäuse 5.x (%d Texte)%s" % (name, len(liste), "".join("\n      » " + h for h in hits[:8])))

    # Selbstprüfung des Musters
    for t_, soll in (("Variante v5.2 (Weitwinkel)", True), ("Gehäuse 5.4", True), ("wie v5", True), ("v5-3/x.3mf", True), ("case 5.3 / 5.4", True),
                     ("5,1-V-Ausgang", False), ("5.1 V output", False), ("M2.5", False), ("12.5.3", False), ("Ø 5,5 / 2,1", False), ("1/4\"-20", False),
                     ("Gehäuse v6", False), ("0,5 mm", False)):
        if bool(V5.search(t_)) != soll:
            fehler.append("Muster: %r" % t_)
    print("Nur Gehäuse v6 sichtbar · " + os.path.basename(datei), flush=True)
    home = tempfile.mkdtemp(prefix="mw_nurv6_")
    os.environ["MOTIONWATCH_HOME"] = home
    ns = {"__name__": "mw_nurv6_test", "__file__": datei}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    GB, D6, UIG = ns["GEH_BAU"], ns["GEH6_BETA"], ns["UI_GEMEINSAM"]
    ok(ns["geh6_nur"](), "bau.json: nur v6 angeboten (gehaeuse_standard.aeltere.angeboten = false)")
    P = ns["geh6_pakete"]()
    ok(len(P) == 3, "drei Pakete (%s)" % ", ".join(p["id"] for p in P))
    G = dict(GB.get("bom_gruppen") or {})
    gi = list(G)
    for p in P:
        for teil in ("zeilen", "extras"):
            gs = [b["gruppe"] for b in p[teil]]
            blk = [g for i, g in enumerate(gs) if i == 0 or gs[i - 1] != g]
            ok(len(blk) == len(set(blk)) and all(g in G for g in gs) and blk == sorted(blk, key=gi.index),
               "Einkauf %s/%s: jede Gruppe ein Block, in der Reihenfolge von bom_gruppen (%s)" % (p["id"], teil, " · ".join(blk)))
        z = [b["gruppe"] for b in p["zeilen"]]
        ok(z[:1] == ["rechner"] and "kopf" in z and z[z.index("kopf") - 1] == "rechner",
           "Einkauf %s: «Kopf» beginnt direkt nach «Rechner»" % p["id"])
        kopf = {b["id"] for b in p["zeilen"] if b["gruppe"] == "kopf"}
        ok({"cam", "camcable", "therm", "servo"} <= kopf, "Einkauf %s: Kopfkamera, Kabel 500 mm, Thermal-90 und Servos im Abschnitt Kopf" % p["id"])
        rech = [b["id"] for b in p["zeilen"] if b["gruppe"] == "rechner"]
        ok(rech[-1:] == ["sd"] or "sd" in rech and not ({"cam", "therm", "camwide"} & set(rech)), "Einkauf %s: «Rechner» ohne Kameras (%s)" % (p["id"], ", ".join(rech)))
    for L in LANGS:
        vis = []
        for p in P:
            vis += texte(p.get("name"), L) + texte(p.get("text"), L)
            for b in p["zeilen"] + p["extras"]:
                vis += texte(G.get(b["gruppe"]), L) + texte(b.get("name"), L) + texte(b.get("alt"), L) + [str(b.get("nr") or "")]
        sauber("Einkauf (%s)" % L, vis)
        v6 = []
        for k in ("titel", "hinweis", "masse", "nachmessen", "ersetzt_nicht", "druck_hinweis", "einkauf_hinweis", "modell_namen", "pakete_text"):
            v6 += texte(D6.get(k), L)
        for t_ in D6.get("teile") or []:
            v6 += texte(t_.get("name"), L) + texte(t_.get("liegt"), L) + [str(t_.get("material") or "")]
        for s_ in D6.get("schritte") or []:
            v6 += texte(s_.get("titel"), L) + texte(s_.get("text"), L)
        sauber("v6: Übersicht, Teile, Drucken, Montage, Hinweise (%s)" % L, v6)
        fx = UIG.get("fertig") or {}
        sauber("Fixfertig-Leiste (%s)" % L, texte((fx.get("texts") or {}).get(L), L) + [t for p in fx.get("pakete") or []
                                                                                        for t in texte(p.get("names"), L) + texte(p.get("desc"), L)])
        V = GB.get("verkabelung") or {}
        sichtbar = (None, "", "v52", "v53", "ups", "netz")       # wie 639w ok() bei Variante v5.3 (Unterbau der v6-Ansicht)
        gem = []
        for k in ("sicherheit", "software", "inbetriebnahme", "werkzeug"):
            gem += texte([x for x in GB.get(k) or [] if not isinstance(x, dict) or x.get("wenn") in sichtbar], L)
        gem += texte([w for w in GB.get("wartung") or [] if w.get("wenn") in sichtbar and not w.get("nicht_v6")], L)
        gem += texte([n.get("name") for n in (V.get("knoten") or {}).values() if n.get("wenn") in sichtbar], L)
        gem += texte([{"p": v.get("pins"), "u": v.get("unklar")} for v in V.get("verbindungen") or [] if v.get("wenn") in sichtbar], L)
        K = {e["id"]: e for e in (ns.get("FEHLER_KATALOG") or {}).get("fehler") or []}
        for i in GB.get("fehlersuche") or []:
            e = K.get(i) or {}
            gem += texte(e.get("titel"), L) + texte(e.get("text"), L)
        sauber("Reiter Sicherheit, Verkabeln, Software, Inbetriebnahme, Fehlersuche, Wartung, Werkzeug (%s)" % L, gem)
    js = ns["GEH_PAGE"] if "tags(o)" in ns.get("GEH_PAGE", "") else ns["geh_page"]()
    ok('if (o.wenn && !BV.v6)' in js, "Seite: Varianten-Fähnchen (⚑ v5.2 …) bei v6 ausgeblendet")
    ok("!(BV.v6 && w.nicht_v6)" in js, "Seite: Wartung ohne «nicht_v6» bei v6")
    ok(any(w.get("nicht_v6") for w in GB.get("wartung") or []) and len(GB.get("wartung") or []) > 5, "5.4-Daten bleiben (nur ausgeblendet)")
    # B) Bausatz
    sys.path.insert(0, HIER)
    import bausatz
    B, K, _M, ver = bausatz.lade()
    ok(bausatz.v6_nur(B), "Bausatz: nur v6")
    for L in LANGS:
        h = bausatz.anleitung_html(B, K, ver, {}, L, True, "webcam_bewegung_x.py", "moveeye_daten_x.zip")
        h = re.sub(r"<style.*?</style>|<svg.*?</svg>", " ", h, flags=re.S)
        txt = html.unescape(re.sub(r"<[^>]+>", "\n", h))
        sauber("Bausatz: Bauanleitung (%s)" % L, [x for x in txt.split("\n") if x.strip()])
        for p in (B.get("pakete") or {}).get("liste") or []:
            c, _s = bausatz.csv_paket(B, p, L, ver, bausatz.lade_v6(B)[0])
            sauber("Bausatz: Bestellliste %s (%s)" % (p["id"], L), c.splitlines())
    sauber("Bausatz: LIESMICH.txt", bausatz.liesmich(ver, list(LANGS), True, B).splitlines())
    print("\n%s: %d Fehler" % ("NICHT OK" if fehler else "OK", len(fehler)))
    for f in fehler:
        print("  - " + f.split("\n")[0])
    os._exit(1 if fehler else 0)


if __name__ == "__main__":
    main()
