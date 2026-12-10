"""
bantu.py  -  fungsi bantu (koneksi Google Sheets, tampilan, dll).
Untuk update rutin Anda TIDAK perlu mengubah file ini. Ubah isi website di konten.py.
"""
import base64
import html
import json
import mimetypes
import re
import uuid
from datetime import date, datetime
from pathlib import Path
from urllib.parse import quote
from zoneinfo import ZoneInfo

import gspread
import pandas as pd
import streamlit as st
from google.oauth2.service_account import Credentials
from gspread.utils import rowcol_to_a1

import konten

ZONA = ZoneInfo("Asia/Jakarta")
AKAR = Path(__file__).resolve().parent
SCOPES = ["https://www.googleapis.com/auth/spreadsheets"]
WARNA_INK = "#0F1B2D"

SHEET_KERUSAKAN = "Kerusakan"
SHEET_PEMINJAMAN = "Peminjaman"
SHEET_INVENTARIS = "Inventaris"

# Urutan kolom di Google Sheet. Jangan diubah setelah website dipakai.
KOLOM = {
    SHEET_KERUSAKAN: [
        "ID", "Waktu Lapor", "Pelapor", "Bidang", "Alat", "Lokasi", "Kondisi",
        "Urgensi", "Deskripsi", "Link Foto", "Sumber", "Status", "Catatan Admin",
    ],
    SHEET_PEMINJAMAN: [
        "ID", "Waktu Ambil", "Peminjam", "Kontak", "Keperluan", "Alat",
        "Rencana Kembali", "Kondisi Ambil", "Catatan Ambil", "Petugas Serah",
        "Status", "Waktu Kembali", "Kondisi Kembali", "Alat Bermasalah",
        "Catatan Kembali", "Petugas Terima",
    ],
    SHEET_INVENTARIS: [
        "ID Alat", "Nama Alat", "Bidang", "Seri Pabrik", "Jumlah", "Lokasi", "Keterangan",
    ],
}


# ---------------------------------------------------------------------
# Waktu & teks
# ---------------------------------------------------------------------
def sekarang() -> datetime:
    return datetime.now(ZONA)


def hari_ini() -> date:
    return sekarang().date()


def fmt_waktu(dt: datetime) -> str:
    return dt.strftime("%Y-%m-%d %H:%M")


def buat_id(awalan: str) -> str:
    return f"{awalan}-{sekarang():%y%m%d-%H%M%S}-{uuid.uuid4().hex[:3].upper()}"


def esc(teks) -> str:
    return html.escape(str(teks), quote=True)


# ---------------------------------------------------------------------
# Data alat & struktur tim (dibaca dari konten.py)
# ---------------------------------------------------------------------
def _ke_int(nilai, default: int = 0) -> int:
    try:
        return int(float(str(nilai).strip()))
    except (ValueError, TypeError):
        return default


def anggota_bidang(bidang: str) -> list:
    daftar = [a for a in konten.ANGGOTA if a.get("bidang") == bidang]
    daftar.sort(key=lambda a: 0 if _koordinator(a) else 1)
    return daftar


def _koordinator(anggota: dict) -> bool:
    return str(anggota.get("jabatan", "")).strip().lower().startswith("koordinator")


def nama_koordinator(bidang: str) -> str:
    for a in konten.ANGGOTA:
        if a.get("bidang") == bidang and _koordinator(a):
            return a.get("nama", "-")
    return "-"


def jumlah_anggota(bidang: str) -> int:
    return sum(1 for a in konten.ANGGOTA if a.get("bidang") == bidang)


PEMISAH_ALAT = "; "


def gabung_alat(jumlah_per_alat: dict) -> str:
    return PEMISAH_ALAT.join(f"{nama} ×{n}" for nama, n in jumlah_per_alat.items())


