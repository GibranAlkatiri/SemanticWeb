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
    ("HidanganPendamping", "Resep", "Hidangan Pendamping",
     "Sayur atau tumisan pendamping nasi dan lauk utama."),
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
    ("KotaTomohon", "Kota", "Kota Tomohon"),
    ("KotaKotamobagu", "Kota", "Kota Kotamobagu"),
]

TEKNIK = [  # (id, nama)
    ("Direbus", "Direbus"),
    ("Dibakar", "Dibakar"),
    ("Digoreng", "Digoreng"),
    ("Ditumis", "Ditumis"),
    ("Dikukus", "Dikukus"),
    ("Dipanggang", "Dipanggang"),
    ("DimasakDalamBambu", "Dimasak dalam bambu"),
    ("Diseduh", "Diseduh"),
    ("DisajikanMentah", "Disajikan mentah"),
]

BAHAN = [  # (id, kelas, nama, [mengandung...])
    # Sayuran
    ("Kangkung", "Sayuran", "Kangkung", []),
    ("Bayam", "Sayuran", "Bayam", []),
    ("DaunGedi", "Sayuran", "Daun gedi", []),
    ("LabuKuning", "Sayuran", "Labu kuning", []),
    ("Tomat", "Sayuran", "Tomat", []),
    ("BungaPepaya", "Sayuran", "Bunga pepaya", []),
    ("PepayaMuda", "Sayuran", "Pepaya muda", []),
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
    ("Kopi", "BahanPokok", "Kopi bubuk", []),
    # Hewani
    ("IkanCakalang", "Ikan", "Ikan cakalang", []),
    ("IkanRoa", "Ikan", "Ikan roa", []),
    ("IkanTuna", "Ikan", "Ikan tuna", []),
    ("IkanKakap", "Ikan", "Ikan kakap", []),
    ("Ayam", "Unggas", "Ayam", []),
    ("Susu", "BahanHewani", "Susu", []),
    # Bahan olahan (sumber rantai transitif)
    ("CakalangFufu", "BahanOlahan", "Cakalang fufu", ["IkanCakalang"]),
    ("IkanRoaAsap", "BahanOlahan", "Ikan roa asap", ["IkanRoa"]),
    ("Santan", "BahanOlahan", "Santan", ["Kelapa"]),
    ("SambalRoa", "BahanOlahan", "Sambal roa", ["IkanRoaAsap", "CabaiRawit", "BawangMerah", "BawangPutih"]),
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
    # --- tambahan v1 (30 Nov) ---
    ("AyamRicaRica", "MakananUtama", "Ayam rica-rica",
     "Ayam dimasak dengan bumbu rica yang sangat pedas.", 45, 5, 40000,
     ["Ayam", "BumbuRica", "DaunJeruk", "Serai"], "Ditumis", "KabupatenMinahasa"),
    ("AyamTuturuga", "MakananUtama", "Ayam tuturuga",
     "Ayam berkuah santan kuning berbumbu kunyit dan serai.", 60, 2, 40000,
     ["Ayam", "Santan", "Kunyit", "Serai", "DaunJeruk", "CabaiRawit", "BawangMerah"], "Direbus", "KotaManado"),
    ("TumisBungaPepaya", "HidanganPendamping", "Tumis bunga pepaya",
     "Bunga pepaya ditumis bersama ikan roa asap dan cabai.", 20, 2, 15000,
     ["BungaPepaya", "IkanRoaAsap", "BawangMerah", "BawangPutih", "CabaiRawit", "Serai", "DaunJeruk"],
     "Ditumis", "KotaTomohon"),
    ("TumisKangkung", "HidanganPendamping", "Tumis kangkung",
     "Kangkung ditumis cepat dengan bawang, tomat, dan cabai.", 15, 1, 12000,
     ["Kangkung", "BawangMerah", "BawangPutih", "Tomat", "CabaiRawit"], "Ditumis", "KotaManado"),
    ("Gohu", "Kudapan", "Gohu",
     "Asinan pepaya muda dengan kuah jahe, cabai, dan gula.", 15, 3, 10000,
     ["PepayaMuda", "Jahe", "CabaiRawit", "GulaAren"], "DisajikanMentah", "KotaManado"),
    ("Biapong", "Kudapan", "Biapong",
     "Bakpao khas Sulawesi Utara berisi ayam berbumbu.", 120, 0, 8000,
     ["TepungTerigu", "Ayam", "BawangPutih", "BawangMerah"], "Dikukus", "KotaTomohon"),
    # --- perbaikan kualitas data Q4 (5 Des, Issue #5): SambalRoa dipakai resep ---
    ("NasiGorengRoa", "MakananUtama", "Nasi goreng roa",
     "Nasi goreng khas Manado berbumbu sambal roa dari ikan roa asap.", 20, 2, 25000,
     ["Beras", "SambalRoa", "BawangMerah", "BawangPutih"], "Digoreng", "KotaManado"),
    ("KopiKotamobagu", "Minuman", "Kopi Kotamobagu",
     "Kopi tubruk dari dataran tinggi Bolaang Mongondow dengan gula aren.", 10, 0, 10000,
     ["Kopi", "GulaAren"], "Diseduh", "KotaKotamobagu"),
]

