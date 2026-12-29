#!/usr/bin/env python3
"""Der Pi klopft an – meldet per ntfy (Thema «Claude»), wenn ein Chat auf den Besitzer wartet oder ein Problem hat.

Liest alle 2 Minuten (Benutzer-Timer von systemd) die Stände auf dem öffentlichen Zweig «briefkasten» (Liste CHATS unten)
und wertet nur die Zeilen «Wartet auf Besitzer:» und «Problem:» aus. Neues kommt einmal als ntfy, nie doppelt (auch nicht
nach einem Neustart). Nachts (23 bis 6 Uhr) nur Probleme; was sonst wartet, kommt am Morgen gesammelt – nur was dann noch gilt.

So sieht jede Meldung aus (auch Probleme, Morgen-Sammlung und --probe): Titel genau «Es braucht dich!», hohe Wichtigkeit
(ntfy-Priorität 4), darunter je Punkt eine Zeile «<Logo> <Chat> · 👉 <Text>» bzw. «<Logo> <Chat> · 🔴 Problem: <Text>» (Morgen: eine Zeile je Chat).
Antippen startet den Kurzbefehl «Sprung» (Kopfzeile Click = KLICK, fester Wert unten; klappt das nicht, öffnet sich ntfy).

Sicherheit: liest nur und führt nichts aus. Der gelesene Text ist fremd (öffentlicher Zweig): gekürzt auf 120 Zeichen, ohne
Steuerzeichen, Links entschärft, nur als reiner Text gesendet (kein Markdown, keine Aktionen, kein Anhang; Click ist immer der
feste Wert KLICK, nie aus dem gelesenen Text oder den Einstellungen gebildet), nie als Befehl / Pfad / Link ausgewertet. subprocess nur mit festen Listen. Das ntfy-Thema kommt aus den Einstellungen von MoveEye (nur notify_url,
ntfy_topics_on, ntfy_topic_claude, nur lesend) und steht nie in einer Ausgabe, einem Protokoll oder einer Datei.

Aufrufe:
  --einmal       ein Durchgang (so ruft ihn der Timer auf)
  --trocken      zeigt, was gemeldet würde – sendet nichts, merkt sich nichts
  --probe        eine Probe-Nachricht ins Thema «Claude», genau wie eine echte Meldung (Antippen = «Sprung»)
  --einrichten   Benutzer-Timer anlegen (alle 2 Minuten), Skript nach ~/.local/share/pi-klopft-an/ kopieren, einschalten
  --entfernen    genau das wieder wegnehmen (der Merkzettel in ~/.cache/pi-klopft-an/ bleibt, damit nichts doppelt kommt)
  --stand        läuft er, wann zuletzt, mit welchem Ergebnis

Nur Python-Standardbibliothek. Aufträge 2026-12-29_pi-klopft-an (haupt-94, Teil B) und …-an-2 (haupt-95: Titel,
Wichtigkeit, Antippen startet «Sprung»), Logo zuvorderst: haupt-105.
"""
import argparse
import fcntl
import getpass
import json
import os
import re
import subprocess
import sys
import unicodedata
import urllib.error
import urllib.request
from datetime import datetime

# ---- was gelesen wird ------------------------------------------------------------------------------------------------
LAGER = "https://github.com/DonElektro/MotionWatch.git"     # öffentlich, über git fetch (nicht raw.githubusercontent.com)
ZWEIG = "briefkasten"
CHATS = [
    # (Kürzel, Logo und Name vorne in der Zeile, Datei auf dem Zweig). Eine fehlende Datei ist kein Fehler.
    ("haupt", "🏭 Haupt-Chat", "haupt/STATUS.md"),
    ("sim", "🎮 Simulator", "sim/STATUS.md"),
    ("k8", "🏔️ Kapitel 8", "k8/STATUS.md"),
    # ("moveeye", "👁️ MoveEye", "moveeye/STATUS.md"),
    # ("gehaeuse", "📦 Gehäuse", "gehaeuse/STATUS.md"),
]
ZEILEN = (("wartet", "Wartet auf Besitzer"), ("problem", "Problem"))
LEER = {"", "nichts", "keines", "–", "-", "—"}               # melden nichts
MAX_TEXT = 120
NACHT_AB, NACHT_BIS = 23, 6                                 # nachts nur Probleme, um 6 Uhr der Rest gesammelt
NAME = "pi-klopft-an"
# ---- wie jede Meldung aussieht (haupt-95) ----------------------------------------------------------------------------
TITEL = "Es braucht dich!"
PRIO = 4                                                    # hoch, damit der Besitzer sie hört
KLICK = "shortcuts://run-shortcut?name=Sprung"              # fest: nie aus dem gelesenen Stand oder Einstellungen
PROBE_TEXT = "Probe: Tippe mich an, dann solltest du springen."
MARKE = "# Angelegt von pi_klopft_an.py --einrichten"

