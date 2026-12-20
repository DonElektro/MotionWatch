# Auftrag: Bericht «Pi schlanker» – was auf dem Pi läuft und MoveEye nicht braucht (nur lesen, nichts ändern)

- **Von:** Koordinator (Claude), für Elektro
- **Budget USD:** 6.00
- **Zeitlimit Min.:** 60
- **Pausiert:** nein
- **Lesen erlaubt:** ja
- **Nach:** –
- **Dateien:** nur neu `auftraege/2026-12-20_pi-schlanker-bericht/bericht.md` (und ein eigenes Hilfsskript im selben Ordner)

## Entscheide des Besitzers (wörtlich, Fragebogen 20.12.2026 23:29, Codewort 23:37)

- Wunsch 23:27: «Ich will ausserdem auf dem Raspberry testen, ob es irgendwelche Systemeinstellungen gibt die Move Eye schneller machen würden die nicht unbedingt. Braucht für den Raspberry.» (= was läuft, was MoveEye nicht braucht, was man abschalten / anpassen könnte)
- «Wie vorgehen?» = «Zuerst nur Bericht (Empfohlen)» – Pi misst, **nichts ändern**; Elektro entscheidet danach.
- «Was soll geprüft werden?» = «Dienste/Autostarts, Speicher, Karte schonen, Prozessor/Temperatur»
- «Wie soll es später angeboten werden?» = «Knopf in MoveEye (Empfohlen)» (Einstellungen › Entwickler «Pi schlanker» ein/aus, nur Admin, zurücknehmbar) – NICHT jetzt bauen, nur im Bericht vorschlagen, was der Knopf tun würde.
- «Wer macht den Bericht?» = «Pi-Claude (Empfohlen)»

## Was

Nur lesen und messen, **nichts am System ändern** (keine Dienste stoppen, keine Dateien ausserhalb dieses Ordners schreiben,
kein sudo). Schreibe ein kleines Python-Skript in diesen Ordner, das die Werte sammelt (subprocess nur mit lesenden Befehlen wie
`systemctl list-units --type=service --state=running --no-pager`, `systemctl list-unit-files --state=enabled --no-pager`,
`systemctl --user list-units --no-pager`, `free -m`, `df -h`, `vcgencmd measure_temp`, `vcgencmd get_throttled`,
`vcgencmd get_mem arm`, `vcgencmd get_mem gpu`, `cat`/Lesen von `/proc/meminfo`, `/proc/swaps`, `/sys/block/zram*`,
`/sys/devices/system/cpu/cpu0/cpufreq/scaling_governor`, `/boot/firmware/config.txt`, `/etc/fstab`, `/etc/systemd/journald.conf`,
`ps -eo pid,comm,%cpu,%mem,rss --sort=-rss` (die obersten 30)), und starte es mit `python3 auftraege/2026-12-20_pi-schlanker-bericht/<skript>.py`.

**MoveEye braucht auf jeden Fall (nie zum Abschalten vorschlagen, auch wenn gerade nicht aktiv):** den MoveEye-Dienst selbst
(motionwatch), NetworkManager / Hotspot (hostapd, dnsmasq falls benutzt), Tailscale, Bluetooth (bluetoothd: Flipper, GoPro,
Lautsprecher), Ton (pipewire / pulseaudio / wireplumber, ALSA), Kamera (libcamera), I2C / SPI, SSH, Zeit (systemd-timesyncd /
chrony), Piper / whisper.cpp / Vosk (Stimme, Blinki), ntfy-Push, VNC nur wenn «Pi-Bildschirm» eingeschaltet ist (ab Werk aus), der
Desktop nur wenn MoveEye-Fenster am Bildschirm genutzt wird (im Bericht als Frage an Elektro, nicht entscheiden).

## Bericht `bericht.md` (Deutsch, kurz, Tabellen)

1. Stand: Pi-Modell, OS/Kernel, MoveEye-Version, RAM frei/belegt, Swap/zram, Temperatur, Drosselung (get_throttled), Governor,
   GPU-Speicher, Karte (df).
2. Tabelle **Dienste/Autostarts**: Name | läuft? | RAM ca. | wofür | braucht MoveEye? (ja/nein/unsicher) | Vorschlag | Nutzen (klein/mittel/gross) | Risiko.
3. **Speicher**: Swap/zram-Empfehlung, gpu_mem, grösste Prozesse.
4. **Karte schonen**: journald (Storage/Grösse), tmp/log im RAM, noatime – mit Nutzen und Risiko.
5. **Prozessor/Temperatur**: Governor, Drosselung, Kühlung; was der vorhandene Leistungsmodus schon macht.
6. **Vorschlag Knopf «Pi schlanker»**: welche Punkte er schalten würde (nur sichere), wie er sie zurücknimmt.
7. Was nicht geprüft werden konnte (z. B. Befehl nicht erlaubt).

## Wie testen

Kein Code-Test nötig. Prüfe am Schluss, dass ausser diesem Ordner nichts geändert wurde (`git status`).

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-20_auftrag-2026-12-20_pi-schlanker-bericht` · Kosten $1.1579 · 20.12.2026 23:56
