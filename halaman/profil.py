"""Halaman Profil Anggota: semua profil dalam satu halaman, dikelompokkan per bidang."""
import streamlit as st

import konten
from bantu import anggota_bidang, kartu_anggota_html

st.title("Profil Anggota")
st.caption(f"{konten.NAMA_TIM} {konten.NAMA_GEREJA}")

for nama_bidang, info in konten.BIDANG.items():
    st.subheader(f"{info['ikon']} {nama_bidang}")
    st.caption(info.get("deskripsi", ""))
    daftar = anggota_bidang(nama_bidang)
    if not daftar:
        st.info("Belum ada anggota di bidang ini.")
        continue
    kartu = "".join(kartu_anggota_html(a, info["warna"]) for a in daftar)
    st.markdown(f'<div class="kr-anggota-grid">{kartu}</div>', unsafe_allow_html=True)