# ---- wie MoveEye die Themen bildet (quelle/635d_ntfy_themen.py: ntfy_topic_name, ntfy_topic_url) ---------------------
_URL_RE = re.compile(r"(https?://[^/\s?#]+)/([A-Za-z0-9_\-]{1,64})/?")
_TOPIC_RE = re.compile(r"[A-Za-z0-9_\-]{1,64}")
ENDUNG = "-claude"


class Fehler(Exception):
    """ein Fehler, dessen Text sicher ausgegeben werden darf (nie Thema oder Adresse)"""


# ---- Orte ------------------------------------------------------------------------------------------------------------
def _home():
    return os.path.expanduser("~")


def cache_ordner():
    return os.path.join(os.environ.get("XDG_CACHE_HOME") or os.path.join(_home(), ".cache"), NAME)


def ziel_skript():
    return os.path.join(os.environ.get("XDG_DATA_HOME") or os.path.join(_home(), ".local", "share"), NAME, "pi_klopft_an.py")


def unit_ordner():
    return os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.join(_home(), ".config"), "systemd", "user")


def einstellungen_datei():
    """wie MoveEye (quelle/010_grundlagen.py default_data_dir): MOTIONWATCH_HOME, sonst ~/.config/motionwatch"""
    env = os.environ.get("MOTIONWATCH_HOME", "").strip()
    d = os.path.abspath(os.path.expanduser(env)) if env else \
        os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.join(_home(), ".config"), "motionwatch")
    return os.path.join(d, "motionwatch_settings.json")


# ---- fremder Text ----------------------------------------------------------------------------------------------------
def saeubern(s):
    """reiner, kurzer Text: ohne Steuer- / Formatzeichen, eine Zeile, höchstens MAX_TEXT Zeichen, keine anklickbaren Links"""
    out = []
    for c in str(s or ""):
        cat = unicodedata.category(c)
        if cat in ("Cc", "Zl", "Zp"):
            out.append(" ")
        elif cat in ("Cf", "Co", "Cs", "Cn"):
            continue
        else:
            out.append(c)
    s = re.sub(r"\s+", " ", "".join(out)).strip()
    s = s.replace("://", ":∕∕")                   # «https://…» wird kein Link (gleich lang)
    s = re.sub(r"(?i)\bwww\.", lambda m: m.group(0)[:3] + "․", s)
    if len(s) > MAX_TEXT:
        s = s[:MAX_TEXT - 1].rstrip() + "…"
    return s


_ZEILE_RE = re.compile(r"(wartet auf besitzer|problem)\s*\**\s*:\s*(.*)", re.IGNORECASE)


def auswerten(text):
    """{'wartet': str, 'problem': str} aus einer STATUS.md – leer, wenn nichts zu melden ist"""
    res = {k: "" for k, _ in ZEILEN}
    for zeile in str(text or "")[:65536].splitlines():
        z = re.sub(r"^[\s>*#+•\-]*", "", zeile)
        m = _ZEILE_RE.match(z)
        if not m:
            continue
        key = "wartet" if m.group(1).lower().startswith("wartet") else "problem"
        if res[key]:
            continue                                        # die erste Zeile gilt
        wert = saeubern(m.group(2).strip().strip("*").strip())
        if wert.lower().rstrip(".!") in LEER:
            wert = ""
        res[key] = wert
    return res


# ---- git (nur feste Listen) ------------------------------------------------------------------------------------------
def _git(args, timeout=90):
    env = dict(os.environ, GIT_TERMINAL_PROMPT="0", LC_ALL="C")
    try:
        return subprocess.run(["git"] + args, capture_output=True, timeout=timeout, env=env)
    except FileNotFoundError:
        raise Fehler("git fehlt")
    except subprocess.TimeoutExpired:
        raise Fehler("git braucht zu lange")


