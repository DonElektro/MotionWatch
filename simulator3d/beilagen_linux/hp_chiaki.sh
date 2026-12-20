#!/bin/bash
# MoveEye Kiosk - chiaki-ng installieren (HP_FASSUNG 10, Besitzer 20.12.2026: «Knopf «chiaki-ng installieren»», ohne Befehle
# tippen). Läuft als root, aber nur über den Dienst moveeye-chiaki.service: die Pfad-Einheit moveeye-chiaki.path startet ihn,
# sobald der Benutzer des Kiosks die leere Wunsch-Datei /run/moveeye-spiel/chiaki_installieren anlegt (Knopf in der Karte
# «PS5-Brücke» des Simulators). Es zählt nur der NAME der Datei, der Inhalt wird nie gelesen; das Skript nimmt keine Angaben an
# und macht immer dasselbe:
#   1. fehlt «flatpak»: apt-get install flatpak (nur dieses Paket)
#   2. fehlt der Flathub-Remote (systemweit): flatpak remote-add --system --if-not-exists flathub <feste Adresse>
#   3. flatpak install --system -y flathub io.github.streetpea.Chiaki4deck   (ist es schon da: nichts)
# Fortschritt: /run/moveeye-chiaki/status.json (gehört root, für alle lesbar; nur feste Wörter) - der Simulator zeigt ihn.
# Protokoll: Zeilen «chiaki: …» in /var/log/moveeye-hp-update.log (StandardOutput des Dienstes). Koppeln mit der PS5 macht der
# Besitzer selbst in chiaki-ng. Kein sudo, keine polkit-Regel, kein Passwort. Schutz vor Schleifen wie hp_aus.sh: /run ist
# nach jedem Start leer, die Wunsch-Datei wird zuerst gelöscht, älter als ALT_S zählt sie nicht.
set -u
# nur zum Prüfen änderbar (hp_update_test.sh; systemd startet ohne diese Variablen)
WUNSCH_DIR="${MW_CHIAKI_DIR:-/run/moveeye-spiel}"
STATUS_DIR="${MW_CHIAKI_STATUS_DIR:-/run/moveeye-chiaki}"
APP="io.github.streetpea.Chiaki4deck"
FLATHUB="https://dl.flathub.org/repo/flathub.flatpakrepo"
ALT_S=120

log() { printf '%s chiaki: %s\n' "$(date '+%F %T')" "$*"; }
status() {   # status SCHRITT OK(0|1) - nur feste Wörter
	mkdir -p "$STATUS_DIR" 2>/dev/null && chmod 755 "$STATUS_DIR" 2>/dev/null
	printf '{"schritt": "%s", "ok": %s, "t": %d}\n' "$1" "$([ "${2:-1}" = 1 ] && echo true || echo false)" "$(date +%s)" \
		> "$STATUS_DIR/.status.neu" 2>/dev/null && chmod 644 "$STATUS_DIR/.status.neu" && mv -f "$STATUS_DIR/.status.neu" "$STATUS_DIR/status.json"
}
installiert() { command -v flatpak >/dev/null 2>&1 && flatpak info --system "$APP" >/dev/null 2>&1; }

WILL=0
for f in "$WUNSCH_DIR"/chiaki_*; do          # alle Wünsche annehmen und wegräumen; nie lesen, nie folgen
	[ -e "$f" ] || [ -L "$f" ] || continue
	n="${f##*/}"
	alt=$(( $(date +%s) - $(stat -c %Y -- "$f" 2>/dev/null || echo 0) ))
	normal=0; [ -f "$f" ] && [ ! -L "$f" ] && normal=1
	rm -rf -- "$f" 2>/dev/null
	[ $normal -eq 1 ] || { log "Wunsch ist keine normale Datei - ohne Wirkung"; continue; }
	[ "$alt" -le "$ALT_S" ] || { log "alter Wunsch ($alt s) - ohne Wirkung"; continue; }
	case "$n" in
		chiaki_installieren) WILL=1 ;;
		*) log "unbekannter Wunsch - ohne Wirkung" ;;
	esac
done
[ $WILL -eq 1 ] || { sleep 1; exit 0; }

if installiert; then
	log "chiaki-ng ist schon installiert"; status fertig 1; exit 0
fi
log "chiaki-ng installieren (Wunsch aus dem Simulator)"
if ! command -v flatpak >/dev/null 2>&1; then
	status flatpak 1
	log "flatpak fehlt - apt-get install flatpak"
	if ! DEBIAN_FRONTEND=noninteractive timeout 900 apt-get install -y -q --no-install-recommends -o DPkg::Lock::Timeout=300 flatpak >/dev/null 2>&1 \
			|| ! command -v flatpak >/dev/null 2>&1; then
		log "FEHLER: flatpak nicht installiert"; status fehler_flatpak 0; exit 1
	fi
fi
if ! flatpak remotes --system --columns=name 2>/dev/null | grep -qx flathub; then
	status flathub 1
	log "Flathub einrichten (systemweit)"
	timeout 300 flatpak remote-add --system --if-not-exists flathub "$FLATHUB" >/dev/null 2>&1 \
		|| { log "FEHLER: Flathub nicht eingerichtet"; status fehler_flathub 0; exit 1; }
fi
status laden 1
log "flatpak install --system flathub $APP (kann einige Minuten dauern)"
AUS=$(timeout 2400 flatpak install --system -y --noninteractive flathub "$APP" 2>&1 | tail -n 5)   # Besitzer 20.12.2026: Fehler ins Protokoll
if installiert; then
	log "chiaki-ng installiert"; status fertig 1; exit 0
fi
log "FEHLER: chiaki-ng nicht installiert"
printf '%s\n' "$AUS" | tr -cd '[:print:]\n' | while IFS= read -r z; do [ -n "$z" ] && log "flatpak: ${z:0:200}"; done
status fehler_laden 0; exit 1
