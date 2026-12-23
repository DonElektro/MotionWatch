#!/usr/bin/env python3
"""Stimmproben für die noch stummen Figuren (Besitzer 23.12.2026, «Alle sprechen»: zuerst Proben, dann erst alles vertonen).
Läuft auf GitHub (Workflow «Sim-Pakete», auftrag=stimmproben, ruft proben.py). Nur Stimmen mit klar freier Lizenz (MODEL_CARD kommt mit):
Thorsten / Thorsten emotional / Kerstin (CC0), MLS (CC BY 4.0, viele Vorleser von Hörbüchern, namenlose Nummern).
  Schritt «suche»: alle Sprecher von MLS mit einem Satz, dazu Rückerkennung (faster-whisper) -> suche.json, suche/<nr>.ogg
  Schritt «proben»: PROBEN unten -> <figur>_<A|B|C>.mp3 + proben.json (Text, Rückerkennung)
Was läuft, steht in SCHRITT."""
import json
import os
import subprocess
import sys
import urllib.request

SCHRITT = "suche"
HF = "https://huggingface.co/rhasspy/piper-voices/resolve/v1.0.0/de/de_DE/"
MODELLE = {"thorsten": "thorsten/high/de_DE-thorsten-high", "emotional": "thorsten_emotional/medium/de_DE-thorsten_emotional-medium",
           "kerstin": "kerstin/low/de_DE-kerstin-low", "mls": "mls/medium/de_DE-mls-medium"}
SUCH_SATZ = "Die Karte ist ganz. Der Weg geht hinauf zum Biwak. Los, Maggie, die Sonne wartet nicht!"
PROBEN = {}


def modell(nm, tmp):
    p = os.path.join(tmp, os.path.basename(MODELLE[nm]) + ".onnx")
    for ext in (".onnx", ".onnx.json"):
        z = p[:-5] + ext
        if not os.path.exists(z):
            urllib.request.urlretrieve(HF + MODELLE[nm] + ext, z)
    return p


def karte(nm, out):
    urllib.request.urlretrieve(HF + os.path.dirname(MODELLE[nm]) + "/MODEL_CARD", os.path.join(out, "MODEL_CARD_%s.txt" % nm))


def sprechen(nm, zeilen, tmp, tempo=1.0, pause=0.35):
    """zeilen: [{"text", "speaker_id", "output_file"}] in einem Aufruf (das Modell wird einmal geladen)"""
    pb = "./piper/piper" if os.path.exists("./piper/piper") else "piper"
    subprocess.run([pb, "--model", modell(nm, tmp), "--length_scale", str(tempo), "--sentence_silence", str(pause), "--json-input"],
                   input="\n".join(json.dumps(z, ensure_ascii=False) for z in zeilen).encode("utf-8") + b"\n", check=True, stdout=subprocess.DEVNULL,
                   stderr=subprocess.DEVNULL, timeout=1500)


def hoerer():
    """Rückerkennung: faster-whisper «small» auf dem Runner; fehlt es, bleibt das Feld leer"""
    try:
        subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--break-system-packages", "faster-whisper"], check=True, timeout=400)
        import site
        site.addsitedir(site.getusersitepackages())             # (gerade erst angelegt: Python kennt den Ordner noch nicht)
        from faster_whisper import WhisperModel
        m = WhisperModel("small", device="cpu", compute_type="int8")
        import numpy as np

        def hoer(p):                                           # ffmpeg liest (PyAV des Pakets passt nicht immer dazu)
            b = subprocess.run(["ffmpeg", "-v", "error", "-i", p, "-ac", "1", "-ar", "16000", "-f", "f32le", "-"], capture_output=True, check=True).stdout
            return " ".join(s.text.strip() for s in m.transcribe(np.frombuffer(b, np.float32), language="de", beam_size=1)[0])
        return hoer
    except Exception as e:  # noqa: BLE001
        print("Rückerkennung fehlt:", e, flush=True)
        return lambda p: None


def ffmpeg(src, ziel, filt, codec):
    subprocess.run(["ffmpeg", "-v", "error", "-y", "-i", src, "-af", filt, "-ac", "1", "-ar", "22050"] + codec + [ziel], check=True, timeout=120)


OGG = ["-c:a", "libvorbis", "-q:a", "3"]
MP3 = ["-c:a", "libmp3lame", "-q:a", "4"]
LAUT = "loudnorm=I=-16:TP=-1.5"


def suche(out, tmp):
    karte("mls", out)
    os.makedirs(os.path.join(out, "suche"))
    n = json.load(open(modell("mls", tmp) + ".json"))["num_speakers"]
    wavs = [os.path.join(tmp, "%03d.wav" % i) for i in range(n)]
    sprechen("mls", [{"text": SUCH_SATZ, "speaker_id": i, "output_file": w} for i, w in enumerate(wavs)], tmp, 0.65)   # MLS liest sehr langsam vor
    hoer = hoerer()
    res = {}
    for i, w in enumerate(wavs):
        ffmpeg(w, os.path.join(out, "suche", "%03d.ogg" % i), LAUT, OGG)
        res[i] = hoer(w)
    json.dump({"satz": SUCH_SATZ, "gehoert": res}, open(os.path.join(out, "suche.json"), "w"), ensure_ascii=False, indent=1)


def proben(out, tmp):
    hoer = hoerer()
    res = {}
    for nm in sorted({p["modell"] for p in PROBEN.values()}):
        karte(nm, out)
    for name, p in PROBEN.items():
        wav = os.path.join(tmp, name + ".wav")
        z = {"text": p["sprich"], "output_file": wav}
        if "nr" in p:
            z["speaker_id"] = p["nr"]
        sprechen(p["modell"], [z], tmp, p.get("tempo", 1.0))
        filt = ",".join(x for x in (p.get("filter", ""), LAUT) if x)
        ziel = os.path.join(out, name + ".mp3")
        ffmpeg(wav, ziel, filt, MP3)
        ffmpeg(wav, os.path.join(out, name + ".ogg"), filt, OGG)
        res[name] = dict(p, gehoert=hoer(ziel))
        print("ok", name, res[name]["gehoert"], flush=True)
    json.dump(res, open(os.path.join(out, "proben.json"), "w"), ensure_ascii=False, indent=1)


def main(out):
    tmp = os.path.abspath("stimmen_tmp")
    os.makedirs(tmp, exist_ok=True)
    out = os.path.abspath(out)
    os.makedirs(out, exist_ok=True)
    {"suche": suche, "proben": proben}[SCHRITT](out, tmp)


if __name__ == "__main__":
    main(sys.argv[1])
