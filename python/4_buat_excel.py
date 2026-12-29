"""Susun files/kendali-panen.xlsx. Semua hasil berupa rumus; lembar Cek mencocokkannya dengan hitungan Python."""
from pathlib import Path
import csv, datetime as dt, json
from openpyxl import Workbook
from openpyxl.formatting.rule import CellIsRule, FormulaRule
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter as L
from openpyxl.worksheet.datavalidation import DataValidation

A = Path(__file__).resolve().parents[1]; D = A / "data"
rd = lambda n: list(csv.DictReader(open(D / n, encoding="utf-8"))); R = json.loads((D / "ringkasan.json").read_text(encoding="utf-8"))
blok, harian, mutu, terbit, uji, aturan, besok = (rd(n) for n in ("blok.csv", "harian.csv", "mutu_ancak.csv", "taksasi_terbit.csv", "uji_taksasi_blok.csv", "banding_aturan.csv", "besok.csv"))
panen = [r for r in rd("panen.csv") if r["selesai"] == "True"]
HITAM, KUNING, GRS = "1D1D1B", "FFF1B8", Side(style="thin", color="D5D3CB"); F = "Arial"
wb = Workbook(); wb.remove(wb.active); T = dt.date.fromisoformat


def lembar(n, judul, ket, lebar):
    w = wb.create_sheet(n); w.sheet_view.showGridLines = False
    w["A1"] = judul; w["A1"].font = Font(name=F, size=14, bold=True); w["A2"] = ket; w["A2"].font = Font(name=F, size=10)
    for i, x in enumerate(lebar, 1): w.column_dimensions[L(i)].width = x
    w.page_setup.orientation = "landscape"; w.page_setup.fitToWidth = 1; w.page_setup.fitToHeight = 0; w.sheet_properties.pageSetUpPr.fitToPage = True; return w


def kepala(w, r, n):
    for i, x in enumerate(n, 1):
        c = w.cell(r, i, x); c.font = Font(name=F, size=10, bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=HITAM); c.alignment = Alignment(wrap_text=True, vertical="center")
    w.row_dimensions[r].height = 42


def baris(w, r, v, f={}, isi=(), tebal=False):
    for i, x in enumerate(v, 1):
        c = w.cell(r, i, x); c.border = Border(bottom=GRS); c.font = Font(name=F, size=10, bold=tebal, color="0000FF" if i in isi else "000000"); c.alignment = Alignment(vertical="top", wrap_text=isinstance(x, str) and not x.startswith("="))
        if i in f: c.number_format = f[i]
        if i in isi: c.fill = PatternFill("solid", fgColor=KUNING)


ri = lembar("Ringkasan", "Kendali panen satu afdeling", "Kebun fiktif, catatan panen simulasi Oktober sampai Desember 2025. Hujan harian asli dari NASA POWER. Semua angka di lembar ini rumus.", [62, 16, 70])
be = lembar("Rencana Besok", "Rencana panen besok pagi", "Isi sel kuning setelah sampel sore. Contoh terisi: panen Jumat 2 Januari 2026.", [12, 12, 12, 10, 12, 12, 10, 12, 12, 12, 12, 14])
pa = lembar("Parameter", "Parameter", "Sel kuning boleh diubah. Seluruh buku kerja menghitung ulang.", [44, 14, 92]); kepala(pa, 4, ["Nama", "Nilai", "Dasar"])
P = {}
for i, (k, n, v, d, f) in enumerate([
    ("kg", "Kapasitas pemanen, kg per HK", 1250, "Anggapan kebun fiktif. Pembanding: 1.200 kg per pemanen di Kebun Adolina (Lubis dan Lontoh, Bul. Agrohorti 4(2), 2016)", "#,##0"),
    ("hadir", "Pemanen hadir", 46, "Rata-rata HK harian pada catatan", "0"),
    ("truk", "Muatan truk, t per trip", 8, "Gunung Sari Estate, Bul. Agrohorti 5(3), 2017", "0.0"),
    ("tol", "Toleransi selisih taksasi", .05, "Kebun Rambutan dan Kebun Tinjowan memakai 5% (Bul. Agrohorti 7(3), 2019 dan 6(2), 2018)", "0%"),
    ("z", "Batas salah hitung, kali galat baku", 3, "Tiga galat baku pada jumlah kumulatif", "0.0"),
    ("putar", "Jarak panen paling lama yang diterima, hari", 9, "Rotasi 6/7 berarti tujuh hari; dua hari disediakan untuk hujan", "0"),
    ("butir", "Brondolan tertinggal yang diterima, butir per TBS", 2, "Gunung Sari Estate, Bul. Agrohorti 5(3), 2017", "0.0"),
    ("h1", "Laju kerja saat hujan 5 sampai 20 mm", .85, "Anggapan model, ganti dengan catatan kebun", "0%"),
    ("h2", "Laju kerja saat hujan 20 sampai 40 mm", .60, "Anggapan model, ganti dengan catatan kebun", "0%"),
    ("h3", "Laju kerja saat hujan di atas 40 mm", .35, "Anggapan model, ganti dengan catatan kebun", "0%"),
    ("b1", "Koreksi sampel kemandoran 1", 1, "Biarkan 1 bila kelebihan hitung masih dalam batas", "0.00"),
    ("b2", "Koreksi sampel kemandoran 2", "=ROUND(1/(1+Taksasi!$R$6),2)", "Dari kelebihan hitung kemandoran 2 di lembar Taksasi. Kembalikan ke 1 setelah cara sampelnya dibetulkan", "0.00"),
    ("b3", "Koreksi sampel kemandoran 3", 1, "Biarkan 1 bila kelebihan hitung masih dalam batas", "0.00")], 5):
    baris(pa, i, [n, v, d], {2: f}, () if isinstance(v, str) else (2,)); P[k] = f"Parameter!$B${i}"

