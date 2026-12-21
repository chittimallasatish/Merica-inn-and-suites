import json,rasterio,numpy as np,os,cv2
from rasterio.warp import reproject,Resampling,transform
from rasterio.transform import from_origin
from rasterio.windows import from_bounds
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif')
N=json.load(open('norm.json')); Tm,Ts=map(np.array,N['T']); Sm,Ss=map(np.array,N['SQB'])
url=json.load(open('picks.json'))['14SQB'][0][3]
LAT,LON=32.709,-96.008
def crop(half_deg,res_deg,f,name):
    W0,N0=LON-half_deg*1.19,LAT+half_deg; n=int(round(2*half_deg/res_deg))
    dst_t=from_origin(W0,N0,res_deg,res_deg); out=np.zeros((3,n,int(n*1.19)),np.uint8)
    with rasterio.open('/vsicurl/'+url) as s:
        xs,ys=transform('EPSG:4326',s.crs,[W0-0.05,LON+half_deg*1.19+0.05],[LAT-half_deg-0.05,N0+0.05])
        win=from_bounds(min(xs),min(ys),max(xs),max(ys),s.transform).round_offsets().round_lengths()
        h,w=int(win.height//f),int(win.width//f)
        a=s.read(window=win,out_shape=(3,h,w),resampling=Resampling.average)
        wt=s.window_transform(win); t=wt*wt.scale(win.width/w,win.height/h)
        for b in range(3): reproject(a[b],out[b],src_transform=t,src_crs=s.crs,dst_transform=dst_t,dst_crs='EPSG:4326',resampling=Resampling.cubic,src_nodata=0,dst_nodata=0)
    m=out.sum(0)>0; v=out.astype(np.float32)
    v=(v-Sm[:,None,None])/Ss[:,None,None]*Ts[:,None,None]+Tm[:,None,None]
    v[:,~m]=0; v=np.clip(v,0,255).astype(np.uint8)
    np.save(name,v); print(name,v.shape,'empty',(~m).mean(),'origin',W0,N0,res_deg)
    json.dump({'W0':W0,'N0':N0,'res':res_deg},open(name+'.json','w'))
crop(0.32,0.0004,4,'mid')     # ~70 km tall, ~40 m
crop(0.065,0.0001,1,'hi')     # ~14 km tall, ~10 m
M=np.load('mosaic.npy').transpose(1,2,0).copy(); hole=(M.sum(2)==0).astype(np.uint8)
M=cv2.inpaint(M,hole,9,cv2.INPAINT_TELEA); np.save('mosaic.npy',M.transpose(2,0,1)); print('inpainted')
from PIL import Image
Image.fromarray(np.load('hi.npy').transpose(1,2,0)).resize((700,600)).save('hi_prev.jpg')
