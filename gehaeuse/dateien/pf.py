import sys,os
def pfad(w):
    if w=="wt": sys.dont_write_bytecode=True; sys.path[:0]=["/home/claude/wt/hardware/gehaeuse/Quellcode"+x for x in ("/beta7","/v6","")]; return
    q=f'/home/claude/b3h2/{w}/hardware/gehaeuse/Quellcode'
    sys.path[:0]=[q+'/beta7',q+'/v6',q,f'/home/claude/b3h2/{w}/werkzeuge']; os.environ.setdefault('V6_RUNDE','12')
os.environ['HAUBE6_GLB']='/home/claude/wt/simulator3d/inhalte/gehaeuse/gehaeuse_v6_beta.glb'
