#@ MoveEye – Teil 639zzu_almanach_tx_it: Überlebens-Almanach – Übersetzung Italienisch (Kapitel, Artikel, Bilder, Texte der Seite). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, rucksack
#@ Einstieg: ALM_TX_IT (nur Daten; Logik in 639zzu_almanach_sprachen)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/almanach_test.py, alm_sprachen_selftest
#@ Entscheide: ganzer Almanach übersetzt (Besitzer 18.12.2026 18:16), übersetzt von Claude, nicht von Fachleuten geprüft
# Schlüssel = der deutsche Text (Titel eines Artikels, Kapitel-Schlüssel, Bildunterschrift, Beschriftung, Text der Seite). Fehlt etwas, erscheint Deutsch.
# Ändert sich ein deutscher Text, passt der Schlüssel nicht mehr: dann erscheint dort Deutsch, bis die Übersetzung nachgezogen ist
# (werkzeuge/almanach_test.py meldet es). Ein Literal auf oberster Ebene: bauen.py legt es in die Zusatzdatei.
ALM_TX_IT = {
 "kap": {
  "notfall": "Emergenza",
  "wetter": "Leggere il tempo",
  "gesundheit": "Salute all’aperto",
  "essbar": "Commestibile o velenoso?",
  "wasser": "Acqua",
  "feuer": "Fuoco",
  "orientierung": "Orientamento",
  "lager": "Accampamento e animali",
  "winter": "Inverno",
  "spuren": "Tracce di animali",
  "knoten": "Nodi e attrezzi",
  "nacht": "Cielo notturno",
  "abend": "Lettura serale"
 },
 "art": {
  "Notrufnummern Schweiz": [
   "Numeri d’emergenza in Svizzera",
   "Ricorda questi numeri:\n\n- 144 – ambulanza / servizio di soccorso: giusto per tutte le emergenze mediche\n- 1414 – Rega (elicottero di soccorso), meglio tramite l’app Rega: trasmette la tua posizione\n- In Vallese il soccorso alpino si allerta con il 144, non con il 1414\n- 112 – numero d’emergenza europeo; si può comporre anche senza PIN\n- 117 – polizia\n- 118 – pompieri\n- 145 – Tox Info Suisse (avvelenamenti)\n\nAl telefono: dov’è il luogo dell’incidente (coordinate – vedi «La mia posizione» in cima al capitolo)? Chi chiama e come è raggiungibile? Cosa è successo? Quante persone sono coinvolte, come sono ferite? Che tempo fa sul posto?"
  ],
  "Kein Netz – was jetzt?": [
   "Niente rete – e adesso?",
   "Per dare l’allarme con il telefono serve almeno un debole collegamento a una rete mobile.\n\n- Cambiare posto: salire di qualche metro o su un dosso spesso aiuta.\n- Se con l’app Rega o il 1414 non passi, prova il 112.\n- Risparmiare la batteria: schermo scuro, nient’altro in funzione.\n- Senza alcuna rete: segnale d’allarme alpino (vedi «Segnali d’allarme»), restare con il ferito se qualcun altro va a cercare aiuto.\n\nPer chi è spesso senza copertura: esistono radio d’emergenza e localizzatori satellitari."
  ],
  "Notsignale": [
   "Segnali d’allarme",
   "Segnale d’allarme alpino: dare sei segnali al minuto (gridare, fischiare, lampeggiare), aspettare un minuto, poi ripetere. La risposta: tre segnali al minuto, aspettare un minuto, ripetere.\n\nPer l’elicottero: entrambe le braccia alzate in diagonale come una Y significano YES = «Sì, abbiamo bisogno di aiuto». Un braccio alzato in diagonale e l’altro in diagonale verso il basso come una N significano NO = «No, non abbiamo bisogno di aiuto»."
  ],
  "Die stabile Seitenlage": [
   "La posizione laterale di sicurezza",
   "Per persone prive di sensi che respirano normalmente. Prima controllare il respiro.\n\n- Inginocchiarsi accanto alla persona. Allargare ad angolo retto il braccio dalla tua parte.\n- Mettere l’altro braccio sul petto della persona.\n- Distendere le gambe una accanto all’altra.\n- Girare la persona verso di te tenendola per spalla e anca, finché la pancia è chiaramente rivolta verso terra.\n- Piegare il braccio e la gamba di sopra – sostengono il corpo.\n- Reclinare leggermente la testa all’indietro, in modo che la bocca aperta sia rivolta verso il basso.\n- Chiamare il 144. Proteggere da freddo, caldo e umidità, controllare ripetutamente il respiro.\n\nSe la persona non respira normalmente: subito 144 e rianimare. Comprimere 30 volte al centro del petto, 5–6 cm di profondità, da 100 a 120 volte al minuto, poi 2 ventilazioni – oppure, senza ventilazioni, continuare semplicemente a comprimere. Se c’è un defibrillatore (DAE): accenderlo e seguire le istruzioni.\n\nÈ meglio impararlo in un corso, per esempio presso una sezione di samaritani."
  ],
  "Wiederbelebung (Herzdruckmassage)": [
   "Rianimazione (massaggio cardiaco)",
   "Per una persona che non reagisce e non respira normalmente (nessun respiro o solo respiri isolati, a boccheggio).\n\n- Parlarle ad alta voce, toccarla sulle spalle. Nessuna reazione: chiamare aiuto ad alta voce.\n- Chiamare subito il 144, vivavoce acceso – la centrale d’emergenza può guidarti al telefono. Far portare un defibrillatore (DAE) da qualcuno.\n- Stendere la persona sulla schiena, su una superficie dura.\n- Mettere il palmo della mano al centro del petto, l’altra mano sopra. Braccia tese, spalle in verticale sopra le mani.\n- Comprimere forte e veloce: 5–6 cm di profondità, da 100 a 120 volte al minuto. Dopo ogni compressione rilasciare completamente il petto. Possibilmente senza pause.\n- Chi l’ha imparato: dopo 30 compressioni, 2 ventilazioni (30:2). Chi non può o non vuole ventilare: continuare a comprimere senza pause.\n- Appena c’è il DAE: accenderlo e seguire esattamente le sue istruzioni.\n- Se ci sono più soccorritori: darsi il cambio circa ogni 2 minuti – comprimere stanca, e da stanchi si comprime troppo poco. Cambiare in fretta.\n- Continuare finché il servizio di soccorso subentra o la persona torna a respirare normalmente. Se respira di nuovo: posizione laterale di sicurezza, continuare a controllare il respiro.\n\nNei bambini comprimere di circa un terzo dell’altezza del torace.\n\nL’unico errore è non fare niente. La sicurezza si acquista in un corso (BLS-AED), per esempio presso una sezione di samaritani."
  ],
  "Blutungen": [
   "Emorragie",
   "Ferite che sanguinano molto: premere subito con forza sulla ferita – con quello che c’è a portata di mano (panno pulito, benda, al limite la mano). Se possibile, tenere sollevato il braccio o la gamba che sanguina.\n\nIn caso di emorragia forte chiamare subito il 144 o incaricare qualcuno di farlo. Mettere un bendaggio compressivo robusto e continuare a premere finché arrivano i soccorsi."
  ],
  "Verbrennungen": [
   "Ustioni",
   "Raffreddare per almeno 10 minuti sotto acqua corrente tiepida (circa 15–20 °C, non gelata). Per il rischio di ipotermia raffreddare solo la parte ferita – vale soprattutto per i bambini.\n\n- Non togliere i vestiti attaccati alla pelle.\n- Non mettere mai rimedi casalinghi come farina, dentifricio o olio sulla ferita.\n- Poi coprire con una benda asciutta e pulita.\n\nIn caso di ustioni gravi o estese e nei bambini: chiamare il 144. Nel dubbio far vedere la ferita a un medico."
  ],
  "Verstauchung und Knochenbruch": [
   "Distorsione e frattura",
   "Segni di una frattura: forte dolore, gonfiore, ematoma; il braccio o la gamba non si può muovere o ha una posizione innaturale. Una distorsione spesso sembra simile – nel dubbio trattarla come una frattura.\n\n- Muovere il meno possibile la parte ferita e immobilizzarla – nella posizione meno dolorosa.\n- Non raddrizzare né rimettere mai a posto l’osso da soli.\n- Steccare in modo improvvisato: due oggetti rigidi (bastoni, rami, materassino o giornale arrotolato) ben imbottiti, ai lati. La stecca va oltre l’articolazione sopra e sotto la ferita. Legare con un fazzoletto triangolare, una benda o uno spago – non direttamente sopra la frattura e senza stringere troppo.\n- Lasciare libere le dita delle mani o dei piedi: se diventano fredde, pallide, blu o insensibili, allentare i legacci.\n- Portare un braccio ferito accostato al corpo con un fazzoletto triangolare.\n- Frattura esposta (ferita, osso visibile): coprire in modo sterile, non spingere dentro nulla.\n- Distorsione o contusione – PECH: pausa (immobilizzare), ghiaccio (raffreddare, mai direttamente sulla pelle, con un panno in mezzo), compressione (benda elastica, non troppo stretta), sollevare.\n\nChiamare il 144 se si sospetta una frattura alla gamba, al bacino o alla colonna vertebrale, se la frattura è esposta, se la persona non riesce a camminare da sola o diventa pallida e sudata fredda (shock). In montagna: Rega 1414. Dolore al collo o alla schiena dopo una caduta: non muovere la persona, tenere ferma la testa, 144."
  ],
  "Kopfverletzung und Schock": [
   "Ferita alla testa e shock",
   "Dopo un colpo alla testa o una caduta: far sedere o sdraiare la persona e non lasciarla sola. Una breve perdita di coscienza, vuoti di memoria, vertigini, nausea o mal di testa fanno pensare a una commozione cerebrale – farla visitare da un medico.\n\nSubito 144 in presenza di questi segnali d’allarme – anche se compaiono solo ore dopo (di solito nelle prime 24 ore):\n\n- forte sonnolenza, difficile da svegliare, perdita di coscienza\n- mal di testa che peggiora rapidamente\n- vomito ripetuto\n- confusione, disturbi del linguaggio, comportamento insolito\n- crisi convulsiva\n- intorpidimento o debolezza in una parte del corpo, disturbi della vista, dell’udito o dell’equilibrio\n\nDolore al collo: non muovere la testa. Priva di sensi ma respira normalmente: posizione laterale di sicurezza. Non respira normalmente: rianimazione.\n\nShock: dopo un incidente, una forte perdita di sangue o una grave reazione allergica la circolazione può cedere. Segni: pelle pallida e fresca, sudore freddo, polso rapido, respiro rapido, agitazione o confusione.\n\n- Chiamare il 144.\n- Fermare le emorragie, stendere la persona in posizione orizzontale.\n- Proteggerla da freddo e caldo: coprire, isolare dal suolo.\n- Non dare nulla da mangiare né da bere.\n- Tranquillizzarla, non lasciarla sola, controllare ripetutamente respiro e coscienza."
  ],
  "Erste-Hilfe-Set für das Camping": [
   "Kit di primo soccorso per il campeggio",
   "- Cerotti di varie misure, compresse sterili, due bende di garza, una benda elastica\n- Disinfettante, pinzetta o carta per zecche, pinzette, forbici\n- Coperta di salvataggio, guanti monouso, fazzoletto triangolare\n- Cerotti per vesciche, pomata cicatrizzante, crema solare, repellente per insetti\n- Antidolorifici e medicamenti personali (sufficienti per qualche giorno in più)\n- Lampada frontale con batterie cariche, fischietto\n\nUna volta all’anno controllare: date di scadenza, rimpiazzare quanto usato."
  ],
  "Gewitter: wie nah ist es?": [
   "Temporale: quanto è vicino?",
   "Conta i secondi tra il lampo e il tuono: tre secondi corrispondono a circa un chilometro. Chi sente il tuono è già a portata (meno di circa 10 km) – ora bisogna cercare riparo. Se tra lampo e tuono passano 10 secondi o meno, c’è pericolo di vita immediato. Il temporale è passato solo quando per mezz’ora non si è più sentito tuonare.\n\nSicuri: edifici solidi e auto chiuse. Non sicuri: alberi isolati, gruppi di alberi, margini del bosco, vette, campo aperto. Una tenda non protegge – è pericolosa quanto stare all’aperto."
  ],
  "Draussen vom Gewitter überrascht": [
   "Sorpresi da un temporale all’aperto",
   "- Allontanarsi da vette, alberi isolati, gruppi di alberi e margini del bosco. Un avvallamento o un sentiero incassato offrono un po’ di riparo – ma non un letto di torrente (piena).\n- Tenere se possibile 10 m di distanza da tutti gli alberi e i rami.\n- Accovacciarsi, piedi ben uniti, se possibile su una base isolante (zaino, materassino).\n- Ogni persona per conto suo, a distanza l’una dall’altra: almeno un metro, meglio tre.\n- Stare lontani dalle recinzioni metalliche; posare biciclette e altri oggetti di metallo.\n- Dalla tenda, passare se possibile in un’auto o in un edificio."
  ],
  "Wolken als Wettervorhersage": [
   "Le nuvole per prevedere il tempo",
   "Sono regole empiriche tramandate. Aiutano a osservare, ma non sono una previsione sicura – fanno parte del quadro anche l’app meteo e la pressione dell’aria in cima al capitolo.\n\n- Cielo a pecorelle al mattino: spesso il tempo cambia nel corso della giornata.\n- Cumuli che già in mattinata crescono molto in altezza: pericolo di temporale nel pomeriggio.\n- Un’incudine in cima a una nuvola: il temporale c’è o sta arrivando.\n- Cirri che si infittiscono e diventano un velo: spesso pioggia nei prossimi uno o due giorni.\n- Un alone intorno al sole o alla luna: arriva umidità, spesso pioggia."
  ],
  "Föhn und Bise": [
   "Favonio e bise",
   "Favonio (föhn): vento di caduta caldo e secco sul versante nord delle Alpi. Visibilità molto limpida, le montagne sembrano vicine. Pericoli: raffiche di tempesta nelle valli del favonio (Reuss, Linth, Reno), pericolo d’incendio boschivo, e quando cessa spesso arriva in fretta la pioggia. Tendere bene la tenda.\n\nBise: vento freddo da nord-est sull’Altopiano, soprattutto sul Lemano e nel Seeland. Si sente molto più freddo di quanto mostri il termometro. Mettere la tenda con il lato stretto verso il vento."
  ],
  "Kälte in der Nacht": [
   "Il freddo della notte",
   "Anche d’estate in montagna di notte fa freddo – circa 0,6 °C in meno ogni 100 metri di quota, con cielo sereno ancora più freddo.\n\n- Il materassino è più importante del sacco a pelo: è da sotto che si perde più calore.\n- Vestiti asciutti per la notte, non quelli sudati del giorno.\n- Berretto in testa, mangiare qualcosa prima di dormire e bere caldo, muoversi un po’.\n- Una borraccia d’acqua calda (ben chiusa) nel sacco a pelo scalda per ore."
  ],
  "Zecken": [
   "Zecche",
   "In Svizzera le zecche si trovano fino a circa 2000 m di quota; possono trasmettere la meningoencefalite da zecche (FSME) e la borreliosi. Tutta la Svizzera tranne il Cantone Ticino è considerata zona a rischio FSME; lì la vaccinazione è in genere raccomandata dai 3 anni – chiedi alla tua medica o al tuo medico.\n\n- Pantaloni lunghi, calze sopra i pantaloni, repellente per zecche.\n- La sera controllare tutto il corpo, anche cavo del ginocchio, inguine, ascelle, attaccatura dei capelli (nei bambini la testa!).\n- Afferrare subito una zecca con una pinzetta sottile, una pinza o una carta per zecche direttamente sopra la pelle e tirarla fuori dritta con una trazione costante. Non schiacciarla, niente olio, niente colla. Poi disinfettare il punto.\n- Segnare il punto e annotare la data. Se nelle settimane seguenti diventa rosso e si allarga (eritema migrante) o compaiono febbre e dolori alle articolazioni: dal medico."
  ],
  "Unterkühlung": [
   "Ipotermia",
   "Chi ha freddo a lungo perde più calore di quanto il corpo possa produrne. Il brivido è il riscaldamento del corpo.\n\n- Proteggere da un ulteriore raffreddamento: al riparo da vento e umidità, coprire (sacco a pelo, coperta di salvataggio, giacche) e isolare dal suolo freddo (materassino, zaino, rami).\n- Non aspettare troppo a lungo per dare l’allarme – soprattutto nella stagione fredda: 144 o Rega 1414.\n- Se la persona è confusa, molto sonnolenta o priva di sensi, è un’emergenza."
  ],
  "Erfrierungen": [
   "Congelamenti",
   "Con il freddo e il vento gelano prima dita delle mani, dita dei piedi, naso, orecchie e guance. Vestiti bagnati, scarpe strette e sfinimento peggiorano le cose.\n\nRiconoscere: la pelle diventa bianca o grigiastra e insensibile. Se il congelamento è più profondo, la pelle si gonfia e forma vesciche; molto in profondità è dura e fredda. Spesso non ce se ne accorge da soli – guardatevi a vicenda in faccia.\n\n- Pensare prima all’ipotermia: al riparo da vento e freddo, avvolgere bene. Se la persona è sveglia, darle qualcosa di caldo da bere.\n- Riscaldare lentamente con il calore del corpo: mani fredde sotto le ascelle, piedi freddi contro la pancia di un’altra persona. Dove possibile in acqua piacevolmente calda (circa 37–39 °C, non bollente). Riscaldarsi può far molto male.\n- Non sfregare, non strofinare con la neve, non massaggiare.\n- Niente calore diretto: non vicino al fuoco, niente termoforo – la persona non sente se si scotta.\n- Non scongelare se il punto potrebbe gelare di nuovo dopo: un nuovo congelamento fa più danni. Riscaldare solo in un luogo caldo e sicuro.\n- Non bucare le vesciche, coprirle in modo largo e asciutto.\n\nOgni congelamento con vesciche, cambiamento di colore o insensibilità va mostrato a un medico. In montagna: 144 o Rega 1414."
  ],
  "Hitze und Sonne": [
   "Caldo e sole",
   "Colpo di calore: la pelle è calda o arrossata, secca o umida; possono aggiungersi stordimento, vomito e temperatura corporea elevata. Un colpo di calore è pericoloso per la vita – subito 144.\n\n- Portare la persona in un luogo più fresco, allentare i vestiti stretti.\n- Mettere panni freschi e umidi, fare aria. Se necessario raffreddare più in fretta: impacchi freddi su nuca, ascelle, inguine, polsi e caviglie.\n- Se la persona è cosciente: farle bere acqua fresca a piccoli sorsi.\n- Prevenire: cappello, bere molto, pausa nella calura di mezzogiorno, protezione solare."
  ],
  "Höhenkrankheit": [
   "Mal di montagna",
   "Da circa 2400 m di quota chiunque può soffrire di mal di montagna – anche chi è ben allenato. I disturbi compaiono di solito 6–10 ore dopo la salita, spesso nella prima notte.\n\nSegni: mal di testa, con nausea, inappetenza, vertigini, stanchezza, debolezza o sonno disturbato.\n\nLa regola più importante: chi sta male in quota non sale più in alto.\n\n- Disturbi leggeri: restare alla stessa quota, riposare, bere a sufficienza – proseguire solo quando è passato del tutto.\n- Se non migliora o peggiora: scendere. 500–1000 m più in basso di solito aiuta in fretta.\n- Emergenza – scendere subito, mai da soli, e cercare aiuto (144 / Rega 1414): confusione, andatura incerta e barcollante, fiato corto già a riposo, tosse con rantoli o gorgoglii, labbra blu.\n\nPrevenire: salire lentamente. Sopra i 3000 m dormire ogni giorno al massimo circa 500 m più in alto e fare un giorno di riposo ogni 3–4 notti. Conta più la quota in cui si dorme che il punto più alto della giornata. In Svizzera riguarda soprattutto le notti in capanne situate molto in alto."
  ],
  "Schlangen in der Schweiz": [
   "Serpenti in Svizzera",
   "In Svizzera ci sono otto specie di serpenti; solo due sono velenose: la vipera comune (aspis) e il marasso. Vivono soprattutto su pendii soleggiati del Giura e delle Alpi; sull’Altopiano praticamente non ci sono.\n\nLe vipere hanno la pupilla a fessura, le bisce innocue la pupilla rotonda. Colore e disegno variano moltissimo in tutte le specie e non servono a riconoscerle. Un serpente indigeno più lungo di 90 cm è sicuramente innocuo. Ma nessuno ha bisogno di avvicinarsi tanto: non toccare, lasciare al serpente una via di fuga o passare tranquillamente a circa 2 m di distanza. In Svizzera tutti i serpenti sono protetti.\n\nDopo un morso:\n\n- Mantenere la calma. Togliere anelli e orologio dal braccio morso.\n- Disinfettare la ferita, immobilizzare il braccio o la gamba.\n- Andare con calma dal medico o in ospedale – ogni morso di serpente velenoso va seguito da un medico, anche senza disturbi. Aiuto: 144, Tox Info 145.\n- Non legare, non incidere, non succhiare, niente ghiaccio, niente alcol.\n\nI morsi sono rari, e i casi gravi l’eccezione; pericolose sono soprattutto le reazioni allergiche."
  ],
  "Wespen und Bienen": [
   "Vespe e api",
   "- Nessun movimento brusco. Non lasciare in giro avanzi di cibo e bevande aperte.\n- Puntura: togliere il pungiglione il più presto possibile senza schiacciare la sacca del veleno – spingerlo di lato con l’unghia o con una carta. Raffreddare (acqua fredda, gel refrigerante).\n- Puntura al collo, in bocca o in gola: subito 144 – il gonfiore può chiudere le vie respiratorie.\n- 144 anche in caso di segni di una grave reazione allergica: eruzione su tutto il corpo, battito accelerato, vertigini, difficoltà a respirare. Le persone allergiche hanno sempre con sé il loro kit d’emergenza."
  ],
  "Blasen an den Füssen": [
   "Vesciche ai piedi",
   "Reagire presto: se senti un punto caldo che sfrega, metti subito un cerotto per vesciche, prima che la vescica si formi. Non bucare una piccola vescica, proteggerla con un cerotto per vesciche. Buone calze (non di cotone), scarpe rodate, controllare l’allacciatura."
  ],
  "Zuerst lesen: die Regeln": [
   "Da leggere prima: le regole",
   "Non mangiare mai basandosi solo su questo almanacco o su un’app. Immagini e descrizioni aiutano a imparare, ma non possono sostituire un esperto.\n\n- Mangia solo ciò che conosci con assoluta sicurezza – «probabilmente» non basta.\n- Bambini: niente dalla natura in bocca senza chiedere.\n- Far sempre controllare i funghi da un controllo ufficiale dei funghi.\n- Sospetto di avvelenamento: subito Tox Info Suisse, telefono 145. In caso di emergenza medica: 144.\n- Conservare parti di piante, resti di funghi, scarti di pulitura e anche il vomito – gli esperti possono riconoscervi la specie.\n\nMoveEye aiuta a conoscere: con «🌿 Determinare» nello zaino digitale, MoveEye propone specie per una foto. È un indizio per cercare, non un via libera per mangiare."
  ],
  "Bärlauch und seine giftigen Doppelgänger": [
   "L’aglio orsino e i suoi sosia velenosi",
   "Lo scambio tra aglio orsino e colchico è un «classico» tra gli avvelenamenti.\n\n- Aglio orsino: ogni foglia ha un picciolo lungo e sottile e spunta da sola dal terreno. Stropicciata odora d’aglio.\n- Mughetto: due o tre foglie avvolgono un fusto comune. Velenoso (può provocare disturbi del ritmo cardiaco).\n- Colchico: tre o quattro foglie carnose senza picciolo avvolgono il fusto come in un tulipano. Molto velenoso – a seconda della quantità può essere mortale per un bambino.\n\nMughetto e colchico non hanno odore. Ma il test dell’odore da solo non basta – quindi guardare ogni foglia una per una. Se una foglia non odora d’aglio: via.\n\nCon il colchico i disturbi spesso compaiono solo da due a sei ore dopo il pasto: bruciore in bocca, nausea, vomito, diarrea. Allora chiamare subito il 145."
  ],
  "Heidelbeere oder Tollkirsche?": [
   "Mirtillo o belladonna?",
   "I mirtilli crescono su arbusti bassi (fino a circa 50 cm). La bacca è opaca, il suo succo macchia molto.\n\nLa belladonna è una pianta erbacea che arriva a 1,5 m. La sua bacca nera è lucida, misura 10–15 mm e sta in una stella verde a cinque punte. È molto velenosa: basta una sola bacca perché un bambino piccolo stia male.\n\nSe un bambino ha mangiato una bacca sconosciuta: chiamare Tox Info Suisse (145) e determinare la pianta il più esattamente possibile – portare un rametto o una foto.\n\nCi sono ancora altre bacche scure velenose. Quindi: mangiare solo ciò che un adulto conosce con sicurezza – nel dubbio lasciare stare."
  ],
  "Brennnessel": [
   "Ortica",
   "Ogni bambino riconosce l’ortica – punge. Per questo è una buona pianta per cominciare. Cotte o sbollentate, le foglie non pungono più.\n\n- Riconoscere: fusto eretto e quadrangolare, foglie opposte, appuntite e grossolanamente dentate, ovunque sottili peli urticanti.\n- Raccogliere: le giovani cime tenere con le foglie più in alto, finché i fusti sono ancora morbidi. Con i guanti.\n- Preparare: cuocere come gli spinaci, mettere in una minestra o fare una tisana con le foglie.\n- Non raccogliere ai bordi dei sentieri, lungo le strade, sui percorsi dei cani o in campi concimati. Lavare bene (tenia della volpe), meglio cuocere.\n- Le ortiche bianche (lamio) sono simili, ma non pungono. Ciò che non punge non è un’ortica – nel dubbio lasciare stare."
  ],
  "Löwenzahn und Sauerklee": [
   "Tarassaco e acetosella",
   "Tarassaco (dente di leone): le foglie giovani hanno un gusto leggermente amaro e stanno bene in insalata – meglio raccoglierle prima della fioritura. Si riconosce dalla rosetta di foglie profondamente dentate, dai fusti cavi senza foglie con un solo fiore giallo ciascuno e dal latice bianco. Messe in acqua fredda, le foglie diventano più delicate.\n\nAcetosella dei boschi: piccole foglie simili al trifoglio, formate da tre foglioline a cuore, dal gusto acidulo e fresco. Cresce nel bosco ombroso. Contiene acido ossalico – quindi solo qualche foglia per assaggiare, non un piatto intero.\n\n- Raccogliere solo ciò che conosci con sicurezza, non lungo le strade e sui percorsi dei cani.\n- Lavare bene.\n- Nel dubbio non mangiare. Avvelenamento: Tox Info Suisse 145."
  ],
  "Pilze: nur mit Kontrolle": [
   "Funghi: solo con controllo",
   "Far sempre controllare i funghi raccolti da sé presso un controllo ufficiale prima che finiscano in padella. I punti di controllo vicino a te li trovi presso la VAPKO (vapko.ch).\n\n- Raccogliere solo funghi che conosci.\n- Trasportarli arieggiati in un cesto aperto.\n- Non mangiare funghi crudi.\n\nParticolarmente pericolose sono le amanite mortali. L’amanita falloide ha un cappello da verde chiaro a verde oliva, lamelle bianche, un anello bianco sul gambo e in basso un bulbo in una volva membranosa. Viene scambiata con i prataioli (champignon).\n\nL’insidia: dopo il pasto per lungo tempo non succede nulla. I disturbi (vomito e diarrea violenti) iniziano di solito solo dopo 6–15 ore; poi sembra andare meglio, mentre fegato e reni cedono. Quindi al minimo sospetto agire subito: chiamare il 145, conservare resti di funghi e scarti di pulitura – e tutti quelli che ne hanno mangiato devono andare in ospedale, anche se non sentono nulla."
  ],
  "Wie viel Wasser braucht man?": [
   "Quanta acqua serve?",
   "Circa 2–3 litri per persona al giorno da bere, con il caldo o lo sforzo molto di più. Inoltre acqua per cucinare e lavare le stoviglie. Urina scura significa: bere di più."
  ],
  "Wasser aus Bach und See": [
   "Acqua di ruscello e di lago",
   "Anche l’acqua limpida di montagna può contenere germi (mucche e selvaggina più in alto). Per renderla sicura:\n\n- Bollire: far bollire l’acqua a fondo. In alta quota farla bollire un po’ più a lungo.\n- Filtrare: un filtro per acqua con pori fini trattiene batteri e parassiti, ma di solito non i virus.\n- Pastiglie (cloro o biossido di cloro): rispettare il tempo d’azione indicato sulla confezione.\n\nL’acqua torbida, farla prima passare attraverso un panno o lasciarla riposare perché lo sporco si depositi. Le sorgenti sono in genere meglio dei ruscelli, i ruscelli meglio delle pozze stagnanti."
  ],
  "Wasser finden": [
   "Trovare acqua",
   "- Vegetazione verde e rigogliosa e avvallamenti nel terreno indicano acqua.\n- La sera uccelli e sentieri di animali portano spesso all’acqua.\n- Fontane nei villaggi e sugli alpeggi: rispettare «Acqua non potabile».\n- Al mattino: assorbire la rugiada dall’erba con un panno e strizzarlo (trattarla comunque dopo)."
  ],
  "Bevor du ein Feuer machst": [
   "Prima di accendere un fuoco",
   "Prima di tutto: c’è un divieto di accendere fuochi? In caso di siccità i Cantoni vietano i fuochi nel bosco e vicino al bosco – il divieto vale anche per i posti di grigliata. Informazioni: sito del Cantone, MeteoSvizzera (pericolo d’incendio boschivo), cartelli sul posto.\n\n- Solo su focolari esistenti o con il permesso del proprietario del terreno.\n- Almeno 10 m di distanza da tende, alberi ed erba secca.\n- Tenere pronta acqua o sabbia per spegnere.\n- Con vento forte niente fuoco."
  ],
  "Ein Feuer aufbauen": [
   "Preparare un fuoco",
   "Il fuoco ha bisogno di tre cose: combustibile, calore e aria.\n\n- Esca: erba secca, corteccia di betulla, pigne, ovatta con un po’ di vaselina.\n- Legnetti: rametti sottili e secchi, dallo spessore di un fiammifero a quello di un dito. I rami morti ancora attaccati all’albero sono più secchi di quelli a terra.\n- Legna da ardere: grossa come un braccio, da aggiungere solo quando i legnetti bruciano bene.\n\nA piramide (esca al centro, rametti obliqui sopra come una tenda indiana) – si accende in fretta. A pagoda (legni incrociati a strati come una baita di tronchi) si ottiene una brace regolare per cucinare. Nel fuoco a stella grossi rami sono disposti come raggi intorno alla brace e vengono spinti avanti: economico per lunghe serate. Accendere dal lato del vento."
  ],
  "Feuer richtig löschen": [
   "Spegnere bene il fuoco",
   "Versare acqua, rimestare con un bastone, ancora acqua – finché non sfrigola più niente ed è tutto freddo (tenere la mano sopra). La brace sotto la cenere può covare per giorni e riaccendersi con il vento. Non lasciare mai un fuoco incustodito."
  ],
  "Feuer ohne Streichhölzer": [
   "Fuoco senza fiammiferi",
   "- Acciarino (ferrocerio): far cadere scintille su un’esca molto fine e secca. Funziona anche bagnato.\n- Batteria e lana d’acciaio: tenere i poli di una batteria da 9 volt contro lana d’acciaio fine – diventa subito incandescente.\n- Lente o lente degli occhiali con sole forte.\nEsercitati a casa prima di averne bisogno."
  ],
  "Norden finden mit der Sonne": [
   "Trovare il nord con il sole",
   "Verso mezzogiorno (in Svizzera d’estate verso le 13:30, d’inverno verso le 12:30) il sole è a sud. Al mattino è a est, la sera a ovest.\n\nCon un orologio a lancette: puntare la lancetta delle ore verso il sole. La metà tra la lancetta delle ore e l’1 (ora legale) o il 12 (ora solare) indica il sud.\n\nCon un bastone: piantare un bastone verticale nel terreno e segnare la punta della sua ombra con un sasso. Dopo circa 20 minuti segnare la nuova punta dell’ombra. La linea dal primo al secondo sasso va da ovest a est."
  ],
  "Norden finden in der Nacht": [
   "Trovare il nord di notte",
   "Cercare il Grande Carro (sette stelle luminose a forma di pentola). Prolungare cinque volte la distanza tra le due stelle posteriori della «cassa» – lì si trova la Stella Polare, una stella non particolarmente luminosa. Sta quasi esattamente a nord e non si muove per tutta la notte."
  ],
  "Karte und Handy": [
   "Carta e telefono",
   "- Scarica prima la carta della zona (p. es. l’app swisstopo – mostra anche i sentieri escursionistici e funziona offline).\n- Memorizza punti di riferimento: vette, laghi, campanili, strade.\n- Un foglio con i numeri d’emergenza e l’indirizzo del campeggio va nello zaino – nel caso la batteria sia scarica.\n- Ti sei perso? Fermarsi, riflettere, tornare all’ultimo punto conosciuto. Nella nebbia non proseguire verso l’ignoto."
  ],
  "Kompass: Karte einnorden und Marschzahl": [
   "Bussola: orientare la carta e azimut",
   "Con carta e bussola trovi la direzione anche senza telefono e senza sole. È più facile con una bussola a piastra (base trasparente con ghiera girevole).\n\nOrientare la carta – metterla in modo che corrisponda al paesaggio:\n\n- Appoggiare la bussola piatta sulla carta, con il lato lungo lungo una linea verticale del reticolo.\n- Girare insieme carta e bussola finché l’ago rosso, parallelo a queste linee, indica il bordo superiore della carta (il nord).\n- Ora ogni sentiero sulla carta va nella stessa direzione che fuori.\n\nAzimut – prendere una direzione dalla carta e seguirla:\n\n- Mettere il bordo della base sulla carta in modo che vada dalla tua posizione alla meta; la freccia di direzione indica la meta.\n- Girare la ghiera finché le sue linee nord sono parallele al reticolo e la N indica il bordo superiore della carta. Leggere i gradi sulla ghiera: è l’azimut.\n- Tenere la bussola orizzontale davanti alla pancia e girarti finché l’ago rosso sta esattamente nella freccia nord della ghiera. Ora la freccia di direzione indica la direzione di marcia.\n- Mirare un punto ben visibile in quella direzione (albero, roccia), andarci, mirare di nuovo.\n\nDeclinazione: l’ago indica il nord magnetico, non esattamente il nord della carta. In Svizzera sono attualmente circa 3° verso est – per le escursioni di solito trascurabile (su 1 km circa 50 m). Telefono, coltello, metallo e linee elettriche deviano l’ago: tenersi a distanza."
  ],
  "Wanderzeit rechnen": [
   "Calcolare il tempo di marcia",
   "Regola pratica di Sentieri Svizzeri:\n\n- 4 km di sentiero: 1 ora.\n- In più, ogni 400 m di salita: 1 ora.\n- In più, ogni 800 m di discesa: 1 ora.\n\nSommare i tre tempi. Esempio: 10 km, 600 m in salita, 400 m in discesa: 2 h 30 + 1 h 30 + 30 min = 4 h 30.\n\nÈ tempo di marcia puro, senza pause. Con bambini, uno zaino pesante, nella neve o fuori sentiero calcolare molto di più. Un gruppo è veloce quanto la persona più lenta.\n\nI segnavia gialli calcolano più precisamente, con una formula della Confederazione (4,2 km all’ora su terreno piano, in più secondo salita e discesa). MoveEye calcola il tempo di marcia dei percorsi sulla carta con lo stesso tipo di formula. Dopo qualche segnavia confronta il tuo tempo con quello indicato – così sai se sei più veloce o più lento.\n\nOra del rientro: prima di partire stabilisci a che ora al più tardi tornerai indietro, per essere di ritorno prima del buio."
  ],
  "Den Zeltplatz wählen": [
   "Scegliere il posto per la tenda",
   "- Leggermente rialzato, non in una conca (aria fredda e acqua vi si raccolgono).\n- Non sotto rami morti o grandi alberi isolati.\n- Lontano dai letti dei torrenti – dopo un temporale un ruscello può gonfiarsi in pochi minuti.\n- Entrata al riparo dal vento, tenda con il lato stretto verso il vento.\n- Il campeggio libero in Svizzera è regolato in modo diverso da Cantone a Cantone, vietato nelle riserve naturali e nelle zone di tranquillità per la fauna. Sopra il limite del bosco spesso tollerato per una notte – informarsi prima."
  ],
  "Hochwasser und Steinschlag beim Zeltplatz": [
   "Piene e caduta di sassi vicino alla tenda",
   "Il posto più bello vicino al ruscello è spesso il più pericoloso. Un temporale più in alto nella valle può gonfiare un ruscello in pochi minuti – anche se vicino alla tenda non piove affatto.\n\n- Non campeggiare mai nel letto di un torrente, su banchi di ghiaia o appena sopra l’acqua. Meglio decisamente più in alto del ruscello, con una via di fuga verso l’alto.\n- Legno trascinato, erba impigliata nei cespugli e distese di ghiaia nude mostrano fin dove è già arrivata l’acqua.\n- Evitare i conoidi di deiezione: i detriti a ventaglio ai piedi di un ripido torrente laterale. Con forti piogge lì scendono colate detritiche – fango e sassi, quasi senza preavviso.\n- Segnali d’allarme: l’acqua diventa improvvisamente torbida o marrone, sale, trascina legno; un fruscio o un rombo a monte. Allora allontanarsi subito dal torrente, salire lateralmente sul pendio – non fuggire lungo il torrente.\n- Non campeggiare sotto pareti rocciose, in canaloni o ai piedi di ghiaioni: i sassi cadono soprattutto con pioggia, disgelo e gelo. Sassi freschi e chiari senza licheni e impatti nel terreno mostrano che qui cadono sassi.\n- Non sotto alberi morti o rami secchi – vento e umidità li spezzano.\n- Prima della notte guardare il bollettino meteo e le allerte per temporali e maltempo."
  ],
  "Notunterkunft: Blache oder Tarp spannen": [
   "Riparo d’emergenza: tendere un telo o un tarp",
   "Un telo (tarp) con occhielli e qualche cordino danno in fretta riparo da pioggia, vento e sole – come riparo d’emergenza o come tettoia.\n\n- Ad A (tetto): tendere bene un cordino tra due alberi, all’incirca all’altezza dei fianchi. Mettere il telo a metà sopra, tirare i due lati obliqui verso il basso e fissarli con picchetti o sassi. Protegge bene dalla pioggia; il vento è meglio lasciarlo arrivare su un lato corto.\n- Tettoia (lean-to): un bordo in alto sul cordino o su due bastoni, l’altro bordo basso a terra. Il lato basso è rivolto contro il vento, il lato aperto dalla parte opposta – lì si sta seduti al riparo.\n- Tendere gli angoli con nodi tenditori (vedi capitolo «Nodi»), per poter ritendere – il tessuto bagnato si allenta.\n- Tendere abbastanza inclinato perché la pioggia scoli e non si formino sacche d’acqua.\n- Isolare da sotto: materassino, zaino, rami secchi o foglie. Il suolo raffredda più dell’aria.\n- Non in una conca e non sotto rami secchi (vedi «Scegliere il posto per la tenda»).\n\nEsercitati una volta a casa – con vento e pioggia tutto va più lentamente."
  ],
  "Toilette und Abfall draussen": [
   "Toilette e rifiuti all’aperto",
   "Chi passa la notte all’aperto riporta via tutto – anche ciò che non si porta volentieri.\n\n- Fare i bisogni ad almeno 60–70 m (circa 70 grandi passi) da ruscelli, laghi, sorgenti, sentieri e dall’accampamento.\n- Con una piccola paletta scavare una buca profonda 15–20 cm. Poi ricoprire con la terra tolta.\n- Non lasciare la carta igienica e non bruciarla (pericolo d’incendio): riportarla via in un sacchetto ermetico. Salviette umide, assorbenti e tamponi riportarli sempre via.\n- Dove non si può scavare (roccia, neve, terreno gelato): riportare via tutto in un sacchetto.\n- Lavare le stoviglie e lavarsi i denti anche lontano dall’acqua, con poco sapone; spargere l’acqua di lavaggio, non versarla nel ruscello.\n- Rifiuti: riportare via tutto, anche avanzi di cibo, bucce d’arancia e mozziconi – si decompongono lentamente e attirano animali.\n- Se c’è una toilette (campeggio, capanna, parcheggio): usarla."
  ],
  "Essen und Tiere": [
   "Cibo e animali",
   "Volpi, martore, tassi, cornacchie e cinghiali trovano ogni cibo.\n\n- Non lasciare mai cibo e rifiuti in tenda, ma in auto oppure ben chiusi e appesi in alto.\n- Togliere i rifiuti ogni sera.\n- Non dare mai da mangiare agli animali – perdono la paura e diventano un problema.\n- Le martore amano rosicchiare i cavi nel vano motore: una sostanza odorosa o una protezione anti-martora aiutano, MoveEye le segnala di notte."
  ],
  "Wolf, Bär, Luchs": [
   "Lupo, orso, lince",
   "Il lupo è tornato in molte regioni della Svizzera, singoli orsi dall’Italia attraversano i Grigioni, la lince vive nel Giura e nelle Alpi. Per le persone sono molto raramente pericolosi.\n\n- Incontro con un lupo: fermarsi, farsi notare (parlare forte, farsi grandi), ritirarsi lentamente. Non correre, non dare da mangiare. Cani al guinzaglio.\n- Incontro con un orso: parlare con calma, indietreggiare lentamente, lasciare distanza, non mettersi mai tra l’orsa e i piccoli. Non scappare correndo, non arrampicarsi sugli alberi.\n- Segnalare gli avvistamenti: guardiacaccia del Cantone."
  ],
  "Herdenschutzhunde und Kühe": [
   "Cani da protezione e mucche",
   "Sugli alpeggi i cani da protezione proteggono le pecore. Restare calmi, tenere la distanza, aggirare il gregge, non andare verso il cane, spingere la bici.\n\nLe vacche nutrici difendono i loro vitelli. Non passare tra mucca e vitello, cane al guinzaglio corto – se la mucca attacca, lasciare andare il cane. Passare lentamente e con calma, a distanza."
  ],
  "Im Schnee übernachten": [
   "Pernottare nella neve",
   "Una notte d’inverno in tenda è bellissima – se sacco a pelo e materassino sono adatti al freddo.\n\n- Sacco a pelo: sull’etichetta ci sono temperature secondo norma (EN 13537 o ISO 23537). Conta il valore di comfort («Comfort»): fino a quella temperatura si dorme abbastanza al caldo. Il limite («Limit») significa: rannicchiati e infreddoliti. Il valore estremo serve solo a sopravvivere. Scegli un valore di comfort di qualche grado sotto la temperatura notturna prevista.\n- Materassino: il valore R dice quanto isola dal suolo – più è alto, più è caldo. Sulla neve serve un valore R alto (circa 4–5 o più). Due materassini uno sull’altro: i valori R si sommano.\n- Condensa: respiro e corpo emettono molta umidità durante la notte. Lasciare aperte le aerazioni, non respirare dentro il sacco a pelo, al mattino scuotere la brina dall’interno della tenda prima che si sciolga. Far asciugare il sacco a pelo di giorno.\n- Borraccia calda: una borraccia ben chiusa con acqua calda, infilata in una calza, scalda il sacco a pelo – e al mattino l’acqua non è gelata.\n- Portare le scarpe in tenda in un sacchetto, tenere al caldo la cartuccia del gas durante la notte – il gas brucia male con il freddo.\n- La sera mangiare e bere caldo, muoversi un po’ prima di coricarsi, vestiti asciutti e un berretto per la notte.\n- Battere il posto, costruire un muro di neve come frangivento, sostituire i picchetti con ancoraggi da neve o sacchetti interrati. Mai su un pendio da valanga o sotto (vedi «Valanghe»)."
  ],
  "Lawinen": [
   "Valanghe",
   "Fuori da piste e sentieri segnalati, in inverno le valanghe sono il pericolo più grande.\n\n- Prima di ogni uscita leggere il bollettino delle valanghe dello SLF – su slf.ch o nell’app «White Risk» (SLF e Suva). Esce ogni giorno la sera, in inverno con un aggiornamento al mattino.\n- Cinque gradi di pericolo: 1 debole, 2 moderato, 3 marcato, 4 forte, 5 molto forte. Già il grado 3 «marcato» è critico: vale per circa la metà dei giorni d’inverno, e a questo grado muoiono circa tre vittime di valanga su dieci.\n- Senza formazione sulle valanghe: restare su piste aperte, sentieri invernali e percorsi con racchette segnalati e rispettare le chiusure. Anche lì non sostare né campeggiare sotto pendii ripidi.\n- Sono particolarmente pericolosi i pendii ripidi da circa 30° – contano anche i pendii sopra di te.\n- Segnali d’allarme: valanghe recenti, rumori «whumm», crepe nel manto nevoso, molta neve fresca o vento forte negli ultimi giorni, riscaldamento rapido e forte.\n- Chi va fuori pista: ognuno con ARVA (apparecchio di ricerca in valanga), pala e sonda – e con allenamento. Senza allenamento l’attrezzatura serve a poco. Il CAS e le scuole di montagna offrono corsi.\n\nIncidente da valanga: allertare subito la Rega 1414 (in Vallese il 144) o il 112, poi cercare subito da sé – contano i primi minuti."
  ],
  "Kälte-Biwak und Schneeloch (nur im Notfall)": [
   "Bivacco al freddo e buca nella neve (solo in emergenza)",
   "Se non puoi proseguire per il tempo, il buio o una ferita, un posto riparato è più importante di ogni passo nella direzione sbagliata.\n\n- Prima dare l’allarme (144 / Rega 1414 / 112), finché la batteria basta. Poi risparmiare la batteria, tenere il telefono al caldo sul corpo.\n- Fuori dal vento: dietro un masso, nel bosco, in un avvallamento sottovento – ma mai su un pendio da valanga o sotto.\n- Isolarsi da sotto è la cosa più importante: sedersi su zaino, materassino o rami, mai direttamente sulla neve.\n- Mettere tutto quello che hai, berretto e cappuccio, coperta di salvataggio intorno al corpo, stringersi gli uni agli altri.\n- Una buca nella neve alta protegge dal vento. Tenere la buca piccola, l’entrata più in basso del posto a sedere, praticare con un bastone un foro d’aria nel tetto e tenerlo aperto. Scavare bagna e stanca – una vera grotta di neve richiede allenamento, una pala e molto tempo.\n- Niente alcol – riscalda solo in apparenza.\n\nCi si può esercitare in un corso (CAS, scuole di montagna) – in emergenza non c’è tempo per imparare."
  ],
  "Spuren lesen": [
   "Leggere le tracce",
   "Le tracce si vedono meglio nella neve, nella sabbia umida, nel fango ai bordi dei sentieri e sulle rive. Al mattino, con la luce radente, le impronte sono più nitide.\n\n- Metti accanto qualcosa per confronto (coltellino, moneta) e fotografa dall’alto.\n- Misura lunghezza e larghezza di un’impronta e la distanza tra i passi.\n- Guarda tutta la pista, non solo un’impronta: come sono disposte le impronte?\n- Conta le dita: quattro (cane, volpe, gatto, lepre) o cinque (tasso, martora)?\n\nCosa ha visto la mia telecamera? MoveEye registra gli animali di notte – confronta la traccia del mattino con le registrazioni."
  ],
  "Fuchs, Hund oder Wolf?": [
   "Volpe, cane o lupo?",
   "Tutti e tre lasciano quattro cuscinetti delle dita con unghie e un cuscinetto plantare ben visibile – e sono difficili da distinguere.\n\nVolpe: l’impronta è lunga 5–6 cm e più allungata che nel cane; i due cuscinetti centrali stanno interamente davanti a quelli laterali. Al trotto tranquillo la volpe procede «a filo»: mette le zampe posteriori esattamente nelle impronte delle anteriori, la pista sembra una collana di perle.\n\nCane: di grandezza molto diversa secondo la razza, l’impronta è meno allungata.\n\nLupo: lunga 6–11 cm.\n\nUna sola impronta non basta mai per determinare. Chi crede di aver trovato una traccia di lupo la fotografa con un riferimento di misura e chiede al guardiacaccia del Cantone."
  ],
  "Dachs und Marder": [
   "Tasso e martora",
   "Tasso: cinque dita quasi in fila, davanti le impronte delle robuste unghie da scavo. Lunga 5–10 cm; il tallone non si vede. Nella pista le impronte puntano leggermente verso l’interno.\n\nMartora: cinque dita, lunga 3–7 cm. Poiché le martore si spostano saltando, le loro impronte stanno spesso a coppie affiancate (salto a coppie)."
  ],
  "Reh und Wildschwein": [
   "Capriolo e cinghiale",
   "Capriolo: due unghioni quasi paralleli, di solito lunghi meno di 5 cm. Camminando tranquillo, lo zoccolo posteriore si posa nell’impronta dell’anteriore; in fuga le zampe posteriori atterrano davanti alle anteriori.\n\nCinghiale: dietro i due unghioni si imprimono due dita più piccole, gli «speroni»."
  ],
  "Hase": [
   "Lepre",
   "La pista è inconfondibile: le zampe posteriori, molto più lunghe, si posano a coppie davanti alle anteriori più corte. Le impronte formano una Y, e la pista va nella direzione delle due impronte lunghe.\n\nSotto circa 800 m è di solito una lepre comune, sopra circa 1500 m di solito una lepre variabile."
  ],
  "Spannknoten für Zeltleinen": [
   "Nodo tenditore per i tiranti della tenda",
   "Con il nodo tenditore si può ritendere un tirante: si fa scorrere a mano e si blocca appena il tirante è in tensione.\n\nPassare il tirante intorno al picchetto. Con il capo libero fare due giri intorno alla corda tesa, all’interno dell’asola. Poi accanto, all’esterno – sul lato della tenda – un mezzo collo nello stesso senso: ancora una volta intorno alla corda e far passare il capo tra la corda tesa e la propria corda. Stringere.\n\nSu una corda liscia o rigida questo nodo può scivolare – allora fare un giro in più e controllare dopo aver teso.\n\nEsistono diverse varianti simili; il disegno mostra la variante diffusa tra gli scout (in inglese «taut-line hitch», n. 1855 nel libro dei nodi di Ashley)."
  ],
  "Palstek": [
   "Gassa d’amante",
   "Un’asola fissa che non si stringe e si scioglie facilmente.\n\nFrase per ricordarla: «Il serpente esce dallo stagno, gira intorno all’albero e torna nello stagno.» Stagno = piccola asola nella corda, serpente = capo libero, albero = la corda fissa.\n\nImportante: lo stagno deve essere disposto in modo che il tratto che prosegue verso la grande asola stia sopra la corda fissa – altrimenti non c’è nodo.\n\nLa gassa d’amante può allentarsi se non è in tensione. Per assicurare persone da sola non basta."
  ],
  "Mastwurf": [
   "Nodo parlato",
   "Per fissarsi a un palo rotondo o a un ramo. Con il capo della corda: un giro intorno al palo, incrociare in diagonale sopra il primo giro, ancora un giro e infilare il capo sotto la diagonale.\n\nSi fa in fretta, ma non è molto sicuro: con tiro variabile e su pali spigolosi può scivolare o sciogliersi. Per le cose importanti assicurarlo con due mezzi colli intorno alla corda fissa."
  ],
  "Achterknoten": [
   "Nodo a otto",
   "Il nodo d’arresto per il capo della corda: impedisce che una corda scivoli attraverso un occhiello. Si stringe meno di un nodo semplice e di solito si scioglie più facilmente.\n\nFare un’asola, portare il capo libero una volta tutto intorno alla corda fissa e infilarlo da davanti nell’asola. Finito, sembra un 8."
  ],
  "Kreuzknoten": [
   "Nodo piano",
   "Un nodo per legare e impacchettare: bendaggio, fazzoletto triangolare, pacco, lacci. Due mezzi nodi uno sopra l’altro, il secondo al contrario: «sinistra sopra destra, poi destra sopra sinistra». Fatto bene sta piatto, e i capi liberi stanno paralleli a quelli fissi.\n\nAttenzione: il nodo piano non è un nodo sicuro per unire due corde. Con corde di diametro diverso tende a ribaltarsi e può sciogliersi – non appendervisi mai e non assicurare nulla di pesante.\n\nSe sembra rotondo e i capi escono storti, è un «nodo della nonna» (entrambi i mezzi nodi nello stesso senso): sotto carico può scivolare. Scioglierlo e rifarlo."
  ],
  "Prusik": [
   "Prusik",
   "Un nodo autobloccante: un anello di cordino sottile viene avvolto intorno a una corda più grossa. In tensione blocca, scarico si lascia scorrere. Pratico per tendere un telo su una corda di colmo o per appendere qualcosa a una corda.\n\nMettere l’anello intorno alla corda a bocca di lupo, poi ancora una volta intorno e di nuovo attraverso la propria asola – due giri. Un terzo dà più tenuta. Il cordino deve essere molto più sottile della corda (per una corda da 10 mm per esempio da 4 a 6 mm), altrimenti il nodo non tiene.\n\nArrampicare e assicurare persone si impara in un corso – non da un almanacco."
  ],
  "Zimmermannsschlag": [
   "Nodo del boscaiolo",
   "Per tirare e trascinare tronchi e rami. Si stringe sotto carico e senza carico si scioglie quasi da solo – tiene quindi solo finché c’è tiro.\n\nPassare la corda una volta intorno al tronco, portare il capo libero intorno alla corda fissa e poi avvolgerlo almeno tre volte su sé stesso."
  ],
  "Fuhrmannsknoten (Trucker-Knoten)": [
   "Nodo del camionista",
   "Un paranco fatto di corda, per tendere bene un cordino o fissare un carico.\n\n- Fissare la corda al primo punto.\n- Fare un’asola fissa nella corda – per esempio un nodo a otto con la corda doppia. Dopo un tiro forte può restare bloccata.\n- Portare il capo libero intorno al secondo punto di fissaggio (occhiello, gancio) e riportarlo attraverso l’asola.\n- Tirare il capo: in teoria il paranco fa risparmiare due terzi della forza; a causa dell’attrito il guadagno è molto minore.\n- Mantenere il tiro e assicurare con due mezzi colli intorno alla corda tesa: ogni volta intorno alla corda e attraverso l’asola che si è formata.\n\nNon per ponti di corda né per nulla a cui siano appese persone: l’attrito nell’asola può danneggiare la corda. Per carichi su veicoli usare cinghie di fissaggio omologate."
  ],
  "Was ins Taschenmesser gehört": [
   "Cosa ci vuole in un coltellino",
   "Lama, sega, forbici, apriscatole, punteruolo, pinzette. Un coltellino con sega sostituisce all’aperto molti attrezzi. Usare sempre il coltello lontano dal corpo e chiuderlo dopo l’uso."
  ],
  "Das Sommerdreieck": [
   "Il triangolo estivo",
   "D’estate, la sera, alto a sud c’è un grande triangolo di tre stelle luminose: Vega (Lira), Deneb (Cigno) e Altair (Aquila). Con cielo buio la Via Lattea attraversa proprio questo triangolo."
  ],
  "Kassiopeia und der Grosse Wagen": [
   "Cassiopea e il Grande Carro",
   "Cassiopea sembra una grande W e si trova dall’altra parte della Stella Polare rispetto al Grande Carro. Quando uno è basso, l’altro è alto – insieme si trova sempre la Stella Polare."
  ],
  "Sternschnuppen": [
   "Stelle cadenti",
   "A metà agosto (Perseidi) e a metà dicembre (Geminidi) ci sono più stelle cadenti – in una notte buia fino a una al minuto. Meglio dopo mezzanotte, sdraiati, senza lampada. Gli occhi hanno bisogno di circa 20 minuti per abituarsi al buio – la luce rossa li disturba meno."
  ],
  "Die Internationale Raumstation sehen": [
   "Vedere la Stazione spaziale internazionale",
   "La ISS sembra una stella molto luminosa che attraversa il cielo in pochi minuti senza lampeggiare. Si vede solo al crepuscolo, quando è ancora illuminata dal sole. Gli orari li indicano app e siti delle agenzie spaziali."
  ],
  "Mond: zunehmend oder abnehmend?": [
   "Luna: crescente o calante?",
   "Da una luna nuova alla successiva passano circa 29,5 giorni.\n\n- Crescente: è illuminato il lato destro. È in cielo la sera; la falce sottile tramonta già presto in serata.\n- Luna piena: sorge al tramonto del sole e splende tutta la notte – abbastanza luminosa per camminare senza lampada, ma brutta per le stelle.\n- Calante: è illuminato il lato sinistro. Sorge solo dopo mezzanotte e al mattino è ancora in cielo.\n- Luna nuova: invisibile – le notti più buie, le migliori per la Via Lattea.\n\nRegola per ricordare: la luna «mente». Se sembra una C, non cresce, ma cala. Se con un trattino si può farne una D, cresce.\n\nCom’è la luna stanotte lo mostra «Stanotte» in cima al capitolo."
  ],
  "Planeten am Nachthimmel": [
   "Pianeti nel cielo notturno",
   "I pianeti sembrano stelle luminose, ma scintillano appena – la loro luce è tranquilla. Si spostano lentamente attraverso le costellazioni dello zodiaco, all’incirca sulla stessa via del sole e della luna.\n\n- Venere: dopo la luna la luce più luminosa del cielo notturno. Non è mai lontana dal sole: o dopo il tramonto a ovest («stella della sera») o prima dell’alba a est («stella del mattino») – mai nel cuore della notte.\n- Giove: molto luminoso, bianco-giallastro, spesso visibile tutta la notte. Con un binocolo ben appoggiato si vedono accanto fino a quattro puntini: le sue grandi lune.\n- Saturno: tranquillo e giallastro, meno luminoso di Giove. Per gli anelli serve un piccolo telescopio.\n- Marte: chiaramente rossastro. Ogni due anni abbondanti è vicino alla Terra e allora molto luminoso, nel frattempo passa inosservato.\n- Mercurio: sta così vicino al sole che lo si vede solo raramente, basso nel crepuscolo.\n\nQuali pianeti si trovano dove e quando cambia di mese in mese – un’app di mappe stellari o un calendario astronomico lo mostra."
  ],
  "Der Drache vom Pilatus": [
   "Il drago del Pilatus",
   "Si racconta che un tempo nelle grotte del Pilatus abitassero dei draghi. Un bottaio di Lucerna che in autunno cercava legna cadde in una gola e atterrò proprio in mezzo a due draghi. Non gli fecero nulla – per tutto l’inverno visse con loro e leccò, come loro, l’acqua salata dalle rocce.\n\nIn primavera i draghi spiegarono le ali e volarono via. Il bottaio si aggrappò alla coda dell’ultimo e fu portato fuori dalla gola. A casa raccontò tutto, ma morì poco dopo. Con il suo mantello, si dice, fu fatto un paramento per la chiesa.\n\nPiù tardi un contadino trovò una «pietra del drago» che sarebbe caduta dal cielo – oggi si trova al Museo di storia naturale di Lucerna. (Raccontato secondo un’antica leggenda della Svizzera centrale.)"
  ],
  "Die Teufelsbrücke": [
   "Il ponte del Diavolo",
   "Nella gola della Schöllenen presso Andermatt gli urani volevano costruire un ponte sulla selvaggia Reuss – ma ogni ponte crollava. Allora apparve il diavolo e promise un ponte che avrebbe tenuto. Il suo prezzo: l’anima del primo che l’avesse attraversato.\n\nGli urani accettarono. Quando il ponte fu finito, mandarono per primo un caprone. Il diavolo andò su tutte le furie, afferrò un masso alto come una casa e volle distruggere il ponte. Ma una vecchia incise una croce nel masso, e il diavolo non riuscì più a tenerlo – cadde a valle.\n\nLa «pietra del Diavolo» si trova ancora oggi presso Göschenen. (Raccontato secondo la leggenda urana.)"
  ],
  "Das Vrenelisgärtli": [
   "Il giardinetto di Vreneli",
   "In cima al Glärnisch, nel Cantone di Glarona, c’è un piccolo nevaio che non si scioglie nemmeno d’estate. I glaronesi lo chiamano il «Vrenelisgärtli», il giardinetto di Vreneli.\n\nSi racconta che una ragazza di nome Vreneli si fosse messa in testa di fare un giardino proprio in cima alla montagna – più in alto di tutti gli altri giardini del paese. Nessuno riuscì a farle cambiare idea. Prese semi e una zappa, una grande foglia di cavolo come ombrello, e salì.\n\nLassù cominciò a nevicare, sempre più fitto, giorno e notte. Vreneli non tornò più a valle. La neve coprì il suo giardino, e lassù è ancora oggi. Chi in una giornata limpida guarda in alto vede brillare il giardinetto bianco. (Raccontato secondo la leggenda glaronese.)"
  ],
  "Die Härdmandli": [
   "Gli Härdmandli",
   "Nelle valli dell’Oberland bernese, si racconta, un tempo abitava nelle rocce un popolo piccolo: gli Härdmandli. Erano poco più grandi di un bambino, avevano lunghe barbe e portavano mantelli fino a terra.\n\nDi notte venivano di nascosto dai contadini. Aiutavano a fare il fieno, mungevano le mucche, riportavano le capre smarrite e fino al mattino mettevano tutto in ordine. Per ringraziarli la gente la sera metteva davanti alla porta una ciotolina di latte.\n\nUna sola cosa non volevano: essere osservati. Un pastorello curioso voleva sapere perché i loro mantelli fossero così lunghi. La sera sparse della cenere sul sentiero. Al mattino vi vide piccole impronte come di zampe d’oca – e rise forte. Gli Härdmandli lo sentirono.\n\nDa allora non tornarono più. Chi oggi in una sera tranquilla passa accanto a una parete di roccia, forse sente ancora un leggero fruscio. (Raccontato secondo leggende dell’Oberland bernese.)"
  ],
  "Die Blüemlisalp": [
   "La Blüemlisalp",
   "Dove oggi sopra la valle della Kander brillano i ghiacciai della Blüemlisalp, un tempo ci sarebbe stato un alpeggio con l’erba più grassa di tutto il paese. Il casaro lassù diventò ricco – e superbo.\n\nLastricò il sentiero fino alla sua baita con grandi forme di formaggio, perché la sua amata non si sporcasse i piedi. Ma alla sua vecchia madre, che viveva povera a valle e gli chiedeva un po’ di latte, diede solo latte acido con dentro della sabbia.\n\nAllora scoppiò un temporale come non se n’erano mai visti. Nevicò e nevicò, il ghiaccio coprì il bell’alpeggio – e non si sciolse mai più. I prati fioriti diventarono ghiacciai.\n\nCosì la gente un tempo si spiegava perché lassù, dove il nome parla di fiori («Blüemli»), oggi c’è il ghiaccio eterno. (Raccontato secondo la leggenda dell’Oberland bernese.)"
  ],
  "Warum Füchse in der Nacht bellen": [
   "Perché le volpi abbaiano di notte",
   "Chi campeggia al margine del bosco sente a volte di notte un abbaio rauco, quasi un grido. Sono volpi. D’inverno, nella stagione degli amori, si chiamano su grandi distanze. D’estate si sentono i piccoli che giocano davanti alla tana e si capiscono con brevi versi.\n\nLe volpi sono curiose e si avvicinano alle tende se c’è odore di cibo – MoveEye le vede allora come una piccola figura calda nell’immagine termica. Non sono pericolose; al massimo rubano scarpe o la salsiccia dal tavolo."
  ],
  "Glühwürmchen": [
   "Lucciole",
   "Nelle calde notti di giugno ai margini del bosco e nei giardini brillano piccole luci verdi: lucciole. Sono coleotteri; le femmine stanno nell’erba illuminate, i maschi volano sopra cercandole. La luce nasce senza calore – quasi senza perdita di energia.\n\nLa luce artificiale le disturba nel trovare il partner. Quindi: se vedete delle lucciole, spegnete le lampade e guardate semplicemente."
  ]
 },
 "w": {
  "Die wichtigsten Nummern.": "I numeri più importanti.",
  "Sanität": "Ambulanza",
  "Euro-Notruf": "Emergenza europea",
  "Polizei": "Polizia",
  "Feuerwehr": "Pompieri",
  "Tox Info (Gift)": "Tox Info (veleno)",
  "Alpines Notsignal: Pfiff, Lichtblitz oder Ruf.": "Segnale d’allarme alpino: fischio, lampo di luce o grido.",
  "Notsignal: 6 Zeichen pro Minute": "Allarme: 6 segnali al minuto",
  "1 Minute": "1 minuto",
  "1 Minute Pause, wiederholen": "1 minuto di pausa, ripetere",
  "Antwort: 3 Zeichen pro Minute": "Risposta: 3 segnali al minuto",
  "= «Verstanden»": "= «Capito»",
  "Zeichen für den Helikopter: ruhig stehen bleiben, nicht winken.": "Segnali per l’elicottero: restare fermi, non salutare con la mano.",
  "Y = Ja, Hilfe!": "Y = Sì, aiuto!",
  "N = Nein": "N = No",
  "1. Den Arm, der dir zugewandt ist, rechtwinklig abspreizen (Blick von oben).": "1. Allargare ad angolo retto il braccio dalla tua parte (vista dall’alto).",
  "naher Arm:": "braccio vicino:",
  "rechtwinklig abspreizen": "ad angolo retto",
  "(du kniest auf dieser Seite)": "(sei in ginocchio da questo lato)",
  "2. Den anderen Arm auf die Brust legen, die Beine gestreckt nebeneinander.": "2. Mettere l’altro braccio sul petto, le gambe distese una accanto all’altra.",
  "anderer Arm auf die Brust": "altro braccio sul petto",
  "Beine gestreckt": "gambe distese",
  "nebeneinander": "una accanto all’altra",
  "3. An Schulter und Hüfte fassen und die Person zu dir drehen.": "3. Afferrare spalla e anca e girare la persona verso di te.",
  "an Schulter und Hüfte": "a spalla e anca",
  "zu dir drehen": "girare verso di te",
  "4. Oberen Arm und oberes Bein anwinkeln, Kopf leicht nach hinten, Mund nach unten.": "4. Piegare il braccio e la gamba di sopra, testa leggermente all’indietro, bocca verso il basso.",
  "oberer Arm und oberes Bein angewinkelt": "braccio e gamba di sopra piegati",
  "Kopf nach hinten, Mund nach unten": "testa all’indietro, bocca in giù",
  "Starke Blutung: drücken, hochhalten, Hilfe rufen.": "Emorragia forte: premere, sollevare, chiamare aiuto.",
  "fest auf": "premere forte",
  "die Wunde": "sulla ferita",
  "drücken": "",
  "wenn es": "se",
  "geht:": "possibile:",
  "hochhalten": "sollevare",
  "Druck-": "bendaggio",
  "verband,": "compressivo,",
  "144 anrufen": "chiamare il 144",
  "Verbrennung: kühlen – und was nicht auf die Wunde gehört.": "Ustione: raffreddare – e cosa non va sulla ferita.",
  "nur die verletzte": "solo il punto",
  "Stelle": "ferito",
  "mind. 10 Min.": "almeno 10 min",
  "handwarmes,": "acqua tiepida,",
  "fliessendes": "corrente",
  "Wasser": "",
  "Mehl": "farina",
  "Öl": "olio",
  "Zahn-": "denti-",
  "pasta": "fricio",
  "Wo man sicher ist – und wo nicht.": "Dove si è al sicuro – e dove no.",
  "Füsse zusammen,": "piedi uniti,",
  "in die Hocke": "accovacciato",
  "Auto,": "auto,",
  "festes Haus": "edificio solido",
  "Bäume,": "alberi,",
  "Waldrand": "margine del bosco",
  "Gipfel,": "vetta,",
  "freies Feld": "campo aperto",
  "Zelt": "tenda",
  "etwas Schutz: Mulde,": "un po’ di riparo: avvallamento,",
  "Hohlweg": "sentiero incassato",
  "In die Hocke, Füsse eng zusammen.": "Accovacciarsi, piedi ben uniti.",
  "Erfahrungsregeln zu hohen Wolken.": "Regole empiriche sulle nuvole alte.",
  "Federwolken": "Cirri",
  "werden dichter:": "diventano più fitti:",
  "oft bald Regen": "spesso presto pioggia",
  "Hof um Sonne oder Mond": "Alone intorno a sole o luna",
  "Feuchtigkeit kommt": "arriva umidità",
  "Schäfchenwolken": "Cielo a pecorelle",
  "am Morgen: oft Umschwung": "al mattino: spesso un cambiamento",
  "Quellwolken: wachsen sie hoch, droht ein Gewitter.": "Cumuli: se crescono in altezza, minaccia un temporale.",
  "Schönwetter": "Bel tempo",
  "wächst hoch": "cresce in alto",
  "Amboss = Gewitter": "Incudine = temporale",
  "Quellwolken (Cumulus)": "Cumuli",
  "schon am Vormittag hoch:": "già alti al mattino:",
  "Gewitter am Nachmittag": "temporale nel pomeriggio",
  "Zecke entfernen: fassen, gerade ziehen, danach desinfizieren.": "Togliere una zecca: afferrare, tirare dritto, poi disinfettare.",
  "nah an der Haut fassen, gerade ziehen": "afferrare vicino alla pelle, tirare dritto",
  "quetschen": "schiacciare",
  "Öl, Leim": "olio, colla",
  "abwarten": "aspettare",
  "Hitze und Kälte: das Wichtigste auf einen Blick.": "Caldo e freddo: l’essenziale in breve.",
  "Hitze": "Caldo",
  "an einen": "in un",
  "kühlen Ort": "luogo fresco",
  "feuchte Tücher,": "panni umidi,",
  "fächeln": "sventolare",
  "kleine Schlucke": "piccoli sorsi",
  "Hitzschlag: sofort 144": "Colpo di calore: subito 144",
  "Kälte": "Freddo",
  "aus Wind": "fuori da vento",
  "und Nässe": "e bagnato",
  "zudecken": "coprire",
  "vom Boden": "isolare",
  "isolieren": "dal suolo",
  "früh alarmieren": "allarmare presto",
  "Vipern und Nattern unterscheiden sich an der Pupille – aber so nah geht man nicht heran.": "Vipere e bisce si distinguono dalla pupilla – ma non ci si avvicina tanto.",
  "Viper: giftig": "Vipera: velenosa",
  "Pupille ein Schlitz": "pupilla a fessura",
  "Natter: harmlos": "Biscia: innocua",
  "Pupille rund": "pupilla rotonda",
  "Farbe und Muster täuschen.": "Colore e disegno ingannano.",
  "Im Zweifel: Abstand halten.": "Nel dubbio: tenere la distanza.",
  "Drei Wege zu sicherem Trinkwasser.": "Tre modi per avere acqua potabile sicura.",
  "abkochen": "bollire",
  "filtern": "filtrare",
  "Tabletten": "pastiglie",
  "Einwirkzeit!": "tempo d’azione!",
  "keine Viren": "non i virus",
  "Eine sichere Feuerstelle.": "Un focolare sicuro.",
  "Steinkreis, Boden frei, nie allein lassen": "cerchio di pietre, suolo libero, mai incustodito",
  "Drei Arten, das Holz zu schichten.": "Tre modi di disporre la legna.",
  "Pyramide": "Piramide",
  "brennt": "si accende",
  "schnell an": "in fretta",
  "Sternfeuer": "Fuoco a stella",
  "sparsam,": "parsimonioso,",
  "nachschieben": "spingere avanti",
  "Pagodenfeuer": "Fuoco a pagoda",
  "Glut zum": "brace per",
  "Kochen": "cucinare",
  "Mit der Zeigeruhr (Beispiel: 16 Uhr Winterzeit).": "Con l’orologio a lancette (esempio: ore 16, ora solare).",
  "(Sommerzeit: 1)": "(ora legale: 1)",
  "Sonne": "Sole",
  "Süden": "Sud",
  "Norden": "Nord",
  "Stundenzeiger": "lancetta delle ore",
  "zur Sonne, Mitte": "verso il sole, metà",
  "zur 12 = Süden": "verso le 12 = sud",
  "Mit einem Stock und seinem Schatten.": "Con un bastone e la sua ombra.",
  "Stock (von oben)": "bastone (dall’alto)",
  "1. Schattenspitze": "1a punta d’ombra",
  "West": "Ovest",
  "2. nach 20 Min.": "2a dopo 20 min",
  "Ost": "Est",
  "Nord": "Nord",
  "Vom Grossen Wagen zum Polarstern; die Kassiopeia liegt gegenüber.": "Dal Grande Carro alla Stella Polare; Cassiopea sta di fronte.",
  "Polarstern": "Stella Polare",
  "= Norden": "= nord",
  "Grosser Wagen": "Grande Carro",
  "5 × verlängern": "prolungare 5 ×",
  "Kassiopeia": "Cassiopea",
  "Guter und schlechter Platz.": "Posto buono e posto cattivo.",
  "leicht erhöht,": "un po’ rialzato,",
  "eben": "piano",
  "Mulde, Bach,": "conca, ruscello,",
  "dürrer Ast": "ramo secco",
  "schmale Seite zum Wind": "lato stretto verso il vento",
  "Wega, Deneb und Atair an einem Sommerabend.": "Vega, Deneb e Altair in una sera d’estate.",
  "Wega": "Vega",
  "Leier": "Lira",
  "Schwan": "Cigno",
  "Atair": "Altair",
  "Adler": "Aquila",
  "Blick nach Süden · Milchstrasse": "Verso sud · Via Lattea",
  "Beide kreisen um den Polarstern.": "Entrambi girano intorno alla Stella Polare.",
  "Um den Hering herum und zurück. Dann das Ende einmal um die gespannte Leine wickeln: vorn hinauf, hinten hinunter.": "Intorno al picchetto e indietro. Poi avvolgere una volta il capo intorno alla corda tesa: davanti in su, dietro in giù.",
  "zum Zelt": "verso la tenda",
  "Hering": "picchetto",
  "Eine zweite Windung daneben, auf der Seite zum Hering (innen in der Schlinge).": "Un secondo giro accanto, dal lato del picchetto (dentro l’asola).",
  "Über die beiden Windungen hinweg auf die Zeltseite. Dort noch einmal vorn hinauf und hinten hinunter – und das Ende zwischen gespannter Leine und eigenem Seil hindurch nach vorn stecken. Festziehen.": "Oltre i due giri, sul lato della tenda. Lì ancora una volta davanti in su e dietro in giù – e far passare il capo in avanti tra la corda tesa e la propria corda. Stringere.",
  "loses Ende": "capo libero",
  "Einen kleinen «Teich» in die feste Leine legen. Wichtig: Das Stück, das weiterläuft, liegt oben über der festen Leine.": "Fare un piccolo «stagno» nella corda fissa. Importante: il tratto che prosegue passa sopra la corda fissa.",
  "feste Leine": "corda fissa",
  "(«Baum»)": "(«albero»)",
  "«Teich»": "«stagno»",
  "Das Ende im Bogen herumführen (das gibt die Schlinge) und von unten durch den Teich nach oben stecken.": "Portare il capo ad arco (questo dà l’asola) e infilarlo dal basso verso l’alto attraverso lo stagno.",
  "Hinter dem «Baum» – der festen Leine – herum.": "Girare dietro l’«albero» – la corda fissa.",
  "Wieder hinunter durch den Teich. Festziehen: mit einer Hand an der festen Leine, mit der anderen an Ende und Schlinge. Das Ende liegt innen in der Schlinge.": "Di nuovo giù attraverso lo stagno. Stringere: una mano sulla corda fissa, l’altra sul capo e sull’asola. Il capo resta dentro l’asola.",
  "Schlinge": "asola",
  "loses": "capo",
  "Ende": "libero",
  "Das Seil vorn über den Pfosten legen und hinten herum zurückführen.": "Mettere la corda davanti sopra il palo e riportarla dietro.",
  "Pfosten": "palo",
  "Schräg nach oben über die erste Windung kreuzen und noch einmal hinten herum.": "Incrociare in diagonale verso l’alto sopra il primo giro e girare ancora dietro.",
  "Das Ende unter der Schräge durchstecken, beide Seiten festziehen. Vorn liegen zwei Windungen unter einer Schräge.": "Infilare il capo sotto la diagonale, stringere entrambi i lati. Davanti ci sono due giri sotto una diagonale.",
  "Eine Schlaufe legen: das Ende über die feste Leine führen.": "Fare un’asola: portare il capo sopra la corda fissa.",
  "Unten herum und hinter der festen Leine wieder nach oben.": "Passare sotto e risalire dietro la corda fissa.",
  "Von vorn in die erste Schlaufe stecken, hinten wieder hinaus, und festziehen. Der fertige Knoten sieht aus wie eine 8.": "Infilare da davanti nella prima asola, uscire dietro e stringere. Il nodo finito sembra un 8.",
  "Die Enden einmal umeinander schlingen: links über rechts und unten durch.": "Intrecciare una volta i capi: sinistro sopra destro e sotto.",
  "Seil A (hell)": "corda A (chiara)",
  "Seil B (dunkel)": "corda B (scura)",
  "Die Enden noch einmal umeinander schlingen, jetzt umgekehrt: rechts über links. Festziehen. Richtig ist es, wenn bei jedem Seil beide Stränge nebeneinander aus derselben Schlaufe kommen.": "Intrecciare ancora una volta i capi, ora al contrario: destro sopra sinistro. Stringere. È giusto se per ogni corda entrambi i tratti escono affiancati dalla stessa asola.",
  "Seil A": "corda A",
  "Seil B": "corda B",
  "beide losen Enden liegen oben": "entrambi i capi liberi stanno sopra",
  "Die Schlinge hinter dem dicken Seil durchführen und durch sich selbst stecken (Ankerstich).": "Passare l’anello dietro la corda grossa e infilarlo in sé stesso (bocca di lupo).",
  "dickes Seil": "corda grossa",
  "Reepschnur-Schlinge": "anello di cordino",
  "Zug": "tiro",
  "Noch einmal herum und wieder durch die eigene Schlinge; die neuen Windungen liegen innen. Sauber nebeneinander legen und festziehen. Für mehr Halt eine dritte Runde.": "Ancora un giro e di nuovo attraverso il proprio anello; i nuovi giri stanno all’interno. Disporli bene affiancati e stringere. Per più tenuta, un terzo giro.",
  "Das Seil einmal um den Stamm legen.": "Passare la corda una volta intorno al tronco.",
  "← Zug": "← tiro",
  "Stamm": "tronco",
  "Das Ende hinter der festen Leine durch und vorn wieder zurück: Es liegt jetzt um die feste Leine.": "Passare il capo dietro la corda fissa e riportarlo davanti: ora sta intorno alla corda fissa.",
  "Das Ende dreimal um das eigene Seil wickeln, das am Stamm anliegt. An der festen Leine ziehen: Die Windungen klemmen sich am Stamm fest.": "Avvolgere il capo tre volte intorno alla propria corda, contro il tronco. Tirare la corda fissa: i giri si bloccano sul tronco.",
  "Die Leine oben festmachen. Auf halber Höhe eine feste Schlaufe in die Leine knoten – zum Beispiel einen Achterknoten mit der doppelt gelegten Leine (hier als Knoten-Punkt gezeichnet).": "Fissare la corda in alto. A metà altezza fare un’asola fissa nella corda – per esempio un nodo a otto con la corda doppia (qui disegnato come un punto).",
  "fester Punkt": "punto fisso",
  "Schlaufenknoten": "nodo ad asola",
  "Schlaufe": "asola",
  "Öse / Haken": "occhiello / gancio",
  "Das Ende unten durch die Öse, hinauf, von hinten durch die Schlaufe und nach unten ziehen. Die drei Stränge wirken wie ein Flaschenzug.": "Il capo giù attraverso l’occhiello, su, da dietro attraverso l’asola e tirare in basso. I tre tratti funzionano come un paranco.",
  "Zug halten. Das Ende vorn über den gespannten Strang, hinten herum und durch die entstandene Schlaufe stecken (halber Schlag).": "Tenere il tiro. Portare il capo davanti sopra il tratto teso, girare dietro e infilarlo nell’asola formata (mezzo collo).",
  "Einen zweiten halben Schlag darunter, gleich herum: wieder durch die entstandene Schlaufe. Festziehen.": "Un secondo mezzo collo sotto, nello stesso senso: di nuovo attraverso l’asola formata. Stringere.",
  "ziehen": "tirare",
  "Trittsiegel im Vergleich. Ein einzelner Abdruck genügt nicht zum Bestimmen.": "Impronte a confronto. Una sola impronta non basta per determinare.",
  "Fuchs": "Volpe",
  "5–6 cm,": "5–6 cm,",
  "länglich": "allungata",
  "Hund": "Cane",
  "rundlicher": "più rotonda",
  "Wolf": "Lupo",
  "Fuchs: mittlere Zehen ganz vor den seitlichen": "Volpe: dita centrali tutte davanti alle laterali",
  "Dachs: Vorderpfote.": "Tasso: zampa anteriore.",
  "Dachs": "Tasso",
  "5 Zehen fast in": "5 dita quasi",
  "einer Reihe,": "in fila,",
  "kräftige Krallen": "unghie robuste",
  "davor": "davanti",
  "5–10 cm lang": "5–10 cm di lunghezza",
  "Marder: Trittsiegel und Paarsprung.": "Martora: impronta e salto a coppie.",
  "Marder": "Martora",
  "5 Zehen,": "5 dita,",
  "Paarsprung: immer zwei": "Salto a coppie: sempre due",
  "Abdrücke nebeneinander": "impronte affiancate",
  "Die Hufabdrücke im Vergleich.": "Le impronte degli zoccoli a confronto.",
  "Reh": "Capriolo",
  "Schalen unter 5 cm": "unghioni sotto 5 cm",
  "Wildschwein": "Cinghiale",
  "dahinter zwei kleine Zehen": "dietro due piccole dita",
  "Das Spurbild des Hasen: die langen Hinterpfoten landen vor den Vorderpfoten.": "La pista della lepre: le lunghe zampe posteriori atterrano davanti alle anteriori.",
  "Laufrichtung": "direzione di marcia",
  "Vorderpfoten": "zampe anteriori",
  "Hinterpfoten davor": "zampe posteriori davanti",
  "Hase": "Lepre",
  "Herzdruckmassage: Mitte der Brust, Arme gestreckt, fest und schnell.": "Massaggio cardiaco: centro del petto, braccia tese, forte e veloce.",
  "5–6 cm tief": "5–6 cm di profondità",
  "100–120 × pro Minute": "100–120 × al minuto",
  "Mitte der Brust": "centro del petto",
  "30 × drücken, 2 × beatmen": "30 compressioni, 2 ventilazioni",
  "– oder ohne Pause nur drücken": "– o solo comprimere senza pause",
  "Unterarm behelfsmässig geschient: gepolsterte Stöcke über Ellbogen und Handgelenk hinaus.": "Avambraccio steccato in modo improvvisato: bastoni imbottiti oltre gomito e polso.",
  "Schiene über beide Gelenke hinaus": "stecca oltre entrambe le articolazioni",
  "Bruch: hier nicht binden": "frattura: non legare qui",
  "Finger frei lassen und prüfen": "lasciare libere le dita e controllare",
  "Verstauchung oder Prellung: PECH.": "Distorsione o contusione: PECH (riposo, ghiaccio, compressione, sollevare).",
  "Pause": "Riposo",
  "ruhigstellen": "immobilizzare",
  "Eis": "Ghiaccio",
  "kühlen, nie direkt": "raffreddare, mai diretto",
  "Compression": "Compressione",
  "elastische Binde": "benda elastica",
  "Hochlagern": "Sollevare",
  "Arm / Bein hoch": "braccio / gamba in alto",
  "Guter und schlechter Platz: weg vom Bach, nicht unter Fels und dürren Ästen.": "Posto buono e cattivo: lontano dal ruscello, non sotto rocce e rami secchi.",
  "Zwei einfache Formen: A-Form gegen Regen, Lean-to mit dem Rücken zum Wind.": "Due forme semplici: ad A contro la pioggia, a tettoia con le spalle al vento.",
  "Schnur zwischen": "corda tra",
  "zwei Bäumen": "due alberi",
  "Wind": "vento",
  "A-Form": "Ad A",
  "Dach bei Regen": "tetto con la pioggia",
  "Lean-to": "Tettoia",
  "Rücken zum Wind": "spalle al vento",
  "Ein kleines Loch, weit weg vom Wasser – Papier wieder mitnehmen.": "Una piccola buca, lontano dall’acqua – riportare la carta.",
  "15–20 cm tief": "15–20 cm di profondità",
  "Bach, See": "ruscello, lago",
  "mindestens 60–70 m": "almeno 60–70 m",
  "Loch": "buca",
  "Papier im Säckli mitnehmen": "riportare la carta in un sacchetto",
  "Karte einnorden: die rote Nadel parallel zum Gitter nach oben.": "Orientare la carta: l’ago rosso parallelo al reticolo, verso l’alto.",
  "1. Platte an eine": "1. Base lungo una",
  "Gitterlinie legen": "linea del reticolo",
  "2. Karte und": "2. Girare carta",
  "Kompass zusammen": "e bussola insieme",
  "drehen, bis die": "finché l’ago",
  "rote Nadel": "rosso",
  "zum oberen": "indica il bordo",
  "Kartenrand zeigt": "superiore della carta",
  "Der Marschzahl folgen: Nadel im Nordpfeil, dann zeigt der Richtungspfeil den Weg.": "Seguire l’azimut: ago nella freccia nord, allora la freccia di direzione indica la via.",
  "Richtungspfeil =": "freccia di direzione =",
  "Marschrichtung": "direzione di marcia",
  "rote Nadel genau": "ago rosso esattamente",
  "im Nordpfeil": "nella freccia nord",
  "Marschzahl beim": "leggere l’azimut",
  "Strich ablesen:": "alla tacca:",
  "hier 60°": "qui 60°",
  "Die fünf Gefahrenstufen des Lawinenbulletins.": "I cinque gradi di pericolo del bollettino delle valanghe.",
  "gering": "debole",
  "mässig": "moderato",
  "erheblich – schon kritisch": "marcato – già critico",
  "gross": "forte",
  "sehr gross": "molto forte",
  "Bulletin: slf.ch oder App «White Risk»": "Bollettino: slf.ch o app «White Risk»",
  "Die Mondphasen, wie man sie in der Schweiz sieht.": "Le fasi lunari come si vedono in Svizzera.",
  "zunehmend": "crescente",
  "Vollmond": "Luna piena",
  "abnehmend": "calante",
  "am Abend": "la sera",
  "am Morgen": "al mattino",
  "Leuchtet rechts (D): nimmt zu.": "Illuminata a destra: crescente.",
  "Leuchtet links (C): nimmt ab.": "Illuminata a sinistra: calante.",
  "Jedes Blatt einzeln prüfen.": "Controllare ogni foglia una per una.",
  "Bärlauch": "Aglio orsino",
  "jedes Blatt hat": "ogni foglia ha",
  "eigenen Stiel,": "il suo picciolo,",
  "riecht nach": "odora di",
  "Knoblauch": "aglio",
  "Maiglöckchen": "Mughetto",
  "2–3 Blätter an": "2–3 foglie su",
  "einem Stiel,": "un fusto,",
  "giftig": "velenoso",
  "Herbstzeitlose": "Colchico",
  "ohne Stiel,": "senza picciolo,",
  "wie eine Tulpe,": "come un tulipano,",
  "sehr giftig": "molto velenoso",
  "Die Beeren im Vergleich (vergrössert).": "Le bacche a confronto (ingrandite).",
  "Heidelbeere": "Mirtillo",
  "matt, Saft färbt stark": "opaco, il succo macchia molto",
  "Strauch bis 50 cm": "arbusto fino a 50 cm",
  "Tollkirsche": "Belladonna",
  "glänzend, 10–15 mm,": "lucida, 10–15 mm,",
  "sitzt in grünem Stern": "in una stella verde",
  "hochgiftig": "altamente velenosa",
  "Merkmale des Grünen Knollenblätterpilzes. Ein Bild ersetzt keine Pilzkontrolle.": "Caratteristiche dell’amanita falloide. Un’immagine non sostituisce il controllo dei funghi.",
  "Lamellen weiss": "lamelle bianche",
  "weisser Ring": "anello bianco",
  "Knolle in einer": "bulbo in una",
  "häutigen Hülle": "volva membranosa",
  "Knollenblätterpilz": "Amanita falloide",
  "Hut hell- bis olivgrün": "cappello da verde chiaro a oliva",
  "Geprüft mit: Samariter Schweiz (Erste Hilfe – Grundlagen), Rega (Notrufnummern; Wallis: KWRO über 144), Notfallblatt von SAC und J+S.": "Verificato con: Samaritani svizzeri (primo soccorso – basi), Rega (numeri d’emergenza; Vallese: KWRO tramite il 144), scheda d’emergenza del CAS e di G+S.",
  "Geprüft mit: Rega («So alarmieren Sie richtig», Magazin 1414 Nr. 94), Notfallblatt von SAC und J+S.": "Verificato con: Rega («Come allarmare correttamente», rivista 1414 n. 94), scheda d’emergenza del CAS e di G+S.",
  "Geprüft mit: Notfallblatt von SAC und J+S.": "Verificato con: scheda d’emergenza del CAS e di G+S.",
  "Geprüft mit: Samariter Schweiz («Stabile Seitenlage – Übung hilft», «Erste Hilfe – Grundlagen») und Helsana («Stabile Seitenlage»).": "Verificato con: Samaritani svizzeri («Posizione laterale di sicurezza», «Primo soccorso – basi») e Helsana («Posizione laterale di sicurezza»).",
  "Geprüft mit: Samariter Schweiz (Blutungen), Notfallblatt von SAC und J+S (hochhalten, Druckverband).": "Verificato con: Samaritani svizzeri (emorragie), scheda d’emergenza del CAS e di G+S (sollevare, bendaggio compressivo).",
  "Geprüft mit: Samariter Schweiz (Verbrennungen), Kinderspital Zürich (Verbrennungs- und Verbrühungsgefahren).": "Verificato con: Samaritani svizzeri (ustioni), Ospedale pediatrico di Zurigo (pericoli di ustioni e scottature).",
  "Geprüft mit: VDE Blitzschutz («Blitzschutz im Freien»), wetter.com.": "Verificato con: VDE Blitzschutz («protezione dai fulmini all’aperto»), wetter.com.",
  "Überlieferte Erfahrungsregeln, ohne geprüfte Quelle.": "Regole empiriche tradizionali, senza fonte verificata.",
  "Geprüft mit: BAG (Frühsommer-Meningoenzephalitis FSME).": "Verificato con: UFSP (meningoencefalite da zecche).",
  "Geprüft mit: Notfallblatt von SAC und J+S, Rega («How to protect yourself from hypothermia»).": "Verificato con: scheda d’emergenza del CAS e di G+S, Rega («How to protect yourself from hypothermia»).",
  "Geprüft mit: Samariter Schweiz (Hitzschlag).": "Verificato con: Samaritani svizzeri (colpo di calore).",
  "Geprüft mit: Merkblatt «Giftschlangen – was tun?» (Kanton Schwyz).": "Verificato con: promemoria «Serpenti velenosi – cosa fare?» (Cantone di Svitto).",
  "Geprüft mit: Helsana («Bienenstich: Was tun?»).": "Verificato con: Helsana («Puntura d’ape: cosa fare?»).",
  "Aufbau der Knoten geprüft mit Wikipedia (Bowline, Kreuzknoten, Clove hitch, Taut-line hitch, Zimmermannsstek, Prusikknoten, Fuhrmannsknoten, Figure-eight knot). Die Zeichnungen sind eigene und aus der Kreuzungsfolge gerechnet.": "Struttura dei nodi verificata con Wikipedia (gassa d’amante, nodo piano, nodo parlato, nodo tenditore, nodo del boscaiolo, nodo Prusik, nodo del camionista, nodo a otto). I disegni sono propri e calcolati dalla sequenza degli incroci.",
  "Geprüft mit: Infoblatt «Wildtierspuren» (Naturzentrum Glarnerland), waldwissen.net («Die Kunst des Fährtenlesens»), familienleben.ch.": "Verificato con: scheda «Tracce di animali selvatici» (Naturzentrum Glarnerland), waldwissen.net («L’arte di leggere le tracce»), familienleben.ch.",
  "Geprüft mit: Infoblatt «Wildtierspuren» (Naturzentrum Glarnerland), waldwissen.net.": "Verificato con: scheda «Tracce di animali selvatici» (Naturzentrum Glarnerland), waldwissen.net.",
  "Geprüft mit: Infoblatt «Wildtierspuren» (Naturzentrum Glarnerland), waldwissen.net, familienleben.ch.": "Verificato con: scheda «Tracce di animali selvatici» (Naturzentrum Glarnerland), waldwissen.net, familienleben.ch.",
  "Geprüft mit: BLV (Speisepilze), Tox Info Suisse (Merkblatt Knollenblätterpilze), Samariter Schweiz (Nummer 145).": "Verificato con: USAV (funghi commestibili), Tox Info Suisse (scheda amanite), Samaritani svizzeri (numero 145).",
  "Geprüft mit: SRF («Der Bärlauch und seine giftigen Doppelgänger»).": "Verificato con: SRF («L’aglio orsino e i suoi sosia velenosi»).",
  "Geprüft mit: Tox Info Suisse («Red berries, black berries …»), gartenjournal.net (Heidelbeere).": "Verificato con: Tox Info Suisse («Red berries, black berries …»), gartenjournal.net (mirtillo).",
  "Geprüft mit: BLV (Speisepilze), Tox Info Suisse (Merkblatt Knollenblätterpilze), wissen.de (Merkmale).": "Verificato con: USAV (funghi commestibili), Tox Info Suisse (scheda amanite), wissen.de (caratteristiche).",
  "Geprüft mit: Rega (Erste-Hilfe-Flyer), J+S-Merkblatt «BLS-AED Reanimation» (BASPO), Helsana («Erste Hilfe bei Herzstillstand»).": "Verificato con: Rega (volantino primo soccorso), scheda G+S «BLS-AED Rianimazione» (UFSPO), Helsana («Primo soccorso in caso di arresto cardiaco»).",
  "Geprüft mit: Rega (Erste-Hilfe-Flyer), Helsana («Erste Hilfe: Notfälle von A bis Z»).": "Verificato con: Rega (volantino primo soccorso), Helsana («Primo soccorso: emergenze dalla A alla Z»).",
  "Geprüft mit: CHUV (Patienteninformation Schädel-Hirn-Trauma), Helsana («Erste Hilfe: Notfälle von A bis Z»).": "Verificato con: CHUV (informazioni per i pazienti, trauma cranico), Helsana («Primo soccorso: emergenze dalla A alla Z»).",
  "Geprüft mit: MSD Manual, Ausgabe für Patienten («Erfrierungen»).": "Verificato con: Manuale MSD, versione per i pazienti («Congelamento»).",
  "Geprüft mit: MSD Manual, Ausgabe für Patienten («Akute Höhenkrankheit»).": "Verificato con: Manuale MSD, versione per i pazienti («Mal di montagna acuto»).",
  "Geprüft mit: PLANAT («Hochwasser und Murgänge»: Murgänge fast ohne Vorwarnung); die anderen Punkte sind allgemeine Erfahrungsregeln.": "Verificato con: PLANAT («Piene e colate detritiche»: colate quasi senza preavviso); gli altri punti sono regole empiriche generali.",
  "Geprüft mit: Leave No Trace (Prinzip 3, «Dispose of Waste Properly»).": "Verificato con: Leave No Trace (principio 3, «Dispose of Waste Properly»).",
  "Geprüft mit: SRF Espresso («So berechnen Sie die Wanderzeit», Faustregel der Schweizer Wanderwege), Beobachter («Wanderwegweiser: die gelben Zeiten»).": "Verificato con: SRF Espresso («Come calcolare il tempo di marcia», regola di Sentieri Svizzeri), Beobachter («Segnavia: i tempi gialli»).",
  "Geprüft mit: Suva («Lawinen besser einschätzen»: Stufe 3, White Risk, LVS / Sonde / Schaufel, Kurse).": "Verificato con: Suva («Valutare meglio le valanghe»: grado 3, White Risk, ARVA / sonda / pala, corsi).",
  "Geprüft mit: CSS («Essbare Wildpflanzen»: Löwenzahn, Sammelregeln). Sauerklee ohne geprüfte Quelle.": "Verificato con: CSS («Piante selvatiche commestibili»: tarassaco, regole di raccolta). Acetosella senza fonte verificata.",
  "Geprüft mit: CSS («Essbare Wildpflanzen»: Brennnessel, Sammelregeln).": "Verificato con: CSS («Piante selvatiche commestibili»: ortica, regole di raccolta).",
  "«Heute Nacht» wird auf dem Gerät gerechnet (Sonne etwa ± 2 Min., Mond etwa ± 5 Min.).": "«Stanotte» è calcolato sul dispositivo (sole circa ± 2 min, luna circa ± 5 min).",
  "Von MoveEye, offline auf dem Gerät. Ersetzt keinen Erste-Hilfe-Kurs – im Notfall 112 / 144. Weiterlesen (englisch, gemeinfrei): «US Army Survival Manual FM 21-76».": "Da MoveEye, offline sul dispositivo. Non sostituisce un corso di primo soccorso – in caso d’emergenza 112 / 144. Per approfondire (in inglese, di pubblico dominio): «US Army Survival Manual FM 21-76».",
  "Übersetzt, nicht von Fachleuten geprüft – im Zweifel gilt die deutsche Fassung.": "Tradotto, non verificato da specialisti – in caso di dubbio vale la versione tedesca.",
  "Tipp des Abends": "Consiglio della sera",
  "Artikel": "articoli",
  "Nichts gefunden.": "Nessun risultato.",
  "mit Bildern": "con immagini",
  "Inhalt": "Indice",
  "Nie nur nach diesem Almanach oder einer App essen": "Non mangiare mai basandosi solo su questo almanacco o su un’app",
  "Im Zweifel nicht essen. Vergiftung: Tox Info Suisse": "Nel dubbio non mangiare. Avvelenamento: Tox Info Suisse",
  "Notfall": "Emergenza",
  "Was hat meine Kamera gesehen? Zu den Aufnahmen": "Cosa ha visto la mia telecamera? Alle registrazioni",
  "Bestimmen (im Digitalen Rucksack) – ein Hinweis zum Nachschlagen, keine Freigabe zum Essen": "Determinare (nello zaino digitale) – un indizio per cercare, non un via libera per mangiare",
  "Zurück": "Indietro",
  "Kapitel": "Capitolo",
  "Weiter": "Avanti",
  "Kopiert": "Copiato",
  "Kopieren": "Copia",
  "Mein Standort für den Notruf": "La mia posizione per la chiamata d’emergenza",
  "Schweizer Koordinaten (LV95: Ost / Nord)": "Coordinate svizzere (MN95: est / nord)",
  "WGS84 (Breite, Länge)": "WGS84 (latitudine, longitudine)",
  "Standort von MoveEye": "Posizione di MoveEye",
  "Bist du woanders, gilt dein eigener Standort.": "Se sei altrove, vale la tua posizione.",
  "Offline-Karte": "Carta offline",
  "Der gespeicherte Standort wird nur im WLAN von MoveEye angezeigt (oder auf einem angemeldeten Gerät).": "La posizione salvata viene mostrata solo nel Wi-Fi di MoveEye (o su un dispositivo connesso).",
  "Kein Standort gespeichert – so setzt du ihn: MoveEye-Seite auf dem Handy über https öffnen und den Standort erlauben, oder in den Einstellungen Breitengrad und Längengrad eintragen.": "Nessuna posizione salvata – per impostarla: aprire la pagina di MoveEye sul telefono tramite https e consentire la posizione, oppure inserire latitudine e longitudine nelle impostazioni.",
  "SOS mit der Lampe": "SOS con la lampada",
  "keine Lampe angeschlossen – MoveEye kann hier nicht blinken. Alpines Notsignal: sechsmal pro Minute ein Zeichen (blinken, pfeifen, rufen), eine Minute warten, wiederholen.": "nessuna lampada collegata – MoveEye non può lampeggiare qui. Segnale d’allarme alpino: sei segnali al minuto (lampeggiare, fischiare, gridare), aspettare un minuto, ripetere.",
  "MoveEye blinkt · · · — — — · · · und hört in": "MoveEye lampeggia · · · — — — · · · e si ferma da solo tra",
  "von selbst auf.": ".",
  "Gerade hat das Alarm-Licht Vorrang.": "In questo momento ha la precedenza la luce d’allarme.",
  "Stopp": "Stop",
  "MoveEye blinkt mit dem weissen Licht · · · — — — · · · (SOS), 5 Minuten lang. Der Besitzer bekommt eine Nachricht. Nur im Notfall.": "MoveEye lampeggia con la luce bianca · · · — — — · · · (SOS) per 5 minuti. Il proprietario riceve un messaggio. Solo in caso d’emergenza.",
  "SOS-Lampe starten": "Avvia la lampada SOS",
  "Kein Luftdruck-Sensor (BME280) angeschlossen – hier stünden sonst Luftdruck und Trend. Die Wolken lesen hilft auch.": "Nessun sensore di pressione (BME280) collegato – altrimenti qui ci sarebbero pressione e tendenza. Anche leggere le nuvole aiuta.",
  "Verlauf der letzten": "Andamento delle ultime",
  "Stunden": "ore",
  "Luftdruck jetzt": "Pressione adesso",
  "letzte Stunde": "ultima ora",
  "letzte 3 Stunden": "ultime 3 ore",
  "Temperatur": "Temperatura",
  "Erfahrungswerte, keine amtliche Regel: Ein Abfall von mehr als etwa 1 hPa pro Stunde gilt hier als schnell, mehr als 2 hPa pro Stunde als sehr schnell. Das ist ein Hinweis, keine Vorhersage. Sommergewitter kommen oft ohne Vorwarnung im Luftdruck – immer auch den Himmel beobachten. Gemessen am Standort von MoveEye": "Valori empirici, non una regola ufficiale: un calo di oltre circa 1 hPa all’ora è considerato qui rapido, oltre 2 hPa all’ora molto rapido. È un indizio, non una previsione. I temporali estivi arrivano spesso senza preavviso nella pressione – osservare sempre anche il cielo. Misurato nel luogo di MoveEye",
  "Heute Nacht": "Stanotte",
  "beleuchtet": "illuminata",
  "Um 23 Uhr zu sehen:": "Visibili alle 23:",
  "Wenig Mondlicht – gut für Sterne und Sternschnuppen.": "Poca luce lunare – buono per stelle e stelle cadenti.",
  "Heller Mond – schwache Sterne und die Milchstrasse sind schlecht zu sehen.": "Luna luminosa – stelle deboli e Via Lattea si vedono male.",
  "Mehr": "Altro",
  "Überlebens-Almanach": "Almanacco di sopravvivenza",
  "Suchen …": "Cerca …",
  "Almanach schliessen": "Chiudi l’almanacco",
  "Grosse Schrift": "Caratteri grandi",
  "Hell / Dunkel / Rotlicht (wie überall in MoveEye)": "Chiaro / scuro / luce rossa (come ovunque in MoveEye)",
  "Vorlesen": "Leggi ad alta voce",
  "vom GPS-Modul": "dal modulo GPS",
  "vom Handy übernommen": "presa dal telefono",
  "aus den Einstellungen": "dalle impostazioni",
  "gespeichert": "salvata",
  "Sonnenuntergang": "Tramonto",
  "ganz dunkel ab": "buio completo da",
  "wird nicht ganz dunkel": "non diventa del tutto buio",
  "ganz dunkel bis": "buio completo fino a",
  "Sonnenaufgang": "Alba",
  "Mond": "Luna",
  "Mondaufgang": "Sorgere della luna",
  "heute keiner": "oggi nessuno",
  "Monduntergang": "Tramonto della luna",
  "Polarstern (Kleiner Wagen)": "Stella Polare (Piccolo Carro)",
  "Wega (Sommerdreieck)": "Vega (triangolo estivo)",
  "Deneb (Sommerdreieck)": "Deneb (triangolo estivo)",
  "Atair (Sommerdreieck)": "Altair (triangolo estivo)",
  "Orion (Wintersternbild)": "Orione (costellazione invernale)",
  "im Norden": "a nord",
  "im Nordosten": "a nord-est",
  "im Osten": "a est",
  "im Südosten": "a sud-est",
  "im Süden": "a sud",
  "im Südwesten": "a sud-ovest",
  "im Westen": "a ovest",
  "im Nordwesten": "a nord-ovest",
  "Der Luftdruck fällt sehr schnell. Das kann auf ein Gewitter oder einen Sturm hindeuten – Zelt sichern, Schutz suchen, Himmel beobachten.": "La pressione scende molto in fretta. Può indicare un temporale o una tempesta – fissare la tenda, cercare riparo, osservare il cielo.",
  "Der Luftdruck fällt schnell. Das kann auf eine Front, starken Wind oder ein Gewitter hindeuten – Himmel beobachten, Zelt abspannen.": "La pressione scende in fretta. Può indicare un fronte, vento forte o un temporale – osservare il cielo, tendere i tiranti della tenda.",
  "Der Luftdruck fällt langsam – das Wetter wird eher schlechter.": "La pressione scende lentamente – il tempo tende a peggiorare.",
  "Der Luftdruck steigt – das Wetter wird eher besser.": "La pressione sale – il tempo tende a migliorare.",
  "Noch zu wenig Messwerte für einen Trend (braucht etwa eine Stunde).": "Ancora troppo pochi valori per una tendenza (serve circa un’ora).",
  "Der Luftdruck ist ziemlich stabil.": "La pressione è piuttosto stabile.",
  "SOS-Lampe ist aus.": "La lampada SOS è spenta.",
  "keine Lampe angeschlossen": "nessuna lampada collegata",
  "SOS-Lampe blinkt schon.": "La lampada SOS lampeggia già.",
  "Die SOS-Lampe wurde in der letzten Stunde schon gestartet (Gäste: 1-mal pro Stunde). Im Notfall 112 / 144 anrufen.": "La lampada SOS è già stata avviata nell’ultima ora (ospiti: 1 volta all’ora). In caso d’emergenza chiamare il 112 / 144.",
  "SOS-Lampe blinkt.": "La lampada SOS lampeggia.",
  "Die SOS-Lampe lässt sich nur im WLAN von MoveEye starten.": "La lampada SOS si può avviare solo nel Wi-Fi di MoveEye.",
  "zunehmender Mond": "luna gibbosa crescente",
  "abnehmender Mond": "luna gibbosa calante",
  "letztes Viertel": "ultimo quarto",
  "abnehmende Sichel": "falce calante",
  "Neumond": "luna nuova",
  "zunehmende Sichel": "falce crescente",
  "erstes Viertel": "primo quarto"
 }
}
