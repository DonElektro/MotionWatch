#!/bin/bash
# bildlauf.sh <Worktree> <Skript.gd> <Breite>x<Höhe> [args…]: ein Lauf mit Bild (Software-Grafik)
W=$1;S=$2;G=$3;shift 3
cd $W/simulator3d; HOME=$(mktemp -d) timeout ${ZEIT:-900} xvfb-run -a -s "-screen 0 ${G}x24" /home/claude/werkzeug/Godot_v4.3-stable_linux.arm64 --rendering-driver opengl3 --fixed-fps 60 --resolution $G --path . -s $S -- --no-update --no-tour "$@"
