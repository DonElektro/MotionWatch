"""Druckaufträge: anlegen (Hochladen oder Werkstatt), Teile auf Platten verteilen, slicen, prüfen, drucken.
Gedruckt wird nur nach Klick des Besitzers.

Ein Auftrag hat eine Liste «teile» (je Teil eine STL/3MF und eine Menge). Die Teile werden nach Grundfläche auf das
X2D-Bett verteilt (platte.py); passt nicht alles auf eine Platte, entstehen weitere Platten - jede wird einzeln
geslict und einzeln gedruckt. Ausnahme: ein einzelnes Bambu-Projekt mit «eigenen Einstellungen» wird so geslict, wie es
gespeichert ist.
"""
import base64
import io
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
from . import platte as pl
from . import slicer

ENDUNGEN = (".stl", ".3mf")
MAX_GROESSE = 200 * 1024 * 1024
MAX_TEILE = 60
MAX_MENGE = 50
DRUCKER = "X2D"                                              # Standardgerät des Besitzers (Bambu Lab X2D, 13.12.2026)


class AuftragFehler(Exception):
    pass


def _menge(w, std=1):
    try:
        return max(1, min(int(w), MAX_MENGE))
    except (TypeError, ValueError):
        return std


def _name(s, std):
    s = re.sub(r"[\x00-\x1f]", "", str(s or "")).strip()[:80]
    return s or std


