"""UNPLUGGED | Level 3 - Kursi tunggu lobi (C-04).
Blender > Scripting > Open > Alt+P. Satuan meter, sisi depan menghadap -Y.
"""

from math import radians
from pathlib import Path

import bpy
from mathutils import Matrix, Vector


def lokasi_ekspor():
    """Skrip di repo menulis ke Level 3. Salinan lepas menulis di sebelah file."""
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
    return folder / "kursi_tunggu.glb"


def material(nama, warna, logam=0.0, kasar=0.52):
    nama = "C04 - " + nama
    bahan = bpy.data.materials.get(nama) or bpy.data.materials.new(nama)
    if bahan.node_tree is None:
        bahan.use_nodes = True
    shader = bahan.node_tree.nodes.get("Principled BSDF")
    bahan.diffuse_color = (*warna, 1.0)
    shader.inputs["Base Color"].default_value = bahan.diffuse_color
    shader.inputs["Roughness"].default_value = kasar
    shader.inputs["Metallic"].default_value = logam
    return bahan


def balok(nama, ukuran, posisi, bahan, radius=0.004, sudut=0):
    """Balok bertepi bulat. Sudut negatif memiringkan sandaran ke belakang."""
    bpy.ops.mesh.primitive_cube_add(size=1, location=posisi)
    objek = bpy.context.object
    objek.name = nama
    objek.dimensions = ukuran
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    objek.data.materials.append(bahan)
    tepi = objek.modifiers.new("Tepi membulat", "BEVEL")
    tepi.width = radius
    tepi.segments = 4 if radius >= 0.015 else 2
    tepi.harden_normals = True
    bpy.ops.object.modifier_apply(modifier=tepi.name)
    objek.rotation_euler.x = radians(sudut)
    bagian.append(objek)
    return objek


def kaki(x, y):
    # Kaki sedikit melebar ke luar menuju lantai. Ujungnya dilapisi kuningan.
    bawah = Vector((x * 1.085, y * 1.13, 0))
    atas = Vector((x, y, 0.36))
    for nama, awal, akhir, lebar, bahan in [
        ("Sepatu kaki", 0, 0.17, 0.046, kuningan),
        ("Kaki kayu", 0.16, 1, 0.044, kayu),
    ]:
        tinggi = atas.z * (akhir - awal)
        pusat = bawah.lerp(atas, (awal + akhir) / 2)
        batang = balok(nama, (lebar, lebar, tinggi), pusat, bahan, 0.002)
        # Geser tiap irisan horizontal agar dasar kaki tetap rata di lantai.
        for titik in batang.data.vertices:
            titik.co.x += titik.co.z * (atas.x - bawah.x) / atas.z
            titik.co.y += titik.co.z * (atas.y - bawah.y) / atas.z


def dudukan():
    balok("Rangka bawah", (0.63, 0.564, 0.074), (0, 0, 0.337), gelap, 0.009)
    balok("Lis rangka", (0.636, 0.57, 0.011), (0, 0, 0.36), kuningan, 0.003)
    balok("Alas kayu", (0.642, 0.576, 0.024), (0, 0, 0.374), kayu, 0.006)
    balok("Bantalan", (0.548, 0.54, 0.098), (0, -0.033, 0.43), hijau, 0.036)

    # Motif wajik pada ambang depan mengikuti desain meja resepsionis.
    for arah in (-1, 1):
        balok("Garis hias", (0.115, 0.004, 0.004), (arah * 0.084, -0.283, 0.33),
              kuningan, 0.001)
    wajik = balok("Wajik", (0.026, 0.005, 0.026), (0, -0.284, 0.33), kuningan, 0.001)
    wajik.rotation_euler.y = radians(45)


def sandaran():
    # Bingkai dan kelima panel bersandar dengan kemiringan yang sama.
    balok("Bingkai", (0.632, 0.082, 0.56), (0, 0.259, 0.655), kayu, 0.036, -9)
    balok("Lis sandaran", (0.574, 0.056, 0.474), (0, 0.226, 0.67),
          kuningan, 0.026, -9)
    balok("Lapisan dalam", (0.562, 0.062, 0.46), (0, 0.219, 0.671),
          hijau_tua, 0.029, -9)
    for i in range(-2, 3):
        x = i * 0.108
        tinggi = 0.43 - abs(i) * 0.006
        balok("Panel empuk", (0.107, 0.079, tinggi), (x, 0.184, 0.674),
              hijau, 0.032, -9)


def sisi_kursi(arah):
    x = arah * 0.299
    for y in (-0.237, 0.237):
        kaki(x - arah * 0.018, y)
    balok("Tiang depan", (0.045, 0.052, 0.26), (x, -0.215, 0.501), kayu, 0.008, -7)
    balok("Cincin tiang", (0.049, 0.056, 0.017), (x, -0.202, 0.602),
          kuningan, 0.003, -7)
    balok("Lengan kayu", (0.078, 0.548, 0.046), (x, -0.016, 0.642), kayu, 0.017)
    balok("Bantalan lengan", (0.068, 0.37, 0.03), (x, -0.031, 0.672),
          hijau_tua, 0.014)


def gabungkan():
    """Satukan hanya bagian kursi. Pusat alas menjadi titik asal di Godot."""
    bpy.ops.object.select_all(action="DESELECT")
    for objek in bagian:
        objek.select_set(True)
    bpy.context.view_layer.objects.active = bagian[0]
    bpy.ops.object.join()
    kursi = bpy.context.object
    # Hitung batas setelah semua bagian digabung, termasuk sandaran miring.
    koordinat = [kursi.matrix_world @ titik.co for titik in kursi.data.vertices]
    tengah_y = (min(v.y for v in koordinat) + max(v.y for v in koordinat)) / 2
    dasar = min(v.z for v in koordinat)
    geser = Matrix.Translation((0, -tengah_y, -dasar))
    kursi.data.transform(geser @ kursi.matrix_world)
    kursi.matrix_world.identity()
    kursi["aset_unplugged"] = "C-04"
    return kursi


def buat_kursi():
    if bpy.context.mode != "OBJECT":
        raise RuntimeError("Pilih Object Mode sebelum menjalankan skrip.")
    tujuan = lokasi_ekspor()
    lama = [obj for obj in bpy.context.scene.objects if obj.get("aset_unplugged") == "C-04"]
    dudukan()
    sandaran()
    sisi_kursi(-1)
    sisi_kursi(1)
    kursi = gabungkan()

    # Ganti hasil sebelumnya setelah geometri kursi baru selesai.
    for objek in lama:
        mesh = objek.data
        bpy.data.objects.remove(objek, do_unlink=True)
        if mesh.users == 0:
            bpy.data.meshes.remove(mesh)
    kursi.name = "Kursi_Tunggu"
    kursi.data.name = kursi.name
    bpy.ops.export_scene.gltf(filepath=str(tujuan), export_format="GLB",
                              use_selection=True, export_yup=True)
    print("Hasil ekspor:", tujuan)


bagian = []
kayu = material("Kayu walnut", (0.31, 0.105, 0.045))
gelap = material("Kayu gelap", (0.092, 0.034, 0.021))
hijau = material("Hijau botol", (0.018, 0.112, 0.095), kasar=0.44)
hijau_tua = material("Hijau tua", (0.011, 0.058, 0.045))
kuningan = material("Kuningan", (0.72, 0.39, 0.115), logam=0.65, kasar=0.36)
buat_kursi()
