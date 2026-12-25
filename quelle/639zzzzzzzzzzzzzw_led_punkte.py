#@ MoveEye – Teil 639zzzzzzzzzzzzzw: Farbauswahl der LEDs mit Farbpunkt und Blinkmuster (Besitzer 21.12.2026, Variante B) – in den
#@   21 Auswahlen «Farbe …» der Status-LED (led_col_*) und der Lade-LED (cled_col_*) steht vor dem Namen ein Punkt in der LED-Farbe
#@   (LED_HEX), der so blinkt wie die echte LED in diesem Zustand, und daneben das Muster in Worten («1 Blitz alle 10 s», «atmet» …) –
#@   auch wer Farben schlecht unterscheidet, sieht, was die LED tut. Zuerst nur Webseite (Besitzer 14:23); ab 5.18.0 auch im Pi-Fenster (Teil 639zzzzzzzzzzzzzy, Auftrag 21.12.2026), Sim bleibt.
#@   Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: web, hardware
#@ Einstieg: _pf_ledpunkte() (PAGE_FILTERS), LPK_JS, LPK_MUSTER, lpk_tx()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/led_punkte_test.py, werkzeuge/qr_knoepfe_test.py, lpk_selftest
#@ Entscheide: Variante B «genauso» (Besitzer 21.12.2026 14:20), nur Webseite (14:23), Codewort 14:36 – siehe unten wörtlich
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (21.12.2026, wörtlich):
#   14:17 «bei der Auswahl der Farben der LED Farben möchte ich noch die entsprechende Farbe dazu, wenn jemand farbenblind ist»
#   14:20 «Ich möchte das genauso umgesetzt haben» (Vorschau B: Punkt in der Farbe, Name, «· Muster»; der Punkt blinkt wie die LED)
#   14:23 «Ich will es nur auf der Webseite haben in Simulator und das Pi Fenster lassen wir vorerst wie es ist.» (bewusste Abweichung
#          von Regel 10)
# Umsetzung:
#   * Das Muster hängt am Zustand (an der Auswahl), nicht an der Farbe: wer «blau» statt «orange» wählt, behält «1 Blitz alle 10 s».
#   * Der Punkt liegt über dem linken Rand der Auswahl (die Auswahl bekommt links Platz), das Muster rechts vor dem Pfeil – die
#     Auswahl selbst (ihr Wert, ihre Liste) bleibt unverändert. «Bewegung reduzieren» (html.mwrm): der Punkt blinkt nicht.
#   * Die Blinkzeiten sind die der LEDs (163a / 639zzzzzzzl): Blitz alle 10 s, 2 Blitze, Punkt alle 3 s, atmen ~2,4 s, schnell 3/s.
# ----------------------------------------------------------------------------

# the pattern of every colour choice: key -> pattern (the LED does this in that state)
LPK_MUSTER = {
    "led_col_off": "steady", "led_col_watch": "steady", "led_col_full": "steady", "led_col_seen": "flash2", "led_col_guests": "steady",
    "led_col_light": "flash2", "led_col_rec": "dot3", "led_col_follow": "breathe", "led_col_net": "flash2_10", "led_col_update": "breathe",
    "led_col_listen": "breathe",
    "cled_col_hi": "flash1_10", "cled_col_mid": "flash1_10", "cled_col_low": "flash1_10", "cled_col_crit": "flash1_10",
    "cled_col_solar": "breathe", "cled_col_full": "steady1m", "cled_col_mains": "steady", "cled_col_shutdown": "fast",
    "cled_col_fault1": "alt", "cled_col_fault2": "alt",
}

