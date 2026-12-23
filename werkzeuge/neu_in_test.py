#!/usr/bin/env python3
"""Test «Neu in …» nach einem Update (Teil 137 + 584, MoveEye 4.97.1, Besitzer 15.12.2026 19:04, Codewort).

Entscheid des Besitzers: «Nach einem Update erscheint das Fenster «Neu in …» seit einiger Zeit nicht mehr, obwohl «Nach Update zeigen,
was neu ist» (news_popup) an ist … EINE robuste gemeinsame Funktion für die Änderungsliste (für news_entries und info_numbers), Test:
nach Versionswechsel (news_seen_web = ältere Version) liefert news_state show=True mit Einträgen; Zähler > 0. Fenster (news_seen_tk)
mitprüfen.»
Ursache (nachgestellt mit 4.97.0): Teil 639we führt WP_PACKEN_PY mit zd_exec in den Globals aus; dessen eigener Docstring ersetzt das
Modul-__doc__ (die Änderungsliste) – news_entries() und info_numbers() fanden 0 Einträge.

  python3 werkzeuge/neu_in_test.py [--datei X.py]

Im Prozess (gebaute Datei mit Zusatz-ZIP):
  1. changes_doc() hat alle Versionen aus quelle/000 (auch wenn __doc__ überschrieben ist); news_entries() und info_numbers() > 0
  2. Web: news_seen_web = ältere Version -> show True mit Einträgen (neueste zuerst, die aktuelle dabei); gleiche Version -> nichts;
     news_popup aus -> show False
  3. Fenster: news_seen_tk gleich
Ab 5.27.0 (Besitzer 23.12.2026 15:24, Codewort: «Test wird rot, wenn einer grossen Neuerung der Link fehlt»):
  4. ui_gemeinsam.json «neu_punkte» / «moveeye»: jede X.Y.0 ab 5.26.0 in der Änderungsliste hat grosse Neuerungen mit Link oder ausdrücklich
     «keine» mit Grund; jedes Ziel gibt es (Seite, Abschnitt, Einstellung), alle Texte in 5 Sprachen. Gegenprobe mit kaputten Einträgen.
     (Wo man wirklich landet, prüft neu_fenster_test.py im Browser.)
  5. ✓ pro Zeile, letzte Zeile = erledigt, gemeinsam für Web und Fenster, unbekannte Kennung zählt nicht, einmalige Hinweise bleiben, bis
     gesehen, 5.27.1 bringt die Zeilen von 5.27.0 mit
"""
import argparse
import glob
import os
import re
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []


def ok(c, was):
    print(("  ✓ " if c else "  ✗ ") + was, flush=True)
    if not c:
        FEHLER.append(was)
    return c


SPRACHEN = ("de", "en", "fr", "it", "rm")
AB = (5, 26)                                                  # ab hier ist der Eintrag Pflicht


def seiten():
    """alle Web-Adressen aus quelle/ (@app.route)"""
    return set(re.findall(r"""@app\.route\(["'](/[^"']*)["']""", "\n".join(open(p, encoding="utf-8").read() for p in glob.glob(os.path.join(REPO, "quelle", "*.py")))))


def quelltext():
    return "\n".join(open(p, encoding="utf-8").read() for p in glob.glob(os.path.join(REPO, "quelle", "*.py")))


