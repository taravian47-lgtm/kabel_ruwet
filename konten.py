"""
konten.py  -  ISI WEBSITE "KABEL RUWET"

Hampir semua teks yang perlu diperbarui ada di file ini.
Anda TIDAK perlu mengubah file lain untuk update rutin.

Aturan menyunting (penting):
  - Ubah hanya teks di dalam tanda kutip "..."  jangan hapus tanda kutip, koma, atau kurung.
  - Setiap baris data diakhiri koma (,).
  - Tulisan berawalan "[ ... ]" adalah PLACEHOLDER: ganti dengan isi sebenarnya.
"""

# =====================================================================
# BAGIAN 1 - IDENTITAS WEBSITE
# =====================================================================
NAMA_SITUS = "Kabel Ruwet"
IKON = "🔌"
TAGLINE = "Kabelnya boleh ruwet, pelayanannya harus rapi."
NAMA_GEREJA = "Gereja Katolik St. Paulus Miki Salatiga"
NAMA_TIM = "Tim Multimedia"
TENTANG = (
    "[Tuliskan 2-3 kalimat tentang tim multimedia: siapa kami, "
    "sejak kapan berdiri, dan apa yang kami layani.]"
)

# =====================================================================
# BAGIAN 2 - VISI, MISI, TUJUAN
# =====================================================================
VISI = "[Tuliskan visi multimedia di sini.]"

MISI = [
    "[Misi 1 - tuliskan di sini.]",
    "[Misi 2 - tuliskan di sini.]",
    "[Misi 3 - tuliskan di sini.]",
]

TUJUAN = [
    "[Tujuan 1 - tuliskan di sini.]",
    "[Tujuan 2 - tuliskan di sini.]",
    "[Tujuan 3 - tuliskan di sini.]",
]

# =====================================================================
# BAGIAN 3 - "MULTIMEDIA ST. PAULUS MIKI NGAPAIN AJA SIH?"
# Contoh kegiatan, silakan diganti/ditambah/dihapus.
# Format satu kegiatan:  {"ikon": "emoji", "judul": "...", "isi": "..."},
# =====================================================================
KEGIATAN = [
    {
        "ikon": "🎚️",
        "judul": "Mengatur suara",
        "isi": "[Contoh] Menyiapkan dan mengoperasikan sound system saat Misa dan kegiatan gereja.",
    },
    {
        "ikon": "🌐",
        "judul": "Menjaga jaringan internet",
        "isi": "[Contoh] Memastikan koneksi internet stabil untuk kebutuhan live streaming dan administrasi.",
    },
    {
        "ikon": "⚡",
        "judul": "Mengurus kelistrikan multimedia",
        "isi": "[Contoh] Menata instalasi listrik peralatan agar aman dan tidak ruwet.",
    },
    {
        "ikon": "🎥",
        "judul": "Mengelola video dan siaran",
        "isi": "[Contoh] Mengoperasikan kamera, switcher, dan proyektor untuk siaran dan dokumentasi.",
    },
    {
        "ikon": "📦",
        "judul": "Merawat dan mendata alat",
        "isi": "[Contoh] Mengecek kondisi alat, mencatat kerusakan, dan mengatur peminjaman alat.",
    },
]

# =====================================================================
# BAGIAN 4 - STRUKTUR TIM
# Koordinator tiap bidang diambil OTOMATIS dari daftar ANGGOTA (Bagian 5):
# anggota dengan jabatan yang diawali kata "Koordinator".
# =====================================================================

PEMBINA = {"nama": "Paus leo XIV", "jabatan": "Petinggi gereja"}
KETUA = {"nama": "Alexander Bram Hendrawan", "jabatan": "Ketua Tim Multimedia"}

# Jangan ubah nama bidang kalau tidak perlu: nama di sini harus sama persis
# dengan isian "bidang" pada ANGGOTA dan nama kunci pada INVENTARIS.
BIDANG = {
    "Audio": {
        "ikon": "🎚️",
        "warna": "#D83A3F",
        "deskripsi": "[Contoh] Sound system, mikrofon, mixer, dan kabel audio.",
    },
    "Jaringan Internet": {
        "ikon": "🌐",
        "warna": "#2563EB",
        "deskripsi": "[Contoh] Router, access point, dan kabel jaringan.",
    },
    "Listrik": {
        "ikon": "⚡",
        "warna": "#D99A00",
        "deskripsi": "[Contoh] Instalasi listrik, stabilizer, dan kabel roll.",
    },
    "Jaringan Video": {
        "ikon": "🎥",
        "warna": "#12936F",
        "deskripsi": "[Contoh] Kamera, switcher, proyektor, dan kabel video.",
    },
}

