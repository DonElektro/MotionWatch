#!/usr/bin/env python3
"""Test Protokoll «wer hat wann was geändert» (MoveEye 4.97.0, Teil 639zzzzzzzzzzx, Besitzer 15.12.2026) – ohne Netz, Temp-Ordner.

  Gebaute Datei im Prozess geladen, Flask-Testclient:
    1. Einstellung über das Web (angemeldeter Benutzer): eine Zeile «Don: <Name der Einstellung> alt → neu», Art «web»;
       Schieber 5 → 6 → 7 = eine Zeile «5 → 7», erst nach 10 s Ruhe; zurück auf den Ausgangswert = keine Zeile; zwei Absender getrennt.
    2. Pi-Fenster (App._set, Textfeld) und Zusatztaste: «am Pi: …» (Art «sys»).
    3. Geheimes: Passwort, PIN, Schlüssel, Tokens, ntfy-Thema, Adressen, Ort … nur «geändert», nie der Wert (alt / neu) – jede Zeile
       von AUDIT_SECRET_KEYS, jede Text-Einstellung der Art «secret», Namen wie *_token / *_password; über /api/text: Wert nirgends im Protokoll.
    4. Viele auf einmal: Sicherung laden (/api/settings/import) = eine Sammelzeile «Don: N Einstellungen geändert (Sicherung
       zurückgespielt)», keine Einzelzeilen; Werkseinstellungen im Fenster = «am Pi: N … (Werkseinstellungen)»; Umzug beim Start
       (CFG_MIGRATIONS) = «MoveEye: N … (Einstellungs-Umzug)»; Programm-interne Werte (nicht in TOGGLES / SLIDERS / TEXTS) und
       Änderungen ohne Absender (Programm-Fäden) = keine Zeile.
    5. Login: «Login: Don (iPhone · Safari)» höchstens 1 pro Benutzer + Gerät pro Stunde (nach 1 h wieder), eigener Gerätename nach
       Umbenennen; Programme am Pi selbst (ohne Browser-Anmeldung, X-MoveEye-Intern) nicht; ohne Web-Passwort nichts.
    6. Keine Push-Meldung für diese Zeilen; die Zeilen stehen im Protokoll-Filter «web» (/api/log?kind=web).

  python3 werkzeuge/protokoll_wer_test.py [--datei X.py]
"""
import argparse
import base64
import glob
import json
import os
import sys
import tempfile
import time

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []
PW = "Prot-" + base64.b16encode(os.urandom(5)).decode().lower()


def ok(cond, was):
    print(("  ok    " if cond else "  FEHLER ") + was, flush=True)
    if not cond:
        FEHLER.append(was)


