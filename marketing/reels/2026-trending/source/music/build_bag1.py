# Mix for Operation Bag Part 1 (v2, Earth fly-in): Pixabay "Christmas Suspense Trailer" by Tunetank (free commercial use) + trailer sfx.
import numpy as np, sys, subprocess, wave
SR=44100; rng=np.random.default_rng(21)
src,out=sys.argv[1],sys.argv[2]
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-f','s16le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.int16).reshape(-1,2).astype(np.float32)/32768
D=35.0; START=4.2   # track's silent drop lands at ~21.3 s, its big hit on the key-card slam at 21.8 s
bed=a[int(START*SR):int(START*SR)+int(D*SR)].copy()
fi,fo=int(0.05*SR),int(2.5*SR); bed[:fi]*=np.linspace(0,1,fi)[:,None]; bed[-fo:]*=np.linspace(1,0,fo)[:,None]
o=np.zeros(len(bed))
def tt(d):return np.arange(int(d*SR))/SR
def add(s,t,g):
    i=int(t*SR);n=min(len(s),len(o)-i);o[i:i+n]+=s[:n]*g
def whoosh(d=0.45):
    t=tt(d);n=np.convolve(rng.standard_normal(len(t)),np.ones(30)/30,'same');return n*np.sin(np.pi*t/d)**2*0.8
def hit(d=1.0):
    t=tt(d);f=np.linspace(120,38,len(t));return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.3)+rng.standard_normal(len(t))*np.exp(-t/0.03)*0.4
def bell(f,d=1.6):
    t=tt(d);return sum(a*np.sin(2*np.pi*f*m*t) for m,a in [(1,1),(2.76,.4),(5.4,.15)])*np.exp(-t/0.4)
def beep(d=0.12,f=880):
    t=tt(d);return np.sin(2*np.pi*f*t)*np.sin(np.pi*t/d)
add(bell(1319,2.5),0.0,0.25)                      # single sleigh-bell ring on the hook
for c in [3.0,7.0,11.4,18.4,25.8,28.4]: add(whoosh(),c-0.2,0.3)
add(whoosh(1.6),12.2,0.35); add(whoosh(2.2),14.7,0.4)   # pull-out from the pole, dive to Texas
add(hit(0.8),0.05,0.5)                            # text slam
for k in range(4): add(beep(),9.6+k*0.28,0.18)    # low-battery beeps
add(hit(1.2),21.8,1.0)                            # key-card slam
for i,f in enumerate([784,988,1175]): add(bell(f),28.4+0.5+i*0.12,0.14)
mix=bed*0.85+np.stack([o,o],1)/np.max(np.abs(o))*0.45
mix=mix/np.max(np.abs(mix))*0.95
w=wave.open(out,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes());w.close()
