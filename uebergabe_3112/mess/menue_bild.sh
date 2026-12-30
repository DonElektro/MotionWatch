#!/bin/bash
# menue_bild.sh <WxH-Schirm> args…
S=$1; shift
nice -n 10 /home/claude/arbeit/bildlauf.sh /home/claude/menue2 /home/claude/arbeit/mess/menue_bilder.gd $S "$@" 2>&1 | grep -E "BILD|SCRIPT|Parse|res://scripts/robo|at: .*gd" | grep -v mesh | head -40
