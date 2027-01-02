#@ MoveEye – Teil 000: Kopf: Beschreibung und die Liste aller Änderungen (neueste oben). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm
#@ Einstieg: Änderungsliste (neueste oben) – neue Zeile nur über `bauen.py --neue-version "…"`
#@ Überschreibt: –
#@ Startet: –
#@ Tests: –
#@ Entscheide: Name MoveEye ab 2.96.0, interne Namen bleiben (CLAUDE.md); jede Änderung = neue Version (drei Spuren, 03.11.2026)
#!/usr/bin/env python3
"""
MoveEye 1.4.0  -  Webcam motion / person detection with weather awareness,
                       pan/tilt servos, pendulum patrol, AI verification & relay
===============================================================================
Features
  * USB-webcam motion detection (OpenCV MOG2 + temporal filtering)
  * Person highlighting in RED (tinted silhouette + box + track line)
  * Rain detection  -> automatic "Rain Mode" (stronger filtering, sees through rain)
  * Wind detection  -> background vegetation motion raises the trigger threshold
  * Walking recognition: an object must move with a steady speed for N frames
  * Car / vehicle filter: wide, fast or huge objects are ignored
  * Auto-tune: calibrates thresholds on start and keeps adjusting them
  * AI person detection (SSD MobileNet V2 via OpenCV DNN) - optional, verifies
    motion detections and also finds standing persons
  * Pan/Tilt servos (GPIO 17 / 27, 500-2500 us) with manual sliders, automatic
    person tracking (keeps the person centred) and a pendulum patrol over
    waypoints (1-2-3-2-1 ...), all in background threads
  * Relays (GPIO 22 + any free GPIO): Off / On / Auto (person, motion, animal, cat, dog, car, ...)
  * Clip recording while a person is present
  * Object marking: every COCO object the AI network knows (cars, animals, bags, ...) gets a labelled box
  * Live CPU load (+ temperature) with 60 s history graph in the desktop app and the web page
  * Native desktop app (Tkinter) + web page (Flask, port 5000) with live stream, pan/tilt pad,
    all settings, snapshot, CPU graph and event log  ->  http://<pi-ip>:5000/
  * 1.2.2: settings + waypoints persist (motionwatch_settings.json), recordings at real FPS,
    automatic cleanup of old recordings (size limit), snapshot JPG per detection, camera
    auto-reconnect, low-light mode (CLAHE), webhook alarm (Home Assistant / ntfy / IFTTT),
    web JPEG only encoded while a viewer is connected, headless without Tkinter, log file
  * 1.2.2: fullscreen (F11 / Esc, double-click video = video only), light / dark theme,
    German / English language switch - desktop window and web page
  * 1.2.3: camera moves with the arrow keys and an on-screen direction pad (press and hold) in the
    desktop window, like on the web page; manual moves pause tracking / patrol for a few seconds
  * 1.2.3: every badge, statistic tile, panel and settings section can be shown / hidden one by one
    (right-click the video or the "View" button); the whole settings panel on the right collapses
    (Ctrl+B or the ▶ strip) so the picture can fill the screen
  * 1.2.3: up to 8 relays, each Off / On / Auto; Auto switches on a trigger: person, any motion, any
    animal or a single object type like "cat" (animal / object triggers use the AI model)
  * 1.2.3: web page: camera control + relays directly under the picture (before the event log),
    relay editor, show / hide fields, collapsible settings panel
  * 1.3.0: SCHEDULE - time plans (weekdays + start/end time, also over midnight) that force features ON / OFF:
    detection, recording, snapshots, person tracking, patrol, AI, auto relays, notifications.
    Desktop window + web page; a switch changed by hand wins until the schedule changes
  * 1.3.0: RECORDINGS PREVIEW page  http://<pi-ip>:5000/recordings : thumbnails, player, download, delete, filters
    (date, type, schedule, video source, search, sort). Recordings are H.264 when the encoder exists,
    otherwise they are converted for the browser on first play (needs ffmpeg)
  * 1.3.0: VIDEO SOURCE selection with camera scan: USB / V4L2 webcams, Raspberry Pi cameras (picamera2) and
    network cameras (RTSP / HTTP-MJPEG - IP and Wi-Fi cams) that you add by URL; switchable while running
  * 1.4.0: ZONES - draw ignore / only-here areas on the picture (web page /zones); they act on detection, recording, alarms, relays
  * 1.4.0: MORE CAMERAS - extra cameras record on motion, grid view at /cams (main camera keeps AI, tracking, relays)
  * 1.4.0: SCHEDULES learn sunset / sunrise, a shift in minutes, "only when nobody / somebody is home" (phones answer a ping)
    and skip dates (holidays, 2026-12-24..2026-12-26 or 12-24 every year)
  * 1.4.0: RECORDINGS - pre-roll (seconds before the detection), H.264 through ffmpeg (hardware encoder on Pi 3/4, x264 otherwise,
    crash-safe fragmented MP4), favourites that the automatic cleanup never deletes, ZIP download, statistics + day timeline
  * 1.4.0: ALARMS - ntfy push and Telegram with snapshot and a link to the recordings, besides the webhook
  * 1.4.0: SECURITY / OPERATION - --https (self-signed certificate is created), --bind, lock-out after wrong passwords,
    security headers, warning when the page is open without a password, settings file readable by the owner only,
    --print-service / --install-service for autostart (systemd), clean stop on SIGTERM
  * 1.4.0: new look of all web pages (header navigation, cards, live badges, light / dark)
  * 1.4.1: touch JOYSTICK on the live page: drag = pan/tilt, the further you pull the faster it moves, release = stop
    (speed slow / medium / fast; the old direction buttons are one tap away under "Control")
  * 1.4.2: "Expand all / Collapse all" at the very top of the settings panel; CPU temperature in the header badge and the video HUD
  * 1.5.0: TIMELAPSE - every N minutes the camera drives to a chosen position, waits until the picture is calm, saves a photo and
    drives back. An alarm (person, recording, tracking) always has priority: the photo is taken after the alarm.
    Photos in <recordings>/timelapse/, "Create video" turns a day (or all photos) into an MP4
  * 1.5.0: PRE-ALARM - new relay trigger "pre-alarm (any movement)": switches at the first movement in the picture
  * 1.5.0: THERMAL CAMERA - second camera (same view) that is laid over the picture: blend or "hot areas only"; choose it after the camera scan
  * 1.5.1: Wi-Fi signal (e.g. phone hotspot) in the header, the system card and the HUD + internet check (push messages need it)
  * 1.5.1: PRE-ALARM PUSH - short ntfy / Telegram / webhook message with a small picture at the first movement (own cooldown)
  * 1.5.2: ALARM SOUND IN THE BROWSER - bell at the top of every web page: pre-alarm = two beeps, person = siren, vibration on
    phones, volume, mute 30 min. Alarms arrive live over /api/alerts (Server-Sent Events), also in a background tab
  * 1.5.3: SETTINGS IN ONE FIXED FOLDER ~/.config/motionwatch (--config DIR to change): a new version, saved anywhere, keeps
    everything. On the first start the settings of an older version are found and taken over; a backup copy is kept.
    The layout (open / closed cards, hidden fields, theme, language, stick / buttons) is saved too - web page and desktop window
  * 1.6.0: WI-FI / HOTSPOT - search networks, connect (falls back to the previous network if it fails), save for automatic
    connection (preferred), forget. NetworkManager (nmcli) or wpa_supplicant. Push message with the new address of the page
    when the Pi joins a network. Without root once:  sudo python3 webcam_bewegung_5_51_0.py --allow-wifi
  * 1.6.1: Wi-Fi signal history (5 min) with average, weakest value and drop-outs - web page and desktop window;
    "Expand all / Collapse all" now works for every card of the web page
  * 1.6.2: FPS in the header; the whole header can be hidden with one button (per device); phone layout: the stick sits
    directly under the live picture (portrait) or right next to it (landscape)
  * 1.6.3: the web page / stream is ON from the start (--no-web switches it off); on phones "Expand all / Collapse all"
    sit directly under the stick
  * 1.6.4: phone: "Expand all / Collapse all" under the "Control: Stick | Buttons" switch; event log directly under the system card
  * 1.6.5: the current servo position is shown on the stick (orange ring + cross hair inside the dashed travel range)
  * 1.6.6: phone (portrait): "Expand all / Collapse all" between the picture card and the "Controls" card
  * 1.7.0: CAMPING - own Wi-Fi of the Pi (hotspot, works without mobile network) with one switch; ARMED / DISARMED with
    countdown (alarms, push, browser sound, relays, recordings only while armed); THERMAL ALARM (warm body moving in the
    zones: relay trigger, push, sound, recording); the clock of the Pi is taken from the phone when there is no internet
    time; CAMPING PROFILE: own Wi-Fi + camera stays still + alarms on + armed after the countdown (switching off restores)
  * 1.7.1: AUTOSTART switch: on = at boot MoveEye starts by itself (systemd, no screen needed) and switches the own
    Wi-Fi on; off = nothing starts at boot and the Pi joins its known networks
  * 1.7.2: NETWORK AUTOMATIC: known networks first (phone hotspot = internet + push), otherwise the own Wi-Fi; when the
    phone hotspot disappears the own Wi-Fi comes on, and every 10 min (only if no device is connected) it looks again
  * 1.7.3: web page: the 26 menus are now 8 groups (Alarm & camping, Notifications, Detection, Camera & servos,
    Recordings & timelapse, Thermal camera, Relays & schedule, System & network); fine tuning under "Advanced"; more compact
  * 1.7.4: the desktop window uses the same 8 groups as the web page
  * 1.7.5: own texts for the push messages (title + text for person, pre-alarm, thermal alarm, device name) with placeholders
    {name} {time} {date} {count} {camera} {link}; umlauts / emoji work with ntfy (RFC 2047)
  * 1.7.6: POWER: shut down / restart the Pi from the page and the window (recording is finished first, settings saved).
    AUDIO: choose microphone + loudspeaker; noise alarm (louder than the background, push + browser + relay trigger
    "noise" + recording), live listening in the browser, sound in the recordings, siren / own sounds on the Pi at an alarm
  * 1.7.7: TALK from the phone through the loudspeaker of the Pi (hold the button); a second, secure page (https, port + 1)
    starts by itself, because phones only allow their microphone on https pages
  * 1.8.0: hardware of the 3D-printed pan/tilt head: servos on a PCA9685 (I2C, address selectable, no jitter on the Pi 5),
    pan / tilt limits in degrees; LIGHTS white + infrared (PCA9685 channel or GPIO, Off / On / Auto: at an alarm or the whole
    night by sunset); grey picture at night (NoIR camera); Waveshare Thermal-90 (SPI, pysenxor) as thermal camera with zoom /
    shift to match the camera picture; the noise alarm ignores the servo motors; push message when the Pi gets too hot
  * 1.8.1: POWER SAVING mode: while all is quiet only a few pictures per second (camera itself slower), full speed at once at
    any movement, noise, alarm, recording, manual control or while somebody watches; part of the camping profile, schedulable
  * 1.8.2: under-voltage warning (power bank / cable, Pi 5 shows the input voltage); memory card: free space shown, push message
    and the oldest recordings are deleted when it gets full; watchdog (autostart restarts a hanging program, --allow-wifi switches
    the hardware watchdog on); settings export / import; web password can be set on the page / in the window (asked at the
    first visit, stored as a hash)
  * 1.8.3: settings tidied up: 9 groups (new: "Light & sound"), inside a group every topic opens / closes the same way (the
    first one is open), fine-tuning at the end under its own line, power saving has its own topic; web page and window alike
  * 1.8.4: BLUETOOTH loudspeaker: search, pair + connect from the page / window, used for siren, test sound and talking;
    reconnects by itself when the speaker comes back
  * 1.8.5: started by hand while the autostart copy (maybe an older version) runs: the copy is stopped and this program takes
    over its web page (before, the page silently stayed the old one); the version is shown on the page; pages are never cached
  * 1.8.6: Bluetooth loudspeaker also on the "Cameras" page (search, connect, test sound); the version stands next to the name
    at the top left (all pages and the window)
  * 1.8.7: UPDATES: choose a version (newer or older) and switch with one tap; source = versions.json on the internet (e.g. GitHub)
    or a folder (USB stick); checked before it starts (checksum, Python, version); older versions stay for going back
  * 1.8.8: header tidied up: status first (armed, persons, recording), then what is switched on (camping, power saving,
    timelapse, lights, thermal camera, patrol, own Wi-Fi, schedule, relays, microphone), then warnings, then CPU / FPS;
    things in their normal state (no rain, calm wind, light ok, source connected ...) are not shown any more
  * 1.8.9: MANUAL on the web page (tab "Manual", /help): quick start, all functions, tips & tricks, troubleshooting, setup;
    search, table of contents, printable, German / English; button "Manual" in the desktop window
  * 1.9.0: first version on GitHub (updates from github.com/<user>/motionwatch); older program files are recognised by their
    real version number in the update list
  * 1.9.1: a failed camera switch (the old camera keeps running) shows a yellow "switch failed" note for one minute
    instead of a red badge that stayed until restart; red only when no camera works at all
  * 1.9.2: web full screen button works on phones: the video fills the screen (real full screen on Android / PC,
    page layout on iPhone / iPad where browsers allow no full screen), round ✕ button top right to go back
  * 1.9.3: remote access (Tailscale): header badge "🌐 Remote: <device>" while somebody watches from outside, Tailscale
    status + address under System, log entries, optional push message, new relay trigger "remote access" (also when
    disarmed) e.g. for a small warning lamp
  * 1.9.4: web full screen: the buttons "expand all / collapse all" are hidden (phone held sideways)
  * 1.9.5: live picture reconnects by itself when the phone loses the stream (no more "?" icon, spinning ↻ meanwhile),
    also when coming back to the browser; phone full screen upright: stick right under the picture
  * 1.9.6: phone: direction buttons centred like the stick; German texts in Swiss spelling (ss instead of sharp s)
  * 2.0.0: animal diary (tab "Diary": best picture of every animal visit, filter, favourites, share), night report (push in
    the morning with what happened at night + best picture), privacy zones (painted black right after the camera, also in
    recordings / for guests), guest access (view-only link /g/<key>, time limit, can be ended at once), app icon for the
    phone home screen (manifest, icons), powerbank runtime estimate (capacity, "battery full", header badge, warning at 15 %)
  * 2.0.1: web: search box above the settings - typing hides every group / section / field without the words (German or
    English), matches are framed and opened; ✕ / Esc shows everything again
  * 2.0.2: pause the program (System & network -> System, window: Setup): switches off at once (recording finished,
    settings saved) and starts again by itself after 5 min ... 12 h; meanwhile a small page with countdown and "Start now"
    (same process: autostart and watchdog keep working)
  * 2.0.3: app mode (home screen icon): reload button ⟳ in the header; every page shows "New version running - Reload"
    after an update
  * 2.0.4: home screen icon depends on the address: green "MW Intern" (home network / hotspot), red "MW Extern"
    (Tailscale 100.x / *.ts.net) - two shortcuts can be told apart
  * 2.0.5: internet check also over normal web traffic (port 443, first the push server itself) - no more false
    "no internet" when a router blocks port 53 to outside servers
  * 2.0.6: tablet / computer (wider than 960 px): settings column and picture column scroll separately - the live picture
    always stays in view
  * 2.0.7: recordings page: timelapse videos appear in the list (marked ⏱), new type filter "Timelapse" shows the videos and
    all single photos; play, download, star (starred photos are kept), delete, ZIP work as for recordings
  * 2.0.8: updates from a private GitHub repository: new secret field "GitHub key (token)" (read-only token; only sent to
    GitHub addresses, never shown or logged); clear hint when the repository is private and no key is set
  * 2.0.9: in low light the visible picture is brightened too (gamma curve, adapts to the darkness; switch under
    Detection -> Low light) - before, a dark scene looked black while the detection still marked movements;
    autostart more robust after a power cut: restarts after any exit and never gives up (Restart=always,
    StartLimitIntervalSec=0), start without login (linger) is checked at every start and switched on or explained
  * 2.0.10: small 🎧 button next to the stick / buttons (row "Control") switches listening to the microphone on and off;
    green and pulsing while listening
  * 2.1.0: operator mode (System -> "Operator mode (lock settings)", window: Setup): settings locked with a PIN (4-8 digits,
    hash); the operator can still arm / disarm, use the camping profile, the main switches (detection, recording,
    notifications, power saving, patrol, timelapse ...), lights, camera, listen / talk, recordings; the web server refuses
    everything else (HTTP 423), the window shows only the operator panel; 5 wrong PINs = 5 minutes pause
  * 2.1.1: event log: status line every 15 min (CPU, temperature, FPS, camera, Wi-Fi, internet, memory, voltage, battery),
    daily archive (logs/motionwatch_YYYY-MM-DD.log.gz, kept 60 days, also when a file grows over 20 MB), new page /log
    ("Whole log & archive": filter by kind, search, 300 / 1000 / 5000 lines, download every day); the card shows 40 entries
  * 2.1.2: phone: the page could become wider than the screen (zoomed out, header only half as wide) when a list held a
    long entry - now every list / field / log line stays inside the screen width
  * 2.1.3: the event log card shows only the important entries (alarms, persons, animals, recordings, arming, problems,
    remote access, restarts ...) with small icons; the log page has the filter "Important only"; everything stays in the file
  * 2.1.4: updates: always the newest version list (GitHub's file server kept an old copy for up to 5 minutes), the list
    shows when it was searched and from when the list is; versions with date and time
  * 2.1.5: event log card: at least 10 lines (important ones, filled up pale with the newest others), also right after a
    restart (taken from the log file); log page: "← Back to the live picture"; automatic update check (2 min after the
    start, then every 3 hours): bar "New version … – Update now" on the page, badge in the window, one push message
  * 2.2.0: Waveshare UPS HAT (INA219 on I2C 0x42, 2 x 18650 in series): found by itself, battery % from the cell voltage,
    time left from the measured power, mains / battery / charging in the header, push + log at a power cut and when the
    power is back, warning at 20 %, clean shutdown at 8 % (adjustable); powerbank estimate stays for devices without UPS
  * 2.2.1: compact header: armed / disarmed big (red and pulsing at an alarm), values in their normal range (no person, CPU,
    FPS, Wi-Fi, microphone ...) behind one "✓ all ok" chip (tap = show them), short symbols (⏱ 4′, 🌙, 🍃 …), theme /
    language / settings panel / hide header moved into the ☰ menu, header shrinks to one line when scrolling down
  * 2.2.2: statistics tiles under the picture (FPS, persons now, objects, detections) and the object list removed - web
    page and window (the values are still in the header and the event log)
  * 2.2.3: automatic update (Updates: "Install new versions automatically", hour, also when armed): installs the newest
    version in the chosen hour when nothing is going on, push before; start guard: a new version that does not start
    3 times is replaced by the previous one again
  * 2.2.4: update list shows only about three versions, the rest scrolls (web page and window).
  * 2.2.5: tidier header on tablet/PC: status badges on the right next to the buttons (separated by a line), all header
    buttons the same size with drawn icons (bell, reload, menu, full screen) instead of characters, equal heights.
  * 2.2.6: tablet/PC header: status badges in their own line below the tabs, title/tabs/buttons no longer jump.
  * 2.2.7: header no longer flickers: badges are shortened in the same step as they are filled (before, the long texts
    showed for a moment and the line wrapped); on tablet/PC the badge line never wraps (scrolls sideways if ever too long).
  * 2.2.8: no more zooming in when a text field is tapped on iPad / iPhone (fields 16 px on touch screens); the two
    scrolling columns on the tablet can no longer be pushed sideways.
  * 2.2.9: tablet / computer: "Expand all / Collapse all" are two small symbols right of the settings search
    (phone unchanged); window: small symbol buttons too.
  * 2.2.10: the reload button (app mode) first looks for a new version, then reloads the page - a new version shows
    right away in the update bar.
  * 2.3.0: new app icon: orange tile with the white camera head (pan / tilt fork); one icon and one name «MoveEye»
    for every address (no more green / red, «MW Intern / Extern») - one Tailscale link works at home and away.
  * 2.3.1: phone too: "Expand all / Collapse all" as two symbols right of the settings search (no more big buttons).
  * 2.4.0: signed updates: every version in versions.json is signed with the developer's secret key (Ed25519, kept offline);
    only signed versions are offered and installed (update bar, automatic update, list shows signed / not signed). Setting
    "Also accept unsigned versions" for own builds. --make-manifest DIR --sign-key FILE signs.
  * 2.5.0: setup assistant at the first start (web page): language + device name, push messages (ntfy topic with QR code
    and test message), web password, QR codes of all addresses; System -> "Setup assistant" / "Quick start (QR)": printable
    card with QR codes (own Wi-Fi of the Pi to join, page addresses). Window: QR codes for the phone at the first start and
    under Setup. Own QR encoder (no extra package).
  * 2.6.0: web push: alarm messages straight into the browser / home screen app (no ntfy app needed): Notifications ->
    "Switch on on this device", test; needs https - button "https over Tailscale" (tailscale serve, real certificate);
    iPhone / iPad from the home screen app. Standard Web Push (VAPID + aes128gcm) with python3-cryptography.
  * 2.7.0: backup (Recordings -> Backup): finished alarm recordings are copied away from the device - WebDAV (Nextcloud,
    NAS, cloud), a folder (USB stick / NAS) or Telegram (video); one folder per day, waits for the sound, 3 tries, test button.
  * 2.8.0: theft protection (Alarm & camping): sabotage alarm when the camera is covered or turned away (picture check,
    pauses while the head moves itself), optional motion sensor MPU-6050 (I2C 0x68: moved / knocked over), power cut
    while armed = alarm; when armed an urgent push with picture + siren.
  * 2.9.0: targeted deterrence (Light & sound -> Deterrence): own reaction for person, big animal, small animal, warm
    body - sound (new: high whistle, bangs / claps, or own sound files) and / or the white light flashing; duration, pause,
    also when disarmed (garden).
  * 2.10.0: sharing with a small logo: animal diary pictures, snapshots, recordings and timelapse videos (new share button
    in the recordings viewer) and the night report picture get a discreet strip "MoveEye" + what / when (switch:
    Recording -> "Shared pictures and videos with a small MoveEye logo").
  * 2.11.0: several devices: Cameras page -> "Other MoveEye devices": picture, armed / alarm, battery, last event of
    every device (home network or Tailscale), arm / disarm one or all, search in the network, own password per device.
  * 2.12.0: MQTT / Home Assistant (System & network): state, events and the alarm picture to an MQTT broker, commands back
    (arm / disarm, lights, snapshot); Home Assistant discovery (alarm panel, person / motion / animal / recording, battery,
    temperature, camera picture). Own small MQTT client (no extra package), optional TLS.
  * 2.13.0: demo mode (--demo): a drawn camping scene where a person, a dog or a bear walks by now and then - alarm,
    recording, diary, deterrence work as with a real camera; own settings folder, "DEMO" in the header, nothing that changes
    the computer (shutdown, Wi-Fi, updates, passwords ...). For trying it out or an online demo.
  * 2.14.0: SMS over an LTE stick (Notifications -> SMS): alarm (person, sabotage, warm body, noise) as a text message -
    by default only when there is no internet; ModemManager, AT commands or Huawei HiLink; pause + daily limit; test SMS.
  * 2.15.0: manual: new chapter "Privacy & security" (what is stored, what leaves the device and when, sound, privacy zones,
    legal hints CH / EU); --self-test (checks signatures, QR codes, web push encryption, the web pages) - also run
    automatically on GitHub for every new version.
  * 2.16.0: overview in the settings: the arrow of a topic turns green while its main function is on (e.g. night report,
    timelapse, backup, MQTT); a group's arrow is green when at least one of its topics is on. Window: green dot at the title.
  * 2.16.1: "Recalibrate / Reset counter / Reset settings" and the settings line moved from Controls to System;
    the settings line in German ("gespeichert 10:51", not "saved").
  * 2.17.0: full screen on tablet, phone and computer: the picture fills the whole screen, the joystick floats see-through
    at the bottom right (pale after 3 s, ⇆ = other side) with "centre" and "listen"; the phone no longer puts the stick
    below / beside the picture.
  * 2.17.1: phone held sideways: the full-screen stick sits higher (away from the swipe bar at the bottom edge), so it can
    be pushed down too.
  * 2.17.2: joystick: the point where the finger lands is the middle (no jump upwards when the finger is put on it),
    small dead zone while the finger rests.
  * 2.17.3: full screen: "other side" (⇆) moved to the top next to ✕ - on the phone held sideways "centre" no longer
    switched the side by mistake; more space between the round buttons.
  * 2.17.4: full screen: the round buttons next to the stick react reliably (the nearest button wins, the touch area is
    bigger) - on the phone they reacted only when touched below them; short flash as feedback.
  * 2.17.5: full screen: stick and buttons are placed inside the picture box instead of "fixed" to the screen - on the
    iPhone they reacted about 1 cm below where they were drawn.
  * 2.18.0: quick switches below the joystick (green = on): thermal overlay, mark objects, white light, IR light, follow
    person, patrol, record now (max. 10 min, red while recording) and photo into the recordings; also in operator mode.
  * 2.19.0: recordings and alarm pictures without the big red boxes: thin corner marks only (face stays visible), or none,
    or like before (Recording -> "Markings in recordings"); "Feedback to the developer" (anonymous, sent by the Pi, waits
    without internet); app mode: "Save settings" and other downloads go to the share sheet (no page without "back");
    "Recalibrate" also under Controls; the deterrence arrow is only green when a loudspeaker / light can react.
  * 2.20.0: compact controls: stick | quick switches (now also listen and the relays) | small things (speed, centre,
    calibrate, waypoints, stick / buttons) in one bar; tablet / computer: the picture always fits completely above it;
    duplicates removed (listen twice, snapshot = photo, pan / tilt twice); light and relay Off / On / Auto moved into
    their settings topics.
  * 2.20.1: controls bar: small things now next to the stick, quick switches on the right; groups spread over the
    full width in landscape.
  * 2.21.0: waypoints store pan and tilt; patrol moves both servos together in a straight line (shown as 24/60);
    old pan-only waypoints are taken over with the former patrol tilt.
  * 2.22.0: patrol route selectable: back and forth (1-2-3-2-1) or round trip (1-2-3-1); the patrol quick switch steps
    off -> back and forth -> round trip -> off and shows the mode; setting «Patrol route» in Patrol (web and window).
  * 2.23.0: waypoints drawn on the joystick background (numbered points, line in patrol order, dashed back to 1 for a
    round trip; brighter while the patrol runs).
  * 2.23.1: phone turned to landscape: the control column next to the picture is more compact (fits the screen height) and
    the picture is put in the middle of the screen reliably after turning (no scrolling up needed).
  * 2.23.2: relay quick switch can be switched back: it used the relay state from when the page was loaded and so always
    sent «on»; now on -> back to the mode before (mostly automatic), with a short message.
  * 2.24.0: controls: only the joystick - the arrow buttons and the «Stick / Buttons» switch were removed.
  * 2.25.0: the window on the Raspberry looks like the web page: header with dot, name, tabs (Live / Weather & system /
    Event log) and symbol buttons; the picture in a card; control bar with a round joystick (drag from where you press,
    orange ring = camera position, numbered waypoints), speed / centre / calibrate / waypoints and the same quick switches
    (thermal, marks, light, IR, follow, patrol 3-way, record, photo, one per relay); settings with search field, ⊞ / ⊟ and
    green arrows; adapts to small screens (800x480: compact header, controls folded first, picture never cut wider);
    relay rows moved to «Relays & schedule». Patrol status in words (web and window).
  * 2.25.1: the app icon (orange camera head) top left instead of the blue dot - web page and window.
  * 2.26.0: ⇆ next to the speed swaps the stick and the small buttons (left- / right-handed); on the phone in landscape the
    control column goes to the other side of the picture, in fullscreen the stick too (one choice per device; window: kept).
  * 2.27.0: always a live picture: phone and tablet upright show a small live picture in a corner as soon as the big one
    is scrolled away (the same picture moves, no second stream); tap = back up, drag = other corner, ✕ = away; red frame
    while a person is seen. Tablet landscape / computer: the picture column stays anyway (only the settings scroll).
  * 2.28.0: five languages: German, French, Italian, Romansh (Rumantsch Grischun) and English - web page, window,
    manual, setup assistant, push / SMS texts, quick start card, guest page; language menu instead of DE/EN (Ctrl+L
    in the window: next language); missing Romansh texts fall back to German. Two small surprises for Swiss users.
  * 2.29.0: night vision look: green image-intensifier picture with grain and dark corners, the thermal camera draws
    glowing outlines of warm bodies and (Thermal-90) their temperature; quick switch 🌙 and «automatically at night».
  * 2.30.0: GPS: the phone sends its location (https page), otherwise the place from the settings; photos, snapshots,
    timelapse and diary pictures get EXIF GPS data, videos a location tag (shown on the map in photo apps); the phone
    location also keeps sunrise / sunset right.
  * 2.31.0: temperature sensor: BME280 / BMP280 (temperature, humidity, air pressure, I2C 0x76/0x77) or DS18B20 (1-Wire
    GPIO 4) are found by themselves; shown in the header and under Setup; every 10 minutes a value is kept for the diary.
  * 2.32.0: diary: day overview for every day - persons, animals (best pictures), warm bodies, noises, recordings; 24-hour
    chart with temperature / humidity of the sensor, weather (Open-Meteo, off by default), rain and the events; sun, moon,
    place and the night report. Browse the days with ‹ › or the date.
  * 2.33.0: small improvements.
  * 2.34.0: recordings: filter by place (pictures within 2 km = one place, names from OpenStreetMap, can be renamed) and
    a map with all places (tap = preview, «show only this place»). The Bluetooth loudspeaker is no longer on the page
    «Cameras» (still under Settings -> Loudspeaker).
  * 2.35.0: small improvements of the live picture.
  * 2.36.0: settings: the location is either taken automatically from the phone or picked by tapping on a map
    (with place search and «my position»); replaces the two number fields.
  * 2.37.0: privacy: shared pictures and videos no longer carry the location (switch «Send the location along when
    sharing», off by default). Downloads and the ZIP keep it - they are for yourself.
  * 2.38.0: self-check: one traffic light per part (camera, AI, servos, thermal camera, microphone, loudspeaker,
    temperature sensor, location, clock, internet, push, memory card, CPU temperature, power supply, battery,
    password, https) with what to do; on the web (panel + header badge) and in the Pi window (Weather & system).
  * 2.39.0: settings «Simple / Expert» (simple: only the important ones, on the web and in the Pi window); button
    «Guard tonight»: switches on what a night needs, arms with the countdown and tells what is still missing.
  * 2.40.0: false alarms: mark a recording «was nothing» (animal, wind, light, rain, car, other); the recordings page
    then suggests matching settings (one tap to take them over) and can show only the false alarms.
  * 2.41.0: one-page quick guide for the campsite (5 languages, printable): set up, connect, evening, alarm, morning,
    when something does not work. The QR card is now called «QR codes for connecting».
  * 2.42.0: AI model with one tap: «Download AI model» (self-check, AI settings, Pi window) fetches the two model files
    (about 70 MB) into the data folder and switches the AI on - no commands needed any more.
  * 2.42.1: «download failed» message in all languages.
  * 2.42.2: AI model download from Google's storage address (the old address has no valid certificate); shorter error
    messages.
  * 2.42.3: the green arrows follow a switch at once (also in Simple), taken from the switches on the page itself.
  * 2.43.0: protection against crashes of the whole Pi: the AI runs at most a few times per second and slower when the
    Pi gets hot; every 10 s the program notes CPU temperature and power supply - after an unexpected end the self-check
    shows what it was like; two short runs in a row -> «safe start» (AI, thermal camera, night vision, IR light,
    patrol off) with a push message. The UPS shutdown needs plausible values and 3 minutes of running first.
  * 2.43.1: only one MoveEye at a time: started by hand while the autostart runs it in the background (without a
    window), the program asks and takes over with its window (the background service starts again when the window
    is closed). The web page notices when a switched-off Pi is back and reloads by itself.
  * 2.44.0: operator mode keeps a copy of all settings when it is switched on; unlocking with the PIN puts back
    everything that was changed in the meantime (not: armed / disarmed, camera position, location, own Wi-Fi).
  * 2.45.0: operator mode may change everything (also zones, schedules, waypoints, relays) - except what could lock
    you out: Wi-Fi / own Wi-Fi / network, web password, autostart, loading settings, «reset settings», update source.
    Unlocking with the PIN puts everything back.
  * 2.45.1: «Recalibrate» and «Reset counter» removed from System («↻ Calibrate» stays next to the stick).
  * 2.45.2: operator mode button shows when it is on (since when) and ends it with the PIN; the header badge too.
  * 2.46.0: backup: the first picture of an alarm goes off the device at once (not only the clip at the end); clips
    too big for Telegram are made smaller instead of skipped; the self-check shows the backup.
  * 2.47.0: zones: «line» (a person crosses it - in both directions or only in the arrow direction) and «dwell area»
    (a person stays longer than N seconds); message in the log and - when armed - a push message with picture.
  * 2.48.0: storage: the self-check shows where the program and the recordings are (SD card / SSD / USB); the
    recordings can be put on an SSD or USB drive (Settings -> Recording, existing ones are moved over); if the drive
    is missing at a start, the memory card is used and the self-check says so.
  * 2.49.0: continuous recording (off by default): all the time with few pictures per second in 10-minute pieces,
    kept for N hours; the recordings page shows a 24-hour timeline with the alarms marked - tap to watch.
  * 2.50.0: picture for other programs (Home Assistant, Frigate, Blue Iris, VLC, NAS recorders): a secret address
    for the video (MJPEG) and a still picture, no login needed; optionally RTSP (H.264) if mediamtx is installed.
  * 2.51.0: System: bars for memory (RAM) and storage; the buttons are in small fold-out groups. Message texts:
    one card per message with bigger fields, tap to insert a placeholder, «standard text» and a preview.
  * 2.51.1: settings: a third button «open the groups only» (all groups open, their topics closed = overview).
  * 2.51.2: message texts: every message (person, pre-alarm, thermal, noise) folds open and closed.
  * 2.51.3: the settings search with its three buttons stays at the top while scrolling.
  * 2.52.0: thermal camera settings in three parts (alarm / picture / camera & alignment); a button left of the
    settings search hides the whole settings column (a tab at the right edge brings it back).
  * 2.53.0: every settings topic has its own symbol (web and window); the camera picture can be turned
    (90° / 180° / 270°) and mirrored - for a camera mounted sideways or upside down.
  * 2.54.0: extra sensors (new group «Sensors»): motion detector (PIR), door / lid contact and gas / smoke module on a GPIO,
    433 MHz radio sensors (RTL-SDR stick + rtl_433), Zigbee sensors (Zigbee2MQTT over MQTT) and Bluetooth tags
    (RuuviTag: moved / out of range). Alarm when armed or always (gas); a PIR wakes the power saving mode.
  * 2.55.0: storm warning (Sensors): push message when the air pressure falls fast (BME280), when a wind meter
    (anemometer on a GPIO) measures strong wind, or (optional) when the forecast expects gusts.
  * 2.56.0: own GPS module (USB / serial, or gpsd): location without the phone; theft tracking - when the armed device
    is carried away, an alarm and then its position (map link) every 5 minutes.
  * 2.57.0: «Talk» as a quick switch in the camera control - safe against an accidental press: tap once to unlock
    (6 s; a long press does not unlock), then hold to talk. It replaces the unprotected big button next to the joystick.
  * 2.58.0: «Mask» as a quick switch in the camera control (web and window): shows the motion mask over the picture.
  * 2.58.1: the motion mask keeps the picture as bright as it is and only tints the moving parts in a soft red.
  * 2.58.2: self-check: the loudspeaker hint is shorter.
  * 2.59.0: lens check - push message when the picture stays blurred and flat for 15 minutes (dew, dirt, spider web);
    temperature alarm (e.g. a pet in the caravan): push when it gets too hot or too cold, and when it is fine again.
  * 2.60.0: event report as PDF (recordings: 📄): pictures, time, place with map link, device, the log around the
    event and a checksum of the video - for the police or the insurance. No extra program needed.
  * 2.61.0: announcement from text (Loudspeaker): the Pi speaks a typed text, offline (pico2wave or espeak-ng);
    it can be saved as an own sound and then used for the siren / deterrence.
  * 2.62.0: solar panel (Sensors): an INA219 current meter shows watts, volts and today's yield; night forecast -
    does the battery last until sunrise? (self-check, and a push message in the evening when it will not).
  * 2.63.0: several users (System → Users): own login per person with a role - «Operate» (arm / disarm, lights,
    camera, talk; no settings) or «View only». The web password stays the administrator. The log shows who did what.
  * 2.64.0: hardware check step by step (System → Help and setup): camera, movement, AI, thermal camera, servos,
    microphone, loudspeaker, lights, push message and every extra sensor - each step checks itself where it can.
  * 2.65.0: animal species (AI detection): a second AI model (ONNX, e.g. for fox, badger, wild boar, marten, deer)
    looks at every animal the first AI finds; the species appears on the picture, in the log and in the diary.
    The model is not included - it is installed from an address (URL) or copied into the models folder.
  * 2.66.0: the guide (all five languages) describes the new parts: sensors, storm warning, GPS, solar, turning the
    picture, mask and talk tiles, lens check, announcements, animal species, PDF report, users, hardware check.
  * 2.67.0: when MoveEye starts in the background (autostart), a small message appears on the Pi's desktop
    with the address of the page (waits for the desktop after booting; can be switched off under Setup).
  * 2.68.0: Waveshare UPS HAT (E) (4 x 21700, for the Pi 5): found by itself at I2C 0x2D - charge level, time left
    and charging from its battery chip, the 4 cell voltages, USB-C input; power cut / back and safe shutdown as before.
    The «Listen» quick switch lights up green while listening (it never did).
  * 2.68.1: UPS HAT (E): the state register read as in the Waveshare register manual (bit 7 charging, bit 6 fast
    charging, bit 5 power at the input); the chip is recognised by its ID (0x0A).
  * 2.69.0: simulator connection: one button (quick switch «Simulation», F9 in the window) switches to a separate
    simulation program (motionwatch_simulator.py): its two cameras and thermal camera become the sources, MoveEye
    sends servos, lights, relays and sound, and takes day / night, temperature, pressure, wind and sensor events from it.
    Switching off brings the real cameras back.
  * 2.70.0: the simulator is inside MoveEye (signed with it): «Install simulator» puts it on the Pi with a menu
    entry and a desktop icon, «Start» / «Stop» runs it on the Pi; «Download (ZIP)» for a PC.
  * 2.71.0: simulator 2: real 3D view into a 360° world (own 360° photo possible), clock with fast time, moon and stars,
    rain / fog / snow, wind in the trees, cars with headlights, insects in the IR light, dew and spider web on the lens,
    covered camera, auto exposure and night noise, own cut-out photos as visitors, a ready-made night test.
  * 2.72.0: during the simulation nothing is saved: no alarm videos or pictures, no continuous recording, no timelapse,
    no photos, no diary entries, no backup. Push messages still come (to test them), marked «[SIM]».
  * 2.72.1: switching the simulation off no longer starts a recording: the alarms of the simulation are forgotten and
    the real camera first learns its picture for 30 seconds (no recording, no alarm during that time).
  * 2.73.0: Simulator 3 - updates itself (on the Pi when MoveEye starts, on a PC when it connects: it fetches the new
    version from MoveEye, checks the checksums and restarts); much more real: a distance for every pixel, light that
    falls off with the distance, haze and fog, ground pattern, clouds, sun, stars, better figures, lens distortion, glare;
    thermal picture with physics (cold clear sky, ground warmed by the sun and cooling at night, warm walls, clothes, engine).
  * 2.74.0: much less CPU during the simulation: MoveEye fetches only 6 pictures per second (adjustable, fixed camera and
    thermal picture half of it), the simulator draws every picture once for all viewers (its window shows the fetched ones),
    smaller simulator pictures (960x540, --hd for the big ones), pre-made picture noise.
  * 2.74.1: simulation with CPU saving: the AI runs only half as often (smoother CPU load when somebody is in the picture).
  * 2.75.0: simulator video scenarios: a 360° video (or a normal video) instead of the drawn world - real pictures, the cameras
    look around in it with the servos, big videos are made smaller once, rough thermal picture (what moves is warm),
    optional sensor events per video second (.json next to the video).
  * 2.76.0: the camera can also follow animals and other movement when no person is in the picture (also animals the AI does
    not know): it must go in one direction for 2 s, swinging branches are let go, off in strong wind; once chosen the animal is
    followed by its look while the camera turns. Video scenarios of the simulator chosen, played, deleted and uploaded from the
    web page. Simulator: the camera tilt was upside down (fixed).
  * 2.77.0: simulator control on the web page for every simulator (CONTROL protocol 1: the simulator describes its scenarios,
    sliders, choices, switches and buttons itself - ready for a later 3D simulator on a PC); three example 360° video scenes
    (forest at night, car park at night with a thief, misty camping morning) made by the simulator itself; a running simulator
    now also restarts when MoveEye has already put the new files in place.
  * 2.78.0: header shows how many watch right now: every browser with the page or a guest link open, plus the window on the
    Pi screen (when it is not minimised); the tooltip splits web / Pi screen.
  * 2.79.0: the quick switches below the joystick can be chosen and arranged («Arrange» tile: tick, ▲ ▼, reset) - web page
    and window; the viewer count moved to the right in the header.
  * 2.80.0: page /preview: the web page as on a phone or a tablet, upright or across, with or without full screen (button in
    the simulators and in the simulator section); the page may be shown in a frame of its own origin only (SAMEORIGIN).
  * 2.81.0: simulators are found by themselves: every simulator announces itself every 2 s (UDP 8764), MoveEye lists
    them («Use») and - with «find by itself» on and no working connection - takes over the address (a PC before the Pi);
    simulator requests never go through a proxy.
  * 2.82.0: simulator section tidied up: status with statistics (connected for, response time, camera / thermal pictures
    per second, messages, sensor events, errors), «Simulators in the network» with «Search now» (asks every address of the
    own network, progress and result), per simulator: seen since, last message, number of messages, response time;
    settings and tools folded away.
  * 2.83.0: System: size of the project (program file, lines, data, settings, recordings, simulator), running time, memory,
    Python version, Pi model and operating system.
  * 2.84.0: New page "Tools": network scanner (makers, names, warning about new devices, "am I at home" with automatic
    arming), Wi-Fi surroundings with the best channel, internet test, security check, Bluetooth scanner with tracker warning,
    focus assistant, servo test, loudspeaker / microphone test, memory card test, diagnosis package without secrets, power calculator.
  * 2.85.0: Second Wi-Fi adapter (USB stick): repeater (own Wi-Fi + internet from another network at the same time), change to
    another known network when the internet is gone, push message when it is back, devices in the own Wi-Fi without internet,
    Wi-Fi guard (alarm on jamming / deauthentication, needs a stick that can listen), adapter list with chip and abilities.
    Tools page tidied up: groups, every tool folds up and shows its last result. Fix: the Wi-Fi search of the settings works again.
  * 2.86.0: The 3D simulator for Windows can be downloaded from the Pi: /sim/simulator3d.zip (button under Simulator → Tools).
  * 2.87.0: Tools page redesigned, calmer: list of the tools on the left (with status), one tool at a time on the right; on a phone
    first the list, then the tool with a back button. Plain line icons, switches instead of check boxes, no empty boxes.
  * 2.88.0: Download of the 3D simulator 3D-1.4: it starts without sending; the switch «An MoveEye senden» in its window
    turns sending on.
  * 2.89.0: Tools: «Full power for the tools» - MoveEye rests for 10 to 120 minutes (camera, detection, AI, extra cameras;
    a recording is finished first), the web page and the tools keep running; it comes back by itself or with «Resume now».
  * 2.90.0: 3D simulator 3D-1.5 for download: six scenes to switch (camping place, forest, car park, garden with house, a funny
    place with a bench, carousel and ducks, wildlife watching with a high seat and a feeder) and a bloodless rifle for the
    wildlife watching (only animals: a hit animal hops, sees stars and runs away; aim also with the head camera).
  * 2.90.1: 3D simulator 3D-1.6: starts with the simple graphics (OpenGL), so a double click on the .exe works on PCs where the
    Vulkan graphics closed the window at once; the nicer Vulkan graphics with «Start mit Vulkan-Grafik (schoener).bat».
  * 2.90.2: 3D simulator 3D-1.7: it looks for a newer version on GitHub before it starts and offers «Jetzt aktualisieren»
    (download, check, replace itself, start again) or «Ohne Update starten».
  * 2.90.3: 3D simulator 3D-1.8: in a virtual machine (VMware, VirtualBox) it starts again with the ANGLE graphics by itself -
    the OpenGL driver there showed only the sky.
  * 2.90.4: 3D simulator 3D-1.9: «MoveEye auf diesem PC» - the simulator runs MoveEye itself on the Windows PC
    (Python and MoveEye are fetched once), so the phone / tablet simulator works without a Raspberry Pi.
  * 2.90.5: 3D simulator 3D-1.10: the Python download for «MoveEye auf diesem PC» uses the curl of Windows (it failed with
    the own download of the simulator); clearer error messages.
  * 2.90.6: 3D simulator 3D-1.11: «MoveEye auf diesem PC» takes the cameras from the simulator (the picture was black);
    the phone simulator starts with the normal start page.
  * 2.90.7: 3D simulator 3D-1.12: button «Nach Updates suchen» in its window (check and install at any time); faster updates.
  * 2.90.8: 3D simulator 3D-1.13: updates from far away (switch «Neue Versionen automatisch installieren» and a button, also in
    the simulator control on this web page); its window in the look of MoveEye; switches and the joystick work in its
    phone simulator; lighter in virtual machines; the rifle goes off when leaving the wildlife watching.
  * 2.90.9: The download of the 3D simulator for Windows (ZIP) is now a button right under «Search now» in the simulator section
    (before hidden under Tools); the desktop window shows its address for the PC browser in the simulator line.
  * 2.91.0: 3D simulator 3D-2.0 (big update): toolbar, search and «Einfach | Experte» like MoveEye; visitors as small
    pictures to drag into the world; people and animals walk around objects; smoother movement, finer objects, grass and
    flowers; new visitors (child, jogger, hare, hedgehog, dog walk, deer herd, birds); new visitor settings (also here in the
    simulator control).
  * 2.92.0: Fix: plugging in a second Wi-Fi adapter made the Pi unreachable (the repeater switched itself on and took the
    built-in adapter away from the home Wi-Fi). Now the repeater only runs when switched on by hand, the connected adapter keeps
    its connection, and it switches itself off again when the Pi has no connection for 2.5 minutes. New tab «Simulator» in the
    header: everything about the simulator on one page (switch, statistics, connection and search, picture, the control of the
    simulator, computing power, programs and downloads, short guide).
  * 2.92.1: Download of the 3D simulator 3D-2.1: minimizing makes it a small box in the corner (it keeps drawing pictures -
    before, MoveEye only showed «CONNECTING…»); while it sends, the PC does not go to sleep.
  * 2.92.2: Tab «Simulator»: the live picture is at the very top and moves (like on the live page); scrolled down, it shrinks
    into a corner (tap: back up, drag: other corner, ✕: away).
  * 2.92.3: 3D simulator 3D-2.2: starts with the PC (also small in the corner and without signing in, see its group «Start mit
    dem PC»). Simulator control: when the simulator brings new settings, they appear at once and the open groups stay open.
  * 2.92.4: 3D simulator 3D-2.3: it only calculates while its window is open or MoveEye is connected (saves power); its
    small box shows the CPU of the whole computer, of MoveEye and of the simulator (MoveEye measures and sends it).
  * 2.93.0: Clap switch (Light & sound): 2, 3 or 4 claps switch a relay, the white / infrared light, take a photo, record
    or arm / disarm; beep as answer, practice mode, only when not armed (adjustable). «Bless you!»: a small sound recognition
    model (YAMNet) recognises sneezing and the loudspeaker answers (spoken words or an own recording, uploaded from the
    phone); quiet at night; sneezes of the day in the diary. Tab «Simulator»: the sections fold up with arrows.
  * 2.93.1: Download of the 3D simulator 3D-2.4: game «Unentdeckt ans Ziel» for up to 4 players with their phones (own view,
    joystick, crouch, crawl); the simulator is the referee. Its settings appear in the simulator control (group «Spiel»).
  * 2.93.2: Download of the 3D simulator 3D-2.5: more realistic camera pictures (grain at night, raindrops on the lens, insects
    in the light at night - real false alarms to test); game: one player can be the guard (sees through the head camera),
    stones to distract, crystals to collect, lives, a microphone hears running; the referee works like a real detection.
  * 2.93.3: For the 3D simulator 3D-2.6: MoveEye tells the simulator what it detects (persons, animals, motion, noise) -
    for its test run with report (detection rate, reaction time, false alarms) and the game mode «MoveEye decides»;
    without a real microphone the noise alarm uses the sound of the simulated world. Its CPU is measured as before.
  * 2.93.4: Download of the 3D simulator 3D-2.7: nicer people (face, build, clothes), natural walking, activities, headlamps and
    phone lights at night; animals jump, hop, root and sniff.
  * 2.93.5: Download of the 3D simulator 3D-2.8: nicer animals (shaped body, darker back, neck, ears), people reach for the door
    handle.
  * 2.93.6: Download of the 3D simulator 3D-2.9: flags and laundry in the wind, chimney smoke, fireflies (all can be switched
    off); fixed: rain was missing in the camera pictures since 3D-2.6.
  * 2.93.7: Download of the 3D simulator 3D-3.0: game with two teams, team signals, choose your look (cap, hood, backpack,
    camouflage); figures react (startled, cheering, throwing).
  * 2.93.8: Download of the 3D simulator 3D-3.1: game mode team against team (robbers and guards, roles swap), rescue from the
    jail, team goal, bonus for a good distraction.
  * 2.93.9: Download of the 3D simulator 3D-3.2: game goal capture the flag with two teams.
  * 2.93.10: 3D simulator 3D-3.3: shadows are no longer black on some graphics cards (sky light as ambient colour), softer
    shadow edges.
  * 2.93.11: 3D simulator 3D-3.4: real place from the map (Switzerland: swisstopo terrain and aerial picture, OpenStreetMap
    buildings), sturdier update.
  * 2.93.12: Simulator control: group symbols and sub-headings (3D simulator 3D-3.5 with a tidied panel).
  * 2.93.13: 3D simulator 3D-3.6: mouse control (move, turn, zoom, select and carry visitors).
  * 2.93.14: 3D simulator 3D-3.7: camera pictures stay visible while the panel scrolls.
  * 2.93.15: 3D simulator 3D-3.8: real sun path for place and season, mountain shadows, game on real places.
  * 2.93.16: Simulator control looks like the panel of the 3D simulator (cards with symbols, parts, search, Simple / Expert) and
    a swisstopo map to choose a real place (3D-3.9).
  * 2.93.17: 3D simulator 3D-3.10: real 3D buildings of swisstopo at real places.
  * 2.94.0: NEW: mover (optional tracked vehicle): second stick on the web page (also full screen) and in the window, settings
    Camera & servos -> Mover (Motor HAT with PCA9685 + TB6612 found by itself, top / turning speed, gentle start, invert / swap
    tracks, stops after 0.6 s without a command); the 3D simulator 3D-3.11 can simulate it.
  * 2.94.1: 3D simulator 3D-3.12: overview map.
  * 2.94.2: 3D simulator 3D-3.13: new scene «hiding game» with many hiding places, more hiding places in all scenes
  * 2.94.3: 3D simulator 3D-3.14: place wizard (surroundings detected, presets for objects, objects that fit the surroundings)
  * 2.94.4: Mover stick can be shown in the simulation even without a mover or motor driver (setting, look only); 3D simulator
    3D-3.15: drive the mover in the simulator, report on the 3D buildings
  * 2.94.5: 3D simulator 3D-3.16: after an update it starts again as it was (sending or not, small box / icon, size and place
    of the window). Simulator search: the number counts simulators (not addresses), also ports 8767 / 8768 (a second simulator),
    a hint when a simulator is missing.
  * 2.95.0: second simulator «Python world simulator» (simulator_python/) as an alternative to the 3D simulator: download button
    (/sim/simulator_py.zip, fetched once and checked like the 3D one), tested with its settings in the tab Simulator.
  * 2.95.1: «Simulators in the network» shows the computer name next to each simulator (the simulator tells it, else the
    router's name service is asked once). 3D simulator 3D-3.17 (tells its computer name), Python world simulator PY-1.1.
  * 2.95.2: Live view: the simulator control (the same switches as in the simulator) under the picture while the simulation
    is on. Driving with the second stick switches the simulator's vehicle on by itself (3D simulator «Mover simulieren»).
  * 2.95.3: Live view: the window of the 3D simulator (map, compass, view buttons Frei / Kamera 1 / Kamera 2 / Wärmebild /
    Karte / Zum Kopf / Von oben) in the simulator control, operated with mouse, finger or keys (/sim/view.mjpg; 3D-3.18).
  * 2.95.4: pan up to ±180°: new setting «Pan servo: turning range» (180 / 270 / 360°), the pan limit goes up to half of it.
    The simulator gets the real angle (before, a tilt limit of 60° was shown as only 40° in the simulation).
  * 2.95.5: tab Simulator: button «Update the simulator» next to «Switch the simulation off» (blue with the version number when
    a newer 3D simulator exists); the simulator installs it and starts again by itself.
  * 2.95.6: tab Simulator: the picture at the top shows the simulator window (map, compass, view buttons) and is operated
    with mouse / finger / keys; switch «Simulator window» / «Camera picture» above it.
  * 2.95.7: 3D simulator 3D-3.19: the simulator window also works while the simulator is the small box on the PC.
  * 2.95.8: tab Simulator: installed and newest simulator version (looked up in the project once an hour), a warning with
    what is new when an update is there; the header shows «SIMULATION · ⟳ Update 3D-x.y» too.
  * 2.95.9: tab Simulator: «Connection» right under the picture, the picture as big as the screen allows, full screen
    button ⛶ for the picture (simulator window or camera picture).
  * 2.95.10: tab Simulator: order Connection, status, picture. The simulator window is fetched picture by picture (never
    a growing delay). Finger on the picture: scrolls the page, a tap clicks; with ✋ the finger controls the simulator.
  * 2.95.11: tab Simulator: the game of the 3D simulator (open / close, QR code and address, big QR code to photograph).
    Touch controls on the simulator window (✋ or full screen): left stick = fly, right stick = look around, ▲ ▼. 3D-3.20.
  * 2.95.12: game wizard in the tab Simulator: game type, goal, difficulty (beginners / normal / pros), start - with the
    rules; «Like last time» starts with the settings of the last game.
  * 2.95.13: tab Simulator: the status can be folded (arrow on the right); the arrows are green when what is inside works /
    is switched on. Game wizard: power-ups. 3D simulator 3D-3.21: more natural movements, power-ups, the last minute.
  * 2.95.14: spectators: over the simulator window the time, the players with their «seen» meter, what happened and at the
    end the result (📊 on / off). Game wizard: spectator camera (3D-3.22 flies over the field by itself).
  * 2.95.15: 3D simulator 3D-3.23: the game page on a phone lying on its side tidied up, full screen help for the iPhone.
  * 2.95.16: game wizard: «Open the game & show the QR code» shows its progress, errors of the simulator in the wizard,
    and the QR code at once.
  * 2.95.17: CPU of the PC the simulator runs on (tab Simulator, header «SIMULATION · PC 45 %»). The simulator is updated
    by itself when a newer version is there (switch in «Connection»). 3D simulator 3D-3.24: human crouching and crawling.
  * 2.95.18: game (3D-3.25): «caught» photos and gallery, hiding places, decoy, night round with torches, random events,
    checkpoints, ranking of the evening with records, handicap per player - in the wizard (Extras), the game card and the
    spectator view.
  * 2.95.19: trusted devices (a browser that logged in once stays logged in, also after updates; list in Users,
    removable; a new password logs all out). Power mode 🚀 (counterpart of power saving: every picture through the AI,
    best stream, simulator at full speed, processor governor «performance»; switching off restores everything).
    Small camera live picture inside the simulator window (📷). 3D simulator 3D-3.26.
  * 2.95.20: tab Simulator: the simulator window uses the whole screen width; the small camera picture sits top right
    (no longer over the control stick and the arrow buttons).
  * 2.95.21: tab Simulator: the fold arrow of the status sits in the title line (on the phone it stood alone below the
    button) and is hidden while the simulation is off; «Computing power» turns green only when «Save CPU» is on.
  * 2.95.22: tab Simulator: «Test run and optimization» - the 3D simulator (3D-3.27) plays a fixed test (standard, short,
    difficult conditions, night), MoveEye judges it (persons found, reaction time, false alarms by cause, score) and
    proposes better settings: take over one or all, undo, «take over and test again», or «optimize automatically» (keeps
    a change only if the next run is better); earlier runs with a bar chart. Game: «Team against MoveEye» (floating
    «Caught!» button on the live page), a task for every round, ranking of the week. 📱 phone as a window (motion sensor).
  * 2.95.23: new app icon (radar eye) with a choice of 7 (settings → Setup → App icon; also the old orange one); iPhone /
    iPad home screen: a hint how to renew the icon. The simulators are called MW Sim · Basis, MW Sim · 3D, MW Sim · Welt
    (Anna), each with its own symbol. 3D simulator 3D-3.28.
  * 2.95.24: Python world simulator PY-1.2 (Python: computer name, panning up to ±180°); «pan_range» in the state for the
    simulators.
  * 2.95.25: the simulation goes on by itself when a simulator is online (and off again 60 s after the last one is gone;
    switch «Switch the simulation on by itself»); CPU of a simulator's PC in the list before the simulation is on
    (3D-3.29); power saving also saves in the simulation; the radar sweep turns in the page header.
  * 2.95.26: Pushover as an extra way for alarms (emergency = critical alert on the iPhone, rings also when muted);
    «simulation on by itself» is off by default on a Raspberry Pi; the simulator calculates slower while MoveEye
    saves power (3D-3.30); MW Sim · Basis 3.7 (new name and symbol).
  * 2.95.27: FIX - since 2.95.25 a few settings were missing from the defaults (simulator auto update, network watch,
    presence): errors on some pages. New: a keyword at the start of every message (MW-ALARM, MW-WAERME …) for iPhone
    shortcut automations, e-mail as a way for messages, shortcut addresses (/k/<key>/arm, siren_off, light_on, photo.jpg …).
  * 2.95.28: test runs flow back into the development: «Report for the development» (ZIP with versions, settings,
    results, causes and pictures - no secrets; for the chat or GitHub feedback/), pictures of every false alarm and missed
    person (3D-3.31), comparison with the last run of another MoveEye version, test run every night (optional).
  * 2.95.29: game corner for game nights (Tools → Leisure): guests join with the phone via QR code - quiz with buzzer,
    werewolf with narrator, drawing and guessing, connect four, dice and timer, scores. Game collection (8 free open-source
    browser games, 13.5 MB, offline). In the own Wi-Fi without login at /spiele. Fix: 'random' was not imported.
  * 2.95.30: tool «USB devices» (maker, model, type, speed, power need, driver, serial number and what the Pi made of it:
    Wi-Fi card, drive, camera …; newly plugged devices are marked; hints for USB 3 in a USB 2 socket and high power need).
    Update with a progress bar: real download progress, check, restart (estimated from the last restarts).
  * 2.95.31: the game corner has its own tab in the header. New button «Rest mode: only game server»: camera, detection
    and alarms pause, the Pi gives all its power to the games; ends by itself when the game corner closes.
  * 2.95.32: game corner: six new games for the phones - Stadt-Land-Fluss, estimating, explaining words (taboo), who am I,
    reaction, battleships. Game collection GS-1.1 with 15 games (new: Tetris, Pong, Dino run, and own games snake,
    minesweeper, sudoku, memory). Typed text is kept when the page updates.
  * 2.95.33: security and stability review. Camera loop restarts itself after an error (push after 5 errors), camera loss
    finishes the recording and tells the owner; damaged settings file -> backup copy instead of defaults; settings saved
    atomically; a new version that does not start is not installed again; update key never follows a redirect elsewhere;
    pages of other web sites cannot send commands (CSRF); viewers cannot move the clock by years or switch Tailscale HTTPS;
    alarm push tried 3 times, then SMS; the Wi-Fi password is not overwritten by a wrong one, the own Wi-Fi comes back
    after a failed switch; MQTT robust and disarm via MQTT announced; diagnosis package without secrets; optimizer
    restores the settings after an interruption; simulator never switches on by itself while armed; game corner: player
    keys secret. Encoders: a missing USB disk no longer disables them, memory use limited.
  * 2.95.34: review part 2. Mover: a clock set back no longer drives at full speed, motors stop on error / program end;
    battery shutdown tried again; a lost temperature sensor is reported; motion sensor and sound player robust; solar meter
    on the servo board address detected. Simulator control icons escaped (XSS); live pictures of rebuilt tiles stop their
    stream. Recordings: ZIP only with free space and without leftovers, share copies deleted with the recording, starring
    during a recording works, drive change never moves the running recording, unplugged drive under /media or /mnt is not
    used, loop pieces never overwritten, PDF report not while writing; import cannot move the recordings folder; diary keeps
    starred entries; operator mode also locks users, trusted devices and shortcuts.
  * 2.95.35: clock jumps (Pi without clock battery) no longer break timers and cool-downs; health list with detection loop,
    recording, continuous recording, background tasks and I2C conflicts - push message when something important fails
    while armed; alarm outbox: alarms that could not be sent are kept and sent later (also after a restart), «+N more
    detections»; live pictures limited (16, 6 per device), security headers, upload limit; browser games from their own
    port (web port + 2, only in the own Wi-Fi); one central list of what viewers may read; «Test all channels»; push
    address and I2C addresses checked when saved.
  * 2.95.36: game corner: «🚪 Leave» button on the phone page (also inside every game), «✕ Back» in every game of the
    collection; after joining the page shows the game at once (it waited up to 20 s). Collection GS-1.2 (Hextris without
    share buttons). 3D simulator 3D-3.32: the mover stick sits next to the control panel instead of under it.
  * 2.95.37: 3D simulator 3D-3.33 (new sky with clouds, stars and moon, four graphics levels, lightning, realistic
    infrared night picture - persons near the camera are now seen at night).
  * 5.51.0: Probe-Version, nur für den Vorlauf
  * 5.50.0: MoveEye mit einem Bluetooth-Controller wie dem Kanex steuern, am iPhone oder direkt am Pi: Kopf, Foto, Video, Rad
    für Licht und mehr, ganze Menüs, Not-Aus
  * 5.49.0: Einstellungen als eigene Seiten mit «‹ Zurück», das Wichtige zuoberst, auf dem Tablet läuft das Livebild als Spalte
    daneben mit (freigegeben, Nr. moveeye-9 und moveeye-13)
  * 5.48.1: Der Kopf kommt nach dem Folgen immer an seinen Platz zurück, auch wenn jemand nur ganz kurz im Bild war (gemeldet
    vom Test «Heute Nacht bewachen»). Live-Seite: ✕ gleich nach dem Start einer Geschichte gilt, das grosse Bild bleibt zu
  * 5.48.0: Live-Seite: «Spielen» zeigt alle Spiele und Geschichten des Simulators, das Bild wird gross, Controller am Handy,
    Tablet oder direkt am Pi. Zeitstrahl in «Über MoveEye», Funktionsliste und Homepage nachgeführt (freigegeben, Nr. moveeye-7,
    moveeye-10, moveeye-11, moveeye-12)
  * 5.47.0: Live-Seite mit Simulator: grosses Bild, quer über den ganzen Schirm, Sticks für Kopf und Mover, «Einstellen» für
    Szene, Uhrzeit und Wetter, alles andere unter «Mehr»
  * 5.46.0: Pi-Fenster aufgeräumt wie die Webseite: Fach «Ausgeschaltet», kurze Fenster, ein Zustand mit Punkt · «Nochmals
    prüfen» am Feuer löst keinen Voralarm mehr aus · Spurlos: Das iPad führt mit Laterne Funzel durch das Spiel, auf Wunsch mit
    Stimme · Homepage: Knopf für Kapitel 8
  * 5.45.0: «Einstellungen» und «Schutz» aufgeräumt: Fach «Ausgeschaltet» zuunterst in jeder Gruppe · Fenster ausgeschalteter
    Themen sind kurz, deine Werte bleiben · Zeile und Fenster zeigen denselben Zustand (grün läuft, gelb fehlt etwas, grau aus)
    · Wärmebild, Regen/Wind/Schwachlicht und Status-/Lade-LED sind je eine Zeile
  * 5.44.0: Spurlos: das iPad eröffnet den Raum und zeigt den QR-Code, die Handys wählen Agent oder Jäger
  * 5.43.0: Spielecke: neues Spiel «Spurlos», allein oder mit bis zu 4 Handys und Monitor
  * 5.42.1: Drei kleine Fehler behoben: Die Karte öffnet sich auch, wenn sie beim Antippen noch lädt. Fehlen die Zusatzdaten,
    zeigt das Tagebuch «Noch keine Einträge» statt eines Fehlers. Das Prüfen und Überwachen der Glut löst keinen Alarm mehr aus.
  * 5.42.0: 3× aufs Logo tippen zeigt auf Wunsch eine selbst eingefügte HTML-Seite unten auf dem Bildschirm, auch ohne Internet.
    Einfügen und Löschen bei der Adresse der Anzeige (nur der Besitzer, höchstens 300 KB), sehen können sie Besitzer und
    Familie. Sie ist abgeschottet (kein Zugriff auf MoveEye, kein Abruf nach aussen), MoveEye bleibt bedienbar und jeder Alarm
    liegt darüber. Ohne eingefügte Seite bleibt alles wie bisher. Anleitung in fünf Sprachen.
  * 5.41.0: Die grüne Pulslinie oben links ist jetzt auf jeder Seite mit Kopfzeile, auch bei Mehr, Verlauf, Kameras und
    Anleitung. Seiten ohne eigene laufende Abfrage fragen den Pi jede Sekunde kurz (nur solange man sie sieht, immer nur einmal
    aufs Mal, Zeitlimit 6 s). Anleitung in fünf Sprachen.
  * 5.40.0: Startseite: Puls unter der Versionsnummer. Er schlägt grün mit jeder neuen Antwort des Pi, nach 3 s ohne Daten
    orange und still, nach 8 s rot mit den Sekunden statt der Nummer; der Punkt bei LIVE macht mit, auch im kleinen Bild. Die
    Seite fragt immer nur einmal aufs Mal, mit Zeitlimit 6 s, darum stauen sich keine Abfragen mehr, wenn das Netz hängt.
    Anleitung in fünf Sprachen.
  * 5.39.0: Neue Seiten «Letzte Nacht» (Verlauf beginnt damit: was war, in einem Satz, mit Bild und Zeitband), «Akku reicht bis
    …» (Akku-Anzeige antippen) und «Verbindung» (WLAN, Handy-Hotspot und eigenes WLAN, Rückfrage vor jedem Wechsel). Alarme
    kommen auch bei schwachem Netz schnell an: zuerst mit Bild, sonst sofort als Text; Strom- und Akku-Meldungen warten, bis das
    Netz da ist. Nach einem Stromunterbruch startet MoveEye mit den eigenen Einstellungen, auch mit voller Speicherkarte, und
    meldet, von wann bis wann es aus war. Status fürs Büro mit letztem Alarm, Stufe, Anzahl Probleme, freiem Speicher und Strom.
    Web und Pi-Fenster, fünf Sprachen.
  * 5.38.0: «Heute Nacht bewachen» zeigt nach dem Antippen ein Fenster mit Countdown, «Ist das Feuer aus?» und dem Nachtwetter
    (Warnung bei Regen, Schnee, Frost und Böen ab 50 km/h) und wieder sichtbar, was noch fehlt; der Schutz startet immer sofort.
    «Nochmals prüfen» von Hand geht auch bei laufendem Schutz. Web und Pi-Fenster, fünf Sprachen.
  * 5.37.0: Stil «Kacheln» jetzt auch im Fenster am Pi: «Einstellungen» und «Mehr» als grosse Felder, «Einstellungen» lässt sich
    mit dem Finger rollen. Einstellungen im Browser: Die Knöpfe «QR-Code zeigen», die «?»-Hilfen und «Ferien vorbei: Aufnahmen
    löschen» sind bei jedem Aufruf da, das ✕ im Adressfeld sitzt richtig. Das Fenster «Neu in dieser Version» bleibt zu, wenn
    auf der Seite schon getippt oder gescrollt wurde, und kommt auf der nächsten Hauptseite.
  * 5.36.0: Stil «Kacheln» jetzt auch auf den Unterseiten der Webseite: Digitaler Rucksack, Wetter, Radio, Almanach, Bauen,
    Anleitung und weitere Seiten im gleichen Look (runde Felder, Linien-Symbole, hell und dunkel). Gästeseite und Spiele
    bleiben, wie sie sind; «Klassisch» und «Liste» sehen aus wie bisher.
  * 5.35.0: Neuer Stil «Kacheln» für die Webseite (Einstellungen › Darstellung › Stil): die Hauptmenüs als grosse runde Felder
    mit Linien-Symbolen und kurzen Texten; «Einstellungen» bleibt eine Liste. Der bisherige Stil «Apple» heisst neu «Liste», ab
    Werk bleibt «Klassisch». Akku X1206: Lässt sich die Stromquelle nicht lesen, steht «Netz oder Akku? Unklar»; sinkt der Akku
    dabei, gilt er als auf Akku (Warnung, Sparen, sauberes Ausschalten). Einstellungen: zwei Titel erschienen bei langsamem
    Laden englisch.
  * 5.34.0: Status fürs Büro zeigt das restliche Claude-Guthaben in Prozent (nur mit Monatsbudget, nie Beträge). Spielesammlung
    GS-1.28: «Verschollen im Bergtal» mit Blinkzeichen, Wegwahl und Kletterstelle (in der Spielecke einmal «Installieren /
    aktualisieren»). Homepage «Testen»: ein Fenster lässt sich ganz zuschieben und läuft weiter. Das Fenster «Neu in dieser
    Version» erscheint nach einem Update auf jeder Hauptseite und bei der Rückkehr in die offene App; «Später» gilt, bis die App
    neu geöffnet wird.
  * 5.33.0: Status fürs Büro: MoveEye legt seinen Zustand auf Wunsch als kleine Datei auf dem Gerät ab (ab Werk aus, ohne
    Standort, Bilder und Namen). «Adresse der Anzeige» steht im Fenster am Pi jetzt auch in der Ansicht «Einfach». Die
    Programmdatei ist kleiner.
  * 5.32.0: Homepage: Knopf «Testen» – Simulator und MoveEye in einem Fenster, mit den Ansichten Geteilt, Handy im Bild und
    Klein; testet schon jemand, kann man warten.
  * 5.31.0: Tresor im Digitalen Rucksack: Dokumente, Fotos, Notizen und Zugangsdaten verschlüsselt, mit Notfall-Papier,
    Sicherungsdatei und «MoveEye sichern».
  * 5.30.0: 3× schnell aufs MoveEye-Logo tippen öffnet die eigene «Anzeige» (Webseite, Adresse unter System → Gerät & Hilfe, nur
    der Besitzer trägt sie ein); Besitzer und Familie, auch im Pi-Fenster. Kleines: Spielen: «Die Karte des Grossvaters» ohne
    «Neu beginnen», wie im Simulator (Kapitel wählen: «Im Simulator öffnen»), ganz durchgespielt beginnt «Starten» wieder bei
    Kapitel 1; Touren: nach dem Laden der Höhendaten stimmt die Anzeige sofort
  * 5.29.0: Karte: «Umsehen» – das Handy drehen und neigen steuert den Blick auf der 3D-Karte (Gipfel, Kompass, Sonne und Mond,
    Höhen-Regler). Handy-Hotspot: nach dem Einschalten wird sofort gesucht (vorher bis 5 Minuten nicht). Links auf eine
    Einstellung gehen auch auf einem ausgelasteten Gerät auf. «Schweiz | Bergtal» gilt nur noch in diesem Browser;
    die Vorschläge im Bergtal erscheinen auch, wenn die Karte langsam lädt
  * 5.28.0: Vollbild: eigene Tasten und Anzeigen in den schwarzen Streifen neben dem Bild (Uhr, Akku, Radio, ＋; lange drücken =
    ordnen)
  * 5.27.0: ▶ Tour abspielen: gespeicherte Touren als Flug über die 3D-Karte, die Kamera folgt der Route schräg von hinten, die
    Linie zeigt das Tempo in Farben, dazu Höhenprofil zum Springen, Orte und Gipfel beim Vorbeiflug und Vollbild, für die
    Schweiz und das Bergtal · ✨ Fenster «Neu in dieser Version»: jede grosse Neuerung mit Link, antippen öffnet sie und setzt
    ein ✓; das Fenster kommt wieder, bis alles gesehen oder «OK, alles gesehen» getippt ist, «Später» schliesst es nur; was
    gesehen ist, gilt für alle Geräte und das Fenster am Pi
  * 5.26.0: 🌈 Karte «Höhe»: die Farbe zeigt, wie hoch das Gelände liegt, als farbige Höhenlinien oder als eingefärbte Fläche,
    mit Farbskala und der genauen Höhe beim Antippen, für die Schweiz und das Bergtal · ◈ ein einziger Ebenen-Knopf oben links
    auf der Karte wählt Standard, Topo, Höhe, swisstopo und 2D oder 3D; ein Tipp auf die Karte schliesst ihn · 📌 «Setzen» (Zelt,
    Velo, Feuerstelle …) liegt neu unter der Karte, im Vollbild als eigener Knopf · 📜 Protokoll zeigt zuerst die neusten Zeilen,
    ältere nach einem Tipp auf «Ältere anzeigen» · 🔳 QR-Karten werden auch auf einem ausgelasteten Raspberry Pi innert Sekunden
    gelesen · Einstellungen: eine eben geschlossene Gruppe geht nicht mehr von selbst auf
  * 5.25.0: 📱 Alle Unterseiten neu gestaltet, wie die iPhone-Einstellungen: grosse Kacheln, klare Zeilen, Seltenes klappt erst
    beim Antippen auf (Rucksack, Claude-Chat, Blinki, Radio, Wetter, Karte, Wandern, Folge mir, Spielecke, Morse, Servos, GoPro,
    QR-Codes, Packlisten, Werkstatt, Homepage und weitere). Alle Funktionen sind noch da; im Stil «Klassisch» gleich aufgebaut
    in den alten Farben · 🎲 Spielecke mit Suche und Gruppen · 🔳 Tipp auf einen QR-Code zeigt ihn gross · 🛑 Servos: Not-Aus immer
    zuoberst · 🗺️ Homepage: Knopf «Kapitel 7» («Das Tal der drei Steine») bei «Die Karte des Grossvaters»
  * 5.24.0: 🎲 Spiele auf der Homepage: 19 Spiele laufen direkt auf deiner Homepage (Einstellungen › System & Updates ›
    Entwickler › Homepage, Schalter «Spiele»), ohne Verbindung zum Raspberry Pi; die Kachel «Spielecke» öffnet sie, sobald sie
    hochgeladen sind · 📄 Blatt-Scanner: ein Blatt vor die Kamera halten, scharfes Foto, von selbst ausgeschnitten und gerade
    gerechnet; Stellen schwärzen, im Rucksack speichern, Text kopieren oder von Claude lösen lassen – vor der Freigabe geht
    nichts ins Internet · 🔏 «Verstecktes im Kanal» neu aufgebaut: fünf Kanäle, Gruppen, Mehr / Weniger, Ausblenden · 🎮
    Spielesammlung GS-1.27: «Racer» entfernt, Hextris behält die Punkte auf dem Gerät. Wichtig: Ältere MoveEye-Versionen können
    die Spielesammlung erst nach dem Update auf 5.24.0 neu installieren; bereits installierte Spiele bleiben (ausser «Racer») ·
    🔧 Homepage: Der Upload-Schlüssel lässt sich wieder setzen · Hängt MoveEye beim Beenden, endet der Start-Wächter sauber
  * 5.23.0: ❓ «Warum kein Alarm?» (Schutz › Bei Alarm): zeigt, ob jetzt eine Nachricht käme und was sie verhindert, und bei den
    letzten Anlässen, ob gesendet wurde oder warum nicht · 📜 Protokoll in deiner Sprache (Deutsch, Französisch, Italienisch,
    Rätoromanisch, Englisch); gespeichert bleibt das Original · 🔧 Zuverlässiger: Fehler, die bisher still blieben, stehen im
    Protokoll; die Webseite bleibt nicht mehr hängen; wartende Nachrichten werden nie doppelt gesendet; Löschen meldet ehrlich,
    was nicht ging, und eine volle Karte überspringt klemmende Dateien · 🙈 Bilder und Videos werden nur noch mit unkenntlichen
    Gesichtern geteilt: Fehlt der Gesichts-Erkenner, ist Teilen gesperrt («KI-Modell herunterladen» im Selbstcheck) · 📷 Kleine Kamera-Bilder im
    Live-Bild: eine Kamera, die beim Start noch nicht bereit war, erscheint jetzt von selbst wieder
  * 5.22.1: «Verstecktes im Kanal» versucht beim Senden von selbst den zweiten Weg (Browser / MoveEye) und sagt genau, warum eine Nachricht nicht gesendet wurde (Tageslimit, nur lesen, nicht
    erreichbar), und schaut selbst im Kanal nach, ob sie da ist; Beispielnamen in Texten und Anleitung neutral
  * 5.22.0: 🔀 Zwei Simulatoren gleichzeitig verbunden, jeder mit eigenem Code (Linie 1 und 2). MoveEye benutzt immer nur einen,
    und oben steht, welcher: z. B. «LAPTOP · Linie 1». Fällt er aus, meldet MoveEye es und wechselt nie von selbst ·
    🔏 «Verstecktes im Kanal» kann jetzt auch auslösen: Eigene Knöpfe schicken mit einem Tipp deinen Satz und starten eine Automation am
    iPhone. MoveEye wartet 2 Minuten auf die Antwort (Ort, Akkustand oder fester Text). Neu auch geheimer Text mit Passwort und «🔑 Geheimen
    Text lesen» für die Familie
  * 5.21.0: 🔏 «Verstecktes im Kanal» im Digitalen Rucksack (nur Administrator): zeigt deinen ntfy-Kanal und liest unsichtbar
    versteckte Orte gleich mit, mit Punkt auf der Karte; auch kopierte Nachrichten lesen und selbst Verstecktes senden. Kanal
    und geheime Zahlen bleiben nur in deinem Browser · «Botschaft im Bild»: der gemerkte Schlüssel bleibt jetzt wirklich nur in
    deinem Browser, alte Kopien werden gelöscht (einmal neu eintragen)
  * 5.20.0: 🎒 Folge mir (im Simulator): Der Rover fährt deiner Spur nach und trägt dein Gepäck – dich im Live-Bild antippen oder
    Karte zeigen, Abstand 2–6 m; er hält mit Push und Ton bei Hindernis, zu steil oder wenn er dich verliert, Fahren von Hand
    pausiert bis «Weiter» (Mehr › Unterwegs › «Folge mir», braucht Simulator ab 3.119.0). Am echten Rover gesperrt, bis
    Abstandssensoren und Wegmessung da sind
    · «Gipfeltreffen» ausgebaut: drei Levels, allein, an einem Gerät oder mit zwei Handys (QR-Code oder Code mit 4 Zeichen; vorerst nur Deutsch),
    Angaben vom anderen Handy werden geprüft (Spielesammlung GS-1.26: in der Spielecke einmal «Installieren / aktualisieren») · Homepage: neue
    Kachel «🎲 Spielecke» öffnet die Spielecke der MoveEye beim Host · Schach mit zwei Handys: QR-Code
    und Verbindung gehen jetzt auch beim Host
  * 5.19.1: 🗺️ swisstopo-Karte: das Offline-Paket ist da (rund 2,5 GB, unter Karte oder Einstellungen › 📦 Pakete laden; braucht
    die Offline-Karte der Schweiz)
  * 5.19.0: 🗺️ swisstopo-Karte: dritte Kartenart neben Standard und Topo (Offline-Paket, nur CH/FL, «© swisstopo») · Claude in
    MoveEye: Modelle Opus 5.6 und Sonnet 5.6 mit Preisen, Abbruch «bound to a different conversation» wird von selbst behoben,
    «🔎 Wissen nachschlagen» kennt jetzt auch «Probleme lösen» · Simulator: Hinweis, wenn ein zweites, älteres Simulator-Fenster
    verbunden ist · Hardware-Schleife gegen Absturz geschützt, Licht-Fehler höchstens einmal pro Minute im Protokoll
  * 5.18.0: Spielen aufgeräumt: oben die Kachel Spielecke, darunter die Kachel Simulator-Spiele (Stufe, Weiterspielen,
    Geschichten, Entdecken auf eigener Seite /play/sim; Besitzer 21.12.2026, nur Webseite). Menüs aufgeräumt (Fragebogen
    21.12.2026): neue Gruppe «⏺ Aufnahme», «Bedienung & Anzeigen» (+ QR-/Markier-Karten), Mover zu Zusatzgeräte, Pi-System /
    Warnungen / Ort & Uhr zu System & Updates, «Darstellung»; Simulator-Einstellungen nur noch im Reiter Sim; Mehr: Claude und
    Bauen zusätzlich in Fragen & Hilfe / Bauen & Teilen, Verweis Gehtest weg; Schutz-Werkzeuge ohne 4 Verweise; Sicherheits-Check
    zeigt auf Passwort & Benutzer. Pi-Bildschirm (VNC): mit Handy-Tastatur eine schmale Zeile, Sondertasten halbdurchsichtig über
    dem Bild, Zoom folgt dem Zeiger (gemerkt; quer füllt das Bild die Breite). Gästeseite in der Hülle ohne Einblenden (iPad).
    Stille Fehler aufgeräumt: rund 60 wichtige Stellen (Servo/Kopf, Simulator, Tunnel, Alarm/Schutz, Push, Aufnahme, Kamera,
    Akku, Updates, Einstellungen) schreiben einen Fehler jetzt gedrosselt ins Protokoll (log_quiet: einmal pro Ort, dann höchstens alle 10 min).
    Chatten mit Claude: Werkzeug «🔎 Wissen nachschlagen» – Claude schlägt in «MoveEye-Wissen» nach (aus dieser Version erzeugt:
    alle Funktionen, Menüs Webseite und Pi-Fenster, Anleitung, Neuerungen, Hardware und Pins, Bau, Fehlerkatalog; ab Werk an); die
    frühere «📖 MoveEye-Beschreibung» (moveeye_info) ist darin aufgegangen (gleicher Schalter, Inhalt bleibt).
    Pi-Fenster zieht nach: Werkzeuge kompakt (🎓 und 🔍 rund, Ring wenn Experte an), LED-Farbauswahl mit blinkendem Punkt und
    Muster, Stil «Apple» im Fenster (Farben, System-Schrift, Blöcke, iPhone-Schalter; Wahl auch im ☰); Live-Bild im Fenster blieb
    schwarz (Fehler _v3_cam) behoben; Fenster «Neu in dieser Version» erscheint wieder; Reiter Mehr im Fenster: Knöpfe wieder
    3 pro Zeile, Hinweis «Fertig bestellen» darunter statt darüber.
  * 5.17.0: Einstellungen: Werkzeuge der Leiste kompakt (🎓 nur Symbol mit Ring, ⇕, 🔍); LED-Farbauswahl mit blinkendem Farbpunkt
    und Blinkmuster
  * 5.16.0: Menüs wahlweise im Apple-Stil (Einstellungen › Darstellung & Sprache › Stil); Chatten mit Claude: claude.ai-Knopf
    und Projektwissen; Korrektur Selbsttest PS5-Quellen
  * 5.15.0: PS5-Steuerung auch vom Handy-Controller, Touch-Knöpfen, Web-Joystick und Tastatur; Panorama: Breite × Höhe wählbar
    (ab Werk 180° · 2 Reihen), Zusammensetzen einstellbar; Live-Bild flackert nicht mehr; gelöschte Netzwerk-Kameras
    verschwinden überall (einmalige Bereinigung); ⇕-Menü öffnet überall; Unterwegs selbst ordnen, Symbole 🎒 Rucksack / 📋
    Packlisten
  * 5.14.0: Kamera-Assistent: Person oder Gegenstand im Livebild antippen, der Kopf folgt (Video von sich selbst drehen),
    Aufnahme wählbar bis zum Stopp; Knopf ⇕ nicht mehr auf Live, dafür auf den anderen Seiten (👁 passt in die Statuszeile)
  * 5.13.0: Simulator-Wahl von Hand bleibt (kein Zurückspringen zum Tunnel), Knopf «Freigeben» beim Tunnel-Simulator,
    Tunnel-Karte «über den Tunnel», Simulator-Liste im Desktop-Fenster, Textfehler «si-title» behoben
  * 5.12.0: Panorama: Mosaik-Vorschau mit Abdeckung und laufend nachgerechneter Restzeit, «📱 Handy bewegen» im Vollbild, bessere
    Zeitschätzung; ruhige Anzeigen (Knöpfe bleiben grau an ihrem Platz, Anzeigen verschwinden erst nach 10 s); Mikrofon im
    Simulator flackert nicht mehr; Vorlesen/Karte-Knöpfe im Rucksack fehlen nicht mehr; keine liegengebliebene Ton-Datei beim
    Löschen
  * 5.11.0: PS5-Brücke: den PS5-Controller vom Pi über den Simulator an die PlayStation 5 durchreichen (PS + Options 1 s halten
    = an/aus, Kopf bleibt still; Bild der PS5 als Kopfkamera mit Sim 3.109.0)
  * 5.10.0: Panorama und 360°-Foto: Knopf 📸 neben Foto auf dem Live-Reiter (Web und Fenster), Kopf fährt rundum, Bilder nahtlos
    zusammengesetzt, 360° mit GPano, im Digitalen Rucksack und im Verlauf (Filter, Vollbild-Ansicht), Zeitraffer aus Panoramas /
    360°
  * 5.9.0: Terminal: Befehle auf dem Pi vom Handy aus (Einfügen geht, sudo-Passwort nur für einen Befehl) und als Werkzeug für
    Claude (nur lesen, Freie Hand 30 Min., Löschen / Herunterfahren / Netzwerk nur mit der Formel)
  * 5.8.0: Zusatzkamera pausieren (⏸ / ▶) und umbenennen; Werkzeuge-Seite ohne 404; Pi-Aufträge: nur die Zeile «Ergebnis:»
    entscheidet; Menü aufgeräumt: «Mehr» neu gruppiert (Unterwegs, Fragen & Hilfe, Bauen & Teilen, Werkzeuge & Info), Werkzeuge
    neu geordnet (neu «Fernwartung & Diagnose»), eindeutige Namen (Wärmebild: Alarm / Bild / Ausrichtung, Akku & Strom, Anheben
    & Strom weg, Sabotage & Sicherung, Almanach), ☰ zeigt die heutigen Einstellungs-Gruppen, Doppeltes als Link
  * 5.7.0: Cloud-Kosten: bei 0 keine Sperre mehr – MoveEye zeigt «Budget aufgebraucht» und den Betrag über dem Budget und
    rechnet weiter, bis der Dienst stoppt; Wetter: Regen-Vorhersage der ersten 6 Std. alle 15 Min. und feiner (etwa alle 25 km),
    danach stündlich und gröber; Chat mit Claude: beim Blättern rechts ⤒ an den Anfang und ⤓ ans Ende (2 s)
  * 5.6.0: Wetter: Vorhersage auf der Karte – die Zeitleiste geht über «jetzt» hinaus (Regen, Temperatur, Wind, Wolkendecke, bis
    3 Tage), feineres Raster
  * 5.5.0: Homepage in Einstellungen › Entwickler; Gästeseite nur noch Version 2 (auch auf der Homepage), Abstimmung ausgebaut;
    Pi-Aufträge: Live-Infos (Schritt, Kosten, Restzeit, Dateien)
  * 5.4.0: Einstellungen › 📦 Pakete: alle optionalen Pakete (Karten, Stimmen, KI, Spiele) auf einen Blick mit Grösse und Stand
    laden – Besitzer 18.12.2026
  * 5.3.0: Pi-Bildschirm (VNC) im Browser (Entwickler + Mehr › Werkzeuge, Vollbild, Tastatur, Gesten, Zwischenablage, nur Admin,
    ab Werk aus); Wetter mit Schweizer Offline-Karte als Grundkarte – Besitzer 18.12.2026
  * 5.2.0: Überlebens-Almanach ergänzt: Verletzungen, Erfrierungen, Höhenkrankheit, Hochwasser/Steinschlag, Wiederbelebung,
    Kompass, Wanderzeit, Tarp, Toilette/Abfall, Kapitel Winter, Sagen, Mond/Planeten, essbare Pflanzen; ganzer Almanach auf
    Französisch, Italienisch, Rätoromanisch und Englisch (Sprache von MoveEye, Rückfall Deutsch), Vorlesen in der Sprache des
    Almanachs – Besitzer 18.12.2026 18:05 / 18:16; Seiten schneller (Einstellungen/Schutz unter 1 s), Untermenü-× während des
    Aufbaus antippbar, Wetter ohne Zwischenzustand – Besitzer 18.12.2026 19:10
  * 5.1.1: Seiten erscheinen ruhig: der Inhalt bleibt unsichtbar, bis Karten, Klappen und Mehr-Stil fertig umgebaut sind (kein
    Flackern mit dem alten, langen Aufbau mehr), Kopfzeile und × sofort sichtbar, spätestens nach 2 s sichtbar; /protect wieder
    ohne Längen-Ausnahme im Rundgang – Besitzer 17.12.2026
  * 5.1.0: Bauen › Verkabeln: Knöpfe «Pin-Belegung» / «Stromlaufplan» robuster (iPhone: Klick-Zuhörer, zuerst gebunden, eigenes
    Fenster mit × wenn die Hülle ablehnt, Hinweis wenn das Bild nicht lädt); Wetter: Zoomen auf allen Karten (zwei Finger,
    Doppeltipp, «⤢ zurück», Zoom bleibt beim Abspielen), Temperatur / Wind beim Hineinzoomen schärfer (Open-Meteo, sichtbarer
    Ausschnitt), Radar / Satellit nur vergrössert; OSM-Pakete: «Schweiz» statt «Schweiz und Liechtenstein»; aufgeräumt
    (Besitzer): ☰ «Einstellungsbereich», Chips «Bedienelemente» / «Simulator-Steuerung» auf Schutz und Einstellungen, «Camping / Schutz»,
    Karte «Ereignisprotokoll (wichtig)» (Protokoll unter Verlauf › Log), Live «⚙ Einstellungen» unter dem Stick, Pi-Fenster ☰ «Einstellungen»
  * 5.0.2: Hauptdatei wieder mit Luft: Entwickler-Kopie, Wärmebild prüfen, Bestimmen, Flight of the Amazon Queen, Online-Spiel,
    Vorlesen, Funk-Protokoll, Mehrton, Radio und Nacht-Testlauf stehen als Programmtext in der Zusatzdatei (ohne sie startet
    MoveEye wie bisher, nur diese Funktionen fehlen dann)
  * 5.0.1: Bauen › Gehäuse v7 Beta: 3D-Vorschau feiner (Modell geh7-beta-3, Teile ohne Knitter, Druckdateien gleich);
    Bergtal-Karte: Live-Daten nur neu zeichnen, wenn sie sich geändert haben (weniger Rechenzeit auf Pi und Handy)
  * 5.0.0: Karten: offene Karte hebt sich ab (blauer Rahmen, Zeilen auf dunklerer Fläche) in Einstellungen und Schutz; Mehr ab
    «Fragen & Assistenten» und Mehr › Werkzeuge als Karten
  * 4.99.0: Wetter: Reiter Temperatur (Karte), Tag antippen = Tagesansicht, Satellit lädt wieder; Schutz-Seite als Karten;
    Entwickler: Pi-Aufträge
  * 4.98.0: Texte nachgeführt (X1206, I2C, Einrichtung, Solar-Messer); Mehr: «Bauen» als Kachel; Sim-Seite einspaltig; Verlauf:
    Klappen; iPad-Kopfzeile am Ende; Kurzanleitung mit ×; Entwickler: ohne 🛠 im Kopf, «🔌 Netzwerk-Blick»; Änderungsliste: 20
    statt 30 Versionen in der Programmdatei
  * 4.97.1: Gästeseite (/info) wieder offen wie in 4.95.1; Einstellungen: jede Gruppe eine Karte mit Symbol, grauer Zeile der
    ersten Einträge und ▸ / ▾, weniger Abstand, «Selbstdiagnose» gleich (Fenster: Karten mit Rahmen und Symbol); Passwort &
    Benutzer › Vertrauenswürdige Geräte: «Dasselbe Gerät?» als EINE Karte pro Benutzer + Geräteart mit Häkchen («5 × Mac ·
    Safari (Don) – alle zusammenfassen?»); Über MoveEye: Zahl «Versionen in der Änderungsliste» wieder richtig, 18 neue
    Meilensteine in der Zeitleiste; «Neu in …» erscheint nach einem Update wieder (seit 4.86.0 leer)
  * 4.97.0: Protokoll: wer wann welche Einstellung geändert hat (eine Zeile pro Einstellung, nach 10 s zusammengefasst, Geheimes
    nur «geändert», Sammelzeile bei Sicherung / Werkseinstellungen / Umzug) und wer sich angemeldet hat (höchstens 1 pro Stunde
    und Gerät)
  * 4.96.0: Lange Seiten einklappbar (Hilfe, Info, Blinki, Einstellungen, Morse, Bauen)
  * 4.95.1: Pi-Fenster: Passwort & Benutzer einklappbar
  * 4.95.0: Bauen: Gehäuse v7 Beta-2 (ungetestet) – Regenhaube 42 + U-Teil vorne 45 im 3D (Knopf «Regenhaube», höchstens eine
    Haube aufs Mal, Kopf-Prüfung mit der Haube), Teile / Einkauf (4 Kunststoffschrauben 3 × 10, Gummiband) / Montage /
    Nachmessen in 5 Sprachen, Druck-ZIP geh7-beta-2; Platte zusammenstellen: zu grosse Teile (Regenhaube 42) allein aufs ganze
    Bett einer Düse
  * 4.94.0: Einstellungen › Passwort & Benutzer: jeder Teil einklappbar wie in der Werkstatt (Verschlüsselte Verbindung,
    Web-Passwort, Benutzer (n), Vertrauenswürdige Geräte (n), App-Schlüssel (n), Sicherheits-Check) – ab Werk zu, der Browser
    merkt sich auf / zu, beim Drucken alles offen
  * 4.93.0: Fernzugriff: Meldung nennt Benutzer + Gerät («👁 Don · Dons iPhone schaut zu», iPhone/iPad nicht mehr «localhost»);
    am Pi selbst Programme ohne Meldung, ein Mensch höchstens 1 pro Stunde; Vertrauenswürdige Geräte: umbenennen, Doppelte
    zusammenfassen nach Bestätigung, alte grau, mehrere Benutzer pro Gerät, Filter nach Benutzer / Gerät
  * 4.92.0: Bauen (Werkstatt): lange Bereiche einklappbar – Hinweis oben nur der erste Satz + «Vor dem Druck nachmessen (N)»,
    Einkauf je Gruppe (Gesamt sichtbar), Drucken: Einzeldateien / Anleitungen / Spezialteil-Gruppen / Platte zusammenstellen zu,
    Platten offen, Verkabeln: Verbindungen zu, Montage: nur Titel, ein Schritt offen; Titel mit Anzahl, der Browser merkt sich
    auf / zu, beim Drucken / PDF alles offen; Übersicht ohne leeren Rahmen
  * 4.91.0: Bauen: Gehäuse v7 Beta-1 (ungetestet) als dritte Wahl neben v6 (Standard) – 3D-Modell mit allen v6-Knöpfen, Teile,
    Einkauf, Drucken (eigenes Beta-ZIP geh7-beta-1, auch «Platte zusammenstellen»), Montage, Nachmessen in 5 Sprachen; ohne
    Regenhaube 42
  * 4.90.1: Einstellungen › Kopf › Grenzen & Richtung: altes Feld «Schwenk-Servo: Drehbereich» ausgeblendet, dort steht «→ jetzt
    unter Servo-Typ» (Webseite und Fenster, 5 Sprachen; gespeicherter Wert bleibt und wird beim Laden in den Servo-Typ
    übernommen). Bauen › Gehäuse v6: Hinweis und Montage-Schritt 20 «Servo-Typ «FeeTech FT90M 280°» wählen» statt
    «Schwenkbereich 270°» (Gehäuse 6.3.7)
  * 4.90.0: Bauen → Platte zusammenstellen: «💾 DruckStudio herunterladen» (Link auf die neueste DruckStudio.exe auf GitHub, nur
    Windows, Hinweis zur Windows-Warnung); drei Kamera-Ansichten: nach langem Drücken zählt das Loslassen nie als Klick, egal
    wie lange (Maus und Touch)
  * 4.89.0: Servo-Typ pro Achse (Einstellungen › Kopf › Servo-Typ, Web und Fenster): MG90S / SG90 180° (Standard, wie bisher),
    FeeTech FT90M 280° (1000–2000 µs, Schwenken bis ±140° – auch die Kopf-Schieber in «Bauen») oder eigener (Drehbereich +
    Pulse; die Felder erscheinen nur bei «eigener»); Geräte mit 270° / 360° zeigen «eigener» und drehen genau wie vorher;
    «Videos von GitHub» in die Zusatz-ZIP (Platz in der Hauptdatei)
  * 4.88.0: Bauen (Gehäuse v6): Kopf bewegen wie im Sim – Schieber «Schwenken» / «Neigen», Teile drehen um die echten
    Servo-Achsen, Rot bei Anstossen, «⟲ Grundstellung», mit Haube
  * 4.87.0: ⛅ Wetter (ab Werk aus, mit Hinweis beim Einschalten): Regenradar, Satellit, Wind animiert, Vorhersage-Grafik, 7 Tage
    Verlauf, Warnungen Gewitter / Regen naht / Frost / Hitze (Sturm wie bisher); Kachel unter Mehr › Unterwegs
  * 4.86.1: Gästeseite v2 neu (vom Besitzer abgenommen): 14 «Mehr erfahren»-Fenster mit Bild und Animation, «Ausprobieren» (3
    Schritte, Tag und Nacht, So denkt die KI, Kopf steuern), «Mehr als ein Wächter», Pakete aufklappbar, Datenschutz am Schluss,
    Eckdaten; 5 Sprachen; in der Hülle kein zweites ✕; eine Stimme pro Gerät (ändern möglich); FR/IT-Texte korrigiert
  * 4.86.0: Bauen: «Spezialteile (provisorisch)» (Taster-Führung + Stopfen, Kopf + Seitendeckel SG90, Dreh-Servo-Adapter 2,5 mm,
    K1–K4, Platte «Zusatzteile» X2D) und «Platte zusammenstellen» (Teile anhaken → 3MF für den Bambu X2D, An DruckStudio
    senden); Wärmebild-Kabel geklärt, Servos SG90 / FT90M in den Bau-Infos; Anleitungen Einrichtung + SSD in 5 Sprachen
  * 4.85.1: Gästeseite v2: Titelbild wieder sichtbar (auch in der Hülle von «Mehr»; v1 behält dort ihre Leiste mit den
    Sprachen); auf breiten Bildschirmen (iPad, PC) nutzt die Seite die Breite, Kartenreihen als Raster statt seitlich scrollen.
    Almanach in der Hülle von «Mehr»: die eigene Leiste (Suche, ☰, A+, ◐, 🔊) ist wieder da, ohne doppeltes ✕
  * 4.85.0: Bauen: Unterlagen verknüpft – Verkabeln oben «📌 Pin-Belegung (Pi 5)» und «⚡ Stromlaufplan» (Bild gross, zoomen, ×)
    mit Kasten «Offen»; Software «📘 Einrichtung Raspberry Pi»; Wartung «💾 SSD statt Speicherkarte»; Drucken «🔧 Nachrüsten
    (provisorisch)»: Führung + Stopfen für den Taster PSW des X1206 (STL laden, Einbau; Gehäuse 6.3.5)
  * 4.84.0: Pi-System aktualisieren: Betriebssystem-Pakete des Pi (apt) prüfen und installieren, nur von Hand (Einstellungen ›
    System & Updates, nur Administrator), nur wenn Schutz aus, kein Alarm / keine Aufnahme, Akku über 30 % oder am Strom; Rechte
    über ein Hilfsskript (--allow-apt); wöchentliche Meldung «X Updates verfügbar»
  * 4.83.0: Flipper: auf der Startseite läutet ▲ die Klingel 1 (App 0.2.1) · Gehäuse 6.3.4: Pinout und Stromlaufplan mit den
    Zusatztasten ab Werk · Prüfstand-Ergebnisse auf eigenem Zweig (schnellere Releases) · Pi-Aufträge: «Lesen erlaubt: ja» für nur lesende System-Befehle
  * 4.82.0: Flipper Zero Paket 2: Funk-Klingeln (433 / 868 MHz) über den Flipper – anlernen in MoveEye oder am Flipper, je
    Klingel wählbar, wobei sie läutet (ab Werk nur bei Person), «Jetzt läuten»; nur feste Codes, nur in den erlaubten Bändern;
    Flipper-App 0.2.0
  * 4.81.0: Gästeseite in zwei Versionen: /info/ zeigt ab Werk die neue Seite (v2, neue Bilder, 5 Sprachen), die bisherige über
    einen Umschalter; Abstimmung «Welche Version gefällt dir besser?» (Kasten ab Werk zugeklappt) mit freiwilligem Kommentar
    (ohne IP), Ergebnis und Standard-Version für den Administrator in Werkzeuge (🗑 löscht nur den Kommentar, die Stimme zählt
    weiter); die Fusszeilen beider Seiten nennen die Abstimmung; eigene Fotos je Version. Packlisten: Summen-Leiste rückt mit,
    wenn der Kopf wegfährt. Romanisch unsicher (v2-Texte, Abstimmung)
  * 4.80.0: Chat mit Claude: Untertitel aus = Kopf füllt den Bildschirm (mit Bild halb-halb); Sprechmodus kurz, ohne Symbole und
    ohne Ampel-Zeile beim Vorlesen; 🎙 nimmt das Mikrofon am Gerät (Bluetooth-Box mit Freisprechen nur beim Sprechen, sonst USB),
    wenn 🔊 auf MoveEye-Lautsprecher steht; der Kopfbereich fährt nicht mehr von selbst weg, wenn die Statusleiste eine Zeile
    dazubekommt; Bau-Infos: Verdrahtung der Zusatztasten (Gehäuse 6.3.3)
  * 4.79.0: Weitere Tasten frei belegbar: kurz, lang, doppelt
  * 4.78.4: Kopfbereich fährt beim Scrollen als Ganzes weg und wieder herein
  * 4.78.3: Akku-Einstellungen: Zellen-Text je Modell, bis 6000 mAh, X1206-Pins geschützt, Hinweis wenn die Akku-Platine nicht
    antwortet
  * 4.78.2: Flipper: verbindet jetzt zuverlässig – der erste Gruss der App ging verloren (MoveEye hörte noch nicht zu), nun
    zählt jede Nachricht der App als Gruss · Gehäuse 6.3.2: Pinout und Stromlaufplan des Pi 5 in den Bau-Unterlagen
  * 4.78.1: Flipper: App kommt mit MoveEye mit, Koppeln-Anzeige eindeutig
  * 4.78.0: Flipper Zero als Fernbedienung und Alarm-Pager (Paket 1)
  * 4.77.0: Statusleiste: ein Klappknopf, zugeklappt mit Zustand, ohne Doppel
  * 4.76.1: GoPro über Bluetooth: eine frische Kopplung geht nicht mehr verloren, wenn die Kamera gleichzeitig startet
  * 4.76.0: Rollenrechte über eine Liste statt Hüllen (Phase 2, P8e)
  * 4.75.0: Auswahl-Paare der Text-Einstellungen über eine Liste statt Hüllen (Phase 2, P8d)
  * 4.74.0: Umzüge alter Einstellungen über eine Liste statt Hüllen (Phase 2, P8c)
  * 4.73.0: Seiten über eine Filter-Liste statt Hüllen (Phase 2, P8b)
  * 4.72.0: Routen über eine Liste statt Hüllen (Phase 2, P8a)
  * 4.71.0: Selbsttest mit eigenem Datenordner (Phase 2, P5)
  * 4.70.1: Werkstatt: Gruppe «Kopfteile» / «Head parts» in MoveEye und Simulator gleich
  * 4.70.0: Push: Karte «Themen abonnieren» frischt sich nach Änderungen selbst auf, Warnung wenn in der ntfy-Adresse das Thema
  * 4.69.0: Werkstatt v6: mehrere Teile auswählen und nur die Auswahl zeigen; Montage-Schritt «Klebehalter einkleben» jetzt
    Schritt 3 (vor X1206 + Pi, Gehäuse 6.3.1)
  * 4.68.0: Aufräumen Phase 0: zd_exec und Übersetzungs-Registrierung je nur einmal, tote Funktionen, Methoden, Texte und JS
    entfernt, Einstellung wake_sleep entfernt (Hauptdatei kleiner)
  * 4.67.0: Werkstatt v6: Klebehalter K1–K4 (Gehäuse 6.3.0)
  * 4.66.3: Chat-Gesicht: Gesicht an / aus und Untertitel gelten jetzt pro Gerät
  * 4.66.2: Pi-Aufträge: erledigte Aufträge blenden sich von selbst aus (Einsendung des Pi-Claude)
  * 4.66.1: Werkstatt v6: neues 3D-Modell (Haube, Halter hinten) wird sofort geladen statt aus dem Browser-Speicher (Adresse mit
    Prüfsumme)
  * 4.66.0: Roboter-Chat (Besitzer 09.12.2026): keine eigene 🎙 mehr neben dem Gesicht (die der Leiste unten), «📝 Untertitel»
    unter dem Kopf, die Sprechblase beginnt neben dem Kopf und läuft darunter über die ganze Breite bis zum Eingabefeld (Text
    fliesst um den Kopf); unter 💰 die Prozentzahl, was vom Monatsbudget übrig ist (gelb / rot bei wenig, auch im Gesicht-Modus
    im Fenster); Chat aus dem Vollbild zurück wieder im Fenster von «Mehr» mit Titel und rundem × (statt ohne ×); Unterseiten ab
    Werk «Ganze Seite» (eigene Wahl bleibt); Selbstheilung / Simulator-Sperre starten auch bei langsamem Start (kein NameError);
    Claude-Führer: Ring bleibt nach dem Umschalten auf «Experte»
  * 4.65.0: Werkstatt Gehäuse v6: Transport-Haube (Teile 34 Haube, 35 Stopfen, 36 TPU-Streifen) und Halter «hinten» (Teil 37,
    neuer Standard, «seitlich» 18 bleibt wählbar), beide noch nicht erprobt (Gehäuse 6.2.0); zwei Knöpfe «Haube» und
    «Halterung» bei den Ansicht-Knöpfen – blenden die Haube und den Halter hinten ein oder aus, beim Öffnen beide aus.
  * 4.64.0: Alle Untermenüs in einer Hülle wie das Radio: Symbol + Titel oben links, rundes × oben rechts, Stil nach
    «Unterseiten» (Ganze Seite = ganzer Bildschirm über den Leisten) – auch Rucksack-Bereiche, Werkzeuge, Tour-Video, Über
    MoveEye, Rückmeldung
  * 4.63.0: Pi-Claude: Git-Name und Browser-Tests; Einsendungen sicher übernehmen; offene Punkte der Übergaben-Prüfung
  * 4.61.1: Roboter-Gespräch: Anordnung C immer (Kopf klein links oben, Sprechblase daneben), wie gewählt; 👁 (Live-Vorschau) aus dem Chat-Kopf in die Knopfreihe unten, direkt rechts neben 🙂
  * 4.61.0: Roboter- und Chat-Stimme flüssiger: Sätze vorausrechnen, früher sprechen, Tempo 1,15, Stopp leert sofort (Pi)
  * 4.60.0: Werkstatt: nur noch Gehäuse v6 sichtbar (v5-Reste entfernt), Einkaufsliste nach Rechner / Kopf / Vorne / Licht …
    geordnet
  * 4.59.0: Claude im Chat: ganzer Rucksack lesbar, Schreiben nach Rückfrage
  * 4.58.0: Push: Nachrichten nach Themen sortiert (Alarm, Info, Gerät, Claude)
  * 4.56.0: Chat: Knöpfe aufgeräumt, Bereich einklappbar, Profile
  * 4.54.0: Roboter: neues Gesicht (bewegliche Brauen und Lider, 13 Gefühle, Claude wählt das Gefühl, weiche Übergänge,
    Blinzeln), Anordnung mit Sprechblase wenn Bilder gezeigt werden
  * 4.53.0: Gehäuse v6: «Bauen» und Bausatz bieten nur noch v6 an (5.4 bleibt als Daten im Repository), Einkauf v6 als eine
    vollständige Liste je Paket (Basis / Komplett / Autark) mit Gesamtpreis, runder Lautsprecher Ø 40 mm
  * 4.52.0: Chat mit Claude: Vollbild-Knopf unten, breite Textzeile; Guthaben-Balken: 100 % = Monatsbudget
  * 4.51.0: Gehäuse v6 ist der Standard (6.0.0): Werkstatt «Bauen» zeigt v6 ab Werk, 5.4 als ältere Version wählbar; neue
    v6-Bestellliste (Hohlstecker statt GX16, 3 Taster, RGB-Lade-LED, ASA/TPU, Lüfter); Bausatz mit v6-Druckdaten
  * 4.50.0: Übergaben sicherer: Pi-Aufträge starten nur von erlaubten Absendern (sonst «Herkunft unbekannt – trotzdem starten» +
    Push); Einstellung «Erlaubte Absender»
  * 4.49.0: Chat mit Claude: Bilder und Videos direkt im Chat (Rucksack, Ordner Claude, Aufnahmen, Kamera), Fragebogen-Karte mit
    Auswahl, Los und Schlussfrage; Roboter: zeigt Bilder und stellt Fragen, Antwort per Stimme oder Antippen; Guthaben-Balken im
    Chat und in der Statusleiste
  * 4.48.0: Gehäuse v6 Beta 5: Lüfterhalter (Teil 20) und Luftkanal (Teil 21) für einen 30-mm-Lüfter in der Werkstatt «Bauen»; Apple Home: Kamera erscheint wieder in der Home-App (Homebridge lud das Kamera-Plugin nicht), Warnung wenn die Kamera fehlt, Bewegungsmelder über localhost; Karten «Tipps & Tricks» mit ✕ ausblendbar (alle Seiten, zurück unter Gerät & Hilfe; auch bei «Erklärungen: Aus»); 🎮 PS5-Controller direkt am Pi (Kopf, Licht/IR, Foto/Video, Folgen/Patrouille, Belegung frei einstellbar, kein Schutz)
  * 4.47.2: Apple Home: mediamtx-Knopf und GoPro-mediamtx; Videos: Meldung «Kein Zugriff» statt «kein Abschnitt»; Rucksack:
    Videos/Bilder auf dem iPhone mit Namen und Typ (Video sichern)
  * 4.47.1: Videos: Liste «Bereits gemacht» aus den Skill-Dateien von Gus und Robi (Claude-Chat und Video-Seite)
  * 4.47.0: Pi-Einsendungen: echtes https-Zertifikat über Tailscale, Claude-Werkzeuge «nur lesen» (Protokoll, Almanach, Karte,
    Selbstdiagnose, Rucksack), Claude-Führer-Knopf ausblenden, Schliessen-Knopf überall, Anleitung «Was mitgeht» im Claude-Chat;
    Besucherseite: alle 473 Funktionen aufklappbar in 5 Sprachen
  * 4.46.0: Videos: «🎬 Neues Video» direkt aus MoveEye starten (Video-Seite und Claude-Chat, Themen-Vorschläge); 😴 Ruhemodus
    eigenständig im ☰-Menü und an der CPU-Anzeige, automatisch bei Pi-Aufträgen; Pi-Aufträge: «🧹 Erledigte ausblenden» und × pro
    Eintrag
  * 4.45.0: Menü-Umbau: neue Gruppen «System & Updates», «Anzeigen & Tasten», «Fragen & Assistenten»; alle Einstellungen zentral
    (Blinki, Claude, Führer, Kosten, Homepage, Morse, Radio); klappbare Unterabschnitte «▸», Kopf in 3 Karten, Push je Dienst;
    Faustregel-Test; Fenster und Simulator gleich
  * 4.44.2: Pi-Claude: Aufträge zuverlässig – erledigte Aufträge starten nie mehr von selbst, «Nach:» verlangt «fertig», kein
    falsches «fertig», jeder Befehl einzeln
  * 4.44.1: Pi-Claude: Zeitlimit pro Auftrag (Standard 120 Min., Zeile «Zeitlimit Min.:», bis 240), am Limit «wartet auf mehr
    Zeit» mit «➕ Weiter mit mehr Zeit»
  * 4.44.0: Pi-Claude: mehrere Aufträge gleichzeitig (1–4, Standard 2, je eigener Arbeitsordner), Ketten mit «Nach:», bei Schutz
    an nur einer gedrosselt (Push), bei Alarm angehalten, «⏹ Abbrechen» pro Auftrag
  * 4.43.1: Pi-Claude: «⬇ Claude Code installieren», Aufträge starten von selbst (ab Werk an, «Pausiert: ja»), «wartet auf
    Guthaben» / «wartet auf mehr Budget» mit «➕ Weiter», «↻ Nochmal starten», Update wartet auf laufenden Auftrag, Rettung nach
    Neustart, Bericht auch bei Abbruch; Gehäuse v6 Beta-4 (Scheinwerfer-Halter Runde 11, Lochbild geschätzt)
  * 4.43.0: Videos von GitHub in «Für alle › 🎬 Videos › Gus / Robi», Eigennamen in der Spracherkennung (Whisper-Hinweis,
    Korrektur, Regel Namen.md), ↻ Drehen / ⇋ Spiegeln auf jeder Kamera-Karte
  * 4.42.0: Claude Code auf dem Pi einrichten + Aufträge an den Pi-Claude (Code-Landkarte), Claude-Chat mit Kamera (nur auf
    Frage), Aufnahmen, Erinnerungen, Radio und MoveEye steuern (Blinki-Rechteliste), Claude-Führer 🤖 auf jeder Seite (Weg zeigen
    oder einstellen)
  * 4.41.0: Claude-Chat: Fehler 400 nach Code behoben, Modell-Liste mit Preisen, 🙂 in der Eingabezeile; Gesicht lebendiger
    (Brauen, Lider, Blick, 13 Ausdrücke, Gähnen); Entwickler-Kopie mit 📤 Einsenden und 🧪 Testversion (auch «Auf Testversion
    wechseln» mit Wächter); Dateimanager im Rucksack (Auswahl, Verschieben, Kopieren, Umbenennen, Papierkorb 30 Tage, ZIP,
    Rückgängig); Licht höchstens 5 Min. am Stück mit Abkühlpause, IR «Auto: nachts bei Bewegung»
  * 4.40.0: Claude-Chat: Papierkorb und Verschieben/Löschen nach «So sei es», SVG-Vorschau im Rucksack; Regeln 📏 und
    Erinnerungen 🧠, Werkzeug moveeye_info; ⛶ Vollbild (/claude/voll), «Unterwegs» nach «Karte», kein Auto-Blättern, 👁
    Live-Vorschau SVG/HTML; sprechendes Gesicht 🙂; 💰 Cloud-Kosten mit Budget, 80 %-Warnung und Sperre
  * 4.39.1: Claude-Chat: Antworten nach Code und Werkzeugen nicht mehr abgeschnitten; bleibt eine Antwort ohne Ergebnis,
    erscheint «Weiter ›»; SVG/JSON liest Claude direkt statt über die Sandbox.
  * 4.39.0: Chatten mit Claude: Internetzugang (Websuche und Webseiten lesen, mit Quellen); Unterordner in «🤖 Claude» (Claude
    und du im Rucksack), Code-Ergebnisse in Unterordner, SVG/JSON/Code lesen, SVG/JSON anlegen, Meldungen übersetzt, gelesene
    Dateien nur als Zeile mit Symbol; Sprache am iPhone: Vorlesen nach Tippen freigeschaltet, Knopf «Antwort anhören»,
    Zuhören-Test ohne Popup.
  * 4.38.1: Updates: in der Entwicklungsphase konnte MoveEye an einer alten Versionsliste hängen bleiben (neue Version nicht
    sichtbar); jetzt nimmt es immer die neuere Liste von GitHub.
  * 4.38.0: PDF lesen einrichten: fehlt pdftotext (poppler-utils), sagt Claude es und im Chat sowie in der Selbstdiagnose
    erscheint der Knopf «PDF-Lesen einrichten» (nur Administrator, installiert mit apt, nie während eines Alarms); nach einem
    Update versucht MoveEye es einmal still im Hintergrund. Auf dem Webspace nur ein Hinweis. Chatten mit Claude: kein «Fehler
    400 … thinking» mehr nach mehreren Werkzeug-Runden; «Öffnen ›» zeigt die Datei in einer Ansicht mit «‹ Zurück» und «⬇
    Herunterladen» statt eines schwarzen Bildes; Vorschau direkt im Chat (Bild, PDF, Text/Markdown, CSV, JSON, Ton, Video).
  * 4.37.0: Chatten mit Claude per Sprache: am Handy 🎙 und «Antwort vorlesen (Handy / MoveEye-Lautsprecher)», am Gerät die
    QR-Karte «🤖 Gespräch mit Claude» – Ende nach Stille oder «Tschüss Claude», unterbrechen mit «Alarm quittieren» oder 2×
    klatschen, Alarm hat Vorrang. Rucksack-Ordner «🤖 Claude»: Claude liest dort und legt neue Dateien an, überschreibt nur nach
    «So sei es», löscht nie. «Code ausführen» in der Sandbox von Anthropic, Ergebnisse als Dateien im Ordner.
  * 4.36.0: 🤖 Chatten mit Claude unter Mehr (nur Administrator): normaler Chat über den Cloud-Dienst von Blinki mit Markdown,
    mehreren Gesprächen, Bild- und Text-Anhängen, Stopp und Kopieren – ohne Werkzeuge und ohne Daten von MoveEye; «⚙️ Blinki
    einstellen» ist ab Werk zugeklappt, auch im Fenster unter Mehr.
  * 4.35.0: Blinki steuert MoveEye: Im Gespräch (QR-Karte «Gespräch mit Blinki» oder Knopf auf der Seite Blinki, nur
    Administrator) schaltet Blinki Licht, Kopf, Schutz, Aufnahmen und Einstellungen – nach einer Rechte-Liste; Wichtiges erst
    nach «So sei es», Schutz aus nur mit PIN; Protokoll, Push, Status-LED atmet blau.
  * 4.34.1: Blinki-Cloud: Anthropic Messages ohne temperature (neue Modelle), bei api.anthropic.com gilt das Format
    automatisch, klare Fehlermeldungen mit Hinweis (Schlüssel, Format/Adresse, Guthaben, Störung) in 5 Sprachen.
  * 4.34.0: 🔄 Homepage (Host) findet den Homepage-Ordner selbst – über die MoveEye-Startseite oder den Simulator im Browser
    (Sim/); MW_HP_ORDNER braucht es nicht mehr. Genau ein Treffer wird von selbst genommen, sonst wählt der Admin unter Mehr.
    Bauen: ein Teil allein zeigen – «Nur dieses Teil», Doppeltipp aufs Teil, «Alle Teile» zurück (5.4 und v6 Beta; auf dem Handy
    wird das Teil nicht mehr abgeschnitten). Gehäuse v6 Beta (geh6-beta-3): das 3D-Modell zeigt jetzt auch Pan-Servo, beide
    Servohörner, Kugeln, Lager 61800 und den Stift.
  * 4.33.0: Blinksprache für Status- und Lade-LED (nie über 3 Blitze/s); Status-LED zeigt neu Ich sehe dich, Gäste erwartet,
    Licht geht gleich an, Aufnahme, Folgen/Patrouille, kein Internet und Update (einzeln ein/aus, Farbe wählbar); RGB-Lade-LED
    an PCA9685 8/9/10 (Akkustand, lädt, Solar, voll, Netz ohne Akku, Abschalten droht, Fehler); Nachtverhalten pro LED inkl.
    «nur Wichtiges»; Akkustand antippen über «Alarm quittieren» ohne Alarm. Demo: ein «Aus» gleich nach dem Start bleibt aus
    (der Demo-Start schaltete 3 s später wieder ein). Bau-Infos (Gehäuse 5.4.1): RGB-Lade-LED in Teileliste, Verkabeln und
    Inbetriebnahme («LEDs testen»).
  * 4.32.1: Behoben: «Bauen» → Gehäuse v6 Beta zeigt jetzt den neuen Bügel (Runde 9): 3D-Modell, Teile 03–05, Montage und
    Einkauf passen zum Beta-ZIP; «Druckdaten herunterladen» holt das neue ZIP (Release geh6-beta-2, geprüft mit Grösse und
    SHA-256).
  * 4.32.0: Bauen: Gehäuse v6 als Beta (ungetestet) neben 5.4 – 3D-Ansicht der Teile, Teile, Einkauf, Drucken, Montage, Hinweis
    zum Nachmessen; Druckdaten als ein ZIP, nur mit geprüfter Prüfsumme (SHA-256). Gehäuse 5.4 bleibt der Standard.
    Status-Anzeige am Pi-Bildschirm (immer obenauf: läuft / Web nicht erreichbar / startet, Zuschauer, Schutz, Details
    einklappbar); Web-Wächter startet bei Hängern zuerst nur die Webseite neu (mit Diagnose); behoben: die sichere Seite (https)
    konnte an einer einzigen stummen Verbindung hängen bleiben. Gehtest & Tipps weg von Live: Gehtest unter Einstellungen →
    Erkennung (und Mehr → Gerät), Tipps zur Live-Seite unter dem «?» oben (und Mehr → Hilfe & Drucken). Homepage: Startseite
    wieder nur mit Text, die Zeile «Ansicht» ist ausgeblendet (Symbole nur noch in der Admin-Vorschau).
  * 4.31.0: Homepage: «Die Karte des Grossvaters» hat den Knopf «Kapitel 6» («Das versteckte Tal»), sobald der veröffentlichte
    Simulator Kapitel 6 kennt (Sim 3.87.0).
  * 4.30.0: 🔄 Homepage (Host): Die MoveEye beim Webhost hält die Homepage ohne Pi aktuell. Sie schaut stündlich in die signierte
    versions.json und schreibt neue Pakete (MoveEye, Simulator Windows / Linux / Pi, Browser-Simulator, Roboter-Labor,
    Grossvater, Kartenpakete) nur mit richtiger Signatur, Prüfsumme und Adresse direkt in den Homepage-Ordner. Der Weg über den
    Pi bleibt, die neuere gültige Version gewinnt.
  * 4.29.0: 🥾 Neuer Modus «Wandern / Tour» (neben «Eigene Einstellungen»): ruhig wie «Transport / Ruhe» – kein Alarm, keine
    Abschreckung. Beim Start der Tour die Kameras wählen (GoPro, Kopfkamera, Weitwinkel, Wärmebild); MoveEye nimmt einen
    Zeitraffer der ganzen Tour und Clips bei Ereignissen auf, die GoPro filmt auf ihrer eigenen Karte und MoveEye holt nur die
    Highlight-Abschnitte; dazu eine Standort- und Höhenspur.
  * 4.29.0: 🎬 Tour-Video: Am Ende einer Tour im Modus «Wandern / Tour» sucht MoveEye die Highlights (Weitblick, Sonnenauf-
    und -untergang, Gipfel und Pause am Gipfel, von Hand markierte Momente, Lachen und Jubeln, Wasser, schnelle Bewegung),
    bewertet sie mit Punkten, schneidet einen Vorschlag und meldet «Video fertig». Unter Mehr → Tour-Video lassen sich die
    Highlights als Kacheln ein- und ausschalten, ordnen und kürzen – kurz (30–60 s, 9:16, der Ausschnitt folgt dem Geschehen)
    oder mittel (2–3 Min., 16:9), wahlweise mit Route, Höhenprofil und Uhrzeit; Einstieg mit Zeitraffer, schlichte Übergänge,
    keine Musik. Geschnitten wird im Hintergrund, nie während eines Alarms.
  * 4.29.0: Homepage: «Die Karte des Grossvaters» hat den Knopf «Kapitel 5», sobald der veröffentlichte Simulator Kapitel 5
    kennt (Sim 3.85.0).
  * 4.28.0: «💧 Trinkwasser» und «🏕 Draussen» auf der Karte – zwei Offline-Pakete aus OpenStreetMap für die Schweiz und
    Liechtenstein: Trinkwasser (Trinkwasser / kein Trinkwasser / unklar) und Draussen (Übernachten, Rast, Versorgung,
    Sicherheit, Unterwegs), Gruppen schaltbar, Antippen zeigt Name, Saisonal, Zugang, Höhe und Bemerkung, «Nächstes Trinkwasser»
    und «Nächste Übernachtung» mit Distanz, Richtung und Linie; Angaben ohne Gewähr – im Zweifel abkochen.
  * 4.28.0: «Die Karte des Grossvaters» gibt es als eigene Seite im Browser (Grossvater/ auf der Homepage): «▶ Ganzes Spiel»
    und die Kapitel 1–4 auf der Startseite öffnen das Spiel direkt, ohne zuerst den ganzen Simulator zu laden; der Spielstand
    bleibt im Browser.
  * 4.28.0: Klicks ins Leere behoben: Links auf eine Einstellung (z. B. aus «Neu in …», Radio → Weckton, Speicher-Anzeige im
    Verlauf), der «Tipp des Tages», alte Sprünge auf Schutz und Simulator sowie das «?» auf Bauen, Rucksack und anderen
    Seiten öffnen wieder die richtige Unterseite; ein neuer Test prüft alle internen Links.
  * 4.27.0: Die Kacheln der Homepage-Startseite zeigen kleine Bewegungs-Skizzen als Symbole; ein Schalter wählt «Text», «Symbol
    + Text» (ab Werk) oder «Nur Symbol».
  * 4.27.0: Das Roboter-Labor hat eine eigene Seite auf der Homepage (Ordner Roboter/). Die Kachel «🤖 Roboter-Labor» öffnet
    es direkt, ohne zuerst den ganzen Simulator zu laden (rund 39 statt 87 MB), und die eine Anmeldung der Startseite genügt.
  * 4.27.0: Roboter-Labor im Browser: neuer Knopf «Feedback» – Fehler, Wünsche, Lob und Fragen mit Sternen, freiwilligem
    Kontakt und Bildschirmfoto gehen über die MoveEye beim Host anonym an den Entwickler.
  * 4.26.0: GoPro als Zusatzkamera: HERO8 und neuer über GoPro Labs – drei QR-Codes (WLAN, Adresse, Start mit 480p / 720p /
    1080p), Live-Bild mit Bewegungserkennung, Aufnahme und Drehen wie jede Zusatzkamera; Empfänger mediamtx (Installation nach
    Rückfrage, feste Prüfsumme) oder einfach mit ffmpeg; bricht der Strom ab, kommt eine stille Meldung und der Start-Code
    erscheint wieder (Kameras → GoPro hinzufügen, auch im Pi-Fenster).
  * 4.26.0: GoPro HERO9 und neuer über Bluetooth (Open GoPro): suchen und koppeln, ein- und ausschalten, Akku, Livestream
    über das eigene WLAN von MoveEye oder das Heim-WLAN (das Passwort geht nur einmal an die Kamera und wird nie
    gespeichert), ab HERO12 COHN im Heimnetz; MoveEye hält die Kamera wach und startet einen abgebrochenen Strom selbst neu.
  * 4.26.0: GoPro HERO8 über Bluetooth (inoffiziell): MoveEye weckt die HERO8, schaltet ihr WLAN ein und holt das
    Vorschaubild über einen 2. WLAN-Stick (das Heim-WLAN bleibt); die Seite zeigt, welcher Stick gefunden wurde; Aufnahme,
    Modus und Piepsen über Bluetooth; das WLAN-Passwort bleibt nur im Speicher; bricht das Bild ab, startet MoveEye es neu.
    Kann nach einem Firmware-Update der GoPro nicht mehr gehen.
  * 4.26.0: Wärmebild: Meldungen der Thermal-90 in allen Sprachen; neuer Knopf «Treiber installieren» lädt den
    Waveshare-Treiber pysenxor von der offiziellen Waveshare-Seite und installiert fehlende Systempakete mit apt (mit
    Rückfrage, rückgängig machbar).
  * 4.25.0: Wärmebild prüfen und reparieren (Mehr → Werkzeuge, nur Administrator): MoveEye prüft config.txt, SPI, I2C, Treiber
    pysenxor, Python-Pakete, Pins, Kopf- und Wärmebild und repariert, was geht (mit Rückfrage und Rückgängig). Die Thermal-90
    nennt beim Start den genauen Grund, wenn sie nicht geht, schliesst danach alle Pins wieder und versucht es neu; das Kopfbild
    läuft immer weiter. Pins CS, nRESET und D_READY sind einstellbar.
  * 4.25.0: Das Bild lässt sich jetzt bei jeder Kamera drehen und spiegeln – auch bei der Weitwinkel-Kamera, weiteren Kameras
    und der Wärmebildkamera.
  * 4.25.0: Der 🔊-Knopf im Überlebens-Almanach liest jetzt mit der Piper-Stimme wie das Vorlesen im Digitalen Rucksack
    (Leiste mit Laden-Anzeige, Pause und Stopp); fehlt die Stimme oder antwortet sie nicht, liest die Browser-Stimme mit kurzem
    Hinweis.
  * 4.24.0: Schweizer Karte in 3D: Schalter «2D | 3D» auf der Karte (Mehr → Karte), Gelände zum Neigen und Drehen, auch im
    Vollbild; Höhen aus dem Relief der Topo-Karte oder aus den Höhendaten Schweiz (MoveEye rechnet die Höhen-Kacheln selbst und
    speichert höchstens 256 MB).
  * 4.23.1: Besucherseite /info/: Die Push-Nachricht in «Ein Blick in die App» erscheint jetzt beim Bild «Nachts am Zelt» –
    «MoveEye · Fuchs beim Zelt, 23:36». Hast du dort ein eigenes Bild mit einer beschrifteten Markierung, nennt die Nachricht
    diesen Text statt «Fuchs».
  * 4.23.0: Besucherseite /info/: Jede Karte in «Ein Blick in die App» hat einen eigenen Bildplatz (Mehr → Homepage →
    Produktseite: Bilder) – das Kamerabild im Live-Bild-Handy, der ganze Bildschirm, das Tagebuch und «Nachts am Zelt». Ohne
    eigenes Bild bleiben die bisherigen Bilder. Bildtexte angepasst; das MoveEye-Symbol zeigt die gehende Person im Sichtfeld.
  * 4.23.0: Besucherseite auf dem Webspace (Info/): Deine eigenen Bilder der Produktseite erscheinen jetzt auch dort – mit
    Markierung, ohne Standortdaten. Neuer Schalter «Eigene Bilder auf dem Webspace zeigen» (ab Werk an). Ändert sich ein Bild,
    wird es von selbst neu hochgeladen; ausgeschaltet oder «Zurück zum Beispiel» entfernt es wieder. Vom Gerät kommt sonst
    nichts auf den Webspace.
  * 4.23.0: Das MoveEye-Symbol auf der Startseite der Homepage lebt: Im Sichtfeld geht eine rote Person hin und her, Ecken
    und Sichtfeld gehen mit, das Auge schaut ihr nach und blinzelt ab und zu. Mit «Weniger Bewegung» steht es still.
  * 4.23.0: Startseite der Homepage: neue Kachel «🤖 Roboter-Labor» – öffnet den Simulator im Browser direkt im
    Roboter-Labor (ab Sim 3.80.0).
  * 4.23.0: CI: wackelnde Tests behoben (Erkunden, Teilpaket im HP-Dauertest, Karten-Tests ohne Internet – das Web-Paket der
    Karte kommt aus dem Cache).
  * 4.22.0: Besucherseite /info/ neu gestaltet – feine Radar-Ringe mit langsamem Strahl im Hintergrund, Erkennungs-Ecken,
    Abschnittsleiste am PC, hell oder dunkel wie das Gerät. «Alle Funktionen» mit Suchfeld (Name und Satz, mit Anzahl) und einer
    Kachel mit der Anzahl Funktionen. Schwenkbereich ±135°. «Eine Nacht» spielt jeden Zeitpunkt ganz ab. Akku: Geekworm X1206
    V2.0 als Standard, Waveshare UPS HAT (E) auch möglich. Die Fussnote nennt die Nummer dieser MoveEye.
  * 4.22.0: Karte (Mehr → Übersicht → Karte, Schweiz und Bergtal): Knopf «⛶» unter Zoom und Kompass zeigt den
    Kartenausschnitt im Vollbild – mit allen Knöpfen und der Leiste «📌 Setzen»; «✕» oder Esc schliesst es wieder. Auf dem
    iPhone füllt die Karte den ganzen Bildschirm über der Seite, auch quer.
  * 4.22.0: Interne Änderung: Der Programmtext von 18 Teilen, die ohne Zusatzdaten nicht gebraucht werden (u. a. Packlisten,
    Touren, Offline-Karte, Homepage, Apple Home, Simulator intern, Gehäuse, Spielbereich), steht neu in der Zusatz-ZIP; die
    Hauptdatei ist rund 410 KiB kleiner. Keine sichtbare Änderung.
  * 4.21.0: Startseite der Homepage: Titel, Auge, Satz und alle Kacheln passen ohne Scrollen auf Laptop, iPad und Handy.
    ‹Die Karte des Grossvaters› hat jetzt ‹▶ Ganzes Spiel› und je einen Knopf pro Kapitel. Neue Kachel ‹ℹ️ Besucherseite›:
    MoveEye lädt die Produktseite als Info/ auf den Webspace (Schalter ‹Besucherseite (Info/)›, ab Werk an; dort ohne ‹✕›,
    ‹Senden› kopiert die Anfrage).
  * 4.21.0: CI – Zweige aufräumen: hp-test-Zweige werden jede Nacht automatisch gelöscht.
  * 4.21.0: NEU: «🏕 Wildcamp» auf der Karte – Schutzgebiete aus den offenen Daten des Bundes (Wildruhezonen mit Schutzzeit,
    Jagdbanngebiete, Nationalpark, Vogelreservate, Moore, Auen) mit Schaltern und Legende, je nach Datum kräftig oder blass;
    Antippen zeigt die Schutzzone und eine kurze Notiz zum Wildcampen im Kanton; Hinweise bei eigenen Orten (Nachtlager) und bei
    Touren durch eine Zone; im Bergtal erfundene Wildruhezonen zum Üben. Information, keine Rechtsberatung.
  * 4.20.1: «systemctl stop» endet sauber mit Exit-Code 0 – auch während MoveEye noch lädt (systemd zeigte sonst «failed»);
    Selbsttest der Servo-Bewegung: der letzte Schritt bremst nie stärker als erlaubt, Zufallsschritte mit festem Startwert. CI:
    Integration prüft nach Regeln statt immer alles (vollständig mit «[voll]» oder bei CI-Änderungen), main bei jedem Push und
    jede Nacht alles; Gruppe «kern» geteilt (rund 20 statt 31 Minuten); wackelnde Tests behoben; der HP installiert ffmpeg,
    Node.js und Chromium-Bibliotheken selbst.
  * 4.20.0: «🔦 Gäste erwartet» (Einstellungen → Schutz, nur Administrator): solange an, lösen Gäste keinen Alarm aus (nur
    Protokoll und leiser Push «Gast kommt»; Sabotage, Diebstahl und SOS bleiben) – MoveEye leuchtet ihnen mit dem Licht etwa 2 m voraus den Weg; «bis HH:MM» oder Zeitplan. Bekannte Grenze: in der Nacht liegt die
    geschätzte Lage der Gäste 1,5–3,5 m daneben, der Lichtfleck ist darum noch nicht zuverlässig 2 m voraus; mit echter Hardware
    schwenkt die Lampe vorerst nur seitlich
  * 4.20.0: Homepage-Startseite: alle Varianten (auch «A · Bildgeschichte») zeigen jetzt alle Links – MoveEye (Demo), Die Karte
    des Grossvaters, Handy-Funkgerät, Simulator – und oben das bewegte MoveEye-Auge beim Titel (blinzelt, schaut sich um)
  * 4.20.0: Produktseite /info/ neu: Abschnitte beim Scrollen, ruhige Landschaftsbilder ohne Personen, kurzer Film aus dem
    Simulator, Liste «Alle Funktionen» (441) zum Durchsuchen und Kopieren; eigene Fotos (Mehr → Homepage → Produktseite:
    Bilder) ersetzen weiterhin die Beispiele
  * 4.19.0: Karte: neuer Schalter «🗺 Schweiz | ⛰ Bergtal» auf /karte – die Karte des Simulator-Tals wie die Landeskarte (Relief,
    Höhenlinien, 3D, Orte, Wanderwege, Bäche, Seen), geheime Orte erst nach dem Finden im Simulator, live MoveEye / Figur /
    Mover, Touren mit Bergtal-Höhen, «Tour im Sim nachlaufen», Vorschläge
  * 4.18.1: Aufnahmen dürfen bis 8 GB brauchen (vorher 2 GB, höchstens die Hälfte des Laufwerks; beim Update 2 → 8 GB ab 16 GB
    mit Hinweis); Verlauf: Chip «⏪ bis …» (älteste Aufnahme, Tippen = älteste zuerst), Chip «… MB / … GB» führt zur Einstellung;
    Suche in den Einstellungen findet «Aufnahmeordner», «Zeitraffer-Ordner» und «Tagen löschen» (auch in «Einfach»)
  * 4.18.0: Akku (Geekworm X1206): Kälteschutz beim Laden (GPIO 16), Notladen, «Akku schonen», gelernte Laufzeit, «Voll in …»,
    Akku-Gesundheit · Schlafen und Wecken mit der Uhr (RTC) · Licht in Prozent dimmen · Servo 270° prüfen
  * 4.17.1: Verlauf: «Zeitraffer» mit «Videos / Fotos», Hinweis ohne Video · Simulator verbinden / trennen ist kein
    Stromausfall (keine Push, kein Sabotage-Alarm), Schalter «keine Push, solange der Simulator verbunden ist»
  * 4.17.0: Homepage-Startseite: «📷 MoveEye» (das echte MoveEye beim Host, demo/) und «🗺️ Die Karte des Grossvaters»
    (Sim/?grossvater=1, direkt ins Spiel), 5 Sprachen
  * 4.16.1: OpenCV bleibt bei 4.x (opencv-python-headless>=4.8,<5 in requirements.txt, CI, Prüfsatz, HP und Einrichtung): OpenCV
    5 kann das KI-Modell nicht lesen – klare Meldung «OpenCV 5.x cannot read this model» mit Hinweis pip install
    "opencv-python-headless<5" in der Fehlerhilfe
  * 4.16.0: Beim Host: KI-Erkennung (Person, Tier, Fahrzeug; Modell nur von der festen Quelle mit Prüfsumme), Daueraufnahme und
    Zeitraffer (zusammen bis 300 MB), Kopf, Joystick, Teach-in und Patrouille steuern den Simulator der Homepage, Simulator-Tab
    im Hintergrund = «Bild pausiert» statt «Verbinde …», kein Watchdog-Banner beim Warten, Link «Simulator öffnen» richtig,
    «Passwort kommt vom Host (Basic Auth)» · Fehlerkorrektur auf allen Geräten: «guard watch: unsupported operand type(s) for
    +=» mit verbundenem Simulator
  * 4.15.1: Beim Host: das Bild des Simulators kommt als Einzelbilder durch die Leitung (kein Stau mehr, kein «Simulator nicht
    erreichbar»), Hinweis auf den Simulator der Homepage · Spiele beim Host: Spielesammlung, Amazon Queen und die anderen fertigen Spiele lassen sich laden (nur von GitHub, mit Prüfsumme, bis 400 MB)
  * 4.15.0: MoveEye beim Host: eine echte MoveEye statt der Demo – der Simulator auf der Homepage ist die Kamera, Einstellungen
    und Aufnahmen bleiben, nur Bewegungserkennung, keine KI-Modelle; Aufnahme: fehlt ein Video-Encoder (z. B. kein
    Hardware-Encoder), nimmt MoveEye mit einem anderen auf
  * 4.14.0: 💬 Plaudern mit Blinki: frei fragen, was man will (getippt oder gesprochen), mit kurzem Verlauf nur im Speicher; der
    Auslöser am Gerät fragt ab Werk «Plaudern»
  * 4.13.0: Akku: Geekworm X1206 V2.0 wird erkannt (I2C 0x36, nach dem UPS HAT (E)); GPIO 6 und 16 gehören dann der Platine und
    werden nie geschaltet; neue Geräte: Lade-LED GPIO 13, Taste «Schutz» GPIO 12 (ältere Einstellungen behalten 6 / 16)
  * 4.12.0: Topo-Karte: die Offline-Karte der Schweiz als Wanderkarte mit Höhenlinien und Relief (Paket karten-2)
  * 4.11.0: MoveEye als Demo im Internet: demo_start.py startet MoveEye auf einem Webhost unter /demo (nur gezeichnete Szene,
    alle Sperren an, keine Verbindung nach aussen); der Simulator im Browser kann sich mit dieser Demo verbinden · Homepage: der Simulator im Browser kommt in Teilen (index_pck1… .wasm) – die Prüfung meldet sie nicht mehr als falsch
  * 4.10.0: 💬 Blinki fragen: Blinki beantwortet Fragen zur Bedienung und erklärt Fehler – offline auf dem Gerät (Sprachmodell
    auf Knopfdruck laden), wahlweise mit eigener Cloud; Fragen auch gesprochen (Handy 🎙, am Gerät nach 2× klatschen, Knopf oder
    QR-Karte – ab Werk aus) · 📌 Eigene Orte auf der Offline-Karte (setzen, ziehen, bearbeiten; gespeichert im Digitalen Rucksack, GPX / KML / GeoJSON) · 📍 Markier-Karte (experimentell, ab Werk aus): eine gedruckte Karte vor die Kopf-Kamera halten, der Kopf folgt ihr und merkt sich Punkte
  * 4.9.0: Digitaler Rucksack bei Import und Export: überall eine Datei aus dem Rucksack wählen oder einen Export direkt dort
    ablegen · Mein Handy-Hotspot bevorzugen: ein gespeichertes Netz markieren, MoveEye wechselt hin, sobald es da ist (Schalter, ab Werk aus) · 📖 Vorlesen und Datei-Ansicht im Digitalen Rucksack: Geschichten (.txt, .md, .epub, .docx, .pdf) mit der Piper-Stimme vorlesen, mit Lesezeichen
  * 4.8.0: Startseite mit eigenen Bildern: Variante A Bildgeschichte oder B Panorama mit Bildleiste (nur Administrator lädt
    hoch) · Spielesammlung GS-1.25: «Verschollen im Bergtal» zeigt den Fortschritt pro Kapitel (oben und im Menü) und läuft bis 16× schnell; in «Gipfeltreffen» trifft Antippen am Handy wieder die richtige Stelle
  * 4.7.0: Spielesammlung GS-1.24: neues Spiel «Gipfeltreffen» (erstes Level) und «Verschollen im Bergtal» Kapitel 2 «Drei Tage»
    · Fehler behoben: der Passwort-Dialog nimmt dem Feld «Wiederholen» den Cursor nicht mehr weg
  * 4.6.0: Mitteilungen pausieren: Push-Pause, die von selbst endet (15 min bis «bis ich zurück bin»), 🔕 auf der Glocke –
    Sabotage, SOS und Akku kommen immer
  * 4.5.0: Unterseiten öffnen als Fenster über der Seite – ab Werk «Mitte»; wählbar unter Einstellungen: «Von unten», «Mitte»,
    «Von der Seite» oder wie bisher «Ganze Seite». Dialoge aus dem Fenster (z. B. Passwort, neuer Benutzer) liegen darüber.
  * 4.4.0: Zwei Teile. (1) Live → «Bedienung»: «🕹 Kopf steuern» lässt sich für sich einklappen; «⏹ Stopp» bleibt immer sichtbar.
    (2) Homepage-Karte: drei Schalter – Startseite, Funkgerät und Simulator einzeln hochladen (aus = nicht hochgeladen und auf
    dem Webspace nie gelöscht); neu «Öffentliche Adresse»
    (nur https), und eine Seite mit Passwortschutz des Webspace gilt bei der Prüfung als «🔒 geschützt ✓».
  * 4.3.0: Fünf Teile. (1) Produktseite /info/ mit Bildern: echte App-Bilder (Live, Tagebuch, Mehr) und ruhige Beispielbilder; neu «🖼
    Produktseite: Bilder» in der Karte «Homepage» – eigene Fotos für die Seite hochladen (nur Admin; ohne Ortsangaben und
    Kamera-Daten, verkleinert). (2) «📻 Radio» spielt weiter, wenn man
    die Seite verlässt; solange es spielt, steht 📻 oben in der Kopfzeile (antippen = zurück zum Radio). (3) Jede Seite und jedes
    Fenster hat einen Weg zurück, auch als App vom Home-Bildschirm (Handy-Funkgerät, Bild gross, Update / Neustart); Downloads gehen
    in der App überall ins Teilen-Blatt. (4) «Was war das?» lässt sich auf Live zuklappen. (5) Homepage: neuer Schalter «Startseite mit
    hochladen» (ab Werk aus – dann bleibt die Startseite auf dem Webspace unberührt).
  * 4.2.0: Zwei Teile. (1) Die Bedienleiste oben ist eine Zeile schmaler: «Einfach / Experte» ist ein Knopf in der Leiste, die
    Zeile «Darstellung» fällt weg, ⇕ klappt alle Karten auf und zu, die Symbole sitzen neu (Fenster und Webseite). (2) Bauen auf
    dem Handy: keine Seite mehr breiter als der Bildschirm, Druckdateien untereinander; in Drucken neu die Spalte «Nr.» (wie im
    Dateinamen), «Wände» erst ab 480 px.
  * 4.1.0: «📻 Radio» auch im Browser: «📱 dieser Browser» spielt den Sender auf dem Handy, der Lautsprecher bleibt still; geht es
    direkt nicht, läuft der Strom über MoveEye (höchstens 2 Zuhörer). Sicherheit: MoveEye holt Radio-Ströme nur noch von
    öffentlichen Adressen – auch nach Umleitungen und aus Wiedergabelisten; ein selbst eingetragener Sender im Heimnetz spielt
    nur über den Lautsprecher.
  * 4.0.0: MoveEye 4.0: Mehr → Bauen → Drucken zeigt neu «🧳 Transportsicherung (noch nicht erprobt)» – Haube, Drehsperre-Klammer
    und Schutzschale zum Drucken (einzeln oder als ZIP mit Anleitung), in der 3D-Werkstatt mit einem Schalter einblendbar. Die
    Gehäuse-Nummer bleibt 5.3.1. Neu auch auf der Seite «Handy-Funkgerät»: Reiter «🔏 Bild» – Botschaft im Bild
    verstecken und lesen, ganz ohne Netz.
  * 3.99.0: Zwei Teile. (1) «📻 Radio» (Mehr → Unterwegs): Internet-Radio über den Lautsprecher, Sender suchen im offenen
    Verzeichnis radio-browser.info, Einschlaf-Timer, Radio als Wecker; Sirene, Ansagen, Gegensprechen und Morse haben Vorrang.
    (2) «🏠 Apple Home» (Beta, Einstellungen → Netz & Zugang, nur Admin, ab Werk aus): Kamera, Bewegungsmelder, Schutz, Kopf und
    Licht in der Home-App über Homebridge; Ausschalten mit PIN bleibt abgelehnt, ausser der Besitzer erlaubt es.
  * 3.98.0: Vier Teile. (1) Funk: «Hören» auf dem iPhone geht zuverlässig; mit Schlüssel nur noch V2; Nachrichten als Audiodatei
    speichern und einlesen; neu «Mehrton» (MFSK, 3–5 Zeichen pro Sekunde, mit Fehlerkorrektur). (2) Produktseite /info/ neu
    gestaltet wie die App, mit den neuen Funktionen. (3) Digitaler Rucksack: «🔏 Botschaft im Bild» – ein geheimer Text
    verschlüsselt in einem Foto. (4) «Was war das?» zeigt kleine Rahmen vergrössert neben dem Bild.
  * 3.97.0: Ein einheitlicher Stil auf allen Seiten wie unter «Mehr»: klare Zeilen mit Zustand, Gehtest und Tipps als Zeilen im
    Live-Bereich; ist kein Mikrofon eingesteckt, steht ein grauer Hinweis statt einer Warnung. Neu: Reiter «★ Favoriten»
    vor «Live»: Seiten, Schalter, Aktionen und Spiele als Kacheln, pro Benutzer gemerkt; hinzufügen mit ☆ am Ende jeder Zeile.
  * 3.96.0: Fünf Teile. (1) Zeitraffer: jeden Tag automatisch ein Video. (2) CPU- und Akku-Chip in der Kopfzeile «Bedienung»,
    für Zuschauer in der Statuszeile. (3) Mehr → «🌐 Homepage»: öffentliche Seiten auf dem eigenen Webspace. (4) Alarm-Pushes mit
    Knopf «📷 Live öffnen». (5) «⏪ Zeitfenster»: Abstand der Bilder einstellbar.
  * 3.95.1: Unter der Haube: die Programmdatei ist rund 340 KB kleiner (deutsche Texte der Übersetzungstabellen in der
    Zusatzdatei, kein überflüssiger Leerraum im Code); am Verhalten ändert sich nichts.
  * 3.95.0: Zwei Teile. (1) «⏪ Zeitfenster» im Live-Bild: Damals / Jetzt pro Blickrichtung. (2) «🔥 Glut-Wächter»: die
    Feuerstelle merken und fragen «Ist das Feuer aus?».
  * 3.94.0: Drei Teile. (1) Live-Bild: ruhige Animationen und ein CPU-Chip im Bild. (2) «🧳 Transportmodus» für die
    Transportkappe: der Kopf fährt in die Transport-Lage und bleibt dort. (3) Digitaler Rucksack im Netzwerk: auf Wunsch eine
    Freigabe «rucksack» über SMB (ab Werk aus), damit PC und Handy im eigenen Netz direkt darauf zugreifen.
  * 3.93.0: Drei Teile. (1) Design «Klar», Etappe 2 – der Kopf: Reiter mit ruhigen Linien-Symbolen, klarere Kopf-Knöpfe, auch im
    Pi-Fenster. (2) Schach: Bewertungsbalken links neben dem Brett wie bei Lichess (Spielesammlung GS-1.22). (3) Morse-Modus:
    «Eigenes Protokoll (2 Töne)» und «📻 Handy-Funkgerät» – ein Handy wird zum Sender und Empfänger, auch ohne MoveEye.
  * 3.92.2: Zwei Teile. (1) Kameras: nach dem Trennen vom Simulator kommt genau die Kamera-Liste von vorher zurück – keine
    zweite «Pi camera 0» mehr, die die Hauptkamera blockiert («Camera __init__ sequence did not complete»); ein solches Doppel
    wird beim Start von selbst aufgeräumt. (2) Spielecke: alle Spiel-Kacheln mit kurzen, gleich langen Texten in fünf Sprachen,
    zwei Zeilen, gleich hohe Reihen (Spielesammlung GS-1.21).
  * 3.92.1: «Verschollen im Bergtal»: Spieltempo ⏩ 1× / 2× / 4× und ⏸ Pause (Spielesammlung GS-1.20).
  * 3.92.0: Design «Klar», Etappe 1: ruhigere Kopfzeile mit aufklappbarer Statuszeile, klarere Gast-Seiten (ein Knopf «Digitaler
    Rucksack»), aufgeräumte Menüs in Web und Fenster; «Mehr» in vier Gruppen (Unterwegs · Spielen · Hilfe & Drucken · Gerät).
    «Einrichtung» und «Werkseinstellungen» stehen jetzt unter Einstellungen → System.
  * 3.91.0: Zwei Teile. (1) «🔍 Lupe» im Live-Bild: nur das Bild vergrössern, nicht die ganze Seite – Rahmen ziehen oder mit zwei
    Fingern zoomen; der Ausschnitt kommt scharf aus der vollen Auflösung der Kamera, Privatsphäre-Zonen bleiben schwarz; mit
    Kopf-Recht dreht der Kopf den Bereich in die Mitte. Bei eingeschaltetem Schutz nur auf Wunsch (höchstens alle 10 s). Auch im
    Pi-Fenster. (2) Morse-Modus, Schritt 2: Empfang auch über das Mikrofon (ab Werk aus, es wird kein Ton gespeichert), IR-Test
    zwischen zwei MoveEye, «Gegenstelle testen» in Web und Fenster.
  * 3.90.0: Autostart einheitlich: der Dienst startet einen festen kleinen Starter, der genau die Programmdatei startet, die
    MoveEye mit Grösse und Prüfsumme vermerkt hat – nach einem Update muss niemand mehr den Dienst neu einrichten, auch nicht
    den System-Dienst (sudo … --install-service). Die bestehende Einrichtung wird beim ersten Start einmal umgestellt, ohne dass
    MoveEye anhält. Eine fremde, veränderte oder halb geladene Datei startet der Starter nie.
  * 3.89.1: «Flight of the Amazon Queen» läuft jetzt auch auf iPhone und iPad (neue Engine, nur rund 12 MB neu laden – die
    Spielstände bleiben): die Kachel steht bei «👆 Touch», keine Warnseite mehr; am Spielende und bei einem Fehler bleibt eine
    Tafel stehen statt einer leeren Seite. Wer das Spiel schon hat: unter Werkzeuge → Queen «⬆ Neue Fassung laden».
  * 3.89.0: Weitwinkel-KI: Person, Tier und Fahrzeug im Weitwinkelbild rufen den Kopf; Zonen grün (auslösen) und rot
    (ignorieren) mit Zielen pro Montage; nachts zählt ein Personen-Alarm nur, wenn das Wärmebild in seiner Richtung Wärme sieht
    – ab jetzt auf allen Geräten an (einmaliger Hinweis, abschaltbar).
  * 3.88.0: Drei Teile. (1) Neues Spiel «Verschollen im Bergtal», Kapitel 1: ein Aufbau-Abenteuer – ohne Erinnerung in einer
    Berghütte, nur dein Hund und die Kamera MoveEye (Spielecke, hinter «A Dark Room»; Spielesammlung GS-1.19). (2) Über dem
    offenen Passwort-Fenster erscheint kein Tipp und keine Tour mehr. (3) Unter der Haube: die Programmdatei ist nochmals rund
    130 KB kleiner; am Verhalten ändert sich nichts.
  * 3.87.1: Wichtig: Nach einem Update kommt die Webseite wieder. Bisher konnte MoveEye direkt nach dem Neustart seinen eigenen
    Autostart-Dienst anhalten – die Seite blieb weg, bis der Pi neu gestartet wurde. Jetzt nie mehr; hängt ein Start trotzdem
    länger als 90 Sekunden, startet MoveEye sich von selbst neu und schreibt auf, wo es hing (das zählt nicht als Stromausfall).
    Belegt ein anderes Programm den Port der Webseite, bewacht MoveEye weiter und meldet es einmal. Teilen mit verpixelten
    Gesichtern stürzt auf dem Pi nicht mehr ab. Höhenprofil nur noch für Routen bis 300 km. Schach: «Vorziehen» wie auf
    Lichess – während der Gegner überlegt, kannst du deinen nächsten Zug schon setzen; er wird ausgeführt, sobald du dran bist
    (gegen den Computer und auf zwei Handys). Spielesammlung GS-1.18.
  * 3.87.0: Nachtsicht: Die Kachel «🌙 Nachtsicht» schaltet jetzt wirklich aus, auch wenn «Heute Nacht bewachen» die automatische
    Nachtsicht eingeschaltet hatte (sie bleibt dann aus, bis du sie wieder einschaltest). Spiele: «A Dark Room» läuft jetzt auch
    am iPhone, mit Pfeiltasten am Bildschirm auf der Karte und im Weltraum (Spielesammlung GS-1.17).
  * 3.86.1: Touren: Die «Höhendaten Schweiz» sind da (60 MB, swisstopo DHM25, 25 m). Der Administrator lädt sie auf der Karte
    unter «Touren»; danach bekommen auch gezeichnete Routen Auf- und Abstieg, Höhenprofil und Wanderzeit. Ausserhalb der Daten
    steht «keine Höhendaten». Bei gezeichneten Routen heisst der Hinweis neu «aus dem Höhenmodell, geglättet».
  * 3.86.0: Neu: Morse-Modus (Mehr → «📡 Morse-Modus», nur Administrator, mit PIN wenn der Schutz an ist). Solange er läuft, ist
    der Schutz PAUSIERT – 10 Minuten, höchstens 30, danach ist alles wie vorher. Senden mit weissem Licht, Infrarot, Relais,
    Status-LED oder Lautsprecher (sichtbares Licht blinkt nie schneller als 3-mal pro Sekunde); Lesen mit der Kamera, der Text
    erscheint im Live-Bild, im Verlauf und als eine Push-Meldung. Ein empfangener Text ist nie ein Befehl.
  * 3.85.0: Vier Teile. (1) Touren auf der Karte: neue Kachel «🗺 Karte» unter «Mehr»; auf der Karte Touren zeichnen, speichern,
    als GPX/KML oder alle als ZIP mitnehmen; KML/GPX einlesen (auch aus der swisstopo-App) mit Auf-/Abstieg, Höhenprofil und
    Wanderzeit; Gäste sehen freigegebene Touren nur zum Ansehen. Höhendaten Schweiz für gezeichnete Routen: kommt mit einem
    Update. (2) Akku: Die Meldung «Akku bis Sonnenaufgang?» kommt nicht mehr nach jedem Neustart – am Netz nie, nach dem Start
    erst wenn die Schätzung steht, pro Abend einmal (auch über einen Neustart); fast leer meldet weiter sofort. Anzeige am Netz:
    «Netzbetrieb» / «lädt». (3) Unter der Haube: ein Simulator-Test (Privatplatz) hängt nicht mehr vom Zufall ab.
    (4) Der «Datentausch» heisst neu überall «Digitaler Rucksack» (nur der Name: Adressen, Rechte und Ordner bleiben).
  * 3.84.2: Queen – iPhone-Test, zweite Runde (Test fotaqios-10): «Aufgeben» → «Ja» endet neu mit der Tafel «Spiel beendet» und
    «Nochmal» statt mit einer Fehlermeldung. Fehler bleiben als Tafel mit «Fehler kopieren» stehen. Die Testseite meldet Start,
    Ende und Fehler an MoveEye: «Meldungen vom Test» im Kasten des Spiels (nur Administrator). Daten-Abrufe werden wiederholt.
    Den Test einmal neu installieren.
  * 3.84.1: Almanach: Neu oben links die Taste «‹ Zurück» – vom Artikel ins Kapitel, vom Kapitel zum Inhalt, vom Inhalt zu
    «Mehr». Die Zurück-Geste des Handys geht durch dieselben Ansichten, ein vergrössertes Bild hat «✕ Schliessen». «✕» verlässt
    den Almanach wie bisher mit einem Tipp. Offline-Karte: oben «‹ Mehr».
  * 3.84.0: Neu für den Besitzer: «Queen – iPhone-Test» (Mehr → Spielecke, im Kasten von «Flight of the Amazon Queen», nur
    Administrator). Zwei Test-Fassungen A und B für iPhone/iPad – Spieldaten in Stücken, kleineres Programm. Das Spiel selbst
    bleibt unverändert. Ob der Absturz auf dem iPhone weg ist, zeigt erst das Gerät.
  * 3.83.4: Packlisten: Auch sehr lange, ungewöhnlich gebaute Texte halten MoveEye beim Einlesen nicht mehr auf (eine Prüfung
    auf GitHub hatte das bei 3.83.3 gezeigt).
  * 3.83.3: Unter der Haube: Die Programmdatei ist um rund 370 KB kleiner (Prüf-Code und Almanach-Texte liegen jetzt im
    Daten-Paket); am Verhalten ändert sich nichts. Ohne Daten-Paket zeigt der Almanach neu wenigstens das Notfall-Kapitel.
  * 3.83.2: Packlisten: Import versteht jetzt auch Listen aus Apple Notizen und Markdown-Listen (Überschriften wie **KLEIDUNG**,
    Gewichte wie «550g» direkt am Wort); eigene Kategorien bleiben erhalten; Überschriften in eingefügtem Text werden als
    Kategorie erkannt; ähnliche Einträge werden beim Import markiert; die Tipp-Karte verdeckt die Eingabezeile nicht mehr. Sehr
    lange oder absichtlich verdrehte Zeilen in einer Import-Datei können MoveEye nicht mehr aufhalten.
  * 3.83.1: Almanach: Beschriftungen in den Bildern werden auf keinem Gerät mehr abgeschnitten.
  * 3.83.0: Überlebens-Almanach neu: Bilder in jedem Kapitel, acht Knoten Schritt für Schritt gezeichnet, neue Kapitel
    «Tierspuren» und «Essbar oder giftig?», dein Standort für den Notruf (Schweizer Koordinaten), Luftdruck-Trend, «Heute Nacht»
    mit Sonne und Mond, und eine SOS-Lampe, die auch Gäste im WLAN einschalten können. Erste-Hilfe-Texte mit Schweizer Quellen
    abgeglichen (Samariter, Rega, SAC, BAG, Tox Info).
  * 3.82.0: Neu im Datentausch: Packlisten. Listen anlegen oder aus Text, Excel und CSV übernehmen (immer mit Vorschau); pro
    Gegenstand Gewicht, Anzahl, Kategorie und Foto; Gesamtgewicht mit Ziel, Basisgewicht und Verbrauch getrennt;
    «Kaufen»-Ansicht; gemeinsam packen von mehreren Handys; Vorlagen, Kopieren, Drucken und Export.
  * 3.81.3: Anleitung auf Italienisch: die Seite ist am Handy nicht mehr breiter als der Bildschirm (ein langer Eintrag im
    Inhaltsverzeichnis wird jetzt gekürzt angezeigt).
  * 3.81.2: Vorbereitung im Hintergrund: MoveEye kann neue Simulator-Versionen künftig auch als Anhang einer Veröffentlichung
    holen und weitergeben (spart Platz im Projekt). Für dich ändert sich nichts.
  * 3.81.1: Übersetzungen ergänzt: Französisch, Italienisch und Rätoromanisch sind jetzt vollständig (rund 950 Texte, vor allem
    Werkzeuge, Simulator-Seite und Spielecke); nicht von Muttersprachlern gegengelesen.
  * 3.81.0: Offline-Karte der Schweiz: Karte und Ortssuche ohne Internet, einmal als Verwalter nachladen unter Einstellungen →
    Standort (ca. 670 MB, braucht freien Platz auf der SD-Karte); neue Seite «Karte»; Standort durch Antippen oder Suchen
    setzen; Aufnahmen zeigen ihren Ort auf der Karte; im Simulator «Ort von der Karte» ohne Internet wählen. ©
    OpenStreetMap-Mitwirkende. QR-Befehls-Karten: gesperrte QR-Karten bleiben auch nach einem Stromausfall gesperrt.
  * 3.80.0: Neu (Versuch, ab Werk aus): QR-Befehls-Karten. Eine gedruckte Karte vor die Kamera halten löst einen Befehl aus:
    Push mit eigenem Text (auch mit Foto), Text vorlesen, Notiz im Verlauf, Aufnahme starten, Licht/Relais, Kopf auf eine
    Position, Profil wechseln. Karten erstellst du in der «Karten-Werkstatt» unter Mehr; es gelten nur Karten von deinem
    MoveEye; Ausschalten per Karte geht nicht. Einschalten: Einstellungen → Kameras & Kopf → «QR-Befehls-Karten». Reichweite
    etwa 80 cm bei Postkartengrösse, etwa 2 m bei A4 (geschätzt, nicht an der echten Kamera gemessen).
  * 3.79.0: Datentausch: Fotos vom iPhone bleiben nicht mehr bei 0 % hängen (jedes Stück hat jetzt ein Zeitlimit, wird bei
    Bedarf wiederholt und in kleineren Stücken gesendet; nach einem Fehler geht es mit «Nochmal versuchen» dort weiter, wo es
    aufgehört hat). Erster Start ruhiger: Hinweise erscheinen nacheinander statt gleichzeitig; nach einer Neuinstallation keine
    Versions-Neuigkeiten.
  * 3.78.0: «Was nun?»: fünf neue Bilder (jetzt 15), noch schwieriger, mit der neuen Stufe «Meister+»; Bilder mit mehreren
    Räumen und gegen die Zeit; ein Notizbuch sammelt gefundene Hinweise; Bestzeit pro Bild; bisherige Sterne bleiben erhalten.
  * 3.77.0: Schach zu zweit mit je einem Handy: Ein Handy erstellt ein Spiel und zeigt einen kurzen Code (oder QR-Code), das
    andere tritt bei. Die Partie läuft über dein MoveEye, auch für Gäste, solange «Spiele freigeben» an ist. Remis anbieten, Zug
    zurück auf Anfrage, Revanche, Zuschauen mit dem Code; nach einer Verbindungspause geht es von selbst weiter. Spielesammlung
    einmal neu laden: Mehr → Spielen → Spielecke → «Installieren / aktualisieren»
  * 3.76.1: Spiel «Was nun?»: Im Hochformat reagiert das Spiel jetzt genau dort, wo man tippt (das Bild verschob sich vorher
    nach dem Antippen leicht). Spielesammlung einmal neu laden: Mehr → Spielen → Spielecke → «Installieren / aktualisieren»
  * 3.76.0: Spielecke: neues Schach ersetzt das alte – letzter Zug markiert, mögliche Felder als Punkte, animierte Züge, alles
    auf Deutsch, 8 Stärke-Stufen, Tipp-Knopf, Lern-Modus mit Warnung vor groben Fehlern, Zug zurück, zu zweit am selben Gerät,
    die Partie wird gespeichert. Spielesammlung einmal neu laden: Mehr → Spielen → Spielecke → «Installieren / aktualisieren»
  * 3.75.0: Spiel «Was nun?»: fünf neue Bilder (jetzt zehn) mit Schwierigkeitsgraden von leicht bis Meister. Ab Bild 6 kann man
    Dinge mitnehmen und kombinieren; manche Bilder haben zwei Lösungswege und eine Meister-Lösung. Bisherige Sterne bleiben
    erhalten. Spielesammlung einmal neu laden: Mehr → Spielen → Spielecke → «Installieren / aktualisieren»
  * 3.74.0: Spielecke: drei neue Spiele zum Nachladen unter Mehr → Spielen → Spielecke → «Weitere Spiele zum Nachladen»:
    «Abenteuer mit Angst» (interaktive Geschichte, ab ca. 12 Jahren), «Heroine Dusk» (Verlies-Rollenspiel, Englisch) und «HexGL»
    (3D-Rennspiel). Unter «Mehr» gibt es nur noch einen Eingang «Spielen»; die Spielecke ist dort die oberste Kachel, «Spiele
    freigeben» steht auf der Spielecke
  * 3.73.0: Spielecke: Wobbly Truck mit Nitro, Zeitlupe bei grossen Stunts, Effekten und Ton, grosser Combo-Anzeige,
    Geist-Fahrer (deine beste Fahrt fährt mit), fünf Welten (Wüste, Wald, Schnee, Vulkan, Nacht), neuen Elementen (Sprungfeder,
    Einsturzbrücke, Feuerringe, Felsen, Eis, Schlamm) und einer Verfolgungsjagd alle 1000 m – der Rekord der Stunt-Piste beginnt
    neu, der alte bleibt als «alte Strecke» sichtbar. Neues Spiel «Was nun?»: Bilder-Rätsel mit 5 Bildern, Sternen, Tipp-Knopf
    und Geheimnissen (Idee von Elektro). Spielesammlung einmal neu laden: Mehr → Spielecke → «Installieren / aktualisieren»
  * 3.72.0: Sicherheit und Anzeige nachgebessert: Die PIN fürs Ausschalten gilt jetzt überall im Browser (auch Modus
    «Transport», «Camping aus» und der Kurzbefehl). Benutzer ohne Admin-Rechte kommen nicht mehr an alte Einstellungs-Kopien und
    schalten den Fernzugriff nicht. «Wachsam» lässt die Sirene von «Voll» nicht mehr an, Ein / Aus wird sofort gespeichert. Die
    Karte «Sicherheit» ist wieder da, oben steht «N Hinweise» statt «alles ok», wenn etwas gemeldet wird, deutsche Seiten sind
    durchgehend deutsch, und das Protokoll ist ruhiger
  * 3.71.1: Live-Bild aufgeräumt: Die Knöpfe oben im Bild und die kleinen Kamera-Bilder erscheinen erst, wenn du das Bild
    antippst (am PC: Maus darüber), und verschwinden nach 4 Sekunden wieder. Immer zeigen: Einstellungen → Netzwerk & Zugang →
    Web-Stream → «Knöpfe im Live-Bild immer zeigen» (Experte, gilt nur auf diesem Gerät). Kameras heissen jetzt auch auf Deutsch
    «USB-Kamera» und «Pi-Kamera»
  * 3.71.0: Live-Bild am echten Gerät: kleine Bilder aller Kameras (Kopf, Weitwinkel, Wärmebild, USB-, Pi- und Netzwerk-Kameras)
    oben links – antippen zeigt diese Kamera gross (nur die Anzeige, Erkennung und Einstellungen bleiben); fehlt Kopf,
    Weitwinkel oder Wärmebild, eine graue Kachel «nicht angeschlossen»; bei vielen Kameras «⋯ Kameras»
  * 3.70.2: Flight of the Amazon Queen: Hinweis «Am PC spielen – auf iPad/iPhone stürzt es ab» auf der Kachel (jetzt in der
    Gruppe «⌨️ Am PC mit Tastatur und Maus»); auf iPad/iPhone kommt vor dem Start eine Warnung mit «Trotzdem starten»
  * 3.70.1: Simulator-Betrieb: Hinweis «💧 Linse verschmutzt», wenn im Simulator viel Wasser oder Beschlag auf der Linse ist, mit
    Knopf «🧽 Linse putzen» (ab Sim 3.67.1)
  * 3.70.0: Spielecke: Wobbly Truck mit neuer Stunt-Piste – 14 wechselnde Abschnitte (Half-Pipe, Tunnel, Lücken, Trampolin …),
    Supersprünge, neue Stunts, eigener Rekord (Spielesammlung GS-1.7)
  * 3.69.2: Spielecke über https: die Bilder der Kacheln (Kevlaschef, Quantum, FOTAQ) erscheinen wieder – sie kommen jetzt vom
    gleichen Server wie die Seite
  * 3.69.1: iPhone «Zum Home-Bildschirm»: MoveEye-Symbol statt schwarzem «M» – das Symbol steckt jetzt direkt in der Seite (iOS
    lädt es sonst nicht über das eigene Zertifikat)
  * 3.69.0: Spielecke: «Flight of the Amazon Queen» (1995, CD-Fassung mit Sprachausgabe, Deutsch/Englisch) – ScummVM im Browser,
    Admin lädt es einmal (Sprache wählen, feste Prüfsumme, 2 GB bleiben frei)
  * 3.68.1: Härtung: hochgeladene Bilder (Untersuchen, Datentausch-Vorschau, KI-Helfer) – Grösse aus dem Dateikopf
    (JPEG/PNG/WebP), Pixelbomben über 60 MP oder 20 000 px je Seite werden ohne Dekodieren abgewiesen
  * 3.68.0: 🔍 Untersuchen: im Live-Bild einen Bereich (oder das ganze Bild) untersuchen – KI und BioCLIP sagen, was zu sehen
    ist, mit Infokarten; wahlweise fährt der Kopf zuerst dorthin (Recht «Kopf»); «📷 Foto untersuchen» für ein eigenes Foto (bis
    15 MB); Funde landen im Datentausch-Ordner «Funde» (Grenzen und freier Platz wie jeder Upload); Gäste ohne Kopf-Bewegung;
    Knopf im Pi-Fenster.
  * 3.67.0: 🌿 Bestimmen: zu jeder erkannten Art eine kurze Infokarte (Beschreibung aus Wikipedia, gekürzt, mit Quelle und Lizenz
    CC BY-SA 4.0 auf jeder Karte; Link zum ganzen Artikel), für über 10'000 Arten offline – die Datei (2,7 MB, feste Prüfsumme)
    wird mit dem Modell geladen.
  * 3.66.1: Spielesammlung GS-1.6: Wobbly Truck mit Landehilfe im leichten Modus; der Knopf «✕ Zurück» sucht sich in allen
    Spielen einen freien Platz (oder bleibt weg, wenn das Spiel einen eigenen Zurück-Link hat) und überdeckt keine Spiel-Knöpfe
    mehr.
  * 3.66.0: Spielesammlung GS-1.5: Wobbly Truck mit Motorrad, Stunt-Piste, Stunts, Kombos und Einstellungen; Spielecke (Mehr →
    Spielecke) und Gast-Spieleabend mit denselben Spiel-Kacheln wie die Spielesammlung, kurz «✓ N Spiele installiert».
  * 3.65.0: Spielesammlung GS-1.4: 36 neue Browserspiele (12 Kevlaschef Games, 24 Quantum Games) – am Handy mit Antippen, am PC
    mit Tasten, offline, in 5 Sprachen; © 2026 Kevlaschef, mit Erlaubnis des Rechteinhabers.
  * 3.64.0: 🌿 Bestimmen im Datentausch: MoveEye erkennt auf einem Foto die Art (Pflanze, Tier, Pilz, Insekt; BioCLIP, ganz auf
    dem Pi, über 10'000 Arten), Top 3 mit deutschem und lateinischem Namen; das Modell (etwa 350 MB, feste Prüfsumme) wird beim
    ersten Mal nach einer Rückfrage geladen. Fehlerkorrektur: Benutzer mit eigener Rolle (z. B. «Familie») bekamen auf jeder
    Seite eine Fehlermeldung für zwei Seiten-Skripte. Gehäuse-Daten 5.3.1 (Adapter 28 für das alte UPS HAT) auch in MoveEye.
  * 3.63.2: Fehlerkorrektur: langes Drücken auf «Ansicht» – öffnet sich das Menü unter dem Finger, schliesst es das Loslassen
    nicht mehr sofort. Dazu Sim 3.59.0: Besucher meiden deinen Platz, neue Einbruch-Abläufe (Nachts ums Zelt schleichen,
    Velo-Diebstahl), Erkennungstest-Plan «real».
  * 3.63.1: Fehlerkorrektur: Selbsttest «Fertig kaufen» (639zj) erkennt den Eintrag im Fenster «Mehr» auch, wenn der Datentausch
    ihn umhüllt (nur im CI mit Fenster sichtbar).
  * 3.63.0: 📁 Datentausch unter Mehr: Fotos, Videos und Dokumente teilen (Für alle / Meine Dateien, Ordner, Vorschaubilder,
    Hochladen in Stücken), 📝 Texte im Browser bearbeiten mit Versionen, 💬 Chats; neue Rechte pro Benutzer, Gäste nur ansehen,
    Grenzen und immer 2 GB frei, Push gebündelt.
  * 3.62.1: Piper: «Piper installieren» richtet auch espeak-ng selbst ein, wenn es fehlt (apt, ohne Passwort-Abfrage, mit
    Zeitlimit; als root direkt, sonst sudo -n), mit Fortschritt und klarer Meldung, wenn es nicht geht («espeak-ng konnte nicht
    installiert werden – …»).
  * 3.62.0: Piper-Stimme: MoveEye spricht Ansagen mit einer natürlichen Offline-Stimme (Thorsten; Stimme pro Sprache, Tempo,
    Lautstärke, «Stimme testen»), einmal geladen mit fester Prüfsumme; Ansagen auch im Browser («🔊 Ton im Browser»), im
    Pi-Fenster und im Simulator; ohne Piper die alte Stimme.
  * 3.61.0: Simulator intern: MoveEye Sim läuft abgespeckt direkt auf dem Pi 5 (Reiter Simulator → «🧪 Simulator intern (auf
    diesem Pi) ausprobieren»), Paket signiert geprüft, «Beenden» = zurück zur vorherigen Verbindung; alte Desktop-Symbole «MW
    Sim · Basis» und x86-«MoveEye Sim» werden aufgeräumt. Dazu Sim 3.57.0: Gerät wie das echte (Gehäuse v5.3), Pflanzen
    natürlicher, PS5-Controller am Simulator-PC.
  * 3.60.0: Fehlalarme und Pushes: MoveEye merkt sich Fehlalarm-Stellen und fragt nach 3 Fehlalarmen in 7 Tagen einmal «künftig
    ignorieren?», Windschutz für Pflanzen-Bereiche, Alarme in der Pause gebündelt («+N weitere in M Min.» mit Bildstreifen),
    Zonen-Name im Push, kurzer Clip (ab Werk aus), «Bilder bleiben zu Hause» (ab Werk aus); doppelte Bestätigung im
    Erkennungstest messbar · Objekte und Profile: Erkennungsprofile 🏕️ Nacht am Zelt · 🌳 Garten tagsüber · 🏠 Hausüberwachung · 🔋
    Akku sparen (von Hand, per Zeitplan, vom Modus oder bei tiefem Akku; ohne Profil wie bisher), Wildtiere mit Namen («🦊 Fuchs
    beim Zelt»), Fahrzeuge je Art melden / nur protokollieren / ignorieren, «📦 Paket vor der Tür», liegen gelassene und
    verschwundene Gegenstände; im Akku- und Nachtprofil rechnet die KI weniger.
  * 3.59.0: MoveEye-Datei schlank: Hauptdatei von 5,0 auf 3,4 MB (mehr in die Zusatzdatei: Übersetzungen, Anleitung, Web-Teile;
    gebaute Datei ohne Kommentare, mit Tabs, gleiche Zeilennummern). Ohne Zusatzdatei startet MoveEye wieder im Kern, mit «Jetzt
    nachladen». Grenze: Warnung ab 4 MiB, Abbruch ab 5 MiB.
  * 3.58.0: Weitwinkel = Wache: leichte KI im Weitwinkelbild – nur Personen rufen den Kopf (Tiere / Fahrzeuge wählbar),
    Auslösezonen im Weitwinkelbild (Zonen-Editor 🔭), nachts mit Wärmebild kein Personen-Alarm ohne Wärme (ab Werk an, ohne
    Wärmebild wie bisher); Anleitung «Weitwinkel einrichten und testen».
  * 3.57.0: Drei Kamera-Ansichten: Knopf «Ansicht» schaltet das Hauptbild 🎯 Kopf → 🌡 Wärmebild → 🔭 Weitwinkel (mit Rahmen, wohin
    der Kopf schaut), lang drücken = Auswahl; kleines Übersichtsbild in der Ecke (antippen = tauschen, pro Gerät gemerkt) –
    Live, Controller-Ansicht, Sim-Ansicht und Pi-Fenster.
  * 3.56.0: Drei Spuren: MoveEye, Simulator und Gehäuse haben je eine eigene Nummer und erscheinen einzeln; MoveEye prüft den
    Simulator für /sim über die signierte Liste (versions.json «sim»), der HP holt neue Simulatoren selbst, das Versions-Paar
    warnt nur noch unter der Mindestversion.
  * 3.55.2: Kamerabilder: Nur sichtbare Bilder halten eine Verbindung offen; die Vorschauen unter Einstellungen → Kameras kommen
    als Einzelbilder (2 pro Sekunde); bleibt ein Bild 5 s ohne neues Bild, verbindet es sich selbst neu (kein «noch kein Bild»
    mehr bis zum Neuladen); ↻ lädt den aktuellen Reiter neu, statt zu Live zu springen.
  * 3.55.1: Simulator: kein Absturz mehr bei KI-Trainingsbildern «Vielfalt hoch» (Morgen im Bergtal in einer Welt); Tropfen und
    Beschlag auf der Linse funktionieren jetzt auch im Kompatibilitäts-Modus (Linux/HP), Protokoll ohne Shader-Fehlerflut.
  * 3.55.0: HP rechnet rund um die Uhr (Erkennung messen, KI-Trainingsbilder, Langzeittest); Spielen am HP oder Zuschauen in
    MoveEye Live hält das Rechnen sofort an, nach 15 Min. ohne Zuschauer geht es dort weiter; «HP rechnet» im Reiter Simulator
    zum Zuschauen; Bildschirm schläft nach 10 Min.; HP-Update nur in Pausen.
  * 3.54.0: Sim-Ansicht: im Simulator-Betrieb zeigt die Live-Seite auf Handy und Tablet ein grosses Simulator-Bild mit grossen
    Knöpfen (Kopf, Folgen, IR, Licht, Sirene, Aufnahme), «⋯ Mehr» und «▦ Klassisch»; «🎮 Spielen» startet ein Spiel mit einem
    Tipp, gespielt wird mit Knöpfen im Browser; das Simulator-Bild wird nicht mehr abgeschnitten (auch der Spiel-Assistent).
  * 3.53.0: Simulator-PC (HP): während der Erkennungstests zeigt der Kiosk ein Testbild-Dashboard (Live-Bild mit MoveEyes
    Rahmen, Soll/Ist, Fall N/M, Bilanz, 2 Min. Zusammenfassung am Schluss); neues automatisches, signiertes Update (nachts, nie
    während eines Tests).
  * 3.52.0: Geschichten: «× Beenden» und Esc auf jeder Karte, alle Fenster im Handy-Stream, Geschichten vom Handy starten (Mehr
    › Spielen), Touch-Stick «gehen»; Erkennungstests auf dem Simulator-PC (HP) als eigener GitHub-Runner.
  * 3.51.0: Gehäuse v5.3 ist Standard: Messing-Gewindeeinsätze M3, Halter für Wand/Baum mit Gurt, Akkuklappe im Boden (Zellen
    tauschen ohne Ausbau), Luftkanal für den Pi-Lüfter, Zugentlastung; neue Platte C; v5.2/v5.1 wählbar.
  * 3.50.0: Werkstatt «Bauen» als eigenständige Datei MoveEye_Werkstatt.html: läuft offline im Browser ohne Pi (alle Reiter, 3D,
    Einzelteile, Druckplatten, Pakete, 5 Sprachen); bei jedem Release unter GitHub-Releases
    (latest/download/MoveEye_Werkstatt.html) und im Bausatz.
  * 3.49.0: Erkennung: deutlich mehr Personen erkannt (Test 3: 42 % → 69 %, Kinder 92 %); Auto-Tune gedeckelt, Wind-Regel nur
    letzte 2 Min., aufrechte KI-Person sofort «Person?» und nie «Tier», Autos/Scheinwerfer nachts keine Person, Kopf schwenkt
    beim Verfolgen mit.
  * 3.48.1: Werkstatt im Simulator wie in MoveEye (Karte unter dem Bild, Symbole, Farben), Knopftexte zweizeilig statt
    abgeschnitten; echte 3D-Modelle für Füsse und Stopfen, echte Lage auf den Druckplatten.
  * 3.48.0: Werkstatt: Teil antippen → «Nur dieses Teil zeigen» mit Grösse, Druck-/Zukauf-Infos, 3MF-Download, «Liegend wie
    gedruckt», «Wo es hingehört» (Sprung zum Montageschritt); neue Ansicht «Druckplatten» A/B mit Download je Platte und allen
    Platten als ZIP; MoveEye und Simulator.
  * 3.47.1: Druckdateien herunterladen klappt auch auf dem Pi ohne Projektordner (Pi holt die Datei selbst, sauberer Dateiname);
    «Alle als ZIP» nur für die gewählte Variante, mit Kurzanleitung.
  * 3.47.0: Gehäuse-Abgleich v5.2: Montage-Texte v5.2, Szene immer v5.2 mit Stopfen 12/19, Grau #9a9ea3 und Kopf orange, «Stand
    MoveEye X.Y.Z» im Bausatz, Akku UPS HAT (E) mit 4 × 21700 in Texten und Simulator, Bausatz-Link auf /info/; Trailer nur noch
    im Entwickler-Bereich; Entwickler heisst «Elektro», keine privaten Angaben mehr in Programm und Druckdateien.
  * 3.46.0: Gehäuse v5.2 ist jetzt überall Standard (v5.1 bleibt wählbar); Selbstbau-Paket MoveEye_Bausatz.zip (Anleitung als
    PDF in 5 Sprachen, Druckdateien, Bestelllisten, signierte Software) als GitHub-Release; USB-Installer für den Simulator-PC
    (Ubuntu 24.04, Kiosk).
  * 3.45.0: Varianten: ehrliche Selbstdiagnose ohne Servo-Treiber (PCA9685) und ohne Wärmebild, Relais ab Werk aus, eine
    Mover-Fahrt löst keinen «Gerät bewegt»-Alarm mehr aus; Bau-Infos: Stopfen 18–24, Kanal 4 auf das IR-Modul, Ladequelle, 3
    Pakete (Basis/Komplett/Autark); Hinweis «fixfertig kaufen» in Bauen, Simulator-Werkstatt und Pi-Fenster; /info/ als
    Produktseite.
  * 3.44.2: Versionshinweis: eine kleine Zeile unten rechts mit Knopf und ✕ statt eines bildschirmhohen Balkens.
  * 3.44.1: Simulator-Fenster und Kamerabild passen in die Bildschirmhöhe (zentriert, unverzerrt); Klicks treffen trotz Rändern
    genau.
  * 3.44.0: Simulator: Tastatur statt Scrollrad: + / − zoomt überall, Bild↑/↓ blättert Listen, Pfeile drehen die Ansicht,
    F1 zeigt die Tasten-Hilfe, Scrollbalken sind sichtbar und ziehbar, Shift+Bild↑/↓ bewegt den Mast. Linux-Kiosk:
    ./kiosk_ein.sh macht den PC zur reinen Simulator-Maschine (Vollbild, sendet an MoveEye, Neustart nach Absturz, SSH);
    Ctrl+Alt+D = normales Mint, ./kiosk_aus.sh stellt alles zurück.
  * 3.43.1: MoveEye bietet unter /sim jetzt auch den Simulator für Linux zum Herunterladen an.
  * 3.43.0: Gehäuse v5.2b: SD-Schlitz für eine Verlängerung und USB-C-Öffnung (je mit Stopfen), Kopf 06 mit Status-LED, Rippen
    und Trennsteg ≥ 1,5 mm, Sicherung 5 A, 13 Entwicklungs-Sockel (12 V an der GX16), Lochraster im Zwischenboden, Platz für
    Lampentreiber und Sicherung, Reserve-Öffnung mit Stopfen; microSD-Verlängerung in der Teileliste.
  * 3.42.0: Linux-Version mit eigenem Update-Paket, ./installieren.sh legt Menü- und Desktop-Eintrag an (ohne sudo).
    Sparmodus: bei ≤ 4 GB Arbeitsspeicher oder älterer Intel-Grafik wählt «Automatisch» Lite; eigene Wahl hat Vorrang.
    Lade-LED an GPIO 6: an beim Laden, langsam blinkend = voll, schnell = Akku fast leer (Schalter «Lade-LED»).
    Gehäuse v5.2: Unterteil mit Fenster für die Weitwinkel-Kamera, IR-Modul 120° mit Trennsteg und Kabelkamm;
    Druckkorrekturen an Drehteller, Gabel, Arm 2 und Lampenhalter; Kamerakopf im Simulator orange.
  * 3.41.1: Fix: Solar-Strommesser (INA219) ab Werk auf 0x44 statt 0x41 (kollidierte mit dem Servo-Treiber), Shunt 0,01 Ω
    passend zum Gravity-Modul; Bau-Infos ergänzt (Step-Down ab Akku, 3. MOSFET, Schrauben, Lade-LED an GPIO 6).
  * 3.41.0: Im Fenster «Neu in …» führt bei jeder Neuerung ein kleiner Link direkt zur Funktion (MoveEye und Simulator);
    Schalter «Links zu Neuerungen» im Entwickler-Bereich.
  * 3.40.0: Bauen: MoveEye komplett selbst bauen – ein Menüeintrag in MoveEye und Simulator, 10 Reiter, 3D im Browser auch ohne
    Simulator, Varianten, Einkaufsliste, alle Druckteile als 3MF, Verkabelungsplan, «Mein Bau».
  * 3.39.2: Datenschutz: Push- und E-Mail-Meldungen zeigen statt des WLAN-Namens nur noch «bekanntes WLAN».
  * 3.39.1: Simulator intern aufgeräumt, schnellerer Start.
  * 3.39.0: MoveEye und Simulator zeigen dasselbe: Ansicht, Sprache, Stimme, Rundgang und Blinki gleichen sich von selbst ab;
    eine Einfach/Experte-Wahl für alles. Im Simulator neu: Zustand Aus/Wachsam/Voll in LED-Farben, Push-Vorschau, Versions-Paar,
    Bedienermodus mit MoveEye-PIN; Diagnose gegenseitig.
  * 3.38.0: Simulator: System → Sicherung – ZIP auf dem PC, in einen Ordner/USB oder in die MoveEye-Sicherung; Wiederherstellen
    im Simulator oder aus MoveEye (nur Besitzer), vorher wird automatisch der aktuelle Stand gesichert.
  * 3.37.0: Foto-Texturen aus Besitzers Fotos im Bergtal: Wiese, Alpweide, Alpenrosen, Geröll, Fels, Strasse (abschaltbar; Lite
    unverändert).
  * 3.36.0: Simulator: menschlichere Figuren – ab Grafik mittel MakeHuman-Körper aus dem nachladbaren Menschen-Paket (~5 MB),
    einfach (Pi) mit feinerem Körper und Gesicht; Kleidung, Rucksack, Stöcke und Lampen passend zur Szene.
  * 3.35.0: Bergtal: ein neues Geheimnis.
  * 3.34.0: Neue Seite «Gehäuse & Bau» (Mehr): Gehäuse v5.1 Schritt für Schritt, Materialliste, Druckdateien, Kapitel in der
    Anleitung (5 Sprachen); im Simulator die Werkstatt zum Drehen und Zerlegen, das echte Gehäuse am Gerät.
  * 3.33.0: Hilfe zu jedem Fehler: Fehler-Katalog (27 Fehler, 5 Sprachen), Seite /hilfe/fehler, Knopf «Jetzt beheben» (nur
    Besitzer) und QR-Code in Selbstdiagnose, Fenster, SmallTV, TV und Push; im Simulator ebenso.
  * 3.32.0: Ruhiges Bild statt Schwarz, wenn der Simulator startet, sich aktualisiert, einen Ort lädt oder nicht erreichbar ist
    (mit Blinki, nach 3 Min. ein Hinweis); echte Kamera: klarere Fehlermeldung.
  * 3.31.0: Ein gemeinsamer Kopf auf jeder Seite (Web, Pi-Fenster, Simulator): ? 🔔 ↻ DE ☰ ⛶ ▲ 🛠 immer gleich;
    Ein-/Ausblenden-Listen als Chips mit Symbolen und Gruppen.
  * 3.30.0: Schneller zum Entwickler-Bereich: das MoveEye-Logo etwa 1 s gedrückt halten (Web, Pi-Fenster, Simulator); im
    Simulator zusätzlich ein Werkzeug-Knopf 🛠 oben rechts.
  * 3.29.0: Simulator: Fenster docken automatisch in Leisten links/rechts an (ohne Überlappung, passt sich der Bildschirmgrösse
    an, «Neu anordnen»); Karte, Kompass, SmallTV und CPU als Reiter in einem Fenster; Entwickler immer vorne, klein/mittel/gross
    und einklappbar.
  * 3.28.1: Prüfungen laufen automatisch auf GitHub (MoveEye, Simulator-Tests, Export), schneller und ohne den eigenen Rechner
    zu belasten.
  * 3.28.0: Ton in den Spielen: Glockenspiel, Fanfare, Streicher, Spannung mit Puls und Trommelwirbel, Pauke, Tusch, leise
    Begleitmusik (abschaltbar, eigene Regler), echte Umgebungsgeräusche, sanfte Klicks – nur in Spielen und Geschichten.
  * 3.27.0: Weniger Schalter: Updates mit einer Auswahl, neu «Bewegung reduzieren» und «Stimme» (an · aus · nur Untertitel) in
    MoveEye und Simulator, Rundgang/Blinki an einem Ort, Symbole farbig, «Beim Start: Nur Gruppen» entfällt (langer Druck
    bleibt), alter Python-Basis-Simulator entfernt.
  * 3.26.0: Simulator 3.26.0: Maggie sieht realistischer aus – ab Grafik «mittel» ein Modell mit Skelett und Fell, in «einfach»
    weiche Formen mit ihrem Muster.
  * 3.25.0: Mittlerer Klapp-Knopf «Meine Ansicht»: merkt sich dein Auf- und Zuklappen pro Seite, auf allen deinen
    MoveEye-Geräten gleich; «Nur Gruppen» weiter mit langem Druck; ↻ springt zuerst auf Live und lädt dann neu.
  * 3.24.0: Sicherheit: Test-Postfach, eigene Sim-Einstellungen und Anmelden nur über https immer an (Schalter entfernt);
    unsignierte Versionen nur noch im Entwickler-Bereich (24 h).
  * 3.23.1: Trailer: echte Musik und Geräusche (Streicher, Pauken, Donner, Regen, Schritte; freie CC0-Aufnahmen), Lautstärken
    ausgeglichen; am iPad gleich wie am PC.
  * 3.23.0: Gemeinsame Menü-Datei für MoveEye und Simulator (Gruppen, Namen, Reihenfolge); der Selbsttest prüft beide Seiten.
    Behoben: auf der Simulator-Seite fehlten Karten nach der ersten.
  * 3.22.0: Reiter- und Statuszeile einzeln einklappbar (pro Gerät gemerkt, roter Punkt bei Warnungen); auf jeder Seite dieselbe
    Bedienleiste (Einfach/Experte, Symbole farbig/schlicht, Nur Gruppen, Alle zuklappen · Nur Gruppen · Alle aufklappen) – Web,
    Pi-Fenster und Simulator; Live: Gehtest ganz unten.
  * 3.21.0: Simulator 3.21.0: Bergtal mit Tuffwasserfall im Schattwald, Kalkgipfel Chalchstock mit Antenne und
    Aussichtsplattform, Drahtseil-Schlussstück, gelbe Wegweiser mit Wegzeiten aus dem Wegnetz.
  * 3.20.0: Simulator 3.20.0: Figuren leben mehr (Atmen, Blick zu Geräuschen und Tieren, Blinzeln, Sprechen, Zittern, High-Five,
    Klettern, Aufheben; Tiere äsen und kauen; Maggie gräbt und schüttelt sich), Spuren im Schnee, Schalter «Ansicht wippt beim
    Gehen».
  * 3.19.3: Trailer/Vorführung: Stopp am iPad lässt den Simulator nicht mehr schwarz (Kamera und Knöpfe kommen zurück, Knopf «×
    Zurück», Esc); am iPad Ton mit einem Tippen (Erzähler, Musik, Geräusche).
  * 3.19.2: Vorführung und Trailer wählen automatisch die beste Stimme und sprechen ruhiger; Knopf «🗣 Stimme» mit Liste,
    Hörprobe und Geschwindigkeit (pro Gerät gespeichert), Hinweis zu Premium-Stimmen.
  * 3.19.1: Vorführung und Trailer im Browser sprechen die Texte selbst vor (🔊 Ton an/aus in der Leiste, Sprache von MoveEye);
    das iPad bleibt während der Vorführung wach; Karte «🛠 Entwickler» im Reiter «Sim» offen.
  * 3.19.0: Simulator 3.19.0: Trailer (ca. 3 Min.) zu «Die Karte des Grossvaters» und «Maggie und der Bergkristall»; Karte «🛠
    Entwickler» oben im Reiter «Sim» mit Trailer Grossvater, Trailer Maggie und Vorführung (live im Browser).
  * 3.18.0: Simulator 3.18.0: Figuren und Tiere mit echten Gelenken (Knie, Ellbogen, Schultern, Hüfte, Sprunggelenk) und
    natürlicherem Gang, Füsse bleiben am Boden.
  * 3.17.0: Simulator-Ports: MoveEye findet auch die Ausweich-Ports 8775/8785/8795 (Portliste geprüft). Simulator 3.17.0:
    Notfall-Start.bat, Fehlerbericht sammeln.bat, Fotos mit weniger Grafikspeicher, zweiter Simulator auf Port 8768.
  * 3.16.0: Simulator 3.16.0: Bergtal wie auf Besitzers Fotos – Kalkfels mit Grasbändern, gelbgrüne Weiden, dunkle Fichten,
    smaragdgrüner Bergsee mit Spiegelung, Dunst; in Hoch Karstweide, Felszähne, Legföhren, Alpenrosen, Quellwolken, Abendhimmel.
  * 3.15.2: Vollbild: in der Simulation auch ◎, ⇆, 🚜 und der Mover-Stick ausgeblendet; beim echten Live-Bild bleiben sie.
  * 3.15.1: Live → Bedienung: in der Simulation sind Tempo, ⇆, 🚜, Mitte, Kalibrieren und Wegpunkte ausgeblendet (auch im
    Pi-Fenster), beim echten Live-Bild sichtbar; das Simulations-Band erscheint sofort.
  * 3.15.0: Simulator 3.15.0: Maggie sieht aus wie das echte Vorbild (weiss mit brauner Rückenplatte, brauner Kopf mit Blesse,
    Kippohren, wedelnder Schwanz, hohe Beine), bei jedem Start gleich.
  * 3.14.0: Simulator 3.14.0: Karte des Grossvaters – Geheimnisse (Steinmännchen mit Geheimwort, doppelter Boden, Licht auf der
    Nachtaufnahme), Nacht mit Geräuschen und je ein Action-Teil pro Kapitel.
  * 3.13.0: Simulator 3.13.0: zu zweit zehn Team-Bausteine in der Karte des Grossvaters und bei Maggie (geteiltes Wissen,
    Räuberleiter, Rucksack teilen, Rücken an Rücken, Wer findet mehr, Fotowettbewerb, Lagerfeuer-Tagebuch, High-Five, Rollen,
    Gummiband).
  * 3.12.0: Blinki überall ohne den orangen Sichtfächer; bei einem Stimmungswechsel zeigt er das Zeichen kurz in einer kleinen
    Sprechblase; Logo und Fensterkopf unverändert.
  * 3.11.1: Karte (Standort, Aufnahmen) zeigt wieder die OpenStreetMap-Kacheln statt «Access blocked»: die Kachel-Bilder senden
    den Ursprung als Referer (referrerPolicy origin), die Seiten bleiben no-referrer.
  * 3.11.0: Simulator 3.11.0: «Maggie und der Bergkristall» zu zweit – 1 oder 2 Spieler, Rolle wählbar, Bildschirm geteilt oder
    gemeinsam, je Region ein Teamrätsel, Partner kann retten.
  * 3.10.1: Simulator 3.10.1: Vorführung mit Schalter «Spiel-Knöpfe zeigen» – die Knöpfe bleiben sichtbar und leuchten auf, wenn
    der Autopilot sie drückt.
  * 3.10.0: Vorführung im Browser: «Maggie und der Bergkristall» als Film zuschauen (Simulator → Entwickler → Vorführung), Pause
    und Kapitel. Simulator 3.10.0: Vorführmodus – Maggie spielt sich selbst, ganz oder als Kurzfassung, mit Kamerawechsel,
    Untertiteln und Erzählerstimme.
  * 3.9.2: Simulator 3.9.2: Start-Absturz behoben (Foto-Inhalte wurden zu früh angewendet); nach einem Absturz beim Laden der
    Fotos startet der Simulator ohne Fotos; neue Startoption --no-inhalte.
  * 3.9.1: Diebstahl-Alarm: Kartenlink wieder vollständig in jeder Handy-Meldung (auch SMS), Sabotage-Meldungen mit letzter
    GPS-Position; überall «Mover» (auch im Simulator: «Verstecken mit dem Mover»).
  * 3.9.0: Simulator 3.9.0: Hospiz mit Knopf «Ohne Passwort starten» (nicht im Kinder-Modus); der Umweg über «Weiterspielen» per
    Steuerbefehl ist geschlossen – überall Passwort oder Knopf am Simulator.
  * 3.8.0: MoveEye-Datei halb so gross: Webseiten, Bilder und alte Versionsgeschichte in einer Zusatzdatei (moveeye_daten), die
    beim Update mitkommt oder nachgeladen wird; ohne Zusatzdatei läuft der Schutz weiter; 3.0.2 bleibt als Brücke für sehr alte
    Geräte.
  * 3.7.1: Simulator 3.7.1: Maggie – der Pfeil zeigt jetzt auf die Stationen, jede Jahreszeit etwa 25–28 Min. mit 3 Rastplätzen
    und 4 Rätseln, Rastplatz-Anzeige und Tipps korrigiert.
  * 3.7.0: Simulator-Seite angepasst an die aufgeräumten Simulator-Menüs. Simulator 3.7.0: «Einfach» 61 statt 101 Einträge,
    Besuch in Menschen und Tiere, doppelte Regler zusammengelegt, Prüfstand und Rückmeldung an einem Ort, einheitliche Namen und
    Symbole.
  * 3.6.2: Fehlerkorrekturen: Spieltest-Push höchstens 1 pro Minute und nur von MoveEye einschaltbar; Schwachlicht nach einer
    Taschenlampe in höchstens 10 s wieder an; ohne KI wird ein warmer, flacher Körper «Person?»; Hospiz nur für den Besitzer;
    echte Pi-Warnungen auch im Simulator-Betrieb; Fragen der Produktseite ganz aufs Handy; «Schutz ein» nicht doppelt;
    Übersetzungen.
  * 3.6.1: Simulator sicherer: gefährliche Steuerbefehle nur von diesem PC oder vom verbundenen MoveEye; Hospiz-Rätsel und
    Maggie-Bild pro Spielstand; Kapitel-Sprung-Test ohne echten Spielstand; Werksrücksetzung mit sicherem Neustart, 3 Kopien,
    Parcours-Lernbilder bleiben.
  * 3.6.0: Weniger Fehlalarme: Dinge, die wie eine Person aussehen (z. B. eine Fichte), lösen die Frage «ignorieren?» aus, der
    Kopf folgt ignorierten Dingen nicht; warme Motoren sind keine «Person (Wärmebild)»; ein von der KI erkanntes Tier bleibt ein
    Tier.
  * 3.5.0: Kriechende nachts: Voralarm «⚠ Etwas Grosses am Boden», nach 6 s «Person? (kriecht)» mit Alarm; Fuchs und Igel lösen
    nichts aus; KI-Lupe schaut auch kleine, weite Bewegungen an (nicht bei starkem Wind).
  * 3.4.0: Nebel-Modus: Nebel erkennen, Kontrast anheben, mehr Wärmebild, Hinweis «🌫 Nebel – Sicht eingeschränkt», kein falsches
    «Kamera verdreht» im Nebel; in Dämmerung und Wind 2–3 Treffer in Folge vor einer Personen-Meldung.
  * 3.3.0: MoveEye Sim 3.3.0: Roter Faden – Die Karte des Grossvaters und Maggie kennen sich, neues Abzeichen «Beide Geschichten
    geschafft».
  * 3.2.0: MoveEye Sim 3.2.0: Statisten im Hintergrund (Ziele, Tätigkeiten, Gruppen, grüssen, weichen aus, abends heim; Menge
    wenig / normal / belebt).
  * 3.1.0: Handy-Mitteilungen kurz und klar: Titel mit Symbol, eine Zeile Text, Bild wo sinnvoll, nie roher Code; «🛡 Schutz ein»
    mit Bild; im Simulator nur Alarme (Info per Schalter); E-Mail mit ganzem Text; Gerätename nur bei mehreren MoveEye;
    ntfy-Adresse in der Webhook-Karte behoben.
  * 3.0.2: Simulator: «Nur Gruppen» wie in MoveEye (Gruppen offen, Themen zu); Anna ist die Betreuerin der Hütte; Sepp spricht
    passend zur Jahreszeit.
  * 3.0.1: Geschichten-Texte überarbeitet: stimmiger, lebendiger, Tippfehler korrigiert (Maggie, Die Karte des Grossvaters,
    Entdecken), Übersetzungen vereinheitlicht.
  * 3.0.0: Neue gemeinsame Versionsnummer: MoveEye und MoveEye Sim haben ab jetzt immer dieselbe Nummer (3.0.0). Neue Funktion =
    zweite Zahl, Fehlerkorrektur = dritte Zahl.
  * 2.98.116: Reiter «Spielen» neu aufgebaut wie im Simulator (Stufe, Spielstand, Weiterspielen, Geschichten-Regal, Entdecken).
    Simulator 3D-4.85: neues Fenster «Spielen» mit Geschichten als grosse Karten (Die Karte des Grossvaters, Maggie, Hospiz,
    Teil 2), gleicher Start für alle Geschichten.
  * 2.98.115: Einstellungen öffnen beim Start in «Nur Gruppen»; neuer Schalter «Beim Start: Nur Gruppen» (ab Werk ein, aus =
    eigene Menüs zurück); Pi-Fenster: die drei Aufklapp-Knöpfe wie im Web. Simulator 3D-4.84: dasselbe im Simulator.
  * 2.98.114: Simulator 3D-4.83: «Auf Werkseinstellungen zurücksetzen» unter Mehr (nur Besitzer) wie bei MoveEye – erst eine
    Kopie, dann zurücksetzen und neu starten; Horror-Passwort, Sprache, Inhalte und Entwicklerdaten bleiben.
  * 2.98.113: Simulator 3D-4.82: Bergtal-Abenteuer – Tagebuch wird vorgelesen, Kamerafahrt, Jahreszeit wählbar, 3 Spielstände
    mit Weiterspielen, Blinki-Tipps, gemeinsames Level, Kinder-Modus, Ausblick auf Teil 2.
  * 2.98.112: Simulator 3D-4.81: Figuren ziehen sich nach Jahreszeit an (Winter, Nacht, Berg, Regen lang mit Jacke; Sommer
    gemischt), Paket-Figuren ohne durchscheinende Beine, im Wärmebild ist Haut wärmer als Kleidung.
  * 2.98.111: Simulator 3D-4.80: nur noch ein «Entwickler» – Reiter «Schalter» im Fenster Mehr → Entwickler (Prüfstand,
    Störungen, Diagnose-Paket), die Bedienfeld-Karte öffnet dieses Fenster, Spieltest-Schalter nur einmal.
  * 2.98.110: Simulator 3D-4.79: neue Geschichte «Maggie und der Bergkristall» unter Spielen – vier Jahreszeiten-Täler, Rätsel,
    böse und hilfreiche Tiere, etwa 2 Stunden, für Kinder ab ca. 10.
  * 2.98.109: Simulator 3D-4.78: Entwickler-Fenster – Sprung und Kontaktbogen suchen eine freie Sicht (nicht im Hang, Wasser
    oder hinter Bäumen), Aussichtspunkte in ihrer Richtung.
  * 2.98.108: Spieltest-Meldungen: Push aufs Handy für den Spieltest-Assistenten des Simulators (Schalter in Entwickler,
    Standard aus). Simulator 3D-4.77: Spieltest-Assistent beobachtet alle Spielmodi, fragt mit Smileys, macht Vorschläge, ZIP
    für Claude.
  * 2.98.107: Simulator 3D-4.76: Bergtal – Innenräume ohne Gras und Bäume, Sennerei mit Dach, keine Geländelöcher, Steinbrücke,
    runde Tarnwiese, Arvenhain, Herbstblumen, Gletscherspalten und Felsen auf dem Boden.
  * 2.98.106: Simulator 3D-4.75: Bergtal-Abenteuer – Bestenliste mit den Tieren und Wildkamera-Fotos von MoveEye, Tauschen nach
    Wunschlisten, ein Feldstecher, je ein Fundort für Seil und Ersatzteil, Hilfe = Schwierigkeit.
  * 2.98.105: Simulator 3D-4.74: Bergtal – Passstrasse sauber auf dem Gelände (runde Kehren), Bergdorf auf Strassenhöhe, ebene
    Parkplätze; Pfadilager ohne Tanne vor MoveEye beim Standort Zelte.
  * 2.98.104: Nacht-Testlauf: Ursachen der Bergtal-Nacht übersetzt (seltene Tiere, Licht am Berg, Gämse, Kuh, Hase, Hermelin,
    Reh, Steinschlag, Gewitter). Simulator 3D-4.73: Bergtal-Abenteuer mit MoveEye – Lager bewachen oder Wildkamera, Fuchs am
    Proviant, Hinweis-Aufnahme, Sammlung von 7 seltenen Tieren.
  * 2.98.103: Simulator 3D-4.72: Ferienpark mit Leben nach Uhrzeit (Grillabend, WC-Gänge, Jogger, Bäcker) und 3 Aufgaben mit
    MoveEye (Kind finden, Velo-Dieb, Zeltwache).
  * 2.98.102: Simulator 3D-4.71: Schlafzimmer mit Hamster, Wellensittich und Hauswinkelspinne, die sich nachts vor die Linse
    abseilt (Fehlalarm-Tests).
  * 2.98.101: Simulator 3D-4.70: Bergtal-Abenteuer – Leute im Tal, Gespräche mit Antwortwahl und Gedächtnis, Nebenaufgaben.
  * 2.98.100: Simulator 3D-4.69: Bergtal-Abenteuer – neue Rätsel (Peilung, Polarstern), 10 Tagebuchseiten, Gegenstände des
    Grossvaters, Wege freischalten, 6 Abzeichen, Hilfe-Stufen.
  * 2.98.99: Simulator 3D-4.68: Horror «Das Hospiz» mit einem Rätsel pro Kapitel (Schlüssel, Zahlenschloss, Uhrzeit), Lösung nur
    auf MoveEye-Aufnahmen, Hinweis-Knopf.
  * 2.98.98: Simulator 3D-4.67: Entwickler-Fenster mit Notizen an Claude (Bild, ZIP-Export), Kontaktbogen aller Orte einer Welt,
    Kapitel-Sprung im Test-Spielstand.
  * 2.98.97: Simulator 3D-4.66: Bergtal-Abenteuer zu zweit (gemeinsam, Rollen, Wettrennen), geteilter Bildschirm, Hilfe übers
    Handy, Familien-Bestenliste.
  * 2.98.96: Simulator 3D-4.65: Entwickler-Fenster mit Schnellreglern (Uhrzeit, Wetter, Jahreszeit, Grafik) und Ebenen
    (Sichtfeld, Wege, Startpunkte, Auslöser, Lampen).
  * 2.98.95: Wärmebild: Reh oder Fuchs seitlich gilt nicht mehr als Person (aufrechte Formen bleiben Person); kriechende
    Personen als «Person?» (flache Box + schwache KI + Spur/Wärme); Feld «Höhe der Kamera» in Platz einrichten. Simulator
    3D-4.64: «Stange» heisst «Höhe der Kamera».
  * 2.98.94: Simulator 3D-4.63: Bergtal-Abenteuer – Rucksack mit gefundener Ausrüstung, mildes Essen und Trinken, Quellen und
    Kochen, Tauschen ohne Geld.
  * 2.98.93: Simulator 3D-4.62: neues Fenster Mehr → Entwickler (nur Besitzer) – Übersichtskarte aller Welten und Orte, Klick =
    hinspringen, Flugkamera.
  * 2.98.92: Simulator 3D-4.61: Figuren aus dem Figuren-Paket – Kriechen und Liegen sehen jetzt richtig aus (Kopf und Füsse am
    Boden).
  * 2.98.91: Simulator 3D-4.60: alle Simulator-Texte jetzt auch auf Englisch, Französisch, Italienisch, Rätoromanisch
    (Rätoromanisch noch prüfen lassen).
  * 2.98.90: Schwachlicht-Modus mit Hysterese: Helligkeit über 10 s geglättet, Aus erst über Schwelle + Abstand, Wartezeit 30 s
    (neuer Regler «Schwachlicht: warten vor dem Umschalten (s)»); schaltet in der Dämmerung nur einmal um. Simulator 3D-4.59: im
    ZIP nur noch MoveEyeSim3D.exe.
  * 2.98.89: Simulator 3D-4.58: Foto-Modus – ein echtes Foto vom eigenen Platz als Hintergrund der Kopfkamera, Figuren werden
    eingepasst und gehen hinter angemalten Dingen durch.
  * 2.98.88: Simulator 3D-4.57: echte Oberflächen und Foto-Himmel (CC0) im Camping-Platz – Paket wird nachgeladen, nicht in
    Lite.
  * 2.98.87: Simulator 3D-4.56: echtere Menschen aus einem nachladbaren Figuren-Paket (Quaternius, CC0) und Wind in Gras,
    Büschen, Bäumen und Zelten; bekannt: kriechende Paket-Figuren werden schlechter erkannt.
  * 2.98.86: Simulator 3D-4.55: neue Grafikstufe «Hoch» (Vulkan, weiche Schatten, Spiegelungen) und eine einzige Wahl
    «Grafik-Modus»: Automatisch / Lite / Normal / Hoch.
  * 2.98.85: Simulator 3D-4.54: Spielbereich «Spielen» – Abenteuer als Kapitel, Entdeckungen, Abzeichen, Stufe, Blinki; in
    MoveEye unter Mehr → Spielen (/play).
  * 2.98.84: Simulator 3D-4.53: Servos wie die echten MG90S – schnelles Schwenken mit Nachschwingen, Servostrom, Störungen
    «schwaches Signal» und «blockiert».
  * 2.98.83: Simulator 3D-4.52: Bewegungsmelder wie der AS312, Mikrofon mit Umgebungsgeräuschen; «Mithören» geht auch im
    Simulator (Teil 558p).
  * 2.98.82: Simulator 3D-4.51: Wetter näher an der Physik – Regenstärke, Sichtweite, Bodennebel, Schneedecke, Tropfen und
    Beschlag auf der Linse, Blitze; Testlauf «Wetter physikalisch».
  * 2.98.81: Simulator 3D-4.50: Kopfkamera wie die echte Camera Module 3 NoIR (Belichtung, Rauschen, NoIR-Farben, Unschärfe
    nachts); Infrarot-Reichweite 10 m.
  * 2.98.80: Simulator 3D-4.49: Gelände und Pflanzen im Camping-Platz – Hügel, Wege, Hecken, Baumarten, Gras und Blumen,
    Wolkenschatten; Hecken verdecken.
  * 2.98.79: Simulator 3D-4.48: Jahreszeiten wie echt – Laub, Blüten, fallende Blätter, Schnee, Bodennebel, Tageslänge, Belegung
    des Campingplatzes nach Saison; Feld «season» an MoveEye.
  * 2.98.78: Simulator 3D-4.47: Licht & Nacht wie echt – Dämmerung, Mond mit Phase, Sterne nach Lichtverschmutzung, Platzlampen,
    leuchtende Zelte; Feld «sky» an MoveEye.
  * 2.98.77: Simulator 3D-4.46: Fahrzeuge wie echt – Licht, Blinker, Türen, Parkieren, Blendung, Velos mit Licht; neuer Testlauf
    «Fahrzeuge in der Nacht».
  * 2.98.76: Simulator 3D-4.45: Tiere verhalten sich echter (Reh, Fuchs, Wildschwein, Igel, Hase, Katze), Krähen, Elstern,
    Möwen, Hund frei laufend; echte Grössen, Wärme aus der Wärmetabelle.
  * 2.98.75: Simulator 3D-4.44: Wärmebild wie der echte Thermal-90 (Rauschen, Drift, Unschärfe) und Wärmetabelle für Menschen,
    Tiere, Motoren, Feuer, Sonne.
  * 2.98.74: Simulator 3D-4.43: 7 Einbruch-Abläufe mit Bericht (wann gewarnt, was verpasst), auch als Vorfall im Nacht-Testlauf.
  * 2.98.73: Simulator 3D-4.42: Menschen verhalten sich echter – Gangarten, Familien, Gruppen, Draussen sitzen, WC-Gang mit
    Taschenlampe, Tagesablauf.
  * 2.98.72: Simulator 3D-4.41: neue Orte – Pfadilager und Bergdorf im Bergtal, Bauernhof mit Hofladen im Ferienpark,
    Festival-Gelände als eigene Welt; mehrere MoveEye-Standorte pro Ort.
  * 2.98.71: Simulator 3D-4.40: Horror-Modus «Das Hospiz» im Bergtal (mit Passwort, im Kinder-Modus gesperrt) – Einstieg über
    die Stimmung «Horror» im Bergtal-Abenteuer; «Aufnahmen» erscheinen im Verlauf.
  * 2.98.70: Simulator 3D-4.39: Bergtal-Abenteuer «Die Karte des Bergführers» – Rucksack packen, Schatzkarte, Nachtlager und
    Nacht mit MoveEye, am Morgen Sterne; Start im Spiel-Assistenten.
  * 2.98.69: Simulator 3D-4.38: Orte zum Erkunden im Bergtal – begehbare Alphütte, Biwak, Kapelle, Hospiz (geschlossen), Bunker,
    Sennerei, Baracke, Seilbahn-Stationen, Wasserstellen, Grat, Säumerweg.
  * 2.98.68: Simulator 3D-4.37: weitere Erlebnisse im Bergtal (18–34: Schneehase, Hermelin, Salamander, Kuhglocken im Nebel,
    Gleitschirm, Postauto, Nordlicht …) im Entdeckungsbuch.
  * 2.98.67: Simulator 3D-4.36: Aussichtspunkte im Bergtal (Fernrohr, Panoramafoto, Bergstimmungen, Karte aufdecken, Wetter von
    weitem); alle Bergtal-Regler im eigenen Teil «Bergtal» der Karte Szene, nur im Bergtal sichtbar.
  * 2.98.66: Simulator 3D-4.35: Erlebnisse im Bergtal – 17 kleine Szenen mit Tieren und Menschen im Entdeckungsbuch
    (Murmeltiere, Schafstau, Fondue mit Fuchs, Alphorn …).
  * 2.98.65: Simulator 3D-4.34: neue Welt «Bergtal» (2 × 2 km) und Szenen zusammengefasst – Welten Bergtal, Ferienpark, Zuhause
    mit den alten Szenen als Orte; alte Kennungen gehen weiter, Trainingsnacht lädt Orte allein.
  * 2.98.64: Simulator 3D-4.33: Weitwinkel-Kamera wie im Gehäuse v5.2 – Montage «Im Gehäuse (v5.2)» (Standard) und «Nicht
    verbaut (Blindstopfen)», Fischauge wie das echte Objektiv, kleine IR-LED; Kachel 🔭 mit den neuen Knöpfen.
  * 2.98.63: Simulator 3D-4.32: Gameplay ausgefeilt – Probe-Runde mit Blinki, Wiederholung und Höhepunkte, Missionen,
    Nacht-Spiel, neue Werkzeuge, Turnier, Fairness, «MoveEye ins Schwitzen», KI-Turm (Rangliste auch in MoveEye), Abzeichen pro
    Szene.
  * 2.98.62: Simulator 3D-4.31: Nacht-Testlauf – ganze Nacht im Simulator mit Wahrheit, Abgleich in MoveEye, Bericht /nacht (nur
    der Besitzer startet); Trainings-Nacht 🏋 und Nacht-Generalprobe 🎭 mit eigenen Symbolen.
  * 2.98.61: Simulator 3D-4.30: Erlebniswelt im «Ferienpark am See» – 19 kleine Szenen mit Tieren und Menschen im
    Entdeckungsbuch, «Verstecken mit MoveEye» (nur im Ferienpark).
  * 2.98.60: Simulator 3D-4.29: Fenster «Neu in dieser Version» scrollt, OK immer sichtbar, Esc schliesst.
  * 2.98.59: Simulator 3D-4.28: neue Szene «Ferienpark am See» mit fünf MoveEye-Standorten (Zelt, Wohnmobil, Bungalow,
    Bootssteg, Rezeption); die Auswahl «Standort im Ferienpark am See» erscheint in der Simulator-Steuerung nur, wenn diese
    Szene gewählt ist. Szenen-Name in allen Sprachen.
  * 2.98.58: Simulator-Zentrale: neue Kachel «📖 Entdeckungen» (Spielen) – Stand des Entdeckungsbuchs im Simulator, Liste, «📷
    Foto für Entdeckungsbuch», «Im Simulator öffnen», «Blinki-Hinweis». Simulator 3D-4.27: Entdecken (Buch, Fund per Ansicht
    oder Foto der Kopfkamera, Tageszeit-/Wetter-Geheimnisse, Blinki-Hinweise, Demo im Camping-Platz).
  * 2.98.57: Simulator 3D-4.26: alle schwebenden Fenster (Kompass, Karte, Livebild, SmallTV, Gerät, Mover, Kopf, Kameras, CPU)
    in einem gemeinsamen Rahmen – verschieben, Grösse ändern, ✕ ausblenden, Schnappen, neuer Knopf «Fenster» in der Leiste unten
    (Liste, «Anordnung zurücksetzen»), Anordnung pro PC gespeichert.
  * 2.98.56: Sim-Kompakt: hat es neben dem Hauptbild Platz (PC, Tablet quer), steht das zweite Bild (Simulator bzw. Kamera)
    rechts daneben statt darüber – nichts wird mehr verdeckt; am Handy hochkant bleibt Bild im Bild. Das Simulator-Bild wächst
    nicht mehr mit dem Zoom «Grösse» aus seinem Platz.
  * 2.98.55: «MoveEye Sim · Basis» (alter Python-Simulator) nur noch mit dem neuen Schalter «Basis-Simulator anzeigen»
    (Simulator, Experte, Standard aus): ohne ihn kein Download, keine Knöpfe zum Installieren / Starten auf dem Pi (bestehende
    Installationen bleiben). Simulator 3D-4.25: Grafik-Stufe «Lite» für den Raspberry Pi 5 und «Leistung» in der Selbstdiagnose.
  * 2.98.54: Live-Seite am Handy: die Status-Chips stehen in einer Zeile zum seitlichen Wischen (Schutz-Zustand, Status-LED,
    alles ok / Probleme, Akku zuerst; Rand blendet aus, wenn weitere folgen) – die Sticks von Sim-Kompakt haben wieder ihre
    normale Grösse
  * 2.98.53: Sim-Kompakt «Bild im Bild»: Simulator-Bild gross, Kamera klein in der Ecke (antippen = tauschen, pro Gerät
    gemerkt); Simulator 3D-4.24: Simulator-Datei heisst neu MoveEyeSim3D.exe – alte Dateien löschen und neu herunterladen;
    Simulator startet mit frischen Einstellungen; Windows fragt evtl. nochmals (SmartScreen/Firewall) (ein Update aus dem
    Simulator erledigt den Wechsel von selbst); Logo-Person geht mit echtem Gang (Bein und Gegenarm zusammen, Web und
    Simulator); Falsche Meldung «Servo blockiert» in der Simulation behoben; Prüfung ab Werk aus (neue Einstellung «Blockierten
    Servo im Simulator melden»)
  * 2.98.52: Logo-Schriftzug: die Pupille im Auge schaut zur gehenden Person, das Auge blinzelt ab und zu (bei «Bewegung
    reduzieren» still); Simulator-Logo bewegt sich gleich (3D-4.23)
  * 2.98.51: Namen «MoveEye» statt «MW» / «MotionWatch»: Simulatoren heissen MoveEye Sim · 3D / Basis / Welt (Python);
    Push-Stichwort ab Werk «MoveEye» (MoveEye-ALARM, MoveEye-WAERME …; ein unverändertes «MW» wird einmal umgestellt –
    iPhone-Kurzbefehle auf "MoveEye-" anpassen); eigenes WLAN neu «MoveEye» (bestehende Geräte behalten «MotionWatch»);
    Downloads MoveEye_…; Simulator 3D-4.22: Lautsprecher in «Licht & Ton», Hinweis «Regeln der Tasten → in MoveEye»
  * 2.98.50: Status-LED & 2 Tasten am Gerät (GPIO 16 / 26; dürfen alles, einzeln abschaltbar, Push bei Ausschalten /
    Sirene-Stopp am Gerät), Simulator-Gerätefenster, «Alarm quittieren» im Alarmfenster, Sprachen-Grundlage im Simulator,
    Grundsprache Deutsch, Romanisch «Aura»; dazu Menü-Umbau, 57 neue Gegenstände im Simulator, 💬 aus der Kopfzeile,
    Entwickler-Schalter geteilt, Karte «Mehr» im Simulator, Angleichen MoveEye ↔ Simulator
  * 2.98.49: Push-Nachrichten als Kanal-Karten (Stufen, Ruhezeiten, ntfy Standard), Simulator als Lautsprecher, Servo-Störungen,
    Wärmebild ausrichten (warme Hand), Übungen über Simulator-Werte, In 3D nachspielen aus Zeitleiste und Aufnahmen,
    Schnittstellen-Test, SmallTV Live-Bild/Akku/Alarm-GIF, Simulator 3D-4.20
  * 2.98.48: Zusatz-Bildschirm GeekMagic SmallTV (Status, Alarmbild, Spielstand, nachts rot, mehrere Bildschirme, Einrichtung
    mit QR-Code, virtueller SmallTV im Simulator 3D-4.19)
  * 2.98.47: Weitwinkel-Kamera (Montage im Simulator, Übersicht lenkt den Kopf automatisch, IR breit Kanal 4), Werte aus dem
    Simulator (Akku, Uhr, Ort/Wetter, Pi-Wärme, Netz-Ausfall, 🧪), Verfolgungs-Parcours (Kachel 🎯: Regler, A/B,
    Auto-Tuning-Vorschlag), Online-Spiel über Tailscale Funnel (nur Spiel öffentlich, nur Admin mit Passwort, geht von selbst
    aus), neue Szenen, Simulator 3D-4.18
  * 2.98.46: Sim-Kompakt (Live-Seite mit Simulator: zwei Bilder, Kopf- und Rover-Stick, Kacheln), MoveEye als KI-Wächter, Stopp
    im Simulator ausgeblendet, Stange-Regler, Aufklapp-Knöpfe zeigen den Zustand blau (Reihenfolge zu · Gruppen · auf),
    Simulator 3D-4.17 mit Spiel-Balance
  * 2.98.45: KI-Hilfe für den Menschen am Auslöser (Knopf 🤖 im Bild, L2): KI-Rahmen, KI zielt, KI-Autopilot; solche Runden
    zählen nicht für die Rangliste (mit Simulator 3D-4.16).
  * 2.98.44: Mit Simulator 3D-4.15: neue Menschen-Figuren mit Skelett (echtere Bewegungen, Wärmebild, Avatar am Handy, Namen nur
    für Spieler).
  * 2.98.43: Benutzer mit Rollen Kind / Freund / Familie / Nur ansehen / Eigene Rechte, Handy per QR verknüpfen, Geräte pro
    Person, Zugangszeiten und Ablaufdatum, Push pro Person. Controller überall gleich belegt (mit Simulator 3D-4.14:
    Symbol-Dock, Menüs mit Controller, Vibration, mehrere Controller). «⏹ Stopp» nur mit Schwenkkopf und abschaltbar.
  * 2.98.42: Fehlalarm-Lernbilder aus dem Spiel: Der Ausschnitt kommt aus dem richtigen Bild, zweifelhafte (Person in der Nähe,
    zu gross, Kopf gedreht) gehen nach fa_learn/zweifel/ statt ins Training; Knopf «🔍 Lernbilder prüfen» sortiert vorhandene aus
    (mit Simulator 3D-4.13: im Spiel nur noch 1–4 statt ≥19 Fehlalarme pro Minute).
  * 2.98.41: 3D-Simulator auf dem Pi (HDMI) entfernt – Updates werden ~25 MB kleiner; «Kluge Runde» ist jetzt ein Unterschalter
    von «Patrouille» («klug: wichtige Richtungen länger anschauen»).
  * 2.98.40: Schnellere Seiten: MoveEye schickt Seiten, Skripte und Daten komprimiert (gzip, die Hauptseite 810 KB → 250 KB);
    die grossen Seiten werden fertig komprimiert vorgehalten.
  * 2.98.39: Aufräumen: ein Eintrag «Servos» (Positionen, Test, Diagnose); alter Kurzbefehl-Schlüssel wird App-Schlüssel (/k/
    geht weiter); Almanach folgt Hell/Dunkel/Rotlicht; Ausblenden überall pro Gerät; Zonen-Art «Nur melden» und Schalter «Bleibt
    am Platz»; Licht/Sirene zielen auf Person oder Zelt; kluge Runde nur mit Patrouille; während «Team gegen MoveEye» keine
    automatische Kopfbewegung; Tierart-Gruppe; «Weckton» und «Sirenenton» statt zweimal «Ton».
  * 2.98.38: Live-Bild: wird das Bild nach dem Wechseln der Reiter wieder sichtbar, holt die Seite einen frischen Bildstrom
    (vorher blieb es auf dem iPhone manchmal schwarz); solange kein Bild da ist, zeigt eine Sanduhr ⏳ «Bild wird geladen –
    tippen zum Neuladen».
  * 2.98.37: Spiel: drei feste Spiele + «Eigene Regeln», Rollen reihum, Wächter-Werkzeuge mit Energie, Hinweise für Schleicher,
    Siegerbild, Fairness; «Mensch gegen KI» (Vergleich + Trainingsbilder); online mitspielen mit Einladungslink (läuft ab,
    widerrufbar, QR, Gäste sehen nur das Spiel). Knopf Hell → Rotlicht → Dunkel (mit Simulator 3D-4.12).
  * 2.98.36: Auslöser im Spiel (Fadenkreuz in der Bildmitte, 🎯-Knopf / R2: Treffer = Foto, Alarm ins Test-Postfach, Spieler
    raus, Punkte; daneben = Minuspunkte und 3 s Sperre). Servos wie bei Industrierobotern: Rampen aus einem Bewegungsplaner,
    Selbstdiagnose mit Fehlerspeicher und Betriebsstunden, Not-Aus mit Freigeben, sichere Grenzen und Watchdog, Teach-in mit
    benannten Positionen, Anzeige «wer steuert» auf allen Geräten (mit Simulator 3D-4.11).
  * 2.98.35: Blinki, das Maskottchen im Guide und in den Rundgängen (blinzelt, schaut, hüpft; abschaltbar mit «Blinki zeigen»).
  * 2.98.34: «Über MoveEye»: Elektro ist Robotik-Entwickler.
  * 2.98.33: Ein Guide nach der Installation (zuerst «Schnell oder ausgiebig?»), Rundgänge mit Sprechblasen auf allen Reitern
    («?» startet neu), Einfach/Experte pro Seite, Karten «Tipps & Tricks», «?» an den Einstellungen, Tipp des Tages; geschützte
    Werkseinstellungen (WLAN, Fernzugang, ntfy, Updates, KI-Modell bleiben). Rückmeldung 💬 von jeder Seite (Art, Sterne, Bild,
    geht an beide ntfy-Server), «Über MoveEye» (Versionsnummer antippen). QR-Codes neben den Links und eine QR-Galerie unter
    Mehr.
  * 2.98.32: Controller-Ansicht für Handy und Tablet: mit Bluetooth-Controller (oder Knopf 🎮) Live-Bild und nacktes
    Simulator-Bild über- bzw. nebeneinander, tauschbar; Gesten auf dem Simulator-Bild (drehen, zoomen, Ansicht wechseln);
    schlanke Leiste (Licht, IR, Wärmebild, Nachtsicht, Markieren, Foto, Aufnahme, Folgen); linker Stick Kopf, rechter Stick
    Rover (später auch echter Mover), R1 Ansicht drehen, R3 Blick wechseln (mit Simulator 3D-4.10).
  * 2.98.31: Kein Live-Bild seit 2.98.30 behoben: die Pi-Kamera stand noch als Zusatzkamera in der Liste (Hauptkamera
    «Automatisch»), und seit Zusatzkameras nach dem Neustart wieder starten, stritten beide um die Kamera. Die Hauptkamera hat
    jetzt immer Vorrang und wird aus der Zusatzliste entfernt. Live-Seite: ohne Bild ein schwarzes 16:9-Feld statt eines
    schmalen Streifens.
  * 2.98.30: Assistent «Platz einrichten» (Schutz): Rundblick mit Panorama, Bewegung und KI, nachts mit IR und Wärmebild;
    antippen Zelt / Zugang / Wertsachen / Ignorieren → Zonen, Linie, Patrouille, Masken, bewachte Sachen; Zonen bleiben am
    Platz, wenn der Kopf dreht. Blickwinkel pro Kamera (Modell wird erkannt). Automatische Kopfbewegung: kluge Runde, zum Alarm
    drehen, Parken bei Aus, Wertsachen-Blick, sparsam bei Akku/Nacht, Gehtest folgt, Wildtier-Modus, Sabotage-Prüfung; 360°- und
    Endlos-Servos, Übersichtskamera lenkt den Kopf. Behoben: Webseite konnte ohne https nach 60 s hängen; Zusatzkameras
    starteten nach einem Neustart nicht.
  * 2.98.29: Zwei MoveEye am selben Simulator (Pi und KI-Hilfe auf dem PC): nur eines steuert den Kopf, das andere schaut zu
    (vorher wackelte der Kopf und die Kamerabilder flackerten); Live-Seite: Regler «Grösse» 60–160 %, iPad-Grössen, ein Weg zum
    Ordnen (Bearbeiten in «Ansicht», «Für alle Geräte übernehmen»), Kalibrieren ohne Kopf unter «… mehr», Simulator nur einmal,
    Fenster mit Ansicht-Menü; Wärmebild: Personen auch bei klarer, kalter Nacht; Controller im Spiel (Simulator 3D-4.9).
  * 2.98.28: Neue Live-Seite: ordnet sich nach dem Fensterformat (hoch: Bild oben; quer: Bild links, Steuerung rechts; klein:
    nur Bild mit schwebenden Knöpfen), Bild immer ganz sichtbar, Bildgrösse-Regler, Joystick nur mit Schwenkkopf (quer im Bild),
    Lieblingsknöpfe, Simulator direkt unter dem Bild und darunter der Gehtest, Knopf «Ansicht» mit Vorlagen (Nur schauen,
    Bedienen, Einrichten) und Bearbeiten-Modus, pro Gerät gespeichert. Überlappungen in «Bedienung» behoben.
  * 2.98.27: Pi-Kamera als Hauptkamera: läuft sie noch als Zusatzkamera, wird diese zuerst geschlossen (vorher «Camera __init__
    sequence did not complete»); die Hauptkamera lässt sich nicht mehr ein zweites Mal als Zusatzkamera hinzufügen.
  * 2.98.26: Simulator: zwei offene Simulator-Fenster liessen das Bild zwischen zwei Ansichten springen – jetzt zählt nur das
    neueste (mit Simulator 3D-4.8). Nach dem Ausschalten der Simulation bleibt das Simulator-Bild nicht mehr stehen (man sieht
    den Stand der echten Kamera); die Pi-Kamera als Hauptkamera hat Vorrang vor einer Zusatzkamera und wird bei «besetzt»
    nochmals versucht.
  * 2.98.25: App-Schlüssel für Home Assistant und Kurzbefehle (auch über http, können Passwort und Sicherheit nie ändern,
    jederzeit sperrbar); alles zur Sicherheit an einem Ort (Einstellungen → Sicherheit); ein Knopf Hell → Dunkel → Rotlicht
    (früher eigener Knopf «Dunkle Ansicht»); Simulator: Spiel-Karte schlank, Bewachte Sachen, Sim-Schalter nur als Kachel,
    Unsichtbar-Trank.
  * 2.98.24: Kamera am Pi 5: die inneren Knoten des Pi (rp1-cfe, /dev/video0 … 7) gelten nicht mehr als USB-Kamera;
    «Automatisch» nimmt ohne USB-Kamera die Pi-Kamera, und eine gewählte «USB camera 0», die in Wahrheit ein innerer Knoten ist,
    wird zur Pi-Kamera. Zusatzkameras zeigen die echte Bildrate (vorher z. B. «707 fps»), Aufnahmen haben dadurch das richtige
    Tempo.
  * 2.98.23: Aufräumen: «Nachtblick» heisst «Dunkle Ansicht», Testen nur noch an einer Stelle (Karte «Testen»), KI-Modell in
    einer Gruppe, «Dein Platz» (früher Zwilling), KI-Daten aufräumen (Vielfalt im Paket, alte Pakete weg, PC-Hilfe mit eigenem
    Modell), Anmelden nur verschlüsselt (Passwort von anderen Geräten nur über https).
  * 2.98.22: Wärmebild läuft mit: sobald eine Wärmebild-Kamera gewählt ist, sucht MoveEye darin Tag und Nacht nach Personen –
    auch wenn Überlagerung und Wärme-Alarm aus sind. Ältere Einstellungen werden einmal umgestellt (Ausschalten bleibt möglich:
    «… auch am Tag»).
  * 2.98.21: Simulator 3D-4.5: Spiel mit Wetterwechsel, Tarn-Sachen, Diebstahl-Missionen (MoveEye prüft mit dem Referenz-Scan)
    und Lern-Punkten
  * 2.98.20: KI-Modell: Auswertung «wo versagt die KI» im Modellfeld, neues Modell nur wenn nicht schlechter (täglich);
    Simulator 3D-4.4 (realistischer: Pi-5-Modus, Objektiv, Infrarot, Wärmebild, Fehlalarm-Quellen, schwierige Personen, Tiere,
    Dein Platz; KI-Training mit Vielfalt)
  * 2.98.19: «Aus» in der Push-Nachricht nur mit PIN, Push nach Stromausfall, Fehlerseiten übersetzt (Anmeldung «MoveEye»),
    Nachtblick, Bildschirmleser, Aufnahmen nach Tagen löschen, Push ohne Bild; Code-Pflege (Doppelte-Funktionen-Prüfung,
    Web-Rauchtest, Übersetzungs-Test), Echtbild-Prüfsatz, Einrichtungs-Skript; Prüfstand zählt echte Pushes; Fehlalarm-Jäger
    lernt mit; Simulator 3D-4.3
  * 2.98.18: Nachts strenger: eine Person, die nur die Bewegung fand (ohne KI), muss in 3 Bildern aufrecht stehen – gegen
    Fehlalarme durch Tiere
  * 2.98.17: Fehler behoben: Lautsprecher-Suche (Bluetooth) startete die Tracker-Suche
  * 2.98.16: Weniger Fehlalarme durch Tiere: Grössen-Prüfung (zu klein für eine Person an dieser Stelle = keine Person; lernt
    aus KI-bestätigten Personen)
  * 2.98.15: Eine Wochenmeldung (mit der Simulator-Woche), eine Zeitleiste, Spiel-Gruppe nur Assistent/Öffnen/Start/Stopp,
    Akku-Schwellen zusammen, «Wenn mein Handy zurückkommt: ausschalten / fragen / nichts», Auto-Tuner höchstens ±20 %,
    Gehtest-Anzeige; Simulator 3D-4.2
  * 2.98.14: Gesamtrunde: ntfy-Knöpfe (Fehlalarm/Sirene/Aus), Akku-Prognose, Morgen-Push mit Bildstreifen, «Was war das?», Zonen
    nach Art, doppelte Bestätigung, Ansage beim Scharfschalten, «Bist du's?»; Gehtest, Entfernung im Alarm, Personen im
    Wärmebild, Akku-Sparautomatik; Zeitleiste der Nacht, Gesichter verpixeln beim Teilen, Wochenbericht; eigenes KI-Modell
    (ONNX); Assistent «Erkennung verbessern», Modi vereint, Einfach-Modus 9 Bereiche, Fenster mit 6 Reitern, Sim-Zentrale in
    Gruppen; Speicherkarten-Schutz, Selbstheilung, eine Sperre mit dem Simulator; Tiere seltener als Person; Simulator 3D-4.1
  * 2.98.13: Erkennung: Schattenfilter schnitt blasse Personen weg (NoIR) – behoben; Lichtwechsel im ganzen Bild = sofort neuer
    Hintergrund; Auto-Tuner zählt Gehende nicht mehr als Rauschen; KI-Lupe für Personen weit weg; Menü Verlauf → Nachrichten
    (gesendete Push-Nachrichten, ntfy-Server); Tunnel-Selbsttest; Simulator 3D-4.0
  * 2.98.12: Simulator 3D-3.99 (Start mit Tunnel, Kopfkamera am Tag nicht zu dunkel)
  * 2.98.11: Livebild nach Simulator-Update: Wiederverbindung nach 6 s ohne Bild, alte Tunnel-Leitungen werden geschlossen;
    Geräusche aus dem Simulator (Klatschschalter, Gesundheit, Wecker schlummern); Solarpanel und GPS-Modul im Simulator;
    Simulator 3D-3.98
  * 2.98.10: Simulator 3D-3.97 (Farben, Jahreszeiten, Kamerafarben, Stick-Drift-Korrektur, Kopf mit Controller);
    Browser-Controller schickt rohe Achsen
  * 2.98.9: Privatsphäre-Zonen bleiben am Ort, wenn der Kopf sich dreht; eine Nachtzeit für Nachtbericht, Wecker und «Heute
    Nacht bewachen»; 2× klatschen = schlummern; Assistent «Wofür brauchst du MoveEye?»; Guide mit Erklärungen beim ersten Öffnen
    (Stufen); Logo mit roter, laufender Figur; Prüfstand nach jeder Version; Gesten im Simulator geprüft
  * 2.98.8: Entwickler-Bereich (nur eigenes Gerät, nur lesen: eigene Verbindungen, erreichte Namen, Datenmenge der
    Netzwerkkarten), ausblendbar, mit eigener PIN; jede Nutzung im Protokoll
  * 2.98.7: Spiele freigeben: eine Taste für Spielecke, Spielesammlung und Simulator-Spiel (ein QR-Code); Wecker mit
    Schlafplatz: nachts wegschauen, beim Wecken zum Bett drehen, Gesten (winken = schlummern, aufstehen = aus); Schlafplatz in
    jedem Bild abgedeckt
  * 2.98.6: Echt-Abgleich: MoveEye misst das Aussehen seiner echten Bilder (Tag/Nacht) und schickt es dem 3D-Simulator;
    Schnellschalter kompakt, nicht verfügbare ausgeblendet
  * 2.98.5: Simulator-Zentrale: «Zonen in 3D» und «Erkennung in 3D» sind jetzt im Simulator unter «Ansicht»
  * 2.98.4: Simulator-Zentrale in zwei Gruppen: «Ausprobieren» und «Lernen & Testen»
  * 2.98.3: Kopf der Einstellungen aufgeräumt: Suche über die ganze Breite, darunter Einfach/Experte und Symbole kompakt,
    Erklärungen als Hinweis beim Darüberfahren
  * 2.98.2: MoveEye-Punkte (Spiel und echter Betrieb, mit Abzeichen der Spieler), ein Morgen-Push (Panorama und Simulator-Woche
    im Nachtbericht), Fehlalarme aus den Spielen ins Fehlalarm-Lernen
  * 2.98.1: Ein «Folgen» für Personen, Tiere und Bewegtes: die Kamera zielt auf das Objekt (Winkel aus dem Sichtfeld) statt in
    kleinen Schritten, gleich wie «Verfolgen» im Simulator
  * 2.98.0: Menüs nach Ziel: 6 Reiter (Live, Schutz, Verlauf, Einstellungen, Simulator, Mehr), Schutz-Seite mit Alarm-Kette,
    Seite «Mehr», Aus / Wachsam / Voll überall, «Einfach» neu gewichtet, Spiele mit Nutzen (blinde Flecken aus den Spielen auf
    der Karte, Schleichwege als Testplan)
  * 2.97.1: Ordnung im Hintergrund: eine Sperre für alle Simulator-Aufgaben, Zeitplan schaltet über die Scharf-Logik, Modi
    stellen in jeder Reihenfolge richtig zurück, Optimierung fragt «auch echt übernehmen?», AutoTuner pausiert bei Tests,
    Anwesenheit aus beiden Quellen, Updates warten auf Tests
  * 2.97.0: Sicherheit: PIN beim Klatschschalter, Simulation fragt bei scharfem MoveEye, Sirene nicht mehr doppelt, Spiele und
    Übungen ohne echte Sirene und Pushes, Lagerfeuer ohne Personen-Alarm, Herkunft bei Aufnahmen
  * 2.96.13: Passt zum Simulator 3D-3.87 (Schriftzug MoveEye auch im Simulator)
  * 2.96.12: Aufgeräumt: die Knopfzeile über den Einstellungen hat wieder nur ihre drei Knöpfe (Kino und Demo standen dort leer
    über der Suche) – «Kino» und «Demo» sind jetzt bei den Schaltern unter dem Livebild (mit «Anpassen» ein- / ausblendbar)
  * 2.96.11: Neuer Schriftzug in der Kopfzeile: am PC eine Zeile (W6: «Move» hell, «Eye» orange, das «o» ist das Auge mit
    Sichtfächer und erkannter Person), auf dem Handy untereinander (W1, wie die Skizze)
  * 2.96.10: Einstellungen aus der Simulation: Schwenken / Neigen werden nie mehr gefragt (nur zurückgestellt); bei jeder
    Einstellung «🔕 nie fragen» – sie wird künftig ausgelassen (die echte bleibt), «wieder fragen» setzt das zurück
  * 2.96.9: Reiter Simulator: die Zentrale steht jetzt unter dem Livebild; Schiessen-Knopf im Livebild: ausgeschaltet nur noch
    ein kleiner runder Knopf am Rand und nur, solange das Livebild sichtbar ist; passt zum Simulator 3D-3.86 (aufgeräumte Menüs,
    Inventar mit allen 80 Dingen der KI)
  * 2.96.8: Makeover 21–25 (Simulator-Zentrale): Fehlalarm-Lernen (nach 👎 stellt der Simulator die Ursache 60 s nach, Bilder als
    «keine Person» fürs Training); Karte der blinden Flecken mit Tipp; Nacht-Generalprobe («heute Nacht erkennst du Personen bis
    … m», auf Wunsch beim Scharfschalten); Schwellen automatisch (Tag + Nacht); Erkennungs-Check jede Woche mit Warnung; passt
    zum Simulator 3D-3.85
  * 2.96.7: Makeover 16–20: mehrere Geräte (zweites Gerät bewacht Zelt / Velo / Auto, Übergabe einer Person zwischen Geräten im
    Protokoll); Rover (Patrouille, Ladestation mit Akku, zum Alarm fahren – auch von selbst bei Personen-Alarm); Statistik aus
    dem Simulator (4 Wochen, Arten, Erkennungsrate, Wochenbericht als Push); Versionen vergleichen (Erkennungsrate und
    Testlauf-Punkte pro Version); Ein-Klick-Demo (3 Minuten im Kino-Modus); passt zum Simulator 3D-3.84
  * 2.96.6: Makeover 12–15 (Simulator-Zentrale): Trainings-Nacht (Testläufe in 5 Szenen, Optimierung, Trainingsbilder, Bericht);
    A/B-Vergleich von Einstellungen; Test-Posteingang (Meldungen in der Simulation hierhin statt aufs Handy) und «Alarm-Kette
    testen» (Push, Licht, Sirene); Störfall-Übungen Akku leer, WLAN weg, Hitze, Kälte mit Bericht, wie MoveEye reagiert hat
  * 2.96.5: Makeover 8–11: «Was wäre wenn …?» – jede Aufnahme mit 🧪 im Simulator nachstellen (Uhrzeit, Regen, Richtung, Anzahl
    Personen; neue Aufnahmen merken sich die Situation); Zwilling deines Platzes (Ort, Zonen, Patrouillen-Punkte an den
    Simulator, zurück Ort und Stangenhöhe); Zonen und Erkennung live in der 3D-Ansicht (Kacheln in der Simulator-Zentrale);
    passt zum Simulator 3D-3.83
  * 2.96.4: Makeover 1–7: gleiche Farben in Fenster, Webseite und Simulator; Streifen «SIMULATION – Alarme sind nicht echt» mit
    orangem Rahmen auf allen Seiten; Simulator-Kachel auf der Startseite und Simulator-Zentrale (Szene, Tageszeit, Wetter,
    Besuch schicken, Überraschungsnacht, Vorlagen, Spiel, Tests, Tagebuch); Kino-Modus /kino (Vollbild für TV / Beamer mit
    Laufband); einheitliche Ereignis-Symbole in Push-Titeln, Tagebuch und Fenster-Protokoll
  * 2.96.3: Nach jedem Update erscheint einmal kurz «Neu in dieser Version» (Webseite und Fenster) mit dem, was als Nächstes im
    Makeover kommt (abschaltbar unter Updates); passt zum Simulator 3D-3.82 (Fenster «Vorlagen»: fertige Szenen, echte Orte,
    3D-Bausätze, eigene .glb-Dateien; 4 neue Szenen)
  * 2.96.2: Entwicklungsphase: schnelle Updates einmalig eingeschaltet (jede Minute nachsehen, sofort installieren); passt zum
    Simulator 3D-3.81 (der Simulator schaut jetzt auch jede Minute)
  * 2.96.1: Panorama-Bericht «Fehlende Gegenstände» (separat einschaltbar, jeden Morgen mit Bild und Uhrzeiten);
    Simulator-Tagebuch im Tagebuch (alle Besuche mit Auswertung); passt zum Simulator 3D-3.80
  * 2.96.0: Neuer Name: MoveEye (früher Motion Watch) mit neuem Logo (Sichtfeld, gehende Person in Erkennungs-Ecken, bewegt sich
    in der Kopfzeile); einmalige Umstellung des App-Symbols; passt zum Simulator 3D-3.79
  * 2.95.105: Schutz: Stufen Aus / Wachsam / Voller Schutz, Schutz-Assistent, Ampel mit «Beheben», Diebstahlschutz-Zeile,
    bewachte Gegenstände, Sirene nach X s, PIN zum Ausschalten, «Schutz testen»; Begriffe «Schutz an / aus»;
    Bluetooth-Lautsprecher schnell erreichbar unter den Modi
  * 2.95.104: Passt zum Simulator 3D-3.78 (Spiel-Assistent neu, übersichtlich und animiert)
  * 2.95.103: Simulator: Kopf steuern und Licht aus dem Simulator-Fenster; Disco-Licht in einem kleinen Untermenü; passt zum
    Simulator 3D-3.77 (am PC mitspielen, Verstecken mit dem Rover, Bots, Wiederholung u. a.)
  * 2.95.102: Passt zum Simulator 3D-3.76 (Überwachen mit Ort-Frage, Uhrzeit bleibt, Spiel verlassen, Startkamera frei)
  * 2.95.101: Simulator-Tunnel stabiler (neuste Leitung zuerst, alte Leitungen verworfen); passt zum Simulator 3D-3.75
    (Überraschungsnacht, Verbindung nach Updates, leichtere Grafik, Prüfstand automatisch)
  * 2.95.100: Oranges App-Symbol überall (einmalige Umstellung), orange Simulator-Symbole; passt zum Simulator 3D-3.74
    (Kamerafehler, Schleicher, Nachtwetter, Kinder-Missionen)
  * 2.95.99: Simulation: Trainingspaket für ein eigenes KI-Modell (YOLO, im Simulator gemacht); 3D-Simulator 3D-3.73: Szene
    «Mein Zuhause» mit Baukasten
  * 2.95.98: Referenz-Scan: Gegenstände bewachen (Rechteck im Referenz-Foto, fehlt er beim Vergleich = sofort Alarm), eigene
    Nacht-Referenz; 3D-Simulator 3D-3.72: Nacht-Test, Testhilfen, Sabotage-Test, Planer + Referenz-Scan
  * 2.95.97: Referenz-Scan: Assistent (Werkzeuge) – der Kopf fährt alle Richtungen ab und speichert Referenz-Fotos; Vergleich
    von Hand, beim Scharfschalten oder alle N Minuten, Bericht mit fehlt / neu / verändert, Push-Meldung; auch vom 3D-Simulator
    aus startbar (3D-3.71)
  * 2.95.96: Simulation: 🎯 Schiessen im Livebild (Schuss / Auslöser an die angetippte Stelle, in jedem Spiel und in der freien
    Welt; daneben = Fehlalarm, wird markiert); nach dem Schwenken von Hand keine weissen Bewegungs-Umrisse mehr (Hintergrund
    wird sofort neu gelernt); 3D-Simulator 3D-3.70
  * 2.95.95: 3D-Simulator 3D-3.69: Kinder-Modus (grosse Bild-Knöpfe, Murmli, Töne, Konfetti; zurück zu Erwachsene mit
    Rechenaufgabe)
  * 2.95.94: 3D-Simulator 3D-3.68: nach einem Update verbindet sich der Simulator wieder von selbst (kein «Port 8765 is busy»
    mehr)
  * 2.95.93: Simulator: «verbunden» und grün nur, wenn der Simulator antwortet UND Bilder ankommen (vorher immer «verbunden»,
    sobald die Simulation an war) – auch in den Menüs und im Fenster; Einstellungen aus der Simulation: nur noch fragen, was
    während dieser Simulation geändert wurde, ohne Wärmekamera-Quelle und Werte der Selbstoptimierung
  * 2.95.92: Simulator-Vollbild im Browser: nur noch das Bild und ✕, Steuer-Sticks und Knöpfe mit 🕹 einblendbar, der Mover-Stick
    im Simulatorbild verschwindet; 3D-Simulator 3D-3.67
  * 2.95.91: 3D-Simulator 3D-3.66: beim Setzen der Patrouillen-Punkte bleibt die Ansicht bedienbar, «Fertig» und Esc beenden das
    Setzen
  * 2.95.90: 3D-Simulator 3D-3.65: «An MoveEye senden» bleibt nach einem Update und Neustart so wie vorher
  * 2.95.89: 3D-Simulator 3D-3.64: die Pfosten der Patrouillen-Route stören die Bildauswertung nicht mehr (nur der Bediener
    sieht sie)
  * 2.95.88: Wärmebild in der Simulation passend über dem Videobild (Blickwinkel beider Kameras, vorher nach aussen verschoben);
    Symbol «Klassisch»: nur die Pupille bewegt sich; kleines Extra: 3 s Zielscheibe, dann 3 s das Geheimnis; Simulator 3D-3.63
  * 2.95.87: Symbol «Klassisch (orange)»: das Auge in der Kopfzeile schaut links und rechts; Simulator 3D-3.62 mit dem orangen
    Symbol
  * 2.95.86: Simulation mit eigenen Einstellungen: beim Zurückschalten die Liste der Änderungen, Übernahme wählbar (abschaltbar)
  * 2.95.85: 3D-Simulator 3D-3.61: Patrouille mit dem Mover, Spielart «Patrouille», Werkzeugleiste – alles mit der Maus
  * 2.95.84: 3D-Simulator 3D-3.60: Rover versetzen, Mitspieler frei beim Erkunden, besserer Beobachter-Modus
  * 2.95.83: Game-Controller am Browser (z. B. PS5) steuert den Rover im Simulator – auch wenn der Simulator in einer VM läuft;
    3D-Simulator 3D-3.59
  * 2.95.82: Vollbild: Mover-Stick mit ✥ frei auf dem Bild verschiebbar (doppelt tippen = zurück), Platz je Seite gemerkt
  * 2.95.81: Simulator-Fenster im Browser schärfer: Bildgrösse passend zum Bildschirm, Wahl «Bildqualität» (automatisch, sehr
    hoch, hoch, mittel, niedrig), WebP; 3D-Simulator 3D-3.58
  * 2.95.80: 3D-Simulator 3D-3.57: Stangenlänge des Kamerakopfs einstellbar (Mover, Erkunden)
  * 2.95.79: 3D-Simulator 3D-3.56: Erkunden – Ansicht wechselt von selbst nach oben, wenn etwas im Weg steht
  * 2.95.78: 3D-Simulator 3D-3.55: Erkunden mit dem Rover (Tastatur, Maus, Touch, Game-Controller)
  * 2.95.77: Vollbild: Knopf 🚜 blendet den Mover-Stick ein (gegenüber dem Kamera-Stick, mit ⇆ tauschbar)
  * 2.95.76: 3D-Simulator 3D-3.54: Schleichwege nur auf ihrer eigenen Karte
  * 2.95.75: Simulator: MoveEye schickt die Rahmen der erkannten Personen (genaue Zuordnung im Spiel); KI-Prüfung mit den
    verpassten Bildern aus dem Spiel; Rangliste «Bester Schleicher»
  * 2.95.74: Spiel «Team gegen MoveEye»: der Jäger zielt durch Antippen der Spieler im Livebild (oder Knopf); 3D-Simulator
    3D-3.52: Treffer-Effekte und Erkennung lernen aus dem Spiel
  * 2.95.73: Handy: Einstellungen als Knopf unten bei der Bedienung statt am rechten Rand; Mover-Stick standardmässig
    ausgeblendet, mit 🚜 einblendbar
  * 2.95.72: Live-Ansicht: beim Wechsel der Videoquelle (z. B. Simulation aus → Webcam) holt die Seite das Livebild von selbst
    neu
  * 2.95.71: Updates: Test-Modus «neue Versionen sofort holen» (schaut jede Minute auf GitHub, installiert gleich); Werkzeuge-Seite und Fenster auf dem Pi: Symbol links, Pfeil rechts, beide grün, wenn die Funktion läuft
  * 2.95.70: Einstellungen: Umschalter «Symbole» – farbige Emoji mit grünem Punkt oder schlichte Symbole, die grün werden;
    3D-Simulator 3D-3.51: Verbindung vor Kameras
  * 2.95.69: Simulator-Seite nach Logik geordnet (Verbindung, Status, dann Livebild und Steuerung erst wenn verbunden); Symbol
    und Pfeil grün, wenn die Funktion läuft; Vollbild quer: Steuer-Stick wieder am richtigen Platz
  * 2.95.68: Simulator über den Tunnel: MoveEye stellt nicht mehr auf die direkte Adresse um (schwarzes Livebild), und
    kehrt von selbst zum Tunnel zurück
  * 2.95.67: Simulator-Verbindung meldet die Version und den KI-Stand (für den Prüfstand im 3D-Simulator 3D-3.49)
  * 2.95.66: simulator: when it announces itself in the network but does not answer, the page says so (firewall or security
    software of the PC blocks MoveEye - use the tunnel); the own simulator search no longer knocks at the own tunnel port,
    the tunnel shows only real simulator tries
  * 2.95.65: detection with few pictures per second (power saving, night, slow simulator): the speed limits in pixels per
    picture and the distance of the tracker grow with the real frame rate - before a walking person counted as a vehicle and was
    ignored, or the tracker lost it; a vehicle is judged from the median speed of two steps on
  * 2.95.64: detection: the frame rate is now the real number of pictures per second (before 1 / processing time, far too high
    with a slow camera, power saving or the simulator - the auto-tuner then wanted up to 24 pictures of walking before a person
    counted); FPS badge shows the power saving; 3D simulator 3D-3.48 (test bench: head camera as truth, visitors by size)
  * 2.95.63: program split into parts by topic (folder quelle/, put together by werkzeuge/bauen.py into this one file - nothing
    changes for the Pi); test bench pruefstand/ measures the detection with the 3D simulator
  * 2.95.62: the little extra: the secret is drawn tiny (one screen pixel per square, about 2 mm on a phone) - only readable
    with a magnifier; stays 20 s, a tap ends it
  * 2.95.61: the little extra (web page and window): a turning heart to touch, a big heart drawn counter-clockwise bursts into
    pieces before the secret shows
  * 2.95.60: 3D simulator 3D-3.47 (tunnel field visible, shows the target with port); simulator page: the tunnel card shows the
    port MoveEye listens on, the last try of a simulator (wrong code?) and the port of the direct connection
  * 2.95.59: 3D simulator 3D-3.46: the field «Tunnel zu MoveEye» in the simulator was hidden and can now be seen
  * 2.95.58: product page for guests: the logo top left and the icon of the tab are now the app icon of this MoveEye (the
    same as in the tab)
  * 2.95.57: product page for guests: the night story is now a deck of cards to swipe away, every situation plays its own little
    animation (countdown and scan, wind with leaves, fox in the thermal picture, intruder with light, siren and loudspeaker,
    deer photo into the diary, night report); swipe over the camera picture for day / night
  * 2.95.56: every page without its own way back (almanac, game corner, network check, party pages ...) gets a «✕ Zurück»
    button: as an app on the home screen there is no back button, so such pages could not be closed; it also leaves full screen;
    the product page and the preview use the same logic
  * 2.95.55: new product page for guests (/info/): animations start while scrolling, a scrollable night story, real camera
    pictures and current app screens, close button (leaves full screen); simulation on but its camera gives no picture (slow PC
    / VM): MoveEye now tries the simulator again every 10 s instead of keeping the webcam for good; tunnel address no
    longer stays after a restart
  * 2.95.54: Survival almanac (German, offline, /almanach/, also for guests: emergency numbers, weather, health, water, fire,
    orientation, camp and wild animals, knots, night sky, evening stories; search, red light, reading aloud; tip of the evening
    on the TV view). Disco light: the white light flashes with the music (microphone) or a fixed tempo, at most 3 times a
    second, alarms first. Bluetooth loudspeaker: pairing with an agent for speakers without keyboard, search with newer bluez.
    Tunnel for a simulator behind a firewall without admin rights (port 8766, code). Game collection GS-1.3: touch games and
    games with on-screen buttons (Tetris, Racer, Breakout, Pong, Astray). Simulator 3D-3.45.
  * 2.95.53: AI helper: a PC in the network does the detection for the Pi (MoveEye with --helper on port 5057, pairing
    code; found by itself through the 3D simulator; the Pi takes over again at once when the PC is gone). TV mode of the 3D
    simulator from the page. Aufstell-Planer: take over the patrol. Alarm replay in 3D (tracks round each alarm). Reception map
    (walk round in the network check). AI test with simulator pictures and training pictures as ZIP. Preview page: close button.
    Simulator 3D-3.44.
  * 2.95.52: Network check of the players (Tools): every phone measures reaction time, jitter, losses, download and upload to
    MoveEye - phones in the game corner by themselves, others with a QR code; with the own Wi-Fi also the signal of each
    phone, grades and tips. Product page for guests (Tools, /info/): the MoveEye homepage straight from the Pi for
    everybody in the same Wi-Fi, without login and internet; questions from its form arrive as push message; QR code also on the
    TV view.
  * 2.95.51: TV view for the HDMI of the Pi (/tv/<key>/: simulator or camera picture, game wizard, QR code to join, time,
    players, ranking, game corner; starts by itself in the campfire / gamer mode; any screen in the network can open the link);
    the 3D simulator can run on the Pi itself (button in the tab Simulator, fetched and checked like the Windows package); USB
    tethering: a phone on the USB cable gives internet, also to the own Wi-Fi. Simulator 3D-3.43.
    The symbols of the simulator groups are green when something is on (orange: something to watch).
  * 2.95.50: the game wizard shows a picture for every game type, goal and difficulty (3D simulator 3D-3.42).
  * 2.95.49: fix: the campfire games and the gamer mode no longer switch the own Wi-Fi on (it cut the phone off the network, the
    page froze); the camping guard asks first, as the camping profile does.
  * 2.95.48: the game wizard of the 3D simulator now runs in the simulator itself (3D-3.41); the tab Simulator shows the same
    steps and works it from afar (both stay the same).
  * 2.95.47: modes: one switch for the whole device (tab Live → Camping / protection, also in the window): camping guard,
    campfire games (game corner, the guard watches on sparingly, back to the camping guard at a set time or with a low battery),
    gamer (only with mains power: power mode, all games, guard if wanted; falls back to campfire games on battery), home,
    wildlife watching, night guard, transport. «Own settings» restores what was set before.
  * 2.95.46: eight new app icons from the proposals (light radar, night radar, forest with a find, thermal picture, field of
    view, tent watch, shield, radar with finds).
  * 2.95.45: 3D simulator 3D-3.40 (scenes that play by themselves: break-in attempt, barbecue evening, coming home late, parcel,
    fox at the bin, wild boars, children playing tag, farmer mowing; new moods, the whole night in time-lapse, calendar).
  * 2.95.44: 3D simulator 3D-3.39 (more visitors: cyclist, pram, pizza courier, police round, drunk, couple, horse, cows, sheep,
    chamois, ibex, lynx, bats and owl at night, tractor, motorbike, van).
  * 2.95.43: simulator interface for the mover written down (simulator/Simulator_Schnittstelle.md); optional answer
    field «mover_pose» (position, direction, metres, blocked) is taken and shown in /api/state; order 3.11 for the world simulator.
  * 2.95.42: 3D simulator 3D-3.38 (card «Besuch» newly arranged: presets, people, animals, vehicles and scenes, by itself,
    behaviour; buttons with pictures). Simulator panel on the page: a symbol in front of the visitor buttons.
  * 2.95.41: 3D simulator 3D-3.37 (the card «Verbindung» folds; its symbol and title turn green when MoveEye is connected).
  * 2.95.40: 3D simulator 3D-3.36 (new name «3D-Simulator Live» in the panel and the window title).
  * 2.95.39: 3D simulator 3D-3.35 (mouse wheel and clicks over the control panel, map, live picture and stick no longer move the 3D view).
  * 2.95.38: 3D simulator 3D-3.34 (live picture of a camera below the overview map, settings under System → Ansicht).

Install:  sudo apt install python3-pil.imagetk python3-tk python3-gpiozero ffmpeg python3-picamera2 alsa-utils
          pip install opencv-python numpy pillow flask psutil
AI model (optional, put next to the script):
          wget http://download.tensorflow.org/models/object_detection/ssd_mobilenet_v2_coco_2018_03_29.tar.gz
          tar xzf ssd_mobilenet_v2_coco_2018_03_29.tar.gz
          cp ssd_mobilenet_v2_coco_2018_03_29/frozen_inference_graph.pb .
          wget https://raw.githubusercontent.com/opencv/opencv_extra/master/testdata/dnn/ssd_mobilenet_v2_coco_2018_03_29.pbtxt -O ssd_mobilenet_v2_coco.pbtxt
Run:      python3 webcam_bewegung_5_51_0.py  [--source auto|usb:0|pi:0|rtsp://...] [--cam 0] [--no-web] [--headless] [--port 5000]
                                            [--web-password SECRET] [--bind 127.0.0.1] [--https [--cert F --key F]]
Autostart: python3 webcam_bewegung_5_51_0.py --headless --web-password SECRET --https --print-service   (shows the systemd unit)
           sudo python3 webcam_bewegung_5_51_0.py --headless --web-password SECRET --https --install-service
Web pages: /  live + settings   /cams  all cameras   /recordings  preview   /zones  zone editor
            --web        start the web page right away      --headless   no desktop window (web only)
            --web-password  protect the web page (user name: anything)

Servo backends: gpiozero (works on Raspberry Pi 5) -> pigpio (older Pis, needs
"sudo pigpiod") -> simulation (no hardware, everything else still works).
"""

