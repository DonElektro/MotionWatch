#!/bin/bash
# Test: Schalter «Tests erlaubt» (tests_schalter.sh, Nr. sim-51) in einer Ersatz-Wurzel, mit Ersatz-systemctl. Braucht root (CI: sudo).
#   sudo bash werkzeuge/test_runner/tests_schalter_test.sh        Ende: «Schalter-Test: OK» (Exit 0)
# shellcheck disable=SC2015,SC2016,SC2317,SC2329  # «A && ok || fehler»: ok gibt immer 0 zurück; Ersatz-Befehle laufen erst später
set -u
HIER="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
[ "$(id -u)" -eq 0 ] || { echo "bitte mit sudo"; exit 2; }
W="$(mktemp -d)"; X="$W/x"; B="$W/bin"; F=0; DP=0
trap '[ "$DP" -gt 0 ] && kill "$DP" 2>/dev/null; rm -rf "$W"' EXIT
ok() { echo "  ok: $*"; }
fehler() { echo "  FEHLER: $*"; F=$((F + 1)); }
warte() { local t=$(( $(date +%s) + $1 )); shift; until "$@"; do [ "$(date +%s)" -ge "$t" ] && return 1; sleep 0.1; done; }
U=actions.runner.Test-Repo.moveeye-laptop.service
mkdir -p "$B" "$X/var/lib/mwrunner/runner" "$X/usr/local/lib/moveeye-runner" "$X/run/moveeye-test" "$X/sys/class/power_supply/BAT0" "$X/sys/class/power_supply/AC" "$X/sys/class/power_supply/maus"
echo "$U" > "$X/var/lib/mwrunner/runner/.service"
printf '#!/bin/bash\necho ende >> "%s/ende"\nrm -f -- "$MW_KIOSK_PAUSE"\n' "$W" > "$X/usr/local/lib/moveeye-runner/job_ende.sh"; chmod 755 "$X/usr/local/lib/moveeye-runner/job_ende.sh"
cp "$HIER/tests_schalter.sh" "$X/usr/local/lib/moveeye-runner/"
echo Battery > "$X/sys/class/power_supply/BAT0/type"; echo Mains > "$X/sys/class/power_supply/AC/type"; echo 1 > "$X/sys/class/power_supply/AC/online"
echo Battery > "$X/sys/class/power_supply/maus/type"; echo Device > "$X/sys/class/power_supply/maus/scope"
cat > "$B/systemctl" <<EOF
#!/bin/bash
echo "\$*" >> "$W/aufrufe"
case "\$1 \${*: -1}" in
	"start $U") touch "$W/laeuft" ;;
	"stop $U") rm -f "$W/laeuft" ;;
	"is-active $U") [ -e "$W/laeuft" ] ;;
