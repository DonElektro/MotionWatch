#!/usr/bin/env python3
"""Ton in der Kiosk-Sitzung (Nr. sim-61): ton_dienst() aus simulator3d/beilagen_linux/kiosk_sitzung.sh mit nachgemachten Befehlen
(pactl, systemctl, pulseaudio, pipewire-pulse) - ohne echten Ton, ohne Kiosk, Dauer wenige Sekunden.
  python3 werkzeuge/kiosk_ton_test.py
Prüft: läuft der Dienst, wird nichts gestartet; fehlt er, startet PipeWire bzw. PulseAudio; ohne pactl, ohne Dienst oder wenn ein
Befehl hängt, kommt trotzdem Erfolg zurück (der Simulator startet immer); die Schleife ruft es vor jedem Start auf."""
import os
import re
import subprocess
import sys
import tempfile
import time

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
S = open(os.path.join(R, "simulator3d/beilagen_linux/kiosk_sitzung.sh"), encoding="utf-8").read()
fehler = []


def ok(b, was):
    print(("ok   " if b else "ROT  ") + was)
    if not b:
        fehler.append(was)


def lauf(befehle, laeuft=False):
    """[Exit-Code, Protokoll, Aufrufe, Sekunden] - «laeuft» = die Datei, die pactl info gut macht, ist schon da"""
    with tempfile.TemporaryDirectory() as d:
        for n in ("timeout", "date", "id", "head", "grep", "touch", "sleep", "bash", "cat"):
            os.symlink(subprocess.check_output(["which", n], text=True).strip(), os.path.join(d, n))
        for n, t in befehle.items():
            p = os.path.join(d, n)
            with open(p, "w") as f:
                f.write("#!/bin/bash\necho \"%s $*\" >> \"$W/aufrufe\"\n%s\n" % (n, t))
            os.chmod(p, 0o755)
        if laeuft:
            open(os.path.join(d, "da"), "w").close()
        kopf = "set -u\nLOGDIR=\"$W\"\n" + re.search(r"^log\(\).*$", S, re.M).group(0) + "\n" + FUNK + "\nton_dienst\n"
        t0 = time.time()
        r = subprocess.run([os.path.join(d, "bash"), "-c", kopf], env={"PATH": d, "W": d, "HOME": d}, timeout=60)

        def lies(n):
            p = os.path.join(d, n)
            return open(p, encoding="utf-8").read() if os.path.exists(p) else ""
        return r.returncode, lies("sitzung.log"), lies("aufrufe"), time.time() - t0


PACTL = ('case "$1" in info) [ -e "$W/da" ] ;; list) echo "0 probe x" ;; get-sink-mute) echo "Mute: no" ;; '
         'get-sink-volume) echo "Volume: 1 / 40% / 2 dB" ;; esac')
m = re.search(r"^ton_da\(\).*?^ton_dienst\(\).*?^}$", S, re.M | re.S)
ok(m is not None, "kiosk_sitzung.sh hat ton_dienst()")
if m:
    FUNK = m.group(0)
    i, j = S.find("\n\t\tton_dienst\n"), S.find('log "Simulator startet: $SIM')
    ok(0 < i < j, "die Schleife ruft es vor dem Start des Simulators auf")
    alles = {"pactl": PACTL, "systemctl": 'touch "$W/da"', "pipewire-pulse": "", "pulseaudio": 'touch "$W/da"'}
    rc, log, auf, _ = lauf(alles, True)
    ok(rc == 0 and "systemctl" not in auf and "pulseaudio" not in auf, "Dienst läuft: nichts gestartet")
    ok("1 Ausgänge, Mute: no, 40%" in log, "Protokoll: Ausgänge, stumm, Lautstärke")
    rc, log, auf, _ = lauf(alles)
    ok(rc == 0 and "pipewire-pulse.socket" in auf and "pulseaudio --start" not in auf and "gestartet" in log, "PipeWire gestartet")
    rc, log, auf, _ = lauf({k: v for k, v in alles.items() if k != "pipewire-pulse"})
    ok(rc == 0 and "systemctl" not in auf and "pulseaudio --start" in auf and "gestartet" in log, "PulseAudio gestartet")
    rc, log, auf, _ = lauf({"pactl": PACTL})
    ok(rc == 0 and "bleibt stumm" in log, "kein Ton-Dienst installiert: Erfolg, steht im Protokoll")
    rc, log, auf, _ = lauf({})
    ok(rc == 0 and "pactl fehlt" in log, "ohne pactl: Erfolg")
    rc, log, auf, s = lauf({"pactl": "sleep 30", "systemctl": "sleep 30", "pipewire-pulse": "", "pulseaudio": "sleep 30"})
    ok(rc == 0 and s < 30, "alles hängt: nach %.0f s geht es trotzdem weiter" % s)
print("Kiosk-Ton-Test OK" if not fehler else "Kiosk-Ton-Test: %d Fehler" % len(fehler))
sys.exit(1 if fehler else 0)
