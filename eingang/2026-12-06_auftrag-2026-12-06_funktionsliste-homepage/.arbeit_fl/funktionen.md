# MoveEye – alle Funktionen für die Besucherseite (Entwurf 06.12.2026)

473 Funktionen: 441 aus der heutigen Seite (Stand 4.23) + 32 neu (✨, aus der Änderungsliste 4.23.1–4.43.1). Interne Entwickler-Dinge (Pi-Aufträge, Entwickler-Kopie, CI, Homepage-Host) sind nicht dabei.

| Gruppe | Funktion | Eine Zeile |
|---|---|---|
| 🔎 Erkennung | Menschen erkennen | Eine künstliche Intelligenz im Gerät erkennt, wenn ein Mensch ins Bild kommt. |
| 🔎 Erkennung | Tierarten erkennen | Sagt, ob es ein Fuchs, ein Reh, ein Wildschwein oder ein anderes Tier ist. |
| 🔎 Erkennung | Fahrzeuge auseinanderhalten | Autos, Töffs, Velos und Lieferwagen lösen keinen Personen-Alarm aus, wenn du das so willst. |
| 🔎 Erkennung | Bewegung bemerken | Bemerkt jede Bewegung im Bild, auch wenn die KI noch nicht sicher ist, was es ist. |
| 🔎 Erkennung | Erkennt den Gang | Wer gleichmässig durchs Bild geht, wird als Mensch erkannt, auch ohne Gesicht. |
| 🔎 Erkennung | Wind, Regen und Schatten filtern | Wackelnde Äste, Regen und Schatten lösen keinen Alarm aus. |
| 🔎 Erkennung | Nebel-Modus | Bei Nebel macht MoveEye das Bild klarer und verlässt sich mehr auf die Wärme. |
| 🔎 Erkennung | Vorsichtig in der Dämmerung | Bei Dämmerung und Wind meldet es einen Menschen erst, wenn es ihn mehrmals sieht. |
| 🔎 Erkennung | Sieht im Dunkeln | Macht dunkle Bilder heller, damit es auch nachts Bewegungen findet. |
| 🔎 Erkennung | Menschen an der Wärme erkennen | Nachts findet das Wärmebild Menschen, auch wenn die Kamera nichts sieht. |
| 🔎 Erkennung | Wärme-Alarm | Bewegt sich ein warmer Körper in deinen Zonen, schlägt MoveEye Alarm. |
| 🔎 Erkennung | Kriechende erkennen | Kriecht nachts etwas Grosses am Boden heran, kommt zuerst eine Vorwarnung. |
| 🔎 Erkennung | KI-Lupe für die Ferne | Kleine Bewegungen weit weg schaut sich die KI vergrössert noch einmal an. |
| 🔎 Erkennung | Grössen-Prüfung | Prüft, ob etwas für seinen Platz im Bild gross genug für einen Menschen ist. |
| 🔎 Erkennung | Falsche Menschen vergessen | Steht dort etwas, das wie ein Mensch aussieht, fragt MoveEye, ob es das künftig übersehen soll. |
| 🔎 Erkennung | Ein Tier bleibt ein Tier | Was die KI einmal als Tier erkannt hat, wird nicht plötzlich zum Menschen. |
| 🔎 Erkennung | Aus Fehlalarmen lernen | Gibt es an einer Stelle immer wieder Fehlalarme, fragt MoveEye, ob es sie künftig übergehen soll. |
| 🔎 Erkennung | «War nichts» markieren | Markiere eine Aufnahme als Fehlalarm, MoveEye schlägt dann passende Einstellungen vor. |
| 🔎 Erkennung | Windschutz für Pflanzen | Wo Büsche im Wind wackeln, wird MoveEye bei starkem Wind ruhiger. |
| 🔎 Erkennung | Erkennungsprofile | Nacht am Zelt, Garten tagsüber, Haus oder Akku sparen – ein Tipp stellt alles passend ein. |
| 🔎 Erkennung | Wertsachen im Blick | Du sagst MoveEye, welche Dinge wichtig sind, zum Beispiel dein Velo oder dein Rucksack. |
| 🔎 Erkennung | Zonen zeichnen | Male Bereiche ins Bild, wo MoveEye aufpassen oder nicht hinschauen soll. |
| 🔎 Erkennung | Linien und Verweil-Bereiche | Meldet, wenn jemand eine Linie überschreitet oder zu lange an einem Ort bleibt. |
| 🔎 Erkennung | Entfernung und Richtung | Sagt, wie weit weg und in welcher Richtung ein Mensch ist. |
| 🔎 Erkennung | Gehtest | Geh einmal über den Platz und sieh, wo MoveEye dich erkennt und wo nicht. |
| 🔎 Erkennung | Assistent «Erkennung verbessern» | Führt dich Schritt für Schritt zu besseren Einstellungen. |
| 🔎 Erkennung | Stellt sich selbst ein | Passt die Empfindlichkeit von selbst an den Platz an, in sicheren Grenzen. |
| 🔎 Erkennung | Testläufe mit Auswertung | Ein fester Testablauf zeigt, wie gut die Erkennung gerade ist. |
| 🔎 Erkennung | Eigenes KI-Modell | Ein eigenes, besser trainiertes KI-Modell, das sich nur aktualisiert, wenn es besser ist. |
| 🔎 Erkennung | KI mit einem Tipp laden | Das KI-Modell lädt sich mit einem Knopfdruck, ganz ohne Befehle. |
| 🔎 Erkennung | Rechenhilfe vom PC | Ein PC im Netz kann der KI beim Rechnen helfen, damit sie schneller ist. |
| 🔎 Erkennung | Geräusch-Alarm | Wird es plötzlich laut, zum Beispiel Knacken oder Stimmen, meldet sich MoveEye. |
| 🔎 Erkennung | Fehlt etwas? | Fotografiert den Platz einmal und merkt am Morgen, wenn etwas fehlt oder neu ist. |
| 🔎 Erkennung | Weitwinkel hält Wache | Die Weitwinkel-Kamera sieht den ganzen Platz und ruft den Kopf, wenn sich etwas regt. |
| 🔎 Erkennung | Nachts mit Wärme bestätigt | Nachts zählt ein Menschen-Alarm nur, wenn das Wärmebild dort auch Wärme sieht. |
| 🔎 Erkennung | Doppelte Bestätigung | Ein Alarm kommt erst, wenn MoveEye den Besucher zweimal gesehen hat. |
| 🔎 Erkennung | «Was war das?» | Nach einem Alarm kannst du sagen, was es wirklich war, und MoveEye lernt daraus. |
| 🔎 Erkennung | «Gesundheit!» | Hört MoveEye jemanden niesen, sagt es «Gesundheit!». |
| 🔎 Erkennung | KI-Daten aufräumen | Alte Trainingsbilder für die KI lassen sich mit einem Knopf löschen. |
| 🔎 Erkennung | Wöchentlicher Erkennungs-Check | Einmal pro Woche prüft MoveEye, ob die Erkennung schlechter geworden ist. |
| 🛡️ Schutz & Alarm | Aus, Wachsam, Voll | Drei klare Schutz-Stufen: aus, nur wachsam oder voller Alarm. |
| 🛡️ Schutz & Alarm | Scharf mit Countdown | Nach dem Einschalten hast du ein paar Sekunden, um wegzugehen. |
| 🛡️ Schutz & Alarm | «Heute Nacht bewachen» | Ein Knopf schaltet alles ein, was eine Nacht braucht, und sagt, was noch fehlt. |
| 🛡️ Schutz & Alarm | Camping-Profil | Ein Schalter für den Zeltplatz: eigenes WLAN, Schutz und passende Einstellungen. |
| 🛡️ Schutz & Alarm | Schutz-Assistent | Hilft dir, die richtige Schutz-Stufe für deinen Platz zu finden. |
| 🛡️ Schutz & Alarm | Alarm-Kette | Zeigt, was bei einem Alarm nacheinander passiert, und lässt es testen. |
| 🛡️ Schutz & Alarm | Alarm wird lauter | Reagiert niemand, wird der Alarm Schritt für Schritt stärker. |
| 🛡️ Schutz & Alarm | Merkt, ob du da bist | Erkennt an deinem Handy, ob du zu Hause bist, und schaltet den Schutz passend. |
| 🛡️ Schutz & Alarm | «Bist du's?» | Kommst du selbst zurück, wartet MoveEye kurz, bevor es Alarm gibt. |
| 🛡️ Schutz & Alarm | Ansage beim Einschalten | Beim Einschalten sagt MoveEye kurz, dass der Platz jetzt bewacht wird. |
| 🛡️ Schutz & Alarm | Zeitpläne | Schaltet Schutz, Aufnahme oder Licht zu festen Zeiten oder nach Sonnenuntergang. |
| 🛡️ Schutz & Alarm | Abschrecken | Licht, Blitzen oder ein Ton vertreiben Menschen und Tiere, je nachdem, wer kommt. |
| 🛡️ Schutz & Alarm | Abschrecken mit Ziel | Der Kopf dreht Licht und Sirene genau zur Person oder zum Zelt. |
| 🛡️ Schutz & Alarm | Sabotage-Alarm | Wird die Kamera zugedeckt oder weggedreht, gibt es sofort Alarm. |
| 🛡️ Schutz & Alarm | Diebstahlschutz | Wird MoveEye bewegt, umgeworfen oder der Strom getrennt, gibt es Alarm. |
| 🛡️ Schutz & Alarm | Ortung nach Diebstahl | Wird das Gerät weggetragen, schickt es regelmässig seinen Standort. |
| 🛡️ Schutz & Alarm | Schaltet Geräte | Kann bei einem Alarm ein Licht, eine Pumpe oder ein anderes Gerät einschalten. |
| 🛡️ Schutz & Alarm | Bedienermodus | Sperrt die Einstellungen mit einer PIN, Ein- und Ausschalten geht weiter. |
| 🛡️ Schutz & Alarm | Pause | MoveEye ruht eine Weile und kommt dann von selbst zurück. |
| 🛡️ Schutz & Alarm | Schutz testen | Probiert einen Alarm aus, ohne die Nachbarn zu wecken. |
| 🛡️ Schutz & Alarm | Störfall-Übungen | Übe, was passiert, wenn der Akku leer ist oder das WLAN weg ist. |
| 🛡️ Schutz & Alarm | Trainingsnacht und Generalprobe | Eine Probe-Nacht zeigt, ob alles bereit ist, bevor es ernst wird. |
| 🛡️ Schutz & Alarm | Glut-Wächter | Merkt sich die Feuerstelle und sagt dir, ob das Lagerfeuer wirklich aus ist. |
| 🛡️ Schutz & Alarm | Lagerfeuer-Modus | Am Feuer gibt es keinen Personen-Alarm für deine Gruppe. |
| 🛡️ Schutz & Alarm | ✨ Gäste erwartet | Erwartete Gäste lösen keinen Alarm aus – MoveEye leuchtet ihnen den Weg, bis zur gewählten Zeit oder nach Plan. |
| 🔔 Mitteilungen | Push mit Bild | Bei einem Besuch kommt sofort eine Nachricht mit Foto aufs Handy. |
| 🔔 Mitteilungen | Viele Wege aufs Handy | Nachrichten über ntfy, Telegram, Pushover, E-Mail oder einen eigenen Webhook. |
| 🔔 Mitteilungen | Mitteilung im Browser | Alarme kommen auch direkt in den Browser oder die App auf dem Startbildschirm. |
| 🔔 Mitteilungen | SMS ohne Internet | Mit einem Handy-Stick kommt der Alarm als SMS, auch ganz ohne WLAN. |
| 🔔 Mitteilungen | Was soll sich melden? | Wähle: nur Menschen, auch Tiere oder alles. |
| 🔔 Mitteilungen | Ruhezeiten | Zu festen Zeiten bleibt das Handy still, wichtige Alarme kommen trotzdem. |
| 🔔 Mitteilungen | Mitteilungen pausieren | Pausiert Nachrichten für eine Weile oder bis du zurück bist; ein Chip zeigt, bis wann. |
| 🔔 Mitteilungen | Gebündelte Alarme | Viele Alarme kurz nacheinander kommen als eine Nachricht mit Bildstreifen. |
| 🔔 Mitteilungen | Knöpfe in der Nachricht | Direkt in der Nachricht: «Live öffnen», quittieren oder Licht an – auch auf der Uhr. |
| 🔔 Mitteilungen | Kurz und klar | Jede Nachricht hat ein Symbol, einen kurzen Titel und höchstens eine Zeile Text. |
| 🔔 Mitteilungen | Eigene Nachrichtentexte | Schreib selbst, was in den Nachrichten stehen soll. |
| 🔔 Mitteilungen | Alle Nachrichten in einer Liste | Jede gesendete Nachricht findest du später wieder. |
| 🔔 Mitteilungen | Nachtbericht am Morgen | Am Morgen eine Nachricht: wer in der Nacht da war, mit den besten Bildern. |
| 🔔 Mitteilungen | Wochenbericht | Einmal pro Woche eine Nachricht mit dem Trend und einem Tipp. |
| 🔔 Mitteilungen | Meldung bei Stromausfall | Fällt der Strom aus oder kommt er zurück, erfährst du es. |
| 🔔 Mitteilungen | Wenn dein Handy zurückkommt | Kommst du nach Hause, kann MoveEye den Schutz ausschalten oder nachfragen. |
| 🔔 Mitteilungen | E-Mail mit allem | Die E-Mail enthält den ganzen Text und das Bild. |
| 🔔 Mitteilungen | Wartet ohne Internet | Ohne Internet warten Nachrichten und gehen raus, sobald es wieder geht. |
| 🔔 Mitteilungen | Home Assistant und MQTT | Meldet Ereignisse an dein Smart Home und nimmt Befehle von dort an. |
| 🔔 Mitteilungen | Kleiner Zusatz-Bildschirm | Ein kleiner Bildschirm zeigt den Zustand, den Akku und bei Alarm das Bild. |
| 🔔 Mitteilungen | Anzeige auf dem Fernseher | Das Live-Bild und die Alarme lassen sich auf einem Fernseher zeigen. |
| 🔔 Mitteilungen | Ruhe beim Simulator | Verbindest du den Simulator, kommen keine falschen Strom-Meldungen. |
| 🎯 Kopf & Kameras | Kopf, der sich dreht | Der Kopf schwenkt nach links und rechts und neigt sich nach oben und unten. |
| 🎯 Kopf & Kameras | Folgt von selbst | Der Kopf folgt einem Menschen oder Tier, ohne dass du etwas tun musst. |
| 🎯 Kopf & Kameras | Schaut voraus | Beim Folgen dreht der Kopf schon dorthin, wohin der Besucher geht. |
| 🎯 Kopf & Kameras | Runde drehen | Der Kopf schaut regelmässig alle wichtigen Richtungen ab. |
| 🎯 Kopf & Kameras | Kluge Runde | Schaut länger dorthin, wo es wichtig ist, und spart nachts Strom. |
| 🎯 Kopf & Kameras | Dreht zum Alarm | Hört oder spürt MoveEye etwas am Bildrand, dreht sich der Kopf dorthin. |
| 🎯 Kopf & Kameras | Parkt bei «Aus» | Ist der Schutz aus, fährt der Kopf in eine ruhige Stellung. |
| 🎯 Kopf & Kameras | Blick auf die Wertsachen | Schaut ab und zu nach deinen wichtigen Sachen. |
| 🎯 Kopf & Kameras | Wildtier-Modus | Bewegt sich langsam und leise, damit Tiere nicht erschrecken. |
| 🎯 Kopf & Kameras | Joystick auf dem Handy | Steuere den Kopf mit dem Finger auf dem Handy. |
| 🎯 Kopf & Kameras | Lieblings-Blickrichtungen | Speichere Stellungen wie «Zelt» oder «Eingang» und fahre sie genau wieder an. |
| 🎯 Kopf & Kameras | Patrouille | Fährt deine gespeicherten Punkte der Reihe nach ab. |
| 🎯 Kopf & Kameras | Sanfte Bewegungen | Der Kopf fährt weich an und hält weich an, beide Achsen zusammen. |
| 🎯 Kopf & Kameras | Not-Aus | Ein Knopf hält den Kopf sofort an. |
| 🎯 Kopf & Kameras | Wer steuert gerade? | Zeigt, ob du, die Runde oder ein Alarm den Kopf gerade bewegt. |
| 🎯 Kopf & Kameras | Servo-Diagnose | Zählt Bewegungen und Stunden und sagt, wann eine Wartung fällig ist. |
| 🎯 Kopf & Kameras | Schutz für die Motoren | Bei zu wenig Strom oder einer Störung bleibt der Kopf sicher stehen. |
| 🎯 Kopf & Kameras | Auch für Rundum-Motoren | Funktioniert mit Motoren für 180°, 270° oder ganz rundum. |
| 🎯 Kopf & Kameras | Transportmodus | Der Kopf fährt in die Transport-Lage und bleibt dort stromlos. |
| 🎯 Kopf & Kameras | Zweite Kamera mit Weitwinkel | Eine zweite Kamera hat den ganzen Platz im Blick. |
| 🎯 Kopf & Kameras | Wärmebild | Eine Wärmebild-Kamera zeigt warme Körper, auch im Dunkeln und hinter Gras. |
| 🎯 Kopf & Kameras | Nachtsicht-Look | Ein grünes Nachtsicht-Bild mit leuchtenden Umrissen von warmen Körpern. |
| 🎯 Kopf & Kameras | Drei Ansichten | Ein Knopf wechselt zwischen Kopf, Wärmebild und Weitwinkel. |
| 🎯 Kopf & Kameras | Alle Kameras als kleine Bilder | Kleine Bilder aller Kameras; antippen zeigt die Kamera gross. |
| 🎯 Kopf & Kameras | Weitere Kameras | USB-, Pi- und Netzwerk-Kameras nehmen bei Bewegung zusätzlich auf. |
| 🎯 Kopf & Kameras | Bild drehen und spiegeln | Für eine Kamera, die schräg oder kopfüber montiert ist. |
| 🎯 Kopf & Kameras | Blickwinkel der Kamera | MoveEye kennt den Blickwinkel jeder Kamera und rechnet damit richtig. |
| 🎯 Kopf & Kameras | Linse verschmutzt? | Ist das Bild lange unscharf, zum Beispiel durch Tau, kommt ein Hinweis. |
| 🎯 Kopf & Kameras | Raupenfahrzeug | MoveEye kann auf einem kleinen Raupenfahrzeug fahren und mit dem Handy gesteuert werden. |
| 🎯 Kopf & Kameras | ✨ GoPro als Zusatzkamera | Eine GoPro (ab HERO8) per QR-Code verbinden: Live-Bild, Bewegungserkennung und Aufnahme wie jede Kamera. |
| 🎯 Kopf & Kameras | ✨ GoPro über Bluetooth | GoPro suchen, koppeln, ein- und ausschalten, Akku sehen und den Livestream holen. |
| 🎯 Kopf & Kameras | ✨ Jede Kamera drehen | Drehen und Spiegeln bei jeder Kamera – auch Weitwinkel, Wärmebild und GoPro. |
| 🎯 Kopf & Kameras | ✨ Wärmebild prüfen und reparieren | MoveEye prüft die Wärmebildkamera Schritt für Schritt und repariert, was geht. |
| 🔦 Licht, Ton & Stimme | Weisses Licht und Infrarot | Ein weisses Licht und ein unsichtbares Infrarot-Licht für die Nacht. |
| 🔦 Licht, Ton & Stimme | Licht nach Bedarf | Licht geht bei Alarm an oder die ganze Nacht ab Sonnenuntergang. |
| 🔦 Licht, Ton & Stimme | Licht dimmen | Die Helligkeit der Lichter stellst du in Prozent ein. |
| 🔦 Licht, Ton & Stimme | Disco-Licht | Zum Spass blinkt das Licht im Takt. |
| 🔦 Licht, Ton & Stimme | Farb-LED auf dem Kopf | Zeigt mit Farben, wie es MoveEye geht: grün, orange oder rot. |
| 🔦 Licht, Ton & Stimme | Zwei Tasten am Gerät | Schutz ein- und ausschalten und Alarm quittieren direkt am Gerät. |
| 🔦 Licht, Ton & Stimme | Sirene und Alarmton | Bei Alarm spielt der Lautsprecher eine Sirene oder einen eigenen Ton. |
| 🔦 Licht, Ton & Stimme | Ansagen | MoveEye spricht einen getippten Text über den Lautsprecher. |
| 🔦 Licht, Ton & Stimme | Natürliche Stimme | Eine angenehme Stimme pro Sprache, ganz ohne Internet. |
| 🔦 Licht, Ton & Stimme | Ton auch im Browser | Ansagen hörst du auf Wunsch auch auf dem Handy. |
| 🔦 Licht, Ton & Stimme | Gegensprechen | Sprich über das Handy durch den Lautsprecher mit dem Besucher. |
| 🔦 Licht, Ton & Stimme | Mithören | Hör über das Handy, was beim Gerät los ist. |
| 🔦 Licht, Ton & Stimme | Ton in den Aufnahmen | Die Videos nehmen auch den Ton auf. |
| 🔦 Licht, Ton & Stimme | Bluetooth-Lautsprecher | Spielt Töne und Ansagen auch über eine Bluetooth-Box. |
| 🔦 Licht, Ton & Stimme | Klatschschalter | Zwei-, drei- oder viermal klatschen schaltet Licht, Foto oder Schutz. |
| 🔦 Licht, Ton & Stimme | Wecker mit Gesten | Weckt dich am Morgen; winken heisst schlummern, aufstehen heisst aus. |
| 🔦 Licht, Ton & Stimme | Internet-Radio | Hör Radiosender über den Lautsprecher, mit Einschlaf-Timer und als Wecker. |
| 🔦 Licht, Ton & Stimme | Radio auf dem Handy | Der Sender spielt auf Wunsch auf deinem Handy statt am Gerät. |
| 🔦 Licht, Ton & Stimme | Morse-Modus | Sendet Text als Morsezeichen mit Licht oder Ton und liest blinkende Lichter. |
| 🔦 Licht, Ton & Stimme | Nachrichten mit Tönen | Schickt kurze Nachrichten mit Tönen von Gerät zu Handy und zurück. |
| 🔦 Licht, Ton & Stimme | Handy-Funkgerät | Zwei Handys schicken sich Nachrichten über Töne, ganz ohne Netz. |
| 🔦 Licht, Ton & Stimme | ✨ Licht mit Abkühlpause | Das Licht brennt höchstens 5 Minuten am Stück und kühlt dann kurz ab. |
| 🔦 Licht, Ton & Stimme | ✨ Infrarot nach Bedarf | Das Infrarot-Licht geht nachts von selbst an, wenn sich etwas bewegt. |
| 🔋 Strom & Akku | Eingebauter Akku | Zeigt, wie voll der Akku ist und wie lange er noch reicht. |
| 🔋 Strom & Akku | Passende Akku-Platinen | Erkennt die Akku-Platinen für den Raspberry Pi von selbst. |
| 🔋 Strom & Akku | Akku-Warnung | Meldet sich, wenn der Akku fast leer ist, und fährt rechtzeitig sauber herunter. |
| 🔋 Strom & Akku | Reicht der Akku? | Sagt am Abend, ob der Akku bis zum Morgen reicht. |
| 🔋 Strom & Akku | Spart von selbst | Ist der Akku tief, macht MoveEye weniger Bilder und rechnet seltener. |
| 🔋 Strom & Akku | Stromsparmodus | Wenn alles ruhig ist, arbeitet MoveEye langsamer und braucht weniger Strom. |
| 🔋 Strom & Akku | Schlafen und Wecken | Schläft zu festen Zeiten, nach der Sonne oder bei leerem Akku und wacht von selbst auf. |
| 🔋 Strom & Akku | Kälteschutz beim Laden | Lädt nicht, wenn es zu kalt ist, damit der Akku lange hält. |
| 🔋 Strom & Akku | Akku schonen | Am Netz lädt MoveEye nur bis 80 %, das schont den Akku. |
| 🔋 Strom & Akku | Notladen | Ist der Akku fast leer, lädt MoveEye trotz Kälte ein wenig. |
| 🔋 Strom & Akku | Akku-Gesundheit | Lernt, wie lange der Akku wirklich hält, und sagt, wann er voll ist. |
| 🔋 Strom & Akku | Lade-LED | Ein Licht am Gerät zeigt: lädt, voll oder fast leer. |
| 🔋 Strom & Akku | Solarstrom | Misst, was ein Solarpanel heute geliefert hat. |
| 🔋 Strom & Akku | Powerbank oder Netzteil | Läuft auch an einer Powerbank oder am Netzteil und schätzt die Laufzeit. |
| 🔋 Strom & Akku | Sauber ausschalten | Ausschalten und neu starten mit einem Knopf, ohne Datenverlust. |
| 🔋 Strom & Akku | CPU und Akku im Blick | Ein kleiner Chip zeigt, wie stark der Rechner arbeitet und wie voll der Akku ist. |
| 🔋 Strom & Akku | Schutz vor Überhitzung | Wird der Rechner zu heiss, rechnet die KI langsamer und du bekommst einen Hinweis. |
| 🔋 Strom & Akku | ✨ Akku X1206 | Eingebaute Akku-Platine Geekworm X1206 mit vier 21700-Zellen und Laufzeit-Anzeige. |
| 🔋 Strom & Akku | ✨ Blinksprache der LEDs | Status- und Lade-LED zeigen mit Farbe und ruhigem Blinken, was gerade los ist. |
| 🌡️ Sensoren & Wetter | Temperatur und Luftfeuchte | Misst Temperatur und Feuchte und zeigt sie oben an. |
| 🌡️ Sensoren & Wetter | Temperatur-Alarm | Meldet, wenn es zu heiss oder zu kalt wird, zum Beispiel für ein Tier im Wohnwagen. |
| 🌡️ Sensoren & Wetter | Sturmwarnung | Warnt, wenn der Luftdruck schnell fällt oder starker Wind kommt. |
| 🌡️ Sensoren & Wetter | Wetter | Zeigt das Wetter und die Vorhersage für deinen Platz. |
| 🌡️ Sensoren & Wetter | Bewegungsmelder und Türkontakt | Zusätzliche Melder an Tür, Deckel oder im Raum lösen Alarm aus. |
| 🌡️ Sensoren & Wetter | Gas und Rauch | Ein Gas- oder Rauchmelder gibt immer Alarm, auch wenn der Schutz aus ist. |
| 🌡️ Sensoren & Wetter | Funk-Sensoren | Nimmt Funk-Sensoren und kleine Bluetooth-Anhänger auf. |
| 🌡️ Sensoren & Wetter | Standort | Nimmt den Standort vom Handy oder von einem eigenen GPS-Empfänger. |
| 🌡️ Sensoren & Wetter | Uhr vom Handy | Ohne Internet holt sich MoveEye die richtige Zeit von deinem Handy. |
| 🌡️ Sensoren & Wetter | Sonne und Mond | Kennt Sonnenaufgang, Sonnenuntergang und Mond für deinen Ort. |
| 🎞️ Aufnahmen & Verlauf | Videos bei jedem Besuch | Nimmt ein Video auf, sobald jemand kommt, mit den Sekunden davor. |
| 🎞️ Aufnahmen & Verlauf | Aufnahmen ansehen | Alle Videos mit Vorschau, Filtern, Favoriten und Download. |
| 🎞️ Aufnahmen & Verlauf | Daueraufnahme | Nimmt auf Wunsch die ganze Zeit auf und zeigt eine 24-Stunden-Zeitleiste. |
| 🎞️ Aufnahmen & Verlauf | Viel Platz für Aufnahmen | Bis 8 GB für Videos, alte werden von selbst gelöscht. |
| 🎞️ Aufnahmen & Verlauf | Nach Tagen löschen | Aufnahmen verschwinden auf Wunsch nach einer bestimmten Anzahl Tage. |
| 🎞️ Aufnahmen & Verlauf | Aufnahmen auf SSD oder USB | Videos können auf eine SSD oder einen USB-Stick statt auf die Speicherkarte. |
| 🎞️ Aufnahmen & Verlauf | Tier-Tagebuch | Von jedem Tierbesuch bleibt das schönste Bild. |
| 🎞️ Aufnahmen & Verlauf | Tagesübersicht | Jeder Tag auf einen Blick: Besuche, Temperatur, Wetter, Sonne und Mond. |
| 🎞️ Aufnahmen & Verlauf | Zeitleiste der Nacht | Alles einer Nacht auf einer Linie: Besuche, Alarme, Akku, Wetter. |
| 🎞️ Aufnahmen & Verlauf | Zeitraffer | Macht regelmässig ein Foto und daraus einen schnellen Film. |
| 🎞️ Aufnahmen & Verlauf | Jeden Tag ein Video | Kurz nach Mitternacht entsteht von selbst ein Zeitraffer vom Vortag. |
| 🎞️ Aufnahmen & Verlauf | Zeitfenster | Zeigt dieselbe Blickrichtung damals und jetzt; was sich verändert hat, wird markiert. |
| 🎞️ Aufnahmen & Verlauf | PDF-Bericht | Ein Bericht mit Bildern, Zeit und Ort, zum Beispiel für die Versicherung. |
| 🎞️ Aufnahmen & Verlauf | Teilen mit Logo | Teile Bilder und Videos mit einem kleinen MoveEye-Schriftzug. |
| 🎞️ Aufnahmen & Verlauf | Aufnahmen nach Ort | Zeigt auf einer Karte, wo welche Aufnahme entstanden ist. |
| 🎞️ Aufnahmen & Verlauf | Dezente Markierungen | In Videos nur feine Ecken statt grosser Kästen, das Gesicht bleibt sichtbar. |
| 🎞️ Aufnahmen & Verlauf | Sicherung nach aussen | Kopiert Alarm-Videos auf einen USB-Stick, ein NAS, die Cloud oder Telegram. |
| 🎞️ Aufnahmen & Verlauf | Erstes Bild sofort sicher | Das erste Bild eines Alarms verlässt das Gerät sofort. |
| 🎞️ Aufnahmen & Verlauf | In 3D nachspielen | Einen Alarm im 3D-Simulator noch einmal von allen Seiten ansehen. |
| 🎞️ Aufnahmen & Verlauf | Alarm-Rückblick | Zeigt, was die Kamera kurz vor und nach einem Alarm gesehen hat. |
| 🎞️ Aufnahmen & Verlauf | Ereignis-Protokoll | Ein Logbuch zeigt, was wann passiert ist und wer was gemacht hat. |
| 🎞️ Aufnahmen & Verlauf | Foto auf Knopfdruck | Ein Tipp speichert ein Foto oder startet eine Aufnahme. |
| 🎞️ Aufnahmen & Verlauf | Ort in den Fotos | Fotos und Videos merken sich, wo sie aufgenommen wurden. |
| 🎞️ Aufnahmen & Verlauf | ✨ Tour-Video | Nach der Wanderung schneidet MoveEye die schönsten Momente zu einem kurzen Film. |
| 📱 Live-Bild & Bedienung | Live-Bild | Sieh jederzeit, was die Kamera gerade sieht. |
| 📱 Live-Bild & Bedienung | Ohne App | Alles läuft im Browser auf Handy, Tablet und PC. |
| 📱 Live-Bild & Bedienung | Vollbild | Das Bild füllt den ganzen Bildschirm, der Joystick schwebt darüber. |
| 📱 Live-Bild & Bedienung | Hoch und quer | Das Live-Bild passt sich an, ob du das Handy hoch oder quer hältst. |
| 📱 Live-Bild & Bedienung | Kleines Bild beim Scrollen | Scrollst du weg, bleibt ein kleines Live-Bild in der Ecke. |
| 📱 Live-Bild & Bedienung | Eigene Ansicht | Wähle Vorlagen, Bildgrösse und deine Lieblingsknöpfe. |
| 📱 Live-Bild & Bedienung | Schnellschalter | Kacheln für Licht, Folgen, Aufnahme und mehr direkt unter dem Bild. |
| 📱 Live-Bild & Bedienung | Lupe | Vergrössere einen Teil des Bildes scharf, ohne die ganze Seite zu zoomen. |
| 📱 Live-Bild & Bedienung | Untersuchen | Tipp auf eine Stelle im Bild und erfahre, was dort zu sehen ist. |
| 📱 Live-Bild & Bedienung | Ruhiges Live-Bild | Die Knöpfe auf dem Bild sind versteckt, bis du sie brauchst. |
| 📱 Live-Bild & Bedienung | Favoriten | Ein eigener Reiter mit deinen liebsten Seiten, Schaltern und Spielen. |
| 📱 Live-Bild & Bedienung | Einfach oder Experte | Einfach zeigt nur das Wichtige, Experte alles. |
| 📱 Live-Bild & Bedienung | Merkt sich deine Ansicht | Was du auf- und zuklappst, bleibt auf allen deinen Geräten so. |
| 📱 Live-Bild & Bedienung | Unterseiten als Fenster | Unterseiten öffnen sich als Fenster über der Seite, von unten, mittig oder seitlich. |
| 📱 Live-Bild & Bedienung | Hell, Dunkel und Rotlicht | Die Seite gibt es hell, dunkel oder rot für die Nacht. |
| 📱 Live-Bild & Bedienung | Klare Menüs | Ruhige Kopfzeile und Menüs mit klaren Zeilen, überall gleich. |
| 📱 Live-Bild & Bedienung | Bewegung reduzieren | Animationen lassen sich für ruhige Augen ausschalten. |
| 📱 Live-Bild & Bedienung | Für Bildschirmleser | Knöpfe haben Namen, die ein Bildschirmleser vorlesen kann. |
| 📱 Live-Bild & Bedienung | Wer schaut zu? | Oben steht, wie viele gerade zuschauen. |
| 📱 Live-Bild & Bedienung | Game-Controller | Steuere Kopf und Fahrzeug mit einem Game-Controller am Handy. |
| 📱 Live-Bild & Bedienung | Selbst auslösen | Ziel mit dem Fadenkreuz und drück selbst ab; die KI kann helfen. |
| 📱 Live-Bild & Bedienung | Fenster direkt auf dem Pi | Mit Bildschirm am Gerät gibt es dieselbe Bedienung als Fenster. |
| 📱 Live-Bild & Bedienung | Vorschau wie auf dem Handy | Zeigt die Seite am PC so, wie sie auf Handy oder Tablet aussieht. |
| 📱 Live-Bild & Bedienung | QR-Codes zu jedem Link | Neben jedem Link ein QR-Code, damit du ihn mit dem Handy öffnest. |
| 📱 Live-Bild & Bedienung | Eins nach dem anderen | Hinweise beim Öffnen kommen der Reihe nach, nie alle auf einmal. |
| 📱 Live-Bild & Bedienung | Was ist neu? | Nach einem Update zeigt MoveEye kurz, was neu ist. |
| 📱 Live-Bild & Bedienung | Simulator klar erkennbar | Werte und Seiten aus dem Simulator sind deutlich markiert. |
| 📱 Live-Bild & Bedienung | Ruhiges Bild statt Schwarz | Startet die Kamera noch, siehst du ein ruhiges Bild statt eines schwarzen. |
| 📱 Live-Bild & Bedienung | Sanfte Animationen | Kleine, ruhige Bewegungen zeigen, dass MoveEye gerade wacht. |
| 📱 Live-Bild & Bedienung | Fünf Sprachen | Deutsch, Französisch, Italienisch, Rätoromanisch und Englisch. |
| 📶 Netz & Verbindung | Eigenes WLAN | MoveEye macht sein eigenes WLAN, ganz ohne Internet oder Router. |
| 📶 Netz & Verbindung | WLAN suchen und verbinden | Findet Netze, verbindet sich und geht bei Problemen zurück zum alten Netz. |
| 📶 Netz & Verbindung | Handy-Hotspot bevorzugen | Ist dein Handy-Hotspot da, wechselt MoveEye von selbst dorthin. |
| 📶 Netz & Verbindung | Netz-Automatik | Sucht bekannte Netze und wechselt von selbst, wenn eines besser ist. |
| 📶 Netz & Verbindung | Zweiter WLAN-Stick | Mit einem zweiten Stick gleichzeitig eigenes WLAN und Internet. |
| 📶 Netz & Verbindung | Internet über USB | Teilt das Internet deines Handys über ein USB-Kabel. |
| 📶 Netz & Verbindung | WLAN-Wächter | Merkt, wenn jemand das WLAN stört, und schlägt Alarm. |
| 📶 Netz & Verbindung | Netz-Check | Prüft Internet, WLAN-Kanäle und neue Geräte im Netz. |
| 📶 Netz & Verbindung | Von unterwegs | Sicherer Zugriff aus der Ferne, als ob du zu Hause wärst. |
| 📶 Netz & Verbindung | Neue Adresse per Nachricht | Wechselt MoveEye das Netz, schickt es dir die neue Adresse. |
| 📶 Netz & Verbindung | Verbinden per QR-Code | Eine Karte mit QR-Codes zum Ausdrucken: scannen und verbunden. |
| 📶 Netz & Verbindung | Mehrere MoveEye | Sieh alle deine Geräte auf einer Seite und schalte sie gemeinsam. |
| 📶 Netz & Verbindung | Bild für andere Programme | Ein geheimer Link gibt das Video an andere Programme weiter. |
| 📶 Netz & Verbindung | Werkzeuge fürs Netz | Netzwerk-Scanner, Internet-Test und Bluetooth-Suche mit Tracker-Warnung. |
| 📶 Netz & Verbindung | Läuft ohne Internet | Schutz, Erkennung und Aufnahmen funktionieren auch ganz ohne Internet. |
| 📶 Netz & Verbindung | USB-Geräte | Zeigt, was am Gerät eingesteckt ist. |
| 🔒 Sicherheit & Datenschutz | Ohne Cloud, ohne Abo | Bilder und Videos bleiben auf deinem Gerät. |
| 🔒 Sicherheit & Datenschutz | Passwort, nur verschlüsselt | Die Seite ist mit einem Passwort geschützt, das nie offen durchs Netz geht. |
| 🔒 Sicherheit & Datenschutz | Sperre nach Fehlversuchen | Nach mehreren falschen Passwörtern wird kurz gesperrt. |
| 🔒 Sicherheit & Datenschutz | Mehrere Benutzer | Familie, Freunde oder Kinder bekommen eigene Zugänge mit passenden Rechten. |
| 🔒 Sicherheit & Datenschutz | Zugang mit Ablauf | Ein Zugang gilt nur zu bestimmten Zeiten oder bis zu einem Datum. |
| 🔒 Sicherheit & Datenschutz | Handy verknüpfen | Ein QR-Code meldet ein Handy einmalig an, ohne Passwort zu tippen. |
| 🔒 Sicherheit & Datenschutz | Gast-Link | Gäste bekommen einen Link nur zum Zuschauen. |
| 🔒 Sicherheit & Datenschutz | PIN zum Ausschalten | Wer den Schutz ausschalten will, braucht eine PIN, auch in der Nachricht. |
| 🔒 Sicherheit & Datenschutz | Privatsphäre-Zonen | Bereiche wie das Nachbarzelt werden schwarz abgedeckt, auch in Aufnahmen. |
| 🔒 Sicherheit & Datenschutz | Gesichter verpixeln | Beim Teilen werden Gesichter unkenntlich, das Original bleibt. |
| 🔒 Sicherheit & Datenschutz | Ort nicht mitschicken | Geteilte Bilder verraten ab Werk nicht, wo du bist. |
| 🔒 Sicherheit & Datenschutz | Kein WLAN-Name in Nachrichten | Nachrichten nennen nie den Namen deines WLANs. |
| 🔒 Sicherheit & Datenschutz | Schlüssel für andere Programme | Andere Programme bekommen einen eigenen Schlüssel statt deines Passworts. |
| 🔒 Sicherheit & Datenschutz | Sicherheit an einem Ort | Passwort, Benutzer und ein Sicherheits-Check auf einer Seite. |
| 🔒 Sicherheit & Datenschutz | Nur geprüfte Updates | MoveEye installiert nur Updates, die vom Entwickler unterschrieben sind. |
| 🔒 Sicherheit & Datenschutz | Hochgeladene Bilder prüfen | Prüft Bilder, bevor es sie öffnet, damit kein kaputtes Bild schadet. |
| 🔒 Sicherheit & Datenschutz | Fotos ohne Ortsdaten | Hochgeladene Fotos verlieren Standort- und Kameradaten. |
| 🔒 Sicherheit & Datenschutz | Datenschutz erklärt | Die Anleitung sagt genau, was gespeichert wird und was das Gerät verlässt. |
| 🗺️ Unterwegs & Karte | Offline-Karte der Schweiz | Die ganze Schweiz als Karte mit Ortssuche, auch ohne Internet. |
| 🗺️ Unterwegs & Karte | Wanderkarte mit Relief | Die Karte zeigt Höhenlinien und Berge wie eine Wanderkarte. |
| 🗺️ Unterwegs & Karte | Touren | Zeichne Wanderungen, sieh das Höhenprofil und nimm sie als Datei mit. |
| 🗺️ Unterwegs & Karte | Eigene Orte | Setze Orte wie Hütte, Feuerstelle oder Wasser auf die Karte. |
| 🗺️ Unterwegs & Karte | Standort auf der Karte setzen | Tippe auf die Karte oder suche, um deinen Platz festzulegen. |
| 🗺️ Unterwegs & Karte | Überlebens-Almanach | Wissen für draussen: Knoten, Tierspuren, essbare und giftige Pflanzen. |
| 🗺️ Unterwegs & Karte | Standort für den Notruf | Zeigt deine Koordinaten so, dass du sie am Telefon vorlesen kannst. |
| 🗺️ Unterwegs & Karte | SOS-Lampe | Lässt das Licht SOS blinken, auch Gäste können es starten. |
| 🗺️ Unterwegs & Karte | «Heute Nacht» | Zeigt Sonne, Mond und Luftdruck-Trend für die kommende Nacht. |
| 🗺️ Unterwegs & Karte | Knoten Schritt für Schritt | Acht Knoten gezeichnet und erklärt. |
| 🗺️ Unterwegs & Karte | Kurzanleitung zum Ausdrucken | Eine Seite für den Zeltplatz: aufstellen, verbinden, Nacht, Morgen. |
| 🗺️ Unterwegs & Karte | ✨ Wandern / Tour | Ruhiger Modus für unterwegs: kein Alarm, dafür Zeitraffer, Clips und eine Höhenspur. |
| 🗺️ Unterwegs & Karte | ✨ Karte in 3D | Die Schweizer Karte als Gelände zum Neigen und Drehen. |
| 🗺️ Unterwegs & Karte | ✨ Trinkwasser auf der Karte | Brunnen und Quellen offline, mit «Nächstes Trinkwasser» samt Richtung. |
| 🗺️ Unterwegs & Karte | ✨ Draussen auf der Karte | Übernachten, Rast und Versorgung offline, mit «Nächste Übernachtung». |
| 🗺️ Unterwegs & Karte | ✨ Wildcamp-Hinweise | Wildruhezonen und Schutzgebiete auf der Karte, mit kurzer Notiz je Kanton. |
| 🗺️ Unterwegs & Karte | ✨ Karte im Vollbild | Die Karte füllt den ganzen Bildschirm, mit allen Knöpfen. |
| 🎒 Digitaler Rucksack | Digitaler Rucksack | Teile Fotos, Videos und Dokumente mit allen im WLAN. |
| 🎒 Digitaler Rucksack | Texte bearbeiten | Schreib Notizen im Browser, frühere Fassungen bleiben erhalten. |
| 🎒 Digitaler Rucksack | Chat | Plaudere mit allen, die im WLAN von MoveEye sind. |
| 🎒 Digitaler Rucksack | Pflanzen und Tiere bestimmen | Erkennt auf einem Foto die Art, ganz ohne Internet, mit kurzer Infokarte. |
| 🎒 Digitaler Rucksack | Packlisten | Listen mit Gewicht und Fotos, gemeinsam packen von mehreren Handys. |
| 🎒 Digitaler Rucksack | Vorlesen | Liest Geschichten und Bücher mit der natürlichen Stimme vor. |
| 🎒 Digitaler Rucksack | Dateien ansehen | Öffnet Bücher und Dokumente direkt im Browser. |
| 🎒 Digitaler Rucksack | Botschaft im Bild | Versteckt einen geheimen Text in einem Foto. |
| 🎒 Digitaler Rucksack | Rucksack im Netzwerk | Der Rucksack erscheint auf Wunsch als Ordner auf PC, Mac und iPhone. |
| 🎒 Digitaler Rucksack | Rucksack beim Import und Export | Wähle Dateien direkt aus dem Rucksack oder leg Exporte dort ab. |
| 🎒 Digitaler Rucksack | Funde sammeln | Was du im Live-Bild untersuchst, landet im Ordner «Funde». |
| 🎒 Digitaler Rucksack | Eigenes Foto untersuchen | Lade ein Foto hoch und erfahre, was darauf zu sehen ist. |
| 🎒 Digitaler Rucksack | ✨ Dateimanager | Auswählen, verschieben, kopieren, umbenennen, als ZIP packen – mit Rückgängig. |
| 🎒 Digitaler Rucksack | ✨ Papierkorb | Gelöschtes bleibt 30 Tage im Papierkorb. |
| 🎒 Digitaler Rucksack | ✨ Vorschau für alles | Bild, PDF, Text, Tabelle, Ton, Video und Zeichnung direkt ansehen. |
| 💬 Hilfe & Blinki | Blinki | Die kleine Figur aus dem Logo begleitet dich durch Einrichtung und Rundgänge. |
| 💬 Hilfe & Blinki | Blinki fragen | Stell Fragen zur Bedienung, Blinki antwortet direkt auf dem Gerät. |
| 💬 Hilfe & Blinki | Mit Blinki sprechen | Frag Blinki mit deiner Stimme statt zu tippen. |
| 💬 Hilfe & Blinki | Mit Blinki plaudern | Blinki beantwortet auch Fragen, die nichts mit MoveEye zu tun haben. |
| 💬 Hilfe & Blinki | Lagerfeuer-Geschichten | Blinki erzählt Geschichten für Kinder und Erwachsene, passend zu deinem Platz. |
| 💬 Hilfe & Blinki | Naturführer | Blinki erzählt etwas über die Tiere, die MoveEye gesehen hat. |
| 💬 Hilfe & Blinki | Blinki mit eigener Cloud | Wer will, verbindet Blinki mit einem eigenen KI-Dienst im Internet. |
| 💬 Hilfe & Blinki | Einrichtung schnell oder ausführlich | Ein Assistent führt dich beim ersten Start durch alles Wichtige. |
| 💬 Hilfe & Blinki | Rundgänge | Sprechblasen erklären jede Seite beim ersten Öffnen. |
| 💬 Hilfe & Blinki | Tipp des Tages | Jeden Tag ein kleiner Tipp, wie du MoveEye besser nutzt. |
| 💬 Hilfe & Blinki | Erklärung bei jeder Einstellung | Ein «?» neben jeder Einstellung sagt, wozu sie gut ist. |
| 💬 Hilfe & Blinki | Anleitung | Eine ausführliche Anleitung in fünf Sprachen, direkt auf dem Gerät. |
| 💬 Hilfe & Blinki | Hilfe zu jedem Fehler | Neben jeder Fehlermeldung ein QR-Code oder Knopf «Jetzt beheben». |
| 💬 Hilfe & Blinki | Selbstdiagnose | Eine Ampel pro Teil zeigt, was läuft und was zu tun ist. |
| 💬 Hilfe & Blinki | Hardware-Prüfung | Prüft Kamera, Kopf, Licht, Ton und Sensoren Schritt für Schritt. |
| 💬 Hilfe & Blinki | Ehrlich bei fehlenden Teilen | Fehlt ein Teil, sagt MoveEye das klar statt Fehler zu melden. |
| 💬 Hilfe & Blinki | Ruhig ohne Mikrofon | Ist kein Mikrofon eingesteckt, gibt es nur einen grauen Hinweis. |
| 💬 Hilfe & Blinki | Rückmeldung von überall | Schick dem Entwickler von jeder Seite eine Nachricht, auf Wunsch mit Bildschirmfoto. |
| 💬 Hilfe & Blinki | Über MoveEye | Die Geschichte von MoveEye und eine Zeitleiste aller Versionen. |
| 💬 Hilfe & Blinki | Infoseite für Gäste | Gäste im WLAN finden eine Seite, die MoveEye erklärt. |
| 💬 Hilfe & Blinki | Werkseinstellungen | Mit einem Knopf zurück zum Auslieferungszustand. |
| 💬 Hilfe & Blinki | ✨ Chatten mit Claude | Ein KI-Gespräch mit mehreren Chats, Bildern und Texten als Anhang. |
| 💬 Hilfe & Blinki | ✨ Claude per Sprache | Mit Claude reden, am Handy oder am Gerät – die Antwort wird vorgelesen. |
| 💬 Hilfe & Blinki | ✨ Claude sucht im Internet | Auf Wunsch sucht Claude im Netz und nennt die Quellen. |
| 💬 Hilfe & Blinki | ✨ Claude schaut durch die Kamera | Nur wenn du fragst: Claude sieht das Kamerabild und beschreibt es. |
| 💬 Hilfe & Blinki | ✨ Claude zeigt den Weg | Auf jeder Seite: Claude zeigt, wo eine Einstellung ist – oder stellt sie ein. |
| 💬 Hilfe & Blinki | ✨ Blinki steuert MoveEye | Im Gespräch schaltet Blinki Licht, Kopf und Schutz – Wichtiges erst nach deinem OK. |
| 💬 Hilfe & Blinki | ✨ Ein Gesicht, das spricht | Blinkis Gesicht bewegt Lider und Brauen und zeigt 13 Ausdrücke. |
| 💬 Hilfe & Blinki | ✨ Kosten im Blick | Cloud-Kosten mit Budget, Warnung bei 80 % und Sperre. |
| 💬 Hilfe & Blinki | ✨ Namen richtig verstehen | Eigene Namen werden beim Sprechen richtig erkannt. |
| 💬 Hilfe & Blinki | ✨ Videos | Kurze Filme direkt in MoveEye ansehen. |
| ⚙️ Gerät, Updates & Bauen | Updates auf Knopfdruck | Neue Versionen kommen direkt aufs Gerät, auf Wunsch nachts von selbst. |
| ⚙️ Gerät, Updates & Bauen | Läuft auch ohne Zusatzdatei | Fehlt ein Teil der Daten, bleibt der Schutz an und MoveEye lädt den Rest nach. |
| ⚙️ Gerät, Updates & Bauen | Selbstheilung | Hängt die Kamera oder die KI, startet MoveEye sie von selbst neu. |
| ⚙️ Gerät, Updates & Bauen | Startet von selbst | Nach dem Einschalten läuft MoveEye ohne dein Zutun, auch nach Updates. |
| ⚙️ Gerät, Updates & Bauen | Sicherer Start | Stürzt etwas zweimal ab, startet MoveEye vorsichtig mit weniger Last. |
| ⚙️ Gerät, Updates & Bauen | Speicherkarte schonen | Schreibt so wenig wie möglich, damit die Speicherkarte lange hält. |
| ⚙️ Gerät, Updates & Bauen | Einstellungen sichern | Speichere alle Einstellungen in eine Datei und lade sie wieder. |
| ⚙️ Gerät, Updates & Bauen | Systemübersicht | Speicher, Temperatur, Laufzeit und Grösse auf einen Blick. |
| ⚙️ Gerät, Updates & Bauen | Werkzeuge | Tests für Lautsprecher, Mikrofon, Kopf und Schärfe auf einer Seite. |
| ⚙️ Gerät, Updates & Bauen | Volle Kraft für Werkzeuge | MoveEye ruht kurz, damit die Werkzeuge schneller laufen. |
| ⚙️ Gerät, Updates & Bauen | Demo-Modus | Zum Ausprobieren eine gezeichnete Szene, in der ab und zu jemand vorbeikommt. |
| ⚙️ Gerät, Updates & Bauen | Selbst bauen | Bauanleitung, Einkaufsliste, Druckteile und Verkabelung an einem Ort. |
| ⚙️ Gerät, Updates & Bauen | 3D-Werkstatt | Das Gehäuse in 3D drehen, zerlegen und jedes Teil einzeln ansehen. |
| ⚙️ Gerät, Updates & Bauen | Druckplatten | Zeigt, wie die Teile auf dem 3D-Drucker liegen, mit Download. |
| ⚙️ Gerät, Updates & Bauen | Fertig kaufen | Wer nicht basteln will, bekommt MoveEye fixfertig. |
| ⚙️ Gerät, Updates & Bauen | Simulator auf dem Pi | Der 3D-Simulator läuft abgespeckt direkt auf dem Gerät. |
| ⚙️ Gerät, Updates & Bauen | Mit dem Simulator verbinden | Findet den Simulator im Netz von selbst und hält ihn aktuell. |
| ⚙️ Gerät, Updates & Bauen | Simulator sichern | Der Simulator lässt sich über MoveEye sichern und wiederherstellen. |
| ⚙️ Gerät, Updates & Bauen | MoveEye und Simulator gleich | Ansicht, Sprache und Stimme gleichen sich zwischen Gerät und Simulator von selbst ab. |
| ⚙️ Gerät, Updates & Bauen | Sim-Ansicht auf dem Handy | Grosses Simulator-Bild und grosse Knöpfe auf Handy und Tablet. |
| ⚙️ Gerät, Updates & Bauen | Simulator-Zentrale | Steuere den Simulator mit Kacheln direkt aus MoveEye. |
| ⚙️ Gerät, Updates & Bauen | Nacht-Testlauf | Eine ganze Nacht im Simulator, am Morgen ein Bericht mit Treffern und Fehlern. |
| ⚙️ Gerät, Updates & Bauen | Verfolgungs-Parcours | Übt im Simulator, wie gut der Kopf einem Besucher folgt. |
| ⚙️ Gerät, Updates & Bauen | Blinde Flecken finden | Der Simulator zeigt auf einer Karte, wo MoveEye niemanden sieht. |
| ⚙️ Gerät, Updates & Bauen | Platz einrichten | Nach dem Aufstellen schaut MoveEye sich um und schlägt Zonen und Wertsachen vor. |
| ⚙️ Gerät, Updates & Bauen | ✨ Status am Pi-Bildschirm | Ein kleines Fenster zeigt immer, ob MoveEye läuft und wer zuschaut. |
| 🧪 3D-Simulator | 3D-Simulator | Probiere MoveEye am PC in einer 3D-Welt aus, bevor du es aufstellst. |
| 🧪 3D-Simulator | Viele Orte | Zeltplatz, Wald, Parkplatz, Garten, Bauernhof, Festival, Pfadilager und mehr. |
| 🧪 3D-Simulator | Das Bergtal | Ein grosses Schweizer Bergtal mit Seen, Hütten, Wanderwegen und Aussichtspunkten. |
| 🧪 3D-Simulator | Kleine Erlebnisse | Lustige und überraschende Ereignisse passieren in der Welt von selbst. |
| 🧪 3D-Simulator | Ferienpark am See | Ein Campingplatz am See mit Leben am Tag und in der Nacht. |
| 🧪 3D-Simulator | Dein echter Ort | Wähle einen Ort in der Schweiz auf der Karte, mit echten Häusern in 3D. |
| 🧪 3D-Simulator | Dein Platz nachbauen | Stell Zelt, Zaun, Hecke und Auto hin, wie bei dir zu Hause. |
| 🧪 3D-Simulator | Aufstell-Planer | Schlägt vor, wo MoveEye am meisten sieht, und zeigt blinde Flecken. |
| 🧪 3D-Simulator | Besucher wie echt | Menschen, Tiere und Autos kommen zu ihren Zeiten und verhalten sich echt. |
| 🧪 3D-Simulator | Lebendige Figuren | Menschen und Tiere mit echten Gelenken, Kleidung und natürlichen Bewegungen. |
| 🧪 3D-Simulator | Wetter und Jahreszeiten | Regen, Nebel, Schnee, Wind, Tag und Nacht, Sommer und Winter. |
| 🧪 3D-Simulator | Echte Natur | Bäume, Gras, Vögel, Wege und Licht wie in der Wirklichkeit. |
| 🧪 3D-Simulator | Fahrzeuge | Autos, Lieferwagen, Wohnmobile und Töffs mit Licht in der Nacht. |
| 🧪 3D-Simulator | Kameras wie die echten | Kamera, Wärmebild und Kopf verhalten sich wie beim echten Gerät. |
| 🧪 3D-Simulator | Sensoren im Simulator | Bewegungsmelder, Mikrofon, LED, Akku und Zusatz-Bildschirm gibt es auch virtuell. |
| 🧪 3D-Simulator | Testläufe | Feste Testabläufe messen, wie gut MoveEye erkennt. |
| 🧪 3D-Simulator | KI-Trainingsbilder | Der Simulator macht Bilder, mit denen die KI besser lernt. |
| 🧪 3D-Simulator | Alarme nachspielen | Ein echter Alarm wird im Simulator in 3D nachgestellt. |
| 🧪 3D-Simulator | Erkunden mit dem Fahrzeug | Fahr mit dem kleinen Raupenfahrzeug durch die Welt. |
| 🧪 3D-Simulator | Frei erkunden als Person | Geh selbst als Wanderer durch die Welt, aus den Augen oder von hinten. |
| 🧪 3D-Simulator | Kopf im Simulator steuern | Dreh den Kopf mit Pfeilen; ein Laser zeigt, wohin er schaut. |
| 🧪 3D-Simulator | Übersichtskarte | Eine kleine Karte zeigt von oben, was MoveEye sieht. |
| 🧪 3D-Simulator | Zweites Gerät | Ein zweites MoveEye in derselben Welt testen. |
| 🧪 3D-Simulator | Handy im Simulator | Zeigt die echte MoveEye-Seite, wie sie auf einem Handy aussieht. |
| 🧪 3D-Simulator | Simulator im Browser | Der Simulator läuft auch im Browser, sogar auf dem Handy. |
| 🧪 3D-Simulator | Bedienung wie MoveEye | Menüs, Hilfe, Rundgang und Rückmeldung wie im echten MoveEye. |
| 🧪 3D-Simulator | Simulator in fünf Sprachen | Der Simulator spricht dieselben Sprachen wie MoveEye. |
| 🧪 3D-Simulator | Kinder-Modus | Grosse bunte Knöpfe und kurze Sätze für Kinder. |
| 🧪 3D-Simulator | Fernseher und Fenster | Als grosser Bildschirm für den Spieleabend; Fenster ordnen sich von selbst. |
| 🧪 3D-Simulator | Für jeden Rechner | Leichte Grafik für schwache Rechner, schöne Grafik für starke. |
| 🧪 3D-Simulator | Simulator aktualisiert sich | Neue Versionen kommen von selbst; danach zeigt er, was neu ist. |
| 🧪 3D-Simulator | Sichern und zurücksetzen | Sicherung und Werkseinstellungen auch im Simulator. |
| 🧪 3D-Simulator | Werkstatt im Simulator | Das echte Gehäuse am Gerät ansehen, drehen und zerlegen. |
| 🧪 3D-Simulator | Privatsphäre am Platz | Besucher meiden deinen privaten Platz, wie in echt. |
| 🧪 3D-Simulator | Wecker testen | Eine Person im Bett testet den Wecker von MoveEye. |
| 🧪 3D-Simulator | Simulator-Tagebuch | Jeder Besucher im Simulator wird mit Ankunft und Abgang notiert. |
| 🧪 3D-Simulator | Verbindung durch jede Firewall | Der Simulator findet einen Weg zu MoveEye, auch wenn der PC abgeschottet ist. |
| 🧪 3D-Simulator | MoveEye auf dem PC | Das echte MoveEye läuft auch auf einem PC neben dem Simulator. |
| 🧪 3D-Simulator | Mit Controller spielen | Game-Controller zum Steuern, zuteilen und testen. |
| 🧪 3D-Simulator | Störungen wie echt | Insekten, Spinnweben, Stromschwankungen und Geräusche stören die Kamera wie draussen. |
| 🧪 3D-Simulator | Schnellzugriff und Werkzeugleiste | Grosse Kacheln und eine Leiste für alles, was man oft braucht. |
| 🏔️ Spiele & Geschichten im Simulator | Unentdeckt ans Ziel | Schleich dich mit dem Handy an MoveEye vorbei, ohne entdeckt zu werden. |
| 🏔️ Spiele & Geschichten im Simulator | Wächter-Werkzeuge | Als Wächter hast du Licht, Sirene, Scan und Zoom, aber nur begrenzt Energie. |
| 🏔️ Spiele & Geschichten im Simulator | Auslöser-Spiel | Ein Mensch steuert die Kamera und drückt ab, die KI hilft auf Wunsch. |
| 🏔️ Spiele & Geschichten im Simulator | Mensch gegen KI | Dieselbe Runde einmal mit dir und einmal mit der KI als Wächter. |
| 🏔️ Spiele & Geschichten im Simulator | MoveEye als KI-Wächter | Spiel gegen das echte MoveEye und seine KI. |
| 🏔️ Spiele & Geschichten im Simulator | Online mit Freunden | Lade Freunde per Link ein, auch über das Internet. |
| 🏔️ Spiele & Geschichten im Simulator | Viele Spielarten | Fehlalarm-Jäger, Missionen, KI-Turm und neue Schleich-Werkzeuge. |
| 🏔️ Spiele & Geschichten im Simulator | Spieleabend-Turnier | Mehrere spielen nacheinander, mit Punkten, Stufen und Abzeichen. |
| 🏔️ Spiele & Geschichten im Simulator | «Entkomme der Kamera» | Versuch im Parcours, dem Kopf von MoveEye zu entwischen. |
| 🏔️ Spiele & Geschichten im Simulator | Spielbereich mit Geschichten | Ein eigener Startbildschirm mit Spielen und Geschichten zum Weiterspielen. |
| 🏔️ Spiele & Geschichten im Simulator | Die Karte des Grossvaters | Ein Abenteuer im Bergtal: folge der alten Karte und löse Rätsel. |
| 🏔️ Spiele & Geschichten im Simulator | Grossvater neu: Kapitel 1 und 2 | Das Abenteuer im neuen Spielmodus mit eigener Figur, Musik und Stimmen. |
| 🏔️ Spiele & Geschichten im Simulator | Maggie und der Bergkristall | Eine Geschichte für Kinder mit Hündin Maggie und lieben Tieren. |
| 🏔️ Spiele & Geschichten im Simulator | Zu zweit spielen | Beide Geschichten auch zu zweit, mit geteiltem Bildschirm und Teamrätseln. |
| 🏔️ Spiele & Geschichten im Simulator | Das Hospiz | Ein Grusel-Modus im Bergtal mit Rätseln, für Erwachsene. |
| 🏔️ Spiele & Geschichten im Simulator | Geheimnisse entdecken | Im Bergtal warten versteckte Überraschungen. |
| 🏔️ Spiele & Geschichten im Simulator | Roter Faden | Die Geschichten kennen sich, mit einem Abzeichen für beide. |
| 🏔️ Spiele & Geschichten im Simulator | Trailer | Kurze Kino-Trailer zu den Geschichten. |
| 🏔️ Spiele & Geschichten im Simulator | Vorführung | Maggie spielt sich selbst, du schaust im Browser zu wie einen Film. |
| 🏔️ Spiele & Geschichten im Simulator | Ton in den Spielen | Musik, Glockenspiel und echte Geräusche, nur in Spielen und Geschichten. |
| 🏔️ Spiele & Geschichten im Simulator | Spielen mit einem Tipp | Ein Spiel startet mit einem Tipp und wird mit Knöpfen im Browser gespielt. |
| 🏔️ Spiele & Geschichten im Simulator | Spiele machen MoveEye klüger | Was MoveEye im Spiel verpasst, wird zu Übungsbildern für die KI. |
| 🏔️ Spiele & Geschichten im Simulator | ✨ Grossvater im Browser | «Die Karte des Grossvaters» als eigene Seite, Kapitel 1 bis 6. |
| 🏔️ Spiele & Geschichten im Simulator | ✨ Roboter-Labor im Browser | Das Roboter-Labor öffnet direkt, ohne den ganzen Simulator. |
| 🎲 Spielecke | Spielecke | Browserspiele für Handy und PC, offline, auch für Gäste im WLAN. |
| 🎲 Spielecke | Spieleabend für Gäste | Gäste spielen im WLAN von MoveEye, du gibst die Spiele frei. |
| 🎲 Spielecke | Schach mit zwei Handys | Zwei Handys spielen Schach gegeneinander über MoveEye. |
| 🎲 Spielecke | Weitere Spiele nachladen | Abenteuer mit Angst, Heroine Dusk und HexGL zum Nachladen. |
| 🎲 Spielecke | Flight of the Amazon Queen | Das klassische Abenteuerspiel mit Sprachausgabe im Browser. |
| 🎲 Spielecke | 2048 | Zahlen schieben, bis 2048 entsteht. |
| 🎲 Spielecke | Schlange | Die Schlange frisst und wird länger. |
| 🎲 Spielecke | Minensuche | Felder aufdecken, keine Mine treffen. |
| 🎲 Spielecke | Sudoku | Zahlenrätsel in drei Stufen. |
| 🎲 Spielecke | Memory | Paare finden – allein oder zu zweit. |
| 🎲 Spielecke | Was nun? | Bilder-Rätsel: Was kommt als Nächstes? |
| 🎲 Spielecke | Hextris | Sechseck drehen, farbige Blöcke sammeln. |
| 🎲 Spielecke | Dino-Lauf | Der Dino springt über Kakteen. |
| 🎲 Spielecke | A Dark Room | Textabenteuer: Feuer machen, Dorf bauen. |
| 🎲 Spielecke | Verschollen im Bergtal | Ohne Erinnerung im Bergtal überleben. |
| 🎲 Spielecke | Gipfeltreffen | Zusammen vom Zeltplatz zur Hütte. |
| 🎲 Spielecke | Schach | Gegen den Computer oder zu zweit. |
| 🎲 Spielecke | Clumsy Bird | Vogel durch die Röhren flattern lassen. |
| 🎲 Spielecke | Tetris | Fallende Steine zu vollen Reihen legen. |
| 🎲 Spielecke | Astray | 3D-Labyrinth: Kugel zum Ausgang rollen. |
| 🎲 Spielecke | Racer | Autorennen im Retro-Stil. |
| 🎲 Spielecke | Breakout | Ball und Schläger: alle Ziegel abräumen. |
| 🎲 Spielecke | Pong | Der Klassiker – allein oder zu zweit. |
| 🎲 Spielecke | Kevlaschef · Snek | Äpfel fressen und länger werden. |
| 🎲 Spielecke | Kevlaschef · Traffic Dash | Mit Vollgas durch den Autobahnverkehr. |
| 🎲 Spielecke | Kevlaschef · Wobbly Truck & Motorrad | Monstertruck über Hügel: Saltos! |
| 🎲 Spielecke | Kevlaschef · Block Drop | Blöcke stapeln, Reihen abräumen. |
| 🎲 Spielecke | Kevlaschef · Brick Smash | Alle Steine zertrümmern – mit Power-ups. |
| 🎲 Spielecke | Kevlaschef · Space Rocks | Asteroiden zerschiessen, UFO meiden. |
| 🎲 Spielecke | Kevlaschef · Chicken Flap | Einem dicken Huhn über den Hof helfen. |
| 🎲 Spielecke | Kevlaschef · Merge It | Zahlen schieben und verbinden bis 2048. |
| 🎲 Spielecke | Kevlaschef · Boom Field | Alle Bomben finden, ohne dass es knallt. |
| 🎲 Spielecke | Kevlaschef · Sky Hop | Immer höher hüpfen, bis ins Weltall. |
| 🎲 Spielecke | Kevlaschef · Goofy Golf | Neun verrückte Minigolf-Bahnen. |
| 🎲 Spielecke | Kevlaschef · Bonk the Zombies | Zombies hauen – aber nie die Oma. |
| 🎲 Spielecke | Quantum · Orbit | Als Elektron zwischen Bahnen springen. |
| 🎲 Spielecke | Quantum · Tunnel | Durch Lücken fliegen oder tunneln. |
| 🎲 Spielecke | Quantum · Superposition | Zwei Spiegel-Schiffe zugleich steuern. |
| 🎲 Spielecke | Quantum · Entangled | Rätsel mit zwei verschränkten Teilchen. |
| 🎲 Spielecke | Quantum · Particle Collider | Zwei Teilchen im Ring kollidieren. |
| 🎲 Spielecke | Quantum · Breakout | Ziegel abräumen – mit doppeltem Ball. |
| 🎲 Spielecke | Quantum · Aim Trainer | Schrumpfende Ziele schnell treffen. |
| 🎲 Spielecke | Quantum · 2048 | 2048 mit Teilchen, bis zum Quantum. |
| 🎲 Spielecke | Quantum · Black Hole | Als Schwarzes Loch Kleineres schlucken. |
| 🎲 Spielecke | Quantum · Gravity Well | Sonde um Planeten ins Portal schleudern. |
| 🎲 Spielecke | Quantum · Blocks | Atom-Blöcke stapeln, Ketten auslösen. |
| 🎲 Spielecke | Quantum · Wormhole Snake | Schlange mit Wurmlöchern. |
| 🎲 Spielecke | Quantum · Schrodinger's Box | Hütchenspiel: Wo ist die Katze? |
| 🎲 Spielecke | Quantum · Asteroid Miner | Erze aus Asteroiden abbauen. |
| 🎲 Spielecke | Quantum · Dash | Im Takt die Schwerkraft umdrehen. |
| 🎲 Spielecke | Quantum · Stack | Gleitende Blöcke auf den Turm setzen. |
| 🎲 Spielecke | Quantum · Photon Mirrors | Ruhiges Rätsel mit Spiegeln und Laser. |
| 🎲 Spielecke | Quantum · Pong | Pong – manchmal wird der Ball zur Welle. |
| 🎲 Spielecke | Quantum · Clicker | Atom antippen, Generatoren kaufen. |
| 🎲 Spielecke | Quantum · Bridge Trainer | Blöcke im richtigen Moment setzen. |
| 🎲 Spielecke | Quantum · Rhythm | Kreise und Slider im Takt treffen. |
| 🎲 Spielecke | Quantum · Defense | Turmverteidigung gegen Antimaterie. |
| 🎲 Spielecke | Quantum · Mines | Minensuche mit überlagerten Feldern. |
| 🎲 Spielecke | Quantum · Neon Racer | Nachts durch Neon-Verkehr flitzen. |

## Anzahl pro Gruppe

- 🔎 Erkennung: 40
- 🛡️ Schutz & Alarm: 25
- 🔔 Mitteilungen: 22
- 🎯 Kopf & Kameras: 33
- 🔦 Licht, Ton & Stimme: 23
- 🔋 Strom & Akku: 19
- 🌡️ Sensoren & Wetter: 10
- 🎞️ Aufnahmen & Verlauf: 24
- 📱 Live-Bild & Bedienung: 30
- 📶 Netz & Verbindung: 16
- 🔒 Sicherheit & Datenschutz: 18
- 🗺️ Unterwegs & Karte: 17
- 🎒 Digitaler Rucksack: 15
- 💬 Hilfe & Blinki: 31
- ⚙️ Gerät, Updates & Bauen: 26
- 🧪 3D-Simulator: 41
- 🏔️ Spiele & Geschichten im Simulator: 24
- 🎲 Spielecke: 59
