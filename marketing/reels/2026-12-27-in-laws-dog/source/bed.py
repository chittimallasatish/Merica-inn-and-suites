import cv2,numpy as np
P='/mnt/project-files/marketing/photos/2026-pro/Merica-King-Room-Pro.png'
def room():
    return cv2.imread(P)
# dog frame (1080x1920) -> room photo pixels
SX,SY,ROT=.50,.44,-16
def place(room,dog,cx=1085,cy=985):
    M=cv2.getRotationMatrix2D((0,0),ROT,1)[:,:2]@np.diag([SX,SY]);c=M@np.float64([560,1000]);A=np.hstack([M,[[cx-c[0]],[cy-c[1]]]])
    h,w=room.shape[:2]
    a=dog[...,3:].astype(np.float32)/255;pm=np.dstack([dog[...,:3]*a,a])
    d=cv2.warpAffine(pm,A,(w,h),flags=cv2.INTER_AREA)
    al=d[...,3];r=room.astype(np.float32)
    # weight on the bed: tight contact shadow + wide soft one
    sh=cv2.GaussianBlur(np.roll(al,(9,5),(0,1)),(0,0),9)*.42;q=cv2.resize(cv2.GaussianBlur(cv2.resize(np.roll(al,(26,18),(0,1)),None,fx=.25,fy=.25),(0,0),11),(w,h))*.30
    k=(1-np.maximum(sh,q))[...,None];r=r*k+np.float32([30,38,48])*(1-k)*.5
    g=d[...,:3]*np.float32([1.02,1.03,1.06])*1.05
    return (r*(1-al[...,None])+g).clip(0,255).astype(np.uint8)
if __name__=='__main__':
    D=np.load('clips/dog.npy',mmap_mode='r');R=room();o=place(R,np.array(D[20]))
    cv2.imwrite('s/bed.jpg',cv2.resize(o[:,560:1490],(720,1280),interpolation=cv2.INTER_AREA))