def pecah_alat_detail(teks) -> list:
    """'Mic [AUD-001] ×1; Kabel [AUD-007] ×4'  ->  [('Mic [AUD-001]', 1), ('Kabel [AUD-007]', 4)]"""
    hasil = []
    for bagian in str(teks).split(";"):
        bagian = bagian.strip()
        if not bagian:
            continue
        if "×" in bagian:
            label, jumlah = bagian.rsplit("×", 1)
            hasil.append((label.strip(), _ke_int(jumlah, 1)))
        else:
            hasil.append((bagian, 1))
    return hasil


def pecah_alat(teks) -> list:
    """'Mic [AUD-001] ×1; Kabel [AUD-007] ×4'  ->  ['Mic [AUD-001]', 'Kabel [AUD-007]']"""
    return [label for label, _ in pecah_alat_detail(teks)]


# ---------------------------------------------------------------------
# Koneksi Google Sheets
# ---------------------------------------------------------------------
class KoneksiError(Exception):
    pass


@st.cache_resource(show_spinner=False)
def _spreadsheet():
    try:
        if "gcp_json" in st.secrets:  # cara mudah: isi file JSON ditempel utuh
            info = json.loads(st.secrets["gcp_json"])
        else:  # cara lama: tiap kolom ditulis satu per satu
            info = dict(st.secrets["gcp_service_account"])
        sheet_id = st.secrets["sheets"]["spreadsheet_id"]
    except Exception as e:
        raise KoneksiError("Secrets Google Sheets belum diisi atau formatnya salah.") from e

    kredensial = Credentials.from_service_account_info(info, scopes=SCOPES)
    sh = gspread.authorize(kredensial).open_by_key(sheet_id)

    ada = {ws.title: ws for ws in sh.worksheets()}
    for nama, kolom in KOLOM.items():
        if nama not in ada:
            ws = sh.add_worksheet(title=nama, rows=1000, cols=len(kolom))
            ws.append_row(kolom, value_input_option="RAW")
        elif not ws_punya_header(ada[nama]):
            ada[nama].insert_row(kolom, 1, value_input_option="RAW")
    return sh


def ws_punya_header(ws) -> bool:
    return any(sel.strip() for sel in ws.row_values(1))


@st.cache_resource(show_spinner=False)
def _ws(nama_sheet: str):
    return _spreadsheet().worksheet(nama_sheet)


def pastikan_koneksi():
    """Panggil di awal halaman yang butuh data. Jika gagal: tampilkan pesan ramah lalu berhenti."""
    try:
        return _spreadsheet()
    except KoneksiError:
        st.error(
            "Website belum tersambung ke Google Sheets. "
            "Pengurus perlu mengisi Secrets di Streamlit (lihat README.md bagian 'Deploy')."
        )
    except gspread.exceptions.SpreadsheetNotFound:
        st.error(
            "Google Sheet tidak ditemukan. Periksa spreadsheet_id di Secrets, dan pastikan "
            "sheet sudah dibagikan ke email service account sebagai Editor."
        )
    except Exception as e:  # noqa: BLE001
        st.error("Tidak bisa terhubung ke Google Sheets. Coba muat ulang halaman ini.")
        with st.expander("Detail teknis (untuk pengurus)"):
            st.code(f"{type(e).__name__}: {e}")
    st.stop()


@st.cache_data(ttl=20, show_spinner=False)
def baca(nama_sheet: str) -> pd.DataFrame:
    baris = _ws(nama_sheet).get_all_records(numericise_ignore=["all"])
    df = pd.DataFrame(baris, columns=KOLOM[nama_sheet])
    return df.fillna("").astype(str)


def tambah_baris(nama_sheet: str, data: dict) -> None:
    baris = [str(data.get(k, "")) for k in KOLOM[nama_sheet]]
    _ws(nama_sheet).append_row(baris, value_input_option="RAW")
    baca.clear()


