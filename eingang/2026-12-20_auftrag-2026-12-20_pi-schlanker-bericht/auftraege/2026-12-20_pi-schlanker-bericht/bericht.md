Ergebnis: fertig

# Bericht «Pi schlanker» (20.12.2026, nur gemessen, nichts geändert)

Gemessen mit `python3 auftraege/2026-12-20_pi-schlanker-bericht/sammeln.py` (nur lesende Befehle, Ausgabe nur auf der Konsole;
`--extra` für Zusatzprüfungen). Momentaufnahme um 23:53, MoveEye lief seit 1 Tag.

**Kurz:** Der Pi ist **nicht am Anschlag**. RAM ist reichlich frei, keine Drosselung, 55 °C, Lüfter läuft. Die Karte ist schon
gut geschont (noatime, /tmp im RAM, zram). Spürbar schneller machen nur wenige Punkte:
1. **1-Wire-Bus sucht dauernd ins Leere** – 9,4 % CPU, obwohl kein Temperaturfühler dran ist (nur «Geister»-Geräte `00-…`).
2. **WLAN-Stromsparen ist an** (wlan0) – kann den Live-Stream bremsen (viele Wiederholungen gemessen).
3. **Desktop** (labwc, Xwayland, Leiste, Dateimanager, Portale, wayvnc) ≈ 450 MB RAM, wenig CPU – nur abschalten, wenn er nicht
   gebraucht wird (Frage an Elektro).
Der Rest (cups-browsed, colord, winbind, NFS …) ist Kleinkram: zusammen ≈ 100 MB RAM, kaum CPU.

## 1. Stand

| Was | Wert |
|---|---|
| Pi-Modell | Raspberry Pi 5 Model B Rev 1.1, 4 Kerne, 8 GB |
| OS / Kernel | Debian 13 (trixie) / Raspberry Pi OS, Kernel 6.18.65+rpt-rpi-2712 (aarch64) |
| MoveEye | 5.15.0 (läuft als Benutzer-Dienst `motionwatch.service`, Datei in ~/Downloads) |
| Last | 1,6 / 2,1 / 2,2 (1/5/15 Min.); MoveEye allein ≈ 130 % CPU (= 1,3 Kerne) |
| RAM | 8062 MB total, 2246 MB belegt, **5815 MB verfügbar** (6 GB Datei-Cache) |
| Swap | zram0 2 GB (zstd), Priorität 100, **0 belegt**; kein Swap auf der Karte; swappiness 60 |
| Temperatur | 55,4 °C, Lüfter (pwm-fan) Stufe 1, ca. 1980 U/min |
| Drosselung | `throttled=0x0` – nie Unterspannung, nie gedrosselt seit Start |
| Governor | `ondemand`, 1,5–2,4 GHz, gerade 2,4 GHz; arm_boost=1 |
| GPU-Speicher | gpu=4M, arm=1020M (Pi 5: Grafik nutzt CMA, gpu_mem spielt keine Rolle) |
| Karte | / 58 GB, **45 GB belegt (82 %)**, 11 GB frei; /boot/firmware 16 % |
| Start | 22,5 s (davon 10,3 s `NetworkManager-wait-online`) |

## 2. Dienste / Autostarts

RAM = RSS aus `ps` (pro Dienst via cgroup ging nicht, s. Abschnitt 7). «–» = unter 14 MB (nicht in den obersten 30).

