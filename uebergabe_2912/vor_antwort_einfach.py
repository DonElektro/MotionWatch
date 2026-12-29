#!/usr/bin/env python3
"""Vor jeder Antwort an Elektro, für alle Chats (Fassung 28.12.2026, Nr. haupt-60).
Aufruf: vor_antwort_einfach.py ANTWORT.md [--lang | --termin]
Setzt für {Z} die echte Schweizer Zeit ein (in der Datei) und prüft: Zeichen, Uhrzeit, Länge, letzte Zeile, Codewort,
scharfes S. --lang nur für Pläne, «St», «R», «GM», Starttexte, Schluss-Statistik und «Details»; --termin nach Weckruf und
Prüftermin (eine Zeile, darunter die letzte Zeile).
Die letzte Zeile der Datei kommt als Schlusszeile unter die Kürzel-Knöpfe, alles andere darüber. Genau eine dieser Formen:
  📍 Simulator · 👉 Du: SpaceMouse testen, 2 Min. 🟡
  📍 Haupt-Chat · ⌨️🟥 Codewort tippen: Sim 3.142.0 🟢        (darüber der rote Kasten)
  📍 Zentrale · 😴 Du: nichts · Stände laufen, nächster 05:12 🟢
Weiteres, das wartet, nur als Zahl vor der Ampel: … · 📬 2 🟡
Rückgabe 0 = gut, 1 = Fehler, 2 = falscher Aufruf."""
import datetime, re, sys
from pathlib import Path
from zoneinfo import ZoneInfo

ZEILE1 = re.compile(r'(?:👉|✅|🔴|ℹ\ufe0f?|ℹ) (\d\d):(\d\d) · \S')
CODEWORT = re.compile(r'\s+'.join(('so', 'sei', 'es')) + r'\b', re.I)
LETZTE = re.compile(r'📍 [^·📍]{2,30} · (?:👉 Du: (?P<tun>\S.*?)|(?P<tippen>⌨\ufe0f?🟥 Codewort tippen: \S.*?)|(?P<nichts>😴 Du: nichts · \S.*?))'
                    r'(?: · 📬 \d+)? [🟢🟡🔴]')
DAUER = re.compile(r'\d ?(?:Sek|Min|Std)\.')


def letzte(zeile):
    """-> (Art «tun» | «tippen» | «nichts» | '', Fehler)"""
    m = LETZTE.fullmatch(zeile)
    if not m:
        return '', ['Letzte Zeile fehlt oder falsch: «📍 Chat · 👉 Du: …, 2 Min. 🟡», «📍 Chat · ⌨️🟥 Codewort tippen: … 🟢» oder «📍 Chat · 😴 Du: nichts · was läuft, bis wann 🟢»']
    art = next(k for k, v in m.groupdict().items() if v)
    return art, ['Letzte Zeile: ungefähre Dauer fehlt (z. B. «2 Min.»)'] if art == 'tun' and not DAUER.search(m['tun']) else []


def pruefe(text, lang, jetzt, termin=False):
    zeilen = [z.strip() for z in text.splitlines() if z.strip()]
    if not zeilen:
        return ['Antwort ist leer']
    f = letzte(zeilen[-1])[1]
    if not (m := ZEILE1.match(zeilen[0])):
        f.append('Zeile 1 muss so beginnen: Zeichen (👉 ✅ 🔴 ℹ️) {Z} · Kern, ohne Fettschrift')
    else:
        d = abs(jetzt.hour * 60 + jetzt.minute - int(m[1]) * 60 - int(m[2]))
        if min(d, 1440 - d) > 3:
            f.append(f'Uhrzeit stimmt nicht, jetzt ist {jetzt:%H:%M} (am besten {{Z}} schreiben)')
    if termin and len(zeilen) != 2:
        f.append('Termin: genau eine Zeile, darunter die letzte Zeile')
    elif not lang and len(zeilen) > 3:
        f.append(f'{len(zeilen)} Zeilen statt höchstens 3, die letzte mitgezählt')
    if lang and '**Kurz:**' not in text:
        f.append('«**Kurz:**» fehlt')
    if re.search(r'\*\*(?:Wartet auf dich|Dein Entscheid)', text):
        f.append('«Wartet auf dich» und «Dein Entscheid» gehören jetzt in die letzte Zeile')
    if CODEWORT.search(text):
        f.append('Codewort ausgeschrieben')
    if '\u00df' in text or '\u1e9e' in text:
        f.append('scharfes S statt ss')
    return f


def main():
    arg = [a for a in sys.argv[1:] if a not in ('--lang', '--termin')]
    if len(arg) != 1 or arg[0].startswith('--'):
        print('Aufruf: vor_antwort_einfach.py ANTWORT.md [--lang | --termin]')
        return 2
    datei = Path(arg[0])
    text = datei.read_text(encoding='utf-8')
    jetzt = datetime.datetime.now(ZoneInfo('Europe/Zurich'))
    if '{Z}' in text:
        text = text.replace('{Z}', f'{jetzt:%H:%M}')
        datei.write_text(text, encoding='utf-8')
    f = pruefe(text, '--lang' in sys.argv, jetzt, '--termin' in sys.argv)
    print('\n'.join('✗ ' + x for x in f) or '✓ gut')
    return int(bool(f))


if __name__ == '__main__':
    sys.exit(main())
