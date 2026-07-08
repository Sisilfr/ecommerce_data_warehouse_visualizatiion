# E-Commerce Customer Shopping Behavior Dashboard
### 📊 UAS Big Data Analytics — Divisi Marketing & Customer Retention

Dashboard interactive berbasis **Streamlit** ini dirancang khusus untuk **Divisi Marketing & Customer Retention** guna menganalisis perilaku belanja pelanggan (*Customer Shopping Behavior*), mengevaluasi efektivitas diskon, mengelompokkan risiko churn (*Churn Risk Scoring*), serta memberikan rekomendasi bisnis strategis berdasarkan data historis.

---

## 📷 Preview Dashboard

![Dashboard Preview](data/streamlit.jpg)

---

## Link Streamlit : 
```bash
https://customerbehaviorwarehouse.streamlit.app/
```

## 🚀 Fitur Utama Dashboard (5 Tab)

1. **📈 Executive Overview**:
   - Ringkasan KPI performa bisnis: Total Revenue, Jumlah Transaksi, Average Order Value (AOV), Rata-rata Rating Ulasan, dan Subscription Rate.
   - Grafik tren penjualan musiman (Season).
   - Headline insight dinamis otomatis di bagian atas halaman.
2. **👥 Perilaku & Segmentasi**:
   - Distribusi transaksi per kategori produk (donut chart).
   - Perbandingan AOV berdasarkan Gender x Kategori Produk.
   - Analisis korelasi usia terhadap jumlah pembelian (scatter plot dengan OLS trendline).
   - *Loyalty Grid* (Heatmap): Pemetaan Status Langganan vs Frekuensi Pembelian untuk segmentasi target retensi.
3. **💰 Revenue & Promo**:
   - Kontribusi revenue berdasarkan metode pembayaran (descending bar chart).
   - Analisis dampak pemberian diskon terhadap AOV per kategori produk.
   - Evaluasi kepuasan pelanggan terhadap jenis pengiriman (Shipping SLA vs Review Rating).
   - Top 10 wilayah (State) penghasil revenue terbesar.
4. **🎯 Churn & ROI Scoring (Inti Prediktif)**:
   - **Churn Risk Scoring (Rule-based)**: Perhitungan skor risiko churn berdasarkan frekuensi belanja, ulasan produk, status langganan, dan riwayat transaksi. Terbagi menjadi *High Risk*, *Medium Risk*, dan *Low Risk*.
   - **Discount ROI Indicator**: Tabel efektivitas diskon per kategori produk untuk menilai kelayakan pemberian kupon promo secara strategis.
5. **🧠 Kesimpulan & Proyeksi**:
   - Ringkasan 5-7 rekomendasi bisnis otomatis yang dinamis terhadap filter.
   - **Simulasi Proyeksi AOV**: Simulasi interaktif menggunakan **Regresi Linear (Scikit-Learn)** untuk memproyeksikan perubahan AOV ketika proporsi alokasi diskon dinaikkan atau diturunkan.

---

## 📂 Struktur Project

```text
uas-shopping-dashboard/
├── .streamlit/
│   └── config.toml               # Custom styling theme (Sleek Dark Mode)
├── data/
│   └── customer_shopping_behavior.csv  # Sumber data utama
├── utils/
│   ├── __init__.py
│   ├── data_loader.py            # Caching & Cleaning data
│   └── insights.py               # Logika analitik, scoring, & rekomendasi bisnis
├── app.py                        # Tampilan dashboard Streamlit
├── requirements.txt              # Daftar dependensi Python
├── .gitignore                    # Git ignore file
└── README.md                     # Panduan dokumentasi
```

---

## 🛠️ Cara Menjalankan Dashboard Secara Lokal

1. **Clone repositori** ini atau buka folder project di VSCode:
   ```bash
   cd "path/to/your/uas-shopping-dashboard"
   ```

2. **Membuat virtual environment (menggunakan `uv`)**:
   ```bash
   uv venv --python 3.12
   ```

3. **Mengaktifkan virtual environment**:
   - **Windows PowerShell**:
     ```powershell
     .venv\Scripts\activate.ps1
     ```
   - **Windows Command Prompt (cmd)**:
     ```cmd
     .venv\Scripts\activate.bat
     ```

4. **Instalasi dependensi**:
   ```bash
   uv pip install -r requirements.txt
   ```

5. **Menjalankan aplikasi Streamlit**:
   ```bash
   streamlit run app.py
   ```

---

## 🌐 Deploy ke Streamlit Cloud

Untuk mempublikasikan dashboard agar dapat diakses oleh dosen dan tim penguji:
1. Pastikan seluruh file proyek telah di-push ke repositori GitHub tujuan:
   `https://github.com/Sisilfr/ecommerce_data_warehouse_visualizatiion.git`
2. Buka [Streamlit Share](https://share.streamlit.io).
3. Login menggunakan akun GitHub Anda.
4. Klik **New app**, pilih repositori `Sisilfr/ecommerce_data_warehouse_visualizatiion`, pilih branch `main`, dan isi main file path dengan `app.py`.
5. Klik **Deploy!** Catat link `.streamlit.app` yang dihasilkan untuk diletakkan di slide presentasi (PPT).

---

## 📋 Perintah Git & Push ke GitHub

Jalankan perintah berikut di folder root proyek untuk mengunggah kode ke GitHub:
```bash
git init
git remote add origin https://github.com/Sisilfr/ecommerce_data_warehouse_visualizatiion.git
git add .
git commit -m "Initial commit: shopping behavior dashboard for marketing & retention insight"
git branch -M main
git push -u origin main
```

---

## 📐 Arsitektur Data Warehouse (Star Schema)

Berikut adalah diagram relasi entitas (ERD) star schema yang digunakan pada data warehouse proyek ini (berguna untuk bahan slide PPT poin 4):

```mermaid
erDiagram
    FACT_SALES {
        int SaleID PK
        int CustomerID FK
        int ProductID FK
        int LocationID FK
        int SeasonID FK
        int PaymentID FK
        int ShippingID FK
        float PurchaseAmount
        float ReviewRating
        string DiscountApplied
    }

    DIM_CUST {
        int CustomerID PK
        int Age
        string Gender
        string SubscriptionStatus
        int PreviousPurchases
        string FrequencyOfPurchases
    }

    DIM_PRODUCT {
        int ProductID PK
        string ItemPurchased
        string Category
        string Size
        string Color
    }

    DIM_LOC {
        int LocationID PK
        string Location
    }

    DIM_SEASON {
        int SeasonID PK
        string Season
    }

    DIM_PAYMENT {
        int PaymentID PK
        string PaymentMethod
    }

    DIM_SHIPPING {
        int ShippingID PK
        string ShippingType
    }

    FACT_SALES }|--|| DIM_CUST : "CustomerID"
    FACT_SALES }|--|| DIM_PRODUCT : "ProductID"
    FACT_SALES }|--|| DIM_LOC : "LocationID"
    FACT_SALES }|--|| DIM_SEASON : "SeasonID"
    FACT_SALES }|--|| DIM_PAYMENT : "PaymentID"
    FACT_SALES }|--|| DIM_SHIPPING : "ShippingID"
```
