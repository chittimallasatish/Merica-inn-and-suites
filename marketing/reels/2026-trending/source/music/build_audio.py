import numpy as np, sys
sys.path.insert(0,'/home/user/work'); from mixpx import *
rng=np.random.default_rng(3)
def mk(dur):
    out=np.zeros(int(SR*dur))
    def add(s,t,g=1.0):
        i=int(t*SR);n=min(len(s),len(out)-i)
        if n>0: out[i:i+n]+=s[:n]*g
    return out,add
def tt(d):return np.arange(int(d*SR))/SR
def whoosh(d=0.45):
    t=tt(d);n=np.convolve(rng.standard_normal(len(t)),np.ones(30)/30,'same');return n*np.sin(np.pi*t/d)**2*0.8
def hit(d=0.8):
    t=tt(d);f=np.linspace(120,40,len(t));return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/0.25)+rng.standard_normal(len(t))*np.exp(-t/0.03)*0.4
def clack():
    t=tt(0.08);return (rng.standard_normal(len(t))*0.6+np.sin(2*np.pi*1800*t))*np.exp(-t/0.012)
def tick(f=1500):
    t=tt(0.12);return np.sin(2*np.pi*f*t)*np.exp(-t/0.03)
def pop(f0=500,f1=1000,d=0.1):
    t=tt(d);f=np.linspace(f0,f1,len(t));return np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t/(d/3))
def riser(d=1.2):
    t=tt(d);n=np.convolve(rng.standard_normal(len(t)),np.ones(6)/6,'same');return n*(t/d)**2*0.7
def bell(f,d=1.4):
    t=tt(d);return sum(a*np.sin(2*np.pi*f*m*t) for m,a in [(1,1),(2.76,.4),(5.4,.15)])*np.exp(-t/0.35)
def st(x): return np.stack([x,x],1)
log=[]
# --- First Monday premium (29.81 s), beat-locked sfx over the country track
B=60/124*4; D=15.4*B; S=[x*B for x in [0,1.6,3,4.5,6.2,8,9.3,10.9,12.1]]
o,add=mk(D); add(hit(),0.05,0.9)
for x in S[1:]: add(whoosh(),x-0.2,0.35)
for d in [0.35,0.55,0.75,0.95]: add(clack(),S[1]+d,0.5)
for d in [0.3,0.7,1.1,1.5]: add(pop(400,800),S[2]+d,0.35)
for d in [0.8,0.95,1.1,1.25,1.4,1.55]: add(tick(1500),S[3]+d,0.35)
for d in [0.5,1.0,1.5,2.0,2.5]: add(tick(1200),S[4]+d,0.4)
for d in [0.3,1.5]: add(pop(),S[6]+d,0.45)
add(riser(1.3),S[7]+0.25,0.5); add(hit(),S[7]+1.5,0.7)
for i,f in enumerate([784,988,1175,1568]): add(bell(f),S[7]+1.5+i*0.06,0.18)
for i,f in enumerate([784,988,1175]): add(bell(f),S[8]+0.5+i*0.12,0.15)
b,s0=bed('firstmonday',D); save('/home/user/work/px/out-firstmonday.wav',b*0.8+st(o/np.max(np.abs(o)))*0.45); log.append(('firstmonday',s0))
# --- Not really: trailer hits 0-10.2, then holiday track
D=27.6; o,add=mk(D); t=tt(10.4)
add((np.sin(2*np.pi*41*t)+0.5*np.sin(2*np.pi*61.5*t))*np.minimum(1,t/1.0)*np.minimum(1,(10.4-t)/0.6)*0.12,0)
for k in range(7): add(clack()*0.4,0.1+k*0.5,0.4)
add(hit(1.0),3.8,0.5); add(riser(1.2),5.8,0.45); add(hit(),7.0,0.9)
for i,f in enumerate([392,330]): add(pop(f,f,0.18),7.9+i*0.22,0.4)
b,s0=bed('notreally',D-10.2); full=np.zeros((int(D*SR),2),np.float32); i=int(10.2*SR); full[i:i+len(b)]=b[:len(full)-i]
save('/home/user/work/px/out-notreally.wav',full*0.85+st(o/np.max(np.abs(o)))*0.6); log.append(('notreally',s0))
# --- Checkout: epic trailer bed under the existing trailer sfx
import wave as W
w=W.open('/home/user/work/reels/checkout-sfx.wav'); sfx=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
b,s0=bed('checkout',26.4); n=min(len(b),len(sfx)); save('/home/user/work/px/out-checkout.wav',b[:n]*0.7+sfx[:n]*0.75); log.append(('checkout',s0))
# --- plain beds
for k,d in [('randomday',27.2),('dontshow',25.0),('fullprice',27.0),('elf',25.8),('january',22.6)]:
    b,s0=bed(k,d); save(f'/home/user/work/px/out-{k}.wav',b); log.append((k,s0))
print(log)
