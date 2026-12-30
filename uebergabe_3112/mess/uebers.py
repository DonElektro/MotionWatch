import json,sys
W={
"Dieser Roboter hat noch kein Spezialkönnen.":["This robot has no special skill yet.","Ce robot n’a pas encore de talent spécial.","Questo robot non ha ancora un’abilità speciale.","Quest robot n’ha anc nagina abilitad speziala."],
"Er kann gerade nicht springen.":["It cannot jump right now.","Il ne peut pas sauter pour le moment.","Al momento non può saltare.","El na po gist betg siglir."],
"Gewicht, Kraft und Tempo wachsen mit. 4 × ist rund 64-mal so schwer. Bei 1 × ohne Power-Mode ist alles so echt wie bisher.":["Weight, strength and speed grow with it. 4 × is about 64 times as heavy. At 1 × without power mode everything is as real as before.","Le poids, la force et la vitesse augmentent aussi. 4 × est environ 64 fois plus lourd. À 1 × sans mode Power, tout reste aussi réel qu’avant.","Peso, forza e velocità crescono insieme. 4 × pesa circa 64 volte di più. A 1 × senza modalità Power tutto resta reale come prima.","Pais, forza e tempo creschan cun el. 4 × è var 64 giadas uschè grev. Tar 1 × senza modus Power è tut uschè real sco fin ussa."],
"Gewicht, Kraft und Tempo wachsen mit. Er steht danach neu am Start.":["Weight, strength and speed grow with it. It then stands at the start again.","Le poids, la force et la vitesse augmentent aussi. Il se retrouve ensuite au départ.","Peso, forza e velocità crescono insieme. Poi riparte dall’inizio.","Pais, forza e tempo creschan cun el. Suenter stat el puspè a la partenza."],
"Grösse %d ×":["Size %d ×","Taille %d ×","Grandezza %d ×","Grondezza %d ×"],
"Grösse 1 × / 2 × / 4 ×":["Size 1 × / 2 × / 4 ×","Taille 1 × / 2 × / 4 ×","Grandezza 1 × / 2 × / 4 ×","Grondezza 1 × / 2 × / 4 ×"],
"Grösse und Power-Mode":["Size and power mode","Taille et mode Power","Grandezza e modalità Power","Grondezza e modus Power"],
"Power-Mode":["Power mode","Mode Power","Modalità Power","Modus Power"],
"Power-Mode aus":["Power mode off","Mode Power désactivé","Modalità Power disattivata","Modus Power deactivà"],
"Power-Mode ein":["Power mode on","Mode Power activé","Modalità Power attivata","Modus Power activà"],
"Ring rollen / öffnen":["Roll up / open the ring","Fermer / ouvrir l’anneau","Chiudere / aprire l’anello","Serrar / avrir l’anè"],
"Spezialkönnen":["Special skill","Talent spécial","Abilità speciale","Abilitad speziala"],
"Springen (Power-Mode)":["Jump (power mode)","Sauter (mode Power)","Saltare (modalità Power)","Siglir (modus Power)"],
"Stärkere und schnellere Antriebe, die Gelenke leuchten":["Stronger and faster drives, the joints glow","Moteurs plus forts et plus rapides, les articulations s’illuminent","Motori più forti e veloci, le articolazioni si illuminano","Motors pli ferms e pli svelts, las giugadiras sglischan"],
"Zu gross für den Gang: er startet draussen vor der Höhle.":["Too big for the passage: it starts outside the cave.","Trop grand pour le couloir : il démarre dehors, devant la grotte.","Troppo grande per il corridoio: parte fuori, davanti alla grotta.","Memia grond per il corridor: el parta ordador, davant la tauna."],
"Zum Springen zuerst den Power-Mode einschalten.":["Switch on power mode first to jump.","Pour sauter, activez d’abord le mode Power.","Per saltare attiva prima la modalità Power.","Per siglir l’emprim activar il modus Power."],
}
W.update(json.load(open('/home/claude/arbeit/uebers_mehr.json')) if len(sys.argv)>1 else {})
f='simulator3d/i18n/texte.json'; raw=open(f).read(); old=json.loads(raw); gen=json.load(open('/tmp/gen.json'))
key='texte' if 'texte' in old and isinstance(old['texte'],dict) and len(old)<50 else None
o=old[key] if key else old; ge=gen[key] if key else gen
new=dict(o); gk=list(ge)
for k in W:
    if k in o or k not in ge: continue
    v=dict(sorted(zip(("en","fr","it","rm"),W[k])))
    p=gk.index(k)-1
    while p>=0 and gk[p] not in new: p-=1
    out={}
    if p<0: out[k]=v
    for a,b in new.items():
        out[a]=b
        if p>=0 and a==gk[p]: out[k]=v
    new=out
miss=[k for k in W if k not in new]; print('fehlt im Code',miss)
if key: old[key]=new
else: old=new
open(f,'w').write(json.dumps(old,ensure_ascii=False,indent=1)+("\n" if raw.endswith("\n") else ""))
