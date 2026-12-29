"""Apakah selisih taksasi yang diterbitkan benar salah hitung, atau hanya galat sampel?

Bila n tandan matang terhitung dari N pokok contoh (p = n/N), galat baku relatifnya sqrt((1 - p) / n).
Ragam bobot tandan dan timbangan belum dihitung, jadi galat sebenarnya sedikit lebih besar.
"""
from pathlib import Path
import numpy as np
import pandas as pd

D = Path(__file__).resolve().parents[1] / "data"
t = pd.read_csv(D / "taksasi_terbit.csv")
p = t.tandan_terhitung / t.pokok_contoh
t["selisih"] = t.realisasi / t.taksasi - 1
t["galat_baku"] = np.sqrt((1 - p) / t.tandan_terhitung)
t["kali_galat"] = t.selisih / t.galat_baku
t["lewat_5_persen"] = t.selisih.abs() > .05
t["lewat_2_galat"] = t.kali_galat.abs() > 2
t.round(4).to_csv(D / "uji_taksasi_terbit.csv", index=False)
print(t[["kebun", "pengamatan", "tandan_terhitung", "selisih", "galat_baku", "kali_galat", "lewat_5_persen", "lewat_2_galat"]].round(3).to_string())
print("lewat 5%:", t.lewat_5_persen.sum(), "| lewat 2 galat:", t.lewat_2_galat.sum(), "dari", len(t))
a = t[t.kebun == "Adolina"]; n = a.tandan_terhitung.sum(); q = n / a.pokok_contoh.sum()
print("Adolina gabungan: selisih %.3f galat %.3f" % (a.realisasi.sum() / a.taksasi.sum() - 1, np.sqrt((1 - q) / n)))
for g in (.05, .10, .15): print("butuh tandan untuk 95%% dalam +-%d%%: %d" % (g * 100, round((1.96 / g) ** 2 * .82)))
