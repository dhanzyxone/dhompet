# ============================================
# 💎 DHOMPET WEB 4.0 (FIXED)
# - ANTI-DOUBLE INPUT NOTIFIKASI
# - PREDIKSI FIXED
# - TABEL MINIMALIS + HAPUS KOLOM KANAN
# ============================================

import streamlit as st
import pandas as pd
import csv
import os
import hashlib
from datetime import datetime, timedelta
import matplotlib.pyplot as plt
import base64
import numpy as np

# ============================================
# SETUP HALAMAN
# ============================================
st.set_page_config(
    page_title="Dhompet - Manajemen Keuangan",
    page_icon="💎",
    layout="wide",
    initial_sidebar_state="expanded"
)

# ============================================
# INISIALISASI SESSION STATE
# ============================================
if 'logged_in' not in st.session_state:
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.df = pd.DataFrame()
if 'submitted' not in st.session_state:
    st.session_state.submitted = False

# ============================================
# FILE & FOLDER SETUP
# ============================================
DATA_FOLDER = "dhompet_data"
USERS_FILE = os.path.join(DATA_FOLDER, "users.csv")

if not os.path.exists(DATA_FOLDER):
    os.makedirs(DATA_FOLDER)

# ============================================
# FUNGSI USER MANAGEMENT
# ============================================
def hash_password(password):
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    if os.path.exists(USERS_FILE):
        return pd.read_csv(USERS_FILE)
    return pd.DataFrame(columns=['username', 'password_hash'])

def save_user(username, password_hash):
    df = load_users()
    new_user = pd.DataFrame({'username': [username], 'password_hash': [password_hash]})
    df = pd.concat([df, new_user], ignore_index=True)
    df.to_csv(USERS_FILE, index=False)
    return True

def check_user(username, password):
    df = load_users()
    if df.empty:
        return False
    user = df[df['username'] == username]
    if user.empty:
        return False
    return user.iloc[0]['password_hash'] == hash_password(password)

def get_user_data_file(username):
    return os.path.join(DATA_FOLDER, f"user_{username}.csv")

def load_user_data(username):
    file_path = get_user_data_file(username)
    if os.path.exists(file_path):
        df = pd.read_csv(file_path)
        if not df.empty:
            df['Tanggal'] = pd.to_datetime(df['Tanggal'], format='%d/%m/%Y', errors='coerce')
            df = df.dropna(subset=['Tanggal'])
            df.reset_index(drop=True, inplace=True)
            return df
    return pd.DataFrame()

def save_user_data(username, df):
    file_path = get_user_data_file(username)
    df_copy = df.copy()
    if not df_copy.empty and 'Tanggal' in df_copy.columns:
        if pd.api.types.is_datetime64_any_dtype(df_copy['Tanggal']):
            df_copy['Tanggal'] = df_copy['Tanggal'].dt.strftime('%d/%m/%Y')
    df_copy.to_csv(file_path, index=False, encoding='utf-8')

def format_rupiah(nilai):
    if nilai == 0 or nilai is None:
        return "Rp 0"
    return f"Rp {nilai:,.0f}".replace(',', '.')

def get_hari_ini_user(df):
    if df.empty:
        return pd.DataFrame()
    today = datetime.now().date()
    return df[df['Tanggal'].dt.date == today]

def tambah_transaksi_user(username, tanggal, kategori, deskripsi, nominal):
    try:
        pemasukan = nominal if kategori == 'Pemasukan' else 0
        pengeluaran = nominal if kategori == 'Pengeluaran' else 0
        
        df = load_user_data(username)
        saldo_terakhir = df['Saldo'].iloc[-1] if not df.empty else 0
        saldo_baru = saldo_terakhir + pemasukan - pengeluaran
        
        tanggal = pd.to_datetime(tanggal)
        
        new_row = pd.DataFrame({
            'Tanggal': [tanggal],
            'Kategori': [kategori],
            'Deskripsi': [deskripsi],
            'Pemasukan': [pemasukan],
            'Pengeluaran': [pengeluaran],
            'Saldo': [saldo_baru]
        })
        
        df = pd.concat([df, new_row], ignore_index=True) if not df.empty else new_row
        save_user_data(username, df)
        
        nominal_format = format_rupiah(nominal)
        if kategori == 'Pemasukan':
            return True, f"✅ Pemasukan {nominal_format} berhasil ditambahkan! Saldo baru: {format_rupiah(saldo_baru)}"
        else:
            return True, f"✅ Pengeluaran {nominal_format} berhasil dicatat! Saldo baru: {format_rupiah(saldo_baru)}"
    except Exception as e:
        return False, f"❌ Gagal menambahkan transaksi: {str(e)}"

def hapus_transaksi_user(username, index_hapus):
    try:
        df = load_user_data(username)
        if index_hapus in df.index:
            row = df.loc[index_hapus]
            deskripsi = row['Deskripsi']
            tanggal = row['Tanggal'].strftime('%d/%m/%Y')
            
            df = df.drop(index_hapus).reset_index(drop=True)
            if not df.empty:
                for i in range(len(df)):
                    df.at[i, 'Saldo'] = (df.at[i, 'Pemasukan'] - df.at[i, 'Pengeluaran']) if i == 0 else df.at[i-1, 'Saldo'] + df.at[i, 'Pemasukan'] - df.at[i, 'Pengeluaran']
            save_user_data(username, df)
            return df, True, f"✅ Berhasil hapus: {tanggal} - {deskripsi}"
        return df, False, "❌ Transaksi tidak ditemukan"
    except Exception as e:
        return df, False, f"❌ Gagal menghapus: {str(e)}"

def get_logo_base64():
    try:
        if os.path.exists("logo.png"):
            with open("logo.png", "rb") as f:
                return base64.b64encode(f.read()).decode()
    except:
        pass
    return ""

# ============================================
# FUNGSI PREDIKSI (FIXED)
# ============================================
def prediksi_saldo(df):
    """Prediksi saldo 7 hari ke depan menggunakan Linear Regression"""
    if df.empty or len(df) < 3:
        return None, None, None
    
    try:
        # Convert tanggal ke numeric (hari ke-)
        hari = np.array(range(len(df))).reshape(-1, 1)
        saldo = df['Saldo'].values.reshape(-1, 1)
        
        # Linear Regression manual dengan formula
        n = len(hari)
        x_mean = np.mean(hari)
        y_mean = np.mean(saldo)
        
        # Hitung slope (m) dan intercept (c)
        numerator = np.sum((hari - x_mean) * (saldo - y_mean))
        denominator = np.sum((hari - x_mean) ** 2)
        
        if denominator == 0:
            slope = 0
        else:
            slope = numerator / denominator
        
        intercept = y_mean - slope * x_mean
        
        # Prediksi 7 hari ke depan
        prediksi = []
        for i in range(1, 8):
            hari_pred = np.array([[len(df) + i]])
            saldo_pred = float(slope * hari_pred + intercept)
            prediksi.append(saldo_pred)
        
        return prediksi, float(slope), float(intercept)
    
    except Exception as e:
        return None, None, None

