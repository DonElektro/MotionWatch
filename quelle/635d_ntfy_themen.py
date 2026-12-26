#@ MoveEye – Teil 635d: ntfy-Pushes nach Themen sortiert (Besitzer 08.12.2026): Alarm (das bisherige Thema), Info, Gerät, Claude – je ein eigenes ntfy-Thema, damit die App sie getrennt zeigt; Schalter «Pushes nach Themen sortieren» (ab Werk an), eigene Namen optional, Karte «Themen abonnieren» (nur Administrator). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: alle (keine sichere Zuordnung)
#@ Einstieg: ntfy_cat(), ntfy_topic_url(), ntfy_topics_active(), ntfy_topics_routes() (/api/ntfythemen, über sx_routes), NT_CATS, NT_TITLES
#@ Überschreibt: sx_routes (579a)
#@ Startet: –
#@ Tests: werkzeuge/ntfy_themen_test.py, werkzeuge/push_pause_test.py, ntfy_topics_selftest
#@ Entscheide: vier ntfy-Themen Alarm / Info / Gerät / Claude, Schalter aus = alles an notify_url (Besitzer 08.12.2026);
#@   Feedback-Thema des Entwicklers nur mit Entwickler-Bereich sichtbar; Karte frischt sich nach Änderungen auf (10.12.2026)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (08.12.2026 22:20, Fragebogen ✅): heute geht alles an EIN ntfy-Thema (notify_url). Neu vier Themen:
#   🚨 Alarm  = notify_url unverändert: Person, Wärme, Lärm, Sabotage, Vor-Alarm, Testalarm, Diebstahl, Zonen …
#   ℹ️ Info   = «<Thema>-info»:   Wetter / Sturm, Tagesbericht, Hinweise, Spiele / Infos, Rucksack, Blinki, Touren …
#   🔋 Gerät  = «<Thema>-geraet»: Akku, Laden, Strom, Updates, Fehler, Diagnose, Neustart, Speicher, Temperatur des Pi …
#   🛠 Claude = «<Thema>-claude»: Pi-Aufträge (fertig, wartet auf Budget / Zeit, Herkunft unbekannt), Videos, Cloud-Kosten.
# Die Namen werden aus notify_url gebildet (gleicher Server, Thema + Endung, höchstens 64 Zeichen); je Thema optional ein eigener
# Name (nur der Name, gleicher Server). Schalter aus = alles wie bisher an notify_url. Nur ntfy: Pushover, Telegram, Web-Push,
# E-Mail, SMS, Webhook (JSON) und die eigenen Themen der Benutzer (041) bleiben wie sie sind. Das Feedback-Thema des
# Entwicklers (370, eigenständig) wird NICHT einsortiert; die Karte zeigt es als 5. Eintrag nur, wenn der Entwickler-Bereich
# eingeschaltet ist (258 dev_available) – sonst sähe jeder Besitzer eines MoveEye das Postfach des Entwicklers.
# Zuordnung: 1) ausdrücklich (Notifier.info / alert(…, topic=…), z. B. Pi-Claude, Videos, Cloud-Kosten, Test-Version),
# 2) Titel (NT_TITLES, englischer Schlüssel, alle Sprachen), 3) Alarm-Ereignisse, 4) Text (NT_TEXTS), 5) Klasse der Kurzform
# (635b: hw / hw_batt = Gerät), sonst Info. Die Namen der Themen stehen nie im Protokoll (nur «ntfy <Server> · Info»).
# Kein echtes Thema hier oder in Tests (nur Fantasie-Themen wie «test-abc»).
# ----------------------------------------------------------------------------
NT_CATS = ("alarm", "info", "geraet", "claude")
NT_SUFFIX = {"info": "-info", "geraet": "-geraet", "claude": "-claude"}
NT_ICON = {"alarm": "🚨", "info": "ℹ️", "geraet": "🔋", "claude": "🛠", "feedback": "💡"}
NT_NAMES = {"alarm": {"de": "Alarm", "en": "Alarm", "fr": "Alarme", "it": "Allarme", "rm": "Alarm"},
            "info": {"de": "Info", "en": "Info", "fr": "Info", "it": "Info", "rm": "Info"},
            "geraet": {"de": "Gerät", "en": "Device", "fr": "Appareil", "it": "Dispositivo", "rm": "Apparat"},
            "claude": {"de": "Claude", "en": "Claude", "fr": "Claude", "it": "Claude", "rm": "Claude"},
            "feedback": {"de": "Feedback", "en": "Feedback", "fr": "Feedback", "it": "Feedback", "rm": "Feedback"}}
_NT_TOPIC_RE = re.compile(r"[A-Za-z0-9_\-]{1,64}")
_NT_URL_RE = re.compile(r"(https?://[^/\s?#]+)/([A-Za-z0-9_\-]{1,64})/?")

CFG.setdefault("ntfy_topics_on", True)
DEFAULTS.setdefault("ntfy_topics_on", True)
for _k in ("ntfy_topic_info", "ntfy_topic_geraet", "ntfy_topic_claude"):
    CFG.setdefault(_k, "")
    DEFAULTS.setdefault(_k, "")
TOGGLES.append(("Notifications", "ntfy_topics_on", "Sort push messages by topic (ntfy: Alarm, Info, Device, Claude)"))
TEXTS.append(("Notifications", "ntfy_topic_info", "ntfy topic «Info» (empty = automatic)", "str", None))
TEXTS.append(("Notifications", "ntfy_topic_geraet", "ntfy topic «Device» (empty = automatic)", "str", None))
TEXTS.append(("Notifications", "ntfy_topic_claude", "ntfy topic «Claude» (empty = automatic)", "str", None))
for _k in ("ntfy_topic_info", "ntfy_topic_geraet", "ntfy_topic_claude"):
    TEXT_SPECS[_k] = ("str", None)
USER_SETTINGS_DENY.update({"ntfy_topics_on", "ntfy_topic_info", "ntfy_topic_geraet", "ntfy_topic_claude"})   # private like notify_url
SIMPLE_KEYS.add("ntfy_topics_on")
NT_HELP = ("ntfy only: alarms stay in your topic, the other messages go to three more topics of the same server (topic-info, "
           "topic-geraet, topic-claude), so the app shows them apart. Subscribe to them under ntfy → «Subscribe topics». Off: "
           "everything goes to one topic as before.")
