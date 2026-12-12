#@ MoveEye – Teil 631: Übersetzungen und Anleitung zu «Mensch gegen KI» und «Online über das WLAN hinaus» (343, 543, 592). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, spiele, web
#@ Einstieg: _HX_SPIELB (über hx_register (560): Deutsch + TRX fr / it / rm), _help_spielb() (HELP_PAGE / HELP_X)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: i18n_selftest
#@ Entscheide: –
_HX_SPIELB = {
    'Human vs AI': ('Mensch gegen KI', 'Humain contre IA', 'Umano contro IA', 'Uman cunter IA'),
    'Online beyond the WLAN': ('Online über das WLAN hinaus', 'En ligne au-delà du Wi-Fi', 'Online oltre il Wi-Fi', 'Online sur il WLAN ora'),
    'cmp-note': ('Dieselbe Runde zweimal: zuerst bewacht ein Mensch (Wächter am Handy oder PC, sonst der Bot-Wächter), dann die echte Erkennung von MoveEye – mit denselben Wegen und denselben Kamerabildern. Mit Bots läuft es von selbst.',
                 'La même manche deux fois : d’abord un humain surveille (gardien sur le portable ou le PC, sinon le gardien-bot), puis la vraie détection de MoveEye – avec les mêmes chemins et les mêmes images. Avec des bots, cela tourne tout seul.',
                 'Lo stesso turno due volte: prima sorveglia una persona (guardiano sul telefono o sul PC, altrimenti il guardiano bot), poi il vero rilevamento di MoveEye – con gli stessi percorsi e le stesse immagini. Con i bot funziona da solo.',
                 'Il medem turn duas giadas: l’emprim surveglia in uman (guardian sin il telefonin u il PC, uschiglio il guardian-bot), lura la vaira reconuschientscha da MoveEye – cun las medemas vias ed ils medems maletgs. Cun bots va quai da sez.'),
    'online-note': ('Freunde spielen von zu Hause mit: ein Link mit Ablaufzeit. Er öffnet nur das Spiel (kein Kamerabild, keine Einstellungen) und gilt nur, solange er nicht abgelaufen oder zurückgezogen ist.',
                    'Des amis jouent depuis chez eux : un lien avec une durée. Il n’ouvre que le jeu (pas d’image de caméra, pas de réglages) et ne vaut que tant qu’il n’est pas expiré ou retiré.',
                    'Gli amici giocano da casa: un link con scadenza. Apre solo il gioco (nessuna immagine della telecamera, nessuna impostazione) e vale solo finché non è scaduto o revocato.',
                    'Amis giogan da chasa: ina colliaziun cun scadenza. Ella avra mo il gieu (nagin maletg da la camera, nagins parameters) e vala mo uschè ditg ch’ella n’è betg scadida u revocada.'),
    'Bots': ('Bots', 'Bots', 'Bot', 'Bots'),
    'Duration': ('Dauer', 'Durée', 'Durata', 'Durada'),
    'Start both rounds': ('Beide Runden starten', 'Lancer les deux manches', 'Avviare i due turni', 'Cumenzar omadus turns'),
    'Stop the comparison': ('Vergleich abbrechen', 'Arrêter la comparaison', 'Interrompere il confronto', 'Interrumper la cumparegliaziun'),
    'Round 1 of 2: a person guards': ('Runde 1 von 2: ein Mensch bewacht', 'Manche 1 sur 2 : un humain surveille', 'Turno 1 di 2: sorveglia una persona', 'Turn 1 da 2: in uman surveglia'),
    'Round 2 of 2: MoveEye guards the same round': ('Runde 2 von 2: MoveEye bewacht dieselbe Runde', 'Manche 2 sur 2 : MoveEye surveille la même manche', 'Turno 2 di 2: MoveEye sorveglia lo stesso turno', 'Turn 2 da 2: MoveEye surveglia il medem turn'),
    'Short break between the rounds': ('Kurze Pause zwischen den Runden', 'Courte pause entre les manches', 'Breve pausa tra i turni', 'Curta pausa tranter ils turns'),
    'time left': ('noch', 'encore', 'ancora', 'anc'),
    'MoveEye is not connected to the simulator game': ('MoveEye ist nicht mit dem Spiel des Simulators verbunden', 'MoveEye n’est pas relié au jeu du simulateur', 'MoveEye non è collegato al gioco del simulatore', 'MoveEye n’è betg collià cun il gieu dal simulatur'),
    'Learning pictures': ('Lernbilder', 'images d’apprentissage', 'immagini di apprendimento', 'maletgs d’emprender'),
    'Test bench ways': ('Prüfstand-Wege', 'chemins du banc d’essai', 'percorsi del banco di prova', 'vias dal banc da prova'),
    'Human saw, MoveEye missed': ('Mensch sah, MoveEye nicht', 'L’humain a vu, MoveEye non', 'La persona ha visto, MoveEye no', 'L’uman ha vis, MoveEye betg'),
    'False alarms': ('Fehlalarme', 'Fausses alarmes', 'Falsi allarmi', 'Fauss alarms'),
    'faster': ('schneller', 'plus rapide', 'più veloce', 'pli svelt'),
    'nobody caught him': ('keiner hat ihn erwischt', 'personne ne l’a attrapé', 'nessuno l’ha preso', 'nagin n’al ha tschiffà'),
    'same speed': ('gleich schnell', 'aussi rapide', 'stessa velocità', 'tuttina svelt'),
    'Human': ('Mensch', 'Humain', 'Persona', 'Uman'),
    'Bot guard': ('Bot-Wächter', 'Gardien-bot', 'Guardiano bot', 'Guardian-bot'),
    'Saved ways instead of free bots': ('Gespeicherte Schleichwege statt freier Bots', 'Chemins enregistrés au lieu de bots libres', 'Percorsi salvati invece di bot liberi', 'Vias memorisadas empè da bots libers'),
    'New invitation': ('Neue Einladung', 'Nouvelle invitation', 'Nuovo invito', 'Nova invitaziun'),
    'valid for': ('gültig für', 'valable', 'valido per', 'valaivel per'),
    'players at most': ('Spieler höchstens', 'joueurs au plus', 'giocatori al massimo', 'giugaders al pli'),
    'Name (optional)': ('Name (freiwillig)', 'Nom (facultatif)', 'Nome (facoltativo)', 'Num (facultativ)'),
    'Make the invitation': ('Einladung erstellen', 'Créer l’invitation', 'Creare l’invito', 'Far l’invitaziun'),
    'Revoke': ('Zurückziehen', 'Retirer', 'Revocare', 'Revocar'),
    'Revoke all': ('Alle zurückziehen', 'Tout retirer', 'Revocare tutti', 'Revocar tut'),
    'Copy': ('Kopieren', 'Copier', 'Copia', 'Copiar'),
    'copied': ('kopiert', 'copié', 'copiato', 'copià'),
    'expired': ('abgelaufen', 'expirée', 'scaduto', 'scadì'),
    'revoked': ('zurückgezogen', 'retirée', 'revocato', 'revocà'),
    'players': ('Spieler', 'joueurs', 'giocatori', 'giugaders'),
    'valid for another': ('noch gültig', 'encore valable', 'ancora valido', 'anc valaivel'),
    'Game invitation': ('Spiel-Einladung', 'Invitation au jeu', 'Invito al gioco', 'Invitaziun al gieu'),
    'Protocol': ('Protokoll', 'Journal', 'Registro', 'Protocol'),
    'local-warn': ('Dieser Link geht nur im eigenen Netz. Für Freunde zu Hause: Tailscale einrichten (Funnel für Gäste ohne Tailscale) oder unter Einstellungen → Meldungen die «Adresse dieser Seite» eintragen.',
                   'Ce lien ne marche que dans le propre réseau. Pour des amis chez eux : configurer Tailscale (Funnel pour les invités sans Tailscale) ou saisir l’«adresse de cette page» sous Réglages → Notifications.',
                   'Questo link funziona solo nella propria rete. Per amici a casa: configurare Tailscale (Funnel per ospiti senza Tailscale) o inserire l’«indirizzo di questa pagina» in Impostazioni → Notifiche.',
                   'Questa colliaziun va mo en l’agen rait. Per amis a chasa: installar Tailscale (Funnel per giasts senza Tailscale) u endatar l’«adressa da questa pagina» sut Parameters → Avis.'),
    'The game is open - guests can join': ('Das Spiel ist offen – Gäste können beitreten', 'Le jeu est ouvert – les invités peuvent rejoindre', 'Il gioco è aperto – gli ospiti possono entrare', 'Il gieu è avert – giasts pon sa participar'),
    'through the tunnel': ('über den Tunnel', 'par le tunnel', 'attraverso il tunnel', 'tras il tunnel'),
    'the game is not open in the simulator': ('das Spiel ist im Simulator nicht offen', 'le jeu n’est pas ouvert dans le simulateur', 'il gioco non è aperto nel simulatore', 'il gieu n’è betg avert en il simulatur'),
    'the simulator gives no game address': ('der Simulator nennt keine Spiel-Adresse', 'le simulateur ne donne pas d’adresse de jeu', 'il simulatore non dà un indirizzo di gioco', 'il simulatur na dat nagina adressa da gieu'),
    'too many invitations - revoke an old one first': ('zu viele Einladungen – zuerst eine alte zurückziehen', 'trop d’invitations – retirer d’abord une ancienne', 'troppi inviti – revocare prima uno vecchio', 'memia bleras invitaziuns – revocar l’emprim ina veglia'),
    'Only the game: the guest sees no camera picture and no settings. Whoever has the link can play until it expires.': (
        'Nur das Spiel: der Gast sieht kein Kamerabild und keine Einstellungen. Wer den Link hat, kann bis zum Ablauf mitspielen.',
        'Seulement le jeu : l’invité ne voit ni image de caméra ni réglages. Qui a le lien peut jouer jusqu’à l’expiration.',
        'Solo il gioco: l’ospite non vede immagini della telecamera né impostazioni. Chi ha il link può giocare fino alla scadenza.',
        'Mo il gieu: il giast na vesa nagin maletg da camera e nagins parameters. Tgi che ha la colliaziun po giugar fin a la scadenza.'),
    'Who caught more?': ('Wer hat mehr erwischt?', 'Qui en a attrapé le plus ?', 'Chi ne ha presi di più?', 'Tgi ha tschiffà dapli?'),
    'wins': ('gewinnt', 'gagne', 'vince', 'gudogna'),
    'Draw': ('Gleichstand', 'Égalité', 'Pareggio', 'Pari'),
    'h': ('h', 'h', 'h', 'h'),
    'no invitation yet': ('noch keine Einladung', 'pas encore d’invitation', 'ancora nessun invito', 'anc nagina invitaziun'),
}
hx_register(_HX_SPIELB)

