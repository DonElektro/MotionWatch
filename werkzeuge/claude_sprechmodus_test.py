#!/usr/bin/env python3
"""Test «Chatten mit Claude»: Untertitel aus / Sprechmodus / Mikrofon am Gerät (4.80.0, Besitzer 12.12.2026; Teile
639zzzzk_claude_zz_gesicht, 639zzzzk_claude_zzzzzz_roboter, 639zzzzk_claude_sprache, 639zzzzk_claude_chat, 639zzzzk_claude_zzzzzzzz_boxmikro)
– Ersatz-Cloud (claude_zeigen_test.py), Ersatz-Spracherkennung, nachgestelltes pactl / parec / arecord / bluetoothctl, nie echtes Internet.

  A) über HTTP:
     - Sprechmodus: Frage im Gesicht-Modus -> Claude bekommt «speaking mode … no «Ampel»»; vorgelesen (/api/claude/say) ohne Emojis und
       ohne die Zeile «Ampel: …» samt Rest; im Chat bleibt der volle Text. Ohne Gesicht / 🎙: kein Sprechmodus im Systemtext.
     - Mikrofon am Gerät: Box mit Freisprechen -> Profil auf headset-head-unit-msbc nur während der Aufnahme, danach zurück auf a2dp-sink,
       Text aus der Aufnahme; Box ohne Freisprechen und kein USB-Mikrofon -> klare Meldung, Profil unverändert; mit USB-Mikrofon -> Rückfall
       USB (Hinweis HFP), Text; Gast gesperrt.
  B) Browser (Gesicht-Modus): Untertitel aus -> Kopf füllt die Fläche (Handy hoch / quer / PC); mit Bildern halb-halb (hoch: Kopf oben,
     Bild unten; quer / PC: links / rechts); Untertitel an -> wie bisher (Kopf klein); Untertitel ohne Ampel / Emojis; 🎙 mit «🔊 MoveEye-
     Lautsprecher» -> Aufnahme am Gerät -> Frage an Claude; ohne https -> Hinweis mit Link auf die sichere Seite. Keine JS-Fehler.
     Bildschirmfotos (JPG) mit --bilder.

  python3 werkzeuge/claude_sprechmodus_test.py [--datei X.py] [--bilder ORDNER] [--ohne-browser]
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402
import claude_zeigen_test as Z  # noqa: E402  (Rucksack, Bilder, Ersatz-Cloud mit «XGAL»)

FEHLER = K.FEHLER
ok = K.ok
MAC = "00:11:22:33:44:55"
ANTWORT = "✅ Fertig, der Akku ist voll 🔋.\n\nDas Zelt steht → am See.\n\n**Ampel: 🟡**\n- Annahme: das Ladegerät ist dran"
Z.T.SCRIPT.update({"XAMPEL": [[("text", ANTWORT)]]})

FAKE_PACTL = r'''
import json, os, sys
D = os.environ["FAKE_BOX_DIR"]; sf = os.path.join(D, "box.json")
st = json.load(open(sf)) if os.path.exists(sf) else {"hfp": True, "active": "a2dp-sink"}
open(os.path.join(D, "pactl.log"), "a").write(" ".join(sys.argv[1:]) + "\n")
a = sys.argv[1:]
key = "%s"
if a[:2] == ["list", "cards"]:
    print("Card #45\n\tName: bluez_card.%%s\n\tDriver: module-bluez5-device.c\n\tProperties:\n\t\tdevice.description = \"Testbox\"\n\tProfiles:" %% key)
    print("\t\toff: Off (sinks: 0, sources: 0, priority: 0, available: yes)")
    print("\t\ta2dp-sink: High Fidelity Playback (A2DP Sink, codec SBC) (sinks: 1, sources: 0, priority: 18, available: yes)")
    if st["hfp"]:
        print("\t\theadset-head-unit: Headset Head Unit (HSP/HFP, codec CVSD) (sinks: 1, sources: 1, priority: 1, available: yes)")
        print("\t\theadset-head-unit-msbc: Headset Head Unit (HSP/HFP, codec mSBC) (sinks: 1, sources: 1, priority: 2, available: yes)")
    print("\tActive Profile: %%s\n\tPorts:\n\t\theadset-output: Headset (type: Headset, priority: 0, available)" %% st["active"])
elif a[:3] == ["list", "short", "sources"]:
    print("50\tbluez_output.%%s.1.monitor\tPipeWire\ts16le 2ch 48000Hz\tSUSPENDED" %% key)
    if st["active"].startswith("headset"):
        print("51\tbluez_input.%%s.0\tPipeWire\ts16le 1ch 16000Hz\tSUSPENDED" %% key)
elif a[:3] == ["list", "short", "sinks"]:
    print("49\tbluez_output.%%s.1\tPipeWire\ts16le 2ch 48000Hz\tSUSPENDED" %% key)
elif a[:1] == ["set-card-profile"] and len(a) == 3:
    if a[2] not in ("off", "a2dp-sink") and not (st["hfp"] and a[2].startswith("headset")):
        sys.stderr.write("Failure: No such entity\n"); sys.exit(1)
    st["active"] = a[2]; json.dump(st, open(sf, "w"))
''' % MAC.replace(":", "_")
FAKE_SINE = r'''
import math, os, struct, sys, time
if "-l" in sys.argv[1:] or "-L" in sys.argv[1:]:
    sys.exit(0)
amp = float(os.environ.get("FAKE_SINE_AMP", "%s"))
open(os.path.join(os.environ["FAKE_BOX_DIR"], "%s.log"), "a").write(" ".join(sys.argv[1:]) + "\n")
blk = b"".join(struct.pack("<h", int(amp * 32767 * math.sin(2 * math.pi * 440 * k / 16000))) for k in range(1600))
try:
    while True:
        sys.stdout.buffer.write(blk); sys.stdout.buffer.flush(); time.sleep(0.1)
except (BrokenPipeError, KeyboardInterrupt):
    pass
'''
FAKE_BT = r'''
import sys
a = sys.argv[1:]
if a[:1] == ["info"]:
    print("Device %s (public)\n\tName: Testbox\n\tAlias: Testbox\n\tIcon: audio-card\n\tPaired: yes\n\tTrusted: yes\n\tConnected: yes\n\tUUID: Audio Sink\n\tUUID: Handsfree")
elif a[:1] == ["devices"]:
    print("Device %s Testbox")
''' % (MAC, MAC)


def fakes(tmp):
    b = os.path.join(tmp, "bin"); os.makedirs(b, exist_ok=True)
    for name, code in (("pactl", FAKE_PACTL), ("parec", FAKE_SINE % ("0.3", "parec")), ("arecord", FAKE_SINE % ("0.05", "arecord")),
                       ("bluetoothctl", FAKE_BT)):
        p = os.path.join(b, name)
        with open(p, "w") as f:
            f.write("#!%s\n%s" % (sys.executable, code))
        os.chmod(p, 0o755)
    os.environ["FAKE_BOX_DIR"] = tmp


def box(tmp, **kw):
    sf = os.path.join(tmp, "box.json")
    st = json.load(open(sf)) if os.path.exists(sf) else {"hfp": True, "active": "a2dp-sink"}
    st.update(kw); json.dump(st, open(sf, "w"))
    return st


def box_state(tmp):
    return json.load(open(os.path.join(tmp, "box.json")))


def plog(tmp):
    try:
        return open(os.path.join(tmp, "pactl.log")).read()
    except OSError:
        return ""


def system_of(req):
    s = req["body"].get("system")
    return s if isinstance(s, str) else json.dumps(s, ensure_ascii=False)


def spoken(api, cid, mi):
    out = []
    for n in range(40):
        c, r = api("/api/claude/say", {"cid": cid, "mi": mi, "n": n})
        if r.get("end"):
            break
        x = r.get("say") or r.get("plain")
        if not x:
            break
        out.append(x)
        if r.get("more") is False:
            break
    return out


def teil_a(api, cl, tmp):
    print("A) über HTTP", flush=True)
    # --- Sprechmodus ---
    n0 = len(cl.reqs)
    c, r = api("/api/claude/ask", {"q": "XAMPEL wie steht es?", "face": True})
    ok(c == 200 and r.get("ok"), "Frage im Gesicht-Modus angenommen (%s %s)" % (c, r.get("error")))
    cid = r.get("cid")
    conv = Z.wait_job(api, cid)
    sysm = " ".join(system_of(q) for q in cl.reqs[n0:] if q.get("method") != "GET")
    ok("speaking mode" in sysm and "Ampel" in sysm and "no emojis" in sysm, "Sprechmodus: Claude bekommt «kurz, keine Symbole, keine Ampel»")
    mi = max(k for k, m in enumerate(conv["msgs"]) if m["role"] == "assistant")
    ok("Ampel: 🟡" in conv["msgs"][mi]["text"] and "✅" in conv["msgs"][mi]["text"], "im Chat bleibt der volle Text (Ampel, Emojis)")
    sp = spoken(api, cid, mi)
    al = " ".join(sp)
    ok(sp and "Fertig, der Akku ist voll." in al and "Zelt steht am See." in al, "vorgelesen: der Inhalt (%s)" % sp)
    ok("Ampel" not in al and "Annahme" not in al and not re.search(r"[←-⇿☀-➿\U0001F300-\U0001FAFF]", al),
       "vorgelesen: keine Ampel-Zeile, nichts darunter, keine Emojis / Symbole (%s)" % sp)
    n1 = len(cl.reqs)
    c, r = api("/api/claude/ask", {"q": "XAMPEL im Textmodus", "cid": cid})
    Z.wait_job(api, cid)
    sys2 = " ".join(system_of(q) for q in cl.reqs[n1:] if q.get("method") != "GET")
    ok(c == 200 and sys2 and "speaking mode" not in sys2, "Textmodus (ohne Gesicht / 🎙): kein Sprechmodus im Systemtext")
    # --- Mikrofon am Gerät ---
    c, r = K.http_api(OP[0], BASE[0], "/api/claude/boxmic", {"action": "start"}, user="gast", pw="gast-pw-123")
    ok(c in (401, 403) and not r.get("ok"), "Mikrofon am Gerät: Gast gesperrt (%s)" % c)
    box(tmp, hfp=True, active="a2dp-sink")
    c, r = api("/api/claude/boxmic", {"action": "start"})
    ok(c == 200 and r.get("ok") and r.get("kind") == "box", "Box mit Freisprechen: Aufnahme mit dem Mikrofon der Box (%s)" % r)
    ok(box_state(tmp)["active"] == "headset-head-unit-msbc" and "set-card-profile bluez_card.%s headset-head-unit-msbc" % MAC.replace(":", "_") in plog(tmp),
       "während der Aufnahme: Profil Freisprechen (mSBC bevorzugt)")
    time.sleep(1.5)
    c, r = api("/api/claude/boxmic", {"action": "stop"})
    ok(c == 200 and "Sirene" in (r.get("text") or ""), "loslassen: Text aus der Aufnahme der Box (%s)" % r)
    ok(box_state(tmp)["active"] == "a2dp-sink", "danach zurück auf guten Klang (A2DP): %s" % box_state(tmp)["active"])
    box(tmp, hfp=False, active="a2dp-sink")
    before = plog(tmp).count("set-card-profile")
    c, r = api("/api/claude/boxmic", {"action": "start"})
    e = r.get("error") or ""
    ok(c == 409 and not r.get("ok") and "Freisprechen" in e and "USB" in e, "Box ohne Freisprechen, kein USB-Mikrofon: klare Meldung (%s)" % e)
    ok(plog(tmp).count("set-card-profile") == before and box_state(tmp)["active"] == "a2dp-sink", "dabei wird das Profil nicht angefasst")
    c, r = api("/api/text", {"key": "audio_in", "value": "default"})
    ok(c == 200, "USB-Mikrofon gewählt (%s %s)" % (c, r.get("error")))
    t0 = time.time()
    while time.time() - t0 < 15 and not os.path.exists(os.path.join(tmp, "arecord.log")):
        time.sleep(0.3)
    time.sleep(1.0)
    c, r = api("/api/claude/boxmic", {"action": "start"})
    ok(c == 200 and r.get("kind") == "usb" and "Freisprechen" in (r.get("note") or ""), "Rückfall USB-Mikrofon mit Hinweis auf HFP (%s)" % r)
    time.sleep(1.5)
    c, r = api("/api/claude/boxmic", {"action": "stop"})
    ok(c == 200 and "Sirene" in (r.get("text") or ""), "USB: Text aus der Aufnahme (%s)" % r)
    c, r = api("/api/claude/boxmic", {"action": "stop"})
    ok(c == 400 and not r.get("ok"), "stop ohne Aufnahme: Meldung statt Fehler (%s)" % r.get("error"))
    box(tmp, hfp=True, active="a2dp-sink")
    return cid


OP, BASE = [None], [None]
MASS = """() => { const r = s => { const e = document.querySelector(s); if (!e || e.hidden || !e.offsetParent) return null;
  const q = e.getBoundingClientRect(); return {x: q.left, y: q.top, w: q.width, h: q.height}; };
  const inb = document.querySelector('.cc-in');
  return {sw: document.documentElement.scrollWidth, cls: document.getElementById('cc-face').className, head: r('#mf-btn'), col: r('#mf-col'),
          face: r('#cc-face'), x: r('#mf-x'), grp: (() => { const c = document.getElementById('mf-col'); if (!c) return null; let a = 1e9, b = -1e9;
            [...c.children].forEach(e => { if (e.hidden) return; const q = e.getBoundingClientRect(); if (!q.width) return; a = Math.min(a, q.left); b = Math.max(b, q.right); });
            return {x: a, w: b - a}; })(), sub: r('#mf-sub'), subt: (document.getElementById('mf-sub') || {}).textContent || '',
          inTop: inb ? inb.getBoundingClientRect().top : innerHeight}; }"""


def teil_b(base, api, cl, tmp, cid_text, cid_gal, bilder):
    print("B) Browser", flush=True)
    from playwright.sync_api import sync_playwright
    os.makedirs(bilder, exist_ok=True)
    shot = lambda pg, n: pg.screenshot(path=os.path.join(bilder, n + ".jpg"), type="jpeg", quality=80)
    with sync_playwright() as pw:
        br = pw.chromium.launch(args=["--no-proxy-server"])
        # «voll» = /claude/voll (the chat in full screen, without the MoveEye header): there the head has the most room. In the window
        # with the MoveEye header, phone sideways has nearly no room below the header (the page scrolls) - only checked lightly there.
        for name, vp, mob, voll in (("handy", {"width": 390, "height": 844}, True, False), ("handy_voll", {"width": 390, "height": 844}, True, True),
                                    ("quer", {"width": 844, "height": 390}, True, False), ("quer_voll", {"width": 844, "height": 390}, True, True),
                                    ("pc", {"width": 1280, "height": 800}, False, False)):
            w, hgt = vp["width"], vp["height"]
            portrait = hgt > w and w < 980
            eng = name == "quer"
            for cid, mit in ((cid_text, False), (cid_gal, True)):
                api("/api/ui", {"set": {"mw-cc-cur": cid, "mw-cc-read": "off"}})
                ctx = br.new_context(viewport=vp, device_scale_factor=2 if mob else 1, is_mobile=mob, has_touch=mob, color_scheme="dark",
                                     http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
                ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda rt: rt.abort())
                ctx.add_init_script("try { localStorage.setItem('mw-cc-face', '1'); localStorage.setItem('mw-cc-face-sub', '0'); "
                                    "localStorage.setItem('mw-sheet', 'full'); } catch (e) {}")
                pg = ctx.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)))
                pg.goto(base + ("/claude/voll" if voll else "/claude"), wait_until="domcontentloaded")
                if mit:
                    pg.wait_for_selector("#mf-x .ccx-show", state="visible", timeout=30000)
                else:
                    pg.wait_for_selector("#mf-btn", state="visible", timeout=30000)
                K.weg(pg)
                pg.wait_for_timeout(1500)                              # fit() runs every 0.6 s, the width changes softly (0.45 s)
                m = pg.evaluate(MASS)
                hd, fc, bx = m["head"] or {}, m["face"] or {}, m["x"] or {}
                avail = m["inTop"] - fc.get("y", 0)
                tag = "%s %s" % (name, "mit Bild" if mit else "ohne Bild")
                ok("mf-nosub" in m["cls"] and not m["sub"] and m["sw"] <= w, "%s: Untertitel aus, kein waagrechter Überlauf (%s, %d)" % (tag, m["cls"], m["sw"]))
                if not mit and eng:
                    ok(hd.get("w", 0) >= 100 and abs((m["grp"]["x"] + m["grp"]["w"] / 2) - (fc["x"] + fc["w"] / 2)) <= 10,
                       "%s: Kopf in der Mitte (wenig Platz unter dem MoveEye-Kopf: %s, frei %d)" % (tag, hd, avail))
                elif not mit:
                    big = hd.get("w", 0) >= (.6 * w if portrait else min(.6 * w, .6 * avail * 200 / 214))
                    ok(big and m["col"]["y"] + m["col"]["h"] <= m["inTop"] + 2, "%s: Kopf füllt die Fläche (%s, frei %d)" % (tag, hd, avail))
                    ok(abs((m["grp"]["x"] + m["grp"]["w"] / 2) - (fc["x"] + fc["w"] / 2)) <= 10, "%s: Kopf (mit Zustand / 📝) in der Mitte" % tag)
                else:
                    if portrait:
                        ok(bx and bx["y"] >= hd["y"] + hd["h"] - 2 and hd["h"] <= avail / 2 + 4 and bx["w"] >= .85 * w,
                           "%s: halb-halb – Kopf oben, Bild unten (%s | %s, frei %d)" % (tag, hd, bx, avail))
                        if voll:
                            ok(hd["w"] >= .45 * w and bx["y"] <= fc["y"] + avail / 2 + 60 and bx["y"] + bx["h"] <= m["inTop"] + 2,
                               "%s: Kopf gross, Bild in der unteren Hälfte (%s | %s)" % (tag, hd, bx))
                    else:
                        ok(bx and bx["x"] >= hd["x"] + hd["w"] - 2 and bx["w"] >= .4 * fc["w"] and hd["x"] + hd["w"] <= fc["x"] + fc["w"] / 2 + 4,
                           "%s: halb-halb – Kopf links, Bild rechts (%s | %s)" % (tag, hd, bx))
                shot(pg, "untertitel_aus_%s_%s" % (name, "bild" if mit else "kopf"))
                if not mit:
                    pg.locator("#mf-subbtn").click(); pg.wait_for_timeout(300)
                    pg.evaluate("() => window.MWFACE.job({id: 'sp-1', text: '✅ Fertig, der Akku ist voll 🔋.\\n\\nAmpel: 🟡\\n- Annahme: dran', state: 'done'})")
                    pg.wait_for_timeout(1300)
                    m2 = pg.evaluate(MASS); h2 = m2["head"] or {}
                    ok("mf-nosub" not in m2["cls"] and m2["sub"] and (h2.get("w", 0) <= .34 * w if portrait else h2.get("w", 0) <= 270),
                       "%s: Untertitel an – wie bisher, Kopf klein (%s)" % (name, h2))
                    ok("Fertig, der Akku ist voll." in m2["subt"] and "Ampel" not in m2["subt"] and "✅" not in m2["subt"] and "🔋" not in m2["subt"],
                       "%s: Untertitel ohne Ampel-Zeile und Emojis (%r)" % (name, m2["subt"]))
                    shot(pg, "untertitel_an_%s" % name)
                    pg.locator("#mf-subbtn").click(); pg.wait_for_timeout(200)
                ok(not errs, "%s: keine JS-Fehler %s" % (tag, errs[:2]))
                ctx.close()
        # 🎙 with «🔊 MoveEye loudspeaker»: the microphone at the device (the box), the text goes to Claude
        api("/api/ui", {"set": {"mw-cc-cur": cid_text, "mw-cc-read": "pi"}})
        ctx = br.new_context(viewport={"width": 390, "height": 844}, device_scale_factor=2, is_mobile=True, has_touch=True, color_scheme="dark",
                             http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
        ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda rt: rt.abort())
        ctx.add_init_script("try { localStorage.setItem('mw-cc-face', '0'); localStorage.setItem('mw-cc-read', 'pi'); localStorage.setItem('mw-sheet', 'full'); } catch (e) {}")
        pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base + "/claude", wait_until="domcontentloaded")
        pg.wait_for_selector("#cc-mic", state="visible", timeout=30000)
        K.weg(pg)
        pg.evaluate("() => { const s = document.getElementById('cc-read'); s.value = 'pi'; s.dispatchEvent(new Event('change')); }")
        box(tmp, hfp=True, active="a2dp-sink")
        n0 = len(cl.reqs)
        pg.locator("#cc-mic").dispatch_event("pointerdown")
        pg.wait_for_function("() => /Box hört zu/.test(document.getElementById('cc-hint').textContent)", timeout=15000)
        ok(box_state(tmp)["active"].startswith("headset"), "Browser: 🎙 gedrückt – die Box ist auf Freisprechen")
        shot(pg, "mikrofon_box_handy")
        pg.wait_for_timeout(1500)
        pg.locator("#cc-mic").dispatch_event("pointerup")
        t0 = time.time()
        while time.time() - t0 < 30 and not any("Sirene" in json.dumps(q["body"].get("messages") or [], ensure_ascii=False) for q in cl.reqs[n0:]):
            time.sleep(0.3)
        ok(any("Sirene" in json.dumps(q["body"].get("messages") or [], ensure_ascii=False) for q in cl.reqs[n0:]),
           "Browser: loslassen – der erkannte Satz geht an Claude")
        ok(box_state(tmp)["active"] == "a2dp-sink", "Browser: danach zurück auf A2DP")
        ok(not errs, "Browser Mikrofon: keine JS-Fehler %s" % errs[:2])
        ctx.close()
        # without https: a clear hint with the link to the secure page
        api("/api/ui", {"set": {"mw-cc-read": "off"}})
        ctx = br.new_context(viewport={"width": 390, "height": 844}, http_credentials={"username": "admin", "password": K.PW}, locale="de-CH")
        ctx.route(re.compile(r"^https?://(?!127\.0\.0\.1).*"), lambda rt: rt.abort())
        ctx.add_init_script("try { Object.defineProperty(window, 'isSecureContext', {get: () => false}); localStorage.setItem('mw-cc-face', '0'); "
                            "localStorage.setItem('mw-cc-read', 'off'); } catch (e) {}")
        pg = ctx.new_page(); errs = []
        pg.on("pageerror", lambda e: errs.append(str(e)))
        pg.goto(base + "/claude", wait_until="domcontentloaded")
        pg.wait_for_selector("#cc-mic", state="visible", timeout=30000)
        K.weg(pg)
        pg.evaluate("() => { const s = document.getElementById('cc-read'); s.value = 'off'; s.dispatchEvent(new Event('change')); }")
        pg.locator("#cc-mic").dispatch_event("pointerdown"); pg.wait_for_timeout(400)
        hr = pg.evaluate("() => { const a = document.querySelector('#cc-hint a'); return a ? a.href : ''; }")
        ok(re.match(r"^https://127\.0\.0\.1:\d+/claude$", hr or "") is not None, "ohne https: Hinweis mit Link auf die sichere Seite (%s)" % hr)
        pg.locator("#cc-mic").dispatch_event("pointerup")
        ok(not errs, "ohne https: keine JS-Fehler %s" % errs[:2])
        ctx.close()
        br.close()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "claude_sprechmodus_bilder"))
    ap.add_argument("--ohne-browser", action="store_true")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Chat mit Claude: Untertitel aus, Sprechmodus, Mikrofon am Gerät · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ccsm_")
    cl = Z.T.Cloud()
    p = None
    try:
        fakes(tmp); box(tmp, hfp=True, active="a2dp-sink")
        store = os.path.join(tmp, "store"); rec = os.path.join(tmp, "brec")
        os.makedirs(rec, exist_ok=True)
        Z.rucksack(os.path.join(store, "MotionWatch", "tausch"))
        open(os.path.join(rec, Z.REC), "wb").write(Z.JPG)
        cfg = {"blinki_cloud_fmt": "anthropic", "blinki_cloud_url": cl.url, "blinki_cloud_model": "claude-sonnet-5-5", "blinki_cloud_key": Z.KEY,
               "storage_path": store, "record_dir": rec, "tausch_on": True, "claude_web_on": False, "claude_code_on": False,
               "audio_out": "bt:" + MAC, "audio_in": ""}
        p, base, op = K.start_mw(datei, tmp, "ccsm", cfg, model=True)
        OP[0], BASE[0] = op, base
        api = lambda path, d=None: K.http_api(op, base, path, d)
        cid_text = teil_a(api, cl, tmp)
        if not a.ohne_browser:
            c, r = api("/api/claude/ask", {"q": "XGAL zeig mir die letzten Bilder", "face": True})
            cid_gal = r.get("cid")
            conv = Z.wait_job(api, cid_gal)
            ok(conv and any(x.get("k") == "show" for m in conv["msgs"] for x in m.get("acts") or []), "Antwort mit Bildern (Galerie)")
            api("/api/text", {"key": "audio_in", "value": ""})
            teil_b(base, api, cl, tmp, cid_text, cid_gal, a.bilder)
    finally:
        if p is not None:
            p.terminate()
            try:
                p.wait(20)
            except subprocess.TimeoutExpired:
                p.kill()
        cl.httpd.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
    print("Chat mit Claude: Untertitel aus, Sprechmodus, Mikrofon am Gerät: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)) + " · Bilder: " + a.bilder)
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