bl = lembar("Blok", "Daftar blok", "36 blok fiktif. BJR berarti berat janjang rata-rata.", [10, 10, 12, 12, 10, 10, 10, 10]); kepala(bl, 4, ["Blok", "Kapveld", "Kemandoran", "Tahun tanam", "Luas, ha", "Pokok per ha", "Pokok", "BJR, kg"])
for i, r in enumerate(blok, 5): baris(bl, i, [r["blok"], r["kapveld"], int(r["kemandoran"]), int(r["tahun_tanam"]), float(r["luas_ha"]), int(r["sph"]), int(r["pokok"]), float(r["bjr_kg"])], {5: "0.0", 7: "#,##0", 8: "0.0"})
nb = 4 + len(blok); bl.freeze_panes = "A5"; cari = lambda sel, k: f"INDEX(Blok!${k}$5:${k}${nb},MATCH({sel},Blok!$A$5:$A${nb},0))"

baris(be, 4, ["Hujan, mm", 0], {2: "0"}, (2,)); baris(be, 5, ["Laju kerja", f"=IF(B4<5,1,IF(B4<20,{P['h1']},IF(B4<40,{P['h2']},{P['h3']})))"], {2: "0%"})
baris(be, 6, ["Daya panen, kg", f"={P['hadir']}*{P['kg']}*B5"], {2: "#,##0"})
kepala(be, 8, ["Blok", "Hari sejak panen", "Kemandoran", "Pokok", "Pokok contoh", "Matang terhitung", "AKP", "Taksasi, kg", "Paling rendah, kg", "Paling tinggi, kg", "Kebutuhan HK", "Urutan kerja"])
for i, r in enumerate(besok, 9):
    s = f"A{i}"; kor = f"CHOOSE(C{i},{P['b1']},{P['b2']},{P['b3']})"
    baris(be, i, [r["blok"], int(r["jarak_hari"]), f"={cari(s, 'C')}", f"={cari(s, 'G')}", int(r["pokok_contoh"]), int(r["matang_terhitung"]), f"=IF(E{i}>0,F{i}/E{i}*{kor},0)", f"=G{i}*D{i}*{cari(s, 'H')}",
                  f"=H{i}*MAX(0,1-1.96*SQRT((1-F{i}/E{i})/MAX(1,F{i})))", f"=H{i}*(1+1.96*SQRT((1-F{i}/E{i})/MAX(1,F{i})))", f"=H{i}/({P['kg']}*$B$5)",
                  f'=IF(SUM(H$9:H{i})<=$B$6,"Selesai besok",IF(SUM(H$9:H{i})-H{i}<$B$6,"Selesai sebagian","Hari berikutnya"))'], {4: "#,##0", 7: "0.0%", 8: "#,##0", 9: "#,##0", 10: "#,##0", 11: "0.0"}, (1, 2, 5, 6))
