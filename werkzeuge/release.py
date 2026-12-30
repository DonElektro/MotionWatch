#!/usr/bin/env python3
"""Veröffentlichen – der EINZIGE Weg für jede Spur (📷 MoveEye, 🎮 Sim, 🧩 Gehäuse). Besitzer 09.12.2026 17:30: «Veröffentlichen
nur noch über ein Skript, das bei Rot hart stoppt … der Signier-Commit kann erst auf main getestet werden → so behandeln, dass
nicht jedes Release blockiert, aber nie ohne grünes CI des Inhalts-Commits gepusht wird.»

  python3 werkzeuge/release.py --zweig real-xyz --commit 1a2b3c4 --schluessel ~/MotionWatch_Signierschluessel.txt
  python3 werkzeuge/release.py --zweig real-xyz --commit 1a2b3c4 --probe        # Trockenlauf: zeigt die Schritte und was rot wäre
  python3 werkzeuge/release.py --zweig real-sim --commit 5d6e7f8 --schluessel … --notiz "Was neu ist"   # Sim (Notiz für «anhang»)
  python3 werkzeuge/release.py --zweig real-geh --commit 9a8b7c6                 # Gehäuse (kein Schlüssel nötig)

Läuft im Repository mit ausgechecktem, sauberem «main» (= origin/main). Schritte – beim ERSTEN roten hört es auf (Exit 1),
nichts wird danach noch versucht, kein Befehl hängt an einem anderen (keine Shell, keine «;»-Ketten):
   1. Eingaben: Zweig und Commit (der gemeldete Commit, nicht der Zweigkopf)
   2. Arbeitsstand: main ausgecheckt, sauber, gleich origin/main
   3. Commit auf origin: gehört zum Zweig auf origin
   4. Geheimnis-Scan GENAU dieses Commits (geheimnis_scan.py --commit)
   5. Spuren erkennen (MoveEye / Sim / Gehäuse) und «nur eine Version unterwegs» (Besitzer 09.12.2026 17:30)
   6. Schlüsseldatei (nur MoveEye / Sim): ausserhalb des Repositorys, Format; Pfad und Inhalt erscheinen NIE in Ausgabe / Log
   7. CI genau dieses Commits grün – welches, hängt von der Spur ab (Besitzer 13.12.2026: «Vor einer MoveEye-Veröffentlichung:
      Voller Test bleibt Pflicht», «Sim-/Gehäuse-/Werkzeug-/Text-Releases nur nach Thema»):
        · MoveEye dabei (auch Stufe 1): VOLLES CI (Auswahl «Art: voll» / «Themen: alle»; ein Lauf nach Thema zählt nicht)
        · nur Sim / Gehäuse / Werkzeuge (--spur keine) / reine Texte: CI NACH THEMA genügt (Art «thema»: die betroffenen
          Gruppen + Grundprüfungen, verglichen mit main; ein voller Lauf zählt auch). Nie zählen: «doppelt» (gleicher Commit
          wie main, nur Grundprüfungen) und «probe» (von Hand, als wären nur bestimmte Dateien geändert).
      Fehlt der nötige Lauf und steht der Zweig auf origin genau auf dem Commit: starten (ci_status.sh --start [--voll]) und
      warten. Ein zusammengeführter Stand braucht sein EIGENES CI – die Läufe seiner Teile zählen nie (Besitzer 09.12.2026 12:27).
   8. Nach main: nur fast-forward auf genau diesen Commit (ein Merge-Commit wäre ein neuer, ungeprüfter Stand → Stopp:
      zuerst origin/main in den Zweig mergen, pushen, volles CI, dann nochmals)
   9. Spur-Schritte: Sim = Inhalt auf main pushen, Workflow «Sim-Pakete», sim_anhang.py / pi_asset.py holen,
      versionen.py --anhang-json; Gehäuse = bau_pruefen.py
  10. Signieren lokal (bauen.py --signieren bzw. --nur-signieren, mit Selbsttest MIT Signaturen) – danach dürfen sich nur
      versions.json (Sim: auch simulator3d/version.json) geändert haben, sonst Stopp; Signier-Commit
  11. release_pruefen.py --ohne-ci (nichts halb, --streng mit Signaturen, versionen.py --pruefen, Geheimnis-Scan)
  12. Push auf main – nur wenn das nötige CI (Schritt 7) des Inhalts-Commits grün war (sonst verweigert, egal wie man hierher kam)
  13. CI des Signier-Commits auf main beobachten: blockiert das Release nicht mehr (schon gepusht), aber Rot wird LAUT
      gemeldet (Exit 4). Auf main laufen dafür nur die Grundprüfungen + Job «Signatur» (ci_auswahl.py, Art «signier»;
      ein schon grün geprüfter Inhalt: Art «geprueft»); ALLES prüft jede Nacht der Nachtlauf.
  14. «Zuletzt veröffentlicht: MoveEye … · Sim … · Gehäuse …»
MoveEye «Stufe 1» (vorstufe.json nennt APP_VERSION, docs/regeln/Testen_CI.md «Release in zwei Stufen»): ohne Signieren, nur nach main.

Weitere Schalter: --spur auto|mw|sim|geh|keine (Standard auto; muss zur Erkennung passen), --mehrere-spuren (zwei Spuren in einem
Lauf, nie MoveEye + Sim), --nicht-beobachten (Schritt 13 nur anzeigen), --ohne-sim-pakete (Assets von sim-X.Y.Z gibt es schon).
--vor-push (nur mit --probe, für gross_start.py): der Commit darf noch lokal sein und ist selbst ausgecheckt statt main; was erst beim
Veröffentlichen da sein muss (Schlüssel, --notiz), ist offen statt rot. Alle anderen Prüfungen bleiben gleich.
--probe schreibt nichts (kein Merge, kein Signieren, kein Commit, kein Push, kein CI-Start; nur «git fetch» und Lesen) und
läuft auch nach Rot weiter, damit alles sichtbar wird. Exit: 0 fertig · 1 Stopp (rot, nichts gepusht oder nur der grüne
Inhalt) · 2 Eingaben falsch · 4 veröffentlicht, aber CI auf main nicht grün. Test: werkzeuge/release_skript_test.py.
"""
import argparse
import datetime
import json
import os
import re
import shutil
import subprocess
import sys
import time

HIER = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ci_kurz  # noqa: E402  (second big check short: conditions and switch in one place)
REPO_GH = os.environ.get("CI_REPO", "DonElektro/MotionWatch")
SPUR_NAME = {"mw": "MoveEye", "sim": "Sim", "geh": "Gehäuse", "keine": "keine (nur Dateien, keine neue Nummer)"}
SIGNIER_DATEIEN = {"mw": {"versions.json"}, "sim": {"versions.json", "simulator3d/version.json"}}
MW_DATEI = re.compile(r"^webcam_bewegung_(\d+)_(\d+)_(\d+)\.py$")
SCHLUESSEL = re.compile(r"^[0-9a-fA-F]{64}$")


