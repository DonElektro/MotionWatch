#!/usr/bin/env python3
"""Erkennungstest – Kennzahlen und kurzer Bericht aus results.jsonl.
  python3 werkzeuge/erkennungstest/bericht.py ERGEBNIS/results.jsonl                    # Bericht (Markdown) auf stdout
  python3 werkzeuge/erkennungstest/bericht.py NEU/results.jsonl --vergleich ALT/results.jsonl   # mit Vergleich (nur gleiche Fälle)
  python3 werkzeuge/erkennungstest/bericht.py NEU/results.jsonl --json                  # nur die Kennzahlen als JSON
  python3 werkzeuge/erkennungstest/bericht.py --varianten standard=A/results.jsonl bestaetigung2=B/results.jsonl
                                                       # Varianten nebeneinander (nur gleiche Fälle): Erkennung, Pushes pro Stunde
Hauptzahlen: Personen erkannt (gehen / kriechen / Kind), Tier oder Auto als Person, falsche Pushes (Person, Wärme, Voralarm
ohne Person) pro Stunde, Bilder pro Sekunde."""
import argparse
import json
import math
import os
import statistics
from collections import OrderedDict

PERSON = ("gehen", "kriechen", "kind", "einbruch", "veloklau")      # einbruch / veloklau: Plan «real» (faelle.REAL)
ALARM = ("person", "warm", "prealarm")
EVN = OrderedDict([("gehen", "Person geht"), ("kriechen", "kriecht (dunkel)"), ("kind", "Kind"), ("tier", "Tier"),
                   ("fahrzeug", "Auto"), ("leer", "Leerlauf 45 s"), ("einbruch", "Dieb ums Zelt"), ("veloklau", "Velo-Diebstahl")])


def lesen(pfad):
    out = []
    if os.path.exists(pfad):
        for ln in open(pfad, encoding="utf-8"):
            ln = ln.strip()
            if ln:
                try:
                    out.append(json.loads(ln))
                except ValueError:
                    pass
    return out


def faelle(R):
    return [r for r in R if r.get("event") != "blindmap"]


def _q(a, n):
    return {"ja": a, "von": n, "prozent": round(100.0 * a / n) if n else None}


def alarm_pushes(r):
    return [p for p in r.get("pushes", []) if p and p[0] in ALARM]


def kennzahlen(R):
    C = faelle(R)
    pers = [r for r in C if r.get("event") in PERSON]
    leer = [r for r in C if r.get("event") == "leer"]
    ta = [r for r in C if r.get("event") in ("tier", "fahrzeug")]
    ohne = leer + ta
    sek = sum(float(r.get("secs") or 0) for r in ohne) or 1.0
    fp = sum(len(alarm_pushes(r)) for r in ohne)
    td = [r["t_detect"] for r in pers if r.get("detected") and r.get("t_detect") is not None]
    fps = [float(r.get("fps") or 0) for r in C if r.get("fps")]
    k = OrderedDict()
    k["faelle"] = len(C)
    k["personen"] = _q(sum(1 for r in pers if r.get("detected")), len(pers))
    for e in PERSON:
        x = [r for r in pers if r["event"] == e]
        k[e] = _q(sum(1 for r in x if r.get("detected")), len(x))
    real = [r for r in pers if r.get("event") in ("einbruch", "veloklau")]
    k["vor_griff"] = _q(sum(1 for r in real if r.get("vor_griff")), len(real))
    k["personen_oder_push"] = _q(sum(1 for r in pers if r.get("detected") or alarm_pushes(r)), len(pers))
    k["reaktion_median_s"] = round(statistics.median(td), 1) if td else None
    for e in ("tier", "fahrzeug"):
        x = [r for r in C if r.get("event") == e]
        k[e + "_erkannt"] = _q(sum(1 for r in x if r.get("detected")), len(x))
    k["tier_auto_als_person"] = _q(sum(1 for r in ta if r.get("false_person")), len(ta))
    k["leerlauf_person"] = sum(int(r.get("false_person_eps") or 0) for r in leer)
    k["leerlauf_pushes"] = sum(int(r.get("false_pushes") or 0) for r in leer)
    k["falsche_pushes"] = fp
    k["falsche_pushes_pro_h"] = round(fp * 3600.0 / sek, 1)
    k["minuten_ohne_person"] = round(sek / 60.0, 1)
    sek_alle = sum(float(r.get("secs") or 0) for r in C) or 1.0          # alle Alarm-Pushes (auch die richtigen) pro Stunde
    k["pushes_alle"] = sum(len(alarm_pushes(r)) for r in C)
    k["pushes_pro_h"] = round(k["pushes_alle"] * 3600.0 / sek_alle, 1)
    k["fps_mittel"] = round(sum(fps) / len(fps), 1) if fps else None
    k["fps_min"] = round(min(fps), 1) if fps else None
    k["feste_fehl_person"] = sorted({"%s/%s" % (r.get("place"), r.get("cond")) for r in C if r.get("static_person_boxes")})
    k["nach_bedingung"] = OrderedDict()
    for c in sorted({r.get("cond") for r in pers}, key=str):
        x = [r for r in pers if r.get("cond") == c]
        k["nach_bedingung"][c] = _q(sum(1 for r in x if r.get("detected")), len(x))
    k["nach_ort"] = OrderedDict()
    for p in sorted({r.get("place") for r in pers}, key=str):
        x = [r for r in pers if r.get("place") == p]
        k["nach_ort"][p] = _q(sum(1 for r in x if r.get("detected")), len(x))
    return k