# texts of the patterns: [en, de, fr, it, rm] (one JSON literal: werkzeuge/bauen.py puts it into the data zip)
LPK_TX_JS = r"""{
"steady": ["steady", "dauernd", "fixe", "fissa", "permanent"],
"steady1m": ["steady, off after 1 min", "dauernd, nach 1 Min. aus", "fixe, éteinte après 1 min", "fissa, spenta dopo 1 min", "permanent, suenter 1 min stizzà"],
"flash1_10": ["1 flash every 10 s", "1 Blitz alle 10 s", "1 éclair toutes les 10 s", "1 lampo ogni 10 s", "1 chametg mintga 10 s"],
"flash2": ["2 flashes", "2 Blitze", "2 éclairs", "2 lampi", "2 chametgs"],
"flash2_10": ["2 flashes every 10 s", "2 Blitze alle 10 s", "2 éclairs toutes les 10 s", "2 lampi ogni 10 s", "2 chametgs mintga 10 s"],
"dot3": ["short dot every 3 s", "kurzer Punkt alle 3 s", "point bref toutes les 3 s", "punto breve ogni 3 s", "punct curt mintga 3 s"],
"breathe": ["breathes", "atmet", "respire", "respira", "respira"],
"fast": ["blinks fast", "blinkt schnell", "clignote vite", "lampeggia veloce", "cligna svelt"],
"alt": ["alternating (fault)", "im Wechsel (Fehler)", "en alternance (erreur)", "alternato (errore)", "en midada (sbagl)"]
}"""
try:
    LPK_TX = json.loads(LPK_TX_JS)
except ValueError:
    LPK_TX = {}


def lpk_tx():
    return {L: {k: v[i] for k, v in LPK_TX.items()} for i, L in enumerate(("en", "de", "fr", "it", "rm"))}


LPK_CSS = r"""<style id="lp-css">
.lp-w{position:relative;display:block;margin-top:4px}
.lp-w>select{padding-left:2.1rem!important;margin-top:0!important}
.lp-d{position:absolute;left:.7rem;top:50%;width:1rem;height:1rem;margin-top:-.5rem;border-radius:50%;pointer-events:none;box-shadow:0 0 0 1px #0006 inset}
.lp-d.off{background:transparent!important;box-shadow:0 0 0 1.5px currentColor inset;opacity:.5}
.lp-m{position:absolute;right:2.2rem;top:50%;transform:translateY(-50%);font-size:.8rem;opacity:.6;pointer-events:none;white-space:nowrap;max-width:55%;overflow:hidden;text-overflow:ellipsis}
.lp-d.breathe{animation:lp-br 2.4s ease-in-out infinite}
.lp-d.flash1_10{animation:lp-f1 10s linear infinite}
.lp-d.flash2,.lp-d.flash2_10{animation:lp-f2 3s linear infinite}
.lp-d.flash2_10{animation-duration:10s}
.lp-d.dot3{animation:lp-dt 3s linear infinite}
.lp-d.fast{animation:lp-fs .33s steps(2) infinite}
.lp-d.alt{animation:lp-fs 1s steps(2) infinite}
.lp-d.steady1m{}
@keyframes lp-br{0%,100%{opacity:1}50%{opacity:.35}}
@keyframes lp-f1{0%,3%{opacity:1}3.1%,100%{opacity:.45}}
@keyframes lp-f2{0%,5%{opacity:1}5.1%,10%{opacity:.45}10.1%,15%{opacity:1}15.1%,100%{opacity:.45}}
@keyframes lp-dt{0%,4%{opacity:1}4.1%,100%{opacity:.45}}
@keyframes lp-fs{0%{opacity:1}100%{opacity:.15}}
html.mwrm .lp-d{animation:none!important}
</style>"""

