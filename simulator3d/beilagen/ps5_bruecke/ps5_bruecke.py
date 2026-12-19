#!/usr/bin/env python3
"""PS5-Brücke (Beilage des Simulators, läuft auf dem Windows-Laptop des Besitzers, als ps5_bruecke.exe gebaut;
ab 1.1.0 auch auf Linux, z. B. dem HP, als ps5_bruecke.x86_64 gebaut - gleiche Schnittstelle).

Vertrag: docs/PS5_Bruecke_Schnittstelle.md (Abschnitte 1 und 2).

  ps5_bruecke.exe --port-bild 8772 --port-steuer 8771 --schluessel <16 hex> --breite 1280 --hoehe 720 --fps 10 --fenster "chiaki"

Bild:      Fenster von chiaki-ng (Titel oder Programmname enthält --fenster) aufnehmen -> auf breite x hoehe bringen
           (Seitenverhältnis bleibt, Rand schwarz) -> JPEG Qualität 80, im fps-Takt. Ohne Fenster: graues Testbild.
HTTP:      nur 127.0.0.1:<port-bild>: GET /status, /frame.jpg, /stream.mjpg; POST /einstellungen, /ende.
Steuerung: UDP <port-steuer> (LAN, von MoveEye): Schlüssel + steigende Nummer -> virtueller DualShock 4 (ViGEmBus über
           das Paket «vgamepad»). 500 ms ohne gültiges Paket -> Ruhe (Sticks Mitte, nichts gedrückt).

Linux (Sim 3.110.0, Besitzer 20.12.2026 «gleiche Funktionen wie Windows»):
  Bild      X11: Fenster über python-xlib (sonst xdotool) suchen, Inhalt mit XGetImage, sonst mss (Bildschirm-Rechteck).
            Wayland: zuerst ein chiaki-Fenster über XWayland (X11), sonst xdg-desktop-portal ScreenCast + PipeWire
            (GStreamer pipewiresrc über python3-gi des Systems, in einem Hilfsprozess) - der Desktop fragt einmal nach der
            Freigabe. Geht das nicht: Testbild und Grund in /status "fehler", kein Absturz.
  Pad       /dev/uinput (ohne Zusatzpaket, ioctl): «Sony Interactive Entertainment Wireless Controller» (054c:09cc, USB),
            Tasten / Achsen wie der Kernel-Treiber hid-sony -> SDL (chiaki-ng) erkennt einen PS4-Controller.
            Ohne Rechte: "pad":"kein_uinput" (udev-Regel 60-moveeye-ps5-bruecke.rules, siehe LIESMICH), Brücke läuft weiter.

Die Plattform-Teile (Fenster aufnehmen, virtueller Controller) stecken hinter zwei kleinen Schnittstellen (Quelle, Pad),
damit alles auf Linux mit Attrappen testbar ist (werkzeuge/ps5_bruecke_test.py). Der Schlüssel erscheint nie in einer
Ausgabe, einem Protokoll oder einer Datei.
"""

import argparse
import hmac
import struct
import subprocess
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

VERSION = "1.1.0"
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
    """Schnittstelle virtueller Controller. status: "ok" | "kein_vigem" | "kein_uinput" (Linux) | "aus"."""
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
    if sys.platform.startswith("linux"):
        return linux_pad_oeffnen()
    if sys.platform != "win32":
        return KeinPad()
    try:
        return VigemPad()
    except Exception as e:               # noqa: BLE001 - ImportError, OSError (DLL), RuntimeError (Bus fehlt)
        ausgabe("Kein virtueller Controller (ViGEmBus fehlt?): %s" % type(e).__name__)
        return KeinPad()


# ---------------------------------------------------------------------------------------------------- Bildquelle
class Quelle:
    """Schnittstelle Fenster-Aufnahme. bild() -> (PIL.Image | None, Hinweistext); fenster = Fenster gefunden.
    fehler: Grund, warum die Aufnahme gar nicht gehen kann (Linux, z. B. Wayland ohne Freigabe) -> /status "fehler"."""
    fenster = False
    fehler = ""

    def bild(self):
        return None, TEXT_KEIN_FENSTER

    def fps_setzen(self, fps):
        pass

    def schliessen(self):
        pass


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


def quelle_oeffnen(text, fps=10):
    if sys.platform.startswith("linux"):
        return linux_quelle(text, os.environ, fps)
    if sys.platform != "win32":
        return KeineQuelle()
    try:
        return WindowsQuelle(text)
    except Exception as e:                                           # noqa: BLE001
        ausgabe("Fenster-Aufnahme geht nicht: %s" % type(e).__name__)
        return KeineQuelle()


