#!/usr/bin/env python3
"""Liegen die Funktionsliste oder der Zeitstrahl zurück? Nur ein Hinweis vor der Veröffentlichung, hält nichts auf.

  python3 werkzeuge/aktuell_pruefen.py               # Hinweis (Rückgabe immer 0)
  python3 werkzeuge/aktuell_pruefen.py --selbsttest  # prüft das Skript selbst (Rückgabe 1 bei einem Fehler)

Besitzer 30.12.2026 (Freigabe moveeye-10): «Vor jeder Veröffentlichung meldet ein Skript, wenn Liste oder Zeitstrahl
hinterherhinken. Es hält nichts auf.» release.py ruft hinweis() bei --probe auf
(liest dort den gemeldeten Commit, nicht den ausgecheckten Stand).

Verglichen werden die beiden Merkzeilen
  # Stand Funktionsliste: MoveEye X.Y.Z · Sim X.Y.Z   (quelle/639zzzzeb_funktionsliste.py)
  # Stand Zeitstrahl: MoveEye X.Y.Z · Sim X.Y.Z       (quelle/584_info_rueckmeldung.py)
mit den Versionen mit neuen Funktionen (zweite oder erste Zahl; Fehlerkorrekturen zählen nicht):
  MoveEye aus der Änderungsliste (quelle/000_kopf_aenderungen.py), der Simulator aus simulator3d/version.json und
  simulator3d/inhalte/neu_punkte.json.
Nachgeführt heisst: Neues eintragen oder entscheiden, dass nichts dazugehört, und die Merkzeile auf die neue Nummer setzen.
"""
import json
import os
import re
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STELLEN = (("Funktionsliste", "quelle/639zzzzeb_funktionsliste.py"), ("Zeitstrahl", "quelle/584_info_rueckmeldung.py"))
STAND_RE = r"^\s*# Stand %s: MoveEye (\d+\.\d+\.\d+) · Sim (\d+\.\d+\.\d+)"
HOECHSTENS = 6                                                # lines per track, the rest as a number


def zahl(v):
    return tuple(int(x) for x in v.split("."))


def lesen(repo, name):
    with open(os.path.join(repo, *name.split("/")), encoding="utf-8") as f:
        return f.read()


def versionen_moveeye(lies):
    """{version: first line of the change list}"""
    return {m.group(1): m.group(2).strip() for m in
            re.finditer(r"^\s*\* (\d+\.\d+\.\d+): (.*)$", lies("quelle/000_kopf_aenderungen.py"), re.M)}


def versionen_sim(lies):
    """{version: names of what is new}"""
    out = {}
    for v, x in (json.loads(lies("simulator3d/inhalte/neu_punkte.json")).get("sim") or {}).items():
        if re.match(r"^\d+\.\d+\.\d+$", v):
            out[v] = " · ".join(p.get("name", {}).get("de", "") for p in x.get("punkte") or [])
    v = str(json.loads(lies("simulator3d/version.json")).get("version") or "")
    if re.match(r"^\d+\.\d+\.\d+$", v):
        out.setdefault(v, "")
    return out


def neuere(stand, versionen):
    """versions with new features after stand (newest first); a correction (third number) does not count"""
    return sorted((v for v in versionen if zahl(v)[:2] > zahl(stand)[:2]), key=zahl, reverse=True)


def hinweis(repo=REPO, lies=None):
    """lines for the screen; never raises, never stops anything. lies(name) -> text: another source than the folder repo
    (release.py --probe reads the reported commit from git)"""
    lies = lies or (lambda name: lesen(repo, name))
    out = []
    try:
        spuren = (("MoveEye", versionen_moveeye(lies)), ("Sim", versionen_sim(lies)))
        for name, datei in STELLEN:
            m = re.search(STAND_RE % name, lies(datei), re.M)
            if not m:
                out.append("Hinweis: %s – die Zeile «# Stand %s: …» fehlt in %s" % (name, name, datei))
                continue
            teile = []
            for i, (spur, vs) in enumerate(spuren):
                neu = neuere(m.group(i + 1), vs)
                teile += ["    %s %s: %s" % (spur, v, vs[v][:110] or "–") for v in neu[:HOECHSTENS]]
                if len(neu) > HOECHSTENS:
                    teile.append("    %s: und %d weitere" % (spur, len(neu) - HOECHSTENS))
            if teile:
                out.append("Hinweis: %s liegt zurück (Stand MoveEye %s · Sim %s). Neu seither:" % (name, m.group(1), m.group(2)))
                out += teile
            else:
                out.append("%s: auf dem neusten Stand" % name)
        if any(x.startswith("Hinweis") for x in out):
            out.append("  (Nachführen: Neues eintragen, dann die Merkzeile anpassen. Hält die Veröffentlichung nicht auf.)")
    except Exception as e:
        out.append("Hinweis: Funktionsliste und Zeitstrahl liessen sich nicht prüfen (%s: %s)" % (type(e).__name__, str(e)[:120]))
    return out