NT_REC = "On: alarms are not lost among battery and update notes."
SET_HELP["ntfy_topics_on"] = (NT_HELP, NT_REC)

# titles (English key after «{name}: », symbols in front are ignored) -> topic
NT_TITLES = {
    # 🚨 alarm
    "line": "alarm", "dwell area": "alarm", "Something big at the ground": "alarm", "TAMPER ALARM": "alarm", "THEFT ALARM": "alarm",
    "Is it you?": "alarm", "Wi-Fi jamming attack": "alarm", "Quick look at the valuables": "alarm", "new device in the network": "alarm",
    "unknown tracker nearby": "alarm", "Fire watch": "alarm", "TEMPERATURE ALARM": "alarm", "Camera lost": "alarm", "Wake-up alarm": "alarm",
    # 🔋 device
    "power": "geraet", "battery": "geraet", "Battery": "geraet", "battery saver": "geraet", "memory": "geraet", "temperature": "geraet",
    "Temperature": "geraet", "Update": "geraet", "Self-healing": "geraet", "safe start": "geraet", "Back on": "geraet", "Servos": "geraet",
    "Problem": "geraet", "Camera loop disturbed": "geraet", "Web page": "geraet", "Sleep": "geraet", "GoPro": "geraet", "network": "geraet",
    "Network": "geraet", "Lens fogged or dirty": "geraet",
    # ℹ️ info
    "night report": "info", "Weekly detection report": "info", "STORM WARNING": "info", "Missing things": "info", "Reference scan": "info",
    "remote access": "info", "Mode": "info", "Buttons on the device": "info", "Protection": "info", "question from the product page": "info",
    "Training night": "info", "Night test run (simulation)": "info", "Weekly check": "info", "Test run": "info", "Play test": "info",
    "Guest arriving": "info", "Tour": "info", "Video ready": "info", "Only report": "info", "Online game public": "info", "Blinki": "info",
    # 🛠 claude
    "Cloud costs": "claude", "Claude": "claude",
}
# texts without a title (English template; only the part before the first placeholder is compared) -> topic
NT_TEXTS = [
    ("MoveEye is online ({net}): {addr}", "geraet"), ("Fixed again", "geraet"),
    ("Power cut – running on the battery ({pct} %)", "geraet"), ("Power back – battery {pct} %", "geraet"),
    ("Automatic update to version {v} – the program restarts (about 20 s)", "geraet"),
    ("New version {v} available - tap «Update now» on the page", "geraet"),
    ("Internet was gone for {min} min - it is back ({net})", "geraet"),
    ("Simulation switched on automatically (a simulator is online)", "info"), ("Disarmed via MQTT / Home Assistant", "info"),
]
_NT_ALARM_EV = ("person", "prealarm", "warm", "noise", "test")
_NT_LANGS = ("de", "en", "fr", "it", "rm")


def _nt_variants(key):
    out = [key]
    for L in _NT_LANGS:
        try:
            v = tr(key, L)
        except Exception:
            v = key
        if v and v not in out:
            out.append(v)
    return out


def ntfy_cat(p):
    """the topic of a message: 'alarm' / 'info' / 'geraet' / 'claude' (see the head of this part)"""
    c = str((p or {}).get("topic") or "")
    if c in NT_CATS:
        return c
    ev = Notifier._event(p)
    raw = re.sub(r"^\{name\}\s*:\s*", "", str(p.get("info_title") or "")).strip()
    raw = re.sub(r"^\[Test\]\s*", "", raw)
    raw = re.sub(r"^[^\w«]+", "", raw).strip()          # «🧪 Night test run», «⏰ Claude»
    hit = ""
    if raw:
        for key, cat in NT_TITLES.items():
            if any(raw == k_ or raw.startswith(k_ + " ") for k_ in _nt_variants(key)):
                hit = cat
                break
    if ev in _NT_ALARM_EV:
        return "alarm"
    if ev == "tamper":                                    # urgent: alarm, unless it is a fault of the device itself
        return hit if hit in ("geraet", "claude") else "alarm"
    if hit:
        return hit
    text = str(p.get("text") or "").strip()
    for key, cat in NT_TEXTS:
        for k_ in _nt_variants(key):
            pre = k_.split("{")[0].strip()
            if len(pre) >= 8 and text.startswith(pre):
                return cat
    try:
        cls = push_kind(p).get("cls")
    except Exception:
        cls = ""
    if cls in ("hw", "hw_batt"):
        return "geraet"
    if cls == "alarm":
        return "alarm"
    return "info"


def ntfy_base():
    """(server, topic) of notify_url, or None when it is no plain «https://server/topic» address"""
    m = _NT_URL_RE.fullmatch(str(CFG.get("notify_url") or "").strip())
    return (m.group(1), m.group(2)) if m else None


def ntfy_topics_active():
    return bool(CFG.get("ntfy_topics_on", True)) and ntfy_base() is not None


def ntfy_topic_name(cat):
    """the name of the topic of a kind (without server); '' when notify_url is no topic address"""
    b = ntfy_base()
    if b is None:
        return ""
    if cat not in NT_SUFFIX:
        return b[1]
    own = str(CFG.get("ntfy_topic_" + cat) or "").strip()
    if own and _NT_TOPIC_RE.fullmatch(own):
        return own
    suf = NT_SUFFIX[cat]
    return b[1][:64 - len(suf)] + suf


def ntfy_topic_url(p):
    """the address an ntfy message goes to (switch off or no topic address: notify_url as before)"""
    url = str(CFG.get("notify_url") or "").strip()
    if not ntfy_topics_active():
        return url
    return ntfy_base()[0] + "/" + ntfy_topic_name(ntfy_cat(p))


def ntfy_where(p):
    """« · Info» for the log (the name of the kind, never the topic)"""
    if not ntfy_topics_active():
        return ""
    return " · " + NT_NAMES[ntfy_cat(p)]["en"]


