const $ = s => document.querySelector(s), R = DATA.R, KUNCI = "panen-1";
const AWAL = () => ({ p: { hadir: 46, hujan: 0, kg: 1250, truk: 8, koreksi: true }, b: DATA.besok.map(d => ({ ...d })) });
let S = AWAL(); try { S = JSON.parse(localStorage.getItem(KUNCI)) || S; } catch { }

$("#masukan").innerHTML = `<label>Pemanen hadir<input type="number" name="hadir" min="1" max="120"></label>
<label>Hujan pagi<select name="hujan"><option value="0">Kering, laju 100%</option><option value="10">5 sampai 20 mm, laju 85%</option><option value="30">20 sampai 40 mm, laju 60%</option><option value="50">Di atas 40 mm, laju 35%</option></select></label>
<label>Kg per HK<input type="number" name="kg" min="300" max="3000" step="50"></label><label>Muatan truk, t<input type="number" name="truk" min="1" max="30" step="0.5"></label>
<label class="cek"><input type="checkbox" name="koreksi">Koreksi sampel kemandoran 2 (kali 0,89)</label>`;
function isi() { for (const [k, v] of Object.entries(S.p)) { const e = $(`[name=${k}]`); e.type == "checkbox" ? e.checked = v : e.value = v; }
  $("#tabel").innerHTML = `<thead><tr><th>Blok<th class="a">Hari sejak panen<th class="a">Pokok contoh<th class="a">Matang terhitung<th class="a">AKP<th class="a">Taksasi, t<th class="a">Rentang 95%, t<th class="a">HK<th>Kemandoran<th>Besok</thead><tbody>` + S.b.map((d, i) =>
    `<tr data-i="${i}"><td><select data-k="blok" aria-label="Blok baris ${i + 1}">${DATA.blok.map(o => `<option${o.blok == d.blok ? " selected" : ""}>${o.blok}`).join("")}</select><td class="a">${d.jarak_hari}<td class="a"><input type="number" min="1" data-k="pokok_contoh" aria-label="Pokok contoh ${d.blok}" value="${d.pokok_contoh}"><td class="a"><input type="number" min="0" data-k="matang_terhitung" aria-label="Matang terhitung ${d.blok}" value="${d.matang_terhitung}"><td class="a"><td class="a"><td class="a"><td class="a"><td><td></tr>`).join("") + `</tbody><tfoot><tr></tr></tfoot>`; hitung(); }
function hitung() {
  const h = hitungRencana(S.p, S.b);
  h.b.forEach((d, i) => { const c = $(`#tabel tr[data-i="${i}"]`).cells; c[4].textContent = pct(d.akp); c[5].textContent = fmt(d.taksasi / 1000, 1); c[6].textContent = `${fmt(d.bawah / 1000, 1)} sampai ${fmt(d.atas / 1000, 1)}`; c[7].textContent = fmt(d.hk, 1); c[8].textContent = d.kemandoran; c[9].textContent = d.status; c[9].className = d.status == "Selesai besok" ? "" : "tunda"; });
  $("#tabel tfoot tr").innerHTML = `<td colspan="5">Jumlah<td class="a">${fmt(h.jum / 1000, 1)}<td class="a">${fmt(h.bawah / 1000, 1)} sampai ${fmt(h.atas / 1000, 1)}<td class="a">${fmt(h.hk, 1)}<td><td>`;
  $("#jawab").innerHTML = `${S.p.hadir} pemanen menurunkan sekitar ${fmt(h.turun / 1000, 1)} t. Pesan ${h.trip} trip truk.` + (h.kurang ? `<small>Masih kurang ${h.kurang} HK untuk menyelesaikan enam blok. Mulai dari blok yang paling lama belum dipanen.</small>` : `<small>Keenam blok selesai. Bila realisasi masih di antara ${fmt(h.bawah / 1000, 1)} dan ${fmt(h.atas / 1000, 1)} t, taksasinya wajar.</small>`);
}
const simpan = () => { try { localStorage.setItem(KUNCI, JSON.stringify(S)); } catch { } };
$("#masukan").oninput = e => { const t = e.target; S.p[t.name] = t.type == "checkbox" ? t.checked : Math.max(+t.min || 0, +t.value || 0); hitung(); simpan(); };
$("#masukan").onsubmit = e => e.preventDefault();
$("#tabel").oninput = e => { const t = e.target, d = S.b[t.closest("tr").dataset.i]; if (t.dataset.k == "blok") d.blok = t.value; else d[t.dataset.k] = Math.max(+t.min, +t.value || 0); if (d.matang_terhitung > d.pokok_contoh) d.matang_terhitung = d.pokok_contoh; hitung(); simpan(); };
$("#cetak").onclick = () => print(); $("#ulang").onclick = () => { S = AWAL(); simpan(); isi(); };
isi();

$("#g1").innerHTML = gTerbit(); $("#g2").innerHTML = gMandor(); $("#g3").innerHTML = gRotasi(); $("#g4").innerHTML = gPemanen();
$("#r1").textContent = `Selama 92 hari ada ${R.hujan_lebat} hari dengan hujan 20 mm atau lebih. Jarak panen yang seharusnya 7 hari menjadi rata-rata ${fmt(R.jarak_rata, 1)} hari, dan ${pct(R.lewat9)} putaran lewat dari 9 hari.`;
$("#a1").textContent = `${R.perlu.length} dari ${R.pemanen} pemanen menghasilkan ${pct(R.bagian_butir)} brondolan tertinggal, padahal hanya ${pct(R.bagian_tbs)} dari TBS yang diperiksa. Garis tegak menunjukkan rentang 95%, jadi satu hari buruk tidak langsung menjadi teguran.`;
const N = { biasa: "Tanpa penyesuaian", minggu: "Panen susulan hari Minggu bila ada blok lewat 8 hari", tambah: "Enam pemanen tambahan selama lima hari kerja" }, o = R.aturan.biasa;
$("#t3").innerHTML = `<thead><tr><th>Setelah hujan lebat<th class="a">Jarak panen, hari<th class="a">Putaran lewat 9 hari<th class="a">Brondolan hilang, t<th class="a">Tambahan HK</thead><tbody>` + Object.entries(R.aturan).map(([k, d]) => `<tr><td>${N[k]}<td class="a">${fmt(d.jarak_rata, 1)}<td class="a">${pct(d.bagian_lewat_9)}<td class="a">${fmt(d.brondolan_hilang_t, 1)}<td class="a">${k == "biasa" ? "0" : fmt(d.hk - o.hk)}`).join("") + "</tbody>";

const tip = $("#tip");
addEventListener("pointermove", e => { const g = e.target.closest?.("[data-tip]"); tip.hidden = !g; if (!g) return; tip.textContent = g.dataset.tip; tip.style.left = Math.min(e.clientX + 14, innerWidth - tip.offsetWidth - 8) + "px"; tip.style.top = Math.max(8, e.clientY - tip.offsetHeight - 12) + "px"; });
if ("serviceWorker" in navigator && location.protocol == "https:") navigator.serviceWorker.register("sw.js");
