#!/usr/bin/env python3
"""Test Dateimanager im Digitalen Rucksack (Teil 639zzzzzzzt) – ohne Kamera, ohne echten USB-Stick:

  A) im eigenen Prozess mit dem Flask-Testclient der gebauten Datei:
     Unterordner überall, Umbenennen (Datei / Ordner, Namenskonflikt «(2)», Programme, Chats), Verschieben (Dateien, Ordner mit
     Inhalt, nie in sich selbst, Ordner von MoveEye / «🤖 Claude» fest), «Für alle ⇄ Nur ich», Kopieren (gehört dem Kopierenden,
     Platz), Rechte (Familie eigene, fremde / private nur files_admin, Freund nur lesen, Kind nichts, Gast-Link nichts),
     Rückgängig (Verschieben, Umbenennen, Löschen, Sichtbarkeit), Papierkorb (Löschen = Papierkorb, auch das alte «delete»
     und Ordner als Gruppe, getrennt Für alle / privat, Wiederherstellen an den alten Ort mit «(2)», endgültig löschen,
     leeren nur Admin, nach 30 Tagen weg mit Protokoll – Uhr nachgestellt, Platz zählt), Pfad-Ausbruch (Namen mit ../,
     fremde Ordner-Namen, Nummern), ZIP (Rechte, Grenze, gestreamt, nur derselbe Benutzer, abgelaufen), Info.
  B) --browser: MoveEye ohne Fenster, Seite als iPhone (390 × 844, Touch) und PC: «☑ Auswählen», Leiste, Zielordner wählen,
     Verschieben + Rückgängig, Umbenennen, Papierkorb (× / ‹ Zurück sichtbar), Wiederherstellen, am PC Strg / Shift und
     Ziehen & Ablegen auf einen Ordner; keine JavaScript-Fehler; Bildschirmfotos.

  python3 werkzeuge/dateimanager_test.py [--datei X.py] [--browser] [--bilder ORDNER]
"""
import argparse
import base64
import glob
import io
import json
import os
import re
import subprocess
import sys
import tempfile
import time
import urllib.request
import zipfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
FEHLER = []
N = {"ok": 0}


def ok(cond, what):
    if cond:
        N["ok"] += 1
    else:
        FEHLER.append(what)
        print("  ✗ " + what, flush=True)


def neueste():
    return sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                  key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1]


def basic(user, pw):
    return {"Authorization": "Basic " + base64.b64encode(f"{user}:{pw}".encode()).decode()}


