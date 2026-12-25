import glob,numpy as np
from PIL import Image
from scipy import ndimage as nd
d='/tmp/claude-tool-results/5cd058f0-db82-5a32-8605-d21def3bc98b/mcp-claude-in-chrome-blob-'
def load(a,b,W=862,H=1150,off=352):
    A,B=[Image.open(glob.glob(d+p+'*')[0]).convert('RGB') for p in (a,b)]
    M=Image.new('RGB',(W,H)); M.paste(A.crop((0,0,W,min(780,H))),(0,0)); M.paste(B.crop((0,780-off,W,H-off)),(0,780)); return M
def key(M,out,white=True,lo=.22,hi=.55,fill=None):
    f=np.asarray(M).astype(np.float32); r,g,bl=f[...,0].copy(),f[...,1].copy(),f[...,2].copy()
    mx=np.maximum(r,g); q=(bl-mx)/np.maximum(bl,30)
    al=1-np.clip((q-lo)/(hi-lo),0,1)
    # shadow on the backdrop: dark but still strongly blue
    lab,n=nd.label(al>.5); sz=nd.sum(al>.5,lab,range(1,n+1)); keep=np.isin(lab,1+np.where(sz>max(400,sz.max()*.004))[0])
    al*=nd.binary_dilation(keep,iterations=3)
    al=nd.gaussian_filter(al,.6); al=np.clip((al-.18)/.74,0,1)
    f[...,2]=np.minimum(bl,mx*1.02+2)
    ed=nd.minimum_filter(al,9)<.95; f[...,2]=np.where(ed,np.minimum(f[...,2],(r+g)/2*.97),f[...,2])
    if white:
        br=ed&(mx>120)&(np.abs(r-g)<30)&~((g-r>8)&(mx<140)); f[...,1]=np.where(br,np.minimum(g,r*.985),g); f[...,2]=np.where(br,np.minimum(f[...,2],f[...,1]*.98),f[...,2])
    im=Image.fromarray(np.dstack([f,al*255]).clip(0,255).astype(np.uint8))
    bb=Image.fromarray((al>.1).astype(np.uint8)).getbbox(); im=im.crop(bb); im.save(out); print(out,im.size); return im
