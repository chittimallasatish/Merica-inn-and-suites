import subprocess,sys,cv2,numpy as np
from shots import *
TAIL=5
def go(s,pre=False):
    n,f,ss,seg,cr,h,_,z=s; m='bt2020' if h else 'bt709'
    W,H=(540,960) if pre else (2160,3840)
    total=round(sum(d for d,_ in seg)*30)+TAIL
    src=O+f; fps=60 if f in('133.mov','128.mov','148.mov','145.mov','146.mov','124.mov') else 30
    # output-frame -> source time
    ts=[];t=ss
    for d,sp in seg:
        for _ in range(round(d*30)): ts.append(t); t+=sp/30
    while len(ts)<total: ts.append(t); t+=seg[-1][1]/30
    dur=ts[-1]-ss+.2
    c=f"crop=608:1080:x='(iw-608)*({cr[0]}+({cr[1]}-{cr[0]})*min(t/{dur-.2:.3f}\\,1))':y=0," if cr else ''
    up=f"scale={W}:{H}:flags=lanczos:in_color_matrix={m},format=gbrp16le,lut3d=lut/{n}.cube:interp=tetrahedral"
    if f not in('133.mov','128.mov','148.mov','145.mov','146.mov','124.mov') and not pre: up+=",unsharp=7:7:0.6:7:7:0"
    mi='minterpolate=fps=90:mi_mode=mci:mc_mode=aobmc:vsbmc=1,' if n=='road' else ''
    if n=='road': fps=90
    elif seg[-1][1]<1 and fps==30: mi='minterpolate=fps=60:mi_mode=blend,'; fps=60
    p=subprocess.Popen(['ffmpeg','-v','error','-ss',str(ss),'-t',str(dur),'-i',src,'-vf',c+(f'fps={fps},' if not mi else mi)+up+',format=bgr24','-f','rawvideo','-'],stdout=subprocess.PIPE)
    o=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','scale=out_color_matrix=bt709:out_range=tv,format=yuv420p','-c:v','libx264','-preset','veryfast','-crf','12' if not pre else '18','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709',f'{"t" if pre else "sh"}/{n}.mp4'],stdin=subprocess.PIPE)
    k=-1;fr=None
    for i,x in enumerate(ts):
        w=int(round((x-ss)*fps))
        while k<w:
            b=p.stdout.read(W*H*3)
            if len(b)<W*H*3: print(n,'short at',i,total); k=10**9; break
            fr=np.frombuffer(b,np.uint8).reshape(H,W,3); k+=1
        q=z[0]+(z[1]-z[0])*i/total; a=fr
        if q!=1: a=cv2.warpAffine(fr,np.float32([[q,0,W/2*(1-q)],[0,q,H*.52*(1-q)]]),(W,H),flags=cv2.INTER_LANCZOS4 if not pre else 1)
        o.stdin.write(a.tobytes())
    o.stdin.close();o.wait();p.kill();print(n,total,flush=True)
if __name__=='__main__':
    pre=sys.argv[1]=='pre'
    for n in sys.argv[2:]: go(next(s for s in S if s[0]==n),pre)
