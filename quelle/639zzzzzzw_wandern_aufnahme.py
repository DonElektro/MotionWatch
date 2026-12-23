#@ MoveEye – Teil 639zzzzzzw: Modus «🥾 Wandern / Tour» – Tour starten / beenden, Kamerawahl, Zeitraffer und Ereignis-Clips je Kamera, GoPro-Aufnahme auf deren Karte (Hero 8 über Bluetooth, Open GoPro, Labs) und Abschnitte holen, Spur, Hand-Marken, Speicherwarnung. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: medien, programm, wandern
#@ Einstieg: _639zzzzzzw_routes() (ROUTE_HOOKS: /wandern, /api/wandern (POST), /wandern/datei/<tid>/<path:p>), wandern_clap_listens(),
#@    wandern_marke(), wandern_tk_dialog()
#@ Überschreibt: ExtraCam._process (639zzi), clap_action (250), led_button_event (163a), mode_disarms (135), mode_set (130), mode_state (639zzzw),
#@    qrk_exec (639zzp), qrk_make_param (639zzzzk_claude_sprache), qrk_what (639zzzzk_claude_sprache)
#@ Startet: _wd_resume
#@ Tests: werkzeuge/wandern_aufnahme_test.py, wandern_selftest
#@ Entscheide: Modus «🥾 Wandern / Tour» neben «Eigene Einstellungen», ruhig wie «Transport / Ruhe», dazu Aufnahme (Besitzer, Fragebogen 29.11.2026)
# ----------------------------------------------------------------------------
# Entscheide des Besitzers (Fragebogen 29.11.2026, 12:08; Plan /home/claude/helfer/wandern/WANDERN_PLAN.md, Teil W1):
#   * Neuer Modus «🥾 Wandern / Tour» in der Modus-Kachelreihe auf dem freien Platz neben «Eigene Einstellungen». Ruhig wie
#     «Transport / Ruhe» (kein Alarm, keine Abschreckung, Erkennung aus), dazu Aufnahme. «Transport / Ruhe» bleibt wie es ist.
#   * Kameras: GoPro, Kopfkamera, Weitwinkel, Wärmebild – beim Start einzeln wählbar, nur verbundene.
#   * Aufnahme: Zeitraffer der ganzen Tour + Clips bei Ereignissen (Ringpuffer: einige Sekunden davor und danach), je Kamera.
#   * GoPro: nimmt in voller Qualität auf ihrer eigenen Karte auf; MoveEye startet / stoppt über die vorhandenen Wege und holt
#     danach nur die Abschnitte der Ereignisse:
#       hero8_ble (639zzzzzzg)  Aufnahme über Bluetooth (03 01 01 01 / 00), Dateien über das GoPro-WLAN (10.5.5.9:8080) am 2. Stick
#       ble       (639zzzzzzf)  Open GoPro: ohne Livestream der Auslöser 0x01; mit Livestream wird er mit «auf der Karte
#                               speichern» neu gestartet. Dateien nur über COHN (HERO12+, Heim-WLAN, HTTPS mit Zertifikat)
#       rtmp      (639zzzzzze)  GoPro Labs: MoveEye kann die Karte nicht selbst schalten – der Start-Code bekommt «C» (Kopie
#                               auf der Karte), Hinweis: Code neu zeigen. Holen geht nicht (kein Zugriff auf die Dateien).
#     Wo es nicht geht: Rückfall = Zeitraffer und Clips aus dem Livebild der GoPro auf dem Pi, mit Hinweis. Ungeprüft an einer
#     echten GoPro (keine hier) – getestet mit einer nachgestellten GoPro (Dateiliste + MP4 über HTTP mit Range).
#   * Spur: GPS vom Handy über die Seite /wandern (watchPosition, nur über HTTPS), sonst das GPS-Modul, sonst der Ort von MoveEye.
#   * Hand-Marken: Taste «Quittieren» kurz (nichts zu quittieren), Klatschen (2×, nur wenn 2× sonst nichts tut), QR-Karte «🥾
#     Tour-Marke» (Befehl W), Knopf auf dem Handy / im Fenster. Speicher: Warnung (Push) unter wandern_warn_mb, unter
#     wandern_stop_mb keine neuen Bilder / Clips mehr (die GoPro nimmt weiter auf).
#   * Highlights, Schnitt, Push «Video fertig»: Teil W2 (Zweig mw-wandern-highlights) über die Schnittstelle unten.
# Schnittstelle für W2 (verbindlich, auch in WANDERN_PLAN.md): Ordner <record_dir>/wandern/<JJJJMMTT-HHMMSS>/ mit tour.json,
#   spur.jsonl, zr/<cam>/<t_ms>.jpg + zr/<cam>.mp4, clips/<t_ms>_<cam>.mp4, gopro/<t0_ms>_<cam>.mp4; Funktionen wandern_tour,
#   wandern_touren, wandern_lesen, wandern_dir, wandern_kameras, wandern_start, wandern_ende, wandern_ereignis, wandern_marke,
#   wandern_bild, wandern_gopro_abschnitt; Haken WANDERN_BEI_ENDE / WANDERN_BEI_EREIGNIS / WANDERN_BEI_BILD.
# Hauptdatei: nur der Modus, die Rechte, die Haken an Taste / Klatschen / QR-Karte / Zusatzkamera (alter Ablauf zuerst, dann in
#   try die ZIP-Funktion) und der Modus-Wechsel. Der Programmtext steht in WANDERN_PY (ZIP, zd_exec): ohne ZIP gibt es die Kachel,
#   aber keine Tour (die Seite sagt «Zusatzdaten fehlen»). Der Live-Reiter bleibt unverändert.
# Test: werkzeuge/wandern_aufnahme_test.py.
# ----------------------------------------------------------------------------
WD_DEF = {"wandern_kams": [], "wandern_zr_s": 5.0, "wandern_clip_vor": 8.0, "wandern_clip_nach": 12.0, "wandern_warn_mb": 2000,
          "wandern_stop_mb": 500, "wandern_klatschen": 2, "wandern_knopf": True, "wandern_aktiv": ""}
for _k, _v in WD_DEF.items():
    CFG.setdefault(_k, json.loads(json.dumps(_v))); DEFAULTS.setdefault(_k, json.loads(json.dumps(_v)))
USER_SETTINGS_DENY.add("wandern_aktiv")                     # set by the tour itself, never from outside
WANDERN_BEI_ENDE = []        # fn(tour) after a tour ended (own thread) - W2: proposal + push «Video fertig»
WANDERN_BEI_EREIGNIS = []    # fn(tour, ereignis) after an event / mark
WANDERN_BEI_BILD = []        # fn(cam, t, bild) about once a second per camera while a tour runs (keep it quick)
WD_HOOK = {"on": False, "specs": set(), "dt": 0.18}         # which extra cameras hand over their picture (set by the zip code)

# ---- the mode (130): after «Own settings» in the tiles, calm like «Transport / rest» ---------------------------------------------
if not any(x[0] == "hike" for x in MODES):
    MODES.append(("hike", "🥾", "Hiking / tour"))
MODE_INFO["hike"] = ("On the way: no alarms, no deterrence. Start a tour: time-lapse and clips of the chosen cameras, the GoPro "
                     "records on its card, the track and your marks.")
MODE_SETS["hike"] = {"detection_on": False, "record": False, "timelapse_on": False, "patrol": False, "track_person": False,
                     "track_motion": False, "eco_on": False, "notify_prealarm": False}
for _wd_uc in ("camping", "wild", "holiday", "home"):
    if _wd_uc in USE_MODES and "hike" not in USE_MODES[_wd_uc]:
        USE_MODES[_wd_uc] = tuple(USE_MODES[_wd_uc]) + ("hike",)
PERM_POST["arm"].add("/api/wandern")                          # who may switch the mode may run a tour
PERM_GET["arm"] = tuple(PERM_GET["arm"]) + ("/wandern", "/api/wandern")
PERM_GET["rec"] = tuple(PERM_GET["rec"]) + ("/wandern/datei/",)
DE.update({"Hiking / tour": "Wandern / Tour", "Tour mark": "Tour-Marke",
           "On the way: no alarms, no deterrence. Start a tour: time-lapse and clips of the chosen cameras, the GoPro records on its card, the track and your marks.":
           "Unterwegs: keine Alarme, keine Abschreckung. Tour starten: Zeitraffer und Clips der gewählten Kameras, die GoPro nimmt auf ihrer Karte auf, dazu die Spur und deine Marken."})
for _wdL, _wdh, _wdm, _wdi in (("fr", "Randonnée / tour", "Repère de tour", "En route : pas d'alarmes, pas de dissuasion. Démarrer un tour : accéléré et clips des caméras choisies, la GoPro enregistre sur sa carte, avec la trace et tes repères."),
                       ("it", "Escursione / tour", "Segno del tour", "In cammino: niente allarmi, niente dissuasione. Avvia un tour: timelapse e clip delle telecamere scelte, la GoPro registra sulla sua scheda, con la traccia e i tuoi segni."),
                       ("rm", "Viandar / tura", "Marca da la tura", "Sin via: nagins alarms, nagina deterrenza. Cumenzar ina tura: accelerà e clips da las cameras tschernidas, la GoPro registrescha sin sia carta, cun il fastizi e tias marcas.")):
    TRX[_wdL].setdefault("Hiking / tour", _wdh); TRX[_wdL].setdefault("Tour mark", _wdm); TRX[_wdL].setdefault(MODE_INFO["hike"], _wdi)
del _wdL, _wdh, _wdm, _wdi                                   # never shadow a global (588 has a function «_h»)


def wandern_on():
    """a tour is running (answered by the zip; without it: never)"""
    return bool(WD_HOOK["on"])


def wandern_clap_listens():                                  # 250 asks this: the microphone counts claps during a tour
    return bool(WD_HOOK["on"]) and int(CFG.get("wandern_klatschen") or 0) in (2, 3)


_mode_set_wd = mode_set


# wraps: mode_set
def mode_set(m, who="web"):                                  # + 639zzzzzzw: leaving «Wandern» ends the tour; entering it disarms
    old = CFG.get("mode") or ""
    new = str(m or "")
    if old == "hike" and new != "hike" and WD_HOOK["on"]:
        try:
            wandern_ende("mode " + str(who))
        except Exception as e:                               # noqa: BLE001 - the mode switch always goes on
            log_event("sys", f"Tour: end with the mode failed ({type(e).__name__})"[:160])
    ok, err = _mode_set_wd(m, who)
    if ok and new == "hike" and old != "hike":
        disarm()                                             # calm like «Transport / rest»: no alarm, no deterrence
    return ok, err


_mode_disarms_wd = mode_disarms


# wraps: mode_disarms
def mode_disarms(m, gamer_watch=None):                       # + 639zzzzzzw: «Wandern» switches the protection off (PIN rules)
    if str(m or "") == "hike" and (CFG.get("mode") or "") != "hike" and CFG.get("armed"):
        return True
    return _mode_disarms_wd(m, gamer_watch)


_mode_state_wd = mode_state


# wraps: mode_state
def mode_state():                                            # + 639zzzzzzw: the tile «Wandern» after «Own settings», the tour in short
    d = _mode_state_wd()
    for x in d.get("list") or []:
        if x.get("id") == "hike":
            x["after"] = True
    try:
        t = wandern_tour()
        d["wandern"] = {"zip": True, "laeuft": bool(t and t.get("laeuft")), "id": (t or {}).get("id", "")}
    except NameError:
        d["wandern"] = {"zip": False, "laeuft": False, "id": ""}
    return d


# ---- hand marks: the old flow first, then (in try) the zip -------------------------------------------------------------------
_led_button_event_wd = led_button_event


# wraps: led_button_event
def led_button_event(name, ev, src="GPIO"):                  # + 639zzzzzzw: «acknowledge» short with nothing to acknowledge = tour mark
    idle = name == "ack" and ev == "short" and not LED.get("alarm") and not (SOUND.get("playing") if "SOUND" in globals() else False)
    r = _led_button_event_wd(name, ev, src)
    if idle and WD_HOOK["on"] and CFG.get("wandern_knopf", True):
        try:
            wandern_marke("knopf", "")
        except Exception as e:                               # noqa: BLE001
            log_event("sys", f"Tour mark (button): {type(e).__name__}"[:120])
    return r


_clap_action_wd = clap_action


