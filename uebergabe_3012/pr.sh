#!/bin/bash
# pr.sh Skripte…: nur prüfen, ob sie sich übersetzen lassen
cd /home/claude/s67/simulator3d; f=0; for s in "$@"; do o=$(HOME=/tmp/prh timeout 60 /home/claude/godot/Godot_v4.3-stable_linux.x86_64 --headless --path . --check-only -s res://scripts/$s.gd 2>&1 | grep -A1 "Parse Error\|Compile Error" | head -4); [ -n "$o" ] && { echo "$s: $o"; f=1; }; done; exit $f
