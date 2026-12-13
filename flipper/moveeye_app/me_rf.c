/* MoveEye für den Flipper Zero – Funk-Klingeln (siehe me_rf.h). Nur Firmware-API, die Region gilt immer. */
#include "me_rf.h"

#include <furi_hal.h>
#include <furi_hal_region.h>
#include <storage/storage.h>
#include <flipper_format/flipper_format.h>
#include <lib/subghz/devices/devices.h>
#include <lib/subghz/devices/cc1101_int/cc1101_int_interconnect.h>
#include <lib/subghz/environment.h>
#include <lib/subghz/receiver.h>
#include <lib/subghz/transmitter.h>
#include <lib/subghz/subghz_worker.h>
#include <lib/subghz/subghz_protocol_registry.h>

#define TAG "MoveEyeRF"

#define ME_RF_HOP_MS  1500 /* so lange pro Frequenz beim Anlernen */
#define ME_RF_TX_MS   5000 /* höchstens so lange senden */
#define ME_RF_GLEICH_MS 3000 /* derselbe Code zweimal innert dieser Zeit = Treffer (gegen Störungen) */

/* Anlernen: die üblichen Frequenzen für Funk-Klingeln, beide in den EU-Bändern (433.05–434.79 / 868.15–868.55 MHz) */
static const uint32_t me_rf_hops[] = {433920000UL, 868350000UL};
#define ME_RF_HOPS (sizeof(me_rf_hops) / sizeof(me_rf_hops[0]))

struct MeRf {
    const SubGhzDevice* dev;
    SubGhzEnvironment* env;
    SubGhzReceiver* rx;
    SubGhzWorker* worker;
    Storage* storage;
    bool lernt;
    bool begonnen; /* subghz_devices_begin aufgerufen */
    uint8_t hop;
    uint32_t t_hop;
    MeRfTrefferCb cb;
    void* ctx;
    /* aus dem Empfänger-Faden */
    SubGhzProtocolDecoderBase* volatile treffer;
    SubGhzProtocolDecoderBase* letzt;
    uint8_t letzt_hash;
    uint32_t letzt_t;
};

static uint32_t me_rf_ms(uint32_t seit) {
    return (furi_get_tick() - seit) * 1000 / furi_kernel_get_tick_frequency();
}

static void me_rf_pfad(char* aus, size_t gr, const char* id) {
    snprintf(aus, gr, "%s/%s.sub", ME_RF_ORDNER, id);
}

MeRf* me_rf_neu(void) {
    MeRf* rf = malloc(sizeof(MeRf));
    memset(rf, 0, sizeof(MeRf));
    subghz_devices_init();
    rf->dev = subghz_devices_get_by_name(SUBGHZ_DEVICE_CC1101_INT_NAME);
    rf->env = subghz_environment_alloc();
    subghz_environment_set_protocol_registry(rf->env, (void*)&subghz_protocol_registry);
    rf->storage = furi_record_open(RECORD_STORAGE);
    return rf;
}

static void me_rf_ende(MeRf* rf) {
    if(rf->begonnen) {
        subghz_devices_sleep(rf->dev);
        subghz_devices_end(rf->dev);
        rf->begonnen = false;
    }
}

void me_rf_frei(MeRf* rf) {
    if(!rf) return;
    me_rf_lernen_stop(rf);
    me_rf_ende(rf);
    subghz_environment_free(rf->env);
    subghz_devices_deinit();
    furi_record_close(RECORD_STORAGE);
    free(rf);
}

/* ---------------------------------------------------------------- Liste von der SD-Karte */

static bool me_rf_datei_lesen(MeRf* rf, const char* id, MeKlingel* k) {
    char pfad[96];
    me_rf_pfad(pfad, sizeof(pfad), id);
    FlipperFormat* ff = flipper_format_file_alloc(rf->storage);
    FuriString* s = furi_string_alloc();
    bool ok = false;
    uint32_t freq = 0;
    do {
        if(!flipper_format_file_open_existing(ff, pfad)) break;
        if(!flipper_format_read_uint32(ff, "Frequency", &freq, 1)) break;
        if(!flipper_format_rewind(ff) || !flipper_format_read_string(ff, "Protocol", s)) break;
        memset(k, 0, sizeof(*k));
        strlcpy(k->id, id, sizeof(k->id));
        k->freq = freq;
        strlcpy(k->proto, furi_string_get_cstr(s), sizeof(k->proto));
        if(flipper_format_rewind(ff) && flipper_format_read_string(ff, "Name", s))
            strlcpy(k->name, furi_string_get_cstr(s), sizeof(k->name));
        ok = true;
    } while(false);
    furi_string_free(s);
    flipper_format_free(ff);
    return ok;
}