# ------------------------------------------------------------------------------------------ Linux: Pad über uinput
# Codes aus linux/input-event-codes.h. Belegung wie der Kernel-Treiber hid-sony / hid-playstation für den DS4: so passt die
# eingebaute SDL-Zuordnung «PS4 Controller» (a:b0 b:b1 x:b3 y:b2 … lefttrigger:a2 righttrigger:a5), die chiaki-ng nutzt.
EV_SYN, EV_KEY, EV_ABS = 0x00, 0x01, 0x03
SYN_REPORT = 0
BTN_SOUTH, BTN_EAST, BTN_NORTH, BTN_WEST = 0x130, 0x131, 0x133, 0x134
BTN_TL, BTN_TR, BTN_TL2, BTN_TR2 = 0x136, 0x137, 0x138, 0x139
BTN_SELECT, BTN_START, BTN_MODE, BTN_THUMBL, BTN_THUMBR = 0x13a, 0x13b, 0x13c, 0x13d, 0x13e
BTN_TOUCHPAD = 0x2c0               # BTN_TRIGGER_HAPPY1: Touchpad-Klick (SDL-Zuordnung kennt ihn nicht ab Werk, siehe LIESMICH)
ABS_X, ABS_Y, ABS_Z, ABS_RX, ABS_RY, ABS_RZ, ABS_HAT0X, ABS_HAT0Y = 0x00, 0x01, 0x02, 0x03, 0x04, 0x05, 0x10, 0x11
UINPUT_TASTE = ((DS4_TASTE[0], BTN_SOUTH),     # ✕
                (DS4_TASTE[1], BTN_EAST),      # ○
                (DS4_TASTE[2], BTN_WEST),      # □
                (DS4_TASTE[3], BTN_NORTH),     # △
                (DS4_TASTE[4], BTN_TL),        # L1
                (DS4_TASTE[5], BTN_TR),        # R1
                (DS4_L2, BTN_TL2),             # L2 digital
                (DS4_R2, BTN_TR2),             # R2 digital
                (DS4_TASTE[8], BTN_SELECT),    # Create / Share
                (DS4_TASTE[9], BTN_START),     # Options
                (DS4_TASTE[6], BTN_THUMBL),    # L3
                (DS4_TASTE[7], BTN_THUMBR))    # R3
UINPUT_SPEZIAL = ((DS4_SPEZIAL[10], BTN_MODE), (DS4_SPEZIAL[11], BTN_TOUCHPAD))
UINPUT_TASTEN = tuple(c for _, c in UINPUT_TASTE) + tuple(c for _, c in UINPUT_SPEZIAL)
# Achse -> (min, max): Sticks und Trigger 0..255 wie der DS4 (128 Mitte, Y 0 = oben), Steuerkreuz -1..1
UINPUT_ACHSEN = {ABS_X: (0, 255), ABS_Y: (0, 255), ABS_Z: (0, 255), ABS_RX: (0, 255), ABS_RY: (0, 255), ABS_RZ: (0, 255),
                 ABS_HAT0X: (-1, 1), ABS_HAT0Y: (-1, 1)}
UINPUT_NAME = "Sony Interactive Entertainment Wireless Controller"
UINPUT_ID = (0x03, 0x054c, 0x09cc, 0x8111)      # BUS_USB, Sony, DualShock 4 (2. Generation), Version wie hid-sony über USB
HAT = {v: k for k, v in DPAD.items()}           # DS4-Richtung 0..8 -> (x, y) des Steuerkreuzes (y -1 = oben)
# ioctl-Nummern (linux/uinput.h): _IOW('U', 100/101/103, int), _IO('U', 1/2)
UI_SET_EVBIT, UI_SET_KEYBIT, UI_SET_ABSBIT = 0x40045564, 0x40045565, 0x40045567
UI_DEV_CREATE, UI_DEV_DESTROY = 0x5501, 0x5502
EREIGNIS = struct.Struct("@llHHi")              # struct input_event (timeval, type, code, value); Zeit füllt der Kernel


def uinput_ereignisse(r):
    """DS4-Bericht (ds4_bericht) -> Liste (Typ, Code, Wert) für uinput, mit SYN_REPORT am Schluss. Rein rechnerisch."""
    ev = []
    for maske, code in UINPUT_TASTE:
        ev.append((EV_KEY, code, 1 if r["tasten"] & maske else 0))
    for maske, code in UINPUT_SPEZIAL:
        ev.append((EV_KEY, code, 1 if r["spezial"] & maske else 0))
    hx, hy = HAT.get(r["dpad"], (0, 0))
    ev += [(EV_ABS, ABS_X, r["lx"]), (EV_ABS, ABS_Y, r["ly"]), (EV_ABS, ABS_RX, r["rx"]), (EV_ABS, ABS_RY, r["ry"]),
           (EV_ABS, ABS_Z, r["l2"]), (EV_ABS, ABS_RZ, r["r2"]), (EV_ABS, ABS_HAT0X, hx), (EV_ABS, ABS_HAT0Y, hy),
           (EV_SYN, SYN_REPORT, 0)]
    return ev


def uinput_geraet_daten():
    """struct uinput_user_dev (alte, überall vorhandene Art, ein write vor UI_DEV_CREATE): Name, Kennung, Achsenbereiche."""
    amax, amin = [0] * 64, [0] * 64
    for code, (lo, hi) in UINPUT_ACHSEN.items():
        amin[code], amax[code] = lo, hi
    return struct.pack("=80sHHHHi64i64i64i64i", UINPUT_NAME.encode("ascii"), *UINPUT_ID, 0, *amax, *amin, *([0] * 64), *([0] * 64))


