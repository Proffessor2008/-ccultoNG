"""Регрессии модальных окон, очистки старых результатов и временных файлов."""
import os
import time

import stegoproexp as appmod
from stegoproexp import SteganographyUltimatePro


class DummyVar:
    def __init__(self, value=""):
        self.value = value

    def set(self, value):
        self.value = value


class DummyWidget:
    def __init__(self):
        self.state = "normal"
        self.deleted = False

    def config(self, **kwargs):
        if "state" in kwargs:
            self.state = kwargs["state"]

    def delete(self, *args):
        self.deleted = True


class DummyDialog:
    def __init__(self):
        self.protocols = {}
        self.bindings = {}
        self.grabbed = False
        self.focused = False

    def protocol(self, name, callback):
        self.protocols[name] = callback

    def bind(self, sequence, callback):
        self.bindings[sequence] = callback

    def grab_set(self):
        self.grabbed = True

    def focus_set(self):
        self.focused = True


def test_modal_dialog_closes_on_escape_and_returns_break():
    dialog = DummyDialog()
    closed = []
    appmod._make_modal(dialog, lambda: closed.append("closed"))
    assert dialog.grabbed and dialog.focused
    assert dialog.protocols["WM_DELETE_WINDOW"]() is None
    assert dialog.bindings["<Escape>"](None) == "break"
    assert closed == ["closed", "closed"]


def test_clear_extracted_result_removes_secret_and_old_temp(tmp_path):
    app = SteganographyUltimatePro.__new__(SteganographyUltimatePro)
    old_temp = tmp_path / "old.bin"
    old_temp.write_bytes(b"secret")
    app.current_extracted = ("text", "секрет")
    app.last_extracted_hash = "abc"
    app._pending_temp_extraction = str(old_temp)
    app.result_text = DummyWidget()
    app.copy_button = DummyWidget()
    app.save_button = DummyWidget()
    app.copy_hash_button = DummyWidget()
    app.open_file_button = DummyWidget()
    app.extract_stego_password = DummyVar("old-password")

    app._clear_extracted_result(clear_password=True)

    assert app.current_extracted is None
    assert app.last_extracted_hash is None
    assert app.result_text.deleted and app.result_text.state == "disabled"
    for name in ("copy_button", "save_button", "copy_hash_button", "open_file_button"):
        assert getattr(app, name).state == "disabled"
    assert app.extract_stego_password.value == ""
    assert not old_temp.exists()


def test_secure_temp_directory_and_stale_cleanup(tmp_path, monkeypatch):
    monkeypatch.setenv("OCCULTO_USER_DATA_DIR", str(tmp_path))
    temp_dir = appmod._secure_temp_directory()
    assert temp_dir == str(tmp_path / "tmp")
    old = tmp_path / "tmp" / "old.bin"
    fresh = tmp_path / "tmp" / "fresh.bin"
    old.write_bytes(b"old")
    fresh.write_bytes(b"fresh")
    os.utime(old, (time.time() - 7200, time.time() - 7200))

    appmod._cleanup_stale_temp_files(max_age_seconds=3600)

    assert not old.exists()
    assert fresh.exists()
