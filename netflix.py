import streamlit as st
import pandas as pd
import seaborn as sns
import matplotlib.pyplot as plt
import plotly.express as px

# 1. KONFIGURASI HALAMAN
st.set_page_config(
    page_title="Netflix Data Analytics",
    page_icon="🎬",
    layout="wide"
)

# 2. CUSTOM CSS UNTUK TEMA NETFLIX
st.markdown("""
    <style>
    /* Mengubah warna latar belakang utama ke Hitam */
    .stApp {
        background-color: #141414;
        color: white;
    }
    /* Mengubah warna Sidebar */
    [data-testid="stSidebar"] {
        background-color: #000000;
        border-right: 1px solid #E50914;
    }
    /* Mengubah warna Header & Subheader */
    h1, h2, h3, span, label, p {
        color: white !important;
    }
    .stSubheader {
        border-left: 5px solid #E50914;
        padding-left: 10px;
        margin-top: 20px;
    }
    /* Mengubah gaya Metric */
    [data-testid="stMetricValue"] {
        color: #E50914 !important;
    }
    /* Mengubah warna Tabs */
    .stTabs [data-baseweb="tab-list"] {
        gap: 24px;
    }
    .stTabs [data-baseweb="tab"] {
        height: 50px;
        white-space: pre-wrap;
        background-color: #222;
        border-radius: 4px 4px 0px 0px;
        gap: 1px;
        padding-top: 10px;
        color: white;
    }
    .stTabs [aria-selected="true"] {
        background-color: #E50914 !important;
        color: white !important;
    }
    </style>
    """, unsafe_allow_html=True)

# 3. LOAD DATA (Cache agar cepat)
@st.cache_data
def get_data():
    try:
        df = pd.read_csv("netflix_titles.csv")
        # Cleaning Langsung
        cols_to_fix = ['director', 'cast', 'country', 'duration']
        for col in cols_to_fix:
            df[col] = df[col].fillna('Unknown')
        df = df.dropna(subset=['date_added'])
        df['rating'] = df['rating'].fillna(df['rating'].mode()[0])
        # Transformasi Tanggal
        df['date_added_clean'] = pd.to_datetime(df['date_added'].str.strip())
        df['date_added_str'] = df['date_added_clean'].dt.strftime('%Y-%m-%d')
        return df
    except:
        return None

df_raw = get_data()

if df_raw is None:
    st.error("File 'netflix_titles.csv' tidak ditemukan.")
    st.stop()

# 4. SIDEBAR NAVIGATION
with st.sidebar:
    st.image("https://upload.wikimedia.org/wikipedia/commons/0/08/Netflix_2015_logo.svg", width=150)
    st.title("Menu Analisis")
    menu = st.radio("Pilih Halaman:", ["🏠 Dashboard", "🧹 Data Cleaning", "🌍 Analisis Negara", "📈 Tren & Outlier"])
    st.markdown("---")
    st.write("Dibuat untuk Analisis Clustering Netflix")

# 5. HALAMAN 1: DASHBOARD UTAMA
if menu == "🏠 Dashboard":
    st.title("🎬 NETFLIX CONTENT ANALYTICS")
    
    # Metrics
    col1, col2, col3, col4 = st.columns(4)
    col1.metric("Total Judul", len(df_raw))
    col2.metric("Movies", len(df_raw[df_raw['type']=='Movie']))
    col3.metric("TV Shows", len(df_raw[df_raw['type']=='TV Show']))
    col4.metric("Negara Terbanyak", df_raw['country'].mode()[0])

    st.subheader("Preview Data Terkini")
    st.dataframe(df_raw.head(10), use_container_width=True)

    st.subheader("Tipe Film Paling Banyak Dirilis")
    df_tipe = df_raw.groupby('type').agg({'release_year': 'mean', 'show_id': 'count'}).reset_index()
    df_tipe.columns = ['Tipe', 'Rata-rata Tahun', 'Total']
    st.table(df_tipe)

# 6. HALAMAN 2: CLEANING
elif menu == "🧹 Data Cleaning":
    st.title("🧹 Proses Pembersihan Data")
    
    tab1, tab2 = st.tabs(["Cek Missing Values", "Data Duplikat"])
    
    with tab1:
        st.subheader("Status Missing Values (Setelah Cleaning)")
        st.write(df_raw.isnull().sum())
        st.success("Semua kolom 'director', 'cast', 'country', dan 'rating' sudah diamankan!")
        
    with tab2:
        st.subheader("Pengecekan Duplikat")
        duplikat = df_raw.duplicated().sum()
        st.metric("Jumlah Data Duplikat", duplikat)
        st.write("Data setelah `drop_duplicates()`:")
        st.dataframe(df_raw.drop_duplicates().head(), use_container_width=True)

# 7. HALAMAN 3: NEGARA
elif menu == "🌍 Analisis Negara":
    st.title("🌍 Analisis Berdasarkan Negara")
    
    # Filter > 100
    df_negara = df_raw.groupby('country')['show_id'].count().reset_index()
    df_negara.columns = ['Negara', 'Total_Film']
    df_hasil_100 = df_negara[df_negara['Total_Film'] > 100].sort_values(by='Total_Film', ascending=False)

    c1, c2 = st.columns([1, 2])
    with c1:
        st.subheader("Negara > 100 Konten")
        st.dataframe(df_hasil_100, use_container_width=True, hide_index=True)
    with c2:
        st.subheader("Visualisasi Market Leader")
        fig_bar = px.bar(df_hasil_100, x='Negara', y='Total_Film', color='Total_Film', 
                         color_continuous_scale=['#333333', '#E50914'])
        fig_bar.update_layout(template="plotly_dark")
        st.plotly_chart(fig_bar, use_container_width=True)

# 8. HALAMAN 4: TREN & OUTLIER
elif menu == "📈 Tren & Outlier":
    st.title("📈 Analisis Tahun & Outlier")
    
    # Boxplot
    st.subheader("🚀 Deteksi Outlier (Tahun Rilis)")
    fig, ax = plt.subplots(figsize=(10, 3))
    fig.patch.set_facecolor('#141414')
    ax.set_facecolor('#141414')
    sns.boxplot(x=df_raw['release_year'], color='#E50914', ax=ax)
    ax.tick_params(colors='white')
    ax.xaxis.label.set_color('white')
    st.pyplot(fig)

    # Histogram
    st.subheader("📊 Tren Penambahan Konten")
    fig2, ax2 = plt.subplots(figsize=(10, 4))
    fig2.patch.set_facecolor('#141414')
    ax2.set_facecolor('#141414')
    sns.histplot(df_raw['release_year'], kde=True, color='#E50914', ax=ax2)
    ax2.tick_params(colors='white')
    st.pyplot(fig2)

    # Filtering Quantile
    st.subheader("✂️ Filtering Data Modern (Quantile 0.1)")
    ambang = df_raw['release_year'].quantile(0.1)
    df_modern = df_raw[df_raw['release_year'] > ambang]
    
    st.warning(f"Membuang 10% data terlama (Tahun < {int(ambang)}) untuk keperluan Clustering.")
    st.metric("Data Sekarang", len(df_modern), delta=f"-{len(df_raw)-len(df_modern)} Baris")