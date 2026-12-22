#!/usr/bin/env python3
"""Erkennungstest – das neue KI-Modell für den Vergleich alt gegen neu (Plan «kivergleich», Besitzer 22.12.2026).

Modell: NanoDet-Plus-m-1.5x, 416 px (RangiLyu/nanodet, Apache-2.0, 80 COCO-Klassen, COCO mAP 34.1 laut Autor). Die ONNX-Datei kommt
unverändert von der offiziellen Release-Seite, die Prüfsumme muss stimmen. Nichts davon liegt im Repository.
  python3 ki_modell.py holen ORDNER                 # moveeye_model.onnx + moveeye_model.json (Beschreibung für Teil 195)
  python3 ki_modell.py testbau ORDNER --repo STAND  # Programm aus STAND/quelle/ nur für den Test (gleiche Nummer, keine Veröffentlichung;
                                                    # schreibt nichts nach STAND, die letzte Zeile ist der Pfad)"""
import argparse
import hashlib
import json
import os
import sys
import urllib.request

URL = "https://github.com/RangiLyu/nanodet/releases/download/v1.0.0-alpha-1/nanodet-plus-m-1.5x_416.onnx"
SHA = "be3a96588c5a551ebd2133a915acff67034d6c2a03f8fb5f8042ad0c414eff34"
GROESSE = 9893045
KLASSEN = ("person,bicycle,car,motorcycle,airplane,bus,train,truck,boat,traffic light,fire hydrant,stop sign,parking meter,bench,bird,"
           "cat,dog,horse,sheep,cow,elephant,bear,zebra,giraffe,backpack,umbrella,handbag,tie,suitcase,frisbee,skis,snowboard,"
           "sports ball,kite,baseball bat,baseball glove,skateboard,surfboard,tennis racket,bottle,wine glass,cup,fork,knife,spoon,"
           "bowl,banana,apple,sandwich,orange,broccoli,carrot,hot dog,pizza,donut,cake,chair,couch,potted plant,bed,dining table,"
           "toilet,tv,laptop,mouse,remote,keyboard,cell phone,microwave,oven,toaster,sink,refrigerator,book,clock,vase,scissors,"
           "teddy bear,hair drier,toothbrush").split(",")
SCORE = [0.2, 0.8]            # NanoDet: Rauschen 0.2–0.4, sichere Funde ab etwa 0.6 -> auf 0..1 gestreckt
SCHWELLE = 0.333              # = roh 0.40 bei Regler 0.5 (Prüfsatz: gleich viele Fehlalarme wie SSD);
                              # «Person» braucht mehr: Teil 195 OWN_AI_MIN (0.5 = roh 0.50)


def beschreibung():
    return {"format": "moveeye-model-1", "version": "nanodet-plus-m-1.5x-416", "decode": "nanodet", "score": SCORE, "classes": KLASSEN,
            "input": 416, "file": "moveeye_model.onnx", "url": URL, "sha256": SHA, "size": GROESSE, "conf": {k: SCHWELLE for k in KLASSEN},
            "licence": "Apache-2.0, Copyright 2020-2021 RangiLyu"}


def sha_datei(p):
    with open(p, "rb") as f:
        return hashlib.sha256(f.read()).hexdigest()


def holen(ordner):
    os.makedirs(ordner, exist_ok=True)
    ziel = os.path.join(ordner, "moveeye_model.onnx")
    if not (os.path.isfile(ziel) and sha_datei(ziel) == SHA):
        with urllib.request.urlopen(URL, timeout=120) as r:
            d = r.read(GROESSE + 1)
        if hashlib.sha256(d).hexdigest() != SHA:
            sys.exit("Prüfsumme falsch: %s" % URL)
        with open(ziel + ".neu", "wb") as f:
            f.write(d)
        os.replace(ziel + ".neu", ziel)
    with open(os.path.join(ordner, "moveeye_model.json"), "w", encoding="utf-8") as f:
        json.dump(beschreibung(), f, indent=1)
    print("Modell ok:", ziel, SHA)


def testbau(ordner, repo):
    os.makedirs(ordner, exist_ok=True)
    sys.path.insert(0, os.path.join(os.path.abspath(repo), "werkzeuge"))
    import bauen
    text, ents, v, zeilen = bauen.zusammensetzen_klein(None)
    ziel = os.path.join(os.path.abspath(ordner), os.path.basename(bauen.dateiname(v)))
    with open(ziel, "w", encoding="utf-8", newline="") as f:
        f.write(text)
    if ents:
        with open(os.path.join(ordner, bauen.zd_name(v)), "wb") as f:
            f.write(bauen.zd_bytes(v, ents, zeilen))
    print(ziel)


def main():
    ap = argparse.ArgumentParser(description="neues KI-Modell für den Vergleich holen / Testbau aus quelle/")
    ap.add_argument("was", choices=("holen", "testbau"))
    ap.add_argument("ordner")
    ap.add_argument("--repo", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", ".."))
    a = ap.parse_args()
    if a.was == "holen":
        holen(a.ordner)
    else:
        testbau(a.ordner, a.repo)


if __name__ == "__main__":
    main()
