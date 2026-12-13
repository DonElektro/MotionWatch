#!/usr/bin/env python3
"""Test der Flipper-App MoveEye (flipper/moveeye_app/) ohne Flipper und ohne Firmware-SDK – nur gcc.

1. Protokoll: me_proto.c mit werkzeuge/flipper_host/proto_test.c (Zeilen lesen / bauen, Zeilenpuffer, Umlaute, zu lange
   Zeilen), mit -Wall -Wextra -Werror und – wenn vorhanden – AddressSanitizer / UBSan.
2. Bildschirme: me_ui.c mit der Ersatz-Leinwand (werkzeuge/flipper_host/canvas_stub.c) – jeder Bildschirm wird
   gezeichnet, nichts darf über 128 × 64 hinausragen, nur ASCII (die Flipper-Schriften kennen keine Umlaute).
3. Stand: application.fam nennt die Quellen und das Icon (10 × 10 PNG), PROTOKOLL.md nennt jede Zeile, die
   me_proto.c kennt, Standard «Alarm unter 2 Sekunden» (alarm_ms 1500).

Die genaue Vorschau mit den echten Schriften macht werkzeuge/flipper_vorschau.py (braucht lib/u8g2 der Firmware).
Gebaut (.fap) wird im Workflow «Flipper-App» (.github/workflows/flipper_app.yml, ufbt, SDK 1.5.1).
"""
import os
import re
import shutil
import struct
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
APP = os.path.join(REPO, "flipper", "moveeye_app")
HOST = os.path.join(HIER, "flipper_host")
FEHLER = []


def fehler(text):
    FEHLER.append(text)
    print("FEHLER: " + text)


def gcc(ausgabe, quellen, mit_san):
    cc = os.environ.get("CC", "gcc")
    schalter = ["-std=c11", "-O1", "-g", "-Wall", "-Wextra", "-Werror", "-Wdouble-promotion", "-I" + HOST, "-I" + APP]
    if mit_san:
        schalter += ["-fsanitize=address,undefined", "-fno-sanitize-recover=all"]
    r = subprocess.run([cc] + schalter + ["-o", ausgabe] + quellen, capture_output=True, text=True)
    if r.returncode:
        print(r.stdout + r.stderr)
    return r.returncode == 0


def san_geht(tmp):
    probe = os.path.join(tmp, "probe.c")
    with open(probe, "w") as f:
        f.write("int main(void){return 0;}\n")
    r = subprocess.run([os.environ.get("CC", "gcc"), "-fsanitize=address,undefined", "-o",
                        os.path.join(tmp, "probe"), probe], capture_output=True)
    if r.returncode:
        return False
    return subprocess.run([os.path.join(tmp, "probe")], capture_output=True).returncode == 0


def laufen(name, befehl):
    r = subprocess.run(befehl, capture_output=True, text=True, timeout=120)
    print(r.stdout.rstrip())
    if r.returncode:
        print(r.stderr.rstrip())
        fehler("%s: Exit %d" % (name, r.returncode))
    return r


