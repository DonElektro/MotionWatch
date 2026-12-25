#@ MoveEye – Teil 639zzzzzzzzzzzzzvb: Stil «Kacheln» auf den Unterseiten (Besitzer 25.12.2026, Codewort 00:24, Paket 2): Farben, Flächen und
#@   Rundungen aus den Werten --k-… (ST_CSS 1k), Linien-Symbole auch in Überschriften und Knöpfen (auch auf den Hauptseiten).
#@   «Klassisch» und «Liste» bleiben unverändert. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: web, programm
#@ Einstieg: _pf_ku() (PAGE_FILTERS), ku_look() für Seiten ohne render_page, KU_CSS / KU_JS (window.MWKU) / KU_IC_JS (weitere Linien-Symbole)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/stil_kacheln_test.py, ku_selftest
#@ Entscheide: «Alle Menüs bekommen denselben Look.» · «Nichts wird ohne meine Nachfrage entfernt.» · kein Milchglas (Besitzer 24.12.2026) · Druckseiten,
#@   Spiele selbst, Kino / TV und das Kartenbild bleiben (Auftrag Paket 2, 25.12.2026)
# ----------------------------------------------------------------------------
# So funktioniert es:
#   * Seiten, die «Liste» kennen (ST_PAGES, UI_PAGES, Versteck …), haben ST_CSS und die Klassen schon. Alle anderen bekommen sie hier, aber nur
#     bei mw-stil = kacheln (KU_HEAD_JS): bei «Liste» sehen sie aus wie bisher.
#   * Symbole: ein Emoji in einem Symbol-Platz bekommt data-ks + --sym (wie auf den Hauptseiten, KA_CSS k3). Ein Emoji am Anfang einer Überschrift
#     oder eines Knopfs kommt in <span class="ks-t">: der Text bleibt derselbe (textContent, Vorleser, Kopieren), gezeichnet wird das
#     Linien-Symbol. Schreibt ein Skript den Knopf neu, geschieht es vor dem nächsten Bild nochmals; ohne Linien-Symbol bleibt das Emoji.
# ----------------------------------------------------------------------------
KU_HEAD_JS = ("<script>(function(){try{if(localStorage.getItem('mw-stil')==='kacheln')document.documentElement.classList.add('mw-apple','mw-kacheln');}"
              "catch(e){}})();</script>")

# the short lower line of a field («k:<id of the field>»: [en, de, fr, it, rm]; owner 25.12.2026: at most two lines, «dafür kürzere Texte») - only
# for fields whose own text is longer on a phone (360 px), as «k:…» in ST_TX for the main pages; «Klassisch» and «Liste» keep the long text
KU_TX_JS = r"""{
"k:tz-pack": [
"Pack together, tick off",
"Gemeinsam packen, abhaken",
"Préparer et cocher ensemble",
"Preparare insieme, spuntare",
"Pachetar ensemen"
],
"k:tz-bild": [
"Hide a secret text",
"Geheimen Text verstecken",
"Cacher un texte secret",
"Nascondere un testo segreto",
"Zuppar in text secret"
],
"k:tz-versteck": [
"Read and write a channel",
"Kanal lesen und schreiben",
"Lire et écrire un canal",
"Leggere e scrivere un canale",
"Leger e scriver en in chanal"
],
"k:tz-geheim": [
"Open with a password",
"Öffnen mit Passwort",
"Ouvrir avec un mot de passe",
"Aprire con la password",
"Avrir cun il pled-clav"
],
"k:tz-tresor": [
"Encrypted, owner only",
"Verschlüsselt, nur Besitzer",
"Chiffré, propriétaire seul",
"Cifrata, solo proprietario",
"Criptà, mo possessur"
]
}"""
try:
    KU_TX = {k: tuple(v) for k, v in json.loads(KU_TX_JS).items()}
except ValueError:
    KU_TX = {}
hx_register({k: v[1:] for k, v in KU_TX.items() if len(v) == 5})

