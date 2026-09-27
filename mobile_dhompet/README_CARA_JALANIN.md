# 💎 Dhompet Mobile — Panduan Pemula

Aplikasi keuangan versi HP, bahasanya **tetap Python** (tidak perlu belajar Java / Dart).
Framework: **Flet**. 1 kode jalan di Laptop, Web, dan Android.

## 1. File apa aja?

```
mobile_dhompet/
  main.py                  <- aplikasi utama (baca file ini dari atas ke bawah)
  requirements.txt         <- daftar library
  dhompet_mobile.csv       <- dibuat otomatis saat pertama jalan
  README_CARA_JALANIN.md   <- file ini
```

Logikanya sama persis kayak `Dhompet.py` kamu:
`tambah_transaksi`, `baca_semua`, `hapus_transaksi`, `prediksi_7_hari`.

## 2. Coba di laptop dulu (5 menit)

```bash
cd mobile_dhompet
pip install -r requirements.txt
flet run main.py
```

Akan muncul jendela HP (lebar max 480px) dengan 4 tab bawah:
Beranda, Tambah, Riwayat, Laporan.

## 3. Coba di HP tanpa install (paling gampang)

```bash
cd mobile_dhompet
flet run --web main.py
```

Lalu buka alamat yang muncul (misal `http://localhost:8000`) dari browser HP
selama 1 WiFi yang sama. Ini cocok buat demo ke dosen.

## 4. Jadi APK Android beneran

Butuh 1x setup Flutter SDK:

```bash
# macOS contoh:
brew install --cask flutter
flet doctor   # cek sudah benar
cd mobile_dhompet
flet build apk
```

Hasilnya di `build/apk/`. Copy ke HP → install → jadi aplikasi Dhompet.

> iPhone (IPA) butuh Mac + Apple Developer account: `flet build ipa`

## 5. Kalau error (pemula sering kena ini)

1. `flet: command not found` → `pip install flet` belum di folder yang benar, atau lupa aktivasi venv.
2. `Nominal harus angka` → tulis `20000`, jangan `20.000` atau `20rb`.
3. Layar kosong → jalankan `python -m py_compile main.py` untuk cek typo.
4. Data hilang? File `dhompet_mobile.csv` kehapus. Aplikasi akan buat baru otomatis.

## 6. Misi belajar (urut!)

1. Ubah warna / judul di `main()` → run ulang, lihat berubah.
2. Ubah `format_rupiah()` → coba tampilkan tanpa "Rp".
3. Tambah kategori baru "Tabungan" di Dropdown + logika `tambah_transaksi`.
4. Tambah fitur edit (saat ini baru tambah + hapus).
5. Sambungkan ke `dhompet_data/user_*.csv` biar data sama kayak versi web.

Selamat ngoprek! Kalau stuck, tanya dengan sertakan pesan error lengkap.
