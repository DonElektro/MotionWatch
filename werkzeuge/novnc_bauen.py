#!/usr/bin/env python3
"""noVNC für die Seite «🖥 Pi-Bildschirm (VNC)» (Teil 639zzzzzzzzzzzzb) – holen, prüfen, zu EINEM Skript bündeln.

Schreibt den Daten-Teil quelle/639zzzzzzzzzzzza_vnc_web_novnc.py (das Literal VNC_NOVNC_JS kommt beim Bauen von selbst in die
Zusatz-ZIP moveeye_daten_X_Y_Z.zip; die Hauptdatei kennt deren SHA-256 – die Signatur bürgt damit auch für noVNC).

Herkunft (fest, Besitzer 18.12.2026 21:15 «Lizenz prüfen, Herkunft/Prüfsumme dokumentieren»):
  * Paket: npm @novnc/novnc@NOVNC_VER (= Tag vNOVNC_VER von https://github.com/novnc/noVNC), SHA-256 der .tgz fest in NOVNC_TGZ_SHA256.
  * Lizenz: noVNC-Kern MPL-2.0 (Dateien unverändert, nur gebündelt, nicht verkleinert: die Kopfzeilen der Dateien bleiben),
    vendor/pako MIT (Lizenztext steht oben im Skript). Kein Teil von noVNC wird geändert.
  * Bündeln: esbuild ESBUILD_VER, Format ESM (noVNC braucht «await» auf oberster Ebene), Ziel es2022 (Safari ≥ 15, iOS ≥ 15).

  python3 werkzeuge/novnc_bauen.py            # holen (npm), prüfen, bündeln, Teil schreiben (braucht node / npm / Internet)
  python3 werkzeuge/novnc_bauen.py --pruefen  # nur prüfen: passt das Literal im Teil zur festen Prüfsumme? (ohne Netz)
"""
import argparse
import hashlib
import os
import re
import shutil
import subprocess
import sys
import tarfile
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
TEIL = os.path.join(REPO, "quelle", "639zzzzzzzzzzzza_vnc_web_novnc.py")
NOVNC_VER = "1.7.0"
NOVNC_TGZ_SHA256 = "32689f18d6abe96bc6530828a6bd0b9ae33bda07c083a6575ed255b5a8f2e903"
ESBUILD_VER = "0.28.2"

KOPF = '''#@ MoveEye – Teil 639zzzzzzzzzzzza: noVNC {ver} als EIN Skript (VNC_NOVNC_JS) für die Seite «🖥 Pi-Bildschirm (VNC)» (Teil 639zzzzzzzzzzzzb). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: web
#@ Einstieg: VNC_NOVNC_JS (Literal, kommt beim Bauen in die Zusatz-ZIP), VNC_NOVNC_SHA256, VNC_NOVNC_VER
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/vnc_bildschirm_test.py
#@ Entscheide: Pi-Bildschirm (VNC) im Browser mit noVNC, Dateien in die Zusatz-ZIP, Herkunft / Prüfsumme dokumentiert (Besitzer 18.12.2026 21:15)
# ----------------------------------------------------------------------------
# Geschrieben von werkzeuge/novnc_bauen.py – nicht von Hand ändern (neu: dort NOVNC_VER / NOVNC_TGZ_SHA256 setzen und laufen lassen).
# Herkunft:  npm @novnc/novnc@{ver} = https://github.com/novnc/noVNC (Tag v{ver}), Quelltext dort öffentlich.
#            SHA-256 der .tgz: {tgz}
# Lizenz:    noVNC-Kern MPL-2.0 (https://mozilla.org/MPL/2.0/), unverändert und nicht verkleinert gebündelt (Kopfzeilen der Dateien
#            bleiben); vendor/pako MIT (Lizenztext oben im Skript). Das Skript wird als eigene Datei /vnc/novnc.js ausgeliefert.
# Bündeln:   esbuild {esb} --bundle --format=esm --target=es2022 --legal-comments=inline (Einstieg: RFB nach window.MWRFB).
# SHA-256 des Skripts (VNC_NOVNC_JS, UTF-8): {sha}
# ----------------------------------------------------------------------------
VNC_NOVNC_VER = "{ver}"
VNC_NOVNC_SHA256 = "{sha}"
VNC_NOVNC_JS = r\'\'\'{js}\'\'\'
'''


def sha(b):
    return hashlib.sha256(b).hexdigest()


