import numpy as np,subprocess,json
from PIL import Image,ImageFilter
from scipy import ndimage as nd
O='/tmp/e2/img/'
def cut(p,lo,hi):
    f=np.asarray(Image.open(p).convert('RGB')).astype(np.float32);mn=f.min(2)
    bg=mn>lo;lab,n=nd.label(bg);ed=np.unique(np.r_[lab[0],lab[-1],lab[:,0],lab[:,-1]])
    sz=nd.sum(bg,lab,range(n+1));keep=np.isin(lab,ed[ed>0])|((sz[lab]>350)&bg)
    k2=nd.binary_dilation(keep,iterations=3)
    al=np.where(k2,np.clip((hi-mn)/(hi-lo+40),0,1),1);al=nd.gaussian_filter(al,.8);al=np.clip((al-.35)/.55,0,1)
    # pull white out of the edge
    e=(al<.98)[...,None];c=np.where(e,np.clip((f-255*(1-al[...,None]))/np.maximum(al[...,None],.25),0,255),f)
    er=nd.minimum_filter(al,5)<.95;c=np.where(er[...,None],np.minimum(c,nd.median_filter(f,(9,9,1))*.92),c)
    return f,np.dstack([c,al*255]).clip(0,255).astype(np.uint8)
def up(a,s): 
    im=Image.fromarray(a);r=im.convert('RGBa').resize((int(im.width*s),int(im.height*s)),Image.LANCZOS).convert('RGBA');rgb=r.convert('RGB').filter(ImageFilter.UnsharpMask(4,60,2));rgb.putalpha(r.getchannel('A'));return rgb
f,h=cut('/tmp/px3/L0_22.jpg',225,250)
# hide the phone itself (redrawn crisp); keep hand
hand=h.copy();up(hand,3).save(O+'hand.png')
r,g,b=[f[...,i] for i in range(3)];m=(r>b+14)&(r>45);box=np.zeros_like(m);box[600:985,640:772]=1;m&=box
m=nd.binary_fill_holes(nd.binary_closing(m,iterations=5));m=nd.binary_opening(m,iterations=2);lab,n=nd.label(m);sz=nd.sum(m,lab,range(1,n+1));m=np.isin(lab,1+np.where(sz>1500)[0])
a=np.clip((nd.gaussian_filter(m.astype(float),1.2)-.3)/.5,0,1)*h[...,3];tips=np.dstack([h[...,:3],a]).astype(np.uint8);up(tips,3).save(O+'tips.png')
_,p=cut('/tmp/px3/L2_27.jpg',225,250);p=p[280:700,530:];up(p,2).save(O+'finger.png');print(p.shape)
S=Image.new('RGB',(1500,700),(40,120,60))
for i,q in enumerate(['hand','tips','finger']):
    t=Image.open(O+q+'.png');t.thumbnail((500,700));S.paste(t,(i*500,0),t)
S.save('/tmp/px3/k.jpg')
d=dict(json.load(open('/tmp/px/idx.json')))
for k in ['1_7','2_4']:subprocess.run(['curl','-s','-o',f'/tmp/px/L{k}.jpg',d[k]+'_1280.jpg'])
def mk(k,out,fx):
    im=Image.open(f'/tmp/px/L{k}.jpg').convert('RGB');w,H=im.size;cw=int(H*9/16);x=int((w-cw)*fx);im.crop((x,0,x+cw,H)).resize((1620,2880),Image.LANCZOS).filter(ImageFilter.UnsharpMask(3,60,2)).save(O+out+'.jpg',quality=93)
mk('1_7','puppy',.3)
im=Image.open('/tmp/px/L2_4.jpg').convert('RGB');w,H=im.size;im.crop((w-int(H*9/16),0,w,H)).resize((540,960)).filter(ImageFilter.GaussianBlur(16)).save(O+'room.jpg',quality=95);print(d['1_7'],d['2_4'])
