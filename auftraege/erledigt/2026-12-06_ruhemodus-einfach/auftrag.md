# Auftrag: Ruhemodus einfach erreichbar und eigenständig

- **Von:** Koordinator (Claude), freigegeben von Elektro
- **Nach:** 2026-12-06_menue-web-2
- **Budget USD:** 10.00
- **Dateien:** `quelle/460_web_werkzeugseite.py` (heutiger Ruhemodus «Rest mode: only game server», `toolmode_set`),
  `quelle/320_spielecke.py`, ☰-Menü (`KOPF_JS`, Liste GENERAL – siehe wie «cgd-show» / Radio / Vorlesen dort eingehängt sind),
  Status-Anzeige im Kopf (CPU/°C/FPS), `quelle/639zzzzzzzt_pi_claude.py` (Auftrags-Start/-Ende), Fenster (Tk), Texte de/en/fr/it/rm,
  Anleitung, Tests. NICHT: Menü-Gruppen (läuft im Menü-Umbau) – nur einhängen.

## Start

`python3 werkzeuge/einsendung_holen.py 2026-12-06_menue-web-1` und danach `… 2026-12-06_menue-web-2` (Exit 1 → aufhören, nur
berichten). Bericht früh anlegen (`auftraege/2026-12-06_ruhemodus-einfach/bericht.md`).

## Was (Entscheide des Besitzers 06.12.2026)

Der Ruhemodus (Kamera, Erkennung, Alarme pausieren → wenig CPU) hängt heute an der Spielecke («nur Spiele-Server», endet mit ihr).
1. **Eigenständig:** «😴 Ruhemodus» mit wählbarer Dauer (z. B. 30 Min., 1 h, 3 h, bis ich es beende); die Spielecke benutzt ihn
   weiter wie bisher (gleiche Funktion, ihr Text darf bleiben). Zurück: «👁 Jetzt wieder überwachen». Nur Administrator. Ist der
   Schutz an: wie heute Rückfrage («keine Alarme – trotzdem?»).
2. **Erreichbar:** (a) im **☰-Menü** unter «Allgemein»: «😴 Ruhemodus» bzw. «👁 Wieder überwachen»; (b) **Tippen auf die
   Status-Anzeige** (CPU/°C/FPS) zeigt einen Hinweis mit Knopf «😴 Ruhemodus» – vor allem, wenn die CPU hoch ist (rot).
   Web und Fenster. Werkzeuge-Seite bleibt wie sie ist.
3. **Automatik:** Startet ein Pi-Auftrag und ist der **Schutz aus**, schaltet MoveEye den Ruhemodus von selbst ein (Push/Zeile im
   Protokoll «Ruhemodus wegen Auftrag»); er endet von selbst, wenn **kein Auftrag mehr läuft** – aber nur, wenn ihn die Automatik
   eingeschaltet hat (einen von Hand gewählten Ruhemodus nicht beenden). Wird während eines Auftrags der **Schutz eingeschaltet**,
   endet der Ruhemodus sofort (Schutz hat Vorrang; der Auftrag läuft gedrosselt weiter wie in 4.44.0). Alarm, Sabotage, SOS
   dürfen nie dauerhaft blockiert werden.
4. Texte in 5 Sprachen, Anleitung (HELP_PAGE de/en, HELP_X fr/it/rm), Tests (an/aus, Dauer, Automatik an/aus, Schutz an beendet).

## Wie testen

`bauen.py --pruefen`, `ci_lauf.py --pruefen`, Selbsttest, betroffene Tests (`pi_claude_test.py --nur a`, Tests der Werkzeugseite /
Spielecke); grosse Tests laufen danach auf GitHub.

## Ergebnis (MoveEye)

- fertig · Einsendung `einsendung/2026-12-06_auftrag-2026-12-06_ruhemodus-einfach` · Kosten $0.0718 · 06.12.2026 22:53