class UinputDatei:
    """/dev/uinput (echt). Tests geben statt dessen eine Attrappe mit ioctl / write / close."""

    def __init__(self, pfad):
        import fcntl
        self._ioctl = fcntl.ioctl
        self.fd = os.open(pfad, os.O_WRONLY | os.O_NONBLOCK | getattr(os, "O_CLOEXEC", 0))

    def ioctl(self, nr, arg=0):
        self._ioctl(self.fd, nr, arg)

    def write(self, daten):
        os.write(self.fd, daten)

    def close(self):
        os.close(self.fd)


class UinputPad(Pad):
    """Virtueller PS4-Controller über /dev/uinput (Linux). Wirft OSError, wenn das Gerät fehlt oder keine Rechte da sind."""

    def __init__(self, geraet=None, pfad="/dev/uinput"):
        g = geraet if geraet is not None else UinputDatei(pfad)
        try:
            g.ioctl(UI_SET_EVBIT, EV_KEY)
            g.ioctl(UI_SET_EVBIT, EV_ABS)
            g.ioctl(UI_SET_EVBIT, EV_SYN)
            for code in UINPUT_TASTEN:
                g.ioctl(UI_SET_KEYBIT, code)
            for code in UINPUT_ACHSEN:
                g.ioctl(UI_SET_ABSBIT, code)
            g.write(uinput_geraet_daten())
            g.ioctl(UI_DEV_CREATE)
        except Exception:
            try:
                g.close()
            except Exception:                                        # noqa: BLE001
                pass
            raise
        self._g = g
        self.status = "ok"

    def senden(self, r):
        g = self._g
        if g is None:
            return
        g.write(b"".join(EREIGNIS.pack(0, 0, t, c, v) for t, c, v in uinput_ereignisse(r)))

    def freigeben(self):
        g, self._g = getattr(self, "_g", None), None
        if g is not None:
            try:
                g.write(b"".join(EREIGNIS.pack(0, 0, t, c, v) for t, c, v in uinput_ereignisse(ds4_bericht(RUHE))))
                g.ioctl(UI_DEV_DESTROY)
            except Exception:                                        # noqa: BLE001 - beim Beenden nie hängen bleiben
                pass
            try:
                g.close()
            except Exception:                                        # noqa: BLE001
                pass
        self.status = "aus"


class KeinUinput(KeinPad):
    """Linux ohne Schreibrecht auf /dev/uinput: Brücke läuft weiter, nur ohne Controller."""
    status = "kein_uinput"


def linux_pad_oeffnen():
    pfad = os.environ.get("PS5_BRUECKE_UINPUT") or "/dev/uinput"       # Tests: ein Pfad, den es nicht gibt
    try:
        return UinputPad(pfad=pfad)
    except Exception as e:                                           # noqa: BLE001 - fehlt, keine Rechte, kein uinput-Modul
        ausgabe("Kein virtueller Controller: %s auf %s - udev-Regel 60-moveeye-ps5-bruecke.rules einrichten (LIESMICH)"
                % (type(e).__name__, pfad))
        return KeinUinput()


# --------------------------------------------------------------------------------------------- Linux: Bild (X11)
TEXT_WAYLAND = "PS5: Bildschirmfreigabe (Wayland) geht nicht"
TEXT_WAYLAND_WARTEN = "PS5: warte auf die Bildschirmfreigabe"
WAYLAND_FEHLER = {
    "python": "Wayland: python3 fehlt - die Bildschirmfreigabe braucht python3 mit python3-gi",
    "gi": "Wayland: python3-gi / GStreamer fehlt (sudo apt install python3-gi gir1.2-gstreamer-1.0 gstreamer1.0-pipewire)",
    "pipewiresrc": "Wayland: GStreamer-Teil pipewiresrc fehlt (sudo apt install gstreamer1.0-pipewire)",
    "portal": "Wayland: Bildschirmfreigabe (xdg-desktop-portal ScreenCast) nicht verfügbar",
    "abgelehnt": "Wayland: Bildschirmfreigabe abgelehnt - Brücke aus und wieder an, dann erlauben",
    "keine_antwort": "Wayland: Bildschirmfreigabe nicht beantwortet",
    "stream": "Wayland: Bildschirmfreigabe abgebrochen",
    "ende": "Wayland: Bildschirmfreigabe beendet",
}


def _prog_name(pid):
    """Programmname zu einer PID (comm + Datei von exe), klein; "" wenn unbekannt."""
    teile = []
    try:
        with open("/proc/%d/comm" % pid, encoding="utf-8", errors="replace") as f:
            teile.append(f.read().strip())
    except OSError:
        pass
    try:
        teile.append(os.path.basename(os.readlink("/proc/%d/exe" % pid)))
    except OSError:
        pass
    return " ".join(teile).lower()