class Stopp(Exception):
    """a red step: stop at once (in --probe: note it and go on)"""


class EingabeFehler(Stopp):
    """wrong / missing arguments: exit 2"""


class Offen(Exception):
    """--probe: the step cannot be checked without writing / without an earlier step (not red by itself)"""


def vkey(v):
    try:
        return tuple(int(x) for x in str(v).strip().split("."))
    except ValueError:
        return ()


# ---- reading a state (pure parts: tested without git) -------------------------------------------------------------------
def stand_aus(dateien):
    """dateien: {pfad: text or None, "_namen": [top-level file names]} -> the numbers of one state"""
    def suche(pfad, muster):
        m = re.search(muster, dateien.get(pfad) or "", re.M)
        return m.group(1) if m else ""
    try:
        man = json.loads(dateien.get("versions.json") or "{}")
    except ValueError:
        man = {}
    sim_block = man.get("sim") if isinstance(man.get("sim"), dict) else {}
    ah = sim_block.get("anhang") if isinstance(sim_block.get("anhang"), dict) else {}
    try:
        geh = str(json.loads(dateien.get("hardware/gehaeuse/bau.json") or "{}").get("version") or "")
    except ValueError:
        geh = ""
    try:
        vs = json.loads(dateien.get("vorstufe.json") or "null")
    except ValueError:
        vs = {"version": "?"}
    return {"app": suche("quelle/010_grundlagen.py", r'^APP_VERSION = "([^"]+)"'),
            "signiert": sorted({str(e.get("version")) for e in man.get("versions") or [] if isinstance(e, dict)}, key=vkey),
            "sim": suche("simulator3d/scripts/main.gd", r'^const VERSION := "([^"]+)"'),
            "sim_signiert": str(ah.get("ver") or sim_block.get("ver") or ""),
            "geh": geh,
            "mw_dateien": sorted({".".join(m.groups()) for m in (MW_DATEI.match(n) for n in dateien.get("_namen") or []) if m}, key=vkey),
            "vorstufe": "" if vs is None else str(vs.get("version") or "?") if isinstance(vs, dict) else "?"}


def spuren_pruefen(inhalt, main, geh_pub, wunsch="auto", mehrere=False):
    """-> (spuren, vorstufe, probleme). spuren = what this content would publish; probleme = red (one version in flight)"""
    probleme, spuren = [], []
    signiert = set(inhalt["signiert"]) | set(main["signiert"])        # published = signed in the content OR already on main
    sim_pub = max(inhalt["sim_signiert"], main["sim_signiert"], key=vkey)
    if inhalt["app"] and inhalt["app"] not in signiert:
        spuren.append("mw")
    if inhalt["sim"] and vkey(inhalt["sim"]) > vkey(sim_pub):
        spuren.append("sim")
    if inhalt["geh"] and (not geh_pub or vkey(inhalt["geh"]) > vkey(geh_pub)):
        spuren.append("geh")
    # «Nur eine Version unterwegs» (Besitzer 09.12.2026 17:30): erst veröffentlichen, dann die nächste Version bauen lassen
    extra = [v for v in inhalt["mw_dateien"] if v not in signiert and v != inhalt["app"]]
    if extra:
        probleme.append("zweite unsignierte MoveEye-Datei im Inhalt: %s (neben APP_VERSION %s) – nur eine Version unterwegs"
                        % (", ".join(extra), inhalt["app"]))
    if main["app"] and main["app"] not in main["signiert"] and main["app"] != inhalt["app"]:
        probleme.append("auf main wartet schon MoveEye %s unsigniert – zuerst diese veröffentlichen (nur eine Version unterwegs)"
                        % main["app"])
    if main["sim"] and vkey(main["sim"]) > vkey(main["sim_signiert"]) and main["sim"] != inhalt["sim"]:
        probleme.append("auf main wartet schon Sim %s unsigniert – zuerst diese veröffentlichen (nur eine Version unterwegs)"
                        % main["sim"])
    if main["geh"] and geh_pub and vkey(main["geh"]) > vkey(geh_pub) and main["geh"] != inhalt["geh"]:
        probleme.append("auf main wartet schon Gehäuse %s ohne Release geh-%s – zuerst diesen Release (Workflow «Bausatz»)"
                        % (main["geh"], main["geh"]))
    for spur, a, b in (("mw", inhalt["app"], main["app"]), ("sim", inhalt["sim"], main["sim"]), ("geh", inhalt["geh"], main["geh"])):
        if a and b and vkey(a) < vkey(b):
            probleme.append("%s %s ist kleiner als auf main (%s) – keine Nummer wird je kleiner" % (SPUR_NAME[spur], a, b))
    vorstufe = False
    if inhalt["vorstufe"]:
        if inhalt["vorstufe"] != inhalt["app"]:
            probleme.append("vorstufe.json nennt %s, APP_VERSION ist %s" % (inhalt["vorstufe"], inhalt["app"]))
        else:
            vorstufe = True
    if len(spuren) > 1 and not mehrere:
        probleme.append("mehrere Spuren neu (%s) – nur eine Version unterwegs; bewusst zusammen: --mehrere-spuren"
                        % " + ".join(SPUR_NAME[s] for s in spuren))
    if "mw" in spuren and "sim" in spuren:
        probleme.append("MoveEye und Sim gehen nicht in einem Lauf (die Sim-Pakete brauchen den Inhalt zuerst auf main, die "
                        "unsignierte MoveEye wäre dort rot): zuerst Sim veröffentlichen, dann MoveEye")
    if wunsch != "auto":
        passt = (not spuren) if wunsch == "keine" else (spuren == [wunsch] or (mehrere and wunsch in spuren))
        if not passt:
            probleme.append("--spur %s passt nicht zur Erkennung (%s)" % (wunsch, " + ".join(SPUR_NAME[s] for s in spuren) or "keine neue Nummer"))
    elif not spuren:
        probleme.append("keine Spur hat eine neue Nummer – nichts zu veröffentlichen (nur Dateien nach main: --spur keine)")
    return spuren, vorstufe, probleme


ZAEHLT = {"voll": ("voll",), "thema": ("voll", "thema")}    # which kinds of run count for which need (ci_auswahl.py ARTEN)


def lauf_art(r):
    """kind of a run: «voll» / «thema» / «signier» / «geprueft» / «doppelt» / «probe» / None (not known yet). Older runs (before the
    line «Art: …» in the selection) only have «voll» True / False: True = voll, False = thema."""
    a = r.get("art")
    if a:
        return a
    v = r.get("voll")
    return None if v is None else ("voll" if v else "thema")


