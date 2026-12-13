/* MoveEye für den Flipper Zero – Protokoll (siehe me_proto.h, flipper/PROTOKOLL.md). Reines C. */
#include "me_proto.h"

#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#define ME_FELDER_MAX 20

/* ---------------------------------------------------------------- kleine Helfer */

static void me_kopie(char* aus, size_t gr, const char* ein, size_t len) {
    if(!gr) return;
    me_ascii(aus, gr, ein, len);
}

static bool me_ist_leer(const char* s, size_t len) {
    return len == 0 || (len == 1 && s[0] == '-');
}

/* Ganze Zahl; «-» / leer / kaputt -> ME_UNBEKANNT */
static int32_t me_zahl(const char* s, size_t len) {
    if(me_ist_leer(s, len) || len > 11) return ME_UNBEKANNT;
    char t[12];
    memcpy(t, s, len);
    t[len] = 0;
    char* ende = NULL;
    long v = strtol(t, &ende, 10);
    if(ende == t || *ende) return ME_UNBEKANNT;
    if(v > 32767) v = 32767;
    if(v < -32767) v = -32767;
    return (int32_t)v;
}

static int32_t me_zahl_lang(const char* s, size_t len) {
    if(me_ist_leer(s, len) || len > 11) return -1;
    char t[12];
    memcpy(t, s, len);
    t[len] = 0;
    char* ende = NULL;
    long v = strtol(t, &ende, 10);
    if(ende == t || *ende || v < 0) return -1;
    if(v > 99999999L) v = 99999999L;
    return (int32_t)v;
}

/* Kommazahl mit Punkt (oder Komma) -> Zehntel, ohne float. «12.5» -> 125, «-3» -> -30 */
static int32_t me_zehntel(const char* s, size_t len) {
    if(me_ist_leer(s, len) || len > 10) return ME_UNBEKANNT;
    size_t i = 0;
    bool neg = false;
    if(s[0] == '-' || s[0] == '+') {
        neg = s[0] == '-';
        i = 1;
    }
    int32_t ganz = 0, zehn = 0;
    bool ziffer = false, punkt = false, nach = false;
    for(; i < len; i++) {
        char c = s[i];
        if(c >= '0' && c <= '9') {
            ziffer = true;
            if(!punkt) {
                ganz = ganz * 10 + (c - '0');
                if(ganz > 3000) return ME_UNBEKANNT;
            } else if(!nach) {
                zehn = c - '0';
                nach = true;
            }
        } else if((c == '.' || c == ',') && !punkt) {
            punkt = true;
        } else {
            return ME_UNBEKANNT;
        }
    }
    if(!ziffer) return ME_UNBEKANNT;
    int32_t v = ganz * 10 + zehn;
    return neg ? -v : v;
}

static int8_t me_bit(const char* s, size_t len) {
    if(len == 1 && s[0] == '1') return 1;
    if(len == 1 && s[0] == '0') return 0;
    return -1;
}

static bool me_gleich(const char* s, size_t len, const char* wort) {
    size_t n = strlen(wort);
    return n == len && memcmp(s, wort, n) == 0;
}

static MeArt me_art(const char* s, size_t len) {
    if(me_ist_leer(s, len)) return MeArtKeine;
    if(me_gleich(s, len, "tier")) return MeArtTier;
    if(me_gleich(s, len, "mensch")) return MeArtMensch;
    return MeArtAndere;
}

static MeModus me_modus(const char* s, size_t len) {
    if(me_gleich(s, len, "aus")) return MeModusAus;
    if(me_gleich(s, len, "wach")) return MeModusWach;
    if(me_gleich(s, len, "voll")) return MeModusVoll;
    return MeModusUnbekannt;
}

/* ---------------------------------------------------------------- Anzeige-Hilfen */