# ============================================
# CSS MINIMALIS
# ============================================
st.markdown("""
<style>
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');
    
    * { font-family: 'Inter', -apple-system, sans-serif; }
    
    .stApp {
        background: #0a0a0f;
        min-height: 100vh;
    }
    
    /* Toast notification */
    .toast-success {
        background: rgba(46, 204, 113, 0.15);
        border: 1px solid rgba(46, 204, 113, 0.3);
        border-radius: 12px;
        padding: 12px 20px;
        margin-bottom: 16px;
        color: #2ECC71;
        font-weight: 500;
        animation: slideDown 0.5s ease-out;
    }
    
    .toast-error {
        background: rgba(231, 76, 60, 0.15);
        border: 1px solid rgba(231, 76, 60, 0.3);
        border-radius: 12px;
        padding: 12px 20px;
        margin-bottom: 16px;
        color: #E74C3C;
        font-weight: 500;
        animation: slideDown 0.5s ease-out;
    }
    
    @keyframes slideDown {
        from { opacity: 0; transform: translateY(-20px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    .login-container {
        max-width: 400px;
        margin: 60px auto;
        padding: 40px 32px;
        background: rgba(255,255,255,0.05);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 20px;
        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
    }
    
    .login-container h1 {
        color: white;
        font-size: 28px;
        font-weight: 800;
        text-align: center;
        margin: 0;
    }
    
    .login-container p {
        color: rgba(255,255,255,0.5);
        text-align: center;
        font-size: 14px;
        margin: 4px 0 24px 0;
    }
    
    .login-container .logo-wrapper {
        text-align: center;
        margin-bottom: 16px;
    }
    
    .login-container .logo-wrapper img {
        width: 64px;
        height: 64px;
        border-radius: 12px;
    }
    
    .dhompet-header {
        background: rgba(255,255,255,0.05);
        backdrop-filter: blur(20px);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 20px;
        padding: 1.5rem 2rem;
        text-align: center;
        margin-bottom: 1.5rem;
    }
    
    .dhompet-header h1 {
        font-size: 28px;
        font-weight: 800;
        margin: 0;
        background: linear-gradient(135deg, #6C63FF, #FF6B6B, #FECA57);
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
    }
    
    .dhompet-header p {
        color: rgba(255,255,255,0.5);
        font-size: 14px;
        margin: 4px 0 0 0;
    }
    
    .metric-card {
        background: rgba(255,255,255,0.05);
        backdrop-filter: blur(16px);
        border: 1px solid rgba(255,255,255,0.06);
        border-radius: 14px;
        padding: 14px 18px;
        text-align: center;
        transition: all 0.3s;
    }
    
    .metric-card:hover {
        transform: translateY(-3px);
        border-color: rgba(108,99,255,0.3);
        box-shadow: 0 12px 40px rgba(108,99,255,0.1);
    }
    
    .metric-card .label {
        font-size: 11px;
        font-weight: 600;
        color: rgba(255,255,255,0.4);
        text-transform: uppercase;
        letter-spacing: 0.5px;
        margin: 0;
    }
    
    .metric-card .value {
        font-size: 22px;
        font-weight: 800;
        margin: 4px 0 0 0;
    }
    
    .badge-green {
        background: rgba(46, 204, 113, 0.15);
        color: #2ECC71;
        padding: 2px 10px;
        border-radius: 50px;
        font-size: 11px;
        font-weight: 600;
        white-space: nowrap;
    }
    
    .badge-red {
        background: rgba(231, 76, 60, 0.15);
        color: #E74C3C;
        padding: 2px 10px;
        border-radius: 50px;
        font-size: 11px;
        font-weight: 600;
        white-space: nowrap;
    }
    
    .stButton > button {
        background: rgba(108,99,255,0.2);
        border: 1px solid rgba(108,99,255,0.2);
        border-radius: 10px;
        color: white;
        font-weight: 600;
        padding: 10px 20px;
        transition: all 0.3s;
        width: 100%;
        font-size: 13px;
    }
    
    .stButton > button:hover {
        background: rgba(108,99,255,0.35);
        border-color: rgba(108,99,255,0.5);
        transform: translateY(-2px);
        box-shadow: 0 8px 30px rgba(108,99,255,0.2);
    }
    
    .stButton > button:disabled {
        opacity: 0.5;
        cursor: not-allowed;
        transform: none !important;
    }
    
    .stButton button[data-testid="baseButton-secondary"] {
        background: rgba(255,107,107,0.15) !important;
        border-color: rgba(255,107,107,0.2) !important;
        color: #FF6B6B !important;
    }
    
    .stButton button[data-testid="baseButton-secondary"]:hover {
        background: rgba(255,107,107,0.25) !important;
    }
    
    .stSelectbox > div, .stTextInput > div, .stNumberInput > div {
        background: rgba(255,255,255,0.05);
        border: 1px solid rgba(255,255,255,0.08);
        border-radius: 10px;
        color: white;
    }
    
    .stSelectbox label, .stTextInput label, .stNumberInput label {
        color: rgba(255,255,255,0.6);
        font-weight: 500;
        font-size: 13px;
    }
    
    .stDataFrame {
        background: rgba(255,255,255,0.03);
        border-radius: 12px;
        border: 1px solid rgba(255,255,255,0.05);
        overflow: hidden;
    }
    
    .stDataFrame table { color: rgba(255,255,255,0.9) !important; font-size: 13px !important; }
    .stDataFrame thead tr th {
        background: rgba(108,99,255,0.1) !important;
        color: rgba(255,255,255,0.6) !important;
        font-weight: 600 !important;
        font-size: 11px !important;
        text-transform: uppercase !important;
        letter-spacing: 0.5px !important;
    }
    
    .stDataFrame tbody tr {
        border-bottom: 1px solid rgba(255,255,255,0.04) !important;
    }
    
    .stDataFrame tbody tr:hover {
        background: rgba(255,255,255,0.03) !important;
    }
    
    .css-1d391kg, .css-1wrcr25 {
        background: rgba(255,255,255,0.03) !important;
        backdrop-filter: blur(20px) !important;
        border-right: 1px solid rgba(255,255,255,0.06) !important;
    }
    
    .css-1d391kg .stMarkdown, .css-1wrcr25 .stMarkdown {
        color: rgba(255,255,255,0.9) !important;
    }
    
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: white !important;
    }
    
    .stMarkdown p, .stMarkdown li {
        color: rgba(255,255,255,0.7) !important;
    }
    
    .stAlert {
        background: rgba(255,255,255,0.05) !important;
        border: 1px solid rgba(255,255,255,0.08) !important;
        border-radius: 12px !important;
        color: white !important;
    }
    
    .footer {
        text-align: center;
        padding: 16px 0;
        color: rgba(255,255,255,0.2);
        font-size: 12px;
        border-top: 1px solid rgba(255,255,255,0.05);
        margin-top: 30px;
        letter-spacing: 0.5px;
    }
    
    @media only screen and (max-width: 600px) {
        .stApp { padding: 10px; }
        .dhompet-header { padding: 1rem; }
        .dhompet-header h1 { font-size: 22px; }
        .metric-card .value { font-size: 18px; }
        .login-container { margin: 20px 10px; padding: 24px 16px; }
    }
</style>
""", unsafe_allow_html=True)

