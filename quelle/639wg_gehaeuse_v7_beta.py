#@ MoveEye – Teil 639wg: Gehäuse v7 BETA (Beta-2, ungetestet) in «Bauen» (/build, 639w / 639wd): dritte Wahl «v7 Beta (ungetestet)» neben «v6 (Standard)», gleiche Seite und Knöpfe wie v6 (639wd, Linie «v7» in GEH6_LINIEN), eigenes 3D-Modell, Teile, Einkauf, Drucken, Montage, Nachmessen aus 639vg; Druckdaten als EIN Beta-ZIP (Release «geh7-beta-N», Grösse + SHA-256 fest in der signierten Hauptdatei), auch einzeln aus dem geprüften ZIP. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: gehaeuse, programm
#@ Einstieg: _geh7_linie() (in GEH6_LINIEN, 639wd), geh7_state(), geh7_download(), geh7_datei(), geh7_glb(), _639wg_routes() (/api/v7beta,
#@   /build/v7beta…, /build/gehaeuse_v7_beta.glb; in ROUTE_HOOKS); Programmtext in der ZIP (GEH7_PY, zd_exec)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/werkstatt_v7_test.py, werkzeuge/werkstatt_v7_test.gd, werkzeuge/werkstatt_v6_test.py, geh7_selftest
#@ Entscheide: «… dass alles in der Werkstatt von MoveEye landet als Beta Version d.h. das jetzige Modell bleibt nach wie vor auf der Homepage»
#@   (Besitzer 14.12.2026 19:16); Fragebogen 21:44: «Dritte Wahl dazu», Spezialteile bleiben bis v7 Standard ist, 3D-Modell «Alle wie v6»,
#@   Platte zusammenstellen mit v7 «Ja, wenn v7 gewählt»; 21:48: Beta-1 ohne Regenhaube 42, Bau-Infos 5 Sprachen mit «Beta – ungetestet»;
#@   15.12.2026 08:45 / 09:16: Beta-2 mit Regenhaube 42 + U-Teil 45 (Knopf «Regenhaube», Platte zusammenstellen mit 42 / 45)
# ----------------------------------------------------------------------------
# Muster 639wd (v6), verallgemeinert statt kopiert: die Seite, die Liste, das 3D und die Knöpfe sind die von 639wd – sie bekommen
# über GEH6_LINIEN die Daten einer weiteren Linie (g6Line in GEH6_JS, line6 in GEH6_3D). Hier nur, was v7 eigen ist:
#   * /build/gehaeuse_v7_beta.glb: das Modell (v6-Modell mit den Beta-Teilen), im Repository die Datei in simulator3d/inhalte/gehaeuse/,
#     sonst einmal vom Release «geh7-beta-N» (GEH7_GLB: Grösse + SHA-256), Cache ~/.config/motionwatch/druck_cache/v7beta/.
#   * /build/v7beta.zip, /build/v7beta/datei/<pfad>, /api/v7beta: wie die v6-Adressen (GEH7_PIN, nur Namen aus 639vg).
#   * v6 bleibt Standard und Byte für Byte (639vd, gehaeuse_v6_beta.glb, geh6-beta-N); 5.4 wie bisher (bau.json «aeltere.angeboten»).
# Hier (nach 639wf) weil geh6_*, _BAU3D_CACHE, geh_cache_dir, GEH6_LINIEN, wp_teile vorher kommen.
# ----------------------------------------------------------------------------
VIEW_GET = VIEW_GET + ("/api/v7beta",)                    # every user may see the state (the download itself: /build/…)

# Programmtext in der ZIP (wie 639wd): ab Zeile 25 steht der Teil in EINEM Literal GEH7_PY; zd_exec führt ihn hier aus.

