# ============================================
#  DHOMPET MOBILE - Versi HP untuk Pemula
# Framework: Flet (Python saja, tanpa Java/Dart)
# Fitur: Multi-language (Indonesia, English)
# ============================================

import flet as ft
import csv
import os
import json
from datetime import datetime, timedelta

FILE_CSV = os.path.join(os.path.dirname(__file__), "dhompet_mobile.csv")
FILE_PENGATURAN = os.path.join(os.path.dirname(__file__), "pengaturan.json")

# ============================================
# 3. TERjemahan & Pengaturan Bahasa
# ============================================

TERJEMAHAN = {
    "id": {
        "app_title": "Dhompet Mobile",
        "halaman_beranda": "Beranda",
        "halaman_tambah": "Tambah",
        "halaman_riwayat": "Riwayat",
        "halaman_laporan": "Laporan",
        "halaman_pengaturan": "Pengaturan",
        "saldo_saya": "Saldo Saya",
        "masuk": "Masuk",
        "keluar": "Keluar",
        "belum_transaksi": "Belum ada transaksi. Buka tab Tambah ya!",
        "transaksi_terakhir": "📊 Transaksi Terakhir",
        "tambah_transaksi": "➕ Tambah Transaksi",
        "kategori": "Kategori",
        "pengeluaran": "Pengeluaran",
        "pemasukan": "Pemasukan",
        "deskripsi": "Deskripsi (cth: Nasi Padang, Gaji)",
        "nominal": "Nominal Rp (cth: 20000)",
        "simpan": "💾 Simpan",
        "tips_nominal": "Tips: angka tanpa titik. Tulis 20000 bukan 20.000",
        "deskripsi_kosong": "❌ Deskripsi jangan kosong",
        "nominal_satuan": "❌ Nominal harus lebih dari 0",
        "nominal_angka": "❌ Nominal harus angka, contoh: 20000",
        "tersimpan": "✅ Tersimpan! Saldo: {saldo}",
        "belum_data": "Belum ada data.",
        "riwayat": "📋 Riwayat ({jumlah} transaksi)",
        "hapus": "Hapus",
        "transaksi_dihapus": "🗑️ Transaksi dihapus",
        "laporan": "📊 Laporan",
        "total_masuk": "Total Masuk: {saldo}",
        "total_keluar": "Total Keluar: {saldo}",
        "defisit": "⚠️ Defisit! Kurangi jajan dulu.",
        "defisit_parah": "📊 Pengeluaran 70%+ , waspada!",
        "sehat": "✅ Keuangan sehat! Pertahankan!",
        "prediksi": "🔮 Prediksi 7 hari ke depan",
        "minimal_prediksi": "Butuh minimal 3 transaksi untuk prediksi.",
        "rata_rata": "Rata-rata / hari: {saldo}",
        "hari_ke": "Hari +{i}: {saldo}",
        "pilih_bahasa": "🌐 Pilih Bahasa / Language",
        "bahasa_id": "🇮🇩 Indonesia",
        "bahasa_en": "🇬🇧 English",
        "bahasa_tersimpan": "✅ Bahasa tersimpan! Restart app.",
        "pengaturan": "⚙️ Pengaturan",
        "pengaturan_tab": "Pengaturan",
        "saldo_awal": "Saldo awal",
    },
    "en": {
        "app_title": "Dhompet Mobile",
        "halaman_beranda": "Home",
        "halaman_tambah": "Add",
        "halaman_riwayat": "History",
        "halaman_laporan": "Report",
        "halaman_pengaturan": "Settings",
        "saldo_saya": "My Balance",
        "masuk": "Income",
        "keluar": "Expense",
        "belum_transaksi": "No transactions yet. Open Add tab!",
        "transaksi_terakhir": "📊 Recent Transactions",
        "tambah_transaksi": "➕ Add Transaction",
        "kategori": "Category",
        "pengeluaran": "Expense",
        "pemasukan": "Income",
        "deskripsi": "Description (e.g: Nasi Padang, Salary)",
        "nominal": "Amount Rp (e.g: 20000)",
        "simpan": "💾 Save",
        "tips_nominal": "Tips: no dots. Type 20000 not 20.000",
        "deskripsi_kosong": "❌ Description cannot be empty",
        "nominal_satuan": "❌ Amount must be greater than 0",
        "nominal_angka": "❌ Amount must be a number, e.g: 20000",
        "tersimpan": "✅ Saved! Balance: {saldo}",
        "belum_data": "No data yet.",
        "riwayat": "📋 History ({jumlah} transactions)",
        "hapus": "Delete",
        "transaksi_dihapus": "🗑️ Transaction deleted",
        "laporan": "📊 Report",
        "total_masuk": "Total Income: {saldo}",
        "total_keluar": "Total Expense: {saldo}",
        "defisit": "⚠️ Deficit! Reduce spending.",
        "defisit_parah": "📊 Expense 70%+ , watch out!",
        "sehat": "✅ Finances healthy! Keep it up!",
        "prediksi": "🔮 7-day Prediction",
        "minimal_prediksi": "Need at least 3 transactions for prediction.",
        "rata_rata": "Average / day: {saldo}",
        "hari_ke": "Day +{i}: {saldo}",
        "pilih_bahasa": "🌐 Choose Language",
        "bahasa_id": "🇮🇩 Indonesia",
        "bahasa_en": "🇬🇧 English",
        "bahasa_tersimpan": "✅ Language saved! Restart app.",
        "pengaturan": "⚙️ Settings",
        "pengaturan_tab": "Settings",
        "saldo_awal": "Starting balance",
    },
}