# Pasangan simetris (cukup ditulis satu arah; arah sebaliknya hasil inferensi)
COCOK_DISAJIKAN = [
    ("Tinutuan", "SambalRoa"),
    ("PisangGorohoGoreng", "SambalRoa"),
    ("Saraba", "Panada"),
    ("EsBrenebon", "Klappertaart"),
    ("KopiKotamobagu", "Biapong"),
    ("TumisBungaPepaya", "IkanBakarDabuDabu"),
]
DAPAT_DIGANTI = [
    ("IkanCakalang", "IkanTuna"),
    ("IkanKakap", "IkanTuna"),
    ("Kangkung", "Bayam"),
]

# Tautan Linked Data (fitur pilihan Gibran): rdfs:seeAlso ke item Wikidata.
#
# Kenapa rdfs:seeAlso, bukan owl:sameAs: dalam OWL 2 RL, owl:sameAs memicu aturan
# eq-rep sehingga SEMUA fakta individu disalin ke IRI Wikidata. Hasilnya IRI Wikidata
# ikut terhitung sebagai Resep/Bahan dan hasil kueri dengan reasoning menjadi ganda
# (diuji 30 Nov: 15 resep menjadi 16). rdfs:seeAlso tidak punya efek reasoning.
#
# Setiap QID diverifikasi 30 Nov 2026 lewat API Wikidata (label + deskripsi).
# Individu tanpa padanan yang tepat sengaja tidak diberi tautan (mis. NasiJaha:
# item Wikidata "nasi jaha" adalah versi Maluku dengan kacang tolo).
_WD = "http://www.wikidata.org/entity/"
SEE_ALSO = {iid: _WD + qid for iid, qid in {
    # Resep
    "Tinutuan": "Q7808550",            # tinutuan porridge
    "Klappertaart": "Q3391647",        # klappertaart, kue khas Manado
    "Panada": "Q74462045",             # Panada, Indonesian dish
    "Lalampa": "Q58090341",            # lalampa, lemper dari Sulawesi bagian utara
    "Brenebon": "Q12477251",           # Brenebon, Indonesian traditional soup
    "MieCakalang": "Q45790414",        # Mie cakalang
    "NasiKuningManado": "Q3269818",    # nasi kuning (umum)
    "AyamTuturuga": "Q131118490",      # Chicken tuturuga, traditional food from Manado
    "Gohu": "Q56231610",               # Gohu, asinan khas Indonesia timur
    "Biapong": "Q56231429",            # biapong, bakpao khas Sulawesi Utara
    # Bahan olahan
    "CakalangFufu": "Q5018040",        # Cakalang fufu
    "DabuDabu": "Q16151258",           # dabu-dabu
    "BumbuWoku": "Q16151432",          # woku
    "BumbuRica": "Q12508588",          # rica-rica
    "Santan": "Q841779",               # coconut milk
    # Bahan
    "Kangkung": "Q272754",             # water spinach
    "Bayam": "Q156344",                # Amaranthus
    "DaunGedi": "Q749221",             # Abelmoschus manihot
    "LabuKuning": "Q165308",           # pumpkin
    "Tomat": "Q20638126",              # tomato (fruit used as a vegetable)
    "PepayaMuda": "Q34887",            # Carica papaya
    "CabaiRawit": "Q432426",           # bird's eye chili
    "BawangMerah": "Q67206407",        # shallot (edible bulb)
    "BawangPutih": "Q21546392",        # garlic (culinary ingredient)
    "Jahe": "Q15046077",               # ginger (culinary ingredient)
    "Kunyit": "Q20730193",             # turmeric (spice)
    "Serai": "Q33913",                 # Cymbopogon citratus
    "DaunJeruk": "Q67202802",          # kaffir lime leaf
    "Kemangi": "Q15347492",            # Ocimum x africanum (lemon basil)
    "Pala": "Q83165",                  # nutmeg
    "Cengkih": "Q26736",               # clove
    "LemonCui": "Q849387",             # calamansi
    "Beras": "Q5090",                  # rice (food)
    "Jagung": "Q11575",                # maize
    "KetanPutih": "Q115443",           # glutinous rice
    "TepungTerigu": "Q2249305",        # wheat flour
    "KacangMerah": "Q18175531",        # kidney bean
    "Kelapa": "Q3342808",              # coconut (fruit)
    "GulaAren": "Q1549017",            # palm sugar
    "IkanCakalang": "Q633957",         # skipjack tuna
    "IkanRoa": "Q978615",              # Hemiramphus (julung-julung)
    "IkanTuna": "Q2346039",            # Thunnus
    "IkanKakap": "Q139141",            # Lutjanus
    "Ayam": "Q864693",                 # chicken as food
    "Susu": "Q8495",                   # milk
    # Teknik masak
    "Direbus": "Q20074315",            # boiling (cooking technique)
    "Dibakar": "Q264619",              # grilling
    "Digoreng": "Q300472",             # frying
    "Ditumis": "Q8980672",             # stir frying
    "Dikukus": "Q1415859",             # steaming
    "Dipanggang": "Q720398",           # baking
    # Daerah
    "KotaManado": "Q15847",
    "KotaBitung": "Q15845",
    "KabupatenMinahasa": "Q15836",
    "KotaTomohon": "Q15848",
    "KotaKotamobagu": "Q15846",
}.items()}
