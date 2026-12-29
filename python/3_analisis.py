"""Tiga pertanyaan asisten: taksasi mana yang salah hitung, kapan rotasi mundur, dan ancak siapa yang perlu didatangi."""
from pathlib import Path
import json
import numpy as np
import pandas as pd

A = Path(__file__).resolve().parents[1]; D = A / "data"
blok, panen, harian, sampel, mutu, banding = (pd.read_csv(D / f"{n}.csv") for n in ("blok", "panen", "harian", "sampel_akp", "mutu_ancak", "banding_aturan"))
terbit = pd.read_csv(D / "uji_taksasi_terbit.csv")

# 1. Taksasi: satu putaran panen per blok, sampel dibandingkan dengan janjang yang benar-benar turun
panen["putaran"] = panen.sort_values("tanggal", kind="stable").groupby("blok").selesai.transform(lambda s: s.astype(int).shift(fill_value=0).cumsum())
real = panen.groupby(["blok", "putaran"]).agg(mulai=("tanggal", "min"), janjang=("janjang", "sum"), kg=("kg", "sum"), selesai=("selesai", "any")).reset_index()
t = sampel.merge(real, left_on=["blok", "tanggal"], right_on=["blok", "mulai"]).query("selesai").merge(blok[["blok", "kemandoran", "pokok", "bjr_kg"]], on="blok")
t["taksasi_kg"] = t.matang_terhitung / t.pokok_contoh * t.pokok * t.bjr_kg
t["selisih"] = t.kg / t.taksasi_kg - 1
t["harapan"] = t.pokok_contoh * t.janjang / t.pokok
t["ragam"] = t.harapan * (1 - t.janjang / t.pokok)
t.round(4).to_csv(D / "uji_taksasi_blok.csv", index=False)
g = t.groupby("kemandoran").agg(blok=("blok", "size"), terhitung=("matang_terhitung", "sum"), harapan=("harapan", "sum"), ragam=("ragam", "sum"), taksasi=("taksasi_kg", "sum"), kg=("kg", "sum")).reset_index()
g["lebih"] = g.terhitung / g.harapan - 1; g["z"] = (g.terhitung - g.harapan) / np.sqrt(g.ragam)
t["minggu"] = (pd.to_datetime(t.tanggal) - pd.Timestamp("2025-10-01")).dt.days // 7 + 1
w = t.groupby(["kemandoran", "minggu"])[["matang_terhitung", "harapan", "ragam"]].sum().reset_index()
w["z"] = (w.matang_terhitung - w.harapan) / np.sqrt(w.ragam); w["kum"] = w.groupby("kemandoran").matang_terhitung.cumsum(); w["zkum"] = (w.kum - w.groupby("kemandoran").harapan.cumsum()) / np.sqrt(w.groupby("kemandoran").ragam.cumsum())
ketahuan = {int(k): next((i + 1 for i in range(len(x)) if (x.zkum.to_numpy()[i:] > 3).all()), None) for k, x in w.groupby("kemandoran")}

# 2. Rotasi: hari hujan lebat, jarak panen, dan tiga aturan atas hujan yang sama
q = panen[panen.selesai]
b = banding.groupby("aturan").mean(numeric_only=True)
s = banding.pivot(index="ulangan", columns="aturan", values="brondolan_hilang_t")

# 3. Mutu ancak: butir tertinggal per TBS; batas 2 butir per TBS (Gunung Sari Estate)
m = mutu.groupby(["pemanen", "kemandoran"]).agg(cek=("tanggal", "size"), tbs=("tbs_diperiksa", "sum"), butir=("butir_tertinggal", "sum"), mentah=("mentah", "sum"), kurang=("kurang_matang", "sum")).reset_index()
m["per_tbs"] = m.butir / m.tbs
sd = mutu.assign(r=mutu.butir_tertinggal / mutu.tbs_diperiksa).groupby("pemanen").r.std().rename("sd"); m = m.merge(sd, on="pemanen")
m["bawah"] = m.per_tbs - 1.96 * m.sd / np.sqrt(m.cek); m["perlu"] = m.bawah > 2
m = m.sort_values("per_tbs", ascending=False); m.round(3).to_csv(D / "ringkas_pemanen.csv", index=False)

R = {
 "luas": round(blok.luas_ha.sum(), 1), "pokok": int(blok.pokok.sum()), "blok": len(blok), "pemanen": m.pemanen.nunique(), "tbs_t": round(panen.kg.sum() / 1000), "hari_panen": int((harian.hk > 0).sum()),
 "terbit": {"n": len(terbit), "lewat5": int(terbit.lewat_5_persen.sum()), "lewat2": int(terbit.lewat_2_galat.sum())},
 "blok_uji": len(t), "blok_lewat5": round((t.selisih.abs() > .05).mean(), 3), "sampel_tengah": int(t.matang_terhitung.median()), "galat_tengah": round(float(np.sqrt(t.ragam).div(t.harapan).median()), 3),
 "mandor": g.round(3).to_dict("records"), "ketahuan_minggu_ke": ketahuan,
 "hujan_lebat": int((harian.hujan_mm >= 20).sum()), "jarak_rata": round(q.jarak_hari.mean(), 1), "lewat9": round((q.jarak_hari > 9).mean(), 3), "jarak_max": int(q.jarak_hari.max()),
 "aturan": b.round(3).to_dict("index"), "menang": {k: int((s[k] < s.biasa).sum()) for k in ("minggu", "tambah")},
 "perlu": m[m.perlu].pemanen.tolist(), "bagian_butir": round(m[m.perlu].butir.sum() / m.butir.sum(), 3), "bagian_tbs": round(m[m.perlu].tbs.sum() / m.tbs.sum(), 3), "rata_butir": round(m.butir.sum() / m.tbs.sum(), 2), "cek": len(mutu),
 "tbs_cek": int(m.tbs.sum()), "mentah": round(m.mentah.sum() / m.tbs.sum(), 4), "kurang": round(m.kurang.sum() / m.tbs.sum(), 4)}
(D / "ringkasan.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
web = {"R": R, "blok": blok.to_dict("records"), "harian": harian.to_dict("records"), "terbit": terbit.drop(columns="catatan").to_dict("records"), "minggu": w.round(3).to_dict("records"), "pemanen": m.round(3).to_dict("records"),
       "besok": pd.read_csv(D / "besok.csv").to_dict("records"), "ulangan": banding.round(3).to_dict("records")}
(A / "data.js").write_text("const DATA=" + json.dumps(web, separators=(",", ":"), default=lambda x: x.item()) + ";\n", encoding="utf-8")
print(json.dumps(R, indent=1)); print(m.head(12).round(2).to_string())
