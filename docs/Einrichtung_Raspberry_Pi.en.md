# Setting up the Raspberry Pi 5 (MoveEye 4.86)

For a fresh Raspberry Pi 5 with **Raspberry Pi OS Bookworm (64 bit)**. The easiest way is the setup script
(section 1); what it does is described in sections 2–6 – that is also how to do it by hand.

## 1. With the script (recommended)

On the Pi in the terminal (as a normal user, **without** `sudo` in front – the script asks for the password itself):

```
git clone https://github.com/DonElektro/MotionWatch.git
cd MotionWatch
bash werkzeuge/einrichten.sh --trocken     # first only show what it would do (changes nothing)
bash werkzeuge/einrichten.sh               # set up
```

Without `git`: download only the file `werkzeuge/einrichten.sh` and start it with `bash einrichten.sh` – it fetches the newest
MoveEye version from GitHub by itself (checksum from `versions.json`).

The script
1. installs the packages (section 2),
2. switches on I2C, SPI and the camera (section 3; `config.txt` is backed up first),
3. puts MoveEye into the folder `~/MoveEye`,
4. grants the permissions (`--allow-wifi`) and sets up autostart as a service (`--install-service`),
5. asks whether **Tailscale** (remote access) should be added,
6. downloads the AI model (SSD, about 70 MB, checked by OpenCV) and – if published – the own MoveEye model
   (sha256 from the manifest),
7. runs the self-test and shows a short summary (✓ / !) with the address of the web page,
8. asks **before** a necessary restart.

Running it several times does no harm: what is already there is skipped; nothing is deleted.
Options: `--ja` (no questions: no Tailscale, no restart), `--tailscale`, `--ordner FOLDER`, `--datei FILE.py`.

## 2. Packages (by hand)

Bookworm allows `pip install` only in a venv – so everything comes from the system packages:

```
sudo apt update
sudo apt install python3-numpy python3-opencv python3-pil python3-pil.imagetk python3-tk python3-flask python3-psutil \
  python3-cryptography python3-gpiozero python3-picamera2 python3-smbus python3-spidev i2c-tools ffmpeg alsa-utils \
  openssl bluez pulseaudio-utils curl espeak-ng
```

**OpenCV stays at 4.x:** `python3-opencv` from Raspberry Pi OS is 4.x. Whoever installs OpenCV with pip (venv, PC) takes
`pip install "opencv-python-headless>=4.8,<5"` – OpenCV 5 no longer has the TensorFlow import and cannot read the AI model (SSD)
(MoveEye then reports «OpenCV 5.x cannot read this model»).

`espeak-ng` is needed by the **Piper voice** (natural announcements, from 3.62.0) for the phonetics. The runtime `onnxruntime`
(pip, MIT, about 15 MB) and the voice itself (about 60 MB, fixed checksum) are loaded by MoveEye at the push of a button: Settings →
Light & sound → Speaker → «Install Piper» / «Load voice». Without internet during setup the old voice speaks.
The same runtime is needed by **«🌿 Identify»** in the Digital backpack (species on photos, BioCLIP, entirely on the Pi): the model
(about 350 MB, fixed checksum, release `bioclip-3`) is loaded by MoveEye at the first «Identify» after a question.

Thermal camera Thermal-90: download `Thermal_Camera_Hat.zip` from the Waveshare wiki, unpack it, in the folder `pysenxor-master`
run `pip install --break-system-packages -e ./` (or in a venv with `--system-site-packages`).
Bluetooth speakers and the tracker search additionally need `bleak` (installed the same way as pysenxor).

## 3. I2C, SPI and camera

`sudo raspi-config` → Interface Options → switch on I2C and SPI. Then `sudo nano /boot/firmware/config.txt` and at the
**end under `[all]`** (not under `[cm4]` / `[cm5]`!) add:

```
[all]
dtparam=spi=on
dtparam=i2c_arm=on
dtoverlay=spi0-0cs
camera_auto_detect=1
```

