# PROMPT INSTRUKSI (REVISI) — Dashboard Streamlit "Customer Shopping Behavior"
## Untuk Divisi Marketing & Customer Retention — UAS Big Data Analytics

Tempel seluruh isi file ini ke Antigravity sebagai instruksi awal (system/task prompt).

---

## 0. Target Audiens Dashboard (PENTING — menentukan arah semua insight)

Dashboard ini dibuat seolah-olah untuk **Divisi Marketing & Customer Retention** sebuah perusahaan e-commerce. Alasan pemilihan divisi ini: dataset punya kolom `Subscription Status`, `Previous Purchases`, `Discount Applied`, `Review Rating`, `Frequency of Purchases` — yaitu variabel-variabel yang secara langsung dipakai divisi ini untuk memutuskan: siapa yang harus ditargetkan campaign, kapan diskon efektif dipakai, dan customer mana yang berisiko churn.

Semua insight dan narasi di dashboard (terutama Tab 4 & 5) HARUS dibingkai sebagai **rekomendasi keputusan bisnis**, bukan sekadar deskripsi statistik. Contoh framing yang benar vs salah:
- Salah: "Rata-rata purchase amount customer Male adalah $X"
- Benar: "Segmen Male dengan kategori Outerwear berkontribusi 18% revenue tapi hanya 9% transaksi -> rekomendasi: bundling promo di kategori ini untuk menaikkan average order value"

## 1. Repository & Struktur Folder Lokal

**Repo GitHub tujuan (sudah dibuat, kosong):**
`https://github.com/Sisilfr/ecommerce_data_warehouse_visualizatiion.git`

**Folder lokal project (VSCode) di Windows:**
```
C:\Users\User\Documents\Cakrawala University\Semester 4\big data analytics\uas-shopping-dashboard
```

**Data sudah tersedia di:**
```
C:\Users\User\Documents\Cakrawala University\Semester 4\big data analytics\uas-shopping-dashboard\data
```
Berisi (semua boleh disimpan, tapi HANYA `customer_shopping_behavior.csv` yang dibaca dashboard):
- `customer_shopping_behavior.csv` <- **satu-satunya sumber data untuk dashboard**
- `dim-cust.csv`, `dim-loc.csv`, `dim-payment.csv`, `dim product.csv`, `dim season.csv`, `dim shipping.csv`, `fact-sales.csv` (dan varian `.txt`-nya) <- ini hasil ekspor dimensi/fakta dari data warehouse, HANYA untuk dokumentasi laporan/PPT (bukti poin 3 & 4), **JANGAN dibaca ulang atau di-join ulang oleh kode Python manapun**.

**Buat struktur folder project berikut di dalam folder lokal di atas:**

```
uas-shopping-dashboard/
├── app.py
├── data/                        # sudah ada, jangan pindahkan filenya
│   └── customer_shopping_behavior.csv
├── utils/
│   ├── __init__.py
│   ├── data_loader.py            # load, cache, cleaning ringan
│   └── insights.py               # fungsi-fungsi penghitung insight bisnis (lihat bagian 4)
├── assets/
│   └── (opsional: logo/ikon untuk header dashboard)
├── requirements.txt
├── .streamlit/
│   └── config.toml
├── .gitignore                    # exclude __pycache__/, .venv/, dsb — TAPI data/*.csv tetap di-commit
└── README.md
```

## 2. Setup Git & Push ke Repo (jalankan di folder project)

Instruksikan Antigravity untuk menyiapkan (atau menuliskan sebagai langkah manual di README) perintah berikut:

```bash
cd "C:\Users\User\Documents\Cakrawala University\Semester 4\big data analytics\uas-shopping-dashboard"
git init
git remote add origin https://github.com/Sisilfr/ecommerce_data_warehouse_visualizatiion.git
git add .
git commit -m "Initial commit: shopping behavior dashboard for marketing & retention insight"
git branch -M main
git push -u origin main
```

Catatan: karena `customer_shopping_behavior.csv` ukurannya sekitar 500KB (jauh di bawah limit GitHub 100MB), aman untuk di-commit langsung, tidak perlu Git LFS.

## 3. Spesifikasi Dashboard — 5 Tab

Gunakan `st.tabs()` dalam satu `app.py`, layout `wide`, filter sidebar global (Category, Season, Gender, Location, Payment Method, Subscription Status) yang memengaruhi semua tab.

### Tab 1: Executive Overview
- KPI cards: Total Revenue, Total Transaksi, Avg Order Value (AOV), Avg Review Rating, % Customer Subscribed
- Revenue trend per Season (bar/line)
- 1 kalimat headline insight otomatis di atas KPI (misal: "Revenue bulan ini didorong oleh kategori X dan musim Y")

### Tab 2: Perilaku & Segmentasi Customer
- Distribusi Category (donut chart)
- AOV berdasarkan Gender x Category (grouped bar)
- Age distribution + Age vs Purchase Amount (scatter dengan trendline)
- Segmentasi loyalitas: cross-tab `Subscription Status` x `Frequency of Purchases` (heatmap) -> dipakai untuk identifikasi target campaign retention

