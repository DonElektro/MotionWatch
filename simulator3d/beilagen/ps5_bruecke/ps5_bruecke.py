#!/usr/bin/env python3
"""PS5-Brücke (Beilage des Simulators, läuft auf dem Windows-Laptop des Besitzers, als ps5_bruecke.exe gebaut).

Vertrag: docs/PS5_Bruecke_Schnittstelle.md (Abschnitte 1 und 2).

  ps5_bruecke.exe --port-bild 8772 --port-steuer 8771 --schluessel <16 hex> --breite 1280 --hoehe 720 --fps 10 --fenster "chiaki"

Bild:      Fenster von chiaki-ng (Titel oder Programmname enthält --fenster) aufnehmen -> auf breite x hoehe bringen
           (Seitenverhältnis bleibt, Rand schwarz) -> JPEG Qualität 80, im fps-Takt. Ohne Fenster: graues Testbild.
HTTP:      nur 127.0.0.1:<port-bild>: GET /status, /frame.jpg, /stream.mjpg; POST /einstellungen, /ende.
Steuerung: UDP <port-steuer> (LAN, von MoveEye): Schlüssel + steigende Nummer -> virtueller DualShock 4 (ViGEmBus über
           das Paket «vgamepad»). 500 ms ohne gültiges Paket -> Ruhe (Sticks Mitte, nichts gedrückt).

Die Plattform-Teile (Fenster aufnehmen, virtueller Controller) stecken hinter zwei kleinen Schnittstellen (Quelle, Pad),
damit alles auf Linux mit Attrappen testbar ist (werkzeuge/ps5_bruecke_test.py). Der Schlüssel erscheint nie in einer
Ausgabe, einem Protokoll oder einer Datei.
"""

import argparse
import hmac
import io
import json
import math
import os
import socket
import sys
import threading
import time
import urllib.request
from collections import deque
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

try:
    from PIL import Image, ImageDraw, ImageFont
except ImportError:                                       # ohne Pillow geht nichts (die .exe bringt es mit)
    sys.exit("PS5-Brücke: Pillow fehlt (pip install pillow)")

VERSION = "1.0.0"
RUHE_S = 0.5                       # Vertrag 2: 500 ms ohne gültiges Paket -> Ruhe
MAX_PAKET = 512                    # Vertrag 2: Paket < 512 Byte
JPEG_Q = 80                        # Vertrag 1: Qualität 80
GRENZEN = {"breite": (160, 3840), "hoehe": (90, 2160), "fps": (1, 60)}
TEXT_KEIN_FENSTER = "PS5: chiaki-ng nicht gefunden"
TEXT_MINIMIERT = "PS5: chiaki-ng-Fenster ist minimiert"

# Bitfeld b (Vertrag 2): 0 ✕ · 1 ○ · 2 □ · 3 △ · 4 L1 · 5 R1 · 6 L3 · 7 R3 · 8 Create/Share · 9 Options · 10 PS ·
# 11 Touchpad-Klick · 12 ↑ · 13 ↓ · 14 ← · 15 →
# DS4-Bits (wButtons, ViGEm / vgamepad DS4_BUTTONS):
DS4_TASTE = {0: 1 << 5,    # ✕  CROSS
             1: 1 << 6,    # ○  CIRCLE
             2: 1 << 4,    # □  SQUARE
             3: 1 << 7,    # △  TRIANGLE
             4: 1 << 8,    # L1 SHOULDER_LEFT
             5: 1 << 9,    # R1 SHOULDER_RIGHT
             6: 1 << 14,   # L3 THUMB_LEFT
             7: 1 << 15,   # R3 THUMB_RIGHT
             8: 1 << 12,   # Create -> SHARE
             9: 1 << 13}   # OPTIONS
DS4_L2, DS4_R2 = 1 << 10, 1 << 11                          # digitale L2 / R2 (zusätzlich zum Analogwert)
DS4_SPEZIAL = {10: 1 << 0, 11: 1 << 1}                     # PS, Touchpad-Klick (bSpecial)
# Steuerkreuz -> Richtung (DS4_DPAD_DIRECTIONS): 0 N, 1 NO, 2 O, 3 SO, 4 S, 5 SW, 6 W, 7 NW, 8 los
DPAD = {(0, -1): 0, (1, -1): 1, (1, 0): 2, (1, 1): 3, (0, 1): 4, (-1, 1): 5, (-1, 0): 6, (-1, -1): 7, (0, 0): 8}

