#!/bin/bash
# Köpfe-Pakete der Spielfigur (figur_kopf.gd PAKETE) in die Simulator-Pakete Windows und Linux: legt simulator3d/pakete/koepfe_v1.zip
# (fein) und koepfe_leicht_v1.zip (einfach) in <ordner>/figuren/ - wie menschen_ins_paket.sh. Fehlen sie (Update nur des Programms,
# Web), lädt figur_kopf.gd die passende Fassung nach.
#   werkzeuge/koepfe_ins_paket.sh <ordner MoveEyeSim3D>
#   werkzeuge/koepfe_ins_paket.sh --eintragen      nach einem neuen Bau: Grösse und SHA-256 in figur_kopf.gd nachführen
# Stimmen Grösse oder Prüfsumme nicht, bricht das Packen ab.
set -e
D="$1"
R="$(cd "$(dirname "$(readlink -f "$0")")/.." && pwd)"
G="$R/simulator3d/scripts/figur_kopf.gd"
[ "$D" = "--eintragen" ] || [ -d "$D" ] || { echo "koepfe_ins_paket.sh <ordner> | --eintragen"; exit 2; }
for n in PAKET_FEIN:koepfe_v1.zip PAKET_EINFACH:koepfe_leicht_v1.zip; do
	k="${n%%:*}"; f="${n#*:}"; Q="$R/simulator3d/pakete/$f"
	[ -s "$Q" ] || { echo "Köpfe-Paket fehlt: $Q"; exit 1; }
	ist="[\"$f\", $(stat -c %s "$Q"), \"$(sha256sum "$Q" | cut -c1-64)\"]"
	if [ "$D" = "--eintragen" ]; then
		sed -i "s|^const $k := .*|const $k := $ist|" "$G"
		continue
	fi
	grep -qF "const $k := $ist" "$G" || { echo "Köpfe-Paket $f: Grösse oder Prüfsumme stimmt nicht mit figur_kopf.gd"; exit 1; }
	mkdir -p "$D/figuren"
	cp "$Q" "$D/figuren/$f"
	chmod 755 "$D/figuren"; chmod 644 "$D/figuren/$f"
	echo "Köpfe-Paket: figuren/$f ($(stat -c %s "$Q") Bytes)"
done
