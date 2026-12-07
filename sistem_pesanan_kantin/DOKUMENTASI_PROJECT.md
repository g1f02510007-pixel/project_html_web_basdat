# Dokumentasi Ringkas Project KantinKu

## Identitas project

**Nama:** Sistem Pengelolaan Pesanan Kantin (KantinKu)  
**Primary user:** Penjual kantin  
**Secondary user:** Mahasiswa Universitas Mataram  
**Tujuan:** Membantu penjual mengelola pesanan lebih cepat dan teratur saat kantin ramai.

## Dasar perancangan

Project ini mengikuti pitch deck, prototype penjual dan mahasiswa, ERD, serta dokumen spesifikasi fitur dan kebutuhan database kelompok. Masalah inti yang diangkat adalah kesulitan penjual mengelola pesanan yang datang bersamaan karena pencatatan dan pengaturan masih manual. Solusi yang dirancang adalah pesanan masuk ke sistem, tersusun berdasarkan urutan masuk, dan statusnya dapat diperbarui.

## Pemetaan prototype ke website

### Sisi penjual

1. Login Penjual → `/penjual/login`
2. Dashboard Penjual → `/penjual/dashboard`
3. Daftar Pesanan → `/penjual/pesanan`
4. Detail Pesanan → `/penjual/pesanan/<id_pesanan>`
5. Konfirmasi Pembayaran → form pada halaman detail pesanan
6. Proses dan Status Pesanan → form pembaruan status pada halaman detail pesanan
7. Kelola Menu → `/penjual/menu`
8. Laporan → `/penjual/laporan`

### Sisi mahasiswa

1. Login/Daftar Mahasiswa → `/mahasiswa/login` dan `/mahasiswa/daftar`
2. Beranda dan Detail Menu → `/mahasiswa/beranda` dan `/mahasiswa/menu/<id_menu>`
3. Keranjang → `/mahasiswa/keranjang`
4. Checkout/Pembayaran → `/mahasiswa/checkout`
5. Status Pesanan → `/mahasiswa/pesanan/<id_pesanan>`
6. Pengambilan Pesanan → informasi nomor pesanan pada halaman status; penjual menetapkan status selesai setelah pesanan diserahkan
7. Profil dan Riwayat Pesanan → `/mahasiswa/profil` dan `/mahasiswa/riwayat`

## Pemetaan database

- `PENJUAL`: akun penjual dan pemilik menu/pesanan.
- `MAHASISWA`: akun mahasiswa dan identitas pemesan.
- `MENU`: nama menu, harga, stok, dan pemilik menu.
- `PESANAN`: transaksi utama, waktu, total, status, mahasiswa, dan penjual.
- `DETAIL_PESANAN`: item menu, jumlah, dan subtotal setiap pesanan.
- `PEMBAYARAN`: metode, total bayar, tanggal bayar, dan status pembayaran; `id_pesanan` bersifat unik untuk mendukung relasi satu-ke-satu.

Keranjang disimpan sementara di session aplikasi, bukan sebagai tabel permanen. Hal ini dipilih agar tetap menggunakan enam tabel pada rancangan database awal kelompok.

## Alur bisnis utama

1. Mahasiswa login atau mendaftar.
2. Mahasiswa melihat menu yang tersedia dan memasukkan pilihan ke keranjang.
3. Mahasiswa checkout dengan memilih metode tunai atau QRIS.
4. Sistem menyimpan pesanan, rincian pesanan, dan data pembayaran awal. Stok dikurangi ketika checkout berhasil.
5. Pesanan tampil pada daftar penjual sesuai urutan waktu masuk.
6. Penjual mengonfirmasi pembayaran.
7. Setelah pembayaran berhasil, penjual memperbarui status menjadi diproses dan siap diambil.
8. Mahasiswa menunjukkan nomor pesanan kepada penjual saat mengambil makanan.
9. Setelah pesanan diserahkan, penjual mengubah status menjadi selesai.
10. Data transaksi dapat dilihat kembali pada riwayat mahasiswa dan laporan penjual.

## Batasan versi prototipe

- Satu transaksi hanya dapat memuat menu dari satu penjual karena tabel `PESANAN` memiliki satu `id_penjual`.
- QRIS dicatat sebagai metode pembayaran; tidak ada koneksi ke payment gateway.
- Keranjang hanya disimpan pada session browser.
- Status selesai diperbarui oleh penjual setelah pesanan diserahkan, sesuai alur pada panduan fitur.
- SQL awal memakai password contoh teks biasa untuk demo; pendaftaran dari aplikasi menyimpan password dalam bentuk hash.


## Pembaruan UI dan integrasi
Tampilan menggunakan palet cream, forest green, dan caramel. Login dibuat minimal berbasis teks. Latar area penjual dan mahasiswa dibedakan. Foto menu diunggah penjual ke folder `static/uploads`; indeks foto disimpan pada file JSON aplikasi sehingga skema enam tabel database tidak berubah.

Untuk QRIS, aplikasi menyediakan endpoint callback generik `/webhooks/qris`. Status pembayaran hanya berubah otomatis setelah provider mengirim notifikasi sukses yang tervalidasi dengan secret webhook. Aplikasi belum terhubung dengan provider tertentu, sehingga QR dinamis dan callback produksi perlu dikonfigurasi sesuai provider yang dipilih.