KU_IC_JS = r"""{
"🅰": "<rect x=\"4\" y=\"4\" width=\"16\" height=\"16\" rx=\"3\"/><path d=\"M8.5 16.500L12 7.500l3.500 9M9.800 13.500h4.400\"/>",
"✎": "<path d=\"M4 20l1-4.5L16 4.5l3.5 3.5L8.5 19zM13.5 7l3.5 3.5\"/>",
"✏": "=✎",
"✍": "<path d=\"M4 17l1-3.5L14.5 4l2.5 2.5L7.5 16zM4 21h16M12.5 6l2.5 2.5\"/>",
"📝": "<path d=\"M13 4H5v16h14v-9\"/><path d=\"M10 14l.7-3L18 3.7l2.3 2.3L13 13.3z\"/>",
"🧊": "<path d=\"M12 3l8 4.5v9L12 21l-8-4.5v-9zM12 12l8-4.5M12 12L4 7.5M12 12v9\"/>",
"😴": "<path d=\"M4 8h6l-6 7h6M13 4h7l-7 8h7M13 17h4l-4 4h4\"/>",
"⬇": "<path d=\"M12 4v15M6 13l6 6 6-6\"/>",
"📥": "<path d=\"M12 3v11M7.5 9.5L12 14l4.5-4.5M4 15v5h16v-5\"/>",
"📤": "<path d=\"M12 14V3M7.5 7.5L12 3l4.5 4.5M4 15v5h16v-5\"/>",
"▶": "<path d=\"M7 4.5l12 7.5-12 7.5z\" fill=\"#000\"/>",
"⏸": "<path d=\"M7 5h3v14H7zM14 5h3v14h-3z\" fill=\"#000\"/>",
"⏹": "<path d=\"M6 6h12v12H6z\" fill=\"#000\"/>",
"⏮": "<path d=\"M19 5.5L9 12l10 6.5zM6 5.5v13\" fill=\"#000\"/>",
"⏭": "<path d=\"M5 5.5L15 12 5 18.5zM18 5.5v13\" fill=\"#000\"/>",
"⏩": "<path d=\"M3 6.5l8 5.5-8 5.5zM13 6.5l8 5.5-8 5.5z\"/>",
"📋": "<rect x=\"5\" y=\"4.5\" width=\"14\" height=\"16\" rx=\"2\"/><path d=\"M9 4.5V3h6v3H9zM8.5 11h7M8.5 15h5\"/>",
"🔑": "<circle cx=\"8\" cy=\"8\" r=\"4.5\"/><path d=\"M11.3 11.3L20 20M16.5 16.5l2.5-2.5\"/>",
"⚠": "<path d=\"M12 4L2.5 20h19zM12 10v4.5M12 17.3h.01\"/>",
"🎙": "=🎤",
"💾": "<path d=\"M4 4h12.5L20 7.5V20H4zM8 4v5h7V4M7.5 20v-6.5h9V20\"/>",
"🗣": "<circle cx=\"8.5\" cy=\"8\" r=\"3.5\"/><path d=\"M2 20c0-4 3-6 6.5-6s6.5 2 6.5 6M16 6c1.5 1 1.5 3.5 0 4.5M19 4c2.8 2.3 2.8 6.5 0 8.5\"/>",
"🔗": "<path d=\"M10 14a4 4 0 0 0 5.7 0l3.3-3.3a4 4 0 0 0-5.7-5.7L12 6.3M14 10a4 4 0 0 0-5.7 0L5 13.3A4 4 0 0 0 10.7 19l1.3-1.3\"/>",
"🔏": "<rect x=\"4\" y=\"11\" width=\"12\" height=\"9\" rx=\"2\"/><path d=\"M6.5 11V7.5a3.5 3.5 0 0 1 7 0V11M20.5 3.5l-5 8M15 13l.5-1.5\"/>",
"🥾": "<path d=\"M7 3h6v8l6 3c1.5.7 2 2 2 4H4V9c2 0 3-2 3-6zM4 21h17M13 7h-3M13 10h-3\"/>",
"🎧": "<path d=\"M4 14v-2a8 8 0 0 1 16 0v2\"/><rect x=\"3\" y=\"14\" width=\"4\" height=\"6\" rx=\"1.5\"/><rect x=\"17\" y=\"14\" width=\"4\" height=\"6\" rx=\"1.5\"/>",
"📁": "<path d=\"M3 6h6l2 2h10v11H3z\"/>",
"🔎": "=🔍",
"📌": "<path d=\"M9 3h6l-1 6 3.5 4h-11L10 9zM12 13v8\"/>",
"✅": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M8 12.5l3 3 5.5-6.5\"/>",
"🔥": "<path d=\"M12 21c-4 0-6.5-2.7-6.5-6.3C5.5 10 10 8.5 10.5 3c4 2 8 6.5 8 11.5 0 3.8-2.5 6.5-6.5 6.5zM12 21c-1.8 0-2.8-1.3-2.8-3 0-2 1.8-2.8 2.8-5 1.2 1.8 2.8 3 2.8 5 0 1.7-1 3-2.8 3z\"/>",
"🧩": "<path d=\"M4 8h4.5a2.2 2.2 0 1 1 4 0H17v4.5a2.2 2.2 0 1 1 0 4V21H4z\"/>",
"🗑": "<path d=\"M4 6.5h16M9 6.5V4h6v2.5M6 6.5L7 21h10l1-14.5M10 10.5v6.5M14 10.5v6.5\"/>",
"⛺": "=🏕",
"🖐": "<path d=\"M8 12V5.5a1.5 1.5 0 0 1 3 0V11M11 10.5V4a1.5 1.5 0 0 1 3 0v6.5M14 11V5.5a1.5 1.5 0 0 1 3 0V14c0 4.5-2 7-5.5 7-3 0-4.5-1.5-6-4.5l-2-4c1.3-1.2 2.7-.5 4.5 2\"/>",
"✋": "=🖐",
"📸": "=📷",
"🔕": "<path d=\"M6 16v-5c0-1 .2-2 .7-2.8M9 5.7A6 6 0 0 1 18 11v3M16 16H4l2-2M10 20a2 2 0 0 0 4 0M4 3l16 17\"/>",
"⏻": "<path d=\"M12 3v9M7 6.5a7.5 7.5 0 1 0 10 0\"/>",
"🦌": "<path d=\"M12 12v2M8 14c0-2 1.5-3 4-3s4 1 4 3l-2 6h-4zM9.5 11L8 7 5 3.5M8 7L4 7.5M14.5 11L16 7l3-3.5M16 7l4 .5M11 17.5h2\"/>",
"🕘": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M12 7v5H7.5\"/>",
"🕒": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M12 7v5h4.5\"/>",
"📹": "<rect x=\"3\" y=\"7\" width=\"12\" height=\"10\" rx=\"2\"/><path d=\"M15 11l6-3.5v9L15 13\"/><circle cx=\"7\" cy=\"10.5\" r=\"1\"/>",
"🧹": "<path d=\"M19 3l-7.5 8.5M8 10l5.5 5.5L9 21l-6-6zM6 18l3-3\"/>",
"✉": "=k:post",
"💰": "<path d=\"M9 7.5L7.5 3.5h9L15 7.5M9 7.5h6c3 2.5 4.5 5.5 4.5 8.5 0 3-2 4.5-4.5 4.5H9c-2.5 0-4.5-1.5-4.5-4.5 0-3 1.5-6 4.5-8.5zM12 11v6\"/>",
"🔩": "<path d=\"M7 3h7l3 4-3 4H7L4 7zM8.5 11v9l2 1.5 2-1.5v-9M8.5 14.5l4-1M8.5 18l4-1\"/>",
"🧱": "<path d=\"M3 5h18v14H3zM3 9.7h18M3 14.3h18M9 5v4.7M15 5v4.7M6 9.7v4.6M12 9.7v4.6M18 9.7v4.6M9 14.3V19M15 14.3V19\"/>",
"🛒": "<path d=\"M2.5 4H5l2.5 11h10.5L20.5 7H6\"/><circle cx=\"9\" cy=\"19\" r=\"1.5\"/><circle cx=\"16.5\" cy=\"19\" r=\"1.5\"/>",
"📐": "<path d=\"M4 4v16h16zM8 13.5V16h2.5M4 9h2M4 13h2\"/>",
"🧠": "<path d=\"M12 5.5A3 3 0 0 0 6.5 7 3.3 3.3 0 0 0 4 11.5 3.5 3.5 0 0 0 6 17a3 3 0 0 0 6 1.5zM12 5.5A3 3 0 0 1 17.5 7a3.3 3.3 0 0 1 2.5 4.5A3.5 3.5 0 0 1 18 17a3 3 0 0 1-6 1.5M8 11.5c1.5 0 2 1 2 2M16 11.5c-1.5 0-2 1-2 2\"/>",
"🔇": "<path d=\"M4 9v6h4l5 4V5L8 9zM16.5 9.5l5 5M21.5 9.5l-5 5\"/>",
"🔈": "<path d=\"M4 9v6h4l5 4V5L8 9zM16 9.5a3.5 3.5 0 0 1 0 5\"/>",
"🧳": "<rect x=\"4\" y=\"8\" width=\"16\" height=\"11\" rx=\"2\"/><path d=\"M9 8V4.5h6V8M8.5 8v11M15.5 8v11M7 19v2M17 19v2\"/>",
"🪪": "<rect x=\"3\" y=\"5\" width=\"18\" height=\"14\" rx=\"2\"/><circle cx=\"8.5\" cy=\"11\" r=\"2\"/><path d=\"M5.5 16c0-1.7 1.3-2.5 3-2.5s3 .8 3 2.5M14.5 10h4M14.5 13.5h4\"/>",
"💻": "<rect x=\"5\" y=\"5\" width=\"14\" height=\"10\" rx=\"1.5\"/><path d=\"M2.5 19h19\"/>",
"🔓": "<rect x=\"5\" y=\"11\" width=\"14\" height=\"10\" rx=\"2\"/><path d=\"M8 11V7a4 4 0 0 1 7.5-2\"/>",
"🏞": "=🖼",
"🎵": "<circle cx=\"7.5\" cy=\"17.5\" r=\"2.5\"/><circle cx=\"17\" cy=\"15.5\" r=\"2.5\"/><path d=\"M10 17.5V6l9.5-2v11.5\"/>",
"🏷": "<path d=\"M3.5 4h8l9 9-7.5 7.5-9.5-9.5zM8 8.5h.01\"/>",
"🪩": "<circle cx=\"12\" cy=\"13\" r=\"8\"/><path d=\"M12 5V2M4.5 10.5h15M4.5 15.5h15M12 5c-3.5 4-3.5 12 0 16M12 5c3.5 4 3.5 12 0 16\"/>",
"📬": "<path d=\"M3 18V10a4 4 0 0 1 4-4h10a4 4 0 0 1 4 4v8zM11 18v-8a4 4 0 0 0-4-4M15 10V4h3\"/>",
"✈": "<path d=\"M21 3L3 10.5l6.5 3zM21 3l-6 18-5.5-7.5zM9.5 13.5V19l3-2.5\"/>",
"🌅": "<path d=\"M3 18h18M6 21h12M7 18a5 5 0 0 1 10 0M12 6v4M4.5 10.5L6.5 12M19.5 10.5L17.5 12M9.5 8L12 5.5 14.5 8\"/>",
"👤": "=👋",
"👀": "=👁",
"🌳": "<path d=\"M12 21v-8M12 16l3-2.5M12 3.5c3 0 4.5 2 4.5 4 2 .5 3 2 3 4 0 2.5-2 4-4.5 4h-6c-2.5 0-4.5-1.5-4.5-4 0-2 1-3.5 3-4 0-2 1.5-4 4.5-4z\"/>",
"🌲": "<path d=\"M12 3l5 6h-2.5l4 5H15l3 4H6l3-4H5.5l4-5H7zM12 18v3.5\"/>",
"🛏": "<path d=\"M3 5v14M3 16h18v3M3 12h18v4M21 12a3 3 0 0 0-3-3h-7v3\"/><circle cx=\"7\" cy=\"9.3\" r=\"1.7\"/>",
"💧": "<path d=\"M12 3c4 5 6 8 6 11a6 6 0 0 1-12 0c0-3 2-6 6-11z\"/>",
"📈": "<path d=\"M4 4v16h16M7 15l4-4 3 3 6-7M16 7h4v4\"/>",
"📊": "<path d=\"M4 20h16M6.5 20v-7M12 20V5M17.5 20V9.5\"/>",
"🏔": "<path d=\"M2 20L9 4.5l4.2 7L15.5 8 22 20zM6.2 10.7l2.8 2 2.3-1.9\"/>",
"⛰": "=🏔",
"🎭": "<path d=\"M4 5c3 1.3 6 1.3 9 0v6c0 3-1.8 5-4.5 6C5.8 16 4 14 4 11zM7 9h.01M10 9h.01M7 12.5c1 .8 2 .8 3 0M15.5 8.5c1.5.3 3 .1 4.5-.5v6c0 3-1.8 5-4.5 6-1.5-.5-2.7-1.4-3.5-2.5M16.5 15c.7-.5 1.3-.5 2 0\"/>",
"🌤": "=⛅",
"📎": "<path d=\"M19.5 11l-8 8a4.9 4.9 0 0 1-7-7l8.5-8.5a3.3 3.3 0 0 1 4.7 4.7L9.3 16.5a1.6 1.6 0 0 1-2.3-2.3L14 7.3\"/>",
"🙂": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M8.5 10h.01M15.5 10h.01M8 14c1.2 1.8 2.5 2.5 4 2.5s2.8-.7 4-2.5\"/>",
"❗": "<path d=\"M12 4v10.5M12 19h.01\"/>",
"⛔": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M7.5 12h9\"/>",
"🚀": "<path d=\"M12 15l-3-3c1-5 4-8.5 11-9-.5 7-4 10-9 11zM9 12H5l2.5-4H11M12 15v4l4-2.5V13M5 16c-1.5 1-2 3-2 5 2 0 4-.5 5-2\"/><circle cx=\"15\" cy=\"9\" r=\"1.3\"/>",
"🔭": "<path d=\"M3 12.5l13-7 2.5 4.5-13 6zM16.5 5l2.5-1.5L22 9l-2.5 1.5M11 14l-3 7M11 14l4 7M11 14v3\"/>",
"🌍": "=🌐",
"🔢": "<path d=\"M4 8l2-1.5V17M9.5 8.5c0-2.5 4.5-2.5 4.5 0 0 2.5-4.5 4.5-4.5 8.5H14M17 7h4l-2.5 4c3.5 0 3.5 6-.5 6-.7 0-1.3-.2-1.8-.6\"/>",
"👎": "<path d=\"M7 4h9.5l3 8v2H14l1 5.5-2 1L8.5 14H7zM3.5 4H7v10H3.5z\"/>",
"👍": "<path d=\"M7 20h9.5l3-8v-2H14l1-5.5-2-1L8.5 10H7zM3.5 10H7v10H3.5z\"/>",
"💨": "=🌬",
"☑": "<rect x=\"4\" y=\"4\" width=\"16\" height=\"16\" rx=\"3\"/><path d=\"M8 12.5l3 3 5.5-6.5\"/>",
"📘": "<path d=\"M6 3h13v18H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2zM4 18.5a2 2 0 0 1 2-1.5h13M9 7.5h6\"/>",
"📑": "<path d=\"M8 3h12v14H8zM8 7H4v14h12v-4M11 7.5h6M11 11h6\"/>",
"🦊": "<path d=\"M4 4l4.5 3h7L20 4v8.5L12 20l-8-7.5zM9 12h.01M15 12h.01M11 16.5h2\"/>",
"🚦": "<rect x=\"8\" y=\"2.5\" width=\"8\" height=\"19\" rx=\"3\"/><circle cx=\"12\" cy=\"7\" r=\"1.6\"/><circle cx=\"12\" cy=\"12\" r=\"1.6\"/><circle cx=\"12\" cy=\"17\" r=\"1.6\"/>",
"🌗": "=🌘",
"🏡": "=🏠",
"🦉": "<path d=\"M6 4l3 2h6l3-2v10a6 6 0 0 1-12 0zM12 12l-1 1.5h2zM9.5 20.5h5\"/><circle cx=\"9.3\" cy=\"9.3\" r=\"1.6\"/><circle cx=\"14.7\" cy=\"9.3\" r=\"1.6\"/>",
"🔁": "<path d=\"M4 11V9a3 3 0 0 1 3-3h13M17 3l3 3-3 3M20 13v2a3 3 0 0 1-3 3H4M7 21l-3-3 3-3\"/>",
"⌨": "<rect x=\"2.5\" y=\"6\" width=\"19\" height=\"12\" rx=\"2\"/><path d=\"M6 10h.01M10 10h.01M14 10h.01M18 10h.01M7.5 14h9\"/>",
"🖱": "<rect x=\"7\" y=\"3\" width=\"10\" height=\"18\" rx=\"5\"/><path d=\"M12 6.5v3.5\"/>",
"🐕": "<path d=\"M4 9l3-4 2.5 2H15l5 3.5V14h-4.5L14 20H8l-1-8zM11 10.5h.01\"/>",
"🎉": "<path d=\"M4 20l4.5-11 6.5 6.5zM13 8c0-2 1-3.5 3-4M16 11c2 0 3.5-.5 5-2M12.5 3.5v.01M19.5 4.5v.01M20 14v.01\"/>",
"🆘": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><circle cx=\"12\" cy=\"12\" r=\"3.8\"/><path d=\"M5.7 5.7l3.6 3.6M14.7 14.7l3.6 3.6M18.3 5.7l-3.6 3.6M9.3 14.7l-3.6 3.6\"/>",
"🩹": "<path d=\"M4.5 14l9.5-9.5a3.9 3.9 0 0 1 5.5 5.5L10 19.5A3.9 3.9 0 0 1 4.5 14zM9 9.5l5.5 5.5M12 10.5v.01M12 13.5v.01\"/>",
"🍄": "<path d=\"M3.5 12a8.5 8 0 0 1 17 0zM9.5 12L9 20h6l-.5-8M9 8h.01M14 7.5h.01\"/>",
"❄": "<path d=\"M12 2.5v19M3.8 7.3l16.4 9.4M20.2 7.3L3.8 16.7M9.5 4l2.5 2 2.5-2M9.5 20l2.5-2 2.5 2\"/>",
"🐾": "<path d=\"M12 12c2.5 0 5 3 5 5.5 0 2-2 2.5-5 2.5s-5-.5-5-2.5C7 15 9.5 12 12 12z\"/><circle cx=\"5\" cy=\"11\" r=\"1.6\"/><circle cx=\"9.3\" cy=\"6.5\" r=\"1.7\"/><circle cx=\"14.7\" cy=\"6.5\" r=\"1.7\"/><circle cx=\"19\" cy=\"11\" r=\"1.6\"/>",
"🪢": "<path d=\"M3 8c6-3 9 1 9 4s3 7 9 4M3 16c6 3 9-1 9-4s3-7 9-4\"/>",
"🌌": "=✨",
"🌑": "<circle cx=\"12\" cy=\"12\" r=\"9\"/>",
"🎁": "<path d=\"M4 11h16v9.5H4zM3 7h18v4H3zM12 7v13.5M12 7C9 7 7 6 7.5 4.3 8 3 11 3.5 12 7zM12 7c3 0 5-1 4.5-2.7C16 3 13 3.5 12 7z\"/>",
"🎶": "=🎵",
"🧾": "=📜",
"📃": "=📄",
"📚": "=📖",
"📓": "=📘",
"🗂": "=📂",
"🏆": "<path d=\"M8 4h8v6a4 4 0 0 1-8 0zM8 5.5H4.5c0 3 1.5 5 3.8 5M16 5.5h3.5c0 3-1.5 5-3.8 5M12 14v4M8 20.5h8M9.5 20.5c0-1.5 1-2.5 2.5-2.5s2.5 1 2.5 2.5\"/>",
"🔆": "=☀",
"🔅": "=☀",
"🎹": "<rect x=\"3\" y=\"6\" width=\"18\" height=\"12\" rx=\"1.5\"/><path d=\"M7.5 13v5M12 13v5M16.5 13v5M7.5 6v7M12 6v7M16.5 6v7\"/>",
"🧍": "=k:folge",
"🧑": "=👋",
"👶": "=👋",
"👪": "=👥",
"📵": "<rect x=\"7\" y=\"2\" width=\"10\" height=\"20\" rx=\"2\"/><path d=\"M4 4l16 16\"/>",
"🧯": "=🛡",
"🎦": "=🎬",
"📽": "=🎬",
"🕵": "=🔍",
"🗒": "=📄",
"🗃": "=📦",
"🔖": "<path d=\"M6 3h12v18l-6-4.5L6 21z\"/>",
"➖": "<circle cx=\"12\" cy=\"12\" r=\"9\"/><path d=\"M8 12h8\"/>",
"🛎": "=🔔",
"⏳": "<path d=\"M6 3h12M6 21h12M7.5 3c0 5 3.5 6 4.5 9 1-3 4.5-4 4.5-9M7.5 21c0-5 3.5-6 4.5-9 1 3 4.5 4 4.5 9\"/>",
"⌛": "=⏳",
"🌊": "<path d=\"M2.5 9c2.4-2.5 4-2.5 6.3 0s4 2.5 6.4 0 4-2.5 6.3 0M2.5 15.5c2.4-2.5 4-2.5 6.3 0s4 2.5 6.4 0 4-2.5 6.3 0\"/>",
"☕": "<path d=\"M4 9h12v6a5 5 0 0 1-5 5H9a5 5 0 0 1-5-5zM16 10.5h2a2.5 2.5 0 0 1 0 5h-2M8 3v3M12 3v3\"/>",
"🔬": "<path d=\"M9 4h4v9H9zM11 13v3M7 16h8M5 20.5h14M15 8a6 6 0 0 1 1 12\"/>",
"📏": "<path d=\"M3 16L16 3l5 5L8 21zM7 12l2 2M10 9l2 2M13 6l2 2\"/>",
"💤": "=😴",
"🎟": "=🏷",
"🆕": "=✨",
"🌿": "=🍃",
"🌱": "=🍃",
"🌾": "=🍃",
"☎": "<path d=\"M6 3h3l2 5-2.5 1.5a11 11 0 0 0 6 6L16 13l5 2v3a3 3 0 0 1-3 3C10 20.5 3.5 14 3 6a3 3 0 0 1 3-3z\"/>",
"📞": "=☎",
"🏁": "<path d=\"M5 21V4h14v9H5M5 8.5h14M9.7 4v9M14.3 4v9\"/>"
}"""

