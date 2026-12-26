#!/usr/bin/env python3
"""Die Linien-Symbole des Kopfs (Teil 639zzzc, MWI) für das Pi-Fenster: Tk kann kein SVG zeichnen - darum Alpha-Masken
20 × 20 (Chromium zeichnet das SVG, PIL liest den Alpha-Kanal), zlib + base64, geschrieben nach
quelle/639zzzd_daten_symbole_tk.py (MWI_TK). Zur Laufzeit färbt tk_icon() (639zzzc) die Maske in der Farbe des Themas.

Dazu KA_TK: die Linien-Symbole der Felder von «Mehr» im Stil «Kacheln» (26 × 26, Strich 1.7), Formen aus KA_IC_JS der Webseite
(Teil 639zzzzzzzzzzzzzv) und zwei eigene (KA_EIGEN). Fehlt KA_IC_JS in quelle/ (Zweig ohne die Web-Kacheln), bleibt KA_TK, wie es ist.

  python3 werkzeuge/symbole_tk.py --letzte-nacht   # nur LN_TK («Letzte Nacht», Formen aus LN_PAGE)
  python3 werkzeuge/symbole_tk.py [--web DATEI]   # nach einer Änderung an MWI / KA_IC_JS, dann bauen (--web: anderer Ort von 639zzzzzzzzzzzzzv)
"""
import ast
import base64
import io
import json
import os
import re
import sys
import zlib

HIER = os.path.dirname(os.path.abspath(__file__))
QUELLE = os.path.join(os.path.dirname(HIER), "quelle")
N = 20
KA_N = 26
# Name im Fenster -> Schlüssel in KA_IC_JS der Webseite (dasselbe Symbol wie dort)
KA_NAMEN = {"rucksack": "🎒", "wetter": "⛅", "chat": "k:chat", "radio": "📻", "bauen": "🛠", "morse": "📡", "video": "🎬", "folge": "k:folge", "lupe": "🔍",
            "kamera": "📷", "blinki": "k:blinki", "buch": "📖", "regler": "🎛", "welt": "🌐", "roboter": "🤖", "blatt": "📄", "ton": "🔊", "stern": "⭐",
            "wuerfel": "🎲", "kasten": "🧰", "post": "k:post", "info": "ℹ", "kompass": "🧭", "frage": "❓", "spiel": "🎮", "schluessel": "🔧"}
KA_EIGEN = {"kosten": '<ellipse cx="12" cy="6.5" rx="7" ry="3"/><path d="M5 6.5v5.5c0 1.700 3.1 3 7 3s7-1.300 7-3V6.500M5 12v5.500c0 1.700 3.1 3 7 3s7-1.300 7-3V12"/>',
            "felder": '<path d="M4 4h6.500v6.500H4zM13.500 4H20v6.500h-6.500zM4 13.500h6.500V20H4zM13.500 13.500H20V20h-6.500z"/>'}


def mwi():
    src = open(os.path.join(QUELLE, "639zzzc_klar_kopf.py"), encoding="utf-8").read()
    for node in ast.parse(src).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "MWI":
            return ast.literal_eval(node.value)
    raise SystemExit("MWI nicht gefunden")


def ka_formen(datei):
    """{Name: SVG-Inhalt} aus KA_IC_JS + KA_EIGEN; None = die Web-Kacheln sind in dieser Quelle noch nicht da"""
    m = re.search(r'^KA_IC_JS = r"""(.*?)"""', open(datei, encoding="utf-8").read(), re.S | re.M)
    if not m:
        return None
    web = json.loads(m.group(1))
    return dict({n: web[k] for n, k in KA_NAMEN.items()}, **KA_EIGEN)


def ka_alt():
    """KA_TK, wie es jetzt in 639zzzd steht"""
    for node in ast.parse(open(os.path.join(QUELLE, "639zzzd_daten_symbole_tk.py"), encoding="utf-8").read()).body:
        if isinstance(node, ast.Assign) and getattr(node.targets[0], "id", "") == "KA_TK":
            return ast.literal_eval(node.value)
    raise SystemExit("KA_IC_JS fehlt in quelle/ und KA_TK ist noch leer: --web DATEI angeben")


