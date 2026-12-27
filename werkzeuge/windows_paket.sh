#!/bin/bash
# Windows-Paket des Simulators packen (Simulator-Anhang, ab der Version nach Sim 3.67.2 im Workflow «Sim-Pakete»):
#   werkzeuge/windows_paket.sh <MoveEyeSim3D.exe> <ziel.zip>
# Inhalt wie bisher (simpack_lauf.sh): MoveEyeSim3D/MoveEyeSim3D.exe, die Konsolen-Fassung MoveEyeSim3D.console.exe (wenn sie
# neben der .exe liegt - Notfall-Start.bat braucht sie), die .bat aus simulator3d/beilagen/ und «Lies mich.txt»;
# ab Sim 3.86.0 dazu figuren/menschen_v1.zip (menschen_ins_paket.sh).
set -e
R="$(cd "$(dirname "$0")/.." && pwd)"
EXE="$1"; OUT="$2"
[ -s "$EXE" ] && [ -n "$OUT" ] || { echo "windows_paket.sh <MoveEyeSim3D.exe> <ziel.zip>"; exit 2; }
command -v zip >/dev/null 2>&1 || { echo "zip fehlt"; exit 1; }
W="$(mktemp -d)"
trap 'rm -rf -- "$W"' EXIT
mkdir -p "$W/MoveEyeSim3D"
cp "$EXE" "$W/MoveEyeSim3D/MoveEyeSim3D.exe"
K="$(dirname "$EXE")/MoveEyeSim3D.console.exe"
if [ -s "$K" ]; then cp "$K" "$W/MoveEyeSim3D/"; else echo "Hinweis: keine MoveEyeSim3D.console.exe neben der .exe"; fi
cp "$R"/simulator3d/beilagen/*.bat "$W/MoveEyeSim3D/"
cp "$R/simulator3d/Lies mich.txt" "$W/MoveEyeSim3D/"
bash "$R/werkzeuge/menschen_ins_paket.sh" "$W/MoveEyeSim3D"     # figuren/menschen_v1.zip (Besitzer 30.11.2026)
bash "$R/werkzeuge/koepfe_ins_paket.sh" "$W/MoveEyeSim3D"     # figuren/koepfe_v1.zip, koepfe_leicht_v1.zip (Spielfigur, 23.12.2026)
# PS5-Brücke (docs/PS5_Bruecke_Schnittstelle.md, 19.12.2026): die .exe baut der Workflow «PS5-Brücke» auf Windows und gibt
# sie hier mit PS5_BRUECKE_EXE herein -> MoveEyeSim3D/ps5_bruecke/ps5_bruecke.exe + LIESMICH.md. Ohne Variable kein Ordner
# (wie bisher); Variable gesetzt, Datei fehlt / keine Windows-Datei -> Abbruch (lieber kein Paket als ein falsches).
if [ -n "${PS5_BRUECKE_EXE:-}" ]; then
	[ -s "$PS5_BRUECKE_EXE" ] && [ "$(head -c 2 "$PS5_BRUECKE_EXE")" = "MZ" ] || { echo "PS5_BRUECKE_EXE fehlt oder ist keine Windows-Datei: $PS5_BRUECKE_EXE"; exit 1; }
	mkdir -p "$W/MoveEyeSim3D/ps5_bruecke"
	cp "$PS5_BRUECKE_EXE" "$W/MoveEyeSim3D/ps5_bruecke/ps5_bruecke.exe"
	cp "$R/simulator3d/beilagen/ps5_bruecke/LIESMICH.md" "$W/MoveEyeSim3D/ps5_bruecke/"
else
	echo "Hinweis: ohne ps5_bruecke.exe (PS5_BRUECKE_EXE nicht gesetzt)"
fi
# SpaceMouse (Freigabe Nr. sim-39): gleiches Muster, die .exe baut der Workflow «SpaceMouse» (SPACEMOUSE_EXE) -> MoveEyeSim3D/spacemouse/
if [ -n "${SPACEMOUSE_EXE:-}" ]; then
	[ -s "$SPACEMOUSE_EXE" ] && [ "$(head -c 2 "$SPACEMOUSE_EXE")" = "MZ" ] || { echo "SPACEMOUSE_EXE fehlt oder ist keine Windows-Datei: $SPACEMOUSE_EXE"; exit 1; }
	mkdir -p "$W/MoveEyeSim3D/spacemouse"
	cp "$SPACEMOUSE_EXE" "$W/MoveEyeSim3D/spacemouse/spacemouse.exe"
	cp "$R/simulator3d/beilagen/spacemouse/LIESMICH.md" "$R/simulator3d/beilagen/spacemouse/LIZENZ_hidapi.txt" "$W/MoveEyeSim3D/spacemouse/"
else
	echo "Hinweis: ohne spacemouse.exe (SPACEMOUSE_EXE nicht gesetzt)"
fi
case "$OUT" in /*) ;; *) OUT="$PWD/$OUT" ;; esac
rm -f "$OUT"
(cd "$W" && zip -q -9 -r "$OUT" MoveEyeSim3D)
echo "Windows-Paket: $OUT ($(stat -c %s "$OUT") Bytes)"
unzip -Z1 "$OUT" | sed 's/^/  /'