# =====================================================================
# BAGIAN 5 - DAFTAR ANGGOTA (tampil di halaman Profil Anggota)
#
# Menambah anggota  : salin satu blok { ... }, tempel di bawahnya, lalu ubah isinya.
# Menghapus anggota : hapus satu blok { ... } lengkap dengan komanya.
# "bidang"  : harus salah satu dari: Audio, Jaringan Internet, Listrik, Jaringan Video
# "jabatan" : tulis "Koordinator" agar tampil sebagai koordinator di halaman Beranda
# "foto"    : boleh dikosongkan "" (akan tampil inisial nama). Isi dengan:
#               - alamat link foto (https://...), atau
#               - lokasi file di repo, misalnya "assets/foto/budi.jpg"
#             Disarankan foto persegi, lebar sekitar 300 piksel agar ringan.
# =====================================================================
ANGGOTA = [
    # ---- Audio ----
    {"nama": "Guruh viantara Putra", "bidang": "Audio", "jabatan": "Koordinator",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},
    {"nama": "Nama Anggota Audio 1", "bidang": "Audio", "jabatan": "Anggota",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},
    {"nama": "Nama Anggota Audio 2", "bidang": "Audio", "jabatan": "Anggota",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},

    # ---- Jaringan Internet ----
    {"nama": "Franciscus Aldy Nugroho", "bidang": "Jaringan Internet", "jabatan": "Koordinator",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},
    {"nama": "Nama Anggota Internet 1", "bidang": "Jaringan Internet", "jabatan": "Anggota",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},
    {"nama": "Nama Anggota Internet 2", "bidang": "Jaringan Internet", "jabatan": "Anggota",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},

    # ---- Listrik ----
    {"nama": "Gregorius Dimas Cahyo Saputro", "bidang": "Listrik", "jabatan": "Koordinator",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},
    {"nama": "Nama Anggota Listrik 1", "bidang": "Listrik", "jabatan": "Anggota",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},
    {"nama": "Nama Anggota Listrik 2", "bidang": "Listrik", "jabatan": "Anggota",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},

    # ---- Jaringan Video ----
    {"nama": "Benedikta Widyasih Surya Dewi", "bidang": "Jaringan Video", "jabatan": "Koordinator",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},
    {"nama": "Nama Anggota Video 1", "bidang": "Jaringan Video", "jabatan": "Anggota",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},
    {"nama": "Nama Anggota Video 2", "bidang": "Jaringan Video", "jabatan": "Anggota",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},
]

# =====================================================================
# BAGIAN 6 - DAFTAR ALAT (muncul sebagai pilihan di form kerusakan & peminjaman)
# Contoh isi, silakan diganti sesuai inventaris sebenarnya.
# Aturan: nama alat harus UNIK (tidak boleh ada nama yang sama di dua bidang)
# dan jangan memakai tanda titik koma (;) atau tanda silang (×) di nama alat.
# Tip: bedakan alat sejenis dengan kode, misalnya "Mic Wireless 01", "Mic Wireless 02".
# =====================================================================
INVENTARIS = {
    "Audio": [
        "Mixer Digital",
        "Mic Wireless 01",
        "Mic Wireless 02",
        "Mic Kabel 01",
        "Speaker Utama Kiri",
        "Speaker Utama Kanan",
        "Kabel XLR 10m",
    ],
    "Jaringan Internet": [
        "Router Utama",
        "Access Point 01",
        "Switch LAN 8 Port",
        "Kabel LAN 20m",
    ],
    "Listrik": [
        "Stabilizer",
        "Kabel Roll 10m",
        "Terminal Listrik 01",
    ],
    "Jaringan Video": [
        "Kamera 01",
        "Kamera 02",
        "Tripod 01",
        "Video Switcher",
        "Proyektor",
        "Kabel HDMI 10m",
    ],
}

# =====================================================================
# BAGIAN 7 - PILIHAN PADA FORM
# =====================================================================
KONDISI_RUSAK = ["Rusak ringan", "Perlu servis", "Rusak berat"]
URGENSI = ["Rendah", "Sedang", "Tinggi (dibutuhkan untuk jadwal terdekat)"]
STATUS_KERUSAKAN = ["Baru", "Diproses", "Selesai"]   # urutan = alur penanganan
KONDISI_AMBIL = ["Baik semua", "Ada catatan"]
KONDISI_KEMBALI = ["Baik semua", "Ada yang bermasalah"]

# =====================================================================
# BAGIAN 8 - PENGATURAN
# =====================================================================
# True  = tabel riwayat laporan & peminjaman terlihat oleh siapa saja yang membuka website
# False = tabel hanya terlihat oleh admin (nomor kontak peminjam TIDAK pernah ditampilkan publik)
TAMPILKAN_RIWAYAT_PUBLIK = True
JUMLAH_BARIS_RIWAYAT = 15
