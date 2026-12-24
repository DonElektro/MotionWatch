#!/usr/bin/env python3
"""Den Tresor von MoveEye ohne MoveEye öffnen (Notfall-Werkzeug zur Sicherungsdatei moveeye_tresor_….tar).

  pip install cryptography
  python3 tresor_oeffnen.py moveeye_tresor_2026-12-24_0900.tar                  # fragt nach dem Passwort, zeigt die Liste
  python3 tresor_oeffnen.py SICHERUNG.tar --code                                # fragt nach dem Notfall-Code vom Papier
  python3 tresor_oeffnen.py SICHERUNG.tar --ziel ORDNER                         # entschlüsselt alles in diesen (neuen) Ordner
  python3 tresor_oeffnen.py ORDNER_tresor [--ziel ORDNER]                       # direkt der Ordner «tresor» vom Laufwerk

Passwort und Code werden nur abgefragt, nie als Argument angenommen (sonst stünden sie im Verlauf der Eingaben).
Nur lesen: Die Sicherung wird nie verändert. Was im Zielordner liegt, ist NICHT mehr verschlüsselt.
Das Format steht in docs/tresor/FORMAT.md. Dieses Programm braucht keine Datei von MoveEye.
"""
import argparse
import getpass
import hashlib
import hmac
import json
import os
import re
import struct
import sys
import tarfile
import time
import unicodedata

STUECK, TAG, KOPF = 1024 * 1024, 16, 56
ALPH = "0123456789ABCDEFGHJKMNPQRSTVWXYZ"
ID = re.compile(r"^[0-9a-f]{32}$")


class Fehler(Exception):
    pass


def aesgcm(key):
    try:
        from cryptography.hazmat.primitives.ciphers.aead import AESGCM
    except ImportError:
        raise Fehler("Das Paket «cryptography» fehlt: pip install cryptography")
    return AESGCM(key)


def code_sauber(s):
    s = "".join(c for c in unicodedata.normalize("NFKC", s).upper() if c.isalnum()).translate(str.maketrans("OIL", "011"))
    h = int.from_bytes(hashlib.sha256(b"MoveEye-Notfall|" + s[:26].encode()).digest()[:2], "big")
    if len(s) != 28 or any(c not in ALPH for c in s) or ALPH[(h >> 5) & 31] + ALPH[h & 31] != s[26:]:
        raise Fehler("Im Notfall-Code ist ein Tippfehler - bitte mit dem Papier vergleichen.")
    return s


class Quelle:
    """liest aus der .tar oder aus dem Ordner «tresor»"""
    def __init__(self, pfad):
        self.pfad, self.tar, self.teile = pfad, None, {}
        if os.path.isdir(pfad):
            for n in ("tresor.json", "liste.mwt"):
                self.teile[n] = os.path.join(pfad, n)
            f = os.path.join(pfad, "f")
            for n in os.listdir(f) if os.path.isdir(f) else ():
                if n.endswith(".mwt") and ID.match(n[:-4]):
                    self.teile["f/" + n] = os.path.join(f, n)
        else:
            try:
                self.tar = tarfile.open(pfad, "r:")
                self.teile = {m.name: m for m in self.tar if m.isreg()}
            except (OSError, tarfile.TarError) as e:
                raise Fehler("Das ist keine Sicherungsdatei des Tresors (%s)." % type(e).__name__)

    def auf(self, name):
        if name not in self.teile:
            raise Fehler("In der Sicherung fehlt: " + name)
        x = self.teile[name]
        return (self.tar.extractfile(x), x.size) if self.tar else (open(x, "rb"), os.path.getsize(x))