class Auftraege:
    def __init__(self, einst, log, druck):
        self.einst, self.log, self.druck = einst, log, druck
        self.ordner = os.path.join(einst.ordner, "auftraege")
        os.makedirs(self.ordner, exist_ok=True)
        self._lock = threading.Lock()
        self._slice_lock = threading.Lock()

    # ------------------------------------------------------------------------------------------------------- Ablage
    def _pfad(self, aid, *teil):
        if not re.fullmatch(r"[0-9a-z\-]{6,40}", aid or ""):
            raise AuftragFehler("unbekannter Auftrag")
        return os.path.join(self.ordner, aid, *teil)

    def laden(self, aid):
        p = self._pfad(aid, "auftrag.json")
        if not os.path.isfile(p):
            raise AuftragFehler("unbekannter Auftrag")
        with open(p, encoding="utf-8") as f:
            a = json.load(f)
        if "teile" not in a:                                 # Aufträge von 0.1.0: ein Teil «modell.<endung>»
            a["teile"] = [{"nr": 1, "name": a.get("name", "Teil"), "datei": a.get("datei", ""), "endung": a.get("endung", ".stl"),
                           "speicher": "modell" + a.get("endung", ".stl"), "menge": a.get("menge", 1),
                           "projekt": a.get("typ") == "projekt", "stuecke": None}]
            a.setdefault("ergebnisse", [])
            a.setdefault("anordnung", None)
        return a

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

    # ------------------------------------------------------------------------------------------------------ Teile
    def _teil_pruefen(self, dateiname, daten):
        """-> (endung, projekt?, stuecke [{b, t, h}])"""
        dateiname = os.path.basename(dateiname or "modell.stl")
        endung = os.path.splitext(dateiname)[1].lower()
        if endung not in ENDUNGEN:
            raise AuftragFehler("nur STL- oder 3MF-Dateien (%s)" % dateiname)
        if not daten or len(daten) > MAX_GROESSE:
            raise AuftragFehler("Datei leer oder zu gross (höchstens 200 MB): %s" % dateiname)
        projekt = False
        try:
            if endung == ".3mf":
                try:
                    zipfile.ZipFile(io.BytesIO(daten))
                except zipfile.BadZipFile:
                    raise AuftragFehler("3MF-Datei ist beschädigt: %s" % dateiname)
                projekt = m3.ist_bambu_projekt(daten)
                netze = m3.netze_aus_3mf(daten)
            else:
                netze = [m3.stl_lesen(daten)]
        except m3.ModellFehler as e:
            raise AuftragFehler("%s: %s" % (dateiname, e))
        stuecke = []
        for pk, _tr in netze:
            b, t, h = m3.netz_masse(pk)
            stuecke.append({"b": round(b, 2), "t": round(t, 2), "h": round(h, 2)})
        return endung, projekt, stuecke

    def _teil_ablegen(self, aid, nr, dateiname, daten, menge, name):
        endung, projekt, stuecke = self._teil_pruefen(dateiname, daten)
        speicher = "teil_%d%s" % (nr, endung)
        with open(self._pfad(aid, speicher), "wb") as f:
            f.write(daten)
        return {"nr": nr, "name": _name(name, os.path.splitext(os.path.basename(dateiname))[0] or "Teil %d" % nr),
                "datei": os.path.basename(dateiname), "endung": endung, "speicher": speicher, "menge": _menge(menge),
                "projekt": projekt, "stuecke": stuecke}

    def anlegen(self, name, dateiname, daten, menge=1, herkunft="hochladen"):
        """ein Teil (Hochladen einer Datei)"""
        return self.anlegen_teile(name, [{"datei_name": dateiname, "daten": daten, "menge": menge}], herkunft)

    def anlegen_teile(self, name, teile, herkunft="hochladen"):
        """teile: [{"datei_name", "daten" (bytes), "menge", "name"}]"""
        if not teile:
            raise AuftragFehler("keine Teile")
        if len(teile) > MAX_TEILE:
            raise AuftragFehler("höchstens %d Teile je Auftrag" % MAX_TEILE)
        for t in teile:                                      # zuerst alles prüfen: nichts Halbes anlegen
            self._teil_pruefen(t.get("datei_name"), t.get("daten"))
        aid = time.strftime("%Y%m%d-%H%M%S") + "-" + secrets.token_hex(3)
        os.makedirs(self._pfad(aid))
        liste = [self._teil_ablegen(aid, i + 1, t.get("datei_name"), t["daten"], t.get("menge", 1), t.get("name"))
                 for i, t in enumerate(teile)]
        std = liste[0]["name"] if len(liste) == 1 else "Platte mit %d Teilen" % len(liste)
        a = {"id": aid, "name": _name(name, std), "herkunft": _name(herkunft, "hochladen")[:40], "status": "neu", "fehler": "",
             "erstellt": time.time(), "teile": liste, "eigene_einstellungen": len(liste) == 1 and liste[0]["projekt"],
             "anordnung": None, "ergebnisse": [], "info": None, "pruefung": [], "hinweise": []}
        a["anordnung"] = self._anordnen(a)
        self._speichern(a)
        self.log.info("Auftrag %s angelegt (%s, %d Teile, %s)", aid, a["name"], len(liste), a["herkunft"])
        return a

    def _api_teil(self, d, name_std):
        if d.get("stl") or d.get("datei_b64"):
            try:
                daten = base64.b64decode(d.get("stl") or d.get("datei_b64"), validate=False)
            except (ValueError, TypeError):
                raise AuftragFehler("base64 ungültig")
            dateiname = d.get("datei_name") or (_name(d.get("name"), name_std) + ".stl")
        elif d.get("pfad"):
            pfad = str(d["pfad"])
            if os.path.splitext(pfad)[1].lower() not in ENDUNGEN or not os.path.isfile(pfad):
                raise AuftragFehler("Pfad: nur vorhandene .stl / .3mf-Dateien")
            with open(pfad, "rb") as f:
                daten = f.read(MAX_GROESSE + 1)
            dateiname = os.path.basename(pfad)
        else:
            raise AuftragFehler("«stl» (base64) oder «pfad» fehlt")
        return {"datei_name": dateiname, "daten": daten, "menge": d.get("menge", 1), "name": d.get("name")}

    def anlegen_api(self, d):
        """POST /api/auftrag: {name, stl | datei_b64 + datei_name | pfad, menge}  ODER  {name, teile: [{name, stl|pfad, menge}]}"""
        if not isinstance(d, dict):
            raise AuftragFehler("JSON-Objekt erwartet")
        herkunft = str(d.get("herkunft") or "werkstatt")[:40]
        if isinstance(d.get("teile"), list):
            teile = [self._api_teil(t if isinstance(t, dict) else {}, "Teil %d" % (i + 1)) for i, t in enumerate(d["teile"])]
            return self.anlegen_teile(d.get("name"), teile, herkunft)
        t = self._api_teil(d, "modell")
        t["name"] = d.get("name")
        return self.anlegen_teile(d.get("name"), [t], herkunft)

    def _frei(self, a):
        if a["status"] in ("slicen", "senden"):
            raise AuftragFehler("Auftrag ist gerade beschäftigt")

    def _neu(self, a):
        """nach jeder Änderung der Teile: neu verteilen, Slice-Ergebnisse verwerfen"""
        a.update(status="neu", ergebnisse=[], info=None, pruefung=[], fehler="", hinweise=[])
        a["eigene_einstellungen"] = bool(a.get("eigene_einstellungen")) and len(a["teile"]) == 1 and a["teile"][0].get("projekt")
        a["anordnung"] = self._anordnen(a)

    def teil_dazu(self, aid, dateiname, daten, menge=1, name=None):
        with self._lock:
            a = self.laden(aid)
            self._frei(a)
            if len(a["teile"]) >= MAX_TEILE:
                raise AuftragFehler("höchstens %d Teile je Auftrag" % MAX_TEILE)
            nr = max([t["nr"] for t in a["teile"]] + [0]) + 1
            a["teile"].append(self._teil_ablegen(aid, nr, dateiname, daten, menge, name))
            a["eigene_einstellungen"] = False
            self._neu(a)
            self._speichern(a)
            return a

    def teil_weg(self, aid, nr):
        with self._lock:
            a = self.laden(aid)
            self._frei(a)
            if len(a["teile"]) <= 1:
                raise AuftragFehler("das letzte Teil kann nicht entfernt werden (Auftrag löschen)")
            try:
                nr = int(nr)
            except (TypeError, ValueError):
                raise AuftragFehler("unbekanntes Teil")
            t = [x for x in a["teile"] if x["nr"] == nr]
            if not t:
                raise AuftragFehler("unbekanntes Teil")
            a["teile"].remove(t[0])
            try:
                os.remove(self._pfad(aid, t[0]["speicher"]))
            except OSError:
                pass
            self._neu(a)
            self._speichern(a)
            return a

    def einstellen(self, aid, d):
        with self._lock:
            a = self.laden(aid)
            self._frei(a)
            geaendert = False
            mengen = d.get("teile") if isinstance(d.get("teile"), dict) else {}
            if "menge" in d and len(a["teile"]) == 1:          # 0.1.0: Menge des einzigen Teils
                mengen = {str(a["teile"][0]["nr"]): d["menge"]}
            for t in a["teile"]:
                if str(t["nr"]) in mengen:
                    m = _menge(mengen[str(t["nr"])], t["menge"])
                    if m != t["menge"]:
                        t["menge"], geaendert = m, True
            if "name" in d and str(d["name"]).strip():
                a["name"] = _name(d["name"], a["name"])
            if "eigene_einstellungen" in d and d["eigene_einstellungen"] is not None and len(a["teile"]) == 1 and a["teile"][0].get("projekt"):
                if bool(d["eigene_einstellungen"]) != bool(a.get("eigene_einstellungen")):
                    a["eigene_einstellungen"], geaendert = bool(d["eigene_einstellungen"]), True
            if geaendert or d.get("verteilen"):
                self._neu(a)
            self._speichern(a)
            return a

    # ------------------------------------------------------------------------------------------------------ Verteilen
    def _bett(self):
        """-> (bereich (x0,y0,x1,y1), sperren, hoehe, quelle-Text)"""
        e = self.einst
        v = e.get("vorlage")
        info = None
        if v and os.path.isfile(v):
            try:
                info = m3.vorlage_info(m3.vorlage_lesen(v))
            except (m3.ModellFehler, OSError, zipfile.BadZipFile):
                info = None
        if not info:
            if e.get("bett_ganz"):
                return m3.X2D_GANZ, [], m3.X2D_HOEHE_GANZ, "X2D-Standard (ganzes Bett, 256 × 256 mm) – Vorlage fehlt"
            return m3.X2D_BEIDE, [], m3.X2D_HOEHE_BEIDE, "X2D-Standard (beide Düsen, 235,5 × 256 mm) – Vorlage fehlt"
        bereich = info["ganz"] if e.get("bett_ganz") else info["bereich"]
        hoehe = info["hoehe_ganz"] if e.get("bett_ganz") else info["hoehe"]
        x0, y0, x1, y1 = bereich
        q = "%s: %g × %g mm%s" % ("Vorlage" if info["bett_quelle"] == "Vorlage" else "X2D-Standard", x1 - x0, y1 - y0,
                                  " (ganzes Bett)" if e.get("bett_ganz") else (" (Bereich beider Düsen)" if info["bereich"] != info["ganz"] else ""))
        return bereich, info["sperren"], hoehe, q

    def _anordnen(self, a):
        if a.get("eigene_einstellungen"):
            return None
        bereich, sperren, hoehe, quelle = self._bett()
        stuecke = []
        for t in a["teile"]:
            if t.get("stuecke") is None:                       # alter Auftrag: Masse nachholen
                try:
                    with open(self._pfad(a["id"], t["speicher"]), "rb") as f:
                        t["stuecke"] = self._teil_pruefen(t["datei"] or ("x" + t["endung"]), f.read())[2]
                except (OSError, AuftragFehler):
                    t["stuecke"] = []
            for s, m in enumerate(t["stuecke"]):
                for k in range(t["menge"]):
                    nm = t["name"] if len(t["stuecke"]) == 1 else "%s · %d" % (t["name"], s + 1)
                    stuecke.append({"id": "%d/%d/%d" % (t["nr"], s, k), "name": nm, "b": m["b"], "t": m["t"], "h": m["h"]})
        e = self.einst
        erg = pl.verteilen(stuecke, bereich, float(e.get("rand_mm")), float(e.get("abstand_mm")), sperren, hoehe_max=hoehe)
        erg["quelle"] = quelle
        erg["hoehe"] = hoehe
        return erg

    # ------------------------------------------------------------------------------------------------------ Slicen
    def slicen_starten(self, aid):
        with self._lock:
            a = self.laden(aid)
            self._frei(a)
            a.update(status="slicen", fehler="", pruefung=[], info=None, ergebnisse=[], hinweise=[])
            self._speichern(a)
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

    def _extra_t(self):
        return [x for x in (self.einst.get("t_erlaubt_extra") or "").replace(";", ",").split(",") if x.strip().isdigit()]

    def _auswerten(self, aid, datei_rel, nr_platte, filamente_vorlage, nur_gcode=None):
        """liest eine gesliceste Datei -> Liste von Ergebnissen (je G-Code-Platte eines)"""
        pfad = self._pfad(aid, datei_rel)
        with open(pfad, "rb") as f:
            daten = f.read()
        info = m3.ergebnis_lesen(daten)
        out = []
        platten = info["platten"] if nur_gcode is None else info["platten"][:1]
        for k, p in enumerate(platten):
            filamente = max(len(p.get("filamente") or []), filamente_vorlage)
            pruefung = m3.gcode_pruefen(daten, p["gcode"], filamente, self._extra_t())
            nr = nr_platte + k
            bild = False
            for n in ("Metadata/plate_%d.png" % p["nr"], "Metadata/top_%d.png" % p["nr"]):
                with zipfile.ZipFile(pfad) as z:
                    if n in z.namelist():
                        with open(self._pfad(aid, "bild_%d.png" % nr), "wb") as f:
                            f.write(z.read(n))
                        bild = True
                        break
            out.append({"platte": nr, "datei": datei_rel, "platte_gcode": p["gcode"], "info": p, "filamente": filamente,
                        "pruefung": pruefung, "bild": bild, "status": "bereit" if not pruefung else "gesperrt"})
        return out

    def _slicen(self, aid):
        a = self.laden(aid)
        e = self.einst
        ordner = self._pfad(aid, "slicer")
        if os.path.isdir(ordner):
            shutil.rmtree(ordner)
        os.makedirs(ordner)
        for n in os.listdir(self._pfad(aid)):
            if re.fullmatch(r"bild(_\d+)?\.png", n):
                os.remove(self._pfad(aid, n))
        hinweise, ergebnisse = [], []
        t0 = a["teile"][0]
        if a.get("eigene_einstellungen") and len(a["teile"]) == 1 and t0.get("projekt"):
            hinweise.append("Eigene Einstellungen des 3MF-Projekts (ohne Vorlage, ohne Verteilen)")
            if t0["menge"] > 1:
                hinweise.append("Menge gilt nur mit Vorlage – das Projekt wird so gedruckt, wie es gespeichert ist")
            slicer.slicen(e.get("bambu_studio"), [self._pfad(aid, t0["speicher"])], os.path.join(ordner, "ergebnis.gcode.3mf"),
                          ordner, False, e.get("zusatz_argumente"), e.get("slice_zeitlimit_s"), self.log)
            ergebnisse = self._auswerten(aid, os.path.join("slicer", "ergebnis.gcode.3mf"), 1, 0)
            a["anordnung"] = None
        else:
            vorlage = e.get("vorlage")
            if not vorlage or not os.path.isfile(vorlage):
                raise AuftragFehler("X2D-Vorlage (.3mf) fehlt – in den Einstellungen wählen (siehe LIESMICH)")
            vdaten = m3.vorlage_lesen(vorlage)
            vinfo = m3.vorlage_info(vdaten)
            fil_v = len(vinfo["filamente"])
            if vinfo["drucker"] and DRUCKER not in vinfo["drucker"].upper():
                hinweise.append("Achtung: Vorlage ist für «%s», nicht für den %s" % (vinfo["drucker"], DRUCKER))
            if vinfo["objekte"]:
                hinweise.append("Vorlage enthält schon %d Objekt(e) – sie werden auf jeder Platte mitgedruckt" % vinfo["objekte"])
            if e.get("strategie") == "zusammen" and len(a["teile"]) == 1 and t0["endung"] == ".stl" and t0["menge"] == 1:
                slicer.slicen(e.get("bambu_studio"), [vorlage, self._pfad(aid, t0["speicher"])],
                              os.path.join(ordner, "ergebnis.gcode.3mf"), ordner, True, e.get("zusatz_argumente"),
                              e.get("slice_zeitlimit_s"), self.log)
                ergebnisse = self._auswerten(aid, os.path.join("slicer", "ergebnis.gcode.3mf"), 1, fil_v, nur_gcode=True)
                hinweise.append("Strategie «zusammen»: Bambu Studio ordnet selbst an")
            else:
                anord = self._anordnen(a)
                a["anordnung"] = anord
                self._aendern(aid, anordnung=anord)
                if not anord["platten"]:
                    raise AuftragFehler("Kein Teil passt auf die Platte (zu gross): " +
                                        ", ".join(z["name"] for z in anord["zu_gross"]))
                if len(anord["platten"]) > 1:
                    hinweise.append("Braucht %d Platten – jede wird einzeln gedruckt" % len(anord["platten"]))
                netze, index = [], {}
                for t in a["teile"]:
                    with open(self._pfad(aid, t["speicher"]), "rb") as f:
                        roh = f.read()
                    nz = [m3.stl_lesen(roh)] if t["endung"] == ".stl" else m3.netze_aus_3mf(roh)
                    for s, (pk, tr) in enumerate(nz):
                        index["%d/%d" % (t["nr"], s)] = len(netze)
                        netze.append((pk, tr, t["name"] if len(nz) == 1 else "%s_%d" % (t["name"], s + 1)))
                bambu = e.get("anordnen") == "bambu"
                for n, teile in enumerate(anord["platten"], 1):
                    plz = [{"netz": index[p["id"].rsplit("/", 1)[0]], "x": p["x"], "y": p["y"], "gedreht": p["gedreht"]}
                           for p in teile]
                    po = os.path.join(ordner, "platte_%d" % n)
                    os.makedirs(po)
                    with open(os.path.join(po, "eingabe.3mf"), "wb") as f:
                        f.write(m3.platte_einsetzen(vdaten, netze, plz))
                    slicer.slicen(e.get("bambu_studio"), [os.path.join(po, "eingabe.3mf")], os.path.join(po, "ergebnis.gcode.3mf"),
                                  po, bambu, e.get("zusatz_argumente"), e.get("slice_zeitlimit_s"), self.log)
                    ergebnisse += self._auswerten(aid, os.path.join("slicer", "platte_%d" % n, "ergebnis.gcode.3mf"), n, fil_v,
                                                  nur_gcode=True)
                if bambu:
                    hinweise.append("Bambu Studio ordnet jede Platte neu an (Einstellung «Anordnen»)")
        gesperrt = [r for r in ergebnisse if r["pruefung"]]
        pruefung = ["Platte %d: %s" % (r["platte"], x) for r in gesperrt for x in r["pruefung"]] if len(ergebnisse) > 1 else \
            [x for r in gesperrt for x in r["pruefung"]]
        status = "gesperrt" if gesperrt else "bereit"
        self._aendern(aid, status=status, ergebnisse=ergebnisse, info=ergebnisse[0]["info"] and {"platten": [r["info"] for r in ergebnisse]},
                      pruefung=pruefung, hinweise=hinweise, bild=ergebnisse[0]["bild"], anordnung=a["anordnung"],
                      fehler="" if not gesperrt else "Druck gesperrt: der G-Code enthält ungültige Befehle")
        self.log.info("Auftrag %s geslict: %d Platte(n), %s", aid, len(ergebnisse), status)

    # ------------------------------------------------------------------------------------------------------ Drucken
    def drucken(self, aid, bestaetigt, platte=1):
        if bestaetigt is not True:
            raise AuftragFehler("Drucken nur nach Bestätigung")
        with self._lock:
            a = self.laden(aid)
            if a["status"] in ("slicen", "senden"):
                raise AuftragFehler("Auftrag ist gerade beschäftigt")
            try:
                platte = int(platte or 1)
            except (TypeError, ValueError):
                platte = 1
            r = [x for x in a.get("ergebnisse") or [] if x["platte"] == platte]
            if not r or r[0]["status"] not in ("bereit", "gesendet") or r[0]["pruefung"]:
                raise AuftragFehler("Platte %d ist nicht druckbereit (zuerst slicen, Prüfung muss bestanden sein)" % platte)
            r = r[0]
            fehlt = self.einst.drucker_fehlt()
            if fehlt:
                raise AuftragFehler("Es fehlt: " + ", ".join(fehlt) + " (Einstellungen)")
            datei = self._pfad(aid, r["datei"])
            with open(datei, "rb") as f:                     # unmittelbar vor dem Senden nochmals prüfen
                daten = f.read()
            nochmal = m3.gcode_pruefen(daten, r["platte_gcode"], r.get("filamente") or 0, self._extra_t())
            if nochmal:
                r.update(status="gesperrt", pruefung=nochmal)
                a["status"] = "gesperrt"
                self._speichern(a)
                raise AuftragFehler("Druck gesperrt: " + "; ".join(nochmal))
            a.update(status="senden", fehler="", upload=0, sende_platte=platte)
            self._speichern(a)
        threading.Thread(target=self._drucken, args=(aid, datei, a, r), daemon=True, name="drucken").start()

    def _drucken(self, aid, datei, a, r):
        letzt = [0]

        def fortschritt(n, g):
            pz = int(100 * n / max(g, 1))
            if pz >= letzt[0] + 5 or pz == 100:
                letzt[0] = pz
                self._aendern(aid, upload=pz)
        name = a["name"] if len(a["ergebnisse"]) == 1 else "%s P%d" % (a["name"], r["platte"])
        try:
            ziel = self.druck.drucken(datei, r["platte_gcode"], name, r.get("filamente") or 1, fortschritt)
            with self._lock:
                b = self.laden(aid)
                for x in b["ergebnisse"]:
                    if x["platte"] == r["platte"]:
                        x.update(status="gesendet", gesendet_um=time.time(), datei_drucker=ziel)
                b.update(status="gesendet", gesendet_um=time.time(), datei_drucker=ziel)
                self._speichern(b)
        except drk.DruckerFehler as e:
            self._aendern(aid, status=self._status_zurueck(aid), fehler=str(e))
        except Exception as e:
            self.log.exception("Drucken %s", aid)
            self._aendern(aid, status=self._status_zurueck(aid), fehler="Unerwarteter Fehler: %s" % e)

    def _status_zurueck(self, aid):
        erg = self.laden(aid).get("ergebnisse") or []
        if any(x["status"] == "gesperrt" for x in erg):
            return "gesperrt"
        return "gesendet" if any(x["status"] == "gesendet" for x in erg) else "bereit"
