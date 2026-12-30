#!/bin/bash
# menue_t.sh <test> [args]: Lauf, nur das Wichtige
T=$1; shift
ZEIT=${ZEIT:-590} /home/claude/arbeit/lauf.sh /home/claude/menue2 /home/claude/menue2/werkzeuge/${T}_test.gd "$@" > /tmp/menue/$T.log 2>&1; echo "== $T Exit $?"
grep -vE "mesh_storage|\"m\" is null|'seite'|get_meta" /tmp/menue/$T.log | grep -E "FEHLER|SCRIPT ERROR|OK$|-Test|gd:[0-9]+\)|Elemente|Invalid|  at: .*res:" | cut -c1-${B:-1200} | head -${N:-40}
