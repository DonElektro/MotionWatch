"""fem.py NAME STL TEIL(42|45) MAT  -> Projekt f/NAME, rechnet die Tests"""
import sys,os,shutil,json,subprocess,re,time
name,stl,teil,mat=sys.argv[1:5]; nur=sys.argv[5].split(',') if len(sys.argv)>5 else None
K='/home/claude/arbeit/h1/kopie/'; D=f'/home/claude/b3h2/f/{name}/'; C=open('/home/claude/arbeit/cad_pfad.txt').read().strip()
shutil.rmtree(D,ignore_errors=True); os.makedirs(D+'project'); shutil.copytree(K+'artifact-type',D+'artifact-type')
P=D+'project/'; [shutil.copy(K+'project/'+n,P) for n in ('design.json','manifest.txt')]
pn={'42':'regenhaube','45':'u_teil'}[teil]; s=f'/tmp/b3_{name}/'; os.makedirs(s,exist_ok=True); shutil.copy(stl,s+pn+'.stl')
src=K+'project/regenhaube.part.txt' if teil=='42' else '/home/claude/cad-0e80/project/u_teil.part.txt'
t=open(src).read().replace('material "PETG"',f'material "{mat}"'); open(P+pn+'.part.txt','w').write(t)
open(P+'main.asm.txt','w').write(f'partdown 3\nassembly "Kopie" {{\n  use {pn} = part("{pn}.part")\n  frame null = place(origin: [0, 0, 0], z: [0, 0, 1], x: [1, 0, 0])\n  joint j = fixed(null, {pn}.lage, same_way: true)\n}}\n')
r=subprocess.run([C,'imports.add',P[:-1],json.dumps({'files':[s+pn+'.stl']})],capture_output=True,text=True); print(r.stdout[-600:] if 'ERROR' in r.stdout else 'import ok')
mm=lambda *a:[f'{x} mm' for x in a]
tests={}
if teil=='42':
    d=json.loads(os.environ.get('SPOT','[-64.06,71.55,107.46]')); e=[-64.0,-d[1]+.09,d[2]]
    src=lambda n:json.load(open(K+f'project/{n}.test.txt'))
    import trimesh; m=trimesh.load(stl); 
    for n,F in (('haken_anlegen',40),('haken_sommer',15)):
        a=src(n); a.pop('madeFor'); a.pop('partBox',0); a.pop('partMaterial',0); a.pop('partUp',0)
        pts={'Auflage links':(-76.9,66.1,133.4),'Auflage rechts':(-76.9,-66.1,133.4),'Nase links':(-115.7,49,133),'Nase rechts':(-115.7,-49,133)}
        for c in a['clamps']:
            q,_,_=trimesh.proximity.closest_point(m,[pts[c['name']]]); c['faces']=[mm(*[round(float(v),3) for v in q[0]])]
        a['clamps'][0]['between']={'x':mm(-81.9,-71.82),'y':mm(64.03,70.45),'z':mm(130.94,133.69)}
        for f,sp in zip(a['forces'],(d,e)):
            q,_,_=trimesh.proximity.closest_point(m,[sp]); f.pop('faces',0); f['spot']=mm(*[round(float(v),3) for v in q[0]])
        tests[n]=a
else:
    a=json.load(open('/home/claude/cad-0e80/project/u_teil_zug.test.txt')); a.pop('madeFor'); a.pop('partBox',0); a.pop('partMaterial',0); a.pop('partUp',0)
    dz=float(os.environ.get('DZ','0')); 
    a['clamps'][0]['faces']=[mm(-4.6,60,84.2+dz)]; a['clamps'][1]['faces']=[mm(-4.6,-60,84.2+dz)]
    f=a['forces'][0]; f.pop('faces'); f['spot']=mm(-1.5,0,2.4+dz); tests['u_teil_zug']=a
for n,a in tests.items(): json.dump(a,open(P+n+'.test.txt','w'),indent=1,ensure_ascii=False)
for n in tests:
    if nur and n not in nur: continue
    t0=time.time(); r=subprocess.run(['timeout','2400',C,'sim.stress',P[:-1],json.dumps({'tests':[n],'minutes':35})],capture_output=True,text=True)
    open(f'/home/claude/b3h2/f/{name}_{n}.log','w').write(r.stdout+r.stderr)
    print('##',name,n,round(time.time()-t0),'s'); [print(l[:700]) for l in r.stdout.splitlines() if re.search(r'^TESTS|poor print|fails at|^ERROR|FORCES|CLAMPS (name|")',l)]; sys.stdout.flush()
