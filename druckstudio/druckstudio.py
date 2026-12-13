#!/usr/bin/env python3
"""DruckStudio - 3D-Modelle (STL/3MF) slicen und auf dem Bambu Lab X2D drucken, nur auf dem Laptop (Windows).

Eigenständiges Teilprojekt im MoveEye-Repository (gehört NICHT zu MoveEye, wird nicht in die MoveEye-Datei gebaut).
Start:  python druckstudio.py            -> öffnet http://localhost:5180
        python druckstudio.py --port 5181 --kein-browser --daten <ordner>
Die Werkstatt (MoveEye Sim) kann Aufträge anlegen: POST http://localhost:5180/api/auftrag (siehe WERKSTATT.md).
Gedruckt wird nie ohne Klick des Besitzers.
"""
import argparse
import os
import sys
import threading
import time
import webbrowser

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, getattr(sys, "_MEIPASS", HIER))

from ds import auftraege, drucker, einstellungen, web  # noqa: E402


def version():
    for d in (getattr(sys, "_MEIPASS", ""), HIER):
        p = os.path.join(d, "VERSION")
        if d and os.path.isfile(p):
            with open(p, encoding="utf-8") as f:
                return f.read().strip()
    return "0.1.0"


class App:
    def __init__(self, daten=None, port=None, browser=True, port_mqtt=8883, port_ftps=990):
        self.version = version()
        self.einst = einstellungen.Einstellungen(einstellungen.daten_ordner(daten))
        self.log = einstellungen.protokoll(self.einst)
        self.port = int(port or self.einst.get("port") or 5180)
        self.browser = browser
        self.drucker = drucker.Drucker(self.einst, self.log, port_mqtt, port_ftps)
        self.auftraege = auftraege.Auftraege(self.einst, self.log, self.drucker)


def tray(url, stopp):
    """Symbol in der Taskleiste (nur wenn pystray und Pillow installiert sind)"""
    try:
        import pystray
        from PIL import Image, ImageDraw
    except ImportError:
        return None
    img = Image.new("RGBA", (64, 64), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)
    d.rounded_rectangle((6, 18, 58, 50), 6, fill=(31, 122, 90))
    d.rectangle((16, 6, 48, 20), fill=(220, 220, 220))
    d.rectangle((16, 42, 48, 60), fill=(255, 255, 255))
    menu = pystray.Menu(pystray.MenuItem("Öffnen", lambda: webbrowser.open(url), default=True),
                        pystray.MenuItem("Beenden", lambda icon: (icon.stop(), stopp())))
    icon = pystray.Icon("DruckStudio", img, "DruckStudio", menu)
    threading.Thread(target=icon.run, daemon=True).start()
    return icon


def main(argv=None):
    ap = argparse.ArgumentParser(description="DruckStudio – slicen und drucken auf dem Bambu Lab X2D")
    ap.add_argument("--port", type=int, help="Port der Seite (Standard 5180 oder Einstellungen)")
    ap.add_argument("--daten", help="Ordner für Einstellungen und Aufträge (Standard %%APPDATA%%\\DruckStudio)")
    ap.add_argument("--kein-browser", action="store_true", help="Browser nicht öffnen")
    ap.add_argument("--kein-symbol", action="store_true", help="kein Symbol in der Taskleiste")
    ap.add_argument("--mqtt-port", type=int, default=8883, help=argparse.SUPPRESS)   # nur für Tests
    ap.add_argument("--ftps-port", type=int, default=990, help=argparse.SUPPRESS)
    ap.add_argument("--version", action="store_true")
    a = ap.parse_args(argv)
    if a.version:
        print("DruckStudio " + version())
        return 0
    app = App(a.daten, a.port, not a.kein_browser, a.mqtt_port, a.ftps_port)
    try:
        srv = web.server(app, app.port)
    except OSError as e:
        print("Port %d ist belegt (%s) - läuft DruckStudio schon? Sonst: --port 5181" % (app.port, e))
        if not a.kein_browser:
            webbrowser.open("http://localhost:%d/" % app.port)
        return 1
    url = "http://localhost:%d/" % app.port
    app.log.info("DruckStudio %s läuft auf %s (Daten: %s)", app.version, url, app.einst.ordner)
    print("DruckStudio %s: %s  (Beenden: Ctrl+C)" % (app.version, url), flush=True)
    if not a.kein_browser:
        threading.Timer(0.8, webbrowser.open, args=(url,)).start()
    if not a.kein_symbol:
        tray(url, lambda: threading.Thread(target=srv.shutdown, daemon=True).start())
    try:
        srv.serve_forever(poll_interval=0.5)
    except KeyboardInterrupt:
        pass
    finally:
        app.drucker.trennen()
        srv.server_close()
        time.sleep(0.1)
    return 0


if __name__ == "__main__":
    sys.exit(main())
