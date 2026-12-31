#!/usr/bin/env python3
"""Schliessen-Knopf überall (Besitzer 05.12.2026): am Handy läuft MoveEye oft in einem Vollbild-Browser OHNE Zurück-Taste.
Jede Seite, jedes Fenster / Overlay und jede Vorschau / Ansicht braucht einen sichtbaren «×» oder «‹ Zurück», der auch geht.

Ergänzt werkzeuge/schliessen_test.py (15.11.2026: feste Liste von Seiten, Funkgerät, Morse, App-Modus): hier kommen die Adressen
automatisch aus der App, dazu Dateien als Seite, Fehlerseiten, Gast-Seiten und die Overlays aus dem Quelltext.

  python3 werkzeuge/schliessen_alle_test.py                     # neuste webcam_bewegung_*.py
  python3 werkzeuge/schliessen_alle_test.py --datei X.py --zeigen
  python3 werkzeuge/schliessen_alle_test.py --ohne-browser      # nur Quelltext und Adressen (schnell)

Ablauf (Playwright, Handy 390 × 844, jede Adresse in einem NEUEN Reiter = keine Geschichte, kein Browser-Zurück):
  1. alle Adressen aus der Flask-Tabelle der gebauten Datei (wie web_rauchtest.py) - neue Adressen kommen von selbst dazu;
  2. jede GET-Adresse als Seite öffnen (Platzhalter mit Beispielwerten): HTML muss einen sichtbaren Weg zurück haben
     (eigener ×/‹/Zurück, der allgemeine «✕ Zurück» von Teil 340, oder die Reiter der App mit «Home»); eine Datei
     (Bild, SVG, PDF, Text, Ton, Video, Bildstrom) und eine Fehlermeldung kommen in der Ansicht mit «‹ Zurück · Name · ⬇»
     (Teil 340 FILE_VIEW, nur bei Sec-Fetch-Dest: document); Downloads (attachment) bleiben Downloads;
  3. der Knopf wird gedrückt: die Seite muss weggehen (zur Startseite der Gruppe, ohne Geschichte);
  4. Overlays: auf jeder Seite jedes versteckte Vollbild-Element (position: fixed, deckt fast alles) sichtbar machen und
     prüfen, dass es einen × / Zurück hat; dazu die Ansichten aus ANSICHTEN (Rucksack-Vorschau SVG / Bild / PDF / Text,
     Claude-Chat-Ansicht, Lightbox …) wirklich öffnen und schliessen.
Ausnahmen nur mit Grund in AUSNAHMEN (APIs, Downloads, Bilder für <img>, Ströme, Dienst-Adressen).
"""
import argparse
import base64
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import web_rauchtest as wr                                       # noqa: E402  (Adressen aus der Flask-Tabelle, Beispielwerte)

PASSWORT = wr.PASSWORT
HANDY = {"width": 390, "height": 844}
GAST = "schliessenGast" + base64.b16encode(os.urandom(5)).decode().lower()

# Weg zurück einer SEITE / ANSICHT: sichtbarer Knopf / Link mit diesem Text (oder Titel / aria-label bei einem Symbol-Knopf)
ZURUECK_RE = (r"^\s*(‹|«|←|⟵|❮|◀|×|✕|✖|⨯)|zur(ü|u)ck|schlie(ss|ß)en|\bback\b|\bclose\b|retour|fermer|indietro|chiudi|"
              r"enavos|serrar")
# in einem Dialog / Overlay genügt auch ein Knopf, der ihn beendet
DIALOG_RE = ZURUECK_RE + r"|abbrechen|\bcancel\b|annuler|annulla|interrumper|fertig|\bdone\b|termin|\bfatto\b|\bok\b|später|later"