void me_ascii(char* aus, size_t gr, const char* ein, size_t len) {
    if(!gr) return;
    size_t o = 0;
    const unsigned char* e = (const unsigned char*)ein;
    for(size_t i = 0; i < len && e[i]; i++) {
        unsigned char c = e[i];
        const char* ers = NULL;
        char eins[2] = {0, 0};
        if(c < 0x80) {
            eins[0] = (c < 0x20 || c == '|' || c == 0x7f) ? ' ' : (char)c;
            ers = eins;
        } else if(c == 0xC3 && i + 1 < len) {
            unsigned char d = e[++i];
            switch(d) {
            case 0xA4: ers = "ae"; break; /* ä */
            case 0xB6: ers = "oe"; break; /* ö */
            case 0xBC: ers = "ue"; break; /* ü */
            case 0x84: ers = "Ae"; break; /* Ä */
            case 0x96: ers = "Oe"; break; /* Ö */
            case 0x9C: ers = "Ue"; break; /* Ü */
            case 0x9F: ers = "ss"; break; /* ß */
            case 0xA0: case 0xA1: case 0xA2: ers = "a"; break; /* à á â */
            case 0xA7: ers = "c"; break; /* ç */
            case 0xA8: case 0xA9: case 0xAA: case 0xAB: ers = "e"; break; /* è é ê ë */
            case 0xAC: case 0xAD: case 0xAE: case 0xAF: ers = "i"; break; /* ì í î ï */
            case 0xB2: case 0xB3: case 0xB4: ers = "o"; break; /* ò ó ô */
            case 0xB9: case 0xBA: case 0xBB: ers = "u"; break; /* ù ú û */
            case 0x80: case 0x81: case 0x82: ers = "A"; break;
            case 0x88: case 0x89: case 0x8A: ers = "E"; break;
            default: ers = "?"; break;
            }
        } else if(c == 0xC2 && i + 1 < len && e[i + 1] == 0xB0) {
            i++; /* ° fällt weg (die Anzeige zeichnet ihn selbst) */
            continue;
        } else if(c >= 0xC0) {
            /* anderes Zeichen aus mehreren Bytes: überspringen, ein «?» */
            size_t extra = c >= 0xF0 ? 3 : c >= 0xE0 ? 2 : 1;
            while(extra-- && i + 1 < len && (e[i + 1] & 0xC0) == 0x80) i++;
            ers = "?";
        } else {
            continue; /* einzelnes Folgebyte: kaputt, weg */
        }
        size_t n = strlen(ers);
        if(o + n >= gr) break;
        memcpy(aus + o, ers, n);
        o += n;
    }
    aus[o] = 0;
}

const char* me_modus_text(MeModus m) {
    switch(m) {
    case MeModusAus: return "Aus";
    case MeModusWach: return "Wachsam";
    case MeModusVoll: return "Voll";
    default: return "?";
    }
}

const char* me_modus_wort(MeModus m) {
    switch(m) {
    case MeModusAus: return "aus";
    case MeModusWach: return "wach";
    case MeModusVoll: return "voll";
    default: return "";
    }
}

const char* me_art_text(MeArt a) {
    switch(a) {
    case MeArtTier: return "Tier";
    case MeArtMensch: return "Mensch";
    case MeArtAndere: return "Etwas";
    default: return "-";
    }
}

void me_vor_text(char* aus, size_t gr, int32_t s) {
    if(s < 0)
        snprintf(aus, gr, "-");
    else if(s < 10)
        snprintf(aus, gr, "gerade eben");
    else if(s < 60)
        snprintf(aus, gr, "vor %ld Sek.", (long)s);
    else if(s < 3600)
        snprintf(aus, gr, "vor %ld Min.", (long)(s / 60));
    else if(s < 48L * 3600)
        snprintf(aus, gr, "vor %ld Std.", (long)(s / 3600));
    else
        snprintf(aus, gr, "vor %ld Tg.", (long)(s / 86400));
}

void me_zehntel_text(char* aus, size_t gr, int32_t z) {
    if(z == ME_UNBEKANNT) {
        snprintf(aus, gr, "-");
        return;
    }
    bool neg = z < 0;
    int32_t a = neg ? -z : z;
    if(a % 10)
        snprintf(aus, gr, "%s%ld.%ld", neg ? "-" : "", (long)(a / 10), (long)(a % 10));
    else
        snprintf(aus, gr, "%s%ld", neg ? "-" : "", (long)(a / 10));
}

/* ---------------------------------------------------------------- Zeilen lesen */

