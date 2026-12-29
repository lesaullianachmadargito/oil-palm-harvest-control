"""Satu afdeling fiktif, 36 blok, panen Oktober sampai Desember 2025. Hujan harian asli dari NASA POWER.

Pelambatan panen saat hujan, sebaran kematangan buah, dan perilaku pemanen adalah anggapan model, bukan hasil ukur.
"""
from pathlib import Path
import datetime as dt
import numpy as np
import pandas as pd

D = Path(__file__).resolve().parents[1] / "data"
AWAL, HARI = dt.date(2025, 9, 15), 108            # dua minggu pertama hanya pemanasan
CATAT = dt.date(2025, 10, 1)
KG_HK, PEMANEN, HADIR = 1250, 50, .93
BIAS = {1: 1.00, 2: 1.15, 3: .99}                 # penghitung kemandoran 2 memilih baris dekat jalan

h = pd.read_csv(D / "hujan_nasa_power_banyuasin.csv", skiprows=13)
h["tanggal"] = pd.to_datetime(h.YEAR.astype(str) + h.DOY.astype(str).str.zfill(3), format="%Y%j").dt.date
HUJAN = h.set_index("tanggal").PRECTOTCORR
faktor = lambda mm: 1 if mm < 5 else .85 if mm < 20 else .60 if mm < 40 else .35

