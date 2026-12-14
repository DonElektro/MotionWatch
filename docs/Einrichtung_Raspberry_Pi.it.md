# Configurazione sul Raspberry Pi 5 (MoveEye 4.86)

Per un Raspberry Pi 5 nuovo con **Raspberry Pi OS Bookworm (64 bit)**. Il modo più semplice è lo script di configurazione
(sezione 1); cosa fa è descritto nelle sezioni 2–6 – così si può fare anche a mano.

## 1. Con lo script (consigliato)

Sul Pi nel terminale (come utente normale, **senza** `sudo` davanti – lo script chiede da sé la password):

```
git clone https://github.com/DonElektro/MotionWatch.git
cd MotionWatch
bash werkzeuge/einrichten.sh --trocken     # prima solo vedere cosa farebbe (non cambia nulla)
bash werkzeuge/einrichten.sh               # configurare
```

Senza `git`: scaricare solo il file `werkzeuge/einrichten.sh` e avviarlo con `bash einrichten.sh` – prende da sé l'ultima
versione di MoveEye da GitHub (somma di controllo da `versions.json`).

Lo script
1. installa i pacchetti (sezione 2),
2. attiva I2C, SPI e la fotocamera (sezione 3; `config.txt` viene prima salvato),
3. mette MoveEye nella cartella `~/MoveEye`,
4. concede i permessi (`--allow-wifi`) e configura l'avvio automatico come servizio (`--install-service`),
5. chiede se aggiungere **Tailscale** (accesso remoto),
6. scarica il modello IA (SSD, ca. 70 MB, verificato da OpenCV) e – se pubblicato – il modello proprio di MoveEye
   (sha256 dal manifesto),
7. esegue l'autotest e mostra un breve riepilogo (✓ / !) con l'indirizzo della pagina web,
8. chiede **prima** di un riavvio necessario.

Eseguirlo più volte non fa danni: ciò che c'è già viene saltato; non si cancella nulla.
Opzioni: `--ja` (senza domande: niente Tailscale, niente riavvio), `--tailscale`, `--ordner CARTELLA`, `--datei FILE.py`.

## 2. Pacchetti (a mano)

Bookworm permette `pip install` solo in un venv – quindi tutto dai pacchetti di sistema:

```
sudo apt update
sudo apt install python3-numpy python3-opencv python3-pil python3-pil.imagetk python3-tk python3-flask python3-psutil \
  python3-cryptography python3-gpiozero python3-picamera2 python3-smbus python3-spidev i2c-tools ffmpeg alsa-utils \
  openssl bluez pulseaudio-utils curl espeak-ng
```

**OpenCV resta alla 4.x:** `python3-opencv` di Raspberry Pi OS è 4.x. Chi installa OpenCV con pip (venv, PC) usa
`pip install "opencv-python-headless>=4.8,<5"` – OpenCV 5 non ha più l'import TensorFlow e non legge il modello IA (SSD)
(MoveEye segnala allora «OpenCV 5.x cannot read this model»).

`espeak-ng` serve alla **voce Piper** (annunci naturali, da 3.62.0) per la fonetica. Il motore `onnxruntime`
(pip, MIT, ca. 15 MB) e la voce stessa (ca. 60 MB, somma di controllo fissa) li carica MoveEye con un tasto: Impostazioni →
Luce e suono → Altoparlante → «Installa Piper» / «Carica voce». Senza internet durante la configurazione parla la vecchia voce.
Lo stesso motore serve a **«🌿 Identificare»** nello Zaino digitale (specie nelle foto, BioCLIP, tutto sul Pi): il modello
(ca. 350 MB, somma di controllo fissa, release `bioclip-3`) lo carica MoveEye al primo «Identificare» dopo una domanda.

Termocamera Thermal-90: scaricare `Thermal_Camera_Hat.zip` dal wiki Waveshare, decomprimere, nella cartella `pysenxor-master`
`pip install --break-system-packages -e ./` (o in un venv con `--system-site-packages`).
Altoparlanti Bluetooth e ricerca tracker richiedono inoltre `bleak` (installato come pysenxor).

## 3. I2C, SPI e fotocamera

`sudo raspi-config` → Interface Options → attivare I2C e SPI. Poi `sudo nano /boot/firmware/config.txt` e alla
**fine sotto `[all]`** (non sotto `[cm4]` / `[cm5]`!) aggiungere:

```
[all]
dtparam=spi=on
dtparam=i2c_arm=on
dtoverlay=spi0-0cs
camera_auto_detect=1
```

