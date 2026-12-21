import cv2, numpy as np, time
sr=cv2.dnn_superres.DnnSuperResImpl_create(); sr.readModel('EDSR_x4.pb'); sr.setModel('edsr',4)
im=cv2.imread('gold-src.png'); H,W=im.shape[:2]; T=200; P=12
out=np.zeros((H*4,W*4,3),np.uint8); t=time.time()
for y in range(0,H,T):
  for x in range(0,W,T):
    y0,x0=max(0,y-P),max(0,x-P); y1,x1=min(H,y+T+P),min(W,x+T+P)
    r=sr.upsample(im[y0:y1,x0:x1])
    ty,tx=(y-y0)*4,(x-x0)*4; h,w=(min(H,y+T)-y)*4,(min(W,x+T)-x)*4
    out[y*4:y*4+h,x*4:x*4+w]=r[ty:ty+h,tx:tx+w]
  print(y,time.time()-t,flush=True)
cv2.imwrite('gold-x4.png',out)
