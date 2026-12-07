-- ==========================================
-- DATABASE SISTEM PENGELOLAAN PESANAN KANTIN
-- VERSI MULTI-WARUNG
-- ==========================================

CREATE DATABASE IF NOT EXISTS sistem_pesanan_kantin;

USE sistem_pesanan_kantin;


-- ==========================================
-- 1. TABEL PENJUAL
-- ==========================================

CREATE TABLE PENJUAL (
    id_penjual VARCHAR(20) PRIMARY KEY,
    nama_penjual VARCHAR(100) NOT NULL,
    password VARCHAR(255) NOT NULL
);


-- ==========================================
-- 2. TABEL MAHASISWA
-- ==========================================

CREATE TABLE MAHASISWA (
    id_mahasiswa VARCHAR(20) PRIMARY KEY,
    nama_mahasiswa VARCHAR(100) NOT NULL,
    password VARCHAR(255) NOT NULL
);


-- ==========================================
-- 3. TABEL WARUNG
-- ==========================================

CREATE TABLE WARUNG (
    id_warung VARCHAR(20) PRIMARY KEY,
    id_penjual VARCHAR(20) NOT NULL,
    nama_warung VARCHAR(100) NOT NULL,
    deskripsi VARCHAR(255),

    FOREIGN KEY (id_penjual)
    REFERENCES PENJUAL(id_penjual)
);


-- ==========================================
-- 4. TABEL MENU
-- ==========================================

CREATE TABLE MENU (
    id_menu VARCHAR(20) PRIMARY KEY,
    id_penjual VARCHAR(20) NOT NULL,
    id_warung VARCHAR(20) NOT NULL,
    nama_menu VARCHAR(100) NOT NULL,
    harga DECIMAL(12,2) NOT NULL,
    stok INT NOT NULL,

    FOREIGN KEY (id_penjual)
    REFERENCES PENJUAL(id_penjual),

    FOREIGN KEY (id_warung)
    REFERENCES WARUNG(id_warung),

    CHECK (harga > 0),
    CHECK (stok >= 0)
);


-- ==========================================
-- 5. TABEL PESANAN
-- ==========================================

CREATE TABLE PESANAN (
    id_pesanan VARCHAR(20) PRIMARY KEY,
    id_mahasiswa VARCHAR(20) NOT NULL,
    id_penjual VARCHAR(20) NOT NULL,
    id_warung VARCHAR(20) NOT NULL,
    tanggal DATETIME NOT NULL DEFAULT CURRENT_TIMESTAMP,
    total DECIMAL(12,2) NOT NULL,
    status VARCHAR(30) NOT NULL,

    FOREIGN KEY (id_mahasiswa)
    REFERENCES MAHASISWA(id_mahasiswa),

    FOREIGN KEY (id_penjual)
    REFERENCES PENJUAL(id_penjual),

    FOREIGN KEY (id_warung)
    REFERENCES WARUNG(id_warung),

    CHECK (total >= 0)
);


-- ==========================================
-- 6. TABEL DETAIL_PESANAN
-- ==========================================

CREATE TABLE DETAIL_PESANAN (
    id_detail VARCHAR(20) PRIMARY KEY,
    id_pesanan VARCHAR(20) NOT NULL,
    id_menu VARCHAR(20) NOT NULL,
    jumlah INT NOT NULL,
    subtotal DECIMAL(12,2) NOT NULL,

    FOREIGN KEY (id_pesanan)
    REFERENCES PESANAN(id_pesanan),

    FOREIGN KEY (id_menu)
    REFERENCES MENU(id_menu),

    CHECK (jumlah > 0),
    CHECK (subtotal >= 0)
);


-- ==========================================
-- 7. TABEL PEMBAYARAN
-- ==========================================

CREATE TABLE PEMBAYARAN (
    id_pembayaran VARCHAR(20) PRIMARY KEY,
    id_pesanan VARCHAR(20) NOT NULL UNIQUE,
    metode VARCHAR(30) NOT NULL,
    total_bayar DECIMAL(12,2) NOT NULL,
    tanggal_bayar DATETIME,
    status_pembayaran VARCHAR(30) NOT NULL,

    FOREIGN KEY (id_pesanan)
    REFERENCES PESANAN(id_pesanan),

    CHECK (total_bayar >= 0)
);


-- ==========================================
-- MEMERIKSA TABEL DATABASE
-- ==========================================

SHOW TABLES;

DESC PENJUAL;
DESC MAHASISWA;
DESC WARUNG;
DESC MENU;
DESC PESANAN;
DESC DETAIL_PESANAN;
DESC PEMBAYARAN;


USE sistem_pesanan_kantin;

-- Data penjual
INSERT INTO PENJUAL
VALUES
('P001', 'Warung Bu Sari', 'password123'),
('P002', 'Kantin Pak Budi', 'password456');

-- Data mahasiswa
INSERT INTO MAHASISWA
VALUES
('M001', 'Kadek', 'mahasiswa123'),
('M002', 'Andi', 'mahasiswa456');

-- Data warung
INSERT INTO WARUNG
VALUES
('W001', 'P001', 'Warung Bu Sari', 'Menyediakan makanan dan minuman'),
('W002', 'P002', 'Kantin Pak Budi', 'Menyediakan berbagai pilihan makanan');

-- Data menu
INSERT INTO MENU
VALUES
('MN001', 'P001', 'W001', 'Nasi Goreng', 15000, 20),
('MN002', 'P001', 'W001', 'Es Teh', 5000, 30),
('MN003', 'P002', 'W002', 'Mie Goreng', 12000, 15);

-- Periksa data
SELECT * FROM PENJUAL;
SELECT * FROM MAHASISWA;
SELECT * FROM WARUNG;
SELECT * FROM MENU;
