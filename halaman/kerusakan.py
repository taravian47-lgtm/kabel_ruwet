"""Halaman Checklist Kerusakan Alat: form laporan + ringkasan laporan terbaru."""
import streamlit as st

import konten
from bantu import (
    SHEET_KERUSAKAN, baca, buat_id, coba, fmt_waktu, pastikan_koneksi,
    peta_alat, riwayat_boleh_tampil, sekarang, tambah_baris, tampilkan_tabel,
)

pastikan_koneksi()

LAINNYA = "Lainnya (tulis namanya di bawah)"
peta = peta_alat()  # daftar alat dari tab Inventaris di Google Sheet

st.title("Checklist Kerusakan Alat")
st.write("Menemukan alat yang rusak saat pengecekan? Isi form ini supaya tim bisa menindaklanjuti.")
if not peta:
    st.info("Inventaris alat belum diisi admin. Untuk sementara pilih Lainnya dan tulis nama alatnya.")

# Penghitung ini dinaikkan setelah laporan terkirim, supaya isian form kembali kosong.
if "kunci_kerusakan" not in st.session_state:
    st.session_state.kunci_kerusakan = 0
k = st.session_state.kunci_kerusakan

pesan = st.session_state.pop("pesan_kerusakan", None)
if pesan:
    st.success(pesan)

kiri, kanan = st.columns([3, 2], gap="large")

with kiri:
    with st.form(f"form_kerusakan_{k}"):
        pelapor = st.text_input("Nama pelapor", key=f"kr_pelapor_{k}")
        alat = st.selectbox(
            "Alat yang rusak", list(peta) + [LAINNYA],
            format_func=lambda x: LAINNYA if x == LAINNYA else peta[x]["label"],
            index=None, placeholder="Pilih alat", key=f"kr_alat_{k}",
        )
        alat_lain = st.text_input("Nama alat (isi hanya jika memilih Lainnya)", key=f"kr_lain_{k}")
        lokasi = st.text_input(
            "Lokasi alat", placeholder="Kosongkan jika sama dengan lokasi di inventaris",
            key=f"kr_lokasi_{k}",
        )
        kondisi = st.radio("Kondisi alat", konten.KONDISI_RUSAK, horizontal=True, key=f"kr_kondisi_{k}")
        urgensi = st.radio("Seberapa mendesak?", konten.URGENSI, key=f"kr_urgensi_{k}")
        deskripsi = st.text_area("Apa yang rusak? Ceritakan singkat", key=f"kr_desk_{k}")
        link_foto = st.text_input("Link foto (boleh dikosongkan)", key=f"kr_foto_{k}")
        kirim = st.form_submit_button("Kirim laporan", type="primary")

    if kirim:
        dari_inventaris = alat in peta
        if dari_inventaris:
            nama_alat = peta[alat]["label"]
            bidang_alat = peta[alat]["bidang"]
            lokasi_final = lokasi.strip() or peta[alat]["lokasi"]
        else:
            nama_alat = alat_lain.strip() if alat == LAINNYA else ""
            bidang_alat = "Lainnya"
            lokasi_final = lokasi.strip()

        masalah = []
        if not pelapor.strip():
            masalah.append("Nama pelapor wajib diisi.")
        if not nama_alat:
            masalah.append("Pilih alat yang rusak. Jika memilih Lainnya, tulis nama alatnya.")
        if not lokasi_final:
            masalah.append("Lokasi alat wajib diisi.")
        if not deskripsi.strip():
            masalah.append("Ceritakan singkat apa yang rusak.")

        if masalah:
            for m in masalah:
                st.error(m)
        else:
            id_laporan = buat_id("KRS")
            data = {
                "ID": id_laporan,
                "Waktu Lapor": fmt_waktu(sekarang()),
                "Pelapor": pelapor.strip()[:100],
                "Bidang": bidang_alat,
                "Alat": nama_alat[:150],
                "Lokasi": lokasi_final[:150],
                "Kondisi": kondisi,
                "Urgensi": urgensi,
                "Deskripsi": deskripsi.strip()[:1000],
                "Link Foto": link_foto.strip()[:300],
                "Sumber": "Checklist",
                "Status": konten.STATUS_KERUSAKAN[0],
                "Catatan Admin": "",
            }
            if coba(tambah_baris, SHEET_KERUSAKAN, data):
                st.session_state.pesan_kerusakan = (
                    f"Laporan terkirim dengan nomor {id_laporan}. Terima kasih sudah mengecek alat."
                )
                st.session_state.kunci_kerusakan += 1
                st.rerun()

with kanan:
    df = baca(SHEET_KERUSAKAN)
    st.subheader("Laporan terbaru")
    kolom_status = st.columns(len(konten.STATUS_KERUSAKAN))
    for kol, status in zip(kolom_status, konten.STATUS_KERUSAKAN):
        kol.metric(status, int((df["Status"] == status).sum()))
    if riwayat_boleh_tampil():
        tampilkan_tabel(df, ["Waktu Lapor", "Alat", "Kondisi", "Status"], konten.JUMLAH_BARIS_RIWAYAT)
    else:
        st.caption("Daftar laporan hanya dapat dilihat oleh admin.")
