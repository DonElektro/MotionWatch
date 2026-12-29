#!/bin/bash
# Bilder vom Endstand sim-62 nach e62/
cd /home/claude/s62/simulator3d; Z=/home/claude/arbeit/e62
G="flock -w 1500 /home/claude/arbeit/bild.lock timeout 600 xvfb-run -a -s '-screen 0 1600x900x24'"
lauf(){ HOME=$(mktemp -d) flock -w 1500 /home/claude/arbeit/bild.lock timeout 700 xvfb-run -a -s "-screen 0 1600x900x24" /home/claude/godot/Godot_v4.3-stable_linux.x86_64 --rendering-driver opengl3 --fixed-fps 60 --path . -s /home/claude/s62/werkzeuge/$1.gd -- --no-update --no-tour ${@:3} > $Z/$2.log 2>&1; echo "$2 rc $?" >> $Z/fertig.txt; }
GAMEN_BILDER=$Z lauf gamen_start_test start
GE_BILDER=$Z lauf gamen_erkunden_test erkunden
PAUSE_BILDER=$Z PAUSE_NUR=pc_haupt,hoch_haupt,pc_optionen,hoch_optionen lauf spiel_pause_test pause
lauf gamen_geschichten_test maggie --nur=maggie --bilder=$Z