KU_CSS = r"""<style id="ku-css">
/* 639zzzzzzzzzzzzzvb: style «Kacheln» on the sub-pages - every rule only under html.mw-apple.mw-kacheln */
html.mw-apple.mw-kacheln .ks-t{display:inline-block;position:relative;width:1.2em;height:1.2em;vertical-align:-.24em;overflow:hidden;white-space:nowrap;text-indent:300%;flex:none;font-style:normal}
html.mw-apple.mw-kacheln .ks-t::before{content:"";position:absolute;inset:0;background:currentColor;-webkit-mask:var(--sym) center/contain no-repeat;mask:var(--sym) center/contain no-repeat}
html.mw-apple.mw-kacheln .ks-t.k-fl{margin-right:.3em}
/* u1. the parts of the sub-pages (639zzzzzzzzzzzzzva) */
html.mw-apple.mw-kacheln:not(.sxnight) :is(#ui,.ui){--u-s:var(--k-karte);--u-ic:var(--k-feld);--u-ch:var(--k-pfeil);--u-fill:var(--k-feld);--u-sel:var(--k-akzent);--u-bar:var(--k-aus)}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-ic{width:28px;height:28px;border-radius:0;background:transparent;color:var(--k-sym-farbe);overflow:visible}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-bl{border-radius:var(--k-rund)}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-row{min-height:56px;padding:8px 14px}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-tile{border-radius:var(--k-rund);min-height:124px;padding:14px}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-tile>.u-t{font-size:var(--k-name);font-weight:600;line-height:1.2;letter-spacing:-.01em;overflow-wrap:break-word;max-width:100%}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-tile small{font-size:var(--k-unter);font-weight:400;line-height:1.3;margin-top:3px}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-tile small[data-kurz]{font-size:0!important}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-tile small[data-kurz]::before{content:attr(data-kurz);content:attr(data-kurz) / "";font-size:var(--k-unter);line-height:1.3}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-pic{border-radius:var(--k-rund)}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-btn{border-radius:22px;background:var(--k-akzent);color:#fff;font-weight:600}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-btn.u-2{background:var(--k-feld);color:var(--k-text)}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-btn.u-red{background:#c62828;color:#fff}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-round{background:var(--k-akzent);color:#fff}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-seg{border-radius:22px}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-seg button{border-radius:19px}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-warn{border-radius:var(--k-rund)}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-pic>.u-p[data-ks]{color:#fff}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-pic>.u-p[data-ks]::before{width:44px;height:44px}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-tile[aria-pressed=true]{background:var(--k-akzent);color:#fff;box-shadow:none}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-tile[aria-pressed=true] :is([data-ks],small){color:#fff!important}
html.mw-apple.mw-kacheln :is(#ui,.ui) :is(.u-act,.u-lnk){color:var(--k-akzent-t)}
html.mw-apple.mw-kacheln :is(#ui,.ui) :is(.u-f>:is(input,select,textarea),.u-se>input){border-radius:14px}
html.mw-apple.mw-kacheln :is(#ui,.ui) p a{display:inline;min-height:0;padding:12px 0}
/* u2. a block of rows with symbol and «›» = a menu: large fields in columns like the main menus (KU_JS felder(): .k-felder, --k-span) */
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-bl.k-felder{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:var(--k-luecke);background:transparent;border:0;border-radius:0;overflow:visible}
html.mw-apple.mw-kacheln :is(#ui,.ui) .k-felder>.u-row{flex-direction:column;align-items:flex-start;justify-content:flex-start;gap:0;min-height:124px;padding:14px;background:var(--k-karte);border-radius:var(--k-rund);box-sizing:border-box;min-width:0}
html.mw-apple.mw-kacheln :is(#ui,.ui) .k-felder>.u-row::before{display:none}
html.mw-apple.mw-kacheln :is(#ui,.ui) .k-felder>.u-row::after{position:absolute;top:14px;right:14px;margin:0}
html.mw-apple.mw-kacheln :is(#ui,.ui) .k-felder>.u-row>.u-t{margin-top:auto;padding-top:12px;font-size:var(--k-name);font-weight:600;line-height:1.2;letter-spacing:-.01em}
html.mw-apple.mw-kacheln :is(#ui,.ui) .k-felder>.u-row>.u-v{margin:3px 0 0;font-size:var(--k-unter);text-align:left;max-width:100%;white-space:normal}
html.mw-apple.mw-kacheln :is(#ui,.ui) :is(.k-felder>.u-row,.u-grid>.u-tile)[data-kspan]{grid-column:span var(--k-span)}
html.mw-apple.mw-kacheln :is(#ui,.ui) .k-felder>.u-row.k-breit{flex-direction:row;align-items:center;min-height:72px;gap:14px;padding-right:40px}
html.mw-apple.mw-kacheln :is(#ui,.ui) .k-felder>.u-row.k-breit>.u-t{margin:0;padding:0}
html.mw-apple.mw-kacheln :is(#ui,.ui) .k-felder>.u-row.k-breit>.u-v{margin:0 0 0 auto}
html.mw-apple.mw-kacheln :is(#ui,.ui) .k-felder>.u-row.k-breit::after{top:50%;transform:translateY(-50%)}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-grid>.u-tile.k-breit{flex-direction:row;align-items:center;justify-content:flex-start;min-height:72px;gap:14px}
@media(min-width:700px){html.mw-apple.mw-kacheln :is(#ui,.ui) .u-bl.k-felder{grid-template-columns:repeat(3,minmax(0,1fr))}}
/* u3. all pages: way back, tips of the guide, buttons and cards */
html.mw-apple.mw-kacheln main a:is([class*="-back"],.back){min-height:44px}
html.mw-apple.mw-kacheln #gd-card{border-radius:var(--k-rund)!important}
html.mw-apple.mw-kacheln #gd-card button{min-height:44px!important;border-radius:22px!important}
html.mw-apple.mw-kacheln #gd-card button:not(.ok){color:var(--k-text)!important}
html.mw-apple.mw-kacheln #gd-card button.ok{background:var(--k-akzent)!important}
html.mw-apple.mw-kacheln details.g2-tt{border-radius:var(--k-rund)}
html.mw-apple.mw-kacheln :is(#ui,.ui) .u-seg button{min-height:44px}
html.mw-apple.mw-kacheln main:is(#ui,.ui) :is(button.sec,.btn,button.kq-install,button:not([class])):not(.u-seg *,.seg *,[role=tab],.maplibregl-map *){min-height:44px;border-radius:22px}
html.mw-apple.mw-kacheln main :is(.cc-card,.wr-card,.kt-box,.bk-welt,.kq-none,.sb-p,.pb-c,.vnc-msg,.wh-no,.gc,.adp){border-radius:var(--k-rund)}
html.mw-apple.mw-kacheln main :is(h1,h2,h3,h4) .ks-t{color:var(--k-sym-farbe)}
/* u4. single pages with their own look */
html.mw-apple.mw-kacheln .hsearch input{padding:0 14px;border-radius:22px;min-height:44px;color:var(--k-text)}
html.mw-apple.mw-kacheln .hsearch .btn{border-radius:22px;min-width:44px;box-sizing:border-box;display:inline-flex;align-items:center;justify-content:center}
/* (the manual: the closed chapters as fields in columns, an open one over the whole width) */
html.mw-apple.mw-kacheln #hbody>div:has(>details.hsec){display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:8px}
html.mw-apple.mw-kacheln #hbody>div>:not(details.hsec:not([open])){grid-column:1/-1}
html.mw-apple.mw-kacheln #hbody details.hsec{border-radius:var(--k-rund);margin:0;padding:0 10px}
html.mw-apple.mw-kacheln #hbody details.hsec>summary{min-height:60px;align-items:center;padding:5px 0;box-sizing:border-box;font-size:14px;letter-spacing:-.02em;line-height:1.25;gap:0}
html.mw-apple.mw-kacheln #hbody details.hsec:not([open])>summary::after{display:none}
html.mw-apple.mw-kacheln #hbody details.hsec:not([open])>summary>span:last-of-type{white-space:normal;overflow-wrap:break-word}
html.mw-apple.mw-kacheln #hbody details.hsec[open]{padding-bottom:12px}
html.mw-apple.mw-kacheln #hbody details.hsec[open]>summary{font-size:17px}
@media(min-width:700px){html.mw-apple.mw-kacheln #hbody>div:has(>details.hsec){grid-template-columns:repeat(3,minmax(0,1fr))}}
html.mw-apple.mw-kacheln #hbody details.hsec>summary .ic{color:var(--k-sym-farbe);margin-right:6px}
html.mw-apple.mw-kacheln .toc a{background:var(--k-feld);border:0;min-height:44px;display:inline-flex;align-items:center;padding:0 14px}
@media(max-width:699px){html.mw-apple.mw-kacheln #geh #p-uebersicht .u-grid{gap:var(--k-luecke)}
html.mw-apple.mw-kacheln #geh #p-uebersicht .u-grid .u-tile{flex-direction:column;align-items:flex-start;justify-content:space-between;min-height:112px;padding:14px;gap:8px}}
html.mw-apple.mw-kacheln #hbody :is(.tip,pre){border-radius:14px}
html.mw-apple.mw-kacheln #geh .seg{border-radius:22px}
html.mw-apple.mw-kacheln #geh .seg button{min-height:44px;border-radius:20px!important}
html.mw-apple.mw-kacheln #geh summary{min-height:44px}
html.mw-apple.mw-kacheln main #mz-set{min-height:44px}
html.mw-apple.mw-kacheln #toc-s{min-height:44px;align-items:center}
html.mw-apple.mw-kacheln #toc-f:not([open]){padding-top:0;padding-bottom:0}
html.mw-apple.mw-kacheln .wx-empty{color:#fff;background:#0d1a26}
html.mw-apple.mw-kacheln:not(.sxnight) body.light main:is(#ui,.ui) :is(button:not(.sec),.btn:not(.sec)):not(.u-lnk,.u-row){--acc:var(--k-akzent)}
html.mw-apple.mw-kacheln :is(#ui,.ui) .wx-seg button{border-radius:16px}
html.mw-apple.mw-kacheln :is(#ui,.ui) .wx-seg button.sel{background:var(--k-akzent);color:#fff}
html.mw-apple.mw-kacheln #geh .tag{background:var(--k-feld);color:var(--k-text)}
html.mw-apple.mw-kacheln #geh .tag.b6{background:#a34a00;color:#fff}
html.mw-apple.mw-kacheln #ra-edit{color:var(--k-akzent-t)}
html.mw-apple.mw-kacheln #cc-row>button[aria-pressed="true"]{background:var(--k-akzent);color:#fff}
html.mw-apple.mw-kacheln #cc-row>button{border-radius:16px}
html.mw-apple.mw-kacheln main#cc :is(button.sec,.cc-top>button){color:var(--k-text)}
html.mw-apple.mw-kacheln #geh .tabs button{min-height:44px;border-radius:22px;background:var(--k-feld)}
html.mw-apple.mw-kacheln #geh .tabs button.on{background:var(--k-akzent);color:#fff}
html.mw-apple.mw-kacheln main:is(#ui,.ui) select{min-height:44px}
/* «Verstecktes im Kanal», «Geheimen Text lesen» (…zzm) */
html.mw-apple.mw-kacheln:not(.sxnight) #vk{--ic:transparent;--ch:var(--k-pfeil);--fill:var(--k-feld);--in:var(--k-karte);--un:var(--k-karte)}
html.mw-apple.mw-kacheln #vk .ic{color:var(--k-sym-farbe);border-radius:0;width:28px;height:28px}
html.mw-apple.mw-kacheln #vk .bl{border-radius:var(--k-rund)}
html.mw-apple.mw-kacheln #vk .ks{border-radius:var(--k-rund);padding:4px}
html.mw-apple.mw-kacheln #vk .ks button{border-radius:18px;color:var(--k-text)}
html.mw-apple.mw-kacheln #vk .ks button[aria-pressed=true]{background:var(--k-akzent);box-shadow:none;color:#fff}
html.mw-apple.mw-kacheln #vk .ks button[aria-pressed=true] [data-ks]{color:#fff}
html.mw-apple.mw-kacheln #vk .vk-k{border-radius:22px;color:var(--k-text)}
html.mw-apple.mw-kacheln #vk .bu{color:var(--k-akzent-t);min-height:44px}
html.mw-apple.mw-kacheln #vk input:not([type=checkbox]){min-height:44px}
/* almanac */
html.mw-apple.mw-kacheln:not(.sxnight) main#m .alm-nf{background:#c62828;color:#fff;border-radius:var(--k-rund)}
html.mw-apple.mw-kacheln:not(.sxnight) main#m .alm-nf [data-ks]{color:#fff}
html.mw-apple.mw-kacheln:not(.sxnight) body:has(>main#m.ui)>header>button{color:var(--k-text)!important}
html.mw-apple.mw-kacheln:not(.sxnight) body:has(>main#m.ui)>header>button.on{background:var(--k-akzent)!important;color:#fff!important;border-radius:22px}
html.mw-apple.mw-kacheln:not(.sxnight) main#m .u-tile .ks-t{color:var(--k-sym-farbe)}
html.mw-apple.mw-kacheln main#m :is(.box,figure){border:0;border-radius:var(--k-rund)}
html.mw-apple.mw-kacheln main#m .box.warn{border:2px solid var(--k-sym-farbe)}
/* error help (639u) */
html.mw-apple.mw-kacheln main.fxh .box{background:var(--k-karte)!important;border:0;border-radius:var(--k-rund)}
html.mw-apple.mw-kacheln main.fxh .box.bad{border:2px solid var(--red)!important}
html.mw-apple.mw-kacheln main.fxh .box.ok{border:2px solid var(--grn)!important}
html.mw-apple.mw-kacheln main.fxh .mut{color:var(--k-text2)!important}
html.mw-apple.mw-kacheln main.fxh a{color:var(--k-akzent-t);padding:12px 0}
html.mw-apple.mw-kacheln main.fxh .list a{min-height:44px;padding:2px 0;display:flex;flex-wrap:wrap;align-items:center;gap:0 8px;border:0;color:var(--k-text)}
html.mw-apple.mw-kacheln main.fxh .lv{background:#c62828;color:#fff}
html.mw-apple.mw-kacheln main.fxh .lv.warn{background:#8a4b00;color:#fff}
html.mw-apple.mw-kacheln main.fxh button{border-radius:22px;background:var(--k-akzent)}
/* «Warum kein Alarm?» (…zzw), weather: a gap beside the button */
html.mw-apple.mw-kacheln .wr-st>i[data-ks]{color:inherit}
html.mw-apple.mw-kacheln .wx-stat button{margin-left:8px}
/* phone radio (639zzzf) */
html.mw-apple.mw-kacheln body:has(>main.app) .meta .dot{margin-left:4px}
html.mw-apple.mw-kacheln:not(.sxnight) body:has(>main.app){--text:var(--k-text);--muted:var(--k-text2);--a:var(--k-akzent);--on:#fff;--ic:var(--k-feld);--fill:var(--k-feld);--dim:var(--k-aus);--bw:0px;--yl:var(--yel)}
html.mw-apple.mw-kacheln body:has(>main.app) :is(#sym,.prev){color:var(--k-akzent-t)}
html.mw-apple.mw-kacheln body:has(>main.app) .bl{border-radius:var(--k-rund)}
html.mw-apple.mw-kacheln body:has(>main.app) .ic{background:transparent;color:var(--k-sym-farbe)}
html.mw-apple.mw-kacheln body:has(>main.app) .btn{border-radius:22px;background:var(--k-feld);color:var(--k-text)}
html.mw-apple.mw-kacheln body:has(>main.app) .btn.primary{background:var(--k-akzent);color:#fff}
html.mw-apple.mw-kacheln body:has(>main.app) #listen.live{background:#c62828;color:#fff}
html.mw-apple.mw-kacheln body:has(>main.app) .btn.danger{color:var(--red)}
html.mw-apple.mw-kacheln body:has(>main.app) .seg{border-radius:22px}
html.mw-apple.mw-kacheln body:has(>main.app) .seg button{min-height:44px;border-radius:19px!important}
html.mw-apple.mw-kacheln body:has(>main.app) .close{color:var(--k-text)}
/* network view (258) */
html.mw-apple.mw-kacheln .dtabs button{min-height:44px;border:0;background:var(--k-feld)}
html.mw-apple.mw-kacheln .dtabs button.on{background:var(--k-akzent);color:#fff}
html.mw-apple.mw-kacheln .warn-law{border-radius:var(--k-rund)}
</style>"""

