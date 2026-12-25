#!/usr/bin/env python3
"""Spiele der Homepage (Ordner Spiele/ auf dem Webspace) -> games/MoveEye_Spiele_Web_GS1_NN.zip

Auftrag des Besitzers (22.12.2026, 23:07–23:14): die Spiele, die wirklich im Browser laufen, liegen auf der Homepage selbst (kein
Link zum Raspberry Pi). Dieses Werkzeug baut das Paket aus der Spielesammlung (GAMES_PKG in quelle/320_spielecke.py) – die Sammlung
selbst (Spielecke in MoveEye) bleibt, wie sie ist. MoveEye (Teil 639zzzh) holt das Paket mit der eingetragenen Prüfsumme (HP_SPIELE_PKG)
und lädt die Dateien hoch wie bei Sim/.

Der Webspace macht aus jedem Punkt im Dateinamen ausser dem letzten «_»: jede Datei hier hat genau einen Punkt, die Verweise
darin sind angepasst. Jede Ersetzung muss genau so oft vorkommen wie eingetragen, sonst bricht der Bau ab (neue Fassung eines
Spiels -> Stelle prüfen).

  Spiele/index.html      die Spieleseite (vier Gruppen, 5 Sprachen, Vorschaubilder)
  Spiele/lizenzen.html   Urheber, Lizenz, Quelle, Änderungen und alle Lizenztexte
  Spiele/web.js          eigener Speicher je Spiel, Zurück-Knopf (games/web/web.js)
  Spiele/bilder/<id>.…   Vorschaubilder (games/web/bilder/ oder thumb.svg des Spiels)
  Spiele/<id>/…          die Spiele

NAME (Besitzer 25.12.2026, 01:51, Codewort: «Veröffentlichte Dateien nie überschreiben, auch keine Zusatzpakete. Neuer Inhalt bekommt
einen neuen Namen.»): das Paket trägt die Nummer der Sammlung (GAMES_PKG). Liegt unter diesem Namen auf origin/main schon ein anderer
Inhalt (z. B. nur games/web/ geändert), bekommt das neue «_2», «_3» … Ältere MoveEye holen ihr Paket mit fester Prüfsumme von main:
die alten Dateien bleiben liegen (games/MoveEye_Spiele_Web.zip = bis 5.33.0).

  python3 werkzeuge/spiele_web_paket.py              # bauen + HP_SPIELE_PKG in quelle/639zzzh_homepage.py nachführen
  python3 werkzeuge/spiele_web_paket.py --pruefen    # passt das Paket zu Sammlung, games/web/ und HP_SPIELE_PKG?
  python3 werkzeuge/spiele_web_paket.py --nach X.zip # nur eine Test-ZIP
"""
import argparse
import base64
import hashlib
import html
import io
import json
import os
import re
import subprocess
import sys
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
from spiel_einbauen import sammlung  # noqa: E402
QUELLE = sammlung()
WEB = os.path.join(REPO, "games", "web")
TEIL = os.path.join(REPO, "quelle", "639zzzh_homepage.py")
NAME_RE = re.compile(r"^(?:[A-Za-z0-9_-]{1,40}/){0,4}[A-Za-z0-9_-]{1,60}\.[a-z0-9]{1,12}$")
SPRACHEN = ("de", "en", "fr", "it", "rm")

