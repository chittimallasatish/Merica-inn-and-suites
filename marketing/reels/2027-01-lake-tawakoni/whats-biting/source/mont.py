import cv2,numpy as np,sys
from shots import S
rows=[]
for s in S:
    v=cv2.VideoCapture(f't/{s[0]}.mp4'); N=int(v.get(7)); r=[]
    for i in np.linspace(0,N-1,8 if s[0] in('net','road','lift','fish','man') else 4).astype(int): v.set(1,i); r.append(cv2.resize(v.read()[1],(118,210)))
    rows+=r
while len(rows)%16: rows.append(rows[0]*0)
cv2.imwrite('t/m.jpg',np.vstack([np.hstack(rows[i:i+16]) for i in range(0,len(rows),16)]))
