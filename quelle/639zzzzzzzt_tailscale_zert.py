#@ MoveEye – Teil 639zzzzzzzt_tailscale_zert: echtes https-Zertifikat über Tailscale («tailscale cert <name>.ts.net») für die sichere Seite (https), in DATA_DIR (0600), selbst erneuert, Rückfall auf das selbst ausgestellte Zertifikat; Anzeige in Netz & Zugang › Web-Stream (Web + Fenster). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: alle (keine sichere Zuordnung)
#@ Einstieg: _ra_639zzzzzzzt_tailscale_zert() (ROLE_HOOKS), _639zzzzzzzt_tailscale_zert_routes() (ROUTE_HOOKS: /api/ts_cert (POST)), tsc_files(),
#@    tsc_on(), tsc_until()
#@ Überschreibt: App._build_section (639zzzzzzzt_pi_claude), ensure_cert (420)
#@ Startet: –
#@ Tests: werkzeuge/claude_ordner_test.py, werkzeuge/dateimanager_test.py, werkzeuge/entwickler_kopie_test.py, werkzeuge/rollen_gleich_test.py,
#@    werkzeuge/schliessen_alle_test.py, dk_selftest, dm_selftest, tsc_selftest
#@ Entscheide: Tailscale-Zertifikat statt selbst ausgestelltem, Auftrag «2026-12-06_tailscale-zertifikat» (freigegeben vom Besitzer)
# ----------------------------------------------------------------------------
# Auftrag 2026-12-06_tailscale-zertifikat (Koordinator, freigegeben von Elektro): Safari warnt nach jedem Neustart vor dem selbst
# ausgestellten Zertifikat (Teil 420). Hier:
#   holen     Name aus «tailscale status --json» (Self.DNSName, muss in CertDomains stehen = «HTTPS Certificates» eingeschaltet),
#             dann «tailscale cert --cert-file - --key-file - <name>» (beides auf stdout: so gehört die Datei nie root). Erst
#             ohne, dann mit «sudo -n» (fragt nie nach einem Passwort). Als root direkt.
#   ablegen   DATA_DIR/tailscale_cert.pem und tailscale_key.pem, beide 0600, erst nach Prüfung (load_cert_chain) und atomar.
#   brauchen  Haken an ensure_cert (420, «# wraps»): ist das Tailscale-Zertifikat da, gültig und lesbar, nimmt die https-Seite es,
#             sonst wie bisher das selbst ausgestellte. Eigene --cert/--key gehen immer vor.
#   erneuern  alle TSC_TICK_S prüfen; fehlt es, anderer Name oder weniger als TSC_RENEW_DAYS Tage gültig: neu holen und in den
#             laufenden https-Servern (WEBSRV, 550) für neue Verbindungen einsetzen (socket.context) - ohne Neustart.
#   Rückfall  läuft es in weniger als 1 Tag ab und kommt kein neues: zurück auf das selbst ausgestellte.
#   Anzeige   Netz & Zugang › Web-Stream (Web und Fenster): Zertifikat, Adresse https://<name>.ts.net:<port>, Hinweis, Knopf
#             «Zertifikat jetzt holen» (nur Administrator). GET/POST /api/ts_cert.
# Ausschalten (ohne Menü): CFG["ts_cert"] = False.
# ----------------------------------------------------------------------------
TSC_TICK_S = 6 * 3600.0          # look at the certificate this often
TSC_FIRST_S = 45.0               # first look this long after the web page started
TSC_RENEW_DAYS = 30              # Let's Encrypt (via Tailscale) gives 90 days; renew when fewer are left
TSC_PATHS = ("/api/ts_cert",)
TSC = {"lock": threading.Lock(), "busy": False, "err": "", "t": 0.0, "name": "", "domains": None, "auto": False}
APPKEY_DENY_PATHS.update(TSC_PATHS)
LOCK_DENY_PATHS.update(TSC_PATHS)


def tsc_files():
    return os.path.join(DATA_DIR, "tailscale_cert.pem"), os.path.join(DATA_DIR, "tailscale_key.pem")