def ntfy_mask(msg):
    """a text without the names of the topics (log, status line, test results)"""
    s = str(msg or "")
    b = ntfy_base()
    if b is None:
        return s
    names = sorted({ntfy_topic_name(c) for c in NT_CATS} | {b[1]}, key=len, reverse=True)
    for n in names:
        if n:
            s = s.replace(b[0] + "/" + n, b[0].split("://")[-1]).replace(n, "***")
    return s


def ntfy_display(cat, lang=None):
    """the pretty name in the app (?display=…): «MoveEye 🚨 Alarm»"""
    L = norm_lang(lang)
    dev = str(CFG.get("device_name") or "").strip() or "MoveEye"
    return f"{dev[:24]} {NT_ICON[cat]} {NT_NAMES[cat].get(L) or NT_NAMES[cat]['en']}"


def _nt_links(server, topic, display):
    from urllib.parse import quote
    host = server.split("://", 1)[-1]
    app = f"ntfy://{host}/{topic}?display={quote(display)}" + ("&secure=false" if server.startswith("http://") else "")
    return {"https": f"{server}/{topic}", "app": app}


def ntfy_topics_info(lang=None):
    """for the card «Subscribe topics» (only the administrator: the topics are private)"""
    L = norm_lang(lang)
    b = ntfy_base()
    out = {"ok": True, "on": bool(CFG.get("ntfy_topics_on", True)), "ready": b is not None, "topics": [],
           "ntfy": CFG.get("notify_type") == "ntfy" or push_url_is_ntfy(str(CFG.get("notify_url") or ""))}
    if b is not None:
        for cat in NT_CATS:
            t_ = ntfy_topic_name(cat)
            d = ntfy_display(cat, L)
            out["topics"].append(dict({"id": cat, "ic": NT_ICON[cat], "name": NT_NAMES[cat].get(L) or NT_NAMES[cat]["en"], "display": d,
                                       "topic": t_, "own": bool(cat in NT_SUFFIX and str(CFG.get("ntfy_topic_" + cat) or "").strip())},
                                      **_nt_links(b[0], t_, d)))
    try:
        fb_on = dev_available()
    except NameError:
        fb_on = False
    if fb_on:                                            # the developer's own feedback topic (370), unchanged, not sorted
        try:
            m = _NT_URL_RE.fullmatch(_fb_urls()[0])
        except Exception:
            m = None
        if m:
            d = ntfy_display("feedback", L)
            out["topics"].append(dict({"id": "feedback", "ic": NT_ICON["feedback"], "name": NT_NAMES["feedback"].get(L) or "Feedback",
                                       "display": d, "topic": m.group(2), "own": False}, **_nt_links(m.group(1), m.group(2), d)))
    return out


def ntfy_test_all(lang=None):
    """one short test message to each of the 4 topics -> [{id, ok, msg}] (the feedback topic is never tested)"""
    L = norm_lang(lang)
    b = ntfy_base()
    if b is None:
        return []
    res = []
    for cat in NT_CATS:
        url = b[0] + "/" + ntfy_topic_name(cat)
        title = ntfy_display(cat, L) + " · " + tr("Test", L)
        h = {"Title": _hdr(title), "Priority": "high" if cat == "alarm" else "default"}
        try:
            req = urllib.request.Request(url, data=tr("Test of the topics: this topic works.", L).encode(), headers=h, method="POST")
            with urllib.request.urlopen(req, timeout=15) as r:
                res.append({"id": cat, "ok": 200 <= r.status < 300, "msg": f"HTTP {r.status}"})
        except Exception as e:
            res.append({"id": cat, "ok": False, "msg": ntfy_mask(str(e))[:140]})
    log_event("web", "Test of the ntfy topics: " + ", ".join(f"{NT_NAMES[r['id']]['en']} {'ok' if r['ok'] else 'FAILED'}" for r in res))
    return res


# ---- web: /api/ntfythemen (only the administrator, no app key: the path is in no role's list, 040) ---------------------------
def ntfy_topics_routes(app, reply, body):
    from flask import request, g as g_

    @app.route("/api/ntfythemen", methods=["GET", "POST"])
    def api_ntfythemen():
        d = (body() or {}) if request.method == "POST" else {}
        lang = norm_lang(request.args.get("lang") or (d.get("lang") if isinstance(d, dict) else None))
        if getattr(g_, "role", "admin") != "admin" or getattr(g_, "appkey", None):
            return reply({"ok": False, "error": tr("Only for the administrator", lang)}, 403)
        if request.method == "POST":
            if not isinstance(d, dict) or d.get("action") != "test":
                return reply({"ok": False, "error": "unknown action"}, 400)
            if ntfy_base() is None:
                return reply({"ok": False, "error": tr("First enter the ntfy address (server/topic).", lang)}, 400)
            return reply(dict(ntfy_topics_info(lang), results=ntfy_test_all(lang)))
        resp = reply(ntfy_topics_info(lang))
        try:
            resp.headers["Cache-Control"] = "no-store"          # private topics never stay in the browser cache
        except Exception:
            pass                                         # quiet: only a header
        return resp


_sx_routes_before_nt = sx_routes


def sx_routes(app, watch, reply, body):                    # + /api/ntfythemen (called once by 550)
    _sx_routes_before_nt(app, watch, reply, body)
    ntfy_topics_routes(app, reply, body)