# Adressen, die als Seite geöffnet KEINE Ansicht mit Zurück brauchen - nur mit Grund (Anfang der Regel oder genaue Regel)
AUSNAHMEN = {
    "/": "die Startseite selbst (dorthin führt jedes «Zurück»)",
    "/g/<token>": "Startseite des Gasts (sein «/», dorthin führt jedes «Zurück» der Gast-Seiten)",
    "/tv/<key>/": "TV-Anzeige: läuft dauernd auf dem Fernseher, kein Handy",
    "/game/<tok>/ws": "WebSocket des Online-Spiels",
    "/vnc/ws": "WebSocket des Pi-Bildschirms (VNC, Teil 639zzzzzzzzzzzzb) – keine Seite",
    "/static/<path:filename>": "Flask-Standard, kein Ordner",
}
# Seiten ohne eigene Reiterleiste, deren Weg im Inhalt liegt und vom Browser-Teil gefunden wird, brauchen keine Ausnahme.
# Overlays ab 50 % des Bildschirms (position: fixed), die keinen eigenen × brauchen - nur mit Grund (id oder Klasse):
OVERLAY_OHNE = {
    "#g2-ov": "durchsichtige Ebene des Rundgangs (Teil 516), fängt nur Antippen ab, der Rundgang hat «✕»",
    "#g2-spot": "Lichtkegel des Rundgangs (Teil 516), ohne Inhalt",
    ".vs-bg": "Hintergrundbild der Info-Seite",
    "#tz-drop": "Ablegen-Fläche beim Ziehen einer Datei auf den Rucksack (nur während des Ziehens)",
    "#v": "Video als Hintergrund des Kinos (/kino hat «✕ Zurück»)",
    "#tl-img": "Bild des Trailers (die Seite hat «Zurück»)",
    "#vf-img": "Bild der Vorführung (die Seite hat «Zurück»)",
    "#vf-start": "Startkarte der Vorführung (die Seite hat «Zurück»)",
    "#unt-host": "Halter des Untersuchen-Fensters (pointer-events: none)",
}
# jedes Vollbild-Overlay im Quelltext (CSS position: fixed über den ganzen Bildschirm) - neu = rot, bis es hier mit dem Weg
# zurück steht. Wert: wie es sich schliessen lässt (geprüft beim Eintragen, Schliessen-Knopf 05.12.2026)
OVERLAYS = {
    "#alx-what-lb": "✕ oben rechts, Esc, daneben antippen (066)", ".mwr-bg": "× oben rechts, daneben antippen (Ruhemodus 639zzzzzzzzzzr)", "#big": "✕ (Kameras 520, Nachrichten 522)",
    "#cc-view": "‹ Zurück, Esc, Zurück des Browsers (Claude-Chat 639zzzzk)", "#fv-pin": "✕ (Favoriten 639zzzi)",
    "#fx-dim": "Fenster von «Mehr» mit ✕ (639zzzzx)", "#g-bigov": "✕ oben rechts, Antippen (470, neu 341)",
    "#g2-hs": "✕ (Rundgang 516)", "#g2-ov": OVERLAY_OHNE["#g2-ov"], "#gw": "‹ Zurück / ✕ (Spiel-Assistent 470)",
    "#tl-pick": "‹ Zurück (Trailer-Auswahl 639n)", "#pv": "✕ (Live-Vorschau 538)", "#pw-ov": "✕ (Passwort 530)", "#pwd-ov": "Abbrechen (530)", "#qr-ov": "Schliessen (587)",
    "#ra-frame": "‹ Zurück im Radio (639zzzzd)", "#rk-ov": "✕ / Abbrechen (Rucksack 639zzzzr)", "#rs-ed": "✕ / Abbrechen (Werkzeuge 460)",
    "#sv": "«⋯ Mehr» › «▦ Klassische Live-Seite», Untermenüs mit ✕ (Sim-Ansicht 639zt; oben nur eine Zeile, Besitzer 30.12.2026)", "#talk-ov": "Schliessen (Sprechen 530)", "#tl-img": OVERLAY_OHNE["#tl-img"],
    "#tp-dlg": "Abbrechen (Transportmodus 639zzzt)", "#unt-up": "✕ (Untersuchen 639zze)", "#v": OVERLAY_OHNE["#v"],
    "#vf-img": OVERLAY_OHNE["#vf-img"], "#vf-start": OVERLAY_OHNE["#vf-start"], "#viewer": "✕ fest oben rechts, ✕ Schliessen, Esc (Zeitleiste 523, neu 341)",
    ".big": "✕ oben rechts in gross (Weitwinkel 591, neu 341)", ".fs": "✕ (Simulator-Vollbild 470)",
    ".g2m": "Später / ✕ (Rundgang-Karte 516)", ".kq-fsp": "✕ (Offline-Karten-Vollbild 639zzq)", ".lb": "✕ (Rucksack 639zzc)",
    ".lv-vbox": "✕ (Simulator-Bild gross, 530)", ".modal": "✕ (Aufnahmen 540)", ".mwt-ov": "Schliessen (Assistent 312)",
    ".pl-lb": "✕ (Packlisten-Bild 639zzw)", ".pl-ov": "‹ / ✕ (Packlisten 639zzw)", ".prt-wiz": "‹ Zurück / Abbrechen / OK (530)",
    ".sheet": "✕ Schliessen (Morse-Funk 639zzzf)", ".tz-lb": "✕ (Rucksack-Vorschau 639zzc, Ansicht 639zzzzv)",
    ".blt-own": "✕ (Blatt-Scanner 639zzzzzzzzzzzzzq ohne MWFX)", ".blt-lvl": "✕ der Hülle MWFX (Blatt-Scanner 639zzzzzzzzzzzzzq im Fenster von «Mehr»)",
    ".zoom": "‹ Zurück / ✕ (Almanach-Bild 630)", "#mf-text": "✕ (letzte Antwort des Claude-Gesichts 639zzzzk_claude_zz_gesicht)",
    ".dm-sh": "‹ Zurück / ✕, Esc, daneben antippen (Dateimanager 639zzzzzzzt)", ".wu-solo": "× oben rechts (#wu-solo-x), Esc (Bauen › Unterlagen, nur wenn die Hülle ablehnt, 639we 5.1.0)", "#tz-drop": OVERLAY_OHNE["#tz-drop"], ".tz-drop": OVERLAY_OHNE["#tz-drop"],
    "#pnr-own": "× oben rechts, daneben antippen (Panorama-Fenster, nur wenn MWFX.panel nicht geht, 639zzzzzzzzzzzzzf)",
    "#sp-own": "× oben rechts, daneben antippen (Pop-up «Simulator wählen», nur wenn MWFX.panel nicht geht, 639zzzzzzzzzzzzzh)",
    "#cn-dim": "Abbrechen, Esc, daneben antippen (Rückfrage vor jedem Wechsel, «Verbindung» 639zzzzzzzzzzzzzzx, Skizze Besitzer 25.12.2026)",
    "#pnv": "× oben rechts (#pnv-x), Esc (⛶ Vollbild-Ansicht Panorama / 360°, 639zzzzzzzzzzzzzf)",
}
# Vollbild-Overlays mit Stil im Programmtext (style.cssText) - Anzahl pro Teil; neu = rot, bis eingetragen
OVERLAYS_INLINE = {
    "510_web_kopf_alarm.py": "Einstellungen aus der Simulation: Übernehmen / Verwerfen",
    "530_web_hauptseite.py": "Hardware prüfen: Schliessen",
    "573_app_schluessel.py": "App-Schlüssel einmal zeigen: Fertig",
    "584_info_rueckmeldung.py": "Rückmeldung: Abbrechen, daneben antippen, Esc",
    "639zzk_pin_ueberall.py": "PIN: ✕",
}


