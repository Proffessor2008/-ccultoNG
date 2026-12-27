"""Регрессии фонового шифрования: UI-поток свободен, старые секреты очищаются."""
import queue
import threading
import time
import types

import pytest

import stegoproexp as appmod
from stegoproexp import EncryptionManager, SteganographyUltimatePro


class DummyVar:
    def __init__(self, value=""):
        self.value = value

    def get(self):
        return self.value

    def set(self, value):
        self.value = value


class DummyText:
    def __init__(self, value=""):
        self.value = value
        self.state = "normal"

    def get(self, *_args):
        return self.value

    def delete(self, *_args):
        self.value = ""

    def insert(self, _index, value):
        self.value = value

    def config(self, **kwargs):
        if "state" in kwargs:
            self.state = kwargs["state"]


class DummyLog:
    def __init__(self):
        self.entries = []

    def add_entry(self, *args, **kwargs):
        self.entries.append((args, kwargs))


def make_app():
    app = SteganographyUltimatePro.__new__(SteganographyUltimatePro)
    app._closing = False
    app._ui_queue = queue.Queue()
    app._crypto_in_progress = False
    app._crypto_thread = None
    app.log_manager = DummyLog()
    app.show_toast = lambda *_a, **_k: None
    app.encrypt_algorithm = DummyVar("aes_256_gcm")
    app.encrypt_data_type = DummyVar("text")
    app.encrypt_text_input = DummyText("секрет")
    app.encrypt_file_path = DummyVar("")
    app.encrypt_password = DummyVar("correct horse battery")
    app.encrypt_result = DummyText()
    app.decrypt_input = DummyText("")
    app.decrypt_password = DummyVar("")
    app.decrypt_result = DummyText("")
    app.decrypt_result_data = None
    app.decrypt_result_type = None
    return app


def pump_until_done(app, timeout=10.0):
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        while True:
            try:
                callback, args = app._ui_queue.get_nowait()
            except queue.Empty:
                break
            callback(*args)
        if app._crypto_thread is None and app._ui_queue.empty():
            return
        time.sleep(0.01)
    raise AssertionError("Фоновая криптографическая операция не завершилась")


def test_encrypt_runs_in_background_and_posts_result(monkeypatch):
    app = make_app()
    # Убеждаемся, что вычисление действительно идёт не в вызывающем потоке.
    caller_thread = threading.get_ident()
    seen_threads = []
    original = EncryptionManager.encrypt_aes_gcm

    def tracked(data, password):
        seen_threads.append(threading.get_ident())
        return original(data, password)

    monkeypatch.setattr(EncryptionManager, "encrypt_aes_gcm", staticmethod(tracked))
    app._start_encryption()
    assert app._crypto_in_progress is True
    assert app.encrypt_result.get() == ""  # результат ещё не подставлен синхронно
    pump_until_done(app)
    assert seen_threads and seen_threads[0] != caller_thread
    assert app._crypto_in_progress is False
    data = EncryptionManager.deserialize_encrypted_data(app.encrypt_result.get())
    assert EncryptionManager.decrypt_aes_gcm(data, app.encrypt_password.get()) == "секрет".encode("utf-8")


def test_encryption_error_restores_busy_flag(monkeypatch):
    app = make_app()
    app.encrypt_password = DummyVar("short")
    errors = []
    monkeypatch.setattr(appmod.messagebox, "showerror", lambda *args: errors.append(args))
    app._start_encryption()
    pump_until_done(app)
    assert app._crypto_in_progress is False
    assert app.encrypt_result.get() == ""
    assert errors


def test_decrypt_clears_previous_secret_before_worker(monkeypatch):
    app = make_app()
    errors = []
    monkeypatch.setattr(appmod.messagebox, "showerror", lambda *args: errors.append(args))
    encrypted = EncryptionManager.serialize_encrypted_data(
        EncryptionManager.encrypt_aes_gcm(b"old secret", "password-one")
    )
    app.decrypt_input = DummyText(encrypted)
    app.decrypt_password = DummyVar("wrong password")
    app.decrypt_result = DummyText("old secret")
    app.decrypt_result_data = b"old secret"
    app.decrypt_result_type = "text"
    app._start_decryption()
    # Секрет исчезает сразу, не дожидаясь фонового PBKDF2 и обработки ошибки.
    assert app.decrypt_result_data is None
    assert app.decrypt_result.get() == ""
    pump_until_done(app)
    assert app.decrypt_result_data is None
    assert errors


def test_decrypt_success_populates_secret(monkeypatch):
    app = make_app()
    monkeypatch.setattr(appmod.messagebox, "showerror", lambda *args, **kwargs: pytest.fail("unexpected error"))
    encrypted = EncryptionManager.serialize_encrypted_data(
        EncryptionManager.encrypt_aes_gcm(b"new secret", "password-one")
    )
    app.decrypt_input = DummyText(encrypted)
    app.decrypt_password = DummyVar("password-one")
    app._start_decryption()
    pump_until_done(app)
    assert app.decrypt_result_data == b"new secret"
    assert app.decrypt_result.get() == "new secret"
    assert app.decrypt_result_type == "text"


def test_busy_guard_does_not_start_second_worker(monkeypatch):
    app = make_app()
    warnings = []
    monkeypatch.setattr(appmod.messagebox, "showwarning", lambda *args: warnings.append(args))
    app._crypto_in_progress = True
    app._start_encryption()
    assert app._crypto_thread is None
    assert warnings