Save (Ctrl+O), close (Ctrl+X), restart. Check: `ls /dev/spidev* /dev/i2c*`, `sudo i2cdetect -y 1`
(expected: 40 = Thermal-90, 41 = PCA9685 after the solder bridge A0, 36 = Geekworm X1206 (older devices: 2d = UPS HAT (E), 42 for the older UPS HATs
A / B / C with INA219); if fitted: 44 = INA219 solar, 68 = MPU-6050, 76 or 77 = BME280) and `rpicam-hello --list-cameras`
(Camera Module 3 NoIR).

## 4. Permissions and autostart

```
sudo python3 webcam_bewegung_X_Y_Z.py --allow-wifi          # Wi-Fi / own Wi-Fi, clock, shutdown, hardware watchdog
sudo python3 webcam_bewegung_X_Y_Z.py --install-service     # service «motionwatch»: starts at power-on without a screen
```

Running `--allow-wifi` again after bigger updates does no harm. Autostart can also be switched on and off on the web page
(Settings). The service takes over new versions by itself: it starts the small starter
`moveeye_start.py` in the program folder, which starts the current version (`moveeye_start.json`) – so after an update the new
version also comes after the next power-on. An older service is switched over once at the first update (with `sudo -n`;
if that does not work, MoveEye shows the command `sudo python3 … --install-service`). State: `systemctl status motionwatch`,
log: `journalctl -u motionwatch -f`.

## 5. Starting by hand

```
python3 webcam_bewegung_X_Y_Z.py                       # window + web page (port 5000)
python3 webcam_bewegung_X_Y_Z.py --headless            # web page only (without a screen)
python3 webcam_bewegung_X_Y_Z.py --self-test .         # self-test (in the folder with versions.json: also the signatures)
python3 webcam_bewegung_X_Y_Z.py --help                # all options
```

Web page: `http://<IP-of-the-Pi>:5000/`, in the Pi's own Wi-Fi `http://10.42.0.1:5000/`. When first opened the page asks
for a **web password** – be sure to set it. Secure page (speaking through the speaker): port 5001 with `https://`.
The page has six tabs: **Live · Protection · History · Settings · Simulator · More**; the state is called
**Off / Watchful / Full**.

Settings, log, recordings and certificate are kept in `~/.config/motionwatch/` and stay with new versions.
AI models: `~/.config/motionwatch/models/`. Own sounds (.wav / .mp3): `~/.config/motionwatch/sounds/`.

## 6. AI model

Without an AI model MoveEye only reports motion. Loading: in the self-check or under Settings → AI detection
«Download AI model» (SSD MobileNet V2, about 70 MB). The **own MoveEye model** (trained on GitHub, see
`ki_training/README.md`): «Download own model» – MoveEye only takes it if the sha256 matches.
How well the AI recognises real pictures is measured by GitHub with the real-picture test set (`ki_training/pruefsatz/LIESMICH.md`).

## 7. Updates

Under Settings → Updates enter as source (if still empty):

```
https://raw.githubusercontent.com/DonElektro/MotionWatch/main/versions.json
```

MoveEye installs **only signed** versions. Without internet: copy the .py file and `versions.json` onto a USB stick
and enter the folder as source, e.g. `/media/<user>/STICK`.

## 8. Remote access with Tailscale

```
curl -fsSL https://tailscale.com/install.sh | sh      # or: bash werkzeuge/einrichten.sh --tailscale
sudo tailscale up            # open the link, sign in with the same account as on the phone
tailscale ip -4              # address 100.x.y.z
```

On the phone switch on the Tailscale app and open `http://100.x.y.z:5000`. MoveEye shows the Tailscale address and
at the top «🌐 Remote: device» while someone is watching from outside. Save as an app icon (Safari: Share → Add to Home Screen).

## 9. Not yet checked on real hardware

The script has been checked on a PC in a dry run (`bash -n`, `--trocken`), not yet on a real Pi 5. Also
still open: Thermal-90 (pysenxor), servos, speaker, light, microphone, battery display.