# ---------------------------------------------------------------------------------------------------------------------- A
def teil_a(datei):
    os.environ["MOTIONWATCH_HOME"] = tempfile.mkdtemp(prefix="mw_dm_home_")
    ns = {"__name__": "mw_dm_test", "__file__": os.path.abspath(datei)}
    exec(compile(open(datei, encoding="utf-8").read(), datei, "exec"), ns)
    CFG, TZ = ns["CFG"], ns["TZ"]
    GB = ns["TZ_GB"]
    root = tempfile.mkdtemp(prefix="mw_dm_root_")
    TZ["root_test"] = root
    ns["GAMESRV"]["port"] = 1
    CFG.update(https_extra=False, lang="de", tausch_on=True, tausch_guest=True, tausch_push=False, quiet_on=False)
    ns["tausch_disk_free"] = lambda p: 100 * GB
    logs = []
    base_log = ns["log_event"]
    ns["log_event"] = lambda kind, txt, *a, **k: (logs.append(txt), base_log(kind, txt, *a, **k))[1]
    ADMIN_PW = "Admin-Pass-123"
    assert ns["web_pw_set"](ADMIN_PW)[0]
    users = {"Anna": "family", "Carl": "family", "Bob": "friend", "Kim": "kid", "Cuz": "custom"}
    for n, r in users.items():
        okk, err = ns["users_action"]({"action": "add", "name": n, "password": n.lower() + "-pass-1", "role": r})
        assert okk, err
    ns["users_action"]({"action": "update", "name": "Cuz", "perms": ["files_admin"]})
    ws = ns["WebStream"](None)
    ws._serve = lambda app, ctx: None
    ws.start()
    c = ws.app.test_client(use_cookies=False)
    H = {n: basic(n, n.lower() + "-pass-1") for n in users}
    H["admin"] = basic("admin", ADMIN_PW)

    def api(who, d):
        r = c.post("/api/tausch", json=dict(d, lang="de"), headers=H[who])
        return r.status_code, (r.get_json(silent=True) or {})

    def lst(who, area="all", folder=""):
        r = c.get("/api/tausch?area=" + area + "&folder=" + urllib.request.quote(folder) + "&lang=de", headers=H[who])
        return r.get_json() or {}

    def up(who, name, data=b"hallo welt", area="all", folder=""):
        code, j = api(who, {"action": "start", "name": name, "size": len(data), "area": area, "folder": folder, "lastmod": time.time()})
        assert code == 200, (who, name, j)
        r = c.post(f"/api/tausch/chunk?id={j['id']}&off=0", data=data, headers=dict(H[who], **{"Content-Type": "application/octet-stream"}))
        assert r.status_code == 200, r.get_json()
        code, j = api(who, {"action": "finish", "id": j["id"]})
        assert code == 200, j
        return j["file"]["id"]

    F = lambda fid: TZ["files"].get(fid)
    print("A) Unterordner, Umbenennen, Namenskonflikt", flush=True)
    ok(api("Anna", {"action": "mkdir", "name": "Ferien"})[0] == 200, "Ordner anlegen")
    ok(api("Anna", {"action": "mkdir", "name": "Tag 1", "parent": "Ferien"})[0] == 200, "Unterordner in einem normalen Ordner (Familie)")
    ok(api("Anna", {"action": "mkdir", "name": "a › b", "parent": "Ferien"})[0] == 400, "«›» im Namen abgewiesen")
    ok(api("Bob", {"action": "mkdir", "name": "x", "parent": "Ferien"})[0] == 400, "Freund: kein Unterordner")
    ok(api("Anna", {"action": "mkdir", "name": "x", "parent": "../../etc"})[0] == 400, "Eltern-Ordner muss es geben")
    j = lst("Anna")
    ok([d["name"] for d in j["folders"] if not d["name"].startswith("🤖")] == ["Ferien"] and j.get("subdirs"), f"oben nur «Ferien» ({[d['name'] for d in j['folders']]})")
    j = lst("Anna", folder="Ferien")
    ok([d["name"] for d in j["folders"]] == ["Ferien › Tag 1"], f"in «Ferien» der Unterordner ({j.get('folders')})")
    a1 = up("Anna", "Bild.jpg", folder="Ferien › Tag 1")
    a2 = up("Anna", "Notiz.txt", folder="Ferien")
    c1 = up("Carl", "Carl.txt")
    ap = up("Anna", "Privat.txt", area="mine")
    code, j = api("Anna", {"action": "rename", "id": a2, "name": "Bild.jpg"})
    ok(code == 200 and F(a2)["name"] == "Bild.jpg" and F(a2)["kind"] == "image", f"umbenennen (anderer Ordner, keine Kollision) {j}")
    code, j = api("Anna", {"action": "move", "ids": [a2], "to": "Ferien › Tag 1"})
    ok(code == 200 and F(a2)["name"] == "Bild (2).jpg", f"Namenskonflikt beim Verschieben → «Bild (2).jpg» ({F(a2)['name']})")
    code, j = api("Anna", {"action": "rename", "id": a2, "name": "Bild.jpg"})
    ok(code == 200 and j["name"] == "Bild (2).jpg", "Umbenennen auf besetzten Namen → «(2)»")
    code, j = api("Anna", {"action": "rename", "id": a2, "name": "Plan.txt"})
    ok(code == 200 and j["undo"] == {"action": "rename", "id": a2, "name": "Bild (2).jpg"}, f"Umbenennen bringt Rückgängig {j.get('undo')}")
    ok(api("Anna", j["undo"])[0] == 200 and F(a2)["name"] == "Bild (2).jpg", "Rückgängig: Name zurück")
    ok(api("Anna", {"action": "rename", "id": a2, "name": "boese.exe"})[0] == 400, "Umbenennen in ein Programm abgewiesen")
    ok(api("Anna", {"action": "rename", "id": a2, "name": "x.chat"})[0] == 400, "keine Datei wird zum Chat")
    code, j = api("Anna", {"action": "rename", "id": a2, "name": "../../../etc/passwd"})
    ok(code == 200 and F(a2)["name"] == "passwd" and not os.path.exists(os.path.join(root, "..", "etc", "passwd.bin")), "Pfad im Namen → nur der letzte Teil")
    api("Anna", {"action": "rename", "id": a2, "name": "Bild (2).jpg"})
    ok(api("Carl", {"action": "rename", "id": a1, "name": "x.jpg"})[0] == 400, "Familie: fremde Datei nicht umbenennen")
    ok(api("Bob", {"action": "rename", "id": c1, "name": "x.txt"})[0] == 400, "Freund: nichts umbenennen")
    ok(api("Cuz", {"action": "rename", "id": c1, "name": "Carl 2.txt"})[0] == 200, "files_admin: fremde Datei umbenennen")
    ok(api("Carl", {"action": "rename", "id": ap, "name": "y.txt"})[0] == 400, "fremde private Datei: unbekannt")
    ok(api("Cuz", {"action": "rename", "id": ap, "name": "Privat 2.txt"})[0] == 200, "files_admin: private Datei umbenennen")
    ok(api("Kim", {"action": "rename", "id": c1, "name": "x"})[0] == 403, "Kind: gar nichts (403)")
    ok(api("Anna", {"action": "rename", "id": "0123456789abcdef", "name": "x"})[0] == 400, "unbekannte Nummer")
    ok(api("Anna", {"action": "rename", "id": "../f/" + a1, "name": "x"})[0] == 400, "Nummer mit Pfad abgewiesen")

    print("A) Ordner umbenennen / verschieben", flush=True)
    ok(api("Anna", {"action": "mkdir", "name": "Archiv"})[0] == 200, "zweiter Ordner")
    code, j = api("Anna", {"action": "move", "dirs": ["Ferien"], "to": "Ferien › Tag 1"})
    ok(code == 400 and "sich selbst" in j.get("error", ""), f"nie in sich selbst ({j.get('error')})")
    code, j = api("Anna", {"action": "move", "dirs": ["Ferien"], "to": "Ferien"})
    ok(code == 400, "auch nicht in sich direkt")
    code, j = api("Anna", {"action": "move", "dirs": ["Ferien"], "to": "Archiv"})
    ok(code == 200 and F(a1)["folder"] == "Archiv › Ferien › Tag 1" and any(x["name"] == "Archiv › Ferien › Tag 1" for x in TZ["folders"]),
       f"Ordner mit Inhalt verschoben ({F(a1)['folder']})")
    ok(api("Anna", j["undo"])[0] == 200 and F(a1)["folder"] == "Ferien › Tag 1" and not any(x["name"].startswith("Archiv › ") for x in TZ["folders"]),
       "Rückgängig: Ordner wieder an seinem Platz")
    code, j = api("Anna", {"action": "rename", "dir": "Ferien", "name": "Sommer"})
    ok(code == 200 and F(a1)["folder"] == "Sommer › Tag 1", f"Ordner umbenennen nimmt den Inhalt mit {j}")
    ok(api("Anna", j["undo"])[0] == 200 and F(a1)["folder"] == "Ferien › Tag 1", "Rückgängig: Ordnername zurück")
    ok(api("Anna", {"action": "rename", "dir": "Ferien", "name": "Archiv"})[0] == 200 and any(x["name"] == "Archiv (2)" for x in TZ["folders"]),
       "Ordner-Namenskonflikt → «Archiv (2)»")
    api("Anna", {"action": "rename", "dir": "Archiv (2)", "name": "Ferien"})
    ok(api("Carl", {"action": "rename", "dir": "Ferien", "name": "Carls"})[0] == 400, "Familie: fremden Ordner nicht umbenennen")
    up("Carl", "Carl im Archiv.txt", folder="Archiv")
    ok(api("Anna", {"action": "move", "dirs": ["Archiv"], "to": "Ferien"})[0] == 400, "eigener Ordner mit fremder Datei: nur files_admin")
    ok(api("Cuz", {"action": "move", "dirs": ["Archiv"], "to": "Ferien"})[0] == 200 and any(x["name"] == "Ferien › Archiv" for x in TZ["folders"]),
       "files_admin verschiebt jeden Ordner")
    api("Cuz", {"action": "move", "dirs": ["Ferien › Archiv"], "to": ""})
    ok(api("Anna", {"action": "move", "dirs": ["Ferien"], "to_area": "mine"})[0] == 400, "Ordner können nicht privat sein")
    ok(api("Anna", {"action": "move", "ids": [a1], "to": "gibt es nicht"})[0] == 400, "Ziel muss es geben")
    ok(api("Anna", {"action": "move", "ids": [a1], "to": "../../etc"})[0] == 400, "Ziel mit ../ → unbekannt")
    # Ordner von MoveEye
    TZ["folders"].append({"name": ns["UNT_FOLDER"], "by": "moveeye", "by_name": "MoveEye", "t": 0})
    ok(api("admin", {"action": "rename", "dir": ns["UNT_FOLDER"], "name": "X"})[0] == 400, "«Funde» behält seinen Namen")
    ok(api("admin", {"action": "move", "dirs": [ns["UNT_FOLDER"]], "to": "Ferien"})[0] == 400, "«Funde» behält seinen Ort")
    lst("admin")                                              # makes «🤖 Claude» (639zzzzk)
    CR = ns.get("CCF_ROOT")
    if CR:
        ok(any(x["name"] == CR for x in TZ["folders"]), "«🤖 Claude» da")
        ok(api("admin", {"action": "rename", "dir": CR, "name": "Robo"})[0] == 400, "«🤖 Claude» behält den Namen")
        code, j = api("Anna", {"action": "move", "ids": [a1], "to": CR})
        ok(code == 400 and "Besitzer" in j.get("error", ""), f"Familie: nichts nach «🤖 Claude» ({j.get('error')})")
        ok(api("Cuz", {"action": "move", "ids": [c1], "to": CR})[0] == 400, "files_admin: auch nicht (nur der Besitzer)")
        code, j = api("admin", {"action": "move", "ids": [c1], "to": CR})
        ok(code == 200 and F(c1)["folder"] == CR, "der Besitzer (Admin) darf")
        ok(api("Cuz", {"action": "move", "ids": [c1], "to": ""})[0] == 400, "aus «🤖 Claude» hinaus nur der Besitzer")
        api("admin", j["undo"])
        ok(api("admin", {"action": "rename", "dir": CR, "name": "x"})[0] == 400 and api("admin", {"action": "mkdir", "name": CR + " › y"})[0] == 400,
           "kein zweiter «🤖 Claude»-Pfad")

    print("A) Für alle ⇄ Nur ich, Kopieren", flush=True)
    code, j = api("Anna", {"action": "move", "ids": [a1], "to_area": "mine"})
    ok(code == 200 and F(a1)["area"] == "mine" and F(a1)["folder"] == "", "Datei → nur ich")
    ok(c.get(f"/tausch/dl/{a1}", headers=H["Carl"]).status_code == 404, "privat: Carl sieht sie nicht mehr")
    ok(api("Anna", j["undo"])[0] == 200 and F(a1)["area"] == "all" and F(a1)["folder"] == "Ferien › Tag 1", "Rückgängig: wieder für alle am alten Ort")
    ok(api("Carl", {"action": "move", "ids": [a1], "to_area": "mine"})[0] == 400, "fremde Datei nicht privat machen")
    used0 = lst("Carl")["quota"]["user_used"]
    code, j = api("Carl", {"action": "copy", "ids": [a1], "to_area": "mine"})
    cp = [m for m in TZ["files"].values() if m["owner"] == "carl" and m["area"] == "mine" and m["name"] == "Bild.jpg"]
    ok(code == 200 and j["n"] == 1 and cp and open(os.path.join(root, "f", cp[0]["id"] + ".bin"), "rb").read() == b"hallo welt",
       f"Carl kopiert Annas Datei zu sich: Kopie gehört Carl {j}")
    ok(lst("Carl")["quota"]["user_used"] == used0 + 10, "die Kopie zählt in Carls Platz")
    ok(api("Bob", {"action": "copy", "ids": [a1], "to_area": "mine"})[0] == 400, "Freund (ohne Hochladen) kopiert nicht")
    code, j = api("Anna", {"action": "copy", "dirs": ["Ferien"], "to": "Ferien › Tag 1"})
    ok(code == 400, "Ordner nicht in sich selbst kopieren")
    code, j = api("Anna", {"action": "copy", "dirs": ["Ferien"], "to": ""})
    ok(code == 200 and any(x["name"] == "Ferien (2) › Tag 1" for x in TZ["folders"]) and
       sum(1 for m in TZ["files"].values() if m.get("folder") == "Ferien (2) › Tag 1") == 2, f"Ordner kopiert als «Ferien (2)» {j}")
    CFG["tausch_user_gb"] = 0.000000001
    ok(api("Carl", {"action": "copy", "ids": [a1], "to_area": "mine"})[0] == 400, "Kopie über der Grenze des Benutzers abgewiesen")
    CFG["tausch_user_gb"] = 1.0

    print("A) Papierkorb", flush=True)
    code, j = api("Anna", {"action": "delete", "id": a2})                 # the old button: now into the trash
    ok(code == 200 and a2 not in TZ["files"] and a2 in TZ["trash"] and os.path.isfile(os.path.join(root, "papierkorb", a2 + ".bin"))
       and not os.path.exists(os.path.join(root, "f", a2 + ".bin")), "«Löschen» legt in den Papierkorb")
    ok(c.get(f"/tausch/dl/{a2}", headers=H["Anna"]).status_code == 404, "im Papierkorb: kein Download")
    q = lst("Anna")
    ok(q["trash"]["n"] >= 1 and q["quota"]["trash"] >= 10, f"Papierkorb in der Liste und im Platz {q.get('trash')} {q['quota'].get('trash')}")
    code, j = api("Anna", {"action": "trash", "ids": [ap]})
    ok(code == 200 and j["undo"]["ids"] == [ap], "private Datei in den Papierkorb")
    tl = lambda who: api(who, {"action": "trash_list"})[1]
    ok(any(x["id"] == ap and x["area"] == "mine" for x in tl("Anna")["items"]), "Anna sieht ihre private Datei im Papierkorb")
    ok(not any(x["id"] == ap for x in tl("Carl")["items"]), "Carl sieht Annas private Datei im Papierkorb nicht")
    ok(any(x["id"] == ap for x in tl("admin")["items"]), "Admin sieht alle")
    ok(any(x["id"] == a2 and not x["can"] for x in tl("Carl")["items"]), "Carl sieht «Für alle» im Papierkorb, darf es nicht wiederherstellen")
    ok(api("Carl", {"action": "untrash", "ids": [a2]})[0] == 400, "Carl stellt Annas Datei nicht wieder her")
    ok(api("Carl", {"action": "purge", "ids": [a2]})[0] == 400, "Carl löscht Annas Datei nicht endgültig")
    r_ = api("Anna", j["undo"])
    ok(r_[0] == 200 and F(ap) and F(ap)["area"] == "mine", f"Rückgängig: private Datei wieder da {r_}")
    up("Anna", "Bild (2).jpg", folder="Ferien › Tag 1")                  # the old name is taken meanwhile
    code, j = api("Anna", {"action": "untrash", "ids": [a2]})
    ok(code == 200 and F(a2)["folder"] == "Ferien › Tag 1" and F(a2)["name"] == "Bild (3).jpg", f"Wiederherstellen an den alten Ort mit «(3)» ({F(a2)})")
    ok(api("Anna", {"action": "trash", "dirs": ["Ferien"]})[0] == 400, "voller Ordner: nur Admin")
    code, j = api("admin", {"action": "trash", "dirs": ["Ferien"]})
    n_in = sum(1 for m in TZ["trash"].values() if m["trash"].get("grp") in j.get("undo", {}).get("grps", []))
    ok(code == 200 and not any(x["name"].startswith("Ferien") and not x["name"].startswith("Ferien (2)") for x in TZ["folders"]) and n_in >= 3,
       f"Ordner mit Unterordnern als Ganzes in den Papierkorb ({n_in} Dateien)")
    g = tl("Anna")["groups"]
    ok(any(x["name"] == "Ferien" and x["n"] == n_in and not x["can"] for x in g), f"Gruppe sichtbar, Anna darf sie nicht wiederherstellen {g}")
    ok(api("Anna", {"action": "mkdir", "name": "Ferien"})[0] == 200, "neuer Ordner mit demselben Namen")
    code, j2 = api("admin", {"action": "untrash", "grps": j["undo"]["grps"]})
    ok(code == 200 and any(x["name"] == "Ferien (2) › Tag 1" for x in TZ["folders"]) is True and F(a1) and F(a1)["folder"].endswith("› Tag 1") and
       F(a1)["folder"] != "Ferien › Tag 1", f"Gruppe wiederhergestellt als «… (n)» ({F(a1) and F(a1)['folder']})")
    gone_dir = F(a1)["folder"].split(" › ")[0]
    ok(api("Anna", {"action": "trash", "ids": [a1]})[0] == 200, "Anna legt eigene Datei in den Papierkorb")
    ok(api("Anna", {"action": "purge", "ids": [a1]})[0] == 200 and a1 not in TZ["trash"] and not os.path.exists(os.path.join(root, "papierkorb", a1 + ".bin")),
       "eigene Datei endgültig löschen")
    ok(api("Anna", {"action": "empty"})[0] == 400, "leeren nur Admin")
    # expiry: the clock 31 days ahead
    b3 = up("Anna", "alt.txt")
    api("Anna", {"action": "trash", "ids": [b3]})
    TZ["dm_now_off"] = 31 * 86400.0
    TZ["dm_exp_t"] = 0.0
    lst("Anna")
    ok(b3 not in TZ["trash"] and not os.path.exists(os.path.join(root, "papierkorb", b3 + ".bin")), "nach 30 Tagen automatisch weg")
    ok(any("«alt.txt» removed from the trash after 30 days" in x for x in logs), "im Protokoll")
    TZ["dm_now_off"] = 0.0
    b4 = up("Carl", "weg.txt")
    api("Carl", {"action": "trash", "ids": [b4]})
    code, j = api("admin", {"action": "empty"})
    ok(code == 200 and not TZ["trash"] and not [x for x in os.listdir(os.path.join(root, "papierkorb")) if x.endswith(".bin")], "Admin leert den Papierkorb")
    ok(api("Anna", {"action": "untrash", "ids": [b4]})[0] == 400, "weg ist weg")

    print("A) ZIP, Info, Gast", flush=True)
    z1 = up("Anna", "z1.txt", b"eins", folder=gone_dir)
    z2 = up("Carl", "z1.txt", b"zwei")
    code, j = api("Anna", {"action": "zip", "ids": [z2], "dirs": [gone_dir]})
    ok(code == 200 and j["url"].startswith("/tausch/zip/"), f"ZIP vorbereitet {j}")
    r = c.get(j["url"], headers=H["Anna"])
    zf = zipfile.ZipFile(io.BytesIO(r.get_data()))
    names = zf.namelist()
    ok(r.status_code == 200 and r.headers.get("Content-Type") == "application/zip" and "attachment" in r.headers.get("Content-Disposition", "")
       and r.headers.get("X-Content-Type-Options") == "nosniff", f"ZIP-Kopfzeilen {dict(r.headers)}")
    ok("z1.txt" in names and gone_dir + "/z1.txt" in names and zf.read(gone_dir + "/z1.txt") == b"eins" and zf.read("z1.txt") == b"zwei"
       and gone_dir + "/Tag 1/" in names, f"ZIP-Inhalt mit Ordnern {names}")
    ok(all(not n.startswith("/") and ".." not in n.split("/") for n in names), "ZIP: keine Pfade nach aussen")
    ok(c.get(j["url"], headers=H["Carl"]).status_code == 404, "ZIP-Adresse nur für denselben Benutzer")
    ok(c.get("/tausch/zip/x" + j["url"][-5:], headers=H["Anna"]).status_code == 404, "unbekannte ZIP-Adresse")
    ok(api("Kim", {"action": "zip", "ids": [z2]})[0] == 403, "Kind: kein ZIP")
    ok(api("Anna", {"action": "zip", "ids": [ap]})[0] == 200 and api("Carl", {"action": "zip", "ids": [ap]})[0] == 400, "ZIP privat: nur die Besitzerin")
    old = ns["DM_ZIP_MAX"]; ns["DM_ZIP_MAX"] = 3
    ok(api("Anna", {"action": "zip", "ids": [z2]})[0] == 400, "ZIP über der Grenze abgewiesen")
    ns["DM_ZIP_MAX"] = old
    TZ["dm_zip"][j["url"].rsplit("/", 1)[1]]["t"] -= 3600
    ok(c.get(j["url"], headers=H["Anna"]).status_code == 404, "ZIP-Adresse läuft ab")
    code, j = api("Carl", {"action": "info", "id": z1})
    ok(code == 200 and j["by"] == "Anna" and j["size"] == 4 and j["area"] == "all" and not j["mv"] and j["dl"], f"Info {j}")
    code, j = api("Anna", {"action": "info", "dir": gone_dir})
    ok(code == 200 and j["dir"] and j["n"] >= 3 and j["subs"] == 1, f"Info Ordner {j}")
    ok(api("Carl", {"action": "info", "id": ap})[0] == 400, "Info privat: nur Besitzer / Admin")
    ok(c.post("/api/tausch", json={"action": "move", "ids": [z1], "to_area": "mine"}).status_code == 401, "ohne Anmeldung: 401")
    r = c.post("/api/tausch", json={"action": "trash", "ids": [z1]}, headers=dict(H["Anna"], Origin="https://evil.example"))
    ok(r.status_code == 403, "fremde Origin abgewiesen")
    r = c.post("/api/guest", json={"action": "create", "hours": 1}, headers=H["admin"])
    gp = (c.get("/api/guest", headers=H["admin"]).get_json() or {}).get("path", "")
    if gp:
        ok(c.post(gp + "/tausch/list", json={"action": "trash", "ids": [z1]}).status_code in (404, 405), "Gast: keine Aktionen")
        ok(c.get(gp + "/tausch/zip/abc").status_code in (401, 404), "Gast: kein ZIP")
    ok(z1 in TZ["files"], "Gast hat nichts verändert")
    # the page has the script once, without placeholders
    pg = c.get("/tausch", headers=H["Anna"]).get_data(as_text=True)
    ok(pg.count("window.TZFM = {") == 1 and "/*DMDE*/" not in pg and "/*DMCSS*/" not in pg and '"Papierkorb"' in pg, "Seite mit Dateimanager")
    hp = c.get("/help", headers=H["Anna"]).get_data(as_text=True)
    ok("Dateimanager:" in hp and "🗑 Papierkorb:" in hp, "Anleitung DE")
    for L in ("fr", "it", "rm"):
        ok(all(k in ns["TRX"][L] for k in ns["_HX_DM"]), f"Texte {L}")


