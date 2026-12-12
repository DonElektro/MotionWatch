#@ MoveEye – Teil 639zzzzzzzs: Status-Anzeige am Pi-Bildschirm (Besitzer 01.12.2026): kleines Kästchen immer obenauf, verschiebbar, eigener Prozess (grün «MoveEye läuft» / rot «Web nicht erreichbar» oder «MoveEye läuft nicht» / gelb «startet»), Zuschauer, Schutz, Version, aufklappbare Details (CPU, Temperatur, RAM, Akku, SD-Karte, Netz, Kameras, Aufnahme, letzte Meldung, Web); Klick öffnet das Fenster oder die Webseite; Schalter «status_box» (ab Werk an); Texte DE/FR/IT/RM/EN, Anleitung, Selbsttest. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, programm
#@ Einstieg: STATUSBOX_SRC (eigener Prozess), statusbox_raise_poll(), _statusbox_waiter()
#@ Überschreibt: –
#@ Startet: _statusbox_waiter
#@ Tests: werkzeuge/statusbox_test.py, statusbox_selftest
#@ Entscheide: Status-Anzeige am Pi-Bildschirm als eigener Prozess (Besitzer 01.12.2026)
# ----------------------------------------------------------------------------
# Why its own process (and not a Toplevel of the window App): on the Pi MoveEye runs as a service with --headless --boot
# (140) - there is no Tk window at all. And a box inside MoveEye could never say «MoveEye hangs»: it would hang with it.
#   * MoveEye writes every 2 s <runtime folder of the desktop user>/moveeye-status.json (tmpfs, nothing on the SD card):
#     version, phase, the result of the web watchdog (145 WEBPROBE), viewers (viewers_now, 290), protection, the detail
#     lines in the language of MoveEye, whether the window runs (App) and the address of the page.
#   * The box (STATUSBOX_SRC, written to ~/.local/share/moveeye/moveeye_statusbox.py of the desktop user, only stdlib +
#     tkinter, about 30 MB) asks the web page itself every 5 s (a real HTTP request to 127.0.0.1, 3 s limit) and reads
#     the file. Status file older than 8 s: «MoveEye läuft nicht» (red) - also when MoveEye is gone.
#   * Started by MoveEye (every 30 s: is it there? as the desktop user, like «Simulator intern» 639zx) and at the login
#     by ~/.config/autostart/moveeye-statusbox.desktop (XDG autostart: Pi OS with labwc / wayfire / X11 runs it).
#     The window: Tk over Xwayland (DISPLAY :0), overrideredirect + -topmost (labwc keeps unmanaged X windows on top);
#     without Xwayland no box (message in the log). «--framed» = a normal small window (fallback, CFG status_box_framed).
#   * Only on a Raspberry Pi (or MOVEEYE_STATUSBOX=1); never in the web host / demo without the computer (nosys).
#   * Switched off: the box ends itself (field «box»: false), the autostart file is removed again.
#   * Click: the window of MoveEye comes to the front (file moveeye-raise, App._update_state) or the web page opens.
# ----------------------------------------------------------------------------
for _k, _v in {"status_box": True, "status_box_framed": False}.items():
    CFG.setdefault(_k, _v); DEFAULTS.setdefault(_k, _v); FACTORY_CFG.setdefault(_k, _v)
STATUSBOX = {"started": False, "launch_t": 0.0, "msg": "", "proc": None, "t0": time.time(), "win_t": 0.0, "written": "",
             "conf": "", "paths": None, "paths_t": 0.0, "warned": ""}
STATUSBOX_WRITE_S = 2.0
STATUSBOX_CHECK_S = 30.0

