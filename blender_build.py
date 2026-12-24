import bpy
import math
from mathutils import Vector
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "blender_output"
OUT.mkdir(exist_ok=True)
terrain_path = ROOT / "fallback_model" / "output" / "jinan_taishan_terrain.obj"
landmark_path = ROOT / "fallback_model" / "output" / "jinan_taishan_landmarks.obj"

# Clean the default scene.
bpy.ops.object.select_all(action='SELECT')
bpy.ops.object.delete(use_global=False)
for datablocks in (bpy.data.meshes, bpy.data.curves, bpy.data.materials, bpy.data.cameras, bpy.data.lights):
    pass

# Collections keep the edit-ready file organized.
terrain_coll = bpy.data.collections.new("01_Terrain")
landmark_coll = bpy.data.collections.new("02_City_and_Landmarks")
lake_coll = bpy.data.collections.new("02b_Daming_Lake")
label_coll = bpy.data.collections.new("03_Labels")
context_coll = bpy.data.collections.new("04_Context_Layers")
city_coll = bpy.data.collections.new("02c_OSM_Buildings")
lod_coll = bpy.data.collections.new("05_Terrain_LOD")
bpy.context.scene.collection.children.link(terrain_coll)
bpy.context.scene.collection.children.link(landmark_coll)
bpy.context.scene.collection.children.link(lake_coll)
bpy.context.scene.collection.children.link(label_coll)
bpy.context.scene.collection.children.link(context_coll)
bpy.context.scene.collection.children.link(city_coll)
bpy.context.scene.collection.children.link(lod_coll)

def move_to_collection(obj, coll):
    for c in list(obj.users_collection): c.objects.unlink(obj)
    coll.objects.link(obj)

def terrain_material():
    m = bpy.data.materials.new("Terrain · elevation ramp")
    m.use_nodes = True
    n = m.node_tree.nodes; l = m.node_tree.links
    n.clear()
    out = n.new("ShaderNodeOutputMaterial")
    bsdf = n.new("ShaderNodeBsdfPrincipled")
    bsdf.inputs["Roughness"].default_value = 0.92
    bsdf.inputs["Specular IOR Level"].default_value = 0.18
    bsdf.inputs["Emission Color"].default_value = (0.03, 0.06, 0.04, 1)
    bsdf.inputs["Emission Strength"].default_value = 0.45
    tex = n.new("ShaderNodeTexCoord")
    sep = n.new("ShaderNodeSeparateXYZ")
    ramp = n.new("ShaderNodeValToRGB")
    ramp.color_ramp.elements.remove(ramp.color_ramp.elements[1])
    e0 = ramp.color_ramp.elements[0]; e0.position = 0.02; e0.color = (0.07, 0.20, 0.12, 1)
    e1 = ramp.color_ramp.elements.new(0.30); e1.color = (0.22, 0.48, 0.23, 1)
    e2 = ramp.color_ramp.elements.new(0.62); e2.color = (0.70, 0.55, 0.23, 1)
    e3 = ramp.color_ramp.elements.new(0.86); e3.color = (0.48, 0.42, 0.34, 1)
    e4 = ramp.color_ramp.elements.new(1.0); e4.color = (0.78, 0.74, 0.66, 1)
    # Generated z is mapped to the vertical relief of the imported OBJ.
    l.new(tex.outputs["Generated"], sep.inputs[0]); l.new(sep.outputs["Z"], ramp.inputs[0]); l.new(ramp.outputs[0], bsdf.inputs["Base Color"]); l.new(bsdf.outputs[0], out.inputs["Surface"])
    return m

def water_material():
    m = bpy.data.materials.new("Daming Lake · water")
    m.diffuse_color = (0.04, 0.38, 0.70, 0.82)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.025, 0.32, 0.68, 1)
    bsdf.inputs["Roughness"].default_value = 0.18
    bsdf.inputs["Metallic"].default_value = 0.04
    bsdf.inputs["Alpha"].default_value = 0.82
    m.surface_render_method = "DITHERED"
    return m

def context_material(name, color, rough=0.6):
    m = bpy.data.materials.new(name); m.diffuse_color=(*color,1); m.use_nodes=True
    bsdf=m.node_tree.nodes.get("Principled BSDF"); bsdf.inputs["Base Color"].default_value=(*color,1); bsdf.inputs["Roughness"].default_value=rough
    return m