def holen(tmp):
    subprocess.run(["npm", "pack", "@novnc/novnc@" + NOVNC_VER, "--silent"], cwd=tmp, check=True, stdout=subprocess.DEVNULL)
    tgz = [f for f in os.listdir(tmp) if f.endswith(".tgz")]
    if len(tgz) != 1:
        sys.exit("npm pack: keine .tgz")
    p = os.path.join(tmp, tgz[0])
    d = sha(open(p, "rb").read())
    if d != NOVNC_TGZ_SHA256:
        sys.exit("FALSCHE Prüfsumme der noVNC-.tgz: %s (erwartet %s) – nichts geschrieben" % (d, NOVNC_TGZ_SHA256))
    with tarfile.open(p) as t:
        for m in t.getmembers():                              # only plain files below package/
            if not (m.isfile() or m.isdir()) or not m.name.startswith("package/") or ".." in m.name.split("/"):
                sys.exit("seltsamer Eintrag in der .tgz: " + m.name)
        t.extractall(tmp)
    return os.path.join(tmp, "package")


def buendeln(pkg):
    lic = open(os.path.join(pkg, "vendor", "pako", "LICENSE"), encoding="utf-8").read().strip()
    with open(os.path.join(pkg, "mw_einstieg.js"), "w") as f:
        f.write('import RFB from "./core/rfb.js";\nwindow.MWRFB = RFB;\nwindow.dispatchEvent(new Event("mwrfb"));\n')
    subprocess.run(["npx", "--yes", "esbuild@" + ESBUILD_VER, "mw_einstieg.js", "--bundle", "--format=esm", "--target=es2022",
                    "--legal-comments=inline", "--charset=utf8", "--outfile=novnc.js"], cwd=pkg, check=True)
    js = open(os.path.join(pkg, "novnc.js"), encoding="utf-8").read()
    head = ("/* noVNC %s for MoveEye (page 'Pi screen (VNC)'). noVNC is Copyright (C) The noVNC authors, https://github.com/novnc/noVNC\n"
            " * (tag v%s, npm @novnc/novnc@%s, .tgz SHA-256 %s). The noVNC core files are licensed under the Mozilla Public License 2.0\n"
            " * (https://mozilla.org/MPL/2.0/); they are bundled here unchanged (esbuild %s, not minified). vendor/pako:\n *\n"
            % (NOVNC_VER, NOVNC_VER, NOVNC_VER, NOVNC_TGZ_SHA256, ESBUILD_VER)
            + "\n".join(" * " + x if x else " *" for x in lic.splitlines()) + "\n */\n")
    js = head + js
    if "'''" in js or js.endswith("\\") or any(ord(c) > 127 for c in js):
        sys.exit("das Skript passt nicht in ein r'''…'''-Literal (''' / \\ am Ende / Nicht-ASCII)")
    return js


def teil_lesen():
    s = open(TEIL, encoding="utf-8").read()
    m = re.search(r'^VNC_NOVNC_SHA256 = "([0-9a-f]{64})"$', s, re.M)
    a = s.find("VNC_NOVNC_JS = r'''")
    if not m or a < 0:
        return None, None
    js = s[a + len("VNC_NOVNC_JS = r'''"):s.rindex("'''")]
    return m.group(1), js


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--pruefen", action="store_true")
    a = ap.parse_args()
    if a.pruefen:
        soll, js = teil_lesen()
        if soll is None:
            sys.exit("Teil ohne VNC_NOVNC_SHA256 / VNC_NOVNC_JS: " + TEIL)
        ist = sha(js.encode("utf-8"))
        if ist != soll or ("noVNC %s for MoveEye" % NOVNC_VER) not in js[:200]:
            sys.exit("noVNC im Teil passt NICHT zur Prüfsumme: %s (erwartet %s)" % (ist, soll))
        print("noVNC %s: Prüfsumme stimmt (%s, %d Bytes)" % (NOVNC_VER, ist, len(js)))
        return
    for prog in ("npm", "npx"):
        if not shutil.which(prog):
            sys.exit(prog + " fehlt (node / npm installieren)")
    tmp = tempfile.mkdtemp(prefix="novnc_")
    try:
        js = buendeln(holen(tmp))
        d = sha(js.encode("utf-8"))
        with open(TEIL, "w", encoding="utf-8") as f:
            f.write(KOPF.format(ver=NOVNC_VER, tgz=NOVNC_TGZ_SHA256, esb=ESBUILD_VER, sha=d, js=js))
        print("geschrieben: %s (noVNC %s, %d Bytes, SHA-256 %s)" % (os.path.relpath(TEIL, REPO), NOVNC_VER, len(js), d))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)


if __name__ == "__main__":
    main()
