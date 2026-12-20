#!/usr/bin/env python3
"""Pi schlanker: sammelt Systemwerte NUR LESEND (keine Aenderung, kein sudo) und schreibt sie
nur auf die Konsole. Aufruf: python3 auftraege/2026-12-20_pi-schlanker-bericht/sammeln.py"""
import glob
import os
import subprocess

HIER = os.path.dirname(os.path.abspath(__file__))
OUT = []


def kopf(t):
    OUT.append("\n===== " + t + " =====")


def cmd(args, maxl=None):
    kopf(" ".join(args))
    try:
        r = subprocess.run(args, capture_output=True, text=True, timeout=30)
        txt = (r.stdout or "") + (("\n[stderr] " + r.stderr) if r.stderr.strip() else "")
        if r.returncode:
            txt += "\n[exit %d]" % r.returncode
    except Exception as e:  # Befehl fehlt / nicht erlaubt
        txt = "[nicht moeglich: %s]" % e
    lines = txt.rstrip().splitlines()
    if maxl:
        lines = lines[:maxl]
    OUT.append("\n".join(lines))


def datei(p, maxl=None, filt=None):
    kopf(p)
    try:
        with open(p, errors="replace") as f:
            lines = f.read().rstrip().splitlines()
        if filt:
            lines = [l for l in lines if filt(l)]
        if maxl:
            lines = lines[:maxl]
        OUT.append("\n".join(lines))
    except Exception as e:
        OUT.append("[nicht lesbar: %s]" % e)


datei("/proc/device-tree/model")
datei("/etc/os-release", 6)
cmd(["uname", "-a"])
cmd(["uptime"])
cmd(["nproc"])
cmd(["free", "-m"])
datei("/proc/meminfo", 20)
datei("/proc/swaps")
for z in sorted(glob.glob("/sys/block/zram*")):
    for n in ("disksize", "comp_algorithm", "mm_stat"):
        datei(os.path.join(z, n))
datei("/proc/sys/vm/swappiness")
cmd(["df", "-h"])
cmd(["findmnt", "-no", "SOURCE,TARGET,FSTYPE,OPTIONS", "/"])
cmd(["findmnt", "-no", "SOURCE,TARGET,FSTYPE,OPTIONS", "/tmp"])
cmd(["findmnt", "-no", "SOURCE,TARGET,FSTYPE,OPTIONS", "/var/log"])
cmd(["vcgencmd", "measure_temp"])
cmd(["vcgencmd", "get_throttled"])
cmd(["vcgencmd", "get_mem", "arm"])
cmd(["vcgencmd", "get_mem", "gpu"])
cmd(["vcgencmd", "measure_clock", "arm"])
cmd(["vcgencmd", "measure_volts", "core"])
for n in ("scaling_governor", "scaling_available_governors", "scaling_cur_freq", "scaling_min_freq", "scaling_max_freq"):
    datei("/sys/devices/system/cpu/cpu0/cpufreq/" + n)
for p in sorted(glob.glob("/sys/class/thermal/cooling_device*/type")) + sorted(glob.glob("/sys/class/thermal/cooling_device*/cur_state")):
    datei(p)
datei("/sys/class/hwmon/hwmon2/fan1_input")
datei("/boot/firmware/config.txt", None, lambda l: l.strip() and not l.strip().startswith("#"))
datei("/boot/firmware/cmdline.txt")
datei("/etc/fstab", None, lambda l: l.strip() and not l.strip().startswith("#"))
datei("/etc/systemd/journald.conf", None, lambda l: l.strip() and not l.strip().startswith("#"))
for p in sorted(glob.glob("/etc/systemd/journald.conf.d/*.conf")):
    datei(p)
