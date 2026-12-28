#!/usr/bin/env python3
"""Test der Spielesammlung (GAMES_PKG in quelle/320_spielecke.py, ab GS-1.4):

  1. Paket: games.json (jedes Spiel mit Ordner, Startdatei, Gruppe touch / buttons / keys, Bild-Symbol vorhanden,
     neue Spiele mit Namen und Beschreibung in de/en/fr/it/rm), LIZENZEN.txt nennt jeden Ordner, keine Adresse nach
     aussen in neuen Spielen (nur die eigenen Dateien), GAMES_PKG in quelle/320 passt zu Grösse und SHA-256 der ZIP.
  2. Browser (Playwright, ohne Internet - jede Anfrage nach aussen ist ein Fehler): jedes Spiel am Handy (390 × 844,
     Touch) und am PC (1280 × 800) laden, Start-Knopf antippen bzw. klicken, ein paar Eingaben; keine JavaScript-Fehler.
     Ab 3.66.1 mit dem echten «✕ Zurück» aus quelle/340 (GAME_BACK): er darf keinen Knopf, Link und kein Feld überdecken.
     Touch-Spiele: das Antippen muss im Spiel ankommen. Der eigene Zurück-Link führt zur Spielesammlung von MoveEye.
  3. Wobbly Truck (ab GS-1.5, mit ?test=1): Truck und Motorrad auf beiden Strecken, ein Salto und ein Wheelie werden erkannt,
     der Looping gelingt auf «Normal» und ist keine Falle, Einstellungen werden gespeichert, Rekord je Strecke und Fahrzeug.
     GS-1.6: auf «Einfach» landet ein schiefer Sprung ohne Eingabe gerade, ein Salto wird trotzdem erkannt, kein Abwurf mit ★;
     der schwebende «✕ Zurück» von MoveEye ist ausgeblendet (eigener Link oben, sonst über der Bremse).
     GS-1.7: jeder Abschnitt der neuen Stunt-Piste ist mit beiden Fahrzeugen auf «Einfach» und «Normal» befahrbar (ohne Rettung),
     ein Supersprung landet auf «Einfach» ohne Eingabe in der Luft, der alte Rekord der Stunt-Piste bleibt sichtbar.
     GS-1.8: Stunts füllen das Nitro, der Schub macht schneller und kostet keinen Sprit extra, unter der Mindestfüllung zündet
     er nicht; der Nitro-Knopf am Handy ist mindestens 44 px gross und überdeckt weder Pedale noch den Zurück-Link;
     «Bildwackeln» und «Effekte» werden gespeichert; die Partikelzahl bleibt begrenzt.
     GS-1.9: Geisterfahrer – die beste Fahrt je Strecke / Fahrzeug / Schwierigkeit wird gespeichert (klein, höchstens 18 kB),
     fährt bei der nächsten Fahrt an der aufgezeichneten Stelle mit, nur eine bessere Fahrt ersetzt sie; abschaltbar;
     kaputte Daten oder ein voller Speicher stören das Spiel nicht; die Wilden Hügel der Bestfahrt kommen (ohne ?test=1)
     mit demselben Startwert wieder, ohne Haken gibt es neue Hügel ohne Geist.
     GS-1.10: neue Abschnitte (Sprungbrett, Einsturzbrücke, Feuerringe, Steinschlag, Eis, Schlamm, Verfolgung) sind auf
     «Einfach» und «Normal» befahrbar; Feuerring gibt Bonus, die Brücke stürzt unter einem stehenden Fahrzeug ein (Rettung),
     Fels mit Nitro wird zertrümmert; Welten wechseln etwa alle 500 m, eine Verfolgung etwa alle 1000 m: auf «Einfach»
     wird man nur mitgerissen, auf «Normal» ist es ein Sturz; Hindernisse der Hügel kommen aus dem Startwert; neuer
     Rekord-Platz «stunt3», die älteren Rekorde bleiben sichtbar.

  python3 werkzeuge/spiele_test.py                    # Paket + Browser, nur die Spiele mit 5 Sprachen (ab GS-1.4)
  python3 werkzeuge/spiele_test.py --alle             # dazu die älteren Spiele (2048, Tetris …)
  python3 werkzeuge/spiele_test.py --ohne-browser     # nur das Paket
  python3 werkzeuge/spiele_test.py --bilder ORDNER    # Bildschirmfotos (Handy und PC) jedes Spiels
  python3 werkzeuge/spiele_test.py --nur-fotaq [--fotaq ORDNER]   # nur «Flight of the Amazon Queen» (ScummVM, 639zzg)
  python3 werkzeuge/spiele_test.py --fotaq-moveeye [--datei X.py] [--bilder ORDNER] [--fotaq-release URL]
      # FOTAQ in MoveEye: Laden nur durch den Admin, Pins, freier Platz, veränderte / zu grosse Datei, Entpacken, Kachel,
      # Spiele-Port (wasm-Typ, 304, keine Pfade nach aussen), Entfernen; mit --fotaq-release die echten Assets + das Spiel
      # 3.70.2: Kachel in der PC-Gruppe mit Hinweis (/spiele, Gästeseite, Reiter Spielecke), Warnseite start.html nur mit
      # iPhone / iPad / iPad als Mac (Touch), «Trotzdem starten» -> index.html, am PC (Windows, Mac) gleich weiter

FOTAQ (ab MoveEye 639zzg): ist das Paket da (--fotaq, MW_FOTAQ oder ~/.config/motionwatch/fotaq), lädt es am Handy (quer),
iPad und PC die Startseite (Sprachwahl, Copyright, «✕ Zurück» überdeckt nichts), startet Deutsch und Englisch (ScummVM wählt
das Spiel, die Spielfläche zeigt ein Bild, keine JavaScript-Fehler), prüft die Knöpfe neben dem Spiel, Rechtsklick per Touch
(lange drücken, «🖱 Rechts»), «☰ Menü» und am PC Schnellspeichern (F11) mit Spielstand in IndexedDB nach dem Neuladen.
Fehlt das Paket, wird der Teil übersprungen.

«Was nun?» (eigenes Bilder-Rätsel, Quelle games/wasnun/, mit ?test=1): jedes der 15 Bilder wird am Handy (hoch und quer)
und am PC bis zum Sternebild gelöst; lustige falsche Stellen kosten nichts, das Geheimnis zählt, eine Sackgasse spult genau
einen Schritt zurück, der Tipp zeigt die Gegend und gibt höchstens 1 Stern, Tipp-Flächen mindestens 44 px, Fortschritt
bleibt nach dem Neuladen und das Spiel läuft ohne Speicher. Ab Bild 6 (GS-1.12) dazu: Dinge wählen / abwählen, jede
falsche Kombination und jedes Ding am falschen Ort (kostet nichts, nichts geht verloren), Sackgassen mit Dingen in der
Leiste, jeder Lösungsweg samt Abzeichen «Meister-Lösung», Tipps für Dinge und Kombinationen, ein Spielstand aus 3.73.0
bleibt erhalten, und je Bild 150 zufällige Tipps, nach denen es noch lösbar sein muss. Ab GS-1.14: Versatz-Test – ein
Tipp auf die sichtbare Mitte einer Stelle (oben, Mitte, unten) und eines Platzes der Leiste muss genau dort ankommen, und
das Bild darf nach dem Tipp nicht rutschen (hochkant, auch gerollt / niedriges Fenster / Ränder / 320 px, und quer);
der versteckte Tipp-Test (?tipp=1 oder fünfmal auf den Titel) ist sonst aus. Ab GS-1.16 (Bilder 11-15): Räume (Zustand bleibt
beim Wechseln), Notizbuch (Einträge, bleibt beim Zurückspulen, Blatt auf/zu), Zeitdruck (Warnung, dann zurück zum Haltepunkt,
alles bleibt, ein Fehlversuch), Bestzeit, Spielstand aus GS-1.14; Zufalls-Lauf 60 Tipps je Bild ab 6, mit --gross 300. WN_VERSATZ_ALT=1 prüft auch eine alte ZIP. Für den Stand der Quelle
(solange die ZIP ihn nicht enthält):
python3 werkzeuge/spiel_einbauen.py games/wasnun --nach /tmp/t.zip && python3 werkzeuge/spiele_test.py --zip /tmp/t.zip --nur wasnun

Schach (Quelle games/schach/, mit ?test=1; Brett Chessground, Regeln chess.js, Motor Stockfish als WebAssembly, Ersatz in
JavaScript): am iPhone 13 (hoch), Handy quer und PC: Brett so breit wie der Bildschirm, Antippen zeigt die Zielfelder, Zug
bewegt und markiert, Antwort des Computers auf der untersten und obersten Stufe in der Bedenkzeit, Tipp-Pfeil, Lern-Modus
(Dame eingestellt, Matt erlaubt, Patt; beide Knöpfe), Zug zurück, Umwandlung, Rochade, en passant, Matt / Patt / Remis,
zu zweit mit automatischem Drehen, Aufgeben, Einstellungen, Speichern und «Weiterspielen», ohne Speicher, Ersatz-Motor bei
gesperrter .wasm-Datei und bei hängendem Motor, ganze Partien Motor gegen Motor über die Regeln, keine Anfrage nach
aussen, keine Fehler in der Konsole, alle Knöpfe mindestens 44 px; «Zwei Handys»: Erstellen / Code-Feld, Prüfung des Codes
(das Zusammenspiel zweier Handys über MoveEye prüft werkzeuge/schach_fern_test.py). GS-1.22 Bewertungsbalken: links neben
dem Brett, gleich hoch, Brett + Balken passen in 390 px, Zahl passt hinein, Weiss von unten / gedreht von oben, Zahl nach
einem Zug, «M1» / «−M1» bei Matt in 1, «1–0» nach dem Matt, zu zweit dreht er mit, Schalter aus (Brett wieder ganz breit)
und an, Rotlicht («mw-night»): Seite und Balken rot. Solange es nicht in der ZIP ist:
python3 werkzeuge/spiel_einbauen.py games/schach --nach /tmp/t.zip && python3 werkzeuge/spiele_test.py --zip /tmp/t.zip --nur schach

«A Dark Room» (ab GS-1.17, auch ohne --alle): am iPhone (hoch und quer; WebKit, wenn installiert, sonst Chromium mit
iPhone-Kennung und Touch) kommt das Spiel statt der Seite mobileWarning.html, die Pfeiltasten am Bildschirm (script/mw_pad.js)
fehlen im Zimmer und auf dem Pfad, erscheinen auf der Karte und im Weltraum, sind mindestens 44 px gross, ganz im Bild und
überdecken keinen Knopf; Antippen macht genau einen Schritt, Halten läuft weiter, Loslassen hält an, während eines Ereignisses
ist der Pad weg; im Weltraum gilt ▶ als gehaltene Taste; das Feuer bleibt nach dem Neuladen (localStorage); am PC ohne Touch
keine Pfeiltasten.
python3 werkzeuge/spiele_test.py --nur adarkroom

«Verschollen im Bergtal» (ab GS-1.19, Quelle games/verschollen/, mit ?test=1 -> window.__vb, siehe Kopf von ui.js): am iPhone
(390 × 844, Touch) beginnt es in der dunklen Nacht mit nur «In die Glut blasen»; Feuer, Umhertasten (Holz, Hund, Rucksack),
Nachlegen, Kamera und die erste wiederhergestellte Aufnahme werden wirklich angetippt; Spielstand {v: 1, s: …} bleibt nach dem
Neuladen; draussen Holz / Wasser / Beeren / Hund; jeder Reiter und die Orte der Karte; ein Ausflug hin und zurück; der
Test-Spieler (K.bot: liest, denkt, wartet wie ein vernünftiger Mensch) spielt bis «Ende Kapitel 1 – Fortsetzung folgt», das
Ende bleibt nach dem Neuladen, «Im Tal bleiben» wird gemerkt; alle Knöpfe ≥ 44 px und nichts breiter als der Bildschirm
(hoch, quer); PC mit Maus; ohne Speicher und mit «Bewegung reduzieren»; keine Anfrage nach aussen, keine Fehler. Balance:
8 Läufe des Test-Spielers, die Mitte soll bei 60–120 min Spielzeit liegen (die Zahlen stehen in der Ausgabe).
Ab GS-1.20 Spieltempo: Knopf «⏩ 1×» tippt 1× → 2× → 4×, die Spieluhr läuft gemessen 1× bzw. 4× so schnell (ein Tag bei 4× in
einem Viertel der Zeit), das Tempo bleibt nach dem Neuladen, eine Karte hält die Zeit an und sagt es, ⏸ hält an und geht
weiter, geht bei 4× das Feuer aus, springt das Tempo auf 1×, der Test-Spieler kommt auch bei 4× ans Ende.
Ab GS-1.24 Kapitel 2 «Drei Tage»: Spielstand {v: 2, …}; nach dem Ende von Kapitel 1 wird «Kapitel 2 beginnen» wirklich angetippt
(Karte «Drei Tage», Zähler «Sturm in 3 Tagen»), der Test-Spieler spielt bis «Ende Kapitel 2 – Fortsetzung folgt» (alle 6 Seiten,
Sturm vorbei), eine Seite des Notizbuchs wird im Reiter MoveEye angetippt, das Ende bleibt nach dem Neuladen; alte Spielstände
(Fassung 1, ohne Kapitel-2-Felder): am Ende von Kapitel 1 erscheint einmal das Schlussbild mit «Kapitel 2 beginnen» (das Tagebuch
bleibt, wie es war), mitten in Kapitel 1 läuft es weiter bis zum Ende von Kapitel 2. Balance Kapitel 2: 8 Läufe, Mitte 15–60 min.
Blinkzeichen (V1): Neustart der Station = Zeichen nachtippen, Hilfe erst nach zwei Fehlern, Zeit steht still, Neuladen, Tastatur.
Unterwegs (V2): jeder Ausflug fragt auf halbem Weg nach dem Weg (kurz und steil, lang und sicher, Maggie nach); Wirkung und alte Ausflüge.
Kletterstelle (V3): fünf Griffe am Felsturm der Reihe nach, falscher Griff kostet nichts, hoch / quer / iPad, Neuladen, Tastatur.
python3 werkzeuge/spiel_einbauen.py games/verschollen --nach /tmp/t.zip && python3 werkzeuge/spiele_test.py --zip /tmp/t.zip --nur verschollen

Kachel-Texte (ab GS-1.20, Wunsch des Besitzers): jede Kurzbeschreibung (desc und descs in allen fünf Sprachen) höchstens KACHEL_MAX = 40
Zeichen – im Paket, in games/kacheltexte.json und in den Kacheln, die MoveEye selbst mitbringt (FOTAQ, Fertigspiele); ab GS-1.20 hat jede
Kachel fünf Sprachen. Im Browser: alle Kacheln mit GAME_TILES_CSS (quelle/340) am iPhone (390 px), je Sprache höchstens 2 Zeilen
Beschreibung und keine gekürzte, die Kacheln einer Reihe gleich hoch.

Die Spiele laufen hier wie am Spiele-Port von MoveEye unter /g/<ordner>/ und bekommen einen «✕ Zurück»-Knopf (#mw-back).
"""
import argparse
import hashlib
import http.server
import json
import os
import re
import shutil
import socketserver
import sys
import tempfile
import time
import threading
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
from spiel_einbauen import sammlung  # noqa: E402
SPRACHEN = ("de", "en", "fr", "it", "rm")
GRUPPEN = ("touch", "buttons", "keys")
ZURUECK = '<div id="mw-back"><a href="/zurueck-zur-sammlung">✕ Zurück</a></div>'
try:    # 3.66.1: the real button of MoveEye (quelle/340 GAME_BACK) with its placement script
    _q = open(os.path.join(REPO, "quelle", "340_spiele_seiten.py"), encoding="utf-8").read()
    ZURUECK = re.search(r'GAME_BACK = """(.*?)"""', _q, re.S).group(1).replace("__BACK__", "/zurueck-zur-sammlung")
except (OSError, AttributeError):
    pass
# the floating «✕ Zurück» must never lie on a button, link or form field of the game (or it is hidden: own back link)
UEBERDECKT = """() => { const b = document.getElementById('mw-back'); if (!b || getComputedStyle(b).display === 'none') return null;
  const r = b.firstElementChild.getBoundingClientRect(), out = new Set();
  if (r.left < 0 || r.top < 0 || r.right > innerWidth || r.bottom > innerHeight) out.add('ausserhalb');
  for (let i = 0; i <= 4; i++) for (let j = 0; j <= 2; j++)
    for (const e of document.elementsFromPoint(Math.min(innerWidth - 1, r.left + 2 + (r.width - 4) * i / 4), Math.min(innerHeight - 1, r.top + 2 + (r.height - 4) * j / 2))) {
      if (b.contains(e) || e === document.body || e === document.documentElement) continue;
      const c = e.closest('a,button,input,select,textarea,label,[role=button],[onclick]');
      if (c) out.add(c.tagName.toLowerCase() + (c.id ? '#' + c.id : '') + ' ' + (c.textContent || '').trim().slice(0, 16)); }
  return [...out]; }"""
START = ["#bPlay", "#playBtn", "#btnPlay", "#startBtn", "#play", "button.play", "[data-t=play]",
         ".q-shade[data-card=ready] .play"]


# GS-1.20 (Besitzer): jede Kachel nur ein kurzer Satz, in allen fünf Sprachen höchstens so viele Zeichen (games/kacheltexte.json)
KACHEL_MAX = 40          # passt am iPhone (390 px) in 2 Zeilen, auch mit der breiteren Schrift im GitHub-Test (DejaVu Sans)


def kachel_texte_pruefen(d, g, fehler):
    """Kurzbeschreibung einer Kachel: desc und jede Sprache in descs höchstens KACHEL_MAX Zeichen"""
    texte = [("desc", g.get("desc") or "")] + [(L, t) for L, t in (g.get("descs") or {}).items()]
    for L, t in texte:
        if len(t) > KACHEL_MAX:
            fehler.append(f"{d}: Kachel-Text {L} hat {len(t)} Zeichen (höchstens {KACHEL_MAX}): «{t[:70]}…»")


def kachel_texte_quelle(fehler, liste=None):
    """die Kacheln, die MoveEye selbst mitbringt (FOTAQ 639zzg, Fertigspiele 639zzn) und games/kacheltexte.json
    (liste: dazu {dir, descs} der Kacheln aus quelle/ sammeln, für den Browser-Test)"""
    import ast
    n = 0
    liste = [] if liste is None else liste
    for datei in ("639zzg_fotaq.py", "639zzn_fertigspiele.py"):
        p = os.path.join(REPO, "quelle", datei)
        if not os.path.isfile(p):
            continue
        for k in ast.walk(ast.parse(open(p, encoding="utf-8").read())):
            if isinstance(k, ast.Call) and getattr(k.func, "id", "") == "_fs_tile" and len(k.args) >= 5:
                g = {"dir": k.args[0].value, "name": k.args[3].value, "descs": dict(zip(SPRACHEN, [e.value for e in k.args[4].elts]))}
                kachel_texte_pruefen(g["dir"], g, fehler); liste.append(g); n += 1
            if isinstance(k, ast.Assign) and getattr(k.targets[0], "id", "") == "FOTAQ_GAME":
                g = ast.literal_eval(ast.Dict(keys=[x for x in k.value.keys if getattr(x, "value", "") in ("desc", "descs")],
                                              values=[v for x, v in zip(k.value.keys, k.value.values) if getattr(x, "value", "") in ("desc", "descs")]))
                kachel_texte_pruefen("fotaq", g, fehler); liste.append(dict(g, dir="fotaq", name="Flight of the Amazon Queen")); n += 1
    kt_p = os.path.join(REPO, "games", "kacheltexte.json")
    if os.path.isfile(kt_p):
        for d, t in json.load(open(kt_p, encoding="utf-8")).items():
            if isinstance(t, dict):
                kachel_texte_pruefen(d + " (kacheltexte.json)", {"descs": t}, fehler); n += 1
    return n


def paket_pruefen(zp, fehler, warn):
    with zipfile.ZipFile(zp) as z:
        namen = set(z.namelist())
        gj = json.loads(z.read("games.json"))
        v_ = re.fullmatch(r"GS-(\d+)\.(\d+)", gj.get("version", "")) or None
        kt_pflicht = bool(v_ and (int(v_.group(1)), int(v_.group(2))) >= (1, 20))   # ab GS-1.20 hat jede Kachel fünf Sprachen
        lic = z.read("LIZENZEN.txt").decode("utf-8")
        for g in gj.get("games", []):
            d, st = g.get("dir", ""), g.get("start", "index.html")
            if not re.fullmatch(r"[A-Za-z0-9_\-]{1,40}", d):
                fehler.append(f"{d}: Ordnername passt nicht zum Spiele-Port (/g/<ordner>/)")
            if f"{d}/{st}" not in namen:
                fehler.append(f"{d}: Startdatei {st} fehlt")
            if g.get("input", "touch") not in GRUPPEN:
                fehler.append(f"{d}: unbekannte Gruppe {g.get('input')!r}")
            ic = g.get("icon", "")
            if "." in ic and f"{d}/{ic}" not in namen:
                fehler.append(f"{d}: Bild-Symbol {ic} fehlt")
            if f"({d}/)" not in lic and not any(f"({p}" in lic and d.startswith(p.rstrip("*/")) for p in ("kv-*/", "qg-*/")):
                fehler.append(f"{d}: fehlt in LIZENZEN.txt")
            if "names" in g:
                for L in SPRACHEN:
                    if not (g.get("names") or {}).get(L):
                        fehler.append(f"{d}: Name auf {L} fehlt")
            if "descs" in g or "names" in g or kt_pflicht:
                for L in SPRACHEN:
                    if not (g.get("descs") or {}).get(L):
                        fehler.append(f"{d}: Beschreibung auf {L} fehlt")
                if g.get("desc") != (g.get("descs") or {}).get("de"):
                    fehler.append(f"{d}: desc ist nicht die deutsche Beschreibung")
            kachel_texte_pruefen(d, g, fehler)
            for n in namen:                       # 23.12.2026 (Besitzer): kein Spiel meldet von sich aus etwas an einen fremden Server
                if n.startswith(d + "/") and n.endswith((".html", ".js")):
                    for u in re.findall(r"""(?:\$\.(?:get|post|getJSON|getScript|ajax)|fetch|sendBeacon|new WebSocket|new EventSource|importScripts)\(\s*['"`](?:https?:|wss?:)?//[^'"`]*|\.open\(\s*['"](?:GET|POST)['"],\s*['"]https?://[^'"]*""",
                                       z.read(n).decode("utf-8", "replace")):
                        fehler.append(f"{n}: Versand an eine fremde Adresse {u[:90]}")
            if "names" in g:                      # die eigenen und neueren Spiele (mit Namen in fünf Sprachen)
                for n in namen:                   # new games: nothing from outside (fonts, scripts, statistics)
                    if n.startswith(d + "/lib/") and d == "schach":
                        continue                  # unveränderte Bausteine: Adressen nur im Lizenzkopf; der Browser-Test beweist «keine Anfrage nach aussen»
                    if n.startswith(d + "/") and n.endswith((".html", ".js", ".css")):
                        t = z.read(n).decode("utf-8", "replace")
                        for u in re.findall(r"(?:https?:)?//[A-Za-z0-9.-]+\.[a-z]{2,}[^\s\"')]*", t):
                            if "w3.org/" not in u and not u.startswith("//"):
                                fehler.append(f"{n}: Adresse nach aussen {u[:80]}")
        if "keys" in {g.get("input") for g in gj["games"]} and "keys" not in (gj.get("groups") or {}):
            warn.append("games.json: Gruppe «keys» ohne Titel in groups")
    q = os.path.join(REPO, "quelle", "320_spielecke.py")
    if os.path.isfile(q) and os.path.abspath(zp) == sammlung():
        m = re.search(r'GAMES_PKG = \{"version": "([^"]+)", "file": "[^"]+", "size": (\d+), "sha256": "([0-9a-f]+)"\}', open(q, encoding="utf-8").read())
        b = open(zp, "rb").read()
        if not m:
            fehler.append("quelle/320: GAMES_PKG nicht gefunden")
        else:
            if int(m.group(2)) != len(b) or m.group(3) != hashlib.sha256(b).hexdigest():
                fehler.append(f"quelle/320: GAMES_PKG passt nicht zur ZIP (size {len(b)}, sha256 {hashlib.sha256(b).hexdigest()})")
            if m.group(1) != gj.get("version"):
                fehler.append(f"quelle/320: GAMES_PKG version {m.group(1)} ≠ games.json {gj.get('version')}")
    return gj


def kacheln_layout(br, gj, fehler, bilder):
    """GS-1.20: alle Kacheln mit GAME_TILES_CSS (quelle/340) am iPhone (390 px) in jeder Sprache: Beschreibung höchstens 2 Zeilen,
    die Kacheln einer Reihe gleich hoch"""
    q = os.path.join(REPO, "quelle", "340_spiele_seiten.py")
    if not os.path.isfile(q):
        return
    m = re.search(r'GAME_TILES_CSS = """(.*?)"""', open(q, encoding="utf-8").read(), re.S)
    if not m:
        fehler.append("quelle/340: GAME_TILES_CSS nicht gefunden"); return
    alle = list(gj["games"])
    kachel_texte_quelle([], alle)            # dazu die Kacheln aus quelle/ (FOTAQ, Fertigspiele)
    gj = {"games": alle}
    ctx = br.new_context(viewport={"width": 390, "height": 844}, is_mobile=True, has_touch=True, device_scale_factor=2)
    pg = ctx.new_page()
    from html import escape as _e
    for L in SPRACHEN:
        tiles = "".join(f'<a class="c" href="#"><div class="i">🎮</div><div class="n">{_e((g.get("names") or {}).get(L) or g.get("name", g["dir"]))}</div>'
                        f'<div class="d">{_e((g.get("descs") or {}).get(L) or g.get("desc", ""))}</div></a>' for g in gj["games"])
        pg.set_content(f'<!doctype html><meta name="viewport" content="width=device-width"><style>body{{margin:0;padding:12px;font:16px system-ui;'
                       f'background:#0e1621;color:#fff}}{m.group(1)}</style><div class="mwg">{tiles}</div>')
        r = pg.evaluate("""() => { const out = {zeilen: [], hoehen: []}, cs = [...document.querySelectorAll('.mwg a.c')];
          cs.forEach((c, i) => { const d = c.querySelector('.d'), lh = parseFloat(getComputedStyle(d).lineHeight) || 16.5;
            const voll = d.scrollHeight, sicht = d.getBoundingClientRect().height;
            out.zeilen.push([i, Math.round(sicht / lh * 10) / 10, voll > sicht + 1]); out.hoehen.push([Math.round(c.getBoundingClientRect().top), Math.round(c.getBoundingClientRect().height)]); });
          return out; }""")
        for i, z, abgeschnitten in r["zeilen"]:
            if z > 2.2:
                fehler.append(f"Kachel {gj['games'][i]['dir']} ({L}): Beschreibung {z} Zeilen (höchstens 2)")
            if abgeschnitten:
                fehler.append(f"Kachel {gj['games'][i]['dir']} ({L}): Beschreibung passt nicht in 2 Zeilen (wird mit «…» gekürzt)")
        reihen = {}
        for top, h in r["hoehen"]:
            reihen.setdefault(top, set()).add(h)
        for top, hs in reihen.items():
            if len(hs) > 1:
                fehler.append(f"Kacheln ({L}): eine Reihe hat verschieden hohe Kacheln {sorted(hs)}")
        if bilder and L == "de":
            pg.screenshot(path=os.path.join(bilder, "kacheln_390_de.png"), full_page=True)
    print(f"Kacheln am iPhone (390 px) in {len(SPRACHEN)} Sprachen: Beschreibung höchstens 2 Zeilen, Reihen gleich hoch", flush=True)
    ctx.close()


def server(root):
    """wie der Spiele-Port von MoveEye: /g/<ordner>/<datei>, HTML mit «✕ Zurück» (#mw-back)"""
    class H(http.server.SimpleHTTPRequestHandler):
        def __init__(self, *a, **k):
            super().__init__(*a, directory=root, **k)

        def log_message(self, *a):
            pass

        def do_GET(self):
            from urllib.parse import unquote, urlsplit
            p = unquote(urlsplit(self.path).path)
            if p == "/zurueck-zur-sammlung":
                b = b"<!doctype html><title>Sammlung</title><h1>Spielesammlung</h1>"
            else:
                m = re.fullmatch(r"/g/([A-Za-z0-9_\-]{1,40})/(.*)", p)
                f = os.path.realpath(os.path.join(root, m.group(1), m.group(2) or "index.html")) if m else ""
                if not f.startswith(os.path.realpath(root) + os.sep) or not os.path.isfile(f):
                    self.send_error(404); return
                if not f.endswith((".html", ".htm")):
                    m = re.fullmatch(r"bytes=(\d+)-(\d*)", self.headers.get("Range") or "")
                    if m:                               # one piece of a file (FOTAQ iPhone test: the game data in pieces), like the games port
                        n = os.path.getsize(f); a = int(m.group(1)); e = min(int(m.group(2)) if m.group(2) else n - 1, n - 1)
                        if a > e:
                            self.send_response(416); self.send_header("Content-Range", f"bytes */{n}"); self.end_headers(); return
                        self.send_response(206); self.send_header("Content-Type", self.guess_type(f))
                        self.send_header("Content-Range", f"bytes {a}-{e}/{n}"); self.send_header("Content-Length", str(e - a + 1)); self.end_headers()
                        with open(f, "rb") as fh:
                            fh.seek(a); self.wfile.write(fh.read(e - a + 1))
                        return
                    self.path = "/" + os.path.relpath(f, root); return super().do_GET()
                t = open(f, encoding="utf-8", errors="replace").read()
                i = t.lower().rfind("</body>")
                b = (t[:i] + ZURUECK + t[i:] if i >= 0 else t + ZURUECK).encode("utf-8")
            self.send_response(200); self.send_header("Content-Type", "text/html; charset=utf-8")
            self.send_header("Content-Length", str(len(b))); self.end_headers(); self.wfile.write(b)

    class S(socketserver.ThreadingMixIn, http.server.HTTPServer):
        daemon_threads = True
    s = S(("127.0.0.1", 0), H)
    threading.Thread(target=s.serve_forever, daemon=True).start()
    return s


ZAEHLER = """() => { window.__mwT = {pd: 0, md: 0, ts: 0, kd: 0};
  addEventListener('pointerdown', () => __mwT.pd++, true); addEventListener('mousedown', () => __mwT.md++, true);
  addEventListener('touchstart', () => __mwT.ts++, true); addEventListener('keydown', () => __mwT.kd++, true); }"""
ZUSTAND = """() => {
  const q = window.quantumGame, ov = document.querySelector('#ovStart, #startOv, .q-shade[data-card=ready]');
  const vis = e => { const c = getComputedStyle(e); return c.display !== 'none' && c.visibility !== 'hidden' && +c.opacity > 0.05
    && !e.classList.contains('hidden') && !e.classList.contains('hide') && e.getBoundingClientRect().width > 0; };
  return {q: q ? q.state : null, start: ov ? vis(ov) : null, T: window.__mwT || null}; }"""


def spiel_pruefen(br, base, g, fehler, warn, bilder, zeile):
    d = g["dir"]
    url = f"{base}/g/{d}/{g.get('start', 'index.html')}"
    for name, vp, mobil in (("Handy", {"width": 390, "height": 844}, True), ("PC", {"width": 1280, "height": 800}, False)):
        ctx = br.new_context(viewport=vp, is_mobile=mobil, has_touch=mobil, device_scale_factor=2 if mobil else 1)
        aussen = []
        ctx.route("**/*", lambda r, a=aussen: r.continue_() if r.request.url.startswith(base) or r.request.url.startswith(("data:", "blob:"))
                  else (a.append(r.request.url[:100]), r.abort()))
        pg = ctx.new_page()
        fe = []
        pg.on("pageerror", lambda e, fe=fe: fe.append(str(e)[:300]))
        pg.on("console", lambda m, fe=fe: fe.append("console.error: " + m.text[:200]) if m.type == "error" and "Failed to load resource" not in m.text else None)
        info = {"start": "-", "eingabe": "-"}
        try:
            pg.goto(url, wait_until="load", timeout=30000)
            pg.evaluate(ZAEHLER)
            pg.wait_for_timeout(1200)
            vor = pg.evaluate(ZUSTAND)
            knopf = None
            for s in START:
                loc = pg.locator(s)
                for i in range(loc.count()):
                    if loc.nth(i).is_visible():
                        knopf = loc.nth(i); break
                if knopf:
                    break
            if knopf is None:
                loc = pg.get_by_role("button", name=re.compile(r"^\s*(▶\s*)?(play|spielen|start|jouer)\b", re.I))
                if loc.count() and loc.first.is_visible():
                    knopf = loc.first
            if knopf is not None:
                knopf.tap() if mobil else knopf.click()
            else:
                (pg.touchscreen.tap(vp["width"] / 2, vp["height"] / 2) if mobil else pg.mouse.click(vp["width"] / 2, vp["height"] / 2))
            pg.wait_for_timeout(700)
            nach = pg.evaluate(ZUSTAND)
            gestartet = (nach["q"] in ("playing", "over")) if nach["q"] is not None else (vor["start"] is True and nach["start"] is False) if vor["start"] is not None else None
            info["start"] = {True: "ok", False: "NEIN", None: "?"}[gestartet] if (vor["start"] is not None or vor["q"] is not None or knopf is not None) else "direkt"   # no start screen
            if gestartet is False and (g.get("input", "touch") == "touch" or not mobil):
                fehler.append(f"{d} {name}: startet nicht (Start-Knopf {'gefunden' if knopf is not None else 'nicht gefunden'})")
            # a few inputs
            cv = pg.locator("canvas").first
            box = cv.bounding_box() if pg.locator("canvas").count() else None
            cx, cy = (box["x"] + box["width"] / 2, box["y"] + box["height"] / 2) if box else (vp["width"] / 2, vp["height"] / 2)
            t0 = pg.evaluate("() => JSON.stringify(window.__mwT)")
            if mobil:
                for dx in (0, -60, 60):
                    pg.touchscreen.tap(cx + dx, cy); pg.wait_for_timeout(250)
            else:
                for k in ("ArrowLeft", "ArrowRight", "ArrowUp", "Space", "KeyW", "KeyD"):
                    pg.keyboard.press(k); pg.wait_for_timeout(120)
                pg.mouse.click(cx, cy); pg.wait_for_timeout(300)
            pg.wait_for_timeout(600)
            T = pg.evaluate("() => window.__mwT")
            for zeit in (0, 2800):                     # after the inputs and once more after the next re-check of the button
                pg.wait_for_timeout(zeit)
                ue = pg.evaluate(UEBERDECKT)
                if ue:
                    fehler.append(f"{d} {name}: «✕ Zurück» überdeckt {', '.join(ue)}")
                    break
            st = pg.evaluate(ZUSTAND)
            if mobil:
                ok = (T["pd"] + T["md"] + T["ts"]) > 0
                info["eingabe"] = "Tippen ok" if ok else "Tippen kommt nicht an"
                if g.get("input", "touch") == "touch" and not ok:
                    fehler.append(f"{d} Handy: Antippen kommt im Spiel nicht an")
            else:
                info["eingabe"] = "ok"
            if st["q"] not in (None, "playing", "over", "paused"):
                warn.append(f"{d} {name}: nach der Eingabe Zustand {st['q']}")
            if bilder:
                pg.screenshot(path=os.path.join(bilder, f"spiel_{d}_{'handy' if mobil else 'pc'}.png"))
            # the game's own back link («../» or «index.html») must lead to the game list of MoveEye
            if "names" in g:
                if pg.locator('a[href="../"], a[href="index.html"]').count():
                    href_ok = pg.evaluate("""() => { const a = document.querySelector('a[href="../"], a[href="index.html"]');
                      let to = null; const b = document.querySelector('#mw-back a'); if (!b) return 'kein #mw-back';
                      b.removeAttribute('onclick');   // the real button goes back in the history: here only where it leads
                      b.addEventListener('click', e => { to = b.getAttribute('href'); e.preventDefault(); }, {once: true});
                      a.dispatchEvent(new MouseEvent('click', {bubbles: true, cancelable: true})); return to || 'nicht umgeleitet'; }""")
                    if href_ok != "/zurueck-zur-sammlung":
                        fehler.append(f"{d} {name}: eigener Zurück-Link führt nicht zur Sammlung ({href_ok})")
        except Exception as e:
            fehler.append(f"{d} {name}: {e.__class__.__name__}: {str(e)[:200]}")
        for x in fe:
            fehler.append(f"{d} {name}: JavaScript: {x}")
        for u in sorted(set(aussen)):
            fehler.append(f"{d} {name}: Anfrage nach aussen {u}")
        zeile[name] = info
        ctx.close()


# Wobbly Truck (GS-1.5): ?test=1 gives a fixed seed and window.__wt (deterministic simulation with fixed time steps)
WT_BOT = """window.__bot = (W, I) => { const a = W.B.a, w = W.B.w, x = W.B.x, sl = Math.atan((W.H(x + .04) - W.H(x - .04)) / .08);
  const m = (W.mods || []).find(q => x >= q.x0 && x < q.x1) || {}, intun = m.tun && x > m.tun[0] - 10 && x < m.tun[1];   // a careful driver: no wheelie into the tunnel
  if (W.air.on && W.air.t > 0.12) { const tgt = Math.round((a - sl) / 6.283) * 6.283 + sl, e = a + w * 0.3 - tgt; I.gas = e < -0.12; I.brake = e > 0.12; }
  else { const d = a - sl, dw = d - Math.round(d / 6.283) * 6.283; I.brake = false; I.gas = dw < (intun ? 0.04 : 0.35); } };"""
