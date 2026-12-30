#!/bin/bash
cd /home/claude/probe; F=webcam_bewegung_5_45_0.py; : > /home/claude/arbeit/lauf.txt
for t in "$@"; do timeout 600 python3 werkzeuge/$t --datei $F > /home/claude/arbeit/l_$t.log 2>&1; echo "$t Exit $?" >> /home/claude/arbeit/lauf.txt; done
timeout 400 python3 $F --self-test . > /home/claude/arbeit/l_self.log 2>&1; echo "self $?" >> /home/claude/arbeit/lauf.txt; echo fertig >> /home/claude/arbeit/lauf.txt