# ---------------------------------------------------------------------------------------------------- Quelltext: Overlays
REGEL = re.compile(r"([^{}<>;\"']{1,160})\{([^{}]*)\}")


def _vollbild(body):
    b = body.replace(" ", "")
    if "position:fixed" not in b or "pointer-events:none" in b:
        return False
    if "inset:0" in b:
        return True
    if ("width:100%" in b or "width:100vw" in b) and ("height:100%" in b or "height:100vh" in b or "height:100dvh" in b):
        return True
    return all(k + ":0" in b for k in ("top", "bottom", "left", "right"))


def overlays_im_quelltext():
    """{Selektor: {Teile}} für CSS-Regeln und {Teil: Anzahl} für style.cssText, die ein Vollbild-Overlay machen"""
    css, inline = {}, {}
    for f in sorted(glob.glob(os.path.join(REPO, "quelle", "*.py"))):
        t = open(f, encoding="utf-8").read()
        teil = os.path.basename(f)
        for m in REGEL.finditer(t):
            if not _vollbild(m.group(2)):
                continue
            for s in m.group(1).strip().split("}")[-1].split(","):
                k = re.findall(r"[#.][A-Za-z_][\w-]*", s)
                if k:
                    css.setdefault(k[-1], set()).add(teil)
        for m in re.finditer(r"(?:cssText\s*=\s*|E\(\"div\",\s*)\"([^\"]*position:\s*fixed[^\"]*)\"", t):
            if _vollbild(m.group(1)):
                inline[teil] = inline.get(teil, 0) + 1
    return css, inline


def quelltext_pruefen(fehler):
    css, inline = overlays_im_quelltext()
    for sel, teile in sorted(css.items()):
        if sel not in OVERLAYS:
            fehler.append("neues Vollbild-Overlay %s (%s): sichtbaren × / ‹ Zurück einbauen und in OVERLAYS eintragen"
                          % (sel, ", ".join(sorted(teile))))
    for teil, n in sorted(inline.items()):
        if teil not in OVERLAYS_INLINE:
            fehler.append("neues Vollbild-Overlay mit style.cssText in %s: × / ‹ Zurück einbauen und in OVERLAYS_INLINE eintragen" % teil)
    print("Quelltext: %d Vollbild-Overlays (CSS), %d Teile mit style.cssText - alle eingetragen%s"
          % (len(css), len(inline), "" if not fehler else " (ausser den gemeldeten)"), flush=True)


# ---------------------------------------------------------------------------------------------------- MoveEye starten
def starten(datei, port, tmp):
    """MoveEye ohne Fenster in einem frischen Datenordner (wie web_rauchtest.py), mit Gast-Zugang; gibt (Prozess, Basis)"""
    cfg = os.path.join(tmp, "mw")
    os.makedirs(cfg)
    st = {"source": "sim:0", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False,
          "sim_autostart_v2": False, "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False,
          "setup_done": True, "https_extra": False, "guest_token": GAST, "guest_until": 0.0, "guest_on": True}
    with open(os.path.join(cfg, "motionwatch_settings.json"), "w") as f:
        json.dump({"cfg": st}, f)
    logf = open(os.path.join(tmp, "motionwatch.log"), "w")
    p = subprocess.Popen([sys.executable, os.path.abspath(datei), "--headless", "--port", str(port), "--bind", "127.0.0.1",
                          "--config", cfg, "--web-password", PASSWORT], stdout=logf, stderr=subprocess.STDOUT, cwd=tmp)
    base = "http://127.0.0.1:%d" % port
    for _i in range(240):
        if p.poll() is not None:
            sys.exit("MoveEye hat sich beendet:\n" + open(os.path.join(tmp, "motionwatch.log"), errors="replace").read()[-3000:])
        if wr.holen(base + "/manifest.webmanifest", timeout=2)[0] == 200:
            return p, base
        time.sleep(1)
    p.kill()
    sys.exit("Webseite nicht erreichbar")


def freier_port(wunsch):
    import socket
    with socket.socket() as sk:
        try:
            sk.bind(("127.0.0.1", wunsch))
            return wunsch
        except OSError:
            sk.bind(("127.0.0.1", 0))
            return sk.getsockname()[1]


def auth():
    return "Basic " + base64.b64encode(("admin:" + PASSWORT).encode()).decode()


class _KeinUmleiten(urllib.request.HTTPRedirectHandler):
    def redirect_request(self, *a, **k):
        return None


OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}), _KeinUmleiten)


def als_seite(url, timeout=20):
    """GET wie ein Browser, der die Adresse als SEITE öffnet: (Status, Content-Type, Content-Disposition, Anfang des Inhalts)"""
    req = urllib.request.Request(url, headers={"Authorization": auth(), "Sec-Fetch-Dest": "document", "Sec-Fetch-Mode": "navigate",
                                               "Accept": "text/html,application/xhtml+xml,*/*;q=0.8"})
    try:
        r = OPENER.open(req, timeout=timeout)
    except urllib.error.HTTPError as e:
        r = e
    except Exception as e:
        return -1, "", "", e.__class__.__name__
    try:
        body = r.read(400000).decode("utf-8", "replace")
    except Exception:
        body = ""
    hd = r.headers
    st = getattr(r, "status", None) or getattr(r, "code", 0)
    try:
        r.close()
    except Exception:
        pass
    return st, hd.get("Content-Type", ""), hd.get("Content-Disposition", ""), body


def post_json(base, pfad, d):
    req = urllib.request.Request(base + pfad, data=json.dumps(d).encode(), method="POST",
                                 headers={"Authorization": auth(), "Content-Type": "application/json"})
    try:
        with OPENER.open(req, timeout=30) as r:
            return json.loads(r.read() or b"{}")
    except urllib.error.HTTPError as e:
        return {"ok": False, "code": e.code}