# ============================================
# LOGIN PAGE
# ============================================
def login_page():
    logo_base64 = get_logo_base64()
    
    st.markdown(f"""
    <div class="login-container">
        <div class="logo-wrapper">
            <img src="data:image/png;base64,{logo_base64}" alt="Logo">
        </div>
        <h1>Dhompet</h1>
        <p>Project Tugas Akhir • Dhaffa Harfansyah</p>
    """, unsafe_allow_html=True)
    
    tab_login, tab_register = st.tabs(["Login", "Register"])
    
    with tab_login:
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Masukkan username")
            password = st.text_input("Password", type="password", placeholder="Masukkan password")
            submitted = st.form_submit_button("Login", use_container_width=True)
            
            if submitted:
                if not username or not password:
                    st.error("Username dan password harus diisi")
                elif check_user(username, password):
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.session_state.df = load_user_data(username)
                    st.rerun()
                else:
                    st.error("Username atau password salah")
    
    with tab_register:
        with st.form("register_form"):
            new_username = st.text_input("Username", placeholder="Buat username")
            new_password = st.text_input("Password", type="password", placeholder="Buat password")
            confirm_password = st.text_input("Konfirmasi Password", type="password", placeholder="Ulangi password")
            submitted = st.form_submit_button("Register", use_container_width=True)
            
            if submitted:
                if not new_username or not new_password:
                    st.error("Semua field harus diisi")
                elif new_password != confirm_password:
                    st.error("Password tidak sama")
                elif len(new_password) < 4:
                    st.error("Password minimal 4 karakter")
                else:
                    df_users = load_users()
                    if new_username in df_users['username'].values:
                        st.error("Username sudah dipakai")
                    else:
                        save_user(new_username, hash_password(new_password))
                        st.success(f"Akun {new_username} berhasil dibuat! Silakan login.")
    
    st.markdown("</div>", unsafe_allow_html=True)

# ============================================
# LOGOUT
# ============================================
def logout():
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.df = pd.DataFrame()
    st.session_state.submitted = False
    st.rerun()

