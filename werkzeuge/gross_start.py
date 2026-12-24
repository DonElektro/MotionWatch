#!/usr/bin/env python3
"""Startschutz: die grosse Prüfung (volles CI) erst starten, wenn Vorlauf und Probe grün sind (Besitzer 24.12.2026, 22:35, Codewort:
«Es lässt den grossen Lauf erst starten, wenn Probe und betroffene Tests grün sind, und meldet ausgelassene Teile laut.»)

  python3 werkzeuge/gross_start.py --zweig real-xyz --nur-pruefen      # nur prüfen, nie pushen
  python3 werkzeuge/gross_start.py --zweig real-xyz [--commit SHA]     # prüfen, dann pushen (= der grosse Lauf startet)

Im Arbeitsordner des Zweigs aufrufen (der Commit ist ausgecheckt; ohne --commit = HEAD). Vorher: git push origin HEAD:vor-<name>
und den «Vorlauf» abwarten. «[voll]» darf schon in der Commit-Meldung stehen: der Vorlauf beachtet es nicht. Schritte – beim ERSTEN Rot Schluss,
gepusht wird dann nichts, es gibt keinen Schalter zum Übergehen:
  1. Eingaben, Arbeitsstand sauber, genau dieser Commit ausgecheckt, startet auf GitHub überhaupt etwas ([skip ci], schon gepusht)
  2. LANDKARTE.md / quelle/THEMEN.md aktuell
  3. grüner «Vorlauf» zu genau diesem Inhalt (gleicher Commit oder gleicher Git-Baum); der neueste zählt, rot ist rot.
     Zeigt die Zeilen «AUSGELASSEN: …» aus seinem Protokoll (ausgelassen.py)
  4. release.py --probe --vor-push für genau diesen Commit ohne Rot (ohne Schlüssel; der wird hier nie gebraucht)
  5. Push auf den Zweig (nie mit Gewalt), mit git ls-remote nachsehen, Nummer des gestarteten Laufs zeigen

--spur / --mehrere-spuren gehen unverändert an die Probe. Zählt nie als Prüfung für eine Veröffentlichung: das macht release.py selber.
Exit: 0 gut · 1 rot, nichts gepusht · 2 Eingaben falsch · 3 Push abgeschickt, aber nicht bestätigt oder kein Lauf gefunden.
Test: werkzeuge/gross_start_test.py."""
import argparse
import json
import os
import re
import subprocess
import sys
import time
import types

HIER = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HIER)
import release  # noqa: E402
from ausgelassen import KENNWORT  # noqa: E402
from release import REPO_GH, Stopp  # noqa: E402

KEIN_CI = re.compile(r"\[(skip ci|ci skip|no ci|skip actions|actions skip)\]|^skip-checks: *true", re.I | re.M)   # GitHub starts nothing


def vorlauf_waehlen(laeufe, sha, baum):
    """runs of the workflow «Vorlauf» -> the newest one of exactly this content (same commit or same tree), cancelled ones never count"""
    passt = [r for r in laeufe if (r.get("head_sha") == sha or (r.get("head_commit") or {}).get("tree_id") == baum)
             and r.get("conclusion") != "cancelled"]
    return max(passt, key=lambda r: str(r.get("created_at")), default=None)


def ausgelassene(log):
    """lines «AUSGELASSEN: …» of a log of GitHub (after the time stamp), each once"""
    return list(dict.fromkeys(m.group(1).strip() for m in re.finditer(r"Z (%s.*)" % re.escape(KENNWORT), log)))


