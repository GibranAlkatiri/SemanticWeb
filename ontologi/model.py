"""Sumber tunggal ontologi Kuliner Manado (pemilik: Gibran - Ontology engineer).

File OWL di data/ DIBANGKITKAN dari sini oleh ontologi/bangun.py.
Jangan edit data/kuliner_manado.owl dengan tangan; ubah file ini lalu jalankan:

    python ontologi/bangun.py

Konvensi:
- Nama lokal individu/kelas: CamelCase tanpa spasi (contoh: IkanBakarDabuDabu).
- Individu hanya diberi kelas PALING SPESIFIK; kelas induk didapat lewat reasoning
  (rdfs:subClassOf). Properti invers (digunakanDalam, diterapkanPada,
  memilikiKulinerKhas) TIDAK ditulis eksplisit; semuanya hasil inferensi.
"""

# ---------------------------------------------------------------------------
# KELAS: (nama, superkelas atau None, label, komentar)
# Hierarki terdalam: ItemKuliner > Bahan > BahanNabati > Sayuran (3 tingkat)
# ---------------------------------------------------------------------------
KELAS = [
    ("ItemKuliner", None, "Item Kuliner",
     "Segala sesuatu yang dapat tersusun dari bahan: resep maupun bahan olahan."),
    ("Resep", "ItemKuliner", "Resep",
     "Hidangan khas Manado yang siap disajikan."),
    ("MakananUtama", "Resep", "Makanan Utama",
     "Hidangan berat yang biasa disantap sebagai menu utama."),
    ("Kudapan", "Resep", "Kudapan",
     "Makanan ringan atau kue tradisional."),
    ("Minuman", "Resep", "Minuman",
     "Minuman tradisional khas Manado."),
    ("Bahan", "ItemKuliner", "Bahan",
     "Bahan yang digunakan untuk membuat resep."),
    ("BahanNabati", "Bahan", "Bahan Nabati",
     "Bahan yang berasal dari tumbuhan."),
    ("Sayuran", "BahanNabati", "Sayuran",
     "Sayuran daun, buah, atau umbi."),
    ("Rempah", "BahanNabati", "Rempah",
     "Rempah dan bumbu segar pemberi rasa dan aroma."),
    ("BahanPokok", "BahanNabati", "Bahan Pokok",
     "Sumber karbohidrat atau bahan dasar (beras, jagung, tepung, dll.)."),
    ("BahanHewani", "Bahan", "Bahan Hewani",
     "Bahan yang berasal dari hewan."),
    ("Ikan", "BahanHewani", "Ikan",
     "Ikan laut yang umum dipakai dalam masakan Manado."),
    ("Unggas", "BahanHewani", "Unggas",
     "Daging unggas."),
    ("BahanOlahan", "Bahan", "Bahan Olahan",
     "Bahan setengah jadi (sambal, bumbu dasar, ikan asap) yang tersusun dari bahan lain."),
    ("TeknikMasak", None, "Teknik Masak",
     "Cara utama mengolah sebuah resep."),
    ("Daerah", None, "Daerah",
     "Daerah asal kuliner di Sulawesi Utara."),
    ("Kota", "Daerah", "Kota", "Daerah berstatus kota."),
    ("Kabupaten", "Daerah", "Kabupaten", "Daerah berstatus kabupaten."),
]

# ---------------------------------------------------------------------------
# OBJECT PROPERTY: (nama, domain, range, karakteristik, inverseOf, label, komentar)
# karakteristik: subset dari {"Transitive", "Symmetric", "Functional"}
# ---------------------------------------------------------------------------
OBJECT_PROPS = [
    ("mengandung", "ItemKuliner", "Bahan", {"Transitive"}, None,
     "mengandung",
     "Item kuliner tersusun dari bahan. TRANSITIF: jika A mengandung B dan B "
     "mengandung C, maka A mengandung C."),
    ("digunakanDalam", "Bahan", "ItemKuliner", set(), "mengandung",
     "digunakan dalam", "Invers dari mengandung."),
    ("dimasakDengan", "Resep", "TeknikMasak", set(), None,
     "dimasak dengan", "Teknik masak utama sebuah resep."),
    ("diterapkanPada", "TeknikMasak", "Resep", set(), "dimasakDengan",
     "diterapkan pada", "Invers dari dimasakDengan."),
    ("berasalDari", "Resep", "Daerah", set(), None,
     "berasal dari", "Daerah asal sebuah resep."),
    ("memilikiKulinerKhas", "Daerah", "Resep", set(), "berasalDari",
     "memiliki kuliner khas", "Invers dari berasalDari."),
    ("cocokDisajikanDengan", "ItemKuliner", "ItemKuliner", {"Symmetric"}, None,
     "cocok disajikan dengan", "Pasangan sajian yang lazim (SIMETRIS)."),
    ("dapatDigantiDengan", "Bahan", "Bahan", {"Symmetric"}, None,
     "dapat diganti dengan", "Bahan pengganti yang setara (SIMETRIS)."),
]