Salvare (Ctrl+O), chiudere (Ctrl+X), riavviare. Verificare: `ls /dev/spidev* /dev/i2c*`, `sudo i2cdetect -y 1`
(atteso: 40 = Thermal-90, 41 = PCA9685 dopo il ponticello A0, 36 = Geekworm X1206 (apparecchi più vecchi: 2d = UPS HAT (E), 42 per i vecchi UPS HAT
A / B / C con INA219); se montati: 44 = INA219 solare, 68 = MPU-6050, 76 o 77 = BME280) e `rpicam-hello --list-cameras`
(Camera Module 3 NoIR).

## 4. Permessi e avvio automatico

```
sudo python3 webcam_bewegung_X_Y_Z.py --allow-wifi          # Wi-Fi / Wi-Fi proprio, orologio, spegnimento, watchdog hardware
sudo python3 webcam_bewegung_X_Y_Z.py --install-service     # servizio «motionwatch»: parte all'accensione senza schermo
```

Ripetere `--allow-wifi` dopo aggiornamenti grandi non fa danni. L'avvio automatico si può anche attivare e disattivare sulla
pagina web (Impostazioni). Il servizio prende da sé le nuove versioni: avvia il piccolo starter
`moveeye_start.py` nella cartella del programma, che avvia la versione attuale (`moveeye_start.json`) – così dopo un aggiornamento la nuova
versione arriva anche dopo la prossima accensione. Un servizio più vecchio viene convertito una volta al primo aggiornamento (con `sudo -n`;
se non funziona, MoveEye mostra il comando `sudo python3 … --install-service`). Stato: `systemctl status motionwatch`,
protocollo: `journalctl -u motionwatch -f`.

## 5. Avviare a mano

```
python3 webcam_bewegung_X_Y_Z.py                       # finestra + pagina web (porta 5000)
python3 webcam_bewegung_X_Y_Z.py --headless            # solo pagina web (senza schermo)
python3 webcam_bewegung_X_Y_Z.py --self-test .         # autotest (nella cartella con versions.json: anche le firme)
python3 webcam_bewegung_X_Y_Z.py --help                # tutte le opzioni
```

Pagina web: `http://<IP-del-Pi>:5000/`, nel Wi-Fi proprio del Pi `http://10.42.0.1:5000/`. Alla prima apertura la pagina chiede
una **password web** – impostarla assolutamente. Pagina sicura (parlare tramite l'altoparlante): porta 5001 con `https://`.
La pagina ha sei schede: **Live · Protezione · Cronologia · Impostazioni · Simulatore · Altro**; lo stato si chiama
**Spento / Vigile / Completo**.

Impostazioni, protocollo, registrazioni e certificato si trovano in `~/.config/motionwatch/` e restano con le nuove versioni.
Modelli IA: `~/.config/motionwatch/models/`. Suoni propri (.wav / .mp3): `~/.config/motionwatch/sounds/`.

## 6. Modello IA

Senza modello IA MoveEye segnala solo il movimento. Caricare: nell'autocontrollo o in Impostazioni → Rilevamento IA
«Scarica il modello IA» (SSD MobileNet V2, ca. 70 MB). Il **modello proprio di MoveEye** (addestrato su GitHub, vedi
`ki_training/README.md`): «Scarica modello proprio» – MoveEye lo prende solo se lo sha256 corrisponde.
Quanto bene l'IA riconosce immagini vere lo misura GitHub con il set di prova di immagini reali (`ki_training/pruefsatz/LIESMICH.md`).

## 7. Aggiornamenti

In Impostazioni → Aggiornamenti inserire come fonte (se ancora vuota):

```
https://raw.githubusercontent.com/DonElektro/MotionWatch/main/versions.json
```

MoveEye installa **solo versioni firmate**. Senza internet: copiare il file .py e `versions.json` su una chiavetta USB
e inserire la cartella come fonte, p. es. `/media/<utente>/STICK`.

## 8. Accesso remoto con Tailscale

```
curl -fsSL https://tailscale.com/install.sh | sh      # oppure: bash werkzeuge/einrichten.sh --tailscale
sudo tailscale up            # aprire il link, accedere con lo stesso account del telefono
tailscale ip -4              # indirizzo 100.x.y.z
```

Sul telefono attivare l'app Tailscale e aprire `http://100.x.y.z:5000`. MoveEye mostra l'indirizzo Tailscale e
in alto «🌐 Remoto: apparecchio» finché qualcuno guarda dall'esterno. Salvare come icona app (Safari: Condividi → Aggiungi alla schermata Home).

## 9. Non ancora verificato su hardware vero

Lo script è stato verificato su un PC a secco (`bash -n`, `--trocken`), non ancora su un vero Pi 5. Inoltre
ancora aperti: Thermal-90 (pysenxor), servo, altoparlante, luce, microfono, indicatore batteria.
