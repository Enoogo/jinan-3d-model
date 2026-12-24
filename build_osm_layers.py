from __future__ import annotations
import importlib.util, json, math
from pathlib import Path
import numpy as np
import osmium
from shapely.geometry import LineString

ROOT=Path(__file__).resolve().parent
PBF=ROOT/'osm_cache'/'shandong-latest.osm.pbf'
OUT=ROOT/'fallback_model'/'output'
OUT.mkdir(parents=True,exist_ok=True)
LON0,LON1=116.15,117.80
LAT0,LAT1=35.80,37.35

# Reuse the project's coordinate and real-DEM sampler.
spec=importlib.util.spec_from_file_location('gen',ROOT/'fallback_model'/'generate_model.py')
gen=importlib.util.module_from_spec(spec); spec.loader.exec_module(gen)

def world_xy(lon,lat):
    return ((lon-(LON0+LON1)/2)*86.0,(lat-(LAT0+LAT1)/2)*111.0)

def write_ribbons(path, features, width_fn, zoff):
    verts=[]; faces=[]
    for coords, tags in features:
        if len(coords)<2: continue
        pts=[]
        for lon,lat in coords:
            x,y=world_xy(lon,lat)
            z=float(gen.terrain_height(np.array(lon),np.array(lat)))*0.018+zoff
            pts.append(np.array([x,y,z],dtype=np.float32))
        base=len(verts)+1; width=width_fn(tags)
        for i,p in enumerate(pts):
            prev=pts[max(0,i-1)]; nxt=pts[min(len(pts)-1,i+1)]
            t=nxt[:2]-prev[:2]; t/=max(1e-6,np.linalg.norm(t)); q=np.array([-t[1],t[0]],dtype=np.float32)
            verts.extend([[p[0]+q[0]*width,p[1]+q[1]*width,p[2]],[p[0]-q[0]*width,p[1]-q[1]*width,p[2]]])
        for i in range(len(pts)-1):
            a=base+i*2; faces.extend([(a,a+1,a+2),(a+1,a+3,a+2)])
    with path.open('w',encoding='utf-8') as f:
        f.write('# OSM-derived layer for Jinan v0.8\n')
        for v in verts: f.write('v %.6f %.6f %.6f\n'%tuple(v))
        for face in faces: f.write('f %d %d %d\n'%face)
    return len(verts),len(faces)

class Extractor(osmium.SimpleHandler):
    def __init__(self):
        super().__init__(); self.roads=[]; self.water=[]
    def way(self,w):
        tags={str(k):str(v) for k,v in w.tags}
        hw=tags.get('highway')
        ww=tags.get('waterway')
        natural=tags.get('natural')
        if hw not in {'motorway','trunk','primary','secondary','tertiary','unclassified','residential','living_street','service'} and ww not in {'river','stream','canal','drain'} and natural!='water': return
        coords=[]
        try:
            for n in w.nodes:
                if not n.location.valid(): continue
                lon=float(n.lon); lat=float(n.lat)
                coords.append((lon,lat))
        except Exception:
            return
        if len(coords)<2: return
        if max(x for x,y in coords)<LON0 or min(x for x,y in coords)>LON1 or max(y for x,y in coords)<LAT0 or min(y for x,y in coords)>LAT1: return
        # Simplify for browser speed while retaining the line shape.
        try:
            line=LineString(coords).simplify(0.00008 if ww or natural=='water' else 0.00012,preserve_topology=True)
            coords=[(float(x),float(y)) for x,y in line.coords]
        except Exception: pass
        if len(coords)<2: return
        if hw:
            self.roads.append((coords,tags))
        else:
            self.water.append((coords,tags))

ex=Extractor(); ex.apply_file(str(PBF),locations=True)
# Keep the most useful features and avoid huge service-road clutter.
priority={'motorway':0,'trunk':1,'primary':2,'secondary':3,'tertiary':4,'unclassified':5,'residential':6,'living_street':7,'service':8}
ex.roads.sort(key=lambda it:(priority.get(it[1].get('highway'),9),-len(it[0])))
ex.roads=ex.roads[:12000]
ex.water=ex.water[:4000]

def road_width(tags):
    return {'motorway':0.085,'trunk':0.075,'primary':0.065,'secondary':0.052,'tertiary':0.042,'unclassified':0.032,'residential':0.026,'living_street':0.022,'service':0.016}.get(tags.get('highway'),0.028)

def water_width(tags):
    return {'river':0.075,'canal':0.055,'stream':0.028,'drain':0.018}.get(tags.get('waterway'),0.04)

rv,rf=write_ribbons(OUT/'osm_roads.obj',ex.roads,road_width,0.20)
wv,wf=write_ribbons(OUT/'osm_waterways.obj',ex.water,water_width,0.24)

def gj(features,layer):
    fs=[]
    for coords,tags in features:
        fs.append({'type':'Feature','properties':{'layer':layer,**tags},'geometry':{'type':'LineString','coordinates':[[round(x,7),round(y,7)] for x,y in coords]}})
    return {'type':'FeatureCollection','features':fs}
(OUT/'osm_roads.geojson').write_text(json.dumps(gj(ex.roads,'road'),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
(OUT/'osm_waterways.geojson').write_text(json.dumps(gj(ex.water,'waterway'),ensure_ascii=False,separators=(',',':')),encoding='utf-8')
meta={'source':'OpenStreetMap via Geofabrik Shandong extract','bbox':[LON0,LAT0,LON1,LAT1],'roads_features':len(ex.roads),'water_features':len(ex.water),'road_obj_vertices':rv,'water_obj_vertices':wv,'note':'Original PBF is excluded from Git. GeoJSON and OBJ are clipped to the project bbox.'}
(OUT/'osm_layers_sources.json').write_text(json.dumps(meta,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(meta,ensure_ascii=False,indent=2))
