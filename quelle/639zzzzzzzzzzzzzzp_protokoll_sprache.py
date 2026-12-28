#@ MoveEye – Teil 639zzzzzzzzzzzzzzp: Protokoll in der gewählten Sprache (Besitzer 22.12.2026) – die Protokoll-Seite, das Protokoll im Pi-Fenster und die Zeile mit dem letzten Push-Grund zeigen ihre Einträge auf Deutsch / Französisch / Italienisch / Rätoromanisch (Rumantsch Grischun, ohne Prüfung) / Englisch; gespeichert, exportiert und ausgewertet wird weiter das englische Original. Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, web, fenster
#@ Einstieg: prt_text(text, lang) (in LOG_TEXT_HOOKS, 390: log_text_show), PRT_TAB (Muster -> de / fr / it / rm), PRT_PY (Programmtext, nur mit Zusatz-ZIP)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/protokoll_sprache_test.py, prt_selftest
#@ Entscheide: Besitzer 22.12.2026 19:55 (Fragebogen, bestätigt 19:57): «Protokoll auf Deutsch» – «Einträge in deiner Sprache anzeigen, gespeichert bleibt das Original.»
# ----------------------------------------------------------------------------
# PRT_TAB sammelt und prüft werkzeuge/protokoll_sprache.py (aus den log_event-Aufrufen in quelle/):
#   «= Muster»   eine ganze Zeile        «+ Baustein»   ein Stück davon (Zusatz, Absender, Zustand)
#   {0} {1} …    eingesetzter Wert: bleibt      {a} {b} …     Baustein: wird einzeln übersetzt
# Ohne Treffer (neuer Text, fremder Text) und ohne Zusatz-ZIP erscheint das Original.
# ----------------------------------------------------------------------------
PRT_TAB = r"""
= /dev/video{0} is not a camera (internal node of the Raspberry Pi) - using the Pi camera {1}
de /dev/video{0} ist keine Kamera (interner Anschluss des Raspberry Pi) – die Pi-Kamera {1} wird benutzt
fr /dev/video{0} n'est pas une caméra (nœud interne du Raspberry Pi) – caméra Pi {1} utilisée
it /dev/video{0} non è una camera (nodo interno del Raspberry Pi) – uso la camera Pi {1}
rm /dev/video{0} n'è betg ina camera (nod intern dal Raspberry Pi) – la camera Pi {1} vegn duvrada
= 360° video: metadata not written ({0})
de 360°-Video: Metadaten nicht geschrieben ({0})
fr Vidéo 360° : métadonnées non écrites ({0})
it Video 360°: metadati non scritti ({0})
rm Video da 360°: metadatas betg scrittas ({0})
= 3D map: height tile {0}/{1}/{2} not made ({3})
de 3D-Karte: Höhen-Kachel {0}/{1}/{2} nicht erstellt ({3})
fr Carte 3D : tuile d'altitude {0}/{1}/{2} non créée ({3})
it Mappa 3D: tassello altimetrico {0}/{1}/{2} non creato ({3})
rm Charta 3D: tevla d'autezza {0}/{1}/{2} betg fatga ({3})
= A/B test {0}: A {1} / B {2} -> {a}
de A/B-Test {0}: A {1} / B {2} → {a}
fr Test A/B {0} : A {1} / B {2} → {a}
it Test A/B {0}: A {1} / B {2} → {a}
rm Test A/B {0}: A {1} / B {2} → {a}
= Access on the Pi itself by a program (no message)
de Zugriff am Pi selbst durch ein Programm (keine Meldung)
fr Accès sur le Pi lui-même par un programme (pas de message)
it Accesso sul Pi stesso da un programma (nessun messaggio)
rm Access vi dal Pi sez tras in program (nagin messadi)
= Access on the Pi itself: {a}
de Zugriff am Pi selbst: {a}
fr Accès sur le Pi lui-même : {a}
it Accesso sul Pi stesso: {a}
rm Access vi dal Pi sez: {a}
= Additional data missing ({0}: {a}) - MoveEye protects (core), web pages / pictures / translations come after the update of the data file
de Zusatzdaten fehlen ({0}: {a}) – MoveEye schützt (Kern), Webseiten / Bilder / Übersetzungen kommen nach dem Update der Zusatzdatei
fr Données supplémentaires manquantes ({0} : {a}) – MoveEye protège (noyau), pages web / images / traductions viennent après la mise à jour du fichier de données
it Dati aggiuntivi mancanti ({0}: {a}) – MoveEye protegge (nucleo), pagine web / immagini / traduzioni arrivano dopo l'aggiornamento del file dati
rm Datas supplementaras mancan ({0}: {a}) – MoveEye protegia (nuschegl), paginas web / maletgs / translaziuns vegnan suenter l'actualisaziun da la datoteca da datas
= Address for other programs renewed - the old one no longer works
de Adresse für andere Programme erneuert – die alte geht nicht mehr
fr Adresse pour d'autres programmes renouvelée – l'ancienne ne marche plus
it Indirizzo per altri programmi rinnovato – il vecchio non funziona più
rm Adressa per auters programs renovada – la veglia na funcziuna betg pli
= Address sent as push message: {0}
de Adresse als Push-Nachricht gesendet: {0}
fr Adresse envoyée par push : {0}
it Indirizzo inviato come push: {0}
rm Adressa tramessa sco push: {0}
= admin: device «{0}» of «{1}» removed - logged out
de admin: Gerät «{0}» von «{1}» entfernt – abgemeldet
fr admin : appareil «{0}» de «{1}» supprimé – déconnecté
it admin: dispositivo «{0}» di «{1}» rimosso – disconnesso
rm admin: apparat «{0}» da «{1}» allontanà – deconnectà
= admin: device «{0}» renamed to «{a}»
de admin: Gerät «{0}» heisst jetzt «{a}»
fr admin : appareil «{0}» renommé en «{a}»
it admin: dispositivo «{0}» rinominato in «{a}»
rm admin: apparat «{0}» ha ussa num «{a}»
= admin: devices merged: «{0}» + «{1}»
de admin: Geräte zusammengelegt: «{0}» + «{1}»
fr admin : appareils réunis : «{0}» + «{1}»
it admin: dispositivi uniti: «{0}» + «{1}»
rm admin: apparats unids: «{0}» + «{1}»
= admin: link for a phone of «{0}» made (valid 10 min, once)
de admin: Link für ein Handy von «{0}» erstellt (10 Min. gültig, einmal)
fr admin : lien pour un téléphone de «{0}» créé (valable 10 min, une fois)
it admin: link per un telefono di «{0}» creato (valido 10 min, una volta)
rm admin: colliaziun per in telefonin da «{0}» creada (valaivla 10 min, ina giada)
= admin: new password for «{0}»
de admin: neues Passwort für «{0}»
fr admin : nouveau mot de passe pour «{0}»
it admin: nuova password per «{0}»
rm admin: nov pled-clav per «{0}»
= admin: trusted device removed: {0} ({1})
de admin: vertrautes Gerät entfernt: {0} ({1})
fr admin : appareil de confiance supprimé : {0} ({1})
it admin: dispositivo fidato rimosso: {0} ({1})
rm admin: apparat da confidenza allontanà: {0} ({1})
= admin: user «{0}» added ({1})
de admin: Benutzer «{0}» hinzugefügt ({1})
fr admin : utilisateur «{0}» ajouté ({1})
it admin: utente «{0}» aggiunto ({1})
rm admin: utilisader «{0}» agiuntà ({1})
= admin: user «{0}» now {1}
de admin: Benutzer «{0}» ist jetzt {1}
fr admin : utilisateur «{0}» maintenant {1}
it admin: utente «{0}» ora {1}
rm admin: utilisader «{0}» ussa {1}
= admin: user «{0}» removed
de admin: Benutzer «{0}» entfernt
fr admin : utilisateur «{0}» supprimé
it admin: utente «{0}» rimosso
rm admin: utilisader «{0}» allontanà
= admin: user «{0}»: {a}
de admin: Benutzer «{0}»: {a}
fr admin : utilisateur «{0}» : {a}
it admin: utente «{0}»: {a}
rm admin: utilisader «{0}»: {a}
= admin: {0} {a}
de admin: {0} {a}
fr admin: {0} {a}
it admin: {0} {a}
rm admin: {0} {a}
= admin: «{0}» ({1}) is an own device again
de admin: «{0}» ({1}) ist wieder ein eigenes Gerät
fr admin : «{0}» ({1}) est de nouveau un appareil à part
it admin: «{0}» ({1}) è di nuovo un dispositivo a sé
rm admin: «{0}» ({1}) è puspè in agen apparat
= AI helper could not start (port {0}): {1}
de KI-Helfer konnte nicht starten (Port {0}): {1}
fr L'assistant IA n'a pas pu démarrer (port {0}) : {1}
it L'aiutante IA non è partito (porta {0}): {1}
rm Il gidanter dad IA n'ha betg pudì partir (port {0}): {1}
= AI helper for other MoveEye ready (port {0}, pairing code {1})
de KI-Helfer für andere MoveEye bereit (Port {0}, Kopplungs-Code {1})
fr Assistant IA pour d'autres MoveEye prêt (port {0}, code d'appairage {1})
it Aiutante IA per altri MoveEye pronto (porta {0}, codice di abbinamento {1})
rm Gidanter dad IA per auters MoveEye pront (port {0}, code da colliaziun {1})
= AI helper found: {0} ({1}) - the PC does the AI now
de KI-Helfer gefunden: {0} ({1}) – jetzt rechnet der PC die KI
fr Assistant IA trouvé : {0} ({1}) – le PC calcule l'IA maintenant
it Aiutante IA trovato: {0} ({1}) – ora l'IA la fa il PC
rm Gidanter dad IA chattà: {0} ({1}) – ussa fa il PC l'IA
= AI helper not reachable - the Pi does the AI itself again
de KI-Helfer nicht erreichbar – der Pi rechnet die KI wieder selbst
fr Assistant IA injoignable – le Pi calcule de nouveau l'IA lui-même
it Aiutante IA non raggiungibile – il Pi fa di nuovo l'IA da solo
rm Gidanter dad IA betg cuntanschibel – il Pi fa puspè sez l'IA
= AI helper uses {a}
de KI-Helfer benutzt {a}
fr L'assistant IA utilise {a}
it L'aiutante IA usa {a}
rm Il gidanter dad IA dovra {a}
= AI helper: own model not used ({a}) - the standard model (SSD) runs
de KI-Helfer: eigenes Modell nicht benutzt ({a}) – das Standard-Modell (SSD) läuft
fr Assistant IA : propre modèle non utilisé ({a}) – le modèle standard (SSD) tourne
it Aiutante IA: modello proprio non usato ({a}) – funziona il modello standard (SSD)
rm Gidanter dad IA: agen model betg duvrà ({a}) – il model da standard (SSD) funcziuna
= AI magnifier: {0}
de KI-Lupe: {0}
fr Loupe IA : {0}
it Lente IA: {0}
rm Lupa dad IA: {0}
= AI model could not be loaded: {a}
de KI-Modell konnte nicht geladen werden: {a}
fr Impossible de charger le modèle IA : {a}
it Modello IA non caricabile: {a}
rm Model dad IA betg chargià: {a}
= AI model download failed: {0}
de Herunterladen des KI-Modells fehlgeschlagen: {0}
fr Échec du téléchargement du modèle IA : {0}
it Download del modello IA non riuscito: {0}
rm Chargiar giu il model dad IA betg reussì: {0}
= AI model downloaded (fixed source, checksums right) and switched on - host mode
de KI-Modell heruntergeladen (feste Quelle, Prüfsummen stimmen) und eingeschaltet – Webspace-Modus
fr Modèle IA téléchargé (source fixe, sommes de contrôle ok) et activé – mode hébergeur
it Modello IA scaricato (fonte fissa, somme di controllo ok) e attivato – modalità host
rm Model dad IA chargià giu (funtauna fixa, summas da controlla correctas) ed activà – modus da host
= AI model downloaded and switched on
de KI-Modell heruntergeladen und eingeschaltet
fr Modèle IA téléchargé et activé
it Modello IA scaricato e attivato
rm Model dad IA chargià giu ed activà
= AI model not downloaded: {a}
de KI-Modell nicht heruntergeladen: {a}
fr Modèle IA non téléchargé : {a}
it Modello IA non scaricato: {a}
rm Model dad IA betg chargià giu: {a}
= AI model SSD MobileNet V2 loaded
de KI-Modell SSD MobileNet V2 geladen
fr Modèle IA SSD MobileNet V2 chargé
it Modello IA SSD MobileNet V2 caricato
rm Model dad IA SSD MobileNet V2 chargià
= AI model switch failed: {0}
de Wechsel des KI-Modells fehlgeschlagen: {0}
fr Échec du changement de modèle IA : {0}
it Cambio del modello IA non riuscito: {0}
rm Midada dal model dad IA betg reussida: {0}
= AI model {0} loaded ({1}, {2} px)
de KI-Modell {0} geladen ({1}, {2} px)
fr Modèle IA {0} chargé ({1}, {2} px)
it Modello IA {0} caricato ({1}, {2} px)
rm Model dad IA {0} chargià ({1}, {2} px)
= AI off: model files not found - «Download AI model» in the self-check or the AI settings
de KI aus: Modell-Dateien nicht gefunden – «KI-Modell herunterladen» im Selbsttest oder in den KI-Einstellungen
fr IA désactivée : fichiers du modèle introuvables – «Télécharger le modèle IA» dans l'auto-contrôle ou les réglages IA
it IA spenta: file del modello non trovati – «Scarica modello IA» nell'autocontrollo o nelle impostazioni IA
rm IA deactivada: datotecas dal model betg chattadas – «Chargiar giu il model dad IA» en l'autocontrolla u en ils parameters dad IA
= AI test with simulator pictures: {0} of {1} found, {2} false persons
de KI-Test mit Simulator-Bildern: {0} von {1} gefunden, {2} falsche Personen
fr Test IA avec images du simulateur : {0} sur {1} trouvées, {2} fausses personnes
it Test IA con immagini del simulatore: {0} di {1} trovate, {2} persone false
rm Test dad IA cun maletgs dal simulatur: {0} da {1} chattads, {2} faussas persunas
= Alarm acknowledged ({a}){b}{c}
de Alarm quittiert ({a}){b}{c}
fr Alarme acquittée ({a}){b}{c}
it Allarme confermato ({a}){b}{c}
rm Alarm quittà ({a}){b}{c}
= Alarm chain test: {a}
de Test der Alarm-Kette: {a}
fr Test de la chaîne d'alarme : {a}
it Test della catena d'allarme: {a}
rm Test da la chadaina d'alarm: {a}
= Alarm extras: {0}
de Alarm-Zusätze: {0}
fr Suppléments d'alarme : {0}
it Extra allarme: {0}
rm Supplements d'alarm: {0}
= Alarm from the outbox sent later into the test inbox
de Alarm aus dem Ausgang nachträglich ins Test-Postfach gelegt
fr Alarme de la boîte d'envoi remise plus tard dans la boîte de test
it Allarme in uscita messo più tardi nella casella di prova
rm Alarm or da la sortida mess pli tard en la chascha da test
= Alarm from the outbox sent to {a} (HTTP {0})
de Alarm aus dem Ausgang an {a} gesendet (HTTP {0})
fr Alarme de la boîte d'envoi envoyée à {a} (HTTP {0})
it Allarme in uscita inviato a {a} (HTTP {0})
rm Alarm or da la sortida tramess a {a} (HTTP {0})
= Alarm message kept in the outbox - it is sent as soon as the connection works
de Alarm-Nachricht im Ausgang behalten – sie geht raus, sobald die Verbindung klappt
fr Message d'alarme gardé dans la boîte d'envoi – il part dès que la connexion fonctionne
it Messaggio d'allarme tenuto in uscita – parte appena la connessione funziona
rm Messadi d'alarm tegnì en la sortida – el parta uschespert che la connexiun funcziuna
= Alarm picture for «What was it?» not kept: {0}
de Alarmbild für «Was war es?» nicht behalten: {0}
fr Image d'alarme pour «Qu'est-ce que c'était ?» non gardée : {0}
it Immagine d'allarme per «Che cos'era?» non conservata: {0}
rm Maletg d'alarm per «Tge è quai stà?» betg tegnì: {0}
= Alarm picture: {0}
de Alarmbild: {0}
fr Image d'alarme : {0}
it Immagine d'allarme: {0}
rm Maletg d'alarm: {0}
= Alarm {0}: «what was it?» = {a} ({b})
de Alarm {0}: «Was war es?» = {a} ({b})
fr Alarme {0} : «qu'est-ce que c'était ?» = {a} ({b})
it Allarme {0}: «che cos'era?» = {a} ({b})
rm Alarm {0}: «tge è quai stà?» = {a} ({b})
= All games open for {0} h ({a})
de Alle Spiele offen für {0} h ({a})
fr Tous les jeux ouverts pour {0} h ({a})
it Tutti i giochi aperti per {0} h ({a})
rm Tut ils gieus averts per {0} h ({a})
= All tours reset ({a})
de Alle Führungen zurückgestellt ({a})
fr Toutes les visites guidées réinitialisées ({a})
it Tutte le guide azzerate ({a})
rm Tut ils guids messs enavos ({a})
= All trusted devices removed
de Alle vertrauten Geräte entfernt
fr Tous les appareils de confiance supprimés
it Tutti i dispositivi fidati rimossi
rm Tut ils apparats da confidenza allontanads
= Animal hook {0}: {1}
de Tier-Erkennung {0}: {1}
fr Détection d'animaux {0} : {1}
it Rilevamento animali {0}: {1}
rm Renconuschientscha d'animals {0}: {1}
= Animal in the thermal picture, about {0} m, about {1} m high - no person (foot point; as a 1.7 m person it would be {2} m away{a})
de Tier im Wärmebild, etwa {0} m weit, etwa {1} m hoch – keine Person (Fusspunkt; als 1.7 m grosse Person wäre es {2} m weit{a})
fr Animal dans l'image thermique, à environ {0} m, haut d'environ {1} m – pas une personne (point au sol ; comme personne de 1.7 m, il serait à {2} m{a})
it Animale nell'immagine termica, a circa {0} m, alto circa {1} m – nessuna persona (punto a terra; come persona di 1.7 m sarebbe a {2} m{a})
rm Animal en il maletg termic, var {0} m davent, var {1} m aut – nagina persuna (punct al pe; sco persuna da 1.7 m fissi {2} m davent{a})
= Animal species model installed from {0}
de Tierarten-Modell aus {0} installiert
fr Modèle d'espèces animales installé depuis {0}
it Modello specie animali installato da {0}
rm Model da spezias d'animals installà da {0}
= Animal species model {0} loaded ({1} species)
de Tierarten-Modell {0} geladen ({1} Arten)
fr Modèle d'espèces animales {0} chargé ({1} espèces)
it Modello specie animali {0} caricato ({1} specie)
rm Model da spezias d'animals {0} chargià ({1} spezias)
= Animal species model: {a}
de Tierarten-Modell: {a}
fr Modèle d'espèces animales : {a}
it Modello specie animali: {a}
rm Model da spezias d'animals: {a}
= Animal species: {0} {1} % (first AI: {2})
de Tierart: {0} {1} % (erste KI: {2})
fr Espèce animale : {0} {1} % (première IA : {2})
it Specie animale: {0} {1} % (prima IA: {2})
rm Spezia d'animal: {0} {1} % (emprima IA: {2})
= Announcement saved as sound: {0}
de Ansage als Ton gespeichert: {0}
fr Annonce enregistrée comme son : {0}
it Annuncio salvato come suono: {0}
rm Annunzia memorisada sco tun: {0}
= Announcement when arming: «{a}»{b}
de Ansage beim Einschalten des Schutzes: «{a}»{b}
fr Annonce à l'activation de la protection : «{a}»{b}
it Annuncio all'attivazione della protezione: «{a}»{b}
rm Annunzia cun activar la protecziun: «{a}»{b}
= Announcement: «{a}»
de Ansage: «{a}»
fr Annonce : «{a}»
it Annuncio: «{a}»
rm Annunzia: «{a}»
= App icon: {0}
de App-Symbol: {0}
fr Icône de l'app : {0}
it Icona dell'app: {0}
rm Simbol da l'app: {0}
= Apple Home: app key «{0}» blocked
de Apple Home: App-Schlüssel «{0}» gesperrt
fr Apple Home : clé d'app «{0}» bloquée
it Apple Home: chiave app «{0}» bloccata
rm Apple Home: clav d'app «{0}» bloccada
= Apple Home: app key «{0}» made
de Apple Home: App-Schlüssel «{0}» erstellt
fr Apple Home : clé d'app «{0}» créée
it Apple Home: chiave app «{0}» creata
rm Apple Home: clav d'app «{0}» creada
= Apple Home: Homebridge does not publish the camera (camera plugin not loaded)
de Apple Home: Homebridge gibt die Kamera nicht frei (Kamera-Zusatz nicht geladen)
fr Apple Home : Homebridge ne publie pas la caméra (module caméra non chargé)
it Apple Home: Homebridge non pubblica la camera (plugin camera non caricato)
rm Apple Home: Homebridge na publitgescha betg la camera (plugin da camera betg chargià)
= Apple Home: Homebridge {0} installed (own service {1})
de Apple Home: Homebridge {0} installiert (eigener Dienst {1})
fr Apple Home : Homebridge {0} installé (service propre {1})
it Apple Home: Homebridge {0} installato (servizio proprio {1})
rm Apple Home: Homebridge {0} installà (agen servetsch {1})
= Apple Home: installed with apt: {0}
de Apple Home: mit apt installiert: {0}
fr Apple Home : installé avec apt : {0}
it Apple Home: installato con apt: {0}
rm Apple Home: installà cun apt: {0}
= Apple Home: mediamtx installed - «Copy the stream» possible
de Apple Home: mediamtx installiert – «Stream kopieren» möglich
fr Apple Home : mediamtx installé – «Copier le flux» possible
it Apple Home: mediamtx installato – «Copia lo stream» possibile
rm Apple Home: mediamtx installà – «Copiar il stream» pussaivel
= Apple Home: mediamtx: {0}
de Apple Home: mediamtx: {0}
fr Apple Home: mediamtx: {0}
it Apple Home: mediamtx: {0}
rm Apple Home: mediamtx: {0}
= Apple Home: motion sensor not reached ({0})
de Apple Home: Bewegungsmelder nicht erreicht ({0})
fr Apple Home : détecteur de mouvement injoignable ({0})
it Apple Home: sensore di movimento non raggiunto ({0})
rm Apple Home: sensur da moviment betg cuntanschì ({0})
= Apple Home: paired again (new code){a}
de Apple Home: neu gekoppelt (neuer Code){a}
fr Apple Home : appairé à nouveau (nouveau code){a}
it Apple Home: abbinato di nuovo (nuovo codice){a}
rm Apple Home: collià danovamain (nov code){a}
= Apple Home: protection {a}
de Apple Home: Schutz {a}
fr Apple Home : protection {a}
it Apple Home: protezione {a}
rm Apple Home: protecziun {a}
= Apple Home: RTSP: {0}
de Apple Home: RTSP: {0}
fr Apple Home: RTSP: {0}
it Apple Home: RTSP: {0}
rm Apple Home: RTSP: {0}
= Apple Home: switched off and removed{a}
de Apple Home: ausgeschaltet und entfernt{a}
fr Apple Home : désactivé et supprimé{a}
it Apple Home: spento e rimosso{a}
rm Apple Home: deactivà ed allontanà{a}
= Apple Home: switching off from the Home app despite the PIN {a}
de Apple Home: Ausschalten in der Home-App trotz PIN {a}
fr Apple Home : désactivation depuis l'app Maison malgré le PIN {a}
it Apple Home: disattivazione dall'app Casa nonostante il PIN {a}
rm Apple Home: deactivar en l'app Home malgrà il PIN {a}
= Apple Home: {0}: {1}
de Apple Home: {0}: {1}
fr Apple Home: {0}: {1}
it Apple Home: {0}: {1}
rm Apple Home: {0}: {1}
= Apple Home: {a}{b}
de Apple Home: {a}{b}
fr Apple Home: {a}{b}
it Apple Home: {a}{b}
rm Apple Home: {a}{b}
= Apple Home: «{0}» refused: {a}
de Apple Home: «{0}» abgelehnt: {a}
fr Apple Home : «{0}» refusé : {a}
it Apple Home: «{0}» rifiutato: {a}
rm Apple Home: «{0}» refusà: {a}
= Armed
de Schutz an
fr Armé
it Inserito
rm Armà
= Armed (schedule {a})
de Schutz an (Zeitplan {a})
fr Protection active (programme {a})
it Protezione attiva (pianificazione {a})
rm Protecziun activa (plan da temp {a})
= Armed automatically (your device is gone)
de Schutz automatisch eingeschaltet (dein Gerät ist weg)
fr Protection activée automatiquement (ton appareil est parti)
it Protezione attivata automaticamente (il tuo dispositivo è via)
rm Protecziun activada automaticamain (tes apparat è davent)
= Armed in {0} s
de Schutz schaltet in {0} s ein
fr Protection active dans {0} s
it Protezione attiva tra {0} s
rm Protecziun activa en {0} s
= Armed in {0} s (schedule {a})
de Schutz schaltet in {0} s ein (Zeitplan {a})
fr Protection active dans {0} s (programme {a})
it Protezione attiva tra {0} s (pianificazione {a})
rm Protecziun activa en {0} s (plan da temp {a})
= Armed now - alarms are active
de Schutz ist an – Alarme sind aktiv
fr Protection active – les alarmes sont actives
it Protezione attiva – gli allarmi sono attivi
rm Protecziun activa – ils alarms èn activs
= Auto-tune base: {0}
de Grundlage der Automatik: {0}
fr Base du réglage auto : {0}
it Base della regolazione auto: {0}
rm Basa da la regulaziun auto: {0}
= Auto-tune: base from the {a} - {0} (±20 %)
de Automatik: Grundlage von {a} – {0} (±20 %)
fr Réglage auto : base de {a} – {0} (±20 %)
it Regolazione auto: base da {a} – {0} (±20 %)
rm Regulaziun auto: basa da {a} – {0} (±20 %)
= Auto-tune: calibrating - keep the scene empty for a few seconds
de Automatik: wird eingestellt – das Bild ein paar Sekunden leer lassen
fr Réglage auto : calibrage – laisser la scène vide quelques secondes
it Regolazione auto: calibrazione – tenere la scena vuota per qualche secondo
rm Regulaziun auto: calibraziun – laschar vida la scena per intginas secundas
= Auto-tune: calibration done, now adjusting live
de Automatik: Einstellen fertig, passt sich jetzt laufend an
fr Réglage auto : calibrage terminé, ajustement en continu
it Regolazione auto: calibrazione finita, ora si adatta di continuo
rm Regulaziun auto: calibraziun terminada, s'adatta ussa cuntinuadamain
= Auto-tune: {0} {1} -> {2} (start of a new calibration)
de Automatik: {0} {1} → {2} (Start einer neuen Einstellung)
fr Réglage auto : {0} {1} → {2} (début d'un nouveau calibrage)
it Regolazione auto: {0} {1} → {2} (inizio di una nuova calibrazione)
rm Regulaziun auto: {0} {1} → {2} (start d'ina nova calibraziun)
= Auto-tune: {a} {0} -> {b} ({c})
de Automatik: {a} {0} → {b} ({c})
fr Réglage auto : {a} {0} → {b} ({c})
it Regolazione auto: {a} {0} → {b} ({c})
rm Regulaziun auto: {a} {0} → {b} ({c})
= Automatic head movement: {0}
de Automatische Kopfbewegung: {0}
fr Mouvement automatique de la tête : {0}
it Movimento automatico della testa: {0}
rm Moviment automatic dal chau: {0}
= Automatic head movement: {0}: {1}
de Automatische Kopfbewegung: {0}: {1}
fr Mouvement automatique de la tête : {0} : {1}
it Movimento automatico della testa: {0}: {1}
rm Moviment automatic dal chau: {0}: {1}
= Automatic optimization finished: score {0} -> {1}, kept: {a}
de Automatische Optimierung fertig: Note {0} → {1}, behalten: {a}
fr Optimisation automatique terminée : note {0} → {1}, gardé : {a}
it Ottimizzazione automatica finita: punteggio {0} → {1}, tenuto: {a}
rm Optimaziun automatica terminada: nota {0} → {1}, tegnì: {a}
= Automatic optimization was interrupted (restart) - other profile, nothing restored
de Automatische Optimierung wurde unterbrochen (Neustart) – anderes Profil, nichts zurückgestellt
fr Optimisation automatique interrompue (redémarrage) – autre profil, rien rétabli
it Ottimizzazione automatica interrotta (riavvio) – altro profilo, niente ripristinato
rm Optimaziun automatica interrutta (restart) – auter profil, nagut restaurà
= Automatic optimization was interrupted (restart) - the settings from before the trial are back
de Automatische Optimierung wurde unterbrochen (Neustart) – die Einstellungen von vor dem Versuch sind zurück
fr Optimisation automatique interrompue (redémarrage) – les réglages d'avant l'essai sont de retour
it Ottimizzazione automatica interrotta (riavvio) – tornate le impostazioni di prima della prova
rm Optimaziun automatica interrutta (restart) – ils parameters d'avant l'emprova èn enavos
= Automatic thresholds: {0}
de Automatische Schwellen: {0}
fr Seuils automatiques : {0}
it Soglie automatiche: {0}
rm Limits automatics: {0}
= Automatic update failed: {a}
de Automatisches Update fehlgeschlagen: {a}
fr Échec de la mise à jour automatique : {a}
it Aggiornamento automatico non riuscito: {a}
rm Actualisaziun automatica betg reussida: {a}
= Automatic update to version {0}
de Automatisches Update auf Version {0}
fr Mise à jour automatique vers la version {0}
it Aggiornamento automatico alla versione {0}
rm Actualisaziun automatica a la versiun {0}
= Automatic update to version {0} waits: {a}
de Automatisches Update auf Version {0} wartet: {a}
fr La mise à jour automatique vers la version {0} attend : {a}
it L'aggiornamento automatico alla versione {0} aspetta: {a}
rm L'actualisaziun automatica a la versiun {0} spetga: {a}
= Autostart now starts this version: {0}
de Autostart startet jetzt diese Version: {0}
fr Le démarrage auto lance maintenant cette version : {0}
it L'avvio automatico ora lancia questa versione: {0}
rm Autostart lantscha ussa questa versiun: {0}
= Autostart OFF: nothing starts at boot, the Pi joins its known networks
de Autostart AUS: beim Einschalten startet nichts, der Pi geht in seine bekannten Netze
fr Démarrage auto DÉSACTIVÉ : rien ne démarre, le Pi rejoint ses réseaux connus
it Avvio automatico SPENTO: all'accensione non parte nulla, il Pi usa le reti conosciute
rm Autostart DEACTIVÀ: nagut na parta, il Pi va en sias raits enconuschentas
= Autostart ON: starts at boot and switches the own Wi-Fi on
de Autostart EIN: startet mit dem Pi und schaltet das eigene WLAN ein
fr Démarrage auto ACTIVÉ : démarre avec le Pi et active le propre Wi-Fi
it Avvio automatico ATTIVO: parte con il Pi e attiva il Wi-Fi proprio
rm Autostart ACTIVÀ: parta cun il Pi ed activescha l'agen Wi-Fi
= Autostart: start at boot without login switched on (linger)
de Autostart: Start ohne Anmeldung eingeschaltet (linger)
fr Démarrage auto : démarrage sans connexion activé (linger)
it Avvio automatico: avvio senza login attivato (linger)
rm Autostart: partenza senza annunzia activada (linger)
= Autostart: unit {0} updated (starter {1}, watchdog) - the service keeps running
de Autostart: Dienst {0} erneuert (Starter {1}, Überwachung) – er läuft weiter
fr Démarrage auto : service {0} mis à jour (lanceur {1}, surveillance) – il continue
it Avvio automatico: servizio {0} aggiornato (avviatore {1}, sorveglianza) – continua
rm Autostart: servetsch {0} actualisà (starter {1}, surveglianza) – el cuntinuescha
= Autostart: {0} / {1} not written: {2}
de Autostart: {0} / {1} nicht geschrieben: {2}
fr Démarrage auto : {0} / {1} non écrit : {2}
it Avvio automatico: {0} / {1} non scritto: {2}
rm Autostart: {0} / {1} betg scrit: {2}
= Autostart: {a}
de Autostart: {a}
fr Démarrage auto : {a}
it Avvio automatico: {a}
rm Autostart: {a}
= Back after an unexpected end: {0}
de Wieder da nach unerwartetem Ende: {0}
fr De retour après un arrêt inattendu : {0}
it Di nuovo attivo dopo una fine inattesa: {0}
rm Puspè qua suenter ina fin nunspetgada: {0}
= Back to the home position ({0}): pan {1} % / tilt {2} %
de Zurück zur Grundstellung ({0}): Schwenk {1} % / Neigung {2} %
fr Retour à la position de base ({0}) : pan {1} % / tilt {2} %
it Ritorno alla posizione base ({0}): pan {1} % / tilt {2} %
rm Enavos a la posiziun da basa ({0}): pan {1} % / tilt {2} %
= Backpack: export {0} failed ({1})
de Rucksack: Export {0} fehlgeschlagen ({1})
fr Sac à dos : échec de l'export {0} ({1})
it Zaino: esportazione {0} non riuscita ({1})
rm Satgados: export {0} betg reussì ({1})
= Backup of {0} failed: {a}
de Sicherung von {0} fehlgeschlagen: {a}
fr Échec de la sauvegarde de {0} : {a}
it Backup di {0} non riuscito: {a}
rm Copia da segirezza da {0} betg reussida: {a}
= Backup: too many recordings waiting - one skipped
de Sicherung: zu viele Aufnahmen warten – eine ausgelassen
fr Sauvegarde : trop d'enregistrements en attente – un sauté
it Backup: troppe registrazioni in attesa – una saltata
rm Copia da segirezza: memia bleras registraziuns spetgan – ina sursiglida
= Backup: {0} copied ({1})
de Sicherung: {0} kopiert ({1})
fr Sauvegarde : {0} copié ({1})
it Backup: {0} copiato ({1})
rm Copia da segirezza: {0} copià ({1})
= Battery almost empty (about {0} %, {1} h left)
de Akku fast leer (etwa {0} %, noch {1} h)
fr Batterie presque vide (environ {0} %, encore {1} h)
it Batteria quasi scarica (circa {0} %, ancora {1} h)
rm Accu bunamain vid (var {0} %, anc {1} h)
= Battery almost empty: about {0} % ({1} h)
de Akku fast leer: etwa {0} % ({1} h)
fr Batterie presque vide : environ {0} % ({1} h)
it Batteria quasi scarica: circa {0} % ({1} h)
rm Accu bunamain vid: var {0} % ({1} h)
= Battery capacity learned: {0} Wh ({1} % in {2} h) -> {3} Wh
de Akku-Kapazität gelernt: {0} Wh ({1} % in {2} h) → {3} Wh
fr Capacité de la batterie apprise : {0} Wh ({1} % en {2} h) → {3} Wh
it Capacità della batteria appresa: {0} Wh ({1} % in {2} h) → {3} Wh
rm Capacitad da l'accu emprendida: {0} Wh ({1} % en {2} h) → {3} Wh
= Battery capacity: {0} Wh from a long discharge is not plausible - ignored
de Akku-Kapazität: {0} Wh aus einer langen Entladung ist nicht glaubhaft – ignoriert
fr Capacité de la batterie : {0} Wh d'une longue décharge n'est pas plausible – ignoré
it Capacità della batteria: {0} Wh da una lunga scarica non è plausibile – ignorato
rm Capacitad da l'accu: {0} Wh or d'ina lunga stgargia n'è betg plausibel – ignorà
= Battery charged again ({0} %) - the Pi would start again (simulator)
de Akku wieder geladen ({0} %) – der Pi würde wieder starten (Simulator)
fr Batterie rechargée ({0} %) – le Pi redémarrerait (simulateur)
it Batteria ricaricata ({0} %) – il Pi ripartirebbe (simulatore)
rm Accu puspè chargià ({0} %) – il Pi partiss puspè (simulatur)
= Battery empty ({0} %, {1} V) - shutting down the Pi to protect the memory card
de Akku leer ({0} %, {1} V) – der Pi schaltet aus, um die Speicherkarte zu schützen
fr Batterie vide ({0} %, {1} V) – le Pi s'éteint pour protéger la carte mémoire
it Batteria scarica ({0} %, {1} V) – il Pi si spegne per proteggere la scheda di memoria
rm Accu vid ({0} %, {1} V) – il Pi sa deactivescha per proteger la carta da memoria
= Battery empty ({0} %, {1} V) - the Pi would shut down now (simulator: this computer stays on)
de Akku leer ({0} %, {1} V) – der Pi würde jetzt ausschalten (Simulator: dieser Computer bleibt an)
fr Batterie vide ({0} %, {1} V) – le Pi s'éteindrait maintenant (simulateur : cet ordinateur reste allumé)
it Batteria scarica ({0} %, {1} V) – il Pi ora si spegnerebbe (simulatore: questo computer resta acceso)
rm Accu vid ({0} %, {1} V) – il Pi sa deactivass ussa (simulatur: quest computer resta activ)
= Battery empty – the Pi shuts down cleanly
de Akku leer – der Pi wird sauber ausgeschaltet
fr Batterie vide – le Pi s'éteint proprement
it Batteria scarica – il Pi si spegne correttamente
rm Battaria vida – il Pi vegn stizzà endretg
= Battery estimate: {0}
de Akku-Schätzung: {0}
fr Estimation de la batterie : {0}
it Stima batteria: {0}
rm Stimaziun da l'accu: {0}
= Battery forecast: {0}
de Akku-Vorhersage: {0}
fr Prévision batterie : {0}
it Previsione batteria: {0}
rm Prognosa da l'accu: {0}
= Battery learning / charging control: {0}
de Akku lernen / Lade-Steuerung: {0}
fr Apprentissage batterie / contrôle de charge : {0}
it Apprendimento batteria / controllo di carica: {0}
rm Emprender l'accu / controlla da chargiar: {0}
= Battery level (button): {0}
de Akku-Stand (Taste): {0}
fr Niveau de batterie (touche) : {0}
it Livello batteria (tasto): {0}
rm Stadi da l'accu (tasta): {0}
= Battery level (clap): {0}
de Akku-Stand (Klatschen): {0}
fr Niveau de batterie (claquement) : {0}
it Livello batteria (battito): {0}
rm Stadi da l'accu (batter): {0}
= Battery level ({a}): no battery value
de Akku-Stand ({a}): kein Akku-Wert
fr Niveau de batterie ({a}) : pas de valeur
it Livello batteria ({a}): nessun valore
rm Stadi da l'accu ({a}): nagina valur
= Battery level shown ({a}): {b} % = {0} flashes {1}{c}
de Akku-Stand gezeigt ({a}): {b} % = {0}× blinken {1}{c}
fr Niveau de batterie affiché ({a}) : {b} % = {0} clignotements {1}{c}
it Livello batteria mostrato ({a}): {b} % = {0} lampeggi {1}{c}
rm Stadi da l'accu mussà ({a}): {b} % = {0} sbrinzlims {1}{c}
= Battery marked as full
de Akku als voll markiert
fr Batterie marquée comme pleine
it Batteria segnata come carica
rm Accu marcà sco plain
= Battery saver OFF ({a}) - normal speed again
de Akku-Sparen AUS ({a}) – wieder normal schnell
fr Économie de batterie DÉSACTIVÉE ({a}) – vitesse normale
it Risparmio batteria SPENTO ({a}) – di nuovo velocità normale
rm Spargnar accu DEACTIVÀ ({a}) – puspè sveltezza normala
= Battery saver ON: battery {0} % (below {1} %) - fewer pictures, AI less often
de Akku-Sparen EIN: Akku {0} % (unter {1} %) – weniger Bilder, KI seltener
fr Économie de batterie ACTIVE : batterie {0} % (sous {1} %) – moins d'images, IA moins souvent
it Risparmio batteria ATTIVO: batteria {0} % (sotto {1} %) – meno immagini, IA meno spesso
rm Spargnar accu ACTIV: accu {0} % (sut {1} %) – damain maletgs, IA pli darar
= Battery saver: {0}
de Akku-Sparen: {0}
fr Économie de batterie : {0}
it Risparmio batteria: {0}
rm Spargnar accu: {0}
= Battery values from the {a} - no power event
de Akku-Werte kommen von {a} – kein Strom-Ereignis
fr Valeurs de batterie de {a} – pas d'événement de courant
it Valori batteria da {a} – nessun evento di corrente
rm Valurs da l'accu da {a} – nagin eveniment da current
= Battery will probably not last until sunrise ({0} h left, {1} h needed)
de Akku reicht wohl nicht bis Sonnenaufgang (noch {0} h, nötig {1} h)
fr La batterie ne tiendra sans doute pas jusqu'au lever du soleil (encore {0} h, il faut {1} h)
it La batteria probabilmente non basta fino all'alba (ancora {0} h, servono {1} h)
rm L'accu na tanscha probablamain betg fin la levada dal sulegl (anc {0} h, basegn {1} h)
= Before shutdown: {0}
de Vor dem Ausschalten: {0}
fr Avant l'arrêt : {0}
it Prima dello spegnimento: {0}
rm Avant il deactivar: {0}
= Bergtal map deleted
de Bergtal-Karte gelöscht
fr Carte Bergtal supprimée
it Mappa Bergtal eliminata
rm Charta Bergtal stizzada
= Bergtal map installed ({0}, {1} MB)
de Bergtal-Karte installiert ({0}, {1} MB)
fr Carte Bergtal installée ({0}, {1} Mo)
it Mappa Bergtal installata ({0}, {1} MB)
rm Charta Bergtal installada ({0}, {1} MB)
= Bergtal map not installed: {a}
de Bergtal-Karte nicht installiert: {a}
fr Carte Bergtal non installée : {a}
it Mappa Bergtal non installata: {a}
rm Charta Bergtal betg installada: {a}
= Bigger model: {0}
de Grösseres Modell: {0}
fr Modèle plus grand : {0}
it Modello più grande: {0}
rm Model pli grond: {0}
= Blind spots started in the simulator - MoveEye draws the map
de Tote Winkel im Simulator gestartet – MoveEye zeichnet die Karte
fr Angles morts lancés dans le simulateur – MoveEye dessine la carte
it Angoli ciechi avviati nel simulatore – MoveEye disegna la mappa
rm Angels morts lantschads en il simulatur – MoveEye dissegna la charta
= Blind spots: {0} of {1} places recognised
de Tote Winkel: {0} von {1} Stellen erkannt
fr Angles morts : {0} endroits sur {1} reconnus
it Angoli ciechi: {0} punti su {1} riconosciuti
rm Angels morts: {0} da {1} lieus renconuschids
= Blinki control ({0}): {1} - not confirmed, not done
de Blinki-Steuerung ({0}): {1} – nicht bestätigt, nicht gemacht
fr Commande Blinki ({0}) : {1} – pas confirmé, pas fait
it Comando Blinki ({0}): {1} – non confermato, non fatto
rm Cumond da Blinki ({0}): {1} – betg confermà, betg fatg
= Blinki control ({0}): {1} - not done: {a}
de Blinki-Steuerung ({0}): {1} – nicht gemacht: {a}
fr Commande Blinki ({0}) : {1} – pas fait : {a}
it Comando Blinki ({0}): {1} – non fatto: {a}
rm Cumond da Blinki ({0}): {1} – betg fatg: {a}
= Blinki control ({0}): {1} refused - after reading data no action in the same turn
de Blinki-Steuerung ({0}): {1} abgelehnt – nach dem Lesen von Daten keine Aktion im selben Zug
fr Commande Blinki ({0}) : {1} refusé – après lecture de données, pas d'action dans le même tour
it Comando Blinki ({0}): {1} rifiutato – dopo la lettura di dati nessuna azione nello stesso turno
rm Cumond da Blinki ({0}): {1} refusà – suenter avair legì datas nagina acziun en il medem pass
= Blinki control ({0}): {1} waits for the confirmation - «{2}»
de Blinki-Steuerung ({0}): {1} wartet auf die Bestätigung – «{2}»
fr Commande Blinki ({0}) : {1} attend la confirmation – «{2}»
it Comando Blinki ({0}): {1} aspetta la conferma – «{2}»
rm Cumond da Blinki ({0}): {1} spetga la conferma – «{2}»
= Blinki control ({0}): {1} {2} - «{3}»: {a}
de Blinki-Steuerung ({0}): {1} {2} – «{3}»: {a}
fr Commande Blinki ({0}) : {1} {2} – «{3}» : {a}
it Comando Blinki ({0}): {1} {2} – «{3}»: {a}
rm Cumond da Blinki ({0}): {1} {2} – «{3}»: {a}
= Blinki control ({a}): {0} - no confirmation in {1} s, not done
de Blinki-Steuerung ({a}): {0} – in {1} s keine Bestätigung, nicht gemacht
fr Commande Blinki ({a}) : {0} – pas de confirmation en {1} s, pas fait
it Comando Blinki ({a}): {0} – nessuna conferma in {1} s, non fatto
rm Cumond da Blinki ({a}): {0} – nagina conferma en {1} s, betg fatg
= Blinki control: no cloud - tools off, question offline
de Blinki-Steuerung: keine Cloud – Werkzeuge aus, Frage offline
fr Commande Blinki : pas de cloud – outils désactivés, question hors ligne
it Comando Blinki: nessun cloud – strumenti spenti, domanda offline
rm Cumond da Blinki: nagina cloud – utensils deactivads, dumonda offline
= Blinki conversation: {0}
de Blinki-Gespräch: {0}
fr Conversation Blinki : {0}
it Conversazione Blinki: {0}
rm Discurs cun Blinki: {0}
= Blinki listens ({a})
de Blinki hört zu ({a})
fr Blinki écoute ({a})
it Blinki ascolta ({a})
rm Blinki taidla ({a})
= Blinki: cloud not reachable - offline instead
de Blinki: Cloud nicht erreichbar – dafür offline
fr Blinki : cloud injoignable – hors ligne à la place
it Blinki: cloud non raggiungibile – offline al suo posto
rm Blinki: cloud betg cuntanschibla – empè offline
= Blinki: conversation ended ({a}, {b})
de Blinki: Gespräch beendet ({a}, {b})
fr Blinki : conversation terminée ({a}, {b})
it Blinki: conversazione finita ({a}, {b})
rm Blinki: discurs terminà ({a}, {b})
= Blinki: conversation started ({a}, {b})
de Blinki: Gespräch begonnen ({a}, {b})
fr Blinki : conversation commencée ({a}, {b})
it Blinki: conversazione iniziata ({a}, {b})
rm Blinki: discurs cumenzà ({a}, {b})
= Blinki: engine started ({0}, {1} cores)
de Blinki: Sprachmodell gestartet ({0}, {1} Kerne)
fr Blinki : moteur démarré ({0}, {1} cœurs)
it Blinki: motore avviato ({0}, {1} core)
rm Blinki: motor partì ({0}, {1} cores)
= Blinki: engine stopped ({a})
de Blinki: Sprachmodell gestoppt ({a})
fr Blinki : moteur arrêté ({a})
it Blinki: motore fermato ({a})
rm Blinki: motor fermà ({a})
= Blinki: engine {0} not built: {1}
de Blinki: Programm {0} nicht gebaut: {1}
fr Blinki : moteur {0} non compilé : {1}
it Blinki: motore {0} non compilato: {1}
rm Blinki: motor {0} betg construì: {1}
= Blinki: engine {0} {1} built
de Blinki: Programm {0} {1} gebaut
fr Blinki : moteur {0} {1} compilé
it Blinki: motore {0} {1} compilato
rm Blinki: motor {0} {1} construì
= Blinki: listening stopped ({a})
de Blinki: Zuhören beendet ({a})
fr Blinki : écoute terminée ({a})
it Blinki: ascolto terminato ({a})
rm Blinki: tadlar terminà ({a})
= Blinki: model deleted (frees about {0} MB)
de Blinki: Modell gelöscht (gibt etwa {0} MB frei)
fr Blinki : modèle supprimé (libère environ {0} Mo)
it Blinki: modello eliminato (libera circa {0} MB)
rm Blinki: model stizzà (dat libers var {0} MB)
= Blinki: model not loaded: {a}
de Blinki: Modell nicht geladen: {a}
fr Blinki : modèle non chargé : {a}
it Blinki: modello non caricato: {a}
rm Blinki: model betg chargià: {a}
= Blinki: model {0} loaded and checked ({1})
de Blinki: Modell {0} geladen und geprüft ({1})
fr Blinki : modèle {0} chargé et vérifié ({1})
it Blinki: modello {0} caricato e controllato ({1})
rm Blinki: model {0} chargià e controllà ({1})
= Blinki: not listening ({a}): {0}
de Blinki: hört nicht zu ({a}): {0}
fr Blinki : n'écoute pas ({a}) : {0}
it Blinki: non ascolta ({a}): {0}
rm Blinki: na taidla betg ({a}): {0}
= Blinki: one camera picture sent to the cloud (OK by {0})
de Blinki: ein Kamerabild in die Cloud gesendet (OK von {0})
fr Blinki : une image de la caméra envoyée au cloud (OK de {0})
it Blinki: un'immagine della camera inviata al cloud (OK di {0})
rm Blinki: in maletg da la camera tramess a la cloud (OK da {0})
= Blinki: one camera picture sent to the cloud (OK by {a})
de Blinki: ein Kamerabild in die Cloud gesendet (OK von {a})
fr Blinki : une image de la caméra envoyée au cloud (OK de {a})
it Blinki: un'immagine della camera inviata al cloud (OK di {a})
rm Blinki: in maletg da la camera tramess a la cloud (OK da {a})
= Blinki: push {0}
de Blinki: push {0}
fr Blinki: push {0}
it Blinki: push {0}
rm Blinki: push {0}
= Blinki: question (steuern, cloud) by {a}
de Blinki: Frage (Steuern, Cloud) von {a}
fr Blinki : question (commande, cloud) de {a}
it Blinki: domanda (comando, cloud) di {a}
rm Blinki: dumonda (manischar, cloud) da {a}
= Blinki: question ({a}, {0}) by {b}
de Blinki: Frage ({a}, {0}) von {b}
fr Blinki : question ({a}, {0}) de {b}
it Blinki: domanda ({a}, {0}) di {b}
rm Blinki: dumonda ({a}, {0}) da {b}
= Blinki: rights list changed ({a})
de Blinki: Rechte-Liste geändert ({a})
fr Blinki : liste des droits modifiée ({a})
it Blinki: lista dei permessi cambiata ({a})
rm Blinki: glista dals dretgs midada ({a})
= Blinki: setting {0} changed
de Blinki: Einstellung {0} geändert
fr Blinki : réglage {0} modifié
it Blinki: impostazione {0} cambiata
rm Blinki: parameter {0} midà
= Blinki: speech recognition model loaded and checked
de Blinki: Modell für die Spracherkennung geladen und geprüft
fr Blinki : modèle de reconnaissance vocale chargé et vérifié
it Blinki: modello di riconoscimento vocale caricato e controllato
rm Blinki: model per renconuscher la lingua chargià e controllà
= Blinki: suggestion «{a}» confirmed by {b}
de Blinki: Vorschlag «{a}» bestätigt von {b}
fr Blinki : proposition «{a}» confirmée par {b}
it Blinki: proposta «{a}» confermata da {b}
rm Blinki: proposta «{a}» confermada da {b}
= Blinki: the address belongs to Anthropic - format «Anthropic Messages»
de Blinki: die Adresse gehört Anthropic – Format «Anthropic Messages»
fr Blinki : l'adresse est celle d'Anthropic – format «Anthropic Messages»
it Blinki: l'indirizzo è di Anthropic – formato «Anthropic Messages»
rm Blinki: l'adressa è dad Anthropic – format «Anthropic Messages»
= Blinki: the cloud refuses «{a}» - once more without it
de Blinki: die Cloud lehnt «{a}» ab – nochmals ohne
fr Blinki : le cloud refuse «{a}» – nouvel essai sans
it Blinki: il cloud rifiuta «{a}» – riprovo senza
rm Blinki: la cloud refusa «{a}» – anc ina giada senza
= Blinki: {0}
de Blinki: {0}
fr Blinki: {0}
it Blinki: {0}
rm Blinki: {0}
= Blinki: {0} quiz questions into the game corner ({a})
de Blinki: {0} Quizfragen in die Spielecke ({a})
fr Blinki : {0} questions de quiz dans le coin jeux ({a})
it Blinki: {0} domande quiz nell'angolo giochi ({a})
rm Blinki: {0} dumondas da quiz en il chantun da gieus ({a})
= Blinki: {a} changed ({b})
de Blinki: {a} geändert ({b})
fr Blinki : {a} modifié ({b})
it Blinki: {a} cambiato ({b})
rm Blinki: {a} midà ({b})
= Blocked a request from another web page ({0}) to {1}
de Anfrage von einer fremden Webseite ({0}) an {1} blockiert
fr Requête d'une autre page web ({0}) vers {1} bloquée
it Richiesta da un'altra pagina web ({0}) a {1} bloccata
rm Dumonda d'ina autra pagina web ({0}) a {1} bloccada
= Bluetooth loudspeaker connected: {0}
de Bluetooth-Lautsprecher verbunden: {0}
fr Haut-parleur Bluetooth connecté : {0}
it Altoparlante Bluetooth collegato: {0}
rm Autpledader Bluetooth collià: {0}
= Bluetooth loudspeaker not reachable - trying again every minute
de Bluetooth-Lautsprecher nicht erreichbar – neuer Versuch jede Minute
fr Haut-parleur Bluetooth injoignable – nouvel essai chaque minute
it Altoparlante Bluetooth non raggiungibile – riprovo ogni minuto
rm Autpledader Bluetooth betg cuntanschibel – nova emprova mintga minuta
= Bluetooth loudspeaker {a}: {0}
de Bluetooth-Lautsprecher {a}: {0}
fr Haut-parleur Bluetooth {a} : {0}
it Altoparlante Bluetooth {a}: {0}
rm Autpledader Bluetooth {a}: {0}
= Blur faces when sharing: this OpenCV has no face or person detector - pictures and videos are not shared
de Gesichter unkenntlich beim Teilen: dieses OpenCV erkennt keine Gesichter oder Personen – Bilder und Videos werden nicht geteilt
fr Flouter les visages au partage : cet OpenCV ne détecte ni visages ni personnes – images et vidéos ne sont pas partagées
it Sfocare i volti alla condivisione: questo OpenCV non rileva volti né persone – immagini e video non vengono condivisi
rm Render nunenconuschibels ils vischs: quest OpenCV na renconuscha ni vischs ni persunas – maletgs e videos na vegnan betg partids
= Blur faces when sharing: this OpenCV has no face or person detector - pictures are shared without blurring
de Gesichter unkenntlich beim Teilen: dieses OpenCV erkennt keine Gesichter oder Personen – Bilder werden ohne Verwischen geteilt
fr Flouter les visages au partage : cet OpenCV ne détecte ni visages ni personnes – images partagées sans floutage
it Sfocare i volti alla condivisione: questo OpenCV non rileva volti né persone – immagini condivise senza sfocatura
rm Render nunenconuschibels ils vischs: quest OpenCV na renconuscha ni vischs ni persunas – maletgs partids senza sfumar
= Blur faces: failed, the picture is not shared ({0})
de Gesichter unkenntlich machen: fehlgeschlagen, das Bild wird nicht geteilt ({0})
fr Flouter les visages : échec, l’image n’est pas partagée ({0})
it Sfocare i volti: non riuscito, l’immagine non viene condivisa ({0})
rm Render nunenconuschibels ils vischs: betg reussì, il maletg na vegn betg partì ({0})
= Blur faces: {0}
de Gesichter unkenntlich machen: {0}
fr Flouter les visages : {0}
it Sfocare i volti: {0}
rm Render nunenconuschibels ils vischs: {0}
= Bundle of {0} detections in the pause sent
de Zusammenfassung von {0} Erkennungen aus der Pause gesendet
fr Résumé de {0} détections pendant la pause envoyé
it Riepilogo di {0} rilevamenti nella pausa inviato
rm Resumaziun da {0} renconuschientschas da la pausa tramessa
= Button message: {0}: {1}
de Meldung der Taste: {0}: {1}
fr Message de la touche : {0} : {1}
it Messaggio del tasto: {0}: {1}
rm Messadi da la tasta: {0}: {1}
= Button {0}: {1}: {2}
de Taste {0}: {1}: {2}
fr Touche {0} : {1} : {2}
it Tasto {0}: {1}: {2}
rm Tasta {0}: {1}: {2}
= Button «{0}» {1} press ({a}{b}): {2} - {c}
de Taste «{0}» gedrückt, {1} ({a}{b}): {2} – {c}
fr Touche «{0}», appui {1} ({a}{b}) : {2} – {c}
it Tasto «{0}», pressione {1} ({a}{b}): {2} – {c}
rm Tasta «{0}» smatgada, {1} ({a}{b}): {2} – {c}
= Button «{0}» {1} press ({a}{b}): {c}
de Taste «{0}» gedrückt, {1} ({a}{b}): {c}
fr Touche «{0}», appui {1} ({a}{b}) : {c}
it Tasto «{0}», pressione {1} ({a}{b}): {c}
rm Tasta «{0}» smatgada, {1} ({a}{b}): {c}
= Buttons on the device: {a}
de Tasten am Gerät: {a}
fr Touches de l'appareil : {a}
it Tasti sul dispositivo: {a}
rm Tastas vi da l'apparat: {a}
= Camera assistant OFF: {a} ({b})
de Kamera-Assistent AUS: {a} ({b})
fr Assistant caméra DÉSACTIVÉ : {a} ({b})
it Assistente camera SPENTO: {a} ({b})
rm Assistent da camera DEACTIVÀ: {a} ({b})
= Camera assistant ON ({0}, tracker {a}) - {b}{c}
de Kamera-Assistent EIN ({0}, Verfolger {a}) – {b}{c}
fr Assistant caméra ACTIVÉ ({0}, suiveur {a}) – {b}{c}
it Assistente camera ATTIVO ({0}, tracker {a}) – {b}{c}
rm Assistent da camera ACTIVÀ ({0}, tracker {a}) – {b}{c}
= Camera assistant: new target ({0}) - {a}
de Kamera-Assistent: neues Ziel ({0}) – {a}
fr Assistant caméra : nouvelle cible ({0}) – {a}
it Assistente camera: nuovo bersaglio ({0}) – {a}
rm Assistent da camera: nova mira ({0}) – {a}
= Camera assistant: record with the marking {a} ({b})
de Kamera-Assistent: mit Markierung aufnehmen {a} ({b})
fr Assistant caméra : enregistrer avec le marquage {a} ({b})
it Assistente camera: registrare con la marcatura {a} ({b})
rm Assistent da camera: registrar cun la marcaziun {a} ({b})
= Camera assistant: storage almost full - recording stopped, following goes on
de Kamera-Assistent: Speicher fast voll – Aufnahme gestoppt, Folgen geht weiter
fr Assistant caméra : stockage presque plein – enregistrement arrêté, le suivi continue
it Assistente camera: memoria quasi piena – registrazione fermata, l'inseguimento continua
rm Assistent da camera: memoria bunamain plaina – registraziun fermada, suandar cuntinuescha
= Camera assistant: target found again
de Kamera-Assistent: Ziel wieder gefunden
fr Assistant caméra : cible retrouvée
it Assistente camera: bersaglio ritrovato
rm Assistent da camera: mira puspè chattada
= Camera assistant: {0}: {1}
de Kamera-Assistent: {0}: {1}
fr Assistant caméra : {0} : {1}
it Assistente camera: {0}: {1}
rm Assistent da camera: {0}: {1}
= Camera assistant: {a}
de Kamera-Assistent: {a}
fr Assistant caméra : {a}
it Assistente camera: {a}
rm Assistent da camera: {a}
= Camera loop error (restarted): {0}: {1} | {2}
de Fehler in der Kamera-Schleife (neu gestartet): {0}: {1} | {2}
fr Erreur de la boucle caméra (redémarrée) : {0} : {1} | {2}
it Errore nel ciclo della camera (riavviato): {0}: {1} | {2}
rm Errur en la schlaifa da la camera (reaviada): {0}: {1} | {2}
= Camera picture: turned {0}°{a}
de Kamerabild: um {0}° gedreht{a}
fr Image de la caméra : tournée de {0}°{a}
it Immagine della camera: girata di {0}°{a}
rm Maletg da la camera: volvì per {0}°{a}
= Camera scan: {0} camera(s) found
de Kamera-Suche: {0} Kamera(s) gefunden
fr Recherche de caméras : {0} trouvée(s)
it Ricerca camere: {0} trovata/e
rm Tschertga da cameras: {0} chattada(s)
= Camera stopped delivering frames - reconnecting
de Die Kamera liefert keine Bilder mehr – wird neu verbunden
fr La caméra ne donne plus d'images – reconnexion
it La camera non dà più immagini – riconnessione
rm La camera na dat nagins maletgs pli – vegn colliada danovamain
= Camera {0}: picture turned {1}°{a}
de Kamera {0}: Bild um {1}° gedreht{a}
fr Caméra {0} : image tournée de {1}°{a}
it Camera {0}: immagine girata di {1}°{a}
rm Camera {0}: maletg volvì per {1}°{a}
= Camera {0}: {1}
de Kamera {0}: {1}
fr Caméra {0} : {1}
it Camera {0}: {1}
rm Camera {0}: {1}
= Campfire games ended ({a}) - back to camping
de Lagerfeuer-Spiele beendet ({a}) – zurück zu Camping
fr Jeux au feu de camp terminés ({a}) – retour au camping
it Giochi al fuoco finiti ({a}) – ritorno al campeggio
rm Gieus al fieu terminads ({a}) – enavos a camping
= Camping profile OFF - previous settings restored
de Camping-Profil AUS – vorherige Einstellungen zurück
fr Profil camping DÉSACTIVÉ – anciens réglages rétablis
it Profilo campeggio SPENTO – impostazioni precedenti ripristinate
rm Profil camping DEACTIVÀ – parameters precedents restaurads
= Camping profile ON
de Camping-Profil EIN
fr Profil camping ACTIVÉ
it Profilo campeggio ATTIVO
rm Profil camping ACTIVÀ
= Case v6 beta: 3D model not loaded: {a}
de Gehäuse v6 Beta: 3D-Modell nicht geladen: {a}
fr Boîtier v6 bêta : modèle 3D non chargé : {a}
it Custodia v6 beta: modello 3D non caricato: {a}
rm Chascha v6 beta: model 3D betg chargià: {a}
= Case v6 beta: print data loaded and checked ({0})
de Gehäuse v6 Beta: Druckdaten geladen und geprüft ({0})
fr Boîtier v6 bêta : données d'impression chargées et vérifiées ({0})
it Custodia v6 beta: dati di stampa caricati e controllati ({0})
rm Chascha v6 beta: datas da stampa chargiadas e controlladas ({0})
= Case v6 beta: print data not loaded: {a}
de Gehäuse v6 Beta: Druckdaten nicht geladen: {a}
fr Boîtier v6 bêta : données d'impression non chargées : {a}
it Custodia v6 beta: dati di stampa non caricati: {a}
rm Chascha v6 beta: datas da stampa betg chargiadas: {a}
= Case v7 beta: 3D model not loaded: {a}
de Gehäuse v7 Beta: 3D-Modell nicht geladen: {a}
fr Boîtier v7 bêta : modèle 3D non chargé : {a}
it Custodia v7 beta: modello 3D non caricato: {a}
rm Chascha v7 beta: model 3D betg chargià: {a}
= Case v7 beta: print data loaded and checked ({0})
de Gehäuse v7 Beta: Druckdaten geladen und geprüft ({0})
fr Boîtier v7 bêta : données d'impression chargées et vérifiées ({0})
it Custodia v7 beta: dati di stampa caricati e controllati ({0})
rm Chascha v7 beta: datas da stampa chargiadas e controlladas ({0})
= Case v7 beta: print data not loaded: {a}
de Gehäuse v7 Beta: Druckdaten nicht geladen: {a}
fr Boîtier v7 bêta : données d'impression non chargées : {a}
it Custodia v7 beta: dati di stampa non caricati: {a}
rm Chascha v7 beta: datas da stampa betg chargiadas: {a}
= Certificate could not be made: {0}
de Zertifikat konnte nicht erstellt werden: {0}
fr Impossible de créer le certificat : {0}
it Certificato non creato: {0}
rm Certificat betg creà: {0}
= Certificate could not be switched ({0}): {1}
de Zertifikat liess sich nicht umstellen ({0}): {1}
fr Impossible de changer de certificat ({0}) : {1}
it Certificato non commutabile ({0}): {1}
rm Certificat na sa lascha betg midar ({0}): {1}
= Charge anyway ({a}): for {0} h, the cold protection is off until then
de Trotzdem laden ({a}): für {0} h, der Kälteschutz ist so lange aus
fr Charger quand même ({a}) : pendant {0} h, la protection contre le froid est désactivée
it Carica comunque ({a}): per {0} h, la protezione dal freddo è spenta fino ad allora
rm Tuttina chargiar ({a}): per {0} h, la protecziun cunter fraid è uschè ditg deactivada
= Charge anyway ended ({a})
de Trotzdem laden beendet ({a})
fr Charger quand même terminé ({a})
it Carica comunque terminata ({a})
rm Tuttina chargiar terminà ({a})
= Charge anyway: the time is over - the cold protection holds charging again
de Trotzdem laden: die Zeit ist um – der Kälteschutz hält das Laden wieder an
fr Charger quand même : temps écoulé – la protection contre le froid bloque de nouveau la charge
it Carica comunque: tempo scaduto – la protezione dal freddo blocca di nuovo la carica
rm Tuttina chargiar: il temp è passà – la protecziun cunter fraid ferma puspè il chargiar
= Charge LED error: {0}
de Fehler der Lade-LED: {0}
fr Erreur de la LED de charge : {0}
it Errore del LED di carica: {0}
rm Errur da la LED da chargiar: {0}
= Charge LED on GPIO {0}
de Lade-LED an GPIO {0}
fr LED de charge sur GPIO {0}
it LED di carica su GPIO {0}
rm LED da chargiar vi da GPIO {0}
= Charging allowed again (GPIO 16) - battery {0} %{a}
de Laden wieder erlaubt (GPIO 16) – Akku {0} %{a}
fr Charge de nouveau permise (GPIO 16) – batterie {0} %{a}
it Carica di nuovo permessa (GPIO 16) – batteria {0} %{a}
rm Chargiar puspè lubì (GPIO 16) – accu {0} %{a}
= Charging allowed again (GPIO 16): no charging control without the data zip
de Laden wieder erlaubt (GPIO 16): ohne Zusatzdatei keine Lade-Steuerung
fr Charge de nouveau permise (GPIO 16) : pas de contrôle de charge sans le fichier de données
it Carica di nuovo permessa (GPIO 16): nessun controllo di carica senza il file dati
rm Chargiar puspè lubì (GPIO 16): nagina controlla da chargiar senza la datoteca da datas
= Charging at {0} °C ({1}): without a BME280 MoveEye cannot stop it
de Laden bei {0} °C ({1}): ohne BME280 kann MoveEye es nicht stoppen
fr Charge à {0} °C ({1}) : sans BME280, MoveEye ne peut pas l'arrêter
it Carica a {0} °C ({1}): senza un BME280 MoveEye non può fermarla
rm Chargiar tar {0} °C ({1}): senza BME280 na po MoveEye betg fermar
= Charging control GPIO 16: {a}
de Lade-Steuerung GPIO 16: {a}
fr Contrôle de charge GPIO 16 : {a}
it Controllo di carica GPIO 16: {a}
rm Controlla da chargiar GPIO 16: {a}
= Charging switched off (GPIO 16): {a} - battery {0} %{b}
de Laden ausgeschaltet (GPIO 16): {a} – Akku {0} %{b}
fr Charge désactivée (GPIO 16) : {a} – batterie {0} %{b}
it Carica disattivata (GPIO 16): {a} – batteria {0} %{b}
rm Chargiar deactivà (GPIO 16): {a} – accu {0} %{b}
= Chat with Claude control ({0}): {1} {2} - «{3}»: {a}
de Steuern im Chat mit Claude ({0}): {1} {2} – «{3}»: {a}
fr Commande du chat avec Claude ({0}) : {1} {2} – «{3}» : {a}
it Comando della chat con Claude ({0}): {1} {2} – «{3}»: {a}
rm Manischar en il chat cun Claude ({0}): {1} {2} – «{3}»: {a}
= Chat with Claude control: {0} - not done: {a}
de Steuern im Chat mit Claude: {0} – nicht gemacht: {a}
fr Commande du chat avec Claude : {0} – pas fait : {a}
it Comando della chat con Claude: {0} – non fatto: {a}
rm Manischar en il chat cun Claude: {0} – betg fatg: {a}
= Chat with Claude control: {0} refused - after reading data no action in the same answer
de Steuern im Chat mit Claude: {0} abgelehnt – nach dem Lesen von Daten keine Aktion in derselben Antwort
fr Commande du chat avec Claude : {0} refusé – après lecture de données, pas d'action dans la même réponse
it Comando della chat con Claude: {0} rifiutato – dopo la lettura di dati nessuna azione nella stessa risposta
rm Manischar en il chat cun Claude: {0} refusà – suenter avair legì datas nagina acziun en la medema resposta
= Chat with Claude control: {0} refused - «never» in the rights list
de Steuern im Chat mit Claude: {0} abgelehnt – «nie» in der Rechte-Liste
fr Commande du chat avec Claude : {0} refusé – «jamais» dans la liste des droits
it Comando della chat con Claude: {0} rifiutato – «mai» nella lista dei permessi
rm Manischar en il chat cun Claude: {0} refusà – «mai» en la glista dals dretgs
= Chat with Claude control: {0} waits for the confirmation - «{1}»
de Steuern im Chat mit Claude: {0} wartet auf die Bestätigung – «{1}»
fr Commande du chat avec Claude : {0} attend la confirmation – «{1}»
it Comando della chat con Claude: {0} aspetta la conferma – «{1}»
rm Manischar en il chat cun Claude: {0} spetga la conferma – «{1}»
= Chat with Claude: a PIN was typed into the message - not sent, nothing done
de Chat mit Claude: eine PIN stand in der Nachricht – nicht gesendet, nichts gemacht
fr Chat avec Claude : un PIN était écrit dans le message – non envoyé, rien fait
it Chat con Claude: un PIN era scritto nel messaggio – non inviato, niente fatto
rm Chat cun Claude: in PIN steva en il messadi – betg tramess, nagut fatg
= Chat with Claude: answer ended without a result after tools ({a})
de Chat mit Claude: Antwort nach Werkzeugen ohne Ergebnis beendet ({a})
fr Chat avec Claude : réponse terminée sans résultat après les outils ({a})
it Chat con Claude: risposta finita senza risultato dopo gli strumenti ({a})
rm Chat cun Claude: resposta finida senza resultat suenter ils utensils ({a})
= Chat with Claude: backpack file «{0}» read
de Chat mit Claude: Rucksack-Datei «{0}» gelesen
fr Chat avec Claude : fichier du sac à dos «{0}» lu
it Chat con Claude: file dello zaino «{0}» letto
rm Chat cun Claude: datoteca dal satgados «{0}» legida
= Chat with Claude: backpack picture «{0}» read
de Chat mit Claude: Rucksack-Bild «{0}» gelesen
fr Chat avec Claude : image du sac à dos «{0}» lue
it Chat con Claude: immagine dello zaino «{0}» letta
rm Chat cun Claude: maletg dal satgados «{0}» legì
= Chat with Claude: backpack text {0}
de Chat mit Claude: Rucksack-Text {0}
fr Chat avec Claude : texte du sac à dos {0}
it Chat con Claude: testo dello zaino {0}
rm Chat cun Claude: text dal satgados {0}
= Chat with Claude: camera picture refused - the message did not ask for it
de Chat mit Claude: Kamerabild abgelehnt – die Nachricht hat nicht danach gefragt
fr Chat avec Claude : image de la caméra refusée – le message ne la demandait pas
it Chat con Claude: immagine della camera rifiutata – il messaggio non la chiedeva
rm Chat cun Claude: maletg da la camera refusà – il messadi n'ha betg dumandà
= Chat with Claude: change of rules / memories not confirmed - nothing changed
de Chat mit Claude: Änderung an Regeln / Erinnerungen nicht bestätigt – nichts geändert
fr Chat avec Claude : modification des règles / souvenirs non confirmée – rien changé
it Chat con Claude: modifica di regole / ricordi non confermata – niente cambiato
rm Chat cun Claude: midada da reglas / regurdientschas betg confermada – nagut midà
= Chat with Claude: control text {0}
de Chat mit Claude: Steuer-Text {0}
fr Chat avec Claude : texte de commande {0}
it Chat con Claude: testo di comando {0}
rm Chat cun Claude: text da cumond {0}
= Chat with Claude: control tools {0}
de Chat mit Claude: Steuer-Werkzeuge {0}
fr Chat avec Claude : outils de commande {0}
it Chat con Claude: strumenti di comando {0}
rm Chat cun Claude: utensils da cumond {0}
= Chat with Claude: earlier thinking no longer fits the conversation - left out, once more
de Chat mit Claude: früheres Denken passt nicht mehr zum Gespräch – weggelassen, nochmals
fr Chat avec Claude : une réflexion précédente ne correspond plus à la conversation – omise, nouvel essai
it Chat con Claude: il ragionamento precedente non si adatta più alla conversazione – omesso, riprovo
rm Chat cun Claude: pensar precedent na constat betg pli cun il discurs – laschà davent, anc ina giada
= Chat with Claude: folders for rules / memories not created ({0})
de Chat mit Claude: Ordner für Regeln / Erinnerungen nicht erstellt ({0})
fr Chat avec Claude : dossiers pour règles / souvenirs non créés ({0})
it Chat con Claude: cartelle per regole / ricordi non create ({0})
rm Chat cun Claude: ordinaturs per reglas / regurdientschas betg creads ({0})
= Chat with Claude: incomplete thinking blocks left out
de Chat mit Claude: unvollständige Denk-Blöcke weggelassen
fr Chat avec Claude : blocs de réflexion incomplets omis
it Chat con Claude: blocchi di ragionamento incompleti omessi
rm Chat cun Claude: blocs da pensar nuncumplets laschads davent
= Chat with Claude: knowledge chapter «{a}» {0}
de Chat mit Claude: Wissens-Kapitel «{a}» {0}
fr Chat avec Claude : chapitre de connaissances «{a}» {0}
it Chat con Claude: capitolo di conoscenze «{a}» {0}
rm Chat cun Claude: chapitel da savida «{a}» {0}
= Chat with Claude: knowledge file made ({0} characters, {1} ms)
de Chat mit Claude: Wissens-Datei erstellt ({0} Zeichen, {1} ms)
fr Chat avec Claude : fichier de connaissances créé ({0} caractères, {1} ms)
it Chat con Claude: file di conoscenze creato ({0} caratteri, {1} ms)
rm Chat cun Claude: datoteca da savida creada ({0} segns, {1} ms)
= Chat with Claude: knowledge looked up ({a})
de Chat mit Claude: im Wissen nachgeschlagen ({a})
fr Chat avec Claude : connaissances consultées ({a})
it Chat con Claude: conoscenze consultate ({a})
rm Chat cun Claude: consultà la savida ({a})
= Chat with Claude: list of models fetched ({0})
de Chat mit Claude: Liste der Modelle geholt ({0})
fr Chat avec Claude : liste des modèles récupérée ({0})
it Chat con Claude: lista dei modelli scaricata ({0})
rm Chat cun Claude: glista dals models chargiada ({0})
= Chat with Claude: list of models not available ({0})
de Chat mit Claude: Liste der Modelle nicht verfügbar ({0})
fr Chat avec Claude : liste des modèles indisponible ({0})
it Chat con Claude: lista dei modelli non disponibile ({0})
rm Chat cun Claude: glista dals models betg disponibla ({0})
= Chat with Claude: list of models: {0}
de Chat mit Claude: Liste der Modelle: {0}
fr Chat avec Claude : liste des modèles : {0}
it Chat con Claude: lista dei modelli: {0}
rm Chat cun Claude: glista dals models: {0}
= Chat with Claude: MoveEye description read ({a})
de Chat mit Claude: Beschreibung von MoveEye gelesen ({a})
fr Chat avec Claude : description de MoveEye lue ({a})
it Chat con Claude: descrizione di MoveEye letta ({a})
rm Chat cun Claude: descripziun da MoveEye legida ({a})
= Chat with Claude: no answer ({a})
de Chat mit Claude: keine Antwort ({a})
fr Chat avec Claude : pas de réponse ({a})
it Chat con Claude: nessuna risposta ({a})
rm Chat cun Claude: nagina resposta ({a})
= Chat with Claude: one camera picture sent to Claude (asked by the administrator)
de Chat mit Claude: ein Kamerabild an Claude gesendet (vom Administrator verlangt)
fr Chat avec Claude : une image de la caméra envoyée à Claude (demandée par l'administrateur)
it Chat con Claude: un'immagine della camera inviata a Claude (richiesta dall'amministratore)
rm Chat cun Claude: in maletg da la camera tramess a Claude (dumandà da l'administratur)
= Chat with Claude: preview of the recording {0} sent to Claude
de Chat mit Claude: Vorschau der Aufnahme {0} an Claude gesendet
fr Chat avec Claude : aperçu de l'enregistrement {0} envoyé à Claude
it Chat con Claude: anteprima della registrazione {0} inviata a Claude
rm Chat cun Claude: prevista da la registraziun {0} tramessa a Claude
= Chat with Claude: profile not read ({0})
de Chat mit Claude: Profil nicht gelesen ({0})
fr Chat avec Claude : profil non lu ({0})
it Chat con Claude: profilo non letto ({0})
rm Chat cun Claude: profil betg legì ({0})
= Chat with Claude: profile «{a}» chosen
de Chat mit Claude: Profil «{a}» gewählt
fr Chat avec Claude : profil «{a}» choisi
it Chat con Claude: profilo «{a}» scelto
rm Chat cun Claude: profil «{a}» tschernì
= Chat with Claude: profiles not made ({0})
de Chat mit Claude: Profile nicht erstellt ({0})
fr Chat avec Claude : profils non créés ({0})
it Chat con Claude: profili non creati ({0})
rm Chat cun Claude: profils betg creads ({0})
= Chat with Claude: profiles «{0}» checked in «{1}/{2}/{3}»
de Chat mit Claude: Profile «{0}» geprüft in «{1}/{2}/{3}»
fr Chat avec Claude : profils «{0}» vérifiés dans «{1}/{2}/{3}»
it Chat con Claude: profili «{0}» controllati in «{1}/{2}/{3}»
rm Chat cun Claude: profils «{0}» controllads en «{1}/{2}/{3}»
= Chat with Claude: profiles: {0}
de Chat mit Claude: Profile: {0}
fr Chat avec Claude : profils : {0}
it Chat con Claude: profili: {0}
rm Chat cun Claude: profils: {0}
= Chat with Claude: proposal for «{0}» declined - nothing written
de Chat mit Claude: Vorschlag für «{0}» abgelehnt – nichts geschrieben
fr Chat avec Claude : proposition pour «{0}» refusée – rien écrit
it Chat con Claude: proposta per «{0}» rifiutata – niente scritto
rm Chat cun Claude: proposta per «{0}» refusada – nagut scrit
= Chat with Claude: proposal to {0} «{1}» - waits for the administrator
de Chat mit Claude: Vorschlag {0} «{1}» – wartet auf den Administrator
fr Chat avec Claude : proposition {0} «{1}» – attend l'administrateur
it Chat con Claude: proposta {0} «{1}» – aspetta l'amministratore
rm Chat cun Claude: proposta {0} «{1}» – spetga l'administratur
= Chat with Claude: push {0}
de Chat mit Claude: Push {0}
fr Chat avec Claude : push {0}
it Chat con Claude: push {0}
rm Chat cun Claude: push {0}
= Chat with Claude: question card ({0}) shown
de Chat mit Claude: Fragekarte ({0}) gezeigt
fr Chat avec Claude : carte question ({0}) affichée
it Chat con Claude: scheda domanda ({0}) mostrata
rm Chat cun Claude: carta da dumonda ({0}) mussada
= Chat with Claude: question card answered ({0})
de Chat mit Claude: Fragekarte beantwortet ({0})
fr Chat avec Claude : carte question répondue ({0})
it Chat con Claude: scheda domanda risposta ({0})
rm Chat cun Claude: carta da dumonda respundida ({0})
= Chat with Claude: question card answered by voice ({0})
de Chat mit Claude: Fragekarte mit der Stimme beantwortet ({0})
fr Chat avec Claude : carte question répondue à la voix ({0})
it Chat con Claude: scheda domanda risposta a voce ({0})
rm Chat cun Claude: carta da dumonda respundida cun la vusch ({0})
= Chat with Claude: read tools text {0}
de Chat mit Claude: Text der Lese-Werkzeuge {0}
fr Chat avec Claude : texte des outils de lecture {0}
it Chat con Claude: testo degli strumenti di lettura {0}
rm Chat cun Claude: text dals utensils da leger {0}
= Chat with Claude: reading the card {0}
de Chat mit Claude: Vorlesen der Karte {0}
fr Chat avec Claude : lecture de la carte {0}
it Chat con Claude: lettura della scheda {0}
rm Chat cun Claude: preleger la carta {0}
= Chat with Claude: recordings searched ({0} of {1})
de Chat mit Claude: Aufnahmen durchsucht ({0} von {1})
fr Chat avec Claude : enregistrements parcourus ({0} sur {1})
it Chat con Claude: registrazioni cercate ({0} di {1})
rm Chat cun Claude: registraziuns tschertgadas ({0} da {1})
= Chat with Claude: reminder push {0}
de Chat mit Claude: Push der Erinnerung {0}
fr Chat avec Claude : push du rappel {0}
it Chat con Claude: push del promemoria {0}
rm Chat cun Claude: push da la regurdientscha {0}
= Chat with Claude: reminder {0} deleted (confirmed by the administrator)
de Chat mit Claude: Erinnerung {0} gelöscht (vom Administrator bestätigt)
fr Chat avec Claude : rappel {0} supprimé (confirmé par l'administrateur)
it Chat con Claude: promemoria {0} eliminato (confermato dall'amministratore)
rm Chat cun Claude: regurdientscha {0} stizzada (confermà da l'administratur)
= Chat with Claude: reminder {0} for {1}
de Chat mit Claude: Erinnerung {0} für {1}
fr Chat avec Claude : rappel {0} pour {1}
it Chat con Claude: promemoria {0} per {1}
rm Chat cun Claude: regurdientscha {0} per {1}
= Chat with Claude: reminder {0} {a}
de Chat mit Claude: Erinnerung {0} {a}
fr Chat avec Claude : rappel {0} {a}
it Chat con Claude: promemoria {0} {a}
rm Chat cun Claude: regurdientscha {0} {a}
= Chat with Claude: reminders not saved ({0})
de Chat mit Claude: Erinnerungen nicht gespeichert ({0})
fr Chat avec Claude : rappels non enregistrés ({0})
it Chat con Claude: promemoria non salvati ({0})
rm Chat cun Claude: regurdientschas betg memorisadas ({0})
= Chat with Claude: reminders {0}
de Chat mit Claude: Erinnerungen {0}
fr Chat avec Claude : rappels {0}
it Chat con Claude: promemoria {0}
rm Chat cun Claude: regurdientschas {0}
= Chat with Claude: robot text {0}
de Chat mit Claude: Roboter-Text {0}
fr Chat avec Claude : texte du robot {0}
it Chat con Claude: testo del robot {0}
rm Chat cun Claude: text dal robot {0}
= Chat with Claude: rules / memories not read ({0})
de Chat mit Claude: Regeln / Erinnerungen nicht gelesen ({0})
fr Chat avec Claude : règles / souvenirs non lus ({0})
it Chat con Claude: regole / ricordi non letti ({0})
rm Chat cun Claude: reglas / regurdientschas betg legidas ({0})
= Chat with Claude: rules / memories over {0} KB - {1} oldest files not sent
de Chat mit Claude: Regeln / Erinnerungen über {0} KB – die {1} ältesten Dateien nicht gesendet
fr Chat avec Claude : règles / souvenirs de plus de {0} Ko – les {1} fichiers les plus anciens non envoyés
it Chat con Claude: regole / ricordi oltre {0} KB – i {1} file più vecchi non inviati
rm Chat cun Claude: reglas / regurdientschas sur {0} KB – las {1} datotecas las pli veglias betg tramessas
= Chat with Claude: sandbox upload {a}
de Chat mit Claude: in die Sandbox Geladenes {a}
fr Chat avec Claude : envoi vers la sandbox {a}
it Chat con Claude: file caricato nella sandbox {a}
rm Chat cun Claude: datoteca en la sandbox {a}
= Chat with Claude: setting {0} = {1}
de Chat mit Claude: Einstellung {0} = {1}
fr Chat avec Claude : réglage {0} = {1}
it Chat con Claude: impostazione {0} = {1}
rm Chat cun Claude: parameter {0} = {1}
= Chat with Claude: shared backpack file «{0}» read
de Chat mit Claude: geteilte Rucksack-Datei «{0}» gelesen
fr Chat avec Claude : fichier partagé du sac à dos «{0}» lu
it Chat con Claude: file condiviso dello zaino «{0}» letto
rm Chat cun Claude: datoteca partida dal satgados «{0}» legida
= Chat with Claude: show / card text {0}
de Chat mit Claude: Text zum Zeigen / zur Karte {0}
fr Chat avec Claude : texte d'affichage / de carte {0}
it Chat con Claude: testo mostra / scheda {0}
rm Chat cun Claude: text per mussar / carta {0}
= Chat with Claude: sources not shown ({0})
de Chat mit Claude: Quellen nicht gezeigt ({0})
fr Chat avec Claude : sources non affichées ({0})
it Chat con Claude: fonti non mostrate ({0})
rm Chat cun Claude: funtaunas betg mussadas ({0})
= Chat with Claude: spoken answer to the question card unclear - MoveEye asks again
de Chat mit Claude: gesprochene Antwort auf die Fragekarte unklar – MoveEye fragt nochmals
fr Chat avec Claude : réponse orale à la carte question pas claire – MoveEye redemande
it Chat con Claude: risposta a voce alla scheda poco chiara – MoveEye richiede
rm Chat cun Claude: resposta discurrida a la carta betg clera – MoveEye dumonda danovamain
= Chat with Claude: spoken card answer {0}
de Chat mit Claude: gesprochene Antwort zur Karte {0}
fr Chat avec Claude : réponse orale à la carte {0}
it Chat con Claude: risposta a voce alla scheda {0}
rm Chat cun Claude: resposta discurrida a la carta {0}
= Chat with Claude: system text {0} ({1})
de Chat mit Claude: Systemtext {0} ({1})
fr Chat avec Claude : texte système {0} ({1})
it Chat con Claude: testo di sistema {0} ({1})
rm Chat cun Claude: text dal sistem {0} ({1})
= Chat with Claude: the service found a tool step without its result - history repaired, once more
de Chat mit Claude: der Dienst fand einen Werkzeug-Schritt ohne Ergebnis – Verlauf repariert, nochmals
fr Chat avec Claude : le service a trouvé une étape d'outil sans résultat – historique réparé, nouvel essai
it Chat con Claude: il servizio ha trovato un passo senza risultato – cronologia riparata, riprovo
rm Chat cun Claude: il servetsch ha chattà in pass d'utensil senza resultat – istorgia reparada, anc ina giada
= Chat with Claude: the service refuses code execution for this model ({0})
de Chat mit Claude: der Dienst führt mit diesem Modell keinen Code aus ({0})
fr Chat avec Claude : le service refuse l'exécution de code pour ce modèle ({0})
it Chat con Claude: il servizio rifiuta l'esecuzione di codice per questo modello ({0})
rm Chat cun Claude: il servetsch refusa d'exequir code cun quest model ({0})
= Chat with Claude: the service refuses {0} - {1}
de Chat mit Claude: der Dienst lehnt {0} ab – {1}
fr Chat avec Claude : le service refuse {0} – {1}
it Chat con Claude: il servizio rifiuta {0} – {1}
rm Chat cun Claude: il servetsch refusa {0} – {1}
= Chat with Claude: tool hook {0} ({1})
de Chat mit Claude: Werkzeug-Haken {0} ({1})
fr Chat avec Claude : crochet d'outil {0} ({1})
it Chat con Claude: hook dello strumento {0} ({1})
rm Chat cun Claude: crutg d'utensil {0} ({1})
= Chat with Claude: tool steps without their partner repaired before sending
de Chat mit Claude: Werkzeug-Schritte ohne Gegenstück vor dem Senden repariert
fr Chat avec Claude : étapes d'outils sans leur pendant réparées avant l'envoi
it Chat con Claude: passi degli strumenti senza controparte riparati prima dell'invio
rm Chat cun Claude: pass d'utensils senza partenari reparads avant il trametter
= Chat with Claude: tool {0} {1}
de Chat mit Claude: Werkzeug {0} {1}
fr Chat avec Claude : outil {0} {1}
it Chat con Claude: strumento {0} {1}
rm Chat cun Claude: utensil {0} {1}
= Chat with Claude: tool {a} {0}
de Chat mit Claude: Werkzeug {a} {0}
fr Chat avec Claude : outil {a} {0}
it Chat con Claude: strumento {a} {0}
rm Chat cun Claude: utensil {a} {0}
= Chat with Claude: tools view {0} ({1})
de Chat mit Claude: Werkzeug-Ansicht {0} ({1})
fr Chat avec Claude : vue des outils {0} ({1})
it Chat con Claude: vista strumenti {0} ({1})
rm Chat cun Claude: vista dals utensils {0} ({1})
= Chat with Claude: video start not confirmed - nothing started
de Chat mit Claude: Video-Start nicht bestätigt – nichts gestartet
fr Chat avec Claude : lancement de la vidéo non confirmé – rien lancé
it Chat con Claude: avvio del video non confermato – niente avviato
rm Chat cun Claude: start dal video betg confermà – nagut partì
= Chat with Claude: video start waits for the confirmation - {0} «{1}»
de Chat mit Claude: Video-Start wartet auf die Bestätigung – {0} «{1}»
fr Chat avec Claude : le lancement de la vidéo attend la confirmation – {0} «{1}»
it Chat con Claude: l'avvio del video aspetta la conferma – {0} «{1}»
rm Chat cun Claude: il start dal video spetga la conferma – {0} «{1}»
= Chat with Claude: video text {0}
de Chat mit Claude: Video-Text {0}
fr Chat avec Claude : texte vidéo {0}
it Chat con Claude: testo del video {0}
rm Chat cun Claude: text dal video {0}
= Chat with Claude: video tool {0}
de Chat mit Claude: Video-Werkzeug {0}
fr Chat avec Claude : outil vidéo {0}
it Chat con Claude: strumento video {0}
rm Chat cun Claude: utensil da video {0}
= Chat with Claude: {0} action(s) not confirmed - nothing changed
de Chat mit Claude: {0} Aktion(en) nicht bestätigt – nichts geändert
fr Chat avec Claude : {0} action(s) non confirmée(s) – rien changé
it Chat con Claude: {0} azione/i non confermata/e – niente cambiato
rm Chat cun Claude: {0} acziun(s) betg confermada(s) – nagut midà
= Chat with Claude: {0} control action(s) not confirmed - nothing done
de Chat mit Claude: {0} Steuer-Aktion(en) nicht bestätigt – nichts gemacht
fr Chat avec Claude : {0} action(s) de commande non confirmée(s) – rien fait
it Chat con Claude: {0} azione/i di comando non confermata/e – niente fatto
rm Chat cun Claude: {0} acziun(s) da cumond betg confermada(s) – nagut fatg
= Chat with Claude: {0} log lines read
de Chat mit Claude: {0} Protokoll-Zeilen gelesen
fr Chat avec Claude : {0} lignes du journal lues
it Chat con Claude: {0} righe del registro lette
rm Chat cun Claude: {0} lingias dal protocol legidas
= Chat with Claude: {0} picture(s) / video(s) shown in the chat
de Chat mit Claude: {0} Bild(er) / Video(s) im Chat gezeigt
fr Chat avec Claude : {0} image(s) / vidéo(s) affichée(s) dans le chat
it Chat con Claude: {0} immagine/i / video mostrati nella chat
rm Chat cun Claude: {0} maletg(s) / video(s) mussà(ds) en il chat
= Chat with Claude: {a} «{0}/{1}» waits for the phrase
de Chat mit Claude: {a} «{0}/{1}» wartet auf das Codewort
fr Chat avec Claude : {a} «{0}/{1}» attend la formule
it Chat con Claude: {a} «{0}/{1}» aspetta la formula
rm Chat cun Claude: {a} «{0}/{1}» spetga la formla
= Chat with Claude: «{0}/{1}» loaded into the sandbox
de Chat mit Claude: «{0}/{1}» in die Sandbox geladen
fr Chat avec Claude : «{0}/{1}» chargé dans la sandbox
it Chat con Claude: «{0}/{1}» caricato nella sandbox
rm Chat cun Claude: «{0}/{1}» chargià en la sandbox
= Chat with Claude: «{0}» looks like MoveEye settings - not given to Claude
de Chat mit Claude: «{0}» sieht nach MoveEye-Einstellungen aus – nicht an Claude gegeben
fr Chat avec Claude : «{0}» ressemble à des réglages MoveEye – pas donné à Claude
it Chat con Claude: «{0}» sembra contenere impostazioni di MoveEye – non dato a Claude
rm Chat cun Claude: «{0}» para dad esser parameters da MoveEye – betg dà a Claude
= Chat with Claude: «{0}» {a} after the administrator's Yes{b}
de Chat mit Claude: «{0}» {a} nach dem Ja des Administrators{b}
fr Chat avec Claude : «{0}» {a} après le oui de l'administrateur{b}
it Chat con Claude: «{0}» {a} dopo il sì dell'amministratore{b}
rm Chat cun Claude: «{0}» {a} suenter il gea da l'administratur{b}
= Check learning pictures: {0}
de Lernbilder prüfen: {0}
fr Contrôle des images d'apprentissage : {0}
it Controllo immagini di apprendimento: {0}
rm Controllar ils maletgs d'emprender: {0}
= Chromium does not start: system libraries are missing. Once in a terminal: sudo {0} -m playwright install-deps chromium
de Chromium startet nicht: es fehlen System-Bibliotheken. Einmal im Terminal: sudo {0} -m playwright install-deps chromium
fr Chromium ne démarre pas : des bibliothèques système manquent. Une fois dans un terminal : sudo {0} -m playwright install-deps chromium
it Chromium non parte: mancano librerie di sistema. Una volta in un terminale: sudo {0} -m playwright install-deps chromium
rm Chromium na parta betg: bibliotecas dal sistem mancan. Ina giada en il terminal: sudo {0} -m playwright install-deps chromium
= Clap switch ({0}×): {a}
de Klatschschalter ({0}×): {a}
fr Interrupteur à claquement ({0}×) : {a}
it Interruttore a battito ({0}×): {a}
rm Interruptur da batter ({0}×): {a}
= Clap switch: disarming needs the PIN
de Klatschschalter: zum Ausschalten des Schutzes braucht es die PIN
fr Interrupteur à claquement : le PIN est nécessaire pour désactiver
it Interruttore a battito: per disattivare serve il PIN
rm Interruptur da batter: per deactivar dovri il PIN
= Clap switch: {0}
de Klatschschalter: {0}
fr Interrupteur à claquement : {0}
it Interruttore a battito: {0}
rm Interruptur da batter: {0}
= Claude Code tasks (automatically): {0}
de Aufträge von Claude Code (automatisch): {0}
fr Tâches Claude Code (automatiques) : {0}
it Compiti di Claude Code (automatici): {0}
rm Incumbensas da Claude Code (automaticamain): {0}
= Claude Code tasks: GitHub HTTP {0}
de Aufträge von Claude Code: GitHub HTTP {0}
fr Tâches Claude Code : GitHub HTTP {0}
it Compiti di Claude Code: GitHub HTTP {0}
rm Incumbensas da Claude Code: GitHub HTTP {0}
= Claude Code tasks: {0}
de Aufträge von Claude Code: {0}
fr Tâches Claude Code : {0}
it Compiti di Claude Code: {0}
rm Incumbensas da Claude Code: {0}
= Claude Code: accept tasks myself switched on again once with the update 4.44.1
de Claude Code: «Aufträge selbst annehmen» mit dem Update 4.44.1 einmal wieder eingeschaltet
fr Claude Code : «accepter les tâches tout seul» réactivé une fois avec la mise à jour 4.44.1
it Claude Code: «accettare i compiti da solo» riattivato una volta con l'aggiornamento 4.44.1
rm Claude Code: «acceptar sez incumbensas» reactivà ina giada cun l'actualisaziun 4.44.1
= Claude Code: accept tasks myself {a} (by the administrator)
de Claude Code: Aufträge selbst annehmen {a} (vom Administrator)
fr Claude Code : accepter les tâches tout seul {a} (par l'administrateur)
it Claude Code: accettare i compiti da solo {a} (dall'amministratore)
rm Claude Code: acceptar sez incumbensas {a} (da l'administratur)
= Claude Code: allowed senders of tasks changed by the administrator ({0})
de Claude Code: erlaubte Absender von Aufträgen vom Administrator geändert ({0})
fr Claude Code : expéditeurs de tâches autorisés modifiés par l'administrateur ({0})
it Claude Code: mittenti dei compiti permessi cambiati dall'amministratore ({0})
rm Claude Code: speditur lubids d'incumbensas midads da l'administratur ({0})
= Claude Code: allowed senders of tasks derived from the finished tasks ({0})
de Claude Code: erlaubte Absender aus den erledigten Aufträgen abgeleitet ({0})
fr Claude Code : expéditeurs autorisés déduits des tâches terminées ({0})
it Claude Code: mittenti permessi ricavati dai compiti finiti ({0})
rm Claude Code: speditur lubids derivads da las incumbensas terminadas ({0})
= Claude Code: browser tests not set up: {a} ({0} s){b}
de Claude Code: Browser-Tests nicht eingerichtet: {a} ({0} s){b}
fr Claude Code : tests navigateur non installés : {a} ({0} s){b}
it Claude Code: test browser non configurati: {a} ({0} s){b}
rm Claude Code: tests dal navigatur betg endrizzads: {a} ({0} s){b}
= Claude Code: browser tests set up (Playwright, Chromium {0}, {1} s, by the administrator)
de Claude Code: Browser-Tests eingerichtet (Playwright, Chromium {0}, {1} s, vom Administrator)
fr Claude Code : tests navigateur installés (Playwright, Chromium {0}, {1} s, par l'administrateur)
it Claude Code: test browser configurati (Playwright, Chromium {0}, {1} s, dall'amministratore)
rm Claude Code: tests dal navigatur endrizzads (Playwright, Chromium {0}, {1} s, da l'administratur)
= Claude Code: browser tests: {0}
de Claude Code: Browser-Tests: {0}
fr Claude Code : tests navigateur : {0}
it Claude Code: test browser: {0}
rm Claude Code: tests dal navigatur: {0}
= Claude Code: chat line not written ({0})
de Claude Code: Chat-Zeile nicht geschrieben ({0})
fr Claude Code : ligne de chat non écrite ({0})
it Claude Code: riga di chat non scritta ({0})
rm Claude Code: lingia dal chat betg scritta ({0})
= Claude Code: cost not booked ({0})
de Claude Code: Kosten nicht verbucht ({0})
fr Claude Code : coût non comptabilisé ({0})
it Claude Code: costo non registrato ({0})
rm Claude Code: custs betg contabilisads ({0})
= Claude Code: done on GitHub (for «Nach:»): {0}
de Claude Code: auf GitHub erledigt (für «Nach:»): {0}
fr Claude Code : fait sur GitHub (pour «Nach:») : {0}
it Claude Code: fatto su GitHub (per «Nach:»): {0}
rm Claude Code: fatg sin GitHub (per «Nach:»): {0}
= Claude Code: done on GitHub, hidden in the list: {a}
de Claude Code: auf GitHub erledigt, in der Liste ausgeblendet: {a}
fr Claude Code : fait sur GitHub, masqué dans la liste : {a}
it Claude Code: fatto su GitHub, nascosto nella lista: {a}
rm Claude Code: fatg sin GitHub, zuppà en la glista: {a}
= Claude Code: done on GitHub? «{0}»: {1}
de Claude Code: auf GitHub erledigt? «{0}»: {1}
fr Claude Code : fait sur GitHub ? «{0}» : {1}
it Claude Code: fatto su GitHub? «{0}»: {1}
rm Claude Code: fatg sin GitHub? «{0}»: {1}
= Claude Code: git {0} set for the developer copy ({1})
de Claude Code: git {0} für die Entwickler-Kopie gesetzt ({1})
fr Claude Code : git {0} défini pour la copie de développement ({1})
it Claude Code: git {0} impostato per la copia di sviluppo ({1})
rm Claude Code: git {0} mess per la copia da svilup ({1})
= Claude Code: installation failed: {a} (exit {0}, {1} s){b}
de Claude Code: Installation fehlgeschlagen: {a} (Exit {0}, {1} s){b}
fr Claude Code : échec de l'installation : {a} (exit {0}, {1} s){b}
it Claude Code: installazione non riuscita: {a} (exit {0}, {1} s){b}
rm Claude Code: installaziun betg reussida: {a} (exit {0}, {1} s){b}
= Claude Code: installation started (official script {0}, user {1}, by the administrator)
de Claude Code: Installation gestartet (offizielles Skript {0}, Benutzer {1}, vom Administrator)
fr Claude Code : installation lancée (script officiel {0}, utilisateur {1}, par l'administrateur)
it Claude Code: installazione avviata (script ufficiale {0}, utente {1}, dall'amministratore)
rm Claude Code: installaziun partida (script uffizial {0}, utilisader {1}, da l'administratur)
= Claude Code: installed with the official script (version {0}, {1}, {2} s, by the administrator)
de Claude Code: mit dem offiziellen Skript installiert (Version {0}, {1}, {2} s, vom Administrator)
fr Claude Code : installé avec le script officiel (version {0}, {1}, {2} s, par l'administrateur)
it Claude Code: installato con lo script ufficiale (versione {0}, {1}, {2} s, dall'amministratore)
rm Claude Code: installà cun il script uffizial (versiun {0}, {1}, {2} s, da l'administratur)
= Claude Code: new task «{0}» on GitHub ({1})
de Claude Code: neuer Auftrag «{0}» auf GitHub ({1})
fr Claude Code : nouvelle tâche «{0}» sur GitHub ({1})
it Claude Code: nuovo compito «{0}» su GitHub ({1})
rm Claude Code: nova incumbensa «{0}» sin GitHub ({1})
= Claude Code: new task «{0}» on GitHub ({1}) - origin unknown
de Claude Code: neuer Auftrag «{0}» auf GitHub ({1}) – Herkunft unbekannt
fr Claude Code : nouvelle tâche «{0}» sur GitHub ({1}) – origine inconnue
it Claude Code: nuovo compito «{0}» su GitHub ({1}) – origine sconosciuta
rm Claude Code: nova incumbensa «{0}» sin GitHub ({1}) – origin nunenconuschent
= Claude Code: rescue of task «{0}» failed ({1})
de Claude Code: Rettung von Auftrag «{0}» fehlgeschlagen ({1})
fr Claude Code : échec du sauvetage de la tâche «{0}» ({1})
it Claude Code: salvataggio del compito «{0}» non riuscito ({1})
rm Claude Code: salvar l'incumbensa «{0}» betg reussì ({1})
= Claude Code: set up failed ({0})
de Claude Code: Einrichten fehlgeschlagen ({0})
fr Claude Code : échec de la configuration ({0})
it Claude Code: configurazione non riuscita ({0})
rm Claude Code: endrizzar betg reussì ({0})
= Claude Code: setting up browser tests (Playwright + Chromium in {0}, user {1}, by the administrator)
de Claude Code: richtet Browser-Tests ein (Playwright + Chromium in {0}, Benutzer {1}, vom Administrator)
fr Claude Code : installation des tests navigateur (Playwright + Chromium dans {0}, utilisateur {1}, par l'administrateur)
it Claude Code: configurazione dei test browser (Playwright + Chromium in {0}, utente {1}, dall'amministratore)
rm Claude Code: endrizza tests dal navigatur (Playwright + Chromium en {0}, utilisader {1}, da l'administratur)
= Claude Code: submission {0} stopped - {a} holds a key or private topic
de Claude Code: Einsendung {0} gestoppt – {a} enthält einen Schlüssel oder ein privates Thema
fr Claude Code : envoi {0} arrêté – {a} contient une clé ou un sujet privé
it Claude Code: invio {0} fermato – {a} contiene una chiave o un argomento privato
rm Claude Code: tramessa {0} fermada – {a} cuntegna ina clav u in tema privat
= Claude Code: task «{0}» broke off ({1})
de Claude Code: Auftrag «{0}» abgebrochen ({1})
fr Claude Code : la tâche «{0}» s'est interrompue ({1})
it Claude Code: il compito «{0}» si è interrotto ({1})
rm Claude Code: incumbensa «{0}» interrutta ({1})
= Claude Code: task «{0}» cancelled by the administrator
de Claude Code: Auftrag «{0}» vom Administrator abgebrochen
fr Claude Code : tâche «{0}» annulée par l'administrateur
it Claude Code: compito «{0}» annullato dall'amministratore
rm Claude Code: incumbensa «{0}» interrutta da l'administratur
= Claude Code: task «{0}» continues (held {1} s)
de Claude Code: Auftrag «{0}» geht weiter (war {1} s angehalten)
fr Claude Code : la tâche «{0}» continue (suspendue {1} s)
it Claude Code: il compito «{0}» continua (sospeso {1} s)
rm Claude Code: incumbensa «{0}» cuntinuescha (fermada {1} s)
= Claude Code: task «{0}» continues with budget ${1} (by the administrator)
de Claude Code: Auftrag «{0}» geht weiter mit Budget ${1} (vom Administrator)
fr Claude Code : tâche «{0}» continue avec un budget de ${1} (par l'administrateur)
it Claude Code: compito «{0}» continua con budget ${1} (dall'amministratore)
rm Claude Code: incumbensa «{0}» cuntinuescha cun budget ${1} (da l'administratur)
= Claude Code: task «{0}» continues with time limit {1} min (by the administrator)
de Claude Code: Auftrag «{0}» geht weiter mit Zeitlimit {1} Min. (vom Administrator)
fr Claude Code : tâche «{0}» continue avec une limite de {1} min (par l'administrateur)
it Claude Code: compito «{0}» continua con limite di {1} min (dall'amministratore)
rm Claude Code: incumbensa «{0}» cuntinuescha cun limita da {1} min (da l'administratur)
= Claude Code: task «{0}» cost ${1} (estimate of Claude Code)
de Claude Code: Auftrag «{0}» kostete ${1} (Schätzung von Claude Code)
fr Claude Code : la tâche «{0}» a coûté ${1} (estimation de Claude Code)
it Claude Code: il compito «{0}» è costato ${1} (stima di Claude Code)
rm Claude Code: incumbensa «{0}» ha custà ${1} (stimaziun da Claude Code)
= Claude Code: task «{0}» declined by the administrator
de Claude Code: Auftrag «{0}» vom Administrator abgelehnt
fr Claude Code : tâche «{0}» refusée par l'administrateur
it Claude Code: compito «{0}» rifiutato dall'amministratore
rm Claude Code: incumbensa «{0}» refusada da l'administratur
= Claude Code: task «{0}» did not start ({1})
de Claude Code: Auftrag «{0}» ist nicht gestartet ({1})
fr Claude Code : la tâche «{0}» n'a pas démarré ({1})
it Claude Code: il compito «{0}» non è partito ({1})
rm Claude Code: incumbensa «{0}» n'è betg partida ({1})
= Claude Code: task «{0}» ended without being done: {1}
de Claude Code: Auftrag «{0}» endete, ohne fertig zu sein: {1}
fr Claude Code : la tâche «{0}» s'est terminée sans être finie : {1}
it Claude Code: il compito «{0}» è terminato senza essere finito: {1}
rm Claude Code: incumbensa «{0}» è terminada senza esser finida: {1}
= Claude Code: task «{0}» held ({a})
de Claude Code: Auftrag «{0}» angehalten ({a})
fr Claude Code : tâche «{0}» suspendue ({a})
it Claude Code: compito «{0}» sospeso ({a})
rm Claude Code: incumbensa «{0}» fermada ({a})
= Claude Code: task «{0}» left a merge unfinished - stopped (git merge --abort)
de Claude Code: Auftrag «{0}» hinterliess einen unfertigen Merge – gestoppt (git merge --abort)
fr Claude Code : la tâche «{0}» a laissé une fusion inachevée – arrêtée (git merge --abort)
it Claude Code: il compito «{0}» ha lasciato un merge incompleto – fermato (git merge --abort)
rm Claude Code: incumbensa «{0}» ha laschà in merge betg finì – fermada (git merge --abort)
= Claude Code: task «{0}» no longer throttled (protection off)
de Claude Code: Auftrag «{0}» nicht mehr gebremst (Schutz aus)
fr Claude Code : tâche «{0}» plus freinée (protection désactivée)
it Claude Code: compito «{0}» non più rallentato (protezione disattivata)
rm Claude Code: incumbensa «{0}» betg pli franada (protecziun deactivada)
= Claude Code: task «{0}» not started - waits for {1} («Nach:»)
de Claude Code: Auftrag «{0}» nicht gestartet – wartet auf {1} («Nach:»)
fr Claude Code : tâche «{0}» non lancée – attend {1} («Nach:»)
it Claude Code: compito «{0}» non avviato – aspetta {1} («Nach:»)
rm Claude Code: incumbensa «{0}» betg partida – spetga {1} («Nach:»)
= Claude Code: task «{0}» not started automatically: {a}
de Claude Code: Auftrag «{0}» nicht automatisch gestartet: {a}
fr Claude Code : tâche «{0}» pas lancée automatiquement : {a}
it Claude Code: compito «{0}» non avviato automaticamente: {a}
rm Claude Code: incumbensa «{0}» betg partida automaticamain: {a}
= Claude Code: task «{0}» reached its budget ${1} - waits for more budget (branch {a}, session {b})
de Claude Code: Auftrag «{0}» hat sein Budget ${1} erreicht – wartet auf mehr Budget (Zweig {a}, Sitzung {b})
fr Claude Code : la tâche «{0}» a atteint son budget ${1} – attend plus de budget (branche {a}, session {b})
it Claude Code: il compito «{0}» ha raggiunto il budget ${1} – aspetta più budget (ramo {a}, sessione {b})
rm Claude Code: incumbensa «{0}» ha cuntanschì ses budget ${1} – spetga dapli budget (branch {a}, sesida {b})
= Claude Code: task «{0}» reached its time limit of {1} min - waits for more time (branch {a}, session {b})
de Claude Code: Auftrag «{0}» hat sein Zeitlimit von {1} Min. erreicht – wartet auf mehr Zeit (Zweig {a}, Sitzung {b})
fr Claude Code : la tâche «{0}» a atteint sa limite de {1} min – attend plus de temps (branche {a}, session {b})
it Claude Code: il compito «{0}» ha raggiunto il limite di {1} min – aspetta più tempo (ramo {a}, sessione {b})
rm Claude Code: incumbensa «{0}» ha cuntanschì sia limita da {1} min – spetga dapli temp (branch {a}, sesida {b})
= Claude Code: task «{0}» runs in {1} (budget ${2}, Claude Code {a}, {3} task(s) at the same time)
de Claude Code: Auftrag «{0}» läuft in {1} (Budget ${2}, Claude Code {a}, {3} Auftrag/Aufträge gleichzeitig)
fr Claude Code : tâche «{0}» en cours dans {1} (budget ${2}, Claude Code {a}, {3} tâche(s) en parallèle)
it Claude Code: compito «{0}» in corso in {1} (budget ${2}, Claude Code {a}, {3} compito/i contemporanei)
rm Claude Code: incumbensa «{0}» curra en {1} (budget ${2}, Claude Code {a}, {3} incumbensa(s) a medem temp)
= Claude Code: task «{0}» runs throttled (protection on: nice 19, ionice idle, one core)
de Claude Code: Auftrag «{0}» läuft gebremst (Schutz an: nice 19, ionice idle, ein Kern)
fr Claude Code : tâche «{0}» freinée (protection active : nice 19, ionice idle, un cœur)
it Claude Code: compito «{0}» rallentato (protezione attiva: nice 19, ionice idle, un core)
rm Claude Code: incumbensa «{0}» curra franada (protecziun activa: nice 19, ionice idle, in core)
= Claude Code: task «{0}» started again by the administrator
de Claude Code: Auftrag «{0}» vom Administrator nochmals gestartet
fr Claude Code : tâche «{0}» relancée par l'administrateur
it Claude Code: compito «{0}» riavviato dall'amministratore
rm Claude Code: incumbensa «{0}» reaviada da l'administratur
= Claude Code: task «{0}» started {a} (budget ${1}){b}
de Claude Code: Auftrag «{0}» gestartet {a} (Budget ${1}){b}
fr Claude Code : tâche «{0}» lancée {a} (budget ${1}){b}
it Claude Code: compito «{0}» avviato {a} (budget ${1}){b}
rm Claude Code: incumbensa «{0}» partida {a} (budget ${1}){b}
= Claude Code: task «{0}» waits for API credit (Anthropic: credit balance too low)
de Claude Code: Auftrag «{0}» wartet auf API-Guthaben (Anthropic: Guthaben zu klein)
fr Claude Code : la tâche «{0}» attend du crédit API (Anthropic : solde trop bas)
it Claude Code: il compito «{0}» aspetta credito API (Anthropic: saldo troppo basso)
rm Claude Code: incumbensa «{0}» spetga credit API (Anthropic: credit memia bass)
= Claude Code: task «{0}» was done before ({a}) - not new again («↻ Start again» only by hand)
de Claude Code: Auftrag «{0}» war schon erledigt ({a}) – nicht nochmals neu («↻ Nochmals starten» nur von Hand)
fr Claude Code : la tâche «{0}» était déjà faite ({a}) – pas à nouveau («↻ Relancer» seulement à la main)
it Claude Code: il compito «{0}» era già fatto ({a}) – non di nuovo («↻ Riavvia» solo a mano)
rm Claude Code: incumbensa «{0}» era gia fatga ({a}) – betg danovamain («↻ Reaviar» mo a maun)
= Claude Code: task «{0}» was interrupted - half changes saved in the branch {a}, {b} {c}
de Claude Code: Auftrag «{0}» wurde unterbrochen – halbe Änderungen im Zweig {a} gespeichert, {b} {c}
fr Claude Code : tâche «{0}» interrompue – modifications partielles enregistrées dans la branche {a}, {b} {c}
it Claude Code: compito «{0}» interrotto – modifiche parziali salvate nel ramo {a}, {b} {c}
rm Claude Code: incumbensa «{0}» interrutta – midadas parzialas memorisadas en il branch {a}, {b} {c}
= Claude Code: task «{0}» {a} (cost {b}, {1} s, branch {c}{d})
de Claude Code: Auftrag «{0}» {a} (Kosten {b}, {1} s, Zweig {c}{d})
fr Claude Code : tâche «{0}» {a} (coût {b}, {1} s, branche {c}{d})
it Claude Code: compito «{0}» {a} (costo {b}, {1} s, ramo {c}{d})
rm Claude Code: incumbensa «{0}» {a} (custs {b}, {1} s, branch {c}{d})
= Claude Code: task «{0}»: fetch failed: {a} ({b})
de Claude Code: Auftrag «{0}»: Holen fehlgeschlagen: {a} ({b})
fr Claude Code : tâche «{0}» : échec du fetch : {a} ({b})
it Claude Code: compito «{0}»: fetch non riuscito: {a} ({b})
rm Claude Code: incumbensa «{0}»: chargiar betg reussì: {a} ({b})
= Claude Code: task «{0}»: git worktree add failed ({1})
de Claude Code: Auftrag «{0}»: git worktree add fehlgeschlagen ({1})
fr Claude Code : tâche «{0}» : échec de git worktree add ({1})
it Claude Code: compito «{0}»: git worktree add non riuscito ({1})
rm Claude Code: incumbensa «{0}»: git worktree add betg reussì ({1})
= Claude Code: task «{0}»: not everything saved - the work folder stays ({1})
de Claude Code: Auftrag «{0}»: nicht alles gespeichert – der Arbeitsordner bleibt ({1})
fr Claude Code : tâche «{0}» : tout n'est pas enregistré – le dossier de travail reste ({1})
it Claude Code: compito «{0}»: non tutto salvato – la cartella di lavoro resta ({1})
rm Claude Code: incumbensa «{0}»: betg tut memorisà – l'ordinatur da lavur resta ({1})
= Claude Code: task «{0}»: origin {a} ({1}) - waits for «Start anyway»
de Claude Code: Auftrag «{0}»: Herkunft {a} ({1}) – wartet auf «Trotzdem starten»
fr Claude Code : tâche «{0}» : origine {a} ({1}) – attend «Lancer quand même»
it Claude Code: compito «{0}»: origine {a} ({1}) – aspetta «Avvia comunque»
rm Claude Code: incumbensa «{0}»: origin {a} ({1}) – spetga «Tuttina partir»
= Claude Code: task «{0}»: work folder not removed ({1})
de Claude Code: Auftrag «{0}»: Arbeitsordner nicht entfernt ({1})
fr Claude Code : tâche «{0}» : dossier de travail non supprimé ({1})
it Claude Code: compito «{0}»: cartella di lavoro non rimossa ({1})
rm Claude Code: incumbensa «{0}»: ordinatur da lavur betg allontanà ({1})
= Claude Code: task «{0}»: {1} is not a work folder of the copy - not removed
de Claude Code: Auftrag «{0}»: {1} ist kein Arbeitsordner der Kopie – nicht entfernt
fr Claude Code : tâche «{0}» : {1} n'est pas un dossier de travail de la copie – non supprimé
it Claude Code: compito «{0}»: {1} non è una cartella di lavoro della copia – non rimossa
rm Claude Code: incumbensa «{0}»: {1} n'è betg in ordinatur da lavur da la copia – betg allontanà
= Claude Code: tasks at the same time {0} (by the administrator)
de Claude Code: Aufträge gleichzeitig {0} (vom Administrator)
fr Claude Code : tâches en parallèle {0} (par l'administrateur)
it Claude Code: compiti contemporanei {0} (dall'amministratore)
rm Claude Code: incumbensas a medem temp {0} (da l'administratur)
= Claude Code: the Anthropic key of MoveEye taken over into ~/.config/claude-api/key (0600), shortcut claude-api ready{a} (by the administrator)
de Claude Code: Anthropic-Schlüssel von MoveEye nach ~/.config/claude-api/key übernommen (0600), Kurzbefehl claude-api bereit{a} (vom Administrator)
fr Claude Code : clé Anthropic de MoveEye reprise dans ~/.config/claude-api/key (0600), raccourci claude-api prêt{a} (par l'administrateur)
it Claude Code: chiave Anthropic di MoveEye ripresa in ~/.config/claude-api/key (0600), comando claude-api pronto{a} (dall'amministratore)
rm Claude Code: clav Anthropic da MoveEye surpigliada en ~/.config/claude-api/key (0600), cumond curt claude-api pront{a} (da l'administratur)
= Claude Code: {0} finished task(s) hidden in the list ({1})
de Claude Code: {0} erledigte(r) Auftrag/Aufträge in der Liste ausgeblendet ({1})
fr Claude Code : {0} tâche(s) terminée(s) masquée(s) dans la liste ({1})
it Claude Code: {0} compito/i finito/i nascosto/i nella lista ({1})
rm Claude Code: {0} incumbensa(s) terminada(s) zuppada(s) en la glista ({1})
= Claude guide: no answer ({a})
de Claude-Führer: keine Antwort ({a})
fr Guide Claude : pas de réponse ({a})
it Guida Claude: nessuna risposta ({a})
rm Guid da Claude: nagina resposta ({a})
= Claude voice: {0}
de Claude-Stimme: {0}
fr Voix de Claude : {0}
it Voce di Claude: {0}
rm Vusch da Claude: {0}
= Claude: Bluetooth box back to {0}{a}
de Claude: Bluetooth-Box wieder auf {0}{a}
fr Claude : enceinte Bluetooth de nouveau sur {0}{a}
it Claude: cassa Bluetooth di nuovo su {0}{a}
rm Claude: box Bluetooth puspè sin {0}{a}
= Claude: box to hands-free failed: {a}
de Claude: Box auf Freisprechen umstellen fehlgeschlagen: {a}
fr Claude : échec du passage de l'enceinte en mains libres : {a}
it Claude: passaggio della cassa al vivavoce non riuscito: {a}
rm Claude: metter la box sin mauns libers betg reussì: {a}
= Claude: microphone at the device on ({a}{b})
de Claude: Mikrofon am Gerät an ({a}{b})
fr Claude : micro de l'appareil activé ({a}{b})
it Claude: microfono del dispositivo attivo ({a}{b})
rm Claude: microfon vi da l'apparat activà ({a}{b})
= Claude: microphone at the device stopped by itself (no stop from the page)
de Claude: Mikrofon am Gerät von selbst gestoppt (kein Stopp von der Seite)
fr Claude : micro de l'appareil arrêté tout seul (pas d'arrêt depuis la page)
it Claude: microfono del dispositivo fermato da solo (nessuno stop dalla pagina)
rm Claude: microfon vi da l'apparat fermà da sasez (nagin stop da la pagina)
= Claude: reading aloud on the loudspeaker failed: {a}
de Claude: Vorlesen über den Lautsprecher fehlgeschlagen: {a}
fr Claude : échec de la lecture sur le haut-parleur : {a}
it Claude: lettura sull'altoparlante non riuscita: {a}
rm Claude: preleger sin l'autpledader betg reussì: {a}
= Claude: stopped speaking ({a})
de Claude: Sprechen gestoppt ({a})
fr Claude : parole arrêtée ({a})
it Claude: ha smesso di parlare ({a})
rm Claude: discurrer fermà ({a})
= Claude: voice conversation ended ({a}, bye)
de Claude: Sprach-Gespräch beendet ({a}, verabschiedet)
fr Claude : conversation vocale terminée ({a}, au revoir)
it Claude: conversazione vocale finita ({a}, saluto)
rm Claude: discurs cun la vusch terminà ({a}, adia)
= Claude: voice conversation ended ({a}, {b})
de Claude: Sprach-Gespräch beendet ({a}, {b})
fr Claude : conversation vocale terminée ({a}, {b})
it Claude: conversazione vocale finita ({a}, {b})
rm Claude: discurs cun la vusch terminà ({a}, {b})
= Claude: voice conversation started ({a})
de Claude: Sprach-Gespräch begonnen ({a})
fr Claude : conversation vocale commencée ({a})
it Claude: conversazione vocale iniziata ({a})
rm Claude: discurs cun la vusch cumenzà ({a})
= Claude: {0}
de Claude: {0}
fr Claude: {0}
it Claude: {0}
rm Claude: {0}
= Cleanup ({a}): {0} old file(s) could NOT be deleted - skipped, the others are deleted
de Aufräumen ({a}): {0} alte Datei(en) liessen sich NICHT löschen – übersprungen, die anderen werden gelöscht
fr Nettoyage ({a}) : {0} ancien(s) fichier(s) n’ont PAS pu être supprimés – ignorés, les autres sont supprimés
it Pulizia ({a}): {0} vecchio/i file NON eliminabile/i – saltato/i, gli altri vengono eliminati
rm Rumir si ({a}): {0} datoteca(s) veglia(s) n’han BETG pudì vegnir stizzadas – sursiglidas, las autras vegnan stizzadas
= Cleanup by age failed: {0}
de Aufräumen nach Alter fehlgeschlagen: {0}
fr Échec du nettoyage par âge : {0}
it Pulizia per età non riuscita: {0}
rm Rumir si tenor vegliadetgna betg reussì: {0}
= Cleanup: {0} old photo(s) deleted
de Aufräumen: {0} alte Foto(s) gelöscht
fr Nettoyage : {0} ancienne(s) photo(s) supprimée(s)
it Pulizia: {0} foto vecchia/e eliminata/e
rm Rumir si: {0} foto(s) veglia(s) stizzada(s)
= Cleanup: {0} old recording(s) deleted, folder now {1} MB
de Aufräumen: {0} alte Aufnahme(n) gelöscht, Ordner jetzt {1} MB
fr Nettoyage : {0} ancien(s) enregistrement(s) supprimé(s), dossier maintenant {1} Mo
it Pulizia: {0} registrazione/i vecchia/e eliminata/e, cartella ora {1} MB
rm Rumir si: {0} registraziun(s) veglia(s) stizzada(s), ordinatur ussa {1} MB
= Cleanup: {0} recording(s) older than {a} days could NOT be deleted
de Aufräumen: {0} Aufnahme(n) älter als {a} Tage liessen sich NICHT löschen
fr Nettoyage : {0} enregistrement(s) de plus de {a} jours n’ont PAS pu être supprimés
it Pulizia: {0} registrazione/i più vecchia/e di {a} giorni NON eliminabile/i
rm Rumir si: {0} registraziun(s) pli veglia(s) che {a} dis n’han BETG pudì vegnir stizzadas
= Cleanup: {0} recording(s) older than {a} days deleted
de Aufräumen: {0} Aufnahme(n) älter als {a} Tage gelöscht
fr Nettoyage : {0} enregistrement(s) de plus de {a} jours supprimé(s)
it Pulizia: {0} registrazione/i più vecchia/e di {a} giorni eliminata/e
rm Rumir si: {0} registraziun(s) pli veglia(s) che {a} dis stizzada(s)
= Climate sensor {a} found (I2C 0x{0})
de Klimasensor {a} gefunden (I2C 0x{0})
fr Capteur climatique {a} trouvé (I2C 0x{0})
it Sensore climatico {a} trovato (I2C 0x{0})
rm Sensur dal clima {a} chattà (I2C 0x{0})
= Climate sensor: {0}
de Klimasensor: {0}
fr Capteur climatique : {0}
it Sensore climatico: {0}
rm Sensur dal clima: {0}
= Clip failed: {a}
de Clip fehlgeschlagen: {a}
fr Échec du clip : {a}
it Clip non riuscito: {a}
rm Clip betg reussì: {a}
= Clip not sent: bigger than {0} KB also when small
de Clip nicht gesendet: auch klein noch grösser als {0} KB
fr Clip non envoyé : plus de {0} Ko même en petit
it Clip non inviato: più di {0} KB anche ridotto
rm Clip betg tramess: era pitschen anc pli grond che {0} KB
= Clip sent ({a}, {0} KB, {1})
de Clip gesendet ({a}, {0} KB, {1})
fr Clip envoyé ({a}, {0} Ko, {1})
it Clip inviato ({a}, {0} KB, {1})
rm Clip tramess ({a}, {0} KB, {1})
= Clock set from the phone ({a}{0} min): now {1}
de Uhr vom Handy gestellt ({a}{0} Min.): jetzt {1}
fr Horloge réglée par le téléphone ({a}{0} min) : maintenant {1}
it Orologio regolato dal telefono ({a}{0} min): ora {1}
rm Ura reglada dal telefonin ({a}{0} min): ussa {1}
= Cloud costs: budget used up - one request allowed by {0} ({a})
de Cloud-Kosten: Budget aufgebraucht – eine Anfrage erlaubt von {0} ({a})
fr Coûts cloud : budget épuisé – une requête autorisée par {0} ({a})
it Costi cloud: budget esaurito – una richiesta permessa da {0} ({a})
rm Custs da la cloud: budget duvrà si – ina dumonda lubida da {0} ({a})
= Cloud costs: cost unknown for «{0}» ({a}) - enter its price under 💰 Cloud costs
de Cloud-Kosten: Kosten für «{0}» unbekannt ({a}) – Preis unter 💰 Cloud-Kosten eintragen
fr Coûts cloud : coût inconnu pour «{0}» ({a}) – saisir son prix sous 💰 Coûts cloud
it Costi cloud: costo sconosciuto per «{0}» ({a}) – inserire il prezzo in 💰 Costi cloud
rm Custs da la cloud: custs nunenconuschents per «{0}» ({a}) – endatar il pretsch sut 💰 Custs da la cloud
= Cloud costs: could not be saved ({0})
de Cloud-Kosten: konnten nicht gespeichert werden ({0})
fr Coûts cloud : impossible d'enregistrer ({0})
it Costi cloud: non salvati ({0})
rm Custs da la cloud: betg memorisads ({0})
= Cloud costs: not counted ({0})
de Cloud-Kosten: nicht gezählt ({0})
fr Coûts cloud : non compté ({0})
it Costi cloud: non contato ({0})
rm Custs da la cloud: betg dumbrà ({0})
= Cloud costs: push failed ({0})
de Cloud-Kosten: Push fehlgeschlagen ({0})
fr Coûts cloud : échec du push ({0})
it Costi cloud: push non riuscito ({0})
rm Custs da la cloud: push betg reussì ({0})
= Cloud costs: settings changed by {a} ({b})
de Cloud-Kosten: Einstellungen geändert von {a} ({b})
fr Coûts cloud : réglages modifiés par {a} ({b})
it Costi cloud: impostazioni cambiate da {a} ({b})
rm Custs da la cloud: parameters midads da {a} ({b})
= Cloud costs: the service refuses «stream_options» - costs of this service unknown
de Cloud-Kosten: der Dienst lehnt «stream_options» ab – Kosten dieses Dienstes unbekannt
fr Coûts cloud : le service refuse «stream_options» – coûts de ce service inconnus
it Costi cloud: il servizio rifiuta «stream_options» – costi di questo servizio sconosciuti
rm Custs da la cloud: il servetsch refusa «stream_options» – custs da quest servetsch nunenconuschents
= Cloud costs: {0} allows one more cloud request
de Cloud-Kosten: {0} erlaubt eine weitere Cloud-Anfrage
fr Coûts cloud : {0} autorise une requête cloud de plus
it Costi cloud: {0} permette un'altra richiesta cloud
rm Custs da la cloud: {0} lubescha anc ina dumonda
= Cloud costs: {a}
de Cloud-Kosten: {a}
fr Coûts cloud : {a}
it Costi cloud: {a}
rm Custs da la cloud: {a}
= connected to {0} · {1}
de verbunden mit {0} · {1}
fr connecté à {0} · {1}
it collegato a {0} · {1}
rm collià cun {0} · {1}
= connected to {0}{a}
de verbunden mit {0}{a}
fr connecté à {0}{a}
it collegato a {0}{a}
rm collià cun {0}{a}
= connecting to {0}…
de verbindet mit {0} …
fr connexion à {0} …
it connessione a {0} …
rm collia cun {0} …
= Continuous recording: {0}: {1}
de Daueraufnahme: {0}: {1}
fr Enregistrement continu : {0} : {1}
it Registrazione continua: {0}: {1}
rm Registraziun cuntinuada: {0}: {1}
= Continuous servo: the middle is set here (the head looks straight ahead)
de Endlos-Servo: die Mitte ist jetzt hier (der Kopf schaut geradeaus)
fr Servo continu : le milieu est fixé ici (la tête regarde tout droit)
it Servo continuo: il centro è fissato qui (la testa guarda dritto)
rm Servo cuntinuà: il center è ussa qua (il chau guarda dretg ora)
= CPU hot: {0} °C (limit {1} °C) - check the cooling / ventilation{a}
de Prozessor heiss: {0} °C (Grenze {1} °C) – Kühlung / Lüftung prüfen{a}
fr Processeur chaud : {0} °C (limite {1} °C) – vérifier le refroidissement / la ventilation{a}
it Processore caldo: {0} °C (limite {1} °C) – controllare raffreddamento / ventilazione{a}
rm Processur chaud: {0} °C (limita {1} °C) – controllar il sfradentar / la ventilaziun{a}
= Crawling at night: {0}
de Kriechen in der Nacht: {0}
fr Reptation la nuit : {0}
it Strisciare di notte: {0}
rm Rampignar la notg: {0}
= Daily timelapse video made: {a} ({0} photos, {1} fps)
de Tages-Zeitraffer erstellt: {a} ({0} Fotos, {1} Bilder/s)
fr Timelapse du jour créé : {a} ({0} photos, {1} images/s)
it Timelapse giornaliero creato: {a} ({0} foto, {1} fps)
rm Timelapse dal di fatg: {a} ({0} fotos, {1} maletgs/s)
= Daily timelapse video waits: alarm has priority
de Tages-Zeitraffer wartet: der Alarm geht vor
fr Le timelapse du jour attend : l'alarme est prioritaire
it Il timelapse giornaliero aspetta: l'allarme ha la precedenza
rm Il timelapse dal di spetga: l'alarm ha prioritad
= Daily timelapse video {0} failed: first photo unreadable
de Tages-Zeitraffer {0} fehlgeschlagen: erstes Foto nicht lesbar
fr Échec du timelapse du jour {0} : première photo illisible
it Timelapse giornaliero {0} non riuscito: prima foto illeggibile
rm Timelapse dal di {0} betg reussì: emprima foto betg legibla
= Daily timelapse video {0} failed: {a}
de Tages-Zeitraffer {0} fehlgeschlagen: {a}
fr Échec du timelapse du jour {0} : {a}
it Timelapse giornaliero {0} non riuscito: {a}
rm Timelapse dal di {0} betg reussì: {a}
= Daily timelapse video {0} skipped: it would exceed the max. timelapse folder ({1} GB)
de Tages-Zeitraffer {0} ausgelassen: er würde den Zeitraffer-Ordner überfüllen (max. {1} GB)
fr Timelapse du jour {0} sauté : il dépasserait la taille max. du dossier timelapse ({1} Go)
it Timelapse giornaliero {0} saltato: supererebbe il massimo della cartella timelapse ({1} GB)
rm Timelapse dal di {0} sursiglì: el surpassass il maximum da l'ordinatur da timelapse ({1} GB)
= Daily timelapse video {0} skipped: the timelapse folder is full (max. {1} GB)
de Tages-Zeitraffer {0} ausgelassen: der Zeitraffer-Ordner ist voll (max. {1} GB)
fr Timelapse du jour {0} sauté : le dossier timelapse est plein (max. {1} Go)
it Timelapse giornaliero {0} saltato: la cartella timelapse è piena (max. {1} GB)
rm Timelapse dal di {0} sursiglì: l'ordinatur da timelapse è plain (max. {1} GB)
= Daily timelapse video: battery low - next night ({0} day(s) waiting)
de Tages-Zeitraffer: Akku schwach – nächste Nacht ({0} Tag(e) warten)
fr Timelapse du jour : batterie faible – la nuit prochaine ({0} jour(s) en attente)
it Timelapse giornaliero: batteria scarica – la prossima notte ({0} giorno/i in attesa)
rm Timelapse dal di: accu flaivel – la proxima notg ({0} di(s) spetgan)
= Daily timelapse video: ffmpeg missing (sudo apt install ffmpeg) - next night again
de Tages-Zeitraffer: ffmpeg fehlt (sudo apt install ffmpeg) – nächste Nacht nochmals
fr Timelapse du jour : ffmpeg manque (sudo apt install ffmpeg) – nouvel essai la nuit prochaine
it Timelapse giornaliero: manca ffmpeg (sudo apt install ffmpeg) – riprovo la prossima notte
rm Timelapse dal di: ffmpeg manca (sudo apt install ffmpeg) – la proxima notg danovamain
= Daily timelapse video: {0}
de Tages-Zeitraffer: {0}
fr Timelapse du jour : {0}
it Timelapse giornaliero: {0}
rm Timelapse dal di: {0}
= Data file is there - restarting once to load web pages, pictures and translations
de Zusatzdatei ist da – startet einmal neu, um Webseiten, Bilder und Übersetzungen zu laden
fr Le fichier de données est là – un redémarrage pour charger pages web, images et traductions
it Il file dati c'è – un riavvio per caricare pagine web, immagini e traduzioni
rm La datoteca da datas è qua – reavia ina giada per chargiar paginas web, maletgs e translaziuns
= Data file not fetched: {a}
de Zusatzdatei nicht geholt: {a}
fr Fichier de données non récupéré : {a}
it File dati non scaricato: {a}
rm Datoteca da datas betg chargiada giu: {a}
= Data file {0} fetched and checked
de Zusatzdatei {0} geholt und geprüft
fr Fichier de données {0} récupéré et vérifié
it File dati {0} scaricato e controllato
rm Datoteca da datas {0} chargiada giu e controllada
= Demo finished
de Demo beendet
fr Démo terminée
it Demo finita
rm Demo terminada
= Demo start: armed
de Demo-Start: Schutz an
fr Démarrage démo : protection active
it Avvio demo: protezione attiva
rm Start da demo: protecziun activa
= Demo start: protection left as switched
de Demo-Start: Schutz bleibt, wie er geschaltet ist
fr Démarrage démo : protection laissée telle quelle
it Avvio demo: protezione lasciata com'è
rm Start da demo: protecziun resta sco quai ch'ella è
= Desktop message shown: {a}
de Meldung am Bildschirm gezeigt: {a}
fr Message affiché à l'écran : {a}
it Messaggio mostrato sullo schermo: {a}
rm Messadi mussà sin il visur: {a}
= Detection profile chosen ({a}): {0}
de Erkennungs-Profil gewählt ({a}): {0}
fr Profil de détection choisi ({a}) : {0}
it Profilo di rilevamento scelto ({a}): {0}
rm Profil da renconuschientscha tschernì ({a}): {0}
= Detection profile: {0}
de Erkennungs-Profil: {0}
fr Profil de détection : {0}
it Profilo di rilevamento: {0}
rm Profil da renconuschientscha: {0}
= Detection profile: {0} {1} ({2})
de Erkennungs-Profil: {0} {1} ({2})
fr Profil de détection : {0} {1} ({2})
it Profilo di rilevamento: {0} {1} ({2})
rm Profil da renconuschientscha: {0} {1} ({2})
= Deterrence aim: {0}
de Ziel der Abschreckung: {0}
fr Cible de la dissuasion : {0}
it Mira della dissuasione: {0}
rm Mira da la dissuasiun: {0}
= Deterrence: {0} -> {a}
de Abschreckung: {0} → {a}
fr Dissuasion : {0} → {a}
it Dissuasione: {0} → {a}
rm Dissuasiun: {0} → {a}
= Developer area opened ({a})
de Entwickler-Bereich geöffnet ({a})
fr Espace développeur ouvert ({a})
it Area sviluppatore aperta ({a})
rm Secziun dal sviluppader averta ({a})
= Developer area: wrong PIN ({a})
de Entwickler-Bereich: falsche PIN ({a})
fr Espace développeur : mauvais PIN ({a})
it Area sviluppatore: PIN errato ({a})
rm Secziun dal sviluppader: fauss PIN ({a})
= Developer copy created: {0} ({1}) in {2}
de Entwickler-Kopie erstellt: {0} ({1}) in {2}
fr Copie de développement créée : {0} ({1}) dans {2}
it Copia per sviluppo creata: {0} ({1}) in {2}
rm Copia da svilup creada: {0} ({1}) en {2}
= Developer copy {a}: {0} ({1}){b}{c}
de Entwickler-Kopie {a}: {0} ({1}){b}{c}
fr Copie de développement {a} : {0} ({1}){b}{c}
it Copia per sviluppo {a}: {0} ({1}){b}{c}
rm Copia da svilup {a}: {0} ({1}){b}{c}
= Developer copy: automatic refresh: {0}
de Entwickler-Kopie: automatisches Auffrischen: {0}
fr Copie de développement : actualisation automatique : {0}
it Copia per sviluppo: aggiornamento automatico: {0}
rm Copia da svilup: actualisar automatic: {0}
= Developer copy: back to main failed: {0}
de Entwickler-Kopie: zurück zu main fehlgeschlagen: {0}
fr Copie de développement : échec du retour à main : {0}
it Copia per sviluppo: ritorno a main non riuscito: {0}
rm Copia da svilup: enavos a main betg reussì: {0}
= Developer copy: backup branch failed: {0}
de Entwickler-Kopie: Sicherungs-Zweig fehlgeschlagen: {0}
fr Copie de développement : échec de la branche de sauvegarde : {0}
it Copia per sviluppo: ramo di backup non riuscito: {0}
rm Copia da svilup: branch da segirezza betg reussì: {0}
= Developer copy: backup commit failed: {0}
de Entwickler-Kopie: Sicherungs-Commit fehlgeschlagen: {0}
fr Copie de développement : échec du commit de sauvegarde : {0}
it Copia per sviluppo: commit di backup non riuscito: {0}
rm Copia da svilup: commit da segirezza betg reussì: {0}
= Developer copy: folder set to {0}
de Entwickler-Kopie: Ordner auf {0} gesetzt
fr Copie de développement : dossier réglé sur {0}
it Copia per sviluppo: cartella impostata su {0}
rm Copia da svilup: ordinatur mess sin {0}
= Developer copy: GitHub key test ok
de Entwickler-Kopie: Test des GitHub-Schlüssels in Ordnung
fr Copie de développement : test de la clé GitHub ok
it Copia per sviluppo: test della chiave GitHub ok
rm Copia da svilup: test da la clav GitHub en urden
= Developer copy: GitHub key test: HTTP {0}
de Entwickler-Kopie: Test des GitHub-Schlüssels: HTTP {0}
fr Copie de développement : test de la clé GitHub : HTTP {0}
it Copia per sviluppo: test della chiave GitHub: HTTP {0}
rm Copia da svilup: test da la clav GitHub: HTTP {0}
= Developer copy: GitHub key test: write HTTP {0}
de Entwickler-Kopie: Test des GitHub-Schlüssels: Schreiben HTTP {0}
fr Copie de développement : test de la clé GitHub : écriture HTTP {0}
it Copia per sviluppo: test della chiave GitHub: scrittura HTTP {0}
rm Copia da svilup: test da la clav GitHub: scriver HTTP {0}
= Developer copy: GitHub key {a}
de Entwickler-Kopie: GitHub-Schlüssel {a}
fr Copie de développement : clé GitHub {a}
it Copia per sviluppo: chiave GitHub {a}
rm Copia da svilup: clav GitHub {a}
= Developer copy: not created: {a}{b}
de Entwickler-Kopie: nicht erstellt: {a}{b}
fr Copie de développement : non créée : {a}{b}
it Copia per sviluppo: non creata: {a}{b}
rm Copia da svilup: betg creada: {a}{b}
= Developer copy: own changes ({0} files) - not overwritten{a}
de Entwickler-Kopie: eigene Änderungen ({0} Dateien) – nicht überschrieben{a}
fr Copie de développement : modifications propres ({0} fichiers) – non écrasées{a}
it Copia per sviluppo: modifiche proprie ({0} file) – non sovrascritte{a}
rm Copia da svilup: atgnas midadas ({0} datotecas) – betg surscrittas{a}
= Developer copy: own changes kept, not refreshed
de Entwickler-Kopie: eigene Änderungen behalten, nicht aufgefrischt
fr Copie de développement : modifications propres gardées, pas actualisée
it Copia per sviluppo: modifiche proprie tenute, non aggiornata
rm Copia da svilup: atgnas midadas tegnidas, betg actualisada
= Developer copy: own commits - not overwritten
de Entwickler-Kopie: eigene Commits – nicht überschrieben
fr Copie de développement : commits propres – non écrasés
it Copia per sviluppo: commit propri – non sovrascritti
rm Copia da svilup: agens commits – betg surscrits
= Developer copy: refresh failed: {a}{b}
de Entwickler-Kopie: Auffrischen fehlgeschlagen: {a}{b}
fr Copie de développement : échec de l'actualisation : {a}{b}
it Copia per sviluppo: aggiornamento non riuscito: {a}{b}
rm Copia da svilup: actualisar betg reussì: {a}{b}
= Developer copy: submission sent: branch {a}, {0} files
de Entwickler-Kopie: Einsendung gesendet: Zweig {a}, {0} Dateien
fr Copie de développement : envoi transmis : branche {a}, {0} fichiers
it Copia per sviluppo: invio trasmesso: ramo {a}, {0} file
rm Copia da svilup: tramessa fatga: branch {a}, {0} datotecas
= Developer copy: submission {0} not sent: {a}
de Entwickler-Kopie: Einsendung {0} nicht gesendet: {a}
fr Copie de développement : envoi {0} non transmis : {a}
it Copia per sviluppo: invio {0} non trasmesso: {a}
rm Copia da svilup: tramessa {0} betg fatga: {a}
= Developer copy: submission {0} stopped - {1} holds a key or private topic
de Entwickler-Kopie: Einsendung {0} gestoppt – {1} enthält einen Schlüssel oder ein privates Thema
fr Copie de développement : envoi {0} arrêté – {1} contient une clé ou un sujet privé
it Copia per sviluppo: invio {0} fermato – {1} contiene una chiave o un argomento privato
rm Copia da svilup: tramessa {0} fermada – {1} cuntegna ina clav u in tema privat
= Developer copy: the GitHub key of the updates is used for submitting (chosen by the administrator)
de Entwickler-Kopie: der GitHub-Schlüssel der Updates wird fürs Einsenden benutzt (vom Administrator gewählt)
fr Copie de développement : la clé GitHub des mises à jour sert à l'envoi (choix de l'administrateur)
it Copia per sviluppo: la chiave GitHub degli aggiornamenti è usata per l'invio (scelta dell'amministratore)
rm Copia da svilup: la clav GitHub da las actualisaziuns vegn duvrada per trametter (tschernì da l'administratur)
= Developer copy: {0}
de Entwickler-Kopie: {0}
fr Copie de développement : {0}
it Copia per sviluppo: {0}
rm Copia da svilup: {0}
= Developer copy: {0} started by the administrator
de Entwickler-Kopie: {0} vom Administrator gestartet
fr Copie de développement : {0} lancé par l'administrateur
it Copia per sviluppo: {0} avviato dall'amministratore
rm Copia da svilup: {0} lantschà da l'administratur
= Developer PIN {a}
de Entwickler-PIN {a}
fr PIN développeur {a}
it PIN sviluppatore {a}
rm PIN dal sviluppader {a}
= Device added to the overview: {a}
de Gerät zur Übersicht hinzugefügt: {a}
fr Appareil ajouté à la vue d'ensemble : {a}
it Dispositivo aggiunto alla panoramica: {a}
rm Apparat agiuntà a la survista: {a}
= Device {a} not reachable any more
de Gerät {a} nicht mehr erreichbar
fr Appareil {a} plus joignable
it Dispositivo {a} non più raggiungibile
rm Apparat {a} betg pli cuntanschibel
= Diagnosis package downloaded ({a})
de Diagnose-Paket heruntergeladen ({a})
fr Paquet de diagnostic téléchargé ({a})
it Pacchetto di diagnosi scaricato ({a})
rm Pachet da diagnosa chargià giu ({a})
= Diary picture could not be saved: {0}
de Tagebuch-Bild konnte nicht gespeichert werden: {0}
fr Image du journal impossible à enregistrer : {0}
it Immagine del diario non salvata: {0}
rm Maletg dal diari betg memorisà: {0}
= Diary switched on (window, «Last night»)
de Tagebuch eingeschaltet (Fenster, «Letzte Nacht»)
fr Journal activé (fenêtre, «La nuit dernière»)
it Diario attivato (finestra, «La notte scorsa»)
rm Diari activà (fanestra, «La notg passada»)
= Diary: {0} ({1} s)
de Tagebuch: {0} ({1} s)
fr Journal : {0} ({1} s)
it Diario: {0} ({1} s)
rm Diari: {0} ({1} s)
= Diary: {0} old entries removed
de Tagebuch: {0} alte Einträge entfernt
fr Journal : {0} anciennes entrées supprimées
it Diario: {0} voci vecchie rimosse
rm Diari: {0} endataziuns veglias allontanadas
= Digital backpack: file manager list: {0}: {1}
de Digitaler Rucksack: Liste im Dateimanager: {0}: {1}
fr Sac à dos numérique : liste du gestionnaire de fichiers : {0} : {1}
it Zaino digitale: lista del gestore file: {0}: {1}
rm Satgados digital: glista dal manager da datotecas: {0}: {1}
= Digital backpack: folder {0} cannot be made: {1}
de Digitaler Rucksack: Ordner {0} kann nicht angelegt werden: {1}
fr Sac à dos numérique : impossible de créer le dossier {0} : {1}
it Zaino digitale: cartella {0} non creabile: {1}
rm Satgados digital: ordinatur {0} na po betg vegnir creà: {1}
= Digital backpack: folder «{0}» created
de Digitaler Rucksack: Ordner «{0}» erstellt
fr Sac à dos numérique : dossier «{0}» créé
it Zaino digitale: cartella «{0}» creata
rm Satgados digital: ordinatur «{0}» creà
= Digital backpack: folder «{0}» created (videos from GitHub)
de Digitaler Rucksack: Ordner «{0}» erstellt (Videos von GitHub)
fr Sac à dos numérique : dossier «{0}» créé (vidéos de GitHub)
it Zaino digitale: cartella «{0}» creata (video da GitHub)
rm Satgados digital: ordinatur «{0}» creà (videos da GitHub)
= Digital backpack: folder «{0}» deleted over the network
de Digitaler Rucksack: Ordner «{0}» übers Netz gelöscht
fr Sac à dos numérique : dossier «{0}» supprimé par le réseau
it Zaino digitale: cartella «{0}» eliminata dalla rete
rm Satgados digital: ordinatur «{0}» stizzà sur la rait
= Digital backpack: folder «{0}» made over the network
de Digitaler Rucksack: Ordner «{0}» übers Netz erstellt
fr Sac à dos numérique : dossier «{0}» créé par le réseau
it Zaino digitale: cartella «{0}» creata dalla rete
rm Satgados digital: ordinatur «{0}» creà sur la rait
= Digital backpack: folder «🗺️ Karte» created for the own places
de Digitaler Rucksack: Ordner «🗺️ Karte» für die eigenen Orte erstellt
fr Sac à dos numérique : dossier «🗺️ Karte» créé pour les lieux personnels
it Zaino digitale: cartella «🗺️ Karte» creata per i luoghi propri
rm Satgados digital: ordinatur «🗺️ Karte» creà per ils agens lieus
= Digital backpack: folders «{0}» created
de Digitaler Rucksack: Ordner «{0}» erstellt
fr Sac à dos numérique : dossiers «{0}» créés
it Zaino digitale: cartelle «{0}» create
rm Satgados digital: ordinaturs «{0}» creads
= Digital backpack: network comparison: {0}
de Digitaler Rucksack: Abgleich mit dem Netz: {0}
fr Sac à dos numérique : comparaison avec le réseau : {0}
it Zaino digitale: confronto con la rete: {0}
rm Satgados digital: cumparegliaziun cun la rait: {0}
= Digital backpack: network comparison: {0}: {1}
de Digitaler Rucksack: Abgleich mit dem Netz: {0}: {1}
fr Sac à dos numérique : comparaison avec le réseau : {0} : {1}
it Zaino digitale: confronto con la rete: {0}: {1}
rm Satgados digital: cumparegliaziun cun la rait: {0}: {1}
= Digital backpack: network share {a} ({b}){c}
de Digitaler Rucksack: Netzwerk-Freigabe {a} ({b}){c}
fr Sac à dos numérique : partage réseau {a} ({b}){c}
it Zaino digitale: condivisione di rete {a} ({b}){c}
rm Satgados digital: cundivisiun en la rait {a} ({b}){c}
= Digital backpack: network share: {0}
de Digitaler Rucksack: Netzwerk-Freigabe: {0}
fr Sac à dos numérique : partage réseau : {0}
it Zaino digitale: condivisione di rete: {0}
rm Satgados digital: cundivisiun en la rait: {0}
= Digital backpack: no preview for «{0}»: {1}
de Digitaler Rucksack: keine Vorschau für «{0}»: {1}
fr Sac à dos numérique : pas d'aperçu pour «{0}» : {1}
it Zaino digitale: nessuna anteprima per «{0}»: {1}
rm Satgados digital: nagina prevista per «{0}»: {1}
= Digital backpack: password of the network share deleted
de Digitaler Rucksack: Passwort der Netzwerk-Freigabe gelöscht
fr Sac à dos numérique : mot de passe du partage réseau supprimé
it Zaino digitale: password della condivisione di rete eliminata
rm Satgados digital: pled-clav da la cundivisiun en la rait stizzà
= Digital backpack: password of the network share set
de Digitaler Rucksack: Passwort der Netzwerk-Freigabe gesetzt
fr Sac à dos numérique : mot de passe du partage réseau défini
it Zaino digitale: password della condivisione di rete impostata
rm Satgados digital: pled-clav da la cundivisiun en la rait mess
= Digital backpack: Samba installed (apt) for the network share
de Digitaler Rucksack: Samba für die Netzwerk-Freigabe installiert (apt)
fr Sac à dos numérique : Samba installé (apt) pour le partage réseau
it Zaino digitale: Samba installato (apt) per la condivisione di rete
rm Satgados digital: Samba installà (apt) per la cundivisiun en la rait
= Digital backpack: Samba not installed: {0}
de Digitaler Rucksack: Samba nicht installiert: {0}
fr Sac à dos numérique : Samba non installé : {0}
it Zaino digitale: Samba non installato: {0}
rm Satgados digital: Samba betg installà: {0}
= Digital backpack: trash check failed: {0}
de Digitaler Rucksack: Prüfung des Papierkorbs fehlgeschlagen: {0}
fr Sac à dos numérique : échec du contrôle de la corbeille : {0}
it Zaino digitale: controllo del cestino non riuscito: {0}
rm Satgados digital: controlla dal chanaster betg reussida: {0}
= Digital backpack: {0} copied {1} file(s) to «{2}»
de Digitaler Rucksack: {0} hat {1} Datei(en) nach «{2}» kopiert
fr Sac à dos numérique : {0} a copié {1} fichier(s) vers «{2}»
it Zaino digitale: {0} ha copiato {1} file in «{2}»
rm Satgados digital: {0} ha copià {1} datoteca(s) a «{2}»
= Digital backpack: {0} created the folder «{1}»
de Digitaler Rucksack: {0} hat den Ordner «{1}» erstellt
fr Sac à dos numérique : {0} a créé le dossier «{1}»
it Zaino digitale: {0} ha creato la cartella «{1}»
rm Satgados digital: {0} ha creà l'ordinatur «{1}»
= Digital backpack: {0} created «{a}»
de Digitaler Rucksack: {0} hat «{a}» erstellt
fr Sac à dos numérique : {0} a créé «{a}»
it Zaino digitale: {0} ha creato «{a}»
rm Satgados digital: {0} ha creà «{a}»
= Digital backpack: {0} deleted a message in «{1}»
de Digitaler Rucksack: {0} hat eine Nachricht in «{1}» gelöscht
fr Sac à dos numérique : {0} a supprimé un message dans «{1}»
it Zaino digitale: {0} ha eliminato un messaggio in «{1}»
rm Satgados digital: {0} ha stizzà in messadi en «{1}»
= Digital backpack: {0} deleted the folder «{1}»{a}
de Digitaler Rucksack: {0} hat den Ordner «{1}» gelöscht{a}
fr Sac à dos numérique : {0} a supprimé le dossier «{1}»{a}
it Zaino digitale: {0} ha eliminato la cartella «{1}»{a}
rm Satgados digital: {0} ha stizzà l'ordinatur «{1}»{a}
= Digital backpack: {0} deleted the folder «{1}»{a} (trash)
de Digitaler Rucksack: {0} hat den Ordner «{1}» gelöscht{a} (Papierkorb)
fr Sac à dos numérique : {0} a supprimé le dossier «{1}»{a} (corbeille)
it Zaino digitale: {0} ha eliminato la cartella «{1}»{a} (cestino)
rm Satgados digital: {0} ha stizzà l'ordinatur «{1}»{a} (chanaster)
= Digital backpack: {0} deleted {1} item(s) from the trash for good
de Digitaler Rucksack: {0} hat {1} Sache(n) endgültig aus dem Papierkorb gelöscht
fr Sac à dos numérique : {0} a supprimé définitivement {1} élément(s) de la corbeille
it Zaino digitale: {0} ha eliminato definitivamente {1} elemento/i dal cestino
rm Satgados digital: {0} ha stizzà definitivamain {1} element(s) or dal chanaster
= Digital backpack: {0} deleted «{1}» (from {a})
de Digitaler Rucksack: {0} hat «{1}» gelöscht (von {a})
fr Sac à dos numérique : {0} a supprimé «{1}» (de {a})
it Zaino digitale: {0} ha eliminato «{1}» (di {a})
rm Satgados digital: {0} ha stizzà «{1}» (da {a})
= Digital backpack: {0} downloaded {1} file(s) as ZIP
de Digitaler Rucksack: {0} hat {1} Datei(en) als ZIP heruntergeladen
fr Sac à dos numérique : {0} a téléchargé {1} fichier(s) en ZIP
it Zaino digitale: {0} ha scaricato {1} file come ZIP
rm Satgados digital: {0} ha chargià giu {1} datoteca(s) sco ZIP
= Digital backpack: {0} downloaded «{1}»
de Digitaler Rucksack: {0} hat «{1}» heruntergeladen
fr Sac à dos numérique : {0} a téléchargé «{1}»
it Zaino digitale: {0} ha scaricato «{1}»
rm Satgados digital: {0} ha chargià giu «{1}»
= Digital backpack: {0} emptied the trash ({1} files)
de Digitaler Rucksack: {0} hat den Papierkorb geleert ({1} Dateien)
fr Sac à dos numérique : {0} a vidé la corbeille ({1} fichiers)
it Zaino digitale: {0} ha svuotato il cestino ({1} file)
rm Satgados digital: {0} ha svidà il chanaster ({1} datotecas)
= Digital backpack: {0} moved {1} item(s) to «{2}»
de Digitaler Rucksack: {0} hat {1} Sache(n) nach «{2}» verschoben
fr Sac à dos numérique : {0} a déplacé {1} élément(s) vers «{2}»
it Zaino digitale: {0} ha spostato {1} elemento/i in «{2}»
rm Satgados digital: {0} ha spustà {1} element(s) a «{2}»
= Digital backpack: {0} moved «{1}» (from {a}) to the trash
de Digitaler Rucksack: {0} hat «{1}» (von {a}) in den Papierkorb gelegt
fr Sac à dos numérique : {0} a mis «{1}» (de {a}) à la corbeille
it Zaino digitale: {0} ha messo «{1}» (di {a}) nel cestino
rm Satgados digital: {0} ha mess «{1}» (da {a}) en il chanaster
= Digital backpack: {0} renamed the folder «{1}» to «{2}»
de Digitaler Rucksack: {0} hat den Ordner «{1}» in «{2}» umbenannt
fr Sac à dos numérique : {0} a renommé le dossier «{1}» en «{2}»
it Zaino digitale: {0} ha rinominato la cartella «{1}» in «{2}»
rm Satgados digital: {0} ha renumnà l'ordinatur «{1}» en «{2}»
= Digital backpack: {0} renamed «{1}» to «{a}»
de Digitaler Rucksack: {0} hat «{1}» in «{a}» umbenannt
fr Sac à dos numérique : {0} a renommé «{1}» en «{a}»
it Zaino digitale: {0} ha rinominato «{1}» in «{a}»
rm Satgados digital: {0} ha renumnà «{1}» en «{a}»
= Digital backpack: {0} restored {a}{b}
de Digitaler Rucksack: {0} hat {a}{b} wiederhergestellt
fr Sac à dos numérique : {0} a restauré {a}{b}
it Zaino digitale: {0} ha ripristinato {a}{b}
rm Satgados digital: {0} ha restaurà {a}{b}
= Digital backpack: {0} tried to upload a program («{1}») - refused
de Digitaler Rucksack: {0} wollte ein Programm hochladen («{1}») – abgelehnt
fr Sac à dos numérique : {0} a essayé de téléverser un programme («{1}») – refusé
it Zaino digitale: {0} ha provato a caricare un programma («{1}») – rifiutato
rm Satgados digital: {0} ha vulì chargiar si in program («{1}») – refusà
= Digital backpack: {0} undid a move ({1} item(s))
de Digitaler Rucksack: {0} hat ein Verschieben rückgängig gemacht ({1} Sache(n))
fr Sac à dos numérique : {0} a annulé un déplacement ({1} élément(s))
it Zaino digitale: {0} ha annullato uno spostamento ({1} elemento/i)
rm Satgados digital: {0} ha revocà in spustament ({1} element(s))
= Digital backpack: {0} uploaded «{1}» ({2}, {a})
de Digitaler Rucksack: {0} hat «{1}» hochgeladen ({2}, {a})
fr Sac à dos numérique : {0} a téléversé «{1}» ({2}, {a})
it Zaino digitale: {0} ha caricato «{1}» ({2}, {a})
rm Satgados digital: {0} ha chargià si «{1}» ({2}, {a})
= Digital backpack: {0} {a} «{1}» (version {2}{3})
de Digitaler Rucksack: {0}: {a} «{1}» (Version {2}{3})
fr Sac à dos numérique : {0} : {a} «{1}» (version {2}{3})
it Zaino digitale: {0}: {a} «{1}» (versione {2}{3})
rm Satgados digital: {0}: {a} «{1}» (versiun {2}{3})
= Digital backpack: {a} created the folder «{0}/{1}»
de Digitaler Rucksack: {a} hat den Ordner «{0}/{1}» erstellt
fr Sac à dos numérique : {a} a créé le dossier «{0}/{1}»
it Zaino digitale: {a} ha creato la cartella «{0}/{1}»
rm Satgados digital: {a} ha creà l'ordinatur «{0}/{1}»
= Digital backpack: {a} created «{0}/{1}» ({2} bytes, from the sandbox)
de Digitaler Rucksack: {a} hat «{0}/{1}» erstellt ({2} Bytes, aus der Sandbox)
fr Sac à dos numérique : {a} a créé «{0}/{1}» ({2} octets, depuis la sandbox)
it Zaino digitale: {a} ha creato «{0}/{1}» ({2} byte, dalla sandbox)
rm Satgados digital: {a} ha creà «{0}/{1}» ({2} bytes, or da la sandbox)
= Digital backpack: {a} deleted the empty folder «{0}/{1}»
de Digitaler Rucksack: {a} hat den leeren Ordner «{0}/{1}» gelöscht
fr Sac à dos numérique : {a} a supprimé le dossier vide «{0}/{1}»
it Zaino digitale: {a} ha eliminato la cartella vuota «{0}/{1}»
rm Satgados digital: {a} ha stizzà l'ordinatur vid «{0}/{1}»
= Digital backpack: {a} moved «{0}/{1}» to the trash «{2}/{3}/{4}»
de Digitaler Rucksack: {a} hat «{0}/{1}» in den Papierkorb «{2}/{3}/{4}» gelegt
fr Sac à dos numérique : {a} a mis «{0}/{1}» dans la corbeille «{2}/{3}/{4}»
it Zaino digitale: {a} ha messo «{0}/{1}» nel cestino «{2}/{3}/{4}»
rm Satgados digital: {a} ha mess «{0}/{1}» en il chanaster «{2}/{3}/{4}»
= Digital backpack: {a} moved «{0}/{1}» to «{2}/{3}»
de Digitaler Rucksack: {a} hat «{0}/{1}» nach «{2}/{3}» verschoben
fr Sac à dos numérique : {a} a déplacé «{0}/{1}» vers «{2}/{3}»
it Zaino digitale: {a} ha spostato «{0}/{1}» in «{2}/{3}»
rm Satgados digital: {a} ha spustà «{0}/{1}» a «{2}/{3}»
= Digital backpack: {a} {b} «{0}/{1}» ({2} bytes)
de Digitaler Rucksack: {a} hat {b} «{0}/{1}» ({2} Bytes)
fr Sac à dos numérique : {a} a {b} «{0}/{1}» ({2} octets)
it Zaino digitale: {a} ha {b} «{0}/{1}» ({2} byte)
rm Satgados digital: {a} ha {b} «{0}/{1}» ({2} bytes)
= Digital backpack: «{0}» came over the network ({1}, Für alle{a}
de Digitaler Rucksack: «{0}» kam übers Netz ({1}, Für alle{a}
fr Sac à dos numérique : «{0}» est arrivé par le réseau ({1}, Pour tous{a}
it Zaino digitale: «{0}» arrivato dalla rete ({1}, Per tutti{a}
rm Satgados digital: «{0}» è vegnì sur la rait ({1}, Per tuts{a}
= Digital backpack: «{0}» deleted over the network
de Digitaler Rucksack: «{0}» übers Netz gelöscht
fr Sac à dos numérique : «{0}» supprimé par le réseau
it Zaino digitale: «{0}» eliminato dalla rete
rm Satgados digital: «{0}» stizzà sur la rait
= Digital backpack: «{0}» from the network not taken: {a}
de Digitaler Rucksack: «{0}» aus dem Netz nicht übernommen: {a}
fr Sac à dos numérique : «{0}» du réseau non repris : {a}
it Zaino digitale: «{0}» dalla rete non preso: {a}
rm Satgados digital: «{0}» da la rait betg surpiglià: {a}
= Digital backpack: «{0}» removed from the trash after {1} days
de Digitaler Rucksack: «{0}» nach {1} Tagen aus dem Papierkorb entfernt
fr Sac à dos numérique : «{0}» supprimé de la corbeille après {1} jours
it Zaino digitale: «{0}» rimosso dal cestino dopo {1} giorni
rm Satgados digital: «{0}» allontanà or dal chanaster suenter {1} dis
= Disarmed - no alarms
de Schutz aus – keine Alarme
fr Protection désactivée – pas d'alarmes
it Protezione disattivata – nessun allarme
rm Protecziun deactivada – nagins alarms
= Disarmed - no alarms (schedule {a})
de Schutz aus – keine Alarme (Zeitplan {a})
fr Protection désactivée – pas d'alarmes (programme {a})
it Protezione disattivata – nessun allarme (pianificazione {a})
rm Protecziun deactivada – nagins alarms (plan da temp {a})
= Disarmed automatically (your device is here)
de Schutz automatisch ausgeschaltet (dein Gerät ist da)
fr Protection désactivée automatiquement (ton appareil est là)
it Protezione disattivata automaticamente (il tuo dispositivo è qui)
rm Protecziun deactivada automaticamain (tes apparat è qua)
= Disarmed for the simulation ({a}) - the real camera is not watched now
de Schutz für die Simulation ausgeschaltet ({a}) – die echte Kamera wird jetzt nicht überwacht
fr Protection désactivée pour la simulation ({a}) – la vraie caméra n'est pas surveillée maintenant
it Protezione disattivata per la simulazione ({a}) – la camera vera ora non è sorvegliata
rm Protecziun deactivada per la simulaziun ({a}) – la vaira camera n'è ussa betg survegliada
= Disco light off ({a})
de Disco-Licht aus ({a})
fr Lumière disco éteinte ({a})
it Luce disco spenta ({a})
rm Glisch da disco stizzada ({a})
= Disco light on ({a}, {b})
de Disco-Licht an ({a}, {b})
fr Lumière disco allumée ({a}, {b})
it Luce disco accesa ({a}, {b})
rm Glisch da disco activada ({a}, {b})
= Distance / walk test: {0}
de Entfernung / Gehtest: {0}
fr Distance / test de passage : {0}
it Distanza / test di passaggio: {0}
rm Distanza / test da passar: {0}
= Double confirmation: {a} - alarm
de Doppelte Bestätigung: {a} – Alarm
fr Double confirmation : {a} – alarme
it Doppia conferma: {a} – allarme
rm Dubla conferma: {a} – alarm
= Drill finished: {0}, {1} reactions
de Übung beendet: {0}, {1} Reaktionen
fr Exercice terminé : {0}, {1} réactions
it Esercitazione finita: {0}, {1} reazioni
rm Exercizi terminà: {0}, {1} reacziuns
= Drill started: {0}
de Übung gestartet: {0}
fr Exercice démarré : {0}
it Esercitazione avviata: {0}
rm Exercizi partì: {0}
= Driving to the photo position (pan {0}%, tilt {1}%)
de Fährt zur Foto-Position (Schwenk {0}%, Neigung {1}%)
fr Va à la position photo (pan {0}%, tilt {1}%)
it Va alla posizione foto (pan {0}%, tilt {1}%)
rm Va a la posiziun da foto (pan {0}%, tilt {1}%)
= Duplicate camera ({a}): same sensor as the main camera or an older entry - {0}
de Kamera doppelt ({a}): derselbe Sensor wie die Hauptkamera oder ein älterer Eintrag – {0}
fr Caméra en double ({a}) : même capteur que la caméra principale ou une entrée plus ancienne – {0}
it Camera doppia ({a}): stesso sensore della camera principale o di una voce più vecchia – {0}
rm Camera dubla ({a}): medem sensur sco la camera principala u in'endataziun pli veglia – {0}
= Dusk: {a} (brightness {0}, noise {1}{b})
de Dämmerung: {a} (Helligkeit {0}, Rauschen {1}{b})
fr Crépuscule : {a} (luminosité {0}, bruit {1}{b})
it Crepuscolo: {a} (luminosità {0}, rumore {1}{b})
rm Brin: {a} (clerezza {0}, sgarar {1}{b})
= E-mail failed: {a}
de E-Mail fehlgeschlagen: {a}
fr Échec de l'e-mail : {a}
it E-mail non riuscita: {a}
rm E-mail betg reussì: {a}
= E-mail sent
de E-Mail gesendet
fr E-mail envoyé
it E-mail inviata
rm E-mail tramess
= Emergency charging: battery {0} % - charging despite the cold
de Not-Laden: Akku {0} % – lädt trotz Kälte
fr Charge d'urgence : batterie {0} % – charge malgré le froid
it Carica d'emergenza: batteria {0} % – carica nonostante il freddo
rm Chargiar d'urgenza: accu {0} % – chargia malgrà il fraid
= EMERGENCY STOP ({a}): all movement stopped - «Release» needed
de NOT-AUS ({a}): jede Bewegung angehalten – «Freigeben» nötig
fr ARRÊT D'URGENCE ({a}) : tout mouvement arrêté – «Libérer» nécessaire
it ARRESTO D'EMERGENZA ({a}): ogni movimento fermato – serve «Rilascia»
rm STOP D'URGENZA ({a}): mintga moviment fermà – «Deliberar» necessari
= Emergency stop: parked - holding
de Not-Aus: geparkt – hält
fr Arrêt d'urgence : garé – maintien
it Arresto d'emergenza: parcheggiato – tiene
rm Stop d'urgenza: parcà – tegna
= Escalation: siren after {0} s (nobody disarmed)
de Eskalation: Sirene nach {0} s (niemand hat den Schutz ausgeschaltet)
fr Escalade : sirène après {0} s (personne n'a désactivé)
it Escalation: sirena dopo {0} s (nessuno ha disattivato)
rm Escalaziun: sirena suenter {0} s (nagin n'ha deactivà)
= Escalation: siren held back (simulation / game / drill)
de Eskalation: Sirene zurückgehalten (Simulation / Spiel / Übung)
fr Escalade : sirène retenue (simulation / jeu / exercice)
it Escalation: sirena trattenuta (simulazione / gioco / esercitazione)
rm Escalaziun: sirena retegnida (simulaziun / gieu / exercizi)
= Escalation: the siren is switched off - only light and push
de Eskalation: die Sirene ist ausgeschaltet – nur Licht und Push
fr Escalade : la sirène est désactivée – seulement lumière et push
it Escalation: la sirena è spenta – solo luce e push
rm Escalaziun: la sirena è deactivada – mo glisch e push
= Event log archive: {0} old day(s) deleted
de Protokoll-Archiv: {0} alte Tage gelöscht
fr Archive du journal : {0} ancien(s) jour(s) supprimé(s)
it Archivio del registro: {0} giorno/i vecchio/i eliminato/i
rm Archiv dal protocol: {0} di(s) vegl(s) stizzà(ds)
= Event report (PDF) created: {0}
de Ereignis-Bericht (PDF) erstellt: {0}
fr Rapport d'événement (PDF) créé : {0}
it Rapporto evento (PDF) creato: {0}
rm Rapport d'eveniment (PDF) creà: {0}
= Examine ({0}{a}{b}): {1} objects, {2} species checks{c}
de Untersuchen ({0}{a}{b}): {1} Objekte, {2} Arten geprüft{c}
fr Examiner ({0}{a}{b}) : {1} objets, {2} contrôles d'espèces{c}
it Esaminare ({0}{a}{b}): {1} oggetti, {2} controlli di specie{c}
rm Examinar ({0}{a}{b}): {1} objects, {2} spezias controlladas{c}
= Examine: AI failed: {0}
de Untersuchen: KI fehlgeschlagen: {0}
fr Examiner : échec de l'IA : {0}
it Esaminare: IA non riuscita: {0}
rm Examinar: IA betg reussida: {0}
= Extra button {0}: GPIO {1} - {2}
de Weitere Taste {0}: GPIO {1} – {2}
fr Touche supplémentaire {0} : GPIO {1} – {2}
it Tasto aggiuntivo {0}: GPIO {1} – {2}
rm Ulteriura tasta {0}: GPIO {1} – {2}
= Extra button {0}: GPIO {1} is used by something else - the button stays off
de Weitere Taste {0}: GPIO {1} wird schon benutzt – die Taste bleibt aus
fr Touche supplémentaire {0} : GPIO {1} est déjà utilisé – la touche reste désactivée
it Tasto aggiuntivo {0}: GPIO {1} è già usato – il tasto resta spento
rm Ulteriura tasta {0}: GPIO {1} vegn gia duvrà – la tasta resta deactivada
= Extra buttons on the device: {a}
de Weitere Tasten am Gerät: {a}
fr Touches supplémentaires de l'appareil : {a}
it Tasti aggiuntivi sul dispositivo: {a}
rm Ulteriuras tastas vi da l'apparat: {a}
= Extra camera added: {0}
de Zusatzkamera hinzugefügt: {0}
fr Caméra supplémentaire ajoutée : {0}
it Camera aggiuntiva aggiunta: {0}
rm Camera supplementara agiuntada: {0}
= Extra camera on again (its sensor is free now): {0}
de Zusatzkamera wieder an (ihr Sensor ist jetzt frei): {0}
fr Caméra supplémentaire réactivée (son capteur est libre maintenant) : {0}
it Camera aggiuntiva di nuovo attiva (il suo sensore ora è libero): {0}
rm Camera supplementara puspè activa (ses sensur è ussa liber): {0}
= Extra camera removed: {0}
de Zusatzkamera entfernt: {0}
fr Caméra supplémentaire supprimée : {0}
it Camera aggiuntiva rimossa: {0}
rm Camera supplementara allontanada: {0}
= Extra camera renamed: {a}
de Zusatzkamera umbenannt: {a}
fr Caméra supplémentaire renommée : {a}
it Camera aggiuntiva rinominata: {a}
rm Camera supplementara renumnada: {a}
= Extra camera {a}: {0}
de Zusatzkamera {a}: {0}
fr Caméra supplémentaire {a} : {0}
it Camera aggiuntiva {a}: {0}
rm Camera supplementara {a}: {0}
= Extra cameras: {0}
de Zusatzkameras: {0}
fr Caméras supplémentaires : {0}
it Camere aggiuntive: {0}
rm Cameras supplementaras: {0}
= Factory reset ({a}): settings back to the defaults, {0} recordings deleted. Kept: Wi-Fi, remote access, push channel, own AI model. Old settings: {b}
de Werkseinstellungen ({a}): alles auf Standard, {0} Aufnahmen gelöscht. Behalten: WLAN, Fernzugriff, Push-Kanal, eigenes KI-Modell. Alte Einstellungen: {b}
fr Réglages d'usine ({a}) : tout par défaut, {0} enregistrements supprimés. Gardés : Wi-Fi, accès à distance, canal push, propre modèle IA. Anciens réglages : {b}
it Impostazioni di fabbrica ({a}): tutto ai valori standard, {0} registrazioni eliminate. Tenuti: Wi-Fi, accesso remoto, canale push, modello IA proprio. Vecchie impostazioni: {b}
rm Parameters da fabrica ({a}): tut sin standard, {0} registraziuns stizzadas. Tegnì: Wi-Fi, access a distanza, chanal da push, agen model dad IA. Vegls parameters: {b}
= failed: {a}{b}
de fehlgeschlagen: {a}{b}
fr échec : {a}{b}
it non riuscito: {a}{b}
rm betg reussì: {a}{b}
= False alarm in a game: picture part doubtful ({0}) - kept apart, not for the training
de Fehlalarm in einem Spiel: Bildausschnitt zweifelhaft ({0}) – separat behalten, nicht fürs Training
fr Fausse alarme dans un jeu : extrait douteux ({0}) – gardé à part, pas pour l'entraînement
it Falso allarme in un gioco: ritaglio dubbio ({0}) – tenuto a parte, non per l'allenamento
rm Fals alarm en in gieu: part dal maletg dubiusa ({0}) – tegnida separadamain, betg per il trenament
= False alarm in a game: picture part kept as «no person» ({0} today)
de Fehlalarm in einem Spiel: Bildausschnitt als «keine Person» behalten (heute {0})
fr Fausse alarme dans un jeu : extrait gardé comme «pas une personne» ({0} aujourd'hui)
it Falso allarme in un gioco: ritaglio tenuto come «nessuna persona» (oggi {0})
rm Fals alarm en in gieu: part dal maletg tegnida sco «nagina persuna» (oz {0})
= False alarm learning ({a}): {0} alarm(s) in 60 s, {1} picture(s) kept as «no person»
de Aus Fehlalarmen lernen ({a}): {0} Alarm(e) in 60 s, {1} Bild(er) als «keine Person» behalten
fr Apprendre des fausses alarmes ({a}) : {0} alarme(s) en 60 s, {1} image(s) gardée(s) comme «pas une personne»
it Imparare dai falsi allarmi ({a}): {0} allarme/i in 60 s, {1} immagine/i tenute come «nessuna persona»
rm Emprender dals fals alarms ({a}): {0} alarm(s) en 60 s, {1} maletg(s) tegnì(ds) sco «nagina persuna»
= False alarm marked: a shot of {a} into the simulation missed
de Fehlalarm notiert: ein Schuss von {a} in die Simulation ging daneben
fr Fausse alarme notée : un tir de {a} dans la simulation a raté
it Falso allarme segnato: un tiro di {a} nella simulazione ha mancato
rm Fals alarm nudà: in tir da {a} en la simulaziun ha manchentà
= False alarm reported by {a} ({0})
de Fehlalarm gemeldet von {a} ({0})
fr Fausse alarme signalée par {a} ({0})
it Falso allarme segnalato da {a} ({0})
rm Fals alarm annunzià da {a} ({0})
= False alarm spot noted ({0})
de Fehlalarm-Stelle gemerkt ({0})
fr Endroit de fausse alarme noté ({0})
it Punto di falso allarme annotato ({0})
rm Lieu da fals alarm nudà ({0})
= False alarm spot question: {0}
de Frage zur Fehlalarm-Stelle: {0}
fr Question sur l'endroit de fausse alarme : {0}
it Domanda sul punto di falso allarme: {0}
rm Dumonda davart il lieu da fals alarm: {0}
= False alarm spot {0}: ignore zone «{1}» added ({a})
de Fehlalarm-Stelle {0}: Zone «{1}» zum Ignorieren hinzugefügt ({a})
fr Endroit de fausse alarme {0} : zone à ignorer «{1}» ajoutée ({a})
it Punto di falso allarme {0}: zona da ignorare «{1}» aggiunta ({a})
rm Lieu da fals alarm {0}: zona d'ignorar «{1}» agiuntada ({a})
= False alarm spot {0}: not ignored ({a})
de Fehlalarm-Stelle {0}: nicht ignoriert ({a})
fr Endroit de fausse alarme {0} : non ignoré ({a})
it Punto di falso allarme {0}: non ignorato ({a})
rm Lieu da fals alarm {0}: betg ignorà ({a})
= False alarm spot: {0}
de Fehlalarm-Stelle: {0}
fr Endroit de fausse alarme : {0}
it Punto di falso allarme: {0}
rm Lieu da fals alarm: {0}
= False alarm spots not saved: {0}
de Fehlalarm-Stellen nicht gespeichert: {0}
fr Endroits de fausses alarmes non enregistrés : {0}
it Punti di falso allarme non salvati: {0}
rm Lieus da fals alarms betg memorisads: {0}
= False alarms: settings taken over - {0}
de Fehlalarme: Einstellungen übernommen – {0}
fr Fausses alarmes : réglages repris – {0}
it Falsi allarmi: impostazioni riprese – {0}
rm Fals alarms: parameters surpigliads – {0}
= Favourite {0}: {1}
de Favorit {0}: {1}
fr Favori {0} : {1}
it Preferito {0}: {1}
rm Favurit {0}: {1}
= Favourites: new symbols 🎒 Digitaler Rucksack / 📋 Packlisten
de Favoriten: neue Symbole 🎒 Digitaler Rucksack / 📋 Packlisten
fr Favoris : nouveaux symboles 🎒 Sac à dos numérique / 📋 Listes de bagages
it Preferiti: nuovi simboli 🎒 Zaino digitale / 📋 Liste di cose da portare
rm Favurits: novs simbols 🎒 Satgados digital / 📋 Glistas da pachetar
= Feedback from the robot lab (homepage) - it is sent to the developer
de Rückmeldung aus dem Roboter-Labor (Homepage) – sie geht an den Entwickler
fr Retour du labo robot (site web) – il part au développeur
it Feedback dal laboratorio robot (homepage) – va allo sviluppatore
rm Resun dal labor da robots (homepage) – el va al sviluppader
= Feedback sent ({0})
de Rückmeldung gesendet ({0})
fr Retour envoyé ({0})
it Feedback inviato ({0})
rm Resun tramess ({0})
= Feedback written - it is sent to the developer (also later, when there is internet)
de Rückmeldung geschrieben – sie geht an den Entwickler (auch später, wenn Internet da ist)
fr Retour écrit – il part au développeur (aussi plus tard, dès qu'il y a Internet)
it Feedback scritto – va allo sviluppatore (anche più tardi, quando c'è Internet)
rm Resun scrit – el va al sviluppader (era pli tard, cura ch'i dat internet)
= Feedback: sent without the picture - the faces could not be made unrecognisable ({0})
de Rückmeldung: ohne Bild gesendet – die Gesichter liessen sich nicht unkenntlich machen ({0})
fr Retour : envoyé sans l’image – les visages n’ont pas pu être rendus méconnaissables ({0})
it Feedback: inviato senza l’immagine – non è stato possibile rendere irriconoscibili i volti ({0})
rm Resun: tramess senza il maletg – ils vischs n’han betg pudì vegnir fatgs nunenconuschibels ({0})
= Feedback: {0} refused ({a}) - tried again later
de Rückmeldung: {0} abgelehnt ({a}) – später nochmals
fr Retour : {0} refusé ({a}) – nouvel essai plus tard
it Feedback: {0} rifiutato ({a}) – riprovo più tardi
rm Resun: {0} refusà ({a}) – pli tard danovamain
= Fehler-QR {0}: {1}
de Fehler-QR {0}: {1}
fr QR d'erreur {0} : {1}
it QR di errore {0}: {1}
rm QR d'errur {0}: {1}
= Fehler-QR: {0}
de Fehler-QR: {0}
fr QR d'erreur : {0}
it QR di errore: {0}
rm QR d'errur: {0}
= Field of view of {0}: {1}{a}
de Blickwinkel von {0}: {1}{a}
fr Angle de vue de {0} : {1}{a}
it Angolo visivo di {0}: {1}{a}
rm Angul da vista da {0}: {1}{a}
= Fire watch push: {0}
de Push vom Glut-Wächter: {0}
fr Push du gardien des braises : {0}
it Push del guardiano delle braci: {0}
rm Push dal guardian da la brasa: {0}
= Fire watch {a} ({b})
de Glut-Wächter {a} ({b})
fr Gardien des braises {a} ({b})
it Guardiano delle braci {a} ({b})
rm Guardian da la brasa {a} ({b})
= Fire watch: check ({a}): {0}
de Glut-Wächter: Prüfung ({a}): {0}
fr Gardien des braises : contrôle ({a}) : {0}
it Guardiano delle braci: controllo ({a}): {0}
rm Guardian da la brasa: controlla ({a}): {0}
= Fire watch: fire spot remembered ({a}) at pan {0} % / tilt {1} %, hottest {2} °C
de Glut-Wächter: Feuerstelle gemerkt ({a}) bei Schwenk {0} % / Neigung {1} %, am heissesten {2} °C
fr Gardien des braises : foyer mémorisé ({a}) à pan {0} % / tilt {1} %, max. {2} °C
it Guardiano delle braci: focolare memorizzato ({a}) a pan {0} % / tilt {1} %, massimo {2} °C
rm Guardian da la brasa: lieu dal fieu memorisà ({a}) tar pan {0} % / tilt {1} %, il pli chaud {2} °C
= Fire watch: {0}
de Glut-Wächter: {0}
fr Gardien des braises : {0}
it Guardiano delle braci: {0}
rm Guardian da la brasa: {0}
= Fire watch: {a}
de Glut-Wächter: {a}
fr Gardien des braises : {a}
it Guardiano delle braci: {a}
rm Guardian da la brasa: {a}
= Fix {0} refused: wrong CSRF key from {1}
de Reparatur {0} abgelehnt: falscher CSRF-Schlüssel von {1}
fr Réparation {0} refusée : mauvaise clé CSRF de {1}
it Riparazione {0} rifiutata: chiave CSRF errata da {1}
rm Reparatura {0} refusada: faussa clav CSRF da {1}
= Fix «{0}» by {a}
de Reparatur «{0}» von {a}
fr Réparation «{0}» par {a}
it Riparazione «{0}» da {a}
rm Reparatura «{0}» da {a}
= Flight of the Amazon Queen deleted
de Flight of the Amazon Queen gelöscht
fr Flight of the Amazon Queen supprimé
it Flight of the Amazon Queen eliminato
rm Flight of the Amazon Queen stizzà
= Flight of the Amazon Queen not installed: {a}
de Flight of the Amazon Queen nicht installiert: {a}
fr Flight of the Amazon Queen non installé : {a}
it Flight of the Amazon Queen non installato: {a}
rm Flight of the Amazon Queen betg installà: {a}
= Flight of the Amazon Queen: iPhone test deleted
de Flight of the Amazon Queen: iPhone-Test gelöscht
fr Flight of the Amazon Queen : test iPhone supprimé
it Flight of the Amazon Queen: test iPhone eliminato
rm Flight of the Amazon Queen: test dad iPhone stizzà
= Flight of the Amazon Queen: iPhone test installed ({0})
de Flight of the Amazon Queen: iPhone-Test installiert ({0})
fr Flight of the Amazon Queen : test iPhone installé ({0})
it Flight of the Amazon Queen: test iPhone installato ({0})
rm Flight of the Amazon Queen: test dad iPhone installà ({0})
= Flight of the Amazon Queen: iPhone test not installed: {a}
de Flight of the Amazon Queen: iPhone-Test nicht installiert: {a}
fr Flight of the Amazon Queen : test iPhone non installé : {a}
it Flight of the Amazon Queen: test iPhone non installato: {a}
rm Flight of the Amazon Queen: test dad iPhone betg installà: {a}
= Flight of the Amazon Queen: iPhone test reports an error: {0}
de Flight of the Amazon Queen: iPhone-Test meldet einen Fehler: {0}
fr Flight of the Amazon Queen : le test iPhone signale une erreur : {0}
it Flight of the Amazon Queen: il test iPhone segnala un errore: {0}
rm Flight of the Amazon Queen: il test dad iPhone annunzia in'errur: {0}
= Flight of the Amazon Queen: {0} installed ({1})
de Flight of the Amazon Queen: {0} installiert ({1})
fr Flight of the Amazon Queen : {0} installé ({1})
it Flight of the Amazon Queen: {0} installato ({1})
rm Flight of the Amazon Queen: {0} installà ({1})
= Flight of the Amazon Queen: {0} removed
de Flight of the Amazon Queen: {0} entfernt
fr Flight of the Amazon Queen : {0} supprimé
it Flight of the Amazon Queen: {0} rimosso
rm Flight of the Amazon Queen: {0} allontanà
= Flipper: {a}
de Flipper: {a}
fr Flipper: {a}
it Flipper: {a}
rm Flipper: {a}
= Fog / dusk: {0}
de Nebel / Dämmerung: {0}
fr Brouillard / crépuscule : {0}
it Nebbia / crepuscolo: {0}
rm Brentina / brin: {0}
= Fog mode {a} (contrast {0}, brightness {1}{b})
de Nebel-Modus {a} (Kontrast {0}, Helligkeit {1}{b})
fr Mode brouillard {a} (contraste {0}, luminosité {1}{b})
it Modalità nebbia {a} (contrasto {0}, luminosità {1}{b})
rm Modus da brentina {a} (contrast {0}, clerezza {1}{b})
= folder not found
de Ordner nicht gefunden
fr dossier introuvable
it cartella non trovata
rm ordinatur betg chattà
= Follow me OFF ({a}{b})
de Folge mir AUS ({a}{b})
fr Suis-moi DÉSACTIVÉ ({a}{b})
it Seguimi SPENTO ({a}{b})
rm Suonda mai DEACTIVÀ ({a}{b})
= Follow me ON ({a}) - {0}, distance {1} m; protection pauses
de Folge mir EIN ({a}) – {0}, Abstand {1} m; der Schutz pausiert
fr Suis-moi ACTIVÉ ({a}) – {0}, distance {1} m ; la protection est en pause
it Seguimi ATTIVO ({a}) – {0}, distanza {1} m; la protezione è in pausa
rm Suonda mai ACTIVÀ ({a}) – {0}, distanza {1} m; la protecziun fa pausa
= Follow me window: {0}
de Fenster Folge mir: {0}
fr Fenêtre Suis-moi : {0}
it Finestra Seguimi: {0}
rm Fanestra Suonda mai: {0}
= Follow me: battery low ({0} %)
de Folge mir: Akku schwach ({0} %)
fr Suis-moi : batterie faible ({0} %)
it Seguimi: batteria scarica ({0} %)
rm Suonda mai: accu flaivel ({0} %)
= Follow me: error - stopped: {0}: {1}
de Folge mir: Fehler – angehalten: {0}: {1}
fr Suis-moi : erreur – arrêté : {0} : {1}
it Seguimi: errore – fermato: {0}: {1}
rm Suonda mai: errur – fermà: {0}: {1}
= Follow me: lost - the rover follows your trail, the head searches
de Folge mir: verloren – der Rover folgt deiner Spur, der Kopf sucht
fr Suis-moi : perdu – le rover suit ta trace, la tête cherche
it Seguimi: perso – il rover segue la tua traccia, la testa cerca
rm Suonda mai: pers – il rover suonda tes fastizs, il chau tschertga
= Follow me: marker card - not started: {a}
de Folge mir: Markier-Karte – nicht gestartet: {a}
fr Suis-moi : carte de repérage – non démarré : {a}
it Seguimi: carta di marcatura – non avviato: {a}
rm Suonda mai: carta da marcar – betg partì: {a}
= Follow me: on again ({a})
de Folge mir: wieder an ({a})
fr Suis-moi : réactivé ({a})
it Seguimi: di nuovo attivo ({a})
rm Suonda mai: puspè activ ({a})
= Follow me: paused - driven by hand ({a}); on again with «Continue» or the card
de Folge mir: pausiert – von Hand gefahren ({a}); weiter mit «Weiter» oder der Karte
fr Suis-moi : en pause – conduit à la main ({a}) ; reprendre avec «Continuer» ou la carte
it Seguimi: in pausa – guidato a mano ({a}); riprende con «Continua» o la carta
rm Suonda mai: en pausa – manischà a maun ({a}); cuntinuar cun «Cuntinuar» u la carta
= Follow me: person #{0} chosen (tapped)
de Folge mir: Person #{0} gewählt (angetippt)
fr Suis-moi : personne #{0} choisie (touchée)
it Seguimi: persona #{0} scelta (toccata)
rm Suonda mai: persuna #{0} tschernida (tutgada)
= Follow me: you are seen
de Folge mir: du bist im Bild
fr Suis-moi : tu es visible
it Seguimi: ti vedo
rm Suonda mai: ti vegns vesì
= Follow me: you are {a} m away
de Folge mir: du bist {a} m weg
fr Suis-moi : tu es à {a} m
it Seguimi: sei a {a} m
rm Suonda mai: ti es {a} m davent
= Follow me: {a}
de Folge mir: {a}
fr Suis-moi : {a}
it Seguimi: {a}
rm Suonda mai: {a}
= Followed movement left the picture - looking after it
de Die verfolgte Bewegung hat das Bild verlassen – der Kopf schaut nach
fr Le mouvement suivi a quitté l'image – la tête regarde où il est
it Il movimento seguito è uscito dall'immagine – la testa lo cerca
rm Il moviment suandà ha bandunà il maletg – il chau guarda suenter
= Followed movement only swings to and fro (branch in the wind?) - released
de Die verfolgte Bewegung pendelt nur hin und her (Ast im Wind?) – losgelassen
fr Le mouvement suivi oscille seulement (branche dans le vent ?) – abandonné
it Il movimento seguito oscilla soltanto (ramo nel vento?) – lasciato
rm Il moviment suandà pendulescha mo vi e nà (rom en il vent?) – laschà
= Followed movement: nothing moves there any more - released
de Verfolgte Bewegung: dort bewegt sich nichts mehr – losgelassen
fr Mouvement suivi : plus rien ne bouge là – abandonné
it Movimento seguito: lì non si muove più nulla – lasciato
rm Moviment suandà: là na sa mova nagut pli – laschà
= Following movement (animal or something unknown) - patrol paused
de Folgt einer Bewegung (Tier oder Unbekanntes) – Patrouille pausiert
fr Suit un mouvement (animal ou inconnu) – patrouille en pause
it Segue un movimento (animale o qualcosa di ignoto) – pattuglia in pausa
rm Suonda in moviment (animal u insatge nunenconuschent) – patruglia en pausa
= Following movement {a} ({0}x{1} px, not a person)
de Folgt einer Bewegung {a} ({0}x{1} px, keine Person)
fr Suit un mouvement {a} ({0}x{1} px, pas une personne)
it Segue un movimento {a} ({0}x{1} px, non una persona)
rm Suonda in moviment {a} ({0}x{1} px, betg ina persuna)
= Following {a} ({b}): persons, animals and moving things are kept in the middle
de Folgen {a} ({b}): Personen, Tiere und Bewegtes bleiben in der Bildmitte
fr Suivi {a} ({b}) : personnes, animaux et objets en mouvement restent au centre
it Inseguimento {a} ({b}): persone, animali e cose in movimento restano al centro
rm Suandar {a} ({b}): persunas, animals e chaussas che sa movan restan en il center
= Funnel check: {0}
de Funnel-Prüfung: {0}
fr Contrôle du Funnel : {0}
it Controllo Funnel: {0}
rm Controlla dal Funnel: {0}
= Funnel game door could not start: {0}
de Zugang zum Online-Spiel (Funnel) konnte nicht starten: {0}
fr L'accès au jeu par Funnel n'a pas pu démarrer : {0}
it L'accesso al gioco via Funnel non è partito: {0}
rm L'access al gieu sur Funnel n'ha betg pudì partir: {0}
= Game collection {0} installed
de Spielesammlung {0} installiert
fr Collection de jeux {0} installée
it Raccolta di giochi {0} installata
rm Collecziun da gieus {0} installada
= Game collection: {0}
de Spielesammlung: {0}
fr Collection de jeux : {0}
it Raccolta di giochi: {0}
rm Collecziun da gieus: {0}
= Game controller connected: {0}
de Game-Controller verbunden: {0}
fr Manette de jeu connectée : {0}
it Controller di gioco collegato: {0}
rm Controller da gieu collià: {0}
= Game controller disconnected
de Game-Controller getrennt
fr Manette de jeu déconnectée
it Controller di gioco disconnesso
rm Controller da gieu deconnectà
= Game controller paired: {a}
de Game-Controller gekoppelt: {a}
fr Manette de jeu appairée : {a}
it Controller di gioco abbinato: {a}
rm Controller da gieu collià: {a}
= Game controller pairing: {0}
de Game-Controller koppeln: {0}
fr Appairage de la manette : {0}
it Abbinamento del controller: {0}
rm Colliar il controller da gieu: {0}
= Game controller unpaired
de Game-Controller entkoppelt
fr Manette de jeu désappairée
it Controller di gioco scollegato
rm Controller da gieu schlià
= Game controller: back to MoveEye (controller gone)
de Game-Controller: wieder bei MoveEye (Controller weg)
fr Manette de jeu : de retour à MoveEye (manette absente)
it Controller di gioco: di nuovo a MoveEye (controller assente)
rm Controller da gieu: puspè tar MoveEye (controller davent)
= Game controller: back to MoveEye{a}
de Game-Controller: wieder bei MoveEye{a}
fr Manette de jeu : de retour à MoveEye{a}
it Controller di gioco: di nuovo a MoveEye{a}
rm Controller da gieu: puspè tar MoveEye{a}
= Game controller: passing through to the PS5
de Game-Controller: wird an die PS5 durchgereicht
fr Manette de jeu : transmise à la PS5
it Controller di gioco: passato alla PS5
rm Controller da gieu: vegn dà vinavant a la PS5
= Game controller: PS5 bridge off
de Game-Controller: PS5-Brücke aus
fr Manette de jeu : pont PS5 désactivé
it Controller di gioco: ponte PS5 spento
rm Controller da gieu: punt PS5 deactivada
= Game controller: PS5 bridge: {0}
de Game-Controller: PS5-Brücke: {0}
fr Manette de jeu : pont PS5 : {0}
it Controller di gioco: ponte PS5: {0}
rm Controller da gieu: punt PS5: {0}
= Game controller: PS5: {0}
de Game-Controller: PS5: {0}
fr Manette de jeu : PS5 : {0}
it Controller di gioco: PS5: {0}
rm Controller da gieu: PS5: {0}
= Game controller: state: {0}
de Game-Controller: Zustand: {0}
fr Manette de jeu : état : {0}
it Controller di gioco: stato: {0}
rm Controller da gieu: stadi: {0}
= Game controller: {0}
de Game-Controller: {0}
fr Manette de jeu : {0}
it Controller di gioco: {0}
rm Controller da gieu: {0}
= Game controller: {0}: {1}
de Game-Controller: {0}: {1}
fr Manette de jeu : {0} : {1}
it Controller di gioco: {0}: {1}
rm Controller da gieu: {0}: {1}
= Game controller: {a} light {0}
de Game-Controller: {a} Licht {0}
fr Manette de jeu : {a} lumière {0}
it Controller di gioco: {a} luce {0}
rm Controller da gieu: {a} glisch {0}
= Game corner closed
de Spielecke geschlossen
fr Coin jeux fermé
it Angolo giochi chiuso
rm Chantun da gieus serrà
= Game corner open for {0} h
de Spielecke offen für {0} h
fr Coin jeux ouvert pour {0} h
it Angolo giochi aperto per {0} h
rm Chantun da gieus avert per {0} h
= Game guest {a}: {b}{c}
de Spiel-Gast {a}: {b}{c}
fr Invité du jeu {a} : {b}{c}
it Ospite del gioco {a}: {b}{c}
rm Giast dal gieu {a}: {b}{c}
= Game invitation made ({0} h, at most {1} players{a})
de Spiel-Einladung erstellt ({0} h, höchstens {1} Mitspieler{a})
fr Invitation au jeu créée ({0} h, max. {1} joueurs{a})
it Invito al gioco creato ({0} h, al massimo {1} giocatori{a})
rm Invitaziun al gieu creada ({0} h, maximalmain {1} giugaders{a})
= Game invitation revoked ({a})
de Spiel-Einladung zurückgezogen ({a})
fr Invitation au jeu retirée ({a})
it Invito al gioco revocato ({a})
rm Invitaziun al gieu retratga ({a})
= Game round over: following and the automatic head movement go on
de Spielrunde vorbei: Folgen und automatische Kopfbewegung gehen weiter
fr Manche terminée : le suivi et le mouvement automatique de la tête reprennent
it Partita finita: inseguimento e movimento automatico della testa riprendono
rm Runda dal gieu passada: suandar ed il moviment automatic dal chau cuntinueschan
= Game «Human vs AI» started from the web page ({0} bots, {1} min)
de Spiel «Mensch gegen KI» von der Webseite gestartet ({0} Bots, {1} Min.)
fr Jeu «Humain contre IA» lancé depuis la page web ({0} bots, {1} min)
it Gioco «Umano contro IA» avviato dalla pagina web ({0} bot, {1} min)
rm Gieu «Uman cunter IA» partì da la pagina web ({0} bots, {1} min)
= Game «Human vs AI» started from the window
de Spiel «Mensch gegen KI» vom Fenster gestartet
fr Jeu «Humain contre IA» lancé depuis la fenêtre
it Gioco «Umano contro IA» avviato dalla finestra
rm Gieu «Uman cunter IA» partì da la fanestra
= Game «Team gegen MoveEye»: following paused - the players steer the head
de Spiel «Team gegen MoveEye»: Folgen pausiert – die Spieler steuern den Kopf
fr Jeu «Team gegen MoveEye» : suivi en pause – les joueurs commandent la tête
it Gioco «Team gegen MoveEye»: inseguimento in pausa – i giocatori comandano la testa
rm Gieu «Team gegen MoveEye»: suandar en pausa – ils giugaders manischan il chau
= Game «{0}» deleted
de Spiel «{0}» gelöscht
fr Jeu «{0}» supprimé
it Gioco «{0}» eliminato
rm Gieu «{0}» stizzà
= Game «{0}» installed ({1})
de Spiel «{0}» installiert ({1})
fr Jeu «{0}» installé ({1})
it Gioco «{0}» installato ({1})
rm Gieu «{0}» installà ({1})
= Game «{0}» not installed: {a}
de Spiel «{0}» nicht installiert: {a}
fr Jeu «{0}» non installé : {a}
it Gioco «{0}» non installato: {a}
rm Gieu «{0}» betg installà: {a}
= Gamer mode: no mains power any more - campfire games on ({a})
de Gamer-Modus: kein Netzstrom mehr – Lagerfeuer-Spiele ein ({a})
fr Mode gamer : plus de courant – jeux au feu de camp activés ({a})
it Modalità gamer: niente più corrente – giochi al fuoco attivi ({a})
rm Modus da gamer: nagin current pli – gieus al fieu activads ({a})
= Geekworm X1206 ({a}): GPIO 6 / 16 belong to the board - {b}
de Geekworm X1206 ({a}): GPIO 6 / 16 gehören der Platine – {b}
fr Geekworm X1206 ({a}) : GPIO 6 / 16 appartiennent à la carte – {b}
it Geekworm X1206 ({a}): GPIO 6 / 16 sono della scheda – {b}
rm Geekworm X1206 ({a}): GPIO 6 / 16 tutgan a la platina – {b}
= Geekworm X1206 found (0x36): cell {0} V, {1} %, PLD {2}
de Geekworm X1206 gefunden (0x36): Zelle {0} V, {1} %, PLD {2}
fr Geekworm X1206 trouvé (0x36) : cellule {0} V, {1} %, PLD {2}
it Geekworm X1206 trovato (0x36): cella {0} V, {1} %, PLD {2}
rm Geekworm X1206 chattà (0x36): cella {0} V, {1} %, PLD {2}
= Geekworm X1206 owns GPIO {0}: {a} stays off there - choose another GPIO
de GPIO {0} gehört dem Geekworm X1206: {a} bleibt dort aus – anderen GPIO wählen
fr Le Geekworm X1206 occupe GPIO {0} : {a} y reste désactivé – choisir un autre GPIO
it Il Geekworm X1206 usa GPIO {0}: {a} lì resta spento – scegliere un altro GPIO
rm Il Geekworm X1206 dovra GPIO {0}: {a} resta deactivà là – tscherner in auter GPIO
= Geekworm X1206: battery falls, power source not readable - counts as on the battery ({0} %, {1} V)
de Geekworm X1206: Akku sinkt, Stromquelle nicht lesbar – gilt als auf Akku ({0} %, {1} V)
fr Geekworm X1206 : la batterie baisse, source de courant illisible – considéré comme sur batterie ({0} %, {1} V)
it Geekworm X1206: la batteria scende, fonte di corrente non leggibile – vale come a batteria ({0} %, {1} V)
rm Geekworm X1206: l'accu sbassa, funtauna da current betg legibla – vala sco sin accu ({0} %, {1} V)
= Geekworm X1206: battery no longer falls - mains or battery unclear ({0} %)
de Geekworm X1206: Akku sinkt nicht mehr – Netz oder Akku unklar ({0} %)
fr Geekworm X1206 : la batterie ne baisse plus – secteur ou batterie, pas clair ({0} %)
it Geekworm X1206: la batteria non scende più – rete o batteria, non chiaro ({0} %)
rm Geekworm X1206: l'accu na sbassa betg pli – rait u accu, betg cler ({0} %)
= Geekworm X1206: power source not readable (GPIO 6) - mains or battery unclear ({0} %)
de Geekworm X1206: Stromquelle nicht lesbar (GPIO 6) – Netz oder Akku unklar ({0} %)
fr Geekworm X1206 : source de courant illisible (GPIO 6) – secteur ou batterie, pas clair ({0} %)
it Geekworm X1206: fonte di corrente non leggibile (GPIO 6) – rete o batteria, non chiaro ({0} %)
rm Geekworm X1206: funtauna da current betg legibla (GPIO 6) – rait u accu, betg cler ({0} %)
= Gipfeltreffen (zwei Handys): {0}
de Gipfeltreffen (zwei Handys): {0}
fr Gipfeltreffen (deux téléphones) : {0}
it Gipfeltreffen (due telefoni): {0}
rm Gipfeltreffen (dus telefonins): {0}
= GoPro added: {0} ({1}, way {a})
de GoPro hinzugefügt: {0} ({1}, Weg {a})
fr GoPro ajoutée : {0} ({1}, voie {a})
it GoPro aggiunta: {0} ({1}, via {a})
rm GoPro agiuntada: {0} ({1}, via {a})
= GoPro Hero 8: {a}
de GoPro Hero 8: {a}
fr GoPro Hero 8: {a}
it GoPro Hero 8: {a}
rm GoPro Hero 8: {a}
= GoPro message: {0}
de GoPro-Meldung: {0}
fr Message GoPro : {0}
it Messaggio GoPro: {0}
rm Messadi GoPro: {0}
= GoPro receiver started: ffmpeg (simple), port {0}
de GoPro-Empfang gestartet: ffmpeg (einfach), Port {0}
fr Récepteur GoPro démarré : ffmpeg (simple), port {0}
it Ricevitore GoPro avviato: ffmpeg (semplice), porta {0}
rm Retschavider GoPro partì: ffmpeg (simpel), port {0}
= GoPro receiver started: mediamtx, port {0}, {1} GoPro(s)
de GoPro-Empfang gestartet: mediamtx, Port {0}, {1} GoPro(s)
fr Récepteur GoPro démarré : mediamtx, port {0}, {1} GoPro
it Ricevitore GoPro avviato: mediamtx, porta {0}, {1} GoPro
rm Retschavider GoPro partì: mediamtx, port {0}, {1} GoPro(s)
= GoPro receiver stopped (no GoPro on)
de GoPro-Empfang gestoppt (keine GoPro an)
fr Récepteur GoPro arrêté (aucune GoPro allumée)
it Ricevitore GoPro fermato (nessuna GoPro accesa)
rm Retschavider GoPro fermà (nagina GoPro activa)
= GoPro removed: {0}
de GoPro entfernt: {0}
fr GoPro supprimée : {0}
it GoPro rimossa: {0}
rm GoPro allontanada: {0}
= GoPro watch: {0}
de GoPro-Überwachung: {0}
fr Surveillance GoPro : {0}
it Sorveglianza GoPro: {0}
rm Surveglianza GoPro: {0}
= GoPro watch: {0}: {1}
de GoPro-Überwachung: {0}: {1}
fr Surveillance GoPro : {0} : {1}
it Sorveglianza GoPro: {0}: {1}
rm Surveglianza GoPro: {0}: {1}
= GoPro {0} ({1}, {2}): paired over Bluetooth
de GoPro {0} ({1}, {2}): über Bluetooth gekoppelt
fr GoPro {0} ({1}, {2}) : appairée par Bluetooth
it GoPro {0} ({1}, {2}): abbinata via Bluetooth
rm GoPro {0} ({1}, {2}): colliada sur Bluetooth
= GoPro {0}: address code shown ({1})
de GoPro {0}: Adress-Code gezeigt ({1})
fr GoPro {0} : code d'adresse affiché ({1})
it GoPro {0}: codice indirizzo mostrato ({1})
rm GoPro {0}: code d'adressa mussà ({1})
= GoPro {0}: picture is coming{a}
de GoPro {0}: Bild kommt{a}
fr GoPro {0} : l'image arrive{a}
it GoPro {0}: l'immagine arriva{a}
rm GoPro {0}: il maletg vegn{a}
= GoPro {0}: start
de GoPro {0}: Start
fr GoPro {0} : démarrage
it GoPro {0}: avvio
rm GoPro {0}: start
= GoPro {0}: stop: {1}
de GoPro {0}: Stopp: {1}
fr GoPro {0} : arrêt : {1}
it GoPro {0}: stop: {1}
rm GoPro {0}: stop: {1}
= GoPro {0}: stopped
de GoPro {0}: gestoppt
fr GoPro {0} : arrêtée
it GoPro {0}: fermata
rm GoPro {0}: fermada
= GoPro {0}: the live stream dropped out
de GoPro {0}: das Live-Bild ist abgebrochen
fr GoPro {0} : le flux en direct s'est coupé
it GoPro {0}: lo stream live si è interrotto
rm GoPro {0}: il stream live è interrut
= GoPro {a}: Bluetooth connection lost
de GoPro {a}: Bluetooth-Verbindung verloren
fr GoPro {a} : connexion Bluetooth perdue
it GoPro {a}: connessione Bluetooth persa
rm GoPro {a}: connexiun Bluetooth persa
= GoPro {a}: COHN ready on the home WLAN (IP {0})
de GoPro {a}: COHN im Heim-WLAN bereit (IP {0})
fr GoPro {a} : COHN prêt sur le Wi-Fi de la maison (IP {0})
it GoPro {a}: COHN pronto nel Wi-Fi di casa (IP {0})
rm GoPro {a}: COHN pront en il Wi-Fi da chasa (IP {0})
= GoPro {a}: knows the WLAN «{b}» now
de GoPro {a}: kennt jetzt das WLAN «{b}»
fr GoPro {a} : connaît maintenant le Wi-Fi «{b}»
it GoPro {a}: ora conosce il Wi-Fi «{b}»
rm GoPro {a}: enconuscha ussa il Wi-Fi «{b}»
= GoPro {a}: pairing data removed
de GoPro {a}: Kopplungs-Daten entfernt
fr GoPro {a} : données d'appairage supprimées
it GoPro {a}: dati di abbinamento rimossi
rm GoPro {a}: datas da colliaziun allontanadas
= GoPro {a}: restarting the stream (try {0})
de GoPro {a}: Live-Bild wird neu gestartet (Versuch {0})
fr GoPro {a} : redémarrage du flux (essai {0})
it GoPro {a}: riavvio dello stream (tentativo {0})
rm GoPro {a}: stream vegn reavià (emprova {0})
= GoPro {a}: stream lost - restarting
de GoPro {a}: Live-Bild verloren – wird neu gestartet
fr GoPro {a} : flux perdu – redémarrage
it GoPro {a}: stream perso – riavvio
rm GoPro {a}: stream pers – vegn reavià
= GoPro {a}: stream not started - {0}
de GoPro {a}: Live-Bild nicht gestartet – {0}
fr GoPro {a} : flux non démarré – {0}
it GoPro {a}: stream non avviato – {0}
rm GoPro {a}: stream betg partì – {0}
= GoPro {a}: stream started ({b})
de GoPro {a}: Live-Bild gestartet ({b})
fr GoPro {a} : flux démarré ({b})
it GoPro {a}: stream avviato ({b})
rm GoPro {a}: stream partì ({b})
= GoPro {a}: stream stopped
de GoPro {a}: Live-Bild gestoppt
fr GoPro {a} : flux arrêté
it GoPro {a}: stream fermato
rm GoPro {a}: stream fermà
= GoPro: bleak {a}
de GoPro: bleak {a}
fr GoPro: bleak {a}
it GoPro: bleak {a}
rm GoPro: bleak {a}
= GoPro: could not save the pairing file ({0})
de GoPro: Kopplungs-Datei konnte nicht gespeichert werden ({0})
fr GoPro : impossible d'enregistrer le fichier d'appairage ({0})
it GoPro: file di abbinamento non salvato ({0})
rm GoPro: datoteca da colliaziun betg memorisada ({0})
= GoPro: mediamtx not installed: {0}: {1}
de GoPro: mediamtx nicht installiert: {0}: {1}
fr GoPro : mediamtx non installé : {0} : {1}
it GoPro: mediamtx non installato: {0}: {1}
rm GoPro: mediamtx betg installà: {0}: {1}
= GoPro: mediamtx {0} installed ({1}){a}
de GoPro: mediamtx {0} installiert ({1}){a}
fr GoPro : mediamtx {0} installé ({1}){a}
it GoPro: mediamtx {0} installato ({1}){a}
rm GoPro: mediamtx {0} installà ({1}){a}
= GoPro: {0}
de GoPro: {0}
fr GoPro: {0}
it GoPro: {0}
rm GoPro: {0}
= GPS module found at {0}
de GPS-Modul gefunden an {0}
fr Module GPS trouvé sur {0}
it Modulo GPS trovato su {0}
rm Modul GPS chattà vi da {0}
= GPS module: position {0}, {1}
de GPS-Modul: Position {0}, {1}
fr Module GPS : position {0}, {1}
it Modulo GPS: posizione {0}, {1}
rm Modul GPS: posiziun {0}, {1}
= Guard tonight: armed{a}
de Heute Nacht bewachen: Schutz an{a}
fr Surveiller cette nuit : protection active{a}
it Sorvegliare stanotte: protezione attiva{a}
rm Survegliar questa notg: protecziun activa{a}
= Guard tonight: the night time is over - disarmed
de Heute Nacht bewachen: die Nacht ist vorbei – Schutz aus
fr Surveiller cette nuit : la nuit est finie – protection désactivée
it Sorvegliare stanotte: la notte è finita – protezione disattivata
rm Survegliar questa notg: la notg è passada – protecziun deactivada
= Guest access created{a}
de Gast-Zugang erstellt{a}
fr Accès invité créé{a}
it Accesso ospite creato{a}
rm Access per giasts creà{a}
= Guest access ended
de Gast-Zugang beendet
fr Accès invité terminé
it Accesso ospite terminato
rm Access per giasts terminà
= Guest page: filter {0} failed: {1}
de Gästeseite: Filter {0} fehlgeschlagen: {1}
fr Page invités : échec du filtre {0} : {1}
it Pagina ospiti: filtro {0} non riuscito: {1}
rm Pagina per giasts: filter {0} betg reussì: {1}
= Guest page: version {0} (switch «use version 1» {a})
de Gästeseite: Version {0} (Schalter «Version 1 benutzen» {a})
fr Page invités : version {0} (interrupteur «utiliser la version 1» {a})
it Pagina ospiti: versione {0} (interruttore «usa versione 1» {a})
rm Pagina per giasts: versiun {0} (interruptur «duvrar versiun 1» {a})
= Guests expected OFF (end time reached)
de Gäste erwartet AUS (Endzeit erreicht)
fr Invités attendus DÉSACTIVÉ (heure de fin atteinte)
it Ospiti attesi SPENTO (ora di fine raggiunta)
rm Giasts spetgads DEACTIVÀ (temp da fin cuntanschì)
= Guests expected {a} ({b}){c}
de Gäste erwartet {a} ({b}){c}
fr Invités attendus {a} ({b}){c}
it Ospiti attesi {a} ({b}){c}
rm Giasts spetgads {a} ({b}){c}
= Guests expected: a guest is coming ({a}) - no alarm
de Gäste erwartet: ein Gast kommt ({a}) – kein Alarm
fr Invités attendus : un invité arrive ({a}) – pas d'alarme
it Ospiti attesi: arriva un ospite ({a}) – nessun allarme
rm Giasts spetgads: in giast vegn ({a}) – nagin alarm
= Guests expected: push {0}
de Gäste erwartet: Push {0}
fr Invités attendus : push {0}
it Ospiti attesi: push {0}
rm Giasts spetgads: push {0}
= Guests expected: target «{0}» at {1} / {2} m
de Gäste erwartet: Ziel «{0}» bei {1} / {2} m
fr Invités attendus : cible «{0}» à {1} / {2} m
it Ospiti attesi: meta «{0}» a {1} / {2} m
rm Giasts spetgads: mira «{0}» tar {1} / {2} m
= Guide light {a}
de Führungs-Licht {a}
fr Lumière guide {a}
it Luce guida {a}
rm Glisch da guidar {a}
= Guide light: ends ({a})
de Führungs-Licht: beendet ({a})
fr Lumière guide : fin ({a})
it Luce guida: finita ({a})
rm Glisch da guidar: terminada ({a})
= Guide light: guest ({0}) - the light goes ahead{a}
de Führungs-Licht: Gast ({0}) – das Licht geht voraus{a}
fr Lumière guide : invité ({0}) – la lumière le précède{a}
it Luce guida: ospite ({0}) – la luce va avanti{a}
rm Glisch da guidar: giast ({0}) – la glisch va ordavant{a}
= Guide light: the guest is back at the target
de Führungs-Licht: der Gast ist wieder am Ziel
fr Lumière guide : l'invité est de retour à la cible
it Luce guida: l'ospite è di nuovo alla meta
rm Glisch da guidar: il giast è puspè a la mira
= Guide light: the guest leaves the target - the light guides again
de Führungs-Licht: der Gast verlässt das Ziel – das Licht führt wieder
fr Lumière guide : l'invité quitte la cible – la lumière guide de nouveau
it Luce guida: l'ospite lascia la meta – la luce guida di nuovo
rm Glisch da guidar: il giast banduna la mira – la glisch maina puspè
= Guide light: the guest reached the target - the light fades out
de Führungs-Licht: der Gast ist am Ziel – das Licht geht langsam aus
fr Lumière guide : l'invité est arrivé – la lumière s'éteint doucement
it Luce guida: l'ospite è arrivato – la luce si spegne lentamente
rm Glisch da guidar: il giast è a la mira – la glisch va plaun a fin
= Guide light: {0}: {1}
de Führungs-Licht: {0}: {1}
fr Lumière guide : {0} : {1}
it Luce guida: {0}: {1}
rm Glisch da guidar: {0}: {1}
= Handover: person from {a} to {b}
de Übergabe: Person von {a} zu {b}
fr Passage : personne de {a} à {b}
it Passaggio: persona da {a} a {b}
rm Surdada: persuna da {a} a {b}
= Hardware check: {0} ok, {1} failed - {2}
de Hardware-Prüfung: {0} in Ordnung, {1} fehlgeschlagen – {2}
fr Contrôle du matériel : {0} ok, {1} en échec – {2}
it Controllo hardware: {0} ok, {1} non riusciti – {2}
rm Controlla da la hardware: {0} en urden, {1} betg reussids – {2}
= Health: {0} - {a}
de Zustand: {0} – {a}
fr État : {0} – {a}
it Stato: {0} – {a}
rm Stadi: {0} – {a}
= Height data not installed: {a}
de Höhendaten nicht installiert: {a}
fr Données d'altitude non installées : {a}
it Dati altimetrici non installati: {a}
rm Datas d'autezza betg installadas: {a}
= Height data of Switzerland deleted
de Höhendaten der Schweiz gelöscht
fr Données d'altitude de la Suisse supprimées
it Dati altimetrici della Svizzera eliminati
rm Datas d'autezza da la Svizra stizzadas
= Height data of Switzerland installed ({0}, {1} MB)
de Höhendaten der Schweiz installiert ({0}, {1} MB)
fr Données d'altitude de la Suisse installées ({0}, {1} Mo)
it Dati altimetrici della Svizzera installati ({0}, {1} MB)
rm Datas d'autezza da la Svizra installadas ({0}, {1} MB)
= Holiday over: {0} recording(s) deleted, {1} kept{a} ({b})
de Ferien vorbei: {0} Aufnahme(n) gelöscht, {1} behalten{a} ({b})
fr Vacances finies : {0} enregistrement(s) supprimé(s), {1} gardé(s){a} ({b})
it Vacanze finite: {0} registrazione/i eliminata/e, {1} tenute{a} ({b})
rm Vacanzas passadas: {0} registraziun(s) stizzada(s), {1} tegnidas{a} ({b})
= Holiday over: {0} recording(s) deleted, {1} kept{a}{b} ({c})
de Ferien vorbei: {0} Aufnahme(n) gelöscht, {1} behalten{a}{b} ({c})
fr Vacances finies : {0} enregistrement(s) supprimé(s), {1} gardé(s){a}{b} ({c})
it Vacanze finite: {0} registrazione/i eliminata/e, {1} tenute{a}{b} ({c})
rm Vacanzas passadas: {0} registraziun(s) stizzada(s), {1} tegnidas{a}{b} ({c})
= Homepage (host): choice of the folder undone - searching again
de Homepage (Webspace): Wahl des Ordners aufgehoben – sucht neu
fr Site web (hébergeur) : choix du dossier annulé – nouvelle recherche
it Homepage (host): scelta della cartella annullata – cerco di nuovo
rm Homepage (host): tscherna da l'ordinatur annullada – tschertga danovamain
= Homepage (host): delete own older MoveEye files {a}
de Homepage (Webspace): eigene ältere MoveEye-Dateien löschen {a}
fr Site web (hébergeur) : supprimer ses anciens fichiers MoveEye {a}
it Homepage (host): eliminare i propri vecchi file MoveEye {a}
rm Homepage (host): stizzar atgnas datotecas MoveEye veglias {a}
= Homepage (host): error {0}
de Homepage (Webspace): Fehler {0}
fr Site web (hébergeur) : erreur {0}
it Homepage (host): errore {0}
rm Homepage (host): errur {0}
= Homepage (host): folder chosen by the administrator: {0}
de Homepage (Webspace): Ordner vom Administrator gewählt: {0}
fr Site web (hébergeur) : dossier choisi par l'administrateur : {0}
it Homepage (host): cartella scelta dall'amministratore: {0}
rm Homepage (host): ordinatur tschernì da l'administratur: {0}
= Homepage (host): folder found automatically: {0}
de Homepage (Webspace): Ordner automatisch gefunden: {0}
fr Site web (hébergeur) : dossier trouvé automatiquement : {0}
it Homepage (host): cartella trovata automaticamente: {0}
rm Homepage (host): ordinatur chattà automaticamain: {0}
= Homepage (host): search {0}
de Homepage (Webspace): Suche {0}
fr Site web (hébergeur) : recherche {0}
it Homepage (host): ricerca {0}
rm Homepage (host): tschertga {0}
= Homepage (host): the folder found automatically is no longer valid - searching again
de Homepage (Webspace): der automatisch gefundene Ordner gilt nicht mehr – sucht neu
fr Site web (hébergeur) : le dossier trouvé automatiquement n'est plus valable – nouvelle recherche
it Homepage (host): la cartella trovata automaticamente non vale più – cerco di nuovo
rm Homepage (host): l'ordinatur chattà automaticamain na vala betg pli – tschertga danovamain
= Homepage (host): web space full - message sent to the owner
de Homepage (Webspace): Speicherplatz voll – Nachricht an den Besitzer gesendet
fr Site web (hébergeur) : espace web plein – message envoyé au propriétaire
it Homepage (host): spazio web pieno – messaggio inviato al proprietario
rm Homepage (host): spazi web plain – messadi tramess al possessur
= Homepage (host): {0}
de Homepage (Webspace): {0}
fr Site web (hébergeur) : {0}
it Homepage (host): {0}
rm Homepage (host): {0}
= Homepage (host): {0} {1} written{a}
de Homepage (Webspace): {0} {1} geschrieben{a}
fr Site web (hébergeur) : {0} {1} écrit{a}
it Homepage (host): {0} {1} scritto{a}
rm Homepage (host): {0} {1} scrit{a}
= Homepage: address changed, upload key deleted
de Homepage: Adresse geändert, Schlüssel zum Hochladen gelöscht
fr Site web : adresse modifiée, clé d'envoi supprimée
it Homepage: indirizzo cambiato, chiave di caricamento eliminata
rm Homepage: adressa midada, clav per chargiar si stizzada
= Homepage: automatic comparison: {0}
de Homepage: automatischer Abgleich: {0}
fr Site web : comparaison automatique : {0}
it Homepage: confronto automatico: {0}
rm Homepage: cumparegliaziun automatica: {0}
= Homepage: error {0}
de Homepage: Fehler {0}
fr Site web : erreur {0}
it Homepage: errore {0}
rm Homepage: errur {0}
= Homepage: own pictures on the visitor page {a}
de Homepage: eigene Bilder auf der Besucherseite {a}
fr Site web : propres images sur la page visiteurs {a}
it Homepage: immagini proprie sulla pagina visitatori {a}
rm Homepage: agens maletgs sin la pagina per visitaders {a}
= Homepage: public address {a}
de Homepage: öffentliche Adresse {a}
fr Site web : adresse publique {a}
it Homepage: indirizzo pubblico {a}
rm Homepage: adressa publica {a}
= Homepage: upload key deleted
de Homepage: Schlüssel zum Hochladen gelöscht
fr Site web : clé d'envoi supprimée
it Homepage: chiave di caricamento eliminata
rm Homepage: clav per chargiar si stizzada
= Homepage: upload key set
de Homepage: Schlüssel zum Hochladen gesetzt
fr Site web : clé d'envoi définie
it Homepage: chiave di caricamento impostata
rm Homepage: clav per chargiar si messa
= Homepage: {0} files uploaded, {1} unchanged, {2} deleted{a}
de Homepage: {0} Dateien hochgeladen, {1} unverändert, {2} gelöscht{a}
fr Site web : {0} fichiers téléversés, {1} inchangés, {2} supprimés{a}
it Homepage: {0} file caricati, {1} invariati, {2} eliminati{a}
rm Homepage: {0} datotecas chargiadas si, {1} betg midadas, {2} stizzadas{a}
= Homepage: {0} public addresses checked, {1} with problems
de Homepage: {0} öffentliche Adressen geprüft, {1} mit Problemen
fr Site web : {0} adresses publiques contrôlées, {1} avec des problèmes
it Homepage: {0} indirizzi pubblici controllati, {1} con problemi
rm Homepage: {0} adressas publicas controlladas, {1} cun problems
= Homepage: {a} ({0} {1})
de Homepage: {a} ({0} {1})
fr Site web : {a} ({0} {1})
it Homepage: {a} ({0} {1})
rm Homepage: {a} ({0} {1})
= Homepage: {a}{b}
de Homepage: {a}{b}
fr Site web : {a}{b}
it Homepage: {a}{b}
rm Homepage: {a}{b}
= Horror mode: message list failed: {0}
de Grusel-Modus: Nachrichten-Liste fehlgeschlagen: {0}
fr Mode horreur : échec de la liste des messages : {0}
it Modalità horror: lista dei messaggi non riuscita: {0}
rm Modus da snavur: glista dals messadis betg reussida: {0}
= Horror mode: recording {0} (night {1}) put into the message list
de Grusel-Modus: Aufnahme {0} (Nacht {1}) in die Nachrichten-Liste gelegt
fr Mode horreur : enregistrement {0} (nuit {1}) mis dans la liste des messages
it Modalità horror: registrazione {0} (notte {1}) messa nella lista dei messaggi
rm Modus da snavur: registraziun {0} (notg {1}) messa en la glista dals messadis
= Host mode: /simtun not available: {0}
de Webspace-Modus: /simtun nicht verfügbar: {0}
fr Mode hébergeur : /simtun indisponible : {0}
it Modalità host: /simtun non disponibile: {0}
rm Modus da host: /simtun betg disponibel: {0}
= Host mode: lab feedback not available: {0}
de Webspace-Modus: Rückmeldung aus dem Labor nicht verfügbar: {0}
fr Mode hébergeur : retour du labo indisponible : {0}
it Modalità host: feedback del laboratorio non disponibile: {0}
rm Modus da host: resun dal labor betg disponibel: {0}
= Host mode: refused {0}
de Webspace-Modus: {0} abgelehnt
fr Mode hébergeur : {0} refusé
it Modalità host: {0} rifiutato
rm Modus da host: {0} refusà
= Host mode: the door for the web simulator (127.0.0.1:{0}) could not open: {1}
de Webspace-Modus: der Zugang für den Web-Simulator (127.0.0.1:{0}) liess sich nicht öffnen: {1}
fr Mode hébergeur : l'accès du simulateur web (127.0.0.1:{0}) n'a pas pu s'ouvrir : {1}
it Modalità host: l'accesso per il simulatore web (127.0.0.1:{0}) non si è aperto: {1}
rm Modus da host: l'access per il simulatur web (127.0.0.1:{0}) na sa lascha betg avrir: {1}
= Host mode: {0} old file(s) of the continuous recording / time-lapse deleted, now {1} of {2} MB
de Webspace-Modus: {0} alte Datei(en) der Daueraufnahme / des Zeitraffers gelöscht, jetzt {1} von {2} MB
fr Mode hébergeur : {0} ancien(s) fichier(s) de l'enregistrement continu / timelapse supprimé(s), maintenant {1} sur {2} Mo
it Modalità host: {0} file vecchio/i della registrazione continua / timelapse eliminato/i, ora {1} di {2} MB
rm Modus da host: {0} datoteca(s) veglia(s) da la registraziun cuntinuada / dal timelapse stizzada(s), ussa {1} da {2} MB
= https over Tailscale {a}
de https über Tailscale {a}
fr https via Tailscale {a}
it https tramite Tailscale {a}
rm https sur Tailscale {a}
= HTTPS requested but no certificate available - web page NOT started
de HTTPS verlangt, aber kein Zertifikat vorhanden – Webseite NICHT gestartet
fr HTTPS demandé mais pas de certificat – page web NON démarrée
it HTTPS richiesto ma nessun certificato – pagina web NON avviata
rm HTTPS dumandà, ma nagin certificat – pagina web BETG partida
= Improve detection: done - {a}{b}
de Erkennung verbessern: fertig – {a}{b}
fr Améliorer la détection : terminé – {a}{b}
it Migliorare il rilevamento: finito – {a}{b}
rm Meglierar la renconuschientscha: terminà – {a}{b}
= Improve detection: started ({a})
de Erkennung verbessern: gestartet ({a})
fr Améliorer la détection : démarré ({a})
it Migliorare il rilevamento: avviato ({a})
rm Meglierar la renconuschientscha: partì ({a})
= Improve detection: {0} {a}
de Erkennung verbessern: {0} {a}
fr Améliorer la détection : {0} {a}
it Migliorare il rilevamento: {0} {a}
rm Meglierar la renconuschientscha: {0} {a}
= Improve detection: {0}: {1}
de Erkennung verbessern: {0}: {1}
fr Améliorer la détection : {0} : {1}
it Migliorare il rilevamento: {0}: {1}
rm Meglierar la renconuschientscha: {0}: {1}
= Info message not sent to the phone (simulation: only alarms, switch «In the simulator: info messages to the phone»)
de Info-Nachricht nicht ans Handy gesendet (Simulation: nur Alarme, Schalter «Im Simulator: Info-Nachrichten aufs Handy»)
fr Message d'info non envoyé au téléphone (simulation : seulement les alarmes, interrupteur «Dans le simulateur : messages d'info sur le téléphone»)
it Messaggio informativo non inviato al telefono (simulazione: solo allarmi, interruttore «Nel simulatore: messaggi informativi al telefono»)
rm Messadi d'infurmaziun betg tramess al telefonin (simulaziun: mo alarms, interruptur «En il simulatur: messadis d'infurmaziun sin il telefonin»)
= Infrared light: «Auto» now means «at night when something moves» (before: the whole night). The lamps may be on for at most 5 min at a time. «The whole night» can still be chosen under Lights.
de Infrarot-Licht: «Auto» heisst jetzt «nachts, wenn sich etwas bewegt» (vorher: die ganze Nacht). Die Lampen sind höchstens 5 Min. am Stück an. «Die ganze Nacht» lässt sich unter Licht weiterhin wählen.
fr Lumière infrarouge : «Auto» veut maintenant dire «la nuit quand quelque chose bouge» (avant : toute la nuit). Les lampes restent allumées 5 min au plus. «Toute la nuit» reste possible sous Lumières.
it Luce infrarossa: «Auto» ora significa «di notte quando qualcosa si muove» (prima: tutta la notte). Le lampade restano accese al massimo 5 min di fila. «Tutta la notte» si può ancora scegliere in Luci.
rm Glisch infracotschna: «Auto» munta ussa «la notg, sch'insatge sa mova» (avant: l'entira notg). Las lampas èn activas maximalmain 5 min a la giada. «L'entira notg» sa lascha anc adina tscherner sut Glisch.
= Internet not reachable (push messages cannot be sent)
de Internet nicht erreichbar (Push-Nachrichten können nicht gesendet werden)
fr Internet injoignable (les messages push ne peuvent pas partir)
it Internet non raggiungibile (i messaggi push non possono partire)
rm Internet betg cuntanschibel (messadis push na pon betg vegnir tramess)
= Internet reachable again
de Internet wieder erreichbar
fr Internet de nouveau joignable
it Internet di nuovo raggiungibile
rm Internet puspè cuntanschibel
= Internet test: {a}
de Internet-Test: {a}
fr Test Internet : {a}
it Test Internet: {a}
rm Test d'internet: {a}
= KI-Hilfe of the guards at MoveEye: {a}{b}
de KI-Hilfe der Wächter bei MoveEye: {a}{b}
fr Aide IA des gardiens dans MoveEye : {a}{b}
it Aiuto IA dei guardiani in MoveEye: {a}{b}
rm Agid dad IA dals guardians en MoveEye: {a}{b}
= KI-Hilfe: {0}
de KI-Hilfe: {0}
fr Aide IA : {0}
it Aiuto IA: {0}
rm Agid dad IA: {0}
= Launcher «MoveEye Sim (intern)» added: {0}
de Starter «MoveEye Sim (intern)» hinzugefügt: {0}
fr Lanceur «MoveEye Sim (interne)» ajouté : {0}
it Avviatore «MoveEye Sim (interno)» aggiunto: {0}
rm Starter «MoveEye Sim (intern)» agiuntà: {0}
= Learning pictures checked: {0} checked, {1} kept, {2} moved to «doubtful»
de Lernbilder geprüft: {0} geprüft, {1} behalten, {2} nach «zweifelhaft» verschoben
fr Images d'apprentissage contrôlées : {0} vérifiées, {1} gardées, {2} déplacées vers «douteux»
it Immagini di apprendimento controllate: {0} verificate, {1} tenute, {2} spostate in «dubbio»
rm Maletgs d'emprender controllads: {0} controllads, {1} tegnids, {2} spustads a «dubius»
= Lens fogged or dirty? Sharpness {0} % of normal for 15 minutes
de Linse beschlagen oder schmutzig? Schärfe seit 15 Minuten nur {0} % vom Normalen
fr Objectif embué ou sale ? Netteté à {0} % de la normale depuis 15 minutes
it Obiettivo appannato o sporco? Nitidezza al {0} % del normale da 15 minuti
rm Lentiglia appannada u tschuffa? Precisiun mo {0} % dal normal dapi 15 minutas
= Lens: the picture is clear again
de Linse: das Bild ist wieder klar
fr Objectif : l'image est de nouveau nette
it Obiettivo: l'immagine è di nuovo nitida
rm Lentiglia: il maletg è puspè cler
= Light error (channel {0}): {1}
de Licht-Fehler (Kanal {0}): {1}
fr Erreur de lumière (canal {0}) : {1}
it Errore luce (canale {0}): {1}
rm Errur da la glisch (chanal {0}): {1}
= Light error: {0}
de Licht-Fehler: {0}
fr Erreur de lumière : {0}
it Errore luce: {0}
rm Errur da la glisch: {0}
= Light of the whole picture changed - new background
de Licht im ganzen Bild hat sich geändert – neuer Hintergrund
fr La lumière de toute l'image a changé – nouveau fond
it La luce di tutta l'immagine è cambiata – nuovo sfondo
rm Glisch da l'entir maletg midada – nov fund
= Location from the phone: {0}, {1}
de Standort vom Handy: {0}, {1}
fr Position du téléphone : {0}, {1}
it Posizione dal telefono: {0}, {1}
rm Lieu dal telefonin: {0}, {1}
= Location set in the setup guide: {0}, {1}
de Standort in der Einrichtungs-Führung gesetzt: {0}, {1}
fr Position réglée dans le guide de configuration : {0}, {1}
it Posizione impostata nella guida: {0}, {1}
rm Lieu mess en il guid d'endrizzar: {0}, {1}
= Log «who changed what» (login): {0}: {1}
de Protokoll «wer hat was geändert» (Anmeldung): {0}: {1}
fr Journal «qui a changé quoi» (connexion) : {0} : {1}
it Registro «chi ha cambiato cosa» (accesso): {0}: {1}
rm Protocol «tgi ha midà tge» (annunzia): {0}: {1}
= Log «who changed what»: {0}: {1}
de Protokoll «wer hat was geändert»: {0}: {1}
fr Journal «qui a changé quoi» : {0} : {1}
it Registro «chi ha cambiato cosa»: {0}: {1}
rm Protocol «tgi ha midà tge»: {0}: {1}
= Login blocked for 5 minutes after 8 wrong app keys from {a}
de Anmeldung für 5 Minuten gesperrt nach 8 falschen App-Schlüsseln von {a}
fr Connexion bloquée 5 minutes après 8 mauvaises clés d'app de {a}
it Accesso bloccato per 5 minuti dopo 8 chiavi app errate da {a}
rm Annunzia bloccada per 5 minutas suenter 8 faussas clavs d'app da {a}
= Login blocked for 5 minutes after 8 wrong passwords from {a}
de Anmeldung für 5 Minuten gesperrt nach 8 falschen Passwörtern von {a}
fr Connexion bloquée 5 minutes après 8 mauvais mots de passe de {a}
it Accesso bloccato per 5 minuti dopo 8 password errate da {a}
rm Annunzia bloccada per 5 minutas suenter 8 fauss pleds-clav da {a}
= Login over unencrypted http from {0} refused - only over the secure page {1}
de Anmeldung über unverschlüsseltes http von {0} abgelehnt – nur über die sichere Seite {1}
fr Connexion en http non chiffré depuis {0} refusée – seulement par la page sécurisée {1}
it Accesso con http non cifrato da {0} rifiutato – solo tramite la pagina sicura {1}
rm Annunzia cun http betg criptà da {0} refusada – mo sur la pagina segira {1}
= Login: {0} ({1})
de Anmeldung: {0} ({1})
fr Connexion : {0} ({1})
it Accesso: {0} ({1})
rm Annunzia: {0} ({1})
= Loudspeaker (simulator only, test inbox): {a} for {0} s ({b})
de Lautsprecher (nur Simulator, Test-Postfach): {a} für {0} s ({b})
fr Haut-parleur (simulateur seulement, boîte de test) : {a} pendant {0} s ({b})
it Altoparlante (solo simulatore, casella di prova): {a} per {0} s ({b})
rm Autpledader (mo simulatur, chascha da test): {a} per {0} s ({b})
= Loudspeaker: {a}
de Lautsprecher: {a}
fr Haut-parleur : {a}
it Altoparlante: {a}
rm Autpledader: {a}
= Loudspeaker: {a} for {0} s ({b})
de Lautsprecher: {a} für {0} s ({b})
fr Haut-parleur : {a} pendant {0} s ({b})
it Altoparlante: {a} per {0} s ({b})
rm Autpledader: {a} per {0} s ({b})
= Low-light mode {a} (brightness {0})
de Dunkel-Modus {a} (Helligkeit {0})
fr Mode faible lumière {a} (luminosité {0})
it Modalità poca luce {a} (luminosità {0})
rm Modus da pauca glisch {a} (clerezza {0})
= Magnifier: no sharp still from the camera ({0}) - the live frame is used
de Lupe: kein scharfes Standbild von der Kamera ({0}) – das Live-Bild wird benutzt
fr Loupe : pas d'image nette de la caméra ({0}) – l'image en direct est utilisée
it Lente: nessuna immagine nitida dalla camera ({0}) – uso l'immagine live
rm Lupa: nagin maletg precis da la camera ({0}) – il maletg live vegn duvrà
= Mains power back - battery {0} %
de Netzstrom wieder da – Akku {0} %
fr Courant revenu – batterie {0} %
it Corrente tornata – batteria {0} %
rm Current puspè qua – accu {0} %
= Manual control - tracking paused
de Steuerung von Hand – Verfolgen pausiert
fr Commande manuelle – suivi en pause
it Comando manuale – inseguimento in pausa
rm Cumond a maun – suandar en pausa
= Manual recording started (10 s, button)
de Aufnahme von Hand gestartet (10 s, Taste)
fr Enregistrement manuel démarré (10 s, touche)
it Registrazione manuale avviata (10 s, tasto)
rm Registraziun a maun partida (10 s, tasta)
= Manual recording started (max. 10 min)
de Aufnahme von Hand gestartet (höchstens 10 Min.)
fr Enregistrement manuel démarré (max. 10 min)
it Registrazione manuale avviata (max. 10 min)
rm Registraziun a maun partida (max. 10 min)
= Manual recording stopped
de Aufnahme von Hand beendet
fr Enregistrement manuel arrêté
it Registrazione manuale fermata
rm Registraziun a maun terminada
= Manual: {a}
de Von Hand: {a}
fr Manuel : {a}
it Manuale: {a}
rm A maun: {a}
= Marker card ignored: only when the protection is off
de Markier-Karte ignoriert: nur bei Schutz Aus
fr Carte de repérage ignorée : seulement si la protection est arrêtée
it Carta di marcatura ignorata: solo con protezione spenta
rm Carta da marcar ignorada: mo cun protecziun deactivada
= Marker card «{0}» deleted ({a})
de Markier-Karte «{0}» gelöscht ({a})
fr Carte de repérage «{0}» supprimée ({a})
it Carta di marcatura «{0}» eliminata ({a})
rm Carta da marcar «{0}» stizzada ({a})
= Marker card «{0}» lost - the head stays
de Markier-Karte «{0}» verloren – der Kopf bleibt
fr Carte de repérage «{0}» perdue – la tête reste
it Carta di marcatura «{0}» persa – la testa resta ferma
rm Carta da marcar «{0}» persa – il chau resta
= Marker card «{0}» seen - the head follows (patrol / following of persons paused)
de Markier-Karte «{0}» gesehen – der Kopf folgt (Patrouille / Folgen von Personen pausiert)
fr Carte de repérage «{0}» vue – la tête suit (patrouille / suivi des personnes en pause)
it Carta di marcatura «{0}» vista – la testa segue (pattuglia / inseguimento persone in pausa)
rm Carta da marcar «{0}» vesida – il chau suonda (patruglia / suandar persunas en pausa)
= Marker card «{0}»: QR code confirmed
de Markier-Karte «{0}»: QR-Code bestätigt
fr Carte de repérage «{0}» : code QR confirmé
it Carta di marcatura «{0}»: codice QR confermato
rm Carta da marcar «{0}»: code QR confermà
= Marker card «{0}»: session ended ({a}) - {1} points
de Markier-Karte «{0}»: Sitzung beendet ({a}) – {1} Punkte
fr Carte de repérage «{0}» : session terminée ({a}) – {1} points
it Carta di marcatura «{0}»: sessione finita ({a}) – {1} punti
rm Carta da marcar «{0}»: sesida terminada ({a}) – {1} puncts
= Marker card «{a}» made (marker {0}, {b})
de Markier-Karte «{a}» erstellt (Marker {0}, {b})
fr Carte de repérage «{a}» créée (marqueur {0}, {b})
it Carta di marcatura «{a}» creata (marker {0}, {b})
rm Carta da marcar «{a}» creada (marcader {0}, {b})
= Marker card: point not saved ({a})
de Markier-Karte: Punkt nicht gespeichert ({a})
fr Carte de repérage : point non enregistré ({a})
it Carta di marcatura: punto non salvato ({a})
rm Carta da marcar: punct betg memorisà ({a})
= Marker card: {0}
de Markier-Karte: {0}
fr Carte de repérage : {0}
it Carta di marcatura: {0}
rm Carta da marcar: {0}
= Marker card: {0}: {1}
de Markier-Karte: {0}: {1}
fr Carte de repérage : {0} : {1}
it Carta di marcatura: {0}: {1}
rm Carta da marcar: {0}: {1}
= Marker card: «{0}» saved (pan {1} % / tilt {2} %, about {3} m)
de Markier-Karte: «{0}» gespeichert (Schwenk {1} % / Neigung {2} %, etwa {3} m)
fr Carte de repérage : «{0}» enregistré (pan {1} % / tilt {2} %, environ {3} m)
it Carta di marcatura: «{0}» salvato (pan {1} % / tilt {2} %, circa {3} m)
rm Carta da marcar: «{0}» memorisà (pan {1} % / tilt {2} %, var {3} m)
= Mehrton: {0}: {1}
de Mehrton: {0}: {1}
fr Multiton : {0} : {1}
it Multitono: {0}: {1}
rm Plirs tuns: {0}: {1}
= Memory card almost full: {0} MB free
de Speicherkarte fast voll: noch {0} MB frei
fr Carte mémoire presque pleine : {0} Mo libres
it Scheda di memoria quasi piena: {0} MB liberi
rm Carta da memoria bunamain plaina: {0} MB libers
= Memory card test: write {0} MB/s, read {1} MB/s, errors {2}
de Speicherkarten-Test: schreiben {0} MB/s, lesen {1} MB/s, Fehler {2}
fr Test de la carte mémoire : écriture {0} Mo/s, lecture {1} Mo/s, erreurs {2}
it Test scheda di memoria: scrittura {0} MB/s, lettura {1} MB/s, errori {2}
rm Test da la carta da memoria: scriver {0} MB/s, leger {1} MB/s, errurs {2}
= Memory card: {a} file system / read error(s) found{b}
de Speicherkarte: {a} Lese-/Dateifehler gefunden{b}
fr Carte mémoire : {a} erreur(s) de lecture / système de fichiers trouvée(s){b}
it Scheda di memoria: {a} errore/i di lettura / file system trovato/i{b}
rm Carta da memoria: {a} errur(s) da leger / datotecas chattada(s){b}
= Message list cleared
de Nachrichten-Liste geleert
fr Liste des messages vidée
it Lista dei messaggi svuotata
rm Glista dals messadis svidada
= Message list: {0}
de Nachrichten-Liste: {0}
fr Liste des messages : {0}
it Lista dei messaggi: {0}
rm Glista dals messadis: {0}
= Microphone off
de Mikrofon aus
fr Micro désactivé
it Microfono spento
rm Microfon deactivà
= Microphone: {a}
de Mikrofon: {a}
fr Micro : {a}
it Microfono: {a}
rm Microfon: {a}
= mode check: {0}
de Modus-Prüfung: {0}
fr Contrôle du mode : {0}
it Controllo modalità: {0}
rm Controlla dal modus: {0}
= Mode off ({a}): own settings again
de Modus aus ({a}): wieder eigene Einstellungen
fr Mode désactivé ({a}) : de nouveau tes propres réglages
it Modalità spenta ({a}): di nuovo le proprie impostazioni
rm Modus deactivà ({a}): puspè ils agens parameters
= Mode «{0}» on ({a})
de Modus «{0}» ein ({a})
fr Mode «{0}» activé ({a})
it Modalità «{0}» attiva ({a})
rm Modus «{0}» activà ({a})
= Morse by sound: {0}: {1}
de Morse mit Ton: {0}: {1}
fr Morse par le son : {0} : {1}
it Morse via suono: {0}: {1}
rm Morse cun tun: {0}: {1}
= Morse mode longer ({a}): until {0}
de Morse-Modus verlängert ({a}): bis {0}
fr Mode morse prolongé ({a}) : jusqu'à {0}
it Modalità morse prolungata ({a}): fino alle {0}
rm Modus da morse prolungà ({a}): fin las {0}
= Morse mode off ({a}{b}) - the protection is as before: {0}
de Morse-Modus aus ({a}{b}) – der Schutz ist wie vorher: {0}
fr Mode morse désactivé ({a}{b}) – la protection est comme avant : {0}
it Modalità morse spenta ({a}{b}) – la protezione è come prima: {0}
rm Modus da morse deactivà ({a}{b}) – la protecziun è sco avant: {0}
= Morse mode on ({a}) for {0} min - the protection is PAUSED until {1} (was: {2})
de Morse-Modus an ({a}) für {0} Min. – der Schutz ist PAUSIERT bis {1} (vorher: {2})
fr Mode morse activé ({a}) pour {0} min – la protection est EN PAUSE jusqu'à {1} (avant : {2})
it Modalità morse attiva ({a}) per {0} min – la protezione è IN PAUSA fino alle {1} (prima: {2})
rm Modus da morse activà ({a}) per {0} min – la protecziun è EN PAUSA fin las {1} (avant: {2})
= Morse protocol: key deleted
de Morse-Protokoll: Schlüssel gelöscht
fr Protocole morse : clé supprimée
it Protocollo morse: chiave eliminata
rm Protocol da morse: clav stizzada
= Morse protocol: key set
de Morse-Protokoll: Schlüssel gesetzt
fr Protocole morse : clé définie
it Protocollo morse: chiave impostata
rm Protocol da morse: clav messa
= Morse protocol: {0}: {1}
de Morse-Protokoll: {0}: {1}
fr Protocole morse : {0} : {1}
it Protocollo morse: {0}: {1}
rm Protocol da morse: {0}: {1}
= Morse read from an audio file ({0}, {1} WPM): «{a}»
de Morse aus einer Tondatei gelesen ({0}, {1} WPM): «{a}»
fr Morse lu dans un fichier audio ({0}, {1} WPM) : «{a}»
it Morse letto da un file audio ({0}, {1} WPM): «{a}»
rm Morse legì or d'ina datoteca da tun ({0}, {1} WPM): «{a}»
= Morse reader: {0}: {1}
de Morse-Leser: {0}: {1}
fr Lecteur morse : {0} : {1}
it Lettore morse: {0}: {1}
rm Lectur da morse: {0}: {1}
= Morse received ({a}, {0} WPM): «{b}»
de Morse empfangen ({a}, {0} WPM): «{b}»
fr Morse reçu ({a}, {0} WPM) : «{b}»
it Morse ricevuto ({a}, {0} WPM): «{b}»
rm Morse retschavì ({a}, {0} WPM): «{b}»
= Morse: light: {0}: {1}
de Morse: Licht: {0}: {1}
fr Morse : lumière : {0} : {1}
it Morse: luce: {0}: {1}
rm Morse: glisch: {0}: {1}
= Morse: output: {0}: {1}
de Morse: Ausgang: {0}: {1}
fr Morse : sortie : {0} : {1}
it Morse: uscita: {0}: {1}
rm Morse: sortida: {0}: {1}
= Morse: picture: {0}
de Morse: Bild: {0}
fr Morse : image : {0}
it Morse: immagine: {0}
rm Morse: maletg: {0}
= Morse: relay: {0}: {1}
de Morse: Relais: {0}: {1}
fr Morse : relais : {0} : {1}
it Morse: relè: {0}: {1}
rm Morse: relais: {0}: {1}
= Morse: sending {0} characters at {1} WPM on {2} ({a})
de Morse: sendet {0} Zeichen mit {1} WPM über {2} ({a})
fr Morse : envoi de {0} caractères à {1} WPM sur {2} ({a})
it Morse: invio di {0} caratteri a {1} WPM su {2} ({a})
rm Morse: trametta {0} segns cun {1} WPM sur {2} ({a})
= Morse: tone: {0}
de Morse: Ton: {0}
fr Morse : son : {0}
it Morse: suono: {0}
rm Morse: tun: {0}
= Morse: transmission {a} - every output is as before
de Morse: Senden {a} – jeder Ausgang ist wie vorher
fr Morse : transmission {a} – chaque sortie est comme avant
it Morse: trasmissione {a} – ogni uscita è come prima
rm Morse: transmissiun {a} – mintga sortida è sco avant
= Motion planner: {0}: {1}
de Bewegungs-Planer: {0}: {1}
fr Planificateur de mouvement : {0} : {1}
it Pianificatore dei movimenti: {0}: {1}
rm Planisader dals moviments: {0}: {1}
= Motion sensor error (restarted): {0}: {1}
de Fehler beim Bewegungssensor (neu gestartet): {0}: {1}
fr Erreur du capteur de mouvement (redémarré) : {0} : {1}
it Errore del sensore di movimento (riavviato): {0}: {1}
rm Errur dal sensur da moviment (reavià): {0}: {1}
= Motion sensor found (I2C 0x68) - alarm when the device is moved
de Bewegungssensor gefunden (I2C 0x68) – Alarm, wenn das Gerät bewegt wird
fr Capteur de mouvement trouvé (I2C 0x68) – alarme si l'appareil est déplacé
it Sensore di movimento trovato (I2C 0x68) – allarme se il dispositivo viene spostato
rm Sensur da moviment chattà (I2C 0x68) – alarm, sch'il apparat vegn movì
= Motion sensor: own drive of the mover - not counted as «device moved»
de Bewegungssensor: eigene Fahrt des Fahrwerks – zählt nicht als «Gerät bewegt»
fr Capteur de mouvement : déplacement du châssis lui-même – ne compte pas comme «appareil déplacé»
it Sensore di movimento: movimento proprio del carrello – non conta come «dispositivo spostato»
rm Sensur da moviment: atgna charrada dal char – na dumbra betg sco «apparat movì»
= MoveEye starter: {a} - started {0}
de MoveEye-Starter: {a} – gestartet {0}
fr Lanceur MoveEye : {a} – démarré {0}
it Avviatore MoveEye: {a} – avviato {0}
rm Starter da MoveEye: {a} – partì {0}
= Movement lost - patrol may resume
de Bewegung verloren – Patrouille darf weitergehen
fr Mouvement perdu – la patrouille peut reprendre
it Movimento perso – la pattuglia può riprendere
rm Moviment pers – la patruglia po cuntinuar
= Mover drives to the alarm
de Fahrwerk fährt zum Alarm
fr Le châssis roule vers l'alarme
it Il carrello va verso l'allarme
rm Il char va tar l'alarm
= Mover error - motors stopped: {0}: {1}
de Fehler beim Fahrwerk – Motoren angehalten: {0}: {1}
fr Erreur du châssis – moteurs arrêtés : {0} : {1}
it Errore del carrello – motori fermati: {0}: {1}
rm Errur dal char – motors fermads: {0}: {1}
= MQTT command: {0} = {1}
de MQTT-Befehl: {0} = {1}
fr Commande MQTT : {0} = {1}
it Comando MQTT: {0} = {1}
rm Cumond MQTT: {0} = {1}
= MQTT connected to {0}:{1}
de MQTT verbunden mit {0}:{1}
fr MQTT connecté à {0}:{1}
it MQTT collegato a {0}:{1}
rm MQTT collià cun {0}:{1}
= MQTT: {a}
de MQTT: {a}
fr MQTT: {a}
it MQTT: {a}
rm MQTT: {a}
= Network automatic paused (switched by hand) - choose the network mode again to resume
de Netz-Automatik pausiert (von Hand geschaltet) – Netz-Modus neu wählen, um weiterzumachen
fr Automatique réseau en pause (commuté à la main) – choisir à nouveau le mode réseau pour reprendre
it Automatica di rete in pausa (cambiato a mano) – riscegliere la modalità di rete per riprendere
rm Automatica da rait en pausa (midà a maun) – tscherner danovamain il modus da rait per cuntinuar
= Network automatic: connected with «{0}»
de Netz-Automatik: verbunden mit «{0}»
fr Automatique réseau : connecté à «{0}»
it Automatica di rete: collegato a «{0}»
rm Automatica da rait: collià cun «{0}»
= Network automatic: no known network - own Wi-Fi on again
de Netz-Automatik: kein bekanntes Netz – eigenes WLAN wieder ein
fr Automatique réseau : aucun réseau connu – propre Wi-Fi réactivé
it Automatica di rete: nessuna rete conosciuta – Wi-Fi proprio di nuovo attivo
rm Automatica da rait: nagina rait enconuschenta – agen Wi-Fi puspè activ
= Network automatic: no known network - switching the own Wi-Fi on
de Netz-Automatik: kein bekanntes Netz – eigenes WLAN wird eingeschaltet
fr Automatique réseau : aucun réseau connu – activation du propre Wi-Fi
it Automatica di rete: nessuna rete conosciuta – attivo il Wi-Fi proprio
rm Automatica da rait: nagina rait enconuschenta – l'agen Wi-Fi vegn activà
= Network automatic: own Wi-Fi off for a moment, looking for known networks
de Netz-Automatik: eigenes WLAN kurz aus, sucht bekannte Netze
fr Automatique réseau : propre Wi-Fi coupé un instant, recherche de réseaux connus
it Automatica di rete: Wi-Fi proprio spento un momento, cerco reti conosciute
rm Automatica da rait: agen Wi-Fi curt deactivà, tschertga raits enconuschentas
= Network camera added: {a} ({0})
de Netzwerk-Kamera hinzugefügt: {a} ({0})
fr Caméra réseau ajoutée : {a} ({0})
it Camera di rete aggiunta: {a} ({0})
rm Camera da rait agiuntada: {a} ({0})
= Network camera removed from every list: {a}
de Netzwerk-Kamera aus allen Listen entfernt: {a}
fr Caméra réseau supprimée de toutes les listes : {a}
it Camera di rete rimossa da tutte le liste: {a}
rm Camera da rait allontanada da tut las glistas: {a}
= Network camera removed: extra camera not stopped ({0})
de Netzwerk-Kamera entfernt: Zusatzkamera nicht gestoppt ({0})
fr Caméra réseau supprimée : caméra supplémentaire non arrêtée ({0})
it Camera di rete rimossa: camera aggiuntiva non fermata ({0})
rm Camera da rait allontanada: camera supplementara betg fermada ({0})
= Network camera removed: {0}
de Netzwerk-Kamera entfernt: {0}
fr Caméra réseau supprimée : {0}
it Camera di rete rimossa: {0}
rm Camera da rait allontanada: {0}
= Network check of the players started
de Netz-Prüfung der Mitspieler gestartet
fr Contrôle réseau des joueurs démarré
it Controllo rete dei giocatori avviato
rm Controlla da la rait dals giugaders partida
= Network mode: {a}
de Netz-Modus: {a}
fr Mode réseau : {a}
it Modalità di rete: {a}
rm Modus da rait: {a}
= New day: yesterday's event log was moved into the archive
de Neuer Tag: das Protokoll von gestern liegt jetzt im Archiv
fr Nouveau jour : le journal d'hier est maintenant dans l'archive
it Nuovo giorno: il registro di ieri è ora nell'archivio
rm Nov di: il protocol dad ier è ussa en l'archiv
= New device in the network: {a}
de Neues Gerät im Netz: {a}
fr Nouvel appareil sur le réseau : {a}
it Nuovo dispositivo in rete: {a}
rm Nov apparat en la rait: {a}
= New version {0} available
de Neue Version {0} verfügbar
fr Nouvelle version {0} disponible
it Nuova versione {0} disponibile
rm Nova versiun {0} disponibla
= Night rehearsal: no person recognised - check the night settings (IR light, night mode)
de Nacht-Generalprobe: keine Person erkannt – Nacht-Einstellungen prüfen (IR-Licht, Nachtmodus)
fr Répétition de nuit : aucune personne reconnue – vérifier les réglages de nuit (lumière IR, mode nuit)
it Prova notturna: nessuna persona riconosciuta – controllare le impostazioni notturne (luce IR, modalità notte)
rm Prova da notg: nagina persuna renconuschida – controllar ils parameters da notg (glisch IR, modus da notg)
= Night report not sent{a}: {b}
de Nachtbericht nicht gesendet{a}: {b}
fr Rapport de nuit non envoyé{a} : {b}
it Rapporto notturno non inviato{a}: {b}
rm Rapport da la notg betg tramess{a}: {b}
= Night report sent{a}: {b}
de Nachtbericht gesendet{a}: {b}
fr Rapport de nuit envoyé{a} : {b}
it Rapporto notturno inviato{a}: {b}
rm Rapport da la notg tramess{a}: {b}
= Night report strip: {0}
de Bildstreifen im Nachtbericht: {0}
fr Bande d'images du rapport de nuit : {0}
it Striscia di immagini del rapporto notturno: {0}
rm Strivla da maletgs dal rapport da la notg: {0}
= Night report: {0}
de Nachtbericht: {0}
fr Rapport de nuit : {0}
it Rapporto notturno: {0}
rm Rapport da la notg: {0}
= Night test run (schedule): {0}
de Nacht-Testlauf (Zeitplan): {0}
fr Test de nuit (programme) : {0}
it Test notturno (pianificazione): {0}
rm Test da notg (plan da temp): {0}
= Night test run finished: {0}
de Nacht-Testlauf fertig: {0}
fr Test de nuit terminé : {0}
it Test notturno finito: {0}
rm Test da notg terminà: {0}
= Night test run started (simulation, protection Full; seed {0}, {1}, {2} → {3})
de Nacht-Testlauf gestartet (Simulation, Schutz Voll; Startzahl {0}, {1}, {2} → {3})
fr Test de nuit démarré (simulation, protection Complète ; graine {0}, {1}, {2} → {3})
it Test notturno avviato (simulazione, protezione Completa; seme {0}, {1}, {2} → {3})
rm Test da notg partì (simulaziun, protecziun Cumplaina; seed {0}, {1}, {2} → {3})
= Night test run was interrupted (restart) - protection put back as before
de Nacht-Testlauf wurde unterbrochen (Neustart) – Schutz wieder wie vorher
fr Test de nuit interrompu (redémarrage) – protection remise comme avant
it Test notturno interrotto (riavvio) – protezione di nuovo come prima
rm Test da notg interrut (restart) – protecziun puspè sco avant
= Night test run: push {0}
de Nacht-Testlauf: Push {0}
fr Test de nuit : push {0}
it Test notturno: push {0}
rm Test da notg: push {0}
= Night test run: restore {0}
de Nacht-Testlauf: zurückstellen {0}
fr Test de nuit : rétablissement {0}
it Test notturno: ripristino {0}
rm Test da notg: restaurar {0}
= Night test run: {0}
de Nacht-Testlauf: {0}
fr Test de nuit : {0}
it Test notturno: {0}
rm Test da notg: {0}
= Night test run: {a}
de Nacht-Testlauf: {a}
fr Test de nuit : {a}
it Test notturno: {a}
rm Test da notg: {a}
= No push ({a}): {0}
de Keine Push-Nachricht ({a}): {0}
fr Pas de push ({a}) : {0}
it Nessun push ({a}): {0}
rm Nagin push ({a}): {0}
= No push message (push pause): {0}
de Keine Push-Nachricht (Push-Pause): {0}
fr Pas de message push (pause push) : {0}
it Nessun messaggio push (pausa push): {0}
rm Nagin messadi push (pausa da push): {0}
= No push message ({a}): {b}
de Keine Push-Nachricht ({a}): {b}
fr Pas de message push ({a}) : {b}
it Nessun messaggio push ({a}): {b}
rm Nagin messadi push ({a}): {b}
= No secure page (openssl missing) - talking from the phone needs https
de Keine sichere Seite (openssl fehlt) – Sprechen vom Handy braucht https
fr Pas de page sécurisée (openssl manque) – parler depuis le téléphone nécessite https
it Nessuna pagina sicura (manca openssl) – per parlare dal telefono serve https
rm Nagina pagina segira (openssl manca) – discurrer dal telefonin dovra https
= No servo hardware ({0}) - simulation mode
de Keine Servo-Hardware ({0}) – nur simuliert
fr Pas de matériel servo ({0}) – mode simulation
it Nessun hardware servo ({0}) – modalità simulazione
rm Nagina hardware da servo ({0}) – modus da simulaziun
= No simulator in use yet - MoveEye takes the one on line {0}
de Noch kein Simulator in Gebrauch – MoveEye nimmt den auf Leitung {0}
fr Aucun simulateur utilisé pour l'instant – MoveEye prend celui de la ligne {0}
it Nessun simulatore ancora in uso – MoveEye prende quello sulla linea {0}
rm Anc nagin simulatur en diever – MoveEye prenda quel sin lingia {0}
= Noise alarm: {a}{b}
de Geräusch-Alarm: {a}{b}
fr Alarme de bruit : {a}{b}
it Allarme rumore: {a}{b}
rm Alarm da canera: {a}{b}
= Noise: no direction known (one microphone, no access in «Platz einrichten») - the head stays
de Geräusch: Richtung unbekannt (ein Mikrofon, kein Zugang in «Platz einrichten») – der Kopf bleibt
fr Bruit : direction inconnue (un seul micro, pas d'accès dans «Platz einrichten») – la tête reste
it Rumore: direzione sconosciuta (un microfono, nessun accesso in «Platz einrichten») – la testa resta ferma
rm Canera: direcziun nunenconuschenta (in microfon, nagin access en «Platz einrichten») – il chau resta
= Noise: {0} dB (background {1} dB) (disarmed - no alarm)
de Geräusch: {0} dB (Hintergrund {1} dB) (Schutz aus – kein Alarm)
fr Bruit : {0} dB (fond {1} dB) (protection désactivée – pas d'alarme)
it Rumore: {0} dB (sottofondo {1} dB) (protezione disattivata – nessun allarme)
rm Canera: {0} dB (fund {1} dB) (protecziun deactivada – nagin alarm)
= Notification failed (attempt {0}{1}/{2}): {a}
de Nachricht fehlgeschlagen (Versuch {0}{1}/{2}): {a}
fr Échec du message (essai {0}{1}/{2}) : {a}
it Messaggio non riuscito (tentativo {0}{1}/{2}): {a}
rm Messadi betg reussì (emprova {0}{1}/{2}): {a}
= Notification not sent - {a} gone (simulator test)
de Nachricht nicht gesendet – {a} weg (Simulator-Test)
fr Message non envoyé – {a} coupé (test du simulateur)
it Messaggio non inviato – {a} assente (test del simulatore)
rm Messadi betg tramess – {a} davent (test dal simulatur)
= Notification sent to {a} (HTTP {0}){b}
de Nachricht gesendet an {a} (HTTP {0}){b}
fr Message envoyé à {a} (HTTP {0}){b}
it Messaggio inviato a {a} (HTTP {0}){b}
rm Messadi tramess a {a} (HTTP {0}){b}
= Objects / profiles: {0}: {1}
de Objekte / Profile: {0}: {1}
fr Objets / profils : {0} : {1}
it Oggetti / profili: {0}: {1}
rm Objects / profils: {0}: {1}
= Offline map not installed: {a}
de Offline-Karte nicht installiert: {a}
fr Carte hors ligne non installée : {a}
it Mappa offline non installata: {a}
rm Charta offline betg installada: {a}
= Offline map of Switzerland deleted
de Offline-Karte der Schweiz gelöscht
fr Carte hors ligne de la Suisse supprimée
it Mappa offline della Svizzera eliminata
rm Charta offline da la Svizra stizzada
= Offline map of Switzerland installed ({0}, {1} MB)
de Offline-Karte der Schweiz installiert ({0}, {1} MB)
fr Carte hors ligne de la Suisse installée ({0}, {1} Mo)
it Mappa offline della Svizzera installata ({0}, {1} MB)
rm Charta offline da la Svizra installada ({0}, {1} MB)
= Offline map: script not added ({0})
de Offline-Karte: Skript nicht eingefügt ({0})
fr Carte hors ligne : script non ajouté ({0})
it Mappa offline: script non aggiunto ({0})
rm Charta offline: script betg agiuntà ({0})
= Old AI data deleted: {0} packs, {1} MB
de Alte KI-Daten gelöscht: {0} Pakete, {1} MB
fr Anciennes données IA supprimées : {0} paquets, {1} Mo
it Vecchi dati IA eliminati: {0} pacchetti, {1} MB
rm Datas veglias dad IA stizzadas: {0} pachets, {1} MB
= Old simulator launcher removed ({a}): {b} -> {0} (the program files stay)
de Alter Simulator-Starter entfernt ({a}): {b} → {0} (die Programmdateien bleiben)
fr Ancien lanceur du simulateur supprimé ({a}) : {b} → {0} (les fichiers du programme restent)
it Vecchio avviatore del simulatore rimosso ({a}): {b} → {0} (i file del programma restano)
rm Vegl starter dal simulatur allontanà ({a}): {b} → {0} (las datotecas dal program restan)
= Old simulator launcher {a} could not be moved: {0}
de Alter Simulator-Starter {a} liess sich nicht verschieben: {0}
fr Ancien lanceur du simulateur {a} impossible à déplacer : {0}
it Vecchio avviatore del simulatore {a} non spostabile: {0}
rm Vegl starter dal simulatur {a} na sa lascha betg spustar: {0}
= Online game over Tailscale Funnel could not be switched on: {0} ({a})
de Online-Spiel über Tailscale Funnel liess sich nicht einschalten: {0} ({a})
fr Impossible d'activer le jeu en ligne par Tailscale Funnel : {0} ({a})
it Gioco online tramite Tailscale Funnel non attivabile: {0} ({a})
rm Gieu online sur Tailscale Funnel na sa lascha betg activar: {0} ({a})
= Online game over Tailscale Funnel: switched off ({a}: {b}){c}
de Online-Spiel über Tailscale Funnel: ausgeschaltet ({a}: {b}){c}
fr Jeu en ligne par Tailscale Funnel : désactivé ({a} : {b}){c}
it Gioco online tramite Tailscale Funnel: spento ({a}: {b}){c}
rm Gieu online sur Tailscale Funnel: deactivà ({a}: {b}){c}
= Online game public over Tailscale Funnel: switched on ({a}, {0} h, {1}/game/…)
de Online-Spiel öffentlich über Tailscale Funnel: eingeschaltet ({a}, {0} h, {1}/game/…)
fr Jeu en ligne public par Tailscale Funnel : activé ({a}, {0} h, {1}/game/…)
it Gioco online pubblico tramite Tailscale Funnel: attivato ({a}, {0} h, {1}/game/…)
rm Gieu online public sur Tailscale Funnel: activà ({a}, {0} h, {1}/game/…)
= Online game: the Tailscale Funnel of the last run (port {0}) was switched off at the start{a}
de Online-Spiel: der Tailscale Funnel vom letzten Lauf (Port {0}) wurde beim Start ausgeschaltet{a}
fr Jeu en ligne : le Tailscale Funnel de la dernière exécution (port {0}) a été désactivé au démarrage{a}
it Gioco online: il Tailscale Funnel dell'ultima esecuzione (porta {0}) è stato spento all'avvio{a}
rm Gieu online: il Tailscale Funnel da l'ultima giada (port {0}) è vegnì deactivà tar il start{a}
= Operator mode OFF - settings unlocked ({a}){b}
de Bedienmodus AUS – Einstellungen wieder frei ({a}){b}
fr Mode opérateur DÉSACTIVÉ – réglages déverrouillés ({a}){b}
it Modalità operatore SPENTA – impostazioni sbloccate ({a}){b}
rm Modus d'operatur DEACTIVÀ – parameters puspè libers ({a}){b}
= Operator mode ON - settings locked, a copy of all {0} settings kept ({a})
de Bedienmodus EIN – Einstellungen gesperrt, Kopie aller {0} Einstellungen behalten ({a})
fr Mode opérateur ACTIVÉ – réglages verrouillés, copie des {0} réglages gardée ({a})
it Modalità operatore ATTIVA – impostazioni bloccate, copia di tutte le {0} impostazioni tenuta ({a})
rm Modus d'operatur ACTIVÀ – parameters bloccads, copia da tut ils {0} parameters tegnida ({a})
= Operator mode: PIN changed ({a})
de Bedienmodus: PIN geändert ({a})
fr Mode opérateur : PIN modifié ({a})
it Modalità operatore: PIN cambiato ({a})
rm Modus d'operatur: PIN midà ({a})
= Operator mode: wrong PIN ({a})
de Bedienmodus: falsche PIN ({a})
fr Mode opérateur : mauvais PIN ({a})
it Modalità operatore: PIN errato ({a})
rm Modus d'operatur: fauss PIN ({a})
= Optimization ({a}): {0}
de Optimierung ({a}): {0}
fr Optimisation ({a}) : {0}
it Ottimizzazione ({a}): {0}
rm Optimaziun ({a}): {0}
= Optimization stopped by an error: {0}: {1}
de Optimierung wegen eines Fehlers angehalten: {0}: {1}
fr Optimisation arrêtée par une erreur : {0} : {1}
it Ottimizzazione fermata da un errore: {0}: {1}
rm Optimaziun fermada pervia d'ina errur: {0}: {1}
= Optimization: settings restored ({a})
de Optimierung: Einstellungen zurückgestellt ({a})
fr Optimisation : réglages rétablis ({a})
it Ottimizzazione: impostazioni ripristinate ({a})
rm Optimaziun: parameters restaurads ({a})
= OSM package deleted ({0})
de OSM-Paket gelöscht ({0})
fr Paquet OSM supprimé ({0})
it Pacchetto OSM eliminato ({0})
rm Pachet OSM stizzà ({0})
= OSM package installed ({0}, {1} MB)
de OSM-Paket installiert ({0}, {1} MB)
fr Paquet OSM installé ({0}, {1} Mo)
it Pacchetto OSM installato ({0}, {1} MB)
rm Pachet OSM installà ({0}, {1} MB)
= OSM package not installed ({0}): {a}
de OSM-Paket nicht installiert ({0}): {a}
fr Paquet OSM non installé ({0}) : {a}
it Pacchetto OSM non installato ({0}): {a}
rm Pachet OSM betg installà ({0}): {a}
= Outbox: {0}
de Ausgang: {0}
fr Boîte d'envoi : {0}
it Uscita: {0}
rm Sortida: {0}
= Overview AI: {0} seen ({1}) - the head looks
de KI der Übersicht: {0} gesehen ({1}) – der Kopf schaut hin
fr IA de la vue d'ensemble : {0} vu ({1}) – la tête regarde
it IA della panoramica: {0} visto ({1}) – la testa guarda
rm IA da la survista: {0} vesì ({1}) – il chau guarda
= Overview AI: {0}: {1}
de KI der Übersicht: {0}: {1}
fr IA de la vue d'ensemble : {0} : {1}
it IA della panoramica: {0}: {1}
rm IA da la survista: {0}: {1}
= Overview calibrated ({a}): it looks {0}° from the middle of the head
de Übersicht eingestellt ({a}): sie schaut {0}° neben der Mitte des Kopfs
fr Vue d'ensemble calibrée ({a}) : elle regarde à {0}° du milieu de la tête
it Panoramica calibrata ({a}): guarda a {0}° dal centro della testa
rm Survista calibrada ({a}): ella guarda {0}° sper il center dal chau
= Overview: calibration not possible - {a}
de Übersicht: Einstellen nicht möglich – {a}
fr Vue d'ensemble : calibrage impossible – {a}
it Panoramica: calibrazione impossibile – {a}
rm Survista: calibrar betg pussaivel – {a}
= Overview: movement outside the trigger zones - only noted
de Übersicht: Bewegung ausserhalb der Auslöse-Zonen – nur notiert
fr Vue d'ensemble : mouvement hors des zones de déclenchement – seulement noté
it Panoramica: movimento fuori dalle zone di attivazione – solo annotato
rm Survista: moviment ordaifer las zonas da declegnida – mo nudà
= Overview: movement without a wanted target - the head stays (light AI)
de Übersicht: Bewegung ohne gesuchtes Ziel – der Kopf bleibt (leichte KI)
fr Vue d'ensemble : mouvement sans cible voulue – la tête reste (IA légère)
it Panoramica: movimento senza bersaglio cercato – la testa resta (IA leggera)
rm Survista: moviment senza mira tschertgada – il chau resta (IA leva)
= Own AI model check: {0}
de Prüfung des eigenen KI-Modells: {0}
fr Contrôle du propre modèle IA : {0}
it Controllo del modello IA proprio: {0}
rm Controlla da l'agen model dad IA: {0}
= Own AI model download failed: {a}
de Herunterladen des eigenen KI-Modells fehlgeschlagen: {a}
fr Échec du téléchargement du propre modèle IA : {a}
it Download del modello IA proprio non riuscito: {a}
rm Chargiar giu l'agen model dad IA betg reussì: {a}
= Own AI model failed ({0}) - the standard model (SSD) runs instead
de Eigenes KI-Modell fehlgeschlagen ({0}) – das Standard-Modell (SSD) läuft
fr Échec du propre modèle IA ({0}) – le modèle standard (SSD) tourne
it Modello IA proprio non riuscito ({0}) – funziona il modello standard (SSD)
rm Agen model dad IA betg reussì ({0}) – il model da standard (SSD) funcziuna
= Own AI model not used ({a}) - the standard model (SSD) runs instead
de Eigenes KI-Modell nicht benutzt ({a}) – das Standard-Modell (SSD) läuft
fr Propre modèle IA non utilisé ({a}) – le modèle standard (SSD) tourne
it Modello IA proprio non usato ({a}) – funziona il modello standard (SSD)
rm Agen model dad IA betg duvrà ({a}) – il model da standard (SSD) funcziuna
= Own AI model {0} downloaded ({1} kB, sha256 ok) and switched on
de Eigenes KI-Modell {0} heruntergeladen ({1} kB, sha256 stimmt) und eingeschaltet
fr Propre modèle IA {0} téléchargé ({1} ko, sha256 ok) et activé
it Modello IA proprio {0} scaricato ({1} kB, sha256 ok) e attivato
rm Agen model dad IA {0} chargià giu ({1} kB, sha256 ok) ed activà
= Own AI model: daily check not possible ({a})
de Eigenes KI-Modell: tägliche Prüfung nicht möglich ({a})
fr Propre modèle IA : contrôle quotidien impossible ({a})
it Modello IA proprio: controllo giornaliero impossibile ({a})
rm Agen model dad IA: controlla da mintgadi betg pussaivla ({a})
= Own AI model: new one not installed ({0})
de Eigenes KI-Modell: neues nicht installiert ({0})
fr Propre modèle IA : le nouveau n'est pas installé ({0})
it Modello IA proprio: quello nuovo non installato ({0})
rm Agen model dad IA: il nov betg installà ({0})
= Own answer for «Bless you!» saved: {a}
de Eigene Antwort auf «Gesundheit!» gespeichert: {a}
fr Propre réponse pour «À tes souhaits !» enregistrée : {a}
it Risposta propria per «Salute!» salvata: {a}
rm Atgna resposta per «Viva!» memorisada: {a}
= Own places: a file could not be read ({0})
de Eigene Orte: eine Datei konnte nicht gelesen werden ({0})
fr Lieux personnels : un fichier n'a pas pu être lu ({0})
it Luoghi propri: un file non è leggibile ({0})
rm Agens lieus: ina datoteca na po betg vegnir legida ({0})
= Own view: deleted
de Eigene Ansicht: gelöscht
fr Vue personnelle : supprimée
it Vista personale: eliminata
rm Atgna vista: stizzada
= Own view: saved
de Eigene Ansicht: gespeichert
fr Vue personnelle : enregistrée
it Vista personale: salvata
rm Atgna vista: memorisada
= Own Wi-Fi could not be switched on again
de Eigenes WLAN liess sich nicht wieder einschalten
fr Impossible de réactiver le propre Wi-Fi
it Wi-Fi proprio non riattivabile
rm Agen Wi-Fi na sa lascha betg reactivar
= Own Wi-Fi could not be switched on at boot
de Eigenes WLAN liess sich beim Start nicht einschalten
fr Impossible d'activer le propre Wi-Fi au démarrage
it Wi-Fi proprio non attivabile all'avvio
rm Agen Wi-Fi na sa lascha betg activar tar il start
= Own Wi-Fi could not be switched {a}: {0}
de Eigenes WLAN liess sich nicht umschalten ({a}): {0}
fr Impossible de commuter le propre Wi-Fi ({a}) : {0}
it Wi-Fi proprio non commutabile ({a}): {0}
rm Agen Wi-Fi na sa lascha betg midar ({a}): {0}
= Own Wi-Fi switched OFF - back to the known networks
de Eigenes WLAN AUSGESCHALTET – zurück zu den bekannten Netzen
fr Propre Wi-Fi DÉSACTIVÉ – retour aux réseaux connus
it Wi-Fi proprio DISATTIVATO – ritorno alle reti conosciute
rm Agen Wi-Fi DEACTIVÀ – enavos tar las raits enconuschentas
= Own Wi-Fi switched on again
de Eigenes WLAN wieder eingeschaltet
fr Propre Wi-Fi réactivé
it Wi-Fi proprio riattivato
rm Agen Wi-Fi puspè activà
= Own Wi-Fi «{a}» switched ON (page: {0})
de Eigenes WLAN «{a}» EINGESCHALTET (Seite: {0})
fr Propre Wi-Fi «{a}» ACTIVÉ (page : {0})
it Wi-Fi proprio «{a}» ATTIVATO (pagina: {0})
rm Agen Wi-Fi «{a}» ACTIVÀ (pagina: {0})
= Packages: loading {0} packages ({1})
de Pakete: lädt {0} Pakete ({1})
fr Paquets : chargement de {0} paquets ({1})
it Pacchetti: carico {0} pacchetti ({1})
rm Pachets: chargia {0} pachets ({1})
= Packages: paused during the alarm
de Pakete: pausiert während des Alarms
fr Paquets : en pause pendant l'alarme
it Pacchetti: in pausa durante l'allarme
rm Pachets: en pausa durant l'alarm
= Packages: {0}
de Pakete: {0}
fr Paquets : {0}
it Pacchetti: {0}
rm Pachets: {0}
= Packages: {0} not loaded: {a}
de Pakete: {0} nicht geladen: {a}
fr Paquets : {0} non chargé : {a}
it Pacchetti: {0} non caricato: {a}
rm Pachets: {0} betg chargià: {a}
= Packages: {a} ({0} loaded, {1} errors)
de Pakete: {a} ({0} geladen, {1} Fehler)
fr Paquets : {a} ({0} chargés, {1} erreurs)
it Pacchetti: {a} ({0} caricati, {1} errori)
rm Pachets: {a} ({0} chargiads, {1} errurs)
= Packing lists: folder {0} cannot be made: {1}
de Packlisten: Ordner {0} kann nicht angelegt werden: {1}
fr Listes de bagages : impossible de créer le dossier {0} : {1}
it Liste di cose da portare: cartella {0} non creabile: {1}
rm Glistas da pachetar: ordinatur {0} na po betg vegnir creà: {1}
= Packing lists: import failed ({0})
de Packlisten: Einlesen fehlgeschlagen ({0})
fr Listes de bagages : échec de l'import ({0})
it Liste di cose da portare: importazione non riuscita ({0})
rm Glistas da pachetar: import betg reussì ({0})
= Packing lists: {0} deleted a list ({1} items, from {2})
de Packlisten: {0} hat eine Liste gelöscht ({1} Einträge, von {2})
fr Listes de bagages : {0} a supprimé une liste ({1} éléments, de {2})
it Liste di cose da portare: {0} ha eliminato una lista ({1} voci, di {2})
rm Glistas da pachetar: {0} ha stizzà ina glista ({1} endataziuns, da {2})
= Packing lists: {0} imported {1} items into a list
de Packlisten: {0} hat {1} Einträge in eine Liste eingelesen
fr Listes de bagages : {0} a importé {1} éléments dans une liste
it Liste di cose da portare: {0} ha importato {1} voci in una lista
rm Glistas da pachetar: {0} ha importà {1} endataziuns en ina glista
= Packing lists: {0} {a} ({1} items)
de Packlisten: {0} {a} ({1} Einträge)
fr Listes de bagages : {0} {a} ({1} éléments)
it Liste di cose da portare: {0} {a} ({1} voci)
rm Glistas da pachetar: {0} {a} ({1} endataziuns)
= Panorama failed: {0}
de Panorama fehlgeschlagen: {0}
fr Échec du panorama : {0}
it Panorama non riuscito: {0}
rm Panorama betg reussì: {0}
= Panorama report: {0} changes from {1} checks
de Panorama-Bericht: {0} Änderungen aus {1} Prüfungen
fr Rapport panorama : {0} changements sur {1} contrôles
it Rapporto panorama: {0} cambiamenti da {1} controlli
rm Rapport da panorama: {0} midadas or da {1} controllas
= Panorama saved: {0} ({1} x {2}, {a}, {3} s, recordings {4}{b})
de Panorama gespeichert: {0} ({1} x {2}, {a}, {3} s, Aufnahmen {4}{b})
fr Panorama enregistré : {0} ({1} x {2}, {a}, {3} s, enregistrements {4}{b})
it Panorama salvato: {0} ({1} x {2}, {a}, {3} s, registrazioni {4}{b})
rm Panorama memorisà: {0} ({1} x {2}, {a}, {3} s, registraziuns {4}{b})
= Panorama started: {a}, {b}, {0} pictures, {1}° x {2}°, {3} row(s), joining {4} ({c}, {d})
de Panorama gestartet: {a}, {b}, {0} Bilder, {1}° x {2}°, {3} Reihe(n), Zusammensetzen {4} ({c}, {d})
fr Panorama démarré : {a}, {b}, {0} images, {1}° x {2}°, {3} rangée(s), assemblage {4} ({c}, {d})
it Panorama avviato: {a}, {b}, {0} immagini, {1}° x {2}°, {3} fila/e, unione {4} ({c}, {d})
rm Panorama partì: {a}, {b}, {0} maletgs, {1}° x {2}°, {3} retscha(s), metter ensemen {4} ({c}, {d})
= Panorama stopped: {a}
de Panorama gestoppt: {a}
fr Panorama arrêté : {a}
it Panorama fermato: {a}
rm Panorama fermà: {a}
= Patrol from the Aufstell-Planer of the simulator: {0} waypoints, {1} % of the area in view
de Patrouille aus dem Aufstell-Planer des Simulators: {0} Wegpunkte, {1} % der Fläche im Blick
fr Patrouille du planificateur d'installation du simulateur : {0} points de passage, {1} % de la zone en vue
it Pattuglia dal pianificatore di posa del simulatore: {0} punti di passaggio, {1} % dell'area in vista
rm Patruglia dal planisader dal simulatur: {0} puncts da passagi, {1} % da la surfatscha en vista
= Patrol ON: {a}
de Patrouille EIN: {a}
fr Patrouille ACTIVÉE : {a}
it Pattuglia ATTIVA: {a}
rm Patruglia ACTIVA: {a}
= Patrol started over {0} waypoints (pan/tilt): {a}
de Patrouille über {0} Wegpunkte gestartet (Schwenk/Neigung): {a}
fr Patrouille démarrée sur {0} points de passage (pan/tilt) : {a}
it Pattuglia avviata su {0} punti di passaggio (pan/tilt): {a}
rm Patruglia partida sur {0} puncts da passagi (pan/tilt): {a}
= Patrol switched OFF
de Patrouille AUSGESCHALTET
fr Patrouille DÉSACTIVÉE
it Pattuglia DISATTIVATA
rm Patruglia DEACTIVADA
= Patrol switched OFF (web)
de Patrouille AUSGESCHALTET (Web)
fr Patrouille DÉSACTIVÉE (web)
it Pattuglia DISATTIVATA (web)
rm Patruglia DEACTIVADA (web)
= Patrol switched OFF ({a})
de Patrouille ausgeschaltet ({a})
fr Patrouille désactivée ({a})
it Pattuglia disattivata ({a})
rm Patruglia deactivada ({a})
= Patrol switched ON
de Patrouille EINGESCHALTET
fr Patrouille ACTIVÉE
it Pattuglia ATTIVATA
rm Patruglia ACTIVADA
= Patrol switched ON (web)
de Patrouille EINGESCHALTET (Web)
fr Patrouille ACTIVÉE (web)
it Pattuglia ATTIVATA (web)
rm Patruglia ACTIVADA (web)
= Patrol {a} (button)
de Patrouille {a} (Taste)
fr Patrouille {a} (touche)
it Pattuglia {a} (tasto)
rm Patruglia {a} (tasta)
= Patrol {a} ({b})
de Patrouille {a} ({b})
fr Patrouille {a} ({b})
it Pattuglia {a} ({b})
rm Patruglia {a} ({b})
= Pause ended early ('Start now')
de Pause früher beendet («Jetzt starten»)
fr Pause terminée plus tôt («Démarrer maintenant»)
it Pausa finita prima («Avvia ora»)
rm Pausa terminada pli baud («Partir ussa»)
= Pause failed: {0}
de Pause fehlgeschlagen: {0}
fr Échec de la pause : {0}
it Pausa non riuscita: {0}
rm Pausa betg reussida: {0}
= Pause over - starting again
de Pause vorbei – startet wieder
fr Pause terminée – reprise
it Pausa finita – riparte
rm Pausa passada – parta puspè
= PDF reading: automatic setup: {0}
de PDF lesen: automatisches Einrichten: {0}
fr Lecture PDF : configuration automatique : {0}
it Lettura PDF: configurazione automatica: {0}
rm Leger PDF: endrizzar automatic: {0}
= PDF reading: installation of poppler-utils started by the administrator
de PDF lesen: Installation von poppler-utils vom Administrator gestartet
fr Lecture PDF : installation de poppler-utils lancée par l'administrateur
it Lettura PDF: installazione di poppler-utils avviata dall'amministratore
rm Leger PDF: installaziun da poppler-utils lantschada da l'administratur
= PDF reading: poppler-utils installed{a}
de PDF lesen: poppler-utils installiert{a}
fr Lecture PDF : poppler-utils installé{a}
it Lettura PDF: poppler-utils installato{a}
rm Leger PDF: poppler-utils installà{a}
= PDF reading: poppler-utils not installed: {a}{b}{c}
de PDF lesen: poppler-utils nicht installiert: {a}{b}{c}
fr Lecture PDF : poppler-utils non installé : {a}{b}{c}
it Lettura PDF: poppler-utils non installato: {a}{b}{c}
rm Leger PDF: poppler-utils betg installà: {a}{b}{c}
= Person #{0} {a}, speed {1} px/f
de Person #{0} {a}, Tempo {1} px/Bild
fr Personne #{0} {a}, vitesse {1} px/image
it Persona #{0} {a}, velocità {1} px/immagine
rm Persuna #{0} {a}, sveltezza {1} px/maletg
= Person #{0}: the AI says person, upright - not an animal ({1})
de Person #{0}: die KI sagt Person, aufrecht – kein Tier ({1})
fr Personne #{0} : l'IA dit personne, debout – pas un animal ({1})
it Persona #{0}: l'IA dice persona, in piedi – non un animale ({1})
rm Persuna #{0}: l'IA di persuna, da pe – betg in animal ({1})
= Person #{0}: {1} hits in a row ({a}) - confirmed
de Person #{0}: {1} Treffer nacheinander ({a}) – bestätigt
fr Personne #{0} : {1} détections de suite ({a}) – confirmée
it Persona #{0}: {1} rilevamenti di fila ({a}) – confermata
rm Persuna #{0}: {1} renconuschientschas ina suenter l'autra ({a}) – confermada
= Person at the tent{a} - alarm without the second confirmation (place setup)
de Person beim Zelt{a} – Alarm ohne zweite Bestätigung (Platz einrichten)
fr Personne près de la tente{a} – alarme sans deuxième confirmation (configuration de l'emplacement)
it Persona vicino alla tenda{a} – allarme senza seconda conferma (configurazione piazzola)
rm Persuna sper la tenda{a} – alarm senza segunda conferma (endrizzar la plazza)
= Person counter reset (click on the counter badge resets it)
de Personen-Zähler auf null gestellt (ein Klick auf den Zähler stellt ihn zurück)
fr Compteur de personnes remis à zéro (un clic sur le compteur le remet à zéro)
it Contatore persone azzerato (un clic sul contatore lo azzera)
rm Dumbrader da persunas mess sin nulla (in clic sin il dumbrader al metta enavos)
= Person counter reset (web)
de Personen-Zähler auf null gestellt (Web)
fr Compteur de personnes remis à zéro (web)
it Contatore persone azzerato (web)
rm Dumbrader da persunas mess sin nulla (web)
= Person crossed the line «{0}»
de Person hat die Linie «{0}» überquert
fr Une personne a franchi la ligne «{0}»
it Una persona ha attraversato la linea «{0}»
rm Ina persuna ha traversà la lingia «{0}»
= Person in the thermal picture, about {0} m (the normal camera sees nobody)
de Person im Wärmebild, etwa {0} m (die normale Kamera sieht niemanden)
fr Personne dans l'image thermique, environ {0} m (la caméra normale ne voit personne)
it Persona nell'immagine termica, circa {0} m (la camera normale non vede nessuno)
rm Persuna en il maletg termic, var {0} m (la camera normala na vesa nagin)
= Person in «{a}» - only reported (zone «only report»)
de Person in «{a}» – nur gemeldet (Zone «nur melden»)
fr Personne dans «{a}» – seulement signalée (zone «signaler seulement»)
it Persona in «{a}» – solo segnalata (zona «solo segnalare»)
rm Persuna en «{a}» – mo annunziada (zona «mo annunziar»)
= Person lost - patrol may resume
de Person verloren – Patrouille darf weitergehen
fr Personne perdue – la patrouille peut reprendre
it Persona persa – la pattuglia può riprendere
rm Persuna persa – la patruglia po cuntinuar
= Person not confirmed yet (double confirmation) - only a pre-alarm
de Person noch nicht bestätigt (doppelte Bestätigung) – nur ein Voralarm
fr Personne pas encore confirmée (double confirmation) – seulement une pré-alarme
it Persona non ancora confermata (doppia conferma) – solo un preallarme
rm Persuna anc betg confermada (dubla conferma) – mo in prealarm
= Person seen - held back «Is it you?» ({0} s left)
de Person gesehen – zurückgehalten «Bist du es?» (noch {0} s)
fr Personne vue – retenue «C'est toi ?» (encore {0} s)
it Persona vista – trattenuta «Sei tu?» (ancora {0} s)
rm Persuna vesida – retegnida «Es ti?» (anc {0} s)
= Person stays in «{0}» for more than {1} s
de Person ist seit mehr als {1} s in «{0}»
fr Une personne reste dans «{0}» depuis plus de {1} s
it Una persona è in «{0}» da più di {1} s
rm Ina persuna è en «{0}» dapi dapli che {1} s
= Person? #{0}: AI person while {a} - reported at once (not held back)
de Person? #{0}: KI sagt Person bei {a} – sofort gemeldet (nicht zurückgehalten)
fr Personne ? #{0} : l'IA dit personne pendant {a} – signalé tout de suite (pas retenu)
it Persona? #{0}: l'IA dice persona durante {a} – segnalata subito (non trattenuta)
rm Persuna? #{0}: l'IA di persuna durant {a} – annunzià immediat (betg retegnì)
= Person? crawling - something big, warm and moving at the ground for {0} s, {1}, about {2} m long
de Person? kriecht – etwas Grosses, Warmes bewegt sich seit {0} s am Boden, {1}, etwa {2} m lang
fr Personne ? rampe – quelque chose de grand et chaud bouge au sol depuis {0} s, {1}, environ {2} m de long
it Persona? striscia – qualcosa di grande e caldo si muove a terra da {0} s, {1}, lungo circa {2} m
rm Persuna? rampigna – insatge grond e chaud sa mova dapi {0} s giun plaun, {1}, var {2} m lung
= Person? in the thermal picture: flat warm body, about {0} m - the AI could not check it (AI off / PC helper) - in doubt a person
de Person? im Wärmebild: flacher warmer Körper, etwa {0} m – die KI konnte ihn nicht prüfen (KI aus / PC-Helfer) – im Zweifel eine Person
fr Personne ? dans l'image thermique : corps chaud à plat, environ {0} m – l'IA n'a pas pu vérifier (IA désactivée / assistant PC) – dans le doute une personne
it Persona? nell'immagine termica: corpo caldo piatto, circa {0} m – l'IA non ha potuto controllare (IA spenta / aiutante PC) – nel dubbio una persona
rm Persuna? en il maletg termic: corp chaud plat, var {0} m – l'IA n'ha betg pudì controllar (IA deactivada / gidanter PC) – en cas da dubi ina persuna
= Person? lying / crawling - AI {0} (below the normal threshold) + movement / warmth at the same place
de Person? liegt / kriecht – KI {0} (unter der normalen Schwelle) + Bewegung / Wärme am selben Ort
fr Personne ? couchée / rampante – IA {0} (sous le seuil normal) + mouvement / chaleur au même endroit
it Persona? sdraiata / striscia – IA {0} (sotto la soglia normale) + movimento / calore nello stesso punto
rm Persuna? giascha / rampigna – IA {0} (sut il limit normal) + moviment / chalur al medem lieu
= Person?: {0}
de Person?: {0}
fr Personne ? : {0}
it Persona?: {0}
rm Persuna?: {0}
= Phone hotspot preferred: {a} «{0}»
de Handy-Hotspot bevorzugt: {a} «{0}»
fr Hotspot du téléphone préféré : {a} «{0}»
it Hotspot del telefono preferito: {a} «{0}»
rm Hotspot dal telefonin preferì: {a} «{0}»
= Phone hotspot «{0}» in range: switching ({1})
de Handy-Hotspot «{0}» in Reichweite: wechselt ({1})
fr Hotspot du téléphone «{0}» à portée : passage ({1})
it Hotspot del telefono «{0}» a portata: passaggio ({1})
rm Hotspot dal telefonin «{0}» cuntanschibel: mida ({1})
= Phone hotspot «{0}»: connected, internet works
de Handy-Hotspot «{0}»: verbunden, Internet geht
fr Hotspot du téléphone «{0}» : connecté, Internet fonctionne
it Hotspot del telefono «{0}»: collegato, Internet funziona
rm Hotspot dal telefonin «{0}»: collià, internet funcziuna
= Phone hotspot «{0}»: own Wi-Fi off for a moment to look for it
de Handy-Hotspot «{0}»: eigenes WLAN kurz aus, um ihn zu suchen
fr Hotspot du téléphone «{0}» : propre Wi-Fi coupé un instant pour le chercher
it Hotspot del telefono «{0}»: Wi-Fi proprio spento un momento per cercarlo
rm Hotspot dal telefonin «{0}»: agen Wi-Fi curt deactivà per al tschertgar
= Phone hotspot «{0}»: {a} - next try in {1} min
de Handy-Hotspot «{0}»: {a} – nächster Versuch in {1} Min.
fr Hotspot du téléphone «{0}» : {a} – prochain essai dans {1} min
it Hotspot del telefono «{0}»: {a} – prossimo tentativo tra {1} min
rm Hotspot dal telefonin «{0}»: {a} – proxima emprova en {1} min
= Phone link of «{0}» opened over plain http from {1} - blocked, make a new QR code
de Handy-Link von «{0}» über ungesichertes http von {1} geöffnet – gesperrt, neuen QR-Code machen
fr Lien de téléphone de «{0}» ouvert en http non sécurisé depuis {1} – bloqué, créer un nouveau code QR
it Link del telefono di «{0}» aperto con http non protetto da {1} – bloccato, creare un nuovo codice QR
rm Colliaziun da telefonin da «{0}» averta cun http betg segirà da {1} – bloccada, far in nov code QR
= Phone linked to «{0}» ({1})
de Handy mit «{0}» verbunden ({1})
fr Téléphone lié à «{0}» ({1})
it Telefono collegato a «{0}» ({1})
rm Telefonin collià cun «{0}» ({1})
= Phone on the USB cable ({0}, {1} {2}): internet over the phone - also for the own Wi-Fi
de Handy am USB-Kabel ({0}, {1} {2}): Internet übers Handy – auch fürs eigene WLAN
fr Téléphone sur le câble USB ({0}, {1} {2}) : Internet par le téléphone – aussi pour le propre Wi-Fi
it Telefono sul cavo USB ({0}, {1} {2}): Internet dal telefono – anche per il Wi-Fi proprio
rm Telefonin vi dal cabel USB ({0}, {1} {2}): internet dal telefonin – era per l'agen Wi-Fi
= Phone on the USB cable gone ({0}) - internet over Wi-Fi again
de Handy am USB-Kabel weg ({0}) – Internet wieder übers WLAN
fr Téléphone USB débranché ({0}) – Internet de nouveau par Wi-Fi
it Telefono USB scollegato ({0}) – Internet di nuovo via Wi-Fi
rm Telefonin USB davent ({0}) – internet puspè sur Wi-Fi
= Photo could not be saved: {0}
de Foto konnte nicht gespeichert werden: {0}
fr Photo impossible à enregistrer : {0}
it Foto non salvata: {0}
rm Foto betg memorisada: {0}
= Photo postponed: {a}
de Foto verschoben: {a}
fr Photo reportée : {a}
it Foto rimandata: {a}
rm Foto spustada: {a}
= Photo saved: {0}
de Foto gespeichert: {0}
fr Photo enregistrée : {0}
it Foto salvata: {0}
rm Foto memorisada: {0}
= Photo saved: {a}
de Foto gespeichert: {a}
fr Photo enregistrée : {a}
it Foto salvata: {a}
rm Foto memorisada: {a}
= Pi system update: check failed: {a} ({b}){c}
de Pi-System aktualisieren: Prüfung fehlgeschlagen: {a} ({b}){c}
fr Mise à jour du système Pi : échec du contrôle : {a} ({b}){c}
it Aggiornamento sistema Pi: controllo non riuscito: {a} ({b}){c}
rm Actualisar il sistem dal Pi: controlla betg reussida: {a} ({b}){c}
= Pi system update: check: {0}
de Pi-System aktualisieren: Prüfung: {0}
fr Mise à jour du système Pi : contrôle : {0}
it Aggiornamento sistema Pi: controllo: {0}
rm Actualisar il sistem dal Pi: controlla: {0}
= Pi system update: install: {0}
de Pi-System aktualisieren: installieren: {0}
fr Mise à jour du système Pi : installation : {0}
it Aggiornamento sistema Pi: installazione: {0}
rm Actualisar il sistem dal Pi: installar: {0}
= Pi system update: installation failed: {a} (exit {0})
de Pi-System aktualisieren: Installation fehlgeschlagen: {a} (Exit {0})
fr Mise à jour du système Pi : échec de l'installation : {a} (exit {0})
it Aggiornamento sistema Pi: installazione non riuscita: {a} (exit {0})
rm Actualisar il sistem dal Pi: installaziun betg reussida: {a} (exit {0})
= Pi system update: installing {0} updates (started by the administrator)
de Pi-System aktualisieren: installiert {0} Updates (vom Administrator gestartet)
fr Mise à jour du système Pi : installation de {0} mises à jour (lancée par l'administrateur)
it Aggiornamento sistema Pi: installo {0} aggiornamenti (avviato dall'amministratore)
rm Actualisar il sistem dal Pi: installescha {0} actualisaziuns (lantschà da l'administratur)
= Pi system update: message not sent: {0}
de Pi-System aktualisieren: Nachricht nicht gesendet: {0}
fr Mise à jour du système Pi : message non envoyé : {0}
it Aggiornamento sistema Pi: messaggio non inviato: {0}
rm Actualisar il sistem dal Pi: messadi betg tramess: {0}
= Pi system update: set up failed ({0})
de Pi-System aktualisieren: Einrichten fehlgeschlagen ({0})
fr Mise à jour du système Pi : échec de la configuration ({0})
it Aggiornamento sistema Pi: configurazione non riuscita ({0})
rm Actualisar il sistem dal Pi: endrizzar betg reussì ({0})
= Pi system update: update helper set up (by the administrator)
de Pi-System aktualisieren: Update-Helfer eingerichtet (vom Administrator)
fr Mise à jour du système Pi : assistant configuré (par l'administrateur)
it Aggiornamento sistema Pi: aiutante configurato (dall'amministratore)
rm Actualisar il sistem dal Pi: gidanter endrizzà (da l'administratur)
= Pi system update: updates installed{a}{b}
de Pi-System aktualisieren: Updates installiert{a}{b}
fr Mise à jour du système Pi : mises à jour installées{a}{b}
it Aggiornamento sistema Pi: aggiornamenti installati{a}{b}
rm Actualisar il sistem dal Pi: actualisaziuns installadas{a}{b}
= Pi system update: weekly check skipped - the update helper is not set up
de Pi-System aktualisieren: wöchentliche Prüfung ausgelassen – der Update-Helfer ist nicht eingerichtet
fr Mise à jour du système Pi : contrôle hebdomadaire sauté – l'assistant n'est pas configuré
it Aggiornamento sistema Pi: controllo settimanale saltato – l'aiutante non è configurato
rm Actualisar il sistem dal Pi: controlla emnila sursiglida – il gidanter n'è betg endrizzà
= Pi system update: weekly check: {0}
de Pi-System aktualisieren: wöchentliche Prüfung: {0}
fr Mise à jour du système Pi : contrôle hebdomadaire : {0}
it Aggiornamento sistema Pi: controllo settimanale: {0}
rm Actualisar il sistem dal Pi: controlla emnila: {0}
= Pi system update: {0} updates available{a}{b}
de Pi-System aktualisieren: {0} Updates verfügbar{a}{b}
fr Mise à jour du système Pi : {0} mises à jour disponibles{a}{b}
it Aggiornamento sistema Pi: {0} aggiornamenti disponibili{a}{b}
rm Actualisar il sistem dal Pi: {0} actualisaziuns disponiblas{a}{b}
= Pi system update: «Check» by the administrator
de Pi-System aktualisieren: «Prüfen» vom Administrator
fr Mise à jour du système Pi : «Contrôler» par l'administrateur
it Aggiornamento sistema Pi: «Controlla» dall'amministratore
rm Actualisar il sistem dal Pi: «Controllar» da l'administratur
= Picture of the alarm not sent: {0}
de Bild zum Alarm nicht gesendet: {0}
fr Image de l'alarme non envoyée : {0}
it Immagine dell'allarme non inviata: {0}
rm Maletg da l'alarm betg tramess: {0}
= Picture of the alarm sent afterwards (without sound)
de Bild zum Alarm nachgereicht (ohne Ton)
fr Image de l'alarme envoyée ensuite (sans son)
it Immagine dell'allarme inviata dopo (senza suono)
rm Maletg da l'alarm tramess suenter (senza tun)
= Picture of the message not kept: {0}
de Bild der Nachricht nicht behalten: {0}
fr Image du message non gardée : {0}
it Immagine del messaggio non conservata: {0}
rm Maletg dal messadi betg tegnì: {0}
= Picture of {a}: turned {0}°{b}
de Bild von {a}: um {0}° gedreht{b}
fr Image de {a} : tournée de {0}°{b}
it Immagine di {a}: girata di {0}°{b}
rm Maletg da {a}: volvì per {0}°{b}
= Piper voice {0} deleted (frees about {1} MB)
de Piper-Stimme {0} gelöscht (gibt etwa {1} MB frei)
fr Voix Piper {0} supprimée (libère environ {1} Mo)
it Voce Piper {0} eliminata (libera circa {1} MB)
rm Vusch Piper {0} stizzada (dat libers var {1} MB)
= Piper voice {0} loaded and checked ({1})
de Piper-Stimme {0} geladen und geprüft ({1})
fr Voix Piper {0} chargée et vérifiée ({1})
it Voce Piper {0} caricata e controllata ({1})
rm Vusch Piper {0} chargiada e controllada ({1})
= Piper voice {0} not loaded: {a}
de Piper-Stimme {0} nicht geladen: {a}
fr Voix Piper {0} non chargée : {a}
it Voce Piper {0} non caricata: {a}
rm Vusch Piper {0} betg chargiada: {a}
= Piper voice: {a} - old voice instead
de Piper-Stimme: {a} – dafür die alte Stimme
fr Voix Piper : {a} – ancienne voix à la place
it Voce Piper: {a} – al suo posto la vecchia voce
rm Vusch Piper: {a} – empè la veglia vusch
= Piper: espeak-ng installed (apt)
de Piper: espeak-ng installiert (apt)
fr Piper : espeak-ng installé (apt)
it Piper: espeak-ng installato (apt)
rm Piper: espeak-ng installà (apt)
= Piper: espeak-ng not installed: {a}
de Piper: espeak-ng nicht installiert: {a}
fr Piper : espeak-ng non installé : {a}
it Piper: espeak-ng non installato: {a}
rm Piper: espeak-ng betg installà: {a}
= Piper: runtime installed ({0})
de Piper: Laufzeit installiert ({0})
fr Piper : moteur installé ({0})
it Piper: runtime installato ({0})
rm Piper: runtime installà ({0})
= Piper: {a}
de Piper: {a}
fr Piper: {a}
it Piper: {a}
rm Piper: {a}
= Place forgotten ({a})
de Platz vergessen ({a})
fr Emplacement oublié ({a})
it Piazzola dimenticata ({a})
rm Plazza emblidada ({a})
= Place set up ({a}): {0} things, {1} zones, {2} waypoints, {3} guarded things
de Platz eingerichtet ({a}): {0} Sachen, {1} Zonen, {2} Wegpunkte, {3} bewachte Sachen
fr Emplacement configuré ({a}) : {0} objets, {1} zones, {2} points de passage, {3} objets surveillés
it Piazzola configurata ({a}): {0} oggetti, {1} zone, {2} punti di passaggio, {3} oggetti sorvegliati
rm Plazza endrizzada ({a}): {0} chaussas, {1} zonas, {2} puncts da passagi, {3} chaussas survegliadas
= Place setup failed: {0}
de Platz einrichten fehlgeschlagen: {0}
fr Échec de la configuration de l'emplacement : {0}
it Configurazione della piazzola non riuscita: {0}
rm Endrizzar la plazza betg reussì: {0}
= Place setup: scan done - {0} suggestions
de Platz einrichten: Scan fertig – {0} Vorschläge
fr Configurer l'emplacement : scan terminé – {0} suggestions
it Configurare la piazzola: scansione finita – {0} suggerimenti
rm Endrizzar la plazza: scan terminà – {0} propostas
= Place setup: scan started ({0} directions, {1}° wide, {a})
de Platz einrichten: Scan gestartet ({0} Richtungen, {1}° breit, {a})
fr Configurer l'emplacement : scan démarré ({0} directions, {1}° de large, {a})
it Configurare la piazzola: scansione avviata ({0} direzioni, {1}° di larghezza, {a})
rm Endrizzar la plazza: scan partì ({0} direcziuns, {1}° lad, {a})
= Play area: «Das Hospiz» refused (not the owner / operator mode)
de Spielecke: «Das Hospiz» abgelehnt (nicht der Besitzer / Bedienmodus)
fr Coin jeux : «Das Hospiz» refusé (pas le propriétaire / mode opérateur)
it Angolo giochi: «Das Hospiz» rifiutato (non il proprietario / modalità operatore)
rm Chantun da gieus: «Das Hospiz» refusà (betg il possessur / modus d'operatur)
= Play test message failed: {0}
de Test-Nachricht im Spiel fehlgeschlagen: {0}
fr Échec du message de test du jeu : {0}
it Messaggio di prova del gioco non riuscito: {0}
rm Messadi da test dal gieu betg reussì: {0}
= Play test message sent ({a}, HTTP {0})
de Test-Nachricht im Spiel gesendet ({a}, HTTP {0})
fr Message de test du jeu envoyé ({a}, HTTP {0})
it Messaggio di prova del gioco inviato ({a}, HTTP {0})
rm Messadi da test dal gieu tramess ({a}, HTTP {0})
= Play test messages off (from the simulator)
de Test-Nachrichten im Spiel aus (vom Simulator)
fr Messages de test du jeu désactivés (depuis le simulateur)
it Messaggi di prova del gioco spenti (dal simulatore)
rm Messadis da test dal gieu deactivads (dal simulatur)
= Play test messages: more than {0} an hour - only in the messages, not to the phone
de Test-Nachrichten im Spiel: mehr als {0} pro Stunde – nur unter Nachrichten, nicht aufs Handy
fr Messages de test du jeu : plus de {0} par heure – seulement dans les messages, pas sur le téléphone
it Messaggi di prova del gioco: più di {0} all'ora – solo nei messaggi, non sul telefono
rm Messadis da test dal gieu: dapli che {0} l'ura – mo en ils messadis, betg sin il telefonin
= Play test messages: the simulator asked to switch them on - refused, only in MoveEye (Settings → Developer)
de Test-Nachrichten im Spiel: der Simulator wollte sie einschalten – abgelehnt, nur in MoveEye (Einstellungen → Entwickler)
fr Messages de test du jeu : le simulateur voulait les activer – refusé, seulement dans MoveEye (Réglages → Développeur)
it Messaggi di prova del gioco: il simulatore voleva attivarli – rifiutato, solo in MoveEye (Impostazioni → Sviluppatore)
rm Messadis da test dal gieu: il simulatur als vuleva activar – refusà, mo en MoveEye (Parameters → Sviluppader)
= Point taught ({a}): «{b}» pan {0} % / tilt {1} %
de Punkt gespeichert ({a}): «{b}» Schwenk {0} % / Neigung {1} %
fr Point enregistré ({a}) : «{b}» pan {0} % / tilt {1} %
it Punto salvato ({a}): «{b}» pan {0} % / tilt {1} %
rm Punct memorisà ({a}): «{b}» pan {0} % / tilt {1} %
= Points: {0}
de Punkte: {0}
fr Points : {0}
it Punti: {0}
rm Puncts: {0}
= Port {0} busy at the start{a}: {b}
de Port {0} beim Start belegt{a}: {b}
fr Port {0} occupé au démarrage{a} : {b}
it Porta {0} occupata all'avvio{a}: {b}
rm Port {0} occupà tar il start{a}: {b}
= Port {0} is free again - web page started
de Port {0} ist wieder frei – Webseite gestartet
fr Port {0} de nouveau libre – page web démarrée
it Porta {0} di nuovo libera – pagina web avviata
rm Port {0} è puspè liber – pagina web partida
= Port {0} is used by another program ({a}) - MoveEye keeps guarding without the web page and tries again
de Port {0} wird von einem anderen Programm benutzt ({a}) – MoveEye wacht ohne Webseite weiter und versucht es wieder
fr Le port {0} est utilisé par un autre programme ({a}) – MoveEye continue de veiller sans page web et réessaie
it La porta {0} è usata da un altro programma ({a}) – MoveEye continua a sorvegliare senza pagina web e riprova
rm Il port {0} vegn duvrà d'in auter program ({a}) – MoveEye survegliescha vinavant senza pagina web ed emprova puspè
= Port {0} is used by the autostart copy of MoveEye - it is stopped, this program takes over
de Port {0} ist von der Autostart-MoveEye belegt – sie wird gestoppt, dieses Programm übernimmt
fr Le port {0} est utilisé par le MoveEye du démarrage auto – il est arrêté, ce programme prend le relais
it La porta {0} è usata dal MoveEye dell'avvio automatico – viene fermato, subentra questo programma
rm Il port {0} è occupà da la MoveEye da l'autostart – ella vegn fermada, quest program surpiglia
= Power back – battery {0} %
de Strom wieder da – Akku {0} %
fr Courant revenu – batterie {0} %
it Corrente tornata – batteria {0} %
rm Current puspè qua – accu {0} %
= Power cut - running on the battery ({0} %, {1} V)
de Stromausfall – läuft mit Akku ({0} %, {1} V)
fr Coupure de courant – sur batterie ({0} %, {1} V)
it Mancanza di corrente – a batteria ({0} %, {1} V)
rm Interrupziun da current – cun accu ({0} %, {1} V)
= Power cut – running on the battery ({0} %)
de Stromausfall – läuft mit Akku ({0} %)
fr Coupure de courant – sur batterie ({0} %)
it Mancanza di corrente – a batteria ({0} %)
rm Interrupziun da current – cun accu ({0} %)
= Power mode OFF ({a}) - previous settings restored
de Powermodus AUS ({a}) – vorherige Einstellungen zurück
fr Mode puissance DÉSACTIVÉ ({a}) – anciens réglages rétablis
it Modalità potenza SPENTA ({a}) – impostazioni precedenti ripristinate
rm Modus da forza DEACTIVÀ ({a}) – parameters precedents restaurads
= Power mode ON ({a}): every picture through the AI, best quality{b}
de Powermodus EIN ({a}): jedes Bild durch die KI, beste Qualität{b}
fr Mode puissance ACTIVÉ ({a}) : chaque image par l'IA, meilleure qualité{b}
it Modalità potenza ATTIVA ({a}): ogni immagine all'IA, migliore qualità{b}
rm Modus da forza ACTIVÀ ({a}): mintga maletg tras l'IA, meglra qualitad{b}
= Power saving: few pictures (all quiet)
de Strom sparen: wenige Bilder (alles ruhig)
fr Économie d'énergie : peu d'images (tout est calme)
it Risparmio energia: poche immagini (tutto tranquillo)
rm Spargnar energia: paucs maletgs (tut quiet)
= Power saving: full speed
de Strom sparen: volles Tempo
fr Économie d'énergie : pleine vitesse
it Risparmio energia: velocità piena
rm Spargnar energia: plaina sveltezza
= Pre-alarm: movement - push message sent
de Voralarm: Bewegung – Push-Nachricht gesendet
fr Pré-alarme : mouvement – message push envoyé
it Preallarme: movimento – messaggio push inviato
rm Prealarm: moviment – messadi push tramess
= Presence error: {0}
de Fehler bei der Anwesenheit: {0}
fr Erreur de présence : {0}
it Errore presenza: {0}
rm Errur da la preschientscha: {0}
= Presence: your device is back - person alarms wait {0} s («Is it you?»)
de Anwesenheit: dein Gerät ist zurück – Personen-Alarme warten {0} s («Bist du es?»)
fr Présence : ton appareil est de retour – les alarmes personne attendent {0} s («C'est toi ?»)
it Presenza: il tuo dispositivo è tornato – gli allarmi persona aspettano {0} s («Sei tu?»)
rm Preschientscha: tes apparat è enavos – ils alarms da persunas spetgan {0} s («Es ti?»)
= Presence: your device is gone, but a device still answers the ping - not armed
de Anwesenheit: dein Gerät ist weg, aber ein Gerät antwortet noch – Schutz bleibt aus
fr Présence : ton appareil est parti, mais un appareil répond encore au ping – pas armé
it Presenza: il tuo dispositivo è via, ma un dispositivo risponde ancora al ping – non attivata
rm Preschientscha: tes apparat è davent, ma in apparat respunda anc – protecziun betg activada
= Presence: {a}
de Anwesenheit: {a}
fr Présence : {a}
it Presenza: {a}
rm Preschientscha: {a}
= Privacy ended: the camera was moved by hand
de Privatsphäre beendet: die Kamera wurde von Hand bewegt
fr Vie privée terminée : la caméra a été bougée à la main
it Privacy terminata: la camera è stata mossa a mano
rm Sfera privata terminada: la camera è vegnida movida a maun
= Privacy zones: they now stay on their place when the head turns
de Privatsphäre-Zonen: sie bleiben jetzt an ihrem Ort, wenn der Kopf dreht
fr Zones privées : elles restent maintenant en place quand la tête tourne
it Zone private: ora restano al loro posto quando la testa gira
rm Zonas privatas: ellas restan ussa a lur lieu, cur ch'il chau sa volva
= Product page v{0}: own picture «{1}» ({2} KB)
de Produktseite v{0}: eigenes Bild «{1}» ({2} KB)
fr Page produit v{0} : propre image «{1}» ({2} Ko)
it Pagina prodotto v{0}: immagine propria «{1}» ({2} KB)
rm Pagina da product v{0}: agen maletg «{1}» ({2} KB)
= Product page v{0}: picture «{1}» back to the example
de Produktseite v{0}: Bild «{1}» wieder das Beispiel
fr Page produit v{0} : image «{1}» de nouveau l'exemple
it Pagina prodotto v{0}: immagine «{1}» di nuovo l'esempio
rm Pagina da product v{0}: maletg «{1}» puspè l'exempel
= Program paused for {0} min by {a} - starts again at {1}
de Programm für {0} Min. pausiert von {a} – startet wieder um {1}
fr Programme en pause pour {0} min par {a} – reprend à {1}
it Programma in pausa per {0} min da {a} – riparte alle {1}
rm Program en pausa per {0} min da {a} – parta puspè a las {1}
= Protection level: {0}
de Schutz-Stufe: {0}
fr Niveau de protection : {0}
it Livello di protezione: {0}
rm Stgalim da protecziun: {0}
= Protection off: the camera looks away (privacy)
de Schutz aus: die Kamera schaut weg (Privatsphäre)
fr Protection désactivée : la caméra regarde ailleurs (vie privée)
it Protezione disattivata: la camera guarda altrove (privacy)
rm Protecziun deactivada: la camera guarda davent (sfera privata)
= Protection on message: {0}
de Nachricht «Schutz ein»: {0}
fr Message «protection activée» : {0}
it Messaggio «protezione attiva»: {0}
rm Messadi «protecziun activa»: {0}
= Protection on: the camera looks back to its home position
de Schutz an: die Kamera schaut wieder in die Grundstellung
fr Protection active : la caméra revient à sa position de base
it Protezione attiva: la camera torna alla posizione base
rm Protecziun activa: la camera guarda puspè en la posiziun da basa
= Protection switched off from the push message ({a})
de Schutz aus der Push-Nachricht ausgeschaltet ({a})
fr Protection désactivée depuis le message push ({a})
it Protezione disattivata dal messaggio push ({a})
rm Protecziun deactivada dal messadi push ({a})
= Protection test: {0} of {1} ok
de Schutz-Test: {0} von {1} in Ordnung
fr Test de protection : {0} sur {1} ok
it Test protezione: {0} di {1} ok
rm Test da protecziun: {0} da {1} en urden
= Protection {0} (Flipper Zero)
de Schutz {0} (Flipper Zero)
fr Protection {0} (Flipper Zero)
it Protezione {0} (Flipper Zero)
rm Protecziun {0} (Flipper Zero)
= Protection: PIN {a}
de Schutz: PIN {a}
fr Protection : PIN {a}
it Protezione: PIN {a}
rm Protecziun: PIN {a}
= Protection: siren {a}, siren after the wait {b}{c}
de Schutz: Sirene {a}, Sirene nach der Wartezeit {b}{c}
fr Protection : sirène {a}, sirène après l'attente {b}{c}
it Protezione: sirena {a}, sirena dopo l'attesa {b}{c}
rm Protecziun: sirena {a}, sirena suenter il temp da spetga {b}{c}
= Protection: wrong PIN for disarming ({a})
de Schutz: falsche PIN beim Ausschalten ({a})
fr Protection : mauvais PIN pour désactiver ({a})
it Protezione: PIN errato per disattivare ({a})
rm Protecziun: fauss PIN per deactivar ({a})
= Protection: {a} ({b})
de Schutz: {a} ({b})
fr Protection : {a} ({b})
it Protezione: {a} ({b})
rm Protecziun: {a} ({b})
= PS5: bridge: {0}
de PS5: Brücke: {0}
fr PS5 : pont : {0}
it PS5: ponte: {0}
rm PS5: punt: {0}
= PS5: input from the {a}
de PS5: Eingabe von {a}
fr PS5 : entrée de {a}
it PS5: input da {a}
rm PS5: endataziun da {a}
= PS5: sender: {0}
de PS5: Sender: {0}
fr PS5 : émetteur : {0}
it PS5: trasmettitore: {0}
rm PS5: emettur: {0}
= PS5: {a} off{b}
de PS5: {a} aus{b}
fr PS5 : {a} désactivé{b}
it PS5: {a} spento{b}
rm PS5: {a} deactivà{b}
= psutil not installed - using /proc/stat (pip install psutil recommended)
de psutil ist nicht installiert – /proc/stat wird benutzt (empfohlen: pip install psutil)
fr psutil pas installé – utilise /proc/stat (recommandé : pip install psutil)
it psutil non installato – uso /proc/stat (consigliato: pip install psutil)
rm psutil betg installà – dovra /proc/stat (recumandà: pip install psutil)
= Push after the unexpected end not sent: {0}
de Push nach unerwartetem Ende nicht gesendet: {0}
fr Push après l'arrêt inattendu non envoyé : {0}
it Push dopo la fine inattesa non inviato: {0}
rm Push suenter la fin nunspetgada betg tramess: {0}
= Push channel {0}: {a}
de Push-Kanal {0}: {a}
fr Canal push {0} : {a}
it Canale push {0}: {a}
rm Chanal da push {0}: {a}
= Push extras: {0}
de Push-Zusätze: {0}
fr Suppléments push : {0}
it Extra push: {0}
rm Supplements da push: {0}
= Push message could not be sent - SMS instead
de Push-Nachricht konnte nicht gesendet werden – stattdessen SMS
fr Message push impossible à envoyer – SMS à la place
it Messaggio push non inviato – SMS al suo posto
rm Messadi push betg tramess – SMS empè
= Push messages on again ({a}{b}) - held back: {0} alarms, {1} notes{c}
de Push-Nachrichten wieder an ({a}{b}) – zurückgehalten: {0} Alarme, {1} Hinweise{c}
fr Messages push réactivés ({a}{b}) – retenus : {0} alarmes, {1} infos{c}
it Messaggi push di nuovo attivi ({a}{b}) – trattenuti: {0} allarmi, {1} avvisi{c}
rm Messadis push puspè activs ({a}{b}) – retegnids: {0} alarms, {1} avis{c}
= Push messages paused until {0} ({a}) by {1} ({b}){c}
de Push-Nachrichten pausiert bis {0} ({a}) von {1} ({b}){c}
fr Messages push en pause jusqu'à {0} ({a}) par {1} ({b}){c}
it Messaggi push in pausa fino alle {0} ({a}) da {1} ({b}){c}
rm Messadis push en pausa fin las {0} ({a}) da {1} ({b}){c}
= Push pause extended until {0} by {1} ({a}){b}
de Push-Pause verlängert bis {0} von {1} ({a}){b}
fr Pause push prolongée jusqu'à {0} par {1} ({a}){b}
it Pausa push prolungata fino alle {0} da {1} ({a}){b}
rm Pausa da push prolungada fin las {0} da {1} ({a}){b}
= Push to «{0}» (own ntfy topic) failed: {1}
de Push an «{0}» (eigenes ntfy-Thema) fehlgeschlagen: {1}
fr Échec du push à «{0}» (sujet ntfy personnel) : {1}
it Push a «{0}» (argomento ntfy proprio) non riuscito: {1}
rm Push a «{0}» (agen tema ntfy) betg reussì: {1}
= Push to «{0}» (own ntfy topic): HTTP {a}
de Push an «{0}» (eigenes ntfy-Thema): HTTP {a}
fr Push à «{0}» (sujet ntfy personnel) : HTTP {a}
it Push a «{0}» (argomento ntfy proprio): HTTP {a}
rm Push a «{0}» (agen tema ntfy): HTTP {a}
= Push «something big at the ground»: {0}
de Push «etwas Grosses am Boden»: {0}
fr Push «quelque chose de grand au sol» : {0}
it Push «qualcosa di grande a terra»: {0}
rm Push «insatge grond giun plaun»: {0}
= Pushover failed: HTTP {0} {a}
de Pushover fehlgeschlagen: HTTP {0} {a}
fr Échec de Pushover : HTTP {0} {a}
it Pushover non riuscito: HTTP {0} {a}
rm Pushover betg reussì: HTTP {0} {a}
= Pushover failed: {a}
de Pushover fehlgeschlagen: {a}
fr Échec de Pushover : {a}
it Pushover non riuscito: {a}
rm Pushover betg reussì: {a}
= Pushover sent (priority {a}, HTTP {b})
de Pushover gesendet (Priorität {a}, HTTP {b})
fr Pushover envoyé (priorité {a}, HTTP {b})
it Pushover inviato (priorità {a}, HTTP {b})
rm Pushover tramess (prioritad {a}, HTTP {b})
= QR card made ({a}): «{0}» - {1}
de QR-Karte erstellt ({a}): «{0}» – {1}
fr Carte QR créée ({a}) : «{0}» – {1}
it Carta QR creata ({a}): «{0}» – {1}
rm Carta QR creada ({a}): «{0}» – {1}
= QR card text changed ({a}): «{0}»
de Text der QR-Karte geändert ({a}): «{0}»
fr Texte de la carte QR modifié ({a}) : «{0}»
it Testo della carta QR cambiato ({a}): «{0}»
rm Text da la carta QR midà ({a}): «{0}»
= QR card {0} ({a}): «{1}»
de QR-Karte {0} ({a}): «{1}»
fr Carte QR {0} ({a}) : «{1}»
it Carta QR {0} ({a}): «{1}»
rm Carta QR {0} ({a}): «{1}»
= QR card «{0}» ({a}): {1} - {b}
de QR-Karte «{0}» ({a}): {1} – {b}
fr Carte QR «{0}» ({a}) : {1} – {b}
it Carta QR «{0}» ({a}): {1} – {b}
rm Carta QR «{0}» ({a}): {1} – {b}
= QR card «{a}» is revoked - ignored
de QR-Karte «{a}» ist gesperrt – ignoriert
fr Carte QR «{a}» révoquée – ignorée
it Carta QR «{a}» revocata – ignorata
rm Carta QR «{a}» è revocada – ignorada
= QR card: deleted card ignored
de QR-Karte: gelöschte Karte ignoriert
fr Carte QR : carte supprimée ignorée
it Carta QR: carta eliminata ignorata
rm Carta QR: carta stizzada ignorada
= QR card: foreign card ignored
de QR-Karte: fremde Karte ignoriert
fr Carte QR : carte étrangère ignorée
it Carta QR: carta estranea ignorata
rm Carta QR: carta estra ignorada
= QR cards: new key ({a}) - all printed cards are invalid
de QR-Karten: neuer Schlüssel ({a}) – alle gedruckten Karten sind ungültig
fr Cartes QR : nouvelle clé ({a}) – toutes les cartes imprimées sont invalides
it Carte QR: nuova chiave ({a}) – tutte le carte stampate non valgono più
rm Cartas QR: nova clav ({a}) – tut las cartas stampadas èn nunvalaivlas
= QR cards: {0}: {1}
de QR-Karten: {0}: {1}
fr Cartes QR : {0} : {1}
it Carte QR: {0}: {1}
rm Cartas QR: {0}: {1}
= Question from the product page: {a} - {0}
de Frage von der Produktseite: {a} – {0}
fr Question depuis la page produit : {a} – {0}
it Domanda dalla pagina prodotto: {a} – {0}
rm Dumonda da la pagina da product: {a} – {0}
= Quick look at the valuables done: {a}{b}
de Kurzer Blick auf die Wertsachen fertig: {a}{b}
fr Coup d'œil sur les objets de valeur terminé : {a}{b}
it Occhiata agli oggetti di valore finita: {a}{b}
rm Curta egliada sin las chaussas da valur terminada: {a}{b}
= Quick look at the valuables: {0}
de Kurzer Blick auf die Wertsachen: {0}
fr Coup d'œil sur les objets de valeur : {0}
it Occhiata agli oggetti di valore: {0}
rm Curta egliada sin las chaussas da valur: {0}
= Quick look: guarded thing missing: {0}
de Kurzer Blick: bewachte Sache fehlt: {0}
fr Coup d'œil : objet surveillé manquant : {0}
it Occhiata rapida: oggetto sorvegliato mancante: {0}
rm Curta egliada: chaussa survegliada manca: {0}
= Quick switch {0}: {1}
de Schnellschalter {0}: {1}
fr Raccourci {0} : {1}
it Interruttore rapido {0}: {1}
rm Interruptur svelt {0}: {1}
= Quick switches arranged for all devices: {0} shown, {1} hidden{a}
de Schnellschalter für alle Geräte geordnet: {0} sichtbar, {1} versteckt{a}
fr Raccourcis rangés pour tous les appareils : {0} visibles, {1} cachés{a}
it Interruttori rapidi ordinati per tutti i dispositivi: {0} visibili, {1} nascosti{a}
rm Interrupturs svelts ordinads per tut ils apparats: {0} visibels, {1} zuppads{a}
= Quiet error ({a}): {0}{b}
de Stiller Fehler ({a}): {0}{b}
fr Erreur silencieuse ({a}) : {0}{b}
it Errore silenzioso ({a}): {0}{b}
rm Errur quieta ({a}): {0}{b}
= Radio as wake-up alarm: no sound after 10 s - the alarm takes its tone
de Radio als Wecker: nach 10 s kein Ton – der Wecker nimmt seinen eigenen Ton
fr Radio comme réveil : pas de son après 10 s – le réveil prend sa sonnerie
it Radio come sveglia: nessun suono dopo 10 s – la sveglia usa il suo tono
rm Radio sco svegliarin: nagin tun suenter 10 s – il svegliarin prenda ses tun
= Radio as wake-up alarm: {a} - the alarm takes its tone
de Radio als Wecker: {a} – der Wecker nimmt seinen eigenen Ton
fr Radio comme réveil : {a} – le réveil prend sa sonnerie
it Radio come sveglia: {a} – la sveglia usa il suo tono
rm Radio sco svegliarin: {a} – il svegliarin prenda ses tun
= Radio off (sleep timer)
de Radio aus (Einschlaf-Timer)
fr Radio arrêtée (minuterie de sommeil)
it Radio spenta (timer di spegnimento)
rm Radio deactivà (timer da durmir)
= Radio off ({a}{b})
de Radio aus ({a}{b})
fr Radio arrêtée ({a}{b})
it Radio spenta ({a}{b})
rm Radio deactivà ({a}{b})
= Radio: given up after {0} tries ({a})
de Radio: nach {0} Versuchen aufgegeben ({a})
fr Radio : abandon après {0} essais ({a})
it Radio: abbandonato dopo {0} tentativi ({a})
rm Radio: laschà esser suenter {0} emprovas ({a})
= Radio: off ({0})
de Radio: aus ({0})
fr Radio : arrêtée ({0})
it Radio: spenta ({0})
rm Radio: deactivà ({0})
= Radio: station added «{0}»
de Radio: Sender «{0}» hinzugefügt
fr Radio : station «{0}» ajoutée
it Radio: stazione «{0}» aggiunta
rm Radio: emettur «{0}» agiuntà
= Radio: station removed «{0}»
de Radio: Sender «{0}» entfernt
fr Radio : station «{0}» supprimée
it Radio: stazione «{0}» rimossa
rm Radio: emettur «{0}» allontanà
= Radio: volume {0} % ({1})
de Radio: Lautstärke {0} % ({1})
fr Radio : volume {0} % ({1})
it Radio: volume {0} % ({1})
rm Radio: volumen {0} % ({1})
= Radio: {0} ({a})
de Radio: {0} ({a})
fr Radio: {0} ({a})
it Radio: {0} ({a})
rm Radio: {0} ({a})
= Rain mode OFF
de Regen-Modus AUS
fr Mode pluie DÉSACTIVÉ
it Modalità pioggia SPENTA
rm Modus da plievgia DEACTIVÀ
= Rain mode ON - filtering rain
de Regen-Modus EIN – Regen wird herausgefiltert
fr Mode pluie ACTIVÉ – la pluie est filtrée
it Modalità pioggia ATTIVA – la pioggia viene filtrata
rm Modus da plievgia ACTIVÀ – la plievgia vegn filtrada
= Read aloud off ({a})
de Vorlesen aus ({a})
fr Lecture à voix haute arrêtée ({a})
it Lettura ad alta voce spenta ({a})
rm Preleger deactivà ({a})
= Read aloud: poppler-utils {a}
de Vorlesen: poppler-utils {a}
fr Lecture à voix haute : poppler-utils {a}
it Lettura ad alta voce: poppler-utils {a}
rm Preleger: poppler-utils {a}
= Read aloud: «{0}» on the loudspeaker ({1})
de Vorlesen: «{0}» über den Lautsprecher ({1})
fr Lecture à voix haute : «{0}» sur le haut-parleur ({1})
it Lettura ad alta voce: «{0}» sull'altoparlante ({1})
rm Preleger: «{0}» sin l'autpledader ({1})
= Real look for the simulator: {a}
de Echtes Aussehen für den Simulator: {a}
fr Aspect réel pour le simulateur : {a}
it Aspetto reale per il simulatore: {a}
rm Aspect real per il simulatur: {a}
= Real look: {0}
de Echtes Aussehen: {0}
fr Aspect réel : {0}
it Aspetto reale: {0}
rm Aspect real: {0}
= Recalibration started (window)
de Neu einstellen gestartet (Fenster)
fr Recalibrage démarré (fenêtre)
it Ricalibrazione avviata (finestra)
rm Recalibraziun partida (fanestra)
= Recording failed: no video encoder could be opened (retry in 30 s)
de Aufnahme fehlgeschlagen: kein Video-Encoder liess sich öffnen (neuer Versuch in 30 s)
fr Échec de l'enregistrement : aucun encodeur vidéo n'a pu s'ouvrir (nouvel essai dans 30 s)
it Registrazione non riuscita: nessun encoder video apribile (riprovo tra 30 s)
rm Registraziun betg reussida: nagin encoder da video sa lascha avrir (nova emprova en 30 s)
= Recording started by Blinki ({0} s)
de Aufnahme durch Blinki gestartet ({0} s)
fr Enregistrement démarré par Blinki ({0} s)
it Registrazione avviata da Blinki ({0} s)
rm Registraziun partida tras Blinki ({0} s)
= Recording started by the QR card «{0}» ({1} s)
de Aufnahme durch die QR-Karte «{0}» gestartet ({1} s)
fr Enregistrement démarré par la carte QR «{0}» ({1} s)
it Registrazione avviata dalla carta QR «{0}» ({1} s)
rm Registraziun partida tras la carta QR «{0}» ({1} s)
= Recording started: {0} ({1} fps, {a}{b})
de Aufnahme gestartet: {0} ({1} Bilder/s, {a}{b})
fr Enregistrement démarré : {0} ({1} images/s, {a}{b})
it Registrazione avviata: {0} ({1} fps, {a}{b})
rm Registraziun partida: {0} ({1} maletgs/s, {a}{b})
= Recording started: {0} ({1})
de Aufnahme gestartet: {0} ({1})
fr Enregistrement démarré : {0} ({1})
it Registrazione avviata: {0} ({1})
rm Registraziun partida: {0} ({1})
= Recording stopped
de Aufnahme beendet
fr Enregistrement arrêté
it Registrazione fermata
rm Registraziun terminada
= Recording stopped: {0}
de Aufnahme beendet: {0}
fr Enregistrement arrêté : {0}
it Registrazione fermata: {0}
rm Registraziun terminada: {0}
= Reference scan compared ({a}): {0} missing, {1} new, {2} changed
de Referenz-Scan verglichen ({a}): {0} fehlen, {1} neu, {2} verändert
fr Scan de référence comparé ({a}) : {0} manquants, {1} nouveaux, {2} changés
it Scansione di riferimento confrontata ({a}): {0} mancanti, {1} nuovi, {2} cambiati
rm Scan da referenza cumparegljà ({a}): {0} mancan, {1} novs, {2} midads
= Reference scan failed: {0}
de Referenz-Scan fehlgeschlagen: {0}
fr Échec du scan de référence : {0}
it Scansione di riferimento non riuscita: {0}
rm Scan da referenza betg reussì: {0}
= Reference scan: guarded thing missing: {0}
de Referenz-Scan: bewachte Sache fehlt: {0}
fr Scan de référence : objet surveillé manquant : {0}
it Scansione di riferimento: oggetto sorvegliato mancante: {0}
rm Scan da referenza: chaussa survegliada manca: {0}
= Reference scan: {0} directions saved as the reference
de Referenz-Scan: {0} Richtungen als Referenz gespeichert
fr Scan de référence : {0} directions enregistrées comme référence
it Scansione di riferimento: {0} direzioni salvate come riferimento
rm Scan da referenza: {0} direcziuns memorisadas sco referenza
= Reference scan: {0} things to guard
de Referenz-Scan: {0} Sachen zu bewachen
fr Scan de référence : {0} objets à surveiller
it Scansione di riferimento: {0} oggetti da sorvegliare
rm Scan da referenza: {0} chaussas da survegliar
= Reference scan: {a} started ({b})
de Referenz-Scan: {a} gestartet ({b})
fr Scan de référence : {a} démarré ({b})
it Scansione di riferimento: {a} avviato ({b})
rm Scan da referenza: {a} partì ({b})
= Relay 1 (GPIO 22) switched off: factory setting, never changed - switch it to «auto» under Relays if a lamp hangs on it
de Relais 1 (GPIO 22) ausgeschaltet: Werkseinstellung, nie geändert – unter Relais auf «auto» stellen, wenn eine Lampe daran hängt
fr Relais 1 (GPIO 22) désactivé : réglage d'usine, jamais modifié – mettre sur «auto» sous Relais si une lampe y est branchée
it Relè 1 (GPIO 22) disattivato: impostazione di fabbrica, mai cambiata – metterlo su «auto» in Relè se vi è collegata una lampada
rm Relais 1 (GPIO 22) deactivà: parameter da fabrica, mai midà – metter sin «auto» sut Relais, sch'ina lampa è colliada
= Relay GPIO{0} error: {1}
de Fehler bei Relais GPIO{0}: {1}
fr Erreur du relais GPIO{0} : {1}
it Errore relè GPIO{0}: {1}
rm Errur dal relais GPIO{0}: {1}
= Remembered things forgotten
de Gemerkte Sachen vergessen
fr Objets mémorisés oubliés
it Oggetti memorizzati dimenticati
rm Chaussas memorisadas emblidadas
= Remote access check: {0}
de Prüfung des Fernzugriffs: {0}
fr Contrôle de l'accès à distance : {0}
it Controllo accesso remoto: {0}
rm Controlla da l'access a distanza: {0}
= Remote access ended: {a}
de Fernzugriff beendet: {a}
fr Accès à distance terminé : {a}
it Accesso remoto terminato: {a}
rm Access a distanza terminà: {a}
= Remote access from {0} ({1})
de Fernzugriff von {0} ({1})
fr Accès à distance depuis {0} ({1})
it Accesso remoto da {0} ({1})
rm Access a distanza da {0} ({1})
= Remote access: time of the last message not saved: {0}
de Fernzugriff: Zeit der letzten Meldung nicht gespeichert: {0}
fr Accès à distance : heure du dernier message non enregistrée : {0}
it Accesso remoto: ora dell'ultimo messaggio non salvata: {0}
rm Access a distanza: temp da l'ultim messadi betg memorisà: {0}
= Repeater switched on by hand
de Repeater von Hand eingeschaltet
fr Répéteur activé à la main
it Ripetitore attivato a mano
rm Repeater activà a maun
= Report failed: {0}
de Bericht fehlgeschlagen: {0}
fr Échec du rapport : {0}
it Rapporto non riuscito: {0}
rm Rapport betg reussì: {0}
= Rest mode because of a task: camera and detection pause until the task is done
de Ruhemodus wegen einer Aufgabe: Kamera und Erkennung pausieren, bis sie fertig ist
fr Mode repos à cause d'une tâche : caméra et détection en pause jusqu'à la fin de la tâche
it Modalità riposo per un compito: camera e rilevamento in pausa finché è finito
rm Modus da paus pervia d'ina incumbensa: camera e renconuschientscha paussan fin ch'ella è finida
= Rest mode ended: no task runs any more
de Ruhemodus beendet: es läuft keine Aufgabe mehr
fr Mode repos terminé : plus aucune tâche en cours
it Modalità riposo terminata: nessun compito in corso
rm Modus da paus terminà: nagina incumbensa na curra pli
= Rest mode ended: the protection was switched on
de Ruhemodus beendet: der Schutz wurde eingeschaltet
fr Mode repos terminé : la protection a été activée
it Modalità riposo terminata: la protezione è stata attivata
rm Modus da paus terminà: la protecziun è vegnida activada
= Rest mode: {0}
de Ruhemodus: {0}
fr Mode repos : {0}
it Modalità riposo: {0}
rm Modus da paus: {0}
= restart failed: {0}
de Neustart fehlgeschlagen: {0}
fr Échec du redémarrage : {0}
it Riavvio non riuscito: {0}
rm Restart betg reussì: {0}
= Restart failed: {a}
de Neustart fehlgeschlagen: {a}
fr Échec du redémarrage : {a}
it Riavvio non riuscito: {a}
rm Restart betg reussì: {a}
= Restart for the data file failed: {0}
de Neustart für die Zusatzdatei fehlgeschlagen: {0}
fr Échec du redémarrage pour le fichier de données : {0}
it Riavvio per il file dati non riuscito: {0}
rm Restart per la datoteca da datas betg reussì: {0}
= Restarting the Pi ({a})
de Der Pi wird neu gestartet ({a})
fr Redémarrage du Pi ({a})
it Riavvio del Pi ({a})
rm Il Pi vegn reavià ({a})
= RGB charge LED error: {0}
de Fehler der RGB-Lade-LED: {0}
fr Erreur de la LED de charge RGB : {0}
it Errore del LED di carica RGB: {0}
rm Errur da la LED da chargiar RGB: {0}
= RGB charge LED: test (all colours)
de RGB-Lade-LED: Test (alle Farben)
fr LED de charge RGB : test (toutes les couleurs)
it LED di carica RGB: test (tutti i colori)
rm LED da chargiar RGB: test (tut las colurs)
= RTSP video on 127.0.0.1:{0} (only for Apple Home, on demand)
de RTSP-Video auf 127.0.0.1:{0} (nur für Apple Home, auf Abruf)
fr Vidéo RTSP sur 127.0.0.1:{0} (seulement pour Apple Home, à la demande)
it Video RTSP su 127.0.0.1:{0} (solo per Apple Home, su richiesta)
rm Video RTSP sin 127.0.0.1:{0} (mo per Apple Home, sin dumonda)
= RTSP video on port {0} (for recorders)
de RTSP-Video auf Port {0} (für Rekorder)
fr Vidéo RTSP sur le port {0} (pour enregistreurs)
it Video RTSP sulla porta {0} (per registratori)
rm Video RTSP sin port {0} (per recorders)
= Sabotage look-around: {0}
de Umsehen nach Sabotage: {0}
fr Regard autour après sabotage : {0}
it Sguardo intorno dopo sabotaggio: {0}
rm Guardar enturn suenter sabotascha: {0}
= SABOTAGE: {0}{a}{b}
de SABOTAGE: {0}{a}{b}
fr SABOTAGE : {0}{a}{b}
it SABOTAGGIO: {0}{a}{b}
rm SABOTASCHA: {0}{a}{b}
= Safe start: hint confirmed
de Sicherer Start: Hinweis bestätigt
fr Démarrage sûr : indication confirmée
it Avvio sicuro: avviso confermato
rm Start segir: avis confermà
= Safe start: the Pi went off twice shortly after starting - AI, thermal camera, night vision, IR light and patrol are off for this run only. Check power supply (5 V / 5 A) and cooling.
de Sicherer Start: der Pi ging kurz nach dem Start zweimal aus – KI, Wärmebild, Nachtsicht, IR-Licht und Patrouille sind nur für diesen Lauf aus. Netzteil (5 V / 5 A) und Kühlung prüfen.
fr Démarrage sûr : le Pi s'est éteint deux fois juste après le démarrage – IA, caméra thermique, vision nocturne, lumière IR et patrouille sont coupées pour cette session seulement. Vérifier l'alimentation (5 V / 5 A) et le refroidissement.
it Avvio sicuro: il Pi si è spento due volte poco dopo l'avvio – IA, termocamera, visione notturna, luce IR e pattuglia sono spente solo per questa sessione. Controllare alimentatore (5 V / 5 A) e raffreddamento.
rm Start segir: il Pi è sa stizzà duas giadas curt suenter il start – IA, camera termica, vista da notg, glisch IR e patruglia èn deactivadas mo per questa giada. Controllar il provediment da current (5 V / 5 A) ed il sfradentar.
= Safe start: the Pi went off twice shortly after starting - AI, thermal camera, night vision, IR light and patrol are off. Check power supply (5 V / 5 A) and cooling, then switch them on again one by one.
de Sicherer Start: der Pi ging kurz nach dem Start zweimal aus – KI, Wärmebild, Nachtsicht, IR-Licht und Patrouille sind aus. Netzteil (5 V / 5 A) und Kühlung prüfen, dann eins nach dem andern wieder einschalten.
fr Démarrage sûr : le Pi s'est éteint deux fois juste après le démarrage – IA, caméra thermique, vision nocturne, lumière IR et patrouille sont désactivées. Vérifier l'alimentation (5 V / 5 A) et le refroidissement, puis les réactiver une à une.
it Avvio sicuro: il Pi si è spento due volte poco dopo l'avvio – IA, termocamera, visione notturna, luce IR e pattuglia sono spente. Controllare alimentatore (5 V / 5 A) e raffreddamento, poi riattivarle una alla volta.
rm Start segir: il Pi è sa stizzà duas giadas curt suenter il start – IA, camera termica, vista da notg, glisch IR e patruglia èn deactivadas. Controllar il provediment da current (5 V / 5 A) ed il sfradentar, lura las reactivar ina suenter l'autra.
= Schach (zwei Handys): {0}
de Schach (zwei Handys): {0}
fr Échecs (deux téléphones) : {0}
it Scacchi (due telefoni): {0}
rm Schah (dus telefonins): {0}
= Schedule added
de Zeitplan hinzugefügt
fr Programme horaire ajouté
it Pianificazione aggiunta
rm Plan da temp agiuntà
= Schedule ended: {0}
de Zeitplan beendet: {0}
fr Programme horaire terminé : {0}
it Pianificazione terminata: {0}
rm Plan da temp terminà: {0}
= Schedule removed: {0}
de Zeitplan entfernt: {0}
fr Programme horaire supprimé : {0}
it Pianificazione rimossa: {0}
rm Plan da temp allontanà: {0}
= Schedule started: {0}
de Zeitplan gestartet: {0}
fr Programme horaire démarré : {0}
it Pianificazione avviata: {0}
rm Plan da temp partì: {0}
= Schedule: switched by hand before the restart - stays: {0}
de Zeitplan: vor dem Neustart von Hand geschaltet – bleibt so: {0}
fr Programme horaire : commuté à la main avant le redémarrage – reste ainsi : {0}
it Pianificazione: cambiato a mano prima del riavvio – resta così: {0}
rm Plan da temp: midà a maun avant il reaviar – resta uschia: {0}
= Schedule: {0} back to {a}
de Zeitplan: {0} wieder auf {a}
fr Programme horaire : {0} de nouveau sur {a}
it Pianificazione: {0} di nuovo su {a}
rm Plan da temp: {0} puspè sin {a}
= Schedule: {0} {a}
de Zeitplan: {0} {a}
fr Programme horaire : {0} {a}
it Pianificazione: {0} {a}
rm Plan da temp: {0} {a}
= Scheduler error: {0}
de Fehler im Zeitplan: {0}
fr Erreur du programme horaire : {0}
it Errore della pianificazione: {0}
rm Errur dal plan da temp: {0}
= Secure page (https) on port {a} could not start: {0}
de Sichere Seite (https) auf Port {a} konnte nicht starten: {0}
fr La page sécurisée (https) sur le port {a} n'a pas pu démarrer : {0}
it La pagina sicura (https) sulla porta {a} non è partita: {0}
rm La pagina segira (https) sin port {a} n'ha betg pudì partir: {0}
= Secure page for talking: https://<ip>:{a}/
de Sichere Seite zum Sprechen: https://<ip>:{a}/
fr Page sécurisée pour parler : https://<ip>:{a}/
it Pagina sicura per parlare: https://<ip>:{a}/
rm Pagina segira per discurrer: https://<ip>:{a}/
= Secure page now uses the Tailscale certificate (no browser warning on https://{a})
de Die sichere Seite benutzt jetzt das Tailscale-Zertifikat (keine Browser-Warnung auf https://{a})
fr La page sécurisée utilise maintenant le certificat Tailscale (pas d'avertissement sur https://{a})
it La pagina sicura usa ora il certificato Tailscale (nessun avviso del browser su https://{a})
rm La pagina segira dovra ussa il certificat Tailscale (nagin avertiment dal navigatur sin https://{a})
= Security check started ({a})
de Sicherheits-Prüfung gestartet ({a})
fr Contrôle de sécurité démarré ({a})
it Controllo di sicurezza avviato ({a})
rm Controlla da segirezza partida ({a})
= Self-healing: AI could not be loaded again: {0}
de Selbstheilung: KI liess sich nicht neu laden: {0}
fr Auto-réparation : impossible de recharger l'IA : {0}
it Autoriparazione: IA non ricaricabile: {0}
rm Autoreparatura: l'IA na sa lascha betg rechargiar: {0}
= Self-healing: restart failed: {0}
de Selbstheilung: Neustart fehlgeschlagen: {0}
fr Auto-réparation : échec du redémarrage : {0}
it Autoriparazione: riavvio non riuscito: {0}
rm Autoreparatura: restart betg reussì: {0}
= Self-healing: started again after «{a}»
de Selbstheilung: nach «{a}» wieder gestartet
fr Auto-réparation : redémarré après «{a}»
it Autoriparazione: riavviato dopo «{a}»
rm Autoreparatura: reavià suenter «{a}»
= Self-healing: the AI was stuck - loading it again
de Selbstheilung: die KI hing – sie wird neu geladen
fr Auto-réparation : l'IA était bloquée – rechargement
it Autoriparazione: l'IA era bloccata – viene ricaricata
rm Autoreparatura: l'IA era bloccada – ella vegn chargiada da nov
= Self-healing: {a} - no restart now ({b})
de Selbstheilung: {a} – jetzt kein Neustart ({b})
fr Auto-réparation : {a} – pas de redémarrage maintenant ({b})
it Autoriparazione: {a} – nessun riavvio ora ({b})
rm Autoreparatura: {a} – ussa nagin restart ({b})
= Self-healing: {a} - restarting MoveEye
de Selbstheilung: {a} – MoveEye startet neu
fr Auto-réparation : {a} – redémarrage de MoveEye
it Autoriparazione: {a} – riavvio di MoveEye
rm Autoreparatura: {a} – MoveEye vegn reavià
= Self-signed certificate created (browsers will show a warning once; import the .pem to remove it)
de Selbst signiertes Zertifikat erstellt (Browser warnen einmal; die .pem importieren, dann ist die Warnung weg)
fr Certificat autosigné créé (les navigateurs avertissent une fois ; importer le .pem pour l'éviter)
it Certificato autofirmato creato (i browser avvisano una volta; importare il .pem per toglierlo)
rm Certificat signà sez creà (ils navigaturs avertan ina giada; importar il .pem per l'evitar)
= Self-signed certificate created with Python (browsers will show a warning once)
de Selbst signiertes Zertifikat mit Python erstellt (Browser warnen einmal)
fr Certificat autosigné créé avec Python (les navigateurs avertissent une fois)
it Certificato autofirmato creato con Python (i browser avvisano una volta)
rm Certificat signà sez creà cun Python (ils navigaturs avertan ina giada)
= Sensor GPIO {0}: {1}
de Sensor GPIO {0}: {1}
fr Capteur GPIO {0} : {1}
it Sensore GPIO {0}: {1}
rm Sensur GPIO {0}: {1}
= Sensor «{0}»: back in range
de Sensor «{0}»: wieder in Reichweite
fr Capteur «{0}» : de nouveau à portée
it Sensore «{0}»: di nuovo a portata
rm Sensur «{0}»: puspè cuntanschibel
= Sensor «{0}»: motion - guests expected, no alarm
de Sensor «{0}»: Bewegung – Gäste erwartet, kein Alarm
fr Capteur «{0}» : mouvement – invités attendus, pas d'alarme
it Sensore «{0}»: movimento – ospiti attesi, nessun allarme
rm Sensur «{0}»: moviment – giasts spetgads, nagin alarm
= Sensor «{0}»: {1}{a}
de Sensor «{0}»: {1}{a}
fr Capteur «{0}» : {1}{a}
it Sensore «{0}»: {1}{a}
rm Sensur «{0}»: {1}{a}
= Sensors: {0}
de Sensoren: {0}
fr Capteurs : {0}
it Sensori: {0}
rm Sensurs: {0}
= Servo backend: {0}  ({a}, relays GPIO {b}){c}
de Servo-Ansteuerung: {0}  ({a}, Relais GPIO {b}){c}
fr Commande des servos : {0}  ({a}, relais GPIO {b}){c}
it Comando dei servo: {0}  ({a}, relè GPIO {b}){c}
rm Cumond dals servos: {0}  ({a}, relais GPIO {b}){c}
= Servo driver: {0}
de Servo-Treiber: {0}
fr Pilote des servos : {0}
it Driver dei servo: {0}
rm Driver dals servos: {0}
= Servo error: {0}
de Servo-Fehler: {0}
fr Erreur servo : {0}
it Errore servo: {0}
rm Errur dal servo: {0}
= Servo fault memory cleared ({a})
de Speicher der Servo-Störungen gelöscht ({a})
fr Mémoire des pannes servo effacée ({a})
it Memoria dei guasti servo cancellata ({a})
rm Memoria dals disturbis dals servos stizzada ({a})
= SERVO FAULT: {0}{a} - stopped, «Release» needed
de SERVO-STÖRUNG: {0}{a} – angehalten, «Freigeben» nötig
fr PANNE SERVO : {0}{a} – arrêté, «Libérer» nécessaire
it GUASTO SERVO: {0}{a} – fermato, serve «Rilascia»
rm DISTURBI DAL SERVO: {0}{a} – fermà, «Deliberar» necessari
= Servo maintenance done ({a}, {b})
de Servo-Wartung erledigt ({a}, {b})
fr Entretien des servos fait ({a}, {b})
it Manutenzione dei servo fatta ({a}, {b})
rm Mantegniment dals servos fatg ({a}, {b})
= Servo outputs off: {0}
de Servo-Ausgänge aus: {0}
fr Sorties servo désactivées : {0}
it Uscite servo spente: {0}
rm Sortidas dals servos deactivadas: {0}
= Servo safety check: {0}: {1}
de Sicherheitsprüfung der Servos: {0}: {1}
fr Contrôle de sécurité des servos : {0} : {1}
it Controllo di sicurezza dei servo: {0}: {1}
rm Controlla da segirezza dals servos: {0}: {1}
= Servo test: {a}
de Servo-Test: {a}
fr Test des servos : {a}
it Test dei servo: {a}
rm Test dals servos: {a}
= Servo type checked: {0}
de Servo-Typ geprüft: {0}
fr Type de servo contrôlé : {0}
it Tipo di servo controllato: {0}
rm Tip da servo controllà: {0}
= Servo type checked: {a}
de Servo-Typ geprüft: {a}
fr Type de servo contrôlé : {a}
it Tipo di servo controllato: {a}
rm Tip da servo controllà: {a}
= Servo type: pan {0}° {1}-{2} µs, tilt {3}° {4}-{5} µs
de Servo-Typ: Schwenk {0}° {1}-{2} µs, Neigung {3}° {4}-{5} µs
fr Type de servo : pan {0}° {1}-{2} µs, tilt {3}° {4}-{5} µs
it Tipo di servo: pan {0}° {1}-{2} µs, tilt {3}° {4}-{5} µs
rm Tip da servo: pan {0}° {1}-{2} µs, tilt {3}° {4}-{5} µs
= Servo type: {0}
de Servo-Typ: {0}
fr Type de servo : {0}
it Tipo di servo: {0}
rm Tip da servo: {0}
= Servos may move again ({0} is over)
de Servos dürfen wieder fahren ({0} ist vorbei)
fr Les servos peuvent de nouveau bouger ({0} terminé)
it I servo possono muoversi di nuovo ({0} finito)
rm Ils servos dastgan puspè sa mover ({0} è passà)
= Servos released ({a}){b}
de Servos freigegeben ({a}){b}
fr Servos libérés ({a}){b}
it Servo rilasciati ({a}){b}
rm Servos deliberads ({a}){b}
= Servos stopped: {0} - they move again by themselves
de Servos angehalten: {0} – sie bewegen sich von selbst wieder
fr Servos arrêtés : {0} – ils repartent tout seuls
it Servo fermati: {0} – ripartono da soli
rm Servos fermads: {0} – els sa movan puspè da sasez
= Setting «fuehrer_on» {0} -> {1} (Claude guide button · {a})
de Einstellung «fuehrer_on» {0} → {1} (Knopf vom Claude-Führer · {a})
fr Réglage «fuehrer_on» {0} → {1} (bouton du guide Claude · {a})
it Impostazione «fuehrer_on» {0} → {1} (pulsante guida Claude · {a})
rm Parameter «fuehrer_on» {0} → {1} (buttun dal guid da Claude · {a})
= Setting «{0}» {1} -> {2} (Blinki · {3})
de Einstellung «{0}» {1} → {2} (Blinki · {3})
fr Réglage «{0}» {1} → {2} (Blinki · {3})
it Impostazione «{0}» {1} → {2} (Blinki · {3})
rm Parameter «{0}» {1} → {2} (Blinki · {3})
= Setting «{0}» {1} -> {2} (Claude guide · {a})
de Einstellung «{0}» {1} → {2} (Claude-Führer · {a})
fr Réglage «{0}» {1} → {2} (guide Claude · {a})
it Impostazione «{0}» {1} → {2} (guida Claude · {a})
rm Parameter «{0}» {1} → {2} (guid da Claude · {a})
= Settings file could not be read ({a}) - the backup copy is used
de Einstellungsdatei nicht lesbar ({a}) – die Sicherungskopie wird benutzt
fr Fichier des réglages illisible ({a}) – la copie de sauvegarde est utilisée
it File delle impostazioni non leggibile ({a}) – si usa la copia di sicurezza
rm Datoteca da las configuraziuns betg legibla ({a}) – la copia da segirezza vegn duvrada
= Settings folder can be written again - settings saved
de Einstellungs-Ordner wieder beschreibbar – Einstellungen gespeichert
fr Dossier des réglages de nouveau accessible en écriture – réglages enregistrés
it Cartella delle impostazioni di nuovo scrivibile – impostazioni salvate
rm Ordinatur da las configuraziuns puspè scrivibel – configuraziuns memorisadas
= Settings folder could not be written ({a}) - running read-only with the settings in it
de Einstellungs-Ordner nicht beschreibbar ({a}) – Nur-Lese-Betrieb mit den vorhandenen Einstellungen
fr Dossier des réglages non accessible en écriture ({a}) – mode lecture seule avec les réglages présents
it Cartella delle impostazioni non scrivibile ({a}) – modalità sola lettura con le impostazioni presenti
rm Ordinatur da las configuraziuns betg scrivibel ({a}) – mo leger, cun las configuraziuns avant maun
= Settings imported (the previous ones are in motionwatch_settings.before_import.json)
de Einstellungen geladen (die vorherigen stehen in motionwatch_settings.before_import.json)
fr Réglages importés (les anciens sont dans motionwatch_settings.before_import.json)
it Impostazioni importate (le precedenti sono in motionwatch_settings.before_import.json)
rm Parameters importads (ils vegls èn en motionwatch_settings.before_import.json)
= Settings loaded from {0} ({1} values, {2} waypoints, {3} relays, {4} schedules)
de Einstellungen aus {0} geladen ({1} Werte, {2} Wegpunkte, {3} Relais, {4} Zeitpläne)
fr Réglages chargés depuis {0} ({1} valeurs, {2} points de passage, {3} relais, {4} programmes horaires)
it Impostazioni caricate da {0} ({1} valori, {2} punti di passaggio, {3} relè, {4} pianificazioni)
rm Parameters chargiads da {0} ({1} valurs, {2} puncts da passagi, {3} relais, {4} plans da temp)
= Settings migration (042): {0}
de Einstellungen übernehmen (042): {0}
fr Reprise des réglages (042) : {0}
it Migrazione impostazioni (042): {0}
rm Midada dals parameters (042): {0}
= Settings migration (135): {0}
de Einstellungen übernehmen (135): {0}
fr Reprise des réglages (135) : {0}
it Migrazione impostazioni (135): {0}
rm Midada dals parameters (135): {0}
= Settings migration (232): {0}
de Einstellungen übernehmen (232): {0}
fr Reprise des réglages (232) : {0}
it Migrazione impostazioni (232): {0}
rm Midada dals parameters (232): {0}
= Settings migration (577): {0}
de Einstellungen übernehmen (577): {0}
fr Reprise des réglages (577) : {0}
it Migrazione impostazioni (577): {0}
rm Midada dals parameters (577): {0}
= Settings migration (579a names): {0}
de Einstellungen übernehmen (579a, Namen): {0}
fr Reprise des réglages (579a, noms) : {0}
it Migrazione impostazioni (579a, nomi): {0}
rm Midada dals parameters (579a, nums): {0}
= Settings migration (579a): {0}
de Einstellungen übernehmen (579a): {0}
fr Reprise des réglages (579a) : {0}
it Migrazione impostazioni (579a): {0}
rm Midada dals parameters (579a): {0}
= Settings migration (599c): {0}
de Einstellungen übernehmen (599c): {0}
fr Reprise des réglages (599c) : {0}
it Migrazione impostazioni (599c): {0}
rm Midada dals parameters (599c): {0}
= Settings migration (620 v2 only): {0}
de Einstellungen übernehmen (620, nur v2): {0}
fr Reprise des réglages (620, v2 seulement) : {0}
it Migrazione impostazioni (620, solo v2): {0}
rm Midada dals parameters (620, mo v2): {0}
= Settings migration (639q): {0}
de Einstellungen übernehmen (639q): {0}
fr Reprise des réglages (639q) : {0}
it Migrazione impostazioni (639q): {0}
rm Midada dals parameters (639q): {0}
= Settings migration (639r): {0}
de Einstellungen übernehmen (639r): {0}
fr Reprise des réglages (639r) : {0}
it Migrazione impostazioni (639r): {0}
rm Midada dals parameters (639r): {0}
= Settings migration (639zh): {0}
de Einstellungen übernehmen (639zh): {0}
fr Reprise des réglages (639zh) : {0}
it Migrazione impostazioni (639zh): {0}
rm Midada dals parameters (639zh): {0}
= Settings migration (639zzb): {0}
de Einstellungen übernehmen (639zzb): {0}
fr Reprise des réglages (639zzb) : {0}
it Migrazione impostazioni (639zzb): {0}
rm Midada dals parameters (639zzb): {0}
= Settings migration (639zzzi): {0}
de Einstellungen übernehmen (639zzzi): {0}
fr Reprise des réglages (639zzzi) : {0}
it Migrazione impostazioni (639zzzi): {0}
rm Midada dals parameters (639zzzi): {0}
= Settings migration (639zzzzc): {0}
de Einstellungen übernehmen (639zzzzc): {0}
fr Reprise des réglages (639zzzzc) : {0}
it Migrazione impostazioni (639zzzzc): {0}
rm Midada dals parameters (639zzzzc): {0}
= Settings migration (639zzzzu): {0}
de Einstellungen übernehmen (639zzzzu): {0}
fr Reprise des réglages (639zzzzu) : {0}
it Migrazione impostazioni (639zzzzu): {0}
rm Midada dals parameters (639zzzzu): {0}
= Settings migration (639zzzzzzzzzzzzzn): {0}
de Einstellungen übernehmen (639zzzzzzzzzzzzzn): {0}
fr Reprise des réglages (639zzzzzzzzzzzzzn) : {0}
it Migrazione impostazioni (639zzzzzzzzzzzzzn): {0}
rm Midada dals parameters (639zzzzzzzzzzzzzn): {0}
= Settings migration (light): {0}
de Einstellungen übernehmen (Licht): {0}
fr Reprise des réglages (lumière) : {0}
it Migrazione impostazioni (luce): {0}
rm Midada dals parameters (glisch): {0}
= Settings migration (packages): {0}
de Einstellungen übernehmen (Pakete): {0}
fr Reprise des réglages (paquets) : {0}
it Migrazione impostazioni (pacchetti): {0}
rm Midada dals parameters (pachets): {0}
= Settings migration (servo type): {0}
de Einstellungen übernehmen (Servo-Typ): {0}
fr Reprise des réglages (type de servo) : {0}
it Migrazione impostazioni (tipo di servo): {0}
rm Midada dals parameters (tip da servo): {0}
= Settings migration ({0}): {1}
de Einstellungen übernehmen ({0}): {1}
fr Reprise des réglages ({0}) : {1}
it Migrazione impostazioni ({0}): {1}
rm Midada dals parameters ({0}): {1}
= Settings migration: {0}
de Einstellungen übernehmen: {0}
fr Reprise des réglages : {0}
it Migrazione impostazioni: {0}
rm Midada dals parameters: {0}
= Settings of an older version taken over: buttons with a PIN only switch on
de Einstellungen einer älteren Version übernommen: Tasten schalten mit PIN nur ein
fr Réglages d'une version plus ancienne repris : avec un PIN, les touches ne font qu'activer
it Impostazioni di una versione precedente riprese: con un PIN i tasti attivano soltanto
rm Parameters d'ina versiun pli veglia surpigliads: cun PIN activeschan las tastas mo
= Settings of an older version taken over: guest page shows version 2 again (only version 2 from now on)
de Einstellungen einer älteren Version übernommen: Gästeseite zeigt wieder Version 2 (ab jetzt nur noch Version 2)
fr Réglages d'une version plus ancienne repris : la page invités montre de nouveau la version 2 (désormais seulement la version 2)
it Impostazioni di una versione precedente riprese: la pagina ospiti mostra di nuovo la versione 2 (d'ora in poi solo la versione 2)
rm Parameters d'ina versiun pli veglia surpigliads: la pagina per giasts mussa puspè la versiun 2 (davent d'ussa mo la versiun 2)
= Settings of an older version taken over: network cameras removed once ({0})
de Einstellungen einer älteren Version übernommen: Netzwerk-Kameras einmal entfernt ({0})
fr Réglages d'une version plus ancienne repris : caméras réseau supprimées une fois ({0})
it Impostazioni di una versione precedente riprese: camere di rete rimosse una volta ({0})
rm Parameters d'ina versiun pli veglia surpigliads: cameras da rait allontanadas ina giada ({0})
= Settings of an older version taken over: speech speed 1.15 (the new factory value)
de Einstellungen einer älteren Version übernommen: Sprechtempo 1.15 (neuer Wert ab Werk)
fr Réglages d'une version plus ancienne repris : vitesse de parole 1.15 (nouvelle valeur d'usine)
it Impostazioni di una versione precedente riprese: velocità della voce 1.15 (nuovo valore di fabbrica)
rm Parameters d'ina versiun pli veglia surpigliads: sveltezza da discurrer 1.15 (nova valur da fabrica)
= Settings of an older version taken over: updates «{0}»
de Einstellungen einer älteren Version übernommen: Updates «{0}»
fr Réglages d'une version plus ancienne repris : mises à jour «{0}»
it Impostazioni di una versione precedente riprese: aggiornamenti «{0}»
rm Parameters d'ina versiun pli veglia surpigliads: actualisaziuns «{0}»
= Settings of an older version taken over: window to the past {0}
de Einstellungen einer älteren Version übernommen: Zeitfenster {0}
fr Réglages d'une version plus ancienne repris : fenêtre sur le passé {0}
it Impostazioni di una versione precedente riprese: finestra sul passato {0}
rm Parameters d'ina versiun pli veglia surpigliads: fanestra en il passà {0}
= Settings of an older version taken over: {0} trusted devices with an own device id
de Einstellungen einer älteren Version übernommen: {0} vertraute Geräte mit eigener Geräte-Nummer
fr Réglages d'une version plus ancienne repris : {0} appareils de confiance avec leur propre identifiant
it Impostazioni di una versione precedente riprese: {0} dispositivi fidati con un proprio ID
rm Parameters d'ina versiun pli veglia surpigliads: {0} apparats da confidenza cun atgna ID
= Settings of an older version taken over: {a}
de Einstellungen einer älteren Version übernommen: {a}
fr Réglages d'une version plus ancienne repris : {a}
it Impostazioni di una versione precedente riprese: {a}
rm Parameters d'ina versiun pli veglia surpigliads: {a}
= Settings: {0} could not be set ({1})
de Einstellungen: {0} liess sich nicht setzen ({1})
fr Réglages : impossible de régler {0} ({1})
it Impostazioni: {0} non impostabile ({1})
rm Parameters: {0} na sa lascha betg metter ({1})
= Setup assistant finished{a}
de Einrichtungs-Assistent fertig{a}
fr Assistant de configuration terminé{a}
it Assistente di configurazione finito{a}
rm Assistent d'endrizzar terminà{a}
= Setup guide finished ({a}, {0} steps done, {b})
de Einrichtungs-Führung fertig ({a}, {0} Schritte erledigt, {b})
fr Guide de configuration terminé ({a}, {0} étapes faites, {b})
it Guida alla configurazione finita ({a}, {0} passi fatti, {b})
rm Guid d'endrizzar terminà ({a}, {0} pass fatgs, {b})
= Setup guide paused - continue later ({a})
de Einrichtungs-Führung pausiert – später weiter ({a})
fr Guide de configuration en pause – à continuer plus tard ({a})
it Guida alla configurazione in pausa – continua più tardi ({a})
rm Guid d'endrizzar en pausa – cuntinuar pli tard ({a})
= Setup guide started ({a}, {b})
de Einrichtungs-Führung gestartet ({a}, {b})
fr Guide de configuration démarré ({a}, {b})
it Guida alla configurazione avviata ({a}, {b})
rm Guid d'endrizzar partì ({a}, {b})
= Shared video: faces made unrecognisable ({0} regions in {1} pictures)
de Geteiltes Video: Gesichter unkenntlich gemacht ({0} Stellen in {1} Bildern)
fr Vidéo partagée : visages rendus méconnaissables ({0} zones sur {1} images)
it Video condiviso: volti resi irriconoscibili ({0} aree in {1} immagini)
rm Video partì: vischs rendids nunenconuschibels ({0} lieus en {1} maletgs)
= Shortcut from {0}: disarm refused ({1})
de Kurzbefehl von {0}: Schutz ausschalten abgelehnt ({1})
fr Raccourci depuis {0} : désactivation refusée ({1})
it Comando rapido da {0}: disattivazione rifiutata ({1})
rm Cumond curt da {0}: deactivar la protecziun refusà ({1})
= Shortcut from {0}: {a}
de Kurzbefehl von {0}: {a}
fr Raccourci depuis {0} : {a}
it Comando rapido da {0}: {a}
rm Cumond curt da {0}: {a}
= Shutdown failed: {a}
de Ausschalten fehlgeschlagen: {a}
fr Échec de l'arrêt : {a}
it Spegnimento non riuscito: {a}
rm Deactivar betg reussì: {a}
= Shutter: test inbox failed: {0}
de Auslöser: Test-Postfach fehlgeschlagen: {0}
fr Déclencheur : échec de la boîte de test : {0}
it Scatto: casella di prova non riuscita: {0}
rm Deliberader: chascha da test betg reussida: {0}
= Shutter: {a} caught {0} (+{1}) - alarm into the test inbox
de Auslöser: {a} hat {0} erwischt (+{1}) – Alarm ins Test-Postfach
fr Déclencheur : {a} a attrapé {0} (+{1}) – alarme dans la boîte de test
it Scatto: {a} ha preso {0} (+{1}) – allarme nella casella di prova
rm Deliberader: {a} ha tschiffà {0} (+{1}) – alarm en la chascha da test
= Shutter: {a} missed - counted as a false alarm
de Auslöser: {a} verfehlt – zählt als Fehlalarm
fr Déclencheur : {a} a raté – compte comme fausse alarme
it Scatto: {a} ha mancato – conta come falso allarme
rm Deliberader: {a} ha manchentà – dumbra sco fals alarm
= Shutting down the Pi ({a})
de Der Pi wird ausgeschaltet ({a})
fr Arrêt du Pi ({a})
it Spegnimento del Pi ({a})
rm Il Pi vegn deactivà ({a})
= Sightings could not be saved: {0}
de Sichtungen konnten nicht gespeichert werden: {0}
fr Observations impossibles à enregistrer : {0}
it Avvistamenti non salvati: {0}
rm Observaziuns betg memorisadas: {0}
= Simple / Expert now applies everywhere: Expert (a page was on Expert before)
de Einfach / Experte gilt jetzt überall: Experte (eine Seite stand vorher auf Experte)
fr Simple / Expert vaut maintenant partout : Expert (une page était déjà sur Expert)
it Semplice / Esperto vale ora ovunque: Esperto (una pagina era già su Esperto)
rm Simpel / Expert vala ussa dapertut: Expert (ina pagina era gia sin Expert)
= Simulated UPS HAT (simulator): battery {0} V, {1} %
de Nachgestellter UPS HAT (Simulator): Akku {0} V, {1} %
fr UPS HAT simulé (simulateur) : batterie {0} V, {1} %
it UPS HAT simulato (simulatore): batteria {0} V, {1} %
rm UPS HAT simulà (simulatur): accu {0} V, {1} %
= SIMULATION OFF ({a}) - back to the real hardware
de SIMULATION AUS ({a}) – zurück zur echten Hardware
fr SIMULATION DÉSACTIVÉE ({a}) – retour au vrai matériel
it SIMULAZIONE SPENTA ({a}) – ritorno all'hardware vero
rm SIMULAZIUN DEACTIVADA ({a}) – enavos a la vaira hardware
= Simulation off: {0} settings of the simulation not taken over yet (question on the page)
de Simulation aus: {0} Einstellungen der Simulation noch nicht übernommen (Frage auf der Seite)
fr Simulation désactivée : {0} réglages de la simulation pas encore repris (question sur la page)
it Simulazione spenta: {0} impostazioni della simulazione non ancora riprese (domanda sulla pagina)
rm Simulaziun deactivada: {0} parameters da la simulaziun anc betg surpigliads (dumonda sin la pagina)
= SIMULATION ON ({a}) - {0}
de SIMULATION EIN ({a}) – {0}
fr SIMULATION ACTIVÉE ({a}) – {0}
it SIMULAZIONE ATTIVA ({a}) – {0}
rm SIMULAZIUN ACTIVADA ({a}) – {0}
= Simulation: CPU saving off
de Simulation: Prozessor-Sparen aus
fr Simulation : économie de processeur désactivée
it Simulazione: risparmio CPU spento
rm Simulaziun: spargnar processur deactivà
= Simulation: no recordings
de Simulation: keine Aufnahmen
fr Simulation : pas d'enregistrements
it Simulazione: nessuna registrazione
rm Simulaziun: naginas registraziuns
= Simulation: vehicle switched on in the simulator (driven with the second stick)
de Simulation: Fahrzeug im Simulator eingeschaltet (mit dem zweiten Stick gefahren)
fr Simulation : véhicule activé dans le simulateur (piloté avec le deuxième stick)
it Simulazione: veicolo attivato nel simulatore (guidato con il secondo stick)
rm Simulaziun: vehichel activà en il simulatur (manischà cun il segund stick)
= Simulation: {0}
de Simulation: {0}
fr Simulation : {0}
it Simulazione: {0}
rm Simulaziun: {0}
= Simulation: {0} pictures per second
de Simulation: {0} Bilder pro Sekunde
fr Simulation : {0} images par seconde
it Simulazione: {0} immagini al secondo
rm Simulaziun: {0} maletgs per secunda
= Simulator backup deleted: {0}
de Simulator-Sicherung gelöscht: {0}
fr Sauvegarde du simulateur supprimée : {0}
it Backup del simulatore eliminato: {0}
rm Copia da segirezza dal simulatur stizzada: {0}
= Simulator backup not stored: {a}
de Simulator-Sicherung nicht gespeichert: {a}
fr Sauvegarde du simulateur non enregistrée : {a}
it Backup del simulatore non salvato: {a}
rm Copia da segirezza dal simulatur betg memorisada: {a}
= Simulator backup stored ({a}): {0}, {1} kB, {2} files
de Simulator-Sicherung gespeichert ({a}): {0}, {1} kB, {2} Dateien
fr Sauvegarde du simulateur enregistrée ({a}) : {0}, {1} ko, {2} fichiers
it Backup del simulatore salvato ({a}): {0}, {1} kB, {2} file
rm Copia da segirezza dal simulatur memorisada ({a}): {0}, {1} kB, {2} datotecas
= Simulator backup: copy to the backup ({0}) failed: {1}
de Simulator-Sicherung: Kopie in die Sicherung ({0}) fehlgeschlagen: {1}
fr Sauvegarde du simulateur : échec de la copie vers la sauvegarde ({0}) : {1}
it Backup del simulatore: copia nel backup ({0}) non riuscita: {1}
rm Copia da segirezza dal simulatur: copiar en la copia ({0}) betg reussì: {1}
= Simulator buttons: {0}: {1}
de Tasten des Simulators: {0}: {1}
fr Touches du simulateur : {0} : {1}
it Tasti del simulatore: {0}: {1}
rm Tastas dal simulatur: {0}: {1}
= Simulator chosen by hand: {a} ({b}) - it stays until a new choice
de Simulator von Hand gewählt: {a} ({b}) – er bleibt bis zu einer neuen Wahl
fr Simulateur choisi à la main : {a} ({b}) – il reste jusqu'à un nouveau choix
it Simulatore scelto a mano: {a} ({b}) – resta fino a una nuova scelta
rm Simulatur tschernì a maun: {a} ({b}) – el resta fin ad ina nova tscherna
= Simulator connected through the tunnel from {0} (line {1})
de Simulator durch den Tunnel verbunden von {0} (Leitung {1})
fr Simulateur connecté par le tunnel depuis {0} (ligne {1})
it Simulatore collegato tramite tunnel da {0} (linea {1})
rm Simulatur collià tras il tunnel da {0} (lingia {1})
= Simulator connected: {0} ({1} cameras{a})
de Simulator verbunden: {0} ({1} Kameras{a})
fr Simulateur connecté : {0} ({1} caméras{a})
it Simulatore collegato: {0} ({1} camere{a})
rm Simulatur collià: {0} ({1} cameras{a})
= Simulator found automatically: {0} - address {1} taken over
de Simulator automatisch gefunden: {0} – Adresse {1} übernommen
fr Simulateur trouvé automatiquement : {0} – adresse {1} reprise
it Simulatore trovato automaticamente: {0} – indirizzo {1} ripreso
rm Simulatur chattà automaticamain: {0} – adressa {1} surpigliada
= Simulator found in the network: {0} on {1}
de Simulator im Netz gefunden: {0} auf {1}
fr Simulateur trouvé sur le réseau : {0} sur {1}
it Simulatore trovato in rete: {0} su {1}
rm Simulatur chattà en la rait: {0} sin {1}
= Simulator intern stopped ({a}){b}{c}
de Simulator intern gestoppt ({a}){b}{c}
fr Simulateur interne arrêté ({a}){b}{c}
it Simulatore interno fermato ({a}){b}{c}
rm Simulatur intern fermà ({a}){b}{c}
= Simulator intern {0} started on this Pi ({a}, port {1}, nice {2}, {b}){c}
de Simulator intern {0} auf diesem Pi gestartet ({a}, Port {1}, nice {2}, {b}){c}
fr Simulateur interne {0} démarré sur ce Pi ({a}, port {1}, nice {2}, {b}){c}
it Simulatore interno {0} avviato su questo Pi ({a}, porta {1}, nice {2}, {b}){c}
rm Simulatur intern {0} partì sin quest Pi ({a}, port {1}, nice {2}, {b}){c}
= Simulator intern: stopped by the guard - {a} (MoveEye's detection goes first)
de Simulator intern: vom Wächter gestoppt – {a} (die Erkennung von MoveEye geht vor)
fr Simulateur interne : arrêté par le gardien – {a} (la détection de MoveEye passe d'abord)
it Simulatore interno: fermato dal guardiano – {a} (il rilevamento di MoveEye ha la precedenza)
rm Simulatur intern: fermà dal guardian – {a} (la renconuschientscha da MoveEye ha prioritad)
= Simulator restored from {0} ({a}); its state before: {b}
de Simulator aus {0} wiederhergestellt ({a}); sein Stand vorher: {b}
fr Simulateur restauré depuis {0} ({a}) ; son état avant : {b}
it Simulatore ripristinato da {0} ({a}); il suo stato prima: {b}
rm Simulatur restaurà or da {0} ({a}); ses stadi avant: {b}
= Simulator search in {0}: {1} found ({2} addresses in {3} s)
de Simulator-Suche in {0}: {1} gefunden ({2} Adressen in {3} s)
fr Recherche du simulateur dans {0} : {1} trouvé(s) ({2} adresses en {3} s)
it Ricerca simulatore in {0}: {1} trovato/i ({2} indirizzi in {3} s)
rm Tschertga dal simulatur en {0}: {1} chattà(ds) ({2} adressas en {3} s)
= Simulator search: port {0}/udp not usable ({1})
de Simulator-Suche: Port {0}/udp nicht benutzbar ({1})
fr Recherche du simulateur : port {0}/udp inutilisable ({1})
it Ricerca simulatore: porta {0}/udp non utilizzabile ({1})
rm Tschertga dal simulatur: port {0}/udp betg duvrabel ({1})
= Simulator servo values: {0}: {1}
de Servo-Werte des Simulators: {0}: {1}
fr Valeurs servo du simulateur : {0} : {1}
it Valori servo del simulatore: {0}: {1}
rm Valurs dals servos dal simulatur: {0}: {1}
= Simulator set to {0} (web)
de Simulator auf {0} gesetzt (Web)
fr Simulateur réglé sur {0} (web)
it Simulatore impostato su {0} (web)
rm Simulatur mess sin {0} (web)
= Simulator set to {0} (window)
de Simulator auf {0} gesetzt (Fenster)
fr Simulateur réglé sur {0} (fenêtre)
it Simulatore impostato su {0} (finestra)
rm Simulatur mess sin {0} (fanestra)
= Simulator test: internet gone
de Simulator-Test: Internet weg
fr Test du simulateur : Internet coupé
it Test del simulatore: Internet assente
rm Test dal simulatur: internet davent
= Simulator test: network back
de Simulator-Test: Netz wieder da
fr Test du simulateur : réseau revenu
it Test del simulatore: rete tornata
rm Test dal simulatur: rait puspè qua
= Simulator test: Wi-Fi gone
de Simulator-Test: WLAN weg
fr Test du simulateur : Wi-Fi coupé
it Test del simulatore: Wi-Fi assente
rm Test dal simulatur: Wi-Fi davent
= Simulator thermal camera: {0} ({1}° × {2}°, {3} fps)
de Wärmebildkamera des Simulators: {0} ({1}° × {2}°, {3} Bilder/s)
fr Caméra thermique du simulateur : {0} ({1}° × {2}°, {3} images/s)
it Termocamera del simulatore: {0} ({1}° × {2}°, {3} fps)
rm Camera termica dal simulatur: {0} ({1}° × {2}°, {3} maletgs/s)
= Simulator updates: {a} (set in MoveEye)
de Simulator-Updates: {a} (in MoveEye eingestellt)
fr Mises à jour du simulateur : {a} (réglé dans MoveEye)
it Aggiornamenti del simulatore: {a} (impostato in MoveEye)
rm Actualisaziuns dal simulatur: {a} (tschernì en MoveEye)
= Simulator values ended - the real sensors and the real clock apply again
de Simulator-Werte beendet – es gelten wieder die echten Sensoren und die echte Uhr
fr Fin des valeurs du simulateur – les vrais capteurs et la vraie heure valent de nouveau
it Valori del simulatore terminati – valgono di nuovo i sensori e l'ora veri
rm Valurs dal simulatur terminadas – ils vairs sensurs e la vaira ura valan puspè
= Simulator values: battery, clock, place, weather and Pi temperature come from the simulator
de Simulator-Werte: Akku, Uhr, Ort, Wetter und Pi-Temperatur kommen aus dem Simulator
fr Valeurs du simulateur : batterie, horloge, lieu, météo et température du Pi viennent du simulateur
it Valori del simulatore: batteria, ora, luogo, meteo e temperatura del Pi vengono dal simulatore
rm Valurs dal simulatur: accu, ura, lieu, aura e temperatura dal Pi vegnan dal simulatur
= Simulator {0} answers again
de Simulator {0} antwortet wieder
fr Le simulateur {0} répond de nouveau
it Il simulatore {0} risponde di nuovo
rm Simulatur {0} respunda puspè
= Simulator {0} does not answer - MoveEye stays with it{a}
de Simulator {0} antwortet nicht – MoveEye bleibt bei ihm{a}
fr Le simulateur {0} ne répond pas – MoveEye reste avec lui{a}
it Il simulatore {0} non risponde – MoveEye resta con lui{a}
rm Simulatur {0} na respunda betg – MoveEye resta tar el{a}
= Simulator {0} released - {1} {2} taken over (the tunnel stays open)
de Simulator {0} freigegeben – {1} {2} übernommen (der Tunnel bleibt offen)
fr Simulateur {0} libéré – {1} {2} repris (le tunnel reste ouvert)
it Simulatore {0} rilasciato – {1} {2} ripreso (il tunnel resta aperto)
rm Simulatur {0} deliberà – {1} {2} surpiglià (il tunnel resta avert)
= Simulator {0}: the same computer has a new address - {a}
de Simulator {0}: derselbe Computer hat eine neue Adresse – {a}
fr Simulateur {0} : le même ordinateur a une nouvelle adresse – {a}
it Simulatore {0}: lo stesso computer ha un nuovo indirizzo – {a}
rm Simulatur {0}: il medem computer ha ina nova adressa – {a}
= Simulator {0}: {a} ({1}) - the simulator stays the same
de Simulator {0}: {a} ({1}) – es bleibt derselbe Simulator
fr Simulateur {0} : {a} ({1}) – le simulateur reste le même
it Simulatore {0}: {a} ({1}) – il simulatore resta lo stesso
rm Simulatur {0}: {a} ({1}) – il simulatur resta il medem
= Simulator: lens cleaned
de Simulator: Linse geputzt
fr Simulateur : objectif nettoyé
it Simulatore: obiettivo pulito
rm Simulatur: lentiglia nettegiada
= Simulator: lens dirty (drops / fog, {0} % covered) - «Clean lens» in the simulator
de Simulator: Linse schmutzig (Tropfen / beschlagen, {0} % verdeckt) – «Linse putzen» im Simulator
fr Simulateur : objectif sale (gouttes / buée, {0} % couvert) – «Nettoyer l'objectif» dans le simulateur
it Simulatore: obiettivo sporco (gocce / appannato, {0} % coperto) – «Pulisci obiettivo» nel simulatore
rm Simulatur: lentiglia tschuffa (guts / appannada, {0} % cuvert) – «Nettegiar la lentiglia» en il simulatur
= Simulator: the wide camera is not built in (blind cover) - no overview of the head
de Simulator: die Weitwinkel-Kamera ist nicht eingebaut (Blinddeckel) – keine Übersicht für den Kopf
fr Simulateur : la caméra grand angle n'est pas montée (cache) – pas de vue d'ensemble pour la tête
it Simulatore: la camera grandangolare non è montata (coperchio cieco) – nessuna panoramica per la testa
rm Simulatur: la camera da grond angul n'è betg montada (cuvertgel) – nagina survista per il chau
= Simulator: the wide camera is on the mast again - no longer the overview of the head
de Simulator: die Weitwinkel-Kamera ist wieder am Mast – keine Übersicht mehr für den Kopf
fr Simulateur : la caméra grand angle est de nouveau sur le mât – plus de vue d'ensemble pour la tête
it Simulatore: la camera grandangolare è di nuovo sul palo – non più panoramica per la testa
rm Simulatur: la camera da grond angul è puspè vi dal mast – nagina survista pli per il chau
= Simulator: the wide camera sits on the device ({0}) - it steers the head as overview
de Simulator: die Weitwinkel-Kamera sitzt am Gerät ({0}) – sie führt den Kopf als Übersicht
fr Simulateur : la caméra grand angle est sur l'appareil ({0}) – elle guide la tête comme vue d'ensemble
it Simulatore: la camera grandangolare è sul dispositivo ({0}) – guida la testa come panoramica
rm Simulatur: la camera da grond angul è vi da l'apparat ({0}) – ella maina il chau sco survista
= Simulator: update {0} -> {1} started by itself
de Simulator: Update {0} → {1} von selbst gestartet
fr Simulateur : mise à jour {0} → {1} lancée toute seule
it Simulatore: aggiornamento {0} → {1} avviato da solo
rm Simulatur: actualisaziun {0} → {1} partida da sasez
= Simulator: {0} {1}
de Simulator: {0} {1}
fr Simulateur : {0} {1}
it Simulatore: {0} {1}
rm Simulatur: {0} {1}
= Siren held back ({a}): simulation / game / drill - into the test inbox
de Sirene zurückgehalten ({a}): Simulation / Spiel / Übung – ins Test-Postfach
fr Sirène retenue ({a}) : simulation / jeu / exercice – dans la boîte de test
it Sirena trattenuta ({a}): simulazione / gioco / esercitazione – nella casella di prova
rm Sirena retegnida ({a}): simulaziun / gieu / exercizi – en la chascha da test
= Siren started from the push message ({a})
de Sirene aus der Push-Nachricht gestartet ({a})
fr Sirène déclenchée depuis le message push ({a})
it Sirena avviata dal messaggio push ({a})
rm Sirena activada dal messadi push ({a})
= Siren stopped (Blinki · {0}){a}
de Sirene gestoppt (Blinki · {0}){a}
fr Sirène arrêtée (Blinki · {0}){a}
it Sirena fermata (Blinki · {0}){a}
rm Sirena fermada (Blinki · {0}){a}
= Sleep until {0} ({a}, {b}) - RTC wake alarm set, shutting down
de Schlafen bis {0} ({a}, {b}) – Weckzeit gestellt, der Pi schaltet aus
fr Veille jusqu'à {0} ({a}, {b}) – réveil RTC réglé, arrêt
it Sospensione fino alle {0} ({a}, {b}) – sveglia RTC impostata, spegnimento
rm Durmir fin las {0} ({a}, {b}) – svegliarin RTC mess, il Pi sa deactivescha
= Sleep: wake-up check: {0}
de Schlafen: Prüfung der Weckzeit: {0}
fr Veille : contrôle du réveil : {0}
it Sospensione: controllo del risveglio: {0}
rm Durmir: controlla dal svegliar: {0}
= Sleep: {0}
de Schlafen: {0}
fr Veille : {0}
it Sospensione: {0}
rm Durmir: {0}
= Sleep: {a}
de Schlafen: {a}
fr Veille : {a}
it Sospensione: {a}
rm Durmir: {a}
= SmallTV added: {0} ({1}, {a})
de SmallTV hinzugefügt: {0} ({1}, {a})
fr SmallTV ajouté : {0} ({1}, {a})
it SmallTV aggiunto: {0} ({1}, {a})
rm SmallTV agiuntà: {0} ({1}, {a})
= SmallTV removed: {0} ({a})
de SmallTV entfernt: {0} ({a})
fr SmallTV supprimé : {0} ({a})
it SmallTV rimosso: {0} ({a})
rm SmallTV allontanà: {0} ({a})
= SmallTV search: {0} found in {a}
de SmallTV-Suche: {0} gefunden in {a}
fr Recherche SmallTV : {0} trouvé(s) dans {a}
it Ricerca SmallTV: {0} trovato/i in {a}
rm Tschertga da SmallTV: {0} chattà(ds) en {a}
= SmallTV {0}: about {1} pictures/day (live picture and rotation {a})
de SmallTV {0}: etwa {1} Bilder/Tag (Live-Bild und Wechsel {a})
fr SmallTV {0} : environ {1} images/jour (image en direct et rotation {a})
it SmallTV {0}: circa {1} immagini/giorno (immagine live e rotazione {a})
rm SmallTV {0}: var {1} maletgs/di (maletg live e rotaziun {a})
= SmallTV {0}: not reachable ({1})
de SmallTV {0}: nicht erreichbar ({1})
fr SmallTV {0} : injoignable ({1})
it SmallTV {0}: non raggiungibile ({1})
rm SmallTV {0}: betg cuntanschibel ({1})
= SmallTV {0}: picture not sent ({a})
de SmallTV {0}: Bild nicht gesendet ({a})
fr SmallTV {0} : image non envoyée ({a})
it SmallTV {0}: immagine non inviata ({a})
rm SmallTV {0}: maletg betg tramess ({a})
= SmallTV: alarm picture ({a} {b})
de SmallTV: Alarmbild ({a} {b})
fr SmallTV : image d'alarme ({a} {b})
it SmallTV: immagine d'allarme ({a} {b})
rm SmallTV: maletg d'alarm ({a} {b})
= SmallTV: virtual display of the simulator {a}
de SmallTV: virtueller Bildschirm des Simulators {a}
fr SmallTV : écran virtuel du simulateur {a}
it SmallTV: schermo virtuale del simulatore {a}
rm SmallTV: visur virtual dal simulatur {a}
= SmallTV: {0}
de SmallTV: {0}
fr SmallTV: {0}
it SmallTV: {0}
rm SmallTV: {0}
= Smart round over {0} directions: {a}
de Kluge Runde über {0} Richtungen: {a}
fr Ronde intelligente sur {0} directions : {a}
it Giro intelligente su {0} direzioni: {a}
rm Runda perderta sur {0} direcziuns: {a}
= SMS failed: {a}
de SMS fehlgeschlagen: {a}
fr Échec du SMS : {a}
it SMS non riuscito: {a}
rm SMS betg reussì: {a}
= SMS sent
de SMS gesendet
fr SMS envoyé
it SMS inviato
rm SMS tramess
= Sneeze recognised (today {0}×){a}
de Niesen erkannt (heute {0}×){a}
fr Éternuement reconnu ({0}× aujourd'hui){a}
it Starnuto riconosciuto (oggi {0}×){a}
rm Stranidada renconuschida (oz {0}×){a}
= Solar meter (INA219): address {0} is the servo board - set to {1}
de Solar-Messer (INA219): Adresse {0} gehört der Servo-Platine – auf {1} gestellt
fr Compteur solaire (INA219) : l'adresse {0} est celle de la carte servo – réglé sur {1}
it Misuratore solare (INA219): l'indirizzo {0} è della scheda servo – impostato su {1}
rm Mesirader solar (INA219): l'adressa {0} è quella da la platina dals servos – mess sin {1}
= Solar meter (INA219): shunt set to the new standard 0.01 Ohm (Gravity INA219)
de Solar-Messer (INA219): Shunt auf den neuen Standard 0.01 Ohm gestellt (Gravity INA219)
fr Compteur solaire (INA219) : shunt réglé sur le nouveau standard 0.01 ohm (Gravity INA219)
it Misuratore solare (INA219): shunt impostato sul nuovo standard 0.01 ohm (Gravity INA219)
rm Mesirader solar (INA219): shunt mess sin il nov standard 0.01 ohm (Gravity INA219)
= Solar: {0}
de Solar: {0}
fr Solaire : {0}
it Solare: {0}
rm Solar: {0}
= Something big at the ground, {0}, about {1} m long - warm and moving (night): a crawling person? (pre-alarm)
de Etwas Grosses am Boden, {0}, etwa {1} m lang – warm und bewegt sich (Nacht): kriechende Person? (Voralarm)
fr Quelque chose de grand au sol, {0}, environ {1} m de long – chaud et en mouvement (nuit) : une personne qui rampe ? (pré-alarme)
it Qualcosa di grande a terra, {0}, lungo circa {1} m – caldo e in movimento (notte): una persona che striscia? (preallarme)
rm Insatge grond giun plaun, {0}, var {1} m lung – chaud ed en moviment (notg): ina persuna che rampigna? (prealarm)
= SOS lamp off (time is over)
de SOS-Lampe aus (Zeit ist um)
fr Lampe SOS éteinte (temps écoulé)
it Lampada SOS spenta (tempo scaduto)
rm Lampa SOS stizzada (temp è passà)
= SOS lamp off ({a}) - the light is as before
de SOS-Lampe aus ({a}) – das Licht ist wie vorher
fr Lampe SOS éteinte ({a}) – la lumière est comme avant
it Lampada SOS spenta ({a}) – la luce è come prima
rm Lampa SOS stizzada ({a}) – la glisch è sco avant
= SOS lamp on ({a})
de SOS-Lampe an ({a})
fr Lampe SOS allumée ({a})
it Lampada SOS accesa ({a})
rm Lampa SOS activada ({a})
= SOS push: {0}
de SOS-Push: {0}
fr Push SOS : {0}
it Push SOS: {0}
rm Push SOS: {0}
= Sound could not be added: {0}
de Ton konnte nicht hinzugefügt werden: {0}
fr Impossible d'ajouter le son : {0}
it Suono non aggiunto: {0}
rm Tun betg agiuntà: {0}
= Sound could not be added: {a}
de Ton konnte nicht hinzugefügt werden: {a}
fr Impossible d'ajouter le son : {a}
it Suono non aggiunto: {a}
rm Tun betg agiuntà: {a}
= Sound recognition model loaded ({0} kB)
de Modell für die Geräusch-Erkennung geladen ({0} kB)
fr Modèle de reconnaissance des sons chargé ({0} ko)
it Modello di riconoscimento suoni caricato ({0} kB)
rm Model da renconuscher tuns chargià ({0} kB)
= Sound recognition: runtime installed
de Geräusch-Erkennung: Laufzeit installiert
fr Reconnaissance des sons : moteur installé
it Riconoscimento suoni: runtime installato
rm Renconuschientscha da tuns: runtime installà
= Sound recognition: {a}
de Geräusch-Erkennung: {a}
fr Reconnaissance des sons : {a}
it Riconoscimento suoni: {a}
rm Renconuschientscha da tuns: {a}
= Sound recording failed: {0}
de Ton-Aufnahme fehlgeschlagen: {0}
fr Échec de l'enregistrement du son : {0}
it Registrazione audio non riuscita: {0}
rm Registraziun dal tun betg reussida: {0}
= Species identification (BioCLIP) loaded and checked ({0} species)
de Arten-Bestimmung (BioCLIP) geladen und geprüft ({0} Arten)
fr Identification d'espèces (BioCLIP) chargée et vérifiée ({0} espèces)
it Identificazione specie (BioCLIP) caricata e controllata ({0} specie)
rm Determinaziun da spezias (BioCLIP) chargiada e controllada ({0} spezias)
= Species identification deleted (frees about {0} MB)
de Arten-Bestimmung gelöscht (gibt etwa {0} MB frei)
fr Identification d'espèces supprimée (libère environ {0} Mo)
it Identificazione specie eliminata (libera circa {0} MB)
rm Determinaziun da spezias stizzada (dat libers var {0} MB)
= Species identification not loaded: {a}
de Arten-Bestimmung nicht geladen: {a}
fr Identification d'espèces non chargée : {a}
it Identificazione specie non caricata: {a}
rm Determinaziun da spezias betg chargiada: {a}
= Species identification: runtime {a}
de Arten-Bestimmung: Laufzeit {a}
fr Identification d'espèces : moteur {a}
it Identificazione specie: runtime {a}
rm Determinaziun da spezias: runtime {a}
= Species info loaded and checked ({0} species)
de Infos zu den Arten geladen und geprüft ({0} Arten)
fr Infos sur les espèces chargées et vérifiées ({0} espèces)
it Info sulle specie caricate e controllate ({0} specie)
rm Infos davart las spezias chargiadas e controlladas ({0} spezias)
= Spezialteile: {0} from GitHub does not fit the pin – thrown away
de Spezialteile: {0} von GitHub passt nicht zur Prüfsumme – verworfen
fr Pièces spéciales : {0} de GitHub ne correspond pas à l'empreinte – rejeté
it Pezzi speciali: {0} da GitHub non corrisponde alla somma di controllo – scartato
rm Parts spezialas: {0} da GitHub na correspunda betg a la summa da controlla – bittà davent
= Spezialteile: {0} not fetched ({1})
de Spezialteile: {0} nicht geholt ({1})
fr Pièces spéciales : {0} non récupéré ({1})
it Pezzi speciali: {0} non scaricato ({1})
rm Parts spezialas: {0} betg chargià giu ({1})
= Spurlos (mehrere Handys): {0}
de Spurlos (mehrere Handys): {0}
fr Spurlos (plusieurs téléphones) : {0}
it Spurlos (più telefoni): {0}
rm Spurlos (plirs telefonins): {0}
= Start page pictures: {0}
de Bilder der Startseite: {0}
fr Images de la page d'accueil : {0}
it Immagini della pagina iniziale: {0}
rm Maletgs da la pagina d'entrada: {0}
= Start page: own picture «{0}» ({1} KB)
de Startseite: eigenes Bild «{0}» ({1} KB)
fr Page d'accueil : propre image «{0}» ({1} Ko)
it Pagina iniziale: immagine propria «{0}» ({1} KB)
rm Pagina d'entrada: agen maletg «{0}» ({1} KB)
= Start page: picture «{0}» removed
de Startseite: Bild «{0}» entfernt
fr Page d'accueil : image «{0}» supprimée
it Pagina iniziale: immagine «{0}» rimossa
rm Pagina d'entrada: maletg «{0}» allontanà
= Start page: variant {0}
de Startseite: Variante {0}
fr Page d'accueil : variante {0}
it Pagina iniziale: variante {0}
rm Pagina d'entrada: varianta {0}
= Started before the planned wake-up ({0}, started {1}) - by the button or the power
de Vor der geplanten Zeit gestartet ({0}, gestartet {1}) – durch die Taste oder den Strom
fr Démarré avant le réveil prévu ({0}, démarré {1}) – par la touche ou le courant
it Avviato prima del risveglio previsto ({0}, avviato {1}) – dal tasto o dalla corrente
rm Partì avant il temp planisà ({0}, partì {1}) – tras la tasta u il current
= Status box could not start: {0}
de Status-Box konnte nicht starten: {0}
fr La boîte d'état n'a pas pu démarrer : {0}
it Il riquadro di stato non è partito: {0}
rm La box da status n'ha betg pudì partir: {0}
= Status box on the screen started ({0})
de Status-Box auf dem Bildschirm gestartet ({0})
fr Boîte d'état à l'écran démarrée ({0})
it Riquadro di stato sullo schermo avviato ({0})
rm Box da status sin il visur partida ({0})
= Status box on the screen started ({0}, own unit)
de Status-Box auf dem Bildschirm gestartet ({0}, eigener Dienst)
fr Boîte d'état à l'écran démarrée ({0}, unité propre)
it Riquadro di stato sullo schermo avviato ({0}, unità propria)
rm Box da status sin il visur partida ({0}, atgna unitad)
= Status box: systemd-run did not work ({a}) - as a child process
de Status-Box: systemd-run ging nicht ({a}) – als Kind-Prozess
fr Boîte d'état : systemd-run n'a pas marché ({a}) – comme processus enfant
it Riquadro di stato: systemd-run non ha funzionato ({a}) – come processo figlio
rm Box da status: systemd-run n'ha betg funcziunà ({a}) – sco process uffant
= Status box: {a} - not shown
de Status-Box: {a} – nicht gezeigt
fr Boîte d'état : {a} – non affichée
it Riquadro di stato: {a} – non mostrato
rm Box da status: {a} – betg mussada
= Status LED error: {0}
de Fehler der Status-LED: {0}
fr Erreur de la LED d'état : {0}
it Errore del LED di stato: {0}
rm Errur da la LED da status: {0}
= Status LED: test (all colours)
de Status-LED: Test (alle Farben)
fr LED d'état : test (toutes les couleurs)
it LED di stato: test (tutti i colori)
rm LED da status: test (tut las colurs)
= Status: {a}
de Status: {a}
fr État : {a}
it Stato: {a}
rm Status: {a}
= Still object #{0} moved - a person again
de Unbewegtes Objekt #{0} hat sich bewegt – wieder eine Person
fr L'objet immobile #{0} a bougé – de nouveau une personne
it L'oggetto fermo #{0} si è mosso – di nuovo una persona
rm L'object #{0} è sa movì – puspè ina persuna
= Still object #{0}: a person {a} - a person again
de Unbewegtes Objekt #{0}: eine Person {a} – wieder eine Person
fr Objet immobile #{0} : une personne {a} – de nouveau une personne
it Oggetto fermo #{0}: una persona {a} – di nuovo una persona
rm Object senza moviment #{0}: ina persuna {a} – puspè ina persuna
= Still object #{0}: a «person» that has not moved for {1} s - no thermal camera confirms it is not warm: it stays a person, the card «ignore it?» is shown
de Unbewegtes Objekt #{0}: eine «Person», die sich seit {1} s nicht bewegt – kein Wärmebild bestätigt, dass sie nicht warm ist: sie bleibt eine Person, die Karte «ignorieren?» erscheint
fr Objet immobile #{0} : une «personne» qui n'a pas bougé depuis {1} s – aucune caméra thermique ne confirme qu'elle n'est pas chaude : elle reste une personne, la carte «ignorer ?» s'affiche
it Oggetto fermo #{0}: una «persona» che non si muove da {1} s – nessuna termocamera conferma che non è calda: resta una persona, appare la scheda «ignorare?»
rm Object senza moviment #{0}: ina «persuna» che n'è betg sa movida dapi {1} s – nagina camera termica conferma ch'ella n'è betg chauda: ella resta ina persuna, la carta «ignorar?» cumpara
= Still object #{0}: a «person» that has not moved for {1} s and did not walk there - from now on a thing (no alarm, the head does not follow)
de Unbewegtes Objekt #{0}: eine «Person», die sich seit {1} s nicht bewegt und nicht dorthin gelaufen ist – ab jetzt eine Sache (kein Alarm, der Kopf folgt nicht)
fr Objet immobile #{0} : une «personne» qui n'a pas bougé depuis {1} s et n'est pas venue à pied – désormais un objet (pas d'alarme, la tête ne suit pas)
it Oggetto fermo #{0}: una «persona» che non si muove da {1} s e non è arrivata camminando – da ora una cosa (nessun allarme, la testa non segue)
rm Object senza moviment #{0}: ina «persuna» che n'è betg sa movida dapi {1} s e n'è betg ida là a pe – davent d'ussa ina chaussa (nagin alarm, il chau na suonda betg)
= Still object: taken as a mask (ignore zone for persons)
de Unbewegtes Objekt: als Maske übernommen (Zone ohne Personen-Alarm)
fr Objet immobile : repris comme masque (zone ignorée pour les personnes)
it Oggetto fermo: preso come maschera (zona da ignorare per le persone)
rm Object senza moviment: surpiglià sco mascra (zona d'ignorar per persunas)
= Still object: {0}
de Unbewegtes Objekt: {0}
fr Objet immobile : {0}
it Oggetto fermo: {0}
rm Object senza moviment: {0}
= Still object: «it is a person» - not learnt there again
de Unbewegtes Objekt: «es ist eine Person» – dort nicht mehr gelernt
fr Objet immobile : «c'est une personne» – plus appris à cet endroit
it Oggetto fermo: «è una persona» – lì non più imparato
rm Object senza moviment: «i è ina persuna» – là betg pli emprendì
= Storage: drive {0} not found or not writable - recordings go to the memory card for now
de Speicher: Laufwerk {0} nicht gefunden oder nicht beschreibbar – Aufnahmen gehen vorerst auf die Speicherkarte
fr Stockage : disque {0} introuvable ou non inscriptible – les enregistrements vont pour l'instant sur la carte mémoire
it Memoria: unità {0} non trovata o non scrivibile – per ora le registrazioni vanno sulla scheda di memoria
rm Memoria: unitad {0} betg chattada u betg scrivibla – las registraziuns van per il mument sin la carta da memoria
= Storage: recordings now in {0}
de Speicher: Aufnahmen jetzt in {0}
fr Stockage : enregistrements maintenant dans {0}
it Memoria: registrazioni ora in {0}
rm Memoria: registraziuns ussa en {0}
= Storage: {0} files moved to {1}
de Speicher: {0} Dateien nach {1} verschoben
fr Stockage : {0} fichiers déplacés vers {1}
it Memoria: {0} file spostati in {1}
rm Memoria: {0} datotecas spustadas a {1}
= Storm warning: {0}
de Sturm-Warnung: {0}
fr Alerte tempête : {0}
it Allerta tempesta: {0}
rm Avertiment da sturm: {0}
= STORM WARNING: {a}
de STURM-WARNUNG: {a}
fr ALERTE TEMPÊTE : {a}
it ALLERTA TEMPESTA: {a}
rm AVERTIMENT DA STURM: {a}
= swisstopo map deleted
de swisstopo-Karte gelöscht
fr Carte swisstopo supprimée
it Mappa swisstopo eliminata
rm Charta swisstopo stizzada
= swisstopo map installed ({0}, {1} MB)
de swisstopo-Karte installiert ({0}, {1} MB)
fr Carte swisstopo installée ({0}, {1} Mo)
it Mappa swisstopo installata ({0}, {1} MB)
rm Charta swisstopo installada ({0}, {1} MB)
= swisstopo map not installed: {a}
de swisstopo-Karte nicht installiert: {a}
fr Carte swisstopo non installée : {a}
it Mappa swisstopo non installata: {a}
rm Charta swisstopo betg installada: {a}
= SWITCH to the test version (NOT signed, version {0} of the developer copy, data copy in {1}) by the administrator - this MoveEye pauses completely; back by itself without «runs well» within {2} min, on a crash or without an answer
de UMSCHALTEN auf die Testversion (NICHT signiert, Version {0} der Entwickler-Kopie, Daten-Kopie in {1}) vom Administrator – diese MoveEye pausiert ganz; von selbst zurück ohne «läuft gut» innert {2} Min., bei Absturz oder ohne Antwort
fr PASSAGE à la version de test (NON signée, version {0} de la copie de développement, copie des données dans {1}) par l'administrateur – ce MoveEye est en pause complète ; retour tout seul sans «fonctionne bien» dans les {2} min, en cas de plantage ou sans réponse
it PASSAGGIO alla versione di prova (NON firmata, versione {0} della copia per sviluppo, copia dei dati in {1}) dall'amministratore – questo MoveEye è in pausa completa; ritorno automatico senza «funziona bene» entro {2} min, in caso di crash o senza risposta
rm MIDADA a la versiun da test (BETG signada, versiun {0} da la copia da svilup, copia da las datas en {1}) da l'administratur – questa MoveEye fa pausa cumpletta; enavos da sasez senza «funcziuna bain» entaifer {2} min, tar in crash u senza resposta
= Switching to version {0} - restarting
de Wechsel auf Version {0} – startet neu
fr Passage à la version {0} – redémarrage
it Passaggio alla versione {0} – riavvio
rm Mida a la versiun {0} – reavia
= System clock jumped {0} s - running timers adjusted
de Systemuhr sprang um {0} s – laufende Zeiten angepasst
fr L'horloge a sauté de {0} s – minuteries en cours adaptées
it L'orologio è saltato di {0} s – timer in corso adattati
rm L'ura dal sistem ha siglì {0} s – temps currents adattads
= systemctl {a}{0} failed ({1}): {b}
de systemctl {a}{0} fehlgeschlagen ({1}): {b}
fr Échec de systemctl {a}{0} ({1}) : {b}
it systemctl {a}{0} non riuscito ({1}): {b}
rm systemctl {a}{0} betg reussì ({1}): {b}
= Tailscale certificate no longer usable - back to the self-signed certificate
de Tailscale-Zertifikat nicht mehr brauchbar – zurück zum selbst signierten Zertifikat
fr Certificat Tailscale plus utilisable – retour au certificat autosigné
it Certificato Tailscale non più utilizzabile – ritorno al certificato autofirmato
rm Certificat Tailscale betg pli duvrabel – enavos al certificat signà sez
= Tailscale certificate {a}
de Tailscale-Zertifikat {a}
fr Certificat Tailscale {a}
it Certificato Tailscale {a}
rm Certificat Tailscale {a}
= Tailscale certificate: {0}
de Tailscale-Zertifikat: {0}
fr Certificat Tailscale : {0}
it Certificato Tailscale: {0}
rm Certificat Tailscale: {0}
= Talking through the loudspeaker ({a})
de Sprechen über den Lautsprecher ({a})
fr Parole par le haut-parleur ({a})
it Voce dall'altoparlante ({a})
rm Discurrer sur l'autpledader ({a})
= Taught point {0} ({a}): «{b}»
de Gespeicherter Punkt {0} ({a}): «{b}»
fr Point enregistré {0} ({a}) : «{b}»
it Punto salvato {0} ({a}): «{b}»
rm Punct memorisà {0} ({a}): «{b}»
= Telegram refused the buttons (address of the page?) - sent without
de Telegram hat die Knöpfe abgelehnt (Adresse der Seite?) – ohne Knöpfe gesendet
fr Telegram a refusé les boutons (adresse de la page ?) – envoyé sans
it Telegram ha rifiutato i pulsanti (indirizzo della pagina?) – inviato senza
rm Telegram ha refusà ils buttuns (adressa da la pagina?) – tramess senza
= Temperature alarm: the sensor gives no values any more
de Temperatur-Alarm: der Sensor liefert keine Werte mehr
fr Alarme de température : le capteur ne donne plus de valeurs
it Allarme temperatura: il sensore non dà più valori
rm Alarm da temperatura: il sensur na dat naginas valurs pli
= TEMPERATURE ALARM: {0} °C ({a})
de TEMPERATUR-ALARM: {0} °C ({a})
fr ALARME DE TEMPÉRATURE : {0} °C ({a})
it ALLARME TEMPERATURA: {0} °C ({a})
rm ALARM DA TEMPERATURA: {0} °C ({a})
= Temperature fine again: {0} °C
de Temperatur wieder in Ordnung: {0} °C
fr Température de nouveau normale : {0} °C
it Temperatura di nuovo a posto: {0} °C
rm Temperatura puspè en urden: {0} °C
= Terminal (Claude): refused (secrets / empty): {0}
de Terminal (Claude): abgelehnt (Geheimes / leer): {0}
fr Terminal (Claude) : refusé (secrets / vide) : {0}
it Terminale (Claude): rifiutato (segreti / vuoto): {0}
rm Terminal (Claude): refusà (secrets / vid): {0}
= Terminal (Claude): waits for the confirmation: {0}
de Terminal (Claude): wartet auf die Bestätigung: {0}
fr Terminal (Claude) : attend la confirmation : {0}
it Terminale (Claude): aspetta la conferma: {0}
rm Terminal (Claude): spetga la conferma: {0}
= Terminal (Claude): {0}
de Terminal (Claude): {0}
fr Terminal (Claude): {0}
it Terminal (Claude): {0}
rm Terminal (Claude): {0}
= Terminal (Claude, confirmed by the administrator): {0}
de Terminal (Claude, vom Administrator bestätigt): {0}
fr Terminal (Claude, confirmé par l'administrateur) : {0}
it Terminale (Claude, confermato dall'amministratore): {0}
rm Terminal (Claude, confermà da l'administratur): {0}
= Terminal ({a}): exit {0}{b}
de Terminal ({a}): Exit {0}{b}
fr Terminal ({a}) : exit {0}{b}
it Terminale ({a}): exit {0}{b}
rm Terminal ({a}): exit {0}{b}
= Terminal ({a}): {0}
de Terminal ({a}): {0}
fr Terminal ({a}): {0}
it Terminal ({a}): {0}
rm Terminal ({a}): {0}
= Terminal: Claude {a} ({b})
de Terminal: Claude {a} ({b})
fr Terminal: Claude {a} ({b})
it Terminal: Claude {a} ({b})
rm Terminal: Claude {a} ({b})
= Terminal: system text {0}
de Terminal: Systemtext {0}
fr Terminal : texte système {0}
it Terminale: testo di sistema {0}
rm Terminal: text dal sistem {0}
= Test inbox: {0}
de Test-Postfach: {0}
fr Boîte de test : {0}
it Casella di prova: {0}
rm Chascha da test: {0}
= Test mode: new versions.json on GitHub - looking for versions now
de Testmodus: neue versions.json auf GitHub – sucht jetzt nach Versionen
fr Mode test : nouveau versions.json sur GitHub – recherche de versions
it Modalità test: nuovo versions.json su GitHub – cerco versioni
rm Modus da test: nov versions.json sin GitHub – tschertga ussa versiuns
= Test of all channels: {a}
de Test aller Kanäle: {a}
fr Test de tous les canaux : {a}
it Test di tutti i canali: {a}
rm Test da tut ils chanals: {a}
= Test of the ntfy topics: {a}
de Test der ntfy-Themen: {a}
fr Test des sujets ntfy : {a}
it Test degli argomenti ntfy: {a}
rm Test dals temas ntfy: {a}
= Test of {0}: {a}
de Test von {0}: {a}
fr Test de {0} : {a}
it Test di {0}: {a}
rm Test da {0}: {a}
= Test run pictures: {0}
de Bilder vom Testlauf: {0}
fr Images du test : {0}
it Immagini del test: {0}
rm Maletgs dal test: {0}
= Test run «{0}» finished: persons {1}/{2}, false alarms {3}, score {4}
de Testlauf «{0}» fertig: Personen {1}/{2}, Fehlalarme {3}, Note {4}
fr Test «{0}» terminé : personnes {1}/{2}, fausses alarmes {3}, note {4}
it Test «{0}» finito: persone {1}/{2}, falsi allarmi {3}, punteggio {4}
rm Test «{0}» terminà: persunas {1}/{2}, fals alarms {3}, nota {4}
= Test version (NOT signed, version {0} of the developer copy) started next to MoveEye on port {1}, data copy in {2}, without hardware, until {3}
de Testversion (NICHT signiert, Version {0} der Entwickler-Kopie) neben MoveEye gestartet auf Port {1}, Daten-Kopie in {2}, ohne Hardware, bis {3}
fr Version de test (NON signée, version {0} de la copie de développement) lancée à côté de MoveEye sur le port {1}, copie des données dans {2}, sans matériel, jusqu'à {3}
it Versione di prova (NON firmata, versione {0} della copia per sviluppo) avviata accanto a MoveEye sulla porta {1}, copia dei dati in {2}, senza hardware, fino alle {3}
rm Versiun da test (BETG signada, versiun {0} da la copia da svilup) partida sper MoveEye sin port {1}, copia da las datas en {2}, senza hardware, fin las {3}
= Test version confirmed by the administrator («runs well») - it runs until «Back to normal»
de Testversion vom Administrator bestätigt («läuft gut») – sie läuft bis «Zurück zu normal»
fr Version de test confirmée par l'administrateur («fonctionne bien») – elle tourne jusqu'à «Retour à la normale»
it Versione di prova confermata dall'amministratore («funziona bene») – resta fino a «Torna alla normalità»
rm Versiun da test confermada da l'administratur («funcziuna bain») – ella curra fin «Enavos a normal»
= Test version next to MoveEye ended (code {0})
de Testversion neben MoveEye beendet (Code {0})
fr Version de test à côté de MoveEye terminée (code {0})
it Versione di prova accanto a MoveEye terminata (codice {0})
rm Versiun da test sper MoveEye terminada (code {0})
= Test version next to MoveEye ended (MoveEye was restarted)
de Testversion neben MoveEye beendet (MoveEye wurde neu gestartet)
fr Version de test à côté de MoveEye terminée (MoveEye a redémarré)
it Versione di prova accanto a MoveEye terminata (MoveEye è stato riavviato)
rm Versiun da test sper MoveEye terminada (MoveEye è vegnida reaviada)
= Test version next to MoveEye stopped{a}
de Testversion neben MoveEye gestoppt{a}
fr Version de test à côté de MoveEye arrêtée{a}
it Versione di prova accanto a MoveEye fermata{a}
rm Versiun da test sper MoveEye fermada{a}
= Test version next to MoveEye: time is up ({0} h) - stopped
de Testversion neben MoveEye: Zeit ist um ({0} h) – gestoppt
fr Version de test à côté de MoveEye : temps écoulé ({0} h) – arrêtée
it Versione di prova accanto a MoveEye: tempo scaduto ({0} h) – fermata
rm Versiun da test sper MoveEye: il temp è passà ({0} h) – fermada
= Test version: building the copy failed (code {0}){a}
de Testversion: Bauen der Kopie fehlgeschlagen (Code {0}){a}
fr Version de test : échec de la construction de la copie (code {0}){a}
it Versione di prova: costruzione della copia non riuscita (codice {0}){a}
rm Versiun da test: construir la copia betg reussì (code {0}){a}
= Test version: ended by the administrator
de Testversion: vom Administrator beendet
fr Version de test : terminée par l'administrateur
it Versione di prova: terminata dall'amministratore
rm Versiun da test: terminada da l'administratur
= Test version: start failed: {0}
de Testversion: Start fehlgeschlagen: {0}
fr Version de test : échec du démarrage : {0}
it Versione di prova: avvio non riuscito: {0}
rm Versiun da test: start betg reussì: {0}
= Test version: switch asked by the administrator (warning confirmed) - building the copy
de Testversion: Umschalten vom Administrator verlangt (Warnung bestätigt) – Kopie wird gebaut
fr Version de test : passage demandé par l'administrateur (avertissement confirmé) – construction de la copie
it Versione di prova: passaggio richiesto dall'amministratore (avviso confermato) – costruisco la copia
rm Versiun da test: midada dumandada da l'administratur (avertiment confermà) – la copia vegn construida
= Test version: switch failed: {0}
de Testversion: Umschalten fehlgeschlagen: {0}
fr Version de test : échec du passage : {0}
it Versione di prova: passaggio non riuscito: {0}
rm Versiun da test: midada betg reussida: {0}
= Test version: {0}
de Testversion: {0}
fr Version de test : {0}
it Versione di prova: {0}
rm Versiun da test: {0}
= Test version: «{0}» by the administrator
de Testversion: «{0}» vom Administrator
fr Version de test : «{0}» par l'administrateur
it Versione di prova: «{0}» dall'amministratore
rm Versiun da test: «{0}» da l'administratur
= Test version: «{a}» by the administrator
de Testversion: «{a}» vom Administrator
fr Version de test : «{a}» par l'administrateur
it Versione di prova: «{a}» dall'amministratore
rm Versiun da test: «{a}» da l'administratur
= The head is steered by: {a}
de Den Kopf steuert jetzt: {a}
fr La tête est commandée par : {a}
it La testa è comandata da: {a}
rm Il chau vegn manischà da: {a}
= The last run ended through the start watchdog (web page did not come up) - not counted as a power problem
de Der letzte Lauf endete durch die Start-Überwachung (Webseite kam nicht) – zählt nicht als Strom-Problem
fr La dernière exécution a été arrêtée par la surveillance du démarrage (page web absente) – ne compte pas comme problème de courant
it L'ultima esecuzione è finita per la sorveglianza di avvio (pagina web assente) – non conta come problema di corrente
rm L'ultima partenza è finida tras la surveglianza dal start (pagina web betg vegnida) – na dumbra betg sco problem da current
= The last run ended unexpectedly after {0} min {1} s{a}{b}{c}) - power supply, heat or a crash
de Der letzte Lauf endete unerwartet nach {0} Min. {1} s{a}{b}{c}) – Strom, Hitze oder Absturz
fr La dernière exécution s'est terminée de façon inattendue après {0} min {1} s{a}{b}{c}) – alimentation, chaleur ou plantage
it L'ultima esecuzione è finita inaspettatamente dopo {0} min {1} s{a}{b}{c}) – corrente, calore o crash
rm L'ultima partenza è finida nunspetgadamain suenter {0} min {1} s{a}{b}{c}) – current, chalira u crash
= The last start hung (web page not up after {0} s, started again by itself): {a}
de Der letzte Start blieb hängen (Webseite nach {0} s nicht da, von selbst neu gestartet): {a}
fr Le dernier démarrage est resté bloqué (page web absente après {0} s, relancé tout seul) : {a}
it L'ultimo avvio si è bloccato (pagina web assente dopo {0} s, riavviato da solo): {a}
rm L'ultim start è restà bloccà (pagina web betg qua suenter {0} s, reavià da sasez): {a}
= The settings file was damaged (kept as {0}) - {a}
de Die Einstellungs-Datei war beschädigt (behalten als {0}) – {a}
fr Le fichier de réglages était endommagé (gardé comme {0}) – {a}
it Il file delle impostazioni era danneggiato (tenuto come {0}) – {a}
rm La datoteca dals parameters era donnegiada (tegnida sco {0}) – {a}
= The video encoder stopped right after the start - trying another one in 15 s
de Der Video-Encoder brach gleich nach dem Start ab – in 15 s wird ein anderer versucht
fr L'encodeur vidéo s'est arrêté juste après le départ – essai d'un autre dans 15 s
it L'encoder video si è fermato subito dopo l'avvio – ne provo un altro tra 15 s
rm L'encoder da video è sa fermà immediat suenter il start – en 15 s vegn empruvà in auter
= THEFT tracking: {0}, {1}
de DIEBSTAHL, Spur: {0}, {1}
fr VOL, suivi : {0}, {1}
it FURTO, tracciamento: {0}, {1}
rm ENGULADITSCH, fastiz: {0}, {1}
= THEFT: device carried away {0} m - {1}, {2}
de DIEBSTAHL: Gerät {0} m weggetragen – {1}, {2}
fr VOL : appareil emporté à {0} m – {1}, {2}
it FURTO: dispositivo portato via di {0} m – {1}, {2}
rm ENGULADITSCH: apparat purtà davent {0} m – {1}, {2}
= Thermal alarm: warm body in the zone - push message sent
de Wärme-Alarm: warmer Körper in der Zone – Push-Nachricht gesendet
fr Alarme thermique : corps chaud dans la zone – message push envoyé
it Allarme termico: corpo caldo nella zona – messaggio push inviato
rm Alarm termic: corp chaud en la zona – messadi push tramess
= Thermal alarm: warm body in the zone{a}
de Wärme-Alarm: warmer Körper in der Zone{a}
fr Alarme thermique : corps chaud dans la zone{a}
it Allarme termico: corpo caldo nella zona{a}
rm Alarm termic: corp chaud en la zona{a}
= Thermal alignment (warm hand): zoom {0} %, shift {1} / {2} % ({3} points, ±{4} px)
de Wärmebild ausgerichtet (warme Hand): Zoom {0} %, Verschiebung {1} / {2} % ({3} Punkte, ±{4} px)
fr Alignement thermique (main chaude) : zoom {0} %, décalage {1} / {2} % ({3} points, ±{4} px)
it Allineamento termico (mano calda): zoom {0} %, spostamento {1} / {2} % ({3} punti, ±{4} px)
rm Maletg termic drizzà (maun chaud): zoom {0} %, spustament {1} / {2} % ({3} puncts, ±{4} px)
= Thermal alignment started ({a})
de Ausrichten des Wärmebilds gestartet ({a})
fr Alignement thermique démarré ({a})
it Allineamento termico avviato ({a})
rm Drizzar il maletg termic partì ({a})
= Thermal alignment: old values back
de Ausrichten des Wärmebilds: alte Werte zurück
fr Alignement thermique : anciennes valeurs rétablies
it Allineamento termico: valori vecchi ripristinati
rm Drizzar il maletg termic: veglias valurs enavos
= Thermal camera '{0}' {a}: {1}
de Wärmebildkamera '{0}' {a}: {1}
fr Caméra thermique '{0}' {a} : {1}
it Termocamera '{0}' {a}: {1}
rm Camera termica '{0}' {a}: {1}
= Thermal camera check: apt install {a} -> {0}
de Wärmebild prüfen: apt install {a} → {0}
fr Contrôle caméra thermique : apt install {a} → {0}
it Controllo termocamera: apt install {a} → {0}
rm Controlla camera termica: apt install {a} → {0}
= Thermal camera check: config.txt completed (backup {0}) - restart the Pi
de Wärmebild prüfen: config.txt ergänzt (Sicherung {0}) – Pi neu starten
fr Contrôle caméra thermique : config.txt complété (sauvegarde {0}) – redémarrer le Pi
it Controllo termocamera: config.txt completato (backup {0}) – riavviare il Pi
rm Controlla camera termica: config.txt cumplettà (copia {0}) – reaviar il Pi
= Thermal camera check: pip packages removed: {0} - restart MoveEye
de Wärmebild prüfen: pip-Pakete entfernt: {0} – MoveEye neu starten
fr Contrôle caméra thermique : paquets pip supprimés : {0} – redémarrer MoveEye
it Controllo termocamera: pacchetti pip rimossi: {0} – riavviare MoveEye
rm Controlla camera termica: pachets pip allontanads: {0} – reaviar MoveEye
= Thermal camera check: pysenxor taken over from {0} - restart MoveEye
de Wärmebild prüfen: pysenxor aus {0} übernommen – MoveEye neu starten
fr Contrôle caméra thermique : pysenxor repris de {0} – redémarrer MoveEye
it Controllo termocamera: pysenxor ripreso da {0} – riavviare MoveEye
rm Controlla camera termica: pysenxor surpiglià da {0} – reaviar MoveEye
= Thermal camera check: undone ({a})
de Wärmebild prüfen: rückgängig gemacht ({a})
fr Contrôle caméra thermique : annulé ({a})
it Controllo termocamera: annullato ({a})
rm Controlla camera termica: revocà ({a})
= Thermal camera: apt install {0} -> {1}
de Wärmebildkamera: apt install {0} → {1}
fr Caméra thermique : apt install {0} → {1}
it Termocamera: apt install {0} → {1}
rm Camera termica: apt install {0} → {1}
= Thermal camera: pysenxor installed from {0} ({a}, SHA-256 {1}{b}) -> {2}
de Wärmebildkamera: pysenxor aus {0} installiert ({a}, SHA-256 {1}{b}) → {2}
fr Caméra thermique : pysenxor installé depuis {0} ({a}, SHA-256 {1}{b}) → {2}
it Termocamera: pysenxor installato da {0} ({a}, SHA-256 {1}{b}) → {2}
rm Camera termica: pysenxor installà da {0} ({a}, SHA-256 {1}{b}) → {2}
= Thermal camera: pysenxor of MoveEye removed (undo)
de Wärmebildkamera: pysenxor von MoveEye entfernt (rückgängig)
fr Caméra thermique : pysenxor de MoveEye supprimé (annulation)
it Termocamera: pysenxor di MoveEye rimosso (annulla)
rm Camera termica: pysenxor da MoveEye allontanà (revocà)
= Thermal camera: {0}{a}
de Wärmebildkamera: {0}{a}
fr Caméra thermique : {0}{a}
it Termocamera: {0}{a}
rm Camera termica: {0}{a}
= Thermal detection skipped: {0}: {1}
de Wärme-Erkennung übersprungen: {0}: {1}
fr Détection thermique sautée : {0} : {1}
it Rilevamento termico saltato: {0}: {1}
rm Renconuschientscha termica sursiglida: {0}: {1}
= Thermal overlay skipped: {0}: {1}
de Wärmebild-Einblendung übersprungen: {0}: {1}
fr Superposition thermique sautée : {0} : {1}
it Sovrapposizione termica saltata: {0}: {1}
rm Surposiziun termica sursiglida: {0}: {1}
= Thing remembered: {0} ({a})
de Sache gemerkt: {0} ({a})
fr Objet mémorisé : {0} ({a})
it Oggetto memorizzato: {0} ({a})
rm Chaussa memorisada: {0} ({a})
= Things check paused: the camera moves (patrol / following)
de Sachen-Prüfung pausiert: die Kamera bewegt sich (Patrouille / Folgen)
fr Contrôle des objets en pause : la caméra bouge (patrouille / suivi)
it Controllo oggetti in pausa: la camera si muove (pattuglia / inseguimento)
rm Controlla da las chaussas en pausa: la camera sa mova (patruglia / suandar)
= Things check: {0}
de Sachen-Prüfung: {0}
fr Contrôle des objets : {0}
it Controllo oggetti: {0}
rm Controlla da las chaussas: {0}
= Things check: {0}: {1}
de Sachen-Prüfung: {0}: {1}
fr Contrôle des objets : {0} : {1}
it Controllo oggetti: {0}: {1}
rm Controlla da las chaussas: {0}: {1}
= Things remembered by hand: {0}
de Sachen von Hand gemerkt: {0}
fr Objets mémorisés à la main : {0}
it Oggetti memorizzati a mano: {0}
rm Chaussas memorisadas a maun: {0}
= Time zone set from the phone: {0}
de Zeitzone vom Handy übernommen: {0}
fr Fuseau horaire repris du téléphone : {0}
it Fuso orario preso dal telefono: {0}
rm Zona da temp surpigliada dal telefonin: {0}
= Timelapse panorama saved: {a} ({0} x {1}, {2} s)
de Zeitraffer-Panorama gespeichert: {a} ({0} x {1}, {2} s)
fr Panorama timelapse enregistré : {a} ({0} x {1}, {2} s)
it Panorama timelapse salvato: {a} ({0} x {1}, {2} s)
rm Panorama da timelapse memorisà: {a} ({0} x {1}, {2} s)
= Timelapse photo requested (web)
de Zeitraffer-Foto verlangt (Web)
fr Photo timelapse demandée (web)
it Foto timelapse richiesta (web)
rm Foto da timelapse dumandada (web)
= Timelapse position set to pan {0}% / tilt {1}%
de Zeitraffer-Position gesetzt: Schwenk {0}% / Neigung {1}%
fr Position timelapse réglée : pan {0}% / tilt {1}%
it Posizione timelapse impostata: pan {0}% / tilt {1}%
rm Posiziun da timelapse messa: pan {0}% / tilt {1}%
= Timelapse video ({a}) {0} failed: {b}
de Zeitraffer-Video ({a}) {0} fehlgeschlagen: {b}
fr Échec de la vidéo timelapse ({a}) {0} : {b}
it Video timelapse ({a}) {0} non riuscito: {b}
rm Video da timelapse ({a}) {0} betg reussì: {b}
= Timelapse video made: {a} ({0} {b}, {1} fps)
de Zeitraffer-Video erstellt: {a} ({0} {b}, {1} Bilder/s)
fr Vidéo timelapse créée : {a} ({0} {b}, {1} images/s)
it Video timelapse creato: {a} ({0} {b}, {1} fps)
rm Video da timelapse fatg: {a} ({0} {b}, {1} maletgs/s)
= Timeline: recordings {0}
de Zeitleiste: Aufnahmen {0}
fr Chronologie : enregistrements {0}
it Cronologia: registrazioni {0}
rm Lingia dal temp: registraziuns {0}
= Timeline: {0}: {1}
de Zeitleiste: {0}: {1}
fr Chronologie : {0} : {1}
it Cronologia: {0}: {1}
rm Lingia dal temp: {0}: {1}
= To the home position ({a})
de In die Grundstellung ({a})
fr Vers la position de base ({a})
it Alla posizione base ({a})
rm En la posiziun da basa ({a})
= To the taught point «{a}» (pan {0} % / tilt {1} %)
de Zum gespeicherten Punkt «{a}» (Schwenk {0} % / Neigung {1} %)
fr Vers le point enregistré «{a}» (pan {0} % / tilt {1} %)
it Al punto salvato «{a}» (pan {0} % / tilt {1} %)
rm Al punct memorisà «{a}» (pan {0} % / tilt {1} %)
= Tool mode by {a}: monitoring paused until it is ended
de Werkzeug-Modus von {a}: Überwachung pausiert, bis er beendet wird
fr Mode outil par {a} : surveillance en pause jusqu'à la fin
it Modalità strumenti da {a}: sorveglianza in pausa finché termina
rm Modus d'utensils da {a}: surveglianza en pausa fin ch'el vegn terminà
= Tool mode ended by {a} - monitoring runs again
de Werkzeug-Modus beendet von {a} – Überwachung läuft wieder
fr Mode outil terminé par {a} – la surveillance reprend
it Modalità strumenti terminata da {a} – la sorveglianza riprende
rm Modus d'utensils terminà da {a} – la surveglianza funcziuna puspè
= Tool mode for {0} min by {a}: monitoring paused until {1}
de Werkzeug-Modus für {0} Min. von {a}: Überwachung pausiert bis {1}
fr Mode outil pour {0} min par {a} : surveillance en pause jusqu'à {1}
it Modalità strumenti per {0} min da {a}: sorveglianza in pausa fino alle {1}
rm Modus d'utensils per {0} min da {a}: surveglianza en pausa fin las {1}
= Tool mode over - camera and detection run again
de Werkzeug-Modus vorbei – Kamera und Erkennung laufen wieder
fr Mode outil terminé – caméra et détection fonctionnent de nouveau
it Modalità strumenti finita – camera e rilevamento funzionano di nuovo
rm Modus d'utensils passà – camera e renconuschientscha funcziunan puspè
= Tool started: {0} ({a})
de Werkzeug gestartet: {0} ({a})
fr Outil démarré : {0} ({a})
it Strumento avviato: {0} ({a})
rm Utensil partì: {0} ({a})
= Tools: {0}
de Werkzeuge: {0}
fr Outils : {0}
it Strumenti: {0}
rm Utensils: {0}
= Tour mark (button): {0}
de Tour-Marke (Taste): {0}
fr Repère du tour (touche) : {0}
it Segno del tour (tasto): {0}
rm Marca da la tura (tasta): {0}
= Tour mark (clap): {0}
de Tour-Marke (Klatschen): {0}
fr Repère du tour (claquement) : {0}
it Segno del tour (battito): {0}
rm Marca da la tura (batter): {0}
= Tour video ready: {0} ({1} highlights, {2} s)
de Tour-Video bereit: {0} ({1} Höhepunkte, {2} s)
fr Vidéo du tour prête : {0} ({1} moments forts, {2} s)
it Video del tour pronto: {0} ({1} momenti salienti, {2} s)
rm Video da la tura pront: {0} ({1} culminaziuns, {2} s)
= Tour video: GoPro piece not fetched ({0}) - the picture of MoveEye instead
de Tour-Video: GoPro-Stück nicht geholt ({0}) – dafür das Bild von MoveEye
fr Vidéo du tour : extrait GoPro non récupéré ({0}) – image de MoveEye à la place
it Video del tour: pezzo GoPro non scaricato ({0}) – al suo posto l'immagine di MoveEye
rm Video da la tura: part da la GoPro betg chargiada ({0}) – empè il maletg da MoveEye
= Tour video: {0}: {1}
de Tour-Video: {0}: {1}
fr Vidéo du tour : {0} : {1}
it Video del tour: {0}: {1}
rm Video da la tura: {0}: {1}
= Tour: end with the mode failed ({0})
de Tour: Beenden mit dem Modus fehlgeschlagen ({0})
fr Tour : échec de la fin avec le mode ({0})
it Tour: fine con la modalità non riuscita ({0})
rm Tura: terminar cun il modus betg reussì ({0})
= Tour: {a}
de Tour: {a}
fr Tour : {a}
it Tour: {a}
rm Tura: {a}
= Tours: import failed ({0})
de Touren: Einlesen fehlgeschlagen ({0})
fr Tours : échec de l'import ({0})
it Tour: importazione non riuscita ({0})
rm Turas: import betg reussì ({0})
= Tracking parcours A/B: A {0} · B {1}
de Verfolgungs-Parcours A/B: A {0} · B {1}
fr Parcours de suivi A/B : A {0} · B {1}
it Percorso di inseguimento A/B: A {0} · B {1}
rm Parcurs da suandar A/B: A {0} · B {1}
= Tracking parcours auto-tuning: best set {0} of {1} (score {2}, now {3}) - only proposed
de Automatik im Verfolgungs-Parcours: bester Satz {0} von {1} (Note {2}, jetzt {3}) – nur vorgeschlagen
fr Réglage auto du parcours de suivi : meilleur jeu {0} sur {1} (note {2}, maintenant {3}) – seulement proposé
it Regolazione auto del percorso: set migliore {0} di {1} (punteggio {2}, ora {3}) – solo proposto
rm Regulaziun auto dal parcurs: meglier set {0} da {1} (nota {2}, ussa {3}) – mo proponì
= Tracking parcours: {0}
de Verfolgungs-Parcours: {0}
fr Parcours de suivi : {0}
it Percorso di inseguimento: {0}
rm Parcurs da suandar: {0}
= Tracking person - patrol paused
de Folgt einer Person – Patrouille pausiert
fr Suit une personne – patrouille en pause
it Segue una persona – pattuglia in pausa
rm Suonda ina persuna – patruglia en pausa
= Tracking: proposal of the auto-tuning taken over ({0})
de Verfolgen: Vorschlag der Automatik übernommen ({0})
fr Suivi : proposition du réglage auto reprise ({0})
it Inseguimento: proposta della regolazione auto ripresa ({0})
rm Suandar: proposta da la regulaziun auto surpigliada ({0})
= Trailer refused (not the owner / operator mode)
de Trailer abgelehnt (nicht der Besitzer / Bedienmodus)
fr Bande-annonce refusée (pas le propriétaire / mode opérateur)
it Trailer rifiutato (non il proprietario / modalità operatore)
rm Trailer refusà (betg il possessur / modus d'operatur)
= Training night: {0}
de Trainings-Nacht: {0}
fr Nuit d'entraînement : {0}
it Notte di allenamento: {0}
rm Notg da trenament: {0}
= Transport mode OFF ({a}): the servos hold again in the home position - everything as before{b}
de Transportmodus AUS ({a}): die Servos halten wieder in der Grundstellung – alles wie vorher{b}
fr Mode transport DÉSACTIVÉ ({a}) : les servos tiennent de nouveau en position de base – tout comme avant{b}
it Modalità trasporto SPENTA ({a}): i servo tengono di nuovo nella posizione base – tutto come prima{b}
rm Modus da transport DEACTIVÀ ({a}): ils servos tegnan puspè en la posiziun da basa – tut sco avant{b}
= Transport mode ON ({a}): the head drives slowly to the home position (pan {0} % / tilt {1} %), then the servos are released - alarms paused, recording goes on
de Transportmodus EIN ({a}): der Kopf fährt langsam in die Grundstellung (Schwenk {0} % / Neigung {1} %), dann werden die Servos frei – Alarme pausiert, Aufnahme läuft weiter
fr Mode transport ACTIVÉ ({a}) : la tête va lentement en position de base (pan {0} % / tilt {1} %), puis les servos sont libérés – alarmes en pause, l'enregistrement continue
it Modalità trasporto ATTIVA ({a}): la testa va lentamente alla posizione base (pan {0} % / tilt {1} %), poi i servo vengono rilasciati – allarmi in pausa, la registrazione continua
rm Modus da transport ACTIVÀ ({a}): il chau va plaun en la posiziun da basa (pan {0} % / tilt {1} %), lura vegnan ils servos libers – alarms en pausa, la registraziun cuntinuescha
= Transport mode push: {0}
de Push zum Transportmodus: {0}
fr Push du mode transport : {0}
it Push modalità trasporto: {0}
rm Push dal modus da transport: {0}
= Transport mode: home position reached - the servos are released (put on the cap)
de Transportmodus: Grundstellung erreicht – die Servos sind frei (Kappe aufsetzen)
fr Mode transport : position de base atteinte – les servos sont libres (mettre le capuchon)
it Modalità trasporto: posizione base raggiunta – i servo sono liberi (mettere il cappuccio)
rm Modus da transport: posiziun da basa cuntanschida – ils servos èn libers (metter si il chapitsch)
= Transport mode: servo outputs off ({0})
de Transportmodus: Servo-Ausgänge aus ({0})
fr Mode transport : sorties servo désactivées ({0})
it Modalità trasporto: uscite servo spente ({0})
rm Modus da transport: sortidas dals servos deactivadas ({0})
= Transport mode: {0} person(s) - recorded, no alarm
de Transportmodus: {0} Person(en) – aufgenommen, kein Alarm
fr Mode transport : {0} personne(s) – enregistré, pas d'alarme
it Modalità trasporto: {0} persona/e – registrato, nessun allarme
rm Modus da transport: {0} persuna(s) – registrà, nagin alarm
= Trusted device added: {a} ({0}, {1})
de Vertrautes Gerät hinzugefügt: {a} ({0}, {1})
fr Appareil de confiance ajouté : {a} ({0}, {1})
it Dispositivo fidato aggiunto: {a} ({0}, {1})
rm Apparat da confidenza agiuntà: {a} ({0}, {1})
= Trusted device removed: {0}
de Vertrautes Gerät entfernt: {0}
fr Appareil de confiance supprimé : {0}
it Dispositivo fidato rimosso: {0}
rm Apparat da confidenza allontanà: {0}
= Tunnel for the simulator could not start (port {0}): {1}
de Tunnel für den Simulator konnte nicht starten (Port {0}): {1}
fr Le tunnel du simulateur n'a pas pu démarrer (port {0}) : {1}
it Il tunnel per il simulatore non è partito (porta {0}): {1}
rm Il tunnel per il simulatur n'ha betg pudì partir (port {0}): {1}
= Tunnel line {0}: {1} uses the code of a line that is taken ({2}) - it needs the code of the other line
de Tunnel-Leitung {0}: {1} benutzt den Code einer besetzten Leitung ({2}) – er braucht den Code der anderen Leitung
fr Ligne de tunnel {0} : {1} utilise le code d'une ligne occupée ({2}) – il lui faut le code de l'autre ligne
it Linea tunnel {0}: {1} usa il codice di una linea occupata ({2}) – serve il codice dell'altra linea
rm Lingia dal tunnel {0}: {1} dovra il code d'ina lingia occupada ({2}) – i dovra il code da l'autra lingia
= Tunnel: a newer simulator window connected ({0}) - the lines of the older one are closed. Two simulators were open: close the old window.
de Tunnel: ein neueres Simulator-Fenster ist verbunden ({0}) – die Leitungen des älteren sind geschlossen. Zwei Simulatoren waren offen: das alte Fenster schliessen.
fr Tunnel : une fenêtre de simulateur plus récente est connectée ({0}) – les lignes de l'ancienne sont fermées. Deux simulateurs étaient ouverts : ferme l'ancienne fenêtre.
it Tunnel: si è collegata una finestra del simulatore più recente ({0}) – le linee della vecchia sono chiuse. Due simulatori erano aperti: chiudere la vecchia finestra.
rm Tunnel: ina fanestra dal simulatur pli nova è colliada ({0}) – las lingias da la veglia èn serradas. Dus simulaturs eran averts: serrar la veglia fanestra.
= Tunnel: a second, older simulator window ({0}) is refused - please close it
de Tunnel: ein zweites, älteres Simulator-Fenster ({0}) wird abgelehnt – bitte schliessen
fr Tunnel : une deuxième fenêtre de simulateur plus ancienne ({0}) est refusée – ferme-la
it Tunnel: una seconda finestra del simulatore più vecchia ({0}) viene rifiutata – chiuderla
rm Tunnel: ina segunda fanestra dal simulatur pli veglia ({0}) vegn refusada – per plaschair serrar
= Tunnel: {0} old lines closed - the simulator opens new ones
de Tunnel: {0} alte Leitungen geschlossen – der Simulator öffnet neue
fr Tunnel : {0} anciennes lignes fermées – le simulateur en ouvre de nouvelles
it Tunnel: {0} vecchie linee chiuse – il simulatore ne apre di nuove
rm Tunnel: {0} lingias veglias serradas – il simulatur avra novas
= Turning to the alarm ({0}) - pan {1} % / tilt {2} %
de Dreht zum Alarm ({0}) – Schwenk {1} % / Neigung {2} %
fr Se tourne vers l'alarme ({0}) – pan {1} % / tilt {2} %
it Si gira verso l'allarme ({0}) – pan {1} % / tilt {2} %
rm Sa volva vers l'alarm ({0}) – pan {1} % / tilt {2} %
= TV mode of the simulator {a} ({b})
de TV-Modus des Simulators {a} ({b})
fr Mode TV du simulateur {a} ({b})
it Modalità TV del simulatore {a} ({b})
rm Modus da TV dal simulatur {a} ({b})
= TV view on the HDMI ({a})
de TV-Ansicht am HDMI ({a})
fr Vue TV sur le HDMI ({a})
it Vista TV su HDMI ({a})
rm Vista da TV al HDMI ({a})
= UNDER-VOLTAGE: the power bank / cable delivers too little{a}
de UNTERSPANNUNG: Powerbank / Kabel liefert zu wenig Strom{a}
fr SOUS-TENSION : la powerbank / le câble fournit trop peu{a}
it SOTTOTENSIONE: il powerbank / il cavo dà troppo poca corrente{a}
rm SUTTENSIUN: la powerbank / il cabel dat memia pauc current{a}
= Unknown tracker near for {0} min: {1} ({2})
de Unbekannter Tracker seit {0} Min. in der Nähe: {1} ({2})
fr Traceur inconnu à proximité depuis {0} min : {1} ({2})
it Tracker sconosciuto vicino da {0} min: {1} ({2})
rm Tracker nunenconuschent datiers dapi {0} min: {1} ({2})
= Unsigned versions: switched off by itself after 24 hours
de Nicht signierte Versionen: nach 24 Stunden von selbst ausgeschaltet
fr Versions non signées : désactivé tout seul après 24 heures
it Versioni non firmate: spento da solo dopo 24 ore
rm Versiuns betg signadas: stizzà sez suenter 24 uras
= Update to {0} asked for by the {a}{b}
de Update auf {0} verlangt von {a}{b}
fr Mise à jour vers {0} demandée par {a}{b}
it Aggiornamento a {0} richiesto da {a}{b}
rm Actualisaziun a {0} dumandada da {a}{b}
= Update {0}: data file not downloaded ({1})
de Update {0}: Zusatzdatei nicht heruntergeladen ({1})
fr Mise à jour {0} : fichier de données non téléchargé ({1})
it Aggiornamento {0}: file dati non scaricato ({1})
rm Actualisaziun {0}: datoteca da datas betg chargiada giu ({1})
= Update {0}: data file not taken ({a}) - the new version fetches it itself
de Update {0}: Zusatzdatei nicht übernommen ({a}) – die neue Version holt sie selbst
fr Mise à jour {0} : fichier de données non repris ({a}) – la nouvelle version le récupère elle-même
it Aggiornamento {0}: file dati non preso ({a}) – la nuova versione lo scarica da sola
rm Actualisaziun {0}: datoteca da datas betg surpigliada ({a}) – la nova versiun la chargia sezza
= Update {0}: data file {1} downloaded
de Update {0}: Zusatzdatei {1} heruntergeladen
fr Mise à jour {0} : fichier de données {1} téléchargé
it Aggiornamento {0}: file dati {1} scaricato
rm Actualisaziun {0}: datoteca da datas {1} chargiada giu
= UPS HAT (E) found (I2C 0x2D): battery {0} V, {1} %, cells {2} V
de UPS HAT (E) gefunden (I2C 0x2D): Akku {0} V, {1} %, Zellen {2} V
fr UPS HAT (E) trouvé (I2C 0x2D) : batterie {0} V, {1} %, cellules {2} V
it UPS HAT (E) trovato (I2C 0x2D): batteria {0} V, {1} %, celle {2} V
rm UPS HAT (E) chattà (I2C 0x2D): accu {0} V, {1} %, cellas {2} V
= UPS HAT (E): the cells are uneven ({0} V) - check the batteries
de UPS HAT (E): die Zellen sind ungleich ({0} V) – Akkus prüfen
fr UPS HAT (E) : les cellules sont inégales ({0} V) – vérifier les batteries
it UPS HAT (E): le celle sono disuguali ({0} V) – controllare le batterie
rm UPS HAT (E): las cellas èn inegualas ({0} V) – controllar ils accus
= UPS HAT found (I2C {0}): battery {1} V
de UPS HAT gefunden (I2C {0}): Akku {1} V
fr UPS HAT trouvé (I2C {0}) : batterie {1} V
it UPS HAT trovato (I2C {0}): batteria {1} V
rm UPS HAT chattà (I2C {0}): accu {1} V
= Use case: {a} ({b})
de Verwendung: {a} ({b})
fr Utilisation : {a} ({b})
it Uso: {a} ({b})
rm Diever: {a} ({b})
= Vault: backup file downloaded ({0})
de Tresor: Sicherungsdatei heruntergeladen ({0})
fr Coffre-fort : fichier de sauvegarde téléchargé ({0})
it Cassaforte: file di backup scaricato ({0})
rm Tresor: datoteca da segirezza telechargiada ({0})
= Vault: error {0} in {1}
de Tresor: Fehler {0} in {1}
fr Coffre-fort : erreur {0} dans {1}
it Cassaforte: errore {0} in {1}
rm Tresor: errur {0} en {1}
= Vault: MoveEye settings played back from the vault ({0} files, {1} Wi-Fi networks)
de Tresor: Einstellungen von MoveEye aus dem Tresor zurückgespielt ({0} Dateien, {1} WLAN-Netze)
fr Coffre-fort : réglages de MoveEye restaurés depuis le coffre-fort ({0} fichiers, {1} réseaux Wi-Fi)
it Cassaforte: impostazioni di MoveEye ripristinate dalla cassaforte ({0} file, {1} reti Wi-Fi)
rm Tresor: parameters da MoveEye restaurads or dal tresor ({0} datotecas, {1} raits WLAN)
= Vault: MoveEye settings saved in the vault ({a})
de Tresor: Einstellungen von MoveEye im Tresor gesichert ({a})
fr Coffre-fort : réglages de MoveEye sauvegardés dans le coffre-fort ({a})
it Cassaforte: impostazioni di MoveEye salvate nella cassaforte ({a})
rm Tresor: parameters da MoveEye segirads en il tresor ({a})
= Vault: new emergency code by {0}, the old one is not valid any more
de Tresor: neuer Notfall-Code von {0}, der alte gilt nicht mehr
fr Coffre-fort : nouveau code d’urgence par {0}, l’ancien n’est plus valable
it Cassaforte: nuovo codice d’emergenza da {0}, il vecchio non vale più
rm Tresor: nov code d’urgenza da {0}, il vegl na vala betg pli
= Vault: opened by {0}{a}{b}
de Tresor: geöffnet von {0}{a}{b}
fr Coffre-fort : ouvert par {0}{a}{b}
it Cassaforte: aperta da {0}{a}{b}
rm Tresor: avert da {0}{a}{b}
= Vault: password changed by {0}
de Tresor: Passwort geändert von {0}
fr Coffre-fort : mot de passe changé par {0}
it Cassaforte: password cambiata da {0}
rm Tresor: pled-clav midà da {0}
= Vault: put aside by {0} (a new one can be set up; the old one stays on the drive)
de Tresor: beiseitegelegt von {0} (ein neuer kann eingerichtet werden; der alte bleibt auf dem Laufwerk)
fr Coffre-fort : mis de côté par {0} (un nouveau peut être créé ; l’ancien reste sur le disque)
it Cassaforte: messa da parte da {0} (se ne può creare una nuova; la vecchia resta sull’unità)
rm Tresor: mess da la vart da {0} (in nov po vegnir endrizzà; il vegl resta sin il disc)
= Vault: set up by {0}
de Tresor: eingerichtet von {0}
fr Coffre-fort : créé par {0}
it Cassaforte: creata da {0}
rm Tresor: endrizzà da {0}
= Vault: {a} wrong tries ({0})
de Tresor: {a} falsche Versuche ({0})
fr Coffre-fort : {a} essais faux ({0})
it Cassaforte: {a} tentativi sbagliati ({0})
rm Tresor: {a} emprovas faussas ({0})
= Vehicle in the thermal picture (fast / wide and hot, or the camera sees one) - no person
de Fahrzeug im Wärmebild (schnell / breit und heiss, oder die Kamera sieht eines) – keine Person
fr Véhicule dans l'image thermique (rapide / large et chaud, ou la caméra en voit un) – pas une personne
it Veicolo nell'immagine termica (veloce / largo e caldo, o la camera ne vede uno) – nessuna persona
rm Vehichel en il maletg termic (svelt / lad e chaud, u la camera vesa in) – nagina persuna
= Vehicle-like object #{0} ignored (aspect {1}, speed {2})
de Etwas wie ein Fahrzeug #{0} ignoriert (Verhältnis {1}, Tempo {2})
fr Objet ressemblant à un véhicule #{0} ignoré (rapport {1}, vitesse {2})
it Oggetto simile a un veicolo #{0} ignorato (rapporto {1}, velocità {2})
rm Chaussa sco in vehichel #{0} ignorada (proporziun {1}, sveltezza {2})
= Version {0} did not start - back to {1}; it will not be installed automatically again
de Version {0} ist nicht gestartet – zurück zu {1}; sie wird nicht mehr automatisch installiert
fr La version {0} n'a pas démarré – retour à {1} ; elle ne sera plus installée automatiquement
it La versione {0} non è partita – ritorno a {1}; non sarà più installata automaticamente
rm La versiun {0} n'è betg partida – enavos a {1}; ella na vegn betg pli installada automaticamain
= Version {0} did not start 3 times - going back to {1}
de Version {0} ist 3-mal nicht gestartet – zurück zu {1}
fr La version {0} n'a pas démarré 3 fois – retour à {1}
it La versione {0} non è partita 3 volte – ritorno a {1}
rm La versiun {0} n'è betg partida 3 giadas – enavos a {1}
= Version {0} downloaded: {1}
de Version {0} heruntergeladen: {1}
fr Version {0} téléchargée : {1}
it Versione {0} scaricata: {1}
rm Versiun {0} chargiada giu: {1}
= Version {0} runs fine (update finished)
de Version {0} läuft gut (Update fertig)
fr La version {0} fonctionne bien (mise à jour terminée)
it La versione {0} funziona bene (aggiornamento finito)
rm Versiun {0} funcziuna bain (actualisaziun terminada)
= Version {0}: the file here differs from the signed one - fetched again
de Version {0}: die Datei hier ist anders als die signierte – wird neu geholt
fr Version {0} : le fichier ici diffère du fichier signé – récupéré à nouveau
it Versione {0}: il file qui è diverso da quello firmato – scaricato di nuovo
rm Versiun {0}: la datoteca qua è autra che quella signada – vegn chargiada giu danovamain
= Video encoder: {0} not available - recording with {a}
de Video-Encoder: {0} nicht verfügbar – Aufnahme mit {a}
fr Encodeur vidéo : {0} indisponible – enregistrement avec {a}
it Encoder video: {0} non disponibile – registrazione con {a}
rm Encoder da video: {0} betg disponibel – registraziun cun {a}
= Video for the simulator uploaded: {0} ({1} MB)
de Video für den Simulator hochgeladen: {0} ({1} MB)
fr Vidéo pour le simulateur téléversée : {0} ({1} Mo)
it Video per il simulatore caricato: {0} ({1} MB)
rm Video per il simulatur chargià si: {0} ({1} MB)
= Video made: {a} ({0} photos, {1} fps)
de Video erstellt: {a} ({0} Fotos, {1} Bilder/s)
fr Vidéo créée : {a} ({0} photos, {1} images/s)
it Video creato: {a} ({0} foto, {1} fps)
rm Video fatg: {a} ({0} fotos, {1} maletgs/s)
= Video source '{0}' not available: {a}{b}
de Bildquelle '{0}' nicht verfügbar: {a}{b}
fr Source vidéo '{0}' indisponible : {a}{b}
it Sorgente video '{0}' non disponibile: {a}{b}
rm Funtauna dal maletg '{0}' betg disponibla: {a}{b}
= Video source: {0}{a}
de Bildquelle: {0}{a}
fr Source vidéo : {0}{a}
it Sorgente video: {0}{a}
rm Funtauna dal maletg: {0}{a}
= Videos from GitHub: access check {0} ok
de Videos von GitHub: Zugriff auf {0} geprüft, in Ordnung
fr Vidéos de GitHub : contrôle d'accès {0} ok
it Video da GitHub: controllo accesso {0} ok
rm Videos da GitHub: controlla da l'access {0} en urden
= Videos from GitHub: access check {0}: Actions HTTP {1}
de Videos von GitHub: Zugriff auf {0} geprüft: Actions HTTP {1}
fr Vidéos de GitHub : contrôle d'accès {0} : Actions HTTP {1}
it Video da GitHub: controllo accesso {0}: Actions HTTP {1}
rm Videos da GitHub: controlla da l'access {0}: Actions HTTP {1}
= Videos from GitHub: access check {0}: HTTP {1}
de Videos von GitHub: Zugriff auf {0} geprüft: HTTP {1}
fr Vidéos de GitHub : contrôle d'accès {0} : HTTP {1}
it Video da GitHub: controllo accesso {0}: HTTP {1}
rm Videos da GitHub: controlla da l'access {0}: HTTP {1}
= Videos from GitHub: automatic fetch: {0}
de Videos von GitHub: automatisch holen: {0}
fr Vidéos de GitHub : récupération automatique : {0}
it Video da GitHub: scaricamento automatico: {0}
rm Videos da GitHub: chargiar automaticamain: {0}
= Videos from GitHub: automatic fetching {a}
de Videos von GitHub: automatisches Holen {a}
fr Vidéos de GitHub : récupération automatique {a}
it Video da GitHub: scaricamento automatico {a}
rm Videos da GitHub: chargiar automaticamain {a}
= Videos from GitHub: list «already made» not read in {0} (HTTP {1} per file: {2})
de Videos von GitHub: Liste «schon gemacht» in {0} nicht gelesen (HTTP {1} pro Datei: {2})
fr Vidéos de GitHub : liste «déjà fait» non lue dans {0} (HTTP {1} par fichier : {2})
it Video da GitHub: lista «già fatti» non letta in {0} (HTTP {1} per file: {2})
rm Videos da GitHub: glista «gia fatg» betg legida en {0} (HTTP {1} per datoteca: {2})
= Videos from GitHub: may start videos in {0}: {a}
de Videos von GitHub: darf Videos in {0} starten: {a}
fr Vidéos de GitHub : peut lancer des vidéos dans {0} : {a}
it Video da GitHub: può avviare video in {0}: {a}
rm Videos da GitHub: dastga lantschar videos en {0}: {a}
= Videos from GitHub: new video started by {a} - {0} «{1}» (budget ${2}, {3})
de Videos von GitHub: neues Video gestartet von {a} – {0} «{1}» (Budget ${2}, {3})
fr Vidéos de GitHub : nouvelle vidéo lancée par {a} – {0} «{1}» (budget ${2}, {3})
it Video da GitHub: nuovo video avviato da {a} – {0} «{1}» (budget ${2}, {3})
rm Videos da GitHub: nov video lantschà da {a} – {0} «{1}» (budget ${2}, {3})
= Videos from GitHub: not fetched: {0}
de Videos von GitHub: nicht geholt: {0}
fr Vidéos de GitHub : non récupéré : {0}
it Video da GitHub: non scaricato: {0}
rm Videos da GitHub: betg chargià: {0}
= Videos from GitHub: not started: {0}
de Videos von GitHub: nicht gestartet: {0}
fr Vidéos de GitHub : non lancé : {0}
it Video da GitHub: non avviato: {0}
rm Videos da GitHub: betg partì: {0}
= Videos from GitHub: own GitHub key {a}
de Videos von GitHub: eigener GitHub-Schlüssel {a}
fr Vidéos de GitHub : propre clé GitHub {a}
it Video da GitHub: chiave GitHub propria {a}
rm Videos da GitHub: atgna clav GitHub {a}
= Videos from GitHub: repository set to {0}
de Videos von GitHub: Repository auf {0} gesetzt
fr Vidéos de GitHub : dépôt réglé sur {0}
it Video da GitHub: repository impostato su {0}
rm Videos da GitHub: repository mess sin {0}
= Videos from GitHub: start check {0}
de Videos von GitHub: Start-Prüfung {0}
fr Vidéos de GitHub : contrôle du lancement {0}
it Video da GitHub: controllo avvio {0}
rm Videos da GitHub: controlla dal start {0}
= Videos from GitHub: start refused: HTTP {0}
de Videos von GitHub: Start abgelehnt: HTTP {0}
fr Vidéos de GitHub : lancement refusé : HTTP {0}
it Video da GitHub: avvio rifiutato: HTTP {0}
rm Videos da GitHub: start refusà: HTTP {0}
= Videos from GitHub: start {0}
de Videos von GitHub: Start {0}
fr Vidéos de GitHub : lancement {0}
it Video da GitHub: avvio {0}
rm Videos da GitHub: start {0}
= Videos from GitHub: state {0}
de Videos von GitHub: Stand {0}
fr Vidéos de GitHub : état {0}
it Video da GitHub: stato {0}
rm Videos da GitHub: stadi {0}
= Videos from GitHub: {0}
de Videos von GitHub: {0}
fr Vidéos de GitHub : {0}
it Video da GitHub: {0}
rm Videos da GitHub: {0}
= Videos from GitHub: {0} (run {1}) -> backpack «Für alle › {2}»: {3}
de Videos von GitHub: {0} (Lauf {1}) → Rucksack «Für alle › {2}»: {3}
fr Vidéos de GitHub : {0} (exécution {1}) → sac à dos «Pour tous › {2}» : {3}
it Video da GitHub: {0} (esecuzione {1}) → zaino «Per tutti › {2}»: {3}
rm Videos da GitHub: {0} (run {1}) → satgados «Per tuts › {2}»: {3}
= Videos from GitHub: {0} topic suggestions from the cloud
de Videos von GitHub: {0} Themen-Vorschläge aus der Cloud
fr Vidéos de GitHub : {0} propositions de sujets du cloud
it Video da GitHub: {0} proposte di temi dal cloud
rm Videos da GitHub: {0} propostas da temas da la cloud
= Videos from GitHub: {0} {1}
de Videos von GitHub: {0} {1}
fr Vidéos de GitHub : {0} {1}
it Video da GitHub: {0} {1}
rm Videos da GitHub: {0} {1}
= Videos from GitHub: «Create» by the administrator
de Videos von GitHub: «Erstellen» vom Administrator
fr Vidéos de GitHub : «Créer» par l'administrateur
it Video da GitHub: «Crea» dall'amministratore
rm Videos da GitHub: «Crear» da l'administratur
= Videos from GitHub: «Fetch now» by the administrator
de Videos von GitHub: «Jetzt holen» vom Administrator
fr Vidéos de GitHub : «Récupérer maintenant» par l'administrateur
it Video da GitHub: «Scarica ora» dall'amministratore
rm Videos da GitHub: «Chargiar ussa» da l'administratur
= View taken over from the {a}: {0}
de Ansicht übernommen von {a}: {0}
fr Vue reprise de {a} : {0}
it Vista ripresa da {a}: {0}
rm Vista surpigliada da {a}: {0}
= VNC: password {a} by {b}
de VNC: Passwort {a} von {b}
fr VNC : mot de passe {a} par {b}
it VNC: password {a} da {b}
rm VNC: pled-clav {a} da {b}
= VNC: refused a connection from another web page ({0})
de VNC: Verbindung von einer fremden Webseite abgelehnt ({0})
fr VNC : connexion d'une autre page web refusée ({0})
it VNC: connessione da un'altra pagina web rifiutata ({0})
rm VNC: connexiun d'ina autra pagina web refusada ({0})
= VNC: service did not start ({0}) {a}
de VNC: Dienst nicht gestartet ({0}) {a}
fr VNC : le service n'a pas démarré ({0}) {a}
it VNC: il servizio non è partito ({0}) {a}
rm VNC: il servetsch n'è betg partì ({0}) {a}
= VNC: service started ({0}, 127.0.0.1:{1})
de VNC: Dienst gestartet ({0}, 127.0.0.1:{1})
fr VNC : service démarré ({0}, 127.0.0.1:{1})
it VNC: servizio avviato ({0}, 127.0.0.1:{1})
rm VNC: servetsch partì ({0}, 127.0.0.1:{1})
= VNC: service stopped
de VNC: Dienst gestoppt
fr VNC : service arrêté
it VNC: servizio fermato
rm VNC: servetsch fermà
= VNC: switched off by {a}
de VNC: ausgeschaltet von {a}
fr VNC : désactivé par {a}
it VNC: spento da {a}
rm VNC: deactivà da {a}
= VNC: switched on by {a}
de VNC: eingeschaltet von {a}
fr VNC : activé par {a}
it VNC: attivato da {a}
rm VNC: activà da {a}
= VNC: wrong VNC password ({a}, {0})
de VNC: falsches VNC-Passwort ({a}, {0})
fr VNC : mauvais mot de passe VNC ({a}, {0})
it VNC: password VNC errata ({a}, {0})
rm VNC: fauss pled-clav VNC ({a}, {0})
= VNC: {a} connected from {0}
de VNC: {a} verbunden von {0}
fr VNC : {a} connecté depuis {0}
it VNC: {a} collegato da {0}
rm VNC: {a} collià da {0}
= VNC: {a} disconnected ({0} min, {1} KB)
de VNC: {a} getrennt ({0} Min., {1} KB)
fr VNC : {a} déconnecté ({0} min, {1} Ko)
it VNC: {a} disconnesso ({0} min, {1} KB)
rm VNC: {a} deconnectà ({0} min, {1} KB)
= VNC: {a} installs {0} -> {b}
de VNC: {a} installiert {0} → {b}
fr VNC : {a} installe {0} → {b}
it VNC: {a} installa {0} → {b}
rm VNC: {a} installescha {0} → {b}
= VNC: {a} tried to switch on - {b}
de VNC: {a} wollte einschalten – {b}
fr VNC : {a} a essayé d'activer – {b}
it VNC: {a} ha provato ad attivare – {b}
rm VNC: {a} ha empruvà d'activar – {b}
= Vorführung refused (not the owner / operator mode)
de Vorführung abgelehnt (nicht der Besitzer / Bedienmodus)
fr Démonstration refusée (pas le propriétaire / mode opérateur)
it Dimostrazione rifiutata (non il proprietario / modalità operatore)
rm Demonstraziun refusada (betg il possessur / modus d'operatur)
= Wake-up alarm off ({a})
de Wecker aus ({a})
fr Réveil arrêté ({a})
it Sveglia spenta ({a})
rm Svegliarin deactivà ({a})
= Wake-up alarm rings{a} ({b})
de Wecker klingelt{a} ({b})
fr Le réveil sonne{a} ({b})
it La sveglia suona{a} ({b})
rm Il svegliarin suna{a} ({b})
= Wake-up alarm: direction for the night = pan {0} %, tilt {1} % ({a})
de Wecker: Richtung für die Nacht = Schwenk {0} %, Neigung {1} % ({a})
fr Réveil : direction pour la nuit = pan {0} %, tilt {1} % ({a})
it Sveglia: direzione per la notte = pan {0} %, tilt {1} % ({a})
rm Svegliarin: direcziun per la notg = pan {0} %, tilt {1} % ({a})
= Wake-up alarm: good night - the camera looks away ({a})
de Wecker: gute Nacht – die Kamera schaut weg ({a})
fr Réveil : bonne nuit – la caméra regarde ailleurs ({a})
it Sveglia: buona notte – la camera guarda altrove ({a})
rm Svegliarin: buna notg – la camera guarda davent ({a})
= Wake-up alarm: night - the camera looks away from the sleeping place
de Wecker: Nacht – die Kamera schaut vom Schlafplatz weg
fr Réveil : nuit – la caméra ne regarde pas l'endroit où l'on dort
it Sveglia: notte – la camera guarda lontano dal posto letto
rm Svegliarin: notg – la camera guarda davent da la plazza da durmir
= Wake-up alarm: snooze {0} min ({a})
de Wecker: {0} Min. schlummern ({a})
fr Réveil : répéter dans {0} min ({a})
it Sveglia: posticipa {0} min ({a})
rm Svegliarin: durmigliar {0} min ({a})
= Wake-up came late: planned {0}, started {1} - the RTC alarm did not start the Pi (X1206 power cut? EEPROM?)
de Zu spät aufgewacht: geplant {0}, gestartet {1} – die Weckzeit hat den Pi nicht gestartet (X1206 ohne Strom? EEPROM?)
fr Réveil tardif : prévu {0}, démarré {1} – le réveil RTC n'a pas démarré le Pi (X1206 sans courant ? EEPROM ?)
it Risveglio in ritardo: previsto {0}, avviato {1} – la sveglia RTC non ha avviato il Pi (X1206 senza corrente? EEPROM?)
rm Sa svegliada memia tard: planisà {0}, partì {1} – il svegliarin RTC n'ha betg fatg partir il Pi (X1206 senza current? EEPROM?)
= Wake-up gestures: {0}
de Weck-Gesten: {0}
fr Gestes de réveil : {0}
it Gesti della sveglia: {0}
rm Gests dal svegliarin: {0}
= Wake-up light: {0}
de Weck-Licht: {0}
fr Lumière de réveil : {0}
it Luce della sveglia: {0}
rm Glisch dal svegliarin: {0}
= Walk test ended ({a}): person recognised {0}x{b}, movement without person {1}x
de Gehtest beendet ({a}): Person {0}x erkannt{b}, Bewegung ohne Person {1}x
fr Test de passage terminé ({a}) : personne reconnue {0}x{b}, mouvement sans personne {1}x
it Test di passaggio finito ({a}): persona riconosciuta {0}x{b}, movimento senza persona {1}x
rm Test da passar terminà ({a}): persuna renconuschida {0}x{b}, moviment senza persuna {1}x
= Walk test picture: {0}
de Bild vom Gehtest: {0}
fr Image du test de passage : {0}
it Immagine del test di passaggio: {0}
rm Maletg dal test da passar: {0}
= Walk test started ({a}) - walk past the camera; no alarms for {0} minutes
de Gehtest gestartet ({a}) – geh an der Kamera vorbei; {0} Minuten lang keine Alarme
fr Test de passage démarré ({a}) – passe devant la caméra ; pas d'alarmes pendant {0} minutes
it Test di passaggio avviato ({a}) – passa davanti alla camera; nessun allarme per {0} minuti
rm Test da passar partì ({a}) – va sper la camera vi; nagins alarms durant {0} minutas
= Walk test: the head lost you{a} (pan {0} %)
de Gehtest: der Kopf hat dich verloren{a} (Schwenk {0} %)
fr Test de passage : la tête t'a perdu{a} (pan {0} %)
it Test di passaggio: la testa ti ha perso{a} (pan {0} %)
rm Test da passar: il chau t'ha pers{a} (pan {0} %)
= Walk test: {0}
de Gehtest: {0}
fr Test de passage : {0}
it Test di passaggio: {0}
rm Test da passar: {0}
= WARNING: the web page has no password and is reachable from the network - use --web-password, --bind 127.0.0.1 or a VPN
de WARNUNG: die Webseite hat kein Passwort und ist aus dem Netz erreichbar – --web-password, --bind 127.0.0.1 oder ein VPN benutzen
fr ATTENTION : la page web n'a pas de mot de passe et est joignable depuis le réseau – utiliser --web-password, --bind 127.0.0.1 ou un VPN
it ATTENZIONE: la pagina web non ha password ed è raggiungibile dalla rete – usare --web-password, --bind 127.0.0.1 o una VPN
rm ATTENZIUN: la pagina web n'ha nagin pled-clav ed è cuntanschibla da la rait – duvrar --web-password, --bind 127.0.0.1 u in VPN
= Watchdog: the servo loop hung - the move is not continued
de Überwachung: die Servo-Schleife hing – die Bewegung wird nicht fortgesetzt
fr Surveillance : la boucle des servos était bloquée – le mouvement ne continue pas
it Sorveglianza: il ciclo dei servo era bloccato – il movimento non continua
rm Surveglianza: la schlaifa dals servos era bloccada – il moviment na cuntinuescha betg
= Watcher of the test version runs (PID {0}) - test version {1} on port {2}, page of the watcher on port {3}
de Aufpasser der Testversion läuft (PID {0}) – Testversion {1} auf Port {2}, seine Seite auf Port {3}
fr Le gardien de la version de test tourne (PID {0}) – version de test {1} sur le port {2}, sa page sur le port {3}
it Il guardiano della versione di prova è attivo (PID {0}) – versione di prova {1} sulla porta {2}, la sua pagina sulla porta {3}
rm Il guardian da la versiun da test curra (PID {0}) – versiun da test {1} sin port {2}, sia pagina sin port {3}
= Watcher of the test version: {0}
de Aufpasser der Testversion: {0}
fr Gardien de la version de test : {0}
it Guardiano della versione di prova: {0}
rm Guardian da la versiun da test: {0}
= Waypoint added at pan {0}% / tilt {1}%  ->  {2}
de Wegpunkt hinzugefügt bei Schwenk {0}% / Neigung {1}%  →  {2}
fr Point de passage ajouté à pan {0}% / tilt {1}%  →  {2}
it Punto di passaggio aggiunto a pan {0}% / tilt {1}%  →  {2}
rm Punct da passagi agiuntà tar pan {0}% / tilt {1}%  →  {2}
= Waypoint added at pan {0}% / tilt {1}% (web)  ->  {2}
de Wegpunkt hinzugefügt bei Schwenk {0}% / Neigung {1}% (Web)  →  {2}
fr Point de passage ajouté à pan {0}% / tilt {1}% (web)  →  {2}
it Punto di passaggio aggiunto a pan {0}% / tilt {1}% (web)  →  {2}
rm Punct da passagi agiuntà tar pan {0}% / tilt {1}% (web)  →  {2}
= Waypoints cleared
de Wegpunkte gelöscht
fr Points de passage effacés
it Punti di passaggio cancellati
rm Puncts da passagi stizzads
= Waypoints cleared (web)
de Wegpunkte gelöscht (Web)
fr Points de passage effacés (web)
it Punti di passaggio cancellati (web)
rm Puncts da passagi stizzads (web)
= WEATHER WARNING: {a}{b}
de WETTER-WARNUNG: {a}{b}
fr ALERTE MÉTÉO : {a}{b}
it ALLERTA METEO: {a}{b}
rm AVERTIMENT DA L'AURA: {a}{b}
= Weather: borders of the map: {0}
de Wetter: Grenzen auf der Karte: {0}
fr Météo : frontières de la carte : {0}
it Meteo: confini della mappa: {0}
rm Aura: cunfins da la charta: {0}
= Weather: fine forecast: {0}
de Wetter: feine Vorhersage: {0}
fr Météo : prévision fine : {0}
it Meteo: previsione dettagliata: {0}
rm Aura: prognosa fina: {0}
= Weather: forecast map: {0}
de Wetter: Vorhersage-Karte: {0}
fr Météo : carte des prévisions : {0}
it Meteo: mappa delle previsioni: {0}
rm Aura: charta da la prognosa: {0}
= Weather: satellite times: {0}
de Wetter: Zeiten der Satellitenbilder: {0}
fr Météo : heures des images satellite : {0}
it Meteo: orari del satellite: {0}
rm Aura: temps dal satellit: {0}
= Weather: {0}
de Wetter: {0}
fr Météo : {0}
it Meteo: {0}
rm Aura: {0}
= Web control started: {a}://<ip>:{0}/  (raw stream: /video_feed)
de Web-Steuerung gestartet: {a}://<ip>:{0}/  (Video direkt: /video_feed)
fr Commande web démarrée : {a}://<ip>:{0}/  (vidéo directe : /video_feed)
it Controllo web avviato: {a}://<ip>:{0}/  (video diretto: /video_feed)
rm Cumond web partì: {a}://<ip>:{0}/  (video direct: /video_feed)
= Web page NOT started: port {0} is used by another program (an older MoveEye still running?). Stop it, e.g.: systemctl --user stop motionwatch  -  trying again every 10 s
de Webseite NICHT gestartet: Port {0} wird von einem anderen Programm benutzt (läuft noch eine ältere MoveEye?). Beenden z. B. mit: systemctl --user stop motionwatch  –  neuer Versuch alle 10 s
fr Page web NON démarrée : le port {0} est utilisé par un autre programme (un ancien MoveEye tourne encore ?). L'arrêter p. ex. avec : systemctl --user stop motionwatch  –  nouvel essai toutes les 10 s
it Pagina web NON avviata: la porta {0} è usata da un altro programma (gira ancora un vecchio MoveEye?). Fermarlo p. es. con: systemctl --user stop motionwatch  –  riprovo ogni 10 s
rm Pagina web BETG partida: il port {0} vegn duvrà d'in auter program (curra anc ina veglia MoveEye?). Fermar p. ex. cun: systemctl --user stop motionwatch  –  nova emprova mintga 10 s
= Web password removed
de Web-Passwort entfernt
fr Mot de passe web supprimé
it Password web rimossa
rm Pled-clav web allontanà
= Web password set
de Web-Passwort gesetzt
fr Mot de passe web défini
it Password web impostata
rm Pled-clav web fixà
= Web push failed: {0}
de Web-Push fehlgeschlagen: {0}
fr Échec du web push : {0}
it Web push non riuscito: {0}
rm Web push betg reussì: {0}
= Web push sent to {0} device(s)
de Web-Push an {0} Gerät(e) gesendet
fr Web push envoyé à {0} appareil(s)
it Web push inviato a {0} dispositivo/i
rm Web push tramess a {0} apparat(s)
= Web push switched on for {a}
de Web-Push eingeschaltet für {a}
fr Web push activé pour {a}
it Web push attivato per {a}
rm Web push activà per {a}
= Web push: {0} device(s) no longer subscribed - removed
de Web-Push: {0} Gerät(e) nicht mehr angemeldet – entfernt
fr Web push : {0} appareil(s) plus abonné(s) – supprimé(s)
it Web push: {0} dispositivo/i non più iscritto/i – rimosso/i
rm Web push: {0} apparat(s) betg pli abunà(ds) – allontanà(ds)
= Web simulator connected (host mode, WebSocket) from {0}
de Web-Simulator verbunden (Webspace-Modus, WebSocket) von {0}
fr Simulateur web connecté (mode hébergeur, WebSocket) depuis {0}
it Simulatore web collegato (modalità host, WebSocket) da {0}
rm Simulatur web collià (modus da host, WebSocket) da {0}
= Web simulator gone ({0}, {1} KB)
de Web-Simulator weg ({0}, {1} KB)
fr Simulateur web parti ({0}, {1} Ko)
it Simulatore web assente ({0}, {1} KB)
rm Simulatur web davent ({0}, {1} KB)
= Web simulator: a newer window ({0}) took over from {1}
de Web-Simulator: ein neueres Fenster ({0}) hat von {1} übernommen
fr Simulateur web : une fenêtre plus récente ({0}) a pris le relais de {1}
it Simulatore web: una finestra più recente ({0}) è subentrata a {1}
rm Simulatur web: ina fanestra pli nova ({0}) ha surpiglià da {1}
= Web simulator: its tab is in the background - picture paused
de Web-Simulator: sein Tab ist im Hintergrund – Bild pausiert
fr Simulateur web : son onglet est en arrière-plan – image en pause
it Simulatore web: la sua scheda è in secondo piano – immagine in pausa
rm Simulatur web: ses tab è davos – maletg en pausa
= Web simulator: its tab is visible again
de Web-Simulator: sein Tab ist wieder sichtbar
fr Simulateur web : son onglet est de nouveau visible
it Simulatore web: la sua scheda è di nuovo visibile
rm Simulatur web: ses tab è puspè visibel
= Web stream: pip install flask
de Web-Seite: es fehlt flask (pip install flask)
fr Page web : il manque flask (pip install flask)
it Pagina web: manca flask (pip install flask)
rm Pagina web: i manca flask (pip install flask)
= Web watchdog: port {0} stays busy - the web page ({1}) could not start afresh
de Web-Überwachung: Port {0} bleibt belegt – die Webseite ({1}) konnte nicht frisch starten
fr Surveillance web : le port {0} reste occupé – la page web ({1}) n'a pas pu redémarrer
it Sorveglianza web: la porta {0} resta occupata – la pagina web ({1}) non è ripartita
rm Surveglianza web: il port {0} resta occupà – la pagina web ({1}) n'ha betg pudì partir da nov
= Web watchdog: the web page ({0}, port {1}) started afresh
de Web-Überwachung: Webseite ({0}, Port {1}) frisch gestartet
fr Surveillance web : page web ({0}, port {1}) redémarrée
it Sorveglianza web: pagina web ({0}, porta {1}) riavviata
rm Surveglianza web: pagina web ({0}, port {1}) reaviada
= Web watchdog: {a} - {0}; diagnosis: {b}
de Web-Überwachung: {a} – {0}; Diagnose: {b}
fr Surveillance web : {a} – {0} ; diagnostic : {b}
it Sorveglianza web: {a} – {0}; diagnosi: {b}
rm Surveglianza web: {a} – {0}; diagnosa: {b}
= web: app key «{0}» blocked
de Web: App-Schlüssel «{0}» gesperrt
fr web : clé d'app «{0}» bloquée
it web: chiave app «{0}» bloccata
rm web: clav d'app «{0}» bloccada
= web: app key «{0}» made
de Web: App-Schlüssel «{0}» erstellt
fr web : clé d'app «{0}» créée
it web: chiave app «{0}» creata
rm web: clav d'app «{0}» creada
= Web: German texts of the page «{0}»: {1}: {2}
de Web: deutsche Texte der Seite «{0}»: {1}: {2}
fr Web : textes allemands de la page «{0}» : {1} : {2}
it Web: testi tedeschi della pagina «{0}»: {1}: {2}
rm Web: texts tudestgs da la pagina «{0}»: {1}: {2}
= Weekly check: {0}
de Wöchentliche Prüfung: {0}
fr Contrôle hebdomadaire : {0}
it Controllo settimanale: {0}
rm Controlla emnila: {0}
= Weekly detection report not sent (no push channel){a}
de Wochenbericht der Erkennung nicht gesendet (kein Push-Kanal){a}
fr Rapport hebdomadaire de détection non envoyé (pas de canal push){a}
it Rapporto settimanale di rilevamento non inviato (nessun canale push){a}
rm Rapport emnil da la renconuschientscha betg tramess (nagin chanal da push){a}
= Weekly detection report sent{a}
de Wochenbericht der Erkennung gesendet{a}
fr Rapport hebdomadaire de détection envoyé{a}
it Rapporto settimanale di rilevamento inviato{a}
rm Rapport emnil da la renconuschientscha tramess{a}
= Weekly detection report: {0}
de Wochenbericht der Erkennung: {0}
fr Rapport hebdomadaire de détection : {0}
it Rapporto settimanale di rilevamento: {0}
rm Rapport emnil da la renconuschientscha: {0}
= Weekly recognition check: score {0}
de Wöchentliche Erkennungs-Prüfung: Note {0}
fr Contrôle hebdomadaire de la détection : note {0}
it Controllo settimanale del rilevamento: punteggio {0}
rm Controlla emnila da la renconuschientscha: nota {0}
= What if: {0} re-enacted in the simulator ({a}, {1} h)
de Was wäre wenn: {0} im Simulator nachgespielt ({a}, {1} h)
fr Et si : {0} rejoué dans le simulateur ({a}, {1} h)
it Cosa se: {0} rifatto nel simulatore ({a}, {1} h)
rm Tge fiss sche: {0} suenterfatg en il simulatur ({a}, {1} h)
= Why no alarm window: {0}
de Fenster «Warum kein Alarm?»: {0}
fr Fenêtre «Pourquoi pas d’alarme ?» : {0}
it Finestra «Perché nessun allarme?»: {0}
rm Fanestra «Pertge nagin alarm?»: {0}
= Wi-Fi guard error (restarted): {0}: {1}
de Fehler im WLAN-Wächter (neu gestartet): {0}: {1}
fr Erreur du gardien Wi-Fi (redémarré) : {0} : {1}
it Errore del guardiano Wi-Fi (riavviato): {0}: {1}
rm Errur dal guardian Wi-Fi (reavià): {0}: {1}
= Wi-Fi guard: listening with {0} ({1})
de WLAN-Wächter: hört mit {0} ({1})
fr Gardien Wi-Fi : écoute avec {0} ({1})
it Guardiano Wi-Fi: ascolta con {0} ({1})
rm Guardian Wi-Fi: taidla cun {0} ({1})
= Wi-Fi monitor error: {0}
de Fehler der WLAN-Überwachung: {0}
fr Erreur de la surveillance Wi-Fi : {0}
it Errore del monitor Wi-Fi: {0}
rm Errur da la surveglianza Wi-Fi: {0}
= Wi-Fi network removed
de WLAN entfernt
fr Réseau Wi-Fi supprimé
it Rete Wi-Fi rimossa
rm Rait Wi-Fi allontanada
= Wi-Fi network saved: {0} (connects automatically{a})
de WLAN gespeichert: {0} (verbindet von selbst{a})
fr Réseau Wi-Fi enregistré : {0} (connexion automatique{a})
it Rete Wi-Fi salvata: {0} (si collega da sola{a})
rm Rait Wi-Fi memorisada: {0} (sa collia da sasez{a})
= Wi-Fi scan: {0} network(s)
de WLAN-Suche: {0} Netz(e)
fr Recherche Wi-Fi : {0} réseau(x)
it Ricerca Wi-Fi: {0} rete/i
rm Tschertga da Wi-Fi: {0} rait(s)
= Wi-Fi signal ok again: {a} dBm
de WLAN-Signal wieder gut: {a} dBm
fr Signal Wi-Fi de nouveau bon : {a} dBm
it Segnale Wi-Fi di nuovo buono: {a} dBm
rm Signal Wi-Fi puspè bun: {a} dBm
= Wi-Fi signal weak: {a} dBm
de WLAN-Signal schwach: {a} dBm
fr Signal Wi-Fi faible : {a} dBm
it Segnale Wi-Fi debole: {a} dBm
rm Signal Wi-Fi flaivel: {a} dBm
= Wi-Fi {0}: {a}
de WLAN {0}: {a}
fr Wi-Fi {0} : {a}
it Wi-Fi {0}: {a}
rm Wi-Fi {0}: {a}
= Wi-Fi «{a}» may now be used by every adapter
de WLAN «{a}» darf jetzt von jedem Adapter benutzt werden
fr Le Wi-Fi «{a}» peut maintenant être utilisé par chaque adaptateur
it Il Wi-Fi «{a}» ora può essere usato da ogni adattatore
rm Il Wi-Fi «{a}» dastga ussa vegnir duvrà da mintga adapter
= Wi-Fi: switching to {0}{a}
de WLAN: wechselt zu {0}{a}
fr Wi-Fi : passage à {0}{a}
it Wi-Fi: passaggio a {0}{a}
rm Wi-Fi: mida a {0}{a}
= Wi-Fi: {0} failed ({a}){b}
de WLAN: {0} fehlgeschlagen ({a}){b}
fr Wi-Fi : échec de {0} ({a}){b}
it Wi-Fi: {0} non riuscito ({a}){b}
rm Wi-Fi: {0} betg reussì ({a}){b}
= Wide infrared light {a}
de Breites Infrarot-Licht {a}
fr Lumière infrarouge large {a}
it Luce infrarossa ampia {a}
rm Glisch infracotschna lada {a}
= Wildcamp package deleted
de Wildcamp-Paket gelöscht
fr Paquet Wildcamp supprimé
it Pacchetto Wildcamp eliminato
rm Pachet Wildcamp stizzà
= Wildcamp package installed ({0}, {1} MB)
de Wildcamp-Paket installiert ({0}, {1} MB)
fr Paquet Wildcamp installé ({0}, {1} Mo)
it Pacchetto Wildcamp installato ({0}, {1} MB)
rm Pachet Wildcamp installà ({0}, {1} MB)
= Wildcamp package not installed: {a}
de Wildcamp-Paket nicht installiert: {a}
fr Paquet Wildcamp non installé : {a}
it Pacchetto Wildcamp non installato: {a}
rm Pachet Wildcamp betg installà: {a}
= Wildlife photo: {0}
de Tierfoto: {0}
fr Photo d'animal : {0}
it Foto dell'animale: {0}
rm Foto d'animal: {0}
= Wildlife: photo of the animal (simulation - not saved)
de Wildtiere: Foto vom Tier (Simulation – nicht gespeichert)
fr Animaux sauvages : photo de l'animal (simulation – non enregistrée)
it Animali selvatici: foto dell'animale (simulazione – non salvata)
rm Selvaschina: foto da l'animal (simulaziun – betg memorisada)
= Wildlife: photo of the animal saved: {a}
de Wildtiere: Foto vom Tier gespeichert: {a}
fr Animaux sauvages : photo de l'animal enregistrée : {a}
it Animali selvatici: foto dell'animale salvata: {a}
rm Selvaschina: foto da l'animal memorisada: {a}
= Wind meter GPIO {0}: {1}
de Windmesser GPIO {0}: {1}
fr Anémomètre GPIO {0} : {1}
it Anemometro GPIO {0}: {1}
rm Mesirader dal vent GPIO {0}: {1}
= Wind protection: movement in a plant area held back ({a}; no AI person, no heat)
de Wind-Schutz: Bewegung bei Pflanzen zurückgehalten ({a}; keine Person laut KI, keine Wärme)
fr Protection contre le vent : mouvement dans une zone de plantes retenu ({a} ; pas de personne selon l'IA, pas de chaleur)
it Protezione vento: movimento in una zona di piante trattenuto ({a}; nessuna persona per l'IA, nessun calore)
rm Protecziun cunter vent: moviment tar plantas retegnì ({a}; nagina persuna tenor l'IA, nagina chalur)
= Wind protection: movement in a plant area stayed {0} s - counts ({a})
de Wind-Schutz: Bewegung bei Pflanzen blieb {0} s – zählt ({a})
fr Protection contre le vent : mouvement dans une zone de plantes resté {0} s – compte ({a})
it Protezione vento: movimento in una zona di piante rimasto {0} s – conta ({a})
rm Protecziun cunter vent: moviment tar plantas è restà {0} s – dumbra ({a})
= Wind protection: {0}
de Wind-Schutz: {0}
fr Protection contre le vent : {0}
it Protezione vento: {0}
rm Protecziun cunter vent: {0}
= Wind: {0} (score {1}, threshold x{2})
de Wind: {0} (Wert {1}, Schwelle x{2})
fr Vent : {0} (valeur {1}, seuil x{2})
it Vento: {0} (valore {1}, soglia x{2})
rm Vent: {0} (valur {1}, limit x{2})
= Window magnifier: {0}
de Lupe im Fenster: {0}
fr Loupe de la fenêtre : {0}
it Lente nella finestra: {0}
rm Lupa en la fanestra: {0}
= Window to the past: still not saved: {0}
de Zeitfenster: Bild nicht gespeichert: {0}
fr Fenêtre sur le passé : image non enregistrée : {0}
it Finestra sul passato: immagine non salvata: {0}
rm Fanestra en il passà: maletg betg memorisà: {0}
= Window to the past: thinning {0}
de Zeitfenster: Ausdünnen {0}
fr Fenêtre sur le passé : éclaircissage {0}
it Finestra sul passato: sfoltimento {0}
rm Fanestra en il passà: reducir {0}
= Window to the past: {0}
de Zeitfenster: {0}
fr Fenêtre sur le passé : {0}
it Finestra sul passato: {0}
rm Fanestra en il passà: {0}
= Window to the past: {0} old stills thinned out, {1} MB left
de Zeitfenster: {0} alte Bilder ausgedünnt, noch {1} MB
fr Fenêtre sur le passé : {0} anciennes images éclaircies, reste {1} Mo
it Finestra sul passato: {0} vecchie immagini sfoltite, restano {1} MB
rm Fanestra en il passà: {0} maletgs vegls reducids, restan {1} MB
= Window: acknowledge button: {0}
de Fenster: Knopf «Quittieren»: {0}
fr Fenêtre : bouton «Acquitter» : {0}
it Finestra: pulsante «Conferma»: {0}
rm Fanestra: buttun «Quittar»: {0}
= window: app key «{0}» blocked
de Fenster: App-Schlüssel «{0}» gesperrt
fr fenêtre : clé d'app «{0}» bloquée
it finestra: chiave app «{0}» bloccata
rm fanestra: clav d'app «{0}» bloccada
= window: app key «{0}» made
de Fenster: App-Schlüssel «{0}» erstellt
fr fenêtre : clé d'app «{0}» créée
it finestra: chiave app «{0}» creata
rm fanestra: clav d'app «{0}» creada
= Window: Apple Home: {0}
de Fenster: Apple Home: {0}
fr Fenêtre : Apple Home : {0}
it Finestra: Apple Home: {0}
rm Fanestra: Apple Home: {0}
= Window: battery lines: {0}
de Fenster: Akku-Zeilen: {0}
fr Fenêtre : lignes batterie : {0}
it Finestra: righe batteria: {0}
rm Fanestra: lingias da l'accu: {0}
= Window: charge anyway: {0}
de Fenster: trotzdem laden: {0}
fr Fenêtre : charger quand même : {0}
it Finestra: carica comunque: {0}
rm Fanestra: tuttina chargiar: {0}
= Window: charge LED section: {0}
de Fenster: Abschnitt Lade-LED: {0}
fr Fenêtre : section LED de charge : {0}
it Finestra: sezione LED di carica: {0}
rm Fanestra: secziun LED da chargiar: {0}
= Window: Claude Code section: {0}
de Fenster: Abschnitt Claude Code: {0}
fr Fenêtre : section Claude Code : {0}
it Finestra: sezione Claude Code: {0}
rm Fanestra: secziun Claude Code: {0}
= Window: detection profile: {0}
de Fenster: Erkennungs-Profil: {0}
fr Fenêtre : profil de détection : {0}
it Finestra: profilo di rilevamento: {0}
rm Fanestra: profil da renconuschientscha: {0}
= Window: developer copy section: {0}
de Fenster: Abschnitt Entwickler-Kopie: {0}
fr Fenêtre : section copie de développement : {0}
it Finestra: sezione copia per sviluppo: {0}
rm Fanestra: secziun copia da svilup: {0}
= Window: fire watch: {0}
de Fenster: Glut-Wächter: {0}
fr Fenêtre : gardien des braises : {0}
it Finestra: guardiano delle braci: {0}
rm Fanestra: guardian da la brasa: {0}
= Window: Flipper section: {0}
de Fenster: Abschnitt Flipper: {0}
fr Fenêtre : section Flipper : {0}
it Finestra: sezione Flipper: {0}
rm Fanestra: secziun Flipper: {0}
= Window: game controller section: {0}
de Fenster: Abschnitt Game-Controller: {0}
fr Fenêtre : section manette de jeu : {0}
it Finestra: sezione controller di gioco: {0}
rm Fanestra: secziun controller da gieu: {0}
= Window: guests expected: {0}
de Fenster: Gäste erwartet: {0}
fr Fenêtre : invités attendus : {0}
it Finestra: ospiti attesi: {0}
rm Fanestra: giasts spetgads: {0}
= Window: light pause: {0}
de Fenster: Licht-Pause: {0}
fr Fenêtre : pause lumière : {0}
it Finestra: pausa luce: {0}
rm Fanestra: pausa da la glisch: {0}
= window: link for a phone of «{0}» made (valid 10 min, once)
de Fenster: Link für ein Handy von «{0}» erstellt (10 Min. gültig, einmal)
fr fenêtre : lien pour un téléphone de «{0}» créé (valable 10 min, une fois)
it finestra: link per un telefono di «{0}» creato (valido 10 min, una volta)
rm fanestra: colliaziun per in telefonin da «{0}» creada (valaivla 10 min, ina giada)
= Window: network share: {0}
de Fenster: Netzwerk-Freigabe: {0}
fr Fenêtre : partage réseau : {0}
it Finestra: condivisione di rete: {0}
rm Fanestra: cundivisiun en la rait: {0}
= window: new password for «{0}»
de Fenster: neues Passwort für «{0}»
fr fenêtre : nouveau mot de passe pour «{0}»
it finestra: nuova password per «{0}»
rm fanestra: nov pled-clav per «{0}»
= Window: new video: {0}
de Fenster: neues Video: {0}
fr Fenêtre : nouvelle vidéo : {0}
it Finestra: nuovo video: {0}
rm Fanestra: nov video: {0}
= Window: packages section: {0}
de Fenster: Abschnitt Pakete: {0}
fr Fenêtre : section paquets : {0}
it Finestra: sezione pacchetti: {0}
rm Fanestra: secziun pachets: {0}
= Window: phone hotspot: {0}
de Fenster: Handy-Hotspot: {0}
fr Fenêtre : hotspot du téléphone : {0}
it Finestra: hotspot del telefono: {0}
rm Fanestra: hotspot dal telefonin: {0}
= Window: Pi system update section: {0}
de Fenster: Abschnitt Pi-System aktualisieren: {0}
fr Fenêtre : section mise à jour du système Pi : {0}
it Finestra: sezione aggiornamento sistema Pi: {0}
rm Fanestra: secziun actualisar il sistem dal Pi: {0}
= Window: push cards: {0}
de Fenster: Push-Karten: {0}
fr Fenêtre : cartes push : {0}
it Finestra: schede push: {0}
rm Fanestra: cartas da push: {0}
= Window: push pause: {0}
de Fenster: Push-Pause: {0}
fr Fenêtre : pause push : {0}
it Finestra: pausa push: {0}
rm Fanestra: pausa da push: {0}
= Window: QR buttons ({0}): {1}
de Fenster: QR-Knöpfe ({0}): {1}
fr Fenêtre : boutons QR ({0}) : {1}
it Finestra: pulsanti QR ({0}): {1}
rm Fanestra: buttuns QR ({0}): {1}
= Window: QR cards: {0}
de Fenster: QR-Karten: {0}
fr Fenêtre : cartes QR : {0}
it Finestra: carte QR: {0}
rm Fanestra: cartas QR: {0}
= Window: security section: {0}
de Fenster: Abschnitt Sicherheit: {0}
fr Fenêtre : section sécurité : {0}
it Finestra: sezione sicurezza: {0}
rm Fanestra: secziun segirezza: {0}
= Window: servo buttons: {0}
de Fenster: Servo-Knöpfe: {0}
fr Fenêtre : boutons servo : {0}
it Finestra: pulsanti servo: {0}
rm Fanestra: buttuns dals servos: {0}
= Window: sleep: {0}
de Fenster: Schlafen: {0}
fr Fenêtre : veille : {0}
it Finestra: sospensione: {0}
rm Fanestra: durmir: {0}
= Window: SmallTV section: {0}
de Fenster: Abschnitt SmallTV: {0}
fr Fenêtre : section SmallTV : {0}
it Finestra: sezione SmallTV: {0}
rm Fanestra: secziun SmallTV: {0}
= Window: SmallTV: {0}
de Fenster: SmallTV: {0}
fr Fenêtre : SmallTV : {0}
it Finestra: SmallTV: {0}
rm Fanestra: SmallTV: {0}
= Window: status LED section: {0}
de Fenster: Abschnitt Status-LED: {0}
fr Fenêtre : section LED d'état : {0}
it Finestra: sezione LED di stato: {0}
rm Fanestra: secziun LED da status: {0}
= Window: Tailscale certificate: {0}
de Fenster: Tailscale-Zertifikat: {0}
fr Fenêtre : certificat Tailscale : {0}
it Finestra: certificato Tailscale: {0}
rm Fanestra: certificat Tailscale: {0}
= Window: test version section: {0}
de Fenster: Abschnitt Testversion: {0}
fr Fenêtre : section version de test : {0}
it Finestra: sezione versione di prova: {0}
rm Fanestra: secziun versiun da test: {0}
= Window: thermal alignment button: {0}
de Fenster: Knopf «Wärmebild ausrichten»: {0}
fr Fenêtre : bouton d'alignement thermique : {0}
it Finestra: pulsante allineamento termico: {0}
rm Fanestra: buttun per drizzar il maletg termic: {0}
= Window: thermal alignment: {0}
de Fenster: Wärmebild ausrichten: {0}
fr Fenêtre : alignement thermique : {0}
it Finestra: allineamento termico: {0}
rm Fanestra: drizzar il maletg termic: {0}
= Window: thermal check button: {0}
de Fenster: Knopf «Wärmebild prüfen»: {0}
fr Fenêtre : bouton contrôle thermique : {0}
it Finestra: pulsante controllo termocamera: {0}
rm Fanestra: buttun controlla termica: {0}
= Window: transport mode button: {0}
de Fenster: Knopf Transportmodus: {0}
fr Fenêtre : bouton mode transport : {0}
it Finestra: pulsante modalità trasporto: {0}
rm Fanestra: buttun modus da transport: {0}
= window: user «{0}» added ({1})
de Fenster: Benutzer «{0}» hinzugefügt ({1})
fr fenêtre : utilisateur «{0}» ajouté ({1})
it finestra: utente «{0}» aggiunto ({1})
rm fanestra: utilisader «{0}» agiuntà ({1})
= window: user «{0}» now {1}
de Fenster: Benutzer «{0}» ist jetzt {1}
fr fenêtre : utilisateur «{0}» maintenant {1}
it finestra: utente «{0}» ora {1}
rm fanestra: utilisader «{0}» ussa {1}
= window: user «{0}» removed
de Fenster: Benutzer «{0}» entfernt
fr fenêtre : utilisateur «{0}» supprimé
it finestra: utente «{0}» rimosso
rm fanestra: utilisader «{0}» allontanà
= window: user «{0}»: {a}
de Fenster: Benutzer «{0}»: {a}
fr fenêtre : utilisateur «{0}» : {a}
it finestra: utente «{0}»: {a}
rm fanestra: utilisader «{0}»: {a}
= Window: videos section: {0}
de Fenster: Abschnitt Videos: {0}
fr Fenêtre : section vidéos : {0}
it Finestra: sezione video: {0}
rm Fanestra: secziun videos: {0}
= Window: window to the past {0}
de Fenster: Zeitfenster {0}
fr Fenêtre : fenêtre sur le passé {0}
it Finestra: finestra sul passato {0}
rm Fanestra: fanestra en il passà {0}
= Without internet: {0} device(s)
de Ohne Internet: {0} Gerät(e)
fr Sans Internet : {0} appareil(s)
it Senza Internet: {0} dispositivo/i
rm Senza internet: {0} apparat(s)
= Woke up as planned ({0}, started {1})
de Wie geplant aufgewacht ({0}, gestartet {1})
fr Réveillé comme prévu ({0}, démarré {1})
it Risvegliato come previsto ({0}, avviato {1})
rm Sa svegliada sco planisà ({0}, partì {1})
= Wrong or blocked app key from {0} ({1})
de Falscher oder gesperrter App-Schlüssel von {0} ({1})
fr Clé d'app fausse ou bloquée de {0} ({1})
it Chiave app errata o bloccata da {0} ({1})
rm Clav d'app faussa u bloccada da {0} ({1})
= Wrong web password for «Off» in the push message ({a})
de Falsches Web-Passwort für «Aus» in der Push-Nachricht ({a})
fr Mauvais mot de passe web pour «Désactiver» dans le message push ({a})
it Password web errata per «Spegni» nel messaggio push ({a})
rm Fauss pled-clav web per «Deactivar» en il messadi push ({a})
= ZIP download refused: not enough free space on the drive
de ZIP abgelehnt: zu wenig freier Platz auf dem Laufwerk
fr Téléchargement ZIP refusé : pas assez d'espace libre sur le disque
it Download ZIP rifiutato: spazio libero insufficiente sull'unità
rm ZIP refusà: memia pauc plaz liber sin l'unitad
= ZIP failed: {0}
de ZIP fehlgeschlagen: {0}
fr Échec du ZIP : {0}
it ZIP non riuscito: {0}
rm ZIP betg reussì: {0}
= Zones of the wide picture updated ({0}: {1})
de Zonen im Weitwinkel-Bild geändert ({0}: {1})
fr Zones de l'image grand angle modifiées ({0} : {1})
it Zone dell'immagine grandangolare aggiornate ({0}: {1})
rm Zonas dal maletg da grond angul midadas ({0}: {1})
= Zones updated ({0})
de Zonen geändert ({0})
fr Zones modifiées ({0})
it Zone aggiornate ({0})
rm Zonas midadas ({0})
= Zones: {0}
de Zonen: {0}
fr Zones : {0}
it Zone: {0}
rm Zonas: {0}
= {0} (GPIO{1}) removed
de {0} (GPIO{1}) entfernt
fr {0} (GPIO{1}) supprimé
it {0} (GPIO{1}) rimosso
rm {0} (GPIO{1}) allontanà
= {0} (GPIO{1}) {a} ({b})
de {0} (GPIO{1}) {a} ({b})
fr {0} (GPIO{1}) {a} ({b})
it {0} (GPIO{1}) {a} ({b})
rm {0} (GPIO{1}) {a} ({b})
= {0} (night, no heat within {1} s and ±{2}°)
de {0} (Nacht, keine Wärme innert {1} s und ±{2}°)
fr {0} (nuit, pas de chaleur en {1} s et ±{2}°)
it {0} (notte, nessun calore entro {1} s e ±{2}°)
rm {0} (notg, nagina chalur entaifer {1} s e ±{2}°)
= {0} - alarm counts (heat {1})
de {0} – Alarm zählt (Wärme {1})
fr {0} – l'alarme compte (chaleur {1})
it {0} – l'allarme conta (calore {1})
rm {0} – l'alarm dumbra (chalur {1})
= {0} added on GPIO{1}
de {0} hinzugefügt an GPIO{1}
fr {0} ajouté sur GPIO{1}
it {0} aggiunto su GPIO{1}
rm {0} agiuntà vi da GPIO{1}
= {0} could not be fetched: {a}
de {0} konnte nicht geholt werden: {a}
fr Impossible de récupérer {0} : {a}
it {0} non scaricabile: {a}
rm {0} betg chargià giu: {a}
= {0} does not answer on I2C {1} – {a}
de {0} antwortet nicht auf I2C {1} – {a}
fr {0} ne répond pas sur I2C {1} – {a}
it {0} non risponde su I2C {1} – {a}
rm {0} na respunda betg sin I2C {1} – {a}
= {0} false alarms at the same spot in {1} days - asking once whether to ignore it
de {0} Fehlalarme an derselben Stelle in {1} Tagen – fragt einmal, ob sie ignoriert werden soll
fr {0} fausses alarmes au même endroit en {1} jours – demande une fois s'il faut l'ignorer
it {0} falsi allarmi nello stesso punto in {1} giorni – chiede una volta se ignorarlo
rm {0} fals alarms al medem lieu en {1} dis – dumonda ina giada, sch'el duai vegnir ignorà
= {0} OFF after {1} min on: light cools down – possible again at {2}
de {0} AUS nach {1} Min.: Licht kühlt ab – wieder möglich um {2}
fr {0} ÉTEINT après {1} min : la lumière refroidit – de nouveau possible à {2}
it {0} SPENTO dopo {1} min: la luce si raffredda – di nuovo possibile alle {2}
rm {0} DEACTIVÀ suenter {1} min: la glisch sfradenta – puspè pussaivel a las {2}
= {0} points taken over from «Platz einrichten» ({a})
de {0} Punkte aus «Platz einrichten» übernommen ({a})
fr {0} points repris de «Platz einrichten» ({a})
it {0} punti ripresi da «Platz einrichten» ({a})
rm {0} puncts surpigliads da «Platz einrichten» ({a})
= {0} recording(s) could NOT be deleted from the preview page
de {0} Aufnahme(n) liessen sich auf der Vorschau-Seite NICHT löschen
fr {0} enregistrement(s) n’ont PAS pu être supprimés depuis la page d’aperçu
it {0} registrazione/i NON eliminabile/i dalla pagina di anteprima
rm {0} registraziun(s) n’han BETG pudì vegnir stizzadas sin la pagina da prevista
= {0} recording(s) deleted from the preview page
de {0} Aufnahme(n) auf der Vorschau-Seite gelöscht
fr {0} enregistrement(s) supprimé(s) depuis la page d'aperçu
it {0} registrazione/i eliminata/e dalla pagina di anteprima
rm {0} registraziun(s) stizzada(s) sin la pagina da prevista
= {0} recording(s) marked as {a}
de {0} Aufnahme(n) markiert als {a}
fr {0} enregistrement(s) marqué(s) comme {a}
it {0} registrazione/i segnata/e come {a}
rm {0} registraziun(s) marcada(s) sco {a}
= {0} settings of the simulation taken over
de {0} Einstellungen der Simulation übernommen
fr {0} réglages de la simulation repris
it {0} impostazioni della simulazione riprese
rm {0} parameters da la simulaziun surpigliads
= {0} {1} (AI {2} %)
de {0} {1} (KI {2} %)
fr {0} {1} (IA {2} %)
it {0} {1} (IA {2} %)
rm {0} {1} (IA {2} %)
= {0} {1} checked and unpacked ({2})
de {0} {1} geprüft und ausgepackt ({2})
fr {0} {1} vérifié et décompressé ({2})
it {0} {1} controllato e decompresso ({2})
rm {0} {1} controllà e pachetà ora ({2})
= {0} {1} ready for download
de {0} {1} bereit zum Herunterladen
fr {0} {1} prêt au téléchargement
it {0} {1} pronto per il download
rm {0} {1} pront per chargiar giu
= {0}: alarm – on for {1} s despite the cooling pause
de {0}: Alarm – {1} s an trotz Abkühl-Pause
fr {0} : alarme – allumé {1} s malgré la pause de refroidissement
it {0}: allarme – acceso per {1} s nonostante la pausa di raffreddamento
rm {0}: alarm – activ per {1} s malgrà la pausa da sfradentar
= {0}: cooling pause over – light possible again
de {0}: Abkühl-Pause vorbei – Licht wieder möglich
fr {0} : pause de refroidissement terminée – lumière de nouveau possible
it {0}: pausa di raffreddamento finita – luce di nuovo possibile
rm {0}: pausa da sfradentar passada – glisch puspè pussaivla
= {0}: light cools down – possible again at {1}
de {0}: Licht kühlt ab – wieder möglich um {1}
fr {0} : la lumière refroidit – de nouveau possible à {1}
it {0}: la luce si raffredda – di nuovo possibile alle {1}
rm {0}: la glisch sfradenta – puspè pussaivel a las {1}
= {0}: map layer «{1}» {a}
de {0}: Karten-Ebene «{1}» {a}
fr {0} : couche de carte «{1}» {a}
it {0}: livello mappa «{1}» {a}
rm {0}: nivel da la charta «{1}» {a}
= {0}: own place {a}
de {0}: eigener Ort {a}
fr {0} : lieu personnel {a}
it {0}: luogo proprio {a}
rm {0}: agen lieu {a}
= {0}: own places - version {1} taken back
de {0}: eigene Orte – Version {1} zurückgeholt
fr {0} : lieux personnels – version {1} rétablie
it {0}: luoghi propri – versione {1} ripristinata
rm {0}: agens lieus – versiun {1} prendida enavos
= {0}: tour deleted
de {0}: Tour gelöscht
fr {0} : tour supprimé
it {0}: tour eliminato
rm {0}: tura stizzada
= {0}: tour imported ({1}, {2} points)
de {0}: Tour eingelesen ({1}, {2} Punkte)
fr {0} : tour importé ({1}, {2} points)
it {0}: tour importato ({1}, {2} punti)
rm {0}: tura importada ({1}, {2} puncts)
= «My view» is the start view now (the folds you set yourself, on every device)
de «Meine Ansicht» ist jetzt die Start-Ansicht (was du selbst auf- und zugeklappt hast, auf jedem Gerät)
fr «Ma vue» est maintenant la vue de départ (les volets que tu as réglés, sur chaque appareil)
it «La mia vista» è ora la vista iniziale (le sezioni che hai aperto o chiuso, su ogni dispositivo)
rm «Mia vista» è ussa la vista da start (quai che ti has avert e serrà sez, sin mintga apparat)
+ (+{0}x since the last line)
de (+{0}x seit der letzten Zeile)
fr (+{0}x depuis la dernière ligne)
it (+{0}x dall'ultima riga)
rm (+{0}x dapi l'ultima lingia)
+ (after the update)
de (nach dem Update)
fr (après la mise à jour)
it (dopo l'aggiornamento)
rm (suenter l'actualisaziun)
+ (after the update, question asked)
de (nach dem Update, Frage gestellt)
fr (après la mise à jour, question posée)
it (dopo l'aggiornamento, domanda posta)
rm (suenter l'actualisaziun, dumonda fatga)
+ (again after a fresh start of the web page)
de (nochmals nach einem frischen Start der Webseite)
fr (de nouveau après un redémarrage de la page web)
it (di nuovo dopo un riavvio della pagina web)
rm (danovamain suenter in nov start da la pagina web)
+ (at the target)
de (am Ziel)
fr (à la cible)
it (alla meta)
rm (a la mira)
+ (automatic)
de (automatisch)
fr (automatique)
it (automatico)
rm (automatic)
+ (automatically after the update)
de (automatisch nach dem Update)
fr (automatiquement après la mise à jour)
it (automaticamente dopo l'aggiornamento)
rm (automaticamain suenter l'actualisaziun)
+ (backup played back)
de (Sicherung eingespielt)
fr (sauvegarde restaurée)
it (backup ripristinato)
rm (segirezza importada)
+ (by hand)
de (von Hand)
fr (à la main)
it (a mano)
rm (a maun)
+ (CPU {0} °C
de (Prozessor {0} °C
fr (processeur {0} °C
it (processore {0} °C
rm (processur {0} °C
+ (disarmed - no alarm)
de (Schutz aus – kein Alarm)
fr (protection désactivée – pas d'alarme)
it (protezione disattivata – nessun allarme)
rm (protecziun deactivada – nagin alarm)
+ (favourites too)
de (auch Favoriten)
fr (favoris aussi)
it (anche i preferiti)
rm (era favurits)
+ (follows the level)
de (folgt der Stufe)
fr (suit le niveau)
it (segue il livello)
rm (suonda il stgalim)
+ (from {0})
de (von {0})
fr (depuis {0})
it (da {0})
rm (da {0})
+ (interrupted)
de (unterbrochen)
fr (interrompu)
it (interrotto)
rm (interrut)
+ (invitation {0}{a})
de (Einladung {0}{a})
fr (invitation {0}{a})
it (invito {0}{a})
rm (invitaziun {0}{a})
+ (level {0})
de (Stufe {0})
fr (niveau {0})
it (livello {0})
rm (stgalim {0})
+ (no alarm)
de (kein Alarm)
fr (pas d'alarme)
it (nessun allarme)
rm (nagin alarm)
+ (no time limit)
de (ohne Zeitlimit)
fr (sans limite de temps)
it (senza limite di tempo)
rm (senza limita da temp)
+ (own child, stopped)
de (eigenes Kind, gestoppt)
fr (propre enfant, arrêté)
it (processo figlio proprio, fermato)
rm (agen uffant, fermà)
+ (processor clock: not allowed without root)
de (Prozessor-Takt: ohne root nicht erlaubt)
fr (fréquence du processeur : pas permis sans root)
it (frequenza del processore: non permesso senza root)
rm (tact dal processur: betg lubì senza root)
+ (protection with the countdown)
de (Schutz mit der Wartezeit)
fr (protection avec le délai)
it (protezione con l'attesa)
rm (protecziun cun il temp da spetga)
+ (ready: {0} - choose it by hand)
de (bereit: {0} – von Hand wählen)
fr (prêt : {0} – à choisir à la main)
it (pronto: {0} – sceglierlo a mano)
rm (pront: {0} – tscherner a maun)
+ (restored)
de (wiederhergestellt)
fr (restauré)
it (ripristinato)
rm (restaurà)
+ (simulator)
de (Simulator)
fr (simulateur)
it (simulatore)
rm (simulatur)
+ (status LED)
de (Status-LED)
fr (LED d'état)
it (LED di stato)
rm (LED da status)
+ (test)
de (Test)
fr (test)
it (test)
rm (test)
+ (this program is the autostart service)
de (dieses Programm ist der Autostart-Dienst)
fr (ce programme est le service de démarrage auto)
it (questo programma è il servizio di avvio automatico)
rm (quest program è il servetsch d'autostart)
+ (time is up)
de (Zeit ist um)
fr (temps écoulé)
it (tempo scaduto)
rm (temp è passà)
+ (was off)
de (war aus)
fr (était désactivée)
it (era spenta)
rm (era deactivada)
+ (weekly check)
de (wöchentliche Prüfung)
fr (contrôle hebdomadaire)
it (controllo settimanale)
rm (controlla emnila)
+ (with web password)
de (mit Web-Passwort)
fr (avec mot de passe web)
it (con password web)
rm (cun pled-clav web)
+ (without web password)
de (ohne Web-Passwort)
fr (sans mot de passe web)
it (senza password web)
rm (senza pled-clav web)
+ ({0} tries since {1})
de ({0} Versuche seit {1})
fr ({0} essais depuis {1})
it ({0} tentativi dalle {1})
rm ({0} emprovas dapi {1})
+ , AI on
de , KI an
fr , IA active
it , IA attiva
rm , IA activa
+ , digital backpack
de , Digitaler Rucksack
fr , sac à dos numérique
it , zaino digitale
rm , satgados digital
+ , digital backpack not available: {0}
de , Digitaler Rucksack nicht verfügbar: {0}
fr , sac à dos numérique indisponible : {0}
it , zaino digitale non disponibile: {0}
rm , satgados digital betg disponibel: {0}
+ , head moved
de , Kopf bewegt
fr , tête déplacée
it , testa mossa
rm , chau movì
+ , mirrored
de , gespiegelt
fr , en miroir
it , specchiata
rm , reflectà
+ , no fixed checksum from Waveshare
de , keine feste Prüfsumme von Waveshare
fr , pas de somme de contrôle fixe de Waveshare
it , nessuna somma di controllo fissa da Waveshare
rm , nagina summa da controlla fixa da Waveshare
+ , nothing changed
de , nichts geändert
fr , rien changé
it , niente cambiato
rm , nagut midà
+ , nothing was changed
de , nichts war geändert
fr , rien n'avait changé
it , niente era cambiato
rm , nagut n'era midà
+ , pinned
de , fest geprüft
fr , vérifiée
it , verificata
rm , fixada
+ , preferred
de , bevorzugt
fr , préféré
it , preferita
rm , preferì
+ , region
de , Ausschnitt
fr , zone
it , area
rm , sectur
+ , restart needed
de , Neustart nötig
fr , redémarrage nécessaire
it , serve un riavvio
rm , restart necessari
+ , saved in «{0}»
de , gespeichert in «{0}»
fr , enregistré dans «{0}»
it , salvato in «{0}»
rm , memorisà en «{0}»
+ , shape h/w {0}, box {1}
de , Form h/b {0}, Rahmen {1}
fr , forme h/l {0}, cadre {1}
it , forma a/l {0}, riquadro {1}
rm , furma a/l {0}, rom {1}
+ , siren stopped
de , Sirene gestoppt
fr , sirène arrêtée
it , sirena fermata
rm , sirena fermada
+ , still open: {0}
de , noch offen: {0}
fr , encore ouvert : {0}
it , ancora aperti: {0}
rm , anc avert: {0}
+ , thermal camera
de , Wärmebildkamera
fr , caméra thermique
it , termocamera
rm , camera termica
+ , under-voltage
de , Unterspannung
fr , sous-tension
it , sottotensione
rm , suttensiun
+ , up to about {0} m
de , bis etwa {0} m
fr , jusqu'à environ {0} m
it , fino a circa {0} m
rm , fin var {0} m
+ , weather: fog
de , Wetter: Nebel
fr , météo : brouillard
it , meteo: nebbia
rm , aura: brentina
+ , {0} change(s) put back: {1}{a}
de , {0} Änderung(en) zurückgestellt: {1}{a}
fr , {0} modification(s) annulée(s) : {1}{a}
it , {0} modifica/he ripristinata/e: {1}{a}
rm , {0} midada(s) messa(s) enavos: {1}{a}
+ , {0} could NOT be deleted
de , {0} liessen sich NICHT löschen
fr , {0} n’ont PAS pu être supprimés
it , {0} NON eliminabili
rm , {0} n’han BETG pudì vegnir stizzadas
+ , {0} favourites
de , {0} Favoriten
fr , {0} favoris
it , {0} preferiti
rm , {0} favurits
+ , {0} pre-roll frames
de , {0} Bilder Vorlauf
fr , {0} images d'avance
it , {0} immagini precedenti
rm , {0} maletgs d'avant
+ , {0} problem(s) open
de , {0} Problem(e) offen
fr , {0} problème(s) ouvert(s)
it , {0} problema/i aperto/i
rm , {0} problem(s) avert(s)
+ , {0} value(s) changed
de , {0} Wert(e) geändert
fr , {0} valeur(s) modifiée(s)
it , {0} valore/i cambiato/i
rm , {0} valur(s) midada(s)
+ , ~/.bashrc extended
de , ~/.bashrc ergänzt
fr , ~/.bashrc complété
it , ~/.bashrc esteso
rm , ~/.bashrc cumplettà
+ - attempt {0}{1}
de – Versuch {0}{1}
fr – essai {0}{1}
it – tentativo {0}{1}
rm – emprova {0}{1}
+ - back on {0}
de – zurück auf {0}
fr – de retour sur {0}
it – di nuovo su {0}
rm – puspè sin {0}
+ - back on «{0}»
de – zurück auf «{0}»
fr – de retour sur «{0}»
it – di nuovo su «{0}»
rm – puspè sin «{0}»
+ - back to {0} ({a})
de – zurück zu {0} ({a})
fr – retour à {0} ({a})
it – ritorno a {0} ({a})
rm – enavos a {0} ({a})
+ - before: {0} ({a})
de – vorher: {0} ({a})
fr – avant : {0} ({a})
it – prima: {0} ({a})
rm – avant: {0} ({a})
+ - check «tailscale serve status»
de – «tailscale serve status» prüfen
fr – vérifier «tailscale serve status»
it – controllare «tailscale serve status»
rm – controllar «tailscale serve status»
+ - checksum from the release list
de – Prüfsumme aus der Release-Liste
fr – somme de contrôle de la liste des versions
it – somma di controllo dalla lista dei rilasci
rm – summa da controlla da la glista dals releases
+ - failed: {a}
de – fehlgeschlagen: {a}
fr – échec : {a}
it – non riuscito: {a}
rm – betg reussì: {a}
+ - following / patrol paused
de – Folgen / Patrouille pausiert
fr – suivi / patrouille en pause
it – inseguimento / pattuglia in pausa
rm – suandar / patruglia en pausa
+ - for all receivers
de – für alle Empfänger
fr – pour tous les destinataires
it – per tutti i destinatari
rm – per tut ils retschaviders
+ - no alarm was shown
de – es wurde kein Alarm angezeigt
fr – aucune alarme n'était affichée
it – nessun allarme era mostrato
rm – i n'era mussà nagin alarm
+ - no siren was playing
de – es lief keine Sirene
fr – aucune sirène ne sonnait
it – nessuna sirena suonava
rm – nagina sirena na sunava
+ - not done: {a}
de – nicht gemacht: {a}
fr – pas fait : {a}
it – non fatto: {a}
rm – betg fatg: {a}
+ - not everything: {0}
de – nicht alles: {0}
fr – pas tout : {0}
it – non tutto: {0}
rm – betg tut: {0}
+ - not spoken: {a}
de – nicht gesprochen: {a}
fr – non prononcé : {a}
it – non pronunciato: {a}
rm – betg discurrì: {a}
+ - only the own pushes of «{0}»
de – nur die eigenen Push-Nachrichten von «{0}»
fr – seulement les push personnels de «{0}»
it – solo i push propri di «{0}»
rm – mo ils agens pushs da «{0}»
+ - origin unknown ({0}), started anyway
de – Herkunft unbekannt ({0}), trotzdem gestartet
fr – origine inconnue ({0}), lancée quand même
it – origine sconosciuta ({0}), avviato comunque
rm – origin nunenconuschent ({0}), tuttina partì
+ - own changes saved in the branch {a}
de – eigene Änderungen im Zweig {a} gespeichert
fr – modifications propres enregistrées dans la branche {a}
it – modifiche proprie salvate nel ramo {a}
rm – atgnas midadas memorisadas en il branch {a}
+ - previous network did not come back
de – das vorherige Netz kam nicht zurück
fr – le réseau précédent n'est pas revenu
it – la rete precedente non è tornata
rm – la rait precedenta n'è betg turnada
+ - push message sent
de – Push-Nachricht gesendet
fr – message push envoyé
it – messaggio push inviato
rm – messadi push tramess
+ - quiet at night
de – nachts still
fr – silencieux la nuit
it – muto di notte
rm – quiet la notg
+ - siren stopped
de – Sirene gestoppt
fr – sirène arrêtée
it – sirena fermata
rm – sirena fermada
+ - Tailscale still shows the path, check «tailscale serve status»
de – Tailscale zeigt den Pfad noch, «tailscale serve status» prüfen
fr – Tailscale affiche encore le chemin, vérifier «tailscale serve status»
it – Tailscale mostra ancora il percorso, controllare «tailscale serve status»
rm – Tailscale mussa anc la via, controllar «tailscale serve status»
+ - the round does not count for the leaderboard
de – die Runde zählt nicht für die Rangliste
fr – la manche ne compte pas pour le classement
it – la partita non conta per la classifica
rm – la runda na dumbra betg per la rangaziun
+ -> Full
de → Voll
fr → Complète
it → Completa
rm → Cumplaina
+ -> Off
de → Aus
fr → Arrêt
it → Spento
rm → Stizzà
+ -> Watchful
de → Wachsam
fr → Vigilant
it → Vigile
rm → Attent
+ 2× clapped
de 2× geklatscht
fr 2 claquements
it 2 battiti di mani
rm 2× battì las mauns
+ 360° photo
de 360°-Foto
fr photo 360°
it foto 360°
rm foto da 360°
+ 360° photos
de 360°-Fotos
fr photos 360°
it foto 360°
rm fotos da 360°
+ 80 % of the budget used
de 80 % vom Budget gebraucht
fr 80 % du budget utilisé
it 80 % del budget usato
rm 80 % dal budget duvrà
+ [Test]
de [Test]
fr [Test]
it [Test]
rm [Test]
+ a device
de ein Gerät
fr un appareil
it un dispositivo
rm in apparat
+ a PIN for switching off is set - switch off in MoveEye (or allow it on the Apple Home card)
de eine PIN fürs Ausschalten ist gesetzt – in MoveEye ausschalten (oder auf der Karte Apple Home erlauben)
fr un PIN pour désactiver est défini – désactive dans MoveEye (ou autorise-le sur la carte Apple Home)
it è impostato un PIN per spegnere – spegni in MoveEye (o consentilo nella scheda Apple Home)
rm in PIN per deactivar è fixà – deactivar en MoveEye (u lubir sin la carta Apple Home)
+ A step took too long - stopped. Try again later.
de Ein Schritt dauerte zu lange – angehalten. Später nochmals versuchen.
fr Une étape a pris trop de temps – arrêtée. Réessaie plus tard.
it Un passo è durato troppo – fermato. Riprova più tardi.
rm In pass ha durà memia ditg – fermà. Empruvar pli tard danovamain.
+ A/B test {0}
de A/B-Test {0}
fr test A/B {0}
it test A/B {0}
rm test A/B {0}
+ A/B test: A stays
de A/B-Test: A bleibt
fr test A/B : A reste
it test A/B: resta A
rm test A/B: A resta
+ acknowledging with the button is switched off (settings)
de Quittieren mit der Taste ist ausgeschaltet (Einstellungen)
fr acquitter avec le bouton est désactivé (réglages)
it confermare con il tasto è disattivato (impostazioni)
rm quittar cun il buttun è deactivà (configuraziuns)
+ added
de hinzugefügt
fr ajouté
it aggiunto
rm agiuntà
+ address
de Adresse
fr adresse
it indirizzo
rm adressa
+ Admin
de Admin
fr Admin
it Admin
rm Admin
+ admin
de admin
fr admin
it admin
rm admin
+ after: {0}
de nach: {0}
fr après : {0}
it dopo: {0}
rm suenter: {0}
+ again
de wieder
fr de nouveau
it di nuovo
rm puspè
+ AI and thermal camera agree
de KI und Wärmebild sind sich einig
fr l'IA et la caméra thermique sont d'accord
it IA e termocamera concordano
rm IA e camera termica èn d'accord
+ AI-confirmed
de von der KI bestätigt
fr confirmé par l'IA
it confermato dall'IA
rm confermà da l'IA
+ alarm
de Alarm
fr alarme
it allarme
rm alarm
+ alarm ({0})
de Alarm ({0})
fr alarme ({0})
it allarme ({0})
rm alarm ({0})
+ Alarm - the head belongs to the protection
de Alarm – der Kopf gehört dem Schutz
fr Alarme – la tête appartient à la protection
it Allarme – la testa appartiene alla protezione
rm Alarm – il chau tutga a la protecziun
+ alarm acknowledged{a}
de Alarm quittiert{a}
fr alarme acquittée{a}
it allarme confermato{a}
rm alarm quittà{a}
+ alarm confirmed after {0} ms (slower than wanted)
de Alarm nach {0} ms bestätigt (langsamer als gewünscht)
fr alarme confirmée après {0} ms (plus lent que voulu)
it allarme confermato dopo {0} ms (più lento del voluto)
rm alarm confermà suenter {0} ms (pli plaun che giavischà)
+ alarm {0} not confirmed
de Alarm {0} nicht bestätigt
fr alarme {0} non confirmée
it allarme {0} non confermato
rm alarm {0} betg confermà
+ alarm: {0}
de Alarm: {0}
fr alarme : {0}
it allarme: {0}
rm alarm: {0}
+ alarms: {0}
de Alarme: {0}
fr alarmes : {0}
it allarmi: {0}
rm alarms: {0}
+ all
de alle
fr toutes
it tutte
rm tuttas
+ ALLOWED by the owner
de vom Besitzer ERLAUBT
fr AUTORISÉE par le propriétaire
it PERMESSA dal proprietario
rm LUBÌ dal possessur
+ already Full
de schon Voll
fr déjà Complète
it già Completa
rm gia Cumplaina
+ already up to date
de schon aktuell
fr déjà à jour
it già aggiornata
rm gia actuala
+ always
de immer
fr toujours
it sempre
rm adina
+ and {0} more
de und {0} weitere
fr et {0} de plus
it e altri {0}
rm ed anc {0}
+ angles
de Winkel
fr angles
it angoli
rm angels
+ animal
de Tier
fr animal
it animale
rm animal
+ animal (AI)
de Tier (KI)
fr animal (IA)
it animale (IA)
rm animal (IA)
+ another file
de eine andere Datei
fr un autre fichier
it un altro file
rm in'autra datoteca
+ another station
de ein anderer Sender
fr une autre station
it un'altra stazione
rm in auter emettur
+ app over USB: {a}
de App über USB: {a}
fr app par USB : {a}
it app via USB: {a}
rm app sur USB: {a}
+ app {a} connected
de App {a} verbunden
fr app {a} connectée
it app {a} collegata
rm app {a} colliada
+ Apple Home
de Apple Home
fr Apple Home
it Apple Home
rm Apple Home
+ apt could not install poppler-utils
de apt konnte poppler-utils nicht installieren
fr apt n’a pas pu installer poppler-utils
it apt non è riuscito a installare poppler-utils
rm apt n’ha betg pudì installar poppler-utils
+ apt finished, but espeak-ng is still missing
de apt ist fertig, aber espeak-ng fehlt immer noch
fr apt a terminé, mais espeak-ng manque toujours
it apt ha finito, ma espeak-ng manca ancora
rm apt è finì, ma espeak-ng manca anc adina
+ apt is busy right now (another installation or update) - try again in a few minutes
de apt ist gerade beschäftigt (andere Installation oder Update) – in ein paar Minuten nochmals
fr apt est occupé (autre installation ou mise à jour) – réessayer dans quelques minutes
it apt è occupato (altra installazione o aggiornamento) – riprovare tra qualche minuto
rm apt è gist occupà (autra installaziun u actualisaziun) – empruvar en in pèr minutas
+ apt took too long (over 10 min.) - try again later
de apt hat zu lange gebraucht (über 10 Min.) – später nochmals versuchen
fr apt a pris trop de temps (plus de 10 min) – réessayer plus tard
it apt ha impiegato troppo (oltre 10 min) – riprovare più tardi
rm apt ha durà memia ditg (dapli che 10 min.) – empruvar pli tard
+ armed
de Schutz an
fr protection active
it protezione attiva
rm protecziun activa
+ arming
de Schutz schaltet ein
fr activation de la protection
it attivazione della protezione
rm protecziun vegn activada
+ arming (delay {0} s)
de Schutz schaltet ein (Wartezeit {0} s)
fr activation de la protection (délai {0} s)
it attivazione della protezione (attesa {0} s)
rm protecziun vegn activada (spetga {0} s)
+ assistant
de Assistent
fr assistant
it assistente
rm assistent
+ at about {0} m
de bei etwa {0} m
fr à environ {0} m
it a circa {0} m
rm tar var {0} m
+ at most {0} % of the picture
de höchstens {0} % vom Bild
fr au plus {0} % de l'image
it al massimo {0} % dell'immagine
rm maximalmain {0} % dal maletg
+ Attention, you are being filmed.
de Achtung, Sie werden gefilmt.
fr Attention, vous êtes filmé.
it Attenzione, siete ripresi.
rm Attenziun, Vus vegnis filmads.
+ auftrag-{0}-{1}
de auftrag-{0}-{1}
fr auftrag-{0}-{1}
it auftrag-{0}-{1}
rm auftrag-{0}-{1}
+ auto
de automatisch
fr auto
it auto
rm auto
+ automatic (a simulator is online)
de automatisch (ein Simulator ist online)
fr automatique (un simulateur est en ligne)
it automatico (un simulatore è online)
rm automatic (in simulatur è online)
+ automatic (no simulator online any more)
de automatisch (kein Simulator mehr online)
fr automatique (plus de simulateur en ligne)
it automatico (nessun simulatore più online)
rm automatic (nagin simulatur pli online)
+ automatic optimization was interrupted
de automatische Optimierung wurde unterbrochen
fr l'optimisation automatique a été interrompue
it l'ottimizzazione automatica è stata interrotta
rm l'optimaziun automatica è vegnida interrutta
+ automatic, no result
de automatisch, kein Ergebnis
fr automatique, pas de résultat
it automatico, nessun risultato
rm automatic, nagin resultat
+ automatic, not better
de automatisch, nicht besser
fr automatique, pas mieux
it automatico, non migliore
rm automatic, betg meglier
+ automatic, try {0}
de automatisch, Versuch {0}
fr automatique, essai {0}
it automatico, prova {0}
rm automatic, emprova {0}
+ automatic: web simulator (host)
de automatisch: Web-Simulator (Webspace)
fr automatique : simulateur web (hébergeur)
it automatico: simulatore web (host)
rm automatic: simulatur web (host)
+ automatic: web simulator gone (host)
de automatisch: Web-Simulator weg (Webspace)
fr automatique : simulateur web parti (hébergeur)
it automatico: simulatore web assente (host)
rm automatic: simulatur web davent (host)
+ automatically (accept tasks myself)
de automatisch (Aufträge selbst annehmen)
fr automatiquement (accepter les tâches tout seul)
it automaticamente (accettare i compiti da solo)
rm automaticamain (acceptar sez incumbensas)
+ autostart is on, but it only starts after a login until you run once: sudo loginctl enable-linger {0}   (or: sudo python3 {1} --allow-wifi)
de Autostart ist an, startet aber erst nach einer Anmeldung, bis du einmal eingibst: sudo loginctl enable-linger {0}   (oder: sudo python3 {1} --allow-wifi)
fr le démarrage auto est actif, mais seulement après une connexion, jusqu'à ce que tu lances une fois : sudo loginctl enable-linger {0}   (ou : sudo python3 {1} --allow-wifi)
it l'avvio automatico è attivo, ma parte solo dopo un login finché non esegui una volta: sudo loginctl enable-linger {0}   (oppure: sudo python3 {1} --allow-wifi)
rm autostart è activ, ma parta pir suenter in'annunzia, fin che ti exequeschas ina giada: sudo loginctl enable-linger {0}   (u: sudo python3 {1} --allow-wifi)
+ back and forth 1-2-3-2-1
de hin und zurück 1-2-3-2-1
fr aller-retour 1-2-3-2-1
it avanti e indietro 1-2-3-2-1
rm vi ed enavos 1-2-3-2-1
+ back home
de wieder zu Hause
fr de retour à la maison
it di nuovo a casa
rm puspè a chasa
+ back to normal
de zurück zu normal
fr retour à la normale
it torna alla normalità
rm enavos a normal
+ bad file name
de ungültiger Dateiname
fr mauvais nom de fichier
it nome file non valido
rm num da datoteca nunvalaivel
+ battery
de Akku
fr batterie
it batteria
rm accu
+ battery low
de Akku fast leer
fr batterie faible
it batteria scarica
rm accu prest vid
+ battery {0} %
de Akku {0} %
fr batterie {0} %
it batteria {0} %
rm accu {0} %
+ beeplow
de tiefer Piep
fr bip grave
it bip basso
rm bip bass
+ beep{0}
de Piep{0}
fr bip{0}
it bip{0}
rm bip{0}
+ before playing back
de vor dem Zurückspielen
fr avant la restauration
it prima del ripristino
rm avant la restauraziun
+ before restore
de vor dem Zurückspielen
fr avant la restauration
it prima del ripristino
rm avant il restaurar
+ bells: {0}
de Glocken: {0}
fr sonnettes : {0}
it campanelli: {0}
rm stgellas: {0}
+ ble
de Bluetooth
fr Bluetooth
it Bluetooth
rm Bluetooth
+ blinki
de Blinki
fr Blinki
it Blinki
rm Blinki
+ Blinki / {a}
de Blinki / {a}
fr Blinki / {a}
it Blinki / {a}
rm Blinki / {a}
+ Blinki · {0}
de Blinki · {0}
fr Blinki · {0}
it Blinki · {0}
rm Blinki · {0}
+ blocked (too many wrong links)
de gesperrt (zu viele falsche Links)
fr bloqué (trop de mauvais liens)
it bloccato (troppi link errati)
rm bloccà (memia bleras faussas colliaziuns)
+ Bluetooth command {0}: answer {a}
de Bluetooth-Befehl {0}: Antwort {a}
fr commande Bluetooth {0} : réponse {a}
it comando Bluetooth {0}: risposta {a}
rm cumond Bluetooth {0}: resposta {a}
+ Bluetooth failed - trying the Wi-Fi with the typed password
de Bluetooth fehlgeschlagen – versucht das WLAN mit dem eingegebenen Passwort
fr échec du Bluetooth – essai du Wi-Fi avec le mot de passe saisi
it Bluetooth non riuscito – provo il Wi-Fi con la password inserita
rm Bluetooth betg reussì – emprova il Wi-Fi cun il pled-clav endatà
+ Bluetooth: {0} {1}
de Bluetooth: {0} {1}
fr Bluetooth: {0} {1}
it Bluetooth: {0} {1}
rm Bluetooth: {0} {1}
+ BME280
de BME280
fr BME280
it BME280
rm BME280
+ BMP280
de BMP280
fr BMP280
it BMP280
rm BMP280
+ both axes
de beide Achsen
fr les deux axes
it entrambi gli assi
rm tuttas duas axas
+ box
de Box
fr enceinte
it cassa
rm box
+ browser
de Browser
fr navigateur
it browser
rm navigatur
+ budget used up
de Budget aufgebraucht
fr budget épuisé
it budget esaurito
rm budget duvrà si
+ built in
de eingebaut
fr intégré
it integrato
rm integrà
+ button
de Knopf
fr bouton
it pulsante
rm buttun
+ button ({a})
de Knopf ({a})
fr bouton ({a})
it pulsante ({a})
rm buttun ({a})
+ button «Acknowledge alarm»{a}
de Taste «Alarm quittieren»{a}
fr touche «Acquitter l'alarme»{a}
it tasto «Conferma allarme»{a}
rm tasta «Quittar l'alarm»{a}
+ button «{0}»
de Taste «{0}»
fr touche «{0}»
it tasto «{0}»
rm tasta «{0}»
+ button{a}
de Knopf{a}
fr bouton{a}
it pulsante{a}
rm buttun{a}
+ by hand
de von Hand
fr à la main
it a mano
rm a maun
+ by hand (desktop)
de von Hand (Computer)
fr à la main (ordinateur)
it a mano (computer)
rm a maun (computer)
+ by hand (web)
de von Hand (Web)
fr à la main (web)
it a mano (web)
rm a maun (web)
+ by hand (window)
de von Hand (Fenster)
fr à la main (fenêtre)
it a mano (finestra)
rm a maun (fanestra)
+ by itself
de von selbst
fr automatique
it automatico
rm da sez
+ by the administrator
de vom Administrator
fr par l'administrateur
it dall'amministratore
rm da l'administratur
+ bye
de verabschiedet
fr au revoir
it saluto
rm adia
+ calibration
de Einstellen
fr calibrage
it calibrazione
rm calibraziun
+ camera
de Kamera
fr caméra
it telecamera
rm camera
+ Camera assistant off
de Kamera-Assistent aus
fr Assistant caméra arrêté
it Assistente camera spento
rm Assistent da camera deactivà
+ camera quality {0}
de Kamera-Qualität {0}
fr qualité caméra {0}
it qualità camera {0}
rm qualitad da la camera {0}
+ camera WLAN
de Kamera-WLAN
fr Wi-Fi de la caméra
it Wi-Fi della camera
rm Wi-Fi da la camera
+ camera {a}
de Kamera {a}
fr caméra {a}
it camera {a}
rm camera {a}
+ camping profile
de Camping-Profil
fr profil camping
it profilo campeggio
rm profil camping
+ camping profile -> mode camping
de Camping-Profil → Modus Camping
fr profil camping → mode camping
it profilo campeggio → modalità campeggio
rm profil camping → modus camping
+ cancelled
de abgebrochen
fr annulé
it annullato
rm interrut
+ car
de Auto
fr voiture
it auto
rm auto
+ card deleted
de Karte gelöscht
fr carte supprimée
it carta eliminata
rm carta stizzada
+ change of
de Änderung von
fr modification de
it modifica di
rm midada da
+ changed
de geändert
fr modifié
it cambiato
rm midà
+ chapters
de Kapitel
fr chapitres
it capitoli
rm chapitels
+ charge LED
de Lade-LED
fr LED de charge
it LED di carica
rm LED da chargiar
+ charging
de lädt
fr en charge
it in carica
rm chargia
+ chat
de Chat
fr chat
it chat
rm chat
+ Chats are made with «New chat».
de Chats entstehen mit «Neuer Chat».
fr Les chats se créent avec «Nouveau chat».
it Le chat si creano con «Nuova chat».
rm Chats vegnan creads cun «Nov chat».
+ Chromium does not start - see the log.
de Chromium startet nicht – siehe Protokoll.
fr Chromium ne démarre pas – voir le journal.
it Chromium non parte – vedi il protocollo.
rm Chromium na parta betg – vesair il protocol.
+ Claude
de Claude
fr Claude
it Claude
rm Claude
+ claude
de Claude
fr Claude
it Claude
rm Claude
+ clean
de sauber
fr propre
it pulito
rm net
+ cleared
de gelöscht
fr effacée
it cancellato
rm stizzà
+ closed
de zu
fr fermée
it chiusa
rm serrà
+ cold
de kalt
fr froid
it freddo
rm fraid
+ comes onto it
de geht darauf zu
fr s'en approche
it ci va incontro
rm vegn natiers
+ coming closer
de kommt näher
fr s’approche
it si avvicina
rm s’avischina
+ Command line camera
de Kamera aus der Befehlszeile
fr Caméra de la ligne de commande
it Camera da riga di comando
rm Camera da la lingia da cumond
+ compare
de Vergleich
fr comparaison
it confronto
rm cumparegliaziun
+ connected
de verbunden
fr connecté
it connesso
rm collià
+ connected ({a} dBm)
de verbunden ({a} dBm)
fr connecté ({a} dBm)
it collegato ({a} dBm)
rm collià ({a} dBm)
+ connected again
de wieder verbunden
fr reconnecté
it di nuovo collegato
rm puspè collià
+ connected with «{0}»
de verbunden mit «{0}»
fr connecté à «{0}»
it collegato a «{0}»
rm collià cun «{0}»
+ connected with «{a}»
de verbunden mit «{a}»
fr connecté à «{a}»
it collegato a «{a}»
rm collià cun «{a}»
+ connecting
de verbindet
fr connexion
it connessione
rm collia
+ connecting…
de verbindet …
fr connexion …
it connessione …
rm collia …
+ connection lost
de Verbindung verloren
fr connexion perdue
it connessione persa
rm connexiun persa
+ connection lost - reconnecting
de Verbindung verloren – wird neu verbunden
fr connexion perdue – reconnexion
it connessione persa – riconnessione
rm connexiun persa – vegn colliada danovamain
+ connection not saved
de Verbindung nicht gespeichert
fr connexion non enregistrée
it connessione non salvata
rm connexiun betg memorisada
+ continued after a restart: {0}
de nach einem Neustart fortgesetzt: {0}
fr continué après un redémarrage : {0}
it continuato dopo un riavvio: {0}
rm cuntinuà suenter in restart: {0}
+ continuous recording
de Daueraufnahme
fr enregistrement continu
it registrazione continua
rm registraziun cuntinuada
+ controller
de Controller
fr manette
it controller
rm controller
+ copied a list
de hat eine Liste kopiert
fr a copié une liste
it ha copiato una lista
rm ha copià ina glista
+ copy
de Kopie
fr copie
it copia
rm copia
+ could not be deleted
de konnte nicht gelöscht werden
fr n'a pas pu être supprimé
it non eliminabile
rm na po betg vegnir stizzà
+ could not connect
de Verbindung nicht möglich
fr connexion impossible
it connessione impossibile
rm connexiun betg pussaivla
+ could not connect (wrong password or too far away?)
de Verbindung nicht möglich (falsches Passwort oder zu weit weg?)
fr connexion impossible (mauvais mot de passe ou trop loin ?)
it connessione impossibile (password errata o troppo lontano?)
rm colliaziun betg pussaivla (fallì pled-clav u memia lunsch davent?)
+ could not connect ({0})
de Verbindung nicht möglich ({0})
fr connexion impossible ({0})
it connessione impossibile ({0})
rm connexiun betg pussaivla ({0})
+ created
de angelegt
fr créé
it creato
rm creà
+ created a list
de hat eine Liste erstellt
fr a créé une liste
it ha creato una lista
rm ha creà ina glista
+ dark
de dunkel
fr sombre
it scuro
rm stgir
+ delete of
de Löschen von
fr suppression de
it eliminazione di
rm stizzar
+ deleted
de gelöscht
fr supprimé
it eliminato
rm stizzà
+ deleted again
de wieder gelöscht
fr de nouveau supprimé
it di nuovo eliminato
rm puspè stizzà
+ desktop
de Computer
fr ordinateur
it computer
rm computer
+ deterrence {0}
de Abschreckung {0}
fr dissuasion {0}
it dissuasione {0}
rm dissuasiun {0}
+ dev
de Entwickler
fr développeur
it sviluppatore
rm sviluppader
+ device
de Gerät
fr appareil
it dispositivo
rm apparat
+ device ({a})
de Gerät ({a})
fr appareil ({a})
it dispositivo ({a})
rm apparat ({a})
+ did not start
de nicht gestartet
fr n'a pas démarré
it non è partito
rm n'è betg partì
+ disarmed
de Schutz aus
fr protection désactivée
it protezione disattivata
rm protecziun deactivada
+ disconnected
de getrennt
fr déconnecté
it disconnesso
rm deconnectà
+ done
de fertig
fr terminé
it fatto
rm fatg
+ done{a}
de erledigt{a}
fr fait{a}
it fatto{a}
rm fatg{a}
+ due - no push set up
de fällig – kein Push eingerichtet
fr échu – pas de push configuré
it scaduto – nessun push configurato
rm scrudà – nagin push endrizzà
+ eingang/{0}/{1}
de eingang/{0}/{1}
fr eingang/{0}/{1}
it eingang/{0}/{1}
rm eingang/{0}/{1}
+ einsendung/{0}
de einsendung/{0}
fr einsendung/{0}
it einsendung/{0}
rm einsendung/{0}
+ end
de Ende
fr fin
it fine
rm fin
+ ended
de beendet
fr terminé
it terminato
rm terminà
+ ended ({a}): {0}
de beendet ({a}): {0}
fr terminé ({a}) : {0}
it finito ({a}): {0}
rm terminà ({a}): {0}
+ ended on the web page
de auf der Webseite beendet
fr terminé sur la page web
it terminata sulla pagina web
rm terminà sin la pagina web
+ error
de Fehler
fr erreur
it errore
rm errur
+ error {0}
de Fehler {0}
fr erreur {0}
it errore {0}
rm errur {0}
+ error: no internet (simulator)
de Fehler: kein Internet (Simulator)
fr erreur : pas d'Internet (simulateur)
it errore: nessun Internet (simulatore)
rm errur: nagin internet (simulatur)
+ error: no Wi-Fi (simulator)
de Fehler: kein WLAN (Simulator)
fr erreur : pas de Wi-Fi (simulateur)
it errore: nessun Wi-Fi (simulatore)
rm errur: nagin Wi-Fi (simulatur)
+ error: {0}
de Fehler: {0}
fr erreur : {0}
it errore: {0}
rm errur: {0}
+ escalation
de Eskalation
fr escalade
it escalation
rm escalaziun
+ espeak-ng could not be installed – {0}
de espeak-ng liess sich nicht installieren – {0}
fr impossible d'installer espeak-ng – {0}
it espeak-ng non installabile – {0}
rm espeak-ng na sa lascha betg installar – {0}
+ every {0} min
de alle {0} Min.
fr toutes les {0} min
it ogni {0} min
rm mintga {0} min
+ everything
de alles
fr tout
it tutto
rm tut
+ expired or revoked invitation
de abgelaufene oder zurückgezogene Einladung
fr invitation expirée ou retirée
it invito scaduto o revocato
rm invitaziun scrudada u retratga
+ FAILED
de FEHLGESCHLAGEN
fr ÉCHEC
it NON RIUSCITO
rm BETG REUSSÌ
+ failed
de fehlgeschlagen
fr échec
it non riuscito
rm betg reussì
+ failed: {0}
de fehlgeschlagen: {0}
fr échec : {0}
it non riuscito: {0}
rm betg reussì: {0}
+ false alarm ({a})
de Fehlalarm ({a})
fr fausse alarme ({a})
it falso allarme ({a})
rm fals alarm ({a})
+ fast
de schnell
fr rapide
it veloce
rm spert
+ favourite
de Favorit
fr favori
it preferito
rm favurit
+ fetched for https://{0}
de geholt für https://{0}
fr récupéré pour https://{0}
it scaricato per https://{0}
rm chargià per https://{0}
+ ffmpeg
de ffmpeg
fr ffmpeg
it ffmpeg
rm ffmpeg
+ ffmpeg exit {0}
de ffmpeg exit {0}
fr ffmpeg exit {0}
it ffmpeg exit {0}
rm ffmpeg exit {0}
+ ffmpeg h264_v4l2m2m (hardware)
de ffmpeg h264_v4l2m2m (hardware)
fr ffmpeg h264_v4l2m2m (hardware)
it ffmpeg h264_v4l2m2m (hardware)
rm ffmpeg h264_v4l2m2m (hardware)
+ ffmpeg x264
de ffmpeg x264
fr ffmpeg x264
it ffmpeg x264
rm ffmpeg x264
+ ffmpeg {0}
de ffmpeg {0}
fr ffmpeg {0}
it ffmpeg {0}
rm ffmpeg {0}
+ file deleted
de gelöscht
fr supprimé
it eliminato
rm stizzà
+ file too large
de Datei zu gross
fr fichier trop grand
it file troppo grande
rm datoteca memia gronda
+ finished
de fertig
fr terminé
it finito
rm terminà
+ fire
de Feuer
fr feu
it fuoco
rm fieu
+ flipper
de Flipper
fr Flipper
it Flipper
rm Flipper
+ follow me
de Folge mir
fr suis-moi
it seguimi
rm suonda mai
+ for {0} h
de für {0} h
fr pour {0} h
it per {0} h
rm per {0} h
+ found
de gefunden
fr trouvé
it trovato
rm chattà
+ found on I2C 0x36
de gefunden an I2C 0x36
fr trouvé sur I2C 0x36
it trovato su I2C 0x36
rm chattà vi dad I2C 0x36
+ fox
de Fuchs
fr renard
it volpe
rm vulp
+ fps
de Bilder/s
fr images/s
it immagini/s
rm maletgs/s
+ frame
de Bild
fr image
it immagine
rm maletg
+ free hand for {0} min
de freie Hand für {0} Min.
fr carte blanche pour {0} min
it mano libera per {0} min
rm maun liber per {0} min
+ full
de Voll
fr Complète
it Completa
rm Cumplain
+ Funktionen (alle {0})
de Funktionen (alle {0})
fr fonctions (toutes les {0})
it funzioni (tutte le {0})
rm funcziuns (tuttas {0})
+ Funnel of the last run switched off at the start
de Funnel vom letzten Lauf beim Start ausgeschaltet
fr Funnel de la dernière exécution désactivé au démarrage
it Funnel dell'ultima esecuzione spento all'avvio
rm Funnel da l'ultima giada deactivà tar il start
+ Funnel off ({a})
de Funnel aus ({a})
fr Funnel désactivé ({a})
it Funnel spento ({a})
rm Funnel deactivà ({a})
+ Funnel on: {0}/game/… ({1} h)
de Funnel an: {0}/game/… ({1} h)
fr Funnel activé : {0}/game/… ({1} h)
it Funnel attivo: {0}/game/… ({1} h)
rm Funnel activ: {0}/game/… ({1} h)
+ Für alle{a}
de Für alle{a}
fr Pour tous{a}
it Per tutti{a}
rm Per tuts{a}
+ game corner
de Spielecke
fr coin jeux
it angolo giochi
rm chantun da gieus
+ game not reachable: {0}
de Spiel nicht erreichbar: {0}
fr jeu injoignable : {0}
it gioco non raggiungibile: {0}
rm gieu betg cuntanschibel: {0}
+ game not reachable: {a}
de Spiel nicht erreichbar: {a}
fr jeu injoignable : {a}
it gioco non raggiungibile: {a}
rm gieu betg cuntanschibel: {a}
+ gamer mode
de Gamer-Modus
fr mode gamer
it modalità gamer
rm modus da gamer
+ gas alarm
de Gas-Alarm
fr alarme gaz
it allarme gas
rm alarm da gas
+ Gast
de Gast
fr Invité
it Ospite
rm Giast
+ Gerät
de Gerät
fr appareil
it dispositivo
rm apparat
+ gesture: got up
de Geste: aufgestanden
fr geste : levé
it gesto: alzato
rm gest: stà si
+ gesture: waving
de Geste: Winken
fr geste : signe de la main
it gesto: saluto con la mano
rm gest: far segns cun il maun
+ Gesundheit {0}.wav
de Gesundheit {0}.wav
fr Gesundheit {0}.wav
it Gesundheit {0}.wav
rm Gesundheit {0}.wav
+ gif
de GIF
fr GIF
it GIF
rm GIF
+ git could not do it
de git konnte es nicht ausführen
fr git n’a pas pu le faire
it git non è riuscito a farlo
rm git n’ha betg pudì far quai
+ GitHub could not do it
de GitHub konnte es nicht ausführen
fr GitHub n’a pas pu le faire
it GitHub non è riuscito a farlo
rm GitHub n’ha betg pudì far quai
+ gone
de weg
fr disparu
it sparito
rm davent
+ gone again soon after switching
de kurz nach dem Umschalten wieder weg
fr de nouveau parti juste après le passage
it di nuovo assente poco dopo il cambio
rm puspè davent curt suenter la midada
+ GoPro section {0} not fetched: {a}
de GoPro-Abschnitt {0} nicht geholt: {a}
fr section GoPro {0} non récupérée : {a}
it sezione GoPro {0} non presa: {a}
rm secziun GoPro {0} betg chargiada: {a}
+ GoPro section {0} {a} ({1} s) fetched from the card
de GoPro-Abschnitt {0} {a} ({1} s) von der Karte geholt
fr section GoPro {0} {a} ({1} s) récupérée de la carte
it sezione GoPro {0} {a} ({1} s) presa dalla scheda
rm secziun GoPro {0} {a} ({1} s) chargiada da la carta
+ GoPro {0} ({1}): {a}{b}
de GoPro {0} ({1}): {a}{b}
fr GoPro {0} ({1}): {a}{b}
it GoPro {0} ({1}): {a}{b}
rm GoPro {0} ({1}): {a}{b}
+ GoPro {0}: stop failed ({1})
de GoPro {0}: Stoppen fehlgeschlagen ({1})
fr GoPro {0} : échec de l'arrêt ({1})
it GoPro {0}: stop non riuscito ({1})
rm GoPro {0}: fermar betg reussì ({1})
+ goto: {0}
de Anfahren: {0}
fr aller à : {0}
it vai a: {0}
rm ir a: {0}
+ GPIO
de GPIO
fr GPIO
it GPIO
rm GPIO
+ GPIO {0}
de GPIO {0}
fr GPIO {0}
it GPIO {0}
rm GPIO {0}
+ guard
de Wächter
fr gardien
it guardiano
rm guardian
+ guests expected
de Gäste erwartet
fr invités attendus
it ospiti attesi
rm giasts spetgads
+ gusts expected in the next 12 hours: {0} km/h - secure the awning and the tent in time.
de Böen in den nächsten 12 Stunden erwartet: {0} km/h – Vorzelt und Zelt rechtzeitig sichern.
fr rafales attendues dans les 12 prochaines heures : {0} km/h – attache l'auvent et la tente à temps.
it raffiche attese nelle prossime 12 ore: {0} km/h – assicura in tempo la veranda e la tenda.
rm buffadas spetgadas en las proximas 12 uras: {0} km/h – segirar ad uras la tenda ed il baldachin.
+ hand
de von Hand
fr à la main
it a mano
rm a maun
+ head
de Kopf
fr tête
it testa
rm chau
+ hidden for everyone
de für alle ausgeblendet
fr masqué pour tous
it nascosto per tutti
rm zuppà per tuts
+ high
de hoch
fr haute
it alta
rm auta
+ home
de Grundstellung
fr à la maison
it a casa
rm a chasa
+ home WLAN
de Heim-WLAN
fr Wi-Fi de la maison
it Wi-Fi di casa
rm Wi-Fi da chasa
+ Homebridge start updated (camera plugin)
de Start von Homebridge erneuert (Kamera-Zusatz)
fr démarrage de Homebridge mis à jour (module caméra)
it avvio di Homebridge aggiornato (plugin camera)
rm start da Homebridge actualisà (plugin da camera)
+ hook at the end: {0}
de Haken am Ende: {0}
fr crochet de fin : {0}
it hook alla fine: {0}
rm crutg a la fin: {0}
+ hook at the event: {0}
de Haken beim Ereignis: {0}
fr crochet d'événement : {0}
it hook all'evento: {0}
rm crutg tar l'eveniment: {0}
+ hot
de heiss
fr chaud
it caldo
rm chaud
+ http
de http
fr http
it http
rm http
+ HTTP {0} {a}
de HTTP {0} {a}
fr HTTP {0} {a}
it HTTP {0} {a}
rm HTTP {0} {a}
+ HTTP {a} {b}
de HTTP {a} {b}
fr HTTP {a} {b}
it HTTP {a} {b}
rm HTTP {a} {b}
+ https
de https
fr https
it https
rm https
+ imported a list
de hat eine Liste eingelesen
fr a importé une liste
it ha importato una lista
rm ha importà ina glista
+ improve detection: undo
de Erkennung verbessern: rückgängig
fr améliorer la détection : annuler
it migliorare il rilevamento: annulla
rm meglierar la renconuschientscha: revocar
+ infrared
de Infrarot
fr infrarouge
it infrarosso
rm infracotschen
+ Infrared light
de Infrarot-Licht
fr Lumière infrarouge
it Luce infrarossa
rm Glisch infracotschna
+ infrared light: «the whole night» -> «at night when something moves»
de Infrarot-Licht: «die ganze Nacht» → «nachts, wenn sich etwas bewegt»
fr lumière infrarouge : «toute la nuit» → «la nuit quand quelque chose bouge»
it luce infrarossa: «tutta la notte» → «di notte quando qualcosa si muove»
rm glisch infracotschna: «l'entira notg» → «la notg, sch'insatge sa mova»
+ infrared {0}
de Infrarot {0}
fr infrarouge {0}
it infrarosso {0}
rm infracotschen {0}
+ installed
de installiert
fr installé
it installato
rm installà
+ installed ({0})
de installiert ({0})
fr installé ({0})
it installato ({0})
rm installà ({0})
+ internet
de Internet
fr Internet
it Internet
rm internet
+ internet ok
de Internet ok
fr Internet ok
it Internet ok
rm internet ok
+ interrupted
de unterbrochen
fr interrompu
it interrotto
rm interrut
+ invitation expired or revoked - disconnected
de Einladung abgelaufen oder zurückgezogen – getrennt
fr invitation expirée ou retirée – déconnecté
it invito scaduto o revocato – disconnesso
rm invitaziun scrudada u retratga – deconnectà
+ joined the game
de spielt mit
fr a rejoint le jeu
it è entrato nel gioco
rm giuga cun
+ lang
de Sprache
fr langue
it lingua
rm lingua
+ LED acknowledged; the siren stays (stopping it with the button is switched off)
de LED quittiert; die Sirene bleibt (Sirene stoppen mit der Taste ist ausgeschaltet)
fr LED acquittée ; la sirène continue (l’arrêt par le bouton est désactivé)
it LED confermato; la sirena resta (fermarla con il tasto è disattivato)
rm LED quittada; la sirena resta (fermar cun il buttun è deactivà)
+ left
de ist gegangen
fr est parti
it è uscito
rm è ì davent
+ level {0}
de Stufe {0}
fr niveau {0}
it livello {0}
rm stgalim {0}
+ light
de Licht
fr lumière
it luce
rm glisch
+ line: {0}
de Leitung: {0}
fr ligne : {0}
it linea: {0}
rm lingia: {0}
+ little memory left ({0} MB free)
de wenig Speicher übrig ({0} MB frei)
fr peu de mémoire restante ({0} Mo libres)
it poca memoria rimasta ({0} MB liberi)
rm pauca memoria restanta ({0} MB libers)
+ load error: {0}
de Fehler beim Laden: {0}
fr erreur de chargement : {0}
it errore di caricamento: {0}
rm errur cun chargiar: {0}
+ long
de lang
fr long
it lunga
rm lung
+ long at the target
de schon lange am Ziel
fr longtemps à la cible
it da molto alla meta
rm ditg a la mira
+ loop
de Schleife
fr boucle
it ciclo
rm cirquit
+ lost
de verloren
fr perdu
it perso
rm pers
+ low
de tief
fr bas
it basso
rm bass
+ main camera
de Hauptkamera
fr caméra principale
it camera principale
rm camera principala
+ manual control
de Steuerung von Hand
fr commande manuelle
it comando manuale
rm cumond a maun
+ many false blobs
de viele falsche Flecken
fr beaucoup de fausses taches
it molte macchie false
rm blers fauss flatgs
+ mark ({0}){a}
de Marke ({0}){a}
fr repère ({0}){a}
it segno ({0}){a}
rm marca ({0}){a}
+ Marker card
de Markier-Karte
fr Carte de repérage
it Carta di marcatura
rm Carta da marcar
+ marker card
de Markier-Karte
fr carte de repérage
it carta di marcatura
rm carta da marcar
+ marker card (turned)
de Markier-Karte (gedreht)
fr carte de repérage (tournée)
it carta di marcatura (girata)
rm carta da marcar (volvida)
+ marmot
de Murmeltier
fr marmotte
it marmotta
rm muntanella
+ maximum time
de Höchstzeit
fr durée maximale
it tempo massimo
rm temp maximal
+ maximum time over
de Höchstzeit vorbei
fr durée maximale écoulée
it tempo massimo scaduto
rm temp maximal passà
+ mediamtx installed: copy the stream
de mediamtx installiert: Stream kopieren
fr mediamtx installé : copier le flux
it mediamtx installato: copiare lo stream
rm mediamtx installà: copiar il stream
+ memory free again ({0} MB) - recording goes on
de Speicher wieder frei ({0} MB) – Aufnahme geht weiter
fr mémoire de nouveau libre ({0} Mo) – l'enregistrement continue
it memoria di nuovo libera ({0} MB) – la registrazione continua
rm memoria puspè libra ({0} MB) – la registraziun cuntinuescha
+ memory full ({0} MB free) - no new pictures and clips, the GoPro records on
de Speicher voll ({0} MB frei) – keine neuen Bilder und Clips, die GoPro nimmt weiter auf
fr mémoire pleine ({0} Mo libres) – plus de nouvelles images ni clips, la GoPro continue d'enregistrer
it memoria piena ({0} MB liberi) – niente nuove immagini e clip, la GoPro continua a registrare
rm memoria plaina ({0} MB libers) – nagins novs maletgs e clips, la GoPro registrescha vinavant
+ mensch
de Mensch
fr humain
it umano
rm uman
+ microphone
de Mikrofon
fr micro
it microfono
rm microfon
+ MISSING
de FEHLT
fr MANQUE
it MANCA
rm MANCA
+ missing
de fehlt
fr absent
it mancante
rm manca
+ mode
de Modus
fr mode
it modalità
rm modus
+ mode night -> own settings (values kept)
de Modus Nacht → eigene Einstellungen (Werte bleiben)
fr mode nuit → propres réglages (valeurs gardées)
it modalità notte → impostazioni proprie (valori tenuti)
rm modus notg → agens parameters (valurs tegnidas)
+ mode {a}
de Modus {a}
fr mode {a}
it modalità {a}
rm modus {a}
+ MODE1 / prescaler lost
de MODE1 / Teiler verloren
fr MODE1 / diviseur perdu
it MODE1 / divisore perso
rm MODE1 / dividider pers
+ mode: {0}
de Modus: {0}
fr mode : {0}
it modalità: {0}
rm modus: {0}
+ model deleted
de Modell gelöscht
fr modèle supprimé
it modello eliminato
rm model stizzà
+ model «x12» chosen
de Modell «x12» gewählt
fr modèle «x12» choisi
it modello «x12» scelto
rm model «x12» tschernì
+ morning
de Morgen
fr matin
it mattina
rm damaun
+ moved
de verschoben
fr déplacé
it spostato
rm spustà
+ moved for «https über Tailscale»
de verschoben für «https über Tailscale»
fr déplacé pour «https via Tailscale»
it spostato per «https tramite Tailscale»
rm spustà per «https sur Tailscale»
+ MoveEye
de MoveEye
fr MoveEye
it MoveEye
rm MoveEye
+ MoveEye has no rights for apt (sudo asks for a password) - in a terminal: sudo apt install espeak-ng
de MoveEye hat keine Rechte für apt (sudo will ein Passwort) – im Terminal: sudo apt install espeak-ng
fr MoveEye n’a pas les droits pour apt (sudo demande un mot de passe) – dans un terminal : sudo apt install espeak-ng
it MoveEye non ha i permessi per apt (sudo chiede una password) – nel terminale: sudo apt install espeak-ng
rm MoveEye n’ha nagins dretgs per apt (sudo dumonda in pled-clav) – en il terminal: sudo apt install espeak-ng
+ MoveEye Sim x86_64
de MoveEye Sim x86_64
fr MoveEye Sim x86_64
it MoveEye Sim x86_64
rm MoveEye Sim x86_64
+ MoveEye WLAN
de MoveEye-WLAN
fr Wi-Fi MoveEye
it Wi-Fi MoveEye
rm Wi-Fi MoveEye
+ moveeye_start.json missing or damaged - used the copy in the data folder
de moveeye_start.json fehlt oder ist beschädigt – die Kopie im Daten-Ordner wurde benutzt
fr moveeye_start.json manque ou est endommagé – la copie du dossier de données a été utilisée
it moveeye_start.json manca o è danneggiato – usata la copia nella cartella dati
rm moveeye_start.json manca u è donnegià – la copia en l'ordinatur da datas è vegnida duvrada
+ MW Sim · Basis
de MW Sim · Basis
fr MW Sim · Basis
it MW Sim · Basis
rm MW Sim · Basis
+ needs NetworkManager
de braucht NetworkManager
fr nécessite NetworkManager
it richiede NetworkManager
rm dovra NetworkManager
+ Network camera
de Netzwerk-Kamera
fr Caméra réseau
it Telecamera di rete
rm Camera da rait
+ network changed
de Netz gewechselt
fr réseau changé
it rete cambiata
rm rait midada
+ NetworkManager: {a}
de NetworkManager: {a}
fr NetworkManager: {a}
it NetworkManager: {a}
rm NetworkManager: {a}
+ new number of cores
de neue Anzahl Kerne
fr nouveau nombre de cœurs
it nuovo numero di core
rm nov dumber da cores
+ night test
de Nacht-Test
fr test de nuit
it test notturno
rm test da notg
+ night test run
de Nacht-Testlauf
fr test de nuit
it test notturno
rm test da notg
+ no
de nein
fr non
it no
rm na
+ no (needs Actions: Read and write)
de nein (braucht Actions: Read and write)
fr non (nécessite Actions : Read and write)
it no (serve Actions: Read and write)
rm na (dovra Actions: Read and write)
+ no answer {0} × in a row{a}
de {0} × nacheinander keine Antwort{a}
fr {0} × de suite sans réponse{a}
it {0} × di fila nessuna risposta{a}
rm {0} × ina suenter l'autra nagina resposta{a}
+ no battery value
de kein Akku-Wert
fr pas de valeur de batterie
it nessun valore della batteria
rm nagina valur da l’accu
+ no change
de keine Änderung
fr aucun changement
it nessun cambio
rm nagina midada
+ no connection
de keine Verbindung
fr pas de connexion
it nessuna connessione
rm nagina colliaziun
+ no desktop on the screen
de kein Desktop auf dem Bildschirm
fr pas de bureau à l'écran
it nessun desktop sullo schermo
rm nagin desktop sin il visur
+ no input for {0} s
de seit {0} s keine Eingabe
fr pas d'entrée depuis {0} s
it nessun input da {0} s
rm nagina endataziun dapi {0} s
+ no internet
de kein Internet
fr pas d'Internet
it nessun Internet
rm nagin internet
+ no internet for apt - try again with internet
de kein Internet für apt – mit Internet nochmals versuchen
fr pas d’Internet pour apt – réessayer avec Internet
it nessuna connessione Internet per apt – riprovare con Internet
rm nagin internet per apt – empruvar cun internet
+ No internet or claude.ai not reachable - try again later.
de Kein Internet oder claude.ai nicht erreichbar – später nochmals versuchen.
fr Pas d’internet ou claude.ai injoignable – réessaie plus tard.
it Nessuna connessione o claude.ai non raggiungibile – riprova più tardi.
rm Nagin internet u claude.ai betg cuntanschibel – emprova pli tard.
+ no invitation within 15 minutes
de 15 Minuten lang keine Einladung
fr aucune invitation pendant 15 minutes
it nessun invito per 15 minuti
rm naginas invitaziuns durant 15 minutas
+ no known network - own Wi-Fi in {0} s
de kein bekanntes Netz – eigenes WLAN in {0} s
fr aucun réseau connu – propre Wi-Fi dans {0} s
it nessuna rete conosciuta – Wi-Fi proprio tra {0} s
rm nagina rait enconuschenta – agen Wi-Fi en {0} s
+ no microphone
de kein Mikrofon
fr pas de microphone
it nessun microfono
rm nagin microfon
+ No microphone plugged in (e.g. USB camera)
de Kein Mikrofon eingesteckt (z. B. USB-Kamera)
fr Aucun micro branché (p. ex. caméra USB)
it Nessun microfono collegato (ad es. telecamera USB)
rm Nagin microfon attaschà (p.ex. camera USB)
+ No microphone plugged in – needed by: {0}
de Kein Mikrofon eingesteckt – gebraucht von: {0}
fr Aucun micro branché – nécessaire pour : {0}
it Nessun microfono collegato – serve a: {0}
rm Nagin microfon collià – dovrà da: {0}
+ no model chosen
de kein Modell gewählt
fr aucun modèle choisi
it nessun modello scelto
rm nagin model tschernì
+ no network
de kein Netz
fr pas de réseau
it nessuna rete
rm nagina rait
+ No new pictures although the camera is connected
de Keine neuen Bilder, obwohl die Kamera verbunden ist
fr Plus de nouvelles images bien que la caméra soit connectée
it Nessuna nuova immagine anche se la telecamera è collegata
rm Nagins novs maletgs, schebain che la camera è colliada
+ no own ntfy topic
de kein eigenes ntfy-Thema
fr pas de sujet ntfy personnel
it nessun argomento ntfy proprio
rm nagin agen tema ntfy
+ no password set
de kein Passwort gesetzt
fr aucun mot de passe défini
it nessuna password impostata
rm nagin pled-clav fixà
+ no picture
de kein Bild
fr pas d'image
it nessuna immagine
rm nagin maletg
+ no price
de kein Preis
fr pas de prix
it nessun prezzo
rm nagin pretsch
+ no process found (other user?)
de kein Prozess gefunden (anderer Benutzer?)
fr aucun processus trouvé (autre utilisateur ?)
it nessun processo trovato (altro utente?)
rm nagin process chattà (auter utilisader?)
+ no reason
de kein Grund
fr sans raison
it nessun motivo
rm nagin motiv
+ no result
de kein Ergebnis
fr pas de résultat
it nessun risultato
rm nagin resultat
+ no result from the simulator
de kein Ergebnis vom Simulator
fr pas de résultat du simulateur
it nessun risultato dal simulatore
rm nagin resultat dal simulatur
+ no usable backup: default settings!
de keine brauchbare Sicherung: Standard-Einstellungen!
fr pas de sauvegarde utilisable : réglages par défaut !
it nessun backup utilizzabile: impostazioni standard!
rm nagina copia da segirezza duvrabla: parameters da standard!
+ no usage
de keine Angaben zum Verbrauch
fr pas de données d'utilisation
it nessun dato di utilizzo
rm naginas indicaziuns dal diever
+ no X display (Xwayland) on the desktop
de kein X-Bildschirm (Xwayland) auf dem Desktop
fr pas d'affichage X (Xwayland) sur le bureau
it nessun display X (Xwayland) sul desktop
rm nagin visur X (Xwayland) sin il desktop
+ nobody home
de niemand zu Hause
fr personne à la maison
it nessuno in casa
rm nagin a chasa
+ nobody reacted
de niemand hat reagiert
fr personne n'a réagi
it nessuno ha reagito
rm nagin n'ha reagì
+ noise
de Geräusch
fr bruit
it rumore
rm canera
+ Noise: {0} dB (background {1} dB)
de Geräusch: {0} dB (Hintergrund {1} dB)
fr Bruit : {0} dB (fond {1} dB)
it Rumore: {0} dB (sottofondo {1} dB)
rm Canera: {0} dB (fund {1} dB)
+ noisy scene
de unruhiges Bild
fr scène agitée
it scena rumorosa
rm maletg malquiet
+ none
de keine
fr aucun
it nessuno
rm nagin
+ not available
de nicht verfügbar
fr non disponible
it non disponibile
rm betg disponibel
+ not checked
de nicht geprüft
fr non vérifié
it non controllato
rm betg controllà
+ NOT clean
de NICHT sauber
fr PAS propre
it NON pulito
rm BETG net
+ not done: {a}
de nicht gemacht: {a}
fr pas fait : {a}
it non fatto: {a}
rm betg fatg: {a}
+ Not enough free space (at least 500 MB needed).
de Zu wenig freier Platz (mindestens 500 MB nötig).
fr Pas assez d’espace libre (au moins 500 Mo nécessaires).
it Spazio libero insufficiente (servono almeno 500 MB).
rm Memia pauc plaz liber (i dovra almain 500 MB).
+ not enough free space on the memory card
de zu wenig freier Platz auf der Speicherkarte
fr pas assez d’espace libre sur la carte mémoire
it spazio libero insufficiente sulla scheda di memoria
rm memia pauc plaz liber sin la carta da memoria
+ Not enough free space on the storage
de Zu wenig freier Platz auf dem Speicher
fr Pas assez d’espace libre sur le stockage
it Spazio libero insufficiente sulla memoria
rm Memia pauc plaz liber sin la memoria
+ not fetched: {a}
de nicht geholt: {a}
fr non récupéré : {a}
it non scaricato: {a}
rm betg chargià: {a}
+ not finished: {a}
de nicht fertig: {a}
fr pas terminée : {a}
it non finito: {a}
rm betg finì: {a}
+ not found (maybe not built in)
de nicht gefunden (vielleicht nicht eingebaut)
fr introuvable (peut-être pas montée)
it non trovata (forse non montata)
rm betg chattada (forsa betg montada)
+ not installed ({a})
de nicht installiert ({a})
fr non installé ({a})
it non installato ({a})
rm betg installà ({a})
+ not installed: {0}
de nicht installiert: {0}
fr non installé : {0}
it non installato: {0}
rm betg installà: {0}
+ not reported (level)
de nicht gemeldet (Stufe)
fr non signalé (niveau)
it non segnalato (livello)
rm betg annunzià (stgalim)
+ not seen for 90 s
de seit 90 s nicht gesehen
fr pas vue depuis 90 s
it non vista da 90 s
rm betg vesida dapi 90 s
+ not started (checksum does not match the record): {0}
de nicht gestartet (Prüfsumme passt nicht): {0}
fr non démarré (somme de contrôle différente) : {0}
it non avviato (somma di controllo diversa): {0}
rm betg partì (summa da controlla na correspunda betg): {0}
+ not used for {0} min
de seit {0} Min. nicht benutzt
fr pas utilisé depuis {0} min
it non usato da {0} min
rm betg duvrà dapi {0} min
+ not visible to this user
de für diesen Benutzer nicht sichtbar
fr pas visible pour cet utilisateur
it non visibile per questo utente
rm betg visibel per quest utilisader
+ NOT written
de NICHT geschrieben
fr NON écrit
it NON scritto
rm BETG scrit
+ nothing
de nichts
fr rien
it niente
rm nagut
+ nothing (no loudspeaker / light connected)
de nichts (kein Lautsprecher / Licht angeschlossen)
fr rien (pas de haut-parleur / lumière raccordé)
it niente (nessun altoparlante / luce collegato)
rm nagut (nagin autpledader / glisch collià)
+ nothing set
de nichts eingestellt
fr rien de réglé
it niente impostato
rm nagut mess
+ nothing to acknowledge (the siren only from the app)
de nichts zu quittieren (Sirene nur in der App)
fr rien à acquitter (la sirène seulement dans l’app)
it niente da confermare (la sirena solo nell’app)
rm nagut da quittar (la sirena mo en l’app)
+ ntfy
de ntfy
fr ntfy
it ntfy
rm ntfy
+ OFF
de AUS
fr INACTIF
it SPENTO
rm DEACTIVÀ
+ off
de aus
fr désactivé
it spento
rm deactivà
+ OFF (no movement for {0} s)
de AUS (seit {0} s keine Bewegung)
fr ÉTEINT (pas de mouvement depuis {0} s)
it SPENTO (nessun movimento da {0} s)
rm DEACTIVÀ (nagin moviment dapi {0} s)
+ off in the browser
de im Browser aus
fr désactivé dans le navigateur
it spento nel browser
rm deactivà en il navigatur
+ off in the window
de im Fenster aus
fr désactivé dans la fenêtre
it spento nella finestra
rm deactivà en la fanestra
+ ok
de ok
fr ok
it ok
rm ok
+ ON
de AN
fr ACTIF
it ACCESO
rm ACTIV
+ on
de an
fr actif
it acceso
rm activ
+ ON (movement at night)
de AN (Bewegung in der Nacht)
fr ALLUMÉ (mouvement la nuit)
it ACCESO (movimento di notte)
rm ACTIVÀ (moviment la notg)
+ ON - contrast lifted, thermal camera counts more, no «camera turned»
de EIN – Kontrast angehoben, Wärmebild zählt mehr, kein «Kamera verdreht»
fr ACTIVÉ – contraste relevé, la caméra thermique compte plus, pas de «caméra tournée»
it ATTIVA – contrasto aumentato, la termocamera conta di più, nessun «camera girata»
rm ACTIVÀ – contrast auzà, la camera termica dumbra dapli, nagin «camera volvida»
+ on again
de wieder an
fr réactivé
it di nuovo attivo
rm puspè activ
+ only reading again
de wieder nur lesen
fr de nouveau lecture seule
it di nuovo sola lettura
rm puspè mo leger
+ onnxruntime: {0}
de onnxruntime: {0}
fr onnxruntime: {0}
it onnxruntime: {0}
rm onnxruntime: {0}
+ OpenCV {0}
de OpenCV {0}
fr OpenCV {0}
it OpenCV {0}
rm OpenCV {0}
+ OpenCV {0} cannot read this model - pip install "opencv-python-headless<5"
de OpenCV {0} kann dieses Modell nicht lesen – pip install "opencv-python-headless<5"
fr OpenCV {0} ne peut pas lire ce modèle – pip install "opencv-python-headless<5"
it OpenCV {0} non può leggere questo modello – pip install "opencv-python-headless<5"
rm OpenCV {0} na po betg leger quest model – pip install "opencv-python-headless<5"
+ opened the game page
de hat die Spielseite geöffnet
fr a ouvert la page du jeu
it ha aperto la pagina del gioco
rm ha avert la pagina dal gieu
+ other
de anderes
fr autre
it altro
rm auter
+ out of the picture
de aus dem Bild
fr hors de l’image
it fuori dall’immagine
rm ordaifer il maletg
+ over
de vorbei
fr terminé
it finito
rm passà
+ overview
de Übersicht
fr vue d'ensemble
it panoramica
rm survista
+ overwrote
de überschrieben
fr écrasé
it sovrascritto
rm surscrit
+ own
de eigene
fr propre
it proprio
rm agen
+ own ntfy topic
de eigenes ntfy-Thema
fr sujet ntfy personnel
it argomento ntfy proprio
rm agen tema ntfy
+ own Wi-Fi failed: {a}
de eigenes WLAN fehlgeschlagen: {a}
fr échec du propre Wi-Fi : {a}
it Wi-Fi proprio non riuscito: {a}
rm agen Wi-Fi betg reussì: {a}
+ own Wi-Fi keeps the name MotionWatch
de das eigene WLAN behält den Namen MotionWatch
fr le propre Wi-Fi garde le nom MotionWatch
it il Wi-Fi proprio mantiene il nome MotionWatch
rm l'agen Wi-Fi salva il num MotionWatch
+ own Wi-Fi on
de eigenes WLAN an
fr Wi-Fi propre activé
it Wi-Fi proprio acceso
rm agen WLAN activ
+ own Wi-Fi on + internet from «{a}»
de eigenes WLAN an + Internet von «{a}»
fr propre Wi-Fi activé + Internet par «{a}»
it Wi-Fi proprio attivo + Internet da «{a}»
rm agen Wi-Fi activ + internet da «{a}»
+ own Wi-Fi on - next search in {0} min
de eigenes WLAN an – nächste Suche in {0} Min.
fr propre Wi-Fi activé – prochaine recherche dans {0} min
it Wi-Fi proprio attivo – prossima ricerca tra {0} min
rm agen Wi-Fi activ – proxima tschertga en {0} min
+ own Wi-Fi on - search postponed (a device is connected)
de eigenes WLAN an – Suche verschoben (ein Gerät ist verbunden)
fr propre Wi-Fi activé – recherche reportée (un appareil est connecté)
it Wi-Fi proprio attivo – ricerca rimandata (un dispositivo è collegato)
rm agen Wi-Fi activ – tschertga spustada (in apparat è collià)
+ own Wi-Fi on - the second adapter looks for known networks
de Eigenes WLAN ein – der zweite Adapter sucht bekannte Netze
fr Wi-Fi propre actif - le second adaptateur cherche des réseaux connus
it Wi-Fi proprio attivo - il secondo adattatore cerca reti note
rm Agen WLAN activ - il segund adapter tschertga raits enconuschentas
+ pactl is missing - the microphone of the box cannot be switched on
de pactl fehlt – das Mikrofon der Box lässt sich nicht einschalten
fr pactl manque – impossible d’allumer le micro de l’enceinte
it manca pactl – non si può accendere il microfono della cassa
rm pactl manca – il microfon da la box na po betg vegnir envidà
+ page
de Seite
fr page
it pagina
rm pagina
+ paired
de gekoppelt
fr appairé
it associato
rm accuppià
+ pairing failed
de Koppeln fehlgeschlagen
fr échec de l'appairage
it abbinamento non riuscito
rm colliaziun betg reussida
+ pairing started by the administrator
de Koppeln vom Administrator gestartet
fr appairage lancé par l'administrateur
it abbinamento avviato dall'amministratore
rm colliaziun lantschada da l'administratur
+ pairing: {0}
de Koppeln: {0}
fr appairage : {0}
it abbinamento: {0}
rm colliaziun: {0}
+ Pan
de Schwenk
fr Pan
it Brandeggio
rm Pan
+ pan GPIO{0}, tilt GPIO{1}
de Schwenk GPIO{0}, Neigung GPIO{1}
fr pan GPIO{0}, tilt GPIO{1}
it pan GPIO{0}, tilt GPIO{1}
rm pan GPIO{0}, tilt GPIO{1}
+ pano
de Panorama
fr panorama
it panorama
rm panorama
+ panoramas
de Panoramen
fr panoramas
it panorami
rm panoramas
+ parec is missing (sudo apt install pulseaudio-utils)
de parec fehlt (sudo apt install pulseaudio-utils)
fr parec manque (sudo apt install pulseaudio-utils)
it manca parec (sudo apt install pulseaudio-utils)
rm parec manca (sudo apt install pulseaudio-utils)
+ password changed
de Passwort geändert
fr mot de passe modifié
it password cambiata
rm pled-clav midà
+ paused
de pausiert
fr en pause
it in pausa
rm en pausa
+ paused (push pause)
de pausiert (Push-Pause)
fr en pause (pause push)
it in pausa (pausa push)
rm en pausa (pausa da push)
+ paused (switched by hand)
de pausiert (von Hand geschaltet)
fr en pause (commuté à la main)
it in pausa (commutato a mano)
rm en pausa (stizzà a maun)
+ PCA9685 0x{0} ch {1}/{2}
de PCA9685 0x{0} Kanal {1}/{2}
fr PCA9685 0x{0} canal {1}/{2}
it PCA9685 0x{0} canale {1}/{2}
rm PCA9685 0x{0} chanal {1}/{2}
+ PCA9685 0x{0}: {1}
de PCA9685 0x{0}: {1}
fr PCA9685 0x{0}: {1}
it PCA9685 0x{0}: {1}
rm PCA9685 0x{0}: {1}
+ PCA9685 on 0x40 = address of the thermal camera - change the PCA9685 to 0x41
de PCA9685 auf 0x40 = Adresse der Wärmebildkamera – PCA9685 auf 0x41 umstellen
fr PCA9685 sur 0x40 = adresse de la caméra thermique – mettre le PCA9685 sur 0x41
it PCA9685 su 0x40 = indirizzo della termocamera – mettere il PCA9685 su 0x41
rm PCA9685 sin 0x40 = adressa da la camera termica – metter il PCA9685 sin 0x41
+ person
de Person
fr personne
it persona
rm persuna
+ persons detected, tightening
de Personen erkannt, wird strenger
fr personnes détectées, plus strict
it persone rilevate, più severo
rm persunas renconuschidas, pli sever
+ persons today {0}
de Personen heute {0}
fr personnes aujourd'hui {0}
it persone oggi {0}
rm persunas oz {0}
+ phone
de Handy
fr téléphone
it telefono
rm telefonin
+ phone radio
de Handy-Funk
fr radio téléphone
it radio telefono
rm radio dal telefonin
+ Photo {a}
de Foto {a}
fr Photo {a}
it Foto {a}
rm Foto {a}
+ Pi system update
de Pi-System aktualisieren
fr Mettre à jour le système du Pi
it Aggiornare il sistema del Pi
rm Actualisar il sistem dal Pi
+ Pi window
de Pi-Fenster
fr fenêtre du Pi
it finestra del Pi
rm fanestra dal Pi
+ Pi window (keyboard)
de Pi-Fenster (Tastatur)
fr fenêtre du Pi (clavier)
it finestra del Pi (tastiera)
rm fanestra dal Pi (tastatura)
+ picture
de Bild
fr image
it immagine
rm maletg
+ picture interrupted - restarting
de Bild unterbrochen – wird neu gestartet
fr image interrompue – redémarrage
it immagine interrotta – riavvio
rm maletg interrut – vegn reavià
+ PID {0}: {1}
de PID {0}: {1}
fr PID {0}: {1}
it PID {0}: {1}
rm PID {0}: {1}
+ PID {0}{a}: {1}
de PID {0}{a}: {1}
fr PID {0}{a}: {1}
it PID {0}{a}: {1}
rm PID {0}{a}: {1}
+ pip could not install Playwright (internet? space?) - see the log.
de pip konnte Playwright nicht installieren (Internet? Platz?) – siehe Protokoll.
fr pip n’a pas pu installer Playwright (internet ? espace ?) – voir le journal.
it pip non ha potuto installare Playwright (internet? spazio?) – vedi il protocollo.
rm pip n’ha betg pudì installar Playwright (internet? plaz?) – vesair il protocol.
+ place setup
de Platz einrichten
fr configuration de l’emplacement
it configurazione del posto
rm endrizzar il plaz
+ Playwright could not load Chromium (internet? space?) - see the log.
de Playwright konnte Chromium nicht laden (Internet? Platz?) – siehe Protokoll.
fr Playwright n’a pas pu télécharger Chromium (internet ? espace ?) – voir le journal.
it Playwright non ha potuto scaricare Chromium (internet? spazio?) – vedi il protocollo.
rm Playwright n’ha betg pudì chargiar giu Chromium (internet? plaz?) – vesair il protocol.
+ prealarm
de Voralarm
fr pré-alarme
it preallarme
rm prealarm
+ privat
de privat
fr privé
it privato
rm privat
+ program end
de Programmende
fr fin du programme
it fine del programma
rm fin dal program
+ Programs and scripts are not accepted
de Programme und Skripte werden nicht angenommen
fr Les programmes et scripts ne sont pas acceptés
it Programmi e script non sono accettati
rm Programs e scripts na vegnan betg acceptads
+ protect the battery
de Akku schonen
fr protéger la batterie
it proteggere la batteria
rm proteger l'accu
+ protection assistant
de Schutz-Assistent
fr assistant de protection
it assistente di protezione
rm assistent da protecziun
+ protection on
de Schutz an
fr protection active
it protezione attiva
rm protecziun activa
+ protection on - only one runs
de Schutz an – nur einer läuft
fr protection active – une seule tourne
it protezione attiva – ne gira solo uno
rm protecziun activa – mo ina curra
+ Protection switched off at the device
de Schutz am Gerät ausgeschaltet
fr Protection désarmée à l’appareil
it Protezione disattivata sul dispositivo
rm Protecziun stizzada a l’apparat
+ push
de Push
fr push
it push
rm push
+ push button
de Push-Knopf
fr bouton du push
it pulsante del push
rm buttun dal push
+ push {a}
de Push {a}
fr push {a}
it push {a}
rm push {a}
+ push: keyword MW -> MoveEye (iPhone shortcuts: «MoveEye-ALARM» …)
de Push: Stichwort MW → MoveEye (iPhone-Kurzbefehle: «MoveEye-ALARM» …)
fr push : mot-clé MW → MoveEye (raccourcis iPhone : «MoveEye-ALARM» …)
it push: parola chiave MW → MoveEye (comandi rapidi iPhone: «MoveEye-ALARM» …)
rm push: chavazzin MW → MoveEye (cumonds curts dad iPhone: «MoveEye-ALARM» …)
+ push: nothing set up yet - main channel ntfy (new default)
de Push: noch nichts eingerichtet – Hauptkanal ntfy (neuer Standard)
fr push : rien de configuré – canal principal ntfy (nouveau standard)
it push: ancora niente configurato – canale principale ntfy (nuovo standard)
rm push: anc nagut endrizzà – chanal principal ntfy (nov standard)
+ push: notification type webhook (old default)
de Push: Art Webhook (alter Standard)
fr push : type webhook (ancien standard)
it push: tipo webhook (vecchio standard)
rm push: tip webhook (vegl standard)
+ push: {0}
de Push: {0}
fr push : {0}
it push: {0}
rm push: {0}
+ python3 -m venv failed - in a terminal once: sudo apt install python3-venv
de python3 -m venv ging nicht – einmal im Terminal: sudo apt install python3-venv
fr python3 -m venv a échoué – une fois dans un terminal : sudo apt install python3-venv
it python3 -m venv non è riuscito – una volta in un terminale: sudo apt install python3-venv
rm python3 -m venv n’è betg reussì – ina giada en in terminal: sudo apt install python3-venv
+ python3-smbus2
de python3-smbus2
fr python3-smbus2
it python3-smbus2
rm python3-smbus2
+ QR card
de QR-Karte
fr Carte QR
it Carta QR
rm Carta QR
+ QR card «{0}»
de QR-Karte «{0}»
fr carte QR «{0}»
it carta QR «{0}»
rm carta QR «{0}»
+ qrcard
de QR-Karte
fr carte QR
it carta QR
rm carta QR
+ quick
de schnell
fr rapide
it veloce
rm svelt
+ quiet hours
de Ruhezeit
fr heures calmes
it ore di quiete
rm uras da paus
+ radio
de Radio
fr radio
it radio
rm radio
+ radio bell {0} deleted by the administrator
de Funk-Glocke {0} vom Administrator gelöscht
fr sonnette radio {0} supprimée par l'administrateur
it campanello radio {0} eliminato dall'amministratore
rm stgella radio {0} stizzada da l'administratur
+ radio bell {0} learned ({1}, {2})
de Funk-Glocke {0} gelernt ({1}, {2})
fr sonnette radio {0} apprise ({1}, {2})
it campanello radio {0} appreso ({1}, {2})
rm stgella radio {0} emprendida ({1}, {2})
+ radio bell {0} rang
de Funk-Glocke {0} hat geläutet
fr la sonnette radio {0} a sonné
it il campanello radio {0} ha suonato
rm stgella radio {0} ha sunà
+ radio bell {a} at {b}
de Funk-Glocke {a} um {b}
fr sonnette radio {a} à {b}
it campanello radio {a} alle {b}
rm stgella radio {a} a las {b}
+ radio bell: learning started by the administrator
de Funk-Glocke: Lernen vom Administrator gestartet
fr sonnette radio : apprentissage lancé par l'administrateur
it campanello radio: apprendimento avviato dall'amministratore
rm stgella radio: emprender lantschà da l'administratur
+ radio bell: {0} {1}
de Funk-Glocke: {0} {1}
fr sonnette radio : {0} {1}
it campanello radio: {0} {1}
rm stgella radio: {0} {1}
+ read aloud
de Vorlesen
fr lecture à voix haute
it lettura ad alta voce
rm preleger
+ ready · {0} species
de bereit · {0} Arten
fr prêt · {0} espèces
it pronto · {0} specie
rm pront · {0} spezias
+ real
de echt
fr réel
it reale
rm real
+ reconnecting
de wird neu verbunden
fr reconnexion
it riconnessione
rm vegn colliada danovamain
+ Recording → {a}
de Aufnahme → {a}
fr Enregistrement → {a}
it Registrazione → {a}
rm Registraziun → {a}
+ recordings
de Aufnahmen
fr enregistrements
it registrazioni
rm registraziuns
+ recordings folder 2 GB -> 8 GB (drive {0} GB)
de Aufnahme-Ordner 2 GB → 8 GB (Laufwerk {0} GB)
fr dossier des enregistrements 2 Go → 8 Go (disque {0} Go)
it cartella delle registrazioni 2 GB → 8 GB (unità {0} GB)
rm ordinatur da las registraziuns 2 GB → 8 GB (unitad {0} GB)
+ records on its card
de nimmt auf ihrer Karte auf
fr enregistre sur sa carte
it registra sulla sua scheda
rm registrescha sin sia carta
+ records on the Pi (live picture)
de Aufnahme auf dem Pi (Livebild)
fr enregistrement sur le Pi (image en direct)
it registrazione sul Pi (immagine dal vivo)
rm registraziun sin il Pi (maletg live)
+ refreshed
de aufgefrischt
fr actualisée
it aggiornata
rm actualisada
+ refused
de abgelehnt
fr refusé
it rifiutato
rm refusà
+ refused (standard)
de abgelehnt (Standard)
fr refusée (standard)
it rifiutata (standard)
rm refusà (standard)
+ refused through the funnel: {a}
de durch den Funnel abgelehnt: {a}
fr refusé par le Funnel : {a}
it rifiutato tramite il Funnel: {a}
rm refusà tras il Funnel: {a}
+ refused: the invitation is full ({0} players)
de abgelehnt: die Einladung ist voll ({0} Mitspieler)
fr refusé : l'invitation est complète ({0} joueurs)
it rifiutato: l'invito è pieno ({0} giocatori)
rm refusà: l'invitaziun è plaina ({0} giugaders)
+ refused: {a}
de abgelehnt: {a}
fr refusé : {a}
it rifiutato: {a}
rm refusà: {a}
+ relay / light
de Relais / Licht
fr relais / lumière
it relè / luce
rm relais / glisch
+ Relay {0}
de Relais {0}
fr Relais {0}
it Relè {0}
rm Relais {0}
+ Relay {0}{1}
de Relais {0}{1}
fr Relais {0}{1}
it Relè {0}{1}
rm Relais {0}{1}
+ remote: {0}
de Fernzugriff: {0}
fr à distance : {0}
it remoto: {0}
rm a distanza: {0}
+ removed
de entfernt
fr supprimé
it rimosso
rm allontanà
+ removed in Tailscale
de in Tailscale entfernt
fr supprimé dans Tailscale
it rimosso in Tailscale
rm allontanà en Tailscale
+ reset
de zurückgestellt
fr réinitialisé
it ripristinato
rm mess enavos
+ Restart by the owner (fix)
de Neustart durch den Besitzer (Reparatur)
fr Redémarrage par le propriétaire (réparation)
it Riavvio dal proprietario (riparazione)
rm Restart tras il possessur (reparatura)
+ restored version {a} of
de Version {a} wiederhergestellt von
fr version {a} restaurée de
it versione {a} ripristinata di
rm versiun {a} restaurada da
+ return of the phone -> {0}
de Rückkehr des Handys → {0}
fr retour du téléphone → {0}
it ritorno del telefono → {0}
rm return dal telefonin → {0}
+ rights {0}
de Rechte {0}
fr droits {0}
it permessi {0}
rm dretgs {0}
+ role {0}
de Rolle {0}
fr rôle {0}
it ruolo {0}
rm rolla {0}
+ round trip 1-2-3-1
de im Kreis 1-2-3-1
fr en boucle 1-2-3-1
it giro 1-2-3-1
rm en rudè 1-2-3-1
+ rtmp
de RTMP
fr RTMP
it RTMP
rm RTMP
+ rule
de Regel
fr règle
it regola
rm regla
+ running
de läuft
fr en cours
it in corso
rm en curs
+ runs well
de läuft gut
fr fonctionne bien
it funziona bene
rm funcziuna bain
+ safety
de Sicherheit
fr sécurité
it sicurezza
rm segirezza
+ Samba is not installed
de Samba ist nicht installiert
fr Samba n’est pas installé
it Samba non è installato
rm Samba n’è betg installà
+ saved
de gespeichert
fr enregistré
it salvata
rm memorisà
+ scan
de Scan
fr scan
it scansione
rm scan
+ scene calm, more sensitive
de ruhiges Bild, empfindlicher
fr scène calme, plus sensible
it scena tranquilla, più sensibile
rm maletg quiet, pli sensibel
+ scene noise
de Bildrauschen
fr bruit de la scène
it rumore della scena
rm sgarar dal maletg
+ searching known networks …
de suche bekannte Netze …
fr recherche des réseaux connus …
it ricerca reti conosciute …
rm tschertga raits enconuschentas …
+ searching the target
de sucht das Ziel
fr cherche la cible
it cerca il bersaglio
rm tschertga la mira
+ sensitivity
de Empfindlichkeit
fr sensibilité
it sensibilità
rm sensibilitad
+ sensor
de Sensor
fr capteur
it sensore
rm sensur
+ sent as push
de als Push gesendet
fr envoyé en push
it inviato come push
rm tramess sco push
+ sent {0} (HTTP {1})
de gesendet {0} (HTTP {1})
fr envoyé {0} (HTTP {1})
it inviato {0} (HTTP {1})
rm tramess {0} (HTTP {1})
+ session
de Sitzung
fr session
it sessione
rm sesida
+ set
de gesetzt
fr défini
it impostato
rm definì
+ Setting up the browser tests failed - see the log.
de Einrichten der Browser-Tests fehlgeschlagen – siehe Protokoll.
fr La configuration des tests navigateur a échoué – voir le journal.
it Configurazione dei test del browser non riuscita – vedi il protocollo.
rm La configuraziun dals tests dal navigatur n’è betg reussida – vesair il protocol.
+ settings
de Einstellungen
fr réglages
it impostazioni
rm parameters
+ setup assistant
de Einrichtungs-Assistent
fr assistant de configuration
it assistente di configurazione
rm assistent d'endrizzar
+ short
de kurz
fr court
it breve
rm curt
+ shortcut
de Kurzbefehl
fr raccourci
it comando rapido
rm cumond curt
+ shortcut key -> app key «{0}» (only the shortcut addresses /k/, stored as hash)
de Kurzbefehl-Schlüssel → App-Schlüssel «{0}» (nur die Adressen /k/, als Hash gespeichert)
fr clé de raccourci → clé d'app «{0}» (seulement les adresses /k/, enregistrée comme hash)
it chiave comandi rapidi → chiave app «{0}» (solo gli indirizzi /k/, salvata come hash)
rm clav da cumonds curts → clav d'app «{0}» (mo las adressas /k/, memorisada sco hash)
+ show: HTTP {0}
de zeigen: HTTP {0}
fr afficher : HTTP {0}
it mostra: HTTP {0}
rm mussar: HTTP {0}
+ shown for everyone again
de wieder für alle sichtbar
fr de nouveau visible pour tous
it di nuovo visibile per tutti
rm puspè visibel per tuts
+ sicherung-{0}
de sicherung-{0}
fr sicherung-{0}
it sicherung-{0}
rm sicherung-{0}
+ silence
de Stille
fr silence
it silenzio
rm silenzi
+ simulation off
de Simulation aus
fr simulation désactivée
it simulazione spenta
rm simulaziun deactivada
+ simulation: only alarms
de Simulation: nur Alarme
fr simulation : seulement les alarmes
it simulazione: solo allarmi
rm simulaziun: mo alarms
+ simulator
de Simulator
fr simulateur
it simulatore
rm simulatur
+ simulator / PS5 bridge gone
de Simulator / PS5-Brücke weg
fr simulateur / pont PS5 absent
it simulatore / ponte PS5 assente
rm simulatur / punt PS5 davent
+ simulator week push -> weekly report ({a} simulator)
de Wochen-Push vom Simulator → Wochenbericht ({a} Simulator)
fr push hebdomadaire du simulateur → rapport hebdomadaire ({a} simulateur)
it push settimanale del simulatore → rapporto settimanale ({a} simulatore)
rm push emnil dal simulatur → rapport emnil ({a} simulatur)
+ simulator: MODE1 / prescaler lost (brown-out)
de Simulator: MODE1 / Teiler verloren (Spannungseinbruch)
fr simulateur : MODE1 / diviseur perdu (chute de tension)
it simulatore: MODE1 / divisore perso (calo di tensione)
rm simulatur: MODE1 / dividider pers (sbassada da la tensiun)
+ siren
de Sirene
fr sirène
it sirena
rm sirena
+ siren off
de Sirene aus
fr sirène arrêtée
it sirena spenta
rm sirena deactivada
+ Siren stopped at the device
de Sirene am Gerät gestoppt
fr Sirène arrêtée à l’appareil
it Sirena fermata sul dispositivo
rm Sirena fermada a l’apparat
+ sleep
de Schlafen
fr veille
it sospensione
rm durmir
+ Sleep until …
de Schlafen bis …
fr Veille jusqu'à …
it Sospendi fino a …
rm Durmir fin …
+ snooze over
de Schlummern vorbei
fr répétition terminée
it posticipo finito
rm durmigliar passà
+ somebody is home
de jemand ist zu Hause
fr quelqu'un est à la maison
it qualcuno è in casa
rm insatgi è a chasa
+ sound
de Ton
fr son
it suono
rm tun
+ SSD MobileNet V2
de SSD MobileNet V2
fr SSD MobileNet V2
it SSD MobileNet V2
rm SSD MobileNet V2
+ stands still
de steht still
fr immobile
it fermo
rm stat airi
+ start
de Start
fr démarrage
it avvio
rm start
+ start page
de Startseite
fr page d’accueil
it pagina iniziale
rm pagina d’entrada
+ started (Wi-Fi on {0}: {a} {1} {2}, preview on 127.0.0.1:{3})
de gestartet (WLAN an {0}: {a} {1} {2}, Vorschau auf 127.0.0.1:{3})
fr démarré (Wi-Fi sur {0} : {a} {1} {2}, aperçu sur 127.0.0.1:{3})
it avviato (Wi-Fi su {0}: {a} {1} {2}, anteprima su 127.0.0.1:{3})
rm partì (Wi-Fi sin {0}: {a} {1} {2}, prevista sin 127.0.0.1:{3})
+ started ({a}): {0}, cameras {1}
de gestartet ({a}): {0}, Kameras {1}
fr démarré ({a}) : {0}, caméras {1}
it avviato ({a}): {0}, camere {1}
rm partì ({a}): {0}, cameras {1}
+ station removed
de Sender entfernt
fr station supprimée
it stazione rimossa
rm emettur allontanà
+ steady walkers not passing
de gleichmässige Geher kommen nicht durch
fr les marcheurs réguliers ne passent pas
it chi cammina in modo regolare non passa
rm persunas che van regularmain na passan betg
+ steps without a change of the picture - blocked, at the end or camera not on the head?
de Schritte ohne Bildänderung – blockiert, am Anschlag oder Kamera nicht auf dem Kopf?
fr étapes sans changement d’image – bloqué, en butée ou caméra pas sur la tête ?
it passi senza cambio d’immagine – bloccato, a fine corsa o telecamera non sulla testa?
rm pass senza midada dal maletg – blocà, a la fin u camera betg sin il chau?
+ stitcher
de Zusammensetzer
fr assembleur
it unione immagini
rm metter ensemen
+ stopped
de gestoppt
fr arrêté
it fermato
rm fermà
+ stopped ({a})
de gestoppt ({a})
fr arrêté ({a})
it fermato ({a})
rm fermà ({a})
+ stricter - a person only after hits in a row
de strenger – Person erst nach mehreren Treffern nacheinander
fr plus strict – une personne seulement après plusieurs détections de suite
it più severo – una persona solo dopo più rilevamenti di fila
rm pli sever – ina persuna pir suenter pliras renconuschientschas
+ strong wind measured: {0} km/h - secure the awning and the tent.
de starker Wind gemessen: {0} km/h – Vorzelt und Zelt sichern.
fr vent fort mesuré : {0} km/h – attache l'auvent et la tente.
it vento forte misurato: {0} km/h – assicura la veranda e la tenda.
rm ferm vent mesirà: {0} km/h – segirar la tenda ed il baldachin.
+ submission failed
de Einsenden fehlgeschlagen
fr envoi échoué
it invio fallito
rm tramessa betg reussida
+ switch
de Schalter
fr interrupteur
it interruttore
rm interruptur
+ switched OFF
de AUSGESCHALTET
fr DÉSACTIVÉ
it SPENTO
rm DEACTIVÀ
+ switched off
de aus
fr désactivé
it spento
rm deactivà
+ switched off by hand
de von Hand ausgeschaltet
fr désactivé à la main
it spento a mano
rm deactivà a maun
+ switched on
de eingeschaltet
fr activé
it attivato
rm activà
+ switching off with the button is switched off (settings)
de Ausschalten mit der Taste ist ausgeschaltet (Einstellungen)
fr désarmer avec le bouton est désactivé (réglages)
it disattivare con il tasto è disattivato (impostazioni)
rm stizzar cun il buttun è deactivà (configuraziuns)
+ switching on with the button is switched off (settings)
de Einschalten mit der Taste ist ausgeschaltet (Einstellungen)
fr armer avec le bouton est désactivé (réglages)
it attivare con il tasto è disattivato (impostazioni)
rm envidar cun il buttun è deactivà (configuraziuns)
+ sys
de System
fr système
it sistema
rm sistem
+ systemctl disable failed
de systemctl disable fehlgeschlagen
fr échec de systemctl disable
it systemctl disable non riuscito
rm systemctl disable betg reussì
+ systemctl enable failed
de systemctl enable fehlgeschlagen
fr échec de systemctl enable
it systemctl enable non riuscito
rm systemctl enable betg reussì
+ taken over
de übernommen
fr repris
it adottato
rm surpiglià
+ taken over by the {a}
de übernommen von {a}
fr repris par {a}
it ripreso da {a}
rm surpiglià da {a}
+ taken over: {0}
de übernommen: {0}
fr repris : {0}
it ripreso: {0}
rm surpiglià: {0}
+ tamper
de Sabotage
fr sabotage
it sabotaggio
rm sabotascha
+ target gone - waiting
de Ziel weg – wartet
fr cible partie – attend
it bersaglio perso – aspetta
rm mira davent – spetga
+ Target not found again - camera assistant off
de Ziel nicht mehr gefunden – Kamera-Assistent aus
fr Cible introuvable – assistant caméra arrêté
it Obiettivo non ritrovato – assistente camera spento
rm La mira n’è betg vegnida chattada – assistent da camera deactivà
+ task
de Aufgabe
fr tâche
it compito
rm incumbensa
+ task done
de fertig
fr mission accomplie
it compito svolto
rm incumbensa ademplida
+ test
de Test
fr test
it test
rm test
+ test run
de Testlauf
fr test
it test
rm test
+ The AI got stuck again and again
de Die KI blieb immer wieder hängen
fr L’IA se bloquait encore et encore
it L’IA si bloccava di continuo
rm L’IA è adina puspè restada pendida
+ the AI saw the person twice in a row
de die KI sah die Person zweimal nacheinander
fr l'IA a vu la personne deux fois de suite
it l'IA ha visto la persona due volte di fila
rm l'IA ha vesì la persuna duas giadas ina suenter l'autra
+ the air pressure falls fast ({0} hPa / 3 h) - strong wind or a thunderstorm may come. Secure the awning and the tent.
de der Luftdruck fällt schnell ({0} hPa / 3 h) – starker Wind oder ein Gewitter kann kommen. Vorzelt und Zelt sichern.
fr la pression baisse vite ({0} hPa / 3 h) – vent fort ou orage possible. Attache l'auvent et la tente.
it la pressione cala in fretta ({0} hPa / 3 h) – può arrivare vento forte o un temporale. Assicura la veranda e la tenda.
rm la pressiun da l'aria croda svelt ({0} hPa / 3 h) – ferm vent u in urizi po vegnir. Segirar la tenda ed il baldachin.
+ the autostart service still has an older unit file ({a}) - the next start of the Pi may bring an older version. Run once: sudo {0} {1} --install-service
de der Autostart-Dienst hat noch eine ältere Datei ({a}) – der nächste Start des Pi bringt vielleicht eine ältere Version. Einmal ausführen: sudo {0} {1} --install-service
fr le service de démarrage auto a encore un ancien fichier ({a}) – le prochain démarrage du Pi peut ramener une ancienne version. Lancer une fois : sudo {0} {1} --install-service
it il servizio di avvio automatico ha ancora un vecchio file ({a}) – il prossimo avvio del Pi può riportare una versione vecchia. Eseguire una volta: sudo {0} {1} --install-service
rm il servetsch d'autostart ha anc ina datoteca pli veglia ({a}) – il proxim start dal Pi po purtar ina versiun pli veglia. Exequir ina giada: sudo {0} {1} --install-service
+ the backup arrived damaged
de die Sicherung kam beschädigt an
fr la sauvegarde est arrivée endommagée
it il backup è arrivato danneggiato
rm la copia da segirezza è arrivada donnegiada
+ the backup copy was used
de die Sicherungskopie wurde benutzt
fr la copie de sauvegarde a été utilisée
it è stata usata la copia di backup
rm la copia da segirezza è vegnida duvrada
+ the Bluetooth box is not connected
de die Bluetooth-Box ist nicht verbunden
fr l’enceinte Bluetooth n’est pas connectée
it la cassa Bluetooth non è collegata
rm la box Bluetooth n’è betg colliada
+ the box could not switch to hands-free (HFP)
de die Box liess sich nicht auf Freisprechen (HFP) umschalten
fr l’enceinte n’a pas pu passer en mains libres (HFP)
it la cassa non è passata al vivavoce (HFP)
rm la box n’ha betg pudì midar sin tschantschar senza maun (HFP)
+ the box has no hands-free profile (HFP) - its microphone cannot be used
de die Box kann kein Freisprechen (HFP) – ihr Mikrofon geht nicht
fr l’enceinte n’a pas de mode mains libres (HFP) – son micro ne marche pas
it la cassa non ha il vivavoce (HFP) – il suo microfono non funziona
rm la box n’ha nagin profil da tschantschar senza maun (HFP) – ses microfon na funcziuna betg
+ The camera loop hung
de Die Kamera-Schleife hing
fr La boucle caméra était bloquée
it Il ciclo della telecamera era bloccato
rm La cirquitaziun da la camera pendeva
+ The cloud service does not answer - check the network. ({0})
de Der Cloud-Dienst antwortet nicht – Netz prüfen. ({0})
fr Le service cloud ne répond pas – vérifier le réseau. ({0})
it Il servizio cloud non risponde – controllare la rete. ({0})
rm Il servetsch da la cloud na respunda betg – controllar la rait. ({0})
+ the controller at the Pi took over
de der Controller am Pi hat übernommen
fr la manette du Pi a pris le relais
it il controller sul Pi è subentrato
rm il controller vi dal Pi ha surpiglià
+ The digital backpack is full
de Der Digitale Rucksack ist voll
fr Le sac à dos numérique est plein
it Lo zaino digitale è pieno
rm Il satgados digital è plain
+ the digital backpack was switched off
de der Digitale Rucksack wurde ausgeschaltet
fr le sac à dos numérique a été désactivé
it lo zaino digitale è stato spento
rm il satgados digital è vegnì deactivà
+ the direct address answers again - directly
de die direkte Adresse antwortet wieder – direkt
fr l'adresse directe répond de nouveau – en direct
it l'indirizzo diretto risponde di nuovo – diretto
rm l'adressa directa respunda puspè – direct
+ the direct address does not answer, it is also at the tunnel - through the tunnel
de die direkte Adresse antwortet nicht, er ist auch am Tunnel – durch den Tunnel
fr l'adresse directe ne répond pas, il est aussi au tunnel – par le tunnel
it l'indirizzo diretto non risponde, è anche al tunnel – tramite il tunnel
rm l'adressa directa na respunda betg, el è era vi dal tunnel – tras il tunnel
+ the download is not a ZIP: {0}
de das Heruntergeladene ist kein ZIP: {0}
fr le téléchargement n'est pas un ZIP : {0}
it il download non è uno ZIP: {0}
rm la datoteca chargiada n'è betg in ZIP: {0}
+ the game closed the connection
de das Spiel hat die Verbindung geschlossen
fr le jeu a fermé la connexion
it il gioco ha chiuso la connessione
rm il gieu ha serrà la connexiun
+ the game refused the connection
de das Spiel hat die Verbindung abgelehnt
fr le jeu a refusé la connexion
it il gioco ha rifiutato la connessione
rm il gieu ha refusà la connexiun
+ the GoPro did not start recording
de die GoPro hat die Aufnahme nicht gestartet
fr la GoPro n'a pas démarré l'enregistrement
it la GoPro non ha avviato la registrazione
rm la GoPro n'ha betg cumenzà la registraziun
+ The installation script ran, but claude is not found.
de Das Installationsskript lief, aber claude wird nicht gefunden.
fr Le script d’installation a tourné, mais claude est introuvable.
it Lo script di installazione è stato eseguito, ma claude non si trova.
rm Il script d’installaziun è ì, ma claude na vegn betg chattà.
+ The installation script reported an error - see the log.
de Das Installationsskript hat einen Fehler gemeldet – siehe Protokoll.
fr Le script d’installation a signalé une erreur – voir le journal.
it Lo script di installazione ha segnalato un errore – vedi il protocollo.
rm Il script d’installaziun ha annunzià ina errur – vesair il protocol.
+ The installation took longer than 10 minutes - stopped.
de Die Installation dauerte länger als 10 Minuten – abgebrochen.
fr L’installation a duré plus de 10 minutes – arrêtée.
it L’installazione è durata più di 10 minuti – interrotta.
rm L’installaziun ha durà dapli che 10 minutas – interrutta.
+ the label file has {0} lines, the model {1} outputs
de die Namens-Datei hat {0} Zeilen, das Modell {1} Ausgänge
fr le fichier de noms a {0} lignes, le modèle {1} sorties
it il file dei nomi ha {0} righe, il modello {1} uscite
rm la datoteca dals nums ha {0} lingias, il model {1} sortidas
+ the last invitation expired or was revoked
de die letzte Einladung ist abgelaufen oder zurückgezogen
fr la dernière invitation a expiré ou a été retirée
it l’ultimo invito è scaduto o è stato ritirato
rm l’ultima invitaziun è scadida u retratga
+ the microphone of the box could not be opened
de das Mikrofon der Box liess sich nicht öffnen
fr impossible d’ouvrir le micro de l’enceinte
it impossibile aprire il microfono della cassa
rm il microfon da la box n’ha betg pudì vegnir avert
+ the microphone of the box did not appear
de das Mikrofon der Box ist nicht erschienen
fr le micro de l’enceinte n’est pas apparu
it il microfono della cassa non è comparso
rm il microfon da la box n’è betg cumparì
+ the mode ended
de der Modus ist zu Ende
fr le mode est terminé
it la modalità è finita
rm il modus è terminà
+ the program stops
de das Programm endet
fr le programme s'arrête
it il programma si ferma
rm il program sa ferma
+ The storage cannot be written to ({0}).
de Der Speicher ist nicht beschreibbar ({0}).
fr Le stockage n'est pas inscriptible ({0}).
it La memoria non è scrivibile ({0}).
rm La memoria n'è betg scrivibla ({0}).
+ the system service can only be switched off with sudo: sudo systemctl disable motionwatch
de der Systemdienst lässt sich nur mit sudo ausschalten: sudo systemctl disable motionwatch
fr le service système ne peut être désactivé qu'avec sudo : sudo systemctl disable motionwatch
it il servizio di sistema si può disattivare solo con sudo: sudo systemctl disable motionwatch
rm il servetsch dal sistem sa lascha deactivar mo cun sudo: sudo systemctl disable motionwatch
+ the time is over
de die Zeit ist um
fr le temps est écoulé
it il tempo è scaduto
rm il temp è passà
+ the tunnel is gone - directly
de der Tunnel ist weg – direkt
fr le tunnel est parti – en direct
it il tunnel non c'è più – diretto
rm il tunnel è davent – direct
+ The web page did not answer
de Die Webseite antwortete nicht
fr La page web ne répondait pas
it La pagina web non rispondeva
rm La pagina web na respundeva betg
+ theme
de Farben
fr thème
it tema
rm tema
+ thermal camera
de Wärmebildkamera
fr caméra thermique
it termocamera
rm camera termica
+ thermal camera (fog: the camera sees little, 411)
de Wärmebild (Nebel: die Kamera sieht wenig, 411)
fr caméra thermique (brouillard : la caméra voit peu, 411)
it termocamera (nebbia: la camera vede poco, 411)
rm camera termica (brentina: la camera vesa pauc, 411)
+ thermal camera (the AI is off)
de Wärmebild (die KI ist aus)
fr caméra thermique (l'IA est désactivée)
it termocamera (l'IA è spenta)
rm camera termica (l'IA è deactivada)
+ thermal camera check: restart by hand
de Wärmebild prüfen: Neustart von Hand
fr contrôle caméra thermique : redémarrage à la main
it controllo termocamera: riavvio a mano
rm controlla camera termica: restart a maun
+ thermal camera runs along by day too
de die Wärmebildkamera läuft auch am Tag mit
fr la caméra thermique fonctionne aussi le jour
it la termocamera funziona anche di giorno
rm la camera termica curra era durant il di
+ thermal check
de Wärmebild prüfen
fr contrôle thermique
it controllo termocamera
rm controlla termica
+ thermal confirmation at night switched on{a}
de Bestätigung durch das Wärmebild in der Nacht eingeschaltet{a}
fr confirmation thermique la nuit activée{a}
it conferma termica di notte attivata{a}
rm conferma termica la notg activada{a}
+ This file is a program or script - not accepted.
de Diese Datei ist ein Programm oder Skript – nicht angenommen.
fr Ce fichier est un programme ou un script – refusé.
it Questo file è un programma o uno script – non accettato.
rm Questa datoteca è in program u script – betg acceptada.
+ this GoPro way cannot record on the card
de dieser GoPro-Weg kann nicht auf der Karte aufnehmen
fr cette voie GoPro ne peut pas enregistrer sur la carte
it questa via GoPro non può registrare sulla scheda
rm questa via da la GoPro na po betg registrar sin la carta
+ this storage cannot link files (FAT / exFAT) - use the memory card or a drive with ext4
de dieser Speicher kann keine Verknüpfungen (FAT / exFAT) – Speicherkarte oder ein Laufwerk mit ext4 nehmen
fr ce stockage ne sait pas lier des fichiers (FAT / exFAT) – utilise la carte mémoire ou un disque en ext4
it questa memoria non può collegare file (FAT / exFAT) – usa la scheda di memoria o un disco con ext4
rm questa memoria na po betg colliar datotecas (FAT / exFAT) – piglia la carta da memoria u in disc cun ext4
+ thorough
de gründlich
fr approfondi
it approfondito
rm profund
+ tier
de Tier
fr animal
it animale
rm animal
+ Tilt
de Neigung
fr Tilt
it Inclinazione
rm Tilt
+ time
de Zeit
fr temps
it tempo
rm temp
+ time is up
de Zeit ist um
fr temps écoulé
it tempo scaduto
rm temp è passà
+ time limit reached - stopped
de Zeitlimit erreicht – gestoppt
fr limite de temps atteinte – arrêté
it limite di tempo raggiunto – fermato
rm limita da temp cuntanschida – fermà
+ time {a}
de Zeit {a}
fr heure {a}
it orario {a}
rm temp {a}
+ time-lapse picture {0}: {1}
de Zeitraffer-Bild {0}: {1}
fr image timelapse {0} : {1}
it immagine timelapse {0}: {1}
rm maletg da timelapse {0}: {1}
+ time-lapse {0}: {1}
de Zeitraffer {0}: {1}
fr timelapse {0} : {1}
it timelapse {0}: {1}
rm timelapse {0}: {1}
+ timelapse
de Zeitraffer
fr timelapse
it timelapse
rm timelapse
+ timelapse panorama
de Zeitraffer-Panorama
fr panorama timelapse
it panorama timelapse
rm panorama da timelapse
+ timelapse: one video per day switched on
de Zeitraffer: ein Video pro Tag eingeschaltet
fr timelapse : une vidéo par jour activée
it timelapse: un video al giorno attivato
rm timelapse: in video per di activà
+ tlp_
de tlp_
fr tlp_
it tlp_
rm tlp_
+ tls_
de tls_
fr tls_
it tls_
rm tls_
+ too big for one file: {0}
de zu gross für eine Datei: {0}
fr trop grand pour un fichier : {0}
it troppo grande per un file: {0}
rm memia grond per ina datoteca: {0}
+ too hot ({0} °C)
de zu heiss ({0} °C)
fr trop chaud ({0} °C)
it troppo caldo ({0} °C)
rm memia chaud ({0} °C)
+ too little free memory ({0} MB)
de zu wenig freier Arbeitsspeicher ({0} MB)
fr trop peu de mémoire libre ({0} Mo)
it troppa poca memoria libera ({0} MB)
rm memia pauca memoria libra ({0} MB)
+ too long
de zu lang
fr trop long
it troppo lungo
rm memia lung
+ Too many files - delete old ones first.
de Zu viele Dateien – zuerst alte löschen.
fr Trop de fichiers – supprime d’abord les anciens.
it Troppi file – elimina prima quelli vecchi.
rm Memia bleras datotecas – l’emprim stizzar las veglias.
+ too many requests
de zu viele Anfragen
fr trop de requêtes
it troppe richieste
rm memia bleras dumondas
+ too much data from the guest - disconnected
de zu viele Daten vom Gast – getrennt
fr trop de données de l'invité – déconnecté
it troppi dati dall'ospite – disconnesso
rm memia bleras datas dal giast – deconnectà
+ tool mode
de Werkzeug-Modus
fr mode outil
it modalità strumenti
rm modus d'utensils
+ tour.json not written ({0})
de tour.json nicht geschrieben ({0})
fr tour.json non écrit ({0})
it tour.json non scritto ({0})
rm tour.json betg scrit ({0})
+ try again
de nochmals versuchen
fr réessayer
it riprovare
rm empruvar danovamain
+ tts
de Sprache
fr voix
it voce
rm vusch
+ undo
de rückgängig
fr annuler
it annulla
rm revocar
+ unknown
de unbekannt
fr inconnu
it sconosciuto
rm nunenconuschent
+ unknown (HTTP {0})
de unbekannt (HTTP {0})
fr inconnu (HTTP {0})
it sconosciuto (HTTP {0})
rm nunenconuschent (HTTP {0})
+ unknown link
de unbekannter Link
fr lien inconnu
it link sconosciuto
rm colliaziun nunenconuschenta
+ unknown mode {0} -> own settings
de unbekannter Modus {0} → eigene Einstellungen
fr mode inconnu {0} → propres réglages
it modalità sconosciuta {0} → impostazioni proprie
rm modus nunenconuschent {0} → agens parameters
+ until {0}
de bis {0}
fr jusqu'à {0}
it fino a {0}
rm fin {0}
+ until {a}
de bis {a}
fr jusqu'à {a}
it fino a {a}
rm fin {a}
+ upload key wrong
de Schlüssel zum Hochladen falsch
fr mauvaise clé d'envoi
it chiave di caricamento errata
rm clav per chargiar si faussa
+ url:{0}
de url:{0}
fr url:{0}
it url:{0}
rm url:{0}
+ USB
de USB
fr USB
it USB
rm USB
+ usb
de USB
fr USB
it USB
rm USB
+ USB: {0}
de USB: {0}
fr USB: {0}
it USB: {0}
rm USB: {0}
+ very quiet scene
de sehr ruhiges Bild
fr scène très calme
it scena molto tranquilla
rm maletg fitg quiet
+ visitor page
de Besucherseite
fr page visiteurs
it pagina visitatori
rm pagina per visitaders
+ wake-up alarm
de Wecker
fr réveil
it sveglia
rm svegliarin
+ wake-up alarm off
de Wecker aus
fr réveil arrêté
it sveglia spenta
rm svegliarin deactivà
+ wake-up alarm: no sound
de Wecker: kein Ton
fr réveil : pas de son
it sveglia: nessun suono
rm svegliarin: nagin tun
+ walk test
de Gehtest
fr test de marche
it test di camminata
rm test da chaminar
+ walking
de läuft
fr marche
it cammina
rm va a pe
+ walks there
de läuft dort
fr marche là
it cammina lì
rm va là
+ warm
de warmer Körper
fr corps chaud
it corpo caldo
rm corp chaud
+ watch
de Wachsam
fr Vigilant
it Vigile
rm Vigilant
+ web
de Web
fr Web
it Web
rm Web
+ web space full
de Speicherplatz voll
fr espace web plein
it spazio web pieno
rm spazi web plain
+ web test
de Test im Browser
fr test dans le navigateur
it prova nel browser
rm test en il navigatur
+ web {0}
de Web {0}
fr web {0}
it web {0}
rm web {0}
+ web {a}
de Web {a}
fr web {a}
it web {a}
rm web {a}
+ white
de weiss
fr blanc
it bianco
rm alv
+ White light
de Weisses Licht
fr Lumière blanche
it Luce bianca
rm Glisch alva
+ white light {0}
de weisses Licht {0}
fr lumière blanche {0}
it luce bianca {0}
rm glisch alva {0}
+ Wi-Fi
de WLAN
fr Wi-Fi
it Wi-Fi
rm WLAN
+ Wi-Fi {0} dBm
de WLAN {0} dBm
fr Wi-Fi {0} dBm
it Wi-Fi {0} dBm
rm Wi-Fi {0} dBm
+ Wi-Fi: {a}
de WLAN: {a}
fr Wi-Fi : {a}
it Wi-Fi: {a}
rm Wi-Fi: {a}
+ wide panorama
de breites Panorama
fr panorama large
it panorama ampio
rm panorama lad
+ window
de Fenster
fr fenêtre
it finestra
rm fanestra
+ Window (this computer)
de Fenster (dieser Computer)
fr Fenêtre (cet ordinateur)
it Finestra (questo computer)
rm Fanestra (quest computer)
+ window closed or crashed
de Fenster geschlossen oder abgestürzt
fr fenêtre fermée ou plantage
it finestra chiusa o arresto anomalo
rm fanestra serrada u collaps
+ window Morse
de Fenster Morse
fr fenêtre Morse
it finestra Morse
rm fanestra Morse
+ window to the past
de Zeitfenster
fr fenêtre sur le passé
it finestra sul passato
rm fanestra en il passà
+ with
de mit
fr avec
it con
rm cun
+ with the EMERGENCY CODE
de mit dem NOTFALL-CODE
fr avec le CODE D’URGENCE
it con il CODICE D’EMERGENZA
rm cun il CODE D’URGENZA
+ with {0} files
de mit {0} Dateien
fr avec {0} fichiers
it con {0} file
rm cun {0} datotecas
+ without
de ohne
fr sans
it senza
rm senza
+ work folder
de Arbeitsordner
fr dossier de travail
it cartella di lavoro
rm ordinatur da lavur
+ worker: {0}
de Ablauf: {0}
fr processus : {0}
it processo: {0}
rm process: {0}
+ workshop
de Werkstatt
fr atelier
it officina
rm lavuratori
+ xvfb
de xvfb
fr xvfb
it xvfb
rm xvfb
+ yes
de ja
fr oui
it sì
rm gea
+ your device is back
de dein Gerät ist zurück
fr ton appareil est de retour
it il tuo dispositivo è tornato
rm tes apparat è enavos
+ your device is gone
de dein Gerät ist weg
fr ton appareil est parti
it il tuo dispositivo è via
rm tes apparat è davent
+ {0} / {1} Mbit/s, ping {2} ms
de {0} / {1} Mbit/s, Ping {2} ms
fr {0} / {1} Mbit/s, ping {2} ms
it {0} / {1} Mbit/s, ping {2} ms
rm {0} / {1} Mbit/s, ping {2} ms
+ {0} exit {1}
de {0} exit {1}
fr {0} exit {1}
it {0} exit {1}
rm {0} exit {1}
+ {0} false blobs/min
de {0} falsche Flecken/Min.
fr {0} fausses taches/min
it {0} macchie false/min
rm {0} fauss flatgs/min
+ {0} GPIO {1}
de {0} GPIO {1}
fr {0} GPIO {1}
it {0} GPIO {1}
rm {0} GPIO {1}
+ {0} has no tkinter (sudo apt install python3-tk)
de {0} hat kein tkinter (sudo apt install python3-tk)
fr {0} n'a pas tkinter (sudo apt install python3-tk)
it {0} non ha tkinter (sudo apt install python3-tk)
rm {0} n'ha nagin tkinter (sudo apt install python3-tk)
+ {0} MB free
de {0} MB frei
fr {0} Mo libres
it {0} MB liberi
rm {0} MB libers
+ {0} servo, own pulses -> 1000-2000 µs
de Servo {0}, eigene Impulse → 1000-2000 µs
fr servo {0}, propres impulsions → 1000-2000 µs
it servo {0}, impulsi propri → 1000-2000 µs
rm servo {0}, agens impuls → 1000-2000 µs
+ {0} V UNDER-VOLTAGE
de {0} V UNTERSPANNUNG
fr {0} V SOUS-TENSION
it {0} V SOTTOTENSIONE
rm {0} V SUTTENSIUN
+ {0} {1} picture(s)
de {0} {1} Bild(er)
fr {0} {1} image(s)
it {0} {1} immagine/i
rm {0} {1} maletg(s)
+ {0}-weiter
de {0}-weiter
fr {0}-weiter
it {0}-weiter
rm {0}-weiter
+ {0}/erledigt
de {0}/erledigt
fr {0}/erledigt
it {0}/erledigt
rm {0}/erledigt
+ {0}: {a} {1}° → {2}°, head stays at {3}°
de {0}: {a} {1}° → {2}°, der Kopf bleibt bei {3}°
fr {0} : {a} {1}° → {2}°, la tête reste à {3}°
it {0}: {a} {1}° → {2}°, la testa resta a {3}°
rm {0}: {a} {1}° → {2}°, il chau resta tar {3}°
+ {0}× clapped
de {0}× geklatscht
fr {0} claquements
it {0}× battito
rm {0}× battì ils mauns
+ {a} after {0} s ({1} KB to the guest, {2} KB from the guest)
de {a} nach {0} s ({1} KB zum Gast, {2} KB vom Gast)
fr {a} après {0} s ({1} Ko vers l'invité, {2} Ko de l'invité)
it {a} dopo {0} s ({1} KB all'ospite, {2} KB dall'ospite)
rm {a} suenter {0} s ({1} KB al giast, {2} KB dal giast)
+ {a} GPIO {0} -> {b}
de {a} GPIO {0} → {b}
fr {a} GPIO {0} → {b}
it {a} GPIO {0} → {b}
rm {a} GPIO {0} → {b}
+ {a}-weiter
de {a}-weiter
fr {a}-weiter
it {a}-weiter
rm {a}-weiter
+ {a}: {0}° -> own ({1}°, {2}-{3} µs)
de {a}: {0}° → eigene Werte ({1}°, {2}-{3} µs)
fr {a} : {0}° → valeurs propres ({1}°, {2}-{3} µs)
it {a}: {0}° → valori propri ({1}°, {2}-{3} µs)
rm {a}: {0}° → agens valurs ({1}°, {2}-{3} µs)
+ {a}: «{0}» -> std
de {a}: «{0}» → Standard
fr {a} : «{0}» → standard
it {a}: «{0}» → standard
rm {a}: «{0}» → standard
+ {a}submission failed: {0}
de {a}Einsenden fehlgeschlagen: {0}
fr {a}échec de l'envoi : {0}
it {a}invio non riuscito: {0}
rm {a}trametter betg reussì: {0}
"""

_HX_PRT = {
    "Tap an entry: original (English), as in the file": (
        "Eintrag antippen: Original (Englisch), wie in der Datei", "Toucher une entrée : original (anglais), comme dans le fichier",
        "Tocca una voce: originale (inglese), come nel file", "Tutgar in'endataziun: original (englais), sco en la datoteca"),
}
hx_register(_HX_PRT)

HELP_PRT = {
    "de": '<li id="protokoll-sprache-help"><b>📜 Protokoll in deiner Sprache (ab 5.23.0):</b> Die Seite «Protokoll», das Protokoll im Pi-Fenster und die '
          'Zeile mit dem letzten Push-Grund zeigen ihre Einträge in der gewählten Sprache. Ein Tipp auf einen Eintrag zeigt darunter das englische '
          'Original. Gespeichert und heruntergeladen wird immer das Original. Die Suche findet Wörter in deiner Sprache und im Original. Namen und '
          'technische Fehlertexte bleiben, wie sie sind; was MoveEye noch nicht übersetzen kann, steht im Original.</li>',
    "en": '<li id="protokoll-sprache-help"><b>📜 Log in your language (from 5.23.0):</b> The «Log» page, the log in the window on the Pi and the line with '
          'the last push reason show their entries in the chosen language. A tap on an entry shows the English original below it. The original is '
          'always what is stored and downloaded. The search finds words in your language and in the original. Names and technical error texts stay '
          'as they are; what MoveEye cannot translate yet is shown in the original.</li>',
    "fr": '<li id="protokoll-sprache-help"><b>📜 Journal dans ta langue (dès 5.23.0) :</b> la page « Journal », le journal dans la fenêtre du Pi et la ligne '
          'avec le dernier motif push affichent leurs entrées dans la langue choisie. Toucher une entrée montre l’original anglais en dessous. C’est '
          'toujours l’original qui est enregistré et téléchargé. La recherche trouve les mots dans ta langue et dans l’original. Les noms et les '
          'textes d’erreur techniques restent tels quels ; ce que MoveEye ne sait pas encore traduire apparaît dans l’original.</li>',
    "it": '<li id="protokoll-sprache-help"><b>📜 Registro nella tua lingua (da 5.23.0):</b> la pagina «Registro», il registro nella finestra del Pi e la riga '
          'con l’ultimo motivo push mostrano le voci nella lingua scelta. Toccando una voce appare sotto l’originale inglese. Si salva e si scarica '
          'sempre l’originale. La ricerca trova parole nella tua lingua e nell’originale. I nomi e i testi tecnici di errore restano come sono; '
          'ciò che MoveEye non sa ancora tradurre appare in originale.</li>',
    "rm": '<li id="protokoll-sprache-help"><b>📜 Protocol en tia lingua (a partir da 5.23.0):</b> la pagina «Protocol», il protocol en la fanestra dal Pi e la '
          'lingia cun l’ultim motiv da push mussan lur endataziuns en la lingua tschernida. In tip sin in’endataziun mussa sutvart l’original englais. '
          'Memorisà e chargià giu vegn adina l’original. La tschertga chatta pleds en tia lingua ed en l’original. Nums e texts d’errur tecnics '
          'restan sco quai ch’els èn; quai che MoveEye na po anc betg translatar, stat en l’original.</li>',
}


def _help_prt(doc, lang):
    """the paragraph right after the one about the event log («📜»)"""
    i = doc.find("<li><b>📜")
    j = doc.find("</li>", i)
    return doc if i < 0 or j < 0 or 'id="protokoll-sprache-help"' in doc else doc[:j + 5] + HELP_PRT[lang] + doc[j + 5:]


_hp_en_prt = HELP_PAGE.find('<div lang="en">') if isinstance(HELP_PAGE, str) else -1
if _hp_en_prt > 0:
    HELP_PAGE = _help_prt(HELP_PAGE[:_hp_en_prt], "de") + _help_prt(HELP_PAGE[_hp_en_prt:], "en")
for _L in ("fr", "it", "rm"):
    if isinstance(HELP_X, dict) and HELP_X.get(_L):
        HELP_X[_L] = _help_prt(HELP_X[_L], _L)

PRT_PY = r'''
PRT_SPR = ("de", "fr", "it", "rm")
PRT_SLOT = re.compile(r"\{(\w+)\}")
PRT = {"lock": threading.Lock(), "idx": {}, "cache": {}, "tab": None}
PRT_CACHE_N = 6000
PRT_JOINTS = (" · ", "; ", ", ")


def prt_table():
    """PRT_TAB -> [(part?, pattern, [de, fr, it, rm])], read once"""
    if PRT["tab"] is None:
        out, cur = [], None
        for z in PRT_TAB.split("\n"):
            if z[:2] in ("= ", "+ "):
                cur = (z[0] == "+", z[2:], ["", "", "", ""]); out.append(cur)
            elif cur is not None and z[:2] in PRT_SPR and z[2:3] == " ":
                cur[2][PRT_SPR.index(z[:2])] = z[3:]
        PRT["tab"] = out
    return PRT["tab"]


class PrtSet:
    """the patterns of one kind (whole lines or parts) in one language: exact texts, patterns by their fixed start, the rest"""
    def __init__(self):
        self.exact, self.pre, self.free, self.lens = {}, {}, [], ()

    def add(self, key, val):
        toks = PRT_SLOT.split(key)                         # text, slot, text, slot … text
        if len(toks) == 1:
            self.exact[key] = val
            return
        lits, groups = [toks[0]], []
        for i in range(1, len(toks), 2):
            if i > 1 and toks[i - 1] == "":
                groups[-1].append(toks[i])                 # neighbours without text between: one group, divided later
            else:
                groups.append([toks[i]])
            if toks[i + 1] or i + 2 >= len(toks):
                lits.append(toks[i + 1])
        e = [sum(len(x) for x in lits), lits, groups, PRT_SLOT.split(val), None]
        if lits[0]:
            self.pre.setdefault(lits[0], []).append(e)
        else:
            self.free.append(e)

    def done(self):
        for v in list(self.pre.values()) + [self.free]:
            v.sort(key=lambda e: (-e[0], sum(x.isdigit() for g in e[2] for x in g)))   # the most fixed text first, then the one with more parts
        self.lens = tuple(sorted({len(k) for k in self.pre}, reverse=True))
        return self

    def match(self, s):
        """(entry, values of the groups) or None"""
        n = len(s)
        for ln in self.lens:
            if ln <= n:
                es = self.pre.get(s[:ln])
                if es:
                    for e in es:
                        r = self._try(e, s)
                        if r is not None:
                            return e, r
        for e in self.free:
            r = self._try(e, s)
            if r is not None:
                return e, r
        return None

    @staticmethod
    def _try(e, s):
        lits = e[1]
        if not s.endswith(lits[-1]):
            return None
        for x in lits[1:-1]:
            if x not in s:
                return None
        if e[4] is None:
            e[4] = re.compile("(.*?)".join(re.escape(x) for x in lits[:-1]) + "(.*)" + re.escape(lits[-1]), re.S)
        m = e[4].fullmatch(s)
        return m.groups() if m else None


def prt_index(lang):
    with PRT["lock"]:
        ix = PRT["idx"].get(lang)
        if ix is None:
            i = PRT_SPR.index(lang)
            whole, parts = PrtSet(), PrtSet()
            for part, key, vals in prt_table():
                v = vals[i] or (vals[0] if lang == "rm" else "")      # Romansh without a text: German (as everywhere)
                if v:
                    (parts if part else whole).add(key, v)
            ix = PRT["idx"][lang] = (whole.done(), parts.done())
        return ix


def _prt_fill(ix, e, vals, lang, deep):
    out = {}
    for g, v, before in zip(e[2], vals, e[1]):
        quoted = before[-1:] in ("«", "'", "“")
        rest = v
        for k in range(len(g) - 1, 0, -1):                 # several slots without text between: cut off the parts from the end
            rest, tail = _prt_cut(ix, rest, lang, deep) if g[k].isalpha() else (rest, "")
            out[g[k]] = tail
        out[g[0]] = _prt_value(ix, rest, lang, deep, g[0].isalpha(), quoted)
    t = e[3]
    return "".join(x if i % 2 == 0 else out.get(x, "") for i, x in enumerate(t))


def _prt_cut(ix, s, lang, deep):
    """«abc.mp4, mirrored» -> («abc.mp4», «, gespiegelt»): the longest known part at the end"""
    for i, c in enumerate(s):
        if c in " ,(" and (i == 0 or s[i - 1] != " "):
            r = _prt_part(ix, s[i:].strip(), lang, deep)
            if r is not None:
                return s[:i], (" " if c == " " else "") + r
    return s, ""


def _prt_part(ix, s, lang, deep):
    """one part: the translation or None"""
    if not s:
        return None
    r = ix[1].exact.get(s) or ix[0].exact.get(s)
    if r or deep > 3:
        return r
    m = ix[1].match(s) or (ix[0].match(s) if len(s) > 12 else None)
    return _prt_fill(ix, m[0], m[1], lang, deep + 1) if m else None


def _prt_value(ix, v, lang, deep, part, quoted):
    s = v.strip()
    if not s or quoted and (not part or " " not in s):
        return v                                           # a name in «…» stays as it is
    if not part:                                           # a plain value: only a known short word («web», «short»)
        r = ix[1].exact.get(s) if len(s) <= 24 else None
    else:
        r = _prt_part(ix, s, lang, deep)
        if r is None and not quoted:
            for j in PRT_JOINTS:                           # a list: every piece for itself
                if j in s:
                    a = s.split(j)
                    b = [_prt_part(ix, x, lang, deep) or _prt_last(ix, x) for x in a]
                    if any(b):
                        r = j.join(y or x for x, y in zip(a, b))
                        break
            else:
                r = _prt_last(ix, s)
        if r is None:
            t = tr_err(s, lang)                            # messages that have their own translation elsewhere
            r = t if t != s else None
    if r is None:
        return v
    i = v.index(s)
    return v[:i] + r + v[i + len(s):]


def _prt_last(ix, s):
    """«ntfy FAILED» -> «ntfy FEHLGESCHLAGEN» (results at the end of a list item)"""
    a, _, b = s.rpartition(" ")
    r = ix[1].exact.get(b) if a and b in ("ok", "FAILED", "MISSING", "on", "off", "ON", "OFF") else None
    return a + " " + r if r else None


def _prt_thing(s, lang):
    """«🦊 Fox at Tent» / «🚗 Car seen» (obj_push_text, 639zz): the names and phrases of that part"""
    m = re.fullmatch(r"([^\w\s«(]\S*) ([A-Z].*?) (?:at (.+)|(seen|gone|left behind))", s)
    nm = tr(m.group(2), lang) if m else ""
    if not m or nm == m.group(2) and m.group(2) not in DE:
        return None
    return m.group(1) + " " + (nm + " " + obj_zone_phrase(m.group(3), lang) if m.group(3) else trf("{x} " + m.group(4), lang, x=nm))


def prt_text(text, lang):
    """a line of the event log in the language, or None (unknown / English): the original is shown"""
    if lang not in PRT_SPR or not text:
        return None
    s = str(text).strip()
    key = (lang, s)
    c = PRT["cache"]
    if key in c:
        return c[key]
    ix = prt_index(lang)
    r = ix[0].exact.get(s)
    if r is None:
        m = ix[0].match(s)
        r = _prt_fill(ix, m[0], m[1], lang, 0) if m else _prt_part(ix, s, lang, 1)
    if r is None:
        r = _prt_thing(s, lang)
    if r is None:
        t = tr(s, lang)
        r = t if t != s else None
    if len(c) >= PRT_CACHE_N:
        c.clear()
    c[key] = r
    return r


LOG_TEXT_HOOKS.append(prt_text)


def prt_selftest():
    """patterns, parts, names stay, unknown = original, the page and the search in both languages"""
    assert prt_text("Armed in 30 s", "de") == "Schutz schaltet in 30 s ein", prt_text("Armed in 30 s", "de")
    assert prt_text("Patrol switched OFF (web)", "de") == "Patrouille AUSGESCHALTET (Web)"
    assert prt_text("QR card «off» is revoked - ignored", "de") == "QR-Karte «off» ist gesperrt – ignoriert", "a name in quotes stays"
    assert prt_text("🦊 Fox seen", "de") == "🦊 Fuchs gesehen", prt_text("🦊 Fox seen", "de")
    assert prt_text("something nobody knows 123", "de") is None and prt_text("Armed in 30 s", "en") is None
    assert log_text_show("something nobody knows 123", "de") == "something nobody knows 123"
    assert log_text_show("sent 12:30:00 (HTTP 200)", "de") == "gesendet 12:30:00 (HTTP 200)"
    assert 'id="protokoll-sprache-help"' in HELP_PAGE and all('id="protokoll-sprache-help"' in HELP_X[x] for x in ("fr", "it", "rm") if HELP_X.get(x)), "manual"
    n = [0, 0, 0, 0]
    for _p, k, vals in prt_table():
        for i, v in enumerate(vals):
            if v:
                n[i] += 1
                assert sorted(PRT_SLOT.findall(v)) == sorted(PRT_SLOT.findall(k)), (PRT_SPR[i], k, v)
    return "%d patterns; de %d, fr %d, it %d, rm %d" % ((len(prt_table()),) + tuple(n))


SELFTEST_EXTRA.append(("Log in the chosen language (639zzzzzzzzzzzzzzp)", prt_selftest))
'''
zd_exec(PRT_PY, "639zzzzzzzzzzzzzzp_protokoll_sprache.py")