# GS-1.7: drive through one section of the Stunt-Piste (the first of its kind), or a Supersprung without any input in the air
WT_MODUL = """([veh, diff, typ, frei]) => { const W = window.__wt, I = W.inp; W.freeze(true); W.SET.diff = diff; W.SET.real = 40; W.select(veh, 'stunt'); W.start();
  W.H(8000); const m = W.mods.find(q => q.t === typ); if (!m) return {fehlt: 1};
  W.place(m.x0 + 0.5, 0, 12, 0, 0, 0); const n0 = W.log.length;
  W.sim(45, () => { if (frei) { I.gas = W.B.x < m.sj.x; I.brake = false; } else __bot(W, I); return W.B.x > m.x1 + 3 || W.state !== 'play'; });
  I.gas = I.brake = false; return {state: W.state, durch: W.B.x > m.x1 + 3, rettung: W.nRescue, ids: W.log.slice(n0).map(e => e.id).join(',')}; }"""
WT_MODULE = ("wheelie", "kickers", "loop", "dloop", "wall", "halfpipe", "stairs", "gaps", "dropin", "whoops", "tunnel", "tramp", "coinarcs", "super",
             "spring", "crumble", "rings", "rocks", "ice", "mud", "boss")        # GS-1.10
WT_MUSS = {"spring": "spring", "crumble": "crumble", "rings": "ring", "boss": "boss"}   # the stunt a clean run through the section must bring
# GS-1.10: worlds, zones, rings, bridge, boulders, chase
WT_WELT = """() => { const W = window.__wt, I = W.inp, r = {}; W.freeze(true); W.SET.diff = 1; W.SET.real = 40; W.applyPhys(); I.gas = I.brake = false;
  W.select('truck', 'stunt'); W.start(); W.H(7000);
  r.welten = W.laps.map(l => l.th).slice(0, 6).join(''); r.weltLang = Math.max(...W.laps.slice(1, 8).map((l, i) => l.x0 - W.laps[i].x0));
  const b = W.bosses.map(q => q.x0); r.boss = b.length; r.bossAbst = b.slice(1).map((x, i) => Math.round(x - b[i]));
  r.zonen = [...new Set(W.zones.map(z => z.t))].sort().join(','); r.sortiert = W.zones.every((z, i) => !i || z.x0 >= W.zones[i - 1].x1); r.ringe = W.rings.length;
  const rg = W.rings[0]; W.place(rg.x - 2.5, 0, 14, 0, 0, 0); const y0 = W.B.y; W.place(rg.x - 2.5, rg.y - 0.4 - y0, 14, 2, 0, 0); W.sim(0.5); r.ring = W.log.some(e => e.id === 'ring');
  W.start(); W.H(7000); let m = W.mods.find(q => q.t === 'crumble'); W.place((m.br.r[0] + m.br.r[1]) / 2, 0, 0, 0, 0, 0); W.sim(4); r.bruecke = W.nRescue >= 1 && W.state === 'play';
  W.start(); W.H(7000); m = W.mods.find(q => q.t === 'rocks'); W.place(m.x0 + 12, 0, 12, 0, 0, 0); W.setNitro(100); W.sim(0.2); W.sim(6, () => { I.gas = true; if (!W.nitroOn && W.nitro >= 30) W.fireNitro(); if (!W.nitroOn) W.setNitro(100); return W.log.some(e => e.id === 'smash'); });
  I.gas = false; r.fels = W.log.some(e => e.id === 'smash') && W.state === 'play';
  for (const d of [0, 1]) { W.SET.diff = d; W.applyPhys(); W.start(); W.H(3000); m = W.mods.find(q => q.t === 'boss'); W.place(m.boss[0] + 4, 0, 0, 0, 0, 0); W.sim(9, () => W.state !== 'play');
    r['jagd' + d] = W.state + ':' + W.log.filter(e => /boss/.test(e.id)).map(e => e.id).join(','); }
  W.SET.diff = 1; W.applyPhys();
  const hf = () => { W.select('truck', 'hills'); W.start(); W.place(1900, 0, 0, 0, 0, 0); W.snap(); W.sim(0.6); return JSON.stringify([W.zones, W.rings.map(q => [q.x, q.y]), W.trig.map(q => q.x), W.bosses.map(q => [q.x0, q.x1, q.th])]); };
  const h1 = hf(), h2 = hf(); r.huegelGleich = h1 === h2; r.huegelZonen = W.zones.length; r.huegelBoss = W.bosses.length ? W.bosses[0].x0 : 0; r.huegelWelt = [0, 600, 1100, 1600, 2100, 2600].map(x => W.worldAt(x)).join('');
  localStorage.setItem('kv-game-wobbly-truck-best-stunt2-truck', '7777'); W.select('truck', 'stunt'); W.menu(); const e = document.querySelector('em[data-best=stunt]'); r.alt = e ? e.textContent : '';
  localStorage.removeItem('kv-game-wobbly-truck-best-stunt2-truck'); return r; }"""
WT_RUN = """([veh, trk, scen, diff]) => { const W = window.__wt, I = W.inp; W.freeze(true); W.SET.diff = diff == null ? 1 : diff; W.select(veh, trk); W.start();
  const r = {state0: W.state}; I.gas = I.brake = I.trick = false;
  if (scen === 'fahren') { W.place(5, 0, 0, 0, 0, 0); W.sim(1.5, () => { __bot(W, I); }); r.dx = W.B.x - 5; }
  if (scen === 'salto') { W.place(8, 9, 9, 6, 0, 0);          // in the air: lean back until one turn, then land level
    W.sim(3.5, () => { const a = W.B.a, w = W.B.w; I.gas = W.air.on && a + w * 0.3 < 5.98; I.brake = W.air.on && !I.gas && w > 2.5; }); }
  if (scen === 'wheelie') { W.place(5, 0, 0, 0, 0, 0); W.sim(3, () => { I.gas = W.B.a < 0.45; }); I.gas = false; W.sim(1.5); }
  if (scen === 'looping') { const L = W.loops[0]; W.place(L.cx - 60, 0, 6, 0, 0, 0); W.sim(10, () => { __bot(W, I); }); r.x = W.B.x - L.cx; }
  if (scen === 'langsam') { const L = W.loops[0]; W.place(L.cx - 12, 0, 8, 0, 0, 0); W.sim(25, () => { __bot(W, I); }); r.x = W.B.x - L.cx; }
  if (scen === 'sturz') { W.place(8, 6, 6, 0, Math.PI, 0); W.sim(4); }
  if (scen === 'schief') { W.place(8, 8, 9, 6, 0.9, 2.5); W.sim(5); }     // Einfach: crooked jump, no input -> lands level by itself
  if (scen === 'halbsalto') { W.place(8, 9, 9, 6, 0, 0); W.sim(5, () => { I.gas = W.air.on && W.B.a < 4.0; }); }   // tilt, let go, assist finishes
  if (scen === 'superman') { W.place(8, 8, 9, 6, 0, 0); W.sim(5, () => { I.trick = true; }); }                      // ★ held into the landing
  I.gas = I.brake = I.trick = false; r.state = W.state; r.ids = W.log.map(e => e.id); return r; }"""


# GS-1.8: nitro. Two identical runs on the flat start of the hills, one with a boost: faster, same fuel, the bar is used up
WT_NITRO = """() => { const W = window.__wt, I = W.inp, r = {}; W.freeze(true); W.SET.diff = 1; W.SET.real = 40;
  for (const mit of [0, 1]) { W.select('truck', 'hills'); W.start(); W.place(5, 0, 0, 0, 0, 0); I.gas = true; W.sim(1.0);
    if (mit) { W.setNitro(10); r.zuwenig = W.fireNitro(); W.setNitro(100); r.zuendet = W.fireNitro(); }
    W.sim(1.0); r['v' + mit] = Math.hypot(W.B.vx, W.B.vy); r['sprit' + mit] = W.fuel; r['x' + mit] = W.B.x; if (mit) { r.rest = W.nitro; W.sim(3, () => !W.nitroOn); r.leer = W.nitro; r.aus = !W.nitroOn; r.teile = W.parts; } }
  I.gas = false; r.log = W.log.some(e => e.id === 'nitro'); return r; }"""
# GS-1.9: ghost. A run of some seconds ends (crash), the next run has its ghost; a worse run does not replace it
WT_GEIST = """([veh, trk]) => { const W = window.__wt, I = W.inp, r = {}, K = 'kv-game-wobbly-truck-ghost-';
  const lauf = (sek) => { W.start(); W.place(5, 0, 0, 0, 0, 0); W.sim(sek, () => { __bot(W, I); }); const x = W.B.x; I.gas = I.brake = false; W.crash(); W.sim(4, () => W.state === 'over'); return x; };
  const keys = () => Object.keys(localStorage).filter(k => k.startsWith(K));
  W.freeze(true); W.SET.diff = 1; W.SET.real = 40; W.SET.ghost = 1; W.SET.ghostHills = 1; keys().forEach(k => localStorage.removeItem(k)); W.select(veh, trk);
  const a = []; for (let i = 0; i < 400; i++) a.push(Math.round(i * 31.3), Math.round(Math.sin(i) * 400), Math.round(i * 5 - 300)); const d = W.gDec(W.gEnc(a));
  r.codec = d.n === 400 && Math.abs(d.x[399] - a[1197] * .05) < .01 && Math.abs(d.y[200] - a[601] * .05) < .01 && Math.abs(d.a[399] - a[1199] * .02) < .01;
  W.start(); r.ohne = W.ghost === null; r.x1 = lauf(6); r.s1 = W.score(); r.over = W.state; r.seed1 = W.seed;
  r.keys = keys(); r.len = r.keys.length ? localStorage.getItem(r.keys[0]).length : 0;
  W.start(); r.g = W.ghost; r.seed2 = W.seed; const p = W.ghostAt(3), q = W.ghostAt(0); r.p = !!(p && p.x > 8 && p.x < r.x1 + 1 && q && Math.abs(q.x - 3) < 0.6);
  lauf(2); r.s2 = W.score(); W.start(); r.bleibt = !!(W.ghost && W.ghost.s === r.s1);                      // a worse run: the ghost stays
  lauf(9); r.s3 = W.score(); W.start(); r.besser = !!(W.ghost && W.ghost.s === r.s3 && r.s3 > r.s1);       // a better run replaces it
  W.SET.ghost = 0; W.start(); r.aus = W.ghost === null; W.SET.ghost = 1;
  W.SET.diff = 0; W.applyPhys(); W.start(); r.andere = W.ghost === null; W.SET.diff = 1; W.applyPhys();   // another difficulty has its own ghost
  localStorage.setItem(r.keys[0], '{"v":1,"s":5,"seed":7,"d":"###kaputt###"}'); W.start(); r.kaputt = W.ghost === null && W.state === 'play';
  localStorage.setItem(r.keys[0], 'x'); W.start(); r.kaputt = r.kaputt && W.ghost === null && W.state === 'play';
  const alt = Storage.prototype.setItem; Storage.prototype.setItem = () => { throw new Error('QuotaExceededError'); };    // storage full
  try { lauf(4); r.voll = W.state === 'over'; } catch (e) { r.voll = false; r.vollFehler = String(e); } Storage.prototype.setItem = alt;
  keys().forEach(k => localStorage.removeItem(k)); return r; }"""
WT_GEIST_HUEGEL = """() => { const W = window.__wt, I = W.inp, r = {}; W.freeze(true); W.SET.diff = 1; W.SET.ghost = 1; W.SET.ghostHills = 1; W.select('truck', 'hills');
  W.start(); W.place(5, 0, 0, 0, 0, 0); W.sim(6, () => { I.gas = W.B.a < 0.3; }); I.gas = false; W.crash(); W.sim(4, () => W.state === 'over'); r.seed1 = W.seed; r.h1 = W.H(300);
  W.start(); r.seed2 = W.seed; r.h2 = W.H(300); r.geist = !!W.ghost;
  W.SET.ghostHills = 0; const s = new Set(); for (let i = 0; i < 4; i++) { W.start(); s.add(W.seed); r.ohne = W.ghost === null; } r.neu = s.size > 1; W.SET.ghostHills = 1;
  W.menu(); r.zeile = !!document.getElementById('ghostHills'); return r; }"""
WT_KNOEPFE = """() => { const b = id => { const e = document.getElementById(id), r = e.getBoundingClientRect(); return getComputedStyle(e).display === 'none' ? null : [r.left, r.top, r.right, r.bottom]; };
  const n = b('nitroP'), out = []; if (!n) return ['fehlt']; if (n[2] - n[0] < 44 || n[3] - n[1] < 44) out.push('kleiner als 44 px');
  if (n[0] < 0 || n[1] < 0 || n[2] > innerWidth || n[3] > innerHeight) out.push('ausserhalb');
  for (const id of ['gasP', 'brakeP', 'trickP', 'backLink', 'setBtn', 'muteBtn', 'restartBtn']) { const o = b(id); if (o && n[0] < o[2] && o[0] < n[2] && n[1] < o[3] && o[1] < n[3]) out.push('überdeckt ' + id); }
  return out; }"""


def wobbly_pruefen(br, base, fehler, bilder):
    """Wobbly Truck: both vehicles on both tracks, a flip and a wheelie are detected, the loop works on Normal and is no trap,
    settings are saved (and «Standard» resets them), the best score is kept per track and vehicle"""
    d = "kv-wobbly-truck"
    for name, vp, mobil in (("Handy", {"width": 390, "height": 844}, True), ("PC", {"width": 1280, "height": 800}, False)):
        ctx = br.new_context(viewport=vp, is_mobile=mobil, has_touch=mobil, device_scale_factor=1)
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
        pg = ctx.new_page()
        fe = []
        pg.on("pageerror", lambda e, fe=fe: fe.append(str(e)[:300]))
        ok = []
        try:
            pg.goto(f"{base}/g/{d}/index.html?test=1", wait_until="load", timeout=30000)
            pg.wait_for_timeout(400)
            pg.evaluate("() => {" + WT_BOT + "}")
            for veh in ("truck", "bike"):
                for trk in ("hills", "stunt"):
                    r = pg.evaluate(WT_RUN, [veh, trk, "fahren"])
                    if r["state0"] != "play" or r["state"] != "play" or r["dx"] < 5:
                        fehler.append(f"{d} {name}: {veh}/{trk} startet oder fährt nicht ({r})")
            for veh, trk, scen, want in (("truck", "hills", "salto", "backflip"), ("bike", "stunt", "salto", "backflip"),
                                         ("bike", "stunt", "wheelie", "wheelie"), ("truck", "stunt", "looping", "loop"),
                                         ("bike", "stunt", "looping", "loop")):
                r = pg.evaluate(WT_RUN, [veh, trk, scen])
                if want not in r["ids"] or r["state"] != "play":
                    fehler.append(f"{d} {name}: {veh}/{trk} {scen}: «{want}» nicht erkannt ({r['state']}, {r['ids']})")
                else:
                    ok.append(f"{scen}-{veh}")
            for veh, trk, scen, want in (("truck", "hills", "schief", "bigair"), ("bike", "stunt", "schief", "bigair"),
                                         ("truck", "stunt", "halbsalto", "backflip"), ("bike", "hills", "halbsalto", "backflip"),
                                         ("bike", "stunt", "superman", "superman")):
                r = pg.evaluate(WT_RUN, [veh, trk, scen, 0])          # difficulty «Einfach»: automatic air control
                if want not in r["ids"] or r["state"] != "play":
                    fehler.append(f"{d} {name}: Einfach {veh}/{trk} {scen}: «{want}» / Landung ohne Sturz fehlt ({r['state']}, {r['ids']})")
                else:
                    ok.append(f"einfach-{scen}-{veh}")
            # MoveEye's floating «✕ Zurück» (#mw-back) would cover the Brake pedal: the game hides it (own header link)
            if pg.evaluate("() => { const b = document.getElementById('mw-back'); return !b || getComputedStyle(b).display !== 'none'; }"):
                fehler.append(f"{d} {name}: schwebender Zurück-Knopf nicht ausgeblendet (überdeckt die Bremse)")
            for veh in ("truck", "bike"):           # too slow for the loop: fall off or pass behind it, never stuck in it
                r = pg.evaluate(WT_RUN, [veh, "stunt", "langsam"])
                if r["state"] == "play" and r["x"] < 15:
                    fehler.append(f"{d} {name}: {veh} bleibt beim Looping hängen ({r})")
            r = pg.evaluate(WT_RUN, ["bike", "stunt", "sturz"])  # upside down onto the head: crash, then game over with a best score
            best = pg.evaluate("() => localStorage.getItem('kv-game-wobbly-truck-best-stunt3-bike')")
            if r["state"] != "over" or not best:
                fehler.append(f"{d} {name}: Sturz / Rekord je Strecke und Fahrzeug fehlt ({r['state']}, {best})")
            if mobil:   # GS-1.7: every section drivable (Einfach and Normal, both vehicles), Supersprung on Einfach without input
                nm = 0
                for veh in ("truck", "bike"):
                    for diff in (0, 1):
                        for typ in WT_MODULE:
                            r = pg.evaluate(WT_MODUL, [veh, diff, typ, False])
                            if r.get("fehlt") or r["state"] != "play" or not r["durch"] or r["rettung"] or (typ in WT_MUSS and WT_MUSS[typ] not in r["ids"].split(",")):
                                fehler.append(f"{d} {name}: Abschnitt {typ} mit {veh} auf {['Einfach', 'Normal'][diff]} nicht befahrbar ({r})")
                            else:
                                nm += 1
                    r = pg.evaluate(WT_MODUL, [veh, 0, "super", True])
                    if r.get("state") != "play" or "super" not in r.get("ids", ""):
                        fehler.append(f"{d} {name}: Supersprung mit {veh} auf Einfach ohne Eingabe nicht gelandet ({r})")
                    else:
                        ok.append(f"supersprung-frei-{veh}")
                ok.append(f"{nm}/{2 * 2 * len(WT_MODULE)} Abschnitte")
                # the old Stunt-Piste record stays visible («alte Strecke»), the new course has its own slot
                txt = pg.evaluate("""() => { localStorage.setItem('kv-game-wobbly-truck-best-stunt-bike', '8339'); __wt.select('bike', 'stunt'); __wt.menu();
                    const e = document.querySelector('em[data-best=stunt]'); return e ? e.textContent : ''; }""")
                if "8339" not in txt:
                    fehler.append(f"{d} Handy: alter Rekord der Stunt-Piste wird nicht gezeigt ({txt!r})")
            # GS-1.8 nitro: stunts fill it, the boost is faster, costs no extra fuel, does not fire below the minimum
            r = pg.evaluate(WT_RUN, ["truck", "hills", "salto"])
            if not pg.evaluate("() => __wt.nitro > 5"):
                fehler.append(f"{d} {name}: ein Salto füllt das Nitro nicht")
            r = pg.evaluate(WT_NITRO)
            if r["zuwenig"] or not r["zuendet"] or not r["log"] or r["v1"] < r["v0"] + 2 or abs(r["sprit1"] - r["sprit0"]) > 0.01 or r["leer"] > 0.5 or not r["aus"] or r["teile"] > 260:
                fehler.append(f"{d} {name}: Nitro (zündet, schneller, kein Sprit extra, leer, Partikel begrenzt) stimmt nicht ({r})")
            else:
                ok.append("nitro")
            r = pg.evaluate(WT_WELT)                 # GS-1.10 worlds, new elements, chase
            gut = (r["welten"].startswith("01234") and r["weltLang"] < 1000 and r["boss"] >= 4 and all(850 <= x <= 1500 for x in r["bossAbst"])
                   and r["zonen"] == "ice,mud,spring" and r["sortiert"] and r["ringe"] >= 6 and r["ring"] and r["bruecke"] and r["fels"]
                   and r["jagd0"].startswith("play:") and "bosspush" in r["jagd0"] and r["jagd1"].split(":")[0] in ("crash", "over")
                   and r["huegelGleich"] and r["huegelZonen"] >= 3 and r["huegelBoss"] == 1000 and r["huegelWelt"] == "523401" and "7777" in r["alt"])
            if not gut:
                fehler.append(f"{d} {name}: Welten / neue Elemente / Verfolgung stimmen nicht ({r})")
            else:
                ok.append("welten")
            for veh, trk in (("truck", "stunt"), ("bike", "hills")):      # GS-1.9 ghost of the best run
                r = pg.evaluate(WT_GEIST, [veh, trk])
                gut = (r["codec"] and r["ohne"] and r["over"] == "over" and len(r["keys"]) == 1 and 40 < r["len"] <= 18300 and r["g"] and r["seed1"] == r["seed2"]
                       and r["p"] and r["bleibt"] and r["besser"] and r["aus"] and r["andere"] and r["kaputt"] and r["voll"])
                if not gut:
                    fehler.append(f"{d} {name}: Geisterfahrer {veh}/{trk} stimmt nicht ({r})")
                else:
                    ok.append(f"geist-{veh}")
            if mobil:   # the hills of the best run come back with the same seed (only without ?test=1: there the seed is fixed anyway)
                pg2 = ctx.new_page()
                pg2.on("pageerror", lambda e, fe=fe: fe.append(str(e)[:300]))
                pg2.goto(f"{base}/g/{d}/index.html", wait_until="load", timeout=30000)
                pg2.wait_for_timeout(300)
                r = pg2.evaluate(WT_GEIST_HUEGEL)
                if r["seed1"] != r["seed2"] or abs(r["h1"] - r["h2"]) > 1e-9 or not r["geist"] or not r["ohne"] or not r["neu"] or not r["zeile"]:
                    fehler.append(f"{d} Handy: Hügel der Bestfahrt / neue Hügel ohne Geist stimmt nicht ({r})")
                else:
                    ok.append("geist-hügel")
                pg2.evaluate("() => Object.keys(localStorage).filter(k => k.includes('-ghost-')).forEach(k => localStorage.removeItem(k))")
                pg2.close()
            if mobil:   # the trick button is there for the motorbike while playing
                pg.evaluate("() => { __wt.select('bike', 'stunt'); __wt.start(); }")
                if not pg.locator("#trickP").is_visible():
                    fehler.append(f"{d} Handy: Trick-Knopf fehlt beim Motorrad")
                for quer in (False, True):      # GS-1.8: the nitro button (portrait and landscape) is big enough and covers nothing
                    pg.set_viewport_size({"width": 844, "height": 390} if quer else vp)
                    pg.wait_for_timeout(150)
                    kn = pg.evaluate(WT_KNOEPFE)
                    if kn:
                        fehler.append(f"{d} Handy{' quer' if quer else ''}: Nitro-Knopf: {', '.join(kn)}")
                pg.evaluate("() => { __wt.freeze(true); __wt.setNitro(100); }")
                pg.locator("#nitroP").tap()
                if not pg.evaluate("() => __wt.nitroOn"):
                    fehler.append(f"{d} Handy: Tipp auf den Nitro-Knopf zündet nicht")
                else:
                    ok.append("nitro-knopf")
            # settings: saved in localStorage, «Standard» resets
            pg.evaluate("() => { __wt.freeze(false); __wt.showSettings(); }")
            pg.locator("[data-diff='2']").click()
            pg.locator("#s_real").fill("80")
            pg.locator("#s_shake").uncheck()            # GS-1.8: «Bildwackeln» and «Effekte»
            pg.locator("[data-fx='0']").click()
            s = pg.evaluate("() => JSON.parse(localStorage.getItem('kv-game-wobbly-truck-settings') || '{}')")
            if s.get("shake") != 0 or s.get("fx") != 0:
                fehler.append(f"{d} {name}: «Bildwackeln» / «Effekte» nicht gespeichert ({s})")
            if s.get("diff") != 2 or s.get("real") != 80:
                fehler.append(f"{d} {name}: Einstellungen nicht gespeichert ({s})")
            pg.locator("#resetBtn").click()
            s = pg.evaluate("() => JSON.parse(localStorage.getItem('kv-game-wobbly-truck-settings') || '{}')")
            if s.get("diff") != 1 or s.get("real") != 40 or s.get("shake") != 1 or s.get("fx") != 1:
                fehler.append(f"{d} {name}: «Standard» setzt nicht zurück ({s})")
            if bilder:
                pg.screenshot(path=os.path.join(bilder, f"spiel_{d}_einstellungen_{'handy' if mobil else 'pc'}.png"))
        except Exception as e:
            fehler.append(f"{d} {name}: {e.__class__.__name__}: {str(e)[:200]}")
        for x in fe:
            fehler.append(f"{d} {name}: JavaScript: {x}")
        print(f"{d:<20} {name:<6} Stunts/Looping: {', '.join(ok) or '-'}", flush=True)
        ctx.close()


# «Was nun?» (eigenes Spiel, Bilder-Rätsel): mit ?test=1 gibt es window.__wn (Zustand, nächste richtige Stelle, Tipp-Flächen
# in Bildschirm-Pixeln, «richtiger Moment»); Bewegungen laufen 6-mal schneller. Getippt wird echt (Touch bzw. Maus).
# Je Bild: lustige falsche Stellen (kosten nichts), das Geheimnis, eine Sackgasse (spult genau einen Schritt zurück),
# ein falscher Moment, der Tipp-Knopf (Gegend pulsiert, höchstens 1 Stern) und die ganze Lösung bis zum Sternebild.
WN = {
    "garten": {"gags": ["hahn", "vogel", "apfel", "sonne", "wolke", "maulwurf", "igel", "sprenger", "krone"], "geheim": "busch", "sack": ["knoten", "hahn"]},
    "zeltplatz": {"gags": ["zelt", "tasse", "feuer", "fahne", "vogel", "rucksack", "tanne", "sonne", "kessel"], "geheim": "stiefel", "sack": ["holz", "zuendholz"], "zeit": "zuendholz"},
    "alp": {"gags": ["horn", "kuh", "kraehe", "tuer", "kamin", "kanne", "edelweiss", "sonne"], "geheim": "gipfel", "sack": ["kaese"]},
    "werkstatt": {"gags": ["schublade", "robo", "hebel", "radio", "stock", "werkzeug", "fenster", "lampe"], "geheim": "mausloch",
                  "sack": ["magnet", "schublade", "schublade", "robo", "hebel"], "zeit": "magnet"},
    "kueche": {"gags": ["maus", "katze", "glocke", "uhr", "mond", "toaster", "besen", "napf"], "geheim": "schrank", "sack": ["wecker"], "zeit": "maus"},
}
# ab Bild 6 (GS-1.12): Dinge mitnehmen, kombinieren, an einer Stelle benutzen; zwei Ansichten; zwei Lösungswege; Zeit.
# gags: lustige Stellen («!x» = neutrale Stelle wie die Tür zwischen zwei Ansichten); sack: je Sackgasse zuerst der Lösung
# folgen, bis «vor» (JavaScript über den Zustand s) stimmt, dann «tu» (["s", Stelle] oder ["p", Ding in der Leiste]) - der
# letzte Tipp davon muss genau einen Schritt zurückspulen, mit allem, was in der Leiste war.
WN2 = {
    "weiher": {"gags": ["mann", "axt", "haus", "tanne", "mond", "boot", "laterne", "schnee", "feuer"], "geheim": "loch",
               "sack": [{"vor": "s.tasche.includes('eimer_heiss')", "tu": [["p", "eimer_heiss"], ["s", "mann"]]}]},
    "dachboden": {"gags": ["schirm", "geist", "wanne", "luke", "affe", "lampe", "wimpel", "koffer", "pferd"], "geheim": "bildnis",
                  "sack": [{"vor": "true", "tu": [["s", "kissen"]]}]},
    "leuchtturm": {"gags": ["lampe", "tuer", "tuempel", "schiff", "glocke", "fahne", "klippen", "fenster", "moewe", "wolke"], "geheim": "krake",
                   "sack": [{"vor": "s.tuer", "tu": [["s", "rad"], ["s", "rad"], ["s", "tuer"]]}]},
    "museum": {"gags": ["krone", "sockel", "ruestung", "heizung", "bild1", "kamera", "fenster", "!tuer", "waechter", "schirm", "kaffee", "wuhr", "brett", "!tuer2"], "geheim": "helm",
               "sack": [{"vor": "true", "tu": [["s", "lichtsch"]]}, {"vor": "s.sicht === 'wache' && s.tasche.includes('oel')", "tu": [["s", "hebel"]]}]},
    "uhrturm": {"gags": ["kuckuck", "luecke", "ra", "trommel", "pendel", "riesen", "blatt", "luke", "gewicht"], "geheim": "spinne",
                "sack": [{"vor": "s.gewicht === 'oben' && s.rad === 'drin'", "tu": [["s", "pendel"]]}]},
}
# ab Bild 11 (GS-1.16): mehrere Räume («r:id» = Stelle im Raum r; das Spiel liefert die Tür dorthin), Notizbuch, Bestzeit,
# Zeitdruck. sack-Einträge: art «sack» (Sackgasse, spult genau einen Schritt zurück, Standard), «fehl» (ein Fehlversuch,
# nichts spult) oder «zeit» (die Zeit läuft ab: vorspulen, dann spult das Bild zum Haltepunkt zurück, alles Erreichte bleibt
# bis auf die Felder in «frei»); «spulen» = so viele Sekunden vorher vorspulen, «warn» = [Sekunden, Text der Warnung].
# notizen: was nach dem ersten Durchgang (Weg 1) im Notizbuch stehen muss.
WN3 = {
    "uboot": {"gags": ["0:kapitaen", "0:rad", "0:bullauge", "0:sw1", "0:pegel", "1:tuch", "1:torpedo", "1:feuer", "1:matrose", "1:bug", "1:leck",
                       "2:kaputt", "2:gen", "2:ente", "2:werkzeug", "2:pumpe"], "geheim": "0:sehrohr", "notizen": ["zettel", "tiefe"],
              "sack": [{"art": "zeit", "vor": "true", "warn": ["(66 - (s.w0 + 0.45 * (__wn.zeit() - s.wt))) / 0.45", "Achtung|Alarm"], "spulen": 200, "frei": ["w0", "wt", "warn"], "behalten": "s.w0 === 40 && s.leck"},
                       {"vor": "true", "tu": [["g", 0], ["s", "hebel"]]}, {"vor": "true", "tu": [["g", 0], ["s", "luke"]]}]},
    "bahnhof": {"gags": ["0:uhr", "0:reisender", "0:automat", "0:taube", "0:korb", "0:schranke", "0:katze", "0:tuer",
                         "1:telefon", "1:fenster", "1:kocher", "1:muetze", "1:buch", "1:gleisbild"], "geheim": "0:laterne", "notizen": ["fahrplan", "gelb", "gleise"],
                "sack": [{"art": "zeit", "vor": "s.auf", "warn": ["s.frist - (__wn.zeit() - s.ab) - 60", "pfeift"], "spulen": 260, "frei": ["ab", "frist", "warn"], "behalten": "s.auf && s.frist === 100"},
                         {"vor": "s.rohr === 'hebel'", "tu": [["g", 1], ["s", "signal"]]}, {"vor": "s.w1", "tu": [["g", 1], ["s", "signal"]]}]},
    "sternwarte": {"gags": ["uhr", "spalt", "astronom", "fernglas", "kugel", "papagei", "katze", "rohr"], "geheim": "fenster", "notizen": ["karte", "schatten", "tagebuch"],
                   "sack": [{"vor": "s.okular === 'drin'", "tu": [["s", "klappe"], ["s", "lampe"]]},
                            {"art": "fehl", "vor": "s.klappe && s.dir === 1 && s.alt === 1", "spulen": 40, "tu": [["s", "kuppelrad"], ["s", "rohr"]]}]},
    "burg": {"gags": ["0:fackel", "0:hellebarde", "0:bruecke", "0:loch", "0:winde", "1:glocke", "1:rabe", "1:kugeln", "1:fenster", "1:seil",
                      "2:fass", "2:schinken", "2:kerze", "2:ratte", "2:gitter", "3:baecker", "3:hbruecke", "3:frosch", "3:kette", "3:schwan"],
             "geheim": "3:nebel", "notizen": ["tafel", "kette"],
             "sack": [{"vor": "s.tafel", "tu": [["g", 0], ["s", "riegel"]]}, {"vor": "s.tafel", "tu": [["g", 1], ["s", "kanone"]]}]},
    "erfinder": {"gags": ["start", "eimer", "wippe", "kuckuck", "knopf2", "ballon", "kroneRegal", "erfinder", "turbo", "badeente", "luecke", "giess", "windrad", "lampe", "kessel"],
                 "geheim": "glas", "notizen": ["plan", "kessel"], "sack": [{"vor": "s.apfel && !s.kessel", "tu": [["s", "start"]]}]},
}
WN_ALT2 = ('{"sterne":{"garten":3,"zeltplatz":3,"alp":3,"werkstatt":3,"kueche":2,"weiher":3,"dachboden":2,"leuchtturm":3,"museum":3,"uhrturm":2},'
           '"geheim":{"garten":1,"alp":1,"weiher":1,"museum":1},"meister":{"museum":1},"stumm":false}')   # ein Spielstand aus 3.76.1 (GS-1.14, 10 Bilder)
WN_GROSS = {"an": False}      # --gross: der Zufalls-Lauf macht 300 statt 60 Tipps je Bild
WN_ALT = '{"sterne":{"garten":3,"zeltplatz":2,"alp":3,"werkstatt":1,"kueche":2},"geheim":{"garten":1,"alp":1},"stumm":false}'   # ein Spielstand aus 3.73.0 (GS-1.11)
WN_Z = "() => ({z: JSON.stringify(Object.assign({}, __wn.S.zustand, {warn: 0})), raum: __wn.S.zustand.raum, fehler: __wn.S.fehler, tipp: __wn.S.tipp, spul: __wn.S.spul, fertig: __wn.S.fertig, next: (__wn.next ? __wn.next() : __wn.naechster()), tasche: (__wn.S.zustand.tasche || []).join(','), wahl: __wn.S.wahl})"