STATUSBOX_SRC = r'''#!/usr/bin/env python3
# MoveEye - status box on the Pi screen (written by MoveEye, part 639zzzzzzzs; it is rewritten at the next start - do not
# change it here). A small window that stays on top: green «MoveEye läuft», red «Web nicht erreichbar» / «MoveEye läuft
# nicht», yellow «startet»; viewers, protection, version; details (CPU, RAM, battery, SD card, network, cameras, recording,
# last message) can be folded. Its own process: it shows red also when MoveEye hangs or is gone.
# It measures itself: a real HTTP request to the own web page (127.0.0.1) every 5 s; the rest comes from the status file
# that MoveEye writes every 2 s into the runtime folder of the desktop user (tmpfs - nothing on the SD card).
# Click: opens the MoveEye window (if it runs) or the web page. Drag: move. «▾»: details. «▁»: only a small symbol.
import json
import os
import sys
import threading
import time
import subprocess

HERE = os.path.dirname(os.path.abspath(__file__))
CONF_DIR = HERE
for _i, _a in enumerate(sys.argv):
    if _a == "--dir" and _i + 1 < len(sys.argv):
        CONF_DIR = sys.argv[_i + 1]
CONF_FILE = os.path.join(CONF_DIR, "moveeye_statusbox.json")
UI_FILE = os.path.join(CONF_DIR, "statusbox_ui.json")
FRAMED = "--framed" in sys.argv
SHOT = ""                                   # tests: --shot FILE.png after --shot-after seconds, then end
SHOT_AFTER = 4.0
for _i, _a in enumerate(sys.argv):
    if _a == "--shot" and _i + 1 < len(sys.argv):
        SHOT = sys.argv[_i + 1]
    if _a == "--shot-after" and _i + 1 < len(sys.argv):
        SHOT_AFTER = float(sys.argv[_i + 1])

# the colours of the mini box of MoveEye Sim (simulator3d/scripts/mini.gd)
BG, BORDER, FG, FG2, MUT = "#12171f", "#40526b", "#e6ebf0", "#d1dbe6", "#a6b0bf"
COL = {"ok": "#40d973", "warn": "#f2b333", "bad": "#f25a4d", "off": "#8c99a8", "": FG2}
TX0 = {"run": "MoveEye läuft", "web_fail": "Web nicht erreichbar", "start": "startet", "web_restart": "Web startet neu",
       "not_running": "MoveEye läuft nicht", "no_answer": "MoveEye antwortet nicht", "viewers": "Zuschauer",
       "protection": "Schutz", "tip": "Klick: MoveEye öffnen · Ziehen: verschieben", "details": "Details",
       "icon": "Nur ein Symbol", "no_status": "keine Daten von MoveEye"}


def load(path, default):
    try:
        with open(path, encoding="utf-8") as f:
            d = json.load(f)
        return d if isinstance(d, dict) else default
    except (OSError, ValueError):
        return default


def save_ui(d):
    try:
        tmp = UI_FILE + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            json.dump(d, f)
        os.replace(tmp, UI_FILE)
    except OSError:
        pass


CONF = load(CONF_FILE, {})
RT = CONF.get("rt") or os.environ.get("XDG_RUNTIME_DIR") or "/tmp"
STATUS_FILE = CONF.get("status") or os.path.join(RT, "moveeye-status.json")
LOCK_FILE = os.path.join(RT, "moveeye-statusbox.lock")
PID_FILE = os.path.join(RT, "moveeye-statusbox.pid")


def one_only():
    """only one box per desktop user"""
    try:
        import fcntl
        f = open(LOCK_FILE, "w")
        fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
        f.write(str(os.getpid())); f.flush()
        with open(PID_FILE, "w") as p:
            p.write(str(os.getpid()))
        return f
    except (OSError, ImportError):
        if SHOT:
            return True
        sys.exit(0)


PROBE = {"fails": 0, "ok": None, "ms": None, "t": 0.0, "https": None}


def probe_once(port, https):
    import http.client
    t0 = time.monotonic()
    try:
        if https:
            import ssl
            c = http.client.HTTPSConnection("127.0.0.1", port, timeout=3, context=ssl._create_unverified_context())
        else:
            c = http.client.HTTPConnection("127.0.0.1", port, timeout=3)
        c.request("GET", "/sw.js", headers={"User-Agent": "MoveEye-statusbox"})
        c.getresponse().read(64)
        c.close()
        return True, int((time.monotonic() - t0) * 1000)
    except Exception:
        return False, None


def probe_loop():
    while True:
        port = int(CONF.get("port") or 0)
        if port:
            ok, ms = probe_once(port, bool(CONF.get("https")))
            PROBE.update(ok=ok, ms=ms, t=time.time())
            PROBE["fails"] = 0 if ok else PROBE["fails"] + 1
            hp = int(CONF.get("https_port") or 0)
            if hp:
                PROBE["https"] = probe_once(hp, True)[0]
        time.sleep(5.0)


def judge(st, now, t_start):
    """(colour, words) - the big line"""
    tx = dict(TX0); tx.update(CONF.get("tx") or {}); tx.update(st.get("tx") or {})
    age = now - float(st.get("t") or 0)
    alive = age < 8.0 and st.get("pid")
    web_bad = PROBE["fails"] >= 2 or PROBE.get("https") is False
    if not alive:
        if PROBE["ok"]:
            return "bad", tx["no_answer"], tx
        if not st and now - t_start < 20:
            return "warn", tx["start"], tx
        return "bad", tx["not_running"], tx
    if st.get("web") == "restart":
        return "warn", tx["web_restart"], tx
    if st.get("phase") == "start" and not web_bad:
        return "warn", tx["start"], tx
    if web_bad or st.get("web_ok") is False:
        return "bad", tx["web_fail"], tx
    return "ok", tx["run"], tx


def main():
    import tkinter as tk
    lock = one_only()
    threading.Thread(target=probe_loop, daemon=True).start()
    ui = load(UI_FILE, {})
    root = tk.Tk()
    root.title("MoveEye")
    root.configure(bg=BORDER)
    if not FRAMED:
        root.overrideredirect(True)
    try:
        root.attributes("-topmost", True)
    except tk.TclError:
        pass
    imgs = {}
    for k, size in (("logo", 22), ("big", 40)):
        b64 = (CONF.get("icon") or {}).get(str(size))
        if b64:
            try:
                imgs[k] = tk.PhotoImage(data=b64)
            except tk.TclError:
                pass
    F = "DejaVu Sans"
    st_ = {"tiny": bool(ui.get("tiny")), "fold": bool(ui.get("fold")), "drag": None, "moved": False, "t0": time.time(), "last": {}}

    outer = tk.Frame(root, bg=BG, padx=10, pady=6)
    outer.pack(fill="both", expand=True, padx=1, pady=1)
    # line 1: logo · MoveEye <version> · ▾ · ▁
    l1 = tk.Frame(outer, bg=BG); l1.pack(fill="x")
    logo = tk.Label(l1, bg=BG, image=imgs.get("logo")) if imgs.get("logo") else tk.Label(l1, text="◉", bg=BG, fg="#ff9f43", font=(F, 13, "bold"))
    logo.pack(side="left")
    title = tk.Label(l1, text="MoveEye", bg=BG, fg=FG, font=(F, 11, "bold"), anchor="w")
    title.pack(side="left", padx=(6, 0), fill="x", expand=True)
    b_icon = tk.Label(l1, text="▁", bg=BG, fg=MUT, font=(F, 11), cursor="hand2", padx=4)
    b_icon.pack(side="right")
    b_fold = tk.Label(l1, text="▾", bg=BG, fg=MUT, font=(F, 12), cursor="hand2", padx=4)
    b_fold.pack(side="right")
    # line 2 (big): ● state words ............ eye + viewers
    l2 = tk.Frame(outer, bg=BG); l2.pack(fill="x", pady=(4, 0))
    dot = tk.Label(l2, text="●", bg=BG, fg=COL["off"], font=(F, 20))
    dot.pack(side="left")
    vnum = tk.Label(l2, text="0", bg=BG, fg=FG, font=(F, 17, "bold"))
    vnum.pack(side="right")
    eye = tk.Canvas(l2, width=26, height=18, bg=BG, highlightthickness=0)
    eye.pack(side="right", padx=(0, 4))
    state = tk.Label(l2, text="…", bg=BG, fg=COL["off"], font=(F, 14, "bold"), anchor="w")
    state.pack(side="left", padx=(4, 0), fill="x", expand=True)
    eye.create_oval(1, 3, 25, 15, outline=FG2, width=2)
    eye.create_oval(9, 5, 17, 13, fill=FG2, outline="")
    # line 3: protection · viewers in words
    l3 = tk.Frame(outer, bg=BG); l3.pack(fill="x")
    prot = tk.Label(l3, text="", bg=BG, fg=FG2, font=(F, 11, "bold"), anchor="w")
    prot.pack(side="left")
    vtxt = tk.Label(l3, text="", bg=BG, fg=MUT, font=(F, 10), anchor="e")
    vtxt.pack(side="right")
    det = tk.Frame(outer, bg=BG)
    sep = tk.Frame(det, bg=BORDER, height=1); sep.pack(fill="x", pady=(5, 3))
    rows = []
    # the small symbol (folded)
    ic = tk.Frame(root, bg=BG)
    ic_logo = tk.Label(ic, bg=BG, image=imgs.get("big")) if imgs.get("big") else tk.Label(ic, text="◉", bg=BG, fg="#ff9f43", font=(F, 24, "bold"))
    ic_logo.pack(pady=(4, 0))
    ic_dot = tk.Label(ic, text="●", bg=BG, fg=COL["off"], font=(F, 11))
    ic_dot.pack()

    def place(w_, h_):
        x, y = ui.get("x"), ui.get("y")
        sw, sh = root.winfo_screenwidth(), root.winfo_screenheight()
        if SHOT:
            x, y = 16, 16                                      # tests: away from the box that already runs
        if not isinstance(x, int) or not isinstance(y, int) or x < 0 or y < 0 or x > sw - 40 or y > sh - 40:
            x, y = sw - w_ - 16, sh - h_ - 56
        root.geometry("%dx%d+%d+%d" % (w_, h_, x, y))

    def layout():
        if st_["tiny"]:
            outer.pack_forget(); ic.pack(fill="both", expand=True, padx=1, pady=1)
            root.update_idletasks(); place(64, 64)
        else:
            ic.pack_forget(); outer.pack(fill="both", expand=True, padx=1, pady=1)
            if st_["fold"]:
                det.pack_forget()
            else:
                det.pack(fill="x")
            b_fold.config(text="▸" if st_["fold"] else "▾")
            root.update_idletasks()
            place(320, max(80, outer.winfo_reqheight() + 2))

    def open_moveeye():
        st = st_["last"]
        if st.get("win") and time.time() - float(st.get("t") or 0) < 8:
            try:
                with open(os.path.join(RT, "moveeye-raise"), "w") as f:
                    f.write(str(time.time()))
                return
            except OSError:
                pass
        url = st.get("url") or "http://127.0.0.1:%d/" % int(CONF.get("port") or 8080)
        for cmd in (["xdg-open", url], ["x-www-browser", url], ["chromium-browser", url], ["chromium", url]):
            try:
                subprocess.Popen(cmd, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
                return
            except OSError:
                continue

    def press(e):
        st_["drag"] = (e.x_root, e.y_root, root.winfo_x(), root.winfo_y()); st_["moved"] = False

    def motion(e):
        d = st_["drag"]
        if not d:
            return
        dx, dy = e.x_root - d[0], e.y_root - d[1]
        if abs(dx) + abs(dy) > 4:
            st_["moved"] = True
        if st_["moved"]:
            root.geometry("+%d+%d" % (d[2] + dx, d[3] + dy))

    def release(_e):
        if st_["drag"] is None:
            return
        st_["drag"] = None
        if st_["moved"]:
            ui["x"], ui["y"] = root.winfo_x(), root.winfo_y(); save_ui(ui)
        elif st_["tiny"]:
            st_["tiny"] = False; ui["tiny"] = False; save_ui(ui); layout()
        else:
            open_moveeye()

    def fold(_e=None):
        st_["fold"] = not st_["fold"]; ui["fold"] = st_["fold"]; save_ui(ui); layout()

    def tiny(_e=None):
        st_["tiny"] = True; ui["tiny"] = True; save_ui(ui); layout()

    b_fold.bind("<Button-1>", fold)
    b_icon.bind("<Button-1>", tiny)
    for w in (root, outer, l1, l2, l3, logo, title, dot, state, vnum, eye, prot, vtxt, det, ic, ic_logo, ic_dot):
        w.bind("<ButtonPress-1>", press, add="+")
        w.bind("<B1-Motion>", motion, add="+")
        w.bind("<ButtonRelease-1>", release, add="+")
        try:
            w.config(cursor="hand2")
        except tk.TclError:
            pass

    def paint():
        try:
            st = load(STATUS_FILE, {})
            if st.get("box") is False:
                root.destroy(); return
            st_["last"] = st
            col_k, words, tx = judge(st, time.time(), st_["t0"])
            c = COL[col_k]
            dot.config(fg=c); ic_dot.config(fg=c)
            state.config(text=words, fg=c, font=(F, 14 if len(words) <= 17 else 12, "bold"))
            title.config(text=("MoveEye " + str(st.get("version") or "")).strip())
            alive = bool(st) and time.time() - float(st.get("t") or 0) < 8
            n = int(st.get("viewers") or 0) if alive else 0
            vnum.config(text=str(n))
            vtxt.config(text=tx["viewers"] + ": " + str(n))
            if alive and not vnum.winfo_manager():                # without MoveEye: no numbers, only the words
                vnum.pack(side="right", before=state); eye.pack(side="right", padx=(0, 4), before=state); vtxt.pack(side="right")
            elif not alive and vnum.winfo_manager():
                vnum.pack_forget(); eye.pack_forget(); vtxt.pack_forget()
            p = st.get("protect") or {}
            prot.config(text=(tx["protection"] + ": " + str(p.get("text") or "–")) if alive else tx["no_status"],
                        fg=(p.get("col") or FG2) if alive else MUT)
            lines = st.get("lines") if alive else []
            lines = [x for x in (lines or []) if isinstance(x, (list, tuple)) and x]
            while len(rows) < len(lines):
                r = tk.Label(det, bg=BG, fg=FG2, font=(F, 10), anchor="w", justify="left", wraplength=296)
                r.pack(fill="x")
                for ev, fn in (("<ButtonPress-1>", press), ("<B1-Motion>", motion), ("<ButtonRelease-1>", release)):
                    r.bind(ev, fn, add="+")
                rows.append(r)
            if not lines and det.winfo_manager():
                det.pack_forget()
            elif lines and not st_["fold"] and not st_["tiny"] and not det.winfo_manager():
                det.pack(fill="x")
            for i, r in enumerate(rows):
                if i < len(lines):
                    r.config(text=str(lines[i][0]), fg=COL.get(str(lines[i][1]) if len(lines[i]) > 1 else "", FG2))
                    if not r.winfo_manager():
                        r.pack(fill="x")
                else:
                    r.pack_forget()
            if not st_["tiny"]:
                h = outer.winfo_reqheight() + 2
                if abs(root.winfo_height() - h) > 2 and h > 40:
                    x, y = root.winfo_x(), root.winfo_y()
                    sh = root.winfo_screenheight()
                    if y + h > sh - 8:                         # stays on the screen (it grows downwards)
                        y = max(0, sh - h - 8)
                    root.geometry("%dx%d+%d+%d" % (320, h, x, y))
            try:
                root.attributes("-topmost", True); root.lift()
            except tk.TclError:
                pass
        except Exception as e:                                 # the box must never die of one bad value
            print("statusbox:", e)
        root.after(1000, paint)

    layout()
    paint()
    if SHOT:
        def shot():
            try:
                root.update()
                x, y, w_, h_ = root.winfo_rootx(), root.winfo_rooty(), root.winfo_width(), root.winfo_height()
                try:
                    subprocess.run(["import", "-window", "root", "-crop", "%dx%d+%d+%d" % (w_ + 2, h_ + 2, x - 1, y - 1), SHOT], timeout=20)
                except OSError:                                # no ImageMagick: Pillow (X11)
                    from PIL import ImageGrab
                    ImageGrab.grab(bbox=(x - 1, y - 1, x + w_ + 1, y + h_ + 1), xdisplay=os.environ.get("DISPLAY")).save(SHOT)
            finally:
                root.destroy()
        root.after(int(SHOT_AFTER * 1000), shot)
    root.mainloop()
    del lock


if __name__ == "__main__":
    main()
'''