def stand_pruefen():
    fam = open(os.path.join(APP, "application.fam"), encoding="utf-8").read()
    for wort in ('appid="moveeye"', 'name="MoveEye"', 'entry_point="moveeye_app"', '"moveeye.c"', '"me_proto.c"',
                 '"me_ui.c"', 'fap_icon="moveeye_10px.png"'):
        if wort not in fam:
            fehler("application.fam: %s fehlt" % wort)
    with open(os.path.join(APP, "moveeye_10px.png"), "rb") as f:
        kopf = f.read(24)
    if kopf[:8] != b"\x89PNG\r\n\x1a\n" or struct.unpack(">II", kopf[16:24]) != (10, 10):
        fehler("Icon moveeye_10px.png ist kein PNG 10 × 10")
    proto_c = open(os.path.join(APP, "me_proto.c"), encoding="utf-8").read()
    proto_h = open(os.path.join(APP, "me_proto.h"), encoding="utf-8").read()
    doku = open(os.path.join(REPO, "flipper", "PROTOKOLL.md"), encoding="utf-8").read()
    gelesen = set(re.findall(r'me_gleich\(FELD\(0\), "([A-Z]+)"\)', proto_c))
    gebaut = set(re.findall(r'snprintf\(aus, gr, "([A-Z]+)[|\\]', proto_c))
    if not {"ST", "AL", "CF", "DIRS", "PING", "PONG", "OK"} <= gelesen:
        fehler("me_proto.c liest nicht alle Zeilen: %s" % sorted(gelesen))
    for art in sorted(gelesen | gebaut):
        if "`%s" % art not in doku:
            fehler("PROTOKOLL.md nennt die Zeile %s nicht" % art)
    for cmd in ("MODE", "LICHT", "GAESTE", "KOPF", "ZIEL"):
        if "CMD|%s" % cmd not in proto_c or "CMD\\|%s" % cmd not in doku:
            fehler("Befehl CMD|%s fehlt in me_proto.c oder PROTOKOLL.md" % cmd)
    # Funk-Klingeln (Paket 2): jede RF-Zeile, die me_proto.c liest oder baut, steht in PROTOKOLL.md
    rf = set(re.findall(r'me_gleich\(FELD\(1\), "([A-Z]+)"\)', proto_c)) | set(re.findall(r'"RF\|([A-Z]+)', proto_c))
    if not {"LEARN", "STOP", "SEND", "DEL", "NAME", "LIST", "LISTEN", "LEARNED", "KL", "END", "SENT", "ERR"} <= rf:
        fehler("me_proto.c: RF-Zeilen fehlen: %s" % sorted(rf))
    for w in sorted(rf):
        if "RF\\|%s" % w not in doku:
            fehler("PROTOKOLL.md nennt RF|%s nicht" % w)
    for w in ("rolling", "nosend", "region", "timeout", "unknown", "full", "sd", "busy", "tx", "stop"):
        if '"%s"' % w not in proto_c or "`%s`" % w not in doku:
            fehler("Fehlerwort %s fehlt in me_proto.c oder PROTOKOLL.md" % w)
    if not re.search(r'#define ME_APP_VERSION\s+"0\.2\.\d+"', proto_h):
        fehler("App-Version muss 0.2.x sein (Paket 2)")
    fam_src = re.search(r"sources=\[([^\]]*)\]", fam)
    if not fam_src or '"me_rf.c"' not in fam_src.group(1):
        fehler("application.fam: me_rf.c fehlt in sources")
    # Sub-GHz nur über die freigegebene API: keine furi_hal_subghz_* direkt, keine eigenen Register (Custom-Preset)
    rf_c = open(os.path.join(APP, "me_rf.c"), encoding="utf-8").read()
    if re.search(r"furi_hal_subghz_\w+\s*\(", rf_c) or "FuriHalSubGhzPresetCustom" in rf_c or "load_registers" in rf_c:
        fehler("me_rf.c: Sub-GHz nur über subghz_devices_* (keine Umgehung der Region)")
    for muss in ("furi_hal_region_is_frequency_allowed", "SubGhzProtocolTypeStatic", "SubGhzProtocolFlag_Send", "subghz_devices_set_tx"):
        if muss not in rf_c:
            fehler("me_rf.c: %s fehlt (Region / nur feste Codes)" % muss)
    m = re.search(r"#define ME_CF_ALARM_MS_STD (\d+)", proto_h)
    if not m or int(m.group(1)) >= 2000:
        fehler("Standard alarm_ms muss unter 2000 sein (Besitzer 12.12.2026)")
    m = re.search(r'#define ME_LINE_MAX\s+(\d+)', proto_h)
    if not m or int(m.group(1)) != 200:
        fehler("ME_LINE_MAX muss 200 sein (Protokoll)")
    # Flipper-Texte: nur ASCII in den Zeichen-Dateien (Kommentare dürfen Umlaute haben)
    for datei in ("me_ui.c", "moveeye.c"):
        for nr, zeile in enumerate(open(os.path.join(APP, datei), encoding="utf-8"), 1):
            code = zeile.split("//")[0]
            for text in re.findall(r'"((?:[^"\\]|\\.)*)"', code):
                if any(ord(ch) > 126 for ch in text):
                    fehler("%s:%d: Text mit Zeichen ausserhalb ASCII: %s" % (datei, nr, text))
    print("Stand: geprüft")


def main():
    if not shutil.which(os.environ.get("CC", "gcc")):
        print("gcc fehlt – Test übersprungen")
        return 0 if os.environ.get("CI") is None else 1
    with tempfile.TemporaryDirectory() as tmp:
        san = san_geht(tmp)
        print("Sanitizer: %s" % ("an" if san else "aus (nicht verfügbar)"))
        p = os.path.join(tmp, "proto_test")
        if gcc(p, [os.path.join(HOST, "proto_test.c"), os.path.join(APP, "me_proto.c")], san):
            laufen("Protokoll", [p])
        else:
            fehler("proto_test.c übersetzt nicht")
        s = os.path.join(tmp, "szenen")
        if gcc(s, [os.path.join(HOST, "szenen.c"), os.path.join(HOST, "canvas_stub.c"),
                   os.path.join(APP, "me_ui.c"), os.path.join(APP, "me_proto.c")], san):
            laufen("Bildschirme", [s])
        else:
            fehler("me_ui.c übersetzt nicht")
    stand_pruefen()
    if FEHLER:
        print("\n%d Fehler" % len(FEHLER))
        return 1
    print("\nFlipper-App: alles gut")
    return 0


if __name__ == "__main__":
    sys.exit(main())