# ---- web: the card «Subscribe topics» in the card ntfy of the push messages (531a) ------------------------------------------
NT_CARD_JS = r"""
<style id="nt-css">
.ntc{margin-top:10px;border:1px solid var(--line);border-radius:10px;padding:6px 8px}
.ntc>summary{cursor:pointer;font-size:14px;padding:4px 0}
.ntr{display:flex;flex-wrap:wrap;align-items:center;gap:6px;padding:7px 0;border-top:1px dashed var(--line)}
.ntr:first-of-type{border-top:0}
.ntr .ntn{flex:1 1 150px;min-width:0}
.ntr .ntn code{display:block;font-size:12px;color:var(--mut);overflow-wrap:anywhere}
.ntr a.btn,.ntr button{padding:4px 8px;font-size:12px}
.ntr .ntq{flex-basis:100%;text-align:center}.ntr .ntq img{width:180px;max-width:70vw;background:#fff;padding:6px;border-radius:8px}
.ntc .ntres{white-space:pre-line;font-size:12.5px;margin-top:4px}
</style>
<script>
(function () {
  try { const D = /*NTDE*/{}; Object.keys(D).forEach(k => { if (!(k in I18N.de)) I18N.de[k] = D[k]; }); } catch (e) {}
  async function copyTxt(s) {
    try { await navigator.clipboard.writeText(s); toast(t("Copied")); return; } catch (e) {}
    const a = document.createElement("textarea"); a.value = s; document.body.appendChild(a); a.select();
    try { document.execCommand("copy"); toast(t("Copied")); } catch (e) {} a.remove();
  }
  async function qr(box, txt) {
    if (box.firstChild) { box.textContent = ""; return; }
    try { const r = await fetch("/api/qr", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({t: txt})});
      if (!r.ok) return; const u = URL.createObjectURL(await r.blob()); const im = el("img"); im.src = u; im.alt = "QR"; box.appendChild(im);
    } catch (e) {}
  }
  // 4.70.0 (Besitzer 10.12.2026): die Karte frischt sich auf, sobald Adresse / Themen geändert sind, und unter der Adresse
  // steht eine Warnung, wenn das Thema fehlt (nur «https://server/» -> der Server lehnt mit 413 ab)
  function ntSig(tgt) { return Array.from(tgt.querySelectorAll("input")).filter(i => !i.closest(".ntc")).map(i => i.type === "checkbox" ? (i.checked ? "1" : "0") : i.value.trim()).join("|"); }
  function ntUrlWarn(tgt) {
    const inp = Array.from(tgt.querySelectorAll("input")).find(i => !i.closest(".ntc") && /^\s*(https?|ntfy):\/\//i.test(i.value || i.placeholder || "") ) ||
                tgt.querySelector("input[type=url], input[type=text]");
    if (!inp) return;
    let w = tgt.querySelector(".nt-warn"); const v = (inp.value || "").trim();
    const bad = /^(https?|ntfy):\/\/[^\/\s]+\/?$/i.test(v);
    if (!bad) { if (w) w.remove(); return; }
    if (!w) { w = el("div", "px-note nt-warn"); w.style.color = "var(--warn, #e0a030)"; (inp.closest(".row") || inp).insertAdjacentElement("afterend", w); }
    w.textContent = "⚠ " + t("The topic is missing: put your topic after the server, e.g. https://ntfy-me.com/my-topic");
  }
  let ntTimer = 0;
  function ntWatch(d, tgt) {
    if (tgt.dataset.ntWatch) return; tgt.dataset.ntWatch = "1";
    const again = () => { clearTimeout(ntTimer); ntTimer = setTimeout(() => { const c = tgt.querySelector(".ntc");
      if (c && c.dataset.sig !== ntSig(tgt)) { const open = c.open; c.remove(); ntCard(d, open); } }, 1500); };
    tgt.addEventListener("input", e => { if (!e.target.closest(".ntc")) ntUrlWarn(tgt); });
    tgt.addEventListener("change", e => { if (!e.target.closest(".ntc")) { ntUrlWarn(tgt); again(); } });
  }
  async function ntCard(d, wasOpen) {
    const tgt = d.querySelector('.pxc[data-ch="ntfy"] .pxc-b'); if (!tgt) return;
    ntWatch(d, tgt); ntUrlWarn(tgt);
    const old = tgt.querySelector(".ntc");
    if (old) { if (old.dataset.sig === ntSig(tgt)) return; wasOpen = old.open; old.remove(); }
    let P; try { const r = await fetch("/api/ntfythemen?lang=" + LANG, {cache: "no-store"}); if (!r.ok) return; P = await r.json(); } catch (e) { return; }
    if (!P || P.ok === false) return;
    if (tgt.querySelector(".ntc")) return;                 // a second call came first
    const c = el("details", "ntc"); c.id = "nt-card"; c.dataset.sig = ntSig(tgt); if (wasOpen) c.open = true;
    c.appendChild(el("summary", "", "📬 " + t("Subscribe topics")));
    c.appendChild(el("div", "px-note", P.on ? t("Each kind of message has its own topic: subscribe to all of them in the ntfy app (tap «Open in the app» on the phone, or scan the QR code).")
      : t("The switch «Sort push messages by topic» is off: everything goes to the alarm topic.")));
    if (!P.ready) c.appendChild(el("div", "px-note", "⚠ " + t("First enter the ntfy address (server/topic).")));
    (P.topics || []).forEach(x => {
      const r = el("div", "ntr"); r.dataset.topic = x.id;
      const n = el("div", "ntn"); n.appendChild(document.createTextNode(x.ic + " " + x.name + (x.own ? " ✎" : ""))); n.appendChild(el("code", "", x.topic));
      const a = el("a", "btn sec", "📲 " + t("Open in the app")); a.href = x.app;
      const h = el("a", "btn sec", "🌐 https"); h.href = x.https; h.target = "_blank"; h.rel = "noopener";
      const q = el("button", "sec", "▦ QR"); q.type = "button"; const qb = el("div", "ntq");
      q.onclick = () => qr(qb, x.app);
      const cp = el("button", "sec", "⧉ " + t("Copy")); cp.type = "button"; cp.onclick = () => copyTxt(x.app);
      r.append(n, a, h, q, cp, qb); c.appendChild(r); });
    if (P.ready) {
      const tb = el("button", "sec", "🧪 " + t("Test to all 4 topics")); tb.type = "button"; const res = el("div", "ntres mut");
      tb.onclick = async () => { tb.disabled = true; res.textContent = t("testing …");
        try { const r = await post("/api/ntfythemen", {action: "test", lang: LANG});
          res.textContent = !r || r.ok === false ? "⚠ " + ((r && r.error) || "error") : (r.results || []).map(z => (z.ok ? "✓ " : "✗ ") + (((r.topics || []).find(y => y.id === z.id) || {}).name || z.id) + " – " + z.msg).join("\n");
        } catch (e) { res.textContent = "⚠ error"; } tb.disabled = false; };
      c.append(tb, res);
    }
    c.appendChild(el("div", "px-note", t("Tip: in the app you can rename the existing alarm topic (long press → display name), e.g. «MoveEye 🚨 Alarm».")));
    tgt.appendChild(c);
  }
  try { const _pp = window.pushPanel; if (_pp) window.pushPanel = function (d) { const r = _pp.apply(this, arguments); try { ntCard(d); } catch (e) {} return r; }; } catch (e) {}
})();
</script>
"""

