"""Generate a compact, self-contained stylized 3-D model of Jinan + Mount Tai.
No network or heavyweight GIS package is required. The output is an OBJ terrain and
landmark mesh plus a JSON manifest. It is intended as a fallback when source DEM/imagery
cannot be downloaded in the current environment.
"""
from __future__ import annotations
import json, math, os
from pathlib import Path
import numpy as np

OUT = Path(__file__).resolve().parent / "output"
OUT.mkdir(parents=True, exist_ok=True)

# Bounding box covers Jinan municipality, Changqing district, and Mount Tai/Tai'an.
LON0, LON1 = 116.15, 117.80
LAT0, LAT1 = 35.80, 37.35
NX = NY = 220


def gauss(lon, lat, cx, cy, sx, sy, amp):
    return amp * np.exp(-(((lon-cx)/sx)**2 + ((lat-cy)/sy)**2) * 0.5)


def terrain_height(lon, lat):
    # Smooth regional relief in metres. Peaks are placed at Mount Tai and southern Jinan.
    h = 24.0 + 10.0 * (lat - LAT0) / (LAT1-LAT0)
    h += gauss(lon, lat, 117.105, 36.255, 0.085, 0.075, 1240.0)  # Taishan massif
    h += gauss(lon, lat, 117.06, 36.39, 0.16, 0.12, 230.0)
    h += gauss(lon, lat, 116.80, 36.48, 0.22, 0.14, 165.0)     # Changqing hills
    h += gauss(lon, lat, 116.97, 36.63, 0.10, 0.10, 90.0)      # Qianfo Hill area
    # Northward lowlands and broad ridge texture.
    h += 18.0 * np.sin((lon-116.35)*9.0 + 0.3*np.sin(lat*3.0))
    h += 11.0 * np.sin((lat-35.92)*13.0) * np.cos((lon-116.35)*5.0)
    return np.maximum(h, 5.0)


def write_obj(path: Path, vertices, faces, materials=None):
    with path.open("w", encoding="utf-8") as f:
        f.write("# Jinan + Mount Tai lightweight model\n")
        for v in vertices:
            f.write("v %.6f %.6f %.6f\n" % tuple(v))
        if materials:
            for name, _ in materials:
                f.write("usemtl %s\n" % name)
        for face in faces:
            f.write("f %d %d %d\n" % tuple(face))


def write_terrain():
    lons = np.linspace(LON0, LON1, NX)
    lats = np.linspace(LAT0, LAT1, NY)
    lon, lat = np.meshgrid(lons, lats)
    elev = terrain_height(lon, lat)
    # A scenic vertical scale, with an origin at the geographic centre.
    x = (lon - (LON0+LON1)/2.0) * 86.0
    y = (lat - (LAT0+LAT1)/2.0) * 111.0
    z = elev * 0.018
    verts = np.column_stack([x.ravel(), y.ravel(), z.ravel()])
    faces = []
    for j in range(NY-1):
        for i in range(NX-1):
            a = j*NX+i+1; b = a+1; c = a+NX; d = c+1
            faces.append((a,b,d)); faces.append((a,d,c))
    out = OUT / "jinan_taishan_terrain.obj"
    write_obj(out, verts, faces)
    return out, float(elev.min()), float(elev.max())


def add_box(vertices, faces, x, y, z, sx, sy, sz):
    i = len(vertices)+1
    vertices.extend([(x-sx/2,y-sy/2,z), (x+sx/2,y-sy/2,z),
                     (x+sx/2,y+sy/2,z), (x-sx/2,y+sy/2,z),
                     (x-sx/2,y-sy/2,z+sz), (x+sx/2,y-sy/2,z+sz),
                     (x+sx/2,y+sy/2,z+sz), (x-sx/2,y+sy/2,z+sz)])
    faces.extend([(i,i+1,i+2),(i,i+2,i+3),(i+4,i+6,i+5),(i+4,i+7,i+6),
                  (i,i+4,i+5),(i,i+5,i+1),(i+1,i+5,i+6),(i+1,i+6,i+2),
                  (i+2,i+6,i+7),(i+2,i+7,i+3),(i+3,i+7,i+4),(i+3,i+4,i)])


