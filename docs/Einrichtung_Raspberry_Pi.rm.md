# Installaziun sin il Raspberry Pi 5 (MoveEye 4.86)

Per in Raspberry Pi 5 nov cun **Raspberry Pi OS Bookworm (64 bit)**. Il pli simpel è il script d'installaziun
(secziun 1); tge ch'el fa, stat en las secziuns 2–6 – uschia va quai er a maun.

## 1. Cun il script (recumandà)

Sin il Pi en il terminal (sco utilisader normal, **senza** `sudo` davant – il script dumonda sez il pled-clav):

```
git clone https://github.com/DonElektro/MotionWatch.git
cd MotionWatch
bash werkzeuge/einrichten.sh --trocken     # l'emprim mo guardar tge ch'el fiss (na mida nagut)
bash werkzeuge/einrichten.sh               # installar
```

Senza `git`: chargiar giu mo la datoteca `werkzeuge/einrichten.sh` e la cumenzar cun `bash einrichten.sh` – ella va a prender sezza
la pli nova versiun da MoveEye da GitHub (summa da controlla da `versions.json`).

Il script
1. installescha ils pachets (secziun 2),
2. activescha I2C, SPI e la camera (secziun 3; `config.txt` vegn l'emprim segirà),
3. metta MoveEye en l'ordinatur `~/MoveEye`,
4. dat las permissiuns (`--allow-wifi`) ed installescha l'autostart sco servetsch (`--install-service`),
5. dumonda, sch'i duai vegnir tar **Tailscale** (access a distanza),
6. chargia giu il model IA (SSD, var 70 MB, verifitgà dad OpenCV) e – sch'el è publitgà – l'agen model da MoveEye
   (sha256 dal manifest),
7. fa l'autotest e mussa ina curta summa (✓ / !) cun l'adressa da la pagina web,
8. dumonda **avant** in reaviar necessari.

Il far ir pliras giadas na fa nagin donn: tge ch'è gia avant maun, vegn sursiglì; nagut na vegn stizzà.
Opziuns: `--ja` (senza dumondas: nagin Tailscale, nagin reaviar), `--tailscale`, `--ordner ORDINATUR`, `--datei DATOTECA.py`.

## 2. Pachets (a maun)

Bookworm permetta `pip install` mo en in venv – perquai vegn tut dals pachets dal sistem:

```
sudo apt update
sudo apt install python3-numpy python3-opencv python3-pil python3-pil.imagetk python3-tk python3-flask python3-psutil \
  python3-cryptography python3-gpiozero python3-picamera2 python3-smbus python3-spidev i2c-tools ffmpeg alsa-utils \
  openssl bluez pulseaudio-utils curl espeak-ng
```

**OpenCV resta tar 4.x:** `python3-opencv` da Raspberry Pi OS è 4.x. Tgi che installescha OpenCV cun pip (venv, PC), prenda
`pip install "opencv-python-headless>=4.8,<5"` – OpenCV 5 n'ha betg pli l'import da TensorFlow e na po betg leger il model IA (SSD)
(MoveEye annunzia lura «OpenCV 5.x cannot read this model»).

`espeak-ng` dovra la **vusch Piper** (annunzias natiralas, a partir da 3.62.0) per la fonetica. Il motor `onnxruntime`
(pip, MIT, var 15 MB) e la vusch sezza (var 60 MB, summa da controlla fixa) chargia MoveEye cun in clic: Parameters →
Glisch e tun → Autpledader → «Installar Piper» / «Chargiar la vusch». Senza internet durant l'installaziun discurra la vusch veglia.
Il medem motor dovra **«🌿 Determinar»** en il Satgados digital (spezias sin fotografias, BioCLIP, dal tut sin il Pi): il model
(var 350 MB, summa da controlla fixa, release `bioclip-3`) chargia MoveEye tar l'emprim «Determinar» suenter ina dumonda.

Camera termica Thermal-90: chargiar giu `Thermal_Camera_Hat.zip` dal wiki da Waveshare, dischlocar, en l'ordinatur `pysenxor-master`
`pip install --break-system-packages -e ./` (u en in venv cun `--system-site-packages`).
Autpledaders Bluetooth e la tschertga da trackers dovran supplementarmain `bleak` (installà sco pysenxor).

## 3. I2C, SPI e camera

`sudo raspi-config` → Interface Options → activar I2C e SPI. Lura `sudo nano /boot/firmware/config.txt` ed a la
**fin sut `[all]`** (betg sut `[cm4]` / `[cm5]`!) agiuntar:

```
[all]
dtparam=spi=on
dtparam=i2c_arm=on
dtoverlay=spi0-0cs
camera_auto_detect=1
```

Memorisar (Ctrl+O), serrar (Ctrl+X), reaviar. Controllar: `ls /dev/spidev* /dev/i2c*`, `sudo i2cdetect -y 1`
(spetgà: 40 = Thermal-90, 41 = PCA9685 suenter il punt da lotar A0, 36 = Geekworm X1206 (apparats pli vegls: 2d = UPS HAT (E), 42 tar ils UPS HAT vegls
A / B / C cun INA219); sche montà: 44 = INA219 solar, 68 = MPU-6050, 76 u 77 = BME280) e `rpicam-hello --list-cameras`
(Camera Module 3 NoIR).

## 4. Permissiuns ed autostart

```
sudo python3 webcam_bewegung_X_Y_Z.py --allow-wifi          # WLAN / agen WLAN, ura, stizzar, watchdog da hardware
sudo python3 webcam_bewegung_X_Y_Z.py --install-service     # servetsch «motionwatch»: cumenza tar l'envidar senza visur
```

Far ir `--allow-wifi` anc ina giada suenter actualisaziuns pli grondas na fa nagin donn. L'autostart po er vegnir activà e deactivà
sin la pagina web (Parameters). Il servetsch surpiglia sez novas versiuns: el cumenza il pitschen starter
`moveeye_start.py` en l'ordinatur dal program, che cumenza la versiun actuala (`moveeye_start.json`) – uschia vegn suenter in'actualisaziun
la nova versiun er suenter il proxim envidar. In servetsch pli vegl vegn midà ina giada tar l'emprima actualisaziun (cun `sudo -n`;
sche quai na va betg, mussa MoveEye il cumond `sudo python3 … --install-service`). Stadi: `systemctl status motionwatch`,
protocol: `journalctl -u motionwatch -f`.