def ci_bewerten(laeufe, noetig="voll", kurz=False):
    """runs of ONE commit (each {id, status, conclusion, voll, art, createdAt}) -> ("gruen" | "rot" | "laeuft" | "fehlt", run)
    noetig «voll» (MoveEye): only a FULL run counts. noetig «thema» (only Sim / Gehäuse / tools / texts): a run by theme counts too
    (never «doppelt» / «probe»). kurz=True (only after Release.kurz_gilt): «kurz» counts like a full run. The newest finished counting run decides (a red re-run is red, even if an older one was green)."""
    zaehlt = ZAEHLT[noetig] + (("kurz",) if kurz else ())
    laeufe = sorted(laeufe, key=lambda r: str(r.get("createdAt", "")), reverse=True)
    fertig = [r for r in laeufe if r.get("status") == "completed" and lauf_art(r) in zaehlt and r.get("conclusion") != "cancelled"]
    if fertig:
        return ("gruen" if fertig[0].get("conclusion") == "success" else "rot"), fertig[0]
    offen = [r for r in laeufe if r.get("status") != "completed" and (lauf_art(r) is None or lauf_art(r) in zaehlt)]
    if offen:
        return "laeuft", offen[0]
    return "fehlt", None


def art_aus_log(log):
    """log of the job «Auswahl» -> kind of the run (None = no selection in it)"""
    m = re.search(r"Art: \*\*([a-z]+)\*\*", log or "")
    if m:
        return m.group(1)
    if "Themen: **alle**" in (log or ""):
        return "voll"
    if "PROBE (von Hand" in (log or "") or "gleicher Commit wie main" in (log or ""):
        return "zaehlt-nicht"
    if "Themen: **" in (log or ""):
        return "thema"
    return None


# ---- GitHub (real); the test replaces it --------------------------------------------------------------------------------
class GitHubCI:
    def __init__(self, rel):
        self.rel = rel
        self._voll = {}

    def laeufe(self, sha):
        rc, out = self.rel.befehl(["gh", "run", "list", "-R", REPO_GH, "--workflow", "ci.yml", "--commit", sha, "-L", "40",
                                   "--json", "databaseId,status,conclusion,headSha,event,headBranch,createdAt"],
                                  zeigen=False, pruefen=False)
        if rc != 0:
            raise Stopp("CI-Läufe nicht abfragbar (gh angemeldet?)")
        try:
            runs = json.loads(out or "[]")
        except ValueError:
            raise Stopp("CI-Läufe: keine gültige Antwort von gh")
        aus = []
        for r in runs:
            if not str(r.get("headSha", "")).startswith(sha):
                continue
            art = self.art(r.get("databaseId"))
            aus.append({"id": r.get("databaseId"), "status": r.get("status"), "conclusion": r.get("conclusion"),
                        "createdAt": r.get("createdAt"), "zweig": r.get("headBranch"), "event": r.get("event"),
                        "art": art, "voll": None if art is None else art == "voll"})
        return aus

    def art(self, run_id):
        """kind of a run from the log of its job «Auswahl» (line «Art: **…**», ci_auswahl.py ARTEN); runs from before that line:
        «Themen: **alle**» = voll, «PROBE» / «gleicher Commit wie main» = never counts, else thema. None = not known yet"""
        if run_id in self._voll:
            return self._voll[run_id]
        rc, out = self.rel.befehl(["gh", "run", "view", str(run_id), "-R", REPO_GH, "--json", "jobs"], zeigen=False, pruefen=False)
        try:
            jobs = json.loads(out).get("jobs") or [] if rc == 0 else []
        except ValueError:
            jobs = []
        aw = [j for j in jobs if str(j.get("name", "")).startswith("Auswahl")]
        if not aw or aw[0].get("status") != "completed":
            return None
        rc, log = self.rel.befehl(["gh", "run", "view", "-R", REPO_GH, "--log", "--job", str(aw[0].get("databaseId"))],
                                  zeigen=False, pruefen=False)
        if rc != 0:
            return None
        v = art_aus_log(log)
        if v:
            self._voll[run_id] = v
        return v

    def volle_gruene(self, zweig):
        """commits of this branch with a green FULL run, newest first (for the short second check)"""
        rc, out = self.rel.befehl(["gh", "run", "list", "-R", REPO_GH, "--workflow", "ci.yml", "--branch", zweig, "--status", "success", "-L", "20",
                                   "--json", "databaseId,headSha,event,createdAt"], zeigen=False, pruefen=False)
        try:
            runs = json.loads(out or "[]") if rc == 0 else []
        except ValueError:
            runs = []
        runs = sorted((r for r in runs if r.get("event") in ("push", "workflow_dispatch")), key=lambda r: str(r.get("createdAt")), reverse=True)
        return [r["headSha"] for r in runs if self.art(r["databaseId"]) == "voll"]

    def warten(self, sha):
        return self.rel.befehl(["bash", os.path.join(self.rel.wz, "ci_status.sh"), sha, "--warten", "--fehler", "--sha", sha],
                               pruefen=False)[0]

    def voll_starten(self, zweig, sha):
        return self.rel.befehl(["bash", os.path.join(self.rel.wz, "ci_status.sh"), zweig, "--start", "--voll", "--fehler",
                                "--sha", sha], pruefen=False)[0]

    def thema_starten(self, zweig, sha):
        """a run «nach den Regeln» (by theme) by hand - for Sim / Gehäuse / tools / texts"""
        return self.rel.befehl(["bash", os.path.join(self.rel.wz, "ci_status.sh"), zweig, "--start", "--fehler", "--sha", sha],
                               pruefen=False)[0]

    def sim_pakete(self, ver):
        """workflow «Sim-Pakete» (sim_pi.yml) on main, ver=X.Y.Z, probe off -> exit code of the run"""
        ab = (datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(seconds=60)).strftime("%Y-%m-%dT%H:%M:%SZ")
        self.rel.befehl(["gh", "workflow", "run", "sim_pi.yml", "-R", REPO_GH, "--ref", "main", "-f", "ver=" + ver, "-f", "probe=false"])
        run_id = None
        for _ in range(36):
            rc, out = self.rel.befehl(["gh", "run", "list", "-R", REPO_GH, "--workflow", "sim_pi.yml", "-L", "10", "--json",
                                       "databaseId,createdAt,event"], zeigen=False, pruefen=False)
            try:
                runs = [r for r in json.loads(out or "[]") if r.get("event") == "workflow_dispatch" and str(r.get("createdAt")) >= ab]
            except ValueError:
                runs = []
            if runs:
                run_id = sorted(runs, key=lambda r: r["createdAt"])[-1]["databaseId"]
                break
            time.sleep(5)
        if not run_id:
            raise Stopp("Lauf «Sim-Pakete» nicht gefunden")
        return self.rel.befehl(["gh", "run", "watch", str(run_id), "-R", REPO_GH, "-i", "30", "--exit-status"], pruefen=False)[0]


