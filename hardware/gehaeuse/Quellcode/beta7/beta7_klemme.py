"""MoveEye Gehäuse v7 Beta-3 – Kammklemme 10 / 11, Flachdichtung 13 und Kragen im Deckel 02 mit engeren Ecken (Entwurf, NICHT gedruckt).

Grund: In v6 läuft die Schürze der Klemme an den Ecken 0,79 mm neben der Achse der 4 Schrauben (nötig 2,1 + Luft), und die
Einsatzlöcher brechen aus dem Kragen des Deckels (Eckradius 11). Beta-3: Kragen Radius 4, Schürze innen 4,4, aussen 6. Alle übrigen
Masse wie v6 (v6_entwurf: _plate_base, part_closure_b, part_gasket, _port_local), der TPU-Streifen 12 bleibt das v6-Teil.
Lokal: Mitte Öffnung, z 0 = Kragen oben (z 99 im Unterteil), x wie Unterteil, lange Seite y.
"""
import manifold3d as mf

import beta7_teile as bt

MITTE = (136.0, 66.0)                                          # R3_PORT_C (Runde 12)
OEFF_L, OEFF_W, OEFF_R = 26.0, 44.0, 4.0                       # Öffnung
RAND, KRAGEN_H = 7.0, 5.0
KL, KW = OEFF_L + 2 * RAND, OEFF_W + 2 * RAND                  # Kragen aussen 40 × 58
KRAGEN_R = 4.0                                                 # v6: 11
DICHT_T, PLATTE_T, SCHUERZE_T, SCHUERZE_H, LUFT = 1.5, 3.0, 1.6, 3.5, 0.4
PL, PW = KL + 2 * (SCHUERZE_T + LUFT), KW + 2 * (SCHUERZE_T + LUFT)
SCHRAUBEN = [(sx * (OEFF_L + RAND) / 2, sy * (OEFF_W + RAND) / 2) for sx in (-1, 1) for sy in (-1, 1)]
KERBEN = [(-17.0, 4.2), (-11.0, 4.2), (-4.0, 6.2)]             # (y, Ø) Rundkabel
FLACH = (3.0, 21.0, 1.6)                                       # Spalt Flachkabel
STREIFEN_Y = 25.0                                              # halbe Länge des TPU-Streifens 12
Z_KRAGEN = bt.LIDTOP + KRAGEN_H


def _rr(l, w, z0, z1, r):
    return bt.hull(*[bt.CZ(sx * (l / 2 - r), sy * (w / 2 - r), z0, z1, 2 * r, 64) for sx in (-1, 1) for sy in (-1, 1)])


def _einbau(m):
    return m.translate([MITTE[0], MITTE[1], Z_KRAGEN])


def teil_klemme(halb):
    """Hälfte -1 (vorne) / +1 (hinten) in Einbaulage."""
    z0 = DICHT_T
    zu = z0 - SCHUERZE_H - DICHT_T
    ra = KRAGEN_R + LUFT + SCHUERZE_T
    platte = _rr(PL, PW, z0, z0 + PLATTE_T, ra)
    schuerze = bt.D(_rr(PL, PW, zu, z0 + 0.1, ra), _rr(KL + 2 * LUFT, KW + 2 * LUFT, zu - 1, z0, KRAGEN_R + LUFT))
    cut = []
    for x, y in SCHRAUBEN:
        cut += [bt.CZ(x, y, z0 - 1, z0 + PLATTE_T + 1, 3.4), bt.CZ(x, y, z0 + PLATTE_T - 1.2, z0 + PLATTE_T + 1, 6.4)]
    # Nut für den TPU-Streifen: 0,2 länger als der Streifen (v6: Nut ± 22, Streifen ± 25 -> die Hälften gingen nicht zusammen)
    yn = STREIFEN_Y + 0.2
    cut.append(bt.B(-1.5, 1.5, -yn, yn, -20, 20))
    cut += [bt.CZ(0, y, -10, 10, d + 3.0) for y, d in KERBEN]
    cut.append(bt.B(-FLACH[2] / 2 - 1.5, FLACH[2] / 2 + 1.5, FLACH[0], FLACH[1], -10, 10))
    seite = bt.B(0, 60, -60, 60, -20, 20) if halb > 0 else bt.B(-60, 0, -60, 60, -20, 20)
    return _einbau(bt.D(bt.U(platte, schuerze) ^ seite, *cut))


def teil_dichtung():
    """Flachdichtung TPU 1,5 wie v6, Ecken passend zum Kragen; Kerbe 1,1 tief, wo der TPU-Streifen 12 aufliegt."""
    g = bt.D(_rr(KL, KW, 0, DICHT_T, KRAGEN_R), _rr(OEFF_L, OEFF_W, -1, DICHT_T + 1, OEFF_R))
    cut = [bt.CZ(x, y, -1, DICHT_T + 1, 3.4) for x, y in SCHRAUBEN]
    cut.append(bt.B(-1.6, 1.6, -STREIFEN_Y - 0.2, STREIFEN_Y + 0.2, DICHT_T - 1.1, DICHT_T + 1))
    return _einbau(bt.D(g, *cut))


def kragen_deckel():
    """(Kragen, [Schnitte]) für den Deckel 02 in Unterteil-Koordinaten."""
    kragen = _rr(KL, KW, -KRAGEN_H - 0.3, 0.0, KRAGEN_R)
    cut = [_rr(OEFF_L, OEFF_W, -20, 5, OEFF_R)]
    cut += [bt.CZ(x, y, -6.0, 1.0, 4.0) for x, y in SCHRAUBEN]
    return _einbau(kragen), [_einbau(c) for c in cut]