def ubah_baris(nama_sheet: str, id_baris: str, perubahan: dict) -> None:
    ws = _ws(nama_sheet)
    kolom = KOLOM[nama_sheet]
    daftar_id = ws.col_values(1)
    if id_baris not in daftar_id:
        raise ValueError(f"ID {id_baris} tidak ditemukan.")
    nomor = daftar_id.index(id_baris) + 1
    baris = ws.row_values(nomor)
    baris += [""] * (len(kolom) - len(baris))
    for nama_kolom, nilai in perubahan.items():
        baris[kolom.index(nama_kolom)] = str(nilai)
    rentang = f"A{nomor}:{rowcol_to_a1(nomor, len(kolom))}"
    ws.update(values=[baris[: len(kolom)]], range_name=rentang, raw=True)
    baca.clear()


def coba(fungsi, *args, **kwargs) -> bool:
    """Jalankan fungsi penyimpanan. True bila sukses, False (+ pesan ramah) bila gagal."""
    try:
        fungsi(*args, **kwargs)
        return True
    except Exception as e:  # noqa: BLE001
        st.error(
            "Data belum tersimpan karena ada gangguan koneksi ke Google Sheets. "
            "Mohon coba kirim lagi sebentar lagi."
        )
        with st.expander("Detail teknis (untuk pengurus)"):
            st.code(f"{type(e).__name__}: {e}")
        return False


def riwayat_boleh_tampil() -> bool:
    return bool(konten.TAMPILKAN_RIWAYAT_PUBLIK or st.session_state.get("admin_ok"))


def tampilkan_tabel(df: pd.DataFrame, kolom: list, jumlah: int = None) -> None:
    """Tabel terbaru di atas. Hanya kolom yang diminta (nomor kontak tidak ikut)."""
    if df.empty:
        st.caption("Belum ada data.")
        return
    tabel = df[kolom].iloc[::-1]
    if jumlah:
        tabel = tabel.head(jumlah)
    st.dataframe(tabel, hide_index=True)


# ---------------------------------------------------------------------
# Inventaris alat (Google Sheet, tab "Inventaris")
# ---------------------------------------------------------------------
RE_ID_ALAT = re.compile(r"\[([A-Z]{2,5}-\d{3,})\]\s*$")
KOLOM_TABEL_INVENTARIS = [
    "ID Alat", "Nama Alat", "Bidang", "Seri Pabrik", "Jumlah", "Dipinjam", "Tersedia",
    "Lokasi", "Keterangan",
]


def label_alat(nama: str, id_alat: str) -> str:
    return f"{nama} [{id_alat}]"


def id_dari_label(label: str) -> str:
    cocok = RE_ID_ALAT.search(str(label))
    return cocok.group(1) if cocok else ""


def _bidang_kanonik(teks: str) -> str:
    """'jaringan internet' -> 'Jaringan Internet' (sesuai nama di konten.BIDANG)."""
    for nama in konten.BIDANG:
        if nama.lower() == str(teks).strip().lower():
            return nama
    return str(teks).strip() or "Lainnya"


def _kode_bidang(bidang: str) -> str:
    info = konten.BIDANG.get(_bidang_kanonik(bidang))
    return str(info.get("kode", "ALT")).upper() if info else "ALT"


def buat_id_alat(bidang: str, id_ada) -> str:
    """ID unik berikutnya untuk satu bidang: AUD-001, AUD-002, ... (nomor terbesar + 1)."""
    kode = _kode_bidang(bidang)
    pola = re.compile(re.escape(kode) + r"-(\d+)")
    terbesar = 0
    for i in id_ada:
        cocok = pola.fullmatch(str(i).strip())
        if cocok:
            terbesar = max(terbesar, int(cocok.group(1)))
    return f"{kode}-{terbesar + 1:03d}"


def inventaris() -> pd.DataFrame:
    """Baris inventaris yang sudah punya ID dan nama."""
    df = baca(SHEET_INVENTARIS)
    ada = (df["ID Alat"].str.strip() != "") & (df["Nama Alat"].str.strip() != "")
    return df[ada].reset_index(drop=True)


