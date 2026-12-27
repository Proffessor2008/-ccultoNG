"""Регрессии для исправлений точности анализа (строки, IP, WAV, графики)."""
import struct
import tkinter as tk
from tkinter import ttk

import numpy as np
import pytest

import stegoproexp as sp


class FakeVar:
    def __init__(self, value=""):
        self.value = value

    def get(self):
        return self.value


class FakeLabel:
    def __init__(self):
        self.options = {}

    def config(self, **kwargs):
        self.options.update(kwargs)


def _ip_tab():
    tab = object.__new__(sp.IBToolsTab)
    tab.ip_input = FakeVar()
    tab.ip_result_label = FakeLabel()
    tab.ip_v4_input = FakeVar()
    tab.ip_converted_label = FakeLabel()
    tab.domain_input = FakeVar()
    tab.domain_result_label = FakeLabel()
    return tab


def test_ip_validation_uses_address_semantics():
    tab = _ip_tab()
    tab.ip_input.value = "127.0.0.1"
    tab.validate_ip()
    assert "Loopback" in tab.ip_result_label.options["text"]
    assert "Тип: Публичный" not in tab.ip_result_label.options["text"]

    tab.ip_input.value = "10.0.0.7"
    tab.validate_ip()
    assert "RFC 1918" in tab.ip_result_label.options["text"]

    tab.ip_input.value = "999.1.1.1"
    tab.validate_ip()
    assert "Невалидный" in tab.ip_result_label.options["text"]

    tab.ip_input.value = "1::2::3"
    tab.validate_ip()
    assert "Невалидный" in tab.ip_result_label.options["text"]

    tab.ip_input.value = "8.8.8.8"
    tab.validate_ip()
    assert "IPv4" in tab.ip_result_label.options["text"]
    assert "Тип: Публичный" in tab.ip_result_label.options["text"]


def test_ipv4_conversion_rejects_invalid_octets():
    tab = _ip_tab()
    tab.ip_v4_input.value = "1.2.3.4"
    tab.convert_ip_formats()
    assert "Decimal: 16909060" in tab.ip_converted_label.options["text"]

    tab.ip_v4_input.value = "999.1.1.1"
    tab.convert_ip_formats()
    assert "Ошибка" in tab.ip_converted_label.options["text"]
    assert "Decimal:" not in tab.ip_converted_label.options["text"]


def test_domain_validation_idna_and_length():
    tab = _ip_tab()
    tab.domain_input.value = "xn--p1ai"
    tab.validate_domain()
    assert "Невалидный" in tab.domain_result_label.options["text"]

    tab.domain_input.value = "example.com."
    tab.validate_domain()
    assert "Валидный domain" in tab.domain_result_label.options["text"]

    tab.domain_input.value = "www.xn--e1afmkfd.xn--p1ai"
    tab.validate_domain()
    assert "Валидный domain" in tab.domain_result_label.options["text"]

    tab.domain_input.value = ("a" * 64) + ".com"
    tab.validate_domain()
    assert "Невалидный" in tab.domain_result_label.options["text"]


def test_utf16_scanner_both_alignments_and_non_ascii():
    tab = object.__new__(sp.IBToolsTab)
    data = b"X" + "Hello".encode("utf-16-le") + b"ZZ" + "Привет".encode("utf-16-le")
    found = tab._extract_utf16_strings(data, 3)
    assert (1, "Hello") in found
    assert (13, "Привет") in found
    assert not any("䡘" in text or "塈" in text for _, text in found)

    be = tab._extract_utf16_strings("Hello".encode("utf-16-be"), 3)
    assert (0, "Hello") in be


def test_union_strings_deduplicates_overlapping_encodings():
    tab = object.__new__(sp.IBToolsTab)
    tab.strings_ascii = FakeVar(True)
    tab.strings_utf16 = FakeVar(False)
    tab.strings_utf8 = FakeVar(True)
    data = b"\x00hello\x00" + b"hello\x00"
    assert tab._extract_ascii_strings(data, 2) == [(1, "hello"), (7, "hello")]
    assert tab._extract_utf8_strings(data, 2) == [(1, "hello"), (7, "hello")]
    # Реальный дубль в разных местах сохраняется, а не склеивается по тексту.
    assert len(tab._extract_ascii_strings(data, 2)) == 2


