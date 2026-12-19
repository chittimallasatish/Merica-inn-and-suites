import numpy as np, sys
from PIL import Image, ImageFilter
def grade(src,dst,crop=None,up=False):
    im=Image.open(src).convert('RGB')
    if crop: im=im.crop(crop)
    if up or im.width<1800: im=im.resize((im.width*2,im.height*2),Image.LANCZOS)
    a=np.asarray(im).astype(np.float32)/255
    m=a.reshape(-1,3).mean(0); g=m.mean(); a=a*(1+0.5*(g/m-1))
    a[...,0]+=0.05*0.5; a[...,2]-=0.05*0.5
    lo,hi=np.percentile(a,0.4),np.percentile(a,99.6); a=(a-lo)/(hi-lo)
    a=np.clip(a,0,1); a=a+0.12*(1-a)*(a<0.35)*(0.35-a)/0.35
    a=(a-0.5)*1.1+0.5
    l=a.mean(2,keepdims=True); a=l+(a-l)*1.15
    h,w=a.shape[:2]; y,x=np.ogrid[:h,:w]; r=np.sqrt(((x-w/2)/(w/2))**2+((y-h/2)/(h/2))**2)
    a=a*(1-0.08*np.clip(r-0.6,0,1)[...,None])
    out=Image.fromarray((np.clip(a,0,1)*255).astype(np.uint8)).filter(ImageFilter.UnsharpMask(2,60,2))
    out.save(dst,quality=93); print(dst,out.size)
P='/home/user/work/photos/'; O='/home/user/work/reels/photos/'
grade(P+'King_size_Bed-1920w.jpg',O+'king.jpg')
grade(P+'IMG_0894-1920w.jpeg',O+'room.jpg')
grade(P+'IMG_0911-1920w.jpeg',O+'breakfast.jpg')
grade(P+'IMG_0917-1920w.jpeg',O+'lobby.jpg')
im=Image.open(P+'building.jpg');print('building',im.size); im.convert('RGB').save(O+'building.jpg',quality=93)
