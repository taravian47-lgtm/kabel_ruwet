"""Halaman Peminjaman Alat: pengambilan, pengembalian, dan riwayat. Alat diambil dari Inventaris."""
from datetime import date

import streamlit as st

import konten
from bantu import (
    SHEET_KERUSAKAN, SHEET_PEMINJAMAN, baca, buat_id, coba, fmt_waktu,
    gabung_alat, hari_ini, hitung_dipinjam, id_dari_label, kirim_notifikasi_peminjaman,
    pastikan_koneksi, pecah_alat, peta_alat, riwayat_boleh_tampil, sekarang, stok_tersedia,
    tambah_baris, tampilkan_tabel, ubah_baris,
)

pastikan_koneksi()


def terlambat(rencana: str) -> bool:
    try:
        return date.fromisoformat(str(rencana)) < hari_ini()
    except ValueError:
        return False


def naikkan(nama_kunci: str) -> None:
    st.session_state[nama_kunci] = st.session_state.get(nama_kunci, 0) + 1


st.title("Peminjaman Alat")

df = baca(SHEET_PEMINJAMAN)
aktif = df[df["Status"] == "Dipinjam"]

peta = peta_alat()                 # semua alat di tab Inventaris
dipinjam = hitung_dipinjam(df)     # unit yang sedang dipinjam per ID alat
# Hanya alat yang ditandai "Bisa Dipinjam = Ya" yang muncul di form pengambilan.
peta_pinjam = {i: a for i, a in peta.items() if a["bisa_dipinjam"]}


def tersedia(id_alat: str) -> int:
    return stok_tersedia(peta[id_alat], dipinjam)


tab_ambil, tab_kembali, tab_riwayat = st.tabs(["Pengambilan", "Pengembalian", "Daftar dan riwayat"])

