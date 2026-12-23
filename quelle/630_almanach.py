#@ MoveEye – Teil 630: Extras: Überlebens-Almanach. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, rucksack
#@ Einstieg: ALMANAC (Kapitel -> Artikel), ALM_PAGE (/almanach, Route in 550, auch für Gäste), almanac_tip() (Tipp des Abends), alm_notfall_seite()
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/almanach_test.py, werkzeuge/gaesteseite_v2_test.py
#@ Entscheide: in der Hülle von «Mehr» bleibt die eigene Leiste sichtbar, ohne eigenes ✕ / «‹ Mehr» (Besitzer 13.12.2026); neue Artikel und Kapitel «Winter»
#@    (Besitzer 18.12.2026 18:05); die Seite in der Sprache von MoveEye: __TX__ / T() für die Texte der Seite, Artikel mit deutschem Titel als Schlüssel,
#@    Hinweis auf Rätoromanisch, Fusszeile «übersetzt, nicht geprüft» (639zzu_almanach_sprachen, Besitzer 18.12.2026 18:16)
# ---- Überlebens-Almanach (2.95.54): tips and tricks for camping in Switzerland, to look up or to read in the evening;
# offline on the device (/almanach/, also for guests in the same Wi-Fi), «Tipp des Abends» on the TV view. ----
# Überlebens-Almanach für MoveEye: Kapitel -> Artikel. Text: Absätze mit Leerzeile, Listenpunkte mit "- ".
ALMANAC = [
 ("notfall", "🆘", "Notfall", [
  ("Notrufnummern Schweiz", """Merk dir diese Nummern:

- 144 – Sanität / Rettungsdienst: für alle medizinischen Notfälle richtig
- 1414 – Rega (Rettungshelikopter), am besten über die Rega-App: sie schickt deinen Standort mit
- Im Wallis wird die Bergrettung über 144 alarmiert, nicht über 1414
- 112 – europäische Notrufnummer; lässt sich auch ohne PIN wählen
- 117 – Polizei
- 118 – Feuerwehr
- 145 – Tox Info Suisse (Vergiftungen)

Am Telefon: Wo ist der Unfallort (Koordinaten – siehe «Mein Standort» oben im Kapitel)? Wer ruft an und ist wie erreichbar? Was ist passiert? Wie viele Personen sind betroffen, wie sind sie verletzt? Wie ist das Wetter vor Ort?"""),
  ("Kein Netz – was jetzt?", """Für einen Alarm mit dem Handy braucht es wenigstens eine schwache Verbindung zu einem Mobilfunknetz.

- Den Standort wechseln: ein paar Meter höher oder auf eine Kuppe steigen hilft oft.
- Kommst du mit der Rega-App oder 1414 nicht durch, versuche die 112.
- Akku sparen: Bildschirm dunkel, nichts anderes laufen lassen.
- Ohne jedes Netz: alpines Notsignal (siehe «Notsignale»), beim Verletzten bleiben, wenn jemand anderes Hilfe holt.

Wer oft ohne Empfang unterwegs ist: Es gibt Notfunkgeräte und Satelliten-Melder."""),
  ("Notsignale", """Alpines Notsignal: sechsmal pro Minute ein Zeichen geben (rufen, pfeifen, blinken), eine Minute warten, dann wiederholen. Die Antwort: dreimal pro Minute ein Zeichen, eine Minute warten, wiederholen.

Für den Helikopter: Beide Arme schräg hoch wie ein Y bedeutet YES = «Ja, wir brauchen Hilfe». Ein Arm schräg hoch, der andere schräg nach unten wie ein N bedeutet NO = «Nein, wir brauchen keine Hilfe»."""),
  ("Die stabile Seitenlage", """Für Bewusstlose, die normal atmen. Zuerst die Atmung prüfen.

- Neben die Person knien. Den Arm, der dir zugewandt ist, rechtwinklig abspreizen.
- Den anderen Arm auf die Brust der Person legen.
- Die Beine gestreckt nebeneinander legen.
- Die Person an Schulter und Hüfte zu dir drehen, bis der Bauch deutlich zum Boden zeigt.
- Den oberen Arm und das obere Bein anwinkeln – sie stützen den Körper ab.
- Den Kopf leicht nach hinten strecken, sodass der geöffnete Mund nach unten schaut.
- Notruf 144. Vor Kälte, Hitze und Nässe schützen, Atmung immer wieder kontrollieren.

Atmet die Person nicht normal: sofort 144 und wiederbeleben. 30 Mal in der Mitte der Brust drücken, 5–6 cm tief, 100 bis 120 Mal pro Minute, dann 2 Beatmungen – oder ohne Beatmung einfach weiterdrücken. Ist ein Defibrillator (AED) da: einschalten und den Anweisungen folgen.

Das lernt man am besten in einem Kurs, zum Beispiel bei einem Samariterverein."""),
  ("Wiederbelebung (Herzdruckmassage)", """Für eine Person, die nicht reagiert und nicht normal atmet (keine Atmung oder nur vereinzelte, schnappende Atemzüge).

- Laut ansprechen, an den Schultern fassen. Keine Reaktion: laut um Hilfe rufen.
- Sofort 144 anrufen, Lautsprecher an – die Notrufzentrale kann dich am Telefon anleiten. Jemanden einen Defibrillator (AED) holen lassen.
- Die Person flach auf den Rücken legen, auf harten Untergrund.
- Den Handballen auf die Mitte der Brust legen, die andere Hand darauf. Arme gestreckt, Schultern senkrecht über den Händen.
- Fest und schnell drücken: 5–6 cm tief, 100 bis 120 Mal pro Minute. Nach jedem Druck die Brust ganz entlasten. Möglichst ohne Pausen.
- Wer es gelernt hat: nach 30 Mal Drücken 2 Mal beatmen (30:2). Wer nicht beatmen kann oder will: ohne Pause weiterdrücken.
- Ist der AED da: einschalten und genau seinen Anweisungen folgen.
- Sind mehrere Helfer da: etwa alle 2 Minuten ablösen – Drücken ermüdet, und müde drückt man zu wenig tief. Rasch wechseln.
- Weitermachen, bis der Rettungsdienst übernimmt oder die Person wieder normal atmet. Atmet sie wieder: stabile Seitenlage, Atmung weiter beobachten.

Bei Kindern etwa ein Drittel der Brustkorbhöhe tief drücken.

Der einzige Fehler ist, nichts zu tun. Sicher wird man in einem Kurs (BLS-AED), zum Beispiel bei einem Samariterverein."""),
  ("Blutungen", """Stark blutende Wunden: sofort fest auf die Wunde drücken – mit allem, was gerade da ist (sauberes Tuch, Verband, notfalls die Hand). Wenn es geht, den blutenden Arm oder das Bein dabei hochhalten.

Bei starker Blutung sofort 144 anrufen oder jemanden damit beauftragen. Einen kräftigen Druckverband anlegen und weiter drücken, bis Hilfe da ist."""),
  ("Verbrennungen", """Mindestens 10 Minuten unter fliessendem, handwarmem Wasser kühlen (etwa 15–20 °C, nicht eiskalt). Wegen der Gefahr der Unterkühlung nur die verletzte Stelle kühlen – das gilt besonders für Kinder.

- Eingebrannte Kleidung nicht entfernen.
- Nie Hausmittel wie Mehl, Zahnpasta oder Öl auf die Wunde geben.
- Danach mit einem trockenen, sauberen Verband abdecken.

Bei schweren oder grossen Verbrennungen und bei Kindern: 144 anrufen. Im Zweifel die Wunde ärztlich zeigen."""),
  ("Verstauchung und Knochenbruch", """Anzeichen für einen Bruch: starke Schmerzen, Schwellung, Bluterguss; der Arm oder das Bein lässt sich nicht bewegen oder liegt unnatürlich. Eine Verstauchung sieht oft ähnlich aus – im Zweifel wie einen Bruch behandeln.

- Den verletzten Körperteil möglichst wenig bewegen und ruhigstellen – in der Lage, die am wenigsten schmerzt.
- Den Knochen nie selbst gerade richten oder einrenken.
- Behelfsmässig schienen: zwei steife Gegenstände (Stöcke, Äste, zusammengerollte Isomatte oder Zeitung) gut gepolstert seitlich anlegen. Die Schiene reicht über das Gelenk oberhalb und unterhalb der Verletzung. Mit Dreiecktuch, Binde oder Schnur festbinden – nicht direkt über der Bruchstelle und nicht abschnüren.
- Finger oder Zehen frei lassen: werden sie kalt, blass, blau oder taub, die Bänder lockern.
- Einen verletzten Arm mit einem Dreiecktuch am Körper tragen.
- Offener Bruch (Wunde, Knochen sichtbar): steril abdecken, nichts hineindrücken.
- Verstauchung oder Prellung – PECH: Pause (ruhigstellen), Eis (kühlen, nie direkt auf die Haut, ein Tuch dazwischen), Compression (elastische Binde, nicht zu fest), Hochlagern.

144 anrufen bei einem vermuteten Bruch an Bein, Becken oder Wirbelsäule, bei einem offenen Bruch, wenn die Person nicht selbst gehen kann oder blass und kaltschweissig wird (Schock). Im Gelände: Rega 1414. Schmerzen im Nacken oder Rücken nach einem Sturz: die Person nicht bewegen, den Kopf ruhig halten, 144."""),
  ("Kopfverletzung und Schock", """Nach einem Schlag auf den Kopf oder einem Sturz: die Person hinsetzen oder hinlegen lassen und nicht allein lassen. Kurze Bewusstlosigkeit, Erinnerungslücken, Schwindel, Übelkeit oder Kopfschmerzen deuten auf eine Gehirnerschütterung – ärztlich abklären lassen.

Sofort 144 bei diesen Warnzeichen – auch wenn sie erst Stunden später kommen (meist in den ersten 24 Stunden):

- starke Schläfrigkeit, schwer zu wecken, Bewusstlosigkeit
- Kopfschmerzen, die schnell stärker werden
- wiederholtes Erbrechen
- Verwirrung, Sprachstörungen, ungewöhnliches Verhalten
- Krampfanfall
- Taubheit oder Schwäche in einem Körperteil, Seh-, Hör- oder Gleichgewichtsstörungen

Schmerzen im Nacken: den Kopf nicht bewegen. Bewusstlos, atmet aber normal: stabile Seitenlage. Atmet nicht normal: Wiederbelebung.

Schock: Nach einem Unfall, starkem Blutverlust oder einer schweren allergischen Reaktion kann der Kreislauf versagen. Anzeichen: blasse, kühle Haut, kalter Schweiss, schneller Puls, schnelle Atmung, Unruhe oder Verwirrtheit.

- 144 anrufen.
- Blutungen stillen, die Person flach hinlegen.
- Vor Kälte und Hitze schützen: zudecken, gegen den Boden isolieren.
- Nichts zu essen und nichts zu trinken geben.
- Beruhigen, nicht allein lassen, Atmung und Bewusstsein immer wieder prüfen."""),
  ("Erste-Hilfe-Set für das Camping", """- Pflaster in mehreren Grössen, sterile Kompressen, zwei Gazebinden, elastische Binde
- Desinfektionsmittel, Zeckenzange oder -karte, Pinzette, Schere
- Rettungsdecke, Einweghandschuhe, Dreiecktuch
- Blasenpflaster, Wundsalbe, Sonnencreme, Insektenschutz
- Schmerzmittel und eigene Medikamente (genug für ein paar Tage mehr)
- Stirnlampe mit vollen Akkus, Trillerpfeife

Einmal im Jahr durchsehen: Ablaufdaten, verbrauchte Sachen nachfüllen."""),
 ]),
]
# Hauptdatei kleiner (Nov. 2026): only the chapter «Notfall» above stays in the program file (ALMANAC is pinned in bauen.py:
# emergency numbers and first aid are there without the data zip, and almanac_tip() never sees an empty list). The other
# chapters are a plain literal of their own, so bauen.py moves them into the data zip; with the zip the list is the same
# as before. Without the zip /almanach shows the chapter «Notfall» as a plain page (alm_notfall_seite below).
ALMANAC_WEITER = [
 ("wetter", "⛈", "Wetter lesen", [
  ("Gewitter: wie nah ist es?", """Zähle die Sekunden zwischen Blitz und Donner: Drei Sekunden entsprechen etwa einem Kilometer. Wer den Donner hört, ist schon in Reichweite (weniger als etwa 10 km) – jetzt Schutz suchen. Liegen Blitz und Donner 10 Sekunden oder weniger auseinander, besteht unmittelbare Lebensgefahr. Erst wenn eine halbe Stunde lang kein Donner mehr zu hören war, ist das Gewitter vorbei.

Sicher: feste Gebäude und geschlossene Autos. Unsicher: einzelne Bäume, Baumgruppen, Waldränder, Gipfel, freies Feld. Ein Zelt schützt nicht – es ist so gefährlich wie der Aufenthalt im Freien."""),
  ("Draussen vom Gewitter überrascht", """- Weg von Gipfeln, einzelnen Bäumen, Baumgruppen und Waldrändern. Etwas Schutz bieten eine Mulde oder ein Hohlweg – aber kein Bachbett (Hochwasser).
- Zu allen Bäumen und Ästen möglichst 10 m Abstand halten.
- In die Hocke gehen, die Füsse eng zusammen, wenn möglich auf einer isolierenden Unterlage (Rucksack, Isomatte).
- Jede Person für sich, mit Abstand zueinander: mindestens einen Meter, besser drei.
- Abstand zu Metallzäunen; Velos und andere Metallgegenstände weglegen.
- Vom Zelt aus wenn möglich in ein Auto oder ein Gebäude wechseln."""),
  ("Wolken als Wettervorhersage", """Das sind überlieferte Erfahrungsregeln. Sie helfen beim Beobachten, sind aber keine sichere Vorhersage – die Wetter-App und der Luftdruck oben im Kapitel gehören dazu.

- Schäfchenwolken am Morgen: oft schlägt das Wetter im Lauf des Tages um.
- Quellwolken, die schon am Vormittag hoch in die Höhe wachsen: Gewittergefahr am Nachmittag.
- Ein Amboss oben auf einer Wolke: das Gewitter ist da oder kommt.
- Federwolken, die dichter werden und in einen Schleier übergehen: oft kommt in den nächsten ein bis zwei Tagen Regen.
- Ein Hof um Sonne oder Mond: Feuchtigkeit kommt, oft Regen."""),
  ("Föhn und Bise", """Föhn: warmer, trockener Fallwind auf der Alpennordseite. Sehr klare Sicht, die Berge wirken nah. Gefährlich: Sturmböen in Föhntälern (Reuss, Linth, Rhein), Waldbrandgefahr, und wenn er zusammenbricht kommt oft schnell Regen. Zelt gut abspannen.

Bise: kalter Nordostwind im Mittelland, vor allem am Genfersee und im Seeland. Fühlt sich viel kälter an, als das Thermometer zeigt. Das Zelt mit der schmalen Seite in den Wind stellen."""),
  ("Kälte in der Nacht", """Auch im Sommer wird es in den Bergen nachts kalt – pro 100 Höhenmeter etwa 0,6 °C kühler, bei klarem Himmel noch kälter.

- Die Isomatte ist wichtiger als der Schlafsack: von unten verliert man am meisten Wärme.
- Trockene Kleider für die Nacht, nicht die verschwitzten vom Tag.
- Mütze auf, vor dem Schlafen etwas essen und warm trinken, kurz bewegen.
- Eine Flasche mit warmem Wasser (gut verschlossen) im Schlafsack wärmt stundenlang."""),
 ]),
 ("gesundheit", "🩹", "Gesundheit draussen", [
  ("Zecken", """Zecken gibt es in der Schweiz bis etwa 2000 m über Meer; sie können FSME und Borreliose übertragen. Die ganze Schweiz ausser dem Kanton Tessin gilt als FSME-Risikogebiet, die Impfung wird dort im Allgemeinen ab 3 Jahren empfohlen – frag deine Hausärztin.

- Lange Hosen, Socken über die Hosenbeine, Zeckenschutzmittel.
- Abends den ganzen Körper absuchen, auch Kniekehlen, Leisten, Achseln, Haaransatz (bei Kindern Kopf!).
- Eine Zecke sofort mit einer feinen Pinzette, Zeckenzange oder -karte direkt über der Haut fassen und mit gleichmässigem Zug gerade herausziehen. Nicht quetschen, kein Öl, kein Klebstoff. Danach die Stelle desinfizieren.
- Die Stelle markieren und Datum notieren. Wird sie in den nächsten Wochen rot und grösser (Wanderröte) oder kommen Fieber und Gliederschmerzen: zum Arzt."""),
  ("Unterkühlung", """Wer lange friert, verliert mehr Wärme, als der Körper nachliefern kann. Zittern ist die Heizung des Körpers.

- Vor weiterem Auskühlen schützen: aus Wind und Nässe, zudecken (Schlafsack, Rettungsdecke, Jacken) und gegen den kalten Boden isolieren (Isomatte, Rucksack, Äste).
- Nicht zu lange warten mit dem Alarm – besonders in der kalten Jahreszeit: 144 oder Rega 1414.
- Ist die Person verwirrt, sehr schläfrig oder bewusstlos, ist es ein Notfall."""),
  ("Erfrierungen", """Bei Kälte und Wind erfrieren zuerst Finger, Zehen, Nase, Ohren und Wangen. Nasse Kleider, enge Schuhe und Erschöpfung machen es schlimmer.

Erkennen: Die Haut wird weiss oder gräulich und gefühllos. Geht die Erfrierung tiefer, schwillt die Haut an und bildet Blasen; ganz tief ist sie hart und kalt. Oft merkt man es selbst nicht – schaut einander ins Gesicht.

- Zuerst an Unterkühlung denken: aus Wind und Kälte, warm einpacken. Ist die Person wach, etwas Warmes zu trinken geben.
- Langsam mit Körperwärme aufwärmen: kalte Hände in die Achselhöhlen, kalte Füsse an den Bauch einer anderen Person. Wo es geht, in Wasser, das sich angenehm warm anfühlt (etwa 37–39 °C, nicht heiss). Das Aufwärmen kann stark schmerzen.
- Nicht reiben, nicht mit Schnee einreiben, nicht massieren.
- Keine direkte Hitze: nicht ans Feuer, kein Heizkissen – die Person spürt nicht, wenn sie sich verbrennt.
- Nicht auftauen, wenn die Stelle danach wieder gefrieren könnte: erneutes Gefrieren schadet mehr. Dann erst an einem warmen, sicheren Ort aufwärmen.
- Blasen nicht aufstechen, locker und trocken abdecken.

Jede Erfrierung mit Blasen, Verfärbung oder Gefühllosigkeit gehört zum Arzt. Im Gebirge: 144 oder Rega 1414."""),
  ("Hitze und Sonne", """Hitzschlag: Die Haut ist heiss oder gerötet, trocken oder feucht; dazu können Benommenheit, Erbrechen und eine erhöhte Körpertemperatur kommen. Ein Hitzschlag ist lebensgefährlich – sofort 144.

- An einen kühleren Ort bringen, enge Kleider lockern.
- Kühle, feuchte Tücher auflegen, Luft zufächeln. Wenn nötig schneller kühlen: kalte Umschläge an Nacken, Achseln, Leisten, Hand- und Fussgelenken.
- Ist die Person bei Bewusstsein: kühles Wasser in kleinen Schlucken trinken lassen.
- Vorbeugen: Hut, viel trinken, in der Mittagshitze Pause, Sonnenschutz."""),
  ("Höhenkrankheit", """Ab etwa 2400 m über Meer kann jeder höhenkrank werden – auch gut Trainierte. Die Beschwerden kommen meist 6 bis 10 Stunden nach dem Aufstieg, oft in der ersten Nacht.

Anzeichen: Kopfschmerzen, dazu Übelkeit, Appetitlosigkeit, Schwindel, Müdigkeit, Schwäche oder schlechter Schlaf.

Die wichtigste Regel: Wer in der Höhe krank ist, steigt nicht höher.

- Leichte Beschwerden: auf gleicher Höhe bleiben, ausruhen, genug trinken – erst weiter, wenn es ganz vorbei ist.
- Wird es nicht besser oder schlimmer: absteigen. 500 bis 1000 m tiefer hilft meist rasch.
- Notfall – sofort absteigen, nie allein, und Hilfe holen (144 / Rega 1414): Verwirrtheit, unsicherer, torkelnder Gang, Atemnot schon in Ruhe, Husten mit Rasseln oder Brodeln, blaue Lippen.

Vorbeugen: langsam aufsteigen. Über 3000 m pro Tag höchstens etwa 500 m höher schlafen und alle 3 bis 4 Nächte einen Ruhetag einlegen. Die Schlafhöhe zählt mehr als der höchste Punkt des Tages. In der Schweiz betrifft das vor allem Nächte in hoch gelegenen Hütten."""),
  ("Schlangen in der Schweiz", """In der Schweiz gibt es acht Schlangenarten; nur zwei sind giftig: die Aspisviper und die Kreuzotter. Sie leben vor allem an sonnigen Hängen im Jura und in den Alpen, im Mittelland kommen sie praktisch nicht vor.

Vipern haben eine schlitzförmige Pupille, die harmlosen Nattern eine runde. Farbe und Zeichnung sind bei allen Arten sehr verschieden und taugen nicht zum Erkennen. Eine einheimische Schlange, die länger als 90 cm ist, ist sicher harmlos. So nah muss aber niemand hingehen: nicht anfassen, der Schlange den Fluchtweg frei lassen oder ruhig mit etwa 2 m Abstand vorbeigehen. Alle Schlangen sind in der Schweiz geschützt.

Nach einem Biss:

- Ruhe bewahren. Ringe und Uhr am gebissenen Arm ablegen.
- Die Wunde desinfizieren, den Arm oder das Bein ruhigstellen.
- Schonend zum Arzt oder ins Spital – jeder Biss einer Giftschlange gehört in ärztliche Betreuung, auch ohne Beschwerden. Hilfe: 144, Tox Info 145.
- Nicht abbinden, nicht einschneiden, nicht aussaugen, kein Eis, kein Alkohol.

Bisse sind selten, und schwere Verläufe sind die Ausnahme; gefährlich sind vor allem allergische Reaktionen."""),
  ("Wespen und Bienen", """- Keine hastigen Bewegungen. Essensreste und offene Getränke nicht herumstehen lassen.
- Stich: Den Stachel möglichst schnell entfernen, ohne die Giftblase zu quetschen – mit dem Fingernagel oder einer Karte seitlich wegschieben. Kühlen (kaltes Wasser, Kühlgel).
- Stich am Hals, im Mund oder im Rachen: sofort 144 – die Schwellung kann die Atemwege verschliessen.
- Auch 144 bei Anzeichen einer schweren allergischen Reaktion: Ausschlag am ganzen Körper, Herzrasen, Schwindel, Atemnot. Allergiker haben ihr Notfallset immer dabei."""),
  ("Blasen an den Füssen", """Früh reagieren: Spürst du eine heisse, reibende Stelle, sofort ein Blasenpflaster darauf, bevor die Blase entsteht. Eine kleine Blase nicht aufstechen, mit einem Blasenpflaster schützen. Gute Socken (keine Baumwolle), eingelaufene Schuhe, Schnürung prüfen."""),
 ]),
 ("wasser", "💧", "Wasser", [
  ("Wie viel Wasser braucht man?", """Etwa 2–3 Liter pro Person und Tag zum Trinken, bei Hitze oder Anstrengung deutlich mehr. Dazu Wasser zum Kochen und Abwaschen. Dunkler Urin heisst: mehr trinken."""),
  ("Wasser aus Bach und See", """Auch klares Bergwasser kann Keime enthalten (Kühe und Wild weiter oben). Sicher machen:

- Abkochen: Wasser sprudelnd aufkochen lassen. In grosser Höhe etwas länger kochen.
- Filtern: ein Wasserfilter mit feinen Poren hält Bakterien und Parasiten zurück, meist aber keine Viren.
- Tabletten (Chlor oder Chlordioxid): Einwirkzeit auf der Packung beachten.

Trübes Wasser zuerst durch ein Tuch laufen lassen oder stehen lassen, damit sich der Schmutz setzt. Quellen sind meist besser als Bäche, Bäche besser als stehende Tümpel."""),
  ("Wasser finden", """- Grüne, saftige Vegetation und Mulden im Gelände zeigen Wasser an.
- Vögel und Tierpfade führen am Abend oft zu Wasser.
- Brunnen in Dörfern und auf Alpen: «Kein Trinkwasser» beachten.
- Am Morgen: Tau von Gras mit einem Tuch aufsaugen und auswringen (danach trotzdem behandeln)."""),
 ]),
 ("feuer", "🔥", "Feuer", [
  ("Bevor du ein Feuer machst", """Zuerst: Gilt ein Feuerverbot? Bei Trockenheit erlassen die Kantone Feuerverbote im Wald und in Waldnähe – sie gelten auch für Grillstellen. Informationen: Website des Kantons, MeteoSchweiz (Waldbrandgefahr), Schilder vor Ort.

- Nur auf bestehenden Feuerstellen oder mit Erlaubnis des Grundeigentümers.
- Mindestens 10 m Abstand zu Zelten, Bäumen und trockenem Gras.
- Wasser oder Sand zum Löschen bereitstellen.
- Bei starkem Wind kein Feuer."""),
  ("Ein Feuer aufbauen", """Feuer braucht drei Dinge: Brennstoff, Hitze und Luft.

- Zunder: trockenes Gras, Birkenrinde, Tannenzapfen, Watte mit etwas Vaseline.
- Anzündholz: dünne, trockene Ästchen, so dick wie ein Streichholz bis wie ein Finger. Tote Äste, die noch am Baum hängen, sind trockener als die am Boden.
- Brennholz: armdick, erst nachlegen, wenn das Anzündholz gut brennt.

Als Pyramide aufbauen (Zunder in der Mitte, Ästchen schräg darüber wie ein Tipi) – sie brennt schnell an. Als Pagodenfeuer (Hölzer kreuzweise geschichtet wie eine Blockhütte) gibt es gleichmässige Glut zum Kochen. Beim Sternfeuer liegen dicke Äste wie Speichen um die Glut und werden nachgeschoben: sparsam für lange Abende. Von der Windseite her anzünden."""),
  ("Feuer richtig löschen", """Wasser darüber, mit einem Stock umrühren, nochmals Wasser – bis nichts mehr zischt und alles kalt ist (Hand darüber halten). Glut kann unter der Asche tagelang weiterglimmen und bei Wind wieder aufflammen. Nie ein Feuer unbeaufsichtigt lassen."""),
  ("Feuer ohne Streichhölzer", """- Feuerstahl: Funken auf sehr feinen, trockenen Zunder schlagen. Funktioniert auch nass.
- Batterie und Stahlwolle: die Pole einer 9-Volt-Batterie an feine Stahlwolle halten – sie glüht sofort.
- Lupe oder Brillenglas bei starker Sonne.
Übe das zu Hause, bevor du es brauchst."""),
 ]),
 ("orientierung", "🧭", "Orientierung", [
  ("Norden finden mit der Sonne", """Die Sonne steht um die Mittagszeit (in der Schweiz im Sommer etwa um 13:30, im Winter um 12:30) im Süden. Am Morgen ist sie im Osten, am Abend im Westen.

Mit einer Zeigeruhr: den Stundenzeiger auf die Sonne richten. Die Mitte zwischen Stundenzeiger und der 1 (Sommerzeit) bzw. 12 (Winterzeit) zeigt nach Süden.

Mit einem Stock: einen Stock senkrecht in den Boden stecken und die Spitze seines Schattens mit einem Stein markieren. Nach etwa 20 Minuten die neue Schattenspitze markieren. Die Linie vom ersten zum zweiten Stein zeigt von Westen nach Osten."""),
  ("Norden finden in der Nacht", """Den Grossen Wagen suchen (sieben helle Sterne wie eine Pfanne). Die Strecke der beiden hinteren Sterne des «Wagenkastens» fünfmal verlängern – dort ist der Polarstern, ein nicht besonders heller Stern. Er steht fast genau im Norden und bewegt sich die ganze Nacht nicht."""),
  ("Karte und Handy", """- Lade die Karte des Gebiets vorher herunter (z. B. swisstopo-App – sie zeigt auch Wanderwege und funktioniert offline).
- Merk dir markante Punkte: Gipfel, Seen, Kirchtürme, Strassen.
- Ein Zettel mit Notfallnummern und der Adresse des Campingplatzes gehört in den Rucksack – falls der Akku leer ist.
- Verlaufen? Stehen bleiben, nachdenken, zurück zum letzten bekannten Punkt. Im Nebel nicht weiter ins Unbekannte."""),
  ("Kompass: Karte einnorden und Marschzahl", """Mit Karte und Kompass findest du die Richtung auch ohne Handy und ohne Sonne. Am einfachsten geht es mit einem Plattenkompass (durchsichtige Platte mit Drehring).

Karte einnorden – die Karte so hinlegen, dass sie zur Landschaft passt:

- Den Kompass flach auf die Karte legen, die lange Kante entlang einer senkrechten Linie des Kartengitters.
- Karte und Kompass zusammen drehen, bis die rote Nadel parallel zu diesen Linien zum oberen Kartenrand zeigt (Norden).
- Jetzt zeigt jeder Weg auf der Karte in dieselbe Richtung wie draussen.

Marschzahl – eine Richtung von der Karte nehmen und ihr folgen:

- Die Kante der Platte so auf die Karte legen, dass sie vom Standort zum Ziel führt; der Richtungspfeil zeigt zum Ziel.
- Den Drehring drehen, bis seine Nordlinien parallel zum Kartengitter stehen und das N zum oberen Kartenrand zeigt. Am Ring die Gradzahl ablesen: das ist die Marschzahl.
- Den Kompass waagrecht vor den Bauch halten und dich drehen, bis die rote Nadel genau im Nordpfeil des Rings liegt. Der Richtungspfeil zeigt jetzt die Marschrichtung.
- Einen auffälligen Punkt in dieser Richtung anpeilen (Baum, Fels), hingehen, neu peilen.

Missweisung: Die Nadel zeigt zum magnetischen Norden, nicht genau zum Kartennorden. In der Schweiz sind das zurzeit etwa 3° nach Osten – für Wanderungen meist vernachlässigbar (auf 1 km etwa 50 m). Handy, Messer, Metall und Stromleitungen lenken die Nadel ab: Abstand halten."""),
  ("Wanderzeit rechnen", """Faustregel der Schweizer Wanderwege:

- 4 km Weg: 1 Stunde.
- Dazu pro 400 Höhenmeter hinauf: 1 Stunde.
- Dazu pro 800 Höhenmeter hinunter: 1 Stunde.

Die drei Zeiten zusammenzählen. Beispiel: 10 km, 600 m hinauf, 400 m hinunter: 2 h 30 + 1 h 30 + 30 Min. = 4 h 30.

Das ist reine Gehzeit ohne Pausen. Mit Kindern, schwerem Rucksack, im Schnee oder weglos deutlich mehr rechnen. Eine Gruppe ist so schnell wie die Langsamste.

Die gelben Wegweiser rechnen genauer, nach einer Formel des Bundes (auf flachem Weg 4,2 km pro Stunde, dazu je nach Steigung und Gefälle). Mit derselben Art Formel rechnet MoveEye die Wanderzeit der Touren auf der Karte. Vergleiche deine Zeit nach ein paar Wegweisern mit der angeschriebenen – dann weisst du, ob du schneller oder langsamer bist.

Umkehrzeit: Lege vor dem Start fest, wann du spätestens umkehrst, damit du vor dem Eindunkeln zurück bist."""),
 ]),
 ("lager", "⛺", "Lagerplatz und Tiere", [
  ("Den Zeltplatz wählen", """- Leicht erhöht, nicht in einer Mulde (Kaltluft und Wasser sammeln sich dort).
- Nicht unter toten Ästen oder einzelnen hohen Bäumen.
- Weg von Bachbetten – nach einem Gewitter kann ein Bach in Minuten anschwellen.
- Eingang weg vom Wind, Zelt mit der schmalen Seite zum Wind.
- Wildcampen ist in der Schweiz von Kanton zu Kanton verschieden geregelt, in Naturschutzgebieten und Wildruhezonen verboten. Über der Waldgrenze für eine Nacht oft geduldet – vorher erkundigen."""),
  ("Hochwasser und Steinschlag beim Zeltplatz", """Der schönste Platz am Bach ist oft der gefährlichste. Ein Gewitter weiter oben im Tal kann einen Bach in Minuten anschwellen lassen – auch wenn es beim Zelt gar nicht regnet.

- Nie im Bachbett, auf Kiesbänken oder knapp über dem Wasser zelten. Lieber deutlich höher als der Bach, mit einem Fluchtweg nach oben.
- Angeschwemmtes Holz, Gras in den Büschen und kahle Kiesflächen zeigen, wie hoch das Wasser schon stand.
- Schwemmkegel meiden: das fächerförmige Geröll unten an einem steilen Seitenbach. Dort kommen bei Starkregen Murgänge herunter – Schlamm und Steine, fast ohne Vorwarnung.
- Warnzeichen: Das Wasser wird plötzlich trüb oder braun, steigt, trägt Holz mit; Rauschen oder Grollen bachaufwärts. Dann sofort weg vom Bach, seitlich den Hang hinauf – nicht dem Bach entlang flüchten.
- Nicht unter Felswänden, in Rinnen oder am Fuss von Schutthalden zelten: Steine fallen vor allem bei Regen, Tauwetter und Frost. Frische, helle Steine ohne Flechten und Einschläge im Boden zeigen, dass hier Steine herunterkommen.
- Nicht unter toten Bäumen oder dürren Ästen – Wind und Nässe brechen sie.
- Vor der Nacht den Wetterbericht und die Gewitter- und Unwetterwarnungen ansehen."""),
  ("Notunterkunft: Blache oder Tarp spannen", """Eine Blache (Tarp) mit Ösen und ein paar Schnüre geben schnell Schutz vor Regen, Wind und Sonne – als Notunterkunft oder als Vordach.

- A-Form (Dach): Eine Schnur straff zwischen zwei Bäume spannen, etwa auf Hüfthöhe. Die Blache in der Mitte darüberlegen, beide Seiten schräg nach unten ziehen und mit Heringen oder Steinen festmachen. Schützt gut vor Regen; den Wind lässt man am besten auf ein schmales Ende treffen.
- Lean-to (Pultdach): Eine Kante hoch an der Schnur oder an zwei Stöcken, die andere Kante tief am Boden. Die tiefe Seite zeigt gegen den Wind (Windseite), die offene Seite weg davon – dort sitzt man geschützt.
- Die Ecken mit Spannknoten abspannen (siehe Kapitel «Knoten»), damit man nachspannen kann – nasses Gewebe dehnt sich.
- Schräg genug spannen, damit der Regen abläuft und sich keine Wassersäcke bilden.
- Unten isolieren: Isomatte, Rucksack, trockene Äste oder Laub. Der Boden kühlt mehr aus als die Luft.
- Nicht in einer Mulde und nicht unter dürren Ästen (siehe «Den Zeltplatz wählen»).

Übe das Aufstellen einmal zu Hause – bei Wind und Regen geht alles langsamer."""),
  ("Toilette und Abfall draussen", """Wer draussen übernachtet, nimmt alles wieder mit – auch das, was man nicht gern trägt.

- Das Geschäft mindestens 60–70 m (etwa 70 grosse Schritte) weg von Bächen, Seen, Quellen, Wegen und vom Lagerplatz verrichten.
- Mit einer kleinen Schaufel ein Loch graben, 15–20 cm tief. Danach mit der ausgehobenen Erde zudecken.
- Toilettenpapier nicht liegen lassen und nicht verbrennen (Brandgefahr): in einem dichten Säckchen mitnehmen. Feuchttücher, Binden und Tampons immer mitnehmen.
- Wo man nicht graben kann (Fels, Schnee, gefrorener Boden): alles in einem Beutel mitnehmen.
- Abwaschen und Zähne putzen ebenfalls weit weg vom Wasser, mit wenig Seife; das Abwaschwasser verteilen, nicht in den Bach schütten.
- Abfall: alles wieder mitnehmen, auch Essensreste, Orangenschalen und Zigarettenstummel – sie verrotten langsam und locken Tiere an.
- Gibt es eine Toilette (Campingplatz, Hütte, Parkplatz): sie benützen."""),
  ("Essen und Tiere", """Füchse, Marder, Dachse, Krähen und Wildschweine finden jedes Essen.

- Essen und Abfall nie im Zelt lassen, sondern im Auto oder dicht verschlossen und hoch aufgehängt.
- Abfall jeden Abend wegräumen.
- Tiere nie füttern – sie verlieren die Scheu und werden zum Problem.
- Marder beissen gern Kabel im Motorraum an: ein Duftstoff oder ein Marderschutz hilft, MoveEye meldet sie in der Nacht."""),
  ("Wolf, Bär, Luchs", """Der Wolf ist in vielen Regionen der Schweiz zurück, vereinzelt streifen Bären aus Italien durch Graubünden, der Luchs lebt im Jura und in den Alpen. Für Menschen sind sie sehr selten gefährlich.

- Begegnung mit einem Wolf: stehen bleiben, auf sich aufmerksam machen (laut sprechen, gross machen), langsam zurückziehen. Nicht rennen, nicht füttern. Hunde an die Leine.
- Begegnung mit einem Bär: ruhig sprechen, langsam zurückweichen, Abstand geben, nie zwischen Bärin und Junge geraten. Nicht wegrennen, nicht auf Bäume klettern.
- Sichtungen melden: Wildhut des Kantons."""),
  ("Herdenschutzhunde und Kühe", """Auf Alpen schützen Herdenschutzhunde die Schafe. Ruhig bleiben, Abstand halten, die Herde umgehen, nicht auf den Hund zugehen, Velo schieben.

Mutterkühe verteidigen ihre Kälber. Nicht zwischen Kuh und Kalb, Hund an die kurze Leine – greift die Kuh an, Hund loslassen. Langsam und ruhig, mit Abstand vorbeigehen."""),
 ]),
 ("winter", "❄️", "Winter", [
  ("Im Schnee übernachten", """Eine Winternacht im Zelt ist wunderschön – wenn Schlafsack und Unterlage zur Kälte passen.

- Schlafsack: Auf dem Etikett stehen Temperaturen nach Norm (EN 13537 bzw. ISO 23537). Massgebend ist der Komfortwert («Comfort»): bis zu dieser Temperatur schläft man warm genug. Der Grenzwert («Limit») heisst: zusammengerollt und frierend. Der Extremwert ist nur noch zum Überleben. Wähle einen Komfortwert einige Grad unter der erwarteten Nachttemperatur.
- Isomatte: Der R-Wert sagt, wie gut sie gegen den Boden isoliert – je höher, desto wärmer. Auf Schnee braucht es einen hohen R-Wert (etwa 4 bis 5 oder mehr). Zwei Matten übereinander: die R-Werte zählen zusammen.
- Kondens: Atem und Körper geben in der Nacht viel Feuchtigkeit ab. Lüftungen offen lassen, nicht in den Schlafsack hinein atmen, den Reif innen am Zelt am Morgen abschütteln, bevor er schmilzt. Den Schlafsack tagsüber trocknen.
- Warme Flasche: Eine gut verschlossene Flasche mit heissem Wasser, in eine Socke gesteckt, wärmt den Schlafsack – und am Morgen ist das Wasser nicht gefroren.
- Schuhe in einem Sack ins Zelt nehmen, die Gaskartusche über Nacht warm halten – Gas brennt in der Kälte schlecht.
- Abends warm essen und trinken, vor dem Hinlegen kurz bewegen, für die Nacht trockene Kleider und eine Mütze.
- Den Platz festtreten, eine Schneemauer als Windschutz bauen, Heringe durch Schneeanker oder eingegrabene Säckli ersetzen. Nie in einem Lawinenhang oder darunter (siehe «Lawinen»)."""),
  ("Lawinen", """Abseits von Pisten und markierten Wegen sind Lawinen im Winter die grösste Gefahr.

- Vor jedem Ausflug das Lawinenbulletin des SLF lesen – auf slf.ch oder in der App «White Risk» (SLF und Suva). Es erscheint täglich am Abend, im Winter mit einer Aktualisierung am Morgen.
- Fünf Gefahrenstufen: 1 gering, 2 mässig, 3 erheblich, 4 gross, 5 sehr gross. Schon Stufe 3 «erheblich» ist kritisch: Sie gilt an etwa der Hälfte der Wintertage, und bei ihr sterben rund drei von zehn Lawinenopfern.
- Ohne Lawinenausbildung: auf offenen Pisten, markierten Winterwanderwegen und Schneeschuhrouten bleiben und Sperrungen beachten. Auch dort nicht unter steilen Hängen rasten oder zelten.
- Besonders gefährlich sind steile Hänge ab etwa 30° – auch die Hänge über dir zählen.
- Alarmzeichen: frische Lawinen, «Wumm»-Geräusche, Risse in der Schneedecke, viel Neuschnee oder starker Wind in den letzten Tagen, rasche, starke Erwärmung.
- Wer abseits geht: alle mit LVS (Lawinenverschütteten-Suchgerät), Schaufel und Sonde – und mit Übung. Ohne Übung nützt die Ausrüstung wenig. Kurse bieten der SAC und Bergschulen an.

Lawinenunfall: sofort Rega 1414 (im Wallis 144) oder 112 alarmieren, dann sofort selbst suchen – die ersten Minuten zählen."""),
  ("Kälte-Biwak und Schneeloch (nur im Notfall)", """Kannst du wegen Wetter, Dunkelheit oder einer Verletzung nicht weiter, ist ein geschützter Platz wichtiger als jeder Schritt in die falsche Richtung.

- Zuerst alarmieren (144 / Rega 1414 / 112), solange der Akku noch reicht. Danach Akku sparen, das Handy warm am Körper tragen.
- Aus dem Wind: hinter einen Felsblock, in den Wald, in eine Senke im Windschatten – aber nie in einen Lawinenhang oder darunter.
- Von unten isolieren ist das Wichtigste: auf Rucksack, Isomatte oder Ästen sitzen, nie direkt auf dem Schnee.
- Alles anziehen, was du hast, Mütze und Kapuze auf, Rettungsdecke um den Körper, eng zusammenrücken.
- Ein Schneeloch in tiefem Schnee schützt vor Wind. Das Loch klein halten, den Eingang tiefer als den Sitzplatz, mit einem Stock ein Luftloch ins Dach stechen und offen halten. Graben macht nass und müde – eine richtige Schneehöhle braucht Übung, eine Schaufel und viel Zeit.
- Kein Alkohol – er wärmt nur scheinbar.

Üben kann man das in einem Kurs (SAC, Bergschulen) – im Notfall bleibt keine Zeit zum Lernen."""),
 ]),
 ("knoten", "🪢", "Knoten und Werkzeug", [
  ("Spannknoten für Zeltleinen", """Mit dem Spannknoten lässt sich eine Zeltleine nachspannen: Er lässt sich von Hand verschieben und klemmt, sobald Zug auf die Leine kommt.

Die Leine um den Hering legen. Mit dem losen Ende zwei Windungen um die gespannte Leine machen, innen in der Schlinge. Dann aussen daneben – auf der Zeltseite – einen halben Schlag in derselben Drehrichtung: noch einmal um die Leine und das Ende zwischen gespannter Leine und eigenem Seil hindurch. Festziehen.

Auf glatter oder steifer Leine kann dieser Knoten rutschen – dann eine Windung mehr machen und nach dem Spannen prüfen.

Es gibt mehrere ähnliche Varianten; gezeichnet ist die verbreitete Pfadi-Variante (auf Englisch «taut-line hitch», im Ashley-Knotenbuch Nr. 1855)."""),
  ("Palstek", """Eine feste Schlinge, die sich nicht zuzieht und sich leicht wieder öffnen lässt.

Merksatz: «Die Schlange kommt aus dem Teich, geht um den Baum herum und wieder zurück in den Teich.» Teich = kleine Schlaufe in der Leine, Schlange = loses Ende, Baum = die feste Leine.

Wichtig: Der Teich muss so liegen, dass das Stück, das zur grossen Schlinge weiterläuft, oben auf der festen Leine liegt – sonst gibt es keinen Knoten.

Der Palstek kann sich lockern, wenn kein Zug darauf ist. Zum Sichern von Menschen reicht er allein nicht."""),
  ("Mastwurf", """Zum Festmachen an einem runden Pfosten oder Ast. Mit dem Seilende: einmal um den Pfosten, schräg über die erste Windung kreuzen, noch einmal herum und das Ende unter der Schräge durchstecken.

Schnell gemacht, aber nicht besonders sicher: Bei wechselndem Zug und an eckigen Pfosten kann er rutschen oder aufgehen. Für Wichtiges mit zwei halben Schlägen um die feste Leine sichern."""),
  ("Was ins Taschenmesser gehört", """Klinge, Säge, Schere, Dosenöffner, Ahle, Pinzette. Ein Taschenmesser mit Säge ersetzt draussen viel Werkzeug. Messer immer vom Körper weg führen und nach Gebrauch schliessen."""),
 ]),
 ("nacht", "🌌", "Nachthimmel", [
  ("Das Sommerdreieck", """Im Sommer steht abends hoch im Süden ein grosses Dreieck aus drei hellen Sternen: Wega (Leier), Deneb (Schwan) und Atair (Adler). Bei dunklem Himmel zieht die Milchstrasse genau durch dieses Dreieck."""),
  ("Kassiopeia und der Grosse Wagen", """Die Kassiopeia sieht aus wie ein grosses W und liegt auf der anderen Seite des Polarsterns als der Grosse Wagen. Wenn der eine tief steht, steht der andere hoch – zusammen findet man den Polarstern immer."""),
  ("Sternschnuppen", """Mitte August (Perseiden) und Mitte Dezember (Geminiden) gibt es die meisten Sternschnuppen – in einer dunklen Nacht bis zu einer pro Minute. Am besten nach Mitternacht, liegend, ohne Lampe. Die Augen brauchen etwa 20 Minuten, bis sie sich an die Dunkelheit gewöhnt haben – rotes Licht stört sie am wenigsten."""),
  ("Die Internationale Raumstation sehen", """Die ISS sieht aus wie ein sehr heller Stern, der ohne Blinken in wenigen Minuten über den Himmel zieht. Sie ist nur in der Dämmerung zu sehen, wenn sie noch von der Sonne beschienen wird. Die Zeiten zeigen Apps und Websites der Raumfahrtagenturen."""),
  ("Mond: zunehmend oder abnehmend?", """Von Neumond zu Neumond dauert es etwa 29,5 Tage.

- Zunehmend: Die rechte Seite leuchtet. Er steht am Abend am Himmel; die schmale Sichel geht schon früh am Abend unter.
- Vollmond: Er geht bei Sonnenuntergang auf und leuchtet die ganze Nacht – hell genug zum Gehen ohne Lampe, aber schlecht für Sterne.
- Abnehmend: Die linke Seite leuchtet. Er geht erst nach Mitternacht auf und steht am Morgen noch am Himmel.
- Neumond: unsichtbar – die dunkelsten Nächte, am besten für die Milchstrasse.

Merkregel: Der Mond «lügt». Sieht er aus wie ein C, nimmt er nicht zu (lateinisch «crescere»), sondern ab. Lässt sich mit einem Strich ein D daraus machen, nimmt er zu.

Wie der Mond heute Nacht steht, zeigt «Heute Nacht» oben im Kapitel."""),
  ("Planeten am Nachthimmel", """Planeten sehen aus wie helle Sterne, funkeln aber kaum – ihr Licht ist ruhig. Sie wandern langsam durch die Sternbilder des Tierkreises, ungefähr auf derselben Bahn wie Sonne und Mond.

- Venus: nach dem Mond das hellste Licht am Nachthimmel. Sie steht nie weit von der Sonne: entweder nach Sonnenuntergang im Westen («Abendstern») oder vor Sonnenaufgang im Osten («Morgenstern») – nie mitten in der Nacht.
- Jupiter: sehr hell, weiss-gelblich, oft die ganze Nacht zu sehen. Mit einem ruhig aufgestützten Feldstecher sieht man daneben bis zu vier kleine Punkte: seine grossen Monde.
- Saturn: ruhig und gelblich, weniger hell als Jupiter. Für die Ringe braucht es ein kleines Teleskop.
- Mars: deutlich rötlich. Alle gut zwei Jahre steht er der Erde nah und ist dann sehr hell, dazwischen ist er unauffällig.
- Merkur: steht so nahe bei der Sonne, dass man ihn nur selten tief in der Dämmerung sieht.

Welche Planeten wann wo stehen, ändert sich von Monat zu Monat – eine Sternkarten-App oder ein Sternkalender zeigt es."""),
 ]),
 ("abend", "📖", "Abendlektüre", [
  ("Der Drache vom Pilatus", """Man erzählt, in den Höhlen des Pilatus hätten früher Drachen gewohnt. Ein Fassbinder aus Luzern, der im Herbst Holz suchte, stürzte in eine Schlucht und landete mitten zwischen zwei Drachen. Sie taten ihm nichts – den ganzen Winter lebte er bei ihnen und leckte, wie sie, das salzige Wasser von den Felsen.

Im Frühling breiteten die Drachen ihre Flügel aus und flogen davon. Der Fassbinder hielt sich am Schwanz des letzten fest und wurde aus der Schlucht getragen. Zuhause erzählte er alles, starb aber bald darauf. Aus seinem Mantel, so heisst es, liess man ein Messgewand für die Kirche machen.

Später fand ein Bauer einen «Drachenstein», der vom Himmel gefallen sein soll – er liegt heute im Naturmuseum Luzern. (Nacherzählt nach einer alten Innerschweizer Sage.)"""),
  ("Die Teufelsbrücke", """In der Schöllenen bei Andermatt wollten die Urner eine Brücke über die wilde Reuss bauen – aber jede stürzte ein. Da erschien der Teufel und versprach eine Brücke, die hält. Sein Preis: die Seele des ersten, der darüber geht.

Die Urner willigten ein. Als die Brücke fertig war, schickten sie einen Ziegenbock als ersten hinüber. Der Teufel tobte, packte einen haushohen Stein und wollte die Brücke zerschmettern. Doch eine alte Frau ritzte ein Kreuz in den Stein, und der Teufel konnte ihn nicht mehr halten – er fiel ins Tal.

Der «Teufelsstein» liegt noch heute bei Göschenen. (Nacherzählt nach der Urner Sage.)"""),
  ("Das Vrenelisgärtli", """Hoch oben am Glärnisch im Kanton Glarus liegt ein kleines Schneefeld, das auch im Sommer nicht schmilzt. Die Glarnerinnen und Glarner nennen es das «Vrenelisgärtli».

Man erzählt, ein Mädchen namens Vreneli habe sich in den Kopf gesetzt, ganz oben auf dem Berg einen Garten anzulegen – höher als alle anderen Gärten im Land. Niemand konnte es ihm ausreden. Es packte Samen und eine Hacke ein, nahm ein grosses Kabisblatt als Schirm und stieg hinauf.

Oben begann es zu schneien, immer dichter, Tag und Nacht. Vreneli kam nicht mehr ins Tal zurück. Der Schnee deckte seinen Garten zu, und dort oben liegt er bis heute. Wer an einem klaren Tag hinaufschaut, sieht das weisse Gärtli leuchten. (Nacherzählt nach der Glarner Sage.)"""),
  ("Die Härdmandli", """In den Tälern des Berner Oberlands, so erzählt man, wohnten früher kleine Leute in den Felsen: die Härdmandli. Sie waren kaum grösser als ein Kind, hatten lange Bärte und trugen Mäntel bis zum Boden.

In der Nacht kamen sie heimlich zu den Bauern. Sie halfen beim Heuen, molken die Kühe, holten verirrte Ziegen zurück und machten bis zum Morgen alles sauber. Als Dank stellten die Leute ihnen abends ein Schüsselchen Milch vor die Tür.

Nur eines mochten sie nicht: dass man sie beobachtete. Ein neugieriger Hirtenbub wollte wissen, warum ihre Mäntel so lang waren. Er streute am Abend Asche auf den Weg. Am Morgen sah er darin kleine Abdrücke wie von Gänsefüssen – und lachte laut. Die Härdmandli hörten es.

Von da an kamen sie nie mehr. Wer heute an einem stillen Abend an einer Felswand vorbeigeht, hört vielleicht noch ein leises Rascheln. (Nacherzählt nach Sagen aus dem Berner Oberland.)"""),
  ("Die Blüemlisalp", """Wo heute über dem Kandertal die Gletscher der Blüemlisalp glänzen, soll früher eine Alp mit dem saftigsten Gras im ganzen Land gewesen sein. Der Senn dort wurde reich – und übermütig.

Er pflasterte den Weg zu seiner Hütte mit grossen Käselaiben, damit seine Liebste keine schmutzigen Füsse bekam. Seiner alten Mutter aber, die arm im Tal lebte und ihn um etwas Milch bat, gab er nur saure Milch mit Sand darin.

Da zog ein Unwetter auf, wie man es noch nie gesehen hatte. Es schneite und schneite, Eis deckte die schöne Alp zu – und es schmolz nie mehr. Aus den Blumenwiesen wurden die Gletscher.

So erklärten sich die Leute früher, warum dort oben, wo der Name von Blumen erzählt, heute ewiges Eis liegt. (Nacherzählt nach der Berner Oberländer Sage.)"""),
  ("Warum Füchse in der Nacht bellen", """Wer am Waldrand zeltet, hört manchmal ein heiseres, fast schreiendes Bellen in der Nacht. Das sind Füchse. Im Winter, in der Paarungszeit, rufen sie sich über weite Strecken zu. Im Sommer hört man die Jungen, die vor dem Bau spielen und sich mit kurzen Lauten verständigen.

Füchse sind neugierig und kommen nahe an Zelte, wenn es nach Essen riecht – MoveEye sieht sie dann als kleine, warme Gestalt im Wärmebild. Gefährlich sind sie nicht; sie stehlen höchstens Schuhe oder die Wurst vom Tisch."""),
  ("Glühwürmchen", """In warmen Juninächten leuchten an Waldrändern und in Gärten kleine grüne Lichter: Glühwürmchen. Es sind Käfer; die Weibchen sitzen leuchtend im Gras, die Männchen fliegen suchend darüber. Das Licht entsteht ohne Wärme – fast ohne Energieverlust.

Künstliches Licht stört sie beim Finden ihrer Partner. Darum: Wenn ihr Glühwürmchen seht, löscht die Lampen und schaut einfach zu."""),
 ]),
]
ALMANAC.extend(ALMANAC_WEITER)


