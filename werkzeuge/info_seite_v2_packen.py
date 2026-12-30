#!/usr/bin/env python3
"""Gästeseite v2 (Teil 620a): die neue Seite «MoveEye Gästeseite v2» (HTML, alles eingebettet) in INFO2_HTML_GZ packen – und
wieder auspacken. Die bisherige Seite (v1, Teil 620) packt werkzeuge/info_seite_packen.py.

  python3 werkzeuge/info_seite_v2_packen.py SEITE.html --notiz "4.81.0: …"   # packen (quelle/620a_daten_produktseite_v2.py)
  python3 werkzeuge/info_seite_v2_packen.py --aus SEITE.html                  # die gepackte Seite als Datei
  python3 werkzeuge/info_seite_v2_packen.py --pruefen                         # nur prüfen

Beim Packen kommt dazu, was MoveEye an der Seite braucht (alles idempotent, eine schon vorbereitete Seite bleibt gleich):
  * die neun Bildplätze data-pb="…" müssen da sein (eigene Fotos je Version, Teil 639zzzze) und das Bildplatz-Skript (window.PB),
  * oben im Balken: Sprachwahl (DE · FR · IT · RM · EN) und «✕» (data-mw-exit, Teil 340 macht ihn in MoveEye immer gangbar),
  * «Alle Funktionen» in fünf Sprachen: die Übersetzungen der Liste kommen aus der bisherigen Seite (v1, AFG / AFF, gleiche
    deutsche Einträge - sonst Abbruch),
  * kleine Haken im Skript der Seite: Texte, die das Skript selbst schreibt, laufen über T2() (Wörterbuch INFO2_TX, Teil
    639zzzzea, wird erst auf dem Gerät eingesetzt); beim Sprachwechsel (Ereignis «mw-lang») schreibt die Seite sie neu,
  * Pakete: ab 4.86.1 in v2 selbst (#pakete, Besitzer 13.12.2026); das Anfrage-Formular setzt ab 19.12.2026 MoveEye selbst ein
    (Teil 639zzzzea ersetzt den Link /info/?v=1#kontakt durch das Formular, die Fusszeile ohne Abstimmung) – die gepackte Seite bleibt gleich.
Neue Funktionen in «Alle Funktionen» (ab 30.12.2026): nicht neu packen, sondern eine Zeile in quelle/639zzzzeb_funktionsliste.py –
die gepackte Seite behält den Stand 4.44 (473 Funktionen), --aus zeigt sie ohne die Ergänzung.
gzip ohne Zeitstempel (mtime 0): dieselbe Seite gibt Byte für Byte dasselbe Literal.
"""
import base64, gzip, json, os, re, sys

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import info_seite_packen as v1                                   # noqa: E402  (PB_SCRIPT, die bisherige Seite)

TEIL = os.path.join(REPO, "quelle", "620a_daten_produktseite_v2.py")
SLOTS = ("tag", "nacht", "damals", "jetzt", "live", "app_kamera", "app_live", "app_tagebuch", "zelt")
LIT_RE = re.compile(r'^INFO2_HTML_GZ = \(  # (.*)\n((?:    "[A-Za-z0-9+/=]*"\n)*    "[A-Za-z0-9+/=]*"\))\n', re.M)
KOPF = '''#@ MoveEye – Teil 620a: Daten: Gästeseite v2 (/info/, neue Fassung «MoveEye Gästeseite v2», Besitzer 13.12.2026). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: homepage, programm
#@ Einstieg: INFO2_HTML_GZ (gzip + base64; gelesen von info_html(2), Teil 620; Wörterbuch, Anfrage-Formular und Fusszeile: 639zzzzea)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/gaesteseite_v2_test.py, produktseite_abstimmung_selftest
#@ Entscheide: v2 mit den neuen Bildern fest als Vorlage (Besitzer 13.12.2026); ab 19.12.2026 die einzige Gästeseite auf /info/ und der
#@    Homepage (v1 nur mit dem Schalter im Entwickler, Besitzer 19.12.2026)
# ---- die neue Gästeseite (v2), mit den neuen Bildern des Besitzers als Beispiele (9 Bildplätze data-pb). Gepackt mit
# werkzeuge/info_seite_v2_packen.py (nie von Hand ändern; --aus zum Ansehen). Ein grosses Literal auf oberster Ebene: bauen.py legt
# es in die Zusatz-ZIP. Fehlt die ZIP, ist es leer und /info/ zeigt die bisherige Seite (v1). ----
'''

