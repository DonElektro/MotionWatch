#!/bin/bash
set -euo pipefail
R=DonElektro/MotionWatch; D=/home/claude/arbeit/linux_probe; rm -rf $D; mkdir -p $D; cd $D
export HOME=/tmp/export_home; T=$HOME/.local/share/godot/export_templates/4.3.stable; mkdir -p $T
if [ ! -s $T/linux_release.x86_64 ]; then curl -fsSL -o t.tpz https://github.com/godotengine/godot/releases/download/4.3-stable/Godot_v4.3-stable_export_templates.tpz; unzip -oqj t.tpz templates/version.txt templates/linux_release.x86_64 templates/linux_debug.x86_64 -d $T; rm t.tpz; fi
/home/claude/arbeit/godot2.sh 900 godot --headless --path /home/claude/sim_h4/simulator3d --export-release "Linux" $D/MoveEyeSim3D.x86_64 > export.log 2>&1
SPACEMOUSE_LINUX=$D/art/spacemouse PS5_BRUECKE_LINUX=$D/art2/ps5_bruecke bash -c 'true'
echo "EXPORT $(date +%H:%M)"; ls -la $D
