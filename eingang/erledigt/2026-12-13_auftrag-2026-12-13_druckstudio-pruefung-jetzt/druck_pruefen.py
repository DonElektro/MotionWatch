#!/usr/bin/env python3
"""Nur lesende Prüfung: Bambu Studio (Flatpak) auf dem Pi + Drucker im Netz.

Aufruf: python3 druck_pruefen.py <schritt>
  schritt = sys | info | slice | slice_profil | netz
Nichts wird installiert, nichts ausserhalb der Kopie geändert, nichts an Drucker gesendet.
"""
import glob
import ipaddress
import os
import re
import socket
import subprocess
import sys
import time

KOPIE = os.path.dirname(os.path.abspath(__file__))
APP = "com.bambulab.BambuStudio"
ECHT_HOME = "/home/kevlaschef"
STL = os.path.join(KOPIE, "wuerfel.stl")
OUT = os.path.join(KOPIE, "wuerfel.gcode.3mf")

MAC_RE = re.compile(r"\b([0-9a-fA-F]{2}[:-]){5}[0-9a-fA-F]{2}\b")
SERIAL_RE = re.compile(r"\b[0-9][0-9A-Z]{14}\b")


def maske(t):
    t = MAC_RE.sub("…", t)
    t = SERIAL_RE.sub("…", t)
    return t


def run(cmd, timeout=60, tail=15):
    print("$ " + " ".join(cmd))
    t0 = time.time()
    try:
        p = subprocess.run(cmd, capture_output=True, text=True, timeout=timeout,
                           stdin=subprocess.DEVNULL)
        rc = p.returncode
        out = (p.stdout or "") + (p.stderr or "")
    except subprocess.TimeoutExpired as e:
        rc = "TIMEOUT"
        out = ""
        for x in (e.stdout, e.stderr):
            if x:
                out += x.decode("utf-8", "replace") if isinstance(x, bytes) else x
    except FileNotFoundError as e:
        rc = "FEHLT"
        out = str(e)
    dt = time.time() - t0
    lines = maske(out).rstrip().splitlines()
    if tail and len(lines) > tail:
        print("  … (%d Zeilen, letzte %d)" % (len(lines), tail))
        lines = lines[-tail:]
    for ln in lines:
        print("  " + ln)
    print("  -> Exit %s, Dauer %.1f s" % (rc, dt))
    return rc, out, dt


def schritt_sys():
    print("DISPLAY=%r WAYLAND_DISPLAY=%r HOME=%r" % (os.environ.get("DISPLAY"),
          os.environ.get("WAYLAND_DISPLAY"), os.environ.get("HOME")))
    run(["vcgencmd", "measure_temp"], 10)
    run(["free", "-h"], 10)


def schritt_info():
    run(["flatpak", "info", APP], 30)
    rc, out, _ = run(["flatpak", "run", APP, "--help"], 60, tail=0)
    for f in ("--slice", "--export-3mf", "--load-settings", "--load-filaments", "--outputdir"):
        print("  Option %s: %s" % (f, "ja" if f in out else "nein"))


def wuerfel_stl(a=20.0):
    v = [(x, y, z) for x in (0, a) for y in (0, a) for z in (0, a)]
    def P(i):
        return v[i]
    # 12 Dreiecke (Index: x*4+y*2+z)
    tris = [
        ((0, 0, -1), (0, 2, 6)), ((0, 0, -1), (0, 6, 4)),
        ((0, 0, 1), (1, 5, 7)), ((0, 0, 1), (1, 7, 3)),
        ((0, -1, 0), (0, 4, 5)), ((0, -1, 0), (0, 5, 1)),
        ((0, 1, 0), (2, 3, 7)), ((0, 1, 0), (2, 7, 6)),
        ((-1, 0, 0), (0, 1, 3)), ((-1, 0, 0), (0, 3, 2)),
        ((1, 0, 0), (4, 6, 7)), ((1, 0, 0), (4, 7, 5)),
    ]
    s = ["solid wuerfel"]
    for n, idx in tris:
        s.append("  facet normal %g %g %g" % n)
        s.append("    outer loop")
        for i in idx:
            s.append("      vertex %g %g %g" % P(i))
        s.append("    endloop")
        s.append("  endfacet")
    s.append("endsolid wuerfel")
    with open(STL, "w") as f:
        f.write("\n".join(s) + "\n")
    print("STL geschrieben: %s (%d Bytes)" % (os.path.basename(STL), os.path.getsize(STL)))


