#!/bin/bash
# h2.sh Skript Kürzel args… → /tmp/h2_<Kürzel>.txt, nur Auszug
S=/home/claude/arbeit/mess/$1; K=$2; shift 2
/home/claude/arbeit/lauf.sh /home/claude/l2b $S "$@" > /tmp/h2_$K.txt 2>&1