# wraps: clap_action
def clap_action(n):                                          # + 639zzzzzzw: n× clapping during a tour = mark (only when n× does nothing else)
    _clap_action_wd(n)
    if not WD_HOOK["on"] or n != int(CFG.get("wandern_klatschen") or 0):
        return
    act = str(CFG.get(f"clap_{n}") or "none")
    if CFG.get("clap_on") and act != "none":
        return
    if n == 2 and blinki_clap_listens():
        return
    try:
        wandern_marke("klatschen", "")
        SOUNDEV.update(last_act="🥾 " + tr("Tour mark"), last_act_t=time.time())
    except Exception as e:                                   # noqa: BLE001
        log_event("sys", f"Tour mark (clap): {type(e).__name__}"[:120])


# ---- QR card «🥾 Tour mark» (639zzp, command W) -------------------------------------------------------------------------------
QRK_CMDS["W"] = ("hike_mark", "🥾", "Tour mark")
if "W" not in QRK_CMD_ORDER:
    QRK_CMD_ORDER = QRK_CMD_ORDER + "W"
_qrk_make_param_wd = qrk_make_param
_qrk_what_wd = qrk_what
_qrk_exec_wd = qrk_exec


# wraps: qrk_make_param
def qrk_make_param(cmd, d):                                  # + 639zzzzzzw
    return ("", "") if cmd == "W" else _qrk_make_param_wd(cmd, d)


# wraps: qrk_what
def qrk_what(card, lang=None, icon=True):                    # + 639zzzzzzw
    if card.get("cmd") == "W":
        return ("🥾 " if icon else "") + tr("Tour mark", norm_lang(lang))
    return _qrk_what_wd(card, lang, icon)


# wraps: qrk_exec
def qrk_exec(card, img, who="QR card"):                      # + 639zzzzzzw: the card «W» sets a tour mark (only during a tour)
    if card.get("cmd") != "W":
        return _qrk_exec_wd(card, img, who)
    if not WD_HOOK["on"]:
        return False, "no tour running"
    try:
        ok, err, _nr = wandern_marke("qr", str(card.get("name") or ""))
        return ok, err
    except NameError:
        return False, "unknown command"


# ---- the extra cameras hand over their picture while a tour runs (no copy otherwise) -------------------------------------------
_wd_extracam_process = ExtraCam._process


def _wd_extracam_process_hook(self, frame, bg):              # + 639zzzzzzw
    if WD_HOOK["on"] and self.spec in WD_HOOK["specs"]:
        t = time.time()
        if t - getattr(self, "wd_t", 0.0) >= WD_HOOK["dt"]:
            try:
                self.wd_bild = (t, frame.copy()); self.wd_t = t
            except Exception:                                # noqa: BLE001 - never stops the camera
                pass
    return _wd_extracam_process(self, frame, bg)


# wraps: ExtraCam._process (440)
ExtraCam._process = _wd_extracam_process_hook


# ---- the page /wandern (into the zip as a top-level literal) -----------------------------------------------------------------
WANDERN_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1,viewport-fit=cover">
<meta name="referrer" content="no-referrer">
<title>MoveEye - Tour</title>
<style>
/*BASECSS*/
main.ui{padding-bottom:60px}
/* owner 23.12.2026, sketch: ready + one large button, the cameras folded, the last tours as rows, the video of a tour */
.wd-hd{padding:18px 14px;text-align:center}.wd-hd .e{font-size:42px;line-height:1.2}.wd-hd h3{margin:4px 0 2px;font-size:19px;font-weight:500}
.wd-warn{color:var(--yel);font-size:14px;line-height:1.35;margin:8px 4px 0}.wd-bad{color:var(--red);font-weight:500}.wd-mut{margin:10px 4px 0}
.u-row.off{opacity:.5}#wd-stats{margin-top:14px;text-align:left}#wd-stats .u-tile{min-height:0;background:var(--u-ic);border:0}#wd-stats .u-n{font-size:20px}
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
  <h2 class="u-h"><span class="u-ic">🥾</span><span data-i18n="Hiking / tour">Hiking / tour</span></h2>
  <section id="wd-box"><p class="u-mut" data-i18n="Loading …">Loading …</p></section>
  <section id="wd-old" hidden><h3 class="u-sub" data-i18n="Last tours">Last tours</h3><div class="u-bl" id="wd-tours"></div></section>
  <div class="u-bl" data-u-set><a class="u-row u-go" href="/wandern/video"><span class="u-ic">🎬</span><span class="u-t" data-i18n="Video of the tour">Video of the tour</span></a></div>
</main>
<div id="toast"></div>
<script>
/*COMMON*/
Object.assign(I18N.de, /*WDDE*/{});
const L = () => LANG || "en";
const E = (tag, cls, text) => el(tag, cls, text);
let S = null, KEY = "", TK = "", GEO = {id: null, last: 0, err: ""};
function hm(s) { s = Math.max(0, Math.round(s)); const h = Math.floor(s / 3600), m = Math.floor(s % 3600 / 60), x = s % 60;
  return (h ? h + ":" + String(m).padStart(2, "0") : m) + ":" + String(x).padStart(2, "0"); }
