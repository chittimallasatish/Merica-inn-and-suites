# Detail transfer: each layer keeps its parent's colour (ending at NASA Blue Marble) and adds Sentinel-2 detail.
import numpy as np, json, cv2
from PIL import Image
BM=np.asarray(Image.open('earth-blue-marble.jpg').convert('RGB')).astype(np.float32)
def sample(img,g,lat,lon):
    y=(g['N0']-lat)/g['res']; x=(lon-g['W0'])/g['res']
    return cv2.remap(img,x.astype(np.float32),y.astype(np.float32),cv2.INTER_LINEAR,borderMode=cv2.BORDER_REFLECT)
gBM={'W0':-180,'N0':90,'res':360/BM.shape[1]}
def grid(g,shape):
    h,w=shape; lat=g['N0']-(np.arange(h)+0.5)[:,None]*g['res']+0*np.arange(w)[None,:]; lon=g['W0']+(np.arange(w)+0.5)[None,:]*g['res']+0*lat
    return lat,lon
def layer(raw,g,parent,gp,sigma,k,name,water=False):
    S=raw.astype(np.float32); valid=(S.sum(2)>0).astype(np.float32)
    lat,lon=grid(g,S.shape[:2]); base=sample(parent,gp,lat,lon)
    D=S-cv2.GaussianBlur(S,(0,0),sigma)
    vm=cv2.GaussianBlur(valid,(0,0),sigma*2)>0.99
    if water:
        wm=(base[...,2]>base[...,0]+8).astype(np.float32); vm=vm*(1-cv2.GaussianBlur(wm,(0,0),3))
    else: vm=vm.astype(np.float32)
    # match local detail brightness to the parent: scale by parent/raw luminance
    Lp=cv2.GaussianBlur(base.mean(2),(0,0),sigma*3)+8; Ls=cv2.GaussianBlur(S.mean(2),(0,0),sigma*3)+8
    gain=np.clip(Lp/Ls,0.5,2.5)[...,None]
    out=np.clip(base+k*D*gain*vm[...,None],0,255)
    np.save(name,out.astype(np.uint8)); Image.fromarray(out.astype(np.uint8)).resize((min(1400,out.shape[1]),int(out.shape[0]*min(1400,out.shape[1])/out.shape[1]))).save(name+'_prev.jpg',quality=85)
    print(name,out.shape); return out.astype(np.float32)
gT={'W0':-107.0,'N0':37.0,'res':0.008}; gM={'W0':-98.5,'N0':34.7,'res':0.002}
gMid=json.load(open('mid.json')); gHi=json.load(open('hi.json'))
TX=layer(np.load('texas_raw.npy').transpose(1,2,0),gT,BM,gBM,5.5,1.25,'L_texas',water=True)
MO=layer(np.load('mosaic_raw.npy').transpose(1,2,0),gM,TX,gT,2.2,1.1,'L_mosaic')
MI=layer(np.load('mid.npy').transpose(1,2,0),gMid,MO,gM,2.6,1.0,'L_mid')
HI=layer(np.load('hi.npy').transpose(1,2,0),gHi,MI,gMid,2.2,1.0,'L_hi')
# Close-up layers: true Sentinel-2 colours, matched as a whole to the layer above them
def match(raw,g,parent,gp,name):
    S=raw.astype(np.float32); lat,lon=grid(g,S.shape[:2]); base=sample(parent,gp,lat,lon)
    m=S.reshape(-1,3).mean(0); s=S.reshape(-1,3).std(0); bm=base.reshape(-1,3).mean(0); bs=base.reshape(-1,3).std(0)
    out=(S-m)/s*np.maximum(bs,s*0.9)+bm
    out=np.clip(out,0,255); np.save(name,out.astype(np.uint8)); Image.fromarray(out.astype(np.uint8)).save(name+'_prev.jpg',quality=85); print(name,bm,m); return out
MI=match(np.load('mid.npy').transpose(1,2,0),gMid,MO,gM,'L_mid')
HI=match(np.load('hi.npy').transpose(1,2,0),gHi,MI,gMid,'L_hi')