def statusbox_wanted():
    """the box belongs on this computer: switch on, a Raspberry Pi (or MOVEEYE_STATUSBOX=1), not the web host / demo"""
    if not CFG.get("status_box", True) or toolmode_on():
        return False
    if os.environ.get("MOVEEYE_STATUSBOX") == "1":
        return True
    if os.environ.get("MOVEEYE_STATUSBOX") == "0" or HOST.get("on") or DEMO.get("on"):
        return False
    try:
        with open("/proc/device-tree/model", "rb") as f:
            return b"Raspberry" in f.read()
    except OSError:
        return False


def statusbox_paths():
    """{uid, gid, home, name, rt, dir, status, kw} of the desktop user, or None. Tests: MOVEEYE_STATUSBOX_DIR = one folder"""
    now = time.time()
    if STATUSBOX["paths"] is not None and now - STATUSBOX["paths_t"] < 60:
        return STATUSBOX["paths"]
    p = None
    td = os.environ.get("MOVEEYE_STATUSBOX_DIR", "")
    if td:
        os.makedirs(td, exist_ok=True)
        p = {"uid": os.getuid(), "gid": os.getgid(), "home": td, "name": "", "rt": td, "dir": td, "kw": {}}
    else:
        try:
            u = _simpi_user()
        except Exception:
            u = None
        if u is not None:
            uid, gid, home, name, rt = u
            if os.path.isdir(rt):
                kw = {"user": uid, "group": gid} if hasattr(os, "getuid") and os.getuid() == 0 and uid != 0 else {}
                p = {"uid": uid, "gid": gid, "home": home, "name": name, "rt": rt,
                     "dir": os.path.join(home, ".local", "share", "moveeye"), "kw": kw}
    if p is not None:
        p["status"] = os.path.join(p["rt"], "moveeye-status.json")
    STATUSBOX["paths"] = p; STATUSBOX["paths_t"] = now
    return p


def _sbox_write(path, text, p, mode=0o644):
    """write a file as the desktop user would own it (MoveEye may run as root); False if it is already so"""
    try:
        with open(path, encoding="utf-8") as f:
            if f.read() == text:
                return False
    except OSError:
        pass
    d = os.path.dirname(path)
    if not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
        if p["kw"]:
            for x in (d, os.path.dirname(d), os.path.dirname(os.path.dirname(d))):
                if x.startswith(p["home"]) and x != p["home"]:
                    try:
                        os.chown(x, p["uid"], p["gid"])
                    except OSError:
                        pass
    tmp = path + ".tmp"
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text)
    os.chmod(tmp, mode)
    if p["kw"]:
        try:
            os.chown(tmp, p["uid"], p["gid"])
        except OSError:
            pass
    os.replace(tmp, path)
    return True


def statusbox_texts(L=None):
    """the words of the box in the language of MoveEye (the box keeps them when MoveEye is gone)"""
    T = lambda x: tr(x, L)
    return {"run": T("MoveEye is running"), "web_fail": T("Web page not reachable"), "start": T("starting"),
            "web_restart": T("Web page starts afresh"), "not_running": T("MoveEye is not running"),
            "no_answer": T("MoveEye does not answer"), "viewers": T("Viewers"), "protection": T("Protection"),
            "tip": T("Click: open MoveEye · drag: move"), "details": T("Details"), "icon": T("Only a symbol"),
            "no_status": T("no data from MoveEye")}


