"""Sumber tunggal ontologi Perpustakaan (pemilik: Gibran - Ontology engineer).

File OWL di data/ DIBANGKITKAN dari sini oleh ontologi/bangun.py.
Jangan edit data/perpustakaan.owl dengan tangan; ubah file ini lalu jalankan:

    python ontologi/bangun.py

Konvensi:
- Nama lokal individu/kelas: CamelCase tanpa spasi (contoh: LaskarPelangi).
- Individu hanya diberi kelas PALING SPESIFIK; kelas induk didapat lewat reasoning
  (rdfs:subClassOf).
- Hanya satu arah relasi yang ditulis. Arah invers (menulis, menerbitkan,
  dilanjutkanOleh, melakukanPeminjaman, dipinjamOleh), rantai seri yang transitif,
  pasangan simetris, dan pernahMeminjam (rantai properti) semuanya hasil inferensi.

Sumber data:
- Judul, penulis, tahun terbit pertama, dan urutan seri mengacu pada Wikidata
  (QID di SEE_ALSO). Penerbit adalah penerbit edisi yang menjadi koleksi; jumlah
  halaman dan jumlah eksemplar adalah data katalog contoh (perkiraan).
- Anggota dan peminjaman adalah data FIKTIF untuk keperluan demo.
"""

VERSI = "1.1"

# ---------------------------------------------------------------------------
# KELAS: (nama, superkelas atau None, label, komentar)
# Hierarki terdalam 2 tingkat: Buku > BukuFiksi > Novel, Orang > Anggota > AnggotaDosen
# ---------------------------------------------------------------------------
KELAS = [
    ("Buku", None, "Buku",
     "Judul buku yang menjadi koleksi perpustakaan."),
    ("BukuFiksi", "Buku", "Buku Fiksi",
     "Karya rekaan: novel, cerpen, dan sejenisnya."),
    ("Novel", "BukuFiksi", "Novel",
     "Prosa fiksi panjang."),
    ("KumpulanCerpen", "BukuFiksi", "Kumpulan Cerpen",
     "Buku berisi beberapa cerita pendek."),
    ("BukuNonFiksi", "Buku", "Buku Nonfiksi",
     "Buku berbasis fakta dan ilmu pengetahuan."),
    ("BukuTeks", "BukuNonFiksi", "Buku Teks",
     "Buku ajar untuk perkuliahan."),
    ("BukuReferensi", "BukuNonFiksi", "Buku Referensi",
     "Kamus, ensiklopedia, dan buku rujukan lain yang dibaca sebagian."),
    ("Orang", None, "Orang",
     "Orang yang terlibat dalam perpustakaan, sebagai penulis maupun anggota."),
    ("Penulis", "Orang", "Penulis",
     "Pengarang atau penyusun buku."),
    ("Anggota", "Orang", "Anggota",
     "Orang yang terdaftar dan berhak meminjam buku."),
    ("AnggotaMahasiswa", "Anggota", "Anggota Mahasiswa",
     "Anggota berstatus mahasiswa (masa pinjam 14 hari)."),
    ("AnggotaDosen", "Anggota", "Anggota Dosen",
     "Anggota berstatus dosen (masa pinjam 30 hari)."),
    ("Penerbit", None, "Penerbit",
     "Perusahaan atau lembaga yang menerbitkan buku."),
    ("Peminjaman", None, "Peminjaman",
     "Satu transaksi peminjaman: siapa meminjam buku apa, kapan, dan kapan kembali."),
]

