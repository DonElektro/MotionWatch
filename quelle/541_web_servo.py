#@ MoveEye – Teil 541: Webseite «Servos» (/servo): Not-Aus / Freigeben, wer den Kopf steuert, Teach-in-Positionen, Diagnose mit Export; dazu Not-Aus und «wer steuert» auf der Live-Seite und der Eintrag unter Mehr → Werkzeuge. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, programm, web
#@ Einstieg: servo_routes() (/servo, /api/servo, /api/servo/export), servo_client(), servo_api_op(), SERVO_PAGE, servo_live_js()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/joystick_klappen_test.py
#@ Entscheide: eine Seite für die Servos, Handy zuerst (Wunsch Besitzer, 2.98.35)
# ----------------------------------------------------------------------------
# 2.98.35 (Wunsch Besitzer): one page for the servos, phone first: (1) state + ⏹ Not-Aus / ✅ Freigeben + who steers the head,
#   a small picture and arrows to drive, (2) the taught points (Teach-in: save, go, rename, order, round, park / home,
#   take over from «Platz einrichten»), (3) diagnosis (counters, fault memory, maintenance hints, export JSON / CSV).
#   Reached from Mehr → Werkzeuge («Servos»), from the live page («📍 Positionen») and the settings section.
# aufr (Konzept-Check): the old «Servo test» of the tools page is the tab «Test» here - ONE entry «Servos» under Werkzeuge
#   (positions, test, diagnosis); the test itself stays servo_test() (300), started through /api/tools {"action": "servo"}.
# The live page (530) only gets a small script at its end (like 537): a red «⏹ Stopp» in the camera controls, a red bar
#   while stopped (with who pressed it and «Freigeben»), the line «Kopf: gesteuert von …» and a short notice when another
#   panel (phone, PC, window, controller, simulator) takes the head. Everything from the usual state poll (st.servo).
# API: GET /api/servo (?diag=1, ?trace=<since>), POST /api/servo {"op": …}, GET /api/servo/export?fmt=json|csv.
#   Not-Aus may be pressed by every role (also a guest) - releasing and teaching only by the administrator.
# ----------------------------------------------------------------------------
def servo_client(request, d=None):
    """(key, label) of the panel that sent this request: device + browser + end of the address (+ user) - a label for
    people, the key (a short hash) for «is it me?»"""
    import hashlib
    try:
        from flask import g
        user = str(getattr(g, "user", "") or "")
    except Exception:
        user = ""
    ua = str(request.headers.get("User-Agent") or "")
    ip = str(request.remote_addr or "?")
    if "Godot" in ua or "MoveEye-Sim" in ua:
        dev = tr("Simulator")
    else:
        dev = ("iPhone" if "iPhone" in ua else "iPad" if "iPad" in ua else "Android" if "Android" in ua else "Mac" if "Macintosh" in ua
               else "Windows-PC" if "Windows" in ua else "Linux-PC" if "Linux" in ua else tr("Browser"))
    br = ("Edge" if "Edg/" in ua else "Firefox" if "Firefox/" in ua else "Chrome" if "Chrome/" in ua or "CriOS" in ua
          else "Safari" if "Safari/" in ua else "")
    where = tr("this computer") if ip.startswith("127.") or ip == "::1" else "…" + (ip.split(".")[-1] if "." in ip else ip[-4:])
    label = dev + (" · " + br if br else "") + f" ({where})" + (" · " + user if user else "")
    if isinstance(d, dict) and d.get("via") == "pad":
        label += " 🎮"
    key = hashlib.sha1((ip + "|" + ua).encode("utf-8", "replace")).hexdigest()[:10]
    return key, label[:60]


def servo_client_state(request, lang=None):
    """the small part for the state poll of every page: stopped? who steers? is it me?"""
    key, label = servo_client(request)
    drv = servo_driver(lang)
    return {"blocked": servo_blocked(), "text": servo_blocked_text(lang), "estop": bool(CFG.get("servo_estop")),
            "estop_by": CFG.get("servo_estop_by") or "", "driver": drv, "me": key, "mine": bool(drv.get("key")) and drv.get("key") == key,
            "me_label": label, "moving": bool(SRV["moving"]), "deg": [round(x, 1) for x in servo_pos_deg()],
            # 2.98.43: «⏹ Stopp» only with a head and when not switched off; (vier) never in the simulation - no real servos then
            "stop_btn": bool(CFG.get("servo_stop_btn", True)) and bool(globals().get("live_has_head", lambda: True)()),
            "sim": bool(CFG.get("sim_on"))}