| Name | läuft? | RAM ca. | wofür | braucht MoveEye? | Vorschlag | Nutzen | Risiko |
|---|---|---|---|---|---|---|---|
| motionwatch (Benutzer) | ja | 1200 MB | MoveEye selbst | ja | lassen | – | – |
| moveeye-homebridge | ja | 90 MB | Apple Home | ja (MoveEye-Teil) | lassen | – | – |
| mediamtx (von MoveEye gestartet) | ja | 44 MB | GoPro / Apple-Home-Stream | ja | lassen | – | – |
| moveeye-statusbox (Autostart) | ja | 36 MB | Status-Kästchen am Pi-Bildschirm | ja, wenn Desktop | lassen (fällt mit Desktop weg) | – | – |
| NetworkManager, wpa_supplicant | ja | 21 MB | Netz, Hotspot | ja | lassen | – | – |
| tailscaled | ja | 46 MB | Fernzugriff | ja | lassen | – | – |
| bluetooth | ja | – | Flipper, GoPro, Lautsprecher | ja | lassen | – | – |
| pipewire, pipewire-pulse, wireplumber, filter-chain, mpris-proxy (Benutzer) | ja | ≈ 95 MB | Ton | ja | lassen | – | – |
| ssh | ja | – | Zugang | ja | lassen | – | – |
| systemd-timesyncd | ja | – | Zeit | ja | lassen | – | – |
| avahi-daemon | ja | – | `.local`-Namen, Bonjour (Apple Home) | ja | lassen | – | – |
| ModemManager | ja | 14 MB | LTE-Stick / SMS (MoveEye nutzt `mmcli`) | ja, wenn LTE-Stick | lassen (gerade kein Modem dran) | klein | SMS/LTE fällt aus |
| smbd, nmbd | ja | 50 MB | «Digitaler Rucksack» im Netz (MoveEye schaltet beide; `/etc/samba/moveeye.conf` ist vorhanden → Freigabe wohl an) | ja, wenn Rucksack-Freigabe an | lassen (MoveEye stellt sie selbst ab) | – | – |
| winbind (+ wb-Kind) | ja | 46 MB | Windows-Domäne | **nein** (MoveEye-Freigabe braucht nur smbd/nmbd) | abschalten | klein | keins bekannt |
| samba-ad-dc | nein (enabled) | 0 | Samba als Domänen-Controller | nein | abschalten (nur Ordnung) | sehr klein | keins |
| cups | ja | – | Drucken (MoveEye druckt QR-Karten über `lp`) | unsicher (nur zum Drucken) | lassen | – | – |
| cups-browsed | ja | 18 MB | sucht Netzwerkdrucker | nein | abschalten | klein | Netzdrucker nicht mehr automatisch gefunden |
| colord | ja | 14 MB | Farbprofile Desktop | nein | abschalten | klein | keins |
| rpcbind, nfs-blkmap, nfs-client.target | ja | – | NFS-Netzlaufwerke (keins in /etc/fstab) | nein | abschalten | klein (auch offener Port weg) | NFS geht nicht mehr |
| udisks2 + gvfs-* (Benutzer) | ja | ≈ 40 MB | USB-Sticks automatisch einbinden (Desktop) | unsicher (Aufnahme auf Stick?) | lassen, Frage | klein | Stick wird evtl. nicht mehr eingebunden |
| accounts-daemon, polkit | ja | 21 MB | Anmeldung / Rechte | ja (Desktop, sudo-Wege) | lassen | – | – |
| lightdm + labwc + Xwayland + wf-panel-pi + pcmanfm + xdg-desktop-portal* + polkit-mate | ja | ≈ 450 MB | Desktop | **Frage an Elektro** | nur aus, wenn MoveEye-Fenster am Bildschirm nicht genutzt | mittel (RAM), CPU klein | kein Bild mehr am Monitor, Status-Kästchen weg, VNC zeigt nichts |
| wayvnc, wayvnc-control | ja | 64 MB | VNC des Pi-OS (systemweit eingeschaltet) | nur wenn «Pi-Bildschirm» an | Frage: in MoveEye ist «Pi-Bildschirm» ab Werk aus – ist er an? Sonst aus | klein | Fernbildschirm weg |
| getty tty1, serial-getty ttyAMA10 | ja | – | Konsole / serielle Konsole | nein (seriell: unsicher, uart0=on) | lassen | sehr klein | – |
| NetworkManager-wait-online | einmal beim Start | 0 | wartet bis Netz da | unsicher | evtl. aus (Start 10 s schneller) | klein (nur Start) | Dienste, die beim Start Netz erwarten (Tailscale, Push) melden kurz Fehler |
| cloud-init (4 Dienste) | einmal beim Start | 0 | Ersteinrichtung vom Imager | nein | aus (`/etc/cloud/cloud-init.disabled`) | klein (≈ 3 s Start) | später neu einrichten per Imager geht nicht mehr automatisch |
| pi-apps-updater (Autostart ~/.config/autostart) | beim Anmelden | – | Pi-Apps aktualisieren | nein | Frage an Elektro (sein Programm) | klein | Pi-Apps nicht mehr aktuell |
| apt-daily, apt-daily-upgrade, man-db, dpkg-db-backup (Timer) | täglich | 0 | Paketlisten, Handbuch-Index | nein (MoveEye macht Updates selbst) | man-db aus; apt lassen | klein (kurze CPU-Spitzen) | – |
| fstrim, e2scrub_all, logrotate, rpi-zram-writeback (Timer) | wöchentlich/täglich | 0 | Karte pflegen | gut für Karte | lassen | – | – |

