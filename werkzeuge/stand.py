#!/usr/bin/env python3
"""Zeiten für den «St»: gemessen statt geschätzt (Besitzer 23.12.2026: «Zeiten im St rechnet ein Skript»).

  python3 werkzeuge/stand.py                                       # laufende Läufe mit Restzeit, dazu die gemessenen Zeiten
  python3 werkzeuge/stand.py --plan "arbeit 30-60, voll, release-mw"   # Schritte nacheinander -> «fertig 14:10–15:00»
  python3 werkzeuge/stand.py --plan "lauf real-5250, release-mw"   # zuerst der laufende Lauf dieses Zweigs (oder seine Nummer)
  python3 werkzeuge/stand.py --ab 16:30 --plan "…"                 # Beginn später als jetzt
  python3 werkzeuge/stand.py --selbsttest                          # ohne Netz

Schritte: «arbeit A-B» (Minuten, die eigene Schätzung) · «lauf ZWEIG|NUMMER» · gemessen auf GitHub:
  voll        volles CI (alle Teile)               thema        CI nach Thema (betroffene Gruppen + Grundprüfungen)
  vorlauf     nur die betroffenen Tests (vor-*)     sim-pakete   Workflow «Sim-Pakete»
  main        Kontrolle auf main nach einer Veröffentlichung (Grundprüfungen, Signatur)
  nacht       voller Lauf auf main mit Export (Nachtlauf, von Hand)
  release-mw / release-sim   vom grünen CI des Inhalts bis zum Signier-Commit auf main (= veröffentlicht), mit allen Pausen
Warten (GitHub) und Arbeit stehen getrennt. Eine Spanne = 20 bis 80 % der letzten Läufe (rund 6 von 10 Läufen liegen darin), Schritte
werden zusammengezählt. Abgebrochene Läufe zählen nicht; ein Lauf mit zweitem Versuch zählt als rot, seine Dauer nicht. Weniger als
MIN_N Messungen: «zu wenig Daten» statt einer Zahl. Braucht gh (nur Lesen).
"""
import argparse
import datetime
import json
import os
import re
import subprocess
import sys
from concurrent.futures import ThreadPoolExecutor

REPO = os.environ.get("CI_REPO", "DonElektro/MotionWatch")
MIN_N = 5                       # fewer measurements say nothing
LETZTE = 30                     # only the newest so many runs of a kind (the CI changes)
SEITEN = 2                      # pages of 100 runs of ci.yml
ARTEN = ("voll", "thema", "vorlauf", "main", "nacht", "sim-pakete", "release-mw", "release-sim")
SPEICHER = os.path.join(os.path.expanduser("~"), ".cache", "moveeye", "stand_laeufe.json")   # finished runs never change: kind + end
TAGE = ("Mo", "Di", "Mi", "Do", "Fr", "Sa", "So")
UTC = datetime.timezone.utc


class Unklar(Exception):
    """a step that cannot be calculated - said, never guessed"""


# ---- pure part (self-test) ------------------------------------------------------------------------------------------------
def zeit(s):
    return datetime.datetime.fromisoformat(s.replace("Z", "+00:00"))


def quantil(xs, q):
    xs = sorted(xs)
    p = (len(xs) - 1) * q
    i = int(p)
    return xs[i] + (xs[min(i + 1, len(xs) - 1)] - xs[i]) * (p - i)


def spanne(xs):
    """(20 %, median, 80 %) or None when there are too few"""
    return None if len(xs) < MIN_N else tuple(quantil(xs, q) for q in (0.2, 0.5, 0.8))


def art_lauf(lauf, jobs):
    """kind of a run of ci.yml from what was skipped (no log needed); None = not known yet"""
    if not any(j["name"].startswith("Auswahl") and j.get("conclusion") for j in jobs):
        return None
    lief = lambda w: any(w in j["name"] and j.get("conclusion") != "skipped" for j in jobs)
    alles = all(lief(w) for w in ("MoveEye · Web", "Simulator · Pakete", "Simulator · läuft", "USB-Installer", "HP-Update", "Pi-Dienst"))
    if lauf["head_branch"] == "main":
        return "nacht" if alles else "main"
    return "voll" if alles else "thema"


