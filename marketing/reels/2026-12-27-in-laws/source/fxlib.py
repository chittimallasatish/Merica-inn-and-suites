import numpy as np,subprocess,wave,sys
SR=44100
rng=np.random.default_rng(3)
tt=lambda d:np.arange(int(d*SR))/SR
def load(p):
    r=subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar','44100','-'],capture_output=True).stdout
    return np.frombuffer(r,np.float32).reshape(-1,2).copy()
class Mix:
    def __init__(s,D):s.D=D;s.n=int(D*SR);s.fx=np.zeros((s.n+4*SR,2),np.float32);s.mu=np.zeros((s.n,2),np.float32)
    def add(s,x,t,g,pan=0):
        i=int(t*SR);x=x.astype(np.float32)[:max(0,len(s.fx)-i)];s.fx[i:i+len(x),0]+=x*g*(1-max(0,pan));s.fx[i:i+len(x),1]+=x*g*(1+min(0,pan))
    def music(s,a,src,t0,t1,fi=.02,fo=.05):
        n=int((t1-t0)*SR);q=a[int(src*SR):][:n].copy();e=np.ones(len(q));f=int(fi*SR);e[:f]=np.linspace(0,1,f);f=int(fo*SR);e[-f:]*=np.linspace(1,0,f);i=int(t0*SR);q=(q*e[:,None])[:s.n-i];s.mu[i:i+len(q)]+=q
    def save(s,name,mg=.75,fg=.8):
        r=np.sqrt((s.mu**2).mean());y=s.mu*(.16/r)*mg/.75+s.fx[:s.n]*fg;e=int(.35*SR);y[-e:]*=np.linspace(1,0,e)[:,None]
        y=np.tanh(y*1.05)/1.05;W=wave.open(name+'_0.wav','wb');W.setnchannels(2);W.setsampwidth(2);W.setframerate(SR);W.writeframes((np.clip(y,-1,1)*32767).astype(np.int16).tobytes());W.close()
        import json,re
        o=subprocess.run(['ffmpeg','-hide_banner','-i',name+'_0.wav','-af','loudnorm=I=-14:TP=-1.5:LRA=11:print_format=json','-f','null','-'],capture_output=True,text=True).stderr
        d=json.loads(o[o.rindex('{'):o.rindex('}')+1]);g=-14-float(d['input_i'])
        subprocess.run(['ffmpeg','-y','-v','error','-i',name+'_0.wav','-af',f'volume={g}dB,alimiter=limit=0.8:level=false:attack=2:release=60','-ar','48000',name+'.wav'])
        o=subprocess.run(['ffmpeg','-hide_banner','-i',name+'.wav','-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr
        print(name,re.findall(r'I:\s+(\S+) LUFS',o)[-1],'LUFS peak',re.findall(r'Peak:\s+(\S+)',o)[-1])
def hit(a,lo,hi):
    m=a.mean(1);h=441;n=len(m)//h;e=np.sqrt((m[:n*h].reshape(n,h)**2).mean(1));on=np.maximum(0,np.diff(np.log(e+1e-3),prepend=0));on=np.convolve(on,np.ones(3),'same')
    return max(range(int(lo*100),int(hi*100)),key=lambda i:on[i])/100-.01
def lp(x,f):
    X=np.fft.rfft(x);fr=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X/(1+(fr/f)**4),len(x))
def bp(x,a,b):
    X=np.fft.rfft(x);fr=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X*((fr>a)&(fr<b)),len(x))
def jingle(d=.35):
    t=tt(d);x=0
    for f in (4200,5130,6240,7480):x=x+np.sin(2*np.pi*f*(1+rng.uniform(-.02,.02))*t)
    return x/4*np.exp(-t*14)
def thud():t=tt(.25);return np.sin(2*np.pi*(95*t-60*t*t))*np.exp(-t*20)+.25*lp(rng.standard_normal(len(t)),900)*np.exp(-t*50)
def boing(f=230,d=.45):t=tt(d);return np.sin(2*np.pi*f*t+5*np.sin(2*np.pi*11*t)*np.exp(-t*5))*np.exp(-t*7)
def whoosh():t=tt(.4);return bp(rng.standard_normal(len(t)),300,2600)*np.sin(np.pi*t/.4)**2
def pop():t=tt(.09);return np.sin(2*np.pi*(420*t+2600*t*t))*np.exp(-t*38)
def click():t=tt(.03);return bp(rng.standard_normal(len(t)),1500,6000)*np.exp(-t*170)
def scratch():
    t=tt(.42);n=rng.standard_normal(len(t));e=np.abs(np.sin(np.pi*t/.21))**.6;fm=900+1500*np.abs(np.sin(np.pi*t/.21))
    return (.55*np.sin(2*np.pi*np.cumsum(fm)/SR)*np.sign(np.sin(2*np.pi*np.cumsum(fm)/SR*.5))+.7*bp(n,700,5000))*e*np.exp(-t*2)
def snore(d=.75):
    t=tt(d);s=lp(np.sign(np.sin(2*np.pi*(62+8*np.sin(np.pi*t/d))*t)),620)*.6+lp(rng.standard_normal(len(t)),700)*.6
    return s*np.sin(np.pi*t/d)**1.5

def ding(f=1320):t=tt(.35);return (np.sin(2*np.pi*f*t)+.5*np.sin(2*np.pi*f*1.5*t)*(t>.06))*np.exp(-t*13)
def clang(f=610):t=tt(.6);return sum(np.sin(2*np.pi*f*r*t)*np.exp(-t*(6+k*3)) for k,r in enumerate((1,1.51,2.32,3.17)))/4
def chime(m,t0):
    for i,f in enumerate((1047,1319,1568,2093)):
        t=tt(.9);m.add(np.sin(2*np.pi*f*t)*np.exp(-t*5),t0+i*.07,.12)