# ---------------------------------------------------------------------------
# DATATYPE PROPERTY: (nama, domain, range xsd, label, komentar)
# domain "Thing" = owl:Thing
# ---------------------------------------------------------------------------
DATA_PROPS = [
    ("nama", "Thing", "string", "nama", "Nama tampilan entitas (wajib untuk semua individu)."),
    ("deskripsi", "Resep", "string", "deskripsi", "Keterangan singkat sebuah resep."),
    ("waktuMasakMenit", "Resep", "integer", "waktu masak (menit)", "Perkiraan lama memasak dalam menit."),
    ("tingkatPedas", "Resep", "integer", "tingkat pedas", "Skala 0 (tidak pedas) sampai 5 (sangat pedas)."),
    ("hargaPerkiraan", "Resep", "integer", "harga perkiraan (Rp)", "Perkiraan harga per porsi dalam rupiah."),
]

# ---------------------------------------------------------------------------
# INDIVIDU
# ---------------------------------------------------------------------------
DAERAH = [  # (id, kelas, nama)
    ("KotaManado", "Kota", "Kota Manado"),
    ("KotaBitung", "Kota", "Kota Bitung"),
    ("KabupatenMinahasa", "Kabupaten", "Kabupaten Minahasa"),
]

TEKNIK = [  # (id, nama)
    ("Direbus", "Direbus"),
    ("Dibakar", "Dibakar"),
    ("Digoreng", "Digoreng"),
    ("Ditumis", "Ditumis"),
    ("Dikukus", "Dikukus"),
    ("Dipanggang", "Dipanggang"),
    ("DimasakDalamBambu", "Dimasak dalam bambu"),
]

BAHAN = [  # (id, kelas, nama, [mengandung...])
    # Sayuran
    ("Kangkung", "Sayuran", "Kangkung", []),
    ("Bayam", "Sayuran", "Bayam", []),
    ("DaunGedi", "Sayuran", "Daun gedi", []),
    ("LabuKuning", "Sayuran", "Labu kuning", []),
    ("Tomat", "Sayuran", "Tomat", []),
    # Rempah
    ("CabaiRawit", "Rempah", "Cabai rawit", []),
    ("BawangMerah", "Rempah", "Bawang merah", []),
    ("BawangPutih", "Rempah", "Bawang putih", []),
    ("Jahe", "Rempah", "Jahe", []),
    ("Kunyit", "Rempah", "Kunyit", []),
    ("Serai", "Rempah", "Serai", []),
    ("DaunJeruk", "Rempah", "Daun jeruk", []),
    ("Kemangi", "Rempah", "Kemangi", []),
    ("Pala", "Rempah", "Pala", []),
    ("Cengkih", "Rempah", "Cengkih", []),
    ("LemonCui", "Rempah", "Lemon cui", []),
    # Bahan pokok
    ("Beras", "BahanPokok", "Beras", []),
    ("Jagung", "BahanPokok", "Jagung", []),
    ("KetanPutih", "BahanPokok", "Ketan putih", []),
    ("TepungTerigu", "BahanPokok", "Tepung terigu", []),
    ("MieKuning", "BahanPokok", "Mie kuning", []),
    ("PisangGoroho", "BahanPokok", "Pisang goroho", []),
    ("KacangMerah", "BahanPokok", "Kacang merah", []),
    ("Kelapa", "BahanPokok", "Kelapa", []),
    ("GulaAren", "BahanPokok", "Gula aren", []),
    # Hewani
    ("IkanCakalang", "Ikan", "Ikan cakalang", []),
    ("IkanRoa", "Ikan", "Ikan roa", []),
    ("IkanTuna", "Ikan", "Ikan tuna", []),
    ("IkanKakap", "Ikan", "Ikan kakap", []),
    ("Ayam", "Unggas", "Ayam", []),
    ("Susu", "BahanHewani", "Susu", []),
    # Bahan olahan (sumber rantai transitif)
    ("CakalangFufu", "BahanOlahan", "Cakalang fufu", ["IkanCakalang"]),
    ("Santan", "BahanOlahan", "Santan", ["Kelapa"]),
    ("SambalRoa", "BahanOlahan", "Sambal roa", ["IkanRoa", "CabaiRawit", "BawangMerah", "BawangPutih"]),
    ("DabuDabu", "BahanOlahan", "Dabu-dabu", ["CabaiRawit", "Tomat", "BawangMerah", "LemonCui"]),
    ("BumbuRica", "BahanOlahan", "Bumbu rica", ["CabaiRawit", "BawangMerah", "BawangPutih", "Jahe"]),
    ("BumbuWoku", "BahanOlahan", "Bumbu woku", ["Kunyit", "Jahe", "Serai", "DaunJeruk", "Kemangi", "CabaiRawit", "Tomat"]),
]

