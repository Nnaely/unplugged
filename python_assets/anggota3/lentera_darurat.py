"""UNPLUGGED | Level 3 | Lentera darurat (C-02).
Buka di Blender > Scripting > Open, lalu tekan Alt+P.
Satuan meter. Sisi tombol menghadap -Y.
"""

from math import cos, radians, sin, tau
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


ID_ASET = "C-02"
NAMA_BODI = "Lentera_Darurat_Bodi"
NAMA_DIFUSER = "Lentera_Darurat_Difuser"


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
    return folder / "lentera_darurat.glb"


def material(nama, warna, logam=0.0, kasar=0.5):
    nama = "C02 - " + nama
    bahan = bpy.data.materials.get(nama) or bpy.data.materials.new(nama)
    if bahan.node_tree is None:
        bahan.use_nodes = True
    shader = bahan.node_tree.nodes.get("Principled BSDF")
    bahan.diffuse_color = (*warna, 1.0)
    shader.inputs["Base Color"].default_value = bahan.diffuse_color
    shader.inputs["Metallic"].default_value = logam
    shader.inputs["Roughness"].default_value = kasar
    return bahan


def profil_putar(nama, profil, bahan, rusuk=0.0):
    """Putar profil radius dan tinggi untuk membentuk selubung lentera."""
    segmen = 64
    titik = []
    for radius, tinggi in profil:
        for i in range(segmen):
            sudut = tau * i / segmen
            r = radius - rusuk * (1 - cos(16 * sudut)) / 2
            titik.append((r * cos(sudut), r * sin(sudut), tinggi))

    muka = [tuple(reversed(range(segmen)))]
    for awal in range(0, (len(profil) - 1) * segmen, segmen):
        for i in range(segmen):
            a = awal + i
            b = awal + (i + 1) % segmen
            muka.append((a, b, b + segmen, a + segmen))
    muka.append(tuple(range(len(titik) - segmen, len(titik))))

    mesh = bpy.data.meshes.new(nama)
    mesh.from_pydata(titik, [], muka)
    mesh.update()
    objek = bpy.data.objects.new(nama, mesh)
    bpy.context.collection.objects.link(objek)
    objek.data.materials.append(bahan)
    for poligon in mesh.polygons:
        poligon.use_smooth = len(poligon.vertices) == 4
    return objek


def balok(nama, ukuran, posisi, bahan, radius=0.002):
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


def batang(nama, awal, akhir, radius, bahan):
    arah = Vector(akhir) - Vector(awal)
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=12, radius=radius, depth=arah.length,
        location=Vector(awal) + arah / 2,
    )
    objek = bpy.context.object
    objek.name = nama
    objek.rotation_euler = arah.to_track_quat("Z", "Y").to_euler()
    objek.data.materials.append(bahan)
    for muka in objek.data.polygons:
        muka.use_smooth = len(muka.vertices) == 4
    return objek


def pegangan():
    """Pegangan melengkung dari tumpuan kiri ke kanan."""
    kurva = bpy.data.curves.new("Lengkung pegangan", "CURVE")
    kurva.dimensions = "3D"
    kurva.bevel_depth = 0.005
    kurva.bevel_resolution = 3
    kurva.use_fill_caps = True
    garis = kurva.splines.new("POLY")
    garis.points.add(32)
    for i, titik in enumerate(garis.points):
        sudut = tau * i / 64
        titik.co = (0.071 * cos(sudut), 0, 0.216 + 0.096 * sin(sudut), 1)
    objek = bpy.data.objects.new("Pegangan", kurva)
    bpy.context.collection.objects.link(objek)
    objek.data.materials.append(kuningan)
    bpy.ops.object.select_all(action="DESELECT")
    objek.select_set(True)
    bpy.context.view_layer.objects.active = objek
    bpy.ops.object.convert(target="MESH")
    return bpy.context.object