class _MssRegion:
    """Bildschirm-Rechteck über mss (X11), erst beim ersten Gebrauch geladen (im Bild-Faden)."""

    def __init__(self):
        self.m = None

    def grab(self, x, y, bw, bh):
        if self.m is None:
            import mss
            self.m = mss.mss()
        s = self.m.grab({"left": x, "top": y, "width": bw, "height": bh})
        return Image.frombytes("RGB", s.size, s.bgra, "raw", "BGRX")


class X11Quelle(Quelle):
    """Fenster über python-xlib suchen (WM_CLASS oder Programmname enthält den Text = Rang 2, Titel = Rang 1; sichtbare
    zuerst, dann das grösste), Inhalt mit XGetImage des Fensters; liefert das nichts (schwarz / Fehler, z. B. halb ausserhalb
    des Bildschirms), mit mss das Bildschirm-Rechteck des Fensters."""

    def __init__(self, text, anzeige=None):
        from Xlib import X, display as xdisplay
        self.X = X
        self.d = xdisplay.Display(anzeige)
        self.root = self.d.screen().root
        self.text = text.lower()
        self.atom = {n: self.d.intern_atom(n) for n in ("_NET_CLIENT_LIST", "_NET_WM_NAME", "_NET_WM_PID", "_NET_WM_STATE",
                                                         "_NET_WM_STATE_HIDDEN")}
        self.win = None
        self.gesucht = 0.0
        self.region = _MssRegion()
        self.eigene_pid = os.getpid()

    def _prop(self, w, name):
        try:
            p = w.get_full_property(self.atom[name], self.X.AnyPropertyType)
        except Exception:                                            # noqa: BLE001 - Fenster weg
            return None
        return p.value if p else None

    def _kandidaten(self):
        ids = self._prop(self.root, "_NET_CLIENT_LIST")
        if ids is not None and len(ids):
            return [self.d.create_resource_object("window", int(i)) for i in ids]
        out = []                                                     # ohne Fenstermanager: Kinder (und Enkel) der Wurzel
        for c in self.root.query_tree().children:
            out.append(c)
            try:
                out.extend(c.query_tree().children)
            except Exception:                                        # noqa: BLE001
                pass
        return out

    def _rang(self, w):
        name = self._prop(w, "_NET_WM_NAME")
        if not name:
            try:
                name = w.get_wm_name()
            except Exception:                                        # noqa: BLE001
                name = ""
        titel = (name.decode("utf-8", "replace") if isinstance(name, bytes) else str(name or "")).lower()
        try:
            klasse = " ".join(w.get_wm_class() or ()).lower()
        except Exception:                                            # noqa: BLE001
            klasse = ""
        prog = ""
        pid = self._prop(w, "_NET_WM_PID")
        if pid is not None and len(pid):
            if int(pid[0]) == self.eigene_pid:
                return 0
            prog = _prog_name(int(pid[0]))
        return 2 if (self.text in klasse or self.text in prog) else (1 if self.text in titel else 0)

    def _suchen(self):
        treffer = []
        for w in self._kandidaten():
            try:
                rang = self._rang(w)
                if not rang:
                    continue
                a = w.get_attributes()
                if a.win_class == self.X.InputOnly:
                    continue
                g = w.get_geometry()
                treffer.append((a.map_state == self.X.IsViewable, rang, g.width * g.height, w))
            except Exception:                                        # noqa: BLE001 - Fenster ging eben zu
                continue
        treffer.sort(key=lambda t: t[:3], reverse=True)
        return treffer[0][3] if treffer else None

    def _versteckt(self, w):
        if w.get_attributes().map_state != self.X.IsViewable:
            return True
        st = self._prop(w, "_NET_WM_STATE")
        return st is not None and self.atom["_NET_WM_STATE_HIDDEN"] in list(st)

    def bild(self):
        jetzt = time.monotonic()
        if self.win is not None:
            try:
                self.win.get_geometry()
            except Exception:                                        # noqa: BLE001 - Fenster zu
                self.win = None
        if self.win is None and jetzt - self.gesucht > 2.0:          # höchstens alle 2 s neu suchen
            self.gesucht = jetzt
            self.win = self._suchen()
        self.fenster = self.win is not None
        if self.win is None:
            return None, TEXT_KEIN_FENSTER
        w = self.win
        try:
            if self._versteckt(w):
                return None, TEXT_MINIMIERT
            g = w.get_geometry()
        except Exception:                                            # noqa: BLE001
            self.win = None
            return None, TEXT_KEIN_FENSTER
        bw, bh = g.width, g.height
        if bw < 16 or bh < 16:
            return None, TEXT_MINIMIERT
        img = None
        try:
            r = w.get_image(0, 0, bw, bh, self.X.ZPixmap, 0xFFFFFFFF)
            if r.depth in (24, 32) and len(r.data) >= bw * bh * 4:
                img = Image.frombuffer("RGB", (bw, bh), bytes(r.data[:bw * bh * 4]), "raw", "BGRX", 0, 1)
        except Exception:                                            # noqa: BLE001
            img = None
        if img is None or ist_schwarz(img):
            try:
                p = self.root.translate_coords(w, 0, 0)
                img2 = self.region.grab(p.x, p.y, bw, bh)
                if img is None or not ist_schwarz(img2):
                    img = img2
            except Exception:                                        # noqa: BLE001
                pass
        return img, ""

    def schliessen(self):
        try:
            self.d.close()
        except Exception:                                            # noqa: BLE001
            pass


