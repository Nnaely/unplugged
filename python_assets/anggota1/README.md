# Aset Level 1 (anggota 1)

Lima aset dibuat pakai script Python di Blender, terus diekspor jadi `.glb`
buat diimpor ke Godot 4.7.2 di `godot_project/assets/models/level1/`.
Script `.py` di folder ini bukti aset Python-nya, yang dipakai di game file `.glb`-nya.

Skala semua aset 1 unit = 1 meter.

- `rak_arsip` — rak arsip 1,8 x 0,45 x 2,0 m. Origin tengah bawah.
- `kotak_sekring` — panel listrik dinding, ada pintu, gagang, 3 slot sekring,
  lampu indikator, ventilasi, pipa kabel. Origin tengah bawah, muka panel ke -Y.
  Di Godot posisikan origin di ketinggian pasang panel.
- `sekring` — item sekring kaca dengan tutup logam dan kawat di dalam.
  Ukurannya sengaja dibesarkan (diameter sekitar 0,06 m, tinggi 0,19 m)
  biar gampang dilihat dan diambil pemain. Origin tengah bawah, berdiri vertikal.
- `lampu_plafon` — lampu gantung, kap, bohlam emissive, kabel tarik.
  Origin di titik gantung atas (plafon), badannya menjuntai ke bawah,
  jadi di Godot taruh origin-nya nempel plafon.
- `meja_arsip` — meja kayu 1,4 x 0,7 m, 3 laci, kertas dan buku di atas.
  Origin tengah bawah.

Cara jalanin ulang script-nya di Blender:

```text
blender -b --python nama_aset.py
```

Hasil `.blend` dan `.glb` keluar di `Documents/unplugged-assets` di laptop,
terus `.glb`-nya disalin ke folder model level 1 di repo.