def peta_alat() -> dict:
    """{id_alat: {...}} berurutan menurut bidang lalu ID. Dipakai untuk pilihan alat di semua form."""
    urutan = {nama: i for i, nama in enumerate(konten.BIDANG)}
    daftar = []
    for _, r in inventaris().iterrows():
        id_alat = r["ID Alat"].strip()
        nama = r["Nama Alat"].strip()
        daftar.append({
            "id": id_alat,
            "nama": nama,
            "bidang": _bidang_kanonik(r["Bidang"]),
            "seri": r["Seri Pabrik"].strip(),
            "jumlah": max(_ke_int(r["Jumlah"], 1), 0),
            "lokasi": r["Lokasi"].strip(),
            "keterangan": r["Keterangan"].strip(),
            "label": label_alat(nama, id_alat),
        })
    daftar.sort(key=lambda a: (urutan.get(a["bidang"], 99), a["id"]))
    return {a["id"]: a for a in daftar}


def hitung_dipinjam(df_peminjaman: pd.DataFrame) -> dict:
    """{id_alat: jumlah unit yang sedang dipinjam}, dari peminjaman berstatus 'Dipinjam'."""
    total = {}
    for _, r in df_peminjaman[df_peminjaman["Status"] == "Dipinjam"].iterrows():
        for label, jumlah in pecah_alat_detail(r["Alat"]):
            id_alat = id_dari_label(label)
            if id_alat:
                total[id_alat] = total.get(id_alat, 0) + jumlah
    return total


def stok_tersedia(alat: dict, dipinjam: dict) -> int:
    return max(alat["jumlah"] - dipinjam.get(alat["id"], 0), 0)


def tabel_inventaris() -> pd.DataFrame:
    """Tabel inventaris lengkap dengan kolom Dipinjam dan Tersedia."""
    dipinjam = hitung_dipinjam(baca(SHEET_PEMINJAMAN))
    baris = []
    for a in peta_alat().values():
        baris.append({
            "ID Alat": a["id"], "Nama Alat": a["nama"], "Bidang": a["bidang"],
            "Seri Pabrik": a["seri"], "Jumlah": a["jumlah"],
            "Dipinjam": dipinjam.get(a["id"], 0), "Tersedia": stok_tersedia(a, dipinjam),
            "Lokasi": a["lokasi"], "Keterangan": a["keterangan"],
        })
    return pd.DataFrame(baris, columns=KOLOM_TABEL_INVENTARIS)


def tambah_alat(data: dict) -> str:
    """Tambah satu alat dengan ID unik otomatis. Mengembalikan ID barunya."""
    ws = _ws(SHEET_INVENTARIS)
    id_baru = buat_id_alat(data.get("Bidang", ""), ws.col_values(1)[1:])
    tambah_baris(SHEET_INVENTARIS, {**data, "ID Alat": id_baru})
    return id_baru


def hapus_baris(nama_sheet: str, id_baris: str) -> None:
    ws = _ws(nama_sheet)
    daftar_id = ws.col_values(1)
    if id_baris not in daftar_id:
        raise ValueError(f"ID {id_baris} tidak ditemukan.")
    ws.delete_rows(daftar_id.index(id_baris) + 1)
    baca.clear()


def lengkapi_id_kosong() -> int:
    """Beri ID otomatis pada baris inventaris yang punya nama tapi belum punya ID
    (misalnya hasil tempel dari Excel). Mengembalikan jumlah baris yang diberi ID."""
    ws = _ws(SHEET_INVENTARIS)
    nilai = ws.get_all_values()
    if len(nilai) < 2:
        return 0
    lebar = len(KOLOM[SHEET_INVENTARIS])
    id_ada = [b[0].strip() for b in nilai[1:] if b and b[0].strip()]
    kolom_id, dibuat = [], 0
    for baris in nilai[1:]:
        baris = list(baris) + [""] * (lebar - len(baris))
        id_lama, nama = baris[0].strip(), baris[1].strip()
        if id_lama or not nama:
            kolom_id.append([id_lama])
        else:
            id_baru = buat_id_alat(baris[2], id_ada)
            id_ada.append(id_baru)
            kolom_id.append([id_baru])
            dibuat += 1
    if dibuat:
        ws.update(values=kolom_id, range_name=f"A2:A{len(nilai)}", raw=True)
        baca.clear()
    return dibuat