def _lauf(argv, timeout=3.0):
    try:
        return subprocess.run(argv, capture_output=True, text=True, timeout=timeout).stdout
    except (OSError, subprocess.SubprocessError):
        return ""


class XdotoolQuelle(Quelle):
    """Ohne python-xlib (z. B. python3 ps5_bruecke.py ohne Pakete): Fenster mit xdotool suchen, Bild mit mss."""

    def __init__(self, text, lauf=None):
        self.text = text
        self.lauf = lauf or _lauf
        self.region = _MssRegion()
        self.win = None
        self.gesucht = 0.0

    def _geometrie(self, wid):
        d = {}
        for z in self.lauf(["xdotool", "getwindowgeometry", "--shell", wid]).splitlines():
            k, _, v = z.partition("=")
            if k in ("X", "Y", "WIDTH", "HEIGHT") and v.strip().lstrip("-").isdigit():
                d[k] = int(v)
        return (d["X"], d["Y"], d["WIDTH"], d["HEIGHT"]) if len(d) == 4 else None

    def _suchen(self):
        import re
        muster = re.escape(self.text)
        treffer = []
        for rang, art in ((2, "--class"), (2, "--classname"), (1, "--name")):
            for wid in self.lauf(["xdotool", "search", "--onlyvisible", art, muster]).split():
                if wid.isdigit():
                    g = self._geometrie(wid)
                    if g:
                        treffer.append((rang, g[2] * g[3], wid))
        treffer.sort(reverse=True)
        return treffer[0][2] if treffer else None

    def bild(self):
        jetzt = time.monotonic()
        g = self._geometrie(self.win) if self.win else None
        if g is None:
            self.win = None
            if jetzt - self.gesucht > 2.0:
                self.gesucht = jetzt
                self.win = self._suchen()
                g = self._geometrie(self.win) if self.win else None
        self.fenster = self.win is not None
        if g is None:
            return None, TEXT_KEIN_FENSTER
        x, y, bw, bh = g
        if bw < 16 or bh < 16:
            return None, TEXT_MINIMIERT
        try:
            return self.region.grab(x, y, bw, bh), ""
        except Exception:                                            # noqa: BLE001
            return None, TEXT_KEIN_FENSTER