def messen(laeufe):
    """[{art, status, conclusion, versuch, min}] newest first -> {art: {"min": [minutes], "n": counted, "rot": red}}"""
    out = {}
    for r in laeufe:
        if r["status"] != "completed" or r["conclusion"] not in ("success", "failure") or not r.get("art"):
            continue
        d = out.setdefault(r["art"], {"min": [], "n": 0, "rot": 0})
        if d["n"] >= LETZTE:
            continue
        d["n"] += 1
        d["rot"] += r["conclusion"] == "failure" or r["versuch"] > 1
        if r["versuch"] == 1:
            d["min"].append(r["min"])
    return out


def rest(minuten, gelaufen):
    """what is left of a run that has already run «gelaufen» minutes: only the earlier runs that took longer count.
    -> (from, to) minutes or None (longer than almost every run before: nobody knows)"""
    laenger = [x - gelaufen for x in minuten if x > gelaufen]
    if len(minuten) < MIN_N or len(laenger) < 3:
        return None
    return quantil(laenger, 0.2), quantil(laenger, 0.8)


def uhr(t, jetzt):
    """HH:MM in Swiss time, on another day «Do 04:00» (more than 6 days away: with the date)"""
    if t.date() == jetzt.date():
        return t.strftime("%H:%M")
    return (TAGE[t.weekday()] if abs((t.date() - jetzt.date()).days) < 7 else t.strftime("%d.%m.")) + t.strftime(" %H:%M")


def runden(t, auf):
    """to 5 minutes, outwards (a finer time would only look exact)"""
    m = t.replace(second=0, microsecond=0)
    if auf and m < t:
        m += datetime.timedelta(minutes=1)
    r = m.minute % 5
    return m + datetime.timedelta(minutes=(5 - r) if auf and r else -r)


def von_bis(a, b, jetzt):
    a, b = runden(a, False), runden(b, True)
    if a < jetzt:
        a = jetzt.replace(second=0, microsecond=0)
    ta, tb = uhr(a, jetzt), uhr(b, jetzt)
    return "%s–%s" % (ta, tb[-5:] if a.date() == b.date() and a.date() != jetzt.date() else tb)


def dauer(a, b):
    a, b = int(round(a)), int(round(b))
    return "%d Min." % a if a == b else "%d–%d Min." % (a, b)


def plan_lesen(text):
    """"arbeit 30-60, voll, lauf real-x" -> [("arbeit", (30, 60)), ("voll", None), ("lauf", "real-x")]"""
    out = []
    for s in [x.strip() for x in text.split(",") if x.strip()]:
        m = re.fullmatch(r"arbeit\s+(\d+)(?:\s*[-–]\s*(\d+))?", s)
        if m:
            a = int(m.group(1)); b = int(m.group(2) or a)
            if b < a:
                raise ValueError("«%s»: zuerst die kleinere Zahl" % s)
            out.append(("arbeit", (a, b)))
        elif re.fullmatch(r"lauf\s+\S+", s):
            out.append(("lauf", s.split()[1]))
        elif s in ARTEN:
            out.append((s, None))
        else:
            raise ValueError("«%s» kenne ich nicht (arbeit A-B, lauf ZWEIG, %s)" % (s, ", ".join(ARTEN)))
    if not out:
        raise ValueError("leerer Plan")
    return out