GRUPPEN = (
    (("Abenteuer", "Adventure", "Aventure", "Avventura", "Aventura"), ("verschollen", "gipfeltreffen", "adarkroom")),
    (("Denken", "Thinking", "Réflexion", "Ragionare", "Pensar"), ("schach", "sudoku", "memory", "wasnun", "minen", "2048")),
    (("Geschick", "Skill", "Adresse", "Abilità", "Inschign"), ("kv-goofy-golf", "kv-wobbly-truck", "kv-sky-hop", "astray", "hextris", "breakout")),
    (("Tempo", "Speed", "Vitesse", "Velocità", "Tempo"), ("kv-traffic-dash", "kv-space-rocks", "schlange", "bloecke")),
)
IDS = tuple(i for _t, g in GRUPPEN for i in g)
ORDNER = {"bloecke": "tetris"}                              # Ordner in der Sammlung, wenn er anders heisst (Marke nicht zeigen)
NAMEN = {                                                    # Namen wie vom Besitzer bestätigt (sonst games.json)
    "kv-goofy-golf": ("Goofy Golf",) * 5, "kv-wobbly-truck": ("Wobbly Truck",) * 5, "kv-sky-hop": ("Sky Hop",) * 5,
    "kv-traffic-dash": ("Traffic Dash",) * 5, "kv-space-rocks": ("Space Rocks",) * 5,
    "sudoku": ("Sudoku",) * 5, "memory": ("Memory",) * 5, "2048": ("2048",) * 5, "adarkroom": ("A Dark Room",) * 5,
    "astray": ("Astray",) * 5, "hextris": ("Hextris",) * 5, "breakout": ("Breakout",) * 5,
    "minen": ("Minensuche", "Mine search", "Démineur", "Campo minato", "Tschertga da minas"),
    "schlange": ("Schlange", "Snake", "Serpent", "Serpente", "Serp"),
    "bloecke": ("Blöcke stapeln", "Stack the blocks", "Empiler les blocs", "Impila i blocchi", "Metter blocs"),
}
TX = {
    "titel": ("Spiele", "Games", "Jeux", "Giochi", "Gieus"),
    "zeile": ("Allein oder zu zweit am gleichen Gerät – direkt im Browser.", "Alone or for two on the same device – right in the browser.",
              "Seul ou à deux sur le même appareil – directement dans le navigateur.", "Da soli o in due sullo stesso dispositivo – direttamente nel browser.",
              "Sulet u en dus vid il medem apparat – directamain en il browser."),
    "zurueck": ("‹ Startseite", "‹ Start page", "‹ Page d’accueil", "‹ Pagina iniziale", "‹ Pagina d’entrada"),
    "liz": ("Lizenzen und Urheber", "Licences and authors", "Licences et auteurs", "Licenze e autori", "Licenzas ed auturs"),
    "nichts": ("Keine Werbung, keine Statistik. Spielstände bleiben in deinem Browser.", "No ads, no statistics. Saved games stay in your browser.",
               "Pas de publicité, pas de statistiques. Les parties restent dans ton navigateur.",
               "Niente pubblicità, niente statistiche. Le partite restano nel tuo browser.", "Nagina reclama, naginas statisticas. Ils gieus restan en tes browser."),
    "fluechtig": ("Auf dieser Adresse kann der Browser keine Spielstände behalten: Nach dem Schliessen beginnt ein Spiel von vorn.",
                  "At this address the browser cannot keep saved games: after closing, a game starts again.",
                  "À cette adresse, le navigateur ne peut pas garder les parties : après la fermeture, un jeu recommence.",
                  "A questo indirizzo il browser non può conservare le partite: dopo la chiusura un gioco ricomincia.",
                  "Sin questa adressa na po il browser betg tegnair ils gieus: suenter serrar cumenza in gieu da nov."),
    "liz_zurueck": ("‹ Spiele", "‹ Games", "‹ Jeux", "‹ Giochi", "‹ Gieus"),
}
MW = "https://github.com/DonElektro/MotionWatch"
KV = "© 2026 Kevlaschef, alle Rechte vorbehalten – mit Erlaubnis des Rechteinhabers im MoveEye-Projekt veröffentlicht"
# id: (Urheber, Lizenz, Quelle, Lizenzdateien im Spielordner, was für die Homepage geändert ist)
LIZENZ = {
    "verschollen": ("MoveEye (eigenes Spiel)", "MIT", MW, (), ""),
    "gipfeltreffen": ("MoveEye (eigenes Spiel)", "MIT", MW, (), "«Zwei Handys» ausgeblendet (braucht MoveEye)"),
    "adarkroom": ("Doublespeak Games (Michael Townsend und Mitwirkende)", "MPL-2.0", "https://github.com/doublespeakgames/adarkroom", ("LICENSE.txt",),
                  "Pfeiltasten am Bildschirm für Handys, Teilen / App-Laden / Dropbox / Werbe-Ereignis entfernt, Sprache nach dem Browser, Dateinamen mit einem Punkt"),
    "schach": ("MoveEye mit Chessground (Lichess), Figuren «cburnett» (Colin M. L. Burnett), chess.js (Jeff Hlywa), Stockfish.js (Nathan Rugg / Chess.com, "
               "nach Stockfish: T. Romstad, M. Costalba, J. Kiiski, G. Linscott u. a.), js-chess-engine (Josef Jadrny)",
               "GPL-3.0-or-later (als Ganzes; chess.js BSD-2-Clause, js-chess-engine MIT)", MW,
               ("lizenzen/GPL-3_0.txt", "lizenzen/chess_js-LICENSE.txt", "lizenzen/js-chess-engine-LICENSE.txt", "LIESMICH.txt"),
               "«Zwei Handys» ausgeblendet (braucht MoveEye), Rechner startet auch in einer Sandbox, Dateinamen mit einem Punkt. Quelltext von Stockfish.js "
               "19.0.1: https://github.com/nmrugg/stockfish.js/tree/v19.0.1"),
    "sudoku": ("MoveEye (eigenes Spiel)", "MIT", MW, (), ""),
    "memory": ("MoveEye (eigenes Spiel)", "MIT", MW, (), ""),
    "wasnun": ("MoveEye (eigenes Spiel)", "MIT", MW, (), ""),
    "minen": ("MoveEye (eigenes Spiel)", "MIT", MW, (), ""),
    "2048": ("Gabriele Cirulli", "MIT", "https://github.com/gabrielecirulli/2048", ("LICENSE.txt",),
             "Hinweistext unter dem Spiel, Schrift des Geräts"),
    "kv-goofy-golf": ("Kevlaschef", KV, "", (), ""),
    "kv-wobbly-truck": ("Kevlaschef", KV, "", (), "für MoveEye erweitert (Motorrad, Stunt-Piste, Welten …)"),
    "kv-sky-hop": ("Kevlaschef", KV, "", (), ""),
    "kv-traffic-dash": ("Kevlaschef", KV, "", (), ""),
    "kv-space-rocks": ("Kevlaschef", KV, "", (), ""),
    "astray": ("Rye Terrell; Three.js (mrdoob, MIT), Box2dWeb (zlib), jQuery (MIT), KeyboardJS (Robert Hurst, BSD)", "gemeinfrei (Unlicense)",
               "https://github.com/wwwtyro/Astray", ("License.txt",), "Tasten am Bildschirm, Bilder im Skript eingebettet"),
    "hextris": ("Logan Engstrom, Garrett Finucane, Noah Moroze, Michael Yang", "GPL-3.0-or-later (Schrift Exo 2, Natanael Gama: SIL OFL 1.1)",
                "https://github.com/Hextris/hextris", ("LICENSE.txt", "OFL-1_1.txt"), "Teilen-Knöpfe, App-Laden und die Punkte-Meldung an einen fremden Server entfernt"),
    "breakout": ("Jake Gordon", "MIT", "https://github.com/jakesgordon/javascript-breakout", ("LICENSE.txt",), "Tasten am Bildschirm, Töne entfernt"),
    "schlange": ("MoveEye (eigenes Spiel)", "MIT", MW, (), ""),
    "bloecke": ("Jake Gordon", "MIT", "https://github.com/jakesgordon", ("LICENSE.txt",), "neuer Name, Texte, Grösse und Tasten für Handys"),
}
MIT_EIGEN = ("MIT License\n\nCopyright (c) 2026 MoveEye\n\nPermission is hereby granted, free of charge, to any person obtaining a copy of this software and "
             "associated documentation files (the \"Software\"), to deal in the Software without restriction, including without limitation the rights to use, "
             "copy, modify, merge, publish, distribute, sublicense, and/or sell copies of the Software, and to permit persons to whom the Software is furnished "
             "to do so, subject to the following conditions:\n\nThe above copyright notice and this permission notice shall be included in all copies or "
             "substantial portions of the Software.\n\nTHE SOFTWARE IS PROVIDED \"AS IS\", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR IMPLIED, INCLUDING BUT NOT "
             "LIMITED TO THE WARRANTIES OF MERCHANTABILITY, FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE AUTHORS OR COPYRIGHT "
             "HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM, OUT OF OR IN "
             "CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE SOFTWARE.\n")

