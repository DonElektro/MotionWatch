#@ MoveEye – Teil 010: Importe, Version (APP_VERSION), Ordner für Einstellungen. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: alle (Kern)
#@ Einstieg: APP_VERSION, set_data_dir(), data_ro_check(), prepare_settings_file(), _on_sigterm(), SELFTEST_MODE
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
try:
    tempfile.gettempdir()
except OSError:                                          # card full or read-only: no folder for temporary files - take the memory
    tempfile.tempdir = next((d for d in ("/dev/shm", "/run/user/%d" % getattr(os, "getuid", int)()) if os.access(d, os.W_OK)), HERE)
APP_VERSION = "5.38.0"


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


BACKUP_NAME = "motionwatch_settings.backup.json"
DATA_RO = {"on": False, "why": "", "t": 0.0}             # the settings folder cannot be written (card full or read-only): MoveEye runs on with it


def _data_dir_probe(path):
    """None = a file can be written in this folder, else the error"""
    probe = os.path.join(path, ".write_test")
    try:
        os.makedirs(path, exist_ok=True)
        with open(probe, "w") as f:
            f.write("ok")
        os.remove(probe)
        return None
    except OSError as e:
        try:
            os.remove(probe)                             # full card: the empty file is there already
        except OSError:
            pass                                         # quiet: nothing was written
        return e


def _data_dir_keep(path):
    """a folder that cannot be written: stay with it, because settings are in it? (Only when nothing in it can be read and the
    script folder has settings of its own, the script folder is used as before.)"""
    fs = [os.path.join(path, n) for n in (SETTINGS_NAME, BACKUP_NAME)]
    return any(os.path.isfile(p) for p in fs) and (any(_settings_saved_time(p) for p in fs) or not os.path.isfile(os.path.join(HERE, SETTINGS_NAME)))


def set_data_dir(path):
    """Use this folder for settings / log / certificate (creates it). A folder with settings is kept also when it cannot be
    written (DATA_RO: read-only operation); without settings in it: the script folder."""
    global DATA_DIR, SETTINGS_FILE, LOG_FILE
    path = os.path.abspath(os.path.expanduser(path))
    e = _data_dir_probe(path)
    DATA_RO.update(on=False, why="")
    if e is not None and _data_dir_keep(path):
        DATA_RO.update(on=True, why=str(e.strerror or e)[:80], t=time.monotonic())
        print(f"Settings folder {path} is not writable ({e}) - running read-only with the settings in it")
    elif e is not None:
        print(f"Settings folder {path} is not writable ({e}) - using the script folder instead")
        path = HERE
    DATA_DIR = path
    SETTINGS_FILE = os.path.join(path, SETTINGS_NAME)
    LOG_FILE = os.path.join(path, "motionwatch.log")
    _LOGDAY["d"] = ""                                    # check the (new) log file for an old day at the next line
    _DATA_DIR_SET["on"] = True
    return path


def data_ro_check():
    """True while the settings folder cannot be written. Tried again every 30 s at most: writable again -> save what changed meanwhile"""
    if DATA_RO["on"] and time.monotonic() - DATA_RO["t"] >= 30:
        DATA_RO["t"] = time.monotonic()
        if _data_dir_probe(DATA_DIR) is None:
            DATA_RO["on"] = False
            log_event("sys", "Settings folder can be written again - settings saved")
            save_settings()
    return DATA_RO["on"]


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
    if not DATA_RO["on"] and not os.path.isfile(SETTINGS_FILE):
        old = find_old_settings()
        if old:
            try:
                shutil.copy2(old[0], SETTINGS_FILE)
                os.chmod(SETTINGS_FILE, 0o600)
                msg = f"Settings taken over from the older version: {old[0]}"
            except OSError as e:
                msg = f"Could not take over old settings from {old[0]}: {e}"
    if not DATA_RO["on"] and os.path.isfile(SETTINGS_FILE) and _settings_saved_time(SETTINGS_FILE):   # full card: keep the old copy
        try:                                             # backup of the last good file (before this version changes it)
            shutil.copy2(SETTINGS_FILE, os.path.join(DATA_DIR, BACKUP_NAME))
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