# ---------------------------------------------------------------------------
# OBJECT PROPERTY: (nama, domain, range, karakteristik, inverseOf, label, komentar)
# karakteristik: subset dari {"Transitive", "Symmetric", "Functional"}
# ---------------------------------------------------------------------------
OBJECT_PROPS = [
    ("ditulisOleh", "Buku", "Penulis", set(), None,
     "ditulis oleh", "Penulis sebuah buku."),
    ("menulis", "Penulis", "Buku", set(), "ditulisOleh",
     "menulis", "Invers dari ditulisOleh."),
    ("diterbitkanOleh", "Buku", "Penerbit", set(), None,
     "diterbitkan oleh", "Penerbit edisi buku yang dikoleksi."),
    ("menerbitkan", "Penerbit", "Buku", set(), "diterbitkanOleh",
     "menerbitkan", "Invers dari diterbitkanOleh."),
    ("lanjutanDari", "Buku", "Buku", {"Transitive"}, None,
     "lanjutan dari",
     "Buku ini adalah sekuel dari buku lain dalam satu seri. TRANSITIF: jika C lanjutan "
     "dari B dan B lanjutan dari A, maka C lanjutan dari A."),
    ("dilanjutkanOleh", "Buku", "Buku", set(), "lanjutanDari",
     "dilanjutkan oleh", "Invers dari lanjutanDari (ikut transitif lewat reasoning)."),
    ("berkaitanDengan", "Buku", "Buku", {"Symmetric"}, None,
     "berkaitan dengan", "Buku bertopik serupa yang layak dibaca bersama (SIMETRIS)."),
    ("peminjam", "Peminjaman", "Anggota", set(), None,
     "peminjam", "Anggota yang melakukan peminjaman."),
    ("melakukanPeminjaman", "Anggota", "Peminjaman", set(), "peminjam",
     "melakukan peminjaman", "Invers dari peminjam."),
    ("bukuDipinjam", "Peminjaman", "Buku", set(), None,
     "buku dipinjam", "Buku yang dipinjam dalam satu transaksi peminjaman."),
    ("pernahMeminjam", "Anggota", "Buku", set(), None,
     "pernah meminjam",
     "Anggota pernah meminjam buku. RANTAI PROPERTI: melakukanPeminjaman lalu bukuDipinjam."),
    ("dipinjamOleh", "Buku", "Anggota", set(), "pernahMeminjam",
     "dipinjam oleh", "Invers dari pernahMeminjam."),
]

# owl:propertyChainAxiom (aturan OWL 2 RL prp-spo2):
# Anggota melakukanPeminjaman P, P bukuDipinjam B  =>  Anggota pernahMeminjam B
RANTAI_PROPERTI = {
    "pernahMeminjam": ["melakukanPeminjaman", "bukuDipinjam"],
}

# ---------------------------------------------------------------------------
# DATATYPE PROPERTY: (nama, domain, range xsd, label, komentar)
# domain "Thing" = owl:Thing. Tanggal memakai xsd:dateTime (xsd:date tidak ada di OWL 2).
# ---------------------------------------------------------------------------
DATA_PROPS = [
    ("nama", "Thing", "string", "nama", "Nama tampilan entitas (wajib untuk semua individu)."),
    ("deskripsi", "Buku", "string", "deskripsi", "Ringkasan isi buku."),
    ("tahunTerbit", "Buku", "integer", "tahun terbit", "Tahun terbit pertama karya/edisi."),
    ("jumlahHalaman", "Buku", "integer", "jumlah halaman", "Tebal edisi koleksi (perkiraan)."),
    ("jumlahEksemplar", "Buku", "integer", "jumlah eksemplar", "Banyak eksemplar yang dimiliki perpustakaan."),
    ("nomorAnggota", "Anggota", "string", "nomor anggota", "Nomor kartu anggota perpustakaan."),
    ("tanggalPinjam", "Peminjaman", "dateTime", "tanggal pinjam", "Waktu buku dipinjam."),
    ("batasKembali", "Peminjaman", "dateTime", "batas kembali", "Batas waktu pengembalian."),
    ("tanggalKembali", "Peminjaman", "dateTime", "tanggal kembali",
     "Waktu buku dikembalikan (kosong = belum dikembalikan)."),
]

# ---------------------------------------------------------------------------
# INDIVIDU
# ---------------------------------------------------------------------------
PENERBIT = [  # (id, nama)
    ("BentangPustaka", "Bentang Pustaka"),
    ("HastaMitra", "Hasta Mitra"),
    ("GramediaPustakaUtama", "Gramedia Pustaka Utama"),
    ("PenerbitRepublika", "Republika Penerbit"),
    ("PearsonEducation", "Pearson Education"),
    ("MITPress", "The MIT Press"),
    ("MorganKaufmann", "Morgan Kaufmann"),
    ("Springer", "Springer"),
]