def alm_notfall_seite():
    """/almanach without the data zip (the page ALM_PAGE and all other chapters are in the zip): the chapter «Notfall» as
    a plain page without script, with the note that the rest comes back with the data file"""
    def esc(s):
        return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
    out = []
    for _key, icon, name, arts in ALMANAC:
        out.append("<h1>%s %s</h1>" % (icon, esc(name)))
        for title, text in arts:
            out.append("<h2>%s</h2>" % esc(title))
            for block in text.split("\n\n"):
                rows = block.split("\n")
                if all(r.startswith("- ") for r in rows):
                    out.append("<ul>" + "".join("<li>%s</li>" % esc(r[2:]) for r in rows) + "</ul>")
                else:
                    out.append("<p>" + "<br>".join(esc(r) for r in rows) + "</p>")
    return ('<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,'
            'initial-scale=1"><title>Almanach – Notfall</title><style>body{margin:0 auto;max-width:640px;padding:16px;'
            'background:#0e1621;color:#e8eef6;font:17px/1.5 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}h1{font-size:24px}'
            'h2{font-size:19px;color:#e9a23b;margin:22px 0 4px}.n{color:#8ea0b6;font-size:14px;border:1px solid #24324a;'
            'border-radius:10px;padding:10px 12px}a{color:#58a6ff}.z{display:inline-flex;align-items:center;min-height:44px;min-width:44px;'
            'font-weight:600;text-decoration:none;color:#e9a23b}@media print{.z{display:none}}</style></head><body>'
            '<a class="z" href="/more">‹ Mehr</a>' + "".join(out[:1])       # 3.84.1: the way back here too (a plain link, no script)
            + '<p class="n">Zusatzdaten fehlen – hier nur das Kapitel «Notfall». Die anderen Kapitel und Bilder kommen mit der '
            'Zusatzdatei zurück (Update / Reparatur: <a href="/hilfe/fehler/DATA_MISSING">Jetzt nachladen</a>).</p>'
            + "".join(out[1:]) + "</body></html>")