def pct(q):
    return "%d/%d (%d %%)" % (q["ja"], q["von"], q["prozent"]) if q.get("von") else "–"


def kurz(r):
    if r is None:
        return "·"
    if r.get("event") == "leer":
        n, p = int(r.get("false_person_eps") or 0), int(r.get("false_pushes") or 0)
        return "ruhig" if n == 0 and p == 0 else "%d× Person%s" % (n, ", %d Push" % p if p else "")
    if r.get("detected"):
        t = r.get("t_detect")
        s = "✔ %s" % ("%.0f s" % t if t is not None else "")
        if r.get("event") in ("tier", "fahrzeug") and r.get("false_person"):
            s += " ⚠ Person"
        return s
    if r.get("event") in ("tier", "fahrzeug") and r.get("false_person"):
        return "✘ ⚠ Person"
    return "✘ " + (r.get("as") or "–")


def punkte(r):
    """höher = besser (für den Vergleich Fall für Fall)"""
    if r.get("event") == "leer":
        return -(int(r.get("false_person_eps") or 0) + 3 * int(r.get("false_pushes") or 0))
    if r.get("event") in ("tier", "fahrzeug"):
        return (1 if r.get("detected") else 0) - (2 if r.get("false_person") else 0) - (2 if alarm_pushes(r) else 0)
    return 1 if r.get("detected") else 0


def verpasst_art(r):
    """woran eine verpasste Person hängen blieb: nur_bewegung | nichts | waerme | tier_fahrzeug (Etikett der KI)"""
    x = r.get("as") or "–"
    return {"nur Bewegung": "nur_bewegung", "–": "nichts", "Wärme": "waerme"}.get(x, "tier_fahrzeug")


def ki_paare(R):
    """Plan «kivergleich»: {Schlüssel ohne @alt / @neu: {"alt": r, "neu": r}}, nur vollständige Paare mit dem richtigen Modell"""
    P = {}
    for r in faelle(R):
        if r.get("ki") and r.get("ki_ok", True):
            P.setdefault(r["key"].split("@")[0], {})[r["ki"]] = r
    return {k: v for k, v in P.items() if len(v) == 2}


def vorzeichentest(a, b):
    """zweiseitig, exakt: wie leicht käme ein Unterschied a : b allein durch Zufall zustande (1 = kein Hinweis auf einen Unterschied)"""
    n = a + b
    return min(1.0, 2.0 * sum(math.comb(n, i) for i in range(min(a, b) + 1)) / 2.0 ** n) if n else 1.0