_HX_NT = {
    "The topic is missing: put your topic after the server, e.g. https://ntfy-me.com/my-topic": (
        "Das Thema fehlt: dein Thema gehört hinten an den Server, z. B. https://ntfy-me.com/mein-thema",
        "Le sujet manque : ton sujet va après le serveur, p. ex. https://ntfy-me.com/mon-sujet",
        "Manca l’argomento: il tuo argomento va dopo il server, p. es. https://ntfy-me.com/mio-argomento",
        "Il tema manca: tes tema vegn suenter il server, p. ex. https://ntfy-me.com/mes-tema"),
    "Sort push messages by topic (ntfy: Alarm, Info, Device, Claude)": (
        "Pushes nach Themen sortieren (ntfy: Alarm, Info, Gerät, Claude)", "Trier les notifications par sujet (ntfy : Alarme, Info, Appareil, Claude)",
        "Ordinare le notifiche per argomento (ntfy: Allarme, Info, Dispositivo, Claude)", "Zavrar ils avis push tenor tema (ntfy: Alarm, Info, Apparat, Claude)"),
    "ntfy topic «Info» (empty = automatic)": ("ntfy-Thema «Info» (leer = automatisch)", "Sujet ntfy « Info » (vide = automatique)",
                                             "Argomento ntfy «Info» (vuoto = automatico)", "Tema ntfy «Info» (vid = automatic)"),
    "ntfy topic «Device» (empty = automatic)": ("ntfy-Thema «Gerät» (leer = automatisch)", "Sujet ntfy « Appareil » (vide = automatique)",
                                               "Argomento ntfy «Dispositivo» (vuoto = automatico)", "Tema ntfy «Apparat» (vid = automatic)"),
    "ntfy topic «Claude» (empty = automatic)": ("ntfy-Thema «Claude» (leer = automatisch)", "Sujet ntfy « Claude » (vide = automatique)",
                                               "Argomento ntfy «Claude» (vuoto = automatico)", "Tema ntfy «Claude» (vid = automatic)"),
    NT_HELP: ("Nur ntfy: Alarme bleiben in deinem Thema, die anderen Meldungen gehen an drei weitere Themen desselben Servers (Thema-info, "
              "Thema-geraet, Thema-claude) – so zeigt die App sie getrennt. Abonnieren unter ntfy → «Themen abonnieren». Aus: alles wie "
              "bisher an ein Thema.",
              "ntfy seulement : les alarmes restent dans ton sujet, les autres messages vont vers trois autres sujets du même serveur "
              "(sujet-info, sujet-geraet, sujet-claude), l’app les affiche séparément. S’abonner sous ntfy → « S’abonner aux sujets ». "
              "Désactivé : tout va vers un seul sujet comme avant.",
              "Solo ntfy: gli allarmi restano nel tuo argomento, gli altri messaggi vanno a tre altri argomenti dello stesso server "
              "(argomento-info, argomento-geraet, argomento-claude), così l’app li mostra separati. Iscriversi sotto ntfy → «Iscriversi "
              "agli argomenti». Spento: tutto va a un solo argomento come prima.",
              "Mo ntfy: ils alarms restan en tes tema, ils auters messadis van a trais ulteriurs temas dal medem server (tema-info, "
              "tema-geraet, tema-claude) – uschia mussa l’app els separadamain. Abunar sut ntfy → «Abunar temas». Deactivà: tut va sco "
              "fin qua ad in tema."),
    NT_REC: ("An: Alarme gehen nicht zwischen Akku- und Update-Meldungen unter.", "Activé : les alarmes ne se perdent pas parmi les messages de batterie et de mise à jour.",
             "Acceso: gli allarmi non si perdono tra i messaggi di batteria e aggiornamento.", "Activà: ils alarms na van betg a perder tranter ils messadis da battaria e d’actualisaziun."),
    "Subscribe topics": ("Themen abonnieren", "S’abonner aux sujets", "Iscriversi agli argomenti", "Abunar temas"),
    "Each kind of message has its own topic: subscribe to all of them in the ntfy app (tap «Open in the app» on the phone, or scan the QR code).": (
        "Jede Art Meldung hat ihr eigenes Thema: alle in der ntfy-App abonnieren (auf dem Handy «In der App öffnen» tippen oder den QR-Code scannen).",
        "Chaque type de message a son propre sujet : abonne-toi à tous dans l’app ntfy (touche « Ouvrir dans l’app » sur le téléphone ou scanne le code QR).",
        "Ogni tipo di messaggio ha il suo argomento: iscriviti a tutti nell’app ntfy (tocca «Apri nell’app» sul telefono o scansiona il codice QR).",
        "Mintga gener da messadi ha ses agen tema: abunescha tuts en l’app ntfy (tutga «Avrir en l’app» sin il telefonin u scannescha il code QR)."),
    "The switch «Sort push messages by topic» is off: everything goes to the alarm topic.": (
        "Der Schalter «Pushes nach Themen sortieren» ist aus: alles geht an das Alarm-Thema.",
        "L’interrupteur « Trier les notifications par sujet » est désactivé : tout va vers le sujet des alarmes.",
        "L’interruttore «Ordinare le notifiche per argomento» è spento: tutto va all’argomento degli allarmi.",
        "Il cumutatur «Zavrar ils avis push tenor tema» è deactivà: tut va al tema dals alarms."),
    "First enter the ntfy address (server/topic).": ("Zuerst die ntfy-Adresse (Server/Thema) eintragen.", "Saisis d’abord l’adresse ntfy (serveur/sujet).",
                                                     "Inserisci prima l’indirizzo ntfy (server/argomento).", "Endatescha l’emprim l’adressa ntfy (server/tema)."),
    "Open in the app": ("In der App öffnen", "Ouvrir dans l’app", "Apri nell’app", "Avrir en l’app"),
    "Test to all 4 topics": ("Test an alle 4 Themen", "Test vers les 4 sujets", "Test a tutti e 4 gli argomenti", "Test a tuts 4 temas"),
    "Test of the topics: this topic works.": ("Test der Themen: dieses Thema funktioniert.", "Test des sujets : ce sujet fonctionne.",
                                              "Test degli argomenti: questo argomento funziona.", "Test dals temas: quest tema funcziunescha."),
    "Tip: in the app you can rename the existing alarm topic (long press → display name), e.g. «MoveEye 🚨 Alarm».": (
        "Tipp: in der App kannst du das bestehende Alarm-Thema umbenennen (lange drücken → Anzeigename), z. B. «MoveEye 🚨 Alarm».",
        "Astuce : dans l’app tu peux renommer le sujet d’alarme existant (appui long → nom affiché), p. ex. « MoveEye 🚨 Alarme ».",
        "Consiglio: nell’app puoi rinominare l’argomento d’allarme esistente (pressione lunga → nome visualizzato), p. es. «MoveEye 🚨 Allarme».",
        "Tip: en l’app pos ti renumnar il tema d’alarm existent (smatgar ditg → num mussà), p.ex. «MoveEye 🚨 Alarm»."),
    "Subscribe topics (browser)": ("Themen abonnieren (Browser)", "S’abonner aux sujets (navigateur)", "Iscriversi agli argomenti (browser)", "Abunar temas (browser)"),
    "Copied": ("Kopiert", "Copié", "Copiato", "Copià"),
    "Copy": ("Kopieren", "Copier", "Copia", "Copiar"),
    "Only for the administrator": ("Nur für den Administrator", "Seulement pour l’administrateur", "Solo per l’amministratore", "Mo per l’administratur"),
    "Test": ("Test", "Test", "Test", "Test"),
    "testing …": ("teste …", "test en cours …", "test in corso …", "test …"),
}
hx_register(_HX_NT)