def tsc_on():
    if not CFG.get("ts_cert", True):
        return False
    try:
        if HOST.get("on"):
            return False
    except NameError:
        pass
    return True


def tsc_until(cert):
    """end of validity (epoch seconds) of a PEM certificate file, 0 when unknown"""
    try:
        import ssl
        return float(ssl.cert_time_to_seconds(ssl._ssl._test_decode_cert(cert)["notAfter"]))
    except Exception:
        pass
    try:
        import datetime as _dt
        from cryptography import x509
        with open(cert, "rb") as f:
            c = x509.load_pem_x509_certificate(f.read())
        na = getattr(c, "not_valid_after_utc", None) or c.not_valid_after.replace(tzinfo=_dt.timezone.utc)
        return na.timestamp()
    except Exception:
        return 0.0


def tsc_name_of(cert):
    """the DNS names in the certificate (for «is it still the right name?»)"""
    try:
        import ssl
        d = ssl._ssl._test_decode_cert(cert)
        return [v for k, v in d.get("subjectAltName", ()) if k == "DNS"]
    except Exception:
        return []


def tsc_valid(cert, key, min_s=86400.0):
    """True when both files are there, readable as a TLS pair and the certificate is still valid for min_s seconds"""
    if not (os.path.isfile(cert) and os.path.isfile(key)):
        return False
    if tsc_until(cert) - time.time() < min_s:
        return False
    try:
        import ssl
        ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER).load_cert_chain(cert, key)
        return True
    except Exception:
        return False


def tsc_status_json():
    """(name, cert domains or None) from «tailscale status --json»; ("", None) without Tailscale / not running"""
    exe = shutil.which("tailscale")
    if not exe:
        return "", None
    rc, out, _e = _run([exe, "status", "--json"], timeout=10)
    try:
        j = json.loads(out or "{}")
    except ValueError:
        return "", None
    if rc != 0 or str(j.get("BackendState") or "") != "Running":
        return "", None
    name = str((j.get("Self") or {}).get("DNSName") or "").rstrip(".")[:120]
    doms = j.get("CertDomains")
    return name, [str(x).rstrip(".") for x in doms] if isinstance(doms, list) else []


_TSC_KEY_RE = r"-----BEGIN ([A-Z ]*)PRIVATE KEY-----.+?-----END \1PRIVATE KEY-----"


def tsc_split_pem(out):
    """stdout of «tailscale cert --cert-file - --key-file -» -> (cert PEM, key PEM) or ("", "")"""
    certs = re.findall(r"-----BEGIN CERTIFICATE-----.+?-----END CERTIFICATE-----", out or "", re.S)
    km = re.search(_TSC_KEY_RE, out or "", re.S)
    if not certs or not km:
        return "", ""
    return "\n".join(certs) + "\n", km.group(0) + "\n"


def _tsc_user():
    try:
        import getpass
        return getpass.getuser()
    except Exception:
        return "USER"


TSC_RIGHTS = "MoveEye has no rights for «tailscale cert» - once in a terminal: sudo tailscale set --operator="
TSC_HTTPS = "In Tailscale switch on «HTTPS Certificates» (admin console → DNS)"


def tsc_why(out):
    """the output of tailscale -> a short English reason (translated with tr)"""
    low = (out or "").lower()
    if any(x in low for x in ("password is required", "terminal is required", "not in the sudoers", "access denied", "permission denied", "operator")):
        return TSC_RIGHTS + _tsc_user()
    if "https" in low and ("enable" in low or "support" in low or "not configured" in low):
        return TSC_HTTPS
    if low == "timeout":
        return "Tailscale took too long - try again later"
    return "Tailscale could not give a certificate"


