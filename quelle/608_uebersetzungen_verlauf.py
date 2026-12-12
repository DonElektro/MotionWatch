#@ MoveEye – Teil 608: Übersetzungen für Zeitleiste der Nacht, Wochenbericht und Gesichter verpixeln (2.98.14). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: medien, programm, web
#@ Einstieg: _HX_VERLAUF (über hx_register (560): Deutsch + TRX fr / it / rm), _help_verlauf() (Abschnitt in HELP_PAGE und HELP_X)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: i18n_selftest
#@ Entscheide: –
# 'English': ('Deutsch', 'Français', 'Italiano', 'Rumantsch'). Die deutschen Texte gehen auch in die Seite (523, I18N.de).
_HX_VERLAUF = {
    # ---- settings ----
    'Blur faces when sharing (only the shared copy, the original stays)': ('Gesichter verpixeln beim Teilen (nur die geteilte Kopie, das Original bleibt)', 'Flouter les visages lors du partage (seulement la copie partagée, l’original reste)', 'Pixelare i volti quando si condivide (solo la copia condivisa, l’originale resta)', 'Pixelisar las fatschas cun parter (mo la copia partida, l’original resta)'),
    'Weekly detection report: push once a week with the trend and a tip': ('Wochenbericht der Erkennung: einmal pro Woche ein Push mit dem Trend und einem Tipp', 'Rapport hebdomadaire de la détection : une notification par semaine avec la tendance et un conseil', 'Rapporto settimanale del rilevamento: una notifica a settimana con la tendenza e un consiglio', 'Rapport d’emna da la renconuschientscha: ina giada l’emna in push cun la tendenza ed in cussegl'),
    'Weekly detection report: hour': ('Wochenbericht: Uhrzeit (Stunde)', 'Rapport hebdomadaire : heure', 'Rapporto settimanale: ora', 'Rapport d’emna: ura'),
    'Weekly detection report: day': ('Wochenbericht: Tag', 'Rapport hebdomadaire : jour', 'Rapporto settimanale: giorno', 'Rapport d’emna: di'),
    'Monday': ('Montag', 'lundi', 'lunedì', 'glindesdi'), 'Tuesday': ('Dienstag', 'mardi', 'martedì', 'mardi'),
    'Wednesday': ('Mittwoch', 'mercredi', 'mercoledì', 'mesemna'), 'Thursday': ('Donnerstag', 'jeudi', 'giovedì', 'gievgia'),
    'Friday': ('Freitag', 'vendredi', 'venerdì', 'venderdi'), 'Saturday': ('Samstag', 'samedi', 'sabato', 'sonda'),
    'Sunday': ('Sonntag', 'dimanche', 'domenica', 'dumengia'),
    # ---- the timeline page ----
    'Night timeline': ('Zeitleiste', 'Chronologie de la nuit', 'Cronologia della notte', 'Cronologia da la notg'),
    'Night 18–09': ('Nacht 18–09', 'Nuit 18–09', 'Notte 18–09', 'Notg 18–09'),
    'Whole day': ('Ganzer Tag', 'Toute la journée', 'Giorno intero', 'Entir di'),
    'Night': ('Nacht', 'Nuit', 'Notte', 'Notg'),
    '↻ Refresh': ('↻ Neu laden', '↻ Actualiser', '↻ Aggiorna', '↻ Actualisar'),
    'All': ('Alle', 'Tout', 'Tutto', 'Tut'),
    'Recordings': ('Aufnahmen', 'Enregistrements', 'Registrazioni', 'Registraziuns'),
    'Animals and persons': ('Tiere und Personen', 'Animaux et personnes', 'Animali e persone', 'Animals e persunas'),
    'Messages': ('Nachrichten', 'Messages', 'Messaggi', 'Messadis'),
    'Alarms and log': ('Alarme und Protokoll', 'Alarmes et journal', 'Allarmi e registro', 'Alarms e protocol'),
    'loading …': ('lade …', 'chargement …', 'caricamento …', 'chargiar …'),
    'recordings': ('Aufnahmen', 'enregistrements', 'registrazioni', 'registraziuns'),
    'false alarms': ('Fehlalarme', 'fausses alarmes', 'falsi allarmi', 'fals alarms'),
    'false alarm': ('Fehlalarm', 'fausse alarme', 'falso allarme', 'fals alarm'),
    'animals': ('Tiere', 'animaux', 'animali', 'animals'),
    'messages': ('Nachrichten', 'messages', 'messaggi', 'messadis'),
    'alarms': ('Alarme', 'alarmes', 'allarmi', 'alarms'),
    'Animals': ('Tiere', 'Animaux', 'Animali', 'Animals'),
    'Alarms': ('Alarme', 'Alarmes', 'Allarmi', 'Alarms'),
    'Rain': ('Regen', 'Pluie', 'Pioggia', 'Plievgia'),
    'Battery': ('Akku', 'Batterie', 'Batteria', 'Accu'),
    'Temperature': ('Temperatur', 'Température', 'Temperatura', 'Temperatura'),
    'Temperature (weather)': ('Temperatur (Wetter)', 'Température (météo)', 'Temperatura (meteo)', 'Temperatura (aura)'),
    'No battery or temperature values for this time': ('Für diese Zeit keine Akku- oder Temperaturwerte', 'Pas de valeurs de batterie ou de température pour cette période', 'Nessun valore di batteria o temperatura per questo periodo', 'Naginas valurs d’accu u da temperatura per quest temp'),
    'Video': ('Video', 'Vidéo', 'Video', 'Video'),
    'Picture': ('Bild', 'Image', 'Immagine', 'Maletg'),
    'recording now': ('wird gerade aufgenommen', 'enregistrement en cours', 'registrazione in corso', 'vegn registrà ussa'),
    'Nothing of this kind in this time.': ('Nichts von dieser Art in dieser Zeit.', 'Rien de ce genre pendant cette période.', 'Niente di questo tipo in questo periodo.', 'Nagut da quest gener en quest temp.'),
    'Nothing happened in this night.': ('In dieser Nacht ist nichts passiert.', 'Rien ne s’est passé cette nuit.', 'Questa notte non è successo niente.', 'En questa notg n’è capità nagut.'),
    'Nothing happened on this day.': ('An diesem Tag ist nichts passiert.', 'Rien ne s’est passé ce jour-là.', 'In questo giorno non è successo niente.', 'Quel di n’è capità nagut.'),
    'Animal': ('Tier', 'Animal', 'Animale', 'Animal'), 'Wind / branches': ('Wind / Äste', 'Vent / branches', 'Vento / rami', 'Vent / roms'),
    'Light / shadow': ('Licht / Schatten', 'Lumière / ombre', 'Luce / ombra', 'Glisch / sumbriva'), 'Car': ('Auto', 'Voiture', 'Auto', 'Auto'),
    'Other': ('Anderes', 'Autre', 'Altro', 'Auter'),
    'last': ('zuletzt', 'dernière fois', 'l’ultima volta', 'l’ultima giada'),
    'connection': ('Verbindung', 'connexion', 'connessione', 'colliaziun'),
    'Open in Recordings': ('In Aufnahmen öffnen', 'Ouvrir dans Enregistrements', 'Apri in Registrazioni', 'Avrir en Registraziuns'),
    'Close': ('Schliessen', 'Fermer', 'Chiudi', 'Serrar'),
    'Preparing video…': ('Video wird vorbereitet…', 'Préparation de la vidéo…', 'Preparazione del video…', 'Il video vegn preparà…'),
    'Converting for the browser (one time)…': ('Wird für den Browser umgewandelt (einmalig)…', 'Conversion pour le navigateur (une seule fois)…', 'Conversione per il browser (una volta sola)…', 'Vegn convertì per il navigatur (ina giada)…'),
    'Still recording - available when it ends.': ('Wird noch aufgenommen – verfügbar, sobald fertig.', 'Enregistrement en cours – disponible à la fin.', 'Registrazione in corso – disponibile alla fine.', 'Vegn anc registrà – disponibel cur ch’igl è finì.'),
    'Error': ('Fehler', 'Erreur', 'Errore', 'Errur'),
    'Open the diary': ('Tagebuch öffnen', 'Ouvrir le journal', 'Apri il diario', 'Avrir il diari'),
    'All messages': ('Alle Nachrichten', 'Tous les messages', 'Tutti i messaggi', 'Tut ils messadis'),
    'Open the log': ('Protokoll öffnen', 'Ouvrir le journal des événements', 'Apri il registro', 'Avrir il protocol'),
    'sent': ('gesendet', 'envoyé', 'inviato', 'tramess'),
    'not sent': ('nicht gesendet', 'pas envoyé', 'non inviato', 'betg tramess'),
    'Double click: open the recording / the picture': ('Doppelklick: Aufnahme / Bild öffnen', 'Double clic : ouvrir l’enregistrement / l’image', 'Doppio clic: apri la registrazione / l’immagine', 'Clic dubel: avrir la registraziun / il maletg'),
    # ---- weekly detection report ----
    'Weekly detection report': ('Wochenbericht der Erkennung', 'Rapport hebdomadaire de la détection', 'Rapporto settimanale del rilevamento', 'Rapport d’emna da la renconuschientscha'),
    'Weekly report: send as push now': ('Wochenbericht jetzt als Push senden', 'Envoyer le rapport hebdomadaire maintenant', 'Invia ora il rapporto settimanale', 'Trametter ussa il rapport d’emna sco push'),
    'Send as push now': ('Jetzt als Push senden', 'Envoyer maintenant en notification', 'Invia ora come notifica', 'Trametter ussa sco push'),
    'Test score per week': ('Test-Punkte pro Woche', 'Score des tests par semaine', 'Punteggio dei test per settimana', 'Puncts dals tests per emna'),
    'Comes as a push every': ('Kommt als Push jeden', 'Arrive en notification chaque', 'Arriva come notifica ogni', 'Vegn sco push mintga'),
    'Settings → Night report': ('Einstellungen → Nachtbericht', 'Réglages → Rapport de nuit', 'Impostazioni → Rapporto notturno', 'Parameters → Rapport da la notg'),
    'The weekly push is off (Settings → Night report).': ('Der wöchentliche Push ist aus (Einstellungen → Nachtbericht).', 'La notification hebdomadaire est désactivée (Réglages → Rapport de nuit).', 'La notifica settimanale è spenta (Impostazioni → Rapporto notturno).', 'Il push d’emna è deactivà (Parameters → Rapport da la notg).'),
    'Test runs: {n}, score {s} {tr} (week before {p}), persons found {f} of {a}, false alarms {fa}': ('Testläufe: {n}, Punkte {s} {tr} (Woche davor {p}), Personen gefunden {f} von {a}, Fehlalarme {fa}', 'Tests : {n}, score {s} {tr} (semaine d’avant {p}), personnes trouvées {f} sur {a}, fausses alarmes {fa}', 'Test: {n}, punteggio {s} {tr} (settimana prima {p}), persone trovate {f} su {a}, falsi allarmi {fa}', 'Tests: {n}, puncts {s} {tr} (emna avant {p}), persunas chattadas {f} da {a}, fals alarms {fa}'),
    'Test runs: none this week': ('Testläufe: keine in dieser Woche', 'Tests : aucun cette semaine', 'Test: nessuno questa settimana', 'Tests: nagins quest’emna'),
    'Recordings: {n} (week before {p}), marked as false alarm: {f} {tr}': ('Aufnahmen: {n} (Woche davor {p}), als Fehlalarm markiert: {f} {tr}', 'Enregistrements : {n} (semaine d’avant {p}), marqués fausse alarme : {f} {tr}', 'Registrazioni: {n} (settimana prima {p}), segnate come falso allarme: {f} {tr}', 'Registraziuns: {n} (emna avant {p}), marcadas sco fals alarm: {f} {tr}'),
    'Alarm messages: {n} (week before {p})': ('Alarm-Nachrichten: {n} (Woche davor {p})', 'Messages d’alarme : {n} (semaine d’avant {p})', 'Messaggi di allarme: {n} (settimana prima {p})', 'Messadis d’alarm: {n} (emna avant {p})'),
    'Simulator diary: persons recognised {r} % ({a} of {b}) {tr}, missed {m}': ('Simulator-Tagebuch: Personen erkannt {r} % ({a} von {b}) {tr}, verpasst {m}', 'Journal du simulateur : personnes reconnues {r} % ({a} sur {b}) {tr}, manquées {m}', 'Diario del simulatore: persone riconosciute {r} % ({a} su {b}) {tr}, mancate {m}', 'Diari dal simulatur: persunas renconuschidas {r} % ({a} da {b}) {tr}, mancadas {m}'),
    '{n} false alarms this week. Suggestion: {s} (History → Recordings → false alarms)': ('{n} Fehlalarme in dieser Woche. Vorschlag: {s} (Verlauf → Aufnahmen → Fehlalarme)', '{n} fausses alarmes cette semaine. Suggestion : {s} (Historique → Enregistrements → fausses alarmes)', '{n} falsi allarmi questa settimana. Suggerimento: {s} (Cronologia → Registrazioni → falsi allarmi)', '{n} fals alarms quest’emna. Proposta: {s} (Cronologia → Registraziuns → fals alarms)'),
    '{n} false alarms this week. Draw an ignore zone over what moves (trees, road) – tab Protection → Zones.': ('{n} Fehlalarme in dieser Woche. Zeichne eine Ignorier-Zone über das, was sich bewegt (Bäume, Strasse) – Reiter Schutz → Zonen.', '{n} fausses alarmes cette semaine. Dessine une zone ignorée sur ce qui bouge (arbres, route) – onglet Protection → Zones.', '{n} falsi allarmi questa settimana. Disegna una zona ignorata su ciò che si muove (alberi, strada) – scheda Protezione → Zone.', '{n} fals alarms quest’emna. Dissegna ina zona ignorada sur quai che sa mova (plantas, via) – register Protecziun → Zonas.'),
    'In the simulator {n} persons were in the picture but not recognised. Run the test «Night» and the automatic optimization (Simulator → Testing → Tests).': ('Im Simulator waren {n} Personen im Bild, wurden aber nicht erkannt. Lass den Test «Nacht» und die automatische Optimierung laufen (Simulator → Testen → Tests).', 'Dans le simulateur, {n} personnes étaient dans l’image sans être reconnues. Lance le test «Nuit» et l’optimisation automatique (Simulateur → Tester → Tests).', 'Nel simulatore {n} persone erano nell’immagine ma non sono state riconosciute. Avvia il test «Notte» e l’ottimizzazione automatica (Simulatore → Testare → Test).', 'En il simulatur eran {n} persunas en il maletg, ma betg renconuschidas. Lascha ir il test «Notg» e l’optimaziun automatica (Simulatur → Testar → Tests).'),
    'The test score went down. Look at what changed in the settings (Simulator → Testing → Tests, «undo»).': ('Die Test-Punkte sind gesunken. Schau, was sich in den Einstellungen geändert hat (Simulator → Testen → Tests, «Rückgängig»).', 'Le score des tests a baissé. Regarde ce qui a changé dans les réglages (Simulateur → Tester → Tests, «annuler»).', 'Il punteggio dei test è sceso. Guarda cosa è cambiato nelle impostazioni (Simulatore → Testare → Test, «annulla»).', 'Ils puncts dals tests èn sbassads. Guarda tge ch’è sa midà en ils parameters (Simulatur → Testar → Tests, «revocar»).'),
    'No test run this week: switch on the nightly test run (Simulator → Testing → Tests) – then you see the trend here.': ('Diese Woche kein Testlauf: schalte den nächtlichen Testlauf ein (Simulator → Testen → Tests) – dann siehst du hier den Trend.', 'Aucun test cette semaine : active le test de nuit (Simulateur → Tester → Tests) – tu verras alors la tendance ici.', 'Nessun test questa settimana: attiva il test notturno (Simulatore → Testare → Test) – poi qui vedi la tendenza.', 'Quest’emna nagin test: activescha il test da notg (Simulatur → Testar → Tests) – lura vesas ti qua la tendenza.'),
    'A quiet week. Check now and then that the camera still looks at the right place (Live).': ('Eine ruhige Woche. Prüfe ab und zu, ob die Kamera noch auf den richtigen Ort schaut (Live).', 'Une semaine calme. Vérifie de temps en temps que la caméra regarde toujours au bon endroit (Direct).', 'Una settimana tranquilla. Controlla ogni tanto che la telecamera guardi ancora nel posto giusto (Live).', 'Ina emna quieta. Controllescha da temp en temp, sche la camera guarda anc al dretg lieu (Live).'),
    'Mark wrong alarms with «Was nothing» – MoveEye learns from them and suggests better settings.': ('Markiere falsche Alarme mit «War nichts» – MoveEye lernt daraus und schlägt bessere Einstellungen vor.', 'Marque les fausses alarmes avec «Ce n’était rien» – MoveEye en tire des leçons et propose de meilleurs réglages.', 'Segna i falsi allarmi con «Non era niente» – MoveEye impara e propone impostazioni migliori.', 'Marca fals alarms cun «Era nagut» – MoveEye emprenda da quai e propona meglers parameters.'),
    'Star (★) important recordings: they are never deleted automatically.': ('Markiere wichtige Aufnahmen mit ★: sie werden nie automatisch gelöscht.', 'Mets une étoile (★) aux enregistrements importants : ils ne sont jamais supprimés automatiquement.', 'Metti una stella (★) alle registrazioni importanti: non vengono mai cancellate automaticamente.', 'Marca registraziuns impurtantas cun ★: ellas na vegnan mai stizzadas automaticamain.'),
    '«Guard tonight» on the tab Protection sets everything for the night in one tap.': ('«Heute Nacht bewachen» im Reiter Schutz stellt mit einem Tipp alles für die Nacht ein.', '«Surveiller cette nuit» dans l’onglet Protection règle tout pour la nuit en une touche.', '«Sorvegliare stanotte» nella scheda Protezione imposta tutto per la notte con un tocco.', '«Survegliar questa notg» en il register Protecziun drizza tut per la notg cun in tip.'),
    'The timeline (History → Timeline) shows a whole night at a glance.': ('Die Zeitleiste (Verlauf → Zeitleiste) zeigt eine ganze Nacht auf einen Blick.', 'La chronologie (Historique → Chronologie de la nuit) montre toute une nuit d’un coup d’œil.', 'La cronologia (Cronologia → Cronologia della notte) mostra un’intera notte a colpo d’occhio.', 'La cronologia (Cronologia → Cronologia da la notg) mussa ina notg entira cun in sguard.'),
}
hx_register(_HX_VERLAUF)