def hochladen(base, name, data):
    """eine Datei in den Rucksack («Für alle»), gibt die id"""
    j = post_json(base, "/api/tausch", {"action": "start", "name": name, "size": len(data), "area": "all", "folder": "", "lastmod": 1,
                                         "lang": "de"})
    if not j.get("id"):
        return ""
    off = 0
    while off < len(data):
        req = urllib.request.Request("%s/api/tausch/chunk?id=%s&off=%d" % (base, j["id"], off), data=data[off:off + j["chunk"]],
                                     method="POST", headers={"Authorization": auth(), "Content-Type": "application/octet-stream"})
        with OPENER.open(req, timeout=30) as r:
            off = json.loads(r.read())["have"]
    f = post_json(base, "/api/tausch", {"action": "finish", "id": j["id"], "lang": "de"})
    return (f.get("file") or {}).get("id", "")


# ---------------------------------------------------------------------------------------------------- Teil 1: jede Adresse
MARKEN = ('id="fv-back"', "window.__mwExit", '<nav class="nav">')


def zeigbar(ct):
    """kann der Browser das selbst als Seite zeigen? (sonst lädt er es herunter und die Seite bleibt)"""
    ct = (ct or "").split(";")[0].strip().lower()
    return (ct.startswith(("image/", "video/", "audio/", "text/")) or ct in ("application/pdf", "multipart/x-mixed-replace")
            or ct.endswith(("json", "javascript", "xml")))


def ausnahme(rule):
    if rule in AUSNAHMEN:
        return AUSNAHMEN[rule]
    for a, why in AUSNAHMEN.items():
        if a.endswith("/") and len(a) > 1 and rule.startswith(a) and "<" not in a:
            return why
    return ""


def adressen_pruefen(base, rs, extra, fehler, warn, zeigen):
    """jede GET-Adresse als Seite: Download, Umleitung, Anmelden oder HTML; HTML ohne bekannte Marke -> Browser-Teil"""
    liste = sorted({(r["rule"], wr.beispiel(r["rule"])) for r in rs if "GET" in r["methods"]} | set(extra))
    browser, alle, arten, weg = [], [], {}, set()

    def eine(x):
        rule, pfad = x
        if ausnahme(rule):
            return rule, pfad, None
        langsam = any(k in rule for k in wr.LANGSAM)
        return rule, pfad, als_seite(base + pfad, 10 if langsam else 25)

    with ThreadPoolExecutor(6) as ex:
        erg = list(ex.map(eine, liste))
    for rule, pfad, res in erg:
        if res is None:
            continue
        st, ct, cd, body = res
        art = ""
        if st == -1:
            warn.append("keine Antwort: %s (%s)" % (pfad, body))
            continue
        if cd.lower().startswith("attachment") or not zeigbar(ct):
            art = "download"                                         # the browser saves it, the page stays
            weg.add(pfad)
        elif st == 202:
            art = "202 (wird erstellt)"                              # e.g. /build/v6beta.zip, /sim/*.zip: later a download
            weg.add(pfad)
        elif 300 <= st < 400 or st in (204, 304, 401):
            art = "umleitung/anmelden"
        elif "text/html" in ct:
            if 'id="fv-back"' in body:
                art = "ansicht"
            elif any(m in body for m in MARKEN):
                art = "seite (Marke)"
                if st == 200 and "<" not in rule or rule.startswith("/g/<token>"):
                    alle.append(pfad)
            else:
                art = "seite (Browser)"
                browser.append(pfad)
        else:
            fehler.append("OHNE WEG ZURÜCK als Seite: %s -> %s %s (Datei nackt im Browser; Ansicht fehlt - Teil 341)" % (pfad, st, ct))
            art = "NACKT"
        arten[art] = arten.get(art, 0) + 1
        if zeigen:
            print("  %-52s %4s %-30s %s" % (pfad[:52], st, ct[:30], art), flush=True)
    print("Adressen als Seite: " + ", ".join("%s %d" % kv for kv in sorted(arten.items())), flush=True)
    return browser, alle, weg


# ---------------------------------------------------------------------------------------------------- Teil 2: im Browser
# zählt ein Knopf als Weg zurück? 0 = nein, 1 = durch seinen Text, 2 = durch Titel / aria-label (Symbol-Knopf).
# Nicht: Blättern («‹ previous day» im Tagebuch, «◀» mit aria-label «previous» in der Zeitleiste), Steuerkreuz (data-d /
# data-dir: «◀» schwenkt die Kamera auf /servo - Teil 578 nennt es «Back») und reine Pfeile mit fremder Beschriftung.
ZAEHLT_JS = r"""
  const WORT = /zur(ü|u)ck|\bback\b|\bclose\b|schlie(ss|ß)en|retour|fermer|indietro|chiudi|enavos|serrar/i;
  const PFEIL = /^[\s‹«←⟵❮◀]+$/, NICHT = /previous|\bnext\b|vorherig|vorig|nächst|précédent|suivant|precedent|successiv|früher|earlier|\bleft\b|links|gauche|sinistra/i;
  function zaehlt(e, R) {
    const txt = (e.innerText || e.value || e.textContent || "").trim().slice(0, 40);
    const lab = ((e.getAttribute("aria-label") || "") + " " + (e.getAttribute("title") || "")).trim();
    if (e.dataset && (e.dataset.d || e.dataset.dir)) return 0;
    if (e.hasAttribute && e.hasAttribute("data-kein-zurueck")) return 0;   // ✕ that hides a card, no way back (e.g. «Tipps & Tricks» 516)
    if (NICHT.test(txt + " " + lab) && !WORT.test(txt)) return 0;
    if (PFEIL.test(txt)) return !lab ? 1 : WORT.test(lab) ? 2 : 0;
    if (R.test(txt)) return 1;
    if (txt.length <= 3 && R.test(lab)) return 2;
    return 0;
  }
"""

