import sys,glob
from PIL import Image
import numpy as np
n=sys.argv[1]; fs=sorted(f for f in glob.glob('/tmp/pf/b/f_%s_[0-9]*.jpg'%n))
# Dunst am fernen Berg rechts (ohne Pflanzen davor)
v=np.array([np.asarray(Image.open(f).convert('L'))[420:500,470:560].mean() for f in fs]); g=np.median(v)
print(','.join(str(i) for i in range(len(v)) if abs(v[i]-g)>4))
