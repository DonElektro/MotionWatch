#!/usr/bin/env python3
"""Test Unterordner in «🤖 Claude» (Teil 639zzzzk_claude_werkzeuge + 639zzc): Claude legt Unterordner an (backpack_mkdir), listet,
liest und schreibt darin, Code-Ergebnisse in einen Unterordner (backpack_output_folder); der Besitzer legt im Rucksack Unterordner an
(nur in «🤖 Claude», nur Administrator); Pfad-Ausbruch, zu tief, fremde Ordner abgelehnt; Unterordner erscheinen nur im Eltern-Ordner;
ein Ordner mit Unterordnern wird nicht gelöscht. Ohne Cloud, im eigenen Prozess.

  python3 werkzeuge/claude_ordner_test.py [--datei X.py]
"""
import argparse
import glob
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile

HIER = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(HIER)
sys.path.insert(0, HIER)
import ki_test as K  # noqa: E402

FEHLER = K.FEHLER
ok = K.ok

TEIL = r'''
import json, os, sys
sys.path.insert(0, os.environ["KI_HIER"])
import ki_test as K
src = open(sys.argv[1], encoding="utf-8").read()
i = src.rfind('\nif __name__ == "__main__":')
ns = {"__name__": "mw_ccf_ordner", "__file__": os.path.abspath(sys.argv[1])}
exec(compile(src[:i], sys.argv[1], "exec"), ns)
ok = K.ok
C, TZ = ns["CFG"], ns["TZ"]
C.update(lang="de", tausch_on=True, claude_files_on=True, claude_code_on=True, blinki_cloud_fmt="anthropic")
ns["tausch_rate"] = lambda *a, **k: True
R = "🤖 Claude"; S = " › "
admin = {"key": "admin", "name": "Admin", "admin": True, "perms": set(ns["TZ_PERMS"]), "is_admin": True}
user = {"key": "u1", "name": "Gast", "admin": False, "perms": set(ns["TZ_PERMS"]), "is_admin": False}
names = lambda: {x["name"] for x in TZ["folders"]}
ns["tausch_list"](admin, "all", "", "de")
ok(R in names(), "Ordner «🤖 Claude» ab Werk")
ok(ns["tausch_mkdir"](admin, "Familie", "de")[0] and ns["tausch_create"](admin, {"name": "geheim.txt", "text": "GEHEIM-FAMILIE", "folder": "Familie"}, "text", "de")[0], "anderer Ordner mit Datei")
# ---- Claude: subfolders by tool
j = {"cid": "t1", "lang": "de"}
run = lambda n, a: ns["ccf_run_tool"](j, n, a, "anthropic")
tn = [t["name"] for t in ns["ccf_tool_defs"]("anthropic")]
ok("backpack_mkdir" in tn and "backpack_output_folder" in tn and "backpack_move" in tn and "backpack_delete" in tn and not any("empty" in x for x in tn) and "knowledge_search" in tn and "moveeye_info" not in tn, "Werkzeuge: mkdir, Ausgabe-Ordner, verschieben, löschen (kein Leeren), knowledge_search (früher moveeye_info): %s" % tn)
out, err = run("backpack_mkdir", {"path": "projekte/2026/januar"})
ok(not err and R + S + "projekte" + S + "2026" + S + "januar" in names(), "Claude legt «projekte/2026/januar» an (mit Eltern): %s" % out)
ok(j["acts"][-1]["op"] == "mkdir" and j["acts"][-1]["ok"], "Zeile im Chat (mkdir)")
out, err = run("backpack_mkdir", {"path": "projekte/2026"})
ok(not err, "vorhandener Ordner: kein Fehler")
out, err = run("backpack_write", {"path": "projekte/2026/januar/plan.md", "content": "# Plan\n"})
ok(not err and "Created" in out, "neue Datei im Unterordner")
out, err = run("backpack_read", {"path": "projekte/2026/januar/plan.md"})
ok(not err and "# Plan" in out, "lesen im Unterordner")
out, err = run("backpack_list", {"path": "projekte"})
ok(not err and "2026/" in out and "januar" not in out, "auflisten: nur direkte Unterordner: %r" % out)
out, err = run("backpack_list", {"path": "projekte/2026/januar"})
ok(not err and "plan.md" in out, "auflisten tief unten")
out, err = run("backpack_write", {"path": "projekte/blinky-v2.svg", "content": "<svg xmlns='http://www.w3.org/2000/svg'/>"})
ok(not err, "SVG anlegen: %s" % out)
out, err = run("backpack_read", {"path": "projekte/blinky-v2.svg"})
ok(not err and "<svg" in out, "SVG lesen (als Text): %s" % out[:60])
out, err = run("backpack_write", {"path": "daten.json", "content": "{}"})
ok(not err, "JSON anlegen")
out, err = run("backpack_read", {"path": "gibtsnicht.md"})
ok(err and j["acts"][-1]["msg"] == "No such file in «🤖 Claude».", "Meldung im Chat als fester Text (übersetzbar): %s" % j["acts"][-1]["msg"])
ok(all(ns["TRX"][L].get(j["acts"][-1]["msg"]) for L in ("fr", "it", "rm")) and ns["DE"].get("This file type cannot be read (text, PDF and pictures only).") , "Meldungen übersetzt")
# ---- refused paths
bad = ["../Familie", "/etc", "a/../../Familie", "projekte/../../x", "C:/x", "a\\b", "a/./b", "x" + S + "y",
       "/".join("d%d" % k for k in range(9))]
res = [run("backpack_mkdir", {"path": p}) for p in bad]
ok(all(e for _o, e in res), "Pfad-Ausbruch / zu tief / ungültig abgelehnt: %s" % [o[:30] for o, e in res if not e])
ok(not any(n.startswith("Familie" + S) or n in ("x", "d0") for n in names()) and not any(n.startswith(R + S + "d0") for n in names()), "nichts ausserhalb angelegt")
out, err = run("backpack_read", {"path": "Familie/geheim.txt"})
ok(err and "GEHEIM" not in out, "fremder Ordner nicht lesbar")
ok(run("backpack_mkdir", {"path": "/".join("e%d" % k for k in range(8))})[1] is False, "8 Ebenen erlaubt")
# ---- code results into a subfolder
out, err = run("backpack_output_folder", {"path": "ergebnisse"})
ok(not err and j["_outdir"] == ["ergebnisse"], "Ausgabe-Ordner gewählt")
o2, e2 = run("backpack_output_folder", {"path": "../Familie"})
ok(e2 and j["_outdir"] == ["ergebnisse"], "Ausgabe-Ordner ausserhalb abgelehnt")
r = ns["ccf_save_bytes"]("tabelle.csv", b"a,b\n1,2\n", dirs=j["_outdir"])
ok(r[0] and r[2]["path"] == "ergebnisse/tabelle.csv" and any(m["folder"] == R + S + "ergebnisse" and m["name"] == "tabelle.csv" for m in TZ["files"].values()), "Code-Ergebnis im Unterordner: %s" % (r,))
# ---- the owner in the backpack
ok(ns["tausch_mkdir"](admin, "Fotos", "de", parent=R)[0] and R + S + "Fotos" in names(), "Besitzer: Unterordner in «🤖 Claude»")
ok(ns["tausch_mkdir"](admin, "Tief", "de", parent=R + S + "Fotos")[0] and R + S + "Fotos" + S + "Tief" in names(), "Besitzer: Unterordner im Unterordner")
ok(ns["tausch_mkdir"](admin, "x", "de", parent="Familie")[0] and "Familie" + S + "x" in names() and not ns["ccf_is_mine"]("Familie" + S + "x"),
   "Unterordner auch in anderen Ordnern (Dateimanager 639zzzzzzzt), dort nicht im Bereich von Claude")
ok(not ns["tausch_mkdir"](user, "y", "de", parent=R)[0], "Nicht-Administrator: kein Unterordner in «🤖 Claude»")
ok(not ns["tausch_mkdir"](admin, "z", "de", parent=R + S + "gibtsnicht")[0], "Eltern-Ordner fehlt: abgelehnt")
ok(not ns["tausch_mkdir"](admin, R + S + "trick", "de")[0] and not ns["tausch_mkdir"](admin, "a › b", "de")[0], "oben: Name mit «›» abgelehnt")
ok(not ns["tausch_mkdir"](admin, "..", "de", parent=R)[0], "Name «..» abgelehnt")
top = ns["tausch_list"](admin, "all", "", "de")
tf = [f["name"] for f in top["folders"]]
ok(R in tf and "Familie" in tf and not any(n.startswith(R + S) for n in tf), "oben nur «🤖 Claude», keine Unterordner: %s" % tf)
ok(next(f for f in top["folders"] if f["name"] == R)["rm"] is False, "«🤖 Claude» mit Unterordnern: kein Löschknopf")
inn = ns["tausch_list"](admin, "all", R, "de")
ok(sorted(f["name"] for f in inn["folders"]) == sorted([R + S + "Fotos", R + S + "e0", R + S + "ergebnisse", R + S + "projekte", R + S + "📏 Regeln", R + S + "🧠 Erinnerungen"]), "in «🤖 Claude»: direkte Unterordner %s" % [f["name"] for f in inn["folders"]])
ok(not ns["tausch_rmdir"](admin, R + S + "projekte", True, "de")[0] and R + S + "projekte" + S + "2026" in names(), "Ordner mit Unterordnern: nicht gelöscht")
ok(ns["tausch_rmdir"](admin, R + S + "Fotos" + S + "Tief", False, "de")[0], "leerer Unterordner: Besitzer darf löschen")
# ---- move / delete (after «So sei es» - here the functions directly), the trash
ok(ns["ccf_plan_delete"]("projekte")[0] is False and ns["ccf_plan_delete"]("projekte/2026/januar/plan.md")[0], "voller Ordner nie, Datei ja")
ok(ns["ccf_do_delete"]("projekte/2026/januar/plan.md")[0] and ns["ccf_do_delete"]("projekte/2026/januar")[0] and R + S + "projekte" + S + "2026" + S + "januar" not in names(),
   "Datei in den Papierkorb, danach leeren Ordner gelöscht")
ok(ns["ccf_write"]("plan.md", "zwei")[0] and ns["ccf_do_delete"]("plan.md")[0], "zweite Datei gleichen Namens gelöscht")
tr_ = sorted(m["name"] for m in TZ["files"].values() if m["folder"] == R + S + "🗑")
ok(len(tr_) == 2 and "plan.md" in tr_ and len(set(tr_)) == 2, "Namenskonflikt im Papierkorb gelöst: %s" % tr_)
ok(ns["ccf_do_move"]("🗑/plan.md", "zurueck/plan.md")[0] and any(m["folder"] == R + S + "zurueck" and m["name"] == "plan.md" for m in TZ["files"].values()), "aus dem Papierkorb zurückgeholt")
ok(not ns["ccf_plan_delete"]("🗑/" + [x for x in tr_ if x != "plan.md"][0])[0] and not ns["ccf_plan_delete"]("🗑")[0] and not ns["ccf_plan_move"]("zurueck/plan.md", "🗑/plan.md")[0],
   "Papierkorb: nichts löschen, nicht löschen, nicht hineinschieben")
ok(not ns["ccf_plan_move"]("zurueck/plan.md", "../Familie/plan.md")[0] and not ns["ccf_plan_move"]("zurueck/plan.md", "x.sh")[0] and not ns["ccf_plan_move"]("../Familie/geheim.txt", "g.txt")[0],
   "verschieben: Ausbruch / Skript / fremder Ordner abgelehnt")
ok(ns["tausch_rmdir"](admin, R + S + "🗑", True, "de")[0] and not any(m["folder"] == R + S + "🗑" for m in TZ["files"].values()), "Besitzer leert den Papierkorb im Rucksack")
# ---- SVG in the backpack: as a picture with a strict CSP
m = next(m for m in TZ["files"].values() if m["name"] == "blinky-v2.svg")
ok(ns["tausch_public"](m, admin).get("svg") is True and "sandbox" in ns["TZ_SVG_CSP"] and "script" not in ns["TZ_SVG_CSP"], "SVG: Vorschau als Bild, CSP ohne Skripte")
print("RESULT " + json.dumps(K.FEHLER))
'''


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--datei", default="")
    a = ap.parse_args()
    datei = os.path.abspath(a.datei or sorted(glob.glob(os.path.join(REPO, "webcam_bewegung_*.py")),
                                               key=lambda p: [int(x) for x in re.findall(r"\d+", os.path.basename(p))])[-1])
    print("Claude: Unterordner · " + os.path.basename(datei), flush=True)
    tmp = tempfile.mkdtemp(prefix="mw_ccford_")
    try:
        env = dict(K.env_for(tmp, os.path.join(tmp, "home")), KI_HIER=HIER, KI_TMP=tmp)
        p = subprocess.run([sys.executable, "-c", TEIL, datei], capture_output=True, text=True, env=env, cwd=tmp, timeout=600)
        print("\n".join(x for x in p.stdout.splitlines() if x.startswith("  ")), flush=True)
        m = re.search(r"^RESULT (.*)$", p.stdout, re.M)
        if not m:
            FEHLER.append("abgebrochen")
            print((p.stderr or "")[-4000:])
        else:
            FEHLER.extend(json.loads(m.group(1)))
    finally:
        shutil.rmtree(tmp, ignore_errors=True)
    print("Claude: Unterordner: " + ("OK" if not FEHLER else "%d FEHLER" % len(FEHLER)))
    return 1 if FEHLER else 0


if __name__ == "__main__":
    sys.exit(main())