be.add_data_validation(v := DataValidation(type="list", formula1=f"=Blok!$A$5:$A${nb}")); v.add("A9:A14")
baris(be, 15, ["Jumlah", None, None, "=SUM(D9:D14)", "=SUM(E9:E14)", "=SUM(F9:F14)", "=F15/E15", "=SUM(H9:H14)", "=H15*(1-1.96*SQRT((1-G15)/F15))", "=H15*(1+1.96*SQRT((1-G15)/F15))", "=SUM(K9:K14)", None], {4: "#,##0", 7: "0.0%", 8: "#,##0", 9: "#,##0", 10: "#,##0", 11: "0.0"}, tebal=True)
for i, (n, f, z) in enumerate([("Turun besok, kg", "=MIN(H15,B6)", "#,##0"), ("Trip truk", f"=ROUNDUP(B17/1000/{P['truk']},0)", "0"), ("Pemanen kurang untuk menyelesaikan semua blok", f"=MAX(0,ROUNDUP(K15-{P['hadir']},0))", "0")], 17): baris(be, i, [n, f], {2: z})
be.row_dimensions[19].height = 66

ta = lembar("Taksasi", "Taksasi per blok dibanding janjang yang turun", "Satu baris satu putaran panen. Harapan berarti jumlah matang yang seharusnya terhitung pada pokok contoh.", [12, 9, 12, 10, 10, 10, 11, 11, 11, 10, 10, 11, 3, 12, 11, 11, 11, 13, 12, 26])
kepala(ta, 4, ["Tanggal", "Blok", "Kemandoran", "Pokok contoh", "Matang terhitung", "Janjang turun", "Realisasi, kg", "Taksasi, kg", "Selisih", "Harapan", "Ragam", "Lewat toleransi"])
for i, r in enumerate(uji, 5):
    baris(ta, i, [T(r["tanggal"]), r["blok"], int(r["kemandoran"]), int(r["pokok_contoh"]), int(r["matang_terhitung"]), int(r["janjang"]), int(r["kg"]), f"=E{i}/D{i}*{cari(f'B{i}', 'G')}*{cari(f'B{i}', 'H')}", f"=G{i}/H{i}-1", f"=D{i}*F{i}/{cari(f'B{i}', 'G')}", f"=J{i}*(1-F{i}/{cari(f'B{i}', 'G')})", f"=IF(ABS(I{i})>{P['tol']},1,0)"],
          {1: "dd/mm/yy", 6: "#,##0", 7: "#,##0", 8: "#,##0", 9: "0.0%", 10: "0.0", 11: "0.0"})
nt = 4 + len(uji); ta.freeze_panes = "C5"; X = lambda k: f"${k}$5:${k}${nt}"
for j, x in enumerate(["Kemandoran", "Blok", "Terhitung", "Harapan", "Kelebihan hitung", "Kali galat baku", "Tindakan"], 14):
    c = ta.cell(4, j, x); c.font = Font(name=F, size=10, bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=HITAM); c.alignment = Alignment(wrap_text=True, vertical="center")
for k in (1, 2, 3):
    r = 4 + k
    for j, (x, z) in enumerate([(k, "0"), (f"=COUNTIF({X('C')},N{r})", "0"), (f"=SUMIF({X('C')},N{r},{X('E')})", "#,##0"), (f"=SUMIF({X('C')},N{r},{X('J')})", "#,##0"), (f"=P{r}/Q{r}-1", "0.0%"), (f"=(P{r}-Q{r})/SQRT(SUMIF({X('C')},N{r},{X('K')}))", "0.0"),
                                (f'=IF(S{r}>{P["z"]},"Hitung ulang bersama asisten","Teruskan")', "@")], 14):
        c = ta.cell(r, j, x); c.number_format = z; c.font = Font(name=F, size=10); c.border = Border(bottom=GRS)

