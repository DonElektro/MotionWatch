import json,re,sys
seit=int(sys.argv[1])
for f in sys.argv[2:]:
  for l in open(f):
    m=re.search(r'\{.*\}',l)
    try: d=json.loads(m.group(0))
    except Exception: continue
    x=d.get('data',{})
    if x.get('t',0)>seit: print(d['id'],json.dumps(x,ensure_ascii=False)[:6000],'\n')