# =====================================================================
# PENGAMBILAN
# =====================================================================
with tab_ambil:
    ka = st.session_state.setdefault("kunci_ambil", 0)
    pesan = st.session_state.pop("pesan_ambil", None)
    if pesan:
        st.success(pesan)
    peringatan = st.session_state.pop("peringatan_ambil", None)
    if peringatan:
        st.warning(peringatan)
        detail = st.session_state.pop("detail_ambil", "")
        if detail:
            with st.expander("Detail teknis (untuk pengurus)"):
                st.code(detail)

    if not peta:
        st.info("Inventaris alat belum diisi. Admin perlu menambahkan alat di halaman Admin terlebih dahulu.")
    elif not peta_pinjam:
        st.info("Belum ada alat yang bisa dipinjam. Admin dapat mengaturnya di Admin, tab Inventaris.")
    else:
        kiri, kanan = st.columns([3, 2], gap="large")
        with kiri:
            peminjam = st.text_input("Nama peminjam", key=f"pa_nama_{ka}")
            kontak = st.text_input("Nomor HP atau WhatsApp", key=f"pa_kontak_{ka}")
            keperluan = st.text_input("Untuk kegiatan apa?", key=f"pa_perlu_{ka}")
            alat_dipilih = st.multiselect(
                "Alat yang dipinjam", list(peta_pinjam),
                format_func=lambda i: f'{peta[i]["label"]} (tersedia {tersedia(i)} dari {peta[i]["jumlah"]})',
                key=f"pa_alat_{ka}",
            )

            jumlah = {}
            for i in alat_dipilih:
                sedia = tersedia(i)
                if sedia <= 0:
                    st.warning(f'{peta[i]["nama"]} sedang tidak tersedia (semua unit sedang dipinjam).')
                    jumlah[i] = 0
                    continue
                jumlah[i] = int(st.number_input(
                    f'Jumlah: {peta[i]["nama"]}', min_value=1, max_value=sedia, value=1, step=1,
                    key=f"pa_jml_{ka}_{i}",
                ))

            c1, c2 = st.columns(2)
            tgl_ambil = c1.date_input("Tanggal pengambilan", value=hari_ini(), key=f"pa_tgl_{ka}")
            rencana = c2.date_input("Rencana pengembalian", value=hari_ini(), key=f"pa_rencana_{ka}")
            kondisi = st.radio("Kondisi alat saat diambil", konten.KONDISI_AMBIL, horizontal=True, key=f"pa_kond_{ka}")
            catatan = st.text_input("Catatan kondisi (wajib jika ada catatan)", key=f"pa_cat_{ka}")
            petugas = st.text_input("Nama petugas yang menyerahkan", key=f"pa_petugas_{ka}")

            if st.button("Simpan pengambilan", type="primary", key=f"pa_kirim_{ka}"):
                masalah = []
                if not peminjam.strip():
                    masalah.append("Nama peminjam wajib diisi.")
                if not kontak.strip():
                    masalah.append("Nomor HP atau WhatsApp wajib diisi.")
                if not keperluan.strip():
                    masalah.append("Tuliskan untuk kegiatan apa alat dipinjam.")
                if not alat_dipilih:
                    masalah.append("Pilih minimal satu alat.")
                for i in alat_dipilih:
                    if jumlah.get(i, 0) < 1:
                        masalah.append(f'{peta[i]["nama"]} tidak tersedia, hapus dari pilihan.')
                if rencana < tgl_ambil:
                    masalah.append("Rencana pengembalian tidak boleh sebelum tanggal pengambilan.")
                if kondisi != konten.KONDISI_AMBIL[0] and not catatan.strip():
                    masalah.append("Tuliskan catatan kondisi alat.")
                if not petugas.strip():
                    masalah.append("Nama petugas yang menyerahkan wajib diisi.")

                if masalah:
                    for m in masalah:
                        st.error(m)
                else:
                    id_pinjam = buat_id("PJM")
                    data = {
                        "ID": id_pinjam,
                        "Waktu Ambil": f"{tgl_ambil:%Y-%m-%d} {sekarang():%H:%M}",
                        "Peminjam": peminjam.strip()[:100],
                        "Kontak": kontak.strip()[:30],
                        "Keperluan": keperluan.strip()[:200],
                        "Alat": gabung_alat({peta[i]["label"]: jumlah[i] for i in alat_dipilih}),
                        "Rencana Kembali": rencana.isoformat(),
                        "Kondisi Ambil": kondisi,
                        "Catatan Ambil": catatan.strip()[:300],
                        "Petugas Serah": petugas.strip()[:100],
                        "Status": "Dipinjam",
                    }
                    if coba(tambah_baris, SHEET_PEMINJAMAN, data):
                        st.session_state.pesan_ambil = f"Pengambilan tercatat dengan nomor {id_pinjam}."
                        if getattr(konten, "NOTIF_PEMINJAMAN", True):
                            with st.spinner("Mengirim notifikasi ke admin..."):
                                status_email, info_email = kirim_notifikasi_peminjaman(data)
                            if status_email is False:
                                st.session_state.peringatan_ambil = (
                                    "Peminjaman sudah tercatat, tetapi email notifikasi ke admin belum terkirim. "
                                    "Mohon kabari admin secara langsung."
                                )
                                st.session_state.detail_ambil = info_email
                        naikkan("kunci_ambil")
                        st.rerun()

        with kanan:
            st.subheader("Sedang dipinjam")
            if riwayat_boleh_tampil():
                tampilkan_tabel(aktif, ["Peminjam", "Alat", "Rencana Kembali"])
            else:
                st.caption("Daftar peminjaman hanya dapat dilihat oleh admin.")

