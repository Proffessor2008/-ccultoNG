"""Regression tests for the security and reliability audit (v2.6.2)."""
import base64
import copy
import io
import os
import queue
import tarfile
import threading
import wave
import zipfile
from pathlib import Path

import cv2
import numpy as np
import pytest
from PIL import Image

import stegoproexp as sp
from stegoproexp import (
    AdvancedStego,
    AudioStego,
    EncryptionManager,
    JPEGStego,
    SteganographyUltimatePro,
)


PASSWORD = "correct horse battery staple"


@pytest.mark.parametrize(
    "algorithm,encrypt,decrypt,encrypted_key",
    [
        ("aes_256_cbc", EncryptionManager.encrypt_aes_cbc, EncryptionManager.decrypt_aes_cbc, "iv"),
        ("aes_256_ctr", EncryptionManager.encrypt_aes_ctr, EncryptionManager.decrypt_aes_ctr, "nonce"),
        ("aes_256_ofb", EncryptionManager.encrypt_aes_ofb, EncryptionManager.decrypt_aes_ofb, "iv"),
        ("chacha20", EncryptionManager.encrypt_chacha20, EncryptionManager.decrypt_chacha20, "nonce"),
    ],
)
def test_non_aead_tampering_is_rejected(
    algorithm, encrypt, decrypt, encrypted_key
):
    encrypted = encrypt(b"classified payload", PASSWORD)
    assert encrypted["integrity"] == "hmac-sha256"
    assert encrypted["mac"]

    raw = bytearray(encrypted["ciphertext"])
    raw[0] ^= 1
    tampered_ciphertext = copy.deepcopy(encrypted)
    tampered_ciphertext["ciphertext"] = bytes(raw)
    with pytest.raises(ValueError, match="аутентификац|целостност"):
        decrypt(tampered_ciphertext, PASSWORD)

    # Metadata is authenticated too, even if the ciphertext itself is valid.
    tampered_salt = copy.deepcopy(encrypted)
    salt = bytearray(encrypted["salt"])
    salt[-1] ^= 1
    tampered_salt["salt"] = bytes(salt)
    with pytest.raises(ValueError, match="аутентификац|целостност"):
        decrypt(tampered_salt, PASSWORD)


def test_mac_removal_does_not_downgrade_v2_integrity():
    encrypted = EncryptionManager.encrypt_aes_cbc(b"important", PASSWORD)
    forged = copy.deepcopy(encrypted)
    forged.pop("mac")
    with pytest.raises(ValueError, match="аутентификац|целостност|HMAC"):
        EncryptionManager.decrypt_aes_cbc(forged, PASSWORD)


def test_forged_v1_envelope_is_rejected_without_explicit_legacy_opt_in():
    encrypted = EncryptionManager.encrypt_aes_cbc(b"important", PASSWORD)
    forged = copy.deepcopy(encrypted)
    forged.pop("mac")
    forged.pop("integrity")
    forged["version"] = "1.0"
    with pytest.raises(ValueError, match="v2|HMAC|аутентификац"):
        EncryptionManager.decrypt_aes_cbc(forged, PASSWORD)
    # Backward compatibility is an explicit choice for a local migration, never implicit.
    assert EncryptionManager.decrypt_aes_cbc(forged, PASSWORD, allow_legacy=True) == b"important"


def test_legacy_unauthenticated_stego_payload_is_rejected():
    old = AdvancedStego._pack_data_with_header(b"unprotected legacy data")
    with pytest.raises(ValueError, match="неаутентифицированный|Устаревший"):
        AdvancedStego._unpack_secure(old, "password", "lsb")
    assert EncryptionManager.identify_data_type(b"")["type"] == "text"


