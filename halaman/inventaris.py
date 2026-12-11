"""Halaman Inventaris: daftar alat multimedia, jumlah, dan ketersediaan (dari Google Sheet)."""
import streamlit as st

import konten
from bantu import pastikan_koneksi, tabel_inventaris

pastikan_koneksi()

st.title("Inventaris Alat")

if not konten.TAMPILKAN_INVENTARIS_PUBLIK and not st.session_state.get("admin_ok"):
    st.info("Daftar inventaris hanya dapat dilihat oleh admin.")
    st.stop()

tabel = tabel_inventaris()
if tabel.empty:
    st.info("Inventaris belum diisi. Admin dapat menambahkan alat lewat halaman Admin, tab Inventaris.")
    st.stop()

m1, m2, m3, m4 = st.columns(4)
m1.metric("Jenis alat", len(tabel))
m2.metric("Total unit", int(tabel["Jumlah"].sum()))
m3.metric("Tersedia untuk dipinjam", int(tabel["Tersedia"].sum()))
m4.metric("Alat permanen", int((tabel["Bisa Dipinjam"] == "Tidak").sum()))

f1, f2 = st.columns([1, 2])
bidang_pilih = f1.selectbox("Bidang", ["Semua bidang"] + list(konten.BIDANG))
cari = f2.text_input("Cari alat", placeholder="Nama, ID, nomor seri, atau lokasi")
hanya_pinjam = st.checkbox("Tampilkan hanya alat yang bisa dipinjam")

hasil = tabel
if bidang_pilih != "Semua bidang":
    hasil = hasil[hasil["Bidang"] == bidang_pilih]
if hanya_pinjam:
    hasil = hasil[hasil["Bisa Dipinjam"] == "Ya"]
if cari.strip():
    teks = (hasil["ID Alat"] + " " + hasil["Nama Alat"] + " " + hasil["Seri Pabrik"] + " " + hasil["Lokasi"]).str.lower()
    hasil = hasil[teks.str.contains(cari.strip().lower(), regex=False)]

if hasil.empty:
    st.caption("Tidak ada alat yang cocok.")
else:
    st.dataframe(hasil, hide_index=True)
st.caption(
    "Tersedia = Jumlah dikurangi unit yang sedang dipinjam. "
    "Alat permanen (Bisa Dipinjam = Tidak) tidak dapat dipinjam, sehingga kolom Tersedia-nya 0."
)
