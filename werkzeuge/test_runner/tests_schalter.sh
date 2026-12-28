#!/bin/bash
# MoveEye Test-Runner: der Schalter «Tests erlaubt: Ein / Aus» eines Testrechners (Freigabe Nr. sim-51). Er bleibt, bis man ihn umstellt.
#   tests_schalter.sh ein | aus | status     umstellen / anzeigen (Benutzer des Geräts, ohne sudo)
#   tests_schalter.sh fenster                kleines Fenster dazu (Symbol «MoveEye Tests»; zenity)
#   tests_schalter.sh wache                  Dienst moveeye-tests (root): setzt den Schalter um
#   sudo tests_schalter.sh einrichten BENUTZER | entfernen
# Aus: der Runner wird angehalten, ein laufender Test bricht ab (der Chat startet ihn neu), nichts beginnt mehr, auch nicht nach
# einem Neustart. Ein: der Runner nimmt wieder Tests an. Ist kein Strom da (Laptop, Tablet), ruht er nach 1 Min. und kommt mit
# dem Strom zurück. Solange er bereit ist, schläft das Gerät nicht von selbst ein.
# Sicherheit: der Benutzer schreibt nur die Datei SCHALTER; der Dienst liest daraus nur, ob «ein» dasteht, und kennt nur feste Befehle.
set -u
X="${MW_TESTS_WURZEL:-}"                      # nur für den Test (tests_schalter_test.sh)
ORT="$X/var/lib/moveeye-tests"
SCHALTER="$ORT/schalter"
STAND="$X/run/moveeye-tests/stand"            # ein | aus | strom (schreibt der Dienst)
DIENST="$X/etc/systemd/system/moveeye-tests.service"
STARTER="$X/usr/share/applications/moveeye-tests.desktop"
LIB="$X/usr/local/lib/moveeye-runner"
RH="$X/var/lib/mwrunner"
RU="mwrunner"
PAUSE="$X/run/moveeye-test/kiosk_pause"
TAKT="${MW_TESTS_TAKT:-3}"
OHNE_STROM_S="${MW_TESTS_OHNE_STROM_S:-60}"