void me_daten_init(MeDaten* d) {
    memset(d, 0, sizeof(*d));
    d->cf_status_s = ME_CF_STATUS_S_STD;
    d->cf_alarm_ms = ME_CF_ALARM_MS_STD;
    d->st.akku = ME_UNBEKANNT;
    d->st.laedt = -1;
    d->st.solar_dw = ME_UNBEKANNT;
    d->st.temp_dc = ME_UNBEKANNT;
    d->st.co_ppm = ME_UNBEKANNT;
    d->st.aufn = d->st.gaeste = d->st.licht = -1;
    d->st.letzte_vor_s = -1;
}

typedef struct {
    const char* p[ME_FELDER_MAX];
    size_t n[ME_FELDER_MAX];
    size_t anz;
} MeFelder;

static void me_teilen(const char* z, size_t len, MeFelder* f) {
    f->anz = 0;
    size_t start = 0;
    for(size_t i = 0; i <= len; i++) {
        if(i == len || z[i] == '|') {
            if(f->anz < ME_FELDER_MAX) {
                f->p[f->anz] = z + start;
                f->n[f->anz] = i - start;
                f->anz++;
            }
            start = i + 1;
        }
    }
}

#define FELD(k) f.p[k], f.n[k]

static void me_lies_st(MeDaten* d, const MeFelder* fp) {
    MeFelder f = *fp;
    MeStatus* st = &d->st;
    /* fehlende Felder am Ende (ältere MoveEye) = unbekannt */
    while(f.anz < 15) {
        f.p[f.anz] = "-";
        f.n[f.anz] = 1;
        f.anz++;
    }
    st->gueltig = true;
    st->modus = me_modus(FELD(1));
    me_kopie(st->modus_roh, sizeof(st->modus_roh), FELD(1));
    int32_t akku = me_zahl(FELD(2));
    st->akku = (akku != ME_UNBEKANNT && (akku < 0 || akku > 100)) ? ME_UNBEKANNT : (int16_t)akku;
    st->laedt = me_bit(FELD(3));
    st->solar_dw = (int16_t)me_zehntel(FELD(4));
    st->temp_dc = (int16_t)me_zehntel(FELD(5));
    st->co_ppm = (int16_t)me_zahl(FELD(6));
    if(me_ist_leer(FELD(7)))
        st->wetter[0] = 0;
    else
        me_kopie(st->wetter, sizeof(st->wetter), FELD(7));
    if(me_ist_leer(FELD(8)))
        st->stoerungen[0] = 0;
    else
        me_kopie(st->stoerungen, sizeof(st->stoerungen), FELD(8));
    st->aufn = me_bit(FELD(9));
    st->gaeste = me_bit(FELD(10));
    st->licht = me_bit(FELD(11));
    st->letzte_art = me_art(FELD(12));
    if(me_ist_leer(FELD(13)))
        st->letzte_richtung[0] = 0;
    else
        me_kopie(st->letzte_richtung, sizeof(st->letzte_richtung), FELD(13));
    st->letzte_vor_s = me_zahl_lang(FELD(14));
}

