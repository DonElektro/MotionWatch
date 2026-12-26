#!/bin/bash
# lauf_b.sh <test> … : wie lauf.sh, aber Test-HOME unter /tmp, echter Rückgabewert und OK-Zeile zählen (lauf.sh zeigte immer EXIT 0)
A=/home/claude/arbeit/nv; W=${W:-/home/claude/wt_naechste}
cd $W/simulator3d
for t in "$@"; do
  C=$(git -C $W rev-parse --short HEAD)
  export HOME=/tmp/nv_home_$t; rm -rf "$HOME"; mkdir -p "$HOME"
  F=$(grep -m1 '^## CI:' ../werkzeuge/$t.gd | grep -o -- '--fixed-fps [0-9]*')
  S=$(date +%s)
  /home/claude/arbeit/godot2.sh 2400 godot --headless $F --path . -s "$PWD/../werkzeuge/$t.gd" -- --no-update --no-tour > $A/$t.log 2>&1
  R=$?
  OK=$(grep -cE 'OK' $A/$t.log); FE=$(grep -c 'SCRIPT ERROR' $A/$t.log)
  U=ROT; [ $R = 0 ] && [ $FE = 0 ] && [ $OK -gt 0 ] && U=GRUEN
  echo "$(date +%H:%M) $C $t $U · Rückgabe $R · OK-Zeilen $OK · Skriptfehler $FE · $(( $(date +%s)-S )) s" >> $A/ergebnis.txt
done
echo "$(date +%H:%M) FERTIG: $*" >> $A/ergebnis.txt
