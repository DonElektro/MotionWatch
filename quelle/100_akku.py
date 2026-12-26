#@ MoveEye – Teil 100: Akku / USV, Systemüberwachung. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: hardware, programm
#@ Einstieg: UPS / Akku-Erkennung (0x2D → 0x36 → 0x42), ups_x12_pins(), BatteryMonitor.x12_source() (Netz / Akku / unklar), battery_full(), batt_left_h() / batt_until() / batt_floor() (die eine Prognose, bis zur Abschaltgrenze), batt_measured() / batt_est() (gemessen oder erst geschätzt, eine Regel für alle Anzeigen), UPS_READ_ERR / ups_err_text() (Platine antwortet nicht), ups_cell_kind(), ups_addr_shown()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/akku_nacht_test.py, werkzeuge/x1206_test.py, werkzeuge/akku_reicht_test.py
#@ Entscheide: Akku Geekworm X1206 1S4P (Besitzer 16.11.2026); GPIO 6 / 16 gehören der Platine, MoveEye liest nur (21.11.2026); Akku-Einstellungen: Zellen-Text je Modell, Platine antwortet nicht = eigene Meldung (12.12.2026); X1206: Stromquelle nicht lesbar = «Netz oder Akku? Unklar», sinkt der Akku dabei, gilt «auf Akku» (Warnung, Sparen, Ausschalten; Besitzer 25.12.2026); erst geschätzt = «geschätzt» statt Uhrzeit / Stunden (Besitzer 26.12.2026 «Angleichen»)
# ----------------------------------------------------------------------------
# UPS HAT (Waveshare, 2 x 18650 in series = 2S, 6.0 ... 8.4 V): an INA219 on I2C (0x42) measures the battery voltage and
# the current (shunt 0.1 ohm). Only reads - nothing is written to the chip. Negative current = the battery delivers.
# ----------------------------------------------------------------------------
# «Battery almost empty» (log line, push; the charge LED blinks fast from here on, 639zi): UPS HAT on the battery / powerbank estimate
BATT_LOW_PCT_UPS, BATT_LOW_PCT_BANK = 20, 15
# readings of the battery since this program started (one every 10 s) and how many the consumption estimate is built from
# (BatteryMonitor: UPS uhist = one minute, powerbank hist = ten minutes). The night forecast (280 night_warn_reason) does not
# warn before that window is full - until then the estimate mostly shows the load of the start itself.
BATT_N = {"n": 0, "ups": 6, "bank": 60}


def batt_floor(b):
    """the charge (%) at which MoveEye switches itself off: with a battery board «ups_shutdown_pct», a powerbank runs down to 0"""
    return max(0, int(CFG.get("ups_shutdown_pct") or 0)) if (b or {}).get("src") == "ups" else 0


def batt_left_h(b, less=0.0):
    """The ONE forecast (Besitzer 25.12.2026) for the page «Battery lasts until», «Protection», the badge, the night and the push:
    hours until MoveEye switches itself off (batt_floor) or None. b["rate"] = measured % per hour (learned 639zzzzz, battery chip)
    goes before capacity / consumption; less = W saved (power saving, no patrol)."""
    b = b or {}
    if not b.get("on") or b.get("pct") is None:
        return None
    p, rate = max(0.0, float(b["pct"]) - batt_floor(b)), float(b.get("rate") or 0)
    cap, use, low = float(b.get("cap_wh") or 0), float(b.get("learned_w") or b.get("use_w") or 0), 0.8 if b.get("src") == "ups" else 0.5
    if rate <= 0 and (cap <= 0 or use <= 0):
        return None
    h = p / rate if rate > 0 else p / 100.0 * cap / max(low, use)
    return h * max(low, use) / max(low, use - less) if less and use > 0 else h


