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


# origin di titik gantung plafon (z=0), lampu menjuntai ke bawah sampai sekitar -0,78 m.
# Di Godot taruh origin ini tepat di plafon.
besi=mat("besi_lampu",(0.13,0.14,0.15),0.45,0.75)
kapm=mat("kap_hijau_tua",(0.08,0.22,0.18),0.42,0.35)
dalam=mat("kap_dalam",(0.78,0.76,0.68),0.7)
bohlam=mat("bohlam_menyala",(1.0,0.82,0.48),0.25,emission=(1.0,0.72,0.32))
kabel=mat("kabel_tarik",(0.05,0.05,0.05),0.8)
kuningan=mat("kuningan",(0.58,0.40,0.16),0.35,0.85)

cyl("dudukan_plafon",(0,0,-0.025),0.11,0.05,besi)
cyl("cincin_dudukan",(0,0,-0.065),0.065,0.035,kuningan)
cyl("batang_gantung",(0,0,-0.28),0.018,0.40,besi)
# kap kerucut terbuka secara visual: kerucut luar + bibir bawah + permukaan dalam terang
cone("kap_lampu",(0,0,-0.56),0.30,0.075,0.24,kapm)
torus("bibir_kap",(0,0,-0.68),0.30,0.014,kuningan)
cone("permukaan_dalam",(0,0,-0.585),0.275,0.065,0.20,dalam)
cyl("soket_bohlam",(0,0,-0.655),0.038,0.075,kuningan)
sphere("bohlam",(0,0,-0.745),(0.13,0.13,0.17),bohlam)
# rantai tarik kecil di samping
cyl("kabel_tarik",(0.24,0,-0.78),0.004,0.24,kabel,verts=10)
sphere("bandul_tarik",(0.24,0,-0.915),(0.035,0.035,0.055),kuningan)
gabung("lampu_plafon")