def ergebnis():
    if os.path.exists(OUT):
        print("AUSGABE: %s, %d Bytes" % (os.path.basename(OUT), os.path.getsize(OUT)))
    else:
        print("AUSGABE: keine Datei")
    extra = [p for p in glob.glob(os.path.join(KOPIE, "*.gcode*")) if p != OUT]
    for p in extra:
        print("  weitere Datei: %s, %d Bytes" % (os.path.basename(p), os.path.getsize(p)))


def schritt_slice():
    wuerfel_stl()
    run(["vcgencmd", "measure_temp"], 10)
    run(["flatpak", "run", "--filesystem=" + KOPIE, APP, "--slice", "0",
         "--export-3mf", OUT, STL], 300)
    run(["vcgencmd", "measure_temp"], 10)
    ergebnis()


def profil_orte():
    orte = [os.path.join(ECHT_HOME, ".var/app", APP, "config/BambuStudio/system")]
    try:
        loc = subprocess.run(["flatpak", "info", "--show-location", APP], capture_output=True,
                             text=True, timeout=30).stdout.strip()
        if loc:
            orte.append(os.path.join(loc, "files/share/BambuStudio/profiles"))
    except Exception as e:
        print("show-location: %s" % e)
    return orte


def finde(orte, muster):
    treffer = []
    for o in orte:
        treffer += glob.glob(os.path.join(o, "**", muster), recursive=True)
    return sorted(treffer)


def _lade_name(ordner, name):
    import json
    p = os.path.join(ordner, name + ".json")
    if not os.path.exists(p):
        raise FileNotFoundError("Profil fehlt: " + name)
    with open(p) as f:
        return json.load(f)


def _aufloesen(ordner, d, tiefe=0):
    if tiefe > 20:
        raise RuntimeError("Vererbung zu tief")
    voll = {}
    eltern = d.get("inherits")
    if eltern:
        voll.update(_aufloesen(ordner, _lade_name(ordner, eltern), tiefe + 1))
    for inc in d.get("include", []) or []:
        voll.update(_aufloesen(ordner, _lade_name(ordner, inc), tiefe + 1))
    voll.update(d)
    return voll


def flach(pfad):
    import json
    d = json.load(open(pfad))
    voll = _aufloesen(os.path.dirname(pfad), d)
    for k in ("inherits", "include"):
        voll.pop(k, None)
    ziel_dir = os.path.join(KOPIE, "profile_flach")
    os.makedirs(ziel_dir, exist_ok=True)
    ziel = os.path.join(ziel_dir, os.path.basename(pfad))
    with open(ziel, "w") as f:
        json.dump(voll, f, indent=1)
    print("Flach: %s (%d Schlüssel)" % (os.path.basename(pfad), len(voll)))
    return ziel


