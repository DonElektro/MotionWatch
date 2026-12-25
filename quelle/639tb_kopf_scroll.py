#@ MoveEye – Teil 639tb: der Kopf fährt beim Scrollen als Ganzes weg und wieder herein (Logo/Version, Reiterleiste, Statusleiste, Unterreiter-Zeile mit Suche). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: web, programm
#@ Einstieg: _pf_kopf_scroll() (in PAGE_FILTERS), KOPF_SCROLL_CSS / KOPF_SCROLL_JS (window.MWKS: show / hide / away)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/kopf_scroll_test.py, werkzeuge/packlisten_test.py
#@ Entscheide: ein Schnitt unter der Unterreiter-Zeile, alles darüber fährt zusammen weg, beim kleinsten Hochscrollen zusammen
#@   zurück, am Seitenanfang immer da (Besitzer 12.12.2026, Variante B; ersetzt die Zeile «hdr-small» von Teil 530); am Seitenende
#@   (letzte 48 px), beim Gummiband und wenn Safari seine Leisten ein-/ausblendet kommt der Kopf nicht (iPad, Besitzer 15.12.2026)

# Fenster weg (Handy, Tablet, Seiten ohne eigene Spalten): der Kopf bleibt «sticky», nur sein «top» fährt auf minus seine Höhe -
#   der Inhalt bewegt sich dabei nicht (kein Springen), er liegt schon unter dem Kopf.
# Spalten weg (Hauptseite am Computer, beide Spalten scrollen selbst): der Kopf fährt mit «margin-top» hinaus, «main» wächst im
#   gleichen Takt um dieselbe Höhe - die Unterkante bleibt stehen.
# Kein «transform» am Kopf: er würde für die Menüs darin (position:fixed) zum Bezugsrahmen.
KOPF_SCROLL_CSS = r"""<style id="mwks-css">
/* 639tb: the whole header (logo, tabs, status line, sub tabs) slides away as ONE block when scrolling down, back on the
   smallest scroll up; always there at the top of the page */
header{transition:top .28s ease,margin-top .28s ease,padding .2s}
body.mwk-away header{top:calc(-1 * var(--mwk-hh,400px) - 16px)}
body.mwk-away-in header{margin-top:calc(-1 * var(--mwk-hh,0px))}
body.mwk-sl main{transition:height .28s ease}
@media(min-width:961px){body.mwk-away-in main{height:100vh;height:100dvh}}
/* things that stood below the header move up with it */
body.mwk-away #srch{top:0}
body.mwk-away #pip[data-c="tr"],body.mwk-away #pip[data-c="tl"]{top:10px}
body.mwk-away .pl-sum{top:0}               /* 4.81.0: the sums of the packing lists (639zzw) follow, no empty gap above them */
#srch,#pip,.pl-sum{transition:top .28s ease}
@media (prefers-reduced-motion:reduce){header,body.mwk-sl main,#srch,#pip,.pl-sum{transition:none!important}}
</style>"""

