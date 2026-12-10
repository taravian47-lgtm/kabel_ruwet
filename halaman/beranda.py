"""Halaman Beranda: sambutan, visi misi, tujuan, kegiatan, struktur tim."""
import streamlit as st

import konten
from bantu import esc, jumlah_anggota, nama_koordinator

# ---- Header ----
chip = "".join(
    f'<span><i style="background:{esc(b["warna"])}"></i>{esc(nama)}</span>'
    for nama, b in konten.BIDANG.items()
)
st.markdown(
    f'<div class="kr-hero"><h1>{esc(konten.NAMA_SITUS)}</h1>'
    f'<div class="kr-tag">{esc(konten.TAGLINE)}</div>'
    f'<div class="kr-gereja">{esc(konten.NAMA_TIM)} {esc(konten.NAMA_GEREJA)}</div>'
    f'<div class="kr-legend">{chip}</div></div>',
    unsafe_allow_html=True,
)

st.markdown(f'<div class="kr-teks">{esc(konten.TENTANG)}</div>', unsafe_allow_html=True)

# ---- Pintasan ----
st.write("")
k1, k2, k3, k4 = st.columns(4)
with k1:
    st.page_link("halaman/profil.py", label="Lihat profil anggota", icon="👥")
with k2:
    st.page_link("halaman/inventaris.py", label="Lihat inventaris alat", icon="🗃️")
with k3:
    st.page_link("halaman/kerusakan.py", label="Laporkan alat rusak", icon="🛠️")
with k4:
    st.page_link("halaman/peminjaman.py", label="Pinjam atau kembalikan alat", icon="📦")

# ---- Visi & Misi ----
st.subheader("Visi dan Misi")
kv, km = st.columns(2)
with kv:
    st.markdown("**Visi**")
    st.markdown(f'<div class="kr-teks">{esc(konten.VISI)}</div>', unsafe_allow_html=True)
with km:
    st.markdown("**Misi**")
    butir = "".join(f"<li>{esc(m)}</li>" for m in konten.MISI)
    st.markdown(f'<ul class="kr-daftar">{butir}</ul>', unsafe_allow_html=True)

# ---- Tujuan ----
st.subheader("Tujuan Multimedia")
butir = "".join(f"<li>{esc(t)}</li>" for t in konten.TUJUAN)
st.markdown(f'<ul class="kr-daftar">{butir}</ul>', unsafe_allow_html=True)

# ---- Kegiatan ----
st.subheader("Multimedia St. Paulus Miki ngapain aja sih?")
baris = "".join(
    f'<div class="kr-k"><div class="ik">{esc(k["ikon"])}</div>'
    f'<div><b>{esc(k["judul"])}</b><span>{esc(k["isi"])}</span></div></div>'
    for k in konten.KEGIATAN
)
st.markdown(f'<div class="kr-kegiatan">{baris}</div>', unsafe_allow_html=True)

# ---- Struktur ----
st.subheader("Struktur Tim")
pimpinan = "".join(
    f'<div class="kr-orang"><b>{esc(o["nama"])}</b><small>{esc(o["jabatan"])}</small></div>'
    for o in (konten.PEMBINA , konten.KETUA)
)
kartu_bidang = "".join(
    f'<div class="kr-bidang" style="--w:{esc(b["warna"])}">'
    f'<div class="judul">{esc(b["ikon"])} {esc(nama)}</div>'
    f'<p>Koordinator: {esc(nama_koordinator(nama))}</p>'
    f'<p>{jumlah_anggota(nama)} anggota</p></div>'
    for nama, b in konten.BIDANG.items()
)
st.markdown(
    f'<div class="kr-pimpinan">{pimpinan}</div><div class="kr-garis"></div>'
    f'<div class="kr-bidang-grid">{kartu_bidang}</div>',
    unsafe_allow_html=True,
)