# (id, kelas, nama, deskripsi, waktuMasakMenit, tingkatPedas, hargaPerkiraan,
#  [mengandung...], teknik, daerah)
RESEP = [
    ("Tinutuan", "MakananUtama", "Tinutuan (Bubur Manado)",
     "Bubur beras dengan labu kuning, jagung, dan sayuran hijau.", 60, 0, 20000,
     ["Beras", "LabuKuning", "Jagung", "Kangkung", "Bayam", "DaunGedi", "Kemangi"], "Direbus", "KotaManado"),
    ("IkanBakarDabuDabu", "MakananUtama", "Ikan bakar dabu-dabu",
     "Ikan kakap bakar disiram sambal dabu-dabu segar.", 40, 3, 45000,
     ["IkanKakap", "DabuDabu"], "Dibakar", "KotaBitung"),
    ("AyamWokuBelanga", "MakananUtama", "Ayam woku belanga",
     "Ayam dimasak dengan bumbu woku kuning yang harum daun-daunan.", 50, 3, 40000,
     ["Ayam", "BumbuWoku"], "Ditumis", "KabupatenMinahasa"),
    ("CakalangRicaRica", "MakananUtama", "Cakalang rica-rica",
     "Cakalang fufu suwir ditumis bumbu rica yang pedas.", 30, 4, 35000,
     ["CakalangFufu", "BumbuRica"], "Ditumis", "KotaBitung"),
    ("MieCakalang", "MakananUtama", "Mie cakalang",
     "Mie kuah dengan suwiran cakalang fufu.", 25, 1, 25000,
     ["MieKuning", "CakalangFufu", "BawangPutih"], "Direbus", "KotaManado"),
    ("NasiKuningManado", "MakananUtama", "Nasi kuning Manado",
     "Nasi kuning santan dengan suwiran cakalang fufu.", 45, 2, 25000,
     ["Beras", "Santan", "Kunyit", "CakalangFufu"], "Dikukus", "KotaManado"),
    ("Brenebon", "MakananUtama", "Brenebon",
     "Sup kacang merah berbumbu pala dan cengkih.", 90, 0, 30000,
     ["KacangMerah", "BawangMerah", "Pala", "Cengkih", "Tomat"], "Direbus", "KabupatenMinahasa"),
    ("IkanKuahAsam", "MakananUtama", "Ikan kuah asam",
     "Ikan tuna berkuah bening asam segar.", 35, 2, 35000,
     ["IkanTuna", "Tomat", "Kemangi", "Serai", "CabaiRawit"], "Direbus", "KotaBitung"),
    ("Panada", "Kudapan", "Panada",
     "Roti goreng berisi ikan cakalang berbumbu rica.", 60, 2, 5000,
     ["TepungTerigu", "IkanCakalang", "BumbuRica"], "Digoreng", "KotaManado"),
    ("Lalampa", "Kudapan", "Lalampa",
     "Ketan berisi cakalang dibungkus daun pisang lalu dibakar.", 70, 1, 5000,
     ["KetanPutih", "Santan", "CakalangFufu"], "Dibakar", "KabupatenMinahasa"),
    ("Klappertaart", "Kudapan", "Klappertaart",
     "Kue kelapa muda panggang peninggalan pengaruh Belanda.", 60, 0, 25000,
     ["Kelapa", "TepungTerigu", "Susu"], "Dipanggang", "KotaManado"),
    ("NasiJaha", "Kudapan", "Nasi jaha",
     "Ketan santan berbumbu jahe yang dimasak dalam bambu.", 120, 0, 15000,
     ["KetanPutih", "Santan", "Jahe"], "DimasakDalamBambu", "KabupatenMinahasa"),
    ("PisangGorohoGoreng", "Kudapan", "Pisang goroho goreng",
     "Pisang goroho iris tipis yang digoreng renyah.", 20, 0, 10000,
     ["PisangGoroho"], "Digoreng", "KotaManado"),
    ("Saraba", "Minuman", "Saraba",
     "Minuman hangat jahe, gula aren, dan santan.", 20, 1, 10000,
     ["Jahe", "GulaAren", "Santan"], "Direbus", "KotaManado"),
    ("EsBrenebon", "Minuman", "Es brenebon",
     "Es kacang merah dengan santan dan gula aren.", 90, 0, 15000,
     ["KacangMerah", "Santan", "GulaAren"], "Direbus", "KotaManado"),
]

# Pasangan simetris (cukup ditulis satu arah; arah sebaliknya hasil inferensi)
COCOK_DISAJIKAN = [
    ("Tinutuan", "SambalRoa"),
    ("PisangGorohoGoreng", "SambalRoa"),
    ("Saraba", "Panada"),
    ("EsBrenebon", "Klappertaart"),
]
DAPAT_DIGANTI = [
    ("IkanCakalang", "IkanTuna"),
    ("IkanKakap", "IkanTuna"),
]

# Tautan Linked Data (owl:sameAs ke Wikidata) - diisi pada fitur pilihan Gibran.
# Format: {"Tinutuan": "http://www.wikidata.org/entity/Q..."}
# Hanya isi QID yang sudah DIVERIFIKASI manual di wikidata.org.
SAME_AS = {}
