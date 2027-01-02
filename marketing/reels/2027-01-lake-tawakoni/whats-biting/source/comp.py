import cv2,numpy as np,subprocess,sys
from PIL import Image,ImageDraw,ImageFont
from shots import S
W,H=2160,3840; X=3
D=[round(sum(d for d,_ in s[3])*30) for s in S]; cut=np.cumsum([0]+D); HOT=cut[-1]; END=HOT+round(7.8*30)
SER='merriweather-latin-800-normal.ttf'
def F(f,z): return ImageFont.truetype(f,z)
# ---- text: list of (t0,t1,lines,[word times]) word-by-word film subtitles
SUB=[(.3,3.45,["Out here, nobody asks","what you do for a living."],3.0),(3.75,5.85,["They just ask","what's biting."],1.5),
(6.2,8.0,["So, you throw the net."],1.2),(13.25,14.9,["Then you wait."],.9),(15.9,17.8,["You wait some more."],1.05),
(18.2,20.85,["And then the whole day","happens at once."],2.2),(29.7,33.45,["Then you head back in","the last of the light,","smiling at nothing."],3.5),
(34.0,36.9,["There's a warm bed","waiting in Wills Point."],2.45)]
def glow(im):  # soft dark halo for legibility
    a=np.array(im.split()[3]).astype(np.float32); b=cv2.GaussianBlur(a,(0,0),26)*1.35; c=cv2.GaussianBlur(a,(0,0),7)*.9
    al=np.clip(np.maximum(b,c),0,255)*.9; return a/255,al/255
def words(lines,size=166,yc=.69):
    f=F(SER,size); lh=int(size*1.34); y0=int(H*yc-lh*len(lines)/2); out=[]
    for k,l in enumerate(lines):
        w=f.getlength(l); x=(W-w)/2
        for wd in l.split():
            im=Image.new('RGBA',(W,lh+120),(0,0,0,0)); ImageDraw.Draw(im).text((x,60),wd,font=f,fill='white'); a,g=glow(im)
            out.append((y0+k*lh-60,a,g,len(wd))); x+=f.getlength(wd+' ')
    return out
TX=[(a,b,words(l),d) for a,b,l,d in SUB]
def spaced(t,size,sp):
    f=F(SER,size); w=sum(f.getlength(c)+sp for c in t)-sp; im=Image.new('RGBA',(W,int(size*1.6)),(0,0,0,0)); d=ImageDraw.Draw(im); x=(W-w)/2
    for c in t: d.text((x,size*.15),c,font=f,fill='white'); x+=f.getlength(c)+sp
    return glow(im)
T1,T2,T3=spaced('LAKE',150,70),spaced('TAWAKONI',286,26),spaced('TEXAS',92,66)
def put(fr,y,a,g,al):
    if al<=0: return
    y=int(y);h=a.shape[0]; cols=np.where((g.max(0)>.01))[0]; x0,x1=cols[0],cols[-1]+1
    r=fr[y:y+h,x0:x1].astype(np.float32); A=(a[:,x0:x1]*al)[...,None]; G=(g[:,x0:x1]*al)[...,None]
    r=r*(1-G*.8); r=r*(1-A)+250*A; fr[y:y+h,x0:x1]=r.astype(np.uint8)
ez=lambda u:(lambda v:v*v*(3-2*v))(min(1,max(0,u)))
# ---- hotel
def card():
    w,h=1900,900; im=Image.new('RGBA',(W,h+120),(0,0,0,0)); d=ImageDraw.Draw(im); x=(W-w)//2
    d.rounded_rectangle((x,40,x+w,40+h),56,fill=(255,255,255,255)); nav=(1,42,77,255)
    def c(t,f,y,col=nav): d.text(((W-f.getlength(t))/2,y),t,font=f,fill=col)
    R='rubik-latin-700-normal.ttf'
    c('Book direct and save 10%',F(SER,132),95)
    d.rounded_rectangle((x+90,310,x+w-90,530),44,fill=nav); c('Call now (903) 873-7500',F(R,126),345,(255,255,255,255))
    c('Book now mericainnandsuites.com',F(R,102),570)
    c('18 minutes to Lake Tawakoni State Park',F('rubik-latin-500-normal.ttf',84),718)
    c('Rooms and discount subject to availability',F('rubik-latin-400-normal.ttf',66),832)
    return np.array(im)
CARD=None;GOLD=None
def sky(g):
    q=cv2.resize(g,None,fx=.25,fy=.25,interpolation=cv2.INTER_AREA).astype(np.float32); h=q.shape[0]
    m=((q[...,0]>q[...,2]+45)).astype(np.uint8); m[int(h*.475):]=0
    _,lb=cv2.connectedComponents(m); m=(lb==lb[5,5]).astype(np.uint8); m=cv2.erode(cv2.morphologyEx(m,cv2.MORPH_CLOSE,np.ones((9,9),np.uint8)),np.ones((7,7),np.uint8)).astype(np.float32)
    b=cv2.GaussianBlur(q*m[...,None],(0,0),30)/(cv2.GaussianBlur(m,(0,0),30)[...,None]+1e-4)
    a=cv2.resize(cv2.GaussianBlur(m,(0,0),2),(g.shape[1],g.shape[0]))[...,None]; b=cv2.resize(b,(g.shape[1],g.shape[0]),interpolation=cv2.INTER_CUBIC)
    b=b+np.random.default_rng(1).normal(0,1.2,g.shape[:2])[...,None]
    return np.clip(g*(1-a)+b*a,0,255).astype(np.uint8)
