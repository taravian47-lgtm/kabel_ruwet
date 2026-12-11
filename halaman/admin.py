"""Halaman Admin: laporan kerusakan, peminjaman, INVENTARIS alat, notifikasi email, dan unduh data."""
import hmac

import streamlit as st

import konten
from bantu import (
    SHEET_INVENTARIS, SHEET_KERUSAKAN, SHEET_PEMINJAMAN, baca, coba, hapus_baris,
    hitung_dipinjam, kirim_email, lengkapi_id_kosong, pastikan_koneksi, peta_alat,
    ringkasan_email, tabel_inventaris, tambah_alat, ubah_baris,
)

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
df_inv = baca(SHEET_INVENTARIS)

tab1, tab2, tab3, tab5, tab4 = st.tabs(
    ["Laporan kerusakan", "Peminjaman", "Inventaris", "Notifikasi email", "Unduh data"]
)

# =====================================================================
# LAPORAN KERUSAKAN
# =====================================================================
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
            simpan = st.form_submit_button("Simpan status laporan", type="primary")
        if simpan:
            if coba(ubah_baris, SHEET_KERUSAKAN, pilih, {"Status": status_baru, "Catatan Admin": catatan.strip()[:500]}):
                st.session_state.pesan_admin = f"Laporan {pilih} diperbarui."
                st.rerun()

    st.subheader("Semua laporan")
    st.dataframe(df_rusak.iloc[::-1], hide_index=True)

# =====================================================================
# PEMINJAMAN
# =====================================================================
with tab2:
    st.caption("Tampilan admin menyertakan nomor kontak peminjam.")
    st.dataframe(df_pinjam.iloc[::-1], hide_index=True)

# =====================================================================
# INVENTARIS
# =====================================================================
with tab3:
    peta = peta_alat()
    dipinjam = hitung_dipinjam(df_pinjam)
    tabel = tabel_inventaris()
    ki = st.session_state.setdefault("kunci_inv", 0)
    nama_bidang = list(konten.BIDANG)

    def cek_alat(nama: str, seri: str, id_sendiri: str = "") -> list:
        masalah = []
        if not nama.strip():
            masalah.append("Nama alat wajib diisi.")
        if any(c in nama for c in (";", "×", "[", "]")):
            masalah.append("Nama alat tidak boleh memuat tanda ; × [ ].")
        if seri.strip():
            for a in peta.values():
                if a["id"] != id_sendiri and a["seri"].lower() == seri.strip().lower():
                    masalah.append(f"Nomor seri ini sudah terdaftar pada {a['label']}.")
        return masalah

    m1, m2, m3 = st.columns(3)
    m1.metric("Jenis alat", len(tabel))
    m2.metric("Total unit", int(tabel["Jumlah"].sum()))
    m3.metric("Sedang dipinjam", int(tabel["Dipinjam"].sum()))

    # ---- Tambah alat ----
    st.subheader("Tambah alat baru")
    st.caption(
        "ID alat dibuat otomatis (contoh: AUD-001) dan tidak bisa diubah. Tempelkan ID itu "
        "sebagai label/stiker pada alat. Alat yang perlu dilacak satu per satu (misalnya tiap "
        "mikrofon) sebaiknya ditambahkan sebagai alat terpisah dengan jumlah 1."
    )
    with st.form(f"form_tambah_alat_{ki}"):
        nama_baru = st.text_input("Nama alat", key=f"ia_nama_{ki}")
        bidang_baru = st.selectbox("Bidang", nama_bidang, key=f"ia_bidang_{ki}")
        seri_baru = st.text_input("Nomor seri dari pabrik", placeholder="Kosongkan jika tidak ada", key=f"ia_seri_{ki}")
        jumlah_baru = st.number_input("Jumlah alat", min_value=1, max_value=9999, value=1, step=1, key=f"ia_jumlah_{ki}")
        lokasi_baru = st.text_input("Lokasi alat", placeholder="Contoh: lemari ruang kontrol", key=f"ia_lokasi_{ki}")
        ket_baru = st.text_area("Keterangan", key=f"ia_ket_{ki}")
        bisa_baru = st.checkbox(
            "Alat ini boleh dipinjam (hilangkan centang untuk alat permanen)",
            value=True, key=f"ia_bisa_{ki}",
        )
        tambah = st.form_submit_button("Tambah alat", type="primary")

    if tambah:
        masalah = cek_alat(nama_baru, seri_baru)
        if masalah:
            for m in masalah:
                st.error(m)
        else:
            hasil = {}

            def _simpan():
                hasil["id"] = tambah_alat({
                    "Nama Alat": nama_baru.strip()[:100],
                    "Bidang": bidang_baru,
                    "Seri Pabrik": seri_baru.strip()[:100],
                    "Jumlah": int(jumlah_baru),
                    "Lokasi": lokasi_baru.strip()[:150],
                    "Keterangan": ket_baru.strip()[:500],
                    "Bisa Dipinjam": "Ya" if bisa_baru else "Tidak",
                })

            if coba(_simpan):
                st.session_state.pesan_admin = f"Alat ditambahkan dengan ID {hasil['id']}."
                st.session_state.kunci_inv += 1
                st.rerun()

    # ---- Ubah / hapus ----
    st.subheader("Ubah atau hapus alat")
    if not peta:
        st.caption("Belum ada alat di inventaris.")
    else:
        pilih_alat = st.selectbox(
            "Pilih alat", list(peta), format_func=lambda i: peta[i]["label"],
            index=None, placeholder="Pilih alat", key=f"ie_pilih_{ki}",
        )
        if pilih_alat:
            a = peta[pilih_alat]
            st.markdown(f"**ID Alat:** `{pilih_alat}` (tetap, tidak bisa diubah)")
            with st.form(f"form_ubah_alat_{pilih_alat}"):
                nama_u = st.text_input("Nama alat", value=a["nama"])
                bidang_u = st.selectbox(
                    "Bidang", nama_bidang,
                    index=nama_bidang.index(a["bidang"]) if a["bidang"] in nama_bidang else 0,
                )
                seri_u = st.text_input("Nomor seri dari pabrik", value=a["seri"])
                jumlah_u = st.number_input("Jumlah alat", min_value=1, max_value=9999, value=max(a["jumlah"], 1), step=1)
                lokasi_u = st.text_input("Lokasi alat", value=a["lokasi"])
                ket_u = st.text_area("Keterangan", value=a["keterangan"])
                bisa_u = st.checkbox(
                    "Alat ini boleh dipinjam (hilangkan centang untuk alat permanen)",
                    value=a["bisa_dipinjam"],
                )
                simpan_u = st.form_submit_button("Simpan perubahan alat", type="primary")

            if simpan_u:
                masalah = cek_alat(nama_u, seri_u, id_sendiri=pilih_alat)
                if int(jumlah_u) < dipinjam.get(pilih_alat, 0):
                    masalah.append(
                        f"Jumlah tidak boleh kurang dari unit yang sedang dipinjam ({dipinjam.get(pilih_alat, 0)})."
                    )
                if masalah:
                    for m in masalah:
                        st.error(m)
                elif coba(ubah_baris, SHEET_INVENTARIS, pilih_alat, {
                    "Nama Alat": nama_u.strip()[:100],
                    "Bidang": bidang_u,
                    "Seri Pabrik": seri_u.strip()[:100],
                    "Jumlah": int(jumlah_u),
                    "Lokasi": lokasi_u.strip()[:150],
                    "Keterangan": ket_u.strip()[:500],
                    "Bisa Dipinjam": "Ya" if bisa_u else "Tidak",
                }):
                    st.session_state.pesan_admin = f"Alat {pilih_alat} diperbarui."
                    st.session_state.kunci_inv += 1
                    st.rerun()

            yakin = st.checkbox("Saya yakin ingin menghapus alat ini", key=f"ih_yakin_{pilih_alat}")
            if st.button("Hapus alat", key=f"ih_hapus_{pilih_alat}"):
                if not yakin:
                    st.error("Centang kotak konfirmasi terlebih dahulu.")
                elif dipinjam.get(pilih_alat, 0) > 0:
                    st.error("Alat ini masih tercatat sedang dipinjam. Selesaikan pengembaliannya dulu.")
                elif coba(hapus_baris, SHEET_INVENTARIS, pilih_alat):
                    st.session_state.pesan_admin = f"Alat {pilih_alat} dihapus dari inventaris."
                    st.session_state.kunci_inv += 1
                    st.rerun()

    # ---- Lengkapi ID kosong ----
    st.subheader("Beri ID otomatis pada baris tanpa ID")
    st.caption(
        "Untuk alat yang Anda tempel langsung ke Google Sheet (tab Inventaris), misalnya dari Excel, "
        "tanpa mengisi kolom ID Alat. Isi minimal kolom Nama Alat dan Bidang, lalu tekan tombol ini."
    )
    if st.button("Buat ID untuk baris tanpa ID"):
        hasil_id = {}

        def _lengkapi():
            hasil_id["n"] = lengkapi_id_kosong()

        if coba(_lengkapi):
            n = hasil_id.get("n", 0)
            st.session_state.pesan_admin = (
                f"{n} baris diberi ID." if n else "Semua baris sudah memiliki ID."
            )
            st.session_state.kunci_inv += 1
            st.rerun()

    st.subheader("Seluruh isi inventaris")
    st.dataframe(df_inv, hide_index=True)