def letzte_nacht():
    """«Letzte Nacht» im Fenster: dieselben Formen wie die Seite (IC in LN_PAGE) -> LN_TK in 639zzzzzzzzzzzzzzxb (nur dieser Block wird ersetzt)"""
    from PIL import Image
    from playwright.sync_api import sync_playwright
    web = open(os.path.join(QUELLE, "639zzzzzzzzzzzzzzxa_letzte_nacht_seite.py"), encoding="utf-8").read()
    formen = dict(re.findall(r'(\w+): "(M[^"]+)"', re.search(r"var IC = \{(.*?)\};", web, re.S).group(1)), x="M6 6l12 12M18 6L6 18")
    zeilen = []
    with sync_playwright() as pw:
        br = pw.chromium.launch(); pg = br.new_page(viewport={"width": KA_N, "height": KA_N}, device_scale_factor=1)
        for k, d in formen.items():
            pg.set_content('<html><body style="margin:0;background:transparent"><svg width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="#000" stroke-width="1.8" '
                           'stroke-linecap="round" stroke-linejoin="round"><path d="%s"/></svg></body></html>' % (KA_N, KA_N, d))
            im = Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert("RGBA")
            zeilen.append('    "ln_%s": "%s",\n' % (k, base64.b64encode(zlib.compress(im.getchannel("A").tobytes(), 9)).decode()))
        br.close()
    ziel = os.path.join(QUELLE, "639zzzzzzzzzzzzzzxb_letzte_nacht_fenster.py"); t = open(ziel, encoding="utf-8").read()
    t = re.sub(r"(?s)(\nLN_TK = \{\n).*?\n?\}\n", lambda m: m.group(1) + "".join(zeilen) + "}\n", t, count=1)
    open(ziel, "w", encoding="utf-8").write(t); print("%d Symbole -> %s" % (len(zeilen), os.path.basename(ziel)))


def main():
    if "--letzte-nacht" in sys.argv:
        return letzte_nacht()
    from PIL import Image
    from playwright.sync_api import sync_playwright
    web = sys.argv[sys.argv.index("--web") + 1] if "--web" in sys.argv else os.path.join(QUELLE, "639zzzzzzzzzzzzzv_stil_apple.py")
    icons, out = mwi(), {}
    formen = ka_formen(web)
    ka = {} if formen else ka_alt()
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        for ziel, was, n, strich in ((out, icons, N, "1.9"), (ka, formen or {}, KA_N, "1.7")):
            pg = br.new_page(viewport={"width": n, "height": n}, device_scale_factor=1)
            for k, body in was.items():
                pg.set_content('<html><body style="margin:0;background:transparent"><svg width="%d" height="%d" viewBox="0 0 24 24" fill="none" stroke="#000" '
                               'stroke-width="%s" stroke-linecap="round" stroke-linejoin="round">%s</svg></body></html>' % (n, n, strich, body))
                im = Image.open(io.BytesIO(pg.screenshot(omit_background=True))).convert("RGBA")
                ziel[k] = base64.b64encode(zlib.compress(im.getchannel("A").tobytes(), 9)).decode()
        br.close()
    lines = ['#@ MoveEye – Teil 639zzzd: Daten – die Linien-Symbole des Kopfs für das Pi-Fenster (Alpha-Masken 20 × 20, erzeugt mit '
             'werkzeuge/symbole_tk.py aus MWI in 639zzzc). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.',
             "#@ Thema: fenster, programm, web", "#@ Einstieg: MWI_TK (aus MWI in 639zzzc), KA_TK (aus KA_IC_JS in 639zzzzzzzzzzzzzv) - beide erzeugt mit werkzeuge/symbole_tk.py",
             "#@ Überschreibt: –", "#@ Startet: –", "#@ Tests: –", "#@ Entscheide: –",
             "# Nicht von Hand ändern: python3 werkzeuge/symbole_tk.py", "MWI_TK = {"]
    lines += ['    "%s": "%s",' % (k, v) for k, v in out.items()]
    lines += ["}", "# die Symbole der Felder von «Mehr» im Stil «Kacheln» (ka_symbol, 639zzzzzzzzzzzzzy): Alpha-Masken 26 × 26, Formen der Webseite (KA_IC_JS)",
              "KA_TK_SIZE = %d" % KA_N, "KA_TK = {"]
    lines += ['    "%s": "%s",' % (k, v) for k, v in ka.items()]
    lines += ["}", ""]
    open(os.path.join(QUELLE, "639zzzd_daten_symbole_tk.py"), "w", encoding="utf-8").write("\n".join(lines))
    print("%d + %d Symbole -> quelle/639zzzd_daten_symbole_tk.py" % (len(out), len(ka)))


if __name__ == "__main__":
    main()
