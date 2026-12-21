import json,rasterio,numpy as np,concurrent.futures as cf,os
from rasterio.warp import reproject,Resampling
from rasterio.transform import from_origin
os.environ.update(GDAL_DISABLE_READDIR_ON_OPEN='EMPTY_DIR',CPL_VSIL_CURL_ALLOWED_EXTENSIONS='.tif')
picks={k:v for k,v in json.load(open('picks.json')).items() if v}
W0,N0,RES=-98.5,34.7,0.002; Wd,Hd=2500,2000
dst_t=from_origin(W0,N0,RES,RES)
def get(job):
    k,r,url=job
    with rasterio.open('/vsicurl/'+url) as s:
        f=16; h,w=s.height//f,s.width//f
        a=s.read(out_shape=(3,h,w),resampling=Resampling.average)
        t=s.transform*s.transform.scale(s.width/w,s.height/h)
        out=np.zeros((3,Hd,Wd),np.uint8)
        for b in range(3): reproject(a[b],out[b],src_transform=t,src_crs=s.crs,dst_transform=dst_t,dst_crs='EPSG:4326',resampling=Resampling.bilinear,src_nodata=0,dst_nodata=0)
    return (k,r),out
jobs=[(k,r,v[r][3]) for k,v in picks.items() for r in range(len(v))]
with cf.ThreadPoolExecutor(10) as ex: res=dict(ex.map(get,jobs))
stats={}
for key,o in res.items():
    m=o.sum(0)>0
    if m.sum()<1000: continue
    v=o[:,m].astype(np.float32); stats[key]=(v.mean(1),v.std(1))
T_mean=np.median([s[0] for s in stats.values()],0); T_std=np.median([s[1] for s in stats.values()],0)
print('target',T_mean,T_std)
M=np.zeros((3,Hd,Wd),np.float32); filled=np.zeros((Hd,Wd),bool)
for r in range(3):
  for k in picks:
    key=(k,r)
    if key not in stats: continue
    o=res[key]; m=(o.sum(0)>0)&~filled
    mu,sd=stats[key]; M[:,m]=o[:,m]; filled|=m
print('holes',(~filled).mean())
pass #json.dump({'T':[T_mean.tolist(),T_std.tolist()],'SQB':[x.tolist() for x in stats[('14SQB',0)]]},open('norm.json','w'))
M=np.clip(M,0,255).astype(np.uint8); np.save('mosaic_raw.npy',M)
from PIL import Image; Image.fromarray(M.transpose(1,2,0)).resize((1250,1000)).save('mosaic_prev.jpg',quality=85)