g = np.random.default_rng(20261230)
blok = []
for k, kv in enumerate("ABCDEF"):
    for j in range(1, 7):
        th = 2008 + (k * 2 + j) % 8; umur = 2025 - th
        luas = round(g.uniform(20.2, 23.4), 1); sph = int(g.integers(129, 139))
        bjr = round(9.5 + .72 * (umur - 5) + g.normal(0, .4), 1); hasil = 20.4 - .20 * abs(umur - 12) + g.normal(0, .8)
        blok.append([f"{kv}{j}", kv, (j + 1) // 2, th, luas, sph, round(luas * sph), bjr, hasil * 1000 / sph / bjr / 365])
blok = pd.DataFrame(blok, columns=["blok", "kapveld", "kemandoran", "tahun_tanam", "luas_ha", "sph", "pokok", "bjr_kg", "laju"])
nB = len(blok); POKOK, LAJU, BJR = (blok[c].to_numpy(float) for c in ("pokok", "laju", "bjr_kg"))
NAMA, MDR = blok.blok.tolist(), blok.kemandoran.tolist()
MM = [float(HUJAN[AWAL + dt.timedelta(days=i)]) for i in range(HARI)]
kode = [f"P{i:02d}" for i in range(1, PEMANEN + 1)]
orang = pd.DataFrame({"pemanen": kode, "kemandoran": [1 + i * 3 // PEMANEN for i in range(PEMANEN)]})
orang["butir_dasar"] = g.gamma(9, 1.25 / 9, PEMANEN)
orang.loc[orang.pemanen.isin(["P05", "P17", "P21", "P29", "P31", "P44"]), "butir_dasar"] = [3.6, 4.4, 3.9, 4.7, 3.4, 4.1]


def jalankan(aturan, seed=7):
    """aturan: 'biasa', 'minggu' (panen susulan hari Minggu), atau 'tambah' (6 orang tambahan setelah hujan lebat)."""
    r = np.random.default_rng(seed); lyr = r.normal(0, 1, (HARI, nB)); poi = r.random((HARI, nB)); hdr = r.binomial(PEMANEN, HADIR, HARI)
    ar = np.zeros(nB); stok = POKOK * LAJU * r.uniform(1, 7, nB)
    terakhir = np.array([-(7 - b // 6) for b in range(nB)]); pos = 0; sisa = np.ones(nB)
    panen, harian, sampel = [], [], []; tambahan = 0
    for i in range(HARI):
        t = AWAL + dt.timedelta(days=i); musim = 1.12 - .22 * i / HARI
        if i % 7 == 0: ar = .55 * ar + .10 * lyr[i]
        stok += POKOK * LAJU * musim * np.exp(ar)
        mm = MM[i]; minggu = t.weekday() == 6; jarak = i - terakhir; telat = jarak.mean()
        if minggu and not (aturan == "minggu" and jarak.max() > 8): 
            harian.append([t, mm, 0, 0, 0, 0, jarak.max(), telat]); continue
        hk = round(hdr[i] * (.6 if minggu else 1))
        if aturan == "tambah":
            if mm >= 20: tambahan = 5
            elif tambahan > 0: hk += 6; tambahan -= 1
        daya = hk * KG_HK * faktor(mm); awal = daya; nblok = 0
        while daya > 0:
            b = pos % nB; jrk = int(i - terakhir[b])
            if (jrk < 7 and nblok >= 6) or jrk < 5: break
            mg = stok[b] * BJR[b]
            if sisa[b] == 1:                       # sampel 5% dihitung sehari sebelumnya
                n = int(round(.05 * POKOK[b])); rapat = stok[b] / POKOK[b]
                c = np.random.default_rng(seed * 1000 + i * nB + b).binomial(n, min(.95, rapat * BIAS[MDR[b]]))
                sampel.append([t, NAMA[b], n, c])
            ambil = min(mg, daya); f = ambil / mg if mg else 1; daya -= ambil; nblok += 1
            panen.append([t, NAMA[b], jrk, round(f * stok[b]), round(ambil), f >= .999])
            stok[b] *= 1 - f
            if f >= .999: terakhir[b] = i; sisa[b] = 1; pos += 1
            else: sisa[b] = 0
        harian.append([t, mm, hk, round(awal), round(awal - daya), nblok, jarak.max(), telat])
    jalankan.akhir = (stok + 2 * POKOK * LAJU * .90, terakhir, pos)
    kol = ["tanggal", "hujan_mm", "hk", "daya_kg", "panen_kg", "blok_dikerjakan", "jarak_terlama", "jarak_rata"]
    return pd.DataFrame(panen, columns=["tanggal", "blok", "jarak_hari", "janjang", "kg", "selesai"]), pd.DataFrame(harian, columns=kol), pd.DataFrame(sampel, columns=["tanggal", "blok", "pokok_contoh", "matang_terhitung"])


def brondolan(p):
    """Brondolan lepas naik bersama jarak panen; sebagian tidak terkutip."""
    lepas = .020 + .007 * (p.jarak_hari - 7).clip(lower=0) + .002 * (p.jarak_hari - 7).clip(upper=0)
    return p.kg * lepas, p.kg * lepas * .09


banding = []
for a in ("biasa", "minggu", "tambah"):
    for s in range(1, 21):
        p, d, _ = jalankan(a, s); p = p[p.tanggal >= CATAT]; d = d[d.tanggal >= CATAT]; q = p[p.selesai]
        _, hilang = brondolan(p)
        banding.append([a, s, q.jarak_hari.mean(), (q.jarak_hari > 9).mean(), q.jarak_hari.max(), p.kg.sum() / 1000, hilang.sum() / 1000, d.hk.sum()])
banding = pd.DataFrame(banding, columns=["aturan", "ulangan", "jarak_rata", "bagian_lewat_9", "jarak_max", "tbs_t", "brondolan_hilang_t", "hk"])
banding.round(4).to_csv(D / "banding_aturan.csv", index=False)

p, d, s = jalankan("biasa", 7)
stok, akhir, pos = jalankan.akhir                  # sampel sore 1 Januari untuk panen Jumat 2 Januari 2026
urut = [(pos + j) % nB for j in range(6)]; n = [int(round(.05 * POKOK[b])) for b in urut]
pd.DataFrame({"blok": [NAMA[b] for b in urut], "jarak_hari": [HARI + 1 - int(akhir[b]) for b in urut], "pokok_contoh": n,
              "matang_terhitung": [int(np.random.default_rng(90 + b).binomial(k, min(.95, stok[b] / POKOK[b] * BIAS[MDR[b]]))) for b, k in zip(urut, n)]}).to_csv(D / "besok.csv", index=False)
p, d, s = (x[x.tanggal >= CATAT].reset_index(drop=True) for x in (p, d, s))
blok.drop(columns="laju").to_csv(D / "blok.csv", index=False)
p.to_csv(D / "panen.csv", index=False); d.round(2).to_csv(D / "harian.csv", index=False); s.to_csv(D / "sampel_akp.csv", index=False)

cek = []
for t in d.tanggal[d.hk > 0]:
    jr = p[p.tanggal == t].jarak_hari.mean()
    for i in g.choice(PEMANEN, 9, replace=False):
        o = orang.iloc[i]; lam = o.butir_dasar * (1 + .10 * max(0, jr - 7)); m = g.gamma(2.2, lam / 2.2, 10)
        mentah = g.binomial(10, .003); kurang = g.binomial(10 - mentah, .028); cek.append([t, o.pemanen, o.kemandoran, 10, int(g.poisson(m).sum()), mentah, kurang])
pd.DataFrame(cek, columns=["tanggal", "pemanen", "kemandoran", "tbs_diperiksa", "butir_tertinggal", "mentah", "kurang_matang"]).to_csv(D / "mutu_ancak.csv", index=False)

print(blok[["luas_ha", "pokok"]].sum(), "TBS", p.kg.sum() / 1000, "t/ha/th", p.kg.sum() / 1000 / blok.luas_ha.sum() * 365 / 92)
print(d[d.hk > 0][["hk", "panen_kg", "blok_dikerjakan", "jarak_rata"]].describe().round(1)); print("hari hujan >=20:", (d.hujan_mm >= 20).sum(), "hari <1:", (d.hujan_mm < 1).sum(), d.hujan_mm.sum())
print(banding.groupby("aturan").mean(numeric_only=True).round(3).to_string()); print(p[p.selesai].jarak_hari.value_counts().sort_index().to_dict())