# Zurück-Knopf (web.js): "" = das Spiel hat einen eigenen Link «../»
ZURUECK = {"adarkroom": "ul", "sudoku": "leiste", "memory": "leiste", "minen": "leiste", "schlange": "leiste", "2048": "leiste", "astray": "ol",
           "hextris": "ul", "breakout": "leiste", "bloecke": "leiste"}


class Bau:
    """die Dateien eines Spiels: {Pfad im Spielordner: Bytes}"""

    def __init__(self, sid, dateien):
        self.id, self.d = sid, dateien

    def weg(self, muster, mind=1):
        t = [p for p in self.d if re.fullmatch(muster, p)]
        if len(t) < mind:
            raise SystemExit(f"{self.id}: nichts zum Weglassen gefunden: {muster}")
        for p in t:
            del self.d[p]

    def um(self, alt, neu):
        if alt not in self.d or neu in self.d:
            raise SystemExit(f"{self.id}: umbenennen geht nicht: {alt} → {neu}")
        self.d[neu] = self.d.pop(alt)

    def ers(self, datei, alt, neu, n=1):
        t = self.d[datei].decode("utf-8")
        k = t.count(alt)
        if k != n:
            raise SystemExit(f"{self.id}/{datei}: {k}-mal statt {n}-mal gefunden: {alt[:80]!r}")
        self.d[datei] = t.replace(alt, neu).encode("utf-8")

    def ers_re(self, datei, muster, neu, n=1):
        t, k = re.subn(muster, neu, self.d[datei].decode("utf-8"), flags=re.S)
        if k != n:
            raise SystemExit(f"{self.id}/{datei}: {k}-mal statt {n}-mal gefunden: {muster[:80]!r}")
        self.d[datei] = t.encode("utf-8")


def stil(b, css, vor="</head>"):
    b.ers("index.html", vor, "<style>/* MoveEye (Homepage): Handy */\n" + css + "</style>" + vor)


QUER = "@media (orientation:landscape) and (max-height:520px)"


def quer_brett(b, brett, mehr=""):
    """die kleinen eigenen Spiele am Handy quer: Brett links so hoch wie der Bildschirm, Knöpfe rechts daneben"""
    stil(b, QUER + "{main{max-width:none!important;height:auto!important;display:grid!important;grid-template-columns:calc(100svh - 24px) minmax(0,1fr);align-content:start;column-gap:16px!important;"
         "padding:12px calc(12px + env(safe-area-inset-right,0px)) 12px calc(12px + env(safe-area-inset-left,0px))!important}main>*{grid-column:2}"
         "main>%s{grid-column:1;grid-row:1/span 9;align-self:start;width:100%%}main>.top:first-child{margin-right:96px}%s}\n" % (brett, mehr))


def p_sudoku(b):
    quer_brett(b, "#g", ".pad{grid-template-columns:repeat(5,1fr)}")


def p_memory(b):
    quer_brett(b, "#g")


def p_minen(b):
    quer_brett(b, "#b")


def p_schlange(b):
    stil(b, "body{height:auto}main{height:auto}")
    quer_brett(b, "canvas")


# ---- die Spiele einzeln -----------------------------------------------------------------------------------------------------------
def p_adarkroom(b):
    b.weg(r"(browserWarning|mobileWarning)\.html|contributing\.md|package\.json|yarn\.lock|README\.md|tools/.*|img/(chrome|firefox|ie|opera|safari)\.png")
    b.weg(r"lang/.*\.(po|pot|cfg)|script/dropbox\.js|script/events/marketing\.js")
    b.um("LICENSE.md", "LICENSE.txt")
    for a, n in (("jquery.min.js", "jquery_min.js"), ("jquery.color-2.1.2.min.js", "jquery_color-2_1_2_min.js"),
                 ("jquery.event.move.js", "jquery_event_move.js"), ("jquery.event.swipe.js", "jquery_event_swipe.js")):
        b.um("lib/" + a, "lib/" + n)
        b.ers("index.html", "lib/" + a, "lib/" + n, 2 if a == "jquery.min.js" else 1)
    b.ers("index.html", '  <script src="script/events/marketing.js"></script>\n', "")
    # Handy: statt 700 nur 480 Punkte breit, die Meldungen hochkant oben statt links (sonst ist die Schrift am Handy nicht lesbar)
    b.ers("index.html", '<meta charset="UTF-8"/>', """<meta charset="UTF-8"/>
	<meta name="viewport" content="width=device-width"/>
	<script>/* MoveEye (Homepage) */
	var MW_SCHMAL = Math.min(screen.width, screen.height) < 700, MW_B = MW_SCHMAL ? 480 : 700;
	(function(){ var m = document.querySelector('meta[name=viewport]');
		function an(){ m.setAttribute('content', 'width=' + (MW_SCHMAL ? (innerWidth > innerHeight ? 760 : 500) : Math.max(940, screen.width))); }
		if(MW_SCHMAL) document.documentElement.className += ' mw-schmal';
		if(MW_SCHMAL || ('ontouchstart' in window)) { an(); addEventListener('orientationchange', function(){ setTimeout(an, 60); }); } })();
	</script>""")
    stil(b, """.mw-schmal div#wrapper,.mw-schmal div#outerSlider>div,.mw-schmal div.location{width:480px}
.mw-schmal div#wrapper{padding-bottom:110px}
.mw-schmal div#header{height:42px;padding-bottom:16px}.mw-schmal div.headerButton{font-size:16px;margin-left:7px;padding-left:7px;line-height:21px}
.mw-schmal div.button{width:92px;padding:7px 5px}
.mw-schmal div#craftBtns{left:117px}.mw-schmal div#buyBtns{left:234px}
.mw-schmal div#stores,.mw-schmal div#weapons{width:112px;padding:5px 6px;font-size:14px}.mw-schmal div#stores div.storeRow div.tooltip{width:110px}
.mw-schmal div#village{width:140px;padding:5px 6px;font-size:14px}.mw-schmal div#workers{left:138px;width:166px}
.mw-schmal div#outfitting{width:190px}.mw-schmal div#perks{width:180px}.mw-schmal #pathScroller{width:320px}.mw-schmal #pathScroller div#perks{position:relative;margin-bottom:20px}
.mw-schmal div#blueprints{width:110px;right:136px}
.mw-schmal #worldOuter{zoom:.7}.mw-schmal #spacePanel{zoom:.685;width:700px;height:1022px;top:-1022px}
.mw-schmal .eventPanel{left:50px;top:70px}.mw-schmal .eventPanel:before{left:-60px;width:520px;height:900px}
.mw-schmal .menu{right:8px;left:110px;bottom:6px;font-size:15px;background:rgba(255,255,255,.9)}.mw-schmal .menu span{margin-left:14px;line-height:28px}.mw-schmal .menu span.customSelectOptions{position:relative;width:70px;height:28px}.mw-schmal .customSelectOptions>ul{width:70px;text-align:right;max-height:24px}.mw-schmal .customSelectOptions>ul:hover{width:130px;background:#fff}
.mw-schmal a.logo{display:none}
@media (max-width:719px){.mw-schmal div#wrapper{padding:122px 0 110px}.mw-schmal div#notifications{top:8px;height:104px;width:480px}
.mw-schmal div#notifications div.notification{margin-bottom:5px}}
""")
    b.ers("script/mw_pad.js", '["div.menu", "a.logo", "#mw-back"]', '["div.menu", "a.logo", "#mw-back", "#mw-zur"]')
    for d, n in (("script/engine.js", 4), ("script/path.js", 1)):
        b.ers_re(d, r"(?<=[ *'-])700(?=\)|px)", "MW_B" if d.endswith("engine.js") else "' + MW_B + '", n)
    b.ers("index.html", "\t\t// if a language different than english requested",
          "\t\t// MoveEye (Homepage): sonst die Sprache des Browsers, sofern es sie gibt\n"
          "\t\tif(!lang){ var nl = (navigator.language || 'de').slice(0, 2).toLowerCase(); if(nl == 'rm') nl = 'de'; if(langs[nl]) lang = nl; }\n"
          "\t\t// if a language different than english requested")
    E = "script/engine.js"
    b.ers(E, "Events.Marketing", "[]", b.d[E].count(b"Events.Marketing")) if b"Events.Marketing" in b.d[E] else None
    b.ers_re(E, r"      \$\('<span>'\)\s*\.addClass\('appStore menuBtn'\).*?\.appendTo\(menu\);\n", "")
    b.ers_re(E, r"      \$\('<span>'\)\s*\.addClass\('menuBtn'\)\s*\.text\(_\('share\.'\)\).*?\.appendTo\(menu\);\n", "")
    if b"Events.Marketing" in b.d["script/events.js"]:
        b.ers_re("script/events.js", r",?\s*Events\.Marketing\b", "", b.d["script/events.js"].count(b"Events.Marketing"))
    # ohne Ton weiter, wenn der Webspace das Laden per fetch() sperrt (Sandbox ohne CORS)
    b.ers("script/audio.js", "return fetch(request).then(function (response) {\n                return response.arrayBuffer();\n            })",
          "return fetch(request).then(function (response) {\n                return response.ok ? response.arrayBuffer() : new ArrayBuffer(0);\n"
          "            }, function () { return new ArrayBuffer(0); })")
    b.ers("script/audio.js", "                    console.error('cannot load audio from ' + src);\n", "")


