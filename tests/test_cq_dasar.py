"""Tes kueri pertanyaan kompetensi dasar CQ1-CQ4 (pemilik: Aldias)."""
import pytest

from core import helpers, sparql

U = helpers.uri


@pytest.mark.parametrize(
    ("kueri", "kolom", "bindings", "contoh_inferensi"),
    [
        ("cq/cq01_buku_satu_seri", "buku", {"acuan": U("Edensor")}, U("LaskarPelangi")),
        ("cq/cq02_buku_pendahulu", "pendahulu", {"buku": U("RumahKaca")}, U("BumiManusia")),
        ("cq/cq03_anggota_kelas", "item", {"kelas": U("BukuFiksi")}, U("LaskarPelangi")),
        ("cq/cq04_karya_penulis", "buku", {"penulis": U("AndreaHirata")}, U("Edensor")),
    ],
)
def test_cq1_sampai_cq4_berbeda_dengan_reasoning(kueri, kolom, bindings, contoh_inferensi):
    """CQ1-CQ4 bisa dijalankan, sesuai kontrak kolom, dan reasoning menambah hasil."""
    cmp = sparql.bandingkan(kueri, kolom=kolom, **bindings)
    assert cmp["dengan"].kolom[0] == kolom
    assert len(cmp["dengan"]) > len(cmp["tanpa"])
    assert contoh_inferensi in cmp["hanya_inferensi"]


def test_cq1_seri_edensor_transitif_dan_invers():
    """CQ1 Edensor: tanpa reasoning 1 (Sang Pemimpi), dengan reasoning 3 buku satu seri."""
    cmp = sparql.bandingkan("cq/cq01_buku_satu_seri", kolom="buku", acuan=U("Edensor"))
    assert set(cmp["tanpa"].nilai("buku")) == {U("SangPemimpi")}
    assert set(cmp["dengan"].nilai("buku")) == {U("LaskarPelangi"), U("SangPemimpi"), U("MaryamahKarpov")}


def test_cq1_buku_pertama_seri_hanya_lewat_invers():
    """Laskar Pelangi tidak punya pendahulu: tanpa reasoning 0, dengan reasoning 3 (dilanjutkanOleh)."""
    cmp = sparql.bandingkan("cq/cq01_buku_satu_seri", kolom="buku", acuan=U("LaskarPelangi"))
    assert len(cmp["tanpa"]) == 0
    assert len(cmp["dengan"]) == 3


def test_cq2_urutan_baca_tetralogi_buru():
    """CQ2 Rumah Kaca: 1 pendahulu langsung, 3 setelah reasoning, dalam urutan baca yang benar.

    Bumi Manusia dan Anak Semua Bangsa sama-sama terbit 1980, jadi urutan dihitung dari
    banyaknya pendahulu (hasil transitif), bukan dari tahun terbit.
    """
    cmp = sparql.bandingkan("cq/cq02_buku_pendahulu", kolom="pendahulu", buku=U("RumahKaca"))
    assert cmp["tanpa"].nilai("pendahulu") == [U("JejakLangkah")]
    assert cmp["dengan"].nilai("pendahulu") == [U("BumiManusia"), U("AnakSemuaBangsa"), U("JejakLangkah")]
    assert [int(u) for u in cmp["dengan"].nilai("urutan")] == [1, 2, 3]


def test_cq3_anggota_kelas_hanya_individu_domain():
    """CQ3: BukuFiksi 0 -> 17, Orang 0 -> 29 (21 penulis + 8 anggota)."""
    for kelas, jumlah in (("BukuFiksi", 17), ("Orang", 29), ("BukuNonFiksi", 7)):
        cmp = sparql.bandingkan("cq/cq03_anggota_kelas", kolom="item", kelas=U(kelas))
        assert len(cmp["tanpa"]) == 0
        assert len(cmp["dengan"]) == jumlah
        assert all(helpers.adalah_domain(item) for item in cmp["dengan"].nilai("item"))


def test_cq4_karya_pramoedya_lewat_properti_invers():
    """CQ4 memakai menulis (invers ditulisOleh): 0 tanpa reasoning, 4 dengan reasoning."""
    cmp = sparql.bandingkan("cq/cq04_karya_penulis", kolom="buku", penulis=U("PramoedyaAnantaToer"))
    assert len(cmp["tanpa"]) == 0
    assert len(cmp["dengan"]) == 4