# =====================================================================
# PENGEMBALIAN
# =====================================================================
with tab_kembali:
    kb = st.session_state.setdefault("kunci_kembali", 0)
    pesan = st.session_state.pop("pesan_kembali", None)
    if pesan:
        st.success(pesan)

    kiri, _ = st.columns([3, 2], gap="large")
    with kiri:
        if aktif.empty:
            st.info("Tidak ada alat yang sedang dipinjam.")
        else:
            label = {
                r["ID"]: f'{r["Peminjam"]}: {r["Alat"]} (diambil {r["Waktu Ambil"][:10]})'
                for _, r in aktif.iterrows()
            }
            pilih = st.selectbox(
                "Pilih peminjaman yang dikembalikan", list(label), format_func=label.get,
                index=None, placeholder="Pilih peminjam", key=f"pk_pilih_{kb}",
            )
            if pilih:
                baris = aktif[aktif["ID"] == pilih].iloc[0]
                st.markdown(
                    f"**Keperluan:** {baris['Keperluan']}  \n"
                    f"**Rencana kembali:** {baris['Rencana Kembali']}"
                    + ("  \n:red[Sudah melewati tanggal rencana kembali]" if terlambat(baris["Rencana Kembali"]) else "")
                )
                kondisi = st.radio(
                    "Kondisi alat saat kembali", konten.KONDISI_KEMBALI,
                    horizontal=True, key=f"pk_kond_{kb}",
                )
                bermasalah = []
                if kondisi != konten.KONDISI_KEMBALI[0]:
                    bermasalah = st.multiselect(
                        "Alat mana yang bermasalah?", pecah_alat(baris["Alat"]), key=f"pk_masalah_{kb}",
                    )
                catatan = st.text_area("Catatan pengembalian", key=f"pk_cat_{kb}")
                petugas = st.text_input("Nama petugas yang menerima", key=f"pk_petugas_{kb}")

                if st.button("Simpan pengembalian", type="primary", key=f"pk_kirim_{kb}"):
                    masalah = []
                    if not petugas.strip():
                        masalah.append("Nama petugas yang menerima wajib diisi.")
                    if kondisi != konten.KONDISI_KEMBALI[0]:
                        if not bermasalah:
                            masalah.append("Pilih alat yang bermasalah.")
                        if not catatan.strip():
                            masalah.append("Tuliskan catatan masalahnya.")

                    if masalah:
                        for m in masalah:
                            st.error(m)
                    else:
                        perubahan = {
                            "Status": "Dikembalikan",
                            "Waktu Kembali": fmt_waktu(sekarang()),
                            "Kondisi Kembali": kondisi,
                            "Alat Bermasalah": "; ".join(bermasalah),
                            "Catatan Kembali": catatan.strip()[:500],
                            "Petugas Terima": petugas.strip()[:100],
                        }
                        if coba(ubah_baris, SHEET_PEMINJAMAN, pilih, perubahan):
                            # Alat bermasalah otomatis masuk ke daftar laporan kerusakan.
                            for alat in bermasalah:
                                info = peta.get(id_dari_label(alat), {})
                                coba(tambah_baris, SHEET_KERUSAKAN, {
                                    "ID": buat_id("KRS"),
                                    "Waktu Lapor": fmt_waktu(sekarang()),
                                    "Pelapor": petugas.strip()[:100],
                                    "Bidang": info.get("bidang", "Lainnya"),
                                    "Alat": alat,
                                    "Lokasi": info.get("lokasi") or "Dikembalikan peminjam",
                                    "Kondisi": "Perlu dicek",
                                    "Urgensi": konten.URGENSI[1],
                                    "Deskripsi": f"Dilaporkan saat pengembalian oleh {baris['Peminjam']}. {catatan.strip()}"[:1000],
                                    "Link Foto": "",
                                    "Sumber": "Pengembalian",
                                    "Status": konten.STATUS_KERUSAKAN[0],
                                    "Catatan Admin": "",
                                })
                            st.session_state.pesan_kembali = "Pengembalian tercatat. Terima kasih."
                            naikkan("kunci_kembali")
                            st.rerun()

# =====================================================================
# DAFTAR DAN RIWAYAT
# =====================================================================
with tab_riwayat:
    if not riwayat_boleh_tampil():
        st.info("Daftar peminjaman hanya dapat dilihat oleh admin.")
    else:
        tabel_aktif = aktif.copy()
        tabel_aktif["Terlambat"] = tabel_aktif["Rencana Kembali"].map(lambda t: "Ya" if terlambat(t) else "")
        m1, m2, m3 = st.columns(3)
        m1.metric("Sedang dipinjam", len(tabel_aktif))
        m2.metric("Terlambat", int((tabel_aktif["Terlambat"] == "Ya").sum()))
        m3.metric("Total tercatat", len(df))

        st.subheader("Sedang dipinjam")
        tampilkan_tabel(
            tabel_aktif, ["Waktu Ambil", "Peminjam", "Alat", "Keperluan", "Rencana Kembali", "Terlambat"]
        )
        st.subheader("Riwayat terbaru")
        tampilkan_tabel(
            df,
            ["Waktu Ambil", "Peminjam", "Alat", "Status", "Waktu Kembali", "Kondisi Kembali"],
            konten.JUMLAH_BARIS_RIWAYAT,
        )
