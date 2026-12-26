#@ MoveEye – Teil 639zzsa: Fenster «Neu in dieser Version» im Browser – auf jeder Hauptseite (alle Seiten der Reiter und Unterreiter) und bei der Rückkehr in die offene App. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, web
#@ Einstieg: NEWS_JS (newsCheck, früher in WEB_PAGE 530), NEWS_CSS (auch .prt-wiz / .prt-card des Schutz-Assistenten 530), _pf_news() (PAGE_FILTERS)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/neu_in_test.py, werkzeuge/neu_fenster_test.py, werkzeuge/erststart_test.py, werkzeuge/kopf_scroll_test.py, werkzeuge/wetter_ch_test.py
#@ Entscheide: «Das Fenster erscheint nach einem Update auf jeder Hauptseite, auch wenn du nur in die offene App zurückkehrst … «Gesehen»
#@   gilt weiter für alle Geräte zusammen.» (Besitzer 25.12.2026 01:49, Codewort); «Später» gilt, bis er die App neu öffnet, nicht mehr bei
#@   jedem Reiterwechsel wieder (Besitzer 25.12.2026 09:26, Codewort); «Hast du auf der Seite schon getippt oder gescrollt, bleibt das Fenster zu.
#@   Es kommt dann auf der nächsten Hauptseite, die du öffnest.» (Besitzer 25.12.2026 17:52, Codewort)
# ----------------------------------------------------------------------------
# Ursache: 5.27.0 zeigte das Fenster nur noch auf Live. Ein Update startet man aber unter Einstellungen, und die Seite lädt danach genau dort
# neu; eine offene App prüfte bei der Rückkehr gar nicht. Inhalt, ✓ und OK sind unverändert (137, /api/news 550).
#   * «Später» (oder daneben tippen): Ruhe, bis die App neu geöffnet wird (sessionStorage «nws-later» = die Version, nur dieses Fenster des
#     Browsers, das Gerät merkt sich nichts); eine neuere Version zeigt sich trotzdem.
#   * Hauptseite = ihre Adresse steht in den Reitern / Unterreitern oben (nav.nav, nav.subnav). Neue Reiter gehören so von selbst dazu;
#     Unterseiten (/radio, /karte, /tausch …) nicht, «Platz einrichten» (/place) auch nicht, nie in einem Rahmen (639zzzzx).
#   * Eine Adresse mit ?… ist ein gezielter Sprung (?setting=, ?open=): beim Laden nicht zudecken. Ebenso die Seite, auf die eine angetippte
#     Zeile führt (/lastnight ohne ?…; sessionStorage «nws-go», gilt für genau ein Laden).
#   * Rückkehr: 510 fragt schon heute nach der Version, sobald die Seite wieder sichtbar ist, und meldet eine neue als «mw-newver» –
#     hier kommt keine Anfrage dazu. Es wird nie neu geladen; wer gerade tippt oder im Vollbild ist, bekommt das Fenster danach.
#   * Schon getippt, angetippt oder gescrollt (ab dem Laden, bei der Rückkehr in die App neu gezählt): das Fenster bleibt zu, nichts wird
#     gemerkt - es kommt auf der nächsten Hauptseite oder bei der nächsten Rückkehr. Gezählt werden Finger, Maus, Rad und Tasten, nicht das
#     Ereignis «scroll»: ein Anker oder die wiederhergestellte Position rollt die Seite auch.
#   * Gibt es nichts Neues, steht das schon in der Seite (data-n, news_page_state): dann wird nichts gefragt und niemand wartet. Vorher kam der
#     Rundgang auf «Mehr», «Einstellungen» … erst nach der Antwort von /api/news, mitten ins Tippen (grosse Prüfung 25.12.2026).
#   * Immer über die Schlange MWQ (639zzs): nie über der Einrichtung, einem Dialog oder dem Rundgang.
# ----------------------------------------------------------------------------
NEWS_CSS = """<style id="nws-css">
.prt-wiz{position:fixed;inset:0;z-index:90;background:rgba(0,0,0,.6);display:flex;align-items:center;justify-content:center;padding:16px}
.prt-card{background:var(--card,#161b22);border-radius:16px;padding:18px;width:min(420px,100%);display:flex;flex-direction:column;gap:8px;animation:prtin .2s ease-out}
.nws-card{width:min(520px,100%);max-height:86vh;overflow:auto}.nws-card>*{flex:none}.nws-tag,.nws-n{font-size:13px;color:var(--mut)}.nws-card h3{margin:0}.nws-card .nws-tag+h3+.nws-n{margin-top:-4px}.nws-r{display:flex;gap:12px;align-items:flex-start;padding:10px 0;min-height:44px;box-sizing:border-box;color:inherit;text-decoration:none;border-top:1px solid var(--line)}.nws-o{flex:0 0 24px;height:24px;box-sizing:border-box;border:2px solid var(--mut);border-radius:50%;display:flex;align-items:center;justify-content:center;font-size:14px;font-weight:700;line-height:1}.nws-o.on{background:var(--grn);border-color:var(--grn);color:#fff}.nws-t{display:flex;flex-direction:column;gap:3px;min-width:0;font-size:14px;line-height:1.35}.nws-t b{font-size:16px}.nws-t .nws-go{color:var(--acc)}
.nws-s{border-top:1px solid var(--line);padding-top:10px;font-size:14px;line-height:1.35}.nws-s p{margin:4px 0 0;color:var(--mut)}
.nws-old{border-top:1px solid var(--line)}.nws-old>summary{cursor:pointer;min-height:44px;display:flex;align-items:center;gap:10px;font-weight:600;list-style:none}.nws-old>summary::-webkit-details-marker{display:none}.nws-old>summary::after{content:'›';margin-left:auto;font-size:20px;color:var(--mut)}.nws-old[open]>summary::after{transform:rotate(90deg)}.nws-card>button{width:100%;min-height:44px;flex:none}.nws-next{font-size:13px;opacity:.85;display:flex;flex-direction:column;gap:3px}.nws-card h4{margin:6px 0 0}@keyframes prtin{from{transform:scale(.95);opacity:0}to{transform:none;opacity:1}}
</style>"""