def rechnen(schritte, werte, laufend, start):
    """-> (rows [(name, kind «Arbeit» / «Warten», from, to, finished from, finished to)], sums {"Arbeit", "Warten"}, reserve
    (probability of at least one red run in %, minutes until it is repeated) or None). Unklar as soon as one step has no number."""
    a = b = start
    zeilen, summe, gruen, wieder = [], {"Arbeit": [0.0, 0.0], "Warten": [0.0, 0.0]}, 1.0, 0.0
    for name, wert in schritte:
        art = "Arbeit" if name == "arbeit" else "Warten"
        if name == "arbeit":
            x, y = wert
        elif name == "lauf":
            r = next((r for r in laufend if wert in (r["zweig"], str(r["id"]))), None)
            if r is None:
                raise Unklar("kein laufender CI-Lauf zu «%s»" % wert)
            d = werte.get(r["art"] or "", {"min": [], "n": 0, "rot": 0})
            re_ = rest(d["min"], r["gelaufen"])
            if re_ is None:
                raise Unklar("Lauf %s: %s" % (wert, rest_text(r, d)))
            x, y = re_
            name = "%s (%s)" % (wert, r["art"])
        else:
            d = werte.get(name, {"min": [], "n": 0, "rot": 0})
            s = spanne(d["min"])
            if s is None:
                raise Unklar("«%s»: zu wenig Daten (%d Messungen, nötig %d)" % (name, len(d["min"]), MIN_N))
            x, y = s[0], s[2]
        if art == "Warten" and not name.startswith("release") and d["n"]:
            gruen *= 1.0 - d["rot"] / d["n"]
            if len(d["min"]) >= MIN_N:
                wieder = max(wieder, quantil(d["min"], 0.8))
        summe[art][0] += x; summe[art][1] += y
        a += datetime.timedelta(minutes=x); b += datetime.timedelta(minutes=y)
        zeilen.append((name, art, x, y, a, b))
    return zeilen, summe, (round((1 - gruen) * 100), wieder) if gruen < 0.995 else None


def rest_text(r, d):
    if r["art"] is None:
        return "Art noch nicht bekannt (Auswahl läuft)"
    if len(d["min"]) < MIN_N:
        return "zu wenig Daten (%d Messungen)" % len(d["min"])
    return "offen, läuft schon %d Min. (üblich %s)" % (r["gelaufen"], dauer(quantil(d["min"], 0.2), quantil(d["min"], 0.8)))


def plan_text(schritte, werte, laufend, start, jetzt):
    zeilen, summe, reserve = rechnen(schritte, werte, laufend, start)
    L = ["| Schritt | Dauer | fertig |", "|---|---|---|"]
    for name, art, x, y, a, b in zeilen:
        L.append("| %s | %s | %s |" % (name if art == "Arbeit" else "⏳ " + name, dauer(x, y), von_bis(a, b, jetzt)))
    e = zeilen[-1]
    L.append("| **Gesamt** | %s | **%s** |" % (dauer(summe["Arbeit"][0] + summe["Warten"][0], summe["Arbeit"][1] + summe["Warten"][1]),
                                             von_bis(e[4], e[5], jetzt)))
    L.append("")
    L.append("Arbeit %s · Warten %s" % (dauer(*summe["Arbeit"]), dauer(*summe["Warten"])))
    if reserve:
        L.append("Reserve: in %d %% der Fälle ist ein Lauf rot, dann bis %s (+%d Min. für die Wiederholung, ohne das Beheben)"
                 % (reserve[0], uhr(runden(e[5] + datetime.timedelta(minutes=reserve[1]), True), jetzt), round(reserve[1])))
    return "\n".join(L)


def laufend_text(laufend, werte, jetzt):
    if not laufend:
        return "Kein CI-Lauf unterwegs."
    L = ["| Lauf | Stand | fertig |", "|---|---|---|"]
    for r in laufend:
        d = werte.get(r["art"] or "", {"min": [], "n": 0, "rot": 0})
        x = rest(d["min"], r["gelaufen"])
        f = von_bis(jetzt + datetime.timedelta(minutes=x[0]), jetzt + datetime.timedelta(minutes=x[1]), jetzt) if x else rest_text(r, d)
        L.append("| %s | %s, %d Min. | %s |" % (r["zweig"], r["art"] or "?", r["gelaufen"], f))
    return "\n".join(L)


def werte_text(werte):
    L = ["| Gemessen | Mitte | Spanne | rot |", "|---|---|---|---|"]
    for art in ARTEN:
        d = werte.get(art)
        if not d:
            continue
        s = spanne(d["min"])
        rot = "–" if art.startswith("release") else "%d von %d" % (d["rot"], d["n"])
        L.append("| %s | %s | %s |" % (art, "%d Min. | %s" % (round(s[1]), dauer(s[0], s[2])) if s else "– | zu wenig Daten (%d)" % len(d["min"]), rot))
    return "\n".join(L)


