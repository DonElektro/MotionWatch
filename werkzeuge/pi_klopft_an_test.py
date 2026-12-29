#!/usr/bin/env python3
"""Test für werkzeuge/pi_klopft_an.py («Der Pi klopft an», Aufträge 2026-12-29_pi-klopft-an und …-an-2).

Jede Meldung (wartend, Problem, Morgen-Sammlung, Probe): Titel «Es braucht dich!», Priorität 4, Click fest auf den
Kurzbefehl «Sprung» (auch wenn im gelesenen Text oder in den Einstellungen andere Adressen stehen).

Alles im Temp-Ordner: nachgestelltes Git-Lager (Zweig «briefkasten», file://), nachgestellter ntfy-Server auf 127.0.0.1,
Fantasie-Thema «test-abc», eigene Uhr (--jetzt), HOME / XDG im Temp-Ordner, nachgestelltes systemctl / loginctl.
Nie das echte Internet, nie die echten Einstellungen, nie der echte Timer.
"""
import fcntl
import http.server
import importlib.util
import json
import os
import shutil
import subprocess
import sys
import tempfile
import threading

HIER = os.path.dirname(os.path.abspath(__file__))
SKRIPT = os.path.join(HIER, "pi_klopft_an.py")
THEMA = "test-abc"
TITEL = "Es braucht dich!"
KLICK = "shortcuts://run-shortcut?name=Sprung"

FEHLER = []
AUSGABEN = []


def pruefe(ok, was):
    print(("  ok   " if ok else "  FEHLER ") + was)
    if not ok:
        FEHLER.append(was)


def form(m, was):
    """jede Meldung: Titel «Es braucht dich!», Priorität 4, Click = fester Wert, sonst nichts Klickbares, reiner Text"""
    k = m["kopf"]
    pruefe(k.get("title") == TITEL, "%s: Titel «%s» (%r)" % (was, TITEL, k.get("title")))
    pruefe(k.get("priority") == "4", "%s: hohe Wichtigkeit (Priorität 4)" % was)
    pruefe(k.get("click") == KLICK, "%s: Click = Kurzbefehl «Sprung» (%r)" % (was, k.get("click")))
    pruefe(not any(x in k for x in ("actions", "attach", "markdown", "x-markdown", "icon", "email")),
           "%s: keine Actions / Attach / Markdown" % was)
    pruefe(k.get("content-type", "").startswith("text/plain"), "%s: reiner Text" % was)


class Ntfy(http.server.BaseHTTPRequestHandler):
    POSTS = []
    KAPUTT = {"an": False}

    def do_POST(self):
        n = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(n).decode("utf-8")
        if Ntfy.KAPUTT["an"]:
            self.send_response(500)
            self.end_headers()
            return
        Ntfy.POSTS.append({"pfad": self.path, "kopf": {k.lower(): v for k, v in self.headers.items()}, "text": body})
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.end_headers()
        self.wfile.write(b'{"id":"x"}')

    def log_message(self, *a):
        pass


def main():
    tmp = tempfile.mkdtemp(prefix="klopf_")
    srv = http.server.ThreadingHTTPServer(("127.0.0.1", 0), Ntfy)
    port = srv.server_address[1]
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    adresse = "127.0.0.1:%d" % port
    try:
        lauf(tmp, port)
        # ---- Thema und Adresse nirgends -------------------------------------------------------------------------------
        alles = "\n".join(AUSGABEN)
        pruefe(THEMA not in alles and adresse not in alles and str(port) not in alles,
               "Thema und Adresse in keiner Ausgabe (%d Ausgaben)" % len(AUSGABEN))
        cache = os.path.join(tmp, "home", ".cache", "pi-klopft-an")
        treffer = []
        for wurzel, _d, dateien in os.walk(os.path.join(tmp, "home")):
            if os.path.join(".config", "motionwatch") in wurzel:
                continue                                    # die nachgestellten Einstellungen selbst
            for d in dateien:
                p = os.path.join(wurzel, d)
                try:
                    with open(p, "rb") as f:
                        b = f.read()
                except OSError:
                    continue
                if THEMA.encode() in b or adresse.encode() in b:
                    treffer.append(os.path.relpath(p, tmp))
        pruefe(os.path.isdir(cache) and not treffer, "Thema und Adresse in keiner Datei (Merkzettel, Units) %s" % treffer)
    finally:
        srv.shutdown()
        shutil.rmtree(tmp, ignore_errors=True)
    if FEHLER:
        print("\n%d Fehler:" % len(FEHLER))
        for f in FEHLER:
            print(" - " + f)
        return 1
    print("\nAlles gut.")
    return 0