function day(ts) { try { return new Date(ts * 1000).toLocaleString([], {day: "2-digit", month: "2-digit", hour: "2-digit", minute: "2-digit"}); } catch (e) { return ""; } }
async function load() {
  let j; try { j = await (await fetch("/api/wandern?lang=" + L(), {cache: "no-store"})).json(); } catch (e) { return; }
  S = j; paint();
}
async function act(d) { const r = await post("/api/wandern", Object.assign({lang: L()}, d)); if (!r.ok) toast("⚠ " + (r.error || t("Not done"))); await load(); return r; }
function geoOn(on) {
  if (!on) { if (GEO.id !== null && navigator.geolocation) navigator.geolocation.clearWatch(GEO.id); GEO.id = null; return; }
  if (GEO.id !== null) return;
  if (!window.isSecureContext || !navigator.geolocation) { GEO.err = t("The phone shares its GPS only over HTTPS (secure address) - MoveEye uses its own position."); return; }
  GEO.id = navigator.geolocation.watchPosition(p => {
    const now = Date.now(); if (now - GEO.last < 10000) return; GEO.last = now; GEO.err = "";
    post("/api/wandern", {action: "spur", lat: p.coords.latitude, lon: p.coords.longitude, alt: p.coords.altitude, acc: p.coords.accuracy});
  }, e => { GEO.err = t("No GPS from the phone") + " (" + (e.message || e.code) + ")"; }, {enableHighAccuracy: true, maximumAge: 15000, timeout: 30000});
}
function paint() {
  const box = $("#wd-box"); if (!S) return;
  if (!S.zip) { box.textContent = ""; box.appendChild(E("p", "wd-warn", t("Additional data missing - update MoveEye"))); return; }
  const T = S.tour, run = !!(T && T.laeuft);
  geoOn(run);
  const key = JSON.stringify([run, T && T.id, T && T.abschluss, S.kams.map(k => [k.id, k.ok, k.label]), LANG]);
  if (key !== KEY) { KEY = key; build(box, T, run); }
  if (run || (T && T.abschluss === "running")) upd(T);
  const ul = $("#wd-tours"), tk = JSON.stringify([S.touren, LANG]); if (tk === TK) return; TK = tk; ul.textContent = ""; $("#wd-old").hidden = !(S.touren || []).length;
  (S.touren || []).forEach(x => { const li = E("details", "u-fold"), sm = E("summary", "u-row u-go"), tx = E("span", "u-t", x.name || t("Tour")), li2 = E("div", ""); li.dataset.mwbSkip = "";
    tx.append(E("small", "", day(x.start) + " · " + x.ereignisse + " " + t("events") + " · " + x.clips + " " + t("clips"))); sm.append(UI.ic("🥾"), tx, E("span", "u-v", hm((x.ende || x.start) - x.start))); li.append(sm, li2);
    (x.videos || []).forEach(v => { const a = UI.row({ic: "▶", t: v.label, href: "/wandern/datei/" + x.id + "/" + v.datei}); a.target = "_blank"; li2.appendChild(a); });
    ul.appendChild(li); });
}
function build(box, T, run) {
  box.textContent = "";
  if (!run) {
    const hd = E("div", "u-bl wd-hd"); hd.append(E("div", "e", "🥾"), E("h3", "", t("Ready for a tour")), E("div", "u-mut", t("Records the way, pictures and animals"))); box.appendChild(hd);
    const g = E("div", ""), cnt = E("span", "u-v"), n = () => { cnt.textContent = g.querySelectorAll("input:checked").length + " " + t("chosen"); };
    S.kams.forEach(k => { const r = UI.sw({ic: k.icon, t: t(k.titel), sub: [k.label === t(k.titel) || k.label === k.titel ? "" : k.label, k.ok ? "" : t("not connected")].filter(Boolean).join(" · "),
        checked: k.ok && (!(S.cfg.kams || []).length || S.cfg.kams.includes(k.id)), fn: n}), cb = r.querySelector("input"); cb.value = k.id; cb.disabled = !k.ok; if (!k.ok) r.classList.add("off"); g.appendChild(r); });
    const b = E("button", "u-btn", t("Start a tour")); b.type = "button"; b.id = "wd-start";
    b.onclick = () => { const kams = [...g.querySelectorAll("input:checked")].map(x => x.value);
      if (!kams.length) { toast(t("Choose at least one camera.")); return; } act({action: "start", kams: kams, name: nm.value}); };
    hd.appendChild(b); if (T && T.abschluss === "running") box.appendChild(E("p", "wd-warn", "⏳ " + t("The last tour is being finished (time-lapse, GoPro sections) …")));
    const bl = E("div", "u-bl"), fo = E("details", "u-fold"), sm = E("summary", "u-row u-go"); fo.id = "wd-kams"; fo.dataset.mwbSkip = ""; sm.append(UI.ic("📷"), E("span", "u-t", t("Cameras")), cnt); fo.append(sm, g); bl.appendChild(fo); n();
    const lb = E("label", "u-f"), nm = document.createElement("input"); lb.style.cssText = "margin:0;padding:8px 12px 12px;border-top:.5px solid var(--line)"; nm.type = "text"; nm.maxLength = 40; nm.placeholder = t("Name of the tour (optional)"); nm.setAttribute("aria-label", nm.placeholder); nm.id = "wd-name";
    lb.appendChild(nm); bl.appendChild(lb); box.appendChild(bl);
    box.appendChild(E("p", "u-mut wd-mut", t("Calm like «Transport / rest»: no alarms, no deterrence. Marks: button «acknowledge» short, clapping twice, the QR card «Tour mark» or the button here.")));
    return;
  }
  const hd = E("div", "u-bl wd-hd"); hd.append(E("div", "e", "🥾"), E("h3", "", (T.name || t("Tour")) + " · " + t("running"))); box.appendChild(hd);
  const st = E("div", "u-grid"); st.id = "wd-stats"; hd.appendChild(st);
  const B = (id, tx, cls, fn) => { const b = E("button", "u-btn" + cls, tx); b.type = "button"; b.id = id; b.onclick = fn; hd.appendChild(b); };
  B("wd-mark", "📍 " + t("Set a mark"), "", async () => { const r = await act({action: "marke", quelle: "handy"}); if (r.ok) toast("📍 " + t("Mark set")); });
  B("wd-end", t("End the tour"), " u-red", () => { if (confirm(t("End the tour now?"))) act({action: "ende"}); });
  const info = E("div", ""); info.id = "wd-info"; box.appendChild(info);
}
function upd(T) {
  const st = $("#wd-stats"); if (!st || !T) return; st.textContent = "";
  const s = (a, b) => { st.appendChild(UI.num({n: a, t: b})); };
  s(hm(T.dauer), t("Duration"));
  (T.kameras || []).forEach(k => s(String(k.bilder), k.icon + " " + t(k.titel) + " · " + t("pictures") + (k.clips ? " · " + k.clips + " " + t("clips") : "")));
  s(String(T.marken), t("marks")); s(String(T.punkte), t("track points") + (T.spur_quelle ? " · " + t(T.spur_quelle) : ""));
  const sp = T.speicher || {}; s((sp.frei_mb >= 1024 ? (sp.frei_mb / 1024).toFixed(1) + " GB" : sp.frei_mb + " MB"), t("free memory"));
  const info = $("#wd-info"); info.textContent = "";
  if (sp.voll) info.appendChild(E("p", "wd-warn wd-bad", "⚠ " + t("Memory full: no new pictures and clips - the GoPro records on.")));
  else if (sp.warn) info.appendChild(E("p", "wd-warn", "⚠ " + t("Little memory left - the tour will stop recording soon.")));
  (T.gopro || []).forEach(g => info.appendChild(E("p", g.karte ? "u-mut wd-mut" : "wd-warn", "📹 " + g.label + ": " + (g.karte ? "⏺ " + t("records on its card") : t("records on the Pi (live picture)"))
    + (g.hinweis ? " · " + g.hinweis : ""))));
  (T.hinweise || []).forEach(h => info.appendChild(E("p", "wd-warn", "ℹ " + h)));
  if (GEO.err) info.appendChild(E("p", "u-mut wd-mut", "📍 " + GEO.err));
}
(async () => { await initAppearance(); load(); setInterval(load, 2000); })();
/*ALERTS*/
</script></body></html>
"""


WANDERN_PY = r'''
import collections as _wd_coll

# ---- texts (5 languages: key = English, then de, fr, it, rm) ------------------------------------------------------------------
_HX_WD = {
    "Ready for a tour": ("Bereit für eine Tour", "Prêt pour un tour", "Pronto per un tour", "Pront per ina tura"),
    "Records the way, pictures and animals": ("Zeichnet Weg, Bilder und Tiere auf", "Enregistre le chemin, des images et des animaux", "Registra il percorso, immagini e animali", "Registrescha la via, maletgs ed animals"),
    "Video of the tour": ("Video zur Tour", "Vidéo de la randonnée", "Video dell’escursione", "Video da la tura"), "chosen": ("gewählt", "choisi", "scelto", "tschernì"),
    "Tour": ("Tour", "Tour", "Tour", "Tura"),
    "Start a tour": ("Tour starten", "Démarrer un tour", "Avvia un tour", "Cumenzar ina tura"),
    "End the tour": ("Tour beenden", "Terminer le tour", "Termina il tour", "Terminar la tura"),
    "End the tour now?": ("Tour jetzt beenden?", "Terminer le tour maintenant ?", "Terminare il tour adesso?", "Terminar la tura ussa?"),
    "Set a mark": ("Marke setzen", "Poser un repère", "Metti un segno", "Metter ina marca"),
    "Mark set": ("Marke gesetzt", "Repère posé", "Segno messo", "Marca messa"),
    "running": ("läuft", "en cours", "in corso", "en funcziun"),
    "Duration": ("Dauer", "Durée", "Durata", "Durada"),
    "pictures": ("Bilder", "images", "immagini", "maletgs"),
    "clips": ("Clips", "clips", "clip", "clips"),
    "events": ("Ereignisse", "événements", "eventi", "eveniments"),
    "marks": ("Marken", "repères", "segni", "marcas"),
    "track points": ("Spurpunkte", "points de trace", "punti traccia", "puncts dal fastizi"),
    "free memory": ("Speicher frei", "mémoire libre", "memoria libera", "memoria libra"),
    "phone": ("Handy", "téléphone", "telefono", "telefonin"),
    "GPS module": ("GPS-Modul", "module GPS", "modulo GPS", "modul GPS"),
    "position of MoveEye": ("Ort von MoveEye", "position de MoveEye", "posizione di MoveEye", "lieu da MoveEye"),
    "Last tours": ("Letzte Touren", "Derniers tours", "Ultimi tour", "Ultimas turas"),
    "Loading …": ("Lädt …", "Chargement …", "Caricamento …", "Chargiar …"),
    "Not done": ("Nicht ausgeführt", "Pas fait", "Non fatto", "Betg fatg"),
    "not connected": ("nicht verbunden", "pas connectée", "non collegata", "betg colliada"),
    "Head camera": ("Kopfkamera", "Caméra de la tête", "Telecamera della testa", "Camera dal chau"),
    "Wide camera": ("Weitwinkel", "Grand angle", "Grandangolo", "Largangul"),
    "Thermal camera": ("Wärmebild", "Caméra thermique", "Termocamera", "Camera termica"),
    "GoPro": ("GoPro", "GoPro", "GoPro", "GoPro"),
    "Other camera": ("Weitere Kamera", "Autre caméra", "Altra telecamera", "Autra camera"),
    "Name of the tour (optional)": ("Name der Tour (freiwillig)", "Nom du tour (facultatif)", "Nome del tour (facoltativo)", "Num da la tura (facultativ)"),
    "Choose the cameras. Only connected cameras can be chosen.": ("Kameras wählen. Nur verbundene Kameras sind wählbar.",
        "Choisis les caméras. Seules les caméras connectées peuvent être choisies.", "Scegli le telecamere. Solo quelle collegate si possono scegliere.",
        "Tscherna las cameras. Mo cameras colliadas èn da tscherner."),
    "Choose at least one camera.": ("Mindestens eine Kamera wählen.", "Choisis au moins une caméra.", "Scegli almeno una telecamera.", "Tscherna almain ina camera."),
    "Calm like «Transport / rest»: no alarms, no deterrence. Marks: button «acknowledge» short, clapping twice, the QR card «Tour mark» or the button here.":
        ("Ruhig wie «Transport / Ruhe»: keine Alarme, keine Abschreckung. Marken: Taste «Quittieren» kurz, zweimal klatschen, die QR-Karte «Tour-Marke» oder der Knopf hier.",
         "Calme comme « Transport / repos » : pas d'alarmes, pas de dissuasion. Repères : bouton « acquitter » court, taper deux fois des mains, la carte QR « Repère de tour » ou le bouton ici.",
         "Tranquillo come «Trasporto / riposo»: niente allarmi, niente dissuasione. Segni: tasto «conferma» breve, battere due volte le mani, la carta QR «Segno del tour» o il pulsante qui.",
         "Quiet sco «Transport / ruaus»: nagins alarms, nagina deterrenza. Marcas: tasta «quittar» curt, batter duas giadas cun ils mauns, la carta QR «Marca da la tura» u il buttun qua."),
    "The last tour is being finished (time-lapse, GoPro sections) …": ("Die letzte Tour wird fertig gemacht (Zeitraffer, GoPro-Abschnitte) …",
        "Le dernier tour est en cours de finition (accéléré, extraits GoPro) …", "L'ultimo tour viene completato (timelapse, sezioni GoPro) …",
        "L'ultima tura vegn terminada (accelerà, parts da la GoPro) …"),
    "Memory full: no new pictures and clips - the GoPro records on.": ("Speicher voll: keine neuen Bilder und Clips – die GoPro nimmt weiter auf.",
        "Mémoire pleine : plus de nouvelles images ni clips – la GoPro continue d'enregistrer.", "Memoria piena: niente nuove immagini e clip – la GoPro continua a registrare.",
        "Memoria plaina: nagins novs maletgs e clips – la GoPro registrescha vinavant."),
    "Little memory left - the tour will stop recording soon.": ("Wenig Speicher frei – die Tour hört bald auf aufzunehmen.",
        "Il reste peu de mémoire – le tour arrêtera bientôt d'enregistrer.", "Resta poca memoria – il tour smetterà presto di registrare.",
        "Pauca memoria libra – la tura chala prest da registrar."),
    "records on its card": ("nimmt auf ihrer Karte auf", "enregistre sur sa carte", "registra sulla sua scheda", "registrescha sin sia carta"),
    "records on the Pi (live picture)": ("Aufnahme auf dem Pi (Livebild)", "enregistrement sur le Pi (image en direct)", "registrazione sul Pi (immagine dal vivo)",
                                         "registraziun sin il Pi (maletg live)"),
    "The phone shares its GPS only over HTTPS (secure address) - MoveEye uses its own position.":
        ("Das Handy teilt sein GPS nur über HTTPS (sichere Adresse) – MoveEye nimmt seinen eigenen Ort.",
         "Le téléphone ne partage son GPS que par HTTPS (adresse sécurisée) – MoveEye utilise sa propre position.",
         "Il telefono condivide il GPS solo via HTTPS (indirizzo sicuro) – MoveEye usa la propria posizione.",
         "Il telefonin parta ses GPS mo via HTTPS (adressa segira) – MoveEye dovra ses agen lieu."),
    "No GPS from the phone": ("Kein GPS vom Handy", "Pas de GPS du téléphone", "Nessun GPS dal telefono", "Nagin GPS dal telefonin"),
    "Additional data missing - update MoveEye": ("Zusatzdaten fehlen – MoveEye aktualisieren", "Données supplémentaires manquantes – mettre MoveEye à jour",
                                                 "Dati aggiuntivi mancanti – aggiorna MoveEye", "Datas supplementaras mancan – actualisar MoveEye"),
    "no tour running": ("keine Tour läuft", "aucun tour en cours", "nessun tour in corso", "nagina tura en funcziun"),
    "a tour is running already": ("es läuft schon eine Tour", "un tour est déjà en cours", "un tour è già in corso", "i va gia ina tura"),
    "choose at least one connected camera": ("mindestens eine verbundene Kamera wählen", "choisis au moins une caméra connectée",
                                             "scegli almeno una telecamera collegata", "tscherna almain ina camera colliada"),
    "the memory is full": ("der Speicher ist voll", "la mémoire est pleine", "la memoria è piena", "la memoria è plaina"),
    "the last tour is still being finished": ("die letzte Tour wird noch fertig gemacht", "le dernier tour est encore en finition",
                                              "l'ultimo tour viene ancora completato", "l'ultima tura vegn anc terminada"),
    "invalid position": ("ungültiger Ort", "position invalide", "posizione non valida", "lieu nunvalid"),
    "Tour started": ("Tour gestartet", "Tour démarré", "Tour avviato", "Tura cumenzada"),
    "Tour ended": ("Tour beendet", "Tour terminé", "Tour terminato", "Tura terminada"),
    "Tour: little memory left - %d MB free. Below %d MB the tour stops recording pictures and clips.":
        ("Tour: wenig Speicher frei – %d MB. Unter %d MB nimmt die Tour keine Bilder und Clips mehr auf.",
         "Tour : peu de mémoire libre – %d Mo. Sous %d Mo, le tour n'enregistre plus d'images ni de clips.",
         "Tour: poca memoria libera – %d MB. Sotto %d MB il tour non registra più immagini e clip.",
         "Tura: pauca memoria libra – %d MB. Sut %d MB na registrescha la tura nagins maletgs e clips pli."),
    "Tour: memory full - no new pictures and clips. The GoPro records on.": ("Tour: Speicher voll – keine neuen Bilder und Clips. Die GoPro nimmt weiter auf.",
        "Tour : mémoire pleine – plus de nouvelles images ni clips. La GoPro continue d'enregistrer.",
        "Tour: memoria piena – niente nuove immagini e clip. La GoPro continua a registrare.",
        "Tura: memoria plaina – nagins novs maletgs e clips. La GoPro registrescha vinavant."),
    "Labs: MoveEye cannot switch the card itself - show the start code again (it now says «copy to the card»).":
        ("Labs: MoveEye kann die Karte nicht selbst schalten – den Start-Code neu zeigen (er sagt jetzt «Kopie auf die Karte»).",
         "Labs : MoveEye ne peut pas commander la carte lui-même – remontre le code de démarrage (il contient maintenant « copie sur la carte »).",
         "Labs: MoveEye non può comandare la scheda da solo – mostra di nuovo il codice di avvio (ora dice «copia sulla scheda»).",
         "Labs: MoveEye na po betg cumandar la carta sez – mussar danovamain il code da start (el di ussa «copia sin la carta»)."),
    "the sections stay on the card (no access to its files over this way)": ("die Abschnitte bleiben auf der Karte (kein Zugriff auf die Dateien über diesen Weg)",
        "les extraits restent sur la carte (pas d'accès aux fichiers par cette voie)", "le sezioni restano sulla scheda (nessun accesso ai file con questa via)",
        "las parts restan sin la carta (nagin access a las datotecas via questa via)"),
    "fetching sections needs COHN (HERO12 and newer in the home Wi-Fi)": ("Abschnitte holen braucht COHN (HERO12 und neuer im Heim-WLAN)",
        "récupérer des extraits demande COHN (HERO12 et plus récentes dans le Wi-Fi de la maison)",
        "prendere le sezioni richiede COHN (HERO12 e più recenti nel Wi-Fi di casa)", "prender parts dovra COHN (HERO12 e pli novas en il WLAN da chasa)"),
    "this GoPro way cannot record on the card": ("dieser GoPro-Weg kann nicht auf der Karte aufnehmen", "cette voie GoPro ne peut pas enregistrer sur la carte",
                                                 "questa via GoPro non può registrare sulla scheda", "questa via da la GoPro na po betg registrar sin la carta"),
    "the GoPro did not start recording": ("die GoPro hat die Aufnahme nicht gestartet", "la GoPro n'a pas démarré l'enregistrement",
                                          "la GoPro non ha avviato la registrazione", "la GoPro n'ha betg cumenzà la registraziun"),
    "no recording of this tour on the card": ("keine Aufnahme dieser Tour auf der Karte", "aucun enregistrement de ce tour sur la carte",
                                              "nessuna registrazione di questo tour sulla scheda", "nagina registraziun da questa tura sin la carta"),
    "the GoPro files are not reachable": ("die Dateien der GoPro sind nicht erreichbar", "les fichiers de la GoPro sont inaccessibles",
                                          "i file della GoPro non sono raggiungibili", "las datotecas da la GoPro n'èn betg cuntanschiblas"),
    "this time is not on the card": ("diese Zeit ist nicht auf der Karte", "ce moment n'est pas sur la carte", "questo momento non è sulla scheda",
                                     "quest temp n'è betg sin la carta"),
    "ffmpeg missing": ("ffmpeg fehlt", "ffmpeg manque", "manca ffmpeg", "ffmpeg manca"),
    "unknown tour": ("unbekannte Tour", "tour inconnu", "tour sconosciuto", "tura nunenconuschenta"),
    "unknown camera": ("unbekannte Kamera", "caméra inconnue", "telecamera sconosciuta", "camera nunenconuschenta"),
    "Continued after a restart.": ("Nach einem Neustart fortgesetzt.", "Poursuivi après un redémarrage.", "Continuato dopo un riavvio.", "Cuntinuà suenter in reaviar."),
    "Tour …": ("Tour …", "Tour …", "Tour …", "Tura …"),
    "Tour running": ("Tour läuft", "Tour en cours", "Tour in corso", "Tura en funcziun"),
    "Cameras": ("Kameras", "Caméras", "Telecamere", "Cameras"),
}
hx_register(_HX_WD)

# ---- constants and state ------------------------------------------------------------------------------------------------------
WD_FORMAT = 1
WD_ID_RE = re.compile(r"^\d{8}-\d{6}$")
WD_CLIP_FPS = 5.0                 # pictures per second in the ring buffer / the clips
WD_CLIP_W = 1280                  # clips: at most this wide
WD_ZR_W = 1920                    # time-lapse pictures: at most this wide
WD_ZR_FPS = 25                    # the time-lapse video
WD_RING_S = 30.0                  # at most this much «before» (memory: ~5 fps × 30 s × ~80 kB per camera)
WD_SAVE_S = 5.0
WD_SPUR_S = 10.0
WD_FREI_S = 15.0
WD_GP_DELAY = 0.8                 # s: the GoPro starts writing about this long after the command
WD_ART = {"kopf": ("📷", "Head camera"), "weit": ("🔭", "Wide camera"), "waerme": ("🌡", "Thermal camera"), "gopro": ("📹", "GoPro"),
          "extra": ("🎥", "Other camera")}
WD = {"lock": threading.RLock(), "tour": None, "cams": {}, "thread": None, "stop": False, "dirty": False, "save_t": 0.0, "spur_t": 0.0,
      "frei_t": 0.0, "frei_test": None, "abschluss": None, "resumed": False, "last_handy": 0.0}
WD_GP_WEGE = {}                   # GoPro way -> {"rec": fn(dev, on) -> (karte?, hinweis), "medien": fn(dev) -> {"base", "liste", "headers", "ssl"} | None}


def wandern_dir(tour_id):
    return os.path.join(rec_dir(), "wandern", str(tour_id))


def _wd_now():
    return time.time()


def _wd_log(text):
    log_event("sys", ("Tour: " + str(text))[:300])


def _wd_write_json(path, d):
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.replace(tmp, path)


def _wd_save(force=False):
    with WD["lock"]:
        t = WD["tour"]
        if t is None or not (force or WD["dirty"]):
            return
        WD["dirty"] = False; WD["save_t"] = _wd_now()
        try:
            _wd_write_json(os.path.join(wandern_dir(t["id"]), "tour.json"), t)
        except OSError as e:
            _wd_log(f"tour.json not written ({e.__class__.__name__})")


def wandern_lesen(tour_id):
    if not WD_ID_RE.match(str(tour_id or "")):
        return None
    with WD["lock"]:
        t = WD["tour"]
        if t is not None and t["id"] == tour_id:
            return json.loads(json.dumps(t))
    try:
        with open(os.path.join(wandern_dir(tour_id), "tour.json"), encoding="utf-8") as f:
            return json.load(f)
    except (OSError, ValueError):
        return None


def wandern_tour():
    """the running tour (or the one being finished) - a copy"""
    with WD["lock"]:
        t = WD["tour"]
        return json.loads(json.dumps(t)) if t is not None else None


def wandern_touren(n=10):
    base = os.path.join(rec_dir(), "wandern")
    try:
        ids = sorted((x for x in os.listdir(base) if WD_ID_RE.match(x)), reverse=True)
    except OSError:
        ids = []
    out = []
    for i in ids[:n]:
        t = wandern_lesen(i)
        if not t:
            continue
        vids = [{"label": WD_ART.get(k.get("art"), ("", ""))[0] + " " + tr(WD_ART.get(k.get("art"), ("", "Other camera"))[1]),
                 "datei": (t.get("zeitraffer") or {}).get(k["id"], {}).get("video")} for k in t.get("kameras") or []]
        out.append({"id": t["id"], "name": t.get("name") or "", "start": t.get("start"), "ende": t.get("ende"), "laeuft": bool(t.get("laeuft")),
                    "ereignisse": len(t.get("ereignisse") or []), "clips": len(t.get("clips") or []), "marken": len(t.get("marken") or []),
                    "punkte": int(t.get("punkte") or 0), "videos": [v for v in vids if v["datei"]]})
    return out


# ---- cameras ------------------------------------------------------------------------------------------------------------------
def _wd_art(spec):
    s = str(spec or "")
    if s.startswith("gopro:"):
        return "gopro", "gopro-" + s[6:]
    if s and s == str(CFG.get("kopf_ov") or ""):
        return "weit", "weit"
    return "extra", ""


def wandern_kameras():
    """[{"id", "art", "label", "spec", "ok"}] - the head camera, every extra camera, the thermal camera"""
    out = []
    w = WATCH_REF.get("w")
    out.append({"id": "kopf", "art": "kopf", "spec": STATE.get("source_id") or CFG.get("source") or "",
                "label": STATE.get("source_label") or tr("Head camera"),
                "ok": w is not None and STATE.get("source_status") == "connected" and getattr(w, "frame_out", None) is not None})
    seen = set()
    for i, c in enumerate(list(CAMS)):
        art, cid = _wd_art(c.spec)
        if not cid or cid in seen:
            cid = "cam%d" % (i + 1) if art == "extra" or cid in seen else cid
        seen.add(cid)
        out.append({"id": cid, "art": art, "spec": c.spec, "label": getattr(c, "label", "") or c.spec, "ok": getattr(c, "status", "") == "connected"})
    th = globals().get("THERMAL")
    if th is not None or CFG.get("thermal_on"):
        out.append({"id": "waerme", "art": "waerme", "spec": str(CFG.get("thermal_source") or ""), "label": tr("Thermal camera"),
                    "ok": th is not None and getattr(th, "frame", None) is not None and _wd_now() - float(getattr(th, "t", 0.0) or 0.0) < 5.0})
    for k in out:
        k["icon"], k["titel"] = WD_ART[k["art"]]
    return out


def _wd_grab(cam):
    """(t, BGR picture) of a camera of the tour, or None"""
    cid, spec = cam["id"], cam.get("spec")
    if cid == "kopf":
        w = WATCH_REF.get("w")
        if w is None:
            return None
        w.clean_until = _wd_now() + 3.0                     # 410: the pure picture, without HUD and marks
        f = getattr(w, "frame_clean", None)
        return (float(getattr(w, "frame_clean_t", 0.0) or 0.0), f) if f is not None else None
    if cid == "waerme":
        th = globals().get("THERMAL")
        f = getattr(th, "frame", None) if th is not None else None
        if f is None:
            return None
        try:
            if f.ndim == 2 or f.dtype != np.uint8:
                g = cv2.normalize(f.astype(np.float32), None, 0, 255, cv2.NORM_MINMAX).astype(np.uint8)
                f = cv2.applyColorMap(g if g.ndim == 2 else cv2.cvtColor(g, cv2.COLOR_BGR2GRAY), cv2.COLORMAP_INFERNO)
            if f.shape[1] < 320:
                f = cv2.resize(f, (f.shape[1] * 4, f.shape[0] * 4), interpolation=cv2.INTER_NEAREST)
        except Exception:                                    # noqa: BLE001
            return None
        return float(getattr(th, "t", 0.0) or 0.0), f
    c = next((x for x in list(CAMS) if x.spec == spec), None)
    b = getattr(c, "wd_bild", None) if c is not None else None
    return b if b and b[1] is not None else None


def _wd_fit(img, wmax):
    h, w = img.shape[:2]
    if w <= wmax:
        return img
    return cv2.resize(img, (wmax, max(2, int(round(h * wmax / w))) // 2 * 2), interpolation=cv2.INTER_AREA)


# ---- memory -------------------------------------------------------------------------------------------------------------------
def _wd_frei_mb(path=None):
    if WD["frei_test"] is not None:                          # tests
        return int(WD["frei_test"])
    try:
        return int(shutil.disk_usage(path or rec_dir()).free / 1048576)
    except OSError:
        return 0


def _wd_push(text):
    try:
        w = WATCH_REF.get("w")
        n = getattr(w, "notifier", None) if w is not None else None
        if n is not None:
            n.info(text, title="{name}: 🥾 " + tr("Tour"))
    except Exception as e:                                   # noqa: BLE001
        _wd_log(f"push: {type(e).__name__}")


def _wd_check_frei(t):
    frei = _wd_frei_mb(wandern_dir(t["id"]))
    warn_mb, stop_mb = int(CFG.get("wandern_warn_mb") or 2000), int(CFG.get("wandern_stop_mb") or 500)
    sp = t.setdefault("speicher", {"frei_mb": frei, "warn": False, "voll": False})
    sp["frei_mb"] = frei
    if frei < stop_mb and not sp.get("voll"):
        sp["voll"] = True; sp["warn"] = True
        _wd_log(f"memory full ({frei} MB free) - no new pictures and clips, the GoPro records on")
        _wd_push(tr("Tour: memory full - no new pictures and clips. The GoPro records on."))
    elif frei >= stop_mb + 100 and sp.get("voll"):
        sp["voll"] = False
        _wd_log(f"memory free again ({frei} MB) - recording goes on")
    if frei < warn_mb and not sp.get("warn"):
        sp["warn"] = True
        _wd_log(f"little memory left ({frei} MB free)")
        _wd_push(tr("Tour: little memory left - %d MB free. Below %d MB the tour stops recording pictures and clips.") % (frei, stop_mb))
    elif frei >= warn_mb + 200 and sp.get("warn") and not sp.get("voll"):
        sp["warn"] = False
    WD["dirty"] = True


# ---- track --------------------------------------------------------------------------------------------------------------------
def wandern_spur(lat, lon, alt=None, acc=None, quelle="handy", t=None):
    """one point of the track -> (ok, error)"""
    try:
        lat, lon = float(lat), float(lon)
        alt = None if alt in (None, "") else round(float(alt), 1)
        acc = None if acc in (None, "") else round(float(acc), 1)
    except (TypeError, ValueError):
        return False, "invalid position"
    if not (-90 <= lat <= 90 and -180 <= lon <= 180) or (lat == 0 and lon == 0) or (alt is not None and not -500 < alt < 9000):
        return False, "invalid position"
    with WD["lock"]:
        tr_ = WD["tour"]
        if tr_ is None or not tr_.get("laeuft"):
            return False, "no tour running"
        p = {"t": round(float(t or _wd_now()), 2), "lat": round(lat, 6), "lon": round(lon, 6), "alt": alt, "acc": acc,
             "quelle": quelle if quelle in ("handy", "gps", "ort") else "handy"}
        try:
            with open(os.path.join(wandern_dir(tr_["id"]), "spur.jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps(p) + "\n")
        except OSError:
            return False, "the memory is full"
        tr_["punkte"] = int(tr_.get("punkte") or 0) + 1
        tr_["letzter_punkt"] = p
        tr_["spur_quelle"] = p["quelle"]
        if p["quelle"] == "handy":
            WD["last_handy"] = p["t"]
        WD["dirty"] = True
    return True, ""


def _wd_spur_tick(now):
    """every 10 s without a phone point: the GPS module, else (once a minute) the position of MoveEye"""
    if now - WD["last_handy"] < 60.0:
        return
    g = GPSMOD
    if CFG.get("gpsmod_on") and g.get("lat") is not None and now - float(g.get("t") or 0) < 60:
        wandern_spur(g["lat"], g["lon"], None, None, "gps", now)
        return
    t = WD["tour"]
    lp = (t or {}).get("letzter_punkt") or {}
    if lp.get("quelle") == "ort" and now - float(lp.get("t") or 0) < 60.0:
        return
    try:
        la, lo = float(CFG.get("latitude")), float(CFG.get("longitude"))
    except (TypeError, ValueError):
        return
    if la or lo:
        wandern_spur(la, lo, None, None, "ort", now)


# ---- GoPro: record on the card, fetch sections ----------------------------------------------------------------------------------
def _wd_gp_rec_h8(dev, on):
    ok, err = h8_cmd(dev["id"], "rec_on" if on else "rec_off")
    if not ok:
        raise RuntimeError(err or "the GoPro did not start recording")
    return True, ""


def _wd_gp_medien_h8(dev):
    return {"base": "http://%s:%d" % (H8_NET["ip"], int(H8_NET.get("media", 8080))), "liste": "/gp/gpMediaList", "headers": {}, "ssl": None}


def _wd_gp_rec_ble(dev, on):
    d = _gpb_dev(dev["id"])
    gid = dev["id"]
    if d.get("zustand") == "streaming":                      # the shutter would stop the stream: restart it with «save on the card»
        g = gopro_dev(gid) or {}
        if on:
            WD.setdefault("gp_copy", {})[gid] = bool(g.get("copy"))
            _gp_set(gid, copy=True)
        else:
            _gp_set(gid, copy=bool(WD.get("gp_copy", {}).pop(gid, False)))
        gopro_stop(gid, log=False)
        ok, err = gopro_start(gid)
        if not ok:
            raise RuntimeError(err or "the GoPro did not start recording")
        return True, ""
    with d["lock"]:
        c = _gpb_conn(d)
        _gpb_cmd(c, "0072", b"\x01\x01\x01" if on else b"\x01\x01\x00")
    return True, ""


def _wd_gp_medien_ble(dev):
    try:
        co = (_gpb_dev(dev["id"])["rec"].get("cohn") or {})
    except Exception:                                        # noqa: BLE001
        co = {}
    if not (co.get("cert") and co.get("ip") and co.get("user")):
        return None
    import ssl, base64 as _b64
    ctx = ssl.create_default_context(cadata=co["cert"]); ctx.check_hostname = False
    return {"base": "https://%s" % co["ip"], "liste": "/gopro/media/list", "ssl": ctx,
            "headers": {"Authorization": "Basic " + _b64.b64encode(("%s:%s" % (co["user"], co["pass"])).encode()).decode()}}


def _wd_gp_rec_rtmp(dev, on):
    if on:
        WD.setdefault("gp_copy", {})[dev["id"]] = bool(dev.get("copy"))
        _gp_set(dev["id"], copy=True)
        return False, "Labs: MoveEye cannot switch the card itself - show the start code again (it now says «copy to the card»)."
    _gp_set(dev["id"], copy=bool(WD.get("gp_copy", {}).pop(dev["id"], False)))
    return False, ""


WD_GP_WEGE.update({"hero8_ble": {"rec": _wd_gp_rec_h8, "medien": _wd_gp_medien_h8},
                   "ble": {"rec": _wd_gp_rec_ble, "medien": _wd_gp_medien_ble},
                   "rtmp": {"rec": _wd_gp_rec_rtmp, "medien": None}})


def _wd_http(m, path, timeout=8.0, rng=None):
    hd = dict(m.get("headers") or {})
    if rng:
        hd["Range"] = rng
    req = urllib.request.Request(m["base"] + path, headers=hd)
    hs = [urllib.request.ProxyHandler({})]
    if m.get("ssl") is not None:
        hs.append(urllib.request.HTTPSHandler(context=m["ssl"]))
    return urllib.request.build_opener(*hs).open(req, timeout=timeout)


def _wd_gp_liste(m):
    """[(ordner, name)] of the video files on the card (Open GoPro and the older list have the same form)"""
    with _wd_http(m, m["liste"]) as r:
        j = json.loads(r.read(4000000).decode("utf-8", "replace") or "{}")
    out = []
    for d in j.get("media") or []:
        for f in d.get("fs") or []:
            n = str(f.get("n") or "")
            if re.match(r"^[A-Z]{2}\d{6}\.(MP4|mp4)$", n) and re.match(r"^[0-9A-Za-z_]{1,20}$", str(d.get("d") or "")):
                out.append((str(d["d"]), n))
    return out


def _wd_gp_kette(files, neu=None):
    """the files of the newest recording (chapters GXccNNNN of the same NNNN), in chapter order"""
    cand = [x for x in files if neu is None or x not in neu]
    if not cand:
        return []
    nr = max(x[1][4:8] for x in cand)
    return sorted((x for x in cand if x[1][4:8] == nr), key=lambda x: x[1][2:4])


class _WdProxy:
    """a small local HTTP server: ffmpeg reads the GoPro file over it (Range goes through, the login stays here, never in argv)"""

    def __init__(self, m):
        import http.server
        self.m = m
        outer = self

        class H(http.server.BaseHTTPRequestHandler):
            def log_message(self, *a):
                pass

            def _go(self, head):
                path = self.path
                if not re.match(r"^/videos/DCIM/[0-9A-Za-z_]{1,20}/[A-Z]{2}\d{6}\.(MP4|mp4)$", path):
                    self.send_error(404); return
                try:
                    r = _wd_http(outer.m, path, 30.0, self.headers.get("Range"))
                except urllib.error.HTTPError as e:
                    self.send_error(e.code); return
                except Exception:                            # noqa: BLE001
                    self.send_error(502); return
                with r:
                    self.send_response(r.status)
                    for k in ("Content-Length", "Content-Range", "Content-Type", "Accept-Ranges"):
                        if r.headers.get(k):
                            self.send_header(k, r.headers.get(k))
                    self.end_headers()
                    if head:
                        return
                    while True:
                        b = r.read(262144)
                        if not b:
                            break
                        try:
                            self.wfile.write(b)
                        except OSError:
                            break

            def do_GET(self):
                self._go(False)

            def do_HEAD(self):
                self._go(True)

        self.srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), H)
        self.srv.daemon_threads = True
        self.port = self.srv.server_address[1]
        threading.Thread(target=self.srv.serve_forever, daemon=True, name="wandern-proxy").start()

    def url(self, ordner, name):
        return "http://127.0.0.1:%d/videos/DCIM/%s/%s" % (self.port, ordner, name)

    def close(self):
        try:
            self.srv.shutdown(); self.srv.server_close()
        except Exception:                                    # noqa: BLE001
            pass


def _wd_ffprobe_dauer(url):
    exe = shutil.which("ffprobe")
    if not exe:
        return None
    try:
        r = subprocess.run([exe, "-v", "error", "-show_entries", "format=duration", "-of", "csv=p=0", url], capture_output=True, text=True, timeout=60)
        return float(r.stdout.strip().splitlines()[0])
    except (subprocess.SubprocessError, ValueError, IndexError, OSError):
        return None


def _wd_gp_eintrag(tour, cam):
    return next((g for g in tour.get("gopro") or [] if g.get("cam") == cam), None)


def wandern_gopro_abschnitt(tour_id, cam, t0, t1, ziel=None):
    """fetch t0..t1 (Pi time) of the GoPro recording of this tour from the card -> (ok, path relative to the tour | English error)"""
    t = wandern_lesen(tour_id)
    if not t:
        return False, "unknown tour"
    g = _wd_gp_eintrag(t, cam)
    if not g:
        return False, "unknown camera"
    if not g.get("karte") or not g.get("rec_an"):
        return False, "no recording of this tour on the card"
    weg = WD_GP_WEGE.get(g.get("weg")) or {}
    dev = gopro_dev(g["dev"]) if "gopro_dev" in globals() else None
    mf = weg.get("medien")
    m = mf(dev or {"id": g["dev"]}) if mf else None
    if not m:
        return False, g.get("holen_grund") or "the sections stay on the card (no access to its files over this way)"
    ff = shutil.which("ffmpeg")
    if not ff:
        return False, "ffmpeg missing"
    t0 = max(float(t0), float(g["rec_an"])); t1 = min(float(t1), float(g.get("rec_aus") or _wd_now()))
    if t1 - t0 < 0.5:
        return False, "this time is not on the card"
    px = _WdProxy(m)
    try:
        dat = g.get("dateien") or []
        if not dat:
            try:
                kette = _wd_gp_kette(_wd_gp_liste(m), set(tuple(x) for x in g.get("vorher") or []) or None)
            except Exception:                                # noqa: BLE001
                return False, "the GoPro files are not reachable"
            dat = []
            for o, n in kette:
                du = _wd_ffprobe_dauer(px.url(o, n))
                if du is None:
                    return False, "the GoPro files are not reachable"
                dat.append({"ordner": o, "name": n, "dauer": round(du, 3)})
            with WD["lock"]:
                live = WD["tour"]
                gg = _wd_gp_eintrag(live, cam) if live is not None and live["id"] == tour_id else None
                if gg is not None:
                    gg["dateien"] = dat; WD["dirty"] = True
                elif live is None or live["id"] != tour_id:
                    g["dateien"] = dat; _wd_store(t)
        off0 = t0 - float(g["rec_an"]) - WD_GP_DELAY
        off1 = t1 - float(g["rec_an"]) - WD_GP_DELAY
        stuecke, pos = [], 0.0
        for f in dat:
            a, b = pos, pos + float(f["dauer"])
            s, e = max(a, off0), min(b, off1)
            if e - s > 0.2:
                stuecke.append((f, s - a, e - s))
            pos = b
        if not stuecke:
            return False, "this time is not on the card"
        d = wandern_dir(tour_id)
        rel = ziel or "gopro/%d_%s.mp4" % (int(t0 * 1000), cam)
        out = os.path.join(d, rel)
        os.makedirs(os.path.dirname(out), exist_ok=True)
        teile = []
        for i, (f, s, du) in enumerate(stuecke):
            part = out + ".part%d.mp4" % i
            r = subprocess.run([ff, "-v", "error", "-y", "-ss", "%.3f" % max(0.0, s), "-i", px.url(f["ordner"], f["name"]), "-t", "%.3f" % du,
                                "-map", "0:v:0", "-map", "0:a?", "-c", "copy", "-avoid_negative_ts", "make_zero", part],
                               capture_output=True, text=True, timeout=600)
            if r.returncode != 0 or not os.path.isfile(part):
                for p in teile + [part]:
                    try:
                        os.remove(p)
                    except OSError:
                        pass
                return False, "the GoPro files are not reachable"
            teile.append(part)
        if len(teile) == 1:
            os.replace(teile[0], out)
        else:
            lst = out + ".txt"
            with open(lst, "w") as fl:
                fl.write("".join("file '%s'\n" % os.path.basename(p) for p in teile))
            subprocess.run([ff, "-v", "error", "-y", "-f", "concat", "-safe", "0", "-i", lst, "-c", "copy", out], capture_output=True, timeout=600)
            for p in teile + [lst]:
                try:
                    os.remove(p)
                except OSError:
                    pass
            if not os.path.isfile(out):
                return False, "the GoPro files are not reachable"
        ab = {"t0": round(t0, 3), "t1": round(t1, 3), "datei": rel}
        with WD["lock"]:
            live = WD["tour"]
            if live is not None and live["id"] == tour_id:
                gg = _wd_gp_eintrag(live, cam)
                if gg is not None:
                    gg.setdefault("abschnitte", []).append(ab); WD["dirty"] = True
            else:
                t2 = wandern_lesen(tour_id)
                gg = _wd_gp_eintrag(t2, cam) if t2 else None
                if gg is not None:
                    gg.setdefault("abschnitte", []).append(ab); _wd_store(t2)
        _wd_log(f"GoPro section {cam} {rel} ({t1 - t0:.1f} s) fetched from the card")
        return True, rel
    finally:
        px.close()


def _wd_store(t):
    try:
        _wd_write_json(os.path.join(wandern_dir(t["id"]), "tour.json"), t)
    except OSError as _qe:
        log_quiet("rec.tour_save", _qe)


def _wd_gp_start(tour_id, g):
    """in its own thread: switch the card recording of one GoPro on"""
    dev = gopro_dev(g["dev"]) if "gopro_dev" in globals() else None
    weg = WD_GP_WEGE.get(g.get("weg")) or {}
    hinweis, karte, vorher = "", False, None
    if dev is None or not weg.get("rec"):
        hinweis = "this GoPro way cannot record on the card"
    else:
        mf = weg.get("medien")
        m = None
        try:
            m = mf(dev) if mf else None
        except Exception:                                    # noqa: BLE001
            m = None
        if m:
            try:
                vorher = [list(x) for x in _wd_gp_liste(m)]
            except Exception:                                # noqa: BLE001
                vorher = None
        t_a = _wd_now()
        try:
            karte, hinweis = weg["rec"](dev, True)
        except Exception as e:                               # noqa: BLE001
            karte, hinweis = False, (str(e) or "the GoPro did not start recording")
        t_b = _wd_now()
        if karte:
            g["rec_an"] = round((t_a + t_b) / 2.0, 3)
        if not mf:
            g["holen_grund"] = "the sections stay on the card (no access to its files over this way)"
        elif not m:
            g["holen_grund"] = ("fetching sections needs COHN (HERO12 and newer in the home Wi-Fi)" if g.get("weg") == "ble"
                                else "the GoPro files are not reachable")
    with WD["lock"]:
        t = WD["tour"]
        gg = _wd_gp_eintrag(t, g["cam"]) if t is not None and t["id"] == tour_id else None
        if gg is not None:
            gg.update(karte=bool(karte), hinweis=hinweis, holen=bool(karte and not g.get("holen_grund")), vorher=vorher,
                      rec_an=g.get("rec_an"), holen_grund=g.get("holen_grund", ""))
            WD["dirty"] = True
    _wd_log(f"GoPro {g['dev']} ({g.get('weg')}): " + ("records on its card" if karte else "records on the Pi (live picture)")
            + (" - " + hinweis if hinweis else ""))


def _wd_gp_stop(t):
    for g in t.get("gopro") or []:
        if not g.get("karte") and g.get("weg") != "rtmp":
            continue
        dev = gopro_dev(g["dev"]) if "gopro_dev" in globals() else None
        weg = WD_GP_WEGE.get(g.get("weg")) or {}
        if dev is None or not weg.get("rec"):
            continue
        try:
            weg["rec"](dev, False)
        except Exception as e:                               # noqa: BLE001
            _wd_log(f"GoPro {g['dev']}: stop failed ({type(e).__name__})")
        if g.get("karte"):
            g["rec_aus"] = round(_wd_now(), 3)


# ---- start / end ----------------------------------------------------------------------------------------------------------------
def wandern_start(kams, who="web", name=""):
    """start a tour with these cameras (ids of wandern_kameras) -> (ok, English error)"""
    with WD["lock"]:
        if WD["tour"] is not None and WD["tour"].get("laeuft"):
            return False, "a tour is running already"
        if WD["abschluss"] is not None and WD["abschluss"].is_alive():
            return False, "the last tour is still being finished"
        alle = {k["id"]: k for k in wandern_kameras()}
        sel = [alle[k] for k in dict.fromkeys(str(x) for x in (kams or [])) if k in alle and alle[k]["ok"]]
        if not sel:
            return False, "choose at least one connected camera"
        if _wd_frei_mb() < int(CFG.get("wandern_stop_mb") or 500):
            return False, "the memory is full"
        if (CFG.get("mode") or "") != "hike":
            ok, err = mode_set("hike", who)
            if not ok:
                return False, err
        now = _wd_now()
        tid = datetime.fromtimestamp(now).strftime("%Y%m%d-%H%M%S")
        while os.path.exists(wandern_dir(tid)):
            now += 1.0; tid = datetime.fromtimestamp(now).strftime("%Y%m%d-%H%M%S")
        d = wandern_dir(tid)
        os.makedirs(os.path.join(d, "clips"), exist_ok=True)
        nm = re.sub(r"[\x00-\x1f\x7f<>]", " ", str(name or "")).strip()[:40]
        t = {"format": WD_FORMAT, "id": tid, "name": nm, "start": round(now, 3), "ende": None, "laeuft": True, "abschluss": "",
             "kameras": [{"id": k["id"], "art": k["art"], "label": k["label"], "spec": k["spec"]} for k in sel],
             "zeitraffer": {}, "ereignisse": [], "clips": [], "marken": [], "gopro": [], "speicher": {"frei_mb": _wd_frei_mb(), "warn": False, "voll": False},
             "hinweise": [], "spur": "spur.jsonl", "punkte": 0, "zr_s": float(CFG.get("wandern_zr_s") or 5.0), "von": str(who)[:60]}
        zr = max(1.0, min(600.0, float(CFG.get("wandern_zr_s") or 5.0)))
        WD["cams"] = {}
        for k in sel:
            os.makedirs(os.path.join(d, "zr", k["id"]), exist_ok=True)
            t["zeitraffer"][k["id"]] = {"intervall_s": zr, "bilder": 0, "ordner": "zr/" + k["id"], "video": None}
            WD["cams"][k["id"]] = {"cam": k, "ring": _wd_coll.deque(), "zr_t": 0.0, "last_t": 0.0, "ring_t": 0.0, "writers": [], "last": None, "hook_t": 0.0}
            if k["art"] == "gopro":
                gid = k["spec"][6:]
                gd = gopro_dev(gid) if "gopro_dev" in globals() else None
                t["gopro"].append({"dev": gid, "cam": k["id"], "weg": (gd or {}).get("weg", ""), "label": k["label"], "karte": False, "holen": False,
                                   "rec_an": None, "rec_aus": None, "hinweis": "", "dateien": [], "abschnitte": []})
        WD.update(tour=t, stop=False, dirty=True, spur_t=0.0, frei_t=0.0, last_handy=0.0)
        CFG["wandern_kams"] = [k["id"] for k in sel]; CFG["wandern_aktiv"] = tid
        WD_HOOK["specs"] = {k["spec"] for k in sel if k["id"] not in ("kopf", "waerme")}
        WD_HOOK["on"] = True
        _wd_save(True)
        for g in t["gopro"]:
            threading.Thread(target=_wd_gp_start, args=(tid, dict(g)), daemon=True, name="wandern-gopro").start()
        _wd_thread()
    save_settings()
    _wd_log(f"started ({who}): {tid}, cameras " + ", ".join(k["id"] for k in sel))
    return True, ""


def _wd_resume():
    """after a restart: the tour that ran goes on (the GoPro recorded on by itself)"""
    tid = str(CFG.get("wandern_aktiv") or "")
    if not tid or WD["tour"] is not None:
        return
    t = wandern_lesen(tid)
    if not t or not t.get("laeuft"):
        CFG["wandern_aktiv"] = ""; return
    with WD["lock"]:
        t.setdefault("hinweise", []).append("Continued after a restart.")
        WD["cams"] = {k["id"]: {"cam": k, "ring": _wd_coll.deque(), "zr_t": 0.0, "last_t": 0.0, "ring_t": 0.0, "writers": [], "last": None, "hook_t": 0.0}
                      for k in t.get("kameras") or []}
        for c in t.get("clips") or []:
            c["fertig"] = True
        WD.update(tour=t, stop=False, dirty=True, resumed=True)
        WD_HOOK["specs"] = {k["spec"] for k in t.get("kameras") or [] if k["id"] not in ("kopf", "waerme")}
        WD_HOOK["on"] = True
        _wd_thread()
    _wd_log(f"continued after a restart: {tid}")


def wandern_ende(who="web"):
    """end the running tour -> (ok, error). Finishing (time-lapse videos, GoPro sections, W2) runs in its own thread."""
    with WD["lock"]:
        t = WD["tour"]
        if t is None or not t.get("laeuft"):
            return False, "no tour running"
        t["laeuft"] = False; t["ende"] = round(_wd_now(), 3); t["abschluss"] = "running"
        WD_HOOK["on"] = False; WD["stop"] = True; WD["dirty"] = True
        CFG["wandern_aktiv"] = ""
        th = threading.Thread(target=_wd_abschluss, args=(t["id"], str(who)), daemon=True, name="wandern-ende")
        WD["abschluss"] = th
        _wd_save(True)
    save_settings()
    th.start()
    _wd_log(f"ended ({who}): {t['id']}")
    return True, ""


def _wd_zr_video(d, cid, info):
    fs = sorted(x for x in os.listdir(os.path.join(d, "zr", cid)) if x.endswith(".jpg")) if os.path.isdir(os.path.join(d, "zr", cid)) else []
    if not fs:
        return None
    first = cv2.imread(os.path.join(d, "zr", cid, fs[0]))
    if first is None:
        return None
    h, w = first.shape[:2]
    size = (w // 2 * 2, h // 2 * 2)
    rel = "zr/%s.mp4" % cid
    wr, _cc = open_writer(os.path.join(d, rel), WD_ZR_FPS, size)
    if wr is None:
        return None
    try:
        for f in fs:
            im = cv2.imread(os.path.join(d, "zr", cid, f))
            if im is None:
                continue
            if (im.shape[1], im.shape[0]) != size:
                im = cv2.resize(im, size, interpolation=cv2.INTER_AREA)
            wr.write(im)
    finally:
        wr.release()
    return rel if os.path.isfile(os.path.join(d, rel)) else None


def _wd_abschluss(tid, who):
    th = WD.get("thread")
    if th is not None and th is not threading.current_thread():
        th.join(15.0)
    with WD["lock"]:
        t = WD["tour"]
    if t is None or t["id"] != tid:
        return
    try:
        for r in WD["cams"].values():                        # running clips end now
            for wr in r["writers"]:
                _wd_clip_close(t, wr)
            r["writers"] = []
        _wd_gp_stop(t)
        WD["dirty"] = True; _wd_save(True)
        d = wandern_dir(tid)
        for cid, info in (t.get("zeitraffer") or {}).items():
            try:
                info["video"] = _wd_zr_video(d, cid, info)
            except Exception as e:                           # noqa: BLE001
                _wd_log(f"time-lapse {cid}: {type(e).__name__}")
        WD["dirty"] = True; _wd_save(True)
        for g in t.get("gopro") or []:                       # the sections of the events, in full quality from the card
            if not g.get("holen"):
                continue
            for e in t.get("ereignisse") or []:
                if (t.get("speicher") or {}).get("voll"):
                    break
                ok, msg = wandern_gopro_abschnitt(tid, g["cam"], e["t"] - float(e.get("vor_s") or 8.0), e["t"] + float(e.get("nach_s") or 12.0))
                if ok:
                    e.setdefault("gopro", []).append(msg)
                else:
                    _wd_log(f"GoPro section {g['cam']} not fetched: {msg}")
                WD["dirty"] = True
    except Exception as e:                                   # noqa: BLE001
        _wd_log(f"finishing: {type(e).__name__}: {e}"[:200])
    with WD["lock"]:
        t["abschluss"] = "done"
        WD["dirty"] = True; _wd_save(True)
        WD["cams"] = {}
        done = json.loads(json.dumps(t))
    for fn in list(WANDERN_BEI_ENDE):
        try:
            fn(done)
        except Exception as e:                               # noqa: BLE001
            _wd_log(f"hook at the end: {type(e).__name__}")


# ---- events, marks, clips ------------------------------------------------------------------------------------------------------
def wandern_ereignis(art, quelle, text="", t=None, vor=None, nach=None, kams=None):
    """an event of the running tour -> (ok, English error, nr): a clip per camera (ring buffer before + after)"""
    with WD["lock"]:
        tour = WD["tour"]
        if tour is None or not tour.get("laeuft"):
            return False, "no tour running", -1
        te = float(t or _wd_now())
        vor = max(0.0, min(WD_RING_S, float(CFG.get("wandern_clip_vor") or 8.0) if vor is None else float(vor)))
        nach = max(1.0, min(120.0, float(CFG.get("wandern_clip_nach") or 12.0) if nach is None else float(nach)))
        nr = len(tour["ereignisse"])
        e = {"nr": nr, "t": round(te, 3), "art": str(art or "marke")[:30], "quelle": str(quelle or "")[:30],
             "text": re.sub(r"[\x00-\x1f\x7f]", " ", str(text or ""))[:120], "vor_s": vor, "nach_s": nach, "clips": []}
        tour["ereignisse"].append(e)
        voll = (tour.get("speicher") or {}).get("voll")
        for cid, r in WD["cams"].items():
            if kams and cid not in kams:
                continue
            if voll:
                continue
            rel = "clips/%d_%s.mp4" % (int(te * 1000), cid)
            c = {"datei": rel, "cam": cid, "t0": round(te - vor, 3), "t1": round(te + nach, 3), "ereignis": nr, "fertig": False}
            tour["clips"].append(c); e["clips"].append(rel)
            r["writers"].append({"clip": c, "w": None, "size": None, "n": 0, "pre": True})
        WD["dirty"] = True
        ec = json.loads(json.dumps(e)); tc = json.loads(json.dumps(tour))
    for fn in list(WANDERN_BEI_EREIGNIS):
        try:
            fn(tc, ec)
        except Exception as ex:                              # noqa: BLE001
            _wd_log(f"hook at the event: {type(ex).__name__}")
    return True, "", nr


def wandern_marke(quelle, text=""):
    """a mark by hand (knopf / klatschen / qr / handy / web / fenster) -> (ok, error, nr)"""
    q = str(quelle or "web")
    ok, err, nr = wandern_ereignis("marke", q, text)
    if ok:
        with WD["lock"]:
            WD["tour"]["marken"].append({"t": WD["tour"]["ereignisse"][nr]["t"], "quelle": q, "text": str(text or "")[:120]})
            WD["dirty"] = True
        _wd_log(f"mark ({q})" + (": " + str(text)[:60] if text else ""))
        try:
            led_flash("green", 0.4, 1.2)
        except Exception:                                    # noqa: BLE001
            pass
    return ok, err, nr


def _wd_clip_open(tour, r, wr, size):
    path = os.path.join(wandern_dir(tour["id"]), wr["clip"]["datei"])
    w, _cc = open_writer(path, WD_CLIP_FPS, size)
    wr["w"], wr["size"] = w, size
    return w


def _wd_clip_close(tour, wr):
    w = wr.get("w")
    if w is not None:
        try:
            w.release()
        except Exception:                                    # noqa: BLE001
            pass
    wr["w"] = None
    c = wr["clip"]
    c["fertig"] = True; c["bilder"] = wr.get("n", 0)
    p = os.path.join(wandern_dir(tour["id"]), c["datei"])
    if wr.get("thumb") is not None:
        try:
            cv2.imwrite(p[:-4] + ".jpg", wr["thumb"], [cv2.IMWRITE_JPEG_QUALITY, 80])
        except Exception as _qe:                             # noqa: BLE001
            log_quiet("rec.tour_thumb", _qe)
    if not os.path.isfile(p) or not wr.get("n"):
        c["fehlt"] = True
    WD["dirty"] = True


def _wd_clip_put(wr, im, ts):
    """write the picture as often as the time asks (a slow camera / a busy Pi: the clip keeps its real length)"""
    want = int((ts - wr["t_a"]) * WD_CLIP_FPS) + 1
    k = max(1, min(int(WD_CLIP_FPS * 5), want - wr["n"]))
    for _i in range(k):
        wr["w"].write(im); wr["n"] += 1


def _wd_feed(tour, cid, r, ts, img):
    """one new picture of a camera: ring buffer, time-lapse, running clips"""
    voll = (tour.get("speicher") or {}).get("voll")
    d = wandern_dir(tour["id"])
    zi = tour["zeitraffer"].get(cid)
    if zi is not None and not voll and ts - r["zr_t"] >= float(zi["intervall_s"]) - 0.05:
        r["zr_t"] = ts
        try:
            cv2.imwrite(os.path.join(d, "zr", cid, "%d.jpg" % int(ts * 1000)), _wd_fit(img, WD_ZR_W), [cv2.IMWRITE_JPEG_QUALITY, 85])
            zi["bilder"] += 1; WD["dirty"] = True
        except Exception as e:                               # noqa: BLE001
            _wd_log(f"time-lapse picture {cid}: {type(e).__name__}")
    if ts - r["ring_t"] < 1.0 / WD_CLIP_FPS - 0.01:
        return
    r["ring_t"] = ts
    small = _wd_fit(img, WD_CLIP_W)
    h, w = small.shape[:2]
    small = small[:h // 2 * 2, :w // 2 * 2]
    ok, jpg = cv2.imencode(".jpg", small, [cv2.IMWRITE_JPEG_QUALITY, 80])
    if ok:
        r["ring"].append((ts, jpg.tobytes()))
    while r["ring"] and ts - r["ring"][0][0] > WD_RING_S + 1.0:
        r["ring"].popleft()
    keep = []
    for wr in r["writers"]:
        c = wr["clip"]
        if wr["pre"]:                                        # just started: the pictures of before from the ring buffer
            wr["pre"] = False
            size = (small.shape[1], small.shape[0])
            if voll or _wd_clip_open(tour, r, wr, size) is None:
                _wd_clip_close(tour, wr); continue
            pre = [x for x in list(r["ring"])[:-1] if x[0] >= c["t0"]]
            wr["t_a"] = pre[0][0] if pre else ts               # the clip starts with its first picture
            for t_, b_ in pre:
                im = cv2.imdecode(np.frombuffer(b_, np.uint8), cv2.IMREAD_COLOR)
                if im is not None:
                    if (im.shape[1], im.shape[0]) != size:
                        im = cv2.resize(im, size)
                    _wd_clip_put(wr, im, t_)
        if ts > c["t1"]:
            _wd_clip_close(tour, wr); continue
        if wr["w"] is not None:
            im = small if (small.shape[1], small.shape[0]) == wr["size"] else cv2.resize(small, wr["size"])
            _wd_clip_put(wr, im, ts)
            if wr.get("thumb") is None and ts >= c["t0"] + float(tour["ereignisse"][c["ereignis"]]["vor_s"]):
                wr["thumb"] = im.copy()
        keep.append(wr)
    r["writers"] = keep


def _wd_thread():
    th = WD.get("thread")
    if th is not None and th.is_alive():
        return
    WD["thread"] = threading.Thread(target=_wd_loop, daemon=True, name="wandern")
    WD["thread"].start()


def _wd_loop():
    try:
        os.nice(5)
    except (OSError, AttributeError):
        pass
    while True:
        with WD["lock"]:
            tour = WD["tour"]
            if tour is None or WD["stop"] or not tour.get("laeuft"):
                break
            cams = list(WD["cams"].items())
        now = _wd_now()
        for cid, r in cams:
            try:
                b = _wd_grab(r["cam"])
            except Exception:                                # noqa: BLE001
                b = None
            if b is None or b[1] is None or b[0] <= r["last_t"]:
                for wr in list(r["writers"]):               # a camera without pictures: its clips still end
                    if now > wr["clip"]["t1"] + 5.0:
                        with WD["lock"]:
                            _wd_clip_close(tour, wr); r["writers"].remove(wr)
                continue
            r["last_t"] = b[0]; r["last"] = b
            with WD["lock"]:
                try:
                    _wd_feed(tour, cid, r, b[0], b[1])
                except Exception as e:                       # noqa: BLE001
                    _wd_log(f"camera {cid}: {type(e).__name__}: {e}"[:160])
            if WANDERN_BEI_BILD and now - r["hook_t"] >= 1.0:
                r["hook_t"] = now
                for fn in list(WANDERN_BEI_BILD):
                    try:
                        fn(cid, b[0], b[1])
                    except Exception:                        # noqa: BLE001
                        pass
        if now - WD["spur_t"] >= WD_SPUR_S:
            WD["spur_t"] = now
            try:
                _wd_spur_tick(now)
            except Exception as _qe:                         # noqa: BLE001
                log_quiet("rec.tour_track", _qe)
        if now - WD["frei_t"] >= WD_FREI_S:
            WD["frei_t"] = now
            with WD["lock"]:
                _wd_check_frei(tour)
        if now - WD["save_t"] >= WD_SAVE_S:
            _wd_save()
        time.sleep(0.05)
    _wd_save(True)


# ---- state for the page and the window ------------------------------------------------------------------------------------------
def _wd_hint(h, L):
    return tr_err(h, L) if h else ""


def wandern_state(lang=None):
    L = norm_lang(lang)
    t = wandern_tour()
    kams = wandern_kameras()
    short = None
    if t is not None:
        now = _wd_now()
        cl = {}
        for c in t.get("clips") or []:
            cl[c["cam"]] = cl.get(c["cam"], 0) + 1
        short = {"id": t["id"], "name": t.get("name") or "", "start": t["start"], "ende": t.get("ende"), "laeuft": bool(t.get("laeuft")),
                 "abschluss": t.get("abschluss") or "", "dauer": round((t.get("ende") or now) - t["start"], 1),
                 "kameras": [{"id": k["id"], "icon": WD_ART[k["art"]][0], "titel": WD_ART[k["art"]][1], "label": k["label"],
                              "bilder": (t.get("zeitraffer") or {}).get(k["id"], {}).get("bilder", 0), "clips": cl.get(k["id"], 0)} for k in t.get("kameras") or []],
                 "ereignisse": len(t.get("ereignisse") or []), "marken": len(t.get("marken") or []), "punkte": int(t.get("punkte") or 0),
                 "spur_quelle": {"handy": "phone", "gps": "GPS module", "ort": "position of MoveEye"}.get(((t.get("letzter_punkt") or {}).get("quelle")), ""),
                 "speicher": t.get("speicher") or {},
                 "gopro": [{"label": g.get("label") or g["dev"], "weg": g.get("weg"), "karte": bool(g.get("karte")), "holen": bool(g.get("holen")),
                            "hinweis": " · ".join(x for x in (_wd_hint(g.get("hinweis"), L), _wd_hint(g.get("holen_grund"), L)) if x)}
                           for g in t.get("gopro") or []],
                 "hinweise": [_wd_hint(h, L) for h in t.get("hinweise") or []]}
    return {"ok": True, "zip": True, "tour": short, "kams": kams, "touren": [x for x in wandern_touren(6) if not x["laeuft"]],
            "cfg": {"kams": list(CFG.get("wandern_kams") or []), "zr_s": CFG.get("wandern_zr_s"), "klatschen": CFG.get("wandern_klatschen"),
                    "qr": bool(CFG.get("qrk_on"))}, "mode": CFG.get("mode") or ""}


def wandern_api(d, method, lang=None):
    L = norm_lang((d or {}).get("lang") or lang)
    if method == "POST":
        a = str(d.get("action") or "")
        who = "web"
        if a == "start":
            ok, err = wandern_start(d.get("kams") or [], who, str(d.get("name") or ""))
        elif a == "ende":
            ok, err = wandern_ende(who)
        elif a == "marke":
            q = str(d.get("quelle") or "handy")
            ok, err, _nr = wandern_marke(q if q in ("handy", "web") else "handy", str(d.get("text") or ""))
        elif a == "spur":
            ok, err = wandern_spur(d.get("lat"), d.get("lon"), d.get("alt"), d.get("acc"), "handy")
        else:
            ok, err = False, "invalid value"
        if not ok:
            return {"ok": False, "error": tr_err(err, L)}, 400
    return wandern_state(L), 200


def _639zzzzzzw_routes(app, reply, body):                     # + 639zzzzzzw: /wandern, /api/wandern, /wandern/datei/<tour>/<file>
    from flask import Response, request, send_file, abort

    @app.route("/wandern")
    def wandern_page():
        return Response(render_page(WANDERN_PAGE, "protect").replace("/*WDDE*/{}", json.dumps({k: DE.get(k, k) for k in WD_PAGE_KEYS}, ensure_ascii=False).replace("</", "<\\/"), 1),
                        mimetype="text/html", headers={"Cache-Control": "no-store"})

    @app.route("/api/wandern", methods=["GET", "POST"])
    def api_wandern():
        d = dict(request.args) if request.method == "GET" else (body() or {})
        res, code = wandern_api(d, request.method, request.args.get("lang"))
        return reply(res, code)

    @app.route("/wandern/datei/<tid>/<path:p>")
    def wandern_datei(tid, p):
        if not WD_ID_RE.match(tid) or ".." in p.split("/") or not re.match(r"^[A-Za-z0-9_./-]{1,120}$", p):
            abort(404)
        base = os.path.realpath(wandern_dir(tid))
        f = os.path.realpath(os.path.join(base, p))
        if not f.startswith(base + os.sep) or not os.path.isfile(f):
            abort(404)
        return send_file(f, conditional=True)


ROUTE_HOOKS.append(_639zzzzzzw_routes)                    # Phase 2 (P8a): the web routes of this part, in part order (550)


WD_PAGE_KEYS = sorted(set(_HX_WD) | {"Hiking / tour", "Tour mark"})


# ---- the window (Tkinter) -----------------------------------------------------------------------------------------------------
def wandern_tk_dialog(app):
    import tkinter as tk
    from tkinter import ttk
    top = tk.Toplevel(app.root) if hasattr(app, "root") else tk.Toplevel()
    top.title("🥾 " + tr("Hiking / tour"))
    fr = ttk.Frame(top, padding=10); fr.pack(fill="both", expand=True)
    st = ttk.Label(fr, text="", wraplength=380, justify="left"); st.pack(anchor="w")
    camf = ttk.Frame(fr); camf.pack(fill="x", pady=(6, 0))
    vars_ = {}
    bf = ttk.Frame(fr); bf.pack(fill="x", pady=(8, 0))

    def status(msg):
        try:
            app._status("Tour", msg)
        except Exception:                                    # noqa: BLE001
            pass

    def start():
        ok, err = wandern_start([k for k, v in vars_.items() if v.get()], "window")
        status(("✓ " + tr("Tour started")) if ok else ("⚠ " + tr_err(err)))
        upd(True)

    def ende():
        ok, err = wandern_ende("window")
        status(("✓ " + tr("Tour ended")) if ok else ("⚠ " + tr_err(err)))
        upd(True)

    def marke():
        ok, err, _n = wandern_marke("fenster", "")
        status(("📍 " + tr("Mark set")) if ok else ("⚠ " + tr_err(err)))

    b_start = ttk.Button(bf, text="▶ " + tr("Start a tour"), command=start)
    b_mark = ttk.Button(bf, text="📍 " + tr("Set a mark"), command=marke)
    b_end = ttk.Button(bf, text="■ " + tr("End the tour"), command=ende)
    for b in (b_start, b_mark, b_end):
        b.pack(side="left", expand=True, fill="x", padx=(0, 4))
    last = {"k": None}

    def upd(force=False):
        if not top.winfo_exists():
            return
        s = wandern_state(CFG.get("lang"))
        t = s["tour"]
        run = bool(t and t["laeuft"])
        key = (run, tuple((k["id"], k["ok"]) for k in s["kams"]))
        if force or key != last["k"]:
            last["k"] = key
            for w_ in camf.winfo_children():
                w_.destroy()
            vars_.clear()
            if not run:
                for k in s["kams"]:
                    v = tk.BooleanVar(value=k["ok"] and (not s["cfg"]["kams"] or k["id"] in s["cfg"]["kams"]))
                    vars_[k["id"]] = v
                    cb = ttk.Checkbutton(camf, text=k["icon"] + " " + tr(k["titel"]) + " · " + k["label"] + ("" if k["ok"] else " · " + tr("not connected")), variable=v)
                    if not k["ok"]:
                        cb.state(["disabled"])
                    cb.pack(anchor="w")
            b_start.state(["disabled"] if run else ["!disabled"]); b_mark.state(["!disabled"] if run else ["disabled"])
            b_end.state(["!disabled"] if run else ["disabled"])
        if run:
            sp = t.get("speicher") or {}
            txt = "🥾 %s · %s %s · %d %s · %d %s · %d %s" % (t["name"] or t["id"], tr("Duration"), "%d:%02d" % (t["dauer"] // 60, t["dauer"] % 60),
                                                           sum(k["bilder"] for k in t["kameras"]), tr("pictures"), t["marken"], tr("marks"), t["punkte"], tr("track points"))
            if sp.get("voll"):
                txt += "\n⚠ " + tr("Memory full: no new pictures and clips - the GoPro records on.")
            elif sp.get("warn"):
                txt += "\n⚠ " + tr("Little memory left - the tour will stop recording soon.")
            for g in t.get("gopro") or []:
                txt += "\n📹 " + g["label"] + ": " + tr("records on its card" if g["karte"] else "records on the Pi (live picture)") + (" · " + g["hinweis"] if g["hinweis"] else "")
        else:
            txt = tr("Choose the cameras. Only connected cameras can be chosen.")
            if t and t.get("abschluss") == "running":
                txt += "\n⏳ " + tr("The last tour is being finished (time-lapse, GoPro sections) …")
        st.configure(text=txt)
        top.after(1000, upd)
    upd(True)
    return top


# ---- manual (DE / EN here, fr / it / rm in HELP_X): under «Alarm & camping», where the modes are -------------------------------
HELP_WD = {
    "de": '<p id="wd-help"><b>🥾 Wandern / Tour:</b> ein ruhiger Modus für unterwegs (keine Alarme, keine Abschreckung, wie «Transport / '
          'Ruhe»). Auf der Seite <a href="/wandern">Wandern / Tour</a> die Kameras wählen (nur verbundene: Kopfkamera, Weitwinkel, '
          'Wärmebild, GoPro) und die Tour starten. MoveEye macht einen <b>Zeitraffer</b> je Kamera (alle 5 s ein Bild) und bei jedem '
          'Ereignis einen <b>Clip</b> (8 s davor, 12 s danach). <b>Marken</b> von Hand: Taste «Quittieren» kurz, zweimal klatschen, die '
          'QR-Karte «Tour-Marke» oder der Knopf auf dem Handy. Die <b>GoPro</b> nimmt auf ihrer eigenen Karte in voller Qualität auf; '
          'MoveEye startet und stoppt die Aufnahme (Hero 8 über Bluetooth, Hero 9 und neuer über Open GoPro) und holt nach der Tour nur '
          'die Abschnitte der Ereignisse (Hero 8 über das GoPro-WLAN am 2. Stick, neuere über COHN). Mit GoPro Labs (QR-Codes) den '
          'Start-Code neu zeigen; die Abschnitte bleiben dort auf der Karte, und MoveEye nimmt das Livebild auf. Die <b>Spur</b> kommt '
          'vom GPS des Handys, solange die Seite offen ist (nur über HTTPS), sonst vom GPS-Modul oder dem Ort von MoveEye. Wird der '
          'Speicher knapp, kommt eine Warnung; ist er voll, hört die Tour auf, Bilder und Clips zu speichern. Alles liegt im Ordner der '
          'Aufnahmen unter <code>wandern/</code>.</p>',
    "en": '<p id="wd-help"><b>🥾 Hiking / tour:</b> a calm mode for the way (no alarms, no deterrence, like «Transport / rest»). On '
          'the page <a href="/wandern">Hiking / tour</a> choose the cameras (only connected ones: head camera, wide camera, thermal '
          'camera, GoPro) and start the tour. MoveEye makes a <b>time-lapse</b> per camera (a picture every 5 s) and at every event a '
          '<b>clip</b> (8 s before, 12 s after). <b>Marks</b> by hand: button «acknowledge» short, clapping twice, the QR card «Tour mark» '
          'or the button on the phone. The <b>GoPro</b> records on its own card in full quality; MoveEye starts and stops the recording '
          '(Hero 8 over Bluetooth, Hero 9 and newer over Open GoPro) and after the tour fetches only the sections of the events (Hero 8 '
          'over the GoPro Wi-Fi on the 2nd stick, newer ones over COHN). With GoPro Labs (QR codes) show the start code again; the '
          'sections stay on the card there, and MoveEye records the live picture. The <b>track</b> comes from the GPS of the phone while '
          'the page is open (only over HTTPS), else from the GPS module or the position of MoveEye. When memory gets low a warning '
          'comes; when it is full the tour stops saving pictures and clips. Everything is in the recordings folder under '
          '<code>wandern/</code>.</p>',
    "fr": '<p id="wd-help"><b>🥾 Randonnée / tour :</b> un mode calme pour la route (pas d\'alarmes, pas de dissuasion). Sur la page '
          '<a href="/wandern">Randonnée / tour</a>, choisis les caméras connectées et démarre le tour : un <b>accéléré</b> par caméra et un '
          '<b>clip</b> à chaque événement. <b>Repères</b> : bouton « acquitter » court, taper deux fois des mains, la carte QR « Repère de '
          'tour » ou le bouton du téléphone. La <b>GoPro</b> enregistre sur sa carte en pleine qualité ; MoveEye démarre et arrête '
          'l\'enregistrement et récupère ensuite seulement les extraits des événements (si la voie le permet). La <b>trace</b> vient du GPS '
          'du téléphone (HTTPS), sinon du module GPS ou de la position de MoveEye. Mémoire basse : avertissement ; pleine : plus de '
          'nouvelles images.</p>',
    "it": '<p id="wd-help"><b>🥾 Escursione / tour:</b> una modalità tranquilla per il cammino (niente allarmi, niente dissuasione). '
          'Nella pagina <a href="/wandern">Escursione / tour</a> scegli le telecamere collegate e avvia il tour: un <b>timelapse</b> per '
          'telecamera e una <b>clip</b> a ogni evento. <b>Segni</b>: tasto «conferma» breve, battere due volte le mani, la carta QR «Segno '
          'del tour» o il pulsante sul telefono. La <b>GoPro</b> registra sulla sua scheda in piena qualità; MoveEye avvia e ferma la '
          'registrazione e poi prende solo le sezioni degli eventi (se la via lo permette). La <b>traccia</b> viene dal GPS del telefono '
          '(HTTPS), altrimenti dal modulo GPS o dalla posizione di MoveEye. Poca memoria: avviso; piena: niente nuove immagini.</p>',
    "rm": '<p id="wd-help"><b>🥾 Viandar / tura:</b> in modus quiet per la via (nagins alarms, nagina deterrenza). Sin la pagina '
          '<a href="/wandern">Viandar / tura</a> tscherner las cameras colliadas e cumenzar la tura: in <b>accelerà</b> per camera ed in '
          '<b>clip</b> tar mintga eveniment. <b>Marcas</b>: tasta «quittar» curt, batter duas giadas cun ils mauns, la carta QR «Marca da la '
          'tura» u il buttun sin il telefonin. La <b>GoPro</b> registrescha sin sia carta en plaina qualitad; MoveEye cumenza e terminescha '
          'la registraziun e prenda suenter mo las parts dals eveniments (sche la via lubescha). Il <b>fastizi</b> vegn dal GPS dal '
          'telefonin (HTTPS), uschiglio dal modul GPS u dal lieu da MoveEye. Pauca memoria: avertiment; plaina: nagins novs maletgs.</p>',
}


def _help_wd(doc, lang):
    if 'id="wd-help"' in doc:
        return doc
    i = doc.find('<section id="alarm"')
    if i < 0:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_WD[lang] + doc[j:] if j >= 0 else doc


_hp_en_wd = HELP_PAGE.find('<div lang="en">')
if _hp_en_wd > 0:
    HELP_PAGE = _help_wd(HELP_PAGE[:_hp_en_wd], "de") + _help_wd(HELP_PAGE[_hp_en_wd:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_wd(HELP_X[_L], _L)

_wd_timer = threading.Timer(5.0, lambda: _wd_resume())     # after the start: a tour that ran before the restart goes on
_wd_timer.daemon = True
if not SELFTEST_MODE:                                       # 4.71.0: never with --self-test / --make-manifest (010)
    _wd_timer.start()


# ---- self-test ---------------------------------------------------------------------------------------------------------------
def wandern_selftest():
    for k in _HX_WD:
        assert DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")), "texts " + k
    assert any(x[0] == "hike" for x in MODES) and MODE_SETS["hike"]["detection_on"] is False, "mode"
    assert QRK_CMDS["W"][0] == "hike_mark" and "W" in QRK_CMD_ORDER, "QR card W"
    assert HELP_PAGE.count('id="wd-help"') == 2, "manual de / en"
    assert _wd_gp_kette([("100GOPRO", "GX010001.MP4"), ("100GOPRO", "GX010002.MP4"), ("100GOPRO", "GX020002.MP4")]) == \
        [("100GOPRO", "GX010002.MP4"), ("100GOPRO", "GX020002.MP4")], "chapters"
    assert wandern_spur(46.5, 8.0)[0] is False, "no tour - no track"
    assert wandern_marke("web")[0] is False, "no tour - no mark"
    assert set(WD_GP_WEGE) >= {"hero8_ble", "ble", "rtmp"}, "GoPro ways"
    assert "/api/wandern" in PERM_POST["arm"], "rights"


SELFTEST_EXTRA.append(("Hiking / tour (639zzzzzzw)", wandern_selftest))
'''
zd_exec(WANDERN_PY and "\n" * 335 + WANDERN_PY, "639zzzzzzw_wandern_aufnahme.py")   # line 1 of WANDERN_PY = line 336: the line numbers are those of this file