def _tsc_write(path, data):
    tmp = path + ".tmp"
    fd = os.open(tmp, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
    with os.fdopen(fd, "w") as f:
        f.write(data)
    os.chmod(tmp, 0o600)
    os.replace(tmp, path)


def tsc_fetch():
    """get the certificate from Tailscale -> (ok, English reason). Never asks for a password."""
    name, doms = tsc_status_json()
    TSC.update(name=name, domains=doms)
    if not name:
        return False, "Tailscale is not installed or not connected"
    if doms is not None and name not in doms:
        return False, TSC_HTTPS
    exe = shutil.which("tailscale")
    args = [exe, "cert", "--cert-file", "-", "--key-file", "-", name]
    root = hasattr(os, "geteuid") and os.geteuid() == 0
    last = ""
    for cmd in ([args] if root else [args, [shutil.which("sudo") or "sudo", "-n"] + args]):
        rc, out, err = _run(cmd, timeout=120)
        if rc == 0:
            cpem, kpem = tsc_split_pem(out)
            if cpem:
                cert, key = tsc_files()
                os.makedirs(DATA_DIR, exist_ok=True)
                tc, tk_ = cert + ".new", key + ".new"
                try:
                    _tsc_write(tc, cpem)
                    _tsc_write(tk_, kpem)
                    if not tsc_valid(tc, tk_, 0):
                        return False, "Tailscale could not give a certificate"
                    os.replace(tk_, key)
                    os.replace(tc, cert)
                finally:
                    for p in (tc, tk_):
                        try:
                            os.remove(p)
                        except OSError:
                            pass
                return True, ""
            last = "no certificate in the output"
        else:
            last = "timeout" if rc == 124 else (err or "")[-300:]
    return False, tsc_why(last)


def tsc_apply(cert, key):
    """put the pair into the running https servers (new connections get it; open ones keep theirs)"""
    n = 0
    for which, w in list(WEBSRV.items()):
        srv = w.get("srv")
        if srv is None or getattr(srv, "ssl_context", None) is None:
            continue
        try:
            from werkzeug.serving import load_ssl_context
            sc = load_ssl_context(cert, key)
            try:                                       # accept() wraps the next connections with socket.context; the setter
                srv.socket.context = sc                # also sets _sslobj.context, which a listening socket does not have
            except AttributeError:
                pass
            if getattr(srv.socket, "context", None) is not sc:
                srv.socket._context = sc
            if getattr(srv.socket, "context", None) is not sc:
                raise RuntimeError("context not switched - takes effect at the next start")
            srv.ssl_context = sc
            w["ctx"] = (cert, key)                     # the web watchdog (145) starts it again with this pair
            n += 1
        except Exception as e:
            log_event("web", f"Certificate could not be switched ({which}): {e}"[:200])
    return n


def tsc_using():
    """True when the running https page uses the Tailscale certificate"""
    cert, _k = tsc_files()
    return any(isinstance(w.get("ctx"), tuple) and w["ctx"][0] == cert for w in list(WEBSRV.values()))


def tsc_check(force=False):
    """one step: renew when needed, switch the servers -> (ok, English reason)"""
    if not tsc_on() or WEB_OPTS.get("cert"):
        return False, ""
    with TSC["lock"]:
        if TSC["busy"]:
            return False, "busy"
        TSC["busy"] = True
    try:
        cert, key = tsc_files()
        name = TSC["name"] or tsc_status_json()[0]
        need = force or not tsc_valid(cert, key, TSC_RENEW_DAYS * 86400.0) or bool(name and name not in tsc_name_of(cert))
        ok, why = True, ""
        if need:
            ok, why = tsc_fetch()
            log_event("web", "Tailscale certificate " + ("fetched for https://" + TSC["name"] if ok else "not fetched: " + why))
        if tsc_valid(cert, key) and (not TSC["name"] or TSC["name"] in tsc_name_of(cert)):
            if not tsc_using() and tsc_apply(cert, key):
                log_event("web", "Secure page now uses the Tailscale certificate (no browser warning on https://" + (TSC["name"] or "?") + ")")
        elif tsc_using():                                # expiring / other name and no new one: back to the self-signed
            sc = _ensure_cert_tsc()
            if sc and sc[0]:
                tsc_apply(*sc)
                log_event("web", "Tailscale certificate no longer usable - back to the self-signed certificate")
        TSC.update(err="" if ok else why, t=time.time())
        return ok, why
    except Exception as e:
        TSC.update(err="Tailscale could not give a certificate", t=time.time())
        log_event("web", f"Tailscale certificate: {e.__class__.__name__}")
        return False, "Tailscale could not give a certificate"
    finally:
        TSC["busy"] = False


def _tsc_worker():
    time.sleep(TSC_FIRST_S)
    while True:
        try:
            if tsc_on() and shutil.which("tailscale") and (WEB_OPTS.get("https") or CFG.get("https_extra", True)):
                tsc_check()
        except Exception as _qe:
            log_quiet("net.cert_loop", _qe, net_ok=True)
        time.sleep(TSC_TICK_S)


# ---- the small hook in the web server start (420 ensure_cert) --------------------------------------------------------------------
_ensure_cert_tsc = ensure_cert


# wraps: ensure_cert
def ensure_cert():                                       # + 639zzzzzzzt_tailscale_zert: the Tailscale certificate when it is good
    if not (WEB_OPTS["cert"] and WEB_OPTS["key"]):
        try:
            if tsc_on():
                cert, key = tsc_files()
                if tsc_valid(cert, key):
                    return cert, key
        except Exception as _qe:
            log_quiet("web.cert_tailscale", _qe)
    return _ensure_cert_tsc()


# ---- state for the page and the window ------------------------------------------------------------------------------------------
def tsc_state(lang=None):
    L = norm_lang(lang) if lang else cur_lang()
    cert, key = tsc_files()
    has = tsc_valid(cert, key, 0)
    until = tsc_until(cert) if has else 0
    name = TSC["name"] or (tsc_name_of(cert) or [""])[0]
    port = STATE.get("https_port") or (CFG.get("web_port") if WEB_OPTS.get("https") else None)
    using = tsc_using()
    url = f"https://{name}:{port}/" if name and port and using else ""
    if using:
        text = tr("Tailscale certificate (no browser warning)", L) + " · " + tr("valid until", L) + " " + time.strftime("%Y-%m-%d", time.localtime(until))
    else:
        text = tr("self-signed certificate (the browser warns)", L)
    return {"ok": True, "using": using, "has": has, "name": name, "port": port, "url": url, "until": int(until), "busy": bool(TSC["busy"]),
            "on": tsc_on(), "installed": bool(shutil.which("tailscale")), "text": text, "hint": "" if using else tr(TSC_HTTPS, L),
            "err": tr(TSC["err"], L) if TSC["err"] and not using else "",
            "t": {"title": tr("Certificate", L), "btn": tr("🔄 Get certificate now", L), "addr": tr("Address without warning", L),
                  "busy": tr("getting the certificate …", L), "copy": tr("Copy", L), "missing": tr("Tailscale is not installed or not connected", L)}}


# ---- rights and the address -------------------------------------------------------------------------------------------------------
# ROLE_HOOKS (P8e): früher Hülle um role_allows - ROLE_NEXT = nicht meine Adresse, der nächste Eintrag / Teil 040 entscheidet
def _ra_639zzzzzzzt_tailscale_zert(role, path, method, d, perms=None):          # + 639zzzzzzzt_tailscale_zert: only the administrator
    if role != "admin" and path in TSC_PATHS:
        return False
    return ROLE_NEXT


ROLE_HOOKS.append(_ra_639zzzzzzzt_tailscale_zert)


def _639zzzzzzzt_tailscale_zert_routes(app, reply, body):     # + 639zzzzzzzt_tailscale_zert: /api/ts_cert
    from flask import request, g

    @app.route("/api/ts_cert", methods=["GET", "POST"])
    def api_ts_cert():
        d = body() if request.method == "POST" else {}
        L = norm_lang(request.args.get("lang") or d.get("lang") or CFG.get("lang"))
        if getattr(g, "role", "admin") != "admin" or getattr(g, "appkey", None) or CFG.get("lock_on"):
            return reply({"ok": False, "error": tr("Only for the administrator", L)}, 403)
        if request.method == "POST" and not TSC["busy"]:
            threading.Thread(target=tsc_check, args=(True,), daemon=True, name="ts-cert").start()
            time.sleep(0.2)
        return reply(tsc_state(L))

    if not TSC["auto"] and tsc_on() and not os.environ.get("MW_NO_TS_CERT"):
        TSC["auto"] = True
        threading.Thread(target=_tsc_worker, daemon=True, name="ts-cert-auto").start()


ROUTE_HOOKS.append(_639zzzzzzzt_tailscale_zert_routes)    # Phase 2 (P8a): the web routes of this part, in part order (550)


# ---- texts ------------------------------------------------------------------------------------------------------------------------
_HX_TSC = {
    "Certificate": ("Zertifikat", "Certificat", "Certificato", "Certificat"),
    "Tailscale certificate (no browser warning)": ("Tailscale-Zertifikat (keine Warnung im Browser)", "Certificat Tailscale (pas d’avertissement du navigateur)",
                                                   "Certificato Tailscale (nessun avviso del browser)", "Certificat Tailscale (nagin avertiment dal navigatur)"),
    "valid until": ("gültig bis", "valable jusqu’au", "valido fino al", "valaivel fin ils"),
    "self-signed certificate (the browser warns)": ("selbst ausgestelltes Zertifikat (der Browser warnt)", "certificat auto-signé (le navigateur avertit)",
                                                    "certificato autofirmato (il browser avvisa)", "certificat suttascrit sez (il navigatur avertescha)"),
    TSC_HTTPS: ("In Tailscale «HTTPS Certificates» einschalten (Verwaltung → DNS)", "Dans Tailscale, activer «HTTPS Certificates» (console d’admin → DNS)",
                "In Tailscale attivare «HTTPS Certificates» (console di amministrazione → DNS)", "En Tailscale activar «HTTPS Certificates» (administraziun → DNS)"),
    "🔄 Get certificate now": ("🔄 Zertifikat jetzt holen", "🔄 Obtenir le certificat maintenant", "🔄 Ottieni il certificato ora", "🔄 Prender il certificat ussa"),
    "Address without warning": ("Adresse ohne Warnung", "Adresse sans avertissement", "Indirizzo senza avviso", "Adressa senza avertiment"),
    "getting the certificate …": ("Zertifikat wird geholt …", "obtention du certificat …", "ottengo il certificato …", "il certificat vegn prendì …"),
    "Tailscale is not installed or not connected": ("Tailscale ist nicht installiert oder nicht verbunden", "Tailscale n’est pas installé ou pas connecté",
                                                    "Tailscale non è installato o non è connesso", "Tailscale n’è betg installà u betg collià"),
    "Tailscale took too long - try again later": ("Tailscale hat zu lange gebraucht – später nochmals versuchen", "Tailscale a mis trop de temps – réessaie plus tard",
                                                  "Tailscale ci ha messo troppo – riprova più tardi", "Tailscale ha duvrà memia ditg – emprova pli tard"),
    "Tailscale could not give a certificate": ("Tailscale konnte kein Zertifikat geben", "Tailscale n’a pas pu fournir de certificat",
                                               "Tailscale non ha potuto fornire un certificato", "Tailscale n’ha betg pudì dar in certificat"),
}
_HX_TSC_RIGHTS = ("MoveEye hat keine Rechte für «tailscale cert» – einmal im Terminal: sudo tailscale set --operator=",
                  "MoveEye n’a pas les droits pour «tailscale cert» – une fois dans un terminal : sudo tailscale set --operator=",
                  "MoveEye non ha i permessi per «tailscale cert» – una volta in un terminale: sudo tailscale set --operator=",
                  "MoveEye n’ha nagins dretgs per «tailscale cert» – ina giada en in terminal: sudo tailscale set --operator=")
_HX_TSC[TSC_RIGHTS + _tsc_user()] = tuple(x + _tsc_user() for x in _HX_TSC_RIGHTS)
hx_register(_HX_TSC)


# ---- the web page: a box in «Web stream» (530) --------------------------------------------------------------------------------------
TSC_JS = r"""
<script>
// 639zzzzzzzt_tailscale_zert: certificate box in Network & access › Web stream (only for the administrator; texts from the server)
(function () {
  const E = (tag, cls, text) => { const x = document.createElement(tag); if (cls) x.className = cls; if (text != null) x.textContent = text; return x; };
  const L = () => (typeof LANG !== "undefined" ? LANG : "en");
  window.tscPanel = function (d) {
    if (d.querySelector("#tscbox")) return;
    const box = E("div", "sl"); box.id = "tscbox"; box.style.marginTop = "8px"; box.hidden = true;
    const head = E("b", ""), st = E("div", "mut"), ad = E("div", ""), hint = E("div", "mut"), err = E("div", "err"), btn = E("button", "sec");
    btn.type = "button"; btn.style.marginTop = "6px"; st.style.fontSize = "12px"; hint.style.fontSize = "12px"; ad.style.margin = "4px 0"; ad.style.wordBreak = "break-all";
    box.append(head, st, ad, hint, err, btn); d.appendChild(box);
    let tm = null;
    const show = j => {
      if (!j || j.ok === false) { box.hidden = true; return; }
      box.hidden = !j.on; const tt = j.t || {};
      head.textContent = "🔒 " + (tt.title || "Certificate");
      st.textContent = j.busy ? "⏳ " + tt.busy : (j.installed ? j.text : tt.missing);
      ad.textContent = "";
      if (j.url) {
        const b = E("b", "", (tt.addr || "") + ": "), a = E("a", "", j.url); a.href = j.url; a.style.userSelect = "all";
        const cp = E("button", "sec", "⧉"); cp.type = "button"; cp.style.padding = "2px 8px"; cp.title = tt.copy || "Copy";
        cp.onclick = () => { try { navigator.clipboard.writeText(j.url); if (typeof toast === "function") toast("⧉ " + tt.copy); } catch (e) {} };
        ad.append(b, a, " ", cp);
      }
      hint.textContent = j.hint && j.installed ? "👉 " + j.hint : ""; err.textContent = j.err ? "⚠ " + j.err : "";
      btn.textContent = tt.btn || "Get certificate"; btn.hidden = !j.installed; btn.disabled = !!j.busy;
      clearTimeout(tm); if (j.busy) tm = setTimeout(load, 2000);
    };
    const load = () => fetch("/api/ts_cert?lang=" + L(), {cache: "no-store"}).then(r => r.json()).then(show).catch(() => { box.hidden = true; });
    btn.onclick = () => fetch("/api/ts_cert", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({lang: L()})})
      .then(r => r.json()).then(show).catch(() => {});
    load();
  };
})();
</script>
"""
_TSC_SEC = 'if (sec.id === "Web stream") {'
if _TSC_SEC in WEB_PAGE and "window.tscPanel) tscPanel(d)" not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace(_TSC_SEC, 'if (sec.id === "Web stream" && window.tscPanel) tscPanel(d);   // 639zzzzzzzt_tailscale_zert\n    ' + _TSC_SEC, 1)
if "window.tscPanel = function" not in WEB_PAGE:
    WEB_PAGE = WEB_PAGE.replace("</body>", TSC_JS + "</body>", 1)


# ---- window (Tkinter): the same in «Web stream» --------------------------------------------------------------------------------------
_tsc_tk_build_section_base = App._build_section


def _tsc_tk_build_section(self, sec, sbody, settings_parent=None):
    _tsc_tk_build_section_base(self, sec, sbody, settings_parent)
    if sec != "Web stream" or CFG.get("lock_on") or not tsc_on():
        return
    try:
        ttk.Label(sbody, text="🔒 " + tr("Certificate"), style="Mut.TLabel").pack(anchor="w", pady=(10, 0))
        lab = ttk.Label(sbody, text="", wraplength=330, justify="left")
        lab.pack(anchor="w")
        addr = ttk.Entry(sbody)                          # read-only, to copy the address
        addr.pack(fill="x", pady=(4, 0))
        hint = ttk.Label(sbody, text="", style="Mut.TLabel", wraplength=330, justify="left")
        hint.pack(anchor="w", pady=(4, 0))
        btn = ttk.Button(sbody, text=tr("🔄 Get certificate now"),
                         command=lambda: threading.Thread(target=tsc_check, args=(True,), daemon=True, name="ts-cert").start())
        btn.pack(fill="x", pady=(4, 0))

        def paint():
            if not lab.winfo_exists():
                return
            s = tsc_state()
            lab.config(text=("⏳ " + s["t"]["busy"]) if s["busy"] else (s["text"] if s["installed"] else s["t"]["missing"]))
            addr.config(state="normal")
            addr.delete(0, "end")
            addr.insert(0, s["url"] or "–")
            addr.config(state="readonly")
            hint.config(text=("👉 " + s["hint"] if s["hint"] and s["installed"] else "") + (("\n⚠ " + s["err"]) if s["err"] else ""))
            btn.config(state="disabled" if s["busy"] or not s["installed"] else "normal")
            lab.after(2000 if s["busy"] else 15000, paint)
        paint()
    except Exception as e:
        log_event("sys", f"Window: Tailscale certificate: {e}"[:160])


# wraps: App._build_section (570)
App._build_section = _tsc_tk_build_section


# ---- the manual: one paragraph at the end of «System & network» ----------------------------------------------------------------------
HELP_TSC = {
    "de": '<p id="tsc-help"><b>🔒 Echtes Zertifikat über Tailscale (Einstellungen → Netz &amp; Zugang → Web-Stream; auch im Pi-Fenster):</b> Ist Tailscale verbunden und in der Tailscale-Verwaltung unter DNS «HTTPS Certificates» eingeschaltet, holt MoveEye selbst ein echtes Zertifikat für <code>NAME.….ts.net</code> und nimmt es für die sichere Seite. Dann warnt der Browser (auch Safari) nicht mehr – aber nur über die Adresse <code>https://NAME.….ts.net:PORT</code> (steht dort zum Kopieren), nicht über die IP-Adresse. MoveEye erneuert es selbst vor dem Ablauf. Fehlt Tailscale oder HTTPS, bleibt das selbst ausgestellte Zertifikat. Braucht MoveEye Rechte, steht dort der Befehl (einmal im Terminal: <code>sudo tailscale set --operator=BENUTZER</code>).</p>',
    "en": '<p id="tsc-help"><b>🔒 Real certificate over Tailscale (Settings → Network &amp; access → Web stream; also in the Pi window):</b> when Tailscale is connected and «HTTPS Certificates» is switched on under DNS in the Tailscale admin console, MoveEye gets a real certificate for <code>NAME.….ts.net</code> by itself and uses it for the secure page. The browser (also Safari) then no longer warns – but only via the address <code>https://NAME.….ts.net:PORT</code> (shown there to copy), not via the IP address. MoveEye renews it by itself before it expires. Without Tailscale or HTTPS the self-signed certificate stays. If MoveEye needs rights, the command is shown there (once in a terminal: <code>sudo tailscale set --operator=USER</code>).</p>',
    "fr": '<p id="tsc-help"><b>🔒 Vrai certificat via Tailscale (Réglages → Réseau &amp; accès → Flux web ; aussi dans la fenêtre du Pi) :</b> si Tailscale est connecté et que «HTTPS Certificates» est activé sous DNS dans la console Tailscale, MoveEye obtient lui-même un vrai certificat pour <code>NOM.….ts.net</code> et l’utilise pour la page sécurisée. Le navigateur (aussi Safari) n’avertit plus – mais seulement via l’adresse <code>https://NOM.….ts.net:PORT</code> (affichée pour la copier), pas via l’adresse IP. MoveEye le renouvelle lui-même avant l’échéance. Sans Tailscale ou HTTPS, le certificat auto-signé reste. S’il manque des droits, la commande est affichée (une fois dans un terminal : <code>sudo tailscale set --operator=UTILISATEUR</code>).</p>',
    "it": '<p id="tsc-help"><b>🔒 Certificato vero tramite Tailscale (Impostazioni → Rete &amp; accesso → Stream web; anche nella finestra del Pi):</b> se Tailscale è connesso e «HTTPS Certificates» è attivato sotto DNS nella console di Tailscale, MoveEye ottiene da solo un vero certificato per <code>NOME.….ts.net</code> e lo usa per la pagina sicura. Il browser (anche Safari) non avvisa più – ma solo tramite l’indirizzo <code>https://NOME.….ts.net:PORTA</code> (mostrato lì da copiare), non tramite l’indirizzo IP. MoveEye lo rinnova da solo prima della scadenza. Senza Tailscale o HTTPS resta il certificato autofirmato. Se mancano i permessi, lì appare il comando (una volta in un terminale: <code>sudo tailscale set --operator=UTENTE</code>).</p>',
    "rm": '<p id="tsc-help"><b>🔒 Certificat vair via Tailscale (Parameters → Rait &amp; access → Stream web; er en la fanestra dal Pi):</b> sche Tailscale è collià e «HTTPS Certificates» è activà sut DNS en l’administraziun da Tailscale, prenda MoveEye sez in certificat vair per <code>NUM.….ts.net</code> e al dovra per la pagina segira. Il navigatur (er Safari) n’avertescha lura betg pli – ma mo via l’adressa <code>https://NUM.….ts.net:PORT</code> (mussada là per copiar), betg via l’adressa IP. MoveEye al renovescha sez avant ch’el scada. Senza Tailscale u HTTPS resta il certificat suttascrit sez. Sch’i mancan dretgs, vegn il cumond mussà (ina giada en in terminal: <code>sudo tailscale set --operator=UTILISADER</code>).</p>',
}


def _help_tsc(doc, lang):
    i = doc.find('<section id="system"')
    if i < 0 or 'id="tsc-help"' in doc:
        return doc
    j = doc.find("</section>", i)
    return doc[:j] + HELP_TSC[lang] + doc[j:] if j >= 0 else doc


_hp_en_tsc = HELP_PAGE.find('<div lang="en">')
if _hp_en_tsc > 0:
    HELP_PAGE = _help_tsc(HELP_PAGE[:_hp_en_tsc], "de") + _help_tsc(HELP_PAGE[_hp_en_tsc:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_tsc(HELP_X[_L], _L)


# ---- self-test ------------------------------------------------------------------------------------------------------------------------
def tsc_selftest():
    for k, v in _HX_TSC.items():
        assert len(v) == 4 and all(v) and "ß" not in "".join(v), k
        assert DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")), k
    for r in ("view", "family", "kid", "custom"):
        assert not role_allows(r, "/api/ts_cert", "POST", {}), "only the administrator"
    assert "/api/ts_cert" in APPKEY_DENY_PATHS and "/api/ts_cert" in LOCK_DENY_PATHS
    assert "window.tscPanel) tscPanel(d)" in WEB_PAGE and "window.tscPanel = function" in WEB_PAGE, "page hooks"
    assert HELP_PAGE.count('id="tsc-help"') == 2, "manual"
    fake = ("-----BEGIN CERTIFICATE-----\nAAA\n-----END CERTIFICATE-----\n-----BEGIN CERTIFICATE-----\nBBB\n-----END CERTIFICATE-----\n"
            "-----BEGIN EC PRIVATE KEY-----\nCCC\n-----END EC PRIVATE KEY-----\n")
    c, k = tsc_split_pem(fake)
    assert c.count("BEGIN CERTIFICATE") == 2 and "PRIVATE" not in c and k.startswith("-----BEGIN EC PRIVATE KEY") and "CERTIFICATE" not in k
    assert tsc_split_pem("error") == ("", "")
    assert tsc_why("sudo: a password is required").startswith(TSC_RIGHTS) and tsc_why("Access denied: cert access denied").startswith(TSC_RIGHTS)
    assert tsc_why("your Tailscale account does not support getting TLS certs; HTTPS must be enabled") == TSC_HTTPS
    assert tsc_why("timeout").startswith("Tailscale took too long")
    assert tr(tsc_why("access denied"), "de").startswith("MoveEye hat keine Rechte"), "rights text translated"
    assert not tsc_valid("/nonexistent/c.pem", "/nonexistent/k.pem")
    return "only the administrator, PEM split, reasons, page hooks, manual, texts in 5 languages"


SELFTEST_EXTRA.append(("Real https certificate over Tailscale (639zzzzzzzt_tailscale_zert)", tsc_selftest))