def schritt_slice_profil():
    orte = profil_orte()
    for o in orte:
        print("Ort: %s (vorhanden: %s)" % (o, os.path.isdir(o)))
    m = finde(orte, "*Bambu Lab H2D*.json")
    pr = finde(orte, "*@BBL H2D*.json")
    print("Maschinen-Profile H2D (Dateinamen):")
    for p in m:
        print("  " + os.path.basename(p))
    proc = [p for p in pr if "/process/" in p]
    fil = [p for p in pr if "/filament/" in p]
    print("Prozess-Profile H2D: %d, z.B. %s" % (len(proc), [os.path.basename(p) for p in proc[:5]]))
    print("Filament-Profile H2D: %d, z.B. %s" % (len(fil), [os.path.basename(p) for p in fil[:5]]))
    bn = os.path.basename
    mach = [p for p in m if "/machine/" in p and bn(p) == "Bambu Lab H2D 0.4 nozzle.json"]
    pro = [p for p in proc if bn(p) == "0.20mm Standard @BBL H2D.json"]
    fi = [p for p in fil if bn(p) == "Bambu PLA Basic @BBL H2D.json"]
    if "x1c" in sys.argv[2:]:
        # Gegenprobe mit Ein-Düsen-Drucker: liegt es am H2D-Profil oder am fehlenden DISPLAY?
        mach = finde(orte[:1], "machine/Bambu Lab X1 Carbon 0.4 nozzle.json")
        pro = finde(orte[:1], "process/0.20mm Standard @BBL X1C.json")
        fi = finde(orte[:1], "filament/Bambu PLA Basic @BBL X1C.json")
    for name, l in (("Maschine", mach), ("Prozess", pro), ("Filament", fi)):
        print("Gewählt %s: %s" % (name, bn(l[0]) if l else "–"))
    if not mach or not pro:
        print("Kein passendes H2D-Profil gefunden -> kein Versuch mit --load-settings")
        return
    if "flach" in sys.argv[2:]:
        # Vererbung (inherits/include) auflösen, volle Kopie nur in die Kopie schreiben
        mach = [flach(mach[0])]
        pro = [flach(pro[0])]
        fi = [flach(fi[0])] if fi else fi
    if not os.path.exists(STL):
        wuerfel_stl()
    fs = ["--filesystem=" + KOPIE]
    for p in (mach[0], pro[0]) + ((fi[0],) if fi else ()):
        d = os.path.dirname(p)
        if not d.startswith(KOPIE) and not d.startswith("/var/lib/flatpak") and ECHT_HOME in d:
            fs.append("--filesystem=" + d + ":ro")
    cmd = ["flatpak", "run"] + sorted(set(fs)) + [APP, "--slice", "0",
           "--load-settings", mach[0] + ";" + pro[0]]
    if fi:
        # H2D hat zwei Düsen: Filament für beide Extruder laden
        cmd += ["--load-filaments", fi[0] + ";" + fi[0]]
        if "ids" in sys.argv[2:]:
            cmd += ["--load-filament-ids", "1"]
    if "--" in sys.argv:
        cmd += sys.argv[sys.argv.index("--") + 1:]
    cmd += ["--export-3mf", OUT, STL]
    run(["vcgencmd", "measure_temp"], 10)
    run(cmd, 300)
    run(["vcgencmd", "measure_temp"], 10)
    run(["free", "-h"], 10)
    ergebnis()


def schritt_netz():
    rc, out, _ = run(["ip", "neigh"], 10, tail=40)
    ips = []
    for ln in out.splitlines():
        teile = ln.split()
        if not teile:
            continue
        try:
            ip = ipaddress.ip_address(teile[0])
        except ValueError:
            continue
        if ip.version == 4 and ip.is_private and "FAILED" not in ln:
            ips.append(str(ip))
    ips = sorted(set(ips), key=lambda s: tuple(int(x) for x in s.split(".")))
    print("Prüfe %d IPs auf Port 8883/990 (nur verbinden/schliessen)" % len(ips))
    drucker = []
    for ip in ips:
        offen = {}
        for port in (8883, 990):
            s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
            s.settimeout(1.0)
            try:
                offen[port] = s.connect_ex((ip, port)) == 0
            except OSError:
                offen[port] = False
            finally:
                s.close()
        print("  %s: 8883=%s 990=%s" % (ip, "offen" if offen[8883] else "zu",
                                         "offen" if offen[990] else "zu"))
        if offen[8883] and offen[990]:
            drucker.append(ip)
    print("DRUCKER (beide offen): %s" % (drucker or "keiner"))


if __name__ == "__main__":
    s = sys.argv[1] if len(sys.argv) > 1 else "sys"
    {"sys": schritt_sys, "info": schritt_info, "slice": schritt_slice,
     "slice_profil": schritt_slice_profil, "netz": schritt_netz}[s]()
