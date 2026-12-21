# Audio for the 3D "The Man with the Room Key" reel: Pixabay carol trailer bed (ducked under dialogue),
# synthesized character "voice" babble synced to the subtitle timing in timeline.js, and Foley-style sfx.
import numpy as np, sys, subprocess, wave, json, re
SR=44100; rng=np.random.default_rng(21)
src,out=sys.argv[1],sys.argv[2]
js=open('timeline.js').read(); TL=json.loads(js[js.index('{'):js.index('};')+1])
D=TL['dur']
def tt(d):return np.arange(int(d*SR))/SR
def speakwin(l):n=len(l['t']);return l['a']+0.15, l['a']+0.15+min(l['d']-0.4,0.062*n+0.2)
o=np.zeros(int(D*SR))
def add(s,t,g):
    i=int(t*SR);n=min(len(s),len(o)-i)
    if n>0:o[i:i+n]+=s[:n]*g
VOW=[(730,1090),(270,2290),(530,1840),(570,840),(300,870),(660,1720)]
def syl(f0,d,form,shout=False):
    t=tt(d);f=f0*(1+0.12*np.sin(np.pi*t/d)*(1 if rng.random()<.5 else -1))
    ph=2*np.pi*np.cumsum(f)/SR;s=np.zeros(len(t))
    F1,F2=form
    for h in range(1,40):
        fh=f0*h
        if fh>5000:break
        amp=np.exp(-((fh-F1)/220)**2)+0.6*np.exp(-((fh-F2)/300)**2)+0.08/h
        s+=amp*np.sin(h*ph)
    env=np.minimum(1,t/0.012)*np.minimum(1,(d-t)/0.03)
    return s*env*(1.6 if shout else 1)
for l in TL['lines']:
    a,b=speakwin(l); words=re.findall(r"[A-Za-z0-9%']+",l['t'])
    n=sum(max(1,len(re.findall(r'[aeiouy]+',w.lower()))) for w in words)
    step=(b-a)/n; santa=l['who']=='santa'; shout=l['t'].startswith('TWO')
    if shout:n=1;step=b-a
    for k in range(n):
        f0=(rng.uniform(105,150) if santa else rng.uniform(190,250))*(1.5 if shout else 1)
        d=min(step*0.85,0.16) if not shout else 0.45
        add(syl(f0,d,VOW[rng.integers(len(VOW))],shout),a+k*step,0.5 if santa else 0.62)
def bell(f,d=1.4,dec=0.35):
    t=tt(d);return sum(q*np.sin(2*np.pi*f*m*t) for m,q in [(1,1),(2.76,.4),(5.4,.15)])*np.exp(-t/dec)
def whoosh(d=0.4):
    t=tt(d);n=np.convolve(rng.standard_normal(len(t)),np.ones(30)/30,'same');return n*np.sin(np.pi*t/d)**2
def hit(d=1.0):
    t=tt(d);f=np.linspace(120,38,len(t));return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.3)+rng.standard_normal(len(t))*np.exp(-t/0.03)*0.4
def thud():
    t=tt(0.18);return np.sin(2*np.pi*70*t)*np.exp(-t/0.04)+np.convolve(rng.standard_normal(len(t)),np.ones(40)/40,'same')*np.exp(-t/0.03)*2
def riser(d=1.4):
    t=tt(d);n=np.convolve(rng.standard_normal(len(t)),np.ones(6)/6,'same');return n*(t/d)**2*0.7
# entrance: door sleigh bells
for k in range(22): add(bell(rng.uniform(2400,3400),0.4,0.07),0.2+k*0.035+rng.uniform(0,.02),0.08)
t=0.15
while t<3.35: add(thud(),t,0.35); t+=np.pi/7.2
prev=None
for l in TL['lines']:
    if prev and l['shot']!=prev: add(whoosh(),l['a']-0.18,0.12)
    prev=l['shot']
u=tt(1.2); add(np.convolve(rng.standard_normal(len(u)),np.ones(8)/8,'same')*np.exp(-u/0.5)*(0.6+0.4*np.sin(2*np.pi*14*u)),10.3,0.35)  # list unrolling
add(whoosh(1.2),24.0,0.08)                                # pan to the window
for i,f in enumerate([1568,1976,2349,2637,3136]): add(bell(f,0.9,0.18),31.0+i*0.12,0.1)   # nice-list sparkle
add(bell(2093,1.6,0.6)+0.5*bell(2637,1.6,0.5),33.8,0.18)  # desk bell ding as the key changes hands
T0=TL['title'][0]+0.8
add(riser(1.5),T0-1.45,0.45); add(hit(1.2),T0,0.9)
for i,f in enumerate([659,784,988,1319]): add(bell(f),T0+i*0.07,0.14)
for i,f in enumerate([784,988,1175]): add(bell(f),TL['closer'][0]+0.5+i*0.12,0.12)
# music bed
a=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',src,'-f','s16le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout,np.int16).reshape(-1,2).astype(np.float32)/32768
S=18.0;bed=a[int(S*SR):int(S*SR)+len(o)].copy()
tm=np.arange(len(bed))/SR
vol=np.interp(tm,[0,3.6,4.0,TL['title'][0]-0.2,TL['title'][0]+0.6,D],[0.55,0.55,0.32,0.32,0.95,0.95])
fo=int(2.2*SR);vol[-fo:]*=np.linspace(1,0,fo);vol[:int(.3*SR)]*=np.linspace(0,1,int(.3*SR))
bed*=vol[:,None]
fx=o/np.max(np.abs(o))*0.75
mix=bed+np.stack([fx,fx],1)
mix=mix/np.max(np.abs(mix))*0.95
w=wave.open(out,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((mix*32767).astype(np.int16).tobytes());w.close()
print('ok',len(mix)/SR)
