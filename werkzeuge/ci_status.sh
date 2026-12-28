#!/usr/bin/env bash
# CI-Stand (GitHub Actions, Workflow «CI») für einen Zweig oder Commit – statt lokal zu rechnen auf das CI warten.
#   werkzeuge/ci_status.sh                    # aktueller Zweig: letzte Läufe
#   werkzeuge/ci_status.sh real-xyz           # ein Zweig
#   werkzeuge/ci_status.sh 1a2b3c4            # ein Commit (kurz oder lang)
#   werkzeuge/ci_status.sh 1a2b3c4 --warten   # auf den Lauf GENAU dieses Commits warten (Exit 0 = grün, 1 = rot)
#   werkzeuge/ci_status.sh real-xyz --warten  # auf den Lauf des Commits warten, auf dem der Zweig auf origin steht
#   werkzeuge/ci_status.sh --warten --fehler  # warten, bei Rot die Protokolle der fehlgeschlagenen Schritte zeigen
#   ... --warten --sha <commit>               # Zweig angeben, aber an diesen Commit binden
#   ... --warten --frist 5 --max-min 90       # Lauf muss innert 5 Min. erscheinen; nach 90 Min. aufhören (Exit 3 «hängt»; 0 = ohne Grenze)
#   Exit: 0 grün · 1 rot (auch startup_failure) · 2 kein Lauf zum Commit / Commit unbekannt · 3 hängt (Zeitgrenze, nicht grün)
#   Nie zählt ein Lauf eines älteren Commits (Übergaben-Prüfung Nr 5, 13, 14 – P3).
#   werkzeuge/ci_status.sh --start            # Lauf von Hand auf dem Zweig starten (workflow_dispatch, mit Export) - ab
#                                             # 22.11.2026 nach den Regeln von ci_auswahl.py (nicht mehr immer alles)
#   werkzeuge/ci_status.sh --start --voll     # dasselbe, aber ALLES (Haken «alles»; von Hand auf main immer alles)
#   Auf main nach einer Veröffentlichung (13.12.2026): Signier-Commit = Grundprüfungen + «Signatur», schon grün geprüfter
#   Commit = Grundprüfungen; «--warten» wartet auf genau diesen Lauf (sein «Ergebnis» ist dann grün, ohne dass alles lief).
#   werkzeuge/ci_status.sh hp-test/<name> --warten --fehler   # HP-Testweg (hp_helfer.yml): Weiterreichen + Tests auf einem Testrechner
# Braucht gh (angemeldet). Repository: DonElektro/MotionWatch (CI_REPO überschreibt).
set -u
REPO="${CI_REPO:-DonElektro/MotionWatch}"
WF="${CI_WORKFLOW:-ci.yml}"      # file (for --start)
NAME="${CI_NAME:-CI}"           # workflow name (list / wait: also works before ci.yml is on main)
ziel="" warten=0 fehler=0 start=0 voll_lauf=0 soll="${CI_SHA:-}" naechst=""
frist_s=${CI_FRIST_S:-$(( ${CI_FRIST_MIN:-5} * 60 ))} max_s=${CI_MAX_S:-$(( ${CI_MAX_MIN:-90} * 60 ))}   # *_S: tests
for a in "$@"; do
  if [ -n "$naechst" ]; then
    case "$naechst" in
      sha) soll="$a" ;;
      frist) frist_s=$(( a * 60 )) ;;
      max) max_s=$(( a * 60 )) ;;
    esac
    naechst=""; continue
  fi
  case "$a" in
    --sha) naechst=sha ;;
    --frist) naechst=frist ;;
    --max-min) naechst=max ;;
    --warten|-w) warten=1 ;;
    --fehler|-f) fehler=1 ;;
    --start) start=1 ;;
    --voll) voll_lauf=1 ;;
    -h|--help) sed -n '2,19p' "$0"; exit 0 ;;
    *) ziel="$a" ;;
  esac
done
[ -n "$ziel" ] || ziel=$(git rev-parse --abbrev-ref HEAD 2>/dev/null)
[ -n "$ziel" ] || { echo "kein Zweig / Commit"; exit 2; }

