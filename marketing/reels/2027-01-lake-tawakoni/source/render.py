import cv2,numpy as np,subprocess,sys
from spec import R
cv2.setNumThreads(1)
W,H,F=2160,3840,30;D=5/30
N=sys.argv[1];S=R[N];CUT=S['cut'];NS=len(CUT)-1;G=S['grade'];SH=S['shots']+[('g',)]
ease=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
def lut(c,b=0):
    x=np.arange(256)/255;y=x+c*(x-.5)*4*x*(1-x)+b*4*x*(1-x);return (y.clip(0,1)*255).astype(np.uint8)
L={'day':lut(.18,.02),'none':lut(.06,.0),'cold':lut(.22,-.05)}
def grade(im):
    im=cv2.LUT(im,L[G])
    if G=='day':
        g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR);im=cv2.addWeighted(im,1.14,g,-.14,0)
    if G=='cold':
        g=cv2.cvtColor(cv2.cvtColor(im,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR);im=cv2.addWeighted(im,.42,g,.58,0);im=cv2.addWeighted(im,1,np.full_like(im,(16,4,0)),.55,0)
    return im
class Clip:
    def __init__(s,n,t0):
        s.c=cv2.VideoCapture(f'/tmp/clips/{n}.mp4');s.fps=s.c.get(5);s.i=int(t0*s.fps+.5)-1;s.f=None
        if s.i>=0:s.c.set(1,s.i+1)
    def at(s,t):
        k=int(t*s.fps+.5)
        while s.i<k:
            ok,f=s.c.read();s.i+=1
            if not ok:s.i=k;break
            s.new=f
            if s.i>=k:s.f=cv2.addWeighted(f,1.4,cv2.GaussianBlur(f,(0,0),1.6),-.4,0)
        return s.f
_r={}
def warp(im,z,cx,cy):
    h,w=im.shape[:2];vw=min(w,h*9/16)/z;k=W/vw;vh=H/k
    x=min(max(cx*w-vw/2,0),w-vw);y=min(max(cy*h-vh/2,0),h-vh)
    return cv2.warpAffine(im,np.float64([[k,0,-x*k+.5*k-.5],[0,k,-y*k+.5*k-.5]]),(W,H),flags=cv2.INTER_CUBIC if k>1 else cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
BLUR={72:[(1800,1118,110,40)]}
def photo(n):
    if n not in _r:
        im=cv2.imread(n if isinstance(n,str) else f'/tmp/clips/{n}.jpg')
        for x,y,w,h in BLUR.get(n,[]):im[y:y+h,x:x+w]=cv2.GaussianBlur(im[y:y+h,x:x+w],(0,0),9)
        _r[n]=im if isinstance(n,str) else cv2.addWeighted(im,1.3,cv2.GaussianBlur(im,(0,0),1.5),-.3,0)
    return _r[n]
def gold(t):
    if 'g' not in _r:
        g=cv2.imread('gold.jpg');h,w=g.shape[:2];x=(w-h*9//16)//2;_r['g']=cv2.resize(g[:,x:x+h*9//16],(3000,5333),interpolation=cv2.INTER_AREA)
    e=ease((t-.35)/.8);z=1.0+.36*e+.012*t/5;y0=.25*5333*e;w=3000/z;h=w*16/9;x0=(3000-w)/2;y0=min(y0,5333-h);k=W/w
    return cv2.warpAffine(_r['g'],np.float64([[k,0,-x0*k],[0,k,-y0*k]]),(W,H),flags=cv2.INTER_LINEAR)
def shot(i,t):
    i=min(i,len(S['shots'])-1);s=SH[i];u=t-CUT[i];p=u/(CUT[i+1]-CUT[i])
    if s[0]=='g':return gold(max(0,u))
    if s[0]=='b':return warp(photo('breakfast.jpg'),1.0+.08*p,.24+.05*p,.5)
    if s[0]=='p':z=s[2];c=s[3];return grade(warp(photo(s[1]),z[0]+(z[1]-z[0])*p,*c))
    sp=s[5] if len(s)>5 else 1
    if i not in _r:_r[i]=Clip(s[1],max(0,s[2]+u*sp))
    z=s[3];c=s[4];return grade(warp(_r[i].at(max(0,s[2]+u*sp)),z[0]+(z[1]-z[0])*p,*c))
_c={}
def over(im,name,cx,top,s,a):
    if name not in _c:_c[name]=cv2.imread(f'img/{name}.png',-1)
    c=_c[name];h,w=c.shape[:2]
    if s!=1:c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR)
    H2,W2=c.shape[:2];x=int(cx*2-W2/2);y=int(top*2-60+(h-H2)/2)
    y1=min(H,y+H2);x0=max(0,x);x1=min(W,x+W2)
    if y1<=y:return
    c=c[:y1-y,x0-x:x1-x];al=(c[...,3:].astype(np.float32)*(a/255));r=im[y:y1,x0:x1]
    r[:]=(r*(1-al)+c[...,:3]*al+.5).astype(np.uint8)
def frame(n):
    t=n/F;i=max(k for k in range(NS) if t>=CUT[k]-1e-6);last=NS-1
    im=shot(i if i<last else last-1,t)
    j=min(i,last-1)
    if j<last-1 and t>=CUT[j+1]-D-1e-6:im=cv2.addWeighted(im,1-(w:=ease((t-CUT[j+1]+D)/(2*D)+.05)),shot(j+1,t),w,0)
    elif i==j and j>0 and t<CUT[j]+D-1e-6:im=cv2.addWeighted(shot(j-1,t),1-(w:=ease((t-CUT[j]+D)/(2*D)+.05)),im,w,0)
    im=im.copy()
    for k,(y,_,_) in enumerate(S['cap']):
        a=CUT[k]+(.22 if k else 0);b=CUT[k+1]-D-.02
        if a<=t<b:
            q=1 if k==0 and t<.2 else min(1,(t-a+1/F)/.2);s=.86+.14*(1-(1-q)**3)+.03*np.sin(np.pi*q)
            over(im,f'{N}{k}',540,y,1 if q>=1 else s,min(1,q*1.6)*min(1,(b-t)/.1))
    a=CUT[last]+.1
    if t>=a:
        q=min(1,(t-a)/.65);e=1-(1-q)**3;over(im,N+'end',540,760+1200*(1-e),1,1)
    return im
T=int(round(CUT[-1]*F))
if __name__=='__main__':
    if sys.argv[2]=='still':
        o=[cv2.resize(frame(round(float(x)*30)),(270,480),interpolation=cv2.INTER_AREA) for x in sys.argv[4:]]
        while len(o)%8:o.append(o[0]*0)
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(o[k:k+8]) for k in range(0,len(o),8)]))
    elif sys.argv[2]=='cover':cv2.imwrite(sys.argv[3],cv2.resize(frame(round(float(sys.argv[4])*30)),(1080,1920),interpolation=cv2.INTER_AREA),[1,93])
    else:
        i,n=int(sys.argv[2]),int(sys.argv[3]);a,b=T*i//n,T*(i+1)//n
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv -c:v libx264 -preset faster -threads 1 -b:v 15M -maxrate 20M -bufsize 30M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 out/{N}_{i}.mp4'.split(),stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(frame(k).data)
        p.stdin.close();sys.exit(p.wait())
