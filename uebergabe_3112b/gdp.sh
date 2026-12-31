#!/bin/bash
# ein Godot-Test: gd.sh NAME [weitere Argumente]; Protokoll /tmp/NAME.log
n=$1; shift
h=$(mktemp -d); cd /home/claude/probe/simulator3d
HOME=$h timeout 560 /root/godot/Godot_v4.3-stable_linux.x86_64 --headless --path . -s "$PWD/../werkzeuge/$n.gd" -- --no-update --no-tour "$@" > /tmp/$n.log 2>&1; r=$?
echo "$n Exit $r"; grep -E "SCRIPT ERROR|FEHLER|OK$|Parse" /tmp/$n.log | head -20
