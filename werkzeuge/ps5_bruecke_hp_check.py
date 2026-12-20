#!/usr/bin/env python3
"""PS5-Brücke Linux - Kurzprüfung auf dem echten HP (Sim 3.110.0, Besitzer 20.12.2026).

Läuft über den HP-Testweg (docs/regeln/Testen_CI.md, Abschnitt «HP-Testweg»; eine Zeile in hp_test.txt):
    python3 werkzeuge/ps5_bruecke_hp_check.py
oder von Hand auf dem HP:
    python3 werkzeuge/ps5_bruecke_hp_check.py [--bruecke PFAD] [--ohne-pad] [--mit-freigabe]

Meldet (nur lesen, nichts mit sudo, nichts wird eingerichtet):
  - Sitzungsart der grafischen Sitzung(en) (X11 / Wayland, über loginctl) und die eigene Umgebung (DISPLAY, WAYLAND_DISPLAY)
  - /dev/uinput: da? beschreibbar? udev-Regel 60-moveeye-ps5-bruecke.rules eingerichtet? Modul uinput geladen?
  - Python-Pakete: mss, Xlib (python-xlib), evdev (nur Info - die Brücke braucht es nicht), gi + GStreamer pipewiresrc
    (mit dem python3 des Systems, für Wayland), dazu xdotool und chiaki-ng
  - die Brücke: startet sie (auf freien Ports, Wegwerf-Schlüssel), liefert /status und /frame.jpg (JPEG)?
    Mit Controller-Recht: ein Ruhe-Paket über UDP -> "pakete": 1 (der virtuelle Controller erscheint dabei kurz).
    Unter Wayland fragt die Brücke den Desktop nach der Bildschirmfreigabe - das geht nur mit jemandem am HP, darum nur
    mit --mit-freigabe; sonst wird der Freigabe-Weg nicht gestartet.
Welche Brücke: --bruecke, sonst ps5_bruecke.x86_64 neben dem Simulator des Kiosks (/etc/moveeye-kiosk.conf SIM=), sonst
das Skript aus dem Repository mit python3 (braucht Pillow).
Exit 0 = Brücke startet und liefert ein Bild; 1 = nicht. Die übrigen Punkte sind Hinweise (WARN), kein Fehler.
Nachweis nach dem Update (Sim 3.111.0, HP_FASSUNG 10; nur lesen):  python3 werkzeuge/ps5_bruecke_hp_check.py --nach-update
  Regel 60-moveeye-ps5-bruecke.rules = die aus dem Repository, modules-load.d/moveeye-uinput.conf, HP_FASSUNG >= 10,
  moveeye-chiaki.path eingeschaltet - jedes fehlende Stück ist ein FEHLER (Exit 1); startet keine Brücke.
"""

import argparse
import glob
import importlib.util
import json
import os
import shutil
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request

HIER = os.path.dirname(os.path.abspath(__file__))
R = os.path.dirname(HIER)
SKRIPT = os.path.join(R, "simulator3d", "beilagen", "ps5_bruecke", "ps5_bruecke.py")
REGEL = "/etc/udev/rules.d/60-moveeye-ps5-bruecke.rules"
SCHLUESSEL = os.urandom(8).hex()          # Wegwerf-Schlüssel, nie ausgegeben
OPENER = urllib.request.build_opener(urllib.request.ProxyHandler({}))
ERG = {"ok": 0, "warn": 0, "fehler": 0}


def zeile(art, text):
    ERG[art] += 1
    print({"ok": "  ok     ", "warn": "  WARN   ", "fehler": "  FEHLER "}[art] + text, flush=True)


def info(text):
    print("  info   " + text, flush=True)


def lauf(argv, timeout=10):
    try:
        p = subprocess.run(argv, capture_output=True, text=True, timeout=timeout)
        return p.returncode, (p.stdout or "") + (p.stderr or "")
    except (OSError, subprocess.SubprocessError) as e:
        return -1, str(e)