RUHE = {"lx": 0.0, "ly": 0.0, "rx": 0.0, "ry": 0.0, "l2": 0.0, "r2": 0.0, "b": 0}


def ausgabe(text):
    """Kurze Zeile auf die Konsole (nie mit Schlüssel). Ohne Konsole (sys.stdout None) still."""
    try:
        print(time.strftime("%H:%M:%S"), text, flush=True)
    except (OSError, ValueError, AttributeError):
        pass


# ------------------------------------------------------------------------------------------------- Steuerung -> DS4
def _achse(v):
    """-1..1 -> 0..255 (128 = Mitte). DualSense und DS4 haben dieselbe Richtung: Y oben = -1 = 0 (ViGEm DS4_REPORT:
    «Y: 0 = up»), darum wird ly / ry NICHT umgedreht (anders als beim Xbox-Pad, wo oben = +32767)."""
    return max(0, min(255, 128 + int(round(v * 128))))


def ds4_bericht(z):
    """Zustand (lx, ly, rx, ry, l2, r2, b) -> Rohwerte des DualShock-4-Berichts. Rein rechnerisch, auch auf Linux testbar."""
    b = int(z.get("b", 0))
    tasten = 0
    for bit, maske in DS4_TASTE.items():
        if b >> bit & 1:
            tasten |= maske
    spezial = 0
    for bit, maske in DS4_SPEZIAL.items():
        if b >> bit & 1:
            spezial |= maske
    dy = (1 if b >> 13 & 1 else 0) - (1 if b >> 12 & 1 else 0)     # ↓ - ↑ (gleichzeitig = aufgehoben)
    dx = (1 if b >> 15 & 1 else 0) - (1 if b >> 14 & 1 else 0)     # → - ←
    l2 = max(0, min(255, int(round(float(z.get("l2", 0)) * 255))))
    r2 = max(0, min(255, int(round(float(z.get("r2", 0)) * 255))))
    if l2 > 0:
        tasten |= DS4_L2
    if r2 > 0:
        tasten |= DS4_R2
    return {"lx": _achse(z.get("lx", 0)), "ly": _achse(z.get("ly", 0)), "rx": _achse(z.get("rx", 0)), "ry": _achse(z.get("ry", 0)),
            "l2": l2, "r2": r2, "tasten": tasten, "dpad": DPAD[(dx, dy)], "spezial": spezial}


class Pad:
    """Schnittstelle virtueller Controller. status: "ok" | "kein_vigem" | "aus"."""
    status = "aus"

    def senden(self, bericht):          # bericht = ds4_bericht(...)
        raise NotImplementedError

    def freigeben(self):
        self.status = "aus"


class KeinPad(Pad):
    """ViGEmBus / vgamepad fehlt: Brücke läuft weiter, nur ohne Controller."""
    status = "kein_vigem"

    def senden(self, bericht):
        pass

    def freigeben(self):
        pass                             # bleibt «kein_vigem»


class VigemPad(Pad):
    """Virtueller DualShock 4 über ViGEmBus (Paket vgamepad, nur Windows)."""

    def __init__(self):
        import vgamepad                  # wirft, wenn ViGEmBus fehlt (VIGEM_ERROR_BUS_NOT_FOUND) oder die DLL nicht lädt
        self._vg = vgamepad
        self._gp = vgamepad.VDS4Gamepad()
        self.status = "ok"

    def senden(self, r):
        gp = self._gp
        gp.reset()
        if r["tasten"]:
            gp.press_button(button=r["tasten"])
        if r["spezial"]:
            gp.press_special_button(special_button=r["spezial"])
        gp.directional_pad(direction=self._vg.DS4_DPAD_DIRECTIONS(r["dpad"]))
        gp.left_joystick(x_value=r["lx"], y_value=r["ly"])
        gp.right_joystick(x_value=r["rx"], y_value=r["ry"])
        gp.left_trigger(value=r["l2"])
        gp.right_trigger(value=r["r2"])
        gp.update()

    def freigeben(self):
        gp, self._gp = getattr(self, "_gp", None), None
        if gp is not None:
            try:
                gp.reset()
                gp.update()
            except Exception:            # noqa: BLE001 - beim Beenden nie hängen bleiben
                pass
            del gp                       # vgamepad: __del__ entfernt das Gerät vom Bus
        self.status = "aus"