def punkte_fehler(tab, versionen, keys, abschnitte, routen, code=""):
    """was an «neu_punkte» nicht stimmt (leer = gut)"""
    out = []
    voll = lambda d: isinstance(d, dict) and all(str(d.get(L) or "").strip() for L in SPRACHEN) and "ß" not in "".join(d.values())
    for v in sorted(versionen):
        z = tuple(int(x) for x in v.split("."))
        if z[2] == 0 and z[:2] >= AB and v not in tab:
            out.append("%s: grosse Neuerungen fehlen («punkte» mit Link oder «keine» mit Grund)" % v)
    for v, e in tab.items():
        ps = e.get("punkte") or []
        if not re.match(r"^\d+\.\d+\.0$", v):
            out.append("%s: nur X.Y.0" % v)
        if not ps and len(str(e.get("keine") or "").strip()) < 5:
            out.append("%s: keine Neuerung und kein Grund" % v)
        if e.get("klein") and not voll(e["klein"]):
            out.append("%s: «klein» nicht in 5 Sprachen" % v)
        if len({p.get("id") for p in ps}) != len(ps):
            out.append("%s: Kennung doppelt" % v)
        for p in ps:
            o = "%s:%s" % (v, p.get("id"))
            if not re.match(r"^[a-z0-9]{1,20}$", str(p.get("id"))):
                out.append(o + ": Kennung nur a-z 0-9")
            out += [o + ": «%s» nicht in 5 Sprachen" % k for k in ("name", "text", "link") if not voll(p.get(k))]
            t = p.get("ziel") or {}
            s, a, k = (str(t.get(x) or "") for x in ("seite", "anker", "einstellung"))
            if not (s or a or k):
                out.append(o + ": der Link fehlt")
            if s and re.split(r"[?#]", s)[0] not in routen:
                out.append(o + ": Seite %s gibt es nicht" % s)
            for q in re.findall(r"[?&]([a-z0-9_]+)=", s) if v in versionen and code else []:      # /karte?touren=1: liest die Seite das wirklich? (erst ab der gebauten Version)
                if not re.search(r"""get\(["']%s["']\)|\[\?&\]%s=""" % (q, q), code):
                    out.append(o + ": %s – «%s» liest keine Seite" % (s, q))
            if k and k not in keys:
                out.append(o + ": Einstellung %s gibt es nicht" % k)
            if a.startswith("sec:") and a[4:] not in abschnitte:
                out.append(o + ": Abschnitt %s gibt es nicht" % a)
    return out