KU_JS = r"""<script id="ku-js">
(function () {
  if (window.MWKU) return;
  const D = document.documentElement, KIC = Object.assign({}, (window.MWST && MWST.kic) || /*KUKIC*/{}, /*KUEX*/{});
  Object.keys(KIC).forEach(k => { if (KIC[k][0] === "=") KIC[k] = KIC[KIC[k].slice(1)]; });     // («=x»: the same drawing as x)
  const FREMD = /*KUFREMD*/false;                            // (a page without «Liste»: the classes only with «Kacheln»)
  const SLOT = ".u-ic, .u-e, .u-p, #vk .ic, #vk .ks span, main.app :is(.ttl, .rw) > .ic, .alm-nf > i, .wr-r > i:not(.ar), .wr-st > i" + (window.MWST ? "" : ", .fx-bar > .fx-ic, .mi > i, .gi > .ie"), TEXT = "h1, h2, h3, h4, legend, summary, button, a.btn, .btn, .u-lnk, label.u-btn, b:first-child, strong:first-child, .hsec > summary > .ic";
  const NIE = "[data-ks], .ks-t, svg, [contenteditable], textarea, .mi > i, .ie, .gi, .fx-ic, #ms-find, #mwbar > button, .mwb-mt > .ic";      // (the slots of ST_JS symbols() are its own)
  const url = {}, on = () => D.classList.contains("mw-kacheln");
  const sym = k => url[k] || (url[k] = 'url("data:image/svg+xml,' + encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" fill="none" ' +
    'stroke="#000" stroke-width="1.7" stroke-linecap="round" stroke-linejoin="round">' + KIC[k] + "</svg>") + '")');
  const rein = s => s.replace(/\uFE0F/g, "");
  function slot(e) {
    if (e.children.length || e.closest(".ks-t")) return;
    const v = rein(e.textContent || "").trim(), k = KIC[v] ? v : ""; if ((e.dataset.ks || "") === k) return;
    if (k) { e.dataset.ks = k; e.style.setProperty("--sym", sym(k)); } else { delete e.dataset.ks; e.style.removeProperty("--sym"); } }
  const RE = /^(\s*)(\S[\uFE0F\u200D\p{Extended_Pictographic}\p{Emoji_Modifier}]*)/u;
  function text(h) {
    if (h.closest(NIE)) return; let n = h;                    // the first text of the heading / button
    while (n && n.nodeType === 1) { if (n !== h && n.matches(NIE + ", " + SLOT)) return;
      n = [...n.childNodes].find(x => x.nodeType === 1 ? (x.textContent || "").trim() || x.matches("svg, img") : x.nodeType === 3 && x.data.trim()); }
    if (!n) return; const m = RE.exec(n.data); if (!m) return; const k = rein(m[2]); if (!KIC[k]) return;
    const e = n.splitText(m[1].length); e.splitText(m[2].length);
    const s = document.createElement("span"); s.className = "ks-t"; s.dataset.kt = m[2]; s.style.setProperty("--sym", sym(k)); e.replaceWith(s); s.append(e);
    const nx = s.nextSibling; if (nx && nx.nodeType === 3 && /^\s/.test(nx.data) && /flex/.test(getComputedStyle(s.parentNode).display)) s.classList.add("k-fl"); }   // (a flex box drops the space)
  function weg(s) { const p = s.parentNode; if (!p) return; s.replaceWith(document.createTextNode(s.textContent)); p.normalize(); }
  function malen(w) {
    const q = (sel, f) => { if (w.matches && w.matches(sel)) f(w); w.querySelectorAll(sel).forEach(f); };
    if (!on()) { q(".ks-t", weg); q(SLOT, e => { if (e.dataset.ks) { delete e.dataset.ks; e.style.removeProperty("--sym"); } }); return; }
    q(".ks-t", s => { if (s.textContent !== s.dataset.kt) weg(s); }); q(SLOT, slot); q(TEXT, text); }
  // a menu of rows (all with symbol and «›») as fields; the last field of a menu fills its row (as ST_JS fields() on the main pages)
  function felder() {
    document.querySelectorAll(":is(#ui, .ui) :is(.u-bl, .u-grid)").forEach(g => {
      const V = [...g.children].filter(x => !x.hidden && x.getClientRects().length), row = g.classList.contains("u-bl"); if (!V.length) return;
      const menu = on() && V.length > 1 && V.every(x => row ? x.matches(".u-row.u-go") && x.querySelector(":scope > .u-ic") : x.matches(".u-tile") && x.querySelector(":scope > .u-ar"));
      if (row && g.classList.contains("k-felder") !== menu) g.classList.toggle("k-felder", menu);
      const c = menu ? getComputedStyle(g).gridTemplateColumns.split(" ").filter(Boolean).length : 0, rest = c ? V.length % c : 0;
      [...g.children].forEach(x => { const n = menu && rest && x === V[V.length - 1] ? c - rest + 1 : 1, v = n > 1 ? String(n) : "";
        if (x.classList.contains("k-breit") !== (n > 1 && n === c)) x.classList.toggle("k-breit", n > 1 && n === c);
        if ((x.dataset.kspan || "") !== v) { if (v) { x.dataset.kspan = v; x.style.setProperty("--k-span", v); } else { delete x.dataset.kspan; x.style.removeProperty("--k-span"); } } }); }); }
  // the short lower line of a field: only data-kurz, the CSS shows it - the long text stays in the page (as ST_JS kurz() on the main pages)
  const KTX = /*KUTX*/{}, LNG = ["en", "de", "fr", "it", "rm"];
  function kurz() { Object.keys(KTX).forEach(k => { const f = document.getElementById(k.slice(2)), s = f && f.matches(".u-tile") && f.querySelector("small"); if (!s) return;
    let l = ""; try { l = localStorage.getItem("mw-lang") || ""; } catch (e) {} const v = on() ? KTX[k][Math.max(0, LNG.indexOf(l || D.lang || "de"))] : "";
    if ((s.dataset.kurz || "") !== v) { if (v) s.dataset.kurz = v; else delete s.dataset.kurz; } const g = s.textContent.trim(); if (v && s.title !== g) s.title = g; }); }
  let fT = 0; const fbald = () => { if (!fT) fT = setTimeout(() => { fT = 0; felder(); kurz(); }, 60); };
  let mo = null;
  function los() { if (!document.body) return; malen(document.body); felder(); kurz(); if (mo || !on()) return;
    mo = new MutationObserver(L => { if (!on()) return; const S = new Set();
      L.forEach(m => { if (m.type === "attributes") return; const t = m.target.nodeType === 1 ? m.target : m.target.parentElement; if (!t || !t.isConnected) return; S.add(t.closest(TEXT + ", " + SLOT) || t); });
      S.forEach(e => { for (let p = e.parentElement; p; p = p.parentElement) if (S.has(p)) return; malen(e); }); fbald(); });
    mo.observe(document.body, {childList: true, subtree: true, characterData: true, attributes: true, attributeFilter: ["hidden"]}); addEventListener("resize", fbald); }
  window.MWKU = {paint: los};
  addEventListener("storage", e => { if (e.key !== "mw-stil") return;
    D.classList.toggle("mw-apple", e.newValue === "kacheln" || (!FREMD && e.newValue === "apple")); D.classList.toggle("mw-kacheln", e.newValue === "kacheln"); los(); });
  new MutationObserver(los).observe(D, {attributes: true, attributeFilter: ["class"]});
  los(); document.addEventListener("DOMContentLoaded", los);
})();
</script>"""