WEB_PAGE = WEB_PAGE.replace("</body>", NT_CARD_JS.replace("/*NTDE*/{}", json.dumps({_k: DE.get(_k, _v[0]) for _k, _v in _HX_NT.items()},
                                                                                     ensure_ascii=False), 1) + "</body>", 1)

# ---- the guide (section «notify»): DE / EN, fr / it / rm ---------------------------------------------------------------------
HELP_NT = {
    "de": '<p id="nt-help"><b>📬 Pushes nach Themen (ntfy):</b> Alarme (Person, Wärme, Lärm, Sabotage, Vor-Alarm, Test) bleiben in deinem Thema. '
          'Die anderen Meldungen gehen an drei weitere Themen desselben Servers: <b>ℹ️ Info</b> (Wetter, Tagesbericht, Hinweise, Spiele), '
          '<b>🔋 Gerät</b> (Akku, Strom, Updates, Fehler, Neustart, Speicher) und <b>🛠 Claude</b> (Pi-Aufträge, Videos, Cloud-Kosten). Die Namen '
          'bildet MoveEye selbst (Thema-info, Thema-geraet, Thema-claude); eigene Namen unter Push → ntfy. Abonnieren: Push → ntfy → '
          '«Themen abonnieren» – je Thema «In der App öffnen», QR-Code oder Kopieren, dann «Test an alle 4 Themen». Nur der Administrator '
          'sieht die Karte. <b>Tipp:</b> das bestehende Alarm-Thema in der App umbenennen (lange drücken → Anzeigename, z. B. «MoveEye 🚨 '
          'Alarm»). Schalter «Pushes nach Themen sortieren» aus = alles wie bisher an ein Thema.</p>'
          '<p><b>📶 Schwaches Netz:</b> Ein Alarm geht zuerst mit Bild hinaus. Klappt das nicht in 8 Sekunden, kommt sofort der Text allein, das Bild folgt ohne Ton. Ohne Netz warten Alarme und die Meldungen «Stromausfall», «Strom wieder da», «Akku fast leer» und «Akku leer» und kommen später mit «verspätet, von …». Bei laufendem Schutz meldet MoveEye auch, wenn die KI nicht lädt, die Uhr falsch ist (mit Ruhezeiten oder Zeitplan) oder das Wärmebild gestört ist (wenn nachts eine Person auch warm sein muss).</p>',
    "en": '<p id="nt-help"><b>📬 Push messages by topic (ntfy):</b> alarms (person, warm body, noise, sabotage, pre-alarm, test) stay in your topic. '
          'The other messages go to three more topics of the same server: <b>ℹ️ Info</b> (weather, daily report, notes, games), <b>🔋 Device</b> '
          '(battery, power, updates, errors, restart, memory) and <b>🛠 Claude</b> (Pi tasks, videos, cloud costs). MoveEye makes the names '
          '(topic-info, topic-geraet, topic-claude); own names under Push → ntfy. Subscribe: Push → ntfy → «Subscribe topics» – per topic '
          '«Open in the app», QR code or Copy, then «Test to all 4 topics». Only the administrator sees the card. <b>Tip:</b> rename the '
          'existing alarm topic in the app (long press → display name, e.g. «MoveEye 🚨 Alarm»). Switch «Sort push messages by topic» off = '
          'everything to one topic as before.</p>'
          '<p><b>📶 Weak network:</b> An alarm first goes out with its picture. If that takes more than 8 seconds, the text comes alone at once and the picture follows without sound. Without a network, alarms and the messages «Power cut», «Power back», «Battery almost empty» and «Battery empty» wait and come later with «late, from …». While protection is on, MoveEye also tells you when the AI does not load, the clock is wrong (with quiet hours or a schedule) or the thermal picture fails (when a person must also be warm at night).</p>',
    "fr": '<p id="nt-help"><b>📬 Notifications par sujet (ntfy) :</b> les alarmes (personne, corps chaud, bruit, sabotage, pré-alarme, test) '
          'restent dans ton sujet. Les autres messages vont vers trois autres sujets du même serveur : <b>ℹ️ Info</b> (météo, rapport du jour, '
          'remarques, jeux), <b>🔋 Appareil</b> (batterie, courant, mises à jour, erreurs, redémarrage, mémoire) et <b>🛠 Claude</b> (tâches du Pi, '
          'vidéos, coûts cloud). MoveEye crée les noms (sujet-info, sujet-geraet, sujet-claude) ; noms propres sous Push → ntfy. S’abonner : '
          'Push → ntfy → « S’abonner aux sujets » – par sujet « Ouvrir dans l’app », code QR ou Copier, puis « Test vers les 4 sujets ». '
          'Seul l’administrateur voit la carte. <b>Astuce :</b> renomme le sujet d’alarme existant dans l’app (appui long → nom affiché, '
          'p. ex. « MoveEye 🚨 Alarme »). Interrupteur « Trier les notifications par sujet » désactivé = tout vers un seul sujet comme avant.</p>'
          '<p><b>📶 Réseau faible :</b> une alarme part d’abord avec l’image. Si cela prend plus de 8 secondes, le texte arrive seul tout de suite et l’image suit sans son. Sans réseau, les alarmes et les messages de coupure et de retour du courant et de batterie presque vide ou vide attendent et arrivent plus tard avec « en retard, de … ». Quand la protection est active, MoveEye signale aussi si l’IA ne se charge pas, si l’horloge est fausse (avec heures calmes ou horaire) ou si l’image thermique est en panne (si une personne doit aussi être chaude la nuit).</p>',
    "it": '<p id="nt-help"><b>📬 Notifiche per argomento (ntfy):</b> gli allarmi (persona, corpo caldo, rumore, sabotaggio, preallarme, test) '
          'restano nel tuo argomento. Gli altri messaggi vanno a tre altri argomenti dello stesso server: <b>ℹ️ Info</b> (meteo, rapporto del '
          'giorno, avvisi, giochi), <b>🔋 Dispositivo</b> (batteria, corrente, aggiornamenti, errori, riavvio, memoria) e <b>🛠 Claude</b> '
          '(incarichi del Pi, video, costi cloud). MoveEye crea i nomi (argomento-info, argomento-geraet, argomento-claude); nomi propri sotto '
          'Push → ntfy. Iscriversi: Push → ntfy → «Iscriversi agli argomenti» – per argomento «Apri nell’app», codice QR o Copia, poi «Test a '
          'tutti e 4 gli argomenti». Solo l’amministratore vede la scheda. <b>Consiglio:</b> rinomina l’argomento d’allarme esistente nell’app '
          '(pressione lunga → nome visualizzato, p. es. «MoveEye 🚨 Allarme»). Interruttore «Ordinare le notifiche per argomento» spento = '
          'tutto a un solo argomento come prima.</p>'
          '<p><b>📶 Rete debole:</b> un allarme parte prima con l’immagine. Se ci vogliono più di 8 secondi, arriva subito il testo da solo e l’immagine segue senza suono. Senza rete, gli allarmi e i messaggi di interruzione e ritorno della corrente e di batteria quasi scarica o scarica aspettano e arrivano più tardi con «in ritardo, delle …». Con la protezione attiva MoveEye avvisa anche se l’IA non si carica, se l’orologio è sbagliato (con ore di silenzio o programma orario) o se l’immagine termica è guasta (se di notte una persona deve anche essere calda).</p>',
    "rm": '<p id="nt-help"><b>📬 Avis push tenor tema (ntfy):</b> ils alarms (persuna, corp chaud, canera, sabotascha, prealarm, test) restan en '
          'tes tema. Ils auters messadis van a trais ulteriurs temas dal medem server: <b>ℹ️ Info</b> (aura, rapport dal di, indicaziuns, gieus), '
          '<b>🔋 Apparat</b> (battaria, current, actualisaziuns, errurs, reaviar, memoria) e <b>🛠 Claude</b> (incumbensas dal Pi, videos, custs '
          'cloud). MoveEye fa ils nums (tema-info, tema-geraet, tema-claude); agens nums sut Push → ntfy. Abunar: Push → ntfy → «Abunar temas» '
          '– per tema «Avrir en l’app», code QR u Copiar, lura «Test a tuts 4 temas». Mo l’administratur vesa la carta. <b>Tip:</b> renumnar '
          'il tema d’alarm existent en l’app (smatgar ditg → num mussà, p.ex. «MoveEye 🚨 Alarm»). Cumutatur «Zavrar ils avis push tenor tema» '
          'deactivà = tut sco fin qua ad in tema.</p>'
          '<p><b>📶 Rait flaivla:</b> in alarm va l’emprim cun il maletg. Sche quai dura pli che 8 secundas, vegn il text sulet immediat ed il maletg suonda senza tun. Senza rait spetgan ils alarms ed ils messadis d’interrupziun e return dal current e d’accu bunamain vid u vid e vegnan pli tard cun «tard, da las …». Cun la protecziun activa annunzia MoveEye era sche l’IA na sa chargia betg, sche l’ura è fallada (cun uras quietas u in urari) u sche il maletg termic ha in disturbi (sche ina persuna sto la notg era esser chauda).</p>',
}