NEWS_JS = r"""<script id="nws-js">
(function () {                                       // 639zzsa: «Neu in dieser Version» on every main page
  let went = "";                                       // the tap on a row led here: like ?..., do not cover the page (it comes on the next main page)
  if (window === window.top) try { went = sessionStorage.getItem("nws-go") || ""; sessionStorage.removeItem("nws-go"); } catch (e) {}
  const jump = !!location.search || went === location.pathname, N = (document.currentScript || {dataset: {}}).dataset.n || "1"; let shown = false, held = false, used = false;   // N: 0 nothing new, 1 ask, 2 a brand-new device
  const here = back => { if (window !== window.top || (jump && !back) || /\/place$/.test(location.pathname)) return false;
    return [...document.querySelectorAll("header nav.nav a[href], header nav.subnav a[href]")].some(a => new URL(a.href, location.href).pathname === location.pathname); };
  const later_ = () => { const e = document.activeElement;      // somebody types or looks at the full screen: wait
    return !!e && (e.isContentEditable || e.tagName === "TEXTAREA" || (e.tagName === "INPUT" && !/^(button|submit|reset|checkbox|radio|range|color|file)$/.test(e.type)))
      || !!(document.fullscreenElement || document.webkitFullscreenElement) || /(^| )(videoonly|pv-on)( |$)/.test(document.body.className); };
  // «Hast du auf der Seite schon getippt oder gescrollt, bleibt das Fenster zu» (Besitzer 25.12.2026 17:52): the hands of the user, not «scroll» -
  // an anchor or a restored position scrolls by itself. Counts from the loading of the page, again from the return to the open app.
  const use = e => { if (e.isTrusted && !(e.type === "keydown" && /^(Alt|AltGraph|Control|Meta|Shift|CapsLock)$/.test(e.key || ""))) used = true; };
  const watch = w => { try { ["pointerdown", "touchstart", "wheel", "keydown"].forEach(k => w.addEventListener(k, use, {capture: true, passive: true})); } catch (e) {} };
  const again = () => { used = false; document.querySelectorAll("iframe").forEach(f => watch(f.contentWindow));   // an open sub menu (639zzzzx) is a frame: its taps stay in there
    if (held) { held = false; newsCheck(null, true); } };
  watch(window);
  document.addEventListener("visibilitychange", () => { if (!document.hidden) again(); });
  addEventListener("pageshow", e => { if (e.persisted) again(); });      // back to a kept page (iPhone): no visibilitychange
async function newsCheck(have, back) {               // after an update - what is new (137): a row = a tap opens it and ticks it, for all devices
  const Q = window.MWQ, skip = () => { if (Q) Q.skip("news"); };   // 639zzs: one thing at a time - the news wait for their turn
  if (shown || !here(back)) return skip();
  let r = have; for (let n = 0; !r && n < 2; n++) try { if (n) await new Promise(ok => setTimeout(ok, 3000)); r = await (await fetch("/api/news?lang=" + LANG)).json(); } catch (e) {}   // failed (the device just starts): once more
  if (!r || !r.show) return skip();
  if (r.fresh) { if (r.can) post("/api/news", {seen: true}); return skip(); }   // a brand-new MoveEye: the setup / tour first, no news of a version
  if (!r.can) try { if (localStorage.getItem("nws-ok") === r.version) return skip(); } catch (e) {}   // this user may not tick for all: the OK of this browser
  try { if (sessionStorage.getItem("nws-later") === r.version) return skip(); } catch (e) {}   // «Später»: until the app is opened again
  if (used) { held = true; return skip(); }            // comes on the next main page (or after the return to the app); nothing is remembered as seen
  if (later_()) { setTimeout(() => newsCheck(null, back), 3000); return; }
  if (Q && !Q.is("news")) { Q.add("news", ".nws", () => newsCheck(r, back)); return; }
  if (shown) return;                                   // two checks at the same time (return + new version)
  shown = true;
  const lt = r.lt || {}, ov = el("div", "prt-wiz nws"), c = el("div", "prt-card nws-card"); let busy = false;
  const close = () => ov.remove(), cnt = g => (lt.gesehen || "").replace("{a}", g.rows.filter(x => x.ok).length).replace("{b}", g.rows.length), paint = [];
  const row = x => { const a = el(x.href ? "a" : "div", "nws-r"), o = el("span", "nws-o"), b = el("span", "nws-t");
    if (x.n) b.append(el("b", "", x.n)); b.append(el("span", "", x.t)); if (x.href) b.append(el("span", "nws-go", x.l)); if (x.href || x.ok) a.append(o); a.append(b);
    paint.push(() => { o.classList.toggle("on", x.ok); o.textContent = x.ok ? "✓" : ""; });
    if (x.href) { a.href = x.href; a.onclick = async e => { e.preventDefault(); if (busy) return; busy = true; x.ok = true; paint.forEach(f => f());
      const n = await Promise.race([post("/api/news", {tick: x.id}).catch(() => null), new Promise(ok => setTimeout(ok, 2500))]);   // remembered first, then go
      if (n && n.ok && !n.show) close(); setTimeout(() => { busy = false; }, 1500); try { sessionStorage.setItem("nws-go", new URL(x.href, location.href).pathname); } catch (e) {} typeof newsGo === "function" ? newsGo(x.href) : (location.href = x.href); }; }
    return a; };
  const fill = (box, g) => { g.rows.forEach(x => box.append(row(x)));
    const sm = g.small.filter(Boolean); if (sm.length) { const s = el("div", "nws-s"); if (g.rows.length) s.append(el("b", "", lt.klein)); sm.forEach(x => s.append(el("p", "", x))); box.append(s); } };
  const top = r.groups[0], n0 = el("div", "nws-n"), links = g => g.rows.some(x => x.href);
  c.append(el("div", "nws-tag", "MoveEye " + top.v), el("h3", "", lt.titel)); if (links(top)) { c.append(n0); paint.push(() => { n0.textContent = cnt(top); }); }
  fill(c, top);
  r.groups.slice(1).forEach(g => { const d = el("details", "nws-old"), s = el("summary", "", "MoveEye " + g.v), k = el("span", "nws-n"); d.append(s);
    if (links(g)) { s.append(k); paint.push(() => { k.textContent = cnt(g); }); } fill(d, g); c.append(d); });   // left out versions: folded
  if (r.next && r.next.length) { c.append(el("h4", "", "🔜 " + t("Next in the makeover") + " (" + r.done + "/" + r.total + ")"));
    const nx = el("div", "nws-next"); r.next.forEach(x => nx.appendChild(el("div", "", x.n + ". " + x.t))); c.appendChild(nx); }
  const ok = el("button", "", lt.ok), later = el("button", "sec", lt.spaeter); ok.type = later.type = "button";
  ok.onclick = () => { close(); if (r.can) post("/api/news", {seen: true}); else try { localStorage.setItem("nws-ok", r.version); } catch (e) {} };
  later.onclick = () => { close(); try { sessionStorage.setItem("nws-later", r.version); } catch (e) {} };     // «Später» / beside it: quiet for this visit, nothing counts as seen
  ov.onclick = e => { if (e.target === ov) later.onclick(); };
  c.append(ok, later); paint.forEach(f => f()); ov.appendChild(c); document.body.appendChild(ov);
}
  if (window.MWQ) N === "1" ? MWQ.expect("news") : MWQ.skip("news");      // nothing to show: the tour, the banner … do not wait for an answer
  document.addEventListener("DOMContentLoaded", () => { if (N !== "0" && here()) setTimeout(newsCheck, 700); else if (window.MWQ) MWQ.skip("news"); });
  document.addEventListener("mw-newver", () => {     // 510: another version runs now, this page is still the old one
    document.querySelectorAll(".nws").forEach(e => e.remove());   // the window of the version before: its OK would count for the new one
    shown = held = false; newsCheck(null, true); });
})();
</script>"""