# ---- the manual: three points in the chapter «Recordings» of every language ----
_HELP_VERLAUF = {
    "de": '<li><b>🕘 Zeitleiste der Nacht</b> (Verlauf → Zeitleiste): alles einer Nacht (18–09 Uhr, oder ein ganzer Tag) auf einer Zeitachse – Aufnahmen, Nachrichten, Tiere, Alarme, dazu Akku-, Temperatur- und Regenkurve. Einen Eintrag antippen öffnet das Video, das Bild oder die Nachricht. Im Fenster: Knopf ◷.</li>'
          '<li><b>📈 Wochenbericht der Erkennung:</b> einmal pro Woche (Standard Sonntag 18 Uhr, Einstellungen → Nachtbericht) ein Push mit den Testläufen im Simulator, den Fehlalarmen und einem Tipp. Auch unten auf der Zeitleiste.</li>'
          '<li><b>🙂 Gesichter verpixeln beim Teilen</b> (Einstellungen → Aufnahme, Standard ein): geteilte Bilder und Videos bekommen verpixelte Gesichter (wird kein Gesicht gefunden: der Kopf von erkannten Personen). Nur die geteilte Kopie – das Original bleibt.</li>',
    "en": '<li><b>🕘 Night timeline</b> (History → Night timeline): everything of a night (18–09, or a whole day) on one time line – recordings, messages, animals, alarms, plus battery, temperature and rain curves. Tap an entry to open the video, the picture or the message. In the window: button ◷.</li>'
          '<li><b>📈 Weekly detection report:</b> once a week (default Sunday 18:00, Settings → Night report) a push with the test runs in the simulator, the false alarms and a tip. Also at the bottom of the timeline.</li>'
          '<li><b>🙂 Blur faces when sharing</b> (Settings → Recording, on by default): shared pictures and videos get pixelated faces (if no face is found: the head of detected persons). Only the shared copy – the original stays.</li>',
    "fr": '<li><b>🕘 Chronologie de la nuit</b> (Historique) : tout ce qui s’est passé dans une nuit (18–09 h, ou une journée) sur un seul axe – enregistrements, messages, animaux, alarmes, avec les courbes de batterie, température et pluie. Toucher une entrée ouvre la vidéo, l’image ou le message.</li>'
          '<li><b>📈 Rapport hebdomadaire de la détection :</b> une fois par semaine (dimanche 18 h par défaut, Réglages → Rapport de nuit) une notification avec les tests du simulateur, les fausses alarmes et un conseil.</li>'
          '<li><b>🙂 Flouter les visages lors du partage</b> (Réglages → Enregistrement, activé par défaut) : seulement la copie partagée, l’original reste.</li>',
    "it": '<li><b>🕘 Cronologia della notte</b> (Cronologia): tutto ciò che è successo in una notte (18–09, o un giorno intero) su un solo asse – registrazioni, messaggi, animali, allarmi, con le curve di batteria, temperatura e pioggia. Toccare una voce apre il video, l’immagine o il messaggio.</li>'
          '<li><b>📈 Rapporto settimanale del rilevamento:</b> una volta a settimana (domenica alle 18 di default, Impostazioni → Rapporto notturno) una notifica con i test nel simulatore, i falsi allarmi e un consiglio.</li>'
          '<li><b>🙂 Pixelare i volti quando si condivide</b> (Impostazioni → Registrazione, attivo di default): solo la copia condivisa, l’originale resta.</li>',
    "rm": '<li><b>🕘 Cronologia da la notg</b> (Cronologia): tut quai ch’è capità en ina notg (18–09, u in entir di) sin ina axa – registraziuns, messadis, animals, alarms, cun las curvas d’accu, temperatura e plievgia.</li>'
          '<li><b>📈 Rapport d’emna da la renconuschientscha:</b> ina giada l’emna (dumengia 18.00, Parameters → Rapport da la notg) in push cun ils tests en il simulatur, ils fals alarms ed in cussegl.</li>'
          '<li><b>🙂 Pixelisar las fatschas cun parter</b> (Parameters → Registraziun): mo la copia partida, l’original resta.</li>'}


def _help_verlauf(doc, lang):
    i = doc.find('<section id="rec"')
    j = doc.find("</ul>", i) if i >= 0 else -1
    return doc[:j] + _HELP_VERLAUF[lang] + doc[j:] if j > 0 else doc


_hv_en = HELP_PAGE.find('<div lang="en">')
if _hv_en > 0:
    HELP_PAGE = _help_verlauf(HELP_PAGE[:_hv_en], "de") + _help_verlauf(HELP_PAGE[_hv_en:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_verlauf(HELP_X[_L], _L)
