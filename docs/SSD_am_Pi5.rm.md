# MoveEye – SSD empè da la carta da memoria (Raspberry Pi 5)

Ina carta da memoria vegn consumada tras il scriver permanent da registraziuns. Tar interrupziuns dal current po ella er vegnir donnegiada.
In SSD dura bler pli ditg ed è pli svelt.

## Varianta A – mo las registraziuns sin SSD / USB (simpel, a partir da la versiun 2.48.0)

1. Colliar il SSD:
   - tras in **stick SSD USB** u ina chascha USB cun SSD (vi dal port USB 3 blau),
   - u tras in **HAT M.2** (p. ex. «Raspberry Pi M.2 HAT+») cun in SSD NVMe.
2. Raspberry Pi OS montescha la disc per il solit sez sut `/media/<utilisader>/<num>`.
3. En MoveEye: **Parameters → Registraziun → «Memorisar las registraziuns sin»** tscherner la disc.
   Las registraziuns existentas vegnan spustadas.
4. Sche la disc manca tar in start, prenda MoveEye provisoricamain puspè la carta da memoria.
   La 🩺 autodiagnosa mussa quai en cotschen.

Il sistem sez resta sin la carta da memoria. Damai ch'i vegn lura bunamain mo pli legì, dura ella bler pli ditg.

## Varianta B – l'entir Pi dal SSD (il pli robust)

1. Montar il HAT M.2+ cun il SSD NVMe (suandar l'instrucziun dal HAT).
2. Sin il Pi: avrir **Accessoris → SD Card Copier**. Copiar da la carta da memoria sin il SSD.
3. Fixar la successiun da start sin NVMe: `sudo raspi-config` → *Advanced Options* → *Boot Order* → *NVMe/USB Boot*.
4. Stizzar, prender ora la carta da memoria, envidar. Il Pi cumenza dal SSD.

## Cussegl da cumprar (pretschs var, 2026)

| Part | pretsch var |
|------|-----------|
| Raspberry Pi M.2 HAT+ | CHF 15 |
| SSD NVMe 256 GB (2230 u 2242) | CHF 25–35 |
| u: stick SSD USB 3 128–256 GB | CHF 25–40 |

Remartga: il SSD dovra supplementarmain current. Cun in SSD è in alimentader cun **5 V / 5 A** tant pli impurtant.
