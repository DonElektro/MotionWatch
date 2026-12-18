#@ MoveEye – Teil 639zzu_almanach_tx_fr: Überlebens-Almanach – Übersetzung Französisch (Kapitel, Artikel, Bilder, Texte der Seite). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, rucksack
#@ Einstieg: ALM_TX_FR (nur Daten; Logik in 639zzu_almanach_sprachen)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/almanach_test.py, alm_sprachen_selftest
#@ Entscheide: ganzer Almanach übersetzt (Besitzer 18.12.2026 18:16), übersetzt von Claude, nicht von Fachleuten geprüft
# Schlüssel = der deutsche Text (Titel eines Artikels, Kapitel-Schlüssel, Bildunterschrift, Beschriftung, Text der Seite). Fehlt etwas, erscheint Deutsch.
# Ändert sich ein deutscher Text, passt der Schlüssel nicht mehr: dann erscheint dort Deutsch, bis die Übersetzung nachgezogen ist
# (werkzeuge/almanach_test.py meldet es). Ein Literal auf oberster Ebene: bauen.py legt es in die Zusatzdatei.
ALM_TX_FR = {
 "kap": {
  "notfall": "Urgence",
  "wetter": "Lire la météo",
  "gesundheit": "Santé en plein air",
  "essbar": "Comestible ou toxique ?",
  "wasser": "Eau",
  "feuer": "Feu",
  "orientierung": "Orientation",
  "lager": "Campement et animaux",
  "winter": "Hiver",
  "spuren": "Traces d’animaux",
  "knoten": "Nœuds et outils",
  "nacht": "Ciel nocturne",
  "abend": "Lecture du soir"
 },
 "art": {
  "Notrufnummern Schweiz": [
   "Numéros d’urgence en Suisse",
   "Retiens ces numéros :\n\n- 144 – ambulance / service de sauvetage : le bon numéro pour toutes les urgences médicales\n- 1414 – Rega (hélicoptère de sauvetage), de préférence via l’app Rega : elle transmet ta position\n- En Valais, le sauvetage en montagne s’alerte par le 144, pas par le 1414\n- 112 – numéro d’urgence européen ; on peut le composer même sans code PIN\n- 117 – police\n- 118 – pompiers\n- 145 – Tox Info Suisse (intoxications)\n\nAu téléphone : où est le lieu de l’accident (coordonnées – voir « Ma position » en haut du chapitre) ? Qui appelle et comment te joindre ? Que s’est-il passé ? Combien de personnes sont touchées, quelles sont leurs blessures ? Quel temps fait-il sur place ?"
  ],
  "Kein Netz – was jetzt?": [
   "Pas de réseau – que faire ?",
   "Pour alerter avec le téléphone, il faut au moins une faible liaison avec un réseau mobile.\n\n- Changer d’endroit : monter de quelques mètres ou sur une bosse aide souvent.\n- Si tu n’arrives pas à joindre la Rega avec l’app ou le 1414, essaie le 112.\n- Économiser la batterie : écran sombre, rien d’autre en marche.\n- Sans aucun réseau : signal de détresse alpin (voir « Signaux de détresse »), rester auprès du blessé si quelqu’un d’autre va chercher de l’aide.\n\nPour qui est souvent sans réception : il existe des radios d’urgence et des balises satellites."
  ],
  "Notsignale": [
   "Signaux de détresse",
   "Signal de détresse alpin : donner six signaux par minute (crier, siffler, faire clignoter une lumière), attendre une minute, puis recommencer. La réponse : trois signaux par minute, attendre une minute, recommencer.\n\nPour l’hélicoptère : les deux bras levés en biais comme un Y signifient YES = « Oui, nous avons besoin d’aide ». Un bras levé en biais, l’autre en biais vers le bas comme un N signifient NO = « Non, nous n’avons pas besoin d’aide »."
  ],
  "Die stabile Seitenlage": [
   "La position latérale de sécurité",
   "Pour les personnes inconscientes qui respirent normalement. D’abord contrôler la respiration.\n\n- S’agenouiller à côté de la personne. Écarter à angle droit le bras qui est de ton côté.\n- Poser l’autre bras sur la poitrine de la personne.\n- Placer les jambes tendues l’une à côté de l’autre.\n- Tourner la personne vers toi en la tenant par l’épaule et la hanche, jusqu’à ce que le ventre soit clairement tourné vers le sol.\n- Plier le bras et la jambe du dessus – ils soutiennent le corps.\n- Basculer légèrement la tête en arrière, de façon que la bouche ouverte soit tournée vers le bas.\n- Appeler le 144. Protéger du froid, de la chaleur et de l’humidité, contrôler régulièrement la respiration.\n\nSi la personne ne respire pas normalement : appeler tout de suite le 144 et réanimer. Comprimer 30 fois au milieu de la poitrine, 5–6 cm de profondeur, 100 à 120 fois par minute, puis 2 insufflations – ou, sans insufflation, simplement continuer à comprimer. Si un défibrillateur (DEA) est là : l’allumer et suivre ses instructions.\n\nLe mieux est d’apprendre cela dans un cours, par exemple auprès d’une section de samaritains."
  ],
  "Wiederbelebung (Herzdruckmassage)": [
   "Réanimation (massage cardiaque)",
   "Pour une personne qui ne réagit pas et ne respire pas normalement (pas de respiration ou seulement quelques inspirations isolées, comme des hoquets).\n\n- Lui parler fort, la saisir par les épaules. Pas de réaction : appeler à l’aide à haute voix.\n- Appeler tout de suite le 144, haut-parleur allumé – la centrale d’appels d’urgence peut te guider au téléphone. Faire chercher un défibrillateur (DEA) par quelqu’un.\n- Allonger la personne à plat sur le dos, sur un sol dur.\n- Poser le talon de la main au milieu de la poitrine, l’autre main par-dessus. Bras tendus, épaules à la verticale au-dessus des mains.\n- Comprimer fort et vite : 5–6 cm de profondeur, 100 à 120 fois par minute. Après chaque compression, relâcher complètement la poitrine. Si possible sans pauses.\n- Qui l’a appris : après 30 compressions, 2 insufflations (30:2). Qui ne peut ou ne veut pas insuffler : continuer à comprimer sans pause.\n- Dès que le DEA est là : l’allumer et suivre exactement ses instructions.\n- S’il y a plusieurs sauveteurs : se relayer environ toutes les 2 minutes – comprimer fatigue, et fatigué on comprime trop peu profond. Changer rapidement.\n- Continuer jusqu’à ce que le service de sauvetage prenne le relais ou que la personne respire de nouveau normalement. Si elle respire de nouveau : position latérale de sécurité, continuer à surveiller la respiration.\n\nChez l’enfant, comprimer d’environ un tiers de la hauteur du thorax.\n\nLa seule erreur, c’est de ne rien faire. On gagne en assurance dans un cours (BLS-AED), par exemple auprès d’une section de samaritains."
  ],
  "Blutungen": [
   "Hémorragies",
   "Plaies qui saignent fortement : appuyer tout de suite fermement sur la plaie – avec ce qu’on a sous la main (linge propre, pansement, à défaut la main). Si possible, surélever le bras ou la jambe qui saigne.\n\nEn cas d’hémorragie forte, appeler tout de suite le 144 ou charger quelqu’un de le faire. Poser un pansement compressif solide et continuer d’appuyer jusqu’à l’arrivée des secours."
  ],
  "Verbrennungen": [
   "Brûlures",
   "Refroidir au moins 10 minutes sous l’eau courante tiède (environ 15–20 °C, pas glacée). À cause du risque d’hypothermie, ne refroidir que l’endroit blessé – c’est particulièrement vrai pour les enfants.\n\n- Ne pas retirer les vêtements collés à la peau.\n- Ne jamais mettre de remèdes de grand-mère comme de la farine, du dentifrice ou de l’huile sur la plaie.\n- Ensuite couvrir avec un pansement sec et propre.\n\nEn cas de brûlures graves ou étendues et chez les enfants : appeler le 144. Dans le doute, montrer la plaie à un médecin."
  ],
  "Verstauchung und Knochenbruch": [
   "Entorse et fracture",
   "Signes d’une fracture : fortes douleurs, enflure, hématome ; le bras ou la jambe ne peut pas bouger ou se trouve dans une position anormale. Une entorse ressemble souvent à cela – dans le doute, traiter comme une fracture.\n\n- Bouger le moins possible la partie blessée et l’immobiliser – dans la position la moins douloureuse.\n- Ne jamais redresser ni remettre l’os en place soi-même.\n- Attelle de fortune : poser de chaque côté deux objets rigides (bâtons, branches, matelas isolant ou journal roulé) bien rembourrés. L’attelle dépasse l’articulation au-dessus et au-dessous de la blessure. Attacher avec un foulard triangulaire, une bande ou une ficelle – pas directement sur la fracture et sans serrer.\n- Laisser les doigts ou les orteils libres : s’ils deviennent froids, pâles, bleus ou insensibles, desserrer les liens.\n- Porter un bras blessé contre le corps avec un foulard triangulaire.\n- Fracture ouverte (plaie, os visible) : couvrir de façon stérile, ne rien enfoncer.\n- Entorse ou contusion – PECH : pause (immobiliser), glace (refroidir, jamais directement sur la peau, un linge entre deux), compression (bande élastique, pas trop serrée), surélever.\n\nAppeler le 144 en cas de fracture présumée à la jambe, au bassin ou à la colonne vertébrale, de fracture ouverte, si la personne ne peut pas marcher seule ou si elle devient pâle et moite (choc). En terrain difficile : Rega 1414. Douleurs à la nuque ou au dos après une chute : ne pas bouger la personne, maintenir la tête immobile, 144."
  ],
  "Kopfverletzung und Schock": [
   "Blessure à la tête et choc",
   "Après un coup sur la tête ou une chute : faire asseoir ou allonger la personne et ne pas la laisser seule. Une brève perte de connaissance, des trous de mémoire, des vertiges, des nausées ou des maux de tête font penser à une commotion cérébrale – la faire examiner par un médecin.\n\nTout de suite le 144 en présence de ces signes d’alerte – même s’ils n’apparaissent que des heures plus tard (le plus souvent dans les 24 premières heures) :\n\n- forte somnolence, difficile à réveiller, perte de connaissance\n- maux de tête qui s’aggravent vite\n- vomissements répétés\n- confusion, troubles de la parole, comportement inhabituel\n- crise convulsive\n- engourdissement ou faiblesse d’une partie du corps, troubles de la vue, de l’ouïe ou de l’équilibre\n\nDouleurs à la nuque : ne pas bouger la tête. Inconsciente mais respire normalement : position latérale de sécurité. Ne respire pas normalement : réanimation.\n\nChoc : après un accident, une forte perte de sang ou une réaction allergique grave, la circulation peut lâcher. Signes : peau pâle et fraîche, sueurs froides, pouls rapide, respiration rapide, agitation ou confusion.\n\n- Appeler le 144.\n- Arrêter les saignements, allonger la personne à plat.\n- La protéger du froid et de la chaleur : couvrir, isoler du sol.\n- Ne rien donner à manger ni à boire.\n- La rassurer, ne pas la laisser seule, contrôler régulièrement respiration et conscience."
  ],
  "Erste-Hilfe-Set für das Camping": [
   "Trousse de secours pour le camping",
   "- Pansements de plusieurs tailles, compresses stériles, deux bandes de gaze, une bande élastique\n- Désinfectant, pince ou carte à tiques, pince à épiler, ciseaux\n- Couverture de survie, gants jetables, foulard triangulaire\n- Pansements pour ampoules, pommade cicatrisante, crème solaire, anti-moustiques\n- Antidouleurs et médicaments personnels (assez pour quelques jours de plus)\n- Lampe frontale avec batteries pleines, sifflet\n\nUne fois par an, contrôler : dates de péremption, remplacer ce qui a été utilisé."
  ],
  "Gewitter: wie nah ist es?": [
   "Orage : à quelle distance ?",
   "Compte les secondes entre l’éclair et le tonnerre : trois secondes correspondent à environ un kilomètre. Qui entend le tonnerre est déjà à portée (moins d’environ 10 km) – il faut chercher un abri maintenant. Si l’éclair et le tonnerre sont séparés de 10 secondes ou moins, il y a danger de mort immédiat. L’orage n’est passé que lorsqu’on n’a plus entendu de tonnerre pendant une demi-heure.\n\nSûrs : bâtiments solides et voitures fermées. Pas sûrs : arbres isolés, groupes d’arbres, lisières de forêt, sommets, terrain ouvert. Une tente ne protège pas – c’est aussi dangereux que d’être en plein air."
  ],
  "Draussen vom Gewitter überrascht": [
   "Surpris par un orage dehors",
   "- S’éloigner des sommets, des arbres isolés, des groupes d’arbres et des lisières. Un creux ou un chemin creux offre un peu de protection – mais pas un lit de ruisseau (crue).\n- Garder si possible 10 m de distance avec tous les arbres et les branches.\n- S’accroupir, les pieds bien joints, si possible sur un support isolant (sac à dos, matelas).\n- Chaque personne pour soi, à distance les unes des autres : au moins un mètre, mieux trois.\n- S’éloigner des clôtures métalliques ; poser les vélos et autres objets métalliques.\n- Depuis la tente, passer si possible dans une voiture ou un bâtiment."
  ],
  "Wolken als Wettervorhersage": [
   "Les nuages pour prévoir le temps",
   "Ce sont des règles d’expérience transmises. Elles aident à observer, mais ne sont pas une prévision sûre – l’app météo et la pression de l’air en haut du chapitre en font partie.\n\n- Ciel pommelé le matin : souvent le temps change au cours de la journée.\n- Cumulus qui montent déjà haut dans la matinée : risque d’orage l’après-midi.\n- Une enclume au sommet d’un nuage : l’orage est là ou arrive.\n- Cirrus qui deviennent plus denses et se transforment en voile : souvent de la pluie dans un ou deux jours.\n- Un halo autour du soleil ou de la lune : de l’humidité arrive, souvent de la pluie."
  ],
  "Föhn und Bise": [
   "Foehn et bise",
   "Foehn : vent chaud et sec qui descend sur le versant nord des Alpes. Vue très dégagée, les montagnes semblent proches. Dangers : rafales de tempête dans les vallées à foehn (Reuss, Linth, Rhin), danger d’incendie de forêt, et quand il s’effondre, la pluie arrive souvent vite. Bien haubaner la tente.\n\nBise : vent froid du nord-est sur le Plateau, surtout au bord du Léman et dans le Seeland. On a beaucoup plus froid que ce que montre le thermomètre. Placer la tente le côté étroit face au vent."
  ],
  "Kälte in der Nacht": [
   "Le froid la nuit",
   "Même en été, il fait froid la nuit en montagne – environ 0,6 °C de moins par 100 mètres d’altitude, encore plus froid par ciel dégagé.\n\n- Le matelas isolant est plus important que le sac de couchage : c’est par le dessous qu’on perd le plus de chaleur.\n- Des vêtements secs pour la nuit, pas ceux, transpirés, de la journée.\n- Mettre un bonnet, manger quelque chose avant de dormir et boire chaud, bouger un peu.\n- Une bouteille d’eau chaude (bien fermée) dans le sac de couchage réchauffe pendant des heures."
  ],
  "Zecken": [
   "Tiques",
   "En Suisse, il y a des tiques jusqu’à environ 2000 m d’altitude ; elles peuvent transmettre la méningo-encéphalite à tiques (FSME) et la borréliose. Toute la Suisse sauf le canton du Tessin est considérée comme zone à risque pour la FSME ; la vaccination y est en général recommandée dès 3 ans – demande à ton médecin.\n\n- Pantalons longs, chaussettes par-dessus le bas du pantalon, produit anti-tiques.\n- Le soir, examiner tout le corps, y compris le creux des genoux, l’aine, les aisselles, la naissance des cheveux (chez les enfants, la tête !).\n- Saisir tout de suite une tique avec une pince fine, une pince ou une carte à tiques directement au ras de la peau et l’extraire tout droit d’une traction régulière. Ne pas l’écraser, pas d’huile, pas de colle. Ensuite désinfecter l’endroit.\n- Marquer l’endroit et noter la date. S’il devient rouge et s’étend dans les semaines suivantes (érythème migrant) ou si de la fièvre et des douleurs dans les membres apparaissent : chez le médecin."
  ],
  "Unterkühlung": [
   "Hypothermie",
   "Qui a froid longtemps perd plus de chaleur que le corps ne peut en produire. Le grelottement est le chauffage du corps.\n\n- Protéger contre un refroidissement supplémentaire : à l’abri du vent et de l’humidité, couvrir (sac de couchage, couverture de survie, vestes) et isoler du sol froid (matelas, sac à dos, branches).\n- Ne pas attendre trop longtemps pour alerter – surtout pendant la saison froide : 144 ou Rega 1414.\n- Si la personne est confuse, très somnolente ou inconsciente, c’est une urgence."
  ],
  "Erfrierungen": [
   "Gelures",
   "Par le froid et le vent, ce sont d’abord les doigts, les orteils, le nez, les oreilles et les joues qui gèlent. Des vêtements mouillés, des chaussures serrées et l’épuisement aggravent la situation.\n\nReconnaître : la peau devient blanche ou grisâtre et insensible. Si la gelure est plus profonde, la peau gonfle et forme des cloques ; très profonde, elle est dure et froide. Souvent, on ne le remarque pas soi-même – regardez-vous mutuellement le visage.\n\n- Penser d’abord à l’hypothermie : à l’abri du vent et du froid, bien emballer. Si la personne est éveillée, lui donner quelque chose de chaud à boire.\n- Réchauffer lentement avec la chaleur du corps : mains froides sous les aisselles, pieds froids contre le ventre d’une autre personne. Si possible dans de l’eau agréablement chaude (environ 37–39 °C, pas chaude). Le réchauffement peut faire très mal.\n- Ne pas frotter, ne pas frictionner avec de la neige, ne pas masser.\n- Pas de chaleur directe : pas près du feu, pas de coussin chauffant – la personne ne sent pas qu’elle se brûle.\n- Ne pas dégeler si l’endroit risque de geler à nouveau ensuite : un nouveau gel fait plus de dégâts. Réchauffer seulement dans un endroit chaud et sûr.\n- Ne pas percer les cloques, couvrir de façon lâche et sèche.\n\nToute gelure avec cloques, changement de couleur ou insensibilité doit être vue par un médecin. En montagne : 144 ou Rega 1414."
  ],
  "Hitze und Sonne": [
   "Chaleur et soleil",
   "Coup de chaleur : la peau est chaude ou rouge, sèche ou humide ; il peut s’y ajouter de l’étourdissement, des vomissements et une température corporelle élevée. Un coup de chaleur met la vie en danger – tout de suite le 144.\n\n- Amener la personne dans un endroit plus frais, desserrer les vêtements serrés.\n- Poser des linges frais et humides, l’éventer. Si nécessaire refroidir plus vite : compresses froides sur la nuque, les aisselles, l’aine, les poignets et les chevilles.\n- Si la personne est consciente : lui faire boire de l’eau fraîche à petites gorgées.\n- Prévenir : chapeau, beaucoup boire, pause pendant la chaleur de midi, protection solaire."
  ],
  "Höhenkrankheit": [
   "Mal d’altitude",
   "Dès environ 2400 m d’altitude, chacun peut souffrir du mal d’altitude – même les personnes bien entraînées. Les troubles apparaissent le plus souvent 6 à 10 heures après la montée, souvent pendant la première nuit.\n\nSignes : maux de tête, avec nausées, perte d’appétit, vertiges, fatigue, faiblesse ou mauvais sommeil.\n\nLa règle la plus importante : qui est malade en altitude ne monte pas plus haut.\n\n- Troubles légers : rester à la même altitude, se reposer, boire suffisamment – ne continuer que lorsque tout est passé.\n- Si ça ne s’améliore pas ou empire : descendre. 500 à 1000 m plus bas aident le plus souvent rapidement.\n- Urgence – descendre tout de suite, jamais seul, et chercher de l’aide (144 / Rega 1414) : confusion, démarche hésitante et titubante, essoufflement déjà au repos, toux avec râles ou gargouillements, lèvres bleues.\n\nPrévenir : monter lentement. Au-dessus de 3000 m, ne dormir chaque jour qu’environ 500 m plus haut au maximum et faire un jour de repos toutes les 3 à 4 nuits. L’altitude où l’on dort compte plus que le point le plus haut de la journée. En Suisse, cela concerne surtout les nuits dans les cabanes situées très haut."
  ],
  "Schlangen in der Schweiz": [
   "Serpents en Suisse",
   "La Suisse compte huit espèces de serpents ; seules deux sont venimeuses : la vipère aspic et la vipère péliade. Elles vivent surtout sur des pentes ensoleillées du Jura et des Alpes ; sur le Plateau, on n’en trouve pratiquement pas.\n\nLes vipères ont une pupille en fente, les couleuvres inoffensives une pupille ronde. Couleur et dessin varient énormément chez toutes les espèces et ne permettent pas de les reconnaître. Un serpent indigène de plus de 90 cm est certainement inoffensif. Mais personne n’a besoin de s’approcher autant : ne pas toucher, laisser au serpent une voie de fuite ou passer calmement à environ 2 m de distance. Tous les serpents sont protégés en Suisse.\n\nAprès une morsure :\n\n- Garder son calme. Enlever bagues et montre du bras mordu.\n- Désinfecter la plaie, immobiliser le bras ou la jambe.\n- Aller en douceur chez le médecin ou à l’hôpital – toute morsure de serpent venimeux doit être suivie par un médecin, même sans symptômes. Aide : 144, Tox Info 145.\n- Ne pas faire de garrot, ne pas inciser, ne pas sucer, pas de glace, pas d’alcool.\n\nLes morsures sont rares, et les cas graves l’exception ; ce sont surtout les réactions allergiques qui sont dangereuses."
  ],
  "Wespen und Bienen": [
   "Guêpes et abeilles",
   "- Pas de mouvements brusques. Ne pas laisser traîner restes de nourriture et boissons ouvertes.\n- Piqûre : retirer le dard le plus vite possible sans écraser la poche à venin – le pousser de côté avec l’ongle ou une carte. Refroidir (eau froide, gel réfrigérant).\n- Piqûre au cou, dans la bouche ou la gorge : tout de suite le 144 – l’enflure peut boucher les voies respiratoires.\n- Aussi le 144 en cas de signes d’une réaction allergique grave : éruption sur tout le corps, cœur qui s’emballe, vertiges, détresse respiratoire. Les personnes allergiques ont toujours leur trousse d’urgence sur elles."
  ],
  "Blasen an den Füssen": [
   "Ampoules aux pieds",
   "Réagir tôt : si tu sens un endroit chaud qui frotte, mets tout de suite un pansement pour ampoules, avant que l’ampoule ne se forme. Ne pas percer une petite ampoule, la protéger avec un pansement pour ampoules. De bonnes chaussettes (pas en coton), des chaussures rodées, contrôler le laçage."
  ],
  "Zuerst lesen: die Regeln": [
   "À lire d’abord : les règles",
   "Ne jamais manger en se fiant seulement à cet almanach ou à une app. Images et descriptions aident à apprendre, mais ne remplacent pas un spécialiste.\n\n- Ne mange que ce que tu connais avec une certitude absolue – « probablement » ne suffit pas.\n- Enfants : rien de la nature à la bouche sans demander.\n- Toujours faire contrôler les champignons par un contrôle officiel des champignons.\n- Soupçon d’intoxication : tout de suite Tox Info Suisse, téléphone 145. En cas d’urgence médicale : 144.\n- Garder les parties de plantes, restes de champignons, épluchures et aussi les vomissures – les spécialistes peuvent y reconnaître l’espèce.\n\nMoveEye aide à apprendre : avec « 🌿 Identifier » dans le sac à dos numérique, MoveEye propose des espèces pour une photo. C’est une piste pour chercher, pas une autorisation de manger."
  ],
  "Bärlauch und seine giftigen Doppelgänger": [
   "L’ail des ours et ses sosies toxiques",
   "La confusion entre l’ail des ours et le colchique est un « classique » des intoxications.\n\n- Ail des ours : chaque feuille a une longue tige fine et sort seule du sol. Froissée, elle sent l’ail.\n- Muguet : deux à trois feuilles entourent une tige commune. Toxique (peut provoquer des troubles du rythme cardiaque).\n- Colchique : trois à quatre feuilles charnues sans tige entourent la tige comme chez une tulipe. Très toxique – selon la quantité, il peut être mortel pour un enfant.\n\nLe muguet et le colchique n’ont pas d’odeur. Mais le test de l’odeur seul ne suffit pas – il faut donc regarder chaque feuille une à une. Si une feuille ne sent pas l’ail : on la jette.\n\nAvec le colchique, les troubles n’apparaissent souvent que deux à six heures après le repas : brûlures dans la bouche, nausées, vomissements, diarrhée. Appeler alors tout de suite le 145."
  ],
  "Heidelbeere oder Tollkirsche?": [
   "Myrtille ou belladone ?",
   "Les myrtilles poussent sur des arbustes bas (jusqu’à environ 50 cm). La baie est mate, son jus tache fortement.\n\nLa belladone est une plante vivace qui atteint 1,5 m. Sa baie noire brille, mesure 10–15 mm et repose dans une étoile verte à cinq pointes. Elle est très toxique : une seule baie suffit à rendre malade un petit enfant.\n\nSi un enfant a mangé une baie inconnue : appeler Tox Info Suisse (145) et identifier la plante le plus exactement possible – prendre une branche ou une photo.\n\nIl existe encore d’autres baies sombres toxiques. Donc : ne manger que ce qu’un adulte connaît avec certitude – dans le doute, laisser."
  ],
  "Brennnessel": [
   "Ortie",
   "Tout enfant reconnaît l’ortie – elle pique. C’est pourquoi elle est une bonne plante pour commencer. Cuites ou blanchies, les feuilles ne piquent plus.\n\n- Reconnaître : tige droite et carrée, feuilles opposées, pointues et grossièrement dentées, de fins poils urticants partout.\n- Cueillir : les jeunes pousses tendres avec les feuilles du haut, tant que les tiges sont encore souples. Avec des gants.\n- Préparer : cuire comme des épinards, mettre dans une soupe ou faire une tisane avec les feuilles.\n- Ne pas cueillir au bord des chemins, le long des routes, sur les promenades à chiens ou dans les champs fertilisés. Bien laver (échinocoque du renard), de préférence cuire.\n- Les lamiers (orties blanches) se ressemblent, mais ne piquent pas. Ce qui ne pique pas n’est pas une ortie – dans le doute, laisser."
  ],
  "Löwenzahn und Sauerklee": [
   "Pissenlit et oxalis",
   "Pissenlit : les jeunes feuilles ont un goût légèrement amer et vont bien en salade – à cueillir de préférence avant la floraison. On le reconnaît à la rosette de feuilles profondément découpées, aux tiges creuses sans feuilles portant chacune une fleur jaune et au lait blanc. Trempées dans l’eau froide, les feuilles deviennent plus douces.\n\nOxalis des bois : petites feuilles semblables au trèfle, formées de trois folioles en cœur, au goût acidulé et frais. Il pousse dans les forêts ombragées. Il contient de l’acide oxalique – donc seulement quelques feuilles pour goûter, pas un plat entier.\n\n- Ne cueillir que ce que tu connais avec certitude, pas le long des routes ni sur les promenades à chiens.\n- Bien laver.\n- Dans le doute, ne pas manger. Intoxication : Tox Info Suisse 145."
  ],
  "Pilze: nur mit Kontrolle": [
   "Champignons : seulement avec contrôle",
   "Toujours faire contrôler les champignons cueillis soi-même par un contrôle officiel avant qu’ils n’aillent dans la poêle. Tu trouves les contrôles près de chez toi auprès de la VAPKO (vapko.ch).\n\n- Ne cueillir que les champignons que tu connais.\n- Les transporter aérés dans un panier ouvert.\n- Ne pas manger de champignons crus.\n\nLes amanites mortelles sont particulièrement dangereuses. L’amanite phalloïde a un chapeau vert clair à vert olive, des lames blanches, un anneau blanc sur le pied et en bas un bulbe dans une enveloppe membraneuse (volve). On la confond avec les champignons de Paris (agarics).\n\nLe piège : après le repas, il ne se passe rien pendant longtemps. Les troubles (vomissements et diarrhées violents) ne commencent le plus souvent qu’après 6 à 15 heures ; ensuite, cela semble aller mieux, pendant que le foie et les reins lâchent. Il faut donc agir tout de suite au moindre soupçon : appeler le 145, garder les restes de champignons et les épluchures – et toutes les personnes qui en ont mangé doivent aussi aller à l’hôpital, même si elles ne ressentent rien."
  ],
  "Wie viel Wasser braucht man?": [
   "De combien d’eau a-t-on besoin ?",
   "Environ 2–3 litres par personne et par jour pour boire, nettement plus par forte chaleur ou effort. En plus, de l’eau pour cuisiner et faire la vaisselle. Une urine foncée signifie : boire davantage."
  ],
  "Wasser aus Bach und See": [
   "Eau de ruisseau et de lac",
   "Même l’eau claire de montagne peut contenir des germes (vaches et gibier plus haut). Pour la rendre sûre :\n\n- Faire bouillir : porter l’eau à forte ébullition. En haute altitude, faire bouillir un peu plus longtemps.\n- Filtrer : un filtre à eau aux pores fins retient les bactéries et les parasites, mais le plus souvent pas les virus.\n- Pastilles (chlore ou dioxyde de chlore) : respecter le temps d’action indiqué sur l’emballage.\n\nL’eau trouble, la passer d’abord à travers un linge ou la laisser reposer pour que la saleté se dépose. Les sources valent en général mieux que les ruisseaux, les ruisseaux mieux que les mares stagnantes."
  ],
  "Wasser finden": [
   "Trouver de l’eau",
   "- Une végétation verte et grasse et les creux du terrain indiquent de l’eau.\n- Le soir, les oiseaux et les sentiers d’animaux mènent souvent à l’eau.\n- Fontaines dans les villages et sur les alpages : respecter « Eau non potable ».\n- Le matin : absorber la rosée de l’herbe avec un linge et l’essorer (la traiter quand même ensuite)."
  ],
  "Bevor du ein Feuer machst": [
   "Avant d’allumer un feu",
   "D’abord : y a-t-il une interdiction de faire du feu ? En cas de sécheresse, les cantons interdisent les feux en forêt et près des forêts – cela vaut aussi pour les places de grillade. Informations : site du canton, MétéoSuisse (danger d’incendie de forêt), panneaux sur place.\n\n- Seulement sur des foyers existants ou avec l’autorisation du propriétaire du terrain.\n- Au moins 10 m de distance avec les tentes, les arbres et l’herbe sèche.\n- Préparer de l’eau ou du sable pour éteindre.\n- Pas de feu par vent fort."
  ],
  "Ein Feuer aufbauen": [
   "Construire un feu",
   "Le feu a besoin de trois choses : du combustible, de la chaleur et de l’air.\n\n- Amadou : herbe sèche, écorce de bouleau, pommes de pin, ouate avec un peu de vaseline.\n- Petit bois : brindilles fines et sèches, de l’épaisseur d’une allumette à celle d’un doigt. Les branches mortes encore accrochées à l’arbre sont plus sèches que celles qui sont au sol.\n- Bois de chauffe : de la grosseur d’un bras, à ajouter seulement quand le petit bois brûle bien.\n\nEn pyramide (amadou au milieu, brindilles en biais par-dessus comme un tipi) – il prend vite. En pagode (bois empilés en croix comme une cabane en rondins), on obtient des braises régulières pour cuisiner. Dans le feu en étoile, de grosses branches sont disposées comme des rayons autour des braises et poussées au fur et à mesure : économique pour les longues soirées. Allumer du côté du vent."
  ],
  "Feuer richtig löschen": [
   "Bien éteindre un feu",
   "Verser de l’eau, remuer avec un bâton, encore de l’eau – jusqu’à ce que plus rien ne grésille et que tout soit froid (tenir la main au-dessus). Les braises peuvent couver des jours sous la cendre et se ranimer avec le vent. Ne jamais laisser un feu sans surveillance."
  ],
  "Feuer ohne Streichhölzer": [
   "Du feu sans allumettes",
   "- Pierre à feu (ferrocérium) : faire jaillir des étincelles sur un amadou très fin et sec. Fonctionne aussi mouillé.\n- Pile et paille de fer : tenir les pôles d’une pile de 9 volts contre de la paille de fer fine – elle rougit aussitôt.\n- Loupe ou verre de lunettes par fort soleil.\nExerce-toi à la maison avant d’en avoir besoin."
  ],
  "Norden finden mit der Sonne": [
   "Trouver le nord avec le soleil",
   "Vers midi (en Suisse, environ 13 h 30 en été et 12 h 30 en hiver), le soleil est au sud. Le matin, il est à l’est, le soir à l’ouest.\n\nAvec une montre à aiguilles : pointer l’aiguille des heures vers le soleil. Le milieu entre l’aiguille des heures et le 1 (heure d’été) ou le 12 (heure d’hiver) indique le sud.\n\nAvec un bâton : planter un bâton verticalement dans le sol et marquer la pointe de son ombre avec une pierre. Après environ 20 minutes, marquer la nouvelle pointe de l’ombre. La ligne de la première à la deuxième pierre va d’ouest en est."
  ],
  "Norden finden in der Nacht": [
   "Trouver le nord la nuit",
   "Chercher la Grande Ourse (sept étoiles brillantes en forme de casserole). Prolonger cinq fois la distance entre les deux étoiles arrière de la « caisse » – là se trouve l’étoile Polaire, une étoile pas particulièrement brillante. Elle est presque exactement au nord et ne bouge pas de toute la nuit."
  ],
  "Karte und Handy": [
   "Carte et téléphone",
   "- Télécharge d’avance la carte de la région (p. ex. l’app swisstopo – elle montre aussi les chemins de randonnée et fonctionne hors ligne).\n- Retiens des repères marquants : sommets, lacs, clochers, routes.\n- Un papier avec les numéros d’urgence et l’adresse du camping a sa place dans le sac à dos – au cas où la batterie est vide.\n- Perdu ? S’arrêter, réfléchir, retourner au dernier point connu. Dans le brouillard, ne pas continuer vers l’inconnu."
  ],
  "Kompass: Karte einnorden und Marschzahl": [
   "Boussole : orienter la carte et azimut",
   "Avec une carte et une boussole, tu trouves la direction même sans téléphone et sans soleil. Le plus simple est une boussole à plaquette (plaque transparente avec cadran tournant).\n\nOrienter la carte – la poser de façon qu’elle corresponde au paysage :\n\n- Poser la boussole à plat sur la carte, le long bord le long d’une ligne verticale du quadrillage.\n- Tourner ensemble carte et boussole jusqu’à ce que l’aiguille rouge, parallèle à ces lignes, indique le bord supérieur de la carte (le nord).\n- Maintenant, chaque chemin de la carte va dans la même direction que dehors.\n\nAzimut – prendre une direction sur la carte et la suivre :\n\n- Poser le bord de la plaquette sur la carte de façon qu’il aille de ta position au but ; la flèche de direction indique le but.\n- Tourner le cadran jusqu’à ce que ses lignes nord soient parallèles au quadrillage et que le N indique le bord supérieur de la carte. Lire le nombre de degrés sur le cadran : c’est l’azimut.\n- Tenir la boussole à plat devant le ventre et tourner sur toi-même jusqu’à ce que l’aiguille rouge soit exactement dans la flèche nord du cadran. La flèche de direction montre maintenant la direction de marche.\n- Viser un point bien visible dans cette direction (arbre, rocher), y aller, viser de nouveau.\n\nDéclinaison : l’aiguille indique le nord magnétique, pas exactement le nord de la carte. En Suisse, cela fait actuellement environ 3° vers l’est – le plus souvent négligeable en randonnée (sur 1 km, environ 50 m). Le téléphone, un couteau, du métal et les lignes électriques dévient l’aiguille : garder ses distances."
  ],
  "Wanderzeit rechnen": [
   "Calculer le temps de marche",
   "Règle de Suisse Rando :\n\n- 4 km de chemin : 1 heure.\n- En plus, par 400 m de montée : 1 heure.\n- En plus, par 800 m de descente : 1 heure.\n\nAdditionner les trois temps. Exemple : 10 km, 600 m de montée, 400 m de descente : 2 h 30 + 1 h 30 + 30 min = 4 h 30.\n\nC’est du temps de marche pur, sans pauses. Avec des enfants, un sac lourd, dans la neige ou hors sentier, compter nettement plus. Un groupe avance au rythme de la personne la plus lente.\n\nLes panneaux jaunes calculent plus précisément, selon une formule de la Confédération (4,2 km par heure sur terrain plat, plus selon la pente montante et descendante). MoveEye calcule le temps de marche des randonnées sur la carte avec le même genre de formule. Compare ton temps avec celui indiqué après quelques panneaux – tu sauras alors si tu es plus rapide ou plus lent.\n\nHeure de demi-tour : fixe avant le départ l’heure à laquelle tu fais demi-tour au plus tard, pour être de retour avant la nuit."
  ],
  "Den Zeltplatz wählen": [
   "Choisir l’emplacement de la tente",
   "- Un peu surélevé, pas dans un creux (l’air froid et l’eau s’y accumulent).\n- Pas sous des branches mortes ni sous de grands arbres isolés.\n- Loin des lits de ruisseaux – après un orage, un ruisseau peut gonfler en quelques minutes.\n- Entrée à l’abri du vent, tente le côté étroit face au vent.\n- Le camping sauvage est réglé différemment d’un canton à l’autre, interdit dans les réserves naturelles et les zones de tranquillité pour la faune. Au-dessus de la limite des forêts, souvent toléré pour une nuit – se renseigner avant."
  ],
  "Hochwasser und Steinschlag beim Zeltplatz": [
   "Crues et chutes de pierres au campement",
   "Le plus bel endroit au bord du ruisseau est souvent le plus dangereux. Un orage plus haut dans la vallée peut faire gonfler un ruisseau en quelques minutes – même s’il ne pleut pas du tout près de la tente.\n\n- Ne jamais camper dans un lit de ruisseau, sur des bancs de gravier ou juste au-dessus de l’eau. Plutôt nettement plus haut que le ruisseau, avec une voie de fuite vers le haut.\n- Du bois flotté, de l’herbe dans les buissons et des surfaces de gravier nues montrent jusqu’où l’eau est déjà montée.\n- Éviter les cônes de déjection : les éboulis en éventail au pied d’un ruisseau latéral raide. Lors de fortes pluies, des laves torrentielles y descendent – boue et pierres, presque sans avertissement.\n- Signes d’alerte : l’eau devient soudain trouble ou brune, monte, charrie du bois ; un bruissement ou grondement en amont. Alors s’éloigner tout de suite du ruisseau, monter sur le côté de la pente – ne pas fuir le long du ruisseau.\n- Ne pas camper sous des parois rocheuses, dans des couloirs ou au pied d’éboulis : les pierres tombent surtout par pluie, dégel et gel. Des pierres fraîches et claires sans lichens et des impacts dans le sol montrent qu’ici, des pierres tombent.\n- Pas sous des arbres morts ou des branches sèches – le vent et l’humidité les cassent.\n- Avant la nuit, consulter la météo et les alertes d’orages et d’intempéries."
  ],
  "Notunterkunft: Blache oder Tarp spannen": [
   "Abri de fortune : tendre une bâche ou un tarp",
   "Une bâche (tarp) avec des œillets et quelques cordelettes donne vite un abri contre la pluie, le vent et le soleil – comme abri de fortune ou comme auvent.\n\n- En A (toit) : tendre une corde bien serrée entre deux arbres, à peu près à hauteur des hanches. Poser la bâche au milieu par-dessus, tirer les deux côtés en biais vers le bas et les fixer avec des sardines ou des pierres. Protège bien de la pluie ; on laisse de préférence le vent frapper un des petits côtés.\n- Appentis (lean-to) : un bord en haut sur la corde ou sur deux bâtons, l’autre bord bas au sol. Le côté bas est face au vent, le côté ouvert à l’opposé – on y est assis à l’abri.\n- Haubaner les coins avec des nœuds tendeurs (voir le chapitre « Nœuds »), pour pouvoir retendre – le tissu mouillé se détend.\n- Tendre assez en pente pour que la pluie s’écoule et qu’il ne se forme pas de poches d’eau.\n- Isoler du sol : matelas isolant, sac à dos, branches sèches ou feuilles. Le sol refroidit plus que l’air.\n- Pas dans un creux ni sous des branches sèches (voir « Choisir l’emplacement de la tente »).\n\nExerce-toi une fois à la maison – avec le vent et la pluie, tout va plus lentement."
  ],
  "Toilette und Abfall draussen": [
   "Toilettes et déchets dehors",
   "Qui passe la nuit dehors remporte tout – même ce qu’on n’aime pas porter.\n\n- Faire ses besoins à au moins 60–70 m (environ 70 grands pas) des ruisseaux, lacs, sources, chemins et du campement.\n- Creuser un trou de 15–20 cm de profondeur avec une petite pelle. Ensuite reboucher avec la terre retirée.\n- Ne pas laisser le papier toilette et ne pas le brûler (danger d’incendie) : le remporter dans un petit sachet étanche. Toujours remporter lingettes, serviettes et tampons.\n- Là où l’on ne peut pas creuser (rocher, neige, sol gelé) : tout remporter dans un sachet.\n- Faire la vaisselle et se brosser les dents aussi loin de l’eau, avec peu de savon ; répandre l’eau de vaisselle, ne pas la verser dans le ruisseau.\n- Déchets : tout remporter, même les restes de nourriture, les pelures d’orange et les mégots – ils se décomposent lentement et attirent les animaux.\n- S’il y a des toilettes (camping, cabane, parking) : les utiliser."
  ],
  "Essen und Tiere": [
   "Nourriture et animaux",
   "Renards, martres, blaireaux, corneilles et sangliers trouvent toute nourriture.\n\n- Ne jamais laisser nourriture ni déchets dans la tente, mais dans la voiture ou bien fermés et suspendus en hauteur.\n- Ranger les déchets chaque soir.\n- Ne jamais nourrir les animaux – ils perdent leur méfiance et deviennent un problème.\n- Les martres aiment ronger les câbles sous le capot : un produit odorant ou une protection anti-martres aide, MoveEye les signale la nuit."
  ],
  "Wolf, Bär, Luchs": [
   "Loup, ours, lynx",
   "Le loup est de retour dans de nombreuses régions de Suisse, des ours venus d’Italie traversent parfois les Grisons, le lynx vit dans le Jura et dans les Alpes. Pour l’être humain, ils sont très rarement dangereux.\n\n- Rencontre avec un loup : s’arrêter, se faire remarquer (parler fort, se faire grand), se retirer lentement. Ne pas courir, ne pas nourrir. Chiens en laisse.\n- Rencontre avec un ours : parler calmement, reculer lentement, laisser de la distance, ne jamais se trouver entre une ourse et ses petits. Ne pas s’enfuir en courant, ne pas grimper aux arbres.\n- Signaler les observations : surveillance de la faune du canton."
  ],
  "Herdenschutzhunde und Kühe": [
   "Chiens de protection et vaches",
   "Sur les alpages, des chiens de protection gardent les moutons. Rester calme, garder ses distances, contourner le troupeau, ne pas aller vers le chien, pousser le vélo.\n\nLes vaches allaitantes défendent leurs veaux. Ne pas passer entre une vache et son veau, chien en laisse courte – si la vache attaque, lâcher le chien. Passer lentement et calmement, à distance."
  ],
  "Im Schnee übernachten": [
   "Dormir dans la neige",
   "Une nuit d’hiver sous tente est magnifique – si le sac de couchage et le matelas sont adaptés au froid.\n\n- Sac de couchage : l’étiquette indique des températures selon la norme (EN 13537 ou ISO 23537). La valeur déterminante est la température de confort (« Comfort ») : jusqu’à cette température, on dort assez au chaud. La limite (« Limit ») signifie : recroquevillé et en ayant froid. La valeur extrême ne sert plus qu’à survivre. Choisis une température de confort de quelques degrés inférieure à la température nocturne attendue.\n- Matelas : la valeur R dit à quel point il isole du sol – plus elle est haute, plus c’est chaud. Sur la neige, il faut une valeur R élevée (environ 4 à 5 ou plus). Deux matelas l’un sur l’autre : les valeurs R s’additionnent.\n- Condensation : la respiration et le corps dégagent beaucoup d’humidité la nuit. Laisser les aérations ouvertes, ne pas respirer à l’intérieur du sac de couchage, secouer le givre de l’intérieur de la tente le matin avant qu’il ne fonde. Faire sécher le sac de couchage pendant la journée.\n- Bouteille chaude : une bouteille bien fermée remplie d’eau chaude, glissée dans une chaussette, réchauffe le sac de couchage – et le matin, l’eau n’est pas gelée.\n- Prendre les chaussures dans un sac sous la tente, garder la cartouche de gaz au chaud pendant la nuit – le gaz brûle mal par grand froid.\n- Le soir, manger et boire chaud, bouger un peu avant de se coucher, des vêtements secs et un bonnet pour la nuit.\n- Tasser la place, construire un mur de neige comme pare-vent, remplacer les sardines par des ancres à neige ou des petits sacs enterrés. Jamais dans une pente à avalanches ou en dessous (voir « Avalanches »)."
  ],
  "Lawinen": [
   "Avalanches",
   "En dehors des pistes et des chemins balisés, les avalanches sont le plus grand danger en hiver.\n\n- Avant chaque sortie, lire le bulletin d’avalanches du SLF – sur slf.ch ou dans l’app « White Risk » (SLF et Suva). Il paraît chaque jour le soir, en hiver avec une mise à jour le matin.\n- Cinq degrés de danger : 1 faible, 2 limité, 3 marqué, 4 fort, 5 très fort. Le degré 3 « marqué » est déjà critique : il est en vigueur environ la moitié des jours d’hiver, et environ trois victimes d’avalanche sur dix meurent à ce degré.\n- Sans formation avalanches : rester sur les pistes ouvertes, les chemins de randonnée hivernale et les itinéraires de raquettes balisés et respecter les fermetures. Là aussi, ne pas faire de pause ni camper sous des pentes raides.\n- Les pentes raides à partir d’environ 30° sont particulièrement dangereuses – les pentes au-dessus de toi comptent aussi.\n- Signaux d’alarme : avalanches récentes, bruits de « woumf », fissures dans le manteau neigeux, beaucoup de neige fraîche ou de vent fort ces derniers jours, réchauffement rapide et fort.\n- Qui va hors des pistes : chacun avec DVA (détecteur de victimes d’avalanche), pelle et sonde – et de l’entraînement. Sans entraînement, l’équipement ne sert pas à grand-chose. Le CAS et les écoles de montagne proposent des cours.\n\nAccident d’avalanche : alerter tout de suite la Rega 1414 (en Valais 144) ou le 112, puis chercher tout de suite soi-même – les premières minutes comptent."
  ],
  "Kälte-Biwak und Schneeloch (nur im Notfall)": [
   "Bivouac au froid et trou à neige (seulement en cas d’urgence)",
   "Si tu ne peux plus avancer à cause du temps, de l’obscurité ou d’une blessure, un endroit abrité est plus important que chaque pas dans la mauvaise direction.\n\n- D’abord alerter (144 / Rega 1414 / 112), tant que la batterie tient. Ensuite économiser la batterie, porter le téléphone au chaud contre le corps.\n- À l’abri du vent : derrière un bloc de rocher, dans la forêt, dans un creux sous le vent – mais jamais dans une pente à avalanches ou en dessous.\n- S’isoler du dessous est le plus important : s’asseoir sur le sac à dos, le matelas ou des branches, jamais directement sur la neige.\n- Mettre tout ce que tu as, bonnet et capuche, couverture de survie autour du corps, se serrer les uns contre les autres.\n- Un trou à neige dans de la neige profonde protège du vent. Garder le trou petit, l’entrée plus basse que la place assise, percer un trou d’aération dans le toit avec un bâton et le garder ouvert. Creuser mouille et fatigue – un vrai igloo creusé demande de l’entraînement, une pelle et beaucoup de temps.\n- Pas d’alcool – il ne réchauffe qu’en apparence.\n\nOn peut s’y exercer dans un cours (CAS, écoles de montagne) – en cas d’urgence, il n’y a pas de temps pour apprendre."
  ],
  "Spuren lesen": [
   "Lire les traces",
   "C’est dans la neige, le sable humide, la boue au bord des chemins et sur les rives qu’on voit le mieux les traces. Le matin, à la lumière rasante, les empreintes sont les plus nettes.\n\n- Pose quelque chose à côté pour comparer (couteau de poche, pièce de monnaie) et photographie d’en haut.\n- Mesure la longueur et la largeur d’une empreinte et la distance entre les pas.\n- Regarde toute la piste, pas seulement une empreinte : comment les empreintes sont-elles disposées ?\n- Compte les doigts : quatre (chien, renard, chat, lièvre) ou cinq (blaireau, martre) ?\n\nQu’a vu ma caméra ? MoveEye enregistre les animaux la nuit – compare la trace du matin avec les enregistrements."
  ],
  "Fuchs, Hund oder Wolf?": [
   "Renard, chien ou loup ?",
   "Tous trois laissent quatre coussinets de doigts avec des griffes et un coussinet plantaire bien visible – et ils sont difficiles à distinguer.\n\nRenard : l’empreinte mesure 5–6 cm et est plus allongée que chez le chien ; les deux coussinets du milieu sont entièrement devant les latéraux. Au trot tranquille, le renard « file droit » : il pose les pattes arrière exactement dans les empreintes des pattes avant, la piste ressemble à un collier de perles.\n\nChien : de taille très variable selon la race, l’empreinte est moins allongée.\n\nLoup : 6–11 cm de long.\n\nUne seule empreinte ne suffit jamais pour identifier. Qui croit avoir trouvé une trace de loup la photographie avec une échelle et s’adresse à la surveillance de la faune du canton."
  ],
  "Dachs und Marder": [
   "Blaireau et martre",
   "Blaireau : cinq doigts presque alignés, devant eux les empreintes des fortes griffes de fouisseur. 5–10 cm de long ; le talon ne se voit pas. Dans la piste, les empreintes pointent légèrement vers l’intérieur.\n\nMartre : cinq doigts, 3–7 cm de long. Comme les martres se déplacent par bonds, leurs empreintes sont souvent par paires côte à côte (saut par paires)."
  ],
  "Reh und Wildschwein": [
   "Chevreuil et sanglier",
   "Chevreuil : deux onglons à peu près parallèles, le plus souvent de moins de 5 cm. En marchant calmement, le sabot arrière se pose dans l’empreinte du sabot avant ; en fuite, les pattes arrière arrivent devant les pattes avant.\n\nSanglier : derrière les deux onglons s’impriment deux doigts plus petits, les « gardes »."
  ],
  "Hase": [
   "Lièvre",
   "La piste est caractéristique : les pattes arrière, beaucoup plus longues, se posent par paires devant les pattes avant plus courtes. Les empreintes forment un Y, et la piste va dans la direction des deux longues empreintes.\n\nEn dessous d’environ 800 m, c’est le plus souvent un lièvre brun, au-dessus d’environ 1500 m le plus souvent un lièvre variable."
  ],
  "Spannknoten für Zeltleinen": [
   "Nœud tendeur pour les cordes de tente",
   "Avec le nœud tendeur, on peut retendre une corde de tente : il se fait coulisser à la main et se bloque dès que la corde est en traction.\n\nPasser la corde autour de la sardine. Avec l’extrémité libre, faire deux tours autour de la corde tendue, à l’intérieur de la boucle. Puis, à côté à l’extérieur – côté tente – une demi-clé dans le même sens de rotation : encore une fois autour de la corde et passer l’extrémité entre la corde tendue et sa propre corde. Serrer.\n\nSur une corde lisse ou raide, ce nœud peut glisser – faire alors un tour de plus et contrôler après avoir tendu.\n\nIl existe plusieurs variantes semblables ; le dessin montre la variante répandue chez les scouts (en anglais « taut-line hitch », n° 1855 dans le livre des nœuds d’Ashley)."
  ],
  "Palstek": [
   "Nœud de chaise",
   "Une boucle fixe qui ne se serre pas et se défait facilement.\n\nPhrase pour s’en souvenir : « Le serpent sort de l’étang, fait le tour de l’arbre et retourne dans l’étang. » Étang = petite boucle dans la corde, serpent = extrémité libre, arbre = la corde fixe.\n\nImportant : l’étang doit être placé de sorte que le bout qui continue vers la grande boucle passe par-dessus la corde fixe – sinon il n’y a pas de nœud.\n\nLe nœud de chaise peut se desserrer s’il n’est pas en traction. Pour assurer des personnes, il ne suffit pas à lui seul."
  ],
  "Mastwurf": [
   "Nœud de cabestan",
   "Pour s’amarrer à un poteau rond ou à une branche. Avec l’extrémité de la corde : un tour autour du poteau, croiser en biais par-dessus le premier tour, encore un tour et passer l’extrémité sous la diagonale.\n\nVite fait, mais pas très sûr : avec une traction changeante et sur des poteaux anguleux, il peut glisser ou se défaire. Pour ce qui est important, l’assurer par deux demi-clés autour de la corde fixe."
  ],
  "Achterknoten": [
   "Nœud en huit",
   "Le nœud d’arrêt pour le bout de la corde : il empêche une corde de glisser à travers un œillet. Il se serre moins qu’un nœud simple et se défait le plus souvent plus facilement.\n\nFormer une boucle, faire passer l’extrémité libre une fois complètement autour de la corde fixe et la passer par devant dans la boucle. Terminé, il ressemble à un 8."
  ],
  "Kreuzknoten": [
   "Nœud plat",
   "Un nœud pour attacher et ficeler : bandage, foulard triangulaire, paquet, lacets. Deux demi-nœuds l’un sur l’autre, le deuxième dans l’autre sens : « gauche sur droite, puis droite sur gauche ». Bien fait, il est plat, et les extrémités libres sont parallèles aux brins fixes.\n\nAttention : le nœud plat n’est pas un nœud sûr pour relier deux cordes. Avec des cordes de diamètres différents, il a tendance à basculer, et il peut se défaire – ne jamais s’y suspendre ni assurer quelque chose de lourd.\n\nS’il a l’air rond et que les extrémités partent de travers, c’est un « nœud de vache » (les deux demi-nœuds dans le même sens) : il peut glisser sous la charge. Le défaire et le refaire."
  ],
  "Prusik": [
   "Prusik",
   "Un nœud autobloquant : un anneau de cordelette fine est enroulé autour d’une corde plus grosse. En traction il bloque, relâché il coulisse. Pratique pour tendre une bâche sur une corde de faîte ou pour suspendre quelque chose à une corde.\n\nPasser l’anneau autour de la corde en tête d’alouette, puis encore une fois autour et à nouveau à travers sa propre boucle – deux tours. Un troisième donne plus de tenue. La cordelette doit être nettement plus fine que la corde (pour une corde de 10 mm, par exemple 4 à 6 mm), sinon le nœud ne tient pas.\n\nGrimper et assurer des personnes s’apprend dans un cours – pas dans un almanach."
  ],
  "Zimmermannsschlag": [
   "Nœud de bois",
   "Pour tirer et traîner des troncs et des branches. Il se serre sous la charge et se défait presque tout seul sans charge – il ne tient donc que tant qu’il y a de la traction.\n\nPasser la corde une fois autour du tronc, faire passer l’extrémité libre autour de la corde fixe, puis l’enrouler au moins trois fois autour d’elle-même."
  ],
  "Fuhrmannsknoten (Trucker-Knoten)": [
   "Nœud de camionneur",
   "Un palan en corde, pour tendre une corde bien fort ou arrimer une charge.\n\n- Fixer la corde au premier point.\n- Faire une boucle fixe dans la corde – par exemple un nœud en huit sur la corde doublée. Après une forte traction, elle peut être bloquée.\n- Passer l’extrémité libre autour du deuxième point d’attache (œillet, crochet) et la ramener à travers la boucle.\n- Tirer sur l’extrémité : en théorie, le palan économise deux tiers de la force ; à cause du frottement, le gain est nettement plus petit.\n- Garder la traction et assurer par deux demi-clés autour de la corde tendue : chaque fois autour de la corde et à travers la boucle ainsi formée.\n\nPas pour des ponts de corde ni pour rien à quoi des personnes sont suspendues : le frottement dans la boucle peut abîmer la corde. Pour les chargements sur des véhicules, utiliser des sangles d’arrimage contrôlées."
  ],
  "Was ins Taschenmesser gehört": [
   "Ce qu’il faut dans un couteau de poche",
   "Lame, scie, ciseaux, ouvre-boîte, alène, pince à épiler. Un couteau de poche avec scie remplace dehors beaucoup d’outils. Toujours mener le couteau en s’éloignant du corps et le refermer après usage."
  ],
  "Das Sommerdreieck": [
   "Le triangle d’été",
   "En été, le soir, un grand triangle de trois étoiles brillantes se trouve haut au sud : Véga (Lyre), Deneb (Cygne) et Altaïr (Aigle). Par ciel sombre, la Voie lactée traverse exactement ce triangle."
  ],
  "Kassiopeia und der Grosse Wagen": [
   "Cassiopée et la Grande Ourse",
   "Cassiopée ressemble à un grand W et se trouve de l’autre côté de l’étoile Polaire par rapport à la Grande Ourse. Quand l’une est basse, l’autre est haute – à elles deux, on trouve toujours l’étoile Polaire."
  ],
  "Sternschnuppen": [
   "Étoiles filantes",
   "C’est à la mi-août (Perséides) et à la mi-décembre (Géminides) qu’il y a le plus d’étoiles filantes – par nuit sombre, jusqu’à une par minute. De préférence après minuit, couché, sans lampe. Les yeux ont besoin d’environ 20 minutes pour s’habituer à l’obscurité – la lumière rouge les dérange le moins."
  ],
  "Die Internationale Raumstation sehen": [
   "Voir la Station spatiale internationale",
   "L’ISS ressemble à une étoile très brillante qui traverse le ciel en quelques minutes sans clignoter. On ne la voit qu’au crépuscule, quand elle est encore éclairée par le soleil. Les horaires sont indiqués par des apps et les sites des agences spatiales."
  ],
  "Mond: zunehmend oder abnehmend?": [
   "Lune : croissante ou décroissante ?",
   "D’une nouvelle lune à la suivante, il faut environ 29,5 jours.\n\n- Croissante : le côté droit est éclairé. Elle est dans le ciel le soir ; le fin croissant se couche déjà tôt dans la soirée.\n- Pleine lune : elle se lève au coucher du soleil et brille toute la nuit – assez claire pour marcher sans lampe, mais mauvaise pour les étoiles.\n- Décroissante : le côté gauche est éclairé. Elle ne se lève qu’après minuit et est encore dans le ciel le matin.\n- Nouvelle lune : invisible – les nuits les plus sombres, idéales pour la Voie lactée.\n\nMoyen mnémotechnique : la lune « ment ». Si elle ressemble à un C, elle ne croît pas, elle décroît. Si l’on peut en faire un D avec un trait, elle croît.\n\nOù en est la lune cette nuit, « Cette nuit » le montre en haut du chapitre."
  ],
  "Planeten am Nachthimmel": [
   "Les planètes dans le ciel nocturne",
   "Les planètes ressemblent à des étoiles brillantes, mais elles ne scintillent presque pas – leur lumière est calme. Elles avancent lentement à travers les constellations du zodiaque, à peu près sur le même chemin que le soleil et la lune.\n\n- Vénus : après la lune, la lumière la plus brillante du ciel nocturne. Elle n’est jamais loin du soleil : soit après le coucher du soleil à l’ouest (« étoile du berger » du soir), soit avant le lever du soleil à l’est (« étoile du matin ») – jamais au milieu de la nuit.\n- Jupiter : très brillant, blanc-jaunâtre, souvent visible toute la nuit. Avec des jumelles bien appuyées, on voit à côté jusqu’à quatre petits points : ses grandes lunes.\n- Saturne : calme et jaunâtre, moins brillant que Jupiter. Pour les anneaux, il faut un petit télescope.\n- Mars : nettement rougeâtre. Tous les deux ans et quelque, il est proche de la Terre et alors très brillant ; entre-temps, il passe inaperçu.\n- Mercure : est si proche du soleil qu’on ne le voit que rarement, bas dans le crépuscule.\n\nQuelles planètes se trouvent où et quand change de mois en mois – une app de carte du ciel ou un calendrier astronomique l’indique."
  ],
  "Der Drache vom Pilatus": [
   "Le dragon du Pilate",
   "On raconte qu’autrefois des dragons habitaient dans les grottes du Pilate. Un tonnelier de Lucerne qui cherchait du bois en automne tomba dans une gorge et atterrit au milieu de deux dragons. Ils ne lui firent rien – tout l’hiver, il vécut avec eux et lécha, comme eux, l’eau salée sur les rochers.\n\nAu printemps, les dragons déployèrent leurs ailes et s’envolèrent. Le tonnelier s’agrippa à la queue du dernier et fut emporté hors de la gorge. Chez lui, il raconta tout, mais mourut peu après. De son manteau, dit-on, on fit faire un vêtement liturgique pour l’église.\n\nPlus tard, un paysan trouva une « pierre de dragon » qui serait tombée du ciel – elle se trouve aujourd’hui au Musée d’histoire naturelle de Lucerne. (Raconté d’après une vieille légende de Suisse centrale.)"
  ],
  "Die Teufelsbrücke": [
   "Le pont du Diable",
   "Dans les gorges des Schöllenen près d’Andermatt, les Uranais voulaient construire un pont sur la Reuss sauvage – mais chaque pont s’effondrait. Le diable apparut alors et promit un pont qui tiendrait. Son prix : l’âme du premier qui le traverserait.\n\nLes Uranais acceptèrent. Quand le pont fut terminé, ils envoyèrent un bouc en premier. Le diable devint furieux, saisit une pierre haute comme une maison et voulut fracasser le pont. Mais une vieille femme grava une croix dans la pierre, et le diable ne put plus la tenir – elle tomba dans la vallée.\n\nLa « pierre du Diable » se trouve encore aujourd’hui près de Göschenen. (Raconté d’après la légende uranaise.)"
  ],
  "Das Vrenelisgärtli": [
   "Le petit jardin de Vreneli",
   "Tout en haut du Glärnisch, dans le canton de Glaris, se trouve un petit névé qui ne fond pas même en été. Les Glaronais l’appellent le « Vrenelisgärtli », le petit jardin de Vreneli.\n\nOn raconte qu’une fille nommée Vreneli s’était mis en tête d’aménager un jardin tout en haut de la montagne – plus haut que tous les autres jardins du pays. Personne ne put l’en dissuader. Elle prit des graines et une houe, une grande feuille de chou en guise de parapluie, et monta.\n\nEn haut, il se mit à neiger, de plus en plus fort, jour et nuit. Vreneli ne redescendit plus dans la vallée. La neige recouvrit son jardin, et il est là-haut encore aujourd’hui. Qui lève les yeux par temps clair voit briller le petit jardin blanc. (Raconté d’après la légende glaronaise.)"
  ],
  "Die Härdmandli": [
   "Les Härdmandli",
   "Dans les vallées de l’Oberland bernois, raconte-t-on, de petites gens vivaient autrefois dans les rochers : les Härdmandli. Ils étaient à peine plus grands qu’un enfant, avaient de longues barbes et portaient des manteaux jusqu’au sol.\n\nLa nuit, ils venaient en secret chez les paysans. Ils aidaient à faire les foins, trayaient les vaches, ramenaient les chèvres égarées et rangeaient tout jusqu’au matin. Pour les remercier, les gens leur posaient le soir un petit bol de lait devant la porte.\n\nIl n’y avait qu’une chose qu’ils n’aimaient pas : qu’on les observe. Un petit berger curieux voulait savoir pourquoi leurs manteaux étaient si longs. Le soir, il répandit de la cendre sur le chemin. Le matin, il y vit de petites empreintes comme des pattes d’oie – et éclata de rire. Les Härdmandli l’entendirent.\n\nDepuis, ils ne sont plus jamais revenus. Qui passe aujourd’hui le long d’une paroi rocheuse par un soir tranquille entend peut-être encore un léger froissement. (Raconté d’après des légendes de l’Oberland bernois.)"
  ],
  "Die Blüemlisalp": [
   "La Blüemlisalp",
   "Là où brillent aujourd’hui les glaciers de la Blüemlisalp au-dessus de la vallée de la Kander, il y aurait eu autrefois un alpage à l’herbe la plus grasse de tout le pays. Le vacher de là-haut devint riche – et arrogant.\n\nIl pava le chemin jusqu’à son chalet de grandes meules de fromage, pour que sa bien-aimée n’ait pas les pieds sales. Mais à sa vieille mère, qui vivait pauvre dans la vallée et lui demandait un peu de lait, il ne donna que du lait aigre avec du sable dedans.\n\nAlors un orage éclata, comme on n’en avait jamais vu. Il neigea et neigea, la glace recouvrit le bel alpage – et elle ne fondit plus jamais. Les prés fleuris devinrent des glaciers.\n\nC’est ainsi que les gens s’expliquaient autrefois pourquoi là-haut, où le nom parle de fleurs (« Blüemli »), se trouve aujourd’hui la glace éternelle. (Raconté d’après la légende de l’Oberland bernois.)"
  ],
  "Warum Füchse in der Nacht bellen": [
   "Pourquoi les renards aboient la nuit",
   "Qui campe en lisière de forêt entend parfois la nuit un aboiement rauque, presque un cri. Ce sont des renards. En hiver, à la saison des amours, ils s’appellent sur de longues distances. En été, on entend les petits qui jouent devant le terrier et communiquent par de brefs cris.\n\nLes renards sont curieux et s’approchent des tentes quand ça sent la nourriture – MoveEye les voit alors comme une petite silhouette chaude dans l’image thermique. Ils ne sont pas dangereux ; tout au plus volent-ils des chaussures ou la saucisse sur la table."
  ],
  "Glühwürmchen": [
   "Les vers luisants",
   "Les chaudes nuits de juin, de petites lumières vertes brillent en lisière de forêt et dans les jardins : des vers luisants. Ce sont des coléoptères ; les femelles brillent posées dans l’herbe, les mâles volent au-dessus en les cherchant. La lumière naît sans chaleur – presque sans perte d’énergie.\n\nLa lumière artificielle les empêche de trouver leurs partenaires. Donc : quand vous voyez des vers luisants, éteignez les lampes et regardez simplement."
  ]
 },
 "w": {
  "Die wichtigsten Nummern.": "Les numéros les plus importants.",
  "Sanität": "Ambulance",
  "Euro-Notruf": "Urgence européenne",
  "Polizei": "Police",
  "Feuerwehr": "Pompiers",
  "Tox Info (Gift)": "Tox Info (poison)",
  "Alpines Notsignal: Pfiff, Lichtblitz oder Ruf.": "Signal de détresse alpin : sifflet, éclair de lumière ou appel.",
  "Notsignal: 6 Zeichen pro Minute": "Détresse : 6 signaux par minute",
  "1 Minute": "1 minute",
  "1 Minute Pause, wiederholen": "1 minute de pause, répéter",
  "Antwort: 3 Zeichen pro Minute": "Réponse : 3 signaux par minute",
  "= «Verstanden»": "= « Compris »",
  "Zeichen für den Helikopter: ruhig stehen bleiben, nicht winken.": "Signes pour l’hélicoptère : rester immobile, ne pas faire de signes de la main.",
  "Y = Ja, Hilfe!": "Y = Oui, à l’aide !",
  "N = Nein": "N = Non",
  "1. Den Arm, der dir zugewandt ist, rechtwinklig abspreizen (Blick von oben).": "1. Écarter à angle droit le bras qui est de ton côté (vue de dessus).",
  "naher Arm:": "bras proche :",
  "rechtwinklig abspreizen": "écarter à angle droit",
  "(du kniest auf dieser Seite)": "(tu es à genoux de ce côté)",
  "2. Den anderen Arm auf die Brust legen, die Beine gestreckt nebeneinander.": "2. Poser l’autre bras sur la poitrine, les jambes tendues l’une à côté de l’autre.",
  "anderer Arm auf die Brust": "autre bras sur la poitrine",
  "Beine gestreckt": "jambes tendues",
  "nebeneinander": "côte à côte",
  "3. An Schulter und Hüfte fassen und die Person zu dir drehen.": "3. Saisir l’épaule et la hanche et tourner la personne vers toi.",
  "an Schulter und Hüfte": "par l’épaule et la hanche",
  "zu dir drehen": "tourner vers toi",
  "4. Oberen Arm und oberes Bein anwinkeln, Kopf leicht nach hinten, Mund nach unten.": "4. Plier le bras et la jambe du dessus, tête légèrement en arrière, bouche vers le bas.",
  "oberer Arm und oberes Bein angewinkelt": "bras et jambe du dessus pliés",
  "Kopf nach hinten, Mund nach unten": "tête en arrière, bouche vers le bas",
  "Starke Blutung: drücken, hochhalten, Hilfe rufen.": "Forte hémorragie : appuyer, surélever, appeler à l’aide.",
  "fest auf": "appuyer fort",
  "die Wunde": "sur la plaie",
  "drücken": "",
  "wenn es": "si",
  "geht:": "possible :",
  "hochhalten": "surélever",
  "Druck-": "panse-",
  "verband,": "ment compressif,",
  "144 anrufen": "appeler le 144",
  "Verbrennung: kühlen – und was nicht auf die Wunde gehört.": "Brûlure : refroidir – et ce qui ne va pas sur la plaie.",
  "nur die verletzte": "seulement l’endroit",
  "Stelle": "blessé",
  "mind. 10 Min.": "au moins 10 min",
  "handwarmes,": "eau tiède,",
  "fliessendes": "courante",
  "Wasser": "",
  "Mehl": "farine",
  "Öl": "huile",
  "Zahn-": "denti-",
  "pasta": "frice",
  "Wo man sicher ist – und wo nicht.": "Où l’on est en sécurité – et où non.",
  "Füsse zusammen,": "pieds joints,",
  "in die Hocke": "accroupi",
  "Auto,": "voiture,",
  "festes Haus": "bâtiment solide",
  "Bäume,": "arbres,",
  "Waldrand": "lisière",
  "Gipfel,": "sommet,",
  "freies Feld": "terrain ouvert",
  "Zelt": "tente",
  "etwas Schutz: Mulde,": "un peu de protection : creux,",
  "Hohlweg": "chemin creux",
  "In die Hocke, Füsse eng zusammen.": "S’accroupir, pieds bien joints.",
  "Erfahrungsregeln zu hohen Wolken.": "Règles d’expérience pour les nuages élevés.",
  "Federwolken": "Cirrus",
  "werden dichter:": "deviennent plus denses :",
  "oft bald Regen": "souvent pluie bientôt",
  "Hof um Sonne oder Mond": "Halo autour du soleil ou de la lune",
  "Feuchtigkeit kommt": "l’humidité arrive",
  "Schäfchenwolken": "Ciel pommelé",
  "am Morgen: oft Umschwung": "le matin : souvent un changement",
  "Quellwolken: wachsen sie hoch, droht ein Gewitter.": "Cumulus : s’ils montent haut, un orage menace.",
  "Schönwetter": "Beau temps",
  "wächst hoch": "monte haut",
  "Amboss = Gewitter": "Enclume = orage",
  "Quellwolken (Cumulus)": "Cumulus",
  "schon am Vormittag hoch:": "déjà hauts le matin :",
  "Gewitter am Nachmittag": "orage l’après-midi",
  "Zecke entfernen: fassen, gerade ziehen, danach desinfizieren.": "Retirer une tique : saisir, tirer droit, puis désinfecter.",
  "nah an der Haut fassen, gerade ziehen": "saisir près de la peau, tirer droit",
  "quetschen": "écraser",
  "Öl, Leim": "huile, colle",
  "abwarten": "attendre",
  "Hitze und Kälte: das Wichtigste auf einen Blick.": "Chaleur et froid : l’essentiel en un coup d’œil.",
  "Hitze": "Chaleur",
  "an einen": "dans un",
  "kühlen Ort": "endroit frais",
  "feuchte Tücher,": "linges humides,",
  "fächeln": "éventer",
  "kleine Schlucke": "petites gorgées",
  "Hitzschlag: sofort 144": "Coup de chaleur : 144 tout de suite",
  "Kälte": "Froid",
  "aus Wind": "à l’abri du vent",
  "und Nässe": "et de l’humidité",
  "zudecken": "couvrir",
  "vom Boden": "isoler",
  "isolieren": "du sol",
  "früh alarmieren": "alerter tôt",
  "Vipern und Nattern unterscheiden sich an der Pupille – aber so nah geht man nicht heran.": "Vipères et couleuvres se distinguent par la pupille – mais on ne s’approche pas autant.",
  "Viper: giftig": "Vipère : venimeuse",
  "Pupille ein Schlitz": "pupille en fente",
  "Natter: harmlos": "Couleuvre : inoffensive",
  "Pupille rund": "pupille ronde",
  "Farbe und Muster täuschen.": "Couleur et motif trompent.",
  "Im Zweifel: Abstand halten.": "Dans le doute : garder ses distances.",
  "Drei Wege zu sicherem Trinkwasser.": "Trois façons d’obtenir de l’eau potable sûre.",
  "abkochen": "bouillir",
  "filtern": "filtrer",
  "Tabletten": "pastilles",
  "Einwirkzeit!": "temps d’action !",
  "keine Viren": "pas les virus",
  "Eine sichere Feuerstelle.": "Un foyer sûr.",
  "Steinkreis, Boden frei, nie allein lassen": "cercle de pierres, sol dégagé, jamais sans surveillance",
  "Drei Arten, das Holz zu schichten.": "Trois façons d’empiler le bois.",
  "Pyramide": "Pyramide",
  "brennt": "s’allume",
  "schnell an": "vite",
  "Sternfeuer": "Feu en étoile",
  "sparsam,": "économe,",
  "nachschieben": "pousser le bois",
  "Pagodenfeuer": "Feu en pagode",
  "Glut zum": "braises pour",
  "Kochen": "cuisiner",
  "Mit der Zeigeruhr (Beispiel: 16 Uhr Winterzeit).": "Avec une montre à aiguilles (exemple : 16 h, heure d’hiver).",
  "(Sommerzeit: 1)": "(heure d’été : 1)",
  "Sonne": "Soleil",
  "Süden": "Sud",
  "Norden": "Nord",
  "Stundenzeiger": "aiguille des heures",
  "zur Sonne, Mitte": "vers le soleil, milieu",
  "zur 12 = Süden": "vers 12 = sud",
  "Mit einem Stock und seinem Schatten.": "Avec un bâton et son ombre.",
  "Stock (von oben)": "bâton (vu de dessus)",
  "1. Schattenspitze": "1re pointe d’ombre",
  "West": "Ouest",
  "2. nach 20 Min.": "2e après 20 min",
  "Ost": "Est",
  "Nord": "Nord",
  "Vom Grossen Wagen zum Polarstern; die Kassiopeia liegt gegenüber.": "De la Grande Ourse à l’étoile Polaire ; Cassiopée est en face.",
  "Polarstern": "Étoile Polaire",
  "= Norden": "= nord",
  "Grosser Wagen": "Grande Ourse",
  "5 × verlängern": "prolonger 5 ×",
  "Kassiopeia": "Cassiopée",
  "Guter und schlechter Platz.": "Bon et mauvais emplacement.",
  "leicht erhöht,": "un peu surélevé,",
  "eben": "plat",
  "Mulde, Bach,": "creux, ruisseau,",
  "dürrer Ast": "branche morte",
  "schmale Seite zum Wind": "côté étroit face au vent",
  "Wega, Deneb und Atair an einem Sommerabend.": "Véga, Deneb et Altaïr un soir d’été.",
  "Wega": "Véga",
  "Leier": "Lyre",
  "Schwan": "Cygne",
  "Atair": "Altaïr",
  "Adler": "Aigle",
  "Blick nach Süden · Milchstrasse": "Vue vers le sud · Voie lactée",
  "Beide kreisen um den Polarstern.": "Les deux tournent autour de l’étoile Polaire.",
  "Um den Hering herum und zurück. Dann das Ende einmal um die gespannte Leine wickeln: vorn hinauf, hinten hinunter.": "Autour de la sardine et retour. Puis enrouler une fois l’extrémité autour de la corde tendue : devant vers le haut, derrière vers le bas.",
  "zum Zelt": "vers la tente",
  "Hering": "sardine",
  "Eine zweite Windung daneben, auf der Seite zum Hering (innen in der Schlinge).": "Un deuxième tour à côté, du côté de la sardine (à l’intérieur de la boucle).",
  "Über die beiden Windungen hinweg auf die Zeltseite. Dort noch einmal vorn hinauf und hinten hinunter – und das Ende zwischen gespannter Leine und eigenem Seil hindurch nach vorn stecken. Festziehen.": "Passer par-dessus les deux tours, côté tente. Là encore une fois devant vers le haut et derrière vers le bas – et passer l’extrémité vers l’avant entre la corde tendue et sa propre corde. Serrer.",
  "loses Ende": "extrémité libre",
  "Einen kleinen «Teich» in die feste Leine legen. Wichtig: Das Stück, das weiterläuft, liegt oben über der festen Leine.": "Former un petit « étang » dans la corde fixe. Important : le bout qui continue passe par-dessus la corde fixe.",
  "feste Leine": "corde fixe",
  "(«Baum»)": "(« arbre »)",
  "«Teich»": "« étang »",
  "Das Ende im Bogen herumführen (das gibt die Schlinge) und von unten durch den Teich nach oben stecken.": "Faire passer l’extrémité en arc (cela donne la boucle) et la faire monter par en dessous à travers l’étang.",
  "Hinter dem «Baum» – der festen Leine – herum.": "Faire le tour derrière l’« arbre » – la corde fixe.",
  "Wieder hinunter durch den Teich. Festziehen: mit einer Hand an der festen Leine, mit der anderen an Ende und Schlinge. Das Ende liegt innen in der Schlinge.": "Redescendre à travers l’étang. Serrer : une main sur la corde fixe, l’autre sur l’extrémité et la boucle. L’extrémité se trouve à l’intérieur de la boucle.",
  "Schlinge": "boucle",
  "loses": "extrémité",
  "Ende": "libre",
  "Das Seil vorn über den Pfosten legen und hinten herum zurückführen.": "Poser la corde devant par-dessus le poteau et la ramener par derrière.",
  "Pfosten": "poteau",
  "Schräg nach oben über die erste Windung kreuzen und noch einmal hinten herum.": "Croiser en biais vers le haut par-dessus le premier tour et refaire le tour par derrière.",
  "Das Ende unter der Schräge durchstecken, beide Seiten festziehen. Vorn liegen zwei Windungen unter einer Schräge.": "Passer l’extrémité sous la diagonale, serrer des deux côtés. Devant, deux tours se trouvent sous une diagonale.",
  "Eine Schlaufe legen: das Ende über die feste Leine führen.": "Former une boucle : passer l’extrémité par-dessus la corde fixe.",
  "Unten herum und hinter der festen Leine wieder nach oben.": "Passer dessous et remonter derrière la corde fixe.",
  "Von vorn in die erste Schlaufe stecken, hinten wieder hinaus, und festziehen. Der fertige Knoten sieht aus wie eine 8.": "Passer par devant dans la première boucle, ressortir derrière et serrer. Le nœud fini ressemble à un 8.",
  "Die Enden einmal umeinander schlingen: links über rechts und unten durch.": "Entrelacer une fois les extrémités : gauche sur droite et dessous.",
  "Seil A (hell)": "corde A (claire)",
  "Seil B (dunkel)": "corde B (foncée)",
  "Die Enden noch einmal umeinander schlingen, jetzt umgekehrt: rechts über links. Festziehen. Richtig ist es, wenn bei jedem Seil beide Stränge nebeneinander aus derselben Schlaufe kommen.": "Entrelacer encore une fois les extrémités, cette fois à l’inverse : droite sur gauche. Serrer. C’est juste si, pour chaque corde, les deux brins sortent côte à côte de la même boucle.",
  "Seil A": "corde A",
  "Seil B": "corde B",
  "beide losen Enden liegen oben": "les deux extrémités libres sont en haut",
  "Die Schlinge hinter dem dicken Seil durchführen und durch sich selbst stecken (Ankerstich).": "Passer la boucle derrière la grosse corde et la faire passer dans elle-même (tête d’alouette).",
  "dickes Seil": "grosse corde",
  "Reepschnur-Schlinge": "anneau de cordelette",
  "Zug": "traction",
  "Noch einmal herum und wieder durch die eigene Schlinge; die neuen Windungen liegen innen. Sauber nebeneinander legen und festziehen. Für mehr Halt eine dritte Runde.": "Encore un tour et de nouveau à travers sa propre boucle ; les nouveaux tours sont à l’intérieur. Les ranger proprement côte à côte et serrer. Pour plus de tenue, un troisième tour.",
  "Das Seil einmal um den Stamm legen.": "Passer la corde une fois autour du tronc.",
  "← Zug": "← traction",
  "Stamm": "tronc",
  "Das Ende hinter der festen Leine durch und vorn wieder zurück: Es liegt jetzt um die feste Leine.": "Passer l’extrémité derrière la corde fixe et la ramener devant : elle entoure maintenant la corde fixe.",
  "Das Ende dreimal um das eigene Seil wickeln, das am Stamm anliegt. An der festen Leine ziehen: Die Windungen klemmen sich am Stamm fest.": "Enrouler l’extrémité trois fois autour de sa propre corde, contre le tronc. Tirer sur la corde fixe : les tours se bloquent contre le tronc.",
  "Die Leine oben festmachen. Auf halber Höhe eine feste Schlaufe in die Leine knoten – zum Beispiel einen Achterknoten mit der doppelt gelegten Leine (hier als Knoten-Punkt gezeichnet).": "Fixer la corde en haut. À mi-hauteur, faire une boucle fixe dans la corde – par exemple un nœud en huit sur la corde doublée (dessiné ici comme un point).",
  "fester Punkt": "point fixe",
  "Schlaufenknoten": "nœud de boucle",
  "Schlaufe": "boucle",
  "Öse / Haken": "anneau / crochet",
  "Das Ende unten durch die Öse, hinauf, von hinten durch die Schlaufe und nach unten ziehen. Die drei Stränge wirken wie ein Flaschenzug.": "Passer l’extrémité dans l’anneau en bas, remonter, passer par derrière dans la boucle et tirer vers le bas. Les trois brins agissent comme un palan.",
  "Zug halten. Das Ende vorn über den gespannten Strang, hinten herum und durch die entstandene Schlaufe stecken (halber Schlag).": "Maintenir la traction. Passer l’extrémité devant par-dessus le brin tendu, faire le tour derrière et la passer dans la boucle formée (demi-clé).",
  "Einen zweiten halben Schlag darunter, gleich herum: wieder durch die entstandene Schlaufe. Festziehen.": "Une deuxième demi-clé en dessous, dans le même sens : de nouveau à travers la boucle formée. Serrer.",
  "ziehen": "tirer",
  "Trittsiegel im Vergleich. Ein einzelner Abdruck genügt nicht zum Bestimmen.": "Empreintes comparées. Une seule empreinte ne suffit pas pour identifier.",
  "Fuchs": "Renard",
  "5–6 cm,": "5–6 cm,",
  "länglich": "allongée",
  "Hund": "Chien",
  "rundlicher": "plus ronde",
  "Wolf": "Loup",
  "Fuchs: mittlere Zehen ganz vor den seitlichen": "Renard : doigts du milieu tout devant les latéraux",
  "Dachs: Vorderpfote.": "Blaireau : patte avant.",
  "Dachs": "Blaireau",
  "5 Zehen fast in": "5 doigts presque",
  "einer Reihe,": "alignés,",
  "kräftige Krallen": "griffes fortes",
  "davor": "devant",
  "5–10 cm lang": "5–10 cm de long",
  "Marder: Trittsiegel und Paarsprung.": "Martre : empreinte et saut par paires.",
  "Marder": "Martre",
  "5 Zehen,": "5 doigts,",
  "Paarsprung: immer zwei": "Saut par paires : toujours deux",
  "Abdrücke nebeneinander": "empreintes côte à côte",
  "Die Hufabdrücke im Vergleich.": "Les empreintes de sabots comparées.",
  "Reh": "Chevreuil",
  "Schalen unter 5 cm": "onglons de moins de 5 cm",
  "Wildschwein": "Sanglier",
  "dahinter zwei kleine Zehen": "derrière, deux petits doigts",
  "Das Spurbild des Hasen: die langen Hinterpfoten landen vor den Vorderpfoten.": "La piste du lièvre : les longues pattes arrière se posent devant les pattes avant.",
  "Laufrichtung": "sens de la marche",
  "Vorderpfoten": "pattes avant",
  "Hinterpfoten davor": "pattes arrière devant",
  "Hase": "Lièvre",
  "Herzdruckmassage: Mitte der Brust, Arme gestreckt, fest und schnell.": "Massage cardiaque : milieu de la poitrine, bras tendus, fort et vite.",
  "5–6 cm tief": "5–6 cm de profondeur",
  "100–120 × pro Minute": "100–120 × par minute",
  "Mitte der Brust": "milieu de la poitrine",
  "30 × drücken, 2 × beatmen": "30 compressions, 2 insufflations",
  "– oder ohne Pause nur drücken": "– ou seulement comprimer sans pause",
  "Unterarm behelfsmässig geschient: gepolsterte Stöcke über Ellbogen und Handgelenk hinaus.": "Avant-bras immobilisé avec les moyens du bord : bâtons rembourrés dépassant le coude et le poignet.",
  "Schiene über beide Gelenke hinaus": "attelle au-delà des deux articulations",
  "Bruch: hier nicht binden": "fracture : ne pas attacher ici",
  "Finger frei lassen und prüfen": "laisser les doigts libres et contrôler",
  "Verstauchung oder Prellung: PECH.": "Entorse ou contusion : PECH (repos, glace, compression, surélévation).",
  "Pause": "Repos",
  "ruhigstellen": "immobiliser",
  "Eis": "Glace",
  "kühlen, nie direkt": "refroidir, jamais direct",
  "Compression": "Compression",
  "elastische Binde": "bande élastique",
  "Hochlagern": "Surélever",
  "Arm / Bein hoch": "bras / jambe en haut",
  "Guter und schlechter Platz: weg vom Bach, nicht unter Fels und dürren Ästen.": "Bon et mauvais emplacement : loin du ruisseau, pas sous des rochers ni des branches mortes.",
  "Zwei einfache Formen: A-Form gegen Regen, Lean-to mit dem Rücken zum Wind.": "Deux formes simples : en A contre la pluie, en appentis dos au vent.",
  "Schnur zwischen": "corde entre",
  "zwei Bäumen": "deux arbres",
  "Wind": "vent",
  "A-Form": "En A",
  "Dach bei Regen": "toit sous la pluie",
  "Lean-to": "Appentis",
  "Rücken zum Wind": "dos au vent",
  "Ein kleines Loch, weit weg vom Wasser – Papier wieder mitnehmen.": "Un petit trou, loin de l’eau – remporter le papier.",
  "15–20 cm tief": "15–20 cm de profondeur",
  "Bach, See": "ruisseau, lac",
  "mindestens 60–70 m": "au moins 60–70 m",
  "Loch": "trou",
  "Papier im Säckli mitnehmen": "remporter le papier dans un sachet",
  "Karte einnorden: die rote Nadel parallel zum Gitter nach oben.": "Orienter la carte : l’aiguille rouge parallèle au quadrillage, vers le haut.",
  "1. Platte an eine": "1. Plaquette le long",
  "Gitterlinie legen": "d’une ligne du quadrillage",
  "2. Karte und": "2. Tourner carte",
  "Kompass zusammen": "et boussole ensemble",
  "drehen, bis die": "jusqu’à ce que",
  "rote Nadel": "l’aiguille rouge",
  "zum oberen": "indique le bord",
  "Kartenrand zeigt": "supérieur de la carte",
  "Der Marschzahl folgen: Nadel im Nordpfeil, dann zeigt der Richtungspfeil den Weg.": "Suivre l’azimut : aiguille dans la flèche nord, la flèche de direction montre alors le chemin.",
  "Richtungspfeil =": "flèche de direction =",
  "Marschrichtung": "direction de marche",
  "rote Nadel genau": "aiguille rouge pile",
  "im Nordpfeil": "dans la flèche nord",
  "Marschzahl beim": "lire l’azimut",
  "Strich ablesen:": "au repère :",
  "hier 60°": "ici 60°",
  "Die fünf Gefahrenstufen des Lawinenbulletins.": "Les cinq degrés de danger du bulletin d’avalanches.",
  "gering": "faible",
  "mässig": "limité",
  "erheblich – schon kritisch": "marqué – déjà critique",
  "gross": "fort",
  "sehr gross": "très fort",
  "Bulletin: slf.ch oder App «White Risk»": "Bulletin : slf.ch ou app « White Risk »",
  "Die Mondphasen, wie man sie in der Schweiz sieht.": "Les phases de la lune, telles qu’on les voit en Suisse.",
  "zunehmend": "croissante",
  "Vollmond": "Pleine lune",
  "abnehmend": "décroissante",
  "am Abend": "le soir",
  "am Morgen": "le matin",
  "Leuchtet rechts (D): nimmt zu.": "Éclairée à droite : croissante.",
  "Leuchtet links (C): nimmt ab.": "Éclairée à gauche : décroissante.",
  "Jedes Blatt einzeln prüfen.": "Contrôler chaque feuille une à une.",
  "Bärlauch": "Ail des ours",
  "jedes Blatt hat": "chaque feuille a",
  "eigenen Stiel,": "sa propre tige,",
  "riecht nach": "sent",
  "Knoblauch": "l’ail",
  "Maiglöckchen": "Muguet",
  "2–3 Blätter an": "2–3 feuilles sur",
  "einem Stiel,": "une tige,",
  "giftig": "toxique",
  "Herbstzeitlose": "Colchique",
  "ohne Stiel,": "sans tige,",
  "wie eine Tulpe,": "comme une tulipe,",
  "sehr giftig": "très toxique",
  "Die Beeren im Vergleich (vergrössert).": "Les baies comparées (agrandies).",
  "Heidelbeere": "Myrtille",
  "matt, Saft färbt stark": "mate, le jus tache fort",
  "Strauch bis 50 cm": "arbuste jusqu’à 50 cm",
  "Tollkirsche": "Belladone",
  "glänzend, 10–15 mm,": "brillante, 10–15 mm,",
  "sitzt in grünem Stern": "posée dans une étoile verte",
  "hochgiftig": "très toxique",
  "Merkmale des Grünen Knollenblätterpilzes. Ein Bild ersetzt keine Pilzkontrolle.": "Caractéristiques de l’amanite phalloïde. Une image ne remplace pas un contrôle des champignons.",
  "Lamellen weiss": "lames blanches",
  "weisser Ring": "anneau blanc",
  "Knolle in einer": "bulbe dans une",
  "häutigen Hülle": "enveloppe membraneuse",
  "Knollenblätterpilz": "Amanite phalloïde",
  "Hut hell- bis olivgrün": "chapeau vert clair à olive",
  "Geprüft mit: Samariter Schweiz (Erste Hilfe – Grundlagen), Rega (Notrufnummern; Wallis: KWRO über 144), Notfallblatt von SAC und J+S.": "Vérifié avec : Samaritains suisses (premiers secours – bases), Rega (numéros d’urgence ; Valais : KWRO par le 144), fiche d’urgence du CAS et de J+S.",
  "Geprüft mit: Rega («So alarmieren Sie richtig», Magazin 1414 Nr. 94), Notfallblatt von SAC und J+S.": "Vérifié avec : Rega (« Comment bien alerter », magazine 1414 n° 94), fiche d’urgence du CAS et de J+S.",
  "Geprüft mit: Notfallblatt von SAC und J+S.": "Vérifié avec : fiche d’urgence du CAS et de J+S.",
  "Geprüft mit: Samariter Schweiz («Stabile Seitenlage – Übung hilft», «Erste Hilfe – Grundlagen») und Helsana («Stabile Seitenlage»).": "Vérifié avec : Samaritains suisses (« Position latérale de sécurité », « Premiers secours – bases ») et Helsana (« Position latérale de sécurité »).",
  "Geprüft mit: Samariter Schweiz (Blutungen), Notfallblatt von SAC und J+S (hochhalten, Druckverband).": "Vérifié avec : Samaritains suisses (hémorragies), fiche d’urgence du CAS et de J+S (surélever, pansement compressif).",
  "Geprüft mit: Samariter Schweiz (Verbrennungen), Kinderspital Zürich (Verbrennungs- und Verbrühungsgefahren).": "Vérifié avec : Samaritains suisses (brûlures), Hôpital pédiatrique de Zurich (dangers de brûlures et d’ébouillantage).",
  "Geprüft mit: VDE Blitzschutz («Blitzschutz im Freien»), wetter.com.": "Vérifié avec : VDE Blitzschutz (« protection contre la foudre en plein air »), wetter.com.",
  "Überlieferte Erfahrungsregeln, ohne geprüfte Quelle.": "Règles d’expérience traditionnelles, sans source vérifiée.",
  "Geprüft mit: BAG (Frühsommer-Meningoenzephalitis FSME).": "Vérifié avec : OFSP (méningo-encéphalite à tiques).",
  "Geprüft mit: Notfallblatt von SAC und J+S, Rega («How to protect yourself from hypothermia»).": "Vérifié avec : fiche d’urgence du CAS et de J+S, Rega (« How to protect yourself from hypothermia »).",
  "Geprüft mit: Samariter Schweiz (Hitzschlag).": "Vérifié avec : Samaritains suisses (coup de chaleur).",
  "Geprüft mit: Merkblatt «Giftschlangen – was tun?» (Kanton Schwyz).": "Vérifié avec : fiche « Serpents venimeux – que faire ? » (canton de Schwyz).",
  "Geprüft mit: Helsana («Bienenstich: Was tun?»).": "Vérifié avec : Helsana (« Piqûre d’abeille : que faire ? »).",
  "Aufbau der Knoten geprüft mit Wikipedia (Bowline, Kreuzknoten, Clove hitch, Taut-line hitch, Zimmermannsstek, Prusikknoten, Fuhrmannsknoten, Figure-eight knot). Die Zeichnungen sind eigene und aus der Kreuzungsfolge gerechnet.": "Structure des nœuds vérifiée avec Wikipédia (nœud de chaise, nœud plat, nœud de cabestan, nœud tendeur, nœud de bois, nœud de Prusik, nœud de camionneur, nœud en huit). Les dessins sont propres et calculés à partir de l’ordre des croisements.",
  "Geprüft mit: Infoblatt «Wildtierspuren» (Naturzentrum Glarnerland), waldwissen.net («Die Kunst des Fährtenlesens»), familienleben.ch.": "Vérifié avec : fiche « Traces d’animaux sauvages » (Naturzentrum Glarnerland), waldwissen.net (« L’art de lire les traces »), familienleben.ch.",
  "Geprüft mit: Infoblatt «Wildtierspuren» (Naturzentrum Glarnerland), waldwissen.net.": "Vérifié avec : fiche « Traces d’animaux sauvages » (Naturzentrum Glarnerland), waldwissen.net.",
  "Geprüft mit: Infoblatt «Wildtierspuren» (Naturzentrum Glarnerland), waldwissen.net, familienleben.ch.": "Vérifié avec : fiche « Traces d’animaux sauvages » (Naturzentrum Glarnerland), waldwissen.net, familienleben.ch.",
  "Geprüft mit: BLV (Speisepilze), Tox Info Suisse (Merkblatt Knollenblätterpilze), Samariter Schweiz (Nummer 145).": "Vérifié avec : OSAV (champignons comestibles), Tox Info Suisse (fiche amanites), Samaritains suisses (numéro 145).",
  "Geprüft mit: SRF («Der Bärlauch und seine giftigen Doppelgänger»).": "Vérifié avec : SRF (« L’ail des ours et ses sosies toxiques »).",
  "Geprüft mit: Tox Info Suisse («Red berries, black berries …»), gartenjournal.net (Heidelbeere).": "Vérifié avec : Tox Info Suisse (« Red berries, black berries … »), gartenjournal.net (myrtille).",
  "Geprüft mit: BLV (Speisepilze), Tox Info Suisse (Merkblatt Knollenblätterpilze), wissen.de (Merkmale).": "Vérifié avec : OSAV (champignons comestibles), Tox Info Suisse (fiche amanites), wissen.de (caractéristiques).",
  "Geprüft mit: Rega (Erste-Hilfe-Flyer), J+S-Merkblatt «BLS-AED Reanimation» (BASPO), Helsana («Erste Hilfe bei Herzstillstand»).": "Vérifié avec : Rega (dépliant premiers secours), fiche J+S « BLS-AED Réanimation » (OFSPO), Helsana (« Premiers secours en cas d’arrêt cardiaque »).",
  "Geprüft mit: Rega (Erste-Hilfe-Flyer), Helsana («Erste Hilfe: Notfälle von A bis Z»).": "Vérifié avec : Rega (dépliant premiers secours), Helsana (« Premiers secours : urgences de A à Z »).",
  "Geprüft mit: CHUV (Patienteninformation Schädel-Hirn-Trauma), Helsana («Erste Hilfe: Notfälle von A bis Z»).": "Vérifié avec : CHUV (information aux patients, traumatisme crânien), Helsana (« Premiers secours : urgences de A à Z »).",
  "Geprüft mit: MSD Manual, Ausgabe für Patienten («Erfrierungen»).": "Vérifié avec : Manuel MSD, version pour le grand public (« Gelures »).",
  "Geprüft mit: MSD Manual, Ausgabe für Patienten («Akute Höhenkrankheit»).": "Vérifié avec : Manuel MSD, version pour le grand public (« Mal aigu des montagnes »).",
  "Geprüft mit: PLANAT («Hochwasser und Murgänge»: Murgänge fast ohne Vorwarnung); die anderen Punkte sind allgemeine Erfahrungsregeln.": "Vérifié avec : PLANAT (« Crues et laves torrentielles » : laves torrentielles presque sans signe avant-coureur) ; les autres points sont des règles d’expérience générales.",
  "Geprüft mit: Leave No Trace (Prinzip 3, «Dispose of Waste Properly»).": "Vérifié avec : Leave No Trace (principe 3, « Dispose of Waste Properly »).",
  "Geprüft mit: SRF Espresso («So berechnen Sie die Wanderzeit», Faustregel der Schweizer Wanderwege), Beobachter («Wanderwegweiser: die gelben Zeiten»).": "Vérifié avec : SRF Espresso (« Calculer le temps de marche », règle de Suisse Rando), Beobachter (« Panneaux de randonnée : les temps jaunes »).",
  "Geprüft mit: Suva («Lawinen besser einschätzen»: Stufe 3, White Risk, LVS / Sonde / Schaufel, Kurse).": "Vérifié avec : Suva (« Mieux évaluer les avalanches » : degré 3, White Risk, DVA / sonde / pelle, cours).",
  "Geprüft mit: CSS («Essbare Wildpflanzen»: Löwenzahn, Sammelregeln). Sauerklee ohne geprüfte Quelle.": "Vérifié avec : CSS (« Plantes sauvages comestibles » : pissenlit, règles de cueillette). Oxalis sans source vérifiée.",
  "Geprüft mit: CSS («Essbare Wildpflanzen»: Brennnessel, Sammelregeln).": "Vérifié avec : CSS (« Plantes sauvages comestibles » : ortie, règles de cueillette).",
  "«Heute Nacht» wird auf dem Gerät gerechnet (Sonne etwa ± 2 Min., Mond etwa ± 5 Min.).": "« Cette nuit » est calculé sur l’appareil (soleil env. ± 2 min, lune env. ± 5 min).",
  "Von MoveEye, offline auf dem Gerät. Ersetzt keinen Erste-Hilfe-Kurs – im Notfall 112 / 144. Weiterlesen (englisch, gemeinfrei): «US Army Survival Manual FM 21-76».": "De MoveEye, hors ligne sur l’appareil. Ne remplace pas un cours de premiers secours – en cas d’urgence 112 / 144. Pour aller plus loin (en anglais, domaine public) : « US Army Survival Manual FM 21-76 ».",
  "Übersetzt, nicht von Fachleuten geprüft – im Zweifel gilt die deutsche Fassung.": "Traduit, non vérifié par des spécialistes – en cas de doute, la version allemande fait foi.",
  "Tipp des Abends": "Conseil du soir",
  "Artikel": "articles",
  "Nichts gefunden.": "Rien trouvé.",
  "mit Bildern": "avec images",
  "Inhalt": "Sommaire",
  "Nie nur nach diesem Almanach oder einer App essen": "Ne jamais manger en se fiant seulement à cet almanach ou à une app",
  "Im Zweifel nicht essen. Vergiftung: Tox Info Suisse": "Dans le doute, ne pas manger. Intoxication : Tox Info Suisse",
  "Notfall": "Urgence",
  "Was hat meine Kamera gesehen? Zu den Aufnahmen": "Qu’a vu ma caméra ? Vers les enregistrements",
  "Bestimmen (im Digitalen Rucksack) – ein Hinweis zum Nachschlagen, keine Freigabe zum Essen": "Identifier (dans le sac à dos numérique) – une piste pour chercher, pas une autorisation de manger",
  "Zurück": "Retour",
  "Kapitel": "Chapitre",
  "Weiter": "Suivant",
  "Kopiert": "Copié",
  "Kopieren": "Copier",
  "Mein Standort für den Notruf": "Ma position pour l’appel d’urgence",
  "Schweizer Koordinaten (LV95: Ost / Nord)": "Coordonnées suisses (MN95 : est / nord)",
  "WGS84 (Breite, Länge)": "WGS84 (latitude, longitude)",
  "Standort von MoveEye": "Position de MoveEye",
  "Bist du woanders, gilt dein eigener Standort.": "Si tu es ailleurs, c’est ta propre position qui compte.",
  "Offline-Karte": "Carte hors ligne",
  "Der gespeicherte Standort wird nur im WLAN von MoveEye angezeigt (oder auf einem angemeldeten Gerät).": "La position enregistrée n’est affichée que dans le Wi-Fi de MoveEye (ou sur un appareil connecté).",
  "Kein Standort gespeichert – so setzt du ihn: MoveEye-Seite auf dem Handy über https öffnen und den Standort erlauben, oder in den Einstellungen Breitengrad und Längengrad eintragen.": "Aucune position enregistrée – pour la définir : ouvrir la page MoveEye sur le téléphone via https et autoriser la localisation, ou saisir la latitude et la longitude dans les réglages.",
  "SOS mit der Lampe": "SOS avec la lampe",
  "keine Lampe angeschlossen – MoveEye kann hier nicht blinken. Alpines Notsignal: sechsmal pro Minute ein Zeichen (blinken, pfeifen, rufen), eine Minute warten, wiederholen.": "aucune lampe raccordée – MoveEye ne peut pas clignoter ici. Signal de détresse alpin : six signaux par minute (clignoter, siffler, appeler), attendre une minute, répéter.",
  "MoveEye blinkt · · · — — — · · · und hört in": "MoveEye clignote · · · — — — · · · et s’arrête de lui-même dans",
  "von selbst auf.": ".",
  "Gerade hat das Alarm-Licht Vorrang.": "La lumière d’alarme a priorité en ce moment.",
  "Stopp": "Stop",
  "MoveEye blinkt mit dem weissen Licht · · · — — — · · · (SOS), 5 Minuten lang. Der Besitzer bekommt eine Nachricht. Nur im Notfall.": "MoveEye clignote avec la lumière blanche · · · — — — · · · (SOS), pendant 5 minutes. Le propriétaire reçoit un message. Seulement en cas d’urgence.",
  "SOS-Lampe starten": "Démarrer la lampe SOS",
  "Kein Luftdruck-Sensor (BME280) angeschlossen – hier stünden sonst Luftdruck und Trend. Die Wolken lesen hilft auch.": "Aucun capteur de pression (BME280) raccordé – sinon on verrait ici la pression et sa tendance. Lire les nuages aide aussi.",
  "Verlauf der letzten": "Évolution des",
  "Stunden": "dernières heures",
  "Luftdruck jetzt": "Pression maintenant",
  "letzte Stunde": "dernière heure",
  "letzte 3 Stunden": "3 dernières heures",
  "Temperatur": "Température",
  "Erfahrungswerte, keine amtliche Regel: Ein Abfall von mehr als etwa 1 hPa pro Stunde gilt hier als schnell, mehr als 2 hPa pro Stunde als sehr schnell. Das ist ein Hinweis, keine Vorhersage. Sommergewitter kommen oft ohne Vorwarnung im Luftdruck – immer auch den Himmel beobachten. Gemessen am Standort von MoveEye": "Valeurs d’expérience, pas une règle officielle : une baisse de plus d’environ 1 hPa par heure est considérée ici comme rapide, plus de 2 hPa par heure comme très rapide. C’est une indication, pas une prévision. Les orages d’été arrivent souvent sans signe dans la pression – toujours observer aussi le ciel. Mesuré à l’emplacement de MoveEye",
  "Heute Nacht": "Cette nuit",
  "beleuchtet": "éclairée",
  "Um 23 Uhr zu sehen:": "Visible à 23 h :",
  "Wenig Mondlicht – gut für Sterne und Sternschnuppen.": "Peu de clair de lune – bien pour les étoiles et les étoiles filantes.",
  "Heller Mond – schwache Sterne und die Milchstrasse sind schlecht zu sehen.": "Lune brillante – les étoiles faibles et la Voie lactée se voient mal.",
  "Mehr": "Plus",
  "Überlebens-Almanach": "Almanach de survie",
  "Suchen …": "Rechercher …",
  "Almanach schliessen": "Fermer l’almanach",
  "Grosse Schrift": "Grande police",
  "Hell / Dunkel / Rotlicht (wie überall in MoveEye)": "Clair / sombre / lumière rouge (comme partout dans MoveEye)",
  "Vorlesen": "Lire à haute voix",
  "vom GPS-Modul": "du module GPS",
  "vom Handy übernommen": "reprise du téléphone",
  "aus den Einstellungen": "des réglages",
  "gespeichert": "enregistrée",
  "Sonnenuntergang": "Coucher du soleil",
  "ganz dunkel ab": "nuit noire dès",
  "wird nicht ganz dunkel": "pas de nuit complète",
  "ganz dunkel bis": "nuit noire jusqu’à",
  "Sonnenaufgang": "Lever du soleil",
  "Mond": "Lune",
  "Mondaufgang": "Lever de la lune",
  "heute keiner": "aucun aujourd’hui",
  "Monduntergang": "Coucher de la lune",
  "Polarstern (Kleiner Wagen)": "Étoile Polaire (Petite Ourse)",
  "Wega (Sommerdreieck)": "Véga (triangle d’été)",
  "Deneb (Sommerdreieck)": "Deneb (triangle d’été)",
  "Atair (Sommerdreieck)": "Altaïr (triangle d’été)",
  "Orion (Wintersternbild)": "Orion (constellation d’hiver)",
  "im Norden": "au nord",
  "im Nordosten": "au nord-est",
  "im Osten": "à l’est",
  "im Südosten": "au sud-est",
  "im Süden": "au sud",
  "im Südwesten": "au sud-ouest",
  "im Westen": "à l’ouest",
  "im Nordwesten": "au nord-ouest",
  "Der Luftdruck fällt sehr schnell. Das kann auf ein Gewitter oder einen Sturm hindeuten – Zelt sichern, Schutz suchen, Himmel beobachten.": "La pression baisse très vite. Cela peut annoncer un orage ou une tempête – fixer la tente, chercher un abri, observer le ciel.",
  "Der Luftdruck fällt schnell. Das kann auf eine Front, starken Wind oder ein Gewitter hindeuten – Himmel beobachten, Zelt abspannen.": "La pression baisse vite. Cela peut annoncer un front, du vent fort ou un orage – observer le ciel, haubaner la tente.",
  "Der Luftdruck fällt langsam – das Wetter wird eher schlechter.": "La pression baisse lentement – le temps va plutôt se dégrader.",
  "Der Luftdruck steigt – das Wetter wird eher besser.": "La pression monte – le temps va plutôt s’améliorer.",
  "Noch zu wenig Messwerte für einen Trend (braucht etwa eine Stunde).": "Encore trop peu de mesures pour une tendance (il faut environ une heure).",
  "Der Luftdruck ist ziemlich stabil.": "La pression est assez stable.",
  "SOS-Lampe ist aus.": "La lampe SOS est éteinte.",
  "keine Lampe angeschlossen": "aucune lampe raccordée",
  "SOS-Lampe blinkt schon.": "La lampe SOS clignote déjà.",
  "Die SOS-Lampe wurde in der letzten Stunde schon gestartet (Gäste: 1-mal pro Stunde). Im Notfall 112 / 144 anrufen.": "La lampe SOS a déjà été démarrée au cours de la dernière heure (invités : 1 fois par heure). En cas d’urgence, appeler le 112 / 144.",
  "SOS-Lampe blinkt.": "La lampe SOS clignote.",
  "Die SOS-Lampe lässt sich nur im WLAN von MoveEye starten.": "La lampe SOS ne peut être démarrée que dans le Wi-Fi de MoveEye.",
  "zunehmender Mond": "lune gibbeuse croissante",
  "abnehmender Mond": "lune gibbeuse décroissante",
  "letztes Viertel": "dernier quartier",
  "abnehmende Sichel": "dernier croissant",
  "Neumond": "nouvelle lune",
  "zunehmende Sichel": "premier croissant",
  "erstes Viertel": "premier quartier"
 }
}
