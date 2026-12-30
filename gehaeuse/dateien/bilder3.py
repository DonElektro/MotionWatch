import sys; sys.path.insert(0,'/home/claude/arbeit'); from bilder2 import *
zu=REGEN|REGENSCHR; kein=lambda n,m:m['gruppe']=='base'
ob={'lid','turntable','yoke','arm2','half_a','half_b','tpu','gasket','horn1','balls','servo1','bearing','bearing2','horn2','schrauben_pan','einsaetze_pan','kabel_schlaufe','kabel_kopf_innen'}|zu
S=dict(W=1000,H=900)
bild('n1.png',(-.9,.45,-.8),ziel=(0,-.035,.03),groesse=.15,**S)
bild('n2.png',(-1,.1,.25),ziel=(0,-.035,.03),groesse=.14,**S)
bild('n3.png',(-.8,.6,-1),zu,ziel=(0,-.05,.03),groesse=.125,**S)
bild('n4.png',(.9,-.35,-.5),zu,ziel=(0,-.1,.04),groesse=.09,**S)
bild('n5.png',(-.7,1,.9),ob|{'kabel','geplant'},nur=kein,ziel=(0,-.085,-.015),groesse=.06,**S)
bild('n6.png',(0,1,.0001),ob|{'kabel','geplant'},oben=(0,0,-1),nur=kein,ziel=(0,-.06,.04),groesse=.095,**S)
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
for fn,L in (('Modell_v7_Beta-3_aussen.png',((1,'Mit Regenhaube'),(2,'Bandhaken von der Seite'),(3,'Ohne Regenhaube'),(4,'Lüftungshaube mit Rippen'))),('Modell_v7_Beta-3_innen.png',((5,'Kamera nach unten, Soundkarte dahinter'),(6,'Von oben, ohne Kabel')))):
    r=len(L)//2; f,a=plt.subplots(r,2,figsize=(14,7*r)); 
    for x,(i,t) in zip(a.ravel(),L): x.imshow(plt.imread('n%d.png'%i)); x.set_title(t,fontsize=19,pad=14); x.set_axis_off()
    plt.tight_layout(); plt.savefig(fn,dpi=80,bbox_inches="tight")
