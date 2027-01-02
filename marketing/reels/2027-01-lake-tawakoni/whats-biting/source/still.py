import subprocess,sys
from shots import *
from concurrent.futures import ThreadPoolExecutor as T
from PIL import Image
def one(s):
    n,f,ss,seg,cr,h,_,z=s; mid=ss+seg[0][0]*seg[0][1]*.5
    if n=='net': mid=10.3
    m='bt2020' if h else 'bt709'
    c=f"crop=608:1080:x=(iw-608)*{(cr[0]+cr[1])/2}:y=0," if cr else ''
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(mid),'-i',O+f,'-frames:v','1','-vf',f"{c}scale=540:960:in_color_matrix={m},format=gbrp16le,lut3d=lut/{n}.cube:interp=tetrahedral,format=rgb24",f't/{n}.png'],check=True)
with T(4) as p: list(p.map(one,S))
im=Image.new('RGB',(8*250,2*446))
for i,s in enumerate(S): im.paste(Image.open(f't/{s[0]}.png').resize((248,441)),(i%8*250,i//8*446))
im.save('t/sheet.jpg',quality=92)