def city_material():
    m = bpy.data.materials.new("City blocks · cool concrete")
    m.diffuse_color = (0.34, 0.46, 0.54, 1)
    m.use_nodes = True
    bsdf = m.node_tree.nodes.get("Principled BSDF")
    bsdf.inputs["Base Color"].default_value = (0.30, 0.47, 0.58, 1)
    bsdf.inputs["Roughness"].default_value = 0.66
    bsdf.inputs["Emission Color"].default_value = (0.035, 0.06, 0.08, 1)
    bsdf.inputs["Emission Strength"].default_value = 0.35
    bsdf.inputs["Metallic"].default_value = 0.08
    return m

# Import OBJ files. Blender 5.x exposes wm.obj_import.
def import_obj(path):
    before = set(bpy.context.scene.objects)
    bpy.ops.wm.obj_import(filepath=str(path))
    return [o for o in bpy.context.scene.objects if o not in before]

terrain_objs = import_obj(terrain_path)
for o in terrain_objs:
    o.name = "Jinan regional terrain"
    o.rotation_euler = (0, 0, 0)
    move_to_collection(o, terrain_coll)
    o.data.materials.append(terrain_material())
    for p in o.data.polygons: p.use_smooth = True

landmark_objs = import_obj(landmark_path)
lake_objs = import_obj(ROOT / "fallback_model" / "output" / "daming_lake.obj")
lake_landmark_objs = import_obj(ROOT / "fallback_model" / "output" / "daming_landmarks.obj")
roads_objs = import_obj(ROOT / "fallback_model" / "output" / "osm_roads.obj")
rivers_objs = import_obj(ROOT / "fallback_model" / "output" / "osm_waterways.obj")
boundary_objs = import_obj(ROOT / "fallback_model" / "output" / "jinan_boundary.obj")
changqing_boundary_objs = import_obj(ROOT / "fallback_model" / "output" / "changqing_boundary.obj")
lod110_objs = import_obj(ROOT / "fallback_model" / "output" / "terrain_lod_110.obj")
lod55_objs = import_obj(ROOT / "fallback_model" / "output" / "terrain_lod_55.obj")
osm_building_objs = import_obj(ROOT / "fallback_model" / "output" / "osm_buildings.obj")
for o in landmark_objs:
    o.name = "Jinan Changqing Taishan landmarks"
    o.rotation_euler = (0, 0, 0)
    move_to_collection(o, landmark_coll)
    o.data.materials.append(city_material())
    for p in o.data.polygons: p.use_smooth = False

for o in lake_objs:
    o.name = "Daming Lake water surface"
    o.rotation_euler = (0, 0, 0)
    move_to_collection(o, lake_coll)
    o.data.materials.append(water_material())
    for p in o.data.polygons: p.use_smooth = True

for o in lake_landmark_objs:
    o.name = "Daming Lake scenic landmarks"
    o.rotation_euler = (0, 0, 0)
    move_to_collection(o, landmark_coll)
    o.data.materials.append(city_material())

for group, name, mat in [(roads_objs, "Major roads", context_material("Roads · amber", (0.92,0.56,0.18), 0.72)), (rivers_objs, "Waterways", water_material()), (boundary_objs, "Jinan outline", context_material("Jinan boundary · gold", (0.98,0.74,0.20), 0.55)), (changqing_boundary_objs, "Changqing outline", context_material("Changqing boundary · cyan", (0.25,0.92,0.88), 0.55))]:
    for o in group:
        o.name = name; o.rotation_euler = (0,0,0); move_to_collection(o, context_coll); o.data.materials.append(mat)

for group, name in [(lod110_objs, "Terrain LOD 110"), (lod55_objs, "Terrain LOD 55")]:
    for o in group:
        o.name=name; o.rotation_euler=(0,0,0); move_to_collection(o,lod_coll); o.data.materials.append(terrain_material()); o.hide_viewport=True; o.hide_render=True

osm_building_mat = context_material("OSM buildings · muted concrete", (0.48,0.56,0.58), 0.84)
for o in osm_building_objs:
    o.name="OSM extruded buildings"; o.rotation_euler=(0,0,0); move_to_collection(o,city_coll); o.data.materials.append(osm_building_mat)

# Add readable scene labels. Text lies in the XY plane, so it sits directly over the terrain.
def add_label(text, loc, size, color):
    curve = bpy.data.curves.new(text + " label", type='FONT')
    curve.body = text; curve.align_x = 'CENTER'; curve.align_y = 'CENTER'; curve.size = size; curve.extrude = 0.035; curve.bevel_depth = 0.008
    obj = bpy.data.objects.new(text, curve); label_coll.objects.link(obj); obj.location = loc
    mat = bpy.data.materials.new(text + " label material"); mat.diffuse_color = (*color, 1); mat.use_nodes = True
    mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value = (*color, 1)
    mat.node_tree.nodes.get("Principled BSDF").inputs["Emission Color"].default_value = (*color, 1)
    mat.node_tree.nodes.get("Principled BSDF").inputs["Emission Strength"].default_value = 0.35
    curve.materials.append(mat)
    return obj

