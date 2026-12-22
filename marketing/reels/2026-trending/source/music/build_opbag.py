# Mix for Operation Bag Parts 2 to 5 (36 s each). Same rules as Part 1 (build_bagfilm.py): one continuous music bed,
# level-matched natural sound from the Flow clips cross-faded over the cuts, the SAME whoosh centred on every cut, story accents only.
# Cue sheets: marketing/reels/2026-santa-bag/PRODUCTION-PARTS-2-5.md (music director section).
# Usage: python3 build_opbag.py <part> <bed.wav> <dir with Part 2-5 clips> <dir with Part 1 clips> out.wav
import numpy as np, sys, subprocess, wave, os
SR=44100; D=36.0; N=int(D*SR)
part=int(sys.argv[1]); bedf,clips,clips1,out=sys.argv[2:6]
rng=np.random.default_rng(20+part)
def load(f,ss=None,t=None):
    c=['ffmpeg','-v','error']+(['-ss',str(ss),'-t',str(t)] if ss is not None else [])+['-i',f,'-f','s16le','-ac','2','-ar',str(SR),'-']
    return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.int16).reshape(-1,2).astype(np.float32)/32768
mus=np.zeros((N,2),np.float32); b=load(bedf)[:N]; mus[:len(b)]=b*0.5; fx=np.zeros((N,2),np.float32)
def put(buf,s,t,g=1.0,fi=0.02,fo=0.05):
    s=s.copy(); n=len(s); i=min(int(fi*SR),n//2); o=min(int(fo*SR),n//2)
    if i: s[:i]*=np.linspace(0,1,i)[:,None]
    if o: s[-o:]*=np.linspace(1,0,o)[:,None]
    k=int(t*SR); n=min(n,N-k)
    if n>0: buf[k:k+n]+=s[:n]*g
def mavg(x,w):
    c=np.cumsum(np.concatenate([np.zeros(w//2+1),x,np.zeros(w-w//2-1)]));return (c[w:]-c[:-w])/w
def gain(pts):
    # piecewise-linear gain in dB over the bed: [(t, dB), ...]
    t=np.arange(N)/SR; g=np.interp(t,[p[0] for p in pts],[p[1] for p in pts]); mus[:]*=(10**(g/20))[:,None]
def ride(t0,t1,target,win=0.4,maxg=3.2):
    i0,i1=int(t0*SR),int(t1*SR); x=mus[i0:i1]; w_=int(win*SR)
    env=np.sqrt(np.maximum(mavg((x**2).mean(1).astype(np.float64),w_),0))+1e-6
    g=np.clip(target/env,1/maxg,maxg); g=mavg(g,w_)
    e=int(0.3*SR); r=np.ones(len(g)); r[:e]=np.linspace(0,1,e); r[-e:]=np.linspace(1,0,e)
    mus[i0:i1]=x*(1+(g-1)*r)[:,None]
def tt(d):return np.arange(int(d*SR))/SR
def st(x):return np.stack([x,x],1).astype(np.float32)
def whoosh(d=0.5):
    t=tt(d);n=np.convolve(rng.standard_normal(len(t)),np.ones(30)/30,'same');return st(n*np.sin(np.pi*t/d)**2*0.8)
def wind(d):
    t=tt(d);n=np.convolve(rng.standard_normal(len(t)),np.ones(120)/120,'same');return st(n*(0.6+0.4*np.sin(2*np.pi*0.4*t))*3)
def hit(d=1.2):
    t=tt(d);f=np.linspace(110,34,len(t));return st(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.35)+rng.standard_normal(len(t))*np.exp(-t/0.03)*0.4)
def bell(f,d=2.0,dec=0.5):
    t=tt(d);return st(sum(a_*np.sin(2*np.pi*f*m*t) for m,a_ in [(1,1),(2.76,.4),(5.4,.15)])*np.exp(-t/dec))
def chime(d=1.4,f0=1760,f1=520):
    t=tt(d);f=np.linspace(f0,f1,len(t));return st(np.sin(2*np.pi*np.cumsum(f)/SR)*(0.5+0.5*np.sin(2*np.pi*9*t))*np.sin(np.pi*t/d))
def tick(f=1900):
    t=tt(0.06);return st(np.sin(2*np.pi*f*t)*np.exp(-t/0.012))
def click():
    t=tt(0.09);n=rng.standard_normal(len(t));return st(n*np.exp(-t/0.006)+0.7*np.roll(n,int(.035*SR))*np.exp(-np.abs(t-.035)/0.005))
def beep():
    t=tt(0.16);return st((np.sin(2*np.pi*1320*t)+0.4*np.sin(2*np.pi*2640*t))*np.minimum(1,np.minimum(t,0.16-t)/0.012))
def sparkle(d=1.0):
    s=np.zeros((int(d*SR),2),np.float32)
    for _ in range(int(14*d)):
        f=rng.uniform(2600,5200);b_=bell(f,0.35,0.07);k=int(rng.uniform(0,d-0.36)*SR);s[k:k+len(b_)]+=b_*rng.uniform(.3,1)
    return s
def sleigh(d=0.5):
    t=tt(d);n=rng.standard_normal(len(t));hp=n-np.convolve(n,np.ones(8)/8,'same')
    return st(hp*(0.5+0.5*np.sign(np.sin(2*np.pi*14*t)))*np.exp(-t/0.18)+0.5*np.sin(2*np.pi*3100*t)*np.exp(-t/0.12))
def ticks(t0,t1,g=0.14):
    t=t0;gap=0.5
    while t<t1: put(fx,tick(),t,g);t+=gap;gap=max(0.09,gap*0.84)
def cta(low=True):
    if low: put(fx,hit(1.6),30.5,0.3)
    put(fx,bell(784,2.5),30.5,0.14)
    for t,f in ((31.1,988),(31.9,1175),(32.7,1568)): put(fx,bell(f,1.4,0.3),t,0.08)
TARGET=0.035
def nat(rows):
    # (file, in-point in the clip, reel start, reel end): level-matched, 0.3 s cross-fade over each cut
    for f,ss,t0,t1 in rows:
        pre=0.15 if t0>0 else 0.0
        c=load(f,max(0,ss-pre),(t1-t0)+pre+0.15)
        if len(c)<SR//4: continue
        r=np.sqrt(np.mean(c**2))+1e-9; c=c*min(TARGET/r,4.0)
        put(fx,c,t0-pre,1.0,fi=0.3 if t0>0 else 0.02,fo=0.3)
C=lambda k:f'{clips}/{k}.mp4'; E=f'{clips1}/E.mp4'
put(fx,wind(36.0),0.0,0.055,fi=0.5,fo=1.5)   # one low glue layer under the whole reel so photo shots never drop to nothing
if os.environ.get('OPBAG_NORIDE'):   # a written score carries its own dynamics: no rider, no gain cues
    ride=lambda *a,**k: None; gain=lambda *a,**k: None
if part==2:
    CUTS=[2.5,5,8.5,12,15.5,19,22.5,25,28,30.5]
    gain([(0,0),(20.5,0),(22.0,5),(25.0,5),(26.5,0),(36,0)]); ride(0.8,19.8,0.11); ride(20.0,26.3,0.10)
    nat([(C('2A'),1.3,0,2.5),(E,2.5,2.5,5),(C('2B'),0.5,5,8.5),(C('2C'),0.4,8.5,12),(C('2D'),0.5,12,15.5),(C('2E'),1.0,15.5,19)])
    put(fx,wind(5.2),0.0,0.05,fi=0.3,fo=0.6); put(fx,chime(1.4),3.4,0.12)
    for t in (6.0,9.5,13.0,16.5): put(fx,click(),t,0.22); put(fx,hit(0.8),t+0.02,0.45)
    put(fx,bell(880,2.2),20.2,0.16); ticks(26.7,30.3); cta()
if part==3:
    CUTS=[2.5,5,8,11,14,17.5,20.5,23.5,27.5,30.5]
    ride(0.3,23.6,0.10); gain([(0,0),(23.7,0),(24.2,-4),(28.6,-4),(29.2,0),(36,0)])
    nat([(C('3A'),0.8,0,2.5),(C('3B'),0.5,2.5,5),(C('3D'),1.0,23.5,27.5)])
    put(fx,sparkle(0.9),0.3,0.10); put(fx,tick(900),3.5,0.12)
    for t in (5.2,8.2,11.2,14.2,17.7,20.7): put(fx,beep(),t,0.07)
    put(fx,bell(880,2.2),15.0,0.16); put(fx,sparkle(1.0),15.0,0.10); put(fx,chime(0.9,520,1568),14.25,0.13); put(fx,wind(1.2),14.1,0.28,fi=0.3,fo=0.4)
    for i,f in enumerate((1047,1319,1568)): put(fx,bell(f,0.8,0.2),21.4+i*0.18,0.08)
    put(fx,chime(1.2,620,1760),25.2,0.10); ticks(28.0,30.3); cta()
if part==4:
    CUTS=[2.5,5,8,11,14,18.5,21.5,24,27.5,30.5]
    gain([(0,0),(20.95,0),(21.05,-6),(21.4,-6),(21.6,0),(25.9,0),(26.0,-2),(27.5,-2),(28.5,0),(36,0)]); ride(0.8,20.9,0.11); ride(22.0,25.6,0.045,maxg=2.5)
    nat([(C('4A'),1.2,0,2.5),(E,3.0,2.5,5),(C('4B'),0.5,11,14),(C('4D'),0.5,24,27.5)])
    put(fx,wind(5.2),0.0,0.05,fi=0.3,fo=0.6); put(fx,chime(1.4),3.4,0.12)
    for t in (6.4,9.2): put(fx,hit(0.6),t,0.5)
    for t in (15.4,16.5): put(fx,tick(700),t,0.2)
    put(fx,bell(880,2.2),18.7,0.16)
    for t in (23.5,24.5,25.5): put(fx,tick(500),t,0.12)
    put(fx,bell(2637,0.8,0.15),24.4,0.07); put(fx,sparkle(0.9),25.9,0.10); ticks(28.0,30.3); cta()
if part==5:
    CUTS=[2.5,6,9.5,12,14.5,17,20,23.5,26.5,30.5]
    if os.environ.get('OPBAG_SCORE'):   # original score (santa_score.py): its own build to the tutti at 26.5 s is kept, not flattened
        ride(0.8,25.6,0.085); gain([(0,0),(25.8,0),(26.5,2.5),(36,2.5)])
    else:
        gain([(0,0),(22.3,0),(22.8,-2.5),(30.3,-2.5),(30.6,-1),(36,-1)]); ride(0.8,30.2,0.085); gain([(0,0),(22.3,0),(22.45,-5),(22.9,-5),(23.2,0),(30.4,0),(30.5,3),(31.5,3),(33,0),(36,0)])
    nat([(C('5A'),0.3,0,2.5),(C('5B'),0.5,2.5,6),(C('5D'),3.0,23.5,26.5)])
    put(fx,sleigh(),0.0,0.10); put(fx,sparkle(0.9),0.3,0.09); put(fx,bell(880,2.2),7.5,0.15)
    put(fx,sparkle(0.8),21.5,0.07); put(fx,sparkle(0.9),22.5,0.06)
    for t in np.arange(23.5,26.0,0.5): put(fx,sleigh(),t,0.05)
    put(fx,chime(1.2,620,1760),24.7,0.10); put(fx,bell(880,2.2),26.7,0.16); put(fx,sparkle(1.0),27.5,0.07); cta(low=False)
if part<5: put(fx,wind(4.6),26.0,0.3,fi=0.8,fo=0.4); mus[int(30.4*SR):]*=0.6; mus[int(27.0*SR):int(30.4*SR)]*=1.0   # holds the quiet stretch before the part card so no cut lands in a hole
for c in CUTS: put(fx,whoosh(0.5),c-0.25,0.17)   # the same whoosh, same level, centred on every cut
f=np.ones(N); k=int(34.5*SR); f[k:]=np.linspace(1,0,N-k)
mix=(mus*0.8+fx*0.8)*f[:,None]
mix=np.tanh(mix*1.15)/np.tanh(1.15); mix=mix/np.max(np.abs(mix))*0.95   # final limiting to -14 LUFS, -1 dBTP is done at encode (ffmpeg alimiter)
w_=wave.open(out,'wb');w_.setnchannels(2);w_.setsampwidth(2);w_.setframerate(SR);w_.writeframes((mix*32767).astype(np.int16).tobytes());w_.close()
