#!/usr/bin/env python3
"""MoveEye: jeder Menüpunkt hat seine Gruppe (Menü-Umbau Web, Besitzer 06.12.2026, Entscheid 6) - ohne Browser.

  python3 werkzeuge/menue_gruppen_test.py [--datei webcam_bewegung_X_Y_Z.py]

Lädt das gebaute Programm (mit seiner Zusatzdatei daneben) als Modul und prüft:
  A) «Mehr» (525 / 639zzzb): jeder Eintrag - auch die, die andere Teile einfügen (…_MORE_ITEM / …_MORE_ROW, z. B. Homepage) -
     hat eine Gruppe; keiner landet unter «Weitere». «Fragen & Assistenten» = Blinki fragen, Anleitung, Tipps; «Chatten mit
     Claude» bleibt in «Unterwegs»; die Homepage-Zeilen in «Werkzeuge & Gerät»; Hinweis unten nennt «System & Updates».
  B) Einstellungen und Schutz im Mehr-Stil (639zzzg MS_PAGES): jede Karte / jedes Thema der Web-Gruppen (530 GROUPS) ist von einer
     Zeile gedeckt - sonst zeigt die Seite es unter «Weitere» (rot). Jede Zeile «sec:X» zeigt auf ein Thema, das es gibt.
  C) Alte Kennungen gehen weiter: Gruppen-IDs (grp:…), Zeilen-IDs von 4.44.0 (Favoriten «row:…», #s=…; eine Zeile, die zur
     Abkürzung «→ …» wurde, heisst «@<alte ID>» - die Favoriten finden sie), ?setting=<Schlüssel> in Links des Programms.
  D) Faustregel (Besitzer, Entscheid C): höchstens 6 Karten pro Gruppe - nur gelb (Warnung), nicht rot.
Exit 0 = grün (Warnungen erlaubt), 1 = rot.
"""
import argparse
import glob
import importlib.util
import os
import re
import sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER, WARN = [], []

# 4.44.0 (vor dem Umbau): Gruppen-IDs der Web-Seite und Zeilen-IDs im Mehr-Stil - Favoriten, Links und Lesezeichen kennen sie
ALT_GRUPPEN = ("alarm", "notify", "theft", "sched", "detect", "camera", "mover", "lightsound", "extras", "power", "net", "security", "sys", "dev")
ALT_ZEILEN = {
    "settings": ["source", "@cams", "sec:Camera / Servos", "sec:Patrol", "grp:mover", "sec:Timelapse", "sec:Recording", "sec:Window to the past",
                 "sec:QR command cards", "~grp:camera", "tune", "sec:Detection profile", "sec:Detection", "#wt-card", "sec:AI detection",
                 "sec:Thermal camera", "th:alarm", "th:view", "th:cam", "sec:Walking recognition", "sec:Vehicle filter", "sec:Rain", "sec:Wind",
                 "sec:Low light", "sec:Auto-tune", "sec:Lights", "sec:Status LED", "sec:Loudspeaker", "sec:Microphone", "sec:Clap switch",
                 "sec:Bless you", "sec:Wake-up alarm", "relayset", "sec:Extra sensors", "sec:Storm warning", "sec:GPS module", "sec:Extra display",
                 "batt", "sec:Power saving", "sec:Solar panel", "system", "sec:Device warnings", "sec:Setup", "wifi", "sec:Web stream", "guest",
                 "sec:MQTT / Home Assistant", "grp:security", "#mwb-icons-card", "#fx-card", "sec:Device & help", "~grp:sys", "sec:File " + "exchange",
                 "sec:Updates", "log", "g2:setup"],
    "protect": ["#alarm-chain", "sec:Notifications", "sec:Deterrence", "sec:Recording", "report", "sec:Theft protection", "sec:Reference scan",
                "sec:Backup", "@zones", "schedule", "sec:Night time", "sec:Presence", "sec:Camping / protection", "#sk-v-tools", "#sk-v-siren",
                "#sk-v-dev"],
}
# 5.18.0 (Besitzer 21.12.2026): Schutz › «Schutz-Werkzeuge» ohne diese Verweise - alte Favoriten führen zum Hauptort (639zzzi MOVED)
ALT_WEG = {"protect": ["@#pr-wt", "@#pl-card", "#sk-v-where", "#hcard"]}
MAX_KARTEN = 6
# Karten, die die Seite selbst in eine andere legt (dann deckt deren Zeile sie) oder nie als Zeile zeigt (None)
INNEN = {"sec:Messages": "sec:Notifications", "sec:SMS (LTE stick)": "sec:Notifications",   # 531a: in der Karte «Push-Nachrichten»
         "protect": None}                                    # #pr-card: der Schutz-Kasten oben auf «Schutz» (639zzzg zählt ihn nie mit)


def pruef(ok, text):
    print(("  ok   " if ok else "  ROT  ") + text)
    if not ok:
        FEHLER.append(text)


def warn(text):
    print("  gelb " + text)
    WARN.append(text)