def ki_zeilen(R):
    """die Paare in Zahlen: nur mit einem der beiden Modelle erkannt bzw. falsch als Person gemeldet"""
    P = list(ki_paare(R).values())
    pers = [p for p in P if p["alt"].get("event") in PERSON]
    ta = [p for p in P if p["alt"].get("event") in ("tier", "fahrzeug")]
    out = []
    for name, x, feld in (("personen_erkannt", pers, "detected"), ("tier_fahrzeug_als_person", ta, "false_person")):
        n = lambda a, b: sum(1 for p in x if bool(p["alt"].get(feld)) == a and bool(p["neu"].get(feld)) == b)     # noqa: E731
        out.append("SUMME|paare|%s -> paare %d beide %d nur_alt %d nur_neu %d keines %d zufall_p %.3f" % (
            name, len(x), n(True, True), n(True, False), n(False, True), n(False, False), vorzeichentest(n(True, False), n(False, True))))
    falsch = [r["key"] for r in faelle(R) if r.get("ki") and not r.get("ki_ok", True)]
    out.append("SUMME|paare|falsches_modell -> %d %s" % (len(falsch), " ".join(falsch[:5])))
    return out


def protokoll(R, meta=None):
    """wie _protokoll; beim KI-Vergleich je Modell ein Block («SUMME|alt|…», «SUMME|neu|…», nur vollständige Paare) und die Paare"""
    if not any(r.get("ki") for r in R):
        return _protokoll(R, meta) + absturz_zeilen(meta)
    P = ki_paare(R)
    out = ["", "ZUSAMMENFASSUNG (KI-Vergleich alt gegen neu)"]
    for ki in ("alt", "neu"):
        x = [p[ki] for p in P.values()]
        out += [z.replace("SUMME|", "SUMME|%s|" % ki, 1) for z in _protokoll(x, meta)[2:]]
        ms = [(r.get("extra") or {}).get("ai_ms") for r in x if (r.get("extra") or {}).get("ai_ms")]
        out.append("SUMME|%s|ki_ms -> mittel %s" % (ki, round(sum(ms) / len(ms)) if ms else "–"))
    if (meta or {}).get("paare_soll"):
        out.append("SUMME|paare|vollstaendig -> %d/%d" % (len(P), meta["paare_soll"]))
    return out + ki_zeilen(R) + absturz_zeilen(meta)


def absturz_zeilen(meta):
    """Neustarts während des Laufs: welches Programm, bei welchem Fall, mit welchem KI-Modell"""
    ab = (meta or {}).get("abstuerze") or []
    out = ["SUMME|speicher -> " + meta["speicher"]] if (meta or {}).get("speicher") else []
    if ab:
        out.append("SUMME|abstuerze -> %d (Simulator %d MoveEye %d; Modell alt %d neu %d)" % (
            len(ab), sum(1 for x in ab if "Simulator" in x.get("programme", [])), sum(1 for x in ab if "MoveEye" in x.get("programme", [])),
            sum(1 for x in ab if x.get("ki") == "alt"), sum(1 for x in ab if x.get("ki") == "neu")))
        out += ["SUMME|absturz|%d -> %s %s bei %s" % (i + 1, x.get("t"), "; ".join(x.get("was") or [])[:200], x.get("fall")) for i, x in enumerate(ab[:8])]
    return out