def _sbox_gb(mb):
    return ("%.1f GB" % (mb / 1024.0)) if mb >= 1024 else ("%d MB" % mb)


def statusbox_lines(L=None):
    """the detail lines [(text, level)] - level "" / ok / warn / bad (colours of the box); values from STATE like the Live page"""
    T = lambda x: tr(x, L)
    out = []
    cpu, temp, mm = STATE.get("cpu"), STATE.get("cpu_temp"), STATE.get("mem") or {}
    parts = ["CPU %d %%" % round(cpu) if cpu is not None else "CPU –"]
    if temp is not None:
        parts.append("%d °C" % round(temp))
    if mm.get("pct") is not None:
        parts.append("RAM %d %%" % round(mm["pct"]))
    lvl = "bad" if (temp or 0) >= 80 or (cpu or 0) >= 95 else ("warn" if (temp or 0) >= 70 or (cpu or 0) >= 85 or (mm.get("pct") or 0) >= 90 else "")
    out.append((" · ".join(parts), lvl))
    b = STATE.get("battery") or {}
    if b.get("on") and b.get("pct") is not None:
        pct = int(b["pct"])
        t_ = T("Battery") + " %d %%" % pct + (" · " + T("charging") if b.get("charging") else "")
        out.append((t_, "bad" if pct <= 10 and not b.get("charging") else ("warn" if pct <= 25 and not b.get("charging") else "")))
    else:
        out.append((T("Mains power"), ""))
    dk = STATE.get("disk") or {}
    if dk.get("free_mb") is not None:
        fm = float(dk["free_mb"])
        out.append((T("SD card") + ": " + _sbox_gb(fm) + " " + T("free"), "bad" if fm < 500 else ("warn" if fm < 2048 else "")))
    w = STATE.get("wifi") or {}
    hs = STATE.get("hotspot") or {}
    net = []
    if hs.get("on"):
        net.append(T("Own Wi-Fi") + " · %d %s" % (int(hs.get("clients") or 0), T("devices")))
    elif w.get("connected"):
        net.append(T("Wi-Fi") + (" %d dBm" % int(w["dbm"]) if w.get("dbm") is not None else ""))
    try:
        ip = local_ip()
    except Exception:
        ip = ""
    if ip and not ip.startswith("127."):
        net.append(ip)
    ts = STATE.get("remote_ts") or {}
    if ts.get("state") == "Running":
        net.append("Tailscale " + T("on"))
    online = (STATE.get("net") or {}).get("online")
    out.append((" · ".join(net) or T("no network"), "warn" if online is False or not net else ""))
    try:
        cams = [c for c in cams_status() if not c.get("off")]
    except Exception:
        cams = []
    bad_c = [c for c in cams if str(c.get("status") or "") not in ("connected",)]
    def cam_word(c):
        s_ = str(c.get("status") or "")
        return T("connecting…") if s_.startswith("connecting") else (T("connection lost - reconnecting") if s_.startswith("connection lost")
                                                                     else T("not connected"))
    cam_t = (T("Cameras ok") + (" (%d)" % len(cams) if len(cams) > 1 else "")) if cams and not bad_c else \
        (T("Camera") + ": " + cam_word(bad_c[0]) if bad_c else T("no camera"))
    if STATE.get("recording"):
        cam_t += " · " + T("recording")
    out.append((cam_t, "warn" if bad_c or not cams else ""))
    try:
        m = (msglog_list(1) or [None])[0]
    except Exception:
        m = None
    if m and m.get("t"):
        out.append((T("Last message") + " " + datetime.fromtimestamp(float(m["t"])).strftime("%H:%M")
                     + ("" if time.time() - float(m["t"]) < 86400 else " (" + datetime.fromtimestamp(float(m["t"])).strftime("%d.%m.") + ")"), ""))
    else:
        out.append((T("No messages yet"), ""))
    ws = []
    lvl = ""
    for which, name in (("main", "Web"), ("https", "https")):
        e = WEBPROBE.get(which) or {}
        if not e.get("t"):
            continue
        if e.get("ok"):
            ws.append(name + " " + T("ok") + (" %d ms" % e["ms"] if which == "main" and e.get("ms") is not None else ""))
        else:
            ws.append(name + ": " + T("no answer") + (" (%d×)" % int(e.get("fails") or 0)))
            lvl = "bad"
    st_ = globals().get("STREAMS") or {}
    if st_.get("n"):
        ws.append(T("Live") + " %d/16" % int(st_["n"]))
    if ws:
        out.append((" · ".join(ws), lvl))
    return out


def statusbox_data():
    """what the box shows (one dict, JSON)"""
    now = time.time()
    L = cur_lang()
    web = globals().get("WEB")
    serving = web is not None and getattr(web, "serving", False)
    restarting = any(now - t < 8 for t in WEBPROBE["web_restart"].values())
    up = now - STATUSBOX["t0"]
    phase = "start" if ((up < 120 and not serving and CFG.get("web_stream"))
                        or (up < 45 and str(STATE.get("source_status") or "").startswith(("starting", "connecting")))) else "run"
    try:
        lv = protect_level()
        pt = {"off": (tr("Off", L), "#8c99a8"), "watch": (tr("Watchful", L), "#5aa0f0")}.get(lv, (tr("Full", L), "#f25a4d"))
    except Exception:
        pt = ("–", "")
    try:
        vn = int(viewers_now().get("web") or 0)
    except Exception:
        vn = 0
    try:
        url = "http%s://127.0.0.1:%d/" % ("s" if WEB_OPTS.get("https") else "", int(CFG["web_port"]))
    except Exception:
        url = ""
    return {"t": now, "pid": os.getpid(), "version": APP_VERSION, "phase": phase, "box": bool(CFG.get("status_box", True)),
            "web": "restart" if restarting else ("ok" if web_ok_state() else ("fail" if web_ok_state() is False else "unknown")),
            "web_ok": web_ok_state(), "viewers": vn, "protect": {"text": pt[0], "col": pt[1]},
            "lines": statusbox_lines(L), "win": now - STATUSBOX["win_t"] < 5, "url": url, "lang": L, "tx": statusbox_texts(L)}


def statusbox_conf(p):
    """moveeye_statusbox.json next to the script: ports, the status file, the logo, the words (for when MoveEye is gone)"""
    import base64
    icon = {}
    for s_ in (22, 40):
        try:
            icon[str(s_)] = base64.b64encode(app_icon_png(s_)).decode()
        except Exception:
            pass
    return json.dumps({"rt": p["rt"], "status": p["status"], "port": int(CFG["web_port"]), "https": bool(WEB_OPTS.get("https")),
                       "https_port": int(STATE.get("https_port") or 0), "icon": icon, "tx": statusbox_texts()}, ensure_ascii=False)


def statusbox_desktop(p, script):
    """the XDG autostart entry: the box comes at the login, also when MoveEye does not run (then red)"""
    py = statusbox_python()
    return ("[Desktop Entry]\nType=Application\nName=MoveEye Status\nComment=" + tr("Status of MoveEye on the screen") + "\n"
            "Exec=" + py + " " + script + " --dir " + p["dir"] + (" --framed" if CFG.get("status_box_framed") else "") + "\n"
            "Icon=camera-web\nTerminal=false\nX-GNOME-Autostart-enabled=true\nNoDisplay=true\n")


def statusbox_python():
    """the Python of the desktop (Pi OS: /usr/bin/python3 with tkinter); MoveEye itself may run in a venv without it"""
    return os.environ.get("MOVEEYE_STATUSBOX_PY") or ("/usr/bin/python3" if os.path.exists("/usr/bin/python3") else sys.executable)


def statusbox_running(p):
    """pid of the running box, or 0"""
    try:
        with open(os.path.join(p["rt"], "moveeye-statusbox.pid")) as f:
            pid = int(f.read().strip() or 0)
        with open("/proc/%d/cmdline" % pid, "rb") as f:
            return pid if b"moveeye_statusbox" in f.read() else 0
    except (OSError, ValueError):
        return 0


