import glob, subprocess
from PIL import Image, ImageDraw, ImageFont
import numpy as np
B='/tmp/pf/b/f_'; FO='/home/claude/wt_pflanzen/simulator3d/schrift/'
import os
f=[p for p in glob.glob('/usr/share/fonts/**/DejaVuSans-Bold.ttf',recursive=True)][0]
F1=ImageFont.truetype(f,84); F2=ImageFont.truetype(f.replace('-Bold',''),40)
T=[('heute','1  Heute','mit dem Fehler, nach 20 Min. Laufzeit',200),('normal','2  Normal','ohne Fehler',200),('ruhigA','3  Ruhig A','kleiner und langsamer',200),('ruhigB','4  Ruhig B','noch kleiner und langsamer',200),('aus','5  Aus','ganz still',125)]
def schild(a,b):
    im=Image.new('RGBA',(1080,230),(0,0,0,0)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((30,30,1050,220),28,fill=(8,14,24,190)); d.text((64,40),a,font=F1,fill='white'); d.text((66,148),b,font=F2,fill=(255,214,120)); return im
p=subprocess.Popen(['ffmpeg','-y','-loglevel','error','-f','rawvideo','-pix_fmt','rgb24','-s','1080x1920','-r','25','-i','-','-an','-c:v','libx264','-pix_fmt','yuv420p','-preset','medium','-crf','23','-maxrate','4500k','-bufsize','9000k','-movflags','+faststart','/home/claude/arbeit/bilder/pflanzen_film.mp4'],stdin=subprocess.PIPE)
blatt=Image.new('RGB',(5*432,768))
for k,(n,a,b,z) in enumerate(T):
    fs=[(g.replace('/f_%s_0'%n,'/f_%s_k0'%n) if os.path.exists(g.replace('/f_%s_0'%n,'/f_%s_k0'%n)) else g) for g in sorted(glob.glob(B+n+'_[0-9]*.jpg'))]; s=schild(a,b); m=len(fs); print(n,m)
    if m<z: fs=(fs+fs[-2:0:-1])*(z//m+1)
    for i in range(z):
        im=Image.open(fs[i]).convert('RGB').resize((1080,1920),Image.LANCZOS); im.paste(s,(0,0),s); p.stdin.write(im.tobytes())
        if i==min(90,z-1): blatt.paste(im.resize((432,768),Image.LANCZOS),(432*k,0))
p.stdin.close(); p.wait(); blatt.save('/home/claude/arbeit/bilder/pflanzen_blatt.jpg',quality=90)
