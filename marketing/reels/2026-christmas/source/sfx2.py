import numpy as np, wave, sys, json
SR=44100; rng=np.random.default_rng(5)
def env(n,a=0.003,d=0.08):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def pop(f0=500,f1=900,dur=0.09):
    n=int(dur*SR); f=np.linspace(f0,f1,n); return np.sin(2*np.pi*np.cumsum(f)/SR)*env(n,0.002,dur/3)
def whoosh(dur=1.2):
    n=int(dur*SR); x=rng.standard_normal(n); 
    # moving bandpass via simple one-pole sweep
    out=np.zeros(n); y=0; 
    cut=np.linspace(0.02,0.25,n)**1.0
    for i in range(n): y+=cut[i]*(x[i]-y); out[i]=y
    e=np.sin(np.linspace(0,np.pi,n))**2; return out*e*2.5
def bell(f,dur=1.0):
    n=int(dur*SR); t=np.arange(n)/SR
    return sum(a*np.sin(2*np.pi*f*m*t) for m,a in [(1,1),(2.76,.5),(5.4,.25)])*env(n,0.001,0.25)
def jingle(length):
    n=int(length*SR); out=np.zeros(n)
    for k in range(int(length*14)):
        i=int((k/14+rng.uniform(-.015,.015))*SR); m=int(0.1*SR)
        if i<0 or i+m>n: continue
        b=sum(np.sin(2*np.pi*f*np.arange(m)/SR+rng.uniform(0,6)) for f in rng.uniform(5000,9000,6))*env(m,0.001,0.04)/6
        out[i:i+m]+=(rng.standard_normal(m)*env(m,0.001,0.02)*0.3+b)*(0.6+0.4*np.sin(k))
    return out
def thump():
    n=int(0.35*SR); t=np.arange(n)/SR; return np.sin(2*np.pi*np.cumsum(np.linspace(140,50,n))/SR)*env(n,0.002,0.09)
def build(events,dur,out):
    buf=np.zeros(int(dur*SR))
    def add(sig,t,g):
        i=max(0,int(t*SR)); m=min(len(sig),len(buf)-i)
        if m>0: buf[i:i+m]+=sig[:m]*g
    for e in events:
        k=e[0]; t=e[1]; g=e[2] if len(e)>2 else 0.5
        if k=='pop': add(pop(),t,g)
        elif k=='pop2': add(pop(900,1400,0.07),t,g)
        elif k=='whoosh': add(whoosh(e[3] if len(e)>3 else 1.2),t,g)
        elif k=='jingle': add(jingle(e[3]),t,g)
        elif k=='thump': add(thump(),t,g)
        elif k=='chime':
            for i,f in enumerate([523,659,784,1047]): add(bell(f,1.4),t+i*0.11,g)
        elif k=='sparkle':
            for i,f in enumerate([1568,1976,2349,2637,3136]): add(bell(f,0.8),t+i*0.06,g*0.6)
    buf=buf/max(1e-9,np.max(np.abs(buf)))*0.9
    d=(np.stack([buf,buf],1)*32767).astype(np.int16)
    w=wave.open(out,'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes()); w.close()
if __name__=='__main__':
    ev=json.loads(sys.argv[1]); build(ev,float(sys.argv[2]),sys.argv[3])