def statusbox_install(p):
    """script + conf + autostart entry (only rewritten when they changed)"""
    src = STATUSBOX_SRC
    if not src or "def main" not in src:
        return ""                                          # without the data zip: the script of an earlier start stays
    script = os.path.join(p["dir"], "moveeye_statusbox.py")
    _sbox_write(script, src, p, 0o755)
    _sbox_write(os.path.join(p["dir"], "moveeye_statusbox.json"), statusbox_conf(p), p)
    if not os.environ.get("MOVEEYE_STATUSBOX_DIR"):
        _sbox_write(os.path.join(p["home"], ".config", "autostart", "moveeye-statusbox.desktop"), statusbox_desktop(p, script), p)
    return script


def statusbox_launch(p, script):
    """start the box as the desktop user on its screen (Xwayland / X11)"""
    env_d, kind = _simpi_display(p["rt"])
    if not env_d.get("DISPLAY"):
        why = "no X display (Xwayland) on the desktop" if kind == "wayland" else "no desktop on the screen"
        if STATUSBOX["warned"] != why:
            STATUSBOX["warned"] = why
            log_event("sys", "Status box: " + why + " - not shown")
        STATUSBOX["msg"] = why
        return False
    py = statusbox_python()
    if STATUSBOX.get("tk_py") != py:                          # once per interpreter: has it tkinter?
        try:
            STATUSBOX["tk_ok"] = subprocess.run([py, "-c", "import tkinter"], capture_output=True, timeout=20).returncode == 0
        except (OSError, subprocess.SubprocessError):
            STATUSBOX["tk_ok"] = False
        STATUSBOX["tk_py"] = py
    if not STATUSBOX.get("tk_ok"):
        why = "%s has no tkinter (sudo apt install python3-tk)" % py
        if STATUSBOX["warned"] != why:
            STATUSBOX["warned"] = why
            log_event("sys", "Status box: " + why + " - not shown")
        STATUSBOX["msg"] = why
        return False
    env = {"PATH": os.environ.get("PATH", "/usr/bin:/bin"), "HOME": p["home"], "LANG": os.environ.get("LANG", "C.UTF-8"),
           "XDG_RUNTIME_DIR": p["rt"]}
    if p["name"]:
        env["USER"] = p["name"]
    if os.path.exists(os.path.join(p["rt"], "bus")):
        env["DBUS_SESSION_BUS_ADDRESS"] = "unix:path=%s/bus" % p["rt"]
    env.update(env_d)
    xa = os.path.join(p["home"], ".Xauthority")
    if "XAUTHORITY" not in env and os.path.exists(xa):
        env["XAUTHORITY"] = xa
    args = [py, script, "--dir", p["dir"]] + (["--framed"] if CFG.get("status_box_framed") else [])
    if statusbox_systemd_run(p, env, args):
        STATUSBOX["launch_t"] = time.time(); STATUSBOX["msg"] = "on"
        if STATUSBOX["warned"] != "started":
            STATUSBOX["warned"] = "started"
            log_event("sys", "Status box on the screen started (%s, own unit)" % env_d.get("DISPLAY"))
        return True
    try:
        logf = open(os.path.join(p["rt"], "moveeye-statusbox.log"), "ab")
        STATUSBOX["proc"] = subprocess.Popen(args, env=env, stdin=subprocess.DEVNULL, stdout=logf, stderr=subprocess.STDOUT,
                                             start_new_session=True, **p["kw"])
        logf.close()
    except Exception as e:
        STATUSBOX["msg"] = "start: " + str(e)[:120]
        log_event("sys", "Status box could not start: " + str(e)[:150])
        return False
    STATUSBOX["launch_t"] = time.time(); STATUSBOX["msg"] = "on"
    if STATUSBOX["warned"] != "started":
        STATUSBOX["warned"] = "started"
        log_event("sys", "Status box on the screen started (%s)" % env_d.get("DISPLAY"))
    return True


def statusbox_systemd_run(p, env, args):
    """start the box OUTSIDE the service of MoveEye (own transient unit): a stopped / restarted / killed MoveEye service
    would otherwise take the box with it (systemd stops the whole control group) - and the box is there to show exactly
    that. False = not possible here (no systemd, tests): then a normal child process."""
    if os.environ.get("MOVEEYE_STATUSBOX_DIR") or not shutil.which("systemd-run"):
        return False
    cmd = ["systemd-run", "--collect", "--quiet", "--unit", "moveeye-statusbox-%d" % int(time.time())]
    run_env = dict(os.environ)
    if hasattr(os, "getuid") and os.getuid() == 0:
        if not p["kw"]:
            return False                                      # never as root on the desktop
        cmd += ["--uid=%d" % p["uid"], "--gid=%d" % p["gid"]]
    else:
        cmd += ["--user"]
        run_env.update(XDG_RUNTIME_DIR=p["rt"])
        if os.path.exists(os.path.join(p["rt"], "bus")):
            run_env["DBUS_SESSION_BUS_ADDRESS"] = "unix:path=%s/bus" % p["rt"]
    cmd += ["--setenv=%s=%s" % kv for kv in env.items()] + ["--"] + args
    try:
        r = subprocess.run(cmd, env=run_env, capture_output=True, text=True, timeout=20)
    except (OSError, subprocess.SubprocessError):
        return False
    if r.returncode != 0:
        log_event("sys", "Status box: systemd-run did not work (%s) - as a child process" % (r.stderr or r.stdout).strip()[:150])
        return False
    return True


def statusbox_stop(p):
    """switched off: the box ends by itself (field «box»), here the process and the autostart entry"""
    pid = statusbox_running(p)
    if pid:
        try:
            os.kill(pid, signal.SIGTERM)
        except OSError:
            pass
    if not os.environ.get("MOVEEYE_STATUSBOX_DIR"):
        f = os.path.join(p["home"], ".config", "autostart", "moveeye-statusbox.desktop")
        if os.path.exists(f):
            try:
                os.remove(f)                                   # only our own entry (the switch is off)
            except OSError:
                pass
    STATUSBOX["msg"] = "off"


def statusbox_tick(now=None):
    """one round: write the status; every 30 s look whether the box runs"""
    now = now or time.time()
    p = statusbox_paths()
    if p is None:
        STATUSBOX["msg"] = "no desktop user"
        return
    if not statusbox_wanted():
        if STATUSBOX["msg"] not in ("off", ""):
            _sbox_write(p["status"], json.dumps({"t": now, "pid": os.getpid(), "box": False}), p)
            statusbox_stop(p)
        return
    webprobe_start()
    _sbox_write(p["status"], json.dumps(statusbox_data(), ensure_ascii=False, default=str), p)
    if now - STATUSBOX["launch_t"] >= STATUSBOX_CHECK_S or STATUSBOX["msg"] in ("", "off"):
        STATUSBOX["launch_t"] = now
        script = statusbox_install(p)
        if script and not statusbox_running(p):
            statusbox_launch(p, script)


def statusbox_loop():
    while True:
        try:
            statusbox_tick()
        except Exception as e:
            print(f"status box: {e}")
        time.sleep(STATUSBOX_WRITE_S)


def _statusbox_waiter():
    """like the self-healing: starts once the camera loop object exists (never in the self-test)"""
    for _ in range(600):
        time.sleep(1.0)
        if WATCH_REF.get("w") is not None:
            if not STATUSBOX["started"]:
                STATUSBOX["started"] = True
                threading.Thread(target=statusbox_loop, daemon=True, name="statusbox").start()
            return


if not SELFTEST_MODE:                                   # 4.71.0: never with --self-test / --make-manifest (010)
    threading.Thread(target=_statusbox_waiter, daemon=True, name="statusbox-wait").start()