def baca_pengaturan():
    """Baca bahasa dari file pengaturan.json."""
    if os.path.exists(FILE_PENGATURAN):
        try:
            with open(FILE_PENGATURAN, "r", encoding="utf-8") as f:
                data = json.load(f)
                if data.get("bahasa") in TERJEMAHAN:
                    return data["bahasa"]
        except:
            pass
    return "id"  # default Indonesia

def simpan_pengaturan(bahasa):
    """Simpan bahasa ke file pengaturan.json."""
    with open(FILE_PENGATURAN, "w", encoding="utf-8") as f:
        json.dump({"bahasa": bahasa}, f)

def tr(key):
    """Get translated text based on current language."""
    bahasa = baca_pengaturan()
    return TERJEMAHAN[bahasa].get(key, TERJEMAHAN["id"].get(key, key))

# ============================================
# 4. BAGIAN DATA (sama logikannya kayak Dhompet.py)
# ============================================

def pastikan_file_ada():
    ada_data = False
    if os.path.exists(FILE_CSV):
        with open(FILE_CSV, mode="r", encoding="utf-8") as f:
            reader = csv.reader(f)
            for row in reader:
                if row and row[0] != "Tanggal":
                    ada_data = True
                    break
    if not os.path.exists(FILE_CSV) or not ada_data:
        with open(FILE_CSV, mode="w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Tanggal", "Kategori", "Deskripsi", "Pemasukan", "Pengeluaran", "Saldo"])
            tanggal = datetime.now().strftime("%d/%m/%Y")
            w.writerow([tanggal, "Pemasukan", "Saldo awal", 500000, 0, 500000])

