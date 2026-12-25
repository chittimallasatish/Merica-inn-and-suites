import numpy as np,wave,json
SR=44100
w=wave.open('bed.wav');a=np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).astype(np.float32)/32768
m=a.mean(1);h=441;n=len(m)//h
SEG=[(2.9,4.7),(7.2,8.65),(11.3,13.1),(14.9,17.05)];tot=sum(q-p for p,q in SEG)
def mk(D):
    K=1+(D-25.8)/tot
    return K,(lambda s:s+sum((min(s,q)-p)*(K-1) for p,q in SEG if s>p))
# music restarts on a strong hit after the scratch; the splice sits in the silence
hop=441;e=np.sqrt((m[:n*hop].reshape(n,hop)**2).mean(1));on=np.maximum(0,np.diff(np.log(e+1e-3),prepend=0));on=np.convolve(on,np.ones(3),'same')
D0=29.0;K,R=mk(D0);back=R(17.75)-(D0-25.8)
c=[i for i in range(int((back-.35)*100),int((back+.35)*100))];i=max(c,key=lambda i:on[i]);src=i/100-.01
DUR=round((25.8+R(17.75)-src)*30)/30
for _ in range(20):
    K,R=mk(DUR);DUR=round((25.8+R(17.75)-src)*30)/30
print('restart src',src,'DUR',DUR,'K',K)
P=int(R(17.75)*SR);S0=int(src*SR)
o=np.zeros((int(DUR*SR)+SR,2),np.float32);o[:P]=a[:P];q=a[S0:];q=q[:len(o)-P];o[P:P+len(q)]=q;o=o[:int(DUR*SR)]
rng=np.random.default_rng(3);fx=np.zeros((len(o)+SR,2),np.float32)
tt=lambda d:np.arange(int(d*SR))/SR
def add(x,s,g,pan=0):
    i=int(R(s)*SR);x=x.astype(np.float32);x=x[:max(0,len(fx)-i)];fx[i:i+len(x),0]+=x*g*(1-max(0,pan));fx[i:i+len(x),1]+=x*g*(1+min(0,pan))
def lp(x,f):
    X=np.fft.rfft(x);fr=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X/(1+(fr/f)**4),len(x))
def bp(x,a,b):
    X=np.fft.rfft(x);fr=np.fft.rfftfreq(len(x),1/SR);return np.fft.irfft(X*((fr>a)&(fr<b)),len(x))
def jingle(d=.35):
    t=tt(d);x=0
    for f in (4200,5130,6240,7480):x=x+np.sin(2*np.pi*f*(1+rng.uniform(-.02,.02))*t)
    return x/4*np.exp(-t*14)
def thud():t=tt(.25);return np.sin(2*np.pi*(95*t-60*t*t))*np.exp(-t*20)+.25*lp(rng.standard_normal(len(t)),900)*np.exp(-t*50)
def boing(f=230,d=.45):t=tt(d);return np.sin(2*np.pi*f*t+5*np.sin(2*np.pi*11*t)*np.exp(-t*5))*np.exp(-t*7)
def whoosh():t=tt(.4);return bp(rng.standard_normal(len(t)),300,2600)*np.sin(np.pi*t/.4)**2
def pop():t=tt(.09);return np.sin(2*np.pi*(420*t+2600*t*t))*np.exp(-t*38)
def click():t=tt(.03);return bp(rng.standard_normal(len(t)),1500,6000)*np.exp(-t*170)
def scratch():
    t=tt(.42);n=rng.standard_normal(len(t));e=np.abs(np.sin(np.pi*t/.21))**.6;fm=900+1500*np.abs(np.sin(np.pi*t/.21))
    return (.55*np.sin(2*np.pi*np.cumsum(fm)/SR)*np.sign(np.sin(2*np.pi*np.cumsum(fm)/SR*.5))+.7*bp(n,700,5000))*e*np.exp(-t*2)
def snore(d=.75):
    t=tt(d);s=lp(np.sign(np.sin(2*np.pi*(62+8*np.sin(np.pi*t/d))*t)),620)*.6+lp(rng.standard_normal(len(t)),700)*.6
    return s*np.sin(np.pi*t/d)**1.5
T=[0,2.9,7.2,11.3,14.9,19.3,21.8]
for x in T[1:]: add(whoosh(),x-.2,.22)
add(thud(),.34,.75);add(boing(),.36,.22);add(jingle(),.36,.3);add(jingle(),.88,.2);add(jingle(),1.8,.25)
for x in (1.45,4.8,9.15,13.1,20.58):add(pop(),x,.35)
add(boing(330),4.75,.25)
x=4.8;i=0
while x<7.0:
    add(click(),x,.30,rng.uniform(-.5,.5));add(jingle(.12),x,.07 if i%2 else .1);i+=1;x+=max(.045,.12-.04*(x-4.8))
for x in (7.95,8.3):add(boing(260,.3),x,.16);add(jingle(),x+.28,.15)
add(thud(),9.0,.7);add(snore(),9.45,.42);add(snore(),10.35,.42)
x=11.6
while x<14.6: add(click(),x,.2 if x<13.1 else .3);x+=rng.uniform(.07,.17)
x=15.1
while x<17: add(click(),x,rng.uniform(.05,.2),rng.uniform(-.9,0));x+=rng.exponential(.09)+.02
add(scratch(),17.05,.5)
add(boing(),20.55,.2);add(jingle(),20.88,.25);add(jingle(),21.2,.25)
for i,f in enumerate((1047,1319,1568,2093)):
    t=tt(.9);add(np.sin(2*np.pi*f*t)*np.exp(-t*5),22.2+i*.07,.13)
add(jingle(.6),22.45,.35)
g=np.ones(len(o),np.float32);A,B=int(R(17.03)*SR),int(R(17.75)*SR);r=int(.05*SR);r2=int(.015*SR)
g[A:B]=.0;g[A-r:A]=np.linspace(1,0,r);g[A:B]=0;g[B:B+r2]=np.linspace(0,1,r2)
y=o*g[:,None]*.75+fx[:len(o)]*.8
y=np.tanh(y*1.05)/1.05;y=y[:int(DUR*SR)];y/=max(1,np.abs(y).max()/.97)
W=wave.open('mix0.wav','wb');W.setnchannels(2);W.setsampwidth(2);W.setframerate(SR);W.writeframes((y*32767).astype(np.int16).tobytes())
json.dump(dict(DUR=DUR,K=K,SEG=SEG,cuts=[R(x) for x in T]),open('dur.json','w'))