runner_dienst() {
	local u
	u="$(cat "$RH/runner/.service" 2>/dev/null)"
	[[ "$u" =~ ^[A-Za-z0-9._@-]{1,200}\.service$ ]] && printf '%s' "$u"
}
gewollt() {   # steht der Schalter auf «ein»? (fehlt er oder ist er unlesbar: aus)
	[ -f "$SCHALTER" ] && [ ! -L "$SCHALTER" ] && [ "$(head -c 8 "$SCHALTER" 2>/dev/null | tr -d '[:space:]')" = ein ]
}
strom() {   # am Netz? (ohne eigenen Akku, z. B. ein PC: immer)
	local d akku=0
	for d in "$X"/sys/class/power_supply/*; do
		[ -r "$d/type" ] || continue
		[ "$(cat "$d/scope" 2>/dev/null)" = Device ] && continue            # Akku einer Maus o. ä.
		if [ "$(cat "$d/type")" = Battery ]; then akku=1
		elif [ "$(cat "$d/online" 2>/dev/null)" = 1 ]; then return 0; fi
	done
	[ $akku -eq 0 ]
}
rechnet() { [ -e "$PAUSE" ]; }
stand_schreiben() {
	[ "$(cat "$STAND" 2>/dev/null)" = "$1" ] && return 0
	mkdir -p "$(dirname "$STAND")" && echo "$1" > "$STAND.neu" && chmod 644 "$STAND.neu" && mv -f "$STAND.neu" "$STAND"
	echo "Tests: $1"
}

# ---- Dienst (root)
WP=0
wach() {   # wach an | aus: nicht von selbst einschlafen
	if [ "$1" = an ]; then
		if [ "$WP" -eq 0 ] || ! kill -0 "$WP" 2>/dev/null; then
			systemd-inhibit --what=sleep:idle --who="MoveEye Tests" --why="Tests erlaubt (Schalter)" --mode=block sleep infinity &
			WP=$!
		fi
	elif [ "$WP" -gt 0 ]; then
		pkill -P "$WP" 2>/dev/null; kill "$WP" 2>/dev/null; wait "$WP" 2>/dev/null; WP=0
	fi
}
anhalten() {   # Runner aus, Reste des Tests weg, Kiosk-Pause beendet
	local u="$1"
	systemctl disable "$u" >/dev/null 2>&1
	timeout 25 systemctl stop "$u" >/dev/null 2>&1
	pkill -KILL -u "$RU" 2>/dev/null
	systemctl stop "$u" >/dev/null 2>&1
	[ -x "$LIB/job_ende.sh" ] && runuser -u "$RU" -- env MW_KIOSK_PAUSE="$PAUSE" MW_RUNNER_HOME="$RH" bash "$LIB/job_ende.sh" >/dev/null 2>&1
	rm -f -- "$PAUSE"
	return 0
}
schritt() {   # einmal nachsehen und umsetzen
	local u soll jetzt
	u="$(runner_dienst)"
	jetzt=$(date +%s)
	if ! gewollt; then soll=aus
	elif strom; then soll=ein; STROM_T=$jetzt
	elif [ $((jetzt - STROM_T)) -lt "$OHNE_STROM_S" ]; then return 0        # kurz ausgesteckt: abwarten
	else soll=strom; fi
	if [ "$soll" = ein ]; then
		wach an
		if [ -n "$u" ] && ! systemctl is-active -q "$u" && [ $((jetzt - START_T)) -ge 30 ]; then
			START_T=$jetzt
			systemctl enable "$u" >/dev/null 2>&1
			systemctl start "$u" || echo "Runner startet nicht ($u)"
		fi
	else
		wach aus
		START_T=0
		if [ -n "$u" ] && { systemctl is-active -q "$u" || [ "$(cat "$STAND" 2>/dev/null)" != "$soll" ]; }; then anhalten "$u"; fi
	fi
	stand_schreiben "$soll"
}
STROM_T=0 START_T=0
wache() {
	[ "$(id -u)" -eq 0 ] || { echo "nur als Dienst moveeye-tests (root)"; exit 1; }
	trap 'wach aus; exit 0' TERM INT
	while :; do
		schritt
		sleep "$TAKT" & wait $!
	done
}

# ---- Benutzer des Geräts
status() {
	local s
	s="$(cat "$STAND" 2>/dev/null)"
	if ! gewollt; then echo "aus"
	elif [ "$s" = strom ]; then echo "ein, wartet auf Strom"
	elif rechnet; then echo "ein, rechnet gerade"
	elif [ "$s" = ein ]; then echo "ein, bereit"
	else echo "ein, startet"; fi
}
umstellen() {
	if [ ! -d "$ORT" ] || [ ! -w "$ORT" ]; then echo "Dieser Rechner ist nicht eingerichtet, oder der Schalter gehört einem anderen Benutzer."; return 1; fi
	[ -L "$SCHALTER" ] && rm -f -- "$SCHALTER"
	echo "$1" > "$SCHALTER" && echo "Tests erlaubt: $1"
}
fenster() {
	local neu knopf text s
	command -v zenity >/dev/null || { echo "zenity fehlt (sudo apt install zenity)"; return 1; }
	s="$(status)"
	if gewollt; then neu=aus knopf="Ausschalten" text="Tests erlaubt: <b>EIN</b>"
	else neu=ein knopf="Einschalten" text="Tests erlaubt: <b>AUS</b>"; fi
	case "$s" in
		*rechnet*) text="$text\n\nGerade läuft ein Test. Beim Ausschalten bricht er ab." ;;
		*Strom*) text="$text\n\nKein Strom: Bitte das Netzteil einstecken." ;;
	esac
	zenity --question --title="MoveEye Tests" --width=340 --text="<span size='large'>$text</span>" --ok-label="$knopf" --cancel-label="Schliessen" 2>/dev/null || return 0
	if umstellen "$neu" >/dev/null; then zenity --info --title="MoveEye Tests" --width=300 --timeout=4 --text="Tests erlaubt: ${neu^^}" 2>/dev/null
	else zenity --error --title="MoveEye Tests" --text="Umstellen ging nicht." 2>/dev/null; fi
	return 0
}

# ---- einrichten / entfernen (root)
einrichten() {   # der Schalter bleibt, wie er steht; ganz neu: ein
	local b="${1:-}" g tmp
	[ "$(id -u)" -eq 0 ] || { echo "Bitte mit sudo starten"; return 1; }
	if ! [[ "$b" =~ ^[a-z_][a-z0-9_-]{0,31}$ ]] || [ "$b" = root ] || ! id "$b" >/dev/null 2>&1; then echo "Benutzer des Geräts fehlt"; return 1; fi
	g="$(id -gn "$b")"
	install -d -m 755 -o "$b" -g "$g" "$ORT"
	if [ ! -e "$SCHALTER" ] && [ ! -L "$SCHALTER" ]; then
		echo ein > "$SCHALTER" && chown "$b:$g" "$SCHALTER" && chmod 644 "$SCHALTER"
	fi
	tmp="$(mktemp)"
	cat > "$tmp" <<EOF
# MoveEye: Schalter «Tests erlaubt» (tests_schalter.sh). Hält den Test-Runner an oder lässt ihn laufen.
[Unit]
Description=MoveEye: Schalter «Tests erlaubt»
After=network-online.target
Wants=network-online.target

[Service]
ExecStart=/bin/bash $LIB/tests_schalter.sh wache
Restart=always
RestartSec=5
RuntimeDirectory=moveeye-tests
RuntimeDirectoryMode=0755

[Install]
WantedBy=multi-user.target
EOF
	if ! cmp -s "$tmp" "$DIENST"; then install -D -m 644 "$tmp" "$DIENST"; systemctl daemon-reload; fi
	rm -f "$tmp"
	systemctl enable moveeye-tests.service >/dev/null 2>&1
	systemctl restart moveeye-tests.service || { echo "moveeye-tests startet nicht"; return 1; }
	if [ ! -d "$X/usr/local/lib/moveeye-kiosk" ]; then                 # normaler Desktop: Symbol im Menü (im Kiosk: Karte «Simulator-PC»)
		mkdir -p "$(dirname "$STARTER")"
		printf '[Desktop Entry]\nType=Application\nName=MoveEye Tests\nComment=Tests auf diesem Gerät erlauben: Ein / Aus\nExec=/bin/bash %s fenster\nIcon=system-run\nTerminal=false\nCategories=Utility;\n' \
			"$LIB/tests_schalter.sh" > "$STARTER"
		chmod 644 "$STARTER"
	fi
	echo "  Schalter «Tests erlaubt»: $(gewollt && echo ein || echo aus) (gehört $b)"
}
entfernen() {
	[ "$(id -u)" -eq 0 ] || { echo "Bitte mit sudo starten"; return 1; }
	systemctl disable --now moveeye-tests.service >/dev/null 2>&1
	rm -f -- "$DIENST" "$STARTER" "$SCHALTER"
	rmdir -- "$ORT" 2>/dev/null
	systemctl daemon-reload
	echo "  Schalter «Tests erlaubt» entfernt"
}

case "${1:-}" in
	ein|aus) umstellen "$1" ;;
	status) status ;;
	fenster) fenster ;;
	wache) wache ;;
	einrichten) einrichten "${2:-}" ;;
	entfernen) entfernen ;;
	*) sed -n '2,6p' "$0"; exit 2 ;;
esac