# the page script: texts the script writes itself go through T2 (MoveEye puts the dictionary in, 639zzzzea)
PATCHES = [
    ("motTx.textContent=s?'Bewegung an':'Bewegung aus'", "motTx.textContent=T2(s?'Bewegung an':'Bewegung aus')"),
    ("osd.textContent={day:'TAG · FARBE',night:'NACHT · INFRAROT',zf:'ZEITFENSTER'}[v];",
     "osd.textContent=T2({day:'TAG · FARBE',night:'NACHT · INFRAROT',zf:'ZEITFENSTER'}[v]);"),
    ("'<span class=\"neu\">neu</span>'", "'<span class=\"neu\">'+esc(T2('neu'))+'</span>'"),
    ("n.textContent=w?`${k} von ${AF.f.length} Funktionen`:`${AF.f.length} Funktionen in ${AF.g.length} Gruppen – tipp auf eine Gruppe`;",
     "n.textContent=w?T2('{k} von {n} Funktionen',{k,n:AF.f.length}):T2('{n} Funktionen in {g} Gruppen – tipp auf eine Gruppe',{n:AF.f.length,g:AF.g.length});"),
    ("cnt.textContent=`Alle ${Math.round(N*(1-Math.pow(1-k,3)))} Funktionen`",
     "cnt.textContent=T2('Alle {n} Funktionen',{n:Math.round(N*(1-Math.pow(1-k,3)))})"),
    ("const lab=`${A.n} · ${animal.conf} %`", "const lab=`${T2(A.n)} · ${animal.conf} %`"),
    ("egg('📷 Nachtsicht entdeckt!',true)", "egg(T2('📷 Nachtsicht entdeckt!'),true)"),
    ("egg('📷 Psst … lang drücken')", "egg(T2('📷 Psst … lang drücken'))"),
    ("egg(`${ic} ${n} von 4 Tieren entdeckt`)", "egg(ic+' '+T2('{n} von 4 Tieren entdeckt',{n}))"),
    ("egg('🏅 Tierforscher! Alle 4 Tiere entdeckt',true)", "egg(T2('🏅 Tierforscher! Alle 4 Tiere entdeckt'),true)"),
    ("egg('🦉 Huhu! Huhu!',true)", "egg(T2('🦉 Huhu! Huhu!'),true)"),
    ("egg(`🦉 Huhu? … (noch ${3-S.owlTaps.length}×)`)", "egg(T2('🦉 Huhu? … (noch {n}×)',{n:3-S.owlTaps.length}))"),
    ("egg('🌌 Nordlicht entdeckt!',true)", "egg(T2('🌌 Nordlicht entdeckt!'),true)"),
    ("egg(`🌙 ${S.moon.length} von 5`)", "egg(T2('🌙 {n} von 5',{n:S.moon.length}))"),
    ('<a href="/info/">Pakete, Preise und Anfrage →</a>', '<a href="/info/?v=1#pakete">Pakete, Preise und Anfrage →</a>'),
    ("ks.querySelector('.ks-val').textContent='Schwenken '+Math.round(px*90)+'° · Neigen '+Math.round(-py*60)+'°'",
     "ks.querySelector('.ks-val').textContent=T2('Schwenken {p}° · Neigen {n}°',{p:Math.round(px*90),n:Math.round(-py*60)})"),
    # owner 13.12.2026: the vote stores what guests give freely
    ("<br>Diese Seite sammelt nichts über dich.</footer>",
     "<br>Diese Seite sammelt nichts über dich – ausser dem, was du freiwillig bei der Abstimmung angibst (ohne Name, ohne IP).</footer>"),
]
# 4.86.1 (Besitzer 13.12.2026, neue Seite abgenommen): keine Easter-Egg-Hinweise mehr, Pakete in v2 selbst - diese Haken dürfen fehlen
OPTIONAL = {"egg('📷 Psst … lang drücken')", "egg(`🦉 Huhu? … (noch ${3-S.owlTaps.length}×)`)", "egg(`🌙 ${S.moon.length} von 5`)",
            '<a href="/info/">Pakete, Preise und Anfrage →</a>'}
# T2 for a page without MoveEye (opened as a file): German
T2_FALLBACK = ("<script>/* MoveEye guest page v2: T2 = the dictionary of MoveEye (639zzzzea); without it German */"
               "window.T2=window.T2||function(s,o){return String(s).replace(/\\{(\\w+)\\}/g,(m,k)=>o&&k in o?o[k]:m)};</script>")
