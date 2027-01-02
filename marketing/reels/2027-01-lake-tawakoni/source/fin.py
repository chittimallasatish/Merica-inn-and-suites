import subprocess,cv2,numpy as np
from spec import R
D='/tmp/r/final/';subprocess.run(['mkdir','-p',D])
T={'night':('Merica-Lake-One-Evening',4.5),'house':('Merica-Lake-House-Under-The-Lake',1.8),'sick':('Merica-Lake-Called-In-Sick',1.6),'bait':('Merica-Lake-Catch-Breakfast',1.2)}
for n,(f,c) in T.items():
    open(f'out/{n}.txt','w').write(''.join(f"file '{n}_{i}.mp4'\n" for i in range(4)))
    subprocess.run(f'ffmpeg -v error -y -f concat -i out/{n}.txt -i a/{n}-mix.wav -map 0:v -map 1:a -c:v copy -c:a aac -b:a 256k -shortest -movflags +faststart {D}{f}-4K.mp4',shell=True,check=True)
    subprocess.run(['ffmpeg','-v','error','-y','-ss',str(c),'-i',f'{D}{f}-4K.mp4','-frames:v','1','-vf','scale=1080:-1','-q:v','2',f'{D}{f}-Cover.jpg'])
    cut=R[n]['cut'];v=cv2.VideoCapture(f'{D}{f}-4K.mp4');want={};rows=[]
    for k in cut[1:]:
        for o in (-7,-5,-3,-1,1,3,5,7):want[int(round(k*30))+o]=None
    j=0
    while True:
        ok=v.grab()
        if not ok:break
        if j in want:want[j]=cv2.resize(v.retrieve()[1],(150,267),interpolation=cv2.INTER_AREA)
        j+=1
    print(n,j,cut[-1]*30)
    for k in cut[1:-1]:rows.append(np.hstack([want[int(round(k*30))+o] for o in (-7,-5,-3,-1,1,3,5,7)]))
    if len(rows)%2:rows.append(rows[0]*0)
    cv2.imwrite(f's/strip-{n}.jpg',np.vstack([np.hstack(rows[i:i+2]) for i in range(0,len(rows),2)]))
