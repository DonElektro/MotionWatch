#@ MoveEye – Teil 639zzzzzzzzzzzzzzxb: «Letzte Nacht» im Pi-Fenster (Besitzer 25.12.2026): erste Ansicht des Reiters «Verlauf», gleicher Aufbau und gleiche Sätze wie die Webseite (…xa), dazu der Selbsttest. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: fenster, medien, programm
#@ Einstieg: ln_tk_seite() (570 _build_left, Reiter «Verlauf»), ln_tk_wahl() (hin und her zum Protokoll, 572), LN_TK (Symbole);
#@   Programmtext in der ZIP (LN_TK_PY, zd_exec)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/letzte_nacht_fenster_test.py, letzte_nacht_selftest
#@ Entscheide: Variante B und die Sonderfälle der Skizze (Besitzer 25.12.2026 12:18, Codewort); Web und Fenster gleich
# ----------------------------------------------------------------------------
# Die Daten sammelt ein eigener Faden (Karte lesen darf das Fenster nicht anhalten), gezeichnet wird im Faden des Fensters. Ab 900 px Breite stehen
# Bild und Band nebeneinander, sonst untereinander - gleiche Reihenfolge. Das bisherige «Verlauf» (Protokoll + Knöpfe) ist das Feld «Protokoll»;
# dort führt «🌙 Letzte Nacht» zurück. × führt auf «Live».
# ----------------------------------------------------------------------------
# Programmtext in der ZIP (Muster 343 / 639wa): das Zeichnen steht in EINEM Literal LN_TK_PY - bauen.py legt es in die Zusatz-ZIP (über ZD_SHA256
# mit signiert), zd_exec führt es hier aus (Zeilennummern wie in dieser Datei). Nichts von Start, Schutz oder Alarm; Merker und Daten (…x) bleiben
# in der Hauptdatei. Ohne ZIP zeigt der Reiter das bisherige «Verlauf» (Protokoll + Knöpfe), der Knopf «🌙 Letzte Nacht» fehlt dort (572).
# ----------------------------------------------------------------------------
def ln_tk_wahl(app, log):
    """log=True: the view «Protokoll» of the tab, False: «Letzte Nacht»"""
    app._ln_log = bool(log); app._schedule_rebuild()


def ln_tk_seite(app, left):
    """without the data zip: False = the event log as before (LN_TK_PY puts the real one here)"""
    return False


