#!/bin/bash
# Briefkasten: committen, auf den echten Zweig setzen, pushen, nachprüfen
set -euo pipefail
cd /home/claude/bk; git add sim; git commit -qm "$1 [skip ci]" || true
git fetch -q origin +refs/heads/briefkasten:refs/remotes/origin/briefkasten
git merge-base HEAD origin/briefkasten >/dev/null
git rebase -q origin/briefkasten; git push -q origin HEAD:briefkasten
[ "$(git rev-parse HEAD)" = "$(git ls-remote origin refs/heads/briefkasten | cut -f1)" ] && echo "angekommen $(git rev-parse --short HEAD)"
