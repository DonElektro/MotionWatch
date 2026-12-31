#!/bin/bash
# Test mit festem Takt wie in der CI: ff.sh NAME [Drossel, z. B. 3 Rechenlasten daneben]
cd /home/claude/probe/simulator3d; H=$(mktemp -d); for i in $(seq 1 ${2:-0}); do timeout 900 sh -c 'while :; do :; done' & done
s=$(date +%s); HOME=$H timeout 900 /root/godot/Godot_v4.3-stable_linux.x86_64 --headless --fixed-fps 30 --path . -s "$PWD/../werkzeuge/$1.gd" -- --no-update --no-tour > /tmp/$1.log 2>&1
echo "$1 Last ${2:-0}: Exit $?, $(( $(date +%s)-s )) s, $(grep -c '^ok \|^  ok ' /tmp/$1.log) ok"; grep "^FEHL \|FEHLER \|SCRIPT ERR" /tmp/$1.log | cut -c1-200 | head -8; kill $(jobs -p) 2>/dev/null