def statusbox_raise_poll(root):
    """from App._update_state (570, every 0.5 s): the window counts as running; a click on the box brings it to the front"""
    STATUSBOX["win_t"] = time.time()
    p = STATUSBOX.get("paths")
    if not p:
        return
    f = os.path.join(p["rt"], "moveeye-raise")
    if os.path.exists(f):
        try:
            os.remove(f)
        except OSError:
            pass
        try:
            root.deiconify(); root.lift(); root.focus_force()
            root.attributes("-topmost", True); root.after(600, lambda: root.attributes("-topmost", False))
        except Exception:
            pass


# ---- the switch: Settings → System & updates → Device & help (after «Small message on the Pi's desktop») -----------------------
_SBOX_LABEL = "Status box on the Pi screen (always on top: running / web page not reachable, viewers, protection, details)"
_sbox_i = max([i for i, x in enumerate(TOGGLES) if x[1] == "desktop_notice"] or [len(TOGGLES) - 1])
TOGGLES.insert(_sbox_i + 1, (TOGGLES[_sbox_i][0], "status_box", _SBOX_LABEL))
TOGGLES.insert(_sbox_i + 2, (TOGGLES[_sbox_i][0], "status_box_framed", "Status box with a normal window frame (if the box does not stay on top)"))
SET_HELP["status_box"] = ("A small box on the screen of the Pi (desktop or VNC) that always stays on top: green «MoveEye is running», red "
                          "«Web page not reachable» or «MoveEye is not running», yellow «starting» - with the number of viewers, protection "
                          "and version; the details (CPU, temperature, memory, battery, SD card, network, cameras, recording, last message) "
                          "can be folded. The box is its own small program: it asks the web page itself every 5 seconds, so it shows red "
                          "also when MoveEye hangs. Click: opens MoveEye. Drag: move. «▁»: only a small symbol. Only on a Raspberry Pi with "
                          "desktop.", "On.")

_SBOX_HELP = {
 "de": '<h3>Status-Anzeige am Pi-Bildschirm</h3><p>Am Bildschirm des Pi (direkt oder über VNC) steht immer obenauf ein kleines Kästchen: '
       '<b>grün «MoveEye läuft»</b>, <b>rot «Web nicht erreichbar»</b> oder «MoveEye läuft nicht», <b>gelb «startet»</b> – dazu die Zahl der Zuschauer '
       '(Browser, die gerade schauen), Schutz und Version. Darunter, einklappbar mit «▾»: CPU und Temperatur, RAM, Akku, freier Platz auf der '
       'SD-Karte, Netz (WLAN, IP, Tailscale), Kameras, Aufnahme, letzte Meldung und die Antwortzeit der Webseite. Das Kästchen ist ein eigenes '
       'kleines Programm und fragt die Webseite alle 5 Sekunden selbst – es zeigt also auch rot, wenn MoveEye hängt. Klick: MoveEye öffnen; '
       'ziehen: verschieben; «▁»: nur ein Symbol. Ein- und ausschalten: Einstellungen → System & Updates → Gerät &amp; Hilfe.</p>'
       '<h3>Web-Wächter</h3><p>MoveEye fragt die eigene Webseite (und die sichere Seite https) alle 10 Sekunden. Antwortet sie 3-mal nacheinander '
       'nicht, schreibt MoveEye eine Diagnose ins Protokoll (und in den Ordner «diagnose») und startet <b>nur die Webseite</b> neu – Kamera, '
       'Alarm und Schutz laufen weiter. Hängt sie innert 10 Minuten wieder, startet sich MoveEye selbst neu (wie bei einem Update).</p>',
 "en": '<h3>Status box on the Pi screen</h3><p>On the screen of the Pi (directly or over VNC) a small box always stays on top: '
       '<b>green «MoveEye is running»</b>, <b>red «Web page not reachable»</b> or «MoveEye is not running», <b>yellow «starting»</b> – with the number of viewers '
       '(browsers that watch right now), protection and version. Below, folded with «▾»: CPU and temperature, memory, battery, free space on the '
       'SD card, network (Wi-Fi, IP, Tailscale), cameras, recording, last message and the answer time of the web page. The box is a small program '
       'of its own and asks the web page itself every 5 seconds – so it shows red also when MoveEye hangs. Click: open MoveEye; drag: move; '
       '«▁»: only a symbol. On and off: Settings → System & updates → Device &amp; help.</p>'
       '<h3>Web watchdog</h3><p>MoveEye asks its own web page (and the secure page https) every 10 seconds. If it does not answer 3 times in a row, '
       'MoveEye writes a diagnosis into the log (and into the folder «diagnose») and starts <b>only the web page</b> afresh – camera, alarm '
       'and protection keep running. If it hangs again within 10 minutes, MoveEye restarts itself (like after an update).</p>',
 "fr": '<h3>Affichage d’état sur l’écran du Pi</h3><p>Sur l’écran du Pi (directement ou par VNC), une petite boîte reste toujours au premier plan : '
       '<b>vert «MoveEye fonctionne»</b>, <b>rouge «Page web injoignable»</b> ou «MoveEye ne fonctionne pas», <b>jaune «démarre»</b> – avec le nombre de '
       'spectateurs, la protection et la version. En dessous, repliable avec «▾» : CPU et température, mémoire, batterie, place libre sur la carte SD, '
       'réseau, caméras, enregistrement, dernier message et temps de réponse de la page web. La boîte est un petit programme à part et interroge la '
       'page web elle-même toutes les 5 secondes – elle passe donc au rouge même si MoveEye est bloqué. Clic : ouvrir MoveEye ; glisser : déplacer ; '
       '«▁» : seulement un symbole. Activer / désactiver : Réglages → Système et mises à jour → Appareil &amp; aide.</p>'
       '<h3>Surveillance web</h3><p>MoveEye interroge sa page web (et la page sécurisée https) toutes les 10 secondes. Sans réponse 3 fois de suite, '
       'MoveEye écrit un diagnostic dans le journal et redémarre <b>seulement la page web</b> – caméra, alarme et protection continuent. Si elle se '
       'bloque de nouveau dans les 10 minutes, MoveEye redémarre lui-même.</p>',
 "it": '<h3>Indicatore di stato sullo schermo del Pi</h3><p>Sullo schermo del Pi (direttamente o via VNC) un piccolo riquadro resta sempre in primo piano: '
       '<b>verde «MoveEye è in funzione»</b>, <b>rosso «Pagina web non raggiungibile»</b> o «MoveEye non è in funzione», <b>giallo «si avvia»</b> – con il numero '
       'di spettatori, la protezione e la versione. Sotto, richiudibile con «▾»: CPU e temperatura, memoria, batteria, spazio libero sulla scheda SD, '
       'rete, telecamere, registrazione, ultimo messaggio e tempo di risposta della pagina web. Il riquadro è un piccolo programma a sé e interroga la '
       'pagina web ogni 5 secondi – diventa quindi rosso anche se MoveEye è bloccato. Clic: aprire MoveEye; trascinare: spostare; «▁»: solo un simbolo. '
       'Attivare / disattivare: Impostazioni → Sistema e aggiornamenti → Dispositivo &amp; aiuto.</p>'
       '<h3>Sorveglianza web</h3><p>MoveEye interroga la propria pagina web (e la pagina sicura https) ogni 10 secondi. Senza risposta 3 volte di '
       'fila, MoveEye scrive una diagnosi nel protocollo e riavvia <b>solo la pagina web</b> – telecamera, allarme e protezione continuano. Se si '
       'blocca di nuovo entro 10 minuti, MoveEye si riavvia da solo.</p>',
 "rm": '<h3>Indicaziun dal status sin il visur dal Pi</h3><p>Sin il visur dal Pi (directamain u via VNC) stat adina sisum ina pitschna stgatla: '
       '<b>verd «MoveEye funcziuna»</b>, <b>cotschen «Pagina web betg cuntanschibla»</b> u «MoveEye na funcziuna betg», <b>mellen «aviva»</b> – cun il dumber '
       'da spectaturs, la protecziun e la versiun. Sutvart, serrabel cun «▾»: CPU e temperatura, memoria, accu, plaz liber sin la carta SD, rait, '
       'cameras, registraziun, ultim messadi e temp da resposta da la pagina web. La stgatla è in agen pitschen program e dumonda la pagina web '
       'mintga 5 secundas – ella daventa pia cotschna er sche MoveEye penda. Clic: avrir MoveEye; trair: spustar; «▁»: mo in simbol. '
       'Activar / deactivar: Parameters → Sistem ed actualisaziuns → Apparat &amp; agid.</p>'
       '<h3>Guardian web</h3><p>MoveEye dumonda l’atgna pagina web (e la pagina segira https) mintga 10 secundas. Sch’ella na respunda 3 giadas '
       'en cuntinuaziun betg, scriva MoveEye ina diagnosa en il protocol e reavia <b>mo la pagina web</b> – camera, alarm e protecziun '
       'funcziunan vinavant. Sch’ella penda puspè entaifer 10 minutas, sa reavia MoveEye sez.</p>',
}


