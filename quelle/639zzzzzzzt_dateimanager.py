#@ MoveEye – Teil 639zzzzzzzt: Dateimanager im Digitalen Rucksack – Auswählen (Antippen, am PC Shift / Strg) mit Leiste unten (Verschieben, Kopieren, Umbenennen, Löschen, «Für alle ⇄ Nur ich», Auswahl als ZIP), Ordner umbenennen / verschieben (mit Inhalt, Unterordner überall), Ziehen & Ablegen am PC, Papierkorb 30 Tage, Rückgängig, Datei-Info, Speicher. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, rechte
#@ Einstieg: _639zzzzzzzt_dateimanager_routes() (ROUTE_HOOKS: /tausch/zip/<tok>), dm_trash_file()
#@ Überschreibt: tausch_delete (639zzzzv_vorlesen), tausch_list (639zzzzk_claude_werkzeuge), tausch_mkdir (639zzzzk_claude_werkzeuge),
#@    tausch_page_html (639zzzzv_vorlesen), tausch_rmdir (639zzzzk_claude_werkzeuge), tausch_usage (639zzc)
#@ Startet: –
#@ Tests: werkzeuge/claude_ordner_test.py, werkzeuge/dateimanager_test.py, werkzeuge/entwickler_kopie_test.py, werkzeuge/schliessen_alle_test.py,
#@    dk_selftest, dm_selftest
#@ Entscheide: Auswahlmodus und Ordner im Rucksack wie ein Dateimanager (Besitzer, Fragebogen 05.12.2026)
# ----------------------------------------------------------------------------
# Auftrag des Besitzers (Fragebogen 05.12.2026 19:35, bestätigt):
#   * Auswahlmodus: Kacheln / Zeilen antippen (Knopf «☑ Auswählen», lange drücken, am PC auch Strg / ⌘ und Shift für einen
#     Bereich), Leiste unten: ✥ Verschieben (Zielordner wählen), ⧉ Kopieren, ✎ Umbenennen (genau eines), 🗑 Löschen,
#     «👁 Für alle ⇄ Nur ich» (nur Dateien), ⬇ ZIP, ℹ Info, ✕ Abbrechen. Am Handy (390 px) zwei Zeilen.
#   * Ordner: umbenennen und verschieben mit Inhalt (nie in sich selbst), Unterordner jetzt überall unter «Für alle» (Name =
#     Pfad «A › B», wie «🤖 Claude › …» in 639zzzzk_claude_werkzeuge; höchstens 8 Ebenen, 240 Zeichen). Ordner, die MoveEye
#     selbst sucht («🤖 Claude», dessen 🗑 / 📏 Regeln / 🧠 Erinnerungen, «Funde», «🗺️ Karte»), behalten Namen und Ort.
#   * Ziehen & Ablegen am PC: Dateien / Ordner auf eine Ordner-Kachel oder ein Stück der Pfadleiste.
#   * Papierkorb 30 Tage für den ganzen Rucksack: Löschen (auch das alte 🗑 an jeder Kachel, Ordner, über das Netzwerk 639zzzn)
#     legt die Datei nach <Rucksack>/papierkorb (Daten + Beschreibung, Vorschaubilder und Versionen bleiben liegen). Der
#     Papierkorb zählt im Platz (sonst liesse sich die Grenze umgehen). Getrennt «Für alle» / «Nur für mich» (je Besitzer;
#     private sieht nur der Besitzer und der Admin). Wiederherstellen an den alten Ort (Ordner werden wieder angelegt, Name
#     besetzt → «Name (2).ext»), ein gelöschter Ordner als Ganzes (Gruppe). Endgültig löschen: der Besitzer seine eigenen,
#     der Admin alles und «Papierkorb leeren». Nach 30 Tagen automatisch weg (beim Öffnen und stündlich), mit Protokoll.
#   * Rechte wie beim Löschen: ändern (verschieben, umbenennen, Sichtbarkeit) darf, wer hochladen darf (files_up), seine eigenen
#     Dateien; fremde und private nur files_admin. Ordner: files_admin, sonst wer ihn angelegt hat, wenn alles darin seins ist.
#     Kopieren = herunterladen dürfen + hochladen dürfen, die Kopie gehört dem, der kopiert (sein Platz). «🤖 Claude»: hinein,
#     hinaus und darin ändern nur der Besitzer (Admin) – Claude selbst ändert dort weiter nur über seine Werkzeuge.
#     Gäste (Gast-Link) nur lesen: sie kommen an keine dieser Aktionen.
#   * Rückgängig: nach Verschieben, Umbenennen, Löschen, Sichtbarkeit eine Leiste unten (10 s) – die Antwort des Geräts bringt
#     die Gegen-Aktion mit (undo), die Seite schickt sie zurück; das Gerät prüft die Rechte nochmals.
#   * ZIP: POST {action:"zip"} prüft Rechte / Grenzen (4 GB, 5000 Dateien) und gibt eine Adresse /tausch/zip/<Zeichen> (10 Min.,
#     nur für denselben Benutzer); die ZIP wird gestreamt (ohne Packen, ohne Zwischendatei).
#   * Datei-Info (Grösse, Typ, Datum, von wem, geändert, Ort, Versionen) und Speicheranzeige (belegt / frei / Papierkorb).
#   * Pfade: Dateien nur über ihre Nummer, Ordner nur aus der Liste des Rucksacks, neue Namen über tausch_clean_name (639zzc);
#     kein Name aus dem Browser wird je ein Pfad.
#   * Desktop-Fenster: der Knopf unter «Mehr» öffnet den Browser (Hinweis im Knopf, 639zzc).
# Tests: werkzeuge/dateimanager_test.py (API: alle Aktionen, Rechte, Papierkorb mit Ablauf, Rückgängig, Konflikte, Pfad-Ausbruch,
#        ZIP; --browser: Auswählen, Leiste, Zielordner, Papierkorb, 390 px), Selbsttest dm_selftest.
# ----------------------------------------------------------------------------
# Der Programmtext steht in EINEM Literal (Muster 639zzzzo): bauen.py legt es in die Zusatz-ZIP, hier läuft es (zd_exec). Ohne ZIP
# gibt es den Dateimanager nicht (Löschen ist dann wie früher sofort) – er gehört nicht zu Start, Schutz, Alarm, Update, Reparatur.

