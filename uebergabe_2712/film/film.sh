#!/bin/bash
# film.sh <neu|alt> <name> <args…>
w=$1; n=$2; shift 2
/tmp/pf/x.sh $w 1700 --fixed-fps 25 -s /home/claude/arbeit/skripte/pflanzen_film.gd -- --no-update --no-tour --modus film --figur --groesse 720x1280 --fps 25 --wind 25 --von 21,1.8,877 --nach 18.9,1,867.2 --boe 228 --aus /tmp/pf/b/f_ --name $n "$@" > /tmp/pf/film_$n.log 2>&1
