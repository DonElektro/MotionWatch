# MoveEye – SSD au lieu de la carte mémoire (Raspberry Pi 5)

Une carte mémoire s'use à cause de l'écriture continue des enregistrements. Elle peut aussi être endommagée lors de coupures de courant.
Un SSD dure nettement plus longtemps et est plus rapide.

## Variante A – seulement les enregistrements sur SSD / USB (simple, dès la version 2.48.0)

1. Brancher le SSD :
   - par une **clé SSD USB** ou un boîtier USB avec SSD (sur le port USB 3 bleu),
   - ou par un **HAT M.2** (p. ex. «Raspberry Pi M.2 HAT+») avec un SSD NVMe.
2. Raspberry Pi OS monte le disque généralement tout seul sous `/media/<utilisateur>/<nom>`.
3. Dans MoveEye : **Réglages → Enregistrement → «Enregistrer sur»** choisir le disque.
   Les enregistrements existants y sont déplacés.
4. Si le disque manque au démarrage, MoveEye reprend provisoirement la carte mémoire.
   L'🩺 autodiagnostic l'affiche en rouge.

Le système lui-même reste sur la carte mémoire. Mais comme il n'y est presque plus que lu, elle dure beaucoup plus longtemps.

## Variante B – tout le Pi depuis le SSD (le plus robuste)

1. Monter le HAT M.2+ avec le SSD NVMe (suivre la notice du HAT).
2. Sur le Pi : ouvrir **Accessoires → SD Card Copier**. Copier de la carte mémoire vers le SSD.
3. Régler l'ordre de démarrage sur NVMe : `sudo raspi-config` → *Advanced Options* → *Boot Order* → *NVMe/USB Boot*.
4. Éteindre, retirer la carte mémoire, allumer. Le Pi démarre depuis le SSD.

## Conseil d'achat (prix env., 2026)

| Pièce | prix env. |
|------|-----------|
| Raspberry Pi M.2 HAT+ | 15 CHF |
| SSD NVMe 256 Go (2230 ou 2242) | 25–35 CHF |
| ou : clé SSD USB 3 128–256 Go | 25–40 CHF |

Remarque : le SSD demande du courant en plus. Avec un SSD, une alimentation **5 V / 5 A** est d'autant plus importante.
