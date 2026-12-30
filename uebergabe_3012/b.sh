#!/bin/bash
cd /home/claude/s67/simulator3d; mkdir -p $2; HOME=$(mktemp -d) timeout ${T:-900} xvfb-run -a -s "-screen 0 1280x720x24" /home/claude/godot/Godot_v4.3-stable_linux.x86_64 --rendering-driver opengl3 --fixed-fps 60 --resolution 1280x720 --path . -s /home/claude/arbeit/bilder.gd -- "$@" > $2/log 2>&1
