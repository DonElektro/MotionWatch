#@ MoveEye – Teil 639zzzzea: Gästeseite in zwei Versionen (Besitzer 13.12.2026) – /info/ zeigt ab Werk die neue Seite (v2, Teil 620a), die bisherige (v1, Teil 620) über einen kleinen Umschalter; Sprachen der v2 (de, fr, it, rm, en); Abstimmung «Welche Version gefällt dir besser?» mit freiwilligem Kommentar; Ergebnis und Standard-Version nur für den Administrator (Werkzeuge → Produktseite für Gäste). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: homepage, programm
#@ Einstieg: _if_639zzzzea() (INFO_FILTERS, 620: Wörterbuch + Umschalter + Abstimmung in beide Seiten), _if_v2_breit() (INFO_FILTERS: v2 breit), _639zzzzea_routes() (ROUTE_HOOKS:
#@    /info/vote (POST, öffentlich wie /info/), /api/info_versionen (GET/POST, nur Administrator)), _pf_639zzzzea() (PAGE_FILTERS: Karte in
#@    Werkzeuge → «Produktseite für Gäste»), gv_add(), gv_state(), INFO2_TX (Deutsch → fr, it, rm, en), INFO2_I18N_JS, GV_JS
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/gaesteseite_v2_test.py, produktseite_abstimmung_selftest
#@ Entscheide: Beide Gästeseiten parallel, ab Werk v2, v1 über den Umschalter; Abstimmung mit freiwilligem Kommentar, nie IP oder Namen
#@    speichern (nur Zeit, Wahl, Kommentar), Ergebnis nur für den Administrator; später nur noch eine Seite – jetzt nichts entfernen
#@    (Besitzer 13.12.2026); breite Bildschirme (iPad, PC) nutzen die Breite, Karten als Raster, Handy wie bisher (Besitzer 13.12.2026, 4.85.1)
# ----------------------------------------------------------------------------
# Wunsch des Besitzers (13.12.2026): «Ich möchte anfangs beide parallel laufen lassen können, um ein paar Leute zu fragen,
# welche das besser ist. Später wird es dann nur noch eine geben.»
#   * Welche Seite /info/ zeigt: info_ver() in Teil 620 – «?v=1» / «?v=2», sonst CFG["info_standard"] (ab Werk 2).
#   * Die Bilder: v2 hat die neuen Bilder des Besitzers fest als Beispiele (620a); eigene Fotos je Version getrennt
#     (produktseite/ und produktseite_v2/, Teil 639zzzze).
#   * Sprachen der v2: die Seite ist deutsch; INFO2_I18N_JS ersetzt Texte, Bild-Texte (alt, aria-label, title, placeholder) und die
#     Titel der Fenster nach dem Wörterbuch INFO2_TX (Schlüssel = der deutsche Text). Wo die bisherige Seite (v1) denselben Inhalt schon
#     übersetzt hat, steht hier ihre Übersetzung (fr, it, en); «Alle Funktionen» kommt fünfsprachig aus v1 (620a). Wahl und Erkennung
#     wie v1 (localStorage «mw-lang», sonst Sprache des Browsers); anders als v1 auch Rätoromanisch.
#   * Abstimmung (beide Seiten, unten): v1 / v2 + freiwilliger Kommentar (höchstens 500 Zeichen). Gespeichert in
#     DATA_DIR/gaesteseite/stimmen.json nur {t, v, c} – nie IP, Name oder Sprache. Gegen Fluten: eine Stimme pro Gerät (4.86.1; ändern mit ihrem «t», höchstens 10 × pro Stunde) und
#     Stunde (Schlüssel = Prüfsumme der IP mit einem Zufallswert pro Programmlauf, nur im Speicher) und 60 pro Stunde insgesamt,
#     höchstens 2000 Einträge. Öffentlich gibt es kein Ergebnis; der Administrator sieht Zähler und Kommentare und kann löschen.
#   * Öffentlich nie: Standort / GPS, Live-Kamera, ob jemand im Camp ist, Alarm-Details (die Seiten zeigen nur Beispiele).
# Programmtext in der ZIP (Muster 639zzzze): ohne ZIP fehlt der Teil einfach (/info/ zeigt dann ohnehin nur v1, Teil 620).
# ----------------------------------------------------------------------------



APPKEY_DENY_PATHS.update({"/api/info_versionen"})          # the result of the vote and the standard: only the administrator
LOCK_DENY_PATHS.add("/api/info_versionen")                  # (outside the literal: also without the ZIP)

