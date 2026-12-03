"""Halaman Admin: ubah status laporan kerusakan, lihat semua data, unduh CSV."""
import hmac

import streamlit as st

import konten
from bantu import SHEET_KERUSAKAN, SHEET_PEMINJAMAN, baca, coba, pastikan_koneksi, ubah_baris

st.title("Admin")


def sandi_admin() -> str:
    try:
        return str(st.secrets["admin"]["password"])
    except Exception:  # noqa: BLE001
        return ""


sandi = sandi_admin()
if not sandi:
    st.warning("Sandi admin belum diatur. Tambahkan bagian [admin] password di Secrets.")
    st.stop()

if not st.session_state.get("admin_ok"):
    with st.form("login_admin"):
        sandi_masuk = st.text_input("Sandi admin", type="password")
        masuk = st.form_submit_button("Masuk", type="primary")
    if masuk:
        if hmac.compare_digest(sandi_masuk.encode(), sandi.encode()):
            st.session_state.admin_ok = True
            st.rerun()
        else:
            st.error("Sandi salah.")
    st.stop()

pastikan_koneksi()

a, b, _ = st.columns([1, 1, 4])
if a.button("Muat ulang data"):
    baca.clear()
    st.rerun()
if b.button("Keluar"):
    st.session_state.admin_ok = False
    st.rerun()

pesan = st.session_state.pop("pesan_admin", None)
if pesan:
    st.success(pesan)

df_rusak = baca(SHEET_KERUSAKAN)
df_pinjam = baca(SHEET_PEMINJAMAN)

tab1, tab2, tab3 = st.tabs(["Laporan kerusakan", "Peminjaman", "Unduh data"])

with tab1:
    kolom = st.columns(len(konten.STATUS_KERUSAKAN))
    for kol, status in zip(kolom, konten.STATUS_KERUSAKAN):
        kol.metric(status, int((df_rusak["Status"] == status).sum()))

    if df_rusak.empty:
        st.info("Belum ada laporan kerusakan.")
    else:
        terbaru = df_rusak.iloc[::-1]
        label = {r["ID"]: f'{r["Waktu Lapor"][:10]} | {r["Alat"]} | {r["Status"]}' for _, r in terbaru.iterrows()}
        pilih = st.selectbox("Pilih laporan untuk diperbarui", list(label), format_func=label.get)
        baris = df_rusak[df_rusak["ID"] == pilih].iloc[0]
        st.markdown(
            f"**Pelapor:** {baris['Pelapor']}  \n**Lokasi:** {baris['Lokasi']}  \n"
            f"**Kondisi:** {baris['Kondisi']} ({baris['Urgensi']})  \n**Deskripsi:** {baris['Deskripsi']}"
        )
        if baris["Link Foto"]:
            st.markdown(f"[Buka foto]({baris['Link Foto']})")

        with st.form(f"form_admin_{pilih}"):
            idx = konten.STATUS_KERUSAKAN.index(baris["Status"]) if baris["Status"] in konten.STATUS_KERUSAKAN else 0
            status_baru = st.selectbox("Status", konten.STATUS_KERUSAKAN, index=idx)
            catatan = st.text_area("Catatan admin", value=baris["Catatan Admin"])
            simpan = st.form_submit_button("Simpan perubahan", type="primary")
        if simpan:
            if coba(ubah_baris, SHEET_KERUSAKAN, pilih, {"Status": status_baru, "Catatan Admin": catatan.strip()[:500]}):
                st.session_state.pesan_admin = f"Laporan {pilih} diperbarui."
                st.rerun()

    st.subheader("Semua laporan")
    st.dataframe(df_rusak.iloc[::-1], hide_index=True)

with tab2:
    st.caption("Tampilan admin menyertakan nomor kontak peminjam.")
    st.dataframe(df_pinjam.iloc[::-1], hide_index=True)

with tab3:
    st.download_button(
        "Unduh laporan kerusakan (CSV)", df_rusak.to_csv(index=False).encode("utf-8-sig"),
        file_name="kerusakan.csv", mime="text/csv",
    )
    st.download_button(
        "Unduh data peminjaman (CSV)", df_pinjam.to_csv(index=False).encode("utf-8-sig"),
        file_name="peminjaman.csv", mime="text/csv",
    )