FINDE_JS = r"""([re, wurzel]) => {
  const R = new RegExp(re, "i"), out = [];
  /*ZAEHLT*/
  const root = wurzel ? document.querySelector(wurzel) : document;
  if (!root) return out;
  const sel = "a[href],button,[role=button],[onclick],[data-mw-exit],input[type=button],input[type=submit]";
  for (const e of root.querySelectorAll(sel)) {
    const r = e.getBoundingClientRect();
    if (r.width < 8 || r.height < 8 || r.bottom <= 0 || r.right <= 0 || r.top >= innerHeight || r.left >= innerWidth) continue;
    const cs = getComputedStyle(e);
    if (cs.visibility === "hidden" || +cs.opacity < 0.2) continue;
    const x = Math.min(innerWidth - 1, Math.max(0, r.left + r.width / 2)), y = Math.min(innerHeight - 1, Math.max(0, r.top + r.height / 2));
    const hit = document.elementFromPoint(x, y);
    if (!hit || !(hit === e || e.contains(hit) || hit.contains(e))) continue;
    const txt = (e.innerText || e.value || "").trim().slice(0, 40), lab = (e.getAttribute("aria-label") || "") + " " + (e.getAttribute("title") || "");
    const eigen = e.id === "mw-exit" || e.id === "mw-back" || e.id === "fv-back" || e.hasAttribute("data-mw-exit");
    const z = eigen ? 1 : zaehlt(e, R), ok = z > 0;
    const rang = eigen ? 0 : z === 1 ? 1 : 3;
    if (ok) out.push({t: (txt + " " + lab).trim().slice(0, 60), id: e.id || "", x: x, y: y, href: e.getAttribute("href") || "", rang: rang});
  }
  const nav = document.querySelector("nav.nav");
  if (!wurzel && nav) {
    const a = nav.querySelector('a[href="/"]'), r = a && a.getBoundingClientRect();
    if (r && r.width > 0 && r.height > 0 && r.top < innerHeight && r.bottom > 0 && getComputedStyle(nav).visibility !== "hidden")
      out.push({t: "Reiter: " + (a.innerText || "").trim().replace(/\s+/g, " "), id: "nav", x: r.left + r.width / 2, y: r.top + r.height / 2, href: "/", nav: true, rang: 2});
  }
  return out.sort((a, b) => a.rang - b.rang);
}"""

OV_JS = r"""([re, ohne]) => {
  const out = [], W = innerWidth, H = innerHeight;
  /*ZAEHLT*/
  for (const e of [...document.body.querySelectorAll("*")]) {
    const cs = getComputedStyle(e);
    if (cs.position !== "fixed" || cs.pointerEvents === "none") continue;
    if (e.parentElement && e.parentElement.closest("[data-schl-ov]")) continue;
    const key = [e.id ? "#" + e.id : ""].concat([...e.classList].map(c => "." + c)).filter(Boolean);
    if (key.some(k => ohne.indexOf(k) >= 0)) continue;
    const saved = e.getAttribute("style"), hid = e.hidden;
    e.hidden = false; if (getComputedStyle(e).display === "none") e.style.setProperty("display", "flex", "important");
    e.style.setProperty("visibility", "visible", "important"); e.style.setProperty("opacity", "1", "important");
    const r = e.getBoundingClientRect();
    const area = Math.max(0, Math.min(r.right, W) - Math.max(r.left, 0)) * Math.max(0, Math.min(r.bottom, H) - Math.max(r.top, 0));
    if (area / (W * H) >= 0.5 && e.children.length) {
      e.setAttribute("data-schl-ov", "1"); e.style.setProperty("z-index", "2147483646", "important");
      const R = new RegExp(re, "i"); let ok = false;
      for (const b of e.querySelectorAll("a[href],button,[role=button],[onclick],[data-mw-exit]")) {
        if (b.hasAttribute("data-mw-exit") || zaehlt(b, R)) { ok = true; break; }
      }
      if (!ok && e.hasAttribute("onclick") && /close|Big\(false\)|hidden\s*=\s*true|remove\(\)/i.test(e.getAttribute("onclick"))) ok = "tap";
      out.push({key: key.join(" ") || e.tagName, ok: ok === true, tap: ok === "tap", txt: (e.innerText || "").trim().slice(0, 50).replace(/\s+/g, " ")});
      e.removeAttribute("data-schl-ov");
    }
    e.hidden = hid; if (saved === null) e.removeAttribute("style"); else e.setAttribute("style", saved);
  }
  return out;
}"""
FINDE_JS = FINDE_JS.replace("/*ZAEHLT*/", ZAEHLT_JS, 1)
OV_JS = OV_JS.replace("/*ZAEHLT*/", ZAEHLT_JS, 1)


HALTER = {}
DOWNLOADS = []                     # Adressen, die im Browser als Download begannen (Halter-Seite, siehe neuer_reiter)
DOWNLOAD_ERST_IM_BROWSER = "Download erst im Browser"