def baca_semua():
    pastikan_file_ada()
    hasil = []
    with open(FILE_CSV, mode="r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            row["Pemasukan"] = int(row["Pemasukan"] or 0)
            row["Pengeluaran"] = int(row["Pengeluaran"] or 0)
            row["Saldo"] = int(row["Saldo"] or 0)
            hasil.append(row)
    return hasil

def saldo_terakhir():
    data = baca_semua()
    if not data:
        return 0
    return data[-1]["Saldo"]

def tambah_transaksi(kategori, deskripsi, nominal):
    nominal = int(nominal)
    pemasukan = nominal if kategori == "Pemasukan" else 0
    pengeluaran = nominal if kategori == "Pengeluaran" else 0
    saldo_baru = saldo_terakhir() + pemasukan - pengeluaran
    tanggal = datetime.now().strftime("%d/%m/%Y")
    with open(FILE_CSV, mode="a", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow([tanggal, kategori, deskripsi, pemasukan, pengeluaran, saldo_baru])
    return saldo_baru

def hapus_transaksi(index_hapus):
    data = baca_semua()
    if 0 <= index_hapus < len(data):
        data.pop(index_hapus)
        saldo = 0
        for row in data:
            saldo = saldo + row["Pemasukan"] - row["Pengeluaran"]
            row["Saldo"] = saldo
        with open(FILE_CSV, mode="w", newline="", encoding="utf-8") as f:
            w = csv.writer(f)
            w.writerow(["Tanggal", "Kategori", "Deskripsi", "Pemasukan", "Pengeluaran", "Saldo"])
            for row in data:
                w.writerow([row["Tanggal"], row["Kategori"], row["Deskripsi"],
                            row["Pemasukan"], row["Pengeluaran"], row["Saldo"]])
        return True
    return False

def format_rupiah(nilai):
    return f"Rp {int(nilai):,}".replace(",", ".")

def prediksi_7_hari():
    data = baca_semua()
    if len(data) < 3:
        return None
    ambil = data[-7:] if len(data) >= 7 else data
    total_ubah = 0
    for i in range(1, len(ambil)):
        total_ubah += ambil[i]["Saldo"] - ambil[i - 1]["Saldo"]
    rata = total_ubah / (len(ambil) - 1)
    saldo = data[-1]["Saldo"]
    return [int(saldo + rata * i) for i in range(1, 8)], int(rata)

# ============================================
# 5. BAGIAN TAMPILAN (Flet)
# ============================================

def main(page: ft.Page):
    page.title = tr("app_title")
    page.theme_mode = ft.ThemeMode.DARK
    page.padding = 16
    page.max_width = 480

    pastikan_file_ada()

    snack = ft.SnackBar(content=ft.Text(""))
    page.overlay.append(snack)

    def tampilkan_pesan(teks):
        snack.content = ft.Text(teks)
        snack.open = True
        page.update()

    # --- LAYAR 1: BERANDA ---
    def layar_beranda():
        data = baca_semua()
        total_masuk = sum(r["Pemasukan"] for r in data)
        total_keluar = sum(r["Pengeluaran"] for r in data)
        saldo = saldo_terakhir()

        kartu = ft.Card(
            content=ft.Container(
                content=ft.Column([
                    ft.Text(tr("saldo_saya"), size=14, color=ft.Colors.GREY_400),
                    ft.Text(format_rupiah(saldo), size=32, weight=ft.FontWeight.BOLD),
                    ft.Row([
                        ft.Column([ft.Text(tr("masuk"), size=12, color=ft.Colors.GREEN_300),
                                    ft.Text(format_rupiah(total_masuk), size=14, weight=ft.FontWeight.BOLD)]),
                        ft.Column([ft.Text(tr("keluar"), size=12, color=ft.Colors.RED_300),
                                    ft.Text(format_rupiah(total_keluar), size=14, weight=ft.FontWeight.BOLD)]),
                    ], alignment=ft.MainAxisAlignment.SPACE_BETWEEN),
                ]),
                padding=20,
            )
        )

        terakhir = data[-3:][::-1] if data else []
        daftar = [ft.Text(tr("transaksi_terakhir"), size=16, weight=ft.FontWeight.BOLD)]
        if not terakhir:
            daftar.append(ft.Text(tr("belum_transaksi")))
        for r in terakhir:
            emoji = "🟢" if r["Kategori"] == "Pemasukan" else "🔴"
            nominal = r["Pemasukan"] if r["Pemasukan"] > 0 else r["Pengeluaran"]
            daftar.append(
                ft.ListTile(
                    leading=ft.Text(emoji),
                    title=ft.Text(r["Deskripsi"]),
                    subtitle=ft.Text(f"{r['Tanggal']} • {r['Kategori']}"),
                    trailing=ft.Text(format_rupiah(nominal)),
                )
            )
        return ft.Column([kartu, ft.Divider(), *daftar], scroll=ft.ScrollMode.AUTO)

    # --- LAYAR 2: TAMBAH ---
    def layar_tambah():
        pilihan = ft.Dropdown(
            label=tr("kategori"),
            options=[ft.dropdown.Option(tr("pengeluaran")), ft.dropdown.Option(tr("pemasukan"))],
            value=tr("pengeluaran"),
            width=400,
        )
        deskripsi = ft.TextField(label=tr("deskripsi"), width=400)
        nominal = ft.TextField(label=tr("nominal"),
                               keyboard_type=ft.KeyboardType.NUMBER, width=400)

        def tombol_simpan_diklit(e):
            try:
                if not deskripsi.value:
                    tampilkan_pesan(tr("deskripsi_kosong"))
                    return
                jumlah = int(nominal.value or 0)
                if jumlah <= 0:
                    tampilkan_pesan(tr("nominal_satuan"))
                    return
                saldo_baru = tambah_transaksi(pilihan.value, deskripsi.value, jumlah)
                deskripsi.value = ""
                nominal.value = ""
                page.update()
                tampilkan_pesan(tr("tersimpan").format(saldo=format_rupiah(saldo_baru)))
                ganti_tab(0)
            except ValueError:
                tampilkan_pesan(tr("nominal_angka"))

        return ft.Column([
            ft.Text(tr("tambah_transaksi"), size=20, weight=ft.FontWeight.BOLD),
            pilihan, deskripsi, nominal,
            ft.Button(tr("simpan"), on_click=tombol_simpan_diklit, width=400, height=50),
            ft.Text(tr("tips_nominal"), size=12, color=ft.Colors.GREY_400),
        ], scroll=ft.ScrollMode.AUTO)

    # --- LAYAR 3: RIWAYAT ---
    def layar_riwayat():
        data = baca_semua()[::-1]
        judul = ft.Text(tr("riwayat").format(jumlah=len(data)), size=20, weight=ft.FontWeight.BOLD)
        if not data:
            return ft.Column([judul, ft.Text(tr("belum_data"))])

        list_view = []
        data_asli = baca_semua()
        for i_asli in range(len(data_asli) - 1, -1, -1):
            r = data_asli[i_asli]
            emoji = "🟢" if r["Kategori"] == "Pemasukan" else "🔴"
            nominal = r["Pemasukan"] if r["Pemasukan"] > 0 else r["Pengeluaran"]

            def buat_hapus(idx=i_asli):
                def _hapus(e):
                    hapus_transaksi(idx)
                    tampilkan_pesan(tr("transaksi_dihapus"))
                    refresh()
                return _hapus

            list_view.append(
                ft.Card(content=ft.ListTile(
                    leading=ft.Text(emoji, size=24),
                    title=ft.Text(r["Deskripsi"], weight=ft.FontWeight.BOLD),
                    subtitle=ft.Text(f"{r['Tanggal']} • Saldo {format_rupiah(r['Saldo'])}"),
                    trailing=ft.Row([
                        ft.Text(format_rupiah(nominal), size=13),
                        ft.IconButton(ft.Icons.DELETE_OUTLINE, on_click=buat_hapus(), tooltip=tr("hapus")),
                    ], width=150, alignment=ft.MainAxisAlignment.END),
                ))
            )
        return ft.Column([judul, *list_view], scroll=ft.ScrollMode.AUTO)

    # --- LAYAR 4: LAPORAN ---
    def layar_laporan():
        data = baca_semua()
        if not data:
            return ft.Column([ft.Text(tr("laporan"), size=20, weight=ft.FontWeight.BOLD),
                              ft.Text(tr("belum_data"))])
        total_masuk = sum(r["Pemasukan"] for r in data)
        total_keluar = sum(r["Pengeluaran"] for r in data)

        if total_keluar > total_masuk:
            saran, warna = tr("defisit"), ft.Colors.RED_300
        elif total_keluar > total_masuk * 0.7:
            saran, warna = tr("defisit_parah"), ft.Colors.AMBER_300
        else:
            saran, warna = tr("sehat"), ft.Colors.GREEN_300

        hasil_prediksi = prediksi_7_hari()
        kolom = [
            ft.Text(tr("laporan"), size=20, weight=ft.FontWeight.BOLD),
            ft.Text(tr("total_masuk").format(saldo=format_rupiah(total_masuk))),
            ft.Text(tr("total_keluar").format(saldo=format_rupiah(total_keluar))),
            ft.Text(saran, color=warna, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Text(tr("prediksi"), size=16, weight=ft.FontWeight.BOLD),
        ]
        if hasil_prediksi is None:
            kolom.append(ft.Text(tr("minimal_prediksi")))
        else:
            daftar_pred, rata = hasil_prediksi
            kolom.append(ft.Text(tr("rata_rata").format(saldo=format_rupiah(rata)), size=12, color=ft.Colors.GREY_400))
            for i, p in enumerate(daftar_pred, 1):
                kolom.append(ft.Text(tr("hari_ke").format(i=i, saldo=format_rupiah(p))))
        return ft.Column(kolom, scroll=ft.ScrollMode.AUTO)

    # --- LAYAR 5: PENGATURAN ---
    def layar_pengaturan():
        bahasa_sekarang = baca_pengaturan()
        bahasa_label = tr("bahasa_id") if bahasa_sekarang == "id" else tr("bahasa_en")

        def tombol_ganti_bahasa(e):
            bahasa_baru = "en" if bahasa_sekarang == "id" else "id"
            simpan_pengaturan(bahasa_baru)
            tampilkan_pesan(tr("bahasa_tersimpan"))

        def tombol_reset_data(e):
            if os.path.exists(FILE_CSV):
                os.remove(FILE_CSV)
            if os.path.exists(FILE_PENGATURAN):
                os.remove(FILE_PENGATURAN)
            simpan_pengaturan("id")
            tampilkan_pesan("✅ Data dan pengaturan direset! Restart app.")
            ganti_tab(0)

        return ft.Column([
            ft.Text(tr("pengaturan"), size=20, weight=ft.FontWeight.BOLD),
            ft.Divider(),
            ft.Text(tr("pilih_bahasa"), size=16, weight=ft.FontWeight.BOLD),
            ft.GestureDetector(
                content=ft.Card(
                    content=ft.ListTile(
                        leading=ft.Icon(ft.Icons.LANGUAGE),
                        title=ft.Text(tr("bahasa_id")),
                        subtitle=ft.Text(tr("bahasa_en")),
                        trailing=ft.Text(bahasa_label),
                    ),
                    width=400,
                ),
                on_tap=tombol_ganti_bahasa,
            ),
            ft.Text(f"Bahasa aktif: {bahasa_label}", size=13, color=ft.Colors.GREY_400),
            ft.Divider(),
            ft.Text("🔄 Reset Data & Pengaturan", size=16, weight=ft.FontWeight.BOLD),
            ft.Button("Hapus Semua Data", on_click=tombol_reset_data, width=400, height=50,
                      style=ft.ButtonStyle(color=ft.Colors.RED_300)),
            ft.Text("⚠️ Hati-hati! Ini akan menghapus semua data transaksi.", size=12, color=ft.Colors.GREY_400),
        ], scroll=ft.ScrollMode.AUTO)

    # --- NAVIGASI BAWAH ALA HP ---
    konten = ft.Column(expand=True)

    def ganti_tab(index):
        if index == 0:
            konten.controls = [layar_beranda()]
        elif index == 1:
            konten.controls = [layar_tambah()]
        elif index == 2:
            konten.controls = [layar_riwayat()]
        elif index == 3:
            konten.controls = [layar_laporan()]
        elif index == 4:
            konten.controls = [layar_pengaturan()]
        nav.selected_index = index
        page.update()

    def refresh():
        ganti_tab(nav.selected_index)

    nav = ft.NavigationBar(
        destinations=[
            ft.NavigationBarDestination(icon=ft.Icons.HOME_OUTLINED, label=tr("halaman_beranda")),
            ft.NavigationBarDestination(icon=ft.Icons.ADD_CIRCLE_OUTLINE, label=tr("halaman_tambah")),
            ft.NavigationBarDestination(icon=ft.Icons.LIST_ALT_OUTLINED, label=tr("halaman_riwayat")),
            ft.NavigationBarDestination(icon=ft.Icons.BAR_CHART_OUTLINED, label=tr("halaman_laporan")),
            ft.NavigationBarDestination(icon=ft.Icons.SETTINGS_OUTLINED, label=tr("halaman_pengaturan")),
        ],
        selected_index=0,
        on_change=lambda e: ganti_tab(e.control.selected_index),
    )

    page.add(
        ft.Text(tr("app_title"), size=32, weight=ft.FontWeight.BOLD, text_align=ft.TextAlign.CENTER),
        ft.Divider(),
        konten,
        nav,
    )
    ganti_tab(0)


if __name__ == "__main__":
    ft.run(main)
