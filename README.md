# Sistem Manajemen Stok & Transaksi

Aplikasi web sederhana berbasis **Flask** untuk mengelola stok barang
dan transaksi pada toko kelontong. Aplikasi ini menggunakan file
**JSON** sebagai penyimpanan data, serta memanfaatkan **Bootstrap**
untuk tampilan antarmuka.

------------------------------------------------------------------------

## 📌 Fitur Utama

-   **Manajemen Barang**
    -   Tambah barang
    -   Edit barang
    -   Hapus barang
    -   Cari barang berdasarkan SKU atau nama
    -   Tampilkan daftar barang
-   **Manajemen Transaksi**
    -   Tambah transaksi penjualan
    -   Perhitungan subtotal otomatis
    -   Penyimpanan transaksi ke file JSON
    -   Filter transaksi berdasarkan tanggal
-   **Laporan**
    -   Halaman laporan transaksi
    -   Halaman invoice
-   **Teknologi yang Digunakan**
    -   Python 3
    -   Flask Framework
    -   Bootstrap 5
    -   JSON sebagai penyimpanan data
    -   Jinja2 Template Engine

------------------------------------------------------------------------

## 📂 Struktur Folder

    tugas sda/
    │── app.py
    │── program.py
    │── requirements.txt
    │── README.md
    │── REKOMENDENDASI_PENGEMBANGAN.md
    │── data/
    │   ├── barang.json
    │   └── transaksi.json
    │── templates/
    │   ├── base.html
    │   ├── index.html
    │   ├── barang/
    │   ├── transaksi/
    │   └── laporan/
    └── static/
        ├── css/
        └── js/

------------------------------------------------------------------------

## ▶️ Cara Menjalankan Aplikasi

### **1. Clone atau ekstrak folder proyek**

Pastikan berada di direktori proyek:

    cd tugas sda

------------------------------------------------------------------------

## 🪟 **Menjalankan di Windows**

    python -m venv venv
    venv\Scripts\activate
    pip install -r requirements.txt
    python app.py

Aplikasi akan berjalan di:

    http://127.0.0.1:5000/

------------------------------------------------------------------------

## 🐧 **Menjalankan di Linux / WSL**

    python3 -m venv venv
    source venv/bin/activate
    pip install -r requirements.txt
    python3 app.py

Akses di browser:

    http://127.0.0.1:5000/

------------------------------------------------------------------------

## 📈 Catatan Pengembangan (Improvement)

Ke depan aplikasi ini dapat dikembangkan lebih lanjut dengan fitur
seperti integrasi database **MySQL atau PostgreSQL**, sistem **login &
role pengguna**, grafik visualisasi penjualan, pagination daftar barang,
serta dukungan REST API agar dapat terhubung dengan aplikasi mobile.

------------------------------------------------------------------------

## ✨ Penutup

Aplikasi ini dibuat sebagai latihan implementasi struktur data dan
penerapan Flask dalam manajemen stok sederhana. Semoga membantu memahami
alur CRUD, routing Flask, serta pengelolaan data berbasis JSON.

Selamat mencoba! 🎉