#!/usr/bin/env python3
"""Nachgestelltes Bambu Studio (nur für Tests): nimmt die gleichen Optionen wie das echte CLI und schreibt eine kleine
.gcode.3mf mit G-Code, slice_info.config und Vorschaubild.

Verhalten über die Datei in FAKE_BAMBU_MODUS (Inhalt): ok | t65535 | fehler | nichts
Jeder Aufruf wird (als JSON-Zeile) in FAKE_BAMBU_LOG angehängt.
"""
import base64
import json
import os
import sys
import zipfile

MIT_WERT = {"--debug", "--arrange", "--slice", "--outputdir", "--export-3mf", "--load-settings", "--load-filaments",
            "--export-png", "--camera-view", "--orient", "--scale", "--export-settings", "--pipe"}
PNG = base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAYAAAAfFcSJAAAADUlEQVR42mNk+M9QDwADhgGAWjR9awAAAABJRU5ErkJggg==")


def main(argv):
    opt, eingaben, i = {}, [], 0
    while i < len(argv):
        a = argv[i]
        if a in MIT_WERT:
            opt[a] = argv[i + 1]
            i += 2
        elif a.startswith("--"):
            opt[a] = True
            i += 1
        else:
            eingaben.append(a)
            i += 1
    modus = "ok"
    if os.environ.get("FAKE_BAMBU_MODUS") and os.path.isfile(os.environ["FAKE_BAMBU_MODUS"]):
        modus = open(os.environ["FAKE_BAMBU_MODUS"]).read().strip() or "ok"
    info = {"argv": argv, "eingaben": eingaben, "modus": modus, "items": None}
    for e in eingaben:
        if e.lower().endswith(".3mf"):
            with zipfile.ZipFile(e) as z:
                info["items"] = z.read("3D/3dmodel.model").decode("utf-8").count("<item ")
            break
    if os.environ.get("FAKE_BAMBU_LOG"):
        with open(os.environ["FAKE_BAMBU_LOG"], "a", encoding="utf-8") as f:
            f.write(json.dumps(info) + "\n")
    ordner = opt.get("--outputdir", ".")
    if modus == "fehler":
        with open(os.path.join(ordner, "result.json"), "w") as f:
            json.dump({"return_code": -50, "error_string": "Nachgestellter Fehler: Filament-Zuordnung"}, f)
        print("[error] slicing failed")
        return 1
    if modus == "nichts":
        return 0
    if not eingaben or not all(os.path.isfile(e) for e in eingaben):
        print("Eingabe fehlt")
        return 2
    gcode = ["; HEADER_BLOCK_START", "; total estimated time: 1h 2m 3s", "; HEADER_BLOCK_END",
             "M620 S0A ; Filament wechseln", "T0", "M621 S0A", "G1 X10 Y10 E1", "T255", "T1000", "G1 X20 Y20 E2"]
    if modus == "t65535":
        gcode += ["M620 S65535A", "T65535", "M621 S65535A"]
    gcode += ["T1", "G1 X30 Y30 E3", "M400"]
    slice_info = ('<?xml version="1.0" encoding="UTF-8"?><config><plate><metadata key="index" value="1"/>'
                  '<metadata key="prediction" value="3723"/><metadata key="weight" value="12.34"/>'
                  '<filament id="1" type="PLA" color="#FF8800" used_m="3.9" used_g="11.5"/>'
                  '<filament id="2" type="PETG" color="#FFFFFF" used_m="0.3" used_g="0.84"/>'
                  '<warning msg="Nachgestellte Warnung" level="1" error_code="1"/></plate></config>')
    aus = opt["--export-3mf"]
    if not os.path.isabs(aus):
        aus = os.path.join(ordner, aus)
    with zipfile.ZipFile(aus, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("Metadata/plate_1.gcode", "\n".join(gcode) + "\n")
        z.writestr("Metadata/slice_info.config", slice_info)
        z.writestr("Metadata/plate_1.png", PNG)
        z.writestr("3D/3dmodel.model", '<?xml version="1.0"?><model xmlns="http://schemas.microsoft.com/3dmanufacturing/core/2015/02"/>')
    with open(os.path.join(ordner, "result.json"), "w") as f:
        json.dump({"return_code": 0, "error_string": "Success."}, f)
    print("slicing finished")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