def _protokoll(R, meta=None):
    """Zusammenfassung fürs Job-Protokoll (erkennungstest.py druckt sie am Schluss; das Artefakt ist nicht überall lesbar).
    Eine Zeile pro Zahl, maschinenlesbar wie die Fall-Zeilen «ORT|BEDINGUNG|FALL -> …»: «SUMME|was[|wert] -> …»."""
    meta = meta or {}
    C = faelle(R)
    k = kennzahlen(C)
    pers = [r for r in C if r.get("event") in PERSON]
    leer = [r for r in C if r.get("event") == "leer"]

    def q(x, ja):
        n, a = len(x), sum(1 for r in x if ja(r))
        return "%d/%d (%d %%)" % (a, n, round(100.0 * a / n)) if n else "0/0"
    out = ["SUMME|lauf -> " + " · ".join("%s %s" % (n, meta[key]) for key, n in (
        ("plan", "Plan"), ("moveeye", "MoveEye"), ("simulator", "Sim"), ("laeufe", "Läufe"), ("variante", "Variante"),
        ("dauer_min", "Minuten")) if meta.get(key) not in (None, "")) + " · Fälle %d" % len(C)]
    out.append("SUMME|personen -> " + q(pers, lambda r: r.get("detected")))
    for e in PERSON:
        x = [r for r in pers if r.get("event") == e]
        if x:
            out.append("SUMME|fall|%s -> %s" % (e, q(x, lambda r: r.get("detected"))))
    for name, feld in (("bedingung", "cond"), ("ort", "place")):
        for w in sorted({str(r.get(feld)) for r in pers}):
            out.append("SUMME|%s|%s -> %s" % (name, w, q([r for r in pers if str(r.get(feld)) == w], lambda r: r.get("detected"))))
    for e, name in (("tier", "tier_als_person"), ("fahrzeug", "fahrzeug_als_person")):
        out.append("SUMME|%s -> %s" % (name, q([r for r in C if r.get("event") == e], lambda r: r.get("false_person"))))
    out.append("SUMME|leerlauf -> faelle %d personen %d pushes %d" % (len(leer), k["leerlauf_person"], k["leerlauf_pushes"]))
    out.append("SUMME|falsche_pushes -> %d (%s/h in %s Min. ohne Person)" % (k["falsche_pushes"], k["falsche_pushes_pro_h"],
                                                                          k["minuten_ohne_person"]))
    vp = [verpasst_art(r) for r in pers if not r.get("detected")]
    out.append("SUMME|verpasst -> %d: " % len(vp) + " ".join("%s %d" % (a, vp.count(a)) for a in (
        "nur_bewegung", "nichts", "tier_fahrzeug", "waerme")))
    # Wind-Regel (strict «wind», Teil 411) während eines Personen-Falls an: bei test3 an den alten Orten oft, bei test3ruhig 0
    out.append("SUMME|wind_regel -> personen_faelle_mit_wind_regel " + q(pers, lambda r: (r.get("extra") or {}).get("strict_wind")))
    ru = [r for r in C if "ruhe_s" in r]
    if ru:
        out.append("SUMME|wind_ruhe -> faelle %d gewartet_s %d laengste_s %d nicht_ruhig %d" % (
            len(ru), sum(int(r.get("ruhe_s") or 0) for r in ru), max(int(r.get("ruhe_s") or 0) for r in ru),
            sum(1 for r in ru if not r.get("wind_ruhig"))))
    out.append("SUMME|bilder_pro_s -> mittel %s kleinster %s" % (k["fps_mittel"], k["fps_min"]))
    ueb = meta.get("uebersprungen") or []
    if ueb or meta.get("fehler"):
        out.append("SUMME|achtung -> uebersprungen %d%s" % (len(ueb), (" fehler " + str(meta["fehler"])[:200]) if meta.get("fehler") else ""))
    return ["", "ZUSAMMENFASSUNG (Erkennungstest)"] + out


ZEILEN = [("personen", "**Personen erkannt**"), ("gehen", "· Person geht"), ("kriechen", "· kriecht (dunkle Kleidung)"),
          ("kind", "· Kind"), ("einbruch", "· Dieb schleicht ums Zelt (nachts)"), ("veloklau", "· Velo-Diebstahl"),
          ("vor_griff", "Echte Situationen: Person VOR dem Griff"), ("personen_oder_push", "Personen: Rahmen oder Personen-Push"), ("tier_erkannt", "Tier als Tier"),
          ("fahrzeug_erkannt", "Auto als Fahrzeug"), ("tier_auto_als_person", "**Tier / Auto als Person**")]