def p_schach(b):
    b.um("lizenzen/GPL-3.0.txt", "lizenzen/GPL-3_0.txt")
    b.um("lizenzen/chess.js-LICENSE.txt", "lizenzen/chess_js-LICENSE.txt")
    for x in ("base", "brown", "cburnett"):
        b.um(f"lib/chessground.{x}.css", f"lib/chessground_{x}.css")
        b.ers("index.html", f"lib/chessground.{x}.css", f"lib/chessground_{x}.css", b.d["index.html"].count(f"lib/chessground.{x}.css".encode()))
    b.ers("index.html", '<button type="button" data-w="fern">Zwei Handys<small>je eines</small></button>', "")
    b.ers("schach.js", 'e.gegner === "motor" || e.gegner === "mensch" || e.gegner === "fern") einst', 'e.gegner === "motor" || e.gegner === "mensch") einst')
    b.ers("schach.js", 'var fCode = (URLP.get("fern") || "")', 'var fCode = ("")')
    b.ers("motor.js", "    try { return new Worker(datei); } catch (e) { return null; }",
          """    try { return new Worker(datei); } catch (e) { /* Herkunft «null» (Sandbox des Webspace): der Browser sperrt Worker aus einer Datei */ }
    try {                                                    // MoveEye (Homepage): dieselbe Datei über einen Blob laden
      var url = new URL(datei, location.href).href, basis = url.slice(0, url.lastIndexOf("/") + 1);
      var t = "var _i=importScripts;self.importScripts=function(u){_i(new URL(u," + JSON.stringify(basis) + ").href)};_i(" + JSON.stringify(url) + ");";
      return new Worker(URL.createObjectURL(new Blob([t], { type: "text/javascript" })) + (/stockfish/.test(datei) ? "#" + encodeURIComponent(url.replace(/\\.js$/, ".wasm")) : ""));
    } catch (e) { return null; }""")
    # Sandbox ohne CORS: die .wasm-Datei ist gesperrt -> gleich den Ersatz-Motor nehmen statt zu warten
    b.ers("motor.js", '(M._nurJs || !wasmDa ? Promise.resolve(null) : starte("lib/stockfish-19-lite-single.js", START_FRIST))',
          '(M._nurJs || !wasmDa ? Promise.resolve(null) : (String(self.origin) !== "null" ? Promise.resolve(true)\n'
          '      : fetch("lib/stockfish-19-lite-single.wasm", { method: "HEAD" }).then(function (r) { return r.ok; }, function () { return false; }))\n'
          '      .then(function (geht) { return geht ? starte("lib/stockfish-19-lite-single.js", START_FRIST) : null; }))')


def p_gipfeltreffen(b):
    b.ers_re("index.html", r'   <button class="modus" data-m="fern".*?</button>\n', "")
    b.ers_re("index.html", r'\{ const m = location\.search\.match\(/\[\?&\]fern=.*?\n', "\n")
    b.ers("index.html", "@media (min-width:640px){.modi{grid-template-columns:repeat(3,1fr)}}", "@media (min-width:640px){.modi{grid-template-columns:repeat(2,1fr)}}")
    b.ers_re("index.html", r'<meta name="claude:search"[^>]*>\n', "")