def neuer_reiter(ctx, url, warten=900):
    """eine Adresse in einem NEUEN Reiter ohne Geschichte (history.length 1 = wie der Vollbild-Browser ohne Zurück):
    window.open(…, "noopener") aus einer Halter-Seite - ein goto() in einem neuen Playwright-Reiter hätte about:blank dahinter"""
    h = HALTER.get(id(ctx))
    if h is None or h.is_closed():
        h = HALTER[id(ctx)] = ctx.new_page()
        # Chromium meldet einen Download, der in einem window.open-Reiter beginnt, an der ÖFFNENDEN Seite (Halter); der neue
        # Reiter bleibt leer (Adresse "") und kommt nie zu «domcontentloaded» - ohne das hier: 30 s Zeitüberschreitung
        h.on("download", lambda d: DOWNLOADS.append(d.url))
        h.goto(url.split("/", 3)[0] + "//" + url.split("/", 3)[2] + "/manifest.webmanifest?_roh=1")
    # a tab of an earlier address that came too late (e.g. /sim/simulator3d.zip after its 30 s, a download that closes itself)
    # would otherwise be taken by expect_page as THIS address - and be gone at the click (CI red 11.12.2026 on /info)
    for alt in ctx.pages:
        if alt is not h and not alt.is_closed():
            try:
                alt.close()
            except Exception:
                pass
    pg = None
    del DOWNLOADS[:]
    try:
        with ctx.expect_page(timeout=30000) as pi:
            h.evaluate("u => { window.open(u, '_blank', 'noopener'); }", url)
        pg = pi.value
        # Seite geladen ODER Download begonnen (z. B. /sim/simulator3d.zip: beim Durchgang der Adressen noch die Warteseite
        # «Der Pi bereitet den Download vor», jetzt fertig = Download); beides höchstens 30 s
        ende = time.time() + 30
        while True:
            if url in DOWNLOADS:
                pg.close()
                return ctx.new_page(), DOWNLOAD_ERST_IM_BROWSER
            try:
                pg.wait_for_load_state("domcontentloaded", timeout=500)
                break
            except Exception:
                if time.time() > ende:
                    raise
    except Exception as e:
        if pg is not None and not pg.is_closed():           # the tab that did not load must not stay open behind the next one
            try:
                pg.close()
            except Exception:
                pass
        return ctx.new_page(), "Fehler beim Öffnen: " + str(e).splitlines()[0][:120]
    pg.wait_for_timeout(warten)
    return pg, ""


def weg_klicken(pg, w):
    """den Weg zurück antippen: die Seite muss weggehen (ohne Geschichte: Startseite der Gruppe) oder den Hinweis zeigen"""
    vorher = pg.url
    try:
        pg.mouse.click(w["x"], w["y"])
    except Exception as e:
        # ohne Geschichte schliesst der Weg zurück den Reiter (window.close, z. B. «✕ Close» auf /info): unter Last ist der Reiter
        # zu, bevor Playwright den Klick bestätigt hat -> «Target page … has been closed». Das ist der Erfolg, kein Fehler
        # (CI rot 11.12.2026); nur wenn der Reiter noch offen ist, ging das Antippen wirklich nicht
        if pg.is_closed():
            return ""
        return "Antippen ging nicht: " + str(e).splitlines()[0][:100]
    for _i in range(30):
        try:
            pg.wait_for_timeout(100)
            if pg.is_closed() or pg.url != vorher:
                return ""
            if pg.evaluate("() => { const t = document.getElementById('mw-exit-t'); return !!(t && !t.hidden) || "
                           "[...document.querySelectorAll('#fv-bd .mut')].some(x => /Tab|onglet|scheda/.test(x.textContent)); }"):
                return ""                                            # no place to go (guest start page): the hint shows
        except Exception:
            return ""                                                # navigating: the page is gone
    return "nichts passiert (Adresse blieb %s)" % vorher


def browser_pruefen(base, seiten, proben, fehler, warn, zeigen):
    """jede Seite: sichtbarer Weg zurück, der geht; jedes versteckte Vollbild-Overlay: × / Zurück darin"""
    from playwright.sync_api import sync_playwright
    n_ov = 0
    with sync_playwright() as pw:
        br = pw.chromium.launch()
        ctx = br.new_context(viewport=HANDY, is_mobile=True, has_touch=True, accept_downloads=True,
                             http_credentials={"username": "admin", "password": PASSWORT})
        for pfad in seiten + [p for p in proben if p not in seiten]:
            pg, err = neuer_reiter(ctx, base + pfad, 1200 if pfad in seiten else 600)
            if err == DOWNLOAD_ERST_IM_BROWSER:
                # beim Durchgang der Adressen war es noch HTML (Warteseite), jetzt ein Download: nur gültig, wenn der Server die
                # Adresse jetzt wirklich als Download (attachment) liefert - sonst ist es ein Fehler, keine Ausrede
                st, ct, cd, _b = als_seite(base + pfad, 30)
                if not (cd.lower().startswith("attachment") or not zeigbar(ct)):
                    fehler.append("%s: der Browser lädt herunter, der Server liefert aber keinen Download (%s %s %s)" % (pfad, st, ct, cd))
                elif zeigen:
                    print("  %-52s download (erst im Browser fertig: %s)" % (pfad[:52], cd[:60]), flush=True)
                pg.close()
                continue
            if err:
                if "Download is starting" not in err:
                    warn.append("%s: %s" % (pfad, err))
                pg.close()
                continue
            try:
                # the page builds its head after the load (a slow computer: seconds) - wait for the way back instead of reading
                # once after a fixed time (CI / under load: «KEIN sichtbarer × … /settings» although it comes a moment later)
                wege = pg.evaluate(FINDE_JS, [ZURUECK_RE, ""])
                for _i in range(40):
                    if wege or pfad.split("?")[0] == "/":
                        break
                    pg.wait_for_timeout(250)
                    wege = pg.evaluate(FINDE_JS, [ZURUECK_RE, ""])
            except Exception as e:
                warn.append("%s: %s" % (pfad, str(e).splitlines()[0][:100]))
                pg.close()
                continue
            if pfad.split("?")[0] == "/":
                wege = [{"t": "Startseite", "nav": True}]
            if not wege:
                fehler.append("KEIN sichtbarer × / ‹ Zurück: %s (Handy 390 × 844, ohne Browser-Zurück)" % pfad)
            else:
                w = wege[0]
                if not w.get("nav") and pfad.split("?")[0] != "/":
                    msg = weg_klicken(pg, w)
                    if msg:
                        fehler.append("«%s» auf %s geht nicht: %s" % (w["t"], pfad, msg))
            if zeigen:
                print("  %-50s %s" % (pfad[:50], (wege[0]["t"] if wege else "—")[:60]), flush=True)
            if pfad in seiten:
                pg.close()
                pg, err = neuer_reiter(ctx, base + pfad, 600)
                try:
                    for o in pg.evaluate(OV_JS, [DIALOG_RE, list(OVERLAY_OHNE)]):
                        n_ov += 1
                        if not o["ok"]:
                            if o["tap"]:
                                fehler.append("Overlay %s auf %s schliesst nur durch Antippen - sichtbaren × einbauen" % (o["key"], pfad))
                            else:
                                fehler.append("Overlay %s auf %s ohne × / Zurück («%s»)" % (o["key"], pfad, o["txt"]))
                except Exception as e:
                    warn.append("Overlays %s: %s" % (pfad, str(e).splitlines()[0][:100]))
            pg.close()
        n_ans = ansichten_pruefen(ctx, base, fehler, warn, zeigen)
        ctx.close()
        br.close()
    print("Browser: %d Seiten, %d versteckte Vollbild-Overlays geprüft, %d Ansichten geöffnet und geschlossen"
          % (len(seiten) + len(proben), n_ov, n_ans), flush=True)


