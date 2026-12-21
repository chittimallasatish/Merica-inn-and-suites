# Operation Bag Parts 2-5: turns the Flow clips into per-shot frame folders for opbag.html.
# Each folder starts 0.2 s before the dailies in-point and runs 0.2 s past the out-point (handles for the dissolves).
# Usage: python3 opbag-prep.py <flow clips dir> <part1 clips dir> <out dir> [keys...]
import subprocess, sys, os, glob
from PIL import Image, ImageFilter
F2,F1,OUT=sys.argv[1:4]; only=sys.argv[4:]
VF='scale=2160:3840:flags=lanczos,unsharp=5:5:0.6'
# key: (file, in, dur, slow source start or None)
C={'2A':(F2+'/2A.mp4',1.3,2.5,None),'E2':(F1+'/E.mp4',2.5,2.5,None),
 '2B':(F2+'/2B.mp4',0.5,3.5,1.5),'2C':(F2+'/2C.mp4',0.4,3.5,1.4),'2D':(F2+'/2D.mp4',0.5,3.5,1.5),'2E':(F2+'/2E.mp4',1.0,3.5,2.0),
 '3A':(F2+'/3A.mp4',0.8,2.5,None),'3B':(F2+'/3B.mp4',0.5,2.5,None),'3D':(F2+'/3D.mp4',1.0,4.0,None),
 '4A':(F2+'/4A.mp4',1.2,2.5,None),'E4':(F1+'/E.mp4',3.0,2.5,None),'4B':(F2+'/4B.mp4',0.5,3.0,None),'4D':(F2+'/4D.mp4',0.5,3.5,None),
 '5A':(F2+'/5A.mp4',0.3,2.5,None),'5B':(F2+'/5B.mp4',0.5,3.5,None),'5C':(F2+'/5C.mp4',0.5,3.5,None),'5D':(F2+'/5D.mp4',3.0,3.0,None)}
def run(a): subprocess.run(['ffmpeg','-v','error','-y']+a,check=True)
for k,(f,i,d,slow) in C.items():
    if only and k not in only: continue
    o=f'{OUT}/{k}'; os.makedirs(o,exist_ok=True)
    for x in glob.glob(o+'/*.jpg'): os.remove(x)
    s=max(0,i-0.2)
    if slow is None:
        run(['-ss',str(s),'-t',str(d+0.4),'-i',f,'-vf','fps=30,'+VF,'-q:v','3',o+'/%04d.jpg'])
    else:
        run(['-ss',str(s),'-t',str(slow-s),'-i',f,'-vf','fps=30,'+VF,'-q:v','3',o+'/%04d.jpg'])
        n=len(glob.glob(o+'/*.jpg')); need=int(round((d+0.4)*30))-n
        run(['-ss',str(slow),'-t','0.75','-i',f,'-vf','setpts=5*PTS,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,'+VF,'-frames:v',str(need),'-start_number',str(n+1),'-q:v','3',o+'/%04d.jpg'])
    if k=='4B':  # dailies: paint a blank cream card over the face photo on the board (no likenesses)
        fr=sorted(glob.glob(o+'/*.jpg'))
        for j,p in enumerate(fr):
            im=Image.open(p).convert('RGB'); dx=int(36*j/len(fr))
            x0,y0,x1,y1=2*178+dx,2*330,2*312+dx,2*484
            src=im.crop((2*70+dx,2*425,2*70+dx+(x1-x0),2*425+(y1-y0)))  # the blank card below-left
            m=Image.new('L',(x1-x0,y1-y0),0); m.paste(255,(10,10,x1-x0-10,y1-y0-10)); m=m.filter(ImageFilter.GaussianBlur(5))
            im.paste(src,(x0,y0),m); im.save(p,quality=92)
    print(k,len(glob.glob(o+'/*.jpg')),flush=True)