KU_THEMA_JS = ("<script>(function(){try{var g=function(k){return localStorage.getItem(k)};if(g('mw-stil')==='kacheln'&&g('mw-theme')==='light'&&g('mw-night')!=='1')"
               "document.body.classList.add('light');}catch(e){}})();</script>")


def ku_kurz(html):
    """the short texts only for the fields this page really has: a field only for the administrator («Verstecktes im Kanal») or the family
    must not be named on the page of somebody else (werkzeuge/versteck_test.py)"""
    return {k: v for k, v in KU_TX.items() if '"%s"' % k[2:] in html}


def ku_look(html, thema=False):
    """the style «Kacheln» into a finished page (a main page: only the symbols of headings and buttons); twice = once.
    thema: a page without a script of its own for light / dark (error help, phone radio)"""
    if not isinstance(html, str) or "</head>" not in html or "</body>" not in html or 'id="ku-css"' in html:
        return html
    fremd, haupt = "mw-kacheln" not in html.split("</head>", 1)[0], 'id="st-kcss"' in html
    head = (KU_HEAD_JS if fremd else "") + ("" if 'id="st-css"' in html else ST_CSS) + ("" if haupt else KA_CSS) + KU_CSS
    js = KU_JS.replace("/*KUKIC*/{}", "{}" if haupt else KA_IC_JS.replace("</", "<\\/"), 1).replace("/*KUEX*/{}", KU_IC_JS.replace("</", "<\\/"), 1)
    js = js.replace("/*KUTX*/{}", json.dumps(ku_kurz(html), ensure_ascii=False).replace("</", "<\\/"), 1)
    js = js.replace("/*KUFREMD*/false", "true" if fremd else "false", 1)
    html = html.replace("</head>", head + "</head>", 1)
    if thema:
        html = html.replace("<body>", "<body>" + KU_THEMA_JS, 1)
    i = html.rfind("</body>")
    return html[:i] + js + html[i:]


