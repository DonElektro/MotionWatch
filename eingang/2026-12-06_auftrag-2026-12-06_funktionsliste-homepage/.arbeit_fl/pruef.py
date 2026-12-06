#!/usr/bin/env python3
"""Check copy of the new page for headless Chromium (--dump-dom): clicks through «Alle Funktionen», writes the result in <pre id=t-out>.
Only for the test: an RM button (rest of the page falls back to German) to see the Romansh lines."""
import os, sys
H = os.path.dirname(os.path.abspath(__file__))
name = sys.argv[1] if len(sys.argv) > 1 else "neue_seite.html"
h = open(os.path.join(H, name), encoding="utf-8").read()
HEAD = """<script>window.__E = []; addEventListener("error", e => __E.push(String(e.message))); addEventListener("unhandledrejection", e => __E.push("rej " + e.reason));</script>"""
T = r"""<script>
(() => {
const $ = s => document.querySelector(s), w = ms => new Promise(r => setTimeout(r, ms));
function st() {
  const d = [...document.querySelectorAll("#af-body .afs")], lis = [...document.querySelectorAll("#af-body .afs li")];
  const nw = document.querySelector("#af-body .af-new");
  return {groups: d.length, details: document.querySelectorAll("#af-body details.afs").length, open: d.filter(x => x.open).length, hidden: d.filter(x => x.hidden).length,
    li: lis.length, vis: lis.filter(l => !l.hidden).length, sum: d.reduce((a, x) => a + parseInt(x.querySelector("h3 small").textContent), 0),
    neu: document.querySelectorAll("#af-body .af-new").length, big: ($("#af-sub .af-big") || {}).textContent, sub: $("#af-sub").textContent,
    tile: $("#af-cnt").textContent, first: lis[0] && lis[0].textContent, firstNew: nw ? nw.parentNode.textContent : "",
    g1: d[0] && d[0].querySelector("summary").textContent, g4: d[3] && d[3].querySelector("summary").textContent, all: ($("#af-all") || {}).textContent, tap: ($(".af-tap") || {}).textContent,
    qn: $("#af-qn").textContent, lang: document.documentElement.lang, link: $("#af-open").textContent, fine: ($(".af-fine") || {}).textContent,
    sw: document.documentElement.scrollWidth, dlgw: Math.round($(".af-dlg").getBoundingClientRect().width)};
}
async function run() {
  const R = {};
  try {
    $("#af-tile").click(); await w(400); R.start = st();
    $("#afs-kopf > summary").click(); await w(100); R.kopfOpen = $("#afs-kopf").open; R.afterClick = st();
    $("#af-all").click(); await w(100); R.allOpen = st();
    $("#af-all").click(); await w(100); R.allShut = st();
    $("#afs-kopf > summary").click(); await w(100);
    const q = $("#af-q"); q.value = "gopro"; q.dispatchEvent(new Event("input")); await w(100); R.search = st();
    R.mark = $("#af-body mark") ? $("#af-body mark").textContent : "";
    q.value = ""; q.dispatchEvent(new Event("input")); await w(100); R.cleared = st(); R.kopfAfter = $("#afs-kopf").open;
    $('#af-jump a[href="#afs-hilfe"]').click(); await w(400); R.jump = $("#afs-hilfe").open; R.scroll = $("#af-body").scrollTop;
    $(".af-x").click(); await w(200); R.closed = $("#af-ov").hidden;
    for (const l of ["fr", "it", "rm", "en", "de"]) {
      const b = $('.langs button[data-lang=' + l + ']'); if (!b) { R["l_" + l] = "kein Knopf"; continue; }
      b.click(); await w(200); $("#af-tile").click(); await w(300);
      R["l_" + l] = st(); $(".af-x").click(); await w(200);
    }
  } catch (e) { R.ex = String(e && e.stack || e); }
  R.err = window.__E;
  const p = document.createElement("pre"); p.id = "t-out"; p.textContent = JSON.stringify(R); document.body.appendChild(p);
}
addEventListener("load", () => setTimeout(run, 600));
})();
</script>"""
h = h.replace("<head>", "<head>" + HEAD, 1)
h = h.replace("const LANGS = {de: DE, fr: FR, it: IT, en: EN};", "const LANGS = {de: DE, fr: FR, it: IT, en: EN, rm: DE}; MSG.rm = MSG.de;", 1)
h = h.replace('<button type="button" data-lang="en" aria-pressed="false">EN</button>', '<button type="button" data-lang="en" aria-pressed="false">EN</button><button type="button" data-lang="rm" aria-pressed="false">RM</button>', 1)
h = h.replace("</body>", T + "</body>", 1)
open(os.path.join(H, "test_" + name), "w", encoding="utf-8").write(h)
print("test_" + name)