def sitzung():
    print("Sitzung")
    info("eigene Umgebung: XDG_SESSION_TYPE=%s DISPLAY=%s WAYLAND_DISPLAY=%s" % (
        os.environ.get("XDG_SESSION_TYPE", "-"), os.environ.get("DISPLAY", "-"), os.environ.get("WAYLAND_DISPLAY", "-")))
    arten = []
    rc, out = lauf(["loginctl", "list-sessions", "--no-legend"])
    if rc == 0:
        for z in out.splitlines():
            teile = z.split()
            if not teile:
                continue
            rc2, o2 = lauf(["loginctl", "show-session", teile[0], "-p", "Type", "-p", "Name", "-p", "Active", "-p", "Desktop"])
            d = dict(x.split("=", 1) for x in o2.splitlines() if "=" in x)
            if d.get("Type") in ("x11", "wayland"):
                arten.append(d["Type"])
                info("grafische Sitzung %s: %s, Benutzer %s, aktiv %s, Desktop %s" % (teile[0], d.get("Type"), d.get("Name", "?"),
                                                                                       d.get("Active", "?"), d.get("Desktop") or "-"))
    else:
        info("loginctl nicht da")
    if "x11" in arten:
        zeile("ok", "Sitzungsart X11 (Bild direkt, ohne Freigabe-Frage)")
    elif "wayland" in arten:
        zeile("warn", "Sitzungsart Wayland: Bild über XWayland oder über die Bildschirmfreigabe (einmalige Frage am Bildschirm)")
    else:
        zeile("warn", "keine grafische Sitzung gefunden (Kiosk aus? Test-Runner ohne Bildschirm?)")
    return "wayland" if ("wayland" in arten and "x11" not in arten) else ("x11" if arten else "")


def uinput():
    print("Controller (/dev/uinput)")
    da = os.path.exists("/dev/uinput")
    zeile("ok" if da else "warn", "/dev/uinput %s" % ("da" if da else "fehlt (Modul uinput nicht geladen?)"))
    info("Modul uinput: %s" % ("geladen / eingebaut" if os.path.isdir("/sys/module/uinput") or da else "nicht geladen"))
    schreib = da and os.access("/dev/uinput", os.W_OK)
    if da:
        st = os.stat("/dev/uinput")
        info("Rechte: %o, Besitzer %d:%d" % (st.st_mode & 0o777, st.st_uid, st.st_gid))
    zeile("ok" if schreib else "warn", "/dev/uinput für diesen Benutzer (%s) %s" % (
        os.environ.get("USER") or os.getuid(), "beschreibbar" if schreib else "NICHT beschreibbar -> pad \"kein_uinput\""))
    regel = os.path.isfile(REGEL)
    zeile("ok" if regel else "warn", "udev-Regel %s %s" % (REGEL, "eingerichtet" if regel else "fehlt (LIESMICH: mit sudo einrichten)"))
    if regel and not schreib:
        info("Regel da, aber nicht beschreibbar: uaccess gilt nur für den Benutzer am Bildschirm (Test-Runner = anderer Benutzer?)")
    return schreib


def nach_update():
    """HP_FASSUNG 10: hat moveeye-hp-update Regel, Modul und den Dienst «chiaki-ng installieren» eingerichtet? (nur lesen)"""
    print("Nach dem Update (HP_FASSUNG 10)")
    soll = os.path.join(R, "simulator3d", "beilagen", "ps5_bruecke", "60-moveeye-ps5-bruecke.rules")
    try:
        gleich = open(REGEL, "rb").read() == open(soll, "rb").read()
    except OSError:
        gleich = False
    zeile("ok" if gleich else "fehler", "udev-Regel %s %s" % (REGEL, "eingerichtet (wie im Repository)" if gleich else "fehlt oder weicht ab"))
    try:
        mod = "uinput" in open("/etc/modules-load.d/moveeye-uinput.conf").read().split()
    except OSError:
        mod = False
    zeile("ok" if mod else "fehler", "/etc/modules-load.d/moveeye-uinput.conf %s" % ("da" if mod else "fehlt"))
    try:
        fassung = int(open("/var/lib/moveeye-hp-update/fassung").read().strip())
    except (OSError, ValueError):
        fassung = 0
    zeile("ok" if fassung >= 10 else "fehler", "HP_FASSUNG %d (erwartet ab 10)" % fassung)
    rc, out = lauf(["systemctl", "is-enabled", "moveeye-chiaki.path"])
    zeile("ok" if rc == 0 else "fehler", "moveeye-chiaki.path %s" % (out.strip() or "fehlt"))
    rc, out = lauf(["systemctl", "is-active", "moveeye-chiaki.path"])
    info("moveeye-chiaki.path: %s" % (out.strip() or "?"))
    info("/dev/uinput: %s" % ("da, für diesen Benutzer beschreibbar" if os.access("/dev/uinput", os.W_OK) else
                              ("da (Rechte nur für den Benutzer am Bildschirm)" if os.path.exists("/dev/uinput") else "fehlt")))


