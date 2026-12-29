// Grafik SVG yang dipakai halaman web dan laporan cetak
const T = "#1d1d1b", BIRU = "#1d5fa8", MERAH = "#c8321e", ABU = "#8d8b84", KISI = "#dedcd4";
const fmt = (x, d = 0) => Number(x).toLocaleString("id-ID", { minimumFractionDigits: d, maximumFractionDigits: d });
const pct = (x, d = 0) => fmt(x * 100, d) + "%";
const BLN = ["Jan", "Feb", "Mar", "Apr", "Mei", "Jun", "Jul", "Agu", "Sep", "Okt", "Nov", "Des"];
const tgl = s => { const [y, m, d] = s.split("-"); return `${+d} ${BLN[m - 1]}`; };
const el = (t, a, isi = "") => `<${t} ${Object.entries(a).map(([k, v]) => `${k}="${v}"`).join(" ")}>${isi}</${t}>`;
const teks = (x, y, s, a = {}) => el("text", { x, y, ...a }, s);
const bungkus = (w, h, judul, isi) => `<svg viewBox="0 0 ${w} ${h}" role="img" aria-label="${judul}">${isi}</svg>`;

function gTerbit() {
  const W = 640, k = 172, r = 14, x = v => k + (v + .75) / 1.5 * (W - k - r), b = 32; let s = "";
  s += el("rect", { x: x(-.05), y: 26, width: x(.05) - x(-.05), height: DATA.terbit.length * b + 4, fill: "#ffe48a" });
  [-.6, -.3, 0, .3, .6].forEach(v => { s += el("line", { x1: x(v), x2: x(v), y1: 26, y2: 30 + DATA.terbit.length * b, stroke: v ? KISI : T }) + teks(x(v), 50 + DATA.terbit.length * b, (v > 0 ? "+" : "") + pct(v), { "text-anchor": "middle" }); });
  s += teks(x(0), 16, "toleransi 5%", { "text-anchor": "middle", class: "k" });
  DATA.terbit.forEach((d, i) => { const y = 44 + i * b, g = 2 * d.galat_baku;
    s += `<g data-tip="${d.kebun}, ${d.pengamatan}: selisih ${pct(d.selisih, 1)}, dua galat baku ${pct(g)}. ${d.tandan_terhitung} tandan matang dari ${d.pokok_contoh} pokok contoh"><rect x="0" y="${y - b / 2}" width="${W}" height="${b}" fill="transparent"/>` +
      teks(0, y + 5, `${d.kebun}, ${d.pengamatan}`, { class: "k" }) + el("line", { x1: x(-g), x2: x(g), y1: y, y2: y, stroke: ABU, "stroke-width": 6, "stroke-linecap": "round", opacity: .55 }) +
      el("circle", { cx: x(d.selisih), cy: y, r: 6, fill: T, stroke: "#fff", "stroke-width": 2 }) + "</g>"; });
  return bungkus(W, 60 + DATA.terbit.length * b, "Selisih sembilan taksasi terbit dibanding dua galat baku sampel", s);
}

function gMandor() {
  const W = 640, H = 330, k = 34, r = 118, m = [...new Set(DATA.minggu.map(d => d.minggu))], x = i => k + i / (m.length - 1) * (W - k - r), y = v => 18 + (10 - v) / 15 * (H - 56); let s = "";
  [-5, 0, 5, 10].forEach(v => s += el("line", { x1: k, x2: W - r, y1: y(v), y2: y(v), stroke: v ? KISI : T }) + teks(k - 8, y(v) + 5, v, { "text-anchor": "end" }));
  s += el("line", { x1: k, x2: W - r, y1: y(3), y2: y(3), stroke: MERAH, "stroke-dasharray": "5 4", "stroke-width": 1.5 }) + teks(W - r - 4, y(3) + 17, "batas tiga galat baku", { "text-anchor": "end" });
  m.forEach((w, i) => { if (i % 3 == 0) s += teks(x(i), H - 12, "minggu " + w, { "text-anchor": i ? "middle" : "start" }); });
  [1, 3, 2].forEach(n => { const d = DATA.minggu.filter(e => e.kemandoran == n), c = n == 2 ? MERAH : ABU;
    s += el("polyline", { points: d.map((e, i) => `${x(i)},${y(e.zkum)}`).join(" "), fill: "none", stroke: c, "stroke-width": n == 2 ? 3 : 2 });
    d.forEach((e, i) => s += `<g data-tip="Kemandoran ${n}, minggu ${i + 1}: ${fmt(e.zkum, 1)} kali galat baku"><circle cx="${x(i)}" cy="${y(e.zkum)}" r="11" fill="transparent"/><circle cx="${x(i)}" cy="${y(e.zkum)}" r="${n == 2 ? 4 : 2.5}" fill="${c}"/></g>`);
    s += teks(W - r + 10, y(d.at(-1).zkum) + 5, "Kemandoran " + n, { class: "k" }); });
  return bungkus(W, H, "Kelebihan hitung kumulatif tiap kemandoran", s);
}