te = lembar("Taksasi Terbit", "Taksasi dari penelitian yang sudah terbit", "Data asli dari tiga artikel Buletin Agrohorti IPB. Pertanyaannya: salah hitung, atau galat sampel?", [54, 13, 13, 11, 11, 11, 11, 10, 11, 12, 12, 12]); kepala(te, 4, ["Sumber", "Kebun", "Pengamatan", "Pokok contoh", "Tandan terhitung", "Taksasi", "Realisasi", "Satuan", "Selisih", "Galat baku sampel", "Lewat toleransi", "Lewat dua galat baku"])
for i, r in enumerate(terbit, 5): baris(te, i, [r["sumber"], r["kebun"], r["pengamatan"], int(r["pokok_contoh"]), int(r["tandan_terhitung"]), float(r["taksasi"]), float(r["realisasi"]), r["satuan"], f"=G{i}/F{i}-1", f"=SQRT((1-E{i}/D{i})/E{i})", f"=IF(ABS(I{i})>{P['tol']},1,0)", f"=IF(ABS(I{i})>2*J{i},1,0)"], {6: "#,##0.##", 7: "#,##0.##", 9: "0.0%", 10: "0.0%"})

ro = lembar("Rotasi", "Hujan, tenaga, dan jarak panen harian", "Hujan asli dari NASA POWER untuk satu titik di Banyuasin. Hari Minggu tanpa panen.", [12, 11, 9, 12, 12, 11, 13, 3, 12, 9, 11, 11]); kepala(ro, 4, ["Tanggal", "Hujan, mm", "HK", "Laju kerja", "Panen, kg", "Blok dikerjakan", "Blok terlama belum dipanen, hari"])
for i, r in enumerate(harian, 5): baris(ro, i, [T(r["tanggal"]), float(r["hujan_mm"]), int(r["hk"]), f"=IF(C{i}=0,0,IF(B{i}<5,1,IF(B{i}<20,{P['h1']},IF(B{i}<40,{P['h2']},{P['h3']}))))", int(r["panen_kg"]), int(r["blok_dikerjakan"]), int(r["jarak_terlama"])], {1: "dd/mm/yy", 2: "0.0", 4: "0%", 5: "#,##0"})
nr = 4 + len(harian); ro.freeze_panes = "A5"; ro.conditional_formatting.add(f"B5:B{nr}", CellIsRule(operator="greaterThanOrEqual", formula=["20"], fill=PatternFill("solid", bgColor="BFD9F2")))
for j, x in enumerate(["Tanggal selesai", "Blok", "Jarak panen, hari", "Terlambat"], 9):
    c = ro.cell(4, j, x); c.font = Font(name=F, size=10, bold=True, color="FFFFFF"); c.fill = PatternFill("solid", fgColor=HITAM); c.alignment = Alignment(wrap_text=True, vertical="center")
for i, r in enumerate(panen, 5):
    for j, (x, z) in enumerate([(T(r["tanggal"]), "dd/mm/yy"), (r["blok"], "@"), (int(r["jarak_hari"]), "0"), (f"=IF(K{i}>{P['putar']},1,0)", "0")], 9):
        c = ro.cell(i, j, x); c.number_format = z; c.font = Font(name=F, size=10); c.border = Border(bottom=GRS)
np_ = 4 + len(panen)

at = lembar("Aturan", "Tiga aturan setelah hujan lebat", "Setiap aturan dijalankan 20 kali atas hujan yang sama. Kehilangan brondolan mengikuti anggapan model: 9% brondolan lepas tidak terkutip.", [40, 13, 14, 14, 14, 14, 14, 14]); kepala(at, 4, ["Aturan", "Kode", "Jarak panen rata-rata, hari", "Putaran lewat 9 hari", "TBS, t", "Brondolan hilang, t", "HK", "HK tambahan per t brondolan"])
for i, (n, k) in enumerate([("Tanpa penyesuaian", "biasa"), ("Panen susulan hari Minggu bila ada blok lewat 8 hari", "minggu"), ("Enam pemanen tambahan selama lima hari kerja", "tambah")], 5):
    av = lambda c: f"=AVERAGEIF($A$11:$A${10 + len(aturan)},$B{i},{c}$11:{c}${10 + len(aturan)})"
    baris(at, i, [n, k, av("C"), av("D"), av("E"), av("F"), av("G"), None if k == "biasa" else f"=(G{i}-G$5)/(F$5-F{i})"], {3: "0.0", 4: "0%", 5: "#,##0", 6: "0.0", 7: "#,##0", 8: "0"})