# ---- the release ---------------------------------------------------------------------------------------------------------
class Release:
    def __init__(self, a, root=ROOT, wz=HIER, ci=None, ausgabe=None):
        self.a, self.root, self.wz = a, root, wz
        self.probe = bool(a.probe)
        self.vor_push = bool(getattr(a, "vor_push", False))      # only together with --probe (checked in s_eingaben)
        self.ci = ci or GitHubCI(self)
        self.out = ausgabe or sys.stdout
        self.geheim = []                       # texts never shown (key path in every spelling, key content)
        self.sha = None
        self.spuren, self.vorstufe = [], False
        self.inhalt, self.main_stand, self.geh_pub = None, None, ""
        self.inhalt_ci_gruen = None            # the content commit whose needed CI (step 7) was seen green - the only key to a push
        self.ci_noetig = "voll"                # «voll» (MoveEye) or «thema» (only Sim / Gehäuse / tools / texts) - set by step 7
        self.signier_sha = None
        self.gepusht = False
        self.rot, self.offen = [], []
        self.log = None
        gd = self.git_lesen("rev-parse", "--git-common-dir", ok=True).strip()
        if gd:
            self.log = os.path.join(gd if os.path.isabs(gd) else os.path.join(root, gd), "moveeye_release.log")

    # -- output (always through _zeile: blacked out, also into the log)
    def schwaerzen(self, text):
        for g in self.geheim:
            if g:
                text = text.replace(g, "<Schlüsseldatei>")
        return text

    def zeile(self, text=""):
        text = self.schwaerzen(str(text))
        print(text, file=self.out, flush=True)
        if self.log and not self.probe:
            try:
                with open(self.log, "a", encoding="utf-8") as f:
                    f.write(text + "\n")
            except OSError:
                pass

    # -- commands: a list (never a shell), one at a time; pruefen=True -> Stopp on exit != 0
    def befehl(self, cmd, pruefen=True, zeigen=True, env=None, cwd=None):
        if zeigen:
            self.zeile("  $ " + " ".join(cmd))
        try:
            p = subprocess.Popen(cmd, cwd=cwd or self.root, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True,
                                 errors="replace", env=dict(os.environ, **(env or {})))
        except OSError as e:
            if pruefen:
                raise Stopp("%s: %s" % (os.path.basename(cmd[0]), e))
            return 127, ""
        teile = []
        for z in p.stdout:
            teile.append(z)
            if zeigen:
                self.zeile("    " + z.rstrip("\n"))
        rc = p.wait()
        if pruefen and rc != 0:
            raise Stopp("%s endete mit Exit %d" % (" ".join(self.schwaerzen(x) for x in cmd[:3]), rc))
        return rc, "".join(teile)

    def werkzeug(self, name, *args, pruefen=True):
        return self.befehl([sys.executable, os.path.join(self.wz, name)] + list(args), pruefen=pruefen)

    def git_lesen(self, *a, ok=False):
        r = subprocess.run(["git", "-C", self.root] + list(a), capture_output=True, text=True, errors="replace")
        if r.returncode != 0 and not ok:
            raise Stopp("git %s: %s" % (" ".join(a[:3]), (r.stderr or r.stdout).strip()[-300:]))
        return r.stdout if r.returncode == 0 else ""

    def schreibend(self, was):
        """True = do it; in --probe only say what would happen"""
        if self.probe:
            self.zeile("  ○ Probe – würde: " + was)
            self.offen.append(was)
            return False
        return True

    def stand(self, ref):
        namen = [n for n in self.git_lesen("ls-tree", "--name-only", ref).splitlines()]
        d = {"_namen": namen}
        for p in ("quelle/010_grundlagen.py", "versions.json", "simulator3d/scripts/main.gd", "hardware/gehaeuse/bau.json", "vorstufe.json"):
            d[p] = self.git_lesen("show", "%s:%s" % (ref, p), ok=True) or None
        return stand_aus(d)

    def geh_veroeffentlicht(self):
        out = self.git_lesen("ls-remote", "--tags", "origin", "refs/tags/geh-*", ok=True)
        tags = [m.group(1) for m in (re.search(r"refs/tags/geh-(\d+(?:\.\d+)*)$", z) for z in out.splitlines()) if m]
        return max(tags, key=vkey) if tags else ""

    # ---- steps
    def s_eingaben(self):
        a = self.a
        if self.vor_push and not self.probe:
            raise EingabeFehler("--vor-push gibt es nur zusammen mit --probe")
        if not a.zweig or not re.fullmatch(r"[A-Za-z0-9._/-]+", a.zweig) or ".." in a.zweig or a.zweig in ("main", "integration"):
            raise EingabeFehler("--zweig fehlt oder ist nicht erlaubt (ein Arbeitszweig, nicht main / integration)")
        if not a.commit or not re.fullmatch(r"[0-9a-f]{7,40}", a.commit):
            raise EingabeFehler("--commit fehlt oder ist kein Commit (7-40 Hex-Zeichen, der GEMELDETE Commit)")
        self.zeile("  Zweig %s · gemeldeter Commit %s%s" % (a.zweig, a.commit, " · PROBE (schreibt nichts)" if self.probe else ""))

    def s_arbeitsstand(self):
        self.befehl(["git", "fetch", "-q", "origin", "+refs/heads/main:refs/remotes/origin/main"])
        ast = self.git_lesen("rev-parse", "--abbrev-ref", "HEAD").strip()
        fehler = []
        if self.vor_push:
            if self.git_lesen("rev-parse", "HEAD").strip() != self.git_lesen("rev-parse", self.a.commit + "^{commit}").strip():
                fehler.append("ausgecheckt ist nicht der Commit %s" % self.a.commit)
        elif ast != "main":
            fehler.append("ausgecheckt ist «%s», nicht main" % ast)
        if self.git_lesen("status", "--porcelain", "--untracked-files=no").strip():
            fehler.append("Arbeitsstand nicht sauber (nicht committete Änderungen)")
        if not self.vor_push and ast == "main" and self.git_lesen("rev-parse", "HEAD").strip() != self.git_lesen("rev-parse", "origin/main").strip():
            fehler.append("lokales main ≠ origin/main (zuerst angleichen: git merge --ff-only origin/main)")
        if fehler:
            raise Stopp("; ".join(fehler))
        if self.vor_push:
            self.zeile("  ✓ %s ausgecheckt und sauber (vor dem Push)" % self.a.commit[:10])
            return
        self.zeile("  ✓ main sauber und gleich origin/main (%s)" % self.git_lesen("rev-parse", "--short", "origin/main").strip())

    def commit_vor_push(self):
        """--probe --vor-push: the commit is still local; it must go on top of the branch on origin (if that exists already)"""
        sha = self.git_lesen("rev-parse", self.a.commit + "^{commit}").strip()
        z = self.a.zweig
        if self.git_lesen("ls-remote", "origin", "refs/heads/" + z).strip():
            self.befehl(["git", "fetch", "-q", "origin", "+refs/heads/%s:refs/remotes/origin/%s" % (z, z)])
            if subprocess.run(["git", "-C", self.root, "merge-base", "--is-ancestor", "origin/" + z, sha]).returncode != 0:
                raise Stopp("Zweig %s auf origin hat Commits, die in %s fehlen – zuerst einmischen" % (z, sha[:10]))
        self.sha = self.kopf = sha
        self.zeile("  ✓ %s passt auf %s (noch nicht gepusht)" % (sha[:10], z))

    def s_commit_auf_origin(self):
        if self.vor_push:
            return self.commit_vor_push()
        if self.befehl(["git", "fetch", "-q", "origin", "+refs/heads/%s:refs/remotes/origin/%s" % (self.a.zweig, self.a.zweig)],
                       pruefen=False)[0] != 0:
            raise Stopp("Zweig %s nicht auf origin" % self.a.zweig)
        sha = self.git_lesen("rev-parse", "-q", "--verify", self.a.commit + "^{commit}", ok=True).strip()
        if not sha:
            raise Stopp("Commit %s nicht gefunden (gepusht?)" % self.a.commit)
        kopf = self.git_lesen("rev-parse", "origin/" + self.a.zweig, ok=True).strip()
        if not kopf:
            raise Stopp("Zweig %s nicht auf origin" % self.a.zweig)
        if subprocess.run(["git", "-C", self.root, "merge-base", "--is-ancestor", sha, kopf]).returncode != 0:
            raise Stopp("Commit %s gehört nicht zum Zweig %s auf origin (Kopf %s)" % (sha[:10], self.a.zweig, kopf[:10]))
        self.sha, self.kopf = sha, kopf
        if kopf != sha:
            n = len(self.git_lesen("rev-list", "%s..%s" % (sha, kopf)).split())
            self.zeile("  ! Zweig %s ist %d Commit(s) weiter als gemeldet – veröffentlicht wird NUR %s" % (self.a.zweig, n, sha[:10]))
        eltern = self.git_lesen("rev-list", "--parents", "-n", "1", sha).split()[1:]
        if len(eltern) > 1:
            self.zeile("  ! zusammengeführter Stand (Merge) – er braucht sein EIGENES volles CI, die Läufe seiner Teile zählen nicht")
        self.zeile("  ✓ %s auf origin/%s" % (sha[:10], self.a.zweig))

    def s_geheimnis(self):
        self.vorher(self.sha, "Commit unbekannt")
        self.werkzeug("geheimnis_scan.py", "--commit", self.sha)

    def s_landkarte(self):
        """11.12.2026 (Besitzer): eine veraltete Landkarte gleich hier melden, nicht erst beim Signieren (Schritt «nur
        Signier-Dateien geändert»). Prüft in einer eigenen Kopie des Commits (git worktree, danach weg) - liest nur."""
        self.vorher(self.sha, "Commit unbekannt")
        import tempfile
        tmp = tempfile.mkdtemp(prefix="rel_landkarte_")
        wt = os.path.join(tmp, "w")
        try:
            self.befehl(["git", "worktree", "add", "-q", "--detach", wt, self.sha], zeigen=False)
            if not os.path.isfile(os.path.join(wt, "werkzeuge", "landkarte.py")):
                self.zeile("  (keine werkzeuge/landkarte.py in diesem Commit – nichts zu prüfen)")
                return
            rc, out = self.befehl([sys.executable, os.path.join(wt, "werkzeuge", "landkarte.py")], pruefen=False, zeigen=False, cwd=wt)
            if rc != 0:
                raise Stopp("landkarte.py im Commit: Exit %d – %s" % (rc, (out.strip().splitlines() or ["-"])[-1][:120]))
            rc2, diff = self.befehl(["git", "status", "--porcelain", "--", "LANDKARTE.md", "quelle/THEMEN.md"], pruefen=False, zeigen=False, cwd=wt)
            if diff.strip():
                raise Stopp("LANDKARTE.md / quelle/THEMEN.md im Commit veraltet (z. B. neuer Test) – im Zweig «python3 werkzeuge/landkarte.py», "
                            "committen, pushen, CI abwarten")
            self.zeile("  ✓ Landkarte und Themen passen zum Commit")
        finally:
            self.befehl(["git", "worktree", "remove", "--force", wt], pruefen=False, zeigen=False)
            shutil.rmtree(tmp, ignore_errors=True)

    def s_spuren(self):
        self.vorher(self.sha, "Commit unbekannt")
        self.inhalt, self.main_stand, self.geh_pub = self.stand(self.sha), self.stand("origin/main"), self.geh_veroeffentlicht()
        i = self.inhalt
        self.zeile("  Inhalt: MoveEye %s · Sim %s · Gehäuse %s" % (i["app"] or "?", i["sim"] or "?", i["geh"] or "?"))
        self.zeile("  veröffentlicht: MoveEye %s · Sim %s · Gehäuse %s" % (
            (self.main_stand["signiert"] or ["?"])[-1], self.main_stand["sim_signiert"] or "?", self.geh_pub or "?"))
        self.spuren, self.vorstufe, probleme = spuren_pruefen(i, self.main_stand, self.geh_pub, self.a.spur, self.a.mehrere_spuren)
        self.zeile("  Spur: %s%s" % (" + ".join(SPUR_NAME[s] for s in self.spuren) or SPUR_NAME["keine"],
                                    " (MoveEye Stufe 1: vorstufe.json – ohne Signieren)" if self.vorstufe else ""))
        if probleme:
            raise Stopp("; ".join(probleme))

    def braucht_schluessel(self):
        return "sim" in self.spuren or ("mw" in self.spuren and not self.vorstufe)

    def s_schluessel(self):
        if not self.braucht_schluessel():
            self.zeile("  (kein Signieren in dieser Spur)")
            return
        p = self.a.schluessel
        if not p and self.vor_push:
            raise Offen("Schlüsseldatei erst beim Veröffentlichen")
        if not p:
            raise Stopp("--schluessel fehlt (nur der Besitzer hat die Schlüsseldatei)")
        self.geheim += [p, os.path.expanduser(p), os.path.abspath(os.path.expanduser(p)), os.path.realpath(os.path.expanduser(p))]
        echt = os.path.realpath(os.path.expanduser(p))
        if not os.path.isfile(echt):
            raise Stopp("Schlüsseldatei nicht gefunden")
        if echt == os.path.realpath(self.root) or echt.startswith(os.path.realpath(self.root) + os.sep):
            raise Stopp("Schlüsseldatei liegt im Repository – nie dort ablegen (ausserhalb, z. B. im Benutzerordner)")
        try:
            with open(echt, encoding="utf-8", errors="replace") as f:
                inhalt = f.read().strip()
        except OSError:
            raise Stopp("Schlüsseldatei nicht lesbar")
        if inhalt:
            self.geheim.append(inhalt)
        if not SCHLUESSEL.match(inhalt):
            raise Stopp("Schlüsseldatei hat nicht das erwartete Format (64 Hex-Zeichen) – Inhalt wird nicht gezeigt")
        self.geheim.sort(key=len, reverse=True)
        self.schluessel = echt
        self.zeile("  ✓ Schlüsseldatei vorhanden, ausserhalb des Repositorys, Format ok (Pfad und Inhalt werden nie gezeigt)")

    def noetig(self):
        """«thema» only when it is sure that MoveEye is not part of it (Besitzer 13.12.2026: before a MoveEye release the full test
        stays a must): Spuren known, without «mw»; or --spur keine and no new number. Anything unclear = «voll»."""
        if self.inhalt is None:
            return "voll"
        if self.spuren and "mw" not in self.spuren:
            return "thema"
        if not self.spuren and self.a.spur == "keine":
            return "thema"
        return "voll"

    def kurz_gilt(self):
        """MoveEye, second big check (Besitzer 23.12.2026): a green run of kind «kurz» is enough when the newest green FULL run of this
        branch belongs to a commit inside this one and since then only the published simulator changed. Checked here again with git -
        not believed because the run says «kurz». The switch is ci_kurz.AN."""
        if not ci_kurz.AN:
            return False
        for g in self.ci.volle_gruene(self.a.zweig):
            if g == self.sha:
                continue
            geht, grund = ci_kurz.pruefen_git(g, self.sha, root=self.root)
            self.zeile("  zweite Prüfung kurz: %s – %s (grosse Prüfung grün: %s)" % ("ja" if geht else "nein", grund, g[:10]))
            return geht
        self.zeile("  zweite Prüfung kurz: nein – kein grünes volles CI eines früheren Commits von %s" % self.a.zweig)
        return False

    def s_ci(self):
        self.vorher(self.sha, "Commit unbekannt")
        noetig = self.ci_noetig = self.noetig()
        name = "volles CI" if noetig == "voll" else "CI nach Thema"
        self.zeile("  nötig: %s (%s)" % (name, "MoveEye: voller Test ist Pflicht" if noetig == "voll" else
                                          "nur %s: die betroffenen Gruppen + Grundprüfungen genügen, ein voller Lauf zählt auch"
                                          % (" + ".join(SPUR_NAME[x] for x in self.spuren) or "Dateien ohne neue Nummer (Werkzeuge / Texte)")))
        gestartet, gewartet, kurz = False, 0, None
        for _ in range(6):
            laeufe = self.ci.laeufe(self.sha)
            if kurz is None and noetig == "voll" and any(lauf_art(r) == "kurz" for r in laeufe):
                kurz = self.kurz_gilt()
            zustand, run = ci_bewerten(laeufe, noetig, bool(kurz))
            if zustand == "gruen":
                self.inhalt_ci_gruen = self.sha
                self.zeile("  ✓ %s grün: Lauf #%s (%s, Art %s) zu %s" % (name, run.get("id"), run.get("zweig") or "?",
                                                                      lauf_art(run) or "?", self.sha[:10]))
                return
            if zustand == "rot":
                raise Stopp("%s von %s ist ROT (Lauf #%s, %s) – nicht veröffentlichen"
                            % (name, self.sha[:10], run.get("id"), run.get("conclusion")))
            if zustand == "laeuft":
                if self.probe:
                    raise Offen("Lauf #%s läuft noch – im echten Lauf: warten" % run.get("id"))
                if gewartet >= 2:
                    break
                gewartet += 1
                self.zeile("  … Lauf #%s läuft – warten" % run.get("id"))
                self.ci.warten(self.sha)
                continue
            # fehlt: no counting run of exactly this commit
            if gestartet:
                break
            if self.kopf != self.sha:
                raise Stopp("kein %s-Lauf zu %s, und der Zweig steht auf origin weiter (%s): ein neuer Lauf prüft den "
                            "Zweigkopf, nicht diesen Commit. Den gemeldeten Commit als Kopf pushen oder den Kopf melden."
                            % ("voller" if noetig == "voll" else "passender", self.sha[:10], self.kopf[:10]))
            befehl = "werkzeuge/ci_status.sh %s --start%s" % (self.a.zweig, " --voll" if noetig == "voll" else "")
            if not self.schreibend("%s starten: %s (und warten)" % ("Voll-Lauf" if noetig == "voll" else "Lauf nach Thema", befehl)):
                raise Offen("kein %s zu %s – im echten Lauf: starten und warten" % (name, self.sha[:10]))
            gestartet = True
            if noetig == "voll":
                self.ci.voll_starten(self.a.zweig, self.sha)
            else:
                self.ci.thema_starten(self.a.zweig, self.sha)
        raise Stopp("kein grünes %s zu %s – nicht veröffentlichen" % (name, self.sha[:10]))

    def s_nach_main(self):
        self.vorher(self.sha, "Commit unbekannt")
        om = self.git_lesen("rev-parse", "origin/main").strip()
        if om == self.sha:
            self.zeile("  ✓ main steht schon auf %s (Wiederaufnahme)" % self.sha[:10])
            return
        if subprocess.run(["git", "-C", self.root, "merge-base", "--is-ancestor", om, self.sha]).returncode != 0:
            raise Stopp("kein fast-forward: origin/main (%s) ist nicht im Commit %s enthalten. Ein Merge wäre ein neuer, ungeprüfter "
                        "Stand. Zuerst im Zweig: git merge origin/main, pushen, CI (MoveEye: voll) – dann mit dem neuen Commit nochmals"
                        % (om[:10], self.sha[:10]))
        if self.schreibend("git merge --ff-only %s (main → genau dieser Commit)" % self.sha[:10]):
            self.befehl(["git", "merge", "--ff-only", self.sha])
            if self.git_lesen("rev-parse", "HEAD").strip() != self.sha:
                raise Stopp("main steht nach dem Merge nicht auf %s" % self.sha[:10])

    def s_sim_pakete(self):
        ver = self.inhalt["sim"]
        if not self.a.notiz and self.vor_push:
            raise Offen("--notiz erst beim Veröffentlichen")
        if not self.a.notiz:
            raise Stopp("Sim: --notiz \"Was neu ist\" fehlt (für versionen.py --anhang-json)")
        self.release_pruefen()
        if self.git_lesen("rev-parse", "origin/main").strip() != self.sha:
            self.push("Inhalt von Sim %s (die Sim-Pakete baut der Workflow von main)" % ver)
        if self.a.ohne_sim_pakete:
            self.zeile("  (--ohne-sim-pakete: Release sim-%s gibt es schon)" % ver)
        elif self.schreibend("Workflow «Sim-Pakete» ver=%s probe=false starten und warten" % ver):
            if self.ci.sim_pakete(ver) != 0:
                raise Stopp("Workflow «Sim-Pakete» für %s ist rot" % ver)
        if self.schreibend("sim_anhang.py holen %s · pi_asset.py holen %s · versionen.py --anhang-json %s …" % (ver, ver, ver)):
            self.werkzeug("sim_anhang.py", "holen", ver)
            self.werkzeug("pi_asset.py", "holen", ver)
            self.werkzeug("versionen.py", "--anhang-json", ver, self.a.notiz)

    def s_gehaeuse(self):
        self.werkzeug("bau_pruefen.py")

    def s_signieren(self):
        if self.vorstufe and "sim" not in self.spuren:
            self.zeile("  (MoveEye Stufe 1 – nicht signieren)")
            return
        art = "--signieren" if "mw" in self.spuren else "--nur-signieren"
        if not self.schreibend("bauen.py %s <Schlüsseldatei> (versions.json schreiben + signieren, Selbsttest MIT Signaturen)" % art):
            return
        self.befehl([sys.executable, os.path.join(self.wz, "bauen.py"), art, self.schluessel])
        erlaubt = set().union(*(SIGNIER_DATEIEN[s] for s in self.spuren if s in SIGNIER_DATEIEN))
        geaendert = sorted(set(self.git_lesen("diff", "--name-only", "HEAD").split()) |
                           set(self.git_lesen("ls-files", "--others", "--exclude-standard").split()))
        fremd = [d for d in geaendert if d not in erlaubt]
        if fremd:
            raise Stopp("Signieren hat mehr als %s geändert: %s – das wäre ein anderer Inhalt als der geprüfte. Zurück: git checkout -- . "
                        "(und git reset --hard origin/main, falls schon zusammengeführt)" % (" / ".join(sorted(erlaubt)), ", ".join(fremd)))
        if "versions.json" not in geaendert:
            raise Stopp("versions.json unverändert – nichts signiert?")
        neu = stand_aus({"versions.json": open(os.path.join(self.root, "versions.json"), encoding="utf-8").read()})
        if "mw" in self.spuren and self.inhalt["app"] not in neu["signiert"]:
            raise Stopp("MoveEye %s fehlt nach dem Signieren in versions.json" % self.inhalt["app"])
        if "sim" in self.spuren and neu["sim_signiert"] != self.inhalt["sim"]:
            raise Stopp("Sim %s steht nach dem Signieren nicht in versions.json (dort: %s)" % (self.inhalt["sim"], neu["sim_signiert"] or "-"))
        titel = " + ".join("%s %s" % (SPUR_NAME[s], self.inhalt["app"] if s == "mw" else self.inhalt["sim"]) for s in self.spuren if s in SIGNIER_DATEIEN)
        self.befehl(["git", "add", "--"] + geaendert)
        self.befehl(["git", "commit", "-q", "-m", "%s signiert (release.py, Inhalt %s)" % (titel, self.sha[:10])])
        self.signier_sha = self.git_lesen("rev-parse", "HEAD").strip()

    def release_pruefen(self):
        if self.probe:
            self.zeile("  ○ Probe: release_pruefen.py --ohne-ci prüft den ausgecheckten Stand – läuft im echten Lauf nach dem Merge")
            self.offen.append("release_pruefen.py --ohne-ci")
            return
        self.werkzeug("release_pruefen.py", "--ohne-ci")

    def s_release_pruefen(self):
        self.release_pruefen()

    def push(self, was):
        """the only push. Refuses unless the needed CI of the content commit was seen green (MoveEye: FULL), and unless HEAD is the
        content commit itself or a signing commit right on top of it (changes only the signing files)"""
        if not self.sha or self.inhalt_ci_gruen != self.sha:
            if self.probe:
                raise Offen("Push erst, wenn das nötige CI des Inhalts-Commits grün gesehen ist (%s)" % was)
            raise Stopp("Push verweigert: das nötige CI des Inhalts-Commits (MoveEye: voll) wurde nicht grün gesehen")
        if self.ci_noetig != "voll" and "mw" in self.spuren:
            raise Stopp("Push verweigert: MoveEye braucht das VOLLE CI, gesehen wurde nur ein Lauf nach Thema")
        kopf = self.git_lesen("rev-parse", "HEAD").strip()
        if self.probe:
            kopf = self.sha                                 # (--probe merged nothing: HEAD is still the old main)
        if kopf != self.sha:
            eltern = self.git_lesen("rev-list", "--parents", "-n", "1", kopf).split()[1:]
            erlaubt = set().union(*SIGNIER_DATEIEN.values())
            namen = set(self.git_lesen("diff", "--name-only", self.sha, kopf).split())
            if eltern != [self.sha] or not namen or not namen <= erlaubt:
                raise Stopp("Push verweigert: HEAD %s ist weder der Inhalts-Commit noch ein reiner Signier-Commit darauf" % kopf[:10])
        if not self.schreibend("git push origin main (%s)" % was):
            return
        self.befehl(["git", "-c", "push.negotiate=true", "push", "origin", "HEAD:refs/heads/main"])
        self.gepusht = True
        self.zeile("  ✓ gepusht: %s (%s)" % (kopf[:10], was))

    def s_push(self):
        kopf = self.signier_sha or self.sha
        self.push("Signier-Commit" if self.signier_sha else "Inhalt %s" % (kopf or "?")[:10])

    def s_beobachten(self):
        kopf = self.signier_sha or self.sha
        if self.probe or not self.gepusht:
            self.zeile("  ○ danach: werkzeuge/ci_status.sh <commit auf main> --warten --fehler")
            return
        if self.a.nicht_beobachten:
            self.zeile("  (--nicht-beobachten) selbst nachsehen: werkzeuge/ci_status.sh %s --warten --fehler" % kopf[:10])
            return
        rc = self.ci.warten(kopf)
        if rc != 0:
            self.ci_main_rot = rc
            for z in ("!" * 100,
                      "!!  ROT: CI von %s auf main ist %s – die Version ist schon veröffentlicht."
                      % (kopf[:10], "ROT" if rc == 1 else "NICHT GRÜN (kein Lauf / hängt, Exit %d)" % rc),
                      "!!  Sofort ansehen: werkzeuge/ci_status.sh %s --warten --fehler – Fehler beheben und neue Version." % kopf[:10],
                      "!" * 100):
                self.zeile(z)
        else:
            self.zeile("  ✓ CI auf main grün (%s)" % kopf[:10])
        if "geh" in self.spuren:
            self.zeile("  Gehäuse: der Workflow «Bausatz» legt den Release geh-%s an – nachsehen: gh run list -R %s --workflow bausatz.yml -L 3"
                       % (self.inhalt["geh"], REPO_GH))

    def vorher(self, wert, grund):
        if not wert:
            raise Offen("nicht prüfbar: " + grund)

    def zuletzt(self):
        self.git_lesen("fetch", "-q", "origin", "+refs/heads/main:refs/remotes/origin/main", ok=True)
        m = self.stand("origin/main")
        geh = self.geh_veroeffentlicht() or "?"
        if self.gepusht and "geh" in self.spuren and self.inhalt and vkey(self.inhalt["geh"]) > vkey(geh):
            geh = "%s (Release geh-%s folgt durch «Bausatz»)" % (self.inhalt["geh"], self.inhalt["geh"])
        return "Zuletzt veröffentlicht: MoveEye %s · Sim %s · Gehäuse %s" % ((m["signiert"] or ["?"])[-1], m["sim_signiert"] or "?", geh)

    # ---- run
    def schritte_vorne(self):
        return [("Eingaben (Zweig, gemeldeter Commit)", self.s_eingaben),
                ("Arbeitsstand: main ausgecheckt, sauber, = origin/main", self.s_arbeitsstand),
                ("Commit auf origin", self.s_commit_auf_origin),
                ("Geheimnis-Scan genau dieses Commits", self.s_geheimnis),
                ("LANDKARTE.md / quelle/THEMEN.md im Commit aktuell", self.s_landkarte),
                ("Spuren + nur eine Version unterwegs", self.s_spuren),
                ("Schlüsseldatei", self.s_schluessel),
                ("CI genau dieses Commits grün (MoveEye: VOLL; nur Sim / Gehäuse / Werkzeuge / Texte: nach Thema)", self.s_ci),
                ("Nach main: nur fast-forward auf diesen Commit", self.s_nach_main)]

    def schritte_spur(self):
        s = []
        if "sim" in self.spuren:
            s.append(("Sim: Inhalt nach main, Sim-Pakete, Assets holen, anhang-json", self.s_sim_pakete))
        if "geh" in self.spuren:
            s.append(("Gehäuse: bau_pruefen.py", self.s_gehaeuse))
        if self.braucht_schluessel():
            s.append(("Signieren + Selbsttest mit Signaturen, nur Signier-Dateien geändert, Signier-Commit", self.s_signieren))
        s += [("release_pruefen.py --ohne-ci", self.s_release_pruefen),
              ("Push auf main (nur mit grünem nötigem CI des Inhalts)", self.s_push),
              ("CI des Commits auf main beobachten (Rot = laut)", self.s_beobachten)]
        return s

    def ausfuehren(self):
        self.ci_main_rot = 0
        schritte = self.schritte_vorne()
        i = 0
        while i < len(schritte):
            titel, fn = schritte[i]
            self.zeile("")
            self.zeile("[%d] %s" % (i + 1, titel))
            try:
                fn()
            except Offen as e:
                self.zeile("  ○ " + str(e))
                self.offen.append(str(e))
            except EingabeFehler as e:
                self.zeile("  ✗ Eingabe: %s" % e)
                self.zeile("Hilfe: python3 werkzeuge/release.py --help")
                return 2
            except Stopp as e:
                self.zeile("  ✗ ROT: %s" % e)
                self.rot.append("[%d] %s: %s" % (i + 1, titel, e))
                if not self.probe:
                    self.zeile("")
                    self.zeile("HALT – beim ersten Rot hört release.py auf (Schritt %d). %s" % (
                        i + 1, "Nichts gepusht." if not self.gepusht else "Gepusht war nur der Inhalt mit grünem nötigem CI."))
                    self.ende()
                    return 1
            if fn == self.s_nach_main:
                schritte += self.schritte_spur()
            i += 1
        self.ende()
        if self.probe:
            self.zeile("")
            self.aktuell_hinweis()
            self.zeile("PROBE: %d Schritt(e) rot, %d offen (würden im echten Lauf schreiben / warten). Nichts geschrieben." % (len(self.rot), len(self.offen)))
            for r in self.rot:
                self.zeile("  ✗ " + r)
            return 1 if self.rot else 0
        return 4 if self.ci_main_rot else 0

    def aktuell_hinweis(self):
        """--probe: only a hint when the list of features or the timeline lags behind (aktuell_pruefen.py, owner 30.12.2026) -
        never red, never stops"""
        try:
            import aktuell_pruefen
            for z in aktuell_pruefen.hinweis(lies=lambda p: self.git_lesen("show", "%s:%s" % (self.a.commit, p))):
                self.zeile(z)
        except Exception as e:
            self.zeile("Hinweis: Funktionsliste und Zeitstrahl nicht geprüft (%s)" % type(e).__name__)

    def ende(self):
        self.zeile("")
        try:
            self.zeile(self.zuletzt())
        except Stopp as e:
            self.zeile("Zuletzt veröffentlicht: unbekannt (%s)" % e)


