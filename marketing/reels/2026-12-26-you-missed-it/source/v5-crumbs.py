import numpy as np,cv2,onnxruntime as ort,os
from PIL import Image,ImageDraw,ImageFilter
s=ort.InferenceSession(os.path.expanduser('~/.u2net/isnet.onnx'))
im=Image.open('img/tree.jpg').convert('RGB');x=np.asarray(im.resize((1024,1024),1),np.float32)/255-.5
m=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0];m=(m-m.min())/(m.max()-m.min())
a=Image.fromarray((np.clip((m-.15)/.7,0,1)*255).astype(np.uint8)).resize(im.size,3);a.save('/tmp/v5/treem.png')
t=im.copy();t.putalpha(a.filter(ImageFilter.GaussianBlur(1.5)))
W,H=im.size;sm=cv2.resize(np.asarray(im),(W//6,H//6),interpolation=3);mk=cv2.dilate((np.asarray(a.resize((W//6,H//6)))>20).astype(np.uint8),np.ones((13,13)))
bg=cv2.inpaint(sm,mk,9,cv2.INPAINT_TELEA);bg=cv2.resize(cv2.GaussianBlur(bg,(0,0),2),(W,H),interpolation=2)
k=cv2.GaussianBlur(cv2.resize(mk*1.,(W,H)),(0,0),14)[...,None];bg=(np.asarray(im)*(1-k)+bg*k).astype(np.uint8)
Image.fromarray(bg).save('/tmp/v5/treebg.jpg')
o=Image.new('RGB',(1620,960));o.paste(im.resize((540,960)),(0,0));q=t.resize((540,960));o.paste(q,(540,0),q);o.paste(Image.fromarray(bg).resize((540,960)),(1080,0));o.save('/tmp/v5/tr.jpg');t.save('/tmp/v5/treecut.png')
# icing and crumbs on the dog's muzzle
rng=np.random.default_rng(8)
for n,(cx,cy) in {'dogcut':(455,1190),'dogupcut':(475,960)}.items():
    d0=Image.open(f'img/{n}.png');L=Image.new('RGBA',d0.size);d=ImageDraw.Draw(L)
    for bx,by,r in [(-115,-20,30),(-85,8,24),(-135,20,20),(95,5,26),(125,-22,20),(0,75,18)]:
        for j in range(9):
            q=r*rng.uniform(.35,.8);X=cx+bx+rng.normal(0,r*.7);Y=cy+by+rng.normal(0,r*.45);d.ellipse([X-q,Y-q*.8,X+q,Y+q*.8],fill=(250,247,238,255) if j<7 else (205,40,45,255))
    for i in range(46):
        X=cx+rng.normal(0,105);Y=cy+rng.normal(5,42);q=rng.uniform(4,11);c=rng.uniform(.8,1.1);d.ellipse([X-q,Y-q*.8,X+q,Y+q*.8],fill=(int(222*c),int(182*c),int(122*c),255))
    A=L.split()[3];sh=Image.new('RGBA',d0.size,(40,22,8,0));sh.putalpha(A.filter(ImageFilter.GaussianBlur(5)).point(lambda v:int(v*.6)))
    hl=np.asarray(A.filter(ImageFilter.GaussianBlur(4)),np.float32)/255;g=np.gradient(hl)[0]*7;arr=np.asarray(L).astype(np.float32);arr[...,:3]=np.clip(arr[...,:3]*(.93+np.clip(g,-.25,.12))[...,None],0,255);L=Image.fromarray(arr.astype(np.uint8))
    al=d0.split()[3];r=Image.alpha_composite(Image.alpha_composite(d0,sh),L.filter(ImageFilter.GaussianBlur(.8)));r.putalpha(al);r.save(f'img/{n}m.png')
o=Image.new('RGB',(1400,700),(120,130,140))
for i,(n,y) in enumerate([('dogcutm',700),('dogupcutm',450)]):
    q=Image.open(f'img/{n}.png').crop((100,y,800,y+700));o.paste(q,(i*700,0),q)
o.save('/tmp/v5/muz.jpg')