SERVO_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MoveEye - Servos</title>
<style>
/*BASECSS*/
/* the look comes from the shared parts (639zzzzzzzzzzzzzva, class «ui»); here only what is special for the servos */
.sv-top{position:sticky;top:0;z-index:20;background:var(--bg);padding:8px 0;margin:0}:is(#ui,.ui) .sv-top .u-btn{margin:0;font-size:18px;min-height:56px}
#sv-state,#sv-drv{margin:4px 4px 0}#sv-state .bad{color:var(--red)}
#sv-img{width:100%;aspect-ratio:16/9;object-fit:cover;background:#000;border-radius:14px;display:block;margin:14px 0 0}
.sv-pad{display:grid;grid-template-columns:repeat(3,56px);gap:6px;justify-content:center;margin:12px 0 0}:is(#ui,.ui) .sv-pad button{all:unset;box-sizing:border-box;cursor:pointer;width:56px;height:56px;border-radius:14px;background:var(--u-ic);display:flex;align-items:center;justify-content:center;font-size:20px}
:is(#ui,.ui) .sv-pad button:active{background:var(--acc);color:var(--u-on)}#sv-pos{text-align:center;margin-top:8px}
:is(#ui,.ui) .sv-go{all:unset;box-sizing:border-box;cursor:pointer;margin-left:auto;min-width:44px;min-height:44px;border-radius:10px;background:var(--u-ic);color:var(--acc);display:flex;align-items:center;justify-content:center;flex:none}
:is(#ui,.ui) summary.sv-sum::after{margin-left:0}
.sv-kv{display:grid;grid-template-columns:auto 1fr 1fr;gap:4px 12px;font-size:14px;margin-top:6px}.sv-kv b{font-weight:500}
.sv-f{padding:8px 0;font-size:14px}.sv-f+.sv-f{border-top:.5px solid var(--line)}
</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main class="ui">
  <h2 class="u-h"><span class="u-ic" aria-hidden="true">🎯</span><span data-i18n="Servos">Servos</span></h2>
  <div class="sv-top"><button type="button" class="u-btn u-red" id="sv-estop">⏹ <span data-i18n="Emergency stop">Emergency stop</span></button></div>
  <div id="sv-state" class="u-mut" role="status"></div>
  <div id="sv-drv" class="u-mut"></div>
  <button type="button" class="u-btn" id="sv-release" hidden>✅ <span data-i18n="Release">Release</span></button>
  <div id="sv-tabs"></div>
  <section id="p-teach">
    <img id="sv-img" alt="">
    <div class="sv-pad"><span></span><button type="button" data-d="up">▲</button><span></span>
      <button type="button" data-d="left">◀</button><button type="button" data-d="center">◎</button><button type="button" data-d="right">▶</button>
      <span></span><button type="button" data-d="down">▼</button><span></span></div>
    <div class="u-mut" id="sv-pos"></div>
    <div id="sv-step"></div>
    <label class="u-f"><input type="text" id="sv-name" maxlength="30" data-ph="Name, e.g. «Tent» or «Entrance»"></label>
    <button type="button" class="u-btn" id="sv-add"><span data-i18n="Save position">Save position</span></button>
    <div class="u-bl" id="sv-list"></div>
    <div class="u-bl"><button type="button" class="u-row u-go" id="sv-place"><span class="u-ic" aria-hidden="true">⛺</span><span class="u-t" data-i18n="Take over from «Set up the place»">Take over from «Set up the place»</span></button>
      <details class="u-fold" data-mwb-skip><summary class="u-row u-go"><span class="u-ic" aria-hidden="true">💡</span><span class="u-t" data-i18n="How it works">How it works</span></summary><div class="u-in u-mut" data-i18n="teach-note">teach-note</div></details></div>
  </section>
  <section id="p-test" hidden>
    <div class="u-bl u-pad u-mid"><div class="u-big" data-i18n="Does the head move correctly?">Does the head move correctly?</div><div class="u-mut" data-i18n="Keep fingers and cables away.">Keep fingers and cables away.</div>
      <button type="button" class="u-btn" id="sv-test"><span data-i18n="Start the servo test">Start the servo test</span></button>
      <div class="u-mut" id="sv-tmsg" role="status" style="margin-top:8px"></div><div id="sv-tres" style="text-align:left"></div></div>
    <p class="u-sub" data-i18n="servo-note">servo-note</p>
  </section>
  <section id="p-diag" hidden>
    <div class="u-grid" id="sv-num"></div>
    <div id="sv-hints"></div>
    <div class="u-bl">
      <details class="u-fold" data-mwb-skip><summary class="u-row u-go"><span class="u-ic" aria-hidden="true">📋</span><span class="u-t" data-i18n="Fault memory">Fault memory</span><span class="u-v" id="sv-fv"></span></summary>
        <div class="u-in"><div id="sv-faults"></div><button type="button" class="u-btn u-2" id="sv-clr">🗑 <span data-i18n="Clear fault memory">Clear fault memory</span></button></div></details>
      <details class="u-fold" data-mwb-skip><summary class="u-row u-go"><span class="u-ic" aria-hidden="true">🔢</span><span class="u-t" data-i18n="Counters">Counters</span></summary><div class="u-in" id="sv-cnt"></div></details>
      <button type="button" class="u-row u-go" id="sv-svc"><span class="u-ic" aria-hidden="true">🔧</span><span class="u-t" data-i18n="Maintenance done">Maintenance done</span></button>
      <details class="u-fold" data-mwb-skip><summary class="u-row u-go"><span class="u-ic" aria-hidden="true">⬇️</span><span class="u-t" data-i18n="Export data">Export data</span></summary><div><a class="u-row u-act" href="/api/servo/export?fmt=json" download><span class="u-t">JSON</span></a><a class="u-row u-act" href="/api/servo/export?fmt=csv" download><span class="u-t">CSV</span></a></div></details></div>
  </section>
</main>
<script>
/*COMMON*/
/*SERVODE*/
const SV = {s: null, d: null, timer: 0, img: 0, step: 3, sig: ""};
const E = UI.el;
const tf = (s, o) => t(s).replace(/\{(\w+)\}/g, (m, k) => (o && o[k] != null) ? o[k] : m);
const tab = () => location.hash === "#diag" ? "diag" : location.hash === "#test" ? "test" : "teach";
const LOC = () => ({de: "de-CH", fr: "fr-CH", it: "it-CH", rm: "de-CH"}[LANG] || "en-GB");
const when = s => new Date(s * 1000).toLocaleString(LOC(), {day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit"});
async function op(o) {
  const r = await post("/api/servo", Object.assign({lang: LANG}, o));
  if (!r.ok && r.error) toast("⚠ " + r.error);
  load(); return r;
}
function paintState() {
  const S = SV.s; if (!S) return;
  const b = document.getElementById("sv-state"), stop = S.blocked === "estop" || S.blocked === "fault"; b.textContent = "";
  b.append(E("i", "u-dot" + (stop ? " bad" : S.blocked ? "" : " ok")), E("span", stop ? "bad" : "", S.blocked ? (S.blocked === "estop" ? t("EMERGENCY STOP") : "⚠ " + S.text) : t("Ready - the servos may move")));
  if (S.blocked === "estop") b.append(" · " + tf("pressed by {who}", {who: S.estop_by || "?"}) + " · " + t("Emergency stop - press «Release» to move again"));
  b.append((S.moving ? " · " + t("moving") : "") + " · " + (S.backend || "") + (S.backend_note ? " · ⚠ " + S.backend_note : ""));
  document.getElementById("sv-release").hidden = !stop;
  const d = S.driver || {}, me = S.me || "";
  document.getElementById("sv-drv").textContent = d.kind === "manual" ? "🎮 " + tf("The head is steered by: {who}", {who: d.label}) + (d.key === me ? " (" + t("you") + ")" : "")
    : d.kind === "auto" ? "🤖 " + tf("The head moves by itself: {what}", {what: d.label}) : "";
  document.getElementById("sv-pos").textContent = tf("Pan {p}° · tilt {t}°", {p: S.deg[0], t: S.deg[1]});
}
function paintTeach() {
  const S = SV.s, L = document.getElementById("sv-list"), sig = LANG + JSON.stringify(S.points); if (sig === SV.sig) return; SV.sig = sig;   // (once a second: an open position stays open)
  const open = new Set([...L.querySelectorAll("details[open]")].map(x => x.dataset.i)); L.textContent = "";
  if (!S.points.length) L.appendChild(E("div", "u-pad u-mut", t("No positions yet: drive the head with the arrows or the joystick and save.")));
  S.points.forEach((p, k) => {
    const r = E("details", "u-fold"), h = E("summary", "u-row u-go sv-sum"), n = E("span", "u-t", (k + 1) + ". " + (p.name || t("Waypoint") + " " + (k + 1))); r.dataset.i = String(p.i); r.dataset.mwbSkip = "1"; r.open = open.has(r.dataset.i);
    n.appendChild(E("small", "", tf("Pan {p}° · tilt {t}°", {p: p.deg[0], t: p.deg[1]}) + (p.patrol ? " · 🔄 " + t("in the round") : "") + (p.park ? " · 🅿 " + t("parking") : "") + (p.home ? " · 🏠 " + t("home") : "")));
    const go = E("button", "sv-go", "▶"); go.type = "button"; go.title = t("Go"); go.setAttribute("aria-label", t("Go") + ": " + (p.name || k + 1)); go.onclick = e => { e.preventDefault(); op({op: "goto", i: p.i}); };
    h.append(UI.ic("📍"), n, go); r.appendChild(h);
    const sub = E("div");
    const B = (ic, txt, o, ask, on) => { const b = UI.row({ic: ic, t: t(txt), v: on ? "✓" : null, on: () => { if (!ask || confirm(t(ask))) op(Object.assign({i: p.i}, o)); }}); sub.appendChild(b); return b; };
    sub.appendChild(UI.row({ic: "✏️", t: t("Rename"), on: () => { const v = prompt(t("New name"), p.name || ""); if (v !== null) op({op: "rename", i: p.i, value: v}); }}));
    B("⤓", "Store the position of now here", {op: "update"}, "Store the position of now in this point?");
    B("🔄", "in the round", {op: "patrol", value: !p.patrol}, "", p.patrol); B("🅿", "Parking position", {op: "park"}, "", p.park); B("🏠", "Home position", {op: "home"}, "", p.home);
    if (k) B("▲", "Move up", {op: "up"}); if (k < S.points.length - 1) B("▼", "Move down", {op: "down"});
    B("🗑", "Delete", {op: "delete"}, "Delete this position?").classList.add("u-bad");
    r.appendChild(sub); L.appendChild(r);
  });
}
function paintDiag() {
  const D = SV.d; if (!D) return;
  const H = document.getElementById("sv-hints"); H.textContent = "";
  const N = document.getElementById("sv-num"), ax = D.hw.axes, nf = D.faults.reduce((a, f) => a + (f.n || 1), 0); N.textContent = "";
  N.append(UI.num({n: String(nf), t: t("Faults"), color: nf ? "red" : ""}), UI.num({n: String(ax.pan.moves + ax.tilt.moves), t: t("moves")}));
  document.getElementById("sv-fv").textContent = nf || t("empty");
  if (!D.hints.length) H.appendChild(E("p", "u-sub", "✅ " + t("No maintenance hints.")));
  D.hints.forEach(h => H.appendChild(E(h.level === "warn" ? "div" : "p", h.level === "warn" ? "u-warn" : "u-sub", (h.level === "warn" ? "⚠ " : "ℹ ") + h.text)));
  const C = document.getElementById("sv-cnt"); C.textContent = "";
  [["hw", "Real servos"], ["sim", "Simulation"]].forEach(([k, nm]) => {
    const b = D[k]; C.appendChild(E("p", "u-mut", t(nm) + " · " + tf("{h} h switched on", {h: b.on_h})));
    const g = E("div", "sv-kv"); g.append(E("b", "", ""), E("b", "", t("Pan")), E("b", "", t("Tilt")));
    const row = (lab, f) => { g.append(E("span", "u-mut", t(lab)), E("span", "", f(b.axes.pan)), E("span", "", f(b.axes.tilt))); };
    row("travelled", a => a.deg + "° (" + a.turns + " " + t("turns") + ")"); row("moving", a => a.move_h + " h"); row("moves", a => String(a.moves));
    if (k === "hw") row("since maintenance", a => a.service_h + " / " + D.service_h + " h");
    C.appendChild(g);
    if (k === "hw") ["pan", "tilt"].forEach(ax => { const br = E("div"); UI.prog(br, b.axes[ax].service_pct, t(ax === "pan" ? "Pan" : "Tilt")); C.appendChild(br); });
    if (b.uv_min) C.appendChild(E("div", "u-mut", "⚡ " + tf("{n} min with under-voltage", {n: b.uv_min})));
  });
  const F = document.getElementById("sv-faults"); F.textContent = "";
  if (!D.faults.length) F.appendChild(E("div", "u-mut", t("The fault memory is empty.")));
  D.faults.forEach(f => {
    const r = E("div", "sv-f"); r.appendChild(E("span", "", f.level === "error" ? "⛔" : f.level === "warn" ? "⚠" : "ℹ"));
    r.appendChild(document.createTextNode(" " + when(f.last) + " · " + f.what + (f.n > 1 ? " ×" + f.n : "") + (f.sim ? " · " + t("simulation") : "")));
    if (f.text) r.appendChild(E("div", "u-mut", f.text));
    F.appendChild(r);
  });
}
function paintTest(V) {                         // the servo test (300, before: Mehr → Werkzeuge → «Servo test»)
  const R = document.getElementById("sv-tres"); R.textContent = ""; V = V || {steps: []};
  const b = document.getElementById("sv-test"); b.disabled = !!V.running || !!(SV.s && SV.s.blocked);
  document.getElementById("sv-tmsg").textContent = V.running ? t("running…") : V.msg ? (V.msg === "ok" ? "✅ " + t("ok") : "⚠ " + (V.bad || "") + " " + t(V.msg)) : "";
  if ((V.steps || []).length) {
    const g = E("div", "sv-kv"); g.style.gridTemplateColumns = "auto auto auto auto";
    [t("Axis"), t("To"), t("Picture change"), t("Result")].forEach(x => g.appendChild(E("b", "", x)));
    V.steps.forEach(s => g.append(E("span", "", t(s.axis === "pan" ? "Pan" : "Tilt")), E("span", "", s.to + " %"), E("span", "", s.diff == null ? "–" : String(s.diff)),
      E("span", "", s.ok === false ? "⚠ " + t("no change") : (s.ok ? "✅" : "…"))));
    R.appendChild(g);
  }
}
async function load() {
  clearTimeout(SV.timer);
  const tb = tab();
  try { const r = await fetch("/api/servo?lang=" + LANG + (tb === "diag" ? "&diag=1" : ""), {cache: "no-store"}); if (r.ok) { const j = await r.json(); SV.s = j; if (j.diag) SV.d = j.diag; } } catch (e) {}
  let TV = null;
  if (tb === "test") { try { const r = await fetch("/api/tools", {cache: "no-store"}); if (r.ok) TV = (await r.json()).servo; } catch (e) {} }
  ["teach", "test", "diag"].forEach(k => { document.getElementById("p-" + k).hidden = tb !== k; }); TAB(tb);
  if (SV.s) { paintState(); if (tb === "teach") paintTeach(); else if (tb === "diag") paintDiag(); }
  if (tb === "test") paintTest(TV);
  if (tb === "teach" && Date.now() - SV.img > 900) { SV.img = Date.now(); document.getElementById("sv-img").src = "/api/frame.jpg?" + Date.now(); }
  SV.timer = setTimeout(load, tb === "teach" || (TV && TV.running) ? 1000 : 4000);
}
document.querySelectorAll(".sv-pad button").forEach(b => b.onclick = async () => {
  const r = await post("/api/move", {dir: b.dataset.d, step: SV.step, lang: LANG});
  if (!r.ok && r.error) toast("⚠ " + r.error); setTimeout(load, 400);
});
document.getElementById("sv-estop").onclick = () => op({op: "estop"}).then(() => toast("⛔ " + t("EMERGENCY STOP")));
document.getElementById("sv-release").onclick = () => { if (confirm(t("Release the servos? The head may move again (also by itself)."))) op({op: "release"}); };
document.getElementById("sv-add").onclick = async () => { const n = document.getElementById("sv-name"); const r = await op({op: "add", name: n.value}); if (r.ok) { n.value = ""; toast("📍 " + t("Position saved")); } };
document.getElementById("sv-place").onclick = async () => { const r = await op({op: "from_place"}); if (r.ok) toast(tf("{n} positions taken over", {n: r.n})); };
document.getElementById("sv-svc").onclick = () => { if (confirm(t("Maintenance of both servos done? The maintenance counters start again."))) op({op: "service"}); };
document.getElementById("sv-test").onclick = async () => { const r = await post("/api/tools", {action: "servo", lang: LANG}); if (!r.ok && r.error) toast("⚠ " + r.error); setTimeout(load, 500); };
document.getElementById("sv-clr").onclick = () => { if (confirm(t("Clear the fault memory?"))) op({op: "clear_faults"}); };
addEventListener("hashchange", load);
let TAB = () => {};
(async () => { await initAppearance();
  TAB = UI.seg(document.getElementById("sv-tabs"), [["teach", t("Positions")], ["test", t("Test")], ["diag", t("Diagnosis")]], tab(), v => { location.hash = v; }, t("Servos"));
  UI.seg(document.getElementById("sv-step"), [0.5, 1, 3, 10].map(v => [v, v + "°"]), SV.step, v => { SV.step = v; }, t("Step"));
  const hd = document.querySelector("header"), sz = () => { document.querySelector(".sv-top").style.top = (hd && hd.offsetParent && getComputedStyle(hd).position === "sticky" ? hd.offsetHeight : 0) + "px"; }; sz(); if (window.ResizeObserver && hd) new ResizeObserver(sz).observe(hd);
  const n = document.getElementById("sv-name"); n.placeholder = t(n.dataset.ph); load(); })();
</script></body></html>"""

SERVO_PAGE_KEYS = ["Servos", "Does the head move correctly?", "Keep fingers and cables away.", "How it works", "Export data", "Faults", "empty", "Store the position of now here", "Move up", "Move down", "Delete", "Positions", "Diagnosis", "Test", "servo-note", "Start the servo test", "running…", "ok",
                   "Axis", "To", "Picture change", "Result", "no change", "steps without a change of the picture - blocked, at the end or camera not on the head?", "Emergency stop", "Release", "Step", "teach-note",
                   "Name, e.g. «Tent» or «Entrance»", "Save position", "Take over from «Set up the place»", "Counters", "Maintenance done",
                   "Fault memory", "Clear fault memory", "EMERGENCY STOP", "Ready - the servos may move", "pressed by {who}",
                   "Emergency stop - press «Release» to move again", "Pan {p}° · tilt {t}°", "moving", "The head is steered by: {who}", "you",
                   "The head moves by itself: {what}", "No positions yet: drive the head with the arrows or the joystick and save.", "Waypoint",
                   "in the round", "parking", "home", "Go", "Rename", "New name", "Store the position of now in this point?",
                   "Parking position", "Home position", "Delete this position?", "No maintenance hints.", "Real servos", "Simulation",
                   "{h} h switched on", "Pan", "Tilt", "travelled", "turns", "moves", "since maintenance", "{n} min with under-voltage",
                   "The fault memory is empty.", "simulation", "Release the servos? The head may move again (also by itself).",
                   "Position saved", "{n} positions taken over", "Maintenance of both servos done? The maintenance counters start again.",
                   "Clear the fault memory?"]

# ---- the live page (530): Not-Aus, the red bar, who steers - one small script at its end -----------------------------
SERVO_LIVE_JS = r"""<script>
(() => {
  const SD = /*SVLDE*/{};
  const T = s => (LANG === "de" && SD[s]) || (window.LX ? LX(s) : "") || (LANG === "rm" && SD[s]) || s;
  const TF = (s, o) => T(s).replace(/\{(\w+)\}/g, (m, k) => (o && o[k] != null) ? o[k] : m);
  const P = (u, b) => fetch(u, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(b || {})}).then(r => r.json()).catch(() => ({ok: false}));
  const msg = m => { if (typeof toast === "function") toast(m); };
  try { if (typeof I18N !== "undefined" && I18N.de) Object.keys(SD).forEach(k => { if (!I18N.de[k]) I18N.de[k] = SD[k]; }); } catch (e) {}   // the controller view (538) too
  let lastN = null, bar = null, line = null;
  function estop() { P("/api/servo", {op: "estop", lang: LANG}).then(r => { msg("⛔ " + T("EMERGENCY STOP")); if (window.servoPoll) window.servoPoll(); }); }
  function release() { if (confirm(T("Release the servos? The head may move again (also by itself)."))) P("/api/servo", {op: "release", lang: LANG}).then(r => { if (!r.ok && r.error) msg("⚠ " + r.error); }); }
  window.servoEstop = estop;
  function build() {
    const side = document.getElementById("ctl-side");
    if (side && !document.getElementById("srv-stop")) {
      const row = document.createElement("div"); row.className = "sr";
      const b = document.createElement("button"); b.type = "button"; b.id = "srv-stop"; b.textContent = "⏹ " + T("Stop");
      b.title = T("Emergency stop"); b.style.cssText = "background:#d1242f;border-color:#d1242f;color:#fff;font-weight:700"; b.onclick = estop;
      const a = document.createElement("button"); a.type = "button"; a.className = "sec"; a.textContent = "📍 " + T("Positions"); a.onclick = () => { location.href = "/servo#teach"; };
      row.append(b, a); side.insertBefore(row, side.firstChild);
    }
    const sp = document.getElementById("spos-txt");
    if (sp && !document.getElementById("srv-drv")) { line = document.createElement("div"); line.id = "srv-drv"; line.className = "mut"; line.style.fontSize = "12px"; sp.after(line); }
    if (!bar) {
      bar = document.createElement("div"); bar.id = "srv-bar"; bar.hidden = true;
      bar.style.cssText = "position:sticky;top:0;z-index:60;display:flex;gap:8px;align-items:center;flex-wrap:wrap;padding:8px 12px;background:#b62324;color:#fff;font-weight:700";
      document.body.insertBefore(bar, document.body.firstChild.nextSibling);
    }
  }
  window.servoPaint = j => {
    const s = (j && j.state && j.state.servo) || null; if (!s) return;
    build();
    if (s.blocked === "estop" || s.blocked === "fault" || s.blocked === "inhibit") {
      bar.textContent = ""; bar.hidden = false;
      const tx = document.createElement("span"); tx.style.flex = "1";
      tx.textContent = s.blocked === "estop" ? "⛔ " + T("EMERGENCY STOP") + " – " + TF("pressed by {who}", {who: s.estop_by || "?"}) : "⚠ " + s.text;
      bar.appendChild(tx);
      if (s.blocked !== "inhibit") { const r = document.createElement("button"); r.type = "button"; r.textContent = "✅ " + T("Release"); r.style.cssText = "background:#fff;color:#b62324;font-weight:700"; r.onclick = release; bar.appendChild(r); }
    } else if (bar) bar.hidden = true;
    const st = document.getElementById("srv-stop"); if (st) { st.disabled = s.blocked === "estop"; st.parentNode.hidden = s.stop_btn === false; st.hidden = !!s.sim; }   // simulation: the real servos are not used
    const d = s.driver || {};
    if (line) line.textContent = d.kind === "manual" ? "🎮 " + TF("The head is steered by: {who}", {who: d.label}) + (s.mine ? " (" + T("you") + ")" : "")
      : d.kind === "auto" ? "🤖 " + TF("The head moves by itself: {what}", {what: d.label}) : "";
    if (lastN !== null && d.n !== lastN && d.kind === "manual" && !s.mine) msg("🎮 " + TF("Now steered by {who}", {who: d.label}));
    lastN = d.n;
  };
})();
</script>"""
SERVO_LIVE_KEYS = ["EMERGENCY STOP", "Release the servos? The head may move again (also by itself).", "Stop", "Emergency stop", "Positions",
                   "pressed by {who}", "Release", "The head is steered by: {who}", "you", "The head moves by itself: {what}", "Now steered by {who}"]
WEB_PAGE = WEB_PAGE.replace("</body>", "<!--SERVOJS--></body>", 1)          # filled by 634 (after the German texts are known)
NAV_OF["servo"] = "more"
# Mehr → Werkzeuge: the one entry «Servos» (460) opens this page (aufr: before a second entry «Servo diagnosis» beside «Servo test»)


def servo_page():
    js = "Object.assign(I18N.de, " + json.dumps({k: DE.get(k, k) for k in SERVO_PAGE_KEYS}, ensure_ascii=False) + ");"
    return render_page(SERVO_PAGE, "servo").replace("/*SERVODE*/", js, 1)


def servo_live_js():
    return SERVO_LIVE_JS.replace("/*SVLDE*/{}", json.dumps({k: DE.get(k, k) for k in SERVO_LIVE_KEYS}, ensure_ascii=False), 1)


def servo_api_op(d, who, admin, lang=None):
    """POST /api/servo -> (reply dict, http code)"""
    o = str(d.get("op") or "")
    if o == "estop":
        servo_estop(who)
        return {"ok": True}, 200
    if not admin:
        return {"ok": False, "error": tr("not allowed", lang)}, 403
    if o == "release":
        ok, err = servo_release(who)
        return {"ok": ok, "error": tr(err, lang) if err else None}, 200 if ok else 409
    if o == "goto":
        ok, err = teach_goto(d.get("i"), who)
        return {"ok": ok, "error": tr(err, lang) if err else None}, 200 if ok else 409
    if o == "add":
        ok, err, i = teach_add(str(d.get("name") or ""), who[1] if isinstance(who, tuple) else who)
        return {"ok": ok, "i": i, "error": tr(err, lang) if err else None}, 200 if ok else 400
    if o in ("rename", "delete", "up", "down", "patrol", "update", "park", "home"):
        ok, err = teach_edit(o, d.get("i"), d.get("value"), who[1] if isinstance(who, tuple) else who)
        return {"ok": ok, "error": tr(err, lang) if err else None}, 200 if ok else 400
    if o == "from_place":
        return {"ok": True, "n": teach_from_place("web")}, 200
    if o == "service":
        servo_diag_service_done(str(d.get("axis") or "") if d.get("axis") in ("pan", "tilt") else "", "web")
        return {"ok": True}, 200
    if o == "clear_faults":
        servo_diag_clear_faults("web")
        return {"ok": True}, 200
    if o == "test_fault":                                  # tests with the simulator only: pretend a fault
        if not CFG.get("sim_on"):
            return {"ok": False, "error": "only in the simulation"}, 400
        k = str(d.get("kind") or "")
        if k == "uv":
            SRV["test_uv"] = bool(d.get("on", True))
        elif k == "i2c":
            for _ in range(3):
                servo_io_error(OSError("test: I2C write failed"))
        elif k == "pca_reset":
            servo_fault("pca_reset", "test")
        else:
            return {"ok": False, "error": "unknown"}, 400
        return {"ok": True}, 200
    return {"ok": False, "error": "unknown"}, 400


def servo_routes(app, reply, body):
    """the addresses (called once by the web server, 550)"""
    from flask import Response, request, g

    @app.route("/servo")
    def servo_web_page():
        return Response(servo_page(), mimetype="text/html", headers={"Cache-Control": "no-store"})

    @app.route("/api/servo", methods=["GET", "POST"])
    def api_servo():
        lang = norm_lang(request.args.get("lang") or CFG.get("lang"))
        if request.method == "POST":
            d = body(); lang = norm_lang(d.get("lang") or lang)
            res, code = servo_api_op(d, servo_client(request, d), getattr(g, "role", "admin") == "admin", lang)
            return reply(res, code)
        out = dict(servo_state(lang), ok=True, points=teach_list(lang), me=servo_client(request)[0], me_label=servo_client(request)[1],
                   sim_head=SIM.get("head") if CFG.get("sim_on") else None)
        if request.args.get("diag") == "1":
            out["diag"] = servo_diag_state(lang)
        if request.args.get("trace") is not None:
            try:
                since = float(request.args.get("trace") or 0)
            except ValueError:
                since = 0.0
            out["trace"] = [x for x in list(SRV["trace"]) if x[0] > since]
        return reply(out)

    @app.route("/api/servo/export")
    def api_servo_export():
        fmt = "csv" if request.args.get("fmt") == "csv" else "json"
        data, mt, fn = servo_diag_export(fmt, norm_lang(request.args.get("lang") or CFG.get("lang")))
        return Response(data, mimetype=mt, headers={"Content-Disposition": f"attachment; filename={fn}", "Cache-Control": "no-store"})