def p_2048(b):
    b.weg(r"style/fonts/.*|meta/apple-touch-startup.*|README\.md|(CONTRIBUTING|contributing)\.md|Rakefile|style/.*\.scss|\..*|.*/\..*")
    b.ers_re("index.html", r'  <link rel="apple-touch-startup-image".*?-->\n', "", 2)
    b.ers_re("style/main.css", r'@import url\([^)]*clear-sans\.css\);', "")   # ohne die Schrift Clear Sans: Schrift des Geräts
    b.ers("index.html", "Use your <strong>arrow keys</strong> to move the tiles.", "<strong>Swipe</strong> over the board (or use the arrow keys) to move the tiles.")
    b.ers("style/main.css", "@media screen and (max-width: 520px) {", "@media screen and (max-width: 520px), screen and (max-height: 520px) {", 7)
    stil(b, "@media (max-width:520px){#mw-leiste{margin:0 -20px}body{margin:0 0 30px}.container{padding-top:16px;zoom:1.2}.above-game{margin-bottom:8px}}" + QUER + "{body{margin:0}"
         ".container{width:620px;padding-top:26px;display:grid;grid-template-columns:280px 1fr;column-gap:30px;align-items:start;align-content:start;zoom:1.12}.container>*{grid-column:2;margin-top:0!important}"
         ".container>.game-container{grid-column:1;grid-row:1/span 6}.container>hr{display:none}.heading{margin-right:20px}.title{font-size:27px}}")
    b.ers_re("index.html", r'    <hr>\s*<p>\s*<strong class="important">Note:</strong>.*?</p>\s*<hr>', "    <hr>")


def p_astray(b):
    b.weg(r"README\.md")
    b.um("License.md", "License.txt")
    b.um("Box2dWeb.min.js", "Box2dWeb_min.js")
    b.ers("index.html", "Box2dWeb.min.js", "Box2dWeb_min.js")
    from PIL import Image
    for n in ("ball", "concrete", "brick"):                 # als data:-Bild: WebGL darf es auch in der Sandbox benutzen
        im = Image.open(io.BytesIO(b.d.pop(n + ".png"))).convert("RGB")
        o = io.BytesIO()
        im.save(o, "JPEG", quality=85)
        b.ers("index.html", "'" + n + ".png'", "'data:image/jpeg;base64," + base64.b64encode(o.getvalue()).decode() + "'")
    b.ers_re("index.html", r"        Hold down the 'I' key for instructions\.", "        ")
    b.ers("index.html", "            function onResize() {\n", "            function onResize() {\n                if (!camera) return;\n")
    stil(b, "#level{left:auto!important;right:0;padding:calc(12px + env(safe-area-inset-top,0px)) 16px 0 0!important;font-size:18px}body{overflow:hidden}canvas{display:block}")


def p_hextris(b):
    b.weg(r"README\.md|images/(android\.png|appstore\.svg|btn_(facebook|twitter|share)\.svg|(facebook|twitter)-opengraph\.png)|a\.js|images/icons/.*|manifest\.webmanifest")
    b.weg(r"style/fonts/(Lovelo\.otf|roboto\.woff|QuattrocentoSans-Regular\.ttf)")     # unbenutzt («Lovelo»: alle Rechte vorbehalten)
    with open(os.path.join(HIER, "fertigspiele", "hexgl", "OFL-1.1.txt"), "rb") as f:
        t = f.read().decode("utf-8")
    b.d["OFL-1_1.txt"] = ("Copyright (c) 2013, Natanael Gama (www.ndiscovered.com), with Reserved Font Name Exo.\n\n" + t[t.index("This Font Software is licensed"):]).encode("utf-8")
    b.weg(r"style/fa/.*|style/rrssb\.css")
    b.um("LICENSE.md", "LICENSE.txt")
    for n in ("keypress", "sweet-alert", "hammer", "jsonfn"):
        b.um(f"vendor/{n}.min.js", f"vendor/{n}_min.js")
        b.ers("index.html", f"vendor/{n}.min.js", f"vendor/{n}_min.js")
    b.um("vendor/js.cookie.js", "vendor/js_cookie.js")
    b.ers("index.html", "vendor/js.cookie.js", "vendor/js_cookie.js")
    h = b.d["index.html"].decode("utf-8")
    h = re.sub(r'\t\t<meta (?:property="(?:og|twitter)[^>]*|name="(?:description|apple-itunes-app)"[^>]*)>\n', "", h)
    h = re.sub(r'\t\t<link rel="(?:manifest|apple-touch-icon)"[^>]*>\n', "", h)
    h = re.sub(r'\t\t<link rel="stylesheet" href="style/(?:fa/css/font-awesome\.min|rrssb)\.css"/?>\n', "", h)
    b.d["index.html"] = h.encode("utf-8")
    b.ers_re("index.html", r"\t<style>/\* Motion Watch: no share.*?</style>\n", "")


def p_breakout(b):
    b.weg(r"README\.md")
    b.um("LICENSE", "LICENSE.txt")
    b.ers("index.html", '<meta name="viewport" content="width=device-width", initial-scale=1.0, user-scalable="no"/>',
          '<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover"/>')
    stil(b, "html,body{height:100%}body{overflow:hidden;overscroll-behavior:none}#breakout,#canvas{width:min(100vw,calc(100svh - 150px),800px);height:min(100vw,calc(100svh - 150px),800px)}"
         "#breakout{margin:0 auto;border:0}#instructions{position:absolute;top:58%;left:50%;transform:translateX(-50%);margin:0;width:auto;font-size:13px;pointer-events:none}"
         "#controls{display:none}#levels{top:calc(100% + 8px);left:50%;transform:translateX(-50%);display:flex;align-items:center;gap:10px;color:#222;white-space:nowrap}"
         "#levels #label{padding:0;order:2}#levels #level{order:3;padding:0}#levels #next,#levels #prev{position:static;width:22px;height:22px;padding:11px;background:rgba(255,255,255,.75);border-radius:12px;margin:0}"
         "#levels #prev{order:1}#levels #next{order:4}\n" + QUER + "{#breakout,#canvas{width:100svh;height:100svh}#levels{top:70px;left:calc(100% + 14px);transform:none}}")


