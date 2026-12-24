from __future__ import annotations
import importlib.util, json, math
from pathlib import Path
import numpy as np
import osmium
from shapely.geometry import Polygon

ROOT=Path(__file__).resolve().parent; PBF=ROOT/'osm_cache'/'shandong-latest.osm.pbf'; OUT=ROOT/'fallback_model'/'output'; OUT.mkdir(parents=True,exist_ok=True)
LON0,LON1=116.15,117.80; LAT0,LAT1=35.80,37.35
spec=importlib.util.spec_from_file_location('gen',ROOT/'fallback_model'/'generate_model.py'); gen=importlib.util.module_from_spec(spec); spec.loader.exec_module(gen)
def world_xy(lon,lat): return ((lon-(LON0+LON1)/2)*86.0,(lat-(LAT0+LAT1)/2)*111.0)
class BuildingHandler(osmium.SimpleHandler):
    def __init__(self): super().__init__(); self.items=[]
    def way(self,w):
        tags={str(k):str(v) for k,v in w.tags}; b=tags.get('building') or tags.get('building:part')
        if not b or b in {'no','roof'}: return
        coords=[]
        try:
            for n in w.nodes:
                if n.location.valid(): coords.append((float(n.lon),float(n.lat)))
        except Exception: return
        if len(coords)<4: return
        if coords[0]!=coords[-1]: coords.append(coords[0])
        if max(x for x,y in coords)<LON0 or min(x for x,y in coords)>LON1 or max(y for x,y in coords)<LAT0 or min(y for x,y in coords)>LAT1: return
        try:
            poly=Polygon(coords)
            if not poly.is_valid: poly=poly.buffer(0)
            if poly.is_empty or poly.area<0.00000035: return
            poly=poly.simplify(0.000012,preserve_topology=True)
            coords=list(poly.exterior.coords)
        except Exception: return
        cx,cy=poly.centroid.x,poly.centroid.y
        levels=tags.get('building:levels') or tags.get('levels')
        try: levels=float(str(levels).replace(',','.'))
        except Exception: levels=2.5
        height=tags.get('height')
        try: height=float(str(height).replace('m','').replace(',','.'))
        except Exception: height=max(2.8,levels*3.1)
        typ=b
        self.items.append((coords,cx,cy,height,typ))

h=BuildingHandler(); h.apply_file(str(PBF),locations=True)
# Keep the densest and most useful first 60000 buildings by footprint area.
h.items.sort(key=lambda x: abs(Polygon(x[0]).area), reverse=True)
h.items=h.items[:60000]
verts=[]; faces=[]; counts={}
for coords,cx,cy,height,typ in h.items:
    x0,y0=world_xy(cx,cy); ground=float(gen.terrain_height(np.array(cx),np.array(cy)))*0.018+0.06
    hworld=max(0.08,min(2.6,height*0.018*2.0))
    ring=[]
    for lon,lat in coords:
        x,y=world_xy(lon,lat); ring.append((x,y))
    base=len(verts)+1; n=len(ring)
    for x,y in ring: verts.append((x,y,ground))
    for x,y in ring: verts.append((x,y,ground+hworld))
    # top and sides. bottom is omitted for speed.
    for i in range(1,n-1): faces.append((base+n,base+n+i,base+n+i+1))
    for i in range(n-1): faces.append((base+i,base+i+1,base+n+i+1)); faces.append((base+i,base+n+i+1,base+n+i))
    counts[typ]=counts.get(typ,0)+1
with (OUT/'osm_buildings.obj').open('w',encoding='utf-8') as f:
    f.write('# OSM building footprints extruded on terrain for Jinan v0.8\n')
    for v in verts: f.write('v %.6f %.6f %.6f\n'%v)
    for face in faces: f.write('f %d %d %d\n'%face)
meta={'source':'OpenStreetMap via Geofabrik Shandong extract','bbox':[LON0,LAT0,LON1,LAT1],'buildings':len(h.items),'vertices':len(verts),'faces':len(faces),'types':counts,'height_rule':'OSM height/building:levels, 2x visual vertical exaggeration, clamped 0.08–2.6 world units'}
(OUT/'osm_buildings_sources.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(meta,ensure_ascii=False,indent=2))


