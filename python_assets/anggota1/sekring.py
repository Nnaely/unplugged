import bpy, os, math
bpy.ops.wm.read_factory_settings(use_empty=True)
scene=bpy.context.scene
scene.unit_settings.system='METRIC'
scene.unit_settings.scale_length=1.0

def mat(name,color,rough=0.7,metal=0.0,emission=None,alpha=1.0):
    m=bpy.data.materials.new(name); m.use_nodes=True
    b=m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value=(*color,alpha)
    b.inputs["Roughness"].default_value=rough
    b.inputs["Metallic"].default_value=metal
    if alpha<1:
        b.inputs["Alpha"].default_value=alpha
        if "Transmission Weight" in b.inputs: b.inputs["Transmission Weight"].default_value=0.65
        m.surface_render_method='DITHERED' if hasattr(m,'surface_render_method') else m.blend_method
    if emission:
        if "Emission Color" in b.inputs: b.inputs["Emission Color"].default_value=(*emission,1)
        if "Emission Strength" in b.inputs: b.inputs["Emission Strength"].default_value=2.5
    return m

def finish(o,name,material):
    o.name=name
    if material: o.data.materials.append(material)
    return o

def cube(name,loc,scale,material,rot=(0,0,0)):
    bpy.ops.mesh.primitive_cube_add(location=loc,rotation=rot)
    o=bpy.context.object; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    return finish(o,name,material)

def cyl(name,loc,radius,depth,material,rot=(0,0,0),verts=32):
    bpy.ops.mesh.primitive_cylinder_add(vertices=verts,radius=radius,depth=depth,location=loc,rotation=rot)
    return finish(bpy.context.object,name,material)

def cone(name,loc,r1,r2,depth,material,rot=(0,0,0),verts=32):
    bpy.ops.mesh.primitive_cone_add(vertices=verts,radius1=r1,radius2=r2,depth=depth,location=loc,rotation=rot)
    return finish(bpy.context.object,name,material)

def sphere(name,loc,scale,material):
    bpy.ops.mesh.primitive_uv_sphere_add(location=loc)
    o=bpy.context.object; o.dimensions=scale
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    bpy.ops.object.shade_smooth()
    return finish(o,name,material)

def torus(name,loc,major,minor,material,rot=(0,0,0)):
    bpy.ops.mesh.primitive_torus_add(major_radius=major,minor_radius=minor,location=loc,rotation=rot)
    bpy.ops.object.shade_smooth()
    return finish(bpy.context.object,name,material)

def gabung(nama,origin=(0,0,0)):
    bpy.ops.object.select_all(action='SELECT')
    bpy.context.view_layer.objects.active=bpy.context.selected_objects[0]
    bpy.ops.object.join()
    obj=bpy.context.object; obj.name=nama
    bpy.context.scene.cursor.location=origin
    bpy.ops.object.origin_set(type='ORIGIN_CURSOR',center='MEDIAN')
    out=os.path.expanduser(r"~\Documents\unplugged-assets")
    os.makedirs(out,exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=os.path.join(out,nama+".blend"))
    bpy.ops.export_scene.gltf(filepath=os.path.join(out,nama+".glb"),export_format='GLB',export_apply=True)
    print("SELESAI",nama,tuple(round(v,3) for v in obj.dimensions),out)


# sekring item dibuat lebih besar dari aslinya agar terbaca saat diambil pemain:
# diameter 0,055 m, tinggi 0,18 m, origin tengah bawah, berdiri vertikal
kaca=mat("kaca_sekring",(0.65,0.78,0.82),0.12,alpha=0.38)
logam=mat("tutup_logam",(0.62,0.64,0.66),0.28,0.95)
tembaga=mat("kawat_sekring",(0.72,0.34,0.10),0.3,0.95)
keramik=mat("cincin_keramik",(0.78,0.72,0.62),0.65)
merah=mat("pita_merah",(0.62,0.05,0.04),0.55)

cyl("tutup_bawah",(0,0,0.018),0.030,0.036,logam)
cyl("badan_kaca",(0,0,0.090),0.0275,0.108,kaca)
cyl("tutup_atas",(0,0,0.162),0.030,0.036,logam)
cyl("kawat_dalam",(0,0,0.090),0.004,0.112,tembaga,verts=12)
# kawat zigzag sederhana di dalam kaca
for i,z in enumerate((0.062,0.090,0.118)):
    torus(f"lilitan_{i+1}",(0,0,z),0.012,0.0025,tembaga)
torus("cincin_bawah",(0,0,0.040),0.028,0.005,keramik)
torus("cincin_atas",(0,0,0.140),0.028,0.005,keramik)
cyl("pita_penanda",(0,0,0.090),0.029,0.018,merah)
sphere("ujung_atas",(0,0,0.182),(0.036,0.036,0.018),logam)
gabung("sekring")
