#!/bin/bash
# ez.sh Test…: nacheinander, 120 fps, Ergebnis je Zeile
for T in "$@"; do F=60; grep -q "fixed-fps 120" /home/claude/s67/werkzeuge/$T.gd && F=120; cd /home/claude/s67/simulator3d; HOME=$(mktemp -d) timeout 1500 /home/claude/godot/Godot_v4.3-stable_linux.x86_64 --headless --fixed-fps $F --path . -s "/home/claude/s67/werkzeuge/$T.gd" -- --no-update --no-tour > /home/claude/arbeit/log_$T.log 2>&1; echo "$T rc $? $(date +%H:%M) $(grep -cE '^ *(FEHLER|FEHL)' /home/claude/arbeit/log_$T.log) Fehler" >> /home/claude/arbeit/ez.txt; done