# HP-Testweg (hp_helfer.yml, docs/regeln/Testen_CI.md «HP-Testweg»): der Push auf hp-test/<name> startet nur «Weiterreichen»; die Tests
# laufen in einem zweiten Lauf vom Stand main (Titel «HP-Test hp-test/<name> @<sha>»). Hier beide nacheinander verfolgen.
if [[ "$ziel" == hp-test/* ]]; then
  HPWF=hp_helfer.yml
  hp_liste() {     # $1 = "@" (test run), "(" (relay) or "" (both) -> lines "<id> <createdAt> <status> <conclusion> <title>", newest first
    gh run list -R "$REPO" --workflow "$HPWF" -L 40 --json databaseId,displayTitle,createdAt,status,conclusion \
      -q ".[] | select(.displayTitle | startswith(\"HP-Test $ziel $1\")) | \"\(.databaseId) \(.createdAt) \(.status) \(.conclusion) \(.displayTitle)\"" 2>/dev/null
  }
  if [ $start -eq 1 ]; then   # fallback only: the branch does not contain hp_helfer.yml yet (no run after the push)
    sha=$(git ls-remote origin "refs/heads/$ziel" 2>/dev/null | cut -f1)
    [ -n "$sha" ] || { echo "$ziel ist nicht auf origin (zuerst: git push origin HEAD:$ziel)"; exit 2; }
    gh workflow run "$HPWF" -R "$REPO" --ref main -f zweig="$ziel" -f sha="$sha" || exit 1
    echo "gestartet: HP-Test $ziel @$sha"; sleep 5; warten=1
  fi
  echo "HP-Testweg · $ziel"
  hp_liste "" | head -n 8
  [ $warten -eq 1 ] || exit 0
  neu=""
  for _ in $(seq 1 24); do neu=$(hp_liste "" | head -n 1); [ -n "$neu" ] && break; sleep 5; done
  [ -n "$neu" ] || { echo "kein Lauf gefunden (gepusht? enthält der Zweig .github/workflows/hp_helfer.yml von main? sonst: $0 $ziel --start)"; exit 2; }
  read -r id seit _ <<< "$neu"
  if [[ "$neu" == *"(weiterreichen)" ]]; then          # newest is the relay: wait for it, then for the test run it starts
    echo "warte auf Weiterreichen #$id"
    if ! gh run watch "$id" -R "$REPO" -i 10 --exit-status > /dev/null; then
      gh run view "$id" -R "$REPO" --log-failed | tail -40; echo "Ergebnis: nicht weitergereicht"; exit 1
    fi
    id=""
    for _ in $(seq 1 24); do
      t=$(hp_liste "@" | head -n 1)
      if [ -n "$t" ]; then read -r tid tseit _ <<< "$t"; [[ ! "$tseit" < "$seit" ]] && { id=$tid; break; }; fi
      sleep 5
    done
    [ -n "$id" ] || { echo "Testlauf (vom Stand main) nicht gefunden"; exit 2; }
  fi
  echo "warte auf HP-Test #$id  (https://github.com/$REPO/actions/runs/$id) - ein Gerät rechnet einen Job aufs Mal, Warten ist normal"
  gh run watch "$id" -R "$REPO" -i 30 > /dev/null 2>&1
  gh run view "$id" -R "$REPO" --json jobs,conclusion \
    -t '{{range .jobs}}{{printf "  %-9s %s\n" .conclusion .name}}{{end}}Ergebnis: {{.conclusion}}{{"\n"}}'
  ok=$(gh run view "$id" -R "$REPO" --json jobs -q '[.jobs[] | select(.name == "Tests auf dem Testrechner") | .conclusion][0] // "fehlt"')
  [ "$ok" = success ] && { echo "HP-Test grün"; exit 0; }
  echo "HP-Test nicht grün (Tests auf dem Testrechner: ${ok:-übersprungen}) - Zusammenfassung und Artefakt: https://github.com/$REPO/actions/runs/$id"
  [ $fehler -eq 1 ] && gh run view "$id" -R "$REPO" --log-failed | tail -150
  exit 1
fi

sel=(--branch "$ziel") art="Zweig"
if [[ "$ziel" =~ ^[0-9a-f]{7,40}$ ]] && ! git show-ref -q --verify "refs/heads/$ziel" 2>/dev/null; then
  voll=$(git rev-parse --verify -q "$ziel^{commit}" 2>/dev/null || echo "$ziel")
  sel=(--commit "$voll") art="Commit"; ziel="$voll"
fi

if [ $start -eq 1 ]; then
  [ "$art" = "Zweig" ] || { echo "--start braucht einen Zweig"; exit 2; }
  ab=$(date -u -d '-60 sec' +%Y-%m-%dT%H:%M:%SZ 2>/dev/null)   # only the run started now (not an earlier push run)
  gh workflow run "$WF" -R "$REPO" --ref "$ziel" -f alles="$([ $voll_lauf -eq 1 ] && echo true || echo false)" || exit 1
  echo "gestartet auf $ziel ($([ $voll_lauf -eq 1 ] && echo "alles" || echo "nach den Regeln - alles: --voll"))"; sleep 5; warten=1
fi

echo "CI «$NAME» · $art $ziel"
gh run list -R "$REPO" "${sel[@]}" -L 40 \
  --json databaseId,status,conclusion,headSha,event,createdAt,displayTitle,workflowName \
  -t '{{range .}}{{if eq .workflowName "'"$NAME"'"}}{{printf "%-11s %-9s %.7s %-17s %s  #%.0f  %.50s\n" .status .conclusion .headSha .event (timefmt "02.01. 15:04" .createdAt) .databaseId .displayTitle}}{{end}}{{end}}' || exit 1

[ $warten -eq 1 ] || exit 0

# ---- wait for the run of exactly one commit (never the newest run of the branch: that may belong to an older commit)
if [ "$art" = "Commit" ]; then
  [ -n "$soll" ] || soll="$ziel"
elif [ -z "$soll" ]; then                    # branch: the commit it stands on at origin (what was pushed)
  soll=$(timeout 30 git ls-remote origin "refs/heads/$ziel" 2>/dev/null | cut -f1 | head -n 1)
  [ -n "$soll" ] || soll=$(git rev-parse --verify -q "refs/remotes/origin/$ziel^{commit}" 2>/dev/null)
fi
[ -n "$soll" ] || { echo "Zweig $ziel: Commit unbekannt (nicht auf origin?) – nichts geprüft. Gezielt: $0 <commit> --warten"; exit 2; }
[[ "$soll" =~ ^[0-9a-f]{7,40}$ ]] || { echo "kein Commit: $soll"; exit 2; }
echo "warte auf den Lauf «$NAME» zu Commit ${soll:0:12} (ältere Läufe zählen nicht)"
INT="${CI_INTERVALL:-20}" SUCH="${CI_SUCH_INTERVALL:-5}"
csel=(-L 100); [ ${#soll} -eq 40 ] && csel=(--commit "$soll" -L 40)

lauf_suchen() {   # -> "<id>" of the newest run of workflow NAME whose headSha starts with $soll (and not older than $ab)
  gh run list -R "$REPO" "${csel[@]}" --json databaseId,workflowName,headSha,status,conclusion,createdAt 2>/dev/null |
    python3 -c '
import json, sys
soll, name, ab = sys.argv[1], sys.argv[2], sys.argv[3]
try:
    runs = json.load(sys.stdin)
except ValueError:
    sys.exit(0)
runs = [r for r in runs if r.get("workflowName") == name and str(r.get("headSha", "")).startswith(soll)
        and (not ab or str(r.get("createdAt", "")) >= ab)]
runs.sort(key=lambda r: str(r.get("createdAt", "")), reverse=True)
if runs:
    print(runs[0]["databaseId"])
' "$soll" "$NAME" "${ab:-}"
}
lauf_zustand() {  # -> "<status> <conclusion>"
  gh run view "$1" -R "$REPO" --json status,conclusion 2>/dev/null |
    python3 -c 'import json,sys
try:
    d = json.load(sys.stdin)
except ValueError:
    d = {}
print(d.get("status") or "unbekannt", d.get("conclusion") or "-")'
}

id="" t0=$SECONDS
while :; do
  id=$(lauf_suchen)
  [ -n "$id" ] && break
  if [ $((SECONDS - t0)) -ge "$frist_s" ]; then
    echo "kein Lauf zu ${soll:0:12} innert $((frist_s / 60)) Min. (Workflow «$NAME») – NICHT grün."
    echo "  Gepusht? Zweig enthält ci.yml? GitHub-Störung (https://www.githubstatus.com)? Von Hand: $0 <zweig> --start"
    exit 2
  fi
  sleep "$SUCH"
done
echo "warte auf Lauf #$id  (https://github.com/$REPO/actions/runs/$id)"
t1=$SECONDS gemeldet="" schlange_warn=0 st="" co=""
while :; do
  read -r st co <<< "$(lauf_zustand "$id")"
  [ "$st" = completed ] && break
  if [ "$st" != "$gemeldet" ]; then echo "  Zustand: $st"; gemeldet="$st"; fi
  case "$st" in
    queued|waiting|pending|requested)
      if [ $schlange_warn -eq 0 ] && [ $((SECONDS - t1)) -ge "${CI_SCHLANGE_S:-1800}" ]; then
        echo "  Lauf #$id wartet seit $(( (SECONDS - t1) / 60 )) Min. in der Schlange – GitHub-Störung? (https://www.githubstatus.com)"
        schlange_warn=1
      fi ;;
  esac
  if [ "$max_s" -gt 0 ] && [ $((SECONDS - t1)) -ge "$max_s" ]; then
    echo "Lauf #$id hängt (Zustand «$st» nach $((max_s / 60)) Min.) – aufgehört, Ergebnis UNKLAR, nicht grün."
    echo "  Später nochmals: $0 ${soll:0:12} --warten"
    exit 3
  fi
  sleep "$INT"
done
gh run view "$id" -R "$REPO" --json jobs,conclusion \
  -t '{{range .jobs}}{{printf "  %-9s %s\n" .conclusion .name}}{{end}}Ergebnis: {{.conclusion}}{{"\n"}}'
case "$co" in
  success) exit 0 ;;
  startup_failure)
    echo "GitHub konnte den Lauf #$id nicht starten (startup_failure) – meist eine Störung bei GitHub oder ein Fehler in der"
    echo "  Workflow-Datei. Nicht grün. Neu starten: gh run rerun $id -R $REPO (oder $0 <zweig> --start)"
    exit 1 ;;
  cancelled) echo "Lauf #$id abgebrochen (cancelled; z. B. durch einen neueren Push ersetzt) – nicht grün." ;;
esac
[ $fehler -eq 1 ] && gh run view "$id" -R "$REPO" --log-failed | tail -120
exit 1