def holen(lager, ordner):
    """{kürzel: text oder None (Datei fehlt)} – Fehler, wenn der Zweig nicht geholt werden kann"""
    if not (lager.startswith("https://") or lager.startswith("file://")):
        raise Fehler("Lager muss https:// oder file:// sein")
    repo = os.path.join(ordner, "lager.git")
    if not os.path.isdir(os.path.join(repo, "objects")):
        r = _git(["init", "--bare", "-q", repo])
        if r.returncode != 0:
            raise Fehler("git init fehlgeschlagen")
    ref = "refs/remotes/quelle/" + ZWEIG
    r = _git(["-C", repo, "fetch", "-q", "--depth", "1", "--no-tags", lager, "+refs/heads/%s:%s" % (ZWEIG, ref)])
    if r.returncode != 0:
        raise Fehler("Zweig «%s» nicht geholt (git fetch Code %d)" % (ZWEIG, r.returncode))
    out = {}
    for kurz, _name, pfad in CHATS:
        r = _git(["-C", repo, "show", "%s:%s" % (ref, pfad)], timeout=30)
        out[kurz] = r.stdout.decode("utf-8", "replace") if r.returncode == 0 else None
    return out


# ---- ntfy ------------------------------------------------------------------------------------------------------------
def ntfy_ziel(cfg):
    """Adresse des Themas «Claude» wie MoveEye – None, wenn notify_url keine ntfy-Themen-Adresse ist"""
    url = str(cfg.get("notify_url") or "").strip()
    m = _URL_RE.fullmatch(url)
    if not m:
        return None                                         # Webhook o. Ä.: hier lieber nichts senden
    server, thema = m.group(1), m.group(2)
    if not bool(cfg.get("ntfy_topics_on", True)):
        return server + "/" + thema                          # Schalter aus: alles ins eine Thema
    eigen = str(cfg.get("ntfy_topic_claude") or "").strip()
    if eigen and _TOPIC_RE.fullmatch(eigen):
        return server + "/" + eigen
    return server + "/" + thema[:64 - len(ENDUNG)] + ENDUNG


def einstellungen_lesen():
    """nur die drei Werte, nur lesend"""
    try:
        with open(einstellungen_datei(), encoding="utf-8") as f:
            data = json.load(f)
    except (OSError, ValueError):
        return {}
    cfg = data.get("cfg") if isinstance(data, dict) and isinstance(data.get("cfg"), dict) else data
    if not isinstance(cfg, dict):
        return {}
    return {k: cfg[k] for k in ("notify_url", "ntfy_topics_on", "ntfy_topic_claude") if k in cfg}


def senden(url, text, tags=""):
    """(ok, Grund) – der Grund nennt nie Thema oder Adresse. Titel, Priorität und Click immer fest (TITEL, PRIO, KLICK);
    nur reiner Text: kein Markdown, keine Actions, kein Attach."""
    kopf = {"Title": TITEL, "Priority": str(PRIO), "Click": KLICK, "Content-Type": "text/plain; charset=utf-8"}
    if tags:
        kopf["Tags"] = tags
    req = urllib.request.Request(url, data=text.encode("utf-8"), method="POST", headers=kopf)
    try:
        with urllib.request.urlopen(req, timeout=20) as r:
            return (200 <= r.status < 300), "HTTP %d" % r.status
    except urllib.error.HTTPError as e:
        return False, "HTTP %d" % e.code
    except Exception as e:                                  # nur die Art, nie der Text (könnte die Adresse enthalten)
        return False, "keine Verbindung (%s)" % type(e).__name__


