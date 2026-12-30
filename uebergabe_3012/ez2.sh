#!/bin/bash
# ez2.sh Test[:arg…]…: ohne fixed-fps
for T in "$@"; do cd /home/claude/s67/simulator3d; HOME=$(mktemp -d) timeout 900 /home/claude/godot/Godot_v4.3-stable_linux.x86_64 --headless --path . -s "/home/claude/s67/werkzeuge/$T.gd" -- --no-update --no-tour > /home/claude/arbeit/log_$T.log 2>&1; echo "$T rc $? $(date +%H:%M)" >> /home/claude/arbeit/ez.txt; done