KOPF_SCROLL_JS = r"""<script>
(function () {
  if (window.MWKS) return;
  const H = document.querySelector("header"), B = document.body, R = document.documentElement;
  if (!H || !B) return;
  let away = false, acc = 0, slT = 0;
  const last = new WeakMap();
  const hh = () => H.offsetHeight;
  const setH = () => R.style.setProperty("--mwk-hh", hh() + "px");
  // 4.80.0: the header grows / shrinks by itself (a new line in the status bar) - the browser then moves the page by the same amount
  // (scroll anchoring); that is no scroll of the user and must not slide the header away (kopf_scroll_test.py was flaky because of it)
  let hPrev = hh(), hD = 0, hT = 0;
  const onSize = () => { const n = hh(); if (n !== hPrev) { hD = n - hPrev; hT = performance.now(); hPrev = n; } setH(); };
  if (window.ResizeObserver) new ResizeObserver(onSize).observe(H);
  addEventListener("resize", setH); setH();
  // 15.12.2026 (owner, iPad: «am Ende blendet sich immer die Kopfzeile ein, die letzten zwei Kacheln erreiche ich nicht»): Safari shows /
  // hides its bars when you scroll - the window gets higher or lower and the browser moves the page by itself; that is no scroll up
  let vH = innerHeight, vT = 0;
  const onVp = () => { const n = window.visualViewport ? Math.round(visualViewport.height) : innerHeight; if (Math.abs(n - vH) > 1) { vH = n; vT = performance.now(); } };
  addEventListener("resize", onVp); if (window.visualViewport) visualViewport.addEventListener("resize", onVp);
  const vis = e => !!e && !e.hidden && e.getClientRects().length > 0 && getComputedStyle(e).display !== "none" && getComputedStyle(e).visibility !== "hidden";
  // never while the header is switched off, the video fills the screen, a menu of the header is open or a field in it has the focus
  const busy = () => B.classList.contains("hdrhidden") || B.classList.contains("videoonly") ||
    (document.activeElement && document.activeElement !== B && H.contains(document.activeElement) && document.activeElement.matches("input,textarea,select")) ||
    ["mwk-pop", "viewmenu"].some(id => vis(document.getElementById(id)));
  const slide = inner => {                       // columns: «main» grows in the same step as the header goes (only during the slide)
    if (!inner) return;
    B.classList.add("mwk-sl"); clearTimeout(slT); slT = setTimeout(() => B.classList.remove("mwk-sl"), 400);
  };
  const show = () => {
    acc = 0; if (!away) return;
    away = false; slide(B.classList.contains("mwk-away-in"));
    B.classList.remove("mwk-away", "mwk-away-in");
  };
  const hide = inner => {
    if (away || busy()) return;
    setH(); away = true; slide(inner);
    B.classList.add("mwk-away"); B.classList.toggle("mwk-away-in", !!inner);
  };
  const onScroll = e => {
    const t = e.target;
    let el, y, max;
    onSize();                                     // 25.12.2026: now, not later - this event may come before the ResizeObserver reports the new header height
    if (t === document || t === R || t === B) { el = R; y = scrollY; max = R.scrollHeight - innerHeight; }
    else if (t.parentElement && t.parentElement.tagName === "MAIN" && t.parentElement.parentElement === B && t.clientHeight > innerHeight * .4) {
      el = t; y = t.scrollTop; max = t.scrollHeight - t.clientHeight;      // computer: a column of the main page scrolls by itself
    } else return;
    // rubber band at the top / the end (iPhone, iPad): not even remembered - before 4.98.0 the way back from the rubber band (end + 40
    // -> end) counted as «scroll up» and brought the header back at the end of the page (owner 15.12.2026)
    if (y < 0 || y > max + 1) return;
    const p = last.has(el) ? last.get(el) : y; last.set(el, y);
    const inner = el !== R;
    if (y <= (inner ? 8 : hh())) { show(); return; }                        // at the top of the page: always there
    const d = y - p;
    if (hD && Math.abs(d - hD) <= 1 && performance.now() - hT < 500 && el === R) { hD = 0; return; }   // the header changed its height
    if (performance.now() - vT < 600) return;                               // Safari's bars changed the window height (see onVp)
    if (inner && B.classList.contains("mwk-sl")) return;                    // a column grows / shrinks with the header: the browser moves it
    // at the end of the page (last 48 px) a small move up is no wish for the header: the browser pulls back (rubber band, bars, a column
    // that grew) - showing it would shorten a column and the end would be out of reach again (owner 15.12.2026, iPad)
    if (d < 0 && max - y <= 48) return;
    if (d < 0) { show(); return; }                                          // the smallest scroll up: everything back
    if (!d) return;
    acc += d;
    if (acc > 12 && max > hh() + 40) hide(inner);
  };
  document.addEventListener("scroll", onScroll, {capture: true, passive: true});
  H.addEventListener("focusin", show);                                      // keyboard: Tab into the header brings it back
  window.MWKS = {show, hide: () => hide(false), get away() { return away; }};
})();
</script>"""


# PAGE_FILTERS (P8b): auf jeder Seite mit dem gemeinsamen Kopf (639t)
def _pf_kopf_scroll(out, active, page):
    """+ 639tb: the header slides away as one block when scrolling down and comes back on the smallest scroll up"""
    if 'id="mwk-css"' not in out or 'id="mwks-css"' in out or "<header" not in out:
        return out
    out = out.replace("</head>", KOPF_SCROLL_CSS + "</head>", 1)
    i = out.rfind("</body>")
    return out[:i] + KOPF_SCROLL_JS + out[i:] if i >= 0 else out + KOPF_SCROLL_JS


PAGE_FILTERS.append(_pf_kopf_scroll)