function gRotasi() {
  const W = 1180, k = 40, r = 10, n = DATA.harian.length, l = (W - k - r) / n, x = i => k + i * l, h1 = 130, a2 = 200, h2 = 130, M = 70, ym = v => 24 + h1 - Math.min(v, M) / M * h1, yj = v => a2 + h2 - v / 16 * h2; let s = "";
  s += teks(k, 14, "Hujan harian, mm", { class: "k" }) + teks(k, a2 - 10, "Umur blok yang paling lama belum dipanen, hari", { class: "k" });
  [0, 20, 40, 60].forEach(v => s += el("line", { x1: k, x2: W - r, y1: ym(v), y2: ym(v), stroke: v ? KISI : T }) + teks(k - 8, ym(v) + 5, v, { "text-anchor": "end" }));
  [0, 7, 14].forEach(v => s += el("line", { x1: k, x2: W - r, y1: yj(v), y2: yj(v), stroke: v == 7 ? T : KISI, "stroke-dasharray": v == 7 ? "5 4" : "0" }) + teks(k - 8, yj(v) + 5, v, { "text-anchor": "end" }));
  DATA.harian.forEach((d, i) => { const lebat = d.hujan_mm >= 20; s += el("rect", { x: x(i) + 1, y: ym(d.hujan_mm), width: l - 2, height: Math.max(.5, 24 + h1 - ym(d.hujan_mm)), fill: lebat ? BIRU : "#a9c6e6" }); if (d.tanggal.endsWith("-01")) s += teks(x(i), a2 + h2 + 22, tgl(d.tanggal)); });
  s += el("polyline", { points: DATA.harian.map((d, i) => `${x(i) + l / 2},${yj(d.jarak_terlama)}`).join(" "), fill: "none", stroke: T, "stroke-width": 2.5 });
  DATA.harian.forEach((d, i) => s += `<rect data-tip="${tgl(d.tanggal)}: hujan ${fmt(d.hujan_mm, 1)} mm, ${d.hk} HK, ${fmt(d.panen_kg / 1000, 1)} t, blok terlama ${d.jarak_terlama} hari" x="${x(i)}" y="20" width="${l}" height="${a2 + h2 - 20}" fill="transparent"/>`);
  return bungkus(W, a2 + h2 + 30, "Hujan harian dan umur blok terlama", s);
}

function gPemanen() {
  const P = DATA.pemanen, W = 1180, H = 300, k = 40, l = (W - k - 8) / P.length, y = v => 16 + (7 - v) / 7 * (H - 62); let s = "";
  [0, 2, 4, 6].forEach(v => s += el("line", { x1: k, x2: W - 8, y1: y(v), y2: y(v), stroke: v == 2 ? MERAH : v ? KISI : T, "stroke-dasharray": v == 2 ? "5 4" : "0", "stroke-width": v == 2 ? 1.5 : 1 }) + teks(k - 8, y(v) + 5, v, { "text-anchor": "end" }));
  s += teks(W - 8, y(2) - 8, "batas 2 butir per TBS", { "text-anchor": "end" });
  P.forEach((d, i) => { const X = k + i * l + l / 2, c = d.perlu ? MERAH : ABU;
    s += `<g data-tip="${d.pemanen}, kemandoran ${d.kemandoran}: ${fmt(d.per_tbs, 1)} butir per TBS dari ${d.cek} kali periksa, batas bawah ${fmt(d.bawah, 1)}"><rect x="${X - l / 2}" y="10" width="${l}" height="${H - 20}" fill="transparent"/>` +
      el("line", { x1: X, x2: X, y1: y(d.bawah), y2: y(2 * d.per_tbs - d.bawah), stroke: c, "stroke-width": 3, opacity: .5 }) + el("circle", { cx: X, cy: y(d.per_tbs), r: 5.5, fill: c }) + (d.perlu ? teks(X, H - 18, d.pemanen.slice(1), { "text-anchor": "middle", class: "k" }) : "") + "</g>"; });
  s += teks(k, H + 5, "Nomor pemanen yang perlu didampingi");
  return bungkus(W, H + 10, "Brondolan tertinggal per TBS untuk setiap pemanen", s);
}

function hitungRencana(p, baris) {
  const laju = p.hujan < 5 ? 1 : p.hujan < 20 ? .85 : p.hujan < 40 ? .6 : .35, daya = p.hadir * p.kg * laju; let jum = 0;
  const b = baris.map(d => { const o = DATA.blok.find(e => e.blok == d.blok), n = +d.pokok_contoh, c = +d.matang_terhitung, kor = p.koreksi && o.kemandoran == 2 ? .89 : 1, akp = n ? c / n * kor : 0, kg = akp * o.pokok * o.bjr_kg, g = 1.96 * Math.sqrt(Math.max(0, 1 - c / n) / Math.max(1, c)), awal = jum; jum += kg;
    return { ...d, ...o, akp, taksasi: kg, bawah: kg * Math.max(0, 1 - g), atas: kg * (1 + g), hk: kg / (p.kg * laju), status: jum <= daya ? "Selesai besok" : awal < daya ? "Selesai sebagian" : "Hari berikutnya" }; });
  const n = b.reduce((a, d) => a + +d.pokok_contoh, 0), c = b.reduce((a, d) => a + +d.matang_terhitung, 0), g = 1.96 * Math.sqrt((1 - c / n) / c), hk = jum / (p.kg * laju), turun = Math.min(jum, daya);
  return { b, laju, daya, jum, bawah: jum * (1 - g), atas: jum * (1 + g), hk, turun, trip: Math.ceil(turun / 1000 / p.truk), kurang: Math.max(0, Math.ceil(hk - p.hadir)) };
}