def p_bloecke(b):
    b.weg(r"README\.md")
    b.um("LICENSE", "LICENSE.txt")
    t = b.d["index.html"].decode("utf-8")
    t = t.replace("<title>Javascript Tetris</title>", '<meta charset="utf-8">\n  <title>Blöcke stapeln</title>').replace("#tetris", "#stapel").replace('id="tetris"', 'id="stapel"')
    for alt, neu in (("Press Space to Play.", "Antippen zum Spielen"), ("<p>score <span", '<p><b data-w="p">Punkte</b><br><span'), ("<p>rows <span", '<p><b data-w="r">Reihen</b><br><span'),
                     ("        uctx.translate(0.5, 0.5);\n", "        uctx.scale(ucanvas.width / (nu*dx), ucanvas.height / (nu*dy));   // MoveEye: Vorschau in jeder Grösse\n"),
                     ("      get('menu').appendChild(stats.domElement);\n", ""),
                     ("      window.addEventListener('resize', resize, false);\n", "      window.addEventListener('resize', resize, false);\n"
                      "      canvas.addEventListener('click', function() { if (!playing) play(); }, false);\n")):
        if t.count(alt) != 1:
            raise SystemExit("bloecke: " + alt)
        t = t.replace(alt, neu)
    t = re.sub(r"    @media screen and \(min-width: .*?\n(?=  </style>)", "", t, flags=re.S)
    t = t.replace("  </style>", """    /* MoveEye (Homepage): so gross wie der Bildschirm, Tasten unten (hoch) oder links und rechts (quer) */
    html, body { margin: 0; height: 100%; background: #111418; overflow: hidden; touch-action: manipulation; -webkit-user-select: none; user-select: none; }
    #stapel { --w: min(calc(100vw - 122px), calc((100svh - 160px) / 2)); display: flex; justify-content: center; gap: 12px; margin: 6px auto 0; padding: 0; border: 0; border-radius: 0; background: none; color: #e8eaed; font-size: 15px; }
    #canvas { width: var(--w); height: calc(2 * var(--w)); box-shadow: none; border: 2px solid #4a5563; box-sizing: border-box; order: 0; }
    #menu { width: 92px; order: 1; } #menu p { margin: 0 0 12px; } #menu p a { display: block; padding: 10px 4px; border-radius: 10px; background: #e8a54b; color: #15181c; font-weight: 700; }
    #upcoming { width: 80px; height: 80px; border-radius: 6px; } #score, #rows { color: #e8eaed; font-size: 19px; } #menu b { color: #9aa3ad; font-weight: 400; font-size: 13px; }
    @media (orientation: landscape) and (max-height: 520px) { #stapel { --w: calc((100svh - 12px) / 2); } }
  </style>""", 1)
    t = t.replace("</body>", """<script>/* MoveEye (Homepage) */
(function () { var T = {en: ["Tap to play", "Score", "Rows"], fr: ["Toucher pour jouer", "Points", "Lignes"], it: ["Tocca per giocare", "Punti", "Righe"], rm: ["Tutgar per giugar", "Puncts", "Retschas"]}[(navigator.language || "de").slice(0, 2)];
  if (!T) return; document.querySelector("#start a").textContent = T[0]; document.querySelector("[data-w=p]").textContent = T[1]; document.querySelector("[data-w=r]").textContent = T[2]; })();
</script></body>""", 1)
    t = t.replace("tetris court", "court").replace("tetris block", "block").replace("tetris pieces", "pieces")
    b.d["index.html"] = t.encode("utf-8")


def p_kv(b):
    stil(b, "a.back{display:inline-flex;align-items:center;min-width:44px;min-height:40px}")


PATCH = {**{g: p_kv for g in IDS if g.startswith("kv-")}, "sudoku": p_sudoku, "memory": p_memory, "minen": p_minen, "schlange": p_schlange, "adarkroom": p_adarkroom, "schach": p_schach, "gipfeltreffen": p_gipfeltreffen, "2048": p_2048, "astray": p_astray, "hextris": p_hextris,
         "breakout": p_breakout, "bloecke": p_bloecke}


# ---- die Seiten -------------------------------------------------------------------------------------------------------------------
CSS = """:root{--bg:#111418;--fg:#e8eaed;--card:#1d2229;--line:#2c333c;--mut:#9aa3ad;--acc:#e8a54b}
*{box-sizing:border-box}html{-webkit-text-size-adjust:100%}
body{margin:0;font:17px/1.35 system-ui,sans-serif;background:var(--bg);color:var(--fg)}
.w{max-width:1100px;margin:0 auto;padding:calc(12px + env(safe-area-inset-top,0px)) calc(16px + env(safe-area-inset-right,0px)) calc(28px + env(safe-area-inset-bottom,0px)) calc(16px + env(safe-area-inset-left,0px))}
.zur{display:inline-flex;align-items:center;min-height:44px;padding:0 16px;border-radius:999px;background:var(--card);border:1px solid var(--line);color:var(--fg);text-decoration:none;font-size:15px;font-weight:600}
.zur:hover{border-color:#4a5563}a:focus-visible,summary:focus-visible{outline:none;box-shadow:0 0 0 3px var(--acc)}
h1{margin:14px 0 2px;font-size:32px}h2{margin:26px 0 10px;font-size:20px;color:var(--acc)}
p{margin:0;color:var(--mut);font-size:15px}
"""
CSS_IX = """.g{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
@media (min-width:640px){.g{grid-template-columns:repeat(3,minmax(0,1fr));gap:14px}}@media (min-width:1000px){.g{grid-template-columns:repeat(4,minmax(0,1fr))}}
.k{display:flex;flex-direction:column;min-width:0;border-radius:14px;overflow:hidden;background:var(--card);border:1px solid var(--line);color:var(--fg);text-decoration:none}
.k:hover{border-color:#4a5563}.k img{display:block;width:100%;height:auto;aspect-ratio:7/4;object-fit:cover;background:#0b0e12}
.k .t{padding:9px 11px 12px}.k b{display:block;font-size:16px;line-height:1.25;overflow-wrap:break-word;hyphens:auto}.k small{display:block;margin-top:3px;color:var(--mut);font-size:13.5px;line-height:1.3}
.f{margin-top:28px;padding-top:14px;border-top:1px solid var(--line)}.f a{display:inline-flex;align-items:center;min-height:44px;color:var(--acc)}
"""
JS_SPR = """(function(){var T=%s,l=(navigator.language||"de").slice(0,2).toLowerCase(),t=T[l];
if(t){document.documentElement.lang=l;document.querySelectorAll("[data-t]").forEach(function(e){var v=t[e.getAttribute("data-t")];if(v)e.textContent=v});document.title=t.titel+" · MoveEye"}
%s})();"""
JS_FL = 'var ok=0;try{localStorage.getItem("mw");ok=1}catch(e){}if(!ok){document.getElementById("n1").hidden=true;document.getElementById("n2").hidden=false}'