# ------------------------------------------------------------------------------- Linux: Bild (Wayland, Portal)
# Hilfsprozess mit dem python3 des Systems (dort liegen python3-gi und GStreamer; die gebaute Brücke bringt sie nicht mit).
# Protokoll auf stdout: b"M" + Länge (>I) + Text  ("ok" | "token:<t>" | "fehler:<grund>")
#                       b"F" + Breite, Höhe (>II) + Breite*Höhe*4 Bytes BGRx
# stdin: erste Zeile = Wiederherstellungs-Token (leer = keiner), danach "fps N"; stdin zu = Brücke weg -> Ende.
HELFER_WAYLAND = r'''
import os, struct, sys, threading, time
def m(t):
    b = t.encode("utf-8")
    sys.stdout.buffer.write(b"M" + struct.pack(">I", len(b)) + b)
    sys.stdout.buffer.flush()
token = sys.stdin.readline().strip()
fps = [10.0]
ende = threading.Event()
def lesen():
    for z in sys.stdin:
        if z.startswith("fps "):
            try:
                fps[0] = max(1.0, min(60.0, float(z.split()[1])))
            except ValueError:
                pass
    ende.set()
try:
    fps[0] = max(1.0, min(60.0, float(sys.argv[1])))
except (IndexError, ValueError):
    pass
try:
    import gi
    gi.require_version("Gst", "1.0")
    from gi.repository import GLib, Gio, Gst
except Exception:
    m("fehler:gi"); sys.exit(2)
Gst.init(None)
if Gst.ElementFactory.find("pipewiresrc") is None or Gst.ElementFactory.find("appsink") is None:
    m("fehler:pipewiresrc"); sys.exit(2)
try:
    bus = Gio.bus_get_sync(Gio.BusType.SESSION, None)
except Exception:
    m("fehler:portal"); sys.exit(2)
PN, PP, SC = "org.freedesktop.portal.Desktop", "/org/freedesktop/portal/desktop", "org.freedesktop.portal.ScreenCast"
sender = bus.get_unique_name()[1:].replace(".", "_")
loop = GLib.MainLoop()
nr = [0]
def eig(name):
    try:
        r = bus.call_sync(PN, PP, "org.freedesktop.DBus.Properties", "Get", GLib.Variant("(ss)", (SC, name)),
                          GLib.VariantType("(v)"), Gio.DBusCallFlags.NONE, 5000, None)
        return r.unpack()[0]
    except Exception:
        return None
def anfrage(methode, sig, vorne, opt):
    nr[0] += 1
    t = "moveeye%d_%d" % (os.getpid(), nr[0])
    opt = dict(opt); opt["handle_token"] = GLib.Variant("s", t)
    pfad = "/org/freedesktop/portal/desktop/request/%s/%s" % (sender, t)
    erg = {}
    def antwort(_c, _s, _p, _i, _n, par):
        erg["code"], erg["daten"] = par.unpack()
        loop.quit()
    def zeit():
        erg.setdefault("code", 3); loop.quit(); return False
    sid = bus.signal_subscribe(PN, "org.freedesktop.portal.Request", "Response", pfad, None, Gio.DBusSignalFlags.NONE, antwort)
    tid = GLib.timeout_add_seconds(300, zeit)
    try:
        bus.call_sync(PN, PP, SC, methode, GLib.Variant(sig, tuple(vorne) + (opt,)), None, Gio.DBusCallFlags.NONE, 30000, None)
        if "code" not in erg:
            loop.run()
    finally:
        bus.signal_unsubscribe(sid)
        if erg.get("code") != 3:
            GLib.source_remove(tid)
    return erg.get("code", 2), erg.get("daten") or {}
version = eig("version")
if version is None:
    m("fehler:portal"); sys.exit(2)
arten = eig("AvailableSourceTypes") or 1
zeiger = eig("AvailableCursorModes") or 0
try:
    c, d = anfrage("CreateSession", "(a{sv})", (), {"session_handle_token": GLib.Variant("s", "moveeyes%d" % os.getpid())})
    if c != 0:
        m("fehler:" + ("abgelehnt" if c == 1 else "portal")); sys.exit(2)
    sitzung = d["session_handle"]
    o = {"types": GLib.Variant("u", 2 if arten & 2 else 1), "multiple": GLib.Variant("b", False)}
    if zeiger & 1:
        o["cursor_mode"] = GLib.Variant("u", 1)
    if version >= 4:
        o["persist_mode"] = GLib.Variant("u", 2)
        if token:
            o["restore_token"] = GLib.Variant("s", token)
    c, d = anfrage("SelectSources", "(oa{sv})", (sitzung,), o)
    if c != 0:
        m("fehler:" + ("abgelehnt" if c == 1 else "portal")); sys.exit(2)
    c, d = anfrage("Start", "(osa{sv})", (sitzung, ""), {})
    if c != 0:
        m("fehler:" + {1: "abgelehnt", 3: "keine_antwort"}.get(c, "portal")); sys.exit(2)
    stroeme = d.get("streams") or []
    if not stroeme:
        m("fehler:abgelehnt"); sys.exit(2)
    knoten = int(stroeme[0][0])
    if d.get("restore_token"):
        m("token:" + d["restore_token"])
    r, fdl = bus.call_with_unix_fd_list_sync(PN, PP, SC, "OpenPipeWireRemote", GLib.Variant("(oa{sv})", (sitzung, {})),
                                             GLib.VariantType("(h)"), Gio.DBusCallFlags.NONE, 30000, None, None)
    fd = fdl.get(r.unpack()[0])
except Exception:
    m("fehler:portal"); sys.exit(2)
pipe = Gst.parse_launch("pipewiresrc fd=%d path=%d always-copy=true ! videoconvert ! video/x-raw,format=BGRx ! "
                        "appsink name=s max-buffers=1 drop=true sync=false" % (fd, knoten))
pipe.set_state(Gst.State.PLAYING)
s = pipe.get_by_name("s")
gbus = pipe.get_bus()
threading.Thread(target=lesen, daemon=True).start()
m("ok")
try:
    while not ende.is_set():
        t0 = time.monotonic()
        f = gbus.pop_filtered(Gst.MessageType.ERROR | Gst.MessageType.EOS)
        if f is not None:
            m("fehler:stream"); break
        smp = s.emit("try-pull-sample", int(1e9 / fps[0]))
        if smp is not None:
            st = smp.get_caps().get_structure(0)
            w, h = st.get_value("width"), st.get_value("height")
            buf = smp.get_buffer()
            ok, info = buf.map(Gst.MapFlags.READ)
            if ok:
                try:
                    daten = bytes(info.data)
                finally:
                    buf.unmap(info)
                schritt = len(daten) // h if h else 0
                if w > 0 and h > 0 and schritt >= w * 4:
                    if schritt != w * 4:
                        daten = b"".join(daten[i * schritt:i * schritt + w * 4] for i in range(h))
                    sys.stdout.buffer.write(b"F" + struct.pack(">II", w, h) + daten[:w * h * 4])
                    sys.stdout.buffer.flush()
        ende.wait(max(0.0, 1.0 / fps[0] - (time.monotonic() - t0)))
except (BrokenPipeError, OSError):
    pass
finally:
    pipe.set_state(Gst.State.NULL)
    try:
        bus.call_sync(PN, sitzung, "org.freedesktop.portal.Session", "Close", None, None, Gio.DBusCallFlags.NONE, 2000, None)
    except Exception:
        pass
'''