def releases(roh, ende):
    """minutes from the end of the green CI of the content to the signing commit on main: the title of the signing commit names
    both («Sim 3.127.0 signiert (release.py, Inhalt 667a7e150b)»). roh = runs, newest first; ende {run id: end}"""
    out = {}
    for r in roh:
        m = re.match(r"(MoveEye|Sim) \S+ signiert \(release\.py, Inhalt ([0-9a-f]{7,40})\)", r["display_title"])
        if not m or r["head_branch"] != "main" or r["event"] != "push":
            continue
        vor = [ende[i["id"]] for i in roh if i["head_sha"].startswith(m.group(2)) and i["head_branch"] != "main" and
               i["conclusion"] == "success" and i["id"] in ende and ende[i["id"]] <= zeit(r["created_at"])]
        if vor:
            d = out.setdefault("release-mw" if m.group(1) == "MoveEye" else "release-sim", {"min": [], "n": 0, "rot": 0})
            if d["n"] < LETZTE:
                d["n"] += 1
                d["min"].append((zeit(r["created_at"]) - max(vor)).total_seconds() / 60.0)
    return out


# ---- GitHub ---------------------------------------------------------------------------------------------------------------
def gh(pfad):
    try:
        r = subprocess.run(["gh", "api", "repos/%s/%s" % (REPO, pfad)], capture_output=True, text=True, timeout=60)
        if r.returncode == 0:
            return json.loads(r.stdout)
    except (OSError, ValueError, subprocess.TimeoutExpired):
        pass
    raise Unklar("GitHub antwortet nicht (%s) – keine Zeiten" % pfad.split("?")[0])


def holen(jetzt):
    """(measured {art: …}, running [{id, zweig, art, gelaufen}])"""
    roh = []
    for s in range(1, SEITEN + 1):
        roh += gh("actions/workflows/ci.yml/runs?per_page=100&page=%d" % s)["workflow_runs"]
    roh = list({r["id"]: r for r in roh}.values())
    zaehlt = [r for r in roh if r["status"] != "completed" or r["conclusion"] in ("success", "failure")]
    try:
        with open(SPEICHER, encoding="utf-8") as f:
            merk = {k: v for k, v in json.load(f).items() if v[0] in ARTEN and zeit(v[1])}
    except (OSError, ValueError, AttributeError, TypeError, IndexError):
        merk = {}
    key = lambda r: "%d.%d" % (r["id"], r["run_attempt"])
    fehlt = [r for r in zaehlt if r["status"] != "completed" or key(r) not in merk]
    with ThreadPoolExecutor(8) as ex:
        jobs = dict(zip([r["id"] for r in fehlt], ex.map(lambda r: gh("actions/runs/%d/jobs?per_page=100" % r["id"])["jobs"], fehlt)))
    for r in fehlt:
        r["art"] = art_lauf(r, jobs[r["id"]])
        fertig = [j["completed_at"] for j in jobs[r["id"]] if j.get("completed_at") and j.get("conclusion") != "skipped"]
        if r["status"] == "completed" and r["art"]:
            merk[key(r)] = [r["art"], max(fertig) if fertig else r["updated_at"]]
    for r in zaehlt:
        if r["status"] == "completed" and key(r) in merk:
            r["art"], r["updated_at"] = merk[key(r)]
    try:
        os.makedirs(os.path.dirname(SPEICHER), exist_ok=True)
        with open(SPEICHER + ".neu", "w", encoding="utf-8") as f:
            json.dump({key(r): merk[key(r)] for r in zaehlt if key(r) in merk}, f)
        os.replace(SPEICHER + ".neu", SPEICHER)
    except OSError:
        pass                                                     # (only slower next time)
    weitere = [("sim-pakete", "sim_pi.yml")]
    if any(w["path"].endswith("/vorlauf.yml") for w in gh("actions/workflows?per_page=100")["workflows"]):
        weitere.append(("vorlauf", "vorlauf.yml"))
    for art, wf in weitere:
        for r in gh("actions/workflows/%s/runs?per_page=50" % wf)["workflow_runs"]:
            zaehlt.append(dict(r, art=art))
    laeufe, laufend, ende = [], [], {}
    for r in zaehlt:
        start = zeit(r["run_started_at"] or r["created_at"])
        e = zeit(r["updated_at"])
        if r["status"] == "completed":
            ende[r["id"]] = e
            laeufe.append({"art": r["art"], "status": r["status"], "conclusion": r["conclusion"], "versuch": r["run_attempt"],
                           "min": (e - start).total_seconds() / 60.0})
        else:
            laufend.append({"id": r["id"], "zweig": r["head_branch"] if r["art"] != "sim-pakete" else "sim-pakete", "art": r["art"],
                            "gelaufen": max(0.0, (jetzt - start).total_seconds() / 60.0)})
    werte = messen(laeufe)
    werte.update(releases(roh, ende))
    return werte, laufend