def pakete():
    print("Pakete")
    for name, wozu in (("PIL", "Pillow (nur für das Skript)"), ("mss", "Bildschirm-Rechteck (X11)"), ("Xlib", "python-xlib (Fenster suchen, X11)"),
                       ("evdev", "python-evdev (nur Info, die Brücke braucht es nicht)")):
        da = importlib.util.find_spec(name) is not None
        info("%-6s %-5s %s" % (name, "da" if da else "fehlt", wozu))
    py = "/usr/bin/python3" if os.path.exists("/usr/bin/python3") else (shutil.which("python3") or "")
    rc, out = lauf([py, "-I", "-c", "import gi; gi.require_version('Gst', '1.0'); from gi.repository import Gst; Gst.init(None); "
                    "print('pipewiresrc', Gst.ElementFactory.find('pipewiresrc') is not None)"]) if py else (-1, "")
    if rc == 0:
        zeile("ok" if "pipewiresrc True" in out else "warn", "gi + GStreamer mit %s da, pipewiresrc %s (nur für Wayland)" % (
            py, "da" if "pipewiresrc True" in out else "fehlt (gstreamer1.0-pipewire)"))
    else:
        info("gi / GStreamer mit dem System-python3 nicht da (nur für Wayland nötig)")
    info("xdotool: %s" % ("da" if shutil.which("xdotool") else "fehlt (nur Notweg ohne python-xlib)"))
    chiaki = [p for p in ("chiaki-ng", "chiaki") if shutil.which(p)]
    rc, out = lauf(["flatpak", "list", "--app", "--columns=application"]) if shutil.which("flatpak") else (-1, "")
    if rc == 0:
        chiaki += ["flatpak:" + z.strip() for z in out.splitlines() if "chiaki" in z.lower()]
    zeile("ok" if chiaki else "warn", "chiaki-ng: %s" % (", ".join(chiaki) if chiaki else "nicht gefunden (installieren, siehe LIESMICH)"))


def sim_ordner():
    try:
        for z in open("/etc/moveeye-kiosk.conf", encoding="utf-8", errors="replace"):
            if z.startswith("SIM="):
                return os.path.dirname(z.split("=", 1)[1].strip().strip('"\''))
    except OSError:
        pass
    for k in glob.glob(os.path.expanduser("~/*/MoveEyeSim3D.x86_64")) + glob.glob("/home/*/*/MoveEyeSim3D.x86_64"):
        return os.path.dirname(k)
    return ""


def freier_port(art=socket.SOCK_STREAM):
    s = socket.socket(socket.AF_INET, art)
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


def http(port, pfad, daten=None, timeout=3):
    rq = urllib.request.Request("http://127.0.0.1:%d%s" % (port, pfad), data=daten, method="POST" if daten is not None else "GET")
    try:
        with OPENER.open(rq, timeout=timeout) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()
    except OSError:
        return 0, b""