class Start:
    def __init__(self, a, root=release.ROOT, wz=HIER, pause=5):
        self.a, self.root, self.wz, self.pause = a, root, wz, pause

    def ruf(self, *cmd):
        """a list, never a shell -> (exit code, stdout, stderr)"""
        try:
            r = subprocess.run(cmd, cwd=self.root, capture_output=True, text=True, errors="replace")
        except OSError as e:
            return 127, "", str(e)
        return r.returncode, r.stdout, r.stderr

    def git(self, *a):
        rc, out, err = self.ruf("git", *a)
        if rc != 0:
            raise Stopp("git %s: %s" % (a[0], err.strip()[-300:]))
        return out.strip()

    def auf_origin(self):
        out = self.git("ls-remote", "origin", "refs/heads/" + self.a.zweig)
        return out.split()[0] if out else ""

    def s_stand(self):
        self.sha = self.git("rev-parse", "--verify", (self.a.commit or "HEAD") + "^{commit}")
        self.baum = self.git("rev-parse", self.sha + "^{tree}")
        if self.git("status", "--porcelain", "--untracked-files=no"):
            raise Stopp("Arbeitsstand nicht sauber (nicht committete Änderungen)")
        if self.git("rev-parse", "HEAD") != self.sha:
            raise Stopp("ausgecheckt ist nicht %s – im Arbeitsordner dieses Zweigs aufrufen" % self.sha[:10])
        nachricht = self.git("log", "-1", "--format=%B", self.sha)
        if KEIN_CI.search(nachricht):
            raise Stopp("die Commit-Meldung enthält «[skip ci]» o. ä. – GitHub würde keinen Lauf starten")
        if self.auf_origin() == self.sha:
            raise Stopp("%s steht schon auf %s – ein Push startet keinen neuen Lauf (von Hand: werkzeuge/ci_status.sh %s --start --voll)"
                        % (self.sha[:10], self.a.zweig, self.a.zweig))
        print("  ✓ %s, sauber" % self.sha[:10])
        if "[voll]" not in nachricht.lower():
            print("  ! ohne «[voll]» in der Commit-Meldung läuft nach dem Push nur die Auswahl nach Thema, nicht die grosse Prüfung")

    def s_landkarte(self):
        rel = release.Release(types.SimpleNamespace(probe=True), root=self.root, wz=self.wz)
        rel.sha = self.sha
        rel.s_landkarte()

    def s_vorlauf(self):
        hilfe = "zuerst «git push origin HEAD:vor-<name>» und den Vorlauf abwarten"
        rc, out, err = self.ruf("gh", "api", "repos/%s/actions/workflows/vorlauf.yml/runs?per_page=100" % REPO_GH)
        try:
            laeufe = json.loads(out)["workflow_runs"] if rc == 0 else None
        except (ValueError, KeyError, TypeError):
            laeufe = None
        if laeufe is None:
            raise Stopp("Vorläufe nicht abfragbar (gh angemeldet?) %s" % err.strip()[-200:])
        r = vorlauf_waehlen(laeufe, self.sha, self.baum)
        if r is None:
            raise Stopp("kein Vorlauf zu genau diesem Inhalt – " + hilfe)
        name = "Vorlauf #%s (%s)" % (r.get("id"), r.get("head_branch"))
        if r.get("status") != "completed":
            raise Stopp("%s ist noch nicht fertig – abwarten" % name)
        if r.get("conclusion") != "success":
            raise Stopp("%s ist ROT (%s) – beheben, dann %s" % (name, r.get("conclusion"), hilfe))
        print("  ✓ %s grün, gleicher %s" % (name, "Commit" if r.get("head_sha") == self.sha else "Inhalt"))
        rc, log, _ = self.ruf("gh", "run", "view", str(r.get("id")), "-R", REPO_GH, "--log")
        if rc != 0 or not log:
            print("  ! Protokoll nicht lesbar – ob Teile ausgelassen wurden, ist UNBEKANNT")
        for z in ausgelassene(log):
            print("  !! " + z)

    def s_probe(self):
        cmd = [sys.executable, os.path.join(self.wz, "release.py"), "--zweig", self.a.zweig, "--commit", self.sha, "--probe", "--vor-push",
               "--spur", self.a.spur] + (["--mehrere-spuren"] if self.a.mehrere_spuren else [])
        rc, out, err = self.ruf(*cmd)
        if rc != 0:
            print("\n".join("    " + z for z in (out + err).splitlines()))
            raise Stopp("release.py --probe ist rot (Exit %d), siehe oben" % rc)
        print("  ✓ Probe ohne Rot")

    def pruefen(self):
        for nr, (titel, fn) in enumerate((("Arbeitsstand und Commit", self.s_stand), ("Landkarte / Themen aktuell", self.s_landkarte),
                                          ("Vorlauf (betroffene Tests) grün", self.s_vorlauf), ("release.py --probe", self.s_probe)), 1):
            print("[%d] %s" % (nr, titel), flush=True)
            fn()

    def push(self):
        print("[5] Push auf %s" % self.a.zweig, flush=True)
        rc, _, err = self.ruf("git", "push", "origin", "%s:refs/heads/%s" % (self.sha, self.a.zweig))
        if self.auf_origin() != self.sha:
            print("  ✗ ROT: %s steht nach dem Push nicht auf %s (Exit %d) %s" % (self.sha[:10], self.a.zweig, rc, err.strip()[-300:]))
            return 3
        print("  ✓ %s auf origin/%s (git ls-remote)" % (self.sha[:10], self.a.zweig), flush=True)
        for _ in range(24):
            rc, out, _ = self.ruf("gh", "run", "list", "-R", REPO_GH, "--workflow", "ci.yml", "--branch", self.a.zweig, "--commit", self.sha,
                                  "-L", "1", "--json", "databaseId")
            try:
                nummer = json.loads(out)[0]["databaseId"] if rc == 0 else None
            except (ValueError, LookupError, TypeError):
                nummer = None
            if nummer:
                print("GESTARTET: Lauf #%s – warten: werkzeuge/ci_status.sh %s --warten --fehler" % (nummer, self.sha[:10]))
                return 0
            time.sleep(self.pause)
        print("  ✗ ROT: gepusht, aber kein Lauf von «CI» gefunden – nachsehen: werkzeuge/ci_status.sh %s" % self.a.zweig)
        return 3

    def ausfuehren(self):
        try:
            self.pruefen()
        except Stopp as e:
            print("  ✗ ROT: %s\nHALT – nichts gepusht, der grosse Lauf startet nicht." % e)
            return 1
        if self.a.nur_pruefen:
            print("ALLES GRÜN – --nur-pruefen: nichts gepusht.")
            return 0
        return self.push()


def argumente(argv):
    ap = argparse.ArgumentParser(prog="gross_start.py", formatter_class=argparse.RawDescriptionHelpFormatter, description=__doc__)
    ap.add_argument("--zweig", required=True, help="Zielzweig, z. B. real-xyz")
    ap.add_argument("--commit", default="", help="genau dieser Commit (Standard: HEAD)")
    ap.add_argument("--nur-pruefen", action="store_true", help="alles prüfen, nie pushen")
    ap.add_argument("--spur", choices=("auto", "mw", "sim", "geh", "keine"), default="auto", help="wie release.py")
    ap.add_argument("--mehrere-spuren", action="store_true", help="wie release.py")
    a = ap.parse_args(argv)
    if not re.fullmatch(r"real-[A-Za-z0-9._-]+", a.zweig) or ".." in a.zweig:
        ap.error("--zweig muss real-… heissen")
    if a.commit and not re.fullmatch(r"[0-9a-f]{7,40}", a.commit):
        ap.error("--commit ist kein Commit (7-40 Hex-Zeichen)")
    return a


if __name__ == "__main__":
    sys.exit(Start(argumente(sys.argv[1:])).ausfuehren())
