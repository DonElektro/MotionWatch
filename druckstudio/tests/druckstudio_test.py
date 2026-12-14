#!/usr/bin/env python3
"""Tests für DruckStudio unter Linux - ohne echtes Windows, ohne echtes Bambu Studio, ohne echten X2D.

  python3 druckstudio/tests/druckstudio_test.py        (im CI: Zeile in werkzeuge/ci_tests.txt)

Geprüft: STL/3MF lesen, Modell in die Vorlage setzen, G-Code-Prüfung (ungültige T-Befehle -> Abbruch), ganze Kette über die
lokale API mit nachgestelltem Bambu Studio (fake_bambu_studio.py) und nachgestelltem Drucker (fake_drucker.py: MQTT/TLS und
FTPS/implizites TLS): Werkstatt-Auftrag ohne automatisches Drucken, Slicen, Vorschau, Drucken nur mit Bestätigung, Status,
Pause / Abbrechen, Schutz der API (Kopfzeile, Host), falscher Zugangscode, und: der Zugangscode erscheint nie in Antworten,
Protokoll oder Konsole.
"""
import base64
import io
import json
import os
import shutil
import struct
import subprocess
import sys
import tempfile
import time
import urllib.error
import urllib.request
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
DS = os.path.dirname(HIER)
sys.path.insert(0, DS)
sys.path.insert(0, HIER)

from ds import modell3mf as m3  # noqa: E402
from ds import platte as pl  # noqa: E402
import fake_drucker  # noqa: E402

CODE = "GEHEIM-7f3a-91xq"
FALSCH = "FALSCH-code-5521"
SN = "0948TESTX2D0001"
fehler = []
antworten = []                     # jeder Antworttext (für die Prüfung «Zugangscode nie sichtbar»)


def pruefe(bed, text):
    print(("  ok    " if bed else "  FEHLER ") + text, flush=True)
    if not bed:
        fehler.append(text)


# ------------------------------------------------------------------------------------------------------- Testdateien
def wuerfel_stl(binaer=True, a=10.0, b=None, c=None):
    b, c = b or a, c or a
    v = [(0, 0, 0), (a, 0, 0), (a, b, 0), (0, b, 0), (0, 0, c), (a, 0, c), (a, b, c), (0, b, c)]
    f = [(0, 2, 1), (0, 3, 2), (4, 5, 6), (4, 6, 7), (0, 1, 5), (0, 5, 4), (1, 2, 6), (1, 6, 5), (2, 3, 7), (2, 7, 6),
         (3, 0, 4), (3, 4, 7)]
    if binaer:
        out = bytearray(b"\0" * 80) + struct.pack("<I", len(f))
        for t in f:
            out += struct.pack("<3f", 0, 0, 0)
            for i in t:
                out += struct.pack("<3f", *v[i])
            out += b"\0\0"
        return bytes(out)
    zeilen = ["solid w"]
    for t in f:
        zeilen += ["facet normal 0 0 0", "outer loop"] + ["vertex %g %g %g" % v[i] for i in t] + ["endloop", "endfacet"]
    return ("\n".join(zeilen + ["endsolid w"]) + "\n").encode()


def vorlage(mit_objekt=False):
    """kleine X2D-Projekt-Vorlage wie aus Bambu Studio (leere Platte)"""
    ps = {"printer_model": "Bambu Lab X2D", "nozzle_diameter": ["0.4", "0.4"],
          "printable_area": ["0x0", "256x0", "256x256", "0x256"], "printable_height": "260", "filament_settings_id": ["Bambu PLA Basic", "Bambu PETG"]}
    obj = ('<object id="1" type="model"><mesh><vertices><vertex x="0" y="0" z="0"/><vertex x="1" y="0" z="0"/>'
           '<vertex x="0" y="1" z="0"/><vertex x="0" y="0" z="1"/></vertices><triangles><triangle v1="0" v2="1" v3="2"/>'
           '<triangle v1="0" v2="1" v3="3"/><triangle v1="0" v2="2" v3="3"/><triangle v1="1" v2="2" v3="3"/></triangles>'
           '</mesh></object>') if mit_objekt else ""
    item = '<item objectid="1" transform="1 0 0 0 1 0 0 0 1 100 100 0"/>' if mit_objekt else ""
    modell = ('<?xml version="1.0" encoding="UTF-8"?>\n<model unit="millimeter" xml:lang="en-US" '
              'xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02" '
              'xmlns:BambuStudio="http://schemas.bambulab.com/package/2021"><metadata name="Application">BambuStudio-02.04.00.70'
              '</metadata><resources>%s</resources><build>%s</build></model>' % (obj, item))
    if not mit_objekt:
        modell = modell.replace("<build></build>", "<build/>")
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("[Content_Types].xml", "<Types/>")
        z.writestr("3D/3dmodel.model", modell)
        z.writestr("Metadata/project_settings.config", json.dumps(ps))
        z.writestr("Metadata/model_settings.config", '<?xml version="1.0"?>\n<config><plate><metadata key="plater_id" '
                   'value="1"/></plate></config>')
        z.writestr("Metadata/plate_1.gcode", "alt")       # altes Slice-Ergebnis: darf nicht mitkommen
    return b.getvalue()


