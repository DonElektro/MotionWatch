#@ MoveEye – Teil 639wm: Karten heben sich ab und «Mehr» als Karten (Besitzer 15.12.2026 23:18) – offene Karte mit 2 px Rahmen in Akzentblau, Titel und ▾ blau, die Zeilen auf einer dunkleren Fläche (8 px Abstand, abgerundet, 3 px blauer Strich links) in Einstellungen, Schutz (Karten ab «Bei Alarm») und den neuen Karten; Mehr › Übersicht ab «Fragen & Assistenten» und Mehr › Werkzeuge: jede Gruppe eine Karte wie die Einstellungen 4.97.1 (Symbol farbig / einfach, Titel, graue Zeile, ▸ / ▾, beim ersten Aufruf zu, gemerkt). «Unterwegs» bleibt Kacheln / Zeilen.
#@ Thema: web, programm
#@ Einstieg: _pf_km() (PAGE_FILTERS: Reiter settings / protect / more, Seite tools), _km_inject(), KM_CSS, KM_JS (window.KMCARDS; 5.1.1 meldet MWBAU «km», 639zzzzzzzzzzz);
#@   Programmtext in der ZIP (KM_PY, zd_exec); braucht wkBind (639wa) über _lk_inject (639wl)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/karten_mehr_test.py, werkzeuge/ruhig_zeigen_test.py
#@ Entscheide: (1) «Variante A + C» (Besitzer 15.12.2026 am Beispielbild, Codewort 23:18): offene Karte 2 px Rahmen Akzentblau, Titel und ▾
#@   Akzentblau, Inhalt auf einer eine Stufe dunkleren Fläche, 8 px Abstand zum Kartenrand, abgerundet, 3 px blauer Strich links;
#@   geschlossene Karten wie 4.97.1; gilt für Einstellungen, Schutz und Sim. (2) «ich möchte, dass du das auch unter Mehr übernimmst …
#@   aber nur ab dem Bereich Fragen und Assistenten. Also Unterwegs kannst du sein lassen.» (3) «Die Werkzeugleiste» = Mehr › Werkzeuge:
#@   Gruppen als Karten wie (2). Simulator-Reiter und Verlauf nicht ändern; Menüstruktur bleibt (nur Aussehen).
# ----------------------------------------------------------------------------
# Nichts wird entfernt und nichts umgestellt: die Einträge, ids, Links und Abläufe von «Mehr» (525 / 639zzzb more_grouped) und
# «Werkzeuge» (460 TOOLS_PAGE) bleiben; das Skript legt im Browser jede Gruppe in eine Karte (<section class="kmc"> mit <details>):
#   * Mehr › Übersicht: die Gruppen section.mg nach «Unterwegs» und «Spielen» (MORE_GROUPS: ask, help, device; «Weitere» = other)
#     werden zu Karten: Symbol, Gruppentitel (h2.mgh, data-i18n bleibt), graue Zeile = die ersten drei sichtbaren Einträge, ▸ / ▾.
#     «Unterwegs» (travel) bleibt, wie es ist (Besitzer). «Spielen» (play, meist versteckt) steht vor «Fragen & Assistenten» und bleibt.
#   * Mehr › Werkzeuge (/tools): jede Überschrift .tlg mit ihren Zeilen .tli wird eine Karte; die Karte «Volle Leistung» (.tm) bleibt oben.
#     Wird ein Werkzeug ausgewählt (pick, .tli.on), öffnet sich seine Karte (nicht gemerkt).
#   * Zu / auf merkt sich der Browser wie bei den Einstellungen (wkBind, localStorage «mwbau-zu», ids km-… / kt-…); beim ersten Aufruf zu;
#     Drucken / PDF alles offen (639wa).
#   * Ohne ZIP fehlt das alles – die Seiten bleiben wie in 4.98.0.
KM_PY = r'''
# the plain symbols of the group cards (like MWIC of 530 - the pages «Mehr» and «Werkzeuge» do not have that list)
KM_IC = {"💬": '<path d="M4 5h16v11H9l-5 4z"/>',
         "🖨": '<path d="M7 9V3h10v6"/><rect x="3" y="9" width="18" height="8" rx="2"/><path d="M7 14h10v7H7z"/>',
         "🧰": '<rect x="3" y="8" width="18" height="12" rx="2"/><path d="M9 8V5h6v3M3 13h18"/>',
         "📂": '<path d="M3 6h6l2 2h10v11H3z"/>',
         "🌐": '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3c3 3.5 3 14.5 0 18M12 3c-3 3.5-3 14.5 0 18"/>',
         "📶": '<path d="M2 9.5a15 15 0 0 1 20 0M5 13a10 10 0 0 1 14 0M8.5 16.5a5 5 0 0 1 7 0"/><circle cx="12" cy="20" r="1"/>',
         "🔧": '<path d="M14.7 6.3a4 4 0 0 0-5.4 5.2L3 17.8V21h3.2l6.3-6.3a4 4 0 0 0 5.2-5.4l-2.6 2.6-2.5-.6-.6-2.5z"/>',
         "🔋": '<rect x="2" y="7" width="17" height="10" rx="2"/><path d="M22 10v4M6 10v4M10 10v4"/>'}

# (1) the open card stands out («A + C»): settings / protect (639wl .lkc, «Selbstdiagnose» #hcard) and the cards of this part (.kmc)
KM_CSS = (
    ".ms-list section.mg.lkc:has(>details.lkm[open]),body[data-tab=settings] #hcard.lkc[open],.kmc:has(>details[open])"
    "{border-color:var(--acc)!important;box-shadow:inset 0 0 0 1px var(--acc)!important}"
    ".ms-list .lkc details.lkm[open]>summary .lkt>.mgh,body[data-tab=settings] #hcard.lkc[open]>summary .lkt>span:first-child,"
    ".kmc>details[open]>summary .kmt>:first-child{color:var(--acc)!important}"
    ".ms-list .lkc details.lkm[open]>summary::after,body[data-tab=settings] #hcard.lkc[open]>summary::after,.kmc>details[open]>summary::after"
    "{color:var(--acc)!important}"
    ".ms-list .lkc details.lkm[open]>.mgl,.kmc>details[open]>.kmb,body[data-tab=settings] #hcard.lkc[open]>.kmb"
    "{margin:8px!important;border-radius:10px!important;background:var(--field)!important;border:0!important;border-left:3px solid var(--acc)!important;overflow:hidden}"
    "body[data-tab=settings] #hcard.lkc[open]>.kmb{padding:8px 10px}body[data-tab=settings] #hcard.lkc[open]>.kmb>.btns{margin-bottom:0}"
    # the rows keep (nearly) their width on the narrower area: less space inside them (long names, e.g. fr «Sac à dos numérique»)
    ".ms-list .lkc details.lkm[open]>.mgl>.mi,.kmc>details[open]>.kmb>.mi,.kmc>details[open]>.kmb>.tli{padding-left:8px!important;padding-right:6px!important}"
    # (2) / (3) the group cards of «Mehr» and «Werkzeuge»: the look of the settings cards 4.97.1 (639wl LK_CSS)
    "section.kmc{margin:4px 0 0;border:1px solid var(--line);border-radius:14px;background:var(--panel);overflow:hidden;padding:0}"
    "main>section.mg-travel{margin-bottom:14px}"
    "section.kmc>details.wk{margin:0;border-top:0}"
    "section.kmc>details>summary{display:flex;align-items:center;gap:12px;padding:5px 10px 5px 12px;min-height:0;margin:0;cursor:pointer}"
    "section.kmc>details[open]>summary{border-bottom:1px solid var(--line)}"
    ".kmc .gi{display:inline-flex;align-items:center;justify-content:center;flex:none;width:30px;font-size:21px;margin:0}"
    ".kmc .gi .is{display:none;width:22px;height:22px;fill:none;stroke:currentColor;stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;color:var(--mut)}"
    "body.icplain .kmc .gi .ie{display:none}body.icplain .kmc .gi .is{display:inline-block}"
    ".kmc .kmt{flex:1;min-width:0;display:block}"
    ".kmc .kmt>:first-child{display:block;margin:0;font-size:15px;font-weight:700;line-height:1.2;color:var(--txt);white-space:nowrap;overflow:hidden;"
    "text-overflow:ellipsis;letter-spacing:0;text-transform:none}"
    ".kmc .kms{display:block;margin:0;color:var(--mut);font-size:12px;font-weight:400;line-height:1.25;white-space:nowrap;overflow:hidden;"
    "text-overflow:ellipsis;letter-spacing:0;text-transform:none}"
    ".kmc .kmb{border:0;border-radius:0;background:transparent;margin:0}"
    "nav.tlist.kmk{background:none;border:0;padding:0;gap:0}nav.tlist.kmk>.tm{margin-bottom:4px}"
    "nav.tlist.kmk .kmb{display:flex;flex-direction:column;gap:1px;padding:2px 0}\n")

KM_JS = r"""
(function () {
const Q = (s, r) => [...(r || document).querySelectorAll(s)];
const IC = __KMIC__;
const GI = {ask: "💬", help: "🛠", device: "🧰", other: "📂",                       // «Mehr» (MORE_GROUPS of 639zzzb)
  "Network and internet": "🌐", "Wi-Fi": "📶", "Device tests": "🔧", "Power and help": "🔋", "Remote care and diagnosis": "🩺"};   // «Werkzeuge» (460, .tlg)
function gi(e) { const s = document.createElement("span"); s.className = "gi";
  const x = document.createElement("span"); x.className = "ie"; x.textContent = e || "•"; s.appendChild(x);
  if (IC[e]) s.insertAdjacentHTML("beforeend", '<svg class="is" viewBox="0 0 24 24" aria-hidden="true">' + IC[e] + "</svg>");
  return s; }
// one card: <section class="kmc"><details><summary>symbol · title + grey line</summary><div class="kmb">rows</div></details></section>
function card(sec, head, body, id, e) {
  const d = document.createElement("details"), sm = document.createElement("summary"), tt = document.createElement("span"), sub = document.createElement("small");
  tt.className = "kmt"; sub.className = "kms"; tt.append(head, sub); sm.append(gi(e), tt);
  body.classList.add("kmb"); d.dataset.wkq = "1"; if (window.MWSG) d.dataset.wkseite = "1"; d.append(sm, body); sec.appendChild(d); sec.classList.add("kmc");
  window.wkBind(d, id, false); return d; }
const name = r => ((r.querySelector(":scope > span > b, .tln > b, b") || {}).textContent || "").trim();
const shown = r => !r.hidden && r.style.display !== "none";
function subs() {
  Q("section.kmc").forEach(sec => { const sub = sec.querySelector(".kms"); if (!sub) return;
    const ns = Q(".kmb > .mi, .kmb > .tli", sec).filter(shown).map(name).filter(Boolean);
    const tx = ns.slice(0, 3).join(", ") + (ns.length > 3 ? " …" : ""); if (sub.textContent !== tx) sub.textContent = tx; });
  // the tool that is open (pick: .tli.on): open its card - not remembered (data-wkq)
  if (!window.MWSG) Q("nav.tlist.kmk .tli.on").forEach(r => { const d = r.closest("details"); if (d && !d.open) d.open = true; });
}
// (2) «Mehr» › Übersicht: from «Fragen & Assistenten» on (owner: «Unterwegs kannst du sein lassen»)
function more() {
  Q("main > section.mg:not(.kmc)").forEach(sec => { const gid = ([...sec.classList].find(c => /^mg-/.test(c)) || "").slice(3);
    if (!gid || gid === "travel" || gid === "play") return;
    const h = sec.querySelector(":scope > .mgh"), b = sec.querySelector(":scope > .mgl"); if (!h || !b) return;
    card(sec, h, b, "km-" + gid, GI[gid]); });
}
// (3) «Mehr» › Werkzeuge: every heading .tlg with its rows .tli (the card «Volle Leistung» .tm stays on top)
function tools() {
  const L = document.querySelector("nav.tlist"); if (!L || L.classList.contains("kmk")) return;
  Q(":scope > .tlg", L).forEach(h => { const sec = document.createElement("section"), b = document.createElement("div");
    for (let n = h.nextElementSibling; n && !n.classList.contains("tlg") && n.tagName !== "SECTION"; ) { const nx = n.nextElementSibling; b.appendChild(n); n = nx; }
    L.insertBefore(sec, h); const k = h.dataset.i18n || h.textContent.trim(); card(sec, h, b, "kt-" + k.slice(0, 40), GI[k]); });
  L.classList.add("kmk");
}
// «Selbstdiagnose» of the settings (639wl #hcard): its content on the darker area too
function hcard() {
  const hc = document.querySelector("body[data-tab=settings] #hcard.lkc"); if (!hc || hc.querySelector(":scope > .kmb")) return;
  const b = document.createElement("div"); b.className = "kmb"; [...hc.children].filter(c => c.tagName !== "SUMMARY").forEach(c => b.appendChild(c));
  hc.appendChild(b); }
let pend = 0;
function run() { pend = 0; if (!window.wkBind) { if (window.MWBAU) MWBAU.fertig("km"); return; }
  try { document.body.classList.toggle("icplain", localStorage.getItem("mw-icons") === "plain"); } catch (e) {}
  try { more(); tools(); hcard(); subs(); } catch (e) {} if (window.MWBAU) MWBAU.fertig("km"); }   // 639zzzzzzzzzzz: «fertig»
window.KMCARDS = run;
if (window.MWBAU) MWBAU.warte("km");
// 639zzzzzzzzzzz: the folds / cards of 639wl stand («lk») - at once, not 150 ms later (only while the page is hidden)
document.addEventListener("mwbau", e => { if (e.detail === "lk" && document.documentElement.classList.contains("mw-bau")) { clearTimeout(pend); run(); } });
const go = () => { run(); new MutationObserver(() => { if (!pend) { if (window.MWBAU) MWBAU.warte("km", 1); pend = setTimeout(run, 150); } })
  .observe(document.body, {childList: true, subtree: true, attributes: true, attributeFilter: ["hidden", "style", "class"]}); };
if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
})();
""".replace("__KMIC__", json.dumps(KM_IC, ensure_ascii=False))

# the manual (HELP_PAGE 540 + HELP_X): one sentence in the chapter «Schnellstart» (start), after the one about folding (639wl)
_HELP_KM = {
    "de": "<b>Karten:</b> eine offene Karte hat einen blauen Rahmen, ihre Zeilen liegen auf einer dunkleren Fläche. Auch unter Mehr (ab «Fragen & "
          "Assistenten») und Mehr › Werkzeuge ist jede Gruppe eine Karte – antippen klappt sie auf, der Browser merkt es sich.",
    "en": "<b>Cards:</b> an open card has a blue frame, its rows lie on a darker area. Under More (from «Questions & assistants» on) and More › "
          "Tools every group is a card too – tap it to open it, the browser remembers it.",
    "fr": "<b>Cartes :</b> une carte ouverte a un cadre bleu, ses lignes sont sur une surface plus foncée. Sous Plus (à partir de « Questions et "
          "assistants ») et Plus › Outils, chaque groupe est aussi une carte – la toucher l’ouvre, le navigateur s’en souvient.",
    "it": "<b>Schede:</b> una scheda aperta ha una cornice blu, le sue righe stanno su una superficie più scura. Anche in Altro (da «Domande e "
          "assistenti») e Altro › Strumenti ogni gruppo è una scheda – toccarla la apre, il browser se lo ricorda.",
    "rm": "<b>Cartas:</b> ina carta averta ha in rom blau, sias lingias èn sin ina surfatscha pli stgira. Er sut Dapli (a partir da «Dumondas ed "
          "assistents») e Dapli › Utensils è mintga gruppa ina carta – tutgar l’avra, il navigatur sa regorda.",
}


def _help_km(doc, lang):
    i = doc.find('<section id="start"')
    if i < 0 or 'id="start-km"' in doc[i:]:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + '<p id="start-km">' + _HELP_KM[lang] + "</p>" + doc[j:] if j > 0 else doc


_hp_en_km = HELP_PAGE.find('<div lang="en">')
if _hp_en_km > 0:
    HELP_PAGE = _help_km(HELP_PAGE[:_hp_en_km], "de") + _help_km(HELP_PAGE[_hp_en_km:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_km(HELP_X[_L], _L)


def _km_inject(h, active):
    """the cards: for «Mehr» / «Werkzeuge» first the fold building block (639wa / 639wl), then KM_CSS / KM_JS (once)"""
    if "/*KMCARDS*/" in h:
        return h
    if active in ("more", "tools"):
        lk = globals().get("_lk_inject")
        h = lk(h) if lk else h
    add = "<style>" + KM_CSS + "</style>\n<script>/*KMCARDS*/" + KM_JS + "</script>\n"
    if "</head>" in h:
        return h.replace("</head>", add + "</head>", 1)
    return h.replace("</body>", add + "</body>", 1) if "</body>" in h else h
'''
zd_exec(KM_PY and "\n" * 23 + KM_PY, "639wm_karten_mehr.py")   # KM_PY starts on line 24 (after r'''): the line numbers are those of this file


# PAGE_FILTERS (P8b): after 639wl (settings / protect already have their cards); outside the ZIP literal (the list hook stays in the
# main file); without the ZIP _km_inject is missing - the page stays as it is.
def _pf_km(out, active, page):
    fn = globals().get("_km_inject")
    if fn is None or active not in ("settings", "protect", "more", "tools"):
        return out
    return fn(out, active)


PAGE_FILTERS.append(_pf_km)