# ---------------------------------------------------------------------------------------------------------------------- B
def teil_b(datei, bilder):
    from playwright.sync_api import sync_playwright
    tmp = tempfile.mkdtemp(prefix="mw_dm_b_")
    cfg = os.path.join(tmp, "mw"); os.makedirs(cfg)
    st = {"source": "sim:0", "sim_on": False, "sim_url": "http://127.0.0.1:9", "sim_auto": False, "sim_autostart": False, "sim_autostart_v2": False,
          "sim_autoupd": False, "update_url": "", "lang": "de", "desktop_notice": False, "setup_done": True, "https_extra": False, "theme": "dark",
          "tausch_free_gb": 0.5}
    json.dump({"cfg": st}, open(os.path.join(cfg, "motionwatch_settings.json"), "w"))
    import socket
    with socket.socket() as sk:
        sk.bind(("127.0.0.1", 0)); port = sk.getsockname()[1]
    PW = "Dm-" + os.urandom(4).hex()
    logf = open(os.path.join(tmp, "log.txt"), "w")
    p = subprocess.Popen([sys.executable, datei, "--headless", "--port", str(port), "--bind", "127.0.0.1", "--config", cfg, "--web-password", PW],
                         stdout=logf, stderr=subprocess.STDOUT, cwd=tmp)
    base = f"http://127.0.0.1:{port}"
    op = urllib.request.build_opener(urllib.request.ProxyHandler({}))

    def req(path, data=None, user=("admin", PW), raw=None, ctype="application/json"):
        r = urllib.request.Request(base + path, data=raw if raw is not None else (json.dumps(data).encode() if data is not None else None),
                                   headers=dict(basic(*user), **{"Content-Type": ctype}))
        try:
            with op.open(r, timeout=30) as x:
                return x.status, x.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    try:
        for _i in range(240):
            if p.poll() is not None:
                sys.exit("MoveEye beendet:\n" + open(os.path.join(tmp, "log.txt")).read()[-3000:])
            try:
                if req("/manifest.webmanifest")[0] == 200:
                    break
            except Exception:
                pass
            time.sleep(1)
        req("/api/users", {"action": "add", "name": "Anna", "password": "anna-pass-1", "role": "family"})
        A = ("Anna", "anna-pass-1")

        def up(name, data, folder=""):
            c, b = req("/api/tausch", {"action": "start", "name": name, "size": len(data), "area": "all", "folder": folder}, A)
            j = json.loads(b)
            req(f"/api/tausch/chunk?id={j['id']}&off=0", raw=data, user=A, ctype="application/octet-stream")
            return json.loads(req("/api/tausch", {"action": "finish", "id": j["id"]}, A)[1])["file"]
        req("/api/tausch", {"action": "mkdir", "name": "Ferien"}, A)
        req("/api/tausch", {"action": "mkdir", "name": "Archiv"}, A)
        for i in range(4):
            up(f"Notiz_{i + 1}.txt", f"Notiz {i + 1}".encode())
        os.makedirs(bilder, exist_ok=True)
        lst = lambda folder="": json.loads(req("/api/tausch?area=all&folder=" + urllib.request.quote(folder), user=A)[1])
        with sync_playwright() as pw:
            br = pw.chromium.launch()
            for name, vp_, mob in (("iphone", {"width": 390, "height": 844}, True), ("desktop", {"width": 1366, "height": 900}, False)):
                ctx = br.new_context(viewport=vp_, is_mobile=mob, has_touch=mob, device_scale_factor=2 if mob else 1,
                                     http_credentials={"username": "Anna", "password": "anna-pass-1"}, locale="de-CH")
                ctx.add_init_script("try{localStorage.setItem('mw-lang','de');localStorage.setItem('mw-theme','dark')}catch(e){}")
                pg = ctx.new_page(); errs = []
                pg.on("pageerror", lambda e: errs.append(str(e)[:200]))
                pg.goto(base + "/tausch#dateien")
                try:
                    pg.wait_for_selector("#dm-selb", timeout=30000)
                except Exception:
                    pg.screenshot(path=os.path.join(bilder, f"dm_FEHLER_{name}.png"), full_page=True)
                    raise SystemExit(f"{name}: kein «Auswählen»: {errs} · " + open(os.path.join(tmp, "log.txt")).read()[-2000:])
                pg.wait_for_timeout(500)
                ok(pg.locator("#dm-selb").is_visible() and pg.locator("#dm-trashb").is_visible(), f"{name}: «☑ Auswählen» und 🗑 sichtbar")
                # select two files with the mode
                pg.click("#dm-selb")
                pg.locator(".tz-it", has_text="Notiz_1.txt").click(); pg.locator(".tz-it", has_text="Notiz_2.txt").click()
                ok(pg.locator("#dm-bar").is_visible() and "2 ausgewählt" in pg.inner_text("#dm-bar"), f"{name}: Leiste «2 ausgewählt»")
                box = pg.locator("#dm-bar").bounding_box()
                ok(box and box["y"] + box["height"] <= vp_["height"] + 1 and box["width"] <= vp_["width"] + 1, f"{name}: Leiste passt in den Bildschirm {box}")
                for b in ("#dm-mv", "#dm-cp", "#dm-rm", "#dm-vis", "#dm-zip"):
                    ok(pg.locator(b).is_enabled() and pg.locator(b).is_visible(), f"{name}: {b} bereit")
                ok(pg.locator("#dm-rn").is_disabled(), f"{name}: Umbenennen nur bei einem")
                pg.screenshot(path=os.path.join(bilder, f"dm_auswahl_{name}.png"))
                # move to «Ferien» through the target sheet
                pg.click("#dm-mv"); pg.wait_for_selector(".dm-sh .dm-tree")
                ok(pg.locator(".dm-sh .dm-x").is_visible() and pg.locator(".dm-sh .dm-back").is_visible(), f"{name}: Blatt mit × und ‹ Zurück")
                pg.screenshot(path=os.path.join(bilder, f"dm_ziel_{name}.png"))
                pg.locator(".dm-tree button", has_text="Ferien").click(); pg.click(".dm-sh .dm-ok")
                pg.wait_for_selector("#dm-undo"); pg.wait_for_timeout(600)
                ok("verschoben" in pg.inner_text("#dm-undo"), f"{name}: Hinweis-Leiste mit Rückgängig")
                ok(len(lst("Ferien")["files"]) == 2, f"{name}: 2 Dateien in «Ferien»")
                pg.screenshot(path=os.path.join(bilder, f"dm_rueckgaengig_{name}.png"))
                pg.locator("#dm-undo button", has_text="Rückgängig").click(); pg.wait_for_timeout(1200)
                ok(len(lst("Ferien")["files"]) == 0 and len(lst()["files"]) == 4, f"{name}: Rückgängig holt sie zurück")
                # rename one
                pg.click("#dm-selb"); pg.locator(".tz-it", has_text="Notiz_3.txt" if mob else "Notiz_2.txt").click(); pg.click("#dm-rn")
                pg.wait_for_selector("#dm-name"); pg.fill("#dm-name", f"Umbenannt_{name}.txt"); pg.click(".dm-sh .dm-ok")
                pg.wait_for_selector(f".tz-it:has-text('Umbenannt_{name}.txt')", timeout=8000)
                ok(True, f"{name}: umbenannt")
                # delete -> trash -> restore
                pg.click("#dm-selb"); pg.locator(".tz-it", has_text=f"Umbenannt_{name}.txt").click(); pg.click("#dm-rm")
                pg.wait_for_selector("#dm-undo"); pg.wait_for_timeout(800)
                ok(not any(f["name"] == f"Umbenannt_{name}.txt" for f in lst()["files"]), f"{name}: in den Papierkorb")
                pg.click("#dm-trashb"); pg.wait_for_selector("#dm-trash .dm-row")
                ok(pg.locator("#dm-trash .dm-x").is_visible() and pg.locator("#dm-trash .dm-back").is_visible(), f"{name}: Papierkorb mit × und ‹ Zurück")
                pg.screenshot(path=os.path.join(bilder, f"dm_papierkorb_{name}.png"))
                pg.locator("#dm-trash .dm-row", has_text=f"Umbenannt_{name}.txt").locator(".dm-res").click(); pg.wait_for_timeout(1200)
                ok(any(f["name"] == f"Umbenannt_{name}.txt" for f in lst()["files"]), f"{name}: wiederhergestellt")
                pg.locator("#dm-trash .dm-x").click(); pg.wait_for_timeout(300)
                ok(pg.locator("#dm-trash").count() == 0, f"{name}: × schliesst")
                if mob:
                    # long press selects
                    pg.locator(".tz-it", has_text="Notiz_4.txt").scroll_into_view_if_needed()
                    t_ = pg.locator(".tz-it", has_text="Notiz_4.txt").bounding_box()
                    pg.evaluate("""([x, y]) => { const el = document.elementFromPoint(x, y).closest('.tz-it');
                        el.dispatchEvent(new TouchEvent('touchstart', {bubbles: true, touches: [new Touch({identifier: 1, target: el, clientX: x, clientY: y})]})); }""",
                                [t_["x"] + 20, t_["y"] + 20])
                    pg.wait_for_timeout(800)
                    ok(pg.locator("#dm-bar").is_visible() and "1 ausgewählt" in pg.inner_text("#dm-bar"), f"{name}: lange drücken wählt aus")
                    pg.click("#dm-cancel")
                else:
                    # Ctrl and Shift, info, drag & drop onto a folder
                    pg.locator(".tz-it", has_text="Notiz_1.txt").click(modifiers=["Control"])
                    ok(pg.locator("#dm-bar").is_visible() and "1 ausgewählt" in pg.inner_text("#dm-bar"), f"{name}: Strg-Klick wählt aus")
                    pg.locator(".tz-it", has_text="Notiz_4.txt").click(modifiers=["Shift"])
                    n_sel = int(re.findall(r"\d+", pg.inner_text("#dm-bar .hd b"))[0])
                    want = pg.evaluate("""() => { const k = [...document.querySelectorAll('#tz-grid [data-dmk]')].map(x => x.querySelector('.nm').textContent);
                        const a = k.indexOf('Notiz_1.txt'), b = k.indexOf('Notiz_4.txt'); return Math.abs(a - b) + 1; }""")
                    ok(n_sel == want and want >= 2, f"{name}: Shift wählt einen Bereich ({n_sel} von {want})")
                    pg.click("#dm-cancel")
                    pg.locator(".tz-it", has_text="Notiz_4.txt").click(modifiers=["Control"]); pg.click("#dm-inf")
                    pg.wait_for_selector(".dm-sh .dm-kv"); ok("Anna" in pg.inner_text(".dm-sh .dm-kv") or "du" in pg.inner_text(".dm-sh .dm-kv"), f"{name}: Info")
                    pg.screenshot(path=os.path.join(bilder, f"dm_info_{name}.png"))
                    pg.locator(".dm-sh .dm-x").click(); pg.click("#dm-cancel")
                    pg.locator(".tz-it", has_text="Notiz_4.txt").drag_to(pg.locator(".tz-it.tz-dir", has_text="Archiv"))
                    pg.wait_for_selector("#dm-undo", timeout=8000); pg.wait_for_timeout(800)
                    ok(any(f["name"] == "Notiz_4.txt" for f in lst("Archiv")["files"]), f"{name}: Ziehen & Ablegen auf einen Ordner")
                    pg.locator(".tz-it.tz-dir", has_text="Archiv").click(); pg.wait_for_selector("#tz-crumb a"); pg.wait_for_timeout(600)
                    pg.locator(".tz-it", has_text="Notiz_4.txt").drag_to(pg.locator("#tz-crumb a").first)
                    pg.wait_for_timeout(1500)
                    ok(any(f["name"] == "Notiz_4.txt" for f in lst()["files"]), f"{name}: Ziehen auf die Pfadleiste")
                    pg.screenshot(path=os.path.join(bilder, f"dm_pc.png"), full_page=True)
                ok(not errs, f"{name}: keine JavaScript-Fehler {errs}")
                ctx.close()
            br.close()
    finally:
        p.terminate()
        try:
            p.wait(20)
        except Exception:
            p.kill()


def main():
    ap = argparse.ArgumentParser(description="Test Dateimanager im Rucksack (639zzzzzzzt)")
    ap.add_argument("--datei", default="")
    ap.add_argument("--browser", action="store_true")
    ap.add_argument("--nur-browser", action="store_true")
    ap.add_argument("--bilder", default=os.path.join(tempfile.gettempdir(), "dateimanager_bilder"))
    a = ap.parse_args()
    datei = a.datei or neueste()
    t0 = time.time()
    if not a.nur_browser:
        teil_a(datei)
    if a.browser or a.nur_browser:
        print("B) Browser -> " + a.bilder, flush=True)
        teil_b(datei, a.bilder)
    print(f"{N['ok']} Prüfungen ok, {len(FEHLER)} Fehler ({time.time() - t0:.0f} s)")
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
