[readme_jam_pasir_2d.md](https://github.com/user-attachments/files/36105659/readme_jam_pasir_2d.md)
# Animasi 2D: Jam Pasir (Hourglass)

Proyek UTS Grafika Komputer – Python + Pygame

- Nama: [Isi Nama Kamu]
- NIM: [Isi NIM Kamu]
- Dosen Pengampu: [Isi Nama Dosen Pengampu]

[Tampilan animasi]
*(Silakan ganti bagian ini dengan screenshot hasil program kamu, misalnya `Output-UTS GrafKom.png`)*

## Deskripsi dan Tujuan Animasi

Animasi 2D interaktif yang menampilkan simulasi **Jam Pasir (Hourglass)** yang diletakkan di atas permukaan meja dengan latar belakang ruangan, pantulan bayangan pada permukaan meja, panel informasi status (HUD) bertekstur kayu di pojok kiri atas, serta *dial timer* berjarum di pojok kanan atas.

Animasi berjalan dalam siklus berkelanjutan: pasir di ruang atas perlahan menyusut dan mengalir turun melalui leher jam pasir membentuk tumpukan di ruang bawah, diikuti jeda singkat, lalu jam pasir terangkat dan berputar $180^\circ$ untuk memulai siklus berikutnya.

Tujuan proyek ini adalah menerapkan konsep dasar grafika komputer 2D—meliputi sistem koordinat, algoritma rasterisasi garis dan lingkaran, pembentukan poligon, matriks transformasi geometri 2D, pengaturan *timeline* dan FPS animasi, pemuatan aset gambar, serta komposisi *layer* (*Z-order*)—ke dalam sebuah aplikasi grafika berbasis Python.

## Konsep Grafika Komputer yang Digunakan

| Materi | Penerapan dalam program |
|---|---|
| Sistem koordinat dan objek 2D | Koordinat layar berukuran $800 \times 600$ dengan titik asal di kiri atas, titik pusat jam pasir di `(400, 278)`, serta sistem koordinat lokal dengan titik `(0, 0)` di tengah jam pasir. |
| Algoritma gambar garis | **Bresenham** (`bresenham`) untuk menggambar garis kontur tepi poligon pasir, garis aliran pasir di tengah leher, dan jarum penunjuk waktu pada *dial timer*. |
| Algoritma gambar lingkaran & poligon | **Midpoint Circle** (`midpoint_circle`) untuk lingkaran *dial timer* di pojok kanan atas dan efek percikan kecil saat pasir menumbuk tumpukan. **Poligon** (`glass_region` dan `mound`) untuk membentuk badan pasir di dalam kaca serta tumpukan pasir berbentuk trapesium. |
| Transformasi geometri 2D | Matriks homogen $3 \times 3$ (`translation`, `rotation`, `scaling`, `reflection_y`) yang digabungkan menggunakan `mat_mul` dan diterapkan ke titik koordinat melalui fungsi `transform`. |
| Animasi 2D | Loop *frame* dengan pengaturan target FPS dinamis (10–120 FPS) menggunakan `clock.tick(fps)`, perhitungan selisih waktu `dt`, serta *state machine* dengan tiga fase (`run` $\rightarrow$ `pause` $\rightarrow$ `flip`). |
| Pemodelan dan komposisi objek | Penggabungan objek primitif geometris (poligon pasir, garis Bresenham, lingkaran Midpoint) dengan *imported assets* berformat PNG dari folder `assets/`. |
| Layering dan Z-order | Objek digambar secara berlapis dari belakang ke depan di dalam metode `Hourglass.draw()` sehingga pasir tampak berada di dalam bingkai kaca dan pantulan muncul di permukaan meja. |

## Transformasi dan Teknik Animasi yang Diterapkan

**Transformasi geometri**

- **Translasi (`translation`):** menempatkan jam pasir ke titik pusat `CENTER`, mengangkat jam pasir ke atas saat proses pembalikan (`lift = -60 * sin(pi * u)`), serta menggerakkan butiran pasir turun sepanjang aliran.
- **Rotasi (`rotation`):** memutar jam pasir hingga $180^\circ$ dengan kurva *easing* saat fase `flip`, serta memutar jarum *dial timer* sebesar $360^\circ \times p$ mengikuti progres mengalirnya pasir.
- **Scaling (`scaling`):** menyesuaikan ukuran dasar bingkai (`BASE_SCALE = 0.8`) dan memberikan efek membesar sesaat (`1 + 0.12 * sin(pi * u)`) ketika jam pasir terangkat saat dibalik.
- **Refleksi (`reflection_y`):** mencerminkan koordinat poligon pasir terhadap garis horizontal permukaan meja `TABLE_Y` ($y = 470$) untuk menghasilkan efek pantulan pada meja.

Matriks transformasi utama jam pasir disusun dengan urutan:

```text
M = Translasi(CENTER_X, CENTER_Y + lift) · Rotasi(angle) · Scaling(BASE_SCALE * scale)
```

**Teknik animasi**

- Selisih waktu antar-*frame* (`dt = clock.tick(fps) / 1000.0`) digunakan untuk memperbarui waktu internal `self.t` secara konsisten meskipun nilai FPS diubah.
- *Timeline* animasi dibagi menjadi tiga fase berulang:
  1. `run` ($8,0\text{ detik}$): pasir atas menyusut, aliran pasir aktif, dan tumpukan bawah membesar.
  2. `pause` ($0,6\text{ detik}$): jeda singkat setelah pasir selesai mengalir.
  3. `flip` ($1,6\text{ detik}$): jam pasir terangkat dan berotasi $180^\circ$ menggunakan fungsi *smoothstep easing* (`u * u * (3 - 2 * u)`), lalu mengulang siklus dan menambah penghitung putaran.

**Urutan layer (Z-order, dari belakang ke depan)**

1. Latar belakang ruangan (`background.png`)
2. Permukaan meja (`table.png`)
3. Bayangan / refleksi pasir dan bingkai pada permukaan meja (dibatasi area meja dengan `set_clip`)
4. Badan pasir di ruang atas dan tumpukan pasir di ruang bawah (poligon isi + kontur Bresenham)
5. Aliran pasir di tengah (garis Bresenham, butiran `sand_grain.png`, dan percikan Midpoint Circle)
6. Bingkai kaca jam pasir (`hourglass_frame.png`) di lapisan depan agar pasir terlihat berada di dalam kaca
7. HUD panel informasi bertekstur kayu dan *dial timer* di pojok kanan atas

## Aset

*Imported assets* berupa gambar PNG disimpan di dalam folder `assets/` dan dimuat saat program dijalankan melalui fungsi `load_assets()`:

- `background.png` — gambar latar belakang ruangan
- `table.png` — gambar permukaan meja
- `hourglass_frame.png` — bingkai kaca jam pasir transparan
- `sand_grain.png` — tekstur butiran pasir yang jatuh di aliran tengah
- `wood_texture.png` — tekstur kayu berulang (*tiling*) untuk panel HUD

*(Catatan: Pastikan folder `assets/` berada di direktori yang sama dengan file `uts.py` agar program dapat memuat seluruh aset dengan benar.)*

## Library yang Digunakan

- Python 3.9 atau lebih baru
- [pygame](https://www.pygame.org/) (versi 2.5 atau lebih baru) – digunakan untuk inisialisasi jendela, rendering piksel (`set_at`), pembacaan input keyboard, pemuatan aset gambar, dan pengaturan FPS. Algoritma Bresenham, Midpoint Circle, dan operasi matriks transformasi $3 \times 3$ diimplementasikan secara manual di dalam kode.
- Library bawaan Python: `math`, `os`, `sys`

## Cara Menjalankan Program

1. Unduh atau klon repository ini ke komputer kamu.
2. Pastikan file `uts.py` dan folder `assets/` berada dalam satu folder yang sama.
3. Buka terminal atau editor Python (seperti VS Code atau Thonny) pada folder proyek.
4. Pasang pustaka `pygame` jika belum terpasang:
   ```bash
   pip install pygame
   ```
5. Jalankan program dengan perintah:
   ```bash
   python uts.py
   ```

**Kontrol**

| Tombol | Fungsi |
|---|---|
| `SPASI` | Jeda (*pause*) / lanjutkan animasi |
| `PANAH ATAS` | Menaikkan target FPS (+10, maksimal 120 FPS) |
| `PANAH BAWAH` | Menurunkan target FPS (-10, minimal 10 FPS) |
| `R` | Mengatur ulang (*reset*) animasi dan hitungan putaran ke awal |
| `ESC` | Keluar dari program |

## Struktur Folder

```text
uts.py        (program utama: animasi 2D jam pasir)
README.md     (dokumentasi proyek)
assets/       (kumpulan aset gambar PNG: background, table, hourglass_frame, sand_grain, wood_texture)
```