## 5. Cumenzar a maun

```
python3 webcam_bewegung_X_Y_Z.py                       # fanestra + pagina web (port 5000)
python3 webcam_bewegung_X_Y_Z.py --headless            # mo pagina web (senza visur)
python3 webcam_bewegung_X_Y_Z.py --self-test .         # autotest (en l'ordinatur cun versions.json: er las suttascripziuns)
python3 webcam_bewegung_X_Y_Z.py --help                # tut las opziuns
```

Pagina web: `http://<IP-dal-Pi>:5000/`, en l'agen WLAN dal Pi `http://10.42.0.1:5000/`. Tar l'emprim avrir dumonda la pagina
in **pled-clav web** – absolutamain fixar. Pagina segira (discurrer tras l'autpledader): port 5001 cun `https://`.
La pagina ha sis tabs: **Live · Protecziun · Cronologia · Parameters · Simulatur · Dapli**; il stadi sa numna
**Deactivà / Vigilant / Cumplain**.

Parameters, protocol, registraziuns e certificat èn en `~/.config/motionwatch/` e restan tar novas versiuns.
Models IA: `~/.config/motionwatch/models/`. Agens tuns (.wav / .mp3): `~/.config/motionwatch/sounds/`.

## 6. Model IA

Senza model IA annunzia MoveEye mo moviment. Chargiar: en l'autocontrolla u sut Parameters → Identificaziun IA
«Chargiar giu il model IA» (SSD MobileNet V2, var 70 MB). L'**agen model da MoveEye** (trenà sin GitHub, guarda
`ki_training/README.md`): «Chargiar giu l'agen model» – MoveEye al prenda mo, sche la sha256 constat.
Quant bain che l'IA renconuscha maletgs vairs, mesira GitHub cun il set d'emprova da maletgs reals (`ki_training/pruefsatz/LIESMICH.md`).

## 7. Actualisaziuns

Sut Parameters → Actualisaziuns endatar sco funtauna (sch'anc vid):

```
https://raw.githubusercontent.com/DonElektro/MotionWatch/main/versions.json
```

MoveEye installescha **mo versiuns suttascrittas**. Senza internet: copiar la datoteca .py e `versions.json` sin in stick USB
ed endatar l'ordinatur sco funtauna, p. ex. `/media/<utilisader>/STICK`.

## 8. Access a distanza cun Tailscale

```
curl -fsSL https://tailscale.com/install.sh | sh      # u: bash werkzeuge/einrichten.sh --tailscale
sudo tailscale up            # avrir la colliaziun, s'annunziar cun il medem conto sco sin il telefonin
tailscale ip -4              # adressa 100.x.y.z
```

Sin il telefonin activar l'app Tailscale ed avrir `http://100.x.y.z:5000`. MoveEye mussa l'adressa da Tailscale e
survart «🌐 A distanza: apparat», uschè ditg che insatgi guarda da dadora. Memorisar sco simbol d'app (Safari: Parter → Sin il visur da partenza).

## 9. Anc betg verifitgà sin hardware vair

Il script è verifitgà sin in PC en ina cursa a sitg (`bash -n`, `--trocken`), anc betg sin in vair Pi 5. Medemamain
anc avert: Thermal-90 (pysenxor), servos, autpledader, glisch, microfon, indicatur da l'accu.
