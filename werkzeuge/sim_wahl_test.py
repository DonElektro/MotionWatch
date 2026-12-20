#!/usr/bin/env python3
"""Test «Simulator von Hand gewählt» und «Freigeben» (MoveEye Teil 639zzzzzzzzzzzzzg, Besitzer 20.12.2026) – ohne echten Simulator.

Lädt die gebaute MoveEye-Datei (ohne sie zu starten), täuscht einen Tunnel-Simulator (HP) und einen direkten (Laptop) vor und prüft:
  1. «Verwenden» Laptop (Web /api/sim action use) -> sim_url = Laptop, «von Hand gewählt» gemerkt
  2. Tunnel aktiv + Laptop 20 s stumm: _tun_reclaim, sim_auto_adopt und ein neuer Tunnel-Aufbau (echter Socket) lassen den Laptop
  3. Laptop 3+ Min. ganz weg -> Wahl vorbei (Log), wieder das alte Verhalten: zurück zum Tunnel
  4. «Freigeben» auf dem Tunnel-Simulator -> sofort der Laptop (der zuletzt von Hand gewählte), Wahl von Hand, Tunnel bleibt offen;
     kein anderer da -> abgelehnt, can_release falsch
  5. Tunnel-Simulator «Verwenden» = Wahl von Hand (Tunnel); sim_auto_adopt nimmt dann keinen anderen
  6. «si-title» und die neuen Texte in de / fr / it / rm / en; Seite hat «Freigeben»

  python3 werkzeuge/sim_wahl_test.py [--datei webcam_bewegung_X_Y_Z.py]
Ende: «Sim-Wahl-Test OK» (Exit 0) oder die Fehler (Exit 1).
"""
import argparse
import base64
import glob
import os
import socket
import sys
import tempfile
import time

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
FEHLER = []
PW = "Wahl-" + base64.b16encode(os.urandom(5)).decode().lower()
LAPTOP, HP, NEU = "192.168.1.82", "192.168.1.50", "192.168.1.90"
TU = "http://127.0.0.1:18765"


def ok(cond, was):
    print(("  ok    " if cond else "  FEHLER ") + was, flush=True)
    if not cond:
        FEHLER.append(was)