void me_rf_laden(MeRf* rf, MeKlingeln* kl) {
    me_rf_init(kl);
    storage_simply_mkdir(rf->storage, EXT_PATH("apps_data/moveeye"));
    storage_simply_mkdir(rf->storage, ME_RF_ORDNER);
    File* dir = storage_file_alloc(rf->storage);
    if(storage_dir_open(dir, ME_RF_ORDNER)) {
        FileInfo fi;
        char name[32];
        while(storage_dir_read(dir, &fi, name, sizeof(name))) {
            if(file_info_is_dir(&fi)) continue;
            size_t n = strlen(name);
            if(n < 6 || strcmp(name + n - 4, ".sub") != 0) continue;
            name[n - 4] = 0;
            if(!me_rf_id_ok(name)) continue;
            MeKlingel k;
            if(me_rf_datei_lesen(rf, name, &k)) me_rf_dazu(kl, k.id, k.name, k.freq, k.proto);
        }
    }
    storage_dir_close(dir);
    storage_file_free(dir);
}

/* ---------------------------------------------------------------- Anlernen */

static void me_rf_rx_cb(SubGhzReceiver* receiver, SubGhzProtocolDecoderBase* db, void* ctx) {
    UNUSED(receiver);
    MeRf* rf = ctx;
    if(rf->treffer || !db) return;
    uint8_t h = subghz_protocol_decoder_base_get_hash_data(db);
    uint32_t jetzt = furi_get_tick();
    if(rf->letzt == db && rf->letzt_hash == h && me_rf_ms(rf->letzt_t) < ME_RF_GLEICH_MS) {
        rf->treffer = db;
        if(rf->cb) rf->cb(rf->ctx);
    } else {
        rf->letzt = db;
        rf->letzt_hash = h;
        rf->letzt_t = jetzt;
    }
}

static void me_rf_rx_an(MeRf* rf) {
    if(!rf->begonnen) {
        subghz_devices_begin(rf->dev);
        rf->begonnen = true;
    }
    subghz_devices_reset(rf->dev);
    subghz_devices_idle(rf->dev);
    subghz_devices_load_preset(rf->dev, FuriHalSubGhzPresetOok650Async, NULL);
    subghz_devices_set_frequency(rf->dev, me_rf_hops[rf->hop]);
    subghz_devices_flush_rx(rf->dev);
    subghz_devices_set_rx(rf->dev);
    subghz_receiver_reset(rf->rx);
    subghz_devices_start_async_rx(rf->dev, subghz_worker_rx_callback, rf->worker);
    subghz_worker_start(rf->worker);
    rf->t_hop = furi_get_tick();
}

static void me_rf_rx_aus(MeRf* rf) {
    if(rf->worker && subghz_worker_is_running(rf->worker)) {
        subghz_worker_stop(rf->worker);
        subghz_devices_stop_async_rx(rf->dev);
    }
    if(rf->begonnen) subghz_devices_idle(rf->dev);
}

bool me_rf_lernen_start(MeRf* rf, MeRfTrefferCb cb, void* ctx) {
    if(rf->lernt || !rf->dev) return false;
    rf->rx = subghz_receiver_alloc_init(rf->env);
    subghz_receiver_set_filter(rf->rx, SubGhzProtocolFlag_Decodable);
    subghz_receiver_set_rx_callback(rf->rx, me_rf_rx_cb, rf);
    rf->worker = subghz_worker_alloc();
    subghz_worker_set_overrun_callback(rf->worker, (SubGhzWorkerOverrunCallback)subghz_receiver_reset);
    subghz_worker_set_pair_callback(rf->worker, (SubGhzWorkerPairCallback)subghz_receiver_decode);
    subghz_worker_set_context(rf->worker, rf->rx);
    rf->cb = cb;
    rf->ctx = ctx;
    rf->treffer = NULL;
    rf->letzt = NULL;
    rf->hop = 0;
    rf->lernt = true;
    me_rf_rx_an(rf);
    return true;
}

/* Empfang aus, Empfänger bleibt (der Treffer zeigt noch auf einen Dekoder darin) */
static void me_rf_lernen_halt(MeRf* rf) {
    if(!rf->lernt) return;
    me_rf_rx_aus(rf);
    rf->lernt = false;
}

