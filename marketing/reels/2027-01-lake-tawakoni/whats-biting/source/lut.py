import numpy as np
from shots import S
N=33
g=np.linspace(0,1,N); B,G,R=np.meshgrid(g,g,g,indexing='ij'); I=np.stack([R,G,B],-1).reshape(-1,3)
def hlg(e):
    a,b,c=.17883277,.28466892,.55991073
    s=np.where(e<=.5,e*e/3,(np.exp((e-c)/a)+b)/12)
    Y=s@np.array([.2627,.678,.0593]); L=s*np.maximum(Y,1e-6)[:,None]**.2
    M=np.array([[1.6605,-.5876,-.0728],[-.1246,1.1329,-.0083],[-.0182,-.1006,1.1187]])
    return L@M.T/.203
for n,f,_,_,_,h,(ex,wm,ti,sat,con),_ in S:
    L=hlg(I) if h else I**2.2
    L=L*ex*np.array([1+wm,1-ti,1-wm*1.3])
    Y=np.maximum(L@np.array([.2126,.7152,.0722]),1e-6)
    if h: # shoulder on luminance, keep colour
        k=.45; Yt=np.where(Y<k,Y,k+(1-k)*(1-np.exp(-(Y-k)/(1-k)*.75))); L=L*(Yt/Y)[:,None]
    v=np.clip(L,0,None); m=v.max(1); ov=m>1  # desaturate out-of-range instead of clipping
    Y2=np.minimum(v@np.array([.2126,.7152,.0722]),1)
    t=np.where(ov,(1-Y2)/np.maximum(m-Y2,1e-6),1)[:,None]; v=Y2[:,None]+(v-Y2[:,None])*t
    d=np.clip(v,0,1)**(1/2.2)
    s=d*d*(3-2*d); d=d+(s-d)*con
    y=(d@np.array([.2126,.7152,.0722]))[:,None]; d=y+(d-y)*sat
    sh=(1-y)**2*y*4; hi=y**2*(1-y)*4     # teal shadows, warm highlights
    d=d+sh*np.array([-.012,.004,.014])+hi*np.array([.02,.006,-.018])
    d=np.clip(d,0,1)*.985+.008
    open(f'lut/{n}.cube','w').write(f'LUT_3D_SIZE {N}\n'+'\n'.join('%.5f %.5f %.5f'%tuple(x) for x in d))