def test_plugin_manager_loads_without_importing_outside_directory(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    plugin_dir = tmp_path / "plugins"
    plugin_dir.mkdir()
    (plugin_dir / "good.py").write_text(
        "class Plugin:\n    def hello(self, name):\n        return 'hello ' + name\n",
        encoding="utf-8",
    )
    (plugin_dir / "broken.py").write_text("raise RuntimeError('bad plugin')\n", encoding="utf-8")
    manager = sp.PluginManager(str(plugin_dir))
    assert manager.get_plugins()["good"].hello("world") == "hello world"
    assert "broken" in manager.load_errors
    assert "broken" not in manager.get_plugins()


def test_new_encryptions_use_random_salt_and_nonce():
    first = EncryptionManager.encrypt_aes_ctr(b"same message", PASSWORD)
    second = EncryptionManager.encrypt_aes_ctr(b"same message", PASSWORD)
    assert first["salt"] != second["salt"]
    assert first["nonce"] != second["nonce"]
    assert first["ciphertext"] != second["ciphertext"]


@pytest.fixture(scope="module")
def rgb_image(tmp_path_factory):
    rng = np.random.default_rng(1234)
    array = rng.integers(0, 256, size=(160, 160, 3), dtype=np.uint8)
    path = tmp_path_factory.mktemp("containers") / "random.png"
    Image.fromarray(array, "RGB").save(path)
    return array, path


@pytest.mark.parametrize("method", ["lsb", "noise", "aelsb", "hill"])
def test_image_stego_roundtrip_and_password_authentication(rgb_image, tmp_path, method):
    _, container = rgb_image
    message = b"audit payload\x00\xff" * 40
    output = tmp_path / f"hidden_{method}.png"
    hide = getattr(AdvancedStego, f"hide_{method}")
    extract = getattr(AdvancedStego, f"extract_{method}")

    hide(str(container), message, "stego-secret", str(output))
    assert extract(str(output), "stego-secret") == message
    with pytest.raises(ValueError):
        extract(str(output), "wrong-password")
    with pytest.raises(ValueError):
        hide(str(container), message, "", str(output))
    with pytest.raises(ValueError):
        hide(str(container), b"", "stego-secret", str(output))


def test_lsb_preserves_alpha_and_uses_rgb_only(tmp_path):
    rng = np.random.default_rng(42)
    array = rng.integers(0, 256, size=(100, 100, 4), dtype=np.uint8)
    container = tmp_path / "rgba.png"
    output = tmp_path / "rgba_stego.png"
    Image.fromarray(array, "RGBA").save(container)
    message = b"alpha must remain unchanged"

    AdvancedStego.hide_lsb(str(container), message, "stego-secret", str(output))
    result = np.array(Image.open(output).convert("RGBA"))
    assert np.array_equal(result[:, :, 3], array[:, :, 3])
    assert AdvancedStego.extract_lsb(str(output), "stego-secret") == message


def test_audio_stego_roundtrip_wrong_password_and_capacity(tmp_path):
    rng = np.random.default_rng(7)
    samples = rng.integers(-32768, 32767, size=8000, dtype=np.int16)
    container = tmp_path / "audio.wav"
    output = tmp_path / "audio_stego.wav"
    with wave.open(str(container), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(8000)
        wav.writeframes(samples.tobytes())

    message = b"audio secret" * 10
    AudioStego.hide_lsb_wav(str(container), message, "audio-password", str(output))
    assert AudioStego.extract_lsb_wav(str(output), "audio-password") == message
    with pytest.raises(ValueError):
        AudioStego.extract_lsb_wav(str(output), "wrong")

    width, height, total_bits = sp.ImageProcessor.get_image_info(str(container))
    assert (width, height) == (0, 0)
    assert total_bits == 8000 * 2 * 8
    capacity_bits = sp.ImageProcessor.get_capacity_by_method(total_bits, "audio_lsb")
    assert capacity_bits > 0


def test_jpeg_stego_roundtrip_wrong_password_and_capacity(tmp_path):
    rng = np.random.default_rng(9)
    array = rng.integers(0, 256, size=(384, 384, 3), dtype=np.uint8)
    container = tmp_path / "photo.jpg"
    output = tmp_path / "photo_stego.jpg"
    Image.fromarray(array, "RGB").save(container, quality=95)
    message = b"jpeg secret message" * 5

    eligible_bits = JPEGStego.calculate_capacity(str(container))
    assert eligible_bits > 0
    JPEGStego.hide_dct(str(container), message, "jpeg-password", str(output))
    assert JPEGStego.extract_dct(str(output), "jpeg-password") == message
    with pytest.raises(ValueError):
        JPEGStego.extract_dct(str(output), "wrong")


def test_stego_capacity_is_exact_for_lsb(tmp_path):
    array = np.full((80, 80, 3), 128, dtype=np.uint8)
    container = tmp_path / "flat.png"
    Image.fromarray(array, "RGB").save(container)
    _, _, total_bits = sp.ImageProcessor.get_image_info(str(container))
    capacity_bits = sp.ImageProcessor.get_capacity_by_method(total_bits, "lsb")
    assert capacity_bits % 8 == 0
    capacity = capacity_bits // 8

    output = tmp_path / "flat_stego.png"
    payload = os.urandom(capacity)
    AdvancedStego.hide_lsb(str(container), payload, "p", str(output))
    assert AdvancedStego.extract_lsb(str(output), "p") == payload

    with pytest.raises(ValueError):
        AdvancedStego.hide_lsb(str(container), payload + b"x", "p", str(tmp_path / "too_big.png"))


def test_password_storage_is_atomic_and_keeps_iteration_metadata(tmp_path, monkeypatch):
    password_file = tmp_path / "password.json"
    monkeypatch.setattr(sp, "PASSWORD_FILE", str(password_file))
    salt, digest = sp.hash_password(PASSWORD, iterations=2000)
    sp.save_password(salt, digest, iterations=2000)
    assert sp.load_password() == (salt, digest)
    assert sp._load_password_iterations() == 2000
    assert not list(tmp_path.glob("*.tmp"))
    import json

    record = json.loads(password_file.read_text(encoding="utf-8"))
    assert record["kdf"] == "pbkdf2-hmac-sha256"
    assert record["iterations"] == 2000


def test_temporary_extraction_cleanup_and_binary_extension(tmp_path):
    temp_file = tmp_path / "extracted.tmp"
    temp_file.write_bytes(b"data")
    editor = object.__new__(SteganographyUltimatePro)
    editor.temp_extracted_file = str(temp_file)
    editor._discard_temporary_extraction()
    assert not temp_file.exists()
    assert editor.temp_extracted_file is None
    assert editor._guess_binary_extension(b"\x89PNG\r\n\x1a\nrest") == ".png"
    assert editor._guess_binary_extension(b"%PDF-1.7") == ".pdf"


def test_zip_type_refinement(tmp_path):
    docx = tmp_path / "sample.docx"
    with zipfile.ZipFile(docx, "w") as archive:
        archive.writestr("word/document.xml", "<w:document/>")
    assert sp.IBToolsTab._refine_zip_type(str(docx))[0] == ".docx"

    unknown = tmp_path / "sample.bin"
    with zipfile.ZipFile(unknown, "w") as archive:
        archive.writestr("data.txt", "hello")
    assert sp.IBToolsTab._refine_zip_type(str(unknown))[0] == ".zip"


def test_audio_cancel_progress_and_header_inspection(tmp_path):
    rng = np.random.default_rng(17)
    container = tmp_path / "cancel.wav"
    output = tmp_path / "cancel_stego.wav"
    with wave.open(str(container), "wb") as wav:
        wav.setnchannels(1)
        wav.setsampwidth(2)
        wav.setframerate(8000)
        wav.writeframes(rng.integers(-32768, 32767, size=10000, dtype=np.int16).tobytes())
    assert AudioStego.inspect_lsb_wav(str(container)) is None

    cancel = threading.Event()
    cancel.set()
    with pytest.raises(InterruptedError):
        AudioStego.hide_lsb_wav(
            str(container), b"must not be written", "password", str(output), cancel_event=cancel
        )
    assert not output.exists()
    assert [path.name for path in tmp_path.iterdir()] == ["cancel.wav"]
    with pytest.raises(InterruptedError):
        AudioStego.extract_lsb_wav(str(container), "password", cancel_event=cancel)

    progress = []
    AudioStego.hide_lsb_wav(
        str(container), b"cancel-test", "password", str(output),
        progress_callback=lambda value, message="": progress.append(value)
    )
    assert progress and progress[-1] == 100
    assert AudioStego.inspect_lsb_wav(str(output)) == len(b"cancel-test")
    assert AdvancedStego.inspect_lsb(str(container)) is None


def test_ui_queue_marshals_callbacks_into_main_loop():
    class FakeRoot:
        def __init__(self):
            self.scheduled = []

        def after(self, delay, callback):
            self.scheduled.append(callback)
            return len(self.scheduled)

    app = object.__new__(SteganographyUltimatePro)
    app._closing = False
    app._ui_queue = queue.Queue()
    app._ui_pump_id = None
    app.root = FakeRoot()
    calls = []
    assert app._post_to_ui(calls.append, "payload") is True
    assert calls == []  # worker must only enqueue, never touch Tk directly
    app._drain_ui_queue()
    assert calls == ["payload"]
    assert app.root.scheduled  # pump rescheduled itself
    app._closing = True
    assert app._post_to_ui(calls.append, "dropped") is False
    app._drain_ui_queue()
    assert calls == ["payload"]


def test_batch_worker_cancels_between_files_and_reports_on_ui_queue():
    app = object.__new__(sp.BatchProcessingUI)
    app.app = type("FakeApp", (), {"_closing": False})()
    app.batch_processor = sp.BatchProcessor(app.app)
    app.batch_processor.add_to_batch(["first", "second"], "hide", {})
    events = []
    app.app._post_to_ui = lambda callback, *args: callback(*args)
    app._batch_progress_ui = lambda *args: events.append(("progress", args))
    app._batch_task_finished_ui = lambda *args: events.append(("finished", args))
    app._finish_batch_ui = lambda *args: events.append(("done", args))
    cancel = threading.Event()
    processed = []

    def fake_hide(task, progress, event):
        processed.append(task["path"])
        progress(50, "half")
        event.set()
        return {"success": True}

    app.process_hide = fake_hide
    app._run_batch_worker("hide", cancel)
    assert processed == ["first"]
    assert [task["status"] for task in app.batch_processor.batch_queue] == ["completed", "pending"]
    assert events[-1][0] == "done"
    assert events[-1][1][1:] == (1, 0, True)


def test_batch_export_uses_actual_task_outcomes():
    app = object.__new__(sp.BatchProcessingUI)
    app._last_batch_operation = "hide"
    app._last_batch_tasks = [
        {"path": "first.png", "status": "failed", "error": "boom", "result": None},
        {"path": "second.png", "status": "completed", "result": {"output": "out.png", "method": "lsb"}},
        {"path": "third.png", "status": "cancelled", "error": "cancelled"},
        {"path": "fourth.png", "status": "pending"},
    ]
    export = app._build_batch_export()
    assert [item["status"] for item in export["files"]] == [
        "failed", "success", "cancelled", "pending"
    ]
    assert export["files"][0]["error"] == "boom"
    assert export["files"][1]["output"] == "out.png"
    assert export["operation_type"] == "hide"
    assert export["processed_files"] == 3
    assert export["success_count"] == 1
    assert export["fail_count"] == 1
    assert export["cancelled_count"] == 1
    assert export["pending_count"] == 1
    assert export["success_rate"] == pytest.approx(100 / 3)


def test_jpeg_dct_rejects_non_jpeg_extension_and_auto_extracts_jpeg(tmp_path):
    rng = np.random.default_rng(21)
    array = rng.integers(0, 256, size=(320, 320, 3), dtype=np.uint8)
    source = tmp_path / "source.jpg"
    Image.fromarray(array, "RGB").save(source, quality=95)
    payload = b"jpeg dispatch audit"

    with pytest.raises(ValueError, match="входные файлы \\.jpg"):
        sp.ImageProcessor.hide_data(
            str(tmp_path / "source.png"), payload, "password", str(tmp_path / "bad.jpg"),
            method="jpeg_dct"
        )
    with pytest.raises(ValueError, match="расширение \\.jpg"):
        sp.ImageProcessor.hide_data(
            str(source), payload, "password", str(tmp_path / "bad.png"), method="jpeg_dct"
        )

    output = tmp_path / "hidden.jpg"
    sp.ImageProcessor.hide_data(str(source), payload, "password", str(output), method="jpeg_dct")
    assert output.read_bytes()[:3] == b"\xff\xd8\xff"
    assert sp.ImageProcessor.extract_data(str(output), "password") == payload


def test_utf8_string_extraction_supports_multibyte_and_ascii():
    tab = object.__new__(sp.IBToolsTab)
    data = b"\x00hello\x00" + "привет".encode("utf-8") + b"\x00"
    assert tab._extract_utf8_strings(data, 2) == [(1, "hello"), (7, "привет")]


def test_full_extracted_strings_are_preserved_for_export():
    full = "A" * 150

    class FakeTree:
        def get_children(self):
            return ("item-1",)

        def item(self, item_id, option):
            assert item_id == "item-1" and option == "values"
            return ("0x00000010", full[:100], len(full))

    tab = object.__new__(sp.IBToolsTab)
    tab.strings_tree = FakeTree()
    tab._strings_full_by_item = {"item-1": full}
    values = tab.strings_tree.item("item-1", "values")
    assert tab._full_string_for_item("item-1", values) == full
    assert tab._all_extracted_strings_text() == f"0x00000010: {full}\n"


@pytest.mark.parametrize(
    "mode, raw_input, expected",
    [
        ("hex_decode", b"68656c6c6f", "hello"),
        ("url_decode", b"hello%20world", "hello world"),
        ("html_decode", b"&lt;b&gt;x&lt;/b&gt;", "<b>x</b>"),
        ("unicode_decode", b"\\u041f\\u0440\\u0438\\u0432\\u0435\\u0442", "Привет"),
        ("unicode_decode", "Привет".encode("utf-8"), "Привет"),
    ],
)
def test_file_input_text_decode_modes(tmp_path, mode, raw_input, expected):
    input_file = tmp_path / "input.txt"
    input_file.write_bytes(raw_input)

    class FakeVar:
        def __init__(self, value):
            self.value = value

        def get(self):
            return self.value

    class FakeOutput:
        def __init__(self):
            self.value = ""

        def config(self, **kwargs):
            pass

        def delete(self, *args):
            self.value = ""

        def insert(self, *args):
            self.value = args[-1]

        def get(self, *args):
            return self.value

    tab = object.__new__(sp.IBToolsTab)
    tab.enc_output = FakeOutput()
    tab.enc_mode = FakeVar(mode)
    tab.enc_file_path = FakeVar(str(input_file))
    tab.enc_stats_label = type("Stats", (), {"config": lambda self, **kwargs: None})()
    tab.app = type("App", (), {"show_toast": lambda self, message: None})()
    tab.convert_encoding()
    assert tab.enc_output.get() == expected


def test_exif_gps_ifd_is_read(tmp_path):
    image_path = tmp_path / "gps.jpg"
    exif = Image.Exif()
    exif[0x010F] = "AuditCam"
    exif[0x8825] = {1: "N", 2: (55.0, 45.0, 0.0), 3: "E", 4: (37.0, 37.0, 0.0)}
    Image.new("RGB", (32, 32), "red").save(image_path, exif=exif)

    tab = object.__new__(sp.IBToolsTab)
    metadata = tab._extract_metadata_core(str(image_path))
    assert metadata["exif"]["Make"] == "AuditCam"
    assert metadata["gps"]["latitude"] == pytest.approx(55.75)
    assert metadata["gps"]["longitude"] == pytest.approx(37.616667, abs=1e-6)


def test_office_metadata_xml_is_size_bounded(tmp_path):
    from xml.sax.saxutils import escape

    document = tmp_path / "bomb.docx"
    oversized = "<x>" + escape("A" * (sp.OFFICE_METADATA_MAX_XML_BYTES + 5000)) + "</x>"
    with zipfile.ZipFile(document, "w", zipfile.ZIP_DEFLATED) as archive:
        archive.writestr("docProps/core.xml", oversized)

    tab = object.__new__(sp.IBToolsTab)
    metadata = tab._extract_metadata_core(str(document))
    assert metadata["office"] == {}
    assert any("безопасный лимит" in warning for warning in metadata["warnings"])


def test_deep_carving_ignores_short_signatures_and_is_capped(monkeypatch):
    tab = object.__new__(sp.IBToolsTab)
    tab._carve_truncated = False
    noisy = b"BM" * 100_000 + b"\x89PNG\r\n\x1a\n"
    matches = tab._find_embedded_files(noisy)
    assert len(matches) == 1
    assert matches[0]["type"] == "PNG Image"
    assert tab._carve_truncated is False

    monkeypatch.setattr(sp, "CARVE_MAX_MATCHES", 3)
    matches = tab._find_embedded_files(b"%PDF" * 20)
    assert len(matches) == 3
    assert [item["offset"] for item in matches] == [4, 8, 12]
    assert tab._carve_truncated is True


def test_archive_listing_enforces_limits(tmp_path, monkeypatch):
    monkeypatch.setattr(sp, "ARCHIVE_MAX_ENTRIES", 3)
    zip_path = tmp_path / "many.zip"
    with zipfile.ZipFile(zip_path, "w") as archive:
        for index in range(4):
            archive.writestr(f"file-{index}.txt", b"x")
    with pytest.raises(ValueError, match="безопасный лимит"):
        sp.IBToolsTab._check_zip_listing_limits(str(zip_path))

    tar_path = tmp_path / "many.tar"
    with tarfile.open(tar_path, "w") as archive:
        for index in range(4):
            info = tarfile.TarInfo(f"file-{index}.txt")
            info.size = 1
            archive.addfile(info, io.BytesIO(b"x"))

    class FakeTree:
        def __init__(self):
            self.rows = []

        def delete(self, *items):
            self.rows.clear()

        def get_children(self):
            return ()

        def insert(self, *args, **kwargs):
            self.rows.append(kwargs["values"])

    tab = object.__new__(sp.IBToolsTab)
    tab.archive_tree = FakeTree()
    notice = tab._analyze_tar(str(tar_path))
    assert len(tab.archive_tree.rows) == 3
    assert notice and "3" in notice


def test_hybrid_location_avoids_network_without_explicit_opt_in(monkeypatch):
    monkeypatch.setattr(sp, "get_location_offline", lambda: ("Тест", "Страна"))
    if hasattr(sp.get_system_location_hybrid, "_cached_result"):
        delattr(sp.get_system_location_hybrid, "_cached_result")

    def unexpected_network_call(*args, **kwargs):
        raise AssertionError("Локация не должна обращаться к сети без согласия")

    monkeypatch.setattr(sp.socket, "create_connection", unexpected_network_call)
    monkeypatch.setattr(sp, "get_location_online", unexpected_network_call)
    city, country, method = sp.get_system_location_hybrid()
    assert (city, country) == ("Тест", "Страна")
    assert "офлайн" in method.lower()