def tabelle(k, alt=None):
    kopf = "| Kennzahl | Wert |" if alt is None else "| Kennzahl | vorher | jetzt |"
    out = [kopf, "|---|---|" if alt is None else "|---|---|---|"]

    def zeile(name, a, b):
        out.append("| %s | %s |" % (name, b) if alt is None else "| %s | %s | %s |" % (name, a, b))
    for key, name in ZEILEN:
        zeile(name, pct(alt[key]) if alt else "", pct(k[key]))
    zeile("**Falsche Pushes** (ohne Person)", "%s (%s/h)" % (alt["falsche_pushes"], alt["falsche_pushes_pro_h"]) if alt else "",
          "%s (%s/h, in %s Min.)" % (k["falsche_pushes"], k["falsche_pushes_pro_h"], k["minuten_ohne_person"]))
    zeile("Leerlauf: «Person» / Pushes", "%s / %s" % (alt["leerlauf_person"], alt["leerlauf_pushes"]) if alt else "",
          "%s / %s" % (k["leerlauf_person"], k["leerlauf_pushes"]))
    zeile("Reaktion (Median)", "%s s" % alt["reaktion_median_s"] if alt else "", "%s s" % k["reaktion_median_s"])
    zeile("Bilder/s MoveEye (Mittel, kleinster)", "%s, %s" % (alt["fps_mittel"], alt["fps_min"]) if alt else "",
          "%s, %s" % (k["fps_mittel"], k["fps_min"]))
    return "\n".join(out)


def markdown(R, meta=None, alt=None):
    meta = meta or {}
    C = faelle(R)
    out = ["# Erkennungstest" + (" · Plan «%s»" % meta["plan"] if meta.get("plan") else "")]
    info = []
    for key, name in (("moveeye", "MoveEye"), ("simulator", "Simulator"), ("stand", "Stand"), ("commit", "Commit"), ("variante", "Variante"),
                      ("laeufe", "Läufe pro Fall"), ("rechner", "Rechner"), ("dauer_min", "Dauer (Min.)")):
        if meta.get(key) not in (None, ""):
            info.append("%s: %s" % (name, str(meta[key])[:12] if key == "commit" else meta[key]))
    if info:
        out.append(" · ".join(info))
    if meta.get("hinweis"):
        out.append("\n> " + meta["hinweis"])
    if not C:
        out.append("\nKeine Fälle gemessen.")
        return "\n".join(out) + "\n"
    if alt is not None:
        ak = {r["key"] for r in faelle(alt)} & {r["key"] for r in C}
        Ra = [r for r in faelle(alt) if r["key"] in ak]
        Rn = [r for r in C if r["key"] in ak]
        out.append("\n## Vergleich (nur gleiche Fälle: %d)\n" % len(ak))
        out.append(tabelle(kennzahlen(Rn), kennzahlen(Ra)))
        A = {r["key"]: r for r in Ra}
        schlechter = ["- %s: %s → %s" % (r["key"], kurz(A[r["key"]]), kurz(r)) for r in Rn if punkte(r) < punkte(A[r["key"]])]
        besser = ["- %s: %s → %s" % (r["key"], kurz(A[r["key"]]), kurz(r)) for r in Rn if punkte(r) > punkte(A[r["key"]])]
        out.append("\n**Schlechter (%d):**\n%s\n\n**Besser (%d):**\n%s" % (len(schlechter), "\n".join(schlechter[:40]) or "- keine",
                                                                         len(besser), "\n".join(besser[:40]) or "- keine"))
    if any(r.get("ki") for r in C):
        P = ki_paare(C)
        out.append("\n" + varianten([(ki, [dict(p[ki], key=k_) for k_, p in P.items()]) for ki in ("alt", "neu")]))
        out.append("```\n" + "\n".join(ki_zeilen(C)) + "\n```\nUnten: beide Modelle zusammen.")
    k = kennzahlen(C)
    out.append("\n## Kennzahlen (%d Fälle)\n" % k["faelle"])
    out.append(tabelle(k))
    if k["nach_bedingung"]:
        out.append("\n**Personen nach Bedingung:** " + " · ".join("%s %s" % (c, pct(q)) for c, q in k["nach_bedingung"].items()))
        out.append("\n**Personen nach Ort:** " + " · ".join("%s %s" % (p, pct(q)) for p, q in k["nach_ort"].items()))
    if k["feste_fehl_person"]:
        out.append("\n**Feste «Person» im leeren Bild:** " + ", ".join(k["feste_fehl_person"]))
    verpasst = [r for r in C if r.get("event") in PERSON and not r.get("detected")]
    falsch = [r for r in C if (r.get("event") in ("tier", "fahrzeug") and (r.get("false_person") or alarm_pushes(r)))
              or (r.get("event") == "leer" and (r.get("false_pushes") or r.get("false_person_eps")))]
    out.append("\n## Verpasste Personen (%d)\n" % len(verpasst))
    out.append("\n".join("- %s (%s): %s" % (r["key"], r.get("info", ""), r.get("as") or "–") for r in verpasst[:60]) or "- keine")
    out.append("\n## Falsch gemeldet (%d)\n" % len(falsch))
    out.append("\n".join("- %s (%s): %s%s" % (r["key"], r.get("info", ""), kurz(r),
                                             "; " + "; ".join("%s nach %s s" % (p[0], p[1]) for p in alarm_pushes(r)) if alarm_pushes(r) else "")
                         for r in falsch[:60]) or "- keine")
    return "\n".join(out) + "\n"