PENULIS = [  # (id, nama)
    ("AndreaHirata", "Andrea Hirata"),
    ("PramoedyaAnantaToer", "Pramoedya Ananta Toer"),
    ("AhmadFuadi", "Ahmad Fuadi"),
    ("HabiburrahmanElShirazy", "Habiburrahman El Shirazy"),
    ("TereLiye", "Tere Liye"),
    ("AANavis", "A. A. Navis"),
    ("StuartRussell", "Stuart Russell"),
    ("PeterNorvig", "Peter Norvig"),
    ("ThomasCormen", "Thomas H. Cormen"),
    ("CharlesLeiserson", "Charles E. Leiserson"),
    ("RonaldRivest", "Ronald L. Rivest"),
    ("CliffordStein", "Clifford Stein"),
    ("GrigorisAntoniou", "Grigoris Antoniou"),
    ("PaulGroth", "Paul Groth"),
    ("FrankVanHarmelen", "Frank van Harmelen"),
    ("RinkeHoekstra", "Rinke Hoekstra"),
    ("DeanAllemang", "Dean Allemang"),
    ("JamesHendler", "James Hendler"),
    ("DieterFensel", "Dieter Fensel"),
    ("JohnEchols", "John M. Echols"),
    ("HassanShadily", "Hassan Shadily"),
]

