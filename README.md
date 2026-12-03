# Kabel Ruwet

Website Tim Multimedia Gereja Katolik St. Paulus Miki Salatiga (Streamlit).

Halaman: Beranda, Profil Anggota, Checklist Kerusakan, Peminjaman Alat, Admin.

## Struktur file

```
app.py                    pintu masuk + menu (jarang diubah)
konten.py                 SEMUA teks, anggota, daftar alat  <-- file yang Anda edit rutin
bantu.py                  fungsi bantu, koneksi Google Sheets, CSS (jarang diubah)
halaman/                  beranda, profil, kerusakan, peminjaman, admin
assets/foto/              taruh foto anggota di sini (opsional)
.streamlit/config.toml    tema warna
.streamlit/secrets.toml.example   contoh isi rahasia (salin jadi secrets.toml)
requirements.txt          daftar library
```

## 1. Siapkan Google Sheet (tempat data tersimpan)

Data form disimpan di Google Sheets karena file di Streamlit Cloud hilang saat aplikasi restart.

1. Buat Google Sheet kosong, misalnya "Kabel Ruwet DB". Tidak perlu membuat tab/kolom: website membuat tab `Kerusakan` dan `Peminjaman` beserta judul kolomnya otomatis.
2. Buka https://console.cloud.google.com, buat project baru.
3. Menu APIs & Services > Library > cari "Google Sheets API" > Enable.
4. APIs & Services > Credentials > Create credentials > Service account. Beri nama bebas, lanjutkan sampai selesai.
5. Buka service account tadi > tab Keys > Add key > Create new key > JSON. File JSON akan terunduh. Simpan baik-baik dan jangan di-upload ke GitHub.
6. Buka Google Sheet > Share > tambahkan alamat `client_email` dari file JSON sebagai Editor.
7. Salin ID sheet dari link: `https://docs.google.com/spreadsheets/d/<ID>/edit`.

## 2. Jalankan di komputer (uji coba)

```
python -m venv .venv
.venv\Scripts\activate          (Windows)   atau   source .venv/bin/activate   (Mac/Linux)
pip install -r requirements.txt
```

Salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`, isi dengan data dari file JSON, ID sheet, dan sandi admin. Lalu:

```
streamlit run app.py
```

## 3. Deploy gratis di Streamlit Community Cloud

1. Buat repository di GitHub, upload semua file (kecuali `secrets.toml` dan file JSON; sudah diatur `.gitignore`).
2. Buka https://share.streamlit.io, login dengan GitHub, klik Create app.
3. Pilih repository, branch `main`, dan Main file path `app.py`.
4. Isi App URL (subdomain), misalnya `kabelruwet`, sehingga alamatnya `kabelruwet.streamlit.app` bila belum dipakai orang lain.
5. Klik Advanced settings, tempel seluruh isi `secrets.toml` pada kolom Secrets, lalu Deploy.

Catatan: aplikasi yang tidak dikunjungi 12 jam akan tidur. Pengunjung cukup menekan tombol "wake up".

## 4. Update isi website

Semua perubahan rutin dilakukan di `konten.py`. Setelah mengedit di GitHub (ikon pensil > Commit changes), website otomatis memperbarui diri dalam beberapa saat.

| Mau mengubah | Variabel di konten.py | Baris (awal) |
|---|---|---|
| Nama, tagline, nama gereja, paragraf "tentang" | NAMA_SITUS, TAGLINE, NAMA_GEREJA, TENTANG | 16-24 |
| Visi | VISI | 29 |
| Misi | MISI | 31-35 |
| Tujuan | TUJUAN | 37-41 |
| Kegiatan ("ngapain aja sih?") | KEGIATAN | 48-75 |
| Pembina dan ketua | PEMBINA, KETUA | 81-82 |
| Deskripsi tiap bidang | BIDANG | 86-108 |
| Menambah/mengganti anggota | ANGGOTA | 121-153 |
| Daftar alat (pilihan di form) | INVENTARIS | 162-192 |
| Pilihan kondisi/urgensi/status | KONDISI_RUSAK dst. | 196-200 |
| Sembunyikan riwayat dari publik | TAMPILKAN_RIWAYAT_PUBLIK | 207 |

Nomor baris akan bergeser kalau Anda menambah atau menghapus baris. Cari nama variabelnya (Ctrl+F).

Foto anggota: unggah foto persegi (lebar sekitar 300 piksel) ke folder `assets/foto/`, lalu isi `"foto": "assets/foto/nama-file.jpg"` pada anggota tersebut.

## Pemecahan masalah

- "Website belum tersambung ke Google Sheets": Secrets belum diisi atau salah format.
- "Google Sheet tidak ditemukan": ID salah, atau sheet belum dibagikan ke `client_email` sebagai Editor.
- Data tidak tersimpan: cek apakah Google Sheets API sudah di-Enable di project yang sama dengan service account.