void me_rf_lernen_stop(MeRf* rf) {
    me_rf_lernen_halt(rf);
    if(rf->worker) {
        subghz_worker_free(rf->worker);
        rf->worker = NULL;
    }
    if(rf->rx) {
        subghz_receiver_free(rf->rx);
        rf->rx = NULL;
    }
    rf->treffer = NULL;
    me_rf_ende(rf);
}

bool me_rf_lernt(const MeRf* rf) {
    return rf->lernt;
}

uint32_t me_rf_lern_freq(const MeRf* rf) {
    return me_rf_hops[rf->hop];
}

bool me_rf_takt(MeRf* rf) {
    if(!rf->lernt || rf->treffer || me_rf_ms(rf->t_hop) < ME_RF_HOP_MS) return false;
    me_rf_rx_aus(rf);
    rf->hop = (uint8_t)((rf->hop + 1) % ME_RF_HOPS);
    rf->letzt = NULL;
    me_rf_rx_an(rf);
    return true;
}

static bool me_rf_region_ok(MeRf* rf, uint32_t freq) {
    return furi_hal_region_is_frequency_allowed(freq) && subghz_devices_is_frequency_valid(rf->dev, freq);
}

MeRfErr me_rf_treffer_speichern(MeRf* rf, MeKlingeln* kl, const char* name, MeKlingel* neu, char* detail, size_t gr) {
    SubGhzProtocolDecoderBase* db = rf->treffer;
    uint32_t freq = me_rf_hops[rf->hop];
    me_rf_lernen_halt(rf);
    if(gr) detail[0] = 0;
    MeRfErr e = MeRfErrTimeout;
    do {
        if(!db || !db->protocol) break;
        const SubGhzProtocol* p = db->protocol;
        if(gr) strlcpy(detail, p->name ? p->name : "?", gr);
        /* nur feste Codes: Rolling-Code (Dynamic) spielt die offizielle Firmware nicht ab */
        e = me_rf_pruefen(
            p->type == SubGhzProtocolTypeStatic, (p->flag & SubGhzProtocolFlag_Send) != 0, me_rf_region_ok(rf, freq));
        if(e != MeRfOk) break;
        char id[ME_RF_ID_LEN];
        if(!me_rf_neue_id(kl, id, sizeof(id))) {
            e = MeRfErrVoll;
            break;
        }
        char n[ME_RF_NAME_LEN];
        if(name && name[0])
            strlcpy(n, name, sizeof(n));
        else
            me_rf_std_name(kl, n, sizeof(n));
        char pfad[96];
        me_rf_pfad(pfad, sizeof(pfad), id);
        storage_simply_mkdir(rf->storage, EXT_PATH("apps_data/moveeye"));
        storage_simply_mkdir(rf->storage, ME_RF_ORDNER);
        FlipperFormat* ff = flipper_format_file_alloc(rf->storage);
        SubGhzRadioPreset preset = {.name = furi_string_alloc_set("AM650"), .frequency = freq, .data = NULL, .data_size = 0};
        e = MeRfErrSd;
        if(flipper_format_file_open_always(ff, pfad) &&
           subghz_protocol_decoder_base_serialize(db, ff, &preset) == SubGhzProtocolStatusOk &&
           me_rf_dazu(kl, id, n, freq, p->name)) {
            int i = me_rf_finden(kl, id);
            /* der Name (ASCII) als zusätzlicher Schlüssel; die Sub-GHz-App überliest ihn */
            if(i >= 0 && flipper_format_write_string_cstr(ff, "Name", kl->k[i].name)) {
                *neu = kl->k[i];
                e = MeRfOk;
            }
        }
        flipper_format_free(ff);
        furi_string_free(preset.name);
        if(e != MeRfOk) {
            me_rf_weg(kl, id);
            storage_simply_remove(rf->storage, pfad);
        }
    } while(false);
    me_rf_lernen_stop(rf);
    return e;
}

/* ---------------------------------------------------------------- Senden */

static bool me_rf_preset(const char* name, FuriHalSubGhzPreset* p) {
    static const struct {
        const char* n;
        FuriHalSubGhzPreset p;
    } t[] = {
        {"FuriHalSubGhzPresetOok270Async", FuriHalSubGhzPresetOok270Async},
        {"FuriHalSubGhzPresetOok650Async", FuriHalSubGhzPresetOok650Async},
        {"FuriHalSubGhzPreset2FSKDev238Async", FuriHalSubGhzPreset2FSKDev238Async},
        {"FuriHalSubGhzPreset2FSKDev476Async", FuriHalSubGhzPreset2FSKDev476Async},
    };
    for(size_t i = 0; i < sizeof(t) / sizeof(t[0]); i++)
        if(strcmp(name, t[i].n) == 0) {
            *p = t[i].p;
            return true;
        }
    return false; /* eigene Voreinstellungen (Custom) nimmt die App nicht */
}

