# ============================================
# 💎 DHOMPET WEB 4.0
# - Multi-User Login System
# - Data Terpisah per User
# - Password Hashing
# - Session Management
# ============================================

import streamlit as st
import pandas as pd
import csv
import os
import hashlib
from datetime import datetime
import matplotlib.pyplot as plt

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

# ============================================
# FILE & FOLDER SETUP
# ============================================
DATA_FOLDER = "dhompet_data"
USERS_FILE = os.path.join(DATA_FOLDER, "users.csv")

# Buat folder data
if not os.path.exists(DATA_FOLDER):
    os.makedirs(DATA_FOLDER)

# ============================================
# FUNGSI USER MANAGEMENT
# ============================================
def hash_password(password):
    """Hash password pake SHA256"""
    return hashlib.sha256(password.encode()).hexdigest()

def load_users():
    """Load daftar user dari CSV"""
    if os.path.exists(USERS_FILE):
        df = pd.read_csv(USERS_FILE)
        return df
    return pd.DataFrame(columns=['username', 'password_hash'])

def save_user(username, password_hash):
    """Simpan user baru"""
    df = load_users()
    new_user = pd.DataFrame({
        'username': [username],
        'password_hash': [password_hash]
    })
    df = pd.concat([df, new_user], ignore_index=True)
    df.to_csv(USERS_FILE, index=False)
    return True

def check_user(username, password):
    """Cek login user"""
    df = load_users()
    if df.empty:
        return False
    user = df[df['username'] == username]
    if user.empty:
        return False
    return user.iloc[0]['password_hash'] == hash_password(password)

def get_user_data_file(username):
    """Dapatkan file data untuk user tertentu"""
    return os.path.join(DATA_FOLDER, f"user_{username}.csv")

# ============================================
# FUNGSI DATA USER
# ============================================
def load_user_data(username):
    """Load data keuangan user tertentu"""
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
    """Simpan data keuangan user tertentu"""
    file_path = get_user_data_file(username)
    df_copy = df.copy()
    if not df_copy.empty and 'Tanggal' in df_copy.columns:
        if pd.api.types.is_datetime64_any_dtype(df_copy['Tanggal']):
            df_copy['Tanggal'] = df_copy['Tanggal'].dt.strftime('%d/%m/%Y')
        else:
            df_copy['Tanggal'] = pd.to_datetime(df_copy['Tanggal'], errors='coerce').dt.strftime('%d/%m/%Y')
    df_copy.to_csv(file_path, index=False, encoding='utf-8')

def get_hari_ini_user(df):
    """Filter data hari ini"""
    if df.empty:
        return pd.DataFrame()
    today = datetime.now().date()
    return df[df['Tanggal'].dt.date == today]

def format_rupiah(nilai):
    """Format rupiah dengan titik"""
    if nilai == 0 or nilai is None:
        return "Rp 0"
    return f"Rp {nilai:,.0f}".replace(',', '.')

# ============================================
# FUNGSI TRANSAKSI USER
# ============================================
def tambah_transaksi_user(username, tanggal, kategori, deskripsi, nominal):
    """Tambah transaksi untuk user tertentu"""
    pemasukan = nominal if kategori == 'Pemasukan' else 0
    pengeluaran = nominal if kategori == 'Pengeluaran' else 0
    
    df = load_user_data(username)
    if not df.empty:
        saldo_terakhir = df['Saldo'].iloc[-1]
    else:
        saldo_terakhir = 0
    
    saldo_baru = saldo_terakhir + pemasukan - pengeluaran
    
    if isinstance(tanggal, str):
        tanggal = pd.to_datetime(tanggal, format='%d/%m/%Y')
    else:
        tanggal = pd.to_datetime(tanggal)
    
    new_row = pd.DataFrame({
        'Tanggal': [tanggal],
        'Kategori': [kategori],
        'Deskripsi': [deskripsi],
        'Pemasukan': [pemasukan],
        'Pengeluaran': [pengeluaran],
        'Saldo': [saldo_baru]
    })
    
    if df.empty:
        df = new_row
    else:
        df = pd.concat([df, new_row], ignore_index=True)
    
    save_user_data(username, df)
    return True

def hapus_transaksi_user(username, index_hapus):
    """Hapus transaksi user tertentu"""
    df = load_user_data(username)
    if index_hapus in df.index:
        df = df.drop(index_hapus).reset_index(drop=True)
        
        if not df.empty:
            for i in range(len(df)):
                if i == 0:
                    df.at[i, 'Saldo'] = df.at[i, 'Pemasukan'] - df.at[i, 'Pengeluaran']
                else:
                    df.at[i, 'Saldo'] = df.at[i-1, 'Saldo'] + df.at[i, 'Pemasukan'] - df.at[i, 'Pengeluaran']
        
        save_user_data(username, df)
        return df, True
    return df, False