kepala(at, 10, ["Aturan", "Ulangan", "Jarak rata-rata, hari", "Putaran lewat 9 hari", "TBS, t", "Brondolan hilang, t", "HK"])
for i, r in enumerate(aturan, 11): baris(at, i, [r["aturan"], int(r["ulangan"]), float(r["jarak_rata"]), float(r["bagian_lewat_9"]), float(r["tbs_t"]), float(r["brondolan_hilang_t"]), int(r["hk"])], {3: "0.0", 4: "0%", 5: "#,##0", 6: "0.0", 7: "#,##0"})

mu = lembar("Mutu Ancak", "Pemeriksaan ancak harian", "Sembilan pemanen per hari, sepuluh TBS per pemanen.", [12, 11, 12, 13, 14, 10, 14, 13]); kepala(mu, 4, ["Tanggal", "Pemanen", "Kemandoran", "TBS diperiksa", "Butir tertinggal", "Mentah", "Kurang matang", "Butir per TBS"])
for i, r in enumerate(mutu, 5): baris(mu, i, [T(r["tanggal"]), r["pemanen"], int(r["kemandoran"]), int(r["tbs_diperiksa"]), int(r["butir_tertinggal"]), int(r["mentah"]), int(r["kurang_matang"]), f"=E{i}/D{i}"], {1: "dd/mm/yy", 8: "0.0"})
nm = 4 + len(mutu); mu.freeze_panes = "A5"; M = lambda k: f"'Mutu Ancak'!${k}$5:${k}${nm}"
pe = lembar("Pemanen", "Ancak siapa yang perlu didatangi", "Batas bawah 95% dipakai supaya satu hari buruk tidak langsung menjadi teguran.", [11, 12, 12, 13, 14, 13, 13, 13, 24]); kepala(pe, 4, ["Pemanen", "Kemandoran", "Kali diperiksa", "TBS diperiksa", "Butir tertinggal", "Butir per TBS", "Simpangan baku", "Batas bawah 95%", "Tindakan"])
nama = sorted({r["pemanen"]: r["kemandoran"] for r in mutu}.items())
for i, (n, k) in enumerate(nama, 5):
    baris(pe, i, [n, int(k), f"=COUNTIF({M('B')},A{i})", f"=SUMIF({M('B')},A{i},{M('D')})", f"=SUMIF({M('B')},A{i},{M('E')})", f"=E{i}/D{i}", f"=SQRT((SUMPRODUCT(({M('B')}=A{i})*{M('H')}^2)-C{i}*F{i}^2)/(C{i}-1))", f"=F{i}-1.96*G{i}/SQRT(C{i})", f'=IF(H{i}>{P["butir"]},"Dampingi di ancak",IF(F{i}>{P["butir"]},"Periksa lagi","Baik"))'], {5: "#,##0", 6: "0.00", 7: "0.00", 8: "0.00"})
ne = 4 + len(nama); pe.freeze_panes = "A5"; pe.conditional_formatting.add(f"A5:I{ne}", FormulaRule(formula=['$I5="Dampingi di ancak"'], fill=PatternFill("solid", bgColor="F9D3CB")))

