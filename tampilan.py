import streamlit as st

def atur_tampilan_bni():
    st.markdown("""
        <style>
        /* Sembunyikan tombol Manage app saja */
        [data-testid="stAppDeployButton"] {
            display: none !important;
        }

        /* Judul halaman khas BNI */
        .bni-title {
            font-size: 28px;
            font-weight: 700;
            color: #006677;
            margin-bottom: 6px;
            padding-bottom: 6px;
            border-bottom: 3px solid #F15A23;
            display: inline-block;
        }

        /* --- AKSEN WARNA KHAS BNI (TEAL & ORANYE) --- */
        .stApp {
            background-color: #F4F8F9;
        }

        /* Sidebar dengan garis aksen Teal BNI */
        [data-testid="stSidebar"] {
            background-color: #FFFFFF;
            border-right: 3px solid #006677;
        }

        /* Header Banner Gradasi Teal ke Oranye BNI */
        .bni-banner {
            background: linear-gradient(135deg, #005566 0%, #007A87 68%, #F15A23 145%);
            padding: 22px 28px;
            border-radius: 14px;
            color: #FFFFFF;
            margin-bottom: 20px;
            box-shadow: 0 4px 14px rgba(0, 102, 119, 0.18);
            display: flex;
            justify-content: space-between;
            align-items: center;
            flex-wrap: wrap;
            gap: 12px;
        }
        .bni-banner-title {
            margin: 0;
            font-size: 26px;
            font-weight: 700;
            color: #FFFFFF;
            letter-spacing: 0.3px;
        }
        .bni-banner-sub {
            margin: 4px 0 0 0;
            font-size: 13.5px;
            color: #E0F2F1;
        }
        .bni-badge-waktu {
            background-color: #F15A23;
            color: #FFFFFF;
            padding: 8px 16px;
            border-radius: 999px;
            font-weight: 600;
            font-size: 13.5px;
            box-shadow: 0 2px 6px rgba(0, 0, 0, 0.16);
        }

        /* Kartu KPI / Metric BNI */
        [data-testid="stMetric"] {
            background-color: #FFFFFF;
            border-left: 5px solid #F15A23;
            padding: 14px 18px;
            border-radius: 10px;
            box-shadow: 0 2px 8px rgba(0, 85, 102, 0.07);
        }
        [data-testid="stMetricLabel"] {
            color: #006677 !important;
            font-weight: 600 !important;
        }
        [data-testid="stMetricValue"] {
            color: #0F172A !important;
            font-weight: 700 !important;
        }

        /* Tombol Utama Oranye BNI */
        .stButton > button,
        [data-testid="stFormSubmitButton"] > button,
        .stDownloadButton > button {
            background-color: #F15A23 !important;
            color: #FFFFFF !important;
            border: none !important;
            border-radius: 8px !important;
            font-weight: 600 !important;
            padding: 8px 20px !important;
            transition: all 0.2s ease-in-out !important;
        }
        .stButton > button:hover,
        [data-testid="stFormSubmitButton"] > button:hover,
        .stDownloadButton > button:hover {
            background-color: #D94814 !important;
            box-shadow: 0 4px 12px rgba(241, 90, 35, 0.32) !important;
        }

        /* Frame / Container Card lembut */
        [data-testid="stVerticalBlockBorderWrapper"] {
            border-radius: 12px !important;
            border-color: #D6E4E8 !important;
            background-color: #FFFFFF;
        }

        /* Kartu Bukti / Nomor Kunjungan */
        .bni-ticket-card {
            background-color: #FFFFFF;
            border: 2px dashed #006677;
            border-radius: 12px;
            padding: 16px 20px;
            text-align: center;
            margin-top: 12px;
            margin-bottom: 12px;
        }
        .bni-ticket-code {
            font-size: 30px;
            font-weight: 800;
            color: #F15A23;
            margin: 4px 0;
        }
        </style>
    """, unsafe_allow_html=True)


def tampil_header_bni(judul="Digital Log Kunjungan BNI", subjudul="Sistem Buku Tamu & Resepsionis Digital • PT Bank Negara Indonesia (Persero) Tbk", info_kanan=""):
    badge_html = f'<div class="bni-badge-waktu">{info_kanan}</div>' if info_kanan else '<div class="bni-badge-waktu">BNI Digital Log</div>'
    st.markdown(f"""
        <div class="bni-banner">
            <div>
                <h1 class="bni-banner-title">🏦 {judul}</h1>
                <p class="bni-banner-sub">{subjudul}</p>
            </div>
            {badge_html}
        </div>
    """, unsafe_allow_html=True)


def tampil_kartu_bukti(kode_kunjungan, nama_tamu, tujuan):
    st.markdown(f"""
        <div class="bni-ticket-card">
            <div style="color:#006677; font-weight:700; font-size:13px; letter-spacing:0.6px;">BUKTI REGISTRASI KUNJUNGAN BNI</div>
            <div class="bni-ticket-code">{kode_kunjungan}</div>
            <div style="color:#1E293B; font-size:14px;">Nama: <b>{nama_tamu}</b> &bull; Tujuan: <b>{tujuan}</b></div>
        </div>
    """, unsafe_allow_html=True)
