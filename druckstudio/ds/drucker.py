"""Verbindung zum Bambu-Lab-Drucker (X2D) im eigenen WLAN - LAN-only mit Developer Mode.

Öffentlich dokumentierte Schnittstellen (Quellen, gelesen 13.12.2026):
  - bambu-printer-manager «MQTT Protocol Reference» (synman.github.io/bambu-printer-manager/mqtt-protocol-reference):
      Befehle an «device/<Seriennummer>/request», Status auf «device/<Seriennummer>/report».
      Start eines Drucks: {"print": {"command": "project_file", "param": "Metadata/plate_1.gcode", "url": "ftp:///<datei>",
      "file": ..., "subtask_name": ..., "use_ams": ..., "ams_mapping": [...], "ams_mapping2": [...], "bed_leveling": ...}}
      ams_mapping: Fach-Nummern je Filament (0-103 AMS, -1 = ohne); ams_mapping2 = {"ams_id": n // 4, "slot_id": n % 4}.
      H2-Drucker erwarten bed_leveling / flow_cali / layer_inspect / vibration_cali als Zahl 0/1 (use_ams / timelapse bool).
      FÜR DEN X2D NICHT GEPRÜFT: ob er die Zahl-Form wie die H2-Reihe erwartet und wie ams_mapping bei zwei mechanisch
      umgeschalteten Düsen (Hauptdüse Direktantrieb, Hilfsdüse Bowden) aussehen muss - hier wie bei der H2-Reihe angenommen.
      Pause / Weiter / Abbrechen: {"print": {"sequence_id": "0", "command": "pause" | "resume" | "stop"}}
  - MQTT über TLS Port 8883, Benutzer «bblp», Passwort = Zugangscode; ganzer Status mit {"pushing": {"command": "pushall"}}
    (gleich bei ha-bambulab, github.com/greghesp/ha-bambulab, und OpenBambuAPI, github.com/Doridian/OpenBambuAPI).
  - FTPS mit implizitem TLS auf Port 990, Benutzer «bblp» (Bambu-Forum «Connecting to the p1s ftp with python»,
    forum.bambulab.com/t/connecting-to-the-p1s-ftp-with-python/115179: FTP_TLS-Unterklasse, die den Socket sofort einpackt,
    danach prot_p()). Der Datenkanal nutzt hier zusätzlich die TLS-Sitzung des Steuerkanals wieder (Vorsicht: viele
    FTPS-Server verlangen das; am echten X2D noch nicht geprüft).
Das Zertifikat des Druckers ist selbst signiert: es wird nicht geprüft (nur im eigenen Netz verwenden).
"""
import ftplib
import json
import os
import socket
import ssl
import threading
import time

from . import mqtt_mini

BENUTZER = "bblp"


# --------------------------------------------------------------------------------------------------------------- FTPS
class ImplizitFTPS(ftplib.FTP_TLS):
    """FTP mit implizitem TLS (Port 990): der Steuerkanal ist von Anfang an verschlüsselt"""

    def __init__(self, *a, **k):
        super().__init__(*a, **k)
        self._sock = None

    @property
    def sock(self):
        return self._sock

    @sock.setter
    def sock(self, wert):
        if wert is not None and not isinstance(wert, ssl.SSLSocket):
            wert = self.context.wrap_socket(wert, server_hostname=self.host)
        self._sock = wert

    def ntransfercmd(self, cmd, rest=None):
        conn, groesse = ftplib.FTP.ntransfercmd(self, cmd, rest)
        if self._prot_p:
            conn = self.context.wrap_socket(conn, server_hostname=self.host, session=self.sock.session)
        return conn, groesse


def ftps_hochladen(host, zugangscode, lokal, name, port=990, zeitlimit=30, fortschritt=None):
    """lädt die Datei in das Hauptverzeichnis der Speicherkarte des Druckers"""
    ftp = ImplizitFTPS(context=mqtt_mini.tls_kontext(), timeout=zeitlimit)
    try:
        ftp.connect(host, port)
        try:
            ftp.login(BENUTZER, zugangscode)
        except ftplib.error_perm:
            raise DruckerFehler("FTPS: Zugangscode falsch (Anmeldung abgelehnt)")
        ftp.prot_p()
        ftp.voidcmd("TYPE I")
        gesamt = os.path.getsize(lokal)
        conn = ftp.transfercmd("STOR " + name)
        gesendet = 0
        with open(lokal, "rb") as f:
            while True:
                b = f.read(65536)
                if not b:
                    break
                conn.sendall(b)
                gesendet += len(b)
                if fortschritt:
                    fortschritt(gesendet, gesamt)
        try:                                                # manche Drucker antworten auf das TLS-Ende nie: kurz warten
            conn.settimeout(5)
            conn.unwrap()
        except (OSError, ssl.SSLError, ValueError):
            pass
        conn.close()
        ftp.voidresp()
    except DruckerFehler:
        raise
    except (OSError, ftplib.Error, EOFError) as e:
        raise DruckerFehler("FTPS-Upload fehlgeschlagen: %s" % _ohne_code(str(e), zugangscode))
    finally:
        try:
            ftp.close()
        except Exception:
            pass


