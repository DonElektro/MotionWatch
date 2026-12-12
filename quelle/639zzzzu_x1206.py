#@ MoveEye – Teil 639zzzzu: Geekworm X1206 (Besitzer 16.11.2026) – Einstellung «Lade-LED: GPIO» (neue Geräte GPIO 13, Taste «Schutz» GPIO 12; ältere Einstellungen behalten 6 / 16), Texte in 5 Sprachen, Selbsttest. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, programm
#@ Einstieg: _um_639zzzzu() (CFG_MIGRATIONS), _tcp_639zzzzu() (TEXT_CHOICE_HOOKS), _tcf_639zzzzu() (TEXT_CHOICE_FILTERS), x12_pins_migrate(), x12_pins_fix(), upsUi (Web)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/textpaare_gleich_test.py, werkzeuge/x1206_test.py, x1206_selftest
#@ Entscheide: Akku Geekworm X1206 V2.0, UPS HAT (E) bleibt unterstützt; GPIO 6 / 16 gehören der Platine; neue Geräte Lade-LED GPIO 13,
#@    Taste «Schutz» GPIO 12 (Besitzer 16.11.2026); mit X1206 nie 6 / 16: Umzug auf 13 / 12, Zellen-Text je Modell, bis 6000 mAh,
#@    0x42-Feld nur beim UPS HAT (A/B/C) (Besitzer 12.12.2026)
# ----------------------------------------------------------------------------
# Entscheide Besitzer 16.11.2026 (Akku: Geekworm X1206 V2.0 statt Waveshare UPS HAT (E); das UPS HAT (E) bleibt unterstützt):
#   * Teil 100: dritter Weg «x12» (MAX17043 auf I2C 0x36, 1S4P), automatisch in der Reihenfolge 0x2D -> 0x36 -> 0x42. GPIO 6 (PLD:
#     Strom am Eingang) und GPIO 16 (Laden ein / aus) gehören der Platine: MoveEye liest sie nur (pinctrl) und schaltet sie nie -
#     Lade-LED (639zi), Tasten (163a) und Relais / GPIO-Lampen (080) bleiben dort aus und melden es einmal im Protokoll.
#   * Lade-LED und Taste «Schutz» sind Einstellungen: neue Geräte GPIO 13 (Pin 33) und 12 (Pin 32); eine Einstellungsdatei einer
#     älteren Version (ohne die Schlüssel) behält 6 / 16 (Geräte mit UPS HAT (E) sind so verdrahtet).
# Test: werkzeuge/x1206_test.py (erfundener I2C-Bus mit 0x2D / 0x36 / 0x42, Stromausfall, Schutz-Alarm, Abschalten, GPIO-Sperre).
# ----------------------------------------------------------------------------
# Was ohne die Zusatz-ZIP gelten muss, steht ausserhalb des Literals: die Übernahme älterer Einstellungen (6 / 16). Die Einstellung
# selbst (Auswahl, Hilfe, Texte) und der Selbsttest stehen im Literal X1206_PY (bauen.py legt es in die ZIP, zd_exec von 639zzzzk).
def x12_pins_migrate(cfg_in):
    """settings of an older version (no key): charge LED GPIO 6, button «Protection» GPIO 16 - as those devices are wired"""
    for k, v in (("charge_led_gpio", "6"), ("btn_gpio_protect", "16")):
        if isinstance(cfg_in, dict) and k not in cfg_in:
            CFG[k] = v


# 4.77.1 (Besitzer 12.12.2026, «GPIO 6/16 bei X1206 sperren»): with a Geekworm X1206 (chosen as model «x12» or found on I2C
# 0x36) the charge LED and the button «Protection» never stay on GPIO 6 / 16 - they move once to the factory pins 13 / 12 (if
# another button already has that pin: none), one line in the log. Without an X1206 nothing changes (UPS HAT (E) devices).
# Runs when the settings are loaded (CFG_MIGRATIONS) and when the board is found later (100 ups_x12). Outside the literal:
# it must work without the ZIP.
X12_PIN_MOVE = (("charge_led_gpio", "13", "charge LED"), ("btn_gpio_protect", "12", "button «Protection»"))
X12_PIN_KEYS = ("charge_led_gpio", "btn_gpio_protect", "btn_gpio_ack", "cled_tap_gpio")