# ---- ab hier nur im Programm
def _pf_ku(out, active, page):
    """PAGE_FILTERS: every page except the one with the live picture; /party (550) and «Verstecktes im Kanal» (…zzm) call ku_look themselves,
    after their own look (ui_look / _vk_look), so that «Liste» stays as it is there"""
    return out if active in ("live", "party", "guest") or page is VK_PAGE or page is VK_READ_PAGE else ku_look(out)


PAGE_FILTERS.append(_pf_ku)


def ku_selftest():
    """only once; «Liste» and «Klassisch» untouched (every rule under .mw-kacheln, the class only with kacheln); nothing blurred; symbols complete"""
    p = "<html><head></head><body><main></main></body></html>"
    q = ku_look(p)
    assert q.count('id="ku-css"') == 1 and q.count('id="ku-js"') == 1 and q.count('id="st-css"') == 1 and ku_look(q) == q, "639zzzzzzzzzzzzzvb: parts missing / twice"
    assert "==='kacheln')document" in q.split("</head>", 1)[0] and "FREMD = true" in q, "639zzzzzzzzzzzzzvb: a page without «Liste» stays as it is there"
    u = ku_look(ui_look(p))
    assert u.count('id="st-css"') == 1 and "FREMD = false" in u and KU_HEAD_JS not in u, "639zzzzzzzzzzzzzvb: a page with «Liste» keeps its own head"
    assert _pf_ku(p, "live", WEB_PAGE) == p and _pf_ku(p, "guest", None) == p, "639zzzzzzzzzzzzzvb: the live picture and guests stay"
    css = re.sub(r"/\*.*?\*/", "", KU_CSS.split("\n", 1)[1].rsplit("</style>", 1)[0], flags=re.S)
    for sel in re.findall(r"([^{}]+)\{", re.sub(r"@media\([^{]*\)\{", "", css)):
        assert sel.strip().startswith("html.mw-apple.mw-kacheln"), "639zzzzzzzzzzzzzvb: a rule outside of «Kacheln»: " + sel.strip()[:80]
    assert "blur(" not in css and "rgba(" not in css, "639zzzzzzzzzzzzzvb: plain surfaces only"
    assert KU_TX and all(len(v) == 5 and all(v) for v in KU_TX.values()) and "/*KUTX*/" not in q, "639zzzzzzzzzzzzzvb: short texts in five languages"
    assert "tz-versteck" not in q and set(ku_kurz('<a id="tz-pack">')) == {"k:tz-pack"}, "639zzzzzzzzzzzzzvb: short texts only for the fields of the page"
    a, b = json.loads(KA_IC_JS), json.loads(KU_IC_JS)
    assert not set(a) & set(b) and all(v[1:] in a or v[1:] in b for v in b.values() if v[0] == "="), "639zzzzzzzzzzzzzvb: a symbol twice or without a drawing"
    return "%d line symbols, sub-pages follow the style" % (len(a) + len(b))


SELFTEST_EXTRA.append(("Style tiles on the sub-pages (639zzzzzzzzzzzzzvb)", ku_selftest))