kepala(ri, 4, ["Pertanyaan", "Jawaban", "Bacaan"]); Q = {}
for i, (k, n, f, z, b) in enumerate([
    ("luas", "Luas afdeling, ha", f"=SUM(Blok!E5:E{nb})", "#,##0.0", ""), ("pokok", "Pokok", f"=SUM(Blok!G5:G{nb})", "#,##0", ""), ("tbs", "TBS tiga bulan, t", f"=SUM(Rotasi!E5:E{nr})/1000", "#,##0", ""),
    ("terbit5", "Penelitian terbit: selisih taksasi yang lewat 5%", f"=SUM('Taksasi Terbit'!K5:K{4 + len(terbit)})", "0", "Dari sembilan pengamatan di tiga kebun"),
    ("terbit2", "Penelitian terbit: selisih yang lewat dua galat baku sampel", f"=SUM('Taksasi Terbit'!L5:L{4 + len(terbit)})", "0", "Tidak satu pun membuktikan salah hitung. Sampelnya terlalu kecil untuk toleransi 5%"),
    ("lewat5", "Afdeling: putaran blok yang lewat toleransi 5%", f"=SUM(Taksasi!L5:L{nt})/COUNT(Taksasi!L5:L{nt})", "0%", "Jangan menegur mandor dari satu blok pada satu hari"),
    ("m2", "Kelebihan hitung kemandoran 2, seluruh putaran digabung", "=Taksasi!R6", "0.0%", "Satu-satunya yang melewati batas tiga galat baku. Dua kemandoran lain sedikit di bawah karena buah terus matang sebelum blok selesai"),
    ("hujan", "Hari hujan 20 mm atau lebih", f'=COUNTIF(Rotasi!B5:B{nr},">=20")', "0", "Dari 92 hari"),
    ("jarak", "Jarak panen rata-rata, hari", f"=AVERAGE(Rotasi!K5:K{np_})", "0.0", "Rotasi 6/7 menghendaki tujuh hari"), ("telat", "Putaran yang lewat sembilan hari", f"=SUM(Rotasi!L5:L{np_})/COUNT(Rotasi!L5:L{np_})", "0%", ""),
    ("minggu", "Panen susulan hari Minggu: brondolan terselamatkan, t", "=Aturan!F5-Aturan!F6", "0.0", "Rata-rata 20 ulangan, menurut anggapan model"), ("hkm", "Panen susulan hari Minggu: tambahan HK", "=Aturan!G6-Aturan!G5", "0", ""),
    ("perlu", "Pemanen yang perlu didampingi di ancak", f'=COUNTIF(Pemanen!I5:I{ne},"Dampingi di ancak")', "0", "Dari 50 pemanen"), ("bagian", "Bagian mereka atas seluruh brondolan tertinggal", f'=SUMIF(Pemanen!I5:I{ne},"Dampingi di ancak",Pemanen!E5:E{ne})/SUM(Pemanen!E5:E{ne})', "0%", "")], 5):
    baris(ri, i, [n, f, b], {2: z}); Q[k] = f"Ringkasan!B{i}"

ce = lembar("Cek", "Pencocokan dengan Python", "Lulus bila selisih relatif di bawah 0,5%.", [58, 14, 14, 12]); kepala(ce, 4, ["Angka", "Buku kerja", "Python", "Hasil"]); a = R["aturan"]
C = [("Luas", Q["luas"], R["luas"]), ("Pokok", Q["pokok"], R["pokok"]), ("TBS, t", Q["tbs"], R["tbs_t"]), ("Terbit lewat 5%", Q["terbit5"], R["terbit"]["lewat5"]), ("Terbit lewat dua galat baku", Q["terbit2"], R["terbit"]["lewat2"]), ("Bagian putaran lewat 5%", Q["lewat5"], R["blok_lewat5"]),
     *[(f"Kelebihan hitung kemandoran {k}", f"Taksasi!R{4 + k}", R["mandor"][k - 1]["lebih"]) for k in (1, 2, 3)], ("Hari hujan lebat", Q["hujan"], R["hujan_lebat"]), ("Jarak panen", Q["jarak"], R["jarak_rata"]), ("Putaran lewat sembilan hari", Q["telat"], R["lewat9"]),
     ("Brondolan hilang tanpa penyesuaian, t", "Aturan!F5", a["biasa"]["brondolan_hilang_t"]), ("Brondolan hilang, susulan Minggu, t", "Aturan!F6", a["minggu"]["brondolan_hilang_t"]), ("Brondolan hilang, tenaga tambahan, t", "Aturan!F7", a["tambah"]["brondolan_hilang_t"]), ("Pemanen perlu didampingi", Q["perlu"], len(R["perlu"])), ("Bagian brondolan", Q["bagian"], R["bagian_butir"])]
for i, (n, f, v) in enumerate(C, 5): baris(ce, i, [n, "=" + f, v, f'=IF(ABS(B{i}-C{i})<=MAX(0.0006,0.005*ABS(C{i})),"Lulus","Periksa")'], {2: "#,##0.000", 3: "#,##0.000"})
baris(ce, 6 + len(C) + 4, ["Lulus semua", f'=COUNTIF(D5:D{4 + len(C)},"Lulus")', len(C), f'=IF(B{10 + len(C)}=C{10 + len(C)},"Lulus","Periksa")'], tebal=True)

wb.move_sheet("Parameter", 1); wb.properties.creator = "Les' Aullian Achmad Argito"; wb.properties.title = "Kendali panen kelapa sawit"
(A / "files").mkdir(exist_ok=True); wb.save(A / "files" / "kendali-panen.xlsx")
print("rumus:", sum(isinstance(c.value, str) and c.value.startswith("=") for w in wb for r in w.iter_rows() for c in r), "lembar:", len(wb.sheetnames))
