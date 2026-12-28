#!/bin/bash
# committet sim/ und pusht den Briefkasten, mit Wiederholung; meldet laut, wenn es nicht ankommt
B=/home/claude/briefkasten
git -C $B add sim; git -C $B commit -qm "Simulator: ${1:-Stand} [skip ci]" || true
for i in 1 2 3 4; do
  git -C $B pull -q --rebase origin briefkasten 2>/dev/null && git -C $B push -q origin briefkasten 2>/dev/null
  git -C $B fetch -q origin +refs/heads/briefkasten:refs/remotes/origin/briefkasten 2>/dev/null
  git -C $B merge-base --is-ancestor HEAD origin/briefkasten && { echo "ANGEKOMMEN $(TZ=Europe/Zurich date +%H:%M)"; exit 0; }
  sleep 3
done
echo "NICHT ANGEKOMMEN"; exit 1