def neueste():
    fs = glob.glob(os.path.join(REPO, "webcam_bewegung_*.py"))
    key = lambda p: tuple(int(x) for x in os.path.basename(p)[16:-3].split("_"))
    return max((f for f in fs if os.path.basename(f) != "webcam_bewegung_3_0_2.py"), key=key)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = a.datei or neueste()
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_simwahl_")
    ns = {"__name__": "mw_simwahl_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    CFG, SIM, TUN, SIMFOUND = ns["CFG"], ns["SIM"], ns["TUN"], ns["SIMFOUND"]
    logs = []
    ns["log_event"] = lambda kind, text: logs.append(str(text))
    ns["save_settings"] = lambda *x, **k: None
    CFG.update(lang="de", sim_on=False, sim_auto=True, tunnel_on=True, sim_pick_url="", sim_pick_t=0.0, sim_pick_direct="")
    assert ns["web_pw_set"](PW)[0]
    auth = {"Authorization": "Basic " + base64.b64encode(f"Don:{PW}".encode()).decode()}
    ws = ns["WebStream"](None); ws._serve = lambda app, ctx: None; ws.start()
    c = ws.app.test_client()

    def post(d):
        r = c.post("/api/sim", json=d, headers=auth, environ_base={"REMOTE_ADDR": "127.0.0.1"})
        return r.status_code, (r.get_json() or {})

    def tunnel(on):
        TUN["last"] = time.time() if on else 0.0; TUN["open"] = 1 if on else 0; TUN["peer"] = HP if on else TUN["peer"]

    def found(ip, port=8765, age=0.0, via="beacon"):
        SIMFOUND[f"{ip}:{port}"] = {"ip": ip, "port": port, "name": "MoveEye Sim 3.111.0", "t": time.time() - age, "first": time.time() - 600,
                                    "count": 3, "via": via, "version": "3.111.0", "host_told": "PC"}

    def silent():
        SIM.update(ok=False, t=time.time() - 60)

    # Ausgang: der HP kommt über den Tunnel und ist in Gebrauch
    tunnel(True); CFG["sim_url"] = TU; TUN["prev_url"] = ""
    found(LAPTOP); found("127.0.0.1", 18765, via="scan")
    # 1. «Verwenden» Laptop
    st, j = post({"action": "use", "ip": LAPTOP, "port": 8765, "lang": "de"})
    ok(st == 200 and CFG["sim_url"] == f"http://{LAPTOP}:8765", f"Verwenden Laptop: sim_url {CFG['sim_url']} ({st})")
    ok(CFG["sim_pick_url"] == f"http://{LAPTOP}:8765" and (j.get("pick") or {}).get("url") == f"http://{LAPTOP}:8765", "«von Hand gewählt» gemerkt und gemeldet")
    # 2. Laptop 20 s stumm, Tunnel aktiv
    silent(); found(LAPTOP, age=20)
    ns["_TUN_RECLAIM"]["t"] = time.time() - 9
    ns["_tun_reclaim"]()
    ok(CFG["sim_url"] == f"http://{LAPTOP}:8765", "_tun_reclaim: bleibt beim Laptop (vorher: nach 8 s zurück zum Tunnel)")
    found(NEU)                                       # ein anderer meldet sich - sim_auto_adopt würde ihn nehmen
    ns["sim_auto_adopt"]()
    ok(CFG["sim_url"] == f"http://{LAPTOP}:8765", "sim_auto_adopt: bleibt beim Laptop")
    del SIMFOUND[f"{NEU}:8765"]
    # neuer Tunnel-Aufbau über einen echten Socket
    tunnel(False); TUN["pool"].clear()
    ns["tunnel_start"]()
    time.sleep(0.5)
    code = ns["tunnel_code"]()
    s_ = socket.create_connection(("127.0.0.1", ns["TUN_PORT"]), timeout=3)
    s_.sendall(f"MWTUN1 {code}\n".encode()); ans = s_.recv(3)
    time.sleep(0.3)
    ok(ans == b"OK\n" and ns["tunnel_active"](), f"Tunnel verbunden ({ans!r})")
    ok(CFG["sim_url"] == f"http://{LAPTOP}:8765", "Tunnel-Aufbau: bleibt beim Laptop (vorher: sofort Tunnel)")
    tunnel(True)
    ns["helper_tick"]()                              # der 10-s-Takt (ruft sim_pick_active + _tun_reclaim)
    ok(CFG["sim_url"] == f"http://{LAPTOP}:8765" and CFG["sim_pick_url"], "helper_tick nach 20 s: Wahl gilt weiter")
    # 3. 3+ Min. ganz weg
    found(LAPTOP, age=200); ns["SIMPICK"]["seen"] = time.time() - 200; CFG["sim_pick_t"] = time.time() - 400
    ns["_TUN_RECLAIM"]["t"] = time.time() - 9
    logs.clear()
    ns["_tun_reclaim"]()
    ok(not CFG["sim_pick_url"] and any("gone for 3 minutes" in x for x in logs), "3 Min. ganz weg: Wahl vorbei, Log-Eintrag")
    ok(CFG["sim_url"] == TU, "danach das alte Verhalten: zurück zum Tunnel")
    # 4. Freigeben
    found(LAPTOP); found(NEU, age=5); CFG["sim_pick_direct"] = f"http://{LAPTOP}:8765"
    st, j = post({"action": "status"})
    ok((j.get("pick") or {}).get("can_release") is True, "Tunnel in Gebrauch + anderer da: Freigeben möglich")
    st, j = post({"action": "release", "lang": "de"})
    ok(st == 200 and CFG["sim_url"] == f"http://{LAPTOP}:8765", f"Freigeben: sofort der zuletzt von Hand gewählte Laptop ({CFG['sim_url']})")
    ok(CFG["sim_pick_url"] == f"http://{LAPTOP}:8765" and ns["tunnel_active"](), "Freigeben = Wahl von Hand, Tunnel bleibt offen")
    CFG["sim_url"] = TU; CFG["sim_pick_direct"] = ""; CFG["sim_pick_url"] = ""
    post({"action": "release", "lang": "de"})
    ok(CFG["sim_url"] == f"http://{LAPTOP}:8765" or CFG["sim_url"] == f"http://{NEU}:8765", "ohne frühere Wahl: der mit der neuesten Meldung")
    ok(CFG["sim_url"] == f"http://{LAPTOP}:8765", "neueste Meldung = Laptop (0 s statt 5 s)")
    CFG["sim_url"] = TU; CFG["sim_pick_url"] = ""
    del SIMFOUND[f"{LAPTOP}:8765"]; del SIMFOUND[f"{NEU}:8765"]
    found(HP)                                         # der HP selbst (direkt) zählt nicht als «anderer»
    st, j = post({"action": "release", "lang": "de"})
    ok(st == 400 and CFG["sim_url"] == TU and j.get("error") == "kein anderer Simulator gefunden", f"kein anderer: abgelehnt ({st} {j.get('error')})")
    ok(ns["sim_pick_info"]()["can_release"] is False, "can_release falsch (Knopf grau)")
    # 5. Tunnel-Simulator wählen = Wahl von Hand
    st, j = post({"action": "use", "ip": "127.0.0.1", "port": 18765, "lang": "de"})
    ok(CFG["sim_url"] == TU and CFG["sim_pick_url"] == TU, "Tunnel verwenden = Wahl von Hand (Tunnel)")
    found(LAPTOP); silent(); tunnel(True)
    ns["sim_auto_adopt"]()
    ok(CFG["sim_url"] == TU, "sim_auto_adopt nimmt nicht den Laptop")
    # 6. Texte
    tr = ns["tr"]
    for L in ("de", "fr", "it", "rm", "en"):
        ok(all(tr(k, L) != k for k in ("si-title", "release-note")) and tr("chosen by hand", L), f"Texte {L}: {tr('si-title', L)} · {tr('chosen by hand', L)}")
    page = ns["SIM_PAGE"]
    ok('action: "release"' in page and '"si-title": "Try the simulator intern' in page, "Seite: Freigeben + si-title (en)")
    r = c.get("/sim", headers=auth, environ_base={"REMOTE_ADDR": "127.0.0.1"})
    ok(r.status_code == 200 and b"chosen by hand" in r.data, f"/sim ausgeliefert ({r.status_code})")
    s_.close()
    print("Sim-Wahl-Test OK" if not FEHLER else "FEHLER:\n  " + "\n  ".join(FEHLER), flush=True)
    sys.exit(1 if FEHLER else 0)


if __name__ == "__main__":
    main()
