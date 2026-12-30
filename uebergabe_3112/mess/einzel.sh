#!/bin/bash
# einzel.sh <Ordner> <Test> <Kürzel> [Argumente]: wie auf GitHub mit --fixed-fps 60
O=$1; T=$2; K=$3; shift 3; cd $O/simulator3d; H=$(mktemp -d)
HOME=$H timeout 900 /home/claude/godot/Godot_v4.3-stable_linux.x86_64 --headless --fixed-fps 60 --path . -s "$O/werkzeuge/$T.gd" -- --no-update --no-tour "$@" > /home/claude/arbeit/${T}_$K.log 2>&1
echo "ENDE rc $?" >> /home/claude/arbeit/${T}_$K.log