# ---- Merkzettel ------------------------------------------------------------------------------------------------------
def _lesen_json(pfad, leer):
    try:
        with open(pfad, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else leer
    except (OSError, ValueError):
        return leer


def _schreiben_json(pfad, d):
    tmp = pfad + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        json.dump(d, f, ensure_ascii=False, indent=1)
    os.chmod(tmp, 0o600)
    os.replace(tmp, pfad)


def lauf_merken(ordner, ergebnis, jetzt):
    _schreiben_json(os.path.join(ordner, "letzter_lauf.json"), {"zeit": jetzt.isoformat(timespec="seconds"), "ergebnis": ergebnis})


def ist_nacht(jetzt):
    return jetzt.hour >= NACHT_AB or jetzt.hour < NACHT_BIS


def _name(kurz):
    return next((n for k, n, _p in CHATS if k == kurz), kurz)


def plan(aktuell, gemeldet, morgen_offen, nacht):
    """welche Nachrichten jetzt raus sollen: (nachrichten, morgen_offen_neu, für_den_morgen_zurückgehalten)
    nachricht = dict(text, tags, posten=[(kürzel, zeile, text)], morgen=bool) – Titel, Priorität und Click setzt senden()
    fest. Text: je Punkt eine Zeile «<Logo> <Chat> · 👉 <Text>» bzw. «<Logo> <Chat> · 🔴 Problem: <Text>». Am Morgen zählt nur, was dann noch
    gilt (aktuell) – Erledigtes fällt von selbst weg; je Chat eine Zeile (pro Chat gibt es nur eine Zeile «Wartet»)."""
    neu = [(k, z, aktuell[k][z]) for k, _n, _p in CHATS for z, _ in ZEILEN
           if aktuell[k][z] and aktuell[k][z] != gemeldet.get(k, {}).get(z, "")]
    msgs = []
    for k, z, t in neu:
        if z == "problem":
            msgs.append(dict(text="%s · 🔴 Problem: %s" % (_name(k), t), tags="warning", posten=[(k, z, t)], morgen=False))
    wartend = [(k, z, t) for k, z, t in neu if z == "wartet"]
    if nacht:
        return msgs, bool(morgen_offen or wartend), wartend
    if wartend and morgen_offen:
        text = "\n".join("%s · 👉 %s" % (_name(k), t) for k, _z, t in wartend)
        msgs.append(dict(text=text, tags="sunrise", posten=wartend, morgen=True))
    else:
        for k, z, t in wartend:
            msgs.append(dict(text="%s · 👉 %s" % (_name(k), t), tags="hourglass_flowing_sand", posten=[(k, z, t)], morgen=False))
    return msgs, bool(morgen_offen and wartend), []


def durchgang(lager, jetzt, trocken=False):
    ordner = cache_ordner()
    os.makedirs(ordner, mode=0o700, exist_ok=True)
    sperre = open(os.path.join(ordner, "sperre"), "w")
    try:
        fcntl.flock(sperre, fcntl.LOCK_EX | fcntl.LOCK_NB)
    except OSError:
        print("Ein anderer Durchgang läuft schon – dieser hört auf.")
        return 0
    try:
        return _durchgang(ordner, lager, jetzt, trocken)
    finally:
        sperre.close()


def _durchgang(ordner, lager, jetzt, trocken):
    pfad = os.path.join(ordner, "gemeldet.json")
    stand = _lesen_json(pfad, {})
    gemeldet = stand.get("chats") if isinstance(stand.get("chats"), dict) else {}
    morgen_offen = bool(stand.get("morgen_offen"))
    try:
        texte = holen(lager, ordner)
    except Fehler as e:
        print("Fehler: %s – nichts gemeldet, nächster Durchgang versucht es wieder." % e)
        if not trocken:
            lauf_merken(ordner, "Fehler: %s" % e, jetzt)
        return 1
    aktuell = {k: (auswerten(texte[k]) if texte.get(k) is not None else {z: "" for z, _ in ZEILEN}) for k, _n, _p in CHATS}
    for k, _n, _p in CHATS:                                  # wieder «nichts»: Eintrag leeren
        g = gemeldet.setdefault(k, {})
        for z, _ in ZEILEN:
            if not aktuell[k][z]:
                g.pop(z, None)
    nacht = ist_nacht(jetzt)
    msgs, morgen_neu, zurueck = plan(aktuell, gemeldet, morgen_offen, nacht)
    url = ntfy_ziel(einstellungen_lesen())
    if trocken:
        print("Ziel: Thema «Claude» %s" % ("gefunden" if url else "nicht gefunden (MoveEye: Push → ntfy einrichten)"))
        print("Zeit: %s (%s)" % (jetzt.strftime("%Y-%m-%d %H:%M"), "Nacht: nur Probleme" if nacht else "Tag"))
        for m in msgs:
            print("Würde senden: [%s] %s" % (TITEL, m["text"].replace("\n", " · ")))
        for k, _z, t in zurueck:
            print("Kommt am Morgen um 6 Uhr: %s: %s" % (_name(k), t))
        if not msgs and not zurueck:
            print("Nichts Neues zu melden.")
        return 0
    fehler = []
    if msgs and not url:
        fehler.append("kein ntfy-Thema eingerichtet")
        print("Kein ntfy-Thema «Claude» gefunden (MoveEye: Push → ntfy) – nichts gesendet.")
    elif msgs:
        for m in msgs:
            ok, grund = senden(url, m["text"], m["tags"])
            was = ", ".join(sorted({_name(k) for k, _z, _t in m["posten"]}))
            if ok:
                for k, z, t in m["posten"]:
                    gemeldet.setdefault(k, {})[z] = t
                if m["morgen"]:
                    morgen_neu = False
                print("Gesendet: [%s] %s" % (TITEL, was))
            else:
                fehler.append(grund)
                if m["morgen"]:
                    morgen_neu = True
                print("Senden fehlgeschlagen: [%s] %s (%s) – nächster Durchgang versucht es wieder." % (TITEL, was, grund))
    if not msgs:
        print("Nichts Neues." + (" Wartendes kommt am Morgen." if zurueck else ""))
    _schreiben_json(pfad, {"chats": {k: v for k, v in gemeldet.items() if v}, "morgen_offen": morgen_neu})
    lauf_merken(ordner, ("Fehler: " + ", ".join(fehler)) if fehler else "ok (%d gesendet)" % len(msgs), jetzt)
    return 1 if fehler else 0


def probe():
    url = ntfy_ziel(einstellungen_lesen())
    if not url:
        print("Kein ntfy-Thema «Claude» gefunden (MoveEye: Push → ntfy) – keine Probe gesendet.")
        return 1
    ok, grund = senden(url, PROBE_TEXT, "hourglass_flowing_sand")      # genau wie eine echte Meldung «wartet»
    print("Probe gesendet." if ok else "Probe fehlgeschlagen (%s)." % grund)
    return 0 if ok else 1


# ---- Timer -----------------------------------------------------------------------------------------------------------
def _systemctl(*args):
    try:
        return subprocess.run(["systemctl", "--user"] + list(args), capture_output=True, timeout=60)
    except (FileNotFoundError, subprocess.TimeoutExpired):
        return None


def _unit_pfade():
    d = unit_ordner()
    return os.path.join(d, NAME + ".service"), os.path.join(d, NAME + ".timer")


def _q(p):
    return '"' + p.replace("%", "%%").replace("\\", "\\\\").replace('"', '\\"') + '"'


def einrichten():
    ziel = ziel_skript()
    os.makedirs(os.path.dirname(ziel), mode=0o700, exist_ok=True)
    quelle = os.path.abspath(__file__)
    if os.path.abspath(ziel) != quelle:
        with open(quelle, "rb") as f:
            inhalt = f.read()
        with open(ziel + ".tmp", "wb") as f:
            f.write(inhalt)
        os.chmod(ziel + ".tmp", 0o700)
        os.replace(ziel + ".tmp", ziel)
    dienst, timer = _unit_pfade()
    os.makedirs(os.path.dirname(dienst), exist_ok=True)
    py = sys.executable or "/usr/bin/python3"
    with open(dienst, "w", encoding="utf-8") as f:
        f.write("%s\n[Unit]\nDescription=MoveEye: Der Pi klopft an (ein Durchgang)\n\n[Service]\nType=oneshot\n"
                "ExecStart=%s %s --einmal\nTimeoutStartSec=150\nNice=10\n" % (MARKE, _q(py), _q(ziel)))
    with open(timer, "w", encoding="utf-8") as f:
        f.write("%s\n[Unit]\nDescription=MoveEye: Der Pi klopft an (alle 2 Minuten)\n\n[Timer]\nOnActiveSec=20s\n"
                "OnBootSec=2min\nOnUnitActiveSec=2min\nAccuracySec=10s\nUnit=%s.service\n\n[Install]\nWantedBy=timers.target\n"
                % (MARKE, NAME))
    r1 = _systemctl("daemon-reload")
    r2 = _systemctl("enable", "--now", NAME + ".timer")
    if r1 is None or r2 is None or r1.returncode != 0 or r2.returncode != 0:
        print("Timer angelegt, aber systemctl --user hat nicht geklappt (keine Benutzer-Sitzung?). Nochmals versuchen, "
              "wenn du angemeldet bist.")
        return 1
    print("Eingerichtet: alle 2 Minuten (Benutzer-Timer «%s»). Skript: %s" % (NAME, ziel))
    try:
        r = subprocess.run(["loginctl", "show-user", getpass.getuser(), "-p", "Linger", "--value"], capture_output=True, timeout=20)
        if r.returncode == 0 and r.stdout.decode().strip() != "yes":
            print("Hinweis: läuft nur, solange du angemeldet bist. Auch ohne Anmeldung: einmal «sudo loginctl enable-linger %s»."
                  % getpass.getuser())
    except (OSError, subprocess.TimeoutExpired):
        pass
    print("Entfernen: python3 %s --entfernen" % ziel)
    return 0


def _eigene_datei(pfad):
    try:
        with open(pfad, encoding="utf-8", errors="replace") as f:
            kopf = f.read(4096)
    except OSError:
        return False
    return MARKE in kopf or "pi_klopft_an" in kopf


def entfernen():
    _systemctl("disable", "--now", NAME + ".timer")
    _systemctl("stop", NAME + ".service")
    weg = []
    for p in list(_unit_pfade()) + [ziel_skript()]:
        if os.path.isfile(p):
            if _eigene_datei(p):
                os.remove(p)
                weg.append(os.path.basename(p))
            else:
                print("Nicht von mir angelegt, bleibt: %s" % p)
    try:
        os.rmdir(os.path.dirname(ziel_skript()))
    except OSError:
        pass                                                # nicht leer oder schon weg
    _systemctl("daemon-reload")
    print("Entfernt: %s" % (", ".join(weg) if weg else "nichts (war nicht eingerichtet)"))
    print("Der Merkzettel %s bleibt (klein; so kommt nach einem neuen Einrichten nichts doppelt)." % cache_ordner())
    return 0


def stand_zeigen():
    a = _systemctl("is-active", NAME + ".timer")
    e = _systemctl("is-enabled", NAME + ".timer")
    aktiv = a.stdout.decode().strip() if a is not None else "unbekannt"
    an = e.stdout.decode().strip() if e is not None else "unbekannt"
    print("Timer: %s, %s" % (aktiv or "unbekannt", an or "unbekannt"))
    print("Skript: %s" % ("eingerichtet" if os.path.isfile(ziel_skript()) else "nicht eingerichtet"))
    lauf = _lesen_json(os.path.join(cache_ordner(), "letzter_lauf.json"), {})
    print("Zuletzt: %s – %s" % (lauf.get("zeit", "noch nie"), lauf.get("ergebnis", "–")))
    stand = _lesen_json(os.path.join(cache_ordner(), "gemeldet.json"), {})
    chats = stand.get("chats") if isinstance(stand.get("chats"), dict) else {}
    n = sum(len(v) for v in chats.values() if isinstance(v, dict))
    print("Gemeldet und noch offen: %d%s" % (n, " · Morgen-Sammlung wartet" if stand.get("morgen_offen") else ""))
    return 0 if aktiv == "active" else 1


def main(argv=None):
    ap = argparse.ArgumentParser(description="Der Pi klopft an – ntfy, wenn ein Chat auf den Besitzer wartet.")
    g = ap.add_mutually_exclusive_group(required=True)
    for a in ("einmal", "trocken", "probe", "einrichten", "entfernen", "stand"):
        g.add_argument("--" + a, action="store_true")
    ap.add_argument("--lager", default=LAGER, help=argparse.SUPPRESS)          # nur für Tests (file://…)
    ap.add_argument("--jetzt", default="", help=argparse.SUPPRESS)             # nur für Tests (2026-12-29T23:30)
    a = ap.parse_args(argv)
    jetzt = datetime.fromisoformat(a.jetzt) if a.jetzt else datetime.now()
    if a.einmal or a.trocken:
        return durchgang(a.lager, jetzt, trocken=a.trocken)
    if a.probe:
        return probe()
    if a.einrichten:
        return einrichten()
    if a.entfernen:
        return entfernen()
    return stand_zeigen()


if __name__ == "__main__":
    sys.exit(main())