def x12_pins_fix(reason=None):
    """GPIO 6 / 16 of an X1206 -> charge LED 13, button «Protection» 12; returns what moved ([] = nothing)"""
    pins = ups_x12_pins()
    if not pins:
        return []
    reason = reason or ("model «x12» chosen" if CFG.get("ups_model") == "x12" else "found on I2C 0x36")
    did = []
    for k, new, what in X12_PIN_MOVE:
        v = str(CFG.get(k) or "")
        if not (v.isdigit() and int(v) in pins):
            continue
        others = {str(CFG.get(o) or "") for o in X12_PIN_KEYS if o != k}
        tgt = new if new not in others else ""
        CFG[k] = tgt
        did.append(f"{what} GPIO {v} -> " + (f"GPIO {tgt}" if tgt else "none"))
    if did:
        UPS_X12["moved"] = did
        log_event("sys", f"Geekworm X1206 ({reason}): GPIO 6 / 16 belong to the board - " + "; ".join(did))
        try:
            save_settings()
        except Exception:
            pass
    return did


# CFG_MIGRATIONS (P8c): früher Hülle um _settings_migrations
def _um_639zzzzu(cfg_in):                         # + 639zzzzu: older settings keep GPIO 6 / 16 - but never with an X1206 (4.77.1)
    x12_pins_migrate(cfg_in)
    try:
        x12_pins_fix()
    except Exception as e:
        log_event("sys", f"Settings migration (639zzzzu): {e}"[:150])


CFG_MIGRATIONS.append(_um_639zzzzu)


