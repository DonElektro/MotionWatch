#@ MoveEye – Teil 260: mehrere Motion-Watch-Geräte. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, programm
#@ Einstieg: device_uid(), fleet_hello(), fleet_poll_one()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: –
#@ Entscheide: –
# ----------------------------------------------------------------------------
# Several devices: one MoveEye shows the others (Cameras page): picture, armed / alarm, battery, last event; arm or
#   disarm one or all. The other devices are reached over the network (home network or Tailscale) with their own password.
#   Passwords are only ever sent to the address of that device.
# ----------------------------------------------------------------------------
FLEET = {"state": {}, "seen": 0.0, "snaps": {}, "lock": threading.Lock()}
_FLEET_URL = re.compile(r"^https?://[A-Za-z0-9.\-\[\]:]{1,120}(:\d{1,5})?/?$")


def device_uid():
    """Short id of this Pi (from /etc/machine-id): the same device over two addresses is shown once."""
    if not FLEET.get("uid"):
        try:
            with open("/etc/machine-id") as f:
                raw = f.read().strip()
        except OSError:
            raw = str(uuid.getnode())
        FLEET["uid"] = hashlib.sha256(("motionwatch|" + raw).encode()).hexdigest()[:12]
    return FLEET["uid"]


def fleet_hello():
    """Small status of this device for the overview of another one."""
    imp = [e for e in STATE["events"] if e.get("imp")][:1]
    b = STATE.get("battery") or {}
    return {"app": "Motion Watch", "uid": device_uid(), "name": CFG["device_name"] or "MoveEye", "version": APP_VERSION, "arm": STATE["arm_state"],
            "persons": STATE["persons"], "recording": bool(STATE.get("recording")), "fps": STATE.get("fps"),
            "battery": b.get("pct"), "mains": (not b.get("on_battery")) if b.get("src") == "ups" and not b.get("unclear") else None,
            "temp": STATE.get("cpu_temp"), "last": (imp[0].get("t", "")[:5] + " " + imp[0].get("text", ""))[:120] if imp else "",
            "tamper": (STATE.get("tamper") or {}).get("last", ""), "time": datetime.now().strftime("%H:%M:%S")}


def _fleet_https(dev, path, data, h, timeout):
    """2.98.x («Anmelden nur verschlüsselt», 574): the password goes to the other device over its secure page (https, port + 1).
    Its certificate is self-made: it is remembered at the first contact (fingerprint in the device entry) and must stay
    the same afterwards. None = that device has no secure page (older MoveEye) - then plain http as before."""
    import http.client, ssl
    from urllib.parse import urlsplit
    u = urlsplit(dev["url"])
    if u.scheme != "http" or not u.port or time.time() < FLEET.setdefault("no_tls", {}).get(dev.get("id") or dev["url"], 0):
        return None
    ctx = ssl.SSLContext(ssl.PROTOCOL_TLS_CLIENT); ctx.check_hostname = False; ctx.verify_mode = ssl.CERT_NONE
    con = http.client.HTTPSConnection(u.hostname, u.port + 1, timeout=timeout, context=ctx)
    try:
        try:
            con.connect()
        except (OSError, ssl.SSLError):
            FLEET["no_tls"][dev.get("id") or dev["url"]] = time.time() + 600     # try https again in 10 minutes
            return None
        fp = hashlib.sha256(con.sock.getpeercert(True) or b"").hexdigest()
        if dev.get("fp") and dev["fp"] != fp:
            raise urllib.error.HTTPError(dev["url"], 495, "certificate of the device changed", {}, None)
        if not dev.get("fp") and dev in CFG["fleet"]:
            dev["fp"] = fp; save_settings()
        con.request("POST" if data is not None else "GET", path, body=json.dumps(data).encode() if data is not None else None, headers=h)
        r = con.getresponse()
        body = r.read(4 * 1024 * 1024)
        if r.status >= 400:
            raise urllib.error.HTTPError(dev["url"] + path, r.status, r.reason, r.headers, None)
        return body, r.getheader("Content-Type", "")
    finally:
        con.close()


