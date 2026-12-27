"""Регрессии точности статистических тестов и разбора PE-заголовков."""
import struct
import time

import numpy as np
import pytest

from stegoproexp import FileAnalyzer


def _make_pe(pe32_plus=False, *, characteristics=0x0022, dll_characteristics=0x0140,
             section_characteristics=0x60000020, timestamp=None):
    opt_size = 240 if pe32_plus else 224
    pe_offset = 0x80
    raw_addr = 0x400
    raw_size = 0x200
    image = bytearray(raw_addr + raw_size)
    image[0:2] = b"MZ"
    struct.pack_into("<I", image, 60, pe_offset)
    image[pe_offset:pe_offset + 4] = b"PE\0\0"
    struct.pack_into(
        "<HHIIIHH", image, pe_offset + 4, 0x8664 if pe32_plus else 0x14c,
        1, int(time.time()) if timestamp is None else timestamp, 0, 0, opt_size, characteristics
    )
    optional = pe_offset + 24
    struct.pack_into("<H", image, optional, 0x20b if pe32_plus else 0x10b)
    struct.pack_into("<I", image, optional + 16, 0x1000)
    if pe32_plus:
        struct.pack_into("<Q", image, optional + 24, 0x140000000)
        struct.pack_into("<I", image, optional + 108, 16)
    else:
        struct.pack_into("<I", image, optional + 28, 0x400000)
        struct.pack_into("<I", image, optional + 92, 16)
    struct.pack_into("<HH", image, optional + 68, 3, dll_characteristics)
    section = pe_offset + 24 + opt_size
    image[section:section + 8] = b".text\0\0\0"
    struct.pack_into("<IIII", image, section + 8, 0x200, 0x1000, raw_size, raw_addr)
    struct.pack_into("<I", image, section + 36, section_characteristics)
    return bytes(image)


@pytest.mark.parametrize("pe32_plus", [False, True])
def test_pe_parser_uses_actual_optional_header_size(tmp_path, pe32_plus):
    path = tmp_path / ("sample64.exe" if pe32_plus else "sample32.exe")
    path.write_bytes(_make_pe(pe32_plus))
    info = FileAnalyzer.parse_pe_header(str(path))
    assert info["is_pe32_plus"] is pe32_plus
    assert info["optional_size"] == (240 if pe32_plus else 224)
    assert info["num_sections"] == 1
    assert info["sections"][0]["name"] == ".text"
    assert info["sections"][0]["raw_addr"] == 0x400
    assert info["entry_section"] == ".text"
    assert info["has_nx"] and info["has_aslr"]
    assert info["warnings"] == []


def test_pe_parser_marks_weak_flags_and_wx_section(tmp_path):
    path = tmp_path / "weak.exe"
    path.write_bytes(_make_pe(dll_characteristics=0, section_characteristics=0xE0000020, timestamp=0))
    info = FileAnalyzer.parse_pe_header(str(path))
    warnings = "\n".join(info["warnings"])
    assert "NX" in warnings and "ASLR" in warnings
    assert "W+X" in warnings and "Timestamp" in warnings
    assert info["sections"][0]["executable"] and info["sections"][0]["writable"]


def test_pe_parser_rejects_broken_and_truncated_files(tmp_path):
    bad = tmp_path / "bad.exe"
    bad.write_bytes(b"MZ" + b"\0" * 62)
    with pytest.raises(ValueError, match="Некорректная или выходящая"):
        FileAnalyzer.parse_pe_header(str(bad))
    good = _make_pe()
    truncated = tmp_path / "truncated.exe"
    truncated.write_bytes(good[:0x100])
    with pytest.raises(ValueError, match="Размер Optional Header"):
        FileAnalyzer.parse_pe_header(str(truncated))


def test_chi_square_equal_pairs_is_high_and_not_a_proof():
    pixels = np.tile(np.arange(256, dtype=np.uint8), 64).reshape(256, 64)
    result = FileAnalyzer.analyze_lsb_chi_square(pixels)
    assert result["reliable"] is True
    assert result["p_value"] == pytest.approx(1.0)
    assert result["suspicion_level"] >= 80
    assert "требует проверки rs" in result["interpretation"].lower()
    assert "не доказательство" in result["description"].lower()


def test_chi_square_ignores_alpha_channel():
    rgb = np.random.default_rng(1).integers(0, 256, size=(64, 64, 3), dtype=np.uint8)
    rgba = np.dstack([rgb, np.zeros((64, 64), dtype=np.uint8)])
    result = FileAnalyzer.analyze_lsb_chi_square(rgba)
    rgb_result = FileAnalyzer.analyze_lsb_chi_square(rgb)
    assert len(result["channels"]) == 3
    assert result["p_value"] == pytest.approx(rgb_result["p_value"])
    assert result["sample_values"] == rgb_result["sample_values"]


def test_histogram_uses_bounded_chi_square_without_scipy_warnings():
    pixels = np.tile(np.arange(256, dtype=np.uint8), 256)
    result = FileAnalyzer.analyze_histogram(pixels)
    assert result["reliable"] is True
    assert result["sample_values"] == 65536
    assert result["chi_square_statistic"] == pytest.approx(0.0)
    assert result["chi_square_pvalue"] == pytest.approx(1.0)
    assert result["degrees_of_freedom"] == 255


def test_block_entropy_normalizes_instead_of_impossible_threshold():
    rng = np.random.default_rng(7)
    noise = rng.integers(0, 256, size=(128, 128), dtype=np.uint8)
    flat = np.full((128, 128), 127, dtype=np.uint8)
    noise_info = FileAnalyzer.calculate_block_entropy(noise)
    flat_info = FileAnalyzer.calculate_block_entropy(flat)
    assert noise_info["normalized_mean_entropy"] > 0.90
    assert noise_info["mean_entropy"] <= 8.0
    assert noise_info["suspicion_level"] >= 60
    assert flat_info["normalized_mean_entropy"] == 0.0
    assert flat_info["suspicion_level"] == 0


def test_rs_estimate_available_for_full_lsb_replacement():
    rng = np.random.default_rng(7)
    pixels = rng.integers(0, 256, size=(256, 256, 3), dtype=np.uint8)
    flat = pixels.reshape(-1)
    flat ^= rng.integers(0, 2, size=flat.size, dtype=np.uint8)
    result = FileAnalyzer.analyze_rs(pixels)
    assert result["reliable"] is True
    assert result["estimate_available"] is True
    assert result["estimated_payload_rate"] is not None
    assert result["estimated_payload_rate"] > 0.25
    assert result["suspicion_level"] >= 45