# (id, kelas, judul, deskripsi, tahunTerbit, jumlahHalaman, jumlahEksemplar,
#  [ditulisOleh...], diterbitkanOleh, lanjutanDari atau None)
BUKU = [
    # --- Tetralogi Laskar Pelangi ---
    ("LaskarPelangi", "Novel", "Laskar Pelangi",
     "Kisah sepuluh anak Belitung yang bersekolah di SD Muhammadiyah yang nyaris ditutup.",
     2005, 529, 5, ["AndreaHirata"], "BentangPustaka", None),
    ("SangPemimpi", "Novel", "Sang Pemimpi",
     "Ikal dan Arai mengejar mimpi bersekolah hingga ke Prancis.",
     2006, 292, 4, ["AndreaHirata"], "BentangPustaka", "LaskarPelangi"),
    ("Edensor", "Novel", "Edensor",
     "Petualangan Ikal dan Arai saat kuliah dan berkelana di Eropa.",
     2007, 290, 3, ["AndreaHirata"], "BentangPustaka", "SangPemimpi"),
    ("MaryamahKarpov", "Novel", "Maryamah Karpov",
     "Ikal kembali ke Belitung dan berusaha mencari A Ling.",
     2008, 504, 3, ["AndreaHirata"], "BentangPustaka", "Edensor"),
    # --- Tetralogi Buru ---
    ("BumiManusia", "Novel", "Bumi Manusia",
     "Minke, pemuda pribumi terpelajar, di masa kolonial Hindia Belanda awal abad ke-20.",
     1980, 535, 4, ["PramoedyaAnantaToer"], "HastaMitra", None),
    ("AnakSemuaBangsa", "Novel", "Anak Semua Bangsa",
     "Minke mulai menulis dan menyadari ketidakadilan yang dialami bangsanya.",
     1980, 539, 3, ["PramoedyaAnantaToer"], "HastaMitra", "BumiManusia"),
    ("JejakLangkah", "Novel", "Jejak Langkah",
     "Minke mendirikan surat kabar dan organisasi pergerakan.",
     1985, 724, 3, ["PramoedyaAnantaToer"], "HastaMitra", "AnakSemuaBangsa"),
    ("RumahKaca", "Novel", "Rumah Kaca",
     "Pergerakan Minke dilihat dari sudut pandang Pangemanann, pejabat kolonial yang mengawasinya.",
     1988, 646, 2, ["PramoedyaAnantaToer"], "HastaMitra", "JejakLangkah"),
    # --- Trilogi Negeri 5 Menara ---
    ("Negeri5Menara", "Novel", "Negeri 5 Menara",
     "Alif dan lima sahabatnya menuntut ilmu di Pondok Madani dengan mantra man jadda wajada.",
     2009, 423, 4, ["AhmadFuadi"], "GramediaPustakaUtama", None),
    ("Ranah3Warna", "Novel", "Ranah 3 Warna",
     "Alif kuliah di Bandung dan berjuang hingga mendapat kesempatan ke Kanada.",
     2011, 473, 3, ["AhmadFuadi"], "GramediaPustakaUtama", "Negeri5Menara"),
    ("Rantau1Muara", "Novel", "Rantau 1 Muara",
     "Alif meniti karier sebagai wartawan dan mencari makna merantau.",
     2013, 407, 2, ["AhmadFuadi"], "GramediaPustakaUtama", "Ranah3Warna"),
    # --- Ayat-Ayat Cinta ---
    ("AyatAyatCinta", "Novel", "Ayat-Ayat Cinta",
     "Fahri, mahasiswa Indonesia di Kairo, menghadapi ujian cinta dan fitnah.",
     2004, 418, 3, ["HabiburrahmanElShirazy"], "PenerbitRepublika", None),
    ("AyatAyatCinta2", "Novel", "Ayat-Ayat Cinta 2",
     "Kehidupan Fahri sebagai dosen di Edinburgh setelah kehilangan Aisha.",
     2015, 697, 2, ["HabiburrahmanElShirazy"], "PenerbitRepublika", "AyatAyatCinta"),
    # --- Serial Bumi ---
    ("Bumi", "Novel", "Bumi",
     "Raib, remaja 15 tahun yang bisa menghilang, menemukan dunia paralel.",
     2014, 440, 3, ["TereLiye"], "GramediaPustakaUtama", None),
    ("Bulan", "Novel", "Bulan",
     "Raib, Seli, dan Ali berpetualang ke Klan Matahari.",
     2015, 400, 2, ["TereLiye"], "GramediaPustakaUtama", "Bumi"),
    ("Matahari", "Novel", "Matahari",
     "Raib, Seli, dan Ali menjelajah Klan Bintang di perut bumi.",
     2016, 400, 2, ["TereLiye"], "GramediaPustakaUtama", "Bulan"),
    # --- Kumpulan cerpen ---
    ("RobohnyaSurauKami", "KumpulanCerpen", "Robohnya Surau Kami",
     "Kumpulan cerpen satire tentang agama dan masyarakat Minangkabau.",
     1955, 140, 2, ["AANavis"], "GramediaPustakaUtama", None),
    # --- Buku teks ---
    ("ArtificialIntelligenceAModernApproach", "BukuTeks",
     "Artificial Intelligence: A Modern Approach (3rd ed.)",
     "Buku ajar kecerdasan buatan: agen, pencarian, logika, perencanaan, dan pembelajaran mesin.",
     2009, 1152, 3, ["StuartRussell", "PeterNorvig"], "PearsonEducation", None),
    ("IntroductionToAlgorithms", "BukuTeks", "Introduction to Algorithms (3rd ed.)",
     "Buku ajar algoritma dan struktur data (dikenal sebagai CLRS).",
     2009, 1292, 3, ["ThomasCormen", "CharlesLeiserson", "RonaldRivest", "CliffordStein"],
     "MITPress", None),
    ("SemanticWebPrimer", "BukuTeks", "A Semantic Web Primer (3rd ed.)",
     "Pengantar RDF, RDFS, OWL, SPARQL, dan Linked Data.",
     2012, 288, 2, ["GrigorisAntoniou", "PaulGroth", "FrankVanHarmelen", "RinkeHoekstra"],
     "MITPress", None),
    ("SemanticWebWorkingOntologist", "BukuTeks",
     "Semantic Web for the Working Ontologist (2nd ed.)",
     "Pemodelan praktis dengan RDFS dan OWL.",
     2011, 384, 2, ["DeanAllemang", "JamesHendler"], "MorganKaufmann", None),
    ("KnowledgeGraphs", "BukuTeks",
     "Knowledge Graphs: Methodology, Tools and Selected Use Cases",
     "Metodologi membangun knowledge graph (Fensel dkk.), rujukan mata kuliah Semantic Web.",
     2020, 147, 1, ["DieterFensel"], "Springer", None),
    # --- Buku referensi ---
    ("KamusInggrisIndonesia", "BukuReferensi", "Kamus Inggris-Indonesia",
     "Kamus dwibahasa Inggris ke Indonesia.",
     1976, 660, 4, ["JohnEchols", "HassanShadily"], "GramediaPustakaUtama", None),
    ("KamusIndonesiaInggris", "BukuReferensi", "Kamus Indonesia-Inggris",
     "Kamus dwibahasa Indonesia ke Inggris.",
     1989, 618, 3, ["JohnEchols", "HassanShadily"], "GramediaPustakaUtama", None),
]

