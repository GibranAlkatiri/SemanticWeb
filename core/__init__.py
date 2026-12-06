"""Inti aplikasi: muat ontologi, reasoning OWL 2 RL, eksekusi SPARQL. Dipakai semua route.

API publik:
    core.graph   : graf_asli(), graf_inferensi(), get_graph(inferensi), triple_inferensi(),
                   adalah_inferensi(s, p, o), K (Namespace domain)
    core.sparql  : jalankan(nama, inferensi, **bindings), bandingkan(nama, kolom, **bindings),
                   muat(nama), semua_kueri()
    core.helpers : label(term), local_name(term), uri(local), entitas_dari_input(teks, kelas),
                   daftar_individu(kelas), daftar_kelas()
"""