def bruecke(a, art, schreib):
    print("Brücke")
    if a.bruecke:
        cmd = [a.bruecke] if not a.bruecke.endswith(".py") else [sys.executable, a.bruecke]
    else:
        so = sim_ordner()
        b = os.path.join(so, "ps5_bruecke.x86_64") if so else ""
        if b and os.access(b, os.X_OK):
            cmd = [b]
        else:
            info("keine ps5_bruecke.x86_64 neben dem Simulator (%s) - nehme das Skript aus dem Repository" % (so or "Simulator nicht gefunden"))
            if importlib.util.find_spec("PIL") is None:
                zeile("fehler", "Skript braucht Pillow (python3-pil) - Brücke nicht geprüft")
                return False
            cmd = [sys.executable, SKRIPT]
    info("Programm: %s" % " ".join(os.path.basename(x) for x in cmd))
    rc, out = lauf(cmd + ["--version"], 30)
    info("Version: %s" % (out.strip().splitlines() or ["?"])[-1])
    pbild, psteuer = freier_port(), freier_port(socket.SOCK_DGRAM)
    env = dict(os.environ)
    if a.ohne_pad:
        env["PS5_BRUECKE_UINPUT"] = "/gibtsnicht/uinput"
    if art == "wayland" and not a.mit_freigabe and not os.environ.get("DISPLAY"):
        env["PS5_BRUECKE_PYTHON"] = "/gibtsnicht/python3"         # keine Freigabe-Frage ohne jemanden am Bildschirm
        info("Wayland: Bildschirmfreigabe nicht gestartet (dafür --mit-freigabe, jemand muss am HP «Teilen» drücken)")
    try:
        p = subprocess.Popen(cmd + ["--port-bild", str(pbild), "--port-steuer", str(psteuer), "--schluessel", SCHLUESSEL,
                                    "--breite", "640", "--hoehe", "360", "--fps", "5", "--fenster", "chiaki"],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, env=env)
    except OSError as e:
        zeile("fehler", "Brücke startet nicht: %s" % e)
        return False
    gut = False
    try:
        st = None
        bis = time.monotonic() + (60 if a.mit_freigabe else 15)
        while time.monotonic() < bis and p.poll() is None:
            c, d = http(pbild, "/status")
            if c == 200:
                st = json.loads(d)
                if not a.mit_freigabe or st.get("fenster") or st.get("fehler"):
                    break
            time.sleep(0.5)
        if st is None:
            zeile("fehler", "Brücke antwortet nicht auf /status (Code %s)" % p.poll())
            return False
        zeile("ok", "Brücke läuft: /status v=%s" % st.get("v"))
        time.sleep(1.0)
        c, d = http(pbild, "/status")
        st = json.loads(d) if c == 200 else st
        zeile("ok" if st.get("fenster") else "warn", "chiaki-Fenster %s" % ("gefunden" if st.get("fenster") else "nicht gefunden (chiaki-ng läuft nicht?)"))
        pad = st.get("steuer", {}).get("pad")
        zeile("ok" if pad == "ok" else "warn", "pad \"%s\"%s" % (pad, "" if pad == "ok" else " (Controller geht nicht an chiaki-ng)"))
        if st.get("fehler"):
            zeile("warn", "fehler: %s" % st["fehler"])
        info("fps %s, Bild %s" % (st.get("fps"), st.get("bild")))
        c, d = http(pbild, "/frame.jpg")
        gut = c == 200 and d[:2] == b"\xff\xd8"
        zeile("ok" if gut else "fehler", "/frame.jpg %s (%d Byte)" % ("ist ein JPEG" if gut else "fehlt (Code %s)" % c, len(d)))
        if pad == "ok":
            u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            u.sendto(json.dumps({"v": 1, "k": SCHLUESSEL, "n": 1, "lx": 0, "ly": 0, "rx": 0, "ry": 0, "l2": 0, "r2": 0, "b": 0}).encode(),
                     ("127.0.0.1", psteuer))
            u.close()
            time.sleep(0.3)
            c, d = http(pbild, "/status")
            n = json.loads(d).get("steuer", {}).get("pakete") if c == 200 else None
            zeile("ok" if n == 1 else "warn", "Steuerpaket (Ruhe) angekommen: pakete = %s" % n)
            rc, out = lauf(["cat", "/proc/bus/input/devices"])
            zeile("ok" if "Sony Interactive Entertainment Wireless Controller" in out else "warn",
                  "virtueller Controller in /proc/bus/input/devices %s" % ("sichtbar" if "Sony Interactive" in out else "nicht sichtbar"))
    finally:
        http(pbild, "/ende", b"")
        try:
            code = p.wait(10)
            zeile("ok" if code == 0 else "warn", "Brücke beendet (Code %s)" % code)
        except subprocess.TimeoutExpired:
            p.kill()
            zeile("warn", "Brücke musste abgeschossen werden")
        aus = p.stdout.read().decode("utf-8", "replace") if p.stdout else ""
        if SCHLUESSEL in aus:
            zeile("fehler", "Schlüssel in der Ausgabe der Brücke!")
            gut = False
        for z in aus.strip().splitlines()[-6:]:
            info("Brücke: " + z.strip())
    return gut


def main():
    ap = argparse.ArgumentParser(description="PS5-Brücke Linux: Kurzprüfung auf dem HP")
    ap.add_argument("--bruecke", help="Pfad zur Brücke (ps5_bruecke.x86_64 oder ps5_bruecke.py)")
    ap.add_argument("--ohne-pad", action="store_true", help="keinen virtuellen Controller anlegen")
    ap.add_argument("--mit-freigabe", action="store_true", help="unter Wayland die Bildschirmfreigabe wirklich anfragen")
    ap.add_argument("--nach-update", action="store_true", help="nur prüfen, ob das Update Regel, Modul und chiaki-Dienst eingerichtet hat")
    a = ap.parse_args()
    print("PS5-Brücke Linux - HP-Prüfung (%s, %s)" % (os.uname().nodename, time.strftime("%d.%m.%Y %H:%M")))
    if a.nach_update:
        nach_update()
        pakete()
        print("Ergebnis: %s (%d ok, %d Hinweise, %d Fehler)" % ("Update eingerichtet" if not ERG["fehler"] else "Update NICHT vollständig",
                                                                 ERG["ok"], ERG["warn"], ERG["fehler"]))
        return 1 if ERG["fehler"] else 0
    art = sitzung()
    schreib = uinput()
    pakete()
    gut = bruecke(a, art, schreib)
    print("Ergebnis: %s (%d ok, %d Hinweise, %d Fehler)" % ("Brücke geht" if gut and not ERG["fehler"] else "Brücke geht NICHT",
                                                             ERG["ok"], ERG["warn"], ERG["fehler"]))
    return 0 if gut and not ERG["fehler"] else 1


if __name__ == "__main__":
    sys.exit(main())
