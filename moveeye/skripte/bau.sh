#!/bin/bash
# Probe-Version nur im Ordner probe
set -e
cd /home/claude/probe; git -C /home/claude/w1 ls-files -z quelle werkzeuge | (cd /home/claude/w1; xargs -0 cp --parents -t /home/claude/probe)
rm -f webcam_bewegung_5_45_0.py moveeye_daten_5_45_0.zip
python3 werkzeuge/bauen.py --neue-version "Probe" --version 5.45.0 2>&1 | tail -${1:-6}
ls -la webcam_bewegung_5_45_0.py
