import bpy, os
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1.0

def mat(name,color,rough=0.7,metal=0.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    bsdf=m.node_tree.nodes["Principled BSDF"]
    bsdf.inputs["Base Color"].default_value=(*color,1)
    bsdf.inputs["Roughness"].default_value=rough
    bsdf.inputs["Metallic"].default_value=metal
    return m
frame=mat("besi_rak",(0.16,0.18,0.20),0.55,0.65)
shelf=mat("papan_rak",(0.28,0.22,0.17),0.85)
boxm=mat("kardus_arsip",(0.55,0.42,0.28),0.95)
paper=mat("kertas_arsip",(0.82,0.80,0.72),0.95)

def cube(name,loc,scale,material):
    bpy.ops.mesh.primitive_cube_add(location=loc)
    o=bpy.context.object; o.name=name; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    if material: o.data.materials.append(material)
    return o

# rak 1.8m lebar, 0.45m dalam, 2.0m tinggi, origin tengah bawah
for x in (-0.87,0.87):
    for y in (-0.20,0.20):
        cube("tiang",(x,y,1.0),(0.06,0.06,2.0),frame)
for i,z in enumerate((0.08,0.55,1.02,1.49,1.96)):
    cube(f"ambalan_{i+1}",(0,0,z),(1.8,0.45,0.05),shelf)
# kotak arsip di ambalan
positions=[(-0.58,0.315),(0.0,0.315),(0.58,0.315),(-0.58,0.785),(0.35,0.785),(-0.35,1.255),(0.45,1.255),(0.0,1.725)]
for i,(x,z) in enumerate(positions):
    cube(f"kotak_arsip_{i+1}",(x,0,z),(0.48,0.34,0.42),boxm)
    cube(f"label_{i+1}",(x,-0.175,z+0.05),(0.20,0.01,0.10),paper)
# berkas berdiri
for i,x in enumerate((-0.72,-0.62,-0.52,0.62,0.72)):
    cube(f"berkas_{i+1}",(x,0,1.72),(0.07,0.28,0.42),paper)

# gabung jadi satu objek, origin di tengah bawah
bpy.ops.object.select_all(action='SELECT')
bpy.context.view_layer.objects.active=bpy.context.selected_objects[0]
bpy.ops.object.join()
obj=bpy.context.object; obj.name="rak_arsip"
bpy.context.scene.cursor.location=(0,0,0)
bpy.ops.object.origin_set(type='ORIGIN_CURSOR',center='MEDIAN')

out=os.path.expanduser(r"~\Documents\unplugged-assets")
os.makedirs(out,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,"rak_arsip.blend"))
bpy.ops.export_scene.gltf(filepath=os.path.join(out,"rak_arsip.glb"),export_format='GLB',export_apply=True)
print("SELESAI",obj.name,tuple(round(v,3) for v in obj.dimensions),out)
