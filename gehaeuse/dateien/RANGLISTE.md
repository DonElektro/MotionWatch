# Gehäuse v7 Beta-2 · Rangliste (gehaeuse-1), alles gerechnet, nichts gedruckt
Grundurteil: Ohne Haube und mit Regenhaube bewegen sich Kopf und Gabel mechanisch frei (±140° / ±70°, engste Stelle 0,64 mm Lampenhalter 08 ↔ Bügel 05). Bügel 04/05 und Kopf 06 halten nach Schätzung (30 N, Faktor 2,2–4,2, Ziel 2; bei schlechtem Druck teils unter 1).
1. Weitwinkel-Kamera (01): schaut 12° nach OBEN statt wie abgemacht nach unten (v5.2-Doku, bau.json: nach unten; Drehsinn im v6-Modell verkehrt, von mir nachgerechnet). Dazu steckt die Platine unten bis 2 mm in der Wand. → Halterung neu, richtig geneigt, Platz schaffen. Schon in v6 so.
2. Bandhaken (42): reisst am Schlitzende, Faktor PETG 0,69 bei 40 N kurz, 0,31 bei 15 N dauernd und 50 °C. → Ecke stärker runden, Wand dort verdicken. Vorher Bandzug messen (Lasten sind Schätzungen).
3. U-Teil (45): Zug nach aussen 30 N Faktor 0,75 PETG, Ecke zwischen den Lagen. → Ecken dicker oder anders gelegt drucken.
4. Kabelschlaufe: 190 mm reicht bis rund 108° / 124°, für 140° braucht es 223 mm (+ Reserve 245). → Einfachste Lösung: Schwenken auf ±105° begrenzen; sonst längere Schlaufe und Platz neu prüfen. Achtung: Halter hinten empfiehlt 135°.
5. Deckelfuge (02/01): 0 bis 0,2 mm Luft, seitlich 0. → 0,3 mm Spiel rundum.
6. Einbau X1206 (16): Innenhalter geht im Unterteil nicht über die Platine (USB-A 2,3 mm vor). → Anleitung: ausserhalb vormontieren, gekippt einsetzen; Loch im Tablar K3 für die Schraube darunter.
7. Lüftungshauben (01): Aussenplatten beginnen beim Druck 8 mm vor der Wand in der Luft. → 45°-Schräge, bis dahin Stützen.
8. Drucklagen/Angaben: 07 braucht Stützen (Auflage rund 50 mm², Platte 1,1 mm in der Luft), 42 kleine Stützen im Schlitz, 08 wenden, 43 liegt verkehrt. → Teileliste und Platten berichtigen.
9. Transporthaube (34): eine Rippe berührt den Bügel 05 (0,0 mm). → Rippe 0,5–1 mm kürzen.
10. Prüfskript meldet nur Neues gegenüber v6, darum blieb Punkt 1 unbemerkt. → auch alte Fehler melden; Neige-Horn im Werkstatt-Modell 5 mm höher.
Material: 42 eher PETG (249 × 232 mm, in ASA Verzug wahrscheinlich, nur eingeschätzt). ASA rechnet sich überall etwas schwächer als PETG.
K4/PAM8403: kein Fehler, der Platzhalter ist ein 6-mm-Kasten; 1,6-mm-Platine passt mit 0,2 mm Luft.
Ungeprüft: echte Masse von X1206/Pi/Kamera, Bandzug, Schrauben/Einsätze, Wind, Sturz, Slicer, Halter 18/37.
Bilder: /home/claude/pruef/bilder/P1–P6, /home/claude/cad-0e80/{look,schwach_*}.png
