"""status.py Prozent «Macht gerade» Fertig [Assistenten]: STATUS.md nachführen, hochladen, nachsehen (Regel 1.19)"""
import re,subprocess,sys
from datetime import datetime
R='/home/claude/briefkasten'; g=lambda *a:subprocess.check_output(['git','-C',R,*a],text=True,stderr=subprocess.DEVNULL).strip()
g('pull','-q','--rebase','origin','briefkasten')
p=R+'/sim/STATUS.md'; s=open(p).read(); v=sys.argv[1:]
d={'Zeit':datetime.now().strftime('%d.%m. %H:%M'),'Prozent':v[0],'Macht gerade':v[1],'Fertig':v[2]}
if len(v)>3:d['Assistenten']=v[3]
for k,x in d.items():
    s,c=re.subn(rf'^{k}: .*$',lambda m:f'{k}: {x}',s,count=1,flags=re.M); assert c,k
s=re.sub(r'^(Teile: Roboter-Labor 2 \(sim-68\)) \| \d+ \| .*$',lambda m:f'{m[1]} | {v[0]} | {v[2].split(",")[0]}',s,flags=re.M)
open(p,'w').write(s); g('commit','-qam','sim: Stand [skip ci]'); g('pull','-q','--rebase','origin','briefkasten'); 
for i in range(3):
    if subprocess.call(['git','-C',R,'push','-q','origin','briefkasten'],stderr=subprocess.DEVNULL)==0: break
    g('pull','-q','--rebase','origin','briefkasten')
print('angekommen:',g('ls-remote','origin','refs/heads/briefkasten').split()[0]==g('rev-parse','HEAD'))