def lauf(tmp, port):
    home = os.path.join(tmp, "home")
    os.makedirs(os.path.join(home, ".config", "motionwatch"))
    einst = os.path.join(home, ".config", "motionwatch", "motionwatch_settings.json")

    def einstellungen(**cfg):
        base = {"notify_url": "http://127.0.0.1:%d/%s" % (port, THEMA), "notify_type": "ntfy", "ntfy_topics_on": True,
                "ntfy_topic_claude": "", "web_password": "geheim"}
        base.update(cfg)
        with open(einst, "w") as f:
            json.dump({"cfg": base, "saved": "2026-12-29T12:00:00"}, f)
    einstellungen()

    binordner = os.path.join(tmp, "bin")
    os.makedirs(binordner)
    syslog = os.path.join(tmp, "systemctl.log")
    for name, extra in (("systemctl", 'case "$2" in is-active) echo active;; is-enabled) echo enabled;; esac\n'),
                        ("loginctl", "echo no\n")):
        p = os.path.join(binordner, name)
        with open(p, "w") as f:
            f.write('#!/bin/sh\necho "%s $*" >> "%s"\n%sexit 0\n' % (name, syslog, extra))
        os.chmod(p, 0o755)

    env = {k: v for k, v in os.environ.items() if k not in ("XDG_CONFIG_HOME", "XDG_CACHE_HOME", "XDG_DATA_HOME", "MOTIONWATCH_HOME")}
    env.update(HOME=home, PATH=binordner + os.pathsep + os.environ.get("PATH", ""), LC_ALL="C.UTF-8")
    for k in ("http_proxy", "https_proxy", "HTTP_PROXY", "HTTPS_PROXY", "all_proxy", "ALL_PROXY"):
        env.pop(k, None)
    env["NO_PROXY"] = env["no_proxy"] = "127.0.0.1,localhost"

    # ---- nachgestelltes Lager ---------------------------------------------------------------------------------------
    lager = os.path.join(tmp, "lager")
    genv = dict(env, GIT_AUTHOR_NAME="t", GIT_AUTHOR_EMAIL="t@example.invalid", GIT_COMMITTER_NAME="t",
                GIT_COMMITTER_EMAIL="t@example.invalid", GIT_CONFIG_NOSYSTEM="1")

    def git(*a):
        r = subprocess.run(["git", "-C", lager] + list(a), capture_output=True, env=genv)
        assert r.returncode == 0, r.stderr.decode()
    os.makedirs(lager)
    git("init", "-q", "-b", "briefkasten")

    def stand(**dateien):
        """dateien: kürzel=(wartet, problem) oder None = Datei weg"""
        for k, v in dateien.items():
            p = os.path.join(lager, k, "STATUS.md")
            if v is None:
                if os.path.exists(p):
                    os.remove(p)
                continue
            os.makedirs(os.path.dirname(p), exist_ok=True)
            with open(p, "w", encoding="utf-8") as f:
                f.write("# Stand %s\n\n- **Wartet auf Besitzer:** %s\n- **Problem:** %s\n- Zuletzt: heute\n" % (k, v[0], v[1]))
        git("add", "-A")
        git("commit", "-q", "--allow-empty", "-m", "stand")

    url = "file://" + lager

    def klopf(*a, jetzt="2026-12-29T12:00"):
        cmd = [sys.executable, SKRIPT] + list(a)
        if a and a[0] in ("--einmal", "--trocken"):
            cmd += ["--lager", url, "--jetzt", jetzt]
        r = subprocess.run(cmd, capture_output=True, env=env, timeout=120)
        out = r.stdout.decode("utf-8", "replace") + r.stderr.decode("utf-8", "replace")
        AUSGABEN.append(out)
        return r.returncode, out

    def neu():
        n = list(Ntfy.POSTS)
        Ntfy.POSTS.clear()
        return n

    # ---- Fälle --------------------------------------------------------------------------------------------------------
    print("Datei fehlt / nichts")
    stand(haupt=("nichts", "keines"))
    rc, out = klopf("--einmal")
    pruefe(rc == 0 and neu() == [], "sim und k8 fehlen, haupt «nichts» / «keines»: kein Fehler, keine Nachricht (%d)" % rc)

    print("Neu wartend")
    stand(haupt=("Bitte Plan B freigeben", "–"))
    rc, out = klopf("--einmal")
    p = neu()
    pruefe(rc == 0 and len(p) == 1, "neu wartend = eine Nachricht")
    if p:
        m = p[0]
        pruefe(m["pfad"] == "/" + THEMA + "-claude", "ins Thema «Claude» (Name aus notify_url + «-claude»)")
        pruefe(m["text"] == "🏭 Haupt-Chat · 👉 Bitte Plan B freigeben", "Text «<Logo> <Chat> · 👉 <Text>» (%r)" % m["text"])
        form(m, "Wartend")

    print("Gleicher Text")
    git("commit", "-q", "--allow-empty", "-m", "nochmal")
    rc, _ = klopf("--einmal")
    pruefe(rc == 0 and neu() == [], "gleicher Text = keine Nachricht (auch in einem neuen Prozess)")

    print("Wieder «nichts», danach wieder wartend")
    stand(haupt=("nichts", ""))
    rc, _ = klopf("--einmal")
    pruefe(rc == 0 and neu() == [], "«nichts» = keine Nachricht")
    with open(os.path.join(home, ".cache", "pi-klopft-an", "gemeldet.json")) as f:
        pruefe(json.load(f).get("chats", {}).get("haupt") is None, "Eintrag geleert")
    stand(haupt=("Bitte Plan B freigeben", ""))
    rc, _ = klopf("--einmal")
    pruefe(rc == 0 and len(neu()) == 1, "danach wieder wartend = wieder eine Nachricht")

    print("Trocken")
    stand(sim=("Bitte Szene ansehen", "nichts"))
    rc, out = klopf("--trocken")
    pruefe(rc == 0 and neu() == [] and "Würde senden" in out and "Bitte Szene ansehen" in out, "--trocken zeigt, sendet nichts")
    rc, _ = klopf("--einmal")
    pruefe(len(neu()) == 1, "--trocken hat sich nichts gemerkt: danach kommt die Nachricht")

    print("Nacht")
    stand(sim=("nichts", "CI rot seit 2 Stunden"), haupt=("Neue Frage zum Plan", "nichts"), k8=("Kapitel 8: Frage", "nichts"))
    rc, _ = klopf("--einmal", jetzt="2026-12-29T23:30")
    p = neu()
    pruefe(rc == 0 and len(p) == 1 and p[0]["text"] == "🎮 Simulator · 🔴 Problem: CI rot seit 2 Stunden",
           "Problem nachts sofort («<Logo> <Chat> · 🔴 Problem: <Text>»), Wartendes nicht")
    if p:
        form(p[0], "Problem")
    stand(k8=("nichts", "nichts"))
    rc, _ = klopf("--einmal", jetzt="2026-12-30T02:00")
    pruefe(rc == 0 and neu() == [], "nachts erledigt: nichts")
    rc, _ = klopf("--einmal", jetzt="2026-12-30T05:58")
    pruefe(neu() == [], "05:58 noch Nacht")
    rc, _ = klopf("--einmal", jetzt="2026-12-30T06:02")
    p = neu()
    pruefe(rc == 0 and len(p) == 1, "am Morgen eine gesammelte Nachricht (%d)" % len(p))
    if p:
        t = p[0]["text"]
        pruefe(t == "🏭 Haupt-Chat · 👉 Neue Frage zum Plan", "gesammelt: nur was noch gilt, Erledigtes nicht mehr (%r)" % t)
        form(p[0], "Morgen-Sammlung")
    rc, _ = klopf("--einmal", jetzt="2026-12-30T06:04")
    pruefe(neu() == [], "danach nichts doppelt")

    print("Mehrere am Morgen")
    stand(haupt=("Frage A", "nichts"), k8=("Frage B", "nichts"))
    klopf("--einmal", jetzt="2026-12-30T23:10")
    pruefe(neu() == [], "nachts zwei wartend: nichts")
    klopf("--einmal", jetzt="2026-12-31T06:01")
    p = neu()
    pruefe(len(p) == 1 and p[0]["text"].split("\n") == ["🏭 Haupt-Chat · 👉 Frage A", "🏔️ Kapitel 8 · 👉 Frage B"],
           "zwei Chats in EINER Morgen-Nachricht, eine Zeile je Chat")
    if p:
        form(p[0], "Morgen mit zwei Chats")

    print("Senden schlägt fehl")
    stand(haupt=("Frage C", "nichts"))
    Ntfy.KAPUTT["an"] = True
    rc, out = klopf("--einmal")
    pruefe(rc != 0 and neu() == [] and "fehlgeschlagen" in out, "Fehler gemeldet, ohne Adresse")
    Ntfy.KAPUTT["an"] = False
    rc, _ = klopf("--einmal")
    p = neu()
    pruefe(rc == 0 and len(p) == 1 and p[0]["text"] == "🏭 Haupt-Chat · 👉 Frage C", "nächster Durchgang sendet nochmals")
    rc, out = klopf("--stand")
    pruefe("ok (1 gesendet)" in out and "Timer: active" in out, "--stand: läuft, zuletzt ok")

    print("Server weg")
    einstellungen(notify_url="http://127.0.0.1:1/" + THEMA)
    stand(haupt=("Frage D", "nichts"))
    rc, out = klopf("--einmal")
    pruefe(rc != 0 and "keine Verbindung" in out and ":1/" not in out, "keine Verbindung: Fehler ohne Adresse")
    einstellungen()
    rc, _ = klopf("--einmal")
    pruefe(len(neu()) == 1, "danach nochmals versucht")

    print("Fremder Text")
    marke = os.path.join(tmp, "GETAN")
    boese = ("$(touch %s) `touch %s`; rm -rf ~ && reboot | https://evil.example/x?y=1 www.evil.example "
             "[klick](http://evil.example) \x1b[31m\x07‮​ " % (marke, marke)) + "A" * 300
    stand(k8=("nichts", boese))
    rc, _ = klopf("--einmal")
    p = neu()
    pruefe(len(p) == 1, "eine Nachricht")
    if p:
        t = p[0]["text"]
        vorn = "🏔️ Kapitel 8 · 🔴 Problem: "
        pruefe(t.startswith(vorn), "Zeile beginnt mit «🏔️ Kapitel 8 · 🔴 Problem: »")
        pruefe(len(t) - len(vorn) <= 120, "gelesener Text auf 120 Zeichen gekürzt (%d)" % (len(t) - len(vorn)))
        pruefe(not any(ord(c) < 32 or c in "\x7f‮​" for c in t), "keine Steuerzeichen")
        pruefe("://" not in t and "www." not in t.lower(), "kein anklickbarer Link")
        form(p[0], "Fremder Text mit Adressen")
        pruefe(p[0]["kopf"].get("click") == KLICK and "evil" not in p[0]["kopf"].get("click", ""),
               "Click bleibt der feste Wert, auch wenn im Text eine andere Adresse steht")
    pruefe(not os.path.exists(marke), "nichts ausgeführt")

    print("Problem und Wartend gleichzeitig am Tag")
    stand(k8=("nichts", "nichts"), sim=("Frage E", "Build kaputt"))
    klopf("--einmal")
    p = neu()
    pruefe(len(p) == 2, "je Chat und Zeile eine Nachricht (%d)" % len(p))

    print("Kein Thema eingerichtet")
    einstellungen(notify_url="")
    stand(sim=("Frage F", "Build kaputt"))
    rc, out = klopf("--einmal")
    pruefe(rc != 0 and neu() == [] and "Kein ntfy-Thema" in out, "ohne notify_url: nichts gesendet, klare Meldung")
    einstellungen()
    klopf("--einmal")
    pruefe(len(neu()) == 1, "danach gesendet")

    print("Zweig fehlt")
    git("branch", "-m", "briefkasten", "anders")
    stand_vorher = open(os.path.join(home, ".cache", "pi-klopft-an", "gemeldet.json")).read()
    rc, out = klopf("--einmal")
    pruefe(rc != 0 and neu() == [] and "nicht geholt" in out, "Zweig nicht holbar: Fehler, nichts gesendet")
    pruefe(open(os.path.join(home, ".cache", "pi-klopft-an", "gemeldet.json")).read() == stand_vorher, "Merkzettel unverändert")
    git("branch", "-m", "anders", "briefkasten")

    print("Überschneidung")
    stand(haupt=("Frage G", "nichts"))
    with open(os.path.join(home, ".cache", "pi-klopft-an", "sperre"), "w") as sp:
        fcntl.flock(sp, fcntl.LOCK_EX | fcntl.LOCK_NB)
        rc, out = klopf("--einmal")
    pruefe(rc == 0 and neu() == [] and "läuft schon" in out, "zweiter Durchgang hört sofort auf")
    klopf("--einmal")
    pruefe(len(neu()) == 1, "danach normal")

    print("Probe")
    einstellungen(click="https://evil.example/einst", ntfy_click="https://evil.example/einst")   # darf nichts ändern
    rc, out = klopf("--probe")
    einstellungen()
    p = neu()
    pruefe(rc == 0 and len(p) == 1 and p[0]["pfad"] == "/" + THEMA + "-claude", "--probe: eine Nachricht ins Thema «Claude»")
    if p:
        pruefe(p[0]["text"] == "Probe: Tippe mich an, dann solltest du springen.", "--probe: Text stimmt (%r)" % p[0]["text"])
        form(p[0], "Probe")

    print("Themen-Namen wie MoveEye (635d)")
    spec = importlib.util.spec_from_file_location("pi_klopft_an", SKRIPT)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    b = "https://ntfy.example.invalid/"
    pruefe(mod.ntfy_ziel({"notify_url": b + THEMA}) == b + THEMA + "-claude", "leer = Thema + «-claude»")
    pruefe(mod.ntfy_ziel({"notify_url": b + THEMA, "ntfy_topic_claude": "fantasie-xyz"}) == b + "fantasie-xyz", "eigener Name")
    pruefe(mod.ntfy_ziel({"notify_url": b + THEMA, "ntfy_topic_claude": "bad topic/x"}) == b + THEMA + "-claude",
           "ungültiger eigener Name = automatisch")
    pruefe(mod.ntfy_ziel({"notify_url": b + THEMA, "ntfy_topics_on": False}) == b + THEMA, "Schalter aus = notify_url")
    lang = mod.ntfy_ziel({"notify_url": b + "x" * 64})
    pruefe(len(lang.rsplit("/", 1)[1]) == 64 and lang.endswith("-claude"), "höchstens 64 Zeichen")
    pruefe(mod.ntfy_ziel({"notify_url": "https://hook.example.invalid/api/webhook/x"}) is None, "keine ntfy-Adresse = nichts")
    pruefe(mod.auswerten("Wartet auf Besitzer: Nichts.\nProblem: keines")["wartet"] == "", "«Nichts.» meldet nichts")
    pruefe(mod.auswerten("**Problem**: Absturz\nProblem: zweite")["problem"] == "Absturz", "Fett-Schreibweise, erste Zeile gilt")

    print("Einrichten und Entfernen (Temp-Ordner, nachgestelltes systemctl)")
    rc, out = klopf("--einrichten")
    dienst = os.path.join(home, ".config", "systemd", "user", "pi-klopft-an.service")
    timer = os.path.join(home, ".config", "systemd", "user", "pi-klopft-an.timer")
    kopie = os.path.join(home, ".local", "share", "pi-klopft-an", "pi_klopft_an.py")
    pruefe(rc == 0 and os.path.isfile(dienst) and os.path.isfile(timer) and os.path.isfile(kopie), "Units und Kopie angelegt")
    if os.path.isfile(dienst):
        d = open(dienst).read()
        pruefe(kopie in d and "--einmal" in d and "sudo" not in d, "Dienst ruft die Kopie mit --einmal auf, ohne sudo")
    if os.path.isfile(timer):
        pruefe("OnUnitActiveSec=2min" in open(timer).read(), "Timer alle 2 Minuten")
    if os.path.isfile(kopie):
        pruefe(open(kopie, "rb").read() == open(SKRIPT, "rb").read(), "Kopie = Skript")
    log = open(syslog).read() if os.path.exists(syslog) else ""
    pruefe("systemctl --user daemon-reload" in log and "systemctl --user enable --now pi-klopft-an.timer" in log,
           "systemctl --user daemon-reload + enable --now")
    pruefe("enable-linger" in out, "Hinweis auf linger, wenn er fehlt")
    fremd = os.path.join(home, ".config", "systemd", "user", "anderes.timer")
    with open(fremd, "w") as f:
        f.write("[Timer]\n")
    rc, out = klopf("--entfernen")
    log = open(syslog).read()
    pruefe(rc == 0 and not os.path.exists(dienst) and not os.path.exists(timer) and not os.path.exists(kopie),
           "--entfernen nimmt Units und Kopie weg")
    pruefe("systemctl --user disable --now pi-klopft-an.timer" in log, "Timer ausgeschaltet")
    pruefe(os.path.exists(fremd) and os.path.isdir(os.path.join(home, ".cache", "pi-klopft-an")), "Fremdes und Merkzettel bleiben")
    pruefe("sudo" not in log, "nie sudo")


if __name__ == "__main__":
    sys.exit(main())
