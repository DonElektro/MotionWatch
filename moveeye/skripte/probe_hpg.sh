#!/bin/bash
# Probe-Version 5.51.0 nur im Ordner probe
set -e
rsync -a --delete --exclude .git --exclude simulator3d/.godot /home/claude/hpg/ /home/claude/probe_hpg/ 2>/dev/null || { rm -rf /home/claude/probe_hpg; mkdir /home/claude/probe_hpg; (cd /home/claude/hpg; tar cf - --exclude=.git .) | tar xf - -C /home/claude/probe_hpg; }
cd /home/claude/probe_hpg; python3 werkzeuge/bauen.py --neue-version "Probe" --version 5.51.0 2>&1 | tail -${1:-6}
ls -la webcam_bewegung_5_51_0.py