cmd(["journalctl", "--disk-usage"])
cmd(["ls", "-d", "/var/log/journal"])
datei("/etc/default/zramswap")
datei("/etc/dphys-swapfile", None, lambda l: l.strip() and not l.strip().startswith("#"))
cmd(["systemctl", "list-units", "--type=service", "--state=running", "--no-pager"])
cmd(["systemctl", "list-unit-files", "--state=enabled", "--no-pager"])
cmd(["systemctl", "list-units", "--type=timer", "--no-pager"])
cmd(["systemctl", "--user", "list-units", "--no-pager"])
cmd(["systemctl", "--user", "list-unit-files", "--state=enabled", "--no-pager"])
cmd(["systemd-analyze"])
cmd(["systemd-analyze", "blame", "--no-pager"], 25)
cmd(["ls", "/etc/xdg/autostart"])
cmd(["ls", os.path.expanduser("~/.config/autostart")])
cmd(["ps", "-eo", "pid,comm,%cpu,%mem,rss", "--sort=-rss"], 31)
cmd(["ps", "-eo", "pid,comm,%cpu,%mem,rss", "--sort=-%cpu"], 16)
# RAM pro Dienst (cgroup memory.current, lesend)
kopf("cgroup memory.current pro Dienst (MB)")
rows = []
for p in glob.glob("/sys/fs/cgroup/system.slice/*.service/memory.current") + glob.glob("/sys/fs/cgroup/user.slice/*/user@*.service/*/*.service/memory.current") + glob.glob("/sys/fs/cgroup/user.slice/*/user@*.service/app.slice/*.service/memory.current"):
    try:
        with open(p) as f:
            rows.append((int(f.read().strip()) / 1048576.0, p.split("/")[-2]))
    except Exception:
        pass
OUT.append("\n".join("%7.1f  %s" % r for r in sorted(rows, reverse=True)))
cmd(["iwconfig"])  # Funk-Stromsparen (falls vorhanden)

if "--extra" in os.sys.argv:
    OUT.clear()
    cmd(["systemctl", "is-active", "samba-ad-dc.service", "glamor-test.service", "rp1-test.service",
         "cloud-init-main.service", "NetworkManager-wait-online.service", "hostapd.service", "dnsmasq.service",
         "avahi-daemon.service", "cups.service", "ModemManager.service", "nfs-blkmap.service", "rpcbind.service"])
    cmd(["systemctl", "--user", "is-active", "pulseaudio.service", "fbd-alert-slider.service", "gnome-keyring-daemon.service"])
    kopf("1-Wire Geraete")
    OUT.append(" ".join(os.path.basename(p) for p in glob.glob("/sys/bus/w1/devices/*")) or "(keine)")
    kopf("Samba-Datei von MoveEye (nur ob vorhanden + Groesse)")
    p = "/etc/samba/moveeye.conf"
    OUT.append("%s: %s" % (p, ("%d Bytes" % os.path.getsize(p)) if os.path.exists(p) else "fehlt"))
    kopf("Modem / USB-Netz (nur Namen)")
    OUT.append(" ".join(sorted(os.listdir("/sys/class/net"))))
    OUT.append("wwan/cdc: " + " ".join(glob.glob("/dev/cdc-wdm*") + glob.glob("/dev/ttyUSB*")))
    kopf("Prozesse: Programmname (ohne Argumente) fuer ausgewaehlte PIDs")
    for pid in os.listdir("/proc"):
        if not pid.isdigit():
            continue
        try:
            with open("/proc/%s/cmdline" % pid, "rb") as f:
                a = f.read().split(b"\0")
            name = a[0].decode(errors="replace")
            if name.endswith(("python3", "python")) or b"mediamtx" in a[0]:
                # nur Skriptpfad (2. Element), keine weiteren Argumente (koennten Geheimnisse enthalten)
                OUT.append("%s %s %s" % (pid, name, a[1].decode(errors="replace") if len(a) > 1 else ""))
        except Exception:
            pass
    for d in ("/home/kevlaschef/.config/autostart/pi-apps-updater.desktop",):
        datei(d, None, lambda l: l.startswith(("Exec", "Name")))
    kopf("cgroup v2 Pfade (Pruefung)")
    OUT.append(" ".join(glob.glob("/sys/fs/cgroup/system.slice/*.service")[:5]))
    for s in ("smbd", "nmbd", "winbind", "cups", "cups-browsed", "ModemManager", "colord", "udisks2", "avahi-daemon",
              "lightdm", "wayvnc", "moveeye-homebridge", "tailscaled", "accounts-daemon", "rpcbind", "nfs-blkmap"):
        datei("/sys/fs/cgroup/system.slice/%s.service/memory.current" % s)

print("\n".join(OUT))  # nur Ausgabe, keine Datei (Auftrag: nur bericht.md + Skript)
