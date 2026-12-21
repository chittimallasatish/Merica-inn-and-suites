import numpy as np, subprocess, wave, sys
SR=44100
def load(f):
    r=subprocess.run(['ffmpeg','-v','error','-i',f,'-f','s16le','-ac','2','-ar',str(SR),'-'],capture_output=True,check=True).stdout
    return np.frombuffer(r,np.int16).reshape(-1,2).astype(np.float32)/32768
def best_start(a,dur):
    e=np.sqrt((a.mean(1)**2).reshape(-1,SR//10)[: len(a)//(SR//10)].mean(1)) if False else None
    hop=SR//10; n=len(a)//hop; env=np.sqrt((a[:n*hop].mean(1)**2).reshape(n,hop).mean(1))
    w=int(dur*10); best=0; bv=-1
    for s in range(0,max(1,n-w)):
        v=env[s:s+w].mean()+0.5*env[s:s+20].mean()   # loud overall + strong first 2 s
        if v>bv: bv=v; best=s
    return best/10
def bed(name,dur,start=None):
    a=load(f'/home/user/work/px/{name}.mp3')
    st=best_start(a,dur) if start is None else start
    seg=a[int(st*SR):int(st*SR)+int(dur*SR)]
    if len(seg)<int(dur*SR): seg=np.vstack([seg,np.zeros((int(dur*SR)-len(seg),2),np.float32)])
    fi=int(0.25*SR); fo=int(1.8*SR)
    seg[:fi]*=np.linspace(0,1,fi)[:,None]; seg[-fo:]*=np.linspace(1,0,fo)[:,None]
    return seg,st
def save(f,x):
    x=x/max(1e-9,np.max(np.abs(x)))*0.95
    w=wave.open(f,'wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((x*32767).astype(np.int16).tobytes());w.close()
