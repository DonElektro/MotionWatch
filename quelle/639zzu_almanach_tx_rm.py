#@ MoveEye – Teil 639zzu_almanach_tx_rm: Überlebens-Almanach – Übersetzung Rätoromanisch (Rumantsch Grischun, ohne Prüfung) (Kapitel, Artikel, Bilder, Texte der Seite). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, rucksack
#@ Einstieg: ALM_TX_RM (nur Daten; Logik in 639zzu_almanach_sprachen)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/almanach_test.py, alm_sprachen_selftest
#@ Entscheide: ganzer Almanach übersetzt (Besitzer 18.12.2026 18:16), übersetzt von Claude, nicht von Fachleuten geprüft
# Schlüssel = der deutsche Text (Titel eines Artikels, Kapitel-Schlüssel, Bildunterschrift, Beschriftung, Text der Seite). Fehlt etwas, erscheint Deutsch.
# Ändert sich ein deutscher Text, passt der Schlüssel nicht mehr: dann erscheint dort Deutsch, bis die Übersetzung nachgezogen ist
# (werkzeuge/almanach_test.py meldet es). Ein Literal auf oberster Ebene: bauen.py legt es in die Zusatzdatei.
ALM_TX_RM = {
 "kap": {
  "notfall": "Urgenza",
  "wetter": "Leger l’aura",
  "gesundheit": "Sanadad ordaifer",
  "essbar": "Mangiabel u tissientà?",
  "wasser": "Aua",
  "feuer": "Fieu",
  "orientierung": "Orientaziun",
  "lager": "Plaz da campar ed animals",
  "winter": "Enviern",
  "spuren": "Fastizs d’animals",
  "knoten": "Nufs e utensils",
  "nacht": "Tschiel da notg",
  "abend": "Lectura da la saira"
 },
 "art": {
  "Notrufnummern Schweiz": [
   "Numers d’urgenza en Svizra",
   "Ta tegna quests numers:\n\n- 144 – ambulanza / servetsch da salvament: endretg per tut las urgenzas medicinalas\n- 1414 – Rega (elicopter da salvament), il meglier cun l’app da la Rega: ella trametta tia posiziun\n- En il Vallais vegn il salvament da muntogna alarmà sur il 144, betg sur il 1414\n- 112 – numer d’urgenza europeic; el po vegnir tschernì era senza PIN\n- 117 – polizia\n- 118 – pumpiers\n- 145 – Tox Info Suisse (intoxicaziuns)\n\nAl telefon: Nua è il lieu da l’accident (coordinatas – vesair «Mia posiziun» sisum il chapitel)? Tgi telefonescha e co è el cuntanschibel? Tge è capità? Quantas persunas èn pertutgadas, co èn ellas blessadas? Co è l’aura sin il lieu?"
  ],
  "Kein Netz – was jetzt?": [
   "Nagina rait – e uss?",
   "Per alarmar cun il telefonin dovri almain ina flaivla colliaziun cun ina rait mobila.\n\n- Midar il lieu: ir intgins meters pli ad aut u sin ina collina gida savens.\n- Sche ti na cuntanschas betg la Rega cun l’app u cun il 1414, emprova il 112.\n- Spargnar l’accu: visur stgir, nagut auter en funcziun.\n- Senza rait: signal d’urgenza alpin (vesair «Signals d’urgenza»), restar tar la persuna blessada, sch’insatgi auter va per agid.\n\nPer quels che èn savens senza retschavida: i dat radios d’urgenza e messagers per satellit."
  ],
  "Notsignale": [
   "Signals d’urgenza",
   "Signal d’urgenza alpin: dar sis signals per minuta (clamar, tschivlar, cliccar cun glisch), spetgar ina minuta, lura repeter. La resposta: trais signals per minuta, spetgar ina minuta, repeter.\n\nPer l’elicopter: omadus bratschs auzads oblic sco in Y munta YES = «Gea, nus duvrain agid». In bratsch auzà oblic, l’auter oblic engiu sco in N munta NO = «Na, nus na duvrain betg agid»."
  ],
  "Die stabile Seitenlage": [
   "La posiziun laterala stabila",
   "Per persunas senza schientscha che respiran normal. L’emprim controllar la respiraziun.\n\n- Sa metter en schanuglias sper la persuna. Tegnair davent il bratsch da tia vart en angul dretg.\n- Metter l’auter bratsch sin il pèz da la persuna.\n- Metter las chommas tendidas ina sper l’autra.\n- Volver la persuna vers tai a la spatla ed a l’anca, fin ch’il venter mussa cleramain vers il terren.\n- Plegar il bratsch e la chomma sura – els sustegnan il corp.\n- Tender il chau in pau enavos, uschia che la bucca averta mussa engiu.\n- Telefonar 144. Proteger cunter fraid, chalur e bletschira, controllar adina puspè la respiraziun.\n\nSche la persuna na respira betg normal: immediat 144 e reanimar. 30 giadas smatgar amez il pèz, 5–6 cm profund, 100 fin 120 giadas per minuta, lura 2 respiraziuns – u senza respiraziun simplamain smatgar vinavant. Sch’in defibrillatur (AED) è avant maun: l’envidar e suandar las instrucziuns.\n\nQuai s’emprenda il meglier en in curs, per exempel tar ina societad da samaritans."
  ],
  "Wiederbelebung (Herzdruckmassage)": [
   "Reanimaziun (massascha dal cor)",
   "Per ina persuna che na reagescha betg e na respira betg normal (nagina respiraziun u mo singulas respiraziuns sco in sbadagl).\n\n- Discurrer ad auta vusch, tegnair a las spatlas. Nagina reacziun: clamar ad auta vusch per agid.\n- Immediat telefonar 144, cun autpledader – la centrala d’urgenza po ta guidar al telefon. Laschar prender in defibrillatur (AED) dad insatgi.\n- Metter la persuna plat sin il dies, sin in terren dir.\n- Metter il palm dal maun amez il pèz, l’auter maun sisur. Bratschs tendids, las spatlas vertical sur ils mauns.\n- Smatgar ferm e svelt: 5–6 cm profund, 100 fin 120 giadas per minuta. Suenter mintga squitsch laschar returnar cumplettamain il pèz. Sche pussaivel senza posas.\n- Tgi che ha emprendì quai: suenter 30 giadas smatgar 2 giadas respirar (30:2). Tgi che na po u na vul betg respirar: smatgar vinavant senza posa.\n- Sch’il AED è qua: l’envidar e suandar exact sias instrucziuns.\n- Sch’i èn pliras persunas: midar circa mintga 2 minutas – smatgar stancla, e stanchels smatg’ins memia pauc profund. Midar svelt.\n- Cuntinuar fin ch’il servetsch da salvament surpiglia u fin che la persuna respira puspè normal. Sch’ella respira puspè: posiziun laterala stabila, observar vinavant la respiraziun.\n\nTar uffants smatgar circa in terz da l’autezza dal pèz.\n\nL’unic sbagl è da far nagut. Segirtad dat in curs (BLS-AED), per exempel tar ina societad da samaritans."
  ],
  "Blutungen": [
   "Sanguinaziuns",
   "Plajas che sanguinan ferm: immediat smatgar ferm sin la plaja – cun quai ch’è gist avant maun (pez net, bandascha, sche necessari il maun). Sche pussaivel tegnair ad aut il bratsch u la chomma che sanguinescha.\n\nTar sanguinaziuns fermas immediat telefonar 144 u incumbensar insatgi. Far ina bandascha da squitsch ferma e smatgar vinavant, fin che l’agid arriva."
  ],
  "Verbrennungen": [
   "Arsentadas",
   "Sfradentar almain 10 minutas sut aua currenta tievia (circa 15–20 °C, betg fraida sco glatsch). Pervia dal privel da sfradentaziun mo sfradentar il lieu blessà – quai vala surtut per uffants.\n\n- Betg allontanar vestgadira ch’è arsa vi da la pel.\n- Mai metter meds da chasa sco farina, pasta da dents u ieli sin la plaja.\n- Suenter cuvrir cun ina bandascha sitga e netta.\n\nTar arsentadas grevas u grondas e tar uffants: telefonar 144. En dubi mussar la plaja ad in medi."
  ],
  "Verstauchung und Knochenbruch": [
   "Storta e rumpadira d’ossa",
   "Indizis d’ina rumpadira: dolurs fermas, unflada, blau; il bratsch u la chomma na po betg vegnir movida u giascha en ina posiziun nunnatirala. Ina storta vesa savens ora sumegliant – en dubi tractar sco ina rumpadira.\n\n- Mover uschè pauc sco pussaivel la part blessada e l’immobilisar – en la posiziun che fa il main mal.\n- Mai drizzar u metter en plaz l’ossa sez.\n- Schinar provisoricamain: dus objects dirs (bastuns, roms, matratscha d’isolaziun u gasetta enrudlada) bain tapezads da las varts. La schina tanscha sur la giugadira sura e sut la blessura ora. Liar cun in fazzalet triangular, ina binda u ina corda – betg directamain sur la rumpadira e betg memia stretg.\n- Laschar libers ils dets dals mauns u dals pes: sch’els vegnan fraids, pallids, blaus u senza sentiment, schliar ils liams.\n- Purtar in bratsch blessà vi dal corp cun in fazzalet triangular.\n- Rumpadira averta (plaja, ossa visibla): cuvrir steril, betg smatgar nagut endadens.\n- Storta u contusiun – PECH: posa (immobilisar), glatsch (sfradentar, mai directamain sin la pel, in pez tranteren), cumpressiun (binda elastica, betg memia stretga), auzar.\n\nTelefonar 144 tar ina rumpadira supponida a la chomma, al bassin u a la colonna vertebrala, tar ina rumpadira averta, sche la persuna na po betg ir sezza u sch’ella vegn pallida e suaus fraid (schoc). En il terren: Rega 1414. Dolurs en la nucca u en il dies suenter ina crudada: betg mover la persuna, tegnair airi il chau, 144."
  ],
  "Kopfverletzung und Schock": [
   "Blessura dal chau e schoc",
   "Suenter in culp sin il chau u ina crudada: laschar seser u giaschair la persuna e betg la laschar suletta. Ina curta perdita da schientscha, largias da memoria, sturniment, mal il cor u mal il chau laschan supponer ina commoziun dal cervè – laschar controllar dad in medi.\n\nImmediat 144 tar quests signals d’alarm – era sch’els cumparan pir uras pli tard (per il pli en las emprimas 24 uras):\n\n- ferma sien, grev da sveglier, perdita da schientscha\n- mal il chau che vegn svelt pli ferm\n- vomitar repetidamain\n- confusiun, disturbis da discurrer, cumportament nunusità\n- attatga da crampa\n- sentiment da tschuffa u flaivlezza en ina part dal corp, disturbis da vesair, d’udir u da l’equiliber\n\nDolurs en la nucca: betg mover il chau. Senza schientscha, ma respira normal: posiziun laterala stabila. Na respira betg normal: reanimaziun.\n\nSchoc: suenter in accident, ina gronda perdita da sang u ina reacziun allergica greva po la circulaziun crudar ensemen. Indizis: pel pallida e fraida, suaditsch fraid, puls svelt, respiraziun svelta, malpaus u confusiun.\n\n- Telefonar 144.\n- Fermar sanguinaziuns, metter la persuna plat.\n- Proteger cunter fraid e chalur: cuvrir, isolar dal terren.\n- Dar nagut da mangiar e nagut da baiver.\n- Quietar, betg laschar suletta, controllar adina puspè respiraziun e schientscha."
  ],
  "Erste-Hilfe-Set für das Camping": [
   "Set d’emprim agid per il campar",
   "- Plasters da differentas grondezzas, cumpressas sterilas, duas bindas da gasa, ina binda elastica\n- Desinfectant, pinzetta u carta da zeccas, pinzetta, forsch\n- Cuverta da salvament, curtauns per ina giada, fazzalet triangular\n- Plasters da vaschias, unguent per plajas, crema da sulegl, protecziun cunter insects\n- Meds cunter dolurs e agens medicaments (avunda per intgins dis dapli)\n- Glisch da frunt cun accus plain, tschivlet\n\nIna giada l’onn controllar: datas da scadenza, remplazzar quai ch’è vegnì duvrà."
  ],
  "Gewitter: wie nah ist es?": [
   "Urizi: quant datiers è el?",
   "Dumbra las secundas tranter chametg e tun: trais secundas correspundan a circa in kilometer. Tgi che auda il tun è gia en la portada (main che circa 10 km) – ussa tschertgar protecziun. Sche chametg e tun èn 10 secundas u main ina da l’autra, exista privel da vita immediat. L’urizi è pir passà, sch’ins n’ha udì nagin tun durant ina mes’ura.\n\nSegir: edifizis solids ed autos serrads. Betg segir: plantas singulas, gruppas da plantas, urs dal guaud, pizs, champ avert. Ina tenda na protegia betg – ella è uschè privlusa sco star ordaifer."
  ],
  "Draussen vom Gewitter überrascht": [
   "Surprendì d’in urizi ordaifer",
   "- Davent da pizs, plantas singulas, gruppas da plantas ed urs dal guaud. In pau protecziun porschan ina foppa u ina via cava – ma betg il letg d’in aual (aua gronda).\n- Tegnair sche pussaivel 10 m distanza da tut las plantas e roms.\n- Sa metter en squitsch, ils pes stretg ensemen, sche pussaivel sin ina basa isolanta (rucksac, matratscha).\n- Mintga persuna per sai, cun distanza ina da l’autra: almain in meter, meglier trais.\n- Distanza da saivs da metal; metter davent velos ed auters objects da metal.\n- Da la tenda midar sche pussaivel en in auto u en in edifizi."
  ],
  "Wolken als Wettervorhersage": [
   "Nivels sco prognosa da l’aura",
   "Quai èn reglas d’experientscha tradiziunalas. Ellas gidan ad observar, ma n’èn nagina prognosa segira – l’app da l’aura e la pressiun da l’aria sisum il chapitel tutgan latiers.\n\n- Nivels da nursas la damaun: savens sa mida l’aura durant il di.\n- Nivels da muntogna che creschan gia avantmezdi ad aut: privel d’urizi il suentermezdi.\n- Ina ancuna sisum in nivel: l’urizi è qua u vegn.\n- Nivels da plimas che vegnan pli spess e daventan in vel: savens vegn plievgia en in u dus dis.\n- Ina curuna enturn il sulegl u la glina: umiditad vegn, savens plievgia."
  ],
  "Föhn und Bise": [
   "Favugn e bischa",
   "Favugn: vent chaud e sitg che croda sin la vart nord da las Alps. Vista fitg clera, las muntognas paran datiers. Privlus: buffs da tempesta en las vals dal favugn (Reuss, Linth, Rain), privel d’incendi da guaud, e cura ch’el chala vegn savens svelt plievgia. Tender bain la tenda.\n\nBischa: vent fraid dal nordost en il Mittelland, surtut al Lai Leman ed en il Seeland. Ella para bler pli fraida che quai che mussa il termometer. Metter la tenda cun la vart stretga vers il vent."
  ],
  "Kälte in der Nacht": [
   "Fraid durant la notg",
   "Era la stad vegni fraid la notg en las muntognas – per 100 meters autezza circa 0,6 °C pli fraid, cun tschiel cler anc pli fraid.\n\n- La matratscha d’isolaziun è pli impurtanta ch’il sac da durmir: da sutvart perd’ins il pli bler chalur.\n- Vestgadira sitga per la notg, betg quella suada dal di.\n- Metter si ina chapitscha, avant ir a durmir mangiar insatge e baiver chaud, sa mover in pau.\n- Ina buttiglia cun aua chauda (bain serrada) en il sac da durmir stgaulda durant uras."
  ],
  "Zecken": [
   "Zeccas",
   "En Svizra datti zeccas fin circa 2000 m sur mar; ellas pon transmetter FSME e borreliosa. L’entira Svizra cun excepziun dal chantun Tessin vala sco territori da ristga da FSME, la vaccinaziun vegn là en general recumandada a partir da 3 onns – dumonda tia media u tes medi.\n\n- Chautschas lungas, ils chaltschiels sur las chautschas, med cunter zeccas.\n- La saira controllar l’entir corp, era la vart davos dals schanuglias, l’inguin, las ascellas, l’ur dals chavels (tar uffants il chau!).\n- Tegnair immediat ina zecca cun ina pinzetta fina, ina pinza u carta da zeccas directamain sur la pel e la trair ora dretg cun in tratg regular. Betg smatgar, nagin ieli, nagina cola. Suenter desinfitgar il lieu.\n- Marcar il lieu e notar la data. Sch’el vegn cotschen e pli grond en las proximas emnas (erythema migrans) u sch’i vegnan fevra e dolurs en ils members: tar il medi."
  ],
  "Unterkühlung": [
   "Sfradentaziun",
   "Tgi che ha ditg fraid perda dapli chalur ch’il corp po furnir. Tremblar è il stgaudament dal corp.\n\n- Proteger cunter ulteriur sfradentar: ord il vent e la bletschira, cuvrir (sac da durmir, cuverta da salvament, giaccas) ed isolar cunter il terren fraid (matratscha, rucksac, roms).\n- Betg spetgar memia ditg cun l’alarm – surtut en la stagiun fraida: 144 u Rega 1414.\n- Sche la persuna è confusa, fitg sianusa u senza schientscha, è quai ina urgenza."
  ],
  "Erfrierungen": [
   "Schelentadas",
   "Cun fraid e vent schelan l’emprim dets dals mauns, dets dals pes, nas, ureglias e vistas. Vestgadira bletscha, chalzers stretgs e stanchentscha fan pir.\n\nEnconuscher: la pel vegn alva u grischa e senza sentiment. Sche la schelentada va pli profund, s’unfla la pel e furma vaschias; fitg profund è ella dira e fraida. Savens na s’accorsch’ins betg sez – guardai in l’auter en la fatscha.\n\n- L’emprim pensar a la sfradentaziun: ord vent e fraid, envolver bain. Sche la persuna è dasdada, dar insatge chaud da baiver.\n- Stgaudar plaun cun la chalur dal corp: mauns fraids sut las ascellas, pes fraids vi dal venter d’ina autra persuna. Nua ch’i va, en aua che para agreablamain chauda (circa 37–39 °C, betg chauda). Il stgaudar po far fitg mal.\n- Betg sfruschar, betg sfruschar cun naiv, betg massar.\n- Nagina chalur directa: betg tar il fieu, nagin cuschin da stgaudar – la persuna na senta betg sch’ella s’arda.\n- Betg dischlar, sch’il lieu pudess schelar puspè suenter: puspè schelar fa dapli donn. Pir stgaudar en in lieu chaud e segir.\n- Betg furar vaschias, cuvrir lom e sitg.\n\nMintga schelentada cun vaschias, colurs midadas u senza sentiment tutga tar il medi. En la muntogna: 144 u Rega 1414."
  ],
  "Hitze und Sonne": [
   "Chalur e sulegl",
   "Culp da chalur: la pel è chauda u cotschna, sitga u umida; latiers pon vegnir sturniment, vomitar ed ina temperatura dal corp auzada. In culp da chalur è privlus per la vita – immediat 144.\n\n- Purtar en in lieu pli fraid, schliar vestgadira stretga.\n- Metter pezs fraids ed umids, far vent. Sche necessari sfradentar pli svelt: cumpressas fraidas sin la nucca, las ascellas, l’inguin, las giugaduras dals mauns e dals pes.\n- Sche la persuna è a sai: laschar baiver aua fraida a pitschens sids.\n- Prevegnir: chapè, baiver bler, posa durant la chalur da mezdi, protecziun cunter il sulegl."
  ],
  "Höhenkrankheit": [
   "Malsogna d’autezza",
   "A partir da circa 2400 m sur mar po mintgin vegnir malsaun da l’autezza – era persunas bain trenadas. Ils disturbis vegnan per il pli 6 fin 10 uras suenter la muntada, savens l’emprima notg.\n\nIndizis: mal il chau, latiers mal il cor, nagin appetit, sturniment, stanchentscha, flaivlezza u mal durmir.\n\nLa regla la pli impurtanta: tgi ch’è malsaun en l’autezza na va betg pli ad aut.\n\n- Disturbis levs: restar a la medema autezza, ruassar, baiver avunda – pir ir vinavant cura ch’i è cumplettamain passà.\n- Sch’i na va betg meglier u pir: ir engiu. 500 fin 1000 m pli bass gida per il pli svelt.\n- Urgenza – immediat ir engiu, mai sulet, e tschertgar agid (144 / Rega 1414): confusiun, in pass malsegir e vaclant, mancanza da flad gia en ruaus, tuss cun ramplunar u bugliar, levs blaus.\n\nPrevegnir: ir plaun ensi. Sur 3000 m durmir mintga di maximalmain circa 500 m pli aut e far mintga 3 fin 4 notgs in di da ruaus. L’autezza nua ch’ins dorma è pli impurtanta ch’il punct il pli aut dal di. En Svizra pertutga quai surtut notgs en chamonas fitg autas."
  ],
  "Schlangen in der Schweiz": [
   "Serps en Svizra",
   "En Svizra datti otg spezias da serps; mo duas èn tissientadas: la vipera aspis e la vipera berus. Ellas vivan surtut en spundas sulegliivas en il Giura ed en las Alps, en il Mittelland na datti praticamain naginas.\n\nLas viperas han ina pupilla sco fessa, las serps innocentas ina pupilla radunda. Colur e dissegn èn fitg differents tar tut las spezias e na servan betg per las enconuscher. Ina serp indigena che è pli lunga che 90 cm è segir innocenta. Ma uschè datiers na sto nagin ir: betg tutgar, laschar a la serp ina via da fugia u passar quietamain cun circa 2 m distanza. Tut las serps èn protegidas en Svizra.\n\nSuenter ina morsa:\n\n- Restar quiet. Prender davent anels ed ura dal bratsch mors.\n- Desinfitgar la plaja, immobilisar il bratsch u la chomma.\n- Ir cun quietezza tar il medi u en l’ospital – mintga morsa d’ina serp tissientada tutga tar il medi, era senza disturbis. Agid: 144, Tox Info 145.\n- Betg liar giu, betg tagliar en, betg tschitschar ora, nagin glatsch, nagin alcohol.\n\nMorsas èn raras, e cas gravs èn l’excepziun; privlusas èn surtut reacziuns allergicas."
  ],
  "Wespen und Bienen": [
   "Vespras ed avieuls",
   "- Nagins moviments nervus. Betg laschar star restanzas da mangiar e bavrondas avertas.\n- Piztgada: allontanar l’agagl uschè svelt sco pussaivel senza smatgar il satg da tissi – stuschar da la vart cun l’ungla u cun ina carta. Sfradentar (aua fraida, gel da sfradentar).\n- Piztgada en il culiez, en la bucca u en la gula: immediat 144 – l’unflada po serrar las vias respiratoricas.\n- Era 144 tar indizis d’ina reacziun allergica greva: eruziun sin l’entir corp, cor che batta svelt, sturniment, mancanza da flad. Allergichers han adina lur set d’urgenza cun sai."
  ],
  "Blasen an den Füssen": [
   "Vaschias als pes",
   "Reagir baud: sche ti sentas in lieu chaud che sfruscha, metta immediat in plaster da vaschias sisur, avant che la vaschia sa furma. Betg furar ina pitschna vaschia, la proteger cun in plaster da vaschias. Buns chaltschiels (betg da bumbasch), chalzers gia purtads, controllar las cordas."
  ],
  "Zuerst lesen: die Regeln": [
   "L’emprim leger: las reglas",
   "Mai mangiar mo tenor quest almanac u ina app. Maletgs e descripziuns gidan ad emprender, ma els na pon betg remplazzar ina persuna spezialisada.\n\n- Mangia mo quai che ti enconuschas cun tutta segirtad – «probablamain» na basta betg.\n- Uffants: nagut da la natira en la bucca senza dumandar.\n- Adina laschar controllar bulieus tar in post da controlla da bulieus.\n- Suspect d’intoxicaziun: immediat Tox Info Suisse, telefon 145. Tar ina urgenza medicinala: 144.\n- Tegnair parts da plantas, restanzas da bulieus, rumians ed era vomitada – spezialists pon enconuscher là la spezia.\n\nMoveEye gida ad enconuscher: cun «🌿 Determinar» en il satgados digital propona MoveEye spezias per ina foto. Quai è in indizi per tschertgar, nagina permissiun da mangiar."
  ],
  "Bärlauch und seine giftigen Doppelgänger": [
   "L’agl selvadi e ses sosias tissientads",
   "La confusiun da l’agl selvadi cun la flur d’atun è in «classiker» tranter las intoxicaziuns.\n\n- Agl selvadi: mintga fegl ha in pecul lung e satigl e crescha sulet ord il terren. Sfruschà savura el d’agl.\n- Ziclamen da matg: dus fin trais figls circumdan in pecul cuminaivel. Tissientà (po chaschunar disturbis dal ritem dal cor).\n- Flur d’atun: trais fin quatter figls charnus senza pecul circumdan il pecul sco tar ina tulipana. Fitg tissientada – tenor la quantitad po ella esser mortala per uffants.\n\nZiclamen da matg e flur d’atun na savuran da nagut. Il test da savur sulet na basta dentant betg – perquai guardar mintga fegl singulamain. Sch’in fegl na savura betg d’agl: davent cun el.\n\nTar la flur d’atun vegnan ils disturbis savens pir duas fin sis uras suenter il mangiar: arder en la bucca, mal il cor, vomitar, diarrea. Lura immediat telefonar 145."
  ],
  "Heidelbeere oder Tollkirsche?": [
   "Izun u belladonna?",
   "Izuns creschan sin chaglias bassas (fin circa 50 cm). La baca è mata, ses suj tenscha ferm.\n\nLa belladonna è ina planta che vegn fin 1,5 m auta. Sia baca naira è glischanta, 10–15 mm gronda e sesa en ina staila verda cun tschintg pizs. Ella è fitg tissientada: Gia ina suletta baca basta, ch’in pitschen uffant survegn disturbis.\n\nSch’in uffant ha mangià ina baca nunenconuschenta: telefonar a Tox Info Suisse (145) e determinar la planta uschè exact sco pussaivel – prender cun sai in rom u ina foto.\n\nI dat anc dapli bacas stgiras tissientadas. Perquai: mangiar mo quai ch’in creschì enconuscha segir – en dubi laschar star."
  ],
  "Brennnessel": [
   "Urtgia",
   "L’urtgia enconuscha mintga uffant – ella arda. Perquai è ella ina buna planta per entschaiver. Cuschinads u blanchids na ardan ils figls betg pli.\n\n- Enconuscher: pecul dretg e quadrangular, figls visavi, pizs e grondamain dentads, dapertut fins pails che ardan.\n- Rimnar: ils giuvens pizs tenders cun ils figls ils pli sura, uschè ditg ch’ils peculs èn anc lumis. Cun curtauns.\n- Preparar: cuschinar sco spinat, metter en ina suppa u far in te dals figls.\n- Betg rimnar a l’ur da las vias, sper las vias, sin vias da chauns u sin champs grassads. Lavar bain (tenia da la vulp), il meglier cuschinar.\n- Las urtgias alvas sumeglian, ma na ardan betg. Quai che n’arda betg n’è betg in’urtgia – en dubi laschar star."
  ],
  "Löwenzahn und Sauerklee": [
   "Flur da piertg e trifegl acid",
   "Flur da piertg: ils figls giuvens han in gust in pau amar e van bain en ina insalata – il meglier rimnads avant la flurida. Enconuscher a la rosetta da figls profundamain dentads, als peculs vids senza figls cun mintgamai ina flur mellna ed al latg alv. Mess en aua fraida vegnan ils figls pli lomms.\n\nTrifegl acid dal guaud: pitschens figls sco trifegl, da trais figlins en furma da cor, cun in gust acid e frestg. El crescha en il guaud sumbrivaivel. El cuntegna acid oxalic – perquai mo intgins figls per empruvar, betg sco entira tratga.\n\n- Rimnar mo quai che ti enconuschas segir, betg sper vias e sin vias da chauns.\n- Lavar bain.\n- En dubi betg mangiar. Intoxicaziun: Tox Info Suisse 145."
  ],
  "Pilze: nur mit Kontrolle": [
   "Bulieus: mo cun controlla",
   "Adina laschar controllar bulieus rimnads sez tar in post da controlla, avant ch’els van en la padella. Ils posts da controlla en tia vischinanza chattas ti tar la VAPKO (vapko.ch).\n\n- Mo rimnar bulieus che ti enconuschas.\n- Transportar en ina chanaster averta cun aria.\n- Betg mangiar bulieus crids.\n\nParticularmain privlus èn ils bulieus da tissi (amanitas). Il bulieu da tissi verd ha in chapè verd cler fin verd oliva, lamellas alvas, in rintg alv vi dal pe e sutvart ina bulba en ina chapitscha membranusa. El vegn confundì cun champignons.\n\nL’insidia: suenter il mangiar na capita ditg nagut. Ils disturbis (vomitar e diarrea violenta) cumenzan per il pli pir suenter 6 fin 15 uras; suenter para i dad ir meglier, entant che il figà ed ils arnuns crodan ensemen. Perquai agir immediat tar mintga suspect: telefonar 145, tegnair restanzas da bulieus e rumians – e tuts che han mangià cun sto era ir en l’ospital, era sch’els na sentan nagut."
  ],
  "Wie viel Wasser braucht man?": [
   "Quanta aua dovr’ins?",
   "Circa 2–3 liters per persuna e di per baiver, cun chalur u stentas cleramain dapli. Latiers aua per cuschinar e lavar giu. Urina stgira munta: baiver dapli."
  ],
  "Wasser aus Bach und See": [
   "Aua d’aual e da lai",
   "Era aua clera da muntogna po cuntegnair bacteris (vatgas e selvaschina pli ensi). Uschia vegn ella segira:\n\n- Cuschinar: laschar buglir l’aua fermamain. En grond’autezza cuschinar in pau pli ditg.\n- Filtrar: in filter d’aua cun poras finas retegna bacteris e parasits, ma per il pli betg virus.\n- Tablettas (clor u dioxid da clor): resguardar il temp d’effect sin il pachet.\n\nAua turbla l’emprim laschar currer tras in pez u laschar star, uschia che la tschuffaria sa sedimentescha. Funtaunas èn per il pli meglras ch’auals, auals meglras che puzs stagnants."
  ],
  "Wasser finden": [
   "Chattar aua",
   "- Vegetaziun verda e grassa e foppas en il terren mussan aua.\n- Utschels e sendas d’animals mainan la saira savens tar l’aua.\n- Funtaunas en vitgs e sin alps: resguardar «Nagin’aua da baiver».\n- La damaun: tschitschar la rusada da l’erva cun in pez e smatgar ora (tuttina tractar suenter)."
  ],
  "Bevor du ein Feuer machst": [
   "Avant che far in fieu",
   "L’emprim: Vala in scumond da fieu? Tar sitgira scumondan ils chantuns fieus en il guaud ed en la vischinanza dal guaud – quai vala era per plazs da grillar. Infurmaziuns: pagina d’internet dal chantun, MeteoSvizra (privel d’incendi da guaud), tavlas sin il lieu.\n\n- Mo sin plazs da fieu existents u cun la permissiun dal proprietari dal terren.\n- Almain 10 m distanza da tendas, plantas ed erva sitga.\n- Preparar aua u sablun per stizzar.\n- Cun vent ferm nagin fieu."
  ],
  "Ein Feuer aufbauen": [
   "Far in fieu",
   "Il fieu dovra trais chaussas: material da brischar, chalur ed aria.\n\n- Isca: erva sitga, scorza da badugn, puschs da pign, bumbasch cun in pau vaselina.\n- Lain fin: pitschens roms sitgs, grossezza d’in zulpra fin d’in det. Roms morts che pendan anc vi da la planta èn pli sitgs che quels per terra.\n- Laina: grossa sco in bratsch, pir metter sin il fieu cura ch’il lain fin arda bain.\n\nSco piramida (isca amez, roms oblics sisur sco in tipi) – quai s’envida svelt. Sco fieu da pagoda (laina cruschada en stresas sco ina chamona da bists) dat quai ina brasa regulara per cuschinar. Tar il fieu en staila giaschan roms gross sco radis enturn la brasa e vegnan stuschads suenter: spargnus per lungas sairas. Envidar da la vart dal vent."
  ],
  "Feuer richtig löschen": [
   "Stizzar endretg il fieu",
   "Aua sisur, mischedar cun in bastun, anc ina giada aua – fin che nagut na tschitscha pli e tut è fraid (tegnair il maun sisur). La brasa po glischar dis ditg sut la tschendra ed envidar puspè cun vent. Mai laschar in fieu senza surveglianza."
  ],
  "Feuer ohne Streichhölzer": [
   "Fieu senza zulpras",
   "- Atschal da fieu: far sbrinzlas sin isca fitg fina e sitga. Funcziuna era cura ch’ella è bletscha.\n- Battaria e launa d’atschal: tegnair ils pols d’ina battaria da 9 volts vi da launa d’atschal fina – ella vegn immediat cotschna.\n- Lenta u vaider d’egliers cun sulegl ferm.\nExercitescha quai a chasa, avant che ti duvras quai."
  ],
  "Norden finden mit der Sonne": [
   "Chattar il nord cun il sulegl",
   "Enturn mezdi (en Svizra la stad circa a las 13:30, l’enviern a las 12:30) stat il sulegl en il sid. La damaun è el en l’ost, la saira en il vest.\n\nCun in’ura cun mustrins: drizzar il mustrin da las uras vers il sulegl. La mesadad tranter il mustrin da las uras e l’1 (temp da stad) resp. il 12 (temp d’enviern) mussa vers sid.\n\nCun in bastun: metter in bastun vertical en il terren e marcar il piz da sia sumbriva cun in crap. Suenter circa 20 minutas marcar il nov piz da la sumbriva. La lingia da l’emprim al segund crap va da vest vers ost."
  ],
  "Norden finden in der Nacht": [
   "Chattar il nord da notg",
   "Tschertgar il Char grond (set stailas clers sco ina padella). Prolungar tschintg giadas la distanza tranter las duas stailas davos da la «chascha» – là è la Staila polara, ina staila betg spezialmain clera. Ella stat quasi exact en il nord e na sa mova betg durant l’entira notg."
  ],
  "Karte und Handy": [
   "Charta e telefonin",
   "- Chargiar giu ordavant la charta da la regiun (p. ex. l’app swisstopo – ella mussa era las sendas da viandar e funcziuna offline).\n- Ta tegna puncts marcants: pizs, lais, clutgers, vias.\n- In fegl cun ils numers d’urgenza e l’adressa dal plaz da campar tutga en il rucksac – en cas che l’accu è vid.\n- Ta es pers? Star airi, ponderar, ir enavos fin a l’ultim punct enconuschent. En la tschajera betg ir vinavant en il nunenconuschent."
  ],
  "Kompass: Karte einnorden und Marschzahl": [
   "Cumpass: orientar la charta ed azimut",
   "Cun charta e cumpass chattas ti la direcziun era senza telefonin e senza sulegl. Il pli simpel va quai cun in cumpass cun plattina (plattina transparenta cun rintg rotant).\n\nOrientar la charta – metter la charta uschia ch’ella correspunda a la cuntrada:\n\n- Metter il cumpass plat sin la charta, cun l’ur lung lung ina lingia verticala da la rait.\n- Volver charta e cumpass ensemen, fin che la guglia cotschna mussa parallel a questas lingias vers l’ur sura da la charta (nord).\n- Ussa va mintga via sin la charta en la medema direcziun sco ordaifer.\n\nAzimut – prender ina direcziun da la charta e la suandar:\n\n- Metter l’ur da la plattina sin la charta uschia ch’el maina da tes lieu a la finamira; la flizza da direcziun mussa vers la finamira.\n- Volver il rintg, fin che sias lingias da nord èn parallelas a la rait da la charta e che l’N mussa vers l’ur sura da la charta. Leger ils grads vi dal rintg: quai è l’azimut.\n- Tegnair il cumpass orizontal davant il venter e ta volver, fin che la guglia cotschna giascha exact en la flizza da nord dal rintg. Ussa mussa la flizza da direcziun la direcziun da marsch.\n- Mirar in punct marcant en questa direcziun (planta, grip), ir là, mirar danovamain.\n\nDeclinaziun: la guglia mussa vers il nord magnetic, betg exact vers il nord da la charta. En Svizra èn quai actualmain circa 3° vers ost – per viandar per il pli negligibel (sin 1 km circa 50 m). Telefonin, cuntè, metal e lingias electricas svieschan la guglia: tegnair distanza."
  ],
  "Wanderzeit rechnen": [
   "Calcular il temp da viandar",
   "Regla da las Sendas Svizras:\n\n- 4 km via: 1 ura.\n- Latiers per 400 meters autezza ensi: 1 ura.\n- Latiers per 800 meters autezza engiu: 1 ura.\n\nSummar ils trais temps. Exempel: 10 km, 600 m ensi, 400 m engiu: 2 h 30 + 1 h 30 + 30 min = 4 h 30.\n\nQuai è il temp da chaminar senza posas. Cun uffants, in rucksac grev, en la naiv u senza senda quintar cleramain dapli. Ina gruppa è uschè svelta sco la persuna la pli plauna.\n\nIls indicaturs mellens calculeschan pli exact, tenor ina furmla da la Confederaziun (sin via plauna 4,2 km per ura, latiers tenor la muntada e la sbassada). Cun la medema sort furmla calculescha MoveEye il temp da viandar da las turas sin la charta. Cumpareglia tes temp suenter intgins indicaturs cun quel inscrit – lura sas ti, sche ti es pli svelt u pli plaun.\n\nTemp da return: fixescha avant la partenza, cura che ti turnas il pli tard, per esser enavos avant che vegnir stgir."
  ],
  "Den Zeltplatz wählen": [
   "Tscherner il plaz per la tenda",
   "- In pau auzà, betg en ina foppa (aria fraida ed aua sa ramassan là).\n- Betg sut roms morts u plantas autas singulas.\n- Davent da letgs d’auals – suenter in urizi po in aual crescher en paucas minutas.\n- Entrada davent dal vent, la tenda cun la vart stretga vers il vent.\n- Campar en la natira è reglà en Svizra da chantun a chantun differentamain, en reservats natirals ed en zonas da ruaus per la selvaschina scumandà. Sur il cunfin dal guaud savens tolerà per ina notg – s’infurmar ordavant."
  ],
  "Hochwasser und Steinschlag beim Zeltplatz": [
   "Auas grondas e crudada da crappa tar il plaz da campar",
   "Il pli bel plaz sper l’aual è savens il pli privlus. In urizi pli ensi en la val po far crescher in aual en minutas – era sch’i na plova insumma betg tar la tenda.\n\n- Mai campar en il letg d’in aual, sin bancs da glera u stgars sur l’aua. Plitost cleramain pli aut che l’aual, cun ina via da fugia ensi.\n- Lain purtà, erva en las chaglias e surfatschas da glera nivas mussan, fin nua che l’aua è gia stada.\n- Evitar cuns da deposiziun: la glera en furma da ventagl al pe d’in aual lateral stip. Là vegnan giu boudas tar plievgia ferma – lozza e crappa, quasi senza preavis.\n- Signals d’alarm: l’aua vegn d’ina giada turbla u brina, crescha, porta lain; ramurs u tunar pli ensi. Lura immediat davent da l’aual, da la vart ensi da la spunda – betg fugir lung l’aual.\n- Betg campar sut parets da grip, en canals u al pe da gondas: crappa croda surtut cun plievgia, luada e gelada. Craps frestgs e clers senza lichens e fossas en il terren mussan che qua croda crappa.\n- Betg sut plantas mortas u roms sitgs – vent e bletschira als rumpan.\n- Avant la notg guardar la prognosa da l’aura e las avertiments d’urizis e d’intempereis."
  ],
  "Notunterkunft: Blache oder Tarp spannen": [
   "Ricover d’urgenza: tender ina blachetta u in tarp",
   "Ina blachetta (tarp) cun ögls ed intginas cordas dattan svelt protecziun cunter plievgia, vent e sulegl – sco ricover d’urgenza u sco tetg davant.\n\n- Furma A (tetg): tender ina corda stretg tranter duas plantas, circa a l’autezza da las ancas. Metter la blachetta amez sisur, trair omaduas varts oblic engiu e fixar cun pals da tenda u cun craps. Protegia bain cunter plievgia; il vent lascha’ns il meglier vegnir sin ina vart curta.\n- Tetg pendent (lean-to): in ur sisum vi da la corda u vi da dus bastuns, l’auter ur bass sin il terren. La vart bassa mussa cunter il vent (vart dal vent), la vart averta davent – là sesa’ns protegì.\n- Tender ils chantuns cun nufs da tensiun (vesair il chapitel «Nufs»), per pudair tender suenter – stoffa bletscha sa slargia.\n- Tender avunda stip, uschia che la plievgia cula giu e na sa furman nagins satgs d’aua.\n- Isolar sutvart: matratscha, rucksac, roms sitgs u feglia. Il terren sfradenta dapli che l’aria.\n- Betg en ina foppa e betg sut roms sitgs (vesair «Tscherner il plaz per la tenda»).\n\nExercitescha ina giada a chasa – cun vent e plievgia va tut pli plaun."
  ],
  "Toilette und Abfall draussen": [
   "Tualetta e rumients ordaifer",
   "Tgi che passenta la notg ordaifer prenda tut cun sai – era quai ch’ins na porta betg gugent.\n\n- Far ses basegns almain 60–70 m (circa 70 gronds pass) davent dad auals, lais, funtaunas, vias e dal plaz da campar.\n- Chavar cun ina pitschna pala ina fora, 15–20 cm profunda. Suenter cuvrir cun la terra chavada.\n- Betg laschar enavos il palpiri da tualetta e betg l’arder (privel d’incendi): prender cun sai en in satget serrà. Adina prender cun sai tschermalins umids, bindas e tampons.\n- Nua ch’ins na po betg chavar (grip, naiv, terren schelà): prender tut cun sai en in satg.\n- Lavar giu e lavar ils dents era lunsch davent da l’aua, cun pauc savun; sparpagliar l’aua da lavar, betg svidar en l’aual.\n- Rumients: prender tut cun sai, era restanzas da mangiar, scorzas d’oranscha e restanzas da cigarettas – ellas sa decumponan plaun e tiran nan animals.\n- Sch’i dat ina tualetta (plaz da campar, chamona, parcadi): la duvrar."
  ],
  "Essen und Tiere": [
   "Mangiar ed animals",
   "Vulps, martoras, tais, corvs e portgs selvadis chattan mintga mangiar.\n\n- Mai laschar mangiar e rumients en la tenda, mabain en l’auto u bain serrà e pendì si ad aut.\n- Mintga saira metter davent ils rumients.\n- Mai pavlar animals – els perdan la tema e daventan in problem.\n- Martoras rusian gugent cabels en il motor: ina savur u ina protecziun cunter martoras gida, MoveEye las annunzia durant la notg."
  ],
  "Wolf, Bär, Luchs": [
   "Luf, urs, luf tscherver",
   "Il luf è turnà en bleras regiuns da la Svizra, singuls urs da l’Italia traversan il Grischun, il luf tscherver viva en il Giura ed en las Alps. Per persunas èn els fitg darar privlus.\n\n- Inscunter cun in luf: star airi, sa far remartgar (discurrer ad aut, sa far grond), sa retrair plaun. Betg currer, betg pavlar. Chauns a la tschinta.\n- Inscunter cun in urs: discurrer quiet, ir plaun enavos, dar distanza, mai vegnir tranter l’ursa ed ils giuvens. Betg fugir currend, betg rampignar sin plantas.\n- Annunziar observaziuns: guardiaselvaschina dal chantun."
  ],
  "Herdenschutzhunde und Kühe": [
   "Chauns da protecziun e vatgas",
   "Sin las alps protegian chauns da protecziun las nursas. Restar quiet, tegnair distanza, ir enturn la scossa, betg ir vers il chaun, stuschar il velo.\n\nVatgas mammas defendan lur vadels. Betg ir tranter vatga e vadè, chaun a la tschinta curta – sche la vatga attatga, laschar ir il chaun. Passar plaun e quiet, cun distanza."
  ],
  "Im Schnee übernachten": [
   "Durmir en la naiv",
   "Ina notg d’enviern en la tenda è fitg bella – sche sac da durmir e matratscha correspundan al fraid.\n\n- Sac da durmir: sin l’etichetta stattan temperaturas tenor norma (EN 13537 resp. ISO 23537). Decisiva è la valur da comfort («Comfort»): fin a questa temperatura dorm’ins avunda chaud. La valur da cunfin («Limit») munta: enturtschà e cun fraid. La valur extrema è mo pli per surviver. Tscherna ina valur da comfort intgins grads sut la temperatura da notg spetgada.\n- Matratscha: la valur R di, quant bain ch’ella isolescha cunter il terren – pli auta, pli chauda. Sin naiv dovri ina valur R auta (circa 4 fin 5 u dapli). Duas matratschas ina sin l’autra: las valurs R sa summan.\n- Condensaziun: flad e corp dattan giu la notg bler’umiditad. Laschar avertas las ventilaziuns, betg respirar en il sac da durmir, la damaun scurlattar giu la purgina dad en la tenda, avant ch’ella luescha. Laschar sientar il sac da durmir durant il di.\n- Buttiglia chauda: ina buttiglia bain serrada cun aua chauda, messa en in chaltschiel, stgaulda il sac da durmir – e la damaun n’è l’aua betg schelada.\n- Prender ils chalzers en in satg en la tenda, tegnair chauda la cartuscha da gas durant la notg – il gas arda mal cun fraid.\n- La saira mangiar e baiver chaud, avant ir a letg sa mover in pau, vestgadira sitga ed ina chapitscha per la notg.\n- Smatgar il plaz, far in mir da naiv cunter il vent, remplazzar ils pals da tenda cun ancras da naiv u satgets enterrads. Mai en ina spunda da lavinas u sut ella (vesair «Lavinas»)."
  ],
  "Lawinen": [
   "Lavinas",
   "Ordaifer las pistas e las vias marcadas èn las lavinas l’enviern il pli grond privel.\n\n- Avant mintga excursiun leger il bulletin da lavinas dal SLF – sin slf.ch u en l’app «White Risk» (SLF e Suva). El cumpara mintga di la saira, l’enviern cun in’actualisaziun la damaun.\n- Tschintg grads da privel: 1 pitschen, 2 moderà, 3 considerabel, 4 grond, 5 fitg grond. Gia il grad 3 «considerabel» è critic: el vala circa la mesadad dals dis d’enviern, e tar el moran circa trais da diesch unfrendas da lavinas.\n- Senza scolaziun da lavinas: restar sin pistas avertas, vias d’enviern marcadas e rutas da gianellas marcadas e resguardar ils serraments. Era là betg far posa u campar sut spundas stippas.\n- Spezialmain privlusas èn spundas stippas a partir da circa 30° – era las spundas sur tai quintan.\n- Signals d’alarm: lavinas frestgas, tuns «wumm», sfessas en la cuverta da naiv, bler naiv nova u vent ferm ils ultims dis, stgaudament svelt e ferm.\n- Tgi che va ordaifer las pistas: tuts cun LVS (apparat da tschertga da victimas da lavinas), pala e sonda – e cun exercizi. Senza exercizi gida l’equipament pauc. Curs porschan il CAS e scolas da muntogna.\n\nAccident da lavina: immediat alarmar la Rega 1414 (en il Vallais 144) u il 112, lura immediat tschertgar sez – las emprimas minutas quintan."
  ],
  "Kälte-Biwak und Schneeloch (nur im Notfall)": [
   "Bivac en il fraid e fora en la naiv (mo en cas d’urgenza)",
   "Sche ti na pos betg ir vinavant pervia da l’aura, da la stgiradetgna u d’ina blessura, è in lieu protegì pli impurtant che mintga pass en la direcziun sbagliada.\n\n- L’emprim alarmar (144 / Rega 1414 / 112), uschè ditg che l’accu tanscha. Suenter spargnar l’accu, purtar il telefonin chaud vi dal corp.\n- Ord il vent: davos in crap grond, en il guaud, en ina foppa a la sumbriva dal vent – ma mai en ina spunda da lavinas u sut ella.\n- Isolar da sutvart è il pli impurtant: seser sin rucksac, matratscha u roms, mai directamain sin la naiv.\n- Trair en tut quai che ti has, chapitscha e capuza, cuverta da salvament enturn il corp, sa strenscher in vi da l’auter.\n- Ina fora en naiv profunda protegia cunter il vent. Tegnair la fora pitschna, l’entrada pli bassa ch’il plaz da seser, far cun in bastun ina fora d’aria en il tetg e la tegnair averta. Chavar fa bletsch e stanchel – ina vaira chaverna da naiv dovra exercizi, ina pala e bler temp.\n- Nagin alcohol – el stgauda mo apparentamain.\n\nExercitar quai pon ins en in curs (CAS, scolas da muntogna) – en cas d’urgenza na resta nagin temp per emprender."
  ],
  "Spuren lesen": [
   "Leger fastizs",
   "Il meglier vesa’ns fastizs en la naiv, en sablun umid, en la lozza a l’ur da la via ed a la riva. La damaun, cun glisch bassa, èn ils pedels ils pli clers.\n\n- Metta insatge sper il pedel per cumparegliar (cuntè da giaglioffa, munaida) e fotografescha dasura.\n- Mesira lunghezza e largezza d’in pedel e la distanza tranter ils pass.\n- Guarda l’entira fastiz, betg mo in pass: co èn ils pedels ordinads?\n- Dumbra ils dets: quatter (chaun, vulp, giat, lieur) u tschintg (tais, martora)?\n\nTge ha mia camera vesì? MoveEye registrescha animals durant la notg – cumpareglia la fastiz la damaun cun las registraziuns."
  ],
  "Fuchs, Hund oder Wolf?": [
   "Vulp, chaun u luf?",
   "Tuts trais laschan enavos quatter tatgins dals dets cun griflas ed in tatgin da la sola bain visibel – ed els èn grevs da distinguer.\n\nVulp: il pedel è 5–6 cm lung e pli lungatsch che tar il chaun; ils dus tatgins dal mez giaschan cumplettamain davant quels da la vart. En il trot quiet va la vulp «en lingia»: ella metta las tatonas davos exact en ils pedels da las tatonas davant, la fastiz vesa ora sco in culier da perlas.\n\nChaun: tenor la razza da grondezza fitg differenta, il pedel è main lungatsch.\n\nLuf: 6–11 cm lung.\n\nIn sulet pedel na basta mai per determinar. Tgi che crai d’avair chattà ina fastiz da luf, la fotografescha cun ina mesira e dumonda il guardiaselvaschina dal chantun."
  ],
  "Dachs und Marder": [
   "Tais e martora",
   "Tais: tschintg dets che giaschan quasi en ina lingia, davant ils pedels da las fermas griflas da chavar. 5–10 cm lung; il chaltgagn na sa vesa betg. Ils pedels mussan en la fastiz in pau vers endadens.\n\nMartora: tschintg dets, 3–7 cm lung. Perquai che las martoras sa movan sigliond, giaschan lur pedels savens a pèrs in sper l’auter (sigl a pèrs)."
  ],
  "Reh und Wildschwein": [
   "Chavriel e portg selvadi",
   "Chavriel: duas griflas che giaschan circa parallelas, per il pli main che 5 cm lungas. Tar l’ir quiet metta la grifla davos en il pedel da la grifla davant; sin la fugia atterreschan las chommas davos davant las chommas davant.\n\nPortg selvadi: davos las duas griflas sa smatgan dus dets pli pitschens en il terren."
  ],
  "Hase": [
   "Lieur",
   "La fastiz n’è betg da confunder: las chommas davos, bler pli lungas, vegnan messas a pèrs davant las chommas davant pli curtas. Ils pedels furman in Y, e la fastiz mussa en la direcziun dals dus pedels lungs.\n\nSut circa 800 m è quai per il pli in lieur da champ, sur circa 1500 m per il pli in lieur da muntogna."
  ],
  "Spannknoten für Zeltleinen": [
   "Nuf da tensiun per cordas da tenda",
   "Cun il nuf da tensiun po’ns tender suenter ina corda da tenda: el sa lascha spustar cun il maun e sa serra, uschespert che la corda è tendida.\n\nMetter la corda enturn il pal da tenda. Cun la fin libra far duas voltas enturn la corda tendida, endadens en la latsch. Lura daspera ordadora – sin la vart da la tenda – in mez nuf en la medema direcziun: anc ina giada enturn la corda e metter la fin tranter la corda tendida e l’atgna corda. Strenscher.\n\nSin cordas glischas u diras po quest nuf sglischar – lura far ina volta dapli e controllar suenter il tender.\n\nI dat pliras variantas sumegliantas; dissegnada è la varianta derasada tar ils battasendas (englais «taut-line hitch», nr. 1855 en il cudesch da nufs dad Ashley)."
  ],
  "Palstek": [
   "Bowline",
   "Ina latsch fixa che na sa serra betg e che sa lascha schliar levamain.\n\nFrasa per sa regurdar: «La serp vegn ord il lai, va enturn la planta e puspè enavos en il lai.» Lai = pitschna latsch en la corda, serp = fin libra, planta = la corda fixa.\n\nImpurtant: il lai sto giaschair uschia, ch’il toc che va vinavant a la gronda latsch giascha sura la corda fixa – uschiglio na dat i nagin nuf.\n\nIl bowline po sa schliar, sch’el n’è betg tendì. Per assegurar persunas na basta el sulet betg."
  ],
  "Mastwurf": [
   "Nuf da pal",
   "Per fixar vi d’in pal radund u vi d’in rom. Cun la fin da la corda: ina giada enturn il pal, crusar oblic sur l’emprima volta, anc ina giada enturn e metter la fin sut la diagonala.\n\nFatg svelt, ma betg spezialmain segir: cun tratg variabel e vi da pals angulars po el sglischar u sa schliar. Per chaussas impurtantas assegurar cun dus mez nufs enturn la corda fixa."
  ],
  "Achterknoten": [
   "Nuf otg",
   "Il nuf da franar per la fin da la corda: el impedescha ch’ina corda sglischia tras in ögl. El sa serra main ch’in nuf simpel e sa lascha per il pli schliar pli levamain.\n\nFar ina latsch, manar la fin libra ina giada cumplettamain enturn la corda fixa e la metter davant tras la latsch. Finì vesa el ora sco in 8."
  ],
  "Kreuzknoten": [
   "Nuf plat",
   "In nuf per liar e pachetar: bandascha, fazzalet triangular, pachet, cordas da chalzers. Dus mez nufs in sur l’auter, il segund il cuntrari: «Sanester sur dretg, lura dretg sur sanester.» Fatg endretg giascha el plat, e las fins libras giaschan parallel sper las fixas.\n\nAttenziun: il nuf plat n’è betg in nuf segir per colliar duas cordas. Tar cordas da diever different tenda el a sa volver, ed el po sa schliar – mai sa pender vi dad el u assegurar insatge grev.\n\nSch’el vesa ora radund e las fins stattan ora oblic, è quai in «nuf da veglias» (omadus mez nufs en la medema direcziun): el po sglischar sut chargia. Schliar e liar da nov."
  ],
  "Prusik": [
   "Prusik",
   "In nuf da serrar: ina latsch da cordetta fina vegn volvida enturn ina corda pli grossa. Sut tratg sa serra ella, senza chargia sa lascha ella spustar. Pratic per tender ina blachetta vi d’ina corda da culmen u per pender insatge vi d’ina corda.\n\nMetter la latsch sco nuf d’ancra enturn la corda, lura anc ina giada enturn e puspè tras l’atgna latsch – duas voltas. Ina terza dat dapli tegnida. La cordetta sto esser cleramain pli fina che la corda (tar ina corda da 10 mm per exempel 4 fin 6 mm), uschiglio na tegna il nuf betg.\n\nRampignar ed assegurar persunas s’emprenda en in curs – betg ord in almanac."
  ],
  "Zimmermannsschlag": [
   "Nuf da laina",
   "Per trair e strasunar bists e roms. El sa serra sut chargia e sa schlia senza chargia quasi da sez – el tegna pia mo, uschè ditg ch’i ha tratg.\n\nMetter la corda ina giada enturn il bist, manar la fin libra enturn la corda fixa e lura la volver almain trais giadas enturn sasezza."
  ],
  "Fuhrmannsknoten (Trucker-Knoten)": [
   "Nuf da charrer",
   "In tagliaclom da corda, per tender bain ina corda u per fixar ina chargia.\n\n- Fixar la corda vi da l’emprim punct.\n- Far ina latsch fixa en la corda – per exempel in nuf otg cun la corda dubla. Suenter in ferm tratg po ella esser serrada.\n- Manar la fin libra enturn il segund punct da fixaziun (ögl, crutsch) ed enavos tras la latsch.\n- Trair a la fin: en teoria spargna il tagliaclom dus terzs da la forza; pervia da la fricziun è il gudogn cleramain pli pitschen.\n- Tegnair il tratg ed assegurar cun dus mez nufs enturn la corda tendida: mintga giada enturn la corda e tras la latsch che è sa furmada.\n\nBetg per punts da corda e per nagut vi dal qual persunas pendan: la fricziun en la latsch po donnegiar la corda. Per chargias sin vehichels duvrar tschintas da fixar controlladas."
  ],
  "Was ins Taschenmesser gehört": [
   "Tge che tutga en il cuntè da giaglioffa",
   "Lama, resgia, forsch, avridur da stgatlas, sublaun, pinzetta. In cuntè da giaglioffa cun resgia remplazza ordaifer bler utensils. Manar il cuntè adina davent dal corp e serrar suenter il diever."
  ],
  "Das Sommerdreieck": [
   "Il triangul da stad",
   "La stad stat la saira ad aut en il sid in grond triangul da trais stailas clers: Vega (Lira), Deneb (Cign) ed Atair (Evla). Cun tschiel stgir passa la Via da latg exact tras quest triangul."
  ],
  "Kassiopeia und der Grosse Wagen": [
   "Cassiopeia ed il Char grond",
   "La Cassiopeia vesa ora sco in grond W e giascha da l’autra vart da la Staila polara ch’il Char grond. Cura ch’in stat bass, stat l’auter aut – ensemen chatt’ins adina la Staila polara."
  ],
  "Sternschnuppen": [
   "Stailas curridas",
   "Mez avust (Perseidas) e mez december (Geminidas) datti il pli bleras stailas curridas – en ina notg stgira fin ina per minuta. Il meglier suenter mesanotg, giaschond, senza lampa. Ils egls dovran circa 20 minutas per s’endisar a la stgiradetgna – glisch cotschna als disturba il main."
  ],
  "Die Internationale Raumstation sehen": [
   "Vesair la Staziun spaziala internaziunala",
   "L’ISS vesa ora sco ina staila fitg clera che traversa senza cliccar en paucas minutas il tschiel. Ella è mo da vesair en la sgarschur, cura ch’ella vegn anc illuminada dal sulegl. Ils temps mussan apps e paginas d’internet da las agenturas spazialas."
  ],
  "Mond: zunehmend oder abnehmend?": [
   "Glina: creschenta u smanida?",
   "Da glina nova a glina nova duri circa 29,5 dis.\n\n- Creschenta: la vart dretga è clera. Ella è la saira al tschiel; la farcla stretga va gia baud la saira da rendì.\n- Glina plaina: ella leva cun la rendida dal sulegl e glischa l’entira notg – avunda clera per ir senza lampa, ma nauscha per las stailas.\n- Smanida: la vart sanestra è clera. Ella leva pir suenter mesanotg ed è la damaun anc al tschiel.\n- Glina nova: nunvisibla – las notgs las pli stgiras, las meglras per la Via da latg.\n\nRegla per sa regurdar: la glina «manzegna». Sch’ella vesa ora sco in C, na crescha ella betg (latin «crescere»), mabain ella smanescha. Sch’ins po far cun ina lingia in D, crescha ella.\n\nCo che la glina stat questa notg mussa «Questa notg» sisum il chapitel."
  ],
  "Planeten am Nachthimmel": [
   "Planets al tschiel da notg",
   "Planets vesan ora sco stailas clers, ma els na tremblan strusch – lur glisch è quieta. Els van plaun tras las constellaziuns dal zodiac, circa sin la medema via sco sulegl e glina.\n\n- Venus: suenter la glina la glisch la pli clera al tschiel da notg. Ella n’è mai lunsch dal sulegl: u suenter la rendida dal sulegl en il vest («staila da la saira») u avant la levada dal sulegl en l’ost («staila da la damaun») – mai a mesa notg.\n- Jupiter: fitg cler, alv-mellen, savens visibel l’entira notg. Cun in perspectiv sustegnì quiet vesa’ns daspera fin quatter pitschens puncts: sias grondas glinas.\n- Saturn: quiet e mellenent, main cler che Jupiter. Per ils rintgs dovri in pitschen telescop.\n- Mars: cleramain cotschnent. Mintga bun dus onns è el datiers da la terra e lura fitg cler, tranteren n’è el betg remartgabel.\n- Mercur: stat uschè datiers dal sulegl ch’ins al vesa mo darar, bass en la sgarschur.\n\nTge planets che stattan cura e nua sa mida da mais a mais – in’app da chartas dal tschiel u in chalender da stailas al mussa."
  ],
  "Der Drache vom Pilatus": [
   "Il dragun dal Pilatus",
   "Ins raquinta ch’en las cavernas dal Pilatus abitavan pli baud draguns. In buttier da Lucerna che tschertgava laina l’atun è crudà en ina chavorgia ed è atterrà gist tranter dus draguns. Els n’al han fatg nagut – l’entir enviern ha el vivì tar els ed ha litgà, sco els, l’aua salaua dals grips.\n\nLa primavaira han ils draguns rasà ora lur alas e svulà davent. Il buttier è sa tegnì vi da la cua da l’ultim ed è vegnì purtà ord la chavorgia. A chasa ha el raquintà tut, ma è mort curt suenter. Da ses mantè, uschia din ins, han ins fatg in vestgì da messa per la baselgia.\n\nPli tard ha in pur chattà in «crap da dragun» ch’è crudà dal tschiel – el è oz en il Museum da la natira a Lucerna. (Raquintà tenor ina veglia saga da la Svizra Centrala.)"
  ],
  "Die Teufelsbrücke": [
   "La Punt dal diavel",
   "En la Schöllenen sper Andermatt vulevan ils Urans construir ina punt sur la selvadia Reuss – ma mintga punt è crudada ensemen. Lura è cumparì il diavel ed ha empermess ina punt che tegnia. Ses pretsch: l’olma da l’emprim che passa sur ella.\n\nIls Urans èn stads d’accord. Cura che la punt era finida, han els tramess sco emprim in buc. Il diavel è vegnì furibund, ha prendì in crap grond sco ina chasa ed ha vulì destruir la punt. Ma ina veglia dunna ha gravà ina crusch en il crap, ed il diavel n’al ha betg pli pudì tegnair – el è crudà en la val.\n\nIl «Crap dal diavel» giascha anc oz sper Göschenen. (Raquintà tenor la saga uranaisa.)"
  ],
  "Das Vrenelisgärtli": [
   "L’iert da la Vreneli",
   "Sisum il Glärnisch en il chantun Glaruna giascha ina pitschna planira da naiv che na luescha betg gnanc la stad. Ils Glarunais la numnan il «Vrenelisgärtli», l’iertin da la Vreneli.\n\nIns raquinta ch’ina giuvna cun num Vreneli veglia far in iert sisum la muntogna – pli aut che tut ils auters iertins dal pajais. Nagin n’ha pudì la far midar idea. Ella ha pachetà sems ed in zappun, ha prendì in grond fegl da giabus sco paraplievgia ed è ida ensi.\n\nSisum ha cumenzà a naivar, adina pli spess, di e notg. La Vreneli n’è betg pli turnada en la val. La naiv ha cuvrì ses iert, ed el è anc oz là si. Tgi che guarda ensi en in di cler vesa glischar l’iertin alv. (Raquintà tenor la saga glarunaisa.)"
  ],
  "Die Härdmandli": [
   "Ils Härdmandli",
   "En las vals da l’Oberland bernais, uschia raquint’ins, abitava pli baud pitschna glieud en ils grips: ils Härdmandli. Els eran strusch pli gronds ch’in uffant, avevan barbas lungas e purtavan mantels fin al terren.\n\nDa notg vegnivan els a la zuppada tar ils purs. Els gidavan a far fain, mulschevan las vatgas, mainavan enavos chauras persas e mettevan tut en urden fin la damaun. Sco engraziament mettevan las persunas la saira ina pitschna scadiola cun latg davant porta.\n\nMo ina chaussa n’avevan els betg gugent: ch’ins als observava. In giuven pastur curius vuleva savair, pertge che lur mantels eran uschè lungs. La saira ha el sparpaglià tschendra sin la via. La damaun ha el vesì là pitschens pedels sco da peis d’aucas – ed ha ris ad aut. Ils Härdmandli han udì quai.\n\nDapi lura n’èn els mai pli vegnids. Tgi che passa oz ina saira quieta sper ina paraid da grip auda forsa anc in lev rischlar. (Raquintà tenor sagas da l’Oberland bernais.)"
  ],
  "Die Blüemlisalp": [
   "La Blüemlisalp",
   "Nua che oz glischan sur la val da la Kander ils glatschers da la Blüemlisalp, duai pli baud esser stada in’alp cun l’erva la pli grassa da l’entir pajais. Il signun da là si è daventà ritg – e superbi.\n\nEl ha salegià la via fin a sia tegia cun grondas rodas da chaschiel, per che sia chara n’haja betg pes tschuffs. A sia veglia mamma dentant, che viveva povra en la val e dumandava per in pau latg, ha el dà mo latg asch cun sablun en.\n\nLura è vegnì in urizi, sco ch’ins n’aveva anc mai vesì. I ha naivà e naivà, glatsch ha cuvrì la bella alp – ed el n’è mai pli luà. Ord ils prads da flurs èn daventads glatschers.\n\nUschia explitgavan las persunas pli baud, pertge che là si, nua ch’il num raquinta da flurs («Blüemli»), giascha oz glatsch perpeten. (Raquintà tenor la saga da l’Oberland bernais.)"
  ],
  "Warum Füchse in der Nacht bellen": [
   "Pertge che las vulps baulan da notg",
   "Tgi che campa a l’ur dal guaud auda mintgatant da notg in baulim rauc, quasi sbragiond. Quai èn vulps. L’enviern, durant la stagiun da paregliar, sa clamman ellas sur grondas distanzas. La stad aud’ins ils giuvens che giogan davant la tauna e sa chapeschan cun curts tuns.\n\nLas vulps èn curiusas e vegnan datiers da las tendas, sch’i savura da mangiar – MoveEye las vesa lura sco pitschna figura chauda en il maletg termic. Privlusas n’èn ellas betg; il pli engolan ellas chalzers u la liongia da la maisa."
  ],
  "Glühwürmchen": [
   "Glischs-cuas",
   "En las notgs chaudas da zercladur glischan a l’ur dal guaud ed en ils iertins pitschnas glischs verdas: glischs-cuas. I èn bustgals; las femnas sesan glischond en l’erva, ils masculs svolan sur ellas e tschertgan. La glisch nascha senza chalur – quasi senza perdita d’energia.\n\nGlisch artifiziala als disturba da chattar lur partenaris. Perquai: sche vus vesais glischs-cuas, stizzai las lampas e guardai simplamain."
  ]
 },
 "w": {
  "Die wichtigsten Nummern.": "Ils numers ils pli impurtants.",
  "Sanität": "Ambulanza",
  "Euro-Notruf": "Urgenza europeica",
  "Polizei": "Polizia",
  "Feuerwehr": "Pumpiers",
  "Tox Info (Gift)": "Tox Info (tissi)",
  "Alpines Notsignal: Pfiff, Lichtblitz oder Ruf.": "Signal d’urgenza alpin: tschivlada, glisch u clom.",
  "Notsignal: 6 Zeichen pro Minute": "Urgenza: 6 signals per minuta",
  "1 Minute": "1 minuta",
  "1 Minute Pause, wiederholen": "1 minuta posa, repeter",
  "Antwort: 3 Zeichen pro Minute": "Resposta: 3 signals per minuta",
  "= «Verstanden»": "= «Chapì»",
  "Zeichen für den Helikopter: ruhig stehen bleiben, nicht winken.": "Signals per l’elicopter: star airi, betg sbatter cun il maun.",
  "Y = Ja, Hilfe!": "Y = Gea, agid!",
  "N = Nein": "N = Na",
  "1. Den Arm, der dir zugewandt ist, rechtwinklig abspreizen (Blick von oben).": "1. Tegnair davent il bratsch da tia vart en angul dretg (vista dasura).",
  "naher Arm:": "bratsch datiers:",
  "rechtwinklig abspreizen": "en angul dretg",
  "(du kniest auf dieser Seite)": "(ti es en schanuglias da questa vart)",
  "2. Den anderen Arm auf die Brust legen, die Beine gestreckt nebeneinander.": "2. Metter l’auter bratsch sin il pèz, las chommas tendidas ina sper l’autra.",
  "anderer Arm auf die Brust": "auter bratsch sin il pèz",
  "Beine gestreckt": "chommas tendidas",
  "nebeneinander": "ina sper l’autra",
  "3. An Schulter und Hüfte fassen und die Person zu dir drehen.": "3. Tegnair spatla e anca e volver la persuna vers tai.",
  "an Schulter und Hüfte": "a spatla ed anca",
  "zu dir drehen": "volver vers tai",
  "4. Oberen Arm und oberes Bein anwinkeln, Kopf leicht nach hinten, Mund nach unten.": "4. Plegar il bratsch e la chomma sura, il chau in pau enavos, la bucca engiu.",
  "oberer Arm und oberes Bein angewinkelt": "bratsch e chomma sura plegads",
  "Kopf nach hinten, Mund nach unten": "chau enavos, bucca engiu",
  "Starke Blutung: drücken, hochhalten, Hilfe rufen.": "Sanguinaziun ferma: smatgar, auzar, clamar agid.",
  "fest auf": "smatgar ferm",
  "die Wunde": "sin la plaja",
  "drücken": "",
  "wenn es": "sch’i",
  "geht:": "va:",
  "hochhalten": "auzar",
  "Druck-": "bandascha",
  "verband,": "da squitsch,",
  "144 anrufen": "telefonar 144",
  "Verbrennung: kühlen – und was nicht auf die Wunde gehört.": "Arsentada: sfradentar – e tge che na tutga betg sin la plaja.",
  "nur die verletzte": "mo il lieu",
  "Stelle": "blessà",
  "mind. 10 Min.": "almain 10 min",
  "handwarmes,": "aua tievia,",
  "fliessendes": "currenta",
  "Wasser": "",
  "Mehl": "farina",
  "Öl": "ieli",
  "Zahn-": "pasta da",
  "pasta": "dents",
  "Wo man sicher ist – und wo nicht.": "Nua ch’ins è segir – e nua betg.",
  "Füsse zusammen,": "pes ensemen,",
  "in die Hocke": "en squitsch",
  "Auto,": "auto,",
  "festes Haus": "chasa solida",
  "Bäume,": "plantas,",
  "Waldrand": "ur dal guaud",
  "Gipfel,": "piz,",
  "freies Feld": "champ avert",
  "Zelt": "tenda",
  "etwas Schutz: Mulde,": "in pau protecziun: foppa,",
  "Hohlweg": "via cava",
  "In die Hocke, Füsse eng zusammen.": "Sa metter en squitsch, ils pes stretg ensemen.",
  "Erfahrungsregeln zu hohen Wolken.": "Reglas d’experientscha per nivels auts.",
  "Federwolken": "Nivels da plimas",
  "werden dichter:": "vegnan pli spess:",
  "oft bald Regen": "savens bainbaud plievgia",
  "Hof um Sonne oder Mond": "Curuna enturn il sulegl u la glina",
  "Feuchtigkeit kommt": "umiditad vegn",
  "Schäfchenwolken": "Nivels da nursas",
  "am Morgen: oft Umschwung": "la damaun: savens midada",
  "Quellwolken: wachsen sie hoch, droht ein Gewitter.": "Nivels da muntogna: sch’els creschan ad aut, smanatscha in urizi.",
  "Schönwetter": "Bell’aura",
  "wächst hoch": "crescha ad aut",
  "Amboss = Gewitter": "Ancuna = urizi",
  "Quellwolken (Cumulus)": "Nivels da muntogna (cumulus)",
  "schon am Vormittag hoch:": "gia aut la damaun:",
  "Gewitter am Nachmittag": "urizi il suentermezdi",
  "Zecke entfernen: fassen, gerade ziehen, danach desinfizieren.": "Allontanar in zecca: tegnair, trair dretg, lura desinfitgar.",
  "nah an der Haut fassen, gerade ziehen": "tegnair datiers da la pel, trair dretg",
  "quetschen": "smatgar",
  "Öl, Leim": "ieli, cola",
  "abwarten": "spetgar",
  "Hitze und Kälte: das Wichtigste auf einen Blick.": "Chalur e fraid: il pli impurtant en curt.",
  "Hitze": "Chalur",
  "an einen": "en in",
  "kühlen Ort": "lieu fraid",
  "feuchte Tücher,": "pezs umids,",
  "fächeln": "far vent",
  "kleine Schlucke": "pitschens sids",
  "Hitzschlag: sofort 144": "Culp da chalur: immediat 144",
  "Kälte": "Fraid",
  "aus Wind": "ord il vent",
  "und Nässe": "e la bletschira",
  "zudecken": "cuvrir",
  "vom Boden": "isolar",
  "isolieren": "dal terren",
  "früh alarmieren": "alarmar baud",
  "Vipern und Nattern unterscheiden sich an der Pupille – aber so nah geht man nicht heran.": "Viperas e serps sa distinguan a la pupilla – ma uschè datiers na va ins betg.",
  "Viper: giftig": "Vipera: tissientada",
  "Pupille ein Schlitz": "pupilla sco fessa",
  "Natter: harmlos": "Serp: innocenta",
  "Pupille rund": "pupilla radunda",
  "Farbe und Muster täuschen.": "Colur e muster engianan.",
  "Im Zweifel: Abstand halten.": "En dubi: tegnair distanza.",
  "Drei Wege zu sicherem Trinkwasser.": "Trais manieras per aua da baiver segira.",
  "abkochen": "cuschinar",
  "filtern": "filtrar",
  "Tabletten": "tablettas",
  "Einwirkzeit!": "temp d’effect!",
  "keine Viren": "betg ils virus",
  "Eine sichere Feuerstelle.": "In fieu segir.",
  "Steinkreis, Boden frei, nie allein lassen": "rintg da crappa, terren liber, mai sulet",
  "Drei Arten, das Holz zu schichten.": "Trais manieras da metter la laina.",
  "Pyramide": "Piramida",
  "brennt": "pia",
  "schnell an": "svelt",
  "Sternfeuer": "Fieu en staila",
  "sparsam,": "spargnus,",
  "nachschieben": "stuschar suenter",
  "Pagodenfeuer": "Fieu da pagoda",
  "Glut zum": "brasa per",
  "Kochen": "cuschinar",
  "Mit der Zeigeruhr (Beispiel: 16 Uhr Winterzeit).": "Cun l’ura cun mustrins (exempel: las 16, temp d’enviern).",
  "(Sommerzeit: 1)": "(temp da stad: 1)",
  "Sonne": "Sulegl",
  "Süden": "Sid",
  "Norden": "Nord",
  "Stundenzeiger": "mustrin da las uras",
  "zur Sonne, Mitte": "vers il sulegl, mesadad",
  "zur 12 = Süden": "vers 12 = sid",
  "Mit einem Stock und seinem Schatten.": "Cun in bastun e sia sumbriva.",
  "Stock (von oben)": "bastun (dasura)",
  "1. Schattenspitze": "1. piz da la sumbriva",
  "West": "Vest",
  "2. nach 20 Min.": "2. suenter 20 min",
  "Ost": "Ost",
  "Nord": "Nord",
  "Vom Grossen Wagen zum Polarstern; die Kassiopeia liegt gegenüber.": "Dal Char grond a la Staila polara; la Cassiopeia è visavi.",
  "Polarstern": "Staila polara",
  "= Norden": "= nord",
  "Grosser Wagen": "Char grond",
  "5 × verlängern": "prolungar 5 ×",
  "Kassiopeia": "Cassiopeia",
  "Guter und schlechter Platz.": "Bun e nausch plaz.",
  "leicht erhöht,": "in pau auzà,",
  "eben": "plaun",
  "Mulde, Bach,": "foppa, aual,",
  "dürrer Ast": "rom sitg",
  "schmale Seite zum Wind": "vart stretga vers il vent",
  "Wega, Deneb und Atair an einem Sommerabend.": "Vega, Deneb ed Atair ina saira da stad.",
  "Wega": "Vega",
  "Leier": "Lira",
  "Schwan": "Cign",
  "Atair": "Atair",
  "Adler": "Evla",
  "Blick nach Süden · Milchstrasse": "Vista vers sid · Via da latg",
  "Beide kreisen um den Polarstern.": "Omadus giran enturn la Staila polara.",
  "Um den Hering herum und zurück. Dann das Ende einmal um die gespannte Leine wickeln: vorn hinauf, hinten hinunter.": "Enturn il pal da tenda e enavos. Lura volver la fin ina giada enturn la corda tendida: davant ensi, davos engiu.",
  "zum Zelt": "vers la tenda",
  "Hering": "pal da tenda",
  "Eine zweite Windung daneben, auf der Seite zum Hering (innen in der Schlinge).": "Ina segunda volta daspera, da la vart dal pal (endadens en la latsch).",
  "Über die beiden Windungen hinweg auf die Zeltseite. Dort noch einmal vorn hinauf und hinten hinunter – und das Ende zwischen gespannter Leine und eigenem Seil hindurch nach vorn stecken. Festziehen.": "Sur las duas voltas ora sin la vart da la tenda. Là anc ina giada davant ensi e davos engiu – e metter la fin tranter la corda tendida e l’atgna corda enavant. Strenscher.",
  "loses Ende": "fin libra",
  "Einen kleinen «Teich» in die feste Leine legen. Wichtig: Das Stück, das weiterläuft, liegt oben über der festen Leine.": "Far in pitschen «lai» en la corda fixa. Impurtant: il toc che cuntinuescha giascha sura la corda fixa.",
  "feste Leine": "corda fixa",
  "(«Baum»)": "(«planta»)",
  "«Teich»": "«lai»",
  "Das Ende im Bogen herumführen (das gibt die Schlinge) und von unten durch den Teich nach oben stecken.": "Manar la fin en in artg (quai dat la latsch) e la metter da sutvart ensi tras il lai.",
  "Hinter dem «Baum» – der festen Leine – herum.": "Enturn davos la «planta» – la corda fixa.",
  "Wieder hinunter durch den Teich. Festziehen: mit einer Hand an der festen Leine, mit der anderen an Ende und Schlinge. Das Ende liegt innen in der Schlinge.": "Puspè engiu tras il lai. Strenscher: cun in maun a la corda fixa, cun l’auter a la fin ed a la latsch. La fin giascha endadens en la latsch.",
  "Schlinge": "latsch",
  "loses": "fin",
  "Ende": "libra",
  "Das Seil vorn über den Pfosten legen und hinten herum zurückführen.": "Metter la corda davant sur il pal e la returnar enturn davos.",
  "Pfosten": "pal",
  "Schräg nach oben über die erste Windung kreuzen und noch einmal hinten herum.": "Crusar oblic ensi sur l’emprima volta ed anc ina giada enturn davos.",
  "Das Ende unter der Schräge durchstecken, beide Seiten festziehen. Vorn liegen zwei Windungen unter einer Schräge.": "Metter la fin sut la diagonala, strenscher omaduas varts. Davant giaschan duas voltas sut ina diagonala.",
  "Eine Schlaufe legen: das Ende über die feste Leine führen.": "Far ina latsch: manar la fin sur la corda fixa.",
  "Unten herum und hinter der festen Leine wieder nach oben.": "Enturn sutvart e davos la corda fixa puspè ensi.",
  "Von vorn in die erste Schlaufe stecken, hinten wieder hinaus, und festziehen. Der fertige Knoten sieht aus wie eine 8.": "Metter davant en l’emprima latsch, ora davos e strenscher. Il nuf finì vesa ora sco in 8.",
  "Die Enden einmal umeinander schlingen: links über rechts und unten durch.": "Inviertir ina giada las fins: sanester sur dretg e sutvart tras.",
  "Seil A (hell)": "corda A (clera)",
  "Seil B (dunkel)": "corda B (stgira)",
  "Die Enden noch einmal umeinander schlingen, jetzt umgekehrt: rechts über links. Festziehen. Richtig ist es, wenn bei jedem Seil beide Stränge nebeneinander aus derselben Schlaufe kommen.": "Inviertir anc ina giada las fins, ussa il cuntrari: dretg sur sanester. Strenscher. I è correct, sche mintga corda sorta cun omadus fils ina sper l’auter da la medema latsch.",
  "Seil A": "corda A",
  "Seil B": "corda B",
  "beide losen Enden liegen oben": "omaduas fins libras giaschan sura",
  "Die Schlinge hinter dem dicken Seil durchführen und durch sich selbst stecken (Ankerstich).": "Manar la latsch davos la corda grossa e la metter tras sasezza (nuf d’ancra).",
  "dickes Seil": "corda grossa",
  "Reepschnur-Schlinge": "latsch da cordetta",
  "Zug": "trair",
  "Noch einmal herum und wieder durch die eigene Schlinge; die neuen Windungen liegen innen. Sauber nebeneinander legen und festziehen. Für mehr Halt eine dritte Runde.": "Anc ina giada enturn e puspè tras l’atgna latsch; las novas voltas giaschan endadens. Metter nettamain ina sper l’autra e strenscher. Per dapli tegnida ina terza volta.",
  "Das Seil einmal um den Stamm legen.": "Metter la corda ina giada enturn il bist.",
  "← Zug": "← trair",
  "Stamm": "bist",
  "Das Ende hinter der festen Leine durch und vorn wieder zurück: Es liegt jetzt um die feste Leine.": "La fin davos la corda fixa tras e davant puspè enavos: ella giascha ussa enturn la corda fixa.",
  "Das Ende dreimal um das eigene Seil wickeln, das am Stamm anliegt. An der festen Leine ziehen: Die Windungen klemmen sich am Stamm fest.": "Volver la fin trais giadas enturn l’atgna corda che giascha vi dal bist. Trair a la corda fixa: las voltas sa serran vi dal bist.",
  "Die Leine oben festmachen. Auf halber Höhe eine feste Schlaufe in die Leine knoten – zum Beispiel einen Achterknoten mit der doppelt gelegten Leine (hier als Knoten-Punkt gezeichnet).": "Fixar la corda sisum. A mesa autezza far ina latsch fixa en la corda – per exempel in nuf otg cun la corda dubla (qua dissegnà sco punct).",
  "fester Punkt": "punct fix",
  "Schlaufenknoten": "nuf da latsch",
  "Schlaufe": "latsch",
  "Öse / Haken": "ögl / crutsch",
  "Das Ende unten durch die Öse, hinauf, von hinten durch die Schlaufe und nach unten ziehen. Die drei Stränge wirken wie ein Flaschenzug.": "La fin sutvart tras l’ögl, ensi, da davos tras la latsch e trair engiu. Ils trais fils lavuran sco in tagliaclom.",
  "Zug halten. Das Ende vorn über den gespannten Strang, hinten herum und durch die entstandene Schlaufe stecken (halber Schlag).": "Tegnair il tratg. La fin davant sur il fil tendì, enturn davos e tras la latsch che è sa furmada (mez nuf).",
  "Einen zweiten halben Schlag darunter, gleich herum: wieder durch die entstandene Schlaufe. Festziehen.": "In segund mez nuf sutvart, en la medema direcziun: puspè tras la latsch. Strenscher.",
  "ziehen": "trair",
  "Trittsiegel im Vergleich. Ein einzelner Abdruck genügt nicht zum Bestimmen.": "Pedels en cumparegliaziun. In sulet pedel na basta betg per determinar.",
  "Fuchs": "Vulp",
  "5–6 cm,": "5–6 cm,",
  "länglich": "lungatscha",
  "Hund": "Chaun",
  "rundlicher": "pli radund",
  "Wolf": "Luf",
  "Fuchs: mittlere Zehen ganz vor den seitlichen": "Vulp: dets dal mez cumplettamain davant quels da la vart",
  "Dachs: Vorderpfote.": "Tais: tatona davant.",
  "Dachs": "Tais",
  "5 Zehen fast in": "5 dets quasi",
  "einer Reihe,": "en ina lingia,",
  "kräftige Krallen": "griflas fermas",
  "davor": "davant",
  "5–10 cm lang": "5–10 cm lung",
  "Marder: Trittsiegel und Paarsprung.": "Martora: pedel e sigl a pèrs.",
  "Marder": "Martora",
  "5 Zehen,": "5 dets,",
  "Paarsprung: immer zwei": "Sigl a pèrs: adina dus",
  "Abdrücke nebeneinander": "pedels in sper l’auter",
  "Die Hufabdrücke im Vergleich.": "Ils pedels da las griflas en cumparegliaziun.",
  "Reh": "Chavriel",
  "Schalen unter 5 cm": "griflas sut 5 cm",
  "Wildschwein": "Portg selvadi",
  "dahinter zwei kleine Zehen": "davosvart dus pitschens dets",
  "Das Spurbild des Hasen: die langen Hinterpfoten landen vor den Vorderpfoten.": "La fastizs dal lieur: las lungas tatonas davos atterreschan davant las tatonas davant.",
  "Laufrichtung": "direcziun",
  "Vorderpfoten": "tatonas davant",
  "Hinterpfoten davor": "tatonas davos davant",
  "Hase": "Lieur",
  "Herzdruckmassage: Mitte der Brust, Arme gestreckt, fest und schnell.": "Massascha dal cor: amez il pèz, bratschs tendids, ferm e svelt.",
  "5–6 cm tief": "5–6 cm profund",
  "100–120 × pro Minute": "100–120 × per minuta",
  "Mitte der Brust": "amez il pèz",
  "30 × drücken, 2 × beatmen": "30 × smatgar, 2 × respirar",
  "– oder ohne Pause nur drücken": "– u mo smatgar senza posa",
  "Unterarm behelfsmässig geschient: gepolsterte Stöcke über Ellbogen und Handgelenk hinaus.": "Antbratsch immobilisà provisoricamain: bastuns tapezads sur il cumbel e la giugadira dal maun ora.",
  "Schiene über beide Gelenke hinaus": "schina sur omaduas giugaduras ora",
  "Bruch: hier nicht binden": "rumpadira: betg liar qua",
  "Finger frei lassen und prüfen": "laschar libers ils dets e controllar",
  "Verstauchung oder Prellung: PECH.": "Storta u contusiun: PECH (posa, glatsch, cumpressiun, auzar).",
  "Pause": "Posa",
  "ruhigstellen": "immobilisar",
  "Eis": "Glatsch",
  "kühlen, nie direkt": "sfradentar, mai direct",
  "Compression": "Cumpressiun",
  "elastische Binde": "binda elastica",
  "Hochlagern": "Auzar",
  "Arm / Bein hoch": "bratsch / chomma ad aut",
  "Guter und schlechter Platz: weg vom Bach, nicht unter Fels und dürren Ästen.": "Bun e nausch plaz: davent da l’aual, betg sut grippa e roms sitgs.",
  "Zwei einfache Formen: A-Form gegen Regen, Lean-to mit dem Rücken zum Wind.": "Duas furmas simplas: furma A cunter la plievgia, tetg pendent cun il dies vers il vent.",
  "Schnur zwischen": "corda tranter",
  "zwei Bäumen": "duas plantas",
  "Wind": "vent",
  "A-Form": "Furma A",
  "Dach bei Regen": "tetg cunter plievgia",
  "Lean-to": "Tetg pendent",
  "Rücken zum Wind": "dies vers il vent",
  "Ein kleines Loch, weit weg vom Wasser – Papier wieder mitnehmen.": "Ina pitschna fora, lunsch davent da l’aua – prender cun sai il palpiri.",
  "15–20 cm tief": "15–20 cm profund",
  "Bach, See": "aual, lai",
  "mindestens 60–70 m": "almain 60–70 m",
  "Loch": "fora",
  "Papier im Säckli mitnehmen": "prender il palpiri cun sai en in satg",
  "Karte einnorden: die rote Nadel parallel zum Gitter nach oben.": "Orientar la charta: la guglia cotschna parallela a la rait, ensi.",
  "1. Platte an eine": "1. Plattina vi d’ina",
  "Gitterlinie legen": "lingia da la rait",
  "2. Karte und": "2. Volver charta",
  "Kompass zusammen": "e cumpass ensemen",
  "drehen, bis die": "fin che la",
  "rote Nadel": "guglia cotschna",
  "zum oberen": "mussa vers l’ur",
  "Kartenrand zeigt": "sura da la charta",
  "Der Marschzahl folgen: Nadel im Nordpfeil, dann zeigt der Richtungspfeil den Weg.": "Suandar l’azimut: guglia en la flizza nord, lura mussa la flizza da direcziun la via.",
  "Richtungspfeil =": "flizza da direcziun =",
  "Marschrichtung": "direcziun da marsch",
  "rote Nadel genau": "guglia cotschna exact",
  "im Nordpfeil": "en la flizza nord",
  "Marschzahl beim": "leger l’azimut",
  "Strich ablesen:": "a la lingia:",
  "hier 60°": "qua 60°",
  "Die fünf Gefahrenstufen des Lawinenbulletins.": "Ils tschintg grads da privel dal bulletin da lavinas.",
  "gering": "pitschen",
  "mässig": "moderà",
  "erheblich – schon kritisch": "considerabel – gia critic",
  "gross": "grond",
  "sehr gross": "fitg grond",
  "Bulletin: slf.ch oder App «White Risk»": "Bulletin: slf.ch u app «White Risk»",
  "Die Mondphasen, wie man sie in der Schweiz sieht.": "Las fasas da la glina, sco ch’ins las vesa en Svizra.",
  "zunehmend": "creschenta",
  "Vollmond": "Glina plaina",
  "abnehmend": "smanida",
  "am Abend": "la saira",
  "am Morgen": "la damaun",
  "Leuchtet rechts (D): nimmt zu.": "Clera a dretga: crescha.",
  "Leuchtet links (C): nimmt ab.": "Clera a sanestra: smanescha.",
  "Jedes Blatt einzeln prüfen.": "Controllar mintga fegl singul.",
  "Bärlauch": "Agl selvadi",
  "jedes Blatt hat": "mintga fegl ha",
  "eigenen Stiel,": "agen pecul,",
  "riecht nach": "savura da",
  "Knoblauch": "agl",
  "Maiglöckchen": "Ziclamen da matg",
  "2–3 Blätter an": "2–3 figls vi",
  "einem Stiel,": "d’in pecul,",
  "giftig": "tissientà",
  "Herbstzeitlose": "Flur d’atun",
  "ohne Stiel,": "senza pecul,",
  "wie eine Tulpe,": "sco ina tulipana,",
  "sehr giftig": "fitg tissientà",
  "Die Beeren im Vergleich (vergrössert).": "Las bacas en cumparegliaziun (engrondidas).",
  "Heidelbeere": "Izun",
  "matt, Saft färbt stark": "mat, il suj tenscha ferm",
  "Strauch bis 50 cm": "chaglia fin 50 cm",
  "Tollkirsche": "Belladonna",
  "glänzend, 10–15 mm,": "glischanta, 10–15 mm,",
  "sitzt in grünem Stern": "en ina staila verda",
  "hochgiftig": "fitg tissientada",
  "Merkmale des Grünen Knollenblätterpilzes. Ein Bild ersetzt keine Pilzkontrolle.": "Caracteristicas dal bulieu da tissi verd. In maletg na remplazza betg la controlla da bulieus.",
  "Lamellen weiss": "lamellas alvas",
  "weisser Ring": "rintg alv",
  "Knolle in einer": "bulba en ina",
  "häutigen Hülle": "chapitscha membranusa",
  "Knollenblätterpilz": "Bulieu da tissi",
  "Hut hell- bis olivgrün": "chapè verd cler fin oliva",
  "Geprüft mit: Samariter Schweiz (Erste Hilfe – Grundlagen), Rega (Notrufnummern; Wallis: KWRO über 144), Notfallblatt von SAC und J+S.": "Controllà cun: Samaritans Svizra (emprim agid – basas), Rega (numers d’urgenza; Vallais: KWRO sur 144), fegl d’urgenza dal CAS e da G+S.",
  "Geprüft mit: Rega («So alarmieren Sie richtig», Magazin 1414 Nr. 94), Notfallblatt von SAC und J+S.": "Controllà cun: Rega («Uschia alarmais Vus endretg», magazin 1414 nr. 94), fegl d’urgenza dal CAS e da G+S.",
  "Geprüft mit: Notfallblatt von SAC und J+S.": "Controllà cun: fegl d’urgenza dal CAS e da G+S.",
  "Geprüft mit: Samariter Schweiz («Stabile Seitenlage – Übung hilft», «Erste Hilfe – Grundlagen») und Helsana («Stabile Seitenlage»).": "Controllà cun: Samaritans Svizra («Posiziun laterala stabila», «Emprim agid – basas») e Helsana («Posiziun laterala stabila»).",
  "Geprüft mit: Samariter Schweiz (Blutungen), Notfallblatt von SAC und J+S (hochhalten, Druckverband).": "Controllà cun: Samaritans Svizra (sanguinaziuns), fegl d’urgenza dal CAS e da G+S (auzar, bandascha da squitsch).",
  "Geprüft mit: Samariter Schweiz (Verbrennungen), Kinderspital Zürich (Verbrennungs- und Verbrühungsgefahren).": "Controllà cun: Samaritans Svizra (arsentadas), Spital d’uffants Turitg (privels d’arsentadas).",
  "Geprüft mit: VDE Blitzschutz («Blitzschutz im Freien»), wetter.com.": "Controllà cun: VDE Blitzschutz («protecziun cunter chametgs a l’aria libra»), wetter.com.",
  "Überlieferte Erfahrungsregeln, ohne geprüfte Quelle.": "Reglas d’experientscha tradiziunalas, senza funtauna controllada.",
  "Geprüft mit: BAG (Frühsommer-Meningoenzephalitis FSME).": "Controllà cun: UFSP (meningoencefalitis da zeccas).",
  "Geprüft mit: Notfallblatt von SAC und J+S, Rega («How to protect yourself from hypothermia»).": "Controllà cun: fegl d’urgenza dal CAS e da G+S, Rega («How to protect yourself from hypothermia»).",
  "Geprüft mit: Samariter Schweiz (Hitzschlag).": "Controllà cun: Samaritans Svizra (culp da chalur).",
  "Geprüft mit: Merkblatt «Giftschlangen – was tun?» (Kanton Schwyz).": "Controllà cun: fegl «Serps tissientadas – tge far?» (chantun Sviz).",
  "Geprüft mit: Helsana («Bienenstich: Was tun?»).": "Controllà cun: Helsana («Piztgada d’avieuls: tge far?»).",
  "Aufbau der Knoten geprüft mit Wikipedia (Bowline, Kreuzknoten, Clove hitch, Taut-line hitch, Zimmermannsstek, Prusikknoten, Fuhrmannsknoten, Figure-eight knot). Die Zeichnungen sind eigene und aus der Kreuzungsfolge gerechnet.": "Structura dals nufs controllada cun Wikipedia (Bowline, nuf plat, Clove hitch, Taut-line hitch, nuf da laina, nuf Prusik, nuf da charrer, nuf otg). Ils dissegns èn agens e calculads da la successiun dals cruschaments.",
  "Geprüft mit: Infoblatt «Wildtierspuren» (Naturzentrum Glarnerland), waldwissen.net («Die Kunst des Fährtenlesens»), familienleben.ch.": "Controllà cun: fegl d’infurmaziun «Fastizs d’animals selvadis» (Naturzentrum Glarnerland), waldwissen.net («L’art da leger fastizs»), familienleben.ch.",
  "Geprüft mit: Infoblatt «Wildtierspuren» (Naturzentrum Glarnerland), waldwissen.net.": "Controllà cun: fegl d’infurmaziun «Fastizs d’animals selvadis» (Naturzentrum Glarnerland), waldwissen.net.",
  "Geprüft mit: Infoblatt «Wildtierspuren» (Naturzentrum Glarnerland), waldwissen.net, familienleben.ch.": "Controllà cun: fegl d’infurmaziun «Fastizs d’animals selvadis» (Naturzentrum Glarnerland), waldwissen.net, familienleben.ch.",
  "Geprüft mit: BLV (Speisepilze), Tox Info Suisse (Merkblatt Knollenblätterpilze), Samariter Schweiz (Nummer 145).": "Controllà cun: USAV (bulieus mangiabels), Tox Info Suisse (fegl bulieus da tissi), Samaritans Svizra (numer 145).",
  "Geprüft mit: SRF («Der Bärlauch und seine giftigen Doppelgänger»).": "Controllà cun: SRF («L’agl selvadi e ses sosias tissientads»).",
  "Geprüft mit: Tox Info Suisse («Red berries, black berries …»), gartenjournal.net (Heidelbeere).": "Controllà cun: Tox Info Suisse («Red berries, black berries …»), gartenjournal.net (izun).",
  "Geprüft mit: BLV (Speisepilze), Tox Info Suisse (Merkblatt Knollenblätterpilze), wissen.de (Merkmale).": "Controllà cun: USAV (bulieus mangiabels), Tox Info Suisse (fegl bulieus da tissi), wissen.de (caracteristicas).",
  "Geprüft mit: Rega (Erste-Hilfe-Flyer), J+S-Merkblatt «BLS-AED Reanimation» (BASPO), Helsana («Erste Hilfe bei Herzstillstand»).": "Controllà cun: Rega (fegl d’emprim agid), fegl G+S «BLS-AED reanimaziun» (UFSPO), Helsana («Emprim agid en cas d’arrest dal cor»).",
  "Geprüft mit: Rega (Erste-Hilfe-Flyer), Helsana («Erste Hilfe: Notfälle von A bis Z»).": "Controllà cun: Rega (fegl d’emprim agid), Helsana («Emprim agid: urgenzas da A fin Z»).",
  "Geprüft mit: CHUV (Patienteninformation Schädel-Hirn-Trauma), Helsana («Erste Hilfe: Notfälle von A bis Z»).": "Controllà cun: CHUV (infurmaziun per pazients, trauma dal cranium), Helsana («Emprim agid: urgenzas da A fin Z»).",
  "Geprüft mit: MSD Manual, Ausgabe für Patienten («Erfrierungen»).": "Controllà cun: MSD Manual, ediziun per pazients («Schelentadas»).",
  "Geprüft mit: MSD Manual, Ausgabe für Patienten («Akute Höhenkrankheit»).": "Controllà cun: MSD Manual, ediziun per pazients («Malsogna d’autezza acuta»).",
  "Geprüft mit: PLANAT («Hochwasser und Murgänge»: Murgänge fast ohne Vorwarnung); die anderen Punkte sind allgemeine Erfahrungsregeln.": "Controllà cun: PLANAT («Auas grondas e boudas»: boudas quasi senza preavis); ils auters puncts èn reglas d’experientscha generalas.",
  "Geprüft mit: Leave No Trace (Prinzip 3, «Dispose of Waste Properly»).": "Controllà cun: Leave No Trace (princip 3, «Dispose of Waste Properly»).",
  "Geprüft mit: SRF Espresso («So berechnen Sie die Wanderzeit», Faustregel der Schweizer Wanderwege), Beobachter («Wanderwegweiser: die gelben Zeiten»).": "Controllà cun: SRF Espresso («Uschia calculais Vus il temp da viandar», regla da Sendas Svizras), Beobachter («Indicaturs da sendas: ils temps mellens»).",
  "Geprüft mit: Suva («Lawinen besser einschätzen»: Stufe 3, White Risk, LVS / Sonde / Schaufel, Kurse).": "Controllà cun: Suva («Valitar meglier las lavinas»: grad 3, White Risk, LVS / sonda / pala, curs).",
  "Geprüft mit: CSS («Essbare Wildpflanzen»: Löwenzahn, Sammelregeln). Sauerklee ohne geprüfte Quelle.": "Controllà cun: CSS («Plantas selvadias mangiablas»: flur da piertg, reglas da rimnar). Trifegl acid senza funtauna controllada.",
  "Geprüft mit: CSS («Essbare Wildpflanzen»: Brennnessel, Sammelregeln).": "Controllà cun: CSS («Plantas selvadias mangiablas»: urtgia, reglas da rimnar).",
  "«Heute Nacht» wird auf dem Gerät gerechnet (Sonne etwa ± 2 Min., Mond etwa ± 5 Min.).": "«Questa notg» vegn calculà sin l’apparat (sulegl ca. ± 2 min, glina ca. ± 5 min).",
  "Von MoveEye, offline auf dem Gerät. Ersetzt keinen Erste-Hilfe-Kurs – im Notfall 112 / 144. Weiterlesen (englisch, gemeinfrei): «US Army Survival Manual FM 21-76».": "Da MoveEye, offline sin l’apparat. Na remplazza betg in curs d’emprim agid – en cas d’urgenza 112 / 144. Per leger vinavant (englais, liber): «US Army Survival Manual FM 21-76».",
  "Übersetzt, nicht von Fachleuten geprüft – im Zweifel gilt die deutsche Fassung.": "Translatà, betg controllà da spezialists – en cas da dubi vala la versiun tudestga.",
  "Tipp des Abends": "Cussegl da la saira",
  "Artikel": "artitgels",
  "Nichts gefunden.": "Nagut chattà.",
  "mit Bildern": "cun maletgs",
  "Inhalt": "Cuntegn",
  "Nie nur nach diesem Almanach oder einer App essen": "Mai mangiar mo tenor quest almanac u ina app",
  "Im Zweifel nicht essen. Vergiftung: Tox Info Suisse": "En dubi betg mangiar. Intoxicaziun: Tox Info Suisse",
  "Notfall": "Urgenza",
  "Was hat meine Kamera gesehen? Zu den Aufnahmen": "Tge ha mia camera vesì? Tar las registraziuns",
  "Bestimmen (im Digitalen Rucksack) – ein Hinweis zum Nachschlagen, keine Freigabe zum Essen": "Determinar (en il satgados digital) – in indizi per tschertgar, nagina permissiun da mangiar",
  "Zurück": "Enavos",
  "Kapitel": "Chapitel",
  "Weiter": "Vinavant",
  "Kopiert": "Copià",
  "Kopieren": "Copiar",
  "Mein Standort für den Notruf": "Mia posiziun per il clom d’urgenza",
  "Schweizer Koordinaten (LV95: Ost / Nord)": "Coordinatas svizras (LV95: ost / nord)",
  "WGS84 (Breite, Länge)": "WGS84 (latitudo, longitudo)",
  "Standort von MoveEye": "Posiziun da MoveEye",
  "Bist du woanders, gilt dein eigener Standort.": "Sche ti es en in auter lieu, vala tia atgna posiziun.",
  "Offline-Karte": "Charta offline",
  "Der gespeicherte Standort wird nur im WLAN von MoveEye angezeigt (oder auf einem angemeldeten Gerät).": "La posiziun memorisada vegn mussada mo en il WLAN da MoveEye (u sin in apparat annunzià).",
  "Kein Standort gespeichert – so setzt du ihn: MoveEye-Seite auf dem Handy über https öffnen und den Standort erlauben, oder in den Einstellungen Breitengrad und Längengrad eintragen.": "Nagina posiziun memorisada – uschia la fixeschas ti: avrir la pagina da MoveEye sin il telefonin via https e permetter la posiziun, u endatar latitudo e longitudo en las configuraziuns.",
  "SOS mit der Lampe": "SOS cun la lampa",
  "keine Lampe angeschlossen – MoveEye kann hier nicht blinken. Alpines Notsignal: sechsmal pro Minute ein Zeichen (blinken, pfeifen, rufen), eine Minute warten, wiederholen.": "nagina lampa colliada – MoveEye na po betg cliccar qua. Signal d’urgenza alpin: sis signals per minuta (cliccar, tschivlar, clamar), spetgar ina minuta, repeter.",
  "MoveEye blinkt · · · — — — · · · und hört in": "MoveEye clicca · · · — — — · · · e chala da sez en",
  "von selbst auf.": ".",
  "Gerade hat das Alarm-Licht Vorrang.": "Gist ussa ha la glisch d’alarm la prioritad.",
  "Stopp": "Stop",
  "MoveEye blinkt mit dem weissen Licht · · · — — — · · · (SOS), 5 Minuten lang. Der Besitzer bekommt eine Nachricht. Nur im Notfall.": "MoveEye clicca cun la glisch alva · · · — — — · · · (SOS), 5 minutas ditg. Il possessur survegn in messadi. Mo en cas d’urgenza.",
  "SOS-Lampe starten": "Aviar la lampa SOS",
  "Kein Luftdruck-Sensor (BME280) angeschlossen – hier stünden sonst Luftdruck und Trend. Die Wolken lesen hilft auch.": "Nagin sensor da pressiun (BME280) collià – uschiglio stessan qua la pressiun e la tendenza. Leger ils nivels gida era.",
  "Verlauf der letzten": "Svilup da las ultimas",
  "Stunden": "uras",
  "Luftdruck jetzt": "Pressiun ussa",
  "letzte Stunde": "ultima ura",
  "letzte 3 Stunden": "ultimas 3 uras",
  "Temperatur": "Temperatura",
  "Erfahrungswerte, keine amtliche Regel: Ein Abfall von mehr als etwa 1 hPa pro Stunde gilt hier als schnell, mehr als 2 hPa pro Stunde als sehr schnell. Das ist ein Hinweis, keine Vorhersage. Sommergewitter kommen oft ohne Vorwarnung im Luftdruck – immer auch den Himmel beobachten. Gemessen am Standort von MoveEye": "Valurs d’experientscha, betg ina regla uffiziala: ina sbassada da passa ca. 1 hPa per ura vala qua sco svelta, da passa 2 hPa per ura sco fitg svelta. Quai è in indizi, nagina prognosa. Urizis da stad vegnan savens senza preavis en la pressiun – adina era observar il tschiel. Mesirà al lieu da MoveEye",
  "Heute Nacht": "Questa notg",
  "beleuchtet": "illuminada",
  "Um 23 Uhr zu sehen:": "Da vesair a las 23:",
  "Wenig Mondlicht – gut für Sterne und Sternschnuppen.": "Pauca glisch da la glina – bun per stailas e stailas curridas.",
  "Heller Mond – schwache Sterne und die Milchstrasse sind schlecht zu sehen.": "Glina clera – stailas flaivlas e la Via da latg sa vesan mal.",
  "Mehr": "Dapli",
  "Überlebens-Almanach": "Almanac da survivenza",
  "Suchen …": "Tschertgar …",
  "Almanach schliessen": "Serrar l’almanac",
  "Grosse Schrift": "Scrittira gronda",
  "Hell / Dunkel / Rotlicht (wie überall in MoveEye)": "Cler / stgir / glisch cotschna (sco dapertut en MoveEye)",
  "Vorlesen": "Leger a vusch auta",
  "vom GPS-Modul": "dal modul GPS",
  "vom Handy übernommen": "surpiglià dal telefonin",
  "aus den Einstellungen": "da las configuraziuns",
  "gespeichert": "memorisada",
  "Sonnenuntergang": "Rendida dal sulegl",
  "ganz dunkel ab": "cumplettamain stgir a partir da",
  "wird nicht ganz dunkel": "na vegn betg cumplettamain stgir",
  "ganz dunkel bis": "cumplettamain stgir fin",
  "Sonnenaufgang": "Levada dal sulegl",
  "Mond": "Glina",
  "Mondaufgang": "Levada da la glina",
  "heute keiner": "oz nagin",
  "Monduntergang": "Rendida da la glina",
  "Polarstern (Kleiner Wagen)": "Staila polara (Char pitschen)",
  "Wega (Sommerdreieck)": "Vega (triangul da stad)",
  "Deneb (Sommerdreieck)": "Deneb (triangul da stad)",
  "Atair (Sommerdreieck)": "Atair (triangul da stad)",
  "Orion (Wintersternbild)": "Orion (constellaziun d’enviern)",
  "im Norden": "en il nord",
  "im Nordosten": "en il nordost",
  "im Osten": "en l’ost",
  "im Südosten": "en il sidost",
  "im Süden": "en il sid",
  "im Südwesten": "en il sidvest",
  "im Westen": "en il vest",
  "im Nordwesten": "en il nordvest",
  "Der Luftdruck fällt sehr schnell. Das kann auf ein Gewitter oder einen Sturm hindeuten – Zelt sichern, Schutz suchen, Himmel beobachten.": "La pressiun croda fitg svelt. Quai po muntar in urizi u ina tempesta – assegurar la tenda, tschertgar protecziun, observar il tschiel.",
  "Der Luftdruck fällt schnell. Das kann auf eine Front, starken Wind oder ein Gewitter hindeuten – Himmel beobachten, Zelt abspannen.": "La pressiun croda svelt. Quai po muntar in front, vent ferm u in urizi – observar il tschiel, tender la tenda.",
  "Der Luftdruck fällt langsam – das Wetter wird eher schlechter.": "La pressiun croda plaun – l’aura vegn plitost pli nauscha.",
  "Der Luftdruck steigt – das Wetter wird eher besser.": "La pressiun crescha – l’aura vegn plitost meglra.",
  "Noch zu wenig Messwerte für einen Trend (braucht etwa eine Stunde).": "Anc memia paucas mesiraziuns per ina tendenza (dovra circa ina ura).",
  "Der Luftdruck ist ziemlich stabil.": "La pressiun è plitost stabila.",
  "SOS-Lampe ist aus.": "La lampa SOS è giu.",
  "keine Lampe angeschlossen": "nagina lampa colliada",
  "SOS-Lampe blinkt schon.": "La lampa SOS clicca gia.",
  "Die SOS-Lampe wurde in der letzten Stunde schon gestartet (Gäste: 1-mal pro Stunde). Im Notfall 112 / 144 anrufen.": "La lampa SOS è gia vegnida aviada en l’ultima ura (giasts: 1 giada per ura). En cas d’urgenza telefonar 112 / 144.",
  "SOS-Lampe blinkt.": "La lampa SOS clicca.",
  "Die SOS-Lampe lässt sich nur im WLAN von MoveEye starten.": "La lampa SOS po vegnir aviada mo en il WLAN da MoveEye.",
  "zunehmender Mond": "glina creschenta",
  "abnehmender Mond": "glina smanida",
  "letztes Viertel": "ultim quart",
  "abnehmende Sichel": "farcla smanida",
  "Neumond": "glina nova",
  "zunehmende Sichel": "farcla creschenta",
  "erstes Viertel": "emprim quart"
 }
}
