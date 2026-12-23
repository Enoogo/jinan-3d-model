from __future__ import annotations
import gzip, json, math
from pathlib import Path
import numpy as np
from PIL import Image

ROOT=Path(__file__).resolve().parent
CACHE=ROOT/'dem_cache'
OUT=ROOT/'fallback_model'/'output'
OUT.mkdir(parents=True,exist_ok=True)
LON0,LON1=116.15,117.80
LAT0,LAT1=35.80,37.35
NX=NY=220

def load_tile(name):
    path=CACHE/f'{name}.hgt.gz'
    with gzip.open(path,'rb') as f: raw=f.read()
    arr=np.frombuffer(raw,dtype='>i2').reshape((3601,3601)).astype(np.float32)
    return arr

tiles={}
for lat in range(35,38):
    for lon in range(116,118):
        name=f'N{lat:02d}E{lon:03d}'
        tiles[(lat,lon)]=load_tile(name)

lons=np.linspace(LON0,LON1,NX)
lats=np.linspace(LAT0,LAT1,NY)
glon,glat=np.meshgrid(lons,lats)
out=np.full((NY,NX),np.nan,dtype=np.float32)
for (ilat,ilon),tile in tiles.items():
    mask=(np.floor(glat).astype(int)==ilat)&(np.floor(glon).astype(int)==ilon)
    row=np.rint((ilat+1-glat)*3600).astype(int)
    col=np.rint((glon-ilon)*3600).astype(int)
    row=np.clip(row,0,3600); col=np.clip(col,0,3600)
    out[mask]=tile[row[mask],col[mask]]
# SRTM voids are -32768. Fill any voids with the local median.
valid=out>-1000
median=float(np.median(out[valid]))
out[~valid]=median
# Gentle smoothing removes single-pixel void-edge noise while preserving relief.
try:
    from scipy.ndimage import gaussian_filter
    smooth=gaussian_filter(out, sigma=0.65)
    out=0.82*out+0.18*smooth
except Exception:
    pass
np.save(OUT/'real_dem_grid.npy',out.astype(np.float32))
# Small preview heightmap for inspection.
lo,hi=float(out.min()),float(out.max())
img=np.uint8(np.clip((out-lo)/(hi-lo)*255,0,255))
Image.fromarray(img,'L').save(OUT/'real_dem_heightmap.png')
meta={'source':'AWS Terrain Tiles / SRTM 1 Arc-Second Global','tiles':list(f'{k[0]:02d}N {k[1]:03d}E' for k in tiles),'bbox_wgs84':[LON0,LAT0,LON1,LAT1],'grid':[NX,NY],'elevation_m':[round(lo,1),round(hi,1)],'note':'Downloaded for local build, then downsampled to the project grid.'}
(OUT/'real_dem_sources.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(meta,ensure_ascii=False,indent=2))
