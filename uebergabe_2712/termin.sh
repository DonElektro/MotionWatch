#!/bin/bash
# Hält die Reihenfolge ein (Regeln 4.6, 3.5) und setzt echte Uhrzeiten (1.8).
# Prüftermin: termin.sh termin <Kennung des NEUEN Prüftermins>
# Geweckt:    termin.sh geweckt <z aus wechsel/simulator oder leer> <Zahl offener Freigaben für uns>
# Stand:      termin.sh stand  (setzt nur die Zeile Zeit in STATUS.md)
set -euo pipefail
B=/home/claude/briefkasten; L=/home/claude/arbeit/termin_letzte.txt
case "${1:-}" in
termin) [[ "${2:-}" == trig_* ]] || { echo "HALT: zuerst mit send_later den nächsten Prüftermin setzen (4.6)"; exit 1; }
  ! grep -qx "$2" "$L" 2>/dev/null || { echo "HALT: diese Kennung ist vom letzten Mal"; exit 1; }
  echo "$2" >> "$L";;
geweckt) [ $# -eq 3 ] || { echo "HALT: zuerst Büro wechsel/simulator, dann anhaupt lesen (3.5)"; exit 1; }
  [ "$2" != vorbereiten ] || { echo "WECHSEL: sofort 5.13 und 5.4, sonst nichts"; exit 0; };;
stand) sed -i "s/^Zeit:.*/Zeit: $(date '+%d.%m. %H:%M')/" $B/sim/STATUS.md; head -1 $B/sim/STATUS.md; exit 0;;
*) sed -n 2,5p "$0"; exit 1;;
esac
date '+%F %H:%M:%S'; git -C $B pull -q --rebase origin briefkasten
grep '^## ' $B/sim/AN.md | tail -3; grep '^## ' $B/haupt/VON.md | tail -2
git -C /home/claude/wt_pflanzen log -2 --format='%h %cr %s'