def _help_sbox(doc, lang):
    """into the chapter «Memory card & self-healing» (609), before its end"""
    if 'id="statusbox"' in doc:
        return doc
    i = doc.find('<section id="sdcard"')
    j = doc.find("</section>", i) if i >= 0 else -1
    return doc[:j] + '<a id="statusbox"></a>' + _SBOX_HELP[lang] + doc[j:] if j >= 0 else doc


_hp_en = HELP_PAGE.find('<div lang="en">')
if _hp_en > 0:
    HELP_PAGE = _help_sbox(HELP_PAGE[:_hp_en], "de") + _help_sbox(HELP_PAGE[_hp_en:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_sbox(HELP_X[_L], _L)

_HX_STATUSBOX = {
    _SBOX_LABEL: ("Status-Anzeige am Pi-Bildschirm (immer obenauf: läuft / Web nicht erreichbar, Zuschauer, Schutz, Details)",
                "Affichage d’état sur l’écran du Pi (toujours au premier plan : fonctionne / page web injoignable, spectateurs, protection, détails)",
                "Indicatore di stato sullo schermo del Pi (sempre in primo piano: in funzione / pagina web non raggiungibile, spettatori, protezione, dettagli)",
                "Indicaziun dal status sin il visur dal Pi (adina sisum: funcziuna / pagina web betg cuntanschibla, spectaturs, protecziun, detagls)"),
    "Status box with a normal window frame (if the box does not stay on top)":
        ("Status-Anzeige mit normalem Fensterrahmen (falls das Kästchen nicht obenauf bleibt)",
         "Affichage d’état avec un cadre de fenêtre normal (si la boîte ne reste pas au premier plan)",
         "Indicatore di stato con una normale cornice di finestra (se il riquadro non resta in primo piano)",
         "Indicaziun dal status cun in rom da fanestra normal (sche la stgatla na resta betg sisum)"),
    SET_HELP["status_box"][0]:
        ("Ein kleines Kästchen am Bildschirm des Pi (Desktop oder VNC), das immer obenauf bleibt: grün «MoveEye läuft», rot «Web nicht erreichbar» "
         "oder «MoveEye läuft nicht», gelb «startet» – mit der Zahl der Zuschauer, Schutz und Version; die Details (CPU, Temperatur, RAM, Akku, "
         "SD-Karte, Netz, Kameras, Aufnahme, letzte Meldung) lassen sich einklappen. Das Kästchen ist ein eigenes kleines Programm: es fragt die "
         "Webseite alle 5 Sekunden selbst und zeigt darum auch rot, wenn MoveEye hängt. Klick: öffnet MoveEye. Ziehen: verschieben. «▁»: nur ein "
         "kleines Symbol. Nur auf einem Raspberry Pi mit Desktop.",
         "Une petite boîte sur l’écran du Pi (bureau ou VNC) qui reste toujours au premier plan : vert «MoveEye fonctionne», rouge «Page web "
         "injoignable» ou «MoveEye ne fonctionne pas», jaune «démarre» – avec le nombre de spectateurs, la protection et la version ; les détails "
         "(CPU, température, mémoire, batterie, carte SD, réseau, caméras, enregistrement, dernier message) se replient. La boîte est un petit "
         "programme à part : elle interroge la page web toutes les 5 secondes et passe donc au rouge même si MoveEye est bloqué. Clic : ouvre "
         "MoveEye. Glisser : déplacer. «▁» : seulement un petit symbole. Seulement sur un Raspberry Pi avec bureau.",
         "Un piccolo riquadro sullo schermo del Pi (desktop o VNC) che resta sempre in primo piano: verde «MoveEye è in funzione», rosso «Pagina web "
         "non raggiungibile» o «MoveEye non è in funzione», giallo «si avvia» – con il numero di spettatori, la protezione e la versione; i dettagli "
         "(CPU, temperatura, memoria, batteria, scheda SD, rete, telecamere, registrazione, ultimo messaggio) si possono richiudere. Il riquadro è "
         "un piccolo programma a sé: interroga la pagina web ogni 5 secondi e diventa quindi rosso anche se MoveEye è bloccato. Clic: apre MoveEye. "
         "Trascinare: spostare. «▁»: solo un piccolo simbolo. Solo su un Raspberry Pi con desktop.",
         "Ina pitschna stgatla sin il visur dal Pi (desktop u VNC) che resta adina sisum: verd «MoveEye funcziuna», cotschen «Pagina web betg "
         "cuntanschibla» u «MoveEye na funcziuna betg», mellen «aviva» – cun il dumber da spectaturs, la protecziun e la versiun; ils detagls (CPU, "
         "temperatura, memoria, accu, carta SD, rait, cameras, registraziun, ultim messadi) sa laschan serrar. La stgatla è in agen pitschen "
         "program: ella dumonda la pagina web mintga 5 secundas e daventa pia cotschna er sche MoveEye penda. Clic: avra MoveEye. Trair: spustar. "
         "«▁»: mo in pitschen simbol. Mo sin in Raspberry Pi cun desktop."),
    "MoveEye is running": ("MoveEye läuft", "MoveEye fonctionne", "MoveEye è in funzione", "MoveEye funcziuna"),
    "Web page not reachable": ("Web nicht erreichbar", "Page web injoignable", "Pagina web non raggiungibile", "Pagina web betg cuntanschibla"),
    "starting": ("startet", "démarre", "si avvia", "aviva"),
    "Web page starts afresh": ("Web startet neu", "La page web redémarre", "La pagina web si riavvia", "La pagina web reaviva"),
    "MoveEye is not running": ("MoveEye läuft nicht", "MoveEye ne fonctionne pas", "MoveEye non è in funzione", "MoveEye na funcziuna betg"),
    "MoveEye does not answer": ("MoveEye antwortet nicht", "MoveEye ne répond pas", "MoveEye non risponde", "MoveEye na respunda betg"),
    "Viewers": ("Zuschauer", "Spectateurs", "Spettatori", "Spectaturs"),
    "Protection": ("Schutz", "Protection", "Protezione", "Protecziun"),
    "Click: open MoveEye · drag: move": ("Klick: MoveEye öffnen · Ziehen: verschieben", "Clic : ouvrir MoveEye · glisser : déplacer",
                                          "Clic: aprire MoveEye · trascinare: spostare", "Clic: avrir MoveEye · trair: spustar"),
    "Details": ("Details", "Détails", "Dettagli", "Detagls"),
    "Only a symbol": ("Nur ein Symbol", "Seulement un symbole", "Solo un simbolo", "Mo in simbol"),
    "no data from MoveEye": ("keine Daten von MoveEye", "pas de données de MoveEye", "nessun dato da MoveEye", "naginas datas da MoveEye"),
    "SD card": ("SD-Karte", "Carte SD", "Scheda SD", "Carta SD"),
    "free": ("frei", "libre", "libero", "liber"),
    "Own Wi-Fi": ("Eigenes WLAN", "Wi-Fi propre", "Wi-Fi proprio", "Agen WLAN"),
    "devices": ("Geräte", "appareils", "dispositivi", "apparats"),
    "Wi-Fi": ("WLAN", "Wi-Fi", "Wi-Fi", "WLAN"),
    "on": ("an", "activé", "attivo", "activà"),
    "no network": ("kein Netz", "pas de réseau", "nessuna rete", "nagina rait"),
    "Cameras ok": ("Kameras ok", "Caméras ok", "Telecamere ok", "Cameras ok"),
    "Camera": ("Kamera", "Caméra", "Telecamera", "Camera"),
    "no camera": ("keine Kamera", "pas de caméra", "nessuna telecamera", "nagina camera"),
    "not connected": ("nicht verbunden", "non connectée", "non collegata", "betg colliada"),
    "recording": ("Aufnahme läuft", "enregistrement en cours", "registrazione in corso", "registraziun en curs"),
    "Last message": ("Letzte Meldung", "Dernier message", "Ultimo messaggio", "Ultim messadi"),
    "no answer": ("keine Antwort", "pas de réponse", "nessuna risposta", "nagina resposta"),
    "ok": ("ok", "ok", "ok", "ok"),
    "Live": ("Live", "Direct", "Live", "Live"),
    "Battery": ("Akku", "Batterie", "Batteria", "Accu"),
    "charging": ("lädt", "en charge", "in carica", "chargia"),
    "Mains power": ("Netzstrom", "Secteur", "Rete elettrica", "Current da rait"),
    "Status of MoveEye on the screen": ("Status von MoveEye am Bildschirm", "État de MoveEye à l’écran", "Stato di MoveEye sullo schermo",
                                        "Status da MoveEye sin il visur"),
    "connecting…": ("verbindet …", "connexion …", "connessione …", "connectar …"),
    "connection lost - reconnecting": ("Verbindung weg – verbindet neu", "connexion perdue – reconnexion", "connessione persa – riconnessione",
                                       "colliaziun persa – colliar da nov"),
}
hx_register(_HX_STATUSBOX)


# ---- self-test ----------------------------------------------------------------------------------------------------------
def statusbox_selftest():
    """the data for the box (all languages, no emoji: Tk on the Pi cannot draw colour emoji), the switch, the script compiles,
    the box judges red / green / yellow right, the web watchdog decides web page first, then MoveEye"""
    import tempfile
    assert any(x[1] == "status_box" for x in TOGGLES) and CFG.get("status_box", True) is True and DEFAULTS["status_box"] is True
    compile(STATUSBOX_SRC, "moveeye_statusbox.py", "exec")
    for L in LANGS:
        d = statusbox_data() if L == cur_lang() else None
        tx = statusbox_texts(L)
        for k, v in tx.items():
            assert v and not any(ord(c) >= 0x1F000 for c in v), (L, k, v)
        for t_, lv in statusbox_lines(L):
            assert lv in ("", "ok", "warn", "bad") and not any(ord(c) >= 0x1F000 for c in t_), (L, t_)
        if L != "en":
            assert tx["run"] != "MoveEye is running", L
        if d:
            json.dumps(d, default=str)
            assert d["box"] is True and d["version"] == APP_VERSION and isinstance(d["viewers"], int)
    ns = {"__name__": "statusbox_probe", "__file__": os.path.join(tempfile.gettempdir(), "moveeye_statusbox.py")}
    exec(compile(STATUSBOX_SRC, "moveeye_statusbox.py", "exec"), ns)
    now = time.time()
    ns["PROBE"].update(fails=0, ok=True, https=None)
    assert ns["judge"]({"t": now, "pid": 1, "phase": "run", "web_ok": True}, now, 0)[0] == "ok"
    assert ns["judge"]({"t": now, "pid": 1, "phase": "run", "web_ok": False}, now, 0)[0] == "bad"
    assert ns["judge"]({"t": now, "pid": 1, "phase": "start"}, now, 0)[0] == "warn"
    assert ns["judge"]({"t": now, "pid": 1, "web": "restart"}, now, 0)[0] == "warn"
    assert ns["judge"]({"t": now - 30, "pid": 1}, now, 0)[1] == ns["TX0"]["no_answer"]           # file old, web answers: hangs
    ns["PROBE"].update(fails=3, ok=False)
    assert ns["judge"]({"t": now, "pid": 1, "phase": "run", "web_ok": True}, now, 0)[0] == "bad"   # the box's own request counts
    assert ns["judge"]({}, now, 0)[1] == ns["TX0"]["not_running"]
    assert ns["judge"]({}, now, now - 5)[0] == "warn"                                             # just started itself: wait
    # the watchdog: 3 × no answer -> web page afresh; again within 10 min -> MoveEye restarts
    keep = (dict(SELFHEAL), {k: dict(v) if isinstance(v, dict) else v for k, v in WEBPROBE.items()})
    calls = []
    g = globals()
    old = {k: g[k] for k in ("web_restart_only", "selfheal_restart", "web_diag", "_sh_busy")}
    try:
        def fake_web(w):
            calls.append(("web", w)); WEBPROBE["web_restart"][w] = time.time()
            return True
        g["web_restart_only"] = fake_web
        g["selfheal_restart"] = lambda part, why: calls.append(("all", part)) or True
        g["web_diag"] = lambda why, w="": calls.append(("diag", w)) or ""
        g["_sh_busy"] = lambda: False
        SELFHEAL.update(on=True, t0=time.time() - 3600)
        WEBPROBE["web_restart"] = {}
        WEBPROBE["main"] = {"fails": 2, "t": time.time(), "ok": False}
        assert webwatch_decide() == "" and not calls
        WEBPROBE["main"]["fails"] = 3
        assert webwatch_decide() == "web_only" and calls == [("diag", "main"), ("web", "main")], calls
        WEBPROBE["main"]["fails"] = 3
        assert webwatch_decide() == "web" and calls[-1] == ("all", "web"), calls
        WEBPROBE["web_restart"] = {"main": time.time() - 3600}
        WEBPROBE["main"]["fails"] = 3; calls.clear()
        assert webwatch_decide() == "web_only"
    finally:
        g.update(old)
        SELFHEAL.clear(); SELFHEAL.update(keep[0])
        WEBPROBE.clear(); WEBPROBE.update(keep[1])
    # the status file for a desktop user (test folder), never the real one
    d_ = tempfile.mkdtemp(prefix="mw_sb_")
    try:
        p = {"uid": os.getuid(), "gid": os.getgid(), "home": d_, "name": "", "rt": d_, "dir": d_, "kw": {}, "status": os.path.join(d_, "s.json")}
        assert _sbox_write(p["status"], "x", p) is True and _sbox_write(p["status"], "x", p) is False
        c = json.loads(statusbox_conf(p))
        assert c["port"] == int(CFG["web_port"]) and c["status"] == p["status"] and c["tx"]["run"]
        assert "Exec=" in statusbox_desktop(p, os.path.join(d_, "moveeye_statusbox.py"))

        class FakeRoot:                                     # the window (App): a click on the box brings it to the front
            calls = []

            def __getattr__(self, name):
                return lambda *a, **k: FakeRoot.calls.append(name)
        keep_p = STATUSBOX.get("paths")
        try:
            STATUSBOX["paths"] = p
            open(os.path.join(d_, "moveeye-raise"), "w").close()
            statusbox_raise_poll(FakeRoot())
            assert {"deiconify", "lift"} <= set(FakeRoot.calls) and not os.path.exists(os.path.join(d_, "moveeye-raise"))
            assert statusbox_data()["win"] is True
        finally:
            STATUSBOX["paths"] = keep_p; STATUSBOX["win_t"] = 0.0
    finally:
        shutil.rmtree(d_, ignore_errors=True)
    return "texts in %d languages, box red / green / yellow, watchdog: web page first, then MoveEye" % len(LANGS)


SELFTEST_EXTRA.append(("Status box on the Pi screen and web watchdog (639zzzzzzzs, 145)", statusbox_selftest))
