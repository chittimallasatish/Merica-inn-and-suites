# Google Earth-style fly: North Pole close-up -> pull out to globe -> dive to Wills Point, TX.
# Usage: python3 fly.py start end outdir [scale]   (frames at 30 fps, scene = 7.0 s = 210 frames)
import numpy as np, json, sys, os
from PIL import Image
a0,a1,OUT=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]; SC=float(sys.argv[4]) if len(sys.argv)>4 else 1.0
W,H=int(2160*SC),int(3840*SC); FOV=np.radians(40); R=6371.0
LAT_T,LON_T=32.709,-96.008
os.makedirs(OUT,exist_ok=True)
def load(p): return np.asarray(Image.open(p).convert('RGB'))
BM=load('earth-blue-marble.jpg').astype(np.float32)
SKY=load('night-sky.png').astype(np.float32)
SRC=[]
GEO={'L_texas':{'W0':-107.0,'N0':37.0,'res':0.008},'L_mosaic':{'W0':-98.5,'N0':34.7,'res':0.002},'L_mid':json.load(open('mid.json')),'L_hi':json.load(open('hi.json'))}
for name,lo,hi_ in [('L_texas',8.0,3.0),('L_mosaic',1.2,0.5),('L_mid',0.25,0.1),('L_hi',0.06,0.025)]:
    a=np.load(name+'.npy').astype(np.float32); g=GEO[name]
    SRC.append((a,g,lo,hi_))
# match satellite colours to a brighter, Earth-viewer look
def grade(c):
    c=np.clip(c/255.0,0,1)**0.78*1.14
    l=c.mean(-1,keepdims=True); c=l+(c-l)*1.2
    return np.clip(c,0,1)*255
def bil(img,y,x,wrap=False):
    h,w=img.shape[:2]
    x=np.mod(x,w) if wrap else np.clip(x,0,w-1.001); y=np.clip(y,0,h-1.001)
    x0=x.astype(np.int32)%w; y0=y.astype(np.int32); fx=(x-np.floor(x))[:,None]; fy=(y-y0)[:,None]
    x1=(x0+1)%w if wrap else np.minimum(x0+1,w-1); y1=np.minimum(y0+1,h-1)
    return (img[y0,x0]*(1-fx)+img[y0,x1]*fx)*(1-fy)+(img[y1,x0]*(1-fx)+img[y1,x1]*fx)*fy
def sm(x): x=np.clip(x,0,1); return x*x*(3-2*x)
def ez(x): x=np.clip(x,0,1); return 0.5-0.5*np.cos(np.pi*x)

rng=np.random.default_rng(3)
def fractal(n):
    acc=np.zeros((n,n),np.float32)
    for o,amp in [(8,1),(16,.5),(32,.3),(64,.18),(128,.1),(256,.06),(512,.04)]:
        acc+=np.asarray(Image.fromarray((rng.random((o,o))*255).astype(np.uint8)).resize((n,n),Image.BICUBIC),np.float32)/255*amp
    return acc/acc.max()
nz=fractal(2048); cr=fractal(2048)
cracks=np.exp(-((cr-0.5)*40)**2)
NZ3=np.asarray(Image.fromarray((fractal(1024)*255).astype(np.uint8)).resize((2048,2048),Image.BICUBIC),np.float32)[...,None].repeat(3,-1)/255
ICE=np.stack([190+40*nz-55*cracks,203+36*nz-42*cracks,222+24*nz-18*cracks],-1).clip(0,255).astype(np.float32)
def path(t):
    # returns (lat_c, h_km)
    if t<0.8: return 90.0, 3500-400*t/0.8
    if t<2.6:
        k=ez((t-0.8)/1.8); return 90-24*k, float(np.exp(np.log(3100)+(np.log(30000)-np.log(3100))*k))
    if t<3.3:
        k=ez((t-2.6)/0.7); return 66-18*k, 30000.0
    if t<6.3:
        k=(t-3.3)/3.0; kl=ez(min(1,k*2.0)); kh=ez(k)
        return 48-(48-LAT_T)*kl, float(np.exp(np.log(30000)+(np.log(12)-np.log(30000))*kh))
    return LAT_T, 12-1.5*ez((t-6.3)/0.7)

def unit(lat,lon):
    la,lo=np.radians(lat),np.radians(lon); return np.array([np.cos(la)*np.cos(lo),np.cos(la)*np.sin(lo),np.sin(la)])
V84=unit(0,LON_T+180)  # "up" when looking straight down on the pole: away from Texas' meridian
yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
tf=np.tan(FOV/2); sx=((xx+0.5)/W*2-1)*tf*W/H; sy=(1-(yy+0.5)/H*2)*tf
sx=sx.ravel(); sy=sy.ravel()
def project(C,f,r,u,lat,lon):
    p=unit(lat,lon)*R-C; z=p@f
    if z<=0: return None
    return ((p@r)/z/(tf*W/H)*0.5+0.5)*W/SC/2, (0.5-(p@u)/z/tf*0.5)*H/SC/2   # CSS px (1080x1920)