def geo(lon, lat, z=0.0):
    return ((lon - (LON0+LON1)/2.0) * 86.0,
            (lat - (LAT0+LAT1)/2.0) * 111.0,
            z)


def write_landmarks():
    v, f = [], []
    def building(lon, lat, sx, sy, h, name):
        x,y,_ = geo(lon, lat)
        ground = float(terrain_height(np.array(lon), np.array(lat))) * 0.018
        add_box(v, f, x, y, ground, sx, sy, h)
    # A low-resolution urban fabric around Jinan, Changqing and Tai'an.
    rng = np.random.default_rng(20261223)
    clusters = [(117.00,36.66,22,24,0.040,0.030),
                (116.75,36.55,11,12,0.028,0.022),
                (117.10,36.20,12,14,0.028,0.021)]
    for cx,cy,nx,ny,dx,dy in clusters:
        for iy in range(ny):
            for ix in range(nx):
                lon = cx + (ix-(nx-1)/2)*dx + rng.normal(0,dx*0.10)
                lat = cy + (iy-(ny-1)/2)*dy + rng.normal(0,dy*0.10)
                sx = rng.uniform(0.7, 1.8); sy = rng.uniform(0.7, 1.8)
                h = rng.uniform(0.5, 5.8)
                building(lon,lat,sx,sy,h,"block")
    # Landmark towers and a stylized Taishan summit.
    for lon,lat,sx,sy,h in [(117.121,36.671,3.8,3.8,12.0), # central high-rise
                            (117.024,36.666,2.8,2.8,8.0),  # Baotu Spring vicinity
                            (116.743,36.554,3.2,3.2,8.5)]:
        building(lon,lat,sx,sy,h,"landmark")
    # Cone-like Taishan peak.
    x,y,_ = geo(117.105,36.255)
    ground = float(terrain_height(np.array(117.105), np.array(36.255))) * 0.018
    base, apex = len(v)+1, len(v)+5
    r = 9.0
    v.extend([(x-r,y-r,ground),(x+r,y-r,ground),(x+r,y+r,ground),(x-r,y+r,ground),
              (x,y,ground+18.0)])
    f.extend([(base,base+1,base+4),(base+1,base+2,base+4),
              (base+2,base+3,base+4),(base+3,base,base+4),
              (base,base+3,base+2),(base,base+2,base+1)])
    out = OUT / "jinan_taishan_landmarks.obj"
    write_obj(out,v,f)
    return out, len(v), len(f)



def write_daming_lake():
    """Create a stylised lake surface using the official planning footprint scale.

    The official 2023–2035 plan lists a planning area of 103.74 ha and a lake
    surface of about 55.84 ha. The polygon is an intentionally low-poly outline
    placed at the published city-centre location for the v0.2 landmark pass.
    """
    cx, cy = 117.019, 36.672
    ring = []
    for i in range(28):
        a = 2.0 * math.pi * i / 28.0
        # Irregular shoreline, with a gently pointed east and west end.
        rr = 1.0 + 0.08 * math.sin(3*a + 0.4) + 0.045 * math.sin(7*a)
        lon = cx + 0.0082 * rr * math.cos(a)
        lat = cy + 0.0057 * rr * math.sin(a)
        ring.append((lon, lat))
    base_z = float(terrain_height(np.array(cx), np.array(cy))) * 0.018 + 1.0
    gx, gy, _ = geo(cx, cy)
    vertices = [[gx, gy, base_z]]
    for lon, lat in ring:
        gx, gy, _ = geo(lon, lat)
        vertices.append([gx, gy, base_z + 0.01])
    faces = []
    for i in range(28):
        a = 1 + i; b = 1 + ((i+1) % 28)
        faces.append((1, a, b))
    out = OUT / "daming_lake.obj"
    write_obj(out, vertices, faces)
    return out, len(vertices), len(faces)