# language choice and ✕ in the bar
BAR_OLD = '<span id="motTx">Bewegung aus</span></button>\n</div>'
BAR_NEW = ('<span id="motTx">Bewegung aus</span></button>\n'
           '  <select class="lng2" id="lng2" aria-label="Sprache / Langue / Lingua / Lingua / Language">'
           '<option value="de">DE</option><option value="fr">FR</option><option value="it">IT</option><option value="rm">RM</option>'
           '<option value="en">EN</option></select>\n'
           '  <button class="tog x2" id="close2" type="button" data-mw-exit aria-label="Schliessen" title="Schliessen">✕</button>\n</div>')
BAR_CSS = ("<style>/* MoveEye: language and close in the bar */"
           ".lng2{border:1px solid var(--line);background:var(--card);color:var(--tx);border-radius:999px;min-height:40px;padding:0 10px;"
           "font:600 14px/1 inherit;cursor:pointer;max-width:72px}"
           ".x2{width:44px;height:44px;padding:0;justify-content:center;font-size:18px}"
           ".toast2{position:fixed;left:50%;bottom:calc(18px + env(safe-area-inset-bottom,0px));transform:translateX(-50%);z-index:60;"
           "background:var(--moon);color:var(--night);font:600 14px/1.3 system-ui;padding:10px 14px;border-radius:12px;max-width:86vw}"
           ".toast2[hidden]{display:none}"
           "@media (max-width:380px){.bar b{font-size:14px}.lng2{padding:0 6px}}</style>")
# at the end of the page script (inside its block): new language = texts of the script anew; ✕ without MoveEye
HOOK = r"""
// MoveEye: new language (event «mw-lang», 639zzzzea) - the texts the script writes, «Alle Funktionen» in the language (v1 data)
document.addEventListener('mw-lang',()=>{const i={de:0,en:1,fr:2,it:3,rm:4}[document.documentElement.lang]||0;
  if(AF.x){AF.g=AF.x.g.map(g=>[g[0],g[1],g[2+i]||g[2]]);AF.f=AF.x.f.map(f=>[f[0],f[1+2*i]||f[1],f[2+2*i]||f[2],f[11]])}
  motTx.textContent=T2(still?'Bewegung an':'Bewegung aus');
  const pv=$$('.seg button').find(b=>b.getAttribute('aria-pressed')==='true');view(pv?pv.dataset.v:'day');
  cnt.textContent=T2('Alle {n} Funktionen',{n:N});if(!sh.hidden&&shB.querySelector('.af'))afInit();});
// ✕: in MoveEye the button «data-mw-exit» is taken over (part 340); without it: back or close
$('#close2').addEventListener('click',()=>{if(window.__mwExit)return;const fs=document.fullscreenElement||document.webkitFullscreenElement;
  if(fs){(document.exitFullscreen||document.webkitExitFullscreen).call(document);return}const before=location.href;
  if(history.length>1)history.back();try{window.close()}catch(e){}
  setTimeout(()=>{if(location.href===before&&!document.hidden){const t=$('#toast2');t.textContent=T2('Zum Schliessen den Tab oder das Fenster schliessen.');t.hidden=false;setTimeout(()=>t.hidden=true,3500)}},450)});
"""
HOOK_AT = "\nsize();addEventListener('resize'"
TOAST = '<div class="toast2" id="toast2" role="status" hidden></div>\n'


def v1_af():
    """AFG / AFF (five languages) of the page v1 (Teil 620)"""
    h = v1.unpack()[0]
    g = re.search(r"^const AFG = (\[.*\]);(?:\s*//.*)?$", h, re.M)
    f = re.search(r"^const AFF = (\[.*\]);(?:\s*//.*)?$", h, re.M)
    if not g or not f:
        sys.exit("AFG / AFF fehlen in der bisherigen Seite (Teil 620)")
    return json.loads(g.group(1)), json.loads(f.group(1))


