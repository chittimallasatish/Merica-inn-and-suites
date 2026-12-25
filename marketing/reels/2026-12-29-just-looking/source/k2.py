from keylib import *
import numpy as np
P='17982108015'
L=dict(rooster=('39-80vg9j','39-2t24qh',862),saddle=('39-1a4lhs','39-r92owc',862),wheel=('39-vqjy8g','40-yg7xb4',1150),lamp=('40-ajxfto','40-kgz7mf',862),chair=('40-nme704','40-5cxy64',862))
S=Image.new('RGB',(2000,760),(190,180,165))
for i,(k,(a,b,W)) in enumerate(L.items()):
    t=key(load(P+a,P+b,W),f'img/{k}.png',white=False,lo=.42 if k in('rooster','chair') else .3,hi=.66 if k in('rooster','chair') else .6); t=t.copy(); t.thumbnail((390,740)); S.paste(t,(5+i*400,10),t)
S.save('k2.jpg')
# pillow green tint
im=Image.open('img/pillow.png'); f=np.asarray(im).astype(np.float32); r,g,b=f[...,0],f[...,1],f[...,2]
m=(g>r+3)&(r>120)&(np.abs(g-b)<40); f[...,1]=np.where(m,r,g); f[...,2]=np.where(m,np.minimum(b,r),b); Image.fromarray(f.astype(np.uint8)).save('img/pillow.png')
p=Image.open('/mnt/project-files/marketing/photos/2026-pro/Merica-Two-Queen-Room-Pro.png').convert('RGB'); p.crop((330,0,1644,2336)).resize((1620,2880),Image.LANCZOS).save('img/queen.jpg',quality=93)