def pelat_depan():
    bagian = [
        balok("Bingkai pelat", (0.099, 0.012, 0.029), (0, -0.078, 0.043), kuningan, 0.004),
        balok("Dudukan tombol", (0.091, 0.006, 0.022), (0, -0.085, 0.043), gelap, 0.003),
        batang("Cincin tombol", (0.030, -0.090, 0.043), (0.030, -0.087, 0.043), 0.010, kuningan),
        batang("Tombol", (0.030, -0.096, 0.043), (0.030, -0.089, 0.043), 0.0072, merah),
    ]
    bpy.ops.object.text_add(location=(-0.010, -0.089, 0.043), rotation=(radians(90), 0, 0))
    teks = bpy.context.object
    teks.name = "Tulisan DARURAT"
    teks.data.body = "DARURAT"
    teks.data.size = 0.010
    teks.data.align_x = "CENTER"
    teks.data.align_y = "CENTER"
    teks.data.extrude = 0.0002
    teks.data.resolution_u = 4
    teks.data.materials.append(kuningan)
    bpy.ops.object.convert(target="MESH")
    bagian.append(bpy.context.object)
    return bagian


def bodi_lentera():
    bagian = [
        profil_putar("Tapak karet", [(0.077, 0), (0.085, 0.004), (0.085, 0.014),
                                   (0.08, 0.019)], gelap),
        profil_putar("Selubung bawah", [(0.080, 0.012), (0.086, 0.018), (0.086, 0.044),
                                       (0.077, 0.062), (0.067, 0.073)], hijau),
        profil_putar("Lis bawah", [(0.080, 0.057), (0.0815, 0.06), (0.077, 0.065),
                                  (0.067, 0.070)], kuningan),
        profil_putar("Lis atas", [(0.060, 0.183), (0.071, 0.189), (0.076, 0.196),
                                 (0.075, 0.202)], kuningan),
        profil_putar("Tudung", [(0.071, 0.196), (0.076, 0.201), (0.075, 0.213),
                               (0.058, 0.226), (0.047, 0.23)], hijau),
        profil_putar("Tutup tudung", [(0.047, 0.227), (0.049, 0.230), (0.047, 0.235),
                                     (0.036, 0.239)], gelap),
        pegangan(),
    ]
    # Empat batang menjaga jarak antara permukaan lampu dan benda di sekitarnya.
    for sudut in (45, 135, 225, 315):
        x = cos(radians(sudut))
        y = sin(radians(sudut))
        bagian.append(batang("Pelindung", (x * 0.074, y * 0.074, 0.063),
                             (x * 0.070, y * 0.070, 0.202), 0.0043, gelap))
    for sisi in (-1, 1):
        bagian.append(batang("Engsel", (sisi * 0.061, 0, 0.216),
                             (sisi * 0.077, 0, 0.216), 0.009, kuningan))
    return bagian + pelat_depan()


def satukan_bodi(bagian):
    bpy.ops.object.select_all(action="DESELECT")
    for objek in bagian:
        objek.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()
    bodi = bpy.context.object
    bodi.data.transform(bodi.matrix_world.copy())
    bodi.matrix_world = Matrix.Identity(4)
    return bodi


def buat_lentera():
    if bpy.context.mode != "OBJECT":
        raise RuntimeError("Pilih Object Mode sebelum menjalankan skrip.")
    tujuan = lokasi_ekspor()
    lama = [obj for obj in bpy.context.scene.objects if obj.get("aset_unplugged") == ID_ASET]
    bodi = satukan_bodi(bodi_lentera())
    # Difuser diekspor sebagai mesh sendiri agar emisinya bisa diatur di Godot.
    difuser = profil_putar(
        "Difuser", [(0.056, 0.067), (0.063, 0.077), (0.065, 0.092),
                    (0.065, 0.165), (0.063, 0.180), (0.055, 0.191)],
        kaca, rusuk=0.0012,
    )
    for objek in lama:
        mesh = objek.data
        bpy.data.objects.remove(objek, do_unlink=True)
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)

    for objek, nama in ((bodi, NAMA_BODI), (difuser, NAMA_DIFUSER)):
        objek.name = nama
        objek.data.name = nama
        objek["aset_unplugged"] = ID_ASET
        objek.select_set(True)

    bpy.ops.export_scene.gltf(filepath=str(tujuan), export_format="GLB",
                              use_selection=True, export_yup=True)
    print("Hasil ekspor:", tujuan)


hijau = material("Enamel hijau", (0.018, 0.112, 0.095), logam=0.45, kasar=0.33)
gelap = material("Arang", (0.030, 0.038, 0.041), kasar=0.68)
kuningan = material("Kuningan", (0.72, 0.39, 0.115), logam=0.65, kasar=0.36)
merah = material("Tombol merah bata", (0.41, 0.035, 0.028), kasar=0.38)
kaca = material("Difuser opal", (0.82, 0.62, 0.31), kasar=0.42)
buat_lentera()