def _system_python():
    """python3 des Systems für den Hilfsprozess (dort liegt python3-gi). PS5_BRUECKE_PYTHON = anderer Pfad (Tests, HP)."""
    p = os.environ.get("PS5_BRUECKE_PYTHON")
    if p:
        return p if os.path.isfile(p) and os.access(p, os.X_OK) else None
    for k in ("/usr/bin/python3", "/bin/python3"):
        if os.path.isfile(k) and os.access(k, os.X_OK):
            return k
    import shutil
    return shutil.which("python3")


def _env_system():
    """Umgebung ohne die Pfade der gebauten Brücke (PyInstaller setzt LD_LIBRARY_PATH auf die eigenen Bibliotheken)."""
    env = dict(os.environ)
    if getattr(sys, "frozen", False):
        alt = env.get("LD_LIBRARY_PATH_ORIG")
        if alt is not None:
            env["LD_LIBRARY_PATH"] = alt
        else:
            env.pop("LD_LIBRARY_PATH", None)
    for k in ("PYTHONHOME", "PYTHONPATH"):
        env.pop(k, None)
    return env


def _token_datei():
    basis = os.environ.get("XDG_CONFIG_HOME") or os.path.join(os.path.expanduser("~"), ".config")
    return os.path.join(basis, "motionwatch", "ps5_bruecke_freigabe.token")


class PortalQuelle(Quelle):
    """Wayland: Bildschirmfreigabe über xdg-desktop-portal ScreenCast + PipeWire (Hilfsprozess HELFER_WAYLAND). Der Desktop
    fragt einmal, welches Fenster (chiaki-ng) geteilt wird; kann das Portal sich die Wahl merken (Version >= 4), liegt ein
    Token in ~/.config/motionwatch/ (kein Geheimnis der Brücke, nur «dieselbe Freigabe wieder»). Geht etwas nicht:
    fehler = Grund, bild() -> Testbild, nie ein Absturz. Nach einem Fehler kein neuer Versuch (keine Dauer-Fragen):
    Brücke aus und wieder an."""

    def __init__(self, fps=10, python=None, code=HELFER_WAYLAND):
        self.fps = fps
        self.python = python
        self.code = code
        self.p = None
        self.gestartet = False
        self.sperre = threading.Lock()
        self.roh = None                      # (Breite, Höhe, BGRx-Bytes) des neuesten Bildes
        self.ok = False

    def _start(self):
        self.gestartet = True
        py = self.python or _system_python()
        if not py:
            self.fehler = WAYLAND_FEHLER["python"]
            return
        token = ""
        try:
            with open(_token_datei(), encoding="utf-8") as f:
                token = f.read().strip()[:512]
        except OSError:
            pass
        try:
            self.p = subprocess.Popen([py, "-I", "-c", self.code, str(self.fps)], stdin=subprocess.PIPE,
                                      stdout=subprocess.PIPE, stderr=subprocess.DEVNULL, env=_env_system())
            self.p.stdin.write((token + "\n").encode("utf-8"))
            self.p.stdin.flush()
        except (OSError, ValueError):
            self.fehler = WAYLAND_FEHLER["python"]
            self.p = None
            return
        threading.Thread(target=self._lesen, name="wayland", daemon=True).start()

    def _genau(self, r, n):
        b = b""
        while len(b) < n:
            st = r.read(n - len(b))
            if not st:
                return None
            b += st
        return b

    def _lesen(self):
        r = self.p.stdout
        grund = "ende"
        while True:
            art = r.read(1)
            if art == b"M":
                k = self._genau(r, 4)
                t = self._genau(r, struct.unpack(">I", k)[0]) if k and struct.unpack(">I", k)[0] <= 4096 else None
                if t is None:
                    break
                text = t.decode("utf-8", "replace")
                if text == "ok":
                    self.ok, self.fehler = True, ""
                elif text.startswith("token:"):
                    self._token_speichern(text[6:])
                elif text.startswith("fehler:"):
                    grund = text[7:]
                    self.fehler = WAYLAND_FEHLER.get(grund, WAYLAND_FEHLER["portal"])
            elif art == b"F":
                k = self._genau(r, 8)
                if k is None:
                    break
                w, h = struct.unpack(">II", k)
                if not (0 < w <= 8192 and 0 < h <= 8192):
                    break
                d = self._genau(r, w * h * 4)
                if d is None:
                    break
                with self.sperre:
                    self.roh = (w, h, d)
            else:
                break
        self.ok = False
        self.fenster = False
        if not self.fehler:
            self.fehler = WAYLAND_FEHLER.get(grund, WAYLAND_FEHLER["ende"])

    def _token_speichern(self, t):
        if not t or len(t) > 512 or any(ch.isspace() for ch in t):
            return
        p = _token_datei()
        try:
            os.makedirs(os.path.dirname(p), exist_ok=True)
            fd = os.open(p + ".neu", os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o600)
            with os.fdopen(fd, "w", encoding="utf-8") as f:
                f.write(t)
            os.replace(p + ".neu", p)
        except OSError:
            pass

    def bild(self):
        if not self.gestartet:
            self._start()
        with self.sperre:
            roh = self.roh
        if self.fehler and not self.ok:
            return None, TEXT_WAYLAND
        if roh is None:
            return None, TEXT_WAYLAND_WARTEN
        self.fenster = True
        w, h, d = roh
        return Image.frombuffer("RGB", (w, h), d, "raw", "BGRX", 0, 1), ""

    def fps_setzen(self, fps):
        self.fps = fps
        p = self.p
        if p is not None and p.poll() is None:
            try:
                p.stdin.write(b"fps %d\n" % fps)
                p.stdin.flush()
            except (OSError, ValueError):
                pass

    def schliessen(self):
        p, self.p = self.p, None
        if p is None:
            return
        try:
            p.stdin.close()                                          # Hilfsprozess endet von selbst (stdin zu)
        except (OSError, ValueError):
            pass
        try:
            p.wait(2.0)
        except subprocess.TimeoutExpired:
            p.kill()


