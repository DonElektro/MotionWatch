#!/bin/bash
# r.sh <Skript> <Kürzel> args…
S=$1; K=$2; shift 2; cd /home/claude/s67/simulator3d; HOME=$(mktemp -d) timeout 900 /home/claude/godot/Godot_v4.3-stable_linux.x86_64 --headless --fixed-fps 120 --path . -s /home/claude/arbeit/$S.gd -- "$@" > /tmp/r_$K.log 2>&1
/home/claude/arbeit/pr.sh roboter_pro_sprung roboter_bewegung roboter_labor || exit 1
grep -E "^(RING|PROBE|AUF|RAUPE|SPRUNG|CAVE)|SCRIPT ERR|Parse|at: .*scripts/|arbeit/" /tmp/r_$K.log | uniq | head -${ZEILEN:-20} | cut -c1-400
