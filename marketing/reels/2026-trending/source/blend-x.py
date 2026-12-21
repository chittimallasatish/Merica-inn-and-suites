# Dissolves the outgoing (o_) and incoming (n_) transition frames from film-bagfilm-x.js into the main frame folder.
# Same 10-frame dissolve with a slight push on the outgoing shot at every cut. Usage: python3 blend-x.py /tmp/bfx /tmp/bf
import sys,glob,os
from PIL import Image
src,dst=sys.argv[1:3]; H=5
fr=sorted(int(os.path.basename(f)[2:7]) for f in glob.glob(src+'/o_*.jpg'))
groups={}
for i in fr: groups.setdefault(min(fr,key=lambda j:(abs(j-i)>H*2, j)) if False else None,[])
# group consecutive runs
runs=[];cur=[]
for i in fr:
    if cur and i!=cur[-1]+1: runs.append(cur);cur=[]
    cur.append(i)
runs.append(cur)
for run in runs:
    n=len(run)
    for k,i in enumerate(run):
        x=(k+0.5)/n; a=x*x*(3-2*x)
        o=Image.open(f'{src}/o_{i:05d}.jpg').convert('RGB'); nw=Image.open(f'{src}/n_{i:05d}.jpg').convert('RGB')
        w,h=o.size; z=1+0.05*a; cw,ch=int(w/z),int(h/z)
        o=o.crop(((w-cw)//2,(h-ch)//2,(w-cw)//2+cw,(h-ch)//2+ch)).resize((w,h),Image.BILINEAR)
        Image.blend(o,nw,a).save(f'{dst}/f{i:05d}.jpg',quality=93)
print('blended',len(fr),'frames in',len(runs),'cuts')
