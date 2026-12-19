import numpy as np, wave
SR=44100; DUR=25.0; out=np.zeros(int(SR*DUR)); rng=np.random.default_rng(7)
def add(s,t,g=1.0):
    i=int(t*SR); n=min(len(s),len(out)-i); out[i:i+n]+=s[:n]*g
def tt(d): return np.arange(int(d*SR))/SR
def braam(f=55,d=2.6):
    t=tt(d); s=0
    for det in [0.995,1.0,1.006,2.0,3.0]:
        ph=2*np.pi*f*det*t; s=s+ (2*((ph/(2*np.pi))%1)-1)*(1 if det<1.5 else .35)
    s=np.tanh(s*1.6)
    # crude lowpass
    k=np.ones(40)/40; s=np.convolve(s,k,'same')
    env=np.minimum(1,t/0.04)*np.exp(-t/1.1)
    sub=np.sin(2*np.pi*f/2*t)*np.exp(-t/1.4)
    return (s*0.7+sub*0.8)*env
def boom(d=1.4):
    t=tt(d); f=np.linspace(90,35,len(t)); ph=2*np.pi*np.cumsum(f)/SR
    return np.sin(ph)*np.exp(-t/0.45)+rng.standard_normal(len(t))*np.exp(-t/0.05)*0.3
def riser(d=1.5):
    t=tt(d); n=rng.standard_normal(len(t)); n=np.convolve(n,np.ones(8)/8,'same')
    return n*(t/d)**2*0.6
def scratch():
    t=tt(0.55); f=600+500*np.sin(2*np.pi*3.6*t)*np.linspace(1,0.2,len(t))
    ph=2*np.pi*np.cumsum(f)/SR; n=rng.standard_normal(len(t))
    s=np.sign(np.sin(ph))*0.3+n*0.25*np.abs(np.sin(ph))
    return s*np.minimum(1,t/0.01)*np.exp(-t/0.25)
def pop(f0=500,f1=900,d=0.09):
    t=tt(d); f=np.linspace(f0,f1,len(t)); return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/(d/3))
def bell(f,d=1.2):
    t=tt(d); return sum(a*np.sin(2*np.pi*f*m*t) for m,a in [(1,1),(2.76,.45),(5.4,.2)])*np.minimum(1,t/.002)*np.exp(-t/0.3)
def tick(): t=tt(0.025); return rng.standard_normal(len(t))*np.exp(-t/0.004)
# low drone under the trailer part
t=tt(6.6); drone=(np.sin(2*np.pi*41*t)+0.5*np.sin(2*np.pi*61.5*t))*np.minimum(1,t/1.0)*0.12
add(drone,0)
# ticking clock under the opener
for k in range(12): add(tick(),0.1+k*0.5,0.25)
add(riser(1.4),0.25,0.5)
add(braam(),1.6,0.9); add(boom(),1.6,0.6)
for x in [3.9,4.7,5.5]: add(boom(1.0),x,0.55)
add(riser(0.9),5.7,0.4)
add(scratch(),6.6,0.8)
# comedy beat: little "doo-doo" two-note boop after the memo line
for i,f in enumerate([392,330]): add(pop(f,f,0.18),8.6+i*0.22,0.4)
# row pops
for x in [10.2,11.2,12.2,13.2,14.2]: add(pop(),x,0.4)
# Room's Day: fanfare-y bell chord
for i,f in enumerate([523,659,784,1047]): add(bell(f,1.6),16.8+i*0.08,0.25)
add(boom(0.8),16.8,0.3)
# closer chime
for i,f in enumerate([784,988,1175]): add(bell(f,1.4),19.8+i*0.12,0.18)
for x in [20.3,20.7,21.1]: add(pop(600,1000,0.07),x,0.25)
out=out/np.max(np.abs(out))*0.85
fade=int(1.5*SR); out[-fade:]*=np.linspace(1,0,fade)
d=(np.stack([out,out],1)*32767).astype(np.int16)
w=wave.open('sfx.wav','wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(d.tobytes()); w.close()