ANGGOTA = [  # (id, kelas, nama, nomorAnggota)  -- data fiktif
    ("RinaWowor", "AnggotaMahasiswa", "Rina Wowor", "M-2201"),
    ("KevinLumowa", "AnggotaMahasiswa", "Kevin Lumowa", "M-2202"),
    ("SarahPangemanan", "AnggotaMahasiswa", "Sarah Pangemanan", "M-2203"),
    ("DimasSaputra", "AnggotaMahasiswa", "Dimas Saputra", "M-2204"),
    ("NadiaRahman", "AnggotaMahasiswa", "Nadia Rahman", "M-2205"),
    ("YosuaTumbel", "AnggotaMahasiswa", "Yosua Tumbel", "M-2206"),
    ("HendraKalangi", "AnggotaDosen", "Dr. Hendra Kalangi", "D-0101"),
    ("MariaSumual", "AnggotaDosen", "Maria Sumual, M.Kom.", "D-0102"),
]

# (id, anggota, buku, tanggalPinjam, batasKembali, tanggalKembali atau None) -- data fiktif
# Mahasiswa 14 hari, dosen 30 hari.
PEMINJAMAN = [
    ("PJ001", "RinaWowor", "LaskarPelangi", "2026-10-01", "2026-10-15", "2026-10-12"),
    ("PJ002", "RinaWowor", "SangPemimpi", "2026-10-13", "2026-10-27", "2026-10-30"),
    ("PJ003", "RinaWowor", "Edensor", "2026-11-02", "2026-11-16", "2026-11-14"),
    ("PJ004", "KevinLumowa", "SemanticWebPrimer", "2026-10-05", "2026-10-19", "2026-10-19"),
    ("PJ005", "KevinLumowa", "SemanticWebWorkingOntologist", "2026-10-20", "2026-11-03", "2026-11-10"),
    ("PJ006", "KevinLumowa", "KnowledgeGraphs", "2026-11-25", "2026-12-09", None),
    ("PJ007", "SarahPangemanan", "BumiManusia", "2026-10-08", "2026-10-22", "2026-10-21"),
    ("PJ008", "SarahPangemanan", "AnakSemuaBangsa", "2026-10-22", "2026-11-05", "2026-11-04"),
    ("PJ009", "DimasSaputra", "IntroductionToAlgorithms", "2026-11-03", "2026-11-17", "2026-11-24"),
    ("PJ010", "NadiaRahman", "Negeri5Menara", "2026-11-10", "2026-11-24", "2026-11-20"),
    ("PJ011", "NadiaRahman", "AyatAyatCinta", "2026-11-21", "2026-12-05", "2026-12-03"),
    ("PJ012", "YosuaTumbel", "Bumi", "2026-12-01", "2026-12-15", None),
    ("PJ013", "HendraKalangi", "ArtificialIntelligenceAModernApproach", "2026-09-15", "2026-10-15", "2026-10-10"),
    ("PJ014", "HendraKalangi", "KnowledgeGraphs", "2026-10-16", "2026-11-15", "2026-11-12"),
    ("PJ015", "MariaSumual", "KamusInggrisIndonesia", "2026-11-01", "2026-12-01", None),
]

