# The dog's side of the story. 2160x3840, 30 fps, 30 s. python3 render.py still|chunk i n
import cv2,numpy as np,subprocess,sys
cv2.setNumThreads(1)
W,H,F=2160,3840,30;D=5/30
CUT=[0,5,9,14,18,20.5,22.5,25,30]
CAP=[('c0',.15,1.65,265),('c1',1.75,3.25,265),('c2',3.4,4.78,265),('c3',5.22,6.85,1290),('c4',6.95,8.78,1300),('c5',10.0,13.75,1372),('c6',14.5,17.75,238),('c7',18.2,20.3,300),('c8',20.7,22.3,1330),('c9',22.8,24.8,330)]
P='/mnt/project-files/marketing/photos/'
ease=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)))
class Clip:
    def __init__(s,n):s.c=cv2.VideoCapture(f'clips/{n}.mp4');s.i=-1;s.f=None
    def at(s,t):
        k=min(188,int(t*24+.01))
        while s.i<k:
            ok,f=s.c.read()
            if not ok:break
            s.f=f;s.i+=1
            if s.i==k:s.f=cv2.addWeighted(f,1.45,cv2.GaussianBlur(f,(0,0),1.6),-.45,0)
        return s.f
C={}
def clip(key,n,t,z,cx,cy):
    f=C.setdefault(key,Clip(n)).at(t);k=2*z;w,h=W/k,H/k
    x=min(max(cx-w/2,0),1080-w);y=min(max(cy-h/2,0),1920-h)
    return cv2.warpAffine(f,np.float64([[k,0,-x*k+.5*k-.5],[0,k,-y*k+.5*k-.5]]),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
RS,RX=2.3,520;_r={}
def room():
    if 'r' not in _r:
        r=cv2.imread(P+'2026-pro/Merica-King-Room-Pro.png')[:,RX:RX+1010];_r['r']=cv2.resize(r,None,fx=RS,fy=RS,interpolation=cv2.INTER_CUBIC)
    return _r['r']
def dogroom(k):
    if _r.get('k')==k:return _r['d']
    from bed import SX,SY,ROT
    R=room();h,w=R.shape[:2]
    if 'D' not in _r:
        _r['D']=np.load('clips/dog.npy',mmap_mode='r')
    dog=np.array(_r['D'][k]);cx,cy=(1100-RX)*RS,935*RS
    M=cv2.getRotationMatrix2D((0,0),ROT,1)[:,:2]@np.diag([SX*RS,SY*RS]);c=M@np.float64([560,1000]);A=np.hstack([M,[[cx-c[0]],[cy-c[1]]]])
    # tighten the cut-out and pull clean fur colour out to the edge, so no grey outline is left
    a=cv2.morphologyEx(dog[...,3],cv2.MORPH_CLOSE,np.ones((9,9),np.uint8));K=lambda n:cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(n,n))
    core=(cv2.erode(a,K(17))>200).astype(np.float32);b=cv2.GaussianBlur(core,(0,0),6)[...,None]
    fill=cv2.GaussianBlur(dog[...,:3]*core[...,None],(0,0),6)/np.maximum(b,.004);m=cv2.GaussianBlur(core,(0,0),3)[...,None]*1.0
    ok=np.clip(b/.02,0,1);m=1-(1-m)*ok*.8
    dog[...,:3]=(dog[...,:3]*m+fill*(1-m)).clip(0,255).astype(np.uint8)
    a=cv2.GaussianBlur(cv2.erode(a,K(7)),(0,0),1.0);dog[...,3]=a;pm=dog.copy();pm[...,:3]=(dog[...,:3].astype(np.uint16)*a[...,None]//255).astype(np.uint8)
    d=cv2.warpAffine(pm,A,(w,h),flags=cv2.INTER_CUBIC);al=d[...,3].astype(np.float32)/255
    q=.25*2.3;s=cv2.resize(al,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA)
    s1=cv2.GaussianBlur(np.roll(s,(int(9*q),int(5*q)),(0,1)),(0,0),7*q)*.62;s2=cv2.GaussianBlur(np.roll(s,(int(28*q),int(18*q)),(0,1)),(0,0),24*q)*.44
    sh=np.maximum(s1,s2);yy=np.arange(sh.shape[0])/q;sh*=np.clip((yy-790)/90,0,1)[:,None]      # only on the bed, not on the wall
    sh=cv2.resize(sh,(w,h))[...,None]
    o=R*(1-sh)+np.float32([15,19,24])*sh
    o=o*(1-al[...,None])+d[...,:3]*np.float32([1.05,1.06,1.09])
    _r['d']=o.clip(0,255).astype(np.uint8);_r['k']=k
    return _r['d']
def cam(img,cx,cy,w):           # photo coordinates
    k=W/(w*RS);h=w*16/9;x=(cx-w/2-RX)*RS;y=min(max(cy-h/2,0),1654-h)*RS
    return cv2.warpAffine(img,np.float64([[k,0,-x*k],[0,k,-y*k]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
def gold(t):
    if 'g' not in _r:
        g=cv2.imread(GOLD);h,w=g.shape[:2];x=(w-h*9//16)//2;_r['g']=cv2.resize(g[:,x:x+h*9//16],(3000,5333),interpolation=cv2.INTER_AREA)
    e=ease((t-.55)/.8);z=1.0+.36*e+.012*t/5;y0=.25*5333*e;w=3000/z;h=w*16/9;x0=(3000-w)/2;y0=min(y0,5333-h);k=W/w
    return cv2.warpAffine(_r['g'],np.float64([[k,0,-x0*k],[0,k,-y0*k]]),(W,H),flags=cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
GOLD=P+'Merica-Golden-Entrance-8K.jpg'
def shot(i,t):
    u=t-CUT[i];p=u/(CUT[i+1]-CUT[i])
    if i==0:return clip(0,1,.6+u,1+.05*p,540,1000)
    if i==1:return clip(1,2,1.15+u,1.03+.05*p,540,800)
    if i==2:return clip(2,3,.7+u,1.0+.03*p,540,960)
    if i==3:return clip(3,4,2.6+u,1.02+.04*p,540,960)
    if i==4:return cam(room(),1030+15*p,830,920-35*p)
    if i==5:return clip(5,1,5.6+u,1.76+.05*p,290,1400)
    if i==6:return cam(dogroom(int((u+.2)*24)),1055+10*p,880,890-45*p)
    return gold(max(0,u))
_c={}
def over(im,name,cx,top,s,a):
    if name not in _c:
        c=cv2.imread(f'img/{name}.png',-1);_c[name]=c
    c=_c[name];h,w=c.shape[:2]
    if s!=1:c=cv2.resize(c,None,fx=s,fy=s,interpolation=cv2.INTER_AREA if s<1 else cv2.INTER_LINEAR)
    H2,W2=c.shape[:2];x=int(cx*2-W2/2);y=int(top*2-60+(h-H2)/2)
    y1=min(H,y+H2);x0=max(0,x);x1=min(W,x+W2)
    if y1<=y:return
    c=c[:y1-y,x0-x:x1-x];al=(c[...,3:].astype(np.float32)*(a/255));r=im[y:y1,x0:x1]
    r[:]=(r*(1-al)+c[...,:3]*al+.5).astype(np.uint8)
def frame(n):
    t=n/F;i=max(k for k in range(8) if t>=CUT[k]-1e-6)
    im=shot(i,t)
    if i<7 and t>=CUT[i+1]-D-1e-6:im=cv2.addWeighted(im,1-(w:=ease((t-CUT[i+1]+D)/(2*D)+.05)),shot(i+1,t),w,0)
    elif i>0 and t<CUT[i]+D-1e-6:im=cv2.addWeighted(shot(i-1,t),1-(w:=ease((t-CUT[i]+D)/(2*D)+.05)),im,w,0)
    im=im.copy() if im is _r.get('r') else im
    for c,a,b,y in CAP:
        if a<=t<b:
            q=min(1,(t-a+1/F)/.2);s=.86+.14*(1-(1-q)**3)+.03*np.sin(np.pi*q)
            over(im,c,540,y,1 if q>=1 else s,min(1,q*1.6)*min(1,(b-t)/.1))
    if t>=25.55:
        q=min(1,(t-25.55)/.65);e=1-(1-q)**3;over(im,'end',540,790+1200*(1-e),1,1)
    return im
if __name__=='__main__':
    if sys.argv[1]=='still':
        ts=[float(x) for x in sys.argv[3:]];o=[]
        for t in ts:o.append(cv2.resize(frame(round(t*30)),(270,480),interpolation=cv2.INTER_AREA))
        while len(o)%6:o.append(o[0]*0)
        cv2.imwrite(sys.argv[2],np.vstack([np.hstack(o[k:k+6]) for k in range(0,len(o),6)]))
    else:
        i,n=int(sys.argv[2]),int(sys.argv[3]);a,b=900*i//n,900*(i+1)//n
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt rgb24 -s {W}x{H} -r 30 -i - -c:v libx264 -preset faster -threads 2 -b:v 13M -maxrate 18M -bufsize 26M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -vf scale=out_color_matrix=bt709:out_range=tv p{n}_{i}.mp4'.split(),stdin=subprocess.PIPE)
        for k in range(a,b):p.stdin.write(cv2.cvtColor(frame(k),cv2.COLOR_BGR2RGB).data)
        p.stdin.close();sys.exit(p.wait())