GV_PY = r'''
import hashlib

GV_MAX, GV_COMMENT_MAX, GV_RATE_ONE, GV_RATE_ALL = 2000, 500, 1, 60    # entries, characters, per device / all per hour
GV_RATE_CHG = 10                    # 4.86.1: changes of the own vote per device and hour (owner: one vote per device, changeable)
_GV_LOCK = threading.Lock()
_GV_RATE = {}                                                  # hash of the IP (+ salt of this run) -> times; only in memory
_GV_SALT = os.urandom(16)
_GV_TXC = {}

# ---- the dictionary of the guest page v2: German text of the page -> (français, italiano, rumantsch, English) ----------------
INFO2_TX = {
    "MoveEye – Infoseite für Gäste": ("MoveEye – page d'info pour les invités", "MoveEye – pagina informativa per gli ospiti", "MoveEye – pagina d'infurmaziun per giasts", "MoveEye – info page for guests"),
    "· Gäste": ("· Invités", "· Ospiti", "· Giasts", "· Guests"),
    "Bewegungen ein- oder ausschalten": ("Activer ou désactiver les animations", "Attivare o disattivare le animazioni", "Activar u deactivar las animaziuns", "Switch the animations on or off"),
    "Bewegung aus": ("Sans animations", "Senza animazioni", "Animaziuns ora", "Motion off"),
    "Willkommen im Camp": ("Bienvenue au camp", "Benvenuti al campeggio", "Bainvegni en il camp", "Welcome to the camp"),
    "Hier wacht": ("Ici veille", "Qui veglia", "Qua veglia", "On watch here:"),
    "Die kleine Kamera hier passt nachts auf das Camp auf – vor allem auf neugierige Tiere.": ("La petite caméra veille la nuit sur le camp – surtout sur les animaux curieux.", "La piccola telecamera di notte sorveglia il campeggio – soprattutto gli animali curiosi.", "La pitschna camera qua surveglia la notg il camp – surtut ils animals curius.", "This little camera watches over the camp at night – mostly over curious animals."),
    "● NACHTSICHT · IR": ("● VISION NOCTURNE · IR", "● VISIONE NOTTURNA · IR", "● VISTA DA NOTG · IR", "● NIGHT VISION · IR"),
    "👆 Tipp in die Nacht – aufs Zelt, ins Feuer, auf die Tiere": ("👆 Touche la nuit – la tente, le feu, les animaux", "👆 Tocca la notte – la tenda, il fuoco, gli animali", "👆 Tutga la notg – la tenda, il fieu, ils animals", "👆 Tap the night – the tent, the fire, the animals"),
    "Schön, dass du da bist!": ("Content que tu sois là !", "Che bello che tu sia qui!", "Bel che ti es qua!", "Nice to have you here!"),
    "Schau dich ruhig um – und tipp auf alles, was dich interessiert.": ("Regarde tranquillement – et touche tout ce qui t'intéresse.", "Guardati pure intorno – e tocca tutto ciò che ti interessa.", "Guarda pir enturn – e tutga tut quai che t'interessa.", "Have a look around – and tap anything that interests you."),
    "Was ist MoveEye?": ("Qu'est-ce que MoveEye ?", "Che cos'è MoveEye?", "Tge è MoveEye?", "What is MoveEye?"),
    "Ein Auge für die Nacht.": ("Un œil pour la nuit.", "Un occhio per la notte.", "In egl per la notg.", "An eye for the night."),
    "MoveEye steht neben dem Zelt. Bewegt sich etwas, dreht es den Kopf dorthin und schaut genau hin. Ist es ein Fuchs? Ein Reh? Dann meldet es sich leise auf dem Handy.": ("MoveEye se tient à côté de la tente. Si quelque chose bouge, il tourne la tête dans cette direction et regarde de près. Un renard ? Un chevreuil ? Alors il le signale discrètement sur le téléphone.", "MoveEye sta accanto alla tenda. Se qualcosa si muove, gira la testa in quella direzione e guarda da vicino. È una volpe? Un capriolo? Allora lo segnala piano sul telefono.", "MoveEye stat sper la tenda. Sch'insatge sa mova, volva el il chau en quella direcziun e guarda precis. Èsi ina vulp? In chavriel? Lura annunzia el quai quietamain sin il telefonin.", "MoveEye stands next to the tent. When something moves, it turns its head there and takes a close look. Is it a fox? A deer? Then it quietly lets the phone know."),
    "Kamerabild am Tag: Bergweg auf einem Grat mit Felsen und Tannen": ("Image de jour : un sentier de montagne sur une crête avec rochers et sapins", "Immagine di giorno: un sentiero di montagna su una cresta con rocce e abeti", "Maletg da la camera di: senda da muntogna sin ina creista cun crappa e pigns", "Camera picture by day: a mountain path on a ridge with rocks and fir trees"),
    "Infrarot-Bild in der Nacht: derselbe Grat, vom Infrarot-Licht beleuchtet": ("Image infrarouge de nuit : la même crête, éclairée par la lumière infrarouge", "Immagine infrarossa di notte: la stessa cresta, illuminata dalla luce infrarossa", "Maletg infracotschen la notg: la medema creista, illuminada da la glisch infracotschna", "Infrared picture at night: the same ridge, lit by the infrared light"),
    "Jetzt: derselbe Grat, der Rucksack ist weg – die Stelle ist markiert": ("Maintenant : la même crête, le sac à dos a disparu – l'endroit est marqué", "Adesso: la stessa cresta, lo zaino è sparito – il punto è segnato", "Ussa: la medema creista, il satgados è davent – il lieu è marcà", "Now: the same ridge, the backpack is gone – the spot is marked"),
    "Damals: derselbe Grat, ein Rucksack liegt im Gras": ("Avant : la même crête, un sac à dos est posé dans l'herbe", "Prima: la stessa cresta, uno zaino è nell'erba", "Avant: la medema creista, in satgados giascha en l'erva", "Then: the same ridge, a backpack lies in the grass"),
    "← ziehen →": ("← glisser →", "← trascina →", "← tirar →", "← drag →"),
    "Schieber damals / jetzt": ("Curseur avant / maintenant", "Cursore prima / adesso", "Cursur avant / ussa", "Slider then / now"),
    "weg: Rucksack": ("disparu : sac à dos", "sparito: zaino", "davent: satgados", "gone: backpack"),
    "damals · gestern 18:40": ("avant · hier 18:40", "prima · ieri 18:40", "avant · ier 18:40", "then · yesterday 18:40"),
    "jetzt · 13:02": ("maintenant · 13:02", "adesso · 13:02", "ussa · 13:02", "now · 13:02"),
    "Reh · 88 %": ("chevreuil · 88 %", "capriolo · 88 %", "chavriel · 88 %", "deer · 88 %"),
    "Reh · 93 % · 6 m": ("chevreuil · 93 % · 6 m", "capriolo · 93 % · 6 m", "chavriel · 93 % · 6 m", "deer · 93 % · 6 m"),
    "TAG · FARBE": ("JOUR · COULEUR", "GIORNO · COLORE", "DI · COLUR", "DAY · COLOUR"),
    "Bild wählen": ("Choisir l'image", "Scegli l'immagine", "Tscherner il maletg", "Choose the picture"),
    "☀ Tag": ("☀ Jour", "☀ Giorno", "☀ Di", "☀ Day"),
    "☾ Nacht": ("☾ Nuit", "☾ Notte", "☾ Notg", "☾ Night"),
    "⏪ Zeitfenster": ("⏪ Avant / maintenant", "⏪ Prima / adesso", "⏪ Avant / ussa", "⏪ Then / now"),
    "Vorschau mit neuen Bildern: am Tag in Farbe, nachts mit Infrarot, und das Zeitfenster zeigt dieselbe Stelle damals und jetzt.": ("Aperçu avec de nouvelles images : de jour en couleur, de nuit en infrarouge, et la fenêtre avant / maintenant montre le même endroit avant et maintenant.", "Anteprima con nuove immagini: di giorno a colori, di notte all'infrarosso, e la finestra prima / adesso mostra lo stesso punto prima e adesso.", "Prevista cun novs maletgs: di en colur, la notg cun infracotschen, e la fanestra avant / ussa mussa il medem lieu avant ed ussa.", "Preview with new pictures: in colour by day, with infrared at night, and then / now shows the same spot then and now."),
    "Eine Nacht mit MoveEye": ("Une nuit avec MoveEye", "Una notte con MoveEye", "Ina notg cun MoveEye", "A night with MoveEye"),
    "Was MoveEye nachts erlebt.": ("Ce que MoveEye vit la nuit.", "Cosa vive MoveEye di notte.", "Tge che MoveEye fa tras la notg.", "What MoveEye sees at night."),
    "Gute Nacht": ("Bonne nuit", "Buona notte", "Buna notg", "Good night"),
    "Alle sind im Zelt. MoveEye wird scharf geschaltet und beginnt aufzupassen.": ("Tout le monde est sous la tente. MoveEye est activé et commence à veiller.", "Sono tutti in tenda. MoveEye viene attivato e inizia a sorvegliare.", "Tuts èn en la tenda. MoveEye vegn activà e cumenza a survegliar.", "Everyone is in the tent. MoveEye is armed and starts keeping watch."),
    "Ein Fuchs schnuppert": ("Un renard renifle", "Una volpe annusa", "Ina vulp nufla", "A fox sniffs around"),
    "Er sucht nach Essensresten. MoveEye folgt ihm mit dem Kopf und schickt ein Bild – ganz leise, niemand wird geweckt.": ("Il cherche des restes de repas. MoveEye le suit de la tête et envoie une image – tout doucement, personne n'est réveillé.", "Cerca avanzi di cibo. MoveEye lo segue con la testa e manda una foto – piano piano, nessuno viene svegliato.", "Ella tschertga restanzas da mangiar. MoveEye la suonda cun il chau e trametta in maletg – fitg quietamain, nagin na vegn dasdà.", "It is looking for food scraps. MoveEye follows it with its head and sends a picture – very quietly, nobody is woken up."),
    "Ein Reh im Morgengrauen": ("Un chevreuil à l'aube", "Un capriolo all'alba", "In chavriel a l'alva", "A deer at dawn"),
    "Das schönste Bild der Nacht landet im Tier-Tagebuch.": ("La plus belle image de la nuit arrive dans le journal des animaux.", "La foto più bella della notte finisce nel diario degli animali.", "Il pli bel maletg da la notg arriva en il diari dals animals.", "The best picture of the night goes into the animal diary."),
    "Guten Morgen!": ("Bonjour !", "Buongiorno!", "Bun di!", "Good morning!"),
    "Beim Frühstück zeigt der Nachtbericht, wer da war: ein Fuchs um 02:14 und ein Reh um 05:40.": ("Au petit-déjeuner, le rapport de nuit montre qui est passé : un renard à 02:14 et un chevreuil à 05:40.", "A colazione il rapporto notturno mostra chi è passato: una volpe alle 02:14 e un capriolo alle 05:40.", "Tar l'ensolver mussa il rapport da la notg tgi ch'è stà qua: ina vulp a las 02:14 ed in chavriel a las 05:40.", "At breakfast the night report shows who came by: a fox at 02:14 and a deer at 05:40."),
    "Entdecken": ("Découvrir", "Scoprire", "Scuvrir", "Discover"),
    "Neugierig geworden?": ("Curieux ?", "Ti abbiamo incuriosito?", "Daventà curius?", "Curious?"),
    "Hier steckt alles drin, was MoveEye kann. Wisch zur Seite und tipp auf eine Karte für mehr.": ("Ici, tu trouves tout ce que MoveEye sait faire. Fais glisser sur le côté et touche une carte pour en savoir plus.", "Qui c'è tutto quello che sa fare MoveEye. Scorri di lato e tocca una scheda per saperne di più.", "Qua è tut cuntegnì, tge che MoveEye sa far. Stritga da la vart e tutga ina carta per dapli.", "Everything MoveEye can do is in here. Swipe sideways and tap a card for more."),
    "Highlights": ("Points forts", "Punti forti", "Puncts culminants", "Highlights"),
    "6 Karten": ("6 cartes", "6 schede", "6 cartas", "6 cards"),
    "KI erkennt, wer kommt": ("L'IA reconnaît qui arrive", "L'IA riconosce chi arriva", "L'IA renconuscha tgi che vegn", "AI knows who is coming"),
    "KI auf dem Gerät · Filter für Regen, Wind, Schatten": ("IA sur l'appareil · filtres pluie, vent, ombres", "IA sull'apparecchio · filtri per pioggia, vento, ombre", "IA sin l'apparat · filters per plievgia, vent, sumbriva", "AI on the device · filters for rain, wind, shadows"),
    "Mehr erfahren →": ("En savoir plus →", "Scopri di più →", "Savair dapli →", "Learn more →"),
    "Sieht auch in der Nacht": ("Voit aussi la nuit", "Vede anche di notte", "Vesa er la notg", "Sees at night too"),
    "Wärmebild 80 × 62 · Infrarot 850 nm": ("Thermique 80 × 62 · infrarouge 850 nm", "Termocamera 80 × 62 · infrarosso 850 nm", "Maletg termic 80 × 62 · infracotschen 850 nm", "Thermal 80 × 62 · infrared 850 nm"),
    "Schaut sich um": ("Regarde autour", "Si guarda intorno", "Guarda enturn", "Looks around"),
    "Schwenken 270° (±135°) · Neigen ±60° · Verfolgen · Umgebung absuchen": ("Rotation 270° (±135°) · inclinaison ±60° · suivi · balayage", "Rotazione 270° (±135°) · inclinazione ±60° · inseguimento · perlustrazione", "Volver 270° (±135°) · sbassar ±60° · persequitar · tschertgar enturn", "Pan 270° (±135°) · tilt ±60° · tracking · area scan"),
    "Alarm, wie du ihn willst": ("L'alarme comme tu veux", "L'allarme come vuoi tu", "Alarm sco che ti vuls", "Alarms your way"),
    "Push · Sirene · Licht · Gegensprechen": ("Push · sirène · lumière · interphone", "Push · sirena · luce · interfono", "Push · sirena · glisch · discurrer ensemen", "Push · siren · light · two-way audio"),
    "Tier-Tagebuch": ("Journal des animaux", "Diario degli animali", "Diari dals animals", "Animal diary"),
    "Nachtbericht · Videos mit Vorlauf · Zeitraffer": ("Rapport de nuit · vidéos avec pré-enregistrement · accéléré", "Rapporto notturno · video con pre-registrazione · timelapse", "Rapport da la notg · videos cun pre-registraziun · accelerà", "Night report · videos with pre-roll · time-lapse"),
    "Deine Bilder bleiben bei dir": ("Tes images restent chez toi", "Le tue immagini restano tue", "Tes maletgs restan tar tai", "Your pictures stay with you"),
    "Privatsphäre-Zonen · Gast-Zugang · Passwort": ("Zones privées · accès invité · mot de passe", "Zone private · accesso ospiti · password", "Zonas da privatsfera · access per giasts · pled-clav", "Privacy zones · guest access · password"),
    "Ausstattung": ("Équipement", "Dotazione", "Equipament", "Equipment"),
    "8 Karten": ("8 cartes", "8 schede", "8 cartas", "8 cards"),
    "Abschreckung": ("Dissuasion", "Deterrenza", "Dissuasiun", "Deterrence"),
    "Licht, Sirene oder eine Ansage über den Lautsprecher vertreiben ungebetene Gäste.": ("Lumière, sirène ou une annonce par le haut-parleur chassent les intrus.", "Luce, sirena o un annuncio dall'altoparlante allontanano gli ospiti indesiderati.", "Glisch, sirena u in avis tras il autpledader stgatschan giasts nanvidads.", "Light, siren or an announcement through the speaker drive off unwanted guests."),
    "Sensoren": ("Capteurs", "Sensori", "Sensurs", "Sensors"),
    "Temperatur und Luftfeuchte im Blick, mit Warnung, wenn ein Sturm aufzieht.": ("Température et humidité à l'œil, avec alerte quand une tempête approche.", "Temperatura e umidità sotto controllo, con avviso quando arriva una tempesta.", "Temperatura ed umiditad da l'aria en egl, cun avertiment, sch'ina tempesta s'avischina.", "Temperature and humidity in view, with a warning when a storm is coming."),
    "Akku und autark": ("Accu et autonomie", "Batteria e autonomia", "Accu ed autonom", "Battery and off-grid"),
    "Eingebauter Akku mit Restlaufzeit und Stromsparmodus, auf Wunsch mit Solar-Ladung.": ("Accu intégré avec autonomie restante et mode économie, recharge solaire sur demande.", "Batteria integrata con autonomia residua e modalità risparmio, ricarica solare su richiesta.", "Accu integrà cun durada restanta e modus da spargnar current, sin giavisch cun chargiar solar.", "Built-in battery with remaining run time and power-saving mode, solar charging on request."),
    "Farb-LED und Tasten": ("LED de couleur et touches", "LED colorato e tasti", "LED colurà e tastas", "Colour LED and buttons"),
    "Die LED oben auf dem Kopf zeigt den Zustand: grün, orange oder rot. Zwei Tasten schalten den Schutz und quittieren einen Alarm.": ("La LED sur la tête montre l'état : vert, orange ou rouge. Deux touches activent la protection et acquittent une alarme.", "Il LED in cima alla testa mostra lo stato: verde, arancione o rosso. Due tasti attivano la protezione e confermano un allarme.", "Il LED sisum il chau mussa il stadi: verd, oransch u cotschen. Duas tastas activeschan la protecziun e confermeschan in alarm.", "The LED on top of the head shows the state: green, orange or red. Two buttons switch the protection and acknowledge an alarm."),
    "Handy, Tablet und PC": ("Téléphone, tablette et PC", "Telefono, tablet e PC", "Telefonin, tablet e PC", "Phone, tablet and PC"),
    "Bedienen im Browser, ohne App. Von unterwegs geht es über einen sicheren Fernzugriff.": ("Commande dans le navigateur, sans appli. En déplacement via un accès à distance sécurisé.", "Si usa nel browser, senza app. Fuori casa con un accesso remoto sicuro.", "Manar en il navigatur, senza app. Sin viadi va quai cun in access a distanza segir.", "Control it in the browser, without an app. On the go through secure remote access."),
    "Hilfe per QR-Code": ("Aide par code QR", "Aiuto con codice QR", "Agid cun code QR", "Help by QR code"),
    "Klemmt etwas, zeigt MoveEye einen QR-Code. Scannen, und die passende Hilfe öffnet sich auf dem Handy.": ("Si quelque chose coince, MoveEye affiche un code QR. Tu le scannes et la bonne aide s'ouvre sur ton téléphone.", "Se qualcosa si blocca, MoveEye mostra un codice QR. Lo scansioni e sul telefono si apre l'aiuto giusto.", "Sch'insatge na funcziuna betg, mussa MoveEye in code QR. Scannar, e l'agid adattà s'avra sin il telefonin.", "If something gets stuck, MoveEye shows a QR code. Scan it and the right help opens on your phone."),
    "Auch ohne Internet": ("Même sans internet", "Anche senza internet", "Er senza internet", "Works without internet"),
    "Eigenes WLAN, kein Konto. Mit LTE kommt der Alarm auch per SMS.": ("Wi-Fi propre, sans compte. Avec la LTE, l'alarme arrive aussi par SMS.", "Wi-Fi propria, nessun account. Con LTE l'allarme arriva anche via SMS.", "Agen WLAN, nagin conto. Cun LTE arriva l'alarm er per SMS.", "Own Wi-Fi, no account. With LTE the alarm also comes by text message."),
    "5 Sprachen": ("5 langues", "5 lingue", "5 linguas", "5 languages"),
    "Deutsch, Französisch, Italienisch, Rätoromanisch und Englisch.": ("Allemand, français, italien, romanche et anglais.", "Tedesco, francese, italiano, romancio e inglese.", "Tudestg, franzos, talian, rumantsch ed englais.", "German, French, Italian, Romansh and English."),
    "Extras": ("Extras", "Extra", "Extras", "Extras"),
    "4 Karten": ("4 cartes", "4 schede", "4 cartas", "4 cards"),
    "Dein Zuhause digital nachbauen – und MoveEye richtig platzieren": ("Reconstruis ta maison en numérique – et place MoveEye au bon endroit", "Ricostruisci casa tua in digitale – e posiziona MoveEye nel punto giusto", "Reconstruir tia chasa digitalmain – e plazzar MoveEye endretg", "Rebuild your home digitally – and place MoveEye just right"),
    "Mit dem 3D-Simulator auf dem PC baust du dein Zuhause, deinen Garten oder deinen …": ("Avec le simulateur 3D sur ton PC, tu reconstruis ta maison, ton jardin ou ton …", "Con il simulatore 3D sul PC ricostruisci casa, giardino o …", "Cun il simulatur 3D sin il PC construeschas ti tia chasa, tes iert u tes …", "With the 3D simulator on your PC you rebuild your home, garden or …"),
    "Ein zweites Auge für den Überblick": ("Un deuxième œil pour la vue d'ensemble", "Un secondo occhio per la visione d'insieme", "In segund egl per la survista", "A second eye for the overview"),
    "Eine Weitwinkel-Kamera behält den ganzen Platz im Blick. Sieht sie eine Bewegung, dreht …": ("Une caméra grand angle garde tout l'emplacement à l'œil. Si elle voit un mouvement, …", "Una telecamera grandangolare tiene d'occhio tutto il posto. Se vede un movimento, …", "Ina camera grondangul tegna l'entir plaz en egl. Sch'ella vesa in moviment, …", "A wide-angle camera keeps the whole place in view. When it sees movement, …"),
    "Ein Blick in die App": ("Un coup d'œil à l'app", "Uno sguardo all'app", "In sguard en l'app", "A look at the app"),
    "Auf Handy und PC, im Browser – keine App nötig": ("Sur téléphone et PC, dans le navigateur – sans appli", "Su telefono e PC, nel browser – nessuna app", "Sin telefonin e PC, en il navigatur – nagina app necessaria", "On phone and PC, in the browser – no app needed"),
    "Für wen?": ("Pour qui ?", "Per chi?", "Per tgi?", "Who is it for?"),
    "Überall, wo nachts niemand hinschaut": ("Partout où personne ne regarde la nuit", "Ovunque nessuno guardi di notte", "Dapertut, nua che nagin na guarda la notg", "Wherever nobody looks at night"),
    "Für Technikfans": ("Pour les fans de technique", "Per gli appassionati di tecnica", "Per amaturs da la tecnica", "For tech fans"),
    "2 Karten": ("2 cartes", "2 schede", "2 cartas", "2 cards"),
    "Technik für Neugierige": ("La technique pour les curieux", "Tecnica per curiosi", "Tecnica per curius", "Tech for the curious"),
    "Rechner, Kameras, Wärmebild, Schwenkkopf, Licht, Strom und mehr.": ("Ordinateur, caméras, caméra thermique, tête orientable, lumière, courant et plus.", "Computer, telecamere, termocamera, testa orientabile, luce, corrente e altro.", "Computer, cameras, maletg termic, chau movibel, glisch, current e dapli.", "Computer, cameras, thermal camera, pan-tilt head, light, power and more."),
    "Daten ansehen →": ("Voir les données →", "Vedi i dati →", "Guardar las datas →", "See the data →"),
    "Alle 473 Funktionen": ("Les 473 fonctions", "Tutte le 473 funzioni", "Tut las 473 funcziuns", "All 473 features"),
    "Alles, was MoveEye heute schon kann – 32 davon neu. Mit Suche.": ("Tout ce que MoveEye sait déjà faire – dont 32 nouveautés. Avec recherche.", "Tutto quello che MoveEye sa già fare – 32 novità. Con ricerca.", "Tut quai che MoveEye sa gia far oz – 32 da quellas novas. Cun tschertga.", "Everything MoveEye can already do – 32 of them new. With search."),
    "Liste öffnen →": ("Ouvrir la liste →", "Apri la lista →", "Avrir la glista →", "Open the list →"),
    "Werde ich gefilmt?": ("Suis-je filmé ?", "Vengo filmato?", "Vegn jau filmà?", "Am I being filmed?"),
    "5 kurze Antworten – zum Aufklappen": ("5 réponses courtes – à déplier", "5 risposte brevi – da aprire", "5 respostas curtas – per avrir", "5 short answers – tap to open"),
    "MoveEye schaut aufs Camp – und manchmal auch auf dich. Hier steht, was dann passiert.": ("MoveEye regarde le camp – et parfois aussi toi. Voici ce qui se passe alors.", "MoveEye guarda il campeggio – e a volte anche te. Qui trovi cosa succede allora.", "MoveEye guarda sin il camp – e mintgatant er sin tai. Qua stat tge che capita lura.", "MoveEye watches the camp – and sometimes you too. Here is what happens then."),
    "Nimmt mich die Kamera auf?": ("La caméra m'enregistre-t-elle ?", "La telecamera mi registra?", "Ma registrescha la camera?", "Does the camera record me?"),
    "Wenn sich etwas bewegt, kann MoveEye ein Bild oder ein kurzes Video machen. Das kann auch passieren, wenn du vorbeigehst.": ("Si quelque chose bouge, MoveEye peut prendre une image ou une courte vidéo. Cela peut aussi arriver quand tu passes.", "Se qualcosa si muove, MoveEye può fare una foto o un breve video. Può succedere anche quando passi tu.", "Sch'insatge sa mova, po MoveEye far in maletg u in curt video. Quai po er capitar, sche ti passas speravia.", "When something moves, MoveEye can take a picture or a short video. That can also happen when you walk past."),
    "Wer sieht die Bilder?": ("Qui voit les images ?", "Chi vede le immagini?", "Tgi vesa ils maletgs?", "Who sees the pictures?"),
    "Nur die Person, der dieses MoveEye gehört. Die Bilder werden nicht in eine Cloud geladen und nicht veröffentlicht.": ("Seulement la personne à qui appartient ce MoveEye. Les images ne sont pas chargées dans un cloud ni publiées.", "Solo la persona a cui appartiene questo MoveEye. Le immagini non vengono caricate in un cloud né pubblicate.", "Mo la persuna a la quala quest MoveEye appartegna. Ils maletgs na vegnan ni chargiads en in cloud ni publitgads.", "Only the person this MoveEye belongs to. The pictures are not uploaded to a cloud and not published."),
    "Wie lange bleiben sie gespeichert?": ("Combien de temps restent-elles enregistrées ?", "Per quanto tempo restano salvate?", "Quant ditg restan els memorisads?", "How long are they kept?"),
    "Die Aufnahmen bleiben auf dem Gerät. Wenn der Speicher voll ist, werden die ältesten automatisch gelöscht.": ("Les enregistrements restent sur l'appareil. Quand la mémoire est pleine, les plus anciens sont effacés automatiquement.", "Le registrazioni restano sull'apparecchio. Quando la memoria è piena, le più vecchie vengono cancellate automaticamente.", "Las registraziuns restan sin l'apparat. Cur che la memoria è plaina, vegnan las pli veglias stizzadas automaticamain.", "The recordings stay on the device. When the memory is full, the oldest are deleted automatically."),
    "Kann man Bereiche ausblenden?": ("Peut-on masquer des zones ?", "Si possono nascondere delle zone?", "Pon ins zuppentar secturs?", "Can areas be hidden?"),
    "Ja. Bereiche wie ein Nachbarzelt oder ein Weg können schwarz abgedeckt werden. Dort sieht MoveEye nichts.": ("Oui. Des zones comme une tente voisine ou un chemin peuvent être masquées en noir. MoveEye n'y voit rien.", "Sì. Zone come una tenda vicina o un sentiero possono essere oscurate. Lì MoveEye non vede niente.", "Gea. Secturs sco ina tenda vischina u ina via pon vegnir cuvrids cun nair. Là na vesa MoveEye nagut.", "Yes. Areas like a neighbouring tent or a path can be blacked out. MoveEye sees nothing there."),
    "Ich möchte nicht drauf sein.": ("Je ne veux pas être dessus.", "Non voglio esserci.", "Jau na vi betg esser sin il maletg.", "I don't want to be in it."),
    "Kein Problem! Sag es einfach den Leuten hier im Camp. Sie können Aufnahmen löschen oder die Kamera wegdrehen.": ("Pas de problème ! Dis-le simplement aux gens d'ici au camp. Ils peuvent effacer des enregistrements ou tourner la caméra ailleurs.", "Nessun problema! Dillo semplicemente alle persone qui al campeggio. Possono cancellare le registrazioni o girare la telecamera.", "Nagin problem! Di quai simplamain a la glieud qua en il camp. Els pon stizzar registraziuns u volver davent la camera.", "No problem! Just tell the people here at the camp. They can delete recordings or turn the camera away."),
    "Danke fürs Vorbeischauen – gute Nacht! 🌙": ("Merci de ta visite – bonne nuit ! 🌙", "Grazie della visita – buona notte! 🌙", "Grazia per la visita – buna notg! 🌙", "Thanks for stopping by – good night! 🌙"),
    "Pakete, Preise und Anfrage →": ("Formules, prix et demande →", "Pacchetti, prezzi e richiesta →", "Pachets, pretschs e dumonda →", "Packages, prices and enquiry →"),
    "MoveEye · gebaut und geprüft in der Schweiz": ("MoveEye · construit et testé en Suisse", "MoveEye · costruito e testato in Svizzera", "MoveEye · construì e controllà en Svizra", "MoveEye · built and tested in Switzerland"),
    "Diese Seite sammelt nichts über dich – ausser dem, was du freiwillig bei der Abstimmung angibst (ohne Name, ohne IP).": ("Cette page ne collecte rien sur toi – sauf ce que tu indiques librement lors du vote (sans nom, sans IP).", "Questa pagina non raccoglie niente su di te – tranne ciò che indichi liberamente nella votazione (senza nome, senza IP).", "Questa pagina na rimna nagut davart tai – auter che quai che ti indicheschas voluntarmain tar la votaziun (senza num, senza IP).", "This page collects nothing about you – except what you choose to give in the vote (no name, no IP)."),
    "Schliessen": ("Fermer", "Chiudi", "Serrar", "Close"),
    "Person, Fuchs, Reh, Hund oder Auto. Die künstliche Intelligenz läuft direkt auf dem Gerät und unterscheidet echte Besucher von Wind, Regen und Schatten.": ("Personne, renard, chevreuil, chien ou voiture. L'IA tourne directement sur l'appareil et distingue les vrais visiteurs du vent, de la pluie et des ombres.", "Persona, volpe, capriolo, cane o auto. L'IA gira direttamente sull'apparecchio e distingue i veri visitatori da vento, pioggia e ombre.", "Persuna, vulp, chavriel, chaun u auto. L'intelligenza artifiziala lavura directamain sin l'apparat e distingua visitaders vers da vent, plievgia e sumbriva.", "Person, fox, deer, dog or car. The AI runs on the device itself and tells real visitors apart from wind, rain and shadows."),
    "KI auf dem Gerät": ("IA sur l'appareil", "IA sull'apparecchio", "IA sin l'apparat", "AI on the device"),
    "Filter für Regen, Wind, Schatten": ("Filtres pluie, vent, ombres", "Filtri per pioggia, vento, ombre", "Filters per plievgia, vent, sumbriva", "Filters for rain, wind, shadows"),
    "Die NoIR-Kamera sieht Infrarot. Dazu kommen Infrarotlicht, das man von Auge nicht sieht, und eine Wärmebildkamera, die warme Körper im Dunkeln spürt.": ("La caméra NoIR voit l'infrarouge. S'y ajoutent une lumière infrarouge invisible à l'œil et une caméra thermique qui sent les corps chauds dans le noir.", "La telecamera NoIR vede l'infrarosso. Si aggiungono una luce infrarossa invisibile all'occhio e una termocamera che sente i corpi caldi al buio.", "La camera NoIR vesa infracotschen. Latiers vegnan glisch infracotschna, che l'egl na vesa betg, ed ina camera termica che senta corps chauds en il stgir.", "The NoIR camera sees infrared. Add infrared light the eye cannot see and a thermal camera that senses warm bodies in the dark."),
    "Wärmebild 80 × 62": ("Thermique 80 × 62", "Termocamera 80 × 62", "Maletg termic 80 × 62", "Thermal 80 × 62"),
    "Infrarot 850 nm": ("Infrarouge 850 nm", "Infrarosso 850 nm", "Infracotschen 850 nm", "Infrared 850 nm"),
    "Der Kopf schwenkt und neigt sich, folgt einem Tier von selbst oder sucht in regelmässigen Abständen die ganze Umgebung ab. Steuern kannst du ihn mit dem Joystick auf dem Handy.": ("La tête pivote et s'incline, suit un animal toute seule ou balaie tout l'environnement à intervalles réguliers. Tu la pilotes avec le joystick sur ton téléphone.", "La testa ruota e si inclina, segue da sola un animale o perlustra tutta la zona a intervalli regolari. La guidi con il joystick sul telefono.", "Il chau sa volva e sa sbassa, suonda sez in animal u tschertga en intervals regulars l'entira cuntrada. Manar pos ti el cun il joystick sin il telefonin.", "The head pans and tilts, follows an animal by itself or scans the whole area at regular intervals. You can steer it with the joystick on your phone."),
    "Schwenken 270° (±135°)": ("Rotation 270° (±135°)", "Rotazione 270° (±135°)", "Volver 270° (±135°)", "Pan 270° (±135°)"),
    "Neigen ±60°": ("Inclinaison ±60°", "Inclinazione ±60°", "Sbassar ±60°", "Tilt ±60°"),
    "Verfolgen": ("Suivi", "Inseguimento", "Persequitar", "Tracking"),
    "Umgebung absuchen": ("Balayage", "Perlustrazione", "Tschertgar enturn", "Area scan"),
    "Push-Nachricht mit Bild, Alarmton, Sirene oder Licht am Gerät. Über den Lautsprecher kannst du sogar mit dem Besucher sprechen.": ("Message push avec photo, son d'alarme, sirène ou lumière sur l'appareil. Tu peux même parler au visiteur par le haut-parleur.", "Messaggio push con foto, suono d'allarme, sirena o luce sull'apparecchio. Puoi perfino parlare con il visitatore dall'altoparlante.", "Messadi push cun maletg, tun d'alarm, sirena u glisch a l'apparat. Tras il autpledader pos ti schizunt discurrer cun il visitader.", "Push message with a picture, alarm sound, siren or light on the device. You can even talk to the visitor through the speaker."),
    "Push": ("Push", "Push", "Push", "Push"),
    "Sirene": ("Sirène", "Sirena", "Sirena", "Siren"),
    "Licht": ("Lumière", "Luce", "Glisch", "Light"),
    "Gegensprechen": ("Interphone", "Interfono", "Discurrer ensemen", "Two-way audio"),
    "Von jedem Tierbesuch wird das beste Bild aufbewahrt. Am Morgen siehst du im Nachtbericht, wer da war: der Fuchs um 02:14, das Reh um 05:40.": ("La meilleure image de chaque visite est gardée. Le matin, le rapport de nuit montre qui est passé : le renard à 02:14, le chevreuil à 05:40.", "Di ogni visita di animali resta la foto migliore. Al mattino il rapporto notturno mostra chi è passato: la volpe alle 02:14, il capriolo alle 05:40.", "Da mintga visita d'animals vegn il meglier maletg conservà. La damaun vesas ti en il rapport da la notg tgi ch'è stà qua: la vulp a las 02:14, il chavriel a las 05:40.", "The best picture of every animal visit is kept. In the morning the night report shows who came: the fox at 02:14, the deer at 05:40."),
    "Nachtbericht": ("Rapport de nuit", "Rapporto notturno", "Rapport da la notg", "Night report"),
    "Videos mit Vorlauf": ("Vidéos avec pré-enregistrement", "Video con pre-registrazione", "Videos cun pre-registraziun", "Videos with pre-roll"),
    "Zeitraffer": ("Accéléré", "Timelapse", "Accelerà", "Time-lapse"),
    "Alles läuft auf dem Gerät, ohne Cloud und ohne Abo. Bereiche wie das Nachbarzelt kannst du schwarz abdecken. Gäste bekommen einen Link nur zum Zuschauen.": ("Tout tourne sur l'appareil, sans cloud et sans abonnement. Tu peux masquer en noir des zones comme la tente voisine. Les invités reçoivent un lien pour regarder seulement.", "Tutto gira sull'apparecchio, senza cloud e senza abbonamento. Zone come la tenda dei vicini si possono oscurare. Gli ospiti ricevono un link solo per guardare.", "Tut lavura sin l'apparat, senza cloud e senza abunament. Secturs sco la tenda vischina pos ti cuvrir cun nair. Giasts survegnan ina colliaziun mo per guardar.", "Everything runs on the device, with no cloud and no subscription. Black out areas like the neighbour's tent. Guests get a view-only link."),
    "Privatsphäre-Zonen": ("Zones privées", "Zone private", "Zonas da privatsfera", "Privacy zones"),
    "Gast-Zugang": ("Accès invité", "Accesso ospiti", "Access per giasts", "Guest access"),
    "Passwort": ("Mot de passe", "Password", "Pled-clav", "Password"),
    "Mit dem 3D-Simulator auf dem PC baust du dein Zuhause, deinen Garten oder deinen Stellplatz nach. So siehst du schon vorher, was MoveEye erkennt und wo es am besten steht.": ("Avec le simulateur 3D sur ton PC, tu reconstruis ta maison, ton jardin ou ton emplacement. Tu vois ainsi à l'avance ce que MoveEye reconnaît et où il est le mieux placé.", "Con il simulatore 3D sul PC ricostruisci casa, giardino o piazzola. Così vedi già prima cosa riconosce MoveEye e dove sta meglio.", "Cun il simulatur 3D sin il PC construeschas ti tia chasa, tes iert u tes plaz da campadi. Uschia vesas ti gia ordavant, tge che MoveEye renconuscha e nua ch'el stat il meglier.", "With the 3D simulator on your PC you rebuild your home, garden or pitch. So you see in advance what MoveEye recognises and where it stands best."),
    "bester Platz": ("meilleur endroit", "posto migliore", "meglier plaz", "best spot"),
    "blinder Fleck": ("angle mort", "punto cieco", "fletg tschorv", "blind spot"),
    "Wohnwagen": ("caravane", "roulotte", "caravana", "caravan"),
    "Zelt": ("tente", "tenda", "tenda", "tent"),
    "Hecke": ("haie", "siepe", "saiv", "hedge"),
    "So zeigt der Aufstell-Planer deinen Platz von oben: was der Kopf sieht, wo ein blinder Fleck hinter dem Wohnwagen liegt und wo MoveEye besser stünde.": ("Voici comment le planificateur montre ton coin vu d'en haut : ce que voit la tête, où se cache un angle mort derrière la caravane et où MoveEye serait mieux placé.", "Così il pianificatore mostra il tuo posto dall'alto: cosa vede la testa, dove c'è un punto cieco dietro la roulotte e dove MoveEye starebbe meglio.", "Uschia mussa il planisader da plazzament tes plaz da sura: tge ch'il chau vesa, nua ch'in fletg tschorv è davos la caravana e nua che MoveEye stess meglier.", "This is how the placement planner shows your place from above: what the head sees, where a blind spot lies behind the caravan and where MoveEye would stand better."),
    "Mein Zuhause bauen": ("Construire ma maison", "Costruire casa mia", "Construir mia chasa", "Build my home"),
    "Zaun, Hecke, Mauer, Weg, Zelt und Auto per Klick hinstellen, drehen, grösser oder kleiner machen.": ("Pose en un clic une clôture, une haie, un mur, un chemin, une tente et une voiture, puis tourne-les, agrandis-les ou réduis-les.", "Metti con un clic recinto, siepe, muro, sentiero, tenda e auto, poi girali, ingranditi o rimpiccioliscili.", "Plazzar cun in clic saiv, saiv viva, mir, via, tenda ed auto, volver, far pli grond u pli pitschen.", "Place a fence, hedge, wall, path, tent and car with a click, then turn them, make them bigger or smaller."),
    "Besten Platz suchen": ("Trouver le meilleur endroit", "Trovare il posto migliore", "Tschertgar il meglier plaz", "Find the best spot"),
    "Der Aufstell-Planer probiert viele Orte und Richtungen aus und schlägt vor, wo MoveEye am meisten sieht. «Hierhin stellen» – fertig.": ("Le planificateur essaie beaucoup d'endroits et de directions et propose où MoveEye voit le plus. «Le mettre ici» – c'est fait.", "Il pianificatore prova molti posti e direzioni e propone dove MoveEye vede di più. «Mettilo qui» – fatto.", "Il planisader da plazzament emprova blers lieus e direcziuns e propona, nua che MoveEye vesa il pli bler. «Metter qua» – fatg.", "The placement planner tries many spots and directions and suggests where MoveEye sees the most. «Put it here» – done."),
    "Blinde Flecken mit Tipp": ("Angles morts avec conseil", "Punti ciechi con consiglio", "Fletgs tschorvs cun cussegl", "Blind spots with a tip"),
    "Eine Testperson geht über den Platz. Die Karte zeigt, wo MoveEye sie nicht erkennt, mit einem Tipp wie «etwas höher stellen» oder «nach links drehen».": ("Une personne test traverse l'emplacement. La carte montre où MoveEye ne la reconnaît pas, avec un conseil comme «placer un peu plus haut» ou «tourner vers la gauche».", "Una persona di prova attraversa il posto. La mappa mostra dove MoveEye non la riconosce, con un consiglio come «mettilo un po' più in alto» o «giralo a sinistra».", "Ina persuna da test traversa il plaz. La charta mussa, nua che MoveEye n'la renconuscha betg, cun in cussegl sco «metter in pau pli aut» u «volver a sanestra».", "A test person walks across the place. The map shows where MoveEye misses them, with a tip like «place it a bit higher» or «turn it to the left»."),
    "Eine Weitwinkel-Kamera behält den ganzen Platz im Blick. Sieht sie eine Bewegung, dreht sich der Kopf dorthin, und die Hauptkamera mit der KI schaut genau hin.": ("Une caméra grand angle garde tout l'emplacement à l'œil. Si elle voit un mouvement, la tête se tourne vers lui et la caméra principale avec l'IA regarde de près.", "Una telecamera grandangolare tiene d'occhio tutto il posto. Se vede un movimento, la testa si gira lì e la telecamera principale con l'IA guarda da vicino.", "Ina camera grondangul tegna l'entir plaz en egl. Sch'ella vesa in moviment, sa volva il chau en quella direcziun, e la camera principala cun l'IA guarda precis.", "A wide-angle camera keeps the whole place in view. When it sees movement, the head turns there and the main camera with the AI takes a close look."),
    "Weitwinkel 102°": ("grand angle 102°", "grandangolo 102°", "grondangul 102°", "wide angle 102°"),
    "Kopf mit KI": ("tête avec IA", "testa con IA", "chau cun IA", "head with AI"),
    "Das weite Bild (blau) findet die Bewegung, der Kopf (orange) dreht hin und prüft genau.": ("L'image large (bleu) trouve le mouvement, la tête (orange) s'y tourne et vérifie de près.", "L'immagine larga (blu) trova il movimento, la testa (arancione) si gira e controlla da vicino.", "Il maletg lad (blau) chatta il moviment, il chau (oransch) sa volva e controllescha precis.", "The wide picture (blue) finds the movement, the head (orange) turns there and checks closely."),
    "Weitwinkel-Kamera": ("Caméra grand angle", "Telecamera grandangolare", "Camera grondangul", "Wide-angle camera"),
    "Camera Module 3 Wide NoIR, 102° breit, sitzt im Unterteil des Gehäuses.": ("Camera Module 3 Wide NoIR, 102° de large, logée dans le socle du boîtier.", "Camera Module 3 Wide NoIR, larga 102°, alloggiata nella base della custodia.", "Camera Module 3 Wide NoIR, 102° lad, è en la part sut da la chaschetta.", "Camera Module 3 Wide NoIR, 102° wide, sits in the base of the housing."),
    "Übersicht lenkt den Kopf": ("La vue d'ensemble guide la tête", "La visione d'insieme guida la testa", "La survista maina il chau", "The overview steers the head"),
    "Bewegung im weiten Bild – der Kopf dreht hin – die KI der Hauptkamera prüft, was es ist.": ("Mouvement dans l'image large – la tête se tourne – l'IA de la caméra principale vérifie ce que c'est.", "Movimento nell'immagine ampia – la testa si gira – l'IA della telecamera principale controlla cos'è.", "Moviment en il maletg lad – il chau sa volva – l'IA da la camera principala controllescha tge ch'igl è.", "Movement in the wide picture – the head turns there – the AI of the main camera checks what it is."),
    "Breites Infrarot-Licht": ("Lumière infrarouge large", "Luce infrarossa larga", "Glisch infracotschna lada", "Wide infrared light"),
    "Eine zweite IR-Leuchte (850 nm, 120°) leuchtet nachts das ganze weite Bild aus.": ("Une deuxième lampe IR (850 nm, 120°) éclaire de nuit toute l'image large.", "Una seconda luce IR (850 nm, 120°) illumina di notte tutta l'immagine larga.", "Ina segunda glisch IR (850 nm, 120°) illumina la notg l'entir maletg lad.", "A second IR light (850 nm, 120°) lights up the whole wide picture at night."),
    "Auf Handy und PC, im Browser – keine App nötig.": ("Sur téléphone et PC, dans le navigateur – sans appli.", "Su telefono e PC, nel browser – nessuna app.", "Sin telefonin e PC, en il navigatur – nagina app necessaria.", "On phone and PC, in the browser – no app needed."),
    "Live-Bild auf dem Handy: Bergweg auf einem Grat": ("Image en direct sur le téléphone : un sentier de montagne sur une crête", "Immagine live sul telefono: un sentiero di montagna su una cresta", "Maletg live sin il telefonin: senda da muntogna sin ina creista", "Live picture on the phone: a mountain path on a ridge"),
    "Live-Bild quer": ("Image en direct, à l'horizontale", "Immagine live in orizzontale", "Maletg live traversal", "Live picture, landscape"),
    "– Handy quer halten: das Kamerabild füllt den ganzen Bildschirm.": ("– Tiens le téléphone à l'horizontale : l'image remplit tout l'écran.", "– Tieni il telefono in orizzontale: l'immagine riempie tutto lo schermo.", "– Tegnair il telefonin traversal: il maletg da la camera emplenescha l'entir visur.", "– Hold the phone sideways: the camera picture fills the whole screen."),
    "Live-Bild": ("Image en direct", "Immagine dal vivo", "Maletg live", "Live picture"),
    "– Live-Bild mit Bedienung. Bei einem Besuch kommt sofort eine Push-Nachricht mit Bild.": ("– Image en direct avec les commandes. À chaque visite, une notification avec image arrive aussitôt.", "– Immagine dal vivo con i comandi. A ogni visita arriva subito una notifica con immagine.", "– Maletg live cun manaschament. Tar ina visita arriva immediat in messadi push cun maletg.", "– Live picture with the controls. When someone comes by, a push message with a picture arrives right away."),
    "Tagebuch": ("Journal", "Diario", "Diari", "Diary"),
    "– Jeder Tag auf einen Blick: Besuche, Temperatur, Sonne und Mond.": ("– Chaque jour d'un coup d'œil : visites, température, soleil et lune.", "– Ogni giorno a colpo d'occhio: visite, temperatura, sole e luna.", "– Mintga di en in sguard: visitas, temperatura, sulegl e glina.", "– Every day at a glance: visits, temperature, sun and moon."),
    "Ein Fuchs schleicht nachts am Zelt vorbei": ("Un renard passe près de la tente la nuit", "Una volpe passa di notte accanto alla tenda", "Ina vulp passa la notg sper la tenda", "A fox sneaks past the tent at night"),
    "Nachts am Zelt": ("La nuit près de la tente", "Di notte vicino alla tenda", "La notg tar la tenda", "At the tent at night"),
    "– Ein Fuchs schleicht am Zelt vorbei – so sieht ihn die Kopfkamera nachts mit Infrarot.": ("– Un renard passe près de la tente – voici comment la caméra de la tête le voit la nuit en infrarouge.", "– Una volpe passa accanto alla tenda – così la vede di notte la telecamera della testa all'infrarosso.", "– Ina vulp passa sper la tenda – uschia la vesa la camera dal chau la notg cun infracotschen.", "– A fox sneaks past the tent – this is how the head camera sees it at night with infrared."),
    "Überall, wo nachts niemand hinschaut.": ("Partout où personne ne regarde la nuit.", "Ovunque nessuno guardi di notte.", "Dapertut, nua che nagin na guarda la notg.", "Wherever nobody looks at night."),
    "Camping": ("Camping", "Campeggio", "Campadi", "Camping"),
    "Zelt und Wohnwagen": ("Tente et caravane", "Tenda e roulotte", "Tenda e caravana", "Tent and caravan"),
    "Wildschweine, Füchse oder ungebetene Gäste beim Gepäck.": ("Sangliers, renards ou visiteurs indésirables près des bagages.", "Cinghiali, volpi o ospiti indesiderati vicino ai bagagli.", "Portgs selvadis, vulps u giasts nanvidads tar il bagagi.", "Wild boar, foxes or uninvited guests near your gear."),
    "Natur": ("Nature", "Natura", "Natira", "Nature"),
    "Wildbeobachtung": ("Observation de la faune", "Osservare la fauna", "Observar la selvaschina", "Wildlife watching"),
    "Sehen, welche Tiere in der Nacht vorbeikommen, ohne sie zu stören.": ("Voir quels animaux passent la nuit, sans les déranger.", "Vedere quali animali passano di notte, senza disturbarli.", "Vesair tge animals che passan la notg, senza als disturbar.", "See which animals pass by at night without disturbing them."),
    "Zuhause": ("Maison", "Casa", "Chasa", "Home"),
    "Garten und Hof": ("Jardin et cour", "Giardino e cortile", "Iert e curt", "Garden and yard"),
    "Hühnerstall, Gartenhaus, Velo-Unterstand.": ("Poulailler, cabane de jardin, abri à vélos.", "Pollaio, casetta da giardino, posteggio bici.", "Stalla da giaglinas, chamona d'iert, sut tetg per velos.", "Hen house, garden shed, bike shelter."),
    "Ferien": ("Vacances", "Vacanze", "Vacanzas", "Holidays"),
    "Ferienhaus und Maiensäss": ("Maison de vacances et mayen", "Casa di vacanza e rustico", "Chasa da vacanzas e acla", "Holiday home and alpine hut"),
    "Mit eigenem WLAN, auch ohne Internet vor Ort.": ("Avec son propre Wi-Fi, même sans internet sur place.", "Con una propria rete Wi-Fi, anche senza internet sul posto.", "Cun agen WLAN, er senza internet sin plaz.", "With its own Wi-Fi, even without internet on site."),
    "Rechner": ("Ordinateur", "Computer", "Computer", "Computer"),
    "Raspberry Pi 5": ("Raspberry Pi 5", "Raspberry Pi 5", "Raspberry Pi 5", "Raspberry Pi 5"),
    "Kamera": ("Caméra", "Telecamera", "Camera", "Camera"),
    "Camera Module 3 NoIR (sieht auch Infrarot)": ("Camera Module 3 NoIR (voit aussi l'infrarouge)", "Camera Module 3 NoIR (vede anche l'infrarosso)", "Camera Module 3 NoIR (vesa er infracotschen)", "Camera Module 3 NoIR (also sees infrared)"),
    "Zweite Kamera": ("Deuxième caméra", "Seconda telecamera", "Segunda camera", "Second camera"),
    "Camera Module 3 Wide NoIR, 102°, im Unterteil": ("Camera Module 3 Wide NoIR, 102°, dans le socle", "Camera Module 3 Wide NoIR, 102°, nella base", "Camera Module 3 Wide NoIR, 102°, en la part sut", "Camera Module 3 Wide NoIR, 102°, in the base"),
    "Wärmebild": ("Caméra thermique", "Termocamera", "Maletg termic", "Thermal camera"),
    "Waveshare Thermal-90, 80 × 62 Punkte": ("Waveshare Thermal-90, 80 × 62 points", "Waveshare Thermal-90, 80 × 62 punti", "Waveshare Thermal-90, 80 × 62 puncts", "Waveshare Thermal-90, 80 × 62 pixels"),
    "Schwenkkopf": ("Tête orientable", "Testa orientabile", "Chau movibel", "Pan-tilt head"),
    "2 Servos: schwenken 270° (±135°), neigen ±60°, robustes Gehäuse aus dem 3D-Drucker mit Gewindeeinsätzen und Akkuklappe unten": ("2 servos : pivoter 270° (±135°), incliner ±60°, boîtier robuste imprimé en 3D avec inserts filetés et trappe batterie dessous", "2 servo: rotazione 270° (±135°), inclinazione ±60°, custodia robusta stampata in 3D con inserti filettati e sportello batteria sotto", "2 servos: volver 270° (±135°), sbassar ±60°, chaschetta robusta da la stampanta 3D cun insets da filet e clappa d'accu sut", "2 servos: pan 270° (±135°), tilt ±60°, sturdy 3D-printed housing with threaded inserts and a battery hatch underneath"),
    "Weiss und Infrarot 850 nm, dazu ein breites IR-Licht mit 120°": ("Blanche et infrarouge 850 nm, plus une lumière IR large de 120°", "Bianca e infrarossa 850 nm, più una luce IR ampia di 120°", "Alv ed infracotschen 850 nm, latiers ina glisch IR lada cun 120°", "White and infrared 850 nm, plus a wide IR light with 120°"),
    "Ton": ("Son", "Suono", "Tun", "Sound"),
    "Lautsprecher für Alarmton und Sirene, USB-Mikrofon, Bluetooth-Box": ("Haut-parleur pour le son d'alarme et la sirène, micro USB, enceinte Bluetooth", "Altoparlante per suono d'allarme e sirena, microfono USB, cassa Bluetooth", "Autpledader per tun d'alarm e sirena, microfon USB, box Bluetooth", "Speaker for alarm sound and siren, USB microphone, Bluetooth speaker"),
    "Am Gerät": ("Sur l'appareil", "Sul dispositivo", "A l'apparat", "On the device"),
    "Farb-LED oben auf dem Kopf, Tasten «Schutz» und «Alarm quittieren», Lade-LED": ("LED de couleur sur la tête, touches «Protection» et «Acquitter l'alarme», LED de charge", "LED colorato in cima alla testa, tasti «Protezione» e «Conferma allarme», LED di carica", "LED colurà sisum il chau, tastas «Protecziun» e «Confermar l'alarm», LED da chargiar", "Colour LED on top of the head, buttons «Protection» and «Acknowledge alarm», charging LED"),
    "Sensoren & Extras": ("Capteurs & options", "Sensori & extra", "Sensurs & extras", "Sensors & extras"),
    "Temperatur, Luftfeuchte, Sturmwarnung; auf Wunsch LTE-Stick, GPS-Modul und Solarmodul": ("Température, humidité, alerte tempête ; sur demande clé LTE, module GPS et panneau solaire", "Temperatura, umidità, avviso tempesta; su richiesta chiavetta LTE, modulo GPS e pannello solare", "Temperatura, umiditad da l'aria, avertiment da tempesta; sin giavisch stick LTE, modul GPS e modul solar", "Temperature, humidity, storm warning; on request LTE stick, GPS module and solar panel"),
    "Meldungen": ("Messages", "Messaggi", "Messadis", "Messages"),
    "Push (ntfy, Telegram), E-Mail, Webhook, SMS mit LTE-Stick, Nachtbericht am Morgen": ("Push (ntfy, Telegram), e-mail, webhook, SMS avec une clé LTE, rapport de nuit le matin", "Push (ntfy, Telegram), e-mail, webhook, SMS con chiavetta LTE, rapporto notturno al mattino", "Push (ntfy, Telegram), e-mail, webhook, SMS cun stick LTE, rapport da la notg la damaun", "Push (ntfy, Telegram), e-mail, webhook, SMS with an LTE stick, morning night report"),
    "Netz": ("Réseau", "Rete", "Rait", "Network"),
    "Eigenes WLAN, Handy-Hotspot oder Heimnetz, sicherer Fernzugriff von unterwegs": ("Wi-Fi propre, partage de connexion ou réseau domestique, accès à distance sécurisé", "Wi-Fi propria, hotspot del telefono o rete di casa, accesso remoto sicuro", "Agen WLAN, hotspot dal telefonin u rait da chasa, access a distanza segir sin viadi", "Own Wi-Fi, phone hotspot or home network, secure remote access on the go"),
    "Strom": ("Courant", "Corrente", "Current", "Power"),
    "Akku-Platine Geekworm X1206 V2.0 (1S4P, 4 × 21700) mit Laufzeit-Anzeige und Stromsparmodus, auch möglich: Waveshare UPS HAT (E); Powerbank, Netzteil oder Solar": ("Carte d'accu Geekworm X1206 V2.0 (1S4P, 4 × 21700) avec affichage de l'autonomie et mode économie, aussi possible : Waveshare UPS HAT (E) ; batterie externe, bloc secteur ou solaire", "Scheda batteria Geekworm X1206 V2.0 (1S4P, 4 × 21700) con indicazione dell'autonomia e modalità risparmio, possibile anche: Waveshare UPS HAT (E); power bank, alimentatore o solare", "Platina d'accu Geekworm X1206 V2.0 (1S4P, 4 × 21700) cun indicaziun da la durada e modus da spargnar current, er pussaivel: Waveshare UPS HAT (E); powerbank, alimentader u solar", "Battery board Geekworm X1206 V2.0 (1S4P, 4 × 21700) with run-time display and power-saving mode, also possible: Waveshare UPS HAT (E); power bank, power supply or solar"),
    "Software": ("Logiciel", "Software", "Software", "Software"),
    "Signierte Updates; 5 Sprachen: Deutsch, Französisch, Italienisch, Rätoromanisch und Englisch": ("Mises à jour signées ; 5 langues : allemand, français, italien, romanche et anglais", "Aggiornamenti firmati; 5 lingue: tedesco, francese, italiano, romancio e inglese", "Actualisaziuns signadas; 5 linguas: tudestg, franzos, talian, rumantsch ed englais", "Signed updates; 5 languages: German, French, Italian, Romansh and English"),
    "Funktionen durchsuchen": ("Chercher dans les fonctions", "Cerca tra le funzioni", "Tschertgar en las funcziuns", "Search the features"),
    "Suchen, z. B. Fuchs, Akku, Sirene": ("Chercher, p. ex. renard, accu, sirène", "Cerca, ad es. volpe, batteria, sirena", "Tschertgar, p.ex. vulp, accu, sirena", "Search, e.g. fox, battery, siren"),
    "Bewegung an": ("Avec animations", "Con animazioni", "Animaziuns en", "Motion on"),
    "NACHT · INFRAROT": ("NUIT · INFRAROUGE", "NOTTE · INFRAROSSO", "NOTG · INFRACOTSCHEN", "NIGHT · INFRARED"),
    "ZEITFENSTER": ("AVANT / MAINTENANT", "PRIMA / ADESSO", "AVANT / USSA", "THEN / NOW"),
    "Alle {n} Funktionen": ("Les {n} fonctions", "Tutte le {n} funzioni", "Tut las {n} funcziuns", "All {n} features"),
    "neu": ("nouveau", "nuovo", "nov", "new"),
    "{k} von {n} Funktionen": ("{k} sur {n} fonctions", "{k} di {n} funzioni", "{k} da {n} funcziuns", "{k} of {n} features"),
    "{n} Funktionen in {g} Gruppen – tipp auf eine Gruppe": ("{n} fonctions en {g} groupes – touche un groupe", "{n} funzioni in {g} gruppi – tocca un gruppo", "{n} funcziuns en {g} gruppas – tutga ina gruppa", "{n} features in {g} groups – tap a group"),
    "Fuchs": ("Renard", "Volpe", "Vulp", "Fox"),
    "Reh": ("Chevreuil", "Capriolo", "Chavriel", "Deer"),
    "Hase": ("Lièvre", "Lepre", "Lieur", "Hare"),
    "Igel": ("Hérisson", "Riccio", "Urtg", "Hedgehog"),
    "📷 Nachtsicht entdeckt!": ("📷 Vision nocturne découverte !", "📷 Visione notturna scoperta!", "📷 Vista da notg scuverta!", "📷 Night vision found!"),
    "📷 Psst … lang drücken": ("📷 Psst … appui long", "📷 Psst … tieni premuto", "📷 Psst … smatgar ditg", "📷 Psst … press and hold"),
    "{n} von 4 Tieren entdeckt": ("{n} animaux sur 4 découverts", "{n} animali su 4 scoperti", "{n} da 4 animals scuverts", "{n} of 4 animals found"),
    "🏅 Tierforscher! Alle 4 Tiere entdeckt": ("🏅 Explorateur ! Les 4 animaux découverts", "🏅 Esploratore! Tutti e 4 gli animali scoperti", "🏅 Perscrutader d'animals! Tut ils 4 animals scuverts", "🏅 Animal explorer! All 4 animals found"),
    "🦉 Huhu! Huhu!": ("🦉 Hou hou ! Hou hou !", "🦉 Uh uh! Uh uh!", "🦉 Huhu! Huhu!", "🦉 Hoo hoo! Hoo hoo!"),
    "🦉 Huhu? … (noch {n}×)": ("🦉 Hou hou ? … (encore {n}×)", "🦉 Uh uh? … (ancora {n}×)", "🦉 Huhu? … (anc {n}×)", "🦉 Hoo hoo? … ({n}× more)"),
    "🌌 Nordlicht entdeckt!": ("🌌 Aurore boréale découverte !", "🌌 Aurora boreale scoperta!", "🌌 Glisch dal nord scuverta!", "🌌 Northern lights found!"),
    "🌙 {n} von 5": ("🌙 {n} sur 5", "🌙 {n} di 5", "🌙 {n} da 5", "🌙 {n} of 5"),
    "Zum Schliessen den Tab oder das Fenster schliessen.": ("Pour fermer, ferme l'onglet ou la fenêtre.", "Per chiudere, chiudi la scheda o la finestra.", "Per serrar, serra il tab u la fanestra.", "To close, close the tab or the window."),
    "Sprache / Langue / Lingua / Lingua / Language": ("Sprache / Langue / Lingua / Lingua / Language", "Sprache / Langue / Lingua / Lingua / Language", "Sprache / Langue / Lingua / Lingua / Language", "Sprache / Langue / Lingua / Lingua / Language"),
}

# 4.86.1 (Besitzer 13.12.2026: neue Gästeseite abgenommen): die neuen / geänderten Texte (14 Fenster, Ausprobieren, Mehr als ein
# Wächter, Pakete, Datenschutz, Eckdaten) - Deutsch → fr, it, rm, en. Romanisch teils unsicher (Liste im Bericht 4.86.1).
INFO2_TX.update({
    'Willkommen': ('Bienvenue', 'Benvenuto', 'Bainvegni', 'Welcome'),
    'Das ist': ('Voici', 'Ecco', 'Quai è', 'This is'),
    'Eine kleine Kamera, die nachts aufpasst – auf Zelt, Garten oder Ferienhaus, und vor allem auf neugierige Tiere.': ('Une petite caméra qui veille la nuit – sur la tente, le jardin ou la maison de vacances, et surtout sur les animaux curieux.', 'Una piccola telecamera che di notte fa la guardia – alla tenda, al giardino o alla casa di vacanza, e soprattutto agli animali curiosi.', "Ina pitschna camera che fa la notg attenziun – sin il tenda, l'iert u la chasa da vacanzas, e surtut sin animals curius.", 'A small camera that keeps watch at night – over a tent, garden or holiday home, and above all over curious animals.'),
    'Schwenken 180° (±90°), bis 280° je nach Servo · Neigen ±60° · Verfolgen · Umgebung absuchen': ("Pivoter 180° (±90°), jusqu'à 280° selon le servo · Incliner ±60° · Suivre · Balayer les alentours", 'Rotazione 180° (±90°), fino a 280° secondo il servo · Inclinazione ±60° · Seguire · Perlustrare i dintorni', 'Volver 180° (±90°), fin 280° tenor il servo · Inclinar ±60° · Suandar · Tschertgar enturn', 'Pan 180° (±90°), up to 280° depending on the servo · Tilt ±60° · Follow · Scan the surroundings'),
    'Temperatur im Blick, mit Warnung, wenn ein Sturm aufzieht. Luftfeuchte optional.': ('La température sous les yeux, avec une alerte quand une tempête approche. Humidité en option.', 'La temperatura sotto controllo, con un avviso quando arriva una tempesta. Umidità opzionale.', "La temperatura en egl, cun avertiment sch'i vegn in stemprà. Umiditad opziunala.", 'Keeps an eye on the temperature and warns when a storm is coming. Humidity optional.'),
    'Je nach Paket mit eingebautem Akku, Restlaufzeit und Stromsparmodus, auf Wunsch mit Solar-Ladung.': ('Selon le pack, avec batterie intégrée, autonomie restante et mode économie, recharge solaire en option.', 'A seconda del pacchetto con batteria integrata, autonomia residua e risparmio energetico, ricarica solare su richiesta.', 'Tenor il pachet cun accu integrà, temp restant e modus da spargn, sin giavisch cun chargiar solar.', 'Depending on the package with a built-in battery, remaining runtime and power saving, solar charging on request.'),
    'Ausprobieren': ('À essayer', 'Da provare', 'Empruvar', 'Try it out'),
    'In 3 Schritten startklar': ('Prêt en 3 étapes', 'Pronto in 3 passi', 'Pront en 3 pass', 'Ready in 3 steps'),
    'Aufstellen, verbinden, fertig': ("Poser, connecter, c'est prêt", 'Posizionare, collegare, fatto', 'Metter si, colliar, fatg', 'Set up, connect, done'),
    'Ausprobieren →': ('Essayer →', 'Prova →', 'Empruvar →', 'Try it →'),
    'Tag und Nacht': ('Jour et nuit', 'Giorno e notte', 'Di e notg', 'Day and night'),
    'Schieb und sieh, wie MoveEye nachts sieht': ('Fais glisser et regarde comment MoveEye voit la nuit', 'Scorri e guarda come vede MoveEye di notte', 'Stuschar e guardar co che MoveEye vesa la notg', 'Slide to see how MoveEye sees at night'),
    'So denkt die KI': ("Comment pense l'IA", "Come pensa l'IA", 'Uschia pensa la IA', 'How the AI thinks'),
    'Von der Bewegung zur Meldung': ("Du mouvement à l'alerte", "Dal movimento all'avviso", "Dal moviment a l'annunzia", 'From movement to message'),
    'Kopf steuern': ('Diriger la tête', 'Comandare la testa', 'Manischar il chau', 'Steer the head'),
    'Dreh den Kopf mit dem Joystick': ('Tourne la tête avec le joystick', 'Gira la testa con il joystick', 'Volva il chau cun il joystick', 'Turn the head with the joystick'),
    'Mehr als ein Wächter': ("Plus qu'un gardien", 'Più di un guardiano', "Dapli ch'in guardian", 'More than a guard'),
    '5 Karten': ('5 cartes', '5 schede', '5 cartas', '5 cards'),
    'Spielecke': ('Coin jeux', 'Angolo giochi', 'Chantun da gieus', 'Games corner'),
    'Spiele für Gross und Klein, direkt auf dem Handy': ('Des jeux pour petits et grands, directement sur le téléphone', 'Giochi per grandi e piccini, direttamente sul telefono', 'Gieus per gronds e pitschens, directamain sin il telefonin', 'Games for young and old, right on the phone'),
    'Digitaler Rucksack': ('Sac à dos numérique', 'Zaino digitale', 'Satgados digital', 'Digital backpack'),
    'Packlisten und Tauschen mit der Gruppe': ('Listes de bagages et échanges dans le groupe', 'Liste dei bagagli e scambi nel gruppo', 'Glistas da pachetar e barattar en la gruppa', 'Packing lists and swapping within the group'),
    'Blinki zum Reden': ('Blinki, pour discuter', 'Blinki per parlare', 'Blinki per discurrer', 'Blinki to talk to'),
    'Fragen stellen, auch mit der Stimme': ('Poser des questions, aussi à la voix', 'Fare domande, anche con la voce', 'Far dumondas, era cun la vusch', 'Ask questions, also by voice'),
    'Selber bauen': ('Construire soi-même', 'Costruirlo da sé', 'Construir sez', 'Build it yourself'),
    'Werkstatt mit Bauplan, 3D-Druck und Bausatz': ('Atelier avec plan, impression 3D et kit', 'Officina con progetto, stampa 3D e kit', 'Ufficina cun plan, stampa 3D e kit da construcziun', 'Workshop with plans, 3D printing and kit'),
    'Funk und Klingeln': ('Radio et sonnettes', 'Radio e campanelli', 'Radio e scalins', 'Radio and doorbells'),
    'Funkklingel und Flipper Zero als Fernbedienung': ('Sonnette radio et Flipper Zero comme télécommande', 'Campanello radio e Flipper Zero come telecomando', 'Scalin radio e Flipper Zero sco telecumond', 'Radio doorbell and Flipper Zero as a remote'),
    'Pakete': ('Packs', 'Pacchetti', 'Pachets', 'Packages'),
    'Drei Pakete – eines passt zu deinem Platz': ("Trois packs – l'un d'eux convient à ton emplacement", 'Tre pacchetti – uno fa per il tuo posto', 'Trais pachets – in da quels cunvegn a tes plaz', 'Three packages – one fits your place'),
    'Fixfertig eingerichtet und geprüft. Preise auf Anfrage.': ("Livré prêt à l'emploi, configuré et testé. Prix sur demande.", "Pronto all'uso, configurato e collaudato. Prezzi su richiesta.", 'Cumplettamain endrizzà ed examinà. Pretschs sin dumonda.', 'Ready to go, set up and tested. Prices on request.'),
    'Basis': ('Base', 'Base', 'Basa', 'Basic'),
    'Kopf + Wärmebild': ('Tête + image thermique', 'Testa + termocamera', 'Chau + maletg termic', 'Head + thermal image'),
    'Erkennen, Nachtsicht, Push': ('Détection, vision nocturne, push', 'Rilevamento, visione notturna, push', 'Renconuscher, vista da notg, push', 'Detection, night vision, push'),
    'Was ist drin': ("Ce qu'il contient", 'Cosa contiene', 'Tge che cuntegna', "What's inside"),
    'KI-Erkennung von Personen und Tieren': ('Détection IA des personnes et des animaux', 'Riconoscimento IA di persone e animali', 'Renconuschientscha IA da persunas ed animals', 'AI detection of people and animals'),
    'Nachtsicht mit Infrarot und Wärmebild': ('Vision nocturne avec infrarouge et image thermique', 'Visione notturna con infrarosso e termocamera', 'Vista da notg cun infracotschen e maletg termic', 'Night vision with infrared and thermal image'),
    'Schwenk- und Neigekopf, folgt von selbst': ('Tête pivotante et inclinable, suit toute seule', 'Testa orientabile e inclinabile, segue da sola', "Chau che sa volva e s'inclina, suonda da sez", 'Pan and tilt head, follows on its own'),
    'Push-Nachricht mit Bild aufs Handy': ('Notification push avec image sur le téléphone', 'Notifica push con immagine sul telefono', 'Messadi push cun maletg sin il telefonin', 'Push message with picture to your phone'),
    'Strom per Powerbank oder Netzteil': ('Alimentation par powerbank ou bloc secteur', 'Alimentazione con powerbank o alimentatore', 'Current cun powerbank u apparat da rait', 'Power from a power bank or mains adapter'),
    'Komplett': ('Complet', 'Completo', 'Cumplet', 'Complete'),
    'Mit Weitwinkel, Ton und Sensoren': ('Avec grand angle, son et capteurs', 'Con grandangolo, audio e sensori', 'Cun angul lartg, tun e sensurs', 'With wide angle, sound and sensors'),
    '+ Weitwinkel, Licht, Ton, Sensoren': ('+ grand angle, lumière, son, capteurs', '+ grandangolo, luce, audio, sensori', '+ angul lartg, glisch, tun, sensurs', '+ wide angle, light, sound, sensors'),
    'Alles aus Basis': ('Tout le pack Base', 'Tutto di Base', 'Tut da Basa', 'Everything from Basic'),
    'Weitwinkel-Kamera 102° für den Überblick': ("Caméra grand angle 102° pour la vue d'ensemble", 'Telecamera grandangolare 102° per la panoramica', "Camera d'angul lartg 102° per la survista", 'Wide-angle camera 102° for the overview'),
    'Licht weiss und Infrarot 120°': ('Lumière blanche et infrarouge 120°', 'Luce bianca e infrarossa 120°', 'Glisch alva ed infracotschna 120°', 'White and infrared light 120°'),
    'Lautsprecher mit Sirene, Mikrofon': ('Haut-parleur avec sirène, micro', 'Altoparlante con sirena, microfono', 'Autpledader cun sirena, microfon', 'Speaker with siren, microphone'),
    'Sensor für Temperatur, Luftfeuchte optional': ('Capteur de température, humidité en option', 'Sensore di temperatura, umidità opzionale', 'Sensur per la temperatura, umiditad opziunala', 'Temperature sensor, humidity optional'),
    'Farb-LED und zwei Tasten am Gerät': ("LED de couleur et deux boutons sur l'appareil", "LED colorato e due tasti sull'apparecchio", "LED colurà e dus buttuns sin l'apparat", 'Colour LED and two buttons on the device'),
    'Autark': ('Autonome', 'Autonomo', 'Autarc', 'Off-grid'),
    'Mit Akku und Ladequelle': ('Avec batterie et source de recharge', 'Con batteria e fonte di ricarica', 'Cun accu e funtauna da chargiar', 'With battery and charging source'),
    '+ Akku und Solar/Netzteil': ('+ batterie et solaire/secteur', '+ batteria e solare/alimentatore', '+ accu e solar/apparat da rait', '+ battery and solar/mains'),
    'Alles aus Komplett': ('Tout le pack Complet', 'Tutto di Completo', 'Tut da Cumplet', 'Everything from Complete'),
    'Eingebauter Akku mit vier grossen Zellen': ('Batterie intégrée à quatre grandes cellules', 'Batteria integrata con quattro grandi celle', 'Accu integrà cun quatter grondas cellas', 'Built-in battery with four large cells'),
    'Ladequelle: Solarmodul oder Netzteil': ('Recharge : panneau solaire ou bloc secteur', 'Ricarica: modulo solare o alimentatore', 'Funtauna da chargiar: modul solar u apparat da rait', 'Charging: solar panel or mains adapter'),
    'Restlaufzeit, Lade-LED und Stromsparmodus': ('Autonomie restante, LED de charge et mode économie', 'Autonomia residua, LED di carica e risparmio energetico', 'Temp restant, LED da chargiar e modus da spargn', 'Remaining runtime, charging LED and power saving'),
    '📶 LTE – Alarm per SMS': ('📶 LTE – alarme par SMS', '📶 LTE – allarme via SMS', '📶 LTE – alarm per SMS', '📶 LTE – alarm by text message'),
    '🛰️ GPS – Standort und Ortung': ('🛰️ GPS – position et localisation', '🛰️ GPS – posizione e localizzazione', '🛰️ GPS – posiziun e localisaziun', '🛰️ GPS – location and tracking'),
    '☀️ Solar – Nachladen ohne Steckdose': ('☀️ Solaire – recharger sans prise', '☀️ Solare – ricaricare senza presa', '☀️ Solar – chargiar senza prisa', '☀️ Solar – recharge without a socket'),
    'Anfrage senden →': ('Envoyer une demande →', 'Invia una richiesta →', 'Trametter ina dumonda →', 'Send an enquiry →'),
    'Das Formular öffnet sich in der bisherigen Version der Seite.': ("Le formulaire s'ouvre dans la version précédente de la page.", 'Il modulo si apre nella versione precedente della pagina.', "Il formular s'avra en la versiun precedenta da la pagina.", 'The form opens in the previous version of the page.'),
    'Datenschutz – wer wird gefilmt?': ('Protection des données – qui est filmé ?', 'Protezione dei dati – chi viene filmato?', 'Protecziun da datas – tgi vegn filmà?', 'Privacy – who gets filmed?'),
    'MoveEye schaut auf seinen Platz – und manchmal auch auf Menschen, die vorbeigehen. Hier steht, was dann passiert.': ('MoveEye surveille son emplacement – et parfois aussi les personnes qui passent. Voici ce qui se passe alors.', 'MoveEye sorveglia il suo posto – e a volte anche le persone che passano. Qui trovi cosa succede allora.', 'MoveEye guarda sin ses plaz – e mintgatant era sin persunas che passan. Qua stat tge che capita lura.', 'MoveEye watches its spot – and sometimes people who walk past. Here is what happens then.'),
    'Nur die Person, der dieses MoveEye gehört. Die Bilder werden auf dem Gerät gespeichert, nicht in einer Cloud, und nicht veröffentlicht. Nur eine Push-Nachricht mit Bild geht über den Push-Dienst an diese Person.': ("Uniquement la personne à qui appartient ce MoveEye. Les images sont enregistrées sur l'appareil, pas dans un cloud, et ne sont pas publiées. Seule une notification push avec image passe par le service push jusqu'à cette personne.", "Solo la persona a cui appartiene questo MoveEye. Le immagini vengono salvate sull'apparecchio, non in un cloud, e non vengono pubblicate. Solo una notifica push con immagine passa dal servizio push a questa persona.", "Mo la persuna che posseda quest MoveEye. Ils maletgs vegnan memorisads sin l'apparat, betg en in cloud, e betg publitgads. Mo in messadi push cun maletg va tras il servetsch push a questa persuna.", 'Only the person who owns this MoveEye. The pictures are stored on the device, not in a cloud, and are not published. Only a push message with a picture goes to that person via the push service.'),
    'Kein Problem! Sag es der Person, der dieses MoveEye gehört. Sie kann Aufnahmen löschen oder die Kamera wegdrehen.': ('Pas de problème ! Dis-le à la personne à qui appartient ce MoveEye. Elle peut effacer les enregistrements ou tourner la caméra ailleurs.', 'Nessun problema! Dillo alla persona a cui appartiene questo MoveEye. Può cancellare le registrazioni o girare la telecamera.', 'Nagin problem! Di quai a la persuna che posseda quest MoveEye. Ella po stizzar las registraziuns u volver davent la camera.', 'No problem! Tell the person who owns this MoveEye. They can delete recordings or turn the camera away.'),
    'MoveEye – ein Auge für die Nacht. Danke für deinen Besuch! 🌙': ('MoveEye – un œil pour la nuit. Merci de ta visite ! 🌙', 'MoveEye – un occhio per la notte. Grazie della visita! 🌙', 'MoveEye – in egl per la notg. Grazia per tia visita! 🌙', 'MoveEye – an eye for the night. Thanks for visiting! 🌙'),
    'Pakete und Anfrage ↑': ('Packs et demande ↑', 'Pacchetti e richiesta ↑', 'Pachets e dumonda ↑', 'Packages and enquiry ↑'),
    'Person, Fuchs, Reh, Hund oder Auto: Die künstliche Intelligenz läuft direkt auf dem Gerät, ganz ohne Internet.': ("Personne, renard, chevreuil, chien ou voiture : l'intelligence artificielle tourne directement sur l'appareil, sans internet.", "Persona, volpe, capriolo, cane o auto: l'intelligenza artificiale funziona direttamente sull'apparecchio, senza internet.", "Persuna, vulp, chavriel, chaun u auto: l'intelligenza artifiziala funcziunescha directamain sin l'apparat, senza internet.", 'Person, fox, deer, dog or car: the artificial intelligence runs right on the device, without internet.'),
    'Bewegt sich etwas, schaut MoveEye genau hin und entscheidet in Sekundenbruchteilen, was es ist.': ("Si quelque chose bouge, MoveEye regarde de près et décide en une fraction de seconde de quoi il s'agit.", 'Se qualcosa si muove, MoveEye guarda bene e decide in una frazione di secondo di cosa si tratta.', "Sch'insatge sa mova, guarda MoveEye exactamain e decida en ina fracziun da secunda tge che quai è.", 'When something moves, MoveEye takes a close look and decides in a split second what it is.'),
    'Wind in den Ästen, Regen, ein Schatten oder Scheinwerfer eines Autos lösen keinen Alarm aus – das filtert MoveEye heraus.': ("Le vent dans les branches, la pluie, une ombre ou les phares d'une voiture ne déclenchent pas d'alarme – MoveEye les filtre.", "Vento tra i rami, pioggia, un'ombra o i fari di un'auto non fanno scattare l'allarme – MoveEye li filtra.", "Vent en la roma, plievgia, ina sumbriva u ils reflecturs d'in auto na releschan nagin alarm – MoveEye filtrescha quai.", "Wind in the branches, rain, a shadow or a car's headlights don't set off an alarm – MoveEye filters them out."),
    'So meldet es sich nur, wenn wirklich jemand da ist.': ("Ainsi, il ne se manifeste que quand quelqu'un est vraiment là.", "Così avvisa solo quando c'è davvero qualcuno.", "Uschia s'annunzia el mo, sch'insatgi è propi qua.", 'So it only alerts you when someone is really there.'),
    'Nachts arbeitet MoveEye mit drei Hilfen zusammen.': ('La nuit, MoveEye travaille avec trois aides.', 'Di notte MoveEye lavora con tre aiuti.', 'La notg lavura MoveEye cun trais agids.', 'At night, MoveEye works with three helpers.'),
    'Die NoIR-Kamera sieht Infrarot, und das Infrarotlicht (850 nm) leuchtet die Umgebung aus, ohne dass man es von Auge sieht.': ("La caméra NoIR voit l'infrarouge, et la lumière infrarouge (850 nm) éclaire les alentours sans qu'on la voie à l'œil nu.", "La telecamera NoIR vede l'infrarosso, e la luce infrarossa (850 nm) illumina i dintorni senza che la si veda a occhio nudo.", "La camera NoIR vesa infracotschen, e la glisch infracotschna (850 nm) illuminescha l'enturn, senza ch'ins la vesa cun l'egl.", 'The NoIR camera sees infrared, and the infrared light (850 nm) lights up the surroundings without being visible to the eye.'),
    'Die Wärmebildkamera spürt warme Körper auch in völliger Dunkelheit oder hinter dünnem Gebüsch.': ("La caméra thermique détecte les corps chauds même dans l'obscurité totale ou derrière des buissons légers.", 'La termocamera rileva i corpi caldi anche nel buio totale o dietro cespugli radi.', 'La camera termica percepescha corps chauds era en stgiradetgna totala u davos chaglias finas.', 'The thermal camera senses warm bodies even in total darkness or behind thin bushes.'),
    'Zusammen erkennt MoveEye ein Tier auch dann, wenn das normale Bild fast schwarz ist.': ("Ensemble, MoveEye reconnaît un animal même quand l'image normale est presque noire.", "Insieme, MoveEye riconosce un animale anche quando l'immagine normale è quasi nera.", 'Ensemen renconuscha MoveEye in animal era, sche il maletg normal è quasi nair.', 'Together, MoveEye recognises an animal even when the normal picture is almost black.'),
    'Der Kopf schwenkt und neigt sich mit zwei kleinen Motoren.': ("La tête pivote et s'incline grâce à deux petits moteurs.", 'La testa ruota e si inclina con due piccoli motori.', "Il chau sa volva e s'inclina cun dus pitschens motors.", 'The head pans and tilts with two small motors.'),
    'Sieht MoveEye etwas, dreht es den Kopf hin und folgt dem Tier, solange es im Bild ist.': ("Si MoveEye voit quelque chose, il tourne la tête dans cette direction et suit l'animal tant qu'il est dans l'image.", "Se MoveEye vede qualcosa, gira la testa in quella direzione e segue l'animale finché è nell'immagine.", "Sche MoveEye vesa insatge, volva el il chau là e suonda l'animal uschè ditg ch'el è en il maletg.", 'When MoveEye sees something, it turns its head that way and follows the animal as long as it is in the picture.'),
    'Ist es ruhig, sucht der Kopf in regelmässigen Abständen die ganze Umgebung ab.': ('Quand tout est calme, la tête balaie régulièrement tous les alentours.', 'Quando è tranquillo, la testa perlustra a intervalli regolari tutti i dintorni.', "Sch'igl è quiet, tschertga il chau a intervals regulars l'entir enturn.", "When it's quiet, the head scans the whole area at regular intervals."),
    'Selber steuern geht auch: mit dem Joystick auf dem Handy.': ('Tu peux aussi la diriger toi-même : avec le joystick sur le téléphone.', 'Puoi anche comandarla tu: con il joystick sul telefono.', 'Manischar sez va era: cun il joystick sin il telefonin.', 'You can also steer it yourself: with the joystick on your phone.'),
    'Schwenken 180° (±90°), bis 280° je nach Servo': ("Pivoter 180° (±90°), jusqu'à 280° selon le servo", 'Rotazione 180° (±90°), fino a 280° secondo il servo', 'Volver 180° (±90°), fin 280° tenor il servo', 'Pan 180° (±90°), up to 280° depending on the servo'),
    'Du bestimmst, wie MoveEye dich weckt – oder eben nicht.': ("C'est toi qui décides comment MoveEye te réveille – ou pas.", 'Decidi tu come MoveEye ti sveglia – o anche no.', 'Ti decidas co che MoveEye ta dasda – u gnanc.', "You decide how MoveEye wakes you – or doesn't."),
    'Möglich sind eine Push-Nachricht mit Bild aufs Handy, ein Alarmton, eine Sirene oder Licht am Gerät.': ("Au choix : une notification push avec image sur le téléphone, un son d'alarme, une sirène ou la lumière sur l'appareil.", "Sono possibili una notifica push con immagine sul telefono, un suono d'allarme, una sirena o la luce sull'apparecchio.", "Pussaivel èn in messadi push cun maletg sin il telefonin, in tun d'alarm, ina sirena u glisch sin l'apparat.", 'Options are a push message with a picture to your phone, an alarm tone, a siren or light on the device.'),
    'Für jedes Tier lässt sich einstellen, was passieren soll: beim Fuchs nur ein Bild, bei einer Person sofort der Alarm.': ("Pour chaque animal, tu règles ce qui doit se passer : pour le renard juste une image, pour une personne l'alarme tout de suite.", "Per ogni animale si può impostare cosa deve succedere: per la volpe solo un'immagine, per una persona subito l'allarme.", "Per mintga animal pos ti definir tge che duai capitar: tar la vulp mo in maletg, tar ina persuna immediatamain l'alarm.", 'For each animal you can set what should happen: just a picture for the fox, the alarm right away for a person.'),
    'Über den Lautsprecher kannst du sogar mit dem Besucher sprechen.': ('Par le haut-parleur, tu peux même parler au visiteur.', "Con l'altoparlante puoi perfino parlare con il visitatore.", "Tras l'autpledader pos ti schizunt discurrer cun il visitader.", 'You can even talk to the visitor through the speaker.'),
    'Von jedem Tierbesuch bewahrt MoveEye das beste Bild auf.': ("De chaque visite d'animal, MoveEye garde la meilleure image.", "Di ogni visita di un animale MoveEye conserva l'immagine migliore.", "Da mintga visita d'in animal tegna MoveEye il meglier maletg.", 'From every animal visit, MoveEye keeps the best picture.'),
    'Am Morgen zeigt dir der Nachtbericht, wer da war: der Fuchs um 02:14, das Reh um 05:40.': ('Le matin, le rapport de nuit te montre qui est passé : le renard à 02:14, le chevreuil à 05:40.', 'Al mattino il rapporto notturno ti mostra chi è passato: la volpe alle 02:14, il capriolo alle 05:40.', "La damaun ta mussa il rapport da notg tgi ch'è stà qua: la vulp a las 02:14, il chavriel a las 05:40.", 'In the morning, the night report shows you who was there: the fox at 02:14, the deer at 05:40.'),
    'Zu jedem Besuch gibt es auf Wunsch ein kurzes Video mit Vorlauf, damit du auch die Sekunden davor siehst.': ("Pour chaque visite, une courte vidéo avec pré-enregistrement est possible, pour voir aussi les secondes d'avant.", "Per ogni visita c'è su richiesta un breve video con pre-registrazione, così vedi anche i secondi prima.", 'Per mintga visita datti sin giavisch in curt video cun preregistraziun, uschia vesas ti era las secundas avant.', 'For each visit there is, on request, a short video with pre-roll, so you also see the seconds before.'),
    'Aus einer ganzen Nacht macht MoveEye einen Zeitraffer von wenigen Sekunden.': ("D'une nuit entière, MoveEye fait un accéléré de quelques secondes.", "Da un'intera notte MoveEye crea un time-lapse di pochi secondi.", 'Ord ina notg entira fa MoveEye in film accelerà da paucas secundas.', 'MoveEye turns a whole night into a time-lapse of a few seconds.'),
    'Bilder und Videos werden auf dem Gerät gespeichert, nicht in einer Cloud. Ein Abo braucht es nicht.': ("Les images et les vidéos sont enregistrées sur l'appareil, pas dans un cloud. Aucun abonnement n'est nécessaire.", "Immagini e video vengono salvati sull'apparecchio, non in un cloud. Non serve un abbonamento.", "Maletgs e videos vegnan memorisads sin l'apparat, betg en in cloud. In abunament na dovri betg.", 'Pictures and videos are stored on the device, not in a cloud. No subscription is needed.'),
    'Schickt MoveEye eine Push-Nachricht mit Bild, geht diese über den Push-Dienst auf dein Handy.': ("Quand MoveEye envoie une notification push avec image, elle passe par le service push jusqu'à ton téléphone.", 'Quando MoveEye invia una notifica push con immagine, questa passa dal servizio push al tuo telefono.', 'Sche MoveEye tramet in messadi push cun maletg, va quel tras il servetsch push sin tes telefonin.', 'When MoveEye sends a push message with a picture, it goes to your phone via the push service.'),
    'Bereiche wie das Nachbarzelt kannst du im Bild schwarz abdecken – dort wird nichts aufgenommen.': ("Tu peux masquer en noir des zones comme la tente voisine – rien n'y est enregistré.", 'Puoi coprire di nero zone come la tenda vicina – lì non viene registrato nulla.', 'Parts sco il tenda vischin pos ti cuvrir cun nair en il maletg – là na vegn nagut registrà.', 'You can black out areas such as the neighbouring tent – nothing is recorded there.'),
    'Gäste bekommen auf Wunsch einen Link nur zum Zuschauen, alles andere ist mit Passwort geschützt.': ('Les invités peuvent recevoir un lien juste pour regarder, tout le reste est protégé par mot de passe.', 'Gli ospiti ricevono su richiesta un link solo per guardare, tutto il resto è protetto da password.', 'Giasts survegnan sin giavisch in link mo per guardar, tut il rest è protegì cun pled-clav.', 'Guests can get a view-only link, everything else is password-protected.'),
    'Kein Cloud-Speicher': ('Pas de stockage cloud', 'Nessun archivio cloud', 'Nagina memoria cloud', 'No cloud storage'),
    'Kommt ein ungebetener Gast, kann MoveEye ihn vertreiben.': ('Si un visiteur indésirable arrive, MoveEye peut le faire fuir.', 'Se arriva un ospite indesiderato, MoveEye può scacciarlo.', "Sch'i vegn in giast nunbainvis, po MoveEye al stgatschar.", 'If an unwanted guest turns up, MoveEye can drive it away.'),
    'Ein helles Licht geht an, eine Sirene ertönt oder eine Ansage kommt aus dem Lautsprecher, zum Beispiel «Hier wird gefilmt».': ("Une lumière vive s'allume, une sirène retentit ou une annonce sort du haut-parleur, par exemple « Ici, on filme ».", "Si accende una luce forte, suona una sirena o dall'altoparlante arriva un annuncio, per esempio «Qui si filma».", "Ina glisch clera s'envida, ina sirena tuna u in annunzi vegn ord l'autpledader, per exempel «Qua vegni filmà».", 'A bright light comes on, a siren sounds or an announcement comes from the speaker, for example “You are being filmed”.'),
    'Was passiert, stellst du pro Tier ein: Den Fuchs verscheucht ein kurzer Ton, bei einer Person gibt es die volle Abschreckung.': ('Tu règles la réaction pour chaque animal : un son bref chasse le renard, une personne a droit à la dissuasion complète.', "Cosa succede lo imposti per ogni animale: un breve suono scaccia la volpe, per una persona c'è la dissuasione completa.", 'Tge che capita definesches ti per mintga animal: in curt tun stgatscha la vulp, tar ina persuna datti la deterrenza cumpletta.', 'You set what happens per animal: a short tone scares off the fox, a person gets the full deterrent.'),
    'Licht und Lautsprecher gibt es je nach Paket.': ('Lumière et haut-parleur selon le pack.', 'Luce e altoparlante a seconda del pacchetto.', 'Glisch ed autpledader tenor il pachet.', 'Light and speaker depend on the package.'),
    'MoveEye misst die Temperatur und warnt, wenn es kalt wird oder ein Sturm aufzieht.': ("MoveEye mesure la température et avertit quand il fait froid ou qu'une tempête approche.", 'MoveEye misura la temperatura e avvisa quando fa freddo o arriva una tempesta.', "MoveEye mesira la temperatura ed avertescha, sch'i vegn fraid u sch'i vegn in stemprà.", 'MoveEye measures the temperature and warns when it gets cold or a storm is coming.'),
    'Mit einem optionalen Zusatzsensor kommt auch die Luftfeuchte dazu.': ("Avec un capteur supplémentaire en option, l'humidité s'ajoute aussi.", "Con un sensore aggiuntivo opzionale si aggiunge anche l'umidità.", "Cun in sensur supplementar opziunal vegn era l'umiditad latiers.", 'With an optional extra sensor, humidity is added too.'),
    'Die Werte siehst du auf dem Handy, auch im Verlauf über die ganze Nacht.': ('Tu vois les valeurs sur le téléphone, aussi leur évolution sur toute la nuit.', "Vedi i valori sul telefono, anche l'andamento di tutta la notte.", "Las valurs vesas ti sin il telefonin, era il decurs da l'entira notg.", 'You see the values on your phone, including the course over the whole night.'),
    'Sensoren gibt es je nach Paket.': ('Capteurs selon le pack.', 'Sensori a seconda del pacchetto.', 'Sensurs tenor il pachet.', 'Sensors depend on the package.'),
    'Je nach Paket hat MoveEye einen eingebauten Akku mit vier grossen Zellen.': ('Selon le pack, MoveEye a une batterie intégrée à quatre grandes cellules.', 'A seconda del pacchetto MoveEye ha una batteria integrata con quattro grandi celle.', 'Tenor il pachet ha MoveEye in accu integrà cun quatter grondas cellas.', 'Depending on the package, MoveEye has a built-in battery with four large cells.'),
    'Auf dem Handy siehst du, wie lange er noch reicht.': ('Sur le téléphone, tu vois combien de temps elle tient encore.', 'Sul telefono vedi quanto dura ancora.', "Sin il telefonin vesas ti quant ditg ch'el tegna anc.", 'Your phone shows how long it will last.'),
    'Im Stromsparmodus hält er deutlich länger, und mit einem Solarpanel lädt er tagsüber nach.': ('En mode économie, elle tient nettement plus longtemps, et avec un panneau solaire elle se recharge le jour.', 'In modalità risparmio dura molto di più, e con un pannello solare si ricarica di giorno.', 'En il modus da spargn tegna el bler pli ditg, e cun in panel solar chargia el durant il di.', 'In power-saving mode it lasts much longer, and with a solar panel it recharges during the day.'),
    'Ohne Akku läuft MoveEye mit einer Powerbank oder am Netzteil.': ('Sans batterie, MoveEye fonctionne avec une powerbank ou sur secteur.', "Senza batteria MoveEye funziona con un powerbank o con l'alimentatore.", "Senza accu funcziunescha MoveEye cun ina powerbank u vi da l'apparat da rait.", 'Without a battery, MoveEye runs on a power bank or mains adapter.'),
    'Die farbige LED oben auf dem Kopf zeigt auf einen Blick, was los ist.': ("La LED de couleur sur la tête montre d'un coup d'œil ce qui se passe.", "Il LED colorato in cima alla testa mostra a colpo d'occhio cosa succede.", "Il LED colurà sisum il chau mussa d'in egliada tge ch'è capità.", "The colour LED on top of the head shows at a glance what's going on."),
    'Grün heisst: alles ruhig. Orange: MoveEye schaut gerade hin. Rot: Alarm.': ('Vert : tout est calme. Orange : MoveEye regarde de plus près. Rouge : alarme.', 'Verde: tutto tranquillo. Arancione: MoveEye sta guardando. Rosso: allarme.', 'Verd: tut quiet. Oransch: MoveEye guarda gist. Cotschen: alarm.', 'Green: all quiet. Orange: MoveEye is taking a look. Red: alarm.'),
    'Mit einer Taste schaltest du den Schutz ein oder aus, mit der zweiten quittierst du einen Alarm – ganz ohne Handy.': ('Un bouton active ou désactive la protection, le second acquitte une alarme – sans téléphone.', 'Con un tasto attivi o disattivi la protezione, con il secondo confermi un allarme – senza telefono.', 'Cun in buttun envidas u stizzas ti la protecziun, cun il segund quittaschas ti in alarm – senza telefonin.', 'One button turns protection on or off, the second acknowledges an alarm – no phone needed.'),
    'Bedient wird MoveEye im Browser – auf dem Handy, dem Tablet oder dem PC. Eine App braucht es nicht.': ("MoveEye s'utilise dans le navigateur – sur le téléphone, la tablette ou le PC. Aucune app n'est nécessaire.", "MoveEye si usa nel browser – su telefono, tablet o PC. Non serve un'app.", 'MoveEye vegn manischà en il navigatur – sin il telefonin, il tablet u il PC. Ina app na dovri betg.', 'MoveEye is used in the browser – on a phone, tablet or PC. No app is needed.'),
    'In der Nähe verbindest du dich direkt mit dem eigenen WLAN von MoveEye.': ('À proximité, tu te connectes directement au propre Wi-Fi de MoveEye.', 'Nelle vicinanze ti colleghi direttamente al Wi-Fi di MoveEye.', 'En la vischinanza ta colleghas ti directamain cun il WLAN agen da MoveEye.', "Nearby, you connect directly to MoveEye's own Wi-Fi."),
    'Von unterwegs geht es über einen sicheren Fernzugriff, ohne dass das Gerät offen im Internet steht.': ("En déplacement, cela passe par un accès à distance sécurisé, sans que l'appareil soit exposé sur internet.", "Fuori casa si passa da un accesso remoto sicuro, senza che l'apparecchio sia esposto su internet.", "Sin viadi va quai tras in access a distanza segir, senza che l'apparat stat avert en l'internet.", 'On the go, a secure remote connection is used, without the device being open on the internet.'),
    'Klemmt einmal etwas, zeigt MoveEye einen QR-Code an.': ('Si quelque chose coince, MoveEye affiche un code QR.', 'Se qualcosa non va, MoveEye mostra un codice QR.', "Sch'insatge na funcziunescha betg, mussa MoveEye in code QR.", 'If something gets stuck, MoveEye shows a QR code.'),
    'Mit der Handykamera scannen, und die passende Hilfe öffnet sich – Schritt für Schritt erklärt.': ("Scanne-le avec l'appareil photo du téléphone, et l'aide adaptée s'ouvre – expliquée pas à pas.", "Scansionalo con la fotocamera del telefono e si apre l'aiuto giusto – spiegato passo dopo passo.", "Scannar cun la camera dal telefonin, e l'agid adattà s'avra – explitgà pass per pass.", 'Scan it with your phone camera and the right help opens – explained step by step.'),
    'So musst du nicht lange suchen, was zu tun ist.': ("Ainsi, tu n'as pas à chercher longtemps quoi faire.", 'Così non devi cercare a lungo cosa fare.', 'Uschia na stos ti betg tschertgar ditg tge far.', "So you don't have to search long for what to do."),
    'MoveEye braucht kein Internet und kein Konto.': ("MoveEye n'a besoin ni d'internet ni de compte.", 'MoveEye non ha bisogno né di internet né di un account.', 'MoveEye na dovra nagin internet e nagin conto.', 'MoveEye needs no internet and no account.'),
    'Es macht sein eigenes WLAN, mit dem du dich direkt verbindest – auch mitten im Wald.': ('Il crée son propre Wi-Fi, auquel tu te connectes directement – même en pleine forêt.', 'Crea il proprio Wi-Fi, a cui ti colleghi direttamente – anche in mezzo al bosco.', 'El fa ses agen WLAN, cun il qual ta colleghas ti directamain – era amez il guaud.', 'It creates its own Wi-Fi that you connect to directly – even in the middle of the forest.'),
    'Mit einem LTE-Modul (Zusatz) kommt der Alarm auch per SMS, wenn du weiter weg bist.': ("Avec un module LTE (en option), l'alarme arrive aussi par SMS quand tu es plus loin.", "Con un modulo LTE (extra) l'allarme arriva anche via SMS quando sei più lontano.", "Cun in modul LTE (supplement) vegn l'alarm era per SMS, sche ti es pli lunsch davent.", 'With an LTE module (extra), the alarm also comes by text message when you are farther away.'),
    'MoveEye spricht Deutsch, Französisch, Italienisch, Rätoromanisch und Englisch.': ('MoveEye parle allemand, français, italien, romanche et anglais.', 'MoveEye parla tedesco, francese, italiano, romancio e inglese.', 'MoveEye discurra tudestg, franzos, talian, rumantsch ed englais.', 'MoveEye speaks German, French, Italian, Romansh and English.'),
    'Die Sprache wählst du jederzeit oben auf der Seite und in den Einstellungen.': ('Tu choisis la langue à tout moment en haut de la page et dans les réglages.', 'La lingua si sceglie in qualsiasi momento in alto nella pagina e nelle impostazioni.', 'La lingua tschernas ti da tut temp sisum la pagina ed en las configuraziuns.', 'You can pick the language at any time at the top of the page and in the settings.'),
    'Auch diese Infoseite gibt es in allen fünf Sprachen.': ("Cette page d'info existe aussi dans les cinq langues.", 'Anche questa pagina informativa esiste in tutte e cinque le lingue.', "Era questa pagina d'infurmaziun datti en tut las tschintg linguas.", 'This info page is available in all five languages too.'),
    'Aufstellen': ('Installer', 'Posizionare', 'Metter si', 'Set up'),
    'Auf den Boden stellen, an einen Baum hängen oder aufs Stativ schrauben. Einschalten.': ('Poser au sol, accrocher à un arbre ou visser sur un trépied. Allumer.', 'Appoggiarlo a terra, appenderlo a un albero o avvitarlo sul treppiede. Accendere.', "Metter sin il terren, pender vi d'in planta u stgaffar sin il stativ. Envidar.", 'Put it on the ground, hang it on a tree or screw it onto a tripod. Switch on.'),
    'Verbinden': ('Connecter', 'Collegare', 'Colliar', 'Connect'),
    'Mit dem Handy ins WLAN «MoveEye» und den QR-Code scannen. Eine App braucht es nicht.': ("Connecte le téléphone au Wi-Fi « MoveEye » et scanne le code QR. Aucune app n'est nécessaire.", "Collega il telefono al Wi-Fi «MoveEye» e scansiona il codice QR. Non serve un'app.", 'Cun il telefonin en il WLAN «MoveEye» e scannar il code QR. Ina app na dovri betg.', 'Join the “MoveEye” Wi-Fi with your phone and scan the QR code. No app needed.'),
    'Fertig': ("C'est prêt", 'Fatto', 'Fatg', 'Done'),
    'Schutz einschalten – ab jetzt passt MoveEye auf und meldet sich, wenn jemand kommt.': ("Active la protection – désormais MoveEye veille et te prévient quand quelqu'un arrive.", 'Attiva la protezione – da ora MoveEye fa la guardia e avvisa quando arriva qualcuno.', "Envidar la protecziun – da qua davent fa MoveEye attenziun e s'annunzia, sch'insatgi vegn.", 'Turn on protection – from now on MoveEye keeps watch and alerts you when someone comes.'),
    'Beim ersten Start führt ein kurzer Assistent durch die Einstellungen: Sprache, Name, Push aufs Handy.': ('Au premier démarrage, un court assistant guide à travers les réglages : langue, nom, push sur le téléphone.', 'Al primo avvio un breve assistente guida nelle impostazioni: lingua, nome, push sul telefono.', 'Al emprim start maina in curt assistent tras las configuraziuns: lingua, num, push sin il telefonin.', 'On first start, a short assistant guides you through the settings: language, name, push to your phone.'),
    'Am Tag sieht MoveEye in Farbe. Nachts schaltet es auf Infrarot um: Das unsichtbare Licht leuchtet die Umgebung aus, und die Kamera sieht trotzdem alles – nur ohne Farbe.': ("Le jour, MoveEye voit en couleur. La nuit, il passe à l'infrarouge : la lumière invisible éclaire les alentours et la caméra voit tout – juste sans couleur.", "Di giorno MoveEye vede a colori. Di notte passa all'infrarosso: la luce invisibile illumina i dintorni e la telecamera vede tutto – solo senza colori.", "Il di vesa MoveEye en colurs. La notg mida el sin infracotschen: la glisch nunvisibla illuminescha l'enturn, e la camera vesa tuttina tut – mo senza colurs.", 'By day, MoveEye sees in colour. At night it switches to infrared: the invisible light lights up the surroundings and the camera still sees everything – just without colour.'),
    'Reh am Tag': ('Chevreuil de jour', 'Capriolo di giorno', 'Chavriel il di', 'Deer by day'),
    'Dasselbe Reh nachts im Infrarot': ('Le même chevreuil la nuit, en infrarouge', "Lo stesso capriolo di notte all'infrarosso", 'Il medem chavriel la notg en infracotschen', 'The same deer at night in infrared'),
    '☀️ Tag': ('☀️ Jour', '☀️ Giorno', '☀️ Di', '☀️ Day'),
    '🌙 Nacht · IR': ('🌙 Nuit · IR', '🌙 Notte · IR', '🌙 Notg · IR', '🌙 Night · IR'),
    'Von Tag zu Nacht schieben': ('Glisser du jour à la nuit', 'Scorrere dal giorno alla notte', 'Stuschar dal di a la notg', 'Slide from day to night'),
    'Schieb den Regler nach rechts und sieh, wie aus Tag Nacht wird.': ('Fais glisser le curseur vers la droite et regarde le jour devenir nuit.', 'Sposta il cursore a destra e guarda il giorno diventare notte.', "Stuscha il regulatur a dretga e guarda co ch'il di daventa notg.", 'Move the slider to the right and watch day turn into night.'),
    'Bewegung': ('Mouvement', 'Movimento', 'Moviment', 'Movement'),
    'Im Bild bewegt sich etwas.': ("Quelque chose bouge dans l'image.", "Qualcosa si muove nell'immagine.", 'En il maletg sa mova insatge.', 'Something moves in the picture.'),
    'Kopf dreht': ('La tête tourne', 'La testa gira', 'Il chau sa volva', 'Head turns'),
    'MoveEye dreht den Kopf genau dorthin.': ('MoveEye tourne la tête exactement dans cette direction.', 'MoveEye gira la testa proprio lì.', 'MoveEye volva il chau exactamain là.', 'MoveEye turns its head right there.'),
    'KI prüft': ("L'IA vérifie", "L'IA controlla", 'La IA controllescha', 'AI checks'),
    'Ist es ein Tier, eine Person – oder nur Wind?': ('Est-ce un animal, une personne – ou juste le vent ?', 'È un animale, una persona – o solo vento?', 'Èsi in animal, ina persuna – u mo vent?', 'Is it an animal, a person – or just wind?'),
    'Meldung': ('Alerte', 'Avviso', 'Annunzia', 'Message'),
    'Nur bei echtem Besuch: Bild aufs Handy.': ('Seulement pour une vraie visite : image sur le téléphone.', 'Solo per una vera visita: immagine sul telefono.', 'Mo tar ina vaira visita: maletg sin il telefonin.', 'Only for a real visit: picture to your phone.'),
    'Das Ganze dauert etwa eine Sekunde. Wind, Regen oder ein Schatten fallen schon im dritten Schritt heraus – darum gibt es kaum Fehlalarme.': ("Le tout prend environ une seconde. Le vent, la pluie ou une ombre sont écartés dès la troisième étape – c'est pourquoi il n'y a presque pas de fausses alarmes.", "Il tutto dura circa un secondo. Vento, pioggia o un'ombra vengono scartati già al terzo passo – per questo i falsi allarmi sono rari.", 'Il tut dura circa ina secunda. Vent, plievgia u ina sumbriva crodan gia en il terz pass – perquai datti strusch fauss alarms.', "The whole thing takes about a second. Wind, rain or a shadow drop out at the third step – that's why there are hardly any false alarms."),
    'So steuerst du MoveEye auf dem Handy: Zieh den Joystick, und der Kopf dreht sich. Das Bild zeigt, was die Kamera dabei sieht.': ("Voici comment diriger MoveEye sur le téléphone : tire le joystick et la tête tourne. L'image montre ce que voit la caméra.", "Ecco come comandi MoveEye sul telefono: muovi il joystick e la testa gira. L'immagine mostra cosa vede la telecamera.", 'Uschia manischeschas ti MoveEye sin il telefonin: Trai il joystick, ed il chau sa volva. Il maletg mussa tge che la camera vesa.', 'This is how you steer MoveEye on your phone: drag the joystick and the head turns. The picture shows what the camera sees.'),
    'Joystick': ('Joystick', 'Joystick', 'Joystick', 'Joystick'),
    'Schwenken 0° · Neigen 0°': ('Pivoter 0° · Incliner 0°', 'Rotazione 0° · Inclinazione 0°', 'Volver 0° · Inclinar 0°', 'Pan 0° · Tilt 0°'),
    'Schwenken {p}° · Neigen {n}°': ('Pivoter {p}° · Incliner {n}°', 'Rotazione {p}° · Inclinazione {n}°', 'Volver {p}° · Inclinar {n}°', 'Pan {p}° · Tilt {n}°'),
    'MoveEye hat eine eigene Spielecke mit kleinen Spielen fürs Handy.': ('MoveEye a son propre coin jeux avec de petits jeux pour le téléphone.', 'MoveEye ha un proprio angolo giochi con piccoli giochi per il telefono.', 'MoveEye ha in agen chantun da gieus cun pitschens gieus per il telefonin.', 'MoveEye has its own games corner with small games for your phone.'),
    'Gespielt wird im Browser, allein oder gegeneinander – praktisch an einem Regentag im Zelt oder am Abend mit Freunden.': ('On joue dans le navigateur, seul ou les uns contre les autres – pratique un jour de pluie sous la tente ou le soir entre amis.', "Si gioca nel browser, da soli o uno contro l'altro – comodo in un giorno di pioggia in tenda o la sera con gli amici.", "Ins giova en il navigatur, sulet u in cunter l'auter – pratic en in di da plievgia en il tenda u la saira cun amis.", 'Games run in the browser, alone or against each other – handy on a rainy day in the tent or in the evening with friends.'),
    'Dazu kommen Spiele, bei denen die Kamera mitspielt.': ('Il y a aussi des jeux où la caméra participe.', 'In più ci sono giochi in cui partecipa anche la telecamera.', 'Latiers vegnan gieus, nua che la camera giova cun.', 'Plus games in which the camera joins in.'),
    'Im digitalen Rucksack plant ihr gemeinsam, was mit muss.': ("Dans le sac à dos numérique, vous planifiez ensemble ce qu'il faut emporter.", 'Nello zaino digitale pianificate insieme cosa portare.', 'En il satgados digital planisais vus ensemen tge che sto vegnir cun.', 'In the digital backpack you plan together what needs to come along.'),
    'Packlisten lassen sich teilen und abhaken, so vergisst niemand den Kocher.': ("Les listes de bagages se partagent et se cochent, ainsi personne n'oublie le réchaud.", 'Le liste dei bagagli si possono condividere e spuntare, così nessuno dimentica il fornellino.', 'Glistas da pachetar sa laschan parter e marcar, uschia na emblida nagin il cuschinet.', 'Packing lists can be shared and ticked off, so nobody forgets the stove.'),
    'Wer etwas übrig hat, bietet es zum Tauschen an – alles im eigenen WLAN von MoveEye, ohne Internet.': ("Qui a quelque chose en trop le propose à l'échange – le tout sur le propre Wi-Fi de MoveEye, sans internet.", 'Chi ha qualcosa in più lo offre in scambio – tutto nel Wi-Fi di MoveEye, senza internet.', "Tgi ch'ha insatge da memia, l'offra per barattar – tut en il WLAN agen da MoveEye, senza internet.", "Anyone with something spare offers it for swapping – all on MoveEye's own Wi-Fi, without internet."),
    'Blinki ist der Assistent von MoveEye.': ("Blinki est l'assistant de MoveEye.", "Blinki è l'assistente di MoveEye.", "Blinki è l'assistent da MoveEye.", "Blinki is MoveEye's assistant."),
    'Du kannst ihm Fragen stellen, schriftlich oder mit der Stimme, zum Beispiel «Wer war letzte Nacht da?».': ('Tu peux lui poser des questions, par écrit ou à la voix, par exemple « Qui est passé la nuit dernière ? ».', 'Puoi fargli domande, per scritto o a voce, per esempio «Chi è passato la notte scorsa?».', 'Ti pos al far dumondas, en scrit u cun la vusch, per exempel «Tgi è stà qua la notg passada?».', 'You can ask it questions, in writing or by voice, for example “Who was here last night?”.'),
    'Im Sprechmodus antwortet er kurz und knapp, im Textmodus ausführlich – und zeigt dabei ein freundliches Gesicht.': ('En mode parole, il répond brièvement, en mode texte en détail – avec un visage sympathique.', 'In modalità voce risponde in breve, in modalità testo in modo esauriente – mostrando un volto simpatico.', 'En il modus da discurrer respunda el curt, en il modus da text detaglià – e mussa en quai ina fatscha amiaivla.', 'In speech mode it answers briefly, in text mode in detail – and shows a friendly face.'),
    'MoveEye kann man selber bauen.': ('On peut construire MoveEye soi-même.', 'MoveEye si può costruire da sé.', 'MoveEye po ins construir sez.', 'You can build MoveEye yourself.'),
    'Die Werkstatt zeigt Schritt für Schritt Teileliste, Einkauf, 3D-Druck, Verkabelung und Inbetriebnahme – mit Bildern, Pin-Belegung und Stromlaufplan.': ("L'atelier montre pas à pas la liste des pièces, les achats, l'impression 3D, le câblage et la mise en service – avec images, brochage et schéma électrique.", "L'officina mostra passo dopo passo elenco dei pezzi, acquisti, stampa 3D, cablaggio e messa in funzione – con immagini, piedinatura e schema elettrico.", "L'ufficina mussa pass per pass la glista da parts, la cumpra, la stampa 3D, il cabladi e la messa en funcziun – cun maletgs, occupaziun dals pins e schema electric.", 'The workshop shows step by step the parts list, shopping, 3D printing, wiring and commissioning – with pictures, pinout and circuit diagram.'),
    'Die Druckdateien gibt es als Bausatz zum Herunterladen.': ("Les fichiers d'impression sont disponibles en kit à télécharger.", 'I file di stampa sono disponibili come kit da scaricare.', 'Las datotecas da stampa datti sco kit da telechargiar.', 'The print files are available as a kit to download.'),
    'MoveEye versteht einfache Funksignale.': ('MoveEye comprend des signaux radio simples.', 'MoveEye capisce semplici segnali radio.', 'MoveEye chapescha simpels signals radio.', 'MoveEye understands simple radio signals.'),
    'Eine Funkklingel kann einen Alarm auslösen oder melden, dass jemand da ist.': ("Une sonnette radio peut déclencher une alarme ou signaler que quelqu'un est là.", "Un campanello radio può far scattare un allarme o segnalare che c'è qualcuno.", "In scalin radio po relaschar in alarm u annunziar ch'insatgi è qua.", 'A radio doorbell can trigger an alarm or report that someone is there.'),
    'Mit einem Flipper Zero lässt sich MoveEye sogar fernbedienen – zum Beispiel den Schutz ein- und ausschalten.': ('Avec un Flipper Zero, on peut même télécommander MoveEye – par exemple activer et désactiver la protection.', 'Con un Flipper Zero MoveEye si può persino comandare a distanza – per esempio attivare e disattivare la protezione.', 'Cun in Flipper Zero po ins schizunt telecumandar MoveEye – per exempel envidar e stizzar la protecziun.', 'With a Flipper Zero you can even control MoveEye remotely – for example turn protection on and off.'),
    '2 Servos: schwenken 180° (±90°), bis 280° je nach Servo, neigen ±60°, robustes Gehäuse aus dem 3D-Drucker mit Gewindeeinsätzen und Akkuklappe unten': ("2 servos : pivoter 180° (±90°), jusqu'à 280° selon le servo, incliner ±60°, boîtier robuste imprimé en 3D avec inserts filetés et trappe de batterie en dessous", '2 servo: rotazione 180° (±90°), fino a 280° secondo il servo, inclinazione ±60°, robusto involucro stampato in 3D con inserti filettati e sportello batteria sotto', "2 servos: volver 180° (±90°), fin 280° tenor il servo, inclinar ±60°, chaschuna robusta da la stampa 3D cun inserziuns da vit e clap d'accu sut", '2 servos: pan 180° (±90°), up to 280° depending on the servo, tilt ±60°, sturdy 3D-printed housing with threaded inserts and battery flap underneath'),
    'Grösse': ('Taille', 'Dimensioni', 'Grondezza', 'Size'),
    'ca. 17 × 15 × 18 cm (B × T × H, mit Kopf)': ('env. 17 × 15 × 18 cm (l × p × h, avec la tête)', 'ca. 17 × 15 × 18 cm (L × P × A, con la testa)', 'ca. 17 × 15 × 18 cm (L × P × A, cun chau)', 'approx. 17 × 15 × 18 cm (W × D × H, with head)'),
    'Gewicht': ('Poids', 'Peso', 'Pais', 'Weight'),
    'ca. 1,1 kg mit Akku, ca. 0,7 kg ohne': ('env. 1,1 kg avec batterie, env. 0,7 kg sans', 'ca. 1,1 kg con batteria, ca. 0,7 kg senza', 'ca. 1,1 kg cun accu, ca. 0,7 kg senza', 'approx. 1.1 kg with battery, approx. 0.7 kg without'),
    'Laufzeit': ('Autonomie', 'Autonomia', 'Durada', 'Runtime'),
    'ca. 8–10 Stunden mit Akku (berechnet), länger im Stromsparmodus und mit Solar': ('env. 8 à 10 heures avec batterie (calculé), plus en mode économie et avec le solaire', 'ca. 8–10 ore con batteria (calcolato), di più in risparmio energetico e con il solare', 'ca. 8–10 uras cun accu (calculà), pli ditg en il modus da spargn e cun solar', 'approx. 8–10 hours with battery (calculated), longer in power-saving mode and with solar'),
    'Wetter': ('Météo', 'Meteo', 'Aura', 'Weather'),
    'regengeschützt, dazu eine Transport-Haube': ('protégé contre la pluie, avec une housse de transport', 'protetto dalla pioggia, con una copertura per il trasporto', 'protegì cunter la plievgia, cun ina cuverta da transport', 'rain-protected, plus a transport cover'),
})


# ---- languages of v2: runs in <head>, before the script of the page (T2 for the texts the script writes) -------------------------
INFO2_I18N_JS = r"""
(function () {
  var TX = window.MW2TX || {}, LS = ["de", "fr", "it", "rm", "en"], d = document;
  function pick() {
    var l = ""; try { l = localStorage.getItem("mw-lang") || ""; } catch (e) {}
    if (LS.indexOf(l) < 0) { var nl = (navigator.language || "de").slice(0, 2).toLowerCase(); l = LS.indexOf(nl) >= 0 ? nl : (nl === "gsw" ? "de" : "en"); }
    return l;
  }
  var L = pick(); d.documentElement.lang = L;
  function look(s) { return L !== "de" && TX[L] && TX[L][s] || null; }
  window.T2 = function (s, o) { var t = look(s) || s; return String(t).replace(/\{(\w+)\}/g, function (m, k) { return o && k in o ? o[k] : m; }); };
  var orig = new WeakMap(), oatt = new WeakMap(), ATT = ["alt", "aria-label", "title", "placeholder", "data-title"];
  var SKIP = "script,style,#osd,#motTx,#egg,.af,.af-n,[data-t=alle] b,#gv,#gv-top,#lng2";
  function tr(s) { var m = /^(\s*)([\s\S]*?)(\s*)$/.exec(s), t = look(m[2]); return t ? m[1] + t + m[3] : s; }
  function walk(root) {
    var it = d.createTreeWalker(root, 5), n;                 // elements and texts, also inside <template>
    while ((n = it.nextNode())) {
      if (n.nodeType === 3) {
        var p = n.parentElement; if (!p || p.closest(SKIP)) continue;
        if (!orig.has(n)) orig.set(n, n.nodeValue);
        var v = tr(orig.get(n)); if (n.nodeValue !== v) n.nodeValue = v;
      } else {
        if (n.closest(SKIP)) continue;
        var a = oatt.get(n);
        if (!a) { a = {}; ATT.forEach(function (k) { if (n.hasAttribute(k)) a[k] = n.getAttribute(k); }); oatt.set(n, a); }
        for (var k in a) { var w = tr(a[k]); if (n.getAttribute(k) !== w) n.setAttribute(k, w); }
        if (n.tagName === "TEMPLATE") walk(n.content);
      }
    }
  }
  function setLang(l) {
    if (LS.indexOf(l) < 0) return;
    L = l; d.documentElement.lang = l;
    try { localStorage.setItem("mw-lang", l); } catch (e) {}
    walk(d.documentElement);
    var s = d.getElementById("lng2"); if (s) s.value = l;
    d.dispatchEvent(new CustomEvent("mw-lang", {detail: l}));
  }
  window.MW2Lang = setLang;
  d.addEventListener("DOMContentLoaded", function () {
    var s = d.getElementById("lng2"); if (s) s.addEventListener("change", function () { setLang(s.value); });
    setLang(L);
  });
})();
"""

# ---- switch and vote: in both pages (v1 and v2), each in its language (v1: de, fr, it, en; v2: also rm) -----------------------
GV_CSS = r"""
#gv-top{position:relative;z-index:31;display:flex;justify-content:center;gap:8px;flex-wrap:wrap;align-items:center;padding:7px 12px;
  background:#0d1526;border-bottom:1px solid rgba(255,255,255,.12);font:500 13px/1.3 system-ui,-apple-system,sans-serif;color:#b9c6da}
#gv-top b{color:#eef3fa;font-weight:700}
#gv-top a,#gv .gv-sw{color:#f0a540;font-weight:700;text-decoration:none;border-bottom:1px solid rgba(240,165,64,.45)}
#gv{position:relative;z-index:2;box-sizing:border-box;max-width:620px;margin:28px auto 22px;padding:18px 18px 16px;border-radius:20px;
  border:1px solid rgba(255,255,255,.14);background:rgba(17,27,46,.92);color:#e9eef7;font:16px/1.45 system-ui,-apple-system,sans-serif}
#gv *{box-sizing:border-box}
#gv h2{margin:0;font-size:21px;line-height:1.2;color:#eef3fa;letter-spacing:-.01em}
#gv .gv-hd{display:flex;align-items:center;gap:10px;width:100%;min-height:48px;margin:0;padding:4px 0;border:0;background:none;color:inherit;
  font-family:inherit;font-size:inherit;font-weight:inherit;line-height:inherit;letter-spacing:inherit;text-align:left;cursor:pointer}
#gv .gv-hd span:first-child{flex:1}
#gv .gv-ar{flex:none;color:#f0a540;font-size:24px;line-height:1;transition:transform .25s ease}
#gv .gv-hd[aria-expanded=true] .gv-ar{transform:rotate(180deg)}
#gv .gv-bd{padding-top:6px}
#gv .gv-bd[hidden]{display:none}
#gv .gv-sw{display:inline-block;margin-top:10px}
@media (prefers-reduced-motion:reduce){#gv .gv-ar{transition:none}}
body.still #gv .gv-ar{transition:none}
#gv p{margin:0 0 10px;color:#b9c6da;font-size:15px}
#gv .gv-b{display:flex;gap:8px;margin:10px 0}
#gv .gv-b button{flex:1;min-height:52px;border-radius:14px;border:1px solid rgba(255,255,255,.18);background:#141d31;color:#e9eef7;
  font-family:inherit;font-size:15px;font-weight:700;line-height:1.2;cursor:pointer;padding:6px 8px}
#gv .gv-b button small{display:block;font-weight:500;font-size:12px;color:#9fb0c8;margin-top:3px}
#gv .gv-b button[aria-pressed=true]{background:#f0a540;color:#1b1205;border-color:#f0a540}
#gv .gv-b button[aria-pressed=true] small{color:#3a2a0e}
#gv label{display:block;font-size:14px;color:#b9c6da;margin:4px 0}
#gv textarea{display:block;width:100%;min-height:76px;margin-top:5px;border-radius:12px;border:1px solid rgba(255,255,255,.18);background:#0b1220;
  color:#e9eef7;font-family:inherit;font-size:16px;line-height:1.4;padding:10px 12px;resize:vertical}
#gv .gv-go{min-height:48px;margin-top:10px;padding:0 20px;border-radius:999px;border:0;background:#f0a540;color:#1b1205;font-family:inherit;font-size:16px;font-weight:700;cursor:pointer}
#gv .gv-go:disabled{opacity:.6;cursor:default}
#gv .gv-n{min-height:1.3em;margin:8px 0 0;font-weight:600;color:#6fe3a0}
#gv .gv-n.err{color:#ff9a8b}
#gv .gv-p{font-size:12.5px;color:#8d9bb3;margin:10px 0 0}
#gv .gv-ch{font-size:12px;color:#8d9bb3;text-align:right;margin-top:3px}
#gv button:focus-visible,#gv textarea:focus-visible,#gv a:focus-visible,#gv-top a:focus-visible{outline:3px solid #4fc6e0;outline-offset:2px}
"""

GV_JS = r"""
(function () {
  var VER = __VER__, MAXC = __MAXC__, d = document;
  var T = {
    de: {top1: "Version 1 (bisher)", top2: "Version 2 (neu)", sw1: "Bisherige Version ansehen →", sw2: "Neue Version ansehen →",
         h: "Welche Version gefällt dir besser?", p: "Wir probieren zwei Versionen dieser Seite aus. Sag uns, welche dir besser gefällt.",
         b1: "Version 1", b1s: "bisher", b2: "Version 2", b2s: "neu", here: "· du bist hier", c: "Kommentar (freiwillig)",
         ph: "Was gefällt dir, was fehlt?", go: "Stimme abgeben", pick: "Bitte zuerst eine Version wählen.",
         ok: "✓ Danke! Deine Stimme ist angekommen.", many: "Zu viele Stimmen von hier – bitte später nochmals.",
         err: "Senden ging nicht – bitte später nochmals.", done: "✓ Danke, du hast schon abgestimmt – du kannst deine Stimme ändern.", chg: "Stimme ändern", okc: "✓ Deine Stimme ist geändert.",
         priv: "Gespeichert werden nur Zeit, Wahl und Kommentar – kein Name, keine IP-Adresse. Bitte keine persönlichen Angaben in den Kommentar.",
         left: "noch {n} Zeichen"},
    fr: {top1: "Version 1 (précédente)", top2: "Version 2 (nouvelle)", sw1: "Voir la version précédente →", sw2: "Voir la nouvelle version →",
         h: "Quelle version préfères-tu ?", p: "Nous testons deux versions de cette page. Dis-nous laquelle tu préfères.",
         b1: "Version 1", b1s: "précédente", b2: "Version 2", b2s: "nouvelle", here: "· tu es ici", c: "Commentaire (facultatif)",
         ph: "Qu'est-ce qui te plaît, qu'est-ce qui manque ?", go: "Voter", pick: "Choisis d'abord une version.",
         ok: "✓ Merci ! Ton vote est bien arrivé.", many: "Trop de votes depuis ici – réessaie plus tard.",
         err: "L'envoi n'a pas marché – réessaie plus tard.", done: "✓ Merci, tu as déjà voté – tu peux modifier ton vote.", chg: "Modifier mon vote", okc: "✓ Ton vote est modifié.",
         priv: "Seuls l'heure, le choix et le commentaire sont enregistrés – ni nom ni adresse IP. Merci de ne pas mettre d'informations personnelles dans le commentaire.",
         left: "encore {n} caractères"},
    it: {top1: "Versione 1 (finora)", top2: "Versione 2 (nuova)", sw1: "Vedi la versione precedente →", sw2: "Vedi la nuova versione →",
         h: "Quale versione ti piace di più?", p: "Stiamo provando due versioni di questa pagina. Dicci quale ti piace di più.",
         b1: "Versione 1", b1s: "finora", b2: "Versione 2", b2s: "nuova", here: "· sei qui", c: "Commento (facoltativo)",
         ph: "Cosa ti piace, cosa manca?", go: "Vota", pick: "Scegli prima una versione.",
         ok: "✓ Grazie! Il tuo voto è arrivato.", many: "Troppi voti da qui – riprova più tardi.",
         err: "Invio non riuscito – riprova più tardi.", done: "✓ Grazie, hai già votato – puoi cambiare il tuo voto.", chg: "Cambia voto", okc: "✓ Il tuo voto è cambiato.",
         priv: "Vengono salvati solo ora, scelta e commento – nessun nome, nessun indirizzo IP. Per favore niente dati personali nel commento.",
         left: "ancora {n} caratteri"},
    rm: {top1: "Versiun 1 (fin ussa)", top2: "Versiun 2 (nova)", sw1: "Guardar la versiun fin ussa →", sw2: "Guardar la versiun nova →",
         h: "Tge versiun ta plascha meglier?", p: "Nus empruvain duas versiuns da questa pagina. Di a nus, tgenina che ta plascha meglier.",
         b1: "Versiun 1", b1s: "fin ussa", b2: "Versiun 2", b2s: "nova", here: "· ti es qua", c: "Commentari (facultativ)",
         ph: "Tge ta plascha, tge manca?", go: "Votar", pick: "Tscherna per plaschair l'emprim ina versiun.",
         ok: "✓ Grazia! Tia vusch è arrivada.", many: "Memia bleras vuschs da qua – emprova pli tard anc ina giada.",
         err: "Trametter n'è betg reussì – emprova pli tard anc ina giada.", done: "✓ Grazia, ti has gia votà – ti pos midar tia vusch.", chg: "Midar la vusch", okc: "✓ Tia vusch è midada.",
         priv: "Memorisà vegnan mo l'ura, la tscherna ed il commentari – nagin num, nagina adressa IP. Per plaschair naginas indicaziuns persunalas en il commentari.",
         left: "anc {n} caracters"},
    en: {top1: "Version 1 (so far)", top2: "Version 2 (new)", sw1: "See the previous version →", sw2: "See the new version →",
         h: "Which version do you like better?", p: "We are trying out two versions of this page. Tell us which one you like better.",
         b1: "Version 1", b1s: "so far", b2: "Version 2", b2s: "new", here: "· you are here", c: "Comment (optional)",
         ph: "What do you like, what is missing?", go: "Vote", pick: "Please choose a version first.",
         ok: "✓ Thank you! Your vote has arrived.", many: "Too many votes from here – please try again later.",
         err: "Sending failed – please try again later.", done: "✓ Thank you, you have already voted – you can change your vote.", chg: "Change vote", okc: "✓ Your vote has been changed.",
         priv: "Only the time, the choice and the comment are stored – no name, no IP address. Please no personal details in the comment.",
         left: "{n} characters left"}
  };
  var L = function () { var l = (d.documentElement.lang || "de").slice(0, 2); return T[l] || T.en; };
  var other = VER === 2 ? 1 : 2, href = "/info/?v=" + other, choice = 0, voted = false;
  var myT = 0; try { voted = localStorage.getItem("mw-gv-voted") === "1"; myT = +(localStorage.getItem("mw-gv-t") || 0); } catch (e) {}   // 4.86.1: one vote per device, changeable
  var top = d.createElement("div"); top.id = "gv-top";
  top.innerHTML = '<b id="gv-tv"></b><a id="gv-ta"></a>'; top.querySelector("a").href = href;
  var box = d.createElement("section"); box.id = "gv"; box.setAttribute("aria-labelledby", "gv-h");
  box.innerHTML = '<h2><button type="button" class="gv-hd" id="gv-hd" aria-expanded="false" aria-controls="gv-bd">'
    + '<span id="gv-h"></span><span class="gv-ar" aria-hidden="true">▾</span></button></h2>'
    + '<div class="gv-bd" id="gv-bd" hidden><p id="gv-p"></p><div class="gv-b" role="group" aria-labelledby="gv-h">'
    + '<button type="button" data-v="1" aria-pressed="false"><span></span><small></small></button>'
    + '<button type="button" data-v="2" aria-pressed="false"><span></span><small></small></button></div>'
    + '<label for="gv-c" id="gv-cl"></label><textarea id="gv-c" maxlength="' + MAXC + '"></textarea><div class="gv-ch" id="gv-ch"></div>'
    + '<button type="button" class="gv-go" id="gv-go"></button><p class="gv-n" id="gv-n" role="status" aria-live="polite"></p>'
    + '<p class="gv-p" id="gv-pp"></p></div><a class="gv-sw" id="gv-sw"></a>';     // the switch stays outside the folded part
  box.querySelector("#gv-sw").href = href;
  var $ = function (id) { return d.getElementById(id); };
  function paint() {
    var t = L();
    $("gv-tv").textContent = VER === 2 ? t.top2 : t.top1; $("gv-ta").textContent = VER === 2 ? t.sw1 : t.sw2;
    $("gv-h").textContent = t.h; $("gv-p").textContent = t.p; $("gv-cl").textContent = t.c; $("gv-c").placeholder = t.ph;
    $("gv-go").textContent = voted ? t.chg : t.go; $("gv-pp").textContent = t.priv; $("gv-sw").textContent = VER === 2 ? t.sw1 : t.sw2;
    box.querySelectorAll(".gv-b button").forEach(function (b) {
      var v = +b.dataset.v; b.querySelector("span").textContent = v === 1 ? t.b1 : t.b2;
      b.querySelector("small").textContent = (v === 1 ? t.b1s : t.b2s) + (v === VER ? " " + t.here : "");
    });
    $("gv-ch").textContent = t.left.replace("{n}", MAXC - $("gv-c").value.length);
    if (voted && !$("gv-n").dataset.k) { $("gv-n").textContent = t.done; }
    else if ($("gv-n").dataset.k) $("gv-n").textContent = t[$("gv-n").dataset.k];
  }
  function note(k, bad) { var n = $("gv-n"); n.dataset.k = k; n.className = "gv-n" + (bad ? " err" : ""); n.textContent = L()[k]; }
  function setup() {
    var body = d.body; if (!body || $("gv")) return;
    body.insertBefore(top, body.firstChild);
    var f = d.querySelector("footer"); if (f && f.parentNode) f.parentNode.insertBefore(box, f); else body.appendChild(box);
    box.querySelectorAll(".gv-b button").forEach(function (b) { b.addEventListener("click", function () {
      choice = +b.dataset.v; box.querySelectorAll(".gv-b button").forEach(function (x) { x.setAttribute("aria-pressed", String(x === b)); }); }); });
    $("gv-c").addEventListener("input", paint);
    $("gv-hd").addEventListener("click", function () {        // closed by default (owner 13.12.2026): the whole line opens / closes
      var open = $("gv-hd").getAttribute("aria-expanded") !== "true";
      $("gv-hd").setAttribute("aria-expanded", String(open)); $("gv-bd").hidden = !open;
    });
    $("gv-go").addEventListener("click", async function () {
      if (!choice) { note("pick", true); return; }
      var go = $("gv-go"); go.disabled = true;
      try {
        var r = await fetch("/info/vote", {method: "POST", headers: {"Content-Type": "application/json"},
                                           body: JSON.stringify({v: choice, c: $("gv-c").value.slice(0, MAXC), page: VER, t: myT || undefined})});
        if (r.ok) { var j = {}; try { j = await r.json(); } catch (e) {} note(j.changed ? "okc" : "ok"); $("gv-c").value = ""; voted = true;
          if (j.t) myT = j.t; try { localStorage.setItem("mw-gv-voted", "1"); if (myT) localStorage.setItem("mw-gv-t", String(myT)); } catch (e) {} paint(); }
        else note(r.status === 429 ? "many" : "err", true);
      } catch (e) { note("err", true); }
      go.disabled = false;
    });
    paint();
  }
  d.addEventListener("mw-lang", function () { setTimeout(paint, 0); });
  if (d.readyState === "loading") d.addEventListener("DOMContentLoaded", setup); else setup();
})();
"""


def gv_path():
    return os.path.join(DATA_DIR, "gaesteseite", "stimmen.json")


def gv_load():
    try:
        with open(gv_path(), encoding="utf-8") as f:
            d = json.load(f)
    except (OSError, ValueError):
        return []
    return [x for x in d if isinstance(x, dict) and x.get("v") in (1, 2)] if isinstance(d, list) else []


def _gv_save(lst):
    p = gv_path(); os.makedirs(os.path.dirname(p), exist_ok=True); t = p + ".tmp"
    with open(t, "w", encoding="utf-8") as f:
        json.dump(lst[-GV_MAX:], f, ensure_ascii=False)
    os.replace(t, p)


def gv_clean(c):
    """the free comment: no control characters (except new line), no markup, at most GV_COMMENT_MAX characters"""
    c = re.sub(r"[\x00-\x09\x0b-\x1f\x7f<>]", "", str(c or "")).replace("\r", "")
    return re.sub(r"\n{3,}", "\n\n", c).strip()[:GV_COMMENT_MAX]


def gv_rate_ok(ip, now=None, kind="vote"):
    """at most GV_RATE_ONE votes per device and GV_RATE_ALL per hour; the IP only as a salted hash, only in memory.
    kind «chg» (4.86.1): changes of the own vote, GV_RATE_CHG per device and hour, apart from the new votes"""
    now = now or time.time()
    k = hashlib.sha256(_GV_SALT + str(ip or "?").encode()).hexdigest()[:20]
    R = _GV_RATE_C if kind == "chg" else _GV_RATE
    with _GV_LOCK:
        for kk in list(R):
            R[kk] = [x for x in R[kk] if now - x < 3600]
            if not R[kk]:
                del R[kk]
        if kind == "chg":
            if len(R.get(k, [])) >= GV_RATE_CHG:
                return False
        elif len(R.get(k, [])) >= GV_RATE_ONE or sum(len(v) for v in R.values()) >= GV_RATE_ALL:
            return False
        R.setdefault(k, []).append(now)
    return True


_GV_RATE_C = {}                                                # 4.86.1: changes of the own vote (hash of the IP -> times), only in memory


def gv_change(t, v, c=""):
    """4.86.1: the device changes its own vote (found by its «t»): new choice and comment, same entry -> the entry or None"""
    try:
        v = int(v); t = float(t)
    except (TypeError, ValueError):
        return None
    if v not in (1, 2):
        return None
    with _GV_LOCK:
        lst = gv_load()
        for x in lst:
            if x.get("t") == t:
                x["v"] = v; x["c"] = gv_clean(c)
                _gv_save(lst)
                return dict(x)
    return None


def gv_add(v, c=""):
    """one vote {t, v, c} - nothing else (no IP, no name, no language); -> the entry or None"""
    try:
        v = int(v)
    except (TypeError, ValueError):
        return None
    if v not in (1, 2):
        return None
    with _GV_LOCK:
        lst = gv_load()
        t = round(time.time(), 3)
        while any(x.get("t") == t for x in lst):
            t = round(t + 0.001, 3)
        e = {"t": t, "v": v, "c": gv_clean(c)}
        lst.append(e); _gv_save(lst)
    return e


def gv_uncomment(t):
    """only the comment goes, the vote still counts (owner 13.12.2026) -> True if found"""
    with _GV_LOCK:
        lst = gv_load(); hit = False
        for x in lst:
            if x.get("t") == t and x.get("c"):
                x["c"] = ""; hit = True
        if hit:
            _gv_save(lst)
    return hit


def gv_delete(t=None):
    with _GV_LOCK:
        lst = gv_load()
        new = [] if t is None else [x for x in lst if x.get("t") != t]
        _gv_save(new)
    return len(lst) - len(new)


def gv_state():
    lst = gv_load()
    cnt = {"1": sum(1 for x in lst if x["v"] == 1), "2": sum(1 for x in lst if x["v"] == 2)}
    com = [x for x in lst if x.get("c")][::-1][:300]
    return {"ok": True, "standard": info_ver("x"), "has_v2": bool(globals().get("INFO2_HTML_GZ")), "info_on": bool(CFG.get("info_page")),
            "counts": cnt, "total": len(lst), "comments": com}


def info2_tx_json():
    """the dictionary of v2 for the page: {lang: {German: text}} (once per program run)"""
    if "j" not in _GV_TXC:
        out = {L: {} for L in ("fr", "it", "rm", "en")}
        for de, v in INFO2_TX.items():
            for L, x in zip(("fr", "it", "rm", "en"), v):
                if x:
                    out[L][de] = x
        _GV_TXC["j"] = json.dumps(out, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")
    return _GV_TXC["j"]


# the footer of v1 names the vote (owner 13.12.2026; its addition about the stored language stays). Only on MoveEye, where the
# vote is - the page on the web space (639zzzh) has no vote and keeps its footer. v1 has no Romansh (rm sees German).
GV_V1_FOOT = (
    ("Diese Seite sammelt nichts über dich.", "Diese Seite sammelt nichts über dich – ausser dem, was du freiwillig bei der Abstimmung angibst (ohne Name, ohne IP)."),
    ("This page collects nothing about you.", "This page collects nothing about you – except what you choose to give in the vote (no name, no IP)."),
    ("Cette page ne collecte rien sur toi.", "Cette page ne collecte rien sur toi – sauf ce que tu indiques librement lors du vote (sans nom, sans IP)."),
    ("Questa pagina non raccoglie nulla su di te.", "Questa pagina non raccoglie nulla su di te – tranne ciò che indichi liberamente nella votazione (senza nome, senza IP)."),
)


def _if_639zzzzea(h, ver):                                   # INFO_FILTERS (620): languages of v2, switch and vote in both
    if ver == 1 and "ausser dem, was du freiwillig bei der Abstimmung" not in h:
        for a, b in GV_V1_FOOT:
            h = h.replace(a, b)
    if ver == 2 and "window.MW2TX" not in h:
        h = h.replace("</head>", "<script>window.MW2TX=" + info2_tx_json() + ";" + INFO2_I18N_JS + "</script></head>", 1)
    if 'id="gv-css"' not in h:
        h = h.replace("</head>", '<style id="gv-css">' + GV_CSS + "</style></head>", 1)
        js = "<script>" + GV_JS.replace("__VER__", "2" if ver == 2 else "1").replace("__MAXC__", str(GV_COMMENT_MAX)) + "</script>"
        h = h.replace("</body>", js + "</body>", 1) if "</body>" in h else h + js
    return h


INFO_FILTERS.append(_if_639zzzzea)


# 4.85.1 (Besitzer 13.12.2026, iPad: «Ich möchte, dass du den Platz auf der Seite hier auch ausnutzt»): breite Bildschirme nutzen
# die Breite - Kartenreihen als Raster statt seitlich scrollen (ab 700 px 3, ab 900 px 4 pro Zeile, Inhalt bis 1320 px);
# Handy (bis 699 px) wie bisher. Als Filter statt neu gepackter Seite: die gepackte Seite (620a) bleibt Byte für Byte gleich,
# das Repository wächst nicht um die ganze Seite (ablage_test). «html body» geht den Regeln weiter unten in der Seite vor.
INFO2_BREIT_CSS = """@media (min-width:700px){
  html body .rail{display:grid;grid-template-columns:repeat(3,minmax(0,1fr));overflow:visible;scroll-snap-type:none;margin:0;padding:2px 0 10px}
  html body .tile{max-width:none;min-width:0}
}
@media (min-width:900px){
  html body .wrap{max-width:min(1320px,calc(100vw - 64px));padding:0 24px}
  html body .rail{grid-template-columns:repeat(4,minmax(0,1fr))}
}
html.mw-fenster #close2{display:none!important}   /* 4.86.1: in the window of «Mehr» (639zzzzx) only its × - no second ✕ */
html.mw-fenster #gv-top{display:none!important}   /* 4.86.1: in the window no «Version 1 / 2» bar (Besitzer 13.12.2026) */"""


def _if_v2_breit(h, ver):                                     # INFO_FILTERS (620): v2 only
    if ver == 2 and 'id="v2-breit"' not in h:
        h = h.replace("</head>", '<style id="v2-breit">' + INFO2_BREIT_CSS + "</style></head>", 1)
    return h


INFO_FILTERS.append(_if_v2_breit)


def gv_admin(g_):
    return getattr(g_, "role", "admin") == "admin" and not getattr(g_, "appkey", None)


def _639zzzzea_routes(app, reply, body):                     # + 639zzzzea: the vote (public) and its result (admin)
    from flask import request, g

    @app.route("/info/vote", methods=["POST"])
    def info_vote():
        if not CFG.get("info_page"):
            return reply({"error": "closed"}, 404)
        d = body()
        if not isinstance(d, dict) or str(d.get("v")) not in ("1", "2"):
            return reply({"error": "bad"}, 400)
        try:                                                 # 4.86.1: one vote per device - with its «t» the device changes it
            old_t = float(d.get("t") or 0)
        except (TypeError, ValueError):
            old_t = 0
        if old_t and gv_rate_ok(request.remote_addr, kind="chg"):
            e = gv_change(old_t, d.get("v"), d.get("c"))
            if e:
                return reply({"ok": True, "t": e["t"], "changed": True})
        if not gv_rate_ok(request.remote_addr):
            return reply({"error": "too many"}, 429)
        e = gv_add(d.get("v"), d.get("c"))
        return reply({"ok": True, "t": e["t"] if e else 0})

    @app.route("/api/info_versionen", methods=["GET", "POST"])
    def api_info_versionen():
        lang = norm_lang(request.args.get("lang") or CFG.get("lang"))
        if not gv_admin(g):
            if (request.content_length or 0) < 1 << 20:
                request.get_data()
            return reply({"ok": False, "error": tr("Only the administrator can see the votes of the guest page.", lang)}, 403)
        if request.method == "POST":
            d = body() or {}
            a = d.get("action")
            if a == "standard" and str(d.get("v")) in ("1", "2"):
                CFG["info_standard"] = int(d["v"]); save_settings()
                log_event("sys", f"Guest page: guests see version {CFG['info_standard']} first")
            elif a == "uncomment":                           # 🗑 at a comment: only the comment, the vote still counts
                try:
                    gv_uncomment(float(d.get("t")))
                except (TypeError, ValueError):
                    return reply({"ok": False, "error": "bad"}, 400)
            elif a == "clear":
                n = gv_delete(None); log_event("sys", f"Guest page: {n} votes deleted")
            else:
                return reply({"ok": False, "error": "bad"}, 400)
        return reply(gv_state())


ROUTE_HOOKS.append(_639zzzzea_routes)


# ---- the card «Product page for guests» (Werkzeuge, 460): standard version, links, votes ------------------------------------------
GV_TOOLS_JS = r"""
(function () {
  let GK = "";
  const E = (tag, cls, txt) => { const x = document.createElement(tag); if (cls) x.className = cls; if (txt != null) x.textContent = txt; return x; };
  async function gvLoad() {
    let j = null; try { j = await (await fetch("/api/info_versionen", {cache: "no-store"})).json(); } catch (e) {}
    if (j && j.ok) gvPaint(j);
    setTimeout(gvLoad, (typeof SEL !== "undefined" && SEL === "info") ? 8000 : 60000);
  }
  async function gvSet(d) {
    const r = await fetch("/api/info_versionen", {method: "POST", headers: {"Content-Type": "application/json"}, body: JSON.stringify(Object.assign({lang: LANG}, d))})
      .then(x => x.json()).catch(() => null);
    if (r && r.ok) { GK = ""; gvPaint(r); } else if (r && r.error) alert(r.error);
  }
  function gvPaint(j) {
    const box = document.getElementById("gv-box"); if (!box) return;
    const key = JSON.stringify([j.standard, j.has_v2, j.total, j.counts, j.comments.length, j.comments[0] && j.comments[0].t, LANG]);
    if (key === GK) return; GK = key; box.textContent = "";
    box.appendChild(E("h3", "", "🗳 " + t("Guest page: two versions")));
    box.appendChild(E("div", "mut", t("Guests see the version chosen here first; the other stays reachable with a small switch at the top and bottom of the page. Guests can vote which version they like better (optional comment) - only you see the result.")));
    if (!j.has_v2) { box.appendChild(E("div", "mut", t("Version 2 needs the additional data (update)."))); }
    const row = E("label", "opt"); row.style.marginTop = "8px"; row.appendChild(E("span", "", t("Guests see first")));
    const sel = E("select"); sel.id = "gv-std";
    [["2", t("Version 2 (new)")], ["1", t("Version 1 (so far)")]].forEach(([v, n]) => { const o = E("option", "", n); o.value = v; sel.appendChild(o); });
    sel.value = String(j.standard); sel.onchange = () => gvSet({action: "standard", v: sel.value}); row.appendChild(sel); box.appendChild(row);
    const ln = E("div", ""); ln.style.cssText = "display:flex;gap:8px;flex-wrap:wrap;margin:8px 0";
    [["1", t("Open version 1")], ["2", t("Open version 2")]].forEach(([v, n]) => { const a = E("a", "btn sec", "🔗 " + n); a.href = "/info/?v=" + v; a.target = "_blank"; a.id = "gv-open" + v; ln.appendChild(a); });
    box.appendChild(ln);
    const n1 = +j.counts["1"] || 0, n2 = +j.counts["2"] || 0, all = n1 + n2;
    box.appendChild(E("h3", "", "📊 " + t("Votes") + " (" + all + ")"));
    if (!all) box.appendChild(E("div", "mut", t("No votes yet.")));
    else [[1, n1], [2, n2]].forEach(([v, n]) => {
      const r = E("div", ""); r.id = "gv-n" + v; r.style.cssText = "display:grid;grid-template-columns:96px 1fr 64px;gap:8px;align-items:center;margin:4px 0";
      const bar = E("div", ""); bar.style.cssText = "height:12px;border-radius:6px;background:var(--line);overflow:hidden";
      const fill = E("div", ""); fill.style.cssText = "height:100%;background:var(--acc);width:" + Math.round(n / all * 100) + "%"; bar.appendChild(fill);
      r.append(E("b", "", t("Version " + v)), bar, E("span", "", n + " · " + Math.round(n / all * 100) + " %")); box.appendChild(r);
    });
    box.appendChild(E("h3", "", "💬 " + t("Comments") + " (" + j.comments.length + ")"));
    if (!j.comments.length) box.appendChild(E("div", "mut", t("No comments yet.")));
    j.comments.forEach(m => {
      const c = E("div", "gv-com"); c.style.cssText = "border:1px solid var(--line);border-radius:10px;padding:8px 10px;margin:6px 0;display:grid;grid-template-columns:1fr auto;gap:6px;align-items:start";
      const tx = E("div", ""); tx.append(E("div", "mut", new Date(m.t * 1000).toLocaleString() + " · " + t("Version " + m.v)));
      const p = E("div", "", m.c); p.style.whiteSpace = "pre-wrap"; p.style.overflowWrap = "anywhere"; tx.appendChild(p);
      const del = E("button", "sec", "🗑"); del.type = "button"; del.title = del.ariaLabel = t("Delete the comment");
      del.onclick = () => { if (confirm(t("Delete this comment? The vote still counts."))) gvSet({action: "uncomment", t: m.t}); };
      c.append(tx, del); box.appendChild(c);
    });
    if (all) { const b = E("button", "sec", "🗑 " + t("Delete all votes")); b.type = "button"; b.id = "gv-clear"; b.style.marginTop = "8px";
      b.onclick = () => { if (confirm(t("Delete all votes?"))) gvSet({action: "clear"}); }; box.appendChild(b); }
  }
  (async () => { for (let i = 0; i < 30 && !LANG; i++) await new Promise(r => setTimeout(r, 100)); gvLoad(); })();
})();
"""

_GV_TOOLS_ANCHOR = '<div id="info-box" style="margin-top:10px"></div>'


def _pf_639zzzzea(out, active, page):                       # PAGE_FILTERS (510): the card in Werkzeuge → Produktseite für Gäste
    if _GV_TOOLS_ANCHOR in out and 'id="gv-box"' not in out:
        out = out.replace(_GV_TOOLS_ANCHOR, _GV_TOOLS_ANCHOR + '<div id="gv-box" style="margin-top:14px;border-top:1px solid var(--line);padding-top:10px"></div>', 1)
        de = {k: DE.get(k, v[0]) for k, v in _HX_GV.items()}
        out = out.replace("</body>", "<script>Object.assign(I18N.de, " + json.dumps(de, ensure_ascii=False).replace("</", "<\\/") + ");"
                          + GV_TOOLS_JS + "</script></body>", 1)
    return out


PAGE_FILTERS.append(_pf_639zzzzea)

# ---- texts (English key: Deutsch, français, italiano, rumantsch) -----------------------------------------------------------------
_HX_GV = {
    "Guest page: two versions": ("Gästeseite: zwei Versionen", "Page des invités : deux versions", "Pagina per gli ospiti: due versioni",
                                 "Pagina per giasts: duas versiuns"),
    "Guests see the version chosen here first; the other stays reachable with a small switch at the top and bottom of the page. Guests can vote which version they like better (optional comment) - only you see the result.": (
        "Gäste sehen zuerst die hier gewählte Version; die andere bleibt über einen kleinen Umschalter oben und unten auf der Seite erreichbar. Gäste können abstimmen, welche Version ihnen besser gefällt (Kommentar freiwillig) – das Ergebnis siehst nur du.",
        "Les invités voient d'abord la version choisie ici ; l'autre reste accessible par un petit lien en haut et en bas de la page. Les invités peuvent voter pour la version qu'ils préfèrent (commentaire facultatif) – toi seul vois le résultat.",
        "Gli ospiti vedono prima la versione scelta qui; l'altra resta raggiungibile con un piccolo link in alto e in basso nella pagina. Gli ospiti possono votare quale versione preferiscono (commento facoltativo) – il risultato lo vedi solo tu.",
        "Ils giasts vesan l'emprim la versiun tschernida qua; l'autra resta cuntanschibla cun in pitschen midader sisum e giudim la pagina. Ils giasts pon votar tge versiun che als plascha meglier (commentari facultativ) – il resultat vesas mo ti."),
    "Version 2 needs the additional data (update).": ("Version 2 braucht die Zusatzdaten (Update).", "La version 2 a besoin des données supplémentaires (mise à jour).",
                                                      "La versione 2 ha bisogno dei dati aggiuntivi (aggiornamento).", "La versiun 2 dovra las datas supplementaras (actualisaziun)."),
    "Guests see first": ("Gäste sehen zuerst", "Les invités voient d'abord", "Gli ospiti vedono prima", "Ils giasts vesan l'emprim"),
    "Version 2 (new)": ("Version 2 (neu)", "Version 2 (nouvelle)", "Versione 2 (nuova)", "Versiun 2 (nova)"),
    "Version 1 (so far)": ("Version 1 (bisher)", "Version 1 (précédente)", "Versione 1 (finora)", "Versiun 1 (fin ussa)"),
    "Version 1": ("Version 1", "Version 1", "Versione 1", "Versiun 1"),
    "Version 2": ("Version 2", "Version 2", "Versione 2", "Versiun 2"),
    "Open version 1": ("Version 1 öffnen", "Ouvrir la version 1", "Apri la versione 1", "Avrir la versiun 1"),
    "Open version 2": ("Version 2 öffnen", "Ouvrir la version 2", "Apri la versione 2", "Avrir la versiun 2"),
    "Votes": ("Abstimmung", "Votes", "Voti", "Vuschs"),
    "No votes yet.": ("Noch keine Stimmen.", "Pas encore de votes.", "Ancora nessun voto.", "Anc naginas vuschs."),
    "Comments": ("Kommentare", "Commentaires", "Commenti", "Commentaris"),
    "No comments yet.": ("Noch keine Kommentare.", "Pas encore de commentaires.", "Ancora nessun commento.", "Anc nagins commentaris."),
    "Delete the comment": ("Kommentar löschen", "Supprimer le commentaire", "Elimina il commento", "Stizzar il commentari"),
    "Delete this comment? The vote still counts.": ("Diesen Kommentar löschen? Die Stimme zählt weiter.",
                                                    "Supprimer ce commentaire ? Le vote compte toujours.",
                                                    "Eliminare questo commento? Il voto conta ancora.",
                                                    "Stizzar quest commentari? La vusch quinta vinavant."),
    "Delete all votes": ("Alle Stimmen löschen", "Supprimer tous les votes", "Elimina tutti i voti", "Stizzar tut las vuschs"),
    "Delete all votes?": ("Alle Stimmen und Kommentare löschen?", "Supprimer tous les votes et commentaires ?", "Eliminare tutti i voti e i commenti?",
                          "Stizzar tut las vuschs ed ils commentaris?"),
    "Only the administrator can see the votes of the guest page.": (
        "Nur der Administrator sieht die Abstimmung der Gästeseite.", "Seul l'administrateur voit les votes de la page des invités.",
        "Solo l'amministratore vede i voti della pagina per gli ospiti.", "Mo l'administratur vesa las vuschs da la pagina per giasts."),
}
hx_register(_HX_GV)

# ---- the manual: one point at the end of the chapter «System» (all five languages) ---------------------------------------------
GV_HELP_HTML = r"""
de|<li>👋 <b>Gästeseite in zwei Versionen (ab 4.81.0):</b> <code>/info/</code> zeigt Gästen ab Werk die neue Seite (Version 2, mit eigenen Beispielbildern, in fünf Sprachen); die bisherige Seite (Version 1, mit den Paketen und dem Anfrage-Formular) bleibt über einen kleinen Umschalter oben und unten erreichbar, direkt mit <code>/info/?v=1</code> bzw. <code>/info/?v=2</code>. Unten auf beiden Seiten fragt ein Kasten «Welche Version gefällt dir besser?» (ab Werk zugeklappt, die Zeile antippen; Kommentar freiwillig, höchstens 500 Zeichen). Gespeichert werden nur Zeit, Wahl und Kommentar – nie Name oder IP-Adresse; höchstens 3 Stimmen pro Gerät und Stunde. Werkzeuge → «Produktseite für Gäste»: welche Version Gäste zuerst sehen, Zähler und Kommentare (nur der Administrator; 🗑 löscht nur den Kommentar, die Stimme zählt weiter; «Alle Stimmen löschen»). Eigene Fotos gibt es je Version getrennt (Mehr → Homepage → «Produktseite: Bilder», oben Version wählen).</li>
en|<li>👋 <b>Guest page in two versions (from 4.81.0):</b> by default <code>/info/</code> shows guests the new page (version 2, with its own example pictures, in five languages); the previous page (version 1, with the packages and the enquiry form) stays reachable with a small switch at the top and bottom, directly with <code>/info/?v=1</code> or <code>/info/?v=2</code>. At the bottom of both pages a box asks «Which version do you like better?» (closed by default, tap the line; comment optional, at most 500 characters). Only the time, the choice and the comment are stored – never a name or an IP address; at most 3 votes per device and hour. Tools → «Product page for guests»: which version guests see first, counts and comments (administrator only; 🗑 deletes only the comment, the vote still counts; «Delete all votes»). Own photos are kept separately per version (More → Homepage → «Product page: pictures», choose the version at the top).</li>
fr|<li>👋 <b>Page des invités en deux versions (dès 4.81.0) :</b> par défaut, <code>/info/</code> montre aux invités la nouvelle page (version 2, avec ses propres images d'exemple, en cinq langues) ; l'ancienne page (version 1, avec les formules et le formulaire de demande) reste accessible par un petit lien en haut et en bas, directement avec <code>/info/?v=1</code> ou <code>/info/?v=2</code>. En bas des deux pages, un encadré demande «Quelle version préfères-tu ?» (replié par défaut, toucher la ligne ; commentaire facultatif, 500 caractères au maximum). Seuls l'heure, le choix et le commentaire sont enregistrés – jamais de nom ni d'adresse IP ; au maximum 3 votes par appareil et par heure. Outils → «Page produit pour les invités» : quelle version les invités voient d'abord, compteurs et commentaires (administrateur seulement ; 🗑 supprime seulement le commentaire, le vote compte toujours ; «Supprimer tous les votes»). Les photos personnelles sont séparées par version (Plus → Page d'accueil → «Page produit : images», choisir la version en haut).</li>
it|<li>👋 <b>Pagina per gli ospiti in due versioni (da 4.81.0):</b> di serie <code>/info/</code> mostra agli ospiti la nuova pagina (versione 2, con le sue immagini d'esempio, in cinque lingue); la pagina precedente (versione 1, con i pacchetti e il modulo di richiesta) resta raggiungibile con un piccolo link in alto e in basso, direttamente con <code>/info/?v=1</code> o <code>/info/?v=2</code>. In fondo a entrambe le pagine un riquadro chiede «Quale versione ti piace di più?» (chiuso di serie, toccare la riga; commento facoltativo, al massimo 500 caratteri). Vengono salvati solo ora, scelta e commento – mai nome o indirizzo IP; al massimo 3 voti per dispositivo e ora. Strumenti → «Pagina prodotto per gli ospiti»: quale versione vedono prima gli ospiti, conteggi e commenti (solo l'amministratore; 🗑 elimina solo il commento, il voto conta ancora; «Elimina tutti i voti»). Le foto proprie sono separate per versione (Altro → Homepage → «Pagina prodotto: immagini», scegliere la versione in alto).</li>
rm|<li>👋 <b>Pagina per giasts en duas versiuns (a partir da 4.81.0):</b> sco standard mussa <code>/info/</code> als giasts la pagina nova (versiun 2, cun atgens maletgs d'exempel, en tschintg linguas); la pagina fin ussa (versiun 1, cun ils pachets ed il formular da dumonda) resta cuntanschibla cun in pitschen midader sisum e giudim, directamain cun <code>/info/?v=1</code> u <code>/info/?v=2</code>. Giudim sin omaduas paginas dumonda ina chascha «Tge versiun ta plascha meglier?» (sco standard serrada, tutgar la lingia; commentari facultativ, maximalmain 500 caracters). Memorisà vegnan mo l'ura, la tscherna ed il commentari – mai in num u ina adressa IP; maximalmain 3 vuschs per apparat ed ura. Utensils → «Pagina da product per giasts»: tge versiun che giasts vesan l'emprim, dumbraders e commentaris (mo l'administratur; 🗑 stizza mo il commentari, la vusch quinta vinavant; «Stizzar tut las vuschs»). Atgnas fotografias èn separadas per versiun (Dapli → Pagina d'entrada → «Pagina da product: maletgs», tscherner sisum la versiun).</li>
"""


def _help_gv(doc, lang):
    try:
        li = dict(x.split("|", 1) for x in GV_HELP_HTML.strip().split("\n") if "|" in x).get(lang)
    except ValueError:
        li = None
    i = doc.find('<section id="system"')
    j = doc.find("</section>", i) if i >= 0 else -1
    if not li or j < 0 or "/info/?v=1" in doc[i:j]:
        return doc
    k = doc.rfind("</ul>", i, j)
    return doc[:k] + li + doc[k:] if k >= 0 else doc[:j] + "<ul>" + li + "</ul>" + doc[j:]


_gv_en = HELP_PAGE.find('<div lang="en">')
if _gv_en > 0:
    HELP_PAGE = _help_gv(HELP_PAGE[:_gv_en], "de") + _help_gv(HELP_PAGE[_gv_en:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_gv(HELP_X[_L], _L)


# ---- self-test (only for --self-test) ----------------------------------------------------------------------------------------------
def produktseite_abstimmung_selftest():
    import tempfile as _tf
    assert _if_v2_breit in INFO_FILTERS and _if_v2_breit("<head></head>", 2).count('id="v2-breit"') == 1 \
        and _if_v2_breit("<head></head>", 1) == "<head></head>", "639zzzzea: v2 breit (nur v2, einmal)"
    global DATA_DIR
    old, old_std = DATA_DIR, CFG.get("info_standard")
    d = _tf.mkdtemp(prefix="mw_gv_")
    try:
        DATA_DIR = d
        assert all(len(v) == 4 and all(v) for v in INFO2_TX.values()), "v2: every text in fr, it, rm, en"
        if INFO2_HTML_GZ:
            import gzip as _gz, base64 as _b64
            raw = _gz.decompress(_b64.b64decode(INFO2_HTML_GZ)).decode("utf-8")
            for k in re.findall(r"T2\('([^']+)'", raw):
                assert k in INFO2_TX, "v2: T2 text without translation: " + k
            CFG["info_standard"] = 2
            h2 = info_html(); h1 = info_html(1)
            assert "window.MW2TX=" in h2 and 'id="lng2"' in h2 and "__VER__" not in h2 and "var VER = 2" in h2, "v2 with languages and vote"
            assert all(b in h1 for _a, b in GV_V1_FOOT) and h1.count("ausser dem, was du freiwillig") == 1, "footer of v1 names the vote (de, en, fr, it)"
            assert "window.MW2TX=" not in h1 and "var VER = 1" in h1 and 'id="ask"' in h1, "v1 with vote, without the dictionary"
            assert 'aria-expanded="false"' in h2 and '<div class="gv-bd" id="gv-bd" hidden>' in h2, "vote box closed by default"
            assert "ausser dem, was du freiwillig bei der Abstimmung angibst" in h2 and 'id="pakete"' in h2 and 'href="/info/?v=1#kontakt"' in h2 and "data-mw-exit" in h2 and "data-mw-exit" in h1, "packages in v2 (4.86.1), enquiry form of v1, ✕ on both"
            CFG["info_standard"] = 1; assert "var VER = 1" in info_html(), "standard 1"
            assert "var VER = 2" in info_html(2), "?v=2"
            for k in PB_SLOTS:
                assert pbild_default(k, 2), "v2: example picture " + k
            assert pbild_default("tag", 2)[0] != pbild_default("tag", 1)[0], "v2 has the new pictures, v1 its own"
        assert gv_add(3) is None and gv_add("x") is None
        e = gv_add(2, "Super <b>Seite</b>\x07" + "x" * 900)
        assert e and e["v"] == 2 and "<" not in e["c"] and "\x07" not in e["c"] and len(e["c"]) == GV_COMMENT_MAX and set(e) == {"t", "v", "c"}
        gv_add(1, ""); gv_add(1, "gut")
        s = gv_state(); assert s["counts"] == {"1": 2, "2": 1} and s["total"] == 3 and len(s["comments"]) == 2
        raw = open(gv_path(), encoding="utf-8").read(); assert "127.0.0.1" not in raw and "ip" not in raw, "no IP stored"
        assert gv_uncomment(e["t"]) and gv_state()["counts"]["2"] == 1 and len(gv_state()["comments"]) == 1, "only the comment goes"
        gv_delete(e["t"]); assert gv_state()["counts"]["2"] == 0
        gv_delete(None); assert gv_state()["total"] == 0
        _GV_RATE.clear(); now = time.time()
        assert all(gv_rate_ok("1.2.3.4", now) for _ in range(GV_RATE_ONE)) and not gv_rate_ok("1.2.3.4", now), "one vote per device and hour"
        assert gv_rate_ok("1.2.3.4", now + 3601), "after an hour again"
        assert all(not k.startswith("1.2") for k in _GV_RATE), "only a hash in memory"
        _GV_RATE.clear(); _GV_RATE_C.clear()
        e = gv_add(1, "erst v1")                             # 4.86.1: one vote per device, changeable with its «t»
        n0 = len(gv_load())
        e2 = gv_change(e["t"], 2, "doch v2")
        assert e2 and e2["t"] == e["t"] and e2["v"] == 2 and len(gv_load()) == n0 and set(e2) == {"t", "v", "c"}, "change the own vote"
        assert gv_change(12345.0, 1) is None and gv_change(e["t"], 7) is None, "change: unknown t / wrong choice"
        assert all(gv_rate_ok("5.6.7.8", now, kind="chg") for _ in range(GV_RATE_CHG)) and not gv_rate_ok("5.6.7.8", now, kind="chg"), "changes limited"
        assert GV_RATE_ONE == 1 and gv_rate_ok("5.6.7.8", now), "changes apart from the one vote"
        _GV_RATE.clear(); _GV_RATE_C.clear()
        assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in _HX_GV), "texts in 5 languages"
        assert "/info/?v=1" in HELP_PAGE and all("/info/?v=1" in (HELP_X.get(L) or "/info/?v=1") for L in ("fr", "it", "rm")), "manual"
    finally:
        DATA_DIR = old; CFG["info_standard"] = old_std
        _GV_RATE.clear(); _GV_RATE_C.clear()
        shutil.rmtree(d, ignore_errors=True)


SELFTEST_EXTRA.append(("Guest page in two versions: languages of v2, switch, vote without IP (639zzzzea)", produktseite_abstimmung_selftest))
'''
zd_exec(GV_PY and "\n" * 34 + GV_PY, "639zzzzea_produktseite_abstimmung.py")   # the line numbers are those of this file
