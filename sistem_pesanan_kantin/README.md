# KantinKu — Sistem Pengelolaan Pesanan Kantin

Aplikasi web praktikum berbasis **Python Flask, HTML, CSS, JavaScript, dan MySQL**. Struktur project mengikuti contoh aplikasi dosen (`app.py`, `templates/`, `static/`, `database/`, `.env.example`, `requirements.txt`, dan `README.md`), sedangkan alur dan datanya disesuaikan dengan prototype Sistem Pengelolaan Pesanan Kantin.

## Fitur yang tersedia

### Penjual
- Login penjual.
- Dashboard: ringkasan jumlah pesanan berdasarkan status dan pendapatan hari ini.
- Daftar pesanan: pencarian, filter status, urutan waktu masuk, dan detail.
- Detail pesanan: daftar item, jumlah, subtotal, total, serta informasi pembayaran.
- Konfirmasi pembayaran: metode tunai/QRIS dan status menunggu/berhasil/gagal.
- Proses pesanan: dibayar → diproses → siap diambil → selesai.
- Kelola menu: tambah, ubah nama/harga/stok, dan hapus jika belum terhubung ke transaksi.
- Laporan: pendapatan pembayaran berhasil, jumlah transaksi, metode pembayaran, menu terlaris, dan jumlah pesanan per jam.

### Mahasiswa
- Login dan pendaftaran akun.
- Beranda dan pencarian menu, detail menu, harga, penjual, dan stok.
- Keranjang: tambah, ubah jumlah, dan hapus item.
- Checkout dengan pilihan tunai atau QRIS.
- Status pesanan dan informasi pembayaran.
- Informasi pengambilan dengan nomor pesanan.
- Profil dan riwayat pesanan.

Keranjang disimpan sementara pada session aplikasi, sehingga tidak menambah tabel di luar enam tabel pada SQL project. Satu pesanan saat ini dibatasi berasal dari satu penjual, sesuai relasi `PESANAN.id_penjual`.

## Struktur folder

```text
sistem_pesanan_kantin/
├── app.py
├── requirements.txt
├── .env.example
├── .gitignore
├── README.md
├── DOKUMENTASI_PROJECT.md
├── database/
│   └── sistem_pesanan_kantin.sql
├── templates/
│   ├── base.html
│   ├── auth.html
│   ├── seller_dashboard.html
│   ├── order_table.html
│   ├── orders.html
│   ├── order_detail.html
│   ├── manage_menu.html
│   ├── reports.html
│   ├── student_home.html
│   ├── menu_detail.html
│   ├── cart.html
│   ├── checkout.html
│   ├── student_order.html
│   ├── profile.html
│   ├── history.html
│   └── error.html
└── static/
    ├── css/style.css
    ├── js/script.js
    └── images/
```

## 1. Siapkan database di MySQL Workbench

1. Jalankan MySQL Server dan buka MySQL Workbench.
2. Pilih **File → Open SQL Script**.
3. Buka `database/sistem_pesanan_kantin.sql`.
4. Jalankan script dengan tombol petir (Execute).
5. Refresh bagian Schemas dan pastikan `sistem_pesanan_kantin` muncul.
6. Periksa data awal dengan:

```sql
USE sistem_pesanan_kantin;
SHOW TABLES;
SELECT * FROM PENJUAL;
SELECT * FROM MAHASISWA;
SELECT * FROM MENU;
```

SQL project menggunakan enam tabel: `PENJUAL`, `MAHASISWA`, `MENU`, `PESANAN`, `DETAIL_PESANAN`, dan `PEMBAYARAN`.

## 2. Siapkan Python di VS Code

Buka folder `sistem_pesanan_kantin` di Visual Studio Code, kemudian buka terminal pada folder tersebut.

Windows:

```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

Jika perintah `python` tidak dikenali, coba `py`.

## 3. Atur koneksi MySQL

Salin `.env.example` menjadi file baru bernama `.env`, lalu sesuaikan dengan akun MySQL lokal:

```text
DB_HOST=localhost
DB_PORT=3306
DB_USER=root
DB_PASSWORD=
DB_NAME=sistem_pesanan_kantin
SECRET_KEY=ganti-dengan-kunci-acak-lokal
```

Jangan membagikan file `.env` karena berisi kredensial lokal.

## 4. Jalankan website

Pastikan MySQL Server aktif dan virtual environment sudah aktif. Jalankan:

```bash
python app.py
```

Buka alamat berikut pada browser: <http://127.0.0.1:5000/>

## 5. Akun demo

Data contoh yang disediakan pada SQL:

- Penjual: ID `P001`, password `password123`.
- Mahasiswa: ID `M001`, password `mahasiswa123`.

Akun tambahan juga tersedia: penjual `P002` dan mahasiswa `M002`. Password contoh pada SQL hanya untuk demonstrasi lokal. Untuk penggunaan lebih lanjut, ganti password dan gunakan hash password.

## 6. Saran pengujian alur lengkap

1. Masuk sebagai mahasiswa `M001`.
2. Pilih menu yang tersedia, tambahkan ke keranjang, lalu checkout.
3. Pilih tunai atau QRIS. Pesanan akan tersimpan pada `PESANAN`, rincian pada `DETAIL_PESANAN`, dan pembayaran awal pada `PEMBAYARAN`.
4. Keluar, lalu masuk sebagai penjual `P001`.
5. Buka daftar pesanan, pilih detail pesanan, lalu konfirmasi pembayaran menjadi **berhasil**.
6. Ubah status menjadi **diproses**, kemudian **siap diambil**.
7. Mahasiswa masuk kembali dan memeriksa status pesanan.
8. Setelah makanan diserahkan, penjual mengubah status menjadi **selesai**.
9. Uji halaman laporan dan periksa perubahan data melalui MySQL Workbench.

## Catatan implementasi

- Website menggunakan query berparameter (`%s`) untuk input database.
- Pembuatan pesanan dan pengurangan stok dilakukan dalam satu transaksi database agar perubahan dapat di-rollback jika proses gagal.
- Password akun baru dari halaman daftar disimpan dalam bentuk hash. Data akun contoh pada SQL menggunakan password teks biasa untuk memudahkan demonstrasi awal; jangan gunakan kredensial contoh pada sistem nyata.
- Pilihan QRIS pada versi praktikum ini merupakan pencatatan metode pembayaran dan konfirmasi manual penjual, bukan integrasi payment gateway atau pembuatan QR dinamis.
- Penghapusan menu yang telah dipakai pada detail transaksi akan ditolak oleh foreign key agar riwayat transaksi tidak rusak.
- Aplikasi ini merupakan prototipe akademik. Sebelum digunakan secara publik, tambahkan perlindungan CSRF, pembatasan percobaan login, manajemen sesi yang lebih ketat, dan konfigurasi produksi.


## Pembaruan tampilan dan foto menu
- Palet warna: cream `#f4e1c3`, forest green `#3b5c51`, caramel `#a05e22`.
- Login disederhanakan menjadi teks dan form tanpa panel ilustrasi.
- Dashboard penjual memakai latar hijau lembut, sedangkan area mahasiswa memakai latar cream.
- Penjual dapat mengunggah foto menu JPG/PNG/WEBP. Foto disimpan pada `static/uploads/` dan pemetaan `id_menu` ke nama file disimpan pada `instance/menu_images.json`, sehingga enam tabel MySQL tidak berubah.

## QRIS dan konfirmasi otomatis
Aplikasi menyediakan endpoint callback `POST /webhooks/qris`. Endpoint ini hanya mengubah `PEMBAYARAN.status_pembayaran` menjadi `berhasil` dan `PESANAN.status` menjadi `dibayar` setelah menerima event sukses dari penyedia pembayaran, dengan header `X-QRIS-Webhook-Secret` yang cocok dengan `QRIS_WEBHOOK_SECRET` pada `.env`. Format JSON callback generik: `{"order_id":"ID_PESANAN","status":"paid"}`. Hubungkan endpoint ini melalui dashboard penyedia QRIS dan sesuaikan pemetaan payload/signature dengan dokumentasi provider yang dipakai. Scan QR saja tidak cukup untuk memastikan dana diterima; jangan menganggap integrasi produksi selesai sebelum webhook provider benar-benar dikonfigurasi dan diuji. Saat ini aplikasi belum terhubung ke provider QRIS tertentu dan belum membuat QR dinamis.