MeZeile me_zeile_lesen(MeDaten* d, const char* z, size_t len) {
    if(!z) return MeZeileUnbekannt;
    while(len && (z[len - 1] == '\r' || z[len - 1] == '\n')) len--;
    if(len == 0 || len > ME_LINE_MAX) return MeZeileUnbekannt;
    MeFelder f;
    me_teilen(z, len, &f);

    if(me_gleich(FELD(0), "ST")) {
        if(f.anz < 2) return MeZeileUnbekannt;
        me_lies_st(d, &f);
        return MeZeileST;
    }
    if(me_gleich(FELD(0), "AL")) {
        if(f.anz < 2 || f.n[1] == 0) return MeZeileUnbekannt;
        MeAlarm* a = &d->al;
        memset(a, 0, sizeof(*a));
        me_kopie(a->id, sizeof(a->id), FELD(1));
        a->art = f.anz > 2 ? me_art(FELD(2)) : MeArtAndere;
        if(f.anz > 3 && !me_ist_leer(FELD(3))) me_kopie(a->richtung, sizeof(a->richtung), FELD(3));
        if(f.anz > 4 && !me_ist_leer(FELD(4))) me_kopie(a->text, sizeof(a->text), FELD(4));
        /* der Alarm ist auch die «letzte Meldung» auf der Startseite */
        d->st.letzte_art = a->art;
        memcpy(d->st.letzte_richtung, a->richtung, sizeof(d->st.letzte_richtung));
        d->st.letzte_richtung[sizeof(d->st.letzte_richtung) - 1] = 0;
        d->st.letzte_vor_s = 0;
        return MeZeileAL;
    }
    if(me_gleich(FELD(0), "CF")) {
        if(f.anz > 1) {
            int32_t s = me_zahl(FELD(1));
            if(s != ME_UNBEKANNT && s >= 1 && s <= 600) d->cf_status_s = (uint16_t)s;
        }
        if(f.anz > 2) {
            int32_t ms = me_zahl(FELD(2));
            if(ms != ME_UNBEKANNT && ms >= 100 && ms <= 30000) d->cf_alarm_ms = (uint16_t)ms;
        }
        return MeZeileCF;
    }
    if(me_gleich(FELD(0), "DIRS")) {
        d->dirs_n = 0;
        if(f.anz > 1) {
            /* Namen durch Komma im 2. Feld (weitere Felder werden ignoriert) */
            const char* s = f.p[1];
            size_t n = f.n[1], start = 0;
            for(size_t i = 0; i <= n && d->dirs_n < ME_DIRS_MAX; i++) {
                if(i == n || s[i] == ',') {
                    size_t l = i - start;
                    while(l && s[start] == ' ') {
                        start++;
                        l--;
                    }
                    while(l && s[start + l - 1] == ' ') l--;
                    if(l) {
                        me_kopie(d->dirs[d->dirs_n], ME_DIR_LEN, s + start, l);
                        if(d->dirs[d->dirs_n][0]) d->dirs_n++;
                    }
                    start = i + 1;
                }
            }
        }
        return MeZeileDIRS;
    }
    if(me_gleich(FELD(0), "RF")) {
        /* Funk-Klingeln (Paket 2): RF|LEARN|name, RF|STOP, RF|SEND|id, RF|DEL|id, RF|NAME|id|name, RF|LIST */
        MeRfBefehl* b = &d->rf;
        memset(b, 0, sizeof(*b));
        if(f.anz < 2) return MeZeileUnbekannt;
        if(me_gleich(FELD(1), "LEARN")) {
            b->art = MeRfLearn;
            if(f.anz > 2 && !me_ist_leer(FELD(2))) me_kopie(b->name, sizeof(b->name), FELD(2));
            return MeZeileRF;
        }
        if(me_gleich(FELD(1), "STOP")) {
            b->art = MeRfStop;
            return MeZeileRF;
        }
        if(me_gleich(FELD(1), "LIST")) {
            b->art = MeRfList;
            return MeZeileRF;
        }
        MeRfArt art = me_gleich(FELD(1), "SEND") ? MeRfSend :
                      me_gleich(FELD(1), "DEL")  ? MeRfDel :
                      me_gleich(FELD(1), "NAME") ? MeRfName :
                                                   MeRfNichts;
        if(art == MeRfNichts || f.anz < 3 || f.n[2] >= ME_RF_ID_LEN) return MeZeileUnbekannt;
        memcpy(b->id, f.p[2], f.n[2]);
        b->id[f.n[2]] = 0;
        if(!me_rf_id_ok(b->id)) {
            memset(b, 0, sizeof(*b));
            return MeZeileUnbekannt; /* nie einen fremden Dateinamen annehmen */
        }
        if(art == MeRfName) {
            if(f.anz < 4 || me_ist_leer(FELD(3))) {
                memset(b, 0, sizeof(*b));
                return MeZeileUnbekannt;
            }
            me_kopie(b->name, sizeof(b->name), FELD(3));
        }
        b->art = art;
        return MeZeileRF;
    }
    if(me_gleich(FELD(0), "PING")) return MeZeilePING;
    if(me_gleich(FELD(0), "PONG")) return MeZeilePONG;
    if(me_gleich(FELD(0), "OK")) {
        d->ok_id[0] = 0;
        if(f.anz > 1) me_kopie(d->ok_id, sizeof(d->ok_id), FELD(1));
        return MeZeileOK;
    }
    return MeZeileUnbekannt;
}

/* ---------------------------------------------------------------- Zeilenpuffer */

void me_puffer_init(MePuffer* p) {
    memset(p, 0, sizeof(*p));
}

size_t me_puffer_feed(MePuffer* p, const uint8_t* daten, size_t n) {
    size_t genommen = 0;
    for(size_t i = 0; i < n; i++) {
        char c = (char)daten[i];
        if(p->verwerfen) {
            if(c == '\n') p->verwerfen = false;
            genommen++;
            continue;
        }
        if(p->len >= sizeof(p->buf)) {
            /* Puffer voll: liegt eine ganze Zeile drin, zuerst abholen lassen (me_puffer_zeile) */
            if(memchr(p->buf, '\n', p->len)) return genommen;
            /* ohne «\n»: alles weg, Rest der Zeile verwerfen */
            p->len = 0;
            p->verwerfen = (c != '\n');
            genommen++;
            continue;
        }
        p->buf[p->len++] = c;
        genommen++;
    }
    return genommen;
}

int me_puffer_zeile(MePuffer* p, char* aus, size_t aus_gr) {
    for(;;) {
        size_t i;
        for(i = 0; i < p->len; i++)
            if(p->buf[i] == '\n') break;
        if(i == p->len) {
            /* keine ganze Zeile; schon zu lang? dann verwerfen */
            if(p->len > ME_LINE_MAX + 1) {
                p->len = 0;
                p->verwerfen = true;
            }
            return -1;
        }
        size_t l = i;
        bool zu_lang = l > ME_LINE_MAX + 1 || l + 1 > aus_gr;
        if(!zu_lang) {
            memcpy(aus, p->buf, l);
            aus[l] = 0;
            if(l && aus[l - 1] == '\r') aus[--l] = 0;
        }
        memmove(p->buf, p->buf + i + 1, p->len - i - 1);
        p->len -= i + 1;
        if(!zu_lang && l <= ME_LINE_MAX) return (int)l;
        /* zu lange Zeile überspringen, nächste suchen */
    }
}

/* ---------------------------------------------------------------- Zeilen bauen */

static size_t me_fertig(int n, size_t gr) {
    if(n < 0 || (size_t)n >= gr || (size_t)n > ME_LINE_MAX + 1) return 0;
    return (size_t)n;
}

/* Text für ein Feld: ohne «|», «\n», nur ASCII */
static void me_feld(char* aus, size_t gr, const char* s) {
    me_ascii(aus, gr, s ? s : "", s ? strlen(s) : 0);
}

size_t me_baue_hi(char* aus, size_t gr) {
    return me_fertig(snprintf(aus, gr, "HI|%s\n", ME_APP_VERSION), gr);
}

size_t me_baue_mode(char* aus, size_t gr, MeModus m) {
    if(m == MeModusUnbekannt) return 0;
    return me_fertig(snprintf(aus, gr, "CMD|MODE|%s\n", me_modus_wort(m)), gr);
}

size_t me_baue_licht(char* aus, size_t gr) {
    return me_fertig(snprintf(aus, gr, "CMD|LICHT\n"), gr);
}

size_t me_baue_gaeste(char* aus, size_t gr) {
    return me_fertig(snprintf(aus, gr, "CMD|GAESTE\n"), gr);
}

size_t me_baue_kopf(char* aus, size_t gr, int dx, int dy) {
    if(dx < -1) dx = -1;
    if(dx > 1) dx = 1;
    if(dy < -1) dy = -1;
    if(dy > 1) dy = 1;
    if(!dx && !dy) return 0;
    return me_fertig(snprintf(aus, gr, "CMD|KOPF|%d|%d\n", dx, dy), gr);
}

size_t me_baue_ziel(char* aus, size_t gr, const char* name) {
    char n[ME_DIR_LEN];
    me_feld(n, sizeof(n), name);
    if(!n[0]) return 0;
    return me_fertig(snprintf(aus, gr, "CMD|ZIEL|%s\n", n), gr);
}

size_t me_baue_get(char* aus, size_t gr) {
    return me_fertig(snprintf(aus, gr, "GET\n"), gr);
}

size_t me_baue_ok(char* aus, size_t gr, const char* id) {
    char n[16];
    me_feld(n, sizeof(n), id);
    if(!n[0]) return 0;
    return me_fertig(snprintf(aus, gr, "OK|%s\n", n), gr);
}

size_t me_baue_ping(char* aus, size_t gr) {
    return me_fertig(snprintf(aus, gr, "PING\n"), gr);
}

size_t me_baue_pong(char* aus, size_t gr) {
    return me_fertig(snprintf(aus, gr, "PONG\n"), gr);
}


/* ---------------------------------------------------------------- Funk-Klingeln (Paket 2) */

size_t me_baue_rf_listen(char* aus, size_t gr, uint32_t freq) {
    return me_fertig(snprintf(aus, gr, "RF|LISTEN|%lu\n", (unsigned long)freq), gr);
}

size_t me_baue_rf_learned(char* aus, size_t gr, const MeKlingel* k) {
    char n[ME_RF_NAME_LEN], p[ME_RF_PROTO_LEN];
    me_feld(n, sizeof(n), k->name);
    me_feld(p, sizeof(p), k->proto);
    return me_fertig(
        snprintf(aus, gr, "RF|LEARNED|%s|%s|%lu|%s\n", k->id, n[0] ? n : "-", (unsigned long)k->freq, p[0] ? p : "-"), gr);
}

size_t me_baue_rf_kl(char* aus, size_t gr, const MeKlingel* k) {
    char n[ME_RF_NAME_LEN], p[ME_RF_PROTO_LEN];
    me_feld(n, sizeof(n), k->name);
    me_feld(p, sizeof(p), k->proto);
    return me_fertig(
        snprintf(aus, gr, "RF|KL|%s|%s|%lu|%s\n", k->id, n[0] ? n : "-", (unsigned long)k->freq, p[0] ? p : "-"), gr);
}

size_t me_baue_rf_end(char* aus, size_t gr, unsigned n) {
    return me_fertig(snprintf(aus, gr, "RF|END|%u\n", n), gr);
}

size_t me_baue_rf_err(char* aus, size_t gr, MeRfErr e, const char* detail) {
    char t[ME_RF_PROTO_LEN];
    me_feld(t, sizeof(t), detail);
    return me_fertig(snprintf(aus, gr, "RF|ERR|%s|%s\n", me_rf_err_wort(e), t[0] ? t : "-"), gr);
}

size_t me_baue_rf_sent(char* aus, size_t gr, const char* id) {
    if(!me_rf_id_ok(id)) return 0;
    return me_fertig(snprintf(aus, gr, "RF|SENT|%s\n", id), gr);
}

void me_rf_init(MeKlingeln* kl) {
    memset(kl, 0, sizeof(*kl));
}

bool me_rf_id_ok(const char* id) {
    if(!id || id[0] != 'k') return false;
    size_t n = strlen(id);
    if(n < 2 || n > 4) return false;
    if(id[1] == '0') return false;
    for(size_t i = 1; i < n; i++)
        if(id[i] < '0' || id[i] > '9') return false;
    return true;
}

static int me_rf_nummer(const char* id) {
    return me_rf_id_ok(id) ? atoi(id + 1) : -1;
}

int me_rf_finden(const MeKlingeln* kl, const char* id) {
    if(!id) return -1;
    for(uint8_t i = 0; i < kl->n; i++)
        if(strcmp(kl->k[i].id, id) == 0) return i;
    return -1;
}

bool me_rf_neue_id(const MeKlingeln* kl, char* aus, size_t gr) {
    if(kl->n >= ME_RF_MAX) return false;
    for(unsigned nr = 1; nr <= 999; nr++) {
        char id[ME_RF_ID_LEN];
        snprintf(id, sizeof(id), "k%u", nr % 1000u);
        if(me_rf_finden(kl, id) < 0) {
            snprintf(aus, gr, "%s", id);
            return true;
        }
    }
    return false;
}

void me_rf_std_name(const MeKlingeln* kl, char* aus, size_t gr) {
    for(unsigned nr = kl->n + 1u; nr < kl->n + 2u + ME_RF_MAX; nr++) {
        snprintf(aus, gr, "Klingel %u", nr % 100u);
        bool frei = true;
        for(uint8_t i = 0; i < kl->n; i++)
            if(strcmp(kl->k[i].name, aus) == 0) frei = false;
        if(frei) return;
    }
}

bool me_rf_dazu(MeKlingeln* kl, const char* id, const char* name, uint32_t freq, const char* proto) {
    if(!me_rf_id_ok(id)) return false;
    char n[ME_RF_NAME_LEN] = "";
    if(name) me_feld(n, sizeof(n), name);
    size_t l = strlen(n);
    while(l && n[l - 1] == ' ') n[--l] = 0;
    if(strcmp(n, "-") == 0) n[0] = 0;
    int i = me_rf_finden(kl, id);
    if(!n[0]) {
        if(i >= 0)
            memcpy(n, kl->k[i].name, sizeof(n)); /* ersetzen ohne Namen: alter Name bleibt */
        else
            me_rf_std_name(kl, n, sizeof(n));
    }
    if(i < 0) {
        if(kl->n >= ME_RF_MAX) return false;
        /* sortiert nach Nummer einfügen */
        int nr = me_rf_nummer(id);
        i = kl->n;
        while(i > 0 && me_rf_nummer(kl->k[i - 1].id) > nr) {
            kl->k[i] = kl->k[i - 1];
            i--;
        }
        kl->n++;
    }
    MeKlingel* k = &kl->k[i];
    memset(k, 0, sizeof(*k));
    snprintf(k->id, sizeof(k->id), "%s", id);
    memcpy(k->name, n, sizeof(n));
    k->freq = freq;
    me_feld(k->proto, sizeof(k->proto), proto);
    return true;
}

bool me_rf_weg(MeKlingeln* kl, const char* id) {
    int i = me_rf_finden(kl, id);
    if(i < 0) return false;
    for(uint8_t j = (uint8_t)i; j + 1 < kl->n; j++) kl->k[j] = kl->k[j + 1];
    kl->n--;
    memset(&kl->k[kl->n], 0, sizeof(kl->k[0]));
    return true;
}

bool me_rf_umbenennen(MeKlingeln* kl, const char* id, const char* name) {
    int i = me_rf_finden(kl, id);
    if(i < 0 || !name) return false;
    char n[ME_RF_NAME_LEN];
    me_feld(n, sizeof(n), name);
    size_t l = strlen(n);
    while(l && n[l - 1] == ' ') n[--l] = 0;
    if(!n[0]) return false;
    memcpy(kl->k[i].name, n, sizeof(n));
    return true;
}

MeRfErr me_rf_pruefen(bool statisch, bool senden, bool region) {
    if(!statisch) return MeRfErrRolling;
    if(!senden) return MeRfErrNoSend;
    if(!region) return MeRfErrRegion;
    return MeRfOk;
}

const char* me_rf_err_wort(MeRfErr e) {
    switch(e) {
    case MeRfOk: return "ok";
    case MeRfErrRolling: return "rolling";
    case MeRfErrNoSend: return "nosend";
    case MeRfErrRegion: return "region";
    case MeRfErrTimeout: return "timeout";
    case MeRfErrUnbekannt: return "unknown";
    case MeRfErrVoll: return "full";
    case MeRfErrSd: return "sd";
    case MeRfErrBusy: return "busy";
    case MeRfErrTx: return "tx";
    case MeRfErrStop: return "stop";
    default: return "error";
    }
}

const char* me_rf_err_text(MeRfErr e) {
    switch(e) {
    case MeRfOk: return "OK";
    case MeRfErrRolling: return "Rolling-Code";
    case MeRfErrNoSend: return "Protokoll nicht sendbar";
    case MeRfErrRegion: return "Frequenz nicht erlaubt";
    case MeRfErrTimeout: return "Nichts gehoert";
    case MeRfErrUnbekannt: return "Klingel unbekannt";
    case MeRfErrVoll: return "Schon 32 Klingeln";
    case MeRfErrSd: return "SD-Karte: Fehler";
    case MeRfErrBusy: return "Funk belegt";
    case MeRfErrTx: return "Senden ging nicht";
    case MeRfErrStop: return "Abgebrochen";
    default: return "Fehler";
    }
}

void me_rf_freq_text(char* aus, size_t gr, uint32_t hz) {
    unsigned long khz = (unsigned long)((hz + 5000UL) / 10000UL); /* in 10 kHz */
    snprintf(aus, gr, "%lu.%02lu MHz", khz / 100UL, khz % 100UL);
}
