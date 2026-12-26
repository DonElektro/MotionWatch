#!/bin/bash
# lauf_dejavu.sh <marke> <test> …: wie lauf_b.sh, aber nur DejaVu als Systemschrift (wie auf GitHub vermutet); Protokoll als <test>.<marke>.log
M=$1; shift; A=/home/claude/arbeit/nv
export FONTCONFIG_FILE=/tmp/ci_fonts/fonts.conf
for t in "$@"; do
  echo "$(date +%H:%M) -- nächste Zeile: Schrift DejaVu, Marke $M" >> $A/ergebnis.txt
  $A/lauf_b.sh $t; cp $A/$t.log $A/$t.$M.log
done