# =====================================================================
# NOTIFIKASI EMAIL
# =====================================================================
with tab5:
    st.subheader("Notifikasi peminjaman lewat email")
    st.caption(
        "Setiap ada peminjaman baru, email dikirim ke semua alamat penerima. Pengaturan email "
        "(pengirim, Sandi Aplikasi Gmail, dan daftar penerima) ada di Secrets bagian [email]."
    )
    ringkas = ringkasan_email()
    if not getattr(konten, "NOTIF_PEMINJAMAN", True):
        st.warning("Notifikasi dimatikan lewat pengaturan NOTIF_PEMINJAMAN di konten.py.")
    if not ringkas:
        st.warning("Email belum diatur. Lengkapi bagian [email] di Secrets (lihat panduan).")
    else:
        st.markdown(f"**Pengirim:** {ringkas['pengirim']}")
        st.markdown(f"**Penerima ({len(ringkas['penerima'])} alamat):** " + ", ".join(ringkas["penerima"]))
        if st.button("Kirim email percobaan"):
            with st.spinner("Mengirim..."):
                status, info = kirim_email(
                    f"[{konten.NAMA_SITUS}] Email percobaan",
                    "Ini email percobaan dari website. Jika Anda menerimanya, notifikasi peminjaman sudah berfungsi.",
                )
            if status:
                st.success(info)
            else:
                st.error(info)

# =====================================================================
# UNDUH
# =====================================================================
with tab4:
    st.download_button(
        "Unduh laporan kerusakan (CSV)", df_rusak.to_csv(index=False).encode("utf-8-sig"),
        file_name="kerusakan.csv", mime="text/csv",
    )
    st.download_button(
        "Unduh data peminjaman (CSV)", df_pinjam.to_csv(index=False).encode("utf-8-sig"),
        file_name="peminjaman.csv", mime="text/csv",
    )
    st.download_button(
        "Unduh inventaris alat (CSV)", df_inv.to_csv(index=False).encode("utf-8-sig"),
        file_name="inventaris.csv", mime="text/csv",
    )