def _help_nt(doc, lang):
    i = doc.find('<section id="notify"')
    if i < 0 or 'id="nt-help"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_NT[lang] + doc[j:] if j >= 0 else doc


_hp_en_nt = HELP_PAGE.find('<div lang="en">')
if _hp_en_nt > 0:
    HELP_PAGE = _help_nt(HELP_PAGE[:_hp_en_nt], "de") + _help_nt(HELP_PAGE[_hp_en_nt:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_nt(HELP_X[_L], _L)


# ---- --self-test ------------------------------------------------------------------------------------------------------------
def ntfy_topics_selftest():
    keys = ("notify_url", "notify_type", "ntfy_topics_on", "ntfy_topic_info", "ntfy_topic_geraet", "ntfy_topic_claude", "lang", "device_name")
    keep = {k: CFG.get(k) for k in keys}
    try:
        CFG.update(notify_url="https://ntfy.example.invalid/test-abc", notify_type="ntfy", ntfy_topics_on=True, ntfy_topic_info="",
                   ntfy_topic_geraet="", ntfy_topic_claude="", lang="de", device_name="MoveEye")
        P = lambda **kw: dict({"event": "info", "persons": 0, "time": "2026-12-08T22:00:00", "snapshot": None, "rain": False,
                               "wind": "", "source": "cam", "link": ""}, **kw)
        N = "{name}: "
        cases = [  # (payload, expected)
            (P(event="person", persons=1), "alarm"), (P(event="prealarm"), "alarm"), (P(event="warm"), "alarm"), (P(event="noise"), "alarm"),
            (P(event="test"), "alarm"), (P(event="tamper", text="x", info_title=N + tr("TAMPER ALARM")), "alarm"),
            (P(event="tamper", text="x", info_title=N + tr("THEFT ALARM")), "alarm"),
            (P(text="a", info_title=N + tr("line")), "alarm"),
            (P(event="tamper", text="x", info_title=N + tr("Problem") + " – Kamera"), "geraet"),
            (P(text=trf("Battery almost empty: about {pct} % ({hours:.1f} h) left – please charge or swap", pct=12, hours=1.5), info_title=N + tr("battery")), "geraet"),
            (P(text=trf("Power back – battery {pct} %", pct=80)), "geraet"),
            (P(text=trf("Automatic update to version {v} – the program restarts (about 20 s)", v="9.9.9"), info_title=N + "Update"), "geraet"),
            (P(text=trf("Memory card almost full: {free} MB free - the oldest recordings are deleted", free=50), info_title=N + tr("memory")), "geraet"),
            (P(text=tr("Fixed again") + ": cam"), "geraet"), (P(text="x", info_title=N + tr("safe start")), "geraet"),
            (P(text="x", info_title=N + tr("night report")), "info"), (P(text="x", info_title=N + tr("STORM WARNING")), "info"),
            (P(text="x", info_title=N + "🗣 Blinki"), "info"), (P(text="Irgendein Hinweis"), "info"),
            (P(text="x", info_title=N + tr("Cloud costs")), "claude"), (P(text="x", info_title=N + "⏰ Claude"), "claude"),
            (P(text="✓ Auftrag fertig", info_title="MoveEye", topic="claude"), "claude"),
            (P(text="Test-Version", info_title="MoveEye", topic="geraet"), "geraet"),
        ]
        for p, want in cases:
            got = ntfy_cat(p)
            assert got == want, f"topic of {p.get('event')} «{p.get('info_title')}» «{p.get('text')}»: {got} instead of {want}"
        # the addresses: same server, topic + ending; own names; the alarm stays notify_url
        assert ntfy_topic_url(P(event="person")) == "https://ntfy.example.invalid/test-abc"
        assert ntfy_topic_url(P(text="x", info_title=N + tr("night report"))) == "https://ntfy.example.invalid/test-abc-info"
        assert ntfy_topic_url(P(text="x", topic="geraet")) == "https://ntfy.example.invalid/test-abc-geraet"
        assert ntfy_topic_url(P(text="x", topic="claude")) == "https://ntfy.example.invalid/test-abc-claude"
        CFG["ntfy_topic_info"] = "fantasie-xyz"
        assert ntfy_topic_url(P(text="x", topic="info")) == "https://ntfy.example.invalid/fantasie-xyz"
        assert set_text("ntfy_topic_info", "bad topic/x")[0] is False, "only a topic name"
        CFG["ntfy_topic_info"] = ""
        assert len(ntfy_topic_name("geraet")) <= 64
        CFG["notify_url"] = "https://ntfy.example.invalid/" + "a" * 64
        assert len(ntfy_topic_name("geraet")) == 64 and ntfy_topic_name("geraet").endswith("-geraet")
        CFG["notify_url"] = "https://ntfy.example.invalid/test-abc"
        # switch off: everything to one topic as before
        CFG["ntfy_topics_on"] = False
        for p, _w in cases:
            assert ntfy_topic_url(p) == "https://ntfy.example.invalid/test-abc", "switch off: one topic"
        assert ntfy_where(cases[0][0]) == ""
        CFG["ntfy_topics_on"] = True
        # an address that is no plain topic (webhook path): unchanged
        CFG["notify_url"] = "https://hook.example.invalid/api/webhook/x"
        assert ntfy_topic_url(P(text="x", topic="info")) == "https://hook.example.invalid/api/webhook/x" and not ntfy_topics_active()
        CFG["notify_url"] = "https://ntfy.example.invalid/test-abc"
        # the card: 4 topics, links with ?display=, no feedback topic without the developer area
        info = ntfy_topics_info("de")
        assert [x["id"] for x in info["topics"]][:4] == list(NT_CATS)
        x = info["topics"][2]
        assert x["app"].startswith("ntfy://ntfy.example.invalid/test-abc-geraet?display=") and "Ger%C3%A4t" in x["app"], x["app"]
        assert x["https"] == "https://ntfy.example.invalid/test-abc-geraet"
        keep_dev = CFG.get("dev_area")
        try:
            CFG["dev_area"] = False
            assert "feedback" not in [t_["id"] for t_ in ntfy_topics_info("de")["topics"]], "feedback topic only in the developer area"
            CFG["dev_area"] = True
            fb = [t_ for t_ in ntfy_topics_info("en")["topics"] if t_["id"] == "feedback"]
            assert fb and "display=MoveEye%20%F0%9F%92%A1%20Feedback" in fb[0]["app"], fb
        finally:
            CFG["dev_area"] = keep_dev
        # never a topic in a log line
        m_ = ntfy_mask("<urlopen error [Errno -2] https://ntfy.example.invalid/test-abc-info failed> test-abc-claude")
        assert "test-abc" not in m_ and "ntfy.example.invalid" in m_, m_
        assert "test-abc" not in ntfy_where(P(text="x", topic="info")) and ntfy_where(P(text="x", topic="info")) == " · Info"
        # texts in every language
        for k_ in _HX_NT:
            for L in ("fr", "it", "rm"):
                assert TRX[L].get(k_), f"{L}: {k_}"
    finally:
        CFG.update(keep)
    return True


SELFTEST_EXTRA.append(("ntfy topics: Alarm, Info, Device, Claude (635d)", ntfy_topics_selftest))
