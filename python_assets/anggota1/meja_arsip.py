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


# meja kayu 1,40 x 0,70 x 0,78 m, origin tengah bawah, laci menghadap -Y
kayu=mat("kayu_meja",(0.34,0.21,0.12),0.82)
kayu_tua=mat("kayu_tua",(0.24,0.15,0.09),0.9)
kertas=mat("kertas_meja",(0.84,0.82,0.74),0.95)
sampul=mat("sampul_buku",(0.18,0.25,0.38),0.75)
merah=mat("buku_merah",(0.42,0.10,0.09),0.75)
logam=mat("gagang_laci",(0.55,0.42,0.22),0.35,0.85)
kardus=mat("kotak_berkas",(0.52,0.40,0.27),0.95)

cube("daun_meja",(0,0,0.75),(1.40,0.70,0.06),kayu)
cube("lis_depan",(0,-0.335,0.69),(1.34,0.035,0.09),kayu_tua)
for x in (-0.62,0.62):
    for y in (-0.28,0.28): cube("kaki_meja",(x,y,0.36),(0.075,0.075,0.72),kayu_tua)
cube("palang_kaki",(0,0.28,0.14),(1.24,0.045,0.07),kayu_tua)
# blok laci kanan
cube("badan_laci",(0.43,0,0.43),(0.48,0.58,0.56),kayu)
for i,z in enumerate((0.58,0.39,0.20)):
    cube(f"muka_laci_{i+1}",(0.43,-0.305,z),(0.42,0.025,0.155),kayu_tua)
    cube(f"gagang_laci_{i+1}",(0.43,-0.335,z),(0.18,0.025,0.025),logam)
# rak bawah kiri dan berkas
cube("ambalan_bawah",(-0.35,0,0.18),(0.62,0.55,0.04),kayu)
cube("kotak_berkas_bawah",(-0.38,0,0.34),(0.48,0.38,0.28),kardus)
cube("label_kotak",(-0.38,-0.20,0.37),(0.22,0.012,0.10),kertas)
# kertas, buku, dan map di atas meja
cube("tumpukan_kertas",(-0.38,-0.08,0.795),(0.42,0.30,0.025),kertas,rot=(0,0,0.08))
cube("lembar_atas",(-0.36,-0.07,0.812),(0.38,0.27,0.006),kertas,rot=(0,0,-0.05))
cube("buku_biru",(0.18,0.12,0.805),(0.34,0.25,0.045),sampul,rot=(0,0,-0.18))
cube("halaman_buku",(0.18,0.12,0.832),(0.31,0.22,0.008),kertas,rot=(0,0,-0.18))
cube("buku_merah",(0.48,-0.14,0.80),(0.28,0.20,0.04),merah,rot=(0,0,0.24))
cube("map_arsip",(-0.02,-0.20,0.79),(0.36,0.24,0.018),kardus,rot=(0,0,0.03))
cyl("cangkir",(0.60,0.20,0.83),0.045,0.10,mat("cangkir_putih",(0.78,0.78,0.75),0.5))
torus("gagang_cangkir",(0.652,0.20,0.83),0.032,0.007,mat("cangkir_putih2",(0.78,0.78,0.75),0.5),rot=(0,math.pi/2,0))
gabung("meja_arsip")