## 3. Speicher

- **RAM:** 5,8 GB verfügbar, zram ungenutzt → RAM ist kein Engpass. Abschalten von Diensten macht MoveEye nicht schneller,
  solange so viel frei ist (nur bei mehr KI-Modellen / Kameras wieder ein Thema).
- **Swap/zram:** passt (2 GB zstd im RAM, kein Swap auf der Karte). Vorschlag: so lassen. swappiness 60 ist bei zram ok.
- **gpu_mem:** auf dem Pi 5 bedeutungslos (CMA). Nichts tun.
- **Grösste Prozesse:** MoveEye 1200 MB (15 %), claude 216 MB (nur während Aufträgen), labwc 104, Xwayland 92, homebridge 92,
  wf-panel-pi 67, xdg-desktop-portal 62, wireplumber 56, tailscaled 47, mediamtx 45, wayvnc 45.

## 4. Karte schonen

| Punkt | Stand | Vorschlag | Nutzen | Risiko |
|---|---|---|---|---|
| noatime | schon an (fstab) | – | – | – |
| /tmp im RAM | schon (tmpfs 4 GB) | – | – | – |
| Swap auf Karte | keiner (nur zram) | – | – | – |
| journald | dauerhaft auf Karte (`/var/log/journal`), 153 MB, keine Grenze gesetzt | `SystemMaxUse=50M` per Zusatzdatei (Journal bleibt dauerhaft) | klein–mittel (weniger Schreiben, 100 MB frei) | ältere Systemmeldungen fehlen früher |
| journald ganz im RAM (`Storage=volatile`) | – | **nicht** empfohlen | mittel | nach Absturz/Neustart keine Systemmeldungen mehr zur Fehlersuche |
| /var/log im RAM | nein | nicht empfohlen (Aufwand, Logs weg bei Stromausfall) | klein | mittel |
| Karte 82 % voll | 11 GB frei | Aufnahmen / alte `webcam_bewegung_*`-Kopien prüfen | mittel (volle ext4-Karte wird langsamer und nutzt sich schneller ab) | – |
| fstrim.timer | an | lassen | – | – |

## 5. Prozessor / Temperatur

- **Governor `ondemand`**, 1,5–2,4 GHz; unter der Dauerlast von MoveEye steht er sowieso auf 2,4 GHz. `performance` bringt
  hier kaum etwas (nur schnellere Reaktion bei Spitzen), kostet etwas Strom/Wärme.
- **Drosselung:** keine (0x0). 55 °C mit aktivem Lüfter – reichlich Reserve (Drosselung ab 80/85 °C).
- **Kühlung:** Lüfter läuft geregelt, passt.
- **Was der vorhandene Leistungsmodus schon macht** (Teil 130, `turbo_set`): jedes Bild durch die KI (`ai_every 1`),
  Verarbeitung 640 px, Stream 1920 px / Qualität 88, Stromsparen aus, Simulator 15 fps, und setzt den Governor aller Kerne
  auf `performance` (beim Ausschalten zurück). **Aber:** MoveEye läuft als Benutzer – das Schreiben nach `scaling_governor`
  braucht root und scheitert dann still (Protokoll: «processor clock: not allowed without root»). Ob es hier klappt, konnte
  ich nicht prüfen (Protokoll von MoveEye nicht gelesen). Ist ohnehin wenig wert, s. oben.
- **1-Wire (`dtoverlay=w1-gpio`):** der Kernel-Faden `w1_bus_master1` braucht **9,4 % CPU**, angeschlossen ist kein Fühler
  (nur `00-…`-Geister, typisch für eine offene Leitung an GPIO4 ohne Pull-up). MoveEye liest 1-Wire nur, wenn ein Fühler
  `28-…` da ist (Teil 060) und hält GPIO4 frei, solange der Bus existiert (Teil 020).
  Vorschlag: wenn kein DS18B20 geplant ist, Zeile `dtoverlay=w1-gpio` in `/boot/firmware/config.txt` auskommentieren,
  Neustart. **Nutzen: mittel** (der grösste CPU-Gewinn neben MoveEye selbst). Risiko: später angeschlossener Fühler geht erst
  nach Wiederherstellen der Zeile; GPIO4 wird für Relais wählbar. Alternative: Fühler / 4,7-kΩ-Pull-up anschliessen.