# ---------------------------------------------------------------------------------------------------- Teil 3: Ansichten
def zu(pg, sel, timeout=4000):
    pg.wait_for_selector(sel, state="detached", timeout=timeout)


def ansichten_pruefen(ctx, base, fehler, warn, zeigen):
    """Ansichten, die erst ein Antippen öffnet: öffnen, sichtbarer × / Zurück, schliessen - die Seite bleibt"""
    n = 0

    def schritt(name, fn):
        nonlocal n
        try:
            fn()
            n += 1
            if zeigen:
                print("  Ansicht %-40s ok" % name, flush=True)
        except Exception as e:
            fehler.append("Ansicht %s: %s" % (name, str(e).splitlines()[0][:200]))

    def x_in(pg, wurzel):
        w = pg.evaluate(FINDE_JS, [ZURUECK_RE, wurzel])
        if not w:
            raise AssertionError("kein sichtbarer × / Zurück in %s" % wurzel)
        return w[0]

    # Rucksack: SVG / Bild / Text / PDF antippen -> Ansicht mit ✕ -> zu, /tausch bleibt
    def rucksack():
        pg, err = neuer_reiter(ctx, base + "/tausch#dateien", 1500)   # the files are a sub page of the backpack (639zzzzc)
        t_all = pg.locator("#tz-t-all")                            # the test files are in «Für alle» (the page may remember «Meine»)
        if t_all.count() and t_all.first.is_visible() and "on" not in (t_all.first.get_attribute("class") or "").split():
            t_all.first.click()                                    # (hidden tabs / already «Für alle»: nothing to click)
        pg.wait_for_selector(".tz-it", state="visible", timeout=15000)
        for name in ("schliessen.svg", "schliessen.png", "schliessen.txt", "schliessen.pdf"):
            el = pg.locator(".tz-it:has-text('%s') .th" % name).first
            el.wait_for(state="visible", timeout=8000)
            el.click()
            pg.wait_for_selector(".tz-lb", state="visible", timeout=8000)
            w = x_in(pg, ".tz-lb")
            pg.mouse.click(w["x"], w["y"])
            pg.wait_for_selector(".tz-lb", state="detached", timeout=4000)
            if "/tausch" not in pg.url:
                raise AssertionError("nach ✕ nicht mehr im Rucksack: " + pg.url)
            if pg.evaluate("() => !!window.__svgSkript"):
                raise AssertionError("Skript aus der SVG lief")
        pg.close()
    schritt("Rucksack-Vorschau (SVG, Bild, Text, PDF)", rucksack)

    # dieselbe SVG direkt als Seite (wie «Öffnen» in einem Vollbild-Browser): Ansicht ‹ Zurück · Name · ⬇, SVG nur als <img>
    def svg_direkt():
        fid = FIDS.get("schliessen.svg")
        if not fid:
            raise AssertionError("SVG nicht hochgeladen")
        for pfad in ("/build/qr.svg", "/app-icon/anim.svg", "/api/qr"):
            pg, err = neuer_reiter(ctx, base + pfad, 600)
            if not pg.query_selector("#fv-back") or not pg.query_selector("#fv-bd img"):
                raise AssertionError("%s: keine Ansicht mit ‹ Zurück und <img>" % pfad)
            if pg.query_selector("#fv-dl[hidden]") or not pg.get_attribute("#fv-dl", "download"):
                raise AssertionError("%s: ⬇ fehlt" % pfad)
            msg = weg_klicken(pg, x_in(pg, "#fv-bar"))
            if msg:
                raise AssertionError("%s: ‹ Zurück %s" % (pfad, msg))
            for _i in range(50):                                   # wait for the navigation (the main page «/» takes a moment)
                if pg.is_closed() or pg.url != base + pfad:
                    break
                pg.wait_for_timeout(100)
            if pg.url.rstrip("/") != base.rstrip("/") and "/build" not in pg.url:
                raise AssertionError("%s: ohne Geschichte nicht zur Startseite der Gruppe, sondern %s" % (pfad, pg.url))
            pg.close()
        # mit Geschichte: zurück zur aufrufenden Seite
        pg, err = neuer_reiter(ctx, base + "/tausch", 800)
        pg.evaluate("() => { location.href = '/build/qr.svg'; }")
        pg.wait_for_selector("#fv-back", timeout=8000)
        pg.click("#fv-back")
        pg.wait_for_url(re.compile(r"/tausch/?$"), timeout=6000)
        pg.close()
    schritt("Datei direkt als Seite (SVG, mit / ohne Geschichte)", svg_direkt)

    # Text / JSON / Fehler / Bildstrom / Gast
    def andere():
        for pfad, sel in (("/manifest.webmanifest", "#fv-bd pre"), ("/api/state", "#fv-bd pre"), ("/gibt-es-nicht", "#mw-exit"),
                          ("/api/claude/raw?id=000000", "#fv-back"), ("/rec/file/fehlt.jpg", "#mw-exit, #fv-back"),
                          ("/g/%s/gibt-es-nicht" % GAST, "#mw-exit, #fv-back")):
            pg, err = neuer_reiter(ctx, base + pfad, 900)
            if not pg.query_selector(sel):
                raise AssertionError("%s: %s fehlt" % (pfad, sel))
            x_in(pg, "")
            pg.close()
    schritt("Text, JSON, Fehlerseiten", andere)

    # Simulator: QR-Code gross -> ✕
    def qr_gross():
        pg, err = neuer_reiter(ctx, base + "/sim", 1200)
        pg.evaluate("() => gameBig(true)")
        w = x_in(pg, "#g-bigov")
        pg.mouse.click(w["x"], w["y"])
        pg.wait_for_function("() => document.getElementById('g-bigov').hidden", timeout=3000)
        pg.close()
    schritt("Simulator: QR-Code gross", qr_gross)
    return n