VAR_ZEILEN = [("personen", "**Personen erkannt**", "q"), ("gehen", "· Person geht", "q"), ("kriechen", "· kriecht (dunkel)", "q"),
              ("kind", "· Kind", "q"), ("personen_oder_push", "Personen: Rahmen oder Personen-Push", "q"),
              ("pushes_pro_h", "**Pushes pro Stunde** (alle Alarm-Pushes)", "n"),
              ("falsche_pushes_pro_h", "**Falsche Pushes pro Stunde** (ohne Person)", "n"), ("falsche_pushes", "Falsche Pushes (Anzahl)", "n"),
              ("tier_auto_als_person", "Tier / Auto als Person", "q"), ("reaktion_median_s", "Reaktion (Median, s)", "n"),
              ("fps_mittel", "Bilder/s (Mittel)", "n")]


def varianten(reihen):
    """[(Name, results)] -> Markdown: die Kennzahlen der Varianten nebeneinander, nur die Fälle, die alle gemessen haben"""
    reihen = [(n, faelle(R)) for n, R in reihen]
    if not reihen:
        return "Keine Varianten.\n"
    gemeinsam = set.intersection(*[{r["key"] for r in R} for _n, R in reihen]) if all(R for _n, R in reihen) else set()
    ks = [(n, kennzahlen([r for r in R if r["key"] in gemeinsam])) for n, R in reihen]
    out = ["## Varianten nebeneinander (gleiche Fälle: %d)\n" % len(gemeinsam),
           "| Kennzahl | " + " | ".join(n for n, _k in ks) + " |", "|---|" + "---|" * len(ks)]
    for key, name, art in VAR_ZEILEN:
        werte = [(pct(k[key]) if art == "q" else ("–" if k.get(key) is None else str(k[key]))) for _n, k in ks]
        out.append("| %s | %s |" % (name, " | ".join(werte)))
    if len(ks) >= 2 and gemeinsam:
        a, b = ks[0][1], ks[1][1]
        dp = (b["personen"]["prozent"] or 0) - (a["personen"]["prozent"] or 0)
        out.append("\n%s gegen %s: Personen erkannt %+d Prozentpunkte, Pushes/h %s → %s, falsche Pushes/h %s → %s"
                   % (ks[1][0], ks[0][0], dp, a["pushes_pro_h"], b["pushes_pro_h"], a["falsche_pushes_pro_h"], b["falsche_pushes_pro_h"]))
    return "\n".join(out) + "\n"