def wasnun_pruefen(br, pw, base, fehler, bilder):
    d = "wasnun"
    url = f"{base}/g/{d}/index.html?test=1"

    def seite(ctx, name):
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) else r.abort())
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: fehler.append(f"{d} {name}: JavaScript: {str(e)[:300]}"))
        pg.on("console", lambda m: fehler.append(f"{d} {name}: console.error: {m.text[:200]}") if m.type == "error" else None)
        pg.goto(url, wait_until="load", timeout=30000)
        pg.wait_for_function("() => window.__wn && document.querySelectorAll('#karten .karte').length > 0", timeout=10000)
        return pg

    def bild(pg, was, name):
        if bilder:
            pg.wait_for_timeout(250)
            pg.screenshot(path=os.path.join(bilder, f"wasnun_{was}_{name}.png"))

    def frei(pg):
        pg.wait_for_function("() => __wn.frei()", timeout=20000)

    def tippe(pg, touch, sid, wann="gut", name=""):
        """eine Stelle wirklich antippen (wann: 'gut' = richtiger Moment abwarten, 'schlecht' = falschen, '' = sofort)"""
        frei(pg)
        if wann:
            pg.wait_for_function(f"id => __wn.frei() && __wn.{wann}(id)", arg=sid, timeout=20000, polling=40)
        st = next((x for x in pg.evaluate("() => __wn.stellen()") if x["id"] == sid), None)
        if not st or st["x"] is None:
            fehler.append(f"{d} {name}: Stelle «{sid}» ist nicht antippbar"); return False
        (pg.touchscreen.tap if touch else pg.mouse.click)(st["x"], st["y"])
        pg.wait_for_timeout(30)
        frei(pg)
        return True

    def groessen(pg, name, sz):
        for x in pg.evaluate("() => __wn.stellen()"):
            if x["w"] < 43.9 or x["h"] < 43.9:
                fehler.append(f"{d} {name}: {sz} Stelle «{x['id']}» nur {x['w']:.0f} × {x['h']:.0f} px (mindestens 44)")
            if x["x"] is None:
                fehler.append(f"{d} {name}: {sz} Stelle «{x['id']}» ist ganz verdeckt")

    def loese(pg, touch, name, sz, mitte="", falsch=""):
        """der Lösung folgen bis zum Sternebild; falsch: bei dieser Stelle zuerst einmal im falschen Moment tippen"""
        n = 0
        while n < 14:
            z = pg.evaluate(WN_Z)
            if z["fertig"]:
                break
            if touch:
                groessen(pg, name, sz)
            if falsch and z["next"] == falsch:
                tippe(pg, touch, falsch, "schlecht", name)
                z2 = pg.evaluate(WN_Z)
                if z2["fehler"] != z["fehler"] + 1 or z2["z"] != z["z"]:
                    fehler.append(f"{d} {name}: {sz} falscher Moment bei «{falsch}» zählt nicht als ein Fehlversuch ohne Verlust ({z2})")
                falsch = ""
                continue
            if not tippe(pg, touch, z["next"], "gut", name):
                return False
            z2 = pg.evaluate(WN_Z)
            if z2["z"] == z["z"] and not z2["fertig"]:
                fehler.append(f"{d} {name}: {sz} Schritt «{z['next']}» bringt nichts ({pg.inner_text('#text')[:80]})"); return False
            if z2["fehler"] != z["fehler"]:
                fehler.append(f"{d} {name}: {sz} richtiger Schritt «{z['next']}» zählt als Fehlversuch")
            n += 1
            if mitte and n == 2:
                bild(pg, mitte, name)
        try:
            pg.wait_for_selector("#ende:not([hidden]) .gs", timeout=8000)
        except Exception:
            fehler.append(f"{d} {name}: {sz} nach {n} Schritten kein Sternebild (nicht lösbar?)"); return False
        if mitte and not 4 <= n <= 8:               # the clean run from the start
            fehler.append(f"{d} {name}: {sz} hat {n} Schritte (soll 4 bis 8)")
        return True

    def sterne(pg):
        return pg.locator("#ende .gs svg.an").count()

    # ---- ab Bild 6: Dinge in der Leiste -------------------------------------------------------------------------------------
    def platz(pg, touch, did, name=""):
        frei(pg)
        p = next((x for x in pg.evaluate("() => __wn.plaetze()") if x["id"] == did), None)
        if not p:
            fehler.append(f"{d} {name}: «{did}» liegt nicht in der Leiste"); return False
        if p["w"] < 43.9 or p["h"] < 43.9:
            fehler.append(f"{d} {name}: Platz von «{did}» nur {p['w']:.0f} × {p['h']:.0f} px")
        (pg.touchscreen.tap if touch else pg.mouse.click)(p["x"], p["y"])
        pg.wait_for_timeout(30)
        frei(pg)
        return True

    def gehe(pg, touch, raum, name=""):
        """über die Türen in den Raum «raum» (False, wenn er gerade nicht erreichbar ist)"""
        for _ in range(8):
            z = pg.evaluate(WN_Z)
            if z["raum"] is None or z["raum"] == raum:
                return True
            tid = pg.evaluate("r => __wn.tuer(r)", raum)
            st = next((x for x in pg.evaluate("() => __wn.stellen()") if x["id"] == tid), None)
            if not st or st["x"] is None:
                return False
            tippe(pg, touch, tid, "", name)
        return False

    def gag_teil(g):
        frei_, g = g.startswith("!"), g.lstrip("!")
        r, _, sid = g.rpartition(":")
        return frei_, (int(r) if r else None), sid

    def gag_tippe(pg, touch, name, sz, g, wo):
        """eine lustige Stelle antippen und prüfen: kostet nichts, ändert den Weg nicht, sagt etwas"""
        frei_, r, sid = gag_teil(g)
        z = pg.evaluate(WN_Z); t0 = pg.inner_text("#text")
        tippe(pg, touch, sid, "", name)
        z2 = pg.evaluate(WN_Z)
        if z2["fehler"] != z["fehler"] or (not frei_ and z2["next"] != z["next"]):
            fehler.append(f"{d} {name}: {sz} lustige Stelle «{sid}» ({wo}) kostet etwas oder ändert den Weg ({z2})")
        if pg.inner_text("#text") == t0:
            fehler.append(f"{d} {name}: {sz} Stelle «{sid}» sagt nichts Neues")

    def abwaehlen(pg, touch, name):
        w = pg.evaluate("() => __wn.S.wahl")
        if w:
            platz(pg, touch, w, name)

    def schritt2(pg, touch, name, weg=""):
        """der nächste richtige Schritt (Stelle, Ding an Stelle, zwei Dinge kombinieren, oder warten); gibt ihn zurück"""
        n = pg.evaluate("w => __wn.naechster(w || undefined)", weg)
        if n.get("warte"):
            pg.evaluate("() => __wn.vorspulen && __wn.vorspulen(3)"); pg.wait_for_timeout(300); return n
        abwaehlen(pg, touch, name)
        if n.get("kombi"):
            platz(pg, touch, n["kombi"][0], name); platz(pg, touch, n["kombi"][1], name)
        else:
            if n.get("ding"):
                platz(pg, touch, n["ding"], name)
            tippe(pg, touch, n["stelle"], "gut", name)
        return n

    def unsinn(pg, touch, name, sz, getan):
        """alles ausprobieren, was nichts bringt: jedes neue Ding wählen / abwählen, am Geheimnis benutzen, falsch kombinieren"""
        k = WN2.get(sz) or WN3.get(sz)
        z = pg.evaluate(WN_Z)
        offen = [x["id"] for x in pg.evaluate("() => __wn.stellen()") if x["x"] is not None]
        for g in list(getan.get_aufgeschoben()) if hasattr(getan, "get_aufgeschoben") else []:
            frei_, r, sid = gag_teil(g)
            if (r is None or r == z["raum"]) and sid in offen:
                getan.aufgeschoben.discard(g)
                if g == k["geheim"]:
                    tippe(pg, touch, sid, "", name)
                    if not pg.evaluate("id => !!__wn.MERK.geheim[id]", sz) or "Geheimnis" not in pg.inner_text("#text"):
                        fehler.append(f"{d} {name}: {sz} Geheimnis «{g}» nicht gezählt")
                else:
                    gag_tippe(pg, touch, name, sz, g, "später")
                z = pg.evaluate(WN_Z)
        falsch = gag_teil(k["geheim"])
        falsch = falsch[2] if (falsch[1] is None or falsch[1] == z["raum"]) and falsch[2] in offen else next((gag_teil(g)[2] for g in k["gags"] if not g.startswith("!") and (gag_teil(g)[1] in (None, z["raum"])) and gag_teil(g)[2] in offen), None)
        for did in [x for x in z["tasche"].split(",") if x and ("d", x) not in getan]:
            getan.add(("d", did))
            platz(pg, touch, did, name)
            if pg.evaluate("() => __wn.S.wahl") != did or not pg.locator("#tasche .platz.wahl").count():
                fehler.append(f"{d} {name}: {sz} «{did}» lässt sich nicht wählen (hervorgehoben)")
            platz(pg, touch, did, name)
            if pg.evaluate("() => __wn.S.wahl"):
                fehler.append(f"{d} {name}: {sz} «{did}» lässt sich nicht abwählen")
            if falsch:
                platz(pg, touch, did, name); tippe(pg, touch, falsch, "", name)       # am falschen Ort benutzen
                z2 = pg.evaluate(WN_Z)
                if z2["z"] != z["z"] or z2["fehler"] != z["fehler"] or z2["wahl"]:
                    fehler.append(f"{d} {name}: {sz} «{did}» an der falschen Stelle ändert oder kostet etwas ({z2})")
        for k in pg.evaluate("() => __wn.kombis()"):
            if k["gibt"] or ("k", k["a"], k["b"]) in getan:
                continue
            getan.add(("k", k["a"], k["b"]))
            platz(pg, touch, k["a"], name); platz(pg, touch, k["b"], name)
            z2 = pg.evaluate(WN_Z)
            if z2["z"] != z["z"] or z2["fehler"] != z["fehler"] or z2["wahl"] or not pg.inner_text("#text").strip():
                fehler.append(f"{d} {name}: {sz} falsche Kombination {k['a']} + {k['b']} ändert oder kostet etwas ({z2})")

    class Getan(set):
        def __init__(self):
            super().__init__(); self.aufgeschoben = set()
        def get_aufgeschoben(self):
            return set(self.aufgeschoben)

    def loese2(pg, touch, name, sz, weg="", bis="", probieren=None, tipps=False, bilder_ab="", locker=False):
        """der Lösung folgen: bis zum Sternebild oder bis «bis» stimmt. probieren: Menge für unsinn(); tipps: vor jedem Schritt den Tipp prüfen"""
        n, gewartet, hatbild = 0, 0, set()
        while n < 70 and gewartet < 80:
            z = pg.evaluate(WN_Z)
            if z["fertig"] or (bis and pg.evaluate("() => { const s = __wn.S.zustand; return !!(" + bis + "); }")):
                break
            if touch:
                groessen(pg, name, sz)
            if len(z["tasche"].split(",")) > 4:
                fehler.append(f"{d} {name}: {sz} mehr als 4 Dinge in der Leiste ({z['tasche']})")
            if probieren is not None:
                unsinn(pg, touch, name, sz, probieren)
            if bilder_ab and "mitte" not in hatbild and z["tasche"].count(",") >= 1:
                hatbild.add("mitte"); bild(pg, f"{bilder_ab}_mitte", name)
            if tipps:
                tipp_pruefen(pg, touch, name, sz, weg, n)
            s_ = schritt2(pg, touch, name, weg)
            if s_.get("warte"):
                gewartet += 1; continue
            z2 = pg.evaluate(WN_Z)
            if z2["z"] == z["z"] and not z2["fertig"] and not (locker and z2["spul"] != z["spul"]):
                fehler.append(f"{d} {name}: {sz} Schritt {s_} bringt nichts ({pg.inner_text('#text')[:80]})"); return False
            if z2["fehler"] != z["fehler"] and not locker:
                fehler.append(f"{d} {name}: {sz} richtiger Schritt {s_} zählt als Fehlversuch")
            if bilder_ab and s_.get("kombi") and "kombi" not in hatbild:
                hatbild.add("kombi"); bild(pg, f"{bilder_ab}_kombi", name)
            if bilder_ab and z2["raum"] is not None and f"raum{z2['raum']}" not in hatbild:
                hatbild.add(f"raum{z2['raum']}"); bild(pg, f"{bilder_ab}_raum{z2['raum'] + 1}", name)
            n += 1
        if bis:
            return True
        try:
            pg.wait_for_selector("#ende:not([hidden]) .gs", timeout=8000)
        except Exception:
            fehler.append(f"{d} {name}: {sz} Weg «{weg}»: nach {n} Schritten kein Sternebild (nicht lösbar?)"); return False
        aus = pg.evaluate("""() => { const k = document.querySelector('#ende .k').getBoundingClientRect();
          return [...document.querySelectorAll('#ende .kn button')].filter(b => { const r = b.getBoundingClientRect(); return r.bottom > k.bottom + 1 || r.top < k.top - 1; }).map(b => b.id); }""")
        if aus:                              # die Knöpfe des Sternebilds müssen ohne Schieben sichtbar sein
            fehler.append(f"{d} {name}: {sz} Sternebild: Knopf {aus} ist abgeschnitten")
        return True

    def tipp_pruefen(pg, touch, name, sz, weg, n):
        """Tipp-Knopf: beim ersten Mal nachfragen; Kreis über der Gegend, bei zwei Dingen pulsieren beide in der Leiste"""
        nx = pg.evaluate("() => __wn.naechster()")
        b = pg.locator("#bTipp"); (b.tap if touch else b.click)()
        if pg.locator("#tJa").count():
            j = pg.locator("#tJa"); (j.tap if touch else j.click)()
        pg.wait_for_timeout(120)
        txt = pg.inner_text("#text")
        if nx.get("kombi"):
            if pg.locator("#tasche .platz.puls").count() != 2 or "zusammen" not in txt:
                fehler.append(f"{d} {name}: {sz} Tipp für eine Kombination zeigt nicht beide Dinge ({txt[:60]})")
        else:
            c = pg.evaluate("""id => { const c = document.querySelector('#fx .tippkreis'); if (!c) return null; const b = document.getElementById('bild').getBoundingClientRect(),
              st = __wn.stellen().find(x => x.id === id), k = b.width / 800, x = b.left + c.cx.baseVal.value * k, y = b.top + c.cy.baseVal.value * k;
              return {r: c.r.baseVal.value * k, d: Math.hypot(x - st.x, y - st.y)}; }""", nx.get("stelle"))
            if not c or c["d"] > c["r"] or c["r"] < 38:
                fehler.append(f"{d} {name}: {sz} Tipp-Kreis zeigt nicht die Gegend von «{nx.get('stelle')}» ({c})")
            if nx.get("ding") and n > 0 and not pg.locator("#tasche .platz.puls").count():
                fehler.append(f"{d} {name}: {sz} genauerer Tipp zeigt das nötige Ding «{nx['ding']}» nicht")
        if not txt.strip():
            fehler.append(f"{d} {name}: {sz} Tipp ohne Text")

    def neu(pg, touch, name, i, sz):
        """ein Bild ab Nummer 6: am Handy alles (Unsinn, Geheimnis, Sackgassen, Tipps, jeder Lösungsweg), am PC jeder Weg sauber"""
        k = WN2.get(sz) or WN3[sz]
        wege = pg.evaluate("() => __wn.wege()")
        raeume = pg.evaluate("() => (__wn.S.sz.raeume || []).length")
        def nochmal():
            for _ in range(3):               # der Tipp auf «Nochmal» muss angekommen sein, sonst prüft der nächste Durchgang das alte Sternebild
                (pg.locator("#eNochmal").tap if touch else pg.locator("#eNochmal").click)()
                try:
                    pg.wait_for_function("() => !__wn.S.fertig", timeout=1500); return
                except Exception:
                    pass
            fehler.append(f"{d} {name}: {sz} «Nochmal» startet das Bild nicht neu")
        if touch:
            groessen(pg, name, sz)
            getan = Getan()
            for g in k["gags"]:              # lustige Stellen in den Räumen, die schon erreichbar sind; die anderen später
                frei_, r, sid = gag_teil(g)
                if r is not None and not gehe(pg, touch, r, name):
                    getan.aufgeschoben.add(g); continue
                gag_tippe(pg, touch, name, sz, g, f"Raum {r + 1}" if r is not None else "")
            frei_, r, sid = gag_teil(k["geheim"])
            if r is None or gehe(pg, touch, r, name):
                tippe(pg, touch, sid, "", name)
                if not pg.evaluate("id => !!__wn.MERK.geheim[id]", sz) or "Geheimnis gefunden" not in pg.inner_text("#text") or pg.evaluate(WN_Z)["fehler"]:
                    fehler.append(f"{d} {name}: {sz} Geheimnis «{k['geheim']}» nicht gezählt")
            else:
                getan.aufgeschoben.add(k["geheim"])
            if raeume:                       # durch alle erreichbaren Räume und zurück: der Zustand bleibt gleich
                z0 = pg.evaluate(WN_Z); r0 = z0["raum"]
                for r in range(raeume):
                    if gehe(pg, touch, r, name):
                        bild(pg, f"{i + 1}_raum{r + 1}_start", name)
                gehe(pg, touch, r0, name)
                z1 = pg.evaluate(WN_Z)
                if z1["z"] != z0["z"] or z1["fehler"] != z0["fehler"]:
                    fehler.append(f"{d} {name}: {sz} der Zustand ändert sich beim Gang durch die Räume ({z0['z'][:120]} -> {z1['z'][:120]})")
            nf = 0
            for nr, sk in enumerate(k["sack"]):
                art = sk.get("art", "sack")
                loese2(pg, touch, name, sz, wege[0], bis=sk["vor"], probieren=getan)
                nn0 = len(pg.evaluate("() => __wn.notizen()"))
                if art == "zeit":            # die Zeit läuft ab: Warnung, dann zurück zum Haltepunkt, alles Erreichte bleibt
                    frei(pg)
                    z = pg.evaluate(WN_Z)
                    if sk.get("warn"):
                        pg.evaluate("() => { const s = __wn.S.zustand; __wn.vorspulen(Math.max(0, " + sk["warn"][0] + ")); }"); pg.wait_for_timeout(700)
                        if not re.search(sk["warn"][1], pg.inner_text("#text")):
                            fehler.append(f"{d} {name}: {sz} keine Warnung vor dem Ablauf der Zeit ({pg.inner_text('#text')[:80]})")
                    pg.evaluate("s => __wn.vorspulen(s)", sk["spulen"])
                    try:
                        pg.wait_for_function("n => __wn.S.spul > n && __wn.frei()", arg=z["spul"], timeout=8000)
                    except Exception:
                        fehler.append(f"{d} {name}: {sz} nach Ablauf der Zeit wird nicht zurückgespult"); continue
                    z2 = pg.evaluate(WN_Z)
                    v, n_ = json.loads(z["z"]), json.loads(z2["z"])
                    for f_ in sk.get("frei", []):
                        v.pop(f_, None); n_.pop(f_, None)
                    if z2["fehler"] != z["fehler"] + 1 or v != n_ or not pg.evaluate("() => { const s = __wn.S.zustand; return !!(" + sk["behalten"] + "); }"):
                        fehler.append(f"{d} {name}: {sz} nach Ablauf der Zeit nicht beim Haltepunkt (alles behalten, ein Fehlversuch) ({z['z'][:150]} -> {z2['z'][:150]})")
                    if "Zurückgespult" not in pg.inner_text("#text"):
                        fehler.append(f"{d} {name}: {sz} Ablauf der Zeit ohne freundliche Meldung")
                    pg.wait_for_timeout(500)
                    if pg.evaluate("n => __wn.S.spul", 0) != z2["spul"]:
                        fehler.append(f"{d} {name}: {sz} nach dem Zurückspulen läuft die Zeit gleich wieder ab")
                    bild(pg, f"{i + 1}_nach_zeit", name)
                    nf += 1
                    continue
                if sk.get("spulen"):
                    pg.evaluate("s => __wn.vorspulen(s)", sk["spulen"]); pg.wait_for_timeout(300)
                for j, (wie, was) in enumerate(sk["tu"]):
                    z = pg.evaluate(WN_Z)
                    if wie == "g":
                        gehe(pg, touch, was, name); continue
                    platz(pg, touch, was, name) if wie == "p" else tippe(pg, touch, was, "gut", name)
                    if j == len(sk["tu"]) - 1:
                        z2 = pg.evaluate(WN_Z)
                        vorher = json.loads(z["z"]); nachher = json.loads(z2["z"])
                        if art == "fehl":
                            if z2["fehler"] != z["fehler"] + 1 or z2["spul"] != z["spul"]:
                                fehler.append(f"{d} {name}: {sz} falscher Versuch «{was}» zählt nicht genau einen Fehlversuch ({z} -> {z2})")
                        else:
                            if z2["spul"] != z["spul"] + 1 or z2["fehler"] != z["fehler"] + 1 or nachher != vorher:
                                fehler.append(f"{d} {name}: {sz} Sackgasse «{was}» spult nicht genau einen Schritt zurück ({z} -> {z2})")
                            if "Zurückgespult" not in pg.inner_text("#text"):
                                fehler.append(f"{d} {name}: {sz} Sackgasse ohne freundliche Meldung")
                        bild(pg, f"{i + 1}_nach_sackgasse{nr + 1}", name)
                        nf += 1
                if len(pg.evaluate("() => __wn.notizen()")) < nn0:
                    fehler.append(f"{d} {name}: {sz} das Notizbuch verliert beim Zurückspulen Einträge")
            soll = 2 if nf <= 3 else 1
            if loese2(pg, touch, name, sz, wege[0], probieren=getan):
                if sterne(pg) != soll or pg.evaluate("id => __wn.MERK.sterne[id]", sz) != soll:
                    fehler.append(f"{d} {name}: {sz} mit {nf} Fehlversuch(en) {sterne(pg)} Sterne statt {soll}")
            for g in getan.aufgeschoben:
                if g == k["geheim"] and pg.evaluate("id => !!__wn.MERK.geheim[id]", sz):
                    continue
                fehler.append(f"{d} {name}: {sz} Stelle «{g}» wurde nie erreichbar")
            if k.get("notizen"):            # Notizbuch: Einträge stehen drin, das Blatt geht auf und zu
                nz = pg.evaluate("() => __wn.notizen()")
                fehlt = [x for x in k["notizen"] if x not in nz]
                if fehlt:
                    fehler.append(f"{d} {name}: {sz} im Notizbuch fehlt {fehlt} (da: {nz})")
                pg.locator("#ende").evaluate("e => e.hidden = true")
                pg.locator("#bNotiz").tap(); pg.wait_for_timeout(150)
                if pg.locator("#notizbuch:not([hidden]) li").count() != len(nz):
                    fehler.append(f"{d} {name}: {sz} das Notizbuch zeigt nicht alle Einträge")
                bild(pg, f"{i + 1}_notizbuch", name)
                pg.locator("#nZu").tap()
                if not pg.locator("#notizbuch").evaluate("e => e.hidden"):
                    fehler.append(f"{d} {name}: {sz} das Notizbuch lässt sich nicht schliessen")
                pg.locator("#ende").evaluate("e => e.hidden = false")
            nochmal()
            if loese2(pg, touch, name, sz, wege[-1], tipps=True) and (sterne(pg) != 1 or pg.evaluate("id => __wn.MERK.sterne[id]", sz) != 2):
                fehler.append(f"{d} {name}: {sz} mit Tipp {sterne(pg)} Sterne (soll 1), gemerkt bleibt 2")
            nochmal()
        for nr, w in enumerate(wege):
            if nr:
                nochmal()
            if loese2(pg, touch, name, sz, w, bilder_ab=f"{i + 1}" if nr == 0 else f"{i + 1}_meister"):
                if sterne(pg) != 3:
                    fehler.append(f"{d} {name}: {sz} Weg «{w}» ohne Fehlversuch {sterne(pg)} Sterne statt 3")
                abz = pg.locator("#ende .abz").count() > 0
                if abz != (w == "meister"):
                    fehler.append(f"{d} {name}: {sz} Weg «{w}»: Abzeichen Meister-Lösung {'da' if abz else 'fehlt'}")
                if not pg.inner_text("#ende .gesch").strip():
                    fehler.append(f"{d} {name}: {sz} Sternebild ohne Schluss-Geschichte")
                if "⏱" not in pg.inner_text("#ende .zeit") or not pg.evaluate("id => __wn.MERK.zeit[id] > 0", sz):
                    fehler.append(f"{d} {name}: {sz} keine Bestzeit gespeichert / gezeigt")
                pg.wait_for_timeout(700)
                bild(pg, f"{i + 1}_sterne" + ("" if nr == 0 else "_meister"), name)
        if len(wege) > 1 and not pg.evaluate("id => !!__wn.MERK.meister[id]", sz):
            fehler.append(f"{d} {name}: {sz} Meister-Lösung nicht gemerkt")

    for name, touch in (("Handy", True), ("PC", False)):
        ctx = br.new_context(**pw.devices["iPhone 13"]) if touch else br.new_context(viewport={"width": 1280, "height": 800})
        pg = seite(ctx, name)
        try:
            ids = pg.evaluate("() => __wn.SZ.map(s => s.id)")
            if ids == list(WN):                # eine ZIP mit der ersten Fassung (5 Bilder, bis GS-1.11): nur diese prüfen
                if touch:
                    print(f"{d}: diese ZIP enthält noch die Fassung mit 5 Bildern – die Bilder 6-10 (games/wasnun/) sind nicht geprüft", flush=True)
            elif ids not in (list(WN) + list(WN2), list(WN) + list(WN2) + list(WN3)):
                fehler.append(f"{d} {name}: Bilder {ids} statt {list(WN) + list(WN2) + list(WN3)}")
            voll = f"{3 * len(ids)}/{3 * len(ids)}"; geh = f"{len(ids)}/{len(ids)}"; 
            if pg.locator("#karten .karte.zu").count() != len(ids) - 1:
                fehler.append(f"{d} {name}: am Anfang sollen alle Bilder ausser dem ersten gesperrt sein")
            if f"0/{3 * len(ids)}" not in pg.inner_text("#chipSterne") or f"0/{len(ids)}" not in pg.inner_text("#chipGeheim"):
                fehler.append(f"{d} {name}: Anzeige Sterne / Geheimnisse am Anfang falsch")
            (pg.locator("#karten .karte").nth(1).tap if touch else pg.locator("#karten .karte").nth(1).click)(force=True)
            pg.wait_for_timeout(200)
            if pg.evaluate("() => __wn.S.i") != -1:
                fehler.append(f"{d} {name}: ein gesperrtes Bild lässt sich öffnen")
            bild(pg, "wahl_anfang", name)
            for i, sz in enumerate(ids):
                k = WN.get(sz, {})
                karte = pg.locator("#karten .karte").nth(i)
                if "zu" in (karte.get_attribute("class") or ""):
                    fehler.append(f"{d} {name}: {sz} ist nach dem Lösen des Bildes davor nicht offen"); break
                (karte.tap if touch else karte.click)()
                pg.wait_for_function("i => __wn.S.i === i", arg=i)
                bild(pg, f"{i + 1}_start", name)
                if sz in WN2 or sz in WN3:
                    neu(pg, touch, name, i, sz)
                    b = pg.locator("#eAlle"); (b.tap if touch else b.click)()
                    continue
                if touch:
                    # 1. Durchgang: Ausprobieren, Geheimnis, Sackgasse, falscher Moment -> 2 Sterne
                    groessen(pg, name, sz)
                    z0 = pg.evaluate(WN_Z)
                    for g in k.get("gags", []):
                        t0 = pg.inner_text("#text")
                        tippe(pg, touch, g, "", name)
                        z = pg.evaluate(WN_Z)
                        if z["fehler"] or z["next"] != z0["next"]:
                            fehler.append(f"{d} {name}: {sz} lustige Stelle «{g}» kostet etwas oder ändert den Weg ({z})")
                        if pg.inner_text("#text") == t0:
                            fehler.append(f"{d} {name}: {sz} Stelle «{g}» sagt nichts Neues")
                    tippe(pg, touch, k["geheim"], "", name)
                    if not pg.evaluate("id => !!__wn.MERK.geheim[id]", sz) or "Geheimnis gefunden" not in pg.inner_text("#text") or pg.evaluate(WN_Z)["fehler"]:
                        fehler.append(f"{d} {name}: {sz} Geheimnis «{k['geheim']}» nicht gezählt")
                    for j, s_ in enumerate(k["sack"]):
                        z = pg.evaluate(WN_Z)
                        tippe(pg, touch, s_, "gut", name)
                        if j == len(k["sack"]) - 1:
                            pg.wait_for_function("() => __wn.frei()")
                            z2 = pg.evaluate(WN_Z)
                            if z2["spul"] != z["spul"] + 1 or z2["fehler"] != z["fehler"] + 1 or z2["z"] != z["z"]:
                                fehler.append(f"{d} {name}: {sz} Sackgasse «{s_}» spult nicht genau einen Schritt zurück ({z} -> {z2})")
                            if "Zurückgespult" not in pg.inner_text("#text"):
                                fehler.append(f"{d} {name}: {sz} Sackgasse ohne freundliche Meldung")
                            bild(pg, f"{i + 1}_nach_sackgasse", name)
                    ok = loese(pg, touch, name, sz, falsch=k.get("zeit", ""))
                    soll = 2
                    if ok and (sterne(pg) != soll or pg.evaluate("id => __wn.MERK.sterne[id]", sz) != soll):
                        fehler.append(f"{d} {name}: {sz} mit Fehlversuchen {sterne(pg)} Sterne statt {soll}")
                    # 2. Durchgang: mit Tipp -> 1 Stern, das bessere Ergebnis bleibt
                    pg.locator("#eNochmal").tap()
                    pg.locator("#bTipp").tap(); pg.locator("#tJa").tap()
                    pg.wait_for_selector("#fx .tippkreis", timeout=3000)
                    bild(pg, f"{i + 1}_tipp", name)
                    c = pg.evaluate("""() => { const c = document.querySelector('#fx .tippkreis'), id = (__wn.next ? __wn.next() : __wn.naechster()), b = document.getElementById('bild').getBoundingClientRect(),
                      st = __wn.stellen().find(x => x.id === id), k = b.width / 800, x = b.left + c.cx.baseVal.value * k, y = b.top + c.cy.baseVal.value * k;
                      return {r: c.r.baseVal.value * k, d: Math.hypot(x - st.x, y - st.y)}; }""")
                    if c["d"] > c["r"] or c["r"] < 50:
                        fehler.append(f"{d} {name}: {sz} Tipp-Kreis zeigt nicht die Gegend der nächsten Stelle ({c})")
                    if loese(pg, touch, name, sz) and (sterne(pg) != 1 or pg.evaluate("id => __wn.MERK.sterne[id]", sz) != soll):
                        fehler.append(f"{d} {name}: {sz} mit Tipp {sterne(pg)} Sterne (soll 1), gemerkt bleibt {soll}")
                    pg.locator("#eNochmal").tap()
                # sauberer Durchgang -> 3 Sterne
                if loese(pg, touch, name, sz, mitte=f"{i + 1}_mitte"):
                    if sterne(pg) != 3:
                        fehler.append(f"{d} {name}: {sz} ohne Fehlversuch {sterne(pg)} Sterne statt 3")
                    pg.wait_for_timeout(700)
                    bild(pg, f"{i + 1}_sterne", name)
                b = pg.locator("#eAlle")
                (b.tap if touch else b.click)()
            bild(pg, "wahl_fertig", name)
            if voll not in pg.inner_text("#chipSterne") or (touch and geh not in pg.inner_text("#chipGeheim")):
                fehler.append(f"{d} {name}: am Schluss {pg.inner_text('#chipSterne')} / {pg.inner_text('#chipGeheim')}")
            # Ton-Schalter und Fortschritt bleiben nach dem Neuladen
            (pg.locator("#bTon").tap if touch else pg.locator("#bTon").click)()
            pg.reload(wait_until="load"); pg.wait_for_function("() => window.__wn")
            if voll not in pg.inner_text("#chipSterne") or pg.locator("#karten .krone").count() != (0 if len(ids) <= 5 else 2 if len(ids) <= 10 else 3) or pg.locator("#bTon").get_attribute("aria-pressed") != "true" or pg.locator("#karten .karte.zu").count():
                fehler.append(f"{d} {name}: Fortschritt oder Ton-Schalter nach dem Neuladen weg")
            if pg.evaluate("() => { const b = document.getElementById('mw-back'); return !!b && getComputedStyle(b).display !== 'none'; }"):
                fehler.append(f"{d} {name}: schwebender Zurück-Knopf nicht ausgeblendet (das Spiel hat oben «‹ Spiele»)")
            if pg.evaluate("() => document.documentElement.scrollWidth > innerWidth + 1"):
                fehler.append(f"{d} {name}: Seite breiter als der Bildschirm")
        except Exception as e:
            fehler.append(f"{d} {name}: {e.__class__.__name__}: {str(e)[:300]}")
        ctx.close()

    # quer am Handy: Tipp-Flächen gross genug, nichts läuft über; und ganz ohne Speicher (localStorage wirft)
    ctx = br.new_context(**pw.devices["iPhone 13 landscape"])
    ctx.add_init_script("Object.defineProperty(window, 'localStorage', {get() { throw new Error('gesperrt'); }});")
    pg = seite(ctx, "Handy quer, ohne Speicher")
    try:
        ids = pg.evaluate("() => __wn.SZ.map(s => s.id)")
        for i, sz in enumerate(ids):
            pg.locator("#karten .karte").nth(i).tap()
            pg.wait_for_function("i => __wn.S.i === i", arg=i)
            if i in (0, 4, 5, 8, 10, 11, 13, 14):
                bild(pg, f"{i + 1}_start", "quer")
            if not (loese2(pg, True, "quer", sz) if (sz in WN2 or sz in WN3) else loese(pg, True, "quer", sz)) or sterne(pg) != 3:
                fehler.append(f"{d} quer / ohne Speicher: {sz} nicht mit 3 Sternen gelöst")
            if pg.evaluate("() => document.documentElement.scrollWidth > innerWidth + 1 || document.documentElement.scrollHeight > innerHeight + 1"):
                fehler.append(f"{d} quer: {sz} läuft über den Bildschirm")
            pg.locator("#eAlle").tap()
        if f"{3 * len(ids)}/{3 * len(ids)}" not in pg.inner_text("#chipSterne"):
            fehler.append(f"{d} ohne Speicher: Fortschritt gilt nicht einmal bis zum Schliessen ({pg.inner_text('#chipSterne')})")
    except Exception as e:
        fehler.append(f"{d} quer: {e.__class__.__name__}: {str(e)[:300]}")
    ctx.close()

    # ---- GS-1.14: liegt ein Tipp genau dort, wo der Finger ist? (Meldung vom echten iPhone: hochkant «etwas darunter») --------
    # Ursache war: hochkant wuchs / schrumpfte die Textleiste mit jeder Meldung, das mittig gesetzte Bild rutschte nach dem Tipp
    # um bis 21 px. Jetzt: feste Leiste, das Bild steht still; die Lage kommt im Augenblick des Tipps von der Fläche #tast.
    def versatz():
        V = lambda pg: pg.evaluate("() => (window.__wn && __wn.V) || 0")
        MITTE = """id => { const st = __wn.S.sz.stellen.find(x => x.id === id && (!x.wenn || x.wenn(__wn.S.zustand))), r = typeof st.r === 'function' ? st.r(__wn.S.zustand, 0) : st.r,
          m = document.getElementById('bild').getScreenCTM(), x = r[0] + r[2] / 2, y = r[1] + r[3] / 2;
          return {bx: x, by: y, x: m.a * x + m.c * y + m.e, y: m.b * x + m.d * y + m.f}; }"""      # Mitte der Fläche über die Zeichen-Matrix des SVG (nicht über die Rechnung des Spiels)
        RAHMEN = "() => { const r = document.getElementById('rahmen').getBoundingClientRect(); return [r.left, r.top, r.width, r.height]; }"
        LAGEN = [("hoch", "iPhone 13", ""), ("hoch, Seite gerollt", "iPhone 13", "roll"), ("hoch, niedriges Fenster", "iPhone 13", "niedrig"),
                 ("hoch, Ränder (Notch)", "iPhone 13", "rand"), ("hoch, schmal 320", "iPhone 13", "schmal"), ("quer", "iPhone 13 landscape", "")]
        proben = {0: ["sonne", "wolke", "apfel", "hahn", "igel", "maulwurf", "sprenger"], 5: ["mond", "mann", "axt", "boot", "haus", "schnee", "laterne"]}
        alt = False
        for name, geraet, lage in LAGEN:
            ctx = br.new_context(**pw.devices[geraet])
            pg = seite(ctx, "Versatz " + name)
            try:
                if V(pg) < 3:
                    alt = True
                    if not os.environ.get("WN_VERSATZ_ALT"):
                        ctx.close(); break
                pg.goto(url + "&alle=1", wait_until="load"); pg.wait_for_function("() => window.__wn")
                if lage == "niedrig":
                    pg.set_viewport_size({"width": 390, "height": 520})
                if lage == "schmal":
                    pg.set_viewport_size({"width": 320, "height": 568})
                if lage == "rand":
                    pg.add_style_tag(content="body{padding:47px 0 34px!important}")
                # Bildwahl: die Mitte jeder sichtbaren Kachel gehört dieser Kachel (Knöpfe sind echte Elemente der Seite)
                falsch = pg.evaluate("""() => [...document.querySelectorAll('#karten .karte')].filter(k => { const r = k.getBoundingClientRect(); if (r.top < 60 || r.bottom > innerHeight) return false;
                  const e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !e || e.closest('.karte') !== k; }).map(k => k.dataset.i)""")
                if falsch:
                    fehler.append(f"{d} Versatz {name}: Bildwahl – Mitte der Kacheln {falsch} trifft nicht die Kachel")
                for lvl, ids_ in proben.items():
                    pg.evaluate("i => __wn.start(i)", lvl); pg.wait_for_timeout(250)
                    if lage == "roll":       # die Seite darf sich nicht rollen lassen: versuchen, dann muss sie bei 0 stehen
                        pg.evaluate("() => { window.scrollTo(0, 30); document.documentElement.scrollTop = 30; document.body.scrollTop = 30; }")
                        pg.mouse.wheel(0, 40); pg.wait_for_timeout(150)
                        sy = pg.evaluate("() => [window.scrollY, document.documentElement.scrollHeight - innerHeight]")
                        if sy[0] > 0.5 or sy[1] > 1:
                            fehler.append(f"{d} Versatz {name}: die Seite lässt sich unter dem Bild rollen (scrollY {sy[0]}, {sy[1]} px zu hoch)")
                    r0 = pg.evaluate(RAHMEN)
                    for sid in ids_:
                        frei(pg)
                        m = pg.evaluate(MITTE, sid)
                        pg.touchscreen.tap(m["x"], m["y"]); pg.wait_for_timeout(40); frei(pg); pg.wait_for_timeout(120)
                        r1 = pg.evaluate(RAHMEN)
                        if max(abs(a_ - b_) for a_, b_ in zip(r0, r1)) > 0.6:
                            fehler.append(f"{d} Versatz {name}: Bild {lvl + 1} rutscht nach dem Tipp auf «{sid}» um {r1[1] - r0[1]:+.1f} px (Kasten {r0} -> {r1})"); r0 = r1
                        if V(pg) >= 3:
                            L = pg.evaluate("() => __wn.S.letzte")
                            if L["id"] != sid or abs(L["x"] - m["bx"]) > 1.5 or abs(L["y"] - m["by"]) > 1.5 or L["diff"] > 1:
                                fehler.append(f"{d} Versatz {name}: Bild {lvl + 1} Tipp auf die Mitte von «{sid}» ({m['bx']:.0f}/{m['by']:.0f}) kommt an bei «{L['id']}» {L['x']:.1f}/{L['y']:.1f} (Messarten ±{L['diff']:.1f} px)")
                    if lvl == 5 and V(pg) >= 3:      # ein Ding in der Leiste: Mitte des Platzes antippen = gewählt, nochmals = abgewählt
                        m = pg.evaluate(MITTE, "eimer"); pg.touchscreen.tap(m["x"], m["y"]); pg.wait_for_timeout(40); frei(pg)
                        b = pg.locator('#tasche .platz[data-d="eimer"]').bounding_box()
                        e_ = pg.evaluate("p => { const e = document.elementFromPoint(p[0], p[1]); return e && e.closest('.platz') ? e.closest('.platz').dataset.d : ''; }", [b["x"] + b["width"] / 2, b["y"] + b["height"] / 2])
                        pg.touchscreen.tap(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2); pg.wait_for_timeout(60)
                        if e_ != "eimer" or pg.evaluate("() => __wn.S.wahl") != "eimer":
                            fehler.append(f"{d} Versatz {name}: Tipp auf die Mitte des Platzes «eimer» wählt ihn nicht")
                        pg.touchscreen.tap(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2); pg.wait_for_timeout(60)
                if V(pg) >= 3 and lage == "":
                    # Tipp-Test: aus; fünfmal auf den Titel = an (Punkt beim Finger, Kreuz im Bild), nochmals fünfmal = aus
                    if pg.locator("#tippdot, #tippinfo, #fx .tippkreuz").count():
                        fehler.append(f"{d} Versatz {name}: der Tipp-Test ist ohne Einschalten sichtbar")
                    tit = pg.locator("#titel2" if "landscape" not in geraet else "#titel")
                    for _ in range(5):
                        tit.tap()
                    m = pg.evaluate(MITTE, "mond"); pg.touchscreen.tap(m["x"], m["y"]); pg.wait_for_timeout(200); frei(pg)
                    p_ = pg.evaluate("""() => { const d = document.getElementById('tippdot'), k = document.querySelector('#fx .tippkreuz'); if (!d || !k) return null;
                      const a = d.getBoundingClientRect(), b = k.getBoundingClientRect(); return [a.left + a.width / 2, a.top + a.height / 2, b.left + b.width / 2, b.top + b.height / 2, document.getElementById('tippinfo').textContent]; }""")
                    if not p_ or max(abs(p_[0] - m["x"]), abs(p_[1] - m["y"]), abs(p_[2] - m["x"]), abs(p_[3] - m["y"])) > 1.5 or "Stelle mond" not in p_[4]:
                        fehler.append(f"{d} Versatz {name}: Tipp-Test zeigt Punkt / Kreuz nicht am Tipp ({p_}, Tipp {m})")
                    bild(pg, "tipptest", "hoch" if "landscape" not in geraet else "quer")
                    for _ in range(5):
                        tit.tap()
                    if pg.locator("#tippdot, #tippinfo, #fx .tippkreuz").count():
                        fehler.append(f"{d} Versatz {name}: der Tipp-Test lässt sich nicht ausschalten")
                    pg.goto(url + "&alle=1&tipp=1", wait_until="load"); pg.wait_for_function("() => window.__wn")
                    if not pg.locator("#tippinfo").count():
                        fehler.append(f"{d} Versatz {name}: «?tipp=1» schaltet den Tipp-Test nicht ein")
            except Exception as e:
                fehler.append(f"{d} Versatz {name}: {e.__class__.__name__}: {str(e)[:300]}")
            ctx.close()
        if alt and not os.environ.get("WN_VERSATZ_ALT"):
            print(f"{d}: diese ZIP hat noch die Fassung vor GS-1.14 – der Versatz-Test (Bild rutscht nach dem Tipp) ist nicht gelaufen", flush=True)
        else:
            print(f"{d}: Versatz geprüft – Tipp auf die Mitte von je 7 Stellen in 2 Bildern, hochkant (auch gerollt, niedrig, mit Rändern, 320 px) und quer; das Bild steht still", flush=True)

    versatz()
    if len(ids) <= 5:
        print(f"{d}: 5 Bilder gelöst (Handy hoch und quer, PC), Sackgassen, Tipps, Geheimnisse geprüft", flush=True)
        return

    # ein Spielstand aus 3.73.0 (nur Bilder 1-5) bleibt erhalten: Sterne, Geheimnisse, Bild 6 ist offen, neue Einträge kommen dazu
    ctx = br.new_context(viewport={"width": 1280, "height": 800})
    ctx.add_init_script("if (!localStorage.getItem('mw-wasnun-v1')) localStorage.setItem('mw-wasnun-v1', " + json.dumps(WN_ALT) + ");")
    pg = seite(ctx, "alter Spielstand")
    try:
        if f"11/{3 * len(ids)}" not in pg.inner_text("#chipSterne") or f"2/{len(ids)}" not in pg.inner_text("#chipGeheim"):
            fehler.append(f"{d} alter Spielstand: {pg.inner_text('#chipSterne')} / {pg.inner_text('#chipGeheim')} statt 11/{3 * len(ids)} und 2/{len(ids)}")
        zu = [int(x) for x in pg.evaluate("() => [...document.querySelectorAll('#karten .karte.zu')].map(k => k.dataset.i)")]
        if zu != list(range(6, len(ids))):
            fehler.append(f"{d} alter Spielstand: gesperrt sind {zu}, erwartet die Bilder 7 bis {len(ids)}")
        pg.locator("#karten .karte").nth(5).click()
        pg.wait_for_function("() => __wn.S.i === 5")
        loese2(pg, False, "alter Spielstand", "weiher")
        pg.locator("#eAlle").click()
        m = json.loads(pg.evaluate("() => localStorage.getItem('mw-wasnun-v1')"))
        alt = json.loads(WN_ALT)
        if any(m["sterne"].get(k_) != v for k_, v in alt["sterne"].items()) or m["sterne"].get("weiher") != 3 or m["geheim"] != alt["geheim"]:
            fehler.append(f"{d} alter Spielstand: nach einem neuen Bild stimmt der Speicher nicht mehr ({m})")
    except Exception as e:
        fehler.append(f"{d} alter Spielstand: {e.__class__.__name__}: {str(e)[:300]}")
    ctx.close()

    if len(ids) > 10:     # ein Spielstand aus 3.76.1 (GS-1.14, 10 Bilder): bleibt, Bild 11 offen, Bestzeit kommt dazu
        ctx = br.new_context(viewport={"width": 1280, "height": 800})
        ctx.add_init_script("if (!localStorage.getItem('mw-wasnun-v1')) localStorage.setItem('mw-wasnun-v1', " + json.dumps(WN_ALT2) + ");")
        pg = seite(ctx, "Spielstand GS-1.14")
        try:
            alt = json.loads(WN_ALT2)
            if f"27/{3 * len(ids)}" not in pg.inner_text("#chipSterne") or f"4/{len(ids)}" not in pg.inner_text("#chipGeheim"):
                fehler.append(f"{d} Spielstand GS-1.14: {pg.inner_text('#chipSterne')} / {pg.inner_text('#chipGeheim')} statt 27/{3 * len(ids)} und 4/{len(ids)}")
            zu = [int(x) for x in pg.evaluate("() => [...document.querySelectorAll('#karten .karte.zu')].map(k => k.dataset.i)")]
            if zu != list(range(11, len(ids))) or pg.locator("#karten .krone").count() != 1:
                fehler.append(f"{d} Spielstand GS-1.14: gesperrt {zu} (erwartet Bilder 12 bis {len(ids)}), Meister-Kronen {pg.locator('#karten .krone').count()}")
            pg.locator("#karten .karte").nth(10).click()
            pg.wait_for_function("() => __wn.S.i === 10")
            loese2(pg, False, "Spielstand GS-1.14", "uboot")
            pg.locator("#eAlle").click()
            m = json.loads(pg.evaluate("() => localStorage.getItem('mw-wasnun-v1')"))
            if any(m["sterne"].get(k_) != v for k_, v in alt["sterne"].items()) or m["sterne"].get("uboot") != 3 or m["geheim"] != alt["geheim"] or m["meister"] != alt["meister"] or not m.get("zeit", {}).get("uboot"):
                fehler.append(f"{d} Spielstand GS-1.14: nach Bild 11 stimmt der Speicher nicht mehr ({m})")
            if "⏱" not in pg.locator("#karten .karte").nth(10).inner_text():
                fehler.append(f"{d} Spielstand GS-1.14: die Kachel von Bild 11 zeigt keine Bestzeit")
            bild(pg, "wahl_bestzeit", "PC")
        except Exception as e:
            fehler.append(f"{d} Spielstand GS-1.14: {e.__class__.__name__}: {str(e)[:300]}")
        ctx.close()

    # Zufalls-Lauf: je Bild ab 6 zufällige Tipps (Stellen, Dinge, Kombinationen, daneben) - danach muss es noch lösbar sein
    import random
    N = 300 if WN_GROSS["an"] else 60
    ctx = br.new_context(viewport={"width": 1280, "height": 800})
    pg = seite(ctx, "Zufalls-Lauf")
    pg.goto(url + "&alle=1&tempo=40", wait_until="load"); pg.wait_for_function("() => window.__wn")
    try:
        for i, sz in enumerate(ids[len(WN):], start=len(WN)):
            rnd = random.Random(20261110 + i)
            pg.evaluate("i => __wn.start(i)", i)
            geloest = zurueck = 0
            for n in range(N):
                frei(pg)
                if pg.evaluate("() => __wn.S.fertig"):
                    pg.wait_for_selector("#eNochmal", timeout=8000); pg.locator("#eNochmal").click(); geloest += 1; continue
                st = [x for x in pg.evaluate("() => __wn.stellen()") if x["x"] is not None]
                pl = pg.evaluate("() => __wn.plaetze()")
                w = rnd.random()
                if pl and w < 0.3:
                    x = rnd.choice(pl); pg.mouse.click(x["x"], x["y"])
                elif w < 0.95:
                    x = rnd.choice(st); pg.mouse.click(x["x"], x["y"])
                else:
                    b = pg.locator("#bild").bounding_box(); pg.mouse.click(b["x"] + rnd.random() * b["width"], b["y"] + rnd.random() * b["height"])
                pg.wait_for_timeout(15)
                frei(pg)
                z = pg.evaluate(WN_Z)
                if len([x for x in z["tasche"].split(",") if x]) > 4:
                    fehler.append(f"{d} Zufalls-Lauf: {sz} mehr als 4 Dinge in der Leiste ({z['tasche']})"); break
            zurueck = pg.evaluate("() => __wn.S.spul")
            frei(pg)
            if pg.evaluate("() => __wn.S.fertig"):
                geloest += 1
            elif not loese2(pg, False, "Zufalls-Lauf", sz, locker=True):
                fehler.append(f"{d} Zufalls-Lauf: {sz} ist nach {N} zufälligen Tipps nicht mehr lösbar ({pg.evaluate(WN_Z)})")
            else:
                geloest += 1
            print(f"{d}: Zufalls-Lauf {sz}: {N} Tipps, {zurueck} Mal zurückgespult, danach lösbar ({geloest}-mal gelöst)", flush=True)
    except Exception as e:
        fehler.append(f"{d} Zufalls-Lauf: {e.__class__.__name__}: {str(e)[:300]}")
    ctx.close()
    print(f"{d}: {len(ids)} Bilder gelöst (Handy hoch und quer, PC), Dinge und Kombinationen, Räume, Notizbuch, Zeitdruck, Bestzeit, Sackgassen, Tipps, Geheimnisse, alte Spielstände geprüft", flush=True)


