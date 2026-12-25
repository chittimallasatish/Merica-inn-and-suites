import glob,numpy as np
from PIL import Image,ImageFilter
from scipy import ndimage as nd
d='/tmp/claude-tool-results/5cd058f0-db82-5a32-8605-d21def3bc98b/mcp-claude-in-chrome-blob-'
ids=dict(proud=('1798178028520-4f0ea8','1798178028521-58tvtx',0),coffee=('1798178028521-9hui4k','1798178028521-1nqkw5',0),sleep=('1798178028521-gv1xl3','1798178028522-mip7s0',1),toast=('1798178036833-yv3vux','1798178036833-4vuh61',1),caught=('1798178036834-09r63l','1798178036834-9m2biz',1),shrug=('1798178036834-kumoew','1798178036834-oupgt9',0),boss=('1798178036834-4nczvi','1798178036835-gvjfnu',0))
sh=Image.new('RGB',(2100,900),(200,190,175));x=0
for i,(k,(a,b,h)) in enumerate(ids.items()):
    A,B=[Image.open(glob.glob(d+p+'*')[0]).convert('RGB') for p in (a,b)]
    W,H=(1150,862) if h else (862,1150); off=64 if h else 352
    M=Image.new('RGB',(W,H)); M.paste(A.crop((0,0,W,min(780,H))),(0,0)); M.paste(B.crop((0,780-off,W,H-off)),(0,780))
    f=np.asarray(M).astype(np.float32); r,g,bl=f[...,0],f[...,1],f[...,2]
    mx=np.maximum(r,g); q=(bl-mx)/np.maximum(bl,30)
    al=1-np.clip((q-.22)/(.55-.22),0,1)
    if k=='boss':
        from PIL import ImageDraw
        pm=Image.new('L',(W,H));ImageDraw.Draw(pm).polygon([(140,633),(301,676),(354,840),(196,791)],fill=1);al=np.maximum(al,np.asarray(pm).astype(np.float32))
    lab,n=nd.label(al>.5); sz=nd.sum(al>.5,lab,range(1,n+1)); keep=np.isin(lab,1+np.where(sz>400)[0])
    al*=nd.binary_dilation(keep,iterations=3)
    al=nd.gaussian_filter(al,.6); al=np.clip((al-.18)/.74,0,1)
    f[...,2]=np.minimum(bl,mx*1.02+2)
    ed=nd.minimum_filter(al,9)<.95; f[...,2]=np.where(ed,np.minimum(f[...,2],(r+g)/2*.97),f[...,2])
    br=ed&(mx>120)&(np.abs(r-g)<30)&~((g-r>8)&(mx<140)); f[...,1]=np.where(br,np.minimum(g,r*.985),g); f[...,2]=np.where(br,np.minimum(f[...,2],f[...,1]*.98),f[...,2])
    im=Image.fromarray(np.dstack([f,al*255]).clip(0,255).astype(np.uint8))
    bb=Image.fromarray((al>.1).astype(np.uint8)).getbbox(); im=im.crop(bb); im.save(f'img/{k}.png'); print(k,im.size)
    t=im.copy(); t.thumbnail((520,430)); sh.paste(t,(20+(i%4)*520,10+(i//4)*445),t)
sh.save('/tmp/elf/key.jpg')
P='/mnt/project-files/marketing/photos/2026-pro/Merica-'
for o,n,box in [('desk','Front-Desk-Pro',(60,0,921,1530)),('bfast','Breakfast-Room-Pro',(560,0,1464,1607)),('king','King-Room-Pro',(820,0,1750,1654)),('tv','Desk-TV-Corner-Pro',(900,0,1886,1752)),('lobby','Lobby-Lounge-Pro',(0,0,950,1688))]:
    Image.open(P+n+'.png').convert('RGB').crop(box).resize((1620,2880),Image.LANCZOS).save(f'img/{o}.jpg',quality=93)
g=Image.open('/mnt/project-files/marketing/photos/Merica-Golden-Entrance-8K.jpg').convert('RGB');print(g.size)
w=int(g.height*9/16);x=(g.width-w)//2; g.crop((x,0,x+w,g.height)).resize((1620,2880),Image.LANCZOS).save('img/gold.jpg',quality=93)
S=Image.new('RGB',(1950,580))
for i,o in enumerate(['desk','bfast','king','tv','lobby','gold']): S.paste(Image.open(f'img/{o}.jpg').resize((320,569)),(i*325,0))
S.save('/tmp/elf/crops.jpg')