add_label("济南市区", (2.2, 9.4, 23.0), 4.0, (0.70, 0.93, 1.0))
add_label("长清区", (-18.5, -2.8, 13.5), 3.7, (0.60, 1.0, 0.78))
add_label("泰山主峰", (11.2, -35.5, 39.0), 4.2, (1.0, 0.82, 0.46))
add_label("大明湖", (3.7, 10.9, 12.5), 3.7, (0.35, 0.82, 1.0))

# Ground plane makes the city silhouette read well in the viewport.
bpy.ops.mesh.primitive_plane_add(size=320, location=(0,0,-2.0))
plane = bpy.context.object; plane.name = "Presentation ground"; move_to_collection(plane, terrain_coll)
mat = bpy.data.materials.new("Presentation ground material"); mat.diffuse_color=(0.012,0.028,0.045,1); mat.use_nodes=True
mat.node_tree.nodes.get("Principled BSDF").inputs["Base Color"].default_value=(0.012,0.028,0.045,1)
mat.node_tree.nodes.get("Principled BSDF").inputs["Roughness"].default_value=0.95
plane.data.materials.append(mat)

# Camera and cinematic lighting.
bpy.ops.object.camera_add(location=(103, -152, 116))
cam = bpy.context.object; cam.name = "Overview camera"; cam.data.lens = 48
cam.data.dof.use_dof = False

def point_at(obj, target): obj.rotation_euler = (Vector(target) - obj.location).to_track_quat('-Z','Y').to_euler()
point_at(cam, (0, 0, 9)); bpy.context.scene.camera = cam
bpy.ops.object.light_add(type='AREA', location=(-80,-110,180)); key=bpy.context.object; key.name='Warm sun'; key.data.energy=1800; key.data.shape='DISK'; key.data.size=100; point_at(key,(0,0,0))
bpy.ops.object.light_add(type='AREA', location=(130,90,80)); fill=bpy.context.object; fill.name='Cool fill'; fill.data.energy=900; fill.data.color=(0.25,0.55,1.0); fill.data.size=120; point_at(fill,(0,0,8))
bpy.ops.object.light_add(type='POINT', location=(12,-34,50)); rim=bpy.context.object; rim.name='Taishan rim'; rim.data.energy=500; rim.data.color=(1.0,0.55,0.20)

world = bpy.context.scene.world or bpy.data.worlds.new("World")
bpy.context.scene.world = world; world.use_nodes = True
world.node_tree.nodes["Background"].inputs["Color"].default_value=(0.006,0.016,0.028,1)
world.node_tree.nodes["Background"].inputs["Strength"].default_value=0.5
bpy.context.scene.view_settings.look = 'AgX - Medium High Contrast'
bpy.context.scene.view_settings.exposure = 1.25
scene = bpy.context.scene
scene.render.engine = 'BLENDER_EEVEE'
scene.render.resolution_x=1280; scene.render.resolution_y=800; scene.render.resolution_percentage=100
scene.render.image_settings.file_format='PNG'
scene.render.filepath = str(OUT / 'jinan_overview.png')
scene.render.film_transparent = False
scene.render.image_settings.color_mode='RGBA'
scene["coverage_bbox_wgs84"] = [116.15, 35.80, 117.80, 37.35]
scene["coverage_regions"] = "Jinan whole municipality, Changqing district, Mount Tai/Tai'an"
scene["terrain_source"] = "Procedural preview generated from fallback_model/generate_model.py"
scene["storage_budget"] = "Target <10 GB final, <20 GB during build"

# Save editable Blender file and a compact GLB export.
blend_path = OUT / 'jinan_taishan_scene.blend'
bpy.ops.wm.save_as_mainfile(filepath=str(blend_path))
# Select visible model objects for export, excluding camera/lights and ground plane.
bpy.ops.object.select_all(action='DESELECT')
for o in terrain_objs + landmark_objs + lake_objs + lake_landmark_objs + roads_objs + rivers_objs + boundary_objs + changqing_boundary_objs + lod110_objs + lod55_objs + osm_building_objs:
    o.select_set(True)
bpy.context.view_layer.objects.active = terrain_objs[0] if terrain_objs else None
try:
    bpy.ops.export_scene.gltf(filepath=str(OUT / 'jinan_taishan_scene.glb'), export_format='GLB', export_apply=True)
except Exception as exc:
    print('GLB export warning:', exc)
# Render an overview image for a quick visual check.
bpy.ops.render.render(write_still=True)
print('Wrote', blend_path)