# ---- Schach (eigene Zusammenstellung, Quelle games/schach/, mit ?test=1 -> window.__schach) ---------------------------------------
SCHACH_KLEIN = """() => [...document.querySelectorAll('button, a.back, select')].filter(e => { const r = e.getBoundingClientRect(), c = getComputedStyle(e);
  return r.width > 0 && r.height > 0 && c.visibility !== 'hidden' && !e.closest('#mw-back') && (r.width < 43.9 || r.height < 43.9); })
  .map(e => (e.id || e.textContent.trim().slice(0, 16)) + ' ' + Math.round(e.getBoundingClientRect().width) + '×' + Math.round(e.getBoundingClientRect().height))"""
SCHACH_FEN = {
    "dame": "r1b3k1/5ppp/5n2/8/8/7P/5PP1/3Q2K1 w - - 0 1",                       # Dd1-d7 stellt die Dame ein
    "narr": "rnbqkbnr/pppp1ppp/8/4p3/8/5P2/PPPPP1PP/RNBQKBNR w KQkq - 0 2",     # g2-g4 erlaubt Dh4 matt
    "matt1": "6k1/5ppp/8/8/8/8/8/R3K3 w - - 0 1",                               # Ta8 matt
    "umw": "8/P6k/8/8/8/8/7K/8 w - - 0 1",
    "patt": "7k/8/8/6Q1/8/8/8/6K1 w - - 0 1",                                   # Dg6 setzt patt
    "rochade": "r3k2r/8/8/8/8/8/8/R3K2R w KQkq - 0 1",
    "ep": "4k3/8/8/3pP3/8/8/8/4K3 w - d6 0 1",
    "50": "8/8/4k3/8/8/4K3/8/R7 w - - 99 80",
    "material": "8/8/4k3/8/8/8/4Kp2/8 w - - 0 1",                               # Kxf2: nur noch zwei Könige
    "mitte": "r1bq1rk1/pp2bppp/2n1pn2/2pp4/3P1B2/2PBPN2/PP1N1PPP/R2QK2R w KQ - 0 8",
    "vor_weg": "7k/7p/8/8/8/8/8/K5R1 w - - 0 1",                               # Tg8+ Kxg8 erzwungen: Vorzug Tg8-g1 geht nicht mehr
    "vor_umw": "7k/P7/8/8/8/8/8/K7 w - - 0 1",                                  # Vorzug a7-a8 -> Dame
    "matt_s": "rnbqkbnr/pppp1ppp/8/4p3/6P1/5P2/PPPPP2P/RNBQKBNR b KQkq - 0 2",  # Schwarz setzt mit Dh4 matt (Balken −M1)
}
# GS-1.22 Bewertungsbalken links neben dem Brett: Lage, Grösse, Zahl, Farbe der Füllung (Weiss von unten, gedreht von oben)
SCHACH_BALKEN = """() => { const e = document.getElementById('balken'), b = document.getElementById('brett').getBoundingClientRect();
  if (!e || e.hidden) return {da: false, bw: b.width, bl: b.left};
  const r = e.getBoundingClientRect(), i = e.querySelector('i').getBoundingClientRect(), z = document.getElementById('balkenZahl'), zr = z.getBoundingClientRect();
  return {da: true, l: r.left, r: r.right, t: r.top, u: r.bottom, w: r.width, h: r.height, bl: b.left, bt: b.top, bu: b.bottom, bw: b.width,
          it: i.top, iu: i.bottom, ih: i.height, text: z.textContent, zl: zr.left, zr: zr.right, zt: zr.top, zu: zr.bottom, zsw: z.scrollWidth, zcw: z.clientWidth,
          weiss: getComputedStyle(e.querySelector('i')).backgroundColor, nacht: document.documentElement.classList.contains('sxnight')}; }"""


# «Verschollen im Bergtal» (GS-1.19, Quelle games/verschollen/, Test-Haken ?test=1 -> window.__vb, siehe Kopf von ui.js)
VB_KNOEPFE = """() => { const out = __vb.knoepfe(), W = innerWidth, H = innerHeight;
  return {k: out, W, H, sw: document.documentElement.scrollWidth, bw: document.body.scrollWidth}; }"""


