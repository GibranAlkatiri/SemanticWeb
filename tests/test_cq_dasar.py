"""Tes kueri pertanyaan kompetensi dasar CQ1-CQ4 (pemilik: Aldias)."""
import pytest

from core import helpers, sparql


@pytest.mark.parametrize(
    ("kueri", "kolom", "bindings", "contoh_inferensi"),
    [
        (
            "cq/cq01_resep_per_bahan",
            "resep",
            {"bahan": helpers.uri("Kelapa")},
            helpers.uri("NasiJaha"),
        ),
        (
            "cq/cq02_bahan_per_resep",
            "bahan",
            {"resep": helpers.uri("NasiJaha")},
            helpers.uri("Kelapa"),
        ),
        (
            "cq/cq03_anggota_kelas",
            "item",
            {"kelas": helpers.uri("BahanNabati")},
            helpers.uri("Kangkung"),
        ),
        (
            "cq/cq04_resep_per_teknik",
            "resep",
            {"teknik": helpers.uri("Direbus")},
            helpers.uri("Tinutuan"),
        ),
    ],
)
def test_cq1_sampai_cq4_berbeda_dengan_reasoning(kueri, kolom, bindings, contoh_inferensi):
    """CQ1-CQ4 bisa dijalankan, sesuai kontrak kolom, dan reasoning menambah hasil."""
    cmp = sparql.bandingkan(kueri, kolom=kolom, **bindings)
    assert cmp["dengan"].kolom == [kolom]
    assert len(cmp["dengan"]) > len(cmp["tanpa"])
    assert contoh_inferensi in cmp["hanya_inferensi"]


def test_cq1_kelapa_tanpa_dan_dengan_reasoning():
    """CQ1 dengan Kelapa: tanpa reasoning 1 (Klappertaart), dengan reasoning 7 resep."""
    cmp = sparql.bandingkan(
        "cq/cq01_resep_per_bahan",
        kolom="resep",
        bahan=helpers.uri("Kelapa"),
    )
    assert set(cmp["tanpa"].nilai("resep")) == {helpers.uri("Klappertaart")}
    assert len(cmp["dengan"]) == 7


def test_cq3_anggota_kelas_hanya_individu_domain():
    """CQ3 dengan BahanNabati: tanpa reasoning 0, dengan reasoning 28 individu domain."""
    cmp = sparql.bandingkan(
        "cq/cq03_anggota_kelas",
        kolom="item",
        kelas=helpers.uri("BahanNabati"),
    )
    assert len(cmp["tanpa"]) == 0
    assert len(cmp["dengan"]) == 28
    assert all(helpers.adalah_domain(item) for item in cmp["dengan"].nilai("item"))


def test_cq4_teknik_direbus_lewat_properti_invers():
    """CQ4 memakai diterapkanPada (invers dimasakDengan): 0 tanpa reasoning, 7 dengan reasoning."""
    cmp = sparql.bandingkan(
        "cq/cq04_resep_per_teknik",
        kolom="resep",
        teknik=helpers.uri("Direbus"),
    )
    assert len(cmp["tanpa"]) == 0
    assert len(cmp["dengan"]) == 7
