import numpy as np
from PIL import Image,ImageFilter,ImageEnhance
I='/tmp/e2/img/';O='/tmp/e2/orig/'
def ld(p):return np.asarray(Image.open(p).convert('RGBA')).astype(np.float32)
fi=ld(O+'finger.png');ha=ld(O+'hand.png');ti=ld(O+'tips.png')
def skin(a):
    r,g,b=a[...,0],a[...,1],a[...,2];return (a[...,3]>250)&(r>b+18)&(r>55)
def st(a):
    q=a[skin(a)][::17,:3];return q.mean(0),q.std(0)
mf,sf=st(fi);mh,sh=st(ha);print('finger',mf,'hand',mh)
T=np.array([134,92,62.]);TS=(sf+sh)/2
def ungrey(a):  # grey smears around nails take the skin's colour
    L=a[...,:3]@np.array([.3,.59,.11],np.float32);k=mh/(mh@np.array([.3,.59,.11]));sat=a[...,0]-a[...,2]
    w=.9*np.clip((26-sat)/20,0,1)*(a[...,3]>5)*np.clip((L-14)/30,0,1)*np.clip((225-L)/50,0,1)
    w=np.asarray(Image.fromarray((w*255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(4))).astype(np.float32)[...,None]/255
    tgt=(L*1.02+4)[...,None]*k;a=a.copy();a[...,:3]=a[...,:3]*(1-w)+tgt*w;return a
def mv(a,m,s):
    a=a.copy();v=a[...,:3]*(T/m);a[...,:3]=v;return a.clip(0,255)
hs=ha.copy()
# only the hand is recoloured; the drawn phone hides the old one
H=mv(ungrey(ha),mh,sh);TT=mv(ungrey(ti),mh,sh);F=mv(fi,mf,sf)
Image.fromarray(H.astype(np.uint8)).save(I+'hand.png');Image.fromarray(TT.astype(np.uint8)).save(I+'tips.png')
f=Image.fromarray(F.astype(np.uint8));W=Image.new('RGBA',(f.width+160,f.height+160));al=Image.new('L',W.size);al.paste(f.getchannel('A').point(lambda v:int(v*.42)),(50,110))
al=al.resize((W.width//4,W.height//4)).filter(ImageFilter.GaussianBlur(6)).resize(W.size);sh=Image.new('RGBA',W.size,(0,0,0,255));sh.putalpha(al);sh.alpha_composite(f,(80,60));sh.save(I+'finger.png');print(f.size,sh.size)
ImageEnhance.Brightness(Image.open(O+'room.jpg')).enhance(.72).save(I+'room.jpg',quality=95)
