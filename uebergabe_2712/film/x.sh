#!/bin/bash
# x.sh neu|alt <Sek.> args…   (mit Bild)
W=$1; S=$2; shift 2
if [ $W = alt ]; then P=/tmp/pf/alt/simulator3d; H=/tmp/pf/home_alt; else P=/home/claude/wt_pflanzen/simulator3d; H=/tmp/pf/home; fi
cd $P; HOME=$H exec /home/claude/arbeit/godot2.sh $S xvfb-run -a -s "-screen 0 1920x1920x24" godot --path . --rendering-driver opengl3 "$@"