def pad_oeffnen():
    if sys.platform != "win32":
        return KeinPad()
    try:
        return VigemPad()
    except Exception as e:               # noqa: BLE001 - ImportError, OSError (DLL), RuntimeError (Bus fehlt)
        ausgabe("Kein virtueller Controller (ViGEmBus fehlt?): %s" % type(e).__name__)
        return KeinPad()


# ---------------------------------------------------------------------------------------------------- Bildquelle
class Quelle:
    """Schnittstelle Fenster-Aufnahme. bild() -> (PIL.Image | None, Hinweistext); fenster = Fenster gefunden."""
    fenster = False

    def bild(self):
        return None, TEXT_KEIN_FENSTER


class KeineQuelle(Quelle):
    """Kein Windows (Linux, Tests): nie ein Fenster."""


class WindowsQuelle(Quelle):
    """Fenster von chiaki-ng über user32 suchen (Programmname oder Titel enthält den Text, grösstes sichtbares Fenster),
    Inhalt mit PrintWindow (geht auch, wenn der Simulator darüber liegt); liefert das nichts (schwarz / Fehler), mit mss
    das Bildschirm-Rechteck des Fensters."""

    def __init__(self, text):
        import ctypes
        from ctypes import wintypes
        self.c, self.w = ctypes, wintypes
        self.text = text.lower()
        self.u32 = ctypes.WinDLL("user32", use_last_error=True)
        self.g32 = ctypes.WinDLL("gdi32", use_last_error=True)
        self.k32 = ctypes.WinDLL("kernel32", use_last_error=True)
        try:                                                # echte Bildpunkte bei Skalierung 125 % / 150 %
            ctypes.WinDLL("shcore").SetProcessDpiAwareness(2)
        except Exception:                                   # noqa: BLE001
            try:
                self.u32.SetProcessDPIAware()
            except Exception:                               # noqa: BLE001
                pass
        self.u32.GetWindowTextLengthW.argtypes = [wintypes.HWND]
        self.u32.GetWindowTextW.argtypes = [wintypes.HWND, wintypes.LPWSTR, ctypes.c_int]
        self.u32.IsWindowVisible.argtypes = [wintypes.HWND]
        self.u32.IsWindow.argtypes = [wintypes.HWND]
        self.u32.IsIconic.argtypes = [wintypes.HWND]
        self.u32.GetClientRect.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.RECT)]
        self.u32.ClientToScreen.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.POINT)]
        self.u32.GetWindowThreadProcessId.argtypes = [wintypes.HWND, ctypes.POINTER(wintypes.DWORD)]
        self.u32.GetDC.argtypes = [wintypes.HWND]
        self.u32.GetDC.restype = wintypes.HDC
        self.u32.ReleaseDC.argtypes = [wintypes.HWND, wintypes.HDC]
        self.u32.PrintWindow.argtypes = [wintypes.HWND, wintypes.HDC, wintypes.UINT]
        self.g32.CreateCompatibleDC.argtypes = [wintypes.HDC]
        self.g32.CreateCompatibleDC.restype = wintypes.HDC
        self.g32.CreateCompatibleBitmap.argtypes = [wintypes.HDC, ctypes.c_int, ctypes.c_int]
        self.g32.CreateCompatibleBitmap.restype = wintypes.HBITMAP
        self.g32.SelectObject.argtypes = [wintypes.HDC, wintypes.HGDIOBJ]
        self.g32.SelectObject.restype = wintypes.HGDIOBJ
        self.g32.DeleteObject.argtypes = [wintypes.HGDIOBJ]
        self.g32.DeleteDC.argtypes = [wintypes.HDC]
        self.g32.GetDIBits.argtypes = [wintypes.HDC, wintypes.HBITMAP, wintypes.UINT, wintypes.UINT, ctypes.c_void_p,
                                       ctypes.c_void_p, wintypes.UINT]
        self.k32.OpenProcess.argtypes = [wintypes.DWORD, wintypes.BOOL, wintypes.DWORD]
        self.k32.OpenProcess.restype = wintypes.HANDLE
        self.k32.QueryFullProcessImageNameW.argtypes = [wintypes.HANDLE, wintypes.DWORD, wintypes.LPWSTR,
                                                        ctypes.POINTER(wintypes.DWORD)]
        self.k32.CloseHandle.argtypes = [wintypes.HANDLE]
        self.hwnd = None
        self.gesucht = 0.0
        self.mss = None
        self.eigene_pid = os.getpid()

    def _programm(self, hwnd):
        c, w = self.c, self.w
        pid = w.DWORD()
        self.u32.GetWindowThreadProcessId(hwnd, c.byref(pid))
        if pid.value == self.eigene_pid:
            return None
        h = self.k32.OpenProcess(0x1000, False, pid.value)            # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            return ""
        try:
            buf = c.create_unicode_buffer(520)
            n = w.DWORD(520)
            if self.k32.QueryFullProcessImageNameW(h, 0, buf, c.byref(n)):
                return os.path.basename(buf.value).lower()
            return ""
        finally:
            self.k32.CloseHandle(h)

    def _suchen(self):
        c, w = self.c, self.w
        treffer = []

        @c.WINFUNCTYPE(w.BOOL, w.HWND, w.LPARAM)
        def je_fenster(hwnd, _):
            if not self.u32.IsWindowVisible(hwnd):
                return True
            n = self.u32.GetWindowTextLengthW(hwnd)
            buf = c.create_unicode_buffer(n + 1)
            self.u32.GetWindowTextW(hwnd, buf, n + 1)
            titel = buf.value.lower()
            prog = self._programm(hwnd)
            if prog is None:                                         # eigenes Konsolenfenster nie
                return True
            rang = 2 if self.text in prog else (1 if self.text in titel else 0)
            if rang:
                r = w.RECT()
                self.u32.GetClientRect(hwnd, c.byref(r))
                treffer.append((rang, (r.right - r.left) * (r.bottom - r.top), hwnd))
            return True

        self.u32.EnumWindows(je_fenster, 0)
        treffer.sort(key=lambda t: (t[0], t[1]), reverse=True)
        return treffer[0][2] if treffer else None

    def _printwindow(self, hwnd, bw, bh):
        c, w = self.c, self.w
        hdc = self.u32.GetDC(hwnd)
        if not hdc:
            return None
        mdc = self.g32.CreateCompatibleDC(hdc)
        bmp = self.g32.CreateCompatibleBitmap(hdc, bw, bh)
        alt = self.g32.SelectObject(mdc, bmp)
        try:
            if not self.u32.PrintWindow(hwnd, mdc, 3):              # PW_CLIENTONLY | PW_RENDERFULLCONTENT
                return None

            class BMI(c.Structure):
                _fields_ = [("biSize", w.DWORD), ("biWidth", c.c_long), ("biHeight", c.c_long), ("biPlanes", w.WORD),
                            ("biBitCount", w.WORD), ("biCompression", w.DWORD), ("biSizeImage", w.DWORD),
                            ("biXPelsPerMeter", c.c_long), ("biYPelsPerMeter", c.c_long), ("biClrUsed", w.DWORD),
                            ("biClrImportant", w.DWORD), ("pad", w.DWORD * 4)]
            bmi = BMI()
            bmi.biSize = 40
            bmi.biWidth, bmi.biHeight, bmi.biPlanes, bmi.biBitCount = bw, -bh, 1, 32      # von oben nach unten, BGRX
            buf = c.create_string_buffer(bw * bh * 4)
            if self.g32.GetDIBits(mdc, bmp, 0, bh, buf, c.byref(bmi), 0) != bh:
                return None
            return Image.frombuffer("RGB", (bw, bh), buf.raw, "raw", "BGRX", 0, 1)
        finally:
            self.g32.SelectObject(mdc, alt)
            self.g32.DeleteObject(bmp)
            self.g32.DeleteDC(mdc)
            self.u32.ReleaseDC(hwnd, hdc)

    def _mss(self, hwnd, bw, bh):
        c, w = self.c, self.w
        if self.mss is None:
            import mss
            self.mss = mss.mss()
        p = w.POINT(0, 0)
        self.u32.ClientToScreen(hwnd, c.byref(p))
        s = self.mss.grab({"left": p.x, "top": p.y, "width": bw, "height": bh})
        return Image.frombytes("RGB", s.size, s.bgra, "raw", "BGRX")

    def bild(self):
        jetzt = time.monotonic()
        if self.hwnd is not None and not self.u32.IsWindow(self.hwnd):
            self.hwnd = None
        if self.hwnd is None and jetzt - self.gesucht > 2.0:          # höchstens alle 2 s neu suchen
            self.gesucht = jetzt
            self.hwnd = self._suchen()
        self.fenster = self.hwnd is not None
        if self.hwnd is None:
            return None, TEXT_KEIN_FENSTER
        if self.u32.IsIconic(self.hwnd):
            return None, TEXT_MINIMIERT
        r = self.w.RECT()
        self.u32.GetClientRect(self.hwnd, self.c.byref(r))
        bw, bh = r.right - r.left, r.bottom - r.top
        if bw < 16 or bh < 16:
            return None, TEXT_MINIMIERT
        img = None
        try:
            img = self._printwindow(self.hwnd, bw, bh)
        except Exception:                                            # noqa: BLE001
            img = None
        if img is None or ist_schwarz(img):
            try:
                img2 = self._mss(self.hwnd, bw, bh)
                if img is None or not ist_schwarz(img2):
                    img = img2
            except Exception:                                        # noqa: BLE001
                pass
        return img, ""