def hotel(i):
    global CARD,GOLD
    if GOLD is None:
        g=cv2.imread('/tmp/r/gold.jpg'); GOLD=g[:,(6144-4320)//2-0:(6144+4320)//2]; GOLD=cv2.resize(GOLD,(int(W*1.2),int(H*1.2)),interpolation=cv2.INTER_AREA); GOLD=sky(GOLD); CARD=card()
    t=i/30; z=1.0+.05*min(1,t/7.8); p=ez((t-3.2)/.9); s=z/1.2
    cy=H*.44; A=np.float32([[s,0,W/2*(1-z)],[0,s,cy*(1-z)-p*H*.0]])
    fr=cv2.warpAffine(GOLD,A,(W,H),flags=cv2.INTER_AREA if s<.9 else cv2.INTER_LINEAR)
    dim=.55*ez((t-.1)/.5)*(1-p); g=np.clip((np.arange(H)/H-.5)/.12,0,1)*np.clip((.90-np.arange(H)/H)/.1,0,1)
    fr=(fr*(1-dim*g)[:,None,None]).astype(np.uint8)
    if p>0:
        y=int(H*.535+(1-p)*260); a=(CARD[...,3:]/255.*p).astype(np.float32); h=CARD.shape[0]
        r=fr[y:y+h].astype(np.float32); fr[y:y+h]=(r*(1-a)+CARD[...,2::-1]*a).astype(np.uint8)
    return fr
caps={}
def src(k,j):
    if k==len(S): return hotel(j)
    if k not in caps: caps[k]=[cv2.VideoCapture(f'sh/{S[k][0]}.mp4'.replace('wake.','wake2.')),0,None]
    c=caps[k]
    if c[1]!=j and c[1]<j:
        while c[1]<j: c[0].grab(); c[1]+=1
    elif c[1]>j: c[0].set(1,j); c[1]=j
    ok,f=c[0].read(); c[1]+=1
    return f
yy,xx=np.mgrid[0:H:8,0:W:8].astype(np.float32); vig=1-.20*np.clip(((xx/W-.5)**2*1.5+(yy/H-.5)**2)*2.1-.25,0,1); vig=cv2.resize(vig,(W,H))[...,None]
_y=np.arange(H)/H; BAND=(np.clip((_y-.52)/.12,0,1)*np.clip((.90-_y)/.12,0,1)).astype(np.float32)[:,None,None]
def frame(i):
    k=int(np.searchsorted(cut,i,side='right')-1); k=min(k,len(S)); j=i-cut[k]
    fr=src(k,j)
    if k>0 and j<X:
        o=src(k-1,D[k-1]+j); u=(j+1)/(X+1); fr=cv2.addWeighted(fr,u,o,1-u,0)
    fr=fr.copy()
    if k<len(S): fr=(fr*vig).astype(np.uint8)
    t=i/30
    sd=max([ez((t-a)/.3)*(1-ez((t-b+.25)/.25)) for a,b,_,_ in TX if a<=t<b] or [0])
    if sd>0 and k<len(S): fr=cv2.multiply(fr,BAND*sd*-.34+1,dtype=0) if False else (fr*(1-.36*sd*BAND)).astype(np.uint8)
    for a,b,ws,d in TX:
        if a-.05<=t<b:
            tot=sum(w[3]+1 for w in ws); acc=0; out=1-ez((t-(b-.2))/.2)
            for y,A,G,n in ws:
                put(fr,y+14*(1-ez((t-a-acc/tot*d)/.25)),A,G,ez((t-a-acc/tot*d)/.25)*out); acc+=n+1
    if 10.45<=t<12.55:
        o=1-ez((t-12.25)/.3)
        put(fr,H*.165,*T1,ez((t-10.5)/.5)*o); put(fr,H*.212,*T2,ez((t-10.6)/.5)*o); put(fr,H*.312,*T3,ez((t-11.0)/.5)*o)
    return fr
if __name__=='__main__':
    if sys.argv[1]=='still':
        for t in sys.argv[2:]: cv2.imwrite(f't/c{t}.jpg',cv2.resize(frame(round(float(t)*30)),(540,960),interpolation=cv2.INTER_AREA))
    else:
        n,N=int(sys.argv[1]),int(sys.argv[2]); a,b=END*n//N,END*(n+1)//N
        p=subprocess.Popen(f'ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 30 -i - -vf noise=alls=5:allf=t,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset veryfast -threads 2 -crf 16 -maxrate 30M -bufsize 40M -g 60 -colorspace bt709 -color_primaries bt709 -color_trc bt709 out_{n}.mp4'.split(),stdin=subprocess.PIPE)
        for i in range(a,b): p.stdin.write(frame(i).tobytes())
        p.stdin.close();p.wait();print('ok',n,flush=True)