esac
EOF
printf '#!/bin/bash\necho "inhibit $*" >> "%s/aufrufe"\nexec sleep 300\n' "$W" > "$B/systemd-inhibit"
printf '#!/bin/bash\necho "pkill $*" >> "%s/aufrufe"\ncase "$*" in *mwrunner*) exit 0 ;; esac\nexec /usr/bin/pkill "$@"\n' "$W" > "$B/pkill"
printf '#!/bin/bash\nshift 3\nexec "$@"\n' > "$B/runuser"
chmod 755 "$B"/* "$W"
S="$X/usr/local/lib/moveeye-runner/tests_schalter.sh"
export MW_TESTS_WURZEL="$X" MW_TESTS_TAKT=0.2 MW_TESTS_OHNE_STROM_S=2 PATH="$B:$PATH"
s() { bash "$S" "$@"; }
an() { [ -e "$W/laeuft" ]; }
ruht() { [ ! -e "$W/laeuft" ]; }
stand() { [ "$(cat "$X/run/moveeye-tests/stand" 2>/dev/null)" = "$1" ]; }

s einrichten root >/dev/null && fehler "root als Benutzer angenommen" || ok "nur für einen echten Benutzer"
s einrichten nobody >/dev/null && [ "$(cat "$X/var/lib/moveeye-tests/schalter")" = ein ] && [ "$(stat -c %U "$X/var/lib/moveeye-tests/schalter")" = nobody ] \
	&& grep -q 'enable moveeye-tests.service' "$W/aufrufe" && [ -f "$X/usr/share/applications/moveeye-tests.desktop" ] && ok "eingerichtet: steht auf Ein, gehört dem Benutzer, Symbol im Menü" || fehler "einrichten"
bash "$S" wache > "$W/wache.log" 2>&1 & DP=$!
warte 5 an && warte 3 stand ein && grep -q "enable $U" "$W/aufrufe" && grep -q '^inhibit --what=sleep:idle' "$W/aufrufe" && ok "Ein: Runner läuft, Gerät schläft nicht ein" || fehler "Ein"
[ "$(s status)" = "ein, bereit" ] || fehler "status bereit: $(s status)"
touch "$X/run/moveeye-test/kiosk_pause"; [ "$(s status)" = "ein, rechnet gerade" ] && ok "status: rechnet gerade" || fehler "status rechnet"
s aus >/dev/null; warte 5 ruht && warte 3 stand aus && [ -s "$W/ende" ] && [ ! -e "$X/run/moveeye-test/kiosk_pause" ] && grep -q "disable $U" "$W/aufrufe" \
	&& grep -q 'pkill -KILL -u mwrunner' "$W/aufrufe" && ok "Aus mitten im Test: Runner aus, Reste weg, Pause beendet" || fehler "Aus"
[ "$(s status)" = aus ] || fehler "status aus"
s einrichten nobody >/dev/null; [ "$(cat "$X/var/lib/moveeye-tests/schalter")" = aus ] && ok "nochmals einrichten: der Schalter bleibt auf Aus" || fehler "Schalter umgestellt"
kill "$DP"; wait "$DP" 2>/dev/null; touch "$W/laeuft"; bash "$S" wache >> "$W/wache.log" 2>&1 & DP=$!
warte 5 ruht && ok "nach einem Neustart: bleibt Aus" || fehler "Neustart"
s ein >/dev/null; warte 5 an && ok "wieder Ein" || fehler "wieder Ein"
echo 0 > "$X/sys/class/power_supply/AC/online"; sleep 0.8; an && ok "kurz ohne Strom: läuft weiter" || fehler "sofort angehalten"
warte 6 ruht && warte 3 stand strom && [ "$(s status)" = "ein, wartet auf Strom" ] && ok "länger ohne Strom: ruht" || fehler "ohne Strom"
echo 1 > "$X/sys/class/power_supply/AC/online"; warte 5 an && ok "Strom zurück: läuft wieder" || fehler "Strom zurück"
rm "$X/var/lib/moveeye-tests/schalter"; echo ein > "$W/fremd"; ln -s "$W/fremd" "$X/var/lib/moveeye-tests/schalter"; warte 5 ruht && ok "Verknüpfung statt Datei: zählt als Aus" || fehler "Verknüpfung"
s aus >/dev/null; [ "$(cat "$W/fremd")" = ein ] && [ ! -L "$X/var/lib/moveeye-tests/schalter" ] && ok "Umstellen schreibt nie durch eine Verknüpfung" || fehler "durch die Verknüpfung geschrieben"
rm -rf "$X/sys/class/power_supply"; s ein >/dev/null; warte 5 an && ok "PC ohne Akku: gilt als am Strom" || fehler "ohne Akku"
kill "$DP"; wait "$DP" 2>/dev/null; DP=0; an && ok "Dienst beendet (Update): der Runner läuft weiter" || fehler "Runner mit dem Dienst beendet"
s entfernen >/dev/null; [ ! -e "$X/etc/systemd/system/moveeye-tests.service" ] && [ ! -e "$X/var/lib/moveeye-tests" ] && ok "entfernt" || fehler "entfernen"
[ $F -eq 0 ] && echo "Schalter-Test: OK" || { echo "Schalter-Test: $F Fehler"; cat "$W/wache.log"; exit 1; }
