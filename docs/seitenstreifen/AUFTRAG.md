# Seitenstreifen im Vollbild (MoveEye 5.28.0)

**0. ZUERST alle Regeln lesen:** `CLAUDE.md`, `docs/regeln/`. Gebaut wird erst auf dem zusammengeführten Stand von 5.27.0.
Codewort des Besitzers: 23.12.2026, 15:38, zur Skizze (`SKIZZE.svg`) und zur Tabelle unten.

## Entscheide des Besitzers (wörtlich)
- 15:30: «Ich hab gesehen, dass in der Vollbild Version von Movie [MoveEye] rechts und links noch ein schwarzer Streifen ist. Ich möchte den noch nützen können. Ich möchte die Möglichkeit haben selber dort Shortcuts zu platzieren. Ich meine zum Beispiel den Radio ein und ausschalten oder zum Beispiel eine Akkuanzeige»
- 15:32: «Ich möchte auf [auch] die Möglichkeit haben mir zum Beispiel die Uhrzeit einblenden zu lassen»
- Wer «Claude hier + Helfer» · Version «Eigene Version 5.28.0»
- Am Anfang: «Die erste Antwort [Radio, Akku, Uhrzeit, dazu ＋] aber ich will auch die Möglichkeit haben alle weg zu löschen»
- Sichtbar «Immer, nach 3 s blasser» (wie der Stick heute; Uhr und Akku bleiben lesbar)
- Alles gelöscht: «＋ erscheint beim Tippen» (Streifen ganz schwarz; ein Tipp aufs Bild zeigt das ＋ für 4 Sekunden, wie ✕ heute)
- Bearbeiten «Lange drücken, dann ziehen oder ✕» (wie auf dem iPhone-Home-Bildschirm)
- Radio «Kleines Fenster öffnen» (Sender, Lautstärke, ein / aus)
- Gilt «Pro Gerät»
- Weitere Anzeigen: «Temperatur und Wetter, Schutz-Zustand, Letzter Alarm, Pi-Wärme und CPU»
- Anzeige antippen «Kleines Fenster mit Einzelheiten» (Vollbild bleibt offen; Uhrzeit zeigt Datum und nächsten Wecker)
- Kein Streifen «Durchsichtig am Bildrand» (Tasten liegen über dem Bild wie der Stick)
- Heikles «Nachfrage vor dem Schalten» (Schutz ausschalten, Sirene, Relais; PIN bleibt, falls gesetzt)

## Mit bestätigt (Annahmen in der Zusammenfassung)
- Schalter: alle Schnellschalter und die ★ Favoriten. Ein Favorit, der eine Seite öffnet, verlässt das Vollbild.
- Nur Webseite, Pi-Fenster bleibt vorerst (vor dem Bau nachsehen, ob es dort ein ähnliches Vollbild gibt; melden).
- Handy gedreht: Aussparung wechselt die Seite, Tasten weichen von selbst aus; was nicht passt, rückt auf die freie Seite.

## Platz (gemessen an einem Bild 2532 × 1170, Faktor 3)
Streifen links und rechts je ~75 CSS-Punkte, Bild 693 × 390. Stick reicht bis ~4 Punkte an den Streifen, Richtungspfeil liegt im rechten Streifen (~772 / 365). Aussparung mittig auf einer Seite: dort oben und unten je 1 Platz, gegenüber etwa 4–5. Hochformat und iPad: Streifen oben / unten, dort eine Zeile.

## Bestehendes benutzen (nachgesehen)
- Vollbild `body.videoonly`: `#vo-exit`, `#vo-side`, `#vo-mv`, `#vo-lupe`, `#vo-ctl` (530, 639zzzl); Ausblenden nach Tipp: 639zzj.
- Schalter `QS` (530, ruhig grau statt weg: `qsSteady`), Schlüssel und Auswahl der ★ Favoriten (639zzzi, `fav_clean`), Radio `/api/radio` (639zzzzd). Nichts davon doppelt bauen; Rechte prüft weiter der Server.

## Prüfen
Handy quer beide Drehungen (mit simulierter Aussparung), hoch, iPad beide Lagen, PC 16:9; Stick links / rechts, Mover-Stick, Lupe, Simulation an; alles gelöscht und wieder geholt; lange drücken löst nie den Schalter aus; Tippflächen ≥ 44; Rollen (Gast, «Nur ansehen»); beide Stile; 5 Sprachen. Am Schluss Punkt für Punkt gegen die wörtlichen Entscheide.
