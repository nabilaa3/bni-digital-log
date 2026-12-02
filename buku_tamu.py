import csv
import io
import os
import re
from datetime import datetime, timedelta, timezone
import streamlit as st
from fungsi_database import get_db_connection, init_db
from tampilan import atur_tampilan_bni

# KONFIGURASI HALAMAN
st.set_page_config(page_title="Digital Log Kunjungan BNI", page_icon="🏦", layout="wide")
init_db()
atur_tampilan_bni()

WITA = timezone(timedelta(hours=8))


def waktu_wita_sekarang() -> datetime:
    """Mengembalikan waktu saat ini dalam zona waktu WITA (UTC+8)."""
    return datetime.now(WITA)


def bersihkan_tujuan(nilai) -> str:
    """Merapikan nilai tujuan yang kosong atau hanya berupa tanda titik."""
    if nilai is None:
        return "-"
    teks = str(nilai).strip()
    if teks in ("", ".", "•", "-"):
        return "-"
    return teks


def format_jam(nilai) -> str:
    """Menyeragamkan tampilan jam menjadi HH:MM:SS."""
    if not nilai:
        return "-"
    return str(nilai).strip()[:8]


# --- FUNGSI TAMBAHAN BARU (TIDAK MENGUBAH FUNGSI LAMA) ---
def susun_tujuan_tersimpan(kode_kunjungan: str, tujuan_bersih: str) -> str:
    """Menyimpan nomor kunjungan bersama tujuan agar tetap tersimpan di tabel_tamu."""
    tujuan_rapih = bersihkan_tujuan(tujuan_bersih)
    return f"[{kode_kunjungan}] {tujuan_rapih}"


def pisahkan_kode_dan_tujuan(nilai_tujuan) -> tuple[str, str]:
    """Memisahkan kode kunjungan [BNI-xxx] dari teks tujuan jika tersedia."""
    if not nilai_tujuan:
        return "-", "-"
    teks = str(nilai_tujuan).strip()
    if teks in (".", "•"):
        return "-", "-"
    cocok = re.match(r"^\[(BNI-\d+)\]\s*(.*)$", teks)
    if cocok:
        kode = cocok.group(1).strip() or "-"
        tujuan_murni = bersihkan_tujuan(cocok.group(2))
        return kode, tujuan_murni
    return "-", bersihkan_tujuan(teks)


def susun_baris_tabel(rows) -> list[dict]:
    """Mengubah hasil query database menjadi list of dict siap tampil."""
    hasil = []
    for r in rows:
        kode_kunjungan, tujuan_murni = pisahkan_kode_dan_tujuan(r[5])
        hasil.append({
            "No. Kunjungan": kode_kunjungan,
            "Nama": str(r[2]).strip() if r[2] else "-",
            "Tanggal": str(r[0]) if r[0] else "-",
            "Jam": format_jam(r[1]),
            "Kontak": str(r[4]).strip() if r[4] else "-",
            "Alamat": str(r[3]).strip() if r[3] else "-",
            "Tujuan": tujuan_murni,
        })
    return hasil


def buat_csv_bytes(data_tabel: list[dict]) -> bytes:
    """Membuat file CSV UTF-8 dengan BOM agar nyaman dibuka di Excel."""
    buffer = io.StringIO()
    kolom = ["No. Kunjungan", "Nama", "Tanggal", "Jam", "Kontak", "Alamat", "Tujuan"]
    writer = csv.DictWriter(buffer, fieldnames=kolom)
    writer.writeheader()
    writer.writerows(data_tabel)
    return buffer.getvalue().encode("utf-8-sig")


def susun_data_grafik_tujuan(tabel_output: list[dict]) -> dict[str, int]:
    """Menghitung jumlah kunjungan per kategori tujuan untuk grafik rekapitulasi."""
    rekap_tujuan: dict[str, int] = {}
    for baris in tabel_output:
        tujuan_item = baris.get("Tujuan", "-")
        if tujuan_item and tujuan_item != "-":
            rekap_tujuan[tujuan_item] = rekap_tujuan.get(tujuan_item, 0) + 1
    return rekap_tujuan


