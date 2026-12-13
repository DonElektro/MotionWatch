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
#     DATA_DIR/gaesteseite/stimmen.json nur {t, v, c} – nie IP, Name oder Sprache. Gegen Fluten: höchstens 3 Stimmen pro Gerät und
#     Stunde (Schlüssel = Prüfsumme der IP mit einem Zufallswert pro Programmlauf, nur im Speicher) und 60 pro Stunde insgesamt,
#     höchstens 2000 Einträge. Öffentlich gibt es kein Ergebnis; der Administrator sieht Zähler und Kommentare und kann löschen.
#   * Öffentlich nie: Standort / GPS, Live-Kamera, ob jemand im Camp ist, Alarm-Details (die Seiten zeigen nur Beispiele).
# Programmtext in der ZIP (Muster 639zzzze): ohne ZIP fehlt der Teil einfach (/info/ zeigt dann ohnehin nur v1, Teil 620).
# ----------------------------------------------------------------------------



APPKEY_DENY_PATHS.update({"/api/info_versionen"})          # the result of the vote and the standard: only the administrator
LOCK_DENY_PATHS.add("/api/info_versionen")                  # (outside the literal: also without the ZIP)

GV_PY = r'''
import hashlib

GV_MAX, GV_COMMENT_MAX, GV_RATE_ONE, GV_RATE_ALL = 2000, 500, 3, 60    # entries, characters, per device / all per hour
_GV_LOCK = threading.Lock()
_GV_RATE = {}                                                  # hash of the IP (+ salt of this run) -> times; only in memory
_GV_SALT = os.urandom(16)
_GV_TXC = {}

# ---- the dictionary of the guest page v2: German text of the page -> (français, italiano, rumantsch, English) ----------------
INFO2_TX = {
    "MoveEye – Infoseite für Gäste": ("MoveEye – page d'info pour les invités", "MoveEye – pagina informativa per gli ospiti", "MoveEye – pagina d'infurmaziun per giasts", "MoveEye – info page for guests"),
    "· Gäste": ("· Invités", "· Ospiti", "· Giasts", "· Guests"),
    "Bewegungen ein- oder ausschalten": ("Activer ou désactiver les animations", "Attivare o disattivare le animazioni", "Activar u deactivar las animaziuns", "Switch the animations on or off"),
    "Bewegung aus": ("Animations off", "Animazioni off", "Animaziuns ora", "Motion off"),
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
    "Bewegung an": ("Animations on", "Animazioni on", "Animaziuns en", "Motion on"),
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
         err: "Senden ging nicht – bitte später nochmals.", done: "✓ Danke, du hast schon abgestimmt.",
         priv: "Gespeichert werden nur Zeit, Wahl und Kommentar – kein Name, keine IP-Adresse. Bitte keine persönlichen Angaben in den Kommentar.",
         left: "noch {n} Zeichen"},
    fr: {top1: "Version 1 (actuelle)", top2: "Version 2 (nouvelle)", sw1: "Voir la version actuelle →", sw2: "Voir la nouvelle version →",
         h: "Quelle version préfères-tu ?", p: "Nous testons deux versions de cette page. Dis-nous laquelle tu préfères.",
         b1: "Version 1", b1s: "actuelle", b2: "Version 2", b2s: "nouvelle", here: "· tu es ici", c: "Commentaire (facultatif)",
         ph: "Qu'est-ce qui te plaît, qu'est-ce qui manque ?", go: "Voter", pick: "Choisis d'abord une version.",
         ok: "✓ Merci ! Ton vote est bien arrivé.", many: "Trop de votes depuis ici – réessaie plus tard.",
         err: "L'envoi n'a pas marché – réessaie plus tard.", done: "✓ Merci, tu as déjà voté.",
         priv: "Seuls l'heure, le choix et le commentaire sont enregistrés – ni nom ni adresse IP. Merci de ne pas mettre d'informations personnelles dans le commentaire.",
         left: "encore {n} caractères"},
    it: {top1: "Versione 1 (finora)", top2: "Versione 2 (nuova)", sw1: "Vedi la versione precedente →", sw2: "Vedi la nuova versione →",
         h: "Quale versione ti piace di più?", p: "Stiamo provando due versioni di questa pagina. Dicci quale ti piace di più.",
         b1: "Versione 1", b1s: "finora", b2: "Versione 2", b2s: "nuova", here: "· sei qui", c: "Commento (facoltativo)",
         ph: "Cosa ti piace, cosa manca?", go: "Vota", pick: "Scegli prima una versione.",
         ok: "✓ Grazie! Il tuo voto è arrivato.", many: "Troppi voti da qui – riprova più tardi.",
         err: "Invio non riuscito – riprova più tardi.", done: "✓ Grazie, hai già votato.",
         priv: "Vengono salvati solo ora, scelta e commento – nessun nome, nessun indirizzo IP. Per favore niente dati personali nel commento.",
         left: "ancora {n} caratteri"},
    rm: {top1: "Versiun 1 (fin ussa)", top2: "Versiun 2 (nova)", sw1: "Guardar la versiun fin ussa →", sw2: "Guardar la versiun nova →",
         h: "Tge versiun ta plascha meglier?", p: "Nus empruvain duas versiuns da questa pagina. Di a nus, tgenina che ta plascha meglier.",
         b1: "Versiun 1", b1s: "fin ussa", b2: "Versiun 2", b2s: "nova", here: "· ti es qua", c: "Commentari (facultativ)",
         ph: "Tge ta plascha, tge manca?", go: "Votar", pick: "Tscherna per plaschair l'emprim ina versiun.",
         ok: "✓ Grazia! Tia vusch è arrivada.", many: "Memia bleras vuschs da qua – emprova pli tard anc ina giada.",
         err: "Trametter n'è betg reussì – emprova pli tard anc ina giada.", done: "✓ Grazia, ti has gia votà.",
         priv: "Memorisà vegnan mo l'ura, la tscherna ed il commentari – nagin num, nagina adressa IP. Per plaschair naginas indicaziuns persunalas en il commentari.",
         left: "anc {n} caracters"},
    en: {top1: "Version 1 (so far)", top2: "Version 2 (new)", sw1: "See the previous version →", sw2: "See the new version →",
         h: "Which version do you like better?", p: "We are trying out two versions of this page. Tell us which one you like better.",
         b1: "Version 1", b1s: "so far", b2: "Version 2", b2s: "new", here: "· you are here", c: "Comment (optional)",
         ph: "What do you like, what is missing?", go: "Vote", pick: "Please choose a version first.",
         ok: "✓ Thank you! Your vote has arrived.", many: "Too many votes from here – please try again later.",
         err: "Sending failed – please try again later.", done: "✓ Thank you, you have already voted.",
         priv: "Only the time, the choice and the comment are stored – no name, no IP address. Please no personal details in the comment.",
         left: "{n} characters left"}
  };
  var L = function () { var l = (d.documentElement.lang || "de").slice(0, 2); return T[l] || T.en; };
  var other = VER === 2 ? 1 : 2, href = "/info/?v=" + other, choice = 0, voted = false;
  try { voted = localStorage.getItem("mw-gv-voted") === "1"; } catch (e) {}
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
    $("gv-go").textContent = t.go; $("gv-pp").textContent = t.priv; $("gv-sw").textContent = VER === 2 ? t.sw1 : t.sw2;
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
                                           body: JSON.stringify({v: choice, c: $("gv-c").value.slice(0, MAXC), page: VER})});
        if (r.ok) { note("ok"); $("gv-c").value = ""; voted = true; try { localStorage.setItem("mw-gv-voted", "1"); } catch (e) {} paint(); }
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


def gv_rate_ok(ip, now=None):
    """at most GV_RATE_ONE votes per device and GV_RATE_ALL per hour; the IP only as a salted hash, only in memory"""
    now = now or time.time()
    k = hashlib.sha256(_GV_SALT + str(ip or "?").encode()).hexdigest()[:20]
    with _GV_LOCK:
        for kk in list(_GV_RATE):
            _GV_RATE[kk] = [x for x in _GV_RATE[kk] if now - x < 3600]
            if not _GV_RATE[kk]:
                del _GV_RATE[kk]
        if len(_GV_RATE.get(k, [])) >= GV_RATE_ONE or sum(len(v) for v in _GV_RATE.values()) >= GV_RATE_ALL:
            return False
        _GV_RATE.setdefault(k, []).append(now)
    return True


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
}"""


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
        if not gv_rate_ok(request.remote_addr):
            return reply({"error": "too many"}, 429)
        gv_add(d.get("v"), d.get("c"))
        return reply({"ok": True})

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
    "Version 1 (so far)": ("Version 1 (bisher)", "Version 1 (actuelle)", "Versione 1 (finora)", "Versiun 1 (fin ussa)"),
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
            assert "ausser dem, was du freiwillig bei der Abstimmung angibst" in h2 and 'href="/info/?v=1#pakete"' in h2 and "data-mw-exit" in h2 and "data-mw-exit" in h1, "packages link to v1, ✕ on both"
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
        assert all(gv_rate_ok("1.2.3.4", now) for _ in range(GV_RATE_ONE)) and not gv_rate_ok("1.2.3.4", now), "3 per device and hour"
        assert gv_rate_ok("1.2.3.4", now + 3601), "after an hour again"
        assert all(not k.startswith("1.2") for k in _GV_RATE), "only a hash in memory"
        _GV_RATE.clear()
        assert all(DE.get(k) and all(TRX[L].get(k) for L in ("fr", "it", "rm")) for k in _HX_GV), "texts in 5 languages"
        assert "/info/?v=1" in HELP_PAGE and all("/info/?v=1" in (HELP_X.get(L) or "/info/?v=1") for L in ("fr", "it", "rm")), "manual"
    finally:
        DATA_DIR = old; CFG["info_standard"] = old_std
        _GV_RATE.clear()
        shutil.rmtree(d, ignore_errors=True)


SELFTEST_EXTRA.append(("Guest page in two versions: languages of v2, switch, vote without IP (639zzzzea)", produktseite_abstimmung_selftest))
'''
zd_exec(GV_PY and "\n" * 34 + GV_PY, "639zzzzea_produktseite_abstimmung.py")   # the line numbers are those of this file
