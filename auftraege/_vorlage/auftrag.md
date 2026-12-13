# Auftrag: <kurzer Titel, z. B. «Knopf Schutz im Fenster grösser»>

- **Von:** <wer den Auftrag stellt, z. B. Koordinator (Claude) oder Elektro>
- **Budget USD:** 5.00
- **Zeitlimit Min.:** 120  <10 bis 240; fehlt die Zeile, gilt 120. Am Limit: «⏳ wartet auf mehr Zeit», «➕ Weiter mit mehr Zeit» (+50 %)>
- **Pausiert:** nein  <«ja (Grund)» = MoveEye startet ihn nie von selbst, nur mit «▶ Starten»>
- **Lesen erlaubt:** nein  <«ja» = zusätzlich nur lesende System-Befehle (flatpak list/info/run Bambu Studio, ip neigh, nc -z, vcgencmd, which, free, df, uname, avahi-browse, ls) und die Ordner ~/.var/app/com.bambulab.BambuStudio, ~/Downloads, ~/Applications, /opt (ab MoveEye 4.83.0)>
- **Nach:** –  <Ordner früherer Aufträge, z. B. «2026-12-06_menue-web-1, 2026-12-06_menue-web-2»: startet erst, wenn diese als Einsendung mit «Ergebnis: fertig» vorliegen; im Auftrag holt `python3 werkzeuge/einsendung_holen.py <ordner>` ihr Ergebnis>
- **Dateien:** <welche Teile / Dateien, z. B. quelle/570_fenster.py, werkzeuge/…_test.py>

## Was

<Klein und klar umrissen: was soll danach anders sein? Was nicht anfassen? Ein Auftrag = eine Sache.>

## Wie testen

<Welche kleinen Tests auf dem Pi, z. B. «python3 werkzeuge/bauen.py --pruefen» und «python3 werkzeuge/xyz_test.py --nur a».
Grosse Tests laufen danach auf GitHub.>