def batt_until(h, now=None):
    """the moment the battery is used up, rounded to 10 minutes (everywhere the same time)"""
    now = now or sim_now(); t = now + timedelta(hours=h, minutes=5)
    return max(now.replace(second=0, microsecond=0), t.replace(minute=t.minute // 10 * 10, second=0, microsecond=0))


def batt_measured(b):
    """is the consumption behind the forecast measured (learned, or a board that measures the current)? One rule for every display"""
    return bool(b.get("use_src") == "learned" or b.get("sim") or b.get("drill") or (b.get("src") != "estimate" and b.get("model") in ("e", "ina")))


def batt_est(b):
    """only estimated so far (or just started): every short display says «estimated» instead of a time or hours (Besitzer 26.12.2026)"""
    b = b or {}
    return not batt_measured(b) or night_hold(b) == "settling"


def batt_put(b):
    """STATE["battery"] of a board, with the time left -> hours (None at the mains)"""
    h = batt_left_h(b) if b.get("on_battery") else None
    b["hours"] = None if h is None else round(h, 1)
    b["est"] = b["hours"] is not None and batt_est(b)          # for the web pages
    STATE["battery"] = b
    return b["hours"]


_CELL_CURVE = [(3.00, 0), (3.30, 5), (3.50, 15), (3.60, 28), (3.70, 45), (3.80, 60), (3.90, 72), (4.00, 83), (4.10, 93), (4.20, 100)]


def cell_pct(v):
    if v <= _CELL_CURVE[0][0]:
        return 0
    for (v0, p0), (v1, p1) in zip(_CELL_CURVE, _CELL_CURVE[1:]):
        if v <= v1:
            return int(round(p0 + (p1 - p0) * (v - v0) / (v1 - v0)))
    return 100


# 4.78.3 (Akku-Einstellungen, Besitzer 12.12.2026): why the chosen board did not answer - the battery card says it instead of
# «enter the capacity of the powerbank» (before: every I2C error was silent and the powerbank estimate took over).
#   no_bus = no /dev/i2c-1 (I2C switched off) · perm = no right on /dev/i2c-1 · busy = a driver holds the address ·
#   noans = nobody answers at the address · implausible = another chip answers there
UPS_READ_ERR = {"e": "", "x12": "", "ina": "", "x12_txt": ""}
UPS_BOARD = {"e": ("UPS HAT (E)", "0x2D"), "x12": ("Geekworm X1206", "0x36"), "ina": ("UPS HAT (A/B/C)", None)}
UPS_WHY_TEXT = {
    "no_bus": "I2C is switched off (no /dev/i2c-1): switch it on in «sudo raspi-config» → Interface Options → I2C, then restart the Pi.",
    "perm": "No right to use /dev/i2c-1: the user of MoveEye must be in the group «i2c» (sudo adduser $USER i2c), then restart the Pi.",
    "busy": "Another driver holds this address (a line «dtoverlay=…» in /boot/firmware/config.txt?) – remove it, then restart the Pi.",
    "noans": "Board seated properly (spring contacts)? Cells the right way round, charge briefly? Restart the Pi.",
    "implausible": "Another chip answers at this address – check the chosen model.",
}


def ups_i2c_why(e, opening):
    """an I2C error -> no_bus / perm / busy / noans"""
    n = getattr(e, "errno", None)
    if n in (13, 1):
        return "perm"
    if opening and n in (2, 19, 6):
        return "no_bus"
    if n == 16:
        return "busy"
    return "noans"


def ups_i2c_scan(bus):
    """[addresses that answer] (UU = a driver holds it) or an error text - like «i2cdetect -r»: one byte read, nothing written
    (4.78.3: the battery card names them when the chosen board does not answer; the diagnosis of 639zzzzu)"""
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
                pass                                     # quiet: nothing at this address
    finally:
        os.close(fd)
    return out


def ups_err_text(err, lang=None):
    """{"board", "addr", "why"} -> «Geekworm X1206 does not answer on I2C 0x36 – I2C switched on? …» (translated)"""
    if not err:
        return ""
    f = err.get("found")
    return (f"{err.get('board')} {tr('does not answer on I2C', lang)} {err.get('addr')} – "
            + tr(UPS_WHY_TEXT.get(err.get("why")) or UPS_WHY_TEXT["noans"], lang)
            + ("" if f is None else " " + tr("Found on the bus:", lang) + " " + (f or tr("nothing", lang))))


def ups_cell_kind(model=None, batt=None):
    """the cell of the chosen / found board: «21700» (UPS HAT (E), Geekworm X1206), «18650» (UPS HAT A/B/C), «» = not known"""
    m = model or CFG.get("ups_model") or "auto"
    if m == "auto":
        b = batt if batt is not None else (STATE.get("battery") or {})
        m = b.get("model") if b.get("src") == "ups" else ""
    return {"e": "21700", "x12": "21700", "ina": "18650"}.get(m, "")


def ups_addr_shown(cfg=None, batt=None):
    """the field «UPS HAT (A/B/C): address» only where it is used: model «ina», or «auto» while neither the UPS HAT (E) nor
    the Geekworm X1206 was found (auto reads the INA219 address only after those two)"""
    c = cfg or CFG
    m = c.get("ups_model") or "auto"
    if m == "ina":
        return True
    if m != "auto":
        return False
    b = batt if batt is not None else (STATE.get("battery") or {})
    return not (b.get("src") == "ups" and b.get("model") in ("e", "x12")) and not UPS_X12.get("seen")


def ups_read(addr, bus=1):
    """(battery voltage V, current A) from the INA219, or None (no chip / no I2C)."""
    import fcntl
    try:
        fd = os.open(f"/dev/i2c-{bus}", os.O_RDWR)
    except OSError as e:
        UPS_READ_ERR["ina"] = ups_i2c_why(e, True)
        return None
    try:
        fcntl.ioctl(fd, I2C_SLAVE, addr)
        def reg(r):
            os.write(fd, bytes([r])); b = os.read(fd, 2)
            return (b[0] << 8) | b[1]
        bus_raw, sh = reg(0x02), reg(0x01)
        if sh & 0x8000:
            sh -= 0x10000
        volt = (bus_raw >> 3) * 0.004
        amps = sh * 0.00001 / 0.1
        if not (2.0 <= volt <= 9.5):                      # not a battery pack (or another chip at this address)
            UPS_READ_ERR["ina"] = "implausible"
            return None
        UPS_READ_ERR["ina"] = ""
        return volt, (-amps if CFG["ups_invert"] else amps)
    except OSError as e:
        UPS_READ_ERR["ina"] = ups_i2c_why(e, False)
        return None
    finally:
        os.close(fd)


def ups_read_e(addr=0x2D, bus=1):
    """Waveshare UPS HAT (E): a battery chip at I2C 0x2D (16-bit values, low byte first). None = not there / implausible.
    0x00 ID (0x0A), 0x02 state (0x80 charging, 0x40 fast charging, 0x20 power at the input, bits 0-2: 5 = full),
    0x10 USB-C input mV / mA, 0x20 battery mV, mA (signed, + = charging, - = discharging),
    %, remaining mAh, minutes left (discharging), minutes to full (charging), 0x30 the four cell voltages (mV)."""
    import fcntl
    try:
        fd = os.open(f"/dev/i2c-{bus}", os.O_RDWR)
    except OSError as e:
        UPS_READ_ERR["e"] = ups_i2c_why(e, True)
        return None
    try:
        fcntl.ioctl(fd, I2C_SLAVE, addr)
        def blk(reg, n):
            os.write(fd, bytes([reg])); return os.read(fd, n)
        u = lambda b, i: b[i] | (b[i + 1] << 8)
        UPS_READ_ERR["e"] = "implausible"
        if blk(0x00, 1)[0] != 0x0A:
            return None                                       # not the UPS HAT (E)
        st = blk(0x02, 1)[0]; vb = blk(0x10, 6); bt = blk(0x20, 12); cl = blk(0x30, 8)
        cur = u(bt, 2)
        if cur > 0x7FFF:
            cur -= 0x10000
        r = {"state": st, "vbus": u(vb, 0) / 1000.0, "vbus_a": u(vb, 2) / 1000.0, "v": u(bt, 0) / 1000.0, "a": cur / 1000.0,
             "pct": u(bt, 4), "mah": u(bt, 6), "min_left": u(bt, 8), "min_full": u(bt, 10), "cells": [u(cl, i) / 1000.0 for i in (0, 2, 4, 6)]}
        if not (6.0 <= r["v"] <= 17.6) or r["pct"] > 100:
            return None                                       # another chip at this address
        UPS_READ_ERR["e"] = ""
        return r
    except (OSError, IndexError) as e:
        UPS_READ_ERR["e"] = ups_i2c_why(e, False)
        return None
    finally:
        os.close(fd)


# Geekworm X1206 V2.0 (Besitzer 16.11.2026; X120x boards): 4 x 21700 in PARALLEL (1S4P, 3.0 ... 4.23 V), fuel gauge MAX17043 on
# I2C 0x36 (big endian: 0x02 VCELL >> 4 x 1.25 mV, 0x04 SOC / 256 %; suptronics/x120x bat.py), no current. Pogo pins on the
# header: GPIO 6 = PLD (output of the board: high = power at the input), GPIO 16 = charging (low = on, high = off). MoveEye
# READS both (pinctrl); the charge LED, the buttons and relays stay off GPIO 6 / 16 once the board is found. Only the charge
# control of 639zzzzz (Besitzer 21.11.2026: cold, «protect the battery») DRIVES GPIO 16, nothing else.
UPS_X12 = {"seen": False, "probed": False, "warned": set()}
# GPIO 6 not readable (no pinctrl, no right, no answer within 3 s) - Besitzer 25.12.2026: «mains or battery? unclear», and a battery
# that falls counts as «on the battery». Counted in readings (one every 10 s), no clock: the clock of the Pi may jump.
#   gap 3    fewer unreadable readings in a row (< 30 s) keep the last readable state
#   mean 6   the charge level comes in whole % and may swing by 1: compared are means of one minute
#   drop 2   that many % below the highest mean of the last hour = falls (the Pi draws at least 2.5 %/h from the 4 cells, usually
#            5 to 10 %/h; at the mains the level is expected to rest or rise); as many % above the lowest mean = charges again
#   top 4    that many % from a full battery (95 % and more): a cell just charged sinks a little by itself
#   low_v    at or below the shutdown limit 1 % is enough, if the cell also lost 10 mV (_CELL_CURVE: 20 to 60 mV per % down
#            there; a charging cell rises)
UPS_X12_SRC = {"gap": 3, "mean": 6, "window": 360, "drop": 2.0, "top": 4.0, "low_v": 0.01}


def ups_x12_gpio(n):
    """GPIO n read only (pinctrl, never driven): 1 high / 0 low / None unknown"""
    rc, txt, _e = _run(["pinctrl", "get", str(n)], timeout=3)
    m = re.search(r"\|\s*(hi|lo)\b", txt or "") if rc == 0 else None
    return None if m is None else int(m.group(1) == "hi")


def ups_read_x12(addr=0x36, bus=1, gpio=True):
    """Geekworm X1206: {v (one cell), pct, pld, chg} or None (no chip / implausible; why in UPS_READ_ERR)."""
    import fcntl
    try:
        fd = os.open(f"/dev/i2c-{bus}", os.O_RDWR)
    except OSError as e:
        UPS_READ_ERR["x12"] = ups_i2c_why(e, True); UPS_READ_ERR["x12_txt"] = str(e)[:120]
        return None
    try:
        fcntl.ioctl(fd, I2C_SLAVE, addr)
        def reg(r):
            os.write(fd, bytes([r])); b = os.read(fd, 2)
            return (b[0] << 8) | b[1]
        v = (reg(0x02) >> 4) * 0.00125; soc = reg(0x04) / 256.0
        if not (2.5 <= v <= 4.45) or soc > 102:
            UPS_READ_ERR["x12"] = "implausible"; UPS_READ_ERR["x12_txt"] = f"{v:.3f} V, {soc:.1f} %"
            return None                                       # another chip at this address
    except (OSError, IndexError) as e:
        UPS_READ_ERR["x12"] = ups_i2c_why(e, False); UPS_READ_ERR["x12_txt"] = str(e)[:120]
        return None
    finally:
        os.close(fd)
    UPS_READ_ERR["x12"] = UPS_READ_ERR["x12_txt"] = ""
    return {"v": v, "pct": int(min(100, round(soc))), "pld": ups_x12_gpio(6) if gpio else None, "chg": ups_x12_gpio(16) if gpio else None}


def ups_x12_pins():
    """{6, 16} while a Geekworm X1206 is there (or chosen): these GPIOs belong to the board. Probes 0x36 once at the start, so the
    charge LED / buttons never drive GPIO 6 / 16 before the first battery reading."""
    if not UPS_X12["probed"]:
        UPS_X12["probed"] = True
        UPS_X12["seen"] = UPS_X12["seen"] or ups_read_x12(gpio=False) is not None
    return {6, 16} if UPS_X12["seen"] or CFG.get("ups_model") == "x12" else set()


def ups_x12_chg_off(chg):
    """GPIO 16 read as 1 / 0 / None: True = charging is switched off. Geekworm (X1200 hardware page): high = charging off,
    low = on; the level is the setting chg_off_level (639zzzzz) in case a board does it the other way round."""
    if chg is None:
        return False
    return chg == (0 if CFG.get("chg_off_level") == "low" else 1)


def ups_x12_own_block():
    """True while MoveEye itself holds charging off (639zzzzz: cold, «protect the battery») - then no warning"""
    return False


def ups_x12_pin_warn(what, pin):
    """once per use and pin: «Geekworm X1206 uses GPIO 6: the charge LED there stays off»"""
    if (what, pin) not in UPS_X12["warned"]:
        UPS_X12["warned"].add((what, pin))
        log_event("sys", f"Geekworm X1206 owns GPIO {pin}: {what} stays off there - choose another GPIO")


class BatteryMonitor:
    """Estimates what is left in the powerbank: capacity (mAh on the label) x 3.7 V x 85 % usable, minus what the Pi used
    since 'Battery full' was pressed. Power = Pi power chip (or an estimate from the CPU load) + extra devices + lights."""
    def __init__(self):
        self.hist = deque(maxlen=60)     # watts, last 10 minutes (every 10 s)
        self.uhist = deque(maxlen=6)     # UPS: voltage / current, last minute
        BATT_N.update(n=0, ups=self.uhist.maxlen, bank=self.hist.maxlen)
        self._t = time.time(); self._save_t = time.time()
        threading.Thread(target=self.loop, daemon=True).start()

    def watts(self):
        p = _pmic_watts()
        src = "pmic"
        if p is None:
            cpu = STATE.get("cpu") or 0.0
            p = 2.7 + 3.3 * min(100.0, cpu) / 100.0; src = "estimate"
        else:
            p *= 1.15                    # the power chip does not see USB devices, losses
        L = STATE.get("lights") or {}
        p += float(CFG["batt_extra_w"]) + (0.6 * light_pct("white") / 100.0 if L.get("white") else 0.0) + (0.6 * light_pct("ir") / 100.0 if L.get("ir") else 0.0)
        return p, src

    def loop(self):
        while True:
            time.sleep(10)
            try:
                self.tick()
                BATT_N["n"] += 1
            except Exception as e:
                log_event("sys", f"Battery estimate: {e}")

    def ups_tick(self):
        """UPS HAT found: charge from the battery voltage, time left from the measured power. Power cut / back,
        warning at 20 %, shutdown at <ups_shutdown_pct> % so the memory card is not damaged."""
        model = CFG["ups_model"]; r = None
        if model in ("auto", "e"):
            e = ups_read_e()
            if e is not None:
                return self.ups_e(e)
        if model in ("auto", "x12"):                      # Geekworm X1206 (0x36) after the UPS HAT (E), before the INA219
            x = ups_read_x12()
            if x is not None:
                return self.ups_x12(x)
        if model not in ("e", "x12"):
            try:
                addr = int(str(CFG["ups_addr"]), 16)
            except ValueError:
                addr = 0x42
            r = ups_read(addr)
        if r is None:
            self._ups_miss = getattr(self, "_ups_miss", 0) + 1
            self._ups_err = None
            if model in UPS_BOARD:                       # 4.78.3: a chosen board that does not answer - say why (not «powerbank»)
                nm, ad = UPS_BOARD[model]
                why = UPS_READ_ERR.get(model) or "noans"
                self._ups_err = {"board": nm, "addr": ad or str(CFG["ups_addr"]), "why": why, "hint": UPS_WHY_TEXT.get(why, UPS_WHY_TEXT["noans"]),
                                 "detail": UPS_READ_ERR.get("x12_txt", "") if model == "x12" else ""}
                if why == "noans":                       # Besitzer 12.12.2026: say what answers on bus 1 (once, then every 5 min)
                    if time.time() - getattr(self, "_ups_scan_t", 0) > 300:
                        self._ups_scan_t = time.time()
                        try:
                            sc = ups_i2c_scan(1)
                            self._ups_found = ", ".join(sc) if isinstance(sc, list) else None
                        except Exception:
                            self._ups_found = None
                    self._ups_err["found"] = getattr(self, "_ups_found", None)
                if getattr(self, "_ups_err_logged", None) != (model, self._ups_err["why"]):
                    self._ups_err_logged = (model, self._ups_err["why"])
                    log_event("sys", ups_err_text(self._ups_err, "en") + (f" ({self._ups_err['detail']})" if self._ups_err["detail"] else ""))
            return self._ups_miss < 3 and getattr(self, "_ups_seen", False)      # keep the last values for a short hiccup
        self._ups_miss = 0; self._ups_err = None; self._ups_err_logged = None
        if not getattr(self, "_ups_seen", False):
            self._ups_seen = True; log_event("sys", f"UPS HAT found (I2C {CFG['ups_addr']}): battery {r[0]:.2f} V")
        volt, amps = r
        self.uhist.append((volt, amps))
        v = sum(x[0] for x in self.uhist) / len(self.uhist); a = sum(x[1] for x in self.uhist) / len(self.uhist)
        on_batt = a < -0.10; charging = a > 0.05
        pct = cell_pct(v / 2.0)
        watts = v * abs(a)
        cap_wh = float(CFG["ups_mah"]) / 1000.0 * 7.4 * 0.9
        hours = batt_put({"on": True, "src": "ups", "model": "ina", "pct": pct,
                            "cap_wh": round(cap_wh, 1), "use_w": round(watts if on_batt else self.watts()[0], 1), "watts": round(watts, 1), "volt": round(v, 2), "amps": round(a, 2), "on_battery": on_batt,
                            "charging": charging})
        return self.ups_events(v, pct, hours, on_batt, 5.5 <= v <= 8.9)

    def ups_e(self, r):
        """UPS HAT (E): its battery chip knows the charge, the time left and whether it charges."""
        self._ups_err = self._ups_err_logged = None
        if not getattr(self, "_ups_seen", False):
            self._ups_seen = True
            log_event("sys", f"UPS HAT (E) found (I2C 0x2D): battery {r['v']:.2f} V, {r['pct']} %, cells " + " / ".join(f"{c:.2f}" for c in r["cells"]) + " V")
        self._ups_miss = 0
        st = r["state"]
        charging = bool(st & 0x80) and (st & 0x07) != 5
        on_batt = not (st & 0x20) and r["a"] <= 0.05             # no power at the input: the Pi runs on the cells
        v, a, pct = r["v"], r["a"], int(r["pct"])
        watts = v * abs(a)
        cap_wh = (r["mah"] / max(1.0, pct) * 100.0 / 1000.0 * v * 0.9) if r["mah"] and pct else 0.0
        rate = pct * 60.0 / r["min_left"] if on_batt and r["min_left"] and r["min_left"] < 0xFFFF else None      # the chip counts down to 0 %
        hours = batt_put({"on": True, "src": "ups", "model": "e", "pct": pct, "rate": rate, "cap_wh": round(cap_wh, 1),
                            "use_w": round(watts if on_batt else self.watts()[0], 1), "watts": round(watts, 1), "volt": round(v, 2),
                            "amps": round(a, 2), "on_battery": on_batt, "charging": charging, "fast": bool(st & 0x40), "full": (st & 0x07) == 5,
                            "cells": [round(c, 2) for c in r["cells"]], "vbus": round(r["vbus"], 2), "mah": r["mah"],
                            "full_min": r["min_full"] if charging and r["min_full"] < 0xFFFF else None})
        cl = [c for c in r["cells"] if c > 0.5]
        if cl and max(cl) - min(cl) > 0.3 and not getattr(self, "_cell_warn", False):
            self._cell_warn = True
            log_event("sys", "UPS HAT (E): the cells are uneven (" + " / ".join(f"{c:.2f}" for c in r["cells"]) + " V) - check the batteries")
        return self.ups_events(v, pct, hours, on_batt, 9.0 <= v <= 17.6)

    def x12_source(self, pld, pct, v):
        """GPIO 6 of this reading (1 / 0 / None = not readable) -> (on the battery?, unclear?). See UPS_X12_SRC."""
        K = UPS_X12_SRC
        s = self.__dict__.setdefault("_x12src", {"pld": None, "miss": 0, "guess": None, "hist": deque(maxlen=K["window"]), "logged": False})
        if pld is not None:                               # readable: exactly this
            if s["guess"] is not None:
                self._x12_quiet(pld == 0)
            s.update(pld=pld, miss=0, guess=None)
            return pld == 0, False
        s["miss"] += 1
        if s["guess"] is None and s["pld"] is not None and s["miss"] < K["gap"]:
            return s["pld"] == 0, False                   # single gaps switch nothing
        h = s["hist"]
        if s["guess"] is None:                            # was it on the battery before, it stays so until the level says otherwise
            s["guess"] = s["pld"] == 0; h.clear()
            if not s["logged"]:
                s["logged"] = True
                log_event("sys", f"Geekworm X1206: power source not readable (GPIO 6) - mains or battery unclear ({pct} %)")
        h.append((pct, v)); n = K["mean"]; x = list(h)
        if len(x) >= n:
            m = [(sum(p for p, _ in x[i:i + n]) / n, sum(u for _, u in x[i:i + n]) / n) for i in range(len(x) - n + 1)]
            now, hi, lo = m[-1], max(m), min(m)
            lost, lost_v, lim = hi[0] - now[0], hi[1] - now[1], int(CFG["ups_shutdown_pct"])
            if not s["guess"]:
                new = (lost >= K["top" if hi[0] >= 95 else "drop"] and lost_v >= 0) or (lim > 0 and now[0] <= lim and lost >= 1 and lost_v >= K["low_v"])
            else:                                         # charges again, or a whole hour without falling: unclear again
                new = not ((now[0] - lo[0] >= K["drop"] and now[1] >= lo[1]) or (len(x) == K["window"] and lost < 1))
            if new != s["guess"]:
                s["guess"] = new; h.clear(); self._x12_quiet(new)
                log_event("sys", f"Geekworm X1206: battery falls, power source not readable - counts as on the battery ({pct} %, {v:.2f} V)" if new
                          else f"Geekworm X1206: battery no longer falls - mains or battery unclear ({pct} %)")
        return s["guess"], not s["guess"]

    def _x12_quiet(self, on_batt):
        """the source changes from or to «unclear»: that is no power cut - ups_events starts without «before» (no push, no alarm)"""
        if getattr(self, "_on_batt", None) not in (None, on_batt):
            self._on_batt = None
            CFG["batt_warned"] = False                    # a new time on the battery / at the mains: the 20 % warning may come again

    def ups_x12(self, r):
        """Geekworm X1206: % and cell voltage from the gauge, power at the input from GPIO 6, no current -> time left from the
        estimated power, capacity = 4 cells x ups_mah (one cell). Charging: power there, GPIO 16 not high, not yet full.
        GPIO 6 not readable: x12_source."""
        UPS_X12["seen"] = True
        self._ups_err = self._ups_err_logged = None
        if not getattr(self, "_ups_seen", False):
            self._ups_seen = True
            log_event("sys", f"Geekworm X1206 found (0x36): cell {r['v']:.2f} V, {r['pct']} %, PLD {r['pld']}")
            try:
                x12_pins_fix("found on I2C 0x36")                     # 4.78.3 (639zzzzu): charge LED / button «Protection» off GPIO 6 / 16
            except NameError:
                pass                                     # quiet: part 639zzzzu missing
        self._ups_miss = 0
        v, pct, pld, chg = r["v"], r["pct"], r["pld"], r["chg"]
        on_batt, unclear = self.x12_source(pld, pct, v)
        chg_off = ups_x12_chg_off(chg)                    # 639zzzzz: which level stops charging is a setting (high, Geekworm)
        if chg_off and not on_batt and not ups_x12_own_block():
            ups_x12_pin_warn("charging", 16)
        full = not on_batt and (pct >= 98 or v >= 4.18)
        p = self.watts()[0]
        cap_wh = float(CFG["ups_mah"]) * 4 * 3.6 * 0.9 / 1000.0
        # the learned rate already here: ups_events (log, push «almost empty») says the same time as the displays
        rate = akl_learned() if on_batt and "akl_learned" in globals() else None
        hours = batt_put({"on": True, "src": "ups", "model": "x12", "pct": pct, "rate": rate, "cap_wh": round(cap_wh, 1),
                            "use_w": round(p, 1), "watts": round(p, 1), "volt": round(v, 2), "on_battery": on_batt,
                            "charging": not on_batt and not unclear and not chg_off and not full, "full": full})
        if unclear:                                       # only then: on_battery stays False (nothing reacts), the displays say «unclear»
            STATE["battery"]["unclear"] = True
        return self.ups_events(v, pct, hours, on_batt, 2.8 <= v <= 4.4)

    def ups_events(self, v, pct, hours, on_batt, volt_ok):
        """Power cut / back, almost empty, clean shutdown - the same for every UPS HAT."""
        w = WATCH_REF["w"]; de = CFG["lang"] == "de"
        def push(text_en, **kw):              # keep: tried again and kept until it went out (060)
            if w is not None and CFG["ups_push"]:
                w.notifier.info(trf(text_en, **kw), title="{name}: " + tr("power"), keep=True)
        was = getattr(self, "_on_batt", None)
        if was is not None and on_batt != was:
            if on_batt:
                log_event("sys", f"Power cut - running on the battery ({pct} %, {v:.2f} V)")
                if CFG["tamper_power"] and is_armed() and TAMPER is not None:
                    TAMPER.alarm("power")                    # armed: a cut cable can mean theft
                else:
                    push("Power cut – running on the battery ({pct} %)", pct=pct)
            else:
                log_event("sys", f"Mains power back - battery {pct} %")
                push("Power back – battery {pct} %", pct=pct)
                CFG["batt_warned"] = False
        self._on_batt = on_batt
        if on_batt and pct <= BATT_LOW_PCT_UPS and not CFG["batt_warned"]:
            CFG["batt_warned"] = True; save_settings()
            log_event("sys", f"Battery almost empty (about {pct} %, {hours or 0:.1f} h left)")
            push("Battery almost empty: about {pct} % ({hours:.1f} h)", pct=pct, hours=hours or 0)
        lim = int(CFG["ups_shutdown_pct"])
        plausible = volt_ok and time.time() - RUNGUARD["t0"] > 180            # a real battery value; never in the first 3 minutes
        self._low = (getattr(self, "_low", 0) + 1) if (on_batt and lim > 0 and pct <= lim and plausible) else 0
        if getattr(self, "_shut", False) and not POWER.get("pending") and time.time() - getattr(self, "_shut_t", 0) > 300:
            self._shut = False                           # 2.95.34: the shutdown did not happen (rights?) - try again
        if self._low >= 3 and not POWER.get("pending") and not getattr(self, "_shut", False):   # 30 s below the limit
            self._shut = True; self._shut_t = time.time()
            log_event("sys", f"Battery empty ({pct} %, {v:.2f} V) - shutting down the Pi to protect the memory card")
            push("Battery empty – the Pi shuts down cleanly")
            power_action("poweroff", source="battery")
        return True

    def tick(self):
        now = time.time(); dt = min(60.0, now - self._t); self._t = now
        if drill_active("battery"):                      # 2.96.6: drill «battery empty» (141) - never the real shutdown
            return drill_battery_tick(self)
        sb_ = sim_sensor("battery")                      # Simulator-Werte: the simulated UPS HAT instead of the real one (285)
        src_ = "sim" if sb_ is not None else "real"
        if getattr(self, "_val_src", None) not in (None, src_):
            # 4.17.1 (639zzzzq): the simulator connected / left - another source of values is no power cut / power back:
            # start again without «before» (no push, no sabotage alarm), only this line
            self._on_batt = None
            log_event("sys", f"Battery values from the {'simulator' if src_ == 'sim' else 'device'} - no power event")
        self._val_src = src_
        if sb_ is not None and sim_battery_tick(self, sb_):
            return
        if CFG["ups_on"] and self.ups_tick():
            return
        uerr = getattr(self, "_ups_err", None) if CFG["ups_on"] else None     # 4.78.3: the chosen board does not answer
        cap_wh = float(CFG["batt_mah"]) * 3.7 / 1000.0 * 0.85
        if cap_wh <= 0:
            STATE["battery"] = {"on": False, "ups_err": uerr} if uerr else {"on": False}
            return
        p, src = self.watts(); self.hist.append(p)
        if CFG["batt_full_t"]:
            CFG["batt_used_wh"] = float(CFG["batt_used_wh"]) + p * dt / 3600.0
            sw = (STATE.get("solar") or {}).get("w") if CFG["solar_on"] else None
            if sw:                                        # the panel charges the powerbank (about 85 % arrives)
                CFG["batt_used_wh"] = max(0.0, float(CFG["batt_used_wh"]) - sw * 0.85 * dt / 3600.0)
        avg = sum(self.hist) / len(self.hist)
        left = max(0.0, cap_wh - float(CFG["batt_used_wh"])) if CFG["batt_full_t"] else None
        pct = None if left is None else int(round(100.0 * left / cap_wh))
        hours = None if left is None else left / max(0.5, avg)                   # (a powerbank has no shutdown limit: batt_left_h gives the same)
        STATE["battery"] = {"on": True, "watts": round(avg, 1), "use_w": round(avg, 1), "src": src, "pct": pct,
                            "hours": None if hours is None else round(hours, 1), "since": CFG["batt_full_t"], "cap_wh": round(cap_wh, 1)}
        STATE["battery"]["est"] = hours is not None and batt_est(STATE["battery"])
        if uerr:
            STATE["battery"]["ups_err"] = uerr
        if now - self._save_t > 300:
            self._save_t = now; save_settings()
        if pct is not None and pct <= BATT_LOW_PCT_BANK and not CFG["batt_warned"]:
            CFG["batt_warned"] = True; save_settings()
            log_event("sys", f"Battery almost empty (about {pct} %, {hours:.1f} h left)")
            w = WATCH_REF["w"]
            if w is not None:
                de = CFG["lang"] == "de"
                w.notifier.info(trf("Battery almost empty: about {pct} % ({hours:.1f} h) left – please charge or swap", pct=pct, hours=hours),
                                title="{name}: " + tr("battery"), keep=True)


def battery_full():
    CFG["batt_full_t"] = time.time(); CFG["batt_used_wh"] = 0.0; CFG["batt_warned"] = False
    save_settings(); log_event("sys", "Battery marked as full")
    return True, ""


class SysMonitor:
    def __init__(self):
        self.hist = deque(maxlen=60)          # last 60 seconds
        self._prev = None
        try:
            import psutil
            self.ps = psutil
            psutil.cpu_percent(percpu=True)   # first call only primes the counters
        except ImportError:
            self.ps = None
            log_event("sys", "psutil not installed - using /proc/stat (pip install psutil recommended)")
        STATE["cpu_count"] = os.cpu_count() or 1
        threading.Thread(target=self.loop, daemon=True).start()

    def _cpu(self):
        if self.ps:
            per = self.ps.cpu_percent(percpu=True)
            return sum(per) / len(per) if per else 0.0
        try:                                   # Linux fallback without psutil
            with open("/proc/stat") as f:
                vals = [int(v) for v in f.readline().split()[1:]]
        except Exception:
            return None
        idle = vals[3] + (vals[4] if len(vals) > 4 else 0)
        total = sum(vals[:8])
        prev, self._prev = self._prev, (idle, total)
        if prev is None or total <= prev[1]:
            return 0.0
        return max(0.0, min(100.0, 100.0 * (1.0 - (idle - prev[0]) / (total - prev[1]))))

    def _shares(self):
        """CPU of MoveEye itself and of the 3D simulator (when it runs on the same computer), in % of the whole
        computer like «cpu» - shown in the small box of the simulator (sim_state «cpu»)."""
        if not self.ps:
            STATE["cpu_mw"] = STATE["cpu_sim"] = None
            return
        n = max(1, STATE.get("cpu_count") or 1)
        try:
            if getattr(self, "me", None) is None:
                self.me = self.ps.Process()
                self.me.cpu_percent(None)
            STATE["cpu_mw"] = round(self.me.cpu_percent(None) / n, 1)
        except Exception:
            STATE["cpu_mw"] = None
        pid = int(SIM.get("pid") or 0) if CFG.get("sim_on") else 0
        if pid <= 0:
            self.sim_p = None
            STATE["cpu_sim"] = None
            return
        try:
            p = getattr(self, "sim_p", None)
            if p is None or p.pid != pid:
                p = self.ps.Process(pid)
                if not any(k in p.name().lower() for k in ("moveeyesim3d", "motionwatch3d")):   # same number on another computer: not our simulator (2.98.53: new file name MoveEyeSim3D.exe)
                    raise ValueError("other process")
                self.sim_p = p
                p.cpu_percent(None)
                STATE["cpu_sim"] = None
                return
            STATE["cpu_sim"] = round(p.cpu_percent(None) / n, 1)
        except Exception:
            self.sim_p = None
            STATE["cpu_sim"] = None
            SIM["pid"] = 0                     # the simulator runs elsewhere (or ended): do not try again

    def _temp(self):
        try:                                   # Raspberry Pi / most Linux boards
            with open("/sys/class/thermal/thermal_zone0/temp") as f:
                return int(f.read().strip()) / 1000.0
        except Exception:
            pass                                         # quiet: no such sensor: the next way
        if self.ps and hasattr(self.ps, "sensors_temperatures"):
            try:
                for entries in self.ps.sensors_temperatures().values():
                    if entries:
                        return float(entries[0].current)
            except Exception:
                pass                                     # quiet: no such sensor
        return None

    # ---- power supply (Pi: under-voltage) + free space on the memory card ----
    def _read_supply(self):
        out = {"volt": None, "uv_now": False, "uv_boot": False, "throttled": False, "known": False}
        if shutil.which("vcgencmd"):
            rc, txt, _e = _run(["vcgencmd", "get_throttled"], timeout=5)
            m = re.search(r"0x([0-9a-fA-F]+)", txt or "")
            if rc == 0 and m:
                v = int(m.group(1), 16)
                out.update(known=True, uv_now=bool(v & 0x1), throttled=bool(v & 0x6), uv_boot=bool(v & 0x10000))
            rc, txt, _e = _run(["vcgencmd", "pmic_read_adc", "EXT5V_V"], timeout=5)        # Pi 5: voltage at the USB-C input
            m = re.search(r"=\s*([0-9.]+)\s*V", txt or "")
            if rc == 0 and m:
                out["volt"] = round(float(m.group(1)), 2)
        if not out["known"]:
            for d in glob.glob("/sys/class/hwmon/hwmon*"):
                try:
                    with open(os.path.join(d, "name")) as f:
                        if f.read().strip() != "rpi_volt":
                            continue
                    with open(os.path.join(d, "in0_lcrit_alarm")) as f:
                        out.update(known=True, uv_now=f.read().strip() == "1")
                except OSError:
                    pass                                 # quiet: no such sensor
        return out

    def _supply_disk(self):
        now = time.time()
        if now - getattr(self, "_sd_t", 0.0) < 10.0:
            return
        self._sd_t = now
        w = WATCH_REF["w"]; de = CFG["lang"] == "de"
        sup = self._read_supply(); STATE["supply"] = sup
        if sup["uv_now"]:
            self._uv_last = now
            if not getattr(self, "uv_warned", False):
                self.uv_warned = True
                log_event("sys", "UNDER-VOLTAGE: the power bank / cable delivers too little" + (f" ({sup['volt']} V)" if sup["volt"] else ""))
                if w is not None:
                    w.notifier.info(tr("Under-voltage: power bank almost empty or cable too weak") + (f" ({sup['volt']} V)" if sup["volt"] else ""),
                                    title="{name}: " + tr("power"))
        elif getattr(self, "uv_warned", False) and now - getattr(self, "_uv_last", 0.0) > 600:
            self.uv_warned = False
        try:
            du = shutil.disk_usage(rec_dir() if os.path.isdir(rec_dir()) else DATA_DIR)
            free = int(du.free / 1024 ** 2); STATE["disk"] = {"free_mb": free, "total_mb": int(du.total / 1024 ** 2)}
            try:
                dk = _dev_kind(_mount_of(rec_dir() if os.path.isdir(rec_dir()) else DATA_DIR)[0])
            except Exception:
                dk = "other"
            STATE["disk"]["kind"] = dk
        except OSError:
            return
        lim = float(CFG["disk_warn_mb"])
        if free < lim and not getattr(self, "disk_warned", False):
            self.disk_warned = True
            log_event("sys", f"Memory card almost full: {free} MB free")
            if w is not None:
                w.notifier.info(trf("Memory card almost full: {free} MB free - the oldest recordings are deleted", free=free),
                                title="{name}: " + tr("memory"))
        elif free > lim * 1.5:
            self.disk_warned = False
        if free < 300 and w is not None and now - getattr(self, "_clean_t", 0.0) > 60:
            self._clean_t = now
            w.cleanup_recordings()                  # makes room: oldest recordings first (never favourites)

    def loop(self):
        while True:
            time.sleep(1.0)
            cpu = self._cpu()
            temp = real_t = self._temp()
            st_ = sim_pi_temp()                               # Simulator-Werte: the simulated Pi in its case (285)
            if st_ is not None:
                temp = float(st_)
            STATE["cpu_temp_real"] = None if real_t is None else round(real_t, 1)
            STATE["cpu_temp_src"] = "sim" if st_ is not None else "pi"
            try:
                simvals_tick()
            except Exception as e:
                STATE["simvals"] = {"on": False, "err": str(e)[:80]}
            if cpu is not None:
                self.hist.append(round(cpu, 1))
            STATE["mem"] = mem_info()
            STATE.update(cpu=None if cpu is None else round(cpu, 1),
                         cpu_temp=None if temp is None else round(temp, 1),
                         cpu_hist=list(self.hist))
            self._shares()
            self._supply_disk()
            if time.time() - MODE_RT["checked"] > 10.0:
                MODE_RT["checked"] = time.time()
                try:
                    mode_tick()
                    helper_tick()
                except Exception as e:
                    log_event("sys", "mode check: " + str(e)[:80])
            if temp is not None:
                lim = float(CFG["temp_warn"])
                if temp >= lim and not getattr(self, "warned", False):
                    self.warned = True
                    log_event("sys", f"CPU hot: {temp:.0f} °C (limit {lim:.0f} °C) - check the cooling / ventilation" + (" (simulator)" if st_ is not None else ""))
                    w = WATCH_REF["w"]
                    if w is not None:
                        de = CFG["lang"] == "de"
                        w.notifier.info(trf("Pi too hot: {temp:.0f} °C (limit {lim:.0f} °C) - check the cooling / ventilation", temp=temp, lim=lim)
                                        + (" (🧪 " + tr("simulator") + ")" if st_ is not None else ""), title="{name}: " + tr("temperature"))
                elif temp < lim - 5:
                    self.warned = False


