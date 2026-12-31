"""UNPLUGGED | Level 3 | Pintu utama (C-05).
Buka di Blender > Scripting > Open, lalu tekan Alt+P.
Satuan meter. Sisi lobi menghadap -Y, engsel berada di kiri.
"""

from math import radians
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


ID_ASET = "C-05"
PIVOT_ENGSEL = Vector((-0.575, 0.058, 0.0))


def lokasi_ekspor():
    """Ekspor ke Level 3 dari repo, atau ke folder file untuk salinan lepas."""
    teks = getattr(bpy.context.space_data, "text", None)
    if teks and teks.filepath:
        sumber = bpy.path.abspath(teks.filepath)
    elif teks and bpy.data.filepath:
        sumber = bpy.data.filepath
    else:
        sumber = __file__
    folder = Path(sumber).resolve().parent
    if folder.name == "anggota3" and folder.parent.name == "python_assets":
        folder = folder.parent.parent / "godot_project/assets/models/level3"
    folder.mkdir(parents=True, exist_ok=True)
    return folder / "pintu_utama.glb"


def material(nama, warna, logam=0.0, kasar=0.52):
    nama = "C05 - " + nama
    bahan = bpy.data.materials.get(nama) or bpy.data.materials.new(nama)
    if bahan.node_tree is None:
        bahan.use_nodes = True
    shader = bahan.node_tree.nodes.get("Principled BSDF")
    bahan.diffuse_color = (*warna, 1.0)
    shader.inputs["Base Color"].default_value = bahan.diffuse_color
    shader.inputs["Metallic"].default_value = logam
    shader.inputs["Roughness"].default_value = kasar
    return bahan


def balok(nama, ukuran, posisi, bahan, radius=0.004):
    bpy.ops.mesh.primitive_cube_add(size=1, location=posisi)
    objek = bpy.context.object
    objek.name = nama
    objek.dimensions = ukuran
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    objek.data.materials.append(bahan)
    tepi = objek.modifiers.new("Tepi membulat", "BEVEL")
    tepi.width = radius
    tepi.segments = 3
    tepi.harden_normals = True
    bpy.ops.object.modifier_apply(modifier=tepi.name)
    return objek


def silinder(nama, radius, kedalaman, posisi, bahan, sudut=0.0):
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=20, radius=radius, depth=kedalaman, location=posisi,
        rotation=(radians(sudut), 0, 0),
    )
    objek = bpy.context.object
    objek.name = nama
    objek.data.materials.append(bahan)
    for muka in objek.data.polygons:
        muka.use_smooth = len(muka.vertices) == 4
    return objek


def tulisan_keluar():
    bpy.ops.object.text_add(location=(0, -0.170, 2.292), rotation=(radians(90), 0, 0))
    objek = bpy.context.object
    objek.name = "Tulisan KELUAR"
    objek.data.body = "KELUAR"
    objek.data.size = 0.081
    objek.data.space_character = 1.19
    objek.data.align_x = "CENTER"
    objek.data.align_y = "CENTER"
    objek.data.extrude = 0.001
    objek.data.resolution_u = 4
    objek.data.materials.append(gading)
    bpy.ops.object.convert(target="MESH")
    return bpy.context.object


def kusen():
    bagian = [
        balok("Balok kepala", (1.48, 0.23, 0.21), (0, 0, 2.285), gelap, 0.009),
        balok("Lis mahkota", (1.53, 0.27, 0.030), (0, -0.014, 2.418), kayu, 0.007),
        balok("Bilah mahkota", (1.50, 0.249, 0.027), (0, -0.014, 2.393), kayu, 0.005),
        balok("Ambang lantai", (1.205, 0.21, 0.010), (0, 0, 0.005), kuningan, 0.002),
        balok("Bingkai plakat", (0.53, 0.028, 0.114), (0, -0.143, 2.292), kuningan, 0.011),
        balok("Plakat keluar", (0.505, 0.020, 0.094), (0, -0.156, 2.292), hijau, 0.008),
        tulisan_keluar(),
    ]
    for sisi in (-1, 1):
        bagian.extend([
            balok("Tiang kusen", (0.145, 0.23, 2.24), (sisi * 0.6675, 0, 1.12),
                  gelap, 0.008),
            balok("Lis kusen luar", (0.112, 0.065, 2.203), (sisi * 0.675, -0.116, 1.1015),
                  kayu, 0.010),
            balok("Lis kusen dalam", (0.013, 0.021, 2.205), (sisi * 0.623, -0.151, 1.1025),
                  kuningan, 0.003),
            balok("Kaki kusen", (0.161, 0.271, 0.158), (sisi * 0.674, -0.009, 0.079),
                  gelap, 0.007),
            balok("Pagar plakat", (0.122, 0.009, 0.006), (sisi * 0.353, -0.121, 2.292),
                  kuningan, 0.002),
        ])
        for i in range(3):
            x = sisi * (0.64 + 0.025 * i)
            bagian.append(balok("Alur kayu", (0.011, 0.014, 1.94), (x, -0.150, 1.14),
                                 gelap, 0.003))
    return bagian