LN_TK_PY = r'''
# the shapes of the page (IC in LN_PAGE), alpha masks 26 × 26: python3 werkzeuge/symbole_tk.py --letzte-nacht
LN_TK = {
    "ln_ok": "eNpjYBgmQO+aGXYJ3Xf/U7BKaL/7302ahAGqhHgOH5Rl+Ol/K7LCpv8neMAMo0//a1CMkHv6/wgXkDZ+/78SzXT5B/8PczAYfPxfgmGx9N3/e82wSTAwSFz///9/BVbnil7+X44jtPg8h1DUAgAEDSsB",
    "ln_alarm": "eNq10ssKAVEcBvB/WEiyneEVlEbsyYaSZGvnsuIFlCI2PANF4jHUWHkC2VBkg4UlJ2rmMzfqmLHjW5zv1K9zq0P0rzTqXyAFpBzBtQJWLicpQ0vJAXxn5As4e+3SxpJoiZYNxBtighDHVfyUIaZ02NEMgw8IKyxEjzuFmBLmRUaPdKE+ZA4yuARMCVyQ5h9ZI1Oozj23irVbK3bVBs8GlTf4T8jq3W3qYw5H30u61qmCYN2mY0GQQTIm+61RUdyCpowxttY2zZ5gZLSkopjkUoQa0WUGhxi7FOSFLfPEr3/SE4f4gxI=",
    "ln_power": "eNpjYKAM1Nfikvn+FZfMr5+kyHg/tgeSP38ACccnnkgSrr/+R8Nk4v9/d4RLSLz734cwbeL/V6IwmZX/tzAxwPQwMG3/vxgqIfz3vwKyCzT//xKByMT+v4Hqtnv/wyGMjv/dEMa+bRB6wv8mCKP3fyyqHxL+90AY+f+rUGVq/+dCGIH/Z6LKzP3vC2EY/X/FhSzB9eq/LoTFfBlmIwS0/z/HCGUa//khhZCQ+/VHG87p+X/XCsY2v/+/HaGMc/v/f+1i4CDs+vd/FQeS0UxNf/7/vzFrwa3//7/Eo8WQ6pLf/0HgpDxm7IkGFuY6yVKWxgCz0Gqa",
    "ln_shield": "eNpjYKAEsIavWxPMgiKkMpGTgcFk+vv/QPBmsgGSTP//89WXgKLvJk15B6QuFojAZBxAiv9sCgSaxBq0+Q+QvU4fIjMPKPFKBqZOpBiofw6EveT/8jP/D3AijI/8swQm48t36v9RhJT/f6jM0v9+DDzIUigyKFKoMshSaDJIUnCZif8TGWBSPCBG8v8JEJns/x0MMKlTIKnu/5kQAdf/66FW8xwFS23+7wThy///IgaV4gRJiX79Lw3lH/w/gwFJasX/IzCu1p+/akhS//9owINj8v9n3khSfYggZJ/y//8yKxDLZjUoSk7zIeQivvz/f7ep5d7//5+CuQ7/70aKWNGymyDV14uBEcrVq4aaROwWL7ZjoAwAAH31n7M=",
    "ln_diary": "eNpjYKA2MNt1ABls1YDLdP9HBaVwmd7/3Q4IMPt/BVym/38KktlV/ytHoEzv/31IYXoPKXR68YToKS/sIdqBpApkD0ImBkXPLCQZluO47GFgr9+JFNvbNBioDwA8o5HK",
    "ln_moon": "eNpjYKAFYPaazYlVvOLJ//8aWCQkj/z//38RFgnuu0CJZ3xYZGb/X7/pfy0WCZX/rwSv/XfCItP3P5/hz18OTAmW99/5GT7+ZsGUUf9/hIHh0H8jTBmf/wsYGCb+T8aUCfk/i4HB4N8VTIts/28CklP/T0cIabGCKY3/b4AMwTf/lwlDxCU2/e+EuO3p/wAgFfTj/5tKN0FJz9r3/2GWVv4/xQykVE/9h4F30GDnuvl/Elhz7tJT78EyvTALdX78XyYE4/Cs/3+DH+6WiB//X0dxgVgc4Q/+v1JAcrnGuf//fx/tbFz35f//5VIonmJt+wu24XWfOoaHucyiKvzVmChLTQBYrXf9",
    "ln_report": "eNpjYCATaG47AAPLRFFkyv8jwCUhZJnK/7McIMD52v+zPEgyVf8rYUyRK/+Pc2GVYRC88v8gB5xX8b8CoUzw7P9aJHuQZBhS/vdiNY2BIfV/HxEyINNK/kL804JiGkimGKsMufZ47QWH6P4wDHumQkN0OYYMuy04SO25KHYBPrfBYg4EupHsQY5tEOiCy2jtOIAMdpmQm9QA8ZSdog==",
    "ln_tl": "eNpjYKAIMGppMGIRVph87Ov//1+PTVJCk8j5/v//r0tXf/3//yUDWVxk7/9/jarMDAzMai3//+8URshs///CEUh5uAMJ19f/t8Il0v6/lwLRH96ASJl3/5OgEnJf/vuDGb9+gqmA/1/kITLt/xczIMswrPzfCGHs+G+KKmP9fxOE8eEvK6oM9//HYFri/3WohT9/QBl3/oMdLvr/FlRg4///azRBjHv/hcACz/5xQqVCn/z/V87AIAA1jWHbfyuYz7hafy1jYHCAuaDt/wpEcCiLMzBshrla/vv/IORQjP7/RQ7KTP//RhohIfseHjoMDHv/v0+AsZM//N+BUCa2Cxj2EWJAv0Xu+f9/hzCy2Rnf/v//f+sBkPiahhapPL6Tb/z/f32SLze2JCIvxUAhAAAGloVL",
    "ln_log": "eNpjYBgMINKcgYExvQEBahQhEmz/DzEwqP1HBr1QPdFmQD0ZyHoU6Oto5pszGBhEniM57U86RIblNlBG6AUWmdEQJQMAANEiWME=",
    "ln_msgs": "eNpjYBgEQH7N+/8o4P1qebAE/8v/GOC5AEim5v/fUlRDyv/+rwDRa4Bq+lgQ4qwTgAKrQKyd/3f9/39SDiYhe/o/UGAHRMbC78P/D34QCW8g09vq/06oDIPcOYiJrBP//z8jywCV2fXfkoGBbSLIRNkL///3AxUg6QGCwA9gr/iA2JZwe8A2KAJNPA1xCFRmF1SGga24EOp4K5iMJXp4Qe1Z9z8AXcYd4tP2/4e0USW4DkBCR/oXZoi+4AcrMd3/CS0W1skPhtTBAADO8qe8",
    "ln_rec": "eNpjYBgMQDe/AQoK9FEk2v4jgX4kCdf/f1fD9Kz4898PKMRoxQKSmfY/E6Es6f88Bgb3SyCSgWH7f0uEjN7/Qwa7gYbuAHF2ocr8//cfJrPzvwWSM////97GZ4lV5rQUAwN2mSMMcJldyDJAe3608Vpht+f//zerITI7/lshZPSRXT33fwVCJuX/fKBPr/xfAOJE/f8ND532r9DQ4QDJMG1CDtEJKIFtX4QjFgYYAACCXIWd",
    "ln_x": "eNrNktENgCAMBTuCAbTMyA7MpxNoI2GWJyYEUDuAfNFcXrk2EP3iTMH1Yg5TLwKOhlgQOrGC3TUgdmjHGeLqJfPjpYq+oCINEHnBmSBeUS8BLXGHNmBdtEjR7fLPXpmb/BsMc73BF9mEVHV9wmHGjQrrGzVxmIOj+cffoAsVukyN",
}
KA_TK.update(LN_TK)


def _ln_tk_farben():
    hell = sum(int(C["bg"].lstrip("#")[i:i + 2], 16) for i in (0, 2, 4)) > 384
    rot = C["bg"].lower() == "#000000" and C["txt"].lower() not in ("#ffffff", "#fff") and not hell and int(C["txt"][3:5], 16) < 90   # the red night view (578)
    if rot:
        return {"prot": "#7a160e", "animal": "#c0392b", "alarm": "#ff3b1f", "person": C["mut"], "sym": C["txt"], "grn": C["txt"], "org": C["txt"], "red": "#ff3b1f"}
    if hell:
        return {"prot": "#1f6feb", "animal": "#c26a00", "alarm": "#c5281c", "person": "#7d7d86", "sym": "#b34a00", "grn": "#17692f", "org": "#b34a00", "red": "#b3261e"}
    return {"prot": "#1f6feb", "animal": "#ee9a3a", "alarm": "#ff6b5e", "person": "#a9a9b2", "sym": "#ffb469", "grn": C["grn"], "org": C["org"], "red": C["red"]}


def _ln_tk_bild(app, path, w, r=0, ecken="", um="#000000"):
    """the picture cut to the format of the sketch, w pixels wide - or None. Kacheln: its corners (radius r) drawn into it in the colour around"""
    try:
        img = cv2.imread(path) if path and os.path.isfile(path) else None
        if img is None:
            return None
        h = int(w * 176 / 334); H, W = img.shape[:2]; k = max(w / W, h / H)
        img = cv2.resize(img, (max(w, int(W * k)), max(h, int(H * k))), interpolation=cv2.INTER_AREA)
        y, x = (img.shape[0] - h) // 2, (img.shape[1] - w) // 2
        import base64
        img = img[y:y + h, x:x + w].copy(); g = np.arange(r) + .5
        if r and tk_kacheln():
            a = np.clip(np.hypot(*np.meshgrid(r - g, r - g)) - r + .5, 0, 1)[..., None]; col = np.array(_tk_rgb(app.root, um)[::-1], float)   # 1 = outside
            for e in ecken.split():
                ys, xs = slice(0, r) if "n" in e else slice(h - r, h), slice(0, r) if "w" in e else slice(w - r, w)
                m = a[::1 if "n" in e else -1, ::1 if "w" in e else -1]
                img[ys, xs] = (img[ys, xs] * (1 - m) + col * m).astype(np.uint8)
        ok, buf = cv2.imencode(".png", img)
        return tk.PhotoImage(master=app.root, data=base64.b64encode(buf.tobytes()).decode()) if ok else None
    except (cv2.error, OSError, tk.TclError) as _qe:
        log_quiet("lastnight.tk_picture", _qe)
        return None


def ln_tk_seite(app, left):
    """the tab «Verlauf»: True = «Letzte Nacht» is drawn here, False = the event log as before was chosen"""
    if getattr(app, "_ln_log", False):
        return False
    aussen = tk.Frame(left, bg=C["bg"]); aussen.grid(row=0, column=0, sticky="nsew"); left.rowconfigure(0, weight=1)
    L, lab = cur_lang(), ln_lab(cur_lang()); F = _ln_tk_farben()
    kopf = tk.Frame(aussen, bg=C["bg"]); kopf.pack(fill="x", pady=(0, 8))
    tk.Label(kopf, image=ka_symbol(app.root, "ln_moon", F["sym"]), bg=C["bg"]).pack(side="left", padx=(4, 10))
    tk.Label(kopf, text=lab["title"], bg=C["bg"], fg=C["txt"], font=("DejaVu Sans", 15, "bold")).pack(side="left")
    x = tk.Canvas(kopf, width=44, height=44, bg=C["bg"], bd=0, highlightthickness=0, cursor="hand2"); x.pack(side="right", padx=(0, 4))
    x.create_oval(1, 1, 42, 42, fill=app._mix(C["bg"], C["txt"], 0.12), outline=""); x.create_image(22, 22, image=ka_symbol(app.root, "ln_x", C["txt"]))
    x.bind("<Button-1>", lambda e: app._tab("live")); Tip(x, lab["close"])
    unten = tk.Frame(aussen, bg=C["bg"]); unten.pack(fill="both", expand=True)
    cv = tk.Canvas(unten, bg=C["bg"], bd=0, highlightthickness=0, width=200, height=120); sb = ttk.Scrollbar(unten, orient="vertical", command=cv.yview)
    cv.configure(yscrollcommand=sb.set); sb.pack(side="right", fill="y"); cv.pack(side="left", fill="both", expand=True)
    innen = tk.Frame(cv, bg=C["bg"]); win = cv.create_window((0, 0), window=innen, anchor="nw")
    innen.bind("<Configure>", lambda e: cv.configure(scrollregion=(0, 0, e.width, e.height)))
    app.right_f, app.side_canvas = aussen, cv                  # the mouse wheel of 570 scrolls this page
    st = app._ln_tk = {"d": None, "neu": None, "x": x, "cv": cv, "innen": innen, "teile": {}, "w": 0, "zug": {}, "bilder": []}
    tk.Label(innen, text=lab["load"], bg=C["bg"], fg=C["mut"], font=("DejaVu Sans", 11)).pack(padx=20, pady=40)

    def weite(e):
        cv.itemconfigure(win, width=e.width)
        if st["d"] and abs(e.width - st["w"]) > 8:
            st["w"] = e.width; _ln_tk_malen(app, st, lab, F)
    cv.bind("<Configure>", weite)

    def holen():
        def lauf():
            try:
                st["neu"] = ln_build(lang=L)
            except Exception as ex:                            # the page says so; the window goes on
                log_quiet("lastnight.tk_build", ex); st["neu"] = {}
        threading.Thread(target=lauf, daemon=True, name="lastnight-tk").start()

    def schauen():
        if not cv.winfo_exists() or app._ln_tk is not st:
            return
        n = st["neu"]
        if n is not None:
            st["neu"] = None; st["t"] = time.monotonic()
            if n and n != st["d"]:
                st["d"] = n; st["w"] = cv.winfo_width(); _ln_tk_malen(app, st, lab, F)
            elif not n and not st["d"]:
                for c in innen.winfo_children():
                    c.config(text="⚠ " + lab["err"])
        elif time.monotonic() - st.get("t", time.monotonic()) > 60:
            st["t"] = time.monotonic(); holen()
        cv.after(200, schauen)
    st["holen"] = holen
    holen(); schauen()
    return True


def _ln_tk_tipp(st, teile, cmd):
    """a tap (press and let go without scrolling)"""
    def los(e):
        w = teile[0]
        if not st["zug"].get("zog") and 0 <= e.x_root - w.winfo_rootx() < w.winfo_width() and 0 <= e.y_root - w.winfo_rooty() < w.winfo_height():
            cmd()
    for w in teile:
        w.bind("<ButtonRelease-1>", los); w.config(cursor="hand2")


def _ln_tk_ziehen(st, w):
    """scroll with the finger, on every part of the page"""
    z, cv = st["zug"], st["cv"]

    def ab(e):
        z.update(y=e.y_root, zog=False, wo=cv.yview()[0])

    def zieh(e):
        d = z.get("y", e.y_root) - e.y_root
        if z.get("zog") or abs(d) >= 10:
            z["zog"] = True; cv.yview_moveto(max(0.0, z["wo"] + d / max(1, st["innen"].winfo_height())))
    w.bind("<ButtonPress-1>", ab, add="+"); w.bind("<B1-Motion>", zieh, add="+")
    for c in w.winfo_children():
        _ln_tk_ziehen(st, c)


def _ln_tk_malen(app, st, lab, F):
    d, innen, T = st["d"], st["innen"], st["teile"]
    for c in innen.winfo_children():
        c.destroy()
    T.clear(); st["bilder"] = []
    root, P, fnt = app.root, C["panel"], lambda n, b=False: ("DejaVu Sans", n) + (("bold",) if b else ())
    breit = max(320, st["w"] or 320) - 4; zwei = breit >= 886
    sp = breit // 2 if zwei else breit; sp2 = sp - 12 if zwei else sp        # the picture on the left, the band on the right
    feld = lambda p, **k: tk.Frame(p, bg=P, highlightthickness=0 if tk_apple() else 1, highlightbackground=C["line"], **k)
    oben = tk.Frame(innen, bg=C["bg"]); oben.pack(fill="x", padx=(4, 0))
    li = tk.Frame(oben, bg=C["bg"], width=sp); re_ = tk.Frame(oben, bg=C["bg"], width=sp)
    li.grid(row=0, column=0, sticky="new"); re_.grid(row=0 if zwei else 1, column=1 if zwei else 0, sticky="new", padx=(12 if zwei else 0, 0))
    for i in range(2 if zwei else 1):
        oben.columnconfigure(i, weight=1, uniform="ln")
    s = d["st"]
    # --- the top: the picture first, or the field with the symbol
    h = feld(li); h.pack(fill="x"); T["held"] = h
    al, rand = bool((d["pic"] or {}).get("alarm")), 0 if tk_apple() else 2
    im = _ln_tk_bild(app, d["pic"].get("file"), sp - (32 if al else 0) - rand, 16 if al else 18, "nw ne sw se" if al else "nw ne", P if al else C["bg"]) if d["pic"] else None

    def bild(p, **k):
        st["bilder"].append(im); b = tk.Label(p, image=im, bg=P, bd=0); b.pack(**k); T["bild"] = b
        tk.Label(b, text=d["pic"]["t"], bg="#15181c", fg="#ffffff", font=fnt(10, True), padx=9, pady=4).place(x=10, rely=1.0, y=-10, anchor="sw")
    if im is not None and not al:
        bild(h, anchor="w")
        tx = tk.Frame(h, bg=P, padx=16, pady=14); tx.pack(fill="x")
        stand = " · " + s["sub"].split(". ")[0].rstrip(".") if d["part"] else ""
        tk.Label(tx, text=d["night"] + stand, bg=P, fg=C["mut"], font=fnt(10), anchor="w").pack(fill="x")
        T["titel"] = tk.Label(tx, text=s["title"], bg=P, fg=C["txt"], font=fnt(17, True), anchor="w", justify="left", wraplength=sp - 40); T["titel"].pack(fill="x")
        mehr = s.get("more") or (s["sub"] if s["kind"] == "seen" else "")
        if mehr:
            tk.Label(tx, text=mehr, bg=P, fg=C["mut"], font=fnt(11), anchor="w", justify="left", wraplength=sp - 40).pack(fill="x", pady=(4, 0))
    else:
        r = tk.Frame(h, bg=P, padx=16, pady=14); r.pack(fill="x")
        fc = {"grn": F["grn"], "org": F["org"], "red": F["red"]}.get(s["tone"], C["mut"])
        k = tk.Canvas(r, width=50, height=50, bg=P, bd=0, highlightthickness=0); k.pack(side="left", padx=(0, 13))
        k.create_oval(1, 1, 48, 48, fill=app._mix(P, fc, 0.16), outline=""); k.create_image(25, 25, image=ka_symbol(root, "ln_" + s["icon"], fc))
        tx = tk.Frame(r, bg=P); tx.pack(side="left", fill="x", expand=True)
        T["titel"] = tk.Label(tx, text=s["title"], bg=P, fg=C["txt"], font=fnt(14, True), anchor="w", justify="left", wraplength=sp - 110); T["titel"].pack(fill="x")
        T["sub"] = tk.Label(tx, text=s["sub"], bg=P, fg=C["mut"], font=fnt(11), anchor="w", justify="left", wraplength=sp - 110); T["sub"].pack(fill="x", pady=(2, 0))
        if im is not None:
            bild(h, anchor="w", padx=16, pady=(0, 14))
        if s["kind"] == "alarm" and d["rec"]:
            T["rec"] = _ln_tk_knopf(app, st, h, lab["watch"], lambda: app._open_page(d["rec"]["href"]), "#1f6feb", "#ffffff")
        if s.get("diary"):
            def ein():
                CFG["diary_on"] = True; save_settings(); log_event("sys", "Diary switched on (window, «Last night»)"); st["holen"]()
            T["diary"] = _ln_tk_knopf(app, st, h, lab["d_on"], ein, app._mix(P, C["txt"], 0.12), C["txt"])
    if im is None or al:
        tk_rund(h, 18)
    elif tk_kacheln():                                         # the upper corners are in the picture
        for e, rx in (("sw", 0), ("se", 1)):
            tk.Label(h, image=tk_rund_bild(h, 18, C["bg"], e), bd=0, bg=P).place(relx=rx, rely=1, anchor=e, bordermode="outside")
    # --- the night as a band, three small fields
    kopf = lambda p, t: tk.Label(p, text=t, bg=C["bg"], fg=C["mut"], font=fnt(10, True), anchor="w")
    kopf(re_, d["span"]).pack(fill="x", padx=4, pady=(0 if zwei else 14, 6))
    b = feld(re_, padx=18, pady=12); b.pack(fill="x"); T["band"] = _ln_tk_band(app, b, d["band"], sp2 - 40, lab, F); tk_rund(b, 16)
    z = tk.Frame(re_, bg=C["bg"]); z.pack(fill="x", pady=(12, 0)); T["zahlen"] = []
    werte = [("alarms", str(d["alarms"]), F["red"] if d["alarms"] else F["grn"])]
    if d["bat"]:
        werte.append(("bat", "%d → %d %%" % tuple(d["bat"]), C["txt"]))
    if d["temp"] is not None:
        werte.append(("temp", "%d °C" % d["temp"], C["txt"]))
    for i, (n, w, fc) in enumerate(werte):
        q = feld(z, padx=12, pady=10); q.grid(row=0, column=i, sticky="nsew", padx=(0 if not i else 10, 0)); z.columnconfigure(i, weight=1, uniform="lnz")
        tk.Label(q, text=lab[n], bg=P, fg=C["mut"], font=fnt(10), anchor="w").pack(fill="x")
        v = tk.Label(q, text=w, bg=P, fg=fc, font=fnt(12, True), anchor="w"); v.pack(fill="x"); T["zahlen"].append((n, v)); tk_rund(q, 16)
    # --- see everything
    kopf(innen, lab["all"]).pack(fill="x", padx=8, pady=(16, 6))
    g = tk.Frame(innen, bg=C["bg"]); g.pack(fill="x", padx=(4, 0), pady=(0, 8)); T["felder"] = {}
    n_sp = 3 if breit >= 600 else 2
    for i, (n, cmd) in enumerate((("report", lambda: _ln_tk_bericht(app, d, lab)), ("diary", lambda: app._open_page("/diary")), ("tl", lambda: tk_timeline_win(app)),
                                  ("log", lambda: ln_tk_wahl(app, True)), ("msgs", app._messages_win), ("rec", lambda: app._open_page("/recordings")))):
        q = feld(g, padx=14, pady=12); q.grid(row=i // n_sp, column=i % n_sp, sticky="nsew", padx=(0 if not i % n_sp else 10, 0), pady=(0, 10)); g.columnconfigure(i % n_sp, weight=1, uniform="lng")
        a = tk.Label(q, image=ka_symbol(root, "ln_" + n, F["sym"]), bg=P, anchor="w"); a.pack(anchor="w")
        t = tk.Label(q, text=lab[n], bg=P, fg=C["txt"], font=fnt(12, True), anchor="w"); t.pack(fill="x", pady=(7, 0))
        u = tk.Label(q, text=d["tiles"][n], bg=P, fg=C["mut"], font=fnt(10), anchor="w"); u.pack(fill="x")
        _ln_tk_tipp(st, [q, a, t, u], cmd); tk_rund(q, 16); T["felder"][n] = (q, t, u, cmd)
    for c in innen.winfo_children():
        _ln_tk_ziehen(st, c)


def _ln_tk_knopf(app, st, p, text, cmd, bg, fg):
    b = tk.Label(p, text=text, bg=bg, fg=fg, font=("DejaVu Sans", 11, "bold"), pady=12); b.pack(fill="x", padx=16, pady=(0, 14))
    _ln_tk_tipp(st, [b], cmd); tk_rund(b, 12)
    return b


def _ln_tk_band(app, p, B, w, lab, F):
    """the night as a band: grey = nothing on, blue = protection on, hatched = MoveEye was off, dots with their time"""
    from tkinter import font as tkf
    P, rail = C["panel"], app._mix(C["panel"], C["txt"], 0.12)
    cv = tk.Canvas(p, width=w, height=72, bg=P, bd=0, highlightthickness=0); cv.pack(fill="x")
    X, y, r = lambda v: 7 + v * (w - 14), 33, 7

    def balken(a, b, col, **k):
        a, b = X(a), max(X(b), X(a) + 1)
        cv.create_line(a, y, b, y, width=2 * r, fill=col, capstyle="round", **k)
    balken(0, 1, rail)
    for a, b in B["prot"]:
        balken(a, b, F["prot"], tags="prot")
    for a, b in B["off"]:
        cv.create_rectangle(X(a), y - r, X(b), y + r, fill=P, outline="", tags="off")
        cv.create_rectangle(X(a), y - r, X(b), y + r, fill=F["person"], outline="", stipple="gray50", tags="off")
    if B["now"] is not None:
        cv.create_line(X(B["now"]), y - 11, X(B["now"]), y + 11, fill=C["txt"], width=2)
    rang = {"alarm": 0, "animal": 1, "person": 2}
    for q in sorted(B["dots"], key=lambda q: -rang[q["k"]]):
        cv.create_oval(X(q["x"]) - 11, y - 11, X(q["x"]) + 11, y + 11, fill=P, outline=""); cv.create_oval(X(q["x"]) - 8, y - 8, X(q["x"]) + 8, y + 8, fill=F[q["k"]], outline="", tags="dot")
    f, da = tkf.Font(root=app.root, font=("DejaVu Sans", 9, "bold")), []
    for q in sorted(B["dots"], key=lambda q: (rang[q["k"]], q["x"])):
        t = q["t"] + " " + q["n"]; n = f.measure(t) / 2; m = max(n, min(w - n, X(q["x"])))
        if all(m + n < a - 8 or m - n > b + 8 for a, b in da):
            da.append((m - n, m + n)); cv.create_text(m, 11, text=t, fill=C["txt"], font=("DejaVu Sans", 9, "bold"), tags="wort")
    for i, q in enumerate(B["ticks"]):
        cv.create_text(X(q["x"]) + (-7 if not i else (7 if i == len(B["ticks"]) - 1 else 0)), 62, text=q["h"], fill=C["mut"], font=("DejaVu Sans", 9), anchor="w" if not i else ("e" if i == len(B["ticks"]) - 1 else "center"))
    lg = tk.Frame(p, bg=P); lg.pack(fill="x", pady=(4, 0))
    leg = [("l_prot", F["prot"]), ("l_animal", F["animal"]), ("l_alarm", F["alarm"])] + ([("l_person", F["person"])] if any(q["k"] == "person" for q in B["dots"]) else []) + ([("l_off", "")] if B["off"] else [])
    for n, col in leg:
        k = tk.Canvas(lg, width=12, height=12, bg=P, bd=0, highlightthickness=0); k.create_rectangle(0, 0, 12, 12, fill=col or F["person"], outline="", stipple="" if col else "gray50"); k.pack(side="left", padx=(0, 6))
        tk.Label(lg, text=lab[n], bg=P, fg=C["mut"], font=("DejaVu Sans", 9)).pack(side="left", padx=(0, 14))
    return cv


def _ln_tk_bericht(app, d, lab):
    """the last night report in a small window of its own (with ×)"""
    w = tk.Toplevel(app.root); w.title("MoveEye – " + lab["report"]); w.configure(bg=C["bg"]); app._ln_rep = w
    f = tk.Frame(w, bg=C["panel"], padx=18, pady=16); f.pack(fill="both", expand=True, padx=12, pady=12)
    top = tk.Frame(f, bg=C["panel"]); top.pack(fill="x")
    tk.Label(top, text=lab["report"], bg=C["panel"], fg=C["txt"], font=("DejaVu Sans", 14, "bold")).pack(side="left")
    x = tk.Label(top, image=ka_symbol(w, "ln_x", C["txt"]), bg=C["panel"], cursor="hand2", padx=9, pady=9); x.pack(side="right"); x.bind("<Button-1>", lambda e: w.destroy()); Tip(x, lab["close"])
    t = lambda s, fg, n=11, b=False, o=6: tk.Label(f, text=s, bg=C["panel"], fg=fg, font=("DejaVu Sans", n) + (("bold",) if b else ()), wraplength=460, justify="left", anchor="w").pack(fill="x", pady=(o, 0))
    t(d["night"] + " · " + d["tiles"]["report"], C["mut"], 10); t(d["st"]["title"], C["txt"], 13, True); t(d["st"]["sub"], C["txt"])
    if d["report"]:
        t(lab["r_push"], C["mut"], 10, o=14); t(d["report"], C["txt"])
    b = app._fbtn(f, lab["r_set"] + " ›", lambda: (w.destroy(), setattr(app, "_ms_next", "Night report"), app._tab("settings"))); b.pack(anchor="w", pady=(16, 0))
'''
zd_exec(LN_TK_PY and "\n" * 27 + LN_TK_PY, "639zzzzzzzzzzzzzzxb_letzte_nacht_fenster.py")   # the first line of LN_TK_PY = line 29: the line numbers are those of this file


