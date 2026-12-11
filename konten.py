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
TAGLINE = "Connectivitas Tanpa Batas."
NAMA_GEREJA = "Gereja Katolik St. Paulus Miki Salatiga"
NAMA_TIM = "Tim Multimedia"
TENTANG = (
    "Tim Multimedia bergerak dalam bidan Audio Visual, Web Site, Kelistrikan, Jaringan Internet"
    "Mengembangkan kreatifitas anak muda dalam mengembangkan kemampuan diri dan menjadi dampak bagi orang sekitar"
)

# =====================================================================
# BAGIAN 2 - VISI, MISI, TUJUAN
# =====================================================================
VISI = "Menjadikan Tim Pelayanan Multimedia sebagai ruang kreatif yang ramah, inklusif, dan suportif bagi Orang Muda Katolik untuk mengekspresikan diri, bertumbuh dalam iman, serta mengembangkan talenta demi kemuliaan Tuhan dan pelayanan umat."

MISI = [
    "Membangun Komunitas yang Ramah dan Suportif",
    "Mengembangkan Talenta dan Kompetensi Teknis",
    "Mengembangkan Potensi Orang Muda Katolik",
]

TUJUAN = [
    "Menjadi wadah penyaluran minat dan bakat kreatif agar terarah pada kegiatan positif di lingkungan Gereja.",
    "Mendukung kelancaran perayaan Ekaristi dan berbagai acara paroki.",
    "Meningkatkan keahlian teknis produksi multimedia, melalui pengalaman terjun langsung di lapangan.",
]

# =====================================================================
# BAGIAN 3 - "MULTIMEDIA ST. PAULUS MIKI NGAPAIN AJA SIH?"
# Contoh kegiatan, silakan diganti/ditambah/dihapus.
# Format satu kegiatan:  {"ikon": "emoji", "judul": "...", "isi": "..."},
# =====================================================================
KEGIATAN = [
    {
        "ikon": "🎚️",
        "judul": "Pemeliharaan audio system",
        "isi": "Menyiapkan dan mengoperasikan sound system saat Misa dan kegiatan gereja.",
    },
    {
        "ikon": "🌐",
        "judul": "Pemeliharaan jaringan internet dan web site",
        "isi": "Memastikan koneksi internet stabil untuk kebutuhan live streaming dan administrasi. Develop web site gereja",
    },
    {
        "ikon": "⚡",
        "judul": "Pemeliharaan kelistrikan multimedia",
        "isi": "Menata instalasi listrik peralatan supaya safety",
    },
    {
        "ikon": "🎥",
        "judul": "Mengelola video dan siaran live streaming",
        "isi": "Pemeliharaan kamera, switcher, dan proyektor untuk siaran dan dokumentasi.",
    },
    {
        "ikon": "📦",
        "judul": "Merawat dan mendata alat",
        "isi": "Mengecek kondisi alat, mencatat kerusakan, dan mengatur peminjaman alat.",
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
        "kode": "AUD",
        "deskripsi": "Sound system, mikrofon, mixer, dan kabel audio.",
    },
    "Jaringan Internet": {
        "ikon": "🌐",
        "warna": "#2563EB",
        "kode": "NET",
        "deskripsi": "Router, access point, dan kabel jaringan.",
    },
    "Listrik": {
        "ikon": "⚡",
        "warna": "#D99A00",
        "kode": "LIS",
        "deskripsi": "Instalasi listrik, stabilizer, dan kabel roll.",
    },
    "Jaringan Video": {
        "ikon": "🎥",
        "warna": "#12936F",
        "kode": "VID",
        "deskripsi": "Kamera, switcher, proyektor, dan kabel video.",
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
    {"nama": "Alexander Bram Hendrawan", "bidang": "Audio", "jabatan": "Anggota",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": "Foto Profile/Desain Tanpa Judul.jpg"},
    {"nama": "Nama Anggota Audio 2", "bidang": "Audio", "jabatan": "Anggota",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},

    # ---- Jaringan Internet ----
    {"nama": "Fransiskus Asisi Aldi Nugroho", "bidang": "Jaringan Internet", "jabatan": "Koordinator",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},
    {"nama": "Cornellius Galuh Trisetyo", "bidang": "Jaringan Internet", "jabatan": "Anggota",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},
    {"nama": "Ferdinand Putra Nugroho", "bidang": "Jaringan Internet", "jabatan": "Anggota",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},

    # ---- Listrik ----
    {"nama": "Gregorius Dimas Cahyo Saputro", "bidang": "Listrik", "jabatan": "Koordinator",
     "tentang": "[Satu kalimat tentang diri Anda.]", "foto": ""},
    {"nama": "Agustinus Marcellino Kurnia Adi Pratama", "bidang": "Listrik", "jabatan": "Anggota",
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
        "Mixer Soundcraft",
        "Mixer Mackie",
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
TAMPILKAN_INVENTARIS_PUBLIK = True

TAMPILKAN_RIWAYAT_PUBLIK = True
JUMLAH_BARIS_RIWAYAT = 15

NOTIF_PEMINJAMAN = True

ALAMAT_WEBSITE = ""