LPK_JS = r"""<script>
(function(){
  const HEX = /*LPHEX*/{}, MU = /*LPMU*/{}, TX = /*LPTX*/{};
  const L = () => { try { return (typeof LANG !== "undefined" && LANG) || localStorage.getItem("mw-lang") || document.documentElement.lang || "de"; } catch (e) { return "de"; } };
  const tr = k => ((TX[L()] || {})[k]) || ((TX.en || {})[k]) || k;
  function paint(s) {
    const w = s.parentElement; if (!w || !w.classList.contains("lp-w")) return;
    const d = w.querySelector(".lp-d"), m = w.querySelector(".lp-m"), v = s.value, mu = MU[s.dataset.key] || "steady";
    d.style.background = HEX[v] || "#888"; d.className = "lp-d " + (v === "off" ? "off" : mu);
    const tx = v === "off" ? "" : tr(mu); if (m.textContent !== tx) m.textContent = tx;      // only on a change: writing is a mutation too, it kept every observer of the page busy
    if (s.getAttribute("aria-description") !== tx) s.setAttribute("aria-description", tx);
  }
  function go() {
    document.querySelectorAll("select[data-key]").forEach(s => {
      if (!MU[s.dataset.key]) return;
      if (!s.parentElement.classList.contains("lp-w")) {
        const w = document.createElement("span"); w.className = "lp-w";
        const d = document.createElement("span"); d.className = "lp-d"; d.setAttribute("aria-hidden", "true");
        const m = document.createElement("span"); m.className = "lp-m"; m.setAttribute("aria-hidden", "true");
        s.parentNode.insertBefore(w, s); w.append(d, s, m);
        s.addEventListener("change", () => paint(s));
      }
      paint(s);
    });
  }
  if (document.readyState === "loading") document.addEventListener("DOMContentLoaded", go); else go();
  new MutationObserver(() => { if (!go._t) go._t = setTimeout(() => { go._t = 0; go(); }, 120); }).observe(document.documentElement, {childList: true, subtree: true});
  setInterval(go, 2000);                                       // a new value from the Pi, another language
})();
</script>"""


# PAGE_FILTERS (P8b): no wrapper around render_page
def _pf_ledpunkte(out, active, page):
    """+ 639zzzzzzzzzzzzzw: dot + pattern in the LED colour choices (pages that can show the settings)"""
    if "</body>" not in out or '<nav class="nav">' not in out:
        return out
    if not any(page is globals().get(n) for n in ("WEB_PAGE", "MORE_PAGE", "TOOLS_PAGE")):
        return out
    js = LPK_JS.replace("/*LPHEX*/{}", json.dumps(LED_HEX), 1).replace("/*LPMU*/{}", json.dumps(LPK_MUSTER), 1)
    js = js.replace("/*LPTX*/{}", json.dumps(lpk_tx(), ensure_ascii=False).replace("</", "<\\/"), 1)
    i = out.rfind("</body>")
    return out[:i] + LPK_CSS + js + out[i:]


PAGE_FILTERS.append(_pf_ledpunkte)


def lpk_selftest():
    """every colour choice has a pattern, every pattern a text in 5 languages, the script on the settings page"""
    keys = [k for k in DEFAULTS if re.match(r"c?led_col_", k)]
    for k in keys:
        assert k in LPK_MUSTER, "639zzzzzzzzzzzzzw: no pattern for " + k
    assert len(LPK_MUSTER) == 21, "639zzzzzzzzzzzzzw: 21 colour choices (%d)" % len(LPK_MUSTER)
    for m in set(LPK_MUSTER.values()):
        assert len(LPK_TX.get(m, [])) == 5 and all(LPK_TX[m]), "639zzzzzzzzzzzzzw: text " + m
        assert m == "steady" or m == "steady1m" or (".lp-d." + m) in LPK_CSS, "639zzzzzzzzzzzzzw: animation " + m
    for c in LED_COLOURS:
        assert c in LED_HEX, "639zzzzzzzzzzzzzw: colour " + c
    p = render_page(WEB_PAGE, "settings")
    assert p.count('id="lp-css"') == 1 and "/*LPHEX*/" not in p and "/*LPTX*/" not in p, "639zzzzzzzzzzzzzw: script missing / twice"
    return "21 colour choices with dot + pattern, 5 languages"


SELFTEST_EXTRA.append(("LED colour dots (639zzzzzzzzzzzzzw)", lpk_selftest))
