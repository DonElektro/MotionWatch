#@ MoveEye – Teil 639zzu_almanach_tx_en: Überlebens-Almanach – Übersetzung Englisch (Kapitel, Artikel, Bilder, Texte der Seite). Wird von werkzeuge/bauen.py mit den anderen Teilen zu einer Datei zusammengesetzt.
#@ Thema: programm, rucksack
#@ Einstieg: ALM_TX_EN (nur Daten; Logik in 639zzu_almanach_sprachen)
#@ Überschreibt: –
#@ Startet: –
#@ Tests: werkzeuge/almanach_test.py, alm_sprachen_selftest
#@ Entscheide: ganzer Almanach übersetzt (Besitzer 18.12.2026 18:16), übersetzt von Claude, nicht von Fachleuten geprüft
# Schlüssel = der deutsche Text (Titel eines Artikels, Kapitel-Schlüssel, Bildunterschrift, Beschriftung, Text der Seite). Fehlt etwas, erscheint Deutsch.
# Ändert sich ein deutscher Text, passt der Schlüssel nicht mehr: dann erscheint dort Deutsch, bis die Übersetzung nachgezogen ist
# (werkzeuge/almanach_test.py meldet es). Ein Literal auf oberster Ebene: bauen.py legt es in die Zusatzdatei.
ALM_TX_EN = {
 "kap": {
  "notfall": "Emergency",
  "wetter": "Reading the weather",
  "gesundheit": "Health outdoors",
  "essbar": "Edible or poisonous?",
  "wasser": "Water",
  "feuer": "Fire",
  "orientierung": "Finding your way",
  "lager": "Camp and animals",
  "winter": "Winter",
  "spuren": "Animal tracks",
  "knoten": "Knots and tools",
  "nacht": "Night sky",
  "abend": "Evening reading"
 },
 "art": {
  "Notrufnummern Schweiz": [
   "Emergency numbers in Switzerland",
   "Remember these numbers:\n\n- 144 – ambulance / rescue service: right for every medical emergency\n- 1414 – Rega (rescue helicopter), best via the Rega app: it sends your position\n- In Valais, mountain rescue is called via 144, not 1414\n- 112 – European emergency number; can be dialled even without a PIN\n- 117 – police\n- 118 – fire brigade\n- 145 – Tox Info Suisse (poisoning)\n\nOn the phone: where is the accident (coordinates – see “My position” at the top of the chapter)? Who is calling and how can you be reached? What happened? How many people are affected, how are they injured? What is the weather like there?"
  ],
  "Kein Netz – was jetzt?": [
   "No signal – what now?",
   "To raise the alarm with a phone you need at least a weak connection to a mobile network.\n\n- Move: going a few metres higher or onto a rise often helps.\n- If you cannot get through with the Rega app or 1414, try 112.\n- Save battery: dark screen, nothing else running.\n- With no network at all: alpine distress signal (see “Distress signals”), stay with the injured person if someone else goes for help.\n\nIf you are often out of range: there are emergency radios and satellite messengers."
  ],
  "Notsignale": [
   "Distress signals",
   "Alpine distress signal: give six signals a minute (shout, whistle, flash a light), wait one minute, then repeat. The answer: three signals a minute, wait one minute, repeat.\n\nFor the helicopter: both arms raised at an angle like a Y means YES = “Yes, we need help”. One arm raised at an angle and the other angled down like an N means NO = “No, we do not need help”."
  ],
  "Die stabile Seitenlage": [
   "The recovery position",
   "For unconscious people who are breathing normally. Check the breathing first.\n\n- Kneel next to the person. Move the arm nearest to you out at a right angle.\n- Put the other arm on the person’s chest.\n- Lay the legs straight side by side.\n- Holding shoulder and hip, roll the person towards you until the stomach clearly faces the ground.\n- Bend the upper arm and upper leg – they support the body.\n- Tilt the head slightly back so that the open mouth faces down.\n- Call 144. Protect from cold, heat and wet, check the breathing again and again.\n\nIf the person is not breathing normally: call 144 at once and start resuscitation. Press 30 times in the middle of the chest, 5–6 cm deep, 100 to 120 times a minute, then give 2 breaths – or without breaths simply keep pressing. If a defibrillator (AED) is there: switch it on and follow its instructions.\n\nThis is best learnt on a course, for example with a Samaritan association."
  ],
  "Wiederbelebung (Herzdruckmassage)": [
   "Resuscitation (chest compressions)",
   "For a person who does not respond and is not breathing normally (no breathing, or only occasional gasping breaths).\n\n- Speak loudly, hold them by the shoulders. No response: shout for help.\n- Call 144 at once, speaker on – the emergency centre can guide you on the phone. Have someone fetch a defibrillator (AED).\n- Lay the person flat on their back, on a hard surface.\n- Put the heel of your hand in the middle of the chest, the other hand on top. Arms straight, shoulders directly above your hands.\n- Press hard and fast: 5–6 cm deep, 100 to 120 times a minute. After each press let the chest come all the way back up. Keep pauses as short as possible.\n- If you have learnt it: after 30 presses give 2 breaths (30:2). If you cannot or do not want to give breaths: keep pressing without a break.\n- When the AED arrives: switch it on and follow its instructions exactly.\n- With several helpers: take turns about every 2 minutes – pressing is tiring, and tired helpers press too shallow. Swap quickly.\n- Keep going until the rescue service takes over or the person breathes normally again. If they breathe again: recovery position, keep watching the breathing.\n\nFor children, press down about a third of the depth of the chest.\n\nThe only mistake is to do nothing. A course (BLS-AED), for example with a Samaritan association, gives you confidence."
  ],
  "Blutungen": [
   "Bleeding",
   "Wounds that bleed heavily: press firmly on the wound at once – with whatever is to hand (clean cloth, dressing, your hand if need be). If possible, hold the bleeding arm or leg up.\n\nWith heavy bleeding call 144 at once or ask someone to do it. Put on a firm pressure bandage and keep pressing until help arrives."
  ],
  "Verbrennungen": [
   "Burns",
   "Cool for at least 10 minutes under running lukewarm water (about 15–20 °C, not ice-cold). Because of the risk of hypothermia, cool only the injured area – this matters especially for children.\n\n- Do not remove clothing that is stuck to the burn.\n- Never put home remedies such as flour, toothpaste or oil on the wound.\n- Then cover with a dry, clean dressing.\n\nFor serious or large burns and for children: call 144. If in doubt, have the wound seen by a doctor."
  ],
  "Verstauchung und Knochenbruch": [
   "Sprains and broken bones",
   "Signs of a fracture: severe pain, swelling, bruising; the arm or leg cannot be moved or lies at an unnatural angle. A sprain often looks similar – if in doubt, treat it like a fracture.\n\n- Move the injured part as little as possible and keep it still – in the position that hurts least.\n- Never straighten or put the bone back yourself.\n- Improvised splint: put two stiff objects (sticks, branches, a rolled-up sleeping mat or newspaper), well padded, along the sides. The splint reaches past the joint above and below the injury. Tie it with a triangular bandage, a bandage or string – not right over the break and not too tight.\n- Leave fingers or toes free: if they become cold, pale, blue or numb, loosen the ties.\n- Support an injured arm against the body with a triangular bandage.\n- Open fracture (wound, bone visible): cover with something sterile, do not push anything in.\n- Sprain or bruise – RICE (in German PECH): rest (keep still), ice (cool it, never directly on the skin, a cloth in between), compression (elastic bandage, not too tight), elevation.\n\nCall 144 if you suspect a fracture of the leg, pelvis or spine, for an open fracture, if the person cannot walk on their own or becomes pale and clammy (shock). In rough terrain: Rega 1414. Pain in the neck or back after a fall: do not move the person, keep the head still, 144."
  ],
  "Kopfverletzung und Schock": [
   "Head injury and shock",
   "After a blow to the head or a fall: let the person sit or lie down and do not leave them alone. A short loss of consciousness, memory gaps, dizziness, nausea or headache point to concussion – have it checked by a doctor.\n\nCall 144 at once if you see these warning signs – even if they only appear hours later (usually within the first 24 hours):\n\n- very drowsy, hard to wake, unconscious\n- headache that gets worse quickly\n- repeated vomiting\n- confusion, trouble speaking, unusual behaviour\n- seizure\n- numbness or weakness in part of the body, problems with seeing, hearing or balance\n\nNeck pain: do not move the head. Unconscious but breathing normally: recovery position. Not breathing normally: resuscitation.\n\nShock: after an accident, heavy blood loss or a severe allergic reaction, the circulation can fail. Signs: pale, cool skin, cold sweat, fast pulse, fast breathing, restlessness or confusion.\n\n- Call 144.\n- Stop any bleeding, lay the person flat.\n- Protect from cold and heat: cover them, insulate them from the ground.\n- Give nothing to eat or drink.\n- Reassure them, do not leave them alone, check breathing and consciousness again and again."
  ],
  "Erste-Hilfe-Set für das Camping": [
   "First aid kit for camping",
   "- Plasters in several sizes, sterile compresses, two gauze bandages, an elastic bandage\n- Disinfectant, tick tweezers or tick card, tweezers, scissors\n- Rescue blanket, disposable gloves, triangular bandage\n- Blister plasters, wound ointment, sun cream, insect repellent\n- Painkillers and your own medicines (enough for a few extra days)\n- Head torch with full batteries, whistle\n\nCheck once a year: expiry dates, replace what has been used."
  ],
  "Gewitter: wie nah ist es?": [
   "Thunderstorm: how close is it?",
   "Count the seconds between lightning and thunder: three seconds are about one kilometre. If you can hear the thunder you are already within reach (less than about 10 km) – look for shelter now. If lightning and thunder are 10 seconds or less apart, there is immediate danger to life. The storm is only over when no thunder has been heard for half an hour.\n\nSafe: solid buildings and closed cars. Not safe: single trees, groups of trees, forest edges, summits, open fields. A tent gives no protection – it is as dangerous as being in the open."
  ],
  "Draussen vom Gewitter überrascht": [
   "Caught outdoors in a thunderstorm",
   "- Get away from summits, single trees, groups of trees and forest edges. A hollow or sunken lane gives some shelter – but not a stream bed (flash floods).\n- Keep about 10 m away from all trees and branches if possible.\n- Crouch down, feet close together, on something insulating if possible (rucksack, sleeping mat).\n- Everyone on their own, spaced apart: at least one metre, better three.\n- Keep away from metal fences; put down bikes and other metal objects.\n- From the tent, move into a car or a building if you can."
  ],
  "Wolken als Wettervorhersage": [
   "Clouds as a weather forecast",
   "These are traditional rules of thumb. They help you watch the sky, but they are not a reliable forecast – the weather app and the air pressure at the top of the chapter belong to it too.\n\n- Mackerel sky in the morning: the weather often changes during the day.\n- Cumulus clouds that already grow tall in the morning: risk of thunderstorms in the afternoon.\n- An anvil on top of a cloud: the storm is here or coming.\n- Cirrus clouds that thicken and turn into a veil: rain often follows within one or two days.\n- A halo round the sun or moon: moisture is coming, often rain."
  ],
  "Föhn und Bise": [
   "Föhn and bise",
   "Föhn: a warm, dry down-slope wind on the north side of the Alps. Very clear views, the mountains look close. Dangers: storm gusts in the föhn valleys (Reuss, Linth, Rhine), forest fire risk, and when it collapses rain often comes quickly. Guy out the tent well.\n\nBise: a cold north-easterly wind on the Swiss Plateau, especially by Lake Geneva and in the Seeland. It feels much colder than the thermometer shows. Pitch the tent with the narrow side into the wind."
  ],
  "Kälte in der Nacht": [
   "Cold at night",
   "Even in summer it gets cold at night in the mountains – about 0.6 °C colder for every 100 metres up, colder still under a clear sky.\n\n- The sleeping mat matters more than the sleeping bag: you lose most heat downwards.\n- Dry clothes for the night, not the sweaty ones from the day.\n- Hat on, eat something before sleeping and have a warm drink, move about a little.\n- A bottle of warm water (tightly closed) in the sleeping bag keeps you warm for hours."
  ],
  "Zecken": [
   "Ticks",
   "In Switzerland there are ticks up to about 2000 m; they can transmit tick-borne encephalitis (TBE) and Lyme disease. All of Switzerland except the canton of Ticino counts as a TBE risk area; vaccination is generally recommended there from the age of 3 – ask your doctor.\n\n- Long trousers, socks over the trouser legs, tick repellent.\n- In the evening check the whole body, including the backs of the knees, groin, armpits, hairline (with children, the head!).\n- Grip a tick at once with fine tweezers, tick tweezers or a tick card right at the skin and pull it straight out with a steady pull. Do not squeeze, no oil, no glue. Then disinfect the spot.\n- Mark the spot and note the date. If it becomes red and spreads over the next weeks (erythema migrans), or if fever and aching limbs follow: see a doctor."
  ],
  "Unterkühlung": [
   "Hypothermia",
   "Someone who is cold for a long time loses more heat than the body can make. Shivering is the body’s heating.\n\n- Protect from further cooling: out of wind and wet, cover up (sleeping bag, rescue blanket, jackets) and insulate from the cold ground (sleeping mat, rucksack, branches).\n- Do not wait too long to call for help – especially in the cold season: 144 or Rega 1414.\n- If the person is confused, very drowsy or unconscious, it is an emergency."
  ],
  "Erfrierungen": [
   "Frostbite",
   "In cold and wind, fingers, toes, nose, ears and cheeks freeze first. Wet clothes, tight shoes and exhaustion make it worse.\n\nRecognising it: the skin turns white or greyish and numb. If the frostbite goes deeper, the skin swells and blisters; very deep, it is hard and cold. People often do not notice it themselves – look at each other’s faces.\n\n- Think of hypothermia first: out of wind and cold, wrap up warm. If the person is awake, give something warm to drink.\n- Rewarm slowly with body heat: cold hands in the armpits, cold feet against another person’s stomach. Where possible, in water that feels pleasantly warm (about 37–39 °C, not hot). Rewarming can hurt a lot.\n- Do not rub, do not rub with snow, do not massage.\n- No direct heat: not by the fire, no heating pad – the person cannot feel it if they get burnt.\n- Do not thaw if the area could freeze again afterwards: refreezing does more damage. Rewarm only in a warm, safe place.\n- Do not burst blisters, cover loosely and dry.\n\nAny frostbite with blisters, a change of colour or numbness needs a doctor. In the mountains: 144 or Rega 1414."
  ],
  "Hitze und Sonne": [
   "Heat and sun",
   "Heatstroke: the skin is hot or flushed, dry or damp; dizziness, vomiting and a raised body temperature can come with it. Heatstroke is life-threatening – call 144 at once.\n\n- Move the person to a cooler place, loosen tight clothing.\n- Put on cool, damp cloths, fan them. If needed, cool faster: cold packs on the neck, armpits, groin, wrists and ankles.\n- If the person is conscious: let them drink cool water in small sips.\n- Prevention: hat, drink a lot, rest in the midday heat, sun protection."
  ],
  "Höhenkrankheit": [
   "Altitude sickness",
   "From about 2400 m above sea level anyone can get altitude sickness – even very fit people. It usually starts 6 to 10 hours after the climb, often in the first night.\n\nSigns: headache, with nausea, loss of appetite, dizziness, tiredness, weakness or poor sleep.\n\nThe most important rule: if you are ill at altitude, do not go higher.\n\n- Mild symptoms: stay at the same height, rest, drink enough – go on only when it has completely passed.\n- If it does not get better or gets worse: go down. 500 to 1000 m lower usually helps quickly.\n- Emergency – go down at once, never alone, and get help (144 / Rega 1414): confusion, unsteady, staggering walk, breathlessness even at rest, a cough with rattling or bubbling, blue lips.\n\nPrevention: climb slowly. Above 3000 m sleep at most about 500 m higher each day and take a rest day every 3 to 4 nights. The height where you sleep matters more than the highest point of the day. In Switzerland this mainly concerns nights in high mountain huts."
  ],
  "Schlangen in der Schweiz": [
   "Snakes in Switzerland",
   "There are eight kinds of snake in Switzerland; only two are venomous: the asp viper and the adder. They live mainly on sunny slopes in the Jura and the Alps; on the Swiss Plateau there are practically none.\n\nVipers have a slit-shaped pupil, the harmless snakes a round one. Colour and pattern vary enormously in every species and are no help in telling them apart. A native snake longer than 90 cm is certainly harmless. But nobody needs to get that close: do not touch, leave the snake a way to escape, or walk calmly past about 2 m away. All snakes are protected in Switzerland.\n\nAfter a bite:\n\n- Keep calm. Take rings and watch off the bitten arm.\n- Disinfect the wound, keep the arm or leg still.\n- Go gently to a doctor or hospital – every bite from a venomous snake needs medical care, even without symptoms. Help: 144, Tox Info 145.\n- Do not tie off, do not cut, do not suck, no ice, no alcohol.\n\nBites are rare and serious cases are the exception; the main danger is an allergic reaction."
  ],
  "Wespen und Bienen": [
   "Wasps and bees",
   "- No hasty movements. Do not leave leftover food and open drinks lying around.\n- Sting: remove the sting as quickly as possible without squeezing the venom sac – push it sideways with a fingernail or a card. Cool it (cold water, cooling gel).\n- Sting in the neck, mouth or throat: call 144 at once – swelling can block the airways.\n- Also call 144 for signs of a severe allergic reaction: rash all over the body, racing heart, dizziness, difficulty breathing. People with allergies always carry their emergency kit."
  ],
  "Blasen an den Füssen": [
   "Blisters on the feet",
   "React early: if you feel a hot, rubbing spot, put a blister plaster on at once, before the blister forms. Do not burst a small blister, protect it with a blister plaster. Good socks (not cotton), broken-in shoes, check the lacing."
  ],
  "Zuerst lesen: die Regeln": [
   "Read this first: the rules",
   "Never eat anything on the strength of this almanac or an app alone. Pictures and descriptions help you learn, but they cannot replace an expert.\n\n- Only eat what you know for certain – “probably” is not enough.\n- Children: nothing from nature goes in the mouth without asking.\n- Always have mushrooms checked at an official mushroom inspection point.\n- Suspected poisoning: Tox Info Suisse at once, phone 145. In a medical emergency: 144.\n- Keep plant parts, mushroom remains, peelings and even vomit – experts can identify the species from them.\n\nMoveEye helps you learn: with “🌿 Identify” in the digital backpack, MoveEye suggests species for a photo. That is a hint for looking things up, not permission to eat."
  ],
  "Bärlauch und seine giftigen Doppelgänger": [
   "Wild garlic and its poisonous look-alikes",
   "Mixing up wild garlic with autumn crocus is a “classic” among poisonings.\n\n- Wild garlic: every leaf has a long, thin stalk and comes out of the ground on its own. Crushed, it smells of garlic.\n- Lily of the valley: two to three leaves wrap round a shared stem. Poisonous (can cause heart rhythm problems).\n- Autumn crocus: three to four fleshy leaves without a stalk wrap round the stem as in a tulip. Very poisonous – depending on the amount it can be deadly for children.\n\nLily of the valley and autumn crocus smell of nothing. But the smell test alone is not enough – so look at every leaf on its own. If a leaf does not smell of garlic: throw it away.\n\nWith autumn crocus the symptoms often only start two to six hours after eating: burning in the mouth, nausea, vomiting, diarrhoea. Then call 145 at once."
  ],
  "Heidelbeere oder Tollkirsche?": [
   "Bilberry or deadly nightshade?",
   "Bilberries grow on low shrubs (up to about 50 cm). The berry is matt and its juice stains strongly.\n\nDeadly nightshade is a perennial plant up to 1.5 m tall. Its black berry is glossy, 10–15 mm across, and sits in a green five-pointed star. It is highly poisonous: a single berry is enough to make a small child ill.\n\nIf a child has eaten an unknown berry: call Tox Info Suisse (145) and identify the plant as exactly as possible – take a twig or a photo.\n\nThere are other poisonous dark berries too. So: only eat what an adult knows for certain – if in doubt, leave it."
  ],
  "Brennnessel": [
   "Stinging nettle",
   "Every child knows the stinging nettle – it stings. That makes it a good plant to start with. Cooked or blanched, the leaves no longer sting.\n\n- Recognising it: upright, square stem, opposite, pointed and coarsely toothed leaves, fine stinging hairs everywhere.\n- Picking: the young, tender shoot tips with the top leaves, while the stems are still soft. With gloves.\n- Preparing: cook like spinach, add to a soup or make a tea from the leaves.\n- Do not pick by paths, along roads, where dogs are walked or on fertilised fields. Wash well (fox tapeworm), ideally cook.\n- Dead-nettles look similar but do not sting. What does not sting is not a stinging nettle – if in doubt, leave it."
  ],
  "Löwenzahn und Sauerklee": [
   "Dandelion and wood sorrel",
   "Dandelion: the young leaves taste slightly bitter and are good in a salad – best picked before flowering. Recognise it by the rosette of deeply toothed leaves, the hollow, leafless stems each with one yellow flower, and the white milky sap. Soaked in cold water, the leaves become milder.\n\nWood sorrel: small, clover-like leaves of three heart-shaped leaflets with a sour, fresh taste. It grows in shady woods. It contains oxalic acid – so only a few leaves to taste, not a whole dish.\n\n- Only pick what you know for certain, not by roads or where dogs are walked.\n- Wash well.\n- If in doubt, do not eat it. Poisoning: Tox Info Suisse 145."
  ],
  "Pilze: nur mit Kontrolle": [
   "Mushrooms: only with a check",
   "Always have mushrooms you have picked checked at an official inspection point before they go in the pan. You find the inspection points near you through VAPKO (vapko.ch).\n\n- Only pick mushrooms you know.\n- Carry them airily in an open basket.\n- Do not eat raw mushrooms.\n\nThe death caps and their relatives are especially dangerous. The death cap has a pale to olive-green cap, white gills, a white ring on the stem and at the bottom a bulb in a skin-like sac. It is mistaken for button mushrooms.\n\nThe treacherous part: after eating, nothing happens for a long time. The symptoms (violent vomiting and diarrhoea) usually begin only after 6 to 15 hours; then things seem to get better while the liver and kidneys fail. So act at once at the slightest suspicion: call 145, keep mushroom remains and peelings – and everyone who ate some must go to hospital too, even if they feel nothing."
  ],
  "Wie viel Wasser braucht man?": [
   "How much water do you need?",
   "About 2–3 litres per person per day to drink, much more in heat or with exertion. Plus water for cooking and washing up. Dark urine means: drink more."
  ],
  "Wasser aus Bach und See": [
   "Water from streams and lakes",
   "Even clear mountain water can contain germs (cows and wild animals higher up). To make it safe:\n\n- Boil: bring the water to a rolling boil. At high altitude boil a little longer.\n- Filter: a water filter with fine pores holds back bacteria and parasites, but usually not viruses.\n- Tablets (chlorine or chlorine dioxide): keep to the contact time on the packet.\n\nPour cloudy water through a cloth first, or let it stand so the dirt settles. Springs are usually better than streams, streams better than standing pools."
  ],
  "Wasser finden": [
   "Finding water",
   "- Green, lush vegetation and hollows in the ground point to water.\n- In the evening, birds and animal paths often lead to water.\n- Fountains in villages and on alpine pastures: respect “Not drinking water”.\n- In the morning: soak up dew from the grass with a cloth and wring it out (treat it all the same)."
  ],
  "Bevor du ein Feuer machst": [
   "Before you light a fire",
   "First: is there a fire ban? In dry spells the cantons ban fires in and near forests – this also applies to barbecue sites. Information: the canton’s website, MeteoSwiss (forest fire danger), signs on the spot.\n\n- Only on existing fireplaces or with the landowner’s permission.\n- At least 10 m away from tents, trees and dry grass.\n- Have water or sand ready to put it out.\n- No fire in strong wind."
  ],
  "Ein Feuer aufbauen": [
   "Building a fire",
   "Fire needs three things: fuel, heat and air.\n\n- Tinder: dry grass, birch bark, pine cones, cotton wool with a little petroleum jelly.\n- Kindling: thin, dry twigs, from matchstick to finger thick. Dead branches still on the tree are drier than those on the ground.\n- Firewood: arm-thick, added only when the kindling burns well.\n\nBuild it as a tepee (tinder in the middle, twigs leaning over it) – it catches quickly. A log cabin (wood stacked crosswise) gives even embers for cooking. In a star fire thick branches lie like spokes round the embers and are pushed in as they burn: economical for long evenings. Light it from the windward side."
  ],
  "Feuer richtig löschen": [
   "Putting a fire out properly",
   "Pour water on, stir with a stick, more water – until nothing hisses any more and everything is cold (hold your hand over it). Embers can smoulder under the ash for days and flare up again in the wind. Never leave a fire unattended."
  ],
  "Feuer ohne Streichhölzer": [
   "Fire without matches",
   "- Fire steel: strike sparks onto very fine, dry tinder. Works when wet too.\n- Battery and steel wool: hold the terminals of a 9-volt battery against fine steel wool – it glows at once.\n- Magnifying glass or spectacle lens in strong sun.\nPractise at home before you need it."
  ],
  "Norden finden mit der Sonne": [
   "Finding north with the sun",
   "Around midday (in Switzerland about 1:30 pm in summer, 12:30 pm in winter) the sun is in the south. In the morning it is in the east, in the evening in the west.\n\nWith an analogue watch: point the hour hand at the sun. Halfway between the hour hand and the 1 (summer time) or the 12 (winter time) is south.\n\nWith a stick: push a stick upright into the ground and mark the tip of its shadow with a stone. After about 20 minutes mark the new shadow tip. The line from the first to the second stone runs from west to east."
  ],
  "Norden finden in der Nacht": [
   "Finding north at night",
   "Look for the Plough (seven bright stars like a saucepan). Extend the line between the two back stars of the “pan” five times – there is the Pole Star, a star that is not particularly bright. It is almost exactly in the north and does not move all night."
  ],
  "Karte und Handy": [
   "Map and phone",
   "- Download the map of the area beforehand (e.g. the swisstopo app – it also shows hiking trails and works offline).\n- Remember striking landmarks: summits, lakes, church towers, roads.\n- A note with the emergency numbers and the campsite address belongs in your rucksack – in case the battery is flat.\n- Lost? Stop, think, go back to the last known point. In fog, do not carry on into the unknown."
  ],
  "Kompass: Karte einnorden und Marschzahl": [
   "Compass: setting the map and taking a bearing",
   "With a map and compass you can find your direction without a phone and without the sun. It is easiest with a baseplate compass (clear plate with a turning dial).\n\nSetting the map – lay it so that it matches the landscape:\n\n- Lay the compass flat on the map, its long edge along a vertical grid line.\n- Turn map and compass together until the red needle, parallel to these lines, points to the top edge of the map (north).\n- Now every path on the map runs in the same direction as outside.\n\nBearing – take a direction from the map and follow it:\n\n- Lay the edge of the baseplate on the map so that it runs from where you are to the goal; the direction arrow points to the goal.\n- Turn the dial until its north lines are parallel to the map grid and the N points to the top edge of the map. Read the number of degrees on the dial: that is the bearing.\n- Hold the compass level in front of your stomach and turn round until the red needle lies exactly in the north arrow of the dial. The direction arrow now shows the way to walk.\n- Aim at a clear point in that direction (tree, rock), walk to it, aim again.\n\nDeclination: the needle points to magnetic north, not exactly to map north. In Switzerland the difference is currently about 3° to the east – usually negligible for hiking (about 50 m over 1 km). Phones, knives, metal and power lines deflect the needle: keep them away."
  ],
  "Wanderzeit rechnen": [
   "Working out walking time",
   "Rule of thumb of Swiss Hiking Trails:\n\n- 4 km of path: 1 hour.\n- Plus 1 hour for every 400 m of ascent.\n- Plus 1 hour for every 800 m of descent.\n\nAdd the three times together. Example: 10 km, 600 m up, 400 m down: 2 h 30 + 1 h 30 + 30 min = 4 h 30.\n\nThis is pure walking time without breaks. With children, a heavy rucksack, in snow or off the path, allow much more. A group is as fast as its slowest member.\n\nThe yellow signposts calculate more precisely, with a federal formula (4.2 km an hour on the flat, plus an amount depending on the gradient up and down). MoveEye works out the walking time of routes on the map with the same kind of formula. Compare your time with the signposted one after a few signposts – then you know whether you are faster or slower.\n\nTurnaround time: decide before you start when you will turn back at the latest, so that you are back before dark."
  ],
  "Den Zeltplatz wählen": [
   "Choosing a tent pitch",
   "- Slightly raised, not in a hollow (cold air and water collect there).\n- Not under dead branches or single tall trees.\n- Away from stream beds – after a thunderstorm a stream can swell within minutes.\n- Entrance away from the wind, tent with the narrow side to the wind.\n- Wild camping is regulated differently in each canton in Switzerland and is forbidden in nature reserves and wildlife rest areas. Above the tree line it is often tolerated for one night – ask first."
  ],
  "Hochwasser und Steinschlag beim Zeltplatz": [
   "Floods and rockfall at the campsite",
   "The most beautiful spot by the stream is often the most dangerous. A thunderstorm higher up the valley can make a stream swell within minutes – even if it is not raining at the tent at all.\n\n- Never camp in a stream bed, on gravel banks or just above the water. Rather well above the stream, with an escape route upwards.\n- Washed-up wood, grass caught in bushes and bare gravel show how high the water has already been.\n- Avoid alluvial fans: the fan-shaped scree at the foot of a steep side stream. In heavy rain debris flows come down there – mud and stones, with almost no warning.\n- Warning signs: the water suddenly turns cloudy or brown, rises, carries wood; rushing or rumbling upstream. Then get away from the stream at once, sideways up the slope – do not flee along the stream.\n- Do not camp below rock faces, in gullies or at the foot of scree slopes: stones fall mainly in rain, thaw and frost. Fresh, pale stones without lichen and impact marks in the ground show that stones come down here.\n- Not under dead trees or dry branches – wind and wet break them.\n- Before the night, check the weather forecast and the thunderstorm and severe weather warnings."
  ],
  "Notunterkunft: Blache oder Tarp spannen": [
   "Emergency shelter: pitching a tarp",
   "A tarp with eyelets and a few cords quickly gives shelter from rain, wind and sun – as an emergency shelter or as a porch.\n\n- A-frame (roof): tie a cord tightly between two trees, at about hip height. Lay the tarp over it in the middle, pull both sides down at an angle and fix them with pegs or stones. Keeps the rain off well; it is best to let the wind hit one of the narrow ends.\n- Lean-to: one edge high on the cord or on two sticks, the other edge low on the ground. The low side faces the wind (the windward side), the open side away from it – there you sit sheltered.\n- Guy out the corners with taut-line hitches (see the chapter “Knots”) so that you can tighten them again – wet fabric stretches.\n- Pitch it steep enough for the rain to run off and so that no pools of water form.\n- Insulate underneath: sleeping mat, rucksack, dry branches or leaves. The ground cools you more than the air.\n- Not in a hollow and not under dry branches (see “Choosing a tent pitch”).\n\nPractise putting it up once at home – in wind and rain everything takes longer."
  ],
  "Toilette und Abfall draussen": [
   "Toilet and rubbish outdoors",
   "If you spend the night outdoors, you take everything back with you – even what you would rather not carry.\n\n- Go to the toilet at least 60–70 m (about 70 big steps) away from streams, lakes, springs, paths and the camp.\n- Dig a hole 15–20 cm deep with a small trowel. Afterwards fill it in with the soil you dug out.\n- Do not leave toilet paper behind and do not burn it (fire risk): take it with you in a sealed bag. Always take wipes, pads and tampons with you.\n- Where you cannot dig (rock, snow, frozen ground): take everything with you in a bag.\n- Wash up and brush your teeth well away from water too, with little soap; scatter the washing-up water, do not pour it into the stream.\n- Rubbish: take everything back, including food scraps, orange peel and cigarette ends – they rot slowly and attract animals.\n- If there is a toilet (campsite, hut, car park): use it."
  ],
  "Essen und Tiere": [
   "Food and animals",
   "Foxes, martens, badgers, crows and wild boar find any food.\n\n- Never leave food or rubbish in the tent, but in the car or tightly closed and hung up high.\n- Clear away rubbish every evening.\n- Never feed animals – they lose their shyness and become a problem.\n- Martens like to bite cables in the engine: a scent repellent or marten protection helps, MoveEye reports them at night."
  ],
  "Wolf, Bär, Luchs": [
   "Wolf, bear, lynx",
   "The wolf is back in many regions of Switzerland, occasional bears from Italy roam through Graubünden, and the lynx lives in the Jura and the Alps. They are very rarely dangerous to people.\n\n- Meeting a wolf: stand still, make yourself noticed (speak loudly, make yourself big), withdraw slowly. Do not run, do not feed it. Dogs on the lead.\n- Meeting a bear: speak calmly, back away slowly, give it room, never get between a mother and her cubs. Do not run away, do not climb trees.\n- Report sightings: the canton’s game wardens."
  ],
  "Herdenschutzhunde und Kühe": [
   "Livestock guardian dogs and cows",
   "On alpine pastures, guardian dogs protect the sheep. Stay calm, keep your distance, go round the flock, do not walk towards the dog, push your bike.\n\nSuckler cows defend their calves. Do not get between cow and calf, dog on a short lead – if the cow attacks, let the dog go. Walk past slowly and calmly, at a distance."
  ],
  "Im Schnee übernachten": [
   "Spending the night in the snow",
   "A winter night in a tent is wonderful – if your sleeping bag and mat suit the cold.\n\n- Sleeping bag: the label gives temperatures according to the standard (EN 13537 or ISO 23537). What counts is the comfort rating (“Comfort”): down to this temperature you sleep warm enough. The limit (“Limit”) means: curled up and cold. The extreme rating is only for survival. Choose a comfort rating a few degrees below the expected night temperature.\n- Sleeping mat: the R-value says how well it insulates from the ground – the higher, the warmer. On snow you need a high R-value (about 4 to 5 or more). Two mats on top of each other: the R-values add up.\n- Condensation: breath and body give off a lot of moisture during the night. Leave the vents open, do not breathe into the sleeping bag, shake the frost off the inside of the tent in the morning before it melts. Dry the sleeping bag during the day.\n- Warm bottle: a tightly closed bottle of hot water, put in a sock, warms the sleeping bag – and in the morning the water is not frozen.\n- Take your boots into the tent in a bag, keep the gas canister warm overnight – gas burns badly in the cold.\n- Eat and drink something warm in the evening, move about a little before lying down, dry clothes and a hat for the night.\n- Stamp the pitch firm, build a snow wall as a windbreak, replace pegs with snow anchors or buried bags. Never on an avalanche slope or below one (see “Avalanches”)."
  ],
  "Lawinen": [
   "Avalanches",
   "Away from pistes and marked trails, avalanches are the greatest danger in winter.\n\n- Before every outing read the SLF avalanche bulletin – at slf.ch or in the White Risk app (SLF and Suva). It comes out every evening, in winter with an update in the morning.\n- Five danger levels: 1 low, 2 moderate, 3 considerable, 4 high, 5 very high. Level 3 “considerable” is already critical: it applies on about half of all winter days, and about three in ten avalanche victims die at this level.\n- Without avalanche training: stay on open pistes, marked winter walking trails and snowshoe routes, and respect closures. Even there, do not rest or camp below steep slopes.\n- Steep slopes from about 30° are especially dangerous – the slopes above you count too.\n- Alarm signs: fresh avalanches, “whumpf” sounds, cracks in the snow cover, lots of new snow or strong wind in the last few days, rapid strong warming.\n- If you go off-piste: everyone with a transceiver, shovel and probe – and with practice. Without practice the equipment is of little use. The SAC and mountain schools run courses.\n\nAvalanche accident: call Rega 1414 (in Valais 144) or 112 at once, then search yourself at once – the first minutes count."
  ],
  "Kälte-Biwak und Schneeloch (nur im Notfall)": [
   "Cold bivouac and snow hole (emergencies only)",
   "If you cannot go on because of weather, darkness or an injury, a sheltered spot matters more than any step in the wrong direction.\n\n- First raise the alarm (144 / Rega 1414 / 112) while the battery lasts. Then save battery and keep the phone warm on your body.\n- Out of the wind: behind a boulder, in the forest, in a hollow out of the wind – but never on an avalanche slope or below one.\n- Insulation from below matters most: sit on your rucksack, mat or branches, never directly on the snow.\n- Put on everything you have, hat and hood on, rescue blanket round your body, huddle together.\n- A snow hole in deep snow protects from wind. Keep the hole small, the entrance lower than where you sit, poke an air hole in the roof with a stick and keep it open. Digging makes you wet and tired – a proper snow cave needs practice, a shovel and a lot of time.\n- No alcohol – it only seems to warm you.\n\nYou can practise this on a course (SAC, mountain schools) – in an emergency there is no time to learn."
  ],
  "Spuren lesen": [
   "Reading tracks",
   "Tracks are easiest to see in snow, damp sand, mud by the path and on river banks. In the morning, in low light, the prints are clearest.\n\n- Put something next to them for comparison (pocket knife, coin) and photograph from above.\n- Measure the length and width of a print and the distance between steps.\n- Look at the whole trail, not just one print: how are the prints arranged?\n- Count the toes: four (dog, fox, cat, hare) or five (badger, marten)?\n\nWhat did my camera see? MoveEye records animals at night – compare the track in the morning with the recordings."
  ],
  "Fuchs, Hund oder Wolf?": [
   "Fox, dog or wolf?",
   "All three leave four toe pads with claws and a clearly visible main pad – and they are hard to tell apart.\n\nFox: the print is 5–6 cm long and narrower than a dog’s; the two middle toe pads lie fully in front of the side ones. At a steady trot the fox walks “in a line”: it puts its hind feet exactly into the prints of its front feet, so the trail looks like a string of beads.\n\nDog: very different sizes depending on the breed, the print is less elongated.\n\nWolf: 6–11 cm long.\n\nA single print is never enough to identify. If you think you have found a wolf track, photograph it with something for scale and ask the canton’s game wardens."
  ],
  "Dachs und Marder": [
   "Badger and marten",
   "Badger: five toes almost in a row, in front of them the marks of the strong digging claws. 5–10 cm long; the heel does not show. In the trail the prints point slightly inwards.\n\nMarten: five toes, 3–7 cm long. Because martens move in bounds, their prints often lie in pairs side by side (paired bounds)."
  ],
  "Reh und Wildschwein": [
   "Roe deer and wild boar",
   "Roe deer: two hooves lying roughly parallel, usually under 5 cm long. When walking calmly the hind hoof steps into the print of the front hoof; when fleeing the hind legs land in front of the front legs.\n\nWild boar: behind the two hooves two smaller toes, the dewclaws, also leave marks."
  ],
  "Hase": [
   "Hare",
   "The track is unmistakable: the much longer hind legs are put down in pairs in front of the shorter front legs. The prints form a Y, and the trail points in the direction of the two long prints.\n\nBelow about 800 m it is usually a brown hare, above about 1500 m usually a mountain hare."
  ],
  "Spannknoten für Zeltleinen": [
   "Taut-line hitch for tent lines",
   "With the taut-line hitch you can tighten a tent line again: it slides by hand and grips as soon as the line takes the strain.\n\nPut the line round the peg. With the loose end make two turns round the taut line, inside the loop. Then next to them on the outside – on the tent side – a half hitch the same way round: once more round the line and the end through between the taut line and its own rope. Pull tight.\n\nOn a smooth or stiff line this knot can slip – then add one more turn and check it after tightening.\n\nThere are several similar variants; the drawing shows the version widely used by scouts (number 1855 in Ashley’s book of knots)."
  ],
  "Palstek": [
   "Bowline",
   "A fixed loop that does not tighten and is easy to undo.\n\nTo remember it: “The snake comes out of the pond, goes round the tree and back into the pond.” Pond = a small loop in the line, snake = the loose end, tree = the standing line.\n\nImportant: the pond must lie so that the part running on to the big loop lies on top of the standing line – otherwise there is no knot.\n\nThe bowline can work loose when there is no load on it. On its own it is not enough to secure people."
  ],
  "Mastwurf": [
   "Clove hitch",
   "For tying to a round post or branch. With the end of the rope: once round the post, cross diagonally over the first turn, round once more and tuck the end under the diagonal.\n\nQuick to tie but not very secure: with changing pull and on square posts it can slip or come undone. For anything important, back it up with two half hitches round the standing line."
  ],
  "Achterknoten": [
   "Figure-eight knot",
   "The stopper knot for the end of a rope: it stops a rope slipping through an eyelet. It jams less than a simple overhand knot and is usually easier to undo.\n\nMake a loop, take the loose end once right round the standing line and push it through the loop from the front. Finished, it looks like an 8."
  ],
  "Kreuzknoten": [
   "Reef knot",
   "A binding knot for tying up and packing: bandage, triangular bandage, parcel, shoelaces. Two half knots on top of each other, the second the other way round: “left over right, then right over left”. Tied correctly it lies flat, and the loose ends lie parallel to the standing parts.\n\nCareful: the reef knot is not a safe knot for joining two ropes. With ropes of different thickness it tends to capsize, and it can come undone – never hang on it or secure anything heavy with it.\n\nIf it looks round and the ends stick out at an angle, it is a “granny knot” (both half knots the same way round): it can slip under load. Undo it and tie it again."
  ],
  "Prusik": [
   "Prusik",
   "A friction hitch: a loop of thin cord is wrapped round a thicker rope. Under load it grips, unloaded it slides. Handy for tensioning a tarp on a ridge line or hanging something on a rope.\n\nPut the loop round the rope with a girth hitch, then once more round and through its own loop again – two wraps. A third gives more grip. The cord must be clearly thinner than the rope (for a 10 mm rope, for example, 4 to 6 mm), or the knot will not hold.\n\nClimbing and belaying people is learnt on a course – not from an almanac."
  ],
  "Zimmermannsschlag": [
   "Timber hitch",
   "For pulling and dragging logs and branches. It tightens under load and almost undoes itself without load – so it only holds as long as there is pull on it.\n\nPut the rope once round the log, take the loose end round the standing line and then wrap it at least three times round itself."
  ],
  "Fuhrmannsknoten (Trucker-Knoten)": [
   "Trucker’s hitch",
   "A pulley made of rope, for tensioning a line really tight or lashing down a load.\n\n- Tie the line to the first point.\n- Knot a fixed loop into the line – for example a figure-eight on the doubled line. After a hard pull it can be stuck.\n- Take the loose end round the second anchor point (eye, hook) and back through the loop.\n- Pull on the end: in theory the pulley saves two thirds of the force; because of friction the gain is much smaller.\n- Keep the tension and secure with two half hitches round the taut line: each time round the line and through the loop that forms.\n\nNot for rope bridges or anything people hang on: the friction in the loop can damage the rope. For loads on vehicles use certified lashing straps."
  ],
  "Was ins Taschenmesser gehört": [
   "What a pocket knife needs",
   "Blade, saw, scissors, can opener, awl, tweezers. A pocket knife with a saw replaces many tools outdoors. Always cut away from your body and close the knife after use."
  ],
  "Das Sommerdreieck": [
   "The Summer Triangle",
   "In summer, high in the south in the evening, there is a large triangle of three bright stars: Vega (Lyra), Deneb (Cygnus) and Altair (Aquila). Under a dark sky the Milky Way runs right through this triangle."
  ],
  "Kassiopeia und der Grosse Wagen": [
   "Cassiopeia and the Plough",
   "Cassiopeia looks like a big W and lies on the other side of the Pole Star from the Plough. When one is low, the other is high – together they always lead you to the Pole Star."
  ],
  "Sternschnuppen": [
   "Shooting stars",
   "In mid-August (Perseids) and mid-December (Geminids) there are the most shooting stars – on a dark night up to one a minute. Best after midnight, lying down, without a torch. The eyes need about 20 minutes to get used to the dark – red light disturbs them least."
  ],
  "Die Internationale Raumstation sehen": [
   "Seeing the International Space Station",
   "The ISS looks like a very bright star that crosses the sky in a few minutes without blinking. It can only be seen at dusk or dawn, while it is still lit by the sun. Apps and the websites of the space agencies show the times."
  ],
  "Mond: zunehmend oder abnehmend?": [
   "Moon: waxing or waning?",
   "From new moon to new moon takes about 29.5 days.\n\n- Waxing: the right-hand side is lit. It is in the sky in the evening; the thin crescent sets early in the evening.\n- Full moon: it rises at sunset and shines all night – bright enough to walk without a torch, but bad for stars.\n- Waning: the left-hand side is lit. It only rises after midnight and is still in the sky in the morning.\n- New moon: invisible – the darkest nights, best for the Milky Way.\n\nMemory aid (from German): the moon “lies”. If it looks like a C, it is not growing (Latin “crescere”) but shrinking. If a line would turn it into a D, it is waxing.\n\nHow the moon stands tonight is shown by “Tonight” at the top of the chapter."
  ],
  "Planeten am Nachthimmel": [
   "Planets in the night sky",
   "Planets look like bright stars but hardly twinkle – their light is steady. They wander slowly through the constellations of the zodiac, roughly along the same path as the sun and the moon.\n\n- Venus: after the moon the brightest light in the night sky. It is never far from the sun: either after sunset in the west (“evening star”) or before sunrise in the east (“morning star”) – never in the middle of the night.\n- Jupiter: very bright, yellowish white, often visible all night. With binoculars held steady you can see up to four little dots next to it: its large moons.\n- Saturn: steady and yellowish, less bright than Jupiter. You need a small telescope for the rings.\n- Mars: clearly reddish. Every two years or so it comes close to Earth and is then very bright; in between it is unremarkable.\n- Mercury: so close to the sun that you only rarely see it, low in the twilight.\n\nWhich planets are where and when changes from month to month – a star map app or a sky calendar shows it."
  ],
  "Der Drache vom Pilatus": [
   "The dragon of Mount Pilatus",
   "They say that dragons once lived in the caves of Mount Pilatus. A cooper from Lucerne who was looking for wood in autumn fell into a gorge and landed right between two dragons. They did him no harm – all winter he lived with them and, like them, licked the salty water from the rocks.\n\nIn spring the dragons spread their wings and flew away. The cooper held on to the tail of the last one and was carried out of the gorge. At home he told everything, but died soon afterwards. From his coat, it is said, a vestment was made for the church.\n\nLater a farmer found a “dragon stone” that is said to have fallen from the sky – today it is in the Natural History Museum in Lucerne. (Retold from an old legend of Central Switzerland.)"
  ],
  "Die Teufelsbrücke": [
   "The Devil’s Bridge",
   "In the Schöllenen gorge near Andermatt the people of Uri wanted to build a bridge over the wild Reuss – but every one collapsed. Then the Devil appeared and promised a bridge that would hold. His price: the soul of the first to cross it.\n\nThe people of Uri agreed. When the bridge was finished, they sent a billy goat across first. The Devil was furious, seized a rock as big as a house and wanted to smash the bridge. But an old woman scratched a cross into the rock, and the Devil could no longer hold it – it fell into the valley.\n\nThe “Devil’s Stone” still lies near Göschenen today. (Retold from the legend of Uri.)"
  ],
  "Das Vrenelisgärtli": [
   "Vreneli’s little garden",
   "High up on the Glärnisch in the canton of Glarus there is a small snowfield that does not melt even in summer. The people of Glarus call it the “Vrenelisgärtli”, Vreneli’s little garden.\n\nThey say that a girl called Vreneli had set her heart on making a garden right at the top of the mountain – higher than every other garden in the land. Nobody could talk her out of it. She packed seeds and a hoe, took a big cabbage leaf as an umbrella and climbed up.\n\nAt the top it began to snow, thicker and thicker, day and night. Vreneli never came back down to the valley. The snow covered her garden, and up there it still lies today. If you look up on a clear day, you can see the little white garden shining. (Retold from the Glarus legend.)"
  ],
  "Die Härdmandli": [
   "The Härdmandli",
   "In the valleys of the Bernese Oberland, they say, little people once lived in the rocks: the Härdmandli. They were hardly taller than a child, had long beards and wore coats down to the ground.\n\nAt night they came secretly to the farmers. They helped with the haymaking, milked the cows, brought back lost goats and tidied everything up by morning. To thank them, people put a little bowl of milk outside the door in the evening.\n\nThere was only one thing they did not like: being watched. A curious shepherd boy wanted to know why their coats were so long. One evening he scattered ash on the path. In the morning he saw tiny prints in it like goose feet – and laughed out loud. The Härdmandli heard him.\n\nFrom then on they never came again. If you walk past a rock face on a quiet evening today, you may still hear a soft rustling. (Retold from legends of the Bernese Oberland.)"
  ],
  "Die Blüemlisalp": [
   "The Blüemlisalp",
   "Where the glaciers of the Blüemlisalp shine above the Kander valley today, there is said to have once been an alpine pasture with the richest grass in the whole land. The herdsman up there grew rich – and proud.\n\nHe paved the path to his hut with big wheels of cheese, so that his sweetheart would not get dirty feet. But to his old mother, who lived poor in the valley and asked him for a little milk, he gave only sour milk with sand in it.\n\nThen a storm came up such as nobody had ever seen. It snowed and snowed, ice covered the lovely pasture – and it never melted again. The flower meadows became glaciers.\n\nThat is how people once explained why up there, where the name speaks of flowers (“Blüemli”), there is eternal ice today. (Retold from the legend of the Bernese Oberland.)"
  ],
  "Warum Füchse in der Nacht bellen": [
   "Why foxes bark at night",
   "If you camp at the edge of a forest, you sometimes hear a hoarse, almost screaming bark in the night. Those are foxes. In winter, in the mating season, they call to each other over long distances. In summer you hear the young playing outside the den and talking in short calls.\n\nFoxes are curious and come close to tents if there is a smell of food – MoveEye then sees them as a small, warm shape in the thermal image. They are not dangerous; at most they steal shoes or the sausage from the table."
  ],
  "Glühwürmchen": [
   "Glow-worms",
   "On warm June nights little green lights glow at forest edges and in gardens: glow-worms. They are beetles; the females sit glowing in the grass, the males fly above looking for them. The light is made without heat – with almost no loss of energy.\n\nArtificial light stops them finding their partners. So: when you see glow-worms, switch off the lamps and simply watch."
  ]
 },
 "w": {
  "Die wichtigsten Nummern.": "The most important numbers.",
  "Sanität": "Ambulance",
  "Euro-Notruf": "European emergency",
  "Polizei": "Police",
  "Feuerwehr": "Fire brigade",
  "Tox Info (Gift)": "Tox Info (poison)",
  "Alpines Notsignal: Pfiff, Lichtblitz oder Ruf.": "Alpine distress signal: whistle, flash of light or shout.",
  "Notsignal: 6 Zeichen pro Minute": "Distress: 6 signals a minute",
  "1 Minute": "1 minute",
  "1 Minute Pause, wiederholen": "1 minute pause, repeat",
  "Antwort: 3 Zeichen pro Minute": "Answer: 3 signals a minute",
  "= «Verstanden»": "= “Understood”",
  "Zeichen für den Helikopter: ruhig stehen bleiben, nicht winken.": "Signals for the helicopter: stand still, do not wave.",
  "Y = Ja, Hilfe!": "Y = Yes, help!",
  "N = Nein": "N = No",
  "1. Den Arm, der dir zugewandt ist, rechtwinklig abspreizen (Blick von oben).": "1. Move the arm nearest to you out at a right angle (seen from above).",
  "naher Arm:": "near arm:",
  "rechtwinklig abspreizen": "out at a right angle",
  "(du kniest auf dieser Seite)": "(you kneel on this side)",
  "2. Den anderen Arm auf die Brust legen, die Beine gestreckt nebeneinander.": "2. Put the other arm on the chest, legs straight side by side.",
  "anderer Arm auf die Brust": "other arm on the chest",
  "Beine gestreckt": "legs straight",
  "nebeneinander": "side by side",
  "3. An Schulter und Hüfte fassen und die Person zu dir drehen.": "3. Take hold of shoulder and hip and roll the person towards you.",
  "an Schulter und Hüfte": "at shoulder and hip",
  "zu dir drehen": "roll towards you",
  "4. Oberen Arm und oberes Bein anwinkeln, Kopf leicht nach hinten, Mund nach unten.": "4. Bend the upper arm and upper leg, head tilted slightly back, mouth facing down.",
  "oberer Arm und oberes Bein angewinkelt": "upper arm and leg bent",
  "Kopf nach hinten, Mund nach unten": "head back, mouth down",
  "Starke Blutung: drücken, hochhalten, Hilfe rufen.": "Heavy bleeding: press, raise, call for help.",
  "fest auf": "press hard",
  "die Wunde": "on the wound",
  "drücken": "",
  "wenn es": "if",
  "geht:": "possible:",
  "hochhalten": "raise",
  "Druck-": "pressure",
  "verband,": "bandage,",
  "144 anrufen": "call 144",
  "Verbrennung: kühlen – und was nicht auf die Wunde gehört.": "Burn: cool it – and what does not belong on the wound.",
  "nur die verletzte": "only the injured",
  "Stelle": "area",
  "mind. 10 Min.": "at least 10 min",
  "handwarmes,": "lukewarm",
  "fliessendes": "running",
  "Wasser": "water",
  "Mehl": "flour",
  "Öl": "oil",
  "Zahn-": "tooth-",
  "pasta": "paste",
  "Wo man sicher ist – und wo nicht.": "Where you are safe – and where not.",
  "Füsse zusammen,": "feet together,",
  "in die Hocke": "crouch",
  "Auto,": "car,",
  "festes Haus": "solid building",
  "Bäume,": "trees,",
  "Waldrand": "forest edge",
  "Gipfel,": "summit,",
  "freies Feld": "open field",
  "Zelt": "tent",
  "etwas Schutz: Mulde,": "some shelter: hollow,",
  "Hohlweg": "sunken lane",
  "In die Hocke, Füsse eng zusammen.": "Crouch down, feet close together.",
  "Erfahrungsregeln zu hohen Wolken.": "Rules of thumb for high clouds.",
  "Federwolken": "Cirrus clouds",
  "werden dichter:": "get thicker:",
  "oft bald Regen": "often rain soon",
  "Hof um Sonne oder Mond": "Halo round the sun or moon",
  "Feuchtigkeit kommt": "moisture is coming",
  "Schäfchenwolken": "Mackerel sky",
  "am Morgen: oft Umschwung": "in the morning: often a change",
  "Quellwolken: wachsen sie hoch, droht ein Gewitter.": "Cumulus clouds: if they grow tall, a thunderstorm threatens.",
  "Schönwetter": "Fair weather",
  "wächst hoch": "grows tall",
  "Amboss = Gewitter": "Anvil = thunderstorm",
  "Quellwolken (Cumulus)": "Cumulus clouds",
  "schon am Vormittag hoch:": "tall in the morning already:",
  "Gewitter am Nachmittag": "thunderstorm in the afternoon",
  "Zecke entfernen: fassen, gerade ziehen, danach desinfizieren.": "Removing a tick: grip, pull straight out, then disinfect.",
  "nah an der Haut fassen, gerade ziehen": "grip close to the skin, pull straight",
  "quetschen": "squeeze",
  "Öl, Leim": "oil, glue",
  "abwarten": "wait",
  "Hitze und Kälte: das Wichtigste auf einen Blick.": "Heat and cold: the essentials at a glance.",
  "Hitze": "Heat",
  "an einen": "to a",
  "kühlen Ort": "cool place",
  "feuchte Tücher,": "damp cloths,",
  "fächeln": "fan",
  "kleine Schlucke": "small sips",
  "Hitzschlag: sofort 144": "Heatstroke: call 144 at once",
  "Kälte": "Cold",
  "aus Wind": "out of wind",
  "und Nässe": "and wet",
  "zudecken": "cover up",
  "vom Boden": "insulate",
  "isolieren": "from the ground",
  "früh alarmieren": "call for help early",
  "Vipern und Nattern unterscheiden sich an der Pupille – aber so nah geht man nicht heran.": "Vipers and harmless snakes differ in the pupil – but you do not go that close.",
  "Viper: giftig": "Viper: venomous",
  "Pupille ein Schlitz": "slit pupil",
  "Natter: harmlos": "Grass snake: harmless",
  "Pupille rund": "round pupil",
  "Farbe und Muster täuschen.": "Colour and pattern deceive.",
  "Im Zweifel: Abstand halten.": "If in doubt: keep your distance.",
  "Drei Wege zu sicherem Trinkwasser.": "Three ways to safe drinking water.",
  "abkochen": "boil",
  "filtern": "filter",
  "Tabletten": "tablets",
  "Einwirkzeit!": "contact time!",
  "keine Viren": "no viruses",
  "Eine sichere Feuerstelle.": "A safe fireplace.",
  "Steinkreis, Boden frei, nie allein lassen": "stone ring, bare ground, never leave it alone",
  "Drei Arten, das Holz zu schichten.": "Three ways to stack the wood.",
  "Pyramide": "Tepee",
  "brennt": "lights",
  "schnell an": "quickly",
  "Sternfeuer": "Star fire",
  "sparsam,": "economical,",
  "nachschieben": "push in",
  "Pagodenfeuer": "Log cabin fire",
  "Glut zum": "embers for",
  "Kochen": "cooking",
  "Mit der Zeigeruhr (Beispiel: 16 Uhr Winterzeit).": "With an analogue watch (example: 4 pm, winter time).",
  "(Sommerzeit: 1)": "(summer time: 1)",
  "Sonne": "Sun",
  "Süden": "South",
  "Norden": "North",
  "Stundenzeiger": "hour hand",
  "zur Sonne, Mitte": "to the sun, halfway",
  "zur 12 = Süden": "to 12 = south",
  "Mit einem Stock und seinem Schatten.": "With a stick and its shadow.",
  "Stock (von oben)": "stick (from above)",
  "1. Schattenspitze": "1st shadow tip",
  "West": "West",
  "2. nach 20 Min.": "2nd after 20 min",
  "Ost": "East",
  "Nord": "North",
  "Vom Grossen Wagen zum Polarstern; die Kassiopeia liegt gegenüber.": "From the Plough to the Pole Star; Cassiopeia lies opposite.",
  "Polarstern": "Pole Star",
  "= Norden": "= north",
  "Grosser Wagen": "Plough",
  "5 × verlängern": "extend 5 ×",
  "Kassiopeia": "Cassiopeia",
  "Guter und schlechter Platz.": "Good and bad pitch.",
  "leicht erhöht,": "slightly raised,",
  "eben": "level",
  "Mulde, Bach,": "hollow, stream,",
  "dürrer Ast": "dead branch",
  "schmale Seite zum Wind": "narrow side to the wind",
  "Wega, Deneb und Atair an einem Sommerabend.": "Vega, Deneb and Altair on a summer evening.",
  "Wega": "Vega",
  "Leier": "Lyra",
  "Schwan": "Cygnus",
  "Atair": "Altair",
  "Adler": "Aquila",
  "Blick nach Süden · Milchstrasse": "Looking south · Milky Way",
  "Beide kreisen um den Polarstern.": "Both circle round the Pole Star.",
  "Um den Hering herum und zurück. Dann das Ende einmal um die gespannte Leine wickeln: vorn hinauf, hinten hinunter.": "Round the peg and back. Then wrap the end once round the taut line: up at the front, down at the back.",
  "zum Zelt": "to the tent",
  "Hering": "peg",
  "Eine zweite Windung daneben, auf der Seite zum Hering (innen in der Schlinge).": "A second turn next to it, on the peg side (inside the loop).",
  "Über die beiden Windungen hinweg auf die Zeltseite. Dort noch einmal vorn hinauf und hinten hinunter – und das Ende zwischen gespannter Leine und eigenem Seil hindurch nach vorn stecken. Festziehen.": "Over the two turns to the tent side. There once more up at the front and down at the back – and push the end forward between the taut line and its own rope. Pull tight.",
  "loses Ende": "loose end",
  "Einen kleinen «Teich» in die feste Leine legen. Wichtig: Das Stück, das weiterläuft, liegt oben über der festen Leine.": "Make a small “pond” in the standing line. Important: the part that carries on lies on top of the standing line.",
  "feste Leine": "standing line",
  "(«Baum»)": "(“tree”)",
  "«Teich»": "“pond”",
  "Das Ende im Bogen herumführen (das gibt die Schlinge) und von unten durch den Teich nach oben stecken.": "Bring the end round in a curve (that makes the loop) and push it up through the pond from below.",
  "Hinter dem «Baum» – der festen Leine – herum.": "Round behind the “tree” – the standing line.",
  "Wieder hinunter durch den Teich. Festziehen: mit einer Hand an der festen Leine, mit der anderen an Ende und Schlinge. Das Ende liegt innen in der Schlinge.": "Back down through the pond. Pull tight: one hand on the standing line, the other on the end and the loop. The end lies inside the loop.",
  "Schlinge": "loop",
  "loses": "loose",
  "Ende": "end",
  "Das Seil vorn über den Pfosten legen und hinten herum zurückführen.": "Lay the rope over the front of the post and bring it back round behind.",
  "Pfosten": "post",
  "Schräg nach oben über die erste Windung kreuzen und noch einmal hinten herum.": "Cross diagonally upwards over the first turn and once more round the back.",
  "Das Ende unter der Schräge durchstecken, beide Seiten festziehen. Vorn liegen zwei Windungen unter einer Schräge.": "Tuck the end under the diagonal, pull both sides tight. At the front two turns lie under one diagonal.",
  "Eine Schlaufe legen: das Ende über die feste Leine führen.": "Make a loop: take the end over the standing line.",
  "Unten herum und hinter der festen Leine wieder nach oben.": "Round underneath and back up behind the standing line.",
  "Von vorn in die erste Schlaufe stecken, hinten wieder hinaus, und festziehen. Der fertige Knoten sieht aus wie eine 8.": "Push it into the first loop from the front, out at the back, and pull tight. The finished knot looks like an 8.",
  "Die Enden einmal umeinander schlingen: links über rechts und unten durch.": "Twist the ends round each other once: left over right and under.",
  "Seil A (hell)": "rope A (light)",
  "Seil B (dunkel)": "rope B (dark)",
  "Die Enden noch einmal umeinander schlingen, jetzt umgekehrt: rechts über links. Festziehen. Richtig ist es, wenn bei jedem Seil beide Stränge nebeneinander aus derselben Schlaufe kommen.": "Twist the ends round each other once more, now the other way: right over left. Pull tight. It is right when both strands of each rope come out of the same loop side by side.",
  "Seil A": "rope A",
  "Seil B": "rope B",
  "beide losen Enden liegen oben": "both loose ends lie on top",
  "Die Schlinge hinter dem dicken Seil durchführen und durch sich selbst stecken (Ankerstich).": "Pass the sling behind the thick rope and through itself (girth hitch).",
  "dickes Seil": "thick rope",
  "Reepschnur-Schlinge": "cord sling",
  "Zug": "pull",
  "Noch einmal herum und wieder durch die eigene Schlinge; die neuen Windungen liegen innen. Sauber nebeneinander legen und festziehen. Für mehr Halt eine dritte Runde.": "Once more round and back through its own sling; the new turns lie inside. Lay them neatly side by side and pull tight. For more grip, a third turn.",
  "Das Seil einmal um den Stamm legen.": "Put the rope once round the log.",
  "← Zug": "← pull",
  "Stamm": "log",
  "Das Ende hinter der festen Leine durch und vorn wieder zurück: Es liegt jetzt um die feste Leine.": "Take the end behind the standing line and back at the front: it now lies round the standing line.",
  "Das Ende dreimal um das eigene Seil wickeln, das am Stamm anliegt. An der festen Leine ziehen: Die Windungen klemmen sich am Stamm fest.": "Wrap the end three times round its own rope where it lies against the log. Pull the standing line: the turns grip the log.",
  "Die Leine oben festmachen. Auf halber Höhe eine feste Schlaufe in die Leine knoten – zum Beispiel einen Achterknoten mit der doppelt gelegten Leine (hier als Knoten-Punkt gezeichnet).": "Tie the line at the top. Halfway down knot a fixed loop into the line – for example a figure-eight on the doubled line (drawn here as a dot).",
  "fester Punkt": "fixed point",
  "Schlaufenknoten": "loop knot",
  "Schlaufe": "loop",
  "Öse / Haken": "eye / hook",
  "Das Ende unten durch die Öse, hinauf, von hinten durch die Schlaufe und nach unten ziehen. Die drei Stränge wirken wie ein Flaschenzug.": "Take the end down through the eye, up, through the loop from behind and pull down. The three strands work like a pulley.",
  "Zug halten. Das Ende vorn über den gespannten Strang, hinten herum und durch die entstandene Schlaufe stecken (halber Schlag).": "Keep the tension. Take the end over the front of the taut strand, round the back and through the loop you made (half hitch).",
  "Einen zweiten halben Schlag darunter, gleich herum: wieder durch die entstandene Schlaufe. Festziehen.": "A second half hitch below, the same way round: again through the loop you made. Pull tight.",
  "ziehen": "pull",
  "Trittsiegel im Vergleich. Ein einzelner Abdruck genügt nicht zum Bestimmen.": "Prints compared. A single print is not enough to identify.",
  "Fuchs": "Fox",
  "5–6 cm,": "5–6 cm,",
  "länglich": "elongated",
  "Hund": "Dog",
  "rundlicher": "rounder",
  "Wolf": "Wolf",
  "Fuchs: mittlere Zehen ganz vor den seitlichen": "Fox: middle toes fully in front of the side ones",
  "Dachs: Vorderpfote.": "Badger: front paw.",
  "Dachs": "Badger",
  "5 Zehen fast in": "5 toes almost",
  "einer Reihe,": "in a row,",
  "kräftige Krallen": "strong claws",
  "davor": "in front",
  "5–10 cm lang": "5–10 cm long",
  "Marder: Trittsiegel und Paarsprung.": "Marten: print and paired bounds.",
  "Marder": "Marten",
  "5 Zehen,": "5 toes,",
  "Paarsprung: immer zwei": "Paired bounds: always two",
  "Abdrücke nebeneinander": "prints side by side",
  "Die Hufabdrücke im Vergleich.": "The hoof prints compared.",
  "Reh": "Roe deer",
  "Schalen unter 5 cm": "hooves under 5 cm",
  "Wildschwein": "Wild boar",
  "dahinter zwei kleine Zehen": "two small toes behind",
  "Das Spurbild des Hasen: die langen Hinterpfoten landen vor den Vorderpfoten.": "The track of a hare: the long hind feet land in front of the front feet.",
  "Laufrichtung": "direction of travel",
  "Vorderpfoten": "front feet",
  "Hinterpfoten davor": "hind feet in front",
  "Hase": "Hare",
  "Herzdruckmassage: Mitte der Brust, Arme gestreckt, fest und schnell.": "Chest compressions: centre of the chest, arms straight, hard and fast.",
  "5–6 cm tief": "5–6 cm deep",
  "100–120 × pro Minute": "100–120 × a minute",
  "Mitte der Brust": "centre of the chest",
  "30 × drücken, 2 × beatmen": "30 compressions, 2 breaths",
  "– oder ohne Pause nur drücken": "– or just press without a break",
  "Unterarm behelfsmässig geschient: gepolsterte Stöcke über Ellbogen und Handgelenk hinaus.": "Forearm splinted with what is to hand: padded sticks reaching past elbow and wrist.",
  "Schiene über beide Gelenke hinaus": "splint past both joints",
  "Bruch: hier nicht binden": "break: do not tie here",
  "Finger frei lassen und prüfen": "leave fingers free and check them",
  "Verstauchung oder Prellung: PECH.": "Sprain or bruise: RICE (the German PECH).",
  "Pause": "Rest",
  "ruhigstellen": "keep still",
  "Eis": "Ice",
  "kühlen, nie direkt": "cool, never direct",
  "Compression": "Compression",
  "elastische Binde": "elastic bandage",
  "Hochlagern": "Elevate",
  "Arm / Bein hoch": "arm / leg up",
  "Guter und schlechter Platz: weg vom Bach, nicht unter Fels und dürren Ästen.": "Good and bad pitch: away from the stream, not under rock or dead branches.",
  "Zwei einfache Formen: A-Form gegen Regen, Lean-to mit dem Rücken zum Wind.": "Two simple shapes: A-frame against rain, lean-to with its back to the wind.",
  "Schnur zwischen": "line between",
  "zwei Bäumen": "two trees",
  "Wind": "wind",
  "A-Form": "A-frame",
  "Dach bei Regen": "roof in rain",
  "Lean-to": "Lean-to",
  "Rücken zum Wind": "back to the wind",
  "Ein kleines Loch, weit weg vom Wasser – Papier wieder mitnehmen.": "A small hole, far from water – take the paper back out.",
  "15–20 cm tief": "15–20 cm deep",
  "Bach, See": "stream, lake",
  "mindestens 60–70 m": "at least 60–70 m",
  "Loch": "hole",
  "Papier im Säckli mitnehmen": "take the paper out in a bag",
  "Karte einnorden: die rote Nadel parallel zum Gitter nach oben.": "Setting the map: the red needle parallel to the grid, pointing up.",
  "1. Platte an eine": "1. Base plate along",
  "Gitterlinie legen": "a grid line",
  "2. Karte und": "2. Turn map and",
  "Kompass zusammen": "compass together",
  "drehen, bis die": "until the",
  "rote Nadel": "red needle",
  "zum oberen": "points to the top",
  "Kartenrand zeigt": "edge of the map",
  "Der Marschzahl folgen: Nadel im Nordpfeil, dann zeigt der Richtungspfeil den Weg.": "Following a bearing: needle in the north arrow, then the direction arrow shows the way.",
  "Richtungspfeil =": "direction arrow =",
  "Marschrichtung": "way to walk",
  "rote Nadel genau": "red needle exactly",
  "im Nordpfeil": "in the north arrow",
  "Marschzahl beim": "read the bearing",
  "Strich ablesen:": "at the mark:",
  "hier 60°": "here 60°",
  "Die fünf Gefahrenstufen des Lawinenbulletins.": "The five danger levels of the avalanche bulletin.",
  "gering": "low",
  "mässig": "moderate",
  "erheblich – schon kritisch": "considerable – already critical",
  "gross": "high",
  "sehr gross": "very high",
  "Bulletin: slf.ch oder App «White Risk»": "Bulletin: slf.ch or the White Risk app",
  "Die Mondphasen, wie man sie in der Schweiz sieht.": "The phases of the moon as seen in Switzerland.",
  "zunehmend": "waxing",
  "Vollmond": "Full moon",
  "abnehmend": "waning",
  "am Abend": "in the evening",
  "am Morgen": "in the morning",
  "Leuchtet rechts (D): nimmt zu.": "Lit on the right: waxing.",
  "Leuchtet links (C): nimmt ab.": "Lit on the left: waning.",
  "Jedes Blatt einzeln prüfen.": "Check every leaf one by one.",
  "Bärlauch": "Wild garlic",
  "jedes Blatt hat": "each leaf has",
  "eigenen Stiel,": "its own stalk,",
  "riecht nach": "smells of",
  "Knoblauch": "garlic",
  "Maiglöckchen": "Lily of the valley",
  "2–3 Blätter an": "2–3 leaves on",
  "einem Stiel,": "one stem,",
  "giftig": "poisonous",
  "Herbstzeitlose": "Autumn crocus",
  "ohne Stiel,": "no stalk,",
  "wie eine Tulpe,": "like a tulip,",
  "sehr giftig": "very poisonous",
  "Die Beeren im Vergleich (vergrössert).": "The berries compared (enlarged).",
  "Heidelbeere": "Bilberry",
  "matt, Saft färbt stark": "matt, juice stains strongly",
  "Strauch bis 50 cm": "shrub up to 50 cm",
  "Tollkirsche": "Deadly nightshade",
  "glänzend, 10–15 mm,": "glossy, 10–15 mm,",
  "sitzt in grünem Stern": "sits in a green star",
  "hochgiftig": "highly poisonous",
  "Merkmale des Grünen Knollenblätterpilzes. Ein Bild ersetzt keine Pilzkontrolle.": "Features of the death cap. A picture does not replace a mushroom check.",
  "Lamellen weiss": "white gills",
  "weisser Ring": "white ring",
  "Knolle in einer": "bulb in a",
  "häutigen Hülle": "skin-like sac",
  "Knollenblätterpilz": "Death cap",
  "Hut hell- bis olivgrün": "cap pale to olive green",
  "Geprüft mit: Samariter Schweiz (Erste Hilfe – Grundlagen), Rega (Notrufnummern; Wallis: KWRO über 144), Notfallblatt von SAC und J+S.": "Checked with: Swiss Samaritans (first aid basics), Rega (emergency numbers; Valais: KWRO via 144), emergency sheet of the SAC and J+S.",
  "Geprüft mit: Rega («So alarmieren Sie richtig», Magazin 1414 Nr. 94), Notfallblatt von SAC und J+S.": "Checked with: Rega (“How to raise the alarm”, magazine 1414 no. 94), emergency sheet of the SAC and J+S.",
  "Geprüft mit: Notfallblatt von SAC und J+S.": "Checked with: emergency sheet of the SAC and J+S.",
  "Geprüft mit: Samariter Schweiz («Stabile Seitenlage – Übung hilft», «Erste Hilfe – Grundlagen») und Helsana («Stabile Seitenlage»).": "Checked with: Swiss Samaritans (“Recovery position”, “First aid basics”) and Helsana (“Recovery position”).",
  "Geprüft mit: Samariter Schweiz (Blutungen), Notfallblatt von SAC und J+S (hochhalten, Druckverband).": "Checked with: Swiss Samaritans (bleeding), emergency sheet of the SAC and J+S (raise, pressure bandage).",
  "Geprüft mit: Samariter Schweiz (Verbrennungen), Kinderspital Zürich (Verbrennungs- und Verbrühungsgefahren).": "Checked with: Swiss Samaritans (burns), Children’s Hospital Zurich (burn and scald risks).",
  "Geprüft mit: VDE Blitzschutz («Blitzschutz im Freien»), wetter.com.": "Checked with: VDE Blitzschutz (“lightning protection outdoors”), wetter.com.",
  "Überlieferte Erfahrungsregeln, ohne geprüfte Quelle.": "Traditional rules of thumb, no checked source.",
  "Geprüft mit: BAG (Frühsommer-Meningoenzephalitis FSME).": "Checked with: FOPH (tick-borne encephalitis).",
  "Geprüft mit: Notfallblatt von SAC und J+S, Rega («How to protect yourself from hypothermia»).": "Checked with: emergency sheet of the SAC and J+S, Rega (“How to protect yourself from hypothermia”).",
  "Geprüft mit: Samariter Schweiz (Hitzschlag).": "Checked with: Swiss Samaritans (heatstroke).",
  "Geprüft mit: Merkblatt «Giftschlangen – was tun?» (Kanton Schwyz).": "Checked with: leaflet “Venomous snakes – what to do?” (canton of Schwyz).",
  "Geprüft mit: Helsana («Bienenstich: Was tun?»).": "Checked with: Helsana (“Bee sting: what to do?”).",
  "Aufbau der Knoten geprüft mit Wikipedia (Bowline, Kreuzknoten, Clove hitch, Taut-line hitch, Zimmermannsstek, Prusikknoten, Fuhrmannsknoten, Figure-eight knot). Die Zeichnungen sind eigene und aus der Kreuzungsfolge gerechnet.": "How the knots are tied checked with Wikipedia (bowline, reef knot, clove hitch, taut-line hitch, timber hitch, Prusik knot, trucker’s hitch, figure-eight knot). The drawings are our own and computed from the order of the crossings.",
  "Geprüft mit: Infoblatt «Wildtierspuren» (Naturzentrum Glarnerland), waldwissen.net («Die Kunst des Fährtenlesens»), familienleben.ch.": "Checked with: info sheet “Wildlife tracks” (Naturzentrum Glarnerland), waldwissen.net (“The art of tracking”), familienleben.ch.",
  "Geprüft mit: Infoblatt «Wildtierspuren» (Naturzentrum Glarnerland), waldwissen.net.": "Checked with: info sheet “Wildlife tracks” (Naturzentrum Glarnerland), waldwissen.net.",
  "Geprüft mit: Infoblatt «Wildtierspuren» (Naturzentrum Glarnerland), waldwissen.net, familienleben.ch.": "Checked with: info sheet “Wildlife tracks” (Naturzentrum Glarnerland), waldwissen.net, familienleben.ch.",
  "Geprüft mit: BLV (Speisepilze), Tox Info Suisse (Merkblatt Knollenblätterpilze), Samariter Schweiz (Nummer 145).": "Checked with: FSVO (edible mushrooms), Tox Info Suisse (leaflet on death caps), Swiss Samaritans (number 145).",
  "Geprüft mit: SRF («Der Bärlauch und seine giftigen Doppelgänger»).": "Checked with: SRF (“Wild garlic and its poisonous look-alikes”).",
  "Geprüft mit: Tox Info Suisse («Red berries, black berries …»), gartenjournal.net (Heidelbeere).": "Checked with: Tox Info Suisse (“Red berries, black berries …”), gartenjournal.net (bilberry).",
  "Geprüft mit: BLV (Speisepilze), Tox Info Suisse (Merkblatt Knollenblätterpilze), wissen.de (Merkmale).": "Checked with: FSVO (edible mushrooms), Tox Info Suisse (leaflet on death caps), wissen.de (features).",
  "Geprüft mit: Rega (Erste-Hilfe-Flyer), J+S-Merkblatt «BLS-AED Reanimation» (BASPO), Helsana («Erste Hilfe bei Herzstillstand»).": "Checked with: Rega (first aid leaflet), J+S sheet “BLS-AED resuscitation” (FOSPO), Helsana (“First aid for cardiac arrest”).",
  "Geprüft mit: Rega (Erste-Hilfe-Flyer), Helsana («Erste Hilfe: Notfälle von A bis Z»).": "Checked with: Rega (first aid leaflet), Helsana (“First aid: emergencies from A to Z”).",
  "Geprüft mit: CHUV (Patienteninformation Schädel-Hirn-Trauma), Helsana («Erste Hilfe: Notfälle von A bis Z»).": "Checked with: CHUV (patient information on head injury), Helsana (“First aid: emergencies from A to Z”).",
  "Geprüft mit: MSD Manual, Ausgabe für Patienten («Erfrierungen»).": "Checked with: MSD Manual, consumer version (“Frostbite”).",
  "Geprüft mit: MSD Manual, Ausgabe für Patienten («Akute Höhenkrankheit»).": "Checked with: MSD Manual, consumer version (“Acute mountain sickness”).",
  "Geprüft mit: PLANAT («Hochwasser und Murgänge»: Murgänge fast ohne Vorwarnung); die anderen Punkte sind allgemeine Erfahrungsregeln.": "Checked with: PLANAT (“Floods and debris flows”: debris flows with almost no warning); the other points are general rules of thumb.",
  "Geprüft mit: Leave No Trace (Prinzip 3, «Dispose of Waste Properly»).": "Checked with: Leave No Trace (principle 3, “Dispose of Waste Properly”).",
  "Geprüft mit: SRF Espresso («So berechnen Sie die Wanderzeit», Faustregel der Schweizer Wanderwege), Beobachter («Wanderwegweiser: die gelben Zeiten»).": "Checked with: SRF Espresso (“How to work out hiking time”, rule of Swiss Hiking Trails), Beobachter (“Signposts: the yellow times”).",
  "Geprüft mit: Suva («Lawinen besser einschätzen»: Stufe 3, White Risk, LVS / Sonde / Schaufel, Kurse).": "Checked with: Suva (“Assessing avalanches better”: level 3, White Risk, transceiver / probe / shovel, courses).",
  "Geprüft mit: CSS («Essbare Wildpflanzen»: Löwenzahn, Sammelregeln). Sauerklee ohne geprüfte Quelle.": "Checked with: CSS (“Edible wild plants”: dandelion, rules for picking). Wood sorrel without a checked source.",
  "Geprüft mit: CSS («Essbare Wildpflanzen»: Brennnessel, Sammelregeln).": "Checked with: CSS (“Edible wild plants”: nettle, rules for picking).",
  "«Heute Nacht» wird auf dem Gerät gerechnet (Sonne etwa ± 2 Min., Mond etwa ± 5 Min.).": "“Tonight” is computed on the device (sun about ± 2 min, moon about ± 5 min).",
  "Von MoveEye, offline auf dem Gerät. Ersetzt keinen Erste-Hilfe-Kurs – im Notfall 112 / 144. Weiterlesen (englisch, gemeinfrei): «US Army Survival Manual FM 21-76».": "From MoveEye, offline on the device. Does not replace a first aid course – in an emergency 112 / 144. Further reading (public domain): “US Army Survival Manual FM 21-76”.",
  "Übersetzt, nicht von Fachleuten geprüft – im Zweifel gilt die deutsche Fassung.": "Translated, not checked by experts – if in doubt, the German version applies.",
  "Tipp des Abends": "Tip of the evening",
  "Artikel": "articles",
  "Nichts gefunden.": "Nothing found.",
  "mit Bildern": "with pictures",
  "Inhalt": "Contents",
  "Nie nur nach diesem Almanach oder einer App essen": "Never eat anything on the strength of this almanac or an app alone",
  "Im Zweifel nicht essen. Vergiftung: Tox Info Suisse": "If in doubt, do not eat it. Poisoning: Tox Info Suisse",
  "Notfall": "Emergency",
  "Was hat meine Kamera gesehen? Zu den Aufnahmen": "What did my camera see? To the recordings",
  "Bestimmen (im Digitalen Rucksack) – ein Hinweis zum Nachschlagen, keine Freigabe zum Essen": "Identify (in the digital backpack) – a hint for looking things up, not permission to eat",
  "Zurück": "Back",
  "Kapitel": "Chapter",
  "Weiter": "Next",
  "Kopiert": "Copied",
  "Kopieren": "Copy",
  "Mein Standort für den Notruf": "My position for the emergency call",
  "Schweizer Koordinaten (LV95: Ost / Nord)": "Swiss coordinates (LV95: east / north)",
  "WGS84 (Breite, Länge)": "WGS84 (latitude, longitude)",
  "Standort von MoveEye": "Position of MoveEye",
  "Bist du woanders, gilt dein eigener Standort.": "If you are somewhere else, your own position applies.",
  "Offline-Karte": "Offline map",
  "Der gespeicherte Standort wird nur im WLAN von MoveEye angezeigt (oder auf einem angemeldeten Gerät).": "The saved position is only shown on MoveEye’s Wi-Fi (or on a signed-in device).",
  "Kein Standort gespeichert – so setzt du ihn: MoveEye-Seite auf dem Handy über https öffnen und den Standort erlauben, oder in den Einstellungen Breitengrad und Längengrad eintragen.": "No position saved – to set it: open the MoveEye page on the phone over https and allow location, or enter latitude and longitude in the settings.",
  "SOS mit der Lampe": "SOS with the lamp",
  "keine Lampe angeschlossen – MoveEye kann hier nicht blinken. Alpines Notsignal: sechsmal pro Minute ein Zeichen (blinken, pfeifen, rufen), eine Minute warten, wiederholen.": "no lamp connected – MoveEye cannot flash here. Alpine distress signal: six signals a minute (flash, whistle, shout), wait one minute, repeat.",
  "MoveEye blinkt · · · — — — · · · und hört in": "MoveEye flashes · · · — — — · · · and stops by itself in",
  "von selbst auf.": ".",
  "Gerade hat das Alarm-Licht Vorrang.": "Right now the alarm light comes first.",
  "Stopp": "Stop",
  "MoveEye blinkt mit dem weissen Licht · · · — — — · · · (SOS), 5 Minuten lang. Der Besitzer bekommt eine Nachricht. Nur im Notfall.": "MoveEye flashes the white light · · · — — — · · · (SOS) for 5 minutes. The owner gets a message. Emergencies only.",
  "SOS-Lampe starten": "Start the SOS lamp",
  "Kein Luftdruck-Sensor (BME280) angeschlossen – hier stünden sonst Luftdruck und Trend. Die Wolken lesen hilft auch.": "No air pressure sensor (BME280) connected – otherwise air pressure and trend would be here. Reading the clouds helps too.",
  "Verlauf der letzten": "History of the last",
  "Stunden": "hours",
  "Luftdruck jetzt": "Air pressure now",
  "letzte Stunde": "last hour",
  "letzte 3 Stunden": "last 3 hours",
  "Temperatur": "Temperature",
  "Erfahrungswerte, keine amtliche Regel: Ein Abfall von mehr als etwa 1 hPa pro Stunde gilt hier als schnell, mehr als 2 hPa pro Stunde als sehr schnell. Das ist ein Hinweis, keine Vorhersage. Sommergewitter kommen oft ohne Vorwarnung im Luftdruck – immer auch den Himmel beobachten. Gemessen am Standort von MoveEye": "Rules of thumb, not an official rule: a fall of more than about 1 hPa an hour counts as fast here, more than 2 hPa an hour as very fast. This is a hint, not a forecast. Summer thunderstorms often come without warning in the air pressure – always watch the sky too. Measured where MoveEye stands",
  "Heute Nacht": "Tonight",
  "beleuchtet": "lit",
  "Um 23 Uhr zu sehen:": "Visible at 11 pm:",
  "Wenig Mondlicht – gut für Sterne und Sternschnuppen.": "Little moonlight – good for stars and shooting stars.",
  "Heller Mond – schwache Sterne und die Milchstrasse sind schlecht zu sehen.": "Bright moon – faint stars and the Milky Way are hard to see.",
  "Mehr": "More",
  "Überlebens-Almanach": "Survival almanac",
  "Suchen …": "Search …",
  "Almanach schliessen": "Close the almanac",
  "Grosse Schrift": "Large text",
  "Hell / Dunkel / Rotlicht (wie überall in MoveEye)": "Light / dark / red light (as everywhere in MoveEye)",
  "Vorlesen": "Read aloud",
  "vom GPS-Modul": "from the GPS module",
  "vom Handy übernommen": "taken from the phone",
  "aus den Einstellungen": "from the settings",
  "gespeichert": "saved",
  "Sonnenuntergang": "Sunset",
  "ganz dunkel ab": "fully dark from",
  "wird nicht ganz dunkel": "does not get fully dark",
  "ganz dunkel bis": "fully dark until",
  "Sonnenaufgang": "Sunrise",
  "Mond": "Moon",
  "Mondaufgang": "Moonrise",
  "heute keiner": "none today",
  "Monduntergang": "Moonset",
  "Polarstern (Kleiner Wagen)": "Pole Star (Little Dipper)",
  "Wega (Sommerdreieck)": "Vega (Summer Triangle)",
  "Deneb (Sommerdreieck)": "Deneb (Summer Triangle)",
  "Atair (Sommerdreieck)": "Altair (Summer Triangle)",
  "Orion (Wintersternbild)": "Orion (winter constellation)",
  "im Norden": "in the north",
  "im Nordosten": "in the north-east",
  "im Osten": "in the east",
  "im Südosten": "in the south-east",
  "im Süden": "in the south",
  "im Südwesten": "in the south-west",
  "im Westen": "in the west",
  "im Nordwesten": "in the north-west",
  "Der Luftdruck fällt sehr schnell. Das kann auf ein Gewitter oder einen Sturm hindeuten – Zelt sichern, Schutz suchen, Himmel beobachten.": "The air pressure is falling very fast. This can mean a thunderstorm or a gale – secure the tent, find shelter, watch the sky.",
  "Der Luftdruck fällt schnell. Das kann auf eine Front, starken Wind oder ein Gewitter hindeuten – Himmel beobachten, Zelt abspannen.": "The air pressure is falling fast. This can mean a front, strong wind or a thunderstorm – watch the sky, guy out the tent.",
  "Der Luftdruck fällt langsam – das Wetter wird eher schlechter.": "The air pressure is falling slowly – the weather is more likely to get worse.",
  "Der Luftdruck steigt – das Wetter wird eher besser.": "The air pressure is rising – the weather is more likely to improve.",
  "Noch zu wenig Messwerte für einen Trend (braucht etwa eine Stunde).": "Not enough readings yet for a trend (takes about an hour).",
  "Der Luftdruck ist ziemlich stabil.": "The air pressure is fairly steady.",
  "SOS-Lampe ist aus.": "The SOS lamp is off.",
  "keine Lampe angeschlossen": "no lamp connected",
  "SOS-Lampe blinkt schon.": "The SOS lamp is already flashing.",
  "Die SOS-Lampe wurde in der letzten Stunde schon gestartet (Gäste: 1-mal pro Stunde). Im Notfall 112 / 144 anrufen.": "The SOS lamp was already started in the last hour (guests: once an hour). In an emergency call 112 / 144.",
  "SOS-Lampe blinkt.": "The SOS lamp is flashing.",
  "Die SOS-Lampe lässt sich nur im WLAN von MoveEye starten.": "The SOS lamp can only be started on MoveEye’s Wi-Fi.",
  "zunehmender Mond": "waxing gibbous",
  "abnehmender Mond": "waning gibbous",
  "letztes Viertel": "last quarter",
  "abnehmende Sichel": "waning crescent",
  "Neumond": "new moon",
  "zunehmende Sichel": "waxing crescent",
  "erstes Viertel": "first quarter"
 }
}
