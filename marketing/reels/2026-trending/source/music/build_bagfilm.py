# Mix for Operation Bag Part 1, movie-crew cut (36 s). v3: continuous music bed, level-matched clip sound, the same whoosh on every cut. Cue sheet: marketing/reels/2026-santa-bag/PRODUCTION.md section 7.
# Music: originally Pixabay "Christmas Suspense Trailer" by Tunetank (claimed on YouTube Dec 21; do not use). Re-score beds come from the YouTube Audio Library. Natural sound comes from the Google Flow clips; other effects are synthesised here.
# Usage: python3 build_bagfilm.py track.mp3 <dir with A-E.mp4> out.wav
import numpy as np, sys, subprocess, wave, os
SR=44100; rng=np.random.default_rng(21); D=36.0
src,clips,out=sys.argv[1:4]; BED=sys.argv[4] if len(sys.argv)>4 else None   # optional 36 s music bed (re-score): replaces the Tunetank cue below
def load(f,ss=None,t=None):
    c=['ffmpeg','-v','error']+(['-ss',str(ss),'-t',str(t)] if ss is not None else [])+['-i',f,'-f','s16le','-ac','2','-ar',str(SR),'-']
    return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.int16).reshape(-1,2).astype(np.float32)/32768
a=load(src); N=int(D*SR); mus=np.zeros((N,2),np.float32); fx=np.zeros((N,2),np.float32)
def put(buf,s,t,g=1.0,fi=0.02,fo=0.05):
    s=s.copy(); n=len(s); i=min(int(fi*SR),n//2); o=min(int(fo*SR),n//2)
    if i: s[:i]*=np.linspace(0,1,i)[:,None]
    if o: s[-o:]*=np.linspace(1,0,o)[:,None]
    k=int(t*SR); n=min(n,N-k); buf[k:k+n]+=s[:n]*g
def seg(t0,t1): return a[int(t0*SR):int(t1*SR)]
def lp(s,n=40):
    k=np.ones(n)/n; return np.stack([np.convolve(s[:,c],k,'same') for c in (0,1)],1)
if BED:
    # re-score (Dec 22): one continuous bed from the given file, a short drop to near silence before the hit at 22.8
    b=load(BED)[:N]; mus[:len(b)]=b*0.5; k=int(1.2*SR); mus[:k]*=np.linspace(0,1,k)[:,None]
    t=np.arange(N)/SR; g=np.interp(t,[0,22.3,22.5,22.78,22.82,36],[0,0,-40,-40,0,0]); mus*=(10**(g/20))[:,None]
    f=np.ones(N); k=int(34.5*SR); f[k:]=np.linspace(1,0,N-k); mus*=f[:,None]
else:
    # last big hit of the track: loudest 50 ms window after 50 s
    e=np.abs(a[int(50*SR):,0]); w=int(.05*SR); en=np.convolve(e,np.ones(w)/w,'same'); d=np.diff(en[::w]); END=50+np.argmax(d)*w/SR-0.03
    print('final hit at track',round(END,2))
    # MUSIC: one continuous bed. Reel t<22.5 plays track t+1.5 (so the track's own drop to silence arrives at 22.5);
    # from 22.5 it plays track t+3.2 (hit at 22.8); the last hit and ringing tail are spliced in at 30.5 under a 60 ms crossfade.
    put(mus,seg(1.5,24.0),0.0,0.8,fi=1.2,fo=0.04)
    h=seg(25.7,33.76); g=np.ones(len(h)); k0=int(2.2*SR); k1=int(3.0*SR); g[k0:k1]=np.linspace(1,0.75,k1-k0); g[k1:]=0.75
    put(mus,h*g[:,None],22.5,0.95,fi=0.0,fo=0.06)
    put(mus,seg(END,END+5.5),30.5,0.9,fi=0.0,fo=1.5)
# level rider: hold the music bed within about +/-2 dB between the hits, so no cut lands in a hole or on a bump
def ride(t0,t1,target=0.11,win=0.5,maxg=2.2):
    i0,i1=int(t0*SR),int(t1*SR); x=mus[i0:i1]; w_=int(win*SR)
    env=np.sqrt(np.convolve((x**2).mean(1),np.ones(w_)/w_,'same'))+1e-6
    g=np.clip(target/env,1/maxg,maxg); g=np.convolve(g,np.ones(w_)/w_,'same')
    e=int(0.3*SR); r=np.ones(len(g)); r[:e]=np.linspace(0,1,e); r[-e:]=np.linspace(1,0,e)
    mus[i0:i1]=x*(1+(g-1)*r)[:,None]
if not os.environ.get('OPBAG_NORIDE'): ride(1.0,22.3); ride(24.2,30.3)   # a written score carries its own dynamics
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
def chime_fall(d=2.4):
    t=tt(d);f=np.linspace(1760,520,len(t));return st(np.sin(2*np.pi*np.cumsum(f)/SR)*(0.5+0.5*np.sin(2*np.pi*9*t))*np.sin(np.pi*t/d))
# NATURAL SOUND from the Flow clips: each clip is level-matched to the same loudness and cross-faded 0.3 s over its cuts,
# so the room tone never jumps. (clip, in-point, reel start, reel end)
TARGET=0.035
for k,ss,t0,t1 in [('A',0.0,0.0,2.5),('B',2.0,2.5,5.0),('C',2.5,5.0,9.0),('D',0.5,9.0,11.5),('E',2.5,25.0,28.0)]:
    pre=0.15 if t0>0 else 0.0
    c=load(f'{clips}/{k}.mp4',max(0,ss-pre),(t1-t0)+pre+0.15)
    r=np.sqrt(np.mean(c**2))+1e-9; c=c*min(TARGET/r,4.0)
    put(fx,c,t0-pre,1.0,fi=0.3 if t0>0 else 0.02,fo=0.3)
# one glue layer of soft wind under the whole North Pole section and the Earth flight
put(fx,wind(19.0),0.0,0.035,fi=0.5,fo=0.6); put(fx,wind(7.2),11.4,0.03,fi=0.3,fo=0.5); put(fx,wind(3.6),24.8,0.07,fi=0.3,fo=0.5)
# the SAME soft whoosh, centred on EVERY cut
CUTS=[2.5,5.0,9.0,11.5,18.5,22.5,25.0,28.0,30.5]
for c in CUTS: put(fx,whoosh(0.5),c-(0.4 if c==22.5 else 0.25),0.08 if c==22.5 else 0.17)
# story accents only
put(fx,chime_fall(),5.4,0.12); put(fx,whoosh(1.4),17.2,0.2)
put(fx,bell(880,2.2),20.4,0.16); put(fx,hit(1.4),22.8,0.9); put(fx,bell(1760,1.2,0.25),22.9,0.1); put(fx,bell(2217,1.0,0.2),23.0,0.07)
put(fx,hit(1.6),30.5,0.6); put(fx,bell(784,2.5),30.5,0.14)
for t,f in ((30.6,988),(30.8,1175),(31.3,1568)): put(fx,bell(f,1.4,0.3),t,0.08)
mix=mus*0.8+fx*0.8
mix=np.tanh(mix*1.15)/np.tanh(1.15); mix=mix/np.max(np.abs(mix))*0.95  # final limiting to -14 LUFS, -1 dBTP is done at encode (ffmpeg alimiter)
w_=wave.open(out,'wb');w_.setnchannels(2);w_.setsampwidth(2);w_.setframerate(SR);w_.writeframes((mix*32767).astype(np.int16).tobytes());w_.close()