def neueste():
    return max(glob.glob(os.path.join(REPO, "webcam_bewegung_*_*_*.py")),
               key=lambda p: [int(x) for x in re.findall(r"(\d+)_(\d+)_(\d+)\.py$", p)[0]])


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or neueste())
    print("«Neu in …» · " + os.path.basename(datei), flush=True)
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_neuin_")
    ns = {"__name__": "mw_neuin_test", "__file__": datei}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    CFG, cur = ns["CFG"], ns["APP_VERSION"]
    soll = set(re.findall(r"^  \* (\d+\.\d+\.\d+): ", open(os.path.join(REPO, "quelle", "000_kopf_aenderungen.py"), encoding="utf-8").read(), re.M))
    have = set(re.findall(r"^  \* (\d+\.\d+\.\d+): ", ns["changes_doc"](), re.M))
    ok(have == soll and len(have) > 500, "changes_doc(): %d Versionen (quelle/000: %d)" % (len(have), len(soll)))
    print("    (Modul-__doc__ beginnt mit: %r)" % (ns.get("__doc__") or "")[:40], flush=True)
    ns["__doc__"] = "ein anderer Docstring"                    # what 639we's zd_exec does
    ok(len(ns["news_entries"]()) == len(soll), "news_entries() auch mit überschriebenem __doc__ (%d)" % len(ns["news_entries"]()))
    ok(ns["info_numbers"]()["versions"] == len(soll), "info_numbers(): %d Versionen (> 0)" % ns["info_numbers"]()["versions"])
    ok(cur in ns["news_entries"](), "die laufende Version %s steht in der Liste" % cur)
    CFG["news_popup"] = True; CFG["news_links"] = "on"
    st, seen, tick, P = ns["news_state"], ns["news_seen"], ns["news_tick"], ns["UI_GEMEINSAM"]["neu_punkte"]

    def auf(v, **k):
        CFG.update(news_seen_web=v, news_seen_tk=v, news_ticks=[]); CFG.update(k)
    for who in ("web", "tk"):
        auf("4.90.0")
        s = st(who)
        vs = [x["v"] for x in s["groups"]]
        ok(s["show"] and vs and vs[0] == cur and all(x["small"] and all(x["small"]) for x in s["groups"]),
           "[%s] nach Versionswechsel 4.90.0 → %s: show, %d Versionen (%s …)" % (who, cur, len(vs), ", ".join(vs[:3])))
        auf(cur)
        ok(not st(who)["show"], "[%s] schon gesehen: nichts" % who)
    auf("4.90.0", news_popup=False)
    ok(not st("web")["show"], "«Nach Update zeigen, was neu ist» aus: nichts")
    CFG["news_popup"] = True

    print("4) neu_punkte", flush=True)
    keys = {k for lst in (ns["TOGGLES"], ns["SLIDERS"], ns["TEXTS"]) for _s, k, *_r in lst}
    secs, routen, tab = set(ns["SECTIONS"]), seiten(), P["moveeye"]
    code = quelltext()
    f = punkte_fehler(tab, soll, keys, secs, routen, code)
    ok(not f, "jede X.Y.0 ab %d.%d.0 hat ihre grossen Neuerungen, jeder Link ein Ziel (%d Versionen) %s" % (AB + (len(tab), f or "")))
    gut = tab["5.26.0"]["punkte"][0]
    for was, kaputt in (("Eintrag fehlt", {}), ("Link fehlt", {"5.26.0": {"punkte": [dict(gut, ziel={})]}}), ("Seite gibt es nicht", {"5.26.0": {"punkte": [dict(gut, ziel={"seite": "/gibtesnicht"})]}}),
                        ("Einstellung gibt es nicht", {"5.26.0": {"punkte": [dict(gut, ziel={"einstellung": "gibtesnicht"})]}}), ("Zusatz der Adresse gibt es nicht", {"5.26.0": {"punkte": [dict(gut, ziel={"seite": "/karte?gibtesnicht=1"})]}}), ("ohne Grund", {"5.26.0": {"keine": ""}}),
                        ("Romanisch fehlt", {"5.26.0": {"punkte": [dict(gut, name=dict(gut["name"], rm=""))]}})):
        ok(punkte_fehler(kaputt, {"5.26.0"}, keys, secs, routen, code), "Gegenprobe: %s → rot" % was)
    ok(not punkte_fehler({"5.26.0": {"keine": "nur Korrekturen"}}, {"5.26.0"}, keys, secs, routen), "Gegenprobe: «keine» mit Grund ist erlaubt")

    print("5) ✓ pro Zeile, gemeinsam", flush=True)
    ent = ns["news_entries"]()
    ns["news_entries"] = lambda: dict(ent, **{"9.1.0": "gross", "9.1.1": "Korrektur", "9.0.0": "davor"})
    alt, ns["APP_VERSION"] = ns["APP_VERSION"], "9.1.1"
    tab["9.1.0"] = {"punkte": [dict(gut, id="a"), dict(gut, id="b")], "klein": gut["text"]}; tab["9.0.0"] = {"punkte": [dict(gut, id="c")]}
    try:
        auf("8.0.0", news_seen_tk="")
        g = st("web", "de")["groups"]
        ok([x["v"] for x in g] == ["9.1.1", "9.0.0"] and [r["id"] for r in g[0]["rows"]] == ["9.1.0:a", "9.1.0:b"] and "Korrektur" in g[0]["small"],
           "9.1.1 bringt die Zeilen von 9.1.0 mit, 9.0.0 darunter")
        ok(not tick("9.9.9:x") and not tick("") and not CFG["news_ticks"], "unbekannte Kennung zählt nicht")
        ok(tick("9.1.0:a") and [r["ok"] for r in st("tk")["groups"][0]["rows"]] == [True, False] and st("tk")["show"], "im Browser ✓ = im Pi-Fenster auch ✓, Fenster kommt wieder")
        ok(all(r["href"] == "" for x in st("web", "de", False)["groups"] for r in x["rows"]), "wer nicht abhaken darf, bekommt keine Links")
        tick("9.1.0:b")
        ok(st("web")["show"], "ältere Version noch offen: Fenster kommt wieder")
        tick("9.0.0:c")
        ok(not st("web")["show"] and not st("tk")["show"] and CFG["news_ticks"] == [], "alle ✓: erledigt, überall")
        auf("8.0.0"); seen("tk")
        ok(not st("web")["show"] and CFG["news_seen_web"] == "9.1.1", "OK im Pi-Fenster gilt auch im Browser")
        auf("9.1.1", heat_fus_note="pending", heat_fus_seen=[])
        r = st("web", "de")["groups"][0]["rows"]
        ok(st("web")["show"] and r[0]["id"] == "note:heat" and r[0]["t"] and r[0]["href"], "einmaliger Hinweis allein: Fenster kommt")
        tick("note:heat")
        ok(not st("web")["show"] and not st("tk")["show"] and CFG["heat_fus_seen"], "Hinweis angetippt: erledigt")
        auf("5.10.0", news_seen_web="", news_seen_tk="9.1.1")
        ok(not st("web")["show"] and not st("web")["fresh"], "bisher nur das Pi-Fenster benutzt: im Browser nichts Altes")
    finally:
        ns["APP_VERSION"] = alt
    print("\n%s" % ("OK" if not FEHLER else "FEHLER: %d\n  - %s" % (len(FEHLER), "\n  - ".join(FEHLER))))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