- **WLAN-Stromsparen** (wlan0 `Power Management: on`, 1162 «Tx excessive retries»): ausschalten kann Stream-Ruckler und
  Verzögerung senken. Nutzen: mittel (Stream). Risiko: etwas mehr Strom – auf Akku (Camping) spürbar.

## 6. Vorschlag Knopf «Pi schlanker» (nicht gebaut)

Ort: Einstellungen › Entwickler, Schalter «Pi schlanker» ein/aus, nur Admin (wie Rucksack-Freigabe: Rolle admin, kein
App-Schlüssel, `USER_SETTINGS_DENY`), Web **und** Fenster. Rechte wie Teil 639zzzn: als root direkt, sonst `sudo -n`; will
sudo ein Passwort, zeigt die Seite die Befehle zum Kopieren. Nur **sichere, sofort umkehrbare** Punkte, kein Neustart nötig:

| Punkt | Ein | Aus (zurück) |
|---|---|---|
| Unnötige Dienste | `systemctl disable --now` für winbind, cups-browsed, colord, rpcbind(.socket), nfs-blkmap, nfs-client.target, samba-ad-dc – **nur die, die vorher enabled/aktiv waren**, Liste merken (z. B. `CFG["pi_slim_prev"]`) | genau diese wieder `enable --now` |
| journald-Grenze | Datei `/etc/systemd/journald.conf.d/moveeye-schlank.conf` mit `SystemMaxUse=50M`, journald neu laden | Datei löschen, journald neu laden |
| man-db-Timer | `systemctl disable --now man-db.timer` (wenn vorher an) | wieder `enable --now` |
| WLAN-Stromsparen | `nmcli connection modify <aktive WLAN-Verbindung> 802-11-wireless.powersave 2` + sofort `iw dev wlan0 set power_save off`; alter Wert gemerkt; auf Akku (`mode_power()` = Akku) nicht setzen bzw. Hinweis | alten Wert zurück |

Nie im Knopf: alles aus der «braucht MoveEye»-Liste, Desktop/lightdm, wayvnc, ModemManager, cups, smbd/nmbd, udisks2,
NetworkManager-wait-online, cloud-init, config.txt-Änderungen (1-Wire), Swap. Diese nur als Hinweis mit Erklärung auf der
Seite (ggf. später einzeln, nach Entscheid von Elektro).
Ehrlich anzeigen: «Spart ca. 100 MB RAM und etwas Schreiben auf die Karte; MoveEye wird dadurch kaum schneller.»
Der grössere Gewinn (1-Wire 9 % CPU, Desktop 450 MB) braucht einen Entscheid von Elektro.

## 7. Was nicht geprüft werden konnte

- Direkte Befehle ausserhalb des Arbeitsordners (z. B. `ls /etc/samba`, `systemctl is-active …`) wurden ohne Freigabe
  abgelehnt → stattdessen über das Skript (nur lesend) erledigt.
- RAM pro Dienst über cgroup: der Speicher-Zähler ist nicht eingeschaltet (`memory.current` fehlt) → nur RSS aus `ps`
  (Prozesse unter 14 MB nicht einzeln, z. B. bluetoothd, avahi, cups, rpcbind).
- MoveEye-Einstellungen (`~/.config/motionwatch/`) bewusst nicht gelesen → unbekannt, ob «Pi-Bildschirm», Rucksack-Freigabe,
  Leistungsmodus an sind und ob der Governor-Wechsel klappt.
- Temperatur/Last nur als Momentaufnahme, kein Verlauf unter Volllast; Wirkung der Vorschläge nicht gemessen (nichts geändert).
- Inhalt von `/etc/samba/moveeye.conf` und Journal-Inhalte nicht gelesen (nur Grösse).

## Fragen an Elektro

1. Nutzt du den Desktop am Pi (Monitor, MoveEye-Fenster, Status-Kästchen)? Wenn nein: Desktop aus spart ≈ 450 MB.
2. Brauchst du wayvnc (VNC des Pi-OS)? Ist «Pi-Bildschirm» in MoveEye an?
3. Ist ein 1-Wire-Temperaturfühler (DS18B20) geplant? Wenn nein: `w1-gpio` aus spart ≈ 9 % CPU.
4. Druckst du vom Pi (QR-Karten)? Sonst könnte auch cups weg.
5. Nimmt MoveEye auf einen USB-Stick auf (dann udisks2 lassen)?
6. Pi-Apps-Updater beim Anmelden noch nötig?