def gcode_3mf(zeilen):
    b = io.BytesIO()
    with zipfile.ZipFile(b, "w") as z:
        z.writestr("Metadata/plate_1.gcode", "\n".join(["; kopf", "G28", "G1 X1"] + zeilen) + "\n")
    return b.getvalue()


# ---------------------------------------------------------------------------------------------------------- Einheiten
def teil_einheiten():
    print("Einheiten")
    pk, tr = m3.stl_lesen(wuerfel_stl(True))
    pruefe(len(pk) == 8 and len(tr) == 12, "binäre STL: 8 Punkte, 12 Dreiecke")
    pk, tr = m3.stl_lesen(wuerfel_stl(False))
    pruefe(len(pk) == 8 and len(tr) == 12, "ASCII-STL: 8 Punkte, 12 Dreiecke")
    try:
        m3.stl_lesen(b"kein stl" * 20)
        pruefe(False, "kaputte STL wird abgelehnt")
    except m3.ModellFehler:
        pruefe(True, "kaputte STL wird abgelehnt")
    v = vorlage()
    info = m3.vorlage_info(v)
    pruefe(info["drucker"] == "Bambu Lab X2D" and info["duesen"] == 2 and info["bett"] == (256.0, 256.0) and info["objekte"] == 0,
           "Vorlage lesen: X2D, 2 Düsen, Bett 256×256, leer")
    neu = m3.modell_einsetzen(v, [m3.stl_lesen(wuerfel_stl())], menge=3, name="Würfel <A>")
    with zipfile.ZipFile(io.BytesIO(neu)) as z:
        modell = z.read("3D/3dmodel.model").decode()
        ms = z.read("Metadata/model_settings.config").decode()
        namen = z.namelist()
    pruefe(modell.count("<item ") == 3 and modell.count("<object ") == 1, "Modell eingesetzt: 1 Objekt, Menge 3 = 3 Teile")
    pruefe("Metadata/project_settings.config" in namen and "Metadata/plate_1.gcode" not in namen,
           "Einstellungen der Vorlage bleiben, altes Slice-Ergebnis fällt weg")
    pruefe('key="extruder" value="1"' in ms and "W&#252;rfel" not in ms and "Würfel &lt;A&gt;" in ms,
           "model_settings: Extruder 1, Name sauber maskiert")
    pruefe(" 128.000 0" in modell, "Teile in der Mitte des Betts (X2D 256 × 256)")
    pruefe(len(m3.netze_aus_3mf(neu)) == 3, "eigene 3MF wieder lesbar: je Teil auf der Platte ein Netz")
    pruefe(m3.ist_bambu_projekt(v) and not m3.ist_bambu_projekt(b"xx"), "Bambu-Projekt erkannt")
    # G-Code-Prüfung
    pruefe(m3.gcode_pruefen(gcode_3mf(["M620 S0A", "T0", "T1", "T255", "T1000", "M621 S0A"]), "Metadata/plate_1.gcode", 2) == [],
           "gültiger G-Code (T0, T1, T255, T1000) besteht")
    f = m3.gcode_pruefen(gcode_3mf(["T0", "T65535 ; kein Filament"]), "Metadata/plate_1.gcode", 2)
    pruefe(len(f) == 1 and "T65535" in f[0], "T65535 -> Abbruch")
    f = m3.gcode_pruefen(gcode_3mf(["M620 S65535A", "T0"]), "Metadata/plate_1.gcode", 2)
    pruefe(len(f) == 1, "M620 S65535A -> Abbruch")
    pruefe(m3.gcode_pruefen(gcode_3mf(["T-1"]), "Metadata/plate_1.gcode", 2) != [], "T-1 -> Abbruch")
    pruefe(m3.gcode_pruefen(gcode_3mf(["T4000"]), "Metadata/plate_1.gcode", 2) != [], "T4000 -> Abbruch")
    pruefe(m3.gcode_pruefen(gcode_3mf(["T4000"]), "Metadata/plate_1.gcode", 2, ["4000"]) == [], "T4000 mit Ausnahme erlaubt")
    pruefe(m3.gcode_pruefen(gcode_3mf(["; T65535 nur Kommentar", "G1 X1 ; T65535"]), "Metadata/plate_1.gcode", 2) == [],
           "T65535 im Kommentar stört nicht")
    pruefe(m3.gcode_pruefen(gcode_3mf(["TIMELAPSE_START"]), "Metadata/plate_1.gcode", 2) == [], "Wort mit T am Anfang ist kein T-Befehl")


def vorlage_x2d_echt():
    """Vorlage mit Druckbereich je Düse und Sperrfläche (TESTDATEN: Masse nach Datenblatt X2D, die Lage des schmaleren
    Bereichs ist angenommen - das echte X2D-Profil ist nicht geprüft)"""
    v = vorlage()
    b = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(v)) as zin, zipfile.ZipFile(b, "w") as z:
        for n in zin.namelist():
            d = zin.read(n)
            if n == "Metadata/project_settings.config":
                ps = json.loads(d)
                ps["extruder_printable_area"] = ["0x0,256x0,256x256,0x256", "20.5x0,256x0,256x256,20.5x256"]
                ps["bed_exclude_area"] = ["0x0,18x0,18x28,0x28"]
                ps["printable_height"] = "260"
                d = json.dumps(ps)
            z.writestr(n, d)
    return b.getvalue()


