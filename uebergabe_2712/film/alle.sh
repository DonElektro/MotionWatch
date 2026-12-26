#!/bin/bash
( /tmp/pf/film.sh alt heute --alter 1200 --sek 8; /tmp/pf/film.sh neu ruhigA --alter 0 --sek 8 --staerke 0.45 --tempo 0.5 --flattern 0 ) &
( sleep 5; /tmp/pf/film.sh neu normal --alter 0 --sek 8; /tmp/pf/film.sh neu aus --alter 0 --sek 1 --staerke 0 --tempo 0 --flattern 0;  /tmp/pf/film.sh neu ruhigB --alter 0 --sek 8 --staerke 0.2 --tempo 0.25 --flattern 0 ) &
wait; echo ALLE FERTIG > /tmp/pf/film_alle.log
