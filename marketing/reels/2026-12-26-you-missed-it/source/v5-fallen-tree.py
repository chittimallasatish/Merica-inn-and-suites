import numpy as np,cv2
from PIL import Image,ImageFilter
im=np.asarray(Image.open('img/tree.jpg').convert('RGB'));H,W=im.shape[:2];s=3
P=np.array([[275,38],[290,38],[300,60],[340,90],[350,140],[372,210],[400,330],[432,400],[440,520],[472,640],[472,700],[410,745],[380,760],[290,752],[200,745],[90,740],[72,680],[95,600],[90,540],[120,470],[130,410],[150,340],[190,230],[205,150],[245,90],[262,60]],np.int32)*s
poly=np.zeros((H,W),np.uint8);cv2.fillPoly(poly,[P],255)
lum=im.mean(2);sat=im.max(2).astype(int)-im.min(2)
d=((lum<150)|(sat>70)).astype(np.uint8)*255
d=cv2.morphologyEx(d,cv2.MORPH_CLOSE,np.ones((31,31),np.uint8));d=cv2.morphologyEx(d,cv2.MORPH_OPEN,np.ones((5,5),np.uint8))
a=np.minimum(d,poly);n,l,st,_=cv2.connectedComponentsWithStats(a);a=(l==1+st[1:,4].argmax()).astype(np.uint8)*255
a=cv2.GaussianBlur(a,(0,0),2)
bg=im.copy()
def put(src,x0,y0,x1,y1): bg[y0*s:y1*s,x0*s:x1*s]=cv2.resize(src,((x1-x0)*s,(y1-y0)*s),interpolation=cv2.INTER_CUBIC)
c=lambda x0,y0,x1,y1:im[y0*s:y1*s,x0*s:x1*s]
q=c(128,0,206,178);put(q,128,0,279,178);put(q[:,::-1],279,0,430,178)
put(np.repeat(c(108,178,125,254).mean(1,keepdims=True).astype(np.uint8),10,1),112,178,430,254)   # wall
lw=c(0,254,90,655);put(lw,110,254,268,655);put(lw[:,::-1],268,254,428,655)                       # lower windows
put(c(0,655,72,742),60,655,270,742);put(c(0,655,72,742)[:,::-1],270,655,486,742)                  # sill, floor
put(c(464,440,500,655)[:,::-1],428,440,466,655)
mk2=poly.copy();mk2[0:178*s,140*s:420*s]=255;mk2[178*s:655*s,118*s:432*s]=255;mk2[440*s:655*s,118*s:462*s]=255
B=bg.astype(np.float32);k=cv2.GaussianBlur(cv2.dilate(mk2,np.ones((24,24),np.uint8)),(0,0),6)[...,None]/255.;R=im*(1-k)+B*k
T=np.dstack([im,a]);ang=-68;sc=.72;M=cv2.getRotationMatrix2D((275*s,520*s),ang,sc);M[0,2]+=-22*s;M[1,2]+=150*s
r=cv2.warpAffine(T,M,(W,H),flags=cv2.INTER_CUBIC);ra=r[...,3:]/255.
sh=cv2.GaussianBlur(np.roll(r[...,3],45,0),(0,0),30)[...,None]/255.*.6;R=R*(1-sh)
R=R*(1-ra)+r[...,:3]*ra
rng=np.random.default_rng(4)                                        # loose ornaments
for x,y,q,col in [(130,880,17,(190,30,34)),(170,905,13,(225,225,228)),(470,900,15,(190,30,34)),(420,945,18,(222,222,226)),(240,890,14,(196,36,40))]:
    yy,xx=np.mgrid[0:H,0:W][0][(y-60)*s:(y+15)*s if y+15<960 else H],None
    Y,X=np.ogrid[:H,:W];D=np.hypot(X-x*s,Y-y*s)/(q*s);S=np.exp(-(((X-x*s)/(q*s*1.2))**2+((Y-(y+q*.9)*s)/(q*s*.4))**2)*1.5)[...,None]*.6;R=R*(1-S)
    li=np.clip(1.25-np.hypot(X-(x-q*.35)*s,Y-(y-q*.4)*s)/(q*s)*.75,.3,1.4)[...,None];al=np.clip((1-D)*q*s/3,0,1)[...,None];hi=np.exp(-(np.hypot(X-(x-q*.35)*s,Y-(y-q*.4)*s)/(q*s*.18))**2)[...,None]*150
    R=R*(1-al)+(np.array(col)*li+hi)*al
Image.fromarray(np.clip(R,0,255).astype(np.uint8)).save('img/fallen.jpg',quality=93)
o=Image.new('RGB',(1080,960));o.paste(Image.fromarray(np.clip(B,0,255).astype(np.uint8)).resize((540,960)),(0,0));o.paste(Image.open('img/fallen.jpg').resize((540,960)),(540,0));o.save('/tmp/v5/tr.jpg')
