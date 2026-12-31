"""UNPLUGGED | Level 3 | Jam dinding (C-03).
Buka di Blender > Scripting > Open, lalu tekan Alt+P.
Satuan meter, sisi depan menghadap -Y.
"""

from math import cos, radians, sin, tau
from pathlib import Path

import bmesh
import bpy
from mathutils import Matrix


ID_ASET = "C-03"
NAMA_ASET = "Jam_Dinding"
RADIUS = 0.25
PUSAT_Z = RADIUS


def lokasi_ekspor():
    """Skrip di repo mengekspor ke Level 3. Salinan lepas mengekspor di sebelahnya."""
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
    return folder / "jam_dinding.glb"


def material(nama, warna, logam=0.0, kasar=0.5):
    nama = "C03 - " + nama
    bahan = bpy.data.materials.get(nama) or bpy.data.materials.new(nama)
    if bahan.node_tree is None:
        bahan.use_nodes = True
    shader = bahan.node_tree.nodes.get("Principled BSDF")
    bahan.diffuse_color = (*warna, 1.0)
    shader.inputs["Base Color"].default_value = bahan.diffuse_color
    shader.inputs["Metallic"].default_value = logam
    shader.inputs["Roughness"].default_value = kasar
    return bahan


def titik_polar(radius, sudut, y):
    """Posisi pada muka jam. Sudut nol di angka 12 dan bertambah searah jarum."""
    return (radius * sin(sudut), y, PUSAT_Z + radius * cos(sudut))


def cakram(nama, radius, depan, belakang, bahan, bevel=0.001):
    """Silinder tegak dengan sumbu sepanjang kedalaman jam."""
    bpy.ops.mesh.primitive_cylinder_add(
        vertices=64, radius=radius, depth=belakang - depan,
        location=(0, (depan + belakang) / 2, PUSAT_Z),
        rotation=(radians(90), 0, 0),
    )
    objek = bpy.context.object
    objek.name = nama
    objek.data.materials.append(bahan)
    for muka in objek.data.polygons:
        muka.use_smooth = len(muka.vertices) == 4
    tepi = objek.modifiers.new("Tepi membulat", "BEVEL")
    tepi.width = bevel
    tepi.segments = 3
    tepi.harden_normals = True
    bpy.ops.object.modifier_apply(modifier=tepi.name)
    return objek


