# own score + made water sound + one soft whoosh per cut, -14 LUFS
import numpy as np,subprocess,re,sys
from scipy.signal import butter,sosfilt
from scipy.io import wavfile
from scipy.ndimage import uniform_filter1d
from spec import R
SR=48000
def load(p):return np.frombuffer(subprocess.run(['ffmpeg','-v','error','-i',p,'-f','f32le','-ac','2','-ar','48000','-'],capture_output=True).stdout,np.float32).reshape(-1,2).copy()
def lu(p):
    o=subprocess.run(['ffmpeg','-nostats','-hide_banner','-i',p,'-af','ebur128=peak=true:framelog=quiet','-f','null','-'],capture_output=True,text=True).stderr
    return float(re.findall(r'I:\s+(\S+) LUFS',o)[-1]),re.findall(r'Peak:\s+(\S+)',o)[-1]
W={'sick':[.5,1,.6,.5,.15,0,0],'night':[0,.6,.6,1.2,.7,1.6,.3,0,0,0],'house':[1.2,.7,.7,1.8,1.3,0,0],'bait':[.7,.9,1.3,0,0,0]}
for nm in R:
    rng=np.random.default_rng(7);cut=R[nm]['cut'];N=int(cut[-1]*SR);s=load(f'a/{nm}.wav')[:N];s=np.pad(s,((0,N-len(s)),(0,0)))
    G=np.zeros(N)
    for k,(a,b) in enumerate(zip(cut,cut[1:])):
        e=min(b,cut[-1]-1.2);r=20*np.log10(np.sqrt((s[int(a*SR):int(e*SR)]**2).mean()));g=-20-r+(1 if k==len(cut)-2 else 0);G[int(a*SR):int(b*SR)]=np.clip(g,-5,14)
    k=int(.4*SR);G=uniform_filter1d(G,k);s*=(10**(G/20))[:,None]
    w=sosfilt(butter(2,(250,2600),'bp',fs=SR,output='sos'),rng.standard_normal((N,2)),axis=0);t=np.arange(N)/SR
    w*=(.55+.3*np.sin(2*np.pi*.31*t)+.15*np.sin(2*np.pi*.83*t+1))[:,None];e=np.zeros(N)
    for (a,b),v in zip(zip(cut,cut[1:]),W[nm]):e[int(a*SR):int(b*SR)]=v
    k=int(.35*SR);e=uniform_filter1d(e,k);y=s+w*e[:,None]*.022
    for c in cut[1:-1]:
        u=np.arange(int(.5*SR))/SR;h=sosfilt(butter(2,(300,2400),'bp',fs=SR,output='sos'),rng.standard_normal((len(u),2)),axis=0)*(np.sin(np.pi*u/.5)**2)[:,None]*.045;q=int((c-.25)*SR);y[q:q+len(h)]+=h[:N-q]
    f=int(.5*SR);y[-f:]*=np.linspace(1,0,f)[:,None];wavfile.write('a/raw.wav',SR,y.astype(np.float32));g=-14-lu('a/raw.wav')[0]
    for _ in range(3):
        subprocess.run(['ffmpeg','-y','-v','error','-i','a/raw.wav','-af',f'volume={g}dB,aresample=192000,alimiter=limit=0.82:level=false:attack=3:release=80,aresample=48000','-ar','48000','-c:a','pcm_s24le',f'a/{nm}-mix.wav']);l=lu(f'a/{nm}-mix.wav');g+=-14-l[0]
    m=load(f'a/{nm}-mix.wav').mean(1);db=lambda a,b:int(round(20*np.log10(np.sqrt((m[int(a*SR):int(b*SR)]**2).mean())+1e-6)))
    print(nm,l)
    for c in cut[1:-1]:print(' ',c,[db(c-1+.2*j,c-.8+.2*j) for j in range(10)])
