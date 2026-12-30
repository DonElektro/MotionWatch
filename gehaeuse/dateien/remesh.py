import sys,numpy as np,trimesh,manifold3d as mf,fast_simplification as fs
from PIL import Image,ImageDraw
from skimage.measure import marching_cubes,label
from scipy.ndimage import gaussian_filter
src,dst,h,ziel=sys.argv[1],sys.argv[2],float(sys.argv[3]),int(sys.argv[4]); box=[float(x) for x in sys.argv[5].split(',')] if len(sys.argv)>5 else None
m=trimesh.load(src); M=mf.Manifold(mf.Mesh(np.asarray(m.vertices,np.float32),np.asarray(m.faces,np.uint32)))
lo,hi=m.bounds
if box: lo,hi=np.array(box[:3]),np.array(box[3:])
lo=lo-2*h+1e-3; n=np.ceil((hi-lo)/h).astype(int)+3; S=4
V=np.zeros(n,np.float32); 
for k in range(n[2]):
    im=np.zeros((n[1]*S,n[0]*S),bool); z=lo[2]+k*h
    for p in M.slice(float(z)).to_polygons():
        q=(np.array(p)-lo[:2])/h*S+S/2-.5; I=Image.new('1',(n[0]*S,n[1]*S)); ImageDraw.Draw(I).polygon([tuple(a) for a in q],fill=1); im^=np.array(I)
    V[:,:,k]=im.reshape(n[1],S,n[0],S).mean((1,3)).T
if box:
    for a in range(3):
        g=lo[a]+np.arange(n[a])*h; o=(g<box[a]-1e-6)|(g>box[a+3]+1e-6); V[tuple(o if i==a else slice(None) for i in range(3))]=0
# abgeschlossene Hohlraeume
L=label(V<.5,connectivity=1); c=np.bincount(L.ravel()); a=L[0,0,0]
for i in np.argsort(-c):
    if i not in(0,a) and c[i]>0:
        w=np.argwhere(L==i); print('Hohlraum',c[i]*h**3,'mm3',(w.min(0)*h+lo).round(1),(w.max(0)*h+lo).round(1)); 
        if c[i]*h**3<500: V[L==i]=1
V=gaussian_filter(V,.45); v,f,_,_=marching_cubes(V,.5); v=v*h+lo
print('roh',len(f)); v2,f2=fs.simplify(v.astype(np.float32),f.astype(np.int32)[:,::1],target_count=ziel,agg=8) if len(f)>ziel else (v,f)
t=trimesh.Trimesh(v2,f2); t.fix_normals(); s=t.split(only_watertight=False); t=max(s,key=lambda x:abs(x.volume)); 
if t.volume<0:t.invert()
print('fertig',len(t.faces),t.is_watertight,round(t.volume),'vorher',round(m.volume),t.bounds.round(1).tolist()); t.export(dst)