def gelang(nama, luar, dalam, depan, belakang, bahan, bevel):
    """Cincin terbuka supaya muka jam terlihat berada di dalam bingkai."""
    segmen = 64
    profil = [(luar, depan), (luar, belakang), (dalam, belakang), (dalam, depan)]
    titik = [titik_polar(r, i * tau / segmen, y) for r, y in profil for i in range(segmen)]
    muka = []
    for cincin in range(4):
        awal = cincin * segmen
        akhir = ((cincin + 1) % 4) * segmen
        for i in range(segmen):
            berikut = (i + 1) % segmen
            muka.append((awal + i, akhir + i, akhir + berikut, awal + berikut))
    objek = buat_mesh(nama, titik, muka, bahan)
    for poligon in objek.data.polygons:
        poligon.use_smooth = (poligon.index // segmen) % 2 == 0
    bpy.ops.object.select_all(action="DESELECT")
    objek.select_set(True)
    bpy.context.view_layer.objects.active = objek
    tepi = objek.modifiers.new("Tepi membulat", "BEVEL")
    tepi.width = bevel
    tepi.segments = 3
    tepi.harden_normals = True
    bpy.ops.object.modifier_apply(modifier=tepi.name)
    return objek


def teks(nama, isi, x, z, ukuran, bahan):
    bpy.ops.object.text_add(location=(x, -0.036, z), rotation=(radians(90), 0, 0))
    objek = bpy.context.object
    objek.name = nama
    objek.data.body = isi
    objek.data.size = ukuran
    objek.data.align_x = "CENTER"
    objek.data.align_y = "CENTER"
    objek.data.extrude = 0.00025
    objek.data.resolution_u = 5
    objek.data.materials.append(bahan)
    bpy.ops.object.convert(target="MESH")
    return bpy.context.object


def relief(nama, garis, depan, tebal, sudut, bahan):
    """Beri ketebalan pada pola 2D yang diputar mengikuti arah jam."""
    titik = []
    for y in (depan, depan + tebal):
        for x, z in garis:
            titik.append((
                x * cos(sudut) + z * sin(sudut),
                y,
                PUSAT_Z + z * cos(sudut) - x * sin(sudut),
            ))

    panjang = len(garis)
    muka = [tuple(range(panjang)), tuple(range(panjang, 2 * panjang))]
    for i in range(panjang):
        berikut = (i + 1) % panjang
        muka.append((i, berikut, panjang + berikut, panjang + i))
    return buat_mesh(nama, titik, muka, bahan)


def buat_mesh(nama, titik, muka, bahan):
    mesh = bpy.data.meshes.new(nama)
    mesh.from_pydata(titik, [], muka)
    bmesh_temp = bmesh.new()
    try:
        bmesh_temp.from_mesh(mesh)
        bmesh.ops.recalc_face_normals(bmesh_temp, faces=list(bmesh_temp.faces))
        bmesh_temp.to_mesh(mesh)
    finally:
        bmesh_temp.free()
    objek = bpy.data.objects.new(nama, mesh)
    bpy.context.collection.objects.link(objek)
    objek.data.materials.append(bahan)
    return objek


def badan_jam():
    return [
        cakram("Punggung", 0.236, -0.032, 0.029, kayu_gelap, 0.004),
        gelang("Bingkai walnut", RADIUS, 0.2305, -0.041, 0.017, kayu, 0.004),
        gelang("Lis kuningan", 0.233, 0.222, -0.047, -0.027, kuningan, 0.0028),
        gelang("Gelang hijau", 0.224, 0.2145, -0.045, -0.030, hijau, 0.002),
        gelang("Lis bagian dalam", 0.2165, 0.211, -0.046, -0.031, kuningan, 0.0013),
        cakram("Muka jam", 0.213, -0.035, -0.031, gading, 0.001),
    ]


def penanda_waktu():
    bagian = []
    for menit in range(60):
        penanda_jam = menit % 5 == 0
        lebar = 0.0045 if penanda_jam else 0.0021
        dalam = 0.186 if penanda_jam else 0.195
        bentuk = [(-lebar / 2, dalam), (lebar / 2, dalam),
                  (lebar / 2, 0.204), (-lebar / 2, 0.204)]
        bahan = hijau if penanda_jam else tinta
        bagian.append(relief("Tanda menit", bentuk, -0.036, 0.0009, menit * tau / 60, bahan))

    for jam in range(1, 13):
        x, _, z = titik_polar(0.162, jam * tau / 12, 0)
        ukuran = 0.052 if jam % 3 == 0 else 0.041
        bagian.append(teks("Angka jam", str(jam), x, z, ukuran, tinta))

    bagian.append(teks("Label", "JAGA MALAM", 0, PUSAT_Z - 0.086, 0.021, hijau))
    return bagian


def jarum_jam():
    # Posisi 10:08:34 agar tiga jarum mudah dibedakan saat preview.
    pendek = [(-0.009, -0.024), (0.009, -0.024), (0.012, 0.075),
              (0, 0.106), (-0.012, 0.075)]
    panjang = [(-0.006, -0.033), (0.006, -0.033), (0.008, 0.13),
               (0, 0.155), (-0.008, 0.13)]
    detik = [(-0.003, -0.038), (0.003, -0.038), (0.0015, 0.18), (-0.0015, 0.18)]
    return [
        relief("Jarum jam", pendek, -0.042, 0.002, tau * (10 + 8 / 60) / 12, tinta),
        relief("Jarum menit", panjang, -0.045, 0.002, tau * 8 / 60, tinta),
        relief("Jarum detik", detik, -0.048, 0.0015, tau * 34 / 60, merah),
        cakram("Poros jarum", 0.011, -0.054, -0.047, kuningan),
    ]


def gabungkan(bagian):
    bpy.ops.object.select_all(action="DESELECT")
    for objek in bagian:
        objek.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()
    jam = bpy.context.object
    # Origin tetap di bagian bawah dan sejajar titik tengah badan jam.
    jam.data.transform(Matrix.Translation((0, 0.0125, 0)) @ jam.matrix_world)
    jam.matrix_world = Matrix.Identity(4)
    jam["aset_unplugged"] = ID_ASET
    return jam


def buat_jam():
    if bpy.context.mode != "OBJECT":
        raise RuntimeError("Pilih Object Mode sebelum menjalankan skrip.")
    tujuan = lokasi_ekspor()
    lama = [obj for obj in bpy.context.scene.objects if obj.get("aset_unplugged") == ID_ASET]
    jam = gabungkan(badan_jam() + penanda_waktu() + jarum_jam())

    for objek in lama:
        mesh = objek.data
        bpy.data.objects.remove(objek, do_unlink=True)
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    jam.name = NAMA_ASET
    jam.data.name = NAMA_ASET
    bpy.ops.export_scene.gltf(filepath=str(tujuan), export_format="GLB",
                              use_selection=True, export_yup=True)
    print("Hasil ekspor:", tujuan)


kayu = material("Kayu walnut", (0.31, 0.105, 0.045))
kayu_gelap = material("Kayu gelap", (0.092, 0.034, 0.021))
kuningan = material("Kuningan", (0.72, 0.39, 0.115), logam=0.65, kasar=0.36)
hijau = material("Hijau botol", (0.018, 0.112, 0.095))
gading = material("Pelat gading", (0.76, 0.64, 0.44), kasar=0.72)
tinta = material("Tinta arang", (0.025, 0.028, 0.023))
merah = material("Merah bata", (0.41, 0.035, 0.028))
buat_jam()