GEH7_PY = r'''
_HX_GEH7 = {   # English key: (de, fr, it, rm)
    "v7 beta (untested)": ("v7 Beta (ungetestet)", "v7 bêta (non testé)", "v7 beta (non testata)", "v7 beta (betg testada)"),
    "Print parts v7 beta": ("Druckteile v7 Beta", "Pièces imprimées v7 bêta", "Pezzi stampati v7 beta", "Parts stampadas v7 beta"),
    "Print files v7 beta": ("Druckdateien v7 Beta", "Fichiers d'impression v7 bêta", "File di stampa v7 beta", "Datotecas da stampa v7 beta"),
    "All print data v7 beta (ZIP, %s MB)": ("Alle Druckdaten v7 Beta (ZIP, %s MB)", "Toutes les données d'impression v7 bêta (ZIP, %s Mo)",
                                            "Tutti i dati di stampa v7 beta (ZIP, %s MB)", "Tut las datas da stampa v7 beta (ZIP, %s MB)"),
    "Assembly v7 beta – short": ("Montage v7 Beta – kurz", "Montage v7 bêta – court", "Montaggio v7 beta – breve", "Muntascha v7 beta – curt"),
    "Shopping v7 beta – everything for one device": ("Einkauf v7 Beta – alles für ein Gerät", "Achats v7 bêta – tout pour un appareil",
                                                     "Acquisti v7 beta – tutto per un apparecchio", "Cumpras v7 beta – tut per in apparat"),
    "Case v7 beta": ("Gehäuse v7 Beta", "Boîtier v7 bêta", "Custodia v7 beta", "Chascha v7 beta"),
    "The v7 beta print data are missing – load them first (Printing, v7 beta ZIP).": (
        "Die Druckdaten v7 Beta fehlen – zuerst laden (Drucken, v7-Beta-ZIP).", "Les données d'impression v7 bêta manquent – les charger d'abord (Impression, ZIP v7 bêta).",
        "Mancano i dati di stampa v7 beta – caricarli prima (Stampa, ZIP v7 beta).", "Las datas da stampa v7 beta mancan – l'emprim chargiar (Stampar, ZIP v7 beta)."),
    "The v7 model comes from GitHub the first time – no connection? The lists work without it.": (
        "Das v7-Modell kommt beim ersten Mal von GitHub – keine Verbindung? Die Listen gehen auch ohne.",
        "Le modèle v7 vient de GitHub la première fois – pas de connexion ? Les listes fonctionnent sans.",
        "Il modello v7 arriva da GitHub la prima volta – nessuna connessione? Le liste funzionano anche senza.",
        "Il model v7 vegn l'emprima giada da GitHub – nagina colliaziun? Las glistas funcziunan er senza."),
}
hx_register(_HX_GEH7)
GEH7_KEYS = sorted(set(_HX_GEH7))
GEH7_SRC = {"url": GEH7_PIN["url"]}                         # tests: a local server (the pin stays)
GEH7_DL = {"running": False, "got": 0, "total": 0, "msg": "", "stop": False, "done": False}
_GEH7_OK = {}
GEH7_GLB_SRC = {"url": GEH7_GLB["url"], "repo": True}     # tests: a local server / without the copy of the repository
_GEH7_GLB_LOCK = threading.Lock()


def geh7_pin():
    return {"size": int(GEH7_PIN["groesse"]), "sha256": str(GEH7_PIN["sha256"])}


def geh7_path():
    return os.path.join(geh_cache_dir(), "v7beta", GEH7_PIN["datei"])


def geh7_have():
    """the v7 Beta ZIP is here and is exactly the pinned file (size + SHA-256; checked once per file state)"""
    p = geh7_path()
    try:
        st = os.stat(p)
    except OSError:
        return False
    key = (st.st_size, st.st_mtime_ns)
    if _GEH7_OK.get(p) == key:
        return True
    if piper_check_file(p, geh7_pin())[0]:
        _GEH7_OK[p] = key
        return True
    try:
        os.remove(p)                                       # never keep a file that is not the pinned one
    except OSError:
        pass
    return False


def geh7_download(wait=False):
    """fetch the v7 Beta ZIP once (background, resume, exact size + SHA-256 of GEH7_PIN) -> (ok, error); like geh6_download"""
    if geh7_have() or GEH7_DL["running"]:
        return True, ""
    pin = geh7_pin()
    dest = geh7_path()
    try:
        free = shutil.disk_usage(DATA_DIR).free
    except OSError:
        free = 1 << 40
    have = os.path.getsize(dest + ".part") if os.path.isfile(dest + ".part") else 0
    if free - (pin["size"] - have) < bio_free_need():
        GEH7_DL["msg"] = "not enough free space on the memory card"
        return False, GEH7_DL["msg"]
    GEH7_DL.update(running=True, got=0, total=pin["size"], msg="", stop=False, done=False)

    def work():
        try:
            os.makedirs(os.path.dirname(dest), exist_ok=True)
            bio_fetch(GEH7_SRC["url"], dest, pin, GEH7_DL)   # 639zzd: resume, exact size + SHA-256, else the .part is removed
            GEH7_DL["done"] = True
            log_event("sys", "Case v7 beta: print data loaded and checked (%s)" % GEH7_PIN["tag"])
        except Exception as e:
            GEH7_DL["msg"] = str(getattr(e, "reason", "") or e)[:160] or e.__class__.__name__
            log_event("sys", "Case v7 beta: print data not loaded: " + GEH7_DL["msg"])
        finally:
            GEH7_DL["running"] = False
    if wait:
        work()
        return (not GEH7_DL["msg"]), GEH7_DL["msg"]
    threading.Thread(target=work, daemon=True, name="geh7-dl").start()
    return True, ""


def geh7_namen():
    B = GEH7_BETA
    return [t_["datei"] for t_ in B.get("teile") or []] + [p_["datei"] for p_ in B.get("platten") or []] + list(B.get("dokumente") or [])


def geh7_datei(name):
    """(bytes, file name) of one file of the checked v7 ZIP, or (None, why)"""
    import zipfile
    if name not in geh7_namen():
        return None, "unknown"
    if not geh7_have():
        return None, "missing"
    with zipfile.ZipFile(geh7_path()) as z:
        try:
            return z.read(GEH7_BETA.get("zip_ordner", "") + "/" + name), name.rsplit("/", 1)[-1]
        except KeyError:
            return None, "unknown"


def geh7_state():
    return {"ok": True, "have": geh7_have(), "running": GEH7_DL["running"], "got": GEH7_DL["got"], "total": GEH7_DL["total"] or GEH7_PIN["groesse"],
            "msg": GEH7_DL["msg"], "tag": GEH7_PIN["tag"], "datei": GEH7_PIN["datei"], "groesse": GEH7_PIN["groesse"], "sha256": GEH7_PIN["sha256"],
            "url": GEH7_PIN["url"]}


def geh7_glb():
    """the v7 model (bytes) or None: the copy in the repository, else the cache, else fetched once from the release (like geh6_glb)"""
    pin = {"size": int(GEH7_GLB["groesse"]), "sha256": str(GEH7_GLB["sha256"])}
    with _GEH7_GLB_LOCK:
        if _BAU3D_CACHE.get("glb7"):
            return _BAU3D_CACHE["glb7"]
        cands = [os.path.join(geh_cache_dir(), "v7beta", GEH7_GLB["datei"])]
        if GEH7_GLB_SRC.get("repo"):
            cands.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), "simulator3d", "inhalte", "gehaeuse", GEH7_GLB["datei"]))
        for p in cands:
            if os.path.isfile(p) and piper_check_file(p, pin)[0]:
                with open(p, "rb") as f_:
                    _BAU3D_CACHE["glb7"] = f_.read()
                return _BAU3D_CACHE["glb7"]
        try:
            os.makedirs(os.path.dirname(cands[-1]), exist_ok=True)
            bio_fetch(GEH7_GLB_SRC["url"], cands[-1], pin, {"got": 0})
        except Exception as e:
            log_event("sys", "Case v7 beta: 3D model not loaded: " + (str(getattr(e, "reason", "") or e)[:120] or e.__class__.__name__))
            return None
        with open(cands[-1], "rb") as f_:
            _BAU3D_CACHE["glb7"] = f_.read()
        return _BAU3D_CACHE["glb7"]


def geh7_wait_page(msg, retry, refresh=0):
    """like geh6_wait_page (with «‹ Back to Build»; in the MoveEye frame its × closes), with the v7 title and the v7 release"""
    import html as _h
    e = _h.escape
    L = cur_lang()
    rf = '<meta http-equiv="refresh" content="%d">' % refresh if refresh else ""
    try:                                                   # the own × only outside the frame of «Mehr» (there the frame has its ×)
        from flask import request as _rq
        im_rahmen = bool(_rq.args.get("fenster"))
    except Exception:
        im_rahmen = False
    x_ = "" if im_rahmen else '<a class="x" href="/build#drucken" aria-label="%s" title="%s">×</a>' % (e(tr("Close")), e(tr("Close")))
    return ('<!doctype html><html lang="%s"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">%s'
            '<title>MoveEye</title><style>:root{color-scheme:light dark}body{font:16px/1.5 system-ui,-apple-system,sans-serif;margin:0;padding:24px 16px;'
            'background:#f4f6fa;color:#162033}@media (prefers-color-scheme:dark){body{background:#0f1624;color:#e6ebf4}}main{max-width:560px;margin:0 auto}'
            'a{color:#2f7de1}a.b{display:inline-block;padding:10px 16px;border-radius:10px;background:#2f7de1;color:#fff;text-decoration:none}'
            'a.x{position:fixed;top:10px;right:12px;width:40px;height:40px;border-radius:50%%;display:flex;align-items:center;justify-content:center;'
            'background:rgba(127,127,127,.18);color:inherit;text-decoration:none;font-size:22px}'
            'code{font-size:12px;overflow-wrap:anywhere}</style></head><body>%s'
            '<main><h2>🛠 MoveEye · %s</h2><p>%s</p><p><a class="b" href="%s">%s</a></p>'
            '<p><a href="%s">⬇ %s</a><br><code>SHA-256 %s</code></p><p><a href="/build#drucken">‹ %s</a></p></main></body></html>'
            % (L, rf, x_, e(_gx_py(GEH7_BETA.get("titel"), L)), e(msg), e(retry), e(tr("Try again")), e(GEH7_PIN["url"]),
               e(tr("Load directly from GitHub (check the SHA-256 yourself)")), e(GEH7_PIN["sha256"]), e(tr("Back to Build"))))


def geh7_pending(retry):
    """start the download if needed -> (page, http code); like geh6_pending"""
    if GEH7_DL["msg"] and not GEH7_DL["running"]:
        why = tr(GEH7_DL["msg"])
        GEH7_DL["msg"] = ""
        return geh7_wait_page(tr("The print data could not be fetched (%s). Try again later.") % why, retry), 503
    ok_, err = geh7_download()
    if not ok_:
        GEH7_DL["msg"] = ""
        return geh7_wait_page(tr("The print data could not be fetched (%s). Try again later.") % tr(err), retry), 503
    return geh7_wait_page(tr("The print data are being fetched from GitHub (%s of %s MB). This page tries again by itself.") % (
        geh6_mb(GEH7_DL["got"]), geh6_mb(GEH7_PIN["groesse"])), retry, refresh=4), 202


def _geh7_beta_n():
    """«Beta-2» from the release tag (geh7-beta-2)"""
    m_ = re.fullmatch(r"geh7-beta-(\d{1,3})", str(GEH7_PIN.get("tag", "")))
    return "Beta-" + m_.group(1) if m_ else "Beta"


def _geh7_linie():
    """the line «v7» for the page of 639wd (g6Line): data, model, pin, groups, complete shopping list per package, addresses"""
    return {"k": "v7", "wahl": "v7 beta (untested)", "ver": "7 " + _geh7_beta_n(), "beta": GEH7_BETA, "m3": GEH7_M3,
            "pin": {k_: GEH7_PIN[k_] for k_ in ("tag", "datei", "groesse", "sha256")}, "glb": str(GEH7_GLB["sha256"])[:16],
            "grp_sel": geh6_gruppen(GEH7_M3), "pak": geh6_pakete(GEH7_BETA),
            "grp6": {"de": "Gehäuse v7 Beta", "en": "Case v7 beta", "fr": "Boîtier v7 bêta", "it": "Custodia v7 beta", "rm": "Chascha v7 beta"},
            "zip": "/build/v7beta.zip", "api": "/api/v7beta", "glbu": "/build/gehaeuse_v7_beta.glb",
            "de": {k_: DE.get(k_, k_) for k_ in GEH7_KEYS}}


GEH6_LINIEN.append(_geh7_linie)


def _639wg_routes(app, reply, body):                      # + 639wg: v7 beta model, ZIP, single files, state
    from flask import Response, request

    @app.route("/build/gehaeuse_v7_beta.glb")
    def geh7_glb_():
        b_ = geh7_glb()
        return Response(b_, mimetype="model/gltf-binary", headers={"Cache-Control": "private, max-age=86400"}) if b_ else Response(
            tr("The v7 model comes from GitHub the first time – no connection? The lists work without it."), 503, mimetype="text/plain")

    @app.route("/api/v7beta")
    def geh7_api():
        return reply(geh7_state())

    @app.route("/build/v7beta.zip")
    def geh7_zip_():
        if not geh7_have():
            pg_, code = geh7_pending("/build/v7beta.zip")
            return Response(pg_, code, mimetype="text/html")
        with open(geh7_path(), "rb") as f_:
            return Response(f_.read(), mimetype="application/zip", headers={"Content-Disposition": 'attachment; filename="%s"' % GEH7_PIN["datei"],
                                                                           "Cache-Control": "private, max-age=600"})

    @app.route("/build/v7beta/datei/<path:name>")
    def geh7_datei_(name):
        if name not in geh7_namen():
            return Response("no", 404)
        b_, fn = geh7_datei(name)
        if b_ is None:
            pg_, code = geh7_pending(request.path)
            return Response(pg_, code, mimetype="text/html")
        txt = fn.endswith((".md", ".txt"))
        mt = "text/plain; charset=utf-8" if txt else "model/stl" if fn.endswith(".stl") else "application/vnd.ms-package.3dmanufacturing-3dmodel+xml"
        return Response(b_, mimetype=mt, headers={"Content-Disposition": ('inline' if txt else 'attachment') + '; filename="%s"' % fn,
                                                  "Cache-Control": "private, max-age=600"})


ROUTE_HOOKS.append(_639wg_routes)                         # the web routes of this part, in part order (550)


# the manual (HELP_PAGE 540 + HELP_X, chapter «Bauen» 639w): one paragraph after v6 (639wd), all 5 languages
_HELP7 = {
    "de": "<b>Gehäuse v7 Beta (ungetestet):</b> oben in Bauen «v7 Beta (ungetestet)» wählen – das neue Gehäuse (Beta-2: Lüftung als "
          "Z-Labyrinth mit Gaze, Tropfleisten, Taster PSW fest an der Rückwand, Halter K1–K4 fest, Kopf SG90, Deckel FT90M, Transporthaube "
          "ohne Laschen; neu Regenhaube 42 mit U-Teil 45 und Gummiband, Knopf «Regenhaube») im 3D mit denselben Knöpfen wie v6, dazu Teile, Einkauf, Drucken (auch «Platte "
          "zusammenstellen»), Montage und die Liste «Nachmessen». Noch nichts ist gedruckt. Die Druckdaten sind ein eigenes ZIP (Release "
          "«geh7-beta-N»): MoveEye holt es beim ersten Mal von GitHub und nimmt nur genau diese Datei (SHA-256). v6 bleibt der Standard. Die Kabel am Kopf biegen sich beim Schwenken und Neigen mit, rot = Schlaufe zu kurz; «Kabel zeigen», «Geplante Teile» und «Kleinteile» blenden sie aus und ein (gemerkt).",
    "en": "<b>Case v7 beta (untested):</b> choose «v7 beta (untested)» at the top of Build – the new case (beta-2: ventilation as a Z "
          "labyrinth with mesh, drip strips, button PSW built into the rear wall, holders K1–K4 built in, head SG90, lid FT90M, transport hood "
          "without tabs; new rain hood 42 with U-part 45 and rubber band, button «Rain hood») in 3D with the same buttons as v6, with parts, shopping, printing (also «Put together a print "
          "plate»), assembly and the list «Measure». Nothing has been printed yet. The print data are a ZIP of its own (release «geh7-beta-N»): "
          "MoveEye fetches it from GitHub the first time and only accepts exactly this file (SHA-256). v6 stays the standard. The cables at the head bend when it pans and tilts, red = loop too short; «Show cables», «Planned parts» and «Small parts» hide and show them (remembered).",
    "fr": "<b>Boîtier v7 bêta (non testé) :</b> choisir «v7 bêta (non testé)» en haut de Construire – le nouveau boîtier (bêta-2 : aération "
          "en labyrinthe Z avec toile, larmiers, bouton PSW intégré à la paroi arrière, supports K1–K4 intégrés, tête SG90, couvercle FT90M, "
          "capot de transport sans pattes ; nouveau capot de pluie 42 avec pièce en U 45 et élastique, bouton «Capot de pluie») en 3D avec les mêmes boutons que la v6, avec pièces, achats, impression "
          "(aussi «Composer un plateau»), montage et la liste «À mesurer». Rien n'est encore imprimé. Les données d'impression sont un ZIP à "
          "part (release «geh7-beta-N») : MoveEye le télécharge depuis GitHub la première fois et n'accepte qu'exactement ce fichier "
          "(SHA-256). La v6 reste le standard. Les câbles de la tête suivent le pivotement et l'inclinaison, rouge = boucle trop courte ; «Afficher les câbles», «Pièces prévues» et «Petites pièces» les masquent ou les affichent (mémorisé).",
    "it": "<b>Custodia v7 beta (non testata):</b> scegliere «v7 beta (non testata)» in alto in Costruire – la nuova custodia (beta-2: "
          "aerazione a labirinto Z con rete, gocciolatoi, pulsante PSW integrato nella parete posteriore, supporti K1–K4 integrati, testa "
          "SG90, coperchio FT90M, cappa da trasporto senza linguette; nuova cappa antipioggia 42 con pezzo a U 45 ed elastico, pulsante «Cappa antipioggia») in 3D con gli stessi pulsanti della v6, con "
          "pezzi, acquisti, stampa (anche «Comporre un piatto»), montaggio e la lista «Da misurare». Non è ancora stampato nulla. I dati di "
          "stampa sono uno ZIP a parte (release «geh7-beta-N»): MoveEye lo scarica da GitHub la prima volta e accetta solo esattamente "
          "questo file (SHA-256). La v6 resta lo standard. I cavi della testa seguono la rotazione e l'inclinazione, rosso = ansa troppo corta; «Mostra i cavi», «Parti previste» e «Minuteria» li nascondono o li mostrano (memorizzato).",
    "rm": "<b>Chascha v7 beta (betg testada):</b> tscherner sura en Construir «v7 beta (betg testada)» – la nova chascha (beta-2: "
          "ventilaziun sco labirint Z cun taila, listas da guttas, buttun PSW fix en la paraid davos, tegniders K1–K4 fix, chau SG90, "
          "cuvertgel FT90M, chapitscha da transport senza lattas; nova chapitscha da plievgia 42 cun la part en U 45 ed il bindel da gumma, buttun «Chapitscha da plievgia») en 3D cun ils medems buttuns sco v6, cun "
          "parts, cumpras, stampar (er «Cumponer ina platta»), muntascha e la glista «Mesirar». Anc nagut n'è stampà. Las datas da stampa "
          "èn in agen ZIP (release «geh7-beta-N»): MoveEye al chargia l'emprima giada da GitHub e accepta mo exactamain questa datoteca "
          "(SHA-256). v6 resta il standard. Ils cabels dal chau sa stortan cun volver ed inclinar, cotschen = cuntrasch memia curt; «Mussar ils cabels», «Parts planisadas» e «Parts pitschnas» als zuppentan u mussan (memorisà).",
}


def _help7(doc, lang):
    i = doc.find('<section id="case"')
    if i < 0 or 'id="case-v7"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + '<p id="case-v7">' + _HELP7[lang] + "</p>" + doc[j:] if j > 0 else doc


_hp_en_7 = HELP_PAGE.find('<div lang="en">')
if _hp_en_7 > 0:
    HELP_PAGE = _help7(HELP_PAGE[:_hp_en_7], "de") + _help7(HELP_PAGE[_hp_en_7:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help7(HELP_X[_L], _L)


def geh7_selftest():
    import hashlib
    B = GEH7_BETA
    assert all(B["download"][k_] == GEH7_PIN[k_] for k_ in ("tag", "datei", "groesse", "sha256", "url")), "pin = data"
    assert re.fullmatch(r"geh7-beta-\d{1,3}", GEH7_PIN["tag"]) and GEH7_PIN["url"] == "https://github.com/DonElektro/MotionWatch/releases/download/%s/%s" % (GEH7_PIN["tag"], GEH7_PIN["datei"]), "release address"
    assert re.fullmatch(r"[0-9a-f]{64}", GEH7_PIN["sha256"]) and 1000 < GEH7_PIN["groesse"] < 64 << 20, "pin"
    assert re.fullmatch(r"[0-9a-f]{64}", GEH7_GLB["sha256"]) and GEH7_GLB["url"] == GEH7_PIN["url"].rsplit("/", 1)[0] + "/" + GEH7_GLB["datei"], "model pin"
    assert GEH7_PIN["tag"] != GEH6_PIN["tag"] and GEH7_PIN["datei"] != GEH6_PIN["datei"], "own line next to v6"
    nrs_ = {t_["nr"] for t_ in B["teile"]}
    assert "ungetestet" in B["hinweis"]["de"].lower() and {"42", "45"} <= nrs_, "beta-2: «ungetestet», with rain hood 42 + U-part 45"
    ids = {e["id"] for e in GEH7_M3["teile"]}
    assert {"haube", "stopfen", "halter_hinten", "tub", "head"} <= ids and not ids & {"kleb_mic", "kleb_usb", "kleb_pca", "kleb_pam"}, "model: like v6, K1–K4 in the lower part"
    assert {"regenhaube", "u_teil", "gummiband"} <= ids and set(GEH6_UMSCHALT) >= {"regenhaube", "u_teil", "gummiband"}, "model: rain hood with its own button"
    assert {t_["modell"] for t_ in B["teile"] if t_.get("modell")} <= ids and all(set(s_["teile"]) <= ids for s_ in B["schritte"]), "model parts"
    for p_ in geh6_pakete(B):
        ids_ = [b_["id"] for b_ in p_["zeilen"] + p_["extras"]]
        assert len(ids_) == len(set(ids_)) and not set(ids_) & set(B.get("einkauf_ohne") or []), ("package", p_["id"])
    for k_ in _HX_GEH7:
        assert DE.get(k_) and all(TRX[L_].get(k_) for L_ in ("fr", "it", "rm")), k_
    for L_ in ("de", "en", "fr", "it", "rm"):
        for x in [B["titel"], B["hinweis"], B["masse"]] + list(B["nachmessen"]) + [t_["name"] for t_ in B["teile"]] + [s_["titel"] for s_ in B["schritte"]]:
            assert str(x.get(L_, "")).strip(), ("language", L_)
    html = geh_page()
    for x in ('"v7beta"', '"/build/v7beta.zip"', "/build/gehaeuse_v7_beta.glb", "g6Line", "line6()"):
        assert x in html, x
    assert 'id="case-v7"' in HELP_PAGE and all('id="case-v7"' in HELP_X.get(L_, 'id="case-v7"') for L_ in ("fr", "it", "rm")), "manual"
    assert any(t_["quelle"] == "v7" for t_ in wp_teile()), "plate builder: v7 parts"
    alt = []
    src = os.path.join(os.path.dirname(os.path.abspath(__file__)), "simulator3d", "inhalte", "gehaeuse")
    if os.path.isfile(os.path.join(src, "v7_beta.json")):   # in the repository: the same data as the simulator (warning only)
        with open(os.path.join(src, "v7_beta.json"), encoding="utf-8") as f_:
            j_ = json.load(f_)
        if {k_: v for k_, v in j_.items() if not k_.startswith("_")} != B:
            alt.append("v7_beta.json")
        try:
            with open(os.path.join(src, "gehaeuse_v7_beta.glb"), "rb") as f_:
                if hashlib.sha256(f_.read()).hexdigest() != GEH7_GLB["sha256"]:
                    alt.append("gehaeuse_v7_beta.glb")
        except OSError:
            alt.append("gehaeuse_v7_beta.glb")
    if alt:
        return "WARNING – case v7 beta: %s differ from 639vg – werkzeuge/gehaeuse_v7_beta.py --daten (comes with the next MoveEye release)" % ", ".join(alt)
    return "Build: case v7 beta (%s) next to v6 (%d print parts, %d steps, ZIP %s pinned with SHA-256)" % (_geh7_beta_n(), len(B["teile"]), len(B["schritte"]), GEH7_PIN["tag"])


SELFTEST_EXTRA.append(("Build: case v7 beta (data, model, pinned ZIP, page)", geh7_selftest))
'''
zd_exec(GEH7_PY and "\n" * 23 + GEH7_PY, "639wg_gehaeuse_v7_beta.py")   # 23 = the line before «GEH7_PY = r'''»: the line numbers are those of this file