class WaylandQuelle(Quelle):
    """Wayland: chiaki-ng läuft oft über XWayland (X11) - dann ohne Freigabe-Frage wie auf X11. Findet X11 in den ersten
    3 s kein brauchbares Bild (kein Fenster, schwarz), übernimmt die Bildschirmfreigabe (PortalQuelle) und bleibt."""

    def __init__(self, x11, portal, frist=3.0):
        self.x11, self.portal = x11, portal
        self.bis = time.monotonic() + frist
        self.mit_portal = x11 is None

    @property
    def fehler(self):
        return self.portal.fehler if self.mit_portal else ""

    def bild(self):
        if not self.mit_portal:
            try:
                img, hinweis = self.x11.bild()
            except Exception:                                        # noqa: BLE001
                img, hinweis = None, TEXT_KEIN_FENSTER
            if img is not None and not ist_schwarz(img):
                self.fenster = True
                return img, ""
            if time.monotonic() < self.bis:
                self.fenster = bool(self.x11.fenster)
                return None, hinweis
            self.mit_portal = True
            ausgabe("Wayland: kein Bild über XWayland - Bildschirmfreigabe (Portal)")
        img, hinweis = self.portal.bild()
        self.fenster = self.portal.fenster
        return img, hinweis

    def fps_setzen(self, fps):
        self.portal.fps_setzen(fps)

    def schliessen(self):
        if self.x11 is not None:
            self.x11.schliessen()
        self.portal.schliessen()


def _x11_quelle(text, env):
    """X11-Aufnahme: python-xlib, sonst xdotool + mss; None, wenn nichts davon geht."""
    try:
        return X11Quelle(text, env.get("DISPLAY"))
    except ImportError:
        pass
    except Exception as e:                                           # noqa: BLE001 - X-Server nicht erreichbar
        ausgabe("X11 nicht erreichbar: %s" % type(e).__name__)
        return None
    import shutil
    if shutil.which("xdotool"):
        return XdotoolQuelle(text)
    return None


def linux_quelle(text, env, fps=10):
    """Sitzungsart erkennen: Wayland (XDG_SESSION_TYPE=wayland, oder nur WAYLAND_DISPLAY) -> WaylandQuelle, sonst X11."""
    wayland = env.get("XDG_SESSION_TYPE", "").lower() == "wayland" or (bool(env.get("WAYLAND_DISPLAY")) and not env.get("DISPLAY"))
    x11 = _x11_quelle(text, env) if env.get("DISPLAY") else None
    if wayland:
        ausgabe("Sitzung: Wayland%s" % (" (mit XWayland)" if x11 is not None else ""))
        return WaylandQuelle(x11, PortalQuelle(fps))
    if x11 is not None:
        ausgabe("Sitzung: X11 (%s)" % ("python-xlib" if isinstance(x11, X11Quelle) else "xdotool"))
        return x11
    q = KeineQuelle()
    if not env.get("DISPLAY"):
        q.fehler = "kein Bildschirm (DISPLAY fehlt)"
    else:
        q.fehler = "X11: python-xlib und xdotool fehlen (sudo apt install python3-xlib python3-mss oder xdotool)"
    return q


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
                    "fehler": self.fehler or str(getattr(self.quelle, "fehler", "") or "")}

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
        try:
            self.quelle.fps_setzen(self.fps)
        except Exception:                                            # noqa: BLE001 - Attrappen / alte Quellen
            pass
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
    """quelle / pad: Attrappen für Tests (sonst Windows-Aufnahme bzw. ViGEmBus, auf Linux X11 / Wayland bzw. uinput). bereit: Event, gesetzt sobald die Ports offen sind."""
    a = argumente(sys.argv[1:] if argv is None else argv)
    quelle = quelle if quelle is not None else quelle_oeffnen(a.fenster, a.fps)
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
        try:
            br.quelle.schliessen()                                   # Linux / Wayland: Hilfsprozess beenden
        except Exception:                                            # noqa: BLE001
            pass
        srv.server_close()
        u.close()
        ausgabe("PS5-Brücke beendet")
    return 0


if __name__ == "__main__":
    sys.exit(main())
