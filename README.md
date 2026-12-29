# Kendali panen kelapa sawit

Alat kerja untuk asisten afdeling: rencana panen besok pagi, uji ketepatan taksasi, rotasi setelah hujan, dan mutu ancak.

**Halaman:** https://lesaullianachmadargito.github.io/oil-palm-harvest-control/

Kebun, blok, pemanen, dan catatan panen fiktif. Hujan harian berasal dari NASA POWER. Sembilan taksasi pembanding berasal dari tiga artikel Buletin Agrohorti IPB.

## Hasil

| Pertanyaan | Jawaban |
|---|---|
| Taksasi terbit yang selisihnya lewat 5% | 5 dari 9 |
| Taksasi terbit yang selisihnya lewat dua galat baku sampel | 0 dari 9 |
| Kelebihan hitung kemandoran 2 setelah semua putaran digabung | 12%, terdeteksi pada minggu kedua |
| Jarak panen rata-rata dengan 17 hari hujan lebat | 9,7 hari |
| Panen susulan hari Minggu, rata-rata 20 ulangan | brondolan hilang 15,9 t menjadi 9,5 t dengan 115 HK tambahan |
| Pemanen yang perlu didampingi | 11 dari 50, dengan 42% brondolan tertinggal |

Laju kerja saat hujan dan bagian brondolan yang tidak terkutip merupakan anggapan model. Ganti dengan catatan kebun sebelum dipakai.

## Isi

- `python/1_uji_taksasi_terbit.py` menguji selisih taksasi terbit terhadap galat sampel.
- `python/2_simulasi_afdeling.py` membuat catatan panen dan membandingkan tiga aturan setelah hujan.
- `python/3_analisis.py` menulis ringkasan dan `data.js`.
- `python/4_buat_excel.py` dan `5_hitung.ps1` menyusun `files/kendali-panen.xlsx`: 11 lembar, 3.389 rumus, 17 angka dicocokkan dengan Python.
- `index.html` memuat lembar rencana yang tetap jalan tanpa sinyal. `laporan.html` dicetak menjadi `files/laporan-panen.pdf`.

## Menjalankan

```
pip install pandas numpy openpyxl
python python/1_uji_taksasi_terbit.py
python python/2_simulasi_afdeling.py
python python/3_analisis.py
python python/4_buat_excel.py
powershell -File python/5_hitung.ps1
```