# ============================================
# CSS STYLING
# ============================================
st.markdown("""
<style>
    /* IMPORT FONT */
    @import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;600;700;800;900&display=swap');
    
    * { font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif; }
    
    .stApp {
        background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
        min-height: 100vh;
    }
    
    @keyframes fadeInUp {
        from { opacity: 0; transform: translateY(40px); }
        to { opacity: 1; transform: translateY(0); }
    }
    
    @keyframes float {
        0%, 100% { transform: translateY(0px); }
        50% { transform: translateY(-12px); }
    }
    
    @keyframes glowPulse {
        0%, 100% { box-shadow: 0 0 20px rgba(108, 99, 255, 0.3); }
        50% { box-shadow: 0 0 50px rgba(108, 99, 255, 0.6); }
    }
    
    .login-container {
        max-width: 420px;
        margin: 60px auto;
        padding: 40px 32px;
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 24px;
        animation: fadeInUp 0.6s ease-out;
        box-shadow: 0 20px 60px rgba(0,0,0,0.3);
    }
    
    .login-container h1 {
        color: white;
        font-size: 28px;
        font-weight: 800;
        text-align: center;
        margin-bottom: 4px;
    }
    
    .login-container p {
        color: rgba(255, 255, 255, 0.5);
        text-align: center;
        font-size: 14px;
        margin-bottom: 24px;
    }
    
    .login-container .logo-wrapper {
        text-align: center;
        margin-bottom: 16px;
    }
    
    .login-container .logo-wrapper img {
        width: 64px;
        height: 64px;
        animation: float 3s ease-in-out infinite;
    }
    
    .dhompet-header {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(20px);
        -webkit-backdrop-filter: blur(20px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 24px;
        padding: 1.5rem 2rem;
        text-align: center;
        margin-bottom: 1.5rem;
        animation: fadeInUp 0.8s ease-out, glowPulse 4s infinite;
    }
    
    .dhompet-header h1 {
        font-size: 32px;
        font-weight: 900;
        margin: 0;
        background: linear-gradient(135deg, #6C63FF, #FF6B6B, #FECA57);
        background-size: 300% 300%;
        -webkit-background-clip: text;
        -webkit-text-fill-color: transparent;
        animation: shimmer 4s ease-in-out infinite;
    }
    
    @keyframes shimmer {
        0% { background-position: 0% 50%; }
        50% { background-position: 100% 50%; }
        100% { background-position: 0% 50%; }
    }
    
    .metric-card {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(16px);
        -webkit-backdrop-filter: blur(16px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 16px;
        padding: 16px 20px;
        text-align: center;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        animation: fadeInUp 0.6s ease-out;
    }
    
    .metric-card:hover {
        transform: translateY(-6px);
        border-color: rgba(108, 99, 255, 0.3);
        box-shadow: 0 20px 60px rgba(108, 99, 255, 0.15);
    }
    
    .metric-card .label {
        font-size: 11px;
        font-weight: 600;
        color: rgba(255, 255, 255, 0.5);
        text-transform: uppercase;
        letter-spacing: 1px;
        margin: 0;
    }
    
    .metric-card .value {
        font-size: 24px;
        font-weight: 800;
        margin: 6px 0 0 0;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, rgba(108, 99, 255, 0.8), rgba(108, 99, 255, 0.4));
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.15);
        border-radius: 12px;
        color: white;
        font-weight: 700;
        padding: 12px 24px;
        transition: all 0.4s cubic-bezier(0.175, 0.885, 0.32, 1.275);
        font-size: 13px;
        letter-spacing: 0.5px;
        width: 100%;
    }
    
    .stButton > button:hover {
        transform: translateY(-3px);
        box-shadow: 0 16px 40px rgba(108, 99, 255, 0.4);
        border-color: rgba(108, 99, 255, 0.5);
    }
    
    .stButton button[data-testid="baseButton-secondary"] {
        background: rgba(255, 107, 107, 0.2) !important;
        border: 1px solid rgba(255, 107, 107, 0.3) !important;
        color: #FF6B6B !important;
    }
    
    .stButton button[data-testid="baseButton-secondary"]:hover {
        background: rgba(255, 107, 107, 0.3) !important;
        border-color: #FF6B6B !important;
    }
    
    .stSelectbox > div, .stTextInput > div, .stNumberInput > div {
        background: rgba(255, 255, 255, 0.05);
        backdrop-filter: blur(12px);
        -webkit-backdrop-filter: blur(12px);
        border: 1px solid rgba(255, 255, 255, 0.08);
        border-radius: 12px;
        color: white;
    }
    
    .stSelectbox label, .stTextInput label, .stNumberInput label {
        color: rgba(255, 255, 255, 0.7);
        font-weight: 500;
    }
    
    .stDataFrame {
        background: rgba(255, 255, 255, 0.03);
        border-radius: 16px;
        border: 1px solid rgba(255, 255, 255, 0.05);
        overflow: hidden;
    }
    
    .stDataFrame table { color: rgba(255, 255, 255, 0.9) !important; }
    .stDataFrame thead tr th {
        background: rgba(108, 99, 255, 0.15) !important;
        color: rgba(255, 255, 255, 0.8) !important;
        font-weight: 600 !important;
    }
    
    .stDataFrame tbody tr {
        border-bottom: 1px solid rgba(255, 255, 255, 0.05) !important;
    }
    
    .stDataFrame tbody tr:hover {
        background: rgba(108, 99, 255, 0.05) !important;
    }
    
    .stAlert {
        background: rgba(255, 255, 255, 0.05) !important;
        backdrop-filter: blur(12px) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 12px !important;
        color: white !important;
    }
    
    .streamlit-expanderHeader {
        background: rgba(255, 255, 255, 0.05) !important;
        backdrop-filter: blur(12px) !important;
        border: 1px solid rgba(255, 255, 255, 0.08) !important;
        border-radius: 16px !important;
        color: rgba(255, 255, 255, 0.9) !important;
        font-weight: 600 !important;
        padding: 12px 20px !important;
        transition: all 0.3s ease !important;
    }
    
    .streamlit-expanderHeader:hover {
        background: rgba(255, 255, 255, 0.08) !important;
        border-color: rgba(108, 99, 255, 0.3) !important;
    }
    
    .streamlit-expanderContent {
        background: rgba(255, 255, 255, 0.03) !important;
        border-radius: 0 0 16px 16px !important;
        padding: 16px !important;
        border: 1px solid rgba(255, 255, 255, 0.05) !important;
        border-top: none !important;
    }
    
    .css-1d391kg, .css-1wrcr25 {
        background: rgba(255, 255, 255, 0.05) !important;
        backdrop-filter: blur(20px) !important;
        border-right: 1px solid rgba(255, 255, 255, 0.08) !important;
    }
    
    .css-1d391kg .stMarkdown, .css-1wrcr25 .stMarkdown {
        color: rgba(255, 255, 255, 0.9) !important;
    }
    
    .stMarkdown h1, .stMarkdown h2, .stMarkdown h3 {
        color: white !important;
    }
    
    .stMarkdown p, .stMarkdown li {
        color: rgba(255, 255, 255, 0.8) !important;
    }
    
    .footer {
        text-align: center;
        padding: 20px 0;
        color: rgba(255, 255, 255, 0.3);
        font-size: 12px;
        border-top: 1px solid rgba(255, 255, 255, 0.05);
        margin-top: 40px;
        letter-spacing: 1px;
    }
    
    @media only screen and (max-width: 600px) {
        .stApp { padding: 10px; }
        .dhompet-header { padding: 1rem; }
        .dhompet-header h1 { font-size: 24px; }
        .metric-card .value { font-size: 18px; }
        .login-container { margin: 20px 10px; padding: 24px 16px; }
    }
</style>
""", unsafe_allow_html=True)

