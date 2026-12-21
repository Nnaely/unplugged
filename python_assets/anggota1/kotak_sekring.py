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


# panel dinding 0,70 x 0,18 x 1,00 m, origin tengah bawah, muka panel ke arah -Y
besi=mat("besi_panel",(0.20,0.23,0.24),0.45,0.7)
besi_gelap=mat("besi_gelap",(0.08,0.09,0.10),0.55,0.6)
kuning=mat("peringatan_kuning",(0.85,0.58,0.08),0.6)
merah=mat("indikator_merah",(0.55,0.03,0.02),0.35,emission=(1,0.04,0.02))
hijau=mat("indikator_hijau",(0.03,0.45,0.12),0.35,emission=(0.05,1,0.25))
kertas=mat("label_panel",(0.82,0.80,0.70),0.9)
tembaga=mat("kontak_tembaga",(0.65,0.32,0.12),0.35,0.9)

cube("badan_panel",(0,0,0.50),(0.70,0.18,1.00),besi)
cube("pintu_panel",(0,-0.105,0.50),(0.62,0.03,0.92),besi_gelap)
cube("bingkai_atas",(0,-0.125,0.94),(0.62,0.02,0.05),besi)
cube("bingkai_bawah",(0,-0.125,0.06),(0.62,0.02,0.05),besi)
# engsel dan gagang
for z in (0.22,0.78): cyl("engsel",(-0.335,-0.11,z),0.025,0.16,tembaga)
cube("gagang",(0.25,-0.15,0.50),(0.035,0.035,0.24),tembaga)
cube("dudukan_gagang_atas",(0.25,-0.13,0.60),(0.07,0.04,0.035),besi)
cube("dudukan_gagang_bawah",(0.25,-0.13,0.40),(0.07,0.04,0.035),besi)
# label peringatan dan garis kuning
cube("label_peringatan",(0,-0.128,0.84),(0.34,0.012,0.11),kertas)
cube("garis_peringatan",(0,-0.136,0.84),(0.28,0.006,0.025),kuning)
# tiga slot sekring vertikal, kosong menunggu sekring pemain
for i,x in enumerate((-0.19,0,0.19)):
    cube(f"rumah_slot_{i+1}",(x,-0.13,0.52),(0.11,0.035,0.34),besi)
    cube(f"celah_slot_{i+1}",(x,-0.152,0.52),(0.055,0.012,0.25),besi_gelap)
    cyl(f"kontak_atas_{i+1}",(x,-0.16,0.665),0.026,0.025,tembaga,rot=(math.pi/2,0,0))
    cyl(f"kontak_bawah_{i+1}",(x,-0.16,0.375),0.026,0.025,tembaga,rot=(math.pi/2,0,0))
    sphere(f"lampu_status_{i+1}",(x,-0.16,0.735),(0.045,0.025,0.045),merah if i<2 else hijau)
# ventilasi bawah
for i in range(5): cube(f"ventilasi_{i+1}",(-0.20+i*0.10,-0.128,0.17),(0.055,0.012,0.018),besi_gelap)
# pipa kabel atas dan bawah
cyl("pipa_kabel_atas",(0.18,0,1.10),0.035,0.22,besi_gelap)
cyl("pipa_kabel_bawah",(-0.18,0,-0.08),0.035,0.18,besi_gelap)
gabung("kotak_sekring")