def _fleet_req(dev, path, data=None, timeout=4.0):
    import base64
    url = dev["url"].rstrip("/") + path
    h = {"Content-Type": "application/json"} if data is not None else {}
    if dev.get("pw"):
        h["Authorization"] = "Basic " + base64.b64encode(("mw:" + dev["pw"]).encode()).decode()
        res = _fleet_https(dev, path, data, dict(h, **{"User-Agent": "MotionWatch/" + APP_VERSION}), timeout)
        if res is not None:
            return res
    req = urllib.request.Request(url, data=json.dumps(data).encode() if data is not None else None, headers=h, method="POST" if data is not None else "GET")
    opener = urllib.request.build_opener(urllib.request.ProxyHandler({}))      # devices are in the own network: no proxy
    with opener.open(req, timeout=timeout) as r:
        return r.read(4 * 1024 * 1024), r.headers.get("Content-Type", "")


def fleet_poll_one(dev):
    try:
        raw, _ct = _fleet_req(dev, "/api/fleet_state")
        st = json.loads(raw.decode()); st["ok"] = True; st["err"] = ""
        if not dev.get("name") and st.get("name") and dev in CFG["fleet"]:
            dev["name"] = str(st["name"])[:40]; save_settings()
    except urllib.error.HTTPError as e:
        st = {"ok": False, "err": "password wrong" if e.code == 401 else f"HTTP {e.code}"}
    except Exception as e:
        st = {"ok": False, "err": "not reachable"}
    st["checked"] = time.time()
    try:
        fleet_handover(dev, st)                          # 2.96.7 (makeover 16): a person goes from one device to the next
    except Exception as _qe:
        log_quiet("fleet.handover", _qe, net_ok=True)
    with FLEET["lock"]:
        old = FLEET["state"].get(dev["id"], {})
        if old.get("ok") and not st["ok"] and is_armed():
            log_event("sys", f"Device {dev.get('name') or dev['url']} not reachable any more")
        FLEET["state"][dev["id"]] = st
    return st


def fleet_loop():
    while True:
        time.sleep(1.0)
        devs = list(CFG["fleet"])
        if not devs:
            continue
        busy = time.time() - FLEET["seen"] < 60 or is_armed()     # 2.96.7: armed - often, for the handover
        for d in devs:
            last = FLEET["state"].get(d["id"], {}).get("checked", 0)
            if time.time() - last > (4 if busy else 60):
                fleet_poll_one(d)


def fleet_add(url, name="", pw=""):
    url = str(url or "").strip()
    if not url.startswith("http"):
        url = "http://" + url
    if re.match(r"^https?://[^/:]+$", url):
        url += f":{CFG['web_port']}"
    if not _FLEET_URL.match(url):
        return False, "invalid address (e.g. http://192.168.1.20:5000)", None
    if any(d["url"].rstrip("/") == url.rstrip("/") for d in CFG["fleet"]):
        return False, "this device is in the list already", None
    if len(CFG["fleet"]) >= 12:
        return False, "at most 12 devices", None
    dev = {"id": uuid.uuid4().hex[:8], "url": url.rstrip("/"), "name": str(name or "")[:40], "pw": str(pw or "")[:64]}
    st = fleet_poll_one(dev)
    if st.get("uid") == device_uid():
        FLEET["state"].pop(dev["id"], None)
        return False, "this is this device itself", None
    if st.get("ok") and not dev["name"]:
        dev["name"] = str(st.get("name") or "")[:40]
    CFG["fleet"] = CFG["fleet"] + [dev]; save_settings()
    log_event("sys", f"Device added to the overview: {dev['name'] or url}")
    return True, "", dev["id"]