class _Hilfe(argparse.RawDescriptionHelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        return super().add_usage(usage, actions, groups, prefix="Aufruf: ")


class _Parser(argparse.ArgumentParser):
    def error(self, message):
        self.print_usage(sys.stderr)
        sys.stderr.write("release.py: Eingabe falsch (%s) – Hilfe: python3 werkzeuge/release.py --hilfe\n" % message)
        sys.exit(2)


def argumente(argv):
    ap = _Parser(
        prog="release.py", formatter_class=_Hilfe, add_help=False,
        description="Veröffentlichen (MoveEye, Sim, Gehäuse) – der einzige Weg. Hält beim ersten roten Schritt an.",
        epilog=__doc__.split("\n\n", 1)[1])
    ap._optionals.title = "Schalter"
    ap.add_argument("-h", "--hilfe", "--help", action="help", help="diese Hilfe zeigen")
    ap.add_argument("--zweig", help="Arbeitszweig auf origin, z. B. real-xyz")
    ap.add_argument("--commit", help="der GEMELDETE Commit (nicht einfach der Zweigkopf)")
    ap.add_argument("--spur", choices=("auto", "mw", "sim", "geh", "keine"), default="auto",
                    help="auto (Standard) erkennt die Spur; sonst muss sie zur Erkennung passen")
    ap.add_argument("--schluessel", metavar="DATEI", help="Signierschlüssel (nur MoveEye / Sim); Pfad und Inhalt erscheinen nie")
    ap.add_argument("--notiz", help="Sim: Notiz für versionen.py --anhang-json")
    ap.add_argument("--probe", action="store_true", help="Trockenlauf: nichts schreiben, alle Schritte zeigen, was rot wäre")
    ap.add_argument("--vor-push", action="store_true", help="nur mit --probe: der Commit ist noch nicht auf origin (gross_start.py)")
    ap.add_argument("--mehrere-spuren", action="store_true", help="zwei Spuren bewusst in einem Lauf (nie MoveEye + Sim)")
    ap.add_argument("--nicht-beobachten", action="store_true", help="CI auf main nach dem Push nicht abwarten (nur anzeigen)")
    ap.add_argument("--ohne-sim-pakete", action="store_true", help="Sim: den Workflow «Sim-Pakete» nicht starten (Assets gibt es schon)")
    return ap.parse_args(argv)


def main(argv=None):
    a = argumente(sys.argv[1:] if argv is None else argv)
    rel = Release(a)
    rc = rel.ausfuehren()
    return rc


if __name__ == "__main__":
    sys.exit(main())
