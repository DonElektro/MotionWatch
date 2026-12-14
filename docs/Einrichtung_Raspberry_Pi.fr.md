# Installation sur le Raspberry Pi 5 (MoveEye 4.86)

Pour un Raspberry Pi 5 neuf avec **Raspberry Pi OS Bookworm (64 bits)**. Le plus simple est le script d'installation
(section 1) ; ce qu'il fait est décrit dans les sections 2–6 – c'est aussi la marche à suivre à la main.

## 1. Avec le script (recommandé)

Sur le Pi dans le terminal (en utilisateur normal, **sans** `sudo` devant – le script demande lui-même le mot de passe) :

```
git clone https://github.com/DonElektro/MotionWatch.git
cd MotionWatch
bash werkzeuge/einrichten.sh --trocken     # d'abord seulement voir ce qu'il ferait (ne change rien)
bash werkzeuge/einrichten.sh               # installer
```

Sans `git` : télécharger seulement le fichier `werkzeuge/einrichten.sh` et le lancer avec `bash einrichten.sh` – il va chercher lui-même
la dernière version de MoveEye sur GitHub (somme de contrôle de `versions.json`).

Le script
1. installe les paquets (section 2),
2. active I2C, SPI et la caméra (section 3 ; `config.txt` est d'abord sauvegardé),
3. place MoveEye dans le dossier `~/MoveEye`,
4. donne les autorisations (`--allow-wifi`) et installe le démarrage automatique comme service (`--install-service`),
5. demande s'il faut ajouter **Tailscale** (accès à distance),
6. télécharge le modèle IA (SSD, env. 70 Mo, vérifié par OpenCV) et – s'il est publié – le modèle propre de MoveEye
   (sha256 du manifeste),
7. fait l'autotest et affiche un court résumé (✓ / !) avec l'adresse de la page web,
8. demande **avant** un redémarrage nécessaire.

Le lancer plusieurs fois ne fait pas de mal : ce qui existe déjà est sauté ; rien n'est supprimé.
Options : `--ja` (sans questions : pas de Tailscale, pas de redémarrage), `--tailscale`, `--ordner DOSSIER`, `--datei FICHIER.py`.

## 2. Paquets (à la main)

Bookworm n'autorise `pip install` que dans un venv – tout vient donc des paquets du système :

```
sudo apt update
sudo apt install python3-numpy python3-opencv python3-pil python3-pil.imagetk python3-tk python3-flask python3-psutil \
  python3-cryptography python3-gpiozero python3-picamera2 python3-smbus python3-spidev i2c-tools ffmpeg alsa-utils \
  openssl bluez pulseaudio-utils curl espeak-ng
```

**OpenCV reste en 4.x :** `python3-opencv` de Raspberry Pi OS est en 4.x. Qui installe OpenCV avec pip (venv, PC) prend
`pip install "opencv-python-headless>=4.8,<5"` – OpenCV 5 n'a plus l'import TensorFlow et ne peut pas lire le modèle IA (SSD)
(MoveEye signale alors «OpenCV 5.x cannot read this model»).

`espeak-ng` est nécessaire à la **voix Piper** (annonces naturelles, dès 3.62.0) pour la phonétique. Le moteur `onnxruntime`
(pip, MIT, env. 15 Mo) et la voix elle-même (env. 60 Mo, somme de contrôle fixe) sont chargés par MoveEye d'un clic : Réglages →
Lumière et son → Haut-parleur → «Installer Piper» / «Charger la voix». Sans internet lors de l'installation, l'ancienne voix parle.
Le même moteur sert à **«🌿 Identifier»** dans le Sac à dos numérique (espèces sur les photos, BioCLIP, entièrement sur le Pi) : le modèle
(env. 350 Mo, somme de contrôle fixe, version `bioclip-3`) est chargé par MoveEye au premier «Identifier» après une question.

Caméra thermique Thermal-90 : télécharger `Thermal_Camera_Hat.zip` du wiki Waveshare, décompresser, dans le dossier `pysenxor-master`
`pip install --break-system-packages -e ./` (ou dans un venv avec `--system-site-packages`).
Les haut-parleurs Bluetooth et la recherche de traceurs demandent en plus `bleak` (installé comme pysenxor).

## 3. I2C, SPI et caméra

`sudo raspi-config` → Interface Options → activer I2C et SPI. Puis `sudo nano /boot/firmware/config.txt` et à la
**fin sous `[all]`** (pas sous `[cm4]` / `[cm5]` !) ajouter :

```
[all]
dtparam=spi=on
dtparam=i2c_arm=on
dtoverlay=spi0-0cs
camera_auto_detect=1
```

Enregistrer (Ctrl+O), fermer (Ctrl+X), redémarrer. Vérifier : `ls /dev/spidev* /dev/i2c*`, `sudo i2cdetect -y 1`
(attendu : 40 = Thermal-90, 41 = PCA9685 après le pont de soudure A0, 36 = Geekworm X1206 (appareils plus anciens : 2d = UPS HAT (E), 42 pour les anciens UPS HAT
A / B / C avec INA219) ; si monté : 44 = INA219 solaire, 68 = MPU-6050, 76 ou 77 = BME280) et `rpicam-hello --list-cameras`
(Camera Module 3 NoIR).

## 4. Autorisations et démarrage automatique

```
sudo python3 webcam_bewegung_X_Y_Z.py --allow-wifi          # Wi-Fi / Wi-Fi propre, horloge, arrêt, watchdog matériel
sudo python3 webcam_bewegung_X_Y_Z.py --install-service     # service «motionwatch» : démarre à la mise sous tension sans écran
```

Relancer `--allow-wifi` après de grosses mises à jour ne fait pas de mal. Le démarrage automatique peut aussi être activé et désactivé
sur la page web (Réglages). Le service reprend les nouvelles versions de lui-même : il lance le petit lanceur
`moveeye_start.py` dans le dossier du programme, qui démarre la version actuelle (`moveeye_start.json`) – ainsi, après une mise à jour,
la nouvelle version vient aussi après la prochaine mise sous tension. Un ancien service est converti une fois lors de la première mise à jour
(avec `sudo -n` ; si cela ne marche pas, MoveEye affiche la commande `sudo python3 … --install-service`). État : `systemctl status motionwatch`,
journal : `journalctl -u motionwatch -f`.

## 5. Démarrer à la main

```
python3 webcam_bewegung_X_Y_Z.py                       # fenêtre + page web (port 5000)
python3 webcam_bewegung_X_Y_Z.py --headless            # seulement la page web (sans écran)
python3 webcam_bewegung_X_Y_Z.py --self-test .         # autotest (dans le dossier avec versions.json : aussi les signatures)
python3 webcam_bewegung_X_Y_Z.py --help                # toutes les options
```

Page web : `http://<IP-du-Pi>:5000/`, dans le Wi-Fi propre du Pi `http://10.42.0.1:5000/`. À la première ouverture, la page demande
un **mot de passe web** – à définir absolument. Page sécurisée (parler par le haut-parleur) : port 5001 avec `https://`.
La page a six onglets : **Direct · Protection · Historique · Réglages · Simulateur · Plus** ; l'état s'appelle
**Désactivé / Vigilant / Complet**.

Réglages, journal, enregistrements et certificat se trouvent dans `~/.config/motionwatch/` et restent lors des nouvelles versions.
Modèles IA : `~/.config/motionwatch/models/`. Sons propres (.wav / .mp3) : `~/.config/motionwatch/sounds/`.

## 6. Modèle IA

Sans modèle IA, MoveEye ne signale que le mouvement. Charger : dans l'autocontrôle ou sous Réglages → Détection IA
«Télécharger le modèle IA» (SSD MobileNet V2, env. 70 Mo). Le **modèle propre de MoveEye** (entraîné sur GitHub, voir
`ki_training/README.md`) : «Télécharger le modèle propre» – MoveEye ne le prend que si le sha256 correspond.
La qualité de reconnaissance de vraies images est mesurée par GitHub avec le jeu de test d'images réelles (`ki_training/pruefsatz/LIESMICH.md`).

## 7. Mises à jour

Sous Réglages → Mises à jour, entrer comme source (si encore vide) :

```
https://raw.githubusercontent.com/DonElektro/MotionWatch/main/versions.json
```

MoveEye n'installe **que des versions signées**. Sans internet : copier le fichier .py et `versions.json` sur une clé USB
et entrer le dossier comme source, p. ex. `/media/<utilisateur>/STICK`.

## 8. Accès à distance avec Tailscale

```
curl -fsSL https://tailscale.com/install.sh | sh      # ou : bash werkzeuge/einrichten.sh --tailscale
sudo tailscale up            # ouvrir le lien, se connecter avec le même compte que sur le téléphone
tailscale ip -4              # adresse 100.x.y.z
```

Sur le téléphone, activer l'app Tailscale et ouvrir `http://100.x.y.z:5000`. MoveEye affiche l'adresse Tailscale et
en haut «🌐 À distance : appareil» tant que quelqu'un regarde de l'extérieur. Enregistrer comme icône d'app (Safari : Partager → Sur l'écran d'accueil).

## 9. Pas encore vérifié sur du vrai matériel

Le script a été vérifié sur un PC à blanc (`bash -n`, `--trocken`), pas encore sur un vrai Pi 5. De même
encore ouvert : Thermal-90 (pysenxor), servos, haut-parleur, lumière, microphone, affichage de la batterie.