def schluessel(kopf, art, geheim):
    w = kopf[art]
    if not all(isinstance(w[x], int) for x in "nrp") or not 1 << 14 <= w["n"] or not 1 <= w["r"] <= 8 or w["p"] != 1 or 128 * w["n"] * w["r"] > 128 << 20:
        raise Fehler("Die Sicherung ist beschädigt (Schlüssel-Werte).")      # (mehr verlangt MoveEye nie: sonst könnte eine präparierte Datei den Speicher füllen)
    kek = hashlib.scrypt(geheim, salt=bytes.fromhex(w["salt"]), n=w["n"], r=w["r"], p=w["p"], maxmem=128 * w["n"] * w["r"] + (64 << 20), dklen=32)
    aad = "MoveEye-Tresor/1|%s|%s|%d|%d|%d|%s" % (kopf["id"], art, w["n"], w["r"], w["p"], w["salt"])
    try:
        return aesgcm(kek).decrypt(bytes.fromhex(w["nonce"]), bytes.fromhex(w["key"]), aad.encode())
    except Exception:
        raise Fehler("Falsches Passwort oder falscher Code.")


def stuecke(f, gesamt, mk, vid, art, fid=""):
    """die entschlüsselten Stücke; jede Änderung, Vertauschung oder Kürzung ist ein Fehler"""
    from cryptography.exceptions import InvalidTag
    k = f.read(KOPF)
    if len(k) != KOPF or k[:4] != b"MWT1" or k[4:5] != art or k[5] != 20 or (fid and k[8:24].hex() != fid):
        raise Fehler("Eine Datei ist beschädigt oder vertauscht.")
    prk = hmac.new(k[24:56], mk, hashlib.sha256).digest()
    info = b"MoveEye-Tresor/1 Datei|" + bytes.fromhex(vid) + k[4:5] + k[8:24]
    g, rest, n = aesgcm(hmac.new(prk, info + b"\x01", hashlib.sha256).digest()), gesamt - KOPF, 0
    while True:
        z = min(rest, STUECK + TAG)
        c = f.read(z)
        if z < TAG or len(c) != z:
            raise Fehler("Eine Datei ist abgeschnitten.")
        rest -= z
        nonce = bytes(7) + struct.pack(">IB", n, 1 if rest == 0 else 0)
        try:
            yield g.decrypt(nonce, c, k + nonce)
        except InvalidTag:
            raise Fehler("Eine Datei ist beschädigt oder verändert.")
        if rest == 0:
            return
        n += 1


def oeffnen(pfad, geheim, art):
    q = Quelle(pfad)
    f, _z = q.auf("tresor.json")
    kopf = json.loads(f.read(65536).decode("utf-8"))
    if kopf.get("app") != "MoveEye-Tresor" or kopf.get("v") != 1:
        raise Fehler("Unbekannte Fassung des Tresors - es braucht ein neueres tresor_oeffnen.py.")
    mk = schluessel(kopf, art, geheim)
    f, z = q.auf("liste.mwt")
    liste = json.loads(b"".join(stuecke(f, z, mk, kopf["id"], b"L")).decode("utf-8"))
    return q, kopf["id"], mk, liste


def kurz(s, n):
    """höchstens n Bytes in UTF-8, nie mitten in einem Zeichen (Dateisysteme erlauben 255 Bytes, nicht Zeichen)"""
    return s.encode("utf-8", "ignore")[:n].decode("utf-8", "ignore")


def name_frei(ordner, name):
    """ein Name, der nie aus dem Ordner führt und nichts überschreibt"""
    name = re.sub(r'[<>:"/\\|?*\x00-\x1f]', "_", name).strip(". ") or "ohne_Namen"
    st, end = os.path.splitext(name)
    end = kurz(end, 40)
    st = kurz(st, 180 - len(end.encode("utf-8")))
    p, i = os.path.join(ordner, st + end), 2
    while os.path.exists(p):
        p, i = os.path.join(ordner, "%s_%d%s" % (st, i, end)), i + 1
    return p