# ---- self-test ------------------------------------------------------------------------------------------------------------
def selbsttest():
    f = []

    def gleich(was, ist, soll):
        if ist != soll:
            f.append("%s: %r statt %r" % (was, ist, soll))
    T = lambda s: datetime.datetime.strptime("2026-12-" + s, "%Y-%m-%d %H:%M")
    W = {"voll": {"min": [20, 25, 30, 35, 40, 45], "n": 8, "rot": 2}, "release-mw": {"min": [10] * 5, "n": 5, "rot": 0},
         "vorlauf": {"min": [9, 9], "n": 2, "rot": 0}}
    gleich("Spanne", spanne([10, 20, 30, 40, 50]), (18.0, 30.0, 42.0))
    gleich("zu wenig", spanne([1, 2, 3, 4]), None)
    # a day later, midnight, rounding outwards, never before now
    gleich("Uhr heute", uhr(T("23 14:05"), T("23 12:00")), "14:05")
    gleich("Uhr morgen", uhr(T("24 04:00"), T("23 12:00")), "Do 04:00")
    gleich("über Mitternacht", von_bis(T("23 23:52"), T("24 00:21"), T("23 23:00")), "23:50–Do 00:25")
    gleich("beide morgen", von_bis(T("24 03:00"), T("24 04:00"), T("23 23:00")), "Do 03:00–04:00")
    gleich("nie in der Vergangenheit", von_bis(T("23 12:03"), T("23 12:07"), T("23 12:02")), "12:02–12:10")
    gleich("runden Stunde", runden(T("23 23:58"), True), T("24 00:00"))
    # a running run: only longer runs count; longer than nearly all = open
    gleich("Rest", [round(x, 6) for x in rest([20, 25, 30, 35, 40, 45], 28)], [5.0, 14.0])
    gleich("Rest: länger als üblich", rest([20, 25, 30, 35, 40, 45], 41), None)
    gleich("Rest: zu wenig Daten", rest([20, 30, 40], 5), None)
    L = [{"id": 7, "zweig": "real-x", "art": "voll", "gelaufen": 60.0}]
    if "offen, läuft schon 60 Min." not in laufend_text(L, W, T("23 12:00")):
        f.append("laufender Lauf über der Spanne: " + laufend_text(L, W, T("23 12:00")))
    # kinds
    J = lambda **k: [{"name": n, "conclusion": "skipped" if n in k.get("weg", ()) else "success"} for n in
                     ("Auswahl · was", "MoveEye · Web · kern", "Simulator · Pakete (x)", "Simulator · läuft (x)", "USB-Installer · 5",
                      "HP-Update · x", "Pi-Dienst · x", "MoveEye · Signatur (x)")]
    web = ("MoveEye · Web · kern", "USB-Installer · 5")
    for was, zweig, weg, soll in (("voll", "real-x", (), "voll"), ("thema", "real-x", web[1:], "thema"), ("main kurz", "main", web, "main"),
                                  ("Nacht", "main", (), "nacht")):
        gleich("Art " + was, art_lauf({"head_branch": zweig}, J(weg=weg)), soll)
    gleich("Art unbekannt", art_lauf({"head_branch": "real-x"}, [{"name": "Auswahl · was", "conclusion": None}]), None)
    # cancelled runs never count; a second attempt is red, its time does not count
    R = lambda c, v, m: {"art": "voll", "status": "completed", "conclusion": c, "versuch": v, "min": m}
    gleich("messen", messen([R("success", 1, 30), R("cancelled", 1, 3), R("success", 2, 99), R("failure", 1, 31)])["voll"],
           {"min": [30, 31], "n": 3, "rot": 2})
    # plan
    p = plan_lesen("arbeit 30-60, voll, release-mw")
    gleich("Plan", p, [("arbeit", (30, 60)), ("voll", None), ("release-mw", None)])
    z, s, res = rechnen(p, W, [], T("23 22:40"))
    gleich("Plan Summe", (s["Arbeit"], s["Warten"], res), ([30.0, 60.0], [35.0, 50.0], (25, 40.0)))
    gleich("Plan Ende", (z[-1][4], z[-1][5]), (T("23 23:45"), T("24 00:30")))
    tx = plan_text(p, W, [], T("23 22:40"), T("23 22:40"))
    if "**23:45–Do 00:30**" not in tx or "Arbeit 30–60 Min. · Warten 35–50 Min." not in tx or "bis Do 01:10" not in tx:
        f.append("Plan Text:\n" + tx)
    for was, schritt in (("zu wenig Daten", [("vorlauf", None)]), ("keine Daten", [("thema", None)]), ("kein Lauf", [("lauf", "real-y")]),
                         ("Lauf zu lang", [("lauf", "real-x")])):
        try:
            rechnen(schritt, W, L, T("23 12:00"))
            f.append(was + ": trotzdem eine Zahl")
        except Unklar:
            pass
    for falsch in ("arbeit 60-30", "quatsch", ""):
        try:
            plan_lesen(falsch)
            f.append("Plan «%s» angenommen" % falsch)
        except ValueError:
            pass
    roh = [{"id": 2, "display_title": "Sim 1.2.0 signiert (release.py, Inhalt abcdef1234)", "head_branch": "main", "event": "push",
            "created_at": "2026-12-23T09:12:00Z", "head_sha": "9" * 40, "conclusion": "success"},
           {"id": 1, "display_title": "Sim 1.2.0", "head_branch": "real-s", "event": "push", "created_at": "2026-12-23T08:30:00Z",
            "head_sha": "abcdef1234" + "0" * 30, "conclusion": "success"}]
    gleich("Release", releases(roh, {1: zeit("2026-12-23T09:00:00Z")}), {"release-sim": {"min": [12.0], "n": 1, "rot": 0}})
    for x in f:
        print("FEHLER: " + x)
    print("stand Selbsttest: %s" % ("OK" if not f else "%d Fehler" % len(f)))
    return 1 if f else 0


