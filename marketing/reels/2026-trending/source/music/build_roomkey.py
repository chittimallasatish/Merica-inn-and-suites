# Mix for Reel 9 "The Man with the Room Key": Pixabay "Carol of the Bells (Christmas Epic Trailer)" bed + trailer sfx.
import numpy as np, sys, subprocess, wave
SR=44100; rng=np.random.default_rng(9)
src,out=sys.argv[1],sys.argv[2]
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-f','s16le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.int16).reshape(-1,2).astype(np.float32)/32768
D=42.4; START=18.0
bed=a[int(START*SR):int(START*SR)+int(D*SR)].copy()
fi,fo=int(0.3*SR),int(2.2*SR); bed[:fi]*=np.linspace(0,1,fi)[:,None]; bed[-fo:]*=np.linspace(1,0,fo)[:,None]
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
def riser(d=1.4):
    t=tt(d);n=np.convolve(rng.standard_normal(len(t)),np.ones(6)/6,'same');return n*(t/d)**2*0.7
cuts=[3.6,6.6,9.2,12.8,15.8,19.8,23.2,30.8,35.8]
for c in cuts: add(whoosh(),c-0.2,0.3)
add(hit(0.7),12.8+1.5,0.55)            # "Two?!"
add(riser(1.5),26.8-1.4,0.5); add(hit(1.2),26.95,0.95)   # title card
for i,f in enumerate([659,784,988,1319]): add(bell(f),26.95+i*0.07,0.16)
for i,f in enumerate([784,988,1175]): add(bell(f),35.8+0.5+i*0.12,0.14)  # closer chime
mix=bed*0.85+np.stack([o,o],1)/np.max(np.abs(o))*0.45
mix=mix/np.max(np.abs(mix))*0.95
w=wave.open(out,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes());w.close()