def _ohne_code(text, code):
    return text.replace(code, "***") if code else text


class DruckerFehler(Exception):
    pass


# ------------------------------------------------------------------------------------------------------------- Befehle
def project_file_befehl(datei, platte_gcode, name, use_ams=True, ams_zuordnung=None, bett_nivellieren=True,
                        flow_kalibrieren=False, zeitraffer=False):
    zuo = list(ams_zuordnung or [])
    return {"print": {
        "sequence_id": str(int(time.time()) % 100000),
        "command": "project_file",
        "param": platte_gcode,                                # z. B. «Metadata/plate_1.gcode»
        "url": "ftp:///" + datei,
        "file": datei,
        "md5": "",
        "subtask_name": name,
        "profile_id": "0", "project_id": "0", "subtask_id": "0", "task_id": "0",
        "use_ams": bool(use_ams),
        "ams_mapping": zuo,
        "ams_mapping2": [{"ams_id": 255, "slot_id": 255} if t < 0 else {"ams_id": t // 4, "slot_id": t % 4} for t in zuo],
        "timelapse": bool(zeitraffer),
        "bed_type": "auto",
        "bed_leveling": int(bool(bett_nivellieren)),          # H2: Zahl statt bool (X2D: nicht geprüft)
        "flow_cali": int(bool(flow_kalibrieren)),
        "layer_inspect": 0,
        "vibration_cali": 0,
    }}


def einfacher_befehl(cmd):
    return {"print": {"sequence_id": "0", "command": cmd}}


PUSHALL = {"pushing": {"sequence_id": "0", "command": "pushall"}}


# ----------------------------------------------------------------------------------------------------------- Zustand
class Drucker:
    """hält die MQTT-Verbindung, sammelt den Status (Bambu schickt zum Teil nur Änderungen) und sendet Befehle"""

    FELDER = ("gcode_state", "mc_percent", "mc_remaining_time", "layer_num", "total_layer_num", "subtask_name",
              "print_error", "gcode_file", "mc_print_stage")

    def __init__(self, einst, log, port_mqtt=8883, port_ftps=990):
        self.einst, self.log = einst, log
        self.port_mqtt, self.port_ftps = port_mqtt, port_ftps
        self.client = None
        self.status = {}
        self.hms = []
        self.zuletzt = 0.0
        self.fehler = ""
        self._lock = threading.Lock()
        self._aus = False
        self._schl = None

    # --- Verbindung
    def _bei_nachricht(self, thema, nutzlast):
        try:
            d = json.loads(nutzlast.decode("utf-8", "replace"))
        except ValueError:
            return
        p = d.get("print") if isinstance(d, dict) else None
        if isinstance(p, dict):
            with self._lock:
                for k in self.FELDER:
                    if k in p:
                        self.status[k] = p[k]
                if isinstance(p.get("hms"), list):
                    self.hms = p["hms"][:20]
                if p.get("command") == "project_file" and p.get("result") not in (None, "success", "SUCCESS"):
                    self.fehler = "Drucker lehnt den Auftrag ab: %s" % (p.get("reason") or p.get("result"))
                self.zuletzt = time.time()

    def verbinden(self):
        e = self.einst
        fehlt = e.drucker_fehlt()
        if fehlt:
            raise DruckerFehler("Es fehlt: " + ", ".join(fehlt) + " (Einstellungen)")
        with self._lock:
            if self.client and self.client.verbunden:
                return
        sn = e.get("seriennummer")
        c = mqtt_mini.MqttClient(e.get("drucker_ip"), self.port_mqtt, BENUTZER, e.get("zugangscode"),
                                 "druckstudio-%d" % (os.getpid() % 100000), self._bei_nachricht)
        try:
            c.verbinden()
            c.abonnieren("device/%s/report" % sn)
            c.senden("device/%s/request" % sn, json.dumps(PUSHALL))
        except (OSError, mqtt_mini.MqttFehler) as ex:
            c.trennen()
            self.fehler = "Keine Verbindung zum Drucker: %s" % _ohne_code(str(ex), e.get("zugangscode"))
            raise DruckerFehler(self.fehler)
        with self._lock:
            self.client = c
            self.fehler = ""
        self.log.info("MQTT verbunden mit %s (Seriennummer %s)", e.get("drucker_ip"), sn)
        if not self._schl:
            self._schl = threading.Thread(target=self._wachen, daemon=True, name="drucker-wache")
            self._schl.start()

    def _wachen(self):
        """baut die Verbindung nach einem Abbruch wieder auf und holt alle 5 Min. den ganzen Status"""
        letzt_push = time.time()
        while not self._aus:
            time.sleep(5)
            c = self.client
            if c is None:
                continue
            if not c.verbunden:
                try:
                    self.client = None
                    self.verbinden()
                    letzt_push = time.time()
                except DruckerFehler:
                    time.sleep(10)
            elif time.time() - letzt_push > 300:
                try:
                    self.senden(PUSHALL)
                except DruckerFehler:
                    pass
                letzt_push = time.time()

    def trennen(self):
        self._aus = True
        if self.client:
            self.client.trennen()

    def neu_verbinden(self):
        """nach geänderten Einstellungen"""
        c, self.client = self.client, None
        if c:
            c.trennen()

    def senden(self, befehl):
        self.verbinden()
        try:
            self.client.senden("device/%s/request" % self.einst.get("seriennummer"), json.dumps(befehl))
        except (OSError, mqtt_mini.MqttFehler) as ex:
            raise DruckerFehler("Senden fehlgeschlagen: %s" % ex)
        if "print" in befehl:
            self.log.info("Befehl an den Drucker: %s", befehl["print"].get("command"))

    def zustand(self):
        with self._lock:
            d = dict(self.status)
            d["hms"] = list(self.hms)
            d["verbunden"] = bool(self.client and self.client.verbunden)
            d["alter_s"] = round(time.time() - self.zuletzt, 1) if self.zuletzt else None
            d["fehler"] = self.fehler
        return d

    # --- Drucken
    def drucken(self, datei_lokal, platte_gcode, name, filamente=1, fortschritt=None):
        e = self.einst
        self.verbinden()                                    # zuerst prüfen, ob der Drucker antwortet
        ziel = _dateiname(name) + ".gcode.3mf"
        self.log.info("Upload %s an %s", ziel, e.get("drucker_ip"))
        ftps_hochladen(e.get("drucker_ip"), e.get("zugangscode"), datei_lokal, ziel, port=self.port_ftps,
                       fortschritt=fortschritt)
        zuo = ams_zuordnung(e.get("ams_zuordnung"), filamente) if e.get("ams_verwenden") else []
        self.fehler = ""
        self.senden(project_file_befehl(ziel, platte_gcode, name, e.get("ams_verwenden"), zuo, e.get("bett_nivellieren"),
                                        e.get("flow_kalibrieren"), e.get("zeitraffer")))
        return ziel


def ams_zuordnung(text, filamente):
    text = (text or "").strip()
    if not text:
        return list(range(max(1, int(filamente or 1))))
    try:
        return [int(x) for x in text.replace(";", ",").split(",") if x.strip()]
    except ValueError:
        raise DruckerFehler("AMS-Zuordnung ungültig (Zahlen durch Komma, z. B. «0,1»)")


def _dateiname(name):
    """nur ASCII für die Speicherkarte des Druckers (ä -> ae …)"""
    name = name or "druck"
    for a, b in (("ä", "ae"), ("ö", "oe"), ("ü", "ue"), ("Ä", "Ae"), ("Ö", "Oe"), ("Ü", "Ue"), ("é", "e"), ("è", "e"), ("à", "a")):
        name = name.replace(a, b)
    s = "".join(c if (c.isascii() and c.isalnum()) or c in "-_" else "_" for c in name)
    return (s.strip("_") or "druck")[:60]


def erreichbar(host, port, zeit=3):
    try:
        socket.create_connection((host, port), timeout=zeit).close()
        return True
    except OSError:
        return False
