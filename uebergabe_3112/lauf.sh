#!/bin/bash
# lauf.sh <Worktree> <Skript.gd> [args…]: ein Godot-Lauf ohne Bild, höchstens zwei gleichzeitig auf diesem Rechner
set -u; W=$1; S=$2; shift 2
G=/home/claude/werkzeug/Godot_v4.3-stable_linux.arm64
H=$(mktemp -d)
while :; do for i in 1 2; do exec 9>/tmp/godot_platz_$i; if flock -n 9; then break 2; fi; done; sleep 3; done
cd "$W/simulator3d" && HOME=$H timeout ${ZEIT:-900} $G --headless --fixed-fps 120 --path . -s "$S" -- "$@"