# ============================================
# FUNCTION: LOGIN PAGE
# ============================================
def login_page():
    # Logo
    logo_base64 = ""
    if os.path.exists("logo.png"):
        import base64
        with open("logo.png", "rb") as f:
            logo_base64 = base64.b64encode(f.read()).decode()
    
    st.markdown(f"""
    <div class="login-container">
        <div class="logo-wrapper">
            <img src="data:image/png;base64,{logo_base64}" alt="Logo">
        </div>
        <h1>Dhompet</h1>
        <p>Nabung, Nge-track, Nge-hits!</p>
    """, unsafe_allow_html=True)
    
    tab_login, tab_register = st.tabs(["🔐 Login", "📝 Register"])
    
    with tab_login:
        with st.form("login_form"):
            username = st.text_input("Username", placeholder="Masukkan username")
            password = st.text_input("Password", type="password", placeholder="Masukkan password")
            submitted = st.form_submit_button("Login", use_container_width=True)
            
            if submitted:
                if not username or not password:
                    st.error("❌ Username dan password harus diisi!")
                elif check_user(username, password):
                    st.session_state.logged_in = True
                    st.session_state.username = username
                    st.session_state.df = load_user_data(username)
                    st.success(f"✅ Selamat datang, {username}! 🎉")
                    st.rerun()
                else:
                    st.error("❌ Username atau password salah!")
    
    with tab_register:
        with st.form("register_form"):
            new_username = st.text_input("Username", placeholder="Buat username")
            new_password = st.text_input("Password", type="password", placeholder="Buat password")
            confirm_password = st.text_input("Konfirmasi Password", type="password", placeholder="Ulangi password")
            submitted = st.form_submit_button("Register", use_container_width=True)
            
            if submitted:
                if not new_username or not new_password:
                    st.error("❌ Semua field harus diisi!")
                elif new_password != confirm_password:
                    st.error("❌ Password tidak sama!")
                elif len(new_password) < 4:
                    st.error("❌ Password minimal 4 karakter!")
                else:
                    df_users = load_users()
                    if new_username in df_users['username'].values:
                        st.error("❌ Username sudah dipakai!")
                    else:
                        save_user(new_username, hash_password(new_password))
                        st.success(f"✅ Akun {new_username} berhasil dibuat! Silakan login. 🎉")
    
    st.markdown("</div>", unsafe_allow_html=True)

