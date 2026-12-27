import numpy as np,onnxruntime as ort,os
from PIL import Image,ImageDraw,ImageFilter
s=ort.InferenceSession(os.path.expanduser('~/.u2net/isnet.onnx'))
def cut(n):
    im=Image.open(f'img/{n}.jpg').convert('RGB');x=np.asarray(im.resize((1024,1024),1),np.float32)/255-.5
    m=s.run(None,{s.get_inputs()[0].name:x.transpose(2,0,1)[None]})[0][0,0];m=(m-m.min())/(m.max()-m.min())
    a=Image.fromarray((np.clip((m-.12)/.76,0,1)*255).astype(np.uint8)).resize(im.size,3).filter(ImageFilter.GaussianBlur(2))
    z=Image.new('L',im.size,255);dd=ImageDraw.Draw(z)
    for q in ([(1288,1055,1390,1200),(100,1700,190,1830)] if n=='dog' else [(-20,1520,250,1830),(1480,2200,1640,2660)]): dd.ellipse(q,fill=0)
    pass
    a=Image.fromarray(np.minimum(np.asarray(a),np.asarray(z.filter(ImageFilter.GaussianBlur(5)))))
    b=np.asarray(im).astype(np.float32)*[.98,1.03,1.28]; b=np.clip(b*1.04,0,255).astype(np.uint8)
    o=Image.fromarray(b);o.putalpha(a);o.resize((1080,1920),1).save(f'img/{n}cut.png')
cut('dog');cut('dogup')
# eaten cookies
rng=np.random.default_rng(5);c=Image.open('img/cookies.jpg').convert('RGB');A=np.asarray(c).astype(np.float32)
H,W=A.shape[:2];foil=c.crop((780,60,1125,560)).resize((800,1200),1)
F=Image.new('RGB',(W,H))
for y in range(0,H,1200):
    for x in range(0,W,800):
        t=foil.transpose(0) if (x//800)%2 else foil
        if (y//1200)%2:t=t.transpose(1)
        F.paste(t,(x,y))
S=4;m=Image.new('L',(W//S*1,H//S));d=ImageDraw.Draw(m)
def bite(x,y,r):
    for k in range(7):
        a=k/7*6.283+rng.uniform(0,.5);q=r*.42;d.ellipse([(x+np.cos(a)*r*.72-q)/S,(y+np.sin(a)*r*.72-q)/S,(x+np.cos(a)*r*.72+q)/S,(y+np.sin(a)*r*.72+q)/S],fill=255)
    d.ellipse([(x-r*.8)/S,(y-r*.8)/S,(x+r*.8)/S,(y+r*.8)/S],fill=255)
# coordinates in 1620x2880; sheet px*3
for x,y,r in [(1290,840,190),(1230,640,150),(640,1530,210),(600,1760,130),(1430,1650,230),(1450,1900,170),(300,900,170),(280,120,200),(60,330,140),(620,2420,230),(520,2640,190),(960,2480,190),(1460,500,200)]: bite(x,y,r)
e=Image.new('L',m.size);d=ImageDraw.Draw(e)
for x,y,a,b in [(115,610,113,143),(375,615,121,138),(312,345,131,155),(75,360,92,126),(125,125,128,128),(465,140,93,152),(120,880,133,128),(390,880,138,108)]: d.ellipse([(x-a)*3/S,(y-b)*3/S,(x+a)*3/S,(y+b)*3/S],fill=255)
m=m.resize((W,H),3).filter(ImageFilter.GaussianBlur(5));M=np.asarray(m,np.float32)/255
nz=np.asarray(Image.fromarray((rng.random((H//9,W//9))*255).astype(np.uint8)).resize((W,H),3),np.float32)/255-.5
M=M+nz*.22
C=np.asarray(e.resize((W,H),3).filter(ImageFilter.GaussianBlur(10)),np.float32)/255
hole=np.clip((M-.62)/.08,0,1);rim=np.clip((M-.2)/.08,0,1)
bis=np.array([205,168,112],np.float32)*(1+nz[...,None]*.45)
sh=np.asarray(m.filter(ImageFilter.GaussianBlur(26)),np.float32)/255
fo=np.asarray(F,np.float32)*(.45+.55*np.clip((sh-.45)/.5,0,1))[...,None]
hole=hole*C;rim=rim*C;fo=np.clip(fo*1.35+12,0,255)
R=A*(1-rim[...,None])+bis*rim[...,None];R=R*(1-hole[...,None])+fo*hole[...,None]
o=Image.fromarray(np.clip(R,0,255).astype(np.uint8));d=ImageDraw.Draw(o)
for i in range(160):
    x,y=rng.uniform(150,1500),rng.uniform(200,2100);q=rng.uniform(3,11)
    if M[int(y),int(x)]>.75: d.ellipse([x-q+3,y-q+5,x+q+3,y+q+5],fill=(40,34,30));d.ellipse([x-q,y-q*.8,x+q,y+q*.8],fill=tuple(int(v*rng.uniform(.8,1.1)) for v in (205,170,118)))
o.save('img/crumbs.jpg',quality=93)
p=Image.new('RGB',(1620,960),(120,140,150))
for i,n in enumerate(['dogcut','dogupcut']):
    q=Image.open(f'img/{n}.png').resize((540,960));p.paste(q,(i*540,0),q)
p.paste(o.resize((540,960)),(1080,0));p.save('/tmp/v5/cut.jpg')