# ============================================
# MAIN APP
# ============================================
def main_app():
    username = st.session_state.username
    df = st.session_state.df
    
    # HEADER
    logo_base64 = get_logo_base64()
    
    st.markdown(f"""
    <div class="dhompet-header">
        <div style="display: flex; align-items: center; justify-content: center; gap: 12px;">
            <img src="data:image/png;base64,{logo_base64}" style="width: 36px; height: 36px; border-radius: 8px;">
            <h1>Dhompet</h1>
        </div>
        <p>Halo {username} • Selamat datang di project akhir Bisnis Analitik dan Big Data</p>
    </div>
    """, unsafe_allow_html=True)
    
    # SIDEBAR
    with st.sidebar:
        st.markdown(f"### 👤 {username}")
        st.markdown("---")
        
        menu = st.radio(
            "Menu",
            ["Dashboard", "Tabel Data", "Tambah Transaksi", "Laporan", "Prediksi"],
            index=0
        )
        
        st.markdown("---")
        if st.button("Logout", use_container_width=True):
            logout()
    
    # ============================================
    # DASHBOARD
    # ============================================
    if menu == "Dashboard":
        st.markdown("### Ringkasan Keuangan")
        
        if not df.empty:
            total_pemasukan = df[df['Kategori'] == 'Pemasukan']['Pemasukan'].sum()
            total_pengeluaran = df[df['Kategori'] == 'Pengeluaran']['Pengeluaran'].sum()
            saldo_akhir = df['Saldo'].iloc[-1] if not df.empty else 0
            
            hari_ini_df = get_hari_ini_user(df)
            pemasukan_hari_ini = hari_ini_df[hari_ini_df['Kategori'] == 'Pemasukan']['Pemasukan'].sum()
            pengeluaran_hari_ini = hari_ini_df[hari_ini_df['Kategori'] == 'Pengeluaran']['Pengeluaran'].sum()
            total_hari_ini = pemasukan_hari_ini - pengeluaran_hari_ini
            
            col1, col2, col3, col4 = st.columns(4)
            
            with col1:
                st.markdown(f"""
                <div class="metric-card">
                    <p class="label">💰 Pemasukan</p>
                    <p class="value" style="color: #2ECC71;">{format_rupiah(total_pemasukan)}</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="metric-card">
                    <p class="label">💸 Pengeluaran</p>
                    <p class="value" style="color: #E74C3C;">{format_rupiah(total_pengeluaran)}</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                warna = "#2ECC71" if saldo_akhir >= 0 else "#E74C3C"
                st.markdown(f"""
                <div class="metric-card">
                    <p class="label">💎 Saldo Akhir</p>
                    <p class="value" style="color: {warna};">{format_rupiah(saldo_akhir)}</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                warna_hari = "#2ECC71" if total_hari_ini >= 0 else "#E74C3C"
                st.markdown(f"""
                <div class="metric-card">
                    <p class="label">📅 Transaksi Hari Ini</p>
                    <p class="value" style="color: {warna_hari};">{format_rupiah(total_hari_ini)}</p>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("---")
            
            # GRAFIK
            col1, col2 = st.columns(2)
            
            with col1:
                st.caption("Tren Saldo")
                if len(df) > 1:
                    fig, ax = plt.subplots(figsize=(6, 2.5))
                    ax.plot(df['Tanggal'], df['Saldo'], marker='o', linewidth=2, color='#6C63FF', markersize=4)
                    ax.fill_between(df['Tanggal'], df['Saldo'], alpha=0.15, color='#6C63FF')
                    ax.set_xlabel('Tanggal', fontsize=8)
                    ax.set_ylabel('Saldo', fontsize=8)
                    ax.tick_params(labelsize=7)
                    ax.set_facecolor('none')
                    fig.patch.set_facecolor('none')
                    ax.grid(True, alpha=0.1)
                    plt.xticks(rotation=45, ha='right')
                    plt.tight_layout()
                    st.pyplot(fig)
            
            with col2:
                st.caption("Pengeluaran per Kategori")
                pengeluaran_kategori = df[df['Kategori'] == 'Pengeluaran'].groupby('Deskripsi')['Pengeluaran'].sum()
                if not pengeluaran_kategori.empty:
                    fig, ax = plt.subplots(figsize=(6, 2.5))
                    colors = ['#6C63FF', '#FF6B6B', '#FECA57', '#48DBFB', '#FF9FF3']
                    ax.pie(pengeluaran_kategori.values, labels=pengeluaran_kategori.index,
                           autopct='%1.1f%%', colors=colors[:len(pengeluaran_kategori)],
                           textprops={'fontsize': 8, 'color': 'white'})
                    st.pyplot(fig)
            
            st.markdown("---")
            
            # === TABEL MINIMALIS ===
            st.markdown("### Transaksi Terakhir")
            st.caption("🗑️ Klik ikon hapus di kolom paling kanan")
            
            if not df.empty:
                display_df = df.tail(10).copy()
                
                # Header tabel
                col1, col2, col3, col4, col5, col6, col7 = st.columns([1.2, 1.2, 2.2, 1.5, 1.5, 1.5, 0.5])
                col1.markdown("**Tanggal**")
                col2.markdown("**Kategori**")
                col3.markdown("**Deskripsi**")
                col4.markdown("**Pemasukan**")
                col5.markdown("**Pengeluaran**")
                col6.markdown("**Saldo**")
                col7.markdown("**🗑️**")
                st.markdown("---")
                
                for idx in display_df.index:
                    row = display_df.loc[idx]
                    
                    col1, col2, col3, col4, col5, col6, col7 = st.columns([1.2, 1.2, 2.2, 1.5, 1.5, 1.5, 0.5])
                    
                    col1.write(row['Tanggal'].strftime('%d/%m/%Y'))
                    
                    if row['Kategori'] == 'Pemasukan':
                        col2.markdown(f'<span class="badge-green">Pemasukan</span>', unsafe_allow_html=True)
                    else:
                        col2.markdown(f'<span class="badge-red">Pengeluaran</span>', unsafe_allow_html=True)
                    
                    col3.write(row['Deskripsi'])
                    col4.write(format_rupiah(row['Pemasukan']) if row['Pemasukan'] > 0 else "-")
                    col5.write(format_rupiah(row['Pengeluaran']) if row['Pengeluaran'] > 0 else "-")
                    col6.write(format_rupiah(row['Saldo']))
                    
                    if col7.button("🗑️", key=f"del_{idx}_{username}", help="Hapus transaksi"):
                        df_baru, success, message = hapus_transaksi_user(username, idx)
                        if success:
                            st.success(message)
                            st.balloons()
                            st.session_state.df = load_user_data(username)
                            st.rerun()
                        else:
                            st.error(message)
                
                st.caption(f"📊 Menampilkan 10 dari {len(df)} transaksi")
            else:
                st.info("Belum ada transaksi")
        
        else:
            st.info("Belum ada data. Tambahkan transaksi pertamamu!")
    
    # ============================================
    # TABEL DATA
    # ============================================
    elif menu == "Tabel Data":
        st.markdown("### Semua Data Transaksi")
        st.caption("🗑️ Klik ikon hapus di kolom paling kanan")
        
        if not df.empty:
            col1, col2 = st.columns(2)
            with col1:
                kategori_filter = st.selectbox("Filter Kategori", ["Semua", "Pemasukan", "Pengeluaran"])
            with col2:
                today = datetime.now().date()
                min_date = df['Tanggal'].min().date() if not df.empty else today
                date_range = st.date_input("Rentang Tanggal", [min_date, today])
            
            filtered_df = df.copy()
            if kategori_filter != "Semua":
                filtered_df = filtered_df[filtered_df['Kategori'] == kategori_filter]
            if len(date_range) == 2:
                filtered_df = filtered_df[
                    (filtered_df['Tanggal'].dt.date >= date_range[0]) &
                    (filtered_df['Tanggal'].dt.date <= date_range[1])
                ]
            
            if not filtered_df.empty:
                col1, col2, col3, col4, col5, col6, col7 = st.columns([1.2, 1.2, 2.2, 1.5, 1.5, 1.5, 0.5])
                col1.markdown("**Tanggal**")
                col2.markdown("**Kategori**")
                col3.markdown("**Deskripsi**")
                col4.markdown("**Pemasukan**")
                col5.markdown("**Pengeluaran**")
                col6.markdown("**Saldo**")
                col7.markdown("**🗑️**")
                st.markdown("---")
                
                for idx in filtered_df.index:
                    row = filtered_df.loc[idx]
                    
                    col1, col2, col3, col4, col5, col6, col7 = st.columns([1.2, 1.2, 2.2, 1.5, 1.5, 1.5, 0.5])
                    
                    col1.write(row['Tanggal'].strftime('%d/%m/%Y'))
                    
                    if row['Kategori'] == 'Pemasukan':
                        col2.markdown(f'<span class="badge-green">Pemasukan</span>', unsafe_allow_html=True)
                    else:
                        col2.markdown(f'<span class="badge-red">Pengeluaran</span>', unsafe_allow_html=True)
                    
                    col3.write(row['Deskripsi'])
                    col4.write(format_rupiah(row['Pemasukan']) if row['Pemasukan'] > 0 else "-")
                    col5.write(format_rupiah(row['Pengeluaran']) if row['Pengeluaran'] > 0 else "-")
                    col6.write(format_rupiah(row['Saldo']))
                    
                    if col7.button("🗑️", key=f"del_all_{idx}_{username}", help="Hapus transaksi"):
                        df_baru, success, message = hapus_transaksi_user(username, idx)
                        if success:
                            st.success(message)
                            st.balloons()
                            st.session_state.df = load_user_data(username)
                            st.rerun()
                        else:
                            st.error(message)
                
                st.caption(f"📊 Total {len(filtered_df)} transaksi")
            else:
                st.info("Tidak ada data dengan filter tersebut")
        else:
            st.info("Belum ada data")
    
    # ============================================
    # TAMBAH TRANSAKSI (DENGAN ANTI-DOUBLE)
    # ============================================
    elif menu == "Tambah Transaksi":
        st.markdown("### Tambah Transaksi")
        
        # Reset submitted state saat halaman dimuat
        st.session_state.submitted = False
        
        col1, col2 = st.columns(2)
        with col1:
            tanggal = st.date_input("Tanggal", datetime.now())
            kategori = st.selectbox("Kategori", ["Pemasukan", "Pengeluaran"])
            deskripsi = st.text_input("Deskripsi", placeholder="Contoh: Gaji, Makan siang")
        with col2:
            nominal = st.number_input("Nominal (Rp)", min_value=0, step=10000, value=100000)
            if kategori == "Pemasukan":
                st.success("Pemasukan — Uang masuk")
            else:
                st.error("Pengeluaran — Uang keluar")
        
        # Tombol simpan dengan disabled jika sudah submit
        tombol_disabled = st.session_state.submitted
        
        if st.button("💾 Simpan Transaksi", use_container_width=True, disabled=tombol_disabled):
            if not deskripsi:
                st.error("❌ Deskripsi tidak boleh kosong")
            elif nominal <= 0:
                st.error("❌ Nominal harus lebih dari 0")
            else:
                # Set submitted = True untuk mencegah double click
                st.session_state.submitted = True
                
                success, message = tambah_transaksi_user(username, tanggal, kategori, deskripsi, nominal)
                if success:
                    st.success(message)
                    st.balloons()
                    st.session_state.df = load_user_data(username)
                    # Reset submitted setelah 2 detik (via rerun)
                    st.rerun()
                else:
                    st.error(message)
                    st.session_state.submitted = False
    
    # ============================================
    # LAPORAN
    # ============================================
    elif menu == "Laporan":
        st.markdown("### Laporan Keuangan")
        
        if not df.empty:
            total_pemasukan = df[df['Kategori'] == 'Pemasukan']['Pemasukan'].sum()
            total_pengeluaran = df[df['Kategori'] == 'Pengeluaran']['Pengeluaran'].sum()
            saldo_akhir = total_pemasukan - total_pengeluaran
            
            col1, col2, col3 = st.columns(3)
            col1.metric("Total Pemasukan", format_rupiah(total_pemasukan))
            col2.metric("Total Pengeluaran", format_rupiah(total_pengeluaran))
            col3.metric("Saldo Akhir", format_rupiah(saldo_akhir))
            
            st.markdown("---")
            
            col1, col2 = st.columns(2)
            with col1:
                st.markdown("**Top 5 Pengeluaran**")
                top_pengeluaran = df[df['Kategori'] == 'Pengeluaran'].groupby('Deskripsi')['Pengeluaran'].sum().sort_values(ascending=False).head(5)
                if not top_pengeluaran.empty:
                    for i, (kategori, nominal) in enumerate(top_pengeluaran.items(), 1):
                        st.write(f"{i}. {kategori}: {format_rupiah(nominal)}")
                else:
                    st.info("Belum ada pengeluaran")
            
            with col2:
                st.markdown("**Top 5 Pemasukan**")
                top_pemasukan = df[df['Kategori'] == 'Pemasukan'].groupby('Deskripsi')['Pemasukan'].sum().sort_values(ascending=False).head(5)
                if not top_pemasukan.empty:
                    for i, (kategori, nominal) in enumerate(top_pemasukan.items(), 1):
                        st.write(f"{i}. {kategori}: {format_rupiah(nominal)}")
                else:
                    st.info("Belum ada pemasukan")
            
            st.markdown("---")
            
            st.markdown("**Rekomendasi**")
            if total_pengeluaran > total_pemasukan:
                st.error("⚠️ Anda mengalami defisit! Kurangi pengeluaran.")
            elif total_pengeluaran > total_pemasukan * 0.7:
                st.warning("📊 Pengeluaran cukup tinggi. Waspada!")
            else:
                st.success("✅ Keuangan sehat! Pertahankan.")
        else:
            st.info("Belum ada data")
    
        # ============================================
    # PREDIKSI (FIXED)
    # ============================================
    elif menu == "Prediksi":
        st.markdown("### 📈 Prediksi Saldo 7 Hari ke Depan")
        
        if not df.empty and len(df) >= 3:
            prediksi, slope, intercept = prediksi_saldo(df)
            
            if prediksi is not None:
                saldo_terakhir = df['Saldo'].iloc[-1]
                
                # Tampilkan prediksi
                prediksi_data = []
                for i, saldo_pred in enumerate(prediksi, 1):
                    status = "🟢 Naik" if saldo_pred > saldo_terakhir else "🔴 Turun" if saldo_pred < saldo_terakhir else "🟡 Stabil"
                    prediksi_data.append({
                        'Hari ke-': i,
                        'Prediksi Saldo': format_rupiah(saldo_pred),
                        'Status': status
                    })
                
                prediksi_df = pd.DataFrame(prediksi_data)
                st.dataframe(prediksi_df, use_container_width=True, hide_index=True)
                
                # === GRAFIK PREDIKSI ===
                fig, ax = plt.subplots(figsize=(8, 2.5))
                
                # Ambil 7 hari terakhir untuk historis
                df_historis = df.tail(7)
                hari = list(range(len(df)-7, len(df)))
                saldo_historis = df_historis['Saldo'].values
                
                # PASTIKAN PANJANG SAMA
                if len(hari) != len(saldo_historis):
                    hari = list(range(len(df)-len(saldo_historis), len(df)))
                
                hari_prediksi = list(range(len(df), len(df)+7))
                
                # Plot data historis (PASTIKAN INDENTASI 12 SPASI)
                ax.plot(hari, saldo_historis, 'o-', label='Historis', color='#6C63FF', linewidth=2, markersize=4)
                
                # Plot prediksi
                ax.plot(hari_prediksi, prediksi, 'o--', label='Prediksi', color='#FF6B6B', linewidth=2, markersize=4)
                
                # Garis pemisah
                ax.axvline(x=len(df)-1, color='gray', linestyle='--', alpha=0.3)
                
                # Label dan title
                ax.set_xlabel('Hari ke-', fontsize=8)
                ax.set_ylabel('Saldo', fontsize=8)
                ax.set_title('Prediksi 7 Hari ke Depan', fontsize=10)
                ax.legend(fontsize=8)
                ax.grid(True, alpha=0.1)
                ax.set_facecolor('none')
                fig.patch.set_facecolor('none')
                plt.tight_layout()
                st.pyplot(fig)
                
                # Interpretasi
                if slope is not None:
                    if slope < 0:
                        st.warning("⚠️ Saldo cenderung **turun**. Kurangi pengeluaran atau cari pemasukan tambahan!")
                    elif slope > 0:
                        st.success("✅ Saldo cenderung **naik**. Pertahankan kebiasaan baik ini!")
                    else:
                        st.info("🟡 Saldo cenderung **stabil**. Tetap jaga keuangan!")
            else:
                st.error("❌ Gagal melakukan prediksi. Pastikan data cukup.")
        else:
            st.info("📊 Data minimal 3 hari untuk melakukan prediksi.")
            st.caption("Semakin banyak data, semakin akurat prediksi.")
    # FOOTER
    st.markdown(
        f'<p class="footer">Dhompet — {username} • Project Ujian Akhir</p>',
        unsafe_allow_html=True
    )

# ============================================
# MAIN
# ============================================
if st.session_state.logged_in:
    main_app()
else:
    login_page()