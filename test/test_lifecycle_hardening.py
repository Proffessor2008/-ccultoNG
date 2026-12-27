"""Регрессии жизненного цикла окна, настроек и сохранения результатов."""
import json
import types

import pytest

import stegoproexp as appmod
from stegoproexp import AnalysisTab, SteganographyUltimatePro


class DummyRoot:
    def __init__(self):
        self.geometry_value = "1200x800"
        self.geometry_calls = []

    def minsize(self):
        return (1000, 700)

    def winfo_screenwidth(self):
        return 1920

    def winfo_screenheight(self):
        return 1080

    def geometry(self, value=None):
        if value is None:
            return self.geometry_value
        self.geometry_calls.append(value)
        self.geometry_value = value


class DummyVar:
    def __init__(self, value):
        self.value = value

    def get(self):
        return self.value


class DummyLog:
    def __init__(self):
        self.entries = []

    def add_entry(self, *args, **kwargs):
        self.entries.append((args, kwargs))


def geometry_app(raw):
    app = SteganographyUltimatePro.__new__(SteganographyUltimatePro)
    app.settings = {"window_size": raw}
    app.root = DummyRoot()
    return app


def test_off_screen_geometry_is_clamped():
    app = geometry_app("1200x800+5000+5000")
    app._restore_window_geometry()
    assert app.root.geometry_calls == ["1200x800+720+280"]


def test_oversized_geometry_is_clamped_to_screen():
    app = geometry_app("5000x20000+10-5")
    app._restore_window_geometry()
    assert app.root.geometry_calls == ["1920x1000+0+75"]


def test_negative_tk_offset_is_interpreted_from_right_edge():
    app = geometry_app("1200x800-50+100")
    app._restore_window_geometry()
    assert app.root.geometry_calls == ["1200x800+670+100"]


def test_geometry_stays_inside_minimum_window_size():
    app = geometry_app("100x50+100+100")
    app._restore_window_geometry()
    assert app.root.geometry_calls == ["1000x700+100+100"]


def test_invalid_geometry_is_ignored():
    for raw in ("evil", "1200x800+abc", "1200x800+1+2+3", None, 42):
        app = geometry_app(raw)
        app._restore_window_geometry()
        assert app.root.geometry_calls == []


def test_load_settings_recovers_from_non_object_json(tmp_path, monkeypatch):
    settings_file = tmp_path / "settings.json"
    settings_file.write_text("[1, 2, 3]", encoding="utf-8")
    monkeypatch.setitem(appmod.CONFIG, "SETTINGS_FILE", str(settings_file))
    app = SteganographyUltimatePro.__new__(SteganographyUltimatePro)
    loaded = app.load_settings()
    assert isinstance(loaded, dict)
    assert loaded["window_size"] == "1200x800"
    assert loaded["theme"] == "Тёмная"


def test_load_settings_merges_new_defaults(tmp_path, monkeypatch):
    settings_file = tmp_path / "settings.json"
    settings_file.write_text(json.dumps({"theme": "Светлая"}), encoding="utf-8")
    monkeypatch.setitem(appmod.CONFIG, "SETTINGS_FILE", str(settings_file))
    app = SteganographyUltimatePro.__new__(SteganographyUltimatePro)
    loaded = app.load_settings()
    assert loaded["theme"] == "Светлая"
    assert "confirm_before_exit" in loaded
    assert "window_size" in loaded


def test_save_settings_is_valid_and_atomic(tmp_path, monkeypatch):
    settings_file = tmp_path / "settings.json"
    monkeypatch.setitem(appmod.CONFIG, "SETTINGS_FILE", str(settings_file))
    app = SteganographyUltimatePro.__new__(SteganographyUltimatePro)
    app.theme_manager = types.SimpleNamespace(current_theme="Тёмная")
    app.method_var = DummyVar("lsb")
    app.data_type = DummyVar("text")
    app.compression_level = DummyVar(9)
    app.root = DummyRoot()
    app.last_open_dir = str(tmp_path)
    app.last_save_dir = str(tmp_path)
    app.settings = {"show_tips": False}
    app.save_settings()
    saved = json.loads(settings_file.read_text(encoding="utf-8"))
    assert saved["show_tips"] is False
    assert saved["window_size"] == "1200x800"
    assert not list(tmp_path.glob(".occultong-*.tmp"))


def test_analysis_active_clears_finished_thread_reference():
    tab = AnalysisTab.__new__(AnalysisTab)

    class DeadThread:
        def is_alive(self):
            return False

    tab.analysis_thread = DeadThread()
    assert tab._analysis_active() is False
    assert tab.analysis_thread is None

    class LiveThread:
        def is_alive(self):
            return True

    tab.analysis_thread = LiveThread()
    assert tab._analysis_active() is True


def test_save_extracted_text_preserves_line_endings(tmp_path, monkeypatch):
    output = tmp_path / "result.txt"
    app = SteganographyUltimatePro.__new__(SteganographyUltimatePro)
    app.current_extracted = ("text", "строка 1\nстрока 2\n")
    app.last_save_dir = str(tmp_path)
    app.log_manager = DummyLog()
    infos = []
    monkeypatch.setattr(appmod.filedialog, "asksaveasfilename", lambda **kwargs: str(output))
    monkeypatch.setattr(appmod.messagebox, "showinfo", lambda *args: infos.append(args))
    monkeypatch.setattr(appmod.messagebox, "showerror", lambda *args: pytest.fail("unexpected error"))
    app.save_extracted()
    assert output.read_bytes() == "строка 1\nстрока 2\n".encode("utf-8")
    assert infos
    assert app.log_manager.entries[-1][0][1] == "success"


def test_save_extracted_text_error_is_reported_without_traceback(monkeypatch, tmp_path):
    app = SteganographyUltimatePro.__new__(SteganographyUltimatePro)
    app.current_extracted = ("text", "данные")
    app.last_save_dir = str(tmp_path)
    app.log_manager = DummyLog()
    errors = []
    monkeypatch.setattr(appmod.filedialog, "asksaveasfilename", lambda **kwargs: str(tmp_path / "x.txt"))
    monkeypatch.setattr(appmod.messagebox, "showinfo", lambda *args: pytest.fail("unexpected info"))
    monkeypatch.setattr(appmod.messagebox, "showerror", lambda *args: errors.append(args))

    def fail_write(*args, **kwargs):
        raise OSError("диск недоступен")

    monkeypatch.setattr(appmod, "_atomic_write_bytes", fail_write)
    app.save_extracted()
    assert errors and "диск недоступен" in errors[0][1]
    assert app.log_manager.entries[-1][0][1] == "error"
