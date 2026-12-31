#!/bin/bash
# ein Teil des Finger-Tests: ft.sh TEIL [bild]
cd /home/claude/probe/simulator3d; H=$(mktemp -d); export HOME=$H FINGER_NUR=$1; G=/root/godot/Godot_v4.3-stable_linux.x86_64
A=(--fixed-fps 60 --path . -s "$PWD/../werkzeuge/finger_tasten_test.gd" -- --no-update --no-tour)
if [ -n "$2" ]; then FINGER_BILD=/tmp/fb timeout 500 xvfb-run -a -s "-screen 0 1400x800x24" $G --rendering-driver opengl3 --audio-driver Dummy "${A[@]}" > /tmp/ft_$1.log 2>&1
else timeout 400 $G --headless "${A[@]}" > /tmp/ft_$1.log 2>&1; fi
echo "$1 Exit $?"; grep -E "SCRIPT ERROR|FEHLER|  ok|ausserhalb|übereinander:|Parse|Invalid|at: .*gd" /tmp/ft_$1.log | cut -c1-230 | head -45