def seite(titel, css, body, js=""):
    return ('<!doctype html>\n<html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">'
            '<meta name="theme-color" content="#111418"><meta name="color-scheme" content="dark"><title>%s · MoveEye</title>\n<style>%s</style></head><body><div class="w">\n%s\n</div>%s</body></html>\n'
            % (html.escape(titel), css, body, "<script>" + js + "</script>" if js else "")).encode("utf-8")


def index_html(info, bilder):
    e = html.escape
    T = {L: {k: v[i] for k, v in TX.items() if k != "liz_zurueck"} for i, L in enumerate(SPRACHEN) if i}
    o = ['<a class="zur" href="../" data-t="zurueck">%s</a><h1 data-t="titel">%s</h1><p data-t="zeile">%s</p>' % tuple(e(TX[k][0]) for k in ("zurueck", "titel", "zeile"))]
    for n, (tit, ids) in enumerate(GRUPPEN):
        o.append('<h2 data-t="g%d">%s</h2><div class="g">' % (n, e(tit[0])))
        for i, L in enumerate(SPRACHEN):
            if i:
                T[L]["g%d" % n] = tit[i]
        for g in ids:
            nm, ds = info[g]
            o.append('<a class="k" href="%s/"><img src="bilder/%s" alt="" width="320" height="183" loading="lazy" decoding="async"><span class="t"><b data-t="n.%s">%s</b>'
                     '<small data-t="d.%s">%s</small></span></a>' % (g, bilder[g], g, e(nm[0]), g, e(ds[0])))
            for i, L in enumerate(SPRACHEN):
                if i:
                    T[L]["n." + g], T[L]["d." + g] = nm[i], ds[i]
        o.append("</div>")
    o.append('<div class="f"><p id="n1" data-t="nichts">%s</p><p id="n2" data-t="fluechtig" hidden>%s</p><a href="lizenzen.html" data-t="liz">%s</a></div>'
             % tuple(e(TX[k][0]) for k in ("nichts", "fluechtig", "liz")))
    return seite("Spiele", CSS + CSS_IX, "\n".join(o), JS_SPR % (json.dumps(T, ensure_ascii=False, sort_keys=True).replace("</", "<\\/"), JS_FL))


def lizenzen_html(info, alle):
    e = html.escape
    T = {L: {"liz_zurueck": TX["liz_zurueck"][i], "liz": TX["liz"][i], "titel": TX["liz"][i]} for i, L in enumerate(SPRACHEN) if i}
    o = ['<a class="zur" href="./" data-t="liz_zurueck">‹ Spiele</a><h1 data-t="liz">%s</h1><p>Alle Spiele sind für diese Seite angepasst (22.12.2026); was geändert ist, steht bei jedem Spiel. Die Quelltexte der freien Spiele stehen unter «Quelle», '
         'die Anpassungen im MoveEye-Projekt (%s, werkzeuge/spiele_web_paket.py).</p>' % (e(TX["liz"][0]), MW)]
    for g in IDS:
        wer, liz, qu, dateien, neu = LIZENZ[g]
        o.append('<section><h2>%s</h2><p>%s<br>Lizenz: %s%s%s</p>' % (e(info[g][0][0]), e(wer), e(liz), "<br>Quelle: " + e(qu) if qu else "", "<br>Geändert: " + e(neu) if neu else ""))
        for d in dateien:
            o.append("<details><summary>%s</summary><pre>%s</pre></details>" % (e(d.rsplit("/", 1)[-1]), e(alle[g + "/" + d].decode("utf-8", "replace"))))
        o.append("</section>")
    o.append("<section><h2>MIT-Lizenz der eigenen Spiele</h2><details><summary>MIT License</summary><pre>%s</pre></details></section>" % e(MIT_EIGEN))
    css = CSS + ("section{border-top:1px solid var(--line);margin-top:16px}section h2{margin:14px 0 4px}p{overflow-wrap:anywhere}summary{min-height:44px;display:flex;align-items:center;cursor:pointer;color:var(--acc);font-size:15px}"
                 "pre{white-space:pre-wrap;overflow-wrap:anywhere;background:var(--card);border-radius:12px;padding:12px;font-size:12.5px;line-height:1.4}")
    return seite("Lizenzen", css, "\n".join(o), JS_SPR % (json.dumps(T, ensure_ascii=False, sort_keys=True), ""))


def bauen():
    """-> {Pfad unter Spiele/: Bytes}"""
    with open(os.path.join(WEB, "web.js"), "rb") as f:
        webjs = f.read()
    v = hashlib.sha256(webjs).hexdigest()[:10]
    out, info, bilder = {"web.js": webjs}, {}, {}
    with zipfile.ZipFile(QUELLE) as z:
        meta = {g["dir"]: g for g in json.loads(z.read("games.json"))["games"]}
        namen = [n for n in z.namelist() if not n.endswith("/")]
        for g in IDS:
            src = ORDNER.get(g, g)
            m = meta[src]
            info[g] = (NAMEN.get(g) or tuple(m["names"][L] for L in SPRACHEN), tuple(m["descs"][L] for L in SPRACHEN))
            b = Bau(g, {n[len(src) + 1:]: z.read(n) for n in namen if n.startswith(src + "/")})
            if g in PATCH:
                PATCH[g](b)
            tag = '<script src="../web.js?v=%s" data-spiel="%s"%s></script>' % (v, g, ' data-zurueck="%s"' % ZURUECK[g] if g in ZURUECK else "")
            b.ers_re("index.html", r"<head>", "<head>" + tag)
            if g not in ZURUECK and b'href="../"' not in b.d["index.html"]:
                raise SystemExit(g + ": kein Weg zurück zur Spieleseite")
            if "thumb.svg" in b.d:
                bilder[g] = g + ".svg"
                out["bilder/" + bilder[g]] = b.d.pop("thumb.svg")
            else:
                bilder[g] = g + ".webp"
                with open(os.path.join(WEB, "bilder", bilder[g]), "rb") as f:
                    out["bilder/" + bilder[g]] = f.read()
            out.update({g + "/" + p: d for p, d in b.d.items()})
    out["index.html"] = index_html(info, bilder)
    out["lizenzen.html"] = lizenzen_html(info, out)
    return out