def news_page_state():
    """for the page itself: «0» nothing new (nobody waits), «1» there may be something (the page asks /api/news), «2» a brand-new device"""
    try:
        last = news_last()
        if not last:
            return "2"
        return "1" if CFG.get("news_popup", True) and (_news_vt(last) < _news_vt(APP_VERSION) or _news_notes()) else "0"
    except Exception as e:
        log_quiet("news.page", e)
        return "1"


# PAGE_FILTERS (after 639zzs: the queue stands before it)
def _pf_news(out, active, page):
    """+ 639zzsa: the window «Neu in dieser Version» on every page with the tabs"""
    i = out.find('id="mw-queue"')
    j = out.find("</script>", i) if i >= 0 else -1
    if j < 0 or '<nav class="nav">' not in out or 'id="nws-js"' in out:
        return out
    j += len("</script>")
    return out[:j] + NEWS_CSS + NEWS_JS.replace('id="nws-js"', 'id="nws-js" data-n="%s"' % news_page_state(), 1) + out[j:]


PAGE_FILTERS.append(_pf_news)


def _news_page_selftest():
    main_ = render_page(WEB_PAGE, "settings")
    assert main_.count('id="nws-js"') == 1 == main_.count('id="nws-css"') and main_.find('id="mw-queue"') < main_.find('id="nws-js"'), "639zzsa: once, after the queue"
    assert "async function newsCheck" not in WEB_PAGE and ".prt-wiz{" not in WEB_PAGE, "639zzsa: only one copy"
    assert 'id="nws-js"' in render_page(TOOLS_PAGE if "TOOLS_PAGE" in globals() else MORE_PAGE, "tools"), "639zzsa: other tabs too"
    assert 'id="nws-js"' not in render_page("<html><head></head><body><main></main></body></html>", "guest"), "639zzsa: on a page without tabs"
    cc_ = render_page(CLAUDE_CHAT_PAGE, "more")              # its CSS names «<body>» in a comment: the queue must not land in there
    assert cc_.find("</head>") < cc_.find('id="mw-queue"') < cc_.find('id="nws-css"'), "639zzsa: the queue / the window inside the CSS of /claude"
    alt_ = {k: CFG.get(k) for k in ("news_seen_web", "news_seen_tk", "news_popup")}
    try:
        for seen_, soll_ in (("", "2"), ("5.0.0", "1"), (APP_VERSION, "1" if _news_notes() else "0")):
            CFG.update(news_seen_web=seen_, news_seen_tk=seen_, news_popup=True)
            assert news_page_state() == soll_ and 'id="nws-js" data-n="%s"' % soll_ in render_page(WEB_PAGE, "settings"), "639zzsa: page state after %r" % seen_
        CFG.update(news_seen_web="5.0.0", news_seen_tk="", news_popup=False)
        assert news_page_state() == "0", "639zzsa: switched off, but the page asks"
    finally:
        CFG.update(alt_)
    assert "mw-newver" in HEADER_JS, "639zzsa: 510 does not report a new version"
    return "every page with tabs"


SELFTEST_EXTRA.append(("«Neu in dieser Version» on every main page (639zzsa)", _news_page_selftest))
