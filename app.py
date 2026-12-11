"""
app.py  -  pintu masuk website "Kabel Ruwet".
Menjalankan: streamlit run app.py
Untuk update rutin, ubah konten.py (bukan file ini).
"""
import streamlit as st

import konten
from bantu import pasang_gaya

st.set_page_config(
    page_title=f"{konten.NAMA_SITUS} | {konten.NAMA_TIM} {konten.NAMA_GEREJA}",
    page_icon=konten.IKON,
    layout="wide",
)
pasang_gaya()

halaman = st.navigation(
    [
        st.Page("halaman/beranda.py", title="Beranda", icon="🏠", default=True),
        st.Page("halaman/profil.py", title="Profil Anggota", icon="👥"),
        st.Page("halaman/kerusakan.py", title="Checklist Kerusakan", icon="🛠️"),
        st.Page("halaman/peminjaman.py", title="Peminjaman Alat", icon="📦"),
        st.Page("halaman/inventaris.py", title="Inventaris Alat", icon="🗃️"),
        st.Page("halaman/admin.py", title="Admin", icon="🔐"),
    ]
)

with st.sidebar:
    st.caption(f"{konten.NAMA_SITUS}\n\n © {konten.NAMA_TIM} {konten.NAMA_GEREJA}")

halaman.run()
