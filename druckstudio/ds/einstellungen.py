"""Einstellungen und Protokoll von DruckStudio.

Ablage nur lokal: Windows %APPDATA%\\DruckStudio, sonst ~/.config/druckstudio (Tests: Umgebung DRUCKSTUDIO_HOME oder --daten).
Der Zugangscode (Access Code) des Druckers steht nur dort - nie im Repository, nie im Protokoll, nie in einer Antwort der API.
"""
import json
import logging
import os
import shutil
import sys
import threading

STANDARD = {
    "port": 5180,
    "bambu_studio": "",              # Pfad zu bambu-studio.exe
    "drucker_ip": "",                # z. B. 192.168.1.61 - nie fest im Code
    "seriennummer": "",
    "zugangscode": "",               # nur hier lokal gespeichert
    "vorlage": "",                   # X2D-Projekt-Vorlage (.3mf, z. B. X2D_Vorlage.3mf), in Bambu Studio gespeichert
    "strategie": "einsetzen",        # einsetzen = Modell in die Vorlage setzen | zusammen = Vorlage + Modell an das CLI
    "zusatz_argumente": "",          # weitere CLI-Optionen, z. B. «--uptodate»
    "slice_zeitlimit_s": 900,
    "ams_verwenden": True,
    "ams_zuordnung": "",             # leer = Filament 1..n -> Fach 0..n-1; sonst z. B. «0,1» oder «-1» (ohne AMS)
    "bett_nivellieren": True,
    "flow_kalibrieren": False,
    "zeitraffer": False,
    "t_erlaubt_extra": "",           # zusätzliche erlaubte T-Befehle (Komma), falls der X2D andere Sonder-Nummern nutzt
    "rand_mm": 5,                    # Platte zusammenstellen: frei zum Plattenrand
    "abstand_mm": 5,                 # … mindestens zwischen zwei Teilen
    "bett_ganz": False,              # False = nur der Bereich, den BEIDE Düsen erreichen (X2D 235,5 × 256 mm; ganzes Bett 256 × 256)
    "anordnen": "druckstudio",       # druckstudio = Verteilung wie in der Vorschau | bambu = Bambu Studio ordnet neu an
    "moveeye_adresse": "",           # 0.2.2: Adressen der MoveEye-Webseite (Komma), die Aufträge schicken dürfen (CORS); leer = nur localhost
}

GEHEIM = ("zugangscode",)


def daten_ordner(vorgabe=None):
    if vorgabe:
        p = vorgabe
    elif os.environ.get("DRUCKSTUDIO_HOME"):
        p = os.environ["DRUCKSTUDIO_HOME"]
    elif sys.platform.startswith("win"):
        p = os.path.join(os.environ.get("APPDATA") or os.path.expanduser("~"), "DruckStudio")
    else:
        p = os.path.join(os.path.expanduser("~"), ".config", "druckstudio")
    os.makedirs(p, exist_ok=True)
    return p


def bambu_suchen():
    """Pfad zu bambu-studio(.exe) oder «»"""
    kand = []
    if sys.platform.startswith("win"):
        for v in ("ProgramFiles", "ProgramW6432", "ProgramFiles(x86)"):
            if os.environ.get(v):
                kand.append(os.path.join(os.environ[v], "Bambu Studio", "bambu-studio.exe"))
        kand.append(r"C:\Program Files\Bambu Studio\bambu-studio.exe")
        if os.environ.get("LOCALAPPDATA"):
            kand.append(os.path.join(os.environ["LOCALAPPDATA"], "Programs", "Bambu Studio", "bambu-studio.exe"))
    else:
        kand += ["/usr/bin/bambu-studio", "/usr/local/bin/bambu-studio", "/opt/bambu-studio/bambu-studio",
                 "/Applications/BambuStudio.app/Contents/MacOS/BambuStudio"]
    for k in kand:
        if os.path.isfile(k):
            return k
    return shutil.which("bambu-studio") or shutil.which("bambu-studio.exe") or ""


class Einstellungen:
    def __init__(self, ordner):
        self.ordner = ordner
        self.datei = os.path.join(ordner, "einstellungen.json")
        self._lock = threading.Lock()
        self.werte = dict(STANDARD)
        if os.path.isfile(self.datei):
            try:
                with open(self.datei, encoding="utf-8") as f:
                    d = json.load(f)
                self.werte.update({k: v for k, v in d.items() if k in STANDARD})
            except (OSError, ValueError):
                pass
        if not self.werte["bambu_studio"]:
            self.werte["bambu_studio"] = bambu_suchen()

    def get(self, k):
        return self.werte.get(k, STANDARD.get(k))

    def oeffentlich(self):
        """für Browser / API: ohne Zugangscode, nur ob er gesetzt ist"""
        d = {k: v for k, v in self.werte.items() if k not in GEHEIM}
        d["zugangscode_gesetzt"] = bool(self.werte.get("zugangscode"))
        return d

    def setzen(self, neu):
        with self._lock:
            for k, v in neu.items():
                if k not in STANDARD:
                    continue
                if k == "zugangscode":
                    v = str(v or "").strip()
                    if not v:                        # leeres Feld = alten Code behalten
                        continue
                std = STANDARD[k]
                if isinstance(std, bool):
                    v = v in (True, "1", "true", "on", 1)
                elif isinstance(std, int):
                    try:
                        v = int(v)
                    except (TypeError, ValueError):
                        continue
                else:
                    v = str(v).strip()
                self.werte[k] = v
            if neu.get("zugangscode_loeschen"):
                self.werte["zugangscode"] = ""
            self._speichern()

    def _speichern(self):
        tmp = self.datei + ".neu"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(self.werte, f, indent=1, ensure_ascii=False)
        try:
            os.chmod(tmp, 0o600)
        except OSError:
            pass
        os.replace(tmp, self.datei)

    def drucker_fehlt(self):
        """Liste der fehlenden Angaben für das Drucken"""
        return [n for k, n in (("drucker_ip", "Drucker-IP"), ("seriennummer", "Seriennummer"), ("zugangscode", "Zugangscode"))
                if not self.werte.get(k)]


class Schwaerzen(logging.Filter):
    """ersetzt den Zugangscode in jeder Protokollzeile durch «***» (doppelte Sicherung)"""

    def __init__(self, einst):
        super().__init__()
        self.einst = einst

    def filter(self, rec):
        code = self.einst.get("zugangscode")
        if code:
            msg = rec.getMessage()
            if code in msg:
                rec.msg, rec.args = msg.replace(code, "***"), ()
        return True


def protokoll(einst):
    log = logging.getLogger("druckstudio")
    if log.handlers:
        return log
    log.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s %(levelname)s %(message)s")
    for h in (logging.FileHandler(os.path.join(einst.ordner, "druckstudio.log"), encoding="utf-8"), logging.StreamHandler()):
        h.setFormatter(fmt)
        h.addFilter(Schwaerzen(einst))
        log.addHandler(h)
    return log