def laden(datei):
    spec = importlib.util.spec_from_file_location("moveeye_menue", datei)
    m = importlib.util.module_from_spec(spec)
    sys.modules["moveeye_menue"] = m
    alt = os.getcwd()
    try:
        os.chdir(os.path.dirname(datei))
        spec.loader.exec_module(m)
    finally:
        os.chdir(alt)
    return m


def web_gruppen(page):
    """[(id, tab, [Ansichten der Karten / Themen])] aus «const GROUPS = [» der Hauptseite (530, nach allen Teilen)"""
    i = page.index("const GROUPS = [")
    j = page.index("\n];", i)
    out = []
    for gm in re.finditer(r'\{id: "(\w+)", tab: "(\w+)"(.*?)(?=\n  \{id: |\Z)', page[i:j], re.S):
        views = []
        for it in re.finditer(r'\{(?:card|sec): [^{}]*\}', gm.group(3)):
            t = it.group(0)
            card = re.search(r'card: "([^"]+)"', t)
            sec = re.search(r'sec: "([^"]+)"', t)
            views.append(card.group(1) if card else "sec:" + sec.group(1))
            also = re.search(r'also: \[([^\]]*)\]', t)
            if also:
                views += ["sec:" + x for x in re.findall(r'"([^"]+)"', also.group(1))]
        out.append((gm.group(1), gm.group(2), views))
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Menü-Gruppen: %s" % os.path.basename(datei))
    m = laden(datei)
    pruef(bool(m.MS_PAGES), "Mehr-Stil-Seiten geladen (Zusatzdatei da)")

    # ---- A) «Mehr» ----------------------------------------------------------------------------------------------------------------
    print("A) Mehr")
    lose = m.more_unplaced(m.more_all_items())
    pruef(not lose, "jeder Eintrag von «Mehr» hat eine Gruppe (keiner unter «Weitere») %s" % lose)
    html = m.more_page()
    pruef('class="mg mg-other"' not in html, "die Seite «Mehr» zeigt keine Gruppe «Weitere»")
    g = {gid: ms for gid, _t, ms in m.MORE_GROUPS}
    titel = {gid: t for gid, t, _ms in m.MORE_GROUPS}
    pruef(titel.get("ask") == "Questions & help" and g.get("ask", ()) == ('href="/blinki"', 'id="m-claude-ask"', 'href="/help"', 'id="m-tips"', 'href="/quick"', 'href="/qr"'),
          "«Fragen & Hilfe» (5.8.0, 5.18.0): Blinki fragen, Chatten mit Claude (zweiter Eintrag), Anleitung, Tipps, Kurzanleitung, QR-Codes %s" % (g.get("ask"),))
    # 5.18.0 (Besitzer 21.12.2026, 18:08): «Chatten mit Claude» / «Bauen» bleiben in «Unterwegs», je ein zweiter Eintrag (eigene id, «?von=…»)
    sec_ = lambda gid: html[html.find('class="mg mg-%s"' % gid):html.find("</section>", html.find('class="mg mg-%s"' % gid))]
    pruef('href="/claude?von=hilfe" id="m-claude-ask"' in sec_("ask") and 'href="/build?von=teilen" id="m-build-share"' in sec_("help")
          and 'id="m-claude"' in sec_("travel") and 'id="m-build"' in sec_("travel") and 'id="m-walk"' not in html,
          "5.18.0: zweiter Eintrag Claude in «Fragen & Hilfe», Bauen in «Bauen & Teilen», beide bleiben in «Unterwegs»; Verweis «Gehtest» weg")
    pruef(all(x in g.get("travel", ()) for x in ('href="/build"', 'href="/claude"', 'href="/wetter"', 'href="/wandern/video"', 'href="/tausch"')),
          "«Unterwegs» (5.8.0): Bauen und Chatten mit Claude bleiben, Tour-Video und Rucksack dabei")
    pruef('href="/claude"' in g.get("travel", ()) and not any('href="/claude"' in ms for k, ms in g.items() if k != "travel"),
          "«Chatten mit Claude» bleibt in «Unterwegs» (der zweite Eintrag hat eine eigene Marke)")
    pruef(titel.get("help") == "Build & share" and 'href="/hp-selbst"' in g.get("help", ()) and titel.get("device") == "Tools & info",
          "«Bauen & Teilen» mit der Zeile «Homepage (Host)», unten «Werkzeuge & Info» (5.8.0)")
    pruef(not any('href="/homepage"' in ms for ms in g.values()) and 'href="/homepage"' not in html,
          "«🌐 Homepage» nicht mehr unter «Mehr» (Einstellungen › Entwickler, Besitzer 19.12.2026)")
    for gid in ("travel", "play", "help", "device"):
        pruef(gid in g, "alte Gruppen-Kennung «%s» bleibt" % gid)
    pruef("Settings › System &amp; updates" in html and "Einrichtung, Rundgänge und Werkseinstellungen: Einstellungen › System & Updates"
          in m.MORE_GROUPS_DE.values(), "Hinweis unten: «Einstellungen › System & Updates»")
    for k in ("Questions & help", "Build & share", "Tools & info", "→ Settings › Detection"):
        pruef(bool(m.DE.get(k)) and all(m.TRX[L].get(k) for L in ("fr", "it", "rm")), "Text «%s» in 5 Sprachen" % k)

    # ---- B) Einstellungen / Schutz im Mehr-Stil -----------------------------------------------------------------------------------
    print("B) Einstellungen und Schutz (Mehr-Stil)")
    gruppen = web_gruppen(m.WEB_PAGE)
    pruef(len(gruppen) >= 10, "Web-Gruppen gelesen (%d)" % len(gruppen))
    ids = {gid for gid, _tab, _v in gruppen}
    secs = set(m.SECTIONS)
    for pg in ("settings", "protect"):
        rows = [r[0] for _gk, items in m.MS_PAGES.get(pg, []) for r in items]
        rs = set(rows)
        for gid, tab, views in gruppen:
            if tab != pg or "grp:" + gid in rs:                 # «grp:<id>»: die ganze Gruppe als eine Zeile
                continue
            for v in views:
                if v in INNEN and (INNEN[v] is None or INNEN[v] in rs):
                    continue
                pruef(v in rs or "@" + v in rs, "%s: «%s» (Gruppe %s) hat eine Zeile" % (pg, v, gid))
        for r in rows:
            x = r[1:] if r.startswith("@") else r
            if x.startswith("sec:"):
                pruef(x[4:] in secs, "%s: Zeile «%s» zeigt auf ein Thema, das es gibt" % (pg, r))
            elif x.startswith(("grp:", "~grp:")):
                pruef(x.split(":", 1)[1] in ids, "%s: Zeile «%s» zeigt auf eine Gruppe, die es gibt" % (pg, r))
        for gk, items in m.MS_PAGES.get(pg, []):
            if len(items) > MAX_KARTEN:
                warn("Faustregel: %s › «%s» hat %d Karten (höchstens %d)" % (pg, gk, len(items), MAX_KARTEN))

    # ---- C) alte Kennungen ---------------------------------------------------------------------------------------------------------
    print("C) Alte Kennungen")
    weg = [x for x in ALT_GRUPPEN if x not in ids]
    pruef(not weg, "alte Gruppen-IDs (grp:…) gibt es noch %s" % weg)
    for pg, alt in ALT_ZEILEN.items():
        rs = {r[0] for _gk, items in m.MS_PAGES.get(pg, []) for r in items}
        weg = [x for x in alt if x not in rs and "@" + x not in rs]
        pruef(not weg, "%s: Zeilen von 4.44.0 gibt es noch (Favoriten, #s=…) %s" % (pg, weg))
    pruef('find("row:" + m[1] + ":@" + m[2])' in getattr(m, "FAV_JS", ""), "Favoriten: alte Zeile findet die Abkürzung «@…»")
    for pg, weg in ALT_WEG.items():
        rs = {r[0] for _gk, items in m.MS_PAGES.get(pg, []) for r in items}
        fj = getattr(m, "FAV_JS", "")
        pruef(not (set(weg) & rs) and all('"row:%s:%s"' % (pg, x) in fj for x in weg),
              "%s: Verweise weg %s, alte Favoriten führen zum Hauptort (MOVED)" % (pg, weg))
    with open(datei, encoding="utf-8") as f:
        text = f.read()
    keys = set(m.CFG) | {x[1] for x in m.TOGGLES + m.SLIDERS + m.TEXTS}
    ui = m.UI_GEMEINSAM                                       # ab 5.27.0 baut news_href (137) die Links: Hinweise (NEWS_NOTES) und Ziele der Neuerungen
    ziele = list((ui.get("neu_ziele") or {}).values()) + [p["ziel"] for e in ((ui.get("neu_punkte") or {}).get("moveeye") or {}).values() for p in e.get("punkte") or []]
    neu = {n[5] for n in m.NEWS_NOTES} | {z["einstellung"] for z in ziele if z.get("einstellung")}
    pruef(len(m.NEWS_NOTES) >= 3 and all(m.news_href({"einstellung": k}) == "/settings?setting=" + k for k in neu), "«Neu in dieser Version»: %d Schlüssel führen zu ihrer Einstellung" % len(neu))
    links = sorted(set(re.findall(r"\?setting=([a-z][a-z0-9_]+)", text)) | neu)
    tot = [k for k in links if k not in keys]
    pruef(bool(links) and not tot, "?setting=… in den Links des Programms: %d Schlüssel, alle vorhanden %s" % (len(links), tot))

    print()
    if FEHLER:
        print("ROT: %d Fehler, %d Warnungen" % (len(FEHLER), len(WARN)))
        for t in FEHLER:
            print("  - " + t)
        return 1
    print("GRÜN (%d Warnungen)" % len(WARN))
    return 0


if __name__ == "__main__":
    sys.exit(main())