def ist_schwarz(img):
    return max(img.convert("L").resize((32, 18)).getextrema()) < 8


def quelle_oeffnen(text):
    if sys.platform != "win32":
        return KeineQuelle()
    try:
        return WindowsQuelle(text)
    except Exception as e:                                           # noqa: BLE001
        ausgabe("Fenster-Aufnahme geht nicht: %s" % type(e).__name__)
        return KeineQuelle()


# ---------------------------------------------------------------------------------------------------------- Bild
def _schrift(groesse):
    try:
        return ImageFont.load_default(size=groesse)
    except TypeError:                                                # Pillow < 10.1
        return ImageFont.load_default()


def testbild(breite, hoehe, text):
    img = Image.new("RGB", (breite, hoehe), (128, 128, 128))
    d = ImageDraw.Draw(img)
    f = _schrift(max(12, hoehe // 18))
    try:
        x0, y0, x1, y1 = d.textbbox((0, 0), text, font=f)
    except AttributeError:
        x0, y0, (x1, y1) = 0, 0, d.textsize(text, font=f)
    d.text(((breite - (x1 - x0)) // 2 - x0, (hoehe - (y1 - y0)) // 2 - y0), text, fill=(255, 255, 255), font=f)
    return img


def einpassen(img, breite, hoehe):
    """Auf breite x hoehe bringen, Seitenverhältnis bleibt (Rand schwarz) - verzerrte Bilder würden das Training stören."""
    if img.size == (breite, hoehe):
        return img
    s = min(breite / img.width, hoehe / img.height)
    nw, nh = max(1, round(img.width * s)), max(1, round(img.height * s))
    klein = img.resize((nw, nh), Image.BILINEAR)
    if (nw, nh) == (breite, hoehe):
        return klein
    out = Image.new("RGB", (breite, hoehe), (0, 0, 0))
    out.paste(klein, ((breite - nw) // 2, (hoehe - nh) // 2))
    return out


def jpeg(img):
    b = io.BytesIO()
    img.save(b, "JPEG", quality=JPEG_Q)
    return b.getvalue()


# -------------------------------------------------------------------------------------------------------- Brücke
class Bruecke:
    def __init__(self, a, quelle, pad):
        self.schluessel = a.schluessel.lower().encode("ascii")
        self.breite, self.hoehe, self.fps = a.breite, a.hoehe, a.fps
        self.quelle, self.pad = quelle, pad
        self.ende = threading.Event()
        self.bild_neu = threading.Condition()
        self.jpg, self.nr = jpeg(testbild(self.breite, self.hoehe, TEXT_KEIN_FENSTER)), 0
        self.zeiten = deque(maxlen=64)
        self.fehler = ""
        self.pakete = 0
        self.letztes = None                     # monotonic des letzten gültigen Pakets
        self.letzte_n = None
        self.aktiv = False                      # Pad nicht in Ruhe
        self.sperre = threading.Lock()

    # ---- Bild
    def bild_schleife(self):
        while not self.ende.is_set():
            t0 = time.monotonic()
            with self.sperre:
                bw, bh, fps = self.breite, self.hoehe, self.fps
            try:
                img, hinweis = self.quelle.bild()
                img = einpassen(img.convert("RGB"), bw, bh) if img is not None else testbild(bw, bh, hinweis or TEXT_KEIN_FENSTER)
                daten = jpeg(img)
                with self.bild_neu:
                    self.jpg, self.nr = daten, self.nr + 1
                    self.zeiten.append(time.monotonic())
                    self.bild_neu.notify_all()
            except Exception as e:                                   # noqa: BLE001 - nie stehen bleiben
                self.fehler = "Bild: %s" % type(e).__name__
            self.ende.wait(max(0.0, 1.0 / fps - (time.monotonic() - t0)))

    def gemessene_fps(self):
        with self.bild_neu:
            z = [t for t in self.zeiten if t > time.monotonic() - 2.0]
        if len(z) < 2:
            return 0.0
        return round((len(z) - 1) / (z[-1] - z[0]), 1) if z[-1] > z[0] else 0.0

    def status(self):
        with self.sperre:
            letztes = -1 if self.letztes is None else int((time.monotonic() - self.letztes) * 1000)
            return {"v": 1, "ok": True, "fenster": bool(self.quelle.fenster), "fps": self.gemessene_fps(),
                    "bild": [self.breite, self.hoehe],
                    "steuer": {"pakete": self.pakete, "letztes_ms": letztes, "pad": self.pad.status},
                    "fehler": self.fehler}

    def einstellungen(self, d):
        if not isinstance(d, dict):
            return "JSON-Objekt erwartet"
        neu = {}
        for k in ("breite", "hoehe", "fps"):
            if k in d:
                v = d[k]
                if isinstance(v, bool) or not isinstance(v, (int, float)) or v != int(v):
                    return "%s: ganze Zahl erwartet" % k
                lo, hi = GRENZEN[k]
                if not lo <= int(v) <= hi:
                    return "%s: erlaubt %d bis %d" % (k, lo, hi)
                neu[k] = int(v)
        with self.sperre:
            self.breite = neu.get("breite", self.breite)
            self.hoehe = neu.get("hoehe", self.hoehe)
            self.fps = neu.get("fps", self.fps)
        ausgabe("Einstellungen: %d x %d, %d fps" % (self.breite, self.hoehe, self.fps))
        return ""

    # ---- Steuerung
    def paket(self, daten):
        """Ein UDP-Paket prüfen und anwenden. True = gültig."""
        if len(daten) >= MAX_PAKET:
            return False
        try:
            p = json.loads(daten.decode("utf-8"))
        except (UnicodeDecodeError, ValueError):
            return False
        if not isinstance(p, dict) or p.get("v") != 1:
            return False
        k = p.get("k")
        if not isinstance(k, str) or not hmac.compare_digest(k.lower().encode("utf-8", "replace"), self.schluessel):
            return False
        n = p.get("n")
        if isinstance(n, bool) or not isinstance(n, int):
            return False
        z = {}
        for f, lo in (("lx", -1.0), ("ly", -1.0), ("rx", -1.0), ("ry", -1.0), ("l2", 0.0), ("r2", 0.0)):
            v = p.get(f, 0)
            if isinstance(v, bool) or not isinstance(v, (int, float)) or not math.isfinite(v):
                return False
            z[f] = max(lo, min(1.0, float(v)))
        b = p.get("b", 0)
        if isinstance(b, bool) or not isinstance(b, int) or b < 0:
            return False
        z["b"] = b & 0xFFFF
        with self.sperre:
            if self.letzte_n is not None and n <= self.letzte_n:
                return False                                         # alte oder doppelte Nummer
            self.letzte_n = n
            self.pakete += 1
            self.letztes = time.monotonic()
            self.aktiv = True
        self._pad(ds4_bericht(z))
        return True

    def _pad(self, bericht):
        try:
            self.pad.senden(bericht)
        except Exception as e:                                       # noqa: BLE001
            self.fehler = "Controller: %s" % type(e).__name__

    def ruhe_pruefen(self):
        with self.sperre:
            faellig = self.aktiv and (self.letztes is None or time.monotonic() - self.letztes > RUHE_S)
            if faellig:
                self.aktiv = False
        if faellig:
            self._pad(ds4_bericht(RUHE))

    def steuer_schleife(self, sock):
        sock.settimeout(0.05)
        while not self.ende.is_set():
            try:
                daten, _ = sock.recvfrom(4096)
                self.paket(daten)
            except socket.timeout:
                pass
            except OSError:                                          # Windows: ICMP «Port nicht erreichbar» o. ä.
                if self.ende.is_set():
                    break
            self.ruhe_pruefen()


def handler_fuer(br, port):
    erlaubt = {"127.0.0.1", "127.0.0.1:%d" % port, "localhost", "localhost:%d" % port}

    class H(BaseHTTPRequestHandler):
        server_version = "PS5-Bruecke/" + VERSION
        sys_version = ""
        protocol_version = "HTTP/1.1"

        def log_message(self, *a):                                   # kein Protokoll (stderr fehlt ohne Konsole)
            pass

        def _antwort(self, code, typ, daten):
            self.send_response(code)
            self.send_header("Content-Type", typ)
            self.send_header("Content-Length", str(len(daten)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(daten)

        def _json(self, code, d):
            self._antwort(code, "application/json; charset=utf-8", json.dumps(d, ensure_ascii=False).encode("utf-8"))

        def _fremd(self):
            """Nur der Simulator auf demselben Rechner: falscher Host (DNS-Rebinding) oder ein Browser (Origin) -> 403."""
            if self.headers.get("Host", "127.0.0.1") not in erlaubt or self.headers.get("Origin") is not None:
                self._json(403, {"ok": False, "fehler": "nur 127.0.0.1"})
                return True
            return False

        def do_GET(self):
            if self._fremd():
                return
            pfad = self.path.split("?", 1)[0]
            if pfad == "/status":
                self._json(200, br.status())
            elif pfad == "/frame.jpg":
                with br.bild_neu:
                    daten = br.jpg
                self._antwort(200, "image/jpeg", daten)
            elif pfad == "/stream.mjpg":
                self._stream()
            else:
                self._json(404, {"ok": False, "fehler": "unbekannt"})

        def _stream(self):
            self.close_connection = True
            self.send_response(200)
            self.send_header("Content-Type", "multipart/x-mixed-replace; boundary=ps5bild")
            self.send_header("Cache-Control", "no-store")
            self.send_header("Connection", "close")
            self.end_headers()
            letzte = -1
            try:
                while not br.ende.is_set():
                    with br.bild_neu:
                        if br.nr == letzte:
                            br.bild_neu.wait(1.0)
                        if br.nr == letzte:
                            continue
                        daten, letzte = br.jpg, br.nr
                    self.wfile.write(b"--ps5bild\r\nContent-Type: image/jpeg\r\nContent-Length: %d\r\n\r\n" % len(daten))
                    self.wfile.write(daten)
                    self.wfile.write(b"\r\n")
                    self.wfile.flush()
            except (BrokenPipeError, ConnectionResetError, ConnectionAbortedError, OSError):
                pass

        def do_POST(self):
            if self._fremd():
                return
            try:
                n = int(self.headers.get("Content-Length") or 0)
            except ValueError:
                n = -1
            if not 0 <= n <= 4096:
                self._json(400, {"ok": False, "fehler": "Länge"})
                return
            roh = self.rfile.read(n) if n else b""
            pfad = self.path.split("?", 1)[0]
            if pfad == "/einstellungen":
                try:
                    d = json.loads(roh.decode("utf-8") or "{}")
                except (UnicodeDecodeError, ValueError):
                    self._json(400, {"ok": False, "fehler": "kein JSON"})
                    return
                f = br.einstellungen(d)
                if f:
                    self._json(400, {"ok": False, "fehler": f})
                else:
                    s = br.status()
                    self._json(200, {"ok": True, "bild": s["bild"], "fps_soll": br.fps})
            elif pfad == "/ende":
                self._json(200, {"ok": True})
                br.ende.set()
                threading.Thread(target=self.server.shutdown, daemon=True).start()
            else:
                self._json(404, {"ok": False, "fehler": "unbekannt"})

    return H


class Server(ThreadingHTTPServer):
    daemon_threads = True
    allow_reuse_address = os.name != "nt"        # Windows: SO_REUSEADDR liesse einen zweiten Prozess auf denselben Port

    def server_bind(self):
        if os.name == "nt" and hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
            self.socket.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
        super().server_bind()


def _alte_beenden(port):
    """Port belegt: wahrscheinlich eine übrig gebliebene Brücke (Simulator abgestürzt) -> um /ende bitten."""
    try:
        rq = urllib.request.Request("http://127.0.0.1:%d/ende" % port, data=b"", method="POST")
        with urllib.request.build_opener(urllib.request.ProxyHandler({})).open(rq, timeout=1.5) as r:
            r.read()
        return True
    except Exception:                                                # noqa: BLE001
        return False


def _binden(port_bild, port_steuer, br):
    frist = time.monotonic() + 4.0
    gefragt = False
    while True:
        try:
            srv = Server(("127.0.0.1", port_bild), handler_fuer(br, port_bild))
        except OSError:
            if time.monotonic() > frist:
                raise
            if not gefragt:
                gefragt = _alte_beenden(port_bild) or True
            time.sleep(0.3)
            continue
        try:
            u = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
            if os.name == "nt" and hasattr(socket, "SO_EXCLUSIVEADDRUSE"):
                u.setsockopt(socket.SOL_SOCKET, socket.SO_EXCLUSIVEADDRUSE, 1)
            u.bind(("0.0.0.0", port_steuer))                       # Steuerung kommt über das LAN vom Pi
            return srv, u
        except OSError:
            srv.server_close()
            try:
                u.close()
            except Exception:                                        # noqa: BLE001
                pass
            if time.monotonic() > frist:
                raise
            time.sleep(0.3)


def _hex16(s):
    if len(s) != 16 or any(ch not in "0123456789abcdefABCDEF" for ch in s):
        raise argparse.ArgumentTypeError("16 Hex-Zeichen erwartet")  # Schlüssel nie ausgeben
    return s


def argumente(argv):
    ap = argparse.ArgumentParser(prog="ps5_bruecke", description="PS5-Brücke: chiaki-ng-Bild -> JPEG, Steuerpakete -> virtueller DS4")
    ap.add_argument("--port-bild", type=int, default=8772)
    ap.add_argument("--port-steuer", type=int, default=8771)
    ap.add_argument("--schluessel", type=_hex16, required=True)
    ap.add_argument("--breite", type=int, default=1280)
    ap.add_argument("--hoehe", type=int, default=720)
    ap.add_argument("--fps", type=int, default=10)
    ap.add_argument("--fenster", default="chiaki")
    ap.add_argument("--version", action="version", version="PS5-Brücke " + VERSION)
    a = ap.parse_args(argv)
    for k in ("breite", "hoehe", "fps"):
        lo, hi = GRENZEN[k]
        if not lo <= getattr(a, k) <= hi:
            ap.error("--%s: erlaubt %d bis %d" % (k, lo, hi))
    if not a.fenster.strip():
        ap.error("--fenster leer")
    return a


def main(argv=None, quelle=None, pad=None, bereit=None):
    """quelle / pad: Attrappen für Tests (sonst Windows-Aufnahme bzw. ViGEmBus). bereit: Event, gesetzt sobald die Ports offen sind."""
    a = argumente(sys.argv[1:] if argv is None else argv)
    quelle = quelle if quelle is not None else quelle_oeffnen(a.fenster)
    br = Bruecke(a, quelle, KeinPad())
    try:
        srv, u = _binden(a.port_bild, a.port_steuer, br)
    except OSError as e:
        ausgabe("Port %d / %d belegt: %s" % (a.port_bild, a.port_steuer, e))
        return 3
    br.pad = pad if pad is not None else pad_oeffnen()
    br._pad(ds4_bericht(RUHE))
    ausgabe("PS5-Brücke %s: Bild http://127.0.0.1:%d · Steuerung UDP %d · %d x %d, %d fps · Controller %s"
            % (VERSION, a.port_bild, a.port_steuer, a.breite, a.hoehe, a.fps, br.pad.status))
    t_bild = threading.Thread(target=br.bild_schleife, name="bild", daemon=True)
    t_steuer = threading.Thread(target=br.steuer_schleife, args=(u,), name="steuer", daemon=True)
    t_bild.start()
    t_steuer.start()
    if bereit is not None:
        bereit.set()
    try:
        srv.serve_forever(poll_interval=0.2)
    except KeyboardInterrupt:
        pass
    finally:
        br.ende.set()
        with br.bild_neu:
            br.bild_neu.notify_all()
        t_steuer.join(2.0)
        t_bild.join(2.0)
        try:
            br.pad.senden(ds4_bericht(RUHE))
        except Exception:                                            # noqa: BLE001
            pass
        br.pad.freigeben()
        srv.server_close()
        u.close()
        ausgabe("PS5-Brücke beendet")
    return 0


if __name__ == "__main__":
    sys.exit(main())
