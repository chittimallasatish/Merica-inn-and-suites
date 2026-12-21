# Mix for Operation Bag Part 1, movie-crew cut (36 s). Cue sheet: marketing/reels/2026-santa-bag/PRODUCTION.md section 7.
# Music: Pixabay "Christmas Suspense Trailer" by Tunetank. Natural sound comes from the Google Flow clips; other effects are synthesised here.
# Usage: python3 build_bagfilm.py track.mp3 <dir with A-E.mp4> out.wav
import numpy as np, sys, subprocess, wave
SR=44100; rng=np.random.default_rng(21); D=36.0
src,clips,out=sys.argv[1:4]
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
# last big hit of the track: loudest 50 ms window after 50 s
e=np.abs(a[int(50*SR):,0]); w=int(.05*SR); en=np.convolve(e,np.ones(w)/w,'same'); d=np.diff(en[::w]); END=50+np.argmax(d)*w/SR-0.03
print('final hit at track',round(END,2))
put(mus,seg(4.5,11.0),2.5,0.8,fi=0.4,fo=0.05)
put(mus,lp(seg(11.0,13.2)),9.0,0.22,fi=0.05,fo=0.1)
put(mus,seg(13.2,24.0),11.2,0.85,fi=0.3,fo=0.1)
h=seg(26.0,31.2); g=np.ones(len(h)); k=int(2.2*SR); g[k:]=np.linspace(1,0.4,len(h)-k).clip(0.4,1); g[k+int(.3*SR):]=0.4
put(mus,h*g[:,None],22.8,0.95,fi=0.0,fo=0.3)
t2=seg(END,END+5.5); put(mus,t2,30.5,0.9,fi=0.0,fo=1.5)
def tt(d):return np.arange(int(d*SR))/SR
def st(x):return np.stack([x,x],1).astype(np.float32)
def whoosh(d=0.45):
    t=tt(d);n=np.convolve(rng.standard_normal(len(t)),np.ones(30)/30,'same');return st(n*np.sin(np.pi*t/d)**2*0.8)
def wind(d):
    t=tt(d);n=np.convolve(rng.standard_normal(len(t)),np.ones(120)/120,'same');return st(n*(0.6+0.4*np.sin(2*np.pi*0.4*t))*3)
def hit(d=1.2):
    t=tt(d);f=np.linspace(110,34,len(t));return st(np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.35)+rng.standard_normal(len(t))*np.exp(-t/0.03)*0.4)
def bell(f,d=2.0,dec=0.5):
    t=tt(d);return st(sum(a_*np.sin(2*np.pi*f*m*t) for m,a_ in [(1,1),(2.76,.4),(5.4,.15)])*np.exp(-t/dec))
def tick(f=1800):
    t=tt(0.04);return st(np.sin(2*np.pi*f*t)*np.exp(-t/0.006))
def chime_fall(d=2.4):
    t=tt(d);f=np.linspace(1760,520,len(t));return st(np.sin(2*np.pi*np.cumsum(f)/SR)*(0.5+0.5*np.sin(2*np.pi*9*t))*np.sin(np.pi*t/d))
def fizzle(d=0.5):
    t=tt(d);return st(rng.standard_normal(len(t))*np.exp(-t/0.12)*np.sin(2*np.pi*3000*t))
# natural sound from the Flow clips (same in-points as the picture)
for k,ss,dur,at,g in [('A',0.0,2.5,0.0,1.0),('B',2.0,2.5,2.5,0.5),('C',2.5,4.0,5.0,0.45),('D',0.5,2.5,9.0,0.9),('E',2.5,3.0,25.0,0.6)]:
    put(fx,load(f'{clips}/{k}.mp4',ss,dur),at,g,fi=0.03,fo=0.12)
put(fx,whoosh(0.4),4.75,0.35); put(fx,chime_fall(),5.4,0.16)
for t in (7.8,8.4,9.0): put(fx,tick(900),t,0.5)
for t in np.arange(9.3,11.2,0.5): put(fx,tick(),t,0.18)
put(fx,fizzle(),9.75,0.12); put(fx,whoosh(0.5),11.1,0.5)
put(fx,wind(7.0),11.5,0.10,fi=1.0,fo=0.5); put(fx,whoosh(1.6),12.3,0.3); put(fx,whoosh(1.4),17.3,0.5)
put(fx,bell(880,2.2),20.4,0.2); put(fx,hit(1.4),22.8,0.9); put(fx,bell(1760,1.2,0.25),22.9,0.1); put(fx,bell(2217,1.0,0.2),23.0,0.07)
put(fx,whoosh(0.6),24.6,0.45)
tk=28.05; gap=0.42
while tk<30.3: put(fx,tick(),tk,0.3); tk+=gap; gap*=0.86
put(fx,hit(1.6),30.5,0.7); put(fx,bell(784,2.5),30.5,0.16)
for t,f in ((30.6,988),(30.8,1175),(31.3,1568)): put(fx,bell(f,1.4,0.3),t,0.09)
mix=mus*0.8+fx*0.8
mix=np.tanh(mix*1.15)/np.tanh(1.15); mix=mix/np.max(np.abs(mix))*0.89
w_=wave.open(out,'wb');w_.setnchannels(2);w_.setsampwidth(2);w_.setframerate(SR);w_.writeframes((mix*32767).astype(np.int16).tobytes());w_.close()
