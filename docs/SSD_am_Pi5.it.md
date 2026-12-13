# MoveEye – SSD invece della scheda di memoria (Raspberry Pi 5)

Una scheda di memoria si consuma per la scrittura continua delle registrazioni. Può anche danneggiarsi con le interruzioni di corrente.
Un SSD dura molto di più ed è più veloce.

## Variante A – solo le registrazioni su SSD / USB (semplice, dalla versione 2.48.0)

1. Collegare l'SSD:
   - tramite una **chiavetta SSD USB** o un box USB con SSD (sulla porta USB 3 blu),
   - oppure tramite un **HAT M.2** (p. es. «Raspberry Pi M.2 HAT+») con un SSD NVMe.
2. Raspberry Pi OS monta di solito il disco da sé in `/media/<utente>/<nome>`.
3. In MoveEye: **Impostazioni → Registrazione → «Salva registrazioni su»** scegliere il disco.
   Le registrazioni esistenti vengono spostate.
4. Se il disco manca all'avvio, MoveEye usa provvisoriamente di nuovo la scheda di memoria.
   L'🩺 autodiagnosi lo mostra in rosso.

Il sistema stesso resta sulla scheda di memoria. Ma poiché lì viene quasi solo letto, dura molto di più.

## Variante B – tutto il Pi dall'SSD (il più robusto)

1. Montare l'HAT M.2+ con l'SSD NVMe (seguire le istruzioni dell'HAT).
2. Sul Pi: aprire **Accessori → SD Card Copier**. Copiare dalla scheda di memoria all'SSD.
3. Impostare l'ordine di avvio su NVMe: `sudo raspi-config` → *Advanced Options* → *Boot Order* → *NVMe/USB Boot*.
4. Spegnere, togliere la scheda di memoria, accendere. Il Pi parte dall'SSD.

## Consiglio d'acquisto (prezzi ca., 2026)

| Pezzo | prezzo ca. |
|------|-----------|
| Raspberry Pi M.2 HAT+ | CHF 15 |
| SSD NVMe 256 GB (2230 o 2242) | CHF 25–35 |
| oppure: chiavetta SSD USB 3 128–256 GB | CHF 25–40 |

Nota: l'SSD richiede corrente in più. Con un SSD un alimentatore da **5 V / 5 A** è ancora più importante.