def write_daming_landmarks():
    """Create recognisable low-poly landmarks around Daming Lake."""
    v, f = [], []
    def building(lon, lat, sx, sy, h):
        x, y, _ = geo(lon, lat)
        ground = float(terrain_height(np.array(lon), np.array(lat))) * 0.018 + 0.14
        add_box(v, f, x, y, ground, sx, sy, h)
        return ground
    # Chaoran Tower, east side of the lake. The official plan describes a
    # seven-storey, 51.70 m tower. The preview uses a readable vertical scale.
    g = building(117.024, 36.668, 3.2, 2.8, 8.2)
    x, y, _ = geo(117.024, 36.668)
    add_box(v, f, x, y, g+8.2, 3.8, 3.2, 0.42)
    add_box(v, f, x, y, g+8.62, 2.4, 2.2, 1.0)
    add_box(v, f, x, y, g+9.62, 1.25, 1.25, 1.1)
    add_box(v, f, x, y, g+10.72, 0.45, 0.45, 1.2)
    # Lixia Pavilion on the central island.
    g = building(117.017, 36.675, 1.25, 1.05, 1.45)
    x, y, _ = geo(117.017, 36.675)
    add_box(v, f, x, y, g+1.45, 1.65, 1.45, 0.18)
    add_box(v, f, x, y, g+1.63, 0.36, 0.36, 0.65)
    # Tiegong Temple west/south and Beiji Pavilion on the north side.
    g = building(117.011, 36.666, 2.5, 1.5, 1.15)
    x, y, _ = geo(117.011, 36.666); add_box(v, f, x, y, g+1.15, 2.9, 1.8, 0.18)
    g = building(117.019, 36.682, 1.75, 1.45, 1.55)
    x, y, _ = geo(117.019, 36.682); add_box(v, f, x, y, g+1.55, 2.2, 1.8, 0.2)
    out = OUT / "daming_landmarks.obj"
    write_obj(out, v, f)
    return out, len(v), len(f)

def main():
    terrain, emin, emax = write_terrain()
    landmarks, nv, nf = write_landmarks()
    lake, lake_nv, lake_nf = write_daming_lake()
    lake_landmarks, lake_lnv, lake_lnf = write_daming_landmarks()
    manifest = {
        "title": "济南全域 · 长清区 · 泰山 · 大明湖 轻量三维模型",
        "version": "0.2.0",
        "coverage": {"bbox": [LON0, LAT0, LON1, LAT1], "regions": ["Jinan", "Changqing", "Mount Tai / Tai'an"]},
        "terrain": {"file": terrain.name, "grid": [NX, NY], "elevation_m": [round(emin,1), round(emax,1)], "vertical_scale": 0.018},
        "landmarks": {"file": landmarks.name, "vertices": nv, "triangles": nf//1},
        "daming_lake": {"water_file": lake.name, "landmark_file": lake_landmarks.name, "water_vertices": lake_nv, "landmark_vertices": lake_lnv, "reference_lake_area_ha": 55.84, "reference_planning_area_ha": 103.74, "sites": ["Chaoran Tower", "Lixia Pavilion", "Tiegong Temple", "Beiji Pavilion"], "source": "Jinan Daming Lake Scenic Area official page and 2023–2035 planning document"},
        "source": "Procedural fallback terrain and landmark geometry based on named geographic extents and public planning facts; replace with licensed DEM/imagery when available.",
        "storage_note": "OBJ outputs are intentionally low-resolution and remain far below 10 GB."
    }
    (OUT/"scene_manifest.json").write_text(json.dumps(manifest,ensure_ascii=False,indent=2),encoding="utf-8")
    print(json.dumps(manifest,ensure_ascii=False,indent=2))

if __name__ == '__main__':
    main()