labels={}
for fi in range(a0,a1):
    t=fi/30.0; lat_c,h=path(t)
    C=unit(lat_c,LON_T)*(R+h); f=-C/np.linalg.norm(C)
    up=np.array([0,0,1.0])+V84*0.02; up=up-(up@f)*f; u=up/np.linalg.norm(up); r=np.cross(f,u)
    d=f[None,:]+sx[:,None]*r[None,:]+sy[:,None]*u[None,:]; d/=np.linalg.norm(d,axis=1,keepdims=True)
    b=d@C; c=C@C-R*R; disc=b*b-c; hit=disc>0
    s=-b-np.sqrt(np.maximum(disc,0)); hit&=s>0
    img=np.zeros((W*H,3),np.float32)
    # stars + atmosphere for misses
    miss=~hit
    if miss.any():
        dm=d[miss]; az=np.arctan2(dm@u, dm@r); el=np.arcsin(np.clip(dm@f,-1,1))
        img[miss]=bil(SKY,(el/np.pi*2)%1*(SKY.shape[0]-1),(az/(2*np.pi)+0.5)*(SKY.shape[1]-1))*0.9
        # atmosphere glow around the limb
        closest=np.sqrt(np.maximum(C@C-b[miss]**2,0)); g=np.exp(-np.maximum(closest-R,0)/180.0)*(b[miss]<0)
        img[miss]=img[miss]*(1-g[:,None]*0.9)+np.array([90,160,255])*g[:,None]*0.9
    P=C[None,:]+d[hit]*s[hit][:,None]; P/=R
    lat=np.degrees(np.arcsin(np.clip(P[:,2],-1,1))); lon=np.degrees(np.arctan2(P[:,1],P[:,0]))
    col=bil(BM,(90-lat)/180*(BM.shape[0]-1),(lon+180)/360*BM.shape[1]-0.5,wrap=True)
    # Arctic sea ice (the texture is a summer image with open water at the pole)
    pm=lat>74
    if pm.any():
        rr=(90-lat[pm])/16.0; px=(0.5+0.5*rr*np.cos(np.radians(lon[pm])))*(ICE.shape[1]-1); py=(0.5+0.5*rr*np.sin(np.radians(lon[pm])))*(ICE.shape[0]-1)
        ice=bil(ICE,py,px); nzs=bil(NZ3,py,px)[:,0]; cm=col[pm]; ocean=sm((cm[:,2]-cm[:,0]-10)/30)
        wgt=np.maximum(sm((lat[pm]-77-9*(nzs-0.3))/0.9)*ocean*0.95,sm((lat[pm]-85.5)/2.0))[:,None]
        col[pm]=cm*(1-wgt)+ice*wgt
    fp=0.728*h/H*1.0  # km per output pixel (approx)
    for a,g,lo,hi_ in SRC:
        wz=float(sm((lo-fp)/(lo-hi_)))
        if wz<=0: continue
        gy=(g['N0']-lat)/g['res']; gx=(lon-g['W0'])/g['res']; hh,ww=a.shape[:2]
        m=(gx>0)&(gx<ww-1)&(gy>0)&(gy<hh-1)
        if not m.any(): continue
        edge=np.minimum.reduce([gx[m],ww-1-gx[m],gy[m],hh-1-gy[m]])/(0.08*min(hh,ww))
        wgt=(sm(edge)*wz)[:,None]
        sc=bil(a,gy[m],gx[m])
        cm=col[m]; col[m]=cm*(1-wgt)+sc*wgt
    col=grade(col)
    # limb shading for the globe stage
    nd=-(d[hit]*P).sum(1); col*=(0.55+0.45*np.clip(nd,0,1)**0.5)[:,None]
    img[hit]=col
    im=Image.fromarray(np.clip(img,0,255).astype(np.uint8).reshape(H,W,3))
    if SC!=1.0: im=im.resize((2160,3840),Image.LANCZOS)
    im.save(f'{OUT}/e{fi:05d}.jpg',quality=92)
    lb={'h':h}
    for k,(la,lo) in {'np':(89.99,0),'tx':(31.2,-99.3),'wp':(LAT_T,LON_T),'dfw':(32.78,-96.80),'lt':(32.85,-95.93)}.items():
        pp=project(C,f,r,u,la,lo); lb[k]=pp and [round(pp[0],1),round(pp[1],1)]
    labels[fi]=lb
json.dump(labels,open(f'{OUT}/labels_{a0}.json','w'))
print('done',a0,a1)