# Pasangan simetris (cukup ditulis satu arah; arah sebaliknya hasil inferensi)
BERKAITAN = [
    ("SemanticWebPrimer", "SemanticWebWorkingOntologist"),
    ("SemanticWebWorkingOntologist", "KnowledgeGraphs"),
    ("ArtificialIntelligenceAModernApproach", "IntroductionToAlgorithms"),
    ("KamusInggrisIndonesia", "KamusIndonesiaInggris"),
    ("LaskarPelangi", "Negeri5Menara"),
    ("Negeri5Menara", "AyatAyatCinta"),
]

# Tautan Linked Data (fitur pilihan Gibran): rdfs:seeAlso ke item Wikidata.
#
# Kenapa rdfs:seeAlso, bukan owl:sameAs: dalam OWL 2 RL, owl:sameAs memicu aturan
# eq-rep sehingga SEMUA fakta individu disalin ke IRI Wikidata. Hasilnya IRI Wikidata
# ikut terhitung sebagai Buku/Penulis dan hasil kueri dengan reasoning menjadi ganda.
# rdfs:seeAlso tidak punya efek reasoning.
#
# Setiap QID diperiksa 11 Des 2026 lewat API Wikidata (label, deskripsi, pengarang).
# Individu tanpa padanan yang pasti sengaja tidak diberi tautan (mis. serial Bumi,
# kedua kamus, dan John M. Echols yang itemnya tanpa keterangan).
_WD = "http://www.wikidata.org/entity/"
SEE_ALSO = {iid: _WD + qid for iid, qid in {
    # Buku
    "LaskarPelangi": "Q3476505",
    "SangPemimpi": "Q4262744",
    "Edensor": "Q12482279",
    "MaryamahKarpov": "Q12497191",
    "BumiManusia": "Q18670097",
    "AnakSemuaBangsa": "Q5097881",
    "JejakLangkah": "Q18654708",
    "RumahKaca": "Q42185205",
    "Negeri5Menara": "Q13095325",
    "Ranah3Warna": "Q12507870",
    "Rantau1Muara": "Q25463481",
    "AyatAyatCinta": "Q690018",
    "RobohnyaSurauKami": "Q20585184",
    "ArtificialIntelligenceAModernApproach": "Q20049394",
    "IntroductionToAlgorithms": "Q1141518",
    "SemanticWebPrimer": "Q17744401",
    "SemanticWebWorkingOntologist": "Q17744504",
    "KnowledgeGraphs": "Q84564825",
    # Penulis
    "AndreaHirata": "Q4755130",
    "PramoedyaAnantaToer": "Q326935",
    "AhmadFuadi": "Q4695313",
    "HabiburrahmanElShirazy": "Q7476096",
    "TereLiye": "Q26878553",
    "AANavis": "Q4724605",
    "StuartRussell": "Q3656334",
    "PeterNorvig": "Q92832",
    "ThomasCormen": "Q2524992",
    "CharlesLeiserson": "Q93028",
    "RonaldRivest": "Q578036",
    "CliffordStein": "Q2024396",
    "GrigorisAntoniou": "Q17744375",
    "PaulGroth": "Q21678689",
    "FrankVanHarmelen": "Q5490605",
    "RinkeHoekstra": "Q30103399",
    "DeanAllemang": "Q5245975",
    "JamesHendler": "Q6135847",
    "DieterFensel": "Q92918",
    "HassanShadily": "Q19751887",
    # Penerbit
    "BentangPustaka": "Q107981632",
    "HastaMitra": "Q3128248",
    "GramediaPustakaUtama": "Q13093247",
    "PenerbitRepublika": "Q118288286",
    "PearsonEducation": "Q6420723",
    "MITPress": "Q73820",
    "MorganKaufmann": "Q4044531",
    "Springer": "Q176916",
}.items()}
