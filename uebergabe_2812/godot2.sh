#!/bin/bash
# Höchstens zwei Godot gleichzeitig auf dem Rechner. Aufruf: godot2.sh <Sekunden> <Befehl …>
S=$1; shift
while :; do
  for n in 1 2; do
    exec 9>/home/claude/arbeit/godot_platz$n.lock
    if flock -n 9; then timeout "$S" "$@"; exit $?; fi
  done
  sleep 3
done