# 4.77.1: texts of the battery settings (cell per model) and of «the chosen board does not answer» (100 UPS_WHY_TEXT)
_HX_UPS_ERR = {
    "does not answer on I2C": ("antwortet nicht auf I2C", "ne répond pas sur I2C", "non risponde su I2C", "na respunda betg sin I2C"),
    UPS_WHY_TEXT["no_bus"]: (
        "I2C ist ausgeschaltet (kein /dev/i2c-1): in «sudo raspi-config» → Interface Options → I2C einschalten, dann den Pi neu starten.",
        "I2C est désactivé (pas de /dev/i2c-1) : l’activer dans «sudo raspi-config» → Interface Options → I2C, puis redémarrer le Pi.",
        "I2C è disattivato (manca /dev/i2c-1): attivarlo in «sudo raspi-config» → Interface Options → I2C, poi riavviare il Pi.",
        "I2C è deactivà (nagin /dev/i2c-1): l’activar en «sudo raspi-config» → Interface Options → I2C, lura reaviar il Pi."),
    UPS_WHY_TEXT["perm"]: (
        "Kein Recht auf /dev/i2c-1: der Benutzer von MoveEye muss in der Gruppe «i2c» sein (sudo adduser $USER i2c), dann den Pi neu starten.",
        "Pas de droit sur /dev/i2c-1 : l’utilisateur de MoveEye doit être dans le groupe «i2c» (sudo adduser $USER i2c), puis redémarrer le Pi.",
        "Nessun permesso su /dev/i2c-1: l’utente di MoveEye deve essere nel gruppo «i2c» (sudo adduser $USER i2c), poi riavviare il Pi.",
        "Nagin dretg sin /dev/i2c-1: l’utilisader da MoveEye sto esser en la gruppa «i2c» (sudo adduser $USER i2c), lura reaviar il Pi."),
    UPS_WHY_TEXT["busy"]: (
        "Ein anderer Treiber belegt diese Adresse (eine Zeile «dtoverlay=…» in /boot/firmware/config.txt?) – entfernen, dann den Pi neu starten.",
        "Un autre pilote occupe cette adresse (une ligne «dtoverlay=…» dans /boot/firmware/config.txt ?) – la retirer, puis redémarrer le Pi.",
        "Un altro driver occupa questo indirizzo (una riga «dtoverlay=…» in /boot/firmware/config.txt?) – toglierla, poi riavviare il Pi.",
        "In auter driver occupa questa adressa (ina lingia «dtoverlay=…» en /boot/firmware/config.txt?) – la allontanar, lura reaviar il Pi."),
    UPS_WHY_TEXT["noans"]: (
        "I2C eingeschaltet? Platine richtig aufgesteckt (Pogo-Pins)? Pi neu starten.",
        "I2C activé ? Carte bien en place (broches pogo) ? Redémarrer le Pi.",
        "I2C attivato? Scheda inserita bene (pin pogo)? Riavviare il Pi.",
        "I2C activà? Platina plazzada endretg (pins pogo)? Reaviar il Pi."),
    UPS_WHY_TEXT["implausible"]: (
        "An dieser Adresse antwortet ein anderer Chip – das gewählte Modell prüfen.",
        "Une autre puce répond à cette adresse – vérifier le modèle choisi.",
        "A questo indirizzo risponde un altro chip – controllare il modello scelto.",
        "Sin questa adressa respunda in auter chip – controllar il model tschernì."),
    "🔎 Check I2C": ("🔎 I2C prüfen", "🔎 Vérifier I2C", "🔎 Verificare I2C", "🔎 Controllar I2C"),
    "Checking …": ("Prüfe …", "Vérification …", "Verifica …", "Controll …"),
    "No I2C bus found (/dev/i2c-*): I2C is switched off.": ("Kein I2C-Bus gefunden (/dev/i2c-*): I2C ist ausgeschaltet.",
        "Aucun bus I2C trouvé (/dev/i2c-*) : I2C est désactivé.", "Nessun bus I2C trovato (/dev/i2c-*): I2C è disattivato.",
        "Nagin bus I2C chattà (/dev/i2c-*): I2C è deactivà."),
    "cannot be opened": ("lässt sich nicht öffnen", "ne peut pas être ouvert", "non si può aprire", "na po betg vegnir avert"),
    "nothing answers": ("nichts antwortet", "rien ne répond", "non risponde nulla", "nagut na respunda"),
    "no answer": ("keine Antwort", "pas de réponse", "nessuna risposta", "nagina resposta"),
    "power at the input": ("Strom am Eingang", "courant à l’entrée", "corrente all’ingresso", "current a l’entrada"),
    "The battery chip answers on bus 1 (0x36) – MoveEye reads it within 10 s.": (
        "Der Akku-Chip antwortet auf Bus 1 (0x36) – MoveEye liest ihn innert 10 s.",
        "La puce de batterie répond sur le bus 1 (0x36) – MoveEye la lit dans les 10 s.",
        "Il chip della batteria risponde sul bus 1 (0x36) – MoveEye lo legge entro 10 s.",
        "Il chip da l’accu respunda sin il bus 1 (0x36) – MoveEye al legia entaifer 10 s."),
    "The battery chip answers, but not on bus 1 where MoveEye reads it – please report this line.": (
        "Der Akku-Chip antwortet, aber nicht auf Bus 1, wo MoveEye liest – bitte diese Zeile melden.",
        "La puce de batterie répond, mais pas sur le bus 1 où MoveEye lit – merci de signaler cette ligne.",
        "Il chip della batteria risponde, ma non sul bus 1 dove legge MoveEye – per favore segnalare questa riga.",
        "Il chip da l’accu respunda, ma betg sin il bus 1, nua che MoveEye legia – p.pl. annunziar questa lingia."),
    ("Nothing at 0x36: the battery board does not reach the I2C bus. Check the pogo pins at GPIO 2 / 3 (SDA / SCL): "
     "press the board firmly onto the Pi, clean the pads, cells in and charged."): (
        "Nichts auf 0x36: die Akku-Platine erreicht den I2C-Bus nicht. Pogo-Pins an GPIO 2 / 3 (SDA / SCL) prüfen: Platine fest an den "
        "Pi drücken, Kontaktflächen reinigen, Zellen eingesetzt und geladen.",
        "Rien sur 0x36 : la carte batterie n’atteint pas le bus I2C. Vérifier les broches pogo sur GPIO 2 / 3 (SDA / SCL) : presser la "
        "carte contre le Pi, nettoyer les pastilles, cellules en place et chargées.",
        "Niente su 0x36: la scheda batteria non raggiunge il bus I2C. Controllare i pin pogo su GPIO 2 / 3 (SDA / SCL): premere bene la "
        "scheda contro il Pi, pulire i contatti, celle inserite e cariche.",
        "Nagut sin 0x36: la platina da l’accu na cuntanscha betg il bus I2C. Controllar ils pins pogo vi da GPIO 2 / 3 (SDA / SCL): "
        "smatgar la platina ferm vers il Pi, nettegiar las surfatschas da contact, cellas messas en e chargiadas."),
    "belongs to the Geekworm X1206 – choose another GPIO": (
        "gehört dem Geekworm X1206 – anderen GPIO wählen", "appartient au Geekworm X1206 – choisir un autre GPIO",
        "appartiene al Geekworm X1206 – scegliere un altro GPIO", "appartegna al Geekworm X1206 – tscherner in auter GPIO"),
}
hx_register(_HX_UPS_ERR)