# ---- the manual: two lines in the chapter «Spiele freigeben» (610) --------------------------------------------------------
_HELP_SPIELB = {
    "de": '<li><b>⚖ Mensch gegen KI</b> (Simulator → Karte «Spiel» oder Spiel-Assistent → «Mensch gegen KI»): dieselbe Runde zweimal – zuerst bewacht ein Mensch '
          '(Wächter am Handy oder PC mit dem Auslöser; ist keiner da, der Bot-Wächter), dann die echte Erkennung von MoveEye. Die Schleicher laufen in Runde 2 genau ihren Weg '
          'aus Runde 1, der Kopf dreht sich gleich – MoveEye bekommt also dieselben Bilder. Am Schluss: «Wer hat mehr erwischt? Mensch 4 · MoveEye 3», pro Schleicher, wer schneller war, '
          'und die Fehlalarme. Was der Mensch sah und MoveEye verpasste, wird ein <b>Lernbild</b> (kommt ins Trainingspaket) und ein <b>Prüfstand-Weg</b> (Testlauf «Schleichwege»). '
          'Mit Bots läuft der Vergleich ohne Mitspieler.</li>'
          '<li><b>🌐 Online über das WLAN hinaus</b> (Simulator → Karte «Spiel» → «Neue Einladung»): ein Link mit Ablauf (1 bis 24 Stunden, Standard 3), höchstens N Spieler, '
          'jederzeit zurückziehbar, mit QR-Code. Er öffnet bei MoveEye nur das Spiel des Simulators (<code>/game/…/</code>) – kein Kamerabild, keine Einstellungen. Abgelaufen oder '
          'zurückgezogen: «gilt nicht mehr» (auch laufende Spiele werden getrennt). Jeder Beitritt steht im Protokoll; zu viele Anfragen oder falsche Links werden gebremst. '
          'Damit Freunde von zu Hause hineinkommen, muss MoveEye von aussen erreichbar sein: Tailscale (für Gäste ohne Tailscale: <i>Funnel</i>) oder eine eigene Adresse unter '
          '«Adresse dieser Seite». Läuft der Simulator hinter einer Firewall, geht das Spiel durch den Tunnel. Oben auf dem Handy steht die Verzögerung (ms) und wie lange die Einladung noch gilt.</li>',
    "en": '<li><b>⚖ Human vs AI</b> (Simulator → card «Game» or the game wizard → «Mensch gegen KI»): the same round twice – first a person guards (the guard on the phone or PC '
          'with the shutter; without one the bot guard), then the real detection of MoveEye. In round 2 the sneakers walk exactly their way of round 1 and the head turns the same – '
          'MoveEye gets the same pictures. At the end: «Who caught more? Human 4 · MoveEye 3», per sneaker who was faster, and the false alarms. What the person saw and MoveEye missed '
          'becomes a <b>learning picture</b> (into the training pack) and a <b>test bench way</b> (test run «Schleichwege»). With bots it runs without players.</li>'
          '<li><b>🌐 Online beyond the WLAN</b> (Simulator → card «Game» → «New invitation»): a link with an expiry (1 to 24 hours, default 3), at most N players, revocable, with a QR code. '
          'It opens only the simulator game on MoveEye (<code>/game/…/</code>) – no camera picture, no settings. Expired or revoked: «no longer valid» (running games are disconnected too). '
          'Every join is logged; too many requests or wrong links are slowed down. For friends at home MoveEye must be reachable from outside: Tailscale (guests without Tailscale: '
          '<i>Funnel</i>) or an own address under «Address of this page». A simulator behind a firewall sends the game through the tunnel. The phone shows the delay (ms) and how long the invitation is still valid.</li>',
    "fr": '<li><b>⚖ Humain contre IA</b> : la même manche deux fois – d’abord un humain surveille (ou le gardien-bot), puis la vraie détection de MoveEye, avec les mêmes chemins et les mêmes images. '
          'Résultat : qui en a attrapé le plus, qui était plus rapide. Ce que l’humain a vu et MoveEye non devient une image d’apprentissage et un chemin du banc d’essai.</li>'
          '<li><b>🌐 En ligne au-delà du Wi-Fi</b> : un lien d’invitation avec durée (1 à 24 h), nombre de joueurs limité, révocable, avec code QR. Il n’ouvre que le jeu (<code>/game/…/</code>), '
          'pas de caméra ni de réglages. MoveEye doit être joignable de l’extérieur (Tailscale / Funnel ou «adresse de cette page»).</li>',
    "it": '<li><b>⚖ Umano contro IA</b>: lo stesso turno due volte – prima sorveglia una persona (o il guardiano bot), poi il vero rilevamento di MoveEye, con gli stessi percorsi e le stesse immagini. '
          'Risultato: chi ne ha presi di più, chi è stato più veloce. Ciò che la persona ha visto e MoveEye no diventa un’immagine di apprendimento e un percorso del banco di prova.</li>'
          '<li><b>🌐 Online oltre il Wi-Fi</b>: un link d’invito con scadenza (da 1 a 24 h), numero di giocatori limitato, revocabile, con codice QR. Apre solo il gioco (<code>/game/…/</code>), '
          'nessuna telecamera né impostazione. MoveEye deve essere raggiungibile dall’esterno (Tailscale / Funnel o «indirizzo di questa pagina»).</li>',
    "rm": '<li><b>⚖ Uman cunter IA</b>: il medem turn duas giadas – l’emprim surveglia in uman (u il guardian-bot), lura la vaira reconuschientscha da MoveEye, cun las medemas vias ed ils medems maletgs. '
          'Resultat: tgi ha tschiffà dapli, tgi è stà pli svelt. Quai che l’uman ha vis e MoveEye betg daventa in maletg d’emprender ed ina via dal banc da prova.</li>'
          '<li><b>🌐 Online sur il WLAN ora</b>: ina colliaziun d’invitaziun cun scadenza (1 fin 24 h), dumber da giugaders limità, revocabla, cun code QR. Ella avra mo il gieu (<code>/game/…/</code>), '
          'nagina camera e nagins parameters. MoveEye sto esser cuntanschibel dador (Tailscale / Funnel u «adressa da questa pagina»).</li>',
}


def _help_spielb(doc, lang):
    i = doc.find('<section id="games"')
    j = doc.find("</ul>", i) if i >= 0 else -1
    if j < 0 or "/game/…/" in doc[i:j]:
        return doc
    return doc[:j] + _HELP_SPIELB[lang] + doc[j:]


_hp_ensb = HELP_PAGE.find('<div lang="en">')
if _hp_ensb > 0:
    HELP_PAGE = _help_spielb(HELP_PAGE[:_hp_ensb], "de") + _help_spielb(HELP_PAGE[_hp_ensb:], "en")
for _L in ("fr", "it", "rm"):
    if HELP_X.get(_L):
        HELP_X[_L] = _help_spielb(HELP_X[_L], _L)