def fleet_scan():
    """Look for other MoveEye devices: own network (x.y.z.1-254, same port) + Tailscale devices."""
    from concurrent.futures import ThreadPoolExecutor
    ips = set()
    ip = wifi_ip()
    if ip and ip.count(".") == 3:
        pre = ip.rsplit(".", 1)[0]
        ips |= {f"{pre}.{i}" for i in range(1, 255)} - {ip}
    try:
        ips |= set((tailscale_status().get("peers") or {}).keys())
    except Exception:
        pass
    known = {d["url"] for d in CFG["fleet"]}
    found = []

    def probe(a):
        if ":" in a:
            return None
        url = f"http://{a}:{CFG['web_port']}"
        if url in known:
            return None
        try:
            raw, _ = _fleet_req({"url": url}, "/api/fleet_state", timeout=0.8)
            j = json.loads(raw.decode())
            return {"url": url, "name": j.get("name", ""), "needs_pw": False, "uid": j.get("uid", "")} if j.get("app") in ("Motion Watch", "MoveEye") else None
        except urllib.error.HTTPError as e:
            if e.code == 401 and ("Motion Watch" in str(e.headers.get("WWW-Authenticate", "")) or "MoveEye" in str(e.headers.get("WWW-Authenticate", ""))):
                return {"url": url, "name": "", "needs_pw": True}
            if e.code == 403:                            # 574: a MoveEye that takes the password only over https
                try:
                    if json.loads(e.read(4096).decode()).get("https"):
                        return {"url": url, "name": "", "needs_pw": True}
                except Exception:
                    pass
        except Exception:
            pass
        return None
    have = {device_uid()} | {st.get("uid") for st in FLEET["state"].values() if st.get("uid")}
    with ThreadPoolExecutor(64) as ex:
        for r in ex.map(probe, sorted(ips)):
            if r and (not r.get("uid") or r["uid"] not in have):
                found.append(r)
                if r.get("uid"):
                    have.add(r["uid"])
    return found


def fleet_snap(dev_id):
    dev = next((d for d in CFG["fleet"] if d["id"] == dev_id), None)
    if dev is None:
        return None
    c = FLEET["snaps"].get(dev_id)
    if c and time.time() - c[0] < 2.0:
        return c[1]
    try:
        raw, _ct = _fleet_req(dev, "/snapshot.jpg", timeout=5)
        img = cv2.imdecode(np.frombuffer(raw, np.uint8), cv2.IMREAD_COLOR)
        if img is None:
            return None
        h, w = img.shape[:2]
        if w > 640:
            img = cv2.resize(img, (640, int(h * 640 / w)), interpolation=cv2.INTER_AREA)
        ok, buf = cv2.imencode(".jpg", img, [cv2.IMWRITE_JPEG_QUALITY, 70])
        data = buf.tobytes() if ok else None
    except Exception:
        data = None
    FLEET["snaps"][dev_id] = (time.time(), data)
    return data



# ---- 2.96.7 (Makeover-Punkt 16): Übergabe zwischen Geräten - eine Person verschwindet bei einem Gerät und taucht innert
# 40 s beim nächsten auf: «Übergabe A → B» im Protokoll (wichtig) und in der Liste FLEET["handover"] (Kameras-Seite / Zentrale).
FLEET.setdefault("seen_p", {})        # device -> time persons were last > 0 ("" = this device)
FLEET.setdefault("handover", [])


def fleet_handover(dev, st):
    now = time.time()
    me = CFG.get("device_name") or "MoveEye"
    if int(STATE.get("persons") or 0) > 0:
        if now - FLEET["seen_p"].get("", 0.0) > 15:       # new here: did another device see the person just before?
            for k, t in FLEET["seen_p"].items():
                if k and 2 < now - t < 40:
                    src = next((d.get("name") or d.get("url") for d in CFG["fleet"] if d["id"] == k), k)
                    log_event("person", f"Handover: person from {src} to {me}")
                    FLEET["handover"].insert(0, {"t": datetime.now().strftime("%H:%M:%S"), "from": src, "to": me})
                    del FLEET["handover"][20:]
                    break
        FLEET["seen_p"][""] = now
    name = dev.get("name") or dev.get("url", "?")
    had = FLEET["seen_p"].get(dev["id"], 0.0)
    if st.get("ok") and int(st.get("persons") or 0) > 0:
        if now - had > 15:                                  # new at this device: where was the person before?
            src = None
            for k, t in FLEET["seen_p"].items():
                if k != dev["id"] and 2 < now - t < 40:
                    src = me if k == "" else next((d.get("name") or d.get("url") for d in CFG["fleet"] if d["id"] == k), k)
            if src:
                txt = f"Handover: person from {src} to {name}"
                log_event("person", txt)
                FLEET["handover"].insert(0, {"t": datetime.now().strftime("%H:%M:%S"), "from": src, "to": name})
                del FLEET["handover"][20:]
        FLEET["seen_p"][dev["id"]] = now
