import numpy as np,subprocess,re
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
SR=48000;D=28;N=D*SR;rng=np.random.default_rng(3);T=np.arange(N)/SR
def bp(x,a,b):return sosfilt(butter(2,(a,b),'bp',fs=SR,output='sos'),x,axis=0)
def lp(x,a):return sosfilt(butter(2,a,'lp',fs=SR,output='sos'),x,axis=0)
r,s=wavfile.read('out/score.wav');s=s[:N].astype(float)/32768;s=np.pad(s,((0,max(0,N-len(s))),(0,0)))
SEC=[0,5,9,11.5,13,16,19,21,23.5,27.6];OFF=[0,0,1,-3,-1,2,1,-2,2.5]
G=np.zeros(N)
for a,b,o in zip(SEC,SEC[1:],OFF):
    x=s[int(a*SR):int(b*SR)];G[int(a*SR):int(b*SR)]=-20-20*np.log10(np.sqrt((x**2).mean())+1e-9)+o
G[int(27.6*SR):]=G[int(27.5*SR)];k=int(.25*SR);G=uniform_filter1d(G,k,mode='nearest');s*=10**(G/20)[:,None]
fx=np.zeros((N,2))
def put(t,x,g=1,pan=0):
    q=int(t*SR);x=np.asarray(x)
    if x.ndim==1:x=np.stack([x*np.sqrt((1-pan)/2),x*np.sqrt((1+pan)/2)],1)*1.0
    if q<0:x=x[-q:];q=0
    x=x[:N-q];fx[q:q+len(x)]+=x*g
def tt(d):return np.arange(int(d*SR))/SR
def thud(v=1):t=tt(.28);return v*(np.sin(2*np.pi*(62*t+9*(1-np.exp(-t*40))))*np.exp(-t*18)*.5+lp(rng.standard_normal(len(t)),1800)*np.exp(-t*55)*.55)
# paint words landing (video time)
st=[.25]+[1+i*.25 for i in range(5)]+[2.5,2.75,3.25,5.35,5.6,8.0,9.25,10.25,11.25,13,13.25,13.5,13.625,13.75,16,16.25,16.5,16.75,17,17.125,17.25,17.375,17.5,19.45,19.65,21.35,22.15]
for x in st:put(x,thud(),.62 if x in(8.0,9.25,10.25,11.25,3.25) else .36)
# same soft whoosh on every scene change
def wh(d):t=tt(d);return bp(rng.standard_normal((len(t),2)),260,2600)*(np.sin(np.pi*t/d)**2)[:,None]
for c in(5,9,13,19,21,23.5):put(c-.3,wh(.6),.16)
# diesel
f=np.interp(T,[0,1,5,5.1,9,9.1,11,11.7,13,14,15.5,16.2,19],[62,50,46,44,46,60,92,48,46,60,78,44,40]);ph=np.cumsum(f)/SR
e=sum(np.sin(2*np.pi*ph*h+h)*a for h,a in((1,.6),(2,.5),(3,.28),(4.02,.2),(6,.1)))*(1+.35*np.sin(2*np.pi*ph*.5))+lp(rng.standard_normal(N),420)*.8
ev=np.interp(T,[0,.1,1.5,4.7,5,8,9,10.8,11.6,13,14,15.3,16.1,18.7,19.1],[.9,1,.5,.45,.4,.35,.7,1,.35,.35,.7,.8,.4,.25,0]);fx+=(e*ev*.055)[:,None]
# reverse beeps, in key (A), locked to the beat
for x in(6.25,6.75,7.25):t=tt(.2);put(x,(np.sin(2*np.pi*880*t)+.25*np.sin(2*np.pi*2640*t))*np.minimum(1,np.minimum(t*300,(.2-t)*300)),.12,.1)
# cone goes flat: squeak + pop
t=tt(.32);put(7.45,np.sin(2*np.pi*np.cumsum(np.interp(t,[0,.06,.32],[900,1500,320]))/SR)*np.exp(-t*7)*(1+.5*np.sin(2*np.pi*38*t)),.24,.1);put(7.45,thud(),.7)
# air brakes
for x in(7.65,16.05):t=tt(.55);put(x,bp(rng.standard_normal(len(t)),2500,9000)*np.exp(-t*7)*np.minimum(1,t*120),.13)
# wind under the tumbleweed + its bounces
t=tt(2.3);w=np.sin(np.pi*t/2.3)**1.2;put(11.1,bp(rng.standard_normal((len(t),2)),350,1100)*(w*(1+.4*np.sin(2*np.pi*.9*t)))[:,None],.17)
def rust():t=tt(.12);return bp(rng.standard_normal(len(t)),1500,6000)*np.exp(-t*30)
for i in range(5):put(11.45+i*.311,rust(),.3,.7)
# paint line swish + click
t=tt(.7);put(16.0,bp(rng.standard_normal(len(t)),1200,5000)*np.linspace(.2,1,len(t))*np.minimum(1,(.7-t)*40),.05,-.4);put(17.0,thud(),.5,-.4)
for i in range(5):put(14.35+i*.25,rust()[:1200],.12,-.4)
# tumbleweed rolls into its own space
for x in(25.7,26.1,26.45):put(x,rust(),.26,.2)
fx=np.tanh(fx*1.4)/1.4
y=s+fx;q=int(.35*SR);y[-q:]*=np.linspace(1,0,q)[:,None]
wavfile.write('out/raw.wav',SR,y.astype(np.float32))
def lu(p):
    o=subprocess.run(['ffmpeg','-nostats','-hide_banner','-i',p,'-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(\S+) LUFS',o)[-1]),float(re.findall(r'Peak:\s+(\S+)',o)[-1])
g=-14-lu('out/raw.wav')[0]
for _ in range(3):
    subprocess.run(['ffmpeg','-y','-v','error','-i','out/raw.wav','-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=3:release=80,aresample=48000','-c:a','pcm_s24le','out/mix.wav']);l=lu('out/mix.wav');g+=-14-l[0]
print(l)
m=np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i','out/mix.wav','-f','f32le','-ac','1','-'],capture_output=True).stdout,np.float32)
db=lambda a,b:int(round(20*np.log10(np.sqrt((m[int(a*SR):int(b*SR)]**2).mean())+1e-6)))
for c in(5,9,13,19,21,23.5):print(c,[db(c-1+.2*j,c-.8+.2*j) for j in range(10)])
print('per half second',[db(i/2,i/2+.5) for i in range(56)])