DM_PY = r'''import zipfile as _dmzip
DM_SEP = " › "                                             # a subfolder is «A › B» (like «🤖 Claude › x»)
DM_DAYS = 30                                              # the trash keeps a file this long
DM_DEPTH = 8
DM_FOLDER_MAX = 240
DM_SEL_MAX = 3000                                         # files / folders in one action
DM_ZIP_MAX = 4 * TZ_GB
DM_ZIP_FILES = 5000
DM_ZIP_TTL = 600.0
DM_EXPIRE_EVERY = 3600.0
DM_TRASH_DIR = "papierkorb"
DM_GROUPS = "gruppen.json"
for _k, _v in {"trash": None, "trash_root": None, "tgroups": {}, "dm_zip": {}, "dm_exp_t": 0.0, "dm_now_off": 0.0, "dm_timer": False}.items():
    TZ.setdefault(_k, _v)


def dm_now():
    return time.time() + float(TZ.get("dm_now_off") or 0.0)   # the self-test / dateimanager_test.py move the clock


# ---- folders as paths ----------------------------------------------------------------------------------------------------------
def _dm_claude(folder):
    return "ccf_is_mine" in globals() and ccf_is_mine(folder)


def dm_protected(name):
    """folders MoveEye finds by their name: they keep name and place (they may still be deleted as before)"""
    g = globals()
    P = {g[k] for k in ("UNT_FOLDER", "EO_FOLDER") if isinstance(g.get(k), str)}
    if isinstance(g.get("CCF_ROOT"), str):
        P.add(CCF_ROOT)
        P.update(CCF_ROOT + DM_SEP + g[k] for k in ("CCF_TRASH", "CCM_RULES", "CCM_MEMS") if isinstance(g.get(k), str))
    return name in P


def _dm_dir(name):
    return next((x for x in TZ["folders"] or [] if x["name"] == name), None)


def dm_parent(name):
    """the folder that holds this one ("" = «Für alle»); a path whose parent is missing shows at the top"""
    if DM_SEP in name:
        p = name.rsplit(DM_SEP, 1)[0]
        if _dm_dir(p) is not None:
            return p
    return ""


def dm_base(name):
    p = dm_parent(name)
    return name[len(p) + len(DM_SEP):] if p else name


def dm_join(parent, base):
    return parent + DM_SEP + base if parent else base


def dm_in_tree(folder, name):
    return folder == name or folder.startswith(name + DM_SEP)


def dm_subtree(name):
    return [x for x in TZ["folders"] or [] if dm_in_tree(x["name"], name)]


def dm_path_err(full):
    if len(full) > DM_FOLDER_MAX:
        return "The folder path is too long."
    if full.count(DM_SEP) > DM_DEPTH:
        return "Too many folder levels."
    return ""


def dm_unique(name, area, folder, owner, skip=None):
    """«Bild.jpg» -> «Bild (2).jpg» when the place has it already (private: the same owner); skip = the file itself"""
    taken = {m["name"].lower() for m in TZ["files"].values() if m["id"] != skip and m["area"] == area and m.get("folder", "") == folder
             and (area == "all" or m["owner"] == owner)}
    if name.lower() not in taken:
        return name
    stem, ext = os.path.splitext(name)
    stem = re.sub(r" \(\d{1,3}\)$", "", stem) or stem       # «Bild (2).jpg» taken -> «Bild (3).jpg», not «Bild (2) (2).jpg»
    for i in range(2, 1000):
        n = f"{stem} ({i}){ext}"
        if n.lower() not in taken:
            return n
    return f"{stem} ({secrets.token_hex(2)}){ext}"


def dm_valid_path(p):
    """a folder path sent back by a page (undo): every part must be a clean folder name"""
    return bool(p) and all(dm_clean_dir(x)[0] == x for x in p.split(DM_SEP)) and not dm_path_err(p)


def dm_unique_dir(full, skip=()):
    taken = {x["name"].lower() for x in TZ["folders"] or [] if x["name"] not in skip}
    if full.lower() not in taken:
        return full
    for i in range(2, 1000):
        n = f"{full} ({i})"
        if n.lower() not in taken:
            return n
    return f"{full} ({secrets.token_hex(2)})"


def dm_clean_dir(raw):
    n, why = tausch_clean_name(raw, folder=True)
    if n is None:
        return None, why
    if "›" in n:
        return None, "This path is not allowed."
    return n, ""


# ---- rights ---------------------------------------------------------------------------------------------------------------------
def dm_can_change(m, who):
    """move, rename, «for everyone ⇄ only me»: own files with the right «upload»; others' and private ones only files_admin"""
    if not CFG.get("tausch_on", True) or not tausch_can_see(m, who):
        return False
    if m["area"] == "all" and _dm_claude(m.get("folder", "")) and not who.get("is_admin"):
        return False
    return bool(who["admin"]) or ("files_up" in who["perms"] and m["owner"] == who["key"])


def dm_dir_can_change(x, who):
    if not CFG.get("tausch_on", True) or "files_view" not in who["perms"]:
        return False
    if _dm_claude(x["name"]):
        return bool(who.get("is_admin"))
    if who["admin"]:
        return True
    if "files_up" not in who["perms"]:
        return False
    tree = dm_subtree(x["name"])
    names = {y["name"] for y in tree}
    return (all(y.get("by") == who["key"] for y in tree)
            and all(m["owner"] == who["key"] for m in TZ["files"].values() if m["area"] == "all" and m.get("folder", "") in names))


def dm_target_err(who, area, folder):
    """"" = files may go there"""
    if not CFG.get("tausch_on", True):
        return "The file exchange is switched off."
    if not (who["admin"] or "files_up" in who["perms"]):
        return "You may not upload files."
    if area == "mine":
        return ""
    if folder and _dm_dir(folder) is None:
        return "This folder does not exist (any more)."
    if _dm_claude(folder) and not who.get("is_admin"):
        return "Only the owner changes the folder «🤖 Claude» here."
    return ""


def _dm_sel(d):
    ids = [str(x) for x in (d.get("ids") or [])[:DM_SEL_MAX] if TZ_ID.match(str(x))] if isinstance(d.get("ids"), list) else []
    dirs = [str(x)[:300] for x in (d.get("dirs") or [])[:DM_SEL_MAX] if isinstance(x, str)] if isinstance(d.get("dirs"), list) else []
    area = "mine" if d.get("to_area") == "mine" else "all"
    to = str(d.get("to") or "")[:300] if area == "all" else ""
    return list(dict.fromkeys(ids)), list(dict.fromkeys(dirs)), area, to


def _dm_save(root, m):
    _tz_write_json(os.path.join(root, "f", m["id"] + ".json"), m)


def _dm_where(area, folder):
    return "Meine Dateien" if area == "mine" else "Für alle" + (" › " + folder if folder else "")


# ---- trash: <root>/papierkorb/<id>.bin + .json (with "trash": {t, by, by_name, grp}), groups (deleted folders) in gruppen.json ----
def _dm_tdir(root):
    return os.path.join(root, DM_TRASH_DIR)


def dm_trash_load():
    """the trash of the present storage (cached like the files); None = no storage now"""
    root = _tz_load()
    if root is None:
        return None
    with TZ["lock"]:
        if TZ.get("trash_root") == root and TZ.get("trash") is not None:
            return root
        td, T, G = _dm_tdir(root), {}, {}
        try:
            os.makedirs(td, exist_ok=True)
            names = os.listdir(td)
        except OSError:
            names = []
        for nm in names:
            if not (nm.endswith(".json") and TZ_ID.match(nm[:-5])):
                continue
            try:
                with open(os.path.join(td, nm), encoding="utf-8") as f:
                    m = json.load(f)
            except (OSError, ValueError) as _qe:
                log_quiet("backpack.trash_load", _qe, gone_ok=True); continue
            if (_tz_meta_ok(m) and m["id"] == nm[:-5] and isinstance(m.get("trash"), dict) and isinstance(m["trash"].get("t"), (int, float))
                    and os.path.isfile(os.path.join(td, m["id"] + ".bin"))):
                T[m["id"]] = m
        try:
            with open(os.path.join(td, DM_GROUPS), encoding="utf-8") as f:
                G = {k: v for k, v in json.load(f).items() if TZ_ID.match(str(k)) and isinstance(v, dict) and isinstance(v.get("name"), str)
                     and isinstance(v.get("folders"), list)}
        except (OSError, ValueError, AttributeError):
            G = {}
        TZ.update(trash=T, tgroups=G, trash_root=root)
        start = not TZ.get("dm_timer")
        TZ["dm_timer"] = True
    dm_expire()
    if start:
        threading.Thread(target=_dm_timer, daemon=True, name="rucksack-papierkorb").start()
    return root


def _dm_timer():
    while True:
        time.sleep(DM_EXPIRE_EVERY)
        try:
            if TZ.get("trash") is not None:
                dm_expire()
        except Exception as e:                                # the trash must never stop anything else
            log_event("sys", f"Digital backpack: trash check failed: {e.__class__.__name__}")


def _dm_groups_save(root):
    _tz_write_json(os.path.join(_dm_tdir(root), DM_GROUPS), TZ["tgroups"])


def dm_trash_file(who, fid, lang=None, grp="", check=True, rate=True):
    """a file into the trash (the rules of deleting: own files, others' only files_admin)"""
    root = dm_trash_load()
    if root is None or not TZ_ID.match(str(fid or "")):
        return False, tr("unknown file", lang)
    with TZ["lock"]:
        m = TZ["files"].get(fid)
        if m is None or (check and not tausch_can_see(m, who)):
            return False, tr("unknown file", lang)
        if check and not tausch_can_del(m, who):
            return False, tr("Only the person who uploaded it (or the administrator) may delete this file.", lang)
        if check and rate and not tausch_rate(who["key"], "rm", 300):
            return False, tr("Too many changes in a short time - wait a few minutes.", lang)
        td = _dm_tdir(root)
        t_ = dict(m, trash={"t": int(dm_now()), "by": who["key"], "by_name": who["name"], "grp": grp or ""})
        try:
            os.makedirs(td, exist_ok=True)
            _tz_write_json(os.path.join(td, fid + ".json"), t_)
            os.replace(os.path.join(root, "f", fid + ".bin"), os.path.join(td, fid + ".bin"))
        except OSError as e:
            try:
                os.remove(os.path.join(td, fid + ".json"))
            except OSError:
                pass
            return False, tr("The storage cannot be written to.", lang) + f" ({e.__class__.__name__})"
        try:
            os.remove(os.path.join(root, "f", fid + ".json"))
        except OSError:
            pass
        TZ["files"].pop(fid, None)
        TZ["trash"][fid] = t_
        TZ["chats"].pop(fid, None)
    if "vl_forget" in globals():                            # 639zzzzv: the reader stops, its text / sound go (made again after a restore)
        try:
            vl_forget(fid)
            if VL.get("id") == fid:
                vl_stop("file deleted")
        except Exception:
            pass
    log_event("web", f"Digital backpack: {who['name']} moved «{m['name']}» (from {m.get('owner_name') or m['owner']}) to the trash")
    return True, ""


def _dm_purge(root, fid):
    """away for good: the data, the previews, the versions, what the reader made of it"""
    m = TZ["trash"].pop(fid, None)
    td = _dm_tdir(root)
    for p in (os.path.join(td, fid + ".bin"), os.path.join(td, fid + ".json"), os.path.join(root, "t", fid + ".jpg"),
              os.path.join(root, "t", fid + "_p.jpg")):
        try:
            os.remove(p)
        except OSError:
            pass
    shutil.rmtree(os.path.join(root, "h", fid), ignore_errors=True)
    if "vl_forget" in globals():
        try:
            vl_forget(fid)
        except Exception:
            pass
    return m


def _dm_groups_tidy(root):
    """a deleted folder whose files are all restored or gone does not stay in the list"""
    used = {m["trash"].get("grp") for m in TZ["trash"].values()}
    drop = [k for k, g in TZ["tgroups"].items() if g.get("n") and k not in used]
    for k in drop:
        TZ["tgroups"].pop(k, None)
    if drop:
        _dm_groups_save(root)


def dm_expire():
    """after DM_DAYS days a file leaves the trash by itself (with a line in the log)"""
    root = TZ.get("trash_root")
    if not root or TZ.get("trash") is None:
        return 0
    lim = dm_now() - DM_DAYS * 86400
    gone = []
    with TZ["lock"]:
        for fid in [k for k, m in TZ["trash"].items() if m["trash"]["t"] < lim]:
            gone.append(_dm_purge(root, fid))
        old = [k for k, g in TZ["tgroups"].items() if float(g.get("t") or 0) < lim]
        for k in old:
            gone.append({"name": TZ["tgroups"].pop(k)["name"] + "/"})
        if old:
            _dm_groups_save(root)
        _dm_groups_tidy(root)
        TZ["dm_exp_t"] = dm_now()
    for m in gone:
        if m:
            log_event("web", f"Digital backpack: «{m['name']}» removed from the trash after {DM_DAYS} days")
    return len(gone)


def dm_trash_vis(m, who):
    return "files_view" in who["perms"] and (m["area"] == "all" or m["owner"] == who["key"] or who["admin"])


def dm_trash_can(m, who):
    return bool(who["admin"]) or (m["owner"] == who["key"] and "files_view" in who["perms"])


def _dm_trash_size(owner=None):
    return sum(m["size"] + int(m.get("hist_size") or 0) for m in (TZ.get("trash") or {}).values() if owner is None or m["owner"] == owner)


def _dm_mkpath(path, who):
    """make the folders of «A › B › C» that are missing; "" when that is not possible (then the file goes to «Für alle»)"""
    parts = path.split(DM_SEP)
    for i in range(len(parts)):
        n = DM_SEP.join(parts[:i + 1])
        if _dm_dir(n) is None:
            if len(TZ["folders"]) >= TZ_MAX_FOLDERS or dm_path_err(n):
                return ""
            TZ["folders"].append({"name": n, "by": who["key"], "by_name": who["name"], "t": int(time.time())})
    return path


def _dm_restore_one(root, fid, who, remap=None):
    m = TZ["trash"].get(fid)
    area, folder = m["area"], m.get("folder", "")
    if remap and area == "all" and dm_in_tree(folder, remap[0]):
        folder = remap[1] + folder[len(remap[0]):]
    if area == "all" and folder and _dm_dir(folder) is None:
        folder = _dm_mkpath(folder, who)
    m2 = {k: v for k, v in m.items() if k != "trash"}
    m2.update(folder=folder, name=dm_unique(m["name"], area, folder, m["owner"]))
    td = _dm_tdir(root)
    _tz_write_json(os.path.join(root, "f", fid + ".json"), m2)
    try:
        os.replace(os.path.join(td, fid + ".bin"), os.path.join(root, "f", fid + ".bin"))
    except OSError:
        try:
            os.remove(os.path.join(root, "f", fid + ".json"))
        except OSError:
            pass
        raise
    try:
        os.remove(os.path.join(td, fid + ".json"))
    except OSError:
        pass
    TZ["trash"].pop(fid, None)
    TZ["files"][fid] = m2
    return m2


def dm_restore(who, d, lang=None):
    """back to the old place (missing folders are made again; a taken name gets «(2)»); a deleted folder as a whole"""
    root = dm_trash_load()
    if root is None:
        return False, tr("The storage (USB stick / SSD) is not there - plug it in again.", lang), {}
    ids = [str(x) for x in (d.get("ids") or [])[:DM_SEL_MAX] if TZ_ID.match(str(x))] if isinstance(d.get("ids"), list) else []
    grps = [str(x) for x in (d.get("grps") or [])[:50] if TZ_ID.match(str(x))] if isinstance(d.get("grps"), list) else []
    done, names = 0, []
    with TZ["lock"]:
        for k in grps:
            g = TZ["tgroups"].get(k)
            if g is None:
                continue
            if not (who["admin"] or g.get("by") == who["key"]):
                return False, tr("Only the person who deleted it (or the administrator) may restore this folder.", lang), {}
        for fid in ids:
            m = TZ["trash"].get(fid)
            if m is None or not dm_trash_vis(m, who):
                return False, tr("unknown file", lang), {}
            if not dm_trash_can(m, who):
                return False, tr("Only the person who uploaded it (or the administrator) may restore this file.", lang), {}
        if (ids or grps) and not tausch_rate(who["key"], "rm", 300):
            return False, tr("Too many changes in a short time - wait a few minutes.", lang), {}
        try:
            for k in grps:
                g = TZ["tgroups"].get(k)
                if g is None:
                    continue
                top = g["name"]
                par = top.rsplit(DM_SEP, 1)[0] if DM_SEP in top else ""
                new = top if (not par or _dm_dir(par) is not None) else top.rsplit(DM_SEP, 1)[1]
                new = dm_unique_dir(new)
                for x in sorted(g["folders"], key=lambda y: y.get("name", "").count(DM_SEP)):
                    n = new + str(x.get("name", ""))[len(top):]
                    if _dm_dir(n) is None and len(TZ["folders"]) < TZ_MAX_FOLDERS and not dm_path_err(n):
                        TZ["folders"].append({"name": n, "by": x.get("by", who["key"]), "by_name": x.get("by_name", who["name"]), "t": x.get("t", int(time.time()))})
                for fid in [f for f, m in TZ["trash"].items() if m["trash"].get("grp") == k]:
                    _dm_restore_one(root, fid, who, (top, new))
                    done += 1
                TZ["tgroups"].pop(k, None)
                names.append(new + "/")
            for fid in ids:
                if fid in TZ["trash"]:
                    names.append(_dm_restore_one(root, fid, who)["name"])
                    done += 1
        except OSError as e:
            return False, tr("The storage cannot be written to.", lang) + f" ({e.__class__.__name__})", {}
        finally:
            TZ["folders"].sort(key=lambda x: x["name"].lower())
            _tz_folders_save(root)
            _dm_groups_tidy(root)
            _dm_groups_save(root)
    if names:
        log_event("web", f"Digital backpack: {who['name']} restored " + ", ".join(f"«{n}»" for n in names[:5]) + (f" and {len(names) - 5} more" if len(names) > 5 else ""))
    return True, "", {"n": done}


def dm_purge_act(who, d, lang=None):
    """away for good: own files by their owner, everything by the administrator"""
    root = dm_trash_load()
    if root is None:
        return False, tr("unknown file", lang), {}
    ids = [str(x) for x in (d.get("ids") or [])[:DM_SEL_MAX] if TZ_ID.match(str(x))] if isinstance(d.get("ids"), list) else []
    grps = [str(x) for x in (d.get("grps") or [])[:50] if TZ_ID.match(str(x))] if isinstance(d.get("grps"), list) else []
    gone = []
    with TZ["lock"]:
        for k in grps:
            g = TZ["tgroups"].get(k)
            if g is not None and not who["admin"]:
                return False, tr("Only the administrator may delete this for good.", lang), {}
            ids += [f for f, m in TZ["trash"].items() if m["trash"].get("grp") == k]
        for fid in ids:
            m = TZ["trash"].get(fid)
            if m is None or not dm_trash_vis(m, who):
                return False, tr("unknown file", lang), {}
            if not dm_trash_can(m, who):
                return False, tr("Only the administrator may delete this for good.", lang), {}
        for fid in dict.fromkeys(ids):
            if fid in TZ["trash"]:
                gone.append(_dm_purge(root, fid)["name"])
        for k in grps:
            if TZ["tgroups"].pop(k, None) is not None:
                gone.append("📁")
        _dm_groups_tidy(root)
        _dm_groups_save(root)
    log_event("web", f"Digital backpack: {who['name']} deleted {len(gone)} item(s) from the trash for good")
    return True, "", {"n": len(gone)}


def dm_empty(who, d, lang=None):
    root = dm_trash_load()
    if root is None:
        return False, tr("The storage (USB stick / SSD) is not there - plug it in again.", lang), {}
    if not who["admin"]:
        return False, tr("Only the administrator may empty the trash.", lang), {}
    with TZ["lock"]:
        n = len(TZ["trash"])
        for fid in list(TZ["trash"]):
            _dm_purge(root, fid)
        TZ["tgroups"] = {}
        _dm_groups_save(root)
    log_event("web", f"Digital backpack: {who['name']} emptied the trash ({n} files)")
    return True, "", {"n": n}


def dm_trash_list(who, d, lang=None):
    root = dm_trash_load()
    if root is None:
        return False, tr("The storage (USB stick / SSD) is not there - plug it in again.", lang), {}
    now = dm_now()
    left = lambda t_: max(0, int((t_ + DM_DAYS * 86400 - now) // 86400) + 1)
    items, groups = [], []
    with TZ["lock"]:
        for m in TZ["trash"].values():
            if not dm_trash_vis(m, who):
                continue
            mime, kind, risky = tausch_type(m["name"])
            items.append({"id": m["id"], "name": m["name"], "kind": kind, "ext": tausch_ext(m["name"])[:8], "size": m["size"], "area": m["area"],
                          "folder": m.get("folder", ""), "owner": m.get("owner_name") or m["owner"], "mine": m["owner"] == who["key"],
                          "t": m["trash"]["t"], "by": m["trash"].get("by_name", ""), "left": left(m["trash"]["t"]), "grp": m["trash"].get("grp", ""),
                          "can": dm_trash_can(m, who), "thumb": bool(m.get("thumb")) and m["area"] == "all"})
        if "files_view" in who["perms"]:
            for k, g in TZ["tgroups"].items():
                groups.append({"grp": k, "name": g["name"], "n": sum(1 for m in TZ["trash"].values() if m["trash"].get("grp") == k),
                               "t": g.get("t", 0), "by": g.get("by_name", ""), "left": left(float(g.get("t") or 0)),
                               "can": bool(who["admin"] or g.get("by") == who["key"]), "purge": bool(who["admin"])})
    items.sort(key=lambda x: -x["t"])
    groups.sort(key=lambda x: -x["t"])
    return True, "", {"items": items, "groups": groups, "days": DM_DAYS, "admin": bool(who["admin"]), "size": _dm_trash_size()}


# ---- delete = into the trash ---------------------------------------------------------------------------------------------------
_tausch_delete_dm = tausch_delete


# wraps: tausch_delete (639zzc, 639zzzzv): into the trash instead of away at once
def tausch_delete(who, fid, lang=None):                   # + 639zzzzzzzt
    if dm_trash_load() is None:
        return _tausch_delete_dm(who, fid, lang)
    return dm_trash_file(who, fid, lang)


_tausch_rmdir_dm = tausch_rmdir


# wraps: tausch_rmdir (639zzc, 639zzzzk_claude_werkzeuge): a folder with its subfolders as one entry in the trash
def tausch_rmdir(who, name, force=False, lang=None):       # + 639zzzzzzzt
    root = dm_trash_load()
    if root is None or _dm_claude(name):
        return _tausch_rmdir_dm(who, name, force, lang)
    ok_, err, _g = dm_rmdir(who, name, force, lang)
    return ok_, err


def dm_rmdir(who, name, force=False, lang=None, rate=True):
    """(ok, error, group id): the files go to the trash together; restoring the group makes the folders again"""
    root = TZ["trash_root"]
    with TZ["lock"]:
        x = _dm_dir(name)
        if x is None:
            return False, tr("unknown folder", lang), ""
        tree = dm_subtree(name)
        names = {y["name"] for y in tree}
        inside = [m["id"] for m in TZ["files"].values() if m["area"] == "all" and m.get("folder", "") in names]
        if inside and not (who["admin"] and force):
            return False, tr("The folder is not empty - only the administrator can delete it with all files.", lang), ""
        if not inside and not (who["admin"] or all(y.get("by") == who["key"] for y in tree)):
            return False, tr("Only the person who created it (or the administrator) may delete this folder.", lang), ""
        if rate and not tausch_rate(who["key"], "rm", 300):
            return False, tr("Too many changes in a short time - wait a few minutes.", lang), ""
        grp = secrets.token_hex(8)
        TZ["tgroups"][grp] = {"name": name, "folders": [dict(y) for y in tree], "t": int(dm_now()), "by": who["key"], "by_name": who["name"],
                              "n": len(inside)}
        TZ["folders"] = [y for y in TZ["folders"] if y["name"] not in names]
        _tz_folders_save(root)
        _dm_groups_save(root)
        for fid in inside:
            dm_trash_file(who, fid, lang, grp=grp, check=False)
    log_event("web", f"Digital backpack: {who['name']} deleted the folder «{name}»" + (f" with {len(inside)} files" if inside else "") + " (trash)")
    return True, "", grp


def dm_trash_act(who, d, lang=None):
    """the bar «🗑 Delete»: files and folders into the trash; the answer brings the way back (undo)"""
    if dm_trash_load() is None:
        return False, tr("The storage (USB stick / SSD) is not there - plug it in again.", lang), {}
    ids, dirs, _a, _t = _dm_sel(d)
    with TZ["lock"]:
        for fid in ids:
            m = TZ["files"].get(fid)
            if m is None or not tausch_can_see(m, who):
                return False, tr("unknown file", lang), {}
            if not tausch_can_del(m, who):
                return False, trf("You may not delete «{n}».", lang, n=m["name"]), {}
        for name in dirs:
            if _dm_dir(name) is None:
                return False, tr("unknown folder", lang), {}
        if not tausch_rate(who["key"], "rm", 300):
            return False, tr("Too many changes in a short time - wait a few minutes.", lang), {}
    tids, grps = [], []
    for name in sorted(dirs, key=lambda n: -n.count(DM_SEP)):
        if _dm_dir(name) is None:
            continue                                        # was inside an other selected folder
        if _dm_claude(name):
            with TZ["lock"]:
                inside = [m["id"] for m in TZ["files"].values() if m["area"] == "all" and m.get("folder", "") == name]
            ok_, err = tausch_rmdir(who, name, bool(d.get("force")) or who["admin"], lang)
            tids += [f for f in inside if f in (TZ["trash"] or {})]
        else:
            ok_, err, g_ = dm_rmdir(who, name, bool(d.get("force")) or who["admin"], lang, rate=False)
            grps.append(g_)
        if not ok_:
            return False, err, {"undo": {"action": "untrash", "ids": tids, "grps": grps}, "n": len(tids) + len(grps)}
    for fid in ids:
        ok_, err = dm_trash_file(who, fid, lang, rate=False)
        if not ok_:
            return False, err, {"undo": {"action": "untrash", "ids": tids, "grps": grps}, "n": len(tids) + len(grps)}
        tids.append(fid)
    return True, "", {"n": len(tids) + len(grps), "undo": {"action": "untrash", "ids": tids, "grps": [g for g in grps if g]}}


# ---- rename, move, copy ----------------------------------------------------------------------------------------------------------
def dm_retree(root, old, new):
    """folder «old» (with everything inside) becomes «new»: folders, files, open uploads"""
    for x in TZ["folders"]:
        if dm_in_tree(x["name"], old):
            x["name"] = new + x["name"][len(old):]
    TZ["folders"].sort(key=lambda x: x["name"].lower())
    _tz_folders_save(root)
    for m in TZ["files"].values():
        if m["area"] == "all" and dm_in_tree(m.get("folder", ""), old):
            m["folder"] = new + m["folder"][len(old):]
            try:
                _dm_save(root, m)
            except OSError as _qe:
                log_quiet("backpack.meta_save_a", _qe)
    for uid, u in TZ["ups"].items():
        if u.get("area") == "all" and dm_in_tree(u.get("folder", ""), old):
            u["folder"] = new + u["folder"][len(old):]
            try:
                _tz_write_json(os.path.join(root, "up", uid + ".json"), {k: v for k, v in u.items() if k not in ("lock", "have")})
            except OSError:
                pass


def _dm_tree_len_err(old, new):
    for x in dm_subtree(old):
        e = dm_path_err(new + x["name"][len(old):])
        if e:
            return e
    return ""


def dm_rename(who, d, lang=None):
    root = _tz_load()
    if root is None:
        return False, tr("The storage (USB stick / SSD) is not there - plug it in again.", lang), {}
    if d.get("dir"):
        return dm_rename_dir(who, str(d.get("dir"))[:300], d.get("name"), lang)
    fid = str(d.get("id") or "")
    with TZ["lock"]:
        m = TZ["files"].get(fid) if TZ_ID.match(fid) else None
        if m is None or not tausch_can_see(m, who):
            return False, tr("unknown file", lang), {}
        if not dm_can_change(m, who):
            return False, tr("You may not change this file.", lang), {}
        n, why = tausch_clean_name(d.get("name"))
        if n is None:
            return False, tr(why, lang), {}
        old = m["name"]
        if tausch_ext(old) == "chat":
            n = (n[:-5] if n.lower().endswith(".chat") else n)[:110] + ".chat"
        elif tausch_ext(n) == "chat":
            return False, tr("Chats are made with «New chat».", lang), {}
        if tausch_blocked(n):
            return False, trf("Programs and scripts are not accepted (.{e}). Pack them into a ZIP if you really need to share them.", lang, e=tausch_ext(n)), {}
        if n == old:
            return True, "", {"name": n}
        if not tausch_rate(who["key"], "rm", 300):
            return False, tr("Too many changes in a short time - wait a few minutes.", lang), {}
        n = dm_unique(n, m["area"], m.get("folder", ""), m["owner"], skip=fid)
        a_, b_ = tausch_type(old), tausch_type(n)
        q = False
        if (a_[1], a_[2]) != (b_[1], b_[2]):
            m["kind"] = b_[1]
            m["thumb"] = None if b_[1] in ("image", "video", "pdf") and not b_[2] else False
            q = m["thumb"] is None
        m["name"] = n
        try:
            _dm_save(root, m)
        except OSError as e:
            m["name"] = old
            return False, tr("The storage cannot be written to.", lang) + f" ({e.__class__.__name__})", {}
    if q:
        tausch_thumb_queue(fid)
    log_event("web", f"Digital backpack: {who['name']} renamed «{old}» to «{n}»")
    return True, "", {"name": n, "undo": {"action": "rename", "id": fid, "name": old}}


def dm_rename_dir(who, name, new, lang=None):
    root = TZ["root"]
    with TZ["lock"]:
        x = _dm_dir(name)
        if x is None:
            return False, tr("unknown folder", lang), {}
        if dm_protected(name):
            return False, tr("MoveEye uses this folder - it keeps its name and place.", lang), {}
        if not dm_dir_can_change(x, who):
            return False, tr("You may not change this folder.", lang), {}
        n, why = dm_clean_dir(new)
        if n is None:
            return False, tr(why, lang), {}
        par = dm_parent(name)
        old_base = dm_base(name)
        full = dm_join(par, n)
        if full == name:
            return True, "", {"name": name}
        if not par and (_dm_claude(full) or full == "🤖 Claude"):
            return False, tr("This path is not allowed.", lang), {}
        full = full if full.lower() == name.lower() else dm_unique_dir(full)
        e = _dm_tree_len_err(name, full)
        if e:
            return False, tr(e, lang), {}
        if not tausch_rate(who["key"], "rm", 300):
            return False, tr("Too many changes in a short time - wait a few minutes.", lang), {}
        dm_retree(root, name, full)
    log_event("web", f"Digital backpack: {who['name']} renamed the folder «{name}» to «{full}»")
    return True, "", {"name": full, "undo": {"action": "rename", "dir": full, "name": old_base}}


def _dm_check_move(who, ids, dirs, area, to, lang, verb="moved"):
    if area == "mine" and dirs:
        return tr("Folders cannot be private - only files.", lang)
    e = dm_target_err(who, area, to)
    if e:
        return tr(e, lang)
    for name in dirs:
        x = _dm_dir(name)
        if x is None:
            return tr("unknown folder", lang)
        if dm_protected(name):
            return tr("MoveEye uses this folder - it keeps its name and place.", lang)
        if not dm_dir_can_change(x, who):
            return trf("You may not change «{n}».", lang, n=name)
        if dm_in_tree(to, name):
            return tr("A folder cannot go into itself.", lang)
        e = _dm_tree_len_err(name, dm_join(to, dm_base(name)) + " (99)")
        if e:
            return tr(e, lang)
    for fid in ids:
        m = TZ["files"].get(fid)
        if m is None or not tausch_can_see(m, who):
            return tr("unknown file", lang)
        if not dm_can_change(m, who):
            return trf("You may not change «{n}».", lang, n=m["name"])
    return ""


def dm_move(who, d, lang=None):
    """files / folders to another folder, or «for everyone ⇄ only me» (to_area); the answer brings the way back"""
    root = _tz_load()
    if root is None:
        return False, tr("The storage (USB stick / SSD) is not there - plug it in again.", lang), {}
    ids, dirs, area, to = _dm_sel(d)
    undo_f, undo_d = [], []
    with TZ["lock"]:
        e = _dm_check_move(who, ids, dirs, area, to, lang)
        if e:
            return False, e, {}
        if not tausch_rate(who["key"], "rm", 300):
            return False, tr("Too many changes in a short time - wait a few minutes.", lang), {}
        for name in sorted(dirs, key=lambda n: n.count(DM_SEP)):
            if _dm_dir(name) is None or dm_parent(name) == to:
                continue
            full = dm_unique_dir(dm_join(to, dm_base(name)))
            dm_retree(root, name, full)
            undo_d.append({"from": full, "to": name})
        for fid in ids:
            m = TZ["files"].get(fid)
            if m is None or (m["area"], m.get("folder", "")) == (area, to):
                continue
            undo_f.append({"id": fid, "area": m["area"], "folder": m.get("folder", ""), "name": m["name"]})
            m.update(area=area, folder=to, name=dm_unique(m["name"], area, to, m["owner"], skip=fid))
            try:
                _dm_save(root, m)
            except OSError as _qe:
                log_quiet("backpack.meta_save_b", _qe)
    n = len(undo_f) + len(undo_d)
    if n:
        log_event("web", f"Digital backpack: {who['name']} moved {n} item(s) to «{_dm_where(area, to)}»")
    return True, "", {"n": n, "undo": {"action": "undo_move", "files": undo_f, "dirs": undo_d}}


def dm_undo_move(who, d, lang=None):
    """back where they were (the rights are checked again; a taken name gets «(2)»)"""
    root = _tz_load()
    if root is None:
        return False, tr("The storage (USB stick / SSD) is not there - plug it in again.", lang), {}
    fl = [x for x in (d.get("files") or [])[:DM_SEL_MAX] if isinstance(x, dict)] if isinstance(d.get("files"), list) else []
    dl = [x for x in (d.get("dirs") or [])[:DM_SEL_MAX] if isinstance(x, dict)] if isinstance(d.get("dirs"), list) else []
    n = 0
    with TZ["lock"]:
        for x in reversed(dl):
            a, b = str(x.get("from") or ""), str(x.get("to") or "")
            y = _dm_dir(a)
            if y is None or not b or dm_protected(a) or not dm_dir_can_change(y, who) or dm_in_tree(b, a):
                continue
            par = b.rsplit(DM_SEP, 1)[0] if DM_SEP in b else ""
            if (par and _dm_dir(par) is None) or not dm_valid_path(b) or (_dm_claude(b) and not who.get("is_admin")):
                continue
            dm_retree(root, a, dm_unique_dir(b, skip=(a,)))
            n += 1
        for x in fl:
            fid = str(x.get("id") or "")
            m = TZ["files"].get(fid) if TZ_ID.match(fid) else None
            if m is None or not dm_can_change(m, who):
                continue
            area = "mine" if x.get("area") == "mine" else "all"
            folder = str(x.get("folder") or "")[:300] if area == "all" else ""
            if dm_target_err(who, area, folder):
                continue
            nm, _w = tausch_clean_name(x.get("name"))
            if not nm or tausch_blocked(nm) or (tausch_ext(nm) == "chat") != (tausch_ext(m["name"]) == "chat"):
                nm = m["name"]
            m.update(area=area, folder=folder, name=dm_unique(nm, area, folder, m["owner"], skip=fid))
            try:
                _dm_save(root, m)
            except OSError as _qe:
                log_quiet("backpack.meta_save_c", _qe)
            n += 1
    log_event("web", f"Digital backpack: {who['name']} undid a move ({n} item(s))")
    return True, "", {"n": n}


def dm_copy(who, d, lang=None):
    """copies belong to the one who copies (his space); needs «download» for the source and «upload»"""
    root = _tz_load()
    if root is None:
        return False, tr("The storage (USB stick / SSD) is not there - plug it in again.", lang), {}
    ids, dirs, area, to = _dm_sel(d)
    owner = "admin" if who.get("is_admin") else who["key"]
    with TZ["lock"]:
        if area == "mine" and dirs:
            return False, tr("Folders cannot be private - only files.", lang), {}
        e = dm_target_err(who, area, to)
        if e:
            return False, tr(e, lang), {}
        plan, newdirs = [], []
        taken = set()
        for name in dirs:
            x = _dm_dir(name)
            if x is None:
                return False, tr("unknown folder", lang), {}
            if dm_in_tree(to, name):
                return False, tr("A folder cannot go into itself.", lang), {}
            top = dm_unique_dir(dm_join(to, dm_base(name)), skip=())
            while top.lower() in taken:
                top += " (2)"
            taken.add(top.lower())
            for y in sorted(dm_subtree(name), key=lambda y: y["name"].count(DM_SEP)):
                dst = top + y["name"][len(name):]
                e = dm_path_err(dst)
                if e:
                    return False, tr(e, lang), {}
                newdirs.append(dst)
                plan += [(m, "all", dst) for m in TZ["files"].values() if m["area"] == "all" and m.get("folder", "") == y["name"] and tausch_can_down(m, who)]
        for fid in ids:
            m = TZ["files"].get(fid)
            if m is None or not tausch_can_see(m, who):
                return False, tr("unknown file", lang), {}
            if not tausch_can_down(m, who):
                return False, tr("You may not download files.", lang), {}
            plan.append((m, area, to))
        if not plan and not newdirs:
            return False, tr("Nothing selected.", lang), {}
        if len(TZ["files"]) + len(TZ["ups"]) + len(plan) > TZ_MAX_FILES:
            return False, trf("Too many files (at most {n}) - delete old ones first.", lang, n=TZ_MAX_FILES), {}
        if len(TZ["folders"]) + len(newdirs) > TZ_MAX_FOLDERS:
            return False, trf("At most {n} folders.", lang, n=TZ_MAX_FOLDERS), {}
        total = sum(m["size"] for m, _a, _f in plan)
        e = _tz_extra_room(total, owner, lang)
        if e:
            return False, e, {}
        if not tausch_rate(who["key"], "up", 150):
            return False, tr("Too many uploads in a short time - wait a few minutes.", lang), {}
        for n in newdirs:
            TZ["folders"].append({"name": n, "by": who["key"], "by_name": who["name"], "t": int(time.time())})
        TZ["folders"].sort(key=lambda x: x["name"].lower())
        _tz_folders_save(root)
        jobs = []
        for m, a_, f_ in plan:                                # the names are reserved now; the bytes are copied without the lock
            fid = secrets.token_hex(8)
            while fid in TZ["files"] or fid in (TZ.get("trash") or {}):
                fid = secrets.token_hex(8)
            nm = dm_unique(m["name"], a_, f_, owner)
            m2 = {"id": fid, "name": nm, "area": a_, "folder": f_, "owner": owner, "owner_name": who["name"], "size": m["size"],
                  "t": int(time.time()), "kind": m.get("kind") or tausch_type(nm)[1], "thumb": m.get("thumb")}
            if tausch_is_text(m2) or tausch_ext(nm) == "chat":
                m2["ver"] = 1
            TZ["files"][fid] = m2                             # holds the name and the place; the bytes come next
            jobs.append((m["id"], m2))
    done = 0
    if True:
        for src, m2 in jobs:
            fid = m2["id"]
            try:
                shutil.copyfile(os.path.join(root, "f", src + ".bin"), os.path.join(root, "f", fid + ".bin"))
                m2["size"] = os.path.getsize(os.path.join(root, "f", fid + ".bin"))
                if m2.get("thumb"):
                    try:
                        for s_ in (".jpg", "_p.jpg"):
                            shutil.copyfile(os.path.join(root, "t", src + s_), os.path.join(root, "t", fid + s_))
                    except OSError:
                        m2["thumb"] = None
                _dm_save(root, m2)
            except OSError:
                for p in (os.path.join(root, "f", fid + ".bin"), os.path.join(root, "f", fid + ".json")):
                    try:
                        os.remove(p)
                    except OSError:
                        pass
                with TZ["lock"]:
                    TZ["files"].pop(fid, None)
                continue
            done += 1
            if m2.get("thumb") is None:
                tausch_thumb_queue(fid)
    log_event("web", f"Digital backpack: {who['name']} copied {done} file(s) to «{_dm_where(area, to)}»")
    if done < len(jobs):
        return False, tr("The storage cannot be written to.", lang), {"n": done}
    return True, "", {"n": done}


# ---- info, ZIP ------------------------------------------------------------------------------------------------------------------
def dm_info(who, d, lang=None):
    if _tz_load() is None:
        return False, tr("unknown file", lang), {}
    with TZ["lock"]:
        if d.get("dir"):
            name = str(d.get("dir"))[:300]
            x = _dm_dir(name)
            if x is None or "files_view" not in who["perms"]:
                return False, tr("unknown folder", lang), {}
            tree = dm_subtree(name)
            names = {y["name"] for y in tree}
            fs = [m for m in TZ["files"].values() if m["area"] == "all" and m.get("folder", "") in names]
            return True, "", {"dir": True, "name": dm_base(name), "path": name, "n": len(fs), "subs": len(tree) - 1, "size": sum(m["size"] for m in fs),
                              "t": x.get("t", 0), "by": x.get("by_name", ""), "parent": dm_parent(name),
                              "fixed": dm_protected(name), "mv": dm_dir_can_change(x, who) and not dm_protected(name)}
        fid = str(d.get("id") or "")
        m = TZ["files"].get(fid) if TZ_ID.match(fid) else None
        if m is None or not tausch_can_see(m, who):
            return False, tr("unknown file", lang), {}
        mime, kind, risky = tausch_type(m["name"])
        return True, "", {"id": fid, "name": m["name"], "size": m["size"], "kind": kind, "ext": tausch_ext(m["name"])[:8], "t": m.get("t", 0),
                          "by": m.get("owner_name") or m["owner"], "mine": m["owner"] == who["key"], "ed_t": m.get("ed_t") or 0,
                          "ed_by": m.get("ed_name") or "", "ver": int(m.get("ver") or 0), "hist": len(m.get("hist") or []),
                          "hist_size": int(m.get("hist_size") or 0), "where": _dm_where(m["area"], m.get("folder", "")), "area": m["area"],
                          "folder": m.get("folder", ""), "dl": tausch_can_down(m, who), "mv": dm_can_change(m, who), "rm": tausch_can_del(m, who)}


def _dm_arc(s):
    return re.sub(r'[\\/:*?"<>|\x00-\x1f]', "_", s).strip() or "_"


def dm_zip_prep(who, d, lang=None):
    """checks the rights and limits and gives a one-time address; the ZIP itself is streamed (GET /tausch/zip/<tok>)"""
    if _tz_load() is None:
        return False, tr("The storage (USB stick / SSD) is not there - plug it in again.", lang), {}
    ids, dirs, _a, _t = _dm_sel(d)
    items, edirs, used = [], [], set()

    def arc(path):
        p = path
        stem, ext = os.path.splitext(path)
        i = 2
        while p.lower() in used:
            p = f"{stem} ({i}){ext}"
            i += 1
        used.add(p.lower())
        return p
    with TZ["lock"]:
        for name in dirs:
            if _dm_dir(name) is None or "files_view" not in who["perms"]:
                return False, tr("unknown folder", lang), {}
            base = _dm_arc(dm_base(name))
            for y in sorted(dm_subtree(name), key=lambda y: y["name"]):
                rel = "/".join([base] + [_dm_arc(p) for p in y["name"][len(name):].split(DM_SEP) if p])
                edirs.append(arc(rel + "/"))
                for m in TZ["files"].values():
                    if m["area"] == "all" and m.get("folder", "") == y["name"] and tausch_can_down(m, who):
                        items.append((arc(rel + "/" + _dm_arc(m["name"])), m["id"]))
        for fid in ids:
            m = TZ["files"].get(fid)
            if m is None or not tausch_can_see(m, who):
                return False, tr("unknown file", lang), {}
            if not tausch_can_down(m, who):
                return False, tr("You may not download files.", lang), {}
            items.append((arc(_dm_arc(m["name"])), fid))
        size = sum(TZ["files"][f]["size"] for _p, f in items)
    if not items:
        return False, tr("Nothing to download.", lang), {}
    if len(items) > DM_ZIP_FILES or size > DM_ZIP_MAX:
        return False, trf("Too big for one ZIP (at most {n}, {k} files) - choose fewer.", lang, n=tausch_fmt(DM_ZIP_MAX, lang), k=DM_ZIP_FILES), {}
    if not tausch_rate(who["key"], "dl", 400):
        return False, tr("Too many downloads in a short time - wait a few minutes.", lang), {}
    zname = (_dm_arc(dm_base(dirs[0])) if len(dirs) == 1 and not ids else "Rucksack") + ".zip"
    tok = secrets.token_urlsafe(18)
    now = time.time()
    with TZ["lock"]:
        Z = TZ["dm_zip"]
        for k in [k for k, z in Z.items() if now - z["t"] > DM_ZIP_TTL]:
            Z.pop(k, None)
        while len(Z) > 50:
            Z.pop(next(iter(Z)))
        Z[tok] = {"key": who["key"], "t": now, "items": items, "dirs": edirs, "name": zname}
    return True, "", {"url": "/tausch/zip/" + tok, "n": len(items), "size": size, "name": zname}


class _DmSink:
    """ZipFile writes here (not seekable: sizes in a data descriptor); the stream takes the bytes in pieces"""
    def __init__(self):
        self.b = []
        self.n = 0

    def write(self, x):
        self.b.append(bytes(x))
        self.n += len(x)
        return len(x)

    def flush(self):
        pass

    def take(self):
        out = b"".join(self.b)
        self.b = []
        self.n = 0
        return out


def dm_zip_stream(root, items, edirs):
    sink = _DmSink()
    zf = _dmzip.ZipFile(sink, "w", _dmzip.ZIP_STORED, allowZip64=True)
    for p in edirs:
        zi = _dmzip.ZipInfo(p, date_time=time.localtime()[:6])
        zf.writestr(zi, b"")
    for arcname, fid, mt in items:
        path = os.path.join(root, "f", fid + ".bin")
        try:
            src = open(path, "rb")
        except OSError:
            continue
        with src:
            zi = _dmzip.ZipInfo(arcname, date_time=time.localtime(max(mt, 315532800))[:6])
            zi.compress_type = _dmzip.ZIP_STORED
            try:
                zi.file_size = os.fstat(src.fileno()).st_size
            except OSError:
                pass
            with zf.open(zi, "w", force_zip64=zi.file_size > 0x7fff0000) as dst:
                while True:
                    c = src.read(1024 * 1024)
                    if not c:
                        break
                    dst.write(c)
                    if sink.n >= 1024 * 1024:
                        yield sink.take()
        if sink.n:
            yield sink.take()
    zf.close()
    yield sink.take()


# ---- the list: subfolders everywhere, rights per item, trash and space -----------------------------------------------------------
_tausch_list_dm = tausch_list


# wraps: tausch_list (639zzc, 639zzzzk_claude_werkzeuge)
def tausch_list(who, area="all", folder="", lang=None):    # + 639zzzzzzzt
    out = _tausch_list_dm(who, area, folder, lang)
    try:
        dm_list_extra(out, who, area, folder)
    except Exception as e:                                  # the list must always come
        log_event("sys", f"Digital backpack: file manager list: {e.__class__.__name__}: {e}"[:180])
    return out


def dm_list_extra(out, who, area, folder):
    if dm_trash_load() is None or "files_view" not in who["perms"]:
        return
    if dm_now() - float(TZ.get("dm_exp_t") or 0) > DM_EXPIRE_EVERY:
        dm_expire()
    with TZ["lock"]:
        out["subdirs"] = True
        out["can"] = {"up": "files_up" in who["perms"] and bool(CFG.get("tausch_on", True)), "admin": bool(who["admin"]), "owner": bool(who.get("is_admin"))}
        out["dirs_all"] = [{"name": x["name"], "fixed": dm_protected(x["name"]), "claude": _dm_claude(x["name"])} for x in TZ["folders"]]
        vis = [m for m in TZ["trash"].values() if dm_trash_vis(m, who)]
        out["trash"] = {"n": len(vis) + len(TZ["tgroups"]), "size": _dm_trash_size(), "mine": _dm_trash_size(who["key"])}
        if isinstance(out.get("quota"), dict):
            out["quota"]["trash"] = _dm_trash_size()
        for f in out.get("files") or []:
            m = TZ["files"].get(f["id"])
            f["mv"] = bool(m) and dm_can_change(m, who)
        if area == "all" and out.get("ok"):
            files = [m for m in TZ["files"].values() if m["area"] == "all"]
            lst = []
            for x in TZ["folders"]:
                if dm_parent(x["name"]) != folder or x["name"] == folder:
                    continue
                tree = dm_subtree(x["name"])
                names = {y["name"] for y in tree}
                inside = [m for m in files if m.get("folder") == x["name"]]
                deep = [m for m in files if m.get("folder") in names]
                if _dm_claude(x["name"]):
                    rm = bool(who["admin"]) and len(tree) == 1
                else:
                    rm = bool(who["admin"]) or (not deep and all(y.get("by") == who["key"] for y in tree) and "files_up" in who["perms"])
                lst.append({"name": x["name"], "n": len(inside), "size": sum(m["size"] for m in deep), "t": x.get("t", 0), "by": x.get("by_name", ""),
                            "rm": rm, "subs": len(tree) - 1, "deep": len(deep), "fixed": dm_protected(x["name"]),
                            "mv": dm_dir_can_change(x, who) and not dm_protected(x["name"])})
            out["folders"] = sorted(lst, key=lambda d_: d_["name"].lower())


_tausch_usage_dm = tausch_usage


# wraps: tausch_usage (639zzc): the trash takes room too (else the limits could be cheated)
def tausch_usage(owner=None):                              # + 639zzzzzzzt
    f, r = _tausch_usage_dm(owner)
    with TZ["lock"]:
        if TZ.get("trash") is not None and TZ.get("trash_root") == TZ.get("root"):
            f += _dm_trash_size(owner)
    return f, r


_tausch_mkdir_dm = tausch_mkdir


# wraps: tausch_mkdir (639zzc, 639zzzzk_claude_werkzeuge): subfolders in every folder of «Für alle»
def tausch_mkdir(who, name, lang=None, parent=""):         # + 639zzzzzzzt
    parent = str(parent or "")
    if not parent or _dm_claude(parent):
        return _tausch_mkdir_dm(who, name, lang, parent=parent) if parent else _tausch_mkdir_dm(who, name, lang)
    if "files_up" not in who["perms"] or not CFG.get("tausch_on", True):
        return False, tr("You may not create folders.", lang)
    root = _tz_load()
    if root is None:
        return False, tr("The storage (USB stick / SSD) is not there - plug it in again.", lang)
    n, why = dm_clean_dir(name)
    if n is None:
        return False, tr(why, lang)
    full = dm_join(parent, n)
    with TZ["lock"]:
        if _dm_dir(parent) is None:
            return False, tr("This folder does not exist (any more).", lang)
        e = dm_path_err(full)
        if e:
            return False, tr(e, lang)
        if _dm_dir(full) is not None or any(x["name"].lower() == full.lower() for x in TZ["folders"]):
            return False, tr("This folder exists already.", lang)
        if len(TZ["folders"]) >= TZ_MAX_FOLDERS:
            return False, trf("At most {n} folders.", lang, n=TZ_MAX_FOLDERS)
        if not tausch_rate(who["key"], "rm", 300):
            return False, tr("Too many changes in a short time - wait a few minutes.", lang)
        TZ["folders"].append({"name": full, "by": who["key"], "by_name": who["name"], "t": int(time.time())})
        TZ["folders"].sort(key=lambda x: x["name"].lower())
        _tz_folders_save(root)
    log_event("web", f"Digital backpack: {who['name']} created the folder «{full}»")
    return True, ""


TZ_ACTIONS.update({"move": dm_move, "undo_move": dm_undo_move, "copy": dm_copy, "rename": dm_rename, "trash": dm_trash_act,
                   "untrash": dm_restore, "purge": dm_purge_act, "empty": dm_empty, "trash_list": dm_trash_list, "info": dm_info,
                   "zip": dm_zip_prep})

def _639zzzzzzzt_dateimanager_routes(app, reply, body):    # + 639zzzzzzzt: GET /tausch/zip/<tok> (the ZIP of a selection, streamed)
    from flask import Response, g, request
    from urllib.parse import quote as _q

    @app.route("/tausch/zip/<tok>")
    def dm_zip_get(tok):
        who = tausch_who(g)
        L = norm_lang(request.args.get("lang") or CFG.get("lang"))
        with TZ["lock"]:
            z = TZ["dm_zip"].get(str(tok)[:64])
            ok_ = z is not None and z["key"] == who["key"] and time.time() - z["t"] < DM_ZIP_TTL
            root = TZ["root"]
            items = []
            if ok_:
                for p, fid in z["items"]:
                    m = TZ["files"].get(fid)
                    if m is not None and tausch_can_down(m, who):
                        items.append((p, fid, int(m.get("ed_t") or m.get("t") or 0)))
        if not ok_ or not root:
            return reply({"ok": False, "error": tr("This download has expired - choose the files again.", L)}, 404)
        log_event("web", f"Digital backpack: {who['name']} downloaded {len(items)} file(s) as ZIP")
        r = Response(dm_zip_stream(root, items, z["dirs"]), mimetype="application/zip", direct_passthrough=True)
        r.headers["Content-Disposition"] = "attachment; filename=\"%s\"; filename*=UTF-8''%s" % (re.sub(r"[^A-Za-z0-9._ ()-]", "_", z["name"]), _q(z["name"]))
        r.headers["X-Content-Type-Options"] = "nosniff"
        r.headers["Content-Security-Policy"] = "sandbox; default-src 'none'"
        r.headers["Cache-Control"] = "no-store"
        return r


ROUTE_HOOKS.append(_639zzzzzzzt_dateimanager_routes)      # Phase 2 (P8a): the web routes of this part, in part order (550)


# ---- the page /tausch: the file manager (script after the page of 639zzc; hooks window.TZFM / window.TZAPI) ------------------------
DM_CSS = """
.dm-on .tz-it{cursor:pointer}.dm-on .tz-it .ac{visibility:hidden}
.tz-it .dm-ck{display:none;position:absolute;top:6px;left:6px;z-index:2;width:26px;height:26px;border-radius:50%;border:2px solid #fff;background:#0007;color:#fff;font-size:15px;line-height:22px;text-align:center;box-shadow:0 1px 4px #0008}
.dm-on .tz-it .dm-ck{display:block}.tz-it.dm-sel{outline:3px solid var(--acc);outline-offset:-3px}.tz-it.dm-sel .dm-ck{background:var(--acc);border-color:var(--acc)}
.tz-list .tz-it .dm-ck{top:50%;margin-top:-13px}
.tz-it.dm-drop{outline:3px dashed var(--acc);outline-offset:-3px;background:var(--panel2)}.tz-crumb a.dm-drop{outline:2px dashed var(--acc);border-radius:6px}
.tz-it.dm-cut{opacity:.45}
#dm-bar{position:fixed;left:0;right:0;bottom:0;z-index:90;background:var(--panel);border-top:1px solid var(--line);box-shadow:0 -6px 18px #0005;padding:8px 10px;padding-bottom:max(8px,env(safe-area-inset-bottom));display:flex;flex-direction:column;gap:6px}
#dm-bar .hd{display:flex;align-items:center;gap:8px;font-size:14px}#dm-bar .hd b{flex:1;min-width:0}
#dm-bar .bt{display:grid;grid-template-columns:repeat(4,1fr);gap:6px}
@media (min-width:760px){#dm-bar{left:50%;right:auto;transform:translateX(-50%);width:min(980px,96vw);border-radius:14px 14px 0 0}#dm-bar .bt{grid-template-columns:repeat(8,1fr)}}
#dm-bar .bt button{min-height:44px;padding:4px 4px;font-size:12.5px;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:1px;line-height:1.15}
#dm-bar .bt button i{font-style:normal;font-size:17px}
#dm-bar .bt button:disabled{opacity:.35}
body.dm-barpad main{padding-bottom:170px}
#dm-undo{position:fixed;left:50%;transform:translateX(-50%);bottom:max(16px,env(safe-area-inset-bottom));z-index:95;display:flex;align-items:center;gap:10px;background:#1d2430;color:#fff;border-radius:12px;padding:8px 8px 8px 14px;box-shadow:0 4px 18px #0008;width:min(560px,94vw);font-size:14px;overflow:hidden}
#dm-undo span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}#dm-undo button{min-height:40px;white-space:nowrap}
#dm-undo i{position:absolute;left:0;bottom:0;height:3px;background:var(--acc);width:100%}
body.dm-barpad #dm-undo{bottom:calc(150px + env(safe-area-inset-bottom))}
.dm-sh{position:fixed;inset:0;z-index:130;background:rgba(0,0,0,.6);display:flex;align-items:flex-end;justify-content:center}
.dm-pn{background:var(--bg);color:var(--txt);width:min(640px,100vw);max-height:92vh;display:flex;flex-direction:column;border-radius:16px 16px 0 0;box-shadow:0 -8px 28px #0008;overflow:hidden}
@media (min-width:760px){.dm-sh{align-items:center}.dm-pn{border-radius:16px;max-height:86vh}}
.dm-pn .top{display:flex;align-items:center;gap:8px;padding:10px 12px;padding-top:max(10px,env(safe-area-inset-top));border-bottom:1px solid var(--line);background:var(--panel)}
.dm-pn .top b{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:16px}.dm-pn .top button{min-height:40px;min-width:44px}
.dm-pn .bd{flex:1;overflow:auto;padding:12px 14px;-webkit-overflow-scrolling:touch}
.dm-pn .ft{display:flex;gap:8px;justify-content:flex-end;flex-wrap:wrap;padding:10px 12px;padding-bottom:max(10px,env(safe-area-inset-bottom));border-top:1px solid var(--line);background:var(--panel)}
.dm-pn .ft button{min-height:44px;padding:6px 16px}
.dm-pn input[type=text]{width:100%;box-sizing:border-box;min-height:44px;font:inherit;font-size:16px;background:var(--field);color:var(--txt);border:1px solid var(--line);border-radius:10px;padding:8px 10px}
.dm-tree button{display:flex;width:100%;align-items:center;gap:8px;text-align:left;background:transparent;color:var(--txt);border:0;border-bottom:1px solid var(--line);border-radius:0;min-height:46px;padding:6px 4px;font:inherit;cursor:pointer}
.dm-tree button.on{background:var(--acc);color:#fff;border-radius:8px}.dm-tree button:disabled{opacity:.35;cursor:default}.dm-tree button span{flex:1;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
.dm-row{display:flex;gap:10px;align-items:center;padding:8px 0;border-bottom:1px solid var(--line)}.dm-row .ic{font-size:24px;width:34px;text-align:center;flex:none}
.dm-row .tx{flex:1;min-width:0}.dm-row .tx b{display:block;overflow:hidden;text-overflow:ellipsis;white-space:nowrap;font-size:14px}.dm-row .tx small{color:var(--mut);font-size:12px;display:block}
.dm-row button{min-height:40px;padding:4px 10px;flex:none}
@media (max-width:480px){.dm-row .dm-res span{display:none}.dm-row .dm-res{min-width:44px;font-size:18px}}
.dm-h3{margin:14px 0 4px;font-size:14px;color:var(--mut)}.dm-h3:first-child{margin-top:0}
.dm-kv{display:grid;grid-template-columns:auto 1fr;gap:6px 12px;font-size:14px}.dm-kv span{color:var(--mut)}.dm-kv b{font-weight:600;overflow-wrap:anywhere}
.dm-tool{display:flex;gap:8px;flex-wrap:wrap;margin:0 0 8px}
#dm-trashq{font-size:12.5px}#dm-trashq a{color:var(--acc2);cursor:pointer;text-decoration:underline}
"""

DM_JS = r"""<script>
// 639zzzzzzzt: the file manager of the digital backpack - select, the bar, move / copy / rename / trash / visibility / ZIP, info,
// drag & drop (PC), the trash, «undo». Uses window.TZAPI (639zzc) and is called through window.TZFM.
(function () {
  if (window.TZFM) return;
  Object.assign(I18N.de, /*DMDE*/{});
  const A = () => window.TZAPI, J = () => (A() && A().S.j) || {};
  const SEP = " › ";
  const E = (tag, cls, txt) => { const x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; };
  const B = (txt, cls, fn) => { const b = E("button", cls || "", txt); b.type = "button"; if (fn) b.onclick = fn; return b; };
  const st = document.createElement("style"); st.textContent = /*DMCSS*/""; document.head.appendChild(st);
  const M = {on: false, files: new Map(), dirs: new Map(), last: null, order: [], objs: new Map(), ut: 0};
  const api = async d => { const r = await post("/api/tausch", Object.assign({lang: LANG}, d)); return r || {ok: false}; };
  const err = r => A().msg("⚠ " + ((r && r.error) || t("error")), true);
  const n2 = n => n + " " + t(n === 1 ? "item" : "items");
  const where = (area, folder) => area === "mine" ? "👤 " + t("My files") : "📂 " + t("For everyone") + (folder ? SEP + folder : "");
  // ---- sheets (with ‹ Back and ✕ always visible) ----
  function sheet(title, build, foot) {
    const sh = E("div", "dm-sh"), pn = E("div", "dm-pn"), top = E("div", "top"), bd = E("div", "bd"), ft = E("div", "ft");
    const close = () => { sh.remove(); document.removeEventListener("keydown", esc); };
    const esc = e => { if (e.key === "Escape") close(); };
    top.append(B("‹ " + t("Back"), "sec dm-back", close), E("b", "", title), B("✕", "sec dm-x", close));
    top.lastChild.title = t("Close"); top.lastChild.setAttribute("aria-label", t("Close"));
    pn.append(top, bd); sh.appendChild(pn);
    sh.addEventListener("click", e => { if (e.target === sh) close(); });
    document.addEventListener("keydown", esc);
    build(bd, close);
    if (foot) { foot(ft, close); if (ft.children.length) pn.appendChild(ft); }
    document.body.appendChild(sh);
    return {sh, bd, close};
  }
  function ask(title, text, yes, fn) {
    sheet(title, bd => bd.appendChild(E("p", "", text)), (ft, close) => ft.append(B(t("Cancel"), "sec", close), B(yes, "", () => { close(); fn(); })));
  }
  function askName(title, val, fn) {
    sheet(title, (bd, close) => { const i = E("input"); i.type = "text"; i.value = val || ""; i.id = "dm-name"; i.autocomplete = "off"; bd.appendChild(i);
      i.addEventListener("keydown", e => { if (e.key === "Enter") { e.preventDefault(); const v = i.value.trim(); if (v) { close(); fn(v); } } });
      setTimeout(() => { i.focus(); const k = val ? val.lastIndexOf(".") : -1; try { i.setSelectionRange(0, k > 0 ? k : val.length); } catch (e) {} }, 60); },
      (ft, close) => ft.append(B(t("Cancel"), "sec", close), B("✓ " + t("OK"), "dm-ok", () => { const v = $("#dm-name").value.trim(); if (v) { close(); fn(v); } })));
  }
  // ---- undo: a bar for 10 s right after an action ----
  function undoBar(text, undo) {
    let u = $("#dm-undo"); if (u) u.remove(); clearTimeout(M.ut);
    if (!undo) { toast(text); return; }
    u = E("div"); u.id = "dm-undo"; const bar = E("i");
    u.append(E("span", "", text), B("↶ " + t("Undo"), "", async () => { u.remove(); clearTimeout(M.ut); const r = await api(undo); if (!r.ok) err(r); else toast("↶ " + t("Undone")); A().load(); }),
      B("✕", "sec", () => { u.remove(); clearTimeout(M.ut); }), bar);
    u.lastChild.previousSibling.title = t("Close");
    document.body.appendChild(u);
    bar.animate ? bar.animate([{width: "100%"}, {width: "0%"}], {duration: 10000, easing: "linear"}) : 0;
    M.ut = setTimeout(() => u.remove(), 10000);
  }
  // ---- selection ----
  const key = (o, dir) => (dir ? "d:" : "f:") + (dir ? o.name : o.id);
  const count = () => M.files.size + M.dirs.size;
  function setOn(on) { M.on = on; if (!on) { M.files.clear(); M.dirs.clear(); M.last = null; } bar(); mark(); }
  function toggle(o, dir, force) {
    const m = dir ? M.dirs : M.files, k = dir ? o.name : o.id;
    const want = force === undefined ? !m.has(k) : force;
    if (want) m.set(k, o); else m.delete(k);
    if (!M.on) M.on = true;
    if (!count() && force === undefined) { /* stays in the mode until «Cancel» */ }
    bar(); mark();
  }
  function range(o, dir) {
    const k = key(o, dir), a = M.order.findIndex(x => x.k === M.last), b = M.order.findIndex(x => x.k === k);
    if (a < 0 || b < 0) return toggle(o, dir, true);
    for (let i = Math.min(a, b); i <= Math.max(a, b); i++) toggle(M.order[i].o, M.order[i].dir, true);
  }
  function mark() {
    document.body.classList.toggle("dm-on", M.on);
    document.querySelectorAll("#tz-grid .tz-it").forEach(it => { const k = it.dataset.dmk; if (!k) return;
      const s = k[0] === "d" ? M.dirs.has(k.slice(2)) : M.files.has(k.slice(2)); it.classList.toggle("dm-sel", s);
      const c = it.querySelector(".dm-ck"); if (c) c.textContent = s ? "✓" : ""; it.setAttribute("aria-selected", s ? "true" : "false"); });
    const b = $("#dm-selb"); if (b) b.classList.toggle("on", M.on);
  }
  const selFiles = () => [...M.files.values()], selDirs = () => [...M.dirs.values()];
  function bar() {
    let b = $("#dm-bar");
    if (!M.on) { if (b) b.remove(); document.body.classList.remove("dm-barpad"); return; }
    if (!b) {
      b = E("div"); b.id = "dm-bar"; b.setAttribute("role", "toolbar");
      const hd = E("div", "hd"); hd.append(E("b", "", ""), B(t("All"), "sec", () => { (M.order || []).forEach(x => toggle(x.o, x.dir, true)); }),
        B("✕ " + t("Cancel"), "sec", () => setOn(false)));
      hd.children[2].id = "dm-cancel";
      const bt = E("div", "bt");
      const mk = (id, ic, txt, fn) => { const x = B("", "sec", fn); x.id = id; x.append(E("i", "", ic), E("span", "", t(txt))); x.title = t(txt); return x; };
      bt.append(mk("dm-mv", "✥", "Move", () => pick("move")), mk("dm-cp", "⧉", "Copy", () => pick("copy")), mk("dm-rn", "✎", "Rename", rename),
        mk("dm-rm", "🗑", "Delete", () => del(selFiles(), selDirs())), mk("dm-vis", "👁", "Everyone ⇄ only me", vis), mk("dm-zip", "⬇", "ZIP", zip),
        mk("dm-inf", "ℹ", "Info", info));
      b.append(hd, bt); document.body.appendChild(b); document.body.classList.add("dm-barpad");
    }
    const n = count(), fs = selFiles(), ds = selDirs(), j = J(), up = !!(j.can && (j.can.up || j.can.admin));
    b.querySelector(".hd b").textContent = n ? t("{n} selected").replace("{n}", n) : t("Tap files or folders to select them");
    const allMv = fs.every(f => f.mv) && ds.every(d => d.mv);
    $("#dm-mv").disabled = !n || !allMv;
    $("#dm-cp").disabled = !n || !up || fs.some(f => !f.dl);
    $("#dm-rn").disabled = n !== 1 || !allMv;
    $("#dm-rm").disabled = !n || fs.some(f => !f.rm) || ds.some(d => !d.rm);
    $("#dm-vis").disabled = !fs.length || ds.length > 0 || !fs.every(f => f.mv);
    $("#dm-zip").disabled = !n || fs.some(f => !f.dl);
    $("#dm-inf").disabled = n !== 1;
  }
  // ---- actions ----
  const sel = () => ({ids: selFiles().map(f => f.id), dirs: selDirs().map(d => d.name)});
  async function run(d, okText, undoable) {
    const r = await api(d);
    if (!r.ok) { err(r); if (r.undo && r.n) undoBar(n2(r.n), r.undo); A().load(); return r; }
    A().msg(""); setOn(false); undoBar(okText.replace("{n}", r.n != null ? r.n : ""), undoable ? r.undo : null); A().load(); return r;
  }
  function del(fs, ds) {
    if (!fs.length && !ds.length) return;
    const go = () => run(Object.assign({action: "trash"}, {ids: fs.map(f => f.id), dirs: ds.map(d => d.name)}), "🗑 " + t("{n} moved to the trash"), true);
    const deep = ds.reduce((s, d) => s + (d.deep || d.n || 0), 0);
    if (deep) ask(t("Delete"), t("Move the folder with {n} files to the trash?").replace("{n}", deep), "🗑 " + t("Delete"), go); else go();
  }
  function rename() {
    const f = selFiles()[0], d = selDirs()[0];
    if (f) askName(t("Rename"), f.name, v => run({action: "rename", id: f.id, name: v}, "✎ " + t("Renamed"), true));
    else if (d) askName(t("Rename folder"), d.name.split(SEP).pop(), v => run({action: "rename", dir: d.name, name: v}, "✎ " + t("Renamed"), true));
  }
  function vis() {
    const fs = selFiles(), toMine = fs.some(f => f.area !== "mine");
    run({action: "move", ids: fs.map(f => f.id), to_area: toMine ? "mine" : "all", to: ""}, (toMine ? "🔒 " + t("{n} now only for me") : "📂 " + t("{n} now for everyone")), true);
  }
  async function zip() {
    const r = await api(Object.assign({action: "zip"}, sel()));
    if (!r.ok) return err(r);
    const a = E("a"); a.href = r.url + "?lang=" + LANG; a.setAttribute("download", r.name || "Rucksack.zip"); document.body.appendChild(a); a.click(); a.remove();
    toast("⬇ " + t("ZIP: {n} files").replace("{n}", r.n) + " · " + A().fmt(r.size)); setOn(false);
  }
  async function info() {
    const f = selFiles()[0], d = selDirs()[0];
    const r = await api(f ? {action: "info", id: f.id} : {action: "info", dir: d.name});
    if (!r.ok) return err(r);
    sheet("ℹ " + (r.name || ""), bd => {
      const kv = E("div", "dm-kv"), row = (k, v) => { if (v === "" || v == null) return; kv.append(E("span", "", t(k)), E("b", "", String(v))); };
      if (r.dir) { row("Folder", r.name); row("Place", where("all", r.parent));
        row("Files", r.n); row("Subfolders", r.subs); row("Size", A().fmt(r.size)); row("Created", r.t ? A().when(r.t) : ""); row("By", r.by);
        if (r.fixed) row("Note", t("MoveEye uses this folder - it keeps its name and place.")); }
      else { row("Name", r.name); row("Size", A().fmt(r.size)); row("Type", (r.ext ? "." + r.ext + " · " : "") + t({image: "Picture", video: "Video", audio: "Sound", pdf: "PDF", doc: "Document", text: "Text", chat: "Chat", archive: "Archive", risky: "Download only", other: "File"}[r.kind] || "File"));
        row("Uploaded", A().when(r.t)); row("By", r.mine ? t("you") : r.by); if (r.ed_t) row("Changed", A().when(r.ed_t) + (r.ed_by ? " · " + r.ed_by : ""));
        row("Place", where(r.area, r.folder)); if (r.hist) row("Versions", r.hist + " · " + A().fmt(r.hist_size)); }
      bd.appendChild(kv);
    }, (ft, close) => ft.append(B("✓ " + t("OK"), "", close)));
  }
  // ---- choose the target folder ----
  function pick(what) {
    const fs = selFiles(), ds = selDirs(), j = J(), S = A().S, owner = !!(j.can && j.can.owner);
    let tgt = {area: S.area, to: S.area === "all" ? S.folder : ""};
    const dirs = (j.dirs_all || []).slice().sort((a, b) => a.name.localeCompare(b.name));
    const bad = n => ds.some(d => n === d.name || n.startsWith(d.name + SEP)) || (n.startsWith("🤖 Claude") && (n === "🤖 Claude" || n.startsWith("🤖 Claude" + SEP)) && !owner);
    const s = sheet((what === "move" ? "✥ " + t("Move to …") : "⧉ " + t("Copy to …")), bd => {
      bd.appendChild(E("div", "mut", n2(fs.length + ds.length) + " · " + t("Choose the target folder")));
      const tr_ = E("div", "dm-tree"); bd.appendChild(tr_);
      const opt = (label, area, to, depth, dis) => { const b = B("", "", () => { tgt = {area, to}; tr_.querySelectorAll("button").forEach(x => x.classList.remove("on")); b.classList.add("on"); });
        b.style.paddingLeft = (6 + depth * 18) + "px"; b.append(E("i", "", area === "mine" ? "👤" : depth ? "📁" : "📂"), E("span", "", label)); b.disabled = !!dis;
        if (tgt.area === area && tgt.to === to && !dis) b.classList.add("on"); b.dataset.to = to; b.dataset.area = area; tr_.appendChild(b); };
      opt(t("For everyone"), "all", "", 0, false);
      dirs.forEach(d => { const ps = d.name.split(SEP); opt(ps[ps.length - 1], "all", d.name, ps.length, bad(d.name)); });
      if (!ds.length) opt(t("My files"), "mine", "", 0, false);
    }, (ft, close) => ft.append(B(t("Cancel"), "sec", close), B(what === "move" ? "✥ " + t("Move here") : "⧉ " + t("Copy here"), "dm-ok", () => { close(); go(); })));
    const go = () => what === "move" ? run(Object.assign({action: "move", to_area: tgt.area, to: tgt.to}, sel()), "✥ " + t("{n} moved to «{w}»").replace("{w}", where(tgt.area, tgt.to)), true)
      : run(Object.assign({action: "copy", to_area: tgt.area, to: tgt.to}, sel()), "⧉ " + t("{n} copied"), false);
    return s;
  }
  // ---- the trash ----
  async function trash() {
    const r = await api({action: "trash_list"});
    if (!r.ok) return err(r);
    const s = sheet("🗑 " + t("Trash"), bd => {
      bd.appendChild(E("div", "mut", t("Deleted files stay {n} days, then they are gone for good.").replace("{n}", r.days) + " " + t("Taking up: {s}").replace("{s}", A().fmt(r.size || 0))));
      const all = r.items.filter(x => x.area === "all" && !x.grp), mine = r.items.filter(x => x.area === "mine");
      const row = (ic, name, sub, can, onR, onP) => { const w = E("div", "dm-row"), tx = E("div", "tx"); tx.append(E("b", "", name), E("small", "", sub));
        w.append(E("div", "ic", ic), tx); if (can) { const rb = B("↶", "sec dm-res", onR); rb.appendChild(E("span", "", " " + t("Restore"))); rb.title = t("Restore"); w.appendChild(rb); if (onP) { const p = B("✕", "sec dm-pur", onP); p.title = t("Delete for good"); w.appendChild(p); } }
        return w; };
      const sub = x => where(x.area, x.folder) + " · " + t("deleted {w} by {b}").replace("{w}", A().when(x.t)).replace("{b}", x.by || "?") + " · " + t("{n} days left").replace("{n}", x.left);
      const act = async (d, txt) => { const q = await api(d); if (!q.ok) return err(q); toast(txt); s.close(); A().load(); trash(); };
      bd.appendChild(E("h3", "dm-h3", "📂 " + t("For everyone")));
      if (!all.length && !r.groups.length) bd.appendChild(E("div", "mut", t("Empty.")));
      r.groups.forEach(g => bd.appendChild(row("📁", g.name.split(SEP).pop() + " (" + g.n + ")", "📂 " + g.name + " · " + t("deleted {w} by {b}").replace("{w}", A().when(g.t)).replace("{b}", g.by || "?") + " · " + t("{n} days left").replace("{n}", g.left),
        g.can, () => act({action: "untrash", grps: [g.grp]}, "↶ " + g.name), g.purge ? () => ask(t("Delete for good"), g.name, "✕ " + t("Delete for good"), () => act({action: "purge", grps: [g.grp]}, "✕ " + g.name)) : null)));
      all.forEach(x => bd.appendChild(row(A().KIC[x.kind] || "📦", x.name, sub(x) + (x.mine ? "" : " · " + x.owner), x.can, () => act({action: "untrash", ids: [x.id]}, "↶ " + x.name),
        () => ask(t("Delete for good"), x.name, "✕ " + t("Delete for good"), () => act({action: "purge", ids: [x.id]}, "✕ " + x.name)))));
      bd.appendChild(E("h3", "dm-h3", "🔒 " + t("Only for me")));
      if (!mine.length) bd.appendChild(E("div", "mut", t("Empty.")));
      const owners = [...new Set(mine.map(x => x.mine ? "" : x.owner))];
      owners.forEach(o => { if (r.admin && owners.length > 1) bd.appendChild(E("div", "mut", o ? "👤 " + o : "👤 " + t("you")));
        mine.filter(x => (x.mine ? "" : x.owner) === o).forEach(x => bd.appendChild(row(A().KIC[x.kind] || "📦", x.name, sub(x), x.can, () => act({action: "untrash", ids: [x.id]}, "↶ " + x.name),
          () => ask(t("Delete for good"), x.name, "✕ " + t("Delete for good"), () => act({action: "purge", ids: [x.id]}, "✕ " + x.name))))); });
    }, (ft, close) => { if (r.admin && (r.items.length || r.groups.length)) { const e = B("🗑 " + t("Empty the trash"), "dm-empty", () => ask(t("Empty the trash"), t("Delete everything in the trash for good? This cannot be undone."), "🗑 " + t("Empty the trash"),
        async () => { const q = await api({action: "empty"}); if (!q.ok) return err(q); toast("🗑 " + t("The trash is empty.")); close(); A().load(); })); e.style.background = "var(--red)"; ft.appendChild(e); }
      ft.appendChild(B("✓ " + t("OK"), "", close)); });
    s.sh.id = "dm-trash";
  }
  // ---- drag & drop (PC): tiles onto folders or the path bar ----
  const DT = "application/x-moveeye-tausch";
  function dragData(o, dir) {
    const inSel = dir ? M.dirs.has(o.name) : M.files.has(o.id);
    return inSel ? sel() : (dir ? {ids: [], dirs: [o.name]} : {ids: [o.id], dirs: []});
  }
  function dropOn(node, to) {
    node.addEventListener("dragover", e => { if (![...(e.dataTransfer.types || [])].includes(DT)) return; e.preventDefault(); e.dataTransfer.dropEffect = "move"; node.classList.add("dm-drop"); });
    node.addEventListener("dragleave", () => node.classList.remove("dm-drop"));
    node.addEventListener("drop", e => { node.classList.remove("dm-drop"); if (![...(e.dataTransfer.types || [])].includes(DT)) return; e.preventDefault(); e.stopPropagation();
      let d = null; try { d = JSON.parse(e.dataTransfer.getData(DT)); } catch (x) {} if (!d) return;
      if ((d.dirs || []).some(n => to === n || to.startsWith(n + SEP))) return toast("⚠ " + t("A folder cannot go into itself."));
      run({action: "move", ids: d.ids || [], dirs: d.dirs || [], to_area: "all", to}, "✥ " + t("{n} moved to «{w}»").replace("{w}", where("all", to)), true); });
  }
  // ---- hooks from the page of 639zzc ----
  window.TZFM = {
    item(it, o, dir) {
      it.dataset.dmk = key(o, dir); const ck = E("span", "dm-ck"); it.appendChild(ck);
      M.objs.set(key(o, dir), {o, dir});
      it.querySelectorAll("img").forEach(i => { i.draggable = false; });
      let lp = 0, lpFired = false;
      it.addEventListener("click", e => {
        if (lpFired) { lpFired = false; e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation(); return; }
        const pc = e.ctrlKey || e.metaKey || e.shiftKey;
        if (!M.on && !pc) return;
        e.preventDefault(); e.stopPropagation(); e.stopImmediatePropagation();
        if (e.shiftKey && M.last) range(o, dir); else toggle(o, dir);
        M.last = key(o, dir);
      }, true);
      it.addEventListener("touchstart", () => { clearTimeout(lp); lp = setTimeout(() => { lpFired = true; if (!M.on) setOn(true); toggle(o, dir, true); M.last = key(o, dir); }, 550); }, {passive: true});
      ["touchend", "touchmove", "touchcancel"].forEach(ev => it.addEventListener(ev, () => clearTimeout(lp), {passive: true}));
      it.addEventListener("contextmenu", e => { if (lpFired || M.on) e.preventDefault(); });
      if (o.mv && !("ontouchstart" in window && !matchMedia("(pointer:fine)").matches)) {
        it.draggable = true;
        it.addEventListener("dragstart", e => { const d = dragData(o, dir); e.dataTransfer.setData(DT, JSON.stringify(d)); e.dataTransfer.effectAllowed = "move"; it.classList.add("dm-cut"); });
        it.addEventListener("dragend", () => it.classList.remove("dm-cut"));
      }
      if (dir) dropOn(it, o.name);
    },
    painted() {
      const S = A().S, j = J();
      // the order for Shift: as shown (folders first) - rebuilt with every paint
      M.order = [...document.querySelectorAll("#tz-grid [data-dmk]")].map(it => Object.assign({k: it.dataset.dmk}, M.objs.get(it.dataset.dmk))).filter(x => x.o);
      // keep the selection to what is still there (with fresh data)
      const now = new Map(M.order.map(x => [x.k, x.o]));
      [...M.files.keys()].forEach(k => { const o = now.get("f:" + k); if (o) M.files.set(k, o); else M.files.delete(k); });
      [...M.dirs.keys()].forEach(k => { const o = now.get("d:" + k); if (o) M.dirs.set(k, o); else M.dirs.delete(k); });
      // the tools: «☑ Select» and «🗑 Trash»; the space with the trash
      let sb = $("#dm-selb");
      if (!sb) { sb = B(t("Select"), "u-lnk", () => setOn(!M.on)); sb.id = "dm-selb";
        const tb = B("", "u-lnk", trash); tb.id = "dm-trashb"; $("#tz-acts").append(sb, tb); }
      sb.hidden = !j.subdirs;
      const tb = $("#dm-trashb"); tb.hidden = !j.trash; if (j.trash) tb.textContent = t("Trash") + (j.trash.n ? " (" + j.trash.n + ")" : "");
      let tq = $("#dm-trashq");
      if (!tq) { tq = E("div", "tz-qt mut"); tq.id = "dm-trashq"; $("#tz-quota").appendChild(tq); }
      const q = j.quota || {};
      tq.hidden = !j.trash; tq.textContent = "";
      if (j.trash) { tq.append(E("span", "", "🗑 " + t("Trash") + ": " + A().fmt(q.trash || 0) + " · " + t("counts in the space, gone after {n} days").replace("{n}", 30)));
        if (q.free !== undefined) tq.append(E("span", "", "💾 " + t("{a} used · {b} free").replace("{a}", A().fmt(q.used || 0)).replace("{b}", A().fmt(Math.max(0, Math.min((q.total || 0) - (q.used || 0), (q.free || 0) - (q.min_free || 0)))))));
        const a = E("a", "", t("Open the trash")); a.onclick = trash; tq.appendChild(a); }
      // the path bar takes drops (PC)
      document.querySelectorAll("#tz-crumb a").forEach((a, i, all) => { if (a.dataset.dm) return; a.dataset.dm = 1; const ps = S.folder.split(SEP); dropOn(a, i === 0 ? "" : ps.slice(0, i).join(SEP)); });
      mark(); bar();
    },
    del(fs, ds) { return del(fs, ds); },
    trash, setOn, sel: () => sel()
  };
  addEventListener("keydown", e => { if (e.key === "Escape" && M.on && !document.querySelector(".dm-sh")) setOn(false);
    if ((e.key === "a" || e.key === "A") && (e.ctrlKey || e.metaKey) && !/INPUT|TEXTAREA/.test((document.activeElement || {}).tagName || "") && !document.querySelector(".dm-sh, .tz-lb")) {
      e.preventDefault(); if (!M.on) setOn(true); M.order.forEach(x => toggle(x.o, x.dir, true)); } });
  ["#tz-t-all", "#tz-t-mine"].forEach(s => { const b = $(s); if (b) b.addEventListener("click", () => setOn(false)); });
  const cr = $("#tz-crumb"); if (cr) cr.addEventListener("click", () => setOn(false));
  if (window.tzRepaint) window.tzRepaint();                    // the list may already stand (this script comes later)
})();
</script>"""

_tausch_page_html_dm = tausch_page_html


# wraps: tausch_page_html (639zzc, 639zzzzo, 639zzzzv)
def tausch_page_html():                                     # + 639zzzzzzzt: the file manager
    out = _tausch_page_html_dm()
    i = out.rfind("</body>")
    if i < 0 or "window.TZFM = {" in out:
        return out
    js = (DM_JS.replace("/*DMDE*/{}", json.dumps(_DM_DE, ensure_ascii=False).replace("</", "<\\/"), 1)
          .replace('/*DMCSS*/""', json.dumps(DM_CSS, ensure_ascii=False).replace("</", "<\\/"), 1))
    return out[:i] + js + out[i:]


# ---- texts (English key: Deutsch, français, italiano, rumantsch) -----------------------------------------------------------------
_HX_DM = {
    "Select": ("Auswählen", "Sélectionner", "Seleziona", "Tscherner"),
    "Tap files or folders to select them": ("Dateien oder Ordner antippen, um sie auszuwählen", "Touche des fichiers ou dossiers pour les sélectionner",
                                            "Tocca file o cartelle per selezionarli", "Tutga datotecas u ordinaturs per als tscherner"),
    "{n} selected": ("{n} ausgewählt", "{n} sélectionné(s)", "{n} selezionati", "{n} tschernids"),
    "All": ("Alle", "Tout", "Tutti", "Tuts"),
    "Move": ("Verschieben", "Déplacer", "Sposta", "Spustar"),
    "Copy": ("Kopieren", "Copier", "Copia", "Copiar"),
    "Rename": ("Umbenennen", "Renommer", "Rinomina", "Renumnar"),
    "Rename folder": ("Ordner umbenennen", "Renommer le dossier", "Rinomina cartella", "Renumnar l’ordinatur"),
    "Everyone ⇄ only me": ("Für alle ⇄ Nur ich", "Pour tous ⇄ Moi seul", "Per tutti ⇄ Solo io", "Per tuts ⇄ Mo jau"),
    "ZIP": ("ZIP", "ZIP", "ZIP", "ZIP"),
    "Info": ("Info", "Info", "Info", "Info"),
    "Back": ("Zurück", "Retour", "Indietro", "Enavos"),
    "Close": ("Schliessen", "Fermer", "Chiudi", "Serrar"),
    "OK": ("OK", "OK", "OK", "OK"),
    "Undo": ("Rückgängig", "Annuler", "Annulla", "Revocar"),
    "Undone": ("Rückgängig gemacht", "Annulé", "Annullato", "Revocà"),
    "item": ("Element", "élément", "elemento", "element"),
    "items": ("Elemente", "éléments", "elementi", "elements"),
    "{n} moved to the trash": ("{n} in den Papierkorb gelegt", "{n} mis à la corbeille", "{n} spostati nel cestino", "{n} mess en il chanaster"),
    "Move the folder with {n} files to the trash?": ("Den Ordner mit {n} Dateien in den Papierkorb legen?", "Mettre le dossier avec {n} fichiers à la corbeille ?",
                                                      "Spostare la cartella con {n} file nel cestino?", "Metter l’ordinatur cun {n} datotecas en il chanaster?"),
    "Renamed": ("Umbenannt", "Renommé", "Rinominato", "Renumnà"),
    "{n} now only for me": ("{n} jetzt nur für mich", "{n} maintenant pour moi seul", "{n} ora solo per me", "{n} ussa mo per mai"),
    "{n} now for everyone": ("{n} jetzt für alle", "{n} maintenant pour tous", "{n} ora per tutti", "{n} ussa per tuts"),
    "ZIP: {n} files": ("ZIP: {n} Dateien", "ZIP : {n} fichiers", "ZIP: {n} file", "ZIP: {n} datotecas"),
    "Folder": ("Ordner", "Dossier", "Cartella", "Ordinatur"),
    "Place": ("Ort", "Emplacement", "Posizione", "Lieu"),
    "Files": ("Dateien", "Fichiers", "File", "Datotecas"),
    "Subfolders": ("Unterordner", "Sous-dossiers", "Sottocartelle", "Sutordinaturs"),
    "Size": ("Grösse", "Taille", "Dimensione", "Grondezza"),
    "Created": ("Angelegt", "Créé", "Creato", "Creà"),
    "By": ("Von", "Par", "Da", "Da"),
    "Note": ("Hinweis", "Remarque", "Nota", "Indicaziun"),
    "Name": ("Name", "Nom", "Nome", "Num"),
    "Type": ("Art", "Type", "Tipo", "Gener"),
    "Uploaded": ("Hochgeladen", "Envoyé", "Caricato", "Chargià si"),
    "Changed": ("Geändert", "Modifié", "Modificato", "Midà"),
    "Versions": ("Versionen", "Versions", "Versioni", "Versiuns"),
    "Picture": ("Bild", "Image", "Immagine", "Maletg"),
    "Video": ("Video", "Vidéo", "Video", "Video"),
    "PDF": ("PDF", "PDF", "PDF", "PDF"),
    "Document": ("Dokument", "Document", "Documento", "Document"),
    "Text": ("Text", "Texte", "Testo", "Text"),
    "Chat": ("Chat", "Chat", "Chat", "Chat"),
    "Archive": ("Archiv", "Archive", "Archivio", "Archiv"),
    "Download only": ("Nur zum Herunterladen", "Seulement à télécharger", "Solo da scaricare", "Mo per telechargiar"),
    "File": ("Datei", "Fichier", "File", "Datoteca"),
    "Move to …": ("Verschieben nach …", "Déplacer vers …", "Sposta in …", "Spustar en …"),
    "Copy to …": ("Kopieren nach …", "Copier vers …", "Copia in …", "Copiar en …"),
    "Choose the target folder": ("Zielordner wählen", "Choisis le dossier cible", "Scegli la cartella di destinazione", "Tscherna l’ordinatur da destinaziun"),
    "Move here": ("Hierhin verschieben", "Déplacer ici", "Sposta qui", "Spustar qua"),
    "Copy here": ("Hierhin kopieren", "Copier ici", "Copia qui", "Copiar qua"),
    "{n} moved to «{w}»": ("{n} verschoben nach «{w}»", "{n} déplacé(s) vers «{w}»", "{n} spostati in «{w}»", "{n} spustà en «{w}»"),
    "{n} copied": ("{n} kopiert", "{n} copié(s)", "{n} copiati", "{n} copià"),
    "Trash": ("Papierkorb", "Corbeille", "Cestino", "Chanaster"),
    "Deleted files stay {n} days, then they are gone for good.": ("Gelöschte Dateien bleiben {n} Tage, dann sind sie endgültig weg.",
        "Les fichiers supprimés restent {n} jours, puis ils disparaissent définitivement.", "I file eliminati restano {n} giorni, poi spariscono definitivamente.",
        "Datotecas stizzadas restan {n} dis, lura èn ellas definitivamain davent."),
    "Taking up: {s}": ("Belegt: {s}", "Occupe : {s}", "Occupa: {s}", "Occupà: {s}"),
    "Restore": ("Wiederherstellen", "Restaurer", "Ripristina", "Restaurar"),
    "Delete for good": ("Endgültig löschen", "Supprimer définitivement", "Elimina definitivamente", "Stizzar definitivamain"),
    "deleted {w} by {b}": ("gelöscht {w} von {b}", "supprimé {w} par {b}", "eliminato {w} da {b}", "stizzà {w} da {b}"),
    "{n} days left": ("noch {n} Tage", "encore {n} jours", "ancora {n} giorni", "anc {n} dis"),
    "Empty.": ("Leer.", "Vide.", "Vuoto.", "Vid."),
    "Only for me": ("Nur für mich", "Seulement pour moi", "Solo per me", "Mo per mai"),
    "Empty the trash": ("Papierkorb leeren", "Vider la corbeille", "Svuota il cestino", "Svidar il chanaster"),
    "Delete everything in the trash for good? This cannot be undone.": ("Alles im Papierkorb endgültig löschen? Das lässt sich nicht rückgängig machen.",
        "Supprimer définitivement tout le contenu de la corbeille ? Impossible d’annuler.", "Eliminare definitivamente tutto nel cestino? Non si può annullare.",
        "Stizzar definitivamain tut en il chanaster? Quai na po betg vegnir revocà."),
    "The trash is empty.": ("Der Papierkorb ist leer.", "La corbeille est vide.", "Il cestino è vuoto.", "Il chanaster è vid."),
    "counts in the space, gone after {n} days": ("zählt zum Platz, nach {n} Tagen weg", "compte dans l’espace, effacé après {n} jours",
                                                 "conta nello spazio, eliminato dopo {n} giorni", "dumbra tar la plazza, davent suenter {n} dis"),
    "{a} used · {b} free": ("{a} belegt · {b} frei", "{a} utilisé · {b} libre", "{a} occupato · {b} libero", "{a} occupà · {b} liber"),
    "Open the trash": ("Papierkorb öffnen", "Ouvrir la corbeille", "Apri il cestino", "Avrir il chanaster"),
    # device
    "The folder path is too long.": ("Der Ordner-Pfad ist zu lang.", "Le chemin du dossier est trop long.", "Il percorso della cartella è troppo lungo.",
                                     "Il percurs da l’ordinatur è memia lung."),
    "Too many folder levels.": ("Zu viele Ordner-Ebenen.", "Trop de niveaux de dossiers.", "Troppi livelli di cartelle.", "Memia blers nivels d’ordinaturs."),
    "This path is not allowed.": ("Dieser Pfad ist nicht erlaubt.", "Ce chemin n’est pas autorisé.", "Questo percorso non è consentito.", "Quest percurs n’è betg lubì."),
    "Only the owner changes the folder «🤖 Claude» here.": ("Den Ordner «🤖 Claude» ändert hier nur der Besitzer.", "Seul le propriétaire modifie ici le dossier «🤖 Claude».",
                                                          "Qui solo il proprietario modifica la cartella «🤖 Claude».", "L’ordinatur «🤖 Claude» mida qua mo il possessur."),
    "Only the person who deleted it (or the administrator) may restore this folder.": (
        "Nur wer ihn gelöscht hat (oder der Administrator) darf diesen Ordner wiederherstellen.",
        "Seule la personne qui l’a supprimé (ou l’administrateur) peut restaurer ce dossier.",
        "Solo chi l’ha eliminata (o l’amministratore) può ripristinare questa cartella.",
        "Mo tgi che l’ha stizzà (u l’administratur) dastga restaurar quest ordinatur."),
    "Only the person who uploaded it (or the administrator) may restore this file.": (
        "Nur wer sie hochgeladen hat (oder der Administrator) darf diese Datei wiederherstellen.",
        "Seule la personne qui l’a envoyé (ou l’administrateur) peut restaurer ce fichier.",
        "Solo chi l’ha caricato (o l’amministratore) può ripristinare questo file.",
        "Mo tgi che l’ha chargià si (u l’administratur) dastga restaurar questa datoteca."),
    "Only the administrator may delete this for good.": ("Endgültig löschen darf das nur der Administrator.", "Seul l’administrateur peut supprimer cela définitivement.",
                                                          "Solo l’amministratore può eliminarlo definitivamente.", "Mo l’administratur dastga stizzar quai definitivamain."),
    "Only the administrator may empty the trash.": ("Nur der Administrator darf den Papierkorb leeren.", "Seul l’administrateur peut vider la corbeille.",
                                                    "Solo l’amministratore può svuotare il cestino.", "Mo l’administratur dastga svidar il chanaster."),
    "You may not delete «{n}».": ("Du darfst «{n}» nicht löschen.", "Tu ne peux pas supprimer «{n}».", "Non puoi eliminare «{n}».", "Ti na dastgas betg stizzar «{n}»."),
    "You may not change this file.": ("Du darfst diese Datei nicht ändern.", "Tu ne peux pas modifier ce fichier.", "Non puoi modificare questo file.",
                                      "Ti na dastgas betg midar questa datoteca."),
    "You may not change this folder.": ("Du darfst diesen Ordner nicht ändern.", "Tu ne peux pas modifier ce dossier.", "Non puoi modificare questa cartella.",
                                        "Ti na dastgas betg midar quest ordinatur."),
    "You may not change «{n}».": ("Du darfst «{n}» nicht ändern.", "Tu ne peux pas modifier «{n}».", "Non puoi modificare «{n}».", "Ti na dastgas betg midar «{n}»."),
    "MoveEye uses this folder - it keeps its name and place.": ("MoveEye braucht diesen Ordner – er behält Namen und Ort.",
        "MoveEye utilise ce dossier – il garde son nom et sa place.", "MoveEye usa questa cartella – mantiene nome e posizione.",
        "MoveEye dovra quest ordinatur – el mantegna num e lieu."),
    "Folders cannot be private - only files.": ("Ordner können nicht privat sein – nur Dateien.", "Les dossiers ne peuvent pas être privés – seulement les fichiers.",
                                                "Le cartelle non possono essere private – solo i file.", "Ordinaturs na pon betg esser privats – mo datotecas."),
    "A folder cannot go into itself.": ("Ein Ordner kann nicht in sich selbst.", "Un dossier ne peut pas aller dans lui-même.", "Una cartella non può andare in se stessa.",
                                        "In ordinatur na po betg ir en sasez."),
    "Nothing selected.": ("Nichts ausgewählt.", "Rien de sélectionné.", "Niente selezionato.", "Nagut tschernì."),
    "Nothing to download.": ("Nichts zum Herunterladen.", "Rien à télécharger.", "Niente da scaricare.", "Nagut da telechargiar."),
    "Too big for one ZIP (at most {n}, {k} files) - choose fewer.": ("Zu gross für eine ZIP (höchstens {n}, {k} Dateien) – weniger wählen.",
        "Trop grand pour un ZIP (au plus {n}, {k} fichiers) – choisis-en moins.", "Troppo grande per uno ZIP (al massimo {n}, {k} file) – scegline meno.",
        "Memia grond per in ZIP (maximalmain {n}, {k} datotecas) – tscherna damain."),
    "This download has expired - choose the files again.": ("Dieser Download ist abgelaufen – die Dateien nochmals wählen.",
        "Ce téléchargement a expiré – choisis à nouveau les fichiers.", "Questo download è scaduto – scegli di nuovo i file.",
        "Quest download è scadì – tscherna anc ina giada las datotecas."),
}
hx_register(_HX_DM)
_DM_DE = {_k: _v[0] for _k, _v in _HX_DM.items()}
for _k in ("For everyone", "My files", "Delete", "Cancel", "error", "you", "Sound"):    # keys of 639zzc / others used here
    if DE.get(_k):
        _DM_DE.setdefault(_k, DE[_k])


# ---- the manual (5 languages): one point in «Digitaler Rucksack» -------------------------------------------------------------------
_HELP_DM = {
    "de": ('<li><b>Dateimanager:</b> «☑ Auswählen» (oder lange drücken; am PC Strg / ⌘ und Shift) – unten erscheint eine Leiste: ✥ Verschieben '
           '(Zielordner wählen), ⧉ Kopieren, ✎ Umbenennen, 🗑 Löschen, 👁 «Für alle ⇄ Nur ich», ⬇ ZIP, ℹ Info. Ordner lassen sich umbenennen und mit '
           'Inhalt verschieben, Unterordner gibt es überall. Am PC Dateien und Ordner auf einen Ordner oder die Pfadleiste ziehen. Gleicher Name am Ziel → '
           '«Name (2)». Direkt danach «↶ Rückgängig» (10 Sekunden). Rechte: eigene Dateien ändert, wer hochladen darf; fremde und private nur «Dateien: alles '
           'verwalten». Den Ordner «🤖 Claude» ändert hier nur der Besitzer.</li>'
           '<li><b>🗑 Papierkorb:</b> Gelöschtes bleibt 30 Tage (getrennt «Für alle» / «Nur für mich»), zählt zum Platz, lässt sich an den alten Ort '
           'wiederherstellen (ein gelöschter Ordner als Ganzes); danach automatisch weg (im Protokoll). Endgültig löschen: eigene Dateien selbst, alles und '
           '«Papierkorb leeren» der Administrator.</li>'),
    "en": ('<li><b>File manager:</b> «☑ Select» (or press long; on a PC Ctrl / ⌘ and Shift) – a bar appears at the bottom: ✥ Move (choose the target '
           'folder), ⧉ Copy, ✎ Rename, 🗑 Delete, 👁 «Everyone ⇄ only me», ⬇ ZIP, ℹ Info. Folders can be renamed and moved with their content, subfolders '
           'exist everywhere. On a PC drag files and folders onto a folder or the path bar. Same name at the target → «Name (2)». Right after it «↶ Undo» (10 '
           'seconds). Rights: who may upload changes his own files; others\' and private ones only «Files: manage all». The folder «🤖 Claude» is changed '
           'here only by the owner.</li>'
           '<li><b>🗑 Trash:</b> deleted things stay 30 days (separately «For everyone» / «Only for me»), count in the space and can be restored to the old '
           'place (a deleted folder as a whole); then they are gone by themselves (in the log). Delete for good: own files yourself, everything and «Empty '
           'the trash» the administrator.</li>'),
    "fr": ('<li><b>Gestionnaire de fichiers :</b> «☑ Sélectionner» (ou appui long ; sur PC Ctrl / ⌘ et Maj) – une barre en bas : ✥ Déplacer, ⧉ Copier, '
           '✎ Renommer, 🗑 Supprimer, 👁 «Pour tous ⇄ Moi seul», ⬇ ZIP, ℹ Info. Dossiers renommables et déplaçables avec leur contenu, sous-dossiers partout ; '
           'sur PC glisser sur un dossier ou la barre du chemin. Même nom → «Nom (2)». Juste après «↶ Annuler» (10 s).</li>'
           '<li><b>🗑 Corbeille :</b> 30 jours (séparément «Pour tous» / «Seulement pour moi»), compte dans l’espace, restauration à l’ancien endroit ; '
           'ensuite effacé automatiquement. Vider : l’administrateur.</li>'),
    "it": ('<li><b>Gestione file:</b> «☑ Seleziona» (o pressione lunga; su PC Ctrl / ⌘ e Maiusc) – una barra in basso: ✥ Sposta, ⧉ Copia, ✎ Rinomina, '
           '🗑 Elimina, 👁 «Per tutti ⇄ Solo io», ⬇ ZIP, ℹ Info. Cartelle rinominabili e spostabili con il contenuto, sottocartelle ovunque; su PC trascinare '
           'su una cartella o sulla barra del percorso. Stesso nome → «Nome (2)». Subito dopo «↶ Annulla» (10 s).</li>'
           '<li><b>🗑 Cestino:</b> 30 giorni (separato «Per tutti» / «Solo per me»), conta nello spazio, ripristino nel posto di prima; poi eliminato '
           'automaticamente. Svuotare: l’amministratore.</li>'),
    "rm": ('<li><b>Administraziun da datotecas:</b> «☑ Tscherner» (u smatgar ditg; sin il PC Ctrl / ⌘ e Shift) – ina trav sut: ✥ Spustar, ⧉ Copiar, '
           '✎ Renumnar, 🗑 Stizzar, 👁 «Per tuts ⇄ Mo jau», ⬇ ZIP, ℹ Info. Ordinaturs renumnabels e spustabels cun il cuntegn, sutordinaturs dapertut; sin il PC '
           'trair sin in ordinatur u la trav dal percurs. Il medem num → «Num (2)». Directamain suenter «↶ Revocar» (10 s).</li>'
           '<li><b>🗑 Chanaster:</b> 30 dis (separà «Per tuts» / «Mo per mai»), dumbra tar la plazza, restaurar al lieu da pli baud; lura stizzà '
           'automaticamain. Svidar: l’administratur.</li>'),
}


def _help_dm(doc, lang):
    if "Dateimanager:" in doc or "File manager:" in doc or _HELP_DM[lang][:40] in doc:
        return doc
    i = doc.find('<section id="tausch"')
    j = doc.find("</ul></section>", i) if i >= 0 else -1
    return doc[:j] + _HELP_DM[lang] + doc[j:] if j >= 0 else doc


_hp_en_dm = HELP_PAGE.find('<div lang="en">')
if _hp_en_dm > 0:
    HELP_PAGE = _help_dm(HELP_PAGE[:_hp_en_dm], "de") + _help_dm(HELP_PAGE[_hp_en_dm:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_dm(HELP_X[_L], _L)


# ---- self-test (werkzeuge/dateimanager_test.py tests the web side and the browser) ----------------------------------------------------
def dm_selftest():
    keep = {k: CFG.get(k) for k in ("tausch_on", "tausch_block_exec", "tausch_total_gb", "tausch_file_mb", "tausch_user_gb", "tausch_free_gb", "lang")}
    keepTZ = {k: TZ.get(k) for k in ("root", "files", "folders", "ups", "rate", "push", "root_test", "chats", "push_manual", "trash", "trash_root", "tgroups",
                                     "dm_zip", "dm_exp_t", "dm_now_off", "dm_timer")}
    g = globals()
    sv = {k: g[k] for k in ("tausch_disk_free", "log_event", "tausch_thumb_queue", "tausch_push_note")}
    tmp = tempfile.mkdtemp(prefix="mw_dm_")
    logs = []
    try:
        g["log_event"] = lambda kind, txt, *a, **k: logs.append(txt)
        g["tausch_thumb_queue"] = lambda fid: None
        g["tausch_push_note"] = lambda *a, **k: None
        g["tausch_disk_free"] = lambda p: 50 * TZ_GB
        CFG.update(tausch_on=True, tausch_block_exec=True, tausch_total_gb=5.0, tausch_file_mb=200.0, tausch_user_gb=1.0, tausch_free_gb=2.0, lang="de")
        TZ.update(root=None, files=None, folders=None, ups={}, rate={}, push={}, root_test=tmp, chats={}, trash=None, trash_root=None, tgroups={},
                  dm_zip={}, dm_exp_t=0.0, dm_now_off=0.0, dm_timer=True)
        P = lambda r: tausch_imply(ROLE_PERMS.get(r, ()))
        anna = {"key": "anna", "name": "Anna", "admin": False, "perms": P("family"), "is_admin": False}
        bob = {"key": "bob", "name": "Bob", "admin": False, "perms": P("family"), "is_admin": False}
        adm = {"key": "admin", "name": "Admin", "admin": True, "perms": set(TZ_PERMS), "is_admin": True}

        def put(who, name, area="all", folder="", data=b"hallo"):
            ok_, e, r = tausch_up_start(who, {"name": name, "size": len(data), "area": area, "folder": folder})
            assert ok_, e
            assert tausch_up_chunk(who, r["id"], 0, data)[0]
            ok_, e, r = tausch_up_finish(who, r["id"])
            assert ok_, e
            return r["file"]["id"]
        assert tausch_mkdir(anna, "Ferien")[0] and tausch_mkdir(anna, "Tag 1", parent="Ferien")[0], "subfolders everywhere"
        assert not tausch_mkdir(anna, "a › b", parent="Ferien")[0] and not tausch_mkdir(anna, "x", parent="gibt es nicht")[0]
        a1 = put(anna, "Bild.jpg", folder="Ferien › Tag 1")
        a2 = put(anna, "Bild.jpg", folder="Ferien")
        b1 = put(bob, "Bob.txt")
        # rename: conflict «(2)», programs, rights
        ok_, e, r = dm_rename(anna, {"id": a2, "name": "Bild.jpg"})
        assert ok_ and r["name"] == "Bild.jpg"
        assert dm_move(anna, {"ids": [a2], "to": "Ferien › Tag 1"})[0] and TZ["files"][a2]["name"] == "Bild (2).jpg", TZ["files"][a2]
        assert not dm_rename(anna, {"id": a2, "name": "x.exe"})[0] and not dm_rename(anna, {"id": b1, "name": "y.txt"})[0], "programs / others' files"
        assert dm_rename(adm, {"id": b1, "name": "../../etc/passwd"})[2]["name"] == "passwd", "a name, never a path"
        # move a folder: never into itself; with content; undo
        assert not dm_move(anna, {"dirs": ["Ferien"], "to": "Ferien › Tag 1"})[0], "into itself"
        assert tausch_mkdir(anna, "Archiv")[0]
        ok_, e, r = dm_move(anna, {"dirs": ["Ferien"], "to": "Archiv"})
        assert ok_ and TZ["files"][a1]["folder"] == "Archiv › Ferien › Tag 1" and _dm_dir("Archiv › Ferien › Tag 1"), (e, TZ["folders"])
        assert dm_undo_move(anna, r["undo"])[0] and TZ["files"][a1]["folder"] == "Ferien › Tag 1"
        assert not dm_move(bob, {"dirs": ["Ferien"], "to": "Archiv"})[0], "a folder of an other person"
        # visibility + undo
        ok_, e, r = dm_move(anna, {"ids": [a1], "to_area": "mine"})
        assert ok_ and TZ["files"][a1]["area"] == "mine" and not tausch_can_see(TZ["files"][a1], bob)
        assert dm_undo_move(anna, r["undo"])[0] and TZ["files"][a1]["folder"] == "Ferien › Tag 1"
        # trash: delete, list, restore to the old place («(2)» when taken), groups, expiry
        ok_, e, r = dm_trash_act(anna, {"ids": [a1]})
        assert ok_ and a1 not in TZ["files"] and a1 in TZ["trash"] and os.path.isfile(os.path.join(tmp, DM_TRASH_DIR, a1 + ".bin"))
        u = tausch_usage("anna")[0]
        assert u == 10, u                                   # 5 bytes in the list + 5 in the trash
        put(anna, "Bild.jpg", folder="Ferien › Tag 1")
        assert dm_restore(anna, r["undo"])[0] and TZ["files"][a1]["name"] == "Bild (3).jpg", TZ["files"][a1]["name"]
        ok_, e, r = dm_trash_act(adm, {"dirs": ["Ferien"]})
        assert ok_ and not _dm_dir("Ferien") and not _dm_dir("Ferien › Tag 1") and r["undo"]["grps"], (e, r)
        assert not dm_restore(bob, r["undo"])[0], "a folder group: who deleted it / admin"
        assert dm_restore(adm, r["undo"])[0] and _dm_dir("Ferien › Tag 1") and TZ["files"][a1]["folder"] == "Ferien › Tag 1"
        assert not dm_trash_act(bob, {"ids": [a1]})[0], "others' files only files_admin"
        assert dm_trash_act(anna, {"ids": [a1]})[0]
        lst = dm_trash_list(bob, {})[2]
        assert any(x["id"] == a1 and not x["can"] for x in lst["items"])
        TZ["dm_now_off"] = (DM_DAYS + 1) * 86400.0
        assert dm_expire() >= 1 and a1 not in TZ["trash"] and not os.path.exists(os.path.join(tmp, DM_TRASH_DIR, a1 + ".bin"))
        assert any("after 30 days" in x for x in logs), logs[-3:]
        TZ["dm_now_off"] = 0.0
        # copy (owner = who copies), ZIP
        ok_, e, r = dm_copy(bob, {"ids": [a2], "to_area": "mine"})
        assert ok_ and any(m["owner"] == "bob" and m["area"] == "mine" for m in TZ["files"].values()), e
        ok_, e, r = dm_zip_prep(bob, {"ids": [a2, b1]})
        assert ok_ and r["n"] == 2
        it = [(p, f, 0) for p, f in TZ["dm_zip"][r["url"].rsplit("/", 1)[1]]["items"]]
        data = b"".join(dm_zip_stream(TZ["root"], it, []))
        import io as _io
        zf = _dmzip.ZipFile(_io.BytesIO(data))
        assert sorted(zf.namelist()) == sorted(["Bild (2).jpg", "passwd"]) and zf.read("passwd") == b"hallo", zf.namelist()
        # Claude / MoveEye folders keep their place
        if "CCF_ROOT" in g:
            TZ["folders"].append({"name": CCF_ROOT, "by": "admin", "t": 0})
            assert not dm_rename(adm, {"dir": CCF_ROOT, "name": "x"})[0] and not dm_move(anna, {"ids": [b1], "to": CCF_ROOT})[0]
        assert "confirm(" not in DM_JS and "prompt(" not in DM_JS and "innerHTML" not in DM_JS and "/*DMDE*/" not in tausch_page_html()
        assert all("ß" not in v[0] and all(v) for v in _HX_DM.values())
    finally:
        CFG.update(keep); TZ.update(keepTZ); g.update(sv)
        shutil.rmtree(tmp, ignore_errors=True)
    return "subfolders, rename «(2)», move folders (never into itself), undo, visibility, trash + groups + 30 days, copy, ZIP, Claude folders"


SELFTEST_EXTRA.append(("File manager in the digital backpack (639zzzzzzzt)", dm_selftest))
'''
zd_exec(DM_PY, "639zzzzzzzt_dateimanager.py")
