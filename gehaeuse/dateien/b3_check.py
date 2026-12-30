import sys,os
sys.path[:0]=['/home/claude/wt/hardware/gehaeuse/Quellcode/beta7','/home/claude/wt/hardware/gehaeuse/Quellcode/v6','/home/claude/wt/hardware/gehaeuse/Quellcode','/home/claude/wt/werkzeuge']
os.environ['V6_RUNDE']='12'
import manifold3d as mf, beta7_teile as bt, beta7_klemme as bk, beta7_komp_a as A, beta7_komp_b as B_
import gehaeuse_v7_beta as g7
P={'tub':bt.teil_unterteil(),'lid':bt.teil_deckel(),'innen':bt.teil_innenhalter(),'kla':bk.teil_klemme(-1),'klb':bk.teil_klemme(1),'dicht':bk.teil_dichtung()}
for k,m in P.items(): print(k,m.status(),'Stücke',len(m.decompose()),'Vol %.0f'%m.volume())
print('08',bt.teil_lampenhalter().status())
K={}
for M in (A,B_):
    for k,t in M.teile().items():
        if t['bezug']=='base': K[k]=mf.Manifold.batch_boolean([m for m,_ in t['stuecke']],mf.OpType.Add)
K['wcam']=g7.weitwinkel_kamera(bt)
for p,m in P.items():
    for k,c in K.items():
        v=(m^c).volume()
        if v>.5: print('Druckteil %s / %s %.1f'%(p,k,v))
n=list(K)
for i,a in enumerate(n):
    for b in n[i+1:]:
        v=(K[a]^K[b]).volume()
        if v>1: print('  Bauteil %s / %s %.1f'%(a,b,v))
print('Luft wcam/soundkarte %.2f  wcam/tub %.2f'%(K['wcam'].min_gap(K['soundkarte'],20),K['wcam'].min_gap(P['tub'],20)))