# ---- self-test ---------------------------------------------------------------------------------------------------------------------------------
def letzte_nacht_selftest():
    """texts in five languages, the honest sentences, rights, ways on (with real nights: werkzeuge/letzte_nacht_test.py)"""
    for k in _HX_LN:
        assert DE.get(k) and all(TRX[x].get(k) for x in ("fr", "it", "rm")), "639zzzzzzzzzzzzzzx: text " + k
    assert all(len(v) == 5 and all(v) for t in (LN_LAB, LN_ART) for v in t.values()), "639zzzzzzzzzzzzzzxa: words"
    a, b = 1700000000.0, 1700039600.0
    leer = {"prot": [[a, b]], "off": [], "nodiary": [], "blind": []}
    satz = lambda alarms=(), **k: ln_satz({"a": a, "b": b, "part": False, "sp": dict(leer, **k), "alarms": list(alarms), "visits": [], "pic_e": None}, "de")
    assert satz()["kind"] == "quiet" and satz()["title"] == "Ruhige Nacht, nichts gesehen"
    al = {"t": a + 3600, "ev": "person", "status": "sent", "msg": "", "title": ""}
    for kind, r in (("unarmed", satz(prot=[])), ("nodata", satz(nodiary=[[a, b]])), ("nodata", satz(blind=[[a, b]])), ("partly", satz(nodiary=[[a, a + 3600]])),
                    ("partly", satz(prot=[[a, a + 3600]])), ("off", satz(off=[[a, a + 4800, "cut"]])), ("alarm", satz([al], prot=[], nodiary=[[a, b]]))):
        assert r["kind"] == kind and "Ruhige Nacht" not in r["title"], "639zzzzzzzzzzzzzzx: %s %s" % (kind, r)
    assert [x[1] for x in NAV_SUB["history"]][:2] == ["/lastnight", "/recordings"] and dict((k, h) for k, h, *_r in NAV_ITEMS)["history"] == "/lastnight"
    for p in ("/lastnight", "/api/lastnight"):
        assert role_allows("family", p, "GET", {}) and not role_allows("kid", p, "GET", {})
    assert set(re.findall(r'(\w+): "M', LN_PAGE.split("var IC = {", 1)[1].split("};", 1)[0])) | {"x"} == {k[3:] for k in LN_TK}, "639zzzzzzzzzzzzzzxb: window symbols = page symbols (symbole_tk.py --letzte-nacht)"
    assert HELP_PAGE.count("Letzte Nacht:</b>") == 1
    return "%d sentences + %d words in 5 languages, never «quiet» without knowing it, same rights as the recordings" % (len(_HX_LN), len(LN_LAB))


SELFTEST_EXTRA.append(("«Last night» (639zzzzzzzzzzzzzzx)", letzte_nacht_selftest))
