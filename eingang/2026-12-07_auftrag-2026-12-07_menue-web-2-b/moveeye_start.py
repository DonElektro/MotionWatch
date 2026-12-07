#!/usr/bin/env python3
# MoveEye starter (written by MoveEye, the autostart service starts it - do not change). Starts ONLY a program file whose
# size and SHA-256 match what MoveEye recorded: first the file in moveeye_start.json (the version that runs as the service,
# or the one started by hand while autostart is on), then the last good versions of that note, also from the copy
# $MOTIONWATCH_HOME/start_good.json. A file that is not recorded or does not match (newer, changed, half written) is never
# started; if nothing matches, it ends with an error (systemd tries again; start MoveEye once by hand to record it again).
# Same process (exec): systemd sees MoveEye itself (watchdog, stop).
import hashlib, json, os, re, sys
here = os.path.dirname(os.path.abspath(__file__))
name_re = re.compile(r"^webcam_bewegung_\d{1,3}_\d{1,3}_\d{1,3}\.py$")


def load(p):
    try:
        with open(p, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else {}
    except (OSError, ValueError):
        return {}


def checked(c):
    n = os.path.basename(str(c.get("file") or ""))
    p = os.path.join(here, n)
    try:
        if not (name_re.match(n) and os.path.getsize(p) == int(c.get("size", -1))):
            return ""
        h = hashlib.sha256()
        with open(p, "rb") as f:
            for b in iter(lambda: f.read(1 << 20), b""):
                h.update(b)
    except (OSError, ValueError, TypeError):
        return ""
    return p if h.hexdigest() == str(c.get("sha256") or "").lower() else ""


recs = [load(os.path.join(here, "moveeye_start.json"))]
if os.environ.get("MOTIONWATCH_HOME"):
    recs.append(load(os.path.join(os.environ["MOTIONWATCH_HOME"], "start_good.json")))
cands = [d for d in recs if d.get("file")] + [g for d in recs for g in (d.get("good") if isinstance(d.get("good"), list) else []) if isinstance(g, dict)]
path, bad = "", []
for c in cands:
    path = checked(c)
    if path:
        break
    bad.append(os.path.basename(str(c.get("file") or "?")))
if not path:
    sys.exit("MoveEye starter: NO program file matches its recorded checksum in " + here + " (checked: " +
             (", ".join(dict.fromkeys(bad)) or "no note moveeye_start.json / start_good.json") +
             ") - nothing is started. Start MoveEye once by hand (or sudo ... --install-service) to record the file.")
note = ""
if not recs[0].get("file"):
    note = "moveeye_start.json missing or damaged - used the copy in the data folder"
if bad:
    note = (note + "; " if note else "") + "not started (checksum does not match the record): " + ", ".join(dict.fromkeys(bad))
if note:
    note = "MoveEye starter: " + note + " - started " + os.path.basename(path)
    print(note, file=sys.stderr, flush=True)
    os.environ["MW_STARTER_NOTE"] = note
os.execv(sys.executable, [sys.executable, path] + sys.argv[1:])
