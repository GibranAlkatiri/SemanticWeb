"""Inti aplikasi (pemilik: Gibran). Anggota lain MEMAKAI modul ini, tidak mengubahnya.

API publik:
    core.graph   : graf_asli(), graf_inferensi(), get_graph(inferensi), triple_inferensi(),
                   adalah_inferensi(s, p, o), K (Namespace domain)
    core.sparql  : jalankan(nama, inferensi, **bindings), bandingkan(nama, kolom, **bindings),
                   muat(nama), semua_kueri()
    core.helpers : label(term), local_name(term), uri(local), entitas_dari_input(teks, kelas),
                   daftar_individu(kelas), daftar_kelas()

Butuh fungsi baru di core? Buka Issue / minta ke ketua, jangan ubah sendiri.
"""
