import numpy as np,subprocess,re
from scipy.signal import butter,sosfilt,fftconvolve
from scipy.ndimage import uniform_filter1d
from scipy.io import wavfile
from shots import S
SR=48000; T=41.4; N=int(T*SR); rng=np.random.default_rng(3); SP=10.5
def load(p,ss=None,t=None,ch=2):
    c=['ffmpeg','-v','error']+(['-ss',str(ss),'-t',str(t)] if ss is not None else [])+['-i',p,'-map','0:a:0','-f','f32le','-ac',str(ch),'-ar','48000','-']
    return np.frombuffer(subprocess.run(c,capture_output=True).stdout,np.float32).reshape(-1,ch).copy()
def bp(x,lo,hi): return sosfilt(butter(2,(lo,hi),'bp',fs=SR,output='sos'),x,axis=0)
def hp(x,f): return sosfilt(butter(2,f,'hp',fs=SR,output='sos'),x,axis=0)
def lp(x,f): return sosfilt(butter(2,f,'lp',fs=SR,output='sos'),x,axis=0)
db=lambda d:10**(d/20)
def fit(x): x=x[:N]; return np.pad(x,((0,N-len(x)),(0,0)))
def ir(sec,lo,hi):
    t=np.arange(int(sec*SR))/SR; x=rng.standard_normal((len(t),2))*np.exp(-6.9*t/sec)[:,None]; x=bp(x,lo,hi); x[:int(.012*SR)]=0; return x/np.sqrt((x**2).sum(0))
hall=ir(2.2,180,5200); room=ir(.5,250,6000)
def rev(x,h,w): return x+w*np.stack([fftconvolve(x[:,c],h[:,c])[:N] for c in(0,1)],1)
def pan(x,p): return x*np.array([min(1,1-p),min(1,1+p)])
# music
V={'gtr':(1,0,.25,-.18),'pno':(1.5,0,.45,.12),'str':(-4,0,.6,0),'cel':(3,0,.5,.2),'bas':(0,0,.05,0),'drm':(0,0,.3,0),'fid':(-3,0,.5,.15),'hrn':(-3,0,.6,-.1),'trm':(-2,0,.6,0)}
mus=np.zeros((N,2))
for s,(g,_,w,p) in V.items():
    x=fit(load(f'a/{s}.wav')); r=np.sqrt((x[np.abs(x).max(1)>1e-3]**2).mean()); 
    mus+=rev(pan(x,p)*db(g)*.06/r*(1 if s!='drm' else 1.15),hall,w)
# narrator: warm, close, lightly compressed
vo=np.zeros((N,2)); AT=[.3,3.8,6.25,11.1,13.25,15.9,18.25,29.7,34.1]
for i,a in enumerate(AT):
    x=load(f'/tmp/vo/F{i}.wav',ch=1)[:,0]; x=hp(x,70); x=x+.35*bp(x,110,240)+.18*hp(x,3500)
    e=np.sqrt(uniform_filter1d(x**2,int(.03*SR)))+1e-5; th=.09; x=x*np.where(e>th,(th/e)**.55,1); act=x[e>.02]; x*=.115/np.sqrt((act**2).mean())
    q=int(a*SR); vo[q:q+len(x)]+=x[:,None]*(1.45 if i==3 else 1.15 if i>=7 else 1); print(i,a,round(a+len(x)/SR,2))
