#@ MoveEye – Teil 540: Web: Anleitung, Aufnahmen. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: medien, programm, web
#@ Einstieg: HELP_PAGE (5.1.1: meldet MWBAU «seite», wenn die Anleitung gebaut ist, 639zzzzzzzzzzz), REC_PAGE, web_schema() (Seiten-Tempo 18.12.2026: web_texts() einmal pro Aufruf, nicht pro Abschnitt), web_specs(), set_cfg(), SETTING_MOVED (verschobene Einstellung: nur Hinweis, 4.90.1)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/sicherheit_karte_test.py, werkzeuge/menue_faustregel_test.py, werkzeuge/lange_seiten_klappen_test.py, werkzeuge/ruhig_zeigen_test.py, werkzeuge/seiten_tempo_test.py
#@ Entscheide: Anleitung nachgeführt (Besitzer 15.12.2026): Akku = Geekworm X1206 V2.0, UPS HAT nur ältere Geräte; Einrichtung über werkzeuge/einrichten.sh + docs/Einrichtung_Raspberry_Pi.md statt pip; «Mehr» nur Beispiele + «und weitere»; keine «(ab X.Y.Z)»-Vermerke
HELP_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MoveEye - Manual</title>
<style>
/*BASECSS*/
main{padding:16px;max-width:900px;margin:0 auto}
.hsearch{display:flex;gap:8px;margin-bottom:12px}.hsearch input{flex:1;font-size:16px}
.toc{display:flex;flex-wrap:wrap;gap:6px;margin-bottom:14px}
.toc a{background:var(--field);border:1px solid var(--line);border-radius:999px;padding:5px 11px;font-size:13px;color:var(--txt);text-decoration:none;white-space:nowrap;max-width:100%;box-sizing:border-box;overflow:hidden;text-overflow:ellipsis}
.toc a:hover{border-color:var(--acc)}
details.hsec{margin-bottom:10px}
details.hsec>summary{font-size:15px;letter-spacing:.02em;text-transform:none}
details.hsec>summary .ic{margin-right:8px}
/* 639wl (owner 15.12.2026: long pages foldable): folded chapters as short rows one below the other, an open chapter as a card */
#hbody details.hsec:not([open]){margin:0;padding:4px 14px;border-radius:0;box-shadow:none}
#hbody details.hsec:not([open])+details.hsec:not([open]){border-top-width:0}
#hbody details.hsec:not([open])>summary{min-height:25px;align-items:center}
#hbody details.hsec>summary>span:last-of-type{flex:1;min-width:0}
#hbody details.hsec:not([open])>summary>span:last-of-type{white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
#hbody details.hsec[open]{margin:10px 0}
details.lk-toc:not([open]){padding-top:8px;padding-bottom:8px}details.lk-toc>.toc{margin:10px 0 0}
.hsec h2{display:none}
.hsec h3{font-size:12px;letter-spacing:.08em;text-transform:uppercase;color:var(--mut);margin:14px 0 4px}
.hsec li{margin:5px 0;line-height:1.45}.hsec p{line-height:1.5}
.hsec ol,.hsec ul{padding-left:20px;margin:6px 0}
.hsec table{border-collapse:collapse;width:100%;margin:6px 0}.hsec td{border-top:1px solid var(--line);padding:6px 4px;vertical-align:top}
.hsec td:first-child{white-space:nowrap;padding-right:12px;font-weight:600}
.hsec dt{font-weight:700;margin-top:10px}.hsec dd{margin:3px 0 0 0;color:var(--mut);line-height:1.45}
.hsec code,.hsec pre{background:var(--field);border:1px solid var(--line);border-radius:6px;padding:1px 5px;font-size:12.5px;overflow-wrap:anywhere}
.hsec pre{padding:8px;white-space:pre-wrap;overflow-x:auto}
.tip{background:rgba(63,185,80,.1);border:1px solid rgba(63,185,80,.45);border-radius:10px;padding:8px 11px;margin:10px 0;line-height:1.45}
details.hsec.tips{border-color:var(--acc)}
.hsec.tips ul{list-style:none;padding-left:0}.hsec.tips li{padding:6px 0;border-bottom:1px solid var(--line)}
mark{background:#d2992299;color:inherit;border-radius:3px}
.nohit{display:none}
#hbody>div[lang]{display:none}.lang-de #hbody>div[lang=de],.lang-en #hbody>div[lang=en],.lang-fr #hbody>div[lang=fr],.lang-it #hbody>div[lang=it],.lang-rm #hbody>div[lang=rm]{display:block}
@media(max-width:520px){.hsec td:first-child{white-space:normal}}
</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="hdr-ctl">
    <button class="sec" onclick="window.print()" title="Print">🖨</button>
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main>
  <div class="hsearch"><input type="search" id="q" placeholder="Search …" autocomplete="off"><a class="btn sec" href="/quick" target="_blank" id="h-quick">📄</a></div>
  <details class="card lk-toc" id="toc-f" data-lk="help-toc"><summary id="toc-s">📑 Contents</summary><div class="toc" id="toc"></div></details>
  <div id="hbody">
    <div lang="de"><section id="start" data-icon="🚀"><h2>Schnellstart: die ersten 10 Minuten</h2>
<ol>
<li><b>Strom anschliessen.</b> Nach etwa einer Minute ist MoveEye bereit (mit Autostart startet es von selbst).</li>
<li><b>Mit dem Handy verbinden.</b> Entweder ist der Pi im selben WLAN wie das Handy (z. B. Handy-Hotspot), oder du verbindest das Handy mit dem <b>eigenen WLAN des Pi</b> (Name «MoveEye», bei älteren Geräten «MotionWatch»; das Passwort steht unter <i>Alarm &amp; Camping → Schalter</i>).</li>
<li><b>Seite öffnen:</b> im eigenen WLAN <code>http://10.42.0.1:5000</code>, sonst <code>http://&lt;Adresse-des-Pi&gt;:5000</code>. Die Adresse kommt auch als Push-Nachricht, sobald der Pi ein Netz findet.</li>
<li><b>Passwort festlegen.</b> Beim ersten Besuch fragt die Seite danach. Danach fragt der Browser einmal (Benutzername beliebig).</li>
<li><b>Push-Nachrichten einrichten</b> (<i>Benachrichtigungen</i>) und mit «Test-Nachricht senden» prüfen.</li>
<li><b>Zonen zeichnen</b> (Reiter <i>Zonen</i>): Bereiche, die ignoriert werden sollen (Strasse, Bäume im Wind).</li>
<li><b>Schutz einschalten:</b> 🛡 oben antippen oder <i>Alarm &amp; Camping → Schalter → Schutz einschalten</i>. Der Countdown gibt dir Zeit, den Bereich zu verlassen.</li>
</ol>
<div class="tip">💡 <b>Tipp:</b> Lege die Seite als Lesezeichen oder als Symbol auf den Startbildschirm des Handys («Zum Home-Bildschirm»). Dann ist sie mit einem Tipp offen.</div>
</section>

<section id="live" data-icon="📺"><h2>Die Live-Seite</h2><p id="puls-help"><b>Puls unter der Versionsnummer:</b> Er steht auf jeder Seite, die oben die Versionsnummer zeigt, und schlägt grün mit jeder neuen Antwort des Pi. Orange und still = seit 3 s keine Daten, rot und flach = seit 8 s keine, statt der Nummer stehen dann die Sekunden (z. B. «12 s»).</p><p><b>Die 6 Reiter:</b> <b>Live</b> (Bild, Joystick, Schnellschalter) · <b>Schutz</b> (Aus / Wachsam / Voll, «Heute Nacht bewachen», was bei Alarm passiert, Diebstahlschutz, Zeitplan, darunter «Zonen») · <b>Verlauf</b> (Aufnahmen, Tagebuch, Protokoll) · <b>Einstellungen</b> (Kamera &amp; Kopf, Aufnahme, Erkennung, Licht &amp; Ton, Bedienung &amp; Anzeigen, Zusatzgeräte, Akku &amp; Strom, Netz &amp; Zugang, Fragen &amp; Assistenten, Darstellung, System &amp; Updates – siehe «Einstellungen: alles an einem Ort») · <b>Simulator</b> · <b>Mehr</b> (z. B. Anleitung, Bauen, Wetter, Karte, Digitaler Rucksack, Spielecke und weitere). Oben im Schutz zeigt die Kette «Person → Push → Licht → Aufnahme → Sirene», was eingeschaltet ist; antippen öffnet die Einstellung. «Einfach / Experte» steht oben in den Einstellungen.</p><p><b>🎯 Folgen:</b> ein Schalter für alles: Die Kamera hält, was erkannt wird, in der Bildmitte – Personen zuerst, sonst Tiere und was sich wirklich bewegt. Sie dreht um den Winkel, den das Objekt von der Mitte hat, und wartet kurz auf das neue Bild (kein Hin- und Herpendeln). Im Simulator heisst derselbe Schalter «Verfolgen». Von Hand steuern pausiert das Folgen kurz.</p><p><b>◫ Ansicht:</b> der Knopf oben rechts im Bild. Fertige Ansichten (Nur schauen / Bedienen / Einrichten), Hoch- oder Querformat, Bildgrösse und «Grösse von Schrift und Knöpfen» (60–160 %, wie eine Auflösung – das Bild bleibt immer ganz sichtbar). «✏️ Bearbeiten» ist der eine Weg zum Ordnen: Karten mit ▲ ▼ verschieben oder mit ✕ ausblenden, Schnellschalter antippen = Liebling ★ (höchstens 8, die anderen hinter «… mehr»), in der Liste darunter Reihenfolge und Ausblenden. Das gilt für dieses Gerät; «Für alle Geräte übernehmen» speichert die Anordnung auf MoveEye als Standard für Geräte ohne eigene. Ohne Schwenk-/Neigekopf gibt es keinen Joystick, «Kalibrieren» steht dann unter «… mehr». Im Fenster: ◫ in der Kamerasteuerung oder Rechtsklick ins Bild.</p><p><b>🎮 Controller-Ansicht (Handy und Tablet):</b> der Knopf 🎮 oben rechts im Bild oder «◫ Ansicht → Controller-Ansicht öffnen». Verbindet sich ein Bluetooth- oder USB-Controller mit dem Handy oder Tablet, fragt MoveEye, ob die Ansicht aufgehen soll. Vollbild: hochkant das Live-Bild oben und das Simulator-Bild unten, quer nebeneinander; lange auf ein Bild tippen oder <b>Select</b> tauscht die Bilder. Ohne Simulator nur das Live-Bild. Im Simulator-Bild: ein Finger = Ansicht drehen, zwei Finger = zoomen, Doppeltipp = nächste Ansicht (Kopfkamera → von oben → hinter dem Mover). Die schmale Leiste unten (Licht, IR, Wärmebild, Nachtsicht, Markieren, Foto, Aufnahme, Folgen; der Rest hinter «…») verschwindet nach 4 s, ein Tipp zeigt sie wieder. <b>Controller:</b> linker Stick = Kopf schwenken / neigen (wie der Joystick, echte Servos und Simulator), L3 = Mitte · rechter Stick = Mover fahren (hoch = vorwärts, seitlich = lenken) – später ein echter Mover, in der Simulation der Mover des Simulators; die Ansicht fährt hinter dem Mover her. Ohne Mover bewegt der rechte Stick die Simulator-Ansicht · R1 halten + rechter Stick = Ansicht drehen · L1 / R1 kurz = verkleinern / vergrössern (L2 verkleinert auch; R2 ist der Auslöser 🎯) · R3 = nächste Ansicht (hinter dem Mover, Fahrersicht, von oben) · A Foto, B Aufnahme, X Licht, Y Folgen · Steuerkreuz ← → Knopf wählen, ↑ drücken, ↓ Hilfe · Start = Leiste ein / aus, 1 s halten = beenden. Gespeichert nur auf diesem Gerät.</p><p><b>🎯 Auslöser:</b> Steuert ein Mensch statt der KI die Kamera («Team gegen MoveEye» im 3D-Simulator, der Wächter am Handy oder am Simulator-PC), zeigt das Bild ein Fadenkreuz in der Mitte – der Kreis ist der Trefferbereich (leicht = gross, schwer = klein). Bildmitte auf einen Spieler richten und den runden Knopf 🎯 unten rechts im Bild drücken (oder <b>R2</b> am Controller). Treffer: Foto mit Fadenkreuz, Zeit und Name im Spielbericht, Alarm wie bei der KI (Licht und Sirene im Simulator, Push nur ins Test-Postfach), der Spieler muss zurück zum Start, Punkte für den Wächter (mehr für nah und schnell). Daneben: Fehlalarm, −50 Punkte und der Auslöser ist 3 s gesperrt (Ring). Mit dem Simulator ist R2 in der Controller-Ansicht auch ausserhalb einer Runde ein Schuss auf die Bildmitte.</p>
<h3>Kopfzeile</h3>
<p>Oben links stehen Name und <b>Version</b>. Daneben zeigen kleine Anzeigen nur, was gerade wichtig ist. Was im Normalzustand ist (kein Regen, Licht ok …), wird nicht angezeigt.</p>
<table><tr><td>🛡 Schutz ein / aus</td><td>Alarme an oder aus. Antippen schaltet um.</td></tr>
<tr><td>Personen · ● Aufnahme</td><td>Was die Kamera jetzt sieht, ob gerade aufgenommen wird.</td></tr>
<tr><td>⛺ 🔋 ⏱ 💡 🌡 🔄 📡</td><td>Eingeschaltete Funktionen: Camping, Stromsparen, Zeitraffer, Licht, Wärmebild, Patrouille, eigenes WLAN.</td></tr>
<tr><td>⚠ ⚡ 💾</td><td>Warnungen: kein Passwort, Unterspannung, Speicher fast voll.</td></tr>
<tr><td>CPU · FPS</td><td>Auslastung und Temperatur des Pi, Bilder pro Sekunde.</td></tr></table>
<p>Rechts: 🔔 Alarmton im Browser, ☰ Ansicht (Anzeigen ein-/ausblenden), ⛶ Vollbild (nur Video, mit ✕ oben rechts zurück – funktioniert auch auf dem iPhone), ☀ hell/dunkel, DE/EN, ▲ Kopfzeile ausblenden.</p>
<h3>Bild und Steuerung</h3>
<ul><li><b>Stick:</b> mit dem Finger ziehen – je weiter, desto schneller dreht die Kamera. Der kleine Ring zeigt, wo die Kamera gerade hinschaut. «Mitte» fährt in die Mitte.</li>
<li>Von Hand steuern pausiert Verfolgung und Patrouille für ein paar Sekunden.</li>
<li><b>Licht:</b> Weiss und Infrarot direkt Aus / Ein / Auto.</li>
<li><b>Relais:</b> jedes Relais Aus / Ein / Auto mit Auslöser.</li>
<li><b>🎧 Mithören</b> und <b>🎙 Gedrückt halten zum Sprechen</b> erscheinen, sobald Mikrofon bzw. Lautsprecher gewählt sind.</li>
<li>Doppelklick aufs Bild: nur noch Video, nochmals doppelklicken: zurück.</li></ul>
</section>

<section id="alarm" data-icon="🛡"><h2>Alarm &amp; Camping</h2><p><b>🛡 Schutz:</b> Oben in «Camping / Schutz» eine Stufe statt vieler Schalter: <b>Aus</b> · <b>Wachsam</b> (Personen und Sabotage aufs Handy, keine Sirene) · <b>Voll</b> (dazu bewachte Gegenstände aus dem Referenz-Scan, GPS-Ortung und die Sirene, wenn niemand ausschaltet). Der <b>Schutz-Assistent</b> fragt drei Dinge (was, wann, wie reagieren) und stellt alles ein. Die <b>Ampel</b> zeigt, was noch fehlt, mit «Beheben». <b>PIN zum Ausschalten</b>: ohne PIN kein «Schutz aus»; 3 falsche PINs lösen einen Diebstahl-Alarm aus. <b>Schutz testen</b> prüft Kamera, Push, Lautsprecher, Referenz-Scan – mit dem Simulator auch Abdecken und eine Person. Unter «Mehr»: Sirene nach 10–120 s und «automatisch an, wenn mein Handy weg ist». Die Begriffe «scharf / unscharf» heissen jetzt «Schutz an / aus». Der Bluetooth-Lautsprecher ist unter den Modi schnell erreichbar, das Disco-Licht zugeklappt darunter.</p><p><b>Modus:</b> ein Schalter für das ganze Gerät, oben in «Camping / Schutz» (auch im Fenster): ⛺ Camping-Wache · 🔥 Lagerfeuer-Spiele (Spielecke offen im bestehenden WLAN, die Wache schaut sparsam weiter; zur eingestellten Zeit oder bei knappem Akku zurück zur Camping-Wache) · 🎮 Gamer (nur mit Netzstrom: Powermodus, alle Spiele, Wache nach Wahl; auf Akku zurück zu den Lagerfeuer-Spielen) · 🏠 Zuhause · 🦌 Wildbeobachtung (keine Sirene, kein Licht von selbst) · 🌙 Nachtwache · 🔕 Transport. «Eigene Einstellungen» stellt alles zurück, wie es vor dem ersten Modus war.</p><p><b>📺 TV-Anzeige und Internet vom Handy:</b> Unter dem Modus zeigt «Am HDMI zeigen» eine grosse Spielseite auf dem Fernseher am Pi (Raspberry Pi OS mit Desktop und Chromium nötig): links das Bild des Simulators oder der Kamera, rechts der Spielassistent, der QR-Code zum Mitspielen, die Zeit, die Spieler und die Rangliste. Bei Lagerfeuer und Gamer geht sie von selbst an. Den Link kann auch jeder andere Bildschirm im gleichen Netz öffnen. Ein Handy am USB-Kabel (Android «USB-Tethering», iPhone «Persönlicher Hotspot») gibt MoveEye Internet – das eigene WLAN (Spiel-Netz) bekommt es dann auch.</p><p><b>📶 Netz-Check und 🛈 Infoseite:</b> Werkzeuge → «Netz-Check der Mitspieler» misst bei allen Handys Reaktionszeit, Schwankung, Verluste, Download und Upload bis zu MoveEye; Handys in der Spielecke messen von selbst, alle anderen über den QR-Code. Ist MoveEye selbst das WLAN, kommt das Empfangssignal jedes Handys dazu, mit Tipps für schwache Verbindungen. Werkzeuge → «Infoseite für Gäste» zeigt deine Homepage von MoveEye allen im gleichen WLAN, ohne Login und ohne Internet (QR-Code, auch auf der TV-Anzeige). Fragen aus dem Formular kommen als Push-Nachricht.</p><p><b>🖥 Simulator als Helfer:</b> <b>KI-Rechenhilfe</b> (Werkzeuge): Läuft MoveEye auch auf dem PC (im 3D-Simulator «MoveEye auf diesem PC starten»), rechnet der PC die Erkennung für den Pi – der Pi findet ihn von selbst und rechnet wieder selbst, wenn der PC weg ist. <b>TV-Modus</b>: Taste T im Simulator oder «TV-Modus im 3D-Simulator» unter dem Modus – grosses Bild mit Spiel, QR-Code und Rangliste. Im Tab Simulator: <b>Aufstell-Planer</b> (wo MoveEye hin soll, tote Winkel, Patrouille übernehmen), <b>Alarm-Rückblick in 3D</b> (ein Alarm wird nachgespielt), <b>KI-Prüfung mit Simulator-Bildern</b> (wie gut erkennt die KI bei Nacht, Regen, Nebel? mit Trainingsbildern als ZIP). Im Netz-Check: <b>Empfangs-Rundgang</b> – eine Karte, wo das WLAN gut ist.</p><p><b>📖 Almanach, 🪩 Disco-Licht, 🔒 Tunnel, 🎮 Spiele:</b> Werkzeuge → «Überlebens-Almanach»: Tipps fürs Camping in der Schweiz zum Nachschlagen oder als Abendlektüre, offline, mit Suche, Vorlesen und Hell / Dunkel / Rotlicht wie überall in MoveEye (Adresse /almanach/, auch für Gäste). Unter dem Modus: «Disco-Licht» – das weisse Licht blitzt im Takt der Musik (Mikrofon) oder in festem Takt, höchstens 3-mal pro Sekunde, ein Alarm geht vor. Tab Simulator → «Simulator hinter einer Firewall»: Läuft der Simulator auf einem PC ohne Adminrechte, verbindet er sich mit Adresse und Code selbst zu MoveEye. Die Spielesammlung ist in Touch-Spiele und Spiele mit Bildschirm-Tasten geteilt (Tetris, Racer, Breakout, Pong, Astray).</p>
<ul><li><b>Schutz ein / aus:</b> nur bei Schutz an gibt es Alarme, Push-Nachrichten, Sirene und Aufnahmen. Der Countdown (einstellbar) gibt dir Zeit wegzugehen. «Sofort Schutz an» überspringt ihn.</li>
<li><b>⛺ Modus «Camping» (früher «Camping-Profil» / «Camping-Wache»):</b> ein Schalter für alles Nötige: eigenes WLAN an, Kamera bleibt stehen (keine Patrouille/Verfolgung/Zeitraffer), Alarme, Aufnahmen und Stromsparen an, nach dem Countdown Schutz an. Ausschalten stellt deine vorherigen Einstellungen wieder her.</li>
<li><b>Eigenes WLAN (Hotspot):</b> der Pi macht sein eigenes WLAN – funktioniert ohne Handynetz. Name und Passwort unter <i>Schutz &amp; Netzwerk</i>.</li>
<li><b>Netzwerk:</b> «Automatisch» sucht zuerst bekannte Netze (z. B. den Handy-Hotspot, dann gibt es Internet und Push-Nachrichten) und schaltet sonst das eigene WLAN ein.</li>
<li><b>Autostart:</b> MoveEye startet beim Einschalten von selbst, ohne Bildschirm.</li>
<li><b>Stromsparen:</b> wenige Bilder pro Sekunde, solange alles ruhig ist – bei der ersten Bewegung, einem Geräusch oder wenn jemand zuschaut sofort volle Geschwindigkeit.</li>
<li><b>🔋 USV-Akku (Geekworm X1206 V2.0, 4 × 21700 parallel):</b> wird selbst erkannt (I2C 0x36, Netzstrom über GPIO 6). Ältere Geräte: Waveshare UPS HAT (E) (0x2D) oder älteres UPS HAT mit INA219 (0x42) – werden ebenfalls erkannt. Oben steht 🔌 bei Netzstrom bzw. 🔋 % und Restzeit im Akkubetrieb. Steht dort «Netz oder Akku? Unklar», kann MoveEye die Stromquelle des X1206 nicht lesen: Sinkt der Akku dabei, gilt er als auf Akku, mit Warnung, Sparen und Ausschalten. Bei Stromausfall und wenn der Strom zurück ist kommt eine Push-Nachricht, bei 20 % eine Warnung, bei 8 % (einstellbar) schaltet sich der Pi sauber aus. Beim älteren UPS HAT und beim X1206 unter Akku die Kapazität einer Zelle eintragen (z. B. 3450 mAh, 21700 meist 4000–5000 mAh); das UPS HAT (E) meldet % und Restzeit selbst. Mit dem X1206 gehören GPIO 6 und 16 der Platine: Lade-LED und Tasten nie dort anschliessen (neu GPIO 13 und 12); Laden 9–18 V an der DC-Buchse des X1206. Steht eine Lade-LED oder die Taste «Schutz» noch auf GPIO 6 / 16, stellt MoveEye sie mit dem X1206 einmal auf 13 / 12 um (Zeile im Protokoll). Die Zelle heisst in den Einstellungen je nach Modell 21700 oder 18650 (bis 6000 mAh); das Feld «UPS HAT (A/B/C): Adresse» erscheint nur, wo es gebraucht wird. Antwortet die gewählte Platine nicht, steht auf der Akku-Karte warum (z. B. «Geekworm X1206 antwortet nicht auf I2C 0x36 – I2C eingeschaltet? …»).</li>
<li><b>🔋 Akku:</b> Kapazität der Powerbank eintragen (mAh, wie aufgedruckt), nach dem Laden «Akku ist jetzt voll» drücken. Oben steht dann z. B. «🔋 62 % · 14 h». Bei 15 % kommt eine Push-Nachricht. Es ist eine Schätzung aus dem Verbrauch des Pi (Powerbanks melden ihren Ladestand nicht).</li>
<li><b>Uhrzeit vom Handy:</b> ohne Internet holt sich der Pi die Uhrzeit vom Handy, damit Aufnahmen die richtige Zeit haben.</li></ul>
<p><b>🧭 Referenz-Scan:</b> Werkzeuge → «Referenz-Scan» führt in vier Schritten: Kamera aufstellen und ausrichten, Raster einstellen (Richtungen, Höhen, Fotos pro Richtung), Referenz aufnehmen, vergleichen. MoveEye fährt dabei mit dem Kopf alle Richtungen ab. Der Bericht zeigt pro Richtung Referenz und jetzt nebeneinander: rot = fehlt, blau = neu, orange = verändert. Vergleichen geht von Hand, beim Einschalten des Schutzes oder alle N Minuten (Einstellungen → Alarm &amp; Camping → Referenz-Scan), auf Wunsch mit Push-Meldung. Im 3D-Simulator starten die Knöpfe «MoveEye: Referenz-Scan» und «Mit Referenz vergleichen» dasselbe; «Testhilfe: Velo wegnehmen» zeigt, wie ein fehlender Gegenstand gemeldet wird.</p><p><b>🛡 Gegenstände bewachen, Tag und Nacht:</b> Ein Referenz-Foto antippen und ein Rechteck über einen Gegenstand ziehen (Velo, Grill …), dann einen Namen geben. Fehlt er beim Vergleich, kommt sofort ein Alarm. Bei Dunkelheit speichert der Scan eine eigene Nacht-Referenz (Infrarot-Bild); verglichen wird immer mit der passenden. Im Simulator: «Nacht-Test» (Referenz am Tag, Vergleich in der Nacht), «Gegenstände» → «Platz &amp; Umgebung» → «Bewachte Sachen» (Velo, Zelt, Tisch, Kühlbox, Grill wegnehmen), Sabotage-Test (Kamera abdecken, Kopf wegdrehen), und im Aufstell-Planer «Hierhin stellen + Referenz-Scan».</p></section>

<section id="notify" data-icon="🔔"><h2>Benachrichtigungen</h2>
<ul><li><b>📲 Web-Push (ohne App):</b> Benachrichtigungen → «Auf diesem Gerät einschalten». Braucht https: unter Benachrichtigungen «https über Tailscale einschalten» (in der Tailscale-Verwaltung einmal «HTTPS Certificates» erlauben), dann die Seite über <code>https://NAME.….ts.net/</code> öffnen. iPhone / iPad: diese https-Seite zum Home-Bildschirm hinzufügen und von dort einschalten. Funktioniert neben ntfy / Telegram.</li>
<li><b>ntfy</b> (empfohlen): App installieren, ein Thema abonnieren, die Adresse (z. B. <code>https://ntfy-me.com/&lt;dein-thema&gt;</code>) bei «Webhook / ntfy URL» eintragen, Typ «ntfy» wählen. Wichtig: in der App muss derselbe Server eingestellt sein wie in der Adresse.</li>
<li><b>Telegram</b> oder <b>Webhook</b> (z. B. Home Assistant) gehen auch.</li>
<li><b>Voralarm:</b> kurze Nachricht mit kleinem Bild schon bei der ersten Bewegung, bevor eine Person bestätigt ist.</li>
<li><b>Nachrichtentexte:</b> eigene Titel und Texte, mit Platzhaltern {name} {time} {date} {count} {camera} {link} {db}. Leer = Standardtext.</li>
<li><b>«Adresse dieser Seite für Links»:</b> dann öffnet ein Tipp auf die Nachricht direkt die Seite.</li>
<li><b>🔔 Alarmton im Browser:</b> oben die Glocke antippen und «Ton an». Die Seite muss offen bleiben (auch im Hintergrund).</li></ul>
<div class="tip">💡 <b>Tipp:</b> Nach jeder Änderung «Test-Nachricht senden». Kommt nichts, steht der Grund unter «Status» und im Ereignisprotokoll.</div>
</section>

<section id="detect" data-icon="🎯"><h2>Erkennung</h2>
<ul><li><b>🎯 Erkennung verbessern:</b> ein Assistent in 5 Schritten (Einstellungen → Erkennung oder Simulator-Zentrale): prüfen, wie gründlich (schnell / Tag + Nacht), MoveEye misst sich im 3D-Simulator und probiert Änderungen aus, Ergebnis vorher → nachher (mit «Rückgängig»), dann Dranbleiben (Auto-Tuner, Trainings-Nacht, Wochen-Check, Fehlalarm-Lernen). Es läuft immer nur ein Test; der Auto-Tuner macht so lange Pause. Die einzelnen Werkzeuge (A/B-Vergleich, Schwellen automatisch …) gibt es unter «Experte».</li>
<li><b>Empfindlichkeit</b> und <b>Min. Objektgrösse</b> sind die wichtigsten Regler gegen Fehlalarme.</li>
<li><b>KI-Erkennung</b> erkennt Personen, Tiere und Fahrzeuge. «Bewegungs-Personen brauchen KI-Bestätigung» = weniger Fehlalarme, aber etwas langsamer.</li>
<li><b>🧠 Eigenes KI-Modell</b> (Einstellungen → KI-Erkennung → «KI-Modell»): <i>Standard (SSD)</i> ist das bekannte Modell (≈ 70 MB, kennt 90 Dinge). <i>Eigenes (MoveEye-Modell)</i> ist ein kleines YOLO-Modell (≈ 12 MB), das auf GitHub nur für MoveEye trainiert wird: aus Trainingspaketen des Simulators und deinen beschrifteten Alarmbildern («Was war das?» – Person / Tier / Nichts). Es kennt drei Klassen: Person, Tier, Fahrzeug. «Eigenes Modell herunterladen» holt die neueste Fassung vom GitHub-Release «ki-modell» und prüft sie mit der Prüfsumme (sha256); danach läuft sie gleich. Darunter steht, welches Modell gerade läuft, die Version und die gemessene Güte (mAP50: 1,0 = perfekt, ab etwa 0,6 brauchbar). Fehlt die Datei oder läuft sie auf dem Pi nicht, nimmt MoveEye von selbst wieder das Standard-Modell (Meldung im Selbstcheck). Die Regler «Sicherheit» behalten ihre Bedeutung: 0,5 = die beste Schwelle aus dem Training. Mit «KI-Prüfung mit Simulator-Bildern» (Reiter Simulator) lassen sich beide Modelle vergleichen. Neu trainieren: auf GitHub Actions → «KI-Modell» → «Run workflow» (Anleitung im Ordner <code>ki_training/</code>).</li>
<li><b>Zonen</b> (Reiter <i>Zonen</i>): «Ignorieren» für Bäume, Strasse, Zeltwand; «Nur hier» wenn nur ein Bereich zählen soll.</li>
<li><b>Privatsphäre-Zone</b> (Reiter <i>Zonen</i>): der Bereich wird gleich nach der Kamera schwarz abgedeckt – im Live-Bild, in Aufnahmen, Fotos, Zeitraffer und für Gäste. Für Nachbarzelt, Weg, fremde Fenster. Wichtig für den Datenschutz: fremde Personen und öffentlichen Grund nicht dauernd filmen.</li>
<li>Regen, Wind, Schatten und Schwachlicht werden automatisch erkannt und ausgeglichen (Feineinstellungen). Schwachlicht schaltet in der Dämmerung erst nach einer Wartezeit um (Standard 30 s) und erst etwas heller wieder aus – so flackert es nicht hin und her. <b>Nebel</b> (helles, graues Bild mit wenig Kontrast) erkennt MoveEye selbst (mit Wetterdaten sicherer): dann hebt es den Kontrast vor der KI an, das Wärmebild zählt auch tagsüber, oben steht «🌫 Nebel – Sicht eingeschränkt» und es gibt keinen Sabotage-Alarm «Kamera verdreht». In der <b>Dämmerung</b> und bei <b>starkem Wind</b> meldet MoveEye eine Person erst nach 2–3 Treffern in Folge (höchstens etwa 1 s später; Schalter «Nachts strenger»).</li>
<li><b>Auto-Abstimmung</b> lernt die Szene selbst; «Neu kalibrieren», wenn sich die Umgebung stark geändert hat (Szene dabei leer lassen).</li></ul>
</section>

<section id="camera" data-icon="📷"><h2>Kamera &amp; Servos</h2>
<ul><li><b>Grenzen:</b> wie weit die Kamera schwenken/neigen darf (Grad aus der Mitte) – schützt Kabel und Gehäuse.</li>
<li><b>Person verfolgen:</b> die Kamera dreht einer erkannten Person nach.</li>
<li><b>Patrouille:</b> die Kamera fährt zwischen Wegpunkten hin und her (Wegpunkt = aktuelle Position, Schwenk und Neigung, mit «+ Wegpunkt»; Anzeige z.B. 24/60 = 24 % links–rechts, 60 % unten–oben). Der Knopf 🔄 schaltet bei jedem Tippen weiter: Aus → hin und zurück (1-2-3-2-1) → Runde (1-2-3-1) → Aus.</li>
<li><b>🤖 Automatische Kopfbewegung (Einstellungen → Kameras &amp; Kopf):</b> der Kopf dreht sich selbst – aber immer nur einer bewegt ihn: von Hand (Joystick) &gt; Alarm / Folgen &gt; Gehtest &gt; Wertsachen-Blick &gt; Runde &gt; Parken. Während der Simulator eine Aufgabe hat (Testlauf, Prüfstand …), warten die automatischen Bewegungen. <b>Kluge Runde (Schalter «klug» direkt unter «Patrouille», nur wenn «Patrouille» an ist – sonst bleibt der Kopf in der Grundstellung):</b> länger beim Zelt und beim Zugang, kaum bei ignorierten Richtungen (Äste, Strasse); die Orte kommen aus «Platz einrichten», sonst die Wegpunkte; Pause, solange jemand verfolgt wird. <b>Voll – zum Alarm drehen:</b> Bewegung am Bildrand, ein warmer Fleck im Wärmebild oder die Übersichtskamera → der Kopf dreht dorthin, folgt der Person und kehrt danach zur Grundstellung zurück. Ein Geräusch hat mit einem Mikrofon keine Richtung: der Kopf schaut nur zum «Zugang», wenn einer eingerichtet ist. <b>Aus – Parken:</b> die Kamera schaut weg (nach unten, einstellbar) – sichtbare Privatsphäre; beim Einschalten zurück. <b>Wertsachen-Blick:</b> alle 10–30 Minuten ein kurzer Blick auf die Wertsachen (aus «Platz einrichten», sonst die bewachten Dinge des Referenz-Scans), Vergleich wie beim Referenz-Scan → fehlt etwas zweimal hintereinander, kommt sofort ein Push («Velo fehlt»). <b>Sparsam:</b> bei knappem Akku oder tiefer Nacht (einstellbar, 1–5 Uhr) bleibt der Kopf bei der wichtigsten Richtung. <b>Gehtest:</b> der Kopf folgt dir; das Ergebnis zeigt mit rotem Kreuz, wo er dich verloren hat. <b>Wildtier-Modus</b> (automatisch mit «Wildbeobachtung»): Tieren langsam folgen, kein Voralarm, kein Licht, alle 15 s ein Foto. <b>Sabotage:</b> wird das Bild plötzlich schwarz oder anders, schaut der Kopf kurz links und rechts – der Push sagt dann «abgedeckt» oder «um etwa 30° verdreht». <b>Übersichtskamera:</b> eine feste Weitwinkel-Zusatzkamera als «Übersicht» wählen; ihre Bewegungen lenken den Kopf, die KI der Hauptkamera prüft. «Ausrichtung der Übersicht» in Grad oder «Kalibrieren»: den Kopf auf etwas richten, das sich in der Übersicht bewegt, dann den Schalter antippen. <b>Servo-Art:</b> 180 / 270 / 360°-Positions-Servos fahren nie über den Anschlag (Kabel); bei «Endlos-Drehung (360° endlos)» wird die Stellung nur aus Geschwindigkeit × Zeit geschätzt – einmal «als Mitte setzen», wenn der Kopf geradeaus schaut.</li>
<li><b>🛑 Servos wie beim Industrieroboter (Einstellungen → Kameras &amp; Kopf → «Servo-Bewegung &amp; Sicherheit», Seite Mehr → Werkzeuge → «Servos»):</b> <b>Rampen:</b> ein einziger Bewegungsplaner fährt jede Bewegung (Joystick, Knöpfe, Runde, Alarm, Referenz-Scan, Platz einrichten, Zeitraffer …) mit Beschleunigen – Fahren – Bremsen (Trapez-Profil), ohne Ruck und ohne Überschwingen; Höchstgeschwindigkeit und Beschleunigung pro Achse in °/s und °/s². Von der Ruhe aus starten und enden beide Achsen gleichzeitig (gerade Linie). Der Simulator bekommt jede Zwischenstellung. <b>⏹ Not-Aus:</b> roter Knopf auf der Live-Seite, im Fenster, auf der Seite «Servos», am Controller <b>Select 1,5 s halten</b> oder <code>POST /api/servo {"op":"estop"}</code>: bremst sofort (doppelte Verzögerung), hält dann (oder fährt langsam in die Parkposition, einstellbar), stoppt auch den Mover; alle Geräte zeigen «Not-Aus – gedrückt von iPhone …». Weiter erst mit <b>✅ Freigeben</b> (nur Administrator), auch nach einem Neustart. <b>Sichere Zustände:</b> I2C-Fehler (3 in Folge) oder ein PCA9685, der seine Einstellungen verloren hat (Spannungseinbruch), = Störung: Ausgänge aus bis «Freigeben». Unterspannung (vcgencmd get_throttled) oder eine hängende Kamera-Schleife (Watchdog) = Stopp, geht von selbst weiter; höchstens ein Push pro Stunde, nie die Sirene. Die Software-Grenzen werden ganz unten vor dem PWM nochmals geprüft. <b>Wer steuert?</b> Unter dem Joystick steht, welches Gerät den Kopf gerade steuert («Kopf wird gesteuert von: iPhone · Safari»); übernimmt ein anderes Handy, PC, das Fenster, der Controller oder der Simulator, erscheint kurz ein Hinweis. <b>📍 Teach-in:</b> «Positionen» – mit Pfeilen oder Joystick hinfahren, Namen eingeben («Zelt», «Eingang»), speichern; «Anfahren» fährt genau dorthin. Umbenennen, Reihenfolge, löschen, «in der Runde» an/aus, als Park- oder Grundstellung wählen, aus «Platz einrichten» übernehmen. Die Positionen sind die Wegpunkte der Patrouille. <b>Diagnose:</b> Fehlerspeicher (I2C, Spannungseinbruch, Grenzen, Unterspannung, Temperatur, Watchdog, Not-Aus), Betriebsstunden, gefahrene Grad und Bewegungen pro Servo (echt und Simulation getrennt), Wartungshinweise (z. B. «MG90S nach ~100 h Bewegung prüfen»), «Wartung erledigt», Export als JSON oder CSV.</li>
<li><b>🧹 Ein Ort pro Sache (Aufräum-Runde):</b> <b>Servos:</b> Mehr → Werkzeuge → «Servos» = eine Seite mit Positionen, <b>Test</b> (der frühere «Servo-Test») und Diagnose; im Fenster das Fenster «Servos» mit denselben drei Reitern. <b>Kurzbefehle fürs iPhone:</b> der Kurzbefehl-Schlüssel ist jetzt ein App-Schlüssel (Einstellungen → Sicherheit → App-Schlüssel), der nur die Adressen /k/… öffnet; ein alter Schlüssel wurde einmal übernommen (gespeichert nur als Fingerabdruck) – die gespeicherten Kurzbefehle laufen weiter. Ein neuer Schlüssel wird wie jeder App-Schlüssel nur einmal gezeigt (mit Kopieren und QR), und nur über die sichere Seite (https) erstellt. Jeder andere App-Schlüssel geht für /k/ auch. <b>Zonen:</b> neue Art «Nur melden» (eine Person darin gibt keinen Alarm, nur einen Eintrag und ab und zu eine Info-Nachricht) – der «öffentliche Weg» aus «Platz einrichten» ist jetzt so eine Zone und im Zonen-Editor sichtbar und änderbar. Jede Zone hat den Schalter «📌 Bleibt am Platz»: dann bleibt sie auf dem Boden, wenn sich der Kopf dreht (Privatsphäre und Schlafplatz immer). <b>Abschrecken:</b> Licht und Sirene sitzen auf dem Kopf – beim Abschrecken dreht er sie zur Person (zuletzt gesehen) oder sonst zum Zelt aus «Platz einrichten» (Schalter unter «Automatische Kopfbewegung»). <b>Spiel:</b> während einer Runde «Team gegen MoveEye» folgt MoveEye nicht und bewegt den Kopf nicht selbst (die Spieler steuern); danach geht es von selbst weiter. <b>Ansicht:</b> Ein- und Ausblenden im ☰-Menü gilt wie «◫ Ansicht» nur für dieses Gerät; im Fenster steht die Kamerasteuerung nur noch in «◫ Ansicht» (nicht mehr im Rechtsklick-Menü «Felder»). <b>Tierart:</b> die Einstellungen des Tierart-Modells stehen in einer Gruppe «Tierart» (wie «KI-Modell»). <b>Test-Feedback senden</b> steht unter Einstellungen → System & Updates → Einrichtung & Werkseinstellungen.</li>
<li><b>Videoquelle:</b> Pi-Kamera, USB- oder Netzwerkkamera. Weitere Kameras im Reiter <i>Kameras</i>.</li>
<li><b>Servo-Treiber</b> (Feineinstellungen): PCA9685 und Adresse, Kanäle.</li><li><b>🚜 Mover (Kettenfahrzeug):</b> steht MoveEye auf einem kleinen Kettenfahrzeug, erscheint ein zweiter, grüner Stick: hoch = vorwärts, runter = rückwärts, seitlich = an Ort drehen. Den Motortreiber (Motor HAT mit PCA9685 + TB6612, I2C 0x60) findet MoveEye von selbst – ohne ihn bleibt der Stick weg. Einstellungen unter Zusatzgeräte → Mover. Ohne neuen Befehl halten die Ketten nach 0,6 s an. Im 3D-Simulator: «Mover simulieren». In der Simulation lässt sich der Stick auch ohne Mover einblenden (Mover → «Simulation: den Stick auch ohne Mover … zeigen») – zum Ausprobieren der Bedienung.</li></ul>
</section>

<section id="thermal" data-icon="🌡"><h2>Wärmebild</h2>
<ul><li>Wärmebildkamera wählen (Thermal-90 oder USB), «Wärmebild überlagern» einschalten.</li>
<li><b>Ausrichten:</b> mit «Zoom» und «Verschieben» so einstellen, dass eine warme Person im Wärmebild genau auf der Person im Kamerabild liegt.</li>
<li><b>Wärme-Alarm:</b> warmer Körper in der Zone. «Nur bewegte» ignoriert warme Steine und Motoren.</li>
<li>Der Status zeigt die höchste gemessene Temperatur.</li></ul>
</section>

<section id="lightsound" data-icon="💡"><h2>Licht &amp; Ton</h2>
<h3>Licht</h3>
<ul><li>Weiss und Infrarot: Aus / Ein / Auto. «Auto» = bei Alarm nur nachts, bei Alarm Tag und Nacht, oder die ganze Nacht (nach Sonnenuntergang, berechnet aus Breiten-/Längengrad unter <i>Einrichtung</i>).</li>
<li><b>Bild:</b> «nachts grau» ist ideal mit der NoIR-Kamera.</li></ul>
<h3>Mikrofon</h3>
<ul><li>Gerät wählen, Pegel beobachten. <b>Geräusch-Alarm</b>: lauter als der Hintergrund um X dB, mindestens Y Sekunden.</li>
<li><b>🎧 Mithören</b>: Ton live auf dem Handy, Lautstärke pro Gerät.</li>
<li><b>Ton in den Aufnahmen</b>: Videos werden mit Ton gespeichert.</li></ul>
<h3>Lautsprecher</h3>
<ul><li>Eingebaut (USB) oder <b>Bluetooth</b>: «Bluetooth-Lautsprecher suchen» (Lautsprecher im Kopplungsmodus), dann «Verbinden».</li>
<li><b>Sirene bei Alarm</b> (nur wenn der Schutz an ist), Ton, Lautstärke, Dauer. Eigene Töne (.wav/.mp3) in <code>~/.config/motionwatch/sounds</code>.</li>
<li><b>🎙 Sprechen</b>: Knopf gedrückt halten. Braucht die sichere Seite <code>https://…:5001</code> (Handys erlauben das Mikrofon nur dort).</li></ul>
</section>

<section id="rec" data-icon="🎬"><h2>Aufnahmen &amp; Zeitraffer</h2>
<ul><li>Bei Alarm werden Videos (mit Vorlauf und Ton) und Schnappschüsse gespeichert.</li>
<li>Reiter <i>Aufzeichnungen</i>: ansehen, filtern, ⭐ Favoriten (werden nie automatisch gelöscht), mehrere als ZIP herunterladen, Statistik pro Tag.</li>
<li><b>Bild für andere Programme:</b> unter <i>Einstellungen → Web-Stream</i> «Bild für andere Programme» einschalten. Dann gibt es eine geheime Adresse für das Video (MJPEG) und ein Standbild, z. B. für Home Assistant, Frigate, Blue Iris oder VLC. <b>RTSP</b> zusätzlich: mediamtx installieren – am einfachsten mit dem Knopf «⬇ mediamtx installieren» unter <i>Apple Home</i> oder auf der Seite <i>GoPro</i> (feste, geprüfte Fassung, ca. 10 MB von github.com; von Hand: <code>https://github.com/bluenviron/mediamtx/releases</code>, Datei «linux_arm64» entpacken nach <code>~/mediamtx/</code>), dann «RTSP-Video» einschalten. RTSP braucht Rechenleistung.</li>
<li><b>Orte &amp; Karte:</b> Fotos und Videos mit GPS-Position (vom Handy oder fester Ort) bekommen einen Ort. Filter «Ort» zeigt nur einen Ort (oder «Ohne Ort»). 🗺 <i>Karte</i> zeigt alle Orte mit Anzahl; Punkt antippen → Vorschau, «Nur diesen Ort zeigen», ✎ umbenennen. Kartenhintergrund und Ortsnamen kommen von OpenStreetMap (abschaltbar unter <i>Einstellungen → Setup</i>).</li>
<li>Die ältesten Aufnahmen werden gelöscht, wenn der Ordner zu gross oder die Speicherkarte fast voll ist.</li>
<li><b>Zeitraffer:</b> alle N Minuten ein Foto von einer festen Position, daraus ein Video («Video erstellen»). Ein Alarm hat immer Vorrang. Die Zeitraffer-Videos erscheinen auch unter <i>Aufzeichnungen</i> (mit ⏱); der Typ «Zeitraffer» zeigt dort zusätzlich alle Einzelfotos.</li></ul>
</section>

<section id="diary" data-icon="🦊"><h2>Tagebuch, Nachtbericht &amp; Gäste</h2><p><b>🖼 Panorama-Bericht «Fehlende Gegenstände»:</b> Werkzeuge → Referenz-Scan, unten einschalten. Jeden Morgen (zur Zeit des Nachtberichts) ein Bild aus allen Richtungen des Referenz-Scans; darauf markiert, was in der Nacht verschwunden (rot), dazugekommen (grün) oder verändert (orange) ist – mit der Uhrzeit und «wieder da». Kommt als Push mit dem Bild, die letzten 14 bleiben unter Werkzeuge → Referenz-Scan. <b>🎮 Simulator-Tagebuch:</b> Im Tagebuch erscheint bei Simulation ein eigener Bereich: jeder Besuch (Menschen, Tiere, Autos) mit Uhrzeit, Licht, Wetter, Abstand, wie lange gut im Bild – und ob und wie schnell MoveEye erkannt hat; oben die Auswertung nach Art, Licht und Haltung.</p>
<ul><li><b>Tier-Tagebuch</b> (Reiter <i>Tagebuch</i>): von jedem Tier-Besuch wird das beste Bild automatisch gespeichert, mit Tierart, Datum und Dauer. Filtern nach Tierart, ★ = behalten, ⤴ teilen (z. B. WhatsApp), ⤓ herunterladen. Ältere Einträge werden nach der eingestellten Zeit gelöscht (★ nie).</li>
<li>Die KI kennt Vogel, Katze, Hund, Pferd, Schaf, Kuh, Bär (und ein paar exotische). Ein Fuchs erscheint meist als «Hund» oder «Katze», ein Wildschwein oft als «Schaf» oder «Bär».</li>
<li><b>Nachtbericht:</b> jeden Morgen (einstellbar, Standard 7 Uhr) eine Push-Nachricht: was in der Nacht (ab 20 Uhr) los war – Personen, Tiere, Geräusche, Wärmebild – mit dem besten Bild. «Jetzt senden» zum Ausprobieren. Einstellungen unter <i>Benachrichtigungen → Nachtbericht</i>.</li>
<li><b>Gast-Zugang</b> (<i>System &amp; Netz</i>): «Neuen Link erstellen», Gültigkeit wählen (2 h bis unbegrenzt), Link teilen. Gäste sehen nur das Live-Bild (mit Privatsphäre-Zonen), kein Passwort nötig, sie können nichts verstellen. «Gast-Zugang beenden» sperrt den Link sofort. Der Gast muss den Pi erreichen: im selben WLAN / Hotspot oder über Tailscale.</li>
<li><b>App-Symbol:</b> iPhone: in Safari <i>Teilen → Zum Home-Bildschirm</i>. Android: Chrome-Menü <i>⋮ → Zum Startbildschirm hinzufügen</i>. MoveEye öffnet sich dann wie eine App, ohne Browser-Leisten.</li></ul>
</section>

<section id="relay" data-icon="⚡"><h2>Relais &amp; Zeitplan</h2>
<ul><li><b>Relais:</b> Aus / Ein / Auto. Auto schaltet ein, solange der Auslöser zutrifft (Person, Bewegung, Voralarm, Wärme, Geräusch, Tierart …), plus Haltezeit.</li>
<li><b>Warnlampe bei Fernzugriff:</b> Relais auf Auto, Auslöser «Fernzugriff». Es ist an, solange jemand über Tailscale zuschaut – auch wenn der Schutz aus ist. Eine kleine LED (mit Vorwiderstand ca. 330 Ω) kann direkt an den GPIO, eine grössere Lampe über ein Relais-Modul.</li>
<li><b>Zeitplan:</b> schaltet Funktionen zu bestimmten Zeiten ein oder aus, z. B. nachts Schutz an, tagsüber Stromsparen. Auch «bei Sonnenuntergang» und Ausnahmedaten.</li></ul>
</section>

<section id="system" data-icon="⚙"><h2>System &amp; Netz</h2>
<ul><li><b>System:</b> CPU, Temperatur, Stromversorgung (Spannung, Unterspannung), freier Speicher, Version.</li>
<li><b>📜 Ereignisprotokoll:</b> alles wird sofort auf die Speicherkarte geschrieben (auch alle 15 Minuten eine Statuszeile mit CPU, Temperatur, WLAN, Speicher, Akku). «Ganzes Protokoll & Archiv» zeigt den heutigen Tag und jeden früheren Tag als eigene Datei (gepackt, 60 Tage aufbewahrt, einstellbar unter Einrichtung) – filtern, suchen, herunterladen.</li>
<li><b>🔐 Bedienmodus:</b> «Bedienmodus (Einstellungen sperren)» unter System – PIN festlegen (4–8 Ziffern), dann sind alle Einstellungen gesperrt. Bedienbar bleiben: Schutz ein/aus, Camping-Profil, die wichtigsten Schalter (Erkennung, Aufnahme, Benachrichtigungen, Stromsparen, Patrouille, Zeitraffer …), Licht, Kamera, Mithören/Sprechen, Aufnahmen ansehen. «Entsperren» mit der PIN; nach 5 falschen PINs 5 Minuten Pause.</li>
<li><b>⏸ Programm pausieren:</b> Dauer wählen (5 Minuten bis 12 Stunden) – MoveEye schaltet sich sofort aus (Aufnahme wird fertig gespeichert) und startet danach von selbst wieder. In der Zwischenzeit zeigt die Seite einen Countdown und «Jetzt starten». Während der Pause gibt es keine Überwachung und keine Alarme.</li>
<li><b>⏻ Pi ausschalten / ↻ neu starten:</b> laufende Aufnahme wird vorher fertig gespeichert. Strom erst trennen, wenn die grüne LED dunkel bleibt.</li>
<li><b>🔒 Web-Passwort</b>, <b>⬇ Einstellungen sichern / ⬆ laden</b> (die Datei enthält auch deine Zugangsdaten – privat aufbewahren).</li>
<li><b>WLAN:</b> Netze suchen und verbinden, gespeicherte Netze.</li>
<li><b>🌐 Fernzugriff (Tailscale):</b> unter System steht, ob Tailscale verbunden ist, die Adresse für unterwegs (http://100.…:5000/) und wer gerade von aussen zuschaut. Oben erscheint dann «🌐 Fern: Gerätename». Auf Wunsch kommt eine Push-Nachricht (Benachrichtigungen). Einrichten: <code>curl -fsSL https://tailscale.com/install.sh | sh</code>, dann <code>sudo tailscale up</code>, auf dem Handy die Tailscale-App mit demselben Konto.</li>
<li><b>Web-Stream:</b> Bildqualität und Breite – kleiner = weniger Daten über den Handy-Hotspot.</li>
<li><b>Einrichtung:</b> Standort (für Sonnenauf-/untergang), Anwesenheit, Warnungen (Temperatur, Speicher).</li>
<li><b>Automatisches Update:</b> «Neue Versionen automatisch installieren» einschalten und die Stunde wählen (Standard 12 Uhr). Installiert wird nur, wenn nichts los ist (Schutz aus, keine Aufnahme, keine Person – «auch wenn der Schutz an ist» erlaubt es auch bei Schutz an). Startet die neue Version dreimal nicht, kehrt MoveEye von selbst zur vorherigen zurück.</li>
<li><b>🔏 Signierte Updates:</b> jede Version ist mit dem geheimen Schlüssel des Entwicklers unterschrieben. MoveEye installiert nur Versionen mit gültiger Unterschrift – selbst wer in das GitHub-Konto eindringt, kann so kein fremdes Programm auf die Geräte bringen. In der Liste steht «🔏 signiert» oder «⚠ nicht signiert». Eigene, unsignierte Versionen nur mit «Auch nicht signierte Versionen annehmen».</li>
<li><b>Privates GitHub-Repository:</b> unter Updates zusätzlich den <b>GitHub-Schlüssel (Token)</b> eintragen – auf github.com unter Settings → Developer settings → Fine-grained tokens erstellen, nur für dieses Repository, Recht «Contents: Read-only». Der Schlüssel wird nur an GitHub gesendet und nie angezeigt.</li>
<li><b>Updates:</b> Quelle eintragen (Internet-Adresse einer versions.json oder ein Ordner/USB-Stick), «Nach Versionen suchen», Version wählen. Ältere Versionen bleiben für den Weg zurück. <b>Test-Modus</b> («Neue Versionen sofort holen»): schaut jede Minute auf GitHub und installiert eine neue Version gleich (auch wenn der Schutz an ist, nie während einer Aufnahme) – zum Testen, danach wieder ausschalten.</li></ul>
</section>

<section id="window" data-icon="🖥"><h2>Desktop-Fenster auf dem Pi</h2>
<table><tr><td>Doppelklick aufs Video</td><td>nur Video</td></tr><tr><td>⛶ / F11 / Esc</td><td>Video-Vollbild / ganze Seite als Vollbild / zurück</td></tr>
<tr><td>Strg+B</td><td>Reiter Einstellungen / zurück zu Live (das Fenster hat dieselben 6 Reiter wie die Webseite)</td></tr><tr><td>Strg+T / Strg+L</td><td>hell/dunkel, Sprache</td></tr>
<tr><td>Pfeiltasten / Pos1</td><td>Kamera bewegen / Mitte</td></tr><tr><td>Rechtsklick aufs Video</td><td>Felder ein-/ausblenden</td></tr></table>
<p>Die Einstellungen sind gleich gegliedert wie auf der Webseite. Der Knopf «Anleitung» öffnet diese Seite.</p>
</section>

<section id="tips" data-icon="🧭" class="tips"><h2>Tipps &amp; Tricks</h2>
<ul>
<li>🔍 <b>Einstellung suchen:</b> im Einstellungsbereich oben ins Suchfeld tippen (z. B. «Passwort», «Sirene», «WLAN») – alles andere verschwindet, die Treffer sind blau umrandet. ✕ oder Esc zeigt wieder alles.</li>
<li>💬 <b>Rückmeldung an den Entwickler:</b> das 💬 oben auf jeder Seite (auch im Fenster und im 3D-Simulator, dort unter «Mehr») oder Mehr → «Rückmeldung an den Entwickler». Art wählen (Fehler / Wunsch / Lob / Frage), auf Wunsch 1–5 Sterne «Wie zufrieden?» und «Bildschirmfoto mitschicken» (im Browser das aktuelle Live-Bild, im Fenster das Fenster, im Simulator sein Bild – Gesichter verpixelt). Version und Seite gehen immer mit. Anonym, ohne Absender. Ohne Internet wartet die Nachricht und geht später weg; der Dialog zeigt, wie viele noch warten («Jetzt senden»).</li><li>ℹ️ <b>Über MoveEye:</b> die Versionsnummer neben dem Logo antippen (Web und Fenster) oder Mehr → «Über MoveEye»: die Geschichte des Projekts, der Entwickler, eine Zeitleiste und ein paar Zahlen.</li>
<li>🎞 <b>Markierungen in Aufnahmen:</b> Aufnahme → «Markierungen in Aufnahmen und Alarmbildern»: dünne Eckmarken (Standard, das Gesicht bleibt frei), keine, oder rote Rahmen wie im Live-Bild.</li>
<li>⚡ <b>Schnellschalter neben dem Stick</b> (grün = an): 🌡 Wärmebild über das Live-Bild, 🏷 Objekte markieren, 💡 weisses Licht, 🔴 IR-Licht, 🎧 Mithören, ⚡ je Relais (ein / automatisch), 🎯 Person folgen, 🔄 Patrouille, ⏺ jetzt aufnehmen (max. 10 min, rot während der Aufnahme, nochmals tippen = stopp), 📷 Foto in die Aufnahmen. Grau = gerade nicht verfügbar (antippen zeigt warum); was es am Gerät gar nicht gibt, fehlt.</li>
<li>🕹 <b>Steuer-Stick im Vollbild</b> (Handy, Tablet, PC): das Bild füllt den ganzen Bildschirm, der Stick liegt durchsichtig unten rechts darüber. Nach 3 s ohne Berührung wird er blass, beim Berühren wieder deutlich. Daneben: ◎ Mitte, 🎧 Mithören; ⇆ oben neben ✕ legt den Stick auf die andere Seite.</li>
<li>🟢 <b>Übersicht in den Einstellungen:</b> der Pfeil eines Themas ist grün, wenn seine Hauptfunktion eingeschaltet ist (z. B. Nachtbericht, Zeitraffer, Sicherung), sonst grau. Der Pfeil einer Gruppe ist grün, wenn mindestens ein Thema darin läuft. Im Fenster auf dem Pi: grüner Titel.</li>
<li>📱 <b>SMS über LTE-Stick</b> (Benachrichtigungen → SMS): mit einem USB-LTE-Stick und SIM-Karte kommt der Alarm (Person, Sabotage, warmer Körper, Geräusch) als SMS – ab Werk nur, wenn kein Internet da ist. Funktioniert mit ModemManager (<code>sudo apt install modemmanager</code>), AT-Befehlen oder Huawei-HiLink-Sticks (192.168.8.1). Pause und Tageslimit schützen vor Kosten; «Test-SMS senden» prüft alles.</li>
<li>🎬 <b>Demo-Modus:</b> <code>python3 webcam_bewegung_X.py --demo</code> (für eine Online-Demo zusätzlich <code>--headless --port 8080</code>) zeigt eine gezeichnete Camping-Szene, in der ab und zu eine Person, ein Hund oder ein Bär vorbeikommt – Alarm, Aufnahme, Tagebuch und Abschreckung reagieren wie echt. Eigene Einstellungen (im Temp-Ordner), «DEMO» im Kopf, nichts am Computer wird verändert.</li>
<li>🏠 <b>MQTT / Home Assistant</b> (System &amp; Netz): Broker-Adresse (z. B. der Mosquitto-Add-on von Home Assistant), Benutzer und Passwort eintragen, «MQTT ein». Home Assistant zeigt MoveEye dann von selbst als Gerät: Alarmanlage (Schutz ein/aus), Person, Bewegung, Tier, Aufnahme, Akku, Temperatur und das letzte Alarmbild. Befehle auch über <code>motionwatch/&lt;id&gt;/cmd/arm</code> (ARM_AWAY / DISARM), <code>…/cmd/light_white</code> (on/off/auto).</li>
<li>🛰 <b>Mehrere Geräte:</b> Reiter Kameras → «Weitere MoveEye-Geräte»: Bild, Schutz/Alarm, Akku und letztes Ereignis jedes Geräts, einzeln oder alle zusammen den Schutz ein- und ausschalten. «Im Netzwerk suchen» findet Geräte im gleichen Netz und über Tailscale; Geräte mit Passwort brauchen dieses einmal.</li>
<li>⤴ <b>Teilen mit Logo:</b> Tagebuch-Bilder, Schnappschüsse, Aufnahmen und Zeitraffer (Knopf ⤴ in der Aufnahme-Ansicht) sowie das Bild im Nachtbericht bekommen unten rechts einen dezenten Streifen «MoveEye» mit Datum. Abschaltbar unter Aufnahme.</li>
<li>🦊 <b>Gezielte Abschreckung</b> (Licht &amp; Ton → Abschreckung): für Person, grosses Tier (Bär, Kuh, Pferd …), kleines Tier (Katze, Hund, Vogel) und warmen Körper (Wärmebild) je eine eigene Reaktion – Ton (neu: hohes Pfeifen, Knallen/Klatschen oder eigene Töne) und/oder Lichtblitze mit dem weissen Licht. Dauer und Pause einstellbar; «auch wenn der Schutz aus ist» z. B. für den Garten. Tiere brauchen die KI-Erkennung.</li>
<li>🚨 <b>Diebstahlschutz</b> (Alarm &amp; Camping): wenn der Schutz an ist gibt es eine dringende Push-Nachricht mit Bild und die Sirene, sobald die Kamera <b>abgedeckt oder weggedreht</b> wird, das Gerät <b>bewegt oder umgeworfen</b> wird (Bewegungssensor MPU-6050 an I2C 0x68, ca. 3 Fr., optional) oder der <b>Strom getrennt</b> wird (mit USV-Akku). Während sich der Kamerakopf selbst bewegt (Patrouille, Verfolgen, Joystick), lernt die Bildprüfung neu.</li>
<li>☁️ <b>Sicherung der Alarm-Aufnahmen:</b> Aufnahmen &amp; Zeitraffer → Sicherung. Fertige Alarm-Aufnahmen (Schutz an oder mit Person) gehen automatisch auf einen WebDAV-Ordner (Nextcloud: <code>https://…/remote.php/dav/files/BENUTZER/MotionWatch/</code> mit App-Passwort, Synology/QNAP-NAS, viele Clouds), in einen Ordner (USB-Stick, eingebundenes NAS) oder als Video zu Telegram. Ein Unterordner pro Tag. «Sicherung testen» prüft die Einstellungen.</li>
<li>🖥 <b>Sicherung des Simulators:</b> im Simulator System → Sicherung: «Jetzt sichern» (ZIP in Dokumente), in einen Ordner / auf einen USB-Stick oder «In die MoveEye-Sicherung senden» – dann steht es hier unter Sicherung als Eintrag «Simulator» (⬇ herunterladen, «Simulator wiederherstellen», nur der Besitzer). Dabei sind Spielstände, Einstellungen, Entdeckungsbuch, Fotos und Tagebücher, keine Zugangsdaten. Vor dem Wiederherstellen sichert der Simulator seinen jetzigen Stand (Eintrag «vorher»), dann startet er neu.</li>
<li>🧭 <b>Einrichtung:</b> erscheint beim ersten Öffnen der Seite (und nach «Auf Werkseinstellungen zurücksetzen») – zuerst die Frage «Schnell (ca. 5 Min.) oder ausgiebig?». Jeder Schritt lässt sich überspringen, «Später weitermachen» unter Einstellungen → System & Updates → Einrichtung & Werkseinstellungen. Mehr dazu im Kapitel «Einrichtung, Rundgänge und Tipps». «Kurzanleitung (QR)» ergibt eine Karte zum Ausdrucken mit QR-Codes für das eigene WLAN des Pi und die Seite. Im Fenster auf dem Pi: Reiter Mehr → «🧭 Einrichtung».</li>
<li>🔗 <b>Ein Symbol für zu Hause und unterwegs:</b> die Seite über die Tailscale-Adresse zum Home-Bildschirm hinzufügen (z. B. <code>http://NAME-DES-PI:5000</code> oder die 100.…-Adresse aus der Tailscale-App). Zu Hause verbindet Tailscale direkt im WLAN, unterwegs übers Internet – die Tailscale-App muss eingeschaltet sein. Nur im eigenen WLAN des Pi ohne Internet die lokale Adresse nehmen (z. B. <code>http://10.42.0.1:5000</code>). Oben zeigt «🌐 Fern», wenn du über Tailscale verbunden bist.</li>
<li>📱 <b>Wie eine App:</b> MoveEye auf den Home-Bildschirm legen (iPhone: Teilen → Zum Home-Bildschirm). Dann gibt es auch auf dem iPhone ein richtiges Vollbild. Oben rechts erscheint dort der Knopf <b>⟳</b> zum Neuladen; läuft nach einem Update eine neue Version, erscheint unten «Neu laden».</li>
<li>🦊 <b>Tierfotos sammeln:</b> KI-Erkennung eingeschaltet lassen, Kamera auf einen Futterplatz oder Wildwechsel richten – am Morgen im <i>Tagebuch</i> nachsehen.</li>
<li>🌙 <b>Vor der ersten Nacht testen:</b> Schutz einschalten, einmal durchs Bild laufen und prüfen: Push kommt an, Aufnahme ist da, Sirene/Licht reagieren.</li>
<li>🌳 <b>Fehlalarme durch Äste:</b> Bäume und Büsche als «Ignorieren»-Zone zeichnen und die Mindestgrösse etwas erhöhen. Bei Wind hilft die automatische Wind-Erkennung.</li>
<li>🐗 <b>Tiere vertreiben:</b> Sirene «bei Alarm» plus weisses Licht «bei Alarm, nur nachts» – das schreckt die meisten Tiere zuverlässig ab. Für die eigene Nachtruhe die Sirene kurz (5–10 s) einstellen.</li>
<li>🔴 <b>Infrarot und Spiegelungen:</b> IR-Licht nicht durch eine Scheibe oder nahe an eine Zeltwand richten – das blendet die Kamera.</li>
<li>🔇 <b>Stille Überwachung:</b> Sirene aus, nur Push-Nachrichten und Glocke im Browser – niemand am Platz wird geweckt.</li>
<li>🔋 <b>Strom sparen:</b> Camping-Profil (enthält Stromsparen), Bildbreite im Web-Stream kleiner, Mithören nur kurz. Eine Powerbank mit 5 V / 3 A oder mehr verwenden; bei «Unterspannung» das Kabel oder die Powerbank wechseln.</li>
<li>📶 <b>Wenig Datenvolumen:</b> Voralarm-Bild bleibt klein (640 px); Live-Bild nur öffnen, wenn nötig (der Pi sendet nur, wenn jemand zuschaut).</li>
<li>🎤 <b>Mikrofon:</b> ein Stück Schaumstoff als Windschutz verhindert Fehlalarme bei Wind. Die Servos stören nicht – der Geräusch-Alarm pausiert, solange sie sich bewegen.</li>
<li>🔊 <b>Bluetooth-Lautsprecher</b> schalten sich oft nach einiger Zeit selbst aus. Der Pi verbindet sie wieder, sobald sie an sind – für die Nacht einen Lautsprecher ohne Auto-Aus wählen.</li>
<li>🧭 <b>Kamera ausrichten:</b> mit dem Stick die beste Position suchen und als Wegpunkt bzw. als Zeitraffer-Position übernehmen.</li>
<li>🕒 <b>Falsche Uhrzeit</b> in den Aufnahmen: einmal die Seite mit dem Handy öffnen – der Pi übernimmt die Uhrzeit des Handys.</li>
<li>💾 <b>Wichtige Aufnahmen</b> mit ⭐ markieren – sie werden nie automatisch gelöscht.</li>
<li>🔁 <b>Neue Version ausprobieren</b> ohne Risiko: unter Updates jederzeit zur vorherigen Version zurückwechseln.</li>
<li>📱 <b>Glocke im Browser</b> nur auf einem Gerät einschalten, das nachts offen bleibt – sonst klingelt es überall.</li>
</ul></section>

<section id="privacy" data-icon="🔏"><h2>Datenschutz &amp; Sicherheit</h2>
<p><b>Grundsatz:</b> MoveEye arbeitet auf dem Gerät selbst. Bilder, Aufnahmen, Ton und Einstellungen bleiben auf der Speicherkarte – es gibt keine Hersteller-Cloud und kein Konto.</p>
<ul>
<li><b>Was auf dem Gerät gespeichert wird:</b> Aufnahmen und Schnappschüsse (Ordner «recordings», alte werden bei vollem Speicher gelöscht – Favoriten nie), Tier-Tagebuch (Bilder), Ereignisprotokoll (60 Tage, einstellbar), Einstellungen. Das Web-Passwort ist nur als sicherer Hash gespeichert.</li>
<li><b>Was das Gerät nur verlässt, wenn du es einschaltest:</b> Push-Nachrichten (ntfy / Telegram / Webhook – mit Bild, über deren Server), Web-Push (über Apple / Google / Mozilla, verschlüsselt), Sicherung der Clips (dein WebDAV / NAS / Telegram), MQTT (dein Broker), SMS (Mobilfunk), Updates (GitHub; nur signierte Versionen werden installiert), Fernzugriff (Tailscale, verschlüsselt).</li>
<li><b>Ton:</b> Mikrofon, Mithören und Ton in den Aufnahmen sind ab Werk aus. Gespräche aufzunehmen ist in vielen Ländern nur mit Einverständnis erlaubt.</li>
<li><b>Privatsphäre-Zonen</b> (Reiter Zonen): Bereiche wie Nachbars Garten, Weg oder Fenster werden schwarz übermalt – im Live-Bild, in Aufnahmen und Bildern.</li>
<li><b>Gäste-Links</b> zeigen nur das Live-Bild, sind befristet und lassen sich jederzeit ungültig machen.</li>
<li><b>Schutz vor Fremden:</b> Web-Passwort (beim Einrichten), Sperre nach 8 falschen Versuchen, Bedienmodus mit PIN, signierte Updates, Fernzugriff nur über Tailscale.</li>
</ul>
<p><b>Rechtliches (Schweiz: DSG, EU: DSGVO – keine Rechtsberatung):</b> Filme nur deinen eigenen Platz. Öffentlicher Grund, Wege und fremde Grundstücke gehören nicht ins Bild (sonst Privatsphäre-Zonen nutzen). Weise mit einem Hinweis («Videoüberwachung») auf die Kamera hin und informiere Mitreisende und Gäste. Auf Campingplätzen gilt zudem die Platzordnung. Aufnahmen nur so lange behalten wie nötig.</p>
</section>
<section id="faq" data-icon="🛠"><h2>Probleme lösen</h2>
<dl>
<dt>Die Seite lässt sich nicht öffnen</dt><dd>Ist das Handy im richtigen WLAN (eigenes WLAN des Pi oder dasselbe Netz)? Adresse mit <code>:5000</code> am Ende? Im eigenen WLAN immer <code>http://10.42.0.1:5000</code>.</dd>
<dt>Die Seite zeigt eine alte Version</dt><dd>Oben links steht die Version. Läuft noch eine alte Kopie (z. B. vom Autostart), das neue Programm einfach von Hand starten – es übernimmt. Danach Seite neu laden.</dd>
<dt>Kein Bild</dt><dd>Unter <i>Kamera &amp; Servos → Videoquelle</i> «Nach Kameras suchen». Pi-Kamera: Flachbandkabel prüfen.</dd>
<dt>Push-Nachrichten kommen nicht</dt><dd>«Test-Nachricht senden» und Status lesen. Bei ntfy: derselbe Server in App und Adresse. Ohne Internet (nur eigenes WLAN) können keine Push-Nachrichten verschickt werden – dann hilft die Glocke im Browser.</dd>
<dt>Autostart startet nicht</dt><dd>Im Terminal: <code>systemctl --user status motionwatch</code>. Einmalig <code>sudo python3 webcam_bewegung_X.py --allow-wifi</code> ausführen (erlaubt den Start ohne Anmeldung).</dd>
<dt>Bild nachts schwarz, aber Bewegungen werden markiert</dt><dd>Die Szene ist zu dunkel für die normale Kamera. «Im Dunkeln auch das sichtbare Bild aufhellen» (Erkennung → Schwachlicht) hellt es so weit wie möglich auf – bei völliger Dunkelheit hilft nur Licht: Infrarot-Lampe + NoIR-Kamera (unsichtbar) oder die weisse Lampe.</dd>
<dt>Viele Fehlalarme</dt><dd>Zonen zeichnen, Empfindlichkeit senken, Mindestgrösse erhöhen, «KI-Bestätigung» einschalten.</dd>
<dt>Servos zittern oder fahren an den Anschlag</dt><dd>PCA9685 verwenden (Servo-Treiber), Grenzen in Grad verkleinern, eigene 5-V-Versorgung für die Servos.</dd>
<dt>«Unterspannung»</dt><dd>Kürzeres/dickeres USB-C-Kabel oder stärkere Powerbank. Unterspannung kann Abstürze und kaputte Aufnahmen verursachen.</dd>
<dt>Kein Ton über Bluetooth</dt><dd>Lautsprecher an und in Reichweite? «Verbinden» erneut tippen. Das Programm muss als normaler Benutzer laufen (nicht mit sudo).</dd>
<dt>Sprechen geht nicht</dt><dd>Nur auf der sicheren Seite <code>https://…:5001</code>. Zertifikatswarnung einmal bestätigen und das Mikrofon erlauben.</dd>
</dl></section>

<section id="qr" data-icon="▦"><h2>QR-Codes</h2><p>Überall, wo MoveEye einen Link fürs Handy zeigt, steht daneben ein kleines <b>▦</b>. Antippen: der QR-Code gross, darunter der Link, «Kopieren» und «Drucken». Mit der Handy-Kamera scannen – fertig.</p>
<ul><li><b>Wo:</b> Push-Nachrichten (ntfy-Adresse), Gast-Zugang, Adressen von MoveEye (Heimnetz, Tailscale, https – bei der Tailscale-Zeile unter System), App-Schlüssel (nur einmal beim Erstellen), Bild für andere Programme, TV-Ansicht, Simulator-Tunnel (Adresse und Code für ein Tablet), Aufnahmen, «Adresse dieser Seite für Links».</li>
<li><b>ntfy:</b> Android – der Code abonniert das Thema direkt in der ntfy-App (ntfy://…). iPhone – die App kann das nicht; der Code öffnet das Thema im Browser, in der App dann «+» und das Thema eintippen.</li>
<li><b>Alle auf einer Seite:</b> Mehr → «QR-Codes». Geheime Codes sind verschwommen, bis man sie antippt; jeder lässt sich einzeln drucken. «Alle drucken» macht ein A4-Blatt mit Etiketten – geheime nur, wenn «Geheime Codes mitdrucken» angekreuzt ist.</li>
<li><b>Sicherheit:</b> QR-Codes gibt es nur für den Administrator (nicht für andere Benutzer und nicht über einen App-Schlüssel). Geheime Codes (Schlüssel, Stream-Adresse, ntfy-Thema, App-Schlüssel der Kurzbefehle) bleiben nicht im Browser-Speicher und stehen in keinem Protokoll. Wer einen geheimen Code scannt, hat Zugang – nur Vertrauten zeigen, Ausdrucke sicher aufbewahren.</li>
<li><b>Fenster:</b> Knöpfe «QR-Code …» bei Gast-Zugang, Web-Stream, Benachrichtigungen, Simulator (Tunnel) und beim App-Schlüssel; unter Einrichtung «Alle QR-Codes …». Dort auch «Bild speichern …» und – wenn ein Drucker eingerichtet ist – «Drucken».</li></ul></section>
<section id="setup" data-icon="🧰"><h2>Einrichtung auf dem Raspberry Pi</h2>
<p>Am einfachsten mit dem Einrichtungs-Skript (auf dem Pi im Terminal, ohne <code>sudo</code> davor):</p>
<pre>git clone https://github.com/DonElektro/MotionWatch.git
cd MotionWatch
bash werkzeuge/einrichten.sh</pre>
<p>Es installiert die Pakete, schaltet I2C, SPI und die Kamera ein und richtet Berechtigungen und Autostart ein (<code>--allow-wifi</code>, <code>--install-service</code>). Alles von Hand und ausführlich: <code>docs/Einrichtung_Raspberry_Pi.md</code>.</p>
<ul><li>I2C und SPI einschalten (<code>sudo raspi-config</code>), in <code>/boot/firmware/config.txt</code> unter <code>[all]</code>: <code>dtoverlay=spi0-0cs</code>.</li>
<li>Einmalig: <code>sudo python3 webcam_bewegung_X.py --allow-wifi</code> (WLAN, Uhrzeit, Autostart, Ausschalten, Watchdog).</li>
<li>Starten: <code>python3 webcam_bewegung_X.py</code> (Fenster + Webseite) oder <code>--headless</code> (nur Webseite).</li>
<li>Einstellungen, Protokoll, Töne: <code>~/.config/motionwatch/</code> – bleiben bei neuen Versionen erhalten.</li><li>Piper-Stimme (natürliche Ansagen): braucht <code>espeak-ng</code> (oben dabei); die Laufzeit onnxruntime (pip, etwa 15 MB) und die Stimme lädt MoveEye selbst auf Knopfdruck (Einstellungen → Licht &amp; Ton → Lautsprecher).</li></ul>
</section>
</div>
    <div lang="en"><section id="start" data-icon="🚀"><h2>Quick start: the first 10 minutes</h2>
<ol>
<li><b>Connect the power.</b> After about a minute MoveEye is ready (with autostart it starts by itself).</li>
<li><b>Connect the phone.</b> Either the Pi is in the same Wi-Fi as the phone (e.g. the phone hotspot), or you join the <b>own Wi-Fi of the Pi</b> (name «MoveEye», older devices «MotionWatch»; the password is shown under <i>Alarm &amp; camping → Switches</i>).</li>
<li><b>Open the page:</b> in the own Wi-Fi <code>http://10.42.0.1:5000</code>, otherwise <code>http://&lt;address-of-the-pi&gt;:5000</code>. The address also comes as a push message when the Pi joins a network.</li>
<li><b>Set a password.</b> The page asks for it at the first visit; then the browser asks once (any user name).</li>
<li><b>Set up push messages</b> (<i>Notifications</i>) and check them with «Test notification».</li>
<li><b>Draw zones</b> (tab <i>Zones</i>): areas to ignore (road, trees in the wind).</li>
<li><b>Arm:</b> tap 🛡 at the top or <i>Alarm &amp; camping → Switches → Arm</i>. The countdown gives you time to leave the area.</li>
</ol>
<div class="tip">💡 <b>Tip:</b> save the page as a bookmark or as an icon on the home screen of the phone («Add to Home Screen»).</div>
</section>

<section id="live" data-icon="📺"><h2>The live page</h2><p id="puls-help"><b>Pulse under the version number:</b> it is on every page that shows the version number at the top and beats green with every new answer of the Pi. Orange and still = no data for 3 s, red and flat = none for 8 s, then the seconds stand in place of the number (e.g. «12 s»).</p><p><b>The 6 tabs:</b> <b>Live</b> (picture, joystick, quick switches) · <b>Protection</b> (Off / Watchful / Full, «Guard tonight», what happens at an alarm, theft protection, schedule, below it «Zones») · <b>History</b> (recordings, diary, log) · <b>Settings</b> (camera &amp; head, detection, light &amp; sound, displays &amp; buttons, extra devices, device &amp; battery, network &amp; access, questions &amp; assistants, display &amp; language, system &amp; updates – see «Settings: everything in one place») · <b>Simulator</b> · <b>More</b> (e.g. manual, build yourself, weather, map, digital backpack, game corner and more). On top of Protection the chain «person → push → light → recording → siren» shows what is switched on; tap a step to change it. «Simple / Expert» is at the top of the settings.</p><p><b>🎯 Follow:</b> one switch for everything: the camera keeps what is detected in the middle of the picture – persons first, otherwise animals and things that really go somewhere. It turns by the angle the object has from the middle and waits for the new picture (no swinging). In the simulator the same switch is called «Verfolgen». Steering by hand pauses following for a moment.</p><p><b>◫ View:</b> the button at the top right of the picture. Ready-made views (just watching / operating / setting up), portrait or landscape, picture size and «size of text and buttons» (60–160 %, like a resolution – the picture always stays fully visible). «✏️ Edit» is the one way to arrange: move cards with ▲ ▼ or hide them with ✕, tap a quick switch = favourite ★ (max. 8, the others behind «… more»), order and hide in the list below. This is stored for this device; «Use for all devices» stores the arrangement on MoveEye as the default for devices without their own. Without a pan / tilt head there is no joystick and «Calibrate» is under «… more». In the window: ◫ in the camera control or right click on the picture.</p><p><b>🎮 Controller view (phone and tablet):</b> the button 🎮 at the top right of the picture or «◫ View → Open the controller view». When a Bluetooth or USB controller connects to the phone or tablet, MoveEye asks whether to open it. Full screen: upright the live picture on top and the simulator picture below, sideways next to each other; a long tap on a picture or <b>Select</b> swaps them. Without the simulator only the live picture. In the simulator picture: one finger = turn the view, two fingers = zoom, double tap = next view (head camera → from above → behind the mover). The slim bar at the bottom (lamp, IR, thermal, night vision, marks, photo, record, follow; the rest behind «…») hides after 4 s, a tap shows it again. <b>Controller:</b> left stick = turn / tilt the head (like the joystick, real servos and the simulator), L3 = centre · right stick = drive the mover (up = forward, sideways = steer) – a real mover later, the simulator's mover in the simulation; the view follows behind the mover. Without a mover the right stick moves the simulator view · hold R1 + right stick = turn the view · L1 / R1 short = zoom out / in (L2 zooms out too; R2 is the shutter 🎯) · R3 = next view (behind the mover, driver, from above) · A photo, B record, X lamp, Y follow · D-pad ← → choose a button, ↑ press it, ↓ help · Start = bar on / off, hold 1 s = leave. Stored on this device only.</p><p><b>🎯 Shutter:</b> when a person instead of the AI steers the camera («Team gegen MoveEye» in the 3D simulator, the guard at the phone or at the simulator PC), the picture shows a crosshair in the middle – the circle is the hit area (easy = big, hard = small). Aim the middle of the picture at a player and press the round 🎯 button at the bottom right of the picture (or <b>R2</b> on the controller). Hit: a photo with crosshair, time and name in the game report, an alarm like with the AI (light and siren in the simulator, a push only into the test inbox), the player goes back to the start, points for the guard (more for near and fast). Miss: a false alarm, −50 points and the shutter is locked for 3 s (ring). With the simulator R2 in the controller view is a shot at the middle outside a round too.</p>
<h3>Header</h3>
<p>Top left: name and <b>version</b>. Small badges show only what matters right now; things in their normal state (no rain, light ok …) are not shown.</p>
<table><tr><td>🛡 Armed / disarmed</td><td>Alarms on or off. Tap to switch.</td></tr>
<tr><td>Persons · ● REC</td><td>What the camera sees now, whether it is recording.</td></tr>
<tr><td>⛺ 🔋 ⏱ 💡 🌡 🔄 📡</td><td>Features that are on: camping, power saving, timelapse, light, thermal, patrol, own Wi-Fi.</td></tr>
<tr><td>⚠ ⚡ 💾</td><td>Warnings: no password, under-voltage, memory almost full.</td></tr>
<tr><td>CPU · FPS</td><td>Load and temperature of the Pi, pictures per second.</td></tr></table>
<p>Right: 🔔 alarm sound in the browser, ☰ view (show / hide badges), ⛶ full screen (video only, ✕ top right to go back – works on iPhone too), ☀ light/dark, DE/EN, ▲ hide the header.</p>
<h3>Picture and controls</h3>
<ul><li><b>Stick:</b> drag with the finger – the further, the faster. The small ring shows where the camera looks. «Centre» moves to the middle.</li>
<li>Manual control pauses tracking and patrol for a few seconds.</li>
<li><b>Lights:</b> white and infrared Off / On / Auto.</li>
<li><b>Relays:</b> each relay Off / On / Auto with a trigger.</li>
<li><b>🎧 Listen</b> and <b>🎙 Hold to talk</b> appear when a microphone / loudspeaker is chosen.</li>
<li>Double-click the picture: video only; double-click again: back.</li></ul>
</section>

<section id="alarm" data-icon="🛡"><h2>Alarm &amp; camping</h2><p><b>🛡 Protection:</b> at the top of «Camping / protection» one level instead of many switches: <b>Off</b> · <b>Watchful</b> (persons and sabotage to the phone, no siren) · <b>Full protection</b> (plus guarded things of the reference scan, GPS tracking and the siren when nobody switches off). The <b>protection assistant</b> asks three things (what, when, how to react) and sets everything. The <b>traffic light</b> shows what is missing, with «Fix». <b>PIN for switching off</b>: no «off» without the PIN; 3 wrong PINs raise a theft alarm. <b>Test the protection</b> checks camera, push, loudspeaker, reference scan – with the simulator also covering the camera and a person. Under «More»: siren after 10–120 s and «on automatically when my phone is gone». The Bluetooth loudspeaker is quick to reach below the modes, the disco light folded away below it.</p><p><b>Mode:</b> one switch for the whole device, at the top of «Camping / protection» (also in the window): ⛺ camping guard · 🔥 campfire games (game corner open, the guard watches on sparingly; back to the camping guard at the set time or when the battery gets low) · 🎮 gamer (only with mains power: power mode, all games, guard if you want; on battery back to the campfire games) · 🏠 home · 🦌 wildlife watching (no siren, no light by itself) · 🌙 night guard · 🔕 transport. «Own settings» brings everything back as it was before the first mode.</p><p><b>📺 TV view and internet from the phone:</b> Below the mode, «Show on the HDMI» puts a big game page on the TV at the Pi (Raspberry Pi OS with desktop and Chromium needed): left the picture of the simulator or the camera, right the game wizard, the QR code to join, the time, the players and the ranking. In the campfire and gamer mode it starts by itself. Any other screen in the same network can open the link too. A phone on the USB cable (Android «USB tethering», iPhone «Personal Hotspot») gives MoveEye internet – the own Wi-Fi (game network) gets it too.</p><p><b>📶 Network check and 🛈 product page:</b> Tools → «Network check of the players» measures reaction time, jitter, losses, download and upload from every phone to MoveEye; phones in the game corner measure by themselves, all others with the QR code. When MoveEye is the Wi-Fi itself, the signal of every phone is added, with tips for weak connections. Tools → «Product page for guests» shows your MoveEye homepage to everybody in the same Wi-Fi, without login and without internet (QR code, also on the TV view). Questions from the form arrive as a push message.</p><p><b>🖥 The simulator as helper:</b> <b>AI helper</b> (Tools): when MoveEye also runs on the PC (in the 3D simulator «Start MoveEye on this PC»), the PC does the detection for the Pi - the Pi finds it by itself and does it again itself when the PC is gone. <b>TV mode</b>: key T in the simulator or «TV mode in the 3D simulator» below the mode. In the tab Simulator: <b>Aufstell-Planer</b> (where MoveEye should stand, blind spots, take over the patrol), <b>alarm replay in 3D</b>, <b>AI test with simulator pictures</b> (how well does the AI see at night, in rain, fog? with training pictures as ZIP). In the network check: <b>walk round</b> - a map where the Wi-Fi is good.</p><p><b>📖 Almanac, 🪩 disco light, 🔒 tunnel, 🎮 games:</b> Tools → «Survival almanac» (German): camping tips to look up or read in the evening, offline, with search, reading aloud and light / dark / red light like everywhere in MoveEye (/almanach/, also for guests). Below the mode: «Disco light» - the white light flashes with the music (microphone) or a fixed tempo, at most 3 times a second, an alarm comes first. Tab Simulator → «Simulator behind a firewall»: a simulator on a PC without admin rights connects to MoveEye itself with address and code. The game collection is split into touch games and games with on-screen buttons.</p>
<ul><li><b>Armed / disarmed:</b> only when armed there are alarms, push messages, siren and recordings. The countdown gives you time to leave; «Arm now» skips it.</li>
<li><b>⛺ Mode «Camping» (before «camping profile» / «camping guard»):</b> one switch for everything: own Wi-Fi on, the camera stays where it is, alarms, recordings and power saving on, armed after the countdown. Switching it off restores your settings.</li>
<li><b>Own Wi-Fi (hotspot):</b> the Pi makes its own Wi-Fi – works without a mobile network. Name and password under <i>Protection &amp; network</i>.</li>
<li><b>Network:</b> «Automatic» tries known networks first (e.g. the phone hotspot: internet + push messages), otherwise it switches the own Wi-Fi on.</li>
<li><b>Autostart:</b> MoveEye starts by itself at power-on, without a screen.</li>
<li><b>Power saving:</b> few pictures per second while all is quiet – full speed at once at the first movement, a noise or when somebody watches.</li>
<li><b>🔋 UPS battery (Geekworm X1206 V2.0, 4 × 21700 in parallel):</b> found by itself (I2C 0x36, mains via GPIO 6). Older devices: Waveshare UPS HAT (E) (0x2D) or older UPS HAT with INA219 (0x42) – also found. The header shows 🔌 on mains power or 🔋 % and time left on battery. If it says «Mains or battery? Unclear», MoveEye cannot read the power source of the X1206: if the battery falls meanwhile, it counts as on the battery, with warning, saving and shutdown. A push message at a power cut and when power is back, a warning at 20 %, a clean shutdown at 8 % (adjustable). For the older UPS HAT and the X1206 enter the capacity of one cell under Battery (e.g. 3450 mAh, 21700 mostly 4000–5000 mAh); the UPS HAT (E) reports % and time left by itself. With the X1206 GPIO 6 and 16 belong to the board: never wire the charge LED or the buttons there (new: GPIO 13 and 12); charge with 9–18 V at the DC socket of the X1206. If a charge LED or the button «Protection» is still on GPIO 6 / 16, MoveEye moves it once to 13 / 12 with the X1206 (a line in the log). In the settings the cell is called 21700 or 18650 depending on the model (up to 6000 mAh); the field «UPS HAT (A/B/C): address» only shows where it is used. If the chosen board does not answer, the battery card says why (e.g. «Geekworm X1206 does not answer on I2C 0x36 – I2C switched on? …»).</li>
<li><b>🔋 Battery:</b> enter the capacity of the powerbank (mAh, as on the label), press «Battery is full now» after charging. The header then shows e.g. «🔋 62 % · 14 h». At 15 % a push message comes. It is an estimate from what the Pi uses (powerbanks do not report their charge).</li>
<li><b>Clock from the phone:</b> without internet the Pi takes the time from the phone, so recordings have the right time.</li></ul>
<p><b>🧭 Reference scan:</b> Tools → «Reference scan» guides you in four steps: set up and align the camera, set the grid (directions, heights, photos per direction), take the reference, compare. MoveEye drives the head through all directions. The report shows reference and now side by side for every direction: red = missing, blue = new, orange = changed. Compare by hand, when armed or every N minutes (Settings → Alarm &amp; camping → Reference scan), with a push message if you like. In the 3D simulator the buttons «MoveEye: Referenz-Scan» and «Mit Referenz vergleichen» start the same; «Testhilfe: Velo wegnehmen» shows how a missing thing is reported.</p><p><b>🛡 Guard things, day and night:</b> Tap a reference photo, drag a box over a thing (bike, grill …) and name it. If it is missing at a comparison, the alarm comes at once. In the dark the scan saves its own night reference (infrared picture); the comparison always uses the fitting one. In the simulator: «Nacht-Test» (reference by day, comparison at night), «Gegenstände» → «Platz &amp; Umgebung» → «Bewachte Sachen» (take away bike, tent, table, cool box, grill), sabotage test (cover the camera, turn the head away), and in the Aufstell-Planer «Hierhin stellen + Referenz-Scan».</p></section>

<section id="notify" data-icon="🔔"><h2>Notifications</h2>
<ul><li><b>📲 Web push (no app):</b> Notifications → «Switch on on this device». Needs https: under Notifications «Switch on https over Tailscale» (allow «HTTPS Certificates» once in the Tailscale admin page), then open the page via <code>https://NAME.….ts.net/</code>. iPhone / iPad: add this https page to the home screen and switch it on from there. Works besides ntfy / Telegram.</li>
<li><b>ntfy</b> (recommended): install the app, subscribe to a topic, enter the address (e.g. <code>https://ntfy-me.com/&lt;your-topic&gt;</code>) as «Webhook / ntfy URL», type «ntfy». The app must use the same server as the address.</li>
<li><b>Telegram</b> or a <b>webhook</b> (e.g. Home Assistant) work too.</li>
<li><b>Pre-alarm:</b> a short message with a small picture at the first movement, before a person is confirmed.</li>
<li><b>Message texts:</b> own titles and texts with placeholders {name} {time} {date} {count} {camera} {link} {db}. Empty = standard text.</li>
<li><b>«Address of this page for links»:</b> a tap on the message opens the page.</li>
<li><b>🔔 Alarm sound in the browser:</b> tap the bell at the top and «Sound on». The page must stay open (also in the background).</li></ul>
<div class="tip">💡 <b>Tip:</b> after every change: «Test notification». If nothing arrives, the reason is under «status» and in the event log.</div>
</section>

<section id="detect" data-icon="🎯"><h2>Detection</h2>
<ul><li><b>🎯 Improve detection:</b> an assistant in 5 steps (Settings → Detection or the simulator centre): check, how thorough (quick / day + night), MoveEye measures itself in the 3D simulator and tries changes, result before → after (with «Undo»), then keep it up (auto-tuner, training night, weekly check, false alarm learning). Only one test runs at a time; the auto-tuner pauses meanwhile. The single tools (A/B comparison, thresholds automatic …) are under «Expert».</li>
<li><b>Sensitivity</b> and <b>min. object size</b> are the most important settings against false alarms.</li>
<li><b>AI detection</b> recognises persons, animals and vehicles. «Motion persons need AI confirmation» = fewer false alarms, a little slower.</li>
<li><b>🧠 Own AI model</b> (Settings → AI detection → «AI model»): <i>Standard (SSD)</i> is the well-known model (≈ 70 MB, 90 things). <i>Own (MoveEye model)</i> is a small YOLO model (≈ 12 MB) trained on GitHub only for MoveEye, from simulator training packs and your labelled alarm pictures («What was that?»): person, animal, vehicle. «Download own model» fetches the newest one from the GitHub release «ki-modell» and checks its sha256. Below it: which model runs, its version and quality (mAP50). If the file is missing or does not run on the Pi, MoveEye goes back to the standard model by itself. The certainty sliders keep their meaning (0.5 = the best threshold of the training). Train again: GitHub Actions → «KI-Modell» → «Run workflow» (see the folder <code>ki_training/</code>).</li>
<li><b>Zones</b> (tab <i>Zones</i>): «Ignore» for trees, road, tent wall; «Only here» when only one area counts.</li>
<li><b>Privacy zone</b> (tab <i>Zones</i>): the area is painted black right after the camera – in the live picture, recordings, photos, timelapse and for guests. For a neighbour's tent, a path, other people's windows. Important for data protection: do not film strangers and public ground all the time.</li>
<li>Rain, wind, shadows and low light are detected and handled automatically (fine-tuning). At dusk, low light only switches after a waiting time (default 30 s) and only switches off again when it is a little brighter – so it does not flip to and fro. MoveEye recognises <b>fog</b> by itself (bright, grey picture with little contrast; surer with weather data): it then lifts the contrast before the AI, the thermal camera counts by day too, the header shows «🌫 Fog – view limited» and there is no sabotage alarm «camera turned». At <b>dusk</b> and in <b>strong wind</b> a person is reported only after 2–3 hits in a row (at most about 1 s later; switch «At night stricter»).</li>
<li><b>Auto-tune</b> learns the scene; «Recalibrate» after big changes (scene empty).</li></ul>
</section>

<section id="camera" data-icon="📷"><h2>Camera &amp; servos</h2>
<ul><li><b>Limits:</b> how far the camera may pan / tilt (degrees from the middle) – protects cables and housing.</li>
<li><b>Follow person:</b> the camera follows a detected person.</li>
<li><b>Patrol:</b> the camera moves between waypoints (waypoint = current position, pan and tilt, «+ Waypoint»; shown e.g. as 24/60 = 24 % left–right, 60 % down–up). The 🔄 button steps on with each tap: off → back and forth (1-2-3-2-1) → round trip (1-2-3-1) → off.</li>
<li><b>🤖 Automatic head movement (Settings → Cameras &amp; head):</b> the head turns by itself – but only one mover at a time: by hand (joystick) &gt; alarm / follow &gt; walk test &gt; quick look at the valuables &gt; round &gt; parking. While the simulator has a task (test run, test bench …) the automatic moves wait. <b>Smart round (switch «smart» directly below «Patrol», only when «Patrol» is on – otherwise the head stays at its home position):</b> longer at the tent and the access, hardly at ignored directions (branches, road); the places come from «Platz einrichten», otherwise the waypoints; it pauses while somebody is followed. <b>Full – turn to the alarm:</b> movement at the edge of the picture, a warm spot of the thermal camera or the overview camera → the head turns there, follows the person and goes back home afterwards. With one microphone a noise has no direction: the head only looks at the «access» if one is set up. <b>Off – parking:</b> the camera looks away (down, adjustable) – visible privacy; back when switched on. <b>Quick look at the valuables:</b> every 10–30 minutes (from «Platz einrichten», otherwise the guarded things of the reference scan), compared like the reference scan → missing twice in a row = a push at once («bike missing»). <b>Saving:</b> battery low or deep night (adjustable, 1–5 h): the head stays at the most important direction. <b>Walk test:</b> the head follows you; the result shows with a red cross where it lost you. <b>Wildlife mode</b> (automatic with «Wildlife watching»): follow animals slowly, no pre-alarm, no light, a photo every 15 s. <b>Sabotage:</b> when the picture suddenly goes black or changes, the head looks left and right – the push then says «covered» or «turned by about 30°». <b>Overview camera:</b> choose a fixed wide-angle extra camera as «overview»; its movements steer the head, the AI of the main camera checks. «Overview: where it looks» in degrees or «Calibrate»: point the head at something that moves in the overview, then tap the switch. <b>Servo kind:</b> 180 / 270 / 360° positional servos never pass their end stop (cable); with «continuous rotation (360° endless)» the position is only estimated from speed × time – «set as the middle» once when the head looks straight ahead.</li>
<li><b>🛑 Servos like an industrial robot (Settings → Cameras &amp; head → «Servo motion &amp; safety», page More → Tools → «Servos»):</b> <b>Ramps:</b> one motion planner drives every move (joystick, buttons, round, alarm, reference scan, place setup, timelapse …) with accelerate – cruise – brake (trapezoid profile), no jerk, no overshoot; max. speed and acceleration per axis in °/s and °/s². From rest both axes start and arrive together (straight line). The simulator gets every intermediate position. <b>⏹ Emergency stop:</b> red button on the live page, in the window, on the page «Servos», on the controller <b>hold Select 1.5 s</b> or <code>POST /api/servo {"op":"estop"}</code>: brakes at once (twice the deceleration), then holds (or drives slowly to the parking position, setting), stops the mover too; every device shows «Emergency stop – pressed by iPhone …». Moving again only after <b>✅ Release</b> (administrator only), also after a restart. <b>Safe states:</b> I2C errors (3 in a row) or a PCA9685 that lost its settings (brown-out) = fault: outputs off until «Release». Under-voltage (vcgencmd get_throttled) or a hanging camera loop (watchdog) = stop that clears by itself; at most one push an hour, never the siren. The software limits are checked once more at the lowest level before the PWM. <b>Who steers?</b> Below the joystick: which device steers the head right now («The head is steered by: iPhone · Safari»); when another phone, PC, the window, the controller or the simulator takes over, a short notice appears. <b>📍 Teach-in:</b> «Positions» – drive there with the arrows or the joystick, enter a name («Tent», «Entrance»), save; «Go» drives exactly there. Rename, order, delete, «in the round» on/off, choose as parking or home position, take over from «Set up the place». The positions are the waypoints of the patrol. <b>Diagnosis:</b> fault memory (I2C, brown-out, limits, under-voltage, temperature, watchdog, emergency stop), operating hours, degrees travelled and moves per servo (real and simulation apart), maintenance hints (e.g. «check the MG90S after ~100 h of movement»), «Maintenance done», export as JSON or CSV.</li>
<li><b>🧹 One place per thing (clean-up round):</b> <b>Servos:</b> More → Tools → «Servos» = one page with positions, <b>test</b> (the former «Servo test») and diagnosis; in the window the window «Servos» with the same three tabs. <b>iPhone shortcuts:</b> the shortcut key is an app key now (Settings → Security → App keys) that opens only the addresses /k/…; an old key was taken over once (stored only as a fingerprint) – the saved shortcuts keep working. A new key is shown only once like every app key (with copy and QR) and is made only over the secure page (https). Every other app key works for /k/ too. <b>Zones:</b> new kind «Only report» (a person inside gives no alarm, only a log line and now and then an info push) – the «public path» of «Set up the place» is such a zone now, visible and editable in the zone editor. Every zone has the switch «📌 Stays on its place»: it stays on the ground when the head turns (privacy and sleeping place always). <b>Deterrence:</b> light and siren sit on the head – when deterring it turns them to the person (last seen) or else to the tent of «Set up the place» (switch under «Automatic head movement»). <b>Game:</b> during a round «Team gegen MoveEye» MoveEye does not follow and does not move the head by itself (the players steer); afterwards it goes on by itself. <b>View:</b> showing and hiding in the ☰ menu is for this device only, like «◫ View»; in the window the camera control is only in «◫ View» (no longer in the right-click menu «Panels»). <b>Animal species:</b> the settings of the species model are in one group «Animal species» (like «AI model»). <b>Send a test feedback</b> is under Settings → System & updates → Setup & factory settings.</li>
<li><b>Video source:</b> Pi camera, USB or network camera; more cameras in the tab <i>Cameras</i>.</li>
<li><b>Servo driver</b> (fine-tuning): PCA9685, address, channels.</li><li><b>🚜 Mover (tracked vehicle):</b> when MoveEye sits on a small tracked vehicle, a second, green stick appears: up = forward, down = back, sideways = turn on the spot. The motor driver (Motor HAT with PCA9685 + TB6612, I2C 0x60) is found by itself – without it the stick stays away. Settings under Extra devices → Mover. Without a new command the tracks stop after 0.6 s. In the 3D simulator: «Mover simulieren». In the simulation the stick can also be shown without a mover (Mover → «Simulation: show the stick even without …») – to try out the controls.</li></ul>
</section>

<section id="thermal" data-icon="🌡"><h2>Thermal camera</h2>
<ul><li>Choose the thermal camera (Thermal-90 or USB), switch on «Overlay the thermal picture».</li>
<li><b>Align:</b> with «zoom» and «shift» so that a warm person in the thermal picture lies exactly on the person in the camera picture.</li>
<li><b>Thermal alarm:</b> a warm body in the zone; «only warm bodies that move» ignores warm stones and engines.</li>
<li>The status shows the highest temperature measured.</li></ul>
</section>

<section id="lightsound" data-icon="💡"><h2>Light &amp; sound</h2>
<h3>Lights</h3>
<ul><li>White and infrared: Off / On / Auto. «Auto» = at an alarm only at night, at an alarm day and night, or the whole night (from sunset, computed from latitude / longitude under <i>Setup</i>).</li>
<li><b>Picture:</b> «grey at night» is ideal with the NoIR camera.</li></ul>
<h3>Microphone</h3>
<ul><li>Choose the device, watch the level. <b>Noise alarm</b>: louder than the background by X dB for at least Y seconds.</li>
<li><b>🎧 Listen</b>: live sound on the phone, volume per device.</li>
<li><b>Sound in the recordings</b>: videos are saved with sound.</li></ul>
<h3>Loudspeaker</h3>
<ul><li>Built-in (USB) or <b>Bluetooth</b>: «Search Bluetooth loudspeakers» (speaker in pairing mode), then «Connect».</li>
<li><b>Siren at an alarm</b> (only when armed), sound, volume, duration. Own sounds (.wav/.mp3) in <code>~/.config/motionwatch/sounds</code>.</li>
<li><b>🎙 Talk</b>: hold the button. Needs the secure page <code>https://…:5001</code> (phones only allow the microphone there).</li></ul>
</section>

<section id="rec" data-icon="🎬"><h2>Recordings &amp; timelapse</h2>
<ul><li>At an alarm, videos (with pre-roll and sound) and snapshots are saved.</li>
<li>Tab <i>Recordings</i>: watch, filter, ⭐ favourites (never deleted automatically), download several as ZIP, statistics per day.</li>
<li><b>Picture for other programs:</b> under <i>Settings → Web stream</i> switch on «Picture for other programs». You get a secret address for the video (MJPEG) and a still picture, e.g. for Home Assistant, Frigate, Blue Iris or VLC. <b>RTSP</b> too: install mediamtx – easiest with the button «⬇ Install mediamtx» under <i>Apple Home</i> or on the page <i>GoPro</i> (fixed, checked version, about 10 MB from github.com; by hand: <code>https://github.com/bluenviron/mediamtx/releases</code>, unpack the «linux_arm64» file to <code>~/mediamtx/</code>), then switch on «RTSP video». RTSP needs CPU power.</li>
<li><b>Places &amp; map:</b> photos and videos with a GPS position (phone or fixed place) get a place. The filter «Place» shows one place only (or «Without location»). 🗺 <i>Map</i> shows all places with their count; tap a point → preview, «Show only this place», ✎ rename. Map background and place names come from OpenStreetMap (can be switched off under <i>Settings → Setup</i>).</li>
<li>The oldest recordings are deleted when the folder is too big or the memory card almost full.</li>
<li><b>Timelapse:</b> a photo every N minutes from a fixed position, then a video («Create video»). An alarm always has priority. Timelapse videos also appear under <i>Recordings</i> (marked ⏱); the type «Timelapse» there also shows all single photos.</li></ul>
</section>

<section id="diary" data-icon="🦊"><h2>Diary, night report &amp; guests</h2><p><b>🖼 Panorama report «Missing things»:</b> Tools → Reference scan, switch it on at the bottom. Every morning (at the time of the night report) one picture of all directions of the reference scan; marked on it what disappeared (red), was added (green) or changed (orange) during the night – with the time and «back». Comes as push with the picture, the last 14 stay under Tools → Reference scan. <b>🎮 Simulator diary:</b> with the simulation the diary has its own part: every visit (persons, animals, cars) with time, light, weather, distance, how long well in the picture – and whether and how fast MoveEye recognised it; at the top the evaluation by kind, light and posture.</p>
<ul><li><b>Animal diary</b> (tab <i>Diary</i>): the best picture of every animal visit is saved automatically, with species, date and duration. Filter by species, ★ = keep, ⤴ share (e.g. WhatsApp), ⤓ download. Older entries are deleted after the set time (★ never).</li>
<li>The AI knows bird, cat, dog, horse, sheep, cow, bear (and a few exotic ones). A fox usually shows up as «dog» or «cat», a wild boar often as «sheep» or «bear».</li>
<li><b>Night report:</b> every morning (adjustable, default 7 o'clock) a push message: what happened in the night (from 20 o'clock) – persons, animals, noises, thermal – with the best picture. «Send now» to try it. Settings under <i>Notifications → Night report</i>.</li>
<li><b>Guest access</b> (<i>System &amp; network</i>): «Create new link», choose how long (2 h to no limit), share the link. Guests only see the live picture (with privacy zones), no password needed, they cannot change anything. «End guest access» blocks the link at once. The guest must reach the Pi: same Wi-Fi / hotspot or via Tailscale.</li>
<li><b>App icon:</b> iPhone: in Safari <i>Share → Add to Home Screen</i>. Android: Chrome menu <i>⋮ → Add to Home screen</i>. MoveEye then opens like an app, without browser bars.</li></ul>
</section>

<section id="relay" data-icon="⚡"><h2>Relays &amp; schedule</h2>
<ul><li><b>Relays:</b> Off / On / Auto. Auto = on while the trigger applies (person, motion, pre-alarm, warm body, noise, animal …) plus the hold time.</li>
<li><b>Warning lamp for remote access:</b> relay on Auto, trigger «remote access». It is on while somebody watches over Tailscale – also when disarmed. A small LED (with a ~330 Ω resistor) can go straight to the GPIO, a bigger lamp via a relay module.</li>
<li><b>Schedule:</b> switches features on or off at certain times, e.g. armed at night, power saving by day. Also «at sunset» and exception dates.</li></ul>
</section>

<section id="system" data-icon="⚙"><h2>System &amp; network</h2>
<ul><li><b>System:</b> CPU, temperature, power supply (voltage, under-voltage), free memory, version.</li>
<li><b>📜 Event log:</b> everything is written to the memory card at once (also a status line every 15 minutes with CPU, temperature, Wi-Fi, memory, battery). «Whole log & archive» shows today and every earlier day as its own file (packed, kept 60 days, adjustable under Setup) – filter, search, download.</li>
<li><b>🔐 Operator mode:</b> «Operator mode (lock settings)» under System – set a PIN (4–8 digits), then all settings are locked. Still usable: arm/disarm, camping profile, the main switches (detection, recording, notifications, power saving, patrol, timelapse …), lights, camera, listen/talk, watching recordings. «Unlock» with the PIN; after 5 wrong PINs a 5-minute pause.</li>
<li><b>⏸ Pause the program:</b> choose how long (5 minutes to 12 hours) – MoveEye switches off at once (a recording is finished first) and starts again by itself. Meanwhile the page shows a countdown and «Start now». While paused there is no monitoring and there are no alarms.</li>
<li><b>⏻ Shut down / ↻ restart the Pi:</b> a running recording is finished first. Unplug only when the green LED stays dark.</li>
<li><b>🔒 Web password</b>, <b>⬇ save / ⬆ load settings</b> (the file contains your access data – keep it private).</li>
<li><b>Wi-Fi:</b> search and join networks, saved networks.</li>
<li><b>🌐 Remote access (Tailscale):</b> System shows whether Tailscale is connected, the address for on the road (http://100.…:5000/) and who watches from outside right now. The header then shows «🌐 Remote: device name». Optional push message (Notifications). Setup: <code>curl -fsSL https://tailscale.com/install.sh | sh</code>, then <code>sudo tailscale up</code>, on the phone the Tailscale app with the same account.</li>
<li><b>Web stream:</b> picture quality and width – smaller = less data over the phone hotspot.</li>
<li><b>Setup:</b> location (sunrise / sunset), presence, warnings (temperature, memory).</li>
<li><b>Automatic update:</b> switch on «Install new versions automatically» and choose the hour (default 12 o'clock). It installs only when nothing is going on (disarmed, no recording, no person – «also while armed» allows it when armed). If the new version fails to start three times, MoveEye goes back to the previous one by itself.</li>
<li><b>🔏 Signed updates:</b> every version is signed with the developer&#39;s secret key. MoveEye installs only versions with a valid signature – even somebody who breaks into the GitHub account cannot push a foreign program onto the devices. The list shows «🔏 signed» or «⚠ not signed». Own unsigned builds only with «Also accept unsigned versions».</li>
<li><b>Private GitHub repository:</b> also enter the <b>GitHub key (token)</b> under Updates – create it on github.com under Settings → Developer settings → Fine-grained tokens, only for this repository, permission «Contents: Read-only». The key is only sent to GitHub and never shown.</li>
<li><b>Updates:</b> enter the source (address of a versions.json or a folder / USB stick), «Search versions», pick a version. Older versions stay for going back. <b>Test mode</b> («Get new versions at once»): looks on GitHub every minute and installs a new version right away (also while armed, never during a recording) - for testing, switch it off afterwards.</li></ul>
</section>

<section id="window" data-icon="🖥"><h2>Desktop window on the Pi</h2>
<table><tr><td>Double-click the video</td><td>video only</td></tr><tr><td>⛶ / F11 / Esc</td><td>video full screen / whole page full screen / back</td></tr>
<tr><td>Ctrl+B</td><td>tab Settings / back to Live (the window has the same 6 tabs as the web page)</td></tr><tr><td>Ctrl+T / Ctrl+L</td><td>light/dark, language</td></tr>
<tr><td>Arrow keys / Home</td><td>move the camera / centre</td></tr><tr><td>Right-click the video</td><td>show / hide fields</td></tr></table>
<p>The settings are grouped like on the web page. The button «Manual» opens this page.</p>
</section>

<section id="tips" data-icon="🧭" class="tips"><h2>Tips &amp; tricks</h2>
<ul>
<li>🔍 <b>Find a setting:</b> type into the search box at the top of the settings (e.g. «password», «siren», «Wi-Fi») – everything else disappears, matches get a blue frame. ✕ or Esc shows everything again.</li>
<li>💬 <b>Feedback to the developer:</b> the 💬 at the top of every page (also in the window and in the 3D simulator, there under «Mehr») or More → «Feedback to the developer». Choose the kind (error / wish / praise / question), optionally 1–5 stars «How happy are you?» and «Send a screenshot» (in the browser the current live picture, in the window the window, in the simulator its picture – faces pixelated). Version and page always go along. Anonymous, no sender. Without internet the message waits and is sent later; the dialog shows how many are waiting («Send now»).</li><li>ℹ️ <b>About MoveEye:</b> tap the version number next to the logo (web and window) or More → «About MoveEye»: the story of the project, the developer, a timeline and a few numbers.</li>
<li>🎞 <b>Markings in recordings:</b> Recording → «Markings in recordings and alarm pictures»: thin corner marks (default, the face stays free), none, or red boxes like the live picture.</li>
<li>⚡ <b>Quick switches next to the stick</b> (green = on): 🌡 thermal picture over the live picture, 🏷 mark objects, 💡 white light, 🔴 IR light, 🎧 listen, ⚡ per relay (on / automatic), 🎯 follow person, 🔄 patrol, ⏺ record now (max. 10 min, red while recording, tap again = stop), 📷 photo into the recordings. Grey = not available just now (tap: why); what this device does not have is left out.</li>
<li>🕹 <b>Joystick in full screen</b> (phone, tablet, PC): the picture fills the whole screen, the stick floats see-through at the bottom right. After 3 s untouched it becomes pale, on touch clearly visible again. Next to it: ◎ centre, 🎧 listen; ⇆ at the top next to ✕ puts the stick on the other side.</li>
<li>🟢 <b>Overview in the settings:</b> the arrow of a topic is green while its main function is on (e.g. night report, timelapse, backup), otherwise grey. The arrow of a group is green when at least one topic in it is on. In the window on the Pi: green title.</li>
<li>📱 <b>SMS over an LTE stick</b> (Notifications → SMS): with a USB LTE stick and a SIM card the alarm (person, sabotage, warm body, noise) comes as SMS – by default only when there is no internet. Works with ModemManager (<code>sudo apt install modemmanager</code>), AT commands or Huawei HiLink sticks (192.168.8.1). Pause and daily limit protect against costs; «Send test SMS» checks everything.</li>
<li>🎬 <b>Demo mode:</b> <code>python3 webcam_bewegung_X.py --demo</code> (for an online demo add <code>--headless --port 8080</code>) shows a drawn camping scene where now and then a person, a dog or a bear walks by – alarm, recording, diary and deterrence react like real. Own settings (in the temp folder), «DEMO» in the header, nothing on the computer is changed.</li>
<li>🏠 <b>MQTT / Home Assistant</b> (System &amp; network): enter the broker address (e.g. the Mosquitto add-on of Home Assistant), user and password, «MQTT on». Home Assistant then shows MoveEye by itself as a device: alarm panel (arm/disarm), person, motion, animal, recording, battery, temperature and the last alarm picture. Commands also via <code>motionwatch/&lt;id&gt;/cmd/arm</code> (ARM_AWAY / DISARM), <code>…/cmd/light_white</code> (on/off/auto).</li>
<li>🛰 <b>Several devices:</b> tab Cameras → «Other MoveEye devices»: picture, armed/alarm, battery and last event of every device, arm/disarm one or all together. «Search in the network» finds devices in the same network and over Tailscale; devices with a password need it once.</li>
<li>⤴ <b>Share with logo:</b> diary pictures, snapshots, recordings and timelapse (button ⤴ in the recording viewer) and the night report picture get a discreet strip «MoveEye» with the date at the bottom right. Can be switched off under Recording.</li>
<li>🦊 <b>Targeted deterrence</b> (Light &amp; sound → Deterrence): an own reaction for person, big animal (bear, cow, horse …), small animal (cat, dog, bird) and warm body (thermal camera) – sound (new: high whistle, bangs/claps or own sounds) and/or the white light flashing. Duration and pause adjustable; «also when disarmed» e.g. for the garden. Animals need the AI detection.</li>
<li>🚨 <b>Theft protection</b> (Alarm &amp; camping): when armed an urgent push with picture and the siren as soon as the camera is <b>covered or turned away</b>, the device is <b>moved or knocked over</b> (motion sensor MPU-6050 at I2C 0x68, about 3 $, optional) or the <b>power is cut</b> (with the UPS HAT). While the camera head moves itself (patrol, tracking, joystick) the picture check learns anew.</li>
<li>☁️ <b>Backup of alarm recordings:</b> Recordings &amp; timelapse → Backup. Finished alarm recordings (armed or with a person) go automatically to a WebDAV folder (Nextcloud: <code>https://…/remote.php/dav/files/USER/MotionWatch/</code> with an app password, Synology/QNAP NAS, many clouds), to a folder (USB stick, mounted NAS) or as a video to Telegram. One sub-folder per day. «Test the backup» checks the settings.</li>
<li>🖥 <b>Backup of the simulator:</b> in the simulator System → Backup: «Back up now» (ZIP in Documents), to a folder / USB stick or «Send to the MoveEye backup» – then it is listed here under Backup as the entry «Simulator» (⬇ download, «Restore simulator», only the owner). It holds saved games, settings, discovery book, photos and diaries, no login data. Before a restore the simulator backs up its present state (entry «before»), then it restarts.</li>
<li>🧭 <b>Setup:</b> shows the first time the page is opened (and after «Reset to factory settings») – first the question «Quick (about 5 min.) or thorough?». Every step can be skipped, «Continue later» under Settings → System & updates → Setup & factory settings. More in the chapter «Setup, tours and tips». «Quick start (QR)» gives a card to print with QR codes for the own Wi-Fi of the Pi and the page. In the window on the Pi: tab More → «🧭 Setup».</li>
<li>🔗 <b>One icon for home and away:</b> add the page to the home screen from the Tailscale address (e.g. <code>http://NAME-OF-THE-PI:5000</code> or the 100.… address shown in the Tailscale app). At home Tailscale connects directly over the Wi-Fi, away over the internet – the Tailscale app must be on. Only on the Pi&#39;s own Wi-Fi without internet use the local address (e.g. <code>http://10.42.0.1:5000</code>). «🌐 Remote» at the top shows when you are connected over Tailscale.</li>
<li>📱 <b>Like an app:</b> put MoveEye on the home screen (iPhone: Share → Add to Home Screen). Then the iPhone also gets a real full screen. In this mode the button <b>⟳</b> (top right) reloads the page; after an update a «Reload» bar appears at the bottom.</li>
<li>🦊 <b>Collect animal photos:</b> keep AI detection on, point the camera at a feeding place or a game trail – check the <i>Diary</i> in the morning.</li>
<li>🌙 <b>Test before the first night:</b> arm, walk through the picture once and check: push arrives, recording is there, siren / light react.</li>
<li>🌳 <b>False alarms from branches:</b> draw trees and bushes as «Ignore» zones and raise the minimum size a little. The automatic wind detection helps too.</li>
<li>🐗 <b>Scare animals away:</b> siren «at an alarm» plus white light «at an alarm, only at night». For your own sleep keep the siren short (5–10 s).</li>
<li>🔴 <b>Infrared and reflections:</b> do not point IR light through a window or close to a tent wall – it blinds the camera.</li>
<li>🔇 <b>Silent watch:</b> siren off, only push messages and the bell in the browser – nobody at the campsite wakes up.</li>
<li>🔋 <b>Save power:</b> camping profile (includes power saving), smaller stream width, listen only briefly. Use a power bank with 5 V / 3 A or more; at «under-voltage» change the cable or power bank.</li>
<li>📶 <b>Little mobile data:</b> the pre-alarm picture stays small (640 px); open the live picture only when needed (the Pi only sends while somebody watches).</li>
<li>🎤 <b>Microphone:</b> a piece of foam as wind shield prevents false alarms in the wind. The servos do not disturb – the noise alarm pauses while they move.</li>
<li>🔊 <b>Bluetooth speakers</b> often switch themselves off after a while. The Pi reconnects them when they are back – for the night choose one without auto-off.</li>
<li>🧭 <b>Aim the camera:</b> find the best position with the stick and use it as waypoint or timelapse position.</li>
<li>🕒 <b>Wrong time</b> in the recordings: open the page once on the phone – the Pi takes the time of the phone.</li>
<li>💾 <b>Important recordings:</b> mark them with ⭐ – they are never deleted automatically.</li>
<li>🔁 <b>Try a new version</b> without risk: under Updates you can always switch back.</li>
<li>📱 <b>Bell in the browser</b> only on one device that stays open at night – otherwise everything rings.</li>
</ul></section>

<section id="privacy" data-icon="🔏"><h2>Privacy &amp; security</h2>
<p><b>Principle:</b> MoveEye works on the device itself. Pictures, recordings, sound and settings stay on the memory card – there is no manufacturer cloud and no account.</p>
<ul>
<li><b>What is stored on the device:</b> recordings and snapshots (folder «recordings», old ones are deleted when the card is full – favourites never), animal diary (pictures), event log (60 days, adjustable), settings. The web password is only stored as a secure hash.</li>
<li><b>What leaves the device only when you switch it on:</b> push messages (ntfy / Telegram / webhook – with picture, through their servers), web push (through Apple / Google / Mozilla, encrypted), backup of the clips (your WebDAV / NAS / Telegram), MQTT (your broker), SMS (mobile network), updates (GitHub; only signed versions are installed), remote access (Tailscale, encrypted).</li>
<li><b>Sound:</b> microphone, listening and sound in recordings are off by default. Recording conversations is in many countries only allowed with consent.</li>
<li><b>Privacy zones</b> (tab Zones): areas like the neighbour's garden, a path or windows are painted black – in the live picture, recordings and pictures.</li>
<li><b>Guest links</b> only show the live picture, expire and can be made invalid at any time.</li>
<li><b>Protection against strangers:</b> web password (at setup), lock after 8 wrong attempts, operator mode with PIN, signed updates, remote access only through Tailscale.</li>
</ul>
<p><b>Legal (Switzerland: FADP, EU: GDPR – no legal advice):</b> film only your own pitch. Public ground, paths and other people's property do not belong in the picture (otherwise use privacy zones). Put up a notice («video surveillance») and tell fellow travellers and guests. On camp sites the site rules apply too. Keep recordings only as long as needed.</p>
</section>
<section id="faq" data-icon="🛠"><h2>Troubleshooting</h2>
<dl>
<dt>The page does not open</dt><dd>Is the phone in the right Wi-Fi (own Wi-Fi of the Pi or the same network)? Address with <code>:5000</code>? In the own Wi-Fi always <code>http://10.42.0.1:5000</code>.</dd>
<dt>The page shows an old version</dt><dd>The version stands top left. If an old copy still runs (e.g. from the autostart), start the new program by hand – it takes over. Then reload the page.</dd>
<dt>No picture</dt><dd><i>Camera &amp; servos → Video source</i> → «Scan for cameras». Pi camera: check the ribbon cable.</dd>
<dt>Push messages do not arrive</dt><dd>«Test notification» and read the status. ntfy: the same server in the app and the address. Without internet (own Wi-Fi only) no push messages can be sent – use the bell in the browser.</dd>
<dt>Autostart does not start</dt><dd>Terminal: <code>systemctl --user status motionwatch</code>. Run once <code>sudo python3 webcam_bewegung_X.py --allow-wifi</code> (start without login).</dd>
<dt>Picture black at night, but movements are marked</dt><dd>The scene is too dark for the normal camera. «In the dark also brighten the picture you see» (Detection → Low light) brightens it as far as possible – in total darkness only light helps: infrared lamp + NoIR camera (invisible) or the white lamp.</dd>
<dt>Picture black at night, but movements are marked</dt><dd>The scene is too dark for the normal camera. «In the dark also brighten the picture you see» (Detection → Low light) brightens it as far as possible – in total darkness only light helps: infrared lamp + NoIR camera (invisible) or the white lamp.</dd>
<dt>MoveEye does not start after a power cut</dt><dd>Switch autostart (Alarm &amp; camping) off and on again. If a hint with «enable-linger» appears, run that command once in the terminal.</dd>
<dt>Many false alarms</dt><dd>Draw zones, lower the sensitivity, raise the minimum size, switch on «AI confirmation».</dd>
<dt>Servos jitter or hit the end</dt><dd>Use the PCA9685 (servo driver), reduce the limits in degrees, own 5 V supply for the servos.</dd>
<dt>«Under-voltage»</dt><dd>Shorter / thicker USB-C cable or a stronger power bank. Under-voltage can cause crashes and broken recordings.</dd>
<dt>No sound over Bluetooth</dt><dd>Speaker on and in range? Tap «Connect» again. The program must run as normal user (not with sudo).</dd>
<dt>Talking does not work</dt><dd>Only on the secure page <code>https://…:5001</code>. Confirm the certificate warning once and allow the microphone.</dd>
</dl></section>

<section id="qr" data-icon="▦"><h2>QR codes</h2><p>Wherever MoveEye shows a link for the phone, a small <b>▦</b> stands next to it. Tap it: the QR code big, the link below, «Copy» and «Print». Scan it with the phone camera – done.</p>
<ul><li><b>Where:</b> push messages (ntfy address), guest access, addresses of MoveEye (home network, Tailscale, https – next to the Tailscale line under System), iPhone shortcuts (every address), app key (only once, when it is made), picture for other programs, TV view, simulator tunnel (address and code for a tablet), recordings, «Address of this page for links».</li>
<li><b>ntfy:</b> Android – the code subscribes to the topic straight in the ntfy app (ntfy://…). iPhone – the app cannot do that; the code opens the topic in the browser, then tap «+» in the app and type the topic.</li>
<li><b>All on one page:</b> More → «QR codes». Secret codes are blurred until tapped; each one can be printed. «Print all» makes an A4 sheet with labels – secret ones only when «Print secret codes too» is ticked.</li>
<li><b>Security:</b> QR codes only for the administrator (not for other users, not through an app key). Secret codes (keys, stream address, ntfy topic, the app key of the shortcuts) are not kept in the browser cache and never written to a log. Whoever scans a secret code has access – show it only to people you trust, keep printouts safe.</li>
<li><b>Window:</b> buttons «QR code …» at guest access, web stream, notifications, simulator (tunnel) and the app key; under Setup «All QR codes …». There also «Save picture …» and – when a printer is set up – «Print».</li></ul></section>
<section id="setup" data-icon="🧰"><h2>Setup on the Raspberry Pi</h2>
<p>The easiest way is the setup script (on the Pi in the terminal, without <code>sudo</code> in front):</p>
<pre>git clone https://github.com/DonElektro/MotionWatch.git
cd MotionWatch
bash werkzeuge/einrichten.sh</pre>
<p>It installs the packages, switches on I2C, SPI and the camera and sets up permissions and autostart (<code>--allow-wifi</code>, <code>--install-service</code>). Everything by hand and in detail: <code>docs/Einrichtung_Raspberry_Pi.en.md</code>.</p>
<ul><li>Switch on I2C and SPI (<code>sudo raspi-config</code>); in <code>/boot/firmware/config.txt</code> under <code>[all]</code>: <code>dtoverlay=spi0-0cs</code>.</li>
<li>Once: <code>sudo python3 webcam_bewegung_X.py --allow-wifi</code> (Wi-Fi, clock, autostart, shut down, watchdog).</li>
<li>Start: <code>python3 webcam_bewegung_X.py</code> (window + web page) or <code>--headless</code> (web page only).</li>
<li>Settings, log, sounds: <code>~/.config/motionwatch/</code> – kept for new versions.</li><li>Piper voice (natural announcements): needs <code>espeak-ng</code> (included above); MoveEye installs the runtime onnxruntime (pip, about 15 MB) and the voice itself at the press of a button (Settings → Light &amp; sound → Loudspeaker).</li></ul>
</section>
</div>
  </div>
  <p class="mut" style="margin-top:18px" id="hfoot"></p>
</main>
<script>
/*COMMON*/
Object.assign(I18N.de, {"Search …": "Suchen …", "Contents": "Inhalt", "Manual": "Anleitung", "Diary": "Tagebuch", "Expand all": "Alle öffnen", "No match": "Nichts gefunden",
  "MoveEye manual · version": "Anleitung zu MoveEye · Version"});
let SECS = [];
function buildHelp() {
  if (["fr", "it", "rm"].includes(LANG) && window.HELPX && !document.querySelector('#hbody > div[lang="' + LANG + '"]')) {
    const x = document.createElement("div"); x.innerHTML = HELPX; const d = x.firstElementChild; if (d) $("#hbody").appendChild(d);
  }
  const hl = document.querySelector('#hbody > div[lang="' + LANG + '"]') ? LANG : (LANG === "rm" ? "de" : (LANG === "de" ? "de" : "en"));
  document.body.classList.add("lang-" + hl);
  const box = document.querySelector('#hbody > div[lang="' + hl + '"]'); window.HELP_BOX = box;
  const toc = $("#toc"); toc.textContent = "";
  SECS = [];
  [...box.querySelectorAll(":scope > section")].forEach((s, i) => {
    const title = s.querySelector("h2").textContent, icon = s.dataset.icon || "";
    const d = el("details", "card hsec" + (s.classList.contains("tips") ? " tips" : "")); d.id = "h-" + s.id;
    const sm = el("summary"); sm.append(el("span", "ic", icon), el("span", "", title)); d.appendChild(sm);
    [...s.childNodes].forEach(n => d.appendChild(n));
    s.replaceWith(d);
    // 639wl (owner 15.12.2026): every chapter folded at the first visit, the browser remembers open / closed (wkBind, «mwbau-zu»);
    // only the tap on the title counts (data-wkq) - the search and a jump (#…) open a chapter without remembering it
    if (window.wkBind) { d.dataset.wkq = "1"; wkBind(d, "help-" + s.id, false); } else if (i === 0) d.open = true;
    if (location.hash === "#" + s.id) d.open = true;
    const a = el("a", "", icon + " " + title); a.href = "#" + s.id;
    a.onclick = e => { e.preventDefault(); d.open = true; d.scrollIntoView({behavior: "smooth", block: "start"}); history.replaceState(null, "", "#" + s.id); };
    toc.appendChild(a);
    const sm2 = d.querySelector(":scope > summary"); if (sm2) { delete sm2.dataset.wkon; }      // (the copy for the search: without the bound mark)
    SECS.push({d: d, html: d.innerHTML, id: "help-" + s.id}); if (sm2 && window.wkBind) sm2.dataset.wkon = "1";
  });
  const ts = $("#toc-s"); if (ts) ts.textContent = "📑 " + t("Contents") + " (" + SECS.length + ")";
  helpHash(true);
  $("#q").placeholder = t("Search …");
}
// a jump (#chapter or #paragraph, also a link inside the manual): open the chapter (and the folds on the way), then scroll there
function helpHash(again) {
  const h = location.hash.slice(1); if (!h) return;
  const box = window.HELP_BOX || $("#hbody");                               // the manual in the language shown
  const d = $("#h-" + h); if (d) { d.open = true; (again ? [100, 700, 1600] : [60]).forEach(ms => setTimeout(() => d.scrollIntoView(), ms)); return; }   // again: the page grows while loading
  let x = null; try { x = box.querySelector("#" + CSS.escape(decodeURIComponent(h))); } catch (e) {}   // 4.x (tote Links): a paragraph inside a section (/help#ruhebild)
  if (x) { for (let p = x.parentElement; p && p !== box; p = p.parentElement) if (p.tagName === "DETAILS") p.open = true;
    (again ? [150, 700, 1600] : [60]).forEach(ms => setTimeout(() => x.scrollIntoView({block: "start"}), ms)); }
}
window.addEventListener("hashchange", () => helpHash(false));
document.addEventListener("click", e => { const a = e.target.closest && e.target.closest('#hbody a[href^="#"]');     // the same hash again: no hashchange
  if (a && a.getAttribute("href") === location.hash) setTimeout(() => helpHash(false), 0); });
function search() {
  const q = $("#q").value.trim().toLowerCase();
  SECS.forEach(x => {
    x.d.innerHTML = x.html;
    if (window.wkBind && x.d.dataset.wk) wkBind(x.d, x.id, false);         // 639wl: the new title gets its tap again, open / closed as remembered
    if (!q) { x.d.classList.remove("nohit"); return; }
    const hit = x.d.textContent.toLowerCase().includes(q);
    x.d.classList.toggle("nohit", !hit);
    if (hit) {
      x.d.open = true;                                                       // (data-wkq: not remembered)
      const walk = n => { if (n.nodeType === 3) { const i = n.data.toLowerCase().indexOf(q); if (i >= 0) { const m = document.createElement("mark"); const r = n.splitText(i); r.splitText(q.length); m.textContent = r.data; r.replaceWith(m); } }
        else if (n.nodeName !== "SUMMARY" && n.nodeName !== "MARK") [...n.childNodes].forEach(walk); };
      [...x.d.childNodes].forEach(walk);
    }
  });
}
if (window.MWBAU) MWBAU.warte("seite");                  // 639zzzzzzzzzzz: show the manual when it is built (language, chapters)
(async () => {
  try { await initAppearance(); buildHelp(); } finally { if (window.MWBAU) MWBAU.fertig("seite"); }
  let tm = null; $("#q").addEventListener("input", () => { clearTimeout(tm); tm = setTimeout(search, 150); });
  try { const v = await (await fetch("/api/version")).json(); $("#hfoot").textContent = t("MoveEye manual · version") + " " + v.version; } catch (e) {}
})();
/*ALERTS*/
</script></body></html>
"""


REC_PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>MoveEye - Recordings</title>
<style>
/*BASECSS*/
main{padding:16px;max-width:1600px;margin:0 auto}
.filters{display:grid;grid-template-columns:repeat(auto-fit,minmax(210px,1fr));gap:12px 16px;align-items:end;margin-top:12px}
.fltd>summary{min-height:32px}.fltd .fltn{color:var(--acc2);font-weight:700}
.empty #empty-reset{margin-top:10px}
.filters label,.flab{display:block;font-size:11px;font-weight:700;letter-spacing:.08em;color:var(--mut);text-transform:uppercase;margin-bottom:4px}
.filters select,.filters input[type=text],.filters input[type=date]{width:100%}
.dates{display:flex;gap:6px}
.quick{display:flex;gap:6px;flex-wrap:wrap;margin-top:6px}
.quick button{padding:3px 10px;font-size:12px}
.seg{width:100%}.seg button{flex:1;padding:6px 10px;font-size:13px}@media(max-width:600px){#f-kind{display:grid!important;grid-auto-flow:row!important;grid-template-columns:repeat(3,1fr)!important}#f-kind button{white-space:nowrap}}
.seg button.sel{background:var(--acc);color:#fff}
.bar{display:flex;gap:8px;flex-wrap:wrap;align-items:center;margin-bottom:12px}
.bar .sp{flex:1}
button.favf.on{background:var(--yel);color:#fff;border-color:var(--yel)}
#grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(240px,1fr));gap:14px}
.mapcard{margin-bottom:14px;padding:10px}
.loopcard{margin-bottom:14px}.lhead{display:flex;gap:8px;align-items:center;flex-wrap:wrap;margin:6px 0}.lhead input{width:auto;padding:6px 8px}
.ltl{position:relative;display:grid;grid-template-columns:repeat(144,1fr);height:44px;border-radius:8px;overflow:hidden;background:var(--field);border:1px solid var(--line)}
.ltl i{display:block;border-right:1px solid rgba(0,0,0,.08)}.ltl i.on{background:var(--acc);cursor:pointer}.ltl i.on:hover{background:var(--grn)}.ltl i.live{background:var(--yel)}
.ltl b{position:absolute;top:0;bottom:0;width:3px;background:var(--red);pointer-events:none;margin-left:-1px}
.lhours{display:flex;justify-content:space-between;font-size:11px;color:var(--mut);margin-top:2px}
.fa-card{margin-bottom:14px;padding:10px 12px;border-color:var(--yel)}.fa-card .fah{font-weight:700;margin-bottom:6px}
.fa-card .fas{display:flex;gap:10px;align-items:center;justify-content:space-between;padding:6px 0;border-top:1px solid var(--line);flex-wrap:wrap}
.fatag{position:absolute;left:6px;top:6px;background:rgba(0,0,0,.7);color:#fff;font-size:11px;padding:2px 7px;border-radius:9px;z-index:2}
#m-farow{display:flex;gap:6px;flex-wrap:wrap;align-items:center;padding:6px 0}#m-farow button{padding:5px 10px;font-size:13px}
#m-farow button.on,#m-fa.on{background:var(--yel);color:#000}
.map{position:relative;height:min(55vh,460px);overflow:hidden;border-radius:12px;touch-action:none;cursor:grab;user-select:none;
  background:#22313b repeating-linear-gradient(0deg,transparent 0 63px,rgba(255,255,255,.06) 63px 64px),repeating-linear-gradient(90deg,transparent 0 63px,rgba(255,255,255,.06) 63px 64px)}
.map.drag{cursor:grabbing}
.mtiles,.mpins{position:absolute;inset:0}
.mtiles img{position:absolute;width:256px;height:256px;max-width:none;-webkit-user-drag:none;pointer-events:none}
.mpin{position:absolute;transform:translate(-50%,-50%);min-width:30px;height:30px;padding:0 8px;box-sizing:border-box;border-radius:15px;background:var(--org);color:#fff;
  font:700 13px system-ui,sans-serif;display:flex;align-items:center;justify-content:center;border:2px solid #fff;box-shadow:0 2px 8px rgba(0,0,0,.5);cursor:pointer;z-index:2}
.mpin.sel{background:var(--red);z-index:3;transform:translate(-50%,-50%) scale(1.15)}
.mdot{position:absolute;width:9px;height:9px;margin:-5px 0 0 -5px;border-radius:50%;background:var(--yel);border:1.5px solid #222;pointer-events:none;z-index:1}
.mzoom{position:absolute;right:8px;top:8px;display:flex;flex-direction:column;gap:6px;z-index:4}
.mzoom button{width:38px;height:38px;padding:0;font-size:18px}
.mattr{position:absolute;right:4px;bottom:2px;font-size:10px;background:rgba(255,255,255,.8);color:#333;padding:0 4px;border-radius:3px;z-index:4}
.mattr a{color:#333}
#map-note{margin-top:6px;font-size:12px}
.mpop{margin-top:8px;border-top:1px solid var(--line);padding-top:8px}
.mpop .mh{display:flex;gap:8px;align-items:center;flex-wrap:wrap}
.mpop .mh b{font-size:15px}
.mpop .mth{display:flex;gap:8px;overflow-x:auto;padding:8px 0 2px}
.mpop .mth div{flex:0 0 auto;width:120px;cursor:pointer;font-size:11px}
.mpop .mth img{width:120px;height:72px;object-fit:cover;border-radius:8px;display:block;background:var(--field)}
.rc{background:linear-gradient(180deg,var(--panel2),var(--panel));border:1px solid var(--line);border-radius:12px;overflow:hidden;cursor:pointer;position:relative;box-shadow:var(--shadow);transition:transform .12s,border-color .12s}
.rc:hover{border-color:var(--acc);transform:translateY(-2px)}
.rc.sel{outline:2px solid var(--acc)}
.th{position:relative;aspect-ratio:16/9;background:#000;display:flex;align-items:center;justify-content:center;color:var(--mut);font-size:30px}
.th img{width:100%;height:100%;object-fit:cover;display:block}
.th .play{position:absolute;inset:0;display:flex;align-items:center;justify-content:center;opacity:0;transition:opacity .15s;background:rgba(0,0,0,.28);color:#fff;font-size:38px}
.rc:hover .play{opacity:1}
.tag{position:absolute;left:8px;bottom:8px;background:rgba(0,0,0,.72);color:#fff;border-radius:6px;padding:1px 8px;font-size:12px;font-weight:700}
.tag.live{background:var(--red)}
.star{position:absolute;right:8px;top:6px;font-size:22px;line-height:1;color:#fff;text-shadow:0 1px 4px rgba(0,0,0,.8);cursor:pointer;background:none;border:0;padding:0}
.star.on{color:var(--yel)}
.chk{position:absolute;left:8px;top:8px;width:20px;height:20px;display:none}
body.selecting .chk{display:block}
.rb{padding:9px 11px}
.rb b{display:block;font-size:13px}
.chips{display:flex;gap:4px;flex-wrap:wrap;margin-top:6px}
.chip{font-size:11px;border:1px solid var(--blu);border-radius:99px;padding:0 8px;color:var(--blu)}
.empty{padding:40px;text-align:center;color:var(--mut)}
.modal{position:fixed;inset:0;background:rgba(0,0,0,.82);z-index:50;display:flex;align-items:center;justify-content:center;padding:12px}
.modal[hidden]{display:none}
.mbox{background:var(--panel);border:1px solid var(--line);border-radius:14px;max-width:1100px;width:100%;max-height:100%;display:flex;flex-direction:column;overflow:hidden}
.mhead{display:flex;gap:6px;align-items:center;flex-wrap:wrap;padding:8px 12px;border-bottom:1px solid var(--line)}
.mhead .sp{flex:1}
#m-body{background:#000;display:flex;align-items:center;justify-content:center;min-height:200px;overflow:auto}
#m-body video,#m-body img{max-width:100%;max-height:72vh;display:block}
#m-note{padding:8px 12px;min-height:30px}
/* statistics */
.stats{display:grid;grid-template-columns:minmax(0,1fr) minmax(0,1fr);gap:18px}
@media(max-width:900px){.stats{grid-template-columns:1fr}}
.stats h4{margin:0 0 8px;font-size:11px;letter-spacing:.08em;color:var(--mut);text-transform:uppercase}
.heat{display:grid;grid-template-columns:22px repeat(24,minmax(0,1fr));gap:2px;align-items:center}
.heat .hl{font-size:10px;color:var(--mut)}
.heat .c{aspect-ratio:1;border-radius:3px;background:var(--field);border:1px solid var(--line)}
.dbars{display:flex;align-items:flex-end;gap:5px;height:88px}
.dbars .d{flex:1;display:flex;flex-direction:column;justify-content:flex-end;align-items:center;height:100%;cursor:pointer;min-width:0}
.dbars .d i{display:block;width:100%;background:var(--acc);border-radius:4px 4px 0 0;min-height:2px;opacity:.75}
.dbars .d.on i{opacity:1;background:var(--yel)}
.dbars .d small{font-size:10px;color:var(--mut);margin-top:3px}
.tl-go{display:block;margin-top:14px;text-align:center;text-decoration:none;overflow-wrap:anywhere}
</style></head><body>
<header>
  <h1>MoveEye</h1>
  <!--NAV-->
  <span class="badge" id="b-count">–</span>
  <a class="badge" id="b-disk" href="/settings?setting=record_max_gb" style="text-decoration:none;color:inherit">–</a>
  <span class="badge" id="b-old" hidden role="button" tabindex="0" style="cursor:pointer"></span>
  <span class="badge red" id="b-live" hidden>● REC</span>
  <span class="hdr-ctl">
    <button class="sec" id="btn-theme" onclick="toggleTheme()">&#9728;</button>
    <button class="sec" id="btn-lang" onclick="toggleLang()">DE</button>
  </span>
</header>
<main>
  <!-- 15.12.2026 (owner): «Statistik» and «Filter» fold on the page (data-lk, 639wl: closed at first, the browser remembers) - no own window (639zzzg) -->
  <details class="card" id="statcard" data-lk="rec-stats">
    <summary data-i18n="Statistics">Statistics</summary>
    <div class="stats">
      <div><h4 data-i18n="Events per weekday and hour">Events per weekday and hour</h4><div class="heat" id="heat"></div></div>
      <div><h4 data-i18n="Last 14 days (click a day)">Last 14 days (click a day)</h4><div class="dbars" id="dbars"></div>
        <a class="btn sec tl-go" id="tl-go" href="/timeline">🕒 <span id="tl-title" data-i18n="Open the timeline of this day">Open the timeline of this day</span></a></div>
    </div>
  </details>
  <details class="card fltd" id="flt-d" data-lk="rec-filter" data-mwb-skip>
  <summary><span><span data-i18n="Filter">Filter</span> <span class="fltn" id="flt-n"></span></span></summary>
  <section class="filters">
    <div>
      <span class="flab" data-i18n="Date">Date</span>
      <div class="dates"><input type="date" id="f-from" aria-label="from"><input type="date" id="f-to" aria-label="to"></div>
      <div class="quick">
        <button class="sec" data-q="all" data-i18n="All time">All time</button>
        <button class="sec" data-q="today" data-i18n="Today">Today</button>
        <button class="sec" data-q="yday" data-i18n="Yesterday">Yesterday</button>
        <button class="sec" data-q="week" data-i18n="Last 7 days">Last 7 days</button>
      </div>
    </div>
    <div>
      <span class="flab" data-i18n="Type">Type</span>
      <div class="seg" id="f-kind">
        <button data-kind="" data-i18n="All">All</button><button data-kind="video" data-i18n="Videos">Videos</button><button data-kind="image" data-i18n="Images">Images</button><button data-kind="timelapse" data-i18n="Timelapse">Timelapse</button><button data-kind="pano">📸 <span data-i18n="Panorama">Panorama</span></button><button data-kind="p360">🌐 360°</button>
      </div>
      <div class="seg" id="f-tlk" hidden style="margin-top:6px">
        <button data-tlk="timelapse_video" data-i18n="Videos">Videos</button><button data-tlk="timelapse_photo" data-i18n="Photos">Photos</button>
      </div>
    </div>
    <div id="w-sched"><label for="f-sched" data-i18n="Schedule">Schedule</label><select id="f-sched"></select></div>
    <div id="w-src"><label for="f-src" data-i18n="Video source">Video source</label><select id="f-src"></select></div>
    <div id="w-place" hidden><label for="f-place" data-i18n="Place">Place</label><select id="f-place"></select></div>
    <div><label for="f-q" data-i18n="Search">Search</label><input type="text" id="f-q" placeholder="person_2026…"></div>
    <div><label for="f-sort" data-i18n="Sort">Sort</label>
      <select id="f-sort"><option value="new" data-i18n="Newest first">Newest first</option><option value="old" data-i18n="Oldest first">Oldest first</option><option value="size" data-i18n="Largest first">Largest first</option></select></div>
  </section>
  </details>
  <div class="bar">
    <span class="mut" id="result-info"></span><span class="sp"></span>
    <button class="sec favf" id="btn-map">🗺 <span data-i18n="Map">Map</span></button>
    <button class="sec favf" id="btn-fav">★ <span data-i18n="Favorites">Favorites</span></button>
    <button class="sec favf" id="btn-fa">👎 <span data-i18n="False alarms">False alarms</span></button>
    <button class="sec" id="btn-reset" data-i18n="Reset filters">Reset filters</button>
    <button class="sec" id="btn-refresh" data-i18n="Refresh">Refresh</button>
    <button class="sec" id="btn-select" data-i18n="Select">Select</button>
    <button class="sec" id="btn-starsel" hidden></button>
    <button class="sec" id="btn-zipsel" hidden></button>
    <button class="red" id="btn-delsel" hidden></button>
  </div>
  <section class="card fa-card" id="fa-card" hidden></section>
  <details class="card loopcard" id="loopcard" hidden>
    <summary><span data-i18n="🎞 Continuous recording">🎞 Continuous recording</span></summary>
    <div class="lhead"><button class="sec" type="button" id="lp-prev">‹</button><input type="date" id="lp-day"><button class="sec" type="button" id="lp-next">›</button><span class="mut" id="lp-info"></span></div>
    <div class="ltl" id="lp-tl"></div>
    <div class="lhours"><span>0</span><span>6</span><span>12</span><span>18</span><span>24</span></div>
    <div class="mut" id="lp-note" style="font-size:12px;margin-top:4px"></div>
  </details>
  <section class="card mapcard" id="mapcard" hidden>
    <div class="map" id="map"><div class="mtiles"></div><div class="mpins"></div>
      <div class="mzoom"><button class="sec" type="button" data-z="1">+</button><button class="sec" type="button" data-z="-1">−</button><button class="sec" type="button" data-z="0" id="map-fit">⤢</button></div>
      <div class="mattr" id="map-attr">© <a href="https://www.openstreetmap.org/copyright" target="_blank" rel="noopener">OpenStreetMap</a></div></div>
    <div class="mut" id="map-note"></div>
    <div id="map-pop"></div>
  </section>
  <div id="grid"></div>
  <div class="empty" id="empty" hidden><span id="empty-t" data-i18n="No recordings match the filters">No recordings match the filters</span>
    <div><button class="sec" type="button" id="empty-reset" data-i18n="Reset filters">Reset filters</button>
    <button class="sec" type="button" id="empty-tlmk" hidden data-i18n="Create video">Create video</button></div></div>
  <div style="text-align:center;margin:14px"><button class="sec" id="more" hidden data-i18n="Load more">Load more</button></div>
</main>
<div class="modal" id="modal" hidden>
  <div class="mbox">
    <div class="mhead">
      <b id="m-title"></b><span class="mut" id="m-meta"></span><span class="sp"></span>
      <button class="sec" id="m-prev" title="←">&#8249;</button><button class="sec" id="m-next" title="→">&#8250;</button>
      <button class="sec" id="m-fav" title="★">☆</button>
      <button class="sec" id="m-fa" title="👎">👎</button>
      <button class="sec" id="m-wi" title="🧪">🧪</button>
      <button class="sec" id="m-share" title="Share">⤴</button>
      <a class="btn sec" id="m-pdf" target="_blank" rel="noopener" title="Report (PDF)">📄</a>
      <a class="btn sec" id="m-dl" download data-i18n="Download">Download</a>
      <button class="red" id="m-del" data-i18n="Delete">Delete</button>
      <button class="sec" id="m-close">&#10005;</button>
    </div>
    <div id="m-farow" hidden></div>
    <div id="m-body"></div>
    <div class="mut" id="m-note"></div>
  </div>
</div>
<form id="zipform" method="post" action="/rec/zip" hidden><input type="hidden" name="names" id="zipnames"></form>
<script>
/*COMMON*/
Object.assign(I18N.de, {
  "Filter": "Filter", "No recordings yet. MoveEye records as soon as it detects something.": "Noch keine Aufnahmen. MoveEye nimmt auf, sobald es etwas erkennt.",
  "Date": "Datum", "All time": "Gesamter Zeitraum", "Today": "Heute", "Yesterday": "Gestern", "Last 7 days": "Letzte 7 Tage", "Type": "Typ", "All": "Alle", "Videos": "Videos",
  "Images": "Bilder", "Schedule": "Zeitplan", "Video source": "Videoquelle", "Search": "Suche", "Sort": "Sortierung",
  "Newest first": "Neueste zuerst", "Oldest first": "Älteste zuerst", "Largest first": "Grösste zuerst",
  "Reset filters": "Filter zurücksetzen", "Refresh": "Aktualisieren", "Select": "Auswählen", "Cancel selection": "Auswahl beenden",
  "Delete selected": "Auswahl löschen", "Load more": "Mehr laden", "No recordings match the filters": "Keine Aufnahmen passen zu den Filtern",
  "Download": "Herunterladen", "Delete": "Löschen", "Share": "Teilen", "Preparing the video for sharing …": "Video wird zum Teilen vorbereitet …", "Inside any schedule": "In irgendeinem Zeitplan",
  "Outside all schedules": "Ausserhalb aller Zeitpläne", "All sources": "Alle Quellen", "off": "aus", "every day": "täglich",
  "recordings": "Aufnahmen", "shown": "angezeigt", "persons": "Personen", "Preparing video…": "Video wird vorbereitet …",
  "Converting for the browser (one time)…": "Wird für den Browser umgewandelt (einmalig) …",
  "This video uses a codec browsers cannot play. Install ffmpeg on the Pi (sudo apt install ffmpeg) or download the file.":
    "Dieses Video nutzt einen Codec, den Browser nicht abspielen. Installiere ffmpeg auf dem Pi (sudo apt install ffmpeg) oder lade die Datei herunter.",
  "Still recording - available when it ends.": "Aufnahme läuft noch - danach verfügbar.", "Error": "Fehler",
  "Delete this recording?": "Diese Aufnahme löschen?", "recordings?": "Aufnahmen löschen?", "Image": "Bild", "Video": "Video",
  "Statistics": "Statistik", "Events per weekday and hour": "Ereignisse pro Wochentag und Stunde", "Last 14 days (click a day)": "Letzte 14 Tage (Tag anklicken)",
  "Favorites": "Favoriten", "Protect selected": "Auswahl schützen", "Download ZIP": "ZIP laden", "events": "Ereignisse", "Timeline": "Zeitleiste", "Open the timeline of this day": "Zeitleiste dieses Tages öffnen",
  "Favorites are never deleted by the automatic cleanup": "Favoriten werden vom automatischen Aufräumen nie gelöscht", "Timelapse": "Zeitraffer",
  "Photos": "Fotos", "Create video": "Video erstellen", "back to {d}": "bis {d}",
  "Oldest kept recording – when the folder is full, the oldest are deleted first (time-lapse and continuous recording have their own limits)":
    "Älteste noch vorhandene Aufnahme – ist der Ordner voll, werden die ältesten zuerst gelöscht (Zeitraffer und Daueraufnahme haben eigene Grenzen)",
  "No timelapse video yet – one is made every night at about 00:20 from yesterday's photos (Settings → Timelapse)":
    "Noch kein Zeitraffer-Video – entsteht jede Nacht um ca. 00:20 aus den Fotos von gestern (Einstellungen → Zeitraffer)",
  "Place": "Ort", "All places": "Alle Orte", "Without location": "Ohne Ort", "Map": "Karte", "Show only this place": "Nur diesen Ort zeigen",
  "Rename place": "Ort umbenennen", "Name of this place (empty = automatic)": "Name dieses Orts (leer = automatisch)", "Fit": "Alles zeigen",
  "recordings with location": "Aufnahmen mit Ort",
  "No recordings with a location yet. Photos and videos get one when the GPS position is known (phone or fixed place in the settings).":
    "Noch keine Aufnahmen mit Ort. Fotos und Videos bekommen einen, sobald die GPS-Position bekannt ist (Handy oder fester Ort in den Einstellungen).",
  "Map background not reachable (offline?) – the points are still right.": "Kartenhintergrund nicht erreichbar (offline?) – die Punkte stimmen trotzdem.",
  "Map background is switched off in the settings.": "Kartenhintergrund ist in den Einstellungen ausgeschaltet."
});
const DAYN = () => ({de: ["Mo", "Di", "Mi", "Do", "Fr", "Sa", "So"], fr: ["lu", "ma", "me", "je", "ve", "sa", "di"], it: ["lu", "ma", "me", "gi", "ve", "sa", "do"], rm: ["gli", "ma", "me", "gie", "ve", "so", "du"]})[LANG] || ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"];
const pad = n => String(n).padStart(2, "0");
const ymd = d => d.getFullYear() + "-" + pad(d.getMonth() + 1) + "-" + pad(d.getDate());
function fmtSize(b) { return b < 1024 ? b + " B" : b < 1048576 ? (b / 1024).toFixed(0) + " KB" : b < 1073741824 ? (b / 1048576).toFixed(1) + " MB" : (b / 1073741824).toFixed(2) + " GB"; }
function fmtDur(s) { if (s === null || s === undefined) return ""; s = Math.round(s); return Math.floor(s / 60) + ":" + pad(s % 60); }
function fmtDays(days) {
  const N = DAYN();
  if (days.length === 7) return t("every day");
  if (days.join() === "0,1,2,3,4") return N[0] + "–" + N[4];
  return days.map(d => N[d]).join(", ") || "–";
}

const F = {from: "", to: "", kind: "", schedule: "", source: "", q: "", sort: "new", fav: "", place: "", fa: ""};
let items = [], DATA = null, reqId = 0, selecting = false, modalIdx = -1, modalToken = 0, openAfter = null, tlDay = "";
const selected = new Set();

async function load(reset) {
  const my = ++reqId, p = new URLSearchParams();
  Object.entries(F).forEach(([k, v]) => { if (v) p.set(k, v); });
  p.set("offset", reset ? 0 : items.length); p.set("limit", 48);
  let j;
  try { j = await (await fetch("/api/recordings?" + p)).json(); } catch (e) { return; }
  if (my !== reqId) return;                           // a newer request is on its way
  DATA = j;
  const grid = $("#grid");
  if (reset) { items = []; grid.textContent = ""; selected.clear(); updateSelBtn(); }
  j.items.forEach(it => { items.push(it); grid.appendChild(card(it)); });
  $("#b-count").textContent = j.disk.files + " " + t("recordings");
  $("#b-disk").textContent = j.disk.mb + " MB / " + j.disk.limit_gb + " GB";
  $("#b-live").hidden = !j.recording;
  // 4.18.1: how far back the recordings reach (the cleanup deletes the oldest when the folder is full); tap = oldest first
  const od = j.disk.oldest, bo = $("#b-old"); bo.hidden = !od;
  if (od) { const m = /^(\d{4})-(\d{2})-(\d{2}) (\d{2}):(\d{2})/.exec(od.time) || [];
    bo.textContent = "⏪ " + t("back to {d}").replace("{d}", +m[3] + "." + m[2] + ". " + m[4] + ":" + m[5]);
    bo.title = t("Oldest kept recording – when the folder is full, the oldest are deleted first (time-lapse and continuous recording have their own limits)"); }
  $("#result-info").textContent = items.length + " / " + j.total + " " + t("shown");
  $("#empty").hidden = items.length > 0; $("#more").hidden = items.length >= j.total;
  // 3.88 (Klar stage 1): no recordings at all is not «nothing matches the filters»; the filters sit behind «Filter (n)»
  const nf = fltCount(), none = !(j.disk && j.disk.files);
  // 4.17.1: «Timelapse → Videos» without any video yet: when and where it is made (and «Create video» from the photos)
  const tlNone = F.kind === "timelapse_video" && j.tl && !j.tl.videos && !items.length;
  const et = tlNone ? "No timelapse video yet – one is made every night at about 00:20 from yesterday's photos (Settings → Timelapse)"
    : none && !nf ? "No recordings yet. MoveEye records as soon as it detects something." : "No recordings match the filters";
  $("#empty-t").dataset.i18n = et; $("#empty-t").textContent = t(et); $("#empty-reset").hidden = !nf || tlNone;
  $("#empty-tlmk").hidden = !(tlNone && j.tl.photos >= 2); $("#empty-tlmk").dataset.day = (j.tl && j.tl.last_day) || "";
  $("#flt-n").textContent = nf ? "(" + nf + ")" : "";
  fillOptions(j);
  if (reset && MAP.on) mapLoad();
  if (openAfter && items.length) { const n = openAfter; openAfter = null; const i = items.findIndex(x => x.name === n); openAt(i >= 0 ? i : 0, items); }
}

function fltCount() { return ["from", "to", "kind", "schedule", "source", "q", "fav", "place", "fa"].filter(k => F[k]).length + (F.sort && F.sort !== "new" ? 1 : 0); }
function fillOptions(j) {
  const ss = $("#f-sched"), cur = F.schedule;
  $("#w-sched").hidden = !j.schedules.length;
  ss.textContent = "";
  const add = (v, label) => { const o = el("option", "", label); o.value = v; ss.appendChild(o); };
  add("", t("All") + " (" + j.counts.all + ")");
  add("any", t("Inside any schedule") + " (" + j.counts.any + ")");
  add("none", t("Outside all schedules") + " (" + j.counts.none + ")");
  j.schedules.forEach(s => add(String(s.index), (s.active_now ? "● " : "") + s.name + " · " + s.start + "–" + s.end + " · " + fmtDays(s.days)
      + " (" + s.count + ")" + (s.enabled ? "" : " [" + t("off") + "]")));
  ss.value = cur; if (ss.value !== cur) { F.schedule = ""; ss.value = ""; }
  const sr = $("#f-src"), cs = F.source; sr.textContent = "";
  const a0 = el("option", "", t("All sources")); a0.value = ""; sr.appendChild(a0);
  j.sources.forEach(n => { const o = el("option", "", n); o.value = n; sr.appendChild(o); });
  sr.value = cs; if (sr.value !== cs) { F.source = ""; sr.value = ""; }
  $("#w-src").hidden = !j.sources.length;
  const pl = $("#f-place"), cp = F.place; pl.textContent = ""; PLACES = j.places || [];
  const p0 = el("option", "", t("All places")); p0.value = ""; pl.appendChild(p0);
  PLACES.forEach(p => { const o = el("option", "", p.name + " (" + p.count + ")"); o.value = p.id; pl.appendChild(o); });
  if (j.no_place && PLACES.length) { const o = el("option", "", t("Without location") + " (" + j.no_place + ")"); o.value = "none"; pl.appendChild(o); }
  pl.value = cp; if (pl.value !== cp) { F.place = ""; pl.value = ""; }
  $("#w-place").hidden = !PLACES.length;
}

function card(it) {
  const c = el("div", "rc"); c.dataset.name = it.name;
  const th = el("div", "th");
  const img = el("img"); img.loading = "lazy"; img.alt = "";
  img.src = "/rec/thumb/" + encodeURIComponent(it.name);
  img.onerror = () => { img.remove(); th.insertBefore(document.createTextNode(it.kind === "video" ? "▶" : "🖼"), th.firstChild); };
  th.appendChild(img);
  if (it.kind === "video") th.appendChild(el("div", "play", "▶"));
  if (it.false) th.appendChild(el("span", "fatag", "👎 " + FA_TXT()[it.false]));
  th.appendChild(el("span", "tag" + (it.recording ? " live" : ""), it.recording ? "● REC" : (it.timelapse ? "⏱ " : "") + (it.kind === "video" ? "▶ " + fmtDur(it.duration) : t(it.timelapse ? "Timelapse" : "Image"))));
  const st = el("button", "star" + (it.fav ? " on" : ""), it.fav ? "★" : "☆"); st.title = t("Favorites are never deleted by the automatic cleanup");
  st.onclick = async e => { e.stopPropagation(); await setFav([it.name], !it.fav); it.fav = !it.fav; st.className = "star" + (it.fav ? " on" : ""); st.textContent = it.fav ? "★" : "☆"; };
  const cb = el("input", "chk"); cb.type = "checkbox"; cb.onclick = e => e.stopPropagation();
  cb.onchange = () => toggleSel(it.name, cb.checked, c);
  th.append(cb, st);
  const body = el("div", "rb");
  body.appendChild(el("b", "", it.time));
  body.appendChild(el("div", "mut", [fmtSize(it.size), it.persons ? it.persons + " " + t("persons") : "", it.timelapse ? "⏱ " + t("Timelapse") : (it.source || "")].filter(Boolean).join(" · ")));
  if (it.schedules.length) { const ch = el("div", "chips"); it.schedules.forEach(n => ch.appendChild(el("span", "chip", n))); body.appendChild(ch); }
  if (it.note) body.appendChild(el("div", "mut", it.note));                    // 639zzp: the note of a QR card
  c.append(th, body);
  c.onclick = () => { if (selecting) { cb.checked = !cb.checked; toggleSel(it.name, cb.checked, c); } else openAt(items.indexOf(it), items); };
  return c;
}
async function setFav(names, value) { const r = await post("/api/rec/fav", {names: names, value: value}); return r; }

function toggleSel(name, on, c) { on ? selected.add(name) : selected.delete(name); c.classList.toggle("sel", on); updateSelBtn(); }
function updateSelBtn() {
  const n = selected.size;
  const d = $("#btn-delsel"), z = $("#btn-zipsel"), s = $("#btn-starsel");
  d.hidden = z.hidden = s.hidden = !selecting;
  d.textContent = t("Delete selected") + " (" + n + ")"; z.textContent = t("Download ZIP") + " (" + n + ")"; s.textContent = "★ " + t("Protect selected") + " (" + n + ")";
  d.disabled = z.disabled = s.disabled = !n;
}
function setSelecting(on) {
  selecting = on; document.body.classList.toggle("selecting", on);
  $("#btn-select").textContent = on ? t("Cancel selection") : t("Select");
  if (!on) { selected.clear(); document.querySelectorAll(".rc.sel").forEach(c => c.classList.remove("sel")); document.querySelectorAll(".chk").forEach(c => c.checked = false); }
  updateSelBtn();
}
async function remove(names) {
  const msg = names.length === 1 ? t("Delete this recording?") : names.length + " " + t("recordings?");
  if (!confirm(msg)) return false;
  const r = await post("/api/rec/delete", {names, lang: LANG});
  if (!r.ok) alert("⚠ " + (r.error || "error"));
  return true;
}
function zip(names) { $("#zipnames").value = JSON.stringify(names); $("#zipform").submit(); }
// share a picture / video (with the small logo, if switched on): the phone's share menu, otherwise download
async function recShare(it) {
  const b = $("#m-share"), note = $("#m-note"); const video = /\.mp4$/i.test(it.name);
  const url = "/rec/share/" + encodeURIComponent(it.name) + "?cap=" + encodeURIComponent(it.time) + "&lang=" + LANG;
  b.disabled = true; if (video) note.textContent = t("Preparing the video for sharing …");
  try {
    const r = await fetch(url); if (!r.ok) throw new Error(await r.text());
    const bl = await r.blob(), f = new File([bl], it.name, {type: video ? "video/mp4" : "image/jpeg"});
    note.textContent = "";
    if (navigator.canShare && navigator.canShare({files: [f]})) { await navigator.share({files: [f], title: "MoveEye – " + it.time}); }
    else { const a = el("a"); a.href = URL.createObjectURL(bl); a.download = it.name; a.click(); setTimeout(() => URL.revokeObjectURL(a.href), 5000); }
  } catch (e) { if (!(e && e.name === "AbortError")) note.textContent = "⚠ " + (e.message || e); }
  b.disabled = false;
}

// ---- viewer ----
let ML = [];                                          // the list the viewer walks through (the grid or a place on the map)
function openAt(i, list) {
  if (list) ML = list;
  if (i < 0 || i >= ML.length) return;
  modalIdx = i; const it = ML[i], token = ++modalToken;
  $("#modal").hidden = false;
  $("#m-title").textContent = it.time; $("#m-meta").textContent = [fmtSize(it.size), it.source || "", it.schedules.join(", "), it.note || ""].filter(Boolean).join(" · ");
  $("#m-dl").href = "/rec/file/" + encodeURIComponent(it.name) + "?dl=1"; $("#m-dl").setAttribute("download", it.name);
  $("#m-share").onclick = () => recShare(it); $("#m-share").title = t("Share");
  if (!$("#m-qr") && window.qrBtn) { const q = qrBtn(() => location.origin + "/rec/file/" + encodeURIComponent(ML[modalIdx].name), qrT("Recording"), {note: qrT("Opens the recording on the phone (with the password of MoveEye).")}); q.id = "m-qr"; $("#m-share").after(q); }   // 585
  $("#m-pdf").href = "/rec/report/" + encodeURIComponent(it.name) + "?lang=" + LANG; $("#m-pdf").title = t("Event report (PDF) for the police / insurance");
  $("#m-fav").textContent = it.fav ? "★" : "☆"; $("#m-fav").style.color = it.fav ? "var(--yel)" : "";
  faRow(it);
  $("#m-prev").disabled = i === 0; $("#m-next").disabled = i === ML.length - 1;
  const body = $("#m-body"), note = $("#m-note"); body.textContent = ""; note.textContent = "";
  if (it.kind === "image") { const im = el("img"); im.src = "/rec/file/" + encodeURIComponent(it.name); body.appendChild(im); }
  else showVideo(it, token);
  let pw = $("#m-panow"); if (!pw) { pw = el("div"); pw.id = "m-panow"; pw.style.cssText = "margin:8px 0"; body.after(pw); } pw.textContent = "";   // 5.10.0: 📸 / 🌐
  if (it.pano && window.mwPano) { const fb = el("button", "", "⛶ " + t("Full screen")); fb.type = "button"; fb.id = "m-pano";
    fb.onclick = () => mwPano.open("/rec/file/" + encodeURIComponent(it.name), it.pano, it.kind === "video"); pw.appendChild(fb); }
}
async function showVideo(it, token) {
  const body = $("#m-body"), note = $("#m-note");
  note.textContent = t("Preparing video…");
  for (let n = 0; n < 1200; n++) {                    // converting a long clip can take a while: poll up to ~30 min
    const r = await post("/api/rec/prepare", {name: it.name});
    if (token !== modalToken) return;                 // the viewer was closed or moved on
    if (r.state === "ready") {
      const v = el("video"); v.controls = true; v.autoplay = true; v.playsInline = true; v.src = r.url; body.appendChild(v); note.textContent = ""; return;
    }
    if (r.state === "converting") { note.textContent = t("Converting for the browser (one time)…"); await sleep(1500); continue; }
    if (r.state === "live") { note.textContent = t("Still recording - available when it ends."); return; }
    if (r.state === "unsupported") {
      note.textContent = t("This video uses a codec browsers cannot play. Install ffmpeg on the Pi (sudo apt install ffmpeg) or download the file."); return;
    }
    note.textContent = t("Error") + ": " + (r.error || r.state); return;
  }
}
function closeModal() { modalToken++; $("#modal").hidden = true; $("#m-body").textContent = ""; modalIdx = -1; }
$("#m-close").onclick = closeModal;
$("#m-prev").onclick = () => openAt(modalIdx - 1);
$("#m-next").onclick = () => openAt(modalIdx + 1);
$("#m-fav").onclick = async () => { const it = ML[modalIdx]; if (!it) return; await setFav([it.name], !it.fav); it.fav = !it.fav; openAtKeep(); load(true); };
function openAtKeep() { const it = ML[modalIdx]; if (it) { $("#m-fav").textContent = it.fav ? "★" : "☆"; $("#m-fav").style.color = it.fav ? "var(--yel)" : ""; } }
$("#m-del").onclick = async () => { const it = ML[modalIdx]; if (it && await remove([it.name])) { closeModal(); load(true); loadStats(); } };
$("#modal").addEventListener("click", e => { if (e.target.id === "modal") closeModal(); });
addEventListener("keydown", e => {
  if ($("#modal").hidden) return;
  if (e.key === "Escape") closeModal(); else if (e.key === "ArrowLeft") openAt(modalIdx - 1); else if (e.key === "ArrowRight") openAt(modalIdx + 1);
});

// ---- statistics ----
async function loadStats() {
  const p = new URLSearchParams({days: 14}); if (tlDay) p.set("day", tlDay);
  let j; try { j = await (await fetch("/api/recordings/stats?" + p)).json(); } catch (e) { return; }
  if (!tlDay) tlDay = ymd(new Date());
  if (!j.day) { const p2 = new URLSearchParams({days: 14, day: tlDay}); try { j = await (await fetch("/api/recordings/stats?" + p2)).json(); } catch (e) { return; } }
  const heat = $("#heat"); heat.textContent = "";
  const max = Math.max(1, ...j.heat.map(r => Math.max(...r)));
  heat.appendChild(el("span", "hl", ""));
  for (let h = 0; h < 24; h++) heat.appendChild(el("span", "hl", h % 6 === 0 ? String(h) : ""));
  j.heat.forEach((row, d) => {
    heat.appendChild(el("span", "hl", DAYN()[d]));
    row.forEach((n, h) => { const c = el("span", "c"); c.title = DAYN()[d] + " " + pad(h) + ":00 · " + n + " " + t("events");
      if (n) { c.style.background = "var(--acc)"; c.style.opacity = String(0.22 + 0.78 * n / max); c.style.borderColor = "transparent"; } heat.appendChild(c); });
  });
  const mx = Math.max(1, ...j.days.map(d => d.count)), db = $("#dbars"); db.textContent = "";
  j.days.forEach(d => {
    const b = el("div", "d" + (d.date === tlDay ? " on" : "")); b.title = d.date + " · " + d.count + " " + t("events");
    const i = el("i"); i.style.height = Math.max(2, 100 * d.count / mx * 0.8) + "%"; b.append(i, el("small", "", d.date.slice(8)));
    b.onclick = () => { tlDay = d.date; setDates(d.date, d.date); loadStats(); }; db.appendChild(b);
  });
  // 2.98.15 (Konzept-Check): one timeline - the small strip here became a link to the page «Zeitleiste» (523)
  $("#tl-title").textContent = t("Timeline") + " · " + tlDay + " · " + j.events.length + " " + t("events") + " →";
  $("#tl-go").href = "/timeline?day=" + tlDay + "&mode=day";
}

// ---- filter controls ----
function setDates(a, b) { F.from = a; F.to = b; $("#f-from").value = a; $("#f-to").value = b; load(true); }
document.querySelectorAll(".quick button").forEach(b => b.onclick = () => {
  const now = new Date(), d1 = new Date(now), d7 = new Date(now);
  d1.setDate(d1.getDate() - 1); d7.setDate(d7.getDate() - 6);
  const q = b.dataset.q;
  if (q === "all") setDates("", ""); else if (q === "today") setDates(ymd(now), ymd(now));
  else if (q === "yday") setDates(ymd(d1), ymd(d1)); else setDates(ymd(d7), ymd(now));
});
$("#f-from").onchange = () => { F.from = $("#f-from").value; load(true); };
$("#f-to").onchange = () => { F.to = $("#f-to").value; load(true); };
// 4.17.1: «Timelapse» = the videos (default), a second choice «Videos / Photos» below (the ~1640 photos buried the videos)
document.querySelectorAll("#f-kind button").forEach(b => b.onclick = () => { F.kind = b.dataset.kind === "timelapse" ? "timelapse_video" : b.dataset.kind; markKind(); load(true); });
document.querySelectorAll("#f-tlk button").forEach(b => b.onclick = () => { F.kind = b.dataset.tlk; markKind(); load(true); });
function markKind() {
  if (F.kind === "timelapse") F.kind = "timelapse_video";
  const tl = F.kind.indexOf("timelapse") === 0;
  document.querySelectorAll("#f-kind button").forEach(b => b.classList.toggle("sel", tl ? b.dataset.kind === "timelapse" : b.dataset.kind === F.kind));
  $("#f-tlk").hidden = !tl;
  document.querySelectorAll("#f-tlk button").forEach(b => b.classList.toggle("sel", b.dataset.tlk === F.kind));
}
$("#empty-tlmk").onclick = async () => {
  const b = $("#empty-tlmk"); b.disabled = true;
  try { const r = await (await fetch("/api/timelapse", {method: "POST", headers: {"Content-Type": "application/json"},
      body: JSON.stringify({action: "render", day: (b.dataset.day || "").replace(/-/g, ""), lang: LANG})})).json();
    $("#empty-t").textContent = r.ok ? t("Preparing video…") : t("Error") + ": " + (r.error || "?"); } catch (e) {}
  setTimeout(() => { b.disabled = false; }, 3000);
};
$("#f-sched").onchange = () => { F.schedule = $("#f-sched").value; load(true); };
$("#f-src").onchange = () => { F.source = $("#f-src").value; load(true); };
$("#f-place").onchange = () => { F.place = $("#f-place").value; load(true); };

// ---- false alarms: «was nothing» + suggestions ----
Object.assign(I18N.de, {"Continuous recording (all the time, few pictures per second) with a timeline": "Daueraufnahme (immer, wenige Bilder pro Sekunde) mit Zeitleiste", "Continuous recording: keep (hours)": "Daueraufnahme: behalten (Stunden)", "Continuous recording: pictures per second": "Daueraufnahme: Bilder pro Sekunde", "🎞 Continuous recording": "🎞 Daueraufnahme", "Continuous recording": "Daueraufnahme", "recording now": "wird gerade aufgenommen", "alarms": "Alarme", "Tap a blue piece to watch it. Red lines: alarms.": "Ein blaues Stück antippen zum Ansehen. Rote Striche: Alarme.", "Continuous recording is off (Settings → Recording).": "Daueraufnahme ist aus (Einstellungen → Aufnahme)."});
Object.assign(I18N.de, {"Event report (PDF) for the police / insurance": "Ereignisbericht (PDF) für Polizei / Versicherung"});
Object.assign(I18N.de, {"The simulator re-enacts it – 60 s, then MoveEye knows it": "Der Simulator stellt es nach – 60 s, dann kennt MoveEye das", "What if …? Re-enact it in the simulator": "Was wäre wenn …? Im Simulator nachstellen", "Re-enacted in the simulator": "Im Simulator nachgestellt", "False alarms": "Fehlalarme", "Animal": "Tier", "Wind / branches": "Wind / Äste", "Light / shadow": "Licht / Schatten", "Rain": "Regen", "Car": "Auto", "Other": "Anderes", "Was nothing (false alarm)": "War nichts (Fehlalarm)", "Was nothing - what was it?": "War nichts – was war es?", "Was real after all": "War doch echt", "false alarms marked in the last": "Fehlalarme markiert in den letzten", "days": "Tagen", "of": "von", "suggestions:": "Vorschläge:", "Open": "Öffnen", "Take over": "Übernehmen", "Switch on the automatic wind detection": "Automatische Wind-Erkennung einschalten", "Less sensitive to light changes": "Weniger empfindlich auf Lichtwechsel", "Switch on the automatic rain detection": "Automatische Regen-Erkennung einschalten", "Detect rain earlier": "Regen früher erkennen", "Switch on the vehicle filter": "Fahrzeug-Filter einschalten", "Somewhat less sensitive overall": "Insgesamt etwas weniger empfindlich"});
const FA_TXT = () => ({animal: "🐾 " + t("Animal"), wind: "🌿 " + t("Wind / branches"), light: "💡 " + t("Light / shadow"), rain: "🌧 " + t("Rain"), car: "🚗 " + t("Car"), other: "❓ " + t("Other")});
function faRow(it) {
  const r = $("#m-farow"); r.textContent = ""; r.hidden = true;
  $("#m-fa").hidden = !!it.timelapse; $("#m-fa").classList.toggle("on", !!it.false);
  $("#m-fa").title = t("Was nothing (false alarm)");
  $("#m-fa").onclick = () => { r.hidden = !r.hidden; };
  const wi = $("#m-wi"); if (wi) { wi.hidden = !!it.timelapse; wi.title = t("What if …? Re-enact it in the simulator");      // 2.96.5: makeover 8
    wi.onclick = async () => { wi.disabled = true; const q = await post("/api/whatif", {name: it.name, lang: LANG}); wi.disabled = false;
      toast(q.ok ? "🧪 " + t("Re-enacted in the simulator") + " · " + (q.text || "") : "⚠ " + (q.error || t("error"))); }; }
  r.appendChild(el("span", "mut", t("Was nothing - what was it?")));
  Object.entries(FA_TXT()).forEach(([k, v]) => { const b = el("button", "sec" + (it.false === k ? " on" : ""), v); b.type = "button";
    b.onclick = () => faSet(it, k); r.appendChild(b); });
  if (it.false) { const b = el("button", "sec", "↩ " + t("Was real after all")); b.type = "button"; b.onclick = () => faSet(it, ""); r.appendChild(b); }
}
async function faSet(it, cause) {
  await post("/api/rec/false", {names: [it.name], cause: cause}); it.false = cause || null; faRow(it);
  const c = document.querySelector('.rc[data-name="' + CSS.escape(it.name) + '"]'); if (c) { const n = card(it); c.replaceWith(n); }
  toast(cause ? "👎 " + FA_TXT()[cause] : "↩ " + t("Was real after all")); faLoad();
  if (cause) { try { const L_ = await (await fetch("/api/learn")).json();             // 2.96.8: makeover 21 - learn from it in the simulator
    if (L_.fa_learn_auto) { const q = await post("/api/learn", {do: "falearn", name: it.name, cause: cause, lang: LANG});
      if (q.ok) toast("🧪 " + t("The simulator re-enacts it – 60 s, then MoveEye knows it")); } } catch (e) {} }
}
async function faLoad() {
  let j; try { j = await (await fetch("/api/fa?lang=" + LANG, {cache: "no-store"})).json(); } catch (e) { return; }
  const c = $("#fa-card"); c.textContent = ""; c.hidden = !(j.suggestions || []).length;
  if (c.hidden) return;
  c.appendChild(el("div", "fah", "💡 " + j.false + " " + t("false alarms marked in the last") + " " + j.days + " " + t("days") + " (" + t("of") + " " + j.total + ") – " + t("suggestions:")));
  j.suggestions.forEach(x => { const r = el("div", "fas"); r.appendChild(el("span", "", x.text + " (" + x.n + "×)"));
    if (x.link) { const a = el("a", "btn sec", t("Open")); a.href = x.link; r.appendChild(a); }
    else { const b = el("button", "", t("Take over")); b.type = "button"; b.onclick = async () => { const q = await post("/api/fa", {id: x.id, lang: LANG}); toast(q.ok ? "✓ " + t("Saved") : "⚠"); faLoad(); }; r.appendChild(b); }
    c.appendChild(r); });
}
// ---- continuous recording: 24 h timeline, one cell = 10 minutes, red marks = alarms ----
const LP = {day: ""};
async function loopLoad() {
  if (!LP.day) LP.day = ymd(new Date());
  let j; try { j = await (await fetch("/api/loop?day=" + LP.day, {cache: "no-store"})).json(); } catch (e) { return; }
  const card = $("#loopcard"); card.hidden = !j.on && !(j.days || []).length; if (card.hidden) return;
  $("#lp-day").value = LP.day;
  const tl = $("#lp-tl"); tl.textContent = "";
  const segs = {}; (j.segments || []).forEach(s => { const k = Math.floor(s.min / 10); if (!segs[k] || segs[k].live) segs[k] = s; });   // a finished piece wins
  const list = (j.segments || []).filter(s => !s.live).map(s => ({name: s.name, kind: "video", time: LP.day + " " + s.start, size: s.size, schedules: [], source: t("Continuous recording")}));
  for (let i = 0; i < 144; i++) { const s = segs[i], c = el("i", s ? (s.live ? "live" : "on") : ""); const hh = String(Math.floor(i / 6)).padStart(2, "0"), mm = String(i % 6 * 10).padStart(2, "0");
    c.title = hh + ":" + mm + (s ? (s.live ? " · " + t("recording now") : "") : " · –");
    if (s && !s.live) c.onclick = () => openAt(list.findIndex(x => x.name === s.name), list);
    tl.appendChild(c); }
  (j.events || []).forEach(m => { const b = el("b"); b.style.left = (m / 1440 * 100) + "%"; tl.appendChild(b); });
  $("#lp-info").textContent = (j.segments || []).length + " × 10 min" + ((j.events || []).length ? " · " + j.events.length + " " + t("alarms") : "");
  $("#lp-note").textContent = j.on ? t("Tap a blue piece to watch it. Red lines: alarms.") : t("Continuous recording is off (Settings → Recording).");
}
$("#lp-day").onchange = () => { LP.day = $("#lp-day").value; loopLoad(); };
$("#lp-prev").onclick = () => { const d = new Date(LP.day + "T12:00"); d.setDate(d.getDate() - 1); LP.day = ymd(d); loopLoad(); };
$("#lp-next").onclick = () => { const d = new Date(LP.day + "T12:00"); d.setDate(d.getDate() + 1); LP.day = ymd(d); loopLoad(); };
$("#loopcard").addEventListener("toggle", () => { if ($("#loopcard").open) loopLoad(); });
setTimeout(loopLoad, 400); setInterval(() => { if ($("#loopcard").open && !document.hidden) loopLoad(); }, 60000);
$("#btn-fa").onclick = () => { F.fa = F.fa ? "" : "1"; $("#btn-fa").classList.toggle("on", !!F.fa); load(true); };
setTimeout(faLoad, 300);

// ---- map of the places (OpenStreetMap tiles, drawn without any library) ----
let PLACES = [];
const MAP = {on: false, z: 3, cx: 0, cy: 0, pts: [], places: [], sel: "", online: true, bad: 0, fitted: false};
const mapW = (lat, lon, z) => { const s = 256 * Math.pow(2, z), r = Math.max(-85, Math.min(85, lat)) * Math.PI / 180;
  return [(lon + 180) / 360 * s, (1 - Math.log(Math.tan(r) + 1 / Math.cos(r)) / Math.PI) / 2 * s]; };
async function mapLoad() {
  const p = new URLSearchParams(); Object.entries(F).forEach(([k, v]) => { if (v) p.set(k, v); }); p.set("map", "1"); p.set("limit", 1);
  let j; try { j = await (await fetch("/api/recordings?" + p)).json(); } catch (e) { return; }
  MAP.pts = j.points || []; MAP.online = j.map_online !== false;
  const used = new Set(MAP.pts.map(x => x.place));
  MAP.places = (j.places || []).filter(x => used.has(x.id)).map(x => Object.assign({}, x, {n: MAP.pts.filter(q => q.place === x.id).length}));
  if (!MAP.places.some(x => x.id === MAP.sel)) { MAP.sel = ""; $("#map-pop").textContent = ""; }
  $("#map-attr").hidden = !MAP.online;
  mapNote(); if (!MAP.fitted) mapFit(); else mapDraw(); if (MAP.sel) mapPop(MAP.sel);
}
function mapNote() {
  const n = $("#map-note");
  n.textContent = !MAP.pts.length ? t("No recordings with a location yet. Photos and videos get one when the GPS position is known (phone or fixed place in the settings).")
    : MAP.pts.length + " " + t("recordings with location") + (!MAP.online ? " · " + t("Map background is switched off in the settings.")
    : MAP.bad > 3 ? " · " + t("Map background not reachable (offline?) – the points are still right.") : "");
}
function mapFit() {
  const m = $("#map"), w = m.clientWidth || 600, h = m.clientHeight || 400, P = MAP.places.length ? MAP.places : [{lat: 46.8, lon: 8.2}];
  let z = P.length === 1 ? 13 : 16;
  for (; z > 2; z--) {
    const xy = P.map(p => mapW(p.lat, p.lon, z)), xs = xy.map(a => a[0]), ys = xy.map(a => a[1]);
    if (Math.max(...xs) - Math.min(...xs) < w - 90 && Math.max(...ys) - Math.min(...ys) < h - 90) break;
  }
  if (!MAP.places.length) z = 7;
  const xy = P.map(p => mapW(p.lat, p.lon, z));
  MAP.z = z; MAP.cx = (Math.min(...xy.map(a => a[0])) + Math.max(...xy.map(a => a[0]))) / 2; MAP.cy = (Math.min(...xy.map(a => a[1])) + Math.max(...xy.map(a => a[1]))) / 2;
  MAP.fitted = MAP.places.length > 0; mapDraw();
}
function mapZoom(dz, px, py) {
  const m = $("#map"), w = m.clientWidth, h = m.clientHeight; if (px === undefined) { px = w / 2; py = h / 2; }
  const z2 = Math.max(2, Math.min(18, MAP.z + dz)); if (z2 === MAP.z) return;
  const f = Math.pow(2, z2 - MAP.z), wx = MAP.cx - w / 2 + px, wy = MAP.cy - h / 2 + py;
  MAP.cx = wx * f - px + w / 2; MAP.cy = wy * f - py + h / 2; MAP.z = z2; mapDraw();
}
function mapDraw() {
  const m = $("#map"), w = m.clientWidth, h = m.clientHeight, z = MAP.z, N = Math.pow(2, z), x0 = MAP.cx - w / 2, y0 = MAP.cy - h / 2;
  const T = m.querySelector(".mtiles"), have = {}; T.querySelectorAll("img").forEach(i => { have[i.dataset.k] = i; });
  if (MAP.online) {
    for (let ty = Math.floor(y0 / 256); ty <= Math.floor((y0 + h) / 256); ty++) {
      if (ty < 0 || ty >= N) continue;
      for (let tx = Math.floor(x0 / 256); tx <= Math.floor((x0 + w) / 256); tx++) {
        const k = z + "/" + (((tx % N) + N) % N) + "/" + ty;
        let im = have[k + "@" + tx];
        if (!im) { im = el("img"); im.alt = ""; im.dataset.k = k + "@" + tx; im.onerror = () => { im.style.visibility = "hidden"; MAP.bad++; mapNote(); };
          im.referrerPolicy = "origin"; im.src = "https://tile.openstreetmap.org/" + k + ".png"; T.appendChild(im); }
        im.style.left = Math.round(tx * 256 - x0) + "px"; im.style.top = Math.round(ty * 256 - y0) + "px"; im.dataset.keep = "1";
      }
    }
  }
  T.querySelectorAll("img").forEach(i => { if (i.dataset.keep) delete i.dataset.keep; else i.remove(); });
  const Pn = m.querySelector(".mpins"); Pn.textContent = "";
  if (z >= 13) MAP.pts.forEach(p => { const [x, y] = mapW(p.lat, p.lon, z); if (x < x0 - 20 || x > x0 + w + 20 || y < y0 - 20 || y > y0 + h + 20) return;
    const d = el("div", "mdot"); d.style.left = (x - x0) + "px"; d.style.top = (y - y0) + "px"; Pn.appendChild(d); });
  MAP.places.forEach(p => { const [x, y] = mapW(p.lat, p.lon, z);
    const b = el("div", "mpin" + (p.id === MAP.sel ? " sel" : ""), String(p.n)); b.title = p.name;
    b.style.left = (x - x0) + "px"; b.style.top = (y - y0) + "px";
    b.onpointerdown = e => e.stopPropagation(); b.onclick = e => { e.stopPropagation(); mapPop(p.id); };
    Pn.appendChild(b); });
}
function mapPop(id) {
  MAP.sel = id; mapDraw();
  const p = MAP.places.find(x => x.id === id), box = $("#map-pop"); box.textContent = ""; if (!p) return;
  const list = MAP.pts.filter(x => x.place === id).sort((a, b) => a.time < b.time ? 1 : -1);
  const pop = el("div", "mpop"), hd = el("div", "mh");
  hd.append(el("b", "", "📍 " + p.name), el("span", "mut", list.length + " " + t("recordings") + " · " + list[list.length - 1].time.slice(0, 10) + (list.length > 1 ? " – " + list[0].time.slice(0, 10) : "")));
  const rn = el("button", "sec", "✎"); rn.type = "button"; rn.title = t("Rename place");
  rn.onclick = async () => { const v = prompt(t("Name of this place (empty = automatic)"), p.name); if (v === null) return; await post("/api/places", {id: id, name: v}); load(true); };
  const only = el("button", "sec", t("Show only this place")); only.type = "button";
  only.onclick = () => { F.place = id; $("#f-place").value = id; load(true); $("#grid").scrollIntoView({behavior: "smooth", block: "start"}); };
  hd.append(rn, only); pop.appendChild(hd);
  const th = el("div", "mth");
  list.slice(0, 24).forEach((it, i) => { const c = el("div"); const im = el("img"); im.loading = "lazy"; im.alt = ""; im.src = "/rec/thumb/" + encodeURIComponent(it.name);
    c.append(im, el("div", "mut", (it.kind === "video" ? "▶ " : "") + it.time.slice(5, 16))); c.onclick = () => openAt(i, list); th.appendChild(c); });
  pop.appendChild(th); box.appendChild(pop);
}
(function () {
  const m = $("#map"), act = new Map(); let last = null, pinch = 0, moved = 0;
  m.addEventListener("pointerdown", e => { m.setPointerCapture(e.pointerId); act.set(e.pointerId, [e.clientX, e.clientY]); moved = 0; m.classList.add("drag");
    if (act.size === 2) { const [a, b] = [...act.values()]; pinch = Math.hypot(a[0] - b[0], a[1] - b[1]); } });
  m.addEventListener("pointermove", e => { if (!act.has(e.pointerId)) return; const o = act.get(e.pointerId); act.set(e.pointerId, [e.clientX, e.clientY]);
    if (act.size === 1) { MAP.cx -= e.clientX - o[0]; MAP.cy -= e.clientY - o[1]; moved += Math.abs(e.clientX - o[0]) + Math.abs(e.clientY - o[1]); mapDraw(); }
    else if (act.size === 2 && pinch) { const [a, b] = [...act.values()], d = Math.hypot(a[0] - b[0], a[1] - b[1]), r = m.getBoundingClientRect();
      if (d / pinch > 1.6 || d / pinch < 0.62) { mapZoom(d > pinch ? 1 : -1, (a[0] + b[0]) / 2 - r.left, (a[1] + b[1]) / 2 - r.top); pinch = d; } } });
  const up = e => { act.delete(e.pointerId); if (!act.size) m.classList.remove("drag"); if (act.size < 2) pinch = 0; };
  m.addEventListener("pointerup", up); m.addEventListener("pointercancel", up);
  m.addEventListener("wheel", e => { e.preventDefault(); const r = m.getBoundingClientRect(); mapZoom(e.deltaY < 0 ? 1 : -1, e.clientX - r.left, e.clientY - r.top); }, {passive: false});
  m.addEventListener("dblclick", e => { const r = m.getBoundingClientRect(); mapZoom(1, e.clientX - r.left, e.clientY - r.top); });
  m.querySelectorAll(".mzoom button").forEach(b => { b.onpointerdown = e => e.stopPropagation();
    b.onclick = e => { e.stopPropagation(); const d = +b.dataset.z; d ? mapZoom(d) : mapFit(); }; });
  $("#map-fit").title = t("Fit");
  addEventListener("resize", () => { if (MAP.on) mapDraw(); });
  function show(on) { MAP.on = on; $("#mapcard").hidden = !on; $("#btn-map").classList.toggle("on", on);
    try { localStorage.setItem("mw-map", on ? "1" : "0"); } catch (e) {}
    if (on) { MAP.fitted = false; mapLoad(); } }
  $("#btn-map").onclick = () => show(!MAP.on);
  let v = null; try { v = localStorage.getItem("mw-map"); } catch (e) {}
  if (v === "1") setTimeout(() => show(true), 0);
})();
$("#f-sort").onchange = () => { F.sort = $("#f-sort").value; load(true); };
$("#btn-fav").onclick = () => { F.fav = F.fav ? "" : "1"; $("#btn-fav").classList.toggle("on", !!F.fav); load(true); };
let qTimer = null;
$("#f-q").oninput = () => { clearTimeout(qTimer); qTimer = setTimeout(() => { F.q = $("#f-q").value.trim(); load(true); }, 300); };
$("#empty-reset").onclick = () => $("#btn-reset").click();
$("#btn-reset").onclick = () => {
  Object.assign(F, {from: "", to: "", kind: "", schedule: "", source: "", q: "", sort: "new", fav: "", place: "", fa: ""}); $("#btn-fa").classList.remove("on");
  $("#f-from").value = $("#f-to").value = $("#f-q").value = ""; $("#f-sort").value = "new"; $("#btn-fav").classList.remove("on"); markKind(); load(true);
};
$("#btn-refresh").onclick = () => { load(true); loadStats(); };
$("#btn-select").onclick = () => setSelecting(!selecting);
$("#btn-delsel").onclick = async () => { if (selected.size && await remove([...selected])) { setSelecting(false); load(true); loadStats(); } };
$("#btn-zipsel").onclick = () => { if (selected.size) zip([...selected]); };
$("#btn-starsel").onclick = async () => { if (selected.size) { await setFav([...selected], true); toast("★ " + selected.size); setSelecting(false); load(true); } };
$("#more").onclick = () => load(false);
$("#b-old").onclick = $("#b-old").onkeydown = e => { if (e.type === "keydown" && e.key !== "Enter") return;   // 4.18.1: the oldest first
  F.sort = "old"; $("#f-sort").value = "old"; load(true); };

(async () => {
  await initAppearance(); markKind(); updateSelBtn();
  const q_ = new URLSearchParams(location.search), d_ = q_.get("day") || "";   // 2.98.14: from the timeline (?open=name&day=…)
  const k_ = q_.get("kind") || "";                                           // 4.17.1: ?kind=video|image|timelapse|timelapse_video|timelapse_photo
  if (["video", "image", "timelapse", "timelapse_video", "timelapse_photo", "pano", "p360"].includes(k_)) { F.kind = k_; markKind(); }
  if (q_.get("open")) { openAfter = q_.get("open"); if (/^\d{4}-\d{2}-\d{2}$/.test(d_)) { tlDay = d_; F.from = F.to = d_; $("#f-from").value = $("#f-to").value = d_; } }
  load(true); loadStats();
})();
/*ALERTS*/
</script></body></html>
"""


def web_specs():
    """key -> spec for every setting that may be changed remotely (reuses the GUI definitions)."""
    specs = {}
    for sec, key, label in TOGGLES:
        if key != "web_stream":                  # the stream must not be switched off from the stream itself
            specs[key] = {"type": "bool"}
    for sec, key, label, lo, hi, step in SLIDERS:
        specs[key] = {"type": "num", "min": lo, "max": hi, "step": step}
    return specs


# 4.90.1 (Besitzer 14.12.2026 13:47): a setting that moved elsewhere - web page and window show, in place of its row, its label
# + this short hint (English key, hx_register); the value stays in the settings file and keeps working, only the row is gone
SETTING_MOVED = {}                           # key -> English hint, e.g. "→ now under Servo type" (639zzzzzzzzzzv)
SECTIONS_ON_SIM_PAGE = ("Simulator",)       # 2.98.14 (Konzept): these settings are on the page Simulator, not under Einstellungen
SECTIONS_OWN_CONTENT = {"Security"}          # 3.72: sections whose card is built by the page itself (password, users, app keys, security
#                                              check) - delivered to the administrator even when no switch is left (the last one,
#                                              «login_https_only», went in 3.23 and the whole card vanished with it)


def schema_for_admin():
    """True = /api/schema is being read by the administrator (or outside a request: window, self-test)"""
    try:
        from flask import g, has_request_context
        return (not has_request_context()) or getattr(g, "role", "admin") == "admin"
    except Exception:
        return True


def web_schema(lang=None, only=None):
    """the settings sections for the page; only = one section with its values (the page Simulator), «Simple» does not apply"""
    out = []
    wt = None                                # Seiten-Tempo (18.12.2026): web_texts() once per call, not once per section (~30×)
    for sec in SECTIONS:
        if only is not None:
            if sec != only:
                continue
            hid = lambda k, s_=None: False
        else:
            if sec in SECTIONS_ON_SIM_PAGE:
                continue
            hid = simple_hidden
        if hid(None, sec):
            continue
        toggles = [{"key": k, "label": tr(l, lang), "value": bool(CFG.get(k))} for s, k, l in TOGGLES if s == sec and k != "web_stream" and not hid(k)]
        sliders = [{"key": k, "label": tr(l, lang), "min": lo, "max": hi, "step": st, "value": CFG.get(k)} for s, k, l, lo, hi, st in SLIDERS if s == sec and not hid(k)]
        for x in sliders:                    # 4.90.1: moved setting -> the page shows only label + hint (SETTING_MOVED)
            if x["key"] in SETTING_MOVED:
                x["moved"] = tr(SETTING_MOVED[x["key"]], lang)
        if wt is None:
            wt = web_texts(lang)
        texts = [x for x in wt if x["section"] == sec and not hid(x["key"])]
        if toggles or sliders or texts or (sec in SECTIONS_OWN_CONTENT and schema_for_admin()):
            out.append({"id": sec, "name": tr(sec, lang), "toggles": toggles, "sliders": sliders, "texts": texts})
    return out


def set_cfg(key, value):
    """Validated setter for the web API. Returns (ok, error_message)."""
    spec = web_specs().get(key)
    if spec is None:
        return False, "unknown setting"
    if spec["type"] == "bool":
        CFG[key] = bool(value)
        if key == "update_unsigned":                     # 3.23: the 24 hours start now (380 update_unsigned_ok)
            CFG["update_unsigned_t"] = time.time() if CFG[key] else 0.0
        sched_user_changed(key); safe_user(key)
        save_settings()
        if key == "patrol":
            log_event("patrol", "Patrol switched ON (web)" if CFG[key] else "Patrol switched OFF (web)")
        _set_cfg_sim(key)
        return True, ""
    try:
        v = float(value)
    except (TypeError, ValueError):
        return False, "not a number"
    if not math.isfinite(v):
        return False, "not a number"
    v = max(spec["min"], min(spec["max"], v))
    v = round(round(v / spec["step"]) * spec["step"], 2)
    CFG[key] = int(round(v)) if isinstance(CFG[key], int) else float(v)
    save_settings()
    _set_cfg_sim(key)
    return True, ""


def _set_cfg_sim(key):
    """«Automatic updates» changed here: the connected simulator gets the same setting (545)"""
    if key == "sim_autoupd" and CFG.get("sim_on") and sim_ready():
        threading.Thread(target=simupd_push, args=(bool(CFG["sim_autoupd"]),), daemon=True, name="simupd").start()


