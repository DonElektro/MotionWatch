import sys
from PIL import Image
aus=sys.argv[1]; sp=int(sys.argv[2]); links=int(sys.argv[3]); fs=sys.argv[4:]
im=[Image.open('/tmp/menue/'+f+'.png').convert('RGB') for f in fs]
if links: im=[x.crop((x.width-links,0,x.width,x.height)) for x in im]
w=max(x.width for x in im)+6; h=max(x.height for x in im)+6; z=(len(im)+sp-1)//sp
o=Image.new('RGB',(w*sp,h*z),'white')
for i,x in enumerate(im): o.paste(x,((i%sp)*w,(i//sp)*h))
o.save(aus)