def basic(user, pw):
    return {"Authorization": "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()}


def neueste():
    fs = glob.glob(os.path.join(REPO, "webcam_bewegung_*.py"))
    key = lambda p: tuple(int(x) for x in os.path.basename(p)[16:-3].split("_"))
    return max((f for f in fs if os.path.basename(f) != "webcam_bewegung_3_0_2.py"), key=key)


def laden(datei):
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_prot_home_")
    ns = {"__name__": "mw_prot_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    return ns


class Notifier:
    def __init__(self):
        self.sent = []

    def info(self, text, title="", **k):
        self.sent.append(str(text))

    def __getattr__(self, n):
        return lambda *a, **k: self.sent.append(n)


class W:
    def __init__(self):
        self.notifier = Notifier()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei")
    a = ap.parse_args()
    datei = a.datei or neueste()
    print("Datei:", os.path.basename(datei), flush=True)
    ns = laden(datei)
    CFG, STATE = ns["CFG"], ns["STATE"]
    CFG.update(lang="de", notify_remote=False, https_extra=False, login_https_only=False)
    w = W(); ns["WATCH_REF"]["w"] = w
    STATE["events"].clear()

    def lines(since=0):
        return [(e["kind"], e["text"]) for e in reversed(STATE["events"])][since:]

    def n_now():
        return len(STATE["events"])

    def flush(dt=11.0):
        return ns["audit_flush"](now=time.monotonic() + dt)

    # ---- eine Schieber-Einstellung (ganzzahlig, 5..7 erlaubt, kein Geheimnis) ----
    sl = None
    for s_, k, l, lo, hi, st in ns["SLIDERS"]:
        if k in CFG and not ns["audit_secret"](k) and k not in ns["AUDIT_SKIP"] and lo <= 5 and hi >= 7 and st in (1, 1.0) \
                and isinstance(CFG[k], int) and not isinstance(CFG[k], bool) and k not in ns["USER_SETTINGS_DENY"]:
            sl, lab = k, ns["tr"](l, "de")
            break
    ok(sl is not None, f"Schieber für den Test: {sl} «{lab if sl else ''}»")
    tg = next(k for s_, k, l in ns["TOGGLES"] if k in CFG and not ns["audit_secret"](k) and k not in ns["AUDIT_SKIP"]
              and k not in ns["USER_SETTINGS_DENY"] and k not in ("patrol", "web_stream", "fullscreen") and isinstance(CFG[k], bool))

    # ---- Web ----
    assert ns["web_pw_set"](PW)[0]
    okk, err = ns["users_action"]({"action": "add", "name": "Kevin", "password": "kevin-pass-1", "role": "custom", "perms": ["settings", "live"]})
    assert okk, err
    ws = ns["WebStream"](None)
    ws._serve = lambda app, ctx: None
    ws.start()
    app = ws.app
    IPH = "Mozilla/5.0 (iPhone; CPU iPhone OS 17_0 like Mac OS X) Version/17.0 Mobile/15E148 Safari/604.1"
    don = app.test_client()
    env = {"REMOTE_ADDR": "100.101.1.2", "HTTP_USER_AGENT": IPH}
    flush(); i0 = n_now()

    # 5. Login (zuerst, damit die Anmeldung den Cookie setzt)
    r = don.get("/", headers=basic("Don", PW), environ_base=env)
    ok(r.status_code == 200, f"Anmeldung: {r.status_code}")
    li = [t for k_, t in lines(i0) if t.startswith("Login: ")]
    ok(li == ["Login: Don (iPhone · Safari)"], f"Login-Zeile mit Gerätename: {li}")
    ok([k_ for k_, t in lines(i0) if t.startswith("Login: ")] == ["web"], "Login-Zeile unter «web»")
    for _ in range(3):
        don.get("/api/state", environ_base=env)
        don.get("/", headers=basic("Don", PW), environ_base=env)
    ok(len([t for k_, t in lines(i0) if t.startswith("Login: ")]) == 1, "höchstens 1 Login-Zeile pro Benutzer + Gerät pro Stunde")
    k_login = ("don", next(ns["trust_dev"](e) for e in CFG["trusted"] if e.get("ip") == "100.101.1.2"))
    ns["AUDIT"]["login"][k_login] -= 3601
    ns["trust_rename"](k_login[1], "Dons iPhone", "Don")
    don.get("/api/state", environ_base=env)
    ok(lines(i0)[-1][1] == "Login: Don (Dons iPhone)" if lines(i0) else False, f"nach 1 h wieder, eigener Name: {lines(i0)[-1:]}")
    kev = app.test_client()
    kev.get("/", headers=basic("Kevin", "kevin-pass-1"), environ_base={"REMOTE_ADDR": "192.168.1.9", "HTTP_USER_AGENT": "Mozilla/5.0 (Windows NT 10.0) Chrome/120"})
    ok(any(t == "Login: Kevin (Windows-PC · Chrome)" for k_, t in lines(i0)), "zweiter Benutzer: eigene Login-Zeile")
    i1 = n_now()
    prog = app.test_client()
    prog.get("/api/state", headers=basic("Don", PW), environ_base={"REMOTE_ADDR": "127.0.0.1"})
    prog.get("/api/state", headers=dict(basic("Don", PW), **{"X-MoveEye-Intern": "1"}), environ_base={"REMOTE_ADDR": "127.0.0.1"})
    ok(not any(t.startswith("Login: ") for k_, t in lines(i1)), "Programme am Pi selbst: keine Login-Zeile")
    prog.get("/api/state", headers=dict(basic("Don", PW), **{"X-Forwarded-For": "100.101.7.7"}), environ_base={"REMOTE_ADDR": "127.0.0.1"})
    ok(any(t == "Login: Don (100.101.7.7)" for k_, t in lines(i1)), "über Tailscale serve (X-Forwarded-For): echte Adresse zählt")

    # 1. Einstellung über das Web
    CFG[sl] = 5
    flush(); i2 = n_now()
    for v in (6, 7):
        r = don.post("/api/set", json={"key": sl, "value": v}, environ_base=env)
        ok(r.status_code == 200, f"/api/set {sl}={v}: {r.status_code}")
    ok(flush(0.5) == 0, "vor 10 s Ruhe: noch keine Zeile")
    flush()
    ch = [(k_, t) for k_, t in lines(i2) if not t.startswith("Login: ")]
    ok(ch == [("web", f"Don: {lab} 5 → 7")], f"eine Zeile «Don: {lab} 5 → 7»: {ch}")
    i3 = n_now()
    don.post("/api/set", json={"key": sl, "value": 9}, environ_base=env)
    don.post("/api/set", json={"key": sl, "value": 7}, environ_base=env)
    flush()
    ok(not [t for k_, t in lines(i3) if not t.startswith("Login: ")], "zurück auf den Ausgangswert: keine Zeile")
    i3 = n_now()
    old_tg = CFG[tg]
    don.post("/api/set", json={"key": tg, "value": not old_tg}, environ_base=env)
    kev.post("/api/set", json={"key": sl, "value": 6}, environ_base={"REMOTE_ADDR": "192.168.1.9"})
    flush()
    ch = [t for k_, t in lines(i3) if not t.startswith("Login: ")]
    on_, off_ = ns["tr"]("on", "de"), ns["tr"]("off", "de")
    want_tg = f"Don: {ns['audit_label'](tg, 'de')} {on_ if old_tg else off_} → {off_ if old_tg else on_}"
    ok(want_tg in ch and f"Kevin: {lab} 7 → 6" in ch and len(ch) == 2, f"Schalter an / aus, zwei Absender getrennt: {ch}")

    # 2. Pi-Fenster und Taste
    class FakeApp:
        web = None
    i4 = n_now()
    ns["App"]._set(FakeApp(), sl, 3)
    ns["App"]._set(FakeApp(), sl, 4)
    flush()
    ch = [(k_, t) for k_, t in lines(i4)]
    ok(ch == [("sys", f"am Pi: {lab} 6 → 4")], f"Pi-Fenster: «am Pi: {lab} 6 → 4»: {ch}")
    i4 = n_now()
    with ns["audit_as"](ns["AUDIT_PI"]):
        ns["xbtn_do"]("patrol")
    flush()
    ok(any(t.startswith("am Pi: ") for k_, t in lines(i4)) or "patrol" not in ns["audit_keys"](), f"Zusatztaste: «am Pi»: {lines(i4)}")

    # 3. Geheimes
    for k in sorted(ns["AUDIT_SECRET_KEYS"]):
        ok(ns["audit_secret"](k), f"maskiert: {k}") if not ns["audit_secret"](k) else None
    ok(all(ns["audit_secret"](k) for k in ns["AUDIT_SECRET_KEYS"]), f"alle {len(ns['AUDIT_SECRET_KEYS'])} Schlüssel von AUDIT_SECRET_KEYS maskiert")
    sec_texts = [k for s_, k, l, kind, ex in ns["TEXTS"] if kind == "secret"]
    ok(all(ns["audit_secret"](k) for k in sec_texts), f"alle Text-Einstellungen der Art «secret» maskiert ({len(sec_texts)})")
    for k in ("telegram_token", "mqtt_password", "email_password", "ntfy_topic_geraet", "hotspot_password", "web_pw_hash", "my_new_api_key",
              "xyz_secret", "lock_pin", "notify_url", "latitude", "longitude", "shortcut_token", "public_url"):
        ok(ns["audit_secret"](k), f"maskiert: {k}")
    ok(not ns["audit_secret"](sl) and not ns["audit_secret"](tg), "gewöhnliche Einstellungen nicht maskiert")
    unmasked_deny = [k for k in ns["USER_SETTINGS_DENY"] if not ns["audit_secret"](k)]
    print(f"    ({len(unmasked_deny)} Einträge aus USER_SETTINGS_DENY ohne Zugangsdaten-Namen bleiben sichtbar, z. B. Schalter / Zahlen)")
    i5 = n_now()
    topic = "https://ntfy-me.com/geheim-" + base64.b16encode(os.urandom(4)).decode().lower()
    old_url = CFG.get("notify_url") or ""
    r = don.post("/api/text", json={"key": "notify_url", "value": topic}, environ_base=env)
    ok(r.status_code == 200, f"/api/text notify_url: {r.status_code} {r.get_data(as_text=True)[:80]}")
    flush()
    ch = [t for k_, t in lines(i5) if not t.startswith("Login: ")]
    ok(len(ch) == 1 and ch[0].startswith("Don: ") and ch[0].endswith(" geändert") and "→" not in ch[0], f"ntfy-Adresse nur «geändert»: {ch}")
    with open(ns["LOG_FILE"], encoding="utf-8") as f:
        logtxt = f.read()
    ok(topic not in logtxt and "geheim-" not in logtxt and PW not in logtxt and "kevin-pass-1" not in logtxt,
       "kein Wert (Thema, Passwort) in motionwatch.log")
    i5 = n_now()
    ns["audit_note"]("Don", "lock_pin", "1234", "98765", now=1.0)
    ns["audit_flush"](now=100.0)
    ch = [t for k_, t in lines(i5)]
    ok(len(ch) == 1 and "1234" not in ch[0] and "98765" not in ch[0] and ch[0].endswith(" geändert"), f"PIN alt / neu nie sichtbar: {ch}")

    # 4. Viele auf einmal
    exp = json.loads(don.get("/api/settings/export", environ_base=env).get_data(as_text=True))
    exp["cfg"][sl] = 8
    exp["cfg"][tg] = not CFG[tg]
    i6 = n_now()
    r = don.post("/api/settings/import", data=json.dumps(exp), content_type="application/json", environ_base=env)
    ok(r.status_code == 200, f"Sicherung laden: {r.status_code} {r.get_data(as_text=True)[:80]}")
    flush()
    ch = [t for k_, t in lines(i6) if t.startswith("Don: ")]
    ok(len(ch) == 1 and ch[0].startswith("Don: ") and "Einstellungen geändert (Sicherung zurückgespielt)" in ch[0],
       f"Sicherung: eine Sammelzeile, keine Einzelzeilen: {ch}")
    try:
        n_ = int(ch[0].split(": ", 1)[1].split(" ", 1)[0])
    except (IndexError, ValueError):
        n_ = -1
    ok(n_ >= 2, f"Sammelzeile zählt die geänderten Einstellungen ({n_})")
    i7 = n_now()

    def um(cfg_in):
        CFG[sl] = 2
        CFG["audit_test_intern_done"] = True                   # internal: not a setting
    ns["CFG_MIGRATIONS"].append(um)
    try:
        ns["_settings_migrations"](None)
    finally:
        ns["CFG_MIGRATIONS"].remove(um)
    flush()
    ch = [t for k_, t in lines(i7) if "Einstellungs-Umzug" in t]
    ok(ch == ["MoveEye: 1 Einstellung geändert (Einstellungs-Umzug)"], f"Umzug beim Start: eine Sammelzeile: {ch}")
    ok(not [t for k_, t in lines(i7) if t.startswith(("MoveEye: ", "Don: ", "am Pi: ")) and "→" in t], "Umzug: keine Einzelzeilen")
    i8 = n_now()
    CFG[sl] = 3; CFG["audit_test_intern_done"] = False; ns["save_settings"]()   # a program thread, no sender
    flush()
    ok(not [t for k_, t in lines(i8) if "→" in t or "geändert" in t], "Programm-interne Änderung ohne Absender: keine Zeile")
    i9 = n_now()
    okr, err_, name = ns["factory_reset"]("window")
    ok(okr, f"Werkseinstellungen: {err_}")
    flush()
    ch = [t for k_, t in lines(0) if "Werkseinstellungen)" in t]
    ok(len(ch) == 1 and ch[0].startswith("am Pi: ") and "geändert (Werkseinstellungen)" in ch[0], f"Werkseinstellungen im Fenster: Sammelzeile: {ch}")
    ok(not [t for k_, t in lines(0) if "→" in t and t.startswith("am Pi: ")], "Werkseinstellungen: keine Einzelzeilen")

    # 6. keine Push-Meldung, Filter «web»
    ok(not w.notifier.sent, f"keine Push-Meldung: {w.notifier.sent}")
    ns["web_pw_set"](PW)
    adm = app.test_client()
    adm.get("/", headers=basic("Don", PW), environ_base={"REMOTE_ADDR": "100.101.1.5", "HTTP_USER_AGENT": IPH})
    adm.post("/api/set", json={"key": sl, "value": 7}, environ_base={"REMOTE_ADDR": "100.101.1.5"})
    flush()
    j = adm.get("/api/log?kind=web&limit=300", environ_base={"REMOTE_ADDR": "100.101.1.5"}).get_json() or {}
    tx = [x.get("text", "") for x in j.get("lines") or []]
    ok(any(t.startswith("Login: Don") for t in tx) and any(t.startswith("Don: ") and "→" in t for t in tx),
       f"Protokoll-Filter «web» zeigt Login und Änderung ({len(tx)} Zeilen)")
    # ohne Web-Passwort: niemand meldet sich an
    ns["web_pw_set"]("")
    ns["AUDIT"]["login"].clear()
    i10 = n_now()
    app.test_client().get("/", environ_base={"REMOTE_ADDR": "100.101.1.8", "HTTP_USER_AGENT": IPH})
    ok(not any(t.startswith("Login: ") for k_, t in lines(i10)), "ohne Web-Passwort: keine Login-Zeile")
    st = ns["audit_selftest"]()
    ok(bool(st), f"Selbsttest: {st}")

    print()
    if FEHLER:
        print(f"FEHLER: {len(FEHLER)}")
        for f in FEHLER:
            print("  -", f)
        sys.exit(1)
    print("Alles OK")


if __name__ == "__main__":
    main()
