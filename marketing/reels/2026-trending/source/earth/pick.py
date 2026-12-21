import json,re,urllib.request,concurrent.futures as cf,sys
B="https://sentinel-cogs.s3.us-west-2.amazonaws.com/"
tiles=sys.argv[1].split(',')
def ls(prefix):
    x=urllib.request.urlopen(B+f"?list-type=2&prefix={prefix}&delimiter=/",timeout=30).read().decode()
    return re.findall(r"<Prefix>([^<]*)</Prefix>",x)[1:]
def best(t):
    z,b,sq=t[:2],t[2],t[3:]
    items=[]
    for ym in ["2025/10","2025/11","2025/12","2026/10","2026/11"]:
        try: items+=ls(f"sentinel-s2-l2a-cogs/{z}/{b}/{sq}/{ym}/")
        except Exception as e: pass
    out=[]
    for p in items:
        i=p.rstrip('/').split('/')[-1]
        try:
            j=json.load(urllib.request.urlopen(B+p+i+".json",timeout=30))
            pr=j['properties'];out.append((pr.get('eo:cloud_cover',100),-pr.get('s2:data_coverage',pr.get('sentinel:data_coverage',0)) if False else 0,i,B+p+"TCI.tif",pr.get('s2:nodata_pixel_percentage',pr.get('sentinel:data_coverage',0))))
        except Exception as e: pass
    if not out: return t,None
    # prefer low cloud and low nodata
    out.sort(key=lambda r:(r[0]+ (r[4] if isinstance(r[4],(int,float)) and r[4]<=100 else 0)*0.5))
    return t,out[:3]
with cf.ThreadPoolExecutor(16) as ex:
    res=dict(ex.map(best,tiles))
json.dump(res,open('picks.json','w'),indent=1)
for t,r in res.items(): print(t,r and (round(r[0],2),r[2],r[4]))
