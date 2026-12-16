#@ MoveEye – Teil 010: Importe, Version (APP_VERSION), Ordner für Einstellungen. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: alle (Kern)
#@ Einstieg: APP_VERSION, set_data_dir(), prepare_settings_file(), _on_sigterm(), SELFTEST_MODE
#@ Überschreibt: –
#@ Startet: _term_exit0
#@ Tests: werkzeuge/release_skript_test.py, werkzeuge/sigterm_test.py, werkzeuge/sim_manifest_test.py, werkzeuge/testversion_test.py,
#@    werkzeuge/versionen_spuren_test.py, werkzeuge/selbsttest_ordner_test.py
#@ Entscheide: Dateiname webcam_bewegung_X_Y_Z.py bleibt (Update-Muster der Geräte); Einstellungen in ~/.config/motionwatch/ bleiben erhalten
import argparse, atexit, random, functools, glob, hashlib, hmac, ipaddress, json, secrets, math, os, queue, re, shutil, signal, subprocess, sys, tempfile, threading, time, urllib.request, uuid, zipfile
from collections import deque

# 4.20.1: «systemctl stop» (SIGTERM) is a clean end with exit code 0 - also while the program is still loading (before 640
# installed its handler, Python ended by the signal: systemd showed «failed») and also when something in the shutdown fails.
# The first SIGTERM ends the program (SystemExit 0: recording finished, settings saved by the atexit hooks); a second one
# during the shutdown is ignored. The last atexit hook (registered first, runs last) leaves with 0 after a SIGTERM.
TERM_STOP = {"got": False}


def _on_sigterm(*_):
    if TERM_STOP["got"]:
        return
    TERM_STOP["got"] = True
    raise SystemExit(0)


def _term_exit0():
    if TERM_STOP["got"]:
        try:
            sys.stdout.flush(); sys.stderr.flush()
        except Exception:
            pass
        os._exit(0)


if __name__ == "__main__":
    try:
        signal.signal(signal.SIGTERM, _on_sigterm)
        atexit.register(_term_exit0)
    except (ValueError, OSError):
        pass
from datetime import datetime, timedelta

import cv2
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
APP_VERSION = "4.100.0"


def default_data_dir():
    """Settings, log and certificate live in ONE fixed folder, independent of where the script is saved:
    ~/.config/motionwatch  (with sudo: the folder of the user who called sudo). MOTIONWATCH_HOME or --config override it.
    So a new version, saved anywhere, keeps all settings."""
    env = os.environ.get("MOTIONWATCH_HOME", "").strip()
    if env:
        return os.path.abspath(os.path.expanduser(env))
    home = os.path.expanduser("~")
    if os.environ.get("SUDO_USER") and hasattr(os, "geteuid") and os.geteuid() == 0:
        try:
            import pwd
            home = pwd.getpwnam(os.environ["SUDO_USER"]).pw_dir
        except (ImportError, KeyError):
            pass
        return os.path.join(home, ".config", "motionwatch")
    return os.path.join(os.environ.get("XDG_CONFIG_HOME") or os.path.join(home, ".config"), "motionwatch")


DATA_DIR = default_data_dir()
SETTINGS_NAME = "motionwatch_settings.json"
SETTINGS_FILE = os.path.join(DATA_DIR, SETTINGS_NAME)
LOG_FILE = os.path.join(DATA_DIR, "motionwatch.log")


def set_data_dir(path):
    """Use this folder for settings / log / certificate (creates it). Falls back to the script folder if it cannot be written."""
    global DATA_DIR, SETTINGS_FILE, LOG_FILE
    path = os.path.abspath(os.path.expanduser(path))
    try:
        os.makedirs(path, exist_ok=True)
        probe = os.path.join(path, ".write_test")
        with open(probe, "w") as f:
            f.write("ok")
        os.remove(probe)
    except OSError as e:
        print(f"Settings folder {path} is not writable ({e}) - using the script folder instead")
        path = HERE
    DATA_DIR = path
    SETTINGS_FILE = os.path.join(path, SETTINGS_NAME)
    LOG_FILE = os.path.join(path, "motionwatch.log")
    _LOGDAY["d"] = ""                                    # check the (new) log file for an old day at the next line
    _DATA_DIR_SET["on"] = True
    return path


