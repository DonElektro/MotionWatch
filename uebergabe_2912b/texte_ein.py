# texte_ein.py <texte.json> <paket.json>…: neue Texte am passenden Ort (Reihenfolge der Datei) als Text einfügen, nichts neu sortieren
import json,sys,re,bisect
p=sys.argv[1];raw=open(p,encoding='utf-8').read();alt=json.loads(raw)
neu={}
for f in sys.argv[2:]:
    for k,v in json.load(open(f,encoding='utf-8')).items():
        if k in alt:
            if alt[k]!=v: print('schon da, bleibt:',repr(k)[:70], {s:(alt[k].get(s),v.get(s)) for s in v if alt[k].get(s)!=v.get(s)})
            continue
        if k in neu and neu[k]!=v: print('doppelt verschieden:',k[:60])
        neu.setdefault(k,v)
lines=raw.split('\n')
for k in sorted(neu):
    heads=[(i,json.loads('{'+l.strip()[:-1]+'0}').popitem()[0]) for i,l in enumerate(lines) if re.match(r'^ "',l) and l.rstrip().endswith('{')]
    i=next((i for i,h in heads if h>k),None)
    b=[' '+json.dumps(k,ensure_ascii=False)+': {']+['  '+json.dumps(s)+': '+json.dumps(neu[k][s],ensure_ascii=False)+(',' if s!='rm' else '') for s in ['en','fr','it','rm']]+[' },']
    assert i is not None,k
    lines[i:i]=b
out='\n'.join(lines);d=json.loads(out);assert len(d)==len(alt)+len(neu)
open(p,'w',encoding='utf-8').write(out);print(len(neu),'neu')
