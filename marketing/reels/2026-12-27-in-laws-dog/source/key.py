# blue-screen key for the sleeping dog; writes BGRA frames
import cv2,numpy as np,sys
from scipy import ndimage as nd
cap=cv2.VideoCapture('clips/5.mp4');fr=[]
while True:
    ok,f=cap.read()
    if not ok:break
    fr.append(f)
def key(f):
    g=f.astype(np.float32);b,gr,r=g[...,0],g[...,1],g[...,2]
    q=np.minimum(b-r,(b-gr)*2.6)/np.maximum(b,30)                 # backdrop is cyan-blue: red is far below blue
    a=1-np.clip((q-.12)/(.50-.12),0,1)
    m=a>.5;lab,n=nd.label(m);sz=nd.sum(m,lab,range(1,n+1));k=nd.binary_dilation(lab==1+int(np.argmax(sz)),iterations=5)
    a=a*k;core=nd.binary_erosion(nd.binary_fill_holes(a>.9),iterations=3);a=np.maximum(a,core)
    a=np.clip((cv2.GaussianBlur(a,(0,0),.8)-.12)/.8,0,1)
    lim=np.maximum(r,1)
    edge=cv2.GaussianBlur((a<.98).astype(np.float32),(0,0),6)>.02
    b2=np.where(edge,np.minimum(b,r*.86+4),np.minimum(b,np.maximum(r,gr)*1.02));gr2=np.where(edge&(gr>r*.93),r*.93,gr)
    o=np.dstack([b2,gr2,r])
    M=np.zeros(a.shape,np.float32);cv2.ellipse(M,(443,590),(44,56),0,0,360,1,-1);M=cv2.GaussianBlur(M,(0,0),11)[...,None]
    o=o*(1-M)+np.roll(o,(12,-104),(0,1))*M          # plain belly fur
    return np.dstack([o,a*255]).clip(0,255).astype(np.uint8)
if __name__=='__main__':
    print(len(fr))
    from multiprocessing import Pool
    o=Pool(4).map(key,fr[:130])
    np.save('clips/dog.npy',np.stack(o))
    ys,xs=np.where(np.stack([x[...,3] for x in o[::12]]).max(0)>20);print(xs.min(),xs.max(),ys.min(),ys.max())
    f=o[40].astype(np.float32);A=f[...,3:]/255;cv2.imwrite('s/key.jpg',cv2.resize((f[...,:3]*A+np.float32([200,235,235])*(1-A)).astype(np.uint8),None,fx=.45,fy=.45,interpolation=cv2.INTER_AREA))