def auspacken(q, vid, mk, liste, ziel):
    if os.path.exists(ziel) and os.listdir(ziel):
        raise Fehler("Der Zielordner ist nicht leer.")
    os.makedirs(ziel, mode=0o700, exist_ok=True)
    schlecht, n = [], 0

    def neu(p):
        return os.fdopen(os.open(p, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600), "wb")

    def weg(p):                                              # keine halbe Datei
        try:
            os.remove(p)
        except OSError:
            pass

    def grund(x):
        return (x.strerror or type(x).__name__) if isinstance(x, OSError) else str(x)
    alle = [(e, "Papierkorb" if e.get("del") else "Dateien") for e in liste["items"] if e["k"] == "file"]
    alle += [(dict(s, n="moveeye_einstellungen_%s.json" % time.strftime("%Y%m%d_%H%M%S", time.localtime(s["t"]))), "MoveEye gesichert") for s in liste["snaps"]]
    for e, unter in alle:
        p = ""
        try:
            d = os.path.join(ziel, unter)
            os.makedirs(d, mode=0o700, exist_ok=True)
            p = name_frei(d, e["n"])
            f, z = q.auf("f/%s.mwt" % e["id"])
            with neu(p) as o:
                for c in stuecke(f, z, mk, vid, b"F", e["id"]):
                    o.write(c)
            n += 1
        except (Fehler, OSError) as x:                       # (ein Eintrag geht nicht: die anderen trotzdem, am Schluss steht, welcher fehlt)
            weg(p)
            schlecht.append("%s: %s" % (e["n"], grund(x)))
    zugang = []
    for e in liste["items"]:
        wo = " (Papierkorb)" if e.get("del") else ""
        if e["k"] == "note":
            p = ""
            try:
                d = os.path.join(ziel, "Notizen")
                os.makedirs(d, mode=0o700, exist_ok=True)
                p = name_frei(d, e["n"] + ".txt")
                with neu(p) as o:
                    o.write(e.get("x", "").encode("utf-8"))
                n += 1
            except OSError as x:
                weg(p)
                schlecht.append("%s: %s" % (e["n"], grund(x)))
        elif e["k"] == "login":
            zugang.append("%s%s\n  Benutzer: %s\n  Passwort: %s\n  Adresse:  %s\n  Notiz:    %s\n" % (e["n"], wo, e.get("u", ""), e.get("p", ""), e.get("url", ""), e.get("x", "")))
    if zugang:
        try:
            with neu(os.path.join(ziel, "Zugaenge.txt")) as o:
                o.write("\n".join(zugang).encode("utf-8"))
            n += len(zugang)
        except OSError as x:
            schlecht.append("Zugaenge.txt (%d Zugänge): %s" % (len(zugang), grund(x)))
    return n, schlecht


def main():
    ap = argparse.ArgumentParser(description="Tresor von MoveEye ohne MoveEye öffnen")
    ap.add_argument("sicherung", help="moveeye_tresor_….tar oder der Ordner «tresor»")
    ap.add_argument("--code", action="store_true", help="mit dem Notfall-Code vom Papier statt mit dem Passwort")
    ap.add_argument("--ziel", help="alles entschlüsselt in diesen neuen Ordner schreiben")
    a = ap.parse_args()
    try:
        frage = "Notfall-Code: " if a.code else "Passwort: "
        s = getpass.getpass(frage) if sys.stdin.isatty() else sys.stdin.readline().rstrip("\r\n")
        geheim = b"nf|" + code_sauber(s).encode() if a.code else b"pw|" + unicodedata.normalize("NFC", s).encode("utf-8")
        q, vid, mk, liste = oeffnen(a.sicherung, geheim, "nf" if a.code else "pw")
        if not a.ziel:
            for e in liste["items"]:
                print("%-8s %s%s" % ({"file": "Datei", "note": "Notiz", "login": "Zugang"}.get(e["k"], e["k"]), e["n"], "  (Papierkorb)" if e.get("del") else ""))
            print("%d Einträge, %d gesicherte Einstellungen. Entschlüsseln: --ziel ORDNER" % (len(liste["items"]), len(liste["snaps"])))
            return 0
        n, schlecht = auspacken(q, vid, mk, liste, a.ziel)
        print("%d Einträge entschlüsselt nach: %s (dort NICHT mehr verschlüsselt)" % (n, a.ziel))
        for x in schlecht:
            print("FEHLER " + x)
        return 1 if schlecht else 0
    except Fehler as e:
        print(str(e), file=sys.stderr)
        return 1


if __name__ == "__main__":
    sys.exit(main())