def teil_packung():
    print("Platte zusammenstellen (Verteilen)")
    info = m3.vorlage_info(vorlage_x2d_echt())
    pruefe(info["bereich"] == (20.5, 0.0, 256.0, 256.0) and info["ganz"] == (0.0, 0.0, 256.0, 256.0) and info["hoehe"] == 256.0
           and info["hoehe_ganz"] == 260.0, "X2D-Vorlage: Bereich beider Düsen 235,5 × 256 (Höhe 256), ganzes Bett 256 × 256 (Höhe 260)")
    pruefe(info["sperren"] == [(0.0, 0.0, 18.0, 28.0)], "Sperrfläche aus bed_exclude_area")
    info0 = m3.vorlage_info(vorlage())
    pruefe(info0["bereich"] == (0.0, 0.0, 256.0, 256.0), "Vorlage ohne Düsen-Bereiche: ganzes Bett")
    leer = io.BytesIO()
    with zipfile.ZipFile(leer, "w") as z:
        z.writestr("3D/3dmodel.model", "<model/>")
    i2 = m3.vorlage_info(leer.getvalue())
    pruefe(i2["bereich"] == (0.0, 0.0, 235.5, 256.0) and i2["ganz"] == (0.0, 0.0, 256.0, 256.0) and i2["hoehe"] == 256.0,
           "ohne Einstellungen: X2D-Standard 235,5 × 256 (beide Düsen), ganz 256 × 256")
    import random
    rnd = random.Random(7)
    st_ = [{"id": i, "name": "T%d" % i, "b": rnd.uniform(8, 110), "t": rnd.uniform(8, 90), "h": 20} for i in range(40)]
    e = pl.verteilen(st_, (20.5, 0, 256, 256), 5, 5, sperren=[(0, 0, 40, 30)], hoehe_max=256)
    n = sum(len(p) for p in e["platten"])
    pruefe(n == 40 and not e["zu_gross"] and pl.pruefen(e) == [], "40 Teile: alle verteilt, im Rand, ohne Überlappung, Sperrfläche frei (%d Platten)" % len(e["platten"]))
    flaeche = sum(s["b"] * s["t"] for s in st_)
    pruefe(len(e["platten"]) <= int(flaeche / (225.5 * 246)) + 2, "Packung dicht genug (%d Platten für %.0f cm²)" % (len(e["platten"]), flaeche / 100))
    e = pl.verteilen([{"id": 1, "name": "lang", "b": 230, "t": 40, "h": 10}], (20.5, 0, 256, 256), 5, 5)
    pruefe(e["platten"] and e["platten"][0][0]["gedreht"] and e["platten"][0][0]["b"] == 40 and pl.pruefen(e) == [],
           "zu breit, aber gedreht passend -> 90° gedreht")
    e = pl.verteilen([{"id": 1, "name": "lang", "b": 230, "t": 40, "h": 10}], (20.5, 0, 256, 256), 5, 5, drehen=False)
    pruefe(not e["platten"] and e["zu_gross"], "ohne Drehen: zu gross")
    e = pl.verteilen([{"id": 1, "name": "riesig", "b": 260, "t": 260, "h": 10}, {"id": 2, "name": "hoch", "b": 20, "t": 20, "h": 258},
                      {"id": 3, "name": "klein", "b": 20, "t": 20, "h": 10}], (20.5, 0, 256, 256), 5, 5, hoehe_max=256)
    pruefe(sorted(z["name"] for z in e["zu_gross"]) == ["hoch", "riesig"] and len(e["platten"]) == 1, "zu gross / zu hoch -> gemeldet, Rest verteilt")
    e = pl.verteilen([{"id": i, "name": "Deckel", "b": 120, "t": 100, "h": 10} for i in range(9)], (0, 0, 256, 256), 5, 5)
    pruefe([len(p) for p in e["platten"]] == [4, 4, 1] and pl.pruefen(e) == [], "9 Deckel 120 × 100 -> 3 Platten (4 + 4 + 1)")
    # Drehung im 3MF bleibt (Druckausrichtung): Quader 10 × 20 × 30, im 3MF um X gekippt -> liegt 10 × 30, Höhe 20
    quader = m3.platte_einsetzen(vorlage(), [m3.stl_lesen(wuerfel_stl(True, 10, 20, 30)) + ("Q",)], [{"netz": 0, "x": 100, "y": 100}])
    b_ = io.BytesIO()
    with zipfile.ZipFile(io.BytesIO(quader)) as zin, zipfile.ZipFile(b_, "w") as z:
        for nn in zin.namelist():
            d = zin.read(nn)
            if nn == "3D/3dmodel.model":
                d = d.replace(b'transform="1 0 0 0 1 0 0 0 1 100.000 100.000 0"', b'transform="1 0 0 0 0 1 0 -1 0 100 100 0"')
            z.writestr(nn, d)
    nz = m3.netze_aus_3mf(b_.getvalue())
    bb = m3.netz_masse(nz[0][0])
    pruefe(len(nz) == 1 and [round(x) for x in bb] == [10, 30, 20], "3MF-Lage wird übernommen (gekippt: 10 × 30 × 20)")
    gedreht = m3.platte_einsetzen(vorlage(), [m3.stl_lesen(wuerfel_stl(True, 10, 20, 30)) + ("Q",)],
                                  [{"netz": 0, "x": 50, "y": 60, "gedreht": True}, {"netz": 0, "x": 150, "y": 60}])
    with zipfile.ZipFile(io.BytesIO(gedreht)) as z:
        mod = z.read("3D/3dmodel.model").decode()
    pruefe('transform="0 1 0 -1 0 0 0 0 1 50.000 60.000 0"' in mod and mod.count("<object ") == 1 and mod.count("<item ") == 2,
           "Platte in die Vorlage: 1 Objekt, 2 Teile, eines 90° gedreht")
    bb = m3.netz_masse(m3.netze_aus_3mf(gedreht)[0][0])
    pruefe([round(x) for x in bb] == [20, 10, 30], "gedrehtes Teil liegt quer (20 × 10), Höhe bleibt 30")


