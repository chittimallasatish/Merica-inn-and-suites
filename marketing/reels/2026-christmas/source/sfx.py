import numpy as np, wave, sys
SR=44100; DUR=15.0; TYP=0.42; END=11.4
msgs=[('s',0.20),('h',1.32),('s',2.44),('h',3.56),('s',4.68),('h',5.80),('s',6.92),('h',8.04),('s',9.16)]
out=np.zeros(int(SR*DUR)); rng=np.random.default_rng(3)
def add(sig,t,g=1.0):
    i=max(0,int(t*SR)); n=min(len(sig),len(out)-i); out[i:i+n]+=sig[:n]*g
def env(n,a=0.003,d=0.08):
    t=np.arange(n)/SR; return np.minimum(1,t/a)*np.exp(-t/d)
def pop(f0,f1,dur=0.09):
    n=int(dur*SR); t=np.arange(n)/SR; f=np.linspace(f0,f1,n); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*env(n,0.002,dur/3)
def tick():
    n=int(0.03*SR); return rng.standard_normal(n)*env(n,0.001,0.006)*0.5
def bell(f,dur=0.6):
    n=int(dur*SR); t=np.arange(n)/SR
    s=sum(a*np.sin(2*np.pi*f*m*t) for m,a in [(1,1),(2.76,.5),(5.4,.25),(8.9,.12)])
    return s*env(n,0.001,0.18)
def jingle(t0,length=1.2,g=0.35):
    for k in range(int(length*14)):
        tt=t0+k/14+rng.uniform(-0.015,0.015)
        n=int(0.12*SR); noise=rng.standard_normal(n)*env(n,0.001,0.03)
        # metallic partials
        b=sum(np.sin(2*np.pi*f*np.arange(n)/SR+rng.uniform(0,6)) for f in rng.uniform(5000,9000,6))*env(n,0.001,0.05)/6
        add(noise*0.4+b, tt, g*(0.6+0.4*np.sin(k)))
for k,t in msgs:
    show=t+TYP
    if k=='s':
        for j in range(int(TYP/0.11)): add(tick(), t+j*0.11, 0.25)
        add(pop(420,700),show,0.55)
    else:
        n=int(0.12*SR); add(rng.standard_normal(n)*env(n,0.03,0.03)*np.linspace(0,1,n),show-0.1,0.12)
        add(pop(900,1400,0.07),show,0.45)
jingle(0.0,1.0,0.3)
for i,f in enumerate([784,988,1175,1568]): add(bell(f,1.0), msgs[-1][1]+TYP+0.05+i*0.09, 0.22)
jingle(END,2.0,0.28)
for i,f in enumerate([523,659,784,1047]): add(bell(f,1.4), END+0.6+i*0.12, 0.18)
out=out/np.max(np.abs(out))*0.8
st=np.stack([out,out],1); data=(st*32767).astype(np.int16)
w=wave.open('sfx.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(data.tobytes()); w.close()
