# ============================================
# 💎 DHOMPET - Aplikasi Keuangan Pribadi
# "Nabung, Nge-track, Nge-hits!"
# Versi Console - Mac + VS Code
# ============================================

import csv
import os
from datetime import datetime, timedelta
import random

# Nama file data
FILE_CSV = 'dhompet_data.csv'

# ============================================
# 1. INISIALISASI FILE CSV
# ============================================
def inisialisasi_file():
    """Membuat file CSV dengan header jika belum ada"""
    if not os.path.exists(FILE_CSV):
        with open(FILE_CSV, mode='w', newline='', encoding='utf-8') as file:
            writer = csv.writer(file)
            writer.writerow(['Tanggal', 'Kategori', 'Deskripsi', 'Pemasukan', 'Pengeluaran', 'Saldo'])
        print("✅ File dhompet_data.csv berhasil dibuat!")
        buat_data_dummy()

def buat_data_dummy():
    """Membuat data contoh agar aplikasi tidak kosong"""
    saldo = 5000000
    data = []
    
    daftar_makanan = ['Nasi Padang', 'Mie Ayam', 'Bakso', 'Sushi', 'Pizza']
    daftar_transport = ['Gojek', 'Grab', 'BCA', 'MRT']
    daftar_hiburan = ['Nonton Bioskop', 'Game', 'Netflix', 'Spotify']
    daftar_belanja = ['Baju', 'Sepatu', 'Skincare', 'Alat Tulis']
    
    for i in range(30):
        tanggal = (datetime.now() - timedelta(days=30-i)).strftime('%d/%m/%Y')
        
        if i % 7 == 0:  # Pemasukan setiap 7 hari
            pemasukan = random.randint(1000000, 5000000)
            kategori = 'Pemasukan'
            deskripsi = 'Gaji Bulanan' if i % 14 == 0 else 'THR' if i % 21 == 0 else 'Bonus'
        else:
            pemasukan = 0
            kategori = 'Pengeluaran'
            
            # Random deskripsi
            if i % 3 == 0:
                deskripsi = random.choice(daftar_makanan)
            elif i % 3 == 1:
                deskripsi = random.choice(daftar_transport)
            elif i % 3 == 2:
                deskripsi = random.choice(daftar_hiburan)
            else:
                deskripsi = random.choice(daftar_belanja)
        
        pengeluaran = random.randint(15000, 200000) if pemasukan == 0 else 0
        saldo = saldo + pemasukan - pengeluaran
        
        data.append([tanggal, kategori, deskripsi, pemasukan, pengeluaran, saldo])
    
    with open(FILE_CSV, mode='a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerows(data)
    
    print("📊 Data dummy Dhompet berhasil dibuat! siap dipake!")

# ============================================
# 2. TAMBAH TRANSAKSI
# ============================================
def tambah_transaksi():
    """Menambahkan transaksi baru ke Dhompet"""
    print("\n" + "="*55)
    print("💎 DHOMPET - TAMBAH TRANSAKSI")
    print("="*55)
    
    tanggal = datetime.now().strftime('%d/%m/%Y')
    print(f"📅 Tanggal hari ini: {tanggal}")
    
    print("\nPilih Kategori:")
    print("1️⃣  Pemasukan (Uang Masuk)")
    print("2️⃣  Pengeluaran (Uang Keluar)")
    pilihan = input("Pilih (1/2): ")
    
    if pilihan == '1':
        kategori = 'Pemasukan'
        pemasukan = int(input("💰 Masukkin jumlah pemasukan (Rp): "))
        pengeluaran = 0
        print("\n📝 Tips: Pemasukan bisa dari gaji, bonus, THR, atau kiriman orang tua!")
    elif pilihan == '2':
        kategori = 'Pengeluaran'
        pemasukan = 0
        pengeluaran = int(input("💸 Masukkin jumlah pengeluaran (Rp): "))
        print("\n📝 Tips: Pengeluaran bisa dari makan, transport, hiburan, dll!")
    else:
        print("❌ Waduh, pilihan ga valid! Coba lagi ya.")
        return
    
    deskripsi = input("📝 Deskripsi transaksi: ")
    
    # Hitung saldo terakhir
    saldo_terakhir = hitung_saldo_terakhir()
    saldo_baru = saldo_terakhir + pemasukan - pengeluaran
    
    # Simpan ke CSV
    with open(FILE_CSV, mode='a', newline='', encoding='utf-8') as file:
        writer = csv.writer(file)
        writer.writerow([tanggal, kategori, deskripsi, pemasukan, pengeluaran, saldo_baru])
    
    print("\n" + "="*55)
    print("✅ Mantap! Transaksi berhasil ditambahin ke Dhompet!")
    print(f"💰 Saldo terbaru: Rp {saldo_baru:,.0f}")
    print("="*55)

def hitung_saldo_terakhir():
    """Menghitung saldo terakhir dari CSV"""
    if not os.path.exists(FILE_CSV):
        return 0
    
    with open(FILE_CSV, mode='r', encoding='utf-8') as file:
        reader = csv.reader(file)
        rows = list(reader)
        
        if len(rows) <= 1:
            return 0
        
        return int(rows[-1][5])

# ============================================
# 3. LIHAT RIWAYAT
# ============================================
def lihat_riwayat():
    """Menampilkan semua transaksi di Dhompet"""
    if not os.path.exists(FILE_CSV):
        print("\n❌ Waduh, Dhompet masih kosong nih!")
        return
    
    with open(FILE_CSV, mode='r', encoding='utf-8') as file:
        reader = csv.reader(file)
        rows = list(reader)
        
        if len(rows) <= 1:
            print("\n📭 Belum ada transaksi di Dhompet!")
            return
        
        print("\n" + "="*100)
        print("💎 DHOMPET - RIWAYAT TRANSAKSI")
        print("="*100)
        print(f"{'No':<5} {'Tanggal':<14} {'Kategori':<14} {'Deskripsi':<22} {'Pemasukan':>15} {'Pengeluaran':>15} {'Saldo':>15}")
        print("-"*100)
        
        for i, row in enumerate(rows[1:], 1):
            if len(row) >= 6:
                tanggal = row[0]
                kategori = row[1]
                deskripsi = row[2][:20]
                pemasukan = f"Rp {int(row[3]):,.0f}" if int(row[3]) > 0 else "-"
                pengeluaran = f"Rp {int(row[4]):,.0f}" if int(row[4]) > 0 else "-"
                saldo = f"Rp {int(row[5]):,.0f}"
                
                # Tanda emoji untuk kategori
                if kategori == 'Pemasukan':
                    kategori_display = f"🟢 {kategori}"
                else:
                    kategori_display = f"🔴 {kategori}"
                
                print(f"{i:<5} {tanggal:<14} {kategori_display:<14} {deskripsi:<22} {pemasukan:>15} {pengeluaran:>15} {saldo:>15}")

# ============================================
# 4. LAPORAN & STATISTIK
# ============================================
def laporan():
    """Menampilkan laporan keuangan Dhompet"""
    if not os.path.exists(FILE_CSV):
        print("\n❌ Dhompet masih kosong! Isi dulu yuk!")
        return
    
    with open(FILE_CSV, mode='r', encoding='utf-8') as file:
        reader = csv.reader(file)
        rows = list(reader)
        
        if len(rows) <= 1:
            print("\n📭 Belum ada transaksi di Dhompet!")
            return
        
        total_pemasukan = 0
        total_pengeluaran = 0
        kategori_pengeluaran = {}
        kategori_pemasukan = {}
        
        for row in rows[1:]:
            if len(row) >= 5:
                pemasukan = int(row[3])
                pengeluaran = int(row[4])
                deskripsi = row[2]
                kategori = row[1]
                
                total_pemasukan += pemasukan
                total_pengeluaran += pengeluaran
                
                # Kumpulkan data per deskripsi
                if pengeluaran > 0:
                    if deskripsi in kategori_pengeluaran:
                        kategori_pengeluaran[deskripsi] += pengeluaran
                    else:
                        kategori_pengeluaran[deskripsi] = pengeluaran
                
                if pemasukan > 0:
                    if deskripsi in kategori_pemasukan:
                        kategori_pemasukan[deskripsi] += pemasukan
                    else:
                        kategori_pemasukan[deskripsi] = pemasukan
        
        saldo_akhir = total_pemasukan - total_pengeluaran
        jumlah_transaksi = len(rows) - 1
        
        print("\n" + "="*55)
        print("💎 DHOMPET - LAPORAN KEUANGAN")
        print("="*55)
        print(f"💰 Total Pemasukan   : Rp {total_pemasukan:,.0f}")
        print(f"💸 Total Pengeluaran : Rp {total_pengeluaran:,.0f}")
        print(f"📈 Saldo Akhir       : Rp {saldo_akhir:,.0f}")
        print(f"📊 Jumlah Transaksi  : {jumlah_transaksi} kali")
        print("="*55)
        
        # Top pemasukan
        if kategori_pemasukan:
            print("\n🏆 TOP 5 SUMBER PEMASUKAN:")
            sorted_pemasukan = sorted(kategori_pemasukan.items(), key=lambda x: x[1], reverse=True)[:5]
            for i, (kategori, nominal) in enumerate(sorted_pemasukan, 1):
                persentase = (nominal / total_pemasukan) * 100 if total_pemasukan > 0 else 0
                print(f"  {i}. {kategori}: Rp {nominal:,.0f} ({persentase:.1f}%)")
        
        # Top pengeluaran
        if kategori_pengeluaran:
            print("\n🔥 TOP 5 PENGELUARAN TERBESAR:")
            sorted_pengeluaran = sorted(kategori_pengeluaran.items(), key=lambda x: x[1], reverse=True)[:5]
            for i, (kategori, nominal) in enumerate(sorted_pengeluaran, 1):
                persentase = (nominal / total_pengeluaran) * 100 if total_pengeluaran > 0 else 0
                print(f"  {i}. {kategori}: Rp {nominal:,.0f} ({persentase:.1f}%)")
        
        # Rekomendasi ala Jaksel
        print("\n💡 REKOMENDASI DHOMPET:")
        if total_pengeluaran > total_pemasukan:
            print("  ⚠️  Aduh, lo lagi defisit nih! Coba kurangi jajan dan nge-gym!")
            print("  💡 Coba cari pemasukan tambahan atau kurangi pengeluaran ga penting!")
        elif total_pengeluaran > total_pemasukan * 0.7:
            print("  📊 Pengeluaran lo cukup gede! Waspada yah!")
            print("  💡 Coba pake 50/30/20 rule: 50% kebutuhan, 30% keinginan, 20% tabungan!")
        else:
            print("  ✅ Keuangan lo sehat! Pertahankan!")
            print("  💡 Jangan lupa nabung dan investasi buat masa depan!")
        
        if kategori_pengeluaran:
            terboros = max(kategori_pengeluaran, key=kategori_pengeluaran.get)
            print(f"  💡 Kategori terboros lo: {terboros} - Coba di-reduce yah!")

# ============================================
# 5. PREDIKSI SALDO
# ============================================
def prediksi():
    """Prediksi saldo 7 hari ke depan ala Dhompet"""
    if not os.path.exists(FILE_CSV):
        print("\n❌ Dhompet kosong! Isi dulu biar bisa diprediksi!")
        return
    
    with open(FILE_CSV, mode='r', encoding='utf-8') as file:
        reader = csv.reader(file)
        rows = list(reader)
        
        if len(rows) <= 1:
            print("\n📭 Belum ada transaksi di Dhompet!")
            return
        
        data_terakhir = rows[-7:] if len(rows) >= 7 else rows[1:]
        
        if len(data_terakhir) < 3:
            print("\n⚠️ Data masih dikit! Minimal 3 hari buat prediksi.")
            return
        
        total_perubahan = 0
        for i in range(1, len(data_terakhir)):
            saldo_sekarang = int(data_terakhir[i][5])
            saldo_sebelum = int(data_terakhir[i-1][5])
            total_perubahan += saldo_sekarang - saldo_sebelum
        
        rata_perubahan = total_perubahan / (len(data_terakhir) - 1)
        saldo_terakhir = int(data_terakhir[-1][5])
        
        print("\n" + "="*55)
        print("🔮 DHOMPET - PREDIKSI SALDO 7 HARI KEDEPAN")
        print("="*55)
        print(f"📊 Berdasarkan {len(data_terakhir)} hari terakhir:")
        print(f"📈 Rata-rata perubahan per hari: Rp {rata_perubahan:,.0f}")
        print("-"*55)
        
        for i in range(1, 8):
            prediksi_saldo = saldo_terakhir + (rata_perubahan * i)
            if prediksi_saldo > saldo_terakhir:
                status = "🟢 Naik!"
            elif prediksi_saldo < saldo_terakhir:
                status = "🔴 Turun!"
            else:
                status = "🟡 Stabil!"
            print(f"  📅 Hari ke-{i}: Rp {prediksi_saldo:,.0f} {status}")
        
        print("-"*55)
        if rata_perubahan < 0:
            print("\n⚠️  PERINGATAN! Saldo lo cenderung turun nih!")
            print("💡 Saran Dhompet: Kurangi jajan, mending nabung!")
            print("💡 Coba atur budget mingguan biar ga tekor!")
        else:
            print("\n✅ Saldo lo cenderung naik! Pertahankan!")
            print("💡 Saran Dhompet: Jangan lupa sisihkan buat dana darurat!")
        
        print("="*55)

# ============================================
# 6. TIPS KEUANGAN (FUN)
# ============================================
def tips_keuangan():
    """Tips keuangan ala Dhompet"""
    print("\n" + "="*55)
    print("💡 DHOMPET - TIPS KEUANGAN")
    print("="*55)
    
    tips = [
        "📌 50/30/20 Rule: 50% kebutuhan, 30% keinginan, 20% tabungan/investasi!",
        "📌 Catat semua pengeluaran! Biar tau uang lo kemana aja!",
        "📌 Buat target nabung! Misal: nabung 100rb/hari = 3jt/bulan!",
        "📌 Jangan tergiur diskon! Barang diskon 50% tetap 100% pengeluaran!",
        "📌 Bawa bekal ke kantor/kampus! Bisa hemat 50rb/hari!",
        "📌 Investasi sejak muda! Reksadana, saham, atau emas!",
        "📌 Punya dana darurat minimal 6x pengeluaran bulanan!",
        "📌 Bayar tagihan tepat waktu! Hindari denda!",
        "📌 Gunakan aplikasi Dhompet buat tracking keuangan lo! 😉",
        "📌 Jangan FOMO! FOMO bikin dompet kering!"
    ]
    
    import random
    for i in range(3):
        print(f"  {random.choice(tips)}")
    
    print("\n  📱 Follow @dhompet.id buat tips keuangan setiap hari!")
    print("="*55)

# ============================================
# 7. MENU UTAMA DHOMPET
# ============================================
def main():
    """Menu utama Dhompet"""
    # ASCII Art Dhompet
    print("""
    ╔══════════════════════════════════════════════════════╗
    ║                                                      ║
    ║    💎  D H O M P E T   💎                           ║
    ║    "Nabung, Nge-track, Nge-hits!"                   ║
    ║                                                      ║
    ║    🏦  Manajemen Keuangan Pribadi Ala Jaksel        ║
    ║                                                      ║
    ╚══════════════════════════════════════════════════════╝
    """)
    
    inisialisasi_file()
    
    while True:
        print("\n" + "="*55)
        print("💎 DHOMPET - MAIN MENU")
        print("="*55)
        print("1️⃣  📝 Tambah Transaksi")
        print("2️⃣  📋 Lihat Riwayat")
        print("3️⃣  📊 Laporan & Statistik")
        print("4️⃣  🔮 Prediksi Saldo")
        print("5️⃣  💡 Tips Keuangan")
        print("6️⃣  🚪 Keluar dari Dhompet")
        print("-"*55)
        
        pilihan = input("Pilih menu (1-6): ")
        
        if pilihan == '1':
            tambah_transaksi()
        elif pilihan == '2':
            lihat_riwayat()
        elif pilihan == '3':
            laporan()
        elif pilihan == '4':
            prediksi()
        elif pilihan == '5':
            tips_keuangan()
        elif pilihan == '6':
            print("\n" + "="*55)
            print("👋 Makasih udah pake Dhompet!")
            print("💎 Jangan lupa nabung dan investasi yah!")
            print("📱 Follow @dhompet.id buat tips keuangan!")
            print("="*55)
            break
        else:
            print("\n❌ Pilihan ga valid! Coba pilih 1-6 yah!")

# ============================================
# 8. JALANKAN DHOMPET
# ============================================
if __name__ == "__main__":
    main()