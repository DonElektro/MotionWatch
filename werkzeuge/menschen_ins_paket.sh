#!/bin/bash
# Menschen-Paket in die Simulator-Pakete Windows und Linux (Besitzer 30.11.2026): legt simulator3d/pakete/menschen_v1.zip als
# <ordner>/figuren/menschen_v1.zip neben das Programm - dort sucht figur_mensch.gd (OS.get_executable_path()/figuren/), so
# braucht ein neu ausgepackter Simulator keinen Download. Fehlt es (z. B. nach einem Update, das nur das Programm ersetzt),
# lädt figur_pflicht.gd es wie bisher nach; das Web lädt es immer nach.
#   werkzeuge/menschen_ins_paket.sh <ordner MoveEyeSim3D>
# Grösse und SHA-256 kommen aus simulator3d/scripts/figur_mensch.gd (MPACK_SIZE / MPACK_SHA) - stimmt die Datei nicht, bricht
# das Packen ab (lieber kein Paket als ein falsches). Aufgerufen von windows_paket.sh und linux_paket.sh (nicht im Pi-Paket).
set -e
D="$1"
[ -d "$D" ] || { echo "menschen_ins_paket.sh <ordner>"; exit 2; }
R="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
Q="$R/simulator3d/pakete/menschen_v1.zip"
G="$R/simulator3d/scripts/figur_mensch.gd"
size=$(sed -n 's/^const MPACK_SIZE := \([0-9][0-9]*\).*/\1/p' "$G")
sha=$(sed -n 's/^const MPACK_SHA := "\([0-9a-f]\{64\}\)".*/\1/p' "$G")
[ -n "$size" ] && [ -n "$sha" ] || { echo "Menschen-Paket: MPACK_SIZE / MPACK_SHA fehlen in figur_mensch.gd"; exit 1; }
[ -s "$Q" ] || { echo "Menschen-Paket fehlt: $Q"; exit 1; }
[ "$(stat -c %s "$Q")" = "$size" ] || { echo "Menschen-Paket: Grösse $(stat -c %s "$Q") statt $size"; exit 1; }
[ "$(sha256sum "$Q" | cut -c1-64)" = "$sha" ] || { echo "Menschen-Paket: Prüfsumme stimmt nicht"; exit 1; }
mkdir -p "$D/figuren"
cp "$Q" "$D/figuren/menschen_v1.zip"
chmod 755 "$D/figuren"; chmod 644 "$D/figuren/menschen_v1.zip"
echo "Menschen-Paket: figuren/menschen_v1.zip ($size Bytes, sha256 ${sha:0:12}…)"
