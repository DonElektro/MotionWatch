"""Kleiner MQTT-3.1.1-Client (nur Standardbibliothek) für den Bambu-Drucker im LAN.

Warum kein paho-mqtt: DruckStudio soll unter Windows ohne Zusatzpakete laufen und sich mit PyInstaller einfach packen
lassen. Gebraucht wird nur: CONNECT (Benutzer/Passwort), SUBSCRIBE (QoS 0), PUBLISH (QoS 0), PINGREQ, DISCONNECT.
Der Drucker nutzt TLS auf Port 8883 mit einem eigenen (selbst signierten) Zertifikat - darum ohne Zertifikatsprüfung.

Das Passwort (Zugangscode) wird nie protokolliert und nie in Fehlermeldungen übernommen.
"""
import socket
import ssl
import struct
import threading
import time


class MqttFehler(Exception):
    pass


def _laenge(n):
    out = bytearray()
    while True:
        b = n % 128
        n //= 128
        if n:
            b |= 0x80
        out.append(b)
        if not n:
            return bytes(out)


def _text(s):
    b = s.encode("utf-8") if isinstance(s, str) else bytes(s)
    return struct.pack("!H", len(b)) + b


def paket(typ, inhalt):
    return bytes([typ]) + _laenge(len(inhalt)) + inhalt


def lese_paket(sock):
    """-> (typ, inhalt) oder None bei geschlossener Verbindung"""
    k = _genau(sock, 1)
    if k is None:
        return None
    mult, n = 1, 0
    for _ in range(4):
        b = _genau(sock, 1)
        if b is None:
            return None
        n += (b[0] & 0x7F) * mult
        if not b[0] & 0x80:
            break
        mult *= 128
    inhalt = _genau(sock, n) if n else b""
    if inhalt is None:
        return None
    return k[0], inhalt


def _genau(sock, n):
    buf = bytearray()
    while len(buf) < n:
        try:
            d = sock.recv(n - len(buf))
        except socket.timeout:
            raise
        except (OSError, ssl.SSLError):
            return None
        if not d:
            return None
        buf += d
    return bytes(buf)


def tls_kontext():
    ctx = ssl.create_default_context()
    ctx.check_hostname = False
    ctx.verify_mode = ssl.CERT_NONE              # Drucker hat ein selbst signiertes Zertifikat (nur im eigenen LAN)
    return ctx


class MqttClient:
    def __init__(self, host, port, benutzer, passwort, client_id, bei_nachricht=None, tls=True, keepalive=30, zeitlimit=10):
        self.host, self.port = host, int(port)
        self._benutzer, self._passwort = benutzer, passwort
        self.client_id = client_id
        self.bei_nachricht = bei_nachricht
        self.tls, self.keepalive, self.zeitlimit = tls, keepalive, zeitlimit
        self.sock = None
        self._lock = threading.Lock()
        self._pid = 0
        self.verbunden = False
        self._faden = None
        self._letzt = 0.0

    def verbinden(self):
        roh = socket.create_connection((self.host, self.port), timeout=self.zeitlimit)
        try:
            s = tls_kontext().wrap_socket(roh, server_hostname=self.host) if self.tls else roh
        except Exception:
            roh.close()
            raise
        flags = 0x02 | 0x80 | 0x40
        var = _text("MQTT") + bytes([4, flags]) + struct.pack("!H", self.keepalive)
        nutz = _text(self.client_id) + _text(self._benutzer) + _text(self._passwort)
        s.sendall(paket(0x10, var + nutz))
        s.settimeout(self.zeitlimit)
        p = lese_paket(s)
        if not p or p[0] != 0x20 or len(p[1]) < 2:
            s.close()
            raise MqttFehler("keine Antwort vom Drucker (CONNACK fehlt)")
        if p[1][1] != 0:
            s.close()
            raise MqttFehler({4: "Zugangscode falsch (Benutzer/Passwort abgelehnt)", 5: "nicht berechtigt"}.get(
                p[1][1], "Verbindung abgelehnt (Code %d)" % p[1][1]))
        s.settimeout(1.0)
        self.sock = s
        self.verbunden = True
        self._letzt = time.time()
        self._faden = threading.Thread(target=self._lesen, daemon=True, name="mqtt-lesen")
        self._faden.start()

    def _senden(self, daten):
        with self._lock:
            if not self.sock:
                raise MqttFehler("nicht verbunden")
            self.sock.sendall(daten)
            self._letzt = time.time()

    def abonnieren(self, thema):
        self._pid = self._pid % 65535 + 1
        self._senden(paket(0x82, struct.pack("!H", self._pid) + _text(thema) + b"\x00"))

    def senden(self, thema, nutzlast):
        if isinstance(nutzlast, str):
            nutzlast = nutzlast.encode("utf-8")
        self._senden(paket(0x30, _text(thema) + nutzlast))

    def _lesen(self):
        while self.verbunden:
            if time.time() - self._letzt > self.keepalive / 2:
                try:
                    self._senden(b"\xc0\x00")
                except Exception:
                    break
            try:
                p = lese_paket(self.sock)
            except socket.timeout:
                continue
            except Exception:
                p = None
            if p is None:
                break
            typ, inhalt = p
            if typ & 0xF0 == 0x30:
                n = struct.unpack("!H", inhalt[:2])[0]
                thema = inhalt[2:2 + n].decode("utf-8", "replace")
                rest = inhalt[2 + n:]
                if (typ >> 1) & 0x03:                 # QoS 1/2: Paket-Nummer überspringen (wir abonnieren nur QoS 0)
                    rest = rest[2:]
                if self.bei_nachricht:
                    try:
                        self.bei_nachricht(thema, rest)
                    except Exception:
                        pass
        self.verbunden = False

    def trennen(self):
        was = self.verbunden
        self.verbunden = False
        try:
            if was and self.sock:
                with self._lock:
                    self.sock.sendall(b"\xe0\x00")
        except Exception:
            pass
        try:
            if self.sock:
                self.sock.close()
        except Exception:
            pass
        self.sock = None