def gagang_pintu(sisi):
    # Pelat dan gagang ikut berputar bersama daun pintu.
    bagian = [
        balok("Pelat gagang", (0.076, 0.016, 0.22), (0.454, sisi * 0.040, 0.969),
              kuningan, 0.009),
        silinder("Poros gagang", 0.022, 0.039, (0.452, sisi * 0.060, 1.013), kuningan, 90),
        balok("Gagang", (0.111, 0.031, 0.024), (0.413, sisi * 0.081, 1.013),
              kuningan, 0.011),
        silinder("Silinder kunci", 0.015, 0.009, (0.454, sisi * 0.052, 0.906), gelap, 90),
        balok("Alur kunci", (0.005, 0.002, 0.012), (0.454, sisi * 0.057, 0.906),
              kaca, 0.0006),
    ]
    for z in (0.880, 1.063):
        bagian.append(silinder("Sekrup pelat", 0.004, 0.004, (0.454, sisi * 0.049, z),
                                gelap, 90))
    return bagian


def panel_jendela(sisi):
    bagian = [
        balok("Bingkai jendela", (0.738, 0.024, 0.79), (0, sisi * 0.034, 1.535),
              gelap, 0.010),
        balok("Lis kaca", (0.707, 0.019, 0.752), (0, sisi * 0.044, 1.535),
              kuningan, 0.007),
        balok("Kaca buram", (0.676, 0.022, 0.717), (0, sisi * 0.050, 1.535),
              kaca, 0.008),
        balok("Palang melintang", (0.662, 0.015, 0.031), (0, sisi * 0.063, 1.715),
              kayu, 0.004),
    ]
    for x in (-0.114, 0.114):
        bagian.append(balok("Pembagi kaca", (0.024, 0.017, 0.705), (x, sisi * 0.063, 1.535),
                            kayu, 0.003))
    for x in (-0.224, 0, 0.224):
        bagian.append(balok("Panel di balik kaca", (0.169, 0.006, 0.365),
                            (x, sisi * 0.0615, 1.455), kaca_tua, 0.006))
    return bagian


def daun():
    bagian = [balok("Daun kayu", (1.15, 0.066, 2.141), (0, 0, 1.0845), kayu, 0.008)]
    for sisi in (-1, 1):
        bagian.extend(panel_jendela(sisi))
        bagian.extend(gagang_pintu(sisi))
        bagian.extend([
            balok("Rel tengah", (0.971, 0.023, 0.051), (0, sisi * 0.037, 1.085),
                  gelap, 0.005),
            balok("Bingkai panel bawah", (0.738, 0.020, 0.713), (0, sisi * 0.036, 0.609),
                  gelap, 0.008),
            balok("Panel hijau bawah", (0.688, 0.016, 0.662), (0, sisi * 0.050, 0.609),
                  hijau, 0.008),
            balok("Pelat bawah", (0.991, 0.016, 0.112), (0, sisi * 0.037, 0.097),
                  kuningan, 0.007),
        ])
        wajik = balok("Wajik panel", (0.119, 0.010, 0.119), (0, sisi * 0.060, 0.609),
                      kuningan, 0.007)
        wajik.rotation_euler.y = radians(45)
        bagian.append(wajik)
        for arah in (-1, 1):
            bagian.append(balok("Lis panel", (0.019, 0.017, 0.591),
                                (arah * 0.291, sisi * 0.057, 0.609), kuningan, 0.004))
            bagian.append(silinder("Sekrup bawah", 0.005, 0.006,
                                   (arah * 0.462, sisi * 0.046, 0.097), gelap, 90))
    for z in (0.285, 1.085, 1.888):
        bagian.append(silinder("Engsel pintu", 0.0135, 0.091,
                               (PIVOT_ENGSEL.x, PIVOT_ENGSEL.y, z), kuningan))
        bagian.append(balok("Pelat engsel", (0.055, 0.028, 0.072),
                            (PIVOT_ENGSEL.x + 0.024, 0.035, z), kuningan, 0.004))
    return bagian


def satukan(bagian, pivot):
    bpy.ops.object.select_all(action="DESELECT")
    for objek in bagian:
        objek.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()
    objek = bpy.context.object
    # Pindahkan origin tanpa memindahkan geometri dari posisi rangkaiannya.
    objek.data.transform(Matrix.Translation(-pivot) @ objek.matrix_world)
    objek.matrix_world = Matrix.Translation(pivot)
    return objek


def buat_pintu():
    if bpy.context.mode != "OBJECT":
        raise RuntimeError("Pilih Object Mode sebelum menjalankan skrip.")
    tujuan = lokasi_ekspor()
    lama = [obj for obj in bpy.context.scene.objects if obj.get("aset_unplugged") == ID_ASET]
    rangka = satukan(kusen(), Vector((0, 0, 0)))
    daun_pintu = satukan(daun(), PIVOT_ENGSEL)
    for objek in lama:
        mesh = objek.data
        bpy.data.objects.remove(objek, do_unlink=True)
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)

    for objek, nama in ((rangka, "Pintu_Utama_Kusen"), (daun_pintu, "Pintu_Utama_Daun")):
        objek.name = nama
        objek.data.name = nama
        objek["aset_unplugged"] = ID_ASET
        objek.select_set(True)
    bpy.ops.export_scene.gltf(filepath=str(tujuan), export_format="GLB",
                              use_selection=True, export_yup=True)
    print("Hasil ekspor:", tujuan)


kayu = material("Kayu walnut", (0.31, 0.105, 0.045))
gelap = material("Kayu gelap", (0.092, 0.034, 0.021))
hijau = material("Hijau botol", (0.018, 0.112, 0.095))
kuningan = material("Kuningan", (0.72, 0.39, 0.115), logam=0.65, kasar=0.36)
gading = material("Huruf gading", (0.82, 0.70, 0.48), kasar=0.65)
kaca = material("Kaca buram hijau", (0.19, 0.32, 0.27), kasar=0.39)
kaca_tua = material("Kaca buram tua", (0.105, 0.218, 0.167), kasar=0.45)
buat_pintu()
