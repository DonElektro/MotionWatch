#!/bin/bash
# plan.sh "<Text>"  -> Zeile im Arbeitsplan mit der echten Uhrzeit (nie von Hand tippen)
echo "- $(TZ=Europe/Zurich date +%H:%M): $*" >> /home/claude/arbeit/PLAN.md
