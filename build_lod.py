from pathlib import Path
import importlib.util, numpy as np
ROOT=Path(__file__).resolve().parent; OUT=ROOT/'fallback_model'/'output'
spec=importlib.util.spec_from_file_location('gen',ROOT/'fallback_model'/'generate_model.py'); gen=importlib.util.module_from_spec(spec); spec.loader.exec_module(gen)

def write_lod(path,n):
    lons=np.linspace(gen.LON0,gen.LON1,n); lats=np.linspace(gen.LAT0,gen.LAT1,n); lon,lat=np.meshgrid(lons,lats)
    elev=gen.terrain_height(lon,lat); x=(lon-(gen.LON0+gen.LON1)/2)*86.0; y=(lat-(gen.LAT0+gen.LAT1)/2)*111.0; z=elev*0.018
    verts=np.column_stack([x.ravel(),y.ravel(),z.ravel()]); faces=[]
    for j in range(n-1):
        for i in range(n-1):
            a=j*n+i+1; b=a+1; c=a+n; d=c+1; faces.extend([(a,b,d),(a,d,c)])
    with path.open('w',encoding='utf-8') as f:
        f.write('# LOD terrain mesh generated from real DEM\n')
        for v in verts: f.write('v %.6f %.6f %.6f\n'%tuple(v))
        for face in faces: f.write('f %d %d %d\n'%face)
    return len(verts),len(faces)
for n in (110,55):
    print(n,write_lod(OUT/f'terrain_lod_{n}.obj',n))