# ------------------------------------------------------------------------------------------------------------- Kette
class Studio:
    def __init__(self, fd, tmp):
        self.port = fake_drucker.freier_port()
        self.daten = os.path.join(tmp, "daten")
        self.konsole = open(os.path.join(tmp, "konsole.txt"), "w+")
        env = dict(os.environ, FAKE_BAMBU_LOG=os.path.join(tmp, "bambu.log"), FAKE_BAMBU_MODUS=os.path.join(tmp, "modus"))
        self.p = subprocess.Popen([sys.executable, os.path.join(DS, "druckstudio.py"), "--port", str(self.port), "--daten",
                                   self.daten, "--kein-browser", "--kein-symbol", "--mqtt-port", str(fd.mqtt_port),
                                   "--ftps-port", str(fd.ftps_port)], stdout=self.konsole, stderr=subprocess.STDOUT, env=env)
        for _ in range(100):
            try:
                self.get("/api/info")
                return
            except OSError:
                time.sleep(0.1)
        raise SystemExit("DruckStudio startet nicht")

    def anfrage(self, pfad, daten=None, kopf=True, host=None, roh=None):
        url = "http://127.0.0.1:%d%s" % (self.port, pfad)
        k = {}
        if kopf:
            k["X-DruckStudio"] = "1"
        if host:
            k["Host"] = host
        body = roh if roh is not None else (json.dumps(daten).encode() if daten is not None else None)
        if body is not None:
            k.setdefault("Content-Type", "application/json")
        r = urllib.request.Request(url, data=body, headers=k, method="POST" if body is not None else "GET")
        try:
            with urllib.request.urlopen(r, timeout=20) as a:
                code, inhalt = a.status, a.read()
        except urllib.error.HTTPError as e:
            code, inhalt = e.code, e.read()
        antworten.append(inhalt.decode("utf-8", "replace"))
        try:
            return code, json.loads(inhalt)
        except ValueError:
            return code, inhalt

    def get(self, pfad, **k):
        return self.anfrage(pfad, **k)

    def post(self, pfad, d=None, **k):
        return self.anfrage(pfad, d if d is not None else {}, **k)

    def warten(self, aid, ziele, sek=30):
        for _ in range(sek * 10):
            a = self.get("/api/auftrag/" + aid)[1]["auftrag"]
            if a["status"] in ziele:
                return a
            time.sleep(0.1)
        return a

    def stopp(self):
        self.p.terminate()
        try:
            self.p.wait(10)
        except subprocess.TimeoutExpired:
            self.p.kill()
        self.konsole.seek(0)
        return self.konsole.read()


