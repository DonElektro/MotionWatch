# MoveEye – SSD instead of memory card (Raspberry Pi 5)

A memory card wears out through the constant writing of recordings. It can also be damaged by power cuts.
An SSD lasts much longer and is faster.

## Variant A – only the recordings on SSD / USB (simple, from version 2.48.0)

1. Connect the SSD:
   - via a **USB SSD stick** or a USB case with an SSD (on the blue USB 3 port),
   - or via an **M.2 HAT** (e.g. «Raspberry Pi M.2 HAT+») with an NVMe SSD.
2. Raspberry Pi OS usually mounts the drive by itself under `/media/<user>/<name>`.
3. In MoveEye: **Settings → Recording → «Save recordings to»** choose the drive.
   The existing recordings are moved over.
4. If the drive is missing at a start, MoveEye temporarily uses the memory card again.
   The 🩺 self-diagnosis shows this in red.

The system itself stays on the memory card. But because it is then almost only read, it lasts much longer.

## Variant B – the whole Pi from the SSD (most robust)

1. Fit the M.2 HAT+ with the NVMe SSD (follow the instructions of the HAT).
2. On the Pi: open **Accessories → SD Card Copier**. Copy from the memory card to the SSD.
3. Set the boot order to NVMe: `sudo raspi-config` → *Advanced Options* → *Boot Order* → *NVMe/USB Boot*.
4. Switch off, remove the memory card, switch on. The Pi starts from the SSD.

## Shopping tip (approx. prices, 2026)

| Part | approx. price |
|------|-----------|
| Raspberry Pi M.2 HAT+ | CHF 15 |
| NVMe SSD 256 GB (2230 or 2242) | CHF 25–35 |
| or: USB 3 SSD stick 128–256 GB | CHF 25–40 |

Note: the SSD needs additional power. With an SSD a power supply with **5 V / 5 A** is all the more important.
