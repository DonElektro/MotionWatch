#!/bin/bash
# termin.sh: nach send_later (Schritt 1) bei jedem Prüftermin und Weckruf; zeigt alles, was zu lesen ist. Neue Nr. danach in an_gelesen.txt schreiben.
export TZ=Europe/Zurich; A=/home/claude/arbeit; B=/home/claude/briefkasten
echo "ZEIT $(date '+%H:%M · %FT%T%:z')"
git -C $B pull -q --rebase origin briefkasten || echo "ROT: Briefkasten nicht geholt"
N=$(cat $A/an_gelesen.txt)
echo "== AN.md, neu seit Nr. $N"; awk -v n="$N" '/^## [0-9]+/{z=($2+0>n+0)} z' $B/sim/AN.md
echo "== PLAN"; cat $A/PLAN.md; echo "== MERKLISTE"; cat $A/versprochen.txt
echo "== NOCH LESEN: freigaben (simulator), anhaupt (simulator, freigabe), Büro wechsel/simulator"