_DATA_DIR_SET = {"on": False}                            # 4.71.0: set_data_dir was called (--config, demo, the self-test)


def _selftest_args(argv):
    """4.71.0 (Phase 2, P5): started with --self-test / --make-manifest (also abbreviated like argparse allows: --self, --make-m)?"""
    for x in argv:
        k = str(x).split("=", 1)[0]
        if len(k) >= 4 and ("--self-test".startswith(k) or "--make-manifest".startswith(k)):
            return True
    return False


# 4.71.0 (Phase 2, P5): the checks run without the program - decided here from the command line, BEFORE later parts start their
# threads at the top level (they read it: «if not SELFTEST_MODE: threading.Thread(...).start()»). Only the command line of the
# started file sets it (never a setting, never 640 - that runs after all threads); a module imported by a tool keeps False.
SELFTEST_MODE = __name__ == "__main__" and _selftest_args(sys.argv[1:])


def _settings_saved_time(p):
    try:
        with open(p) as f:
            d = json.load(f)
        if not isinstance(d, dict) or not isinstance(d.get("cfg"), dict):
            return None
        return d.get("saved") or datetime.fromtimestamp(os.path.getmtime(p)).isoformat(timespec="seconds")
    except (OSError, ValueError):
        return None


def find_old_settings():
    """Settings files of older versions (next to their script). Looks in the script folder, the current folder, the home
    folder and two levels below it (e.g. ~/Downloads/v1.4/), and in the folders next to the script folder. Newest first."""
    home = os.path.expanduser("~")
    if os.environ.get("SUDO_USER"):
        try:
            import pwd
            home = pwd.getpwnam(os.environ["SUDO_USER"]).pw_dir
        except (ImportError, KeyError):
            pass
    pats = [os.path.join(HERE, SETTINGS_NAME), os.path.join(os.getcwd(), SETTINGS_NAME), os.path.join(home, SETTINGS_NAME),
            os.path.join(home, "*", SETTINGS_NAME), os.path.join(home, "*", "*", SETTINGS_NAME),
            os.path.join(os.path.dirname(HERE), "*", SETTINGS_NAME), "/home/*/" + SETTINGS_NAME, "/home/*/*/" + SETTINGS_NAME]
    found = {}
    for pat in pats:
        for p in glob.glob(pat)[:200]:
            p = os.path.abspath(p)
            if p == os.path.abspath(SETTINGS_FILE) or p in found:
                continue
            t = _settings_saved_time(p)
            if t:
                found[p] = t
    return sorted(found, key=lambda p: found[p], reverse=True)


def prepare_settings_file():
    """Called once at start: take over the settings of an older version (first start of 1.5.3 or newer), keep a backup copy
    of the last good settings, move the HTTPS certificate along. Returns a short message for the log."""
    msg = ""
    if not os.path.isfile(SETTINGS_FILE):
        old = find_old_settings()
        if old:
            try:
                shutil.copy2(old[0], SETTINGS_FILE)
                os.chmod(SETTINGS_FILE, 0o600)
                msg = f"Settings taken over from the older version: {old[0]}"
            except OSError as e:
                msg = f"Could not take over old settings from {old[0]}: {e}"
    if os.path.isfile(SETTINGS_FILE) and _settings_saved_time(SETTINGS_FILE):
        try:                                             # backup of the last good file (before this version changes it)
            shutil.copy2(SETTINGS_FILE, os.path.join(DATA_DIR, "motionwatch_settings.backup.json"))
        except OSError:
            pass
    for name in ("motionwatch_cert.pem", "motionwatch_key.pem"):
        src, dst = os.path.join(HERE, name), os.path.join(DATA_DIR, name)
        if os.path.isfile(src) and not os.path.isfile(dst) and DATA_DIR != HERE:
            try:
                shutil.copy2(src, dst)
            except OSError:
                pass
    return msg

