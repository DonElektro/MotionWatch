#!/bin/bash
# vor_fertig.sh <Worktree> <zuletzt gelesene Nr. in AN.md>: MUSS «BEREIT» zeigen, bevor FERTIG in VON.md kommt.
set -uo pipefail; W=$1; NR=$2; G=1; A=/home/claude/arbeit
git -C /home/claude/briefkasten pull -q --rebase origin briefkasten || G=0
L=$(grep -oE '^## [0-9]+' /home/claude/briefkasten/sim/AN.md | grep -oE '[0-9]+' | sort -n | tail -1)
[ "$L" = "$NR" ] && echo "ok AN.md gelesen bis $L" || { echo "ROT: AN.md hat Nr. $L, gelesen $NR"; G=0; }
[ -z "$(git -C $W status --porcelain)" ] && echo "ok alles gesichert" || { echo "ROT: ungesicherte Änderungen"; G=0; }
H=$(mktemp -d /tmp/vf_XXXX)
(cd $W/simulator3d && env HOME=$H timeout 200 $A/godot2.sh 180 godot --headless --path . -s $W/werkzeuge/roboter_web_test.gd -- --no-update --no-tour > $H/web.log 2>&1); R=$?
if [ $R = 0 ] && ! grep -q 'SCRIPT ERROR' $H/web.log; then echo "ok roboter_web_test"; else echo "ROT: roboter_web_test (Rückgabe $R)"; grep -E 'SCRIPT ERROR|FEHLER' $H/web.log | head -3 | cut -c1-300; G=0; fi
[ $G = 1 ] && echo BEREIT || { echo "NICHT BEREIT"; exit 1; }
