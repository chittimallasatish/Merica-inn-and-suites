# Score + natural sound of the clips + one soft whoosh per cut. -14 LUFS.
import numpy as np,subprocess,re
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
SR=48000;N=30*SR;rng=np.random.default_rng(4)
def load(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
CUT=[0,5,9,14,18,20.5,22.5,25,30]
s=load('a/score.wav')[:N];s=np.pad(s,((0,max(0,N-len(s))),(0,0)))
# section levels: even the bed out (measured per section, target the same loudness)
G=np.zeros(N)
for a,b,off in zip(CUT,CUT[1:],[0,0,0,1,-1,-1,-1,1.5]):
    e=b if b<30 else 29.3
    r=20*np.log10(np.sqrt((s[int(a*SR):int(e*SR)]**2).mean()));G[int(a*SR):int(b*SR)]=-20-r+off;print(a,round(r,1),end=' | ')
k=int(.25*SR);G=np.convolve(np.pad(G,k,mode='edge'),np.ones(k)/k,'same')[k:-k];s*=(10**(G/20))[:,None]
fx=np.zeros((N,2))
def nat(n,src,i,g,hp=90):
    a,b=max(0,CUT[i]-.15),CUT[i+1]+.15;src-=CUT[i]-a;x=load(f'clips/{n}.mp4')[int(src*SR):int((src+b-a)*SR)]
    x=sosfilt(butter(2,hp,'hp',fs=SR,output='sos'),x,axis=0);e=np.ones(len(x));f=int(.3*SR);e[:f]=np.linspace(0,1,f);e[-f:]=np.linspace(1,0,f)
    q=int(a*SR);x=(x*e[:,None]*10**(g/20))[:N-q];fx[q:q+len(x)]+=x
nat(1,.6,0,10);nat(2,1.15,1,12);nat(3,.7,2,6);nat(4,2.6,3,0);nat(1,5.6,5,11);nat(5,.95,6,14)
for c in CUT[1:-1]:
    t=np.arange(int(.5*SR))/SR;w=sosfilt(butter(2,(300,2400),'bp',fs=SR,output='sos'),rng.standard_normal((len(t),2)),axis=0)*(np.sin(np.pi*t/.5)**2)[:,None]*.05
    q=int((c-.25)*SR);fx[q:q+len(w)]+=w
fx=np.tanh(fx*1.6)/1.6
y=s+fx;f=int(.4*SR);y[-f:]*=np.linspace(1,0,f)[:,None]
wavfile.write('a/raw.wav',SR,y.astype(np.float32))
def lu(p):
    o=subprocess.run(['ffmpeg','-nostats','-hide_banner','-i',p,'-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(\S+) LUFS',o)[-1]),re.findall(r'Peak:\s+(\S+)',o)[-1]
g=-14-lu('a/raw.wav')[0]
for _ in range(3):
    subprocess.run(['ffmpeg','-y','-v','error','-i','a/raw.wav','-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=3:release=80,aresample=48000','-ar','48000','-c:a','pcm_s24le','a/mix.wav']);l=lu('a/mix.wav');g+=-14-l[0]
print('\n',l)
m=load('a/mix.wav').mean(1)
for c in CUT[1:-1]:print(c,[int(round(20*np.log10(np.sqrt((m[int((c-1+.2*j)*SR):int((c-.8+.2*j)*SR)]**2).mean())+1e-6))) for j in range(10)])
sec=[int(round(20*np.log10(np.sqrt((m[int(a*SR):int((a+1)*SR)]**2).mean())+1e-6))) for a in range(30)];print(sec)
