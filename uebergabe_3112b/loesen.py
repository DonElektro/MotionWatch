import re,json,subprocess,sys
q='simulator3d/UEBERGABE.md';t=open(q).read()
t=re.sub(r"<<<<<<< [^\n]*\n(.*?)=======\n(.*?)>>>>>>> [^\n]*\n",lambda m:m[1]+("" if not m[1] or m[1].endswith("\n\n") else "\n")+m[2],t,flags=re.S);open(q,'w').write(t)
q='werkzeuge/ci_dauer.json'
if '<<<<<<<' in open(q).read():
    g=lambda r:subprocess.check_output(['git','show',r+':'+q]).decode()
    a,b=g('HEAD'),g('MERGE_HEAD')
    def flach(d,p=()):
        for k,v in d.items():
            if isinstance(v,dict): yield from flach(v,p+(k,))
            else: yield p+(k,),v
    fa,fb=dict(flach(json.loads(a))),dict(flach(json.loads(b)))
    neu=[(k[-1],v) for k,v in fa.items() if k not in fb];print('dazu',neu)
    b=b.replace('"erkunden_rand_test": 120,','"erkunden_rand_test": 120, '+''.join('"%s": %d, '%x for x in neu).rstrip(),1)
    d=dict(flach(json.loads(b)));assert all(k in d for k in fa);open(q,'w').write(b)
