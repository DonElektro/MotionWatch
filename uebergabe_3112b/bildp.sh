#!/bin/bash
cd /home/claude/probe/simulator3d; H=$(mktemp -d); HOME=$H timeout 540 xvfb-run -a -s "-screen 0 1600x900x24" /root/godot/Godot_v4.3-stable_linux.x86_64 --rendering-driver opengl3 --audio-driver Dummy --fixed-fps 60 --path . -s "$PWD/../werkzeuge/$1.gd" -- --no-update --no-tour "${@:2}" > /tmp/$1.log 2>&1; grep -E "SCRIPT|^\{" /tmp/$1.log | head