X1206_PY = r'''_CLG_LABEL = "Charge LED: GPIO"
TEXTS.append(("Battery", "charge_led_gpio", _CLG_LABEL, "enum", "cl_gpio"))
TEXT_SPECS["charge_led_gpio"] = ("enum", "cl_gpio")
SET_HELP["charge_led_gpio"] = ("Where the green charge LED is wired. New devices: GPIO 13 (pin 33). Older devices keep GPIO 6 (pin 31). "
                               "With a Geekworm X1206 never GPIO 6 or 16: they belong to the board, the LED then stays off.", "GPIO 13.")


# TEXT_CHOICE_HOOKS (P8d): früher Hülle um text_choice_pairs - None = nicht meine Einstellung
def _tcp_639zzzzu(key):                                   # + 639zzzzu: free GPIOs for the charge LED (never 6 / 16 with an X1206)
    if (TEXT_SPECS.get(key) or (None, None))[1] != "cl_gpio":
        return None
    cur = str(CFG.get(key) or "")
    try:
        used = set(_sens_used_gpios_cl_base(None)) | ups_x12_pins()
    except Exception:
        used = set()
    gs = [g for g in FREE_GPIOS if g not in used] + ([int(cur)] if cur.isdigit() else [])
    return [("", "– " + tr("none") + " –")] + [(str(g), f"GPIO {g}") for g in sorted(set(gs))]


TEXT_CHOICE_HOOKS.append(_tcp_639zzzzu)


# TEXT_CHOICE_FILTERS (P8d): 4.77.1 - with an X1206 a GPIO 6 / 16 that is still set (until the move of x12_pins_fix) is
# offered only as the current value, with the note «belongs to the Geekworm X1206 – choose another GPIO»
def _tcf_639zzzzu(key, pairs):
    if key not in X12_PIN_KEYS:
        return pairs
    try:
        pins = ups_x12_pins()
    except Exception:
        pins = set()
    if not pins:
        return pairs
    note = tr("belongs to the Geekworm X1206 – choose another GPIO")
    return [(v, (f"GPIO {v} – ⚠ {note}" if str(v).isdigit() and int(v) in pins else l)) for v, l in pairs]


TEXT_CHOICE_FILTERS.append(_tcf_639zzzzu)


# ---- 4.77.1: I2C diagnosis for the battery card («🔎 Check I2C», Besitzer 12.12.2026 20:08: I2C on, still «Aus»): which buses
# and addresses answer (like «i2cdetect -r»: one read byte, nothing written), what reading 0x36 gives (error text), GPIO 6 / 16,
# the settings - so it can be seen on the phone. Only the administrator (POST /api/ups_diag, not in VIEW_POST / PERM_POST).
def ups_i2c_scan(bus):
    """[addresses that answer] (UU = a driver holds it) or an error text"""
    import fcntl
    try:
        fd = os.open(f"/dev/i2c-{bus}", os.O_RDWR)
    except OSError as e:
        return str(e)[:100]
    out = []
    try:
        for a in range(0x08, 0x78):
            try:
                fcntl.ioctl(fd, I2C_SLAVE, a)
            except OSError as e:
                if getattr(e, "errno", None) == 16:
                    out.append(f"0x{a:02X} (UU)")
                continue
            try:
                os.read(fd, 1)
                out.append(f"0x{a:02X}")
            except OSError:
                pass
    finally:
        os.close(fd)
    return out


def ups_i2c_diag(lang=None):
    """lines for the battery card"""
    L = []
    buses = sorted(int(m.group(1)) for m in (re.match(r"/dev/i2c-(\d+)$", p) for p in glob.glob("/dev/i2c-*")) if m)
    if not buses:
        L.append("⚠ " + tr("No I2C bus found (/dev/i2c-*): I2C is switched off.", lang))
    found36 = []
    for b in buses[:8]:
        r = ups_i2c_scan(b)
        if isinstance(r, str):
            L.append(f"Bus {b}: " + tr("cannot be opened", lang) + f" ({r})")
            continue
        L.append(f"Bus {b}: " + (", ".join(r) if r else tr("nothing answers", lang)))
        if any(x.startswith("0x36") for x in r):
            found36.append(b)
    for b in (sorted(set([1] + found36)) if buses else []):
        x = ups_read_x12(0x36, b, gpio=False)
        L.append(f"0x36 Bus {b}: " + (f"{x['v']:.3f} V · {x['pct']} %" if x else
                                      tr("no answer", lang) + f" ({UPS_READ_ERR.get('x12') or '?'}: {UPS_READ_ERR.get('x12_txt') or '–'})"))
    try:
        g6, g16 = ups_x12_gpio(6), ups_x12_gpio(16)
        L.append(f"GPIO 6 ({tr('power at the input', lang)}): {'–' if g6 is None else g6} · GPIO 16 ({tr('charging', lang)}): {'–' if g16 is None else g16}")
    except Exception:
        pass
    bt = STATE.get("battery") or {}
    L.append(f"ups_on={bool(CFG.get('ups_on'))} · ups_model={CFG.get('ups_model')} · battery: src={bt.get('src') or '–'}, model={bt.get('model') or '–'}")
    if 1 in found36:
        L.append("✓ " + tr("The battery chip answers on bus 1 (0x36) – MoveEye reads it within 10 s.", lang))
    elif found36:
        L.append("⚠ " + tr("The battery chip answers, but not on bus 1 where MoveEye reads it – please report this line.", lang))
    elif buses:
        L.append("⚠ " + tr("Nothing at 0x36: the battery board does not reach the I2C bus. Check the pogo pins at GPIO 2 / 3 (SDA / SCL): "
                            "press the board firmly onto the Pi, clean the pads, cells in and charged.", lang))
    return L


def _639zzzzu_routes(app, reply, body):                     # + 639zzzzu: POST /api/ups_diag (550 calls ROUTE_HOOKS once)
    @app.route("/api/ups_diag", methods=["POST"])
    def api_ups_diag():
        d = body()
        try:
            return reply({"ok": True, "lines": ups_i2c_diag(norm_lang(d.get("lang")))})
        except Exception as e:
            return reply({"ok": False, "error": str(e)[:160]})


ROUTE_HOOKS.append(_639zzzzu_routes)


# ---- web: the cell of the chosen / found board in the label of «ups_mah», the field «ups_addr» only for the UPS HAT (A/B/C)
# (the same rules as ups_cell_kind / ups_addr_shown in 100; the window does it in 570). Called on every state refresh (530).
UPS_UI_JS = r"""
<script>
Object.assign(I18N.de, %s);
function upsUi(s) {
  if (s) window._upsS = s;
  const b = ((window._upsS || {}).battery) || {};
  const sel = document.querySelector('select[data-key="ups_model"]');
  const m = sel ? sel.value : "auto";
  const det = b.src === "ups" ? (b.model || "") : "";
  const mm = m === "auto" ? det : m;
  const cell = ({e: "21700", x12: "21700", ina: "18650"})[mm] || "";
  const lbl = t(cell ? "UPS battery: one " + cell + " cell (mAh)" : "UPS battery: one cell (mAh)");
  document.querySelectorAll('.sl[data-key="ups_mah"]').forEach(w => {
    const sp = w.querySelector(":scope > .row > span"); if (!sp) return;
    const tn = Array.from(sp.childNodes).find(n => n.nodeType === 3);
    if (tn && tn.nodeValue !== lbl) tn.nodeValue = lbl; });
  const show = m === "ina" || (m === "auto" && det !== "e" && det !== "x12");
  document.querySelectorAll('.sl[data-key="ups_addr"]').forEach(w => { if (w.hidden === show) w.hidden = !show; });
}
document.addEventListener("change", e => { const k = e.target && e.target.dataset && e.target.dataset.key; if (k === "ups_model") upsUi(); });
// «🔎 Check I2C» under the battery line (only where a battery board is switched on)
function upsDiagBtn() {
  const bl = document.getElementById("batt-line"); if (!bl || document.getElementById("ups-diag-btn")) return;
  const bt = document.createElement("button"); bt.id = "ups-diag-btn"; bt.className = "sec"; bt.textContent = t("🔎 Check I2C");
  bt.style.marginTop = "6px";
  const out = document.createElement("div"); out.id = "ups-diag-out"; out.className = "mut"; out.style.cssText = "white-space:pre-line;margin-top:4px";
  bt.onclick = async () => { bt.disabled = true; out.textContent = t("Checking …");
    const r = await post("/api/ups_diag", {lang: LANG}); bt.disabled = false;
    out.textContent = r && r.ok ? r.lines.join("\n") : "⚠ " + ((r && r.error) || "error"); };
  bl.after(bt, out);
}
setInterval(upsDiagBtn, 2000);
</script>
</body>"""
WEB_PAGE = WEB_PAGE.replace("</body>", UPS_UI_JS % json.dumps({_k: DE.get(_k, _k) for _k in (
    "UPS battery: one cell (mAh)", "UPS battery: one 21700 cell (mAh)", "UPS battery: one 18650 cell (mAh)", "does not answer on I2C",
    "🔎 Check I2C", "Checking …")
    + tuple(UPS_WHY_TEXT.values())}, ensure_ascii=False), 1)


_HX_X1206 = {
    _CLG_LABEL: ("Lade-LED: GPIO", "LED de charge : GPIO", "LED di carica: GPIO", "LED da chargiar: GPIO"),
    SET_HELP["charge_led_gpio"][0]:
        ("Wo die grüne Lade-LED angeschlossen ist. Neue Geräte: GPIO 13 (Pin 33). Ältere Geräte behalten GPIO 6 (Pin 31). Mit einem "
         "Geekworm X1206 nie GPIO 6 oder 16: sie gehören der Platine, die LED bleibt dann aus.",
         "Où la LED de charge verte est branchée. Nouveaux appareils : GPIO 13 (broche 33). Les appareils plus anciens gardent le "
         "GPIO 6 (broche 31). Avec un Geekworm X1206, jamais le GPIO 6 ou 16 : ils appartiennent à la carte, la LED reste alors éteinte.",
         "Dove è collegato il LED di carica verde. Nuovi dispositivi: GPIO 13 (pin 33). I dispositivi più vecchi mantengono il GPIO 6 "
         "(pin 31). Con un Geekworm X1206 mai GPIO 6 o 16: appartengono alla scheda, il LED resta allora spento.",
         "Nua che la LED da chargiar verda è colliada. Apparats novs: GPIO 13 (pin 33). Apparats pli vegls tegnan GPIO 6 (pin 31). "
         "Cun in Geekworm X1206 mai GPIO 6 u 16: els appartegnan a la platina, la LED resta lura stizzada."),
    "GPIO 13.": ("GPIO 13.", "GPIO 13.", "GPIO 13.", "GPIO 13."),
}
hx_register(_HX_X1206)


def x1206_selftest():
    """the third battery board: model choice, detection order, GPIO 6 / 16 locked, older settings keep 6 / 16, texts"""
    keep = {k: CFG.get(k) for k in ("charge_led_gpio", "btn_gpio_protect", "ups_model", "btn_gpio_ack", "cled_tap_gpio")}
    keep_x = dict(UPS_X12)
    try:
        assert ("x12", "Geekworm X1206 – 4 × 21700, I2C 0x36") in text_choice_pairs("ups_model")
        assert DEFAULTS["charge_led_gpio"] == "13" and DEFAULTS["btn_gpio_protect"] == "12", "new devices: GPIO 13 / 12"
        UPS_X12.update(seen=False, probed=True)
        CFG["ups_model"] = "auto"
        assert ups_x12_pins() == set(), "without an X1206 GPIO 6 / 16 stay free (UPS HAT (E) devices)"
        UPS_X12["seen"] = True
        assert ups_x12_pins() == {6, 16}
        CFG["btn_gpio_protect"] = "16"; UPS_X12["warned"] = {("button «protect»", 16)}      # no log line from the self-test
        assert "protect" not in led_gpio_pins(), "no pull-up on GPIO 16 with an X1206"
        CFG["charge_led_gpio"] = "13"
        ch = dict(text_choice_pairs("charge_led_gpio"))
        assert "6" not in ch and "16" not in ch and ch.get("13") == "GPIO 13", ch
        x12_pins_migrate({"lang": "de"})
        assert CFG["charge_led_gpio"] == "6" and CFG["btn_gpio_protect"] == "16", "older settings keep GPIO 6 / 16"
        CFG.update(charge_led_gpio="13", btn_gpio_protect="12")
        x12_pins_migrate({"charge_led_gpio": "13", "btn_gpio_protect": "12"}); x12_pins_migrate(None)
        assert CFG["charge_led_gpio"] == "13" and CFG["btn_gpio_protect"] == "12"
        CFG.update(charge_led_gpio="6", btn_gpio_protect="16")       # 4.77.1: with the X1206 the note, then the move to 13 / 12
        assert "⚠" in dict(text_choice_pairs("charge_led_gpio")).get("6", ""), "GPIO 6 with an X1206: only with the note"
        UPS_X12["moved"] = None
        _sv = globals().get("save_settings"); globals()["save_settings"] = lambda: None
        try:
            _lg = globals()["log_event"]; globals()["log_event"] = lambda *a, **k: None
            try:
                assert len(x12_pins_fix("self-test")) == 2
            finally:
                globals()["log_event"] = _lg
        finally:
            globals()["save_settings"] = _sv
        assert CFG["charge_led_gpio"] == "13" and CFG["btn_gpio_protect"] == "12", "X1206: GPIO 6 / 16 -> 13 / 12"
        assert ups_cell_kind("x12") == "21700" and ups_cell_kind("ina") == "18650" and ups_cell_kind("auto", {}) == ""
        assert not ups_addr_shown({"ups_model": "x12"}) and ups_addr_shown({"ups_model": "ina"}), "address only for the UPS HAT (A/B/C)"
        assert "function upsUi" in WEB_PAGE and "function upsErrText" in WEB_PAGE
        for L_ in ("fr", "it", "rm"):
            assert tr(_CLG_LABEL, L_) != _CLG_LABEL and tr(SET_HELP["charge_led_gpio"][0], L_) != SET_HELP["charge_led_gpio"][0], L_
        assert "Geekworm X1206" in WEB_PAGE and "0x36" in HELP_PAGE
        return "model «x12», GPIO 6 / 16 locked only with an X1206 (moved to 13 / 12), new devices 13 / 12, older settings keep 6 / 16, texts in 5 languages"
    finally:
        CFG.update(keep)
        UPS_X12.clear(); UPS_X12.update(keep_x)


SELFTEST_EXTRA.append(("Geekworm X1206: model, GPIO 6 / 16 locked, charge LED / button GPIO (639zzzzu)", x1206_selftest))
'''
zd_exec(X1206_PY, '639zzzzu_x1206.py')