ALM_PAGE = r"""<!doctype html><html lang="de"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Almanach</title><style>
:root{--fs:17px}
/* Classic: the own colours of the almanac; Apple: the values of 639zzzzzzzzzzzzzv (ui_look, alm_seite); red light: the same in both */
body{--bg:#0e1621;--panel:#16212f;--line:#24324a;--txt:#e8eef6;--mut:#8ea0b6;--acc:#e9a23b;--btn2:#24324a;--red:#c62f2a;--grn:#3fb950;--yel:#e9a23b;--field:#16212f}
body.light{--bg:#f6f3ec;--panel:#ffffff;--line:#d9d2c3;--txt:#1d232b;--mut:#5d6773;--acc:#b86e0c;--btn2:#ece6d9;--yel:#8a5200;--field:#fff}
body.night{--bg:#0a0000;--panel:#160404;--line:#3a1010;--txt:#ff6a5a;--mut:#b4453a;--acc:#ff6a5a;--btn2:#2a0808;--red:#ff6a5a;--yel:#ff6a5a;--field:#160404}
*{box-sizing:border-box}body{margin:0;background:var(--bg);color:var(--txt);font:16px/1.4 system-ui,sans-serif;overflow-wrap:anywhere}
header{position:sticky;top:0;background:var(--bg);border-bottom:1px solid var(--line);padding:8px 12px;padding-top:max(8px,env(safe-area-inset-top));display:flex;gap:4px;align-items:center;flex-wrap:wrap;z-index:2}
header h1{font:600 17px system-ui,sans-serif;margin:0;flex:1 1 0;min-width:0;overflow:hidden;text-overflow:ellipsis;white-space:nowrap}
header .br{flex:0 0 100%;height:0}header>.ui{flex:1 1 140px;min-width:0}header .u-se{margin:0!important}
header button,.row button,#alm-rd button{font:15px system-ui,sans-serif;border-radius:10px;border:1px solid var(--line);background:var(--panel);color:var(--txt);padding:8px 11px}
header>button{min-width:44px;min-height:44px;padding:4px!important;border:0!important;background:none!important;color:var(--acc)!important;font-size:18px!important}
header>button.on{background:var(--acc)!important;color:var(--bg)!important}
main.ui#m{max-width:720px;font-size:16px;line-height:1.4;padding-bottom:max(20px,env(safe-area-inset-bottom))}
/* the emergency chapter: always first, red, at least 60 px */
main#m .alm-nf{background:var(--red);color:#fff;border-radius:14px;min-height:60px;margin-top:4px;font-size:19px;font-weight:600}
main#m .alm-nf i{font-style:normal;font-size:26px}main#m .alm-nf small{color:inherit;opacity:.9}main#m .alm-nf.u-go::after{color:inherit}
body.night main#m .alm-nf{color:var(--bg)}
#m .u-tile i{font-style:normal;font-size:24px;line-height:1.1}
article{font-size:var(--fs);line-height:1.6}html:not(.mw-apple) article{font-family:Georgia,"Times New Roman",serif}
article h2{font:600 24px/1.25 system-ui,sans-serif;margin:10px 0 10px}html.mw-apple article h2{font-family:inherit}
article p{margin:0 0 12px}article ul{margin:0 0 12px;padding-left:22px}article li{margin:4px 0}
.nav{display:flex;gap:8px;margin-top:18px}#m .nav .u-btn{margin:0;flex:1 1 0;min-width:0;padding:8px 6px;font-size:15px}.mut{color:var(--mut);font:14px/1.4 system-ui,sans-serif}
.box{border:1px solid var(--line);background:var(--panel);border-radius:12px;padding:12px 14px;margin:12px 0;font-family:system-ui,sans-serif}html.mw-apple .box:not(.warn){border:0}
.box b.h{display:block;font-size:16px;margin-bottom:4px}.box .big{font:700 25px/1.25 ui-monospace,Menlo,Consolas,monospace;letter-spacing:.01em}
.box .mid{font:600 19px/1.3 ui-monospace,Menlo,Consolas,monospace}.box.warn{border:2px solid var(--acc)}.box.warn b.h{color:var(--acc)}
.row{display:flex;gap:8px;flex-wrap:wrap;margin-top:8px;align-items:center}.row a{color:var(--acc);font-size:15px}
#b-sos{font-weight:700;font-size:17px;padding:12px 16px;border:2px solid var(--acc)}
.kv{display:grid;grid-template-columns:auto 1fr;gap:2px 12px;font-size:15px}.kv span:nth-child(odd){color:var(--mut)}
.figs{display:grid;grid-template-columns:1fr;gap:10px;margin:12px 0}@media(min-width:680px){.figs{grid-template-columns:1fr 1fr}}
figure{margin:0;border:1px solid var(--line);background:var(--panel);border-radius:12px;padding:8px;cursor:zoom-in;min-width:0}
figure svg{display:block;width:100%;height:auto}figcaption{font:15px/1.4 system-ui,sans-serif;margin-top:6px}
figcaption{color:var(--txt)}figcaption b{color:var(--acc)}
#b-x{min-height:44px;min-width:44px}#x-tip{position:fixed;left:12px;right:12px;bottom:calc(12px + env(safe-area-inset-bottom,0px));z-index:11;background:var(--panel);color:var(--txt);border:1px solid var(--acc);border-radius:12px;padding:10px 12px;font:600 15px system-ui,sans-serif}#x-tip[hidden]{display:none}
header>#b-back{font-size:17px!important;white-space:nowrap;padding:4px 8px 4px 0!important}header>button[hidden]{display:none}
/* 4.85.1 (Besitzer 13.12.2026 «Ja»): in der Hülle von «Mehr» (Rahmen, html.mw-fenster, 639zzzzx) bleibt die Leiste (Suche, ☰, A+, ◐, 🔊);
   nur das eigene ✕, der Titel und «‹ Mehr» fallen weg - die Hülle hat ihr × und den Titel (in einem Kapitel bleibt «‹ Zurück») */
html.mw-fenster header>:is(#b-x,h1,.br,#b-back.mehr){display:none!important}html.mw-fenster #b-back{flex:1 0 100%;text-align:left}
figure.zoom::before{content:"✕ " attr(data-zu);position:fixed;top:max(10px,env(safe-area-inset-top));right:12px;z-index:10;font:600 15px system-ui,sans-serif;min-height:44px;display:flex;align-items:center;padding:0 14px;border-radius:10px;border:1px solid var(--line);background:var(--bg);color:var(--txt)}
figure.zoom{position:fixed;inset:0;z-index:9;border-radius:0;overflow:auto;cursor:zoom-out;display:flex;flex-direction:column;justify-content:center;background:var(--panel)}
svg .s,svg .a,svg .t{fill:none;stroke-linecap:round;stroke-linejoin:round}svg .s{stroke:var(--txt);stroke-width:2.2}svg .a{stroke:var(--acc);stroke-width:2.2}
svg .t{stroke:var(--mut);stroke-width:1.3}svg .f{fill:var(--txt)}svg .af{fill:var(--acc)}svg .m{fill:var(--line)}svg .p{fill:var(--panel);stroke:var(--txt);stroke-width:2;stroke-linejoin:round}
svg text{font:10px system-ui,sans-serif;fill:var(--txt)}svg .tx{font-size:10px}svg .tm{fill:var(--mut);font-size:9px}svg .tb{font-weight:700;font-size:11.5px}svg .c text,svg text.c{text-anchor:middle}
svg .ko,svg .k0,svg .k1,svg .kh{fill:none;stroke-linecap:butt;stroke-linejoin:round}svg .ko{stroke:var(--txt)}svg .k0{stroke:var(--panel)}svg .k1{stroke:var(--acc)}
body.night svg .k0{stroke:#000}svg .kh{stroke:var(--mut);stroke-width:2;stroke-dasharray:4 4}svg .ke{stroke:var(--txt);stroke-width:1.6}svg .k0e{fill:var(--panel)}svg .k1e{fill:var(--acc)}
svg .ka{fill:var(--acc);stroke:var(--txt);stroke-width:1.4;stroke-linejoin:round}svg .kp,svg .kr{fill:var(--line);stroke:var(--mut);stroke-width:1.5}svg .kq{fill:none;stroke:var(--mut);stroke-width:2}
svg .kb{fill:var(--txt)}svg .kt{fill:var(--txt);font-size:10px}svg .kl{stroke:var(--mut);stroke-width:1;fill:none}
@media print{header,.nav,#b-sos,#b-sosx,#b-copy,#mw-exit,#x-tip{display:none!important}body{background:#fff!important;color:#000!important;--bg:#fff!important;--panel:#fff!important;--line:#ddd!important;--txt:#000!important;--mut:#444!important;--acc:#777!important}figure{break-inside:avoid;cursor:auto}.figs{grid-template-columns:1fr 1fr}main{max-width:none}svg .k1{stroke:#888}}
</style></head><body>
<header data-fx-keep><button id="b-back" hidden>‹ Zurück</button><h1>📖 Almanach</h1><button id="b-x" title="Almanach schliessen" aria-label="Almanach schliessen">✕</button><i class="br"></i>
<span class="ui"><span class="u-se"><input id="q" type="search" placeholder="Suchen …"></span></span>
<button id="b-home" title="Inhalt">☰</button><button id="b-big" title="Grosse Schrift">A+</button><button id="b-theme" title="Hell / Dunkel / Rotlicht (wie überall in MoveEye)">◐</button><button id="b-read" title="Vorlesen">🔊</button></header>
<div id="x-tip" hidden></div>
<main id="m" class="ui"></main>
<script>
const A = __DATA__;
// 5.2.0: the language of MoveEye (CFG «lang», or «mw-lang» of this device, or ?lang=); TX = German text -> this language, empty for German
const TX = __TX__, LG = document.documentElement.lang || "de", T = s => (s && TX[s]) || s;
(function () { let l = ""; try { l = localStorage.getItem("mw-lang") || ""; } catch (e) {}
  if (l && l !== LG && !/[?&]lang=/.test(location.search) && ["de", "fr", "it", "rm", "en"].includes(l)) location.replace("?lang=" + l + location.hash); })();
const $ = id => document.getElementById(id), m = $("m");
const esc = s => String(s).replace(/[&<>"]/g, c => "&#" + c.charCodeAt(0) + ";");
const all = []; A.forEach((c, ci) => c[3].forEach((a, ai) => all.push({ci, ai, ch: c, t: a[0], x: a[1], k: a[2] || a[0]})));
const S = {big: false}; try { Object.assign(S, JSON.parse(localStorage.getItem("mw-alm") || "{}")); } catch (e) {}
let PLUS = {bilder: [], quellen: {}, karte: false}, view = 0, timer = 0;
const jget = u => fetch(u).then(r => r.json()).catch(() => null);
function save() { try { localStorage.setItem("mw-alm", JSON.stringify({big: S.big})); } catch (e) {} }
// aufr: no own red-light switch any more - the almanac follows Hell / Dunkel / Rotlicht of MoveEye (toggleTheme, 510 / 530:
// localStorage «mw-theme» = light | dark, «mw-night» = 1 for the red light); the button here is the same switch
function step() { let th = "dark", n = "0"; try { th = localStorage.getItem("mw-theme") || "dark"; n = localStorage.getItem("mw-night") || "0"; } catch (e) {}
  return n === "1" ? "red" : th === "light" ? "light" : "dark"; }
function apply() { document.documentElement.style.setProperty("--fs", S.big ? "21px" : "17px"); const s = step();
  document.documentElement.classList.toggle("sxnight", s === "red"); document.body.classList.toggle("night", s === "red"); document.body.classList.toggle("light", s === "light");
  $("b-big").classList.toggle("on", S.big); $("b-theme").textContent = {light: "☾", dark: "◉", red: "☀"}[s]; }
function body(x) { return x.split("\n\n").map(b => b.split("\n").every(l => l.startsWith("- ")) ? "<ul>" + b.split("\n").map(l => "<li>" + esc(l.slice(2)) + "</li>").join("") + "</ul>" : "<p>" + esc(b).replace(/\n/g, "<br>") + "</p>").join(""); }
function tipIdx() { const d = new Date(); return (d.getFullYear() * 400 + d.getMonth() * 31 + d.getDate()) % all.length; }
function go(h) { view++; clearTimeout(timer); window.speechSynthesis && speechSynthesis.cancel(); window.almStop && almStop(); m.innerHTML = h; scrollTo(0, 0); return view; }
function foot() { return '<p class="mut" style="margin-top:22px">' + esc(T("Von MoveEye, offline auf dem Gerät. Ersetzt keinen Erste-Hilfe-Kurs – im Notfall 112 / 144. Weiterlesen (englisch, gemeinfrei): «US Army Survival Manual FM 21-76».")) +
  (LG !== "de" ? ' ' + esc(T("Übersetzt, nicht von Fachleuten geprüft – im Zweifel gilt die deutsche Fassung.")) + ' <a href="?lang=de" style="color:var(--acc)">Deutsch</a>' : "") + '</p>'; }
// the hint above the contents in Romansh (Besitzer 18.12.2026): in Romansh and German, with the way to the German text
function rmHint() { return LG === "rm" ? '<div class="box warn" id="rm-hint"><b class="h">⚠ Translaziun senza controlla – en cas d’urgenza vala la versiun tudestga.</b>Übersetzung ohne Prüfung – im Notfall gilt die deutsche Fassung. 🔊 legia la versiun tudestga. <div class="row"><a href="?lang=de" id="rm-de">Deutsche Fassung / Versiun tudestga ›</a></div></div>' : ""; }
// the emergency chapter: red, always the first thing of the contents and of the search (guests too)
function notfall() { const ci = A.findIndex(c => c[0] === "notfall"); return ci < 0 ? "" : '<button class="chp u-row u-go alm-nf" onclick="chap(' + ci + ')"><i>🆘</i><span class="u-t">' + esc(A[ci][2]) + "</span></button>"; }
const zeile = (i, z) => '<button class="it u-row u-go" onclick="show(' + i + ')"><span class="u-t">' + esc(all[i].t) + (z ? "<small>" + esc(z) + "</small>" : "") + "</span></button>";
const kopf = c => '<div class="ch u-h"><span class="u-ic">' + c[1] + "</span>" + esc(c[2]) + "</div>";
function home(q) {
  let h = notfall(); window.cur = undefined;
  sicht = q ? "s" : "h"; back();
  if (!q) { const t = all[tipIdx()]; hash("");
    h += rmHint() + '<div class="chs u-grid">' + A.map((c, ci) => c[0] === "notfall" ? "" : '<button class="chp u-tile" onclick="chap(' + ci + ')"><i>' + c[1] + "</i><span>" + esc(c[2]) + "<small>" + c[3].length + " " + esc(T("Artikel")) + "</small></span></button>").join("") + "</div>" +
      '<div class="u-bl tip"><button class="u-row u-go" onclick="show(' + all.indexOf(t) + ')"><span class="u-ic">' + t.ch[1] + '</span><span class="u-t">' + esc(t.t) + "<small>" + esc(T("Tipp des Abends")) + "</small></span></button></div>";
  } else {
    A.forEach((c, ci) => { const items = all.filter(a => a.ci === ci && (a.t + " " + a.x).toLowerCase().includes(q));
      if (!items.length) return; h += '<div class="u-sub">' + c[1] + " " + esc(c[2]) + '</div><div class="u-bl">' + items.map(a => zeile(all.indexOf(a))).join("") + "</div>"; });
    if (!h.includes('"it ')) h += '<p class="mut">' + esc(T("Nichts gefunden.")) + '</p>';
  }
  go(h + foot());
}
function chap(ci) {
  const c = A[ci]; hash("c" + ci); window.cur = undefined; sicht = "c"; back();
  let h = kopf(c) + '<div id="live"></div><div class="u-bl">';
  all.forEach((a, i) => { if (a.ci === ci) h += zeile(i, PLUS.bilder.includes(a.k) ? T("mit Bildern") : ""); }); h += "</div>";
  if (PLUS.quellen[c[0]]) h += '<p class="mut" style="margin-top:14px">' + esc(T(PLUS.quellen[c[0]])) + "</p>";
  h += '<div class="nav"><button class="u-btn u-2" onclick="home(\'\')">☰ ' + esc(T("Inhalt")) + '</button></div>';
  const v = go(h);
  if (c[0] === "notfall") live("ort", v); else if (c[0] === "wetter") live("wetter", v); else if (c[0] === "nacht") live("nacht", v);
}
function show(i) {
  const a = all[i]; hash("a" + i); sicht = "a"; back();
  const v = go('<div class="mut"><a href="#" onclick="chap(' + a.ci + ');return false" style="color:inherit">' + a.ch[1] + " " + esc(a.ch[2]) + "</a></div><article><h2>" + esc(a.t) + "</h2>" +
    (a.ch[0] === "essbar" ? '<div class="box warn" id="warn"><b class="h">⚠ ' + esc(T("Nie nur nach diesem Almanach oder einer App essen")) + '</b>' + esc(T("Im Zweifel nicht essen. Vergiftung: Tox Info Suisse")) + ' <b>145</b> · ' + esc(T("Notfall")) + ' <b>144</b>.</div>' : "") +
    body(a.x) + '<div id="figs"></div></article>' + (PLUS.quellen[a.k] ? '<p class="mut" id="src">' + esc(T(PLUS.quellen[a.k])) + "</p>" : "") +
    (a.ch[0] === "spuren" ? '<p class="mut"><a href="/recordings" style="color:var(--acc)">📼 ' + esc(T("Was hat meine Kamera gesehen? Zu den Aufnahmen")) + '</a></p>' : "") +
    (a.ch[0] === "essbar" ? '<p class="mut"><a href="/tausch" style="color:var(--acc)">🌿 ' + esc(T("Bestimmen (im Digitalen Rucksack) – ein Hinweis zum Nachschlagen, keine Freigabe zum Essen")) + '</a></p>' : "") +
    '<div class="nav"><button class="u-btn u-2" onclick="show(' + Math.max(0, i - 1) + ')">‹ ' + esc(T("Zurück")) + '</button><button class="u-btn u-2" onclick="chap(' + a.ci + ')">☰ ' + esc(T("Kapitel")) + '</button><button class="u-btn u-2" onclick="show(' + Math.min(all.length - 1, i + 1) + ')">' + esc(T("Weiter")) + ' ›</button></div>');
  window.cur = i;
  if (PLUS.bilder.includes(a.k)) jget("/almanach/bilder?t=" + encodeURIComponent(a.k) + "&lang=" + LG).then(j => { if (v !== view || !j || !j.f) return;
    $("figs").innerHTML = '<div class="figs">' + j.f.map(f => '<figure data-zu="' + esc(PLUS.t_zu || "Schliessen") + '" onclick="this.classList.toggle(\'zoom\')">' + f.svg +
      (f.cap ? "<figcaption>" + (f.n ? "<b>" + f.n + ".</b> " : "") + esc(f.cap) + "</figcaption>" : "") + "</figure>").join("") + "</div>"; fit(); });
}
// the labels of the pictures on any font (a phone, another computer): the pictures are drawn with room for a font 20 % wider than
// measured; whatever still reaches over the edge of its picture is moved back in, and a label wider than the picture is pressed
function fit() { document.querySelectorAll("#figs svg text").forEach(x => { try { const vb = x.ownerSVGElement.viewBox.baseVal; let b = x.getBBox(), d = 0;
    if (b.width > vb.width - 2) { x.setAttribute("textLength", vb.width - 2); x.setAttribute("lengthAdjust", "spacingAndGlyphs"); b = x.getBBox(); }
    if (b.x < 1) d = 1 - b.x; else if (b.x + b.width > vb.width - 1) d = vb.width - 1 - b.x - b.width;
    if (d) x.setAttribute("transform", "translate(" + d.toFixed(1) + ",0)"); } catch (e) {} }); }
function copy(t, b) { const done = () => { b.textContent = T("Kopiert") + " ✓"; setTimeout(() => { b.textContent = T("Kopieren"); }, 2000); };
  const old = () => { const x = document.createElement("textarea"); x.value = t; document.body.appendChild(x); x.select(); try { document.execCommand("copy"); done(); } catch (e) {} x.remove(); };
  if (navigator.clipboard && window.isSecureContext) navigator.clipboard.writeText(t).then(done, old); else old(); }
function mmss(s) { return Math.floor(s / 60) + ":" + String(s % 60).padStart(2, "0"); }
function ortBox(d) { const o = d.ort || {}, s = d.sos || {}; let h = '<div class="box" id="ort"><b class="h">📍 ' + esc(T("Mein Standort für den Notruf")) + '</b>';
  if (o.ok) { const txt = (o.lv95 ? "LV95 " + o.lv95 + " · " : "") + "WGS84 " + o.wgs;
    if (o.lv95) h += '<div class="big">' + esc(o.lv95) + '</div><div class="mut">' + esc(T("Schweizer Koordinaten (LV95: Ost / Nord)")) + '</div>';
    h += '<div class="' + (o.lv95 ? "mid" : "big") + '">' + esc(o.wgs) + '</div><div class="mut">' + esc(T("WGS84 (Breite, Länge)")) + ' · ' + esc(o.dms) + "</div>";
    h += '<div class="mut">' + (o.name ? esc(o.name) + " · " : "") + T("Standort von MoveEye") + ", " + T({module: "vom GPS-Modul", phone: "vom Handy übernommen", fixed: "aus den Einstellungen"}[o.src] || "gespeichert") +
      (o.acc ? " (± " + o.acc + " m)" : "") + '. ' + esc(T("Bist du woanders, gilt dein eigener Standort.")) + '</div><div class="row"><button id="b-copy">' + esc(T("Kopieren")) + '</button>' +
      (PLUS.karte ? '<a href="/karte">🗺 ' + esc(T("Offline-Karte")) + '</a>' : "") + "</div>";
    setTimeout(() => { const b = $("b-copy"); if (b) b.onclick = () => copy(txt, b); }, 0);
  } else if (o.fern) h += '<div class="mut" style="font-size:15px">' + esc(T("Der gespeicherte Standort wird nur im WLAN von MoveEye angezeigt (oder auf einem angemeldeten Gerät).")) + '</div>';
  else h += '<div class="mut" style="font-size:15px">' + esc(T("Kein Standort gespeichert – so setzt du ihn: MoveEye-Seite auf dem Handy über https öffnen und den Standort erlauben, oder in den Einstellungen Breitengrad und Längengrad eintragen.")) +
      (PLUS.karte ? ' <a href="/karte" style="color:var(--acc)">🗺 ' + esc(T("Offline-Karte")) + '</a>' : "") + "</div>";
  h += '</div><div class="box" id="sos"><b class="h">🆘 ' + esc(T("SOS mit der Lampe")) + '</b>';
  if (!s.lampe) h += '<div class="mut" style="font-size:15px">' + esc(T("keine Lampe angeschlossen – MoveEye kann hier nicht blinken. Alpines Notsignal: sechsmal pro Minute ein Zeichen (blinken, pfeifen, rufen), eine Minute warten, wiederholen.")) + '</div>';
  else if (s.on) h += '<div class="mut" style="font-size:15px">' + esc(T("MoveEye blinkt · · · — — — · · · und hört in")) + ' ' + mmss(s.rest) + ' ' + esc(T("von selbst auf.")) + (s.alarm ? " " + esc(T("Gerade hat das Alarm-Licht Vorrang.")) : "") + '</div><div class="row"><button id="b-sosx" class="on">■ ' + esc(T("Stopp")) + '</button></div>';
  else h += '<div class="mut" style="font-size:15px">' + esc(T("MoveEye blinkt mit dem weissen Licht · · · — — — · · · (SOS), 5 Minuten lang. Der Besitzer bekommt eine Nachricht. Nur im Notfall.")) + '</div><div class="row"><button id="b-sos">🆘 ' + esc(T("SOS-Lampe starten")) + '</button><span class="mut" id="sosmsg"></span></div>';
  return h + "</div>"; }
function sos(act) { fetch("/almanach/sos", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({action: act})}).then(r => r.json()).then(j => {
    live("ort", view, j && !j.ok ? T(j.msg) : ""); }).catch(() => {}); }
function wetterBox(d) { const w = d.wetter || {};
  if (!w.ok) return '<p class="mut" id="wetter">' + esc(T("Kein Luftdruck-Sensor (BME280) angeschlossen – hier stünden sonst Luftdruck und Trend. Die Wolken lesen hilft auch.")) + '</p>';
  let sp = ""; const k = w.kurve || [];
  if (k.length > 2) { const lo = Math.min(...k), hi = Math.max(...k), r = Math.max(1, hi - lo);
    sp = '<svg viewBox="0 0 240 46" style="width:100%;height:46px;margin-top:6px"><polyline class="a" points="' + k.map((p, i) => (4 + 232 * i / (k.length - 1)).toFixed(1) + "," + (40 - 34 * (p - lo) / r).toFixed(1)).join(" ") + '"/></svg><div class="mut">' + esc(T("Verlauf der letzten")) + " " + String(w.stunden).replace(".", ",") + " " + esc(T("Stunden")) + " (" + lo.toFixed(1) + "–" + hi.toFixed(1) + " hPa)</div>"; }
  const f = v => v == null ? "–" : (v > 0 ? "+" : "") + String(v).replace(".", ",") + " hPa";
  return '<div class="box' + (w.stufe ? " warn" : "") + '" id="wetter"><b class="h">' + (w.stufe ? "⚠ " : "🌡 ") + esc(T("Luftdruck jetzt")) + '</b><div class="big">' + String(w.p).replace(".", ",") + ' hPa</div>' + sp +
    '<div class="kv" style="margin-top:6px"><span>' + esc(T("letzte Stunde")) + '</span><span>' + f(w.h1) + "</span><span>" + esc(T("letzte 3 Stunden")) + "</span><span>" + f(w.h3) + "</span>" + (w.t != null ? "<span>" + esc(T("Temperatur")) + "</span><span>" + String(w.t).replace(".", ",") + " °C</span>" : "") + "</div>" +
    '<p style="margin:8px 0 4px;font-size:16px">' + esc(T(w.text)) + '</p><div class="mut">' + esc(T("Erfahrungswerte, keine amtliche Regel: Ein Abfall von mehr als etwa 1 hPa pro Stunde gilt hier als schnell, mehr als 2 hPa pro Stunde als sehr schnell. Das ist ein Hinweis, keine Vorhersage. Sommergewitter kommen oft ohne Vorwarnung im Luftdruck – immer auch den Himmel beobachten. Gemessen am Standort von MoveEye")) + ' (' + esc(w.src) + ").</div></div>"; }
function nachtBox(d) { const n = d.nacht || {}; if (!n.datum) return "";
  const r = (a, b) => b ? "<span>" + esc(T(a)) + "</span><span>" + esc(T(b)) + "</span>" : "";
  return '<div class="box" id="nacht"><b class="h">🌙 ' + esc(T("Heute Nacht")) + ' · ' + esc(n.datum) + '</b><div class="kv">' + r("Sonnenuntergang", n.sonne_unter) + r("ganz dunkel ab", n.nacht_ab || "wird nicht ganz dunkel") +
    r("ganz dunkel bis", n.nacht_bis) + r("Sonnenaufgang", n.sonne_auf) + r("Mond", n.mond.icon + " " + T(n.mond.name) + ", " + n.mond.hell + " % " + T("beleuchtet")) + r("Mondaufgang", n.mond_auf || "heute keiner") + r("Monduntergang", n.mond_unter || "heute keiner") + "</div>" +
    (n.sterne && n.sterne.length ? '<p style="margin:8px 0 4px;font-size:15px">' + esc(T("Um 23 Uhr zu sehen:")) + ' ' + n.sterne.map(s => esc(T(s.name)) + " (" + esc(T("im " + s.wo)) + ")").join(", ") + ".</p>" : "") +
    '<div class="mut">' + esc(n.mond.hell < 30 ? T("Wenig Mondlicht – gut für Sterne und Sternschnuppen.") + " " : n.mond.hell > 70 ? T("Heller Mond – schwache Sterne und die Milchstrasse sind schlecht zu sehen.") + " " : "") +
    esc(T(n.ort_ok ? "Gerechnet für den Standort von MoveEye." : "Kein Standort gespeichert: gerechnet für die Werkseinstellung (Zürich).")) + "</div></div>"; }
function live(w, v, msg) { jget("/almanach/live?w=" + w).then(d => { const el = $("live"); if (v !== view || !el || !d) return;
    el.innerHTML = w === "ort" ? ortBox(d) : w === "wetter" ? wetterBox(d) : nachtBox(d);
    if (w === "ort") { const a = $("b-sos"), x = $("b-sosx"); if (a) a.onclick = () => sos("start"); if (x) x.onclick = () => sos("stop");
      if (msg && $("sosmsg")) $("sosmsg").textContent = msg;
      if (d.sos && d.sos.on) timer = setTimeout(() => live(w, v), 2000); }
    else if (w === "wetter" && d.wetter && d.wetter.ok) timer = setTimeout(() => live(w, v), 60000); }); }
$("q").oninput = () => home($("q").value.trim().toLowerCase());
$("b-home").onclick = () => { $("q").value = ""; home(""); };
$("b-big").onclick = () => { S.big = !S.big; save(); apply(); };
$("b-theme").onclick = () => { const n = {light: "dark", dark: "red", red: "light"}[step()], th = n === "light" ? "light" : "dark";
  try { localStorage.setItem("mw-theme", th); localStorage.setItem("mw-night", n === "red" ? "1" : "0"); } catch (e) {}
  fetch("/api/ui", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify({set: {"mw-theme": th}})}).catch(() => {});   // like the other pages (guests: refused, no matter)
  apply(); };
addEventListener("storage", e => { if (e.key === "mw-theme" || e.key === "mw-night") apply(); });   // switched on another page of MoveEye
// 🔊: the Piper voice («my AI voice») like the reading in the backpack (639zzzzv_vorlesen_almanach: window.almRead); without it the browser voice
function almBrowser(i, text, lg) { if (!window.speechSynthesis) return false; if (speechSynthesis.speaking) { speechSynthesis.cancel(); return true; }
  const a = all[i]; const u = new SpeechSynthesisUtterance(text || a.t + ". " + a.x.replace(/^- /gm, "")); u.lang = ({fr: "fr-CH", it: "it-CH", en: "en-GB"})[lg || LG] || "de-CH"; u.rate = 0.95; speechSynthesis.speak(u); return true; }
$("b-read").onclick = () => { if (window.MW_VOICE && window.MW_VOICE !== "on") return;
  const i = window.cur ?? tipIdx(); if (window.almRead) almRead(i); else almBrowser(i); };
// ---- the way back (Besitzer: «es fehlt noch eine Taste um zurückzukommen»): one button, always in the head of the page, that goes
// to the logical parent - article -> chapter -> contents -> MoveEye «Mehr» - and never into an empty history (home-screen app,
// page opened directly). The own «✕ Zurück» of 340 is not used here (window.__mwExit): it steps through the history, and inside
// the almanac that only changed the address. Guests without a login have nothing above the contents: no button there.
window.__mwExit = true;
let sicht = "h", stumm = false;
function hash(h) { if (location.hash.replace(/^#/, "") !== h) { stumm = true; location.hash = h; setTimeout(() => { stumm = false; }, 0); } }
function back() { const b = $("b-back"); b.hidden = sicht === "h" && !PLUS.heim; $("b-home").hidden = sicht === "h";
  b.textContent = "‹ " + (sicht === "h" ? (PLUS.t_mehr || T("Mehr")) : (PLUS.t_zurueck || T("Zurück"))); b.classList.toggle("mehr", sicht === "h"); }
$("b-back").onclick = () => { const z = document.querySelector("figure.zoom"); if (z) { z.classList.remove("zoom"); return; }
  if (sicht === "a" && all[window.cur]) chap(all[window.cur].ci); else if (sicht === "c" || sicht === "s") { $("q").value = ""; home(""); }
  else if (PLUS.heim) location.href = PLUS.heim; };
// «✕» = leave the almanac with one tap, from every view: to MoveEye «Mehr» for a known device. A guest behind a password has no
// page of MoveEye to go to (no guest page links here, and MoveEye sends no referrer): there the tab is closed if the browser
// allows it, and otherwise a line says what to do - as the «✕ Zurück» of 340 does on the other guest pages.
$("b-x").onclick = () => { if (PLUS.heim) { location.href = PLUS.heim; return; }
  try { window.close(); } catch (e) {}
  setTimeout(() => { const t = $("x-tip"); t.textContent = PLUS.t_tab || "Diesen Tab schliessen oder die App wegwischen."; t.hidden = false; setTimeout(() => { t.hidden = true; }, 5000); }, 300); };
addEventListener("hashchange", () => { if (!stumm) start(); });     // the back gesture of the phone / the browser moves through the same views
function start() { const hm = /^#([ac])(\d+)$/.exec(location.hash);
  if (hm && hm[1] === "a" && all[+hm[2]]) show(+hm[2]); else if (hm && hm[1] === "c" && A[+hm[2]]) chap(+hm[2]); else home(""); }
if (LG !== "de") { document.title = T("Überlebens-Almanach"); document.querySelector("header h1").textContent = "📖 " + T("Überlebens-Almanach"); $("q").placeholder = T("Suchen …");
  [["b-home", "Inhalt"], ["b-big", "Grosse Schrift"], ["b-theme", "Hell / Dunkel / Rotlicht (wie überall in MoveEye)"], ["b-read", "Vorlesen"], ["b-x", "Almanach schliessen"]].forEach(([id, t]) => { $(id).title = T(t); });
  $("b-x").setAttribute("aria-label", T("Almanach schliessen")); }
apply(); jget("/almanach/plus?lang=" + LG).then(j => { if (j && j.ok) PLUS = j; start(); back(); });
</script></body></html>"""


def almanac_tip():
    arts = [(c[1], c[2], a[0], a[1]) for c in ALMANAC for a in c[3]]
    d = datetime.now()
    i = (d.year * 400 + (d.month - 1) * 31 + d.day) % len(arts)
    ic, ch, t, x = arts[i]
    first = " ".join(("• " + l[2:]) if l.startswith("- ") else l for l in x.split("\n\n")[0].split("\n"))
    return {"i": i, "icon": ic, "chapter": ch, "title": t, "text": first[:400]}


