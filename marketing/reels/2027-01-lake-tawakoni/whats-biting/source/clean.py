import cv2,numpy as np
v=cv2.VideoCapture('sh/wake.mp4'); F=[]; t=None; st=[]
while True:
    ok,f=v.read()
    if not ok: break
    if t is None: t=f[2690:2980,1205:1355].copy(); p=(1205,2690)
    x0,y0=max(0,p[0]-60),p[1]-90; r=f[y0:y0+290+180,x0:x0+150+120]; m=cv2.matchTemplate(r,t,cv2.TM_CCOEFF_NORMED); _,s,_,l=cv2.minMaxLoc(m); p=(x0+l[0],y0+l[1]); st.append(round(s,2))
    dx,dy=p[0]-1205,p[1]-2690; z=1+.05*len(st)/59
    def box(a,b,c,d,th,sat=None):
        R=f[b+dy:d+dy,a+dx:c+dx]; L=R.max(2).astype(int); mn=R.min(2).astype(int); M=(L>th)
        if sat: M&=((L-mn)<sat)
        M=cv2.dilate(M.astype(np.uint8)*255,np.ones((9,9),np.uint8)); f[b+dy:d+dy,a+dx:c+dx]=cv2.GaussianBlur(cv2.inpaint(R,M,7,cv2.INPAINT_TELEA),(0,0),1.2) if sat is None else cv2.inpaint(R,M,7,cv2.INPAINT_TELEA)
    box(1208,2692,1358,2850,62); box(1204,2890,1352,2985,62); box(947,2655,1062,2845,75,75)
    F.append(f)
print(min(st),len(F))
import subprocess
p=subprocess.Popen('ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s 2160x3840 -r 30 -i - -vf scale=out_color_matrix=bt709:out_range=tv,format=yuv420p -c:v libx264 -preset veryfast -crf 12 -colorspace bt709 -color_primaries bt709 -color_trc bt709 sh/wake2.mp4'.split(),stdin=subprocess.PIPE)
for f in F: p.stdin.write(f.tobytes())
p.stdin.close();p.wait()
cv2.imwrite('t/w.jpg',np.hstack([cv2.resize(F[i][2450:3550,900:1800],(450,550)) for i in(0,20,40,58)]))