def prepare(h):
    """the page as MoveEye shows it (idempotent)"""
    i = h.find("</html>")
    if i >= 0:
        h = h[:i + len("</html>")] + "\n"
    for s in SLOTS:
        n = len(re.findall(r'<(?:img|video)\b[^>]*\bdata-pb="%s"' % s, h))
        if n != 1:
            sys.exit("Bildplatz %s: %d × (erwartet 1)" % (s, n))
    if "window.T2=window.T2||" not in h:
        h = h.replace("</head>", T2_FALLBACK + BAR_CSS + "</head>", 1)
    if 'id="lng2"' not in h:
        if h.count(BAR_OLD) != 1:
            sys.exit("Balken der Seite nicht gefunden (Sprachwahl / ✕)")
        h = h.replace(BAR_OLD, BAR_NEW, 1)
    if 'id="toast2"' not in h:
        h = h.replace("<main>", TOAST + "<main>", 1)
    for old, new in PATCHES:
        if new in h:
            continue
        if old in OPTIONAL and old not in h:                    # 4.86.1: the owner took these out of the page (no hints, packages in v2)
            continue
        if h.count(old) != 1:
            sys.exit("Skript-Haken nicht eindeutig: %s (%d ×)" % (old[:60], h.count(old)))
        h = h.replace(old, new, 1)
    if "MoveEye: new language (event «mw-lang»" not in h:
        if h.count(HOOK_AT) != 1:
            sys.exit("Ende des Seiten-Skripts nicht gefunden")
        h = h.replace(HOOK_AT, HOOK + HOOK_AT, 1)
    m = re.search(r'(<script type="application/json" id="af-data">)(.*?)(</script>)', h, re.S)
    if not m:
        sys.exit("af-data fehlt")
    af = json.loads(m.group(2))
    if "x" not in af:
        G, F = v1_af()
        if [g[2] for g in G] != [g[2] for g in af["g"]] or [(f[0], f[1], f[2]) for f in F] != [(f[0], f[1], f[2]) for f in af["f"]]:
            sys.exit("«Alle Funktionen»: v2 und v1 haben nicht dieselben deutschen Einträge - zuerst angleichen")
        af["x"] = {"g": G, "f": F}
        js = json.dumps(af, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
        h = h[:m.start(2)] + js + h[m.end(2):]
    if "window.PB || {}" not in h:
        h = h.replace("</body>", v1.PB_SCRIPT + "</body>", 1)
    return h


def check(h):
    bad = []
    pb = sorted(re.findall(r'<(?:img|video)\b[^>]*\bdata-pb="(\w+)"', h))
    if pb != sorted(SLOTS):
        bad.append("Bildplätze %s" % pb)
    for need, what in (("window.PB || {}", "Bildplatz-Skript"), ('id="lng2"', "Sprachwahl"), ("data-mw-exit", "✕"),
                       ("MoveEye: new language", "Sprach-Haken"), ('#pakete"', "Pakete (in v2 oder Link zu v1)"),
                       ('"x":{"g":', "«Alle Funktionen» fünfsprachig")):
        if need not in h:
            bad.append(what + " fehlt")
    if h.count("</body>") != 1:
        bad.append("%d × </body>" % h.count("</body>"))
    return bad


def unpack(src=None):
    src = src if src is not None else open(TEIL, encoding="utf-8").read()
    m = LIT_RE.search(src)
    if not m:
        sys.exit("INFO2_HTML_GZ in %s nicht gefunden" % TEIL)
    b64 = "".join(re.findall(r'"([A-Za-z0-9+/=]*)"', m.group(2)))
    return gzip.decompress(base64.b64decode(b64)).decode("utf-8"), m


def pack(h, notiz):
    b = base64.b64encode(gzip.compress(h.encode("utf-8"), 9, mtime=0)).decode("ascii")
    rows = [b[i:i + 120] for i in range(0, len(b), 120)]
    if os.path.exists(TEIL):
        src = open(TEIL, encoding="utf-8").read()
        _old, m = unpack(src)
        lit = "INFO2_HTML_GZ = (  # %s\n%s)\n" % (notiz or m.group(1), "\n".join('    "%s"' % r for r in rows))
        out = src[:m.start()] + lit + src[m.end():]
    else:
        out = KOPF + "INFO2_HTML_GZ = (  # %s\n%s)\n" % (notiz or "v2", "\n".join('    "%s"' % r for r in rows))
    open(TEIL, "w", encoding="utf-8").write(out)
    return len(h), len(b)


def main(a):
    if "--aus" in a:
        out = a[a.index("--aus") + 1]
        open(out, "w", encoding="utf-8").write(unpack()[0])
        print("ausgepackt:", out); return 0
    if "--pruefen" in a:
        h = unpack()[0]; bad = check(h)
        print("Seite v2: %d Zeichen" % len(h))
        for x in bad:
            print("FEHLER:", x)
        return 1 if bad else 0
    files = [x for x in a if not x.startswith("--") and (a.index(x) == 0 or a[a.index(x) - 1] != "--notiz")]
    if len(files) != 1:
        print(__doc__); return 2
    notiz = a[a.index("--notiz") + 1] if "--notiz" in a else ""
    h = prepare(open(files[0], encoding="utf-8").read())
    bad = check(h)
    if bad:
        sys.exit("FEHLER: " + "; ".join(bad))
    n, nb = pack(h, notiz)
    print("gepackt: Seite %d Zeichen -> %d Zeichen base64 in %s" % (n, nb, os.path.relpath(TEIL, REPO)))
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
