import mgrs,numpy as np
m=mgrs.MGRS();ids=set()
for lat in np.arange(25.6,36.9,0.3):
  for lon in np.arange(-106.9,-93.1,0.3): ids.add(m.toMGRS(lat,lon,MGRSPrecision=0))
print(','.join(sorted(ids)))
