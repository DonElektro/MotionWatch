#@ MoveEye – Teil 639zzzzzzzzxt: «Kanex steuert MoveEye», Weg der Webseite (iPhone, iPad, PC; Freigabe moveeye-14, Pakete 1 und 3): neue Belegung für jeden Controller, der kein PS5-Controller ist, auf der Live-Seite und in der Controller-Ansicht; Rad (L1), Belegungsbild (Menu lang), Menüs mit dem Controller bedienen (Menu kurz). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, programm, web
#@ Einstieg: KNW_JS (/kanex/ui.js, window.MWKNX: stand / klick / sperrt / neu), knw_sperrt(path, d) (was der Controller nie auslöst), _knw_routes() (ROUTE_HOOKS), _pf_knw() (PAGE_FILTERS);
#@   Tabellen aus 639zzzzzzzzxs (knx_json); Haken: pvPadSkip / pvHelpHook / pvMenuHook / pvAct / pvOk (538), mwPadNeu (470), MW_FETCH_GUARDS (639zzk), mwLupe.zoom (639zzzl)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/kanex_web_test.py, knw_selftest
#@ Entscheide: Plan moveeye-14 (Besitzer 31.12.2026): neue Belegung für alle Controller ausser dem PS5-Controller, dort wählbar; der Controller schaltet den Schutz nie, auch nicht im Menü;
#@   in Spielen gilt die Belegung des Simulators; Not-Aus der Servos mit Menu + B zusammen 1 s, auch im Menü, lösen nur am Bildschirm (Besitzer 31.12.2026, Nr. moveeye-15)
# ----------------------------------------------------------------------------
# Wie es geht:
#   * Wer liest: ein Controller mit der neuen Belegung (mwPadNeu) gehört diesem Teil; 538 und 470 lassen ihn aus (Listen, keine Hüllen). Sim-Ansicht, Spielrunde und
#     «An PS5» laufen: mwPadNeu = false, dann gilt alles wie bisher. SpaceMouse, Lenkräder und Joysticks sind keine Controller.
#   * Rohwerte: zuerst die Ruhelage messen (0.3 s still), vorher gilt nichts. B6 und B7 ruhen beide um 0.5 = das ist der rechte Stick (Kanex am Laptop mit Firefox); L2 / R2 meldet
#     dieser Browser dann nicht. Eine Taste gilt erst, wenn sie einmal losgelassen gesehen wurde. Menu = B9 oder B17.
#   * Aktionen: nur die Schnelltasten der Live-Seite (530 QS über pvAct / pvOk), /api/stick, /api/move, /api/radio und die Lupe (Zoom); Rechte und Not-Halt prüft der Server.
#   * Menüs: ein Rahmen über den sichtbaren Knöpfen und Zeilen der obersten Ebene (auch Fenster MWFX und ihre Rahmen), A = click(), sonst nichts Eigenes.
#   * Schutz, dreifach: (1) Sperrliste – solche Knöpfe überspringt der Rahmen, (2) am Klick-Weg – nach einem Klick mit dem Controller lässt MW_FETCH_GUARDS 15 s lang (oder bis
#     zur nächsten Berührung) nur Anfragen durch, die in KNW_FREI stehen: was dort fehlt, ist gesperrt, auch alles Neue, (3) dieselbe Tabelle im Server (Kopfzeile X-MW-Pad).
#   * Not-Aus (KNX_ESTOP): Menu und B zusammen KNX_T["estop"] s, egal in welcher Reihenfolge. Solange Menu gehalten ist, macht B nichts anderes; war B dabei, öffnet Menu weder
#     Menü noch Belegung. Die Knöpfe «Lösen» überspringt der Rahmen, die Anfrage dazu lässt weder die Seite noch der Server durch.
#   * Gemerkt pro Gerät: localStorage «mw-kanex» {ps5: neue Belegung am PS5-Controller, andere}. Ohne ZIP fehlt das alles, der Controller geht dann wie früher.
KNW_PY = r'''
_HX_KNW = {   # English (key): Deutsch, Français, Italiano, Rumantsch
    "New button layout": ("Neue Tastenbelegung", "Nouvelles touches", "Nuova disposizione dei tasti", "Nova occupaziun da las tastas"),
    "Show the buttons of the controller": ("Belegung des Controllers zeigen", "Afficher les touches de la manette", "Mostra i tasti del controller", "Mussar las tastas dal controller"),
    "Buttons of the controller": ("Belegung des Controllers", "Touches de la manette", "Tasti del controller", "Tastas dal controller"),
    "Hold Menu: show the buttons": ("Menu halten zeigt die Belegung", "Maintenir Menu : afficher les touches", "Tenere premuto Menu: mostra i tasti", "Tegnair Menu: mussar las tastas"),
    "Choose with the left stick, let go of L1": ("Mit dem linken Stick wählen, L1 loslassen", "Choisir avec le stick gauche, relâcher L1", "Scegliere con lo stick sinistro, rilasciare L1", "Tscherner cun il stick sanester, laschar L1"),
    "Protection, alarm and siren: not with the controller": ("Schutz, Alarm, Sirene: nicht mit dem Controller", "Protection, alarme, sirène : pas avec la manette",
                                                               "Protezione, allarme, sirena: non con il controller", "Protecziun, alarm, sirena: betg cun il controller"),
    "Please tap this with the finger": ("Das bitte mit dem Finger antippen", "À toucher du doigt, s’il te plaît", "Toccalo con il dito, per favore", "Tutgar quai cun il det, per plaschair"),
    "this browser does not report the button": ("dieser Browser meldet die Taste nicht", "ce navigateur ne signale pas la touche", "questo browser non segnala il tasto", "quest browser n’annunzia betg la tasta"),
    "not there": ("nicht angeschlossen", "non connecté", "non collegato", "betg collià"),
    "no loudspeaker": ("kein Lautsprecher", "pas de haut-parleur", "nessun altoparlante", "nagin autpledader"),
    "no head": ("kein Kopf angeschlossen", "pas de tête connectée", "nessuna testa collegata", "nagin chau collià"),
    "only one camera view": ("nur eine Ansicht", "une seule vue", "una sola vista", "mo ina vista"),
    "no sound": ("gerade kein Ton", "pas de son", "nessun suono", "nagin tun"),
    "Emergency stop: the head stands still": ("Not-Aus: der Kopf steht", "Arrêt d’urgence : la tête est immobile", "Arresto d’emergenza: la testa è ferma", "Stop d’urgenza: il chau stat airi"),
    "Release only on the screen": ("Lösen nur am Bildschirm", "Déblocage seulement à l’écran", "Sblocco solo sullo schermo", "Deliberar mo sin il visur"),
    "Emergency stop did not work": ("Not-Aus hat nicht geklappt", "L’arrêt d’urgence n’a pas fonctionné", "L’arresto d’emergenza non ha funzionato", "Il stop d’urgenza n’ha betg funcziunà"),
    "Close": ("Schliessen", "Fermer", "Chiudi", "Serrar"),
}
hx_register(_HX_KNW)
WEB_UI_LOCAL.add("mw-kanex")                                  # per device: which layout the controller of this phone has
VIEW_GET = VIEW_GET + ("/kanex/ui.js",)                       # the script, for every logged-in user (no data in it)

# ---- what a click with the controller may send (everything else is refused, also what later parts add) ----------------------------------
KNW_FREI = (r"^/api/(ansicht|anzeige/ansicht|appearance|battery|blatt|camfov|day|diary|fav|fav/game|folge|follow|fuehrer/(ask|hide|show|stop)|gopro|gps|helper|info|karte(/.*)?|kino|"
            r"lastnight|light|log|lupe|more/order|move|mover|news|pano|pause|power|rec/(fav|prepare)|recordings(/.*)?|stick|time|timeline|tools(/live)?|touren(/.*)?|ui|ui_simple|ui_sync|"
            r"untersuchen|versteck|voll/wetter|vorlesen(/.*)?|warum|webpush|wetter|zeitfenster(/.*)?)$")
# addresses with one field that decides: {path: [field, values that are free]}
KNW_AKT = {"/api/quick": ["action", ["photo", "rec", "patrol"]], "/api/action": ["action", ["center", "patrol"]], "/api/servo": ["op", ["estop"]],
           "/api/sim": ["action", ["padview", "view_in", "pad"]], "/api/radio": ["action", ["play", "stop", "toggle", "volume", "sleep", "bplay", "bstop"]]}
# settings (/api/set, /api/text) that belong to protection, alarm, siren, their messages or what they need to work
KNW_KEY = (r"alarm|siren|protect|escal|tamper|theft|deter|^arm|_arm|armed|^camp|presence|^away_|^back_|^auto_(wait|retry)|^mode|notify|push|ntfy|quiet|^sms|^email|telegram|^msg_|mqtt|^btn_|^xbtn|"
           r"^clap|cled_tap|^refscan|^detection|^det_|^prof_|^obj_|^ai_|night_strict|size_check|^thermal_(source|delta|need|min|person|hot)|^noise|^gps_theft|^sens_|^rf433|^zigbee|^ble_on|tag_missing|"
           r"^sleep_|^eco_on|cam_paused|^sim_|_auto$|audio_out|audio_in|^lock|pin$|password|token|^users|^trusted|autostart|^update|^tunnel|^guest|^net_mode|^hotspot|^relay|"
           r"sensitivity|wind_guard|shadow_|min_area|fusion_|highlight_red|person_sticky|^walk_|speed_consistency|^fp_|^servo_(estop|stop|uv)|^car_|^veh_|^rain_|^wind_|^flipper|^qrk_|^mk_on|^homekit|^ext_|^web_|^public|^sched")
KNW_SEKT = ("sec:Theft protection", "sec:Deterrence", "sec:Notifications", "sec:SMS (LTE stick)", "sec:Presence", "sec:Camping / protection", "sec:Detection", "sec:Detection profile",
            "sec:Reference scan", "sec:Buttons", "sec:Clap switch", "sec:Messages", "sec:Night time", "sec:MQTT / Home Assistant", "sec:Extra sensors", "schedule", "protect", "grp:security")
KNW_SEKT_KEYS = ("Theft protection", "Deterrence", "Notifications", "SMS (LTE stick)", "Presence", "Camping / protection", "Detection", "Detection profile", "Reference scan", "Buttons",
                 "Clap switch", "Messages")
_KNW_FREI_RE, _KNW_KEY_RE = re.compile(KNW_FREI), re.compile(KNW_KEY)


def knw_sperrt(path, d=None):
    """may a click with the controller NOT send this POST? (the same rule as sperrt() of the page)"""
    d = d if isinstance(d, dict) else {}
    if path in ("/api/set", "/api/text"):
        return not d.get("key") or bool(_KNW_KEY_RE.search(str(d["key"])))
    if path in KNW_AKT:
        k, ok = KNW_AKT[path]
        return str(d.get(k)) not in ok or (path == "/api/sim" and ("on" in d or "url" in d))
    return not _KNW_FREI_RE.match(path)


KNW_CSS = r"""
#knx-f{position:fixed;z-index:2147483000;pointer-events:none;box-sizing:border-box;border:3px solid var(--acc,#3b8cff);border-radius:12px;box-shadow:0 0 0 2px rgba(255,255,255,.85),0 0 16px var(--acc,#3b8cff);transition:left .08s,top .08s,width .08s,height .08s}
#knx-f.edit{border-color:#ffd34d;box-shadow:0 0 0 2px rgba(0,0,0,.7),0 0 18px #ffd34d}#knx-f[hidden],#knx-r[hidden],#knx-b[hidden]{display:none!important}
#knx-r{position:fixed;z-index:2147482000;inset:0;display:flex;align-items:center;justify-content:center;pointer-events:none}
#knx-r svg{width:min(88vw,82vh,440px);height:auto;aspect-ratio:1;opacity:.93;font-family:system-ui,sans-serif}
#knx-r path{fill:rgba(12,18,28,.8);stroke:rgba(255,255,255,.28);stroke-width:1.2}#knx-r g.on path{fill:rgba(38,120,72,.72)}#knx-r g.sel path{fill:#2f7fe8;stroke:#fff;stroke-width:2.4}
#knx-r g.na{opacity:.45}#knx-r g.na.sel{opacity:.85}#knx-r g.na.sel path{fill:rgba(96,104,116,.9)}
#knx-r text{fill:#fff;text-anchor:middle}#knx-r circle{fill:rgba(12,18,28,.8);stroke:rgba(255,255,255,.28)}
#knx-b{position:fixed;z-index:2147481000;left:50%;transform:translateX(-50%);bottom:calc(max(10px,env(safe-area-inset-bottom,0px)) + var(--knx-u,0px));box-sizing:border-box;width:min(calc(100vw - 16px),640px);max-height:calc(100vh - 20px);
  transition:opacity .15s;pointer-events:none;color:#fff;background:rgba(10,15,24,.7);-webkit-backdrop-filter:blur(3px);backdrop-filter:blur(3px);border:1px solid rgba(255,255,255,.22);border-radius:16px;padding:8px 10px 10px;font:500 13px/1.25 system-ui,sans-serif}
#knx-b .kt{display:flex;align-items:center;gap:8px;min-height:40px;padding-right:48px;font-weight:700}#knx-b .kt small{font-weight:400;opacity:.75;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
#knx-b .kx:not(#_){position:absolute;top:4px;right:4px;width:44px;height:44px;min-width:44px;min-height:44px;margin:0;padding:0;border:0;border-radius:50%;background:rgba(255,255,255,.14);color:#fff;font-size:20px;line-height:44px;pointer-events:auto;cursor:pointer}
#knx-b .kg{display:grid;grid-template-columns:minmax(0,1fr) minmax(170px,210px) minmax(0,1fr);gap:4px 10px;align-items:center}#knx-b svg{width:100%;height:auto;display:block}
#knx-b .kl{display:flex;flex-direction:column;gap:3px}#knx-b .kl.l .kr{flex-direction:row-reverse;text-align:right}
#knx-b .kr{display:flex;align-items:center;gap:7px;min-height:21px;border-radius:8px;padding:1px 4px}#knx-b .kr b{flex:none;min-width:34px;box-sizing:border-box;text-align:center;border:1px solid rgba(255,255,255,.4);border-radius:7px;padding:1px 5px;font-size:12px}
#knx-b .kr.dn{background:#2f7fe8}#knx-b .kr.na{opacity:.5}#knx-b .kr small{display:block;font-size:11px}
#knx-b svg .t{fill:rgba(255,255,255,.12);stroke:rgba(255,255,255,.6);stroke-width:1.6}#knx-b svg .dn .t,#knx-b svg .t.dn{fill:#2f7fe8;stroke:#fff}#knx-b svg text{fill:#fff;font:700 11px system-ui,sans-serif;text-anchor:middle}
@media(max-width:560px){#knx-b .kg{grid-template-columns:minmax(0,1fr) minmax(0,1fr)}#knx-b .kc{grid-column:1/-1;grid-row:1;width:min(210px,56vw);margin:0 auto}#knx-b .kl.l .kr{flex-direction:row;text-align:left}}
@media(max-height:440px){#knx-b{font-size:12px;line-height:1.15}#knx-b .kt{min-height:30px}#knx-b .kr{min-height:18px;padding:0 4px}}
html:has(#knx-f:not([hidden])) :focus:not(input):not(textarea):not(select){outline:none!important}@media(prefers-reduced-motion:reduce){#knx-f{transition:none}}
@media print{#knx-f,#knx-r,#knx-b{display:none!important}}
"""

KNW_JS = r"""(function () {                                 // 639zzzzzzzzxt: a controller steers MoveEye
  "use strict";
  let oben = window; try { if (window.top !== window && window.top.location.origin === location.origin) oben = window.top; } catch (e) {}
  if (window.MWKNX || oben !== window || !navigator.getGamepads) return;      // the main page also steers the pages in its frames
  const TAB = /*KNXTAB*/{}, TX = /*KNXTX*/{}, FREI = new RegExp(/*KNXFREI*/""), KEY = new RegExp(/*KNXKEY*/""), AKT = /*KNXAKT*/{}, SEKT = /*KNXSEKT*/[];
  const D = document, LIVE = D.body.dataset.tab === "live", LSK = "mw-kanex";
  const L = () => { try { return (typeof LANG !== "undefined" && LANG) || D.documentElement.lang || "de"; } catch (e) { return "de"; } };
  const tr = k => (TX[L()] || {})[k] || (TX.en || {})[k] || k, tab = () => TAB[L()] || TAB.en, C = TAB.en.t;
  const E = (tag, cls, tx) => { const e = D.createElement(tag); if (cls) e.className = cls; if (tx != null) e.textContent = tx; return e; };
  const S = (tag, a, tx) => { const e = D.createElementNS("http://www.w3.org/2000/svg", tag); for (const k in a || {}) e.setAttribute(k, a[k]); if (tx != null) e.textContent = tx; return e; };
  const css = E("style"); css.id = "knx-css"; css.textContent = /*KNXCSS*/""; D.head.append(css);
  // in full screen only what lies inside the full-screen element is visible
  const heim = e => { const h = D.fullscreenElement || D.body; if (e.parentNode !== h) h.append(e); };
  let zuTx = "", zuT = 0; const sag = m => { if (m === zuTx && Date.now() - zuT < 2500) return; zuTx = m; zuT = Date.now(); if (typeof toast === "function") toast(m); else { let q = D.getElementById("knx-s"); if (!q) { q = E("div"); q.id = "knx-s";
    q.style.cssText = "position:fixed;left:50%;bottom:24px;transform:translateX(-50%);z-index:2147483001;background:#111822;color:#fff;border:1px solid #3b8cff;border-radius:12px;padding:10px 14px;font:600 14px system-ui,sans-serif;max-width:90vw;pointer-events:none"; }
    heim(q); q.textContent = m; q.hidden = false; clearTimeout(q.t); q.t = setTimeout(() => { q.hidden = true; }, 2600); } };
  const senden = (u, d) => fetch(u, {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(d)}).then(r => r.json()).catch(() => ({ok: false}));

  // ---- 1. which controller ---------------------------------------------------------------------------------------------------------------
  let W = {ps5: false, andere: true}; try { Object.assign(W, JSON.parse(localStorage.getItem(LSK) || "{}")); } catch (e) {}
  const merken = () => { try { localStorage.setItem(LSK, JSON.stringify(W)); } catch (e) {} };
  const id = g => String((g && g.id) || "");
  const ps5 = g => /dualsense|dualshock|054c/i.test(id(g)) || /^\s*(sony\b.*)?wireless controller/i.test(id(g));
  const pad = g => !!g && !/space ?(mouse|navigator|pilot|explorer)|3dconnexion|256f|joystick|wheel|pedal|throttle/i.test(id(g)) && (!g.buttons || g.buttons.length >= 8);
  const wahl = g => pad(g) && !!W[ps5(g) ? "ps5" : "andere"];
  // a game or «To PS5»: the simulator / the PS5 has the controller, everything as before
  const fremd = () => { try { return !!((window.SIMV && SIMV.open) || (window.mwShutOn && mwShutOn()) || (window.mwPs5 && mwPs5.on && mwPs5.mine)); } catch (e) { return false; } };
  const neu = g => wahl(g) && !fremd();
  window.mwPadNeu = neu;                                       // asked by 470 (raw controller to the simulator)
  if (window.pvPadSkip) pvPadSkip(neu);                        // asked by 538 (controller view)
  const pads = () => { try { return [...navigator.getGamepads()].filter(g => g && g.connected); } catch (e) { return []; } };
  const name = g => id(g).replace(/[(].*?[)]/g, "").replace(/^[0-9a-f]{4}-[0-9a-f]{4}-/i, "").trim().slice(0, 30);

  // ---- 2. raw values -> buttons and sticks; the position of rest is measured first ---------------------------------------------------------
  const IX = {a: 0, b: 1, x: 2, y: 3, l1: 4, r1: 5}, ALT = new Map(), RUHE = 300;
  let ES = {dead: .18, sens: 1, inv: false, swap: false}, esT = 0;                              // the settings of 542 (dead zone …), per device
  function einst() { if (window.MWPad) return MWPad.S; if (Date.now() - esT > 3000) { esT = Date.now(); try { Object.assign(ES, JSON.parse(localStorage.getItem("mw-padset") || "{}")); } catch (e) {} } return ES; }
  function lesen(g, now) {
    let q = ALT.get(g.index); if (!q || q.id !== g.id) { q = {id: g.id, s: null, t: now, da: false, frei: {}, null_: 0}; ALT.set(g.index, q); }
    const B = i => { const b = g.buttons[i]; return b ? (b.value || (b.pressed ? 1 : 0)) : 0; }, X = i => +g.axes[i] || 0;
    const s = [X(0), X(1), X(2), X(3), B(6), B(7)];
    if (!q.da) {                                              // nothing of sticks and triggers counts until all of them stood still
      if (!q.s || s.some((v, i) => Math.abs(v - q.s[i]) > .03)) { q.s = s; q.t = now; }
      else if (now - q.t >= RUHE) { q.da = true; q.r = s.slice(); q.stick = [s[4], s[5]].every(v => v > .35 && v < .65); }     // both around the half: the right stick (Kanex at the laptop, Firefox)
    }
    const o = {l: [0, 0], r: [0, 0], b: {}, l2: 0, r2: 0, trig: !q.stick, name: name(g)};
    const druck = (k, an) => { if (!an) q.frei[k] = true; o.b[k] = !!(an && q.frei[k]); };        // a button counts only after it was seen up once
    for (const k in IX) druck(k, B(IX[k]) > .5);
    druck("start", B(9) > .5 || (!ps5(g) && B(17) > .5));
    if (!q.da) return o;
    if (q.stick && s[4] < .02 && s[5] < .02) { if (!q.null_) q.null_ = now; else if (now - q.null_ > 700) { ALT.delete(g.index); return o; } } else q.null_ = 0;   // they rest at 0 after all: measure again
    const c = einst(), paar = (x, y, rx, ry) => { const k = (v, r) => (Math.abs(r) < .3 ? v - r : v); x = k(x, rx); y = k(y, ry); return [x, y]; };
    // a stick that was held while measuring counts only after it came back to the middle
    const mitte = (n, v) => { if (Math.hypot(v[0], v[1]) < .3) q.frei[n] = true; if (!q.frei[n]) return [0, 0];
      const d = Math.max(.05, Math.min(.5, +c.dead || C.dead)), m = Math.hypot(v[0], v[1]); if (m <= d) return [0, 0]; const f = Math.min(1, (m - d) / (1 - d)) / m; return [v[0] * f, v[1] * f]; };
    o.l = mitte("ls", paar(s[0], s[1], q.r[0], q.r[1]));
    o.r = mitte("rs", q.stick ? paar(s[4] * 2 - 1, s[5] * 2 - 1, q.r[4] * 2 - 1, q.r[5] * 2 - 1) : paar(s[2], s[3], q.r[2], q.r[3]));
    if (!q.stick) [["l2", 4], ["r2", 5]].forEach(([k, i]) => { const r = q.r[i] < .6 ? q.r[i] : 0, v = Math.max(0, (s[i] - r) / (1 - r)); if (v < .15) q.frei[k] = true; o[k] = q.frei[k] ? v : 0; o.b[k] = o[k] > .5; });
    if (c.swap) [o.l, o.r] = [o.r, o.l];
    return o;
  }
  const mag = v => Math.hypot(v[0], v[1]);
  function alle(now) {                                          // all controllers with the new layout as one
    const P = pads().filter(neu); ALT.forEach((q, i) => { if (!P.some(g => g.index === i)) ALT.delete(i); }); if (!P.length) return null;
    const o = {l: [0, 0], r: [0, 0], b: {}, l2: 0, r2: 0, trig: false, name: ""};
    P.forEach(g => { const x = lesen(g, now); if (mag(x.l) > mag(o.l)) o.l = x.l; if (mag(x.r) > mag(o.r)) o.r = x.r; o.l2 = Math.max(o.l2, x.l2); o.r2 = Math.max(o.r2, x.r2);
      o.trig = o.trig || x.trig; o.name = o.name || x.name; for (const k in x.b) o.b[k] = o.b[k] || x.b[k]; });
    return o;
  }

  // ---- 3. actions: only the quick switches of the live page (530), as the bar of 538 does ------------------------------------------------------
  const J = () => { try { return (typeof QSJ !== "undefined" && QSJ) || {}; } catch (e) { return {}; } };
  const ST = () => J().state || {}, kopflos = () => D.body.classList.contains("lv-nohead");
  const QID = {light: "white", ir: "ir", nv: "nv", thermal: "therm", marks: "marks", patrol: "patrol", listen: "listen", photo: "photo", video: "rec", follow: "track", view: "view"};
  const qs = k => { try { return QS.find(q => q.id === QID[k]) || null; } catch (e) { return null; } };
  let funk = {an: false, t: 0};
  const radioFrag = () => { if (Date.now() - funk.t < 1500) return; funk.t = Date.now(); fetch("/api/radio?on=1", {cache: "no-store"}).then(r => r.json()).then(j => { funk.an = !!(j && j.on); if (rad.an) radMalen(); }).catch(() => {}); };
  const an = k => { if (k === "radio") return funk.an; const q = qs(k); try { return !!(q && q.on(J().cfg || {}, ST())); } catch (e) { return false; } };
  function fehlt(k) {                                          // "" = there; else why not (grey field)
    if (k === "radio") return ST().audio && ST().audio.spk ? "" : tr("no loudspeaker");
    if ((k === "patrol" || k === "follow" || k === "head" || k === "head_fine" || k === "center") && kopflos()) return tr("no head");
    if (!QID[k]) return ""; const q = qs(k); if (!q) return tr("not there");
    try { if (window.pvOk ? pvOk(q.id) : !q.ok || q.ok(J().cfg || {}, ST())) return ""; } catch (e) {}
    return k === "view" ? tr("only one camera view") : k === "listen" ? tr("no sound") : tr("not there");
  }
  const titel = k => { const t = tab(), r = t.wheel.find(x => x[0] === k); if (r) return r[2]; const q = t.keys.find(x => x[1] === k); return q ? q[2] : k; };
  function tu(k) {
    const w = fehlt(k); if (w) { sag("⚪ " + titel(k) + ": " + w); return false; }
    if (k === "center") senden("/api/move", {dir: "center", lang: L()});
    else if (k === "radio") senden("/api/radio", {action: "toggle", lang: L()}).then(r => { if (r.ok === false) sag("⚠ " + (r.error || titel(k))); funk.t = 0; radioFrag(); });
    else if (window.pvAct) pvAct(QID[k]);
    letzte = k; return true;
  }
  const tempo = () => { const s = D.getElementById("stick-speed"); return s ? parseFloat(s.value) || 30 : 30; };
  const kopf = {t: 0, still: true}, r3 = v => Math.round(Math.max(-1, Math.min(1, v)) * 1000) / 1000;
  const stick = (x, y) => window.mwStick ? mwStick(x, y, tempo(), {via: "pad"}) : senden("/api/stick", {x: x, y: y, speed: tempo(), via: "pad"});   // moveeye-19: one way for every stick (530)
  function drehen(v, now) {
    if (v[0] || v[1]) { if (now - kopf.t < 100) return; kopf.t = now; kopf.still = false; stick(r3(v[0]), r3(-v[1])); }
    else if (!kopf.still) { kopf.still = true; stick(0, 0); }
  }
  // zoom: the magnifier of the live picture (639zzzl), the only zoom of the camera there is today - also in the controller view
  let zT = 0; function zoom(s, now) { const v = s.r2 - s.l2; if (Math.abs(v) < .15 || !window.mwLupe || !mwLupe.zoom) return; const dt = Math.min(100, now - zT); if (now - zT < 50) return; zT = now; mwLupe.zoom(Math.exp(v * dt / 1000 * 1.4)); }

  // ---- 4. the wheel (L1 held) -----------------------------------------------------------------------------------------------------------------
  const R = E("div"); R.id = "knx-r"; R.hidden = true; R.setAttribute("aria-live", "polite"); const rad = {an: false, sel: -1, t: 0, n: 0}; let radG = [], radM = null;
  function radBau() {
    const V = tab().wheel, n = V.length, s = S("svg", {viewBox: "-180 -180 360 360"}); radG = []; R.textContent = "";
    const pt = (r, a) => (r * Math.sin(a)).toFixed(1) + " " + (-r * Math.cos(a)).toFixed(1);
    V.forEach((f, i) => { const a = 2 * Math.PI * i / n, h = Math.PI / n - .025, g = S("g", {"data-k": f[0]});
      g.append(S("path", {d: "M" + pt(66, a - h) + "L" + pt(174, a - h) + "A174 174 0 0 1 " + pt(174, a + h) + "L" + pt(66, a + h) + "A66 66 0 0 0 " + pt(66, a - h) + "Z"}));
      const x = 124 * Math.sin(a), y = -124 * Math.cos(a), px = Math.min(13, 158 / Math.max(8, f[2].length)); g.append(S("text", {x: x, y: y + 4, "font-size": 27}, f[1]), S("text", {x: x, y: y + 24, "font-size": px.toFixed(1), "font-weight": 600}, f[2])); s.append(g); radG.push(g); });
    radM = S("g"); s.append(S("circle", {r: 60}), radM); R.append(s);
  }
  function zeilen(t, n) { const o = [""]; String(t).split(" ").forEach(w => { const z = o[o.length - 1]; if ((z + " " + w).trim().length > n && z) o.push(w); else o[o.length - 1] = (z + " " + w).trim(); }); return o; }
  function radMalen() {
    const V = tab().wheel; radG.forEach((g, i) => { g.setAttribute("class", (an(V[i][0]) ? "on " : "") + (fehlt(V[i][0]) ? "na " : "") + (i === rad.sel ? "sel" : "")); });
    const k = rad.sel >= 0 ? V[rad.sel] : null, w = k ? fehlt(k[0]) : "", Z = k ? zeilen(k[2], 13).concat(w ? zeilen(w, 17) : []) : zeilen(tr("Choose with the left stick, let go of L1"), 17); radM.textContent = "";
    Z.forEach((z, i) => radM.append(S("text", {x: 0, y: (i - (Z.length - 1) / 2) * 15 + 4, "font-size": k && i < Z.length - (w ? zeilen(w, 17).length : 0) ? 14 : 11.5, "font-weight": k ? 700 : 500}, z)));
  }
  function radAuf() { rad.an = true; rad.sel = -1; rad.t = 0; heim(R); radBau(); R.hidden = false; BB.style.opacity = .15; funk.t = 0; radioFrag(); radMalen(); }
  function radWahl(v, now) { const n = tab().wheel.length; let i = -1; if (mag(v) >= C.wheel_dead) { const a = Math.atan2(v[0], -v[1]); i = ((Math.round(a / (2 * Math.PI / n)) % n) + n) % n; rad.t = now; }
    else if (rad.sel >= 0 && now - rad.t < 120) i = rad.sel;                                     // thumb and finger leave together: the stick springs back a little earlier
    if (i !== rad.sel || now - rad.n > 400) { rad.sel = i; rad.n = now; radMalen(); } }
  function radZu(go) { const i = rad.sel; rad.an = false; rad.sel = -1; R.hidden = true; BB.style.opacity = ""; if (go && i >= 0) tu(tab().wheel[i][0]); }

  // ---- 5. the picture of the buttons (Menu held) ----------------------------------------------------------------------------------------------------
  const BB = E("div"); BB.id = "knx-b"; BB.hidden = true; BB.setAttribute("role", "dialog"); let bbK = "", bbS = "", bbN = {};
  const TN = {ls: "L ◉", rs: "R ◉", start: "Menu", notaus: "⛔"}, tn = k => TN[k] || k.toUpperCase();
  const FO = {l2: ["r", 46, 1, 34, 12], r2: ["r", 160, 1, 34, 12], l1: ["r", 42, 15, 44, 12], r1: ["r", 154, 15, 44, 12], ls: ["c", 62, 76, 17], rs: ["c", 150, 108, 17], start: ["c", 141, 62, 6],
              y: ["c", 182, 58, 9.5], x: ["c", 164, 76, 9.5], b: ["c", 200, 76, 9.5], a: ["c", 182, 94, 9.5]};
  function bbBau(M) {
    const T = tab()[M ? "menu" : "keys"], links = ["l2", "l1", "ls", "start", "notaus"], kx = E("button", "kx", "×"), t = E("div", "kt"), g = E("div", "kg"), s = S("svg", {viewBox: "0 0 240 160", "aria-hidden": "true"}); BB.textContent = ""; bbN = {};
    kx.type = "button"; kx.title = tr("Close"); kx.setAttribute("aria-label", tr("Close")); kx.onclick = e => { e.stopPropagation(); bbZeig(false); }; t.append(E("span", "", "🎮 " + tr("Buttons of the controller")), E("small", "", ""));
    s.append(S("path", {class: "t", d: "M62 34C88 28 152 28 178 34C206 38 222 74 229 112C234 142 214 156 198 142C186 131 180 122 164 122H76C60 122 54 131 42 142C26 156 6 142 11 112C18 74 34 38 62 34Z"}));
    for (const k in FO) { const f = FO[k], q = S("g", {"data-t": k}); q.append(f[0] === "c" ? S("circle", {class: "t", cx: f[1], cy: f[2], r: f[3]}) : S("rect", {class: "t", x: f[1], y: f[2], width: f[3], height: f[4], rx: 5}));
      const x = f[0] === "c" ? f[1] : f[1] + f[3] / 2, y = f[0] === "c" ? f[2] : f[2] + f[4] / 2; q.append(S("text", {x: x, y: y + 4}, k === "start" ? "≡" : k === "ls" ? "L" : k === "rs" ? "R" : k.toUpperCase())); s.append(q); bbN[k] = [q]; }
    const kl = E("div", "kl l"), kr = E("div", "kl r"), kc = E("div", "kc"); kc.append(s);
    const ord = ["l2", "l1", "ls", "start", "r2", "r1", "y", "x", "b", "a", "rs", "notaus"], Z = T.concat(M ? [["start", "zu", "Live"]] : [], [["notaus", "notaus", tab().estop[2]]]).sort((a, b) => ord.indexOf(a[0]) - ord.indexOf(b[0]));
    Z.forEach(r => { const z = E("div", "kr"), x = E("span", "", r[2]); z.dataset.t = r[0]; z.dataset.a = r[1]; z.append(E("b", "", tn(r[0])), x); x.append(E("small", "", "")); (links.includes(r[0]) ? kl : kr).append(z); (bbN[r[0]] = bbN[r[0]] || []).push(z); });
    g.append(kl, kc, kr); BB.append(kx, t, g);
  }
  function bbMalen(s, M) {
    if (BB.hidden) return; const k = L() + M; if (k !== bbK) { bbK = k; bbS = ""; bbBau(M); } heim(BB);
    const zu = D.body.classList.contains("pv-on") && D.querySelector("#pv:not(.calm) #pv-bar"), u = (zu ? zu.offsetHeight + 12 : 0) + "px"; if (BB.style.getPropertyValue("--knx-u") !== u) BB.style.setProperty("--knx-u", u);
    const nm = BB.querySelector(".kt small"); if (nm.textContent !== s.name) nm.textContent = s.name;
    const dn = {ls: mag(s.l) > 0, rs: mag(s.r) > 0, notaus: s.b.start && s.b.b}, sig = Object.keys(bbN).map(t => { const on = !!(dn[t] || s.b[t]); const w = (t === "l2" || t === "r2") && !s.trig ? tr("this browser does not report the button") : ""; return [t, on, w]; });
    const z = M ? [] : [...BB.querySelectorAll(".kr")].map(e => fehlt(e.dataset.a)), S0 = JSON.stringify([sig, z]); if (S0 === bbS) return; bbS = S0;
    sig.forEach(([t, on, w]) => bbN[t].forEach(e => { e.classList.toggle("dn", on); if (e.dataset.a) { const g = w || (M ? "" : fehlt(e.dataset.a)); e.classList.toggle("na", !!g); e.querySelector("small").textContent = g; } }));
  }
  const bbZeig = on => { BB.hidden = !on; bbK = ""; if (on) { heim(BB); bbMalen(zuletzt || leer(), menue()); } };
  const leer = () => ({l: [0, 0], r: [0, 0], b: {}, l2: 0, r2: 0, trig: true, name: ""});

  // ---- 6. the menus: a frame over the visible buttons and rows; A = click ---------------------------------------------------------------------------
  const F = E("div"); F.id = "knx-f"; F.hidden = true; let ziel = null, edit = null, sig0 = "", alt = null; const MEM = new Map(), GESPERRT = new WeakSet(); let letzterKlick = null;
  const NAVSEL = "a[href],summary,.mi,.sg-mehr,.ms-aus,.fx-x,.sg-z,.sg-i,.ln-x,[aria-expanded]", KNOPF = "a[href],button,summary,input:not([type=hidden]),select,textarea,[role=button],[role=switch],[role=tab]";
  const ZUSEL = "#b-arm,#btn-sound,#sk-top,#sk-mode,#mode-box,#protect-box,#sk-v-tools,.prt-seg,.night-btn,#mw-pin-ok,#mw-pin-in,#sv-release,#srv-bar button,#alarm-chain input,[data-k^='row:'][data-k*='arm']";
  const NIE = ".fv-star,.g2-q,.sg-q,.g2-ttx,.mwb-grip,#knx-b *,nav.nav a,.hdr-ctl *,#mwbar *,.chips *,h1 *,#ls *,#ls-auf";
  const zuK = e => { for (let q = e, p = e.closest("details:not([open])"); p; q = p, p = p.parentElement && p.parentElement.closest("details:not([open])")) if (!(q !== p && p.querySelector(":scope>summary") && p.querySelector(":scope>summary").contains(e)) && e !== p) return true; return false; };   // in a closed fold
  const sicht = e => { const r = e.getBoundingClientRect(); if (r.width < 2 || r.height < 2 || zuK(e)) return false; const c = e.ownerDocument.defaultView.getComputedStyle(e); return c.visibility !== "hidden" && c.display !== "none" && +c.opacity > .05; };
  const fenster = () => [...D.querySelectorAll(".fx-win:not(.fx-out):not(.fx-park)")].filter(sicht).pop() || null;
  const menue = () => !LIVE || !!fenster();
  // which buttons the controller never presses: protection, alarm, siren (and what the server refused after a click)
  function sperrt(e) {
    if (!e || !e.closest || GESPERRT.has(e)) return true; if (e.closest(ZUSEL)) return true;
    const k = e.closest("[data-key]"), nav = e.matches(NAVSEL); if (k && KEY.test(k.dataset.key) && !e.matches("summary")) return true;
    if (e.tagName === "A") { let p = "/"; try { p = new URL(e.href, e.ownerDocument.location.href).pathname; } catch (x) { return true; } if (/^\/(api|na|k|quick)(\/|$)/.test(p)) return true; }
    if (nav) return false; const v = e.closest("[data-view]"); if (v && SEKT.includes(v.dataset.view)) return true;
    return /^\/(protect|zones)(\/|$)/.test(e.ownerDocument.location.pathname);
  }
  const zuAnfrage = (u, d) => { let p; try { p = new URL(u, location.href).pathname; } catch (e) { return true; }
    if (p === "/api/set" || p === "/api/text") return !d || !d.key || KEY.test(String(d.key)); const a = AKT[p];
    if (a) return !d || !a[1].includes(String(d[a[0]])) || (p === "/api/sim" && ("on" in d || "url" in d)); return !FREI.test(p); };
  // the way of the click: until a finger / key follows, at most 15 s, the page may only send what is free
  let vonPad = 0; const jung = () => Date.now() - vonPad < 15000;
  function waechter(input, init) {
    if (!jung()) return null; const m = String((init && init.method) || (input && input.method) || "GET").toUpperCase(); if (m === "GET" || m === "HEAD") return null;
    let d = null; try { d = JSON.parse(init.body); } catch (e) {}
    const u = typeof input === "string" ? input : (input && (input.url || String(input))) || "";
    if (zuAnfrage(u, d)) { if (letzterKlick) GESPERRT.add(letzterKlick); sag("🛡 " + tr(schutzig(u, d) ? "Protection, alarm and siren: not with the controller" : "Please tap this with the finger"));
      return {res: new Response(JSON.stringify({ok: false, error: tr("Please tap this with the finger"), pad: true}), {status: 403, headers: {"Content-Type": "application/json"}})}; }
    if (typeof input !== "string") return null; const h = new Headers((init && init.headers) || {}); h.set("X-MW-Pad", "1"); return {init: Object.assign({}, init, {headers: h})};
  }
  const schutzig = (u, d) => /arm|protect|siren|alarm|night|camping|mode|audio/.test(u) || !!(d && d.key && /arm|protect|siren|alarm|deter|tamper|notify/.test(d.key));
  const finger = e => { if (e.isTrusted) { vonPad = 0; edit = null; } };
  function an_doc(d) {                                          // a document the controller works in: its requests and its clicks go through the check
    const w = d.defaultView; if (!w || w.__knx) return !!(w && w.__knx > 1); const G = w.MW_FETCH_GUARDS; w.__knx = G ? 2 : 1; if (G) G.push(waechter);
    ["pointerdown", "touchstart", "keydown", "wheel"].forEach(n => d.addEventListener(n, finger, {capture: true, passive: true}));
    d.addEventListener("click", e => { if (!e.isTrusted && jung() && sperrt(e.target)) { e.preventDefault(); e.stopImmediatePropagation(); } }, true);
    return !!G;                                                 // a page without the check (none of ours): look and scroll only
  }
  // the topmost layer: a window (or the page in its frame), else what covers the middle of the screen, else the page
  function wurzel() {
    let e = fenster(), d = D; const oben_ = x => { for (let p = x; p && p !== p.ownerDocument.body; p = p.parentElement) if (p.ownerDocument.defaultView.getComputedStyle(p).position === "fixed") return p; return null; };
    const drauf = (dd, w) => { const x = dd.elementFromPoint(w.innerWidth / 2, w.innerHeight / 2), o = x && oben_(x); return o && !o.closest("header,#ls,#knx-b,#knx-r") ? o : null; };
    const o = drauf(D, window); if (o && !(e && (e === o || e.contains(o)))) e = o;
    const f = e && e.querySelector("iframe"); if (f && sicht(f)) { try { d = f.contentDocument; if (d && d.body && d.location.origin === location.origin && d.location.href !== "about:blank") { const i = drauf(d, f.contentWindow); return {d: d, e: i || d.body, f: f, w: e}; } } catch (x) {} }
    return {d: D, e: e || D.body, f: null, w: e};
  }
  function rahmen(x) {                                          // the visible box of a target (a switch: its whole row), in the main page
    const z = /^(checkbox|radio)$/.test(x.type || "") || x.tagName === "SELECT" || x.type === "range" ? x.closest("label.row,.sl,label") || x : x; let r = z.getBoundingClientRect(); if (r.height > innerHeight * .6) r = x.getBoundingClientRect();
    const f = x.ownerDocument.defaultView.frameElement, o = f ? f.getBoundingClientRect() : {left: 0, top: 0}; return {left: r.left + o.left, top: r.top + o.top, width: r.width, height: r.height, right: r.right + o.left, bottom: r.bottom + o.top};
  }
  function liste(w) {
    return [...w.e.querySelectorAll(KNOPF)].filter(x => !x.disabled && !x.matches(NIE) && sicht(x) && !sperrt(x) && !(x.parentElement && x.parentElement.closest("a[href],button,summary") && w.e.contains(x.parentElement.closest("a[href],button,summary")))
      && !(x.tagName === "A" && !(x.innerText || x.getAttribute("aria-label") || x.title || "").trim() && !x.querySelector("img,svg")));
  }
  const schluessel = w => { const t = [...w.e.querySelectorAll(".fx-bar b,#ms-bar b,#sg-titel")].filter(sicht).pop(); return w.d.location.pathname + w.d.location.search + "|" + (t ? t.textContent : ""); };
  const zurueckK = x => x.matches(".fx-x,.sg-z,.ln-x");
  function wahlZiel(w, X) {                                     // the target still there? else the one from before on this page, else the first row in sight
    const k = schluessel(w); if (k !== sig0) { sig0 = k; ziel = null; edit = null; }
    if (ziel && ziel.isConnected && X.includes(ziel)) return; edit = null; const m = MEM.get(k); if (!ziel && m && X.includes(m)) { ziel = m; return; }
    const H = innerHeight, S1 = X.filter(x => { const r = rahmen(x); return r.bottom > 60 && r.top < H - 20 && !zurueckK(x) && !x.closest("nav"); });
    if (alt && ziel) { const n = S1.slice().sort((a, b) => Math.abs(rahmen(a).top - alt.top) - Math.abs(rahmen(b).top - alt.top)); ziel = n[0] || X[0] || null; } else ziel = S1[0] || X.find(x => !zurueckK(x)) || X[0] || null;
  }
  function malen() {
    if (!ziel || !ziel.isConnected) { F.hidden = true; return; } const r = alt = rahmen(ziel), p = 3; heim(F); F.hidden = false; F.classList.toggle("edit", !!edit);
    [["left", r.left - p], ["top", r.top - p], ["width", r.width + 2 * p], ["height", r.height + 2 * p]].forEach(([k, v]) => { const t = Math.round(v) + "px"; if (F.style[k] !== t) F.style[k] = t; });
  }
  function geh(dx, dy, w, X) {
    if (!ziel) return; const a = rahmen(ziel), ax = (a.left + a.right) / 2, ay = (a.top + a.bottom) / 2; let best = null, bw = 1e9;
    X.forEach(x => { if (x === ziel) return; const r = rahmen(x), mx = (r.left + r.right) / 2, my = (r.top + r.bottom) / 2; let v, q;
      if (dy) { v = (my - ay) * dy; q = Math.max(0, Math.max(a.left - r.right, r.left - a.right)) + Math.abs(mx - ax) * .15; if (v <= 4 || Math.abs(my - ay) < Math.min(a.height, r.height) * .4) return; }
      else { v = (mx - ax) * dx; if (v <= 4 || r.bottom <= a.top + 2 || r.top >= a.bottom - 2) return; q = Math.abs(my - ay); }
      const g = v + 2.2 * q; if (g < bw) { bw = g; best = x; } });
    if (best) { ziel = best; MEM.set(sig0, ziel); zeigen(); } else if (dy) rollen(0, dy * 90, w);
  }
  function zeigen() { if (!ziel) return; const r = rahmen(ziel), f = ziel.ownerDocument.defaultView.frameElement, o = f ? f.getBoundingClientRect() : {top: 0, bottom: innerHeight}; if (r.top < o.top + 120 || r.bottom > o.bottom - 60) ziel.scrollIntoView({block: "center", behavior: "instant"}); }
  function roller(w) { let p = ziel && ziel.isConnected ? ziel : w.e; const W = w.d.defaultView; for (; p && p !== w.d.body && p !== w.d.documentElement; p = p.parentElement) if (p.scrollHeight > p.clientHeight + 4 && /auto|scroll/.test(W.getComputedStyle(p).overflowY)) return p; return w.d.scrollingElement || w.d.documentElement; }
  const rollen = (x, y, w) => { roller(w).scrollBy({left: x, top: y, behavior: "instant"}); };
  const feuer = (x, n) => x.dispatchEvent(new (x.ownerDocument.defaultView.Event)(n, {bubbles: true}));
  function klick(x) {                                           // the ONE way a controller presses something
    if (!x || sperrt(x)) { sag(x && x.closest("#sv-release,#srv-bar") ? "⛔ " + tr("Release only on the screen") : "🛡 " + tr("Protection, alarm and siren: not with the controller")); return false; }
    if (!an_doc(x.ownerDocument)) { sag(tr("Please tap this with the finger")); return false; }
    an_doc(D); vonPad = Date.now(); letzterKlick = zurueckK(x) || x.matches("summary,.mi,nav a") ? null : x; const ty = x.type || "";
    if (x.tagName === "SELECT" || ty === "range") { edit = {x: x, v: x.value}; return true; }
    if (x.tagName === "TEXTAREA" || (x.tagName === "INPUT" && !/^(checkbox|radio|button|submit|image|reset|file|color)$/.test(ty))) { x.focus(); return true; }
    x.click(); return true;
  }
  function stellen(d) {                                         // a slider / a choice: the stick changes it, A keeps, B puts it back
    const x = edit.x; if (!x.isConnected || sperrt(x)) { edit = null; return; } vonPad = Date.now(); letzterKlick = x;
    if (x.tagName === "SELECT") { const n = x.options.length; let i = x.selectedIndex; do { i += d; } while (i >= 0 && i < n && x.options[i].disabled); if (i >= 0 && i < n) x.selectedIndex = i; }
    else { const a = +x.min || 0, b = x.max === "" ? 100 : +x.max, s = Math.max(+x.step || 0, (b - a) / 40 > (+x.step || 1) ? Math.round((b - a) / 40 / (+x.step || 1)) * (+x.step || 1) : 0) || 1; x.value = String(Math.max(a, Math.min(b, +x.value + d * s))); feuer(x, "input"); }
  }
  function fertig(ok) { const q = edit; edit = null; if (!q || !q.x.isConnected) return; vonPad = Date.now(); if (!ok) { const w = q.x.value; q.x.value = q.v; if (w !== q.v && q.x.type === "range") feuer(q.x, "input"); } if (q.x.value !== q.v || (!ok && q.x.type === "range")) feuer(q.x, "change"); }
  const reiter = () => [...D.querySelectorAll("nav.nav a[href]")].filter(a => !/^\/(sim)?(\/|$|\?)/.test(a.getAttribute("href")) || a.getAttribute("href") === "/simx");
  const hin = h => { const a = [...D.querySelectorAll("nav.nav a[href]")].find(x => x.getAttribute("href") === h); vonPad = Date.now(); letzterKlick = null; if (a) a.click(); else location.href = h; };
  function zurueck(w) {
    if (edit) return fertig(false); let x = null; const fx = fenster();
    if (w.w && w.w !== fx) x = [...w.w.querySelectorAll("button,a,[role=button]")].filter(b => sicht(b) && !sperrtZu(b)).find(b => /^(×|✕|✖|‹.*)$/.test((b.textContent || "").trim()) || /schlie(ss|ß)en|abbrechen|close|cancel|fermer|annuler|chiudi|annulla|serrar|interrumper/i.test(b.getAttribute("aria-label") || b.title || ""));
    if (!x && w.f) { const y = [...w.d.querySelectorAll("#sg-back,.sg-z")].find(sicht); if (y) x = y; }
    if (!x && fx) x = [...fx.querySelectorAll(".fx-x")].find(sicht);
    if (!x) x = [...D.querySelectorAll("#sg-back,.sg-z")].find(sicht);
    if (x) { vonPad = Date.now(); letzterKlick = null; an_doc(x.ownerDocument); x.click(); } else if (!LIVE) hin("/");
  }
  const sperrtZu = b => b.id === "mw-pin-ok";
  function menuTaste() {
    if (LIVE && !fenster()) { let h = ""; try { h = sessionStorage.getItem("mw-kanex-reiter") || ""; } catch (e) {} const T = reiter(), a = T.find(x => x.getAttribute("href") === h) || T.find(x => x.getAttribute("href") === "/settings") || T[0]; if (a) hin(a.getAttribute("href")); return; }
    if (LIVE) { for (let i = 0; i < 6 && fenster(); i++) { const x = fenster().querySelector(".fx-x"); if (!x) break; x.click(); } return; }
    hin("/");
  }
  function reiterWechsel(d) { const T = reiter(); if (!T.length) return; let i = T.findIndex(a => a.classList.contains("on")); if (i < 0) i = d > 0 ? -1 : 0; hin(T[(i + d + T.length) % T.length].getAttribute("href")); }
  if (!LIVE) { const a = reiter().find(x => x.classList.contains("on")); if (a) try { sessionStorage.setItem("mw-kanex-reiter", a.getAttribute("href")); } catch (e) {} }
  let ri = "", riT = 0, rollT = 0;
  function menueTick(s, dn, now) {
    const w = wurzel(); an_doc(w.d); const X = liste(w); wahlZiel(w, X);
    const v = s.l, k = mag(v) < C.wheel_dead ? "" : Math.abs(v[0]) > Math.abs(v[1]) ? (v[0] > 0 ? "r" : "l") : v[1] > 0 ? "d" : "u";
    if (k !== ri) { ri = k; riT = now + C.rep0 * 1000; if (k) schritt(k, w, X); } else if (k && now >= riT) { riT = now + C.rep * 1000; schritt(k, w, X); }
    if (s.r[1] || s.r[0]) { const dt = Math.min(80, now - rollT); rollen(0, s.r[1] * Math.abs(s.r[1]) * dt * 1.5, w); }
    rollT = now;
    if (dn("a")) { if (edit) fertig(true); else if (ziel) { MEM.set(sig0, ziel); klick(ziel); } } else if (dn("b")) zurueck(w); else if (dn("l2")) reiterWechsel(-1); else if (dn("r2")) reiterWechsel(1);
    malen();
  }
  const schritt = (k, w, X) => { if (edit) return stellen(edit.x.tagName === "SELECT" ? (k === "d" || k === "r" ? 1 : -1) : k === "r" || k === "u" ? 1 : -1); geh(k === "r" ? 1 : k === "l" ? -1 : 0, k === "d" ? 1 : k === "u" ? -1 : 0, w, X); };

  // ---- 7. the loop -------------------------------------------------------------------------------------------------------------------------------------
  // emergency stop: Menu and B together (KNX_ESTOP), in every state; never released from here
  let notT = 0, notDa = false;
  function notaus() { if (rad.an) radZu(false); edit = null; sperreL = true; kopf.still = true; const w = "⛔ " + tr("Emergency stop: the head stands still");
    senden("/api/servo", {op: "estop", lang: L()}).then(r => { sag(r.ok === false ? "🔴 " + tr("Emergency stop did not work") + (r.error ? ": " + r.error : "") : w); if (window.servoPoll) servoPoll(); }); if (window.MWPad) MWPad.rumble(null, "alarm"); letzte = "notaus"; }
  let vor = {}, zuletzt = null, startT = 0, lang = false, sperreL = false, war = null, letzte = "", begr = false;
  function ruhe() { if (rad.an) radZu(false); if (!kopf.still) drehen([0, 0], 0); F.hidden = true; vor = {}; startT = 0; notT = 0; notDa = false; zuletzt = null; ri = ""; }
  function tick() {
    const now = Date.now(), s = document.hidden ? null : alle(now);
    if (!s) { if (zuletzt) { ruhe(); bbZeig(false); } return; }
    if (!zuletzt && !begr) { begr = true; if (LIVE) sag("🎮 " + (s.name || "Controller") + " · " + tr("Hold Menu: show the buttons")); }
    const M = menue(), dn = k => s.b[k] && !vor[k] && !(k === "b" && s.b.start), up = k => !s.b[k] && vor[k]; zuletzt = s;
    if (M !== war) { if (war !== null) { if (rad.an) radZu(false); sperreL = true; drehen([0, 0], now); } war = M; ri = "x"; riT = now + 1e6; if (!M) F.hidden = true; }     // menu <-> live: the stick must come back first
    if (dn("start")) { startT = now; lang = false; }
    if (s.b.start && s.b.b) { lang = lang || !!startT; if (!notT) { notT = now; notDa = false; } if (!notDa && now - notT >= C.estop * 1000) { notDa = true; notaus(); } } else notT = 0;      // lang = true: neither the menu nor the picture follows
    if (s.b.start && startT && !lang && now - startT >= C.long * 1000) { lang = true; bbZeig(BB.hidden); }
    const kurz = up("start") && startT && !lang; if (up("start")) startT = 0;
    if (mag(s.l) === 0) { sperreL = false; if (ri === "x") ri = ""; }
    if (M) { if (sperreL) s.l = [0, 0]; menueTick(s, dn, now); }
    else {
      if (dn("l1")) radAuf();
      if (rad.an) { drehen([0, 0], now); if (s.b.l1) radWahl(s.l, now); else { radWahl(s.l, now); radZu(true); sperreL = true; } }
      else {
        const l = sperreL ? [0, 0] : s.l, e = einst(), q = Math.max(.2, Math.min(3, +e.sens || 1)), iv = e.inv ? -1 : 1, v = mag(l) ? l : [s.r[0] * C.fine, s.r[1] * C.fine];
        drehen(kopflos() ? [0, 0] : [v[0] * q, v[1] * q * iv], now); zoom(s, now);
        if (dn("a")) tu("photo"); if (dn("b")) tu("center"); if (dn("x")) tu("follow"); if (dn("y")) tu("video"); if (dn("r1")) tu("view");
      }
    }
    vor = Object.assign({}, s.b); bbMalen(s, M);
    if (kurz) menuTaste();
  }
  setInterval(tick, 40);
  addEventListener("pagehide", ruhe); D.addEventListener("visibilitychange", () => { if (D.hidden) { ruhe(); ALT.clear(); } });

  // ---- 8. where to choose the layout: help of the controller view (538) and the panel «Ansicht» --------------------------------------------------------
  function schalter() {
    const g = pads().find(pad) || null, a = g ? (ps5(g) ? "ps5" : "andere") : "ps5", l = E("label", "row knx-wahl"), i = E("input", "sw"), t = E("span", "", "🎮 " + tr("New button layout") + " · " + (g ? name(g) : "PS5")); l.style.cssText = "display:flex;align-items:center;gap:8px;margin:8px 0;min-height:44px"; t.style.flex = "1";
    i.type = "checkbox"; i.checked = !!W[a]; i.setAttribute("aria-label", t.textContent); i.onchange = () => { W[a] = i.checked; merken(); ALT.clear(); if (!i.checked) bbZeig(false); }; l.addEventListener("click", e => e.stopPropagation()); l.append(t, i); return l;
  }
  function tafel() { const t = E("table", "mwpad-help"); tab().keys.forEach(r => { const z = E("tr"); z.append(E("td", "", tn(r[0])), E("td", "", r[2])); t.append(z); }); const z = E("tr"); z.append(E("td", "", "⛔"), E("td", "", tab().estop[2])); t.append(z); return t; }
  if (window.pvHelpHook) pvHelpHook(H => { const eigen = pads().some(neu); if (eigen) H.append(tafel()); H.append(schalter()); return eigen && !pads().some(g => !neu(g)); });
  if (window.pvMenuHook) pvMenuHook((MN, E_, T_) => { const b = E("button", "sec", "🎮 " + tr("Show the buttons of the controller")); b.type = "button"; b.style.cssText = "width:100%;margin-top:6px"; b.onclick = e => { e.stopPropagation(); MN.hidden = true; bbZeig(true); }; MN.append(b, schalter()); });
  window.MWKNX = {neu, ps5, klick, sperrt, zuAnfrage, liste: () => liste(wurzel()), ziel: () => ziel, bild: bbZeig,
    stand: () => ({da: !!zuletzt, menue: menue(), rad: rad.an, sel: rad.an && rad.sel >= 0 ? tab().wheel[rad.sel][0] : "", bild: !BB.hidden, edit: !!edit, letzte: letzte, l: zuletzt ? zuletzt.l : null, r: zuletzt ? zuletzt.r : null, b: zuletzt ? Object.keys(zuletzt.b).filter(k => zuletzt.b[k]) : [], trig: zuletzt ? zuletzt.trig : null})};
})();
"""


def knw_ui_js():
    tx = {L: {k: (k if L == "en" else DE[k] if L == "de" else TRX[L][k]) for k in _HX_KNW} for L in ("de", "en", "fr", "it", "rm")}
    out = KNW_JS
    for mark, val in (("/*KNXTAB*/{}", {L: knx_json(L) for L in tx}), ("/*KNXTX*/{}", tx), ('/*KNXFREI*/""', KNW_FREI), ('/*KNXKEY*/""', KNW_KEY), ("/*KNXAKT*/{}", KNW_AKT),
                      ("/*KNXSEKT*/[]", list(KNW_SEKT)), ('/*KNXCSS*/""', KNW_CSS)):
        assert out.count(mark) == 1, mark
        out = out.replace(mark, json.dumps(val, ensure_ascii=False), 1)
    return out


def _knw_routes(app, reply, body):
    from flask import Response, request
    js = {}

    @app.route("/kanex/ui.js")
    def kanex_ui():
        if "t" not in js:
            js["t"] = knw_ui_js()
        return Response(js["t"], mimetype="application/javascript", headers={"Cache-Control": "no-cache"})

    @app.before_request
    def kanex_guard():                                        # the page marks what follows a click with the controller; the same table once more
        if request.method != "POST" or not request.headers.get("X-MW-Pad"):
            return None
        d = request.get_json(force=True, silent=True)
        if knw_sperrt(request.path, d):
            return reply({"ok": False, "pad": True, "error": tr("Protection, alarm and siren: not with the controller", norm_lang((d or {}).get("lang") if isinstance(d, dict) else None) or CFG["lang"])}, 403)
        return None


ROUTE_HOOKS.append(_knw_routes)


def knw_tag():
    return '<script src="/kanex/ui.js?v=' + APP_VERSION + '" id="knx-js" defer></script>'


# ---- the manual: one paragraph after «An PS5 vom Handy …» (639zzzzzzzzxq), 5 languages ----------------------------------------------------
HELP_KNW = {
    "de": "<b>🎮 Controller am Handy, iPad oder PC (z. B. Kanex GoPlay Sidekick):</b> Den Controller per Bluetooth mit dem Gerät verbinden, MoveEye öffnen, eine Taste drücken. Auf der Live-Seite und "
          "in der Controller-Ansicht: linker Stick = Kopf, rechter Stick = Kopf fein, A Foto, B Kopf zur Mitte, X Folgen, Y Video, R1 Kamera-Ansicht, L2 / R2 Zoom (die Lupe). <b>Rad:</b> L1 halten, mit dem linken "
          "Stick zeigen, loslassen – Licht, Infrarot, Nachtsicht, Wärmebild, Markierungen, Patrouille, Mithören, Radio; ohne Richtung passiert nichts, Graues ist nicht da. <b>Menu</b> kurz öffnet das Menü: linker "
          "Stick wählt, A öffnet, B zurück, L2 / R2 wechseln den Reiter, rechter Stick rollt, Menu geht zurück zu Live. Bei Reglern und Auswahlen: A, mit dem Stick ändern, A behält, B stellt zurück. Menu "
          "<b>halten</b> zeigt die Belegung, gedrückte Tasten leuchten. <b>Not-Aus der Servos:</b> Menu und B zusammen 1 Sekunde halten, auch im Menü; lösen geht nur am Bildschirm. Schutz, Alarm und Sirene lassen sich mit dem Controller nie schalten. In Spielen gilt die Belegung des Simulators. Ein PS5-Controller "
          "behält seine Belegung; die neue wählst du in der Hilfe der Controller-Ansicht oder unter ◫ Ansicht («Neue Tastenbelegung», pro Gerät).",
    "en": "<b>🎮 Controller at the phone, tablet or PC (e.g. Kanex GoPlay Sidekick):</b> connect the controller with the device by Bluetooth, open MoveEye, press a button. On the live page and in the controller "
          "view: left stick = head, right stick = head finely, A photo, B head to the centre, X follow, Y video, R1 camera view, L2 / R2 zoom (the magnifier). <b>Wheel:</b> hold L1, point with the left stick, let go – "
          "light, infrared, night vision, thermal picture, marks, patrol, listen in, radio; without a direction nothing happens, grey is not there. <b>Menu</b> (short) opens the menu: left stick chooses, A opens, "
          "B back, L2 / R2 change the tab, right stick scrolls, Menu goes back to Live. Sliders and choices: A, change with the stick, A keeps, B puts it back. <b>Hold</b> Menu to see the buttons, pressed ones "
          "light up. <b>Emergency stop of the servos:</b> hold Menu and B together for 1 second, also in the menu; release only on the screen. Protection, alarm and siren can never be switched with the controller. In games the layout of the simulator counts. A PS5 controller keeps its layout; choose the new one in the help of the "
          "controller view or under ◫ View («New button layout», per device).",
    "fr": "<b>🎮 Manette sur le téléphone, la tablette ou le PC (p. ex. Kanex GoPlay Sidekick) :</b> relie la manette à l’appareil par Bluetooth, ouvre MoveEye, appuie sur une touche. Sur la page Live et dans la vue "
          "manette : stick gauche = tête, stick droit = tête finement, A photo, B tête au centre, X suivre, Y vidéo, R1 vue de la caméra, L2 / R2 zoom (la loupe). <b>Roue :</b> maintiens L1, indique avec le stick "
          "gauche, relâche – lumière, infrarouge, vision nocturne, image thermique, marquages, patrouille, écouter, radio ; sans direction rien ne se passe, le gris n’est pas là. <b>Menu</b> (court) ouvre le menu : "
          "le stick gauche choisit, A ouvre, B retour, L2 / R2 changent d’onglet, le stick droit fait défiler, Menu revient à Live. Curseurs et choix : A, changer avec le stick, A garde, B rétablit. <b>Maintenir</b> "
          "Menu montre les touches, celles appuyées s’allument. <b>Arrêt d’urgence des servos :</b> maintenir Menu et B ensemble 1 seconde, aussi dans le menu ; déblocage seulement à l’écran. Protection, alarme et sirène ne se commandent jamais avec la manette. Dans les jeux, les touches du simulateur comptent. Une manette PS5 garde ses "
          "touches ; choisis les nouvelles dans l’aide de la vue manette ou sous ◫ Affichage (« Nouvelles touches », par appareil).",
    "it": "<b>🎮 Controller su telefono, tablet o PC (p. es. Kanex GoPlay Sidekick):</b> collega il controller al dispositivo via Bluetooth, apri MoveEye, premi un tasto. Nella pagina Live e nella vista controller: "
          "stick sinistro = testa, stick destro = testa con precisione, A foto, B testa al centro, X seguire, Y video, R1 vista della camera, L2 / R2 zoom (la lente). <b>Ruota:</b> tieni premuto L1, indica con lo stick "
          "sinistro, rilascia – luce, infrarosso, visione notturna, immagine termica, marcature, pattuglia, ascoltare, radio; senza direzione non succede nulla, il grigio non c’è. <b>Menu</b> (breve) apre il menu: lo "
          "stick sinistro sceglie, A apre, B indietro, L2 / R2 cambiano scheda, lo stick destro scorre, Menu torna a Live. Cursori e scelte: A, cambia con lo stick, A mantiene, B ripristina. <b>Tenere premuto</b> Menu "
          "mostra i tasti, quelli premuti si illuminano. <b>Arresto d’emergenza dei servo:</b> tieni premuti insieme Menu e B per 1 secondo, anche nel menu; sblocco solo sullo schermo. Protezione, allarme e sirena non si comandano mai con il controller. Nei giochi valgono i tasti del simulatore. Un controller PS5 mantiene i suoi tasti; scegli "
          "i nuovi nell’aiuto della vista controller o sotto ◫ Vista («Nuova disposizione dei tasti», per dispositivo).",
    "rm": "<b>🎮 Controller al telefonin, tablet u PC (p.ex. Kanex GoPlay Sidekick):</b> collia il controller cun l’apparat via Bluetooth, avra MoveEye, smatga ina tasta. Sin la pagina Live ed en la vista dal controller: "
          "stick sanester = chau, stick dretg = chau fin, A foto, B chau en il center, X suandar, Y video, R1 vista da la camera, L2 / R2 zoom (la marella). <b>Roda:</b> tegna L1, mussa cun il stick sanester, lascha – "
          "glisch, infracotschen, visiun da notg, maletg termic, marcaziuns, patruglia, tadlar, radio; senza direcziun na capita nagut, grisch n’è betg qua. <b>Menu</b> (curt) avra il menu: il stick sanester tscherna, A "
          "avra, B enavos, L2 / R2 midan il register, il stick dretg rulla, Menu turna a Live. Reguladers e tschernas: A, midar cun il stick, A tegna, B metta enavos. <b>Tegnair</b> Menu mussa las tastas, quellas "
          "smatgadas glischan. <b>Stop d’urgenza dals servos:</b> tegna Menu e B ensemen durant 1 secunda, er en il menu; deliberar mo sin il visur. Protecziun, alarm e sirena na sa laschan mai commutar cun il controller. En gieus vala l’occupaziun dal simulatur. In controller PS5 tegna sia occupaziun; la nova tschernas ti en "
          "l’agid da la vista dal controller u sut ◫ Vista («Nova occupaziun da las tastas», per apparat).",
}


def _help_knw(doc, lang):
    i = doc.find('<p id="ps5src-help"')
    if i < 0 or 'id="kanex-help"' in doc:
        return doc
    j = doc.find("</p>", i)
    return doc[:j + 4] + '<p id="kanex-help">' + HELP_KNW[lang] + "</p>" + doc[j + 4:] if j >= 0 else doc


_hp_en_knw = HELP_PAGE.find('<div lang="en">')
if _hp_en_knw > 0:
    HELP_PAGE = _help_knw(HELP_PAGE[:_hp_en_knw], "de") + _help_knw(HELP_PAGE[_hp_en_knw:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_knw(HELP_X[_L], _L)


def knw_selftest():
    assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in _HX_KNW), "639zzzzzzzzxt: a text is missing"
    # never the protection: every setting of its sections, every address that arms / disarms / sounds
    keys = [x[1] for T in (TOGGLES, SLIDERS, TEXTS) for x in T if x[0] in KNW_SEKT_KEYS]
    frei = [k for k in keys if not k.startswith("show_") and not knw_sperrt("/api/set", {"key": k, "value": 1})]      # (show_…: only what the picture shows)
    assert len(keys) > 60 and not frei, "settings of the protection free for the controller: %s" % frei
    for k in [k for k in CFG if re.search(r"alarm|siren|armed|protect", k)] + ["armed", "camping", "sim_on", "siren_on", "protect_pin", "notify_on", "light_white_auto"]:
        assert knw_sperrt("/api/set", {"key": k}) and knw_sperrt("/api/text", {"key": k}), k
    for p, d in (("/api/arm", {"action": "arm"}), ("/api/protect", {"action": "level", "level": "off"}), ("/api/night", {}), ("/api/nachtstart", {}), ("/api/mode", {"mode": "transport"}), ("/api/camping", {"on": False}),
                 ("/api/audio", {"action": "siren"}), ("/api/audio", {"action": "stop"}), ("/api/sim", {"on": True, "confirm": True}), ("/api/sim", {"action": "pad", "on": True}), ("/api/simintern", {"action": "start"}),
                 ("/api/fleet", {"action": "disarm", "id": "all"}), ("/api/transport", {}), ("/api/schedule", {}), ("/api/zones", {}), ("/api/factory", {}), ("/api/rec/delete", {}), ("/api/servo", {"op": "release"}), ("/api/servo", {}), ("/api/set", {"key": "servo_estop"}), ("/api/set", {"key": "servo_stop_btn"}),
                 ("/api/etwas_neues", {}), ("/api/set", {}), ("/api/ki/steuern", {}), ("/api/pushpause", {}), ("/api/campause", {}), ("/api/zentral", {})):
        assert knw_sperrt(p, d), "%s %s must be refused" % (p, d)
    for p, d in (("/api/quick", {"action": "photo"}), ("/api/light", {"light": "white", "mode": "on"}), ("/api/set", {"key": "thermal_on"}), ("/api/set", {"key": "show_objects"}), ("/api/set", {"key": "nightvision"}),
                 ("/api/radio", {"action": "toggle"}), ("/api/follow", {"on": True}), ("/api/servo", {"op": "estop"}), ("/api/stick", {"x": 0, "y": 0}), ("/api/set", {"key": "led_bright"})):
        assert not knw_sperrt(p, d), "%s %s must be free" % (p, d)
    js = knw_ui_js()
    assert "/*KNX" not in js and '"/api/arm"' not in js and '"/api/protect"' not in js, "script"
    for a, n in (("live", 1), ("settings", 1), ("more", 1), ("rec", 1), ("sim", 0), ("play", 0), ("party", 0), ("guest", 0)):
        pg = {"more": MORE_PAGE, "rec": REC_PAGE, "sim": SIM_PAGE, "guest": GUEST_PAGE}.get(a, WEB_PAGE)
        assert _pf_knw(pg, a, pg).count('id="knx-js"') == n, "page %s" % a
    assert role_allows("custom", "/kanex/ui.js", "GET", {}, set()) and "mw-kanex" in WEB_UI_LOCAL
    assert HELP_PAGE.count('id="kanex-help"') == 2 and all('id="kanex-help"' in HELP_X.get(L, "") for L in ("fr", "it", "rm")), "manual"
    return "%d settings of the protection refused, unknown addresses too; script on the pages, not on the simulator / games; manual 5 languages" % len(keys)


SELFTEST_EXTRA.append(("Controller steers MoveEye: web page (639zzzzzzzzxt)", knw_selftest))
'''
zd_exec(KNW_PY and "\n" * 20 + KNW_PY, "639zzzzzzzzxt_kanex_web.py")   # same line numbers as this file

KNW_OHNE = {"sim", "play", "party", "games", "guest", "info", "kino", "tv", "login"}      # the simulator and the games have their own layout


# PAGE_FILTERS (P8b), outside the ZIP literal; without the ZIP knw_tag is missing - the pages are as before
def _pf_knw(out, active, page):
    fn = globals().get("knw_tag")
    i = out.rfind("</body>")
    return out[:i] + fn() + out[i:] if fn is not None and i >= 0 and active not in KNW_OHNE and 'id="knx-js"' not in out else out


PAGE_FILTERS.append(_pf_knw)