FIDS = {}
SVG = (b'<svg xmlns="http://www.w3.org/2000/svg" width="120" height="80"><rect width="120" height="80" fill="#3b8cff"/>'
       b'<script>window.top.__svgSkript=1</script><text x="10" y="45" fill="#fff">MoveEye</text></svg>')
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")
PDF = (b"%PDF-1.4\n1 0 obj<</Type/Catalog/Pages 2 0 R>>endobj 2 0 obj<</Type/Pages/Kids[3 0 R]/Count 1>>endobj "
       b"3 0 obj<</Type/Page/Parent 2 0 R/MediaBox[0 0 200 200]>>endobj\ntrailer<</Root 1 0 R>>\n%%EOF\n")


def main():
    ap = argparse.ArgumentParser(description="Schliessen-Knopf überall (Vollbild-Browser ohne Zurück)")
    ap.add_argument("--datei", default="")
    ap.add_argument("--port", type=int, default=5121)
    ap.add_argument("--zeigen", action="store_true", help="jede Adresse / Seite ausgeben")
    ap.add_argument("--ohne-browser", action="store_true", help="nur Quelltext und Adressen (ohne Playwright)")
    a = ap.parse_args()
    fehler, warn = [], []
    quelltext_pruefen(fehler)
    datei = a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                              key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]
    rs = wr.routen(datei)
    print("%d Adressen in %s" % (len(rs), os.path.basename(datei)), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_schliessen_")
    p, base = starten(datei, freier_port(a.port), tmp)
    try:
        for name, data in (("schliessen.svg", SVG), ("schliessen.png", PNG), ("schliessen.txt", "Zeile 1\nZeile 2\n".encode()),
                           ("schliessen.pdf", PDF)):
            FIDS[name] = hochladen(base, name, data)
        if not all(FIDS.values()):
            warn.append("Rucksack: nicht alles hochgeladen %s" % FIDS)
        g = "/g/" + GAST
        extra = [("/g/<token>" + x, g + x) for x in ("", "/tausch", "/lupe", "/touren", "/untersuchen", "/tausch/pack")]
        extra += [("/tausch/thumb/<fid>.jpg", "/tausch/thumb/%s.jpg" % FIDS.get("schliessen.png", "x")),
                  ("/tausch/prev/<fid>.jpg", "/tausch/prev/%s.jpg" % FIDS.get("schliessen.svg", "x")),
                  ("/tausch/dl/<fid>", "/tausch/dl/%s" % FIDS.get("schliessen.svg", "x"))]
        seiten, alle, weg = adressen_pruefen(base, rs, extra, fehler, warn, a.zeigen)
        proben = ["/", "/tausch", "/recordings", "/more", "/nacht", "/sim", "/manifest.webmanifest", "/build/qr.svg", "/api/state",
                  "/gibt-es-nicht", "/api/frame.jpg", g + "/lupe", g + "/untersuchen", "/servo", "/qr/print", "/timeline"]
        if not a.ohne_browser:                                   # downloads / 202 (being built): the browser saves them, no page
            seiten = [x for x in seiten + [x for x in alle if x not in seiten] if x not in weg]
            browser_pruefen(base, seiten, [x for x in proben if x not in weg], fehler, warn, a.zeigen)
        if p.poll() is not None:
            fehler.append("MoveEye ist während des Tests abgestürzt")
    finally:
        p.terminate()
        try:
            p.wait(15)
        except subprocess.TimeoutExpired:
            p.kill()
        shutil.rmtree(tmp, ignore_errors=True)
    for w in warn:
        print("WARNUNG: " + w)
    for x in fehler:
        print("FEHLER: " + x)
    print("Schliessen-Test " + ("OK" if not fehler else "FEHLGESCHLAGEN (%d)" % len(fehler)))
    return 1 if fehler else 0


if __name__ == "__main__":
    sys.exit(main())