# ============================================
# FUNCTION: LOGOUT
# ============================================
def logout():
    st.session_state.logged_in = False
    st.session_state.username = None
    st.session_state.df = pd.DataFrame()
    st.rerun()

# ============================================
# FUNCTION: MAIN APP (SETELAH LOGIN)
# ============================================
def main_app():
    username = st.session_state.username
    df = st.session_state.df
    
    # ============================================
    # HEADER
    # ============================================
    import base64
    logo_base64 = ""
    if os.path.exists("logo.png"):
        with open("logo.png", "rb") as f:
            logo_base64 = base64.b64encode(f.read()).decode()
    
    st.markdown(f"""
    <div class="dhompet-header">
        <div style="display: flex; align-items: center; justify-content: center; gap: 12px; flex-wrap: wrap;">
            <img src="data:image/png;base64,{logo_base64}" style="width: 40px; height: 40px; object-fit: contain; border-radius: 10px; background: rgba(108,99,255,0.15); padding: 4px;">
            <h1>Dhompet</h1>
        </div>
        <p style="color: rgba(255,255,255,0.6); margin: 2px 0 0 0; font-size: 14px;">
            👤 {username} 
            <span style="margin: 0 8px;">|</span> 
            💰 Manajemen Keuangan Pribadi
        </p>
        <p style="font-size: 11px; opacity: 0.5; margin-top: 4px;">⭐ Project Ujian Akhir Semester ⭐</p>
    </div>
    """, unsafe_allow_html=True)
    
    # ============================================
    # SIDEBAR
    # ============================================
    with st.sidebar:
        st.markdown(f"### 👤 {username}")
        st.markdown("---")
        
        menu = st.radio(
            "📋 Menu",
            ["🏠 Dashboard", "📋 Tabel Data", "📝 Tambah Transaksi", "📊 Laporan", "🔮 Prediksi"],
            index=0
        )
        
        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True):
            logout()
        
        st.caption("💡 Tips: Klik menu di atas")
    
    # ============================================
    # MENU 1: DASHBOARD
    # ============================================
    if menu == "🏠 Dashboard":
        st.markdown("### 📊 Ringkasan Keuangan")
        
        if not df.empty:
            total_pemasukan = df[df['Kategori'] == 'Pemasukan']['Pemasukan'].sum()
            total_pengeluaran = df[df['Kategori'] == 'Pengeluaran']['Pengeluaran'].sum()
            saldo_akhir = df['Saldo'].iloc[-1] if not df.empty else 0
            
            hari_ini_df = get_hari_ini_user(df)
            pemasukan_hari_ini = hari_ini_df[hari_ini_df['Kategori'] == 'Pemasukan']['Pemasukan'].sum()
            pengeluaran_hari_ini = hari_ini_df[hari_ini_df['Kategori'] == 'Pengeluaran']['Pengeluaran'].sum()
            total_hari_ini = pemasukan_hari_ini - pengeluaran_hari_ini
            
            col1, col2 = st.columns(2)
            col3, col4 = st.columns(2)
            
            with col1:
                st.markdown(f"""
                <div class="metric-card" style="border-left: 4px solid #2ECC71;">
                    <p class="label">💰 Total Pemasukan</p>
                    <p class="value" style="color: #2ECC71;">{format_rupiah(total_pemasukan)}</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col2:
                st.markdown(f"""
                <div class="metric-card" style="border-left: 4px solid #E74C3C;">
                    <p class="label">💸 Total Pengeluaran</p>
                    <p class="value" style="color: #E74C3C;">{format_rupiah(total_pengeluaran)}</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col3:
                warna = "#2ECC71" if saldo_akhir >= 0 else "#E74C3C"
                st.markdown(f"""
                <div class="metric-card" style="border-left: 4px solid {warna};">
                    <p class="label">💎 Saldo Akhir</p>
                    <p class="value" style="color: {warna};">{format_rupiah(saldo_akhir)}</p>
                </div>
                """, unsafe_allow_html=True)
            
            with col4:
                warna_hari = "#2ECC71" if total_hari_ini >= 0 else "#E74C3C"
                st.markdown(f"""
                <div class="metric-card" style="border-left: 4px solid #F39C12;">
                    <p class="label">📅 Transaksi Hari Ini</p>
                    <p class="value" style="color: {warna_hari};">{format_rupiah(total_hari_ini)}</p>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("---")
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.caption("📈 Tren Saldo")
                if len(df) > 1:
                    fig, ax = plt.subplots(figsize=(6, 3))
                    ax.plot(df['Tanggal'], df['Saldo'], marker='o', linewidth=2, color='#6C63FF')
                    ax.fill_between(df['Tanggal'], df['Saldo'], alpha=0.2, color='#6C63FF')
                    ax.set_xlabel('Tanggal', fontsize=8)
                    ax.set_ylabel('Saldo (Rp)', fontsize=8)
                    ax.tick_params(labelsize=7)
                    ax.set_facecolor('rgba(0,0,0,0)')
                    fig.patch.set_facecolor('rgba(0,0,0,0)')
                    ax.grid(True, alpha=0.2)
                    plt.xticks(rotation=45, ha='right')
                    plt.tight_layout()
                    st.pyplot(fig)
            
            with col2:
                st.caption("🍩 Pengeluaran per Kategori")
                pengeluaran_kategori = df[df['Kategori'] == 'Pengeluaran'].groupby('Deskripsi')['Pengeluaran'].sum()
                if not pengeluaran_kategori.empty:
                    fig, ax = plt.subplots(figsize=(6, 3))
                    colors = ['#6C63FF', '#FF6B6B', '#FECA57', '#48DBFB', '#FF9FF3']
                    ax.pie(pengeluaran_kategori.values, labels=pengeluaran_kategori.index,
                           autopct='%1.1f%%', colors=colors[:len(pengeluaran_kategori)], textprops={'fontsize': 8, 'color': 'white'})
                    st.pyplot(fig)
            
            st.markdown("---")
            st.markdown("### 📋 3 Tabel Utama Dhompet")
            st.caption("💡 Klik tombol 🗑️ di setiap baris untuk hapus transaksi")
            
            # ============================================
            # TABEL 1: SEMUA TRANSAKSI
            # ============================================
            with st.expander("📋 Tabel 1: Semua Transaksi (Riwayat Lengkap)", expanded=True):
                if not df.empty:
                    display_df = df.copy()
                    display_df['Tanggal'] = display_df['Tanggal'].dt.strftime('%d/%m/%Y')
                    display_df['Pemasukan'] = display_df['Pemasukan'].apply(lambda x: format_rupiah(x) if x > 0 else "-")
                    display_df['Pengeluaran'] = display_df['Pengeluaran'].apply(lambda x: format_rupiah(x) if x > 0 else "-")
                    display_df['Saldo'] = display_df['Saldo'].apply(format_rupiah)
                    
                    col1, col2, col3, col4, col5, col6, col7 = st.columns([1.2, 1.2, 2, 1.5, 1.5, 1.5, 0.6])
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
                        col1, col2, col3, col4, col5, col6, col7 = st.columns([1.2, 1.2, 2, 1.5, 1.5, 1.5, 0.6])
                        col1.write(row['Tanggal'])
                        col2.write(row['Kategori'])
                        col3.write(row['Deskripsi'])
                        col4.write(row['Pemasukan'])
                        col5.write(row['Pengeluaran'])
                        col6.write(row['Saldo'])
                        
                        if col7.button("🗑️", key=f"hapus_semua_{idx}_{username}"):
                            df_baru, success = hapus_transaksi_user(username, idx)
                            if success:
                                st.success(f"✅ Berhasil hapus: {row['Tanggal']} - {row['Deskripsi']}")
                                st.balloons()
                                st.session_state.df = load_user_data(username)
                                st.rerun()
                            else:
                                st.error("❌ Gagal hapus!")
                    
                    st.caption(f"📊 Total {len(display_df)} transaksi")
                else:
                    st.info("📭 Belum ada transaksi")
            
            # ============================================
            # TABEL 2: PEMASUKAN HARI INI
            # ============================================
            with st.expander("🟢 Tabel 2: Pemasukan Hari Ini", expanded=True):
                hari_ini_df = get_hari_ini_user(df)
                pemasukan_hari_ini_df = hari_ini_df[hari_ini_df['Kategori'] == 'Pemasukan']
                
                if not pemasukan_hari_ini_df.empty:
                    display_df = pemasukan_hari_ini_df.copy()
                    display_df['Tanggal'] = display_df['Tanggal'].dt.strftime('%d/%m/%Y')
                    display_df['Pemasukan'] = display_df['Pemasukan'].apply(format_rupiah)
                    display_df['Saldo'] = display_df['Saldo'].apply(format_rupiah)
                    
                    col1, col2, col3, col4, col5 = st.columns([1.5, 2.5, 1.8, 1.8, 0.6])
                    col1.markdown("**Tanggal**")
                    col2.markdown("**Deskripsi**")
                    col3.markdown("**Pemasukan**")
                    col4.markdown("**Saldo**")
                    col5.markdown("**🗑️**")
                    st.markdown("---")
                    
                    for idx in display_df.index:
                        row = display_df.loc[idx]
                        col1, col2, col3, col4, col5 = st.columns([1.5, 2.5, 1.8, 1.8, 0.6])
                        col1.write(row['Tanggal'])
                        col2.write(row['Deskripsi'])
                        col3.write(row['Pemasukan'])
                        col4.write(row['Saldo'])
                        
                        if col5.button("🗑️", key=f"hapus_pemasukan_{idx}_{username}"):
                            df_baru, success = hapus_transaksi_user(username, idx)
                            if success:
                                st.success(f"✅ Berhasil hapus pemasukan: {row['Deskripsi']}")
                                st.balloons()
                                st.session_state.df = load_user_data(username)
                                st.rerun()
                            else:
                                st.error("❌ Gagal hapus!")
                    
                    total = pemasukan_hari_ini_df['Pemasukan'].sum()
                    st.success(f"💰 Total Pemasukan Hari Ini: {format_rupiah(total)}")
                else:
                    st.info("📭 Belum ada pemasukan hari ini. Yuk tambah!")
            
            # ============================================
            # TABEL 3: PENGELUARAN HARI INI
            # ============================================
            with st.expander("🔴 Tabel 3: Pengeluaran Hari Ini", expanded=True):
                hari_ini_df = get_hari_ini_user(df)
                pengeluaran_hari_ini_df = hari_ini_df[hari_ini_df['Kategori'] == 'Pengeluaran']
                
                if not pengeluaran_hari_ini_df.empty:
                    display_df = pengeluaran_hari_ini_df.copy()
                    display_df['Tanggal'] = display_df['Tanggal'].dt.strftime('%d/%m/%Y')
                    display_df['Pengeluaran'] = display_df['Pengeluaran'].apply(format_rupiah)
                    display_df['Saldo'] = display_df['Saldo'].apply(format_rupiah)
                    
                    col1, col2, col3, col4, col5 = st.columns([1.5, 2.5, 1.8, 1.8, 0.6])
                    col1.markdown("**Tanggal**")
                    col2.markdown("**Deskripsi**")
                    col3.markdown("**Pengeluaran**")
                    col4.markdown("**Saldo**")
                    col5.markdown("**🗑️**")
                    st.markdown("---")
                    
                    for idx in display_df.index:
                        row = display_df.loc[idx]
                        col1, col2, col3, col4, col5 = st.columns([1.5, 2.5, 1.8, 1.8, 0.6])
                        col1.write(row['Tanggal'])
                        col2.write(row['Deskripsi'])
                        col3.write(row['Pengeluaran'])
                        col4.write(row['Saldo'])
                        
                        if col5.button("🗑️", key=f"hapus_pengeluaran_{idx}_{username}"):
                            df_baru, success = hapus_transaksi_user(username, idx)
                            if success:
                                st.success(f"✅ Berhasil hapus pengeluaran: {row['Deskripsi']}")
                                st.balloons()
                                st.session_state.df = load_user_data(username)
                                st.rerun()
                            else:
                                st.error("❌ Gagal hapus!")
                    
                    total = pengeluaran_hari_ini_df['Pengeluaran'].sum()
                    st.error(f"💸 Total Pengeluaran Hari Ini: {format_rupiah(total)}")
                else:
                    st.info("📭 Belum ada pengeluaran hari ini. Yuk catat!")
        
        else:
            st.warning("📭 Belum ada data! Klik menu '📝 Tambah Transaksi' untuk mulai.")
    
    # ============================================
    # MENU 2: TABEL DATA
    # ============================================
    elif menu == "📋 Tabel Data":
        st.markdown("### 📋 Semua Data Transaksi")
        st.caption("💡 Klik tombol '🗑️ Hapus' untuk menghapus transaksi yang salah")
        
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
                display_df = filtered_df.copy()
                display_df['Tanggal'] = display_df['Tanggal'].dt.strftime('%d/%m/%Y')
                display_df['Pemasukan'] = display_df['Pemasukan'].apply(lambda x: format_rupiah(x) if x > 0 else "-")
                display_df['Pengeluaran'] = display_df['Pengeluaran'].apply(lambda x: format_rupiah(x) if x > 0 else "-")
                display_df['Saldo'] = display_df['Saldo'].apply(format_rupiah)
                
                st.dataframe(
                    display_df[['Tanggal', 'Kategori', 'Deskripsi', 'Pemasukan', 'Pengeluaran', 'Saldo']],
                    use_container_width=True,
                    hide_index=True
                )
                
                st.caption(f"📊 Total {len(filtered_df)} transaksi")
                
                st.markdown("---")
                st.subheader("🗑️ Hapus Transaksi")
                
                all_index_labels = []
                all_index_options = []
                
                for i, row in df.iterrows():
                    label = f"{i+1}. {row['Tanggal'].strftime('%d/%m/%Y')} - {row['Kategori']} - {row['Deskripsi']} "
                    if row['Kategori'] == 'Pemasukan':
                        label += f"(+ {format_rupiah(row['Pemasukan'])})"
                    else:
                        label += f"(- {format_rupiah(row['Pengeluaran'])})"
                    all_index_labels.append(label)
                    all_index_options.append(i)
                
                col1, col2 = st.columns([4, 1])
                
                with col1:
                    if all_index_options:
                        selected_index = st.selectbox(
                            "Pilih transaksi yang mau dihapus:",
                            options=all_index_options,
                            format_func=lambda x: all_index_labels[all_index_options.index(x)]
                        )
                    else:
                        st.info("📭 Tidak ada transaksi untuk dihapus")
                        selected_index = None
                
                with col2:
                    hapus_clicked = st.button("🗑️ Hapus", use_container_width=True, type="primary")
                
                if hapus_clicked and selected_index is not None:
                    df_baru, success = hapus_transaksi_user(username, selected_index)
                    if success:
                        st.success(f"✅ Berhasil hapus transaksi!")
                        st.balloons()
                        st.session_state.df = load_user_data(username)
                        st.rerun()
                    else:
                        st.error("❌ Gagal menghapus transaksi!")
            else:
                st.info("Tidak ada data dengan filter tersebut")
        else:
            st.warning("📭 Belum ada data! Tambah transaksi dulu yuk!")
    
    # ============================================
    # MENU 3: TAMBAH TRANSAKSI
    # ============================================
    elif menu == "📝 Tambah Transaksi":
        st.markdown("### 📝 Tambah Transaksi")
        st.caption("📌 Semua nominal diisi oleh kamu")
        
        with st.container():
            col1, col2 = st.columns(2)
            
            with col1:
                tanggal = st.date_input("📅 Tanggal", datetime.now())
                kategori = st.selectbox("📂 Kategori", ["Pemasukan", "Pengeluaran"])
                deskripsi = st.text_input("📝 Deskripsi", placeholder="Contoh: Makan siang, Gaji, dll")
            
            with col2:
                nominal = st.number_input(
                    "💰 Nominal (Rp)",
                    min_value=0,
                    step=10000,
                    value=100000,
                    help="Masukkan jumlah uangnya"
                )
                
                if kategori == "Pemasukan":
                    st.success("✅ Ini PEMASUKAN — Uang masuk!")
                else:
                    st.error("❌ Ini PENGELUARAN — Uang keluar!")
            
            if st.button("💾 Simpan Transaksi", use_container_width=True):
                if deskripsi == "":
                    st.error("❌ Deskripsi tidak boleh kosong!")
                elif nominal <= 0:
                    st.error("❌ Nominal harus lebih dari 0!")
                else:
                    if tambah_transaksi_user(username, tanggal, kategori, deskripsi, nominal):
                        st.success("✅ Transaksi berhasil ditambahkan! 🎉")
                        st.balloons()
                        st.session_state.df = load_user_data(username)
                        st.rerun()
    
    # ============================================
    # MENU 4: LAPORAN
    # ============================================
    elif menu == "📊 Laporan":
        st.markdown("### 📊 Laporan & Statistik")
        
        if not df.empty:
            total_pemasukan = df[df['Kategori'] == 'Pemasukan']['Pemasukan'].sum()
            total_pengeluaran = df[df['Kategori'] == 'Pengeluaran']['Pengeluaran'].sum()
            saldo_akhir = total_pemasukan - total_pengeluaran
            
            col1, col2, col3 = st.columns(3)
            col1.metric("💰 Total Pemasukan", format_rupiah(total_pemasukan))
            col2.metric("💸 Total Pengeluaran", format_rupiah(total_pengeluaran))
            col3.metric("💎 Saldo Akhir", format_rupiah(saldo_akhir))
            
            st.markdown("---")
            
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("🔥 Top 5 Pengeluaran")
                top_pengeluaran = df[df['Kategori'] == 'Pengeluaran'].groupby('Deskripsi')['Pengeluaran'].sum().sort_values(ascending=False).head(5)
                if not top_pengeluaran.empty:
                    for i, (kategori, nominal) in enumerate(top_pengeluaran.items(), 1):
                        st.write(f"{i}. {kategori}: {format_rupiah(nominal)}")
                else:
                    st.info("Belum ada pengeluaran")
            
            with col2:
                st.subheader("🏆 Top 5 Pemasukan")
                top_pemasukan = df[df['Kategori'] == 'Pemasukan'].groupby('Deskripsi')['Pemasukan'].sum().sort_values(ascending=False).head(5)
                if not top_pemasukan.empty:
                    for i, (kategori, nominal) in enumerate(top_pemasukan.items(), 1):
                        st.write(f"{i}. {kategori}: {format_rupiah(nominal)}")
                else:
                    st.info("Belum ada pemasukan")
            
            st.markdown("---")
            
            st.subheader("💡 Rekomendasi")
            if total_pengeluaran > total_pemasukan:
                st.error("⚠️ Aduh, defisit! Kurangi pengeluaran!")
            elif total_pengeluaran > total_pemasukan * 0.7:
                st.warning("📊 Pengeluaran cukup tinggi! Waspada!")
            else:
                st.success("✅ Keuangan sehat! Pertahankan!")
        else:
            st.warning("📭 Belum ada data!")
    
    # ============================================
    # MENU 5: PREDIKSI
    # ============================================
    elif menu == "🔮 Prediksi":
        st.markdown("### 🔮 Prediksi Saldo 7 Hari ke Depan")
        
        if not df.empty and len(df) >= 3:
            saldo_perubahan = df['Saldo'].diff().dropna()
            rata_perubahan = saldo_perubahan.tail(7).mean()
            saldo_terakhir = df['Saldo'].iloc[-1]
            
            prediksi_data = []
            for i in range(1, 8):
                prediksi_saldo = saldo_terakhir + (rata_perubahan * i)
                status = "🟢 Naik!" if prediksi_saldo > saldo_terakhir else "🔴 Turun!" if prediksi_saldo < saldo_terakhir else "🟡 Stabil!"
                prediksi_data.append({
                    'Hari ke-': i,
                    'Prediksi Saldo': format_rupiah(prediksi_saldo),
                    'Status': status
                })
            
            prediksi_df = pd.DataFrame(prediksi_data)
            st.dataframe(prediksi_df, use_container_width=True, hide_index=True)
            
            fig, ax = plt.subplots(figsize=(8, 3))
            hari = list(range(len(df)-7, len(df)))
            saldo_historis = df['Saldo'].tail(7).values
            hari_prediksi = list(range(len(df), len(df)+7))
            prediksi_values = [saldo_terakhir + (rata_perubahan * i) for i in range(1, 8)]
            
            ax.plot(hari, saldo_historis, 'o-', label='Data Historis', color='#6C63FF', linewidth=2)
            ax.plot(hari_prediksi, prediksi_values, 'o--', label='Prediksi', color='#FF6B6B', linewidth=2)
            ax.axvline(x=len(df)-1, color='gray', linestyle='--', alpha=0.5)
            ax.set_xlabel('Hari ke-')
            ax.set_ylabel('Saldo (Rp)')
            ax.set_title('Prediksi 7 Hari ke Depan', fontsize=10)
            ax.legend(fontsize=8)
            ax.grid(True, alpha=0.3)
            ax.set_facecolor('rgba(0,0,0,0)')
            fig.patch.set_facecolor('rgba(0,0,0,0)')
            plt.tight_layout()
            st.pyplot(fig)
            
            if rata_perubahan < 0:
                st.warning("⚠️ Saldo cenderung turun! Kurangi pengeluaran!")
            else:
                st.success("✅ Saldo cenderung naik! Pertahankan!")
        else:
            st.warning("📭 Data minimal 3 hari untuk prediksi!")
    
    # ============================================
    # FOOTER
    # ============================================
    st.markdown("---")
    st.markdown(
        f'<p class="footer">💎 Dhompet — Nabung, Nge-track, Nge-hits! | 👤 {username} | Mobile Friendly</p>',
        unsafe_allow_html=True
    )

# ============================================
# MAIN
# ============================================
if st.session_state.logged_in:
    main_app()
else:
    login_page()