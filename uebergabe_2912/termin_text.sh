#!/bin/bash
# termin_text.sh <arbeitet|schläft|steht> "<woran>": fertiger Text für send_later. Zeit aus date, Zahl der Zusammenfassungen aus PLAN.md, nie von Hand.
case "$1" in arbeitet|schläft|steht) ;; *) echo "FEHLER: Zustand"; exit 1;; esac
Z=$(grep -m1 -oE 'Zusammenfassungen: [0-9]+' /home/claude/arbeit/PLAN.md | grep -oE '[0-9]+') || { echo "FEHLER: Zahl fehlt"; exit 1; }
echo "HERZ: –"
echo "STAND: $1|$2|$(TZ=Europe/Zurich date +%Y-%m-%dT%H:%M:00%:z)|Opus 5.6|$Z"
cat <<'T'
Prüftermin. Schritt 1, vor allem anderen: den nächsten Termin mit send_later setzen, Text aus /home/claude/arbeit/termin_text.sh (ohne Arbeit nur 06:00 und 18:00, auch beim Warten auf den Besitzer; bei Arbeit tags 30 Min., nachts 60; ist schon ein späterer da, keinen neuen). Schritt 2: /home/claude/arbeit/termin.sh ausführen, dazu in der Zentrale freigaben und anhaupt (simulator) und im Büro wechsel/simulator lesen. Wurde der Chat seit dem letzten Termin zusammengefasst: zuerst Kurzregeln.md und Teil_Simulator.md lesen, Zahl in PLAN.md erhöhen. Vor jeder FERTIG-Meldung muss /home/claude/arbeit/vor_fertig.sh «BEREIT» zeigen. Lehnt die Sicherheitsprüfung etwas ab: nicht wiederholen, nicht auf anderem Weg versuchen, melden. Ohne Nachricht des Besitzers nur erlaubt: Bash, Lesen, eigene Dateien, Helfer starten und fortsetzen, send_later, Fach und Daten lesen, show_widget für die Kürzel-Knöpfe, PushNotification nur nach Regel 1.15. Nicht: fire_trigger, db_write, Seite «Regeln», Fragebogen, Dateien veröffentlichen, Termine ändern oder löschen. Danach genau eine Zeile: Zeichen, Uhrzeit, Kern, Ampel, darunter die Kürzel-Knöpfe.
T
