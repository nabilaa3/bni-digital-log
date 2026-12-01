import mysql.connector
import streamlit as st
import pandas as pd

def get_db_connection():
    """Fungsi untuk membuat koneksi ke Database Cloud Aiven"""
    return mysql.connector.connect(
        host=st.secrets["DB_HOST"],
        port=int(st.secrets["DB_PORT"]),
        user=st.secrets["DB_USER"],
        password=st.secrets["DB_PASSWORD"],
        database=st.secrets["DB_NAME"],
        ssl_verify_cert=False
    )

def init_db():
    """Fungsi untuk inisialisasi tabel tamu jika belum ada di database"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
            CREATE TABLE IF NOT EXISTS tabel_tamu (
                id INT AUTO_INCREMENT PRIMARY KEY, 
                tgl DATE, 
                jam TIME, 
                nama VARCHAR(100), 
                alamat TEXT, 
                telp VARCHAR(20), 
                tujuan VARCHAR(150)
            )
        """)
        conn.commit()
        conn.close()
    except mysql.connector.Error as err:
        st.error(f"Error Database: {err}")


# --- FUNGSI TAMBAHAN BARU (TIDAK MENGUBAH FUNGSI LAMA) ---

def tambah_tamu_db(tgl, jam, nama, alamat, telp, tujuan):
    """Menyimpan data tamu baru dan mengembalikan nomor urut kunjungan hari tersebut"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute(
            """
            INSERT INTO tabel_tamu (tgl, jam, nama, alamat, telp, tujuan)
            VALUES (%s, %s, %s, %s, %s, %s)
            """,
            (tgl, jam, nama, alamat, telp, tujuan)
        )
        conn.commit()

        cursor.execute("SELECT COUNT(*) FROM tabel_tamu WHERE tgl = %s", (tgl,))
        total_hari_ini = cursor.fetchone()[0]
        conn.close()
        return total_hari_ini
    except mysql.connector.Error as err:
        st.error(f"Gagal menyimpan data tamu: {err}")
        return None


def ambil_tamu_harian_db(tgl, kata_kunci=""):
    """Mengambil data tamu pada tanggal tertentu dengan opsi pencarian nama/alamat/telp/tujuan"""
    try:
        conn = get_db_connection()
        query = """
            SELECT id, tgl, jam, nama, alamat, telp, tujuan
            FROM tabel_tamu
            WHERE tgl = %s
        """
        params = [tgl]

        if kata_kunci and kata_kunci.strip():
            pola = f"%{kata_kunci.strip()}%"
            query += """
                AND (
                    nama LIKE %s OR
                    alamat LIKE %s OR
                    telp LIKE %s OR
                    tujuan LIKE %s
                )
            """
            params.extend([pola, pola, pola, pola])

        query += " ORDER BY id DESC"
        df = pd.read_sql(query, conn, params=params)
        conn.close()
        return df
    except Exception as err:
        st.error(f"Gagal memuat data tamu harian: {err}")
        return pd.DataFrame(columns=["id", "tgl", "jam", "nama", "alamat", "telp", "tujuan"])


def ambil_rekap_tamu_db(tgl_awal=None, tgl_akhir=None, kata_kunci=""):
    """Mengambil data rekapitulasi tamu berdasarkan rentang tanggal dan kata kunci"""
    try:
        conn = get_db_connection()
        query = """
            SELECT id, tgl, jam, nama, alamat, telp, tujuan
            FROM tabel_tamu
            WHERE 1=1
        """
        params = []

        if tgl_awal is not None:
            query += " AND tgl >= %s"
            params.append(tgl_awal)

        if tgl_akhir is not None:
            query += " AND tgl <= %s"
            params.append(tgl_akhir)

        if kata_kunci and kata_kunci.strip():
            pola = f"%{kata_kunci.strip()}%"
            query += """
                AND (
                    nama LIKE %s OR
                    alamat LIKE %s OR
                    telp LIKE %s OR
                    tujuan LIKE %s
                )
            """
            params.extend([pola, pola, pola, pola])

        query += " ORDER BY tgl DESC, jam DESC"
        df = pd.read_sql(query, conn, params=params)
        conn.close()
        return df
    except Exception as err:
        st.error(f"Gagal memuat data rekapitulasi: {err}")
        return pd.DataFrame(columns=["id", "tgl", "jam", "nama", "alamat", "telp", "tujuan"])