env=uniform_filter1d((np.abs(vo).max(1)>.012).astype(float),int(.45*SR)); env=np.clip(env*1.6,0,1)
vo=rev(vo,room,.10)
tt=np.arange(N)/SR; mus*=db(-4.5*env-4*np.clip(1-abs(tt-11.95)/1.0,0,.6)/.6)[:,None]
# the lake itself: sound recorded with each shot, level-matched and cross-faded
lev={'wake':-25,'man':-37,'rods':-27,'net':-36,'calm':-33,'sunrod':-32,'lift':-34,'spray':-22,'deck':-22,'boat':-23,'reel':-22,'deck2':-22,'flip':-25,'fish':-38,'open':-27,'dusk':-34,'road':-36}
alt={'lift':('145.mov',13.2),'fish':('108.mov',9.2),'flip':('146.mov',4.35),'man':('128.mov',.9),'road':('108.mov',9.6)}
nat=np.zeros((N,2)); t0=0
for s in S:
    d=sum(a for a,_ in s[3]); f,ss=alt.get(s[0],(s[1],s[2])); xf=.15
    if s[0]=='net': ss=None
    if ss is not None:
        st=max(0,ss-xf); x=load('/tmp/o/'+f,st,d+2*xf); L=int((d+2*xf)*SR)
        while len(x)<L: x=np.concatenate([x,x[::-1]])
        x=hp(x[:L],90); x=lp(x,9000); x*=db(lev[s[0]])/np.sqrt((x**2).mean()); w=np.ones(L); k=int(2*xf*SR); w[:k]=np.sin(np.linspace(0,np.pi/2,k)); w[-k:]=np.cos(np.linspace(0,np.pi/2,k)); x*=w[:,None]
        q=int((t0-xf)*SR); c=max(0,-q); q=max(0,q); x=x[c:][:N-q]; nat[q:q+len(x)]+=x
    t0+=d
# net shot: quiet lake, then the real splash placed on the real frame, with a slowed layer under it
def put(x,t,g,fi=.05,fo=.3):
    a,b=int(fi*SR),int(fo*SR); x=x.copy(); x[:a]*=np.linspace(0,1,a)[:,None]; x[-b:]*=np.linspace(1,0,b)[:,None]; q=int(t*SR); x=x[:N-q]; nat[q:q+len(x)]+=x*g
bed=hp(load('/tmp/o/145.mov',5.5,4.0),90); g=db(-37)/np.sqrt((bed**2).mean()); put(np.concatenate([bed,bed[::-1]])[:int(7*SR)],5.8,g,.3,.5)
sp=hp(load('/tmp/o/145.mov',10.7,2.2),120); gs=.30/np.abs(sp).max(); put(sp,SP-.1,gs,.03,1.2)
slow=np.repeat(sp,2,axis=0); put(lp(slow,3000)[:int(2.6*SR)],SP-.15,gs*.7,.05,1.2)
# whoosh of the net opening
u=np.arange(int(1.5*SR))/SR; wh=bp(rng.standard_normal((len(u),2)),300,1800)*(np.sin(np.pi*np.minimum(1,u/1.5))**3)[:,None]; put(wh,8.3,.05)
nat*=db(-4*env)[:,None]
y=mus+nat*1.5+vo; y[:int(.04*SR)]*=np.linspace(0,1,int(.04*SR))[:,None]; f=int(.9*SR); y[-f:]*=np.linspace(1,0,f)[:,None]
wavfile.write('a/raw.wav',SR,y.astype(np.float32))
def lu(p):
    o=subprocess.run(['ffmpeg','-nostats','-hide_banner','-i',p,'-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(\S+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(\S+)',o)[-1])
g=-14-lu('a/raw.wav')[0]
for _ in range(3):
    subprocess.run(['ffmpeg','-y','-v','error','-i','a/raw.wav','-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=4:release=120,aresample=48000','-ar','48000','-c:a','pcm_s24le','a/mix.wav']); l=lu('a/mix.wav'); g+=-14-l[0]
print(l,'gain',g)
D=lambda x,a,b:int(round(20*np.log10(np.sqrt((x[int(a*SR):int(b*SR)]**2).mean())+1e-6)))
print('t  mus nat vo mix'); m=load('a/mix.wav')
for t in np.arange(0,41.4,.6): print('%.1f'%t,D(mus,t,t+.6),D(nat*1.5,t,t+.6),D(vo,t,t+.6),D(m,t,t+.6),end=' | ')