MeRfErr me_rf_senden(MeRf* rf, const MeKlingel* k) {
    if(rf->lernt) return MeRfErrBusy;
    if(!k || !me_rf_id_ok(k->id)) return MeRfErrUnbekannt;
    char pfad[96];
    me_rf_pfad(pfad, sizeof(pfad), k->id);
    FlipperFormat* ff = flipper_format_file_alloc(rf->storage);
    FuriString* s = furi_string_alloc();
    SubGhzTransmitter* tx = NULL;
    MeRfErr e = MeRfErrSd;
    uint32_t freq = 0;
    FuriHalSubGhzPreset preset;
    do {
        if(!flipper_format_file_open_existing(ff, pfad)) break;
        if(!flipper_format_read_uint32(ff, "Frequency", &freq, 1)) break;
        if(!flipper_format_rewind(ff) || !flipper_format_read_string(ff, "Preset", s)) break;
        if(!me_rf_preset(furi_string_get_cstr(s), &preset)) {
            e = MeRfErrNoSend;
            break;
        }
        if(!flipper_format_rewind(ff) || !flipper_format_read_string(ff, "Protocol", s)) break;
        if(!me_rf_region_ok(rf, freq)) {
            e = MeRfErrRegion;
            break;
        }
        tx = subghz_transmitter_alloc_init(rf->env, furi_string_get_cstr(s));
        if(!tx) {
            e = MeRfErrNoSend;
            break;
        }
        const SubGhzProtocolEncoderBase* eb = subghz_transmitter_get_protocol_instance(tx);
        if(!eb || !eb->protocol || eb->protocol->type != SubGhzProtocolTypeStatic ||
           !(eb->protocol->flag & SubGhzProtocolFlag_Send)) {
            e = eb && eb->protocol && eb->protocol->type != SubGhzProtocolTypeStatic ? MeRfErrRolling : MeRfErrNoSend;
            break;
        }
        if(!flipper_format_rewind(ff) || subghz_transmitter_deserialize(tx, ff) != SubGhzProtocolStatusOk) break;
        if(!rf->begonnen) {
            subghz_devices_begin(rf->dev);
            rf->begonnen = true;
        }
        subghz_devices_reset(rf->dev);
        subghz_devices_idle(rf->dev);
        subghz_devices_load_preset(rf->dev, preset, NULL);
        subghz_devices_set_frequency(rf->dev, freq);
        /* die Firmware prüft die Region selbst: false = nicht erlaubt */
        if(!subghz_devices_set_tx(rf->dev)) {
            e = MeRfErrRegion;
            break;
        }
        if(!subghz_devices_start_async_tx(rf->dev, subghz_transmitter_yield, tx)) {
            e = MeRfErrRegion;
            break;
        }
        uint32_t t0 = furi_get_tick();
        while(!subghz_devices_is_async_complete_tx(rf->dev) && me_rf_ms(t0) < ME_RF_TX_MS) furi_delay_ms(10);
        subghz_devices_stop_async_tx(rf->dev);
        subghz_transmitter_stop(tx);
        e = MeRfOk;
    } while(false);
    if(rf->begonnen) subghz_devices_idle(rf->dev);
    me_rf_ende(rf);
    if(tx) subghz_transmitter_free(tx);
    furi_string_free(s);
    flipper_format_free(ff);
    if(e != MeRfOk) FURI_LOG_W(TAG, "%s: %s", k->id, me_rf_err_wort(e));
    return e;
}

bool me_rf_loeschen(MeRf* rf, const char* id) {
    if(!me_rf_id_ok(id)) return false;
    char pfad[96];
    me_rf_pfad(pfad, sizeof(pfad), id);
    return storage_simply_remove(rf->storage, pfad);
}

bool me_rf_name_speichern(MeRf* rf, const char* id, const char* name) {
    if(!me_rf_id_ok(id) || !name || !name[0]) return false;
    char pfad[96];
    me_rf_pfad(pfad, sizeof(pfad), id);
    FlipperFormat* ff = flipper_format_file_alloc(rf->storage);
    bool ok = flipper_format_file_open_existing(ff, pfad) && flipper_format_insert_or_update_string_cstr(ff, "Name", name);
    flipper_format_free(ff);
    return ok;
}
