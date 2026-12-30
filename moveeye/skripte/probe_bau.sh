#!/bin/bash
# Probe-Version 5.47.0 nur im Ordner probe
set -e
rsync -a --delete --exclude .git --exclude simulator3d/.godot /home/claude/live/ /home/claude/probe3/ 2>/dev/null || { rm -rf /home/claude/probe3; mkdir /home/claude/probe3; (cd /home/claude/live; tar cf - --exclude=.git .) | tar xf - -C /home/claude/probe3; }
cd /home/claude/probe3; python3 werkzeuge/bauen.py --neue-version "Probe" --version 5.47.0 2>&1 | tail -${1:-6}
ls -la webcam_bewegung_5_47_0.py
