import sys,json,numpy as np
sys.path.insert(0,'/home/claude/wt/werkzeuge')
import gehaeuse_v6_beta as g6, vtk
from vtk.util.numpy_support import numpy_to_vtk,numpy_to_vtkIdTypeArray
D='/home/claude/wt/simulator3d/inhalte/gehaeuse/gehaeuse_v7_beta'
T=g6.lies_glb(D+'.glb'); M={m['id']:m for m in json.load(open(D+'_modell.json'))['teile']}
IMMER_WEG={'halter','halter_hinten','haube','stopfen'}; REGEN={'regenhaube','u_teil','gummiband'}; REGENSCHR={'schrauben_regen','schrauben_regen_2'}
def bild(fn,blick,weg=(),glas=(),oben=(0,1,0),ziel=None,groesse=.11,nur=None,W=1300,H=1000):
    r=vtk.vtkRenderer(); r.SetBackground(1,1,1); w=vtk.vtkRenderWindow(); w.SetOffScreenRendering(1); w.SetSize(W,H); w.SetMultiSamples(8); w.AddRenderer(r)
    r.SetUseDepthPeeling(1); w.SetAlphaBitPlanes(1)
    for n,v,no,f,c in T:
        m=M[n]
        if n in IMMER_WEG or n in weg or (m.get('art') in weg) or (nur and not nur(n,m)): continue
        if n=='schraube_stativ': continue
        pd=vtk.vtkPolyData(); p=vtk.vtkPoints(); vv=np.array(v,dtype=np.float64,copy=True); p.SetData(numpy_to_vtk(vv,deep=1)); pd.SetPoints(p)
        ce=vtk.vtkCellArray(); q=np.c_[np.full(len(f),3),f].astype(np.int64).ravel(); ce.SetCells(len(f),numpy_to_vtkIdTypeArray(q,deep=1)); pd.SetPolys(ce)
        nn=numpy_to_vtk(np.array(no,dtype=np.float32,copy=True),deep=1); pd.GetPointData().SetNormals(nn)
        mp=vtk.vtkPolyDataMapper(); mp.SetInputData(pd); a=vtk.vtkActor(); a.SetMapper(mp); pr=a.GetProperty()
        pr.SetColor(*[int(m['farbe'][i:i+2],16)/255 for i in(1,3,5)]); pr.SetAmbient(.25); pr.SetDiffuse(.8); pr.SetSpecular(.08)
        if n in glas: pr.SetOpacity(.18)
        r.AddActor(a)
    c=r.GetActiveCamera(); z=np.array(ziel if ziel else (0,-.06,.03)); b=np.array(blick,float); b/=np.linalg.norm(b)
    c.SetFocalPoint(*z); c.SetPosition(*(z+b)); c.SetViewUp(*oben); c.ParallelProjectionOn(); c.SetParallelScale(groesse); r.ResetCameraClippingRange()
    w.Render(); g=vtk.vtkWindowToImageFilter(); g.SetInput(w); g.ReadFrontBufferOff(); g.Update(); o=vtk.vtkPNGWriter(); o.SetFileName('/home/claude/arbeit/'+fn); o.SetInputConnection(g.GetOutputPort()); o.Write()
if __name__=='__main__':
    # Godot: X = quer, Y = hoch, Z = vorne(-) nach hinten(+)
    zu=REGEN|REGENSCHR
    seiten={'vorne':(0,0,-1),'hinten':(0,0,1),'links':(-1,0,0),'rechts':(1,0,0)}
    for k,b in seiten.items():
        bild('m_zu_%s.png'%k,b,zu,W=800,H=850,groesse=.125,ziel=(0,-.055,.03)); bild('m_glas_%s.png'%k,b,zu|{'kabel'},glas={'tub','lid'},W=800,H=850,groesse=.125,ziel=(0,-.055,.03))
    ob={'lid','turntable','yoke','arm2','half_a','half_b','tpu','gasket','horn1','balls','servo1','bearing','bearing2','horn2','schrauben_pan','einsaetze_pan','kabel_schlaufe','kabel_kopf_innen'}|zu
    kein=lambda n,m:m['gruppe']=='base'
    bild('m_offen_oben.png',(0,1,.0001),ob,oben=(0,0,-1),nur=kein,ziel=(0,-.06,.04),groesse=.1)
    bild('m_offen_oben_ohne_kabel.png',(0,1,.0001),ob|{'kabel'},oben=(0,0,-1),nur=kein,ziel=(0,-.06,.04),groesse=.1)
    bild('m_offen_schraeg_vorn.png',(-.7,1,-.9),ob|{'kabel'},nur=kein,ziel=(0,-.09,.04),groesse=.105)
    bild('m_offen_schraeg_hinten.png',(.7,1,.9),ob|{'kabel'},nur=kein,ziel=(0,-.09,.04),groesse=.105)
    bild('m_offen_mit_kabel.png',(-.7,1,-.9),ob,nur=kein,ziel=(0,-.09,.04),groesse=.105)
    bild('m_zu_schraeg.png',(-.8,.6,-1),zu,ziel=(0,-.05,.03),groesse=.13)
    bild('m_zu_regen.png',(-.8,.6,-1),(),ziel=(0,-.02,.03),groesse=.16)
    bild('m_kopf_hinten.png',(.8,.5,1),zu,glas={'head','side','holder'},ziel=(0,0,0),groesse=.065)