### Tab 3: Revenue & Efektivitas Pembayaran/Diskon
- Revenue per Payment Method (bar, descending)
- AOV: Discount Applied (Yes) vs (No) — grouped bar, ini insight kunci untuk keputusan "diskon efektif atau justru menggerus margin"
- Shipping Type vs Avg Review Rating (bar) — insight untuk keputusan SLA pengiriman
- Revenue per Location, top 10 (horizontal bar)

### Tab 4: Customer Risk & Opportunity Scoring (INTI PREDIKTIF)
Ini tab yang membedakan dashboard ini dari sekadar dashboard deskriptif — buat rule-based scoring (bukan model ML kompleks, tapi logikanya harus jelas dan bisa dijelaskan ke dosen):

- Churn Risk Score per baris customer, dihitung di `utils/insights.py` dengan logika sederhana namun masuk akal, contoh:
  - Skor naik jika: `Frequency of Purchases` jarang (Annually/Quarterly), `Review Rating` rendah (<3), `Subscription Status` = No, `Previous Purchases` rendah
  - Kelompokkan jadi 3 tier: High Risk / Medium Risk / Low Risk
  - Tampilkan: jumlah & % customer per tier, plus tabel top-N customer High Risk (cukup Customer ID, Category favorit, Previous Purchases, Rating — hindari data pribadi berlebihan)
- Discount ROI Indicator: bandingkan AOV & frekuensi antara customer yang dapat diskon vs tidak, per kategori — kasih kesimpulan kategori mana yang "layak" terus dikasih diskon vs kategori mana yang sebaiknya dikurangi diskonnya
- Semua angka di tab ini wajib disertai 1 kalimat rekomendasi aksi (pakai `st.warning`/`st.success`), contoh: "Kategori Jewelry: diskon tidak meningkatkan AOV signifikan -> rekomendasi kurangi alokasi budget diskon di kategori ini, alihkan ke kategori Outerwear yang menunjukkan uplift AOV 22%"

### Tab 5: Kesimpulan & Rekomendasi Strategis
- Ringkasan 5-7 poin insight lintas-tab dalam bentuk card/box (bukan paragraf panjang), format: [Temuan] -> [Rekomendasi untuk Divisi Marketing & Retention]
- Boleh tambahkan simulasi sederhana interaktif (`st.slider`): misal "jika discount rate dinaikkan/diturunkan X%, proyeksi AOV" — cukup pakai regresi linear sederhana antar Discount Applied & Purchase Amount sebagai ilustrasi, JANGAN over-klaim sebagai model prediktif akurat. Beri disclaimer kecil di bawahnya: "Estimasi ilustratif berdasarkan pola historis, bukan model prediksi tervalidasi."

## 4. `utils/insights.py` — Wajib Ada Fungsi Berikut

- `calculate_churn_risk(df)` -> df dengan kolom tambahan `risk_tier`
- `calculate_discount_roi(df)` -> summary per kategori
- `generate_headline_insight(df)` -> string (dipakai di Tab 1)
- `generate_summary_insights(df)` -> list of dict `{finding, recommendation}` (dipakai di Tab 5)

Pisahkan logika perhitungan dari tampilan (`app.py` hanya memanggil fungsi ini dan menampilkan hasilnya) — supaya kalau ditanya dosen soal logika insight, mudah ditunjukkan di file terpisah.

## 5. Requirement Teknis
- `streamlit`, `pandas`, `plotly`, `numpy`, `scikit-learn` (hanya untuk regresi linear sederhana di Tab 5, opsional)
- `@st.cache_data` untuk load CSV
- `st.set_page_config(page_title="Marketing & Retention Insight Dashboard", layout="wide")`
- Tema warna custom via `.streamlit/config.toml`, hindari default biru generik
- Semua tab reaktif terhadap filter sidebar (satu dataframe terfilter dipakai bersama)
- Kalau hasil filter kosong -> `st.warning(...)`, jangan error

## 6. Yang TIDAK Perlu Dikerjakan
- Jangan bikin ulang ETL/Pentaho atau schema SQL
- Jangan koneksi ke MySQL/database apapun
- Jangan baca file dim/fact terpisah di folder `data/` — cukup `customer_shopping_behavior.csv`
- Jangan bikin autentikasi/login

## 7. Setelah Kode Jadi — Deploy
1. Push ke repo GitHub di atas (lihat bagian 2)
2. Buka https://share.streamlit.io -> New app -> pilih repo `Sisilfr/ecommerce_data_warehouse_visualizatiion` -> main file `app.py` -> Deploy
3. Link hasil deploy (`https://<nama-app>.streamlit.app`) dipakai di PPT poin 5 & 6

## 8. Checklist Kelengkapan Project

Sudah selesai:
- [x] Studi kasus, data, ETL (Pentaho), data warehouse (star schema)
- [x] Data joined siap pakai (`customer_shopping_behavior.csv`)
- [x] Repo GitHub sudah dibuat

Masih perlu:
- [ ] Jalankan `streamlit run app.py` lokal, cek semua tab & filter berfungsi
- [ ] Push ke GitHub (perintah di bagian 2)
- [ ] Deploy ke Streamlit Cloud, catat link
- [ ] Screenshot tiap tab dashboard untuk PPT (terutama Tab 4 & 5 sebagai bukti insight yang matang untuk keputusan bisnis)
- [ ] (Opsional) minta dibuatkan diagram ERD star schema untuk slide poin 4
