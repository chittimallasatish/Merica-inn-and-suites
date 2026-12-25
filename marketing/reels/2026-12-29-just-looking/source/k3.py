from keylib import *
P='17982108015'
def key2(M,out):
    f=np.asarray(M).astype(np.float32); r,g,bl=[f[...,i].copy() for i in range(3)]
    mx=np.maximum(r,g); q=(bl-mx)/np.maximum(bl,30)
    al=1-np.clip((q-.2)/.25,0,1); al[:, -6:]=0; al[:3]=0
    lab,n=nd.label(al>.5); sz=nd.sum(al>.5,lab,range(1,n+1)); al*=nd.binary_dilation(np.isin(lab,1+np.where(sz>500)[0]),iterations=2)
    al=nd.gaussian_filter(al,.7); al=np.clip((al-.45)/.5,0,1)
    ed=nd.minimum_filter(al,7)<.95; m=ed&(q>.03)|(q>.12)&ed
    bl=np.where(ed,np.minimum(bl,np.maximum(r,g*.9)),bl); g=np.where(m,np.minimum(g,r*.95),g); bl=np.where(m,np.minimum(bl,r*.9),bl)
    im=Image.fromarray(np.dstack([r,g,bl,al*255]).clip(0,255).astype(np.uint8)); im=im.crop(Image.fromarray((al>.1).astype(np.uint8)).getbbox()); im.save(out); print(out,im.size); return im
L=dict(rooster=('39-80vg9j','39-2t24qh',862),saddle=('39-1a4lhs','39-r92owc',862),wheel=('39-vqjy8g','40-yg7xb4',1150),lamp=('40-ajxfto','40-kgz7mf',862),chair=('40-nme704','40-5cxy64',862))
S=Image.new('RGB',(2000,760),(190,180,165))
for i,(k,(a,b,W)) in enumerate(L.items()):
    t=key2(load(P+a,P+b,W),f'img/{k}.png').copy(); t.thumbnail((390,740)); S.paste(t,(5+i*400,10),t)
S.save('k2.jpg')
load('1798210886213-pd4umw','1798210886213-xi5ktg').save('img/air.jpg',quality=95)
Q='/mnt/project-files/marketing/photos/2026-pro/Merica-'
Image.open(Q+'King-Room-Pro.png').convert('RGB').crop((560,300,1960,1654)).save('img/kingchat.jpg',quality=94)
Image.open(Q+'Breakfast-Room-Pro.png').convert('RGB').crop((0,150,1900,1575)).save('img/bfchat.jpg',quality=94)