def selbsttest():
    import tempfile
    fehler = []

    def ok(bed, text):
        print(("  ok     " if bed else "  FEHLER ") + text)
        if not bed:
            fehler.append(text)

    def anlegen(d, liste, strahl, mw, sim, punkte):
        for name, text in ((STELLEN[0][1], "# Stand Funktionsliste: %s\n" % liste if liste else "nichts\n"),
                           (STELLEN[1][1], "X = [\n    # Stand Zeitstrahl: %s   (Merkzeile)\n]\n" % strahl),
                           ("quelle/000_kopf_aenderungen.py", "".join("  * %s: Neues in %s\n    zweite Zeile\n" % (v, v) for v in mw)),
                           ("simulator3d/version.json", json.dumps({"version": sim})),
                           ("simulator3d/inhalte/neu_punkte.json", json.dumps({"sim": {v: {"punkte": [{"name": {"de": n}}]} for v, n in punkte.items()}}))):
            p = os.path.join(d, *name.split("/"))
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write(text)

    with tempfile.TemporaryDirectory(prefix="mw_aktuell_") as d:
        st = "MoveEye 5.9.0 · Sim 3.9.0"
        anlegen(d, st, st, ("5.9.0", "5.8.0"), "3.9.0", {"3.9.0": "Alt"})
        h = hinweis(d)
        ok(len(h) == 2 and not any("Hinweis" in x for x in h), "alles nachgeführt: kein Hinweis %s" % h)
        anlegen(d, st, st, ("5.9.1", "5.9.0"), "3.9.2", {"3.9.0": "Alt"})
        ok(not any("Hinweis" in x for x in hinweis(d)), "Fehlerkorrektur zählt nicht")
        anlegen(d, st, "MoveEye 5.10.0 · Sim 3.10.0", ("5.10.0", "5.9.0"), "3.10.0", {"3.10.0": "Neues Ding"})
        h = "\n".join(hinweis(d))
        ok("Funktionsliste liegt zurück" in h and "MoveEye 5.10.0: Neues in 5.10.0" in h and "Sim 3.10.0: Neues Ding" in h, "Liste zurück: Versionen genannt (5.10 nach 5.9)")
        ok("Zeitstrahl: auf dem neusten Stand" in h, "Zeitstrahl für sich geprüft")
        anlegen(d, st, st, ["5.%d.0" % i for i in range(9, 30)], "3.9.0", {})
        ok("MoveEye: und %d weitere" % (20 - HOECHSTENS) in "\n".join(hinweis(d)), "viele Versionen: kurz gehalten")
        anlegen(d, "", st, ("5.9.0",), "3.9.0", {})
        ok("fehlt in" in hinweis(d)[0], "Merkzeile fehlt: gemeldet")
        ok(hinweis(lies=lambda name: lesen(d, name)) == hinweis(d), "andere Quelle (gemeldeter Commit): gleiches Ergebnis")
        os.remove(os.path.join(d, "simulator3d", "version.json"))
        ok("liessen sich nicht prüfen" in "\n".join(hinweis(d)), "Datei fehlt: Hinweis statt Abbruch")
    ok(all(re.search(STAND_RE % n, lesen(REPO, f), re.M) for n, f in STELLEN), "beide Merkzeilen stehen in quelle/")
    print("ALLES OK" if not fehler else "%d FEHLER" % len(fehler))
    return 1 if fehler else 0


if __name__ == "__main__":
    if "--selbsttest" in sys.argv[1:]:
        sys.exit(selbsttest())
    print("\n".join(hinweis()))
    sys.exit(0)