# ---------------------------------------------------------------------
# Tampilan: foto, kartu anggota, gaya CSS
# ---------------------------------------------------------------------
def _warna_aman(warna: str) -> str:
    return warna if re.fullmatch(r"#[0-9A-Fa-f]{6}", str(warna)) else "#475467"


def _teks_di_atas(warna: str) -> str:
    r, g, b = (int(warna[i:i + 2], 16) for i in (1, 3, 5))
    terang = (0.299 * r + 0.587 * g + 0.114 * b) / 255
    return "#101828" if terang > 0.6 else "#FFFFFF"


@st.cache_data(show_spinner=False)
def _foto_lokal(path_relatif: str) -> str:
    p = (AKAR / path_relatif).resolve()
    if not (p.is_file() and p.is_relative_to(AKAR)) or p.stat().st_size > 1_500_000:
        return ""
    mime = mimetypes.guess_type(p.name)[0] or "image/jpeg"
    return f"data:{mime};base64," + base64.b64encode(p.read_bytes()).decode()


def _foto_src(foto: str) -> str:
    foto = str(foto or "").strip()
    if not foto:
        return ""
    if foto.lower().startswith("https://"):
        return foto
    return _foto_lokal(foto)


def kartu_anggota_html(a: dict, warna: str) -> str:
    warna = _warna_aman(warna)
    nama = str(a.get("nama", ""))
    src = _foto_src(a.get("foto", ""))
    if src:
        avatar = f'<img class="kr-avatar" src="{esc(src)}" alt="Foto {esc(nama)}">'
    else:
        inisial = "".join(kata[0] for kata in nama.split()[:2]).upper() or "?"
        avatar = f'<div class="kr-avatar" style="color:{_teks_di_atas(warna)}">{esc(inisial)}</div>'
    return (
        f'<div class="kr-anggota" style="--w:{warna}">{avatar}<div>'
        f'<div class="nama">{esc(nama)}</div>'
        f'<div class="jabatan">{esc(a.get("jabatan", ""))}</div>'
        f'<div class="tentang">{esc(a.get("tentang", ""))}</div>'
        f'</div></div>'
    )


def _anyaman_kabel_uri() -> str:
    """Pola empat kabel berwarna (warna bidang) yang saling menganyam, untuk hiasan header."""
    warna = [_warna_aman(b.get("warna")) for b in konten.BIDANG.values()][:4]
    d = ("M-240 36 C-200 -4 -160 -4 -120 36 S-40 76 0 36 S80 -4 120 36 S200 76 240 36 "
         "S320 -4 360 36 S440 76 480 36")
    bagian = []
    for i, w in enumerate(warna):
        t = i * 60
        bagian.append(f"<path transform='translate({t})' d='{d}' stroke='{WARNA_INK}' stroke-width='14'/>")
        bagian.append(f"<path transform='translate({t})' d='{d}' stroke='{w}' stroke-width='7'/>")
    svg = (
        "<svg xmlns='http://www.w3.org/2000/svg' width='240' height='72' viewBox='0 0 240 72'>"
        f"<g fill='none' stroke-linecap='round'>{''.join(bagian)}</g></svg>"
    )
    return "data:image/svg+xml," + quote(svg)