def teil_kette():
    print("Kette (API, nachgestelltes Bambu Studio und nachgestellter Drucker)")
    tmp = tempfile.mkdtemp(prefix="druckstudio_test_")
    modus = os.path.join(tmp, "modus")
    open(modus, "w").write("ok")
    vpfad = os.path.join(tmp, "X2D_Vorlage.3mf")
    open(vpfad, "wb").write(vorlage())
    fd = fake_drucker.FakeDrucker(SN, CODE)
    st = Studio(fd, tmp)
    try:
        # Schutz der API
        c, _ = st.post("/api/einstellungen", {"drucker_ip": "1.2.3.4"}, kopf=False)
        pruefe(c == 403, "POST ohne Kopfzeile X-DruckStudio -> 403")
        c, _ = st.get("/api/einstellungen", host="boese.example:5180")
        pruefe(c == 403, "fremder Host (DNS-Rebinding) -> 403")
        c, j = st.get("/")
        pruefe(c == 200 and b"DruckStudio" in j and "×".encode() in j, "Seite lädt (mit ×-Knopf)")
        # 0.2.2: Webseite von MoveEye (andere Adresse) nur, wenn sie in «MoveEye-Adresse» steht (CORS, nie «*»)
        MW = "http://raspberrypi.local:5000"

        def cors(methode, origin, extra=None):
            k = {"Origin": origin}
            k.update(extra or {})
            r = urllib.request.Request("http://127.0.0.1:%d/api/info" % st.port, headers=k, method=methode)
            try:
                with urllib.request.urlopen(r, timeout=10) as a_:
                    return a_.status, dict(a_.headers)
            except urllib.error.HTTPError as e:
                return e.code, dict(e.headers)
        c, h = cors("OPTIONS", MW, {"Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "content-type,x-druckstudio"})
        pruefe(c == 403 and "Access-Control-Allow-Origin" not in h, "CORS: MoveEye-Adresse nicht eingetragen -> Vorabfrage 403")
        c, h = cors("GET", MW)
        pruefe(c == 200 and "Access-Control-Allow-Origin" not in h, "CORS: ohne Eintrag keine Freigabe (Browser darf die Antwort nicht lesen)")
        c, _ = st.post("/api/einstellungen", {"moveeye_adresse": MW + "/, http://192.168.1.50:5000"})
        c, h = cors("OPTIONS", MW, {"Access-Control-Request-Method": "POST", "Access-Control-Request-Headers": "content-type,x-druckstudio",
                                    "Access-Control-Request-Private-Network": "true"})
        pruefe(c == 204 and h.get("Access-Control-Allow-Origin") == MW and "x-druckstudio" in h.get("Access-Control-Allow-Headers", "").lower()
               and h.get("Access-Control-Allow-Private-Network") == "true", "CORS: eingetragene MoveEye-Adresse -> 204, genau diese Herkunft, X-DruckStudio, Private Network")
        c, h = cors("GET", MW)
        pruefe(c == 200 and h.get("Access-Control-Allow-Origin") == MW, "CORS: /api/info mit Freigabe für die MoveEye-Adresse")
        c, h = cors("OPTIONS", "http://boese.example", {"Access-Control-Request-Method": "POST"})
        pruefe(c == 403 and h.get("Access-Control-Allow-Origin") != "*", "CORS: fremde Seite -> 403, nie «*»")
        r = urllib.request.Request("http://127.0.0.1:%d/api/auftrag" % st.port, data=b"{}", method="POST",
                                   headers={"Origin": MW, "Content-Type": "application/json"})
        try:
            urllib.request.urlopen(r, timeout=10); c = 200
        except urllib.error.HTTPError as e:
            c = e.code
        pruefe(c == 403, "CORS: auch mit Freigabe ohne Kopfzeile X-DruckStudio -> 403")
        st.post("/api/einstellungen", {"moveeye_adresse": ""})
        # Einstellungen
        c, j = st.post("/api/einstellungen", {"bambu_studio": os.path.join(HIER, "fake_bambu_studio.py"), "vorlage": vpfad,
                                              "drucker_ip": "127.0.0.1", "seriennummer": SN, "zugangscode": CODE})
        pruefe(c == 200 and j["einstellungen"]["zugangscode_gesetzt"] and "zugangscode" not in j["einstellungen"] and not j["fehlt"],
               "Einstellungen gespeichert, Zugangscode nur als «gesetzt»")
        c, j = st.post("/api/einstellungen", {"zugangscode": ""})
        pruefe(j["einstellungen"]["zugangscode_gesetzt"], "leeres Passwortfeld behält den Code")
        gesp = json.load(open(os.path.join(st.daten, "einstellungen.json")))
        pruefe(gesp.get("zugangscode") == CODE, "Code liegt nur lokal in einstellungen.json")
        # Werkstatt-Auftrag
        c, j = st.post("/api/auftrag", {"name": "Halter Kamera", "stl": base64.b64encode(wuerfel_stl()).decode(), "menge": 2,
                                        "oeffnen": False})
        pruefe(c == 200 and j["auftrag"]["status"] == "neu" and j["url"].endswith("#auftrag=" + j["id"]),
               "POST /api/auftrag legt Auftrag an (Status neu, Link auf die Seite)")
        aid = j["id"]
        time.sleep(0.5)
        pruefe(not fd.befehle_mit("project_file") and not fd.dateien, "kein automatisches Drucken nach /api/auftrag")
        c, j = st.post("/api/auftrag", {"name": "x", "pfad": "/etc/passwd"})
        pruefe(c == 400, "pfad: nur .stl / .3mf")
        c, j = st.post("/api/auftrag/" + aid + "/drucken", {"bestaetigt": True})
        pruefe(c == 400, "Drucken vor dem Slicen abgelehnt")
        # Slicen
        st.post("/api/auftrag/" + aid + "/slicen")
        a = st.warten(aid, ("bereit", "fehler", "gesperrt"))
        pruefe(a["status"] == "bereit", "Slicen -> bereit (%s)" % (a.get("fehler") or a["status"]))
        p = (a.get("info") or {"platten": [{}]})["platten"][0]
        pruefe(p.get("zeit_s") == 3723 and abs((p.get("gewicht_g") or 0) - 12.34) < 0.01 and len(p.get("filamente") or []) == 2,
               "Vorschau-Infos: Druckzeit, Gewicht, 2 Filamente")
        pruefe(a["bild"] and st.get("/api/auftrag/%s/bild.png" % aid)[1][:4] == b"\x89PNG", "Vorschaubild aus dem 3MF")
        aufrufe = [json.loads(z) for z in open(os.path.join(tmp, "bambu.log"))]
        ar = aufrufe[-1]["argv"]
        pruefe("--slice" in ar and ar[ar.index("--slice") + 1] == "0" and "--export-3mf" in ar and "--arrange" not in ar,
               "CLI: --slice 0 --export-3mf, ohne --arrange (Verteilung von DruckStudio)")
        pruefe(aufrufe[-1]["items"] == 2 and aufrufe[-1]["eingaben"][0].endswith("eingabe.3mf"),
               "Vorlage + Modell als eine 3MF, Menge 2")
        # Drucken
        c, j = st.post("/api/auftrag/" + aid + "/drucken", {})
        pruefe(c == 400 and not fd.dateien, "Drucken ohne Bestätigung abgelehnt")
        c, j = st.post("/api/auftrag/" + aid + "/drucken", {"bestaetigt": True})
        a = st.warten(aid, ("gesendet",), 20)
        pruefe(a["status"] == "gesendet", "Drucken -> gesendet (%s)" % (a.get("fehler") or a["status"]))
        ergebnis = open(os.path.join(st.daten, "auftraege", aid, "slicer", "platte_1", "ergebnis.gcode.3mf"), "rb").read()
        pruefe(fd.dateien.get("Halter_Kamera.gcode.3mf") == ergebnis, "FTPS (implizites TLS): Datei unverändert hochgeladen")
        pf = fd.befehle_mit("project_file")
        pf = pf[-1] if pf else {}
        pruefe(pf.get("param") == "Metadata/plate_1.gcode" and pf.get("url") == "ftp:///Halter_Kamera.gcode.3mf" and
               pf.get("bed_leveling") in (0, 1) and isinstance(pf.get("bed_leveling"), int) and pf.get("ams_mapping") == [0, 1],
               "MQTT project_file: param, url, H2-Zahlen, AMS-Zuordnung 0,1")
        pruefe(("ftps", True) in fd.anmeldungen and ("mqtt", True) in fd.anmeldungen, "Anmeldung bblp + Zugangscode (MQTT, FTPS)")
        time.sleep(0.5)
        d = st.get("/api/drucker")[1]["drucker"]
        pruefe(d["verbunden"] and d["gcode_state"] == "RUNNING" and d["mc_percent"] == 7 and d["mc_remaining_time"] == 55,
               "Status: RUNNING, 7 %, Restzeit 55 min")
        st.post("/api/drucker/pause")
        time.sleep(0.4)
        pruefe(st.get("/api/drucker")[1]["drucker"]["gcode_state"] == "PAUSE", "Pause")
        st.post("/api/drucker/weiter")
        st.post("/api/drucker/abbrechen")
        time.sleep(0.4)
        d = st.get("/api/drucker")[1]["drucker"]
        pruefe(d["gcode_state"] == "FAILED" and d["print_error"] == 50348044 and
               [b["print"]["command"] for b in fd.befehle if "print" in b][-2:] == ["resume", "stop"], "Weiter, Abbrechen")
        # ungültige T-Befehle
        open(modus, "w").write("t65535")
        c, j = st.post("/api/auftrag", {"name": "Kaputt", "stl": base64.b64encode(wuerfel_stl(False)).decode(), "oeffnen": False})
        aid2 = j["id"]
        st.post("/api/auftrag/" + aid2 + "/slicen")
        a = st.warten(aid2, ("bereit", "fehler", "gesperrt"))
        pruefe(a["status"] == "gesperrt" and any("T65535" in x for x in a["pruefung"]), "T65535 im G-Code -> gesperrt")
        n = len(fd.befehle_mit("project_file"))
        c, j = st.post("/api/auftrag/" + aid2 + "/drucken", {"bestaetigt": True})
        time.sleep(0.5)
        pruefe(c == 400 and len(fd.befehle_mit("project_file")) == n and "Kaputt.gcode.3mf" not in fd.dateien,
               "gesperrter Auftrag geht nie an den Drucker")
        # Fehler des Slicers
        open(modus, "w").write("fehler")
        st.post("/api/auftrag/" + aid2 + "/slicen")
        a = st.warten(aid2, ("bereit", "fehler", "gesperrt"))
        pruefe(a["status"] == "fehler" and "Filament-Zuordnung" in a["fehler"], "Fehler von Bambu Studio (result.json) wird gezeigt")
        open(modus, "w").write("nichts")
        st.post("/api/auftrag/" + aid2 + "/slicen")
        a = st.warten(aid2, ("bereit", "fehler", "gesperrt"))
        pruefe(a["status"] == "fehler" and "keine Datei" in a["fehler"], "keine Ausgabe -> verständlicher Fehler")
        # eigenes Bambu-Projekt, Strategie «zusammen», Hochladen
        open(modus, "w").write("ok")
        c, j = st.post("/api/hochladen?datei=Projekt.3mf&menge=1", roh=vorlage(True))
        pruefe(c == 200 and j["auftrag"]["teile"][0]["projekt"] and j["auftrag"]["eigene_einstellungen"], "Hochladen: Bambu-Projekt erkannt")
        aid3 = j["auftrag"]["id"]
        st.post("/api/auftrag/" + aid3 + "/slicen")
        a = st.warten(aid3, ("bereit", "fehler", "gesperrt"))
        ar = [json.loads(z) for z in open(os.path.join(tmp, "bambu.log"))][-1]
        pruefe(a["status"] == "bereit" and "--arrange" not in ar["argv"] and ar["eingaben"][0].endswith("teil_1.3mf"),
               "Projekt mit eigenen Einstellungen: ohne Vorlage, ohne Anordnen")
        st.post("/api/einstellungen", {"strategie": "zusammen"})
        c, j = st.post("/api/hochladen?datei=teil.stl", roh=wuerfel_stl())
        st.post("/api/auftrag/" + j["auftrag"]["id"] + "/slicen")
        a = st.warten(j["auftrag"]["id"], ("bereit", "fehler", "gesperrt"))
        ar = [json.loads(z) for z in open(os.path.join(tmp, "bambu.log"))][-1]
        pruefe(a["status"] == "bereit" and ar["eingaben"][0] == vpfad and ar["eingaben"][1].endswith("teil_1.stl"),
               "Strategie «zusammen»: Vorlage + STL an das CLI")
        c, j = st.post("/api/hochladen?datei=boese.exe", roh=b"MZ")
        pruefe(c == 400, "Hochladen: nur STL / 3MF")
        # Platte zusammenstellen: Werkstatt-Liste mit mehreren Teilen
        st.post("/api/einstellungen", {"strategie": "einsetzen"})
        n_pf = len(fd.befehle_mit("project_file"))
        n_dat = len(fd.dateien)
        c, j = st.post("/api/auftrag", {"name": "Gehäuse v6", "oeffnen": False, "teile": [
            {"name": "Deckel", "stl": base64.b64encode(wuerfel_stl(True, 120, 100, 10)).decode(), "menge": 5},
            {"name": "Clip", "stl": base64.b64encode(wuerfel_stl(True, 20)).decode(), "menge": 4},
            {"name": "Riese", "stl": base64.b64encode(wuerfel_stl(True, 400, 400, 5)).decode(), "menge": 1}]})
        a = j.get("auftrag") or {}
        an = a.get("anordnung") or {"platten": [], "zu_gross": []}
        pruefe(c == 200 and len(a["teile"]) == 3 and a["status"] == "neu" and len(an["platten"]) == 2 and
               [z["name"] for z in an["zu_gross"]] == ["Riese"] and sum(len(p) for p in an["platten"]) == 9,
               "API mit Liste: 3 Teile, 9 Stück auf 2 Platten, «Riese» zu gross")
        aidp = a["id"]
        time.sleep(0.3)
        pruefe(len(fd.befehle_mit("project_file")) == n_pf and len(fd.dateien) == n_dat, "Liste: kein automatisches Drucken")
        c, j = st.post("/api/auftrag/%s/einstellen" % aidp, {"teile": {"1": 1}})
        an = j["auftrag"]["anordnung"]
        pruefe(len(an["platten"]) == 1 and sum(len(p) for p in an["platten"]) == 5, "Menge ändern -> neu verteilt (1 Platte)")
        c, j = st.post("/api/auftrag/%s/teil_weg" % aidp, {"nr": 3})
        pruefe(c == 200 and len(j["auftrag"]["teile"]) == 2 and not j["auftrag"]["anordnung"]["zu_gross"], "Teil entfernen")
        c, j = st.post("/api/auftrag/%s/teil?datei=deckel2.stl&menge=4" % aidp, roh=wuerfel_stl(True, 120, 100, 10))
        an = j["auftrag"]["anordnung"]
        pruefe(c == 200 and len(j["auftrag"]["teile"]) == 3 and len(an["platten"]) == 2, "Teil hinzufügen -> 2 Platten")
        n_log = len(open(os.path.join(tmp, "bambu.log")).readlines())
        st.post("/api/auftrag/%s/slicen" % aidp)
        a = st.warten(aidp, ("bereit", "fehler", "gesperrt"))
        aufrufe = [json.loads(z) for z in open(os.path.join(tmp, "bambu.log"))][n_log:]
        pruefe(a["status"] == "bereit" and len(a["ergebnisse"]) == 2 and len(aufrufe) == 2 and
               sorted(x["items"] for x in aufrufe) == sorted(len(p) for p in a["anordnung"]["platten"]),
               "Slicen: jede Platte einzeln, Teile wie in der Vorschau (%s)" % (a.get("fehler") or [x["items"] for x in aufrufe]))
        pruefe(st.get("/api/auftrag/%s/bild_2.png" % aidp)[1][:4] == b"\x89PNG", "Vorschaubild je Platte")
        c, j = st.post("/api/auftrag/%s/drucken" % aidp, {"bestaetigt": True, "platte": 2})
        a = st.warten(aidp, ("gesendet",), 20)
        pf = fd.befehle_mit("project_file")
        pruefe(a["status"] == "gesendet" and "Gehaeuse_v6_P2.gcode.3mf" in fd.dateien and len(pf) == n_pf + 1 and
               [r["status"] for r in a["ergebnisse"]] == ["bereit", "gesendet"],
               "Platte 2 drucken: nur Platte 2 gesendet (%s, %s)" % (sorted(fd.dateien), [r["status"] for r in a["ergebnisse"]]))
        c, j = st.post("/api/auftrag/%s/drucken" % aidp, {"bestaetigt": True, "platte": 5})
        pruefe(c == 400, "unbekannte Platte -> abgelehnt")
        # Auftrag aus 0.1.0 (ohne «teile») wird weiter gelesen und geslict
        alt = os.path.join(st.daten, "auftraege", "20261201-120000-abcdef")
        os.makedirs(alt)
        open(os.path.join(alt, "modell.stl"), "wb").write(wuerfel_stl())
        json.dump({"id": "20261201-120000-abcdef", "name": "Alt", "menge": 2, "datei": "alt.stl", "endung": ".stl", "typ": "stl",
                   "herkunft": "hochladen", "eigene_einstellungen": False, "status": "neu", "fehler": "", "erstellt": 0,
                   "info": None, "pruefung": [], "platte_gcode": "", "bild": False, "hinweise": []},
                  open(os.path.join(alt, "auftrag.json"), "w"))
        st.post("/api/auftrag/20261201-120000-abcdef/slicen")
        a = st.warten("20261201-120000-abcdef", ("bereit", "fehler", "gesperrt"))
        pruefe(a["status"] == "bereit" and sum(len(p) for p in a["anordnung"]["platten"]) == 2, "Auftrag aus 0.1.0 läuft weiter")
        # falscher Zugangscode
        st.post("/api/einstellungen", {"zugangscode": FALSCH})
        c, j = st.post("/api/drucker/verbinden")
        pruefe(c == 400 and "Zugangscode falsch" in j.get("fehler", "") and ("mqtt", False) in fd.anmeldungen,
               "falscher Zugangscode -> klare Meldung")
        st.post("/api/auftrag/" + aid + "/drucken", {"bestaetigt": True})
        a = st.warten(aid, ("bereit", "gesendet"), 10)
        pruefe(a["status"] in ("bereit", "gesendet") and "Zugangscode falsch" in a["fehler"],
               "Drucken mit falschem Code: Fehler, kein Absturz")
    finally:
        konsole = st.stopp()
    alles = "\n".join(antworten) + konsole
    log = open(os.path.join(st.daten, "druckstudio.log"), encoding="utf-8").read()
    for auftrag in os.listdir(os.path.join(st.daten, "auftraege")):
        alles += open(os.path.join(st.daten, "auftraege", auftrag, "auftrag.json"), encoding="utf-8").read()
    pruefe(CODE not in alles and FALSCH not in alles, "Zugangscode nie in Antworten, Konsole oder Auftrag-Dateien")
    pruefe(CODE not in log and FALSCH not in log and "Slicen" in log, "Zugangscode nie im Protokoll (druckstudio.log)")
    shutil.rmtree(tmp, ignore_errors=True)
    shutil.rmtree(fd.ordner, ignore_errors=True)


def teil_dateien():
    print("Dateien und Regeln")
    for n in ("VERSION", "LIESMICH.md", "WERKSTATT.md", "bauen_windows.md", "druckstudio.py"):
        pruefe(os.path.isfile(os.path.join(DS, n)), n + " vorhanden")
    v = open(os.path.join(DS, "VERSION")).read().strip()
    pruefe(len(v.split(".")) == 3 and all(x.isdigit() for x in v.split(".")), "VERSION ist X.Y.Z (%s)" % v)
    ss = []
    for wurzel, _d, dateien in os.walk(DS):
        for n in dateien:
            if n.endswith((".py", ".md")):
                t = open(os.path.join(wurzel, n), encoding="utf-8").read()
                if "\u00df" in t:
                    ss.append(n)
    pruefe(not ss, "Schweizer Schreibweise (kein Eszett): %s" % (ss or "ok"))
    wf = os.path.join(os.path.dirname(DS), ".github", "workflows", "druckstudio.yml")
    if os.path.isfile(wf):
        t = open(wf, encoding="utf-8").read()
        pruefe("--latest=false" in t and "windows-latest" in t and "druckstudio-" in t,
               "Workflow: Windows, Release druckstudio-X.Y.Z, nie «latest»")


if __name__ == "__main__":
    teil_einheiten()
    teil_packung()
    teil_dateien()
    teil_kette()
    print("DruckStudio-Test: %s" % ("OK" if not fehler else "%d Fehler" % len(fehler)))
    sys.exit(1 if fehler else 0)
