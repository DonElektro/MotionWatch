"""Druckaufträge: anlegen (Hochladen oder Werkstatt), slicen, prüfen, drucken. Gedruckt wird nur nach Klick des Besitzers."""
import base64
import json
import os
import re
import secrets
import shutil
import threading
import time
import zipfile

from . import drucker as drk
from . import modell3mf as m3
from . import slicer

ENDUNGEN = (".stl", ".3mf")
MAX_GROESSE = 200 * 1024 * 1024


class AuftragFehler(Exception):
    pass


class Auftraege:
    def __init__(self, einst, log, druck):
        self.einst, self.log, self.druck = einst, log, druck
        self.ordner = os.path.join(einst.ordner, "auftraege")
        os.makedirs(self.ordner, exist_ok=True)
        self._lock = threading.Lock()
        self._slice_lock = threading.Lock()

    # --- Ablage
    def _pfad(self, aid, *teil):
        if not re.fullmatch(r"[0-9a-z\-]{6,40}", aid or ""):
            raise AuftragFehler("unbekannter Auftrag")
        return os.path.join(self.ordner, aid, *teil)

    def laden(self, aid):
        p = self._pfad(aid, "auftrag.json")
        if not os.path.isfile(p):
            raise AuftragFehler("unbekannter Auftrag")
        with open(p, encoding="utf-8") as f:
            return json.load(f)

    def _speichern(self, a):
        p = self._pfad(a["id"], "auftrag.json")
        with open(p + ".neu", "w", encoding="utf-8") as f:
            json.dump(a, f, indent=1, ensure_ascii=False)
        os.replace(p + ".neu", p)

    def _aendern(self, aid, **neu):
        with self._lock:
            a = self.laden(aid)
            a.update(neu)
            self._speichern(a)
            return a

    def liste(self):
        out = []
        for aid in sorted(os.listdir(self.ordner), reverse=True):
            try:
                out.append(self.laden(aid))
            except (AuftragFehler, OSError, ValueError):
                pass
        return out[:100]

    def loeschen(self, aid):
        p = self._pfad(aid)
        if os.path.isdir(p):
            shutil.rmtree(p)

    # --- Anlegen
    def anlegen(self, name, dateiname, daten, menge=1, herkunft="hochladen"):
        dateiname = os.path.basename(dateiname or "modell.stl")
        endung = os.path.splitext(dateiname)[1].lower()
        if endung not in ENDUNGEN:
            raise AuftragFehler("nur STL- oder 3MF-Dateien")
        if not daten or len(daten) > MAX_GROESSE:
            raise AuftragFehler("Datei leer oder zu gross (höchstens 200 MB)")
        typ = "stl"
        if endung == ".3mf":
            try:
                zipfile.ZipFile(__import__("io").BytesIO(daten))
            except zipfile.BadZipFile:
                raise AuftragFehler("3MF-Datei ist beschädigt")
            typ = "projekt" if m3.ist_bambu_projekt(daten) else "3mf"
        else:
            m3.stl_lesen(daten)                             # sofort prüfen: kaputte STL gleich melden
        try:
            menge = max(1, min(int(menge or 1), 50))
        except (TypeError, ValueError):
            menge = 1
        aid = time.strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(3)
        os.makedirs(self._pfad(aid))
        with open(self._pfad(aid, "modell" + endung), "wb") as f:
            f.write(daten)
        name = (name or os.path.splitext(dateiname)[0]).strip()[:80] or "Druck"
        a = {"id": aid, "name": name, "menge": menge, "datei": dateiname, "endung": endung, "typ": typ, "herkunft": herkunft,
             "eigene_einstellungen": typ == "projekt", "status": "neu", "fehler": "", "erstellt": time.time(),
             "info": None, "pruefung": [], "platte_gcode": "", "bild": False, "hinweise": []}
        self._speichern(a)
        self.log.info("Auftrag %s angelegt (%s, %s, Menge %d, %s)", aid, name, typ, menge, herkunft)
        return a

    def anlegen_api(self, d):
        """POST /api/auftrag: {name, stl (base64) | datei_b64 + datei_name | pfad, menge}"""
        if not isinstance(d, dict):
            raise AuftragFehler("JSON-Objekt erwartet")
        menge = d.get("menge", 1)
        if d.get("stl") or d.get("datei_b64"):
            try:
                daten = base64.b64decode(d.get("stl") or d.get("datei_b64"), validate=False)
            except (ValueError, TypeError):
                raise AuftragFehler("base64 ungültig")
            dateiname = d.get("datei_name") or ((d.get("name") or "modell") + ".stl")
        elif d.get("pfad"):
            pfad = str(d["pfad"])
            if os.path.splitext(pfad)[1].lower() not in ENDUNGEN or not os.path.isfile(pfad):
                raise AuftragFehler("Pfad: nur vorhandene .stl / .3mf-Dateien")
            with open(pfad, "rb") as f:
                daten = f.read(MAX_GROESSE + 1)
            dateiname = os.path.basename(pfad)
        else:
            raise AuftragFehler("«stl» (base64) oder «pfad» fehlt")
        return self.anlegen(d.get("name"), dateiname, daten, menge, herkunft=str(d.get("herkunft") or "werkstatt")[:40])

    def einstellen(self, aid, d):
        a = self.laden(aid)
        if a["status"] in ("slicen", "senden"):
            raise AuftragFehler("Auftrag ist gerade beschäftigt")
        neu = {}
        if "menge" in d:
            try:
                neu["menge"] = max(1, min(int(d["menge"]), 50))
            except (TypeError, ValueError):
                pass
        if "name" in d and str(d["name"]).strip():
            neu["name"] = str(d["name"]).strip()[:80]
        if "eigene_einstellungen" in d and a["typ"] == "projekt":
            neu["eigene_einstellungen"] = bool(d["eigene_einstellungen"])
        if neu:
            neu.update(status="neu", info=None, pruefung=[], fehler="", bild=False)   # nach Änderung neu slicen
        return self._aendern(aid, **neu)

    # --- Slicen
    def slicen_starten(self, aid):
        a = self.laden(aid)
        if a["status"] in ("slicen", "senden"):
            raise AuftragFehler("läuft schon")
        self._aendern(aid, status="slicen", fehler="", pruefung=[], info=None, bild=False, hinweise=[])
        threading.Thread(target=self._slicen_sicher, args=(aid,), daemon=True, name="slicen").start()

    def _slicen_sicher(self, aid):
        try:
            with self._slice_lock:
                self._slicen(aid)
        except (AuftragFehler, slicer.SlicerFehler, m3.ModellFehler) as e:
            self._aendern(aid, status="fehler", fehler=str(e))
        except Exception as e:                               # nie hängen bleiben
            self.log.exception("Slicen %s", aid)
            self._aendern(aid, status="fehler", fehler="Unerwarteter Fehler: %s" % e)

    def _slicen(self, aid):
        a = self.laden(aid)
        e = self.einst
        modell = self._pfad(aid, "modell" + a["endung"])
        ordner = self._pfad(aid, "slicer")
        if os.path.isdir(ordner):
            shutil.rmtree(ordner)
        os.makedirs(ordner)
        ausgabe = os.path.join(ordner, "ergebnis.gcode.3mf")
        hinweise = []
        filamente_vorlage = 0
        if a["typ"] == "projekt" and a.get("eigene_einstellungen"):
            eingaben, anordnen = [modell], False
            hinweise.append("Eigene Einstellungen des 3MF-Projekts (ohne Vorlage)")
            if a["menge"] > 1:
                hinweise.append("Menge gilt nur mit Vorlage - das Projekt wird so gedruckt, wie es gespeichert ist")
        else:
            vorlage = e.get("vorlage")
            if not vorlage or not os.path.isfile(vorlage):
                raise AuftragFehler("H2D-Vorlage (.3mf) fehlt - in den Einstellungen wählen (siehe LIESMICH)")
            vdaten = m3.vorlage_lesen(vorlage)
            vinfo = m3.vorlage_info(vdaten)
            filamente_vorlage = len(vinfo["filamente"])
            if vinfo["drucker"] and "H2D" not in vinfo["drucker"].upper():
                hinweise.append("Achtung: Vorlage ist für «%s», nicht für den H2D" % vinfo["drucker"])
            if vinfo["objekte"]:
                hinweise.append("Vorlage enthält schon %d Objekt(e) - sie werden mitgedruckt" % vinfo["objekte"])
            anordnen = True
            if e.get("strategie") == "zusammen":
                if a["endung"] != ".stl":
                    raise AuftragFehler("Strategie «zusammen» geht nur mit STL")
                eingaben = [vorlage, modell]
                if a["menge"] > 1:
                    hinweise.append("Menge gilt nur mit Strategie «einsetzen»")
            else:
                with open(modell, "rb") as f:
                    roh = f.read()
                netze = [m3.stl_lesen(roh)] if a["endung"] == ".stl" else m3.netze_aus_3mf(roh)
                kombi = m3.modell_einsetzen(vdaten, netze, a["menge"], a["name"])
                eingaben = [os.path.join(ordner, "eingabe.3mf")]
                with open(eingaben[0], "wb") as f:
                    f.write(kombi)
        slicer.slicen(e.get("bambu_studio"), eingaben, ausgabe, ordner, anordnen, e.get("zusatz_argumente"),
                      e.get("slice_zeitlimit_s"), self.log)
        with open(ausgabe, "rb") as f:
            daten = f.read()
        info = m3.ergebnis_lesen(daten)
        p1 = info["platten"][0]
        if len(info["platten"]) > 1:
            hinweise.append("%d Platten geslict - gedruckt wird Platte %d" % (len(info["platten"]), p1["nr"]))
        filamente = max(len(p1.get("filamente") or []), filamente_vorlage)
        extra = [x for x in (e.get("t_erlaubt_extra") or "").replace(";", ",").split(",") if x.strip().isdigit()]
        pruefung = m3.gcode_pruefen(daten, p1["gcode"], filamente, extra)
        bild = False
        if info["bild"]:
            with zipfile.ZipFile(ausgabe) as z, open(self._pfad(aid, "bild.png"), "wb") as f:
                f.write(z.read(info["bild"]))
            bild = True
        status = "bereit" if not pruefung else "gesperrt"
        self._aendern(aid, status=status, info=info, pruefung=pruefung, platte_gcode=p1["gcode"], bild=bild,
                      hinweise=hinweise, filamente=filamente,
                      fehler="" if not pruefung else "Druck gesperrt: der G-Code enthält ungültige Befehle")
        self.log.info("Auftrag %s geslict: %s, %d Prüf-Fehler", aid, status, len(pruefung))

    # --- Drucken
    def drucken(self, aid, bestaetigt):
        if bestaetigt is not True:
            raise AuftragFehler("Drucken nur nach Bestätigung")
        a = self.laden(aid)
        if a["status"] not in ("bereit", "gesendet") or a.get("pruefung"):
            raise AuftragFehler("Auftrag ist nicht druckbereit (zuerst slicen, Prüfung muss bestanden sein)")
        fehlt = self.einst.drucker_fehlt()
        if fehlt:
            raise AuftragFehler("Es fehlt: " + ", ".join(fehlt) + " (Einstellungen)")
        datei = self._pfad(aid, "slicer", "ergebnis.gcode.3mf")
        with open(datei, "rb") as f:                         # unmittelbar vor dem Senden nochmals prüfen
            daten = f.read()
        extra = [x for x in (self.einst.get("t_erlaubt_extra") or "").replace(";", ",").split(",") if x.strip().isdigit()]
        nochmal = m3.gcode_pruefen(daten, a["platte_gcode"], a.get("filamente") or 0, extra)
        if nochmal:
            self._aendern(aid, status="gesperrt", pruefung=nochmal)
            raise AuftragFehler("Druck gesperrt: " + "; ".join(nochmal))
        self._aendern(aid, status="senden", fehler="", upload=0)
        threading.Thread(target=self._drucken, args=(aid, datei, a), daemon=True, name="drucken").start()

    def _drucken(self, aid, datei, a):
        letzt = [0]

        def fortschritt(n, g):
            pz = int(100 * n / max(g, 1))
            if pz >= letzt[0] + 5 or pz == 100:
                letzt[0] = pz
                self._aendern(aid, upload=pz)
        try:
            ziel = self.druck.drucken(datei, a["platte_gcode"], a["name"], a.get("filamente") or 1, fortschritt)
            self._aendern(aid, status="gesendet", gesendet_um=time.time(), datei_drucker=ziel)
        except drk.DruckerFehler as e:
            self._aendern(aid, status="bereit", fehler=str(e))
        except Exception as e:
            self.log.exception("Drucken %s", aid)
            self._aendern(aid, status="bereit", fehler="Unerwarteter Fehler: %s" % e)