def tiere_vergleich(reihen):
    """Flora Paket 4 B: [(Name, results)] -> Markdown: die Tier-Fälle (Pläne tier / nacht) je Variante - als Tier erkannt,
    fälschlich als Person, nach Tierart und nach Bedingung (alle Läufe zusammen, auch mehrere Pakete)"""
    def zeilen(R):
        return [r for r in faelle(R) if r.get("event") == "tier"]
    rs = [(n, zeilen(R)) for n, R in reihen]
    out = ["## Tiere: Grundformen gegen Modelle\n",
           "| | " + " | ".join("%s (%d Fälle)" % (n, len(x)) for n, x in rs) + " |", "|---|" + "---|" * len(rs)]

    def zelle(x):
        if not x:
            return "–"
        t = sum(1 for r in x if r.get("detected"))
        p = sum(1 for r in x if r.get("false_person"))
        return "%d %% Tier · %d %% Person (%d)" % (round(100.0 * t / len(x)), round(100.0 * p / len(x)), len(x))
    out.append("| **alle** | " + " | ".join(zelle(x) for _n, x in rs) + " |")
    arten = sorted({str(r.get("animal") or "?") for _n, x in rs for r in x})
    for art in arten:
        out.append("| %s | %s |" % (art, " | ".join(zelle([r for r in x if str(r.get("animal") or "?") == art]) for _n, x in rs)))
    for c in sorted({str(r.get("cond")) for _n, x in rs for r in x}):
        out.append("| Bedingung %s | %s |" % (c, " | ".join(zelle([r for r in x if str(r.get("cond")) == c]) for _n, x in rs)))
    fps = [(n, [float(r.get("fps") or 0) for r in x if r.get("fps")]) for n, x in rs]
    out.append("| Bilder/s MoveEye (Mittel) | " + " | ".join(("%.1f" % (sum(f) / len(f))) if f else "–" for _n, f in fps) + " |")
    out.append("\nTier = MoveEye meldet ein Tier (richtig); Person = MoveEye meldet fälschlich eine Person.")
    return "\n".join(out) + "\n"


def main():
    ap = argparse.ArgumentParser(description="Erkennungstest: Bericht aus results.jsonl")
    ap.add_argument("results", nargs="?", default="")
    ap.add_argument("--varianten", nargs="+", default=[], metavar="NAME=results.jsonl", help="Varianten nebeneinander")
    ap.add_argument("--vergleich", default="", help="ein älteres results.jsonl zum Vergleichen")
    ap.add_argument("--meta", default="", help="ergebnis.json (Angaben zum Lauf)")
    ap.add_argument("--json", action="store_true", help="nur die Kennzahlen als JSON")
    ap.add_argument("--protokoll", action="store_true", help="nur die Zusammenfassung «SUMME|…» wie am Schluss des Job-Protokolls")
    a = ap.parse_args()
    if a.varianten:
        reihen = []
        for x in a.varianten:
            n, _, f = x.partition("=")
            if not f:
                ap.error("--varianten: NAME=results.jsonl")
            reihen.append((n, lesen(f)))
        print(varianten(reihen), end="")
        return
    if not a.results:
        ap.error("results.jsonl fehlt")
    R = lesen(a.results)
    if a.json:
        print(json.dumps(kennzahlen(R), ensure_ascii=False, indent=1))
        return
    meta = {}
    if a.meta and os.path.exists(a.meta):
        meta = json.load(open(a.meta, encoding="utf-8")).get("lauf", {})
    if a.protokoll:
        print("\n".join(protokoll(R, meta)))
        return
    print(markdown(R, meta, lesen(a.vergleich) if a.vergleich else None), end="")


if __name__ == "__main__":
    main()