def main():
    ap = argparse.ArgumentParser(description="Gemessene Zeiten für den «St»")
    ap.add_argument("--plan", default="")
    ap.add_argument("--ab", default="", metavar="HH:MM")
    ap.add_argument("--selbsttest", action="store_true")
    a = ap.parse_args()
    if a.selbsttest:
        return selbsttest()
    try:
        from zoneinfo import ZoneInfo
        jetzt = datetime.datetime.now(ZoneInfo("Europe/Zurich"))
    except Exception:
        print("Schweizer Zeit nicht verfügbar (Zeitzonen fehlen: pip install tzdata) – keine Zeiten")
        return 2
    try:
        schritte = plan_lesen(a.plan) if a.plan else []
        start = jetzt
        if a.ab:
            h, m = map(int, a.ab.split(":"))
            start = jetzt.replace(hour=h, minute=m, second=0, microsecond=0)
            if start < jetzt:
                start += datetime.timedelta(days=1)
    except ValueError as e:
        print("Eingabe: %s" % e)
        return 2
    try:
        werte, laufend = holen(jetzt)
        print("**Zeiten %s**\n" % jetzt.strftime("%H:%M"))
        if schritte:
            print(plan_text(schritte, werte, laufend, start, jetzt))
        else:
            print(laufend_text(laufend, werte, jetzt) + "\n\n" + werte_text(werte))
    except Unklar as e:
        print("Zeit offen: %s" % e)
        return 3
    return 0


if __name__ == "__main__":
    sys.exit(main())