def fehler(d):
    """Regeln des Pakets -> [Text]"""
    f = [f"Name nicht erlaubt (genau ein Punkt, nur A–Z a–z 0–9 _ -): {p}" for p in d if not NAME_RE.match(p)]
    klein = {}
    for p in d:
        if klein.setdefault(p.lower(), p) != p:
            f.append(f"nur Gross / Klein verschieden: {p}")
    if sum(map(len, d.values())) > 60 * 1024 * 1024:
        f.append("zu gross")
    for p, b in d.items():
        if re.search(rb"tetris", b, re.I) and p.rsplit(".", 1)[-1] in ("html", "js", "css", "txt", "json", "svg", "webmanifest") or "tetris" in p.lower():
            f.append(f"Marke «Tetris» genannt: {p}")
    for g in IDS:
        for x in LIZENZ[g][3]:
            if g + "/" + x not in d:
                f.append(f"Lizenzdatei fehlt: {g}/{x}")
    return f


def packen(d):
    o = io.BytesIO()
    with zipfile.ZipFile(o, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        for p in sorted(d):
            i = zipfile.ZipInfo(p, (2026, 12, 22, 0, 0, 0))
            i.compress_type, i.external_attr = zipfile.ZIP_DEFLATED, 0o644 << 16
            z.writestr(i, d[p])
    return o.getvalue()


def name_frei(roh):
    """games/MoveEye_Spiele_Web_<Sammlung>.zip, or with _2, _3 …: never a name that origin/main has with another content"""
    def git(*a, **k):
        return subprocess.run(["git", "-C", REPO, *a], capture_output=True, **k)
    if git("rev-parse", "-q", "--verify", "origin/main^{commit}").returncode:
        raise SystemExit("origin/main fehlt: nicht prüfbar, ob der Name schon veröffentlicht ist (git fetch origin main). Nichts geschrieben.")
    r = git("hash-object", "--stdin", input=roh)
    if r.returncode:
        raise SystemExit("git hash-object ging nicht. Nichts geschrieben.")
    neu = r.stdout.strip()
    stamm = os.path.basename(QUELLE)[:-4].replace("Spiele_", "Spiele_Web_", 1)
    for n in range(1, 100):
        rel = "games/%s%s.zip" % (stamm, "_%d" % n if n > 1 else "")
        r = git("rev-parse", "-q", "--verify", "origin/main:" + rel)
        if r.returncode or r.stdout.strip() == neu:
            return rel
    raise SystemExit("kein freier Name für das Paket")


PIN_RE = re.compile(r'HP_SPIELE_PKG = \{"file": "([^"]+)", "size": (\d+), "sha256": "([0-9a-f]*)"\}')


def eingetragen():
    """the package that HP_SPIELE_PKG names (full path)"""
    with open(TEIL, encoding="utf-8") as fh:
        m = PIN_RE.search(fh.read())
    if not m:
        raise SystemExit("HP_SPIELE_PKG in quelle/639zzzh_homepage.py nicht gefunden")
    return os.path.join(REPO, *m.group(1).split("/"))


ZIEL = eingetragen()


def main():
    ap = argparse.ArgumentParser(description="Paket der Spiele für die Homepage")
    ap.add_argument("--nach", default="")
    ap.add_argument("--pruefen", action="store_true")
    a = ap.parse_args()
    d = bauen()
    f = fehler(d)
    if a.pruefen:
        with open(ZIEL, "rb") as fh:
            roh = fh.read()
        with zipfile.ZipFile(io.BytesIO(roh)) as z:
            ist = {n: z.read(n) for n in z.namelist()}
        for p in sorted(set(ist) | set(d)):                  # JPEG-Bytes hängen von der Pillow-Fassung ab: die eingebetteten Bilder zählen nicht
            x, y = (re.sub(rb"data:image/jpeg;base64,[A-Za-z0-9+/=]+", b"", q.get(p, b"-")) for q in (ist, d))
            if x != y:
                f.append(f"Paket veraltet (neu bauen): {p}")
        with open(TEIL, encoding="utf-8") as fh:
            m = PIN_RE.search(fh.read())
        if not m or (int(m.group(2)), m.group(3)) != (len(roh), hashlib.sha256(roh).hexdigest()):
            f.append("HP_SPIELE_PKG passt nicht zum Paket")
        if not os.path.basename(ZIEL).startswith(os.path.basename(QUELLE)[:-4].replace("Spiele_", "Spiele_Web_", 1)):
            f.append("Name des Pakets passt nicht zur Sammlung %s (neu bauen): %s" % (os.path.basename(QUELLE), os.path.basename(ZIEL)))
    if f:
        print("\n".join("FEHLER " + x for x in f[:40]))
        return 1
    gr = {}
    for p, b in d.items():
        gr[p.split("/")[0] if "/" in p else "(Seite)"] = gr.get(p.split("/")[0] if "/" in p else "(Seite)", 0) + len(b)
    print("%d Dateien, %.1f MB · " % (len(d), sum(gr.values()) / 1048576) + " · ".join("%s %.0f KB" % (k, v / 1024) for k, v in sorted(gr.items())))
    if a.pruefen:
        print("Spiele-Paket in Ordnung")
        return 0
    roh = packen(d)
    rel = "" if a.nach else name_frei(roh)
    ziel = a.nach or os.path.join(REPO, *rel.split("/"))
    with open(ziel, "wb") as fh:
        fh.write(roh)
    if not a.nach:
        with open(TEIL, encoding="utf-8", newline="") as fh:
            t = fh.read()
        n, k = PIN_RE.subn('HP_SPIELE_PKG = {"file": "%s", "size": %d, "sha256": "%s"}' % (rel, len(roh), hashlib.sha256(roh).hexdigest()), t)
        if k != 1:
            raise SystemExit("HP_SPIELE_PKG in quelle/639zzzh_homepage.py nicht gefunden")
        with open(TEIL, "w", encoding="utf-8", newline="") as fh:
            fh.write(n)
    print("geschrieben: %s (%.1f MB)" % (ziel, len(roh) / 1048576))
    return 0


if __name__ == "__main__":
    sys.exit(main())