@pytest.mark.parametrize("width", [1, 2, 3, 4])
def test_decode_pcm_samples_signed_and_widths(width):
    if width == 1:
        raw = bytes([0, 128, 255])
        expected = np.array([-128, 0, 127], dtype=np.int16)
    elif width == 2:
        expected = np.array([-32768, -1, 0, 32767], dtype=np.int16)
        raw = expected.astype("<i2").tobytes()
    elif width == 3:
        expected = np.array([-8388608, -1, 0, 8388607], dtype=np.int32)
        raw = b"".join(int(value & 0xFFFFFF).to_bytes(3, "little", signed=False) for value in expected)
    else:
        expected = np.array([-2147483648, -1, 0, 2147483647], dtype=np.int32)
        raw = expected.astype("<i4").tobytes()
    decoded = sp.FileAnalyzer.decode_pcm_samples(raw, width, channels=1)
    assert np.array_equal(decoded, expected)
    # Стерео: первый канал берётся из корректно выровненных блоков.
    stereo = b"".join(raw[i:i + width] + b"\x00" * width for i in range(0, len(raw), width))
    assert np.array_equal(sp.FileAnalyzer.decode_pcm_samples(stereo, width, channels=2), expected)
    # Неполный хвостовой блок отбрасывается, а не сдвигает каналы.
    if width > 1:
        assert np.array_equal(sp.FileAnalyzer.decode_pcm_samples(raw + b"\x7f", width, channels=1), expected)


def test_audio_spectral_features_accept_24bit_pcm(tmp_path):
    import wave
    path = tmp_path / "tone24.wav"
    n = 4096
    values = (np.sin(np.linspace(0, 200 * np.pi, n)) * 2_000_000).astype(np.int32)
    raw = b"".join(int(v & 0xFFFFFF).to_bytes(3, "little") for v in values)
    with wave.open(str(path), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(3)
        wav.setframerate(8000)
        wav.writeframes(raw)
    result = sp.FileAnalyzer.analyze_audio_spectral_features(str(path))
    assert np.isfinite(result["spectral_centroid_mean"])
    assert 0 < result["spectral_centroid_mean"] < 4100
    assert np.isfinite(result["zero_crossing_rate"])


class _FakeCanvas:
    def __init__(self, fig, master=None):
        self.fig = fig

    def draw(self):
        pass

    def get_tk_widget(self):
        class _W:
            def pack(self, **kwargs):
                pass
        return _W()


@pytest.fixture
def tk_root():
    try:
        root = tk.Tk()
    except tk.TclError:
        pytest.skip("Tk display is not available")
    root.withdraw()
    yield root
    root.destroy()


def _plot_tab(tk_root, monkeypatch):
    monkeypatch.setattr(sp, "FigureCanvasTkAgg", _FakeCanvas)
    tab = object.__new__(sp.AnalysisTab)
    tab.colors = {"card": "#111111", "accent": "#58A6FF", "text": "#FFFFFF",
                  "text_secondary": "#888888", "border": "#333333", "error": "#FF0000"}
    tab.current_plots = {}
    tab.noise_frame = ttk.Frame(tk_root)
    tab.correlation_frame = ttk.Frame(tk_root)
    return tab


def test_noise_plot_is_empirical_and_handles_zero_sigma(tk_root, monkeypatch):
    tab = _plot_tab(tk_root, monkeypatch)
    noise = np.sin(np.linspace(0, 50, 4096)).reshape(64, 64)
    results = {"tests": {"noise_pattern": {"details": {
        "std_deviation": float(np.std(noise)), "mean": float(np.mean(noise)),
        "noise_map": noise.tolist(), "skewness": 0.0, "kurtosis": 0.0,
    }}}}
    tab.create_noise_analysis(results)
    fig = tab.current_plots["noise"]
    ax = fig.axes[0]
    assert ax.patches, "эмпирическая гистограмма должна рисоваться"
    assert np.isfinite(ax.patches[0].get_height())
    tab.create_noise_analysis({"tests": {"noise_pattern": {"details": {
        "std_deviation": 0.0, "noise_map": np.zeros((8, 8)).tolist()
    }}}})
    assert "noise" not in tab.current_plots


def test_correlation_plot_preserves_sign_and_scale(tk_root, monkeypatch):
    tab = _plot_tab(tk_root, monkeypatch)
    results = {"tests": {"pixel_correlation": {"details": {
        "horizontal_corr": -0.8, "vertical_corr": 0.2, "diagonal_corr": -0.4, "avg_corr": -0.3,
    }}}}
    tab.create_correlation_plot(results)
    fig = tab.current_plots["correlation"]
    ax1, ax2 = fig.axes
    assert tuple(round(v, 2) for v in ax1.get_xlim()) == (-1.05, 1.05)
    assert tuple(round(v, 2) for v in ax2.get_xlim()) == (-1.2, 1.2)
    texts = [text.get_text() for text in ax2.texts]
    assert any("-0.80" in text for text in texts)
    assert any("+0.20" in text for text in texts)