_CSS = """
<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;800&display=swap');
h1, h2, h3 { font-family: 'Bricolage Grotesque', 'Trebuchet MS', system-ui, sans-serif !important; letter-spacing: -0.01em; }
[data-testid="stMainBlockContainer"], .block-container { max-width: 1180px; margin-left: auto; margin-right: auto; }
.kr-hero { position: relative; overflow: hidden; border-radius: 14px; padding: 2.6rem 2rem 6.2rem; background: __INK__; color: #fff; margin-bottom: 1.6rem; }
.kr-hero h1 { font-size: clamp(2.6rem, 7vw, 4.4rem) !important; line-height: 1 !important; margin: 0 0 .7rem !important; padding: 0 !important; font-weight: 800 !important; color: #fff !important; }
.kr-hero .kr-tag { font-size: 1.2rem; color: #E6ECF5; max-width: 34rem; line-height: 1.4; }
.kr-hero .kr-gereja { margin-top: .9rem; color: #AEBBD0; font-size: .98rem; }
.kr-legend { display: flex; flex-wrap: wrap; gap: .5rem; margin-top: 1.2rem; }
.kr-legend span { display: inline-flex; align-items: center; gap: .45rem; font-size: .88rem; color: #E6ECF5; background: rgba(255,255,255,.09); padding: .25rem .75rem; border-radius: 999px; }
.kr-legend i { width: .7rem; height: .7rem; border-radius: 50%; display: inline-block; }
.kr-hero:after { content: ""; position: absolute; left: 0; right: 0; bottom: 0; height: 72px; background-image: url("__ANYAMAN__"); background-repeat: repeat-x; background-size: 240px 72px; }
.kr-teks { max-width: 62ch; line-height: 1.65; font-size: 1.05rem; }
.kr-daftar { max-width: 62ch; line-height: 1.6; padding-left: 1.2rem; margin: 0; }
.kr-daftar li { margin-bottom: .45rem; }
.kr-kegiatan { display: grid; grid-template-columns: repeat(auto-fit, minmax(290px, 1fr)); column-gap: 2.2rem; }
.kr-k { display: flex; gap: .9rem; padding: .95rem 0; border-bottom: 1px solid #D5DBE4; }
.kr-k .ik { font-size: 1.7rem; line-height: 1.15; }
.kr-k b { display: block; margin-bottom: .15rem; }
.kr-k span { color: #475467; font-size: .95rem; line-height: 1.5; }
.kr-pimpinan { display: flex; flex-wrap: wrap; gap: .8rem; justify-content: center; }
.kr-orang { background: #fff; border: 1px solid #D5DBE4; border-radius: 10px; padding: .8rem 1.3rem; min-width: 230px; text-align: center; }
.kr-orang small { display: block; color: #667085; }
.kr-garis { width: 2px; height: 24px; background: #98A2B3; margin: 0 auto; }
.kr-bidang-grid { display: grid; grid-template-columns: repeat(auto-fit, minmax(200px, 1fr)); gap: .8rem; }
.kr-bidang { background: #fff; border: 1px solid #D5DBE4; border-top: 6px solid var(--w); border-radius: 10px; padding: .9rem 1rem; }
.kr-bidang .judul { font-weight: 700; font-size: 1.05rem; margin-bottom: .35rem; }
.kr-bidang p { margin: .1rem 0; font-size: .92rem; color: #344054; }
.kr-anggota-grid { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: .8rem; margin-bottom: 1.2rem; }
.kr-anggota { display: flex; gap: .95rem; background: #fff; border: 1px solid #D5DBE4; border-left: 6px solid var(--w); border-radius: 10px; padding: .95rem 1rem; }
.kr-avatar { flex: 0 0 64px; width: 64px; height: 64px; border-radius: 50%; object-fit: cover; background: var(--w); display: flex; align-items: center; justify-content: center; font-weight: 800; font-size: 1.3rem; }
.kr-anggota .nama { font-weight: 700; line-height: 1.25; }
.kr-anggota .jabatan { color: #475467; font-size: .9rem; margin-bottom: .3rem; }
.kr-anggota .tentang { font-size: .92rem; color: #344054; line-height: 1.5; }
.kr-catatan { color: #667085; font-size: .85rem; margin-top: 2rem; }
</style>
"""


def pasang_gaya() -> None:
    css = _CSS.replace("__INK__", WARNA_INK).replace("__ANYAMAN__", _anyaman_kabel_uri())
    st.markdown(css, unsafe_allow_html=True)
