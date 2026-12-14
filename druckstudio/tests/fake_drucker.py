"""Nachgestellter Bambu-Drucker (nur für Tests): MQTT über TLS (wie Port 8883) und FTPS mit implizitem TLS (wie Port 990)
auf freien lokalen Ports. Benutzer «bblp», Passwort = Zugangscode. Merkt sich hochgeladene Dateien und empfangene Befehle.
"""
import json
import os
import socket
import ssl
import struct
import subprocess
import sys
import tempfile
import threading
import time

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from ds import mqtt_mini  # noqa: E402


def zertifikat(ordner):
    """selbst signiertes Zertifikat wie beim echten Drucker -> (cert, key)"""
    c, k = os.path.join(ordner, "cert.pem"), os.path.join(ordner, "key.pem")
    try:
        import datetime
        from cryptography import x509
        from cryptography.hazmat.primitives import hashes, serialization
        from cryptography.hazmat.primitives.asymmetric import ec
        from cryptography.x509.oid import NameOID
        key = ec.generate_private_key(ec.SECP256R1())
        name = x509.Name([x509.NameAttribute(NameOID.COMMON_NAME, "FAKEX2D")])
        jetzt = datetime.datetime.now(datetime.timezone.utc)
        cert = (x509.CertificateBuilder().subject_name(name).issuer_name(name).public_key(key.public_key())
                .serial_number(x509.random_serial_number()).not_valid_before(jetzt - datetime.timedelta(days=1))
                .not_valid_after(jetzt + datetime.timedelta(days=2)).sign(key, hashes.SHA256()))
        with open(c, "wb") as f:
            f.write(cert.public_bytes(serialization.Encoding.PEM))
        with open(k, "wb") as f:
            f.write(key.private_bytes(serialization.Encoding.PEM, serialization.PrivateFormat.PKCS8,
                                      serialization.NoEncryption()))
    except ImportError:
        subprocess.run(["openssl", "req", "-x509", "-newkey", "rsa:2048", "-nodes", "-keyout", k, "-out", c, "-days", "2",
                        "-subj", "/CN=FAKEX2D"], check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    return c, k


def freier_port():
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    p = s.getsockname()[1]
    s.close()
    return p


class FakeDrucker:
    def __init__(self, seriennummer, zugangscode):
        self.sn, self.code = seriennummer, zugangscode
        self.ordner = tempfile.mkdtemp(prefix="fake_h2d_")
        cert, key = zertifikat(self.ordner)
        self.ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
        self.ctx.load_cert_chain(cert, key)
        self.dateien = {}
        self.befehle = []                  # empfangene JSON-Befehle
        self.anmeldungen = []              # (dienst, ok)
        self.zustand = {"gcode_state": "IDLE", "mc_percent": 0, "mc_remaining_time": 0}
        self._clients = []
        self._lock = threading.Lock()
        self.mqtt_port, self.ftps_port = freier_port(), freier_port()
        for port, ziel in ((self.mqtt_port, self._mqtt), (self.ftps_port, self._ftps)):
            s = socket.socket()
            s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
            s.bind(("127.0.0.1", port))
            s.listen(8)
            threading.Thread(target=self._annehmen, args=(s, ziel), daemon=True).start()

    def _annehmen(self, s, ziel):
        while True:
            c, _ = s.accept()
            threading.Thread(target=self._sicher, args=(ziel, c), daemon=True).start()

    def _sicher(self, ziel, c):
        try:
            ziel(self.ctx.wrap_socket(c, server_side=True))
        except Exception:
            pass

    # ------------------------------------------------------------------------------------------------------------ MQTT
    def _mqtt(self, s):
        p = mqtt_mini.lese_paket(s)
        if not p or p[0] != 0x10:
            return
        d = p[1]
        o = 2 + struct.unpack("!H", d[:2])[0] + 1          # Protokollname + Stufe
        flags = d[o]
        o += 3
        felder = []
        while o < len(d):
            n = struct.unpack("!H", d[o:o + 2])[0]
            felder.append(d[o + 2:o + 2 + n].decode())
            o += 2 + n
        ok = flags & 0xC0 == 0xC0 and len(felder) >= 3 and felder[1] == "bblp" and felder[2] == self.code
        self.anmeldungen.append(("mqtt", ok))
        s.sendall(mqtt_mini.paket(0x20, b"\x00" + (b"\x00" if ok else b"\x04")))
        if not ok:
            s.close()
            return
        with self._lock:
            self._clients.append(s)
        while True:
            p = mqtt_mini.lese_paket(s)
            if p is None:
                break
            typ, inhalt = p
            if typ == 0x82:
                s.sendall(mqtt_mini.paket(0x90, inhalt[:2] + b"\x00"))
            elif typ == 0xC0:
                s.sendall(b"\xd0\x00")
            elif typ & 0xF0 == 0x30:
                n = struct.unpack("!H", inhalt[:2])[0]
                thema = inhalt[2:2 + n].decode()
                if thema == "device/%s/request" % self.sn:
                    self._befehl(json.loads(inhalt[2 + n:].decode()))
            elif typ == 0xE0:
                break
        with self._lock:
            if s in self._clients:
                self._clients.remove(s)

    def _befehl(self, b):
        self.befehle.append(b)
        p = b.get("print") or {}
        c = p.get("command") or (b.get("pushing") or {}).get("command")
        if c == "project_file":
            ok = p.get("file") in self.dateien
            self.zustand.update(gcode_state="RUNNING" if ok else "FAILED", mc_percent=7, mc_remaining_time=55,
                                subtask_name=p.get("subtask_name"), layer_num=3, total_layer_num=120)
            self.melden({"print": {"command": "project_file", "result": "success" if ok else "failed",
                                   "reason": "" if ok else "file not found"}})
        elif c == "pause":
            self.zustand["gcode_state"] = "PAUSE"
        elif c == "resume":
            self.zustand["gcode_state"] = "RUNNING"
        elif c == "stop":
            self.zustand.update(gcode_state="FAILED", print_error=50348044)
        self.melden({"print": dict(self.zustand, command="push_status")})

    def melden(self, d):
        nutz = json.dumps(d).encode()
        pk = mqtt_mini.paket(0x30, mqtt_mini._text("device/%s/report" % self.sn) + nutz)
        with self._lock:
            for c in list(self._clients):
                try:
                    c.sendall(pk)
                except OSError:
                    pass

    def befehle_mit(self, cmd):
        return [b["print"] for b in self.befehle if (b.get("print") or {}).get("command") == cmd]

    # ------------------------------------------------------------------------------------------------------------ FTPS
    def _ftps(self, s):
        f = s.makefile("rb")

        def antw(t):
            s.sendall((t + "\r\n").encode())
        antw("220 Fake X2D FTPS")
        benutzer, angemeldet, pasv = "", False, None
        while True:
            z = f.readline()
            if not z:
                break
            z = z.decode().strip()
            cmd, _, arg = z.partition(" ")
            cmd = cmd.upper()
            if cmd == "USER":
                benutzer = arg
                antw("331 Passwort")
            elif cmd == "PASS":
                angemeldet = benutzer == "bblp" and arg == self.code
                self.anmeldungen.append(("ftps", angemeldet))
                antw("230 OK" if angemeldet else "530 Login incorrect")
            elif not angemeldet and cmd not in ("QUIT",):
                antw("530 Bitte anmelden")
            elif cmd in ("PBSZ", "PROT", "TYPE"):
                antw("200 OK")
            elif cmd == "PASV":
                pasv = socket.socket()
                pasv.bind(("127.0.0.1", 0))
                pasv.listen(1)
                p = pasv.getsockname()[1]
                antw("227 Entering Passive Mode (127,0,0,1,%d,%d)" % (p // 256, p % 256))
            elif cmd == "STOR" and pasv:
                antw("150 Bereit")
                d, _ = pasv.accept()
                d = self.ctx.wrap_socket(d, server_side=True)
                daten = bytearray()
                while True:
                    try:
                        b = d.recv(65536)
                    except (ssl.SSLError, OSError):
                        break
                    if not b:
                        break
                    daten += b
                try:
                    d.unwrap()
                except (ssl.SSLError, OSError, ValueError):
                    pass
                d.close()
                pasv.close()
                pasv = None
                self.dateien[arg] = bytes(daten)
                antw("226 Fertig")
            elif cmd == "QUIT":
                antw("221 Tschüss")
                break
            else:
                antw("502 Nicht unterstützt")
        s.close()


if __name__ == "__main__":                       # von Hand: python fake_drucker.py SN CODE
    fd = FakeDrucker(sys.argv[1] if len(sys.argv) > 1 else "SN1", sys.argv[2] if len(sys.argv) > 2 else "12345678")
    print("MQTT-Port %d, FTPS-Port %d" % (fd.mqtt_port, fd.ftps_port), flush=True)
    while True:
        time.sleep(60)
