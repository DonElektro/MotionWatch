/* MoveEye für den Flipper Zero – Funk-Klingeln (Paket 2, Besitzer 13.12.2026).
 *
 * Anlernen (Sub-GHz empfangen und dekodieren) und Senden einer Klingel nur über die Firmware-API (subghz_devices,
 * SubGhzReceiver, SubGhzTransmitter, Protokoll-Liste subghz_protocol_registry – alle mit «+» in api_symbols.csv 1.5.1).
 * Die Firmware setzt beim Senden die Bänder der Region durch (subghz_devices_set_tx / start_async_tx geben false zurück);
 * zusätzlich fragt die App furi_hal_region_is_frequency_allowed() vorher. Keine Umgehung.
 *
 * Nur feste Codes (SubGhzProtocolTypeStatic mit SubGhzProtocolFlag_Send): Rolling-Code wird erkannt und gemeldet.
 * Die Codes liegen als normale Sub-GHz-Schlüsseldateien in /ext/apps_data/moveeye/klingeln/<id>.sub (zusätzlicher
 * Schlüssel «Name») – die Firmware-App «Sub-GHz» kann sie auch öffnen.
 */
#pragma once

#include <furi.h>
#include "me_proto.h"

#ifdef __cplusplus
extern "C" {
#endif

#define ME_RF_ORDNER EXT_PATH("apps_data/moveeye/klingeln")

typedef struct MeRf MeRf;
typedef void (*MeRfTrefferCb)(void* ctx); /* läuft im Faden des Empfängers: nur ein Ereignis schicken */

MeRf* me_rf_neu(void);
void me_rf_frei(MeRf* rf);

/* alle Klingeln von der SD-Karte (Ordner wird angelegt) */
void me_rf_laden(MeRf* rf, MeKlingeln* kl);

/* Anlernen: hört abwechselnd auf 433.92 und 868.35 MHz (OOK); meldet einen dekodierten Code (zweimal gleich gehört) */
bool me_rf_lernen_start(MeRf* rf, MeRfTrefferCb cb, void* ctx);
void me_rf_lernen_stop(MeRf* rf);
bool me_rf_lernt(const MeRf* rf);
uint32_t me_rf_lern_freq(const MeRf* rf);
/* im Takt der App aufrufen: wechselt die Frequenz; gibt true zurück, wenn sie gewechselt hat */
bool me_rf_takt(MeRf* rf);
/* nach dem Treffer: hört auf, prüft (fester Code? sendbar? Region?) und speichert unter einer neuen Nummer.
 * detail = Name des Protokolls (auch bei Fehlern, z. B. «KeeLoq»). */
MeRfErr me_rf_treffer_speichern(MeRf* rf, MeKlingeln* kl, const char* name, MeKlingel* neu, char* detail, size_t gr);

/* läuten (wartet, bis gesendet ist, höchstens ein paar Sekunden) */
MeRfErr me_rf_senden(MeRf* rf, const MeKlingel* k);
bool me_rf_loeschen(MeRf* rf, const char* id);
bool me_rf_name_speichern(MeRf* rf, const char* id, const char* name);

#ifdef __cplusplus
}
#endif