def sapaan_waktu_bni(waktu: datetime) -> str:
    """Menghasilkan salam sapaan sesuai jam WITA."""
    jam = waktu.hour
    if 5 <= jam < 11:
        return "Selamat Pagi"
    if 11 <= jam < 15:
        return "Selamat Siang"
    if 15 <= jam < 18:
        return "Selamat Sore"
    return "Selamat Malam"


def validasi_nomor_kontak(nomor: str) -> bool:
    """Memastikan nomor telepon/WA memiliki minimal 8 digit angka (boleh diawali '+')."""
    bersih = nomor.replace("+", "").replace("-", "").replace(" ", "").strip()
    return bersih.isdigit() and len(bersih) >= 8


def tampil_header_bni(
    judul="Digital Log Kunjungan BNI",
    subjudul="Sistem Buku Tamu & Resepsionis Digital • PT Bank Negara Indonesia (Persero) Tbk",
    slogan="Melayani Negeri, Kebanggaan Bangsa",
    info_kanan="",
):
    badge_html = (
        f'<div class="bni-badge-waktu">{info_kanan}</div>'
        if info_kanan
        else '<div class="bni-badge-waktu">BNI Digital Log</div>'
    )
    st.markdown(
        f"""
        <div class="bni-banner">
            <div>
                <h1 class="bni-banner-title" style="font-size: 2.15rem; font-weight: 800; line-height: 1.2; margin-bottom: 6px;">{judul}</h1>
                <div style="font-size: 1.05rem; font-weight: 700; color: #FFD1A9; letter-spacing: 0.4px; margin-bottom: 4px;">&ldquo;{slogan}&rdquo;</div>
                <p class="bni-banner-sub">{subjudul}</p>
            </div>
            {badge_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def tampil_kartu_bukti(kode_kunjungan, nama_tamu, tujuan):
    st.markdown(
        f"""
        <div class="bni-ticket-card">
            <div style="color:#006677; font-weight:700; font-size:13px; letter-spacing:0.6px;">BUKTI REGISTRASI KUNJUNGAN BNI</div>
            <div class="bni-ticket-code">{kode_kunjungan}</div>
            <div style="color:#1E293B; font-size:14px;">Nama: <b>{nama_tamu}</b> &bull; Tujuan: <b>{tujuan}</b></div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def tampil_logo_bni(path_logo="BNI.png"):
    """Menampilkan logo BNI secara langsung tanpa bingkai kotak tambahan."""
    if os.path.exists(path_logo):
        c1, c2, c3 = st.columns([2, 1, 2])
        with c2:
            st.image(path_logo, width=190)


def tampil_grafik_tujuan_bni(data_grafik: dict[str, int]):
    """Menampilkan grafik kunjungan per tujuan dengan wadah kartu yang lebih rapi."""
    if not data_grafik:
        return
    urut_grafik = dict(sorted(data_grafik.items(), key=lambda item: item[1], reverse=True))
    st.markdown(
        """
        <div style="
            background-color: #FFFFFF;
            border: 1px solid #E2E8F0;
            border-left: 4px solid #006677;
            border-radius: 12px;
            padding: 16px 18px 8px 18px;
            margin: 12px 0 18px 0;
            box-shadow: 0 2px 8px rgba(15, 23, 42, 0.04);
        ">
            <div style="color:#006677; font-weight:700; font-size:15px; margin-bottom:6px;">
                📊 Ringkasan Kunjungan per Tujuan
            </div>
        """,
        unsafe_allow_html=True,
    )
    st.bar_chart(urut_grafik, color="#006677", height=260)
    st.markdown("</div>", unsafe_allow_html=True)


def ambil_pilihan_tujuan() -> tuple[str, str]:
    """Menampilkan pilihan tujuan beserta opsi Isi Sendiri yang bisa diketik."""
    daftar_pilihan = [
        "Akad Kredit",
        "Ada Janji",
        "Pembukaan Rekening / Layanan CS",
        "Pengantaran Dokumen",
        "Konsultasi Pinjaman / KUR",
        "Lainnya",
        "Isi Sendiri",
    ]
    try:
        pilihan = st.selectbox(
            "Tujuan Kunjungan",
            daftar_pilihan,
            key="pilihan_tujuan_kunjungan",
            accept_new_options=True,
        )
    except TypeError:
        pilihan = st.selectbox(
            "Tujuan Kunjungan",
            daftar_pilihan,
            key="pilihan_tujuan_kunjungan",
        )

    tujuan_ketik = ""
    if pilihan == "Isi Sendiri":
        tujuan_ketik = st.text_input(
            "Ketik Tujuan Kunjungan",
            key="input_tujuan_isi_sendiri",
            placeholder="Ketik tujuan kedatangan Anda di sini...",
        )
    return str(pilihan or ""), tujuan_ketik


sekarang_wita = waktu_wita_sekarang()

# SIDEBAR
menu = st.sidebar.selectbox("Menu Navigasi", ["Form Kunjungan", "Buka Rekapitulasi"])

# HALAMAN 1: FORM KUNJUNGAN
if menu == "Form Kunjungan":
    tampil_header_bni(
        judul="Digital Log Kunjungan BNI",
        subjudul="Sistem Buku Tamu & Resepsionis Digital • PT Bank Negara Indonesia (Persero) Tbk",
        slogan="Melayani Negeri, Kebanggaan Bangsa",
        info_kanan=f"{sekarang_wita.strftime('%d-%m-%Y | %H:%M')} WITA",
    )

    tampil_logo_bni("BNI.png")

    st.markdown("<div class='bni-title'>📝 Buku Tamu</div>", unsafe_allow_html=True)
    st.caption(f"{sapaan_waktu_bni(sekarang_wita)}! Silakan isi data kunjungan Anda pada formulir di bawah ini.")

    with st.form("form_tamu", clear_on_submit=True):
        nama = st.text_input("Nama")
        telp = st.text_input("Nomor Telepon / WA")
        alamat = st.text_area("Alamat")

    pilihan_tujuan, tujuan_ketik = ambil_pilihan_tujuan()

    if st.button("Simpan Data"):
        nama_bersih = nama.strip()
        telp_bersih = telp.strip()
        alamat_bersih = alamat.strip()
        tujuan_bersih = tujuan_ketik.strip() if pilihan_tujuan == "Isi Sendiri" else pilihan_tujuan.strip()

        if not tujuan_bersih:
            st.error("Mohon pilih atau ketikkan tujuan kunjungan Anda!")
        elif nama_bersih and telp_bersih and alamat_bersih:
            if not validasi_nomor_kontak(telp_bersih):
                st.error("Mohon masukkan Nomor Telepon / WA yang valid (minimal 8 digit angka).")
            else:
                waktu_simpan = waktu_wita_sekarang()
                tgl_simpan = waktu_simpan.strftime("%Y-%m-%d")
                jam_simpan = waktu_simpan.strftime("%H:%M:%S")

                try:
                    conn = get_db_connection()
                    cursor = conn.cursor()

                    # Hitung nomor antrean/bukti kunjungan pada tanggal tersebut lalu simpan bersama tujuan
                    cursor.execute("SELECT COUNT(*) FROM tabel_tamu WHERE tgl = %s", (tgl_simpan,))
                    urutan_hari_ini = cursor.fetchone()[0] + 1
                    kode_kunjungan = f"BNI-{urutan_hari_ini:03d}"
                    tujuan_tersimpan = susun_tujuan_tersimpan(kode_kunjungan, tujuan_bersih)

                    cursor.execute(
                        """
                        INSERT INTO tabel_tamu (tgl, jam, nama, alamat, telp, tujuan)
                        VALUES (%s, %s, %s, %s, %s, %s)
                        """,
                        (tgl_simpan, jam_simpan, nama_bersih, alamat_bersih, telp_bersih, tujuan_tersimpan),
                    )
                    conn.commit()
                    conn.close()

                    tujuan_tampil = bersihkan_tujuan(tujuan_bersih)
                    st.success(f"Data kunjungan {nama_bersih} berhasil disimpan ({tgl_simpan} {jam_simpan} WITA).")
                    tampil_kartu_bukti(kode_kunjungan, nama_bersih, tujuan_tampil)
                except Exception as e:
                    st.error(f"Gagal menyimpan data: {e}")
        else:
            st.error("Mohon lengkapi kolom Nama, Nomor Telepon / WA, dan Alamat!")

    st.markdown("---")
    st.subheader("👥 Tamu yang Datang Hari Ini")
    tgl_hari_ini = waktu_wita_sekarang().strftime("%Y-%m-%d")
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            SELECT tgl, jam, nama, alamat, telp, tujuan
            FROM tabel_tamu
            WHERE tgl = %s
            ORDER BY jam DESC
            """,
            (tgl_hari_ini,),
        )
        data_hari_ini = cursor.fetchall()
        conn.close()

        if data_hari_ini:
            st.caption(f"Total tamu hari ini ({tgl_hari_ini} WITA): **{len(data_hari_ini)}** orang")
            cari_hari_ini = st.text_input("🔎 Filter Cepat Tamu Hari Ini (No. Kunjungan / Nama / Alamat / Kontak / Tujuan):")
            baris_hari_ini = susun_baris_tabel(data_hari_ini)

            if cari_hari_ini.strip():
                kunci = cari_hari_ini.strip().lower()
                baris_hari_ini = [
                    row for row in baris_hari_ini
                    if kunci in row["No. Kunjungan"].lower()
                    or kunci in row["Nama"].lower()
                    or kunci in row["Alamat"].lower()
                    or kunci in row["Kontak"].lower()
                    or kunci in row["Tujuan"].lower()
                ]

            st.table(baris_hari_ini)
        else:
            st.info("Belum ada data tamu hari ini.")
    except Exception as e:
        st.error(f"Error memuat data hari ini: {e}")

# HALAMAN 2: REKAPITULASI
else:
    st.markdown("<div class='bni-title'>🔒 Dashboard Rekapitulasi</div>", unsafe_allow_html=True)
    pwd = st.text_input("Masukkan Sandi Admin:", type="password")

    if pwd == "admin123":
        st.success("Akses Diterima!")

        daftar_tahun = [2025, 2026, 2027, 2028, 2029, 2030]
        idx_tahun_default = daftar_tahun.index(sekarang_wita.year) if sekarang_wita.year in daftar_tahun else 1

        c1, c2, c3, c4, c5 = st.columns([1, 1, 1.2, 1.5, 1.3])
        hari = c1.selectbox("Tanggal", ["-"] + list(range(1, 32)), index=sekarang_wita.day)
        bulan = c2.selectbox("Bulan", ["-"] + list(range(1, 13)), index=sekarang_wita.month)
        tahun = c3.selectbox("Tahun", daftar_tahun, index=idx_tahun_default)
        nama_cari = c4.text_input("Cari Nama Tamu:")
        tujuan_cari = c5.text_input("Filter Tujuan:")

        if st.button("Cari Sekarang"):
            try:
                conn = get_db_connection()
                cursor = conn.cursor()

                query = """
                    SELECT tgl, jam, nama, alamat, telp, tujuan
                    FROM tabel_tamu
                    WHERE YEAR(tgl) = %s
                """
                params = [tahun]

                if bulan != "-":
                    query += " AND MONTH(tgl) = %s"
                    params.append(bulan)

                if hari != "-":
                    query += " AND DAY(tgl) = %s"
                    params.append(hari)

                if nama_cari.strip():
                    query += " AND nama LIKE %s"
                    params.append(f"%{nama_cari.strip()}%")

                if tujuan_cari.strip():
                    query += " AND tujuan LIKE %s"
                    params.append(f"%{tujuan_cari.strip()}%")

                query += " ORDER BY tgl DESC, jam DESC"

                cursor.execute(query, tuple(params))
                data = cursor.fetchall()
                conn.close()

                if data:
                    tabel_output = susun_baris_tabel(data)

                    st.metric("Total Kunjungan", len(tabel_output))

                    # Grafik ringkasan tujuan kunjungan
                    data_grafik = susun_data_grafik_tujuan(tabel_output)
                    tampil_grafik_tujuan_bni(data_grafik)

                    st.table(tabel_output)

                    st.download_button(
                        label="⬇️ Unduh Rekapitulasi (CSV)",
                        data=buat_csv_bytes(tabel_output),
                        file_name=f"rekap_tamu_bni_{sekarang_wita.strftime('%Y%m%d_%H%M%S')}.csv",
                        mime="text/csv",
                    )
                else:
                    st.info("Tidak ada data ditemukan untuk kriteria tersebut.")
            except Exception as e:
                st.error(f"Error memuat data: {e}")
    elif pwd:
        st.error("Sandi Salah!")
