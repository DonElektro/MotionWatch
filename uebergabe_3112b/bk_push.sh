#!/bin/bash
# Briefkasten hochladen, nur Fach sim; nie erzwingen
# Nie «git pull --rebase» in diesem Ordner: flache Kopie, der Rebase reiht sonst die ganze Geschichte neu auf. Holen: git fetch + git merge --ff-only
cd /home/claude/briefkasten || exit 1
git add -A sim; git diff --cached --quiet || git commit -qm "$1 [skip ci]"
for i in 1 2 3 4; do
  git fetch -q origin +refs/heads/briefkasten:refs/remotes/origin/briefkasten && git rebase -q origin/briefkasten && git push -q origin HEAD:refs/heads/briefkasten 2>/tmp/bk.err && break
  sleep 3
done
git fetch -q origin +refs/heads/briefkasten:refs/remotes/origin/briefkasten
[ "$(git rev-parse HEAD)" = "$(git rev-parse origin/briefkasten)" ] && echo "angekommen $(git log --oneline -1)" || { echo "NICHT angekommen"; cat /tmp/bk.err; exit 1; }