def verschollen_pruefen(br, pw, base, fehler, bilder, balance=None):
    """am iPhone (hoch / quer, Touch) und am PC: Start im Dunkeln, die ersten Schritte wirklich antippen, erste Aufnahme,
    Spielstand nach dem Neuladen, Reiter und Karte, Tipp-Flächen ≥ 44 px und nichts ausserhalb von 390 px, der Test-Spieler
    spielt bis «Ende Kapitel 1 – Fortsetzung folgt», das Ende bleibt nach dem Neuladen; ohne Speicher, «Bewegung reduzieren»,
    keine Anfrage nach aussen, keine JavaScript-Fehler; Balance: der vernünftige Test-Spieler braucht 1–2 h (Spielzeit)"""
    d = "verschollen"
    url = f"{base}/g/{d}/index.html?test=1"

    def f(name, text):
        fehler.append(f"{d} {name}: {text}")

    def seite(name, vp, mobil, extra=None, init=None):
        ctx = br.new_context(viewport=vp, is_mobile=mobil, has_touch=mobil, device_scale_factor=2 if mobil else 1, **(extra or {}))
        aussen = []
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) or r.request.url.startswith(("data:", "blob:"))
                  else (aussen.append(r.request.url[:100]), r.abort()))
        if init:
            ctx.add_init_script(init)
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: f(name, f"JavaScript: {str(e)[:300]}"))
        pg.on("console", lambda m: f(name, f"console.error: {m.text[:200]}") if m.type == "error" else None)
        pg.goto(url, wait_until="load", timeout=30000)
        pg.wait_for_function("() => window.__vb && document.querySelector('#szene svg')", timeout=10000)
        pg.aussen = aussen
        return ctx, pg

    def bild(pg, n):
        if bilder:
            pg.wait_for_timeout(700)
            pg.screenshot(path=os.path.join(bilder, f"verschollen_{n}.png"))

    def tippe(pg, touch, sel, name):
        loc = pg.locator(sel)
        if not loc.count() or not loc.first.is_visible():
            f(name, f"«{sel}» ist nicht zu sehen"); return False
        b = loc.first.bounding_box()
        (pg.touchscreen.tap if touch else pg.mouse.click)(b["x"] + b["width"] / 2, b["y"] + b["height"] / 2)
        pg.wait_for_timeout(60)
        return True

    def akt(pg, touch, aid, name, warte=True):
        if warte:       # cooldowns run on game time: wind the clock forward instead of waiting
            pg.evaluate("id => { const e = __vb.K.eintrag(__vb.S(), id); if (e && e.bereit < 1) __vb.step(e.cd + 0.1); }", aid)
        return tippe(pg, touch, f'#inhalt [data-id="{aid}"]', name)

    def zu(pg):
        pg.evaluate("() => { let n = 0; while (__vb.S().karten.length && n++ < 80) __vb.loese(); }")

    def masse(pg, name, breite):
        m = pg.evaluate(VB_KNOEPFE)
        if m["sw"] > m["W"] + 1 or m["bw"] > m["W"] + 1:
            f(name, f"Seite breiter als der Bildschirm ({m['sw']} > {m['W']})")
        for k in m["k"]:
            if k["w"] < 43.9 or k["h"] < 43.9:
                f(name, f"Knopf «{k['t'] or k['id']}» nur {k['w']:.0f} × {k['h']:.0f} px")
            if k["x"] < -0.5 or k["rechts"] > m["W"] + 0.5:
                f(name, f"Knopf «{k['t'] or k['id']}» ragt seitlich aus dem Bild ({k['x']:.0f}..{k['rechts']:.0f})")
        return len(m["k"])

    S = lambda pg, ausdr: pg.evaluate("() => { const S = __vb.S(); return " + ausdr + "; }")

    # ---- iPhone hochkant ----
    name = "iPhone"
    ctx, pg = seite(name, {"width": 390, "height": 844}, True)
    ids = [e["id"] for e in pg.evaluate("() => __vb.liste()")]
    if ids != ["anblasen"]:
        f(name, f"am Anfang soll es nur «In die Glut blasen» geben, nicht {ids}")
    if S(pg, "S.feuer") != 0 or not S(pg, "__vb.K.zeit(S) === 'nacht'"):
        f(name, "Start nicht in der dunklen Nacht ohne Feuer")
    bild(pg, "1_start_dunkel")
    masse(pg, name + " Start", 390)
    akt(pg, True, "anblasen", name); akt(pg, True, "anblasen", name)
    if not S(pg, "S.f.feuerAn && S.feuer === 1"):
        f(name, "zweimal in die Glut blasen macht kein Feuer")
    for _ in range(3):
        akt(pg, True, "tasten", name)
    if not S(pg, "S.r.holz === 5 && S.f.hund && S.f.rucksack"):
        f(name, "Umhertasten findet nicht Holz, Hund und Rucksack")
    h0 = S(pg, "S.r.holz")
    akt(pg, True, "nachlegen", name)
    if S(pg, "S.r.holz") != h0 - 1 or S(pg, "S.feuer") != 2:
        f(name, "Holz nachlegen kostet nicht 1 Holz oder macht das Feuer nicht grösser")
    akt(pg, True, "rucksack", name); akt(pg, True, "kamera", name)
    pg.wait_for_timeout(300)
    if not pg.locator("#karte .kk.clip").is_visible():
        f(name, "nach dem Einschalten der Kamera kommt keine wiederhergestellte Aufnahme")
    else:
        bild(pg, "2_erste_aufnahme")
        kb = pg.locator("#karte [data-zu]").first.bounding_box()
        if kb["y"] + kb["height"] > 844 or kb["height"] < 44:
            f(name, "«Weiter» der Aufnahme nicht ganz im Bild oder zu klein")
        tippe(pg, True, "#karte [data-zu]", name)
        if not pg.locator("#karte").is_hidden():
            f(name, "die Aufnahme geht mit «Weiter» nicht zu")
    if S(pg, "S.clips.length") != 1 or S(pg, "S.log.filter(e => e.k === 'me').length") < 2:
        f(name, "MoveEye spricht nicht oder die erste Aufnahme fehlt")
    # Spielstand nach dem Neuladen
    pg.wait_for_timeout(200)
    raw = pg.evaluate("() => localStorage.getItem('mw-verschollen-v1')")
    try:
        sv = json.loads(raw or "null")
        if not sv or sv.get("v") != 2 or "s" not in sv:
            f(name, "Spielstand nicht im Format {v: 2, s: …}")
    except ValueError:
        f(name, "Spielstand ist kein JSON")
    pg.reload(); pg.wait_for_function("() => window.__vb", timeout=10000)
    if not S(pg, "S.f.me && S.clips.length === 1 && S.f.hund"):
        f(name, "nach dem Neuladen ist der Spielstand weg")
    # erster Morgen, hinaus, ein paar echte Schritte draussen
    pg.evaluate("() => { const S = __vb.S(); while (__vb.K.zeit(S) === 'nacht') __vb.K.step(S, 1); if (S.feuer < 2) { S.feuer = 2; } __vb.step(0.1); }")
    akt(pg, True, "hinaus", name)
    zu(pg)
    if not S(pg, "S.f.draussen"):
        f(name, "«Die Tür aufdrücken» bringt dich nicht hinaus")
    for aid in ("holz", "wasser", "beeren", "hund"):
        pg.evaluate("() => __vb.tab('" + ("leute" if aid == "hund" else "lager") + "')")
        n0 = S(pg, "S.logN")
        akt(pg, True, aid, name)
        if S(pg, "S.logN") == n0:
            f(name, f"«{aid}» tut nichts")
    # bis ins Mittelspiel, dann jeden Reiter wirklich antippen
    pg.evaluate("() => __vb.bot({max: 1800})"); zu(pg)
    pg.wait_for_timeout(300)
    for t in ("huette", "lager", "tal", "leute", "moveeye"):
        if not tippe(pg, True, f'#tabs [data-tab="{t}"]', name):
            continue
        pg.wait_for_timeout(250)
        masse(pg, f"{name} Reiter {t}", 390)
        if t == "tal":
            ok = pg.locator("#ortknoepfe .ok")
            if ok.count() < 3:
                f(name, f"auf der Karte nur {ok.count()} Orte")
            else:
                tippe(pg, True, "#ortknoepfe .ok", name)
                if not pg.locator(".ort.gew").count():
                    f(name, "Antippen eines Orts auf der Karte wählt ihn nicht aus")
            bild(pg, "4_karte")
        if t == "lager":
            bild(pg, "3_lager")
    # Ausflug: aufbrechen, unterwegs, zurück
    pg.evaluate("() => __vb.tab('tal')")
    e = pg.evaluate("() => __vb.liste().find(e => e.art === 'ort' && !e.sperre)")
    if e:
        akt(pg, True, e["id"], name, warte=False)
        if not S(pg, "!!S.trip") or not pg.locator("#reise").is_visible():
            f(name, f"Aufbrechen zu {e['id']} startet keinen Ausflug")
        # unterwegs entscheiden (Besitzer 24.12.2026, V2): auf halbem Weg eine Karte mit drei Wegen, solange sie offen ist, geht es nicht weiter
        pg.evaluate("() => __vb.step(200)"); pg.wait_for_timeout(200)
        wege = [x.split("\n")[0] for x in pg.locator("#karte .kn button").all_inner_texts()] if pg.locator("#karte").is_visible() else []
        if wege != ["Kurz und steil", "Lang und sicher", "Maggie nach"] or not S(pg, "!!S.trip"):
            f(name, f"unterwegs kommt keine Karte mit drei Wegen ({wege})")
        else:
            masse(pg, name + " unterwegs", 390)
            bild(pg, "16_unterwegs")
            tippe(pg, True, '#karte [data-zu="0"]', name)
            if S(pg, "S.karten.length") or not S(pg, "S.trip && S.trip.weg === 1"):
                f(name, "nach der Wahl des Wegs geht der Ausflug nicht weiter")
        pg.evaluate("() => __vb.step(200)")
        if S(pg, "!!S.trip"):
            f(name, "der Ausflug kommt nicht zurück")
        zu(pg)
    # bis zum Ende von Kapitel 1
    r = pg.evaluate("() => __vb.bot()")
    pg.wait_for_timeout(500)
    if not r.get("ende"):
        f(name, f"der Test-Spieler erreicht das Ende von Kapitel 1 nicht ({r})")
    el = pg.locator("#ende")
    if not el.is_visible() or "Ende Kapitel 1" not in el.inner_text() or "Fortsetzung folgt" not in el.inner_text():
        f(name, "kein Schlussbild «Ende Kapitel 1 – Fortsetzung folgt»")
    else:
        bild(pg, "5_ende")
        masse(pg, name + " Ende", 390)
    if S(pg, "S.clips.length") != 14 or S(pg, "S.station") != 5:
        f(name, f"am Ende nicht alle Aufnahmen / Station nicht fertig ({S(pg, 'S.clips.length')}, {S(pg, 'S.station')})")
    pg.reload(); pg.wait_for_function("() => window.__vb", timeout=10000); pg.wait_for_timeout(400)
    if not S(pg, "S.ende") or not pg.locator("#ende").is_visible():
        f(name, "nach dem Neuladen ist das Ende von Kapitel 1 weg")
    tippe(pg, True, "#bWeiter", name)
    pg.reload(); pg.wait_for_function("() => window.__vb", timeout=10000); pg.wait_for_timeout(400)
    if pg.locator("#ende").is_visible() or not S(pg, "S.ende"):
        f(name, "«Im Tal bleiben» wird nicht gemerkt")
    pg.evaluate("() => __vb.tab('moveeye')"); pg.wait_for_timeout(200)
    if not pg.locator("#bEndeZeig").is_visible():
        f(name, "im Reiter MoveEye fehlt «Ende Kapitel 1 ansehen»")
    # ---- Kapitel 2 (GS-1.24) ----
    pg.evaluate("() => __vb.tab('huette')"); pg.wait_for_timeout(200)
    if not pg.locator('#inhalt [data-id="kapitel2"]').count():
        f(name, "im Reiter Hütte fehlt «Kapitel 2 beginnen»")
    else:
        akt(pg, True, "kapitel2", name)
        pg.wait_for_timeout(400)
        kt = pg.locator("#karte").inner_text() if pg.locator("#karte").is_visible() else ""
        if "Drei Tage" not in kt or "kapitel 2" not in kt.lower():
            f(name, f"«Kapitel 2 beginnen» zeigt nicht die Karte «Drei Tage» ({kt[:80]!r})")
        else:
            bild(pg, "8_kapitel2_start")
            masse(pg, name + " Kapitel 2 Start", 390)
        tippe(pg, True, "#karte [data-zu]", name); zu(pg); pg.wait_for_timeout(300)
        if "Sturm in 3 Tagen" not in pg.locator("#vorrat").inner_text():
            f(name, f"kein Zähler «Sturm in 3 Tagen» ({pg.locator('#vorrat').inner_text()[:120]!r})")
        pg.evaluate("() => __vb.tab('huette')"); pg.wait_for_timeout(200)
        if not pg.locator('#inhalt [data-id="bau_laeden"]').count():
            f(name, "im Reiter Hütte fehlt «Fensterläden» (Sturmfest machen)")
        bild(pg, "9_kapitel2_huette")
        # der Sturm als Bild (nur angezeigt), dann der Test-Spieler bis zum Ende von Kapitel 2
        r2 = pg.evaluate("() => __vb.bot({kapitel: 2, max: 900 + __vb.S().echt})"); zu(pg)
        pg.evaluate("() => { const S = __vb.S(); S.karten.push({art: 'bild', bild: 'sturm', titel: 'Der Sturm', z: ['Bild-Probe.']}); __vb.step(0.01); }")
        pg.wait_for_timeout(300); bild(pg, "10_sturm"); zu(pg)
        r2 = pg.evaluate("() => __vb.bot({kapitel: 2})")
        pg.wait_for_timeout(500)
        if not r2.get("ende"):
            f(name, f"der Test-Spieler erreicht das Ende von Kapitel 2 nicht ({ {k: r2[k] for k in r2 if k != 'zuege'} })")
        el = pg.locator("#ende")
        if not el.is_visible() or "Ende Kapitel 2" not in el.inner_text() or "Fortsetzung folgt" not in el.inner_text() or "Kapitel 3" not in el.inner_text():
            f(name, "kein Schlussbild «Ende Kapitel 2 – Fortsetzung folgt» mit Ausblick auf Kapitel 3")
        else:
            bild(pg, "11_ende_kapitel2")
            masse(pg, name + " Ende 2", 390)
        if S(pg, "S.k2.seiten.length") != 6 or not S(pg, "S.k2.sturm && S.k2.stationNach"):
            f(name, "am Ende von Kapitel 2 fehlen Seiten, der Sturm oder der Besuch der Station")
        pg.reload(); pg.wait_for_function("() => window.__vb", timeout=10000); pg.wait_for_timeout(400)
        if not S(pg, "S.ende2") or "Ende Kapitel 2" not in (pg.locator("#ende").inner_text() if pg.locator("#ende").is_visible() else ""):
            f(name, "nach dem Neuladen ist das Ende von Kapitel 2 weg")
        tippe(pg, True, "#bWeiter", name)
        pg.reload(); pg.wait_for_function("() => window.__vb", timeout=10000); pg.wait_for_timeout(400)
        if pg.locator("#ende").is_visible():
            f(name, "«Im Tal bleiben» nach Kapitel 2 wird nicht gemerkt")
        tippe(pg, True, '#tabs [data-tab="moveeye"]', name); pg.wait_for_timeout(250)
        if pg.locator("[data-seite]").count() != 6 or not pg.locator("#bEnde2Zeig").is_visible():
            f(name, "im Reiter MoveEye fehlen die 6 Seiten oder «Ende Kapitel 2 ansehen»")
        else:
            masse(pg, name + " Notizbuch", 390)
            bild(pg, "12_notizbuch")
            pg.locator('[data-seite="s6"]').scroll_into_view_if_needed(); pg.wait_for_timeout(200)
            tippe(pg, True, '[data-seite="s6"]', name); pg.wait_for_timeout(400)
            if "Unter dem Deckel" not in pg.locator("#karte").inner_text():
                f(name, "Antippen einer Seite zeigt sie nicht")
            else:
                bild(pg, "13_seite")
            tippe(pg, True, "#karte [data-zu]", name)
    for u in sorted(set(pg.aussen)):
        f(name, f"Anfrage nach aussen {u}")
    # Balance (in der Seite gerechnet, ohne Warten)
    m = pg.evaluate("() => [1, 2, 3, 4, 5, 6, 7, 8].map(s => { const S = __vb.K.neu(s), r = __vb.K.bot(S); return [r.echt / 60, r.ende, r.tage, r.aktionen]; })")
    ms = sorted(x[0] for x in m)
    if not all(x[1] for x in m):
        f(name, f"Balance: nicht jeder Lauf erreicht das Ende ({m})")
    if not (60 <= ms[len(ms) // 2] <= 120) or ms[0] < 45 or ms[-1] > 150:
        f(name, f"Balance: der vernünftige Spieler braucht {ms[0]:.0f}–{ms[-1]:.0f} min (Mitte {ms[len(ms) // 2]:.0f}, soll etwa 60–120)")
    print(f"  {d}: Balance – der Test-Spieler braucht {ms[0]:.0f}–{ms[-1]:.0f} min Spielzeit (Mitte {ms[len(ms) // 2]:.0f} min), "
          f"{min(x[2] for x in m)}–{max(x[2] for x in m)} Spieltage, {min(x[3] for x in m)}–{max(x[3] for x in m)} Aktionen", flush=True)
    if balance is not None:
        balance.extend(ms)
    # die drei Wege: kurz = halbe Restzeit und 1 Essen, lang = anderthalbe Restzeit und 3 Holz, Maggie = gleiche Zeit; ohne Essen müde statt Schaden;
    # ein Ausflug aus einem alten Spielstand (ohne das Feld weg) läuft weiter
    w = pg.evaluate("""() => { const K = __vb.K, A = K.neu(5); K.bot(A, {max: 2600});
      while (A.trip || A.karten.length || K.phase(A) > 0.3 || K.phase(A) < 0.1 || A.wetter === 'sturm') { if (A.karten.length) K.botKarte(A); else K.step(A, 1); }
      const neu = () => { const S = JSON.parse(JSON.stringify(A)); S.r = {holz: 5, essen: 8, wasser: 8}; K.tun(S, 'ort_see'); return S; };
      const lauf = (S, i, leer) => { while (!S.karten.length) K.step(S, 0.5); if (leer) S.r.essen = 0; const r = S.trip.bis - S.t, v = {...S.r}; K.karteZu(S, i); return [(S.trip.bis - S.t) / r, S.r.essen - v.essen, S.r.holz - v.holz, S.muede]; };
      const o = [0, 1, 2].map(i => lauf(neu(), i)), S = neu(); S.muede = false; o.push(lauf(S, 0, true));
      const T = neu(); K.step(T, 40 - (T.t - T.trip.ab)); while (T.karten.length) K.botKarte(T); delete T.trip.weg; T.karten = [];
      const L = K.migriere({v: 2, s: JSON.parse(JSON.stringify(T))}); let n = 0; while (L.trip && n++ < 400) { if (L.karten.length) K.botKarte(L); else K.step(L, 1); }
      return {o, alt: !L.trip}; }""")
    o = w["o"]
    if [round(x[0], 2) for x in o] != [0.5, 1.5, 1, 0.5] or o[0][1] != -1 or o[1][2] != 3 or o[3][1] != 0 or not o[3][3] or not w["alt"]:
        f(name, f"die drei Wege wirken nicht wie abgemacht ({w})")
    m2 = pg.evaluate("() => [1, 2, 3, 4, 5, 6, 7, 8].map(s => { const S = __vb.K.neu(s); __vb.K.bot(S); const r = __vb.K.bot(S, {kapitel: 2}); return [r.k2 ? r.k2.min : 999, r.ende, r.k2 ? r.k2.tage : 0, r.k2 && r.k2.fest]; })")
    ms2 = sorted(x[0] for x in m2)
    if not all(x[1] for x in m2):
        f(name, f"Balance Kapitel 2: nicht jeder Lauf erreicht das Ende ({m2})")
    if not (15 <= ms2[len(ms2) // 2] <= 60):
        f(name, f"Balance Kapitel 2: Mitte {ms2[len(ms2) // 2]} min (soll 15–60)")
    print(f"  {d}: Balance Kapitel 2 – {ms2[0]}–{ms2[-1]} min (Mitte {ms2[len(ms2) // 2]} min), {min(x[2] for x in m2)}–{max(x[2] for x in m2)} Spieltage, "
          f"Hütte sturmfest in {sum(1 for x in m2 if x[3])} von {len(m2)} Läufen", flush=True)
    ctx.close()

    # ---- alte Spielstände (Fassung 1 aus Kapitel 1) laufen in Kapitel 2 weiter ----
    name = "alter Spielstand"
    ctx, pg = seite(name, {"width": 390, "height": 844}, True)
    alt = pg.evaluate("""() => { const K = __vb.K, alt = (S) => { delete S.k2; delete S.ende2; S.v = 1; return JSON.stringify({v: 1, s: S, zeit: Date.now()}); };
      const A = K.neu(7); K.bot(A); A.f.endeGesehen = true;
      for (let i = 0; i < 3; i++) K.log(A, 'me', 'Ich an deiner Stelle: Die Station misst. Kapitel 1 ist geschafft.');
      const B = K.neu(8); K.bot(B, {max: 1800}); while (B.karten.length) K.karteZu(B, 0);
      return [alt(A), alt(B)]; }""")
    ctx.close()
    # die Seite speichert beim Verlassen selbst – darum jeden alten Stand in einem frischen Kontext vor dem ersten Laden einsetzen
    einsetzen = "(() => { if (!sessionStorage.getItem('altGesetzt')) { localStorage.setItem('mw-verschollen-v1', %s); sessionStorage.setItem('altGesetzt', '1'); } })();"
    ctx, pg = seite(name, {"width": 390, "height": 844}, True, init=einsetzen % json.dumps(alt[0]))
    pg.wait_for_timeout(500)
    if not S(pg, "S.ende && S.v === 2 && S.k2 === null"):
        f(name, "ein Spielstand vom Ende von Kapitel 1 (Fassung 1) wird nicht richtig geladen")
    if not pg.locator("#bK2").is_visible():
        f(name, "nach dem Laden eines alten Spielstands fehlt einmal das Schlussbild mit «Kapitel 2 beginnen»")
    else:
        bild(pg, "14_alter_stand_angebot")
        tippe(pg, True, "#bK2", name); pg.wait_for_timeout(300)
        if not S(pg, "!!S.k2") or "Drei Tage" not in pg.locator("#karte").inner_text():
            f(name, "«Kapitel 2 beginnen» startet Kapitel 2 nicht")
    if S(pg, "S.log.filter(e => e.s === 'Ich an deiner Stelle: Die Station misst. Kapitel 1 ist geschafft.').length") != 3:
        f(name, "das Tagebuch des alten Spielstands wurde verändert")
    zu(pg)
    r = pg.evaluate("() => __vb.bot({kapitel: 2})")
    if not r.get("ende"):
        f(name, f"vom Ende von Kapitel 1 aus erreicht der Test-Spieler das Ende von Kapitel 2 nicht ({r.get('k2')})")
    for u in sorted(set(pg.aussen)):
        f(name, f"Anfrage nach aussen {u}")
    ctx.close()
    ctx, pg = seite(name, {"width": 390, "height": 844}, True, init=einsetzen % json.dumps(alt[1]))
    pg.wait_for_timeout(300)
    if not S(pg, "S.f.draussen && !S.ende && S.k2 === null"):
        f(name, "ein Spielstand mitten aus Kapitel 1 (Fassung 1) wird nicht richtig geladen")
    r = pg.evaluate("() => { const a = __vb.bot(); const b = __vb.bot({kapitel: 2}); return [a.ende, b.ende]; }")
    if r != [True, True]:
        f(name, f"von der Mitte von Kapitel 1 aus geht es nicht bis zum Ende von Kapitel 2 ({r})")
    for u in sorted(set(pg.aussen)):
        f(name, f"Anfrage nach aussen {u}")
    ctx.close()

    # ---- Spieltempo (GS-1.20): ⏩ 1× / 2× / 4×, ⏸, Karten halten die Zeit an, Tempo im Spielstand ----
    name = "Tempo"
    ctx, pg = seite(name, {"width": 390, "height": 844}, True)
    pg.evaluate("() => { __vb.bot({max: 700}); }"); zu(pg)
    pg.evaluate("() => { const S = __vb.S(); S.feuer = 4; S.r.holz = 20; __vb.step(0.01); }")
    def rate(sek=2.0):
        t0 = S(pg, "S.t"); pg.wait_for_timeout(int(sek * 1000)); return (S(pg, "S.t") - t0) / sek
    b = pg.locator("#bTempo")
    if not b.is_visible():
        f(name, "kein Knopf «⏩ 1×»")
    else:
        bb = b.bounding_box()
        if bb["width"] < 43.9 or bb["height"] < 43.9:
            f(name, f"Tempo-Knopf nur {bb['width']:.0f} × {bb['height']:.0f} px")
        r1 = rate()
        if not 0.7 <= r1 <= 1.4:
            f(name, f"bei 1× läuft die Spieluhr {r1:.2f}× so schnell")
        stufen = []
        for soll in (2, 4):
            tippe(pg, True, "#bTempo", name); pg.wait_for_timeout(100)
            stufen.append((S(pg, "S.tempo"), b.inner_text().strip()))
        if stufen != [(2, "⏩ 2×"), (4, "⏩ 4×")]:
            f(name, f"Antippen schaltet nicht 1× → 2× → 4× ({stufen})")
        r4 = rate()
        if not 3.2 <= r4 <= 4.6:
            f(name, f"bei 4× läuft die Spieluhr {r4:.2f}× so schnell (soll 4)")
        # ein ganzer Tag dauert bei 4× ein Viertel: 300 s Spieluhr = 75 s wirklich
        print(f"  {d}: Tempo – 1× {r1:.2f}, 4× {r4:.2f} Spielsekunden pro Sekunde -> ein Tag dauert bei 4× {300 / max(r4, 0.01):.0f} s statt {300 / max(r1, 0.01):.0f} s", flush=True)
        # gespeichert
        pg.wait_for_timeout(300)
        pg.reload(); pg.wait_for_function("() => window.__vb", timeout=10000); pg.wait_for_timeout(300)
        if S(pg, "S.tempo") != 4 or pg.locator("#bTempo").inner_text().strip() != "⏩ 4×":
            f(name, "das Tempo 4× bleibt nach dem Neuladen nicht")
        # eine Karte hält die Zeit an und sagt es
        pg.evaluate("() => { const S = __vb.S(); S.karten.push({art: 'bild', bild: 'aussen', titel: 'Test', z: ['Eine Testkarte.']}); __vb.step(0.01); }")
        t0 = S(pg, "S.t"); pg.wait_for_timeout(1200)
        if S(pg, "S.t") != t0:
            f(name, "bei offener Karte läuft die Zeit weiter")
        if "Zeit steht still" not in pg.locator("#karte").inner_text():
            f(name, "die Karte sagt nicht, dass die Zeit stillsteht")
        tippe(pg, True, "#karte [data-zu]", name)
        # Pause
        tippe(pg, True, "#bPause", name)
        t0 = S(pg, "S.t"); pg.wait_for_timeout(1200)
        if S(pg, "S.t") != t0 or not pg.locator("#pauseBand").is_visible():
            f(name, "⏸ hält die Zeit nicht an")
        tippe(pg, True, "#pauseBand", name)
        if rate(1.0) < 2.5:
            f(name, "nach der Pause läuft die Zeit nicht wieder 4×")
        # Feuer aus bei 4× -> zurück auf 1×
        pg.evaluate("() => { const S = __vb.S(); S.feuer = 1; S.fz = 1000; S.leute.livia = 0; }")
        pg.wait_for_timeout(600)
        if S(pg, "S.feuer") != 0 or S(pg, "S.tempo") != 1:
            f(name, f"geht bei 4× das Feuer aus, soll das Tempo auf 1× zurück ({S(pg, 'S.feuer')}, {S(pg, 'S.tempo')})")
        masse(pg, name, 390)
        # bei 4× bis zum Ende (der Test-Spieler rechnet auf der Spieluhr, das Tempo ändert die Regeln nicht)
        pg.evaluate("() => { __vb.S().tempo = 4; }")
        r = pg.evaluate("() => __vb.bot()")
        if not r.get("ende"):
            f(name, f"bei 4× erreicht der Test-Spieler das Ende nicht ({r})")
        bild(pg, "7_tempo_4x_ende")
    for u in sorted(set(pg.aussen)):
        f(name, f"Anfrage nach aussen {u}")
    ctx.close()

    # ---- Blinkzeichen beim Neustart der Station (Besitzer 24.12.2026, V1): selbst nachtippen, nach zwei Fehlern hilft MoveEye ----
    name = "Blinkzeichen"
    ctx, pg = seite(name, {"width": 390, "height": 844}, True)
    pg.evaluate("() => { const S = __vb.S(), da = () => S.karten[0] && S.karten[0].art === 'blink'; while (!da() && !S.ende) __vb.bot({max: S.echt + 1}); }")
    pg.wait_for_timeout(300)
    if not pg.locator("[data-blink]").count():
        f(name, "beim Neustart der Station kommt die Karte zum Nachtippen nicht")
    else:
        masse(pg, name, 390)
        if S(pg, "S.station") != 4:
            f(name, "die Station misst schon vor dem Blinkzeichen")
        t0 = S(pg, "S.t"); pg.wait_for_timeout(700)
        if S(pg, "S.t") != t0:
            f(name, "die Zeit läuft beim Nachtippen weiter (kein Zeitdruck abgemacht)")
        hilfe = lambda: (pg.locator("#karte .hilf").count(), "MoveEye" in pg.locator("#karte .antwort").inner_text())
        tippe(pg, True, '[data-blink="l"]', name)
        if hilfe() != (0, False):
            f(name, "MoveEye hilft schon nach einem Fehler")
        tippe(pg, True, '[data-blink="k"]', name); tippe(pg, True, '[data-blink="l"]', name)
        if hilfe() != (1, True) or S(pg, "S.karten[0].ein") != "":
            f(name, f"nach zwei Fehlern hilft MoveEye nicht ({hilfe()})")
        bild(pg, "15_blinkzeichen")
        tippe(pg, True, '[data-blink="k"]', name)
        pg.reload(); pg.wait_for_function("() => window.__vb", timeout=10000); pg.wait_for_timeout(200)
        if S(pg, "S.karten[0].ein + S.karten[0].fehler") != "k2":
            f(name, "das halb getippte Zeichen ist nach dem Neuladen weg")
        pg.focus('[data-blink="k"]'); pg.keyboard.press("Enter"); pg.keyboard.press("Space")     # Tastatur
        tippe(pg, True, '[data-blink="l"]', name)
        if S(pg, "S.station") != 5 or "Die Station misst" not in pg.locator("#karte").inner_text():
            f(name, "nach dem richtigen Zeichen misst die Station nicht")
    ctx.close()

    # ---- Kletterstelle am Felsturm (Besitzer 24.12.2026, V3): fünf Griffe der Reihe nach, Livia sichert, kein Abstürzen ----
    for name, vp in (("Kletterstelle", {"width": 390, "height": 844}), ("Kletterstelle quer", {"width": 844, "height": 390}), ("Kletterstelle iPad", {"width": 820, "height": 1180})):
        ctx, pg = seite(name, vp, True, {"reduced_motion": "reduce"} if "iPad" in name else None)
        pg.evaluate("() => __vb.bot()"); pg.wait_for_timeout(200); tippe(pg, True, "#bWeiter", name)
        pg.evaluate("() => { const S = __vb.S(), da = () => S.karten[0] && S.karten[0].art === 'griff'; while (!da() && !S.ende2) __vb.bot({kapitel: 2, max: S.echt + 1}); }")
        pg.wait_for_timeout(400)
        n = pg.locator("[data-griff]").count()
        if n != 5:
            f(name, f"am Felsturm sind {n} statt 5 Griffe zu sehen"); ctx.close(); continue
        masse(pg, name, vp["width"])
        # jeder Griff liegt auf seiner Zeichnung (Bild 4:3) und keiner überdeckt den andern
        lage = pg.evaluate("""() => { const q = document.querySelector('#karte .bild').getBoundingClientRect();
          return {v: q.width / q.height, g: [...document.querySelectorAll('[data-griff]')].map(b => { const r = b.getBoundingClientRect(); return [r.x + r.width / 2, r.y + r.height / 2, r.width]; })}; }""")
        nah = min(((a[0] - b[0]) ** 2 + (a[1] - b[1]) ** 2) ** 0.5 for i, a in enumerate(lage["g"]) for b in lage["g"][:i])
        if abs(lage["v"] - 4 / 3) > 0.02 or nah < lage["g"][0][2]:
            f(name, f"Griffe liegen nicht auf dem Bild oder überdecken sich ({lage['v']:.2f}, {nah:.0f} px)")
        k0 = S(pg, "JSON.stringify([S.r, S.muede, S.t])")
        tippe(pg, True, '[data-griff="4"]', name)
        if S(pg, "S.karten[0].n") != 0 or pg.locator('[data-griff="0"].hilf').count() != 1 or "halte dich" not in pg.locator("#karte .antwort").inner_text():
            f(name, "ein falscher Griff: Livia hält dich nicht oder der richtige leuchtet nicht")
        if S(pg, "JSON.stringify([S.r, S.muede, S.t])") != k0 or pg.locator("#karte [data-zu]").is_visible():
            f(name, "ein falscher Griff kostet etwas oder man kommt ohne Klettern hinauf")
        for i in (0, 1):
            tippe(pg, True, f'[data-griff="{i}"]', name)
        pg.wait_for_timeout(700)
        if not pg.evaluate("() => { const r = document.querySelector('#karte .seil').getBoundingClientRect(); return r.height > 20; }"):
            f(name, "das Seil verschwindet")
        if "iPad" in name and pg.evaluate("() => getComputedStyle(document.querySelector('#karte .kletterer')).transitionProperty") != "none":
            f(name, "«Bewegung reduzieren»: die Figur gleitet trotzdem")
        bild(pg, "17_" + name.lower().replace(" ", "_"))
        pg.reload(); pg.wait_for_function("() => window.__vb", timeout=10000); pg.wait_for_timeout(200)
        if S(pg, "S.karten[0].n") != 2:
            f(name, "die geschafften Griffe sind nach dem Neuladen weg")
        for i in (2, 3, 4):
            pg.focus(f'[data-griff="{i}"]'); pg.keyboard.press("Enter")          # Tastatur
        if S(pg, "!!S.k2.biwak"):
            f(name, "man ist oben, bevor «Oben ankommen» angetippt ist")
        tippe(pg, True, "#karte [data-zu]", name)
        if not S(pg, "S.k2.biwak") or "Biwakschachtel" not in pg.locator("#karte").inner_text():
            f(name, "nach fünf Griffen kommt man nicht bei der Biwakschachtel an")
        ctx.close()

    # ---- iPhone quer ----
    name = "iPhone quer"
    ctx, pg = seite(name, {"width": 844, "height": 390}, True)
    pg.evaluate("() => __vb.bot({max: 2200})"); zu(pg); pg.wait_for_timeout(300)
    for t in ("lager", "tal", "leute"):
        tippe(pg, True, f'#tabs [data-tab="{t}"]', name); pg.wait_for_timeout(200)
        masse(pg, f"{name} Reiter {t}", 844)
    bild(pg, "6_quer")
    ctx.close()

    # ---- PC mit Maus ----
    name = "PC"
    ctx, pg = seite(name, {"width": 1280, "height": 800}, False)
    akt(pg, False, "anblasen", name); akt(pg, False, "anblasen", name)
    if not S(pg, "S.f.feuerAn"):
        f(name, "mit der Maus lässt sich das Feuer nicht anblasen")
    ctx.close()

    # ---- ohne Speicher, Bewegung reduziert ----
    name = "ohne Speicher"
    ctx, pg = seite(name, {"width": 390, "height": 844}, True, {"reduced_motion": "reduce"},
                    "Object.defineProperty(window, 'localStorage', {get() { throw new Error('gesperrt'); }});")
    akt(pg, True, "anblasen", name); akt(pg, True, "anblasen", name)
    if not S(pg, "S.f.feuerAn"):
        f(name, "ohne Speicher läuft das Spiel nicht")
    an = pg.evaluate("() => { const e = document.querySelector('#szene .a-flack'); return e ? getComputedStyle(e).animationName : 'kein Feuer'; }")
    if an not in ("none", "kein Feuer"):
        f(name, f"«Bewegung reduzieren»: das Feuer flackert trotzdem ({an})")
    ctx.close()


# «Spurlos» (GS-1.29, Quelle games/spurlos/, Test-Haken window.SP). Mehrere Handys und Monitor: werkzeuge/spurlos_fern_test.py
def spurlos_pruefen(br, base, fehler, bilder):
    """Agent gegen drei Jäger, allein gegen den Computer: Titel ohne Überbreite, Knöpfe gross genug, «Mit mehreren Geräten» ausgeblendet
    (kein MoveEye hinter diesem Server), je eine ganze Partie als Agent (kleine Stadt) und als Jäger (grosse Stadt) nur mit Antippen,
    nie mehr als zwei Knöpfe; keine Anfrage nach aussen, keine JavaScript-Fehler"""
    d, url = "spurlos", f"{base}/g/spurlos/index.html"

    def f(name, text):
        fehler.append(f"{d} {name}: {text}")
    for name, vp, mobil, gross in (("iPhone Agent", {"width": 390, "height": 844}, True, 0), ("iPad Jäger", {"width": 1180, "height": 820}, True, 1)):
        ctx = br.new_context(viewport=vp, is_mobile=mobil, has_touch=True)
        aussen = []
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith((base, "data:", "blob:")) else (aussen.append(r.request.url[:100]), r.abort()))
        ctx.add_init_script("localStorage.setItem('spurlos-ich', JSON.stringify({tipps: true, av: -1}))")
        pg = ctx.new_page()
        pg.on("pageerror", lambda e, n=name: f(n, f"JavaScript: {str(e)[:300]}"))
        pg.goto(url, wait_until="load", timeout=30000)
        pg.wait_for_timeout(1500)
        if pg.evaluate("document.documentElement.scrollWidth") > vp["width"]:
            f(name, "Titel breiter als der Bildschirm")
        klein = pg.evaluate("[...document.querySelectorAll('button, a, summary')].filter(b => { const r = b.getBoundingClientRect(); return r.width && (r.width < 44 || r.height < 44); }).map(b => b.id || b.textContent)")
        if klein:
            f(name, f"Knöpfe kleiner als 44 px: {klein[:4]}")
        if pg.is_visible("#mehr") or pg.is_visible("#monS"):
            f(name, "«Mit mehreren Geräten» ist sichtbar, obwohl keine Leitung da ist")
        if bilder:
            pg.screenshot(path=os.path.join(bilder, f"spurlos_{name.replace(' ', '_')}.png"))
        if gross:
            pg.locator("#wahl .stadtw button").nth(1).tap()
        pg.tap("#soloJ" if gross else "#soloA")
        ende = time.time() + 150
        while time.time() < ende and pg.evaluate("!SP.S || SP.S.ph !== 'ende'"):
            t, k = pg.inner_text("#frage"), pg.locator("#kn button")
            n = k.count()
            if n > 2:
                f(name, f"mehr als zwei Knöpfe bei «{t}»")
                break
            z = pg.evaluate("SP.ziele") if any(w in t for w in ("Wohin", "beginnt", "Bis wohin")) else []
            if z:
                pg.wait_for_function("SP.ruht")
                pg.touchscreen.tap(*pg.evaluate("i => SP.px(i)", z[len(z) // 2]))
                pg.wait_for_timeout(100)
                k, n = pg.locator("#kn button"), pg.locator("#kn button").count()
            if n and "beginnt" not in t:
                k.first.tap()
            pg.wait_for_timeout(60)
        if pg.evaluate("!SP.S || SP.S.ph !== 'ende' || Number(SP.g) !== %d" % gross):
            f(name, f"Partie nicht fertig: «{pg.inner_text('#frage')}»")
        else:
            if bilder:
                pg.wait_for_timeout(800)
                pg.screenshot(path=os.path.join(bilder, f"spurlos_{name.replace(' ', '_')}_ende.png"))
            # der Schluss-Film läuft noch, das neue Spiel (ohne Fluchtweg) ist schon da: ein Bild malen darf nicht stolpern (28.12.2026)
            pg.wait_for_function("(() => { try { SP.film = 100; return true; } catch (e) { return false; } })()", timeout=8000)
            g = pg.evaluate("(() => { const w = SP.P.weg; SP.film = 100; SP.P.weg = null; try { SP.messe(1); return ''; } catch (e) { return String(e); } finally { SP.P.weg = w; } })()")
            if g:
                f(name, f"neues Spiel während des Schluss-Films: {g}")
        ctx.close()
        if aussen:
            f(name, f"Anfrage nach aussen: {aussen[:2]}")


# «Gipfeltreffen» (GS-1.23, Quelle games/gipfeltreffen/, Test-Haken window.GT, siehe Ende von index.html)
def gipfeltreffen_pruefen(br, base, fehler, bilder):
    """Koop-Spiel, drei Levels: am iPhone (Touch) und am PC Titel ohne Überbreite, «Zwei Handys» zeigt «Raum eröffnen»
    und startet kein Solo-Spiel, «Los» startet allein, Antippen lässt laufen, lange Drücken spannt
    das Seil; der Test-Spieler (GT.bot) schafft jedes Level mit 2, 3 und 6 Figuren allein und zusammen an einem Gerät;
    keine Anfrage nach aussen, keine JavaScript-Fehler"""
    d = "gipfeltreffen"
    url = f"{base}/g/{d}/index.html"

    def f(name, text):
        fehler.append(f"{d} {name}: {text}")

    for name, vp, mobil in (("iPhone", {"width": 390, "height": 844}, True), ("PC", {"width": 1280, "height": 800}, False)):
        ctx = br.new_context(viewport=vp, is_mobile=mobil, has_touch=mobil, device_scale_factor=2 if mobil else 1)
        aussen = []
        ctx.route("**/*", lambda r: r.continue_() if r.request.url.startswith(base) or r.request.url.startswith(("data:", "blob:"))
                  else (aussen.append(r.request.url[:100]), r.abort()))
        pg = ctx.new_page()
        pg.on("pageerror", lambda e, n=name: f(n, f"JavaScript: {str(e)[:300]}"))
        pg.on("console", lambda m, n=name: f(n, f"console.error: {m.text[:200]}") if m.type == "error" else None)
        pg.goto(url, wait_until="load", timeout=30000)
        pg.wait_for_function("() => window.GT && document.querySelectorAll('#figs .fk').length === 6", timeout=10000)
        if pg.evaluate("document.documentElement.scrollWidth") > vp["width"]:
            f(name, "Titel breiter als der Bildschirm")
        klein = pg.evaluate("""() => [...document.querySelectorAll('#titel button, #titel a')].filter(b => { const r = b.getBoundingClientRect();
            return r.width && (r.width < 44 || r.height < 44); }).length""")
        if klein:
            f(name, f"{klein} Knöpfe im Titel kleiner als 44 px")
        tippe = pg.tap if mobil else pg.click
        tippe('#modi [data-m="fern"]')
        if pg.is_hidden("#fNeu") or not pg.is_hidden("#los") or not pg.is_hidden("#spiel"):
            f(name, "«Zwei Handys» zeigt «Raum eröffnen» nicht oder startet ein Spiel")
        if pg.evaluate("[...document.querySelectorAll('#fern *')].some(e => e.getBoundingClientRect().right > innerWidth + 1)"):
            f(name, "«Zwei Handys» breiter als der Bildschirm")
        tippe('#modi [data-m="solo"]'); tippe("#los")
        pg.wait_for_timeout(300)
        pg.evaluate("GT.pause(true)")
        x, y = pg.evaluate("GT.screen(4, 31)")
        if mobil:
            pg.touchscreen.tap(x, y)
        else:
            pg.mouse.click(x, y)
        if not pg.evaluate("GT.state().figs[0].path"):
            f(name, "Antippen einer Stelle lässt die Figur nicht laufen")
        pg.evaluate("GT.run(3)")
        x, y = pg.evaluate("GT.screen(4, 30)")
        pg.mouse.move(x, y); pg.mouse.down(); pg.wait_for_timeout(650); pg.mouse.up()
        pg.evaluate("GT.run(2)")
        if not pg.evaluate("GT.state().bridge"):
            f(name, "lange Drücken auf die Kluft spannt kein Seil")
        pg.evaluate("GT.pause(false)")
        for ids in (["kletterin", "hund"], ["traeger", "lampe", "funker"], ["kletterin", "traeger", "lampe", "spaeherin", "funker", "hund"]):
            for modus in ("solo", "multi"):
                for lv in range(3):
                    s_ = pg.evaluate("([i, m, l]) => { GT.start(i, m, l); return GT.bot(); }", [ids, modus, lv])
                    if not s_.get("won") or s_.get("schreck") or s_.get("rutsche"):
                        f(name, f"Level {lv + 1}: Test-Spieler kommt mit {len(ids)} Figuren ({modus}) nicht sauber ins Ziel")
        if pg.is_hidden("#ende"):
            f(name, "kein Bild «Alle im Ziel!»")
        if bilder:
            pg.wait_for_timeout(1500)
            pg.screenshot(path=os.path.join(bilder, f"gipfeltreffen_{name}.png"))
        if aussen:
            f(name, "Anfrage nach aussen: " + ", ".join(aussen[:3]))
        ctx.close()


def schach_pruefen(br, pw, base, fehler, bilder):
    d = "schach"
    url = f"{base}/g/{d}/index.html?test=1"
    mess = {}

    def f(name, text):
        fehler.append(f"{d} {name}: {text}")

    def seite(name, geraet=None, ohne_wasm=False, ohne_speicher=False, nacht=False, **kw):
        ctx = br.new_context(**(dict(geraet) if geraet else {}), **kw)
        if nacht:                                                     # Rotlicht von MoveEye (gleicher Ursprung: «mw-night»)
            ctx.add_init_script("try { localStorage.setItem('mw-night', '1'); } catch (e) {}")
        aussen = []

        def weg(r):
            u = r.request.url
            if not u.startswith(base) and not u.startswith(("data:", "blob:")):
                aussen.append(u[:100]); return r.abort()
            if ohne_wasm and u.split("?")[0].endswith(".wasm"):
                return r.abort()
            return r.continue_()
        ctx.route("**/*", weg)
        if ohne_speicher:
            ctx.add_init_script("for (const k of ['getItem', 'setItem', 'removeItem']) Storage.prototype[k] = () => { throw new Error('SecurityError'); };")
        pg = ctx.new_page()
        pg.on("pageerror", lambda e: None if ohne_wasm and ("wasm" in str(e).lower() or "Failed to fetch" in str(e)) else f(name, f"JavaScript: {str(e)[:300]}"))
        pg.on("console", lambda m: f(name, f"console.error: {m.text[:200]}") if m.type == "error" and not (ohne_wasm and ("wasm" in m.text.lower() or "Failed to load resource" in m.text)) else None)
        pg.__aussen = aussen
        pg.goto(url, wait_until="load", timeout=30000)
        pg.wait_for_function("() => window.__schach && document.querySelectorAll('#brett piece').length >= 32", timeout=10000)
        pg.evaluate("""() => { window.__anim = 0; new MutationObserver(l => { for (const m of l) if (m.target.classList && m.target.classList.contains('anim')) __anim++; })
          .observe(document.getElementById('brett'), {subtree: true, attributes: true, attributeFilter: ['class']}); }""")
        return ctx, pg

    def z(pg):
        return pg.evaluate("() => __schach.zustand()")

    def bild(pg, was):
        if bilder:
            pg.wait_for_timeout(350)
            pg.screenshot(path=os.path.join(bilder, f"schach_{was}.png"))

    def tippe(pg, feld, touch=True):
        p = pg.evaluate("f => __schach.feld(f)", feld)
        (pg.touchscreen.tap if touch else pg.mouse.click)(p["x"], p["y"])
        pg.wait_for_timeout(120)

    def druecke(pg, sel, touch=True):
        (pg.locator(sel).tap if touch else pg.locator(sel).click)()
        pg.wait_for_timeout(120)

    def warte(pg, js, ms=15000, arg=None):
        pg.wait_for_function(js, arg=arg, timeout=ms, polling=40)

    def motor(pg, art="wasm", ms=20000):
        warte(pg, "a => __schach.zustand().bereit && __schach.zustand().motor === a", ms, art)

    def stelle(pg, fen, **o):
        pg.evaluate("([f, o]) => __schach.stelle(f, o)", [SCHACH_FEN.get(fen, fen) if fen else None, o])
        pg.wait_for_timeout(150)

    def balken(pg, name, wo, dreh=False):
        """GS-1.22: Balken links neben dem Brett, gleich hoch, ganz im Bild, Zahl passt hinein; Weiss unten (gedreht oben)"""
        m = pg.evaluate(SCHACH_BALKEN)
        if not m["da"]:
            f(name, f"{wo}: kein Bewertungsbalken"); return m
        if m["r"] > m["bl"] + 0.5 or m["l"] < -0.5 or m["w"] < 16 or abs(m["h"] - m["bw"]) > 1 or abs(m["t"] - m["bt"]) > 1:
            f(name, f"{wo}: Balken nicht links neben dem Brett / nicht gleich hoch ({m['l']:.0f}–{m['r']:.0f} × {m['h']:.0f}, Brett ab {m['bl']:.0f}, {m['bw']:.0f} px)")
        if m["zsw"] > m["zcw"] + 0.5 or m["zl"] < m["l"] - 0.5 or m["zr"] > m["r"] + 0.5 or m["zt"] < m["t"] - 0.5 or m["zu"] > m["u"] + 0.5:
            f(name, f"{wo}: die Zahl {m['text']!r} passt nicht in den Balken")
        richtig = abs(m["it"] - m["t"]) < 1 if dreh else abs(m["iu"] - m["u"]) < 1
        if m["ih"] > 1 and not richtig:
            f(name, f"{wo}: Weiss füllt den Balken von der falschen Seite (gedreht: {dreh})")
        return m

    def klein(pg, name, wo):
        k = pg.evaluate(SCHACH_KLEIN)
        if k:
            f(name, f"{wo}: Knöpfe unter 44 px: {', '.join(k[:6])}")

    def passt(pg, name, wo):
        m = pg.evaluate("""() => { const h = document.getElementById('haupt'), b = document.getElementById('brett').getBoundingClientRect(), k = document.getElementById('mw-back');
          return {breit: document.documentElement.scrollWidth > innerWidth + 1 || h.scrollWidth > h.clientWidth + 1, hoch: h.scrollHeight > h.clientHeight + 1, b: b.width, bh: b.height,
                  aus: b.left < -0.5 || b.right > innerWidth + 0.5 || b.top < 0 || b.bottom > innerHeight + 0.5, zurueck: !!k && getComputedStyle(k).display !== 'none', w: innerWidth}; }""")
        if m["breit"]:
            f(name, f"{wo}: die Seite läuft seitlich über den Bildschirm")
        if m["hoch"]:
            f(name, f"{wo}: nicht alles hat Platz (senkrecht)")
        if m["aus"] or abs(m["b"] - m["bh"]) > 1:
            f(name, f"{wo}: Brett nicht ganz sichtbar oder nicht quadratisch ({m['b']:.0f} × {m['bh']:.0f})")
        if m["zurueck"]:
            f(name, f"{wo}: der schwebende «✕ Zurück» ist sichtbar (das Spiel hat den eigenen Link «‹ Spiele»)")
        return m

    # ---------- 1. iPhone 13 hochkant: der ganze Ablauf ----------
    name = "iPhone"
    ctx, pg = seite(name, pw.devices["iPhone 13"])
    try:
        if not pg.locator("#dNeu").is_visible():
            f(name, "beim ersten Start fehlt das Fenster «Neues Spiel»")
        klein(pg, name, "Start")
        bild(pg, "01_start")
        # the state in the very moment of the tap: on a fast computer Stockfish has already rated the start position 0.12 s later («+0.3»)
        pg.evaluate("() => document.addEventListener('click', () => { window.__mwStart = JSON.parse(JSON.stringify(__schach.zustand())); }, {once: true})")
        druecke(pg, "#bSpielen")
        m = passt(pg, name, "Brett")
        if m["b"] + 28 < m["w"] - 4 or m["b"] < m["w"] - 40:
            f(name, f"Brett und Balken sind nicht so breit wie der Bildschirm ({m['b']:.0f} + 28 von {m['w']} px)")
        bm = balken(pg, name, "Start")
        st = pg.evaluate("() => window.__mwStart") or {"balken": {}, "einst": {}}
        if st["balken"].get("text") != "0.0" or not st["balken"].get("an") or not z(pg)["einst"]["balken"] or not z(pg)["balken"]["sichtbar"]:
            f(name, f"Balken beim Start nicht an / nicht 0.0: beim Tippen {st['balken']}, danach {z(pg)['balken']}")
        klein(pg, name, "Spiel")
        motor(pg)
        if "Stockfish" not in pg.inner_text("#info"):
            f(name, f"Info-Zeile nennt den Motor nicht: {pg.inner_text('#info')!r}")
        # Antippen zeigt die erlaubten Felder
        tippe(pg, "e2")
        n = pg.locator("#brett square.move-dest").count()
        if n != 2:
            f(name, f"e2 angetippt: {n} Zielfelder statt 2")
        bild(pg, "02_zielpunkte")
        tippe(pg, "g1")
        if pg.locator("#brett square.move-dest").count() != 2 or pg.locator("#brett square.selected").count() != 1:
            f(name, "Springer g1 angetippt: Zielfelder / Auswahl stimmen nicht")
        tippe(pg, "e2")
        t0 = pg.evaluate("() => performance.now()")
        tippe(pg, "e4")
        warte(pg, "() => __schach.zustand().zugNr >= 2 && __schach.zustand().menschDran", 8000)
        mess["erster Zug bis Antwort (Lern-Prüfung + Stufe 3) ms"] = round(pg.evaluate("() => performance.now()") - t0)
        st = z(pg)
        if st["zuege"][0] != "e2e4":
            f(name, f"Zug e2-e4 kam nicht an: {st['zuege']}")
        if pg.locator("#brett square.last-move").count() != 2:
            f(name, "der letzte Zug ist nicht markiert (2 Felder)")
        if pg.evaluate("() => __anim") < 1:
            f(name, "kein Zug wurde bewegt gezeigt (Klasse «anim» kam nie)")
        if mess["erster Zug bis Antwort (Lern-Prüfung + Stufe 3) ms"] > 5000:
            f(name, "die Antwort des Computers dauerte über 5 s")
        if "e4" not in pg.inner_text("#zuege") or "1." not in pg.inner_text("#zuege"):
            f(name, f"Zugliste: {pg.inner_text('#zuege')!r}")
        if not (st["toene"].get("zug", 0) + st["toene"].get("schlag", 0) >= 2) or st["tonLaeuft"] != "running":
            f(name, f"Töne: {st['toene']} / AudioContext {st['tonLaeuft']}")
        bild(pg, "03_letzter_zug")
        # GS-1.22 Bewertungsbalken: nach der Antwort des Computers rechnet der Worker kurz, die Zahl steht im Balken
        warte(pg, "() => { const a = __schach.zustand().analyse; return !!a && a.zugNr === 2; }", 6000)
        pg.wait_for_timeout(800)                                      # Übergang des Balkens (0,7 s)
        bz = z(pg)["balken"]
        if not re.fullmatch(r"0\.0|[+\u2212](\d\.\d|\d\d+)|\u2212?M\d+", bz["text"]) or not (2 < bz["prozent"] < 98):
            f(name, f"Balken nach 1. e4: Zahl / Füllung unpassend: {bz}")
        balken(pg, name, "nach 1. e4")
        # Tipp
        druecke(pg, "#bTipp")
        warte(pg, "() => !!__schach.zustand().tippPfeil", 6000)
        pg.wait_for_timeout(200)
        if pg.locator("#brett svg.cg-shapes g > *").count() < 1 or "Tipp:" not in pg.inner_text("#status"):
            f(name, f"Tipp: kein Pfeil oder kein Text ({pg.inner_text('#status')!r})")
        bild(pg, "04_tipp")
        tp = z(pg)["tippPfeil"]
        tippe(pg, tp[0]); tippe(pg, tp[1])                           # der empfohlene Zug: keine Warnung
        warte(pg, "() => __schach.zustand().zugNr >= 4 && __schach.zustand().menschDran", 8000)
        if pg.locator("#dWarn").is_visible() or z(pg)["tippPfeil"]:
            f(name, "nach dem empfohlenen Zug: Warnung oder Pfeil noch da")
        # Zug zurück (eigener Zug und Antwort)
        druecke(pg, "#bZurueck")
        st = z(pg)
        if st["zugNr"] != 2 or not st["menschDran"]:
            f(name, f"Zug zurück: {st['zugNr']} Halbzüge statt 2")
        # Bedenkzeit: unterste und oberste Stufe
        stelle(pg, "mitte", stufe=1, lern=False)
        for stufe in (1, 8):
            ms = [pg.evaluate("s => __schach.motorZug(s, 1000)", stufe) for _ in range(4 if stufe == 1 else 2)]
            mess[f"Stufe {stufe} Antwort ms (Bedenkzeit 1000)"] = [x["ms"] for x in ms]
            if any(not x["zug"] for x in ms) or max(x["ms"] for x in ms) > 1600:
                f(name, f"Stufe {stufe}: Antwort fehlt oder zu spät: {ms}")
        ms = pg.evaluate("() => __schach.motorZug(8, 300)")
        mess["Stufe 8 Antwort ms (Bedenkzeit 300)"] = ms["ms"]
        if not ms["zug"] or ms["ms"] > 900:
            f(name, f"Stufe 8 mit 0,3 s: {ms}")
        # GS-1.18 Vorziehen (Premove) gegen den Computer: der Computer überlegt hier künstlich 1,5 s länger (Zeit zum Vorziehen)
        pg.evaluate("() => { __schach.setze('balken', false); __schach.setze('zeit', 1000); window.__verz = 1500; window.__suche0 = Motor.suche; Motor.suche = a => new Promise(r => setTimeout(r, __verz)).then(() => __suche0(a)); }")

        def vorziehen(a_, b_, wo):
            try:
                warte(pg, "() => __schach.zustand().vorzugAn && !__schach.zustand().menschDran", 6000)
            except Exception:
                st = z(pg)
                f(name, f"Vorziehen ({wo}) geht nicht: am Zug {st['amZug']}, {st['zuege']}, Ende {st['ende']}, vorzugAn {st['vorzugAn']}"); return False
            tippe(pg, a_); tippe(pg, b_)
            try:
                warte(pg, "() => !!__schach.zustand().vorzug", 3000)
            except Exception:
                f(name, f"Vorzug {a_}-{b_} ({wo}) wurde nicht angenommen ({z(pg)['cgVorzug']})"); return False
            return True
        stelle(pg, None, stufe=8, lern=False)
        tippe(pg, "e2"); tippe(pg, "e4")
        if vorziehen("g1", "f3", "erlaubt"):
            if pg.locator("#brett square.current-premove:visible").count() != 2 or not pg.locator("#bVorzug").is_visible() or pg.locator("#bTipp").is_visible() \
                    or "Vorzug g1–f3" not in pg.inner_text("#status"):
                f(name, f"Vorzug: Markierung / «✕ Vorzug» / Status fehlen ({pg.inner_text('#status')!r})")
            klein(pg, name, "Vorzug")
            bild(pg, "13_vorzug")
            warte(pg, "() => __schach.zustand().zugNr >= 3", 12000)
            st = z(pg)
            zt = st["zugZeiten"]
            ms = round(zt[2]["t"] - zt[1]["t"]) if len(zt) >= 3 and zt[1] and zt[2] else None
            mess["Vorzug gespielt nach dem Computerzug ms"] = ms
            if st["zuege"][2] != "g1f3" or zt[2]["quelle"] != "vorzug" or ms is None or ms > 400:
                f(name, f"erlaubter Vorzug nicht sofort gespielt: {st['zuege']} / {ms} ms")
            pg.wait_for_timeout(300)
            st = z(pg)
            if st["vorzug"] or st["cgVorzug"] or pg.locator("#brett square.current-premove:visible").count():
                f(name, f"nach dem gespielten Vorzug ist die Markierung noch da ({st['vorzug']}, {st['cgVorzug']}, {pg.locator('#brett square.current-premove:visible').count()})")
        # nicht mehr erlaubt -> still weg
        stelle(pg, "vor_weg", stufe=8, lern=False)
        tippe(pg, "g1"); tippe(pg, "g8")
        if vorziehen("g8", "g1", "verworfen"):
            warte(pg, "() => __schach.zustand().zugNr >= 2 && __schach.zustand().menschDran && !__schach.zustand().vorzug", 12000)
            pg.wait_for_timeout(400)
            st = z(pg)
            if st["zugNr"] != 2 or st["zuege"][1] != "h8g8" or st["vorzugZahl"]["verworfen"] < 1 or pg.locator("#brett square.current-premove:visible").count() \
                    or pg.locator("#dUmw").is_visible() or pg.locator("#dWarn").is_visible():
                f(name, f"unerlaubter Vorzug: {st['zuege']} {st['vorzugZahl']}")
        # Umwandlung im Vorzug: immer Dame, kein Fenster
        stelle(pg, "vor_umw", stufe=8, lern=False)
        tippe(pg, "a1"); tippe(pg, "b1")
        if vorziehen("a7", "a8", "Umwandlung"):
            warte(pg, "() => __schach.zustand().zugNr >= 3", 12000)
            st = z(pg)
            if st["zuege"][2] != "a7a8q" or pg.locator("#dUmw").is_visible():
                f(name, f"Vorzug mit Umwandlung: {st['zuege']}")
        # aufheben: leeres Feld, «✕ Vorzug», neben das Brett; ein neuer ersetzt den alten (der Computer überlegt hier 8 s)
        pg.evaluate("() => { window.__verz = 8000; }")
        stelle(pg, None, stufe=8, lern=False)
        tippe(pg, "e2"); tippe(pg, "e4")
        for wie in ("Feld", "Knopf", "daneben", "ersetzt"):
            if not vorziehen("g1", "f3", wie):
                break
            if wie == "Feld":
                tippe(pg, "a5")
            elif wie == "Knopf":
                druecke(pg, "#bVorzug")
            elif wie == "daneben":
                druecke(pg, "#zuege")
            else:
                tippe(pg, "b1"); tippe(pg, "c3"); pg.wait_for_timeout(250)
                v = z(pg)["vorzug"]
                if not v or v["von"] != "b1" or pg.locator("#brett square.current-premove:visible").count() != 2:
                    f(name, f"neuer Vorzug ersetzt den alten nicht: {v}")
                tippe(pg, "h5")
            pg.wait_for_timeout(250)
            if z(pg)["vorzug"] or z(pg)["cgVorzug"] or pg.locator("#brett square.current-premove:visible").count():
                f(name, f"Vorzug aufheben ({wie}): bleibt stehen")
        warte(pg, "() => __schach.zustand().zugNr >= 2 && __schach.zustand().menschDran", 15000)
        pg.evaluate("() => { window.__verz = 1500; }")
        pg.wait_for_timeout(500)
        if z(pg)["zugNr"] != 2:
            f(name, f"aufgehobener Vorzug wurde trotzdem gespielt: {z(pg)['zuege']}")
        # Lern-Modus an bzw. Schalter aus: kein Vorziehen
        for wie in ("Lern-Modus", "Schalter"):
            pg.evaluate("w => w === 'Lern-Modus' ? __schach.setze('lern', true) : (__schach.setze('lern', false), __schach.setze('vorzug', false))", wie)
            stelle(pg, None, stufe=8, lern=wie == "Lern-Modus")
            tippe(pg, "e2"); tippe(pg, "e4")
            warte(pg, "() => __schach.zustand().zugNr >= 1 && !__schach.zustand().menschDran", 6000)
            tippe(pg, "g1")
            n = pg.locator("#brett square.premove-dest:visible").count()
            tippe(pg, "f3")
            pg.wait_for_timeout(300)
            if z(pg)["vorzugAn"] or z(pg)["cgVorzug"] or n:
                f(name, f"{wie}: Vorziehen geht trotzdem ({n} Felder)")
            warte(pg, "() => __schach.zustand().zugNr >= 2", 12000)
            pg.wait_for_timeout(300)
            if z(pg)["zugNr"] != 2:
                f(name, f"{wie}: es wurde trotzdem vorgezogen")
            if wie == "Lern-Modus" and pg.locator("#dWarn").is_visible():
                druecke(pg, "#bNochmal")
        pg.evaluate("() => { __schach.setze('vorzug', true); __schach.setze('lern', true); __schach.setze('balken', true); Motor.suche = __suche0; }")
        druecke(pg, "#bEinst")
        if not pg.locator("#schVorzug").is_visible() or "Vorziehen (Premove)" not in pg.inner_text("#schVorzug") or pg.get_attribute("#schVorzug", "aria-pressed") != "true":
            f(name, "Einstellungen: Schalter «Vorziehen (Premove)» fehlt oder ist nicht an")
        druecke(pg, "#schVorzug")
        if z(pg)["einst"]["vorzug"]:
            f(name, "Schalter «Vorziehen» schaltet nicht aus")
        druecke(pg, "#schVorzug"); druecke(pg, "#bEinstZu")
        # Lern-Modus: Dame einstellen
        stelle(pg, "dame", stufe=3, lern=True)
        tippe(pg, "d1"); tippe(pg, "d7")
        warte(pg, "() => !document.getElementById('dWarn').hidden", 6000)
        t = pg.inner_text("#warnText")
        if "Dame" not in t or "Trotzdem ziehen?" not in t:
            f(name, f"Lern-Modus: Warnung nennt die Dame nicht: {t!r}")
        klein(pg, name, "Warnung")
        bild(pg, "05_lern_warnung")
        druecke(pg, "#bNochmal")
        pg.wait_for_timeout(300)
        st = z(pg)
        if st["zugNr"] != 0 or st["fen"] != SCHACH_FEN["dame"] or not st["menschDran"] or pg.locator("#dWarn").is_visible():
            f(name, f"«Nochmal überlegen»: Zug nicht zurückgenommen ({st['fen']})")
        tippe(pg, "d1"); tippe(pg, "d7")
        warte(pg, "() => !document.getElementById('dWarn').hidden", 6000)
        druecke(pg, "#bTrotzdem")
        warte(pg, "() => __schach.zustand().zugNr >= 1", 3000)
        if z(pg)["zuege"][0] != "d1d7":
            f(name, "«Trotzdem ziehen»: der Zug gilt nicht")
        # ein guter Zug: keine Warnung (bester Zug des Motors)
        stelle(pg, "dame", stufe=3, lern=True)
        warte(pg, "() => !!__schach.zustand().analyse", 6000)
        a = z(pg)["analyse"]["zug"]
        tippe(pg, a[:2]); tippe(pg, a[2:4])
        warte(pg, "() => __schach.zustand().zugNr >= 1", 6000)
        if pg.locator("#dWarn").is_visible():
            f(name, "Lern-Modus warnt beim besten Zug")
        # Lern-Modus aus: kein Fenster
        stelle(pg, "dame", stufe=3, lern=False)
        tippe(pg, "d1"); tippe(pg, "d7")
        warte(pg, "() => __schach.zustand().zugNr >= 1", 3000)
        if pg.locator("#dWarn").is_visible():
            f(name, "Lern-Modus aus: trotzdem eine Warnung")
        # Narrenmatt: Warnung «matt», dann setzt der Computer (Stufe 8) matt
        stelle(pg, "narr", stufe=8, lern=True)
        tippe(pg, "g2"); tippe(pg, "g4")
        warte(pg, "() => !document.getElementById('dWarn').hidden", 6000)
        if "matt" not in pg.inner_text("#warnText"):
            f(name, f"Lern-Modus: Matt-Warnung fehlt: {pg.inner_text('#warnText')!r}")
        druecke(pg, "#bTrotzdem")
        warte(pg, "() => !!__schach.zustand().ende && !document.getElementById('dEnde').hidden", 8000)
        st = z(pg)
        if st["ende"] != {"art": "matt", "sieger": "b"} or "Schachmatt" not in pg.inner_text("#endeTitel") or "Schachmatt" not in pg.inner_text("#status"):
            f(name, f"Matt durch den Computer: {st['ende']} / {pg.inner_text('#endeTitel')!r}")
        if pg.locator("#brett square.check").count() != 1:
            f(name, "der König im Schach ist nicht hervorgehoben")
        druecke(pg, "#bEndeBrett")
        druecke(pg, "#bZurueck")
        st = z(pg)
        if st["ende"] or st["zugNr"] != 0 or not st["menschDran"]:
            f(name, f"Zug zurück nach dem Matt: {st['zugNr']} Halbzüge, Ende {st['ende']}")
        # selbst matt setzen
        stelle(pg, "matt1", stufe=1, lern=True)
        tippe(pg, "a1"); tippe(pg, "a8")
        warte(pg, "() => !!__schach.zustand().ende && !document.getElementById('dEnde').hidden", 6000)
        st = z(pg)
        if st["ende"] != {"art": "matt", "sieger": "w"} or "gewonnen" not in pg.inner_text("#endeTitel") or st["toene"].get("matt", 0) < 1:
            f(name, f"selbst matt gesetzt: {st['ende']} / {pg.inner_text('#endeTitel')!r}")
        if st["balken"]["text"] != "1\u20130" or st["balken"]["prozent"] != 100:
            f(name, f"Balken nach dem Matt: {st['balken']} statt «1–0» und voll")
        if st["san"][-1] != "Ta8#":
            f(name, f"deutsche Notation: {st['san']}")
        bild(pg, "06_spielende")
        # GS-1.22 Balken zeigt Matt: «M1» (Weiss setzt matt) und «−M1» (Schwarz), zu zweit an einem Gerät
        for fen_, soll, voll in (("matt1", "M1", 100), ("matt_s", "\u2212M1", 0)):
            stelle(pg, fen_, gegner="mensch", lern=False)
            try:
                warte(pg, "s => __schach.zustand().balken.text === s", 6000, soll)
            except Exception:
                pass
            bz = z(pg)["balken"]
            if bz["text"] != soll or bz["prozent"] != voll:
                f(name, f"Balken bei Matt in 1 ({fen_}): {bz} statt {soll!r}")
            balken(pg, name, f"Matt {soll}")
            if fen_ == "matt1":
                bild(pg, "06b_balken_matt")
        # Patt (mit Warnung, weil klar besser)
        stelle(pg, "patt", stufe=1, lern=True)
        tippe(pg, "g5"); tippe(pg, "g6")
        warte(pg, "() => !document.getElementById('dWarn').hidden", 6000)
        if "patt" not in pg.inner_text("#warnText"):
            f(name, f"Patt-Warnung: {pg.inner_text('#warnText')!r}")
        druecke(pg, "#bTrotzdem")
        warte(pg, "() => !!__schach.zustand().ende && !document.getElementById('dEnde').hidden", 4000)
        if z(pg)["ende"]["art"] != "patt" or "Patt" not in pg.inner_text("#endeTitel"):
            f(name, f"Patt: {z(pg)['ende']} / {pg.inner_text('#endeTitel')!r}")
        # Umwandlung: abbrechen, dann Springer
        stelle(pg, "umw", stufe=1, lern=False)
        tippe(pg, "a7"); tippe(pg, "a8")
        warte(pg, "() => !document.getElementById('dUmw').hidden", 3000)
        if pg.locator("#umw button").count() != 4:
            f(name, "Umwandlung: keine 4 Figuren zur Wahl")
        klein(pg, name, "Umwandlung")
        bild(pg, "07_umwandlung")
        druecke(pg, "#bUmwAbbr")
        pg.wait_for_timeout(250)
        if z(pg)["zugNr"] != 0 or z(pg)["fen"] != SCHACH_FEN["umw"]:
            f(name, "Umwandlung abgebrochen: der Bauer steht nicht wieder auf a7")
        tippe(pg, "a7"); tippe(pg, "a8")
        warte(pg, "() => !document.getElementById('dUmw').hidden", 3000)
        druecke(pg, "#umw button[data-u=n]")
        warte(pg, "() => __schach.zustand().zugNr >= 1", 3000)
        st = z(pg)
        if st["zuege"][0] != "a7a8n" or st["san"][0] != "a8S":
            f(name, f"Umwandlung in einen Springer: {st['zuege']} {st['san']}")
        # zu zweit: kein Computerzug, Rochade, en passant, automatisch drehen
        stelle(pg, "rochade", gegner="mensch", lern=False)
        tippe(pg, "e1"); tippe(pg, "g1")
        pg.wait_for_timeout(900)
        st = z(pg)
        if st["zugNr"] != 1 or st["san"] != ["0-0"] or not st["fen"].startswith("r3k2r/8/8/8/8/8/8/R4RK1 b") or not st["menschDran"]:
            f(name, f"zu zweit, kurze Rochade: {st['san']} {st['fen']}")
        tippe(pg, "e8"); tippe(pg, "c8")
        pg.wait_for_timeout(300)
        if z(pg)["san"] != ["0-0", "0-0-0"]:
            f(name, f"zu zweit, lange Rochade von Schwarz: {z(pg)['san']}")
        if "Weiss ist am Zug" not in pg.inner_text("#status"):
            f(name, f"zu zweit: Status {pg.inner_text('#status')!r}")
        stelle(pg, "ep", gegner="mensch", lern=False)
        tippe(pg, "e5"); tippe(pg, "d6")
        pg.wait_for_timeout(300)
        if not z(pg)["fen"].startswith("4k3/8/3P4/8/8/8/8/4K3 b"):
            f(name, f"en passant: {z(pg)['fen']}")
        pg.evaluate("() => __schach.setze('autodrehen', true)")
        stelle(pg, None, gegner="mensch", lern=False)
        tippe(pg, "e2"); tippe(pg, "e4")
        warte(pg, "() => __schach.zustand().drehung === 'b'", 3000)
        warte(pg, "() => { const a = __schach.zustand().analyse; return !!a && a.zugNr === 1; }", 6000)   # zu zweit rechnet der Balken für beide
        pg.wait_for_timeout(800)
        if not z(pg)["balken"]["dreh"]:
            f(name, "zu zweit: der Balken dreht nicht mit dem Brett")
        balken(pg, name, "zu zweit, gedreht", dreh=True)
        tippe(pg, "e7"); tippe(pg, "e5")
        warte(pg, "() => __schach.zustand().drehung === 'w' && __schach.zustand().zugNr === 2", 3000)
        pg.evaluate("() => __schach.setze('autodrehen', false)")
        druecke(pg, "#bDrehen")
        if z(pg)["drehung"] != "b" or pg.locator("#brett.orientation-black").count() != 1:
            f(name, "«Brett drehen» dreht nicht")
        # Remis: Wiederholung, 50 Züge, zu wenig Material
        stelle(pg, None, gegner="mensch", lern=False)
        for u in ("g1f3", "g8f6", "f3g1", "f6g8") * 2:
            pg.evaluate("u => __schach.ziehe(u)", u)
        if (z(pg)["ende"] or {}).get("art") != "wiederholung":
            f(name, f"dreimal dieselbe Stellung: {z(pg)['ende']}")
        stelle(pg, "50", gegner="mensch", lern=False)
        tippe(pg, "a1"); tippe(pg, "a2")
        pg.wait_for_timeout(250)
        if (z(pg)["ende"] or {}).get("art") != "50zuege":
            f(name, f"50-Züge-Regel: {z(pg)['ende']}")
        stelle(pg, "material", gegner="mensch", lern=False)
        tippe(pg, "e2"); tippe(pg, "f2")
        pg.wait_for_timeout(250)
        if (z(pg)["ende"] or {}).get("art") != "material" or "Remis" not in pg.inner_text("#status"):
            f(name, f"zu wenig Material: {z(pg)['ende']}")
        # Aufgeben (mit Rückfrage), geschlagene Figuren
        stelle(pg, "dame", stufe=1, lern=False)
        tippe(pg, "d1"); tippe(pg, "d7")
        warte(pg, "() => __schach.zustand().zugNr >= 2 && __schach.zustand().menschDran", 6000)
        druecke(pg, "#bAufgeben")
        if not pg.locator("#dFrage").is_visible():
            f(name, "Aufgeben ohne Rückfrage")
        druecke(pg, "#bFrageJa")
        warte(pg, "() => !!__schach.zustand().ende", 3000)
        if z(pg)["ende"] != {"art": "aufgabe", "sieger": "b"}:
            f(name, f"Aufgeben: {z(pg)['ende']}")
        # Einstellungen: Stufe, Bedenkzeit, Töne, Balken; Über
        druecke(pg, "#bEndeBrett") if pg.locator("#dEnde").is_visible() else pg.wait_for_timeout(700)
        if pg.locator("#dEnde").is_visible():
            druecke(pg, "#bEndeBrett")
        druecke(pg, "#bEinst")
        klein(pg, name, "Einstellungen")
        bild(pg, "08_einstellungen")
        pg.select_option("#selStufe2", "5"); pg.select_option("#selZeit", "500")
        druecke(pg, "#schTon"); druecke(pg, "#schBalken")
        druecke(pg, "#bEinstZu")
        st = z(pg)
        if st["einst"]["stufe"] != 5 or st["einst"]["zeit"] != 500 or st["einst"]["ton"] or st["einst"]["balken"] or pg.locator("#balken").is_visible():
            f(name, f"Einstellungen greifen nicht: {st['einst']}")
        m = passt(pg, name, "ohne Balken")
        if m["b"] < m["w"] - 1.5:
            f(name, f"ohne Balken: das Brett ist nicht so breit wie der Bildschirm ({m['b']:.0f} von {m['w']} px)")
        druecke(pg, "#bUeber")
        t = pg.inner_text("#dUeber")
        for wort in ("Chessground", "Stockfish", "chess.js", "js-chess-engine", "cburnett", "General Public License"):
            if wort not in t:
                f(name, f"«Über»: {wort} fehlt")
        bild(pg, "09_ueber")
        druecke(pg, "#bUeberZu")
        # Speichern und Weiterspielen
        druecke(pg, "#bNeu"); druecke(pg, "#segFarbe button[data-w=b]"); pg.select_option("#selStufe", "2"); druecke(pg, "#bSpielen")
        warte(pg, "() => __schach.zustand().zugNr >= 1 && __schach.zustand().menschDran", 8000)        # der Computer (Weiss) hat begonnen
        st = z(pg)
        if st["mensch"] != "b" or st["drehung"] != "b" or st["stufe"] != 2:
            f(name, f"mit Schwarz spielen: {st['mensch']} / Brett {st['drehung']} / Stufe {st['stufe']}")
        tippe(pg, "e7"); tippe(pg, "e6")
        warte(pg, "() => __schach.zustand().zugNr >= 3 && __schach.zustand().menschDran", 8000)
        vor = z(pg)
        pg.reload(wait_until="load")
        pg.wait_for_function("() => window.__schach && document.querySelectorAll('#brett piece').length > 0", timeout=10000)
        if not pg.locator("#dWeiter").is_visible():
            f(name, "nach dem Neuladen fehlt «Weiterspielen»")
        bild(pg, "10_weiterspielen")
        druecke(pg, "#bWeiter")
        st = z(pg)
        if st["fen"] != vor["fen"] or st["zuege"] != vor["zuege"] or st["mensch"] != "b" or st["stufe"] != 2 or st["drehung"] != "b":
            f(name, f"Weiterspielen: Stand stimmt nicht ({st['zuege']} statt {vor['zuege']})")
        if st["einst"]["zeit"] != 500 or st["einst"]["ton"] or st["einst"]["balken"] or st["einst"]["stufe"] != 2 or st["einst"]["farbe"] != "b":
            f(name, f"Einstellungen nach dem Neuladen: {st['einst']}")
        motor(pg)
        druecke(pg, "#bEinst"); druecke(pg, "#schBalken"); druecke(pg, "#bEinstZu")   # GS-1.22: wieder einschalten, Brett gedreht
        warte(pg, "() => { const a = __schach.zustand().analyse; return !!a && a.zugNr === 3; }", 6000)
        pg.wait_for_timeout(800)
        st = z(pg)
        if not (st["einst"]["balken"] and st["balken"]["sichtbar"] and st["balken"]["dreh"]):
            f(name, f"Balken lässt sich nicht wieder einschalten / dreht nicht mit (Schwarz unten): {st['balken']}")
        balken(pg, name, "wieder an, Schwarz unten", dreh=True)
        passt(pg, name, "Balken wieder an")
        tippe(pg, "d7"); tippe(pg, "d5")
        warte(pg, "() => __schach.zustand().zugNr >= 5", 8000)
        # Motor hängt: Wechsel auf den Ersatz, die Suche kommt trotzdem
        pg.evaluate("() => { const w = Motor._w, alt = w.postMessage.bind(w); w.postMessage = t => { if (!/^go/.test(t)) alt(t); }; }")
        r = pg.evaluate("() => __schach.motorZug(8, 300)")
        st = z(pg)
        mess["Motor hängt: Antwort vom Ersatz nach ms"] = r["ms"]
        if not r["zug"] or st["motor"] != "js" or "Ersatz" not in pg.inner_text("#info"):
            f(name, f"hängender Motor: kein Wechsel auf den Ersatz ({r}, Motor {st['motor']}, Info {pg.inner_text('#info')!r})")
        # Motor gegen Motor über die Regeln: kein unerlaubter Zug, kein Hängen
        pg.reload(wait_until="load")
        pg.wait_for_function("() => window.__schach", timeout=10000)
        motor(pg)
        for w, s, zeit in ((1, 1, 40), (1, 2, 40), (2, 3, 40), (3, 1, 40)):
            r = pg.evaluate("o => __schach.selbstspiel(o)", {"w": w, "s": s, "zeit": zeit, "max": 400})
            mess[f"Selbstspiel Stufe {w} gegen {s}"] = f"{r.get('halbzuege')} Halbzüge, Ende {(r.get('ende') or {}).get('art', 'Zuggrenze')}, längste Antwort {r.get('maxMs')} ms"
            if r.get("fehler") or r.get("zufall"):
                f(name, f"Selbstspiel {w} gegen {s}: {r}")
        if pg.__aussen:
            f(name, f"Anfragen nach aussen: {sorted(set(pg.__aussen))[:3]}")
    except Exception as e:
        f(name, f"{e.__class__.__name__}: {str(e)[:300]}")
    ctx.close()

    # ---------- 2. WebAssembly gesperrt: der Ersatz-Motor übernimmt von selbst ----------
    name = "ohne wasm"
    ctx, pg = seite(name, pw.devices["iPhone 13"], ohne_wasm=True)
    try:
        druecke(pg, "#bSpielen")
        t0 = pg.evaluate("() => performance.now()")
        motor(pg, "js", 25000)
        mess["Ersatz-Motor bereit nach ms (wasm gesperrt)"] = round(pg.evaluate("() => performance.now()") - t0)
        if "Ersatz-Motor" not in pg.inner_text("#info"):
            f(name, f"Info-Zeile: {pg.inner_text('#info')!r}")
        tippe(pg, "e2"); tippe(pg, "e4")
        warte(pg, "() => __schach.zustand().zugNr >= 2 && __schach.zustand().menschDran", 10000)
        druecke(pg, "#bTipp")
        warte(pg, "() => !!__schach.zustand().tippPfeil", 8000)
        stelle(pg, "dame", stufe=3, lern=True)
        tippe(pg, "d1"); tippe(pg, "d7")
        warte(pg, "() => !document.getElementById('dWarn').hidden", 8000)
        if "Dame" not in pg.inner_text("#warnText"):
            f(name, f"Lern-Modus mit dem Ersatz-Motor: {pg.inner_text('#warnText')!r}")
        druecke(pg, "#bNochmal")
        stelle(pg, "mitte", stufe=8, lern=False)
        ms = [pg.evaluate("s => __schach.motorZug(s, 1000)", s) for s in (1, 4, 8, 8)]
        mess["Ersatz-Motor Antwort ms (Stufen 1, 4, 8, 8)"] = [x["ms"] for x in ms]
        if any(not x["zug"] for x in ms) or max(x["ms"] for x in ms) > 4000:
            f(name, f"Ersatz-Motor: Antwort fehlt oder über 4 s: {ms}")
        r = pg.evaluate("o => __schach.selbstspiel(o)", {"w": 3, "s": 2, "zeit": 40, "max": 160})
        mess["Selbstspiel Ersatz-Motor Stufe 3 gegen 2"] = f"{r.get('halbzuege')} Halbzüge, Ende {(r.get('ende') or {}).get('art', 'Zuggrenze')}, längste Antwort {r.get('maxMs')} ms"
        if r.get("fehler") or r.get("zufall"):
            f(name, f"Selbstspiel: {r}")
        if pg.__aussen:
            f(name, f"Anfragen nach aussen: {sorted(set(pg.__aussen))[:3]}")
    except Exception as e:
        f(name, f"{e.__class__.__name__}: {str(e)[:300]}")
    ctx.close()

    # ---------- 2b. «Zwei Handys» im Fenster «Neues Spiel» (die Vermittlung selbst: werkzeuge/schach_fern_test.py) ----------
    name = "Zwei Handys"
    ctx, pg = seite(name, pw.devices["iPhone 13"])
    try:
        ctx.route("**/schachfern/**", lambda r: r.fulfill(status=200, content_type="application/json", body='{"ok": false, "fehler": "weg"}'))
        druecke(pg, "#segGegner button[data-w=fern]")
        if not (pg.locator("#bFernNeu").is_visible() and pg.locator("#fernCodeEin").is_visible()) or pg.locator("#bSpielen").is_visible() or pg.locator("#selStufe").is_visible():
            f(name, "«Zwei Handys»: «Neues Spiel erstellen» / Code-Feld fehlen oder «Spielen» / Stärke sichtbar")
        klein(pg, name, "Zwei Handys")
        bild(pg, "13_zwei_handys")
        pg.locator("#fernCodeEin").fill("k7")
        druecke(pg, "#bFernBei")
        if "4 Zeichen" not in pg.inner_text("#fernFehler"):
            f(name, f"zu kurzer Code: {pg.inner_text('#fernFehler')!r}")
        pg.locator("#fernCodeEin").fill("k7p-3x")
        if pg.input_value("#fernCodeEin") != "K7P3":
            f(name, f"Code-Feld: gross, ohne Zeichen dazwischen, 4 lang: {pg.input_value('#fernCodeEin')!r}")
        druecke(pg, "#bFernBei"); pg.wait_for_timeout(300)
        if "Kein Spiel mit diesem Code" not in pg.inner_text("#fernFehler") or z(pg)["fern"]:
            f(name, f"unbekannter Code: {pg.inner_text('#fernFehler')!r}")
        druecke(pg, "#segGegner button[data-w=motor]")
        if not pg.locator("#bSpielen").is_visible() or pg.locator("#nurFern").is_visible():
            f(name, "zurück zu «Computer»: «Spielen» fehlt")
    except Exception as e:
        f(name, f"{e.__class__.__name__}: {str(e)[:300]}")
    ctx.close()

    # ---------- 3. ohne Speicher (privates Fenster): spielbar, kein Fehler ----------
    name = "ohne Speicher"
    ctx, pg = seite(name, pw.devices["iPhone 13"], ohne_speicher=True)
    try:
        druecke(pg, "#bSpielen")
        motor(pg)
        tippe(pg, "d2"); tippe(pg, "d4")
        warte(pg, "() => __schach.zustand().zugNr >= 2 && __schach.zustand().menschDran", 8000)
        druecke(pg, "#bLern")
        if z(pg)["einst"]["lern"]:
            f(name, "Lern-Modus lässt sich oben nicht ausschalten")
    except Exception as e:
        f(name, f"{e.__class__.__name__}: {str(e)[:300]}")
    ctx.close()

    # ---------- 3b. GS-1.22: Rotlicht von MoveEye («mw-night») – Seite rot, Balken rot statt weiss ----------
    name = "Rotlicht"
    ctx, pg = seite(name, {"viewport": {"width": 390, "height": 844}, "is_mobile": True, "has_touch": True, "device_scale_factor": 2}, nacht=True)
    try:
        druecke(pg, "#bSpielen")
        motor(pg)
        tippe(pg, "e2"); tippe(pg, "e4")
        warte(pg, "() => { const a = __schach.zustand().analyse; return !!a && a.zugNr === 2; }", 10000)
        pg.wait_for_timeout(800)
        m = balken(pg, name, "Rotlicht")
        rgb = [int(x) for x in re.findall(r"\d+", m.get("weiss", ""))[:3]] or [255, 255, 255]
        if not m.get("nacht") or not (rgb[0] > rgb[1] + 40 and rgb[0] > rgb[2] + 40):
            f(name, f"Rotlicht: Seite nicht rot oder Balken nicht rot ({m.get('weiss')})")
        passt(pg, name, "Rotlicht")
        bild(pg, "14_rotlicht")
    except Exception as e:
        f(name, f"{e.__class__.__name__}: {str(e)[:300]}")
    ctx.close()

    # ---------- 4. Handy quer und PC (Maus: klicken und ziehen) ----------
    for name, vp, touch in (("quer", {"width": 844, "height": 390}, True), ("PC", {"width": 1280, "height": 800}, False)):
        ctx, pg = seite(name, None, viewport=vp, is_mobile=touch, has_touch=touch, device_scale_factor=2 if touch else 1)
        try:
            klein(pg, name, "Start")
            druecke(pg, "#bSpielen", touch)
            m = passt(pg, name, "Brett")
            if m["b"] < (280 if touch else 560):
                f(name, f"Brett nur {m['b']:.0f} px")
            balken(pg, name, "Brett")
            klein(pg, name, "Spiel")
            motor(pg)
            if touch:
                tippe(pg, "e2"); tippe(pg, "e4")
            else:                                                     # ziehen mit der Maus
                a, b_ = pg.evaluate("() => [__schach.feld('e2'), __schach.feld('e4')]")
                pg.mouse.move(a["x"], a["y"]); pg.mouse.down(); pg.mouse.move((a["x"] + b_["x"]) / 2, (a["y"] + b_["y"]) / 2, steps=4)
                pg.mouse.move(b_["x"], b_["y"], steps=4); pg.mouse.up()
            warte(pg, "() => __schach.zustand().zugNr >= 2 && __schach.zustand().menschDran", 8000)
            if z(pg)["zuege"][0] != "e2e4":
                f(name, f"Zug kam nicht an: {z(pg)['zuege']}")
            if not touch:
                tippe(pg, "g1", False); tippe(pg, "f3", False)        # klicken – klicken
                warte(pg, "() => __schach.zustand().zugNr >= 4 && __schach.zustand().menschDran", 8000)
            druecke(pg, "#bTipp", touch)
            warte(pg, "() => !!__schach.zustand().tippPfeil", 6000)
            passt(pg, name, "nach Zügen")
            bild(pg, "11_quer" if touch else "12_pc")
            stelle(pg, "dame", stufe=3, lern=True)
            tippe(pg, "d1", touch); tippe(pg, "d7", touch)
            warte(pg, "() => !document.getElementById('dWarn').hidden", 6000)
            klein(pg, name, "Warnung")
            bild(pg, "11_quer_warnung" if touch else "12_pc_warnung")
            druecke(pg, "#bNochmal", touch)
            if pg.__aussen:
                f(name, f"Anfragen nach aussen: {sorted(set(pg.__aussen))[:3]}")
        except Exception as e:
            f(name, f"{e.__class__.__name__}: {str(e)[:300]}")
        ctx.close()
    for k, v in mess.items():
        print(f"  {d}: {k}: {v}", flush=True)
    print(f"{d}: Brett, Zielfelder, Tipp, Lern-Modus, Matt / Patt / Remis, Umwandlung, zu zweit, Speichern, Ersatz-Motor, Selbstspiele geprüft", flush=True)


# ---- «A Dark Room» am iPhone (GS-1.17): keine Seite mobileWarning.html, Pfeiltasten am Bildschirm (script/mw_pad.js) --------------
# Pad: sichtbar? Lage und Grösse in Bildschirm-Pixeln (die Seite hat kein viewport-meta, iOS zeigt sie verkleinert), und was
# darunter liegt (nur Knöpfe / Links des Spiels und «✕ Zurück» zählen)
DR_PAD = """() => { const p = document.getElementById('mw-dpad'); if (!p) return {da: false};
  const vv = visualViewport, s = vv ? vv.scale : 1, r = p.getBoundingClientRect(), vis = getComputedStyle(p).display !== 'none' && r.width > 0;
  const out = new Set(), bt = [...p.querySelectorAll('button')].map(b => { const q = b.getBoundingClientRect(); return [q.width * s, q.height * s]; });
  if (vis) for (let i = 0; i <= 6; i++) for (let j = 0; j <= 6; j++) {
    const x = r.left + 1 + (r.width - 2) * i / 6, y = r.top + 1 + (r.height - 2) * j / 6;
    for (const e of document.elementsFromPoint(x, y)) { if (p.contains(e) || e === document.body || e === document.documentElement) continue;
      const c = e.closest('a,button,input,select,textarea,[role=button],[onclick],.button,.menuBtn,.headerButton,#mw-back,.upBtn,.dnBtn');
      if (c) out.add((c.id ? '#' + c.id : c.className || c.tagName) + ' ' + (c.textContent || '').trim().slice(0, 14)); } }
  const ox = vv ? vv.offsetLeft : 0, oy = vv ? vv.offsetTop : 0, w = vv ? vv.width : innerWidth, h = vv ? vv.height : innerHeight;
  return {da: true, vis, bt, unter: [...out], drin: r.left >= ox - 1 && r.top >= oy - 1 && r.right <= ox + w + 1 && r.bottom <= oy + h + 1}; }"""
DR_UA = "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1"
DR_HALTEN = """([x, y, ms]) => new Promise(res => { const e = document.elementFromPoint(x, y);   // der Finger bleibt liegen
  const o = {bubbles: true, cancelable: true, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: x, clientY: y};
  e.dispatchEvent(new PointerEvent('pointerdown', o)); setTimeout(() => { if (ms > 0) e.dispatchEvent(new PointerEvent('pointerup', o)); res(); }, Math.abs(ms)); })"""


def adarkroom_pruefen(pw, base, fehler, bilder):
    """GS-1.17: am iPhone startet das Spiel (keine Warnseite), Pfeiltasten nur auf der Karte und im Weltraum, Schritte kommen an,
    nichts wird überdeckt, Spielstand bleibt nach dem Neuladen; am PC ohne Touch keine Pfeiltasten"""
    d = "adarkroom"
    url = f"{base}/g/{d}/index.html"
    try:                                        # WebKit = Safari, wenn installiert; sonst Chromium mit iPhone-Kennung und Touch
        br, motor = pw.webkit.launch(), "WebKit"
    except Exception:
        br, motor = pw.chromium.launch(), "Chromium"
    print(f"  {d}: Browser {motor} mit iPhone-Kennung", flush=True)

    def f(name, text):
        fehler.append(f"{d} {name}: {text}")

    def mitte(pg, sel):
        b = pg.locator(sel).bounding_box()
        return b["x"] + b["width"] / 2, b["y"] + b["height"] / 2

    def ruhe(pg):                               # «Sound Available!» kommt 3 s nach dem Start (bis es einmal gezeigt wurde): wegtippen
        pg.wait_for_function("() => window.$SM && $SM.get('playStats.audioAlertShown')", timeout=20000)
        for _ in range(3):
            if not pg.evaluate("() => !!Events.activeEvent()"):
                break
            pg.wait_for_timeout(400)
            tippen(pg, "#event #buttons .button >> nth=0")
            pg.wait_for_function("() => !Events.activeEvent()", timeout=15000)

    def tippen(pg, sel, halten=0):
        x, y = mitte(pg, sel)
        if halten:
            pg.evaluate(DR_HALTEN, [x, y, halten])
        else:
            pg.touchscreen.tap(x, y)

    for name, geraet in (("iPhone hoch", "iPhone 13"), ("iPhone quer", "iPhone 13 landscape")):
        dev = dict(pw.devices[geraet]); dev.pop("default_browser_type", None); dev["user_agent"] = DR_UA
        ctx = br.new_context(**dev)
        ctx.route("**/*", lambda r, _rq=None, n=name: r.continue_() if r.request.url.startswith(base) or r.request.url.startswith(("data:", "blob:"))
                  else (f(n, "Anfrage nach aussen " + r.request.url[:90]), r.abort()))
        pg = ctx.new_page()
        pg.on("pageerror", lambda e, n=name: f(n, f"JavaScript: {str(e)[:300]}"))
        pos = lambda pg=pg: pg.evaluate("() => World.curPos.slice()")
        try:
            pg.goto(url, wait_until="load", timeout=45000)
            pg.wait_for_function("() => (window.Engine && Engine.activeModule && document.querySelector('#lightButton')) || /Warning/.test(location.href)", timeout=30000)
            if "Warning" in pg.url:
                f(name, f"Warnseite statt Spiel: {pg.url}")
                ctx.close(); continue
            p = pg.evaluate(DR_PAD)
            if not p["da"]:
                f(name, "Pfeiltasten fehlen auf dem Touch-Gerät")
            elif p["vis"]:
                f(name, "Pfeiltasten schon im Zimmer sichtbar (nur auf der Karte / im Weltraum)")
            ruhe(pg)
            # Spielstand: Feuer anzünden, gespeichert in localStorage, nach dem Neuladen noch da
            tippen(pg, "#lightButton")
            pg.wait_for_function("() => { try { return JSON.parse(localStorage.gameState).game.fire.value > 0; } catch (e) { return false; } }", timeout=15000)
            pg.reload(wait_until="load", timeout=45000)
            pg.wait_for_function("() => (window.Engine && Engine.activeModule && window.$SM) || /Warning/.test(location.href)", timeout=30000)
            if "Warning" in pg.url:
                f(name, "nach dem Neuladen die Warnseite")
                ctx.close(); continue
            if not pg.evaluate("() => $SM.get('game.fire.value') > 0 && $('#stokeButton').length > 0"):
                f(name, "Spielstand (Feuer) nach dem Neuladen verloren")
            ruhe(pg)
            # auf die Karte (Abkürzung über die Funktionen des Spiels: Pfad öffnen, aufbrechen); ohne Kämpfe und Orte nahe
            # beim Dorf, damit kein Ereignis die Schritte unterbricht
            pg.evaluate("() => { $SM.set('stores[\"cured meat\"]', 30); Path.openPath(); Engine.travelTo(Path); }")
            pg.wait_for_function("() => Engine.activeModule === Path", timeout=15000)
            pg.wait_for_timeout(500)
            if pg.evaluate(DR_PAD).get("vis"):
                f(name, "Pfeiltasten auf «A Dusty Path» sichtbar")
            pg.evaluate("""() => { Path.embark(); World.FIGHT_CHANCE = 0;
              for (let x = 26; x <= 34; x++) for (let y = 20; y <= 34; y++) if (x !== 30 || y !== 30) World.state.map[x][y] = World.TILE.FOREST; }""")
            pg.wait_for_function("() => document.getElementById('mw-dpad').classList.contains('on')", timeout=10000)
            pg.wait_for_timeout(500)
            p = pg.evaluate(DR_PAD)
            if not p["vis"]:
                f(name, "Pfeiltasten auf der Karte nicht sichtbar")
            if not p["drin"]:
                f(name, "Pfeiltasten ragen aus dem sichtbaren Bereich")
            if p["unter"]:
                f(name, f"Pfeiltasten überdecken {p['unter']}")
            if any(w < 44 or h < 44 for w, h in p["bt"]):
                f(name, f"Pfeil-Knopf kleiner als 44 px: {p['bt']}")
            if bilder:
                pg.screenshot(path=os.path.join(bilder, f"{d}_{name.replace(' ', '_')}.png"))
            a = pos()
            tippen(pg, "#mw-dpad .u"); pg.wait_for_timeout(300)
            b = pos()
            tippen(pg, "#mw-dpad .r"); pg.wait_for_timeout(300)
            c = pos()
            if b != [a[0], a[1] - 1] or c != [b[0] + 1, b[1]]:
                f(name, f"Schritt mit ▲ / ▶ stimmt nicht: {a} -> {b} -> {c}")
            tippen(pg, "#mw-dpad .u", halten=1300); pg.wait_for_timeout(400)
            e = pos()
            if not (e[0] == c[0] and c[1] - e[1] >= 3):
                f(name, f"gedrückt halten geht nicht weiter: {c} -> {e}")
            pg.wait_for_timeout(700)
            if pos() != e:
                f(name, "läuft nach dem Loslassen weiter")
            tippen(pg, "#mw-dpad .l"); pg.wait_for_timeout(250); tippen(pg, "#mw-dpad .d"); pg.wait_for_timeout(300)
            g = pos()
            if g != [e[0] - 1, e[1] + 1]:
                f(name, f"Schritt mit ◀ / ▼ stimmt nicht: {e} -> {g}")
            # ein Ereignis auf der Karte: der Pad verschwindet (überdeckt keine Knöpfe), danach kommt er wieder
            pg.evaluate("() => Events.startEvent(Events.Setpieces.cave)")
            pg.wait_for_timeout(700)
            if pg.evaluate(DR_PAD)["vis"]:
                f(name, "Pfeiltasten während eines Ereignisses sichtbar")
            pg.evaluate("() => Events.endEvent()")
            pg.wait_for_function("() => document.getElementById('mw-dpad').classList.contains('on')", timeout=10000)
            # Weltraum (gehaltene Tasten wie am PC): ▶ halten setzt Space.right, Loslassen nimmt es zurück
            pg.evaluate("() => { $SM.set('game.spaceShip.hull', 30); $SM.set('game.spaceShip.thrusters', 1); Ship.init(); Ship.liftOff(); }")
            pg.wait_for_function("() => Engine.activeModule === Space && document.getElementById('mw-dpad').classList.contains('on')", timeout=10000)
            pg.wait_for_timeout(500)
            p = pg.evaluate(DR_PAD)
            if p["unter"] or not p["drin"]:
                f(name, f"Pfeiltasten im Weltraum: überdecken {p['unter']}, im Bild {p['drin']}")
            x, y = mitte(pg, "#mw-dpad .r")
            pg.evaluate(DR_HALTEN, [x, y, -300])           # nur drücken
            an = pg.evaluate("() => Space.right")
            pg.evaluate("""([x, y]) => document.elementFromPoint(x, y).dispatchEvent(new PointerEvent('pointerup',
              {bubbles: true, cancelable: true, pointerId: 7, pointerType: 'touch', isPrimary: true, clientX: x, clientY: y}))""", [x, y])
            pg.wait_for_timeout(200)
            aus = pg.evaluate("() => Space.right")
            if not an or aus:
                f(name, f"Weltraum: ▶ halten / loslassen kommt nicht an (Space.right {an} -> {aus})")
        except Exception as e:
            f(name, f"{e.__class__.__name__}: {str(e)[:300]}")
        ctx.close()
    # am PC (ohne Touch): keine Pfeiltasten, das Spiel startet wie bisher
    ctx = br.new_context(viewport={"width": 1280, "height": 800})
    pg = ctx.new_page()
    try:
        pg.goto(url, wait_until="load", timeout=45000)
        pg.wait_for_function("() => window.Engine && Engine.activeModule", timeout=30000)
        if pg.evaluate("() => !!document.getElementById('mw-dpad')"):
            f("PC", "Pfeiltasten am PC ohne Touch")
    except Exception as e:
        f("PC", f"{e.__class__.__name__}: {str(e)[:300]}")
    ctx.close()
    br.close()
    print(f"{d}: Start am iPhone (hoch / quer), Pfeiltasten auf der Karte und im Weltraum, Ereignis, Spielstand nach dem Neuladen geprüft", flush=True)


# ---- «Flight of the Amazon Queen» (ScummVM, WebAssembly; MoveEye 639zzg): only when the package is there ------------------------
FOTAQ_GERAETE = (("handy", {"width": 844, "height": 390}, True),        # the phone sideways (the page asks for it)
                 ("ipad", {"width": 1180, "height": 820}, True),
                 ("pc", {"width": 1280, "height": 800}, False))
FOTAQ_ARGS = ["--enable-unsafe-swiftshader", "--use-angle=swiftshader", "--ignore-gpu-blocklist", "--autoplay-policy=no-user-gesture-required"]
FOTAQ_SCHLECHT = ("failed to instantiate engine", "Couldn't identify game", "could not find any game", "Unrecognized game",
                  "Aborted(", "RuntimeError", "unreachable")
# IndexedDB of ScummVM (IDBFS, database = mount point HOME, store FILE_DATA): the keys (paths) of the files
FOTAQ_IDB = """() => new Promise(res => { const q = indexedDB.open('/home/web_user'); q.onerror = () => res(null);
  q.onsuccess = () => { const db = q.result; if (!db.objectStoreNames.contains('FILE_DATA')) { res([]); return; }
    const r = db.transaction('FILE_DATA').objectStore('FILE_DATA').getAllKeys(); r.onsuccess = () => res(r.result.map(String)); r.onerror = () => res(null); }; })"""


def fotaq_ordner(pfad=""):
    """the unpacked package (index.html, scummvm.wasm, data/games/de|en); '' = not installed"""
    home = os.environ.get("MOTIONWATCH_HOME", "") or os.path.expanduser("~/.config/motionwatch")
    for p in ([pfad] if pfad else []) + [os.environ.get("MW_FOTAQ", ""), os.path.join(home, "fotaq")]:
        if p and all(os.path.isfile(os.path.join(p, f)) for f in ("index.html", "scummvm.js", "scummvm.wasm")) \
                and all(os.path.isdir(os.path.join(p, "data", "games", L)) for L in ("de", "en")):
            return os.path.abspath(p)
    return ""


def _hell(png):
    """share of the picture that is not (nearly) black"""
    import io
    from PIL import Image
    im = Image.open(io.BytesIO(png)).convert("L").resize((160, 100))
    h = im.histogram()
    return sum(h[25:]) / (160 * 100)


def _diff(a, b):
    """share of pixels that changed clearly between two screenshots"""
    import io
    from PIL import Image, ImageChops
    x = Image.open(io.BytesIO(a)).convert("L").resize((160, 100)); y = Image.open(io.BytesIO(b)).convert("L").resize((160, 100))
    d = ImageChops.difference(x, y).point(lambda v: 255 if v > 30 else 0)
    return d.histogram()[255] / (160 * 100)


def _ueber(a, b):
    return a["x"] < b["x"] + b["width"] - 1 and a["x"] + a["width"] > b["x"] + 1 and a["y"] < b["y"] + b["height"] - 1 and a["y"] + a["height"] > b["y"] + 1


def _renderer_mb():
    """the biggest renderer process of Chromium right now (resident memory in MB; Linux only, else 0)"""
    best = 0
    try:
        for d in os.listdir("/proc"):
            if d.isdigit():
                try:
                    with open(f"/proc/{d}/cmdline", "rb") as fh:
                        if b"--type=renderer" not in fh.read():
                            continue
                    with open(f"/proc/{d}/statm") as fh:
                        best = max(best, int(fh.read().split()[1]) * os.sysconf("SC_PAGE_SIZE") // (1 << 20))
                except (OSError, ValueError, IndexError):
                    pass
    except OSError:
        pass
    return best


def fotaq_pruefen(br, base, fehler, warn, bilder, nur=None, seite="/g/fotaq/index.html", marke="", mess=None):
    """seite / marke / mess: the iPhone test page (werkzeuge/fotaq_iostest.py) runs the same checks on its variants;
    mess (a dict) gets «<device> <language>»: {start_s, mb (peak memory of the page's process), ...}"""
    import time

    def bild(pg, name):
        if bilder:
            pg.screenshot(path=os.path.join(bilder, f"fotaq_{name}.png"))

    for gname, vp, touch in FOTAQ_GERAETE:
        if nur and gname not in nur:
            continue
        for L in ("de", "en"):
            ctx = br.new_context(viewport=vp, is_mobile=touch, has_touch=touch, device_scale_factor=2 if touch else 1)
            aussen = []
            ctx.route("**/*", lambda r, a=aussen: r.continue_() if r.request.url.startswith(base) or r.request.url.startswith(("data:", "blob:"))
                      else (a.append(r.request.url[:100]), r.abort()))
            pg = ctx.new_page()
            fe = []
            pg.on("pageerror", lambda e, fe=fe: fe.append(str(e)[:300]))
            pg.on("console", lambda m, fe=fe: fe.append("console.error: " + m.text[:200]) if m.type == "error" and "Failed to load resource" not in m.text else None)
            tag = f"FOTAQ{marke} {gname} {L}"
            info = []
            mb = [0]
            try:
                if L == "de" and touch:                 # the language choice upright (as it opens on the phone / iPad)
                    pg.set_viewport_size({"width": min(vp["width"], vp["height"]), "height": max(vp["width"], vp["height"])})
                pg.goto(f"{base}{seite}", wait_until="load", timeout=30000)
                pg.wait_for_timeout(500)
                for s in ("#btn-de", "#btn-en", "#backPick", "a[href='LIZENZEN.txt']"):
                    if not pg.locator(s).is_visible():
                        fehler.append(f"{tag}: {s} fehlt auf der Startseite")
                cred = pg.locator(".cred").inner_text()
                if "Passfield" not in cred or "ScummVM" not in cred:
                    fehler.append(f"{tag}: Copyright-Zeile fehlt ({cred[:80]})")
                ue = pg.evaluate(UEBERDECKT)
                if ue:
                    fehler.append(f"{tag}: «✕ Zurück» überdeckt {', '.join(ue)}")
                if L == "de" and touch:
                    bild(pg, f"auswahl_{gname}")
                    pg.set_viewport_size(vp)
                b = pg.locator(f"#btn-{L}")
                b.tap() if touch else b.click()
                t0 = time.time()
                ok = False
                while time.time() - t0 < 150:
                    pg.wait_for_timeout(2000)
                    mb[0] = max(mb[0], _renderer_mb())
                    log = pg.evaluate("() => (window.FOTAQ && FOTAQ.log || []).join('\\n')")
                    if any(x in log for x in FOTAQ_SCHLECHT) or any("ExitStatus" in x for x in fe):
                        fehler.append(f"{tag}: ScummVM meldet einen Fehler: " + " | ".join(z for z in log.splitlines() if any(x in z for x in FOTAQ_SCHLECHT))[:300])
                        break
                    if "User picked target" in log and pg.locator("#load").is_hidden() and _hell(pg.locator("#stage").screenshot()) > 0.03:
                        ok = True
                        break
                dt = round(time.time() - t0)
                if not ok:
                    log = pg.evaluate("() => (window.FOTAQ && FOTAQ.log || []).slice(-12).join(' | ')")
                    fehler.append(f"{tag}: das Spiel startet nicht (kein Bild nach {dt} s; {pg.locator('#loadTxt').inner_text()[:60]}; Log: {log[:400]})")
                    bild(pg, f"{L}_{gname}_fehler")
                else:
                    info.append(f"läuft nach {dt} s")
                    pg.wait_for_timeout(9000 if L == "de" else 6000)       # into the intro (pictures, speech)
                    mb[0] = max(mb[0], _renderer_mb())
                    bild(pg, f"{L}_{gname}")
                    if not pg.evaluate("() => { const r = document.querySelector('#canvas').getBoundingClientRect(); return r.width > 200 && r.height > 120; }"):
                        fehler.append(f"{tag}: Spielfläche zu klein")
                    st = pg.locator("#stage").bounding_box()
                    for s in ("#kMenu", "#kSkip", "#kRight", "#backGame"):    # the toolbar sits beside the game, never over it
                        r1 = pg.locator(s).bounding_box()
                        if not r1:
                            fehler.append(f"{tag}: Knopf {s} fehlt")
                        elif _ueber(r1, st):
                            fehler.append(f"{tag}: Knopf {s} liegt über dem Spiel")
                    if touch:                           # right click by touch: long press, and «🖱 Right» + tap -> mouse button 2 on the canvas
                        pg.evaluate("() => { window.__r = 0; document.querySelector('#canvas').addEventListener('mousedown', e => { if (e.button === 2) __r++; }); }")
                        x, y = st["x"] + st["width"] * .5, st["y"] + st["height"] * .45
                        cdp = ctx.new_cdp_session(pg)
                        cdp.send("Input.dispatchTouchEvent", {"type": "touchStart", "touchPoints": [{"x": x, "y": y}]})
                        pg.wait_for_timeout(750)
                        cdp.send("Input.dispatchTouchEvent", {"type": "touchEnd", "touchPoints": []})
                        pg.wait_for_timeout(300)
                        n1 = pg.evaluate("() => __r")
                        pg.locator("#kRight").tap(); pg.wait_for_timeout(200); pg.touchscreen.tap(x, y); pg.wait_for_timeout(300)
                        n2 = pg.evaluate("() => __r")
                        if n1 < 1 or n2 < 2:
                            fehler.append(f"{tag}: Rechtsklick per Touch kommt nicht an (lange drücken {n1}, Knopf {n2 - n1})")
                        else:
                            info.append("Rechtsklick ok")
                    # «⏭ Skip» (Esc from the page) through the intro into the first room: then the room stands still
                    sk = pg.locator("#kSkip")
                    for _ in range(8):
                        sk.tap() if touch else sk.click()
                        pg.wait_for_timeout(2500)
                    r1 = pg.locator("#stage").screenshot(); pg.wait_for_timeout(1500); r2 = pg.locator("#stage").screenshot()
                    still = _diff(r1, r2)
                    bild(pg, f"{L}_raum_{gname}")
                    if still > 0.12:
                        fehler.append(f"{tag}: «⏭ Weiter» führt nicht durch das Intro (Bild ändert noch {still:.0%})")
                    else:
                        info.append("Weiter ok")
                    # «☰ Menu» (F1 from the page = journal of the game: save, load, options): the picture changes a lot
                    m = pg.locator("#kMenu")
                    m.tap() if touch else m.click()
                    pg.wait_for_timeout(2500)
                    nach = pg.locator("#stage").screenshot()
                    bild(pg, f"{L}_menue_{gname}")
                    if _diff(r2, nach) < 0.3:
                        fehler.append(f"{tag}: «☰ Menü» öffnet das Tagebuch nicht (Änderung {_diff(r2, nach):.0%})")
                    else:
                        info.append("Menü ok")
                    sk.tap() if touch else sk.click()                       # Esc closes the journal again
                    pg.wait_for_timeout(1500)
                    mb[0] = max(mb[0], _renderer_mb())
                    if mb[0]:
                        info.append(f"Speicher der Seite bis {mb[0]} MB")
                    if mess is not None:
                        mess[f"{gname} {L}"] = {"start_s": dt, "mb": mb[0], "diag": pg.evaluate("() => window.FOTAQ_DIAG ? FOTAQ_DIAG() : null")}
                    if gname == "pc" and L == "de":     # quick save (F11) in the room, then it must be in IndexedDB, also after reload
                        pg.keyboard.press("F11"); pg.wait_for_timeout(3000)
                        bild(pg, f"{L}_gespeichert_{gname}")
                        keys = pg.evaluate(FOTAQ_IDB) or []
                        sv = [k for k in keys if "/saves/de/" in k and not k.endswith("/de")]
                        if not sv:
                            fehler.append(f"{tag}: Schnellspeichern (F11) ergab keinen Spielstand in IndexedDB ({len(keys)} Einträge: {', '.join(keys[:6])})")
                        else:
                            pg.reload(wait_until="load"); pg.wait_for_timeout(800)
                            keys2 = pg.evaluate(FOTAQ_IDB) or []
                            if not all(k in keys2 for k in sv):
                                fehler.append(f"{tag}: Spielstand nach dem Neuladen weg")
                            else:
                                info.append("Spielstand bleibt (" + ", ".join(os.path.basename(k) for k in sv) + ")")
            except Exception as e:
                fehler.append(f"{tag}: {e.__class__.__name__}: {str(e)[:200]}")
            for x in fe:
                fehler.append(f"{tag}: JavaScript: {x}")
            for u in sorted(set(aussen)):
                fehler.append(f"{tag}: Anfrage nach aussen {u}")
            print(f"{tag:<18} " + (" · ".join(info) or "-"), flush=True)
            ctx.close()


def fotaq_lauf(pfad, fehler, warn, bilder):
    d = fotaq_ordner(pfad)
    if not d:
        print("FOTAQ: Paket nicht installiert – übersprungen (--fotaq ORDNER oder MW_FOTAQ)", flush=True)
        return
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        sys.exit("Playwright fehlt (pip install playwright && python3 -m playwright install chromium)")
    import mimetypes
    mimetypes.add_type("application/wasm", ".wasm")
    if os.path.basename(d) != "fotaq":                 # served like on the device: /g/fotaq/ (the folder must be called «fotaq»)
        fehler.append(f"FOTAQ: der Ordner muss «fotaq» heissen ({d})")
        return
    s = server(os.path.dirname(d))
    try:
        base = f"http://127.0.0.1:{s.server_address[1]}"
        if bilder:
            os.makedirs(bilder, exist_ok=True)
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=FOTAQ_ARGS)
            nur = [x for x in os.environ.get("MW_FOTAQ_NUR", "").split(",") if x] or None      # e.g. «handy»: only this device
            fotaq_pruefen(br, base, fehler, warn, bilder, nur=nur)
            if "quitAfterGame" in open(os.path.join(d, "index.html"), encoding="utf-8").read() and b"onScummvmEnded" in open(os.path.join(d, "scummvm.js"), "rb").read():
                fotaq_ende_pruefen(pw, br, base, fehler, bilder)          # fotaq-2: end of the game, errors, data in pieces
            else:
                print("FOTAQ: Engine ohne Patch 0005 (fotaq-1) – Spielende nicht geprüft", flush=True)
            br.close()
    finally:
        s.shutdown()


def fotaq_ende_pruefen(pw, br, base, fehler, bilder, seite="/g/fotaq/index.html"):
    """fotaq-2 (die auf dem iPhone erprobte Fassung «Test B»): «Aufgeben» → «Ja» im Tagebuch endet mit der Tafel «Spiel beendet»
    (nie der Launcher von ScummVM, nie «Missing variable»), der Spielstand von vorher ist im Browser-Speicher und nach «Nochmal»
    noch da; die Spieldaten kommen in Stücken («Range», wenig Speicher); bleiben sie aus, steht nach Wiederholungen eine
    klare Meldung mit «Fehler kopieren» da - kein schwarzes Bild."""
    import time
    tag = "FOTAQ Ende"
    geraet = dict(viewport={"width": 844, "height": 390}, is_mobile=True, has_touch=True, user_agent=pw.devices["iPhone 13"]["user_agent"], locale="de-CH")

    def start(ctx):
        pg = ctx.new_page()
        pg.goto(base + seite, wait_until="load"); pg.wait_for_timeout(500)
        pg.locator("#btn-de").tap()
        pg.wait_for_function("() => window.FOTAQ && /User picked target/.test(FOTAQ.log.join(' ')) && window.httpFsStat && httpFsStat.requests >= 3"
                             " && document.querySelector('#load').classList.contains('hidden')", timeout=150000)
        return pg
    ctx = br.new_context(**geraet)
    try:
        teile = []
        ctx.on("request", lambda r: teile.append(r.headers.get("range", "")) if "queen.1c" in r.url else None)
        pg = start(ctx)
        fe = []
        pg.on("pageerror", lambda e: fe.append(str(e)[:200]))
        for _ in range(8):
            pg.locator("#kSkip").tap(); pg.wait_for_timeout(2500)
        pg.keyboard.press("F11"); pg.wait_for_timeout(2500)          # quick save in the first room
        st = pg.evaluate("() => ({heap: Module.HEAPU8 ? Module.HEAPU8.length : 0, req: httpFsStat.requests, bytes: httpFsStat.bytes, errors: httpFsStat.errors})")
        gross = [x for x in teile if not re.fullmatch(r"bytes=\d+-\d+", x) or int(x.split("-")[1]) - int(x.split("=")[1].split("-")[0]) >= 262144]
        if not teile or gross or st["errors"] or not 0 < st["heap"] <= 128 * 1048576 or st["bytes"] > 40 * 1048576:
            fehler.append(f"{tag}: die Spieldaten kommen nicht in Stücken bis 256 KB / zu viel Speicher ({len(teile)} Abrufe, auffällig {gross[:3]}, {st})")
        pg.locator("#kMenu").tap(); pg.wait_for_timeout(2500)         # the journal: «Give Up» bottom left, then «Yes»
        c = pg.locator("#canvas").bounding_box()
        for fx, fy in ((0.27, 0.84), (0.27, 0.36)):
            pg.touchscreen.tap(c["x"] + c["width"] * fx, c["y"] + c["height"] * fy); pg.wait_for_timeout(2500)
        try:
            pg.wait_for_selector("#fqEnd", timeout=15000)
        except Exception:
            pass
        pg.wait_for_timeout(800)
        if bilder:
            pg.screenshot(path=os.path.join(bilder, "fotaq_ende.png"))
        tx = pg.locator("#fqEnd").inner_text() if pg.locator("#fqEnd").count() else ""
        z = pg.evaluate("() => ({ended: !!FOTAQ.ended, err: FOTAQ.err || '', log: FOTAQ.log.join(' | ')})")
        if not z["ended"] or z["err"] or "Spiel beendet" not in tx or "gesichert" not in tx or "Missing variable" in z["log"] or pg.locator("#fqEnd.bad").count():
            fehler.append(f"{tag}: «Aufgeben» → «Ja» endet nicht sauber mit «Spiel beendet» (Tafel: {tx[:120]!r}; Fehler: {z['err'][:120]!r}; Log: {z['log'][-300:]})")
        elif not pg.locator("#fqAgain").is_visible() or not pg.locator("#fqBack").is_visible():
            fehler.append(f"{tag}: Tafel «Spiel beendet» ohne «Nochmal» / «‹ Spiele»")
        keys = pg.evaluate(FOTAQ_IDB) or []
        sv = [k for k in keys if "/saves/de/" in k and not k.endswith("/de")]
        if not sv:
            fehler.append(f"{tag}: der Spielstand von vorher ist nach dem Ende nicht im Browser-Speicher ({len(keys)} Einträge)")
        if pg.locator("#fqAgain").count():
            pg.locator("#fqAgain").tap(); pg.wait_for_selector("#btn-de", state="visible", timeout=10000)
            pg.locator("#btn-de").tap()
            pg.wait_for_function("() => window.FOTAQ && FOTAQ.FS && window.httpFsStat && httpFsStat.requests >= 3", timeout=150000)
            da = pg.evaluate("() => { try { return FOTAQ.FS.readdir('/home/web_user/saves/de').filter(x => x[0] !== '.'); } catch (e) { return String(e); } }")
            if not isinstance(da, list) or not all(os.path.basename(k) in da for k in sv):
                fehler.append(f"{tag}: nach «Nochmal» sieht das Spiel den Spielstand nicht ({da})")
        for x in fe:
            if "ExitStatus" not in x:
                fehler.append(f"{tag}: JavaScript: {x}")
        print(f"{tag:<18} Aufgeben -> «Spiel beendet» · Spielstand bleibt ({', '.join(os.path.basename(k) for k in sv) or '-'}) · {len(teile)} Stücke, {st['bytes'] >> 20} MB gelesen, Speicher {st['heap'] >> 20} MB", flush=True)
    except Exception as e:
        fehler.append(f"{tag}: {e.__class__.__name__}: {str(e)[:200]}")
    ctx.close()
    ctx = br.new_context(**geraet)                          # the game data stop coming after the start
    try:
        aus = [False]
        ctx.route("**/data/games/**", lambda r: r.abort() if aus[0] and "queen.1c" in r.request.url else r.continue_())
        pg = start(ctx)
        aus[0] = True
        t0 = time.time()
        while time.time() - t0 < 60 and not pg.locator("#fqEnd.bad").count():
            pg.locator("#kSkip").tap(); pg.wait_for_timeout(2000)
        tx = pg.locator("#fqEnd").inner_text() if pg.locator("#fqEnd").count() else ""
        z = pg.evaluate("() => ({kind: FOTAQ.kind || '', retries: (window.httpFsStat || {}).retries || 0})")
        if bilder:
            pg.screenshot(path=os.path.join(bilder, "fotaq_daten_weg.png"))
        if z["kind"] != "data" or z["retries"] < 3 or "Spieldaten konnten nicht geladen werden" not in tx or "queen.1c" not in pg.locator("#fqMsg").input_value():
            fehler.append(f"{tag}: fehlende Spieldaten geben keine klare Meldung nach Wiederholungen (Tafel: {tx[:120]!r}; {z})")
        elif not pg.locator("#fqCopy").is_visible() or not pg.locator("#fqAgain").is_visible():
            fehler.append(f"{tag}: «Fehler kopieren» / «Nochmal» fehlt")
        else:
            print(f"{tag:<18} Daten weg -> Meldung nach {z['retries']} Wiederholungen", flush=True)
    except Exception as e:
        fehler.append(f"{tag} (Daten weg): {e.__class__.__name__}: {str(e)[:200]}")
    ctx.close()


# ---- MoveEye side of FOTAQ (639zzg): load (pins, free space, wrong checksum), unpack, games port, tile, admin tab ------------------
def _neueste_datei():
    import glob
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


def _fake_fotaq(tag):
    """three tiny ZIP like the real package (engine, de, en) -> {name: bytes}"""
    import io
    n = tag.split("-")[1]
    eng = {"index.html": open(os.path.join(HIER, "fotaq", "index.html"), "rb").read(), "thumb.svg": open(os.path.join(HIER, "fotaq", "thumb.svg"), "rb").read(),
           "scummvm.js": b"/* test */", "scummvm.wasm": b"\0asm\1\0\0\0", "LIZENZEN.txt": "Test-Paket".encode(),
           "fotaq.json": json.dumps({"tag": tag}).encode(), "data/index.json": b'{"games":{},"queen.tbl":4}', "data/queen.tbl": b"QTBL"}
    out = {}
    for k, files in (("engine", eng), ("de", {"data/games/de/queen.1c": os.urandom(300000), "data/games/de/readme.txt": b"FOTAQ Freeware"}),
                     ("en", {"data/games/en/queen.1c": os.urandom(200000), "data/games/en/readme.txt": b"FOTAQ Freeware"})):
        b = io.BytesIO()
        with zipfile.ZipFile(b, "w") as z:
            for p, d in files.items():
                z.writestr(p, d)
        out[f"fotaq-{k}-{n}.zip"] = (k, b.getvalue(), sum(len(d) for d in files.values()))
    return out


def fotaq_moveeye(datei, fehler, warn, bilder, release="", pins=""):
    import base64
    import time
    import urllib.request
    sys.path.insert(0, HIER)
    from piper_test import Srv
    home = tempfile.mkdtemp(prefix="mw_fotaq_home_")
    os.environ["MOTIONWATCH_HOME"] = home
    ns = {"__name__": "mw_fotaq_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["DATA_DIR"] = home
    ns["log_event"] = lambda *a, **k: None
    ns["lan_guest_ip"] = lambda ip, fwd="": not fwd          # test: 127.0.0.1 counts as own Wi-Fi (on the device: tunnel = outside)
    CFG, F, DL = ns["CFG"], ns["FOTAQ_FILES"], ns["FOTAQ_DL"]

    def ok(c, what):
        print(("  ✓ " if c else "  ✗ ") + what, flush=True)
        if not c:
            fehler.append("FOTAQ MoveEye: " + what)
    ok(not ns["fotaq_pinned"]() or all(f["size"] for f in F.values()), "Pins im Programm: alle oder keine")
    ok(ns["fotaq_selftest"](), "Selbsttest 639zzg")
    srv = Srv()
    tag = ns["FOTAQ_TAG"]
    if release:                                    # the real assets of a (probe) release: pins from its pins.txt
        tx = open(pins, encoding="utf-8").read() if os.path.isfile(pins) else urllib.request.urlopen(release.rstrip("/") + "/pins.txt", timeout=60).read().decode()
        tag = re.search(r"fotaq(?:probe)?-\d+", release.rstrip("/").rsplit("/", 1)[-1]).group(0)
        ns["FOTAQ_TAG"] = tag
        for m in re.finditer(r"^PIN (fotaq-([a-z]+)-\d+\.zip) size=(\d+) sha256=([0-9a-f]{64}) unpacked=(\d+)", tx, re.M):
            F[m.group(2)] = {"name": m.group(1), "size": int(m.group(3)), "sha256": m.group(4), "unpacked": int(m.group(5))}
        ns["FOTAQ_BASE"]["url"] = release.rstrip("/") + "/"
    else:
        for name, (k, b, unz) in _fake_fotaq(tag).items():
            F[k] = {"name": name, "size": len(b), "sha256": hashlib.sha256(b).hexdigest(), "unpacked": unz}
            srv.files["/" + tag + "/" + name] = b
        ns["FOTAQ_BASE"]["url"] = srv.url + tag + "/"
    CFG.update(https_extra=False, lang="de", tausch_free_gb=0.1)
    PW = "Admin-Pass-123"
    assert ns["web_pw_set"](PW)[0]
    okk, err = ns["users_action"]({"action": "add", "name": "Anna", "password": "anna-pass-1", "role": "family"})
    assert okk, err
    ws = ns["WebStream"](None)
    ws._serve = lambda app, ctx: None
    ws.start()
    app = ws.app
    c = app.test_client(use_cookies=False)
    H = {"Authorization": "Basic " + base64.b64encode(f"admin:{PW}".encode()).decode()}
    HA = {"Authorization": "Basic " + base64.b64encode(b"Anna:anna-pass-1").decode()}

    def party(d=None, h=H):
        r = c.post("/api/party", json=d, headers=h) if d else c.get("/api/party", headers=h)
        return r.status_code, (r.get_json(silent=True) or {})

    def warten(limit=900):
        t0 = time.time()
        while DL["running"] and time.time() - t0 < limit:
            time.sleep(0.2)
    code, j = party()
    fs = j.get("fotaq") or {}
    ok(code == 200 and fs.get("pinned") and not fs.get("installed"), f"/api/party: fotaq gepinnt, nicht installiert ({fs.get('size')} Bytes)")
    ok(all(x.get("dir") != "fotaq" for x in j.get("games", [])), "nicht installiert: keine Kachel")
    code, j = party({"action": "fotaq_install"}, HA)
    ok(code == 403, f"Familie darf nicht laden ({code})")
    CFG["tausch_free_gb"] = 1e6                     # rule: always tausch_free_gb free
    code, j = party({"action": "fotaq_install"})
    ok(code == 400 and "Platz" in str(j.get("error")) and not DL["running"], f"zu wenig Platz: nicht geladen ({code} {j.get('error')})")
    CFG["tausch_free_gb"] = 0.1
    if not release:
        de = "/" + tag + "/" + F["de"]["name"]
        srv.tamper.add(de)
        party({"action": "fotaq_install"}); warten()
        ok(not ns["fotaq_installed"]() and "checksum" in DL["msg"], f"veränderte Datei abgelehnt ({DL['msg']})")
        srv.tamper.discard(de)
        srv.extra = b"x" * 10
        party({"action": "fotaq_install"}); warten()
        ok(not ns["fotaq_installed"]() and ("large" in DL["msg"] or "size" in DL["msg"] or "checksum" in DL["msg"]), f"zu grosse Datei abgelehnt ({DL['msg']})")
        srv.extra = b""
    if bilder:
        fotaq_mw_bilder(ns, app, PW, bilder, fehler, nur_admin="_auswahl")
    if not release:                                  # languages one by one (wish of the owner): DE only, EN later, DE away
        fotaq_sprachen(ns, c, party, warten, srv, tag, ok)
    t0 = time.time()
    code, j = party({"action": "fotaq_install", "langs": ["de", "en"]})
    seen = 0
    while DL["running"] and time.time() - t0 < 1800:
        seen = max(seen, DL["got"]); time.sleep(0.3)
    ok(code == 200 and ns["fotaq_installed"](), f"geladen und entpackt in {time.time() - t0:.0f} s ({DL['msg'] or 'ok'})")
    ok(not os.path.exists(ns["fotaq_dl_dir"]()), "ZIP danach gelöscht")
    gl = ns["games_list"]()
    g = next((x for x in gl if x.get("dir") == "fotaq"), None)
    ok(g is not None and g["input"] == "keys" and g["icon"] == "thumb.svg" and g["start"] == "start.html", "Kachel in der Gruppe «⌨️ Am PC mit Tastatur und Maus» (3.70.2)")
    ok(g is not None and g.get("note") == "Am PC spielen – auf iPad/iPhone stürzt es ab" and len(g.get("notes") or {}) == 5, "Kachel: Hinweis «Am PC spielen …» (5 Sprachen)")
    ok(ns["games_list"](extra=False) == [], "games_list(extra=False): die Sammlung allein (leer)")
    r = c.get("/spiele", environ_base={"REMOTE_ADDR": "192.168.1.20"})
    t = r.get_data(as_text=True)
    ok(r.status_code == 200 and "Flight of the Amazon Queen" in t and 'src="/spiele/thumb/fotaq"' in t and "⌨️ Am PC mit Tastatur und Maus" in t and "👆" not in t,
       "/spiele zeigt die Kachel mit Bild in der PC-Gruppe")
    ok("⚠️ Am PC spielen – auf iPad/iPhone stürzt es ab" in t and "/g/fotaq/start.html" in t, "/spiele: Hinweis auf der Kachel, Link auf die Warnseite")
    pv = ns["party_view"]("") if "party_view" in ns else {}
    ok(any(x.get("dir") == "fotaq" and x.get("note") and x.get("input") == "keys" for x in (pv.get("games") or [])), "Gästeseite /p/<key>/: Kachel mit Hinweis in der PC-Gruppe")
    ok("g.note ?" in ns["PARTY_PAGE"] and 'L(x)("note", "notes")' in ns["TOOLS_PAGE"] and 'id = "fotaq-note"' in ns["TOOLS_PAGE"], "Gästeseite und Reiter Spielecke zeigen den Hinweis")
    r = c.get("/spiele/thumb/fotaq", environ_base={"REMOTE_ADDR": "192.168.1.20"})
    ok(r.status_code == 200 and r.mimetype == "image/svg+xml", f"Bild der Kachel vom gleichen Ursprung (3.69.2, {r.status_code} {r.mimetype})")
    r = c.get("/party/thumb/fotaq", headers=H)
    ok(r.status_code == 200 and r.mimetype == "image/svg+xml", f"Reiter Spielecke: Bild aus DATA_DIR/fotaq ({r.status_code})")
    # the games port (own origin), like the phones use it
    import socket
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); wp = sk.getsockname()[1]
    if not ns["GAMESRV"]["port"]:
        CFG["web_port"] = wp - 2
        ns["games_server_start"]()
    gp = ns["GAMESRV"]["port"]
    ok(gp > 0, f"Spiele-Port läuft ({gp})")
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def get(path, hdr=None):
        try:
            with op.open(urllib.request.Request(f"http://127.0.0.1:{gp}{path}", headers=hdr or {}), timeout=60) as x:
                return x.status, dict(x.headers), x.read()
        except urllib.error.HTTPError as e:
            return e.code, dict(e.headers), b""
    s_, h_, b_ = get("/g/fotaq/")
    ok(s_ == 200 and b'id="mw-back"' in b_ and b"Flight of the Amazon Queen" in b_ and "Trotzdem starten".encode() in b_, "Port: Warnseite (3.70.2) mit «✕ Zurück» von MoveEye")
    s2, _h, b2 = get("/g/fotaq/start.html")
    ok(s2 == 200 and b2 == b_, "Port: start.html = Warnseite")
    s_, h_, b_ = get("/g/fotaq/index.html")
    ok(s_ == 200 and b'id="mw-back"' in b_ and b'id="backPick"' in b_ and b"Trotzdem starten" not in b_, "Port: index.html = Startseite des Pakets (unverändert)")
    fotaq_ios_warnung(gp, ok)
    s_, h_, b_ = get("/g/fotaq/scummvm.wasm")
    ok(s_ == 200 and h_.get("Content-Type", "").startswith("application/wasm") and "Last-Modified" in h_, f"Port: scummvm.wasm als application/wasm ({h_.get('Content-Type')}, {len(b_)} Bytes)")
    s2, _h, b2 = get("/g/fotaq/scummvm.wasm", {"If-Modified-Since": h_.get("Last-Modified", "")})
    ok(s2 == 304 and not b2, f"Port: unverändert -> 304 ({s2})")
    for bad in ("/g/fotaq/fotaq.ok", "/g/fotaq/../settings.json", "/g/fotaq/%2e%2e/settings.json", "/g/fotaq/data/../../fotaq_dl/x"):
        s_, _h, _b = get(bad)
        ok(s_ == 404, f"Port: {bad} -> 404 ({s_})")
    q = os.path.join(ns["fotaq_dir"](), "data", "games", "de")
    big = max((os.path.join(q, x) for x in os.listdir(q)), key=os.path.getsize)
    s_, h_, b_ = get("/g/fotaq/data/games/de/" + os.path.basename(big))
    ok(s_ == 200 and len(b_) == os.path.getsize(big), f"Port: Spieldaten gestreamt ({len(b_)} Bytes)")
    if bilder:
        fotaq_mw_bilder(ns, app, PW, bilder, fehler)
    if release:                                     # the real game from the real games port of MoveEye
        from playwright.sync_api import sync_playwright
        with sync_playwright() as pw:
            br = pw.chromium.launch(args=FOTAQ_ARGS)
            fotaq_pruefen(br, f"http://127.0.0.1:{gp}", fehler, warn, bilder)
            br.close()
    if not release:
        fotaq_neue_engine(ns, c, party, warten, srv, get, ok)
    code, j = party({"action": "fotaq_delete"})
    ok(code == 200 and not ns["fotaq_installed"]() and not os.path.exists(ns["fotaq_dir"]()), "Entfernen")
    shutil.rmtree(home, ignore_errors=True)


def fotaq_neue_engine(ns, c, party, warten, srv, get, ok):
    """3.88: «Test B» wird das Spiel (fotaq-2). Ein Gerät mit der alten Engine spielt weiter wie bisher (Warnseite, PC-Gruppe),
    der Admin lädt die neue Fassung: nur die Engine, die Sprachen bleiben auf der Karte. Danach: Kachel für Touch, kein
    Hinweis, keine Warnseite. Schlägt der Tausch fehl, ist alles wie vorher."""
    F, DL = ns["FOTAQ_FILES"], ns["FOTAQ_DL"]
    alt = dict(F["engine"])
    q = os.path.join(ns["fotaq_dir"](), "data", "games")
    vorher = {L: (os.stat(os.path.join(q, L, "queen.1c")).st_ino, hashlib.sha256(open(os.path.join(q, L, "queen.1c"), "rb").read()).hexdigest()) for L in ("de", "en")}
    name, (k, b, unz) = next((n_, v_) for n_, v_ in _fake_fotaq("fotaq-77").items() if v_[0] == "engine")
    alt_tag = ns["FOTAQ_TAG"]
    ns["FOTAQ_TAG"] = "fotaq-77"
    ns["FOTAQ_OLD_SHA"] = {alt["sha256"]}
    F["engine"] = {"name": name, "size": len(b), "sha256": hashlib.sha256(b).hexdigest(), "unpacked": unz, "ios": True}
    srv.files["/" + alt_tag + "/" + name] = b
    st = party()[1]["fotaq"]
    ok(ns["fotaq_installed"]() and ns["fotaq_engine"]() == "old" and st["installed"] and st["update"] and not st["ios"] and not st["engine"] and st["langs"] == ["de", "en"],
       "neue Engine gepinnt, alte installiert: das Spiel bleibt da, «Neue Fassung laden» wird angeboten")
    g = next((x for x in ns["games_list"]() if x.get("dir") == "fotaq"), {})
    ok(g.get("input") == "keys" and g.get("note") and g.get("start") == "start.html" and "Trotzdem starten".encode() in get("/g/fotaq/")[2],
       "mit der alten Engine: weiter PC-Gruppe, Hinweis und Warnseite")
    ok(ns["fotaq_need"](["de", "en"]) == (["engine"], len(b), unz), f"«Neue Fassung laden» lädt nur die Engine ({len(b)} Bytes)")
    echt = ns["_fotaq_ok_write"]

    def kaputt(parts):
        raise OSError("Karte voll (Test)")
    ns["_fotaq_ok_write"] = kaputt                        # the swap fails half way: everything is as before
    party({"action": "fotaq_install", "langs": ["de", "en"]}); warten()
    ns["_fotaq_ok_write"] = echt
    ok(ns["fotaq_engine"]() == "old" and ns["fotaq_langs"]() == ["de", "en"] and "Karte voll" in DL["msg"] and not os.path.exists(ns["fotaq_dir"]() + ".alt")
       and all(os.stat(os.path.join(q, L, "queen.1c")).st_ino == vorher[L][0] for L in vorher) and b"/* test */" in get("/g/fotaq/scummvm.js")[2],
       f"Tausch der Engine schlägt fehl: alte Engine und beide Sprachen unverändert ({DL['msg']})")
    code, j = party({"action": "fotaq_install", "langs": ["de", "en"]}); warten()
    st = party()[1]["fotaq"]
    ok(code == 200 and not DL["msg"] and ns["fotaq_engine"]() == "new" and st["installed"] and st["ios"] and st["engine"] and not st["update"] and st["langs"] == ["de", "en"],
       f"neue Fassung geladen ({DL['msg'] or 'ok'})")
    ok(DL["total"] == len(b) and all(os.stat(os.path.join(q, L, "queen.1c")).st_ino == vorher[L][0]
                                     and hashlib.sha256(open(os.path.join(q, L, "queen.1c"), "rb").read()).hexdigest() == vorher[L][1] for L in vorher),
       "nur die Engine geladen: die Spieldaten beider Sprachen sind dieselben Dateien wie vorher")
    ok(json.load(open(os.path.join(q, "index.json"))) == {"de": {}, "en": {}} and json.load(open(os.path.join(ns["fotaq_dir"](), "fotaq.json")))["tag"] == "fotaq-77"
       and not os.path.exists(ns["fotaq_dir"]() + ".alt") and not os.path.exists(ns["fotaq_dl_dir"]()), "Ordner aufgeräumt, Sprachliste und neue Engine da")
    g = next((x for x in ns["games_list"]() if x.get("dir") == "fotaq"), {})
    ok(g.get("input") == "touch" and "note" not in g and "notes" not in g and g.get("start") == "index.html", "Kachel neu in der Gruppe «👆 Touch», ohne Hinweis")
    t = c.get("/spiele", environ_base={"REMOTE_ADDR": "192.168.1.20"}).get_data(as_text=True)
    ok("Flight of the Amazon Queen" in t and "👆" in t and "Am PC spielen" not in t and "/g/fotaq/index.html" in t and "start.html" not in t, "/spiele: Kachel für Handy und Tablet, kein «Am PC spielen»")
    pv = ns["party_view"]("") if "party_view" in ns else {}
    ok(any(x.get("dir") == "fotaq" and not x.get("note") and x.get("input") == "touch" for x in (pv.get("games") or [])), "Gästeseite: Kachel ohne Hinweis in der Touch-Gruppe")
    for pfad in ("/g/fotaq/", "/g/fotaq/start.html", "/g/fotaq/index.html"):
        s_, h_, b_ = get(pfad)
        ok(s_ == 200 and b'id="backPick"' in b_ and b"Trotzdem starten" not in b_ and b'id="fotaq-warn"' not in b_ and b'id="mw-back"' in b_, f"Port: {pfad} = Startseite des Spiels, keine Warnseite")
    s_, h_, b_ = get("/g/fotaq/data/games/de/queen.1c", {"Range": "bytes=100-299"})
    ok(s_ == 206 and len(b_) == 200, "Port: Spieldaten in Stücken («Range»)")
    code, j = party({"action": "fotaq_remove", "lang": "en"})
    ok(code == 200 and ns["fotaq_langs"]() == ["de"] and ns["fotaq_ios"](), "eine Sprache entfernen geht weiter")
    party({"action": "fotaq_install", "langs": ["en"]}); warten()
    ok(ns["fotaq_langs"]() == ["de", "en"] and ns["fotaq_engine"]() == "new", "Sprache wieder dazu: die Engine bleibt")
    code, j = party({"action": "fotaq_delete"})
    party({"action": "fotaq_install", "langs": ["de"]}); warten()
    ok(ns["fotaq_engine"]() == "new" and ns["fotaq_ios"]() and ns["fotaq_langs"]() == ["de"], "neue Installation: gleich die neue Engine")


FOTAQ_UA = {
    "iPhone": "Mozilla/5.0 (iPhone; CPU iPhone OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1",
    "iPad": "Mozilla/5.0 (iPad; CPU OS 18_1 like Mac OS X) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Mobile/15E148 Safari/604.1",
    "iPad als Mac": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15",
    "Mac": "Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/605.1.15 (KHTML, like Gecko) Version/18.1 Safari/605.1.15",
    "Windows": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/130.0.0.0 Safari/537.36",
}


def fotaq_ios_warnung(gp, ok):
    """3.70.2: iPhone / iPad (also as Mac with touch) see the warning with «Trotzdem starten», which goes on to index.html;
    a PC (Windows, Mac without touch) goes straight on; English browser -> English text"""
    try:
        from playwright.sync_api import sync_playwright
    except ImportError:
        print("  (Playwright fehlt: Warnseite im Browser nicht geprüft)", flush=True)
        return
    url = f"http://127.0.0.1:{gp}/g/fotaq/"
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for name, touch, lang in (("iPhone", True, "de-CH"), ("iPad", True, "de-CH"), ("iPad als Mac", True, "en-GB"), ("Mac", False, "de-CH"), ("Windows", False, "de-CH")):
            ios = name.startswith("i")
            cx = br.new_context(user_agent=FOTAQ_UA[name], has_touch=touch, is_mobile=name == "iPhone", locale=lang,
                                viewport={"width": 390, "height": 844} if name == "iPhone" else {"width": 1024, "height": 1366} if ios else {"width": 1280, "height": 800})
            pg = cx.new_page()
            errs = []
            pg.on("pageerror", lambda e: errs.append(str(e)))
            pg.goto(url, wait_until="domcontentloaded")
            if ios:
                pg.wait_for_selector("#fotaq-warn:not([hidden])", timeout=8000)
                tx = pg.inner_text("#warn")
                want = ("On iPad/iPhone the game crashes after about a minute. Play on the PC." if lang.startswith("en")
                        else "Auf iPad/iPhone stürzt das Spiel nach etwa einer Minute ab. Am PC spielen.")
                ok(want in tx and "/g/fotaq/" in pg.url and "index.html" not in pg.url, f"{name}: Warnung vor dem Start ({tx.strip()[:60]} …)")
                bt = pg.inner_text("#go")
                ok(("Start anyway" if lang.startswith("en") else "Trotzdem starten") in bt, f"{name}: Knopf «{bt.strip()}»")
                pg.click("#go")
                pg.wait_for_url("**/g/fotaq/index.html", timeout=8000)
                ok(pg.url.endswith("/g/fotaq/index.html"), f"{name}: «Trotzdem starten» -> Startseite des Spiels")
            else:
                pg.wait_for_url("**/g/fotaq/index.html", timeout=8000)
                ok(pg.url.endswith("/g/fotaq/index.html") and pg.locator("#fotaq-warn").count() == 0, f"{name}: keine Warnung, gleich zur Startseite")
            ok(not [e for e in errs if "start" in e.lower() or "fotaq" in e.lower()], f"{name}: keine JS-Fehler der Warnseite")
            cx.close()
        br.close()


def _launcher_sprachen(ns):
    """the language buttons the start page shows (served by the games port of MoveEye, real index.html)"""
    from playwright.sync_api import sync_playwright
    ns["games_server_start"]() if not ns["GAMESRV"]["port"] else None
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        pg = br.new_page()
        pg.goto(f"http://127.0.0.1:{ns['GAMESRV']['port']}/g/fotaq/index.html")
        pg.wait_for_function("() => window.FOTAQ_LANGS !== null && window.FOTAQ_LANGS !== undefined", timeout=10000)
        out = [L for L in ("de", "en") if pg.locator("#btn-" + L).is_visible()]
        br.close()
    return out


def fotaq_sprachen(ns, c, party, warten, srv, tag, ok):
    import socket
    F, DL = ns["FOTAQ_FILES"], ns["FOTAQ_DL"]
    if not ns["GAMESRV"]["port"]:
        with socket.socket() as sk:
            sk.bind(("127.0.0.1", 0)); wp = sk.getsockname()[1]
        ns["CFG"]["web_port"] = wp - 2
        ns["games_server_start"]()
    gi = lambda: json.load(open(os.path.join(ns["fotaq_dir"](), "data", "games", "index.json")))
    eng = "/" + tag + "/" + F["engine"]["name"]
    code, j = party({"action": "fotaq_install", "langs": []})
    ok(code == 400 and not DL["running"], f"keine Sprache gewählt: nicht geladen ({code} {j.get('error')})")
    st = party()[1]["fotaq"]
    ok(st["parts"]["de"]["size"] == F["de"]["size"] and not st["engine"], "Zustand nennt die Grösse jeder Sprache")
    party({"action": "fotaq_install", "langs": ["de"]}); warten()
    n0 = sum(1 for h in srv.hits if h[0] == eng)
    st = party()[1]["fotaq"]
    ok(ns["fotaq_installed"]() and st["langs"] == ["de"] and not os.path.exists(os.path.join(ns["fotaq_dir"](), "data", "games", "en")),
       f"nur Deutsch installiert ({st['langs']}, {DL['msg'] or 'ok'})")
    ok(gi() == {"de": {}}, f"data/games/index.json nur de ({gi()})")
    ok(_launcher_sprachen(ns) == ["de"], "Startseite bietet nur Deutsch an")
    ok(ns["fotaq_need"](["de", "en"])[1] == F["en"]["size"], "Englisch dazu: nur die Englisch-ZIP (Engine schon da)")
    party({"action": "fotaq_install", "langs": ["en"]}); warten()
    st = party()[1]["fotaq"]
    ok(st["langs"] == ["de", "en"] and sum(1 for h in srv.hits if h[0] == eng) == n0, f"Englisch später dazu, Engine nicht nochmals geladen ({st['langs']})")
    ok(_launcher_sprachen(ns) == ["de", "en"], "Startseite bietet beide Sprachen an")
    code, j = party({"action": "fotaq_remove", "lang": "de"})
    st = party()[1]["fotaq"]
    ok(code == 200 and st["langs"] == ["en"] and not os.path.exists(os.path.join(ns["fotaq_dir"](), "data", "games", "de")) and gi() == {"en": {}},
       f"Deutsch entfernt, Englisch bleibt ({st['langs']})")
    ok(_launcher_sprachen(ns) == ["en"], "Startseite bietet nur Englisch an")
    r = c.get("/spiele", environ_base={"REMOTE_ADDR": "192.168.1.20"})
    ok("Flight of the Amazon Queen" in r.get_data(as_text=True), "Kachel bleibt mit einer Sprache")
    code, j = party({"action": "fotaq_remove", "lang": "en"})
    ok(code == 200 and not ns["fotaq_installed"]() and not os.path.exists(ns["fotaq_dir"]()), "letzte Sprache entfernt: alles weg, keine Kachel")


def fotaq_mw_bilder(ns, app, PW, bilder, fehler, nur_admin=""):
    """screenshots: the tile on /spiele (phone) and the admin tab «Spielecke» (phone, PC)"""
    from playwright.sync_api import sync_playwright
    from werkzeug.serving import make_server
    import socket
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
    srv = make_server("127.0.0.1", port, app, threaded=True)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"http://127.0.0.1:{port}"
    os.makedirs(bilder, exist_ok=True)
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            for name, vp, mob in (("handy", {"width": 390, "height": 844}, True), ("pc", {"width": 1280, "height": 900}, False)):
                ctx = br.new_context(viewport=vp, is_mobile=mob, has_touch=mob, device_scale_factor=2 if mob else 1,
                                     http_credentials={"username": "admin", "password": PW}, locale="de-CH")
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-theme','dark')}catch(e){}")
                pg = ctx.new_page(); errs = []
                pg.on("pageerror", lambda e, errs=errs: errs.append(str(e)[:200]))
                pg.goto(base + "/spiele"); pg.wait_for_timeout(800)
                tile = pg.locator("a.c", has_text="Flight of the Amazon Queen")
                if nur_admin:
                    pass
                elif not tile.count():
                    fehler.append(f"FOTAQ MoveEye {name}: keine Kachel auf /spiele")
                else:
                    tile.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
                    pg.screenshot(path=os.path.join(bilder, f"fotaq_kachel_{name}.png"))
                pg.goto(base + "/party"); pg.wait_for_timeout(2500)
                fb = pg.locator("#fotaq-box")
                if not fb.count():
                    fehler.append(f"FOTAQ MoveEye {name}: Abschnitt im Reiter Spielecke fehlt")
                else:
                    pg.locator("[data-u-open=gc-load]").click(); pg.wait_for_timeout(500)      # 5.25.0: «Spiele nachladen» = eigene Ebene
                    fb.scroll_into_view_if_needed(); pg.wait_for_timeout(300)
                    pg.screenshot(path=os.path.join(bilder, f"fotaq_admin{nur_admin}_{name}.png"))
                    if nur_admin and fb.locator("#fotaq-l-en").count():          # the size follows the choice
                        b0 = fb.locator("#fotaq-install").inner_text(); fb.locator("#fotaq-l-en").click(); pg.wait_for_timeout(200)
                        b1 = fb.locator("#fotaq-install").inner_text(); fb.locator("#fotaq-l-de").click(); pg.wait_for_timeout(200)
                        dis = fb.locator("#fotaq-install").is_disabled(); fb.locator("#fotaq-l-de").click(); fb.locator("#fotaq-l-en").click()
                        if b0 == b1 or not dis:
                            fehler.append(f"FOTAQ MoveEye {name}: Grösse folgt der Sprachwahl nicht ({b0} / {b1}, ohne Sprache gesperrt: {dis})")
                        else:
                            print(f"  ✓ {name}: Knopf «{b0}» → nur Deutsch «{b1}», ohne Sprache gesperrt", flush=True)
                for e in errs:
                    fehler.append(f"FOTAQ MoveEye {name}: JavaScript: {e}")
                ctx.close()
            br.close()
    finally:
        srv.shutdown()


_PNG_1PX = ("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mP8z8BQDwAEhQGAhKmMIQAAAABJRU5ErkJggg==")


def kacheln_https(datei, fehler, ohne_browser=False):
    """3.69.2: the tile pictures (admin tab, /spiele, /p/<key>/) come from the same origin - over https no http:// picture
    (mixed content: Safari blocks it, the tile stays empty); the thumb routes give only thumb.svg / thumb.png of listed games"""
    import base64
    import ssl
    import subprocess
    import socket
    from werkzeug.serving import make_server
    home = tempfile.mkdtemp(prefix="mw_kachel_home_")
    os.environ["MOTIONWATCH_HOME"] = home
    ns = {"__name__": "mw_kachel_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    ns["DATA_DIR"] = home
    ns["log_event"] = lambda *a, **k: None
    ns["lan_guest_ip"] = lambda ip, fwd="": not fwd          # test: 127.0.0.1 = own Wi-Fi, with X-Forwarded-For = outside

    def ok(c, what):
        print(("  ✓ " if c else "  ✗ ") + what, flush=True)
        if not c:
            fehler.append("Kacheln https: " + what)
    gd = os.path.join(home, "games")
    spiele = [("t-svg", "thumb.svg", b'<svg xmlns="http://www.w3.org/2000/svg" width="64" height="64"><rect width="64" height="64" fill="#2a7"/></svg>'),
              ("t-png", "thumb.png", base64.b64decode(_PNG_1PX)), ("t-emoji", "🎲", None), ("t-html", "index.html", None)]
    for d, ic, data in spiele:
        os.makedirs(os.path.join(gd, d), exist_ok=True)
        open(os.path.join(gd, d, "index.html"), "w").write("<!doctype html><title>x</title>")
        if data:
            open(os.path.join(gd, d, ic), "wb").write(data)
    # 23.12.2026: eine alte Sammlung auf dem Gerät – Racer (herausgenommen) und Hextris, das die Punkte noch verschickt
    os.makedirs(os.path.join(gd, "racer")); open(os.path.join(gd, "racer", "v4.final.html"), "w").write("<title>alt</title>")
    os.makedirs(os.path.join(gd, "hextris", "js"))
    open(os.path.join(gd, "hextris", "js", "main.js"), "w").write("if (x) {\n\t\t\t$.get('http://54.183.184.126/' + String(score))\n\t\t\thighscores.push(score);\n}\n")
    spiele.append(("racer", "🏎️", None))
    json.dump({"version": "GS-T", "games": [{"dir": d, "name": "Spiel " + d, "icon": ic, "input": "touch", "start": "v4.final.html" if d == "racer" else "index.html"} for d, ic, _ in spiele]},
              open(os.path.join(gd, "games.json"), "w"))
    ns["GAMESRV"]["port"] = 5999                    # the games port «runs»: before 3.69.2 the pictures pointed to http://<host>:5999
    PW = "Admin-Pass-123"
    assert ns["web_pw_set"](PW)[0]
    ws = ns["WebStream"](None)
    ws._serve = lambda app, ctx: None
    ws.start()
    app = ws.app
    ns["party_open"](2)
    key = ns["PARTY"]["key"]
    c = app.test_client(use_cookies=False)
    H = {"Authorization": "Basic " + base64.b64encode(f"admin:{PW}".encode()).decode()}
    B = "https://pi.local:5001"
    ok("racer" not in [x["dir"] for x in ns["games_list"](extra=False)] and "racer" not in c.get("/spiele", base_url=B).get_data(as_text=True), "alte Sammlung: keine Kachel «Racer» mehr")
    for path, h, ziel in (("/spiele/g/racer/v4.final.html", {}, "/spiele"), ("/games/racer/", H, "/party"), ("/p/%s/g/racer/v4.final.html" % key, {}, "/p/%s/" % key)):
        r = c.get(path, base_url=B, headers=h)
        ok(r.status_code == 302 and r.headers["Location"].endswith(ziel) and c.get(ziel, base_url=B, headers=h).status_code == 200, f"altes Lesezeichen {path} führt zur Spieleliste ({r.status_code} {r.headers.get('Location')})")
    with socket.socket() as sk:                     # der Spiele-Port (web_port + 2) räumt beim Start auf und leitet weiter
        sk.bind(("127.0.0.1", 0)); ns["CFG"]["web_port"] = sk.getsockname()[1] - 2
    ns["games_server_start"]()
    import http.client
    hc = http.client.HTTPConnection("127.0.0.1", ns["GAMESRV"]["port"], timeout=10); hc.request("GET", "/g/racer/v4.final.html"); r = hc.getresponse(); r.read()
    ok(r.status == 302 and (r.getheader("Location") or "").endswith(":%d/spiele" % ns["CFG"]["web_port"]), f"Spiele-Port: altes Lesezeichen → Spieleliste ({r.status} {r.getheader('Location')})")
    mj = open(os.path.join(gd, "hextris", "js", "main.js")).read()
    ok(not os.path.exists(os.path.join(gd, "racer")) and "$.get" not in mj and "highscores.push(score);" in mj, "alte Sammlung aufgeräumt: Racer gelöscht, Hextris verschickt nichts, Punkte bleiben")
    ns["games_clean"]()
    ns["GAMESRV"]["port"] = 5999
    img_http = re.compile(r'<img[^>]+src="http://|\.src\s*=\s*"http://|<img src="\$\{[^}]*\}"[^>]*>|im\.src = "/games/')
    for B_ in (B, "http://pi.local:5000"):
        for path, h in (("/spiele", {}), ("/p/%s/" % key, {}), ("/party", H), ("/tools", H)):
            r = c.get(path, base_url=B_, headers=h)
            html = r.get_data(as_text=True)
            bad = [m.group(0)[:80] for m in img_http.finditer(html) if "/thumb/" not in m.group(0)]
            ok(r.status_code == 200 and not bad, f"{B_.split(':')[0]} {path}: keine http://-Bilder ({r.status_code} {bad[:2]})")
    html = c.get("/spiele", base_url=B).get_data(as_text=True)
    ok('src="/spiele/thumb/t-svg"' in html and 'src="/spiele/thumb/t-png"' in html and "http://pi.local:5999/g/t-svg/" in html,
       "/spiele: Bilder vom gleichen Ursprung, das Spiel selbst weiter auf dem Spiele-Port")
    for path, h, want, ct in (("/party/thumb/t-svg", H, 200, "image/svg+xml"), ("/party/thumb/t-png", H, 200, "image/png"),
                              ("/party/thumb/t-emoji", H, 404, ""), ("/party/thumb/t-html", H, 404, ""), ("/party/thumb/nix", H, 404, ""),
                              ("/party/thumb/t-svg", {}, 401, ""), ("/spiele/thumb/t-svg", {}, 200, "image/svg+xml"),
                              ("/spiele/thumb/t-svg", {"X-Forwarded-For": "203.0.113.9"}, 404, ""),
                              ("/p/%s/thumb/t-png" % key, {}, 200, "image/png"), ("/p/falsch/thumb/t-png", {}, 404, "")):
        r = c.get(path, base_url=B, headers=h)
        good = r.status_code == want and (not ct or (r.mimetype == ct and r.headers.get("X-Content-Type-Options") == "nosniff"
                                                      and "sandbox" in r.headers.get("Content-Security-Policy", "")))
        ok(good, f"{path} {'(angemeldet)' if h is H else '(außen)' if h else ''}: {r.status_code} {r.mimetype}")
    if ohne_browser:
        return
    from playwright.sync_api import sync_playwright
    tmp = tempfile.mkdtemp(prefix="mw_kachel_tls_")
    subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", os.path.join(tmp, "k.pem"), "-out", os.path.join(tmp, "c.pem"),
                    "-days", "1", "-subj", "/CN=localhost"], check=True, capture_output=True)
    ctx_ = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    ctx_.load_cert_chain(os.path.join(tmp, "c.pem"), os.path.join(tmp, "k.pem"))
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
    srv = make_server("127.0.0.1", port, app, threaded=True, ssl_context=ctx_)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f"https://localhost:{port}"
    try:
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            for name, vp, mob in (("handy", {"width": 390, "height": 2400}, True), ("pc", {"width": 1280, "height": 2400}, False)):
                bctx = br.new_context(viewport=vp, is_mobile=mob, has_touch=mob, ignore_https_errors=True,
                                      http_credentials={"username": "admin", "password": PW}, locale="de-CH")
                bctx.add_init_script("try{localStorage.setItem('mw-lang','de')}catch(e){}")
                for path in ("/spiele", "/p/%s/" % key, "/party"):
                    pg = bctx.new_page(); http_imgs = []
                    pg.on("request", lambda rq, l=http_imgs: l.append(rq.url) if rq.resource_type == "image" and rq.url.startswith("http://") else None)
                    pg.goto(base + path); pg.wait_for_timeout(1500)
                    if path.startswith("/p/") and pg.locator("#nm").is_visible():          # the game evening: join first
                        pg.fill("#nm", "Test-" + name); pg.click("#go"); pg.wait_for_timeout(2500)
                    pg.evaluate("document.querySelectorAll('img').forEach(i => { i.loading = 'eager'; })")
                    pg.wait_for_timeout(800)
                    st = pg.evaluate("[...document.querySelectorAll('a.c img')].map(i => [i.getAttribute('src'), i.complete && i.naturalWidth > 0])")
                    srcs = {s for s, _ in st}
                    want = {s for s in srcs if s and ("t-svg" in s or "t-png" in s)}
                    ok(len(want) == 2 and all(g for s, g in st if s in want) and not http_imgs,
                       f"{name} {path.split('/')[1] or path}: {len(want)} Kachel-Bilder geladen über https, keine http://-Bilder ({st} {http_imgs[:2]})")
                    pg.close()
                bctx.close()
            br.close()
    finally:
        srv.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)


def main():
    ap = argparse.ArgumentParser(description="Test der Spielesammlung (Paket und Browser)")
    ap.add_argument("--kacheln-https", action="store_true", help="3.69.2: Kachel-Bilder über https vom gleichen Ursprung (gebaute Datei, Browser)")
    ap.add_argument("--zip", default=sammlung())
    ap.add_argument("--alle", action="store_true", help="auch die älteren Spiele im Browser prüfen")
    ap.add_argument("--gross", action="store_true", help="«Was nun?»: Zufalls-Lauf mit 300 statt 60 Tipps je Bild ab 6")
    ap.add_argument("--nur", default="", help="nur diese Ordner (Komma-Liste)")
    ap.add_argument("--ohne", default="", help="diese Ordner auslassen (Komma-Liste) - das CI teilt den Lauf so auf zwei Jobs auf")
    ap.add_argument("--teil", default="", help="N/M: nur jedes M-te Spiel ab dem N-ten (nach --nur / --ohne; 13.12.2026: das CI teilt "
                                                "den langen Lauf ohne «Was nun?» so auf zwei Jobs auf, keiner > ~10 Min.; «A Dark Room» nur im Teil M)")
    ap.add_argument("--ohne-browser", action="store_true")
    ap.add_argument("--bilder", default="", help="Ordner für Bildschirmfotos")
    ap.add_argument("--fotaq", default="", help="Ordner des FOTAQ-Pakets (sonst MW_FOTAQ oder ~/.config/motionwatch/fotaq; fehlt es: übersprungen)")
    ap.add_argument("--nur-fotaq", action="store_true", help="nur «Flight of the Amazon Queen» prüfen")
    ap.add_argument("--fotaq-moveeye", action="store_true", help="FOTAQ in MoveEye: Laden, Prüfsumme, Platz, Spiele-Port, Kachel (gebaute Datei)")
    ap.add_argument("--datei", default="", help="mit --fotaq-moveeye: die gebaute MoveEye-Datei (sonst die neueste)")
    ap.add_argument("--fotaq-release", default="", help="mit --fotaq-moveeye: echte Assets dieses Releases (…/releases/download/<tag>) statt Test-ZIP")
    ap.add_argument("--fotaq-pins", default="", help="mit --fotaq-release: pins.txt (sonst aus dem Release)")
    a = ap.parse_args()
    teil = None
    if a.teil:
        m = re.fullmatch(r"(\d+)/(\d+)", a.teil.strip())
        if not m or not 1 <= int(m.group(1)) <= int(m.group(2)):
            sys.exit("--teil erwartet N/M mit 1 <= N <= M, z. B. 1/2")
        teil = (int(m.group(1)), int(m.group(2)))
    WN_GROSS["an"] = a.gross
    fehler, warn = [], []
    if a.kacheln_https:
        kacheln_https(a.datei or _neueste_datei(), fehler, a.ohne_browser)
        for f in fehler:
            print("FEHLER:", f)
        print("Kacheln-https-Test:", "OK" if not fehler else f"{len(fehler)} Fehler")
        sys.exit(1 if fehler else 0)
    if a.fotaq_moveeye:
        fotaq_moveeye(a.datei or _neueste_datei(), fehler, warn, a.bilder, a.fotaq_release, a.fotaq_pins)
        for w in warn:
            print("Warnung:", w)
        for f in fehler:
            print("FEHLER:", f)
        print("FOTAQ-MoveEye-Test:", "OK" if not fehler else f"{len(fehler)} Fehler")
        sys.exit(1 if fehler else 0)
    if a.nur_fotaq:
        fotaq_lauf(a.fotaq, fehler, warn, a.bilder)
        for w in warn:
            print("Warnung:", w)
        for f in fehler:
            print("FEHLER:", f)
        print("FOTAQ-Test:", "OK" if not fehler else f"{len(fehler)} Fehler")
        sys.exit(1 if fehler else 0)
    gj = paket_pruefen(a.zip, fehler, warn)
    print(f"Paket {gj.get('version')}: {len(gj['games'])} Spiele", flush=True)
    print(f"Kachel-Texte: höchstens {KACHEL_MAX} Zeichen – Paket und {kachel_texte_quelle(fehler)} Kacheln aus quelle/ und games/kacheltexte.json geprüft", flush=True)
    if os.path.isfile(os.path.join(REPO, "games", "wasnun", "kachel.json")) and not any(g.get("dir") == "wasnun" for g in gj["games"]):
        warn.append("«Was nun?» liegt in games/wasnun/, ist aber noch nicht in dieser ZIP (python3 werkzeuge/spiel_einbauen.py games/wasnun)")
    if os.path.isfile(os.path.join(REPO, "games", "verschollen", "kachel.json")) and not any(g.get("dir") == "verschollen" for g in gj["games"]):
        warn.append("«Verschollen im Bergtal» liegt in games/verschollen/, ist aber noch nicht in dieser ZIP (python3 werkzeuge/spiel_einbauen.py games/verschollen --hinter adarkroom)")
    if os.path.isfile(os.path.join(REPO, "games", "schach", "kachel.json")) and not any(g.get("dir") == "schach" for g in gj["games"]):
        warn.append("Das neue Schach liegt in games/schach/, ist aber noch nicht in dieser ZIP (python3 werkzeuge/spiel_einbauen.py games/schach --hinter adarkroom --entfernen chess)")
    if not a.ohne_browser:
        fotaq_lauf(a.fotaq, fehler, warn, a.bilder)
        try:
            from playwright.sync_api import sync_playwright
        except ImportError:
            sys.exit("Playwright fehlt (pip install playwright && python3 -m playwright install chromium)")
        tmp = tempfile.mkdtemp(prefix="mw_spiele_")
        try:
            with zipfile.ZipFile(a.zip) as z:
                z.extractall(tmp)
            s = server(tmp)
            base = f"http://127.0.0.1:{s.server_address[1]}"
            if a.bilder:
                os.makedirs(a.bilder, exist_ok=True)
            nur = {x.strip() for x in a.nur.split(",") if x.strip()}
            spiele = [g for g in gj["games"] if (g["dir"] in nur) if nur] or [g for g in gj["games"] if a.alle or "names" in g]
            ohne = {x.strip() for x in a.ohne.split(",") if x.strip()}
            spiele = [g for g in spiele if g["dir"] not in ohne]
            if teil:                                         # every game in exactly one part (index modulo M)
                alle_n = len(spiele)
                spiele = [g for i, g in enumerate(spiele) if i % teil[1] == teil[0] - 1]
                print(f"Teil {teil[0]}/{teil[1]}: {len(spiele)} von {alle_n} Spielen ({', '.join(g['dir'] for g in spiele[:4])} …)", flush=True)
            with sync_playwright() as pw:
                br = pw.chromium.launch()
                kacheln_layout(br, gj, fehler, a.bilder)
                print(f"{'Spiel':<20} {'Gruppe':<8} {'Handy: Start / Eingabe':<34} PC: Start", flush=True)
                for g in spiele:
                    zeile = {}
                    n0 = len(fehler)
                    spiel_pruefen(br, base, g, fehler, warn, a.bilder, zeile)
                    h, p = zeile.get("Handy", {}), zeile.get("PC", {})
                    print(f"{g['dir']:<20} {g.get('input', 'touch'):<8} {h.get('start', '-') + ' / ' + h.get('eingabe', '-'):<34} {p.get('start', '-')}"
                          + ("" if len(fehler) == n0 else f"   ✗ {len(fehler) - n0} Fehler"), flush=True)
                if any(g["dir"] == "kv-wobbly-truck" for g in spiele):
                    wobbly_pruefen(br, base, fehler, a.bilder)
                if any(g["dir"] == "wasnun" for g in spiele):
                    wasnun_pruefen(br, pw, base, fehler, a.bilder)
                if any(g["dir"] == "verschollen" for g in spiele):
                    verschollen_pruefen(br, pw, base, fehler, a.bilder)     # GS-1.19: eigenes Aufbau-Abenteuer, Kapitel 1
                if any(g["dir"] == "schach" for g in spiele):
                    schach_pruefen(br, pw, base, fehler, a.bilder)
                if any(g["dir"] == "spurlos" for g in spiele):
                    spurlos_pruefen(br, base, fehler, a.bilder)            # GS-1.29: mehrere Handys prüft spurlos_fern_test.py
                if any(g["dir"] == "gipfeltreffen" for g in spiele):
                    gipfeltreffen_pruefen(br, base, fehler, a.bilder)      # GS-1.26: Koop-Spiel, drei Levels, auch mit zwei Handys
                if any(g["dir"] == "adarkroom" for g in gj["games"]) and (not nur or "adarkroom" in nur) and "adarkroom" not in ohne \
                        and (not teil or teil[0] == teil[1]):
                    adarkroom_pruefen(pw, base, fehler, a.bilder)      # GS-1.17: am iPhone mit Pfeiltasten (eigener Browser: WebKit, wenn da)
                br.close()
            s.shutdown()
        finally:
            shutil.rmtree(tmp, ignore_errors=True)
    for w in warn:
        print("Warnung:", w)
    for f in fehler:
        print("FEHLER:", f)
    print("Spiele-Test:", "OK" if not fehler else f"{len(fehler)} Fehler")
    sys.exit(1 if fehler else 0)


if __name__ == "__main__":
    main()
