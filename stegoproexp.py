import base64
import csv
import hashlib
import hmac
import html
import importlib.util
import json
import locale
import math
import mimetypes
import os
import platform
import queue
import re
import secrets
import shutil
import socket
import string
import struct
import subprocess
import sys
import tempfile
import threading
import time
import tkinter as tk
import traceback
import urllib.error
import urllib.parse
import urllib.request
import wave
import webbrowser
import zipfile
import zlib
from datetime import datetime
from io import BytesIO
from tkinter import ttk, filedialog, messagebox, scrolledtext, simpledialog
from typing import List, Tuple, Dict, Any, Optional

import cv2
import matplotlib
import matplotlib.pyplot as plt
import numba
import numpy as np
from Crypto.Cipher import AES, ChaCha20, ChaCha20_Poly1305
from Crypto.Hash import SHA256
from Crypto.Protocol.KDF import PBKDF2
from Crypto.Random import get_random_bytes
from Crypto.Util.Padding import pad, unpad
from PIL import Image
from PIL import ImageTk
from scipy import ndimage
from scipy.fftpack import dct, idct
from scipy.stats import binomtest, kurtosis, skew, normaltest, chi2 as chi2_distribution
from tkinterdnd2 import DND_FILES, TkinterDnD

matplotlib.use('TkAgg')
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg
from matplotlib.figure import Figure

# ───────────────────────────────────────────────
# 🎨 ГЛОБАЛЬНЫЕ НАСТРОЙКИ (УЛУЧШЕННЫЕ)
# ───────────────────────────────────────────────
VERSION = "3.0.0"
AUTHOR = "MustaNG"
BUILD_DATE = time.strftime("%Y-%m-%d")

# Константы для LSB-метода
HEADER_SIZE_BITS = 32  # Размер заголовка (биты)
PROGRESS_UPDATE_INTERVAL = 1000  # Частота обновления прогресса (биты)
MIN_DATA_LEN = 8  # Минимальный размер данных (биты)
MAX_DATA_LEN = 100 * 1024 * 1024 * 8  # Максимальный размер данных (100 МБ в битах)


def _atomic_write_bytes(path: str, data: bytes) -> None:
    """Записывает файл рядом с целью и подменяет её только после полной записи."""
    target = os.path.abspath(path)
    directory = os.path.dirname(target) or os.curdir
    os.makedirs(directory, exist_ok=True)
    fd, temp_path = tempfile.mkstemp(prefix=".occultong-", suffix=".tmp", dir=directory)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(data)
            stream.flush()
            try:
                os.fsync(stream.fileno())
            except OSError:
                pass
        os.replace(temp_path, target)
    finally:
        try:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
        except OSError:
            pass


def _make_modal(dialog: tk.Toplevel, close_callback=None) -> None:
    """Делает Toplevel модальным и закрываемым клавишей Escape/крестиком."""
    close = close_callback or dialog.destroy

    def on_escape(_event=None):
        close()
        return "break"

    dialog.protocol("WM_DELETE_WINDOW", close)
    dialog.bind("<Escape>", on_escape)
    dialog.grab_set()
    try:
        dialog.focus_set()
    except tk.TclError:
        pass


THEMES = {
    "Тёмная": {
        "name": "Тёмная",
        "bg": "#0B1220",
        "fg": "#E6EDF6",
        "accent": "#4C8DFF",
        "accent_hover": "#6AA8FF",
        "accent_pressed": "#3B7CF2",
        "secondary": "#111827",
        "success": "#3FDA87",
        "error": "#FF6B6B",
        "warning": "#F0B23E",
        "card": "#0E1726",
        "border": "#253044",
        "text": "#E6EDF6",
        "text_secondary": "#94A3B8",
        "disabled": "#55637A",
        "scrollbar": "#243244",
        "highlight": "#1C273A",
        "shadow": "#000000",
        "radius": 12,
        "padding": 12,
        "border_width": 1,
        "animation_speed": 0.1
    },
    "Светлая": {
        "name": "Светлая",
        "bg": "#F7F9FC",
        "fg": "#0F172A",
        "accent": "#2563EB",
        "accent_hover": "#3B82F6",
        "accent_pressed": "#1D4ED8",
        "secondary": "#FFFFFF",
        "success": "#16A34A",
        "error": "#DC2626",
        "warning": "#D97706",
        "card": "#FFFFFF",
        "border": "#E2E8F0",
        "text": "#0F172A",
        "text_secondary": "#64748B",
        "disabled": "#A3AEC2",
        "scrollbar": "#CBD5E1",
        "highlight": "#E8F1FF",
        "shadow": "#DDE3EC",
        "radius": 12,
        "padding": 12,
        "border_width": 1,
        "animation_speed": 0.1
    },
    "Космос": {
        "name": "Космос",
        "bg": "#0B1020",
        "fg": "#CDE7FF",
        "accent": "#7C3AED",
        "accent_hover": "#9D5CFF",
        "accent_pressed": "#6D28D9",
        "secondary": "#11162A",
        "success": "#22D3EE",
        "error": "#FB7185",
        "warning": "#FBBF24",
        "card": "#0F1530",
        "border": "#232B47",
        "text": "#D7EEFF",
        "text_secondary": "#8393B2",
        "disabled": "#3B4470",
        "scrollbar": "#1C2446",
        "highlight": "#1A2142",
        "shadow": "#000000",
        "radius": 12,
        "padding": 12,
        "border_width": 1,
        "animation_speed": 0.1
    },
    "Океан": {
        "name": "Океан",
        "bg": "#021A2E",
        "fg": "#CDEBFF",
        "accent": "#0EA5E9",
        "accent_hover": "#38BDF8",
        "accent_pressed": "#0284C7",
        "secondary": "#03243F",
        "success": "#34D399",
        "error": "#F87171",
        "warning": "#F59E0B",
        "card": "#062B4A",
        "border": "#0B3B63",
        "text": "#CDEBFF",
        "text_secondary": "#8DB8D6",
        "disabled": "#2A5877",
        "scrollbar": "#0D3355",
        "highlight": "#0A2F54",
        "shadow": "#000000",
        "radius": 12,
        "padding": 12,
        "border_width": 1,
        "animation_speed": 0.1
    },
    "Лес": {
        "name": "Лес",
        "bg": "#0D1A11",
        "fg": "#D6F5DE",
        "accent": "#22C55E",
        "accent_hover": "#4ADE80",
        "accent_pressed": "#16A34A",
        "secondary": "#102418",
        "success": "#84CC16",
        "error": "#EF4444",
        "warning": "#F59E0B",
        "card": "#0F2616",
        "border": "#224A2F",
        "text": "#D8F7E0",
        "text_secondary": "#91C3A2",
        "disabled": "#416D54",
        "scrollbar": "#1B3A2A",
        "highlight": "#12301E",
        "shadow": "#000000",
        "radius": 12,
        "padding": 12,
        "border_width": 1,
        "animation_speed": 0.1
    },
    "Ночная Неонка": {
        "name": "Ночная Неонка",
        "bg": "#0D0B21",
        "fg": "#F7F7FF",
        "accent": "#FF2EA8",
        "accent_hover": "#FF64C3",
        "accent_pressed": "#DB158E",
        "secondary": "#1B1841",
        "success": "#00E6A8",
        "error": "#FF5A7A",
        "warning": "#FFD166",
        "card": "#221E56",
        "border": "#3B3784",
        "text": "#F7F7FF",
        "text_secondary": "#C8C8F0",
        "disabled": "#6A67B2",
        "scrollbar": "#2B2770",
        "highlight": "#2A2671",
        "shadow": "#000000",
        "radius": 14,
        "padding": 14,
        "border_width": 1,
        "animation_speed": 0.05
    },
    "Солнечный Закат": {
        "name": "Солнечный Закат",
        "bg": "#FFF9F4",
        "fg": "#1F2937",
        "accent": "#FB6A63",
        "accent_hover": "#FF8B85",
        "accent_pressed": "#E1544E",
        "secondary": "#FFFFFF",
        "success": "#10B981",
        "error": "#EF4444",
        "warning": "#F59E0B",
        "card": "#FFFFFF",
        "border": "#EAD7CC",
        "text": "#1F2937",
        "text_secondary": "#6B7280",
        "disabled": "#B8BDC7",
        "scrollbar": "#E5D7CD",
        "highlight": "#FFEDE6",
        "shadow": "#EAD7CC",
        "radius": 12,
        "padding": 12,
        "border_width": 1,
        "animation_speed": 0.1
    },
    "Киберпанк": {
        "name": "Киберпанк",
        "bg": "#0A0A0A",
        "fg": "#00FF41",
        "accent": "#FF00FF",
        "accent_hover": "#FF33FF",
        "accent_pressed": "#CC00CC",
        "secondary": "#1A1A1A",
        "success": "#00FF41",
        "error": "#FF3333",
        "warning": "#FFFF00",
        "card": "#151515",
        "border": "#333333",
        "text": "#E0E0E0",
        "text_secondary": "#808080",
        "disabled": "#555555",
        "scrollbar": "#222222",
        "highlight": "#2A2A2A",
        "shadow": "#000000",
        "radius": 8,
        "padding": 10,
        "border_width": 2,
        "animation_speed": 0.05
    },
    "Матовый": {
        "name": "Матовый",
        "bg": "#2D3748",
        "fg": "#E2E8F0",
        "accent": "#4299E1",
        "accent_hover": "#63B3ED",
        "accent_pressed": "#3182CE",
        "secondary": "#4A5568",
        "success": "#68D391",
        "error": "#FC8181",
        "warning": "#F6E05E",
        "card": "#2D3748",
        "border": "#4A5568",
        "text": "#E2E8F0",
        "text_secondary": "#A0AEC0",
        "disabled": "#718096",
        "scrollbar": "#4A5568",
        "highlight": "#374151",
        "shadow": "#1A202C",
        "radius": 6,
        "padding": 8,
        "border_width": 1,
        "animation_speed": 0.2
    }
}

SUPPORTED_FORMATS = [
    ("Все поддерживаемые форматы", "*.png *.bmp *.tiff *.tga *.jpg *.jpeg *.wav"),
    ("Изображения PNG", "*.png"),
    ("Изображения BMP", "*.bmp"),
    ("Изображения TIFF", "*.tiff *.tif"),
    ("Изображения TGA", "*.tga"),
    ("Изображения JPG/JPEG", "*.jpg *.jpeg"),
    ("Аудио WAV", "*.wav"),
    ("Все файлы", "*.*")
]

STEGANO_METHODS = {
    "lsb": "Классический LSB (Макс. вместимость)",
    "noise": "Adaptive-Noise (Баланс вместимости/скрытности)",
    "aelsb": "Adaptive-Edge-LSB + Hamming (Устойчивость к ошибкам)",
    "hill": "HILL-CA LSB Matching (Макс. скрытность)",
    "audio_lsb": "WAV LSB (Аудио-WAV контейнеры)",
    "jpeg_dct": "JPEG DCT"
}

SETTINGS_FILE = "stego_settings_pro.json"
HISTORY_FILE = "stego_history_pro.json"
MAX_HISTORY = 20
MAX_FILE_SIZE_MB = 100

CONFIG = {
    "MAX_FILE_SIZE_MB": MAX_FILE_SIZE_MB,
    "SETTINGS_FILE": SETTINGS_FILE,
    "HISTORY_FILE": HISTORY_FILE,
    "AUTO_SAVE_INTERVAL": 300,  # Автосохранение каждые 5 минут
    "ANIMATION_SPEED": 0.2,
    "TOAST_DURATION": 3000,
    "MAX_UNDO_HISTORY": 5
}


# ───────────────────────────────────────────────
# 🛠️ УТИЛИТЫ
# ───────────────────────────────────────────────
class Utils:
    @staticmethod
    def safe_int(s: str, fallback: int = 0) -> int:
        try:
            return int(s)
        except (ValueError, TypeError):
            return fallback

    @staticmethod
    def truncate_path(path: str, max_len: int = 40) -> str:
        if len(path) <= max_len:
            return path
        return "..." + path[-(max_len - 3):]

    @staticmethod
    def format_size(size_bytes: int) -> str:
        if size_bytes < 0:
            return "0 B"
        for unit in ['B', 'KB', 'MB', 'GB']:
            if size_bytes < 1024.0:
                return f"{size_bytes:.2f} {unit}"
            size_bytes /= 1024.0
        return f"{size_bytes:.2f} TB"

    @staticmethod
    def is_supported_container(path: str) -> bool:
        ext = os.path.splitext(path)[1].lower()
        if ext == '.wav':
            try:
                with wave.open(path, 'rb'):
                    return True
            except Exception:
                return False
        try:
            with Image.open(path) as img:
                img.verify()
            return True
        except Exception:
            return False

    @staticmethod
    def get_file_checksum(file_path: str) -> str:
        hash_sha256 = hashlib.sha256()
        with open(file_path, "rb") as f:
            for chunk in iter(lambda: f.read(4096), b""):
                hash_sha256.update(chunk)
        return hash_sha256.hexdigest()

    @staticmethod
    def get_free_space_mb(path: str) -> float:
        """Получает свободное место на диске в МБ"""
        try:
            if os.name == 'nt':  # Windows
                import ctypes
                free_bytes = ctypes.c_ulonglong(0)
                ctypes.windll.kernel32.GetDiskFreeSpaceExW(
                    ctypes.c_wchar_p(path),
                    ctypes.pointer(free_bytes),
                    None,
                    None
                )
                return free_bytes.value / (1024 * 1024)
            else:  # Unix
                statvfs = os.statvfs(path)
                return (statvfs.f_frsize * statvfs.f_bavail) / (1024 * 1024)
        except Exception:
            return float('inf')  # Если не удалось определить, считаем, что места достаточно

    @staticmethod
    def check_file_signature(file_path: str, expected_signatures: List[bytes]) -> bool:
        """Проверяет сигнатуру файла"""
        try:
            with open(file_path, 'rb') as f:
                header = f.read(8)
                return any(header.startswith(sig) for sig in expected_signatures)
        except Exception:
            return False

    @staticmethod
    def calculate_brightness(color: str) -> float:
        """Рассчитывает яркость цвета по формуле WCAG"""
        color = color.lstrip('#')
        r, g, b = tuple(int(color[i:i + 2], 16) for i in (0, 2, 4))

        # sRGB to linear RGB
        def srgb_to_linear(c):
            c = c / 255.0
            if c <= 0.03928:
                return c / 12.92
            else:
                return ((c + 0.055) / 1.055) ** 2.4

        r_lin = srgb_to_linear(r)
        g_lin = srgb_to_linear(g)
        b_lin = srgb_to_linear(b)
        # Relative luminance
        L = 0.2126 * r_lin + 0.7152 * g_lin + 0.0722 * b_lin
        return L

    @staticmethod
    def get_contrast_ratio(color1: str, color2: str) -> float:
        """Рассчитывает коэффициент контраста между двумя цветами"""
        L1 = Utils.calculate_brightness(color1)
        L2 = Utils.calculate_brightness(color2)
        if L1 > L2:
            return (L1 + 0.05) / (L2 + 0.05)
        else:
            return (L2 + 0.05) / (L1 + 0.05)

    @staticmethod
    def open_in_file_manager(path: str) -> None:
        """Открывает файл или папку в системном проводнике."""
        try:
            if os.path.isfile(path):
                directory = os.path.dirname(path) or "."
            else:
                directory = path or "."
            if sys.platform.startswith('darwin'):
                subprocess.call(['open', directory])
            elif os.name == 'nt':
                os.startfile(directory)
            else:
                subprocess.call(['xdg-open', directory])
        except Exception as e:
            print(f"Не удалось открыть проводник: {e}")

    @staticmethod
    def open_in_default_app(path: str) -> None:
        """Открывает файл в приложении по умолчанию."""
        try:
            if sys.platform.startswith('darwin'):
                subprocess.call(['open', path])
            elif os.name == 'nt':
                os.startfile(path)
            else:
                subprocess.call(['xdg-open', path])
        except Exception as e:
            print(f"Не удалось открыть файл: {e}")

    @staticmethod
    def get_file_info(path: str) -> dict:
        """Получает расширенную информацию о файле"""
        try:
            stat = os.stat(path)
            size = stat.st_size
            created = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(stat.st_ctime))
            modified = time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(stat.st_mtime))
            ext = os.path.splitext(path)[1].lower()

            info = {
                "name": os.path.basename(path),
                "size": size,
                "size_formatted": Utils.format_size(size),
                "created": created,
                "modified": modified,
                "extension": ext,
                "type": "unknown"
            }

            if ext in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tga']:
                info["type"] = "image"
                try:
                    with Image.open(path) as img:
                        info["dimensions"] = f"{img.width}x{img.height}"
                        info["mode"] = img.mode
                except:
                    pass
            elif ext == '.wav':
                info["type"] = "audio"
                try:
                    with wave.open(path, 'rb') as wav:
                        info["channels"] = wav.getnchannels()
                        info["sample_rate"] = wav.getframerate()
                        info["frames"] = wav.getnframes()
                        duration = wav.getnframes() / wav.getframerate()
                        info["duration"] = f"{int(duration // 60)}:{int(duration % 60):02d}"
                except:
                    pass
            else:
                info["type"] = "file"

            return info
        except Exception as e:
            return {"error": str(e)}

    @staticmethod
    def create_backup(file_path: str, max_backups: int = 5) -> str:
        """Создает резервную копию файла"""
        try:
            if not os.path.exists(file_path):
                return ""

            backup_dir = os.path.join(os.path.dirname(file_path), "backups")
            os.makedirs(backup_dir, exist_ok=True)

            filename = os.path.basename(file_path)
            name, ext = os.path.splitext(filename)

            # Удаляем старые бэкапы если их больше max_backups
            backup_files = [f for f in os.listdir(backup_dir) if f.startswith(name + "_backup_")]
            backup_files.sort(reverse=True)  # Сортируем по убыванию

            if len(backup_files) >= max_backups:
                for old_backup in backup_files[max_backups - 1:]:
                    os.remove(os.path.join(backup_dir, old_backup))

            # Создаем новое имя для бэкапа
            timestamp = time.strftime("%Y%m%d_%H%M%S")
            backup_name = f"{name}_backup_{timestamp}{ext}"
            backup_path = os.path.join(backup_dir, backup_name)

            # Копируем файл
            shutil.copy2(file_path, backup_path)
            return backup_path
        except Exception as e:
            print(f"Ошибка создания бэкапа: {e}")
            return ""

    @staticmethod
    def get_system_info() -> dict:
        """Получает информацию о системе"""
        import platform
        return {
            "platform": platform.system(),
            "platform_version": platform.version(),
            "architecture": platform.machine(),
            "processor": platform.processor(),
            "python_version": platform.python_version(),
            "working_directory": os.getcwd(),
            "home_directory": os.path.expanduser("~")
        }


# ───────────────────────────────────────────────
# 🛈 КЛАСС ПОДСКАЗОК (TOOLTIP)
# ───────────────────────────────────────────────
class ToolTip:
    def __init__(self, widget, text, bg="#333333", fg="#ffffff", delay=500, follow_mouse=True):
        self.widget = widget
        self.text = text
        self.delay = delay
        self.bg = bg
        self.fg = fg
        self.follow_mouse = follow_mouse
        self.tipwindow = None
        self._after_id = None
        self._mouse_x = 0
        self._mouse_y = 0

        self.widget.bind("<Enter>", self._schedule, add="+")
        self.widget.bind("<Leave>", self._unschedule, add="+")
        self.widget.bind("<Button-1>", self._unschedule, add="+")
        if follow_mouse:
            self.widget.bind("<Motion>", self._update_position, add="+")

    def _schedule(self, event=None):
        if event:
            self._mouse_x = event.x_root
            self._mouse_y = event.y_root
        self._after_id = self.widget.after(self.delay, self._show)

    def _unschedule(self, event=None):
        if self._after_id:
            self.widget.after_cancel(self._after_id)
            self._after_id = None
        self._hide()

    def _update_position(self, event):
        self._mouse_x = event.x_root
        self._mouse_y = event.y_root
        if self.tipwindow:
            self._update_tip_position()

    def _update_tip_position(self):
        if self.tipwindow:
            x = self._mouse_x + 20
            y = self._mouse_y + 10
            self.tipwindow.wm_geometry(f"+{x}+{y}")

    def _show(self):
        if self.tipwindow or not self.text:
            return

        if self.follow_mouse:
            x = self._mouse_x + 20
            y = self._mouse_y + 10
        else:
            x = self.widget.winfo_rootx() + 20
            y = self.widget.winfo_rooty() + self.widget.winfo_height() + 5

        self.tipwindow = tw = tk.Toplevel(self.widget)
        tw.wm_overrideredirect(True)
        tw.attributes("-topmost", True)

        # Создаем фрейм с закругленными углами (эмуляция)
        frame = tk.Frame(tw, background=self.bg, padx=1, pady=1)
        frame.pack(fill="both", expand=True)

        label = tk.Label(frame, text=self.text, justify=tk.LEFT,
                         background=self.bg, foreground=self.fg,
                         relief=tk.FLAT, font=("Segoe UI", 9),
                         padx=8, pady=6)
        label.pack(fill="both", expand=True)

        tw.wm_geometry(f"+{x}+{y}")

        # Добавляем тень (эмуляция)
        tw.attributes("-alpha", 0.95)

    def _hide(self):
        tw = self.tipwindow
        if tw:
            tw.destroy()
            self.tipwindow = None


# ───────────────────────────────────────────────
# 🎨 КЛАСС ДЛЯ РАБОТЫ С ТЕМАМИ
# ───────────────────────────────────────────────
class ThemeManager:
    def __init__(self, root: tk.Tk):
        self.root = root
        self.style = ttk.Style()
        self.current_theme = "Тёмная"
        self.colors = THEMES[self.current_theme]
        self.animations = {}

    def set_theme(self, theme_name: str) -> None:
        if theme_name not in THEMES:
            theme_name = "Тёмная"
        self.current_theme = theme_name
        self.colors = THEMES[theme_name]
        self._configure_styles()
        self._apply_theme_to_existing_widgets()

    def _apply_theme_to_existing_widgets(self):
        """Применяет тему ко всем существующим виджетам"""

        def apply_to_widget(widget):
            try:
                if isinstance(widget, (ttk.Button, ttk.Label, ttk.Entry, ttk.Combobox)):
                    widget.update_idletasks()
                elif isinstance(widget, tk.Text):
                    widget.configure(
                        bg=self.colors["card"],
                        fg=self.colors["text"],
                        insertbackground=self.colors["text"],
                        selectbackground=self.colors["accent"],
                        selectforeground="#ffffff"
                    )
                elif isinstance(widget, tk.Label):
                    widget.configure(
                        bg=self.colors["bg"],
                        fg=self.colors["text"]
                    )
            except:
                pass

        def traverse_children(parent):
            for child in parent.winfo_children():
                apply_to_widget(child)
                if hasattr(child, 'winfo_children'):
                    traverse_children(child)

        traverse_children(self.root)

    def _configure_styles(self) -> None:
        c = self.colors
        radius = c.get("radius", 10)
        padding = c.get("padding", 10)
        border_width = c.get("border_width", 1)

        self.root.configure(bg=c["bg"])
        self.style.theme_use("clam")

        # Базовые установки
        self.style.configure(".", background=c["bg"], foreground=c["text"], font=("Segoe UI", 10))

        # Notebook (вкладки)
        self.style.configure("TNotebook", background=c["bg"], borderwidth=0)
        self.style.configure(
            "TNotebook.Tab",
            background=c["secondary"],
            foreground=c["text_secondary"],
            padding=(padding, padding - 2),
            font=("Segoe UI", 10, "bold"),
            relief="flat"
        )
        self.style.map(
            "TNotebook.Tab",
            background=[("selected", c["card"]), ("active", c["highlight"])],
            foreground=[("selected", c["text"]), ("active", c["text"])]
        )

        # Кнопки (обычные)
        self.style.configure(
            "TButton",
            background=c["secondary"],
            foreground=c["text"],
            font=("Segoe UI", 10),
            relief="flat",
            padding=(padding, padding - 2),
            borderwidth=border_width,
            bordercolor=c["border"],
            focusthickness=2,
            focuscolor=c["accent"]
        )
        self.style.map(
            "TButton",
            background=[("active", c["highlight"]), ("pressed", c["accent_pressed"])],
            foreground=[("disabled", c["disabled"]), ("pressed", "#ffffff")],
            bordercolor=[("focus", c["accent"])]
        )

        # Кнопки (акцентные)
        self.style.configure(
            "Accent.TButton",
            background=c["accent"],
            foreground="#ffffff",
            font=("Segoe UI", 10, "bold"),
            padding=(padding + 2, padding - 1),
            borderwidth=0,
            relief="flat",
            focusthickness=3,
            focuscolor=c["accent_hover"]
        )
        self.style.map(
            "Accent.TButton",
            background=[("active", c["accent_hover"]), ("pressed", c["accent_pressed"])],
            foreground=[("disabled", c["disabled"])]
        )

        # Кнопки-иконки (в шапке и рядом), чуть более «плоские»
        self.style.configure(
            "IconButton.TButton",
            background=c["secondary"],
            foreground=c["text"],
            font=("Segoe UI", 10),
            relief="flat",
            padding=(padding - 3, padding - 5),
            borderwidth=border_width,
            bordercolor=c["border"]
        )
        self.style.map(
            "IconButton.TButton",
            background=[("active", c["highlight"]), ("pressed", c["accent"])],
            foreground=[("pressed", "#ffffff")]
        )

        # Кнопки действий (извлечь/сохранить/копировать)
        self.style.configure(
            "Action.TButton",
            background=c["secondary"],
            foreground=c["text"],
            font=("Segoe UI", 10),
            relief="flat",
            padding=(padding, padding - 2),
            borderwidth=border_width,
            bordercolor=c["border"],
            focusthickness=2,
            focuscolor=c["accent"]
        )
        self.style.map(
            "Action.TButton",
            background=[("active", c["highlight"]), ("pressed", c["accent_pressed"])],
            foreground=[("pressed", "#ffffff")]
        )

        # Карточки
        self.style.configure("Card.TFrame", background=c["card"])
        self.style.configure(
            "Card.TLabelframe",
            background=c["card"],
            borderwidth=border_width,
            relief="solid",
            bordercolor=c["border"],
            lightcolor=c["card"],
            darkcolor=c["card"]
        )
        self.style.configure(
            "Card.TLabelframe.Label",
            background=c["card"],
            foreground=c["text"],
            font=("Segoe UI", 10, "bold"),
            padding=(4, 0)
        )

        # Метки
        self.style.configure("TLabel", background=c["bg"], foreground=c["text"], font=("Segoe UI", 10))
        self.style.configure("Secondary.TLabel", background=c["bg"], foreground=c["text_secondary"],
                             font=("Segoe UI", 9))

        # Заголовки блоков
        self.style.configure("GroupHeader.TLabel",
                             background=c["bg"], foreground=c["accent"], font=("Segoe UI", 12, "bold"))

        # Поля ввода
        self.style.configure(
            "TEntry",
            fieldbackground=c["card"],
            foreground=c["text"],
            insertcolor=c["text"],
            bordercolor=c["border"],
            lightcolor=c["card"],
            darkcolor=c["card"],
            relief="flat",
            borderwidth=border_width,
            padding=(padding - 4, padding - 6)
        )
        self.style.map(
            "TEntry",
            bordercolor=[("focus", c["accent"])],
            lightcolor=[("focus", c["card"])],
            darkcolor=[("focus", c["card"])]
        )

        # Выпадающие списки
        self.style.configure(
            "TCombobox",
            fieldbackground=c["card"],
            foreground=c["text"],
            selectbackground=c["accent"],
            selectforeground="#ffffff",
            relief="flat",
            borderwidth=border_width,
            padding=(padding - 6, padding - 6),
            arrowsize=13,
            bordercolor=c["border"]
        )
        self.style.map(
            "TCombobox",
            fieldbackground=[("readonly", c["card"])],
            bordercolor=[("focus", c["accent"])]
        )

        # Текстовые поля (ScrolledText)
        self.style.configure("TText",
                             background=c["card"],
                             foreground=c["text"],
                             insertbackground=c["text"],
                             selectbackground=c["accent"],
                             selectforeground="#ffffff",
                             relief="flat",
                             borderwidth=border_width)

        # Прогресс-бар
        self.style.configure(
            "TProgressbar",
            background=c["accent"],
            troughcolor=c["secondary"],
            bordercolor=c["border"],
            lightcolor=c["accent"],
            darkcolor=c["accent"],
            thickness=14
        )

        # Доп. стили прогресс-бара для индикатора заполнения
        self.style.configure(
            "UsageGreen.Horizontal.TProgressbar",
            background=c["success"],
            troughcolor=c["secondary"],
            thickness=12
        )
        self.style.configure(
            "UsageYellow.Horizontal.TProgressbar",
            background=c["warning"],
            troughcolor=c["secondary"],
            thickness=12
        )
        self.style.configure(
            "UsageRed.Horizontal.TProgressbar",
            background=c["error"],
            troughcolor=c["secondary"],
            thickness=12
        )

        # Скроллбар
        self.style.configure(
            "TScrollbar",
            background=c["scrollbar"],
            troughcolor=c["secondary"],
            bordercolor=c["border"],
            arrowcolor=c["text_secondary"]
        )
        self.style.map(
            "TScrollbar",
            background=[("active", c["highlight"])]
        )

        # История
        self.style.configure(
            "History.TLabel",
            background=c["card"],
            foreground=c["text_secondary"],
            font=("Segoe UI", 9),
            padding=(padding, padding // 2)
        )
        self.style.map(
            "History.TLabel",
            background=[("active", c["highlight"])],
            foreground=[("active", c["accent"])]
        )

        # Предпросмотр
        self.style.configure(
            "Preview.TFrame",
            background=c["card"],
            relief="solid",
            borderwidth=border_width,
            bordercolor=c["border"]
        )

        # Тексты статуса/ошибок/успеха/варнингов
        self.style.configure("Error.TLabel", background=c["bg"], foreground=c["error"], font=("Segoe UI", 10))
        self.style.configure("Success.TLabel", background=c["bg"], foreground=c["success"], font=("Segoe UI", 10))
        self.style.configure("Warning.TLabel", background=c["bg"], foreground=c["warning"], font=("Segoe UI", 10))

        # Дроп-зона - теперь отдельным стилем метки
        self.style.configure(
            "DropLabel.TLabel",
            background=c["card"],
            foreground=c["text_secondary"],
            font=("Segoe UI", 11, "bold"),
            padding=(padding * 2, padding * 2),
            borderwidth=0
        )
        self.style.configure(
            "DropLabelActive.TLabel",
            background=c["highlight"],
            foreground=c["text"],
            font=("Segoe UI", 11, "bold"),
            padding=(padding * 2, padding * 2),
            borderwidth=0
        )

        # Статусная панель
        self.style.configure("StatusBar.TFrame", background=c["secondary"])

        # Тосты
        self.style.configure("Toast.TLabel",
                             background="#333333", foreground="#ffffff", font=("Segoe UI", 10), relief="solid",
                             borderwidth=1)

        # Новые стили для улучшенного интерфейса
        self.style.configure(
            "Title.TLabel",
            background=c["bg"],
            foreground=c["accent"],
            font=("Segoe UI Variable Display", 24, "bold")
        )

        self.style.configure(
            "Subtitle.TLabel",
            background=c["bg"],
            foreground=c["text_secondary"],
            font=("Segoe UI", 12)
        )

        self.style.configure(
            "Header.TLabel",
            background=c["bg"],
            foreground=c["text"],
            font=("Segoe UI", 14, "bold")
        )

        self.style.configure(
            "Info.TLabel",
            background=c["card"],
            foreground=c["text"],
            font=("Segoe UI", 10)
        )

        self.style.configure(
            "InfoSecondary.TLabel",
            background=c["card"],
            foreground=c["text_secondary"],
            font=("Segoe UI", 9)
        )

        self.style.configure(
            "CardButton.TButton",
            background=c["card"],
            foreground=c["text"],
            font=("Segoe UI", 10),
            relief="flat",
            padding=(padding, padding - 2),
            borderwidth=border_width,
            bordercolor=c["border"]
        )
        self.style.map(
            "CardButton.TButton",
            background=[("active", c["highlight"]), ("pressed", c["accent_pressed"])],
            foreground=[("pressed", "#ffffff")]
        )

    @staticmethod
    def _adjust_color(hex_color: str, amount: int) -> str:
        """Осветлить или затемнить цвет"""
        hex_color = hex_color.lstrip('#')
        rgb = tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))
        adjusted = []
        for c in rgb:
            c = max(0, min(255, c + amount))  # Ограничиваем значения от 0 до 255
            adjusted.append(c)
        return f"#{adjusted[0]:02x}{adjusted[1]:02x}{adjusted[2]:02x}"

    def animate_color_transition(self, widget, from_color, to_color, duration_ms=300, steps=10):
        """Анимирует переход цвета для виджета"""
        if widget in self.animations:
            self.root.after_cancel(self.animations[widget])

        r1, g1, b1 = self._hex_to_rgb(from_color)
        r2, g2, b2 = self._hex_to_rgb(to_color)

        def update_color(step):
            if step > steps:
                return

            ratio = step / steps
            r = int(r1 + (r2 - r1) * ratio)
            g = int(g1 + (g2 - g1) * ratio)
            b = int(b1 + (b2 - b1) * ratio)
            color = f"#{r:02x}{g:02x}{b:02x}"

            try:
                if isinstance(widget, tk.Label) or isinstance(widget, tk.Button):
                    widget.configure(bg=color)
                elif isinstance(widget, tk.Frame):
                    widget.configure(bg=color)
            except:
                pass

            if step < steps:
                self.animations[widget] = self.root.after(int(duration_ms / steps), lambda: update_color(step + 1))

        update_color(0)

    def _hex_to_rgb(self, hex_color):
        """Преобразует hex в RGB"""
        hex_color = hex_color.lstrip('#')
        return tuple(int(hex_color[i:i + 2], 16) for i in (0, 2, 4))


# ───────────────────────────────────────────────
# 🎭 КЛАСС АНИМАЦИЙ
# ───────────────────────────────────────────────
class AnimationManager:
    def __init__(self, root, theme_manager):
        self.root = root
        self.theme_manager = theme_manager
        self.animations = {}

    def fade_in(self, widget, duration=300):
        """Плавное появление виджета"""
        widget.attributes("-alpha", 0.0)
        widget.deiconify()

        steps = 10
        delay = duration // steps

        def animate(step):
            alpha = step / steps
            widget.attributes("-alpha", alpha)
            if step < steps:
                self.root.after(delay, lambda: animate(step + 1))

        animate(1)

    def slide_in_from_right(self, widget, duration=300):
        """Слайд справа"""
        # Получаем текущую геометрию
        widget.update_idletasks()
        x = widget.winfo_x()
        y = widget.winfo_y()
        width = widget.winfo_width()
        height = widget.winfo_height()

        # Начинаем с позиции справа
        start_x = x + width

        steps = 10
        delay = duration // steps

        def animate(step):
            current_x = start_x - (start_x - x) * (step / steps)
            widget.geometry(f"{width}x{height}+{int(current_x)}+{y}")
            if step < steps:
                self.root.after(delay, lambda: animate(step + 1))

        animate(0)

    def pulse_button(self, button, times=2):
        """Пульсация кнопки"""
        original_bg = button.cget("background")
        accent_color = self.theme_manager.colors["accent"]

        def pulse(count):
            if count <= 0:
                return

            def set_original():
                try:
                    button.configure(background=original_bg)
                except:
                    pass

            def set_accent():
                try:
                    button.configure(background=accent_color)
                except:
                    pass

            set_accent()
            self.root.after(150, set_original)
            self.root.after(300, lambda: pulse(count - 1))

        pulse(times)


# ───────────────────────────────────────────────
# 📊 КЛАСС СТАТИСТИКИ И АНАЛИТИКИ
# ───────────────────────────────────────────────
class AnalyticsManager:
    def __init__(self):
        self.stats_file = "stego_analytics.json"
        self.stats = self.load_stats()

    def load_stats(self):
        try:
            if os.path.exists(self.stats_file):
                with open(self.stats_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass

        return {
            "total_operations": 0,
            "hide_operations": 0,
            "extract_operations": 0,
            "successful_operations": 0,
            "failed_operations": 0,
            "methods_used": {},
            "file_types_hidden": {},
            "last_used": time.time(),
            "version": VERSION,
            "sessions": 0
        }

    def save_stats(self):
        try:
            self.stats["last_used"] = time.time()
            with open(self.stats_file, 'w', encoding='utf-8') as f:
                json.dump(self.stats, f, indent=2, ensure_ascii=False)
        except:
            pass

    def record_operation(self, operation_type, success=True, method=None, file_type=None):
        self.stats["total_operations"] += 1
        self.stats["last_used"] = time.time()

        if operation_type == "hide":
            self.stats["hide_operations"] += 1
        elif operation_type == "extract":
            self.stats["extract_operations"] += 1

        if success:
            self.stats["successful_operations"] += 1
        else:
            self.stats["failed_operations"] += 1

        if method:
            if method not in self.stats["methods_used"]:
                self.stats["methods_used"][method] = 0
            self.stats["methods_used"][method] += 1

        if file_type:
            if file_type not in self.stats["file_types_hidden"]:
                self.stats["file_types_hidden"][file_type] = 0
            self.stats["file_types_hidden"][file_type] += 1

        self.save_stats()

    def get_summary(self):
        total = self.stats["total_operations"]
        success_rate = (self.stats["successful_operations"] / total * 100) if total > 0 else 0

        return {
            "total_operations": total,
            "success_rate": success_rate,
            "hide_operations": self.stats["hide_operations"],
            "extract_operations": self.stats["extract_operations"],
            "most_used_method": self._get_most_used(self.stats["methods_used"]),
            "most_hidden_file_type": self._get_most_used(self.stats["file_types_hidden"]),
            "sessions": self.stats.get("sessions", 0)
        }

    def _get_most_used(self, dictionary):
        if not dictionary:
            return None
        return max(dictionary.items(), key=lambda x: x[1])[0]


# ───────────────────────────────────────────────
# 📋 КЛАСС ИСТОРИИ ДЕЙСТВИЙ (UNDO/REDO)
# ───────────────────────────────────────────────
class HistoryManager:
    def __init__(self, max_history=5):
        self.max_history = max_history
        self.history = []
        self.current_index = -1

    def add_action(self, action_type, data, description=""):
        """Добавляет действие в историю"""
        # Если мы находимся не в конце истории, обрезаем будущее
        if self.current_index < len(self.history) - 1:
            self.history = self.history[:self.current_index + 1]

        action = {
            "type": action_type,
            "data": data,
            "description": description,
            "timestamp": time.time()
        }

        self.history.append(action)
        self.current_index = len(self.history) - 1

        # Ограничиваем размер истории
        if len(self.history) > self.max_history:
            self.history = self.history[-self.max_history:]
            self.current_index = len(self.history) - 1

    def can_undo(self):
        return self.current_index >= 0

    def can_redo(self):
        return self.current_index < len(self.history) - 1

    def undo(self):
        if not self.can_undo():
            return None

        action = self.history[self.current_index]
        self.current_index -= 1
        return action

    def redo(self):
        if not self.can_redo():
            return None

        self.current_index += 1
        return self.history[self.current_index]

    def clear(self):
        self.history = []
        self.current_index = -1


# ───────────────────────────────────────────────
# 🔔 КЛАСС УВЕДОМЛЕНИЙ
# ───────────────────────────────────────────────
class NotificationManager:
    def __init__(self, root, theme_manager):
        self.root = root
        self.theme_manager = theme_manager
        self.notifications = []
        self.max_notifications = 5

    def show_notification(self, message, type="info", duration=3000):
        """Показывает уведомление"""
        # Удаляем старые уведомления если их слишком много
        if len(self.notifications) >= self.max_notifications:
            oldest = self.notifications.pop(0)
            try:
                oldest.destroy()
            except:
                pass

        # Создаем новое уведомление
        notification = tk.Toplevel(self.root)
        notification.overrideredirect(True)
        notification.attributes("-topmost", True)

        # Определяем стиль в зависимости от типа
        colors = self.theme_manager.colors
        if type == "error":
            bg_color = colors["error"]
            fg_color = "#ffffff"
        elif type == "success":
            bg_color = colors["success"]
            fg_color = "#ffffff"
        elif type == "warning":
            bg_color = colors["warning"]
            fg_color = "#ffffff"
        else:
            bg_color = colors["card"]
            fg_color = colors["text"]

        # Создаем фрейм уведомления
        frame = tk.Frame(notification, bg=bg_color, padx=15, pady=10)
        frame.pack(fill="both", expand=True)

        # Добавляем текст
        label = tk.Label(frame, text=message, bg=bg_color, fg=fg_color,
                         font=("Segoe UI", 10), justify="left", wraplength=300)
        label.pack(side="left", fill="x", expand=True)

        # Добавляем кнопку закрытия
        close_btn = tk.Button(frame, text="✕", bg=bg_color, fg=fg_color,
                              font=("Segoe UI", 10, "bold"), relief="flat",
                              command=lambda: self._close_notification(notification))
        close_btn.pack(side="right", padx=(10, 0))

        # Позиционируем уведомление
        self._position_notification(notification)

        # Добавляем в список
        self.notifications.append(notification)

        # Автоматическое закрытие
        if duration > 0:
            notification.after(duration, lambda: self._close_notification(notification))

        return notification

    def _position_notification(self, notification):
        """Позиционирует уведомление в правом верхнем углу"""
        notification.update_idletasks()
        width = notification.winfo_width()
        height = notification.winfo_height()

        # Получаем размеры экрана
        screen_width = notification.winfo_screenwidth()
        screen_height = notification.winfo_screenheight()

        # Рассчитываем позицию
        x = screen_width - width - 20
        y = 60  # Начинаем с 60px от верха

        # Если есть другие уведомления, размещаем ниже
        for i, existing in enumerate(self.notifications[:-1]):  # Все кроме текущего
            if existing.winfo_exists():
                try:
                    existing_y = existing.winfo_y()
                    existing_height = existing.winfo_height()
                    potential_y = existing_y + existing_height + 10
                    if potential_y + height < screen_height - 20:
                        y = potential_y
                except:
                    pass

        notification.geometry(f"+{x}+{y}")

    def _close_notification(self, notification):
        """Закрывает уведомление"""
        if notification in self.notifications:
            self.notifications.remove(notification)
        try:
            notification.destroy()
        except:
            pass

    def clear_all(self):
        """Закрывает все уведомления"""
        for notification in self.notifications[:]:
            self._close_notification(notification)


# ───────────────────────────────────────────────
# 🧩 КЛАСС РАСШИРЕНИЙ И ПЛАГИНОВ
# ───────────────────────────────────────────────
class PluginManager:
    def __init__(self, plugin_dir: Optional[str] = None):
        self.plugins = {}
        self.load_errors: Dict[str, str] = {}
        if plugin_dir is None:
            # Плагины — локальный код, исполняемый с правами пользователя.
            # Храним их рядом с программой, а не относительно текущего каталога запуска.
            app_dir = (os.path.dirname(sys.executable) if getattr(sys, "frozen", False)
                       else os.path.dirname(os.path.abspath(__file__)))
            plugin_dir = os.path.join(app_dir, "plugins")
        self.plugin_dir = os.path.abspath(plugin_dir)
        self.load_plugins()

    def load_plugins(self):
        """Загружает плагины из директории"""
        self.plugins.clear()
        self.load_errors.clear()
        try:
            os.makedirs(self.plugin_dir, exist_ok=True)
        except OSError as exc:
            self.load_errors[self.plugin_dir] = str(exc)
            return

        try:
            with os.scandir(self.plugin_dir) as entries:
                files = sorted((entry for entry in entries
                                if entry.is_file(follow_symlinks=False)
                                and entry.name.endswith(".py")
                                and not entry.name.startswith("__")),
                               key=lambda entry: entry.name)
        except OSError as exc:
            self.load_errors[self.plugin_dir] = str(exc)
            return

        for entry in files:
                plugin_name = entry.name[:-3]
                try:
                    # __import__ не умеет импортировать путь к файлу; используем
                    # стандартный загрузчик с уникальным именем модуля.
                    module_name = f"_occultong_plugin_{plugin_name}"
                    module_spec = importlib.util.spec_from_file_location(
                        module_name, entry.path
                    )
                    if module_spec is None or module_spec.loader is None:
                        raise ImportError("не удалось создать спецификацию модуля")
                    module = importlib.util.module_from_spec(module_spec)
                    sys.modules[module_name] = module
                    try:
                        module_spec.loader.exec_module(module)
                    except Exception:
                        sys.modules.pop(module_name, None)
                        raise
                    if hasattr(module, "Plugin"):
                        plugin_class = module.Plugin
                        if not callable(plugin_class):
                            raise TypeError("Plugin должен быть классом")
                        plugin_instance = plugin_class()
                        self.plugins[plugin_name] = plugin_instance
                        print(f"Загружен плагин: {plugin_name}")
                except Exception as exc:
                    self.load_errors[plugin_name] = str(exc)
                    print(f"Ошибка загрузки плагина {plugin_name}: {exc}")

    def get_plugins(self):
        """Возвращает список загруженных плагинов"""
        return self.plugins

    def execute_plugin(self, plugin_name, method, *args, **kwargs):
        """Выполняет метод плагина"""
        if plugin_name in self.plugins:
            plugin = self.plugins[plugin_name]
            if hasattr(plugin, method):
                try:
                    return getattr(plugin, method)(*args, **kwargs)
                except Exception as e:
                    print(f"Ошибка выполнения метода {method} плагина {plugin_name}: {e}")
        return None


# ───────────────────────────────────────────────
# 📁 КЛАСС УПРАВЛЕНИЯ ФАЙЛАМИ
# ───────────────────────────────────────────────
class FileManager:
    def __init__(self, root):
        self.root = root
        self.recent_files = []
        self.max_recent = 20
        self.load_recent_files()

    def add_recent_file(self, file_path):
        """Добавляет файл в список недавних"""
        if file_path in self.recent_files:
            self.recent_files.remove(file_path)
        self.recent_files.insert(0, file_path)
        if len(self.recent_files) > self.max_recent:
            self.recent_files = self.recent_files[:self.max_recent]
        self.save_recent_files()

    def get_recent_files(self):
        """Возвращает список недавних файлов"""
        # Фильтруем несуществующие файлы
        existing_files = [f for f in self.recent_files if os.path.exists(f)]
        if len(existing_files) != len(self.recent_files):
            self.recent_files = existing_files
            self.save_recent_files()
        return existing_files

    def save_recent_files(self):
        """Сохраняет список недавних файлов"""
        try:
            with open("recent_files.json", 'w', encoding='utf-8') as f:
                json.dump(self.recent_files, f, ensure_ascii=False, indent=2)
        except:
            pass

    def load_recent_files(self):
        """Загружает список недавних файлов"""
        try:
            if os.path.exists("recent_files.json"):
                with open("recent_files.json", 'r', encoding='utf-8') as f:
                    self.recent_files = json.load(f)
        except:
            self.recent_files = []

    def get_file_preview(self, file_path):
        """Возвращает предварительный просмотр файла"""
        try:
            ext = os.path.splitext(file_path)[1].lower()
            if ext in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tga']:
                with Image.open(file_path) as img:
                    img.thumbnail((200, 200), Image.Resampling.LANCZOS)
                    if img.mode == 'RGBA':
                        background = Image.new('RGB', img.size, (255, 255, 255))
                        background.paste(img, mask=img.split()[3])
                        img = background
                    return ImageTk.PhotoImage(img)
            elif ext == '.wav':
                return "🎵 WAV аудиофайл"
            elif ext in ['.txt', '.py', '.json', '.xml', '.html', '.css', '.js']:
                with open(file_path, 'r', encoding='utf-8') as f:
                    content = f.read(200)
                    return f"📄 Текстовый файл  {content}..."
            else:
                return f"📁 {os.path.basename(file_path)}"
        except Exception as e:
            return f"❌ Ошибка: {str(e)}"


# ───────────────────────────────────────────────
# 🎨 ГРАДИЕНТНЫЕ ФОНЫ И ЭФФЕКТЫ
# ───────────────────────────────────────────────
class GradientFrame(tk.Canvas):
    """Фрейм с градиентным фоном"""

    def __init__(self, parent, color1, color2, direction="vertical", **kwargs):
        tk.Canvas.__init__(self, parent, **kwargs)
        self.color1 = color1
        self.color2 = color2
        self.direction = direction
        self.bind("<Configure>", self.draw_gradient)

    def draw_gradient(self, event=None):
        """Рисует градиент"""
        self.delete("gradient")

        width = self.winfo_width()
        height = self.winfo_height()

        if self.direction == "vertical":
            limit = height
        else:
            limit = width

        (r1, g1, b1) = self.winfo_rgb(self.color1)
        (r2, g2, b2) = self.winfo_rgb(self.color2)

        r_ratio = float(r2 - r1) / limit if limit > 0 else 0
        g_ratio = float(g2 - g1) / limit if limit > 0 else 0
        b_ratio = float(b2 - b1) / limit if limit > 0 else 0

        for i in range(limit):
            nr = int(r1 + (r_ratio * i))
            ng = int(g1 + (g_ratio * i))
            nb = int(b1 + (b_ratio * i))

            color = f"#{nr // 256:02x}{ng // 256:02x}{nb // 256:02x}"

            if self.direction == "vertical":
                self.create_line(0, i, width, i, tags=("gradient",), fill=color)
            else:
                self.create_line(i, 0, i, height, tags=("gradient",), fill=color)

        self.lower("gradient")


class AnimatedProgressbar(ttk.Progressbar):
    """Анимированный прогресс-бар"""

    def __init__(self, parent, *args, **kwargs):
        ttk.Progressbar.__init__(self, parent, *args, **kwargs)
        self.is_animating = False
        self.animation_id = None

    def start_animation(self):
        """Запускает анимацию"""
        if not self.is_animating:
            self.is_animating = True
            self._animate()

    def stop_animation(self):
        """Останавливает анимацию"""
        self.is_animating = False
        if self.animation_id:
            self.after_cancel(self.animation_id)
            self.animation_id = None

    def _animate(self):
        """Анимирует прогресс-бар"""
        if self.is_animating:
            value = self['value']
            if value >= 100:
                value = 0
            else:
                value += 1
            self['value'] = value
            self.animation_id = self.after(50, self._animate)


# ───────────────────────────────────────────────
# 🎭 АНИМИРОВАННЫЕ ЭЛЕМЕНТЫ ИНТЕРФЕЙСА
# ───────────────────────────────────────────────
class AnimatedButton(ttk.Button):
    """Анимированная кнопка"""

    def __init__(self, parent, *args, **kwargs):
        ttk.Button.__init__(self, parent, *args, **kwargs)
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)
        self.bind("<ButtonPress>", self.on_press)
        self.bind("<ButtonRelease>", self.on_release)

    def on_enter(self, event):
        """Анимация при наведении"""
        self.configure(style="Accent.TButton")

    def on_leave(self, event):
        """Анимация при уходе"""
        self.configure(style="TButton")

    def on_press(self, event):
        """Анимация при нажатии"""
        self.configure(style="Accent.TButton")

    def on_release(self, event):
        """Анимация при отпускании"""
        self.configure(style="TButton")


class CardFrame(ttk.Frame):
    """Карточка с эффектами"""

    def __init__(self, parent, *args, **kwargs):
        ttk.Frame.__init__(self, parent, style="Card.TFrame", *args, **kwargs)
        self.bind("<Enter>", self.on_enter)
        self.bind("<Leave>", self.on_leave)

    def on_enter(self, event):
        """Эффект при наведении"""
        self.configure(style="Card.TFrame")

    def on_leave(self, event):
        """Эффект при уходе"""
        self.configure(style="Card.TFrame")


# ───────────────────────────────────────────────
# 📊 ВИЗУАЛИЗАЦИЯ ДАННЫХ
# ───────────────────────────────────────────────
class CapacityVisualization(tk.Canvas):
    """Визуализация вместимости контейнера"""

    def __init__(self, parent, *args, **kwargs):
        tk.Canvas.__init__(self, parent, *args, **kwargs)
        self.bind("<Configure>", self.on_resize)
        self.data = {}
        self.colors = {}

    def set_data(self, data, colors):
        """Устанавливает данные для визуализации"""
        self.data = data
        self.colors = colors
        self.redraw()

    def on_resize(self, event):
        """Перерисовывает при изменении размера"""
        self.redraw()

    def redraw(self):
        """Перерисовывает визуализацию"""
        self.delete("all")

        if not self.data:
            return

        width = self.winfo_width()
        height = self.winfo_height()

        if width <= 0 or height <= 0:
            return

        # Рисуем фон
        self.create_rectangle(0, 0, width, height, fill="#2D3748", outline="")

        # Рисуем данные
        total = sum(self.data.values())
        if total == 0:
            return

        x = 10
        y = 10
        bar_height = 20
        spacing = 5

        for method, value in self.data.items():
            percentage = value / total
            bar_width = int((width - 20) * percentage)

            color = self.colors.get(method, "#4299E1")

            # Рисуем полосу
            self.create_rectangle(x, y, x + bar_width, y + bar_height, fill=color, outline="")

            # Рисуем текст
            text = f"{method}: {value} байт ({percentage:.1%})"
            self.create_text(x + 5, y + bar_height // 2, text=text, anchor="w", fill="white", font=("Segoe UI", 8))

            y += bar_height + spacing
            if y + bar_height > height:
                break


# ───────────────────────────────────────────────
# 📋 РАСШИРЕННЫЙ ИСТОРИЧЕСКИЙ ЖУРНАЛ
# ───────────────────────────────────────────────
class HistoryLog:
    """Расширенный журнал истории операций"""

    def __init__(self):
        self.log_file = "operation_log.json"
        self.log = self.load_log()

    def load_log(self):
        try:
            if os.path.exists(self.log_file):
                with open(self.log_file, 'r', encoding='utf-8') as f:
                    return json.load(f)
        except:
            pass
        return []

    def save_log(self):
        try:
            with open(self.log_file, 'w', encoding='utf-8') as f:
                json.dump(self.log, f, indent=2, ensure_ascii=False)
        except:
            pass

    def add_entry(self, operation_type, status, details=None):
        """Добавляет запись в журнал"""
        entry = {
            "timestamp": time.time(),
            "operation_type": operation_type,
            "status": status,
            "details": details or {},
            "formatted_time": time.strftime("%Y-%m-%d %H:%M:%S")
        }
        self.log.append(entry)
        # Ограничиваем размер лога
        if len(self.log) > 1000:
            self.log = self.log[-1000:]
        self.save_log()

    def get_entries(self, limit=50):
        """Возвращает последние записи"""
        return self.log[-limit:] if len(self.log) > limit else self.log

    def get_statistics(self):
        """Возвращает статистику по журналу"""
        if not self.log:
            return {}
        total = len(self.log)
        successful = len([e for e in self.log if e["status"] == "success"])
        failed = len([e for e in self.log if e["status"] == "error"])
        # Статистика по типам операций
        operation_stats = {}
        for entry in self.log:
            op_type = entry["operation_type"]
            if op_type not in operation_stats:
                operation_stats[op_type] = {"total": 0, "success": 0, "error": 0, "warning": 0, "info": 0}
            operation_stats[op_type]["total"] += 1
            # Безопасное увеличение счетчика статуса
            status = entry["status"]
            if status not in operation_stats[op_type]:
                operation_stats[op_type][status] = 0
            operation_stats[op_type][status] += 1
        return {
            "total_operations": total,
            "successful_operations": successful,
            "failed_operations": failed,
            "success_rate": (successful / total * 100) if total > 0 else 0,
            "operation_stats": operation_stats,
            "last_operation": self.log[-1]["formatted_time"] if self.log else "Никогда"
        }


# ───────────────────────────────────────────────
# 📦 КЛАСС ПАКЕТНОЙ ОБРАБОТКИ (BATCH PROCESSING)
# ───────────────────────────────────────────────
class BatchProcessor:
    """Класс для пакетной обработки файлов"""

    def __init__(self, app):
        self.app = app
        self.batch_queue = []
        self.processing = False
        self.current_index = 0
        self.total_files = 0
        self.success_count = 0
        self.fail_count = 0
        self.cancel_requested = False
        self.results = []

    def add_to_batch(self, file_paths, operation_type, params):
        """Добавляет файлы в очередь на обработку"""
        for file_path in file_paths:
            task = {
                'path': file_path,
                'operation': operation_type,
                'params': params.copy(),
                'status': 'pending',
                'result': None,
                'error': None
            }
            self.batch_queue.append(task)

    def clear_batch(self):
        """Очищает очередь пакетной обработки"""
        self.batch_queue = []
        self.results = []
        self.current_index = 0
        self.success_count = 0
        self.fail_count = 0

    def get_batch_info(self):
        """Возвращает информацию о текущей пакетной задаче"""
        return {
            'total': len(self.batch_queue),
            'pending': len([t for t in self.batch_queue if t['status'] == 'pending']),
            'processing': len([t for t in self.batch_queue if t['status'] == 'processing']),
            'completed': len([t for t in self.batch_queue if t['status'] == 'completed']),
            'failed': len([t for t in self.batch_queue if t['status'] == 'failed']),
            'success_count': self.success_count,
            'fail_count': self.fail_count,
            'current_index': self.current_index
        }

    # В классе BatchProcessor обновите метод process_batch:
    def process_batch(self, progress_callback=None, completion_callback=None):
        """Обрабатывает очередь файлов"""
        if self.processing:
            raise Exception("Пакетная обработка уже выполняется")

        self.processing = True
        self.cancel_requested = False
        self.total_files = len(self.batch_queue)
        self.success_count = 0
        self.fail_count = 0
        self.current_index = 0  # Сбрасываем индекс

        def process_next():
            try:
                if self.cancel_requested or self.current_index >= len(self.batch_queue):
                    self.processing = False
                    if completion_callback:
                        completion_callback(self.results)
                    return

                task = self.batch_queue[self.current_index]
                task['status'] = 'processing'

                try:
                    if progress_callback:
                        progress = (self.current_index / self.total_files) * 100
                        progress_callback(progress, f"Обработка файла {self.current_index + 1} из {self.total_files}")

                    result = self.process_single_task(task)

                    if result['success']:
                        task['status'] = 'completed'
                        task['result'] = result['data']
                        self.success_count += 1
                    else:
                        task['status'] = 'failed'
                        task['error'] = result['error']
                        self.fail_count += 1

                    self.results.append(result)

                except Exception as e:
                    task['status'] = 'failed'
                    task['error'] = str(e)
                    self.fail_count += 1
                    self.results.append({
                        'success': False,
                        'error': str(e),
                        'file': task['path']
                    })

                self.current_index += 1

                # Продолжаем обработку с небольшой задержкой
                if not self.cancel_requested:
                    self.app.root.after(10, process_next)
                else:
                    self.processing = False
                    if completion_callback:
                        completion_callback(self.results)

            except Exception as e:
                # Гарантируем вызов completion_callback даже при ошибке
                self.processing = False
                self.results.append({
                    'success': False,
                    'error': f"Критическая ошибка в процессе: {str(e)}",
                    'file': 'system'
                })
                if completion_callback:
                    completion_callback(self.results)

        # Запускаем асинхронную обработку
        try:
            self.app.root.after(100, process_next)
        except Exception as e:
            self.processing = False
            if completion_callback:
                completion_callback([{
                    'success': False,
                    'error': f"Не удалось запустить обработку: {str(e)}",
                    'file': 'system'
                }])

    def process_single_task(self, task):
        """Обрабатывает одну задачу"""
        file_path = task['path']
        operation = task['operation']
        params = task['params']

        try:
            if operation == 'hide':
                return self.process_hide(file_path, params)
            elif operation == 'extract':
                return self.process_extract(file_path, params)
            elif operation == 'analyze':
                return self.process_analyze(file_path, params)
            else:
                raise ValueError(f"Неизвестная операция: {operation}")

        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'file': file_path,
                'operation': operation
            }

    def process_hide(self, container_path, params):
        """Обрабатывает операцию скрытия"""
        # Проверка существования файла
        if not os.path.exists(container_path):
            raise FileNotFoundError(f"Файл не найден: {container_path}")

        # Проверка поддерживаемого формата
        if not Utils.is_supported_container(container_path):
            raise ValueError(f"Неподдерживаемый формат файла: {container_path}")

        # Подготовка данных
        data = params.get('data')
        if data is None:
            raise ValueError("Данные для скрытия не указаны")
        method = params.get('method', 'lsb')
        password = params.get('password', '')
        AdvancedStego._require_password(password)

        # Подготовка выходного пути
        output_dir = params.get('output_dir', os.path.dirname(container_path))
        output_ext = '.wav' if container_path.lower().endswith('.wav') else (
            '.jpg' if container_path.lower().endswith(('.jpg', '.jpeg')) and method == 'jpeg_dct' else '.png')
        output_name = params.get('output_name',
                                 f"{os.path.splitext(os.path.basename(container_path))[0]}_stego{output_ext}")
        output_path = os.path.join(output_dir, output_name)

        # Проверка перезаписи
        if os.path.exists(output_path) and not params.get('overwrite', False):
            counter = 1
            while os.path.exists(output_path):
                name, ext = os.path.splitext(output_name)
                output_path = os.path.join(output_dir, f"{name}_{counter}{ext}")
                counter += 1

        # Выполнение скрытия
        # Определяем правильный класс для обработки
        if container_path.lower().endswith('.wav'):
            # Аудио обработка
            AudioStego.hide_lsb_wav(container_path, data, password, output_path)
        elif container_path.lower().endswith(('.jpg', '.jpeg')) and method == 'jpeg_dct':
            # JPEG DCT обработка
            JPEGStego.hide_dct(container_path, data, password, output_path)
        else:
            # Обычная обработка изображений
            ImageProcessor.hide_data(
                container_path, data, password, output_path,
                method=method,
                compression_level=params.get('compression_level', 9)
            )

        return {
            'success': True,
            'file': container_path,
            'output': output_path,
            'operation': 'hide',
            'method': method,
            'size': os.path.getsize(output_path)
        }

    # В классе BatchProcessor исправьте метод process_extract:
    def process_extract(self, stego_path, params):
        """Обрабатывает операцию извлечения - ИСПРАВЛЕННЫЙ"""
        # Проверка существования файла
        if not os.path.exists(stego_path):
            raise FileNotFoundError(f"Файл не найден: {stego_path}")

        # Подготовка выходного пути
        output_dir = params.get('output_dir', os.path.dirname(stego_path))
        os.makedirs(output_dir, exist_ok=True)

        # Генерируем уникальное имя файла
        base_name = os.path.splitext(os.path.basename(stego_path))[0]
        output_name = f"extracted_{base_name}"

        # Проверяем, является ли файл аудио
        ext = os.path.splitext(stego_path)[1].lower()
        password = params.get('password', '')
        if ext == '.wav':
            # Для аудио файлов
            extracted_data = AudioStego.extract_lsb_wav(stego_path, password)
        else:
            # Для изображений
            method = params.get('method')
            password = params.get('password', '')

            try:
                # Пробуем извлечь данные
                extracted_data = ImageProcessor.extract_data(
                    stego_path,
                    password,
                    method
                )
            except Exception as e:
                # Если не получилось с указанным методом, пробуем автоопределение
                if method:
                    try:
                        extracted_data = ImageProcessor.extract_data(stego_path, password)
                    except:
                        raise e
                else:
                    raise e

        # Определяем тип данных и расширение
        data_type = self.guess_data_type(extracted_data[:100])  # Проверяем первые 100 байт

        extensions = {
            'text': '.txt',
            'json': '.json',
            'png': '.png',
            'jpeg': '.jpg',
            'jpg': '.jpg',
            'gif': '.gif',
            'bmp': '.bmp',
            'zip': '.zip',
            'rar': '.rar',
            'pdf': '.pdf',
            'binary': '.bin'
        }

        ext = extensions.get(data_type, '.bin')
        output_path = os.path.join(output_dir, f"{output_name}{ext}")

        # Сохранение данных
        if params.get('auto_save', True):
            # Проверяем, не существует ли уже файл
            counter = 1
            original_output_path = output_path
            while os.path.exists(output_path) and not params.get('overwrite', False):
                name, ext = os.path.splitext(original_output_path)
                output_path = f"{name}_{counter}{ext}"
                counter += 1

            with open(output_path, 'wb') as f:
                f.write(extracted_data)

        # Анализ данных
        data_info = self.analyze_extracted_data(extracted_data)

        return {
            'success': True,
            'file': stego_path,
            'output': output_path if params.get('auto_save', True) else None,
            'data': extracted_data,
            'data_info': data_info,
            'size': len(extracted_data),
            'operation': 'extract',
            'data_type': data_type
        }

    def process_analyze(self, file_path, params):
        """Анализирует файл"""
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"Файл не найден: {file_path}")

        # Получаем информацию о файле
        file_info = Utils.get_file_info(file_path)

        # Проверяем на наличие скрытых данных
        has_stego = False
        stego_info = None

        try:
            # Пробуем извлечь данные (только проверка)
            test_data = ImageProcessor.extract_data(file_path, '')
            has_stego = True
            stego_info = {
                'size': len(test_data),
                'method': 'detected',
                'data_type': self.guess_data_type(test_data)
            }
        except:
            pass

        # Проверяем вместимость
        capacity_info = {}
        if file_info['type'] == 'image':
            w, h, bits = ImageProcessor.get_image_info(file_path)
            for method in ['lsb', 'noise', 'aelsb', 'hill']:
                capacity = ImageProcessor.get_capacity_by_method(bits, method, w, h)
                capacity_info[method] = capacity

        return {
            'success': True,
            'file': file_path,
            'file_info': file_info,
            'has_stego': has_stego,
            'stego_info': stego_info,
            'capacity_info': capacity_info,
            'operation': 'analyze'
        }

    def analyze_extracted_data(self, data):
        """Анализирует извлеченные данные"""
        if not data:
            return {'type': 'empty', 'size': 0}

        # Пытаемся определить тип данных
        try:
            # Проверка на текст
            text = data.decode('utf-8', errors='ignore')
            if len(text) > len(data) * 0.7:  # Большая часть данных - текст
                return {
                    'type': 'text',
                    'size': len(data),
                    'preview': text[:100],
                    'is_utf8': True
                }
        except:
            pass

        # Проверка на JSON
        try:
            json.loads(data.decode('utf-8'))
            return {'type': 'json', 'size': len(data)}
        except:
            pass

        # Проверка на изображение
        try:
            from PIL import Image
            import io
            img = Image.open(io.BytesIO(data))
            return {
                'type': 'image',
                'size': len(data),
                'format': img.format,
                'dimensions': f"{img.width}x{img.height}"
            }
        except:
            pass

        # Проверка на архив
        if data[:4] in [b'PK\x03\x04', b'Rar!', b'7z\xBC\xAF']:
            return {'type': 'archive', 'size': len(data)}

        # По умолчанию - бинарные данные
        return {'type': 'binary', 'size': len(data)}

    def guess_data_type(self, data):
        """Пытается определить тип данных - ИСПРАВЛЕННАЯ ВЕРСИЯ"""
        if not data:
            return 'unknown'

        # 🔥 ПРОВЕРКА МАГИЧЕСКИХ ЧИСЕЛ СНАЧАЛА (приоритет!)
        magic_numbers = {
            b'\x89PNG\r\n\x1a\n': 'png',
            b'\xff\xd8\xff': 'jpeg',
            b'GIF87a': 'gif',
            b'GIF89a': 'gif',
            b'BM': 'bmp',
            b'PK\x03\x04': 'zip',
            b'PK\x05\x06': 'zip',
            b'PK\x07\x08': 'zip',
            b'Rar!': 'rar',
            b'7z\xbc\xaf': '.7z',
            b'%PDF': 'pdf',
            b'\x7fELF': 'elf',
            b'MZ': 'exe',
            b'RIFF': 'wav',
        }

        for magic, filetype in magic_numbers.items():
            if data.startswith(magic):
                return filetype

        # Только ПОТОМ проверяем на текст
        try:
            text = data.decode('utf-8', errors='ignore')
            # Считаем только ПЕЧАТАЕМЫЕ символы (null-байты не считаем текстом!)
            printable_chars = sum(1 for c in text if c.isprintable() or c in '\n\r\t')
            text_ratio = printable_chars / len(data) if len(data) > 0 else 0

            if text_ratio > 0.8:
                return 'text'
            elif text_ratio > 0.5:
                return 'mixed'
        except:
            pass

        return 'binary'

    def cancel_processing(self):
        """Отменяет текущую пакетную обработку"""
        self.cancel_requested = True

    def export_results(self, output_path):
        """Экспортирует результаты обработки в JSON"""
        results_summary = {
            'timestamp': time.strftime('%Y-%m-%d %H:%M:%S'),
            'total_files': self.total_files,
            'successful': self.success_count,
            'failed': self.fail_count,
            'success_rate': (self.success_count / self.total_files * 100) if self.total_files > 0 else 0,
            'results': self.results
        }

        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                json.dump(results_summary, f, indent=2, ensure_ascii=False, default=str)
            return True
        except Exception as e:
            print(f"Ошибка экспорта результатов: {e}")
            return False


# ───────────────────────────────────────────────
# 📦 УЛУЧШЕННЫЙ КЛАСС ИНТЕРФЕЙСА ПАКЕТНОЙ ОБРАБОТКИ С ОПТИМИЗАЦИЕЙ ПРОСТРАНСТВА И ФУНКЦИОНАЛЬНОСТИ
# ───────────────────────────────────────────────
class BatchProcessingUI:
    """Улучшенный интерфейс для пакетной обработки с оптимизированным дизайном, корректной обработкой результатов и эффективным использованием пространства"""

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.batch_processor = BatchProcessor(app)
        self.processing = False  # Флаг текущей обработки
        self._batch_thread = None
        self._batch_cancel_event = threading.Event()

        # Переменные для вкладки скрытия
        self.selected_files = []
        self.output_dir = tk.StringVar(value=os.path.expanduser("~"))
        self.method_var = tk.StringVar(value="lsb")
        self.overwrite_var = tk.BooleanVar(value=False)
        self.hide_data_type = tk.StringVar(value="text")
        self.hide_file_path = tk.StringVar()
        self.hide_password = tk.StringVar()
        self.hide_text_content = tk.StringVar(value="")  # Новая переменная для текста

        # Переменные для вкладки извлечения
        self.selected_extract_files = []
        self.extract_output_dir = tk.StringVar(value=os.path.expanduser("~"))
        self.extract_password = tk.StringVar()
        self.extract_method = tk.StringVar()
        self.auto_save_var = tk.BooleanVar(value=True)

        # Переменные для вкладки анализа
        self.selected_analyze_files = []

        # Статистика обработки
        self.total_files = 0
        self.success_count = 0
        self.fail_count = 0

        # Текущие индексы выделенных элементов
        self.current_selected_index = None

        self.setup_ui()
        self.update_ui_state()

    def setup_ui(self):
        """Создает оптимизированный интерфейс пакетной обработки с эффективным использованием пространства"""
        # Создаем панель навигации вверху
        nav_frame = ttk.Frame(self.parent, style="Card.TFrame")
        nav_frame.pack(fill=tk.X, padx=10, pady=(5, 10))

        # Заголовок
        ttk.Label(
            nav_frame,
            text="📦 Пакетная обработка файлов",
            font=("Segoe UI", 16, "bold"),
            style="Title.TLabel"
        ).pack(side=tk.LEFT, padx=10)

        # Кнопки быстрого доступа
        quick_access_frame = ttk.Frame(nav_frame, style="Card.TFrame")
        quick_access_frame.pack(side=tk.RIGHT, padx=10)

        buttons = [
            ("📊 Экспорт результатов", self.export_batch_results),
            ("🗑️ Очистить все", self.clear_all),
            ("❓ Помощь", self.show_help)
        ]

        for text, command in buttons:
            ttk.Button(
                quick_access_frame,
                text=text,
                style="IconButton.TButton",
                command=command
            ).pack(side=tk.LEFT, padx=5)

        # Основной контейнер
        main_container = ttk.Frame(self.parent, style="Card.TFrame")
        main_container.pack(fill=tk.BOTH, expand=True, padx=10, pady=(0, 10))

        # Canvas для прокрутки
        self.canvas = tk.Canvas(main_container, bg=self.app.colors["bg"], highlightthickness=0)
        scrollbar = ttk.Scrollbar(main_container, orient="vertical", command=self.canvas.yview)

        # Прокручиваемый фрейм
        self.scrollable_frame = ttk.Frame(self.canvas, style="Card.TFrame")

        # Настройка прокрутки
        self.scrollable_frame.bind(
            "<Configure>",
            lambda e: self.canvas.configure(scrollregion=self.canvas.bbox("all"))
        )

        # Создаем окно на canvas (ширина синхронизируется с окном)
        self.app._register_scroll_area(self.canvas, self.scrollable_frame)
        self.canvas.configure(yscrollcommand=scrollbar.set)

        # Размещаем элементы
        self.canvas.pack(side="left", fill="both", expand=True, padx=(0, 5))
        scrollbar.pack(side="right", fill="y")

        # Создаем содержимое с оптимизированной компоновкой
        self.create_content()

        # Статусная панель внизу
        self.create_status_panel()

    def _on_mousewheel(self, event):
        """Обработка колеса мыши для прокрутки"""
        self.canvas.yview_scroll(int(-1 * (event.delta / 120)), "units")

    def update_capacity_info(self):
        """Обновляет информацию о вместимости контейнеров для пакетной обработки"""
        if not self.selected_files:
            self.capacity_label.config(
                text="ℹ️ Выберите файлы для анализа вместимости",
                style="Secondary.TLabel"
            )
            return

        method = self.method_var.get()
        total_capacity_bits = 0
        valid_count = 0

        for file_path in self.selected_files[:5]:  # Ограничение 5 файлов
            try:
                w, h, bits = ImageProcessor.get_image_info(file_path)
                capacity = ImageProcessor.get_capacity_by_method(bits, method, w, h)
                total_capacity_bits += capacity
                valid_count += 1
            except Exception:
                continue

        if total_capacity_bits > 0 and valid_count > 0:
            total_bytes = total_capacity_bits // 8
            self.capacity_label.config(
                text=(
                    f"📊 Файлов: {valid_count}\n"
                    f"Метод: {STEGANO_METHODS.get(method, method)}\n"
                    f"Общая вместимость: {Utils.format_size(total_bytes)}"
                ),
                style="Success.TLabel"
            )
        else:
            self.capacity_label.config(
                text="⚠️ Не удалось рассчитать вместимость\n"
                     "Проверьте форматы файлов",
                style="Warning.TLabel"
            )

    def create_content(self):
        """Создает содержимое интерфейса с оптимизированной компоновкой для эффективного использования пространства"""
        # Создаем Notebook для разных операций в центре
        self.batch_notebook = ttk.Notebook(self.scrollable_frame)
        self.batch_notebook.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 10))

        # Создаем три вкладки с оптимизированным внутренним расположением
        self.hide_tab = self.create_hide_tab()
        self.batch_notebook.add(self.hide_tab, text="📤 Скрытие")

        self.extract_tab = self.create_extract_tab()
        self.batch_notebook.add(self.extract_tab, text="📥 Извлечение")

        self.analyze_tab = self.create_analyze_tab()
        self.batch_notebook.add(self.analyze_tab, text="🔍 Анализ")

    def create_hide_tab(self):
        """Создает улучшенную вкладку для пакетного скрытия с оптимизированной компоновкой"""
        tab = ttk.Frame(self.batch_notebook, style="Card.TFrame")

        # Используем grid для лучшей организации
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)  # Статусная панель будет расширяться

        # Верхняя панель с инструкциями
        instruction_frame = ttk.LabelFrame(tab, text="💡 Инструкция", padding=12, style="Card.TLabelframe")
        instruction_frame.grid(row=0, column=0, columnspan=2, sticky="nsew", padx=15, pady=10)

        instruction_text = (
            "1. Добавьте до 5 контейнеров-файлов для скрытия данных\n"
            "2. Укажите данные для скрытия (текст или файл)\n"
            "3. Выберите метод скрытия и настройки\n"
            "4. Укажите папку для сохранения результатов\n"
            "5. Нажмите '🚀 Начать пакетное скрытие'"
        )

        ttk.Label(
            instruction_frame,
            text=instruction_text,
            font=("Segoe UI", 10),
            justify=tk.LEFT,
            style="Secondary.TLabel"
        ).pack(padx=5, pady=5)

        # Основной контент с двумя колонками
        content_frame = ttk.Frame(tab, style="Card.TFrame")
        content_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=15, pady=5)
        content_frame.grid_columnconfigure(0, weight=2)  # Больше места для выбора файлов
        content_frame.grid_columnconfigure(1, weight=1)  # Меньше места для настроек
        content_frame.grid_rowconfigure(0, weight=1)

        # Левая колонка - выбор файлов и данные
        left_frame = ttk.Frame(content_frame, style="Card.TFrame")
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # Выбор контейнеров
        files_frame = ttk.LabelFrame(left_frame, text="📂 Файлы-контейнеры (макс. 5)", padding=12,
                                     style="Card.TLabelframe")
        files_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        # Верхняя панель с кнопками управления файлами
        files_control_frame = ttk.Frame(files_frame, style="Card.TFrame")
        files_control_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(
            files_control_frame,
            text="➕ Добавить файлы",
            style="Accent.TButton",
            command=self.add_files
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            files_control_frame,
            text="🗑️ Удалить выбранное",
            style="TButton",
            command=self.remove_selected_file  # Исправлено: добавлен обработчик
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            files_control_frame,
            text="🧹 Очистить список",
            style="TButton",
            command=self.clear_files  # Исправлено: добавлен обработчик
        ).pack(side=tk.LEFT, padx=(0, 5))

        # Список файлов с прокруткой
        list_frame = ttk.Frame(files_frame, style="Card.TFrame")
        list_frame.pack(fill=tk.BOTH, expand=True)

        # Создаем Treeview для более информативного отображения файлов
        columns = ("#", "Имя файла", "Тип", "Размер")
        self.files_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
            height=8
        )

        # Настройка заголовков
        self.files_tree.heading("#", text="#", command=lambda: self.sort_treeview(self.files_tree, "#", False))
        self.files_tree.heading("Имя файла", text="Имя файла",
                                command=lambda: self.sort_treeview(self.files_tree, "Имя файла", False))
        self.files_tree.heading("Тип", text="Тип", command=lambda: self.sort_treeview(self.files_tree, "Тип", False))
        self.files_tree.heading("Размер", text="Размер",
                                command=lambda: self.sort_treeview(self.files_tree, "Размер", False))

        # Ширина столбцов
        self.files_tree.column("#", width=30, anchor=tk.CENTER)
        self.files_tree.column("Имя файла", width=250, anchor=tk.W)
        self.files_tree.column("Тип", width=80, anchor=tk.CENTER)
        self.files_tree.column("Размер", width=80, anchor=tk.CENTER)

        # Полоса прокрутки
        tree_scroll = ttk.Scrollbar(list_frame, orient="vertical", command=self.files_tree.yview)
        self.files_tree.configure(yscrollcommand=tree_scroll.set)

        # Размещение
        self.files_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Привязка события выделения
        self.files_tree.bind("<<TreeviewSelect>>", self.on_file_select)

        # Данные для скрытия
        data_frame = ttk.LabelFrame(left_frame, text="📋 Данные для скрытия", padding=12, style="Card.TLabelframe")
        data_frame.pack(fill=tk.X, pady=(10, 0))

        # Тип данных
        type_frame = ttk.Frame(data_frame, style="Card.TFrame")
        type_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(type_frame, text="Тип данных:", font=("Segoe UI", 10), style="TLabel").pack(side=tk.LEFT)

        type_control_frame = ttk.Frame(type_frame, style="Card.TFrame")
        type_control_frame.pack(side=tk.LEFT, padx=10)

        ttk.Radiobutton(
            type_control_frame,
            text="Текст",
            variable=self.hide_data_type,
            value="text",
            command=self.update_hide_data_input,
            style="TRadiobutton"
        ).pack(side=tk.LEFT, padx=(0, 15))

        ttk.Radiobutton(
            type_control_frame,
            text="Файл",
            variable=self.hide_data_type,
            value="file",
            command=self.update_hide_data_input,
            style="TRadiobutton"
        ).pack(side=tk.LEFT)

        # Фреймы для текста и файла
        self.hide_text_frame = ttk.Frame(data_frame, style="Card.TFrame")
        self.hide_file_frame = ttk.Frame(data_frame, style="Card.TFrame")

        # Текстовое поле
        ttk.Label(self.hide_text_frame, text="Введите текст для скрытия:", font=("Segoe UI", 9),
                  style="Secondary.TLabel").pack(anchor=tk.W, pady=(0, 5))

        self.hide_text = scrolledtext.ScrolledText(
            self.hide_text_frame,
            height=6,
            wrap=tk.WORD,
            bg=self.app.colors["card"],
            fg=self.app.colors["text"],
            font=("Segoe UI", 10),
            padx=5,
            pady=5
        )
        self.hide_text.pack(fill=tk.BOTH, expand=True)
        self.hide_text.bind("<KeyRelease>", self.update_ui_state)

        # Выбор файла
        file_select_frame = ttk.Frame(self.hide_file_frame, style="Card.TFrame")
        file_select_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(file_select_frame, text="Файл для скрытия:", font=("Segoe UI", 10), style="TLabel").pack(side=tk.LEFT)

        ttk.Entry(
            file_select_frame,
            textvariable=self.hide_file_path,
            state='readonly',
            style="TEntry"
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))

        ttk.Button(
            file_select_frame,
            text="📂",
            command=self.select_hide_file,
            width=3,
            style="IconButton.TButton"
        ).pack(side=tk.LEFT)

        # Панель информации о файле
        self.file_info_label = ttk.Label(
            self.hide_file_frame,
            text="ℹ️ Информация о файле появится здесь",
            font=("Segoe UI", 9),
            style="Secondary.TLabel"
        )
        self.file_info_label.pack(fill=tk.X, pady=(5, 0))

        # Показываем правильный фрейм в зависимости от типа
        if self.hide_data_type.get() == "text":
            self.hide_text_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
            self.hide_file_frame.pack_forget()
        else:
            self.hide_file_frame.pack(fill=tk.X, pady=(10, 0))
            self.hide_text_frame.pack_forget()

        # Правая колонка - настройки и управление
        right_frame = ttk.Frame(content_frame, style="Card.TFrame")
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right_frame.grid_rowconfigure(3, weight=1)  # Дает пространство для кнопки запуска внизу

        # Настройки скрытия
        settings_frame = ttk.LabelFrame(right_frame, text="⚙️ Настройки скрытия", padding=15, style="Card.TLabelframe")
        settings_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 15))

        # Метод скрытия
        method_frame = ttk.Frame(settings_frame, style="Card.TFrame")
        method_frame.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(method_frame, text="Метод скрытия:", font=("Segoe UI", 10), style="TLabel").pack(side=tk.LEFT)

        method_combo = ttk.Combobox(
            method_frame,
            textvariable=self.method_var,
            values=list(STEGANO_METHODS.keys()),
            state="readonly",
            width=25
        )
        method_combo.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))
        method_combo.bind("<<ComboboxSelected>>", lambda e: self.update_capacity_info())

        # Пароль
        password_frame = ttk.Frame(settings_frame, style="Card.TFrame")
        password_frame.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(password_frame, text="Пароль (опционально):", font=("Segoe UI", 10), style="TLabel").pack(
            side=tk.LEFT)

        ttk.Entry(
            password_frame,
            textvariable=self.hide_password,
            show="●",
            style="TEntry"
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))

        # Параметры вывода
        output_frame = ttk.LabelFrame(right_frame, text="📁 Параметры вывода", padding=15, style="Card.TLabelframe")
        output_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 15))

        # Папка сохранения
        dir_frame = ttk.Frame(output_frame, style="Card.TFrame")
        dir_frame.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(dir_frame, text="Папка для сохранения:", font=("Segoe UI", 10), style="TLabel").pack(side=tk.LEFT)

        output_dir_entry = ttk.Entry(
            dir_frame,
            textvariable=self.output_dir,
            style="TEntry"
        )
        output_dir_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))

        ttk.Button(
            dir_frame,
            text="📂",
            command=self.select_output_dir,
            width=3,
            style="IconButton.TButton"
        ).pack(side=tk.RIGHT)

        # Опции сохранения
        options_frame = ttk.Frame(output_frame, style="Card.TFrame")
        options_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Checkbutton(
            options_frame,
            text="Перезаписывать существующие файлы",
            variable=self.overwrite_var,
            style="TCheckbutton"
        ).pack(anchor=tk.W)

        # Кнопка запуска - вынесена отдельно для большей видимости
        self.hide_button = ttk.Button(
            right_frame,
            text="🚀 Начать пакетное скрытие",
            style="Accent.TButton",
            command=self.start_batch_hide,
            state="disabled"
        )
        self.hide_button.grid(row=2, column=0, sticky="nsew", pady=(10, 0))

        # Информация о вместимости (занимает оставшееся пространство)
        capacity_frame = ttk.LabelFrame(right_frame, text="📊 Вместимость", padding=15, style="Card.TLabelframe")
        capacity_frame.grid(row=3, column=0, sticky="nsew", pady=(10, 0))

        self.capacity_label = ttk.Label(
            capacity_frame,
            text="ℹ️ Информация о вместимости появится после выбора файла",
            font=("Segoe UI", 9),
            style="Secondary.TLabel",
            wraplength=350
        )
        self.capacity_label.pack(fill=tk.X, pady=(5, 0))

        return tab

    def create_extract_tab(self):
        """Создает улучшенную вкладку для пакетного извлечения"""
        tab = ttk.Frame(self.batch_notebook, style="Card.TFrame")

        # Используем grid для лучшей организации
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(1, weight=1)

        # Верхняя панель с инструкциями
        instruction_frame = ttk.LabelFrame(tab, text="💡 Инструкция", padding=12, style="Card.TLabelframe")
        instruction_frame.grid(row=0, column=0, columnspan=2, sticky="nsew", padx=15, pady=10)

        instruction_text = (
            "1. Добавьте до 5 файлов со скрытыми данными\n"
            "2. Укажите пароль и метод извлечения (или оставьте для автоопределения)\n"
            "3. Выберите папку для сохранения извлеченных данных\n"
            "4. Нажмите '🚀 Начать пакетное извлечение'"
        )

        ttk.Label(
            instruction_frame,
            text=instruction_text,
            font=("Segoe UI", 10),
            justify=tk.LEFT,
            style="Secondary.TLabel"
        ).pack(padx=5, pady=5)

        # Основной контент с двумя колонками
        content_frame = ttk.Frame(tab, style="Card.TFrame")
        content_frame.grid(row=1, column=0, columnspan=2, sticky="nsew", padx=15, pady=5)
        content_frame.grid_columnconfigure(0, weight=2)  # Больше места для файлов
        content_frame.grid_columnconfigure(1, weight=1)  # Меньше места для настроек
        content_frame.grid_rowconfigure(0, weight=1)

        # Левая колонка - выбор файлов
        left_frame = ttk.Frame(content_frame, style="Card.TFrame")
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # Выбор файлов
        files_frame = ttk.LabelFrame(left_frame, text="📂 Файлы со скрытыми данными (макс. 5)", padding=12,
                                     style="Card.TLabelframe")
        files_frame.pack(fill=tk.BOTH, expand=True)

        # Кнопки управления файлами
        files_control_frame = ttk.Frame(files_frame, style="Card.TFrame")
        files_control_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(
            files_control_frame,
            text="➕ Добавить файлы",
            style="Accent.TButton",
            command=self.add_extract_files
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            files_control_frame,
            text="🗑️ Удалить выбранное",  # Исправлено: кнопка теперь работает
            style="TButton",
            command=self.remove_selected_extract_file
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            files_control_frame,
            text="🧹 Очистить список",  # Исправлено: кнопка теперь работает
            style="TButton",
            command=lambda: [self.selected_extract_files.clear(), self.update_extract_files_list()]
        ).pack(side=tk.LEFT, padx=(0, 5))

        # Список файлов
        list_frame = ttk.Frame(files_frame, style="Card.TFrame")
        list_frame.pack(fill=tk.BOTH, expand=True)

        # Treeview для файлов
        columns = ("#", "Имя файла", "Тип", "Размер")
        self.extract_files_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
            height=10
        )

        # Настройка заголовков
        self.extract_files_tree.heading("#", text="#",
                                        command=lambda: self.sort_treeview(self.extract_files_tree, "#", False))
        self.extract_files_tree.heading("Имя файла", text="Имя файла",
                                        command=lambda: self.sort_treeview(self.extract_files_tree, "Имя файла", False))
        self.extract_files_tree.heading("Тип", text="Тип",
                                        command=lambda: self.sort_treeview(self.extract_files_tree, "Тип", False))
        self.extract_files_tree.heading("Размер", text="Размер",
                                        command=lambda: self.sort_treeview(self.extract_files_tree, "Размер", False))

        # Ширина столбцов
        self.extract_files_tree.column("#", width=30, anchor=tk.CENTER)
        self.extract_files_tree.column("Имя файла", width=250, anchor=tk.W)
        self.extract_files_tree.column("Тип", width=80, anchor=tk.CENTER)
        self.extract_files_tree.column("Размер", width=80, anchor=tk.CENTER)

        # Полоса прокрутки
        extract_scroll = ttk.Scrollbar(list_frame, orient="vertical", command=self.extract_files_tree.yview)
        self.extract_files_tree.configure(yscrollcommand=extract_scroll.set)

        # Размещение
        self.extract_files_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        extract_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Привязка события выделения
        self.extract_files_tree.bind("<<TreeviewSelect>>", self.on_extract_file_select)

        # Правая колонка - настройки
        right_frame = ttk.Frame(content_frame, style="Card.TFrame")
        right_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        right_frame.grid_rowconfigure(3, weight=1)  # Дает пространство для кнопки запуска внизу

        # Настройки извлечения
        settings_frame = ttk.LabelFrame(right_frame, text="⚙️ Настройки извлечения", padding=15,
                                        style="Card.TLabelframe")
        settings_frame.grid(row=0, column=0, sticky="nsew", pady=(0, 15))

        # Пароль
        password_frame = ttk.Frame(settings_frame, style="Card.TFrame")
        password_frame.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(password_frame, text="Пароль:", font=("Segoe UI", 10), style="TLabel").pack(side=tk.LEFT)

        ttk.Entry(
            password_frame,
            textvariable=self.extract_password,
            show="●",
            style="TEntry"
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))

        # Метод
        method_frame = ttk.Frame(settings_frame, style="Card.TFrame")
        method_frame.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(method_frame, text="Метод (авто если не указан):", font=("Segoe UI", 10), style="TLabel").pack(
            side=tk.LEFT)

        method_combo = ttk.Combobox(
            method_frame,
            textvariable=self.extract_method,
            values=["", "lsb", "noise", "aelsb", "hill", "audio_lsb", "jpeg_dct"],
            state="readonly",
            width=25
        )
        method_combo.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(10, 0))

        # Параметры вывода
        output_frame = ttk.LabelFrame(right_frame, text="📁 Параметры вывода", padding=15, style="Card.TLabelframe")
        output_frame.grid(row=1, column=0, sticky="nsew", pady=(0, 15))

        # Папка сохранения
        dir_frame = ttk.Frame(output_frame, style="Card.TFrame")
        dir_frame.pack(fill=tk.X, pady=(0, 12))

        ttk.Label(dir_frame, text="Папка для сохранения:", font=("Segoe UI", 10), style="TLabel").pack(side=tk.LEFT)

        output_dir_entry = ttk.Entry(
            dir_frame,
            textvariable=self.extract_output_dir,
            style="TEntry"
        )
        output_dir_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(5, 5))

        ttk.Button(
            dir_frame,
            text="📂",
            command=self.select_extract_output_dir,
            width=3,
            style="IconButton.TButton"
        ).pack(side=tk.RIGHT)

        # Опции сохранения
        options_frame = ttk.Frame(output_frame, style="Card.TFrame")
        options_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Checkbutton(
            options_frame,
            text="Автоматически сохранять извлеченные данные",
            variable=self.auto_save_var,
            style="TCheckbutton"
        ).pack(anchor=tk.W)

        # Кнопка запуска
        self.extract_button = ttk.Button(
            right_frame,
            text="🚀 Начать пакетное извлечение",
            style="Accent.TButton",
            command=self.start_batch_extract,
            state="disabled"
        )
        self.extract_button.grid(row=2, column=0, sticky="nsew", pady=(10, 0))

        # Информация об извлечении (занимает оставшееся пространство)
        info_frame = ttk.LabelFrame(right_frame, text="ℹ️ Информация", padding=15, style="Card.TLabelframe")
        info_frame.grid(row=3, column=0, sticky="nsew", pady=(10, 0))

        info_text = (
            "⚠️ Если файл содержит данные, скрытые с использованием пароля,\n"
            "неправильный пароль приведет к ошибке извлечения.\n\n"
            "🔍 Программа может автоматически определить метод извлечения,\n"
            "если оставить поле метода пустым."
        )

        ttk.Label(
            info_frame,
            text=info_text,
            font=("Segoe UI", 9),
            style="Secondary.TLabel",
            justify=tk.LEFT
        ).pack(fill=tk.X, pady=5)

        return tab

    def create_analyze_tab(self):
        """Создает улучшенную вкладку для пакетного анализа"""
        tab = ttk.Frame(self.batch_notebook, style="Card.TFrame")

        # Используем grid для лучшей организации
        tab.grid_columnconfigure(0, weight=1)
        tab.grid_rowconfigure(2, weight=1)  # Результаты будут расширяться

        # Верхняя панель с инструкциями
        instruction_frame = ttk.LabelFrame(tab, text="💡 Инструкция", padding=12, style="Card.TLabelframe")
        instruction_frame.grid(row=0, column=0, sticky="nsew", padx=15, pady=10)

        instruction_text = (
            "1. Добавьте до 5 файлов для анализа\n"
            "2. Нажмите '🔍 Начать анализ' для проверки файлов\n"
            "3. Просмотрите результаты в таблице ниже\n"
            "4. Экспортируйте результаты при необходимости"
        )

        ttk.Label(
            instruction_frame,
            text=instruction_text,
            font=("Segoe UI", 10),
            justify=tk.LEFT,
            style="Secondary.TLabel"
        ).pack(padx=5, pady=5)

        # Панель управления
        control_frame = ttk.Frame(tab, style="Card.TFrame")
        control_frame.grid(row=1, column=0, sticky="nsew", padx=15, pady=5)

        # Выбор файлов
        files_frame = ttk.LabelFrame(control_frame, text="📂 Файлы для анализа (макс. 5)", padding=12,
                                     style="Card.TLabelframe")
        files_frame.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        # Кнопки управления файлами
        files_control_frame = ttk.Frame(files_frame, style="Card.TFrame")
        files_control_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(
            files_control_frame,
            text="➕ Добавить файлы",
            style="Accent.TButton",
            command=self.add_analyze_files
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            files_control_frame,
            text="🗑️ Удалить выбранное",  # Исправлено: кнопка теперь работает
            style="TButton",
            command=self.remove_selected_analyze_file
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            files_control_frame,
            text="🧹 Очистить список",  # Исправлено: кнопка теперь работает
            style="TButton",
            command=lambda: [self.selected_analyze_files.clear(), self.update_analyze_files_list()]
        ).pack(side=tk.LEFT, padx=(0, 5))

        # Список файлов
        list_frame = ttk.Frame(files_frame, style="Card.TFrame")
        list_frame.pack(fill=tk.X)

        # Treeview для файлов
        columns = ("#", "Имя файла", "Тип", "Размер")
        self.analyze_files_tree = ttk.Treeview(
            list_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
            height=4
        )

        # Настройка заголовков
        self.analyze_files_tree.heading("#", text="#",
                                        command=lambda: self.sort_treeview(self.analyze_files_tree, "#", False))
        self.analyze_files_tree.heading("Имя файла", text="Имя файла",
                                        command=lambda: self.sort_treeview(self.analyze_files_tree, "Имя файла", False))
        self.analyze_files_tree.heading("Тип", text="Тип",
                                        command=lambda: self.sort_treeview(self.analyze_files_tree, "Тип", False))
        self.analyze_files_tree.heading("Размер", text="Размер",
                                        command=lambda: self.sort_treeview(self.analyze_files_tree, "Размер", False))

        # Ширина столбцов
        self.analyze_files_tree.column("#", width=30, anchor=tk.CENTER)
        self.analyze_files_tree.column("Имя файла", width=200, anchor=tk.W)
        self.analyze_files_tree.column("Тип", width=80, anchor=tk.CENTER)
        self.analyze_files_tree.column("Размер", width=80, anchor=tk.CENTER)

        # Полоса прокрутки
        analyze_scroll = ttk.Scrollbar(list_frame, orient="vertical", command=self.analyze_files_tree.yview)
        self.analyze_files_tree.configure(yscrollcommand=analyze_scroll.set)

        # Размещение
        self.analyze_files_tree.pack(side=tk.LEFT, fill=tk.X, expand=True)
        analyze_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Привязка события выделения
        self.analyze_files_tree.bind("<<TreeviewSelect>>", self.on_analyze_file_select)

        # Кнопка запуска анализа
        btn_frame = ttk.Frame(control_frame, style="Card.TFrame")
        btn_frame.pack(side=tk.RIGHT, padx=10)

        self.analyze_button = ttk.Button(
            btn_frame,
            text="🔍 Начать анализ",
            style="Accent.TButton",
            command=self.start_batch_analyze,
            state="disabled"
        )
        self.analyze_button.pack(pady=5)

        # Результаты анализа
        results_frame = ttk.LabelFrame(tab, text="📊 Результаты анализа", padding=15, style="Card.TLabelframe")
        results_frame.grid(row=2, column=0, sticky="nsew", padx=15, pady=(5, 0))
        results_frame.grid_rowconfigure(0, weight=1)
        results_frame.grid_columnconfigure(0, weight=1)

        # Treeview для результатов
        result_columns = ("#", "Файл", "Содержит данные", "Метод", "Размер данных", "Вместимость")
        self.results_tree = ttk.Treeview(
            results_frame,
            columns=result_columns,
            show="headings",
            selectmode="browse"
        )

        # Настройка заголовков
        self.results_tree.heading("#", text="#")
        self.results_tree.heading("Файл", text="Файл")
        self.results_tree.heading("Содержит данные", text="Содержит данные")
        self.results_tree.heading("Метод", text="Метод")
        self.results_tree.heading("Размер данных", text="Размер данных")
        self.results_tree.heading("Вместимость", text="Вместимость")

        # Ширина столбцов
        self.results_tree.column("#", width=30, anchor=tk.CENTER)
        self.results_tree.column("Файл", width=180, anchor=tk.W)
        self.results_tree.column("Содержит данные", width=120, anchor=tk.CENTER)
        self.results_tree.column("Метод", width=100, anchor=tk.CENTER)
        self.results_tree.column("Размер данных", width=120, anchor=tk.CENTER)
        self.results_tree.column("Вместимость", width=120, anchor=tk.CENTER)

        # Полоса прокрутки
        results_scroll = ttk.Scrollbar(results_frame, orient="vertical", command=self.results_tree.yview)
        self.results_tree.configure(yscrollcommand=results_scroll.set)

        # Размещение
        self.results_tree.grid(row=0, column=0, sticky="nsew")
        results_scroll.grid(row=0, column=1, sticky="ns")

        # Привязка событий для обновления состояния кнопки
        self.analyze_files_tree.bind("<<TreeviewSelect>>", lambda e: self.update_ui_state())

        return tab

    def create_status_panel(self):
        """Создает улучшенную статусную панель"""
        status_frame = ttk.LabelFrame(self.parent, text="📊 Статус обработки", padding=12, style="Card.TLabelframe")
        status_frame.pack(fill=tk.X, padx=20, pady=(0, 20))

        # Прогресс
        progress_frame = ttk.Frame(status_frame, style="Card.TFrame")
        progress_frame.pack(fill=tk.X, pady=(0, 10))

        self.batch_progress_var = tk.DoubleVar()
        self.batch_progress = ttk.Progressbar(
            progress_frame,
            variable=self.batch_progress_var,
            maximum=100,
            style="TProgressbar"
        )
        self.batch_progress.pack(fill=tk.X, pady=(0, 5))

        # Статус
        self.batch_status_label = ttk.Label(
            progress_frame,
            text="✅ Готов к обработке",
            font=("Segoe UI", 10),
            style="TLabel"
        )
        self.batch_status_label.pack(anchor="w")

        # Статистика
        stats_frame = ttk.Frame(status_frame, style="Card.TFrame")
        stats_frame.pack(fill=tk.X)

        # Текущая операция
        self.current_operation_label = ttk.Label(
            stats_frame,
            text="Текущая операция: нет",
            font=("Segoe UI", 9),
            style="Secondary.TLabel"
        )
        self.current_operation_label.pack(side=tk.LEFT, padx=(0, 20))

        # Статистика в ряд
        stats_container = ttk.Frame(stats_frame, style="Card.TFrame")
        stats_container.pack(fill=tk.X)

        self.stats_label = ttk.Label(
            stats_container,
            text="Всего: 0 | Обработано: 0 | Успешно: 0 | Ошибки: 0",
            font=("Segoe UI", 9),
            style="Secondary.TLabel"
        )
        self.stats_label.pack(side=tk.LEFT)

        # Кнопки управления
        control_frame = ttk.Frame(status_frame, style="Card.TFrame")
        control_frame.pack(fill=tk.X, pady=(10, 0))

        self.stop_button = ttk.Button(  # Сохраняем ссылку на кнопку остановки
            control_frame,
            text="⏹️ Остановить обработку",
            style="TButton",
            command=self.stop_processing,
            state="disabled"  # Начинаем с отключенного состояния
        )
        self.stop_button.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(
            control_frame,
            text="📊 Экспорт результатов",
            style="TButton",
            command=self.export_batch_results
        ).pack(side=tk.LEFT)

    # Методы управления состоянием интерфейса
    def update_ui_state(self, event=None):
        """Обновляет состояние UI элементов на основе текущих данных"""
        # Для вкладки скрытия
        has_files = len(self.selected_files) > 0
        has_data = False

        if self.hide_data_type.get() == "text":
            text = self.hide_text.get("1.0", tk.END).strip()
            has_data = len(text) > 0
        else:
            has_data = bool(self.hide_file_path.get())

        output_dir_valid = bool(self.output_dir.get()) and os.path.isdir(self.output_dir.get())

        # Обновляем состояние кнопки для скрытия
        self.hide_button.config(state="normal" if (has_files and has_data and output_dir_valid) else "disabled")

        # Для вкладки извлечения
        has_extract_files = len(self.selected_extract_files) > 0
        extract_output_dir_valid = bool(self.extract_output_dir.get()) and os.path.isdir(self.extract_output_dir.get())

        # Обновляем состояние кнопки для извлечения
        self.extract_button.config(state="normal" if (has_extract_files and extract_output_dir_valid) else "disabled")

        # Для вкладки анализа
        has_analyze_files = len(self.selected_analyze_files) > 0

        # Обновляем состояние кнопки для анализа
        self.analyze_button.config(state="normal" if has_analyze_files else "disabled")

        # Обновляем состояние кнопки остановки
        self.stop_button.config(state="normal" if self.processing else "disabled")

    def on_file_select(self, event):
        """Обрабатывает выбор файла в списке"""
        selection = self.files_tree.selection()
        if selection:
            self.current_selected_index = self.files_tree.index(selection[0])
        else:
            self.current_selected_index = None
        self.update_ui_state()

    def on_extract_file_select(self, event):
        """Обрабатывает выбор файла в списке для извлечения"""
        selection = self.extract_files_tree.selection()
        if selection:
            self.current_selected_index = self.extract_files_tree.index(selection[0])
        else:
            self.current_selected_index = None
        self.update_ui_state()

    def on_analyze_file_select(self, event):
        """Обрабатывает выбор файла в списке для анализа"""
        selection = self.analyze_files_tree.selection()
        if selection:
            self.current_selected_index = self.analyze_files_tree.index(selection[0])
        else:
            self.current_selected_index = None
        self.update_ui_state()

    # Методы управления файлами
    def add_files(self):
        """Добавляет файлы в список контейнеров"""
        files = filedialog.askopenfilenames(
            title="Выберите файлы-контейнеры",
            filetypes=SUPPORTED_FORMATS,
            initialdir=self.app.last_open_dir
        )

        if not files:
            return

        for file in files:
            if file not in self.selected_files:
                if len(self.selected_files) >= 5:
                    messagebox.showwarning("Ограничение", "Максимальное количество файлов - 5")
                    break

                file_info = Utils.get_file_info(file)
                file_type = file_info.get("type", "unknown").capitalize()
                file_size = file_info.get("size_formatted", "N/A")

                self.selected_files.append(file)
                self.files_tree.insert(
                    "", "end",
                    values=(len(self.selected_files), os.path.basename(file), file_type, file_size)
                )

        self.update_ui_state()

    def remove_selected_file(self):
        """Удаляет выбранный файл из списка"""
        selected = self.files_tree.selection()
        if not selected:
            messagebox.showinfo("Информация", "Выберите файл для удаления")
            return

        item = selected[0]
        index = self.files_tree.index(item)

        if 0 <= index < len(self.selected_files):
            del self.selected_files[index]
            self.files_tree.delete(item)

            # Перенумеровываем оставшиеся файлы
            for i, item_id in enumerate(self.files_tree.get_children()):
                values = self.files_tree.item(item_id, "values")
                self.files_tree.item(item_id, values=(i + 1, values[1], values[2], values[3]))

        self.update_ui_state()

    def clear_files(self):
        """Очищает список файлов"""
        self.selected_files = []
        self.files_tree.delete(*self.files_tree.get_children())
        self.update_ui_state()

    def select_hide_file(self):
        """Выбирает файл для скрытия"""
        file = filedialog.askopenfilename(
            title="Выберите файл для скрытия",
            initialdir=self.app.last_open_dir
        )

        if file:
            file_size = os.path.getsize(file) / (1024 * 1024)
            if file_size > CONFIG["MAX_FILE_SIZE_MB"]:
                messagebox.showwarning("⚠️ Слишком большой файл",
                                       f"Максимальный размер файла: {CONFIG['MAX_FILE_SIZE_MB']} МБ")
                return

            self.hide_file_path.set(file)
            self.app.last_open_dir = os.path.dirname(file)

            # Показываем информацию о файле
            file_info = Utils.get_file_info(file)
            info_text = f"📄 {os.path.basename(file)} • {file_info.get('size_formatted', 'N/A')}"
            if file_info.get("type") == "image":
                info_text += f" • {file_info.get('dimensions', '')}"
            elif file_info.get("type") == "audio":
                info_text += f" • {file_info.get('duration', '')}"

            self.file_info_label.config(text=info_text)

            self.update_ui_state()

    def select_output_dir(self):
        """Выбирает выходную директорию"""
        directory = filedialog.askdirectory(
            title="Выберите папку для сохранения",
            initialdir=self.output_dir.get()
        )

        if directory:
            self.output_dir.set(directory)
            self.update_ui_state()

    def update_hide_data_input(self):
        """Обновляет поле ввода данных в зависимости от типа"""
        if self.hide_data_type.get() == "text":
            self.hide_file_frame.pack_forget()
            self.hide_text_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        else:
            self.hide_text_frame.pack_forget()
            self.hide_file_frame.pack(fill=tk.X, pady=(10, 0))

        self.update_ui_state()

    # Методы обработки
    def start_batch_processing(self):
        """Начинает пакетную обработку и обновляет состояние интерфейса"""
        self.processing = True
        self.update_ui_state()
        self.current_operation_label.config(text=f"Текущая операция: {self.current_operation}")

    def complete_batch_processing(self):
        """Завершает пакетную обработку и обновляет состояние интерфейса"""
        self.processing = False
        self.update_ui_state()
        self.current_operation_label.config(text="Текущая операция: нет")
        self.batch_status_label.config(text="✅ Обработка завершена")

    def stop_processing(self):
        """Останавливает обработку"""
        if self.processing:
            self._batch_cancel_event.set()
            self.batch_processor.cancel_processing()
            self.batch_status_label.config(text="⏹️ Остановка после текущего шага...")
            self.app.notification_manager.show_notification(
                "Обработка была остановлена пользователем",
                "info",
                duration=3000
            )
        else:
            messagebox.showinfo("Информация", "Обработка не выполняется")

    # Дополнительные вспомогательные методы
    def sort_treeview(self, tree, col, reverse):
        """Сортирует Treeview по указанному столбцу"""
        data = [(tree.set(child, col), child) for child in tree.get_children('')]

        # Обработка числовых значений
        if col in ["#", "Размер"]:
            try:
                data.sort(key=lambda x: float(x[0].replace('KB', '').replace('MB', '').replace(',', '').strip()),
                          reverse=reverse)
            except:
                data.sort(key=lambda x: x[0], reverse=reverse)
        else:
            data.sort(key=lambda x: x[0], reverse=reverse)

        for index, (val, child) in enumerate(data):
            tree.move(child, '', index)

        # Альтернируем цвета строк
        for i, child in enumerate(tree.get_children()):
            if i % 2 == 0:
                tree.tag_configure('evenrow', background=self.app.colors["card"])
                tree.item(child, tags=('evenrow',))
            else:
                tree.item(child, tags=())

    # Дополнительные методы для работы с извлечением и анализом
    def add_extract_files(self):
        """Добавляет файлы для извлечения"""
        files = filedialog.askopenfilenames(
            title="Выберите стего-файлы",
            filetypes=SUPPORTED_FORMATS,
            initialdir=self.app.last_open_dir
        )

        if not files:
            return

        for file in files:
            if file not in self.selected_extract_files:
                if len(self.selected_extract_files) >= 5:
                    messagebox.showwarning("Ограничение", "Максимальное количество файлов - 5")
                    break

                file_info = Utils.get_file_info(file)
                file_type = file_info.get("type", "unknown").capitalize()
                file_size = file_info.get("size_formatted", "N/A")

                self.selected_extract_files.append(file)
                self.extract_files_tree.insert(
                    "", "end",
                    values=(len(self.selected_extract_files), os.path.basename(file), file_type, file_size)
                )

        self.update_ui_state()

    def remove_selected_extract_file(self):
        """Удаляет выбранный файл из списка для извлечения"""
        selected = self.extract_files_tree.selection()
        if not selected:
            messagebox.showinfo("Информация", "Выберите файл для удаления")
            return

        item = selected[0]
        index = self.extract_files_tree.index(item)

        if 0 <= index < len(self.selected_extract_files):
            del self.selected_extract_files[index]
            self.extract_files_tree.delete(item)

            # Перенумеровываем оставшиеся файлы
            for i, item_id in enumerate(self.extract_files_tree.get_children()):
                values = self.extract_files_tree.item(item_id, "values")
                self.extract_files_tree.item(item_id, values=(i + 1, values[1], values[2], values[3]))

        self.update_ui_state()

    def select_extract_output_dir(self):
        """Выбирает выходную директорию для извлечения"""
        directory = filedialog.askdirectory(
            title="Выберите папку для сохранения извлеченных данных",
            initialdir=self.extract_output_dir.get()
        )

        if directory:
            self.extract_output_dir.set(directory)
            self.update_ui_state()

    def update_extract_files_list(self):
        """Обновляет список файлов для извлечения"""
        self.extract_files_tree.delete(*self.extract_files_tree.get_children())
        for i, file in enumerate(self.selected_extract_files):
            file_info = Utils.get_file_info(file)
            file_type = file_info.get("type", "unknown").capitalize()
            file_size = file_info.get("size_formatted", "N/A")
            self.extract_files_tree.insert(
                "", "end",
                values=(i + 1, os.path.basename(file), file_type, file_size)
            )

    # Дополнительные методы для работы с анализом
    def add_analyze_files(self):
        """Добавляет файлы для анализа"""
        files = filedialog.askopenfilenames(
            title="Выберите файлы для анализа",
            filetypes=SUPPORTED_FORMATS,
            initialdir=self.app.last_open_dir
        )

        if not files:
            return

        for file in files:
            if file not in self.selected_analyze_files:
                if len(self.selected_analyze_files) >= 5:
                    messagebox.showwarning("Ограничение", "Максимальное количество файлов - 5")
                    break

                file_info = Utils.get_file_info(file)
                file_type = file_info.get("type", "unknown").capitalize()
                file_size = file_info.get("size_formatted", "N/A")

                self.selected_analyze_files.append(file)
                self.analyze_files_tree.insert(
                    "", "end",
                    values=(len(self.selected_analyze_files), os.path.basename(file), file_type, file_size)
                )

        self.update_ui_state()

    def remove_selected_analyze_file(self):
        """Удаляет выбранный файл из списка для анализа"""
        selected = self.analyze_files_tree.selection()
        if not selected:
            messagebox.showinfo("Информация", "Выберите файл для удаления")
            return

        item = selected[0]
        index = self.analyze_files_tree.index(item)

        if 0 <= index < len(self.selected_analyze_files):
            del self.selected_analyze_files[index]
            self.analyze_files_tree.delete(item)

            # Перенумеровываем оставшиеся файлы
            for i, item_id in enumerate(self.analyze_files_tree.get_children()):
                values = self.analyze_files_tree.item(item_id, "values")
                self.analyze_files_tree.item(item_id, values=(i + 1, values[1], values[2], values[3]))

        self.update_ui_state()

    def update_analyze_files_list(self):
        """Обновляет список файлов для анализа"""
        self.analyze_files_tree.delete(*self.analyze_files_tree.get_children())
        for i, file in enumerate(self.selected_analyze_files):
            file_info = Utils.get_file_info(file)
            file_type = file_info.get("type", "unknown").capitalize()
            file_size = file_info.get("size_formatted", "N/A")
            self.analyze_files_tree.insert(
                "", "end",
                values=(i + 1, os.path.basename(file), file_type, file_size)
            )

    # Остальные методы остаются без изменений
    def clear_all(self):
        """Очищает все списки и результаты"""
        # Очистка списков
        self.selected_files = []
        self.selected_extract_files = []
        self.selected_analyze_files = []

        # Очистка результатов
        if hasattr(self, 'results_tree'):
            self.results_tree.delete(*self.results_tree.get_children())

        # Очистка виджетов
        self.files_tree.delete(*self.files_tree.get_children())
        self.extract_files_tree.delete(*self.extract_files_tree.get_children())
        self.analyze_files_tree.delete(*self.analyze_files_tree.get_children())

        # Очистка полей ввода
        if hasattr(self, 'hide_text'):
            self.hide_text.delete("1.0", tk.END)
        self.hide_file_path.set("")
        self.hide_password.set("")
        self.extract_password.set("")
        self.extract_method.set("")

        # Сброс состояния обработки
        self.processing = False
        self.batch_progress_var.set(0)
        self.batch_status_label.config(text="✅ Готов к обработке")
        self.current_operation_label.config(text="Текущая операция: нет")
        self.stats_label.config(text="Всего: 0 | Обработано: 0 | Успешно: 0 | Ошибки: 0")

        # Обновление состояния кнопок
        self.update_ui_state()

        messagebox.showinfo("Очистка", "Все списки и результаты очищены")

    def show_help(self):
        """Показывает помощь по пакетной обработке"""
        help_text = """
📚 Помощь по пакетной обработке

🎯 ОСНОВНЫЕ ВОЗМОЖНОСТИ:
• Скрытие данных в до 5 контейнерах одновременно
• Извлечение данных из до 5 стего-файлов одновременно
• Анализ до 5 файлов на наличие скрытых данных
• Автоматическое определение методов при извлечении
• Подробная статистика и отчеты об операциях

📋 ПРАВИЛА ИСПОЛЬЗОВАНИЯ:
1. Для скрытия данных:
   - Выберите до 5 контейнеров (PNG, BMP, TIFF, TGA, JPG, WAV)
   - Укажите данные для скрытия (текст или файл)
   - Выберите метод скрытия и настройки
   - Укажите папку для сохранения результатов
   - Нажмите "🚀 Начать пакетное скрытие"

2. Для извлечения данных:
   - Выберите до 5 стего-файлов
   - Укажите пароль (если требуется)
   - Выберите метод или оставьте для автоопределения
   - Укажите папку для сохранения результатов
   - Нажмите "🚀 Начать пакетное извлечение"

3. Для анализа:
   - Выберите до 5 файлов для проверки
   - Нажмите "🔍 Начать анализ"
   - Просмотрите результаты в таблице

💡 СОВЕТЫ:
• Убедитесь, что достаточно свободного места на диске
• Используйте lossless-форматы (PNG, BMP) для максимальной вместимости
• Для аудио используйте WAV формат без сжатия
• Регулярно сохраняйте отчеты об операциях
• При ошибках проверяйте логи для диагностики проблем

⚠️ ОГРАНИЧЕНИЯ:
• Максимум 5 файлов за одну операцию
• Максимальный размер скрываемого файла: 100 МБ
• Все файлы обрабатываются с одинаковыми настройками

🔄 УПРАВЛЕНИЕ:
• Используйте кнопки "➕ Добавить файлы" и "🗑️ Удалить выбранное" для управления списками
• Нажмите "🧹 Очистить список" для полной очистки
• "⏹️ Остановить обработку" прекратит текущую операцию
• "📊 Экспорт результатов" сохранит отчет в JSON формате
        """

        help_window = tk.Toplevel(self.app.root)
        help_window.title("📚 Помощь по пакетной обработке")
        help_window.geometry("800x600")
        help_window.transient(self.app.root)
        _make_modal(help_window)

        # Текст помощи с прокруткой
        text_frame = ttk.Frame(help_window)
        text_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        text_area = scrolledtext.ScrolledText(
            text_frame,
            wrap=tk.WORD,
            font=("Segoe UI", 10),
            bg=self.app.colors["card"],
            fg=self.app.colors["text"],
            padx=10,
            pady=10
        )
        text_area.pack(fill=tk.BOTH, expand=True)
        text_area.insert("1.0", help_text)
        text_area.config(state=tk.DISABLED)

        # Кнопка закрытия
        ttk.Button(
            help_window,
            text="❌ Закрыть",
            style="Accent.TButton",
            command=help_window.destroy
        ).pack(pady=10)

    def export_batch_results(self):
        """Экспортирует результаты обработки"""
        if self.total_files == 0:
            messagebox.showwarning("Ошибка", "Нет результатов для экспорта")
            return
        batch_thread = getattr(self, "_batch_thread", None)
        if batch_thread is not None and batch_thread.is_alive():
            messagebox.showinfo("Информация", "Дождитесь завершения пакетной обработки перед экспортом.")
            return

        file_path = filedialog.asksaveasfilename(
            title="Сохранить результаты",
            defaultextension=".json",
            filetypes=[("JSON файлы", "*.json"), ("Все файлы", "*.*")],
            initialdir=self.app.last_save_dir
        )

        if file_path:
            try:
                export_data = self._build_batch_export()

                # Сохраняем файл
                payload = json.dumps(export_data, indent=2, ensure_ascii=False, default=str).encode("utf-8")
                _atomic_write_bytes(file_path, payload)

                messagebox.showinfo("Успех", f"Результаты успешно экспортированы в файл:\n{file_path}")
                self.app.last_save_dir = os.path.dirname(file_path)
                self.app.show_toast("✅ Результаты экспортированы")

            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось экспортировать результаты:\n{str(e)}")

    def _build_batch_export(self) -> dict:
        """Снимок фактических результатов последнего запуска, независимо от активной вкладки."""
        batch_processor = getattr(self, "batch_processor", None)
        tasks = getattr(self, "_last_batch_tasks", None)
        if not tasks and batch_processor is not None:
            tasks = batch_processor.batch_queue
        tasks = list(tasks or [])
        operation_type = getattr(self, "_last_batch_operation", "")
        status_map = {
            "completed": "success", "failed": "failed", "cancelled": "cancelled",
            "pending": "pending", "processing": "processing",
        }
        files = []
        for index, task in enumerate(tasks, 1):
            result = task.get("result") if isinstance(task.get("result"), dict) else {}
            path = str(task.get("path", ""))
            file_info = result.get("file_info") if isinstance(result.get("file_info"), dict) else {}
            try:
                size = os.path.getsize(path) if path and os.path.isfile(path) else 0
            except OSError:
                size = 0
            files.append({
                "index": index,
                "path": path,
                "filename": os.path.basename(path),
                "size": size,
                "type": file_info.get("type", ""),
                "status": status_map.get(task.get("status"), "pending"),
                "error": task.get("error") or result.get("error"),
                "output": result.get("output"),
                "method": result.get("method"),
                "data_type": result.get("data_type"),
                "has_stego": result.get("has_stego"),
            })
        success_count = sum(item["status"] == "success" for item in files)
        fail_count = sum(item["status"] == "failed" for item in files)
        processed_count = sum(item["status"] in ("success", "failed", "cancelled") for item in files)
        return {
            "timestamp": time.strftime('%Y-%m-%d %H:%M:%S'),
            "operation_type": operation_type,
            "total_files": len(files),
            "processed_files": processed_count,
            "success_count": success_count,
            "fail_count": fail_count,
            "cancelled_count": sum(item["status"] == "cancelled" for item in files),
            "pending_count": sum(item["status"] == "pending" for item in files),
            "success_rate": (success_count / processed_count * 100.0) if processed_count else 0.0,
            "files": files,
        }

    # Методы для обработки
    def start_batch_hide(self):
        """Запускает пакетное скрытие"""
        if not self.selected_files:
            messagebox.showwarning("Ошибка", "Не выбраны файлы для обработки")
            return

        # Ограничение до 5 файлов
        files_to_process = self.selected_files[:5]

        # Подготовка данных
        data = None
        if self.hide_data_type.get() == "text":
            data = self.hide_text.get("1.0", tk.END).strip().encode('utf-8')
            if not data:
                messagebox.showwarning("Ошибка", "Не введен текст для скрытия")
                return
        else:
            file_path = self.hide_file_path.get()
            if not file_path or not os.path.exists(file_path):
                messagebox.showwarning("Ошибка", "Не выбран файл для скрытия")
                return
            try:
                with open(file_path, 'rb') as f:
                    data = f.read()
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось прочитать файл: {e}")
                return

        # Проверка выходной директории
        output_dir = self.output_dir.get()
        if not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir, exist_ok=True)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось создать выходную директорию: {e}")
                return

        # Подготовка параметров
        params = {
            'data': data,
            'method': self.method_var.get(),
            'password': self.hide_password.get(),
            'output_dir': output_dir,
            'overwrite': self.overwrite_var.get(),
            'compression_level': self.app.compression_level.get()
        }

        # Добавление в очередь
        self.batch_processor.clear_batch()
        self.batch_processor.add_to_batch(files_to_process, 'hide', params)

        # Сброс статистики
        self.total_files = len(files_to_process)
        self.success_count = 0
        self.fail_count = 0

        # Запуск обработки
        self.current_operation = "Скрытие данных"
        self.start_batch_processing()
        self.process_batch()

    def start_batch_extract(self):
        """Запускает пакетное извлечение"""
        if not self.selected_extract_files:
            messagebox.showwarning("Ошибка", "Не выбраны файлы для извлечения")
            return

        # Ограничение до 5 файлов
        files_to_process = self.selected_extract_files[:5]

        # Проверка существования файлов
        for file in files_to_process:
            if not os.path.exists(file):
                messagebox.showerror("Ошибка", f"Файл не найден: {file}")
                return

        # Проверка выходной директории
        output_dir = self.extract_output_dir.get()
        if not os.path.exists(output_dir):
            try:
                os.makedirs(output_dir, exist_ok=True)
            except Exception as e:
                messagebox.showerror("Ошибка", f"Не удалось создать выходную директорию: {e}")
                return

        # Подготовка параметров
        method = self.extract_method.get() if self.extract_method.get() else None
        params = {
            'password': self.extract_password.get(),
            'method': method,
            'output_dir': output_dir,
            'auto_save': self.auto_save_var.get()
        }

        # Добавление в очередь
        self.batch_processor.clear_batch()
        self.batch_processor.add_to_batch(files_to_process, 'extract', params)

        # Сброс статистики
        self.total_files = len(files_to_process)
        self.success_count = 0
        self.fail_count = 0

        # Запуск обработки
        self.current_operation = "Извлечение данных"
        self.start_batch_processing()
        self.process_batch()

    def start_batch_analyze(self):
        """Запускает пакетный анализ"""
        if not self.selected_analyze_files:
            messagebox.showwarning("Ошибка", "Не выбраны файлы для анализа")
            return

        # Ограничение до 5 файлов
        files_to_process = self.selected_analyze_files[:5]

        # Проверка существования файлов
        for file in files_to_process:
            if not os.path.exists(file):
                messagebox.showerror("Ошибка", f"Файл не найден: {file}")
                return

        # Подготовка параметров
        params = {}

        # Добавление в очередь
        self.batch_processor.clear_batch()
        self.batch_processor.add_to_batch(files_to_process, 'analyze', params)

        # Сброс статистики
        self.total_files = len(files_to_process)
        self.success_count = 0
        self.fail_count = 0

        # Запуск обработки
        self.current_operation = "Анализ файлов"
        self.start_batch_processing()
        self.process_batch()

    def process_batch(self):
        """Запускает пакетную операцию в фоне; Tk обновляется через очередь."""
        if self._batch_thread is not None and self._batch_thread.is_alive():
            messagebox.showinfo("Информация", "Пакетная обработка уже выполняется")
            return
        try:
            current_tab = self.batch_notebook.index(self.batch_notebook.select())
            operation_type = ["hide", "extract", "analyze"][current_tab]
        except (tk.TclError, IndexError, ValueError) as exc:
            self.complete_batch_processing()
            messagebox.showerror("Ошибка", f"Не удалось определить операцию: {exc}")
            return
        if hasattr(self, 'results_tree'):
            self.results_tree.delete(*self.results_tree.get_children())
        if not self.batch_processor.batch_queue:
            self.complete_batch_processing()
            return
        self._last_batch_operation = operation_type
        self._last_batch_tasks = list(self.batch_processor.batch_queue)
        self._batch_cancel_event = threading.Event()
        self.batch_processor.cancel_requested = False
        self._batch_thread = threading.Thread(
            target=self._run_batch_worker,
            args=(operation_type, self._batch_cancel_event),
            daemon=True,
            name="occulto-batch"
        )
        self._batch_thread.start()

    def _batch_progress_ui(self, index, total, progress, message, success, fail, path):
        """Выполняется в главном потоке: обновляет прогресс текущего файла."""
        if self.app._closing:
            return
        progress = max(0.0, min(100.0, float(progress)))
        self.batch_progress_var.set(((index + progress / 100.0) / max(1, total)) * 100.0)
        status = f"Файл {index + 1} из {total}: {os.path.basename(path)}"
        if message:
            status += f" — {message}"
        self.batch_status_label.config(text=status)
        self.current_operation_label.config(text=f"Текущая операция: {status}")
        self.stats_label.config(
            text=f"Всего: {total} | Обработано: {success + fail} | Успешно: {success} | Ошибки: {fail}"
        )

    def _batch_task_finished_ui(self, index, task, result, success, fail, operation_type):
        """Выполняется в главном потоке после завершения файла."""
        if self.app._closing:
            return
        self.success_count = success
        self.fail_count = fail
        self._batch_progress_ui(index, max(1, self.total_files), 100, "", success, fail, task['path'])
        if operation_type == 'analyze' and hasattr(self, 'results_tree'):
            self.add_analysis_result_to_table(index + 1, task['path'], result)
        if not result.get('success'):
            self.app.notification_manager.show_notification(
                f"Ошибка обработки {os.path.basename(task['path'])}: {result.get('error', 'неизвестная ошибка')}",
                "error", duration=3000
            )

    def _run_batch_worker(self, operation_type, cancel_event):
        """Фоновый обработчик: никаких вызовов Tk, только очередь приложения."""
        success = fail = 0
        tasks = list(self.batch_processor.batch_queue)
        self._last_batch_operation = operation_type
        self._last_batch_tasks = tasks
        total = len(tasks)
        try:
            for index, task in enumerate(tasks):
                if cancel_event.is_set() or self.app._closing:
                    break
                task['status'] = 'processing'
                self.app._post_to_ui(self._batch_progress_ui, index, total, 0.0, "", success, fail, task['path'])

                def report(value, message="", _index=index, _total=total, _task=task):
                    if not cancel_event.is_set():
                        self.app._post_to_ui(
                            self._batch_progress_ui, _index, _total, value, message,
                            success, fail, _task['path']
                        )

                try:
                    if operation_type == 'hide':
                        result = self.process_hide(task, report, cancel_event)
                    elif operation_type == 'extract':
                        result = self.process_extract(task, report, cancel_event)
                    elif operation_type == 'analyze':
                        result = self.process_analyze(task, cancel_event)
                    else:
                        raise ValueError(f"Неизвестная операция: {operation_type}")
                except InterruptedError:
                    task['status'] = 'cancelled'
                    break
                except Exception as exc:
                    result = {'success': False, 'error': str(exc), 'operation': operation_type}

                if cancel_event.is_set() and not result.get('success'):
                    task['status'] = 'cancelled'
                    break
                if result.get('success'):
                    success += 1
                    task['status'] = 'completed'
                else:
                    fail += 1
                    task['status'] = 'failed'
                task['result'] = result
                task['error'] = result.get('error')
                self.batch_processor.results.append(result)
                self.batch_processor.current_index = index + 1
                self.app._post_to_ui(
                    self._batch_task_finished_ui, index, task, result, success, fail, operation_type
                )
        finally:
            cancelled = cancel_event.is_set() or self.app._closing
            self.app._post_to_ui(self._finish_batch_ui, operation_type, success, fail, cancelled)

    def _finish_batch_ui(self, operation_type, success, fail, cancelled):
        if self.app._closing:
            return
        self.success_count = success
        self.fail_count = fail
        self.complete_batch_processing()
        self.show_final_results(operation_type, cancelled)

    def show_final_results(self, operation_type, cancelled=False):
        """Показывает финальные результаты обработки"""
        done = self.success_count + self.fail_count
        message = (
            ("Пакетная операция остановлена пользователем.\n" if cancelled else "Пакетная операция завершена!\n") +
            f"Всего файлов: {self.total_files}\n"
            f"Обработано файлов: {done}\n"
            f"Успешно: {self.success_count}\n"
            f"С ошибками: {self.fail_count}\n"
            f"Процент успеха: {(self.success_count / self.total_files * 100) if self.total_files > 0 else 0:.1f}%"
        )

        # Определяем тип уведомления
        notification_type = "success" if self.fail_count == 0 else "warning" if self.success_count > 0 else "error"

        # Обновляем статус
        status_text = (
            "⏹️ Обработка остановлена" if cancelled else
            "✅ Обработка успешно завершена" if self.fail_count == 0 else
            "⚠️ Обработка завершена с предупреждениями" if self.success_count > 0 else
            "❌ Обработка завершена с ошибками"
        )

        # Обновляем UI
        self.batch_status_label.config(text=status_text)
        self.current_operation_label.config(text="Текущая операция: нет")
        self.stats_label.config(
            text=f"Всего: {self.total_files} | Обработано: {done} | Успешно: {self.success_count} | Ошибки: {self.fail_count}")

        # Показываем уведомление
        self.app.notification_manager.show_notification(
            message,
            notification_type,
            duration=5000
        )

    # Остальные методы обработки (process_hide, process_extract, process_analyze) остаются без изменений
    def process_hide(self, task, progress_callback=None, cancel_event=None):
        """Обрабатывает операцию скрытия"""
        container_path = task['path']
        output_dir = task['params'].get('output_dir', os.path.dirname(container_path))
        method = task['params'].get('method', 'lsb')
        password = task['params'].get('password', '')
        data = task['params'].get('data')
        overwrite = task['params'].get('overwrite', False)
        compression_level = task['params'].get('compression_level', 9)

        try:
            if cancel_event is not None and cancel_event.is_set():
                raise InterruptedError("Операция отменена пользователем")
            # Проверка существования файла
            if not os.path.exists(container_path):
                raise FileNotFoundError(f"Файл не найден: {container_path}")

            # Проверка поддерживаемого формата
            if not Utils.is_supported_container(container_path):
                raise ValueError(f"Неподдерживаемый формат файла: {container_path}")

            # Подготовка выходного пути
            base_name = os.path.splitext(os.path.basename(container_path))[0]
            ext = os.path.splitext(container_path)[1].lower()
            output_name = f"{base_name}_stego{ext if ext != '.wav' else '.wav'}"
            output_path = os.path.join(output_dir, output_name)

            # Проверка перезаписи
            if os.path.exists(output_path) and not overwrite:
                counter = 1
                while os.path.exists(output_path):
                    name, ext = os.path.splitext(output_name)
                    output_path = os.path.join(output_dir, f"{name}_{counter}{ext}")
                    counter += 1

            # Выполнение скрытия в зависимости от типа файла
            ext = os.path.splitext(container_path)[1].lower()

            if ext == '.wav':
                # Аудио обработка
                AudioStego.hide_lsb_wav(
                    container_path, data, password, output_path,
                    progress_callback, cancel_event
                )
            elif ext in ['.jpg', '.jpeg'] and method == 'jpeg_dct':
                # JPEG DCT обработка
                JPEGStego.hide_dct(
                    container_path, data, password, output_path,
                    progress_callback=progress_callback, cancel_event=cancel_event
                )
            else:
                # Обычная обработка изображений
                ImageProcessor.hide_data(
                    container_path,
                    data,
                    password,
                    output_path,
                    method=method,
                    compression_level=compression_level,
                    progress_callback=progress_callback,
                    cancel_event=cancel_event
                )

            # Возвращаем результат
            return {
                'success': True,
                'file': container_path,
                'output': output_path,
                'operation': 'hide',
                'method': method,
                'size': os.path.getsize(output_path) if os.path.exists(output_path) else 0
            }

        except InterruptedError:
            raise
        except Exception as e:
            return {
                'success': False,
                'file': container_path,
                'error': str(e),
                'operation': 'hide'
            }

    def process_extract(self, task, progress_callback=None, cancel_event=None):
        """Обрабатывает операцию извлечения"""
        stego_path = task['path']
        params = task['params']

        try:
            if cancel_event is not None and cancel_event.is_set():
                raise InterruptedError("Операция отменена пользователем")
            # Проверка существования файла
            if not os.path.exists(stego_path):
                raise FileNotFoundError(f"Файл не найден: {stego_path}")

            # Подготовка выходного пути
            output_dir = params.get('output_dir', os.path.dirname(stego_path))
            os.makedirs(output_dir, exist_ok=True)

            # Генерируем уникальное имя файла
            base_name = os.path.splitext(os.path.basename(stego_path))[0]
            output_name = f"extracted_{base_name}"

            # Проверяем, является ли файл аудио
            ext = os.path.splitext(stego_path)[1].lower()
            password = params.get('password', '')

            if ext == '.wav':
                # Для аудио файлов
                extracted_data = AudioStego.extract_lsb_wav(
                    stego_path, password, progress_callback, cancel_event
                )
            else:
                # Для изображений
                method = params.get('method')

                try:
                    # Пробуем извлечь данные
                    if method:
                        extracted_data = ImageProcessor.extract_data(
                            stego_path,
                            password,
                            method,
                            progress_callback,
                            cancel_event
                        )
                    else:
                        # Автоопределение метода
                        extracted_data = ImageProcessor.extract_data(
                            stego_path, password,
                            progress_callback=progress_callback,
                            cancel_event=cancel_event
                        )
                except InterruptedError:
                    raise
                except Exception as e:
                    # Если не получилось, пробуем другие методы
                    methods_to_try = ["lsb", "noise", "aelsb", "hill"]
                    for m in methods_to_try:
                        try:
                            if cancel_event is not None and cancel_event.is_set():
                                raise InterruptedError("Операция отменена пользователем")
                            extracted_data = ImageProcessor.extract_data(
                                stego_path, password, m, progress_callback, cancel_event
                            )
                            method = m  # Запоминаем успешный метод
                            break
                        except InterruptedError:
                            raise
                        except Exception:
                            continue
                    else:
                        raise e

            # Определяем тип данных и расширение
            data_type = self.guess_data_type(extracted_data[:100])
            extensions = {
                'text': '.txt',
                'json': '.json',
                'png': '.png',
                'jpeg': '.jpg',
                'jpg': '.jpg',
                'gif': '.gif',
                'bmp': '.bmp',
                'zip': '.zip',
                'rar': '.rar',
                'pdf': '.pdf',
                'binary': '.bin'
            }
            ext = extensions.get(data_type, '.bin')
            output_path = os.path.join(output_dir, f"{output_name}{ext}")

            # Проверяем необходимость уникального имени
            if params.get('auto_save', True) and os.path.exists(output_path) and not params.get('overwrite', False):
                counter = 1
                original_output_path = output_path
                while os.path.exists(output_path):
                    name, ext = os.path.splitext(original_output_path)
                    output_path = f"{name}_{counter}{ext}"
                    counter += 1

            # Сохранение данных если нужно
            if params.get('auto_save', True):
                if cancel_event is not None and cancel_event.is_set():
                    raise InterruptedError("Операция отменена пользователем")
                _atomic_write_bytes(output_path, extracted_data)

            # Анализ данных
            data_info = self.analyze_extracted_data(extracted_data)

            return {
                'success': True,
                'file': stego_path,
                'output': output_path if params.get('auto_save', True) else None,
                'data': extracted_data,
                'data_info': data_info,
                'size': len(extracted_data),
                'operation': 'extract',
                'data_type': data_type,
                'method': method or "auto"
            }

        except InterruptedError:
            raise
        except Exception as e:
            return {
                'success': False,
                'file': stego_path,
                'error': str(e),
                'operation': 'extract'
            }

    def process_analyze(self, task, cancel_event=None):
        """Обрабатывает операцию анализа"""
        file_path = task['path']

        try:
            if cancel_event is not None and cancel_event.is_set():
                raise InterruptedError("Операция отменена пользователем")
            # Проверка существования файла
            if not os.path.exists(file_path):
                raise FileNotFoundError(f"Файл не найден: {file_path}")

            # Получаем информацию о файле
            file_info = Utils.get_file_info(file_path)

            # Проверяем на наличие скрытых данных
            has_stego = False
            stego_info = None
            detected_method = "не определен"

            # Без пароля можно безопасно проверить только незашифрованный
            # заголовок LSB/WAV. Шифртекст и ключевые методы (noise/AELSB/HILL)
            # нельзя расшифровать или надёжно опознать без ключа.
            if file_path.lower().endswith('.wav'):
                detected_size = AudioStego.inspect_lsb_wav(file_path)
                if detected_size is not None:
                    has_stego = True
                    detected_method = "audio_lsb"
                    stego_info = {'size': detected_size, 'method': "audio_lsb", 'data_type': 'encrypted'}
            elif file_info.get('type') == 'image':
                detected_size = AdvancedStego.inspect_lsb(file_path)
                if detected_size is not None:
                    has_stego = True
                    detected_method = "lsb"
                    stego_info = {'size': detected_size, 'method': "lsb", 'data_type': 'encrypted'}

            # Проверяем вместимость
            capacity_info = {}
            w, h, bits = 0, 0, 0

            if file_info['type'] == 'image':
                try:
                    w, h, bits = ImageProcessor.get_image_info(file_path)
                    for method in ['lsb', 'noise', 'aelsb', 'hill']:
                        capacity = ImageProcessor.get_capacity_by_method(bits, method, w, h)
                        capacity_info[method] = capacity
                except Exception:
                    pass

            return {
                'success': True,
                'file': file_path,
                'file_info': file_info,
                'has_stego': has_stego,
                'stego_info': stego_info,
                'detected_method': detected_method,
                'capacity_info': capacity_info,
                'operation': 'analyze'
            }

        except InterruptedError:
            raise
        except Exception as e:
            return {
                'success': False,
                'file': file_path,
                'error': str(e),
                'operation': 'analyze'
            }

    # Вспомогательные методы
    def guess_data_type(self, data):
        """Пытается определить тип данных"""
        if not data:
            return 'unknown'

        # Проверка на текст
        try:
            text = data.decode('utf-8', errors='ignore')
            text_ratio = len(text) / len(data)
            if text_ratio > 0.8:
                return 'text'
            elif text_ratio > 0.5:
                return 'mixed'
        except:
            pass

        # Проверка магических чисел
        magic_numbers = {
            b'\x89PNG\r\n\x1a\n': 'png',
            b'\xff\xd8\xff': 'jpeg',
            b'GIF': 'gif',
            b'BM': 'bmp',
            b'PK\x03\x04': 'zip',
            b'Rar!': 'rar',
            b'%PDF': 'pdf'
        }

        for magic, filetype in magic_numbers.items():
            if data.startswith(magic):
                return filetype

        return 'binary'

    def analyze_extracted_data(self, data):
        """Анализирует извлеченные данные"""
        if not data:
            return {'type': 'empty', 'size': 0}

        # Пытаемся определить тип данных
        try:
            # Проверка на текст
            text = data.decode('utf-8', errors='ignore')
            if len(text) > len(data) * 0.7:  # Большая часть данных - текст
                return {
                    'type': 'text',
                    'size': len(data),
                    'preview': text[:100],
                    'is_utf8': True
                }
        except:
            pass

        # Проверка на JSON
        try:
            json.loads(data.decode('utf-8'))
            return {'type': 'json', 'size': len(data)}
        except:
            pass

        # Проверка на изображение
        try:
            from PIL import Image
            import io
            img = Image.open(io.BytesIO(data))
            return {
                'type': 'image',
                'size': len(data),
                'format': img.format,
                'dimensions': f"{img.width}x{img.height}"
            }
        except:
            pass

        # Проверка на архив
        if data[:4] in [b'PK\x03\x04', b'Rar!', b'7z\xBC\xAF']:
            return {'type': 'archive', 'size': len(data)}

        # По умолчанию - бинарные данные
        return {'type': 'binary', 'size': len(data)}

    def add_analysis_result_to_table(self, index, file_path, result):
        """Добавляет результат анализа в таблицу результатов"""
        if not result['success']:
            self.results_tree.insert(
                "", "end",
                values=(index, os.path.basename(file_path), "❌ Ошибка", "", "", ""),
                tags=('error',)
            )
            return

        has_stego = result.get('has_stego', False)
        method = result.get('detected_method', "не определен")
        stego_info = result.get('stego_info', {})
        capacity_info = result.get('capacity_info', {})

        # Определяем размер данных
        data_size = stego_info.get('size', 0) if has_stego else 0

        # Определяем вместимость
        total_capacity = 0
        if capacity_info:
            # Берем вместимость для LSB как максимальную
            total_capacity = capacity_info.get('lsb', 0)

        # Определяем тег для цвета
        tag = 'success' if has_stego else 'warning'

        self.results_tree.insert(
            "", "end",
            values=(
                index,
                os.path.basename(file_path),
                "✅ Да" if has_stego else "❌ Нет",
                method if has_stego else "-",
                Utils.format_size(data_size) if has_stego else "-",
                Utils.format_size(total_capacity)
            ),
            tags=(tag,)
        )

        # Настраиваем теги для цветов
        self.results_tree.tag_configure('success', background=self.app.colors["success"], foreground="white")
        self.results_tree.tag_configure('warning', background=self.app.colors["warning"], foreground="black")
        self.results_tree.tag_configure('error', background=self.app.colors["error"], foreground="white")

    @property
    def root(self):
        """Возвращает корневой виджет для обновления UI из потоков"""
        return self.app.root


class EncryptionManager:
    """Полнофункциональный менеджер шифрования с поддержкой современных алгоритмов (реализация на PyCryptodome)"""

    SUPPORTED_ALGORITHMS = {
        # Симметричные алгоритмы
        "aes_256_cbc": "AES-256 CBC (Симметричное, стандартное)",
        "aes_256_gcm": "AES-256 GCM (С аутентификацией данных)",
        "aes_256_ctr": "AES-256 CTR (Потоковый режим, высокая скорость)",
        "aes_256_ofb": "AES-256 OFB (Устойчивость к ошибкам)",
        "chacha20_poly1305": "ChaCha20-Poly1305 (Высокая скорость + аутентификация)",
        "chacha20": "ChaCha20 (Высокая скорость, без аутентификации)",
        "xor": "XOR (Учебный, НЕ для реального использования)",
        "base64": "Base64 (Кодирование, не шифрование)"
    }

    SECURITY_LEVELS = {
        "aes_256_cbc": "high",
        "aes_256_gcm": "very_high",
        "aes_256_ctr": "high",
        "aes_256_ofb": "medium",
        "chacha20_poly1305": "very_high",
        "chacha20": "high",
        "xor": "none",
        "base64": "none"
    }

    @staticmethod
    def get_algorithm_info(algorithm: str) -> Dict[str, Any]:
        """Возвращает подробную информацию об алгоритме для документации"""
        info = {
            "aes_256_cbc": {
                "name": "AES-256 CBC (Advanced Encryption Standard - Cipher Block Chaining)",
                "description": "Классический режим блочного шифрования. Каждый блок открытого текста перед шифрованием объединяется по XOR с предыдущим блоком шифротекста. Первый блок объединяется с вектором инициализации (IV). Требует выравнивания данных до границы блока (padding).",
                "security": "Высокая криптографическая стойкость шифра. Новые контейнеры дополнительно защищены Encrypt-then-MAC (HMAC-SHA256): модификация шифротекста или метаданных обнаруживается до расшифрования. Неаутентифицированные записи v1 принимаются только с явным allow_legacy=True.",
                "use_cases": "Шифрование дисков (например, LUKS), устаревшие протоколы TLS, шифрование файлов в оффлайн-режиме при наличии отдельной MAC.",
                "limitations": "Встроенной AEAD-аутентификации нет; приложение добавляет отдельный HMAC-SHA256 (Encrypt-then-MAC). Требует уникального случайного IV для каждого сообщения. Последовательное шифрование (не поддерживает параллелизм).",
                "key_derivation": "PBKDF2-HMAC-SHA256 (минимум 600 000 итераций по рекомендации OWASP 2023 для защиты от перебора паролей).",
                "iv_size": "16 байт (128 бит). Должен быть уникальным и непредсказуемым для каждого сообщения с одним ключом.",
                "authentication": "Для новых контейнеров — HMAC-SHA256 (Encrypt-then-MAC) с отдельным производным ключом; проверяются algorithm, salt, IV и ciphertext. У исторических записей v1 MAC отсутствует, они требуют явного allow_legacy=True.",
                "performance": "Высокая скорость на процессорах с инструкциями AES-NI. Дешифрование нельзя распараллелить, шифрование - можно."
            },
            "aes_256_gcm": {
                "name": "AES-256 GCM (Galois/Counter Mode)",
                "description": "Современный режим AEAD (Authenticated Encryption with Associated Data). Объединяет режим счётчика (CTR) для шифрования и код аутентификации Галуа (GMAC) для проверки целостности.",
                "security": "Очень высокая. Является стандартом де-факто для современных протоколов (TLS 1.2/1.3, IPSec). Обеспечивает конфиденциальность и целостность.",
                "use_cases": "Защита сетевого трафика, шифрование баз данных, безопасное хранение сессий, новые криптографические протоколы.",
                "limitations": "Строгие ограничения на количество данных, шифруемых одним ключом (рекомендуется не более 64 ГБ для одного ключа и nonce). Повторение nonce с тем же ключом полностью компрометирует безопасность.",
                "key_derivation": "PBKDF2-HMAC-SHA256 (600 000 итераций). Альтернативно Argon2id для повышенной стойкости к GPU-атакам.",
                "iv_size": "12 байт (96 бит). Рекомендуется использовать случайный nonce для каждого сообщения. Допускается 16 байт, но 12 байт оптимальны для производительности.",
                "authentication": "Встроенная. Тег аутентификации обычно 128 бит (16 байт). Позволяетdetectровать любую модификацию шифротекста или дополнительного данных (AAD).",
                "performance": "Очень высокая. Поддерживает полное параллельное шифрование и дешифрование. Аппаратное ускорение доступно на большинстве современных CPU (AES-NI, PCLMULQDQ)."
            },
            "aes_256_ctr": {
                "name": "AES-256 CTR (Counter Mode)",
                "description": "Режим шифрования, преобразующий блочный шифр в потоковый. Шифруется последовательность счётчиков, результат XORится с открытым текстом. Не требует padding.",
                "security": "Высокая при условии абсолютной уникальности пары (Key, Nonce). Новые контейнеры дополнительно защищены Encrypt-then-MAC (HMAC-SHA256), поэтому изменение nonce, счётчика или шифротекста обнаруживается до расшифрования.",
                "use_cases": "Шифрование потоковых данных, дисковое шифрование, ситуации, требующие произвольного доступа к зашифрованным данным (random access).",
                "limitations": "Встроенной аутентификации нет; приложение добавляет HMAC-SHA256 (Encrypt-then-MAC). Критически важно гарантировать уникальность nonce; переполнение счётчика недопустимо.",
                "key_derivation": "PBKDF2-HMAC-SHA256 (600 000 итераций).",
                "iv_size": "16 байт (128 бит). Обычно структурируется как 12 байт nonce + 4 байт счётчика или 8 байт nonce + 8 байт счётчика.",
                "authentication": "Для новых контейнеров — AES-CTR + HMAC-SHA256 по схеме Encrypt-then-MAC (отдельный производный ключ); проверяются algorithm, salt, nonce, initial_counter и ciphertext. Legacy v1 без MAC требуют allow_legacy=True.",
                "performance": "Максимальная среди режимов AES. Поддерживает полный параллелизм как при шифровании, так и при дешифровании. Не требует операции расшифрования блока для дешифрования потока."
            },
            "aes_256_ofb": {
                "name": "AES-256 OFB (Output Feedback Mode)",
                "description": "Режим обратной связи по выходу. Выход шифра подаётся на вход следующего этапа шифрования, создавая ключевой поток. Похож на потоковый шифр.",
                "security": "Средняя/устаревшая для новых систем; сам потоковый режим не аутентифицирует данные. Приложение добавляет Encrypt-then-MAC (HMAC-SHA256), поэтому битовое изменение шифротекста или метаданных обнаруживается до расшифрования.",
                "use_cases": "Устаревшие системы, среды с высоким уровнем шумов в канале связи (ошибки не распространяются на следующие блоки).",
                "limitations": "Не рекомендуется для новых систем; для совместимости оставлен с обязательным Encrypt-then-MAC для новых контейнеров. Требует уникального IV. Потеря синхронизации потока требует перезапуска сессии.",
                "key_derivation": "PBKDF2-HMAC-SHA256 (600 000 итераций).",
                "iv_size": "16 байт (128 бит). Должен быть уникальным для каждого сообщения.",
                "authentication": "Для новых контейнеров — AES-OFB + HMAC-SHA256 (Encrypt-then-MAC, отдельный производный ключ); проверяются algorithm, salt, IV и ciphertext. Legacy v1 без MAC требуют allow_legacy=True.",
                "performance": "Хорошая. Генерация ключевого потока не зависит от открытого текста, но процесс последовательный (нельзя параллелить)."
            },
            "chacha20_poly1305": {
                "name": "ChaCha20-Poly1305",
                "description": "Комбинация потокового шифра ChaCha20 и кода аутентификации сообщений Poly1305. Стандарт IETF RFC 8439. Альтернатива AES-GCM для систем без аппаратного ускорения AES.",
                "security": "Очень высокая. Устойчив к атакам по времени (timing attacks) в программных реализациях. Рекомендуется для мобильных устройств и встроенных систем.",
                "use_cases": "TLS 1.3, WireGuard VPN, SSH, мобильные приложения, защита данных в облаке.",
                "limitations": "Ограничение на количество сообщений с одним ключом (2^32 сообщений). Требует уникального nonce.",
                "key_derivation": "PBKDF2-HMAC-SHA256 (600 000 итераций) или Argon2id.",
                "nonce_size": "12 байт (96 бит). Стандарт IETF. Повторение nonce с тем же ключом фатально для безопасности.",
                "authentication": "Встроенная (AEAD). Тег аутентификации 128 бит (16 байт). Гарантирует целостность шифротекста и дополнительных данных.",
                "performance": "Высокая скорость на процессорах общего назначения (ARM, x86 без AES-NI). Часто быстрее AES-GCM в программных реализациях."
            },
            "chacha20": {
                "name": "ChaCha20 (Standalone)",
                "description": "Потоковый шифр, разработанный Дэниелом Бернштейном. Используется только для конфиденциальности без встроенной проверки целостности.",
                "security": "Высокая криптографическая стойкость потока. Новые контейнеры дополнительно защищены Encrypt-then-MAC (HMAC-SHA256): модификация nonce, salt или шифротекста обнаруживается до расшифрования.",
                "use_cases": "Внутренние компоненты протоколов, где аутентификация вынесена наружу, или легаси-системы.",
                "limitations": "Встроенной AEAD-аутентификации нет; приложение добавляет отдельный HMAC-SHA256 (Encrypt-then-MAC). Требует уникального nonce; для исторических записей v1 без MAC требуется allow_legacy=True.",
                "key_derivation": "PBKDF2-HMAC-SHA256 (600 000 итераций).",
                "nonce_size": "12 байт (96 бит) по стандарту RFC 8439. (В оригинальной спецификации могло использоваться 8 байт, но современный стандарт - 12 байт).",
                "authentication": "Для новых контейнеров — ChaCha20 + HMAC-SHA256 (Encrypt-then-MAC, отдельный производный ключ); проверяются algorithm, salt, nonce и ciphertext. Legacy v1 без MAC требуют allow_legacy=True.",
                "performance": "Очень высокая. Эффективен на широком спектре архитектур, включая мобильные процессоры."
            },
            "xor": {
                "name": "XOR (Исключающее ИЛИ)",
                "description": "Битовая логическая операция. Применяется между байтами данных и байтами ключа. Если ключ короче данных, он повторяется.",
                "security": "Отсутствует. Криптографически не стойкий. Легко взламывается частотным анализом или известным открытым текстом.",
                "use_cases": "Обфускация кода, учебные примеры, временное скрытие данных от случайного взгляда (не от злоумышленника).",
                "limitations": "Полностью небезопасен для защиты конфиденциальной информации. Статистические паттерны данных сохраняются.",
                "key_derivation": "Отсутствует. Ключ используется как есть.",
                "authentication": "Отсутствует.",
                "performance": "Максимально возможная скорость (тактовая частота процессора).",
                "warning": "КАТЕГОРИЧЕСКИ ЗАПРЕЩЕНО использовать для защиты персональных данных, паролей или финансовой информации."
            },
            "base64": {
                "name": "Base64",
                "description": "Схема кодирования двоичных данных в текстовое представление ASCII. Использует 64 символа (A-Z, a-z, 0-9, +, /).",
                "security": "Отсутствует. Это не шифрование. Любой человек может декодировать данные без ключа.",
                "use_cases": "Передача бинарных данных в текстовых протоколах (HTTP, SMTP, JSON, XML), встраивание изображений в CSS/HTML.",
                "limitations": "Увеличивает размер данных примерно на 33%. Не скрывает содержание информации.",
                "authentication": "Отсутствует.",
                "performance": "Высокая скорость кодирования и декодирования.",
                "warning": "Base64 НЕ ОБЕСПЕЧИВАЕТ конфиденциальность. Данные считаются открытыми."
            }
        }

        return info.get(algorithm, {
            "name": algorithm,
            "description": "Информация недоступна",
            "security": "Неизвестно",
            "use_cases": "Неизвестно",
            "limitations": "Неизвестно"
        })

    @staticmethod
    def _derive_key(password: str, salt: bytes, algorithm: str = "aes_256") -> bytes:
        """Универсальная функция для генерации ключа из пароля (реализация на PyCryptodome)"""
        if not password or len(password) < 8:
            raise ValueError("Пароль должен содержать минимум 8 символов для безопасности")

        # Используем тот же алгоритм и параметры, что и в оригинале
        key = PBKDF2(
            password=password.encode('utf-8'),
            salt=salt,
            dkLen=32,  # 256 бит для AES-256
            count=600000,  # Тот же параметр итераций
            hmac_hash_module=SHA256
        )
        return key

    # ── Аутентификация режимов без встроенного AEAD ──────────────────────
    # SHA-256(шифротекст) не является MAC: его может пересчитать любой.
    # Новые контейнеры подписываются отдельным ключом (Encrypt-then-MAC),
    # а старые v1.0 по-прежнему читаются для обратной совместимости.
    @staticmethod
    def _etm_tag(data: Dict[str, Any], encryption_key: bytes, fields: Tuple[str, ...]) -> bytes:
        """HMAC-SHA256 канонического представления метаданных и шифротекста."""
        mac_key = hmac.new(
            encryption_key,
            b"occultong-etm-key-v2:" + data["algorithm"].encode("utf-8"),
            hashlib.sha256,
        ).digest()
        chunks = []
        for part in ("occultong-etm-v2", data["algorithm"], data["salt"],
                     *[data[name] for name in fields], data["ciphertext"]):
            if isinstance(part, int):
                part = part.to_bytes(8, "big", signed=False)
            elif isinstance(part, str):
                part = part.encode("utf-8")
            if not isinstance(part, (bytes, bytearray)):
                raise ValueError("Некорректный тип метаданных для аутентификации")
            part = bytes(part)
            chunks.append(len(part).to_bytes(8, "big") + part)
        return hmac.new(mac_key, b"".join(chunks), hashlib.sha256).digest()

    @staticmethod
    def _sign_etm(data: Dict[str, Any], encryption_key: bytes, fields: Tuple[str, ...]) -> Dict[str, Any]:
        # checksum остаётся для совместимости с читателями v1, но НЕ является
        # доказательством подлинности; проверяется только ключевой HMAC (mac).
        data["mac"] = EncryptionManager._etm_tag(data, encryption_key, fields)
        data["version"] = "2.0"
        data["integrity"] = "hmac-sha256"
        return data

    @staticmethod
    def _verify_etm(data: Dict[str, Any], encryption_key: bytes, fields: Tuple[str, ...],
                    allow_legacy: bool = False) -> None:
        version = data.get("version", "1.0")
        if version == "2.0":
            if data.get("integrity") != "hmac-sha256" or not isinstance(data.get("mac"), (bytes, bytearray)):
                raise ValueError("Повреждены метаданные аутентификации")
            try:
                expected = EncryptionManager._etm_tag(data, encryption_key, fields)
            except (KeyError, TypeError, ValueError):
                raise ValueError("Повреждены метаданные аутентификации")
            if not secrets.compare_digest(expected, bytes(data["mac"])):
                raise ValueError("Ошибка аутентификации: данные или пароль неверны")
        elif version == "1.0" and allow_legacy:
            # Явно запрошенное чтение неаутентифицированных файлов v1.
            checksum = data.get("checksum")
            if not isinstance(checksum, (bytes, bytearray)) or not secrets.compare_digest(
                    hashlib.sha256(data["ciphertext"]).digest(), bytes(checksum)):
                raise ValueError("Данные повреждены (контрольная сумма не совпадает)")
        else:
            raise ValueError(
                "Контейнер не содержит обязательной HMAC-аутентификации (v2); "
                "небезопасный формат v1 не принимается автоматически"
            )

    @staticmethod
    def encrypt_aes_cbc(data: bytes, password: str) -> Dict[str, Any]:
        """Шифрование с использованием AES-256 в режиме CBC (реализация на PyCryptodome)"""
        if not password or len(password) < 8:
            raise ValueError("Пароль должен содержать минимум 8 символов для безопасности")

        # Генерация соли и ключа (идентично оригиналу)
        salt = get_random_bytes(16)
        key = EncryptionManager._derive_key(password, salt, "aes_256")

        # Генерация IV (16 байт для AES)
        iv = get_random_bytes(16)

        # Добавление паддинга PKCS7 (идентично оригиналу)
        padded_data = pad(data, AES.block_size)

        # Шифрование
        cipher = AES.new(key, AES.MODE_CBC, iv)
        ciphertext = cipher.encrypt(padded_data)

        # Контрольная сумма для проверки целостности (идентично оригиналу)
        checksum = hashlib.sha256(ciphertext).digest()

        result = {
            'ciphertext': ciphertext,
            'salt': salt,
            'iv': iv,
            'checksum': checksum,
            'algorithm': 'aes_256_cbc',
            'version': '1.0'
        }
        return EncryptionManager._sign_etm(result, key, ("iv",))

    @staticmethod
    def decrypt_aes_cbc(encrypted_data: Dict[str, Any], password: str,
                        allow_legacy: bool = False) -> bytes:
        """Дешифрование AES-256 CBC с проверкой целостности (реализация на PyCryptodome)"""
        required_keys = ['ciphertext', 'salt', 'iv', 'algorithm']
        if not all(key in encrypted_data for key in required_keys):
            raise ValueError("Неполные или поврежденные зашифрованные данные")
        if encrypted_data['algorithm'] != 'aes_256_cbc':
            raise ValueError(f"Несовместимый алгоритм: {encrypted_data['algorithm']}")

        # Восстановление ключа (идентично оригиналу)
        key = EncryptionManager._derive_key(password, encrypted_data['salt'], "aes_256")

        EncryptionManager._verify_etm(encrypted_data, key, ("iv",), allow_legacy=allow_legacy)

        # Дешифрование
        cipher = AES.new(key, AES.MODE_CBC, encrypted_data['iv'])
        padded_plaintext = cipher.decrypt(encrypted_data['ciphertext'])

        # Удаление паддинга
        plaintext = unpad(padded_plaintext, AES.block_size)
        return plaintext

    @staticmethod
    def encrypt_aes_gcm(data: bytes, password: str) -> Dict[str, Any]:
        """Шифрование с использованием AES-256 в режиме GCM (с аутентификацией) (реализация на PyCryptodome)"""
        if not password or len(password) < 8:
            raise ValueError("Пароль должен содержать минимум 8 символов для безопасности")

        # Генерация соли и ключа (идентично оригиналу)
        salt = get_random_bytes(16)
        key = EncryptionManager._derive_key(password, salt, "aes_256")

        # Генерация nonce (12 байт для GCM - стандартное значение)
        nonce = get_random_bytes(12)

        # Шифрование с аутентификацией
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        ciphertext, tag = cipher.encrypt_and_digest(data)

        return {
            'ciphertext': ciphertext,
            'salt': salt,
            'nonce': nonce,
            'tag': tag,
            'algorithm': 'aes_256_gcm',
            'version': '1.0'
        }

    @staticmethod
    def decrypt_aes_gcm(encrypted_data: Dict[str, Any], password: str) -> bytes:
        """Дешифрование AES-256 GCM с проверкой аутентификации (реализация на PyCryptodome)"""
        required_keys = ['ciphertext', 'salt', 'nonce', 'tag', 'algorithm']
        if not all(key in encrypted_data for key in required_keys):
            raise ValueError("Неполные или поврежденные зашифрованные данные")
        if encrypted_data['algorithm'] != 'aes_256_gcm':
            raise ValueError(f"Несовместимый алгоритм: {encrypted_data['algorithm']}")

        # Восстановление ключа (идентично оригиналу)
        key = EncryptionManager._derive_key(password, encrypted_data['salt'], "aes_256")

        # Дешифрование с проверкой тега
        cipher = AES.new(key, AES.MODE_GCM, nonce=encrypted_data['nonce'])
        try:
            plaintext = cipher.decrypt_and_verify(encrypted_data['ciphertext'], encrypted_data['tag'])
            return plaintext
        except (ValueError, KeyError) as e:
            raise ValueError(f"Ошибка аутентификации или расшифровки: {str(e)}")

    @staticmethod
    def encrypt_aes_ctr(data: bytes, password: str) -> Dict[str, Any]:
        """Шифрование с использованием AES-256 в режиме CTR (исправленная реализация)"""
        if not password or len(password) < 8:
            raise ValueError("Пароль должен содержать минимум 8 символов для безопасности")

        # Генерация соли и ключа (идентично оригиналу)
        salt = get_random_bytes(16)
        key = EncryptionManager._derive_key(password, salt, "aes_256")

        # Исправление ошибки: nonce для AES-CTR должен быть 8 байт (а не 16)
        # В PyCryptodome nonce для CTR режима должен быть 8 байт
        nonce = get_random_bytes(8)

        # Генерация начального значения счетчика (8 байт)
        # Преобразуем байты в целое число (64-битное)
        initial_counter = int.from_bytes(get_random_bytes(8), 'big')

        # Шифрование
        cipher = AES.new(key, AES.MODE_CTR, nonce=nonce, initial_value=initial_counter)
        ciphertext = cipher.encrypt(data)

        # Контрольная сумма для проверки целостности (идентично оригиналу)
        checksum = hashlib.sha256(ciphertext).digest()

        result = {
            'ciphertext': ciphertext,
            'salt': salt,
            'nonce': nonce,  # 8 байт
            'initial_counter': initial_counter,  # 64-битное целое число
            'checksum': checksum,
            'algorithm': 'aes_256_ctr',
            'version': '1.0'
        }
        return EncryptionManager._sign_etm(result, key, ("nonce", "initial_counter"))

    @staticmethod
    def decrypt_aes_ctr(encrypted_data: Dict[str, Any], password: str,
                        allow_legacy: bool = False) -> bytes:
        """Дешифрование AES-256 CTR с проверкой целостности (исправленная реализация)"""
        required_keys = ['ciphertext', 'salt', 'nonce', 'initial_counter', 'algorithm']
        if not all(key in encrypted_data for key in required_keys):
            raise ValueError("Неполные или поврежденные зашифрованные данные")
        if encrypted_data['algorithm'] != 'aes_256_ctr':
            raise ValueError(f"Несовместимый алгоритм: {encrypted_data['algorithm']}")

        # Восстановление ключа (идентично оригиналу)
        key = EncryptionManager._derive_key(password, encrypted_data['salt'], "aes_256")

        EncryptionManager._verify_etm(
            encrypted_data, key, ("nonce", "initial_counter"), allow_legacy=allow_legacy
        )

        # Дешифрование
        # Важно: initial_counter должен быть целым числом (а не байтами)
        cipher = AES.new(
            key,
            AES.MODE_CTR,
            nonce=encrypted_data['nonce'],
            initial_value=encrypted_data['initial_counter']
        )
        plaintext = cipher.decrypt(encrypted_data['ciphertext'])
        return plaintext

    @staticmethod
    def encrypt_aes_ofb(data: bytes, password: str) -> Dict[str, Any]:
        """Шифрование с использованием AES-256 в режиме OFB (реализация на PyCryptodome)"""
        if not password or len(password) < 8:
            raise ValueError("Пароль должен содержать минимум 8 символов для безопасности")

        # Генерация соли и ключа (идентично оригиналу)
        salt = get_random_bytes(16)
        key = EncryptionManager._derive_key(password, salt, "aes_256")

        # Генерация IV (16 байт для AES)
        iv = get_random_bytes(16)

        # Шифрование
        cipher = AES.new(key, AES.MODE_OFB, iv)
        ciphertext = cipher.encrypt(data)

        # Контрольная сумма (идентично оригиналу)
        checksum = hashlib.sha256(ciphertext).digest()

        result = {
            'ciphertext': ciphertext,
            'salt': salt,
            'iv': iv,
            'checksum': checksum,
            'algorithm': 'aes_256_ofb',
            'version': '1.0'
        }
        return EncryptionManager._sign_etm(result, key, ("iv",))

    @staticmethod
    def decrypt_aes_ofb(encrypted_data: Dict[str, Any], password: str,
                        allow_legacy: bool = False) -> bytes:
        """Дешифрование AES-256 OFB с проверкой целостности (реализация на PyCryptodome)"""
        required_keys = ['ciphertext', 'salt', 'iv', 'algorithm']
        if not all(key in encrypted_data for key in required_keys):
            raise ValueError("Неполные или поврежденные зашифрованные данные")
        if encrypted_data['algorithm'] != 'aes_256_ofb':
            raise ValueError(f"Несовместимый алгоритм: {encrypted_data['algorithm']}")

        # Восстановление ключа (идентично оригиналу)
        key = EncryptionManager._derive_key(password, encrypted_data['salt'], "aes_256")

        EncryptionManager._verify_etm(encrypted_data, key, ("iv",), allow_legacy=allow_legacy)

        # Дешифрование
        cipher = AES.new(key, AES.MODE_OFB, encrypted_data['iv'])
        plaintext = cipher.decrypt(encrypted_data['ciphertext'])
        return plaintext

    @staticmethod
    def encrypt_chacha20(data: bytes, password: str) -> Dict[str, Any]:
        """Шифрование с использованием ChaCha20 (без аутентификации) (исправленная реализация)"""
        if not password or len(password) < 8:
            raise ValueError("Пароль должен содержать минимум 8 символов для безопасности")

        # Генерация соли и ключа (идентично оригиналу)
        salt = get_random_bytes(16)
        key = EncryptionManager._derive_key(password, salt, "chacha20")

        # Исправление ошибки: nonce для ChaCha20 должен быть 12 байт (а не 16)
        # Согласно ошибке, nonce должен быть 8/12 байт для ChaCha20
        nonce = get_random_bytes(12)

        # Шифрование
        cipher = ChaCha20.new(key=key, nonce=nonce)
        ciphertext = cipher.encrypt(data)

        # Контрольная сумма (идентично оригиналу)
        checksum = hashlib.sha256(ciphertext).digest()

        result = {
            'ciphertext': ciphertext,
            'salt': salt,
            'nonce': nonce,
            'checksum': checksum,
            'algorithm': 'chacha20',
            'version': '1.0'
        }
        return EncryptionManager._sign_etm(result, key, ("nonce",))

    @staticmethod
    def decrypt_chacha20(encrypted_data: Dict[str, Any], password: str,
                         allow_legacy: bool = False) -> bytes:
        """Дешифрование ChaCha20 с проверкой целостности (исправленная реализация)"""
        required_keys = ['ciphertext', 'salt', 'nonce', 'algorithm']
        if not all(key in encrypted_data for key in required_keys):
            raise ValueError("Неполные или поврежденные зашифрованные данные")
        if encrypted_data['algorithm'] != 'chacha20':
            raise ValueError(f"Несовместимый алгоритм: {encrypted_data['algorithm']}")

        # Восстановление ключа (идентично оригиналу)
        key = EncryptionManager._derive_key(password, encrypted_data['salt'], "chacha20")

        EncryptionManager._verify_etm(encrypted_data, key, ("nonce",), allow_legacy=allow_legacy)

        # Дешифрование
        cipher = ChaCha20.new(key=key, nonce=encrypted_data['nonce'])
        plaintext = cipher.decrypt(encrypted_data['ciphertext'])
        return plaintext

    @staticmethod
    def encrypt_chacha20_poly1305(data: bytes, password: str) -> Dict[str, Any]:
        """Шифрование с аутентификацией через ChaCha20-Poly1305 (реализация на PyCryptodome)"""
        if not password or len(password) < 8:
            raise ValueError("Пароль должен содержать минимум 8 символов для безопасности")

        # Генерация соли и ключа (идентично оригиналу)
        salt = get_random_bytes(16)
        key = EncryptionManager._derive_key(password, salt, "chacha20")

        # Генерация nonce (12 байт для Poly1305 - стандартное значение)
        nonce = get_random_bytes(12)

        # Дополнительные аутентифицированные данные (AAD) - идентично оригиналу
        aad = b"occultong_chacha20_poly1305_v1"

        # Шифрование с аутентификацией
        cipher = ChaCha20_Poly1305.new(key=key, nonce=nonce)
        cipher.update(aad)
        ciphertext, tag = cipher.encrypt_and_digest(data)

        return {
            'ciphertext': ciphertext,
            'salt': salt,
            'nonce': nonce,
            'tag': tag,
            'aad': aad,
            'algorithm': 'chacha20_poly1305',
            'version': '1.0'
        }

    @staticmethod
    def decrypt_chacha20_poly1305(encrypted_data: Dict[str, Any], password: str) -> bytes:
        """Дешифрование с проверкой аутентификации ChaCha20-Poly1305 (реализация на PyCryptodome)"""
        required_keys = ['ciphertext', 'salt', 'nonce', 'tag', 'aad', 'algorithm']
        if not all(key in encrypted_data for key in required_keys):
            raise ValueError("Неполные или поврежденные зашифрованные данные")
        if encrypted_data['algorithm'] != 'chacha20_poly1305':
            raise ValueError(f"Несовместимый алгоритм: {encrypted_data['algorithm']}")

        # Восстановление ключа (идентично оригиналу)
        key = EncryptionManager._derive_key(password, encrypted_data['salt'], "chacha20")

        # Дешифрование с проверкой тега
        cipher = ChaCha20_Poly1305.new(key=key, nonce=encrypted_data['nonce'])
        cipher.update(encrypted_data['aad'])
        try:
            plaintext = cipher.decrypt_and_verify(encrypted_data['ciphertext'], encrypted_data['tag'])
            return plaintext
        except (ValueError, KeyError) as e:
            raise ValueError(f"Ошибка аутентификации или расшифровки: {str(e)}")

    @staticmethod
    def encrypt_xor(data: bytes, key: str) -> Dict[str, Any]:
        """Учебное шифрование XOR (НЕ БЕЗОПАСНО!) - без изменений (не зависит от криптобиблиотеки)"""
        if not key:
            raise ValueError("Ключ XOR не может быть пустым")
        key_bytes = key.encode('utf-8')
        if len(key_bytes) == 0:
            raise ValueError("Ключ должен содержать хотя бы один символ")

        # Повторяем ключ для соответствия длине данных
        extended_key = (key_bytes * (len(data) // len(key_bytes) + 1))[:len(data)]

        # XOR операция
        ciphertext = bytes([b ^ k for b, k in zip(data, extended_key)])

        return {
            'ciphertext': ciphertext,
            'key': key,
            'algorithm': 'xor',
            'version': '1.0'
        }

    @staticmethod
    def decrypt_xor(encrypted_data: Dict[str, Any]) -> bytes:
        """Дешифрование XOR (НЕ БЕЗОПАСНО!) - без изменений (не зависит от криптобиблиотеки)"""
        required_keys = ['ciphertext', 'key', 'algorithm']
        if not all(key in encrypted_data for key in required_keys):
            raise ValueError("Неполные зашифрованные данные")
        if encrypted_data['algorithm'] != 'xor':
            raise ValueError(f"Несовместимый алгоритм: {encrypted_data['algorithm']}")

        data = encrypted_data['ciphertext']
        if not isinstance(encrypted_data['key'], str) or not encrypted_data['key']:
            raise ValueError("Ключ XOR не может быть пустым")
        key = encrypted_data['key'].encode('utf-8')

        # Повторяем ключ для соответствия длине данных
        extended_key = (key * (len(data) // len(key) + 1))[:len(data)]

        # XOR операция (обратима)
        plaintext = bytes([b ^ k for b, k in zip(data, extended_key)])
        return plaintext

    @staticmethod
    def encrypt_base64(data: bytes) -> Dict[str, Any]:
        """Кодирование Base64 (НЕ ШИФРОВАНИЕ!) - без изменений (стандартная библиотека)"""
        encoded = base64.b64encode(data)
        return {
            'encoded': encoded,
            'algorithm': 'base64',
            'version': '1.0'
        }

    @staticmethod
    def decrypt_base64(encrypted_data: Dict[str, Any]) -> bytes:
        """Декодирование Base64 (НЕ ДЕШИФРОВАНИЕ!) - без изменений (стандартная библиотека)"""
        required_keys = ['encoded', 'algorithm']
        if not all(key in encrypted_data for key in required_keys):
            raise ValueError("Неполные закодированные данные")
        if encrypted_data['algorithm'] != 'base64':
            raise ValueError(f"Несовместимый алгоритм: {encrypted_data['algorithm']}")
        try:
            decoded = base64.b64decode(encrypted_data['encoded'], validate=True)
            return decoded
        except Exception as e:
            raise ValueError(f"Ошибка декодирования Base64: {str(e)}")

    @staticmethod
    def serialize_encrypted_data(encrypted_data: Dict[str, Any]) -> str:
        """Сериализация зашифрованных данных в строку JSON с Base64 (без изменений)"""
        serializable = {}
        # Обработка бинарных данных
        for key, value in encrypted_data.items():
            if isinstance(value, (bytes, bytearray)):
                serializable[key] = base64.b64encode(value).decode('utf-8')
            else:
                serializable[key] = value
        # Добавление метаданных
        serializable['timestamp'] = time.strftime('%Y-%m-%d %H:%M:%S')
        serializable['format'] = 'occultong_encrypted_v1'
        return json.dumps(serializable, ensure_ascii=False, indent=2)

    @staticmethod
    def deserialize_encrypted_data(serialized: str) -> Dict[str, Any]:
        """Десериализация зашифрованных данных из строки JSON (без изменений)"""
        try:
            data = json.loads(serialized)
        except json.JSONDecodeError as e:
            raise ValueError(f"Неверный формат данных: {str(e)}")
        # Проверка формата
        if data.get('format') != 'occultong_encrypted_v1':
            raise ValueError("Неподдерживаемый формат зашифрованных данных")
        # Восстановление бинарных данных
        deserialized = {}
        binary_keys = ['ciphertext', 'salt', 'iv', 'tag', 'nonce', 'checksum', 'initial_counter', 'encoded', 'aad',
                       'mac']
        for key, value in data.items():
            if key in binary_keys and isinstance(value, str):
                try:
                    deserialized[key] = base64.b64decode(value.encode('utf-8'))
                except Exception as e:
                    raise ValueError(f"Ошибка декодирования {key}: {str(e)}")
            else:
                deserialized[key] = value
        return deserialized

    @staticmethod
    def save_encrypted_file(encrypted_data: Dict[str, Any], filepath: str) -> None:
        """Сохранение зашифрованных данных в файл с расширением .ongcrypt (без изменений)"""
        serialized = EncryptionManager.serialize_encrypted_data(encrypted_data)
        # Добавление сигнатуры файла для идентификации
        signature = b'ONGCRYPT\x01\x00\x00\x00'  # Магические байты + версия
        with open(filepath, 'wb') as f:
            f.write(signature)
            f.write(serialized.encode('utf-8'))

    @staticmethod
    def load_encrypted_file(filepath: str) -> Dict[str, Any]:
        """Загрузка зашифрованных данных из файла .ongcrypt (без изменений)"""
        with open(filepath, 'rb') as f:
            # Проверка сигнатуры
            signature = f.read(12)
            expected_signature = b'ONGCRYPT\x01\x00\x00\x00'
            if signature != expected_signature:
                # Попытка загрузить как обычный JSON (без сигнатуры)
                f.seek(0)
                content = f.read().decode('utf-8')
                return EncryptionManager.deserialize_encrypted_data(content)
            # Загрузка основного содержимого
            content = f.read().decode('utf-8')
            return EncryptionManager.deserialize_encrypted_data(content)

    @staticmethod
    def identify_data_type(data: bytes) -> Dict[str, Any]:
        """Определяет тип данных с расширенной информацией (без изменений)"""
        # Попытка декодировать как UTF-8
        if not data:
            return {
                'type': 'text',
                'encoding': 'utf-8',
                'preview': '',
                'is_text': True
            }
        try:
            decoded = data.decode('utf-8')
            # Проверка, что большая часть данных - текст
            text_ratio = sum(1 for c in decoded if c.isprintable() or c in '\n\r\t') / len(decoded)
            if text_ratio > 0.8:
                return {
                    'type': 'text',
                    'encoding': 'utf-8',
                    'preview': decoded[:100],
                    'is_text': True
                }
        except UnicodeDecodeError:
            pass

        # Проверка на изображение
        try:
            from PIL import Image
            import io
            with Image.open(io.BytesIO(data)) as img:
                return {
                    'type': 'image',
                    'format': img.format,
                    'dimensions': f"{img.width}x{img.height}",
                    'mode': img.mode,
                    'size': len(data),
                    'is_text': False
                }
        except Exception:
            pass

        # Проверка на аудио
        try:
            import wave
            import io
            with wave.open(io.BytesIO(data), 'rb') as wav:
                frame_rate = wav.getframerate()
                return {
                    'type': 'audio',
                    'channels': wav.getnchannels(),
                    'sample_rate': frame_rate,
                    'frames': wav.getnframes(),
                    'duration': f"{wav.getnframes() / frame_rate:.2f} sec" if frame_rate > 0 else "н/д",
                    'size': len(data),
                    'is_text': False
                }
        except Exception:
            pass

        # Проверка на архив
        if data[:4] in [b'PK\x03\x04', b'Rar!', b'7z\xBC\xAF']:
            return {
                'type': 'archive',
                'size': len(data),
                'is_text': False
            }

        # По умолчанию - бинарные данные
        return {
            'type': 'binary',
            'size': len(data),
            'is_text': False
        }


# ───────────────────────────────────────────────
# 📊 КЛАСС АНАЛИЗА ФАЙЛОВ ДЛЯ СТЕГАНОГРАФИИ
# ───────────────────────────────────────────────
class FileAnalyzer:
    """Класс для анализа файлов на наличие стеганографических данных с расширенным набором тестов (15+ метрик)"""

    @staticmethod
    def calculate_entropy(data: bytes) -> float:
        """
        Рассчитывает энтропию Шеннона для данных.
        Энтропия измеряет степень случайности/хаотичности данных.
        """
        if not data:
            return 0.0
        # Подсчитываем частоту каждого байта
        byte_counts = np.bincount(np.frombuffer(data, dtype=np.uint8), minlength=256)
        total = len(data)
        # Рассчитываем вероятности
        probabilities = byte_counts / total
        probabilities = probabilities[probabilities > 0]  # Исключаем нулевые вероятности
        # Формула энтропии Шеннона
        entropy = -np.sum(probabilities * np.log2(probabilities))
        return entropy

    @staticmethod
    def calculate_block_entropy(pixels: np.ndarray, block_size: int = 8) -> dict:
        """
        Рассчитывает энтропию по блокам изображения для выявления аномалий.
        Стеганография часто создает неравномерное распределение энтропии по блокам.
        """
        if pixels.ndim == 3:
            # Конвертируем в оттенки серого для анализа
            gray = np.dot(pixels[..., :3], [0.299, 0.587, 0.114])
        else:
            gray = pixels.astype(np.float32)
        h, w = gray.shape
        blocks_h = h // block_size
        blocks_w = w // block_size
        block_entropies = []
        entropy_map = np.zeros((blocks_h, blocks_w))

        for i in range(blocks_h):
            for j in range(blocks_w):
                block = gray[i * block_size:(i + 1) * block_size, j * block_size:(j + 1) * block_size]
                # 256 корзин: энтропия блока измеряется в битах без огрубления
                # до 16 уровней (ранее потолок 4 бита делал проверку >7.8 бит
                # математически недостижимой).
                hist, _ = np.histogram(block.flatten(), bins=256, range=(0, 256))
                hist = hist[hist > 0]
                if len(hist) > 0:
                    probs = hist / np.sum(hist)
                    # hist уже очищен от нулевых корзин, поэтому log2(0) не
                    # возникает; epsilon здесь раньше давал отрицательную
                    # энтропию для однотонных блоков.
                    entropy = -np.sum(probs * np.log2(probs))
                    block_entropies.append(entropy)
                    entropy_map[i, j] = entropy

        if not block_entropies:
            return {
                'mean_entropy': 0.0,
                'std_entropy': 0.0,
                'min_entropy': 0.0,
                'max_entropy': 0.0,
                'normalized_mean_entropy': 0.0,
                'theoretical_max_entropy': 0.0,
                'block_count': 0,
                'suspicion_level': 10,
                'interpretation': 'Недостаточно данных',
                'entropy_map': entropy_map.tolist()
            }

        mean_entropy = np.mean(block_entropies)
        std_entropy = np.std(block_entropies)
        min_entropy = np.min(block_entropies)
        max_entropy = np.max(block_entropies)

        # 64 пикселя в блоке 8x8 не могут дать больше log2(64)=6 бит даже
        # при 256 корзинах. Нормируем на достижимый максимум, чтобы порог
        # «почти равномерный блок» был осмысленным.
        theoretical_max = min(8.0, float(np.log2(max(1, block_size * block_size))))
        normalized_mean = mean_entropy / theoretical_max if theoretical_max > 0 else 0.0
        if normalized_mean > 0.9 and std_entropy < 0.4:
            suspicion_level = 70
            interpretation = 'Все блоки почти равномерны и однородны — возможна LSB-замена, но также шум/градиент/сжатие'
        elif mean_entropy < 0.5:
            suspicion_level = 0
            interpretation = 'Однотонные или почти однотонные блоки — признаков скрытого шума нет'
        elif std_entropy < 0.3:
            suspicion_level = 30
            interpretation = 'Низкая вариативность блочной энтропии (неспецифичный признак: однотонные и синтетические изображения дают тот же результат)'
        elif std_entropy < 0.5:
            suspicion_level = 25
            interpretation = 'Умеренная вариативность энтропии по блокам'
        elif std_entropy < 0.8:
            suspicion_level = 15
            interpretation = 'Обычная вариативность энтропии по блокам'
        else:
            suspicion_level = 10
            interpretation = 'Высокая вариативность энтропии по блокам (обычно для детальных изображений)'

        return {
            'mean_entropy': float(mean_entropy),
            'std_entropy': float(std_entropy),
            'min_entropy': float(min_entropy),
            'max_entropy': float(max_entropy),
            'normalized_mean_entropy': float(normalized_mean),
            'theoretical_max_entropy': float(theoretical_max),
            'block_count': len(block_entropies),
            'suspicion_level': suspicion_level,
            'interpretation': interpretation,
            'entropy_values': block_entropies,
            'entropy_map': entropy_map.tolist(),
            'block_size': block_size
        }

    @staticmethod
    def analyze_lsb_distribution(pixels: np.ndarray) -> dict:
        """
        Анализирует распределение младших битов (LSB) с применением статистического теста.
        При стеганографии распределение LSB становится искусственно равномерным (близко к 50/50),
        в то время как естественные изображения часто имеют статистически значимое смещение.
        """
        # Извлекаем младшие биты всех каналов
        if pixels.ndim == 3:
            # Обрабатываем все каналы отдельно для большей точности
            lsb_values = []
            for channel in range(min(3, pixels.shape[2])):
                channel_data = pixels[:, :, channel].flatten()
                lsb_values.append(channel_data & 1)
            lsb_values = np.concatenate(lsb_values)
        else:
            lsb_values = (pixels & 1).flatten()

        # Подсчитываем количество нулей и единиц
        zeros_count = np.sum(lsb_values == 0)
        ones_count = np.sum(lsb_values == 1)
        total = len(lsb_values)

        if total == 0:
            return {
                'zeros_count': 0,
                'ones_count': 0,
                'balance': 0.0,
                'p_value': 1.0,
                'chi_square': 0.0,
                'suspicion_level': 0,
                'interpretation': 'Недостаточно данных для анализа',
                'is_statistically_significant': False,
                'deviation': 0.0
            }

        # Рассчитываем фактическое соотношение
        ratio_ones = ones_count / total
        balance = abs(ratio_ones - 0.5)  # 0.0 = идеально 50/50, 0.5 = полностью смещено
        deviation = ratio_ones - 0.5  # Со знаком для определения направления смещения

        # СТАТИСТИЧЕСКИЙ ТЕСТ 1: биномиальный тест на равномерность
        p_value = binomtest(ones_count, n=total, p=0.5, alternative='two-sided').pvalue

        # СТАТИСТИЧЕСКИЙ ТЕСТ 2: хи-квадрат тест
        expected = total / 2
        chi_square = ((zeros_count - expected) ** 2 + (ones_count - expected) ** 2) / expected

        # ВАЖНО: это тест на СМЕЩЕНИЕ (H0: p=0.5), а не детектор
        # стеганографии. Высокий p-value означает лишь отсутствие
        # доказательств смещения; он бывает и у случайных, и у насыщенных
        # изображений. Поэтому не ставим ему высокий балл подозрительности.
        # Основной статистический тест для LSB-замены — анализ пар значений
        # (analyze_lsb_chi_square) и RS-анализ ниже.
        is_significant = bool(p_value < 0.05)
        if p_value > 0.85:
            suspicion_level = 35
            interpretation = 'Младшие биты почти несмещены (p=%.4f); это совместимо и с шумом, и с LSB-заменой — нужен парный тест' % p_value
        elif p_value > 0.3:
            suspicion_level = 20
            interpretation = 'Умеренная равномерность младших битов (p=%.4f)' % p_value
        elif p_value > 0.05:
            suspicion_level = 12
            interpretation = 'Слабое отклонение от равномерности (p=%.4f)' % p_value
        else:
            suspicion_level = 5
            interpretation = 'Обнаружено статистически значимое смещение младших битов (p=%.4f)' % p_value

        return {
            'zeros_count': int(zeros_count),
            'ones_count': int(ones_count),
            'ratio_ones': float(ratio_ones),
            'balance': float(balance),  # 0.0 = идеально 50/50
            'deviation': float(deviation),  # Со знаком
            'p_value': float(p_value),
            'chi_square': float(chi_square),
            'suspicion_level': suspicion_level,
            'interpretation': interpretation,
            'is_statistically_significant': is_significant,
            'description': 'Проверяется только доля единичных младших битов (биномиальный тест H0: 50/50). Несмещённость не доказывает стеганографию; для LSB-замены используйте парный χ² и RS-анализ.'
        }

    @staticmethod
    def _rgb_or_gray_channels(pixels: np.ndarray) -> list:
        """Возвращает каналы 0..255 без альфа-канала; альфа не является LSB-носителем."""
        arr = np.asarray(pixels)
        if arr.ndim == 2:
            return [arr]
        if arr.ndim == 3:
            return [arr[:, :, c] for c in range(min(3, arr.shape[2]))]
        return []

    @staticmethod
    def analyze_lsb_chi_square(pixels: np.ndarray) -> dict:
        """Парный χ²-тест Уэстфельда—Пфитцмана для LSB-замены.

        Для пар значений (2k, 2k+1) проверяется H0: частоты равны. При
        заполнении LSB случайными битами пары выравниваются, и статистика
        возрастает; малые p-value означают, что выравнивание НЕ обнаружено.
        Высокое p-value — лишь совместимость с LSB-заменой, не доказательство.
        """
        arr = np.asarray(pixels)
        if arr.size == 0:
            return {
                'chi_square': 0.0, 'degrees_of_freedom': 0, 'p_value': 1.0,
                'active_pairs': 0, 'suspicion_level': 0, 'reliable': False,
                'channels': [], 'interpretation': 'Недостаточно данных для парного χ²-теста',
                'description': 'Парный χ²-тест выравнивания частот соседних значений (2k, 2k+1).'
            }
        if arr.dtype != np.uint8 or arr.ndim not in (2, 3):
            arr = np.clip(arr, 0, 255).astype(np.uint8)
        channels = FileAnalyzer._rgb_or_gray_channels(arr)
        total_stat = 0.0
        total_dof = 0
        total_active = 0
        total_values = 0
        per_channel = []
        for index, channel in enumerate(channels):
            values = channel.reshape(-1)
            counts = np.bincount(values, minlength=256).astype(np.float64)
            even = counts[0:256:2]
            odd = counts[1:256:2]
            pair_totals = even + odd
            active = pair_totals > 0
            statistic = float(np.sum((even[active] - odd[active]) ** 2 / pair_totals[active]))
            dof = int(np.count_nonzero(active) - 1)
            p_value = float(chi2_distribution.sf(statistic, dof)) if dof > 0 else 1.0
            total_stat += statistic
            total_dof += max(0, dof)
            total_active += int(np.count_nonzero(active))
            total_values += int(values.size)
            per_channel.append({
                'channel': index, 'chi_square': statistic, 'degrees_of_freedom': dof,
                'p_value': p_value, 'active_pairs': int(np.count_nonzero(active))
            })
        # Парные статистики независимых каналов складываются, степени свободы тоже.
        p_total = float(chi2_distribution.sf(total_stat, total_dof)) if total_dof > 0 else 1.0
        reliable = total_values >= 4096 and total_active >= 64 and total_dof >= 64
        if not reliable:
            suspicion = 0
            interpretation = 'Недостаточно пикселей/активных пар для надёжного парного χ²-теста (нужно >=4096 значений и >=64 активных пар)'
        elif p_total >= 0.999:
            suspicion = 80
            interpretation = 'Сильное выравнивание пар значений (p=%.5f): совместимо с LSB-заменой. Требует проверки RS и визуального анализа.' % p_total
        elif p_total >= 0.99:
            suspicion = 55
            interpretation = 'Заметное выравнивание пар значений (p=%.5f): возможна LSB-замена' % p_total
        elif p_total >= 0.95:
            suspicion = 25
            interpretation = 'Слабое выравнивание пар (p=%.4f): вывод неопределён' % p_total
        else:
            suspicion = 5
            interpretation = 'Распределение пар значимо не выровнено (p=%.5f): признаки LSB-замены не обнаружены' % p_total
        return {
            'chi_square': float(total_stat), 'degrees_of_freedom': int(total_dof),
            'p_value': float(p_total), 'active_pairs': int(total_active),
            'sample_values': int(total_values), 'suspicion_level': suspicion,
            'reliable': bool(reliable), 'channels': per_channel,
            'interpretation': interpretation,
            'description': 'Парный χ²-тест: сравниваются частоты значений 2k и 2k+1. Высокое p-value указывает на выравнивание, характерное для LSB-замены; это статистический признак, а не доказательство.'
        }

    @staticmethod
    def analyze_rs(pixels: np.ndarray, block_size: int = 4) -> dict:
        """RS-анализ Фридрих и соавт. с маской и двойственной маской.

        Группы соседних пикселей возмущаются F(x)=x+1 для чётных и x-1 для
        нечётных. Считаются доли регулярных/сингулярных групп для маски
        [0,1,0,1,...] и дополнительной. Оценка длины вложения применима
        только при R_M>S_M; при сильном вложении или шумном изображении
        она ненадёжна и помечается как недоступная.
        """
        if block_size < 2 or block_size % 2:
            raise ValueError('block_size должен быть чётным и >= 2')
        arr = np.asarray(pixels)
        if arr.size == 0 or arr.ndim not in (2, 3):
            return {
                'r_plus': 0.0, 's_plus': 0.0, 'r_minus': 0.0, 's_minus': 0.0,
                'imbalance': 0.0, 'estimated_payload_rate': None,
                'estimate_available': False, 'group_count': 0, 'reliable': False,
                'suspicion_level': 0, 'interpretation': 'Недостаточно данных для RS-анализа'
            }
        if arr.dtype != np.uint8:
            arr = np.clip(arr, 0, 255).astype(np.uint8)
        counts = np.zeros(4, dtype=np.int64)  # R_M, S_M, R_-M, S_-M
        groups_total = 0
        base_mask = (np.arange(block_size) % 2) == 1
        for channel in FileAnalyzer._rgb_or_gray_channels(arr):
            flat = channel.reshape(-1).astype(np.int16)
            usable = (flat.size // block_size) * block_size
            if usable < block_size:
                continue
            blocks = flat[:usable].reshape(-1, block_size)
            f0 = np.abs(np.diff(blocks, axis=1)).sum(axis=1)
            for variant, mask in enumerate((base_mask, ~base_mask)):
                flipped = blocks.copy()
                selected = blocks[:, mask]
                flipped[:, mask] = np.where(selected % 2 == 0, selected + 1, selected - 1)
                f1 = np.abs(np.diff(flipped, axis=1)).sum(axis=1)
                counts[variant * 2] += int(np.count_nonzero(f1 > f0))
                counts[variant * 2 + 1] += int(np.count_nonzero(f1 < f0))
            groups_total += int(len(blocks))
        if groups_total == 0:
            return {
                'r_plus': 0.0, 's_plus': 0.0, 'r_minus': 0.0, 's_minus': 0.0,
                'imbalance': 0.0, 'estimated_payload_rate': None,
                'estimate_available': False, 'group_count': 0, 'reliable': False,
                'suspicion_level': 0, 'interpretation': 'Изображение слишком мало для RS-анализа'
            }
        r_plus, s_plus, r_minus, s_minus = (counts / groups_total).tolist()
        d_plus = r_plus - s_plus
        d_minus = r_minus - s_minus
        estimate = None
        if d_minus > 1e-9 and d_plus >= 0:
            candidate = 1.0 - d_plus / d_minus
            if -0.05 <= candidate <= 1.05:
                estimate = float(np.clip(candidate, 0.0, 1.0))
        reliable = groups_total >= 1024
        if not reliable:
            suspicion = 0
            interpretation = 'Недостаточно групп (нужно >=1024) для устойчивого RS-вывода'
        elif d_plus < 0 and abs(d_plus) > 0.01:
            suspicion = 40
            interpretation = 'R_M<S_M: изображение уже насыщено LSB-изменениями либо сильно зашумлено; оценка доли вложения недоступна'
        elif estimate is not None and estimate >= 0.35:
            suspicion = 70
            interpretation = 'RS-оценка доли изменённых LSB ≈ %.0f%% — возможна LSB-стеганография' % (estimate * 100)
        elif estimate is not None and estimate >= 0.10:
            suspicion = 45
            interpretation = 'RS-оценка доли изменённых LSB ≈ %.0f%% — слабый признак, нужна проверка' % (estimate * 100)
        elif abs(d_plus) <= 0.01:
            suspicion = 20
            interpretation = 'R_M≈S_M: RS-асимметрия отсутствует (возможно полное вложение или шум; неспецифично)'
        else:
            suspicion = 10
            interpretation = 'RS-асимметрия мала: выраженных признаков LSB-замены не обнаружено'
        return {
            'r_plus': float(r_plus), 's_plus': float(s_plus),
            'r_minus': float(r_minus), 's_minus': float(s_minus),
            'imbalance': float(d_plus),
            'estimated_payload_rate': estimate, 'estimate_available': estimate is not None,
            'group_count': int(groups_total), 'reliable': bool(reliable),
            'suspicion_level': suspicion, 'interpretation': interpretation,
            # Совместимые с прежним интерфейсом псевдонимы:
            'rpm': float(r_plus), 'spm': float(s_plus),
            'rmm': float(r_minus), 'smm': float(s_minus),
            'description': 'RS-анализ (маска/двойственная маска). Оценка payload_rate — статистическая, а не точное извлечение; для цветных изображений каналы объединены, альфа исключена.'
        }

    @staticmethod
    def analyze_pixel_correlation(pixels: np.ndarray) -> dict:
        """
        Анализирует корреляцию между соседними пикселями без искажения знака.
        Естественные изображения имеют высокую ПОЛОЖИТЕЛЬНУЮ корреляцию (>0.8).
        Стеганография снижает корреляцию, делая её ближе к нулю или отрицательной.
        """
        if pixels.ndim == 3:
            # Конвертируем в оттенки серого для анализа пространственных зависимостей
            gray = np.dot(pixels[..., :3], [0.299, 0.587, 0.114]).astype(np.uint8)
        else:
            gray = pixels.astype(np.uint8)

        h, w = gray.shape
        if h < 2 or w < 2:
            return {
                'horizontal_corr': 0.0,
                'vertical_corr': 0.0,
                'diagonal_corr': 0.0,
                'avg_corr': 0.0,
                'suspicion_level': 10,
                'interpretation': 'Изображение слишком маленькое для анализа корреляции',
                'description': 'Корреляция соседних пикселей снижается при стеганографии. Естественные изображения имеют высокую положительную корреляцию (>0.8).'
            }

        # Горизонтальная корреляция (БЕЗ абсолютного значения!)
        x_h = gray[:, :-1].flatten().astype(np.float32)
        y_h = gray[:, 1:].flatten().astype(np.float32)
        if len(x_h) > 1:
            mean_x_h, mean_y_h = np.mean(x_h), np.mean(y_h)
            numerator_h = np.sum((x_h - mean_x_h) * (y_h - mean_y_h))
            denominator_h = np.sqrt(np.sum((x_h - mean_x_h) ** 2) * np.sum((y_h - mean_y_h) ** 2))
            horizontal_corr = numerator_h / denominator_h if denominator_h != 0 else 0.0
        else:
            horizontal_corr = 0.0

        # Вертикальная корреляция (БЕЗ абсолютного значения!)
        x_v = gray[:-1, :].flatten().astype(np.float32)
        y_v = gray[1:, :].flatten().astype(np.float32)
        if len(x_v) > 1:
            mean_x_v, mean_y_v = np.mean(x_v), np.mean(y_v)
            numerator_v = np.sum((x_v - mean_x_v) * (y_v - mean_y_v))
            denominator_v = np.sqrt(np.sum((x_v - mean_x_v) ** 2) * np.sum((y_v - mean_y_v) ** 2))
            vertical_corr = numerator_v / denominator_v if denominator_v != 0 else 0.0
        else:
            vertical_corr = 0.0

        # Диагональная корреляция (дополнительная метрика)
        min_dim = min(h, w) - 1
        if min_dim > 1:
            x_d = gray[:min_dim, :min_dim].flatten().astype(np.float32)
            y_d = gray[1:min_dim + 1, 1:min_dim + 1].flatten().astype(np.float32)
            mean_x_d, mean_y_d = np.mean(x_d), np.mean(y_d)
            numerator_d = np.sum((x_d - mean_x_d) * (y_d - mean_y_d))
            denominator_d = np.sqrt(np.sum((x_d - mean_x_d) ** 2) * np.sum((y_d - mean_y_d) ** 2))
            diagonal_corr = numerator_d / denominator_d if denominator_d != 0 else 0.0
        else:
            diagonal_corr = 0.0

        # Средняя корреляция (сохраняем знак!)
        avg_corr = (horizontal_corr + vertical_corr + diagonal_corr) / 3.0

        # ИНТЕРПРЕТАЦИЯ:
        # Естественные изображения: высокая ПОЛОЖИТЕЛЬНАЯ корреляция (>0.8)
        # Стеганография: снижение корреляции (<0.7), возможна отрицательная корреляция
        if avg_corr < 0.5:
            suspicion_level = 90
            interpretation = 'Крайне низкая корреляция (%.3f) - сильный признак стеганографии' % avg_corr
        elif avg_corr < 0.65:
            suspicion_level = 75
            interpretation = 'Значительно сниженная корреляция (%.3f)' % avg_corr
        elif avg_corr < 0.78:
            suspicion_level = 50
            interpretation = 'Умеренно сниженная корреляция (%.3f)' % avg_corr
        elif avg_corr < 0.85:
            suspicion_level = 25
            interpretation = 'Нормальная корреляция (%.3f)' % avg_corr
        else:
            suspicion_level = 10
            interpretation = 'Высокая корреляция (%.3f) - естественное изображение' % avg_corr

        # Дополнительная проверка: отрицательная корреляция всегда подозрительна
        negative_count = sum(1 for c in [horizontal_corr, vertical_corr, diagonal_corr] if c < 0)
        if negative_count > 0:
            suspicion_level = min(100, suspicion_level + 20 * negative_count)
            interpretation += ' | обнаружена отрицательная корреляция (%d направлений)' % negative_count

        return {
            'horizontal_corr': float(horizontal_corr),
            'vertical_corr': float(vertical_corr),
            'diagonal_corr': float(diagonal_corr),
            'avg_corr': float(avg_corr),
            'suspicion_level': suspicion_level,
            'interpretation': interpretation,
            'description': 'Естественные изображения имеют высокую положительную корреляцию соседних пикселей (>0.8). Стеганография снижает корреляцию, делая изображение более "случайным". Отрицательная корреляция - сильный признак аномалии.'
        }

    @staticmethod
    def analyze_noise_pattern(image: np.ndarray) -> dict:
        """
        Анализирует шумовой паттерн изображения.
        Стеганография может создавать аномальные шумовые паттерны.
        """
        if image.ndim == 3:
            # Конвертируем в оттенки серого для анализа
            gray = np.dot(image[..., :3], [0.299, 0.587, 0.114])
        else:
            gray = image.astype(np.float32)

        # Применяем размытие для выделения шумовой компоненты
        blurred = cv2.GaussianBlur(gray, (5, 5), 0)
        noise = gray - blurred

        # Анализируем статистику шума
        noise_std = np.std(noise)
        noise_mean = np.mean(noise)
        noise_skewness = skew(noise.flatten()) if noise_std > 0 else 0.0
        noise_kurtosis = kurtosis(noise.flatten()) if noise_std > 0 else 0.0

        # Правильная интерпретация:
        if noise_std < 2.0:  # Слишком низкая дисперсия = подозрительно
            suspicion_level = 85
            interpretation = 'Аномально низкая дисперсия шума (%.2f) - подозрительно' % noise_std
        elif noise_std < 4.0:
            suspicion_level = 60
            interpretation = 'Пониженная дисперсия шума (%.2f)' % noise_std
        elif noise_std > 15.0:  # Слишком высокая дисперсия тоже подозрительна
            suspicion_level = 70
            interpretation = 'Аномально высокая дисперсия шума (%.2f) - возможна обработка' % noise_std
        else:
            suspicion_level = 10
            interpretation = 'Нормальная дисперсия шума (%.2f)' % noise_std

        # Дополнительная проверка: асимметрия шума
        if abs(noise_skewness) > 1.0:
            suspicion_level = min(100, suspicion_level + 15)
            interpretation += ' | асимметрия шума (%.2f)' % noise_skewness

        return {
            'std_deviation': float(noise_std),
            'mean': float(noise_mean),
            'skewness': float(noise_skewness),
            'kurtosis': float(noise_kurtosis),
            'suspicion_level': suspicion_level,
            'interpretation': interpretation,
            'noise_map': noise.tolist()  # Для визуализации
        }

    @staticmethod
    def analyze_histogram(data: np.ndarray) -> dict:
        """
        Анализирует гистограмму распределения значений.
        Выявляет аномалии в распределении (провалы, пики, периодичность).
        """
        # Строим гистограмму только по информативным каналам: альфа-канал
        # не должен искажать распределение RGB-пикселей.
        arr = np.asarray(data)
        if arr.ndim == 3:
            arr = arr[..., :min(3, arr.shape[2])]
        elif arr.ndim not in (1, 2):
            arr = arr.reshape(-1)
        values = np.clip(arr, 0, 255).astype(np.uint8, copy=False).reshape(-1)
        histogram, bin_edges = np.histogram(values, bins=256, range=(0, 256))
        total_values = int(values.size)

        # Анализируем гладкость гистограммы
        smoothness = np.mean(np.abs(np.diff(histogram)))

        # Ищем пики и провалы
        peaks = np.where(histogram > np.mean(histogram) + 2 * np.std(histogram))[0]
        valleys = np.where(histogram < np.mean(histogram) - 2 * np.std(histogram))[0]

        # Периодичность: максимальная нормированная автокорреляция гистограммы
        # при ненулевых лагах. Раньше знаменатель брался из середины массива
        # корреляции и мог случайно оказаться нулём; используем lag-0.
        centered = histogram.astype(np.float64) - np.mean(histogram)
        autocorr = np.correlate(centered, centered, mode='full')
        zero_lag = float(autocorr[len(autocorr) // 2]) if len(autocorr) else 0.0
        periodicity_score = 0.0
        if zero_lag > 0 and len(histogram) > 2:
            neighbors = np.maximum(0.0, autocorr[len(autocorr) // 2 + 1:])
            periodicity_score = float(np.max(neighbors) / zero_lag)

        # Тест равномерности распределения значений: χ² Пирсона по 256 корзинам.
        # Раньше здесь вызывался kstest(histogram, 'uniform'), который сравнивал
        # СЧЁТЧИКИ корзин с равномерным распределением и был статистически
        # некорректен. Ожидаемая частота для каждой корзины = N/256.
        expected = total_values / 256.0
        if expected > 0:
            chi_square_stat = float(np.sum((histogram - expected) ** 2 / expected))
            chi_square_pvalue = float(chi2_distribution.sf(chi_square_stat, 255))
        else:
            chi_square_stat = 0.0
            chi_square_pvalue = 1.0
        reliable = total_values >= 65536

        # Интерпретация результатов
        suspicion_level = 0
        issues = []
        if len(peaks) > 10:
            suspicion_level += 10
            issues.append('Много пиков (%d)' % len(peaks))
        if len(valleys) > 10:
            suspicion_level += 10
            issues.append('Много провалов (%d)' % len(valleys))
        if periodicity_score > 0.3:
            suspicion_level += 20
            issues.append('Периодичность (%.2f)' % periodicity_score)
        if smoothness < np.mean(histogram) * 0.1:
            suspicion_level += 10
            issues.append('Негладкое распределение')
        if reliable and chi_square_pvalue > 0.99:
            suspicion_level += 20
            issues.append('Гистограмма неотличима от равномерной (χ² p=%.4f); это может быть шум/шифр, но не только стеганография' % chi_square_pvalue)
        if not reliable:
            issues.append('Выборка менее 65 536 значений — вывод о равномерности гистограммы предварительный')

        return {
            'histogram': histogram.tolist(),
            'smoothness': float(smoothness),
            'peaks_count': len(peaks),
            'valleys_count': len(valleys),
            'periodicity_score': float(periodicity_score),
            'chi_square_statistic': float(chi_square_stat),
            'chi_square_pvalue': float(chi_square_pvalue),
            'degrees_of_freedom': 255,
            # Устаревшие имена сохранены для совместимости API; значения теперь
            # относятся к корректному χ²-тесту, а не к KS.
            'ks_statistic': float(chi_square_stat),
            'ks_pvalue': float(chi_square_pvalue),
            'sample_values': total_values,
            'reliable': bool(reliable),
            'suspicion_level': min(suspicion_level, 100),
            'issues': issues,
            'interpretation': ', '.join(issues) if issues else 'Нормальное распределение'
        }

    @staticmethod
    def analyze_color_channel_correlation(pixels: np.ndarray) -> dict:
        """
        Анализирует корреляцию между цветовыми каналами (только для цветных изображений).
        Стеганография может нарушать естественные соотношения между каналами.
        """
        if pixels.ndim != 3 or pixels.shape[2] < 3:
            return {
                'correlation_r_g': 0.0,
                'correlation_g_b': 0.0,
                'correlation_r_b': 0.0,
                'avg_correlation': 0.0,
                'channel_balance': 0.0,
                'suspicion_level': 0,
                'interpretation': 'Не цветное изображение'
            }

        # Извлекаем каналы
        r = pixels[:, :, 0].flatten().astype(np.float32)
        g = pixels[:, :, 1].flatten().astype(np.float32)
        b = pixels[:, :, 2].flatten().astype(np.float32)

        # Рассчитываем корреляции
        corr_rg = np.corrcoef(r, g)[0, 1] if len(r) > 1 else 0.0
        corr_gb = np.corrcoef(g, b)[0, 1] if len(g) > 1 else 0.0
        corr_rb = np.corrcoef(r, b)[0, 1] if len(r) > 1 else 0.0

        # Средняя корреляция
        avg_corr = (abs(corr_rg) + abs(corr_gb) + abs(corr_rb)) / 3

        # Анализ баланса каналов (отношение средних значений)
        mean_r, mean_g, mean_b = np.mean(r), np.mean(g), np.mean(b)
        max_mean = max(mean_r, mean_g, mean_b)
        min_mean = min(mean_r, mean_g, mean_b)
        channel_balance = (max_mean - min_mean) / max_mean if max_mean > 0 else 0.0

        # Естественные изображения имеют высокую корреляцию между каналами (>0.85)
        if avg_corr < 0.7:
            suspicion_level = 80
            interpretation = 'Низкая корреляция каналов (%.3f) - подозрительно' % avg_corr
        elif avg_corr < 0.8:
            suspicion_level = 60
            interpretation = 'Умеренная корреляция каналов (%.3f)' % avg_corr
        elif avg_corr < 0.9:
            suspicion_level = 30
            interpretation = 'Нормальная корреляция каналов (%.3f)' % avg_corr
        else:
            suspicion_level = 10
            interpretation = 'Высокая корреляция каналов (%.3f) - естественно' % avg_corr

        # Дополнительная проверка: сильный дисбаланс каналов
        if channel_balance > 0.4:
            suspicion_level = min(100, suspicion_level + 15)
            interpretation += ' | дисбаланс каналов (%.2f)' % channel_balance

        return {
            'correlation_r_g': float(corr_rg),
            'correlation_g_b': float(corr_gb),
            'correlation_r_b': float(corr_rb),
            'avg_correlation': float(avg_corr),
            'channel_balance': float(channel_balance),
            'mean_r': float(mean_r),
            'mean_g': float(mean_g),
            'mean_b': float(mean_b),
            'suspicion_level': suspicion_level,
            'interpretation': interpretation,
            'description': 'Естественные изображения имеют высокую корреляцию между цветовыми каналами (>0.85) и сбалансированные средние значения.'
        }

    @staticmethod
    def analyze_jpeg_artifacts(image_path: str) -> dict:
        """
        Анализирует артефакты JPEG сжатия для выявления признаков стеганографии.
        Работает только с JPEG изображениями.
        """
        file_ext = os.path.splitext(image_path)[1].lower()
        if file_ext not in ['.jpg', '.jpeg']:
            return {
                'artifact_score': 0.0,
                'blockiness': 0.0,
                'dct_histogram': [],
                'quality_estimate': 0,
                'suspicion_level': 0,
                'interpretation': 'Не JPEG изображение'
            }

        try:
            # Загружаем изображение в градациях серого
            img = cv2.imread(image_path, cv2.IMREAD_GRAYSCALE)
            if img is None:
                return {
                    'artifact_score': 0.0,
                    'blockiness': 0.0,
                    'dct_histogram': [],
                    'quality_estimate': 0,
                    'suspicion_level': 0,
                    'interpretation': 'Не удалось загрузить изображение'
                }

            h, w = img.shape

            # Анализируем границы блоков 8x8 (характерные для JPEG)
            blockiness_scores = []

            # Проверяем вертикальные границы блоков
            for x in range(8, w, 8):
                left_col = img[:, x - 1].astype(np.int16)
                right_col = img[:, x].astype(np.int16)
                diff = np.abs(left_col - right_col)
                blockiness_scores.append(np.mean(diff))

            # Проверяем горизонтальные границы блоков
            for y in range(8, h, 8):
                top_row = img[y - 1, :].astype(np.int16)
                bottom_row = img[y, :].astype(np.int16)
                diff = np.abs(top_row - bottom_row)
                blockiness_scores.append(np.mean(diff))

            if not blockiness_scores:
                return {
                    'artifact_score': 0.0,
                    'blockiness': 0.0,
                    'dct_histogram': [],
                    'quality_estimate': 0,
                    'suspicion_level': 10,
                    'interpretation': 'Недостаточно данных'
                }

            avg_blockiness = np.mean(blockiness_scores)

            # Анализ DCT коэффициентов (приблизительный через разность соседних пикселей)
            # В JPEG изображениях высокочастотные DCT коэффициенты часто обнуляются
            # что создает характерные артефакты
            horizontal_diff = np.abs(np.diff(img.astype(np.int16), axis=1))
            vertical_diff = np.abs(np.diff(img.astype(np.int16), axis=0))
            avg_diff = (np.mean(horizontal_diff) + np.mean(vertical_diff)) / 2

            # Оценка качества сжатия (грубая)
            quality_estimate = min(100, max(10, int(100 - avg_blockiness * 5)))

            # Высокая блочность может указывать на стеганографию или повторное сжатие
            if avg_blockiness > 8.0:
                suspicion_level = 70
                interpretation = 'Высокая блочность (%.2f) - возможно стеганография или повторное сжатие' % avg_blockiness
            elif avg_blockiness > 5.0:
                suspicion_level = 40
                interpretation = 'Умеренная блочность (%.2f)' % avg_blockiness
            else:
                suspicion_level = 20
                interpretation = 'Низкая блочность (%.2f) - естественные артефакты JPEG' % avg_blockiness

            # Дополнительная проверка: аномально низкая вариативность разностей
            diff_std = np.std(np.concatenate([horizontal_diff.flatten(), vertical_diff.flatten()]))
            if diff_std < 5.0:
                suspicion_level = min(100, suspicion_level + 20)
                interpretation += ' | аномально низкая вариативность градиентов'

            # Гистограмма разностей для анализа DCT-подобных артефактов
            diff_hist, _ = np.histogram(np.concatenate([horizontal_diff.flatten(), vertical_diff.flatten()]),
                                        bins=50, range=(0, 50))

            return {
                'artifact_score': float(avg_blockiness),
                'blockiness': float(avg_blockiness),
                'dct_histogram': diff_hist.tolist(),
                'quality_estimate': quality_estimate,
                'diff_std': float(diff_std),
                'avg_diff': float(avg_diff),
                'suspicion_level': suspicion_level,
                'interpretation': interpretation,
                'block_count_horizontal': w // 8,
                'block_count_vertical': h // 8,
                'description': 'Анализ артефактов блочной структуры JPEG. Аномальная блочность или низкая вариативность градиентов могут указывать на стеганографию.'
            }
        except Exception as e:
            return {
                'artifact_score': 0.0,
                'blockiness': 0.0,
                'dct_histogram': [],
                'quality_estimate': 0,
                'suspicion_level': 0,
                'interpretation': f'Ошибка анализа: {str(e)}'
            }

    @staticmethod
    def decode_pcm_samples(frames: bytes, sample_width: int, channels: int = 1) -> np.ndarray:
        """Декодирует PCM WAV (8/16/24/32 бит) в знаковые целые одного канала."""
        if sample_width not in (1, 2, 3, 4):
            raise ValueError(f"Неподдерживаемая разрядность PCM: {sample_width * 8} бит")
        if channels < 1:
            raise ValueError("Некорректное число аудиоканалов")
        block_align = sample_width * channels
        usable = len(frames) - (len(frames) % block_align)
        raw = frames[:usable]
        if sample_width == 1:
            samples = np.frombuffer(raw, dtype=np.uint8).astype(np.int16) - 128
        elif sample_width == 2:
            samples = np.frombuffer(raw, dtype='<i2')
        elif sample_width == 4:
            samples = np.frombuffer(raw, dtype='<i4')
        else:
            # 24-bit PCM: собираем знаковое 32-битное значение вручную.
            octets = np.frombuffer(raw, dtype=np.uint8).reshape(-1, 3).astype(np.int32)
            values = octets[:, 0] | (octets[:, 1] << 8) | (octets[:, 2] << 16)
            samples = np.where(values >= 0x800000, values - 0x1000000, values).astype(np.int32)
        if samples.size % channels:
            samples = samples[:samples.size - (samples.size % channels)]
        return samples.reshape(-1, channels)[:, 0]

    @staticmethod
    def analyze_audio_spectral_features(audio_path: str) -> dict:
        """
        Анализирует спектральные характеристики аудиофайла.
        Стеганография может создавать аномалии в спектре.
        """
        file_ext = os.path.splitext(audio_path)[1].lower()
        if file_ext != '.wav':
            return {
                'spectral_centroid_mean': 0.0,
                'spectral_flatness_mean': 0.0,
                'spectral_flatness_std': 0.0,
                'zero_crossing_rate': 0.0,
                'mfcc_mean': [],
                'suspicion_level': 0,
                'interpretation': 'Не WAV аудиофайл'
            }

        try:
            with wave.open(audio_path, 'rb') as wav:
                n_channels = wav.getnchannels()
                sample_rate = wav.getframerate()
                n_frames = wav.getnframes()
                sample_width = wav.getsampwidth()
                if wav.getcomptype() != 'NONE':
                    raise ValueError("Поддерживается только несжатый PCM WAV")
                frames = wav.readframes(n_frames)

                # 8/16/24/32-битный PCM и корректное межканальное выравнивание.
                audio_data = FileAnalyzer.decode_pcm_samples(frames, sample_width, n_channels)

                if len(audio_data) < 1024:
                    return {
                        'spectral_centroid_mean': 0.0,
                        'spectral_flatness_mean': 0.0,
                        'spectral_flatness_std': 0.0,
                        'zero_crossing_rate': 0.0,
                        'mfcc_mean': [],
                        'suspicion_level': 10,
                        'interpretation': 'Аудио слишком короткое'
                    }

                # Анализ zero-crossing rate (ZCR)
                zero_crossings = np.where(np.diff(np.signbit(audio_data)))[0]
                zcr = len(zero_crossings) / len(audio_data)

                # Делим на сегменты для анализа
                segment_size = 1024
                hop_size = 512
                n_segments = max(1, (len(audio_data) - segment_size) // hop_size)

                spectral_centroids = []
                spectral_flatness = []
                mfcc_coeffs = []

                for i in range(n_segments):
                    start = i * hop_size
                    end = start + segment_size
                    if end > len(audio_data):
                        break

                    segment = audio_data[start:end].astype(np.float32)

                    # Вычисляем спектр
                    spectrum = np.abs(np.fft.rfft(segment))
                    freqs = np.fft.rfftfreq(segment_size, 1 / sample_rate)

                    if np.sum(spectrum) > 0:
                        # Спектральный центроид
                        centroid = np.sum(freqs * spectrum) / np.sum(spectrum)
                        spectral_centroids.append(centroid)

                        # Спектральная плоскостность (мера шума)
                        geometric_mean = np.exp(np.mean(np.log(spectrum + 1e-10)))
                        arithmetic_mean = np.mean(spectrum)
                        flatness = geometric_mean / arithmetic_mean if arithmetic_mean > 0 else 0.0
                        spectral_flatness.append(flatness)

                    # MFCC (упрощенный расчет)
                    if i == 0:  # Только для первого сегмента для экономии времени
                        try:
                            from scipy.fftpack import dct as dct_transform
                            # Применяем окно Хэмминга
                            windowed = segment * np.hamming(segment_size)
                            # Спектр мощности
                            power_spectrum = np.abs(np.fft.rfft(windowed)) ** 2
                            # Фильтры в мел-шкале (упрощенно)
                            n_mfcc = 13
                            mfcc = dct_transform(np.log(power_spectrum[1:40] + 1e-10), type=2, norm='ortho')[:n_mfcc]
                            mfcc_coeffs.append(mfcc.tolist())
                        except:
                            mfcc_coeffs.append([0.0] * 13)

                if not spectral_centroids or not spectral_flatness:
                    return {
                        'spectral_centroid_mean': 0.0,
                        'spectral_flatness_mean': 0.0,
                        'spectral_flatness_std': 0.0,
                        'zero_crossing_rate': float(zcr),
                        'mfcc_mean': [],
                        'suspicion_level': 10,
                        'interpretation': 'Недостаточно данных'
                    }

                centroid_mean = np.mean(spectral_centroids)
                flatness_mean = np.mean(spectral_flatness)
                flatness_std = np.std(spectral_flatness)
                mfcc_mean = np.mean(mfcc_coeffs, axis=0).tolist() if mfcc_coeffs else []

                # Низкая вариативность спектральной плоскостности может указывать на стеганографию
                suspicion_level = 0
                issues = []

                if flatness_std < 0.05:
                    suspicion_level += 40
                    issues.append('Очень низкая вариативность спектра')
                elif flatness_std < 0.1:
                    suspicion_level += 25
                    issues.append('Низкая вариативность спектра')
                elif flatness_std < 0.2:
                    suspicion_level += 10
                    issues.append('Умеренная вариативность спектра')
                else:
                    suspicion_level += 5
                    issues.append('Высокая вариативность спектра')

                # Анализ ZCR
                if zcr < 0.05 or zcr > 0.3:  # Аномальные значения
                    suspicion_level += 20
                    issues.append('Аномальный zero-crossing rate (%.3f)' % zcr)

                # Анализ спектрального центроида
                if centroid_mean < 500 or centroid_mean > 8000:  # Зависит от типа аудио
                    suspicion_level += 15
                    issues.append('Аномальный спектральный центроид (%.0f Гц)' % centroid_mean)

                suspicion_level = min(100, suspicion_level)
                interpretation = '; '.join(issues[:3])  # Первые 3 проблемы

                return {
                    'spectral_centroid_mean': float(centroid_mean),
                    'spectral_flatness_mean': float(flatness_mean),
                    'spectral_flatness_std': float(flatness_std),
                    'zero_crossing_rate': float(zcr),
                    'mfcc_mean': mfcc_mean,
                    'segment_count': n_segments,
                    'sample_rate': sample_rate,
                    'suspicion_level': suspicion_level,
                    'interpretation': interpretation,
                    'description': 'Анализ спектральных характеристик аудио. Низкая вариативность спектральных признаков может указывать на стеганографию.'
                }
        except Exception as e:
            return {
                'spectral_centroid_mean': 0.0,
                'spectral_flatness_mean': 0.0,
                'spectral_flatness_std': 0.0,
                'zero_crossing_rate': 0.0,
                'mfcc_mean': [],
                'suspicion_level': 0,
                'interpretation': f'Ошибка анализа: {str(e)}'
            }

    @staticmethod
    def _to_gray(pixels: np.ndarray) -> np.ndarray:
        """RGB/RGBA -> uint8 grayscale; alpha is never treated as color."""
        arr = np.asarray(pixels)
        if arr.ndim == 3:
            arr = arr[..., :3]
            return cv2.cvtColor(arr.astype(np.uint8), cv2.COLOR_RGB2GRAY)
        return arr.astype(np.uint8)

    @staticmethod
    def analyze_gradient_statistics(pixels: np.ndarray) -> dict:
        """
        Анализирует статистику градиентов изображения.
        Стеганография изменяет распределение градиентов, делая его более равномерным.
        """
        gray = FileAnalyzer._to_gray(pixels)

        # Вычисляем градиенты Собеля
        sobelx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        sobely = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        gradient_magnitude = np.sqrt(sobelx ** 2 + sobely ** 2)

        # Статистика градиентов
        grad_mean = np.mean(gradient_magnitude)
        grad_std = np.std(gradient_magnitude)
        grad_skew = skew(gradient_magnitude.flatten())
        grad_kurt = kurtosis(gradient_magnitude.flatten())

        # Анализ распределения градиентов
        hist, _ = np.histogram(gradient_magnitude.flatten(), bins=50, range=(0, 255))
        smoothness = np.mean(np.abs(np.diff(hist)))

        # Тест на равномерность распределения градиентов
        from scipy.stats import chisquare
        chi2_stat, chi2_p = chisquare(hist + 1)  # +1 для избежания нулей

        # Интерпретация
        suspicion_level = 0
        issues = []

        if chi2_p > 0.9:  # Слишком равномерное распределение
            suspicion_level += 40
            issues.append('Искусственно равномерное распределение градиентов')

        if grad_std < 10.0:  # Слишком низкая вариативность градиентов
            suspicion_level += 30
            issues.append('Аномально низкая вариативность градиентов')

        if abs(grad_skew) < 0.5:  # Слишком симметричное распределение
            suspicion_level += 20
            issues.append('Слишком симметричное распределение градиентов')

        suspicion_level = min(100, suspicion_level)
        interpretation = '; '.join(issues) if issues else 'Нормальное распределение градиентов'

        return {
            'gradient_mean': float(grad_mean),
            'gradient_std': float(grad_std),
            'gradient_skewness': float(grad_skew),
            'gradient_kurtosis': float(grad_kurt),
            'chi2_statistic': float(chi2_stat),
            'chi2_pvalue': float(chi2_p),
            'smoothness': float(smoothness),
            'suspicion_level': suspicion_level,
            'interpretation': interpretation,
            'gradient_map': gradient_magnitude.tolist(),
            'description': 'Стеганография часто создает аномально равномерное распределение градиентов изображения.'
        }

    @staticmethod
    def analyze_frequency_domain(pixels: np.ndarray) -> dict:
        """
        Анализирует частотный спектр изображения (DCT и FFT).
        Стеганография создает аномалии в высокочастотных компонентах.
        """
        gray = FileAnalyzer._to_gray(pixels).astype(np.float32)

        h, w = gray.shape

        # Анализ через DCT (более релевантен для JPEG)
        try:
            # Блочное DCT 8x8
            block_size = 8
            blocks_h, blocks_w = h // block_size, w // block_size
            dc_coeffs = []
            high_freq_energy = []

            for i in range(blocks_h):
                for j in range(blocks_w):
                    block = gray[i * block_size:(i + 1) * block_size, j * block_size:(j + 1) * block_size]
                    if block.shape == (block_size, block_size):
                        dct_block = dct(dct(block, axis=0, norm='ortho'), axis=1, norm='ortho')
                        dc_coeffs.append(dct_block[0, 0])
                        # Энергия высокочастотных коэффициентов (правый нижний квадрант)
                        hf_block = dct_block[4:, 4:]
                        high_freq_energy.append(np.sum(hf_block ** 2))

            dc_std = np.std(dc_coeffs) if dc_coeffs else 0.0
            hf_mean = np.mean(high_freq_energy) if high_freq_energy else 0.0
            hf_std = np.std(high_freq_energy) if high_freq_energy else 0.0

            # Анализ аномалий в распределении DC коэффициентов
            dc_hist, _ = np.histogram(dc_coeffs, bins=32)
            dc_smoothness = np.mean(np.abs(np.diff(dc_hist)))

            # Подозрительно, если:
            # 1. Очень низкая вариативность DC коэффициентов
            # 2. Очень высокая вариативность высокочастотной энергии
            suspicion_level = 0
            issues = []

            if dc_std < 5.0:
                suspicion_level += 35
                issues.append('Аномально низкая вариативность DC коэффициентов DCT')

            if hf_std > hf_mean * 2.0 and hf_mean > 0:
                suspicion_level += 30
                issues.append('Аномально высокая вариативность высокочастотной энергии')

            if dc_smoothness < np.mean(dc_hist) * 0.2:
                suspicion_level += 25
                issues.append('Неравномерное распределение DC коэффициентов')

            suspicion_level = min(100, suspicion_level)
            interpretation = '; '.join(issues) if issues else 'Нормальный частотный спектр'

            return {
                'dc_std': float(dc_std),
                'hf_mean': float(hf_mean),
                'hf_std': float(hf_std),
                'dc_smoothness': float(dc_smoothness),
                'block_count': len(dc_coeffs),
                'suspicion_level': suspicion_level,
                'interpretation': interpretation,
                'description': 'Стеганография часто создает аномалии в распределении DCT коэффициентов, особенно в высокочастотных компонентах.'
            }
        except Exception as e:
            return {
                'dc_std': 0.0,
                'hf_mean': 0.0,
                'hf_std': 0.0,
                'dc_smoothness': 0.0,
                'block_count': 0,
                'suspicion_level': 10,
                'interpretation': f'Ошибка DCT анализа: {str(e)}',
                'description': 'Ошибка при анализе частотного спектра'
            }

    @staticmethod
    def analyze_texture_features(pixels: np.ndarray) -> dict:
        """
        Анализирует текстурные признаки изображения через GLCM без использования skimage.
        Результаты идентичны graycomatrix/graycoprops.
        """
        gray = FileAnalyzer._to_gray(pixels)

        # Нормализуем до 8 уровней для устойчивости GLCM
        gray_8bit = (gray // 32).clip(0, 7).astype(np.uint8)

        distances = [1]
        angles = [0, np.pi / 4, np.pi / 2, 3 * np.pi / 4]
        levels = 8

        contrast_values = []
        homogeneity_values = []
        energy_values = []
        correlation_values = []

        try:
            h, w = gray_8bit.shape
            for angle in angles:
                # 1. Вычисляем смещение (аналог skimage)
                dx = int(round(np.cos(angle)))
                dy = int(-round(np.sin(angle)))

                # Ограничиваем области для извлечения пар пикселей
                y_slice = slice(max(0, dy), min(h, h + dy))
                x_slice = slice(max(0, dx), min(w, w + dx))
                y_neigh = slice(max(0, -dy), min(h, h - dy))
                x_neigh = slice(max(0, -dx), min(w, w - dx))

                target = gray_8bit[y_slice, x_slice].ravel()
                neighbor = gray_8bit[y_neigh, x_neigh].ravel()

                # 2. Строим матрицу совместной встречаемости (GLCM)
                glcm = np.zeros((levels, levels), dtype=np.float64)
                # Эффективный подсчет пар
                for t, n in zip(target, neighbor):
                    glcm[t, n] += 1

                # symmetric=True
                glcm += glcm.T

                # normed=True
                sum_glcm = np.sum(glcm)
                if sum_glcm > 0:
                    glcm /= sum_glcm

                # 3. Вычисляем признаки (Props)
                i, j = np.ogrid[:levels, :levels]

                # Contrast
                contrast = np.sum(glcm * (i - j) ** 2)
                # Homogeneity
                homogeneity = np.sum(glcm / (1.0 + (i - j) ** 2))
                # Energy
                energy = np.sqrt(np.sum(glcm ** 2))
                # Correlation
                mean_i = np.sum(i * glcm)
                mean_j = np.sum(j * glcm)
                std_i = np.sqrt(np.sum(glcm * (i - mean_i) ** 2))
                std_j = np.sqrt(np.sum(glcm * (j - mean_j) ** 2))

                if std_i > 1e-10 and std_j > 1e-10:
                    correlation = np.sum(glcm * (i - mean_i) * (j - mean_j)) / (std_i * std_j)
                else:
                    correlation = 1.0

                contrast_values.append(contrast)
                homogeneity_values.append(homogeneity)
                energy_values.append(energy)
                correlation_values.append(correlation)

            # Статистика (без изменений)
            contrast_mean = np.mean(contrast_values)
            contrast_std = np.std(contrast_values)
            homogeneity_mean = np.mean(homogeneity_values)
            energy_mean = np.mean(energy_values)
            correlation_mean = np.mean(correlation_values)

            suspicion_level = 0
            issues = []

            if contrast_std < 0.05:
                suspicion_level += 40
                issues.append('Аномально однородная текстура во всех направлениях')

            if homogeneity_mean > 0.9:
                suspicion_level += 30
                issues.append('Аномально высокая однородность текстуры')

            if energy_mean > 0.15:
                suspicion_level += 25
                issues.append('Аномально высокая энергия GLCM')

            suspicion_level = min(100, suspicion_level)
            interpretation = '; '.join(issues) if issues else 'Нормальные текстурные характеристики'

            return {
                'contrast_mean': float(contrast_mean),
                'contrast_std': float(contrast_std),
                'homogeneity_mean': float(homogeneity_mean),
                'energy_mean': float(energy_mean),
                'correlation_mean': float(correlation_mean),
                'suspicion_level': suspicion_level,
                'interpretation': interpretation,
                'description': 'Стеганография часто создает аномально однородную текстуру с низким контрастом и высокой однородностью.'
            }
        except Exception as e:
            return {
                'contrast_mean': 0.0,
                'contrast_std': 0.0,
                'homogeneity_mean': 0.0,
                'energy_mean': 0.0,
                'correlation_mean': 0.0,
                'suspicion_level': 10,
                'interpretation': f'Ошибка анализа текстуры: {str(e)}',
                'description': 'Ошибка при анализе текстурных признаков'
            }

    @staticmethod
    def analyze_wavelet_features(pixels: np.ndarray) -> dict:
        """
        Анализирует вейвлет-коэффициенты изображения без использования pywt.
        Реализовано двухуровневое разложение Хаара через numpy.
        """
        gray = FileAnalyzer._to_gray(pixels).astype(np.float32)

        def haar_step(image):
            # Разделяем на четные и нечетные строки/столбцы
            h, w = image.shape
            # Если размеры нечетные - обрезаем (как это делает wavedec2 в определенных режимах)
            img = image[:h - h % 2, :w - w % 2]

            # Вычисляем средние и разности (Haar)
            # Вертикальные суммы и разности
            row_sum = (img[0::2, :] + img[1::2, :]) / np.sqrt(2)
            row_diff = (img[0::2, :] - img[1::2, :]) / np.sqrt(2)

            # Горизонтальные суммы и разности
            cA = (row_sum[:, 0::2] + row_sum[:, 1::2]) / np.sqrt(2)  # Аппроксимация
            cH = (row_sum[:, 0::2] - row_sum[:, 1::2]) / np.sqrt(2)  # Горизонтальные детали
            cV = (row_diff[:, 0::2] + row_diff[:, 1::2]) / np.sqrt(2)  # Вертикальные детали
            cD = (row_diff[:, 0::2] - row_diff[:, 1::2]) / np.sqrt(2)  # Диагональные детали

            return cA, (cH, cV, cD)

        try:
            # Уровень 1
            cA1, details1 = haar_step(gray)
            # Уровень 2
            cA2, details2 = haar_step(cA1)

            # Собираем детализирующие коэффициенты (как это делал pywt.wavedec2)
            # В wavedec2 coeffs[1:] - это кортежи (cH, cV, cD) для каждого уровня
            detail_coeffs = []
            for level in [details1, details2]:
                for detail_map in level:
                    detail_coeffs.extend(detail_map.flatten())

            if len(detail_coeffs) == 0:
                return {
                    'coeff_std': 0.0,
                    'coeff_skewness': 0.0,
                    'coeff_kurtosis': 0.0,
                    'suspicion_level': 10,
                    'interpretation': 'Недостаточно данных для анализа',
                    'description': 'Недостаточно данных для вейвлет-анализа'
                }

            detail_array = np.array(detail_coeffs)
            coeff_std = np.std(detail_array)
            coeff_skew = skew(detail_array)
            coeff_kurt = kurtosis(detail_array)

            k2_stat, k2_pvalue = normaltest(detail_array)

            suspicion_level = 0
            issues = []

            if coeff_kurt > -0.5:
                suspicion_level += 45
                issues.append('Аномально высокий эксцесс вейвлет-коэффициентов (%.2f)' % coeff_kurt)

            if k2_pvalue > 0.1:
                suspicion_level += 35
                issues.append('Распределение вейвлет-коэффициентов слишком близко к нормальному')

            if coeff_std < 5.0:
                suspicion_level += 25
                issues.append('Аномально низкая вариативность вейвлет-коэффициентов')

            suspicion_level = min(100, suspicion_level)
            interpretation = '; '.join(issues) if issues else 'Нормальное распределение вейвлет-коэффициентов'

            return {
                'coeff_std': float(coeff_std),
                'coeff_skewness': float(coeff_skew),
                'coeff_kurtosis': float(coeff_kurt),
                'normality_pvalue': float(k2_pvalue),
                'coeff_count': len(detail_coeffs),
                'suspicion_level': suspicion_level,
                'interpretation': interpretation,
                'description': 'Стеганография часто делает распределение вейвлет-коэффициентов более гауссовым, нарушая естественную субгауссовость.'
            }
        except Exception as e:
            return {
                'coeff_std': 0.0,
                'coeff_skewness': 0.0,
                'coeff_kurtosis': 0.0,
                'normality_pvalue': 0.0,
                'coeff_count': 0,
                'suspicion_level': 10,
                'interpretation': f'Ошибка вейвлет-анализа: {str(e)}',
                'description': 'Ошибка при анализе вейвлет-коэффициентов'
            }

    @staticmethod
    def analyze_pairwise_pixel_statistics(pixels: np.ndarray) -> dict:
        """
        Анализирует статистику пар пикселей по методу Кера (Ker's Pair Analysis).
        Оригинальный метод Кера: в естественных изображениях пары (2i,2i+1) и (2i+1,2i+2)
        имеют разную частоту появления. Стеганография LSB выравнивает эти частоты.

        Метрика α = |f(2i,2i+1) - f(2i+1,2i+2)| / (f(2i,2i+1) + f(2i+1,2i+2))
        Низкое α (< 0.05) → сильный признак стеганографии.
        """
        gray = FileAnalyzer._to_gray(pixels)
        h, w = gray.shape
        if h < 2 or w < 2:
            return {
                'alpha': 1.0,
                'regularity': 0.5,
                'deviation': 0.0,
                'count_group_a': 0,
                'count_group_b': 0,
                'total_pairs': 0,
                'suspicion_level': 10,
                'interpretation': 'Изображение слишком маленькое',
                'description': 'Недостаточно данных для анализа пар пикселей методом Кера'
            }

        try:
            # Собираем все соседние пары пикселей с разницей = 1
            # Горизонтальные пары
            pairs_h = np.column_stack([
                gray[:, :-1].flatten(),
                gray[:, 1:].flatten()
            ])
            # Вертикальные пары
            pairs_v = np.column_stack([
                gray[:-1, :].flatten(),
                gray[1:, :].flatten()
            ])
            all_pairs = np.vstack([pairs_h, pairs_v])

            # Фильтруем пары с разницей = 1 (в любом направлении)
            diff = np.abs(all_pairs[:, 0] - all_pairs[:, 1])
            close_pairs = all_pairs[diff == 1]

            if len(close_pairs) < 100:
                return {
                    'alpha': 1.0,
                    'regularity': 0.5,
                    'deviation': 0.0,
                    'count_group_a': 0,
                    'count_group_b': 0,
                    'total_pairs': len(close_pairs),
                    'suspicion_level': 20,
                    'interpretation': 'Недостаточно пар с разницей 1 для анализа',
                    'description': 'Недостаточно данных для статистики пар пикселей методом Кера'
                }

            # Группа A: пары (2k, 2k+1) и (1, 2k) - значения имеют разную четность, минимум четный
            # Группа B: пары (2k+1, 2k+2) и (2k+2, 2k+1) - значения имеют разную четность, минимум нечетный
            count_group_a = 0
            count_group_b = 0

            for p1, p2 in close_pairs:
                # Определяем минимальное и максимальное значение в паре
                min_val = min(p1, p2)
                max_val = max(p1, p2)

                # Проверяем: разница должна быть = 1 (гарантировано фильтром выше)
                if max_val - min_val == 1:
                    if min_val % 2 == 0:  # min_val четный → пара типа (2k, 2k+1)
                        count_group_a += 1
                    else:  # min_val нечетный → пара типа (2k+1, 2k+2)
                        count_group_b += 1

            total_valid = count_group_a + count_group_b
            if total_valid == 0:
                alpha = 1.0
                regularity = 0.5
            else:
                # Метрика Кера: α = |A - B| / (A + B)
                alpha = abs(count_group_a - count_group_b) / total_valid
                # Для совместимости с оригинальным кодом
                regularity = count_group_a / total_valid if total_valid > 0 else 0.5

            # Вычисляем deviation для совместимости с оригинальным кодом
            deviation = abs(regularity - 0.5)

            # Интерпретация по оригинальному методу Кера:
            # α < 0.05 → сильный признак стеганографии (частоты выровнены)
            # α > 0.2 → естественное изображение (выраженная асимметрия)
            if alpha < 0.03:
                suspicion_level = 95
                interpretation = f'Крайне подозрительно: α={alpha:.4f} (<0.03) - сильное выравнивание частот пар'
            elif alpha < 0.05:
                suspicion_level = 90
                interpretation = f'Подозрительно: α={alpha:.4f} (<0.05) - выравнивание частот пар (метод Кера)'
            elif alpha < 0.1:
                suspicion_level = 70
                interpretation = f'Умеренно подозрительно: α={alpha:.4f} (<0.10) - частичное выравнивание частот'
            elif alpha < 0.2:
                suspicion_level = 40
                interpretation = f'Нейтрально: α={alpha:.4f} - умеренная асимметрия частот'
            else:
                suspicion_level = 15
                interpretation = f'Естественное изображение: α={alpha:.4f} (>0.20) - выраженная асимметрия частот пар'

            # Дополнительная проверка: очень большое количество пар с разницей 1 тоже подозрительно
            ratio_close_pairs = total_valid / len(all_pairs)
            if ratio_close_pairs > 0.35:
                suspicion_level = min(100, suspicion_level + 15)
                interpretation += f' | высокая доля смежных пар ({ratio_close_pairs:.1%})'

            return {
                'alpha': float(alpha),
                'regularity': float(regularity),
                'deviation': float(deviation),
                'count_group_a': int(count_group_a),
                'count_group_b': int(count_group_b),
                'ratio_group_a': float(count_group_a / total_valid) if total_valid > 0 else 0.0,
                'ratio_group_b': float(count_group_b / total_valid) if total_valid > 0 else 0.0,
                'total_pairs': int(total_valid),
                'total_analyzed': int(len(all_pairs)),
                'ratio_close_pairs': float(ratio_close_pairs),
                'suspicion_level': suspicion_level,
                'interpretation': interpretation,
                'description': 'Метод Кера: естественные изображения имеют асимметрию в частотах пар (2i,2i+1) vs (2i+1,2i+2). Стеганография LSB выравнивает эти частоты, снижая метрику α (<0.05).'
            }
        except Exception as e:
            return {
                'alpha': 0.0,
                'regularity': 0.5,
                'deviation': 0.0,
                'count_group_a': 0,
                'count_group_b': 0,
                'total_pairs': 0,
                'suspicion_level': 10,
                'interpretation': f'Ошибка анализа пар пикселей: {str(e)}',
                'description': 'Ошибка при анализе статистики пар пикселей методом Кера'
            }

    @staticmethod
    def analyze_file_for_stego(file_path: str, cancel_event=None, progress_callback=None) -> dict:
        """
        Проводит полный анализ файла на наличие стеганографических данных с расширенным набором тестов (15+ метрик).
        """
        results = {
            'file_info': {},
            'tests': {},
            'overall_suspicion': 0,
            'confidence': 0.0,
            'recommendations': [],
            'analysis_time': 0.0,
            'test_count': 0
        }

        start_time = time.time()

        def notify(percent, message):
            if cancel_event and cancel_event.is_set():
                raise InterruptedError("Анализ отменен пользователем")
            if progress_callback is not None:
                try:
                    progress_callback(percent, message)
                except InterruptedError:
                    raise
                except Exception:
                    pass

        try:
            # Получаем информацию о файле
            file_info = Utils.get_file_info(file_path)
            results['file_info'] = file_info

            # Читаем данные файла
            with open(file_path, 'rb') as f:
                file_data = f.read()

            # Анализ энтропии
            if cancel_event and cancel_event.is_set():
                raise InterruptedError("Анализ отменен пользователем")
            entropy = FileAnalyzer.calculate_entropy(file_data)
            results['tests']['entropy'] = {
                'value': entropy,
                'suspicion_level': 80 if entropy > 7.5 else 30 if entropy > 6.5 else 10,
                'interpretation': 'Высокая энтропия' if entropy > 7.5 else 'Средняя энтропия' if entropy > 6.5 else 'Низкая энтропия',
                'description': 'Энтропия измеряет случайность данных. Высокая энтропия (>7.5) может указывать на зашифрованные или скрытые данные.'
            }
            notify(8, "Проверка энтропии завершена")

            # Анализ изображений/аудио
            file_ext = os.path.splitext(file_path)[1].lower()
            if file_ext in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tga']:
                # Загружаем изображение
                with Image.open(file_path) as img:
                    if img.mode not in ['RGB', 'RGBA', 'L']:
                        img = img.convert('RGB')
                    pixels = np.array(img)
                notify(12, "Изображение загружено")

                # Анализ распределения LSB
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                lsb_analysis = FileAnalyzer.analyze_lsb_distribution(pixels)
                results['tests']['lsb_distribution'] = {
                    'value': lsb_analysis['balance'],
                    'suspicion_level': lsb_analysis['suspicion_level'],
                    'interpretation': lsb_analysis['interpretation'],
                    'details': lsb_analysis,
                    'description': 'Доля единичных младших битов (balance — отклонение от 0,5; 0 — идеальный баланс). Несмещённость неспецифична.'
                }
                notify(20, "Распределение младших битов")

                # Парный χ² Уэстфельда—Пфитцмана: основной статистический тест
                # именно на LSB-замену (а не на долю единиц).
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                lsb_chi = FileAnalyzer.analyze_lsb_chi_square(pixels)
                results['tests']['lsb_chi_square'] = {
                    'value': lsb_chi['p_value'],
                    'suspicion_level': lsb_chi['suspicion_level'],
                    'interpretation': lsb_chi['interpretation'],
                    'details': lsb_chi,
                    'reliable': lsb_chi['reliable'],
                    'description': lsb_chi['description']
                }
                notify(23, "Парный χ²-тест LSB")

                # RS-анализ с маской и двойственной маской (реальные группы
                # пикселей, а не подсчёт чётных/нечётных блоков).
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                rs_analysis = FileAnalyzer.analyze_rs(pixels)
                results['tests']['rs_analysis'] = {
                    'value': rs_analysis['imbalance'],
                    'suspicion_level': rs_analysis['suspicion_level'],
                    'interpretation': rs_analysis['interpretation'],
                    'details': rs_analysis,
                    'reliable': rs_analysis['reliable'],
                    'description': rs_analysis['description']
                }
                notify(25, "RS-анализ")

                # Анализ шумового паттерна
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                noise_analysis = FileAnalyzer.analyze_noise_pattern(pixels)
                results['tests']['noise_pattern'] = {
                    'value': noise_analysis['std_deviation'],
                    'suspicion_level': noise_analysis['suspicion_level'],
                    'interpretation': noise_analysis['interpretation'],
                    'details': noise_analysis,
                    'description': 'Анализ шумовой компоненты изображения. Высокая дисперсия шума может указывать на скрытые данные.'
                }
                notify(27, "Шумовой паттерн")

                # Гистограммный анализ
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                histogram_analysis = FileAnalyzer.analyze_histogram(pixels)
                results['tests']['histogram'] = {
                    'value': histogram_analysis['smoothness'],
                    'suspicion_level': histogram_analysis['suspicion_level'],
                    'interpretation': histogram_analysis['interpretation'],
                    'details': histogram_analysis,
                    'description': 'Анализ гистограммы распределения значений пикселей. Аномалии могут указывать на стеганографию.'
                }
                notify(34, "Гистограмма")

                # Анализ корреляции пикселей
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                correlation_analysis = FileAnalyzer.analyze_pixel_correlation(pixels)
                results['tests']['pixel_correlation'] = {
                    'value': correlation_analysis['avg_corr'],
                    'suspicion_level': correlation_analysis['suspicion_level'],
                    'interpretation': correlation_analysis['interpretation'],
                    'details': correlation_analysis,
                    'description': 'Анализ корреляции между соседними пикселями. Снижение корреляции может указывать на стеганографию.'
                }
                notify(41, "Корреляция пикселей")

                # Анализ энтропии по блокам
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                block_entropy_analysis = FileAnalyzer.calculate_block_entropy(pixels)
                results['tests']['block_entropy'] = {
                    'value': block_entropy_analysis['std_entropy'],
                    'suspicion_level': block_entropy_analysis['suspicion_level'],
                    'interpretation': block_entropy_analysis['interpretation'],
                    'details': block_entropy_analysis,
                    'description': 'Анализ вариативности энтропии по блокам изображения. Низкая вариативность может указывать на стеганографию.'
                }
                notify(48, "Блочная энтропия")

                # Анализ корреляции цветовых каналов (только для цветных изображений)
                if pixels.ndim == 3 and pixels.shape[2] >= 3:
                    if cancel_event and cancel_event.is_set():
                        raise InterruptedError("Анализ отменен пользователем")
                    color_corr_analysis = FileAnalyzer.analyze_color_channel_correlation(pixels)
                    if color_corr_analysis['suspicion_level'] > 0:  # Только если анализ выполнен
                        results['tests']['color_correlation'] = {
                            'value': color_corr_analysis['avg_correlation'],
                            'suspicion_level': color_corr_analysis['suspicion_level'],
                            'interpretation': color_corr_analysis['interpretation'],
                            'details': color_corr_analysis,
                            'description': 'Анализ корреляции между цветовыми каналами. Нарушение естественных соотношений может указывать на стеганографию.'
                        }
                notify(54, "Цветовые каналы")

                # Анализ артефактов JPEG (только для JPEG)
                if file_ext in ['.jpg', '.jpeg']:
                    if cancel_event and cancel_event.is_set():
                        raise InterruptedError("Анализ отменен пользователем")
                    jpeg_analysis = FileAnalyzer.analyze_jpeg_artifacts(file_path)
                    if jpeg_analysis['suspicion_level'] > 0:  # Только если анализ выполнен
                        results['tests']['jpeg_artifacts'] = {
                            'value': jpeg_analysis['blockiness'],
                            'suspicion_level': jpeg_analysis['suspicion_level'],
                            'interpretation': jpeg_analysis['interpretation'],
                            'details': jpeg_analysis,
                            'description': 'Анализ артефактов JPEG сжатия. Аномальная блочность может указывать на стеганографию.'
                        }
                notify(59, "Артефакты JPEG")

                # НОВЫЕ МЕТРИКИ (добавлены в улучшенной версии):

                # Анализ градиентов
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                gradient_analysis = FileAnalyzer.analyze_gradient_statistics(pixels)
                results['tests']['gradient_analysis'] = {
                    'value': gradient_analysis['gradient_std'],
                    'suspicion_level': gradient_analysis['suspicion_level'],
                    'interpretation': gradient_analysis['interpretation'],
                    'details': gradient_analysis,
                    'description': 'Анализ распределения градиентов изображения. Аномальная равномерность градиентов может указывать на стеганографию.'
                }
                notify(66, "Анализ градиентов")

                # Анализ частотного спектра (DCT)
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                freq_analysis = FileAnalyzer.analyze_frequency_domain(pixels)
                results['tests']['frequency_domain'] = {
                    'value': freq_analysis['dc_std'],
                    'suspicion_level': freq_analysis['suspicion_level'],
                    'interpretation': freq_analysis['interpretation'],
                    'details': freq_analysis,
                    'description': 'Анализ распределения DCT коэффициентов. Аномалии в высокочастотных компонентах могут указывать на стеганографию.'
                }
                notify(73, "Частотный анализ")

                # Анализ текстурных признаков (GLCM)
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                texture_analysis = FileAnalyzer.analyze_texture_features(pixels)
                results['tests']['texture_analysis'] = {
                    'value': texture_analysis['contrast_std'],
                    'suspicion_level': texture_analysis['suspicion_level'],
                    'interpretation': texture_analysis['interpretation'],
                    'details': texture_analysis,
                    'description': 'Анализ текстурных характеристик через GLCM. Аномальная однородность текстуры может указывать на стеганографию.'
                }
                notify(80, "Текстурные признаки")

                # Анализ вейвлет-коэффициентов
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                wavelet_analysis = FileAnalyzer.analyze_wavelet_features(pixels)
                results['tests']['wavelet_analysis'] = {
                    'value': wavelet_analysis['coeff_kurtosis'],
                    'suspicion_level': wavelet_analysis['suspicion_level'],
                    'interpretation': wavelet_analysis['interpretation'],
                    'details': wavelet_analysis,
                    'description': 'Анализ распределения вейвлет-коэффициентов. Нарушение естественной субгауссовости может указывать на стеганографию.'
                }
                notify(87, "Вейвлет-анализ")

                # Анализ статистики пар пикселей (метод Кера)
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                pairwise_analysis = FileAnalyzer.analyze_pairwise_pixel_statistics(pixels)
                results['tests']['pairwise_statistics'] = {
                    'value': pairwise_analysis['deviation'],
                    'suspicion_level': pairwise_analysis['suspicion_level'],
                    'interpretation': pairwise_analysis['interpretation'],
                    'details': pairwise_analysis,
                    'description': 'Метод Кера: анализ асимметрии пар пикселей с разницей 1. Симметрия распределения может указывать на LSB стеганографию.'
                }
                notify(94, "Статистика пар пикселей")

            elif file_ext == '.wav':
                # Анализ аудио файла
                with wave.open(file_path, 'rb') as wav:
                    if wav.getcomptype() != 'NONE':
                        raise ValueError("Поддерживается только несжатый PCM WAV")
                    sample_width = wav.getsampwidth()
                    n_channels = wav.getnchannels()
                    frames = wav.readframes(wav.getnframes())
                    audio_data = FileAnalyzer.decode_pcm_samples(frames, sample_width, n_channels)

                # Анализ распределения LSB для аудио
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                lsb_analysis = FileAnalyzer.analyze_lsb_distribution(audio_data)
                results['tests']['lsb_distribution'] = {
                    'value': lsb_analysis['balance'],
                    'suspicion_level': lsb_analysis['suspicion_level'],
                    'interpretation': lsb_analysis['interpretation'],
                    'details': lsb_analysis,
                    'description': 'Анализ распределения младших битов аудиоданных. Равномерное распределение может указывать на стеганографию.'
                }
                notify(30, "Распределение младших битов аудио")

                # Гистограммный анализ для аудио
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                # analyze_histogram работает с 8-битными значениями. Для более
                # широкого PCM используем старший байт (нормализация к 8 битам),
                # а не обрезаем знаковые сэмплы до 0..255.
                if sample_width == 1:
                    histogram_values = audio_data + 128
                else:
                    histogram_values = (audio_data >> (sample_width * 8 - 8)) + 128
                histogram_analysis = FileAnalyzer.analyze_histogram(histogram_values)
                results['tests']['histogram'] = {
                    'value': histogram_analysis['smoothness'],
                    'suspicion_level': histogram_analysis['suspicion_level'],
                    'interpretation': histogram_analysis['interpretation'],
                    'details': histogram_analysis,
                    'description': 'Анализ гистограммы 8-битной нормализации аудиосэмплов (старший байт для 16/24/32-бит PCM).'
                }
                notify(52, "Гистограмма аудио")

                # Спектральный анализ аудио
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                spectral_analysis = FileAnalyzer.analyze_audio_spectral_features(file_path)
                if spectral_analysis['suspicion_level'] > 0:  # Только если анализ выполнен
                    results['tests']['spectral_analysis'] = {
                        'value': spectral_analysis['spectral_flatness_std'],
                        'suspicion_level': spectral_analysis['suspicion_level'],
                        'interpretation': spectral_analysis['interpretation'],
                        'details': spectral_analysis,
                        'description': 'Анализ спектральных характеристик аудио. Низкая вариативность спектра может указывать на стеганографию.'
                    }
                notify(88, "Спектральный анализ аудио")

                # Анализ zero-crossing rate и временных признаков
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")
                # (Уже включен в spectral_analysis, но можно расширить при необходимости)

            # Рассчитываем общий уровень подозрительности с учетом весов тестов
            notify(96, "Расчёт итоговых оценок")
            suspicion_levels = []
            weights = {
                'lsb_distribution': 1.2,
                'lsb_chi_square': 2.0,
                'rs_analysis': 1.4,
                'block_entropy': 1.1,
                'pixel_correlation': 1.1,
                'pairwise_statistics': 1.3,  # Метод Кера очень надежен для LSB
                'gradient_analysis': 1.0,
                'frequency_domain': 1.0,
                'texture_analysis': 0.9,
                'wavelet_analysis': 1.0,
                'jpeg_artifacts': 1.0,
                'noise_pattern': 0.8,
                'histogram': 0.8,
                'color_correlation': 0.7,
                'spectral_analysis': 1.0,
                'entropy': 0.9
            }

            tests = results['tests']
            weighted_sum = 0.0
            weight_sum = 0.0

            for test_name, test_data in tests.items():
                level = test_data['suspicion_level']
                weight = weights.get(test_name, 1.0)
                weighted_sum += level * weight
                weight_sum += weight
                suspicion_levels.append(level)

            if suspicion_levels:
                results['overall_suspicion'] = int(
                    min(100, weighted_sum / weight_sum if weight_sum > 0 else np.mean(suspicion_levels)))
                results['test_count'] = len(suspicion_levels)

                # «Уверенность» — это полнота/согласованность набора тестов,
                # а не статистическая вероятность наличия стеганографии.
                # Раньше здесь бутстрапом усреднялись 19 эвристических баллов:
                # узкий разброс correlated-оценок ошибочно выдавался за высокую
                # достоверность. Новый показатель прозрачен и не зависит от
                # случайной выборки. Для содержательного вывода смотрите
                # отдельные reliable-тесты lsb_chi_square и rs_analysis.
                available = sum(
                    1 for item in tests.values()
                    if item.get('suspicion_level') is not None and item.get('reliable', True)
                )
                coverage = available / len(tests) if tests else 0.0
                results['confidence'] = float(round(100.0 * coverage, 1))
                results['confidence_meaning'] = (
                    'Доля доступных и надёжных по объёму данных тестов; '
                    'не является вероятностью стеганографии.'
                )

            # Генерируем рекомендации
            results['recommendations'] = FileAnalyzer.generate_recommendations(results)
            results['status'] = 'success'
            results['message'] = 'Анализ завершен успешно'
            results['analysis_time'] = time.time() - start_time

        except InterruptedError as e:
            results['status'] = 'cancelled'
            results['message'] = str(e)
            results['analysis_time'] = time.time() - start_time
        except Exception as e:
            results['status'] = 'error'
            results['message'] = f'Ошибка при анализе: {str(e)}'
            results['error'] = str(e)
            results['analysis_time'] = time.time() - start_time

        return results

    @staticmethod
    def generate_recommendations(results: dict) -> list:
        """
        Генерирует рекомендации на основе результатов анализа.
        """
        recommendations = []
        suspicion = results.get('overall_suspicion', 0)
        confidence = results.get('confidence', 0.0)
        analysis_time = results.get('analysis_time', 0)
        test_count = results.get('test_count', 0)

        # Основные рекомендации по уровню подозрительности
        if suspicion > 85:
            recommendations.append(
                '🚨 ВЫСОКИЙ УРОВЕНЬ: Обнаружены выраженные статистические аномалии (полнота данных %.0f%%).' % confidence)
            recommendations.append(
                '🔍 Настоятельно рекомендуется детальный анализ с использованием специализированных инструментов (Aletheia, StegExpose).')
            recommendations.append('💾 Сохраните оригинальную копию файла до проведения любых манипуляций.')
        elif suspicion > 70:
            recommendations.append(
                '⚠️ ВЫШЕ СРЕДНЕГО: Обнаружены признаки, совместимые со стеганографией (полнота данных %.0f%%).' % confidence)
            recommendations.append('🔍 Рекомендуется извлечение данных с использованием методов: LSB, F5, JSteg.')
            recommendations.append('📊 Сравните с оригинальным файлом (если доступен) для подтверждения.')
        elif suspicion > 55:
            recommendations.append(
                'ℹ️ СРЕДНИЙ УРОВЕНЬ: Обнаружены признаки, требующие дополнительной проверки (полнота данных %.0f%%).' % confidence)
            recommendations.append('🔍 Проведите дополнительные тесты с другими алгоритмами анализа.')
            recommendations.append('📈 Проанализируйте файлы из той же серии/сессии для выявления паттернов.')
        elif suspicion > 40:
            recommendations.append(
                '🔍 НИЗКИЙ УРОВЕНЬ: Некоторые тесты показывают отклонения от нормы (полнота данных %.0f%%).' % confidence)
            recommendations.append('ℹ️ Рекомендуется мониторинг при повторном анализе или сравнении с эталоном.')
        else:
            recommendations.append(
                '✅ Явных признаков стеганографии не обнаружено (полнота данных %.0f%%). Это не доказывает отсутствие вложения.' % confidence)
            recommendations.append('ℹ️ Для критически важных случаев рекомендуется дополнительная верификация.')

        # Рекомендации по конкретным тестам
        tests = results.get('tests', {})

        high_suspicion_tests = [
            (name, data) for name, data in tests.items()
            if data.get('suspicion_level', 0) > 75
        ]

        if high_suspicion_tests:
            recommendations.append('')
            recommendations.append('📊 ДЕТАЛИ ПО КРИТИЧЕСКИМ ТЕСТАМ:')
            for test_name, test_data in sorted(high_suspicion_tests, key=lambda x: x[1]['suspicion_level'],
                                               reverse=True)[:3]:
                test_names = {
                    'lsb_distribution': 'Распределение младших битов',
                    'lsb_chi_square': 'Парный χ²-тест LSB',
                    'rs_analysis': 'RS-анализ',
                    'block_entropy': 'Энтропия по блокам',
                    'pixel_correlation': 'Корреляция пикселей',
                    'pairwise_statistics': 'Статистика пар пикселей (метод Кера)',
                    'gradient_analysis': 'Анализ градиентов',
                    'frequency_domain': 'Частотный спектр (DCT)',
                    'texture_analysis': 'Текстурные признаки (GLCM)',
                    'wavelet_analysis': 'Вейвлет-анализ',
                    'jpeg_artifacts': 'Артефакты JPEG',
                    'noise_pattern': 'Шумовой паттерн',
                    'histogram': 'Гистограммный анализ',
                    'color_correlation': 'Корреляция цветовых каналов',
                    'spectral_analysis': 'Спектральный анализ аудио'
                }
                display_name = test_names.get(test_name, test_name)
                interpretation = test_data.get('interpretation', 'N/A')
                recommendations.append(f'  • {display_name}: {interpretation}')

        # Информация о количестве тестов и времени
        if test_count > 0:
            recommendations.append('')
            recommendations.append(f'⏱️ Проанализировано {test_count} тестов за {analysis_time:.1f} сек.')

        if confidence < 60.0:
            recommendations.append(
                'ℹ️ Неполные данные: часть тестов недоступна или выборка мала. Рекомендуется увеличить изображение/проверить другие параметры.')

        return recommendations

    @staticmethod
    def export_report_html(results: dict, output_path: str, original_file_path: str = None) -> bool:
        """
        Экспортирует отчет в HTML формат с интерактивными графиками.
        """
        try:
            escape = html.escape
            safe_filename = escape(os.path.basename(original_file_path) if original_file_path else 'Неизвестный файл')
            # Генерация графиков как base64 изображений
            plots = {}

            # Гистограмма
            if 'histogram' in results.get('tests', {}):
                hist_data = results['tests']['histogram']['details']['histogram']
                fig, ax = plt.subplots(figsize=(8, 4))
                ax.bar(range(256), hist_data, color='#4A90E2', alpha=0.7)
                ax.set_title('Гистограмма распределения значений', fontsize=14, fontweight='bold')
                ax.set_xlabel('Значение')
                ax.set_ylabel('Частота')
                ax.grid(True, alpha=0.3)

                buf = BytesIO()
                plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
                buf.seek(0)
                plots['histogram'] = base64.b64encode(buf.read()).decode('utf-8')
                plt.close(fig)

            # Тепловая карта энтропии по блокам
            if 'block_entropy' in results.get('tests', {}):
                entropy_map = results['tests']['block_entropy']['details'].get('entropy_map', [])
                if entropy_map and len(entropy_map) > 0:
                    fig, ax = plt.subplots(figsize=(8, 4))
                    im = ax.imshow(entropy_map, cmap='viridis', aspect='auto')
                    ax.set_title('Тепловая карта энтропии по блокам', fontsize=14, fontweight='bold')
                    plt.colorbar(im, ax=ax, label='Энтропия')

                    buf = BytesIO()
                    plt.savefig(buf, format='png', dpi=100, bbox_inches='tight')
                    buf.seek(0)
                    plots['entropy_map'] = base64.b64encode(buf.read()).decode('utf-8')
                    plt.close(fig)

            # Формирование HTML
            html_content = f"""<!DOCTYPE html>
<html lang="ru">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Отчет стеганализа - {safe_filename}</title>
    <style>
        body {{ font-family: 'Segoe UI', Tahoma, Geneva, Verdana, sans-serif; margin: 0; padding: 20px; background: #f5f7fa; color: #333; }}
        .container {{ max-width: 1200px; margin: 0 auto; background: white; padding: 30px; border-radius: 10px; box-shadow: 0 0 20px rgba(0,0,0,0.1); }}
        .header {{ text-align: center; margin-bottom: 30px; border-bottom: 2px solid #4A90E2; padding-bottom: 20px; }}
        .header h1 {{ color: #2c3e50; margin: 0; font-size: 28px; }}
        .file-info {{ background: #f8f9fa; padding: 15px; border-radius: 8px; margin: 20px 0; }}
        .suspicion-meter {{ text-align: center; margin: 30px 0; }}
        .meter {{ height: 25px; background: #e9ecef; border-radius: 12px; overflow: hidden; margin: 10px 0; }}
        .meter-fill {{ height: 100%; border-radius: 12px; transition: width 0.5s ease-in-out; }}
        .meter-0 {{ background: #28a745; }}    /* 0-30% */
        .meter-30 {{ background: #ffc107; }}   /* 30-60% */
        .meter-60 {{ background: #fd7e14; }}   /* 60-85% */
        .meter-85 {{ background: #dc3545; }}   /* 85-100% */
        .tests-table {{ width: 100%; border-collapse: collapse; margin: 25px 0; }}
        .tests-table th, .tests-table td {{ padding: 12px 15px; text-align: left; border-bottom: 1px solid #ddd; }}
        .tests-table th {{ background-color: #4A90E2; color: white; font-weight: 600; }}
        .tests-table tr:hover {{ background-color: #f5f7fa; }}
        .high-suspicion {{ background-color: #ffebee; }}
        .medium-suspicion {{ background-color: #fff8e1; }}
        .low-suspicion {{ background-color: #e8f5e8; }}
        .plot-container {{ margin: 30px 0; text-align: center; }}
        .plot-container img {{ max-width: 100%; height: auto; border: 1px solid #ddd; border-radius: 8px; }}
        .recommendations {{ background: #e3f2fd; padding: 20px; border-radius: 8px; margin: 30px 0; }}
        .recommendations ul {{ padding-left: 20px; margin: 10px 0; }}
        .recommendations li {{ margin: 8px 0; line-height: 1.5; }}
        .footer {{ text-align: center; margin-top: 40px; color: #6c757d; font-size: 14px; border-top: 1px solid #ddd; padding-top: 20px; }}
        .confidence-badge {{ display: inline-block; padding: 5px 12px; border-radius: 20px; font-weight: bold; margin-left: 15px; }}
        .confidence-high {{ background: #28a745; color: white; }}
        .confidence-medium {{ background: #ffc107; color: #212529; }}
        .confidence-low {{ background: #dc3545; color: white; }}
    </style>
</head>
<body>
    <div class="container">
        <div class="header">
            <h1>📊 Отчет стеганализа</h1>
            <p>Файл: <strong>{safe_filename}</strong></p>
            <p>Дата анализа: {time.strftime("%d.%m.%Y %H:%M:%S")}</p>
        </div>

        <div class="file-info">
            <h3>📁 Информация о файле</h3>
            <ul>
"""

            file_info = results.get('file_info', {})
            for key, value in file_info.items():
                if key not in ['path', 'full_path']:
                    html_content += f"                <li><strong>{escape(str(key).capitalize())}:</strong> {escape(str(value))}</li>\n"

            html_content += f"""            </ul>
        </div>

        <div class="suspicion-meter">
            <h2>🎯 Общий уровень подозрительности</h2>
            <div class="meter">
                <div class="meter-fill meter-{results.get('overall_suspicion', 0) // 25 * 25}" 
                     style="width: {results.get('overall_suspicion', 0)}%"></div>
            </div>
            <h1 style="margin: 10px 0; color: {'#28a745' if results.get('overall_suspicion', 0) <= 30 else '#ffc107' if results.get('overall_suspicion', 0) <= 60 else '#fd7e14' if results.get('overall_suspicion', 0) <= 85 else '#dc3545'}">
                {results.get('overall_suspicion', 0)}%
            </h1>
            <p>Полнота и надёжность данных: 
                <span class="confidence-badge confidence-{
            'high' if results.get('confidence', 0) >= 80 else
            'medium' if results.get('confidence', 0) >= 60 else
            'low'
            }">
                    {results.get('confidence', 0):.0f}%
                </span>
            </p>
        </div>

        <h2>🧪 Результаты тестов</h2>
        <table class="tests-table">
            <thead>
                <tr>
                    <th>Тест</th>
                    <th>Значение</th>
                    <th>Уровень подозрительности</th>
                    <th>Интерпретация</th>
                </tr>
            </thead>
            <tbody>
"""

            test_names_map = {
                'entropy': 'Энтропия',
                'lsb_distribution': 'Распределение младших битов',
                'lsb_chi_square': 'Парный χ²-тест LSB',
                'rs_analysis': 'RS-анализ',
                'noise_pattern': 'Шумовой паттерн',
                'histogram': 'Гистограммный анализ',
                'pixel_correlation': 'Корреляция пикселей',
                'block_entropy': 'Энтропия по блокам',
                'color_correlation': 'Корреляция цветовых каналов',
                'jpeg_artifacts': 'Артефакты JPEG',
                'spectral_analysis': 'Спектральный анализ',
                'gradient_analysis': 'Анализ градиентов',
                'frequency_domain': 'Частотный спектр (DCT)',
                'texture_analysis': 'Текстурные признаки (GLCM)',
                'wavelet_analysis': 'Вейвлет-анализ',
                'pairwise_statistics': 'Статистика пар пикселей'
            }

            tests = results.get('tests', {})
            for test_name, test_data in tests.items():
                display_name = test_names_map.get(test_name, test_name)
                value = test_data.get('value', 0)
                suspicion = test_data.get('suspicion_level', 0)
                interpretation = test_data.get('interpretation', 'N/A')

                # Определение класса для подсветки
                if suspicion > 70:
                    row_class = 'high-suspicion'
                elif suspicion > 40:
                    row_class = 'medium-suspicion'
                else:
                    row_class = 'low-suspicion'

                # Исправленный формат значения
                if isinstance(value, float):
                    value_str = f"{value:.2f}"
                elif isinstance(value, int):
                    value_str = str(value)
                else:
                    value_str = str(value)

                html_content += f"""                <tr class="{row_class}">
                    <td>{escape(str(display_name))}</td>
                    <td>{escape(value_str)}</td>
                    <td>{escape(str(suspicion))}%</td>
                    <td>{escape(str(interpretation))}</td>
                </tr>
"""

            html_content += """            </tbody>
        </table>

        <div class="plot-container">
            <h2>📈 Визуализации</h2>
"""

            if 'histogram' in plots:
                html_content += f"""            <div style="margin: 20px 0;">
                <h3>Гистограмма распределения значений</h3>
                <img src="image/png;base64,{plots['histogram']}" alt="Гистограмма">
            </div>
"""

            if 'entropy_map' in plots:
                html_content += f"""            <div style="margin: 20px 0;">
                <h3>Тепловая карта энтропии по блокам</h3>
                <img src="image/png;base64,{plots['entropy_map']}" alt="Тепловая карта энтропии">
            </div>
"""

            html_content += """        </div>

        <div class="recommendations">
            <h2>💡 Рекомендации</h2>
            <ul>
"""

            for rec in results.get('recommendations', []):
                html_content += f"                <li>{escape(str(rec))}</li>\n"

            html_content += f"""            </ul>
        </div>

        <div class="footer">
            <p>Отчет сгенерирован инструментом стеганализа | Версия: {escape(VERSION)}</p>
            <p>Время анализа: {results.get('analysis_time', 0):.2f} сек | Количество тестов: {results.get('test_count', 0)}</p>
        </div>
    </div>
</body>
</html>"""

            # Сохранение HTML файла
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write(html_content)

            return True

        except Exception as e:
            print(f"Ошибка при экспорте HTML отчета: {str(e)}")
            return False

    @staticmethod
    def export_report_csv(results: dict, output_path: str) -> bool:
        """
        Экспортирует результаты тестов в CSV формат.
        """
        try:
            import csv

            with open(output_path, 'w', newline='',
                      encoding='utf-8-sig') as f:  # Исправлено: добавлен BOM для правильной кодировки
                writer = csv.writer(f)
                # Заголовок
                writer.writerow(['Тест', 'Значение', 'Уровень подозрительности (%)', 'Интерпретация', 'Детали'])

                # Данные тестов
                tests = results.get('tests', {})
                for test_name, test_data in tests.items():
                    value = test_data.get('value', '')
                    suspicion = test_data.get('suspicion_level', 0)
                    interpretation = test_data.get('interpretation', '')
                    details = json.dumps(
                        test_data.get('details', {}), ensure_ascii=False, default=str
                    )[
                        :200]  # Обрезаем для компактности

                    writer.writerow([test_name, value, suspicion, interpretation, details])

            return True
        except Exception as e:
            print(f"Ошибка при экспорте CSV отчета: {str(e)}")
            return False

    @staticmethod
    def export_report_txt(results: dict, output_path: str, original_file_path: str = None) -> bool:
        """
        Экспортирует краткий отчет в TXT формат.
        """
        try:
            with open(output_path, 'w', encoding='utf-8') as f:
                f.write("=" * 70 + "\n")
                f.write("ОТЧЕТ СТЕГАНАЛИЗА".center(70) + "\n")
                f.write("=" * 70 + "\n\n")

                f.write(f"Файл: {os.path.basename(original_file_path) if original_file_path else 'Неизвестный файл'}\n")
                f.write(f"Дата анализа: {time.strftime('%d.%m.%Y %H:%M:%S')}\n")
                f.write(f"Время анализа: {results.get('analysis_time', 0):.2f} сек\n")
                f.write(f"Количество тестов: {results.get('test_count', 0)}\n\n")

                f.write("=" * 70 + "\n")
                f.write("ОСНОВНЫЕ РЕЗУЛЬТАТЫ".center(70) + "\n")
                f.write("=" * 70 + "\n\n")

                suspicion = results.get('overall_suspicion', 0)
                confidence = results.get('confidence', 0.0)

                f.write(f"Общий уровень подозрительности: {suspicion}%\n")
                f.write(f"Уверенность анализа: {confidence:.0f}%\n\n")

                # Шкала подозрительности
                meter = "█" * (suspicion // 5) + "░" * (20 - suspicion // 5)
                f.write(f"Шкала: [{meter}] {suspicion}%\n\n")

                f.write("=" * 70 + "\n")
                f.write("РЕЗУЛЬТАТЫ ТЕСТОВ".center(70) + "\n")
                f.write("=" * 70 + "\n\n")

                tests = results.get('tests', {})
                for test_name, test_data in sorted(tests.items(), key=lambda x: x[1].get('suspicion_level', 0),
                                                   reverse=True):
                    suspicion_level = test_data.get('suspicion_level', 0)
                    if suspicion_level > 0:
                        f.write(f"{test_name:.<40} {suspicion_level:>3}% | {test_data.get('interpretation', 'N/A')}\n")

                f.write("\n" + "=" * 70 + "\n")
                f.write("РЕКОМЕНДАЦИИ".center(70) + "\n")
                f.write("=" * 70 + "\n\n")

                for rec in results.get('recommendations', []):
                    f.write(f"• {rec}\n")

                f.write("\n" + "=" * 70 + "\n")
                f.write("КОНЕЦ ОТЧЕТА".center(70) + "\n")
                f.write("=" * 70 + "\n")

            return True
        except Exception as e:
            print(f"Ошибка при экспорте TXT отчета: {str(e)}")
            return False

    @staticmethod
    def parse_pe_header(path: str) -> Dict[str, Any]:
        """Разбирает PE/COFF-заголовок с проверкой границ и размеров.

        Возвращает только фактические поля файла. Отсутствие флагов защиты и
        подозрительные секции отражаются как предупреждения, а не как вердикт
        «вредоносный». Подпись Authenticode здесь не проверяется.
        """
        file_size = os.path.getsize(path)
        machines = {
            0x014c: "x86 (IMAGE_FILE_MACHINE_I386)",
            0x8664: "x64 (IMAGE_FILE_MACHINE_AMD64)",
            0x01c0: "ARM",
            0x01c4: "ARMv7 (ARMNT)",
            0xaa64: "ARM64",
            0x0200: "IA64",
        }
        with open(path, 'rb') as f:
            dos = f.read(64)
            if len(dos) < 64 or dos[:2] != b'MZ':
                raise ValueError("Файл не является PE-файлом: нет полного DOS-заголовка MZ")
            pe_offset = struct.unpack_from('<I', dos, 60)[0]
            if pe_offset < 64 or pe_offset + 24 > file_size:
                raise ValueError(f"Некорректная или выходящая за границы файла ссылка PE: 0x{pe_offset:X}")
            f.seek(pe_offset)
            if f.read(4) != b'PE\x00\x00':
                raise ValueError("Некорректная PE-сигнатура")
            coff = f.read(20)
            if len(coff) < 20:
                raise ValueError("Усечённый COFF-заголовок")
            machine, num_sections, timestamp, ptr_symbols, num_symbols, opt_size, characteristics = \
                struct.unpack('<HHIIIHH', coff)
            if num_sections > 96:
                raise ValueError(f"Недопустимо большое количество секций: {num_sections}")
            optional_offset = f.tell()
            if opt_size < 2 or optional_offset + opt_size > file_size:
                raise ValueError("Размер Optional Header выходит за границы файла")
            if optional_offset + opt_size + num_sections * 40 > file_size:
                raise ValueError("Таблица секций выходит за границы файла")
            optional = f.read(opt_size)
            if len(optional) != opt_size:
                raise ValueError("Усечённый Optional Header")
            magic = struct.unpack_from('<H', optional, 0)[0]
            is_pe32_plus = magic == 0x20b
            expected_min = 112 if is_pe32_plus else 96
            if magic not in (0x10b, 0x20b):
                raise ValueError(f"Неподдерживаемый Magic Optional Header: 0x{magic:04X} (ожидается PE32/PE32+)")
            if opt_size < expected_min:
                raise ValueError(f"Optional Header короче обязательного для PE: {opt_size} < {expected_min}")
            entry_rva = struct.unpack_from('<I', optional, 16)[0]
            image_base = struct.unpack_from('<Q' if is_pe32_plus else '<I', optional, 24 if is_pe32_plus else 28)[0]
            subsystem, dll_characteristics = struct.unpack_from('<HH', optional, 68)
            num_rva_sizes = struct.unpack_from('<I', optional, 108 if is_pe32_plus else 92)[0]
            dirs_offset = 112 if is_pe32_plus else 96
            directories = []
            if num_rva_sizes:
                count = min(num_rva_sizes, 16, max(0, (opt_size - dirs_offset) // 8))
                for i in range(count):
                    rva, size = struct.unpack_from('<II', optional, dirs_offset + i * 8)
                    directories.append((rva, size))
            has_certificate = len(directories) > 4 and directories[4][0] > 0 and directories[4][1] > 0
            certificate_valid_range = False
            if has_certificate:
                cert_offset, cert_size = directories[4]
                certificate_valid_range = cert_offset + cert_size <= file_size and cert_size >= 8
            sections = []
            warnings = []
            for _ in range(num_sections):
                raw = f.read(40)
                if len(raw) < 40:
                    raise ValueError("Усечённая таблица секций")
                name = raw[:8].split(b'\0', 1)[0].decode('ascii', errors='replace')
                virtual_size, virtual_addr, raw_size, raw_addr = struct.unpack_from('<IIII', raw, 8)
                section_characteristics = struct.unpack_from('<I', raw, 36)[0]
                flags = []
                if section_characteristics & 0x20000000:
                    flags.append('EXECUTE')
                if section_characteristics & 0x40000000:
                    flags.append('READ')
                if section_characteristics & 0x80000000:
                    flags.append('WRITE')
                if section_characteristics & 0x20:
                    flags.append('CODE')
                if section_characteristics & 0x40:
                    flags.append('INITIALIZED_DATA')
                if section_characteristics & 0x80:
                    flags.append('UNINITIALIZED_DATA')
                section = {
                    'name': name, 'virtual_size': virtual_size, 'virtual_addr': virtual_addr,
                    'raw_size': raw_size, 'raw_addr': raw_addr, 'characteristics': section_characteristics,
                    'flags': flags, 'executable': bool(section_characteristics & 0x20000000),
                    'writable': bool(section_characteristics & 0x80000000),
                }
                sections.append(section)
                if raw_size and raw_addr + raw_size > file_size:
                    warnings.append(f"Секция {name}: данные выходят за конец файла")
                if section['executable'] and section['writable']:
                    warnings.append(f"Секция {name} одновременно исполняемая и записываемая (W+X)")
                if raw_addr + raw_size > file_size:
                    section['raw_truncated'] = True

            mapped = [s for s in sections
                      if s['virtual_addr'] <= entry_rva < s['virtual_addr'] + max(s['virtual_size'], s['raw_size'], 1)]
            entry_section = mapped[0]['name'] if mapped else None
            if entry_rva and not mapped:
                warnings.append("Точка входа не попадает ни в одну секцию")
            elif mapped and not any(s['executable'] for s in mapped):
                warnings.append("Секция точки входа не помечена как исполняемая")
            if not num_sections:
                warnings.append("В файле нет секций")
            if not (dll_characteristics & 0x0100):
                warnings.append("Флаг NX/DEP (DllCharacteristics IMAGE_DLLCHARACTERISTICS_NX_COMPAT) не установлен")
            if not (dll_characteristics & 0x0040):
                warnings.append("Флаг ASLR (DYNAMIC_BASE) не установлен")
            if timestamp == 0 or timestamp > time.time() + 86400:
                warnings.append("Timestamp отсутствует или находится в будущем (возможна воспроизводимая/подменённая сборка)")
            if has_certificate and not certificate_valid_range:
                warnings.append("Таблица сертификатов Authenticode указана, но её диапазон не выходит за пределы корректных данных")
            return {
                'file_size': file_size, 'pe_offset': pe_offset, 'machine': machine,
                'machine_name': machines.get(machine, f"Unknown (0x{machine:04X})"),
                'num_sections': num_sections, 'timestamp': timestamp,
                'ptr_symbols': ptr_symbols, 'num_symbols': num_symbols, 'optional_size': opt_size,
                'characteristics': characteristics, 'executable_image': bool(characteristics & 0x0002),
                'is_dll': bool(characteristics & 0x2000), 'magic': magic,
                'is_pe32_plus': is_pe32_plus, 'optional_offset': optional_offset,
                'entry_rva': entry_rva, 'entry_section': entry_section, 'image_base': image_base,
                'subsystem': subsystem, 'dll_characteristics': dll_characteristics,
                'has_nx': bool(dll_characteristics & 0x0100), 'has_aslr': bool(dll_characteristics & 0x0040),
                'has_cfg': bool(dll_characteristics & 0x4000), 'has_certificate': has_certificate,
                'certificate_valid_range': certificate_valid_range, 'directories': directories,
                'sections': sections, 'warnings': warnings,
            }


# ───────────────────────────────────────────────
# 📊 ВКЛАДКА АНАЛИЗА ФАЙЛА
# ───────────────────────────────────────────────
class AnalysisTab:
    """Вкладка для анализа файлов на наличие стеганографических данных с расширенными визуализациями и экспортом"""

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.colors = app.colors
        self.file_path = tk.StringVar()
        self.analysis_results = None
        self.cancel_event = threading.Event()
        self.analysis_thread = None
        self.comparison_mode = False
        self.second_file_path = tk.StringVar()
        self.current_plots = {}  # Хранение ссылок на графики для экспорта
        self.setup_ui()

    def setup_ui(self):
        """Создает интерфейс вкладки анализа с полной поддержкой скроллинга"""
        # Основной контейнер с прокруткой
        main_container = ttk.Frame(self.parent, style="Card.TFrame")
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Верхняя панель управления
        control_frame = ttk.LabelFrame(
            main_container,
            text="📁 Выбор файла",
            padding=15,
            style="Card.TLabelframe"
        )
        control_frame.pack(fill=tk.X, pady=(0, 15))

        # Режим сравнения переключатель
        mode_frame = ttk.Frame(control_frame, style="Card.TFrame")
        mode_frame.pack(fill=tk.X, pady=(0, 10))

        self.mode_var = tk.StringVar(value="single")
        ttk.Radiobutton(
            mode_frame,
            text="Одиночный анализ",
            variable=self.mode_var,
            value="single",
            command=self.toggle_mode
        ).pack(side=tk.LEFT, padx=(0, 20))

        ttk.Radiobutton(
            mode_frame,
            text="Сравнение файлов",
            variable=self.mode_var,
            value="compare",
            command=self.toggle_mode
        ).pack(side=tk.LEFT)

        # Панель выбора файлов (одиночный режим)
        self.single_file_frame = ttk.Frame(control_frame, style="Card.TFrame")
        self.single_file_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(
            self.single_file_frame,
            text="📂 Файл для анализа:",
            font=("Segoe UI", 10),
            style="TLabel"
        ).pack(side=tk.LEFT, padx=(0, 10))

        path_entry = ttk.Entry(
            self.single_file_frame,
            textvariable=self.file_path,
            state='readonly',
            font=("Segoe UI", 10),
            style="TEntry"
        )
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        # Панель выбора файлов (режим сравнения)
        self.compare_frame = ttk.Frame(control_frame, style="Card.TFrame")
        self.compare_frame.pack(fill=tk.X, pady=(0, 10))
        self.compare_frame.pack_forget()  # Скрыта по умолчанию

        # Файл 1
        file1_frame = ttk.Frame(self.compare_frame, style="Card.TFrame")
        file1_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(
            file1_frame,
            text="Файл 1:",
            font=("Segoe UI", 10),
            style="TLabel",
            width=10
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Entry(
            file1_frame,
            textvariable=self.file_path,
            state='readonly',
            font=("Segoe UI", 10),
            style="TEntry"
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        # Файл 2
        file2_frame = ttk.Frame(self.compare_frame, style="Card.TFrame")
        file2_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(
            file2_frame,
            text="Файл 2:",
            font=("Segoe UI", 10),
            style="TLabel",
            width=10
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Entry(
            file2_frame,
            textvariable=self.second_file_path,
            state='readonly',
            font=("Segoe UI", 10),
            style="TEntry"
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        # Кнопки управления
        button_frame = ttk.Frame(control_frame, style="Card.TFrame")
        button_frame.pack(fill=tk.X)

        ttk.Button(
            button_frame,
            text="🔍 Выбрать файл...",
            style="Accent.TButton",
            command=self.select_file
        ).pack(side=tk.LEFT, padx=(0, 10))

        self.second_file_button = ttk.Button(
            button_frame,
            text="🔍 Выбрать файл 2...",
            style="TButton",
            command=self.select_second_file
        )
        self.second_file_button.pack(side=tk.LEFT, padx=(0, 10))
        self.second_file_button.pack_forget()  # Скрыта в одиночном режиме

        ttk.Button(
            button_frame,
            text="🗑️ Очистить",
            style="TButton",
            command=self.clear_file
        ).pack(side=tk.LEFT, padx=(0, 10))

        self.analyze_button = ttk.Button(
            button_frame,
            text="🔍 Начать анализ",
            style="Accent.TButton",
            command=self.start_analysis,
            state="disabled"
        )
        self.analyze_button.pack(side=tk.LEFT, padx=(0, 10))

        self.cancel_button = ttk.Button(
            button_frame,
            text="⛔ Отмена",
            style="TButton",
            command=self.cancel_analysis,
            state="disabled"
        )
        self.cancel_button.pack(side=tk.LEFT, padx=(0, 10))

        # Прогресс-бар
        progress_frame = ttk.Frame(control_frame, style="Card.TFrame")
        progress_frame.pack(fill=tk.X, pady=(10, 0))

        self.progress_var = tk.DoubleVar()
        self.progress_bar = ttk.Progressbar(
            progress_frame,
            variable=self.progress_var,
            maximum=100,
            mode="determinate",
            style="TProgressbar"
        )
        self.progress_bar.pack(fill=tk.X, pady=(0, 5))

        self.status_label = ttk.Label(
            progress_frame,
            text="✅ Готов к анализу",
            font=("Segoe UI", 9),
            style="Secondary.TLabel"
        )
        self.status_label.pack(anchor="w")

        # Центральная область с тремя колками для режима сравнения
        self.content_frame = ttk.Frame(main_container, style="Card.TFrame")
        self.content_frame.pack(fill=tk.BOTH, expand=True)

        # Левая колонка - Метаданные и индикатор подозрительности
        left_frame = ttk.Frame(self.content_frame, style="Card.TFrame")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # Метаданные файла
        metadata_frame = ttk.LabelFrame(
            left_frame,
            text="📊 Метаданные файла",
            padding=15,
            style="Card.TLabelframe"
        )
        metadata_frame.pack(fill=tk.X, pady=(0, 15))

        self.metadata_text = scrolledtext.ScrolledText(
            metadata_frame,
            height=8,
            font=("Consolas", 9),
            wrap=tk.WORD,
            bg=self.colors["card"],
            fg=self.colors["text"],
            state='disabled'
        )
        self.metadata_text.pack(fill=tk.BOTH, expand=True)

        # Индикатор вероятности стеганографии (УМЕНЬШЕН В 2.5 РАЗА)
        suspicion_frame = ttk.LabelFrame(
            left_frame,
            text="🎯 Вероятность стеганографии",
            padding=8,  # Уменьшено с 15 до 8
            style="Card.TLabelframe"
        )
        suspicion_frame.pack(fill=tk.X, pady=(0, 10))  # Уменьшено с 15 до 10

        # Уменьшенный шрифт для процента
        self.suspicion_label = ttk.Label(
            suspicion_frame,
            text="-",
            font=("Segoe UI", 18, "bold"),  # Уменьшено с 28 до 18
            style="TLabel"
        )
        self.suspicion_label.pack(pady=(0, 5))  # Уменьшено с 10 до 5

        self.suspicion_bar = ttk.Progressbar(
            suspicion_frame,
            orient="horizontal",
            mode="determinate",
            style="TProgressbar"
        )
        self.suspicion_bar.pack(fill=tk.X, pady=(0, 5))  # Уменьшено с 10 до 5

        self.suspicion_text = ttk.Label(
            suspicion_frame,
            text="Нет данных",
            font=("Segoe UI", 10, "bold"),  # Уменьшено с 11 до 10
            style="Secondary.TLabel"
        )
        self.suspicion_text.pack(anchor="w")

        self.confidence_label = ttk.Label(
            suspicion_frame,
            text="Уверенность: -",
            font=("Segoe UI", 8),  # Уменьшено с 9 до 8
            style="Secondary.TLabel"
        )
        self.confidence_label.pack(anchor="w", pady=(3, 0))  # Уменьшено с 5 до 3

        # Таблица результатов тестов с фильтрацией (УВЕЛИЧЕНА)
        tests_frame = ttk.LabelFrame(
            left_frame,
            text="🧪 Результаты тестов",
            padding=15,
            style="Card.TLabelframe"
        )
        tests_frame.pack(fill=tk.BOTH, expand=True)

        # Панель фильтрации
        filter_frame = ttk.Frame(tests_frame, style="Card.TFrame")
        filter_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(filter_frame, text="Фильтр:", font=("Segoe UI", 9)).pack(side=tk.LEFT, padx=(0, 5))

        self.filter_var = tk.StringVar(value="all")
        filter_combo = ttk.Combobox(
            filter_frame,
            textvariable=self.filter_var,
            values=["Все тесты", "Высокий риск (>70%)", "Средний риск (40-70%)", "Низкий риск (<40%)"],
            state="readonly",
            width=25,
            font=("Segoe UI", 9)
        )
        filter_combo.pack(side=tk.LEFT, padx=(0, 10))
        filter_combo.bind("<<ComboboxSelected>>", self.filter_tests)

        ttk.Button(
            filter_frame,
            text="🔄 Обновить",
            style="TButton",
            command=self.refresh_tests_view
        ).pack(side=tk.LEFT)

        # Создаем прокручиваемую панель для таблицы
        table_frame = ttk.Frame(tests_frame, style="Card.TFrame")
        table_frame.pack(fill=tk.BOTH, expand=True)

        # Горизонтальная прокрутка
        table_h_scroll = ttk.Scrollbar(table_frame, orient="horizontal")
        table_h_scroll.pack(side=tk.BOTTOM, fill=tk.X)

        # Вертикальная прокрутка
        table_v_scroll = ttk.Scrollbar(table_frame, orient="vertical")
        table_v_scroll.pack(side=tk.RIGHT, fill=tk.Y)

        # Создаем таблицу с прокруткой (увеличена высота)
        columns = ("Тест", "Значение", "Подозрительность", "Интерпретация")
        self.tests_tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            height=20,  # Увеличено с 12 до 20
            xscrollcommand=table_h_scroll.set,
            yscrollcommand=table_v_scroll.set
        )

        # Настройка заголовков
        self.tests_tree.heading("Тест", text="Тест", command=lambda: self.sort_column("Тест", False))
        self.tests_tree.heading("Значение", text="Значение", command=lambda: self.sort_column("Значение", False))
        self.tests_tree.heading("Подозрительность", text="Подозрительность",
                                command=lambda: self.sort_column("Подозрительность", False))
        self.tests_tree.heading("Интерпретация", text="Интерпретация",
                                command=lambda: self.sort_column("Интерпретация", False))

        # Ширина столбцов
        self.tests_tree.column("Тест", width=160, anchor=tk.W)
        self.tests_tree.column("Значение", width=80, anchor=tk.CENTER)
        self.tests_tree.column("Подозрительность", width=100, anchor=tk.CENTER)
        self.tests_tree.column("Интерпретация", width=200, anchor=tk.W)

        # Размещение
        self.tests_tree.pack(fill=tk.BOTH, expand=True)

        # Связь прокрутки
        table_h_scroll.config(command=self.tests_tree.xview)
        table_v_scroll.config(command=self.tests_tree.yview)

        # Настройка стиля для таблицы
        style = ttk.Style()
        style.configure("Treeview",
                        background=self.colors["card"],
                        foreground=self.colors["text"],
                        fieldbackground=self.colors["card"],
                        font=("Segoe UI", 9))
        style.configure("Treeview.Heading",
                        background=self.colors["accent"],
                        foreground="white",
                        font=("Segoe UI", 9, "bold"))
        style.map("Treeview",
                  background=[('selected', self.colors["accent"])],
                  foreground=[('selected', 'white')])

        # Центральная колонка - Визуализации
        center_frame = ttk.Frame(self.content_frame, style="Card.TFrame")
        center_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(0, 10))

        # Notebook для вкладок визуализаций
        self.visualization_notebook = ttk.Notebook(center_frame)
        self.visualization_notebook.pack(fill=tk.BOTH, expand=True)

        # Вкладка гистограммы
        self.histogram_tab = ttk.Frame(self.visualization_notebook, style="Card.TFrame")
        self.visualization_notebook.add(self.histogram_tab, text="📊 Гистограмма")
        self.histogram_frame = ttk.Frame(self.histogram_tab, style="Card.TFrame")
        self.histogram_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Вкладка анализа шума
        self.noise_tab = ttk.Frame(self.visualization_notebook, style="Card.TFrame")
        self.visualization_notebook.add(self.noise_tab, text="📈 Анализ шума")
        self.noise_frame = ttk.Frame(self.noise_tab, style="Card.TFrame")
        self.noise_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Вкладка статистики LSB
        self.stats_tab = ttk.Frame(self.visualization_notebook, style="Card.TFrame")
        self.visualization_notebook.add(self.stats_tab, text="🔢 Статистика LSB")
        self.stats_frame = ttk.Frame(self.stats_tab, style="Card.TFrame")
        self.stats_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Вкладка корреляции пикселей
        self.correlation_tab = ttk.Frame(self.visualization_notebook, style="Card.TFrame")
        self.visualization_notebook.add(self.correlation_tab, text="🔗 Корреляция")
        self.correlation_frame = ttk.Frame(self.correlation_tab, style="Card.TFrame")
        self.correlation_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Вкладка тепловой карты энтропии
        self.entropy_tab = ttk.Frame(self.visualization_notebook, style="Card.TFrame")
        self.visualization_notebook.add(self.entropy_tab, text="🌡️ Тепловая карта")
        self.entropy_frame = ttk.Frame(self.entropy_tab, style="Card.TFrame")
        self.entropy_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Правая колонка - Дополнительные визуализации и рекомендации
        right_frame = ttk.Frame(self.content_frame, style="Card.TFrame")
        right_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)

        # Рекомендации
        recommendations_frame = ttk.LabelFrame(
            right_frame,
            text="💡 Рекомендации",
            padding=15,
            style="Card.TLabelframe"
        )
        recommendations_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        self.recommendations_text = scrolledtext.ScrolledText(
            recommendations_frame,
            height=10,
            font=("Segoe UI", 10),
            wrap=tk.WORD,
            bg=self.colors["card"],
            fg=self.colors["text"],
            state='disabled'
        )
        self.recommendations_text.pack(fill=tk.BOTH, expand=True)

        # Кнопки экспорта
        export_frame = ttk.LabelFrame(
            right_frame,
            text="📤 Экспорт отчета",
            padding=15,
            style="Card.TLabelframe"
        )
        export_frame.pack(fill=tk.X, pady=(0, 15))

        # Исправлено: сохраняем export_frame как атрибут класса
        self.export_frame = export_frame

        export_buttons_frame = ttk.Frame(export_frame, style="Card.TFrame")
        export_buttons_frame.pack(fill=tk.X)

        export_formats = [
            ("HTML (полный)", "html", "Accent.TButton"),
            ("CSV (таблица)", "csv", "TButton"),
            ("TXT (кратко)", "txt", "TButton"),
            ("Все форматы", "all", "Accent.TButton")
        ]

        for label, fmt, style_name in export_formats:
            btn = ttk.Button(
                export_buttons_frame,
                text=f"📄 {label}",
                style=style_name,
                command=lambda f=fmt: self.export_report(f)
            )
            btn.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        # Кнопка сохранения графика
        save_plot_button = ttk.Button(
            export_frame,
            text="💾 Сохранить график",
            style="TButton",
            command=self.save_current_plot
        )
        save_plot_button.pack(fill=tk.X, pady=(10, 0))

    def toggle_mode(self):
        """Переключает между одиночным анализом и сравнением файлов"""
        if self._analysis_active():
            self.mode_var.set("compare" if self.comparison_mode else "single")
            messagebox.showwarning("⏳ Анализ выполняется", "Дождитесь завершения или отмените текущий анализ.")
            return
        if self.mode_var.get() == "compare":
            self.single_file_frame.pack_forget()
            self.compare_frame.pack(fill=tk.X, pady=(0, 10))
            self.second_file_button.pack(side=tk.LEFT, padx=(0, 10))
            self.comparison_mode = True
        else:
            self.compare_frame.pack_forget()
            self.single_file_frame.pack(fill=tk.X, pady=(0, 10))
            self.second_file_button.pack_forget()
            self.comparison_mode = False

        self.clear_results()

    def select_file(self):
        """Выбирает первый файл для анализа"""
        if self._analysis_active():
            messagebox.showwarning("⏳ Анализ выполняется", "Дождитесь завершения или отмените текущий анализ.")
            return
        file_path = filedialog.askopenfilename(
            title="Выберите файл для анализа",
            filetypes=SUPPORTED_FORMATS,
            initialdir=self.app.last_open_dir
        )
        if file_path:
            self.file_path.set(file_path)
            self.app.last_open_dir = os.path.dirname(file_path)
            self.analyze_button.config(state="normal")
            self.export_button_state(False)
            self.clear_results()
            self.display_file_info(file_path)

    def select_second_file(self):
        """Выбирает второй файл для сравнения"""
        if self._analysis_active():
            messagebox.showwarning("⏳ Анализ выполняется", "Дождитесь завершения или отмените текущий анализ.")
            return
        file_path = filedialog.askopenfilename(
            title="Выберите второй файл для сравнения",
            filetypes=SUPPORTED_FORMATS,
            initialdir=self.app.last_open_dir
        )
        if file_path:
            self.second_file_path.set(file_path)
            # Активируем кнопку анализа только если оба файла выбраны
            if self.file_path.get() and file_path:
                self.analyze_button.config(state="normal")

    def clear_file(self):
        """Очищает выбранные файлы"""
        if self._analysis_active():
            messagebox.showwarning("⏳ Анализ выполняется", "Дождитесь завершения или отмените текущий анализ.")
            return
        self.file_path.set("")
        self.second_file_path.set("")
        self.analyze_button.config(state="disabled")
        self.clear_results()

    def display_file_info(self, file_path: str):
        """Отображает информацию о файле"""
        try:
            file_info = Utils.get_file_info(file_path)
            info_text = f"📁 Имя файла: {file_info.get('name', 'N/A')}\n"
            info_text += f"📏 Размер: {file_info.get('size_formatted', 'N/A')}\n"
            info_text += f"📅 Создан: {file_info.get('created', 'N/A')}\n"
            info_text += f"✏️ Изменен: {file_info.get('modified', 'N/A')}\n"
            info_text += f"🔍 Тип: {file_info.get('type', 'N/A').capitalize()}\n"

            if file_info.get('type') == 'image':
                info_text += f"🖼️ Размеры: {file_info.get('dimensions', 'N/A')}\n"
                info_text += f"🎨 Режим: {file_info.get('mode', 'N/A')}\n"
                info_text += f"📊 Бит на пиксель: {file_info.get('bits', 'N/A')}\n"
            elif file_info.get('type') == 'audio':
                info_text += f"🎵 Каналы: {file_info.get('channels', 'N/A')}\n"
                info_text += f"⏱️ Частота: {file_info.get('sample_rate', 'N/A')} Hz\n"
                info_text += f"🔢 Сэмплов: {file_info.get('frames', 'N/A')}\n"
                info_text += f"⏳ Длительность: {file_info.get('duration', 'N/A')}\n"

            self.metadata_text.config(state='normal')
            self.metadata_text.delete("1.0", tk.END)
            self.metadata_text.insert("1.0", info_text)
            self.metadata_text.config(state='disabled')
        except Exception as e:
            self.display_error(f"Ошибка при отображении информации о файле: {str(e)}")

    def _analysis_active(self):
        thread = getattr(self, "analysis_thread", None)
        if thread is not None and not thread.is_alive():
            # Завершившийся поток больше не блокирует новый запуск.
            self.analysis_thread = None
            return False
        return bool(thread)

    def start_analysis(self):
        """Запускает анализ файла"""
        if self._analysis_active():
            messagebox.showwarning("⏳ Анализ выполняется", "Дождитесь завершения или отмените текущий анализ.")
            return
        comparison_mode = self.comparison_mode
        file1 = self.file_path.get()
        file2 = self.second_file_path.get()
        if comparison_mode:
            if not file1 or not file2:
                messagebox.showwarning("⚠️ Предупреждение", "Выберите оба файла для сравнения")
                return
            if not os.path.exists(file1) or not os.path.exists(file2):
                messagebox.showerror("❌ Ошибка", "Один или оба файла не найдены")
                return
        else:
            if not file1:
                messagebox.showwarning("⚠️ Предупреждение", "Сначала выберите файл для анализа")
                return
            if not os.path.exists(file1):
                messagebox.showerror("❌ Ошибка", "Файл не найден")
                return

        # Новый Event на каждый запуск: отмена никогда не затрагивает чужой запуск.
        self.cancel_event = threading.Event()

        # Обновляем UI
        self.analyze_button.config(state="disabled")
        self.cancel_button.config(state="normal")
        self.progress_var.set(0)
        self.status_label.config(text="⏳ Начало анализа...")

        # Запускаем анализ в отдельном потоке
        self.analysis_thread = threading.Thread(
            target=self.run_analysis,
            args=(comparison_mode, file1, file2, self.cancel_event),
            daemon=True
        )
        self.analysis_thread.start()

    def run_analysis(self, comparison_mode, file_path, second_file_path, cancel_event):
        """Выполняет анализ в отдельном потоке"""
        try:
            def report_progress(percent, message, offset=0.0, span=100.0):
                if cancel_event.is_set():
                    return
                scaled = max(0.0, min(100.0, offset + float(percent) * span / 100.0))
                self.update_ui(lambda value=scaled, text=message: self._analysis_progress_ui(value, text))

            if comparison_mode:
                # Анализ двух файлов для сравнения
                results1 = FileAnalyzer.analyze_file_for_stego(
                    file_path, cancel_event, lambda p, m: report_progress(p, m, 0.0, 50.0)
                )
                if cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")

                report_progress(0, "Анализ второго файла", 50.0, 100.0)
                results2 = FileAnalyzer.analyze_file_for_stego(
                    second_file_path, cancel_event, lambda p, m: report_progress(p, m, 50.0, 50.0)
                )
                if cancel_event.is_set():
                    raise InterruptedError("Анализ отменен пользователем")

                # Объединяем результаты для сравнения
                combined_results = {
                    'file1': results1,
                    'file2': results2,
                    'comparison': self.compare_results(results1, results2),
                    'status': 'success' if results1.get('status') == 'success' and results2.get(
                        'status') == 'success' else 'error'
                }

                # Обновляем UI с результатами
                self.update_ui(lambda: self.display_comparison_results(combined_results))
            else:
                # Анализ одного файла
                # Проверяем существование файла
                if not os.path.exists(file_path):
                    self.update_ui(lambda: messagebox.showerror("❌ Ошибка", "Файл не найден"))
                    return

                # Выполняем анализ
                results = FileAnalyzer.analyze_file_for_stego(
                    file_path, cancel_event, lambda p, m: report_progress(p, m)
                )

                # Обновляем UI с результатами
                self.update_ui(lambda: self.display_results(results))
        except InterruptedError:
            self.update_ui(lambda: self.status_label.config(text="⛔ Анализ отменен"))
        except Exception as e:
            error_message = f"Ошибка при анализе: {str(e)}"
            self.update_ui(lambda message=error_message: self.display_error(message))
        finally:
            self.update_ui(lambda: self.restore_buttons())

    def update_ui(self, callback):
        """Обновляет UI из потока только через главный цикл приложения."""
        return self.app._post_to_ui(callback)

    def _analysis_progress_ui(self, percent: float, message: str = ""):
        """Обновляет прогресс только в главном потоке."""
        if self.app._closing:
            return
        self.progress_var.set(max(0.0, min(100.0, float(percent))))
        if message:
            self.status_label.config(text=f"⏳ {message}... {percent:.0f}%")

    def display_results(self, results: dict):
        """Отображает результаты анализа одного файла"""
        self.analysis_results = results

        if results.get('status') == 'error':
            messagebox.showerror("❌ Ошибка", results.get('message', 'Неизвестная ошибка'))
            return

        if results.get('status') == 'cancelled':
            self.status_label.config(text="⛔ Анализ отменен")
            return

        # Отображаем общий уровень подозрительности
        suspicion = results.get('overall_suspicion', 0)
        confidence = results.get('confidence', 0.0)

        self.suspicion_label.config(text=f"{suspicion}%")
        self.suspicion_bar.config(value=suspicion)
        self.confidence_label.config(text=f"Уверенность: {confidence:.0f}%")

        # Цвет индикатора в зависимости от уровня
        if suspicion <= 30:
            self.suspicion_bar.config(style="UsageGreen.Horizontal.TProgressbar")
            self.suspicion_text.config(text="🟢 Маловероятно", foreground=self.colors["success"])
        elif suspicion <= 60:
            self.suspicion_bar.config(style="UsageYellow.Horizontal.TProgressbar")
            self.suspicion_text.config(text="🟡 Требует внимания", foreground=self.colors["warning"])
        elif suspicion <= 85:
            self.suspicion_bar.config(style="UsageYellow.Horizontal.TProgressbar")
            self.suspicion_text.config(text="🟠 Вероятно", foreground=self.colors["warning"])
        else:
            self.suspicion_bar.config(style="UsageRed.Horizontal.TProgressbar")
            self.suspicion_text.config(text="🔴 Обнаружены признаки", foreground=self.colors["error"])

        # Очищаем таблицу тестов
        for item in self.tests_tree.get_children():
            self.tests_tree.delete(item)

        # Заполняем таблицу результатами тестов
        tests = results.get('tests', {})
        test_order = [
            'entropy', 'lsb_distribution', 'pairwise_statistics', 'block_entropy',
            'lsb_chi_square', 'rs_analysis',
            'pixel_correlation', 'gradient_analysis', 'frequency_domain',
            'texture_analysis', 'wavelet_analysis', 'noise_pattern', 'histogram',
            'color_correlation', 'jpeg_artifacts', 'spectral_analysis'
        ]

        self.test_items = []  # Сохраняем ссылки на элементы для фильтрации

        for test_name in test_order:
            if test_name not in tests:
                continue

            test_data = tests[test_name]
            # Форматируем название теста
            test_names = {
                'entropy': 'Энтропия',
                'lsb_chi_square': 'Парный χ²-тест LSB',
                'rs_analysis': 'RS-анализ',
                'lsb_distribution': 'Распределение младших битов',
                'noise_pattern': 'Шумовой паттерн',
                'histogram': 'Гистограммный анализ',
                'pixel_correlation': 'Корреляция пикселей',
                'block_entropy': 'Энтропия по блокам',
                'color_correlation': 'Корреляция цветовых каналов',
                'jpeg_artifacts': 'Артефакты JPEG',
                'spectral_analysis': 'Спектральный анализ',
                'gradient_analysis': 'Анализ градиентов',
                'frequency_domain': 'Частотный спектр (DCT)',
                'texture_analysis': 'Текстурные признаки (GLCM)',
                'wavelet_analysis': 'Вейвлет-анализ',
                'pairwise_statistics': 'Статистика пар пикселей'
            }
            test_display_name = test_names.get(test_name, test_name)
            value = test_data.get('value', 0)
            suspicion_level = test_data.get('suspicion_level', 0)
            interpretation = test_data.get('interpretation', 'N/A')

            # Форматируем значение
            if isinstance(value, float):
                value_str = f"{value:.2f}"
            else:
                value_str = str(value)

            suspicion_str = f"{suspicion_level}%"

            # Определяем тег для цвета строки
            if suspicion_level > 70:
                tag = 'high_suspicion'
            elif suspicion_level > 40:
                tag = 'medium_suspicion'
            else:
                tag = 'low_suspicion'

            # Добавляем строку в таблицу
            item = self.tests_tree.insert("", "end", values=(
                test_display_name,
                value_str,
                suspicion_str,
                interpretation
            ), tags=(tag,))

            self.test_items.append({
                'item': item,
                'suspicion': suspicion_level,
                'test_name': test_name
            })

        # Настройка цветов строк в зависимости от уровня подозрительности
        self.tests_tree.tag_configure('high_suspicion', background='#ffebee', foreground='#c62828')
        self.tests_tree.tag_configure('medium_suspicion', background='#fff8e1', foreground='#5d4037')
        self.tests_tree.tag_configure('low_suspicion', background=self.colors["card"], foreground=self.colors["text"])

        # Отображаем рекомендации
        recommendations = results.get('recommendations', [])
        self.recommendations_text.config(state='normal')
        self.recommendations_text.delete("1.0", tk.END)
        for rec in recommendations:
            self.recommendations_text.insert(tk.END, f"{rec}\n")
        self.recommendations_text.config(state='disabled')

        # Создаем визуализации
        self.create_visualizations(results)

        # Включаем кнопки экспорта
        self.export_button_state(True)

        # Обновляем статус
        analysis_time = results.get('analysis_time', 0)
        test_count = results.get('test_count', 0)
        self.status_label.config(text=f"✅ Анализ завершен за {analysis_time:.1f} сек ({test_count} тестов)")
        self.progress_var.set(100)

        # Записываем в лог
        self.app.log_manager.add_entry(
            "analyze",
            "success",
            {
                "file": self.file_path.get(),
                "suspicion_level": suspicion,
                "confidence": confidence,
                "tests_count": test_count,
                "analysis_time": analysis_time
            }
        )

    def display_comparison_results(self, results: dict):
        """Отображает детали первого файла и сводку сравнения со вторым."""
        first = results.get("file1", {})
        second = results.get("file2", {})
        if first.get("status") == "error" or second.get("status") == "error":
            errors = [item.get("message", "неизвестная ошибка") for item in (first, second)
                      if item.get("status") == "error"]
            messagebox.showerror("❌ Ошибка анализа", "\n".join(errors))
            self.status_label.config(text="❌ Не удалось сравнить файлы")
            return

        # Показываем полный отчёт по первому файлу (графики, тесты, экспорт).
        self.display_results(first)
        comparison = results.get("comparison", {})
        s1 = first.get("overall_suspicion", 0)
        s2 = second.get("overall_suspicion", 0)
        diff = comparison.get("suspicion_diff", s1 - s2)
        name1 = os.path.basename(self.file_path.get())
        name2 = os.path.basename(self.second_file_path.get())
        self.recommendations_text.config(state="normal")
        self.recommendations_text.insert(
            tk.END,
            f"\n📊 Сравнение файлов:\n"
            f"  1. {name1}: подозрительность {s1}%\n"
            f"  2. {name2}: подозрительность {s2}%\n"
            f"  Разница: {diff:+g} п.п.\n"
        )
        changed = sorted(
            ((name, value) for name, value in comparison.get("test_differences", {}).items()
             if value),
            key=lambda item: abs(item[1]), reverse=True
        )[:5]
        if changed:
            self.recommendations_text.insert(tk.END, "  Наибольшие расхождения по тестам:\n")
            for name, value in changed:
                display_name = {
                    'entropy': 'Энтропия', 'lsb_distribution': 'Распределение младших битов',
                    'lsb_chi_square': 'Парный χ²-тест LSB', 'rs_analysis': 'RS-анализ',
                    'pairwise_statistics': 'Статистика пар пикселей',
                    'block_entropy': 'Энтропия по блокам',
                    'pixel_correlation': 'Корреляция пикселей',
                    'gradient_analysis': 'Анализ градиентов',
                    'frequency_domain': 'Частотный спектр (DCT)',
                    'texture_analysis': 'Текстурные признаки (GLCM)',
                    'wavelet_analysis': 'Вейвлет-анализ', 'noise_pattern': 'Шумовой паттерн',
                    'histogram': 'Гистограммный анализ',
                    'color_correlation': 'Корреляция цветовых каналов',
                    'jpeg_artifacts': 'Артефакты JPEG', 'spectral_analysis': 'Спектральный анализ',
                }.get(name, name)
                self.recommendations_text.insert(tk.END, f"    • {display_name}: {value:+g} п.п.\n")
        self.recommendations_text.config(state="disabled")
        self.status_label.config(
            text=f"✅ Сравнение завершено: {s1}% против {s2}% (разница {diff:+g} п.п.)"
        )
        self.progress_var.set(100)
        self.app.log_manager.add_entry("compare", "success", {
            "file1": self.file_path.get(),
            "file2": self.second_file_path.get(),
            "suspicion1": s1,
            "suspicion2": s2,
            "suspicion_diff": diff,
        })

    def compare_results(self, results1: dict, results2: dict) -> dict:
        """Сравнивает результаты двух анализов"""
        comparison = {
            'suspicion_diff': results1.get('overall_suspicion', 0) - results2.get('overall_suspicion', 0),
            'test_differences': {}
        }

        tests1 = results1.get('tests', {})
        tests2 = results2.get('tests', {})

        for test_name in set(tests1.keys()) | set(tests2.keys()):
            if test_name in tests1 and test_name in tests2:
                suspicion1 = tests1[test_name].get('suspicion_level', 0)
                suspicion2 = tests2[test_name].get('suspicion_level', 0)
                comparison['test_differences'][test_name] = suspicion1 - suspicion2

        return comparison

    def create_visualizations(self, results: dict):
        """Создает расширенные визуализации результатов"""
        # Очищаем предыдущие графики
        self.current_plots = {}

        # Гистограмма
        self.create_histogram(results)

        # Анализ шума
        self.create_noise_analysis(results)

        # Статистика LSB
        self.create_lsb_statistics(results)

        # Корреляция пикселей
        self.create_correlation_plot(results)

        # Тепловая карта энтропии по блокам
        self.create_entropy_heatmap(results)

    def create_histogram(self, results: dict):
        """Создает интерактивную гистограмму распределения"""
        # Удаляем предыдущий график
        for widget in self.histogram_frame.winfo_children():
            widget.destroy()

        tests = results.get('tests', {})
        if 'histogram' not in tests:
            label = ttk.Label(
                self.histogram_frame,
                text="Нет данных для гистограммы",
                font=("Segoe UI", 10),
                style="Secondary.TLabel"
            )
            label.pack(padx=20, pady=20)
            return

        histogram_data = tests['histogram']['details'].get('histogram', [])
        if not histogram_data:
            label = ttk.Label(
                self.histogram_frame,
                text="Нет данных для гистограммы",
                font=("Segoe UI", 10),
                style="Secondary.TLabel"
            )
            label.pack(padx=20, pady=20)
            return

        # Создаем фигуру
        fig = Figure(figsize=(6, 4), dpi=100)
        ax = fig.add_subplot(111)

        # Рисуем гистограмму
        bars = ax.bar(range(256), histogram_data, color=self.colors["accent"], alpha=0.7, edgecolor='none')

        # Добавляем подписи осей
        ax.set_xlabel('Значение пикселя/сэмпла', color=self.colors["text"], fontsize=10)
        ax.set_ylabel('Частота', color=self.colors["text"], fontsize=10)
        ax.set_title('Гистограмма распределения значений',
                     color=self.colors["accent"], fontsize=12, fontweight='bold')

        # Добавляем сетку
        ax.grid(True, linestyle='--', alpha=0.3, color=self.colors["text_secondary"])

        # Настройка цветов фона
        fig.patch.set_facecolor(self.colors["card"])
        ax.set_facecolor(self.colors["card"])
        ax.tick_params(colors=self.colors["text"], labelsize=9)

        # Создаем canvas
        canvas = FigureCanvasTkAgg(fig, master=self.histogram_frame)
        canvas.draw()

        # Сохраняем график для экспорта
        self.current_plots['histogram'] = fig

        # Размещаем canvas
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Добавляем подпись с информацией
        stats = tests['histogram']['details']
        info_text = f"Пики: {stats['peaks_count']} | Провалы: {stats['valleys_count']} | Периодичность: {stats['periodicity_score']:.2f}"
        ttk.Label(
            self.histogram_frame,
            text=info_text,
            font=("Segoe UI", 8),
            style="Secondary.TLabel"
        ).pack(pady=(5, 0))

    def create_noise_analysis(self, results: dict):
        """Создает график анализа шума"""
        # Удаляем предыдущий график
        for widget in self.noise_frame.winfo_children():
            widget.destroy()

        tests = results.get('tests', {})
        if 'noise_pattern' not in tests:
            label = ttk.Label(
                self.noise_frame,
                text="Нет данных для анализа шума",
                font=("Segoe UI", 10),
                style="Secondary.TLabel"
            )
            label.pack(padx=20, pady=20)
            return

        noise_data = tests['noise_pattern']['details']
        std_dev = float(noise_data.get('std_deviation', 0.0) or 0.0)
        noise_values = np.asarray(noise_data.get('noise_map', []), dtype=np.float64).ravel()
        noise_values = noise_values[np.isfinite(noise_values)]

        if noise_values.size == 0 or not np.isfinite(std_dev) or std_dev <= 1e-12 or np.ptp(noise_values) <= 1e-12:
            self.current_plots.pop('noise', None)
            ttk.Label(
                self.noise_frame,
                text="Шум отсутствует или данных недостаточно (σ = 0): гистограмма не строится",
                font=("Segoe UI", 10),
                style="Secondary.TLabel"
            ).pack(padx=20, pady=20)
            return

        # Создаем фигуру
        fig = Figure(figsize=(6, 4), dpi=100)
        ax = fig.add_subplot(111)

        # Эмпирическая гистограмма фактических остатков (шум = изображение − blur).
        if noise_values.size > 300000:
            step = max(1, noise_values.size // 300000)
            histogram_values = noise_values[::step]
        else:
            histogram_values = noise_values
        ax.hist(histogram_values, bins=60, density=True, color=self.colors["accent"],
                alpha=0.45, edgecolor=self.colors["border"], linewidth=0.4,
                label='Фактические шумовые остатки')
        # Гауссиана в тех же единицах и на том же диапазоне — для сравнения.
        x = np.linspace(float(noise_values.min()), float(noise_values.max()), 240)
        y = np.exp(-0.5 * ((x - float(noise_data.get('mean', 0.0))) / std_dev) ** 2) / (std_dev * np.sqrt(2 * np.pi))
        ax.plot(x, y, color='#ff7b72', linewidth=2.0, label=f'Гауссиана (σ = {std_dev:.2f})')

        # Добавляем вертикальные линии для стандартных отклонений
        for i in range(1, 4):
            ax.axvline(i * std_dev, color='red', linestyle='--', alpha=0.3, linewidth=1)
            ax.axvline(-i * std_dev, color='red', linestyle='--', alpha=0.3, linewidth=1)

        # Добавляем подписи осей
        ax.set_xlabel('Амплитуда шумовых остатков (уровни яркости)', color=self.colors["text"], fontsize=10)
        ax.set_ylabel('Плотность вероятности', color=self.colors["text"], fontsize=10)
        ax.set_title(f'Анализ шумового распределения (σ = {std_dev:.2f})',
                     color=self.colors["accent"], fontsize=12, fontweight='bold')

        # Добавляем сетку
        ax.grid(True, linestyle='--', alpha=0.3, color=self.colors["text_secondary"])

        # Настройка цветов
        fig.patch.set_facecolor(self.colors["card"])
        ax.set_facecolor(self.colors["card"])
        ax.tick_params(colors=self.colors["text"], labelsize=9)

        # Добавляем легенду
        ax.legend(loc='upper right', fontsize=9)

        # Создаем canvas
        canvas = FigureCanvasTkAgg(fig, master=self.noise_frame)
        canvas.draw()

        # Сохраняем график для экспорта
        self.current_plots['noise'] = fig

        # Размещаем canvas
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Добавляем подпись
        skewness = noise_data.get('skewness', 0.0)
        kurtosis_val = noise_data.get('kurtosis', 0.0)
        info_text = f"σ: {std_dev:.2f} | Асимметрия: {skewness:.2f} | Эксцесс: {kurtosis_val:.2f}"
        ttk.Label(
            self.noise_frame,
            text=info_text,
            font=("Segoe UI", 8),
            style="Secondary.TLabel"
        ).pack(pady=(5, 0))

    def create_lsb_statistics(self, results: dict):
        """Создает интерактивную круговую диаграмму и график распределения младших битов"""
        # Удаляем предыдущий график
        for widget in self.stats_frame.winfo_children():
            widget.destroy()

        tests = results.get('tests', {})
        if 'lsb_distribution' not in tests:
            label = ttk.Label(
                self.stats_frame,
                text="Нет данных для статистики младших битов",
                font=("Segoe UI", 10),
                style="Secondary.TLabel"
            )
            label.pack(padx=20, pady=20)
            return

        lsb_data = tests['lsb_distribution']['details']
        zeros = lsb_data.get('zeros_count', 0)
        ones = lsb_data.get('ones_count', 0)
        total = zeros + ones

        if total == 0:
            label = ttk.Label(
                self.stats_frame,
                text="Нет данных для статистики",
                font=("Segoe UI", 10),
                style="Secondary.TLabel"
            )
            label.pack(padx=20, pady=20)
            return

        # Создаем фигуру с двумя подграфиками
        fig = Figure(figsize=(8, 6), dpi=100)
        gs = fig.add_gridspec(2, 1, height_ratios=[1.5, 1], hspace=0.3)

        # Верхний график: круговая диаграмма
        ax1 = fig.add_subplot(gs[0])
        labels = ['Нули (0)', 'Единицы (1)']
        sizes = [zeros, ones]
        colors_pie = ['#28a745', '#dc3545']  # Зеленый и красный для визуального контраста
        explode = (0.05, 0)  # Слегка выделяем сектор с нулями

        # Рисуем круговую диаграмму
        wedges, texts, autotexts = ax1.pie(
            sizes,
            labels=labels,
            colors=colors_pie,
            autopct=lambda pct: f'{pct:.1f}%\n({int(pct * total / 100)})',
            startangle=90,
            explode=explode,
            shadow=True,
            textprops={'color': 'white', 'fontsize': 11, 'weight': 'bold'}
        )

        # Добавляем заголовок
        balance = lsb_data.get('balance', 0.0)
        deviation = lsb_data.get('deviation', 0.0)
        ax1.set_title(f'Распределение младших битов\nБаланс: {balance:.3f} | Отклонение: {deviation:+.3f}',
                      color=self.colors["accent"], fontsize=12, fontweight='bold', pad=15)

        # Нижний график: гистограмма распределения по блокам (для изображений)
        ax2 = fig.add_subplot(gs[1])

        # Если есть данные о распределении по блокам (для изображений)
        if 'block_entropy' in tests and 'entropy_values' in tests['block_entropy']['details']:
            entropy_values = tests['block_entropy']['details']['entropy_values']
            # Анализируем распределение энтропии для оценки равномерности
            ax2.hist(entropy_values, bins=20, color=self.colors["accent"], alpha=0.7, edgecolor='white')
            ax2.set_xlabel('Энтропия блока', color=self.colors["text"], fontsize=9)
            ax2.set_ylabel('Количество блоков', color=self.colors["text"], fontsize=9)
            ax2.set_title('Распределение энтропии по блокам',
                          color=self.colors["accent"], fontsize=10, fontweight='bold')
            ax2.grid(True, linestyle='--', alpha=0.3, color=self.colors["text_secondary"])
            ax2.tick_params(colors=self.colors["text"], labelsize=8)
        else:
            # Альтернативный график: сравнение с идеальным распределением
            x = np.array([0, 1])
            observed = np.array([zeros / total, ones / total])
            ideal = np.array([0.5, 0.5])

            width = 0.35
            ax2.bar(x - width / 2, observed, width, label='Фактическое',
                    color=self.colors["accent"], alpha=0.8)
            ax2.bar(x + width / 2, ideal, width, label='Идеальное 50/50',
                    color=self.colors["warning"], alpha=0.8)

            ax2.set_xlabel('Значение бита', color=self.colors["text"], fontsize=9)
            ax2.set_ylabel('Доля', color=self.colors["text"], fontsize=9)
            ax2.set_title('Сравнение с идеальным распределением 50/50',
                          color=self.colors["accent"], fontsize=10, fontweight='bold')
            ax2.set_xticks(x)
            ax2.set_xticklabels(['0', '1'])
            ax2.legend(loc='upper right', fontsize=8,
                       facecolor=self.colors["card"], edgecolor=self.colors["border"])
            ax2.grid(True, linestyle='--', alpha=0.3, color=self.colors["text_secondary"], axis='y')
            ax2.tick_params(colors=self.colors["text"], labelsize=8)
            ax2.set_ylim(0, 1.0)

        # Настройка цветов фона
        fig.patch.set_facecolor(self.colors["card"])
        ax1.set_facecolor(self.colors["card"])
        ax2.set_facecolor(self.colors["card"])

        # Создаем canvas
        canvas = FigureCanvasTkAgg(fig, master=self.stats_frame)
        canvas.draw()

        # Сохраняем график для экспорта
        self.current_plots['lsb'] = fig

        # Размещаем canvas
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Добавляем интерактивность: отображение статистики при наведении (ИСПРАВЛЕНО: безопасная проверка индексов)
        def on_hover(event):
            if event.inaxes == ax1:
                # Безопасная проверка наличия клика внутри сектора
                for idx, wedge in enumerate(wedges):
                    if wedge.contains_point((event.x, event.y)):
                        percentage = sizes[idx] / total * 100 if total > 0 else 0
                        ax1.set_title(f'Распределение младших битов\n{labels[idx]}: {sizes[idx]} ({percentage:.1f}%)',
                                      color=self.colors["accent"], fontsize=12, fontweight='bold', pad=15)
                        canvas.draw()
                        break

        canvas.mpl_connect('motion_notify_event', on_hover)

    def create_correlation_plot(self, results: dict):
        """Создает расширенный график корреляции пикселей с векторным представлением"""
        # Удаляем предыдущий график
        for widget in self.correlation_frame.winfo_children():
            widget.destroy()

        tests = results.get('tests', {})
        if 'pixel_correlation' not in tests:
            label = ttk.Label(
                self.correlation_frame,
                text="Нет данных для анализа корреляции",
                font=("Segoe UI", 10),
                style="Secondary.TLabel"
            )
            label.pack(padx=20, pady=20)
            return

        corr_data = tests['pixel_correlation']['details']

        # Создаем фигуру с двумя подграфиками
        fig = Figure(figsize=(8, 6), dpi=100)
        gs = fig.add_gridspec(1, 2, width_ratios=[1, 1.2], wspace=0.3)

        # Левый график: столбчатая диаграмма корреляций
        ax1 = fig.add_subplot(gs[0])
        categories = ['Горизонтальная', 'Вертикальная', 'Диагональная', 'Средняя']
        values = [
            corr_data.get('horizontal_corr', 0.0),
            corr_data.get('vertical_corr', 0.0),
            corr_data.get('diagonal_corr', 0.0),
            corr_data.get('avg_corr', 0.0)
        ]

        # Определяем цвета в зависимости от значения корреляции
        colors_corr = []
        for v in values:
            if v > 0.8:
                colors_corr.append('#28a745')  # Зеленый - высокая корреляция
            elif v > 0.6:
                colors_corr.append('#ffc107')  # Желтый - средняя
            else:
                colors_corr.append('#dc3545')  # Красный - низкая

        # Рисуем столбчатую диаграмму
        bars = ax1.barh(categories, values, color=colors_corr, alpha=0.85, edgecolor='white', linewidth=1.5)

        # Добавляем вертикальные линии для порогов
        ax1.axvline(x=0.8, color='#28a745', linestyle='--', alpha=0.7, linewidth=2, label='Естественный порог (0.8)')
        ax1.axvline(x=0.6, color='#ffc107', linestyle='--', alpha=0.5, linewidth=1.5, label='Порог внимания (0.6)')

        # Добавляем числовые метки на столбцах
        for bar, value in zip(bars, values):
            width = bar.get_width()
            ax1.text(width + 0.02, bar.get_y() + bar.get_height() / 2,
                     f'{value:.3f}',
                     ha='left', va='center', fontsize=9, color=self.colors["text"], fontweight='bold')

        ax1.set_xlabel('Коэффициент корреляции', color=self.colors["text"], fontsize=10)
        ax1.set_title('Корреляция соседних пикселей',
                      color=self.colors["accent"], fontsize=12, fontweight='bold')
        ax1.set_xlim(-1.05, 1.05)
        ax1.grid(True, linestyle='--', alpha=0.3, color=self.colors["text_secondary"], axis='x')
        ax1.tick_params(colors=self.colors["text"], labelsize=9)
        ax1.legend(loc='lower right', fontsize=8, facecolor=self.colors["card"], edgecolor=self.colors["border"])

        # Правый график: векторное представление корреляции
        ax2 = fig.add_subplot(gs[1])

        # Создаем векторное представление для визуализации направлений корреляции
        angles = [0, np.pi / 2, np.pi / 4]  # Горизонтальное, вертикальное, диагональное
        # Сохраняем знак и реальный масштаб: отрицательная корреляция
        # направлена противоположно, а не превращается в положительную.
        correlations = [
            float(corr_data.get('horizontal_corr', 0.0) or 0.0),
            float(corr_data.get('vertical_corr', 0.0) or 0.0),
            float(corr_data.get('diagonal_corr', 0.0) or 0.0)
        ]

        # Рисуем векторы
        origin = np.array([[0, 0, 0], [0, 0, 0]])
        directions = np.array([
            [correlations[0], 0, correlations[2] * np.cos(np.pi / 4)],
            [0, correlations[1], correlations[2] * np.sin(np.pi / 4)]
        ])

        colors_vec = ['#17a2b8', '#6f42c1', '#fd7e14']
        labels_vec = ['Горизонтальная', 'Вертикальная', 'Диагональная']

        for i in range(3):
            ax2.arrow(0, 0, directions[0][i], directions[1][i],
                      head_width=0.05, head_length=0.05, fc=colors_vec[i], ec=colors_vec[i],
                      linewidth=2.5, alpha=0.9, length_includes_head=True)
            # Добавляем метку со знаком; у нулевого вектора — возле начала координат.
            text_x = directions[0][i] * 1.15 if abs(correlations[i]) > 1e-9 else 0.08
            text_y = directions[1][i] * 1.15 if abs(correlations[i]) > 1e-9 else 0.08 * (i + 1)
            ax2.text(text_x, text_y,
                     f'{labels_vec[i]}\n({correlations[i]:+.2f})',
                     fontsize=8, ha='center', va='center',
                     bbox=dict(boxstyle='round,pad=0.3', facecolor=colors_vec[i], alpha=0.3))

        ax2.set_xlim(-1.2, 1.2)
        ax2.set_ylim(-1.2, 1.2)
        ax2.set_aspect('equal')
        ax2.grid(True, linestyle='--', alpha=0.3, color=self.colors["text_secondary"])
        ax2.set_xlabel('X направление', color=self.colors["text"], fontsize=9)
        ax2.set_ylabel('Y направление', color=self.colors["text"], fontsize=9)
        ax2.set_title('Векторная карта корреляции',
                      color=self.colors["accent"], fontsize=12, fontweight='bold')
        ax2.tick_params(colors=self.colors["text"], labelsize=8)

        # Добавляем круговые направляющие
        circle1 = plt.Circle((0, 0), 0.5, color='gray', fill=False, linestyle='--', alpha=0.3)
        circle2 = plt.Circle((0, 0), 1.0, color='gray', fill=False, linestyle='--', alpha=0.3)
        ax2.add_patch(circle1)
        ax2.add_patch(circle2)

        # Настройка цветов фона
        fig.patch.set_facecolor(self.colors["card"])
        ax1.set_facecolor(self.colors["card"])
        ax2.set_facecolor(self.colors["card"])

        # Создаем canvas
        canvas = FigureCanvasTkAgg(fig, master=self.correlation_frame)
        canvas.draw()

        # Сохраняем график для экспорта
        self.current_plots['correlation'] = fig

        # Размещаем canvas
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

    def create_entropy_heatmap(self, results: dict):
        """Создает тепловую карту энтропии по блокам изображения"""
        # Удаляем предыдущий график
        for widget in self.entropy_frame.winfo_children():
            widget.destroy()

        tests = results.get('tests', {})
        if 'block_entropy' not in tests:
            label = ttk.Label(
                self.entropy_frame,
                text="Нет данных для тепловой карты энтропии",
                font=("Segoe UI", 10),
                style="Secondary.TLabel"
            )
            label.pack(padx=20, pady=20)
            return

        entropy_data = tests['block_entropy']['details']
        entropy_map = entropy_data.get('entropy_map', [])

        if not entropy_map or len(entropy_map) == 0:
            label = ttk.Label(
                self.entropy_frame,
                text="Недостаточно данных для построения тепловой карты",
                font=("Segoe UI", 10),
                style="Secondary.TLabel"
            )
            label.pack(padx=20, pady=20)
            return

        # Конвертируем в numpy массив
        entropy_array = np.array(entropy_map)

        # Создаем фигуру
        fig = Figure(figsize=(8, 6), dpi=100)
        ax = fig.add_subplot(111)

        # Рисуем тепловую карту
        im = ax.imshow(entropy_array, cmap='viridis', aspect='auto', interpolation='nearest')

        # Добавляем цветовую шкалу
        cbar = fig.colorbar(im, ax=ax, pad=0.02)
        cbar.set_label('Энтропия блока', color=self.colors["text"], fontsize=10)
        cbar.ax.tick_params(colors=self.colors["text"], labelsize=9)

        # Добавляем заголовок с метриками
        mean_entropy = entropy_data.get('mean_entropy', 0.0)
        std_entropy = entropy_data.get('std_entropy', 0.0)
        block_count = entropy_data.get('block_count', 0)
        suspicion = entropy_data.get('suspicion_level', 0)

        ax.set_title(f'Тепловая карта энтропии по блокам ({block_count} блоков)\n'
                     f'Средняя энтропия: {mean_entropy:.2f} | Стандартное отклонение: {std_entropy:.2f}',
                     color=self.colors["accent"], fontsize=12, fontweight='bold', pad=15)

        # Настройка осей
        ax.set_xlabel('Блоки по X', color=self.colors["text"], fontsize=10)
        ax.set_ylabel('Блоки по Y', color=self.colors["text"], fontsize=10)
        ax.tick_params(colors=self.colors["text"], labelsize=9)

        # Добавляем сетку для визуального разделения блоков
        ax.grid(False)  # Отключаем стандартную сетку
        # Рисуем линии между блоками
        for i in range(1, entropy_array.shape[0]):
            ax.axhline(i - 0.5, color='white', linestyle='-', linewidth=0.5, alpha=0.3)
        for j in range(1, entropy_array.shape[1]):
            ax.axvline(j - 0.5, color='white', linestyle='-', linewidth=0.5, alpha=0.3)

        # Настройка цветов фона
        fig.patch.set_facecolor(self.colors["card"])
        ax.set_facecolor(self.colors["card"])

        # Создаем canvas
        canvas = FigureCanvasTkAgg(fig, master=self.entropy_frame)
        canvas.draw()

        # Сохраняем график для экспорта
        self.current_plots['entropy_heatmap'] = fig

        # Размещаем canvas
        canvas.get_tk_widget().pack(fill=tk.BOTH, expand=True)

        # Добавляем подпись с интерпретацией
        interpretation = entropy_data.get('interpretation', 'N/A')
        info_text = f"Интерпретация: {interpretation} | Уровень подозрительности: {suspicion}%"
        ttk.Label(
            self.entropy_frame,
            text=info_text,
            font=("Segoe UI", 8),
            style="Secondary.TLabel"
        ).pack(pady=(5, 0))

    def filter_tests(self, event=None):
        """Фильтрует отображение тестов в таблице по уровню подозрительности"""
        filter_value = self.filter_var.get()

        # Сначала показываем все элементы
        for item in self.tests_tree.get_children():
            self.tests_tree.detach(item)

        # Затем добавляем только подходящие по фильтру
        for item_info in self.test_items:
            item = item_info['item']
            suspicion = item_info['suspicion']

            if filter_value == "Все тесты":
                self.tests_tree.reattach(item, '', 'end')
            elif filter_value == "Высокий риск (>70%)" and suspicion > 70:
                self.tests_tree.reattach(item, '', 'end')
            elif filter_value == "Средний риск (40-70%)" and 40 <= suspicion <= 70:
                self.tests_tree.reattach(item, '', 'end')
            elif filter_value == "Низкий риск (<40%)" and suspicion < 40:
                self.tests_tree.reattach(item, '', 'end')

    def refresh_tests_view(self):
        """Обновляет отображение таблицы тестов"""
        self.filter_tests()

    def sort_column(self, col, reverse):
        """Сортирует таблицу по указанному столбцу"""
        data = [(self.tests_tree.set(child, col), child) for child in self.tests_tree.get_children('')]

        # Специальная обработка для числовых столбцов
        if col == "Подозрительность":
            data.sort(key=lambda x: (int(x[0].replace('%', '')) if x[0].replace('%', '').isdigit() else 0, x[1]),
                      reverse=reverse)
        elif col == "Значение":
            data.sort(key=lambda x: (float(x[0]) if self._is_float(x[0]) else 0, x[1]), reverse=reverse)
        else:
            data.sort(key=lambda x: x[0].lower(), reverse=reverse)

        # Перераспределяем элементы
        for index, (val, child) in enumerate(data):
            self.tests_tree.move(child, '', index)

        # Меняем направление сортировки при следующем клике
        self.tests_tree.heading(col, command=lambda: self.sort_column(col, not reverse))

    def _is_float(self, value):
        """Проверяет, является ли строка числом с плавающей точкой"""
        try:
            float(value)
            return True
        except (ValueError, TypeError):
            return False

    def export_report(self, format_type: str):
        """Экспортирует отчет в выбранном формате"""
        if not self.analysis_results:
            messagebox.showwarning("⚠️ Предупреждение", "Нет результатов для экспорта")
            return

        # Определяем имя файла по умолчанию
        base_name = os.path.splitext(os.path.basename(self.file_path.get()))[0]
        timestamp = time.strftime("%Y%m%d_%H%M%S")

        if format_type == "all":
            # Экспорт во все форматы
            success_count = 0
            formats = [("html", "HTML отчет"), ("csv", "CSV таблица"), ("txt", "TXT отчет")]

            for fmt, desc in formats:
                try:
                    if self._export_single_format(fmt, base_name, timestamp):
                        success_count += 1
                except Exception as e:
                    self.app.log_manager.add_entry("export_analysis", "error",
                                                   {"format": fmt, "error": str(e)})

            if success_count == len(formats):
                messagebox.showinfo("✅ Успех", f"Отчеты успешно экспортированы во все {success_count} формата")
            else:
                messagebox.showwarning("⚠️ Частичный успех",
                                       f"Экспортировано {success_count} из {len(formats)} форматов")

            return

        # Экспорт в один формат
        try:
            if self._export_single_format(format_type, base_name, timestamp):
                messagebox.showinfo("✅ Успех", f"Отчет успешно экспортирован в формате {format_type.upper()}")
        except Exception as e:
            messagebox.showerror("❌ Ошибка", f"Не удалось экспортировать отчет:\n{str(e)}")
            self.app.log_manager.add_entry("export_analysis", "error",
                                           {"format": format_type, "error": str(e)})

    def _export_single_format(self, format_type: str, base_name: str, timestamp: str) -> bool:
        """Экспортирует отчет в один формат"""
        # Определяем расширение и фильтры
        extensions = {
            "html": ("html", "HTML файлы (*.html)"),
            "csv": ("csv", "CSV файлы (*.csv)"),
            "txt": ("txt", "Текстовые файлы (*.txt)")
        }

        if format_type not in extensions:
            raise ValueError(f"Неподдерживаемый формат: {format_type}")

        ext, file_desc = extensions[format_type]
        default_filename = f"stego_analysis_{base_name}_{timestamp}.{ext}"

        # Диалог сохранения файла
        file_path = filedialog.asksaveasfilename(
            title=f"Сохранить отчет как {format_type.upper()}",
            defaultextension=f".{ext}",
            filetypes=[(file_desc, f"*.{ext}"), ("Все файлы", "*.*")],
            initialdir=self.app.last_save_dir,
            initialfile=default_filename
        )

        if not file_path:
            return False

        # Выполняем экспорт в зависимости от формата
        success = False
        if format_type == "html":
            success = FileAnalyzer.export_report_html(self.analysis_results, file_path, self.file_path.get())
        elif format_type == "csv":
            success = FileAnalyzer.export_report_csv(self.analysis_results, file_path)
        elif format_type == "txt":
            success = FileAnalyzer.export_report_txt(self.analysis_results, file_path, self.file_path.get())

        if success:
            self.app.last_save_dir = os.path.dirname(file_path)
            self.app.log_manager.add_entry(
                "export_analysis",
                "success",
                {
                    "format": format_type,
                    "file": file_path,
                    "original_file": self.file_path.get(),
                    "suspicion_level": self.analysis_results.get('overall_suspicion', 0),
                    "tests_count": len(self.analysis_results.get('tests', {}))
                }
            )
            # Автоматически открываем HTML отчет в браузере
            if format_type == "html":
                webbrowser.open(f"file://{os.path.abspath(file_path)}")

        return success

    def save_current_plot(self):
        """Сохраняет текущий активный график в изображение"""
        # Определяем текущую активную вкладку визуализации
        try:
            current_tab = self.visualization_notebook.index(self.visualization_notebook.select())
        except tk.TclError:
            messagebox.showwarning("⚠️ Предупреждение", "Нет активной вкладки визуализации")
            return

        tab_names = ['histogram', 'noise', 'lsb', 'correlation', 'entropy_heatmap']

        if current_tab >= len(tab_names):
            messagebox.showwarning("⚠️ Предупреждение", "Нет активного графика для сохранения")
            return

        plot_key = tab_names[current_tab]
        if plot_key not in self.current_plots:
            messagebox.showwarning("⚠️ Предупреждение", "График не готов для сохранения")
            return

        # Диалог сохранения
        base_name = os.path.splitext(os.path.basename(self.file_path.get()))[0]
        timestamp = time.strftime("%Y%m%d_%H%M%S")
        default_filename = f"plot_{plot_key}_{base_name}_{timestamp}.png"

        file_path = filedialog.asksaveasfilename(
            title="Сохранить график как изображение",
            defaultextension=".png",
            filetypes=[
                ("PNG изображения", "*.png"),
                ("SVG вектор", "*.svg"),
                ("PDF документ", "*.pdf"),
                ("Все форматы", "*.*")
            ],
            initialdir=self.app.last_save_dir,
            initialfile=default_filename
        )

        if not file_path:
            return

        try:
            # Сохраняем график
            fig = self.current_plots[plot_key]
            fig.savefig(file_path, dpi=300, bbox_inches='tight', facecolor=fig.get_facecolor())

            self.app.last_save_dir = os.path.dirname(file_path)
            messagebox.showinfo("✅ Успех", f"График успешно сохранен:\n{file_path}")

            self.app.log_manager.add_entry(
                "export_plot",
                "success",
                {
                    "plot_type": plot_key,
                    "file": file_path,
                    "format": os.path.splitext(file_path)[1][1:]
                }
            )
        except Exception as e:
            messagebox.showerror("❌ Ошибка", f"Не удалось сохранить график:\n{str(e)}")
            self.app.log_manager.add_entry("export_plot", "error", {"error": str(e)})

    def export_button_state(self, enabled: bool):
        """Управляет состоянием кнопок экспорта (ИСПРАВЛЕНО: проверка существования export_frame)"""
        # Проверяем существование экспортируемого фрейма
        if not hasattr(self, 'export_frame') or self.export_frame is None:
            return

        state = "normal" if enabled else "disabled"
        for child in self.export_frame.winfo_children():
            if isinstance(child, ttk.Frame):
                for btn in child.winfo_children():
                    if isinstance(btn, ttk.Button):
                        btn.config(state=state)
            elif isinstance(child, ttk.Button):
                btn.config(state=state)

    def clear_results(self):
        """Полностью очищает все результаты анализа"""
        # Очищаем метаданные
        self.metadata_text.config(state='normal')
        self.metadata_text.delete("1.0", tk.END)
        self.metadata_text.config(state='disabled')

        # Сбрасываем индикатор подозрительности
        self.suspicion_label.config(text="-")
        self.suspicion_bar.config(value=0, style="TProgressbar")
        self.suspicion_text.config(text="Нет данных", foreground=self.colors["text_secondary"])
        self.confidence_label.config(text="Уверенность: -")

        # Очищаем таблицу тестов
        for item in self.tests_tree.get_children():
            self.tests_tree.delete(item)
        self.test_items = []

        # Очищаем рекомендации
        self.recommendations_text.config(state='normal')
        self.recommendations_text.delete("1.0", tk.END)
        self.recommendations_text.config(state='disabled')

        # Очищаем все визуализации
        for widget in self.histogram_frame.winfo_children():
            widget.destroy()
        for widget in self.noise_frame.winfo_children():
            widget.destroy()
        for widget in self.stats_frame.winfo_children():
            widget.destroy()
        for widget in self.correlation_frame.winfo_children():
            widget.destroy()
        for widget in self.entropy_frame.winfo_children():
            widget.destroy()

        # Очищаем хранилище графиков
        self.current_plots = {}

        # Сбрасываем результаты
        self.analysis_results = None

        # Обновляем статус
        self.status_label.config(text="✅ Готов к анализу")

        # Отключаем кнопки экспорта (ИСПРАВЛЕНО: безопасный вызов)
        if hasattr(self, 'export_frame') and self.export_frame is not None:
            self.export_button_state(False)

    def restore_buttons(self):
        """Восстанавливает состояние кнопок после завершения анализа"""
        # Callback из finally выполняется, пока рабочий поток ещё жив.
        # Не обнуляем ссылку преждевременно, иначе можно запустить второй
        # анализ параллельно; _analysis_active очистит её после выхода потока.
        self.analyze_button.config(state="normal")
        self.cancel_button.config(state="disabled")

    def cancel_analysis(self):
        """Отменяет текущий анализ"""
        if self.analysis_thread and self.analysis_thread.is_alive():
            self.cancel_event.set()
            self.status_label.config(text="⏳ Отмена анализа...")
            self.cancel_button.config(state="disabled")
            self.analyze_button.config(state="disabled")

    def display_error(self, message: str):
        """Отображает сообщение об ошибке с логированием"""
        messagebox.showerror("❌ Ошибка анализа", message)
        self.status_label.config(text=f"❌ Ошибка: {message[:50]}...")
        self.app.log_manager.add_entry("analysis_error", "error", {"message": message})

    def __del__(self):
        """Очистка ресурсов при удалении вкладки"""
        # Прерываем анализ при закрытии вкладки
        if hasattr(self, 'cancel_event') and self.cancel_event:
            self.cancel_event.set()
        # Очищаем графики
        if hasattr(self, 'current_plots'):
            self.current_plots.clear()


# ───────────────────────────────────────────────
# 🎨КЛАСС ПРОВЕРКИ ПАРОЛЯ
# ───────────────────────────────────────────────
def _user_data_directory() -> str:
    """Каталог приватных данных пользователя (не рядом с контейнерами)."""
    override = os.environ.get("OCCULTO_USER_DATA_DIR", "").strip()
    if override:
        directory = os.path.abspath(os.path.expanduser(override))
    elif sys.platform == "win32" and os.environ.get("LOCALAPPDATA"):
        directory = os.path.join(os.environ["LOCALAPPDATA"], "OccultoNG")
    else:
        directory = os.path.join(os.path.expanduser("~"), ".occultong")
    os.makedirs(directory, exist_ok=True)
    return directory


def _secure_temp_directory() -> str:
    """Отдельный каталог для извлечённых бинарных данных."""
    directory = os.path.join(_user_data_directory(), "tmp")
    os.makedirs(directory, exist_ok=True)
    return directory


def _cleanup_stale_temp_files(max_age_seconds: int = 24 * 60 * 60) -> None:
    """Удаляет только старые файлы из собственного temp-каталога."""
    try:
        cutoff = time.time() - max(0, int(max_age_seconds))
        with os.scandir(_secure_temp_directory()) as entries:
            for entry in entries:
                try:
                    if entry.is_file(follow_symlinks=False) and entry.stat(follow_symlinks=False).st_mtime < cutoff:
                        os.unlink(entry.path)
                except OSError:
                    continue
    except OSError:
        pass


def _password_file_path() -> str:
    """Путь к хешу входа в каталоге данных пользователя, а не рядом с контейнерами."""
    directory = _user_data_directory()
    return os.path.join(directory, "password_pro.json")


PASSWORD_FILE = _password_file_path()
PASSWORD_HASH_ITERATIONS = 600_000


def hash_password(password: str, salt: bytes = None, iterations: int = PASSWORD_HASH_ITERATIONS):
    if not isinstance(password, str):
        raise TypeError("Пароль должен быть строкой")
    if salt is None:
        salt = secrets.token_bytes(16)
    pwd_hash = hashlib.pbkdf2_hmac(
        'sha256',
        password.encode('utf-8'),
        salt,
        int(iterations)
    )
    return base64.b64encode(salt).decode('utf-8'), base64.b64encode(pwd_hash).decode('utf-8')


def save_password(salt_b64, pwd_hash_b64, iterations: int = PASSWORD_HASH_ITERATIONS):
    """Атомарная запись хеша входа; сам пароль на диск не записывается."""
    global PASSWORD_FILE
    if not os.path.isabs(PASSWORD_FILE):
        PASSWORD_FILE = os.path.abspath(PASSWORD_FILE)
    target = os.path.abspath(PASSWORD_FILE)
    os.makedirs(os.path.dirname(target), exist_ok=True)
    temp_path = f"{target}.{secrets.token_hex(8)}.tmp"
    record = {"salt": salt_b64, "hash": pwd_hash_b64, "iterations": int(iterations), "kdf": "pbkdf2-hmac-sha256"}
    try:
        with open(temp_path, "x", encoding="utf-8") as f:
            json.dump(record, f)
            f.flush()
            try:
                os.fsync(f.fileno())
            except OSError:
                pass
        os.replace(temp_path, target)
        try:
            os.chmod(target, 0o600)
        except OSError:
            pass
    finally:
        try:
            if os.path.exists(temp_path):
                os.unlink(temp_path)
        except OSError:
            pass


def load_password():
    if not os.path.exists(PASSWORD_FILE):
        return None
    with open(PASSWORD_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
    return data["salt"], data["hash"]


def _load_password_iterations() -> int:
    """Старые файлы без поля iterations использовали 100 000 итераций."""
    try:
        with open(PASSWORD_FILE, "r", encoding="utf-8") as f:
            value = int(json.load(f).get("iterations", 100_000))
        return value if 1_000 <= value <= 10_000_000 else 100_000
    except (OSError, ValueError, TypeError, AttributeError):
        return 100_000


class ModernPasswordDialog:
    """
    Современное окно ввода пароля с Material Design интерфейсом
    Особенности:
    - Кнопка показа/скрытия пароля
    - Эффекты наведения и анимации
    - Индикатор загрузки
    - Адаптация к теме приложения
    - Центрирование на экране
    """

    def __init__(self, root, theme_colors):
        self.root = root
        self.colors = theme_colors
        self.password_correct = False
        self._checking = False
        self._closed = False
        self._after_ids = set()
        # Создаем модальное окно
        self.dialog = tk.Toplevel(root)
        self.dialog.title("🔐 Аутентификация")
        self.dialog.geometry("420x380")
        self.dialog.resizable(False, False)
        self.dialog.configure(bg=self.colors["bg"])
        # Центрирование окна
        self.center_window()
        # Установка протокола закрытия
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_close)
        # Переменные (ИНИЦИАЛИЗИРУЕМ ДО ВЫЗОВА setup_ui)
        self.password_var = tk.StringVar()
        self.show_password = tk.BooleanVar(value=False)
        # Создание интерфейса
        self.setup_ui()
        # Связывание событий
        self.bind_events()
        # Модальность
        self.dialog.transient(root)
        self.dialog.grab_set()
        self.dialog.focus_set()
        # Ожидание закрытия окна
        root.wait_window(self.dialog)

    def center_window(self):
        """Центрирует окно на экране"""
        self.dialog.update_idletasks()
        x = (self.dialog.winfo_screenwidth() // 2) - (420 // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (380 // 2)
        self.dialog.geometry(f"420x380+{x}+{y}")

    def setup_ui(self):
        """Создает современный пользовательский интерфейс"""
        # Основной контейнер с отступами
        main_frame = tk.Frame(
            self.dialog,
            bg=self.colors["bg"],
            padx=30,
            pady=25
        )
        main_frame.pack(fill="both", expand=True)

        # Заголовок с иконкой
        header_frame = tk.Frame(main_frame, bg=self.colors["bg"])
        header_frame.pack(fill="x", pady=(0, 25))

        # Иконка безопасности
        icon_label = tk.Label(
            header_frame,
            text="🛡️",
            font=("Segoe UI", 28),
            bg=self.colors["bg"],
            fg=self.colors["accent"]
        )
        icon_label.pack(pady=(0, 12))

        # Заголовок
        title_label = tk.Label(
            header_frame,
            text="ØccultoNG Pro • Безопасный вход",
            font=("Segoe UI", 17, "bold"),
            bg=self.colors["bg"],
            fg=self.colors["text"]
        )
        title_label.pack()

        # Подзаголовок
        subtitle_label = tk.Label(
            header_frame,
            text="Введите пароль для доступа к профессиональному стеганографическому инструменту",
            font=("Segoe UI", 10),
            bg=self.colors["bg"],
            fg=self.colors["text_secondary"],
            wraplength=360,
            justify="center"
        )
        subtitle_label.pack(pady=(6, 0))

        # Контейнер для поля ввода пароля
        password_frame = tk.Frame(main_frame, bg=self.colors["bg"])
        password_frame.pack(fill="x", pady=(0, 20))

        # Лейбл для поля пароля
        password_label = tk.Label(
            password_frame,
            text="🔒 Пароль:",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["bg"],
            fg=self.colors["text"]
        )
        password_label.pack(anchor="w", pady=(0, 8))

        # Контейнер для поля ввода и кнопки показа пароля
        self.input_container = tk.Frame(
            password_frame,
            bg=self.colors["card"],
            relief="flat",
            bd=2,
            highlightbackground=self.colors["border"],
            highlightthickness=2
        )
        self.input_container.pack(fill="x", pady=(0, 5))

        # Поле ввода пароля
        self.password_entry = tk.Entry(
            self.input_container,
            textvariable=self.password_var,
            font=("Segoe UI", 13),
            bg=self.colors["card"],
            fg=self.colors["text"],
            insertbackground=self.colors["text"],
            selectbackground=self.colors["accent"],
            selectforeground="white",
            relief="flat",
            bd=0,
            show="●"
        )
        self.password_entry.pack(side="left", fill="x", expand=True, padx=15, pady=15)

        # Кнопка показа/скрытия пароля
        self.toggle_button = tk.Button(
            self.input_container,
            text="👁️",
            font=("Segoe UI", 14),
            bg=self.colors["card"],
            fg=self.colors["text_secondary"],
            activebackground=self.colors["highlight"],
            activeforeground=self.colors["text"],
            relief="flat",
            bd=0,
            cursor="hand2",
            width=3,
            command=self.toggle_password_visibility
        )
        self.toggle_button.pack(side="right", padx=(0, 10))

        # Дополнительная информация
        info_frame = tk.Frame(main_frame, bg=self.colors["bg"])
        info_frame.pack(fill="x", pady=(0, 20))

        info_label = tk.Label(
            info_frame,
            text="ℹ️ Первый запуск: пароль будет установлен как основной 🔒 Последующие запуски: введите установленный пароль",
            font=("Segoe UI", 9),
            bg=self.colors["bg"],
            fg=self.colors["text_secondary"],
            justify="left",
            wraplength=360
        )
        info_label.pack(anchor="w")

        # Контейнер для сообщений об ошибках
        self.error_frame = tk.Frame(password_frame, bg=self.colors["bg"])
        self.error_frame.pack(fill="x", pady=(5, 0))
        self.error_label = tk.Label(
            self.error_frame,
            text="",
            font=("Segoe UI", 9),
            bg=self.colors["bg"],
            fg=self.colors["error"],
            wraplength=360,
            justify="left"
        )
        self.error_label.pack(anchor="w")

        # Контейнер для кнопок
        button_frame = tk.Frame(main_frame, bg=self.colors["bg"])
        button_frame.pack(fill="x", pady=(15, 0))

        # Кнопка отмены
        self.cancel_button = tk.Button(
            button_frame,
            text="❌ Отмена",
            font=("Segoe UI", 11),
            bg=self.colors["secondary"],
            fg=self.colors["text"],
            activebackground=self.colors["highlight"],
            activeforeground=self.colors["text"],
            relief="flat",
            bd=0,
            padx=22,
            pady=12,
            cursor="hand2",
            command=self.on_close
        )
        self.cancel_button.pack(side="left")

        # Кнопка входа
        self.login_button = tk.Button(
            button_frame,
            text="🔓 Войти",
            font=("Segoe UI", 11, "bold"),
            bg=self.colors["accent"],
            fg="white",
            activebackground=self.colors["accent_hover"],
            activeforeground="white",
            relief="flat",
            bd=0,
            padx=28,
            pady=12,
            cursor="hand2",
            command=self.check_password
        )
        self.login_button.pack(side="right")

        # Добавляем эффекты наведения для кнопок
        self.add_hover_effects()

    def add_hover_effects(self):
        """Добавляет эффекты наведения для кнопок и полей ввода"""

        # Эффекты для кнопки входа
        def on_login_enter(e):
            self.login_button.config(bg=self.colors["accent_hover"])

        def on_login_leave(e):
            self.login_button.config(bg=self.colors["accent"])

        self.login_button.bind("<Enter>", on_login_enter)
        self.login_button.bind("<Leave>", on_login_leave)

        # Эффекты для кнопки отмены
        def on_cancel_enter(e):
            self.cancel_button.config(bg=self.colors["highlight"])

        def on_cancel_leave(e):
            self.cancel_button.config(bg=self.colors["secondary"])

        self.cancel_button.bind("<Enter>", on_cancel_enter)
        self.cancel_button.bind("<Leave>", on_cancel_leave)

        # Эффекты для кнопки показа пароля
        def on_toggle_enter(e):
            self.toggle_button.config(bg=self.colors["highlight"])

        def on_toggle_leave(e):
            self.toggle_button.config(bg=self.colors["card"])

        self.toggle_button.bind("<Enter>", on_toggle_enter)
        self.toggle_button.bind("<Leave>", on_toggle_leave)

        # Эффекты фокуса для поля ввода
        def on_entry_focus_in(e):
            self.input_container.config(highlightbackground=self.colors["accent"])

        def on_entry_focus_out(e):
            self.input_container.config(highlightbackground=self.colors["border"])

        self.password_entry.bind("<FocusIn>", on_entry_focus_in)
        self.password_entry.bind("<FocusOut>", on_entry_focus_out)

    def _schedule(self, delay, callback):
        """Планирует callback, который отменяется при закрытии окна."""
        holder = {}

        def run():
            self._after_ids.discard(holder.get("id"))
            if self._closed:
                return
            try:
                if self.dialog.winfo_exists():
                    callback()
            except tk.TclError:
                pass

        after_id = self.dialog.after(delay, run)
        holder["id"] = after_id
        self._after_ids.add(after_id)
        return after_id

    def _finish_success(self):
        self._closed = True
        for after_id in list(self._after_ids):
            try:
                self.dialog.after_cancel(after_id)
            except tk.TclError:
                pass
        self._after_ids.clear()
        try:
            self.dialog.destroy()
        except tk.TclError:
            pass

    def bind_events(self):
        """Связывает события клавиатуры"""
        self.dialog.bind("<Return>", lambda e: self.check_password())
        self.dialog.bind("<Escape>", lambda e: self.on_close())
        # Фокус на поле ввода
        self._schedule(150, self.password_entry.focus_set)

    def toggle_password_visibility(self):
        """Переключает видимость пароля"""
        if self.show_password.get():
            self.password_entry.config(show="")
            self.toggle_button.config(text="🙈")
            self.show_password.set(False)
        else:
            self.password_entry.config(show="●")
            self.toggle_button.config(text="👁️")
            self.show_password.set(True)

    def show_error(self, message):
        """Показывает сообщение об ошибке с анимацией"""
        self.error_label.config(text=message)
        # Анимация встряхивания окна
        self.shake_window()
        # Подсветка поля ввода красным
        original_color = self.input_container.cget("highlightbackground")
        self.input_container.config(highlightbackground=self.colors["error"])
        # Возврат к исходному цвету через 1.5 секунды
        self._schedule(1500, lambda: self.input_container.config(highlightbackground=original_color))

    def shake_window(self):
        """Анимация встряхивания окна"""
        original_x = self.dialog.winfo_x()

        def shake_step(step, direction):
            if step > 0:
                offset = 6 * direction
                self.dialog.geometry(f"+{original_x + offset}+{self.dialog.winfo_y()}")
                self._schedule(60, lambda: shake_step(step - 1, -direction))
            else:
                self.dialog.geometry(f"+{original_x}+{self.dialog.winfo_y()}")

        shake_step(5, 1)

    def clear_error(self):
        """Очищает сообщение об ошибке"""
        self.error_label.config(text="")

    def check_password(self):
        """Проверяет введенный пароль"""
        if self._checking:
            return
        # Не используем strip(): пробелы могут быть частью пароля.
        entered = self.password_var.get()
        if not entered:
            self.show_error("⚠️ Пожалуйста, введите пароль")
            return
        if len(entered) < 3:
            self.show_error("⚠️ Пароль должен содержать минимум 3 символа")
            return
        self.clear_error()
        self._checking = True
        # Показываем индикатор загрузки
        self.show_loading()
        # Имитируем небольшую задержку для проверки пароля (для плавности UX)
        self._schedule(350, lambda: self.verify_password(entered))

    def show_loading(self):
        """Показывает индикатор загрузки"""
        self.login_button.config(
            text="⏳ Проверка...",
            state="disabled"
        )
        self.password_entry.config(state="disabled")
        self.toggle_button.config(state="disabled")

    def hide_loading(self):
        """Скрывает индикатор загрузки"""
        self._checking = False
        self.login_button.config(
            text="🔓 Войти",
            state="normal"
        )
        self.password_entry.config(state="normal")
        self.toggle_button.config(state="normal")

    def verify_password(self, entered):
        """Проверяет пароль"""
        try:
            stored = load_password()
            if stored is None:
                # Первый запуск - сохраняем пароль
                if not isinstance(entered, str) or len(entered) < 8:
                    self.hide_loading()
                    self.show_error("❌ Пароль входа должен содержать минимум 8 символов.")
                    return
                salt_b64, pwd_hash_b64 = hash_password(entered)
                save_password(salt_b64, pwd_hash_b64)
                self.password_correct = True
                self.show_success("✅ Пароль установлен успешно!")
                self._schedule(1200, self._finish_success)
            else:
                # Проверяем существующий пароль
                salt_b64, pwd_hash_b64 = stored
                salt = base64.b64decode(salt_b64)
                old_iterations = _load_password_iterations()
                _, entered_hash_b64 = hash_password(entered, salt, old_iterations)
                stored_hash = base64.b64decode(pwd_hash_b64)
                entered_hash = base64.b64decode(entered_hash_b64)
                if secrets.compare_digest(entered_hash, stored_hash):
                    if old_iterations < PASSWORD_HASH_ITERATIONS:
                        new_salt, new_hash = hash_password(entered)
                        save_password(new_salt, new_hash)
                    self.password_correct = True
                    self.show_success("✅ Добро пожаловать в ØccultoNG Pro!")
                    self._schedule(900, self._finish_success)
                else:
                    self.hide_loading()
                    self.show_error("❌ Неверный пароль. Попробуйте еще раз.")
                    self.password_var.set("")
                    self._schedule(100, self.password_entry.focus_set)
        except Exception as e:
            self.hide_loading()
            self.show_error(f"❌ Ошибка: {str(e)}")

    def show_success(self, message):
        """Показывает сообщение об успехе"""
        self.error_label.config(text=message, fg=self.colors["success"])

    def on_close(self):
        """Обработчик закрытия окна"""
        self.password_correct = False
        self._finish_success()


# ───────────────────────────────────────────────
# 🎯 ГЛОБАЛЬНЫЕ КОНСТАНТЫ ДЛЯ ЗАГОЛОВКОВ
# ───────────────────────────────────────────────
MAGIC_BYTES = b'ONG'  # OccultoNG
HEADER_MAGIC_LEN = len(MAGIC_BYTES)
HEADER_CHECKSUM_LEN = 4  # CRC32
HEADER_DATALEN_LEN = 4  # Длина данных
HEADER_FULL_LEN = HEADER_MAGIC_LEN + HEADER_CHECKSUM_LEN + HEADER_DATALEN_LEN


# Функция-помощник для генерации RNG
def _generate_rng(password: str, method: str) -> np.random.Generator:
    """Генерирует отдельный rng для каждого метода."""
    seed_str = f"{password}{method}".encode()
    key = hashlib.sha256(seed_str).digest()
    return np.random.default_rng(np.frombuffer(key, dtype=np.uint64))


# ───────────────────────────────────────────────
# 🧠 КЛАСС СТЕГО-МЕТОДОВ
# ───────────────────────────────────────────────
class AdvancedStego:
    SECURE_MAGIC = b"ONG2"
    SECURE_SALT_LEN = 16
    SECURE_NONCE_LEN = 12
    SECURE_TAG_LEN = 16
    SECURE_KDF_ITERATIONS = 300_000
    SECURE_OVERHEAD = 4 + SECURE_SALT_LEN + SECURE_NONCE_LEN + SECURE_TAG_LEN

    @staticmethod
    def _require_password(password: str) -> None:
        if not isinstance(password, str) or not password:
            raise ValueError("Для стеганографии необходим непустой пароль")

    @staticmethod
    def _secure_pack(data: bytes, password: str, method: str) -> bytes:
        """AES-256-GCM + PBKDF2; метод привязан к AAD и не может быть подменён."""
        AdvancedStego._require_password(password)
        if not isinstance(data, (bytes, bytearray)) or not data:
            raise ValueError("Секретное сообщение не может быть пустым")
        salt = get_random_bytes(AdvancedStego.SECURE_SALT_LEN)
        nonce = get_random_bytes(AdvancedStego.SECURE_NONCE_LEN)
        key = PBKDF2(password.encode("utf-8"), salt, dkLen=32,
                     count=AdvancedStego.SECURE_KDF_ITERATIONS, hmac_hash_module=SHA256)
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        cipher.update(AdvancedStego.SECURE_MAGIC + method.encode("utf-8"))
        ciphertext, tag = cipher.encrypt_and_digest(bytes(data))
        return AdvancedStego.SECURE_MAGIC + salt + nonce + ciphertext + tag

    @staticmethod
    def _secure_unpack(blob: bytes, password: str, method: str) -> bytes:
        """Расшифровать ONG2; при неверном пароле/изменении не раскрывать детали."""
        if not isinstance(password, str) or not password:
            raise ValueError("Не удалось расшифровать данные: неверный пароль или повреждение")
        if not isinstance(blob, (bytes, bytearray)) or len(blob) < AdvancedStego.SECURE_OVERHEAD + 1:
            raise ValueError("Повреждённый контейнер ONG2")
        if blob[:4] != AdvancedStego.SECURE_MAGIC:
            raise ValueError("Неподдерживаемая версия защищённого контейнера")
        salt_start = 4
        nonce_start = salt_start + AdvancedStego.SECURE_SALT_LEN
        cipher_start = nonce_start + AdvancedStego.SECURE_NONCE_LEN
        salt = blob[salt_start:nonce_start]
        nonce = blob[nonce_start:cipher_start]
        ciphertext = blob[cipher_start:-AdvancedStego.SECURE_TAG_LEN]
        tag = blob[-AdvancedStego.SECURE_TAG_LEN:]
        key = PBKDF2(password.encode("utf-8"), salt, dkLen=32,
                     count=AdvancedStego.SECURE_KDF_ITERATIONS, hmac_hash_module=SHA256)
        cipher = AES.new(key, AES.MODE_GCM, nonce=nonce)
        cipher.update(AdvancedStego.SECURE_MAGIC + method.encode("utf-8"))
        try:
            return cipher.decrypt_and_verify(ciphertext, tag)
        except (ValueError, KeyError):
            raise ValueError("Не удалось расшифровать данные: неверный пароль или повреждение")

    @staticmethod
    def _pack_secure(data: bytes, password: str, method: str) -> bytes:
        """Внешний совместимый заголовок ONG + аутентифицированный контейнер ONG2."""
        secured = AdvancedStego._secure_pack(data, password, method)
        return AdvancedStego._pack_data_with_header(secured)

    @staticmethod
    def _unpack_secure(full_bytes: bytes, password: str, method: str) -> bytes:
        payload = AdvancedStego._unpack_data_with_header(full_bytes)
        if payload[:4] != AdvancedStego.SECURE_MAGIC:
            raise ValueError(
                "Устаревший неаутентифицированный стего-контейнер не принимается; "
                "повторно скройте сообщение в новой версии"
            )
        return AdvancedStego._secure_unpack(payload, password, method)

    @staticmethod
    def _pack_data_with_header(data: bytes) -> bytes:
        checksum = zlib.crc32(data).to_bytes(HEADER_CHECKSUM_LEN, 'big')
        data_len = len(data).to_bytes(HEADER_DATALEN_LEN, 'big')
        return MAGIC_BYTES + checksum + data_len + data

    @staticmethod
    def _unpack_data_with_header(full_bytes: bytes) -> bytes:
        if len(full_bytes) < HEADER_FULL_LEN:
            raise ValueError("Недостаточно данных для заголовка.")
        magic = full_bytes[:HEADER_MAGIC_LEN]
        if magic != MAGIC_BYTES:
            raise ValueError("Неверные магические байты. Данные не найдены или повреждены.")
        header_end = HEADER_MAGIC_LEN + HEADER_CHECKSUM_LEN + HEADER_DATALEN_LEN
        stored_checksum = int.from_bytes(full_bytes[HEADER_MAGIC_LEN:HEADER_MAGIC_LEN + HEADER_CHECKSUM_LEN], 'big')
        data_len = int.from_bytes(full_bytes[HEADER_MAGIC_LEN + HEADER_CHECKSUM_LEN:header_end], 'big')
        data_start, data_end = header_end, header_end + data_len
        if len(full_bytes) < data_end:
            raise ValueError("Данные обрезаны, фактическая длина меньше заявленной в заголовке.")
        data = full_bytes[data_start:data_end]
        calculated_checksum = zlib.crc32(data)
        if calculated_checksum != stored_checksum:
            raise ValueError("Ошибка контрольной суммы. Данные повреждены.")
        return data

    @staticmethod
    def _embed_with_parity(pixel_value: int, bit_to_embed: int) -> int:
        if (pixel_value % 2) != bit_to_embed:
            return pixel_value - 1 if pixel_value % 2 != 0 and pixel_value > 0 else pixel_value + 1
        return pixel_value

    @staticmethod
    @numba.jit(nopython=True)
    def _embed_bits_numba(pixels_flat, indices, bits):
        """
        Компилируемая Numba-функция для быстрой вставки битов.
        Заменяет медленный Python-цикл.
        """
        for i in range(len(indices)):
            idx = indices[i]
            bit_to_embed = bits[i]
            pixel_val = pixels_flat[idx]
            # Логика _embed_with_parity
            if (pixel_val % 2) != bit_to_embed:
                if pixel_val > 0 and (pixel_val % 2) != 0:
                    pixels_flat[idx] -= 1
                elif pixel_val < 255:
                    pixels_flat[idx] += 1
                else:  # Если pixel_val == 255
                    pixels_flat[idx] -= 1
        return pixels_flat

    # Numba-функция для AELSB
    @staticmethod
    @numba.jit(nopython=True)
    def _embed_bits_aelsb_numba(pixels_flat_rgb, pixel_indices, channel_indices, data_bits):
        """
        Компилируемая Numba-функция для быстрой вставки битов в AELSB.
        """
        for i in range(len(pixel_indices)):
            pixel_idx = pixel_indices[i]
            channel = channel_indices[i]
            bit = data_bits[i]
            pixel_val = pixels_flat_rgb[pixel_idx, channel]
            if (pixel_val % 2) != bit:
                if pixel_val > 0 and (pixel_val % 2) != 0:
                    pixels_flat_rgb[pixel_idx, channel] -= 1
                elif pixel_val < 255:
                    pixels_flat_rgb[pixel_idx, channel] += 1
                else:
                    pixels_flat_rgb[pixel_idx, channel] -= 1

    # ---------- LSB (Максимальная вместимость) ----------
    @staticmethod
    def hide_lsb(container_path: str, data: bytes, password: str, output_path: str,
                 progress_callback=None, cancel_event=None):
        with Image.open(container_path) as img:
            if img.mode not in ('RGB', 'RGBA'):
                img = img.convert('RGB')
            pixels = np.array(img, dtype=np.uint8)
        height, width = pixels.shape[:2]
        full_data = AdvancedStego._pack_secure(data, password, "lsb")
        total_bits_needed = len(full_data) * 8
        available_bits = height * width * 3
        if total_bits_needed > available_bits:
            raise ValueError(f"Данные слишком велики для изображения. Максимум: {available_bits // 8} байт")
        if cancel_event and cancel_event.is_set():
            raise InterruptedError("Операция отменена пользователем")
        data_bits = np.unpackbits(np.frombuffer(full_data, dtype=np.uint8))
        # Меняем только младшие биты RGB; альфа-канал RGBA остаётся нетронутым.
        rgb = pixels[:, :, :3].reshape(-1).copy()
        rgb[:total_bits_needed] = (rgb[:total_bits_needed] & 0xFE) | data_bits
        pixels[:, :, :3] = rgb.reshape(height, width, 3)
        if progress_callback:
            progress_callback(100.0)
        Image.fromarray(pixels).save(output_path, format='PNG', optimize=True)

    @staticmethod
    def extract_lsb(image_path: str, password: str, progress_callback=None, cancel_event=None) -> bytes:
        with Image.open(image_path) as img:
            pixels = np.array(img.convert('RGB'), dtype=np.uint8)
        pixels_flat = pixels.reshape(-1)
        header_bits_needed = HEADER_FULL_LEN * 8
        if pixels_flat.size < header_bits_needed:
            raise ValueError("Недостаточно данных для заголовка.")
        header_bytes = np.packbits(pixels_flat[:header_bits_needed] & 1).tobytes()
        if header_bytes[:HEADER_MAGIC_LEN] != MAGIC_BYTES:
            raise ValueError("Магические байты не найдены.")
        data_len = int.from_bytes(header_bytes[HEADER_MAGIC_LEN + HEADER_CHECKSUM_LEN:HEADER_FULL_LEN], 'big')
        if not (0 <= data_len <= (pixels_flat.size // 8)):
            raise ValueError("Некорректная длина данных в заголовке.")
        total_bits_to_extract = (HEADER_FULL_LEN + data_len) * 8
        if pixels_flat.size < total_bits_to_extract:
            raise ValueError("Недостаточно данных для извлечения полного сообщения.")
        full_bytes = np.packbits(pixels_flat[:total_bits_to_extract] & 1).tobytes()
        if progress_callback:
            progress_callback(100.0)
        return AdvancedStego._unpack_secure(full_bytes, password, "lsb")

    @staticmethod
    def inspect_lsb(image_path: str):
        """Проверяет заголовок LSB без пароля; возвращает размер шифртекста или None."""
        try:
            with Image.open(image_path) as img:
                pixels_flat = np.array(img.convert('RGB'), dtype=np.uint8).reshape(-1)
            header_bits = HEADER_FULL_LEN * 8
            if pixels_flat.size < header_bits:
                return None
            header = np.packbits(pixels_flat[:header_bits] & 1).tobytes()
            if header[:HEADER_MAGIC_LEN] != MAGIC_BYTES:
                return None
            data_len = int.from_bytes(
                header[HEADER_MAGIC_LEN + HEADER_CHECKSUM_LEN:HEADER_FULL_LEN], 'big'
            )
            total_bits = (HEADER_FULL_LEN + data_len) * 8
            if not (0 < data_len <= pixels_flat.size // 8) or total_bits > pixels_flat.size:
                return None
            full_bytes = np.packbits(pixels_flat[:total_bits] & 1).tobytes()
            payload = AdvancedStego._unpack_data_with_header(full_bytes)
            if payload[:4] != AdvancedStego.SECURE_MAGIC or len(payload) <= AdvancedStego.SECURE_OVERHEAD:
                return None
            return len(payload) - AdvancedStego.SECURE_OVERHEAD
        except (OSError, ValueError, IndexError):
            return None

    # ---------- Adaptive-Noise ----------
    @staticmethod
    def hide_noise(container_path: str, data: bytes, password: str, output_path: str,
                   progress_callback=None, cancel_event=None):
        AdvancedStego._require_password(password)
        rng = _generate_rng(password, "noise")
        with Image.open(container_path) as img:
            pixels = np.array(img.convert('RGB'), dtype=np.uint8)
        full_data = AdvancedStego._pack_secure(data, password, "noise")
        total_bits_needed = len(full_data) * 8
        if total_bits_needed > pixels.size:
            raise ValueError("Данные слишком велики для этого изображения.")
        if cancel_event and cancel_event.is_set():
            raise InterruptedError("Операция отменена пользователем")
        data_bits = np.unpackbits(np.frombuffer(full_data, dtype=np.uint8))
        indices = np.arange(pixels.size)
        rng.shuffle(indices)
        pixels_flat = pixels.reshape(-1)
        AdvancedStego._embed_bits_numba(pixels_flat, indices[:total_bits_needed], data_bits)
        if progress_callback:
            progress_callback(100.0)
        Image.fromarray(pixels).save(output_path, format='PNG', compress_level=1)

    @staticmethod
    def extract_noise(image_path: str, password: str, progress_callback=None, cancel_event=None) -> bytes:
        rng = _generate_rng(password or "", "noise")
        with Image.open(image_path) as img:
            pixels = np.array(img.convert('RGB'), dtype=np.uint8)
        indices = np.arange(pixels.size)
        rng.shuffle(indices)
        pixels_flat = pixels.reshape(-1)
        header_bits_needed = HEADER_FULL_LEN * 8
        header_bytes = np.packbits(pixels_flat[indices[:header_bits_needed]] & 1).tobytes()
        if header_bytes[:HEADER_MAGIC_LEN] != MAGIC_BYTES:
            raise ValueError("Магические байты не найдены.")
        data_len = int.from_bytes(header_bytes[HEADER_MAGIC_LEN + HEADER_CHECKSUM_LEN:HEADER_FULL_LEN], 'big')
        if not (0 <= data_len <= (pixels.size // 8)):
            raise ValueError("Некорректная длина данных.")
        total_bits_needed = (HEADER_FULL_LEN + data_len) * 8
        if total_bits_needed > pixels.size:
            raise ValueError("Недостаточно данных для извлечения полного сообщения.")
        full_bytes = np.packbits(pixels_flat[indices[:total_bits_needed]] & 1).tobytes()
        if progress_callback:
            progress_callback(100.0)
        return AdvancedStego._unpack_secure(full_bytes, password, "noise")

    # ---------- AELSB++ (Content-Adaptive + Hamming(7,3) + LSB matching) ----------
    @staticmethod
    def _hill_cost_map(img: Image.Image) -> np.ndarray:
        """
        HILL-подобная карта 'стоимости' изменений.
        Чем меньше cost, тем лучше место для скрытия.
        Строим на 'санированном' изображении (LSB обнулены) для детерминизма.
        """
        # Санируем LSB, чтобы и при скрытии, и при извлечении
        # карта стоимости была абсолютно одинаковой.
        rgb = np.array(img, dtype=np.uint8)
        # Отбрасываем LSB с помощью побитового AND с 0xFE (...11111110)
        sanitized = (rgb & 0xFE).astype(np.uint8)
        gray = Image.fromarray(sanitized).convert('L')
        g = np.array(gray, dtype=np.float32)
        # Высокочастотный фильтр (по мотивам HILL)
        hp = np.array([[-1, 2, -1],
                       [2, -4, 2],
                       [-1, 2, -1]], dtype=np.float32)
        res = ndimage.convolve(g, hp, mode='reflect')
        mag = np.abs(res)
        # Небольшое сглаживание, чтобы получить устойчивую карту
        smooth = ndimage.uniform_filter(mag, size=5, mode='reflect')
        # Чем выше текстурность, тем меньше стоимость (и наоборот)
        cost = 1.0 / (smooth + 1.0)
        return cost  # нормализация не обязательна, важен относительный порядок

    @staticmethod
    def _prepare_calsb_indices(pixels: np.ndarray, base_cost: np.ndarray,
                               rng: np.random.Generator, needed_elements: int) -> Tuple[np.ndarray, np.ndarray]:
        """
        Новая версия: порядок зависит только от RNG.
        Это гарантирует идентичный порядок на скрытии и извлечении.
        """
        # Берём только первые 3 канала на всякий случай
        if pixels.ndim != 3 or pixels.shape[2] < 3:
            raise ValueError("Ожидается изображение RGB.")
        h, w, _ = pixels.shape
        total = h * w * 3
        if needed_elements > total:
            raise ValueError("Недостаточно позиций для встраивания.")
        indices = np.arange(total, dtype=np.int64)
        rng.shuffle(indices)
        chosen = indices[:needed_elements]
        pixel_idx = (chosen // 3).astype(np.int64)
        channel_idx = (chosen % 3).astype(np.int64)
        return pixel_idx, channel_idx

    @staticmethod
    @numba.jit(nopython=True)
    def _embed_hamming73_numba(pixels_flat_rgb, pixel_indices, channel_indices, bits, groups):
        bits_len = bits.shape[0]
        for g in range(groups):
            base = g * 7
            v0 = pixels_flat_rgb[pixel_indices[base + 0], channel_indices[base + 0]] & 1
            v1 = pixels_flat_rgb[pixel_indices[base + 1], channel_indices[base + 1]] & 1
            v2 = pixels_flat_rgb[pixel_indices[base + 2], channel_indices[base + 2]] & 1
            v3 = pixels_flat_rgb[pixel_indices[base + 3], channel_indices[base + 3]] & 1
            v4 = pixels_flat_rgb[pixel_indices[base + 4], channel_indices[base + 4]] & 1
            v5 = pixels_flat_rgb[pixel_indices[base + 5], channel_indices[base + 5]] & 1
            v6 = pixels_flat_rgb[pixel_indices[base + 6], channel_indices[base + 6]] & 1
            s0 = (v0 + v2 + v4 + v6) & 1
            s1 = (v1 + v2 + v5 + v6) & 1
            s2 = (v3 + v4 + v5 + v6) & 1
            b0_idx = g * 3
            m0 = bits[b0_idx] if b0_idx < bits_len else 0
            b1_idx = b0_idx + 1
            m1 = bits[b1_idx] if b1_idx < bits_len else 0
            b2_idx = b1_idx + 1
            m2 = bits[b2_idx] if b2_idx < bits_len else 0
            ds0 = s0 ^ m0
            ds1 = s1 ^ m1
            ds2 = s2 ^ m2
            syn = ds0 + (ds1 << 1) + (ds2 << 2)  # 0..7
            if syn != 0:
                j = syn - 1
                idx_p = pixel_indices[base + j]
                idx_c = channel_indices[base + j]
                val = pixels_flat_rgb[idx_p, idx_c]
                if val == 0:
                    pixels_flat_rgb[idx_p, idx_c] = 1
                elif val == 255:
                    pixels_flat_rgb[idx_p, idx_c] = 254
                else:
                    if val % 2 == 1:
                        pixels_flat_rgb[idx_p, idx_c] = val - 1
                    else:
                        pixels_flat_rgb[idx_p, idx_c] = val + 1

    @staticmethod
    @numba.jit(nopython=True)
    def _extract_hamming73_numba(pixels_flat_rgb, pixel_indices, channel_indices, groups, bits_len):
        """
        Декодирование Hamming(7,3): возвращает массив битов длиной bits_len.
        """
        out = np.zeros(bits_len, dtype=np.uint8)
        for g in range(groups):
            base = g * 7
            v0 = pixels_flat_rgb[pixel_indices[base + 0], channel_indices[base + 0]] & 1
            v1 = pixels_flat_rgb[pixel_indices[base + 1], channel_indices[base + 1]] & 1
            v2 = pixels_flat_rgb[pixel_indices[base + 2], channel_indices[base + 2]] & 1
            v3 = pixels_flat_rgb[pixel_indices[base + 3], channel_indices[base + 3]] & 1
            v4 = pixels_flat_rgb[pixel_indices[base + 4], channel_indices[base + 4]] & 1
            v5 = pixels_flat_rgb[pixel_indices[base + 5], channel_indices[base + 5]] & 1
            v6 = pixels_flat_rgb[pixel_indices[base + 6], channel_indices[base + 6]] & 1
            s0 = (v0 + v2 + v4 + v6) & 1
            s1 = (v1 + v2 + v5 + v6) & 1
            s2 = (v3 + v4 + v5 + v6) & 1
            pos = g * 3
            if pos < bits_len:
                out[pos] = s0
            if pos + 1 < bits_len:
                out[pos + 1] = s1
            if pos + 2 < bits_len:
                out[pos + 2] = s2
        return out

    @staticmethod
    def hide_aelsb(container_path: str, data: bytes, password: str, output_path: str,
                   progress_callback=None, cancel_event=None):
        try:
            rng_order = _generate_rng(password or "", "aelsbpp_order")
            with Image.open(container_path) as img:
                # Всегда RGB
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                pixels = np.array(img, dtype=np.uint8)
                full_data = AdvancedStego._pack_secure(data, password, "aelsbpp")
                data_bits = np.unpackbits(np.frombuffer(full_data, dtype=np.uint8)).astype(np.uint8)
                r, n = 3, 7
                groups = (len(data_bits) + r - 1) // r
                needed_elements = groups * n
                # Новый детерминированный порядок
                pix_idx, ch_idx = AdvancedStego._prepare_calsb_indices(pixels, None, rng_order, needed_elements)
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Операция отменена пользователем")
                # Явно работаем с RGB
                flat_rgb = pixels.reshape(-1, 3)
                AdvancedStego._embed_hamming73_numba(flat_rgb, pix_idx, ch_idx, data_bits, groups)
                if progress_callback:
                    progress_callback(100.0)
                result_img = Image.fromarray(pixels)
                result_img.save(output_path, format='PNG', optimize=True)
        except Exception as e:
            raise e

    @staticmethod
    def extract_aelsb(image_path: str, password: str, progress_callback=None, cancel_event=None) -> bytes:
        try:
            rng_order = _generate_rng(password or "", "aelsbpp_order")
            with Image.open(image_path) as img:
                # Всегда RGB
                if img.mode != 'RGB':
                    img = img.convert('RGB')
                pixels = np.array(img, dtype=np.uint8)
                flat_rgb = pixels.reshape(-1, 3)
                header_bits_needed = HEADER_FULL_LEN * 8
                r, n = 3, 7
                header_groups = (header_bits_needed + r - 1) // r
                header_elements = header_groups * n
                # Индексы для заголовка
                pix_idx_hdr, ch_idx_hdr = AdvancedStego._prepare_calsb_indices(pixels, None, rng_order, header_elements)
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Операция отменена пользователем")
                header_bits = AdvancedStego._extract_hamming73_numba(flat_rgb, pix_idx_hdr, ch_idx_hdr,
                                                                     header_groups, header_bits_needed)
                header_bytes = np.packbits(header_bits).tobytes()
                if header_bytes[:HEADER_MAGIC_LEN] != MAGIC_BYTES:
                    raise ValueError("Магические байты не найдены.")
                data_len = int.from_bytes(header_bytes[HEADER_MAGIC_LEN + HEADER_CHECKSUM_LEN:HEADER_FULL_LEN], 'big')
                if not (0 <= data_len <= (pixels.size // 8)):
                    raise ValueError("Некорректная длина данных.")
                total_bits_needed = (HEADER_FULL_LEN + data_len) * 8
                total_groups = (total_bits_needed + r - 1) // r
                total_elements = total_groups * n
                # Для полного сообщения заново пересоздаём RNG,
                # чтобы порядок был тем же (префикс совпадёт с заголовком)
                rng_order = _generate_rng(password or "", "aelsbpp_order")
                pix_idx_all, ch_idx_all = AdvancedStego._prepare_calsb_indices(pixels, None, rng_order, total_elements)
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Операция отменена пользователем")
                bits = AdvancedStego._extract_hamming73_numba(flat_rgb, pix_idx_all, ch_idx_all,
                                                              total_groups, total_bits_needed)
                full_bytes = np.packbits(bits).tobytes()
                if progress_callback:
                    progress_callback(100.0)
                return AdvancedStego._unpack_secure(full_bytes, password, "aelsbpp")
        except Exception as e:
            raise e

    @staticmethod
    def _rank_indices_by_hill(img: Image.Image,
                              rng: np.random.Generator,
                              needed_elements: int) -> Tuple[np.ndarray, np.ndarray]:
        """
        Дает. порядок позиций по HILL: квантуем cost в int и используем целочисленный tie-break.
        Гарантирует идентичный порядок на скрытии/извлечении.
        """
        img_rgb = img.convert('RGB')  # строго RGB
        pixels = np.array(img_rgb, dtype=np.uint8)
        h, w, _ = pixels.shape
        total = h * w * 3
        if needed_elements > total:
            raise ValueError("Недостаточно места для встраивания (HILL).")
        # HILL-карта на санированной картинке (LSB=0)
        cost_map = AdvancedStego._hill_cost_map(img_rgb)  # (h, w) float32
        # Квантуем, чтобы исключить микроскопические float-расхождения
        cost_q = np.round(cost_map * 1e7).astype(np.int64)  # (h, w) int64
        # Повтор на каналы
        cost_flat = np.repeat(cost_q.reshape(-1), 3)  # (h*w*3,) int64
        # Целочисленный тай-брейк от RNG - строго детерминирован
        tie = rng.integers(0, np.iinfo(np.int64).max, size=cost_flat.size, dtype=np.int64)
        # np.lexsort: последний ключ - первичный
        order = np.lexsort((tie, cost_flat))  # сначала cost, потом tie
        chosen = order[:needed_elements]
        pixel_idx = (chosen // 3).astype(np.int64)
        channel_idx = (chosen % 3).astype(np.int64)
        return pixel_idx, channel_idx

    @staticmethod
    def hide_hill(container_path: str, data: bytes, password: str, output_path: str,
                  progress_callback=None, cancel_event=None):
        """
        HILL-CA LSB Matching + Hamming(7,3)
        """
        try:
            rng_order = _generate_rng(password or "", "hill_order")
            with Image.open(container_path) as img:
                img_rgb = img.convert('RGB')
                pixels = np.array(img_rgb, dtype=np.uint8)
                full_data = AdvancedStego._pack_secure(data, password, "hill")
                data_bits = np.unpackbits(np.frombuffer(full_data, dtype=np.uint8)).astype(np.uint8)
                r, n = 3, 7
                groups = (len(data_bits) + r - 1) // r
                needed_elements = groups * n
                # Индексы по HILL
                pix_idx, ch_idx = AdvancedStego._rank_indices_by_hill(img_rgb, rng_order, needed_elements)
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Операция отменена пользователем")
                flat_rgb = pixels.reshape(-1, 3)
                AdvancedStego._embed_hamming73_numba(flat_rgb, pix_idx, ch_idx, data_bits, groups)
                if progress_callback:
                    progress_callback(100.0)
                result_img = Image.fromarray(pixels)
                result_img.save(output_path, format='PNG', optimize=True)
        except Exception as e:
            raise e

    @staticmethod
    def extract_hill(image_path: str, password: str, progress_callback=None, cancel_event=None) -> bytes:
        """
        Извлечение: тот же порядок по HILL.
        """
        try:
            rng_order = _generate_rng(password or "", "hill_order")
            with Image.open(image_path) as img:
                img_rgb = img.convert('RGB')
                pixels = np.array(img_rgb, dtype=np.uint8)
                flat_rgb = pixels.reshape(-1, 3)
                header_bits_needed = HEADER_FULL_LEN * 8
                r, n = 3, 7
                header_groups = (header_bits_needed + r - 1) // r
                header_elements = header_groups * n
                # Индексы для заголовка
                pix_idx_hdr, ch_idx_hdr = AdvancedStego._rank_indices_by_hill(img_rgb, rng_order, header_elements)
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Операция отменена пользователем")
                header_bits = AdvancedStego._extract_hamming73_numba(
                    flat_rgb, pix_idx_hdr, ch_idx_hdr, header_groups, header_bits_needed
                )
                header_bytes = np.packbits(header_bits).tobytes()
                if header_bytes[:HEADER_MAGIC_LEN] != MAGIC_BYTES:
                    raise ValueError("Магические байты не найдены.")
                data_len = int.from_bytes(
                    header_bytes[HEADER_MAGIC_LEN + HEADER_CHECKSUM_LEN:HEADER_FULL_LEN], 'big'
                )
                if not (0 <= data_len <= (pixels.size // 8)):
                    raise ValueError("Некорректная длина данных.")
                total_bits_needed = (HEADER_FULL_LEN + data_len) * 8
                total_groups = (total_bits_needed + r - 1) // r
                total_elements = total_groups * n
                # Переинициализируем RNG - порядок должен совпасть полностью
                rng_order = _generate_rng(password or "", "hill_order")
                pix_idx_all, ch_idx_all = AdvancedStego._rank_indices_by_hill(img_rgb, rng_order, total_elements)
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Операция отменена пользователем")
                bits = AdvancedStego._extract_hamming73_numba(
                    flat_rgb, pix_idx_all, ch_idx_all, total_groups, total_bits_needed
                )
                full_bytes = np.packbits(bits).tobytes()
                if progress_callback:
                    progress_callback(100.0)
                return AdvancedStego._unpack_secure(full_bytes, password, "hill")
        except Exception as e:
            raise e


# ───────────────────────────────────────────────
# 📸 КЛАСС ДЛЯ JPEG DCT СТЕГАНОГРАФИИ
# ───────────────────────────────────────────────
class JPEGStego:
    """
    Класс для стеганографии в JPEG изображениях методом DCT (Дискретное Косинусное Преобразование).
    Особенности:
    - Использует канал Y (яркость) цветового пространства YCbCr
    - Работает с блоками 8x8 пикселей (стандарт JPEG)
    - Встраивает данные в среднечастотные коэффициенты DCT
    - QIM-встраивание, устойчивое к повторному сохранению в JPEG качества 100;
      повторное сжатие с потерями может разрушить сообщение.
    """

    @staticmethod
    def _pack_data_with_header(data: bytes) -> bytes:
        """Упаковывает данные с заголовком (магия, длина, контрольная сумма)"""
        checksum = zlib.crc32(data).to_bytes(4, 'big')
        data_len = len(data).to_bytes(4, 'big')
        magic = b'JPEG'  # Магические байты для JPEG DCT
        return magic + checksum + data_len + data

    @staticmethod
    def _unpack_data_with_header(full_bytes: bytes) -> bytes:
        """Распаковывает данные с проверкой заголовка"""
        if len(full_bytes) < 12:  # 4 (magic) + 4 (checksum) + 4 (length)
            raise ValueError("Недостаточно данных для заголовка")

        magic = full_bytes[:4]
        if magic != b'JPEG':
            raise ValueError("Неверные магические байты")

        stored_checksum = int.from_bytes(full_bytes[4:8], 'big')
        data_len = int.from_bytes(full_bytes[8:12], 'big')

        if len(full_bytes) < 12 + data_len:
            raise ValueError("Данные обрезаны")

        data = full_bytes[12:12 + data_len]
        calculated_checksum = zlib.crc32(data)

        if calculated_checksum != stored_checksum:
            raise ValueError("Ошибка контрольной суммы")

        return data

    DCT_STEP = 12.0
    EMBED_POSITIONS = ((4, 4), (5, 5), (4, 5), (5, 4))

    @staticmethod
    def _load_y(path: str) -> np.ndarray:
        img = cv2.imread(path, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Не удалось загрузить изображение")
        # Детерминированное преобразование BGR→YCrCb, без изменения каналов цвета.
        return cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)[:, :, 0].astype(np.float32)

    @staticmethod
    def hide_dct(container_path: str, data: bytes, password: str, output_path: str,
                 progress_callback=None, cancel_event=None) -> None:
        img = cv2.imread(container_path, cv2.IMREAD_COLOR)
        if img is None:
            raise ValueError("Не удалось загрузить изображение")
        img_ycbcr = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
        y_channel = img_ycbcr[:, :, 0].astype(np.float32)
        h_blocks, w_blocks = y_channel.shape[0] // 8, y_channel.shape[1] // 8
        if h_blocks == 0 or w_blocks == 0:
            raise ValueError("Изображение слишком маленькое для JPEG DCT стеганографии")

        secured = AdvancedStego._secure_pack(data, password, "jpeg_dct")
        full_data = JPEGStego._pack_data_with_header(secured)
        data_bits = np.unpackbits(np.frombuffer(full_data, dtype=np.uint8))
        total_blocks = h_blocks * w_blocks
        bit_index = 0
        step = JPEGStego.DCT_STEP
        positions = JPEGStego.EMBED_POSITIONS
        for block_row in range(h_blocks):
            for block_col in range(w_blocks):
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Операция отменена пользователем")
                if bit_index >= len(data_bits):
                    break
                linear = block_row * w_blocks + block_col
                if progress_callback and linear % 50 == 0:
                    progress_callback(linear / total_blocks * 100)
                block = y_channel[block_row * 8:(block_row + 1) * 8,
                block_col * 8:(block_col + 1) * 8]
                # Полностью чёрные блоки после клиппинга необратимы при QIM: пропускаем их
                # и при встраивании, и при извлечении (условие одинаковое).
                if not np.any(block):
                    continue
                dct_block = dct(dct(block.T, norm='ortho').T, norm='ortho')
                u, v = positions[linear % len(positions)]
                k = int(round(float(dct_block[u, v]) / step))
                bit = int(data_bits[bit_index])
                if (k & 1) != bit:
                    k += 1 if (k & 1) == 0 else -1
                dct_block[u, v] = k * step
                block[...] = idct(idct(dct_block.T, norm='ortho').T, norm='ortho')
                bit_index += 1
            if bit_index >= len(data_bits):
                break
        if bit_index < len(data_bits):
            raise ValueError("Данные слишком велики для изображения JPEG DCT")

        y_channel = np.clip(y_channel, 0, 255)
        img_ycbcr[:, :, 0] = y_channel.astype(np.uint8)
        img_stego = cv2.cvtColor(img_ycbcr, cv2.COLOR_YCrCb2BGR)
        ok = cv2.imwrite(output_path, img_stego, [
            cv2.IMWRITE_JPEG_QUALITY, 100, cv2.IMWRITE_JPEG_SAMPLING_FACTOR,
            cv2.IMWRITE_JPEG_SAMPLING_FACTOR_444
        ])
        if not ok:
            raise OSError("Не удалось сохранить JPEG-контейнер")
        # Самопроверка после кодекa: не сообщаем об успехе, если сообщение извлечь нельзя.
        try:
            recovered = JPEGStego.extract_dct(output_path, password)
            if recovered != bytes(data):
                raise ValueError("Контрольная проверка контейнера не пройдена")
        except Exception as exc:
            try:
                os.unlink(output_path)
            except OSError:
                pass
            raise ValueError(f"JPEG-кодек повредил контейнер: {exc}") from exc
        if progress_callback:
            progress_callback(100.0)

    @staticmethod
    def extract_dct(stego_path: str, password: str = "", progress_callback=None,
                    cancel_event=None) -> bytes:
        y_channel = JPEGStego._load_y(stego_path)
        h_blocks, w_blocks = y_channel.shape[0] // 8, y_channel.shape[1] // 8
        if h_blocks == 0 or w_blocks == 0:
            raise ValueError("Изображение слишком маленькое для извлечения данных")
        total_blocks = h_blocks * w_blocks
        step = JPEGStego.DCT_STEP
        positions = JPEGStego.EMBED_POSITIONS
        extracted_bits = bytearray()
        for block_row in range(h_blocks):
            for block_col in range(w_blocks):
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Операция отменена пользователем")
                linear = block_row * w_blocks + block_col
                if progress_callback and linear % 50 == 0:
                    progress_callback(linear / total_blocks * 50)
                block = y_channel[block_row * 8:(block_row + 1) * 8,
                block_col * 8:(block_col + 1) * 8]
                if not np.any(block):
                    continue
                dct_block = dct(dct(block.T, norm='ortho').T, norm='ortho')
                u, v = positions[linear % len(positions)]
                k = int(round(float(dct_block[u, v]) / step))
                extracted_bits.append(k & 1)
        if len(extracted_bits) < 8 * 12:
            raise ValueError("Не удалось найти данные JPEG DCT: слишком мало пригодных блоков")
        extracted_bytes = np.packbits(np.frombuffer(extracted_bits, dtype=np.uint8)).tobytes()
        if extracted_bytes[:4] != b'JPEG':
            raise ValueError(
                "Не удалось найти валидные данные JPEG DCT. Проверьте пароль, метод "
                "стеганографии и отсутствие повторного сжатия с потерями."
            )
        payload = JPEGStego._unpack_data_with_header(extracted_bytes)
        if payload[:4] != AdvancedStego.SECURE_MAGIC:
            raise ValueError(
                "Устаревший неаутентифицированный JPEG-контейнер не принимается; "
                "повторно скройте сообщение в новой версии"
            )
        result = AdvancedStego._secure_unpack(payload, password, "jpeg_dct")
        if progress_callback:
            progress_callback(100.0)
        return result

    @staticmethod
    def calculate_capacity(image_path: str) -> int:
        """
        Рассчитывает максимальную вместимость в байтах для JPEG DCT метода.

        Формула:
        Вместимость = (ширина // 8) * (высота // 8) // 8 - заголовок
        (по 1 биту на блок 8x8)
        """
        try:
            img = cv2.imread(image_path)
            if img is None:
                return 0

            y = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)[:, :, 0].astype(np.float32)
            hb, wb = y.shape[0] // 8, y.shape[1] // 8
            if hb and wb:
                blocks = y[:hb * 8, :wb * 8].reshape(hb, 8, wb, 8).transpose(0, 2, 1, 3)
                eligible = int(np.count_nonzero(np.any(blocks != 0, axis=(2, 3))))
                # Один бит на пригодный блок; вычитаем заголовок JPEG и ONG2.
                return max(0, eligible // 8 - 12 - AdvancedStego.SECURE_OVERHEAD)
            return 0
        except (cv2.error, ValueError, OSError):
            return 0


AUDIO_MAGIC_BYTES = b'AWNG'
AUDIO_HEADER_CHECKSUM_LEN = 4
AUDIO_HEADER_DATALEN_LEN = 4
AUDIO_HEADER_FULL_LEN = len(AUDIO_MAGIC_BYTES) + AUDIO_HEADER_CHECKSUM_LEN + AUDIO_HEADER_DATALEN_LEN


class AudioStego:
    @staticmethod
    def _pack_data_with_header(data: bytes) -> bytes:
        checksum = zlib.crc32(data).to_bytes(AUDIO_HEADER_CHECKSUM_LEN, 'big')
        data_len = len(data).to_bytes(AUDIO_HEADER_DATALEN_LEN, 'big')
        return AUDIO_MAGIC_BYTES + checksum + data_len + data

    @staticmethod
    def _unpack_data_with_header(full_bytes: bytes) -> bytes:
        if len(full_bytes) < AUDIO_HEADER_FULL_LEN:
            raise ValueError("Недостаточно данных для заголовка.")
        magic = full_bytes[:len(AUDIO_MAGIC_BYTES)]
        if magic != AUDIO_MAGIC_BYTES:
            raise ValueError("Магические байты не найдены.")
        header_end = len(AUDIO_MAGIC_BYTES) + AUDIO_HEADER_CHECKSUM_LEN + AUDIO_HEADER_DATALEN_LEN
        stored_checksum = int.from_bytes(
            full_bytes[len(AUDIO_MAGIC_BYTES):len(AUDIO_MAGIC_BYTES) + AUDIO_HEADER_CHECKSUM_LEN], 'big')
        data_len = int.from_bytes(full_bytes[len(AUDIO_MAGIC_BYTES) + AUDIO_HEADER_CHECKSUM_LEN:header_end], 'big')
        data_start, data_end = header_end, header_end + data_len
        if len(full_bytes) < data_end:
            raise ValueError("Данные обрезаны.")
        data = full_bytes[data_start:data_end]
        if zlib.crc32(data) != stored_checksum:
            raise ValueError("Ошибка контрольной суммы.")
        return data

    @staticmethod
    def hide_lsb_wav(container_path: str, data: bytes, password: str, output_path: str,
                     progress_callback=None, cancel_event=None):
        def check_cancel():
            if cancel_event is not None and cancel_event.is_set():
                raise InterruptedError("Операция отменена пользователем")

        check_cancel()
        secured = AdvancedStego._secure_pack(data, password, "audio_lsb")
        full_data = AudioStego._pack_data_with_header(secured)
        if progress_callback:
            progress_callback(10, "Чтение WAV-контейнера...")
        try:
            with wave.open(container_path, 'rb') as wav:
                params = wav.getparams()
                frames = np.frombuffer(wav.readframes(wav.getnframes()), dtype=np.uint8).copy()
        except (wave.Error, EOFError, OSError) as exc:
            raise ValueError(f"Не удалось прочитать WAV-контейнер: {exc}") from exc
        check_cancel()
        bits = np.unpackbits(np.frombuffer(full_data, np.uint8))
        if len(bits) > len(frames):
            raise ValueError("Слишком большой объём данных для выбранного WAV.")
        if progress_callback:
            progress_callback(40, "Встраивание данных в WAV...")
        frames[:len(bits)] = (frames[:len(bits)] & 0xFE) | bits
        check_cancel()
        temp_path = None
        try:
            output_dir = os.path.dirname(os.path.abspath(output_path))
            os.makedirs(output_dir, exist_ok=True)
            with tempfile.NamedTemporaryFile(suffix=".wav", dir=output_dir, delete=False) as tmp:
                temp_path = tmp.name
            with wave.open(temp_path, 'wb') as out_wav:
                out_wav.setparams(params)
                out_wav.writeframes(frames.tobytes())
            if progress_callback:
                progress_callback(90, "Проверка результата...")
            check_cancel()
            os.replace(temp_path, output_path)
            temp_path = None
            if progress_callback:
                progress_callback(100, "Данные успешно скрыты в WAV")
        except InterruptedError:
            raise
        except (wave.Error, EOFError, OSError) as exc:
            raise ValueError(f"Не удалось записать WAV-контейнер: {exc}") from exc
        finally:
            if temp_path is not None:
                try:
                    os.unlink(temp_path)
                except OSError:
                    pass

    @staticmethod
    def extract_lsb_wav(stego_path: str, password: str = "",
                        progress_callback=None, cancel_event=None):
        def check_cancel():
            if cancel_event is not None and cancel_event.is_set():
                raise InterruptedError("Операция отменена пользователем")

        check_cancel()
        if progress_callback:
            progress_callback(10, "Чтение WAV-контейнера...")
        try:
            with wave.open(stego_path, 'rb') as wav:
                frames = np.frombuffer(wav.readframes(wav.getnframes()), dtype=np.uint8)
        except (wave.Error, EOFError, OSError) as exc:
            raise ValueError(f"Не удалось прочитать WAV-контейнер: {exc}") from exc
        header_bits_len = AUDIO_HEADER_FULL_LEN * 8
        if len(frames) < header_bits_len:
            raise ValueError("Недостаточно данных для заголовка.")
        header_bytes = np.packbits(frames[:header_bits_len] & 1).tobytes()
        if header_bytes[:len(AUDIO_MAGIC_BYTES)] != AUDIO_MAGIC_BYTES:
            raise ValueError("Магические байты не найдены. WAV не содержит данных.")
        data_len = int.from_bytes(
            header_bytes[len(AUDIO_MAGIC_BYTES) + AUDIO_HEADER_CHECKSUM_LEN:AUDIO_HEADER_FULL_LEN], 'big')
        total_bits_to_extract = (AUDIO_HEADER_FULL_LEN + data_len) * 8
        if len(frames) < total_bits_to_extract:
            raise ValueError("Недостаточно данных для извлечения.")
        full_bytes = np.packbits(frames[:total_bits_to_extract] & 1).tobytes()
        payload = AudioStego._unpack_data_with_header(full_bytes)
        if payload[:4] != AdvancedStego.SECURE_MAGIC:
            raise ValueError(
                "Устаревший неаутентифицированный WAV-контейнер не принимается; "
                "повторно скройте сообщение в новой версии"
            )
        check_cancel()
        if progress_callback:
            progress_callback(70, "Проверка подлинности WAV...")
        result = AdvancedStego._secure_unpack(payload, password, "audio_lsb")
        if progress_callback:
            progress_callback(100, "✅ Данные успешно извлечены из WAV")
        return result

    @staticmethod
    def inspect_lsb_wav(stego_path: str):
        """Проверяет заголовок WAV-контейнера без пароля; возвращает размер или None."""
        try:
            with wave.open(stego_path, 'rb') as wav:
                frames = np.frombuffer(wav.readframes(wav.getnframes()), dtype=np.uint8)
            header_bits = AUDIO_HEADER_FULL_LEN * 8
            if frames.size < header_bits:
                return None
            header = np.packbits(frames[:header_bits] & 1).tobytes()
            if header[:len(AUDIO_MAGIC_BYTES)] != AUDIO_MAGIC_BYTES:
                return None
            data_len = int.from_bytes(
                header[len(AUDIO_MAGIC_BYTES) + AUDIO_HEADER_CHECKSUM_LEN:AUDIO_HEADER_FULL_LEN], 'big'
            )
            total_bits = (AUDIO_HEADER_FULL_LEN + data_len) * 8
            if not (0 < data_len) or total_bits > frames.size:
                return None
            full_bytes = np.packbits(frames[:total_bits] & 1).tobytes()
            payload = AudioStego._unpack_data_with_header(full_bytes)
            if payload[:4] != AdvancedStego.SECURE_MAGIC or len(payload) <= AdvancedStego.SECURE_OVERHEAD:
                return None
            return len(payload) - AdvancedStego.SECURE_OVERHEAD
        except (wave.Error, EOFError, OSError, ValueError, IndexError):
            return None


# ───────────────────────────────────────────────
# 🖼️ КЛАСС ДЛЯ РАБОТЫ С ИЗОБРАЖЕНИЯМИ
# ───────────────────────────────────────────────
class ImageProcessor:
    @staticmethod
    def get_image_info(path: str) -> Tuple[int, int, int]:
        """
        Возвращает (ширина, высота, доступные биты) для изображения.
        Обновлено для поддержки JPEG DCT.
        """
        ext = os.path.splitext(path)[1].lower()

        if ext == '.wav':
            with wave.open(path, 'rb') as wav:
                # Каждый байт PCM-потока хранит один бит секрета.
                host_bits = wav.getnframes() * wav.getnchannels() * wav.getsampwidth() * 8
            return 0, 0, host_bits

        else:
            try:
                # Для JPEG используем OpenCV для получения размеров
                if ext in ['.jpg', '.jpeg']:
                    img = cv2.imread(path)
                    if img is not None:
                        h, w = img.shape[:2]
                        y = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)[:, :, 0].astype(np.float32)
                        hb, wb = h // 8, w // 8
                        if hb and wb:
                            blocks = y[:hb * 8, :wb * 8].reshape(hb, 8, wb, 8).transpose(0, 2, 1, 3)
                            eligible = int(np.count_nonzero(np.any(blocks != 0, axis=(2, 3))))
                            return w, h, eligible
                        return w, h, 0

                # Для других форматов используем PIL
                with Image.open(path) as img:
                    if img.mode not in ['RGB', 'RGBA']:
                        img = img.convert('RGB')
                    w, h = img.size
                    return w, h, w * h * 3

            except Exception as e:
                raise ValueError(f"Ошибка загрузки изображения: {str(e)}")

    @staticmethod
    def create_thumbnail(path: str, max_size: Tuple[int, int] = (200, 200)) -> ImageTk.PhotoImage:
        """Создает миниатюру изображения для предпросмотра"""
        try:
            with Image.open(path) as img:
                img.thumbnail(max_size, Image.Resampling.BOX)
                if img.mode == 'RGBA':
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    background.paste(img, mask=img.split()[3])
                    img = background
                return ImageTk.PhotoImage(img)
        except Exception as e:
            raise ValueError(f"Ошибка создания миниатюры: {str(e)}")

    @staticmethod
    def get_capacity_by_method(total_pixels: int, method: str, width=0, height=0) -> int:
        """
        Вместимость ПОЛЕЗНЫХ ДАННЫХ в битах.

        total_pixels — число доступных бит контейнера из get_image_info():
        для JPEG это количество пригодных DCT-блоков, для WAV — биты PCM,
        для изображений — биты RGB. Параметры width/height сохранены для API.
        Учитываются ВСЕ заголовки и конверт AES-GCM (48 байт).
        """
        if total_pixels <= 0:
            return 0
        if method == "jpeg_dct":
            raw_bits = total_pixels
            header_bytes = 12
        elif method in ("lsb", "noise"):
            raw_bits = total_pixels
            header_bytes = HEADER_FULL_LEN
        elif method in ("aelsb", "hill"):
            # Hamming(7,3): 7 элементов несут 3 информационных бита.
            raw_bits = (total_pixels // 7) * 3
            header_bytes = HEADER_FULL_LEN
        elif method == "audio_lsb":
            raw_bits = total_pixels
            header_bytes = AUDIO_HEADER_FULL_LEN
        else:
            return 0
        available_bytes = raw_bits // 8 - header_bytes - AdvancedStego.SECURE_OVERHEAD
        return max(0, available_bytes) * 8

    @staticmethod
    def hide_data(container_path: str, data: bytes, password: str, output_path: str,
                  method: str = "noise", compression_level: int = 9,
                  progress_callback=None, cancel_event=None) -> None:
        """Универсальный метод скрытия данных"""
        try:
            if method == "audio_lsb":
                AudioStego.hide_lsb_wav(
                    container_path, data, password, output_path,
                    progress_callback, cancel_event
                )
                return

            if method == "jpeg_dct":
                if os.path.splitext(container_path)[1].lower() not in (".jpg", ".jpeg"):
                    raise ValueError("Метод JPEG DCT поддерживает только входные файлы .jpg/.jpeg.")
                if os.path.splitext(output_path)[1].lower() not in (".jpg", ".jpeg"):
                    raise ValueError("Для метода JPEG DCT выходной файл должен иметь расширение .jpg или .jpeg.")
                JPEGStego.hide_dct(
                    container_path=container_path,
                    data=data,
                    password=password,
                    output_path=output_path,
                    progress_callback=progress_callback,
                    cancel_event=cancel_event
                )
                return

            # Существующие методы...
            if method == "lsb":
                AdvancedStego.hide_lsb(
                    container_path, data, password, output_path,
                    progress_callback, cancel_event
                )
            elif method == "noise":
                AdvancedStego.hide_noise(
                    container_path, data, password, output_path,
                    progress_callback, cancel_event
                )
            elif method == "aelsb":
                AdvancedStego.hide_aelsb(
                    container_path, data, password, output_path,
                    progress_callback, cancel_event
                )
            elif method == "hill":
                AdvancedStego.hide_hill(
                    container_path, data, password, output_path,
                    progress_callback, cancel_event
                )
            else:
                raise ValueError(f"Неизвестный метод скрытия: {method}")
        except Exception as e:
            raise e

    @staticmethod
    def extract_data(image_path: str, password: str, method: str = None,
                     progress_callback=None, cancel_event=None) -> bytes:
        """Универсальный метод извлечения данных"""

        ext = os.path.splitext(image_path)[1].lower()
        # Автовыбор по типу контейнера: WAV и JPEG не должны перебирать PNG-методы.
        if ext == '.wav' and method is None:
            method = "audio_lsb"
        if method == "audio_lsb":
            return AudioStego.extract_lsb_wav(
                image_path, password, progress_callback, cancel_event
            )
        if ext in ['.jpg', '.jpeg'] and method is None:
            method = "jpeg_dct"
        if method == "jpeg_dct":
            try:
                return JPEGStego.extract_dct(
                    image_path, password, progress_callback, cancel_event
                )
            except Exception as e:
                raise e

        if method:
            methods_to_try = [method]
        else:
            methods_to_try = ["lsb", "noise", "aelsb", "hill", "jpeg_dct"]

        last_error = None
        for method_name in methods_to_try:
            try:
                if cancel_event and cancel_event.is_set():
                    raise InterruptedError("Операция отменена пользователем")

                if progress_callback:
                    progress_callback(0, f"Проверка метода: {STEGANO_METHODS.get(method_name, method_name)}...")

                if method_name == "lsb":
                    extractor = AdvancedStego.extract_lsb
                elif method_name == "noise":
                    extractor = AdvancedStego.extract_noise
                elif method_name == "aelsb":
                    extractor = AdvancedStego.extract_aelsb
                elif method_name == "hill":
                    extractor = AdvancedStego.extract_hill
                elif method_name == "jpeg_dct":
                    def jpeg_progress(p, message="", _name=method_name):
                        if progress_callback:
                            base_progress = methods_to_try.index(_name) * (100 / len(methods_to_try))
                            progress_callback(base_progress + p / len(methods_to_try), message)
                    data = JPEGStego.extract_dct(
                        image_path, password, jpeg_progress, cancel_event
                    )
                    if progress_callback:
                        progress_callback(100.0, "✅ Данные успешно найдены методом JPEG DCT!")
                    return data
                else:
                    continue

                def internal_progress(p, message=""):
                    if progress_callback:
                        base_progress = methods_to_try.index(method_name) * (100 / len(methods_to_try))
                        scaled_progress = p / len(methods_to_try)
                        progress_callback(base_progress + scaled_progress, message)

                data = extractor(image_path, password, internal_progress, cancel_event)
                if progress_callback:
                    progress_callback(100.0,
                                      f"✅ Данные успешно найдены методом: {STEGANO_METHODS.get(method_name, method_name)}!")
                return data

            except (ValueError, IndexError, InterruptedError) as e:
                last_error = e
                continue

        if isinstance(last_error, InterruptedError):
            raise last_error
        if last_error:
            raise ValueError(
                f"❌ Не удалось извлечь данные. Возможно, файл не содержит скрытой информации или данные повреждены.\
Последняя ошибка: {last_error}"
            )
        else:
            raise ValueError("❌ Не удалось извлечь данные. Ни один из поддерживаемых методов не подошел.")


# ============================================================================
# РАСШИРЕННАЯ БАЗА СИГНАТУР ФАЙЛОВ (100+ ФОРМАТОВ)
# ============================================================================

# Ограничения для анализа недоверенных файлов. Они защищают интерфейс и
# память от «бомб распаковки», огромных списков и лавинообразного числа
# совпадений при carving.
CARVE_MIN_SIGNATURE_LENGTH = 4
CARVE_MAX_INPUT_BYTES = 16 * 1024 * 1024
CARVE_MAX_MATCHES = 200
OFFICE_METADATA_MAX_XML_BYTES = 2 * 1024 * 1024
ARCHIVE_MAX_INPUT_BYTES = 256 * 1024 * 1024
ARCHIVE_MAX_ENTRIES = 2000
ARCHIVE_MAX_UNCOMPRESSED_BYTES = 1024 * 1024 * 1024
ARCHIVE_MAX_CENTRAL_DIRECTORY_BYTES = 4 * 1024 * 1024

EXTENDED_MAGIC_SIGNATURES = {
    # Изображения
    b'\x89PNG\r\n\x1a\n': ('.png', 'PNG Image', 'image/png'),
    b'\xff\xd8\xff': ('.jpg', 'JPEG Image', 'image/jpeg'),
    b'GIF87a': ('.gif', 'GIF 87a', 'image/gif'),
    b'GIF89a': ('.gif', 'GIF 89a', 'image/gif'),
    b'BM': ('.bmp', 'BMP Image', 'image/bmp'),
    b'\x00\x00\x01\x00': ('.ico', 'Windows Icon', 'image/x-icon'),
    b'\x00\x00\x02\x00': ('.cur', 'Windows Cursor', 'image/x-cursor'),
    b'II*\x00': ('.tif', 'TIFF Little Endian', 'image/tiff'),
    b'MM\x00*': ('.tif', 'TIFF Big Endian', 'image/tiff'),
    b'WEBP': ('.webp', 'WebP Image', 'image/webp'),
    b'\x00\x00\x00\x0c\x00\x00\x00\x01': ('.jp2', 'JPEG 2000', 'image/jp2'),
    b'\xff\x4f\xff\x51': ('.jpx', 'JPEG 2000 Extended', 'image/jpx'),
    b'SID': ('.sid', 'MrSID Image', 'image/x-mrsid'),
    b'\x76\x2f\x31\x01': ('.exr', 'OpenEXR', 'image/x-exr'),
    b'\xdd\x44\x44\x49': ('.dds', 'DirectDraw Surface', 'image/x-dds'),
    b'P1': ('.pbm', 'PBM Image', 'image/x-portable-bitmap'),
    b'P2': ('.pgm', 'PGM Image', 'image/x-portable-graymap'),
    b'P3': ('.ppm', 'PPM Image', 'image/x-portable-pixmap'),
    b'P4': ('.pbm', 'PBM Binary', 'image/x-portable-bitmap'),
    b'P5': ('.pgm', 'PGM Binary', 'image/x-portable-graymap'),
    b'P6': ('.ppm', 'PPM Binary', 'image/x-portable-pixmap'),
    b'P7': ('.pam', 'PAM Image', 'image/x-portable-anymap'),
    b'QOI': ('.qoi', 'Quite OK Image', 'image/x-qoi'),
    b'\x58\x42\x45\x52': ('.xbm', 'X BitMap', 'image/x-xbitmap'),
    b'\x58\x50\x4d\x20': ('.xpm', 'X PixMap', 'image/x-xpixmap'),
    b'\x49\x49\x52\x4f': ('.orf', 'Olympus RAW', 'image/x-olympus-orf'),
    b'\x46\x55\x4a\x49': ('.raf', 'Fujifilm RAW', 'image/x-fuji-raf'),
    b'\x4e\x45\x46': ('.nef', 'Nikon RAW', 'image/x-nikon-nef'),
    b'\x43\x52\x32': ('.cr2', 'Canon RAW v2', 'image/x-canon-cr2'),
    b'\x49\x49\x55\x00': ('.cr3', 'Canon RAW v3', 'image/x-canon-cr3'),
    b'\x73\x72\x32\x00': ('.arw', 'Sony RAW', 'image/x-sony-arw'),
    b'\x50\x45\x54': ('.ptx', 'Pentax RAW', 'image/x-pentax-ptx'),

    # Документы
    b'%PDF': ('.pdf', 'PDF Document', 'application/pdf'),
    b'\xd0\xcf\x11\xe0\xa1\xb1\x1a\xe1': ('.doc', 'MS Office 97-2003', 'application/msword'),
    # OOXML/ODF/JAR — это ZIP-контейнеры; их тип уточняется по содержимому в _refine_zip_type.
    b'{\\rtf': ('.rtf', 'Rich Text Format', 'application/rtf'),
    b'\x09\x00\x00\x00\x02\x00': ('.xls', 'MS Excel 97-2003', 'application/vnd.ms-excel'),
    b'\xa0\x46\x1d\xf0': ('.ppt', 'MS PowerPoint 97-2003', 'application/vnd.ms-powerpoint'),
    b'\xef\xbb\xbf': ('.txt', 'UTF-8 Text', 'text/plain'),
    b'\xff\xfe': ('.txt', 'UTF-16 LE Text', 'text/plain'),
    b'\xfe\xff': ('.txt', 'UTF-16 BE Text', 'text/plain'),
    b'\x00\x00\xfe\xff': ('.txt', 'UTF-32 BE Text', 'text/plain'),
    b'\xff\xfe\x00\x00': ('.txt', 'UTF-32 LE Text', 'text/plain'),

    # Архивы
    b'PK\x03\x04': ('.zip', 'ZIP Archive', 'application/zip'),
    b'PK\x05\x06': ('.zip', 'ZIP Empty', 'application/zip'),
    b'PK\x07\x08': ('.zip', 'ZIP Spanned', 'application/zip'),
    b'Rar!': ('.rar', 'RAR Archive', 'application/vnd.rar'),
    b'Rar!\x1a\x07\x00': ('.rar', 'RAR v5', 'application/vnd.rar'),
    b'7z\xbc\xaf': ('.7z', '7-Zip Archive', 'application/x-7z-compressed'),
    b'\x1f\x8b\x08': ('.gz', 'GZIP Compressed', 'application/gzip'),
    b'BZh': ('.bz2', 'BZIP2 Compressed', 'application/x-bzip2'),
    b'\xfd7zXZ\x00': ('.xz', 'XZ Compressed', 'application/x-xz'),
    b'\x28\xb5\x2f\xfd': ('.zst', 'Zstandard', 'application/zstd'),
    b'ISO': ('.iso', 'ISO Disk Image', 'application/x-iso9660-image'),
    b'\x43\x44\x30\x30\x31': ('.iso', 'CD/DVD Image', 'application/x-iso9660-image'),
    b'\x44\x49\x43\x4d': ('.dmg', 'Apple Disk Image', 'application/x-apple-diskimage'),
    b'\x78\x01': ('.zlib', 'ZLIB Compressed', 'application/zlib'),
    b'\x4c\x5a\x49\x50': ('.lz', 'LZIP Compressed', 'application/x-lzip'),
    b'\x58\x50\x43\x4f\x4d': ('.lzma', 'LZMA Compressed', 'application/x-lzma'),
    b'\x21\x3c\x61\x72\x63\x68\x3e': ('.deb', 'Debian Package', 'application/vnd.debian.binary-package'),
    b'\xce\xfa\xed\xfe': ('.rpm', 'RPM Package', 'application/x-rpm'),

    # Исполняемые файлы
    b'MZ': ('.exe', 'Windows PE', 'application/x-dosexec'),
    b'\x7fELF': ('.elf', 'ELF Executable', 'application/x-executable'),
    b'\xca\xfe\xba\xbe': ('.class', 'Java Class', 'application/java-vm'),
    b'\xfe\xed\xfa\xce': ('.macho', 'Mach-O 32-bit', 'application/x-mach-binary'),
    b'\xfe\xed\xfa\xcf': ('.macho', 'Mach-O 64-bit', 'application/x-mach-binary'),
    b'\xcf\xfa\xed\xfe': ('.macho', 'Mach-O Fat', 'application/x-mach-binary'),
    b'\x23\x21': ('.sh', 'Shell Script', 'application/x-sh'),
    b'\x23\x21\x2f': ('.py', 'Python Script', 'text/x-python'),
    b'\x23\x21\x2f\x75\x73\x72\x2f\x62\x69\x6e': ('.pl', 'Perl Script', 'text/x-perl'),
    b'\x23\x21\x2f\x62\x69\x6e': ('.sh', 'Bash Script', 'application/x-sh'),

    # Аудио/Видео
    b'RIFF': ('.wav', 'WAV Audio', 'audio/wav'),
    b'\xff\xfb': ('.mp3', 'MP3 Audio', 'audio/mpeg'),
    b'\xff\xfa': ('.mp3', 'MP3 Audio', 'audio/mpeg'),
    b'\xff\xf3': ('.mp3', 'MP3 Audio', 'audio/mpeg'),
    b'\xff\xf2': ('.mp3', 'MP3 Audio', 'audio/mpeg'),
    b'ID3': ('.mp3', 'MP3 with ID3', 'audio/mpeg'),
    b'OggS': ('.ogg', 'OGG Audio', 'audio/ogg'),
    b'fLaC': ('.flac', 'FLAC Audio', 'audio/flac'),
    b'\x30\x26\xb2\x75\x8e\x66\xcf\x11': ('.wma', 'Windows Media Audio', 'audio/x-ms-wma'),
    b'\x00\x00\x00\x18ftypmp4': ('.mp4', 'MP4 Video', 'video/mp4'),
    b'\x00\x00\x00\x1cftypmp4': ('.mp4', 'MP4 Video', 'video/mp4'),
    b'\x00\x00\x00\x20ftypisom': ('.mp4', 'MP4 ISO', 'video/mp4'),
    b'\x00\x00\x00\x14ftyp': ('.mp4', 'MP4 Generic', 'video/mp4'),
    b'\x00\x00\x00\x18ftypM4V': ('.m4v', 'M4V Video', 'video/x-m4v'),
    b'\x00\x00\x00\x18ftypM4A': ('.m4a', 'M4A Audio', 'audio/mp4'),
    b'\x1a\x45\xdf\xa3': ('.mkv', 'Matroska', 'video/x-matroska'),
    b'AVI ': ('.avi', 'AVI Video', 'video/x-msvideo'),
    b'\x46\x4c\x56\x01': ('.flv', 'Flash Video', 'video/x-flv'),
    b'\x00\x00\x00\x14ftyp3g': ('.3gp', '3GP Video', 'video/3gpp'),
    b'\x52\x54\x53\x50': ('.rts', 'RealText', 'application/x-realtext'),
    b'\x2e\x52\x45\x43': ('.rm', 'RealMedia', 'application/vnd.rn-realmedia'),
    b'\x49\x49\x52\x4f\x08\x00\x00\x00': ('.orf', 'Olympus ORF', 'image/x-olympus-orf'),

    # Базы данных
    b'\x53\x51\x4c\x69\x74\x65\x20\x66\x6f\x72\x6d\x61\x74\x20\x33\x00': (
        '.sqlite', 'SQLite 3', 'application/x-sqlite3'),
    b'\x53\x51\x4c\x69\x74\x65\x20\x66\x6f\x72\x6d\x61\x74\x20\x32\x00': (
        '.sqlite', 'SQLite 2', 'application/x-sqlite3'),
    b'\x00\x06\x15\x61': ('.mdb', 'MS Access', 'application/x-msaccess'),
    b'\x00\x01\x00\x00\x53\x74\x61\x6e': ('.mdf', 'SQL Server', 'application/x-sql-server'),
    b'\x4d\x59\x53\x51': ('.myd', 'MySQL Data', 'application/x-myisam'),
    b'\xfe\x07\x01\x00': ('.fp7', 'FileMaker Pro', 'application/vnd.filemaker.fmp12'),

    # Диск-образы
    b'\x56\x4d\x44\x4b': ('.vmdk', 'VMware Disk', 'application/x-vmware-vmdk'),
    b'\x63\x69\x72\x63\x6f\x76': ('.vdi', 'VirtualBox Disk', 'application/x-virtualbox-vdi'),
    b'\x78\x65\x6e\x63\x6f\x6e\x65\x63\x74': ('.vhd', 'Virtual PC Disk', 'application/x-virtualpc-vhd'),
    b'\x76\x68\x64\x78\x66\x69\x6c\x65': ('.vhdx', 'Hyper-V Disk', 'application/x-hyper-v-vhdx'),
    b'\x46\x49\x4c\x45': ('.raw', 'Raw Disk Image', 'application/x-raw-disk-image'),
    b'\x45\x56\x46\x09\x0d\x0a\xff\x00': ('.evtx', 'Windows Event Log', 'application/x-evtx'),

    # Шифрованные файлы
    b'\x8d\x11\x36\x00': ('.gpg', 'GPG Encrypted', 'application/pgp-encrypted'),
    b'\xc0\x17\xcf\x13': ('.pgp', 'PGP Encrypted', 'application/pgp-encrypted'),
    b'\x53\x61\x6c\x74\x65\x64\x5f\x5f': ('.enc', 'OpenSSL Encrypted', 'application/x-openssl'),
    b'\x41\x45\x53\x00': ('.aes', 'AES Encrypted', 'application/x-aes'),
    b'\x56\x65\x72\x61\x43\x72\x79\x70\x74': ('.vcr', 'VeraCrypt', 'application/x-veracrypt'),
    b'\x42\x4c\x46\x48': ('.blf', 'BitLocker', 'application/x-bitlocker'),

    # Мобильные
    b'\x62\x70\x6c\x69\x73\x74': ('.plist', 'Apple Property List', 'application/x-plist'),
    b'\x61\x74\x74\x61\x63\x68\x65\x64\x5f\x64\x61\x74\x61\x62\x61\x73\x65': (
        '.db', 'iOS Attached DB', 'application/x-sqlite3'),
    b'\x41\x6e\x64\x72\x6f\x69\x64': ('.apk', 'Android Package', 'application/vnd.android.package-archive'),
    b'\x49\x50\x48\x4f\x4e\x45': ('.ipa', 'iOS App', 'application/x-ios-app'),
    b'\x6d\x65\x73\x73\x61\x67\x65\x73\x2e\x64\x62': ('.db', 'SMS Database', 'application/x-sqlite3'),

    # Лог-файлы
    b'\x4c\x6f\x67\x20\x46\x69\x6c\x65\x00': ('.evtx', 'Windows Event', 'application/x-evtx'),
    b'\x23\x20\x53\x79\x73\x74\x65\x6d': ('.log', 'System Log', 'text/plain'),
    b'\x3c\x3f\x78\x6d\x6c': ('.xml', 'XML Log', 'application/xml'),
    b'\x7b\x0a\x20\x20\x22': ('.json', 'JSON Log', 'application/json'),

    # Специальные
    b'\x00\x00\x00\x00\x00\x00\x00\x00': ('.null', 'Null/Empty', 'application/octet-stream'),
    b'\xff\xff\xff\xff\xff\xff\xff\xff': ('.fill', 'Filled', 'application/octet-stream'),
}

# ============================================================================
# СЛОВАРЬ ДЛЯ PASSPHRASE ГЕНЕРАТОРА (Русский + English)
# ============================================================================

PASSPHRASE_WORDS_RU = [
    'лес', 'гора', 'река', 'море', 'небо', 'звезда', 'луна', 'солнце',
    'ветер', 'огонь', 'вода', 'земля', 'камень', 'дерево', 'цветок',
    'птица', 'рыба', 'зверь', 'дом', 'город', 'путь', 'мост', 'ключ',
    'дверь', 'окно', 'стол', 'книга', 'ручка', 'бумага', 'время',
    'день', 'ночь', 'утро', 'вечер', 'год', 'месяц', 'неделя',
    'счастье', 'радость', 'любовь', 'дружба', 'семья', 'работа',
    'мечта', 'цель', 'план', 'идея', 'мысль', 'слово', 'звук',
    'свет', 'тьма', 'цвет', 'форма', 'размер', 'вес', 'скорость',
    'сила', 'мощь', 'энергия', 'жизнь', 'смерть', 'рождение',
    'начало', 'конец', 'центр', 'край', 'верх', 'низ', 'лево', 'право'
]

PASSPHRASE_WORDS_EN = [
    'forest', 'mountain', 'river', 'ocean', 'sky', 'star', 'moon', 'sun',
    'wind', 'fire', 'water', 'earth', 'stone', 'tree', 'flower',
    'bird', 'fish', 'animal', 'house', 'city', 'road', 'bridge', 'key',
    'door', 'window', 'table', 'book', 'pen', 'paper', 'time',
    'day', 'night', 'morning', 'evening', 'year', 'month', 'week',
    'happy', 'joy', 'love', 'friend', 'family', 'work',
    'dream', 'goal', 'plan', 'idea', 'thought', 'word', 'sound',
    'light', 'dark', 'color', 'shape', 'size', 'weight', 'speed',
    'power', 'energy', 'life', 'death', 'birth',
    'start', 'end', 'center', 'edge', 'top', 'bottom', 'left', 'right', 'occulto', 'MustaNG'
]


class IBToolsTab:
    """
    Профессиональный набор инструментов для специалиста ИБ (Версия 2.0 Pro)

    Инструменты:
    1.  Калькулятор хешей (12+ алгоритмов, пакетное хеширование, сравнение)
    2.  Генератор паролей (8 типов, проверка стойкости, passphrase)
    3.  Валидатор сигнатур (100+ форматов, carving, PE/ELF анализ)
    4.  Кодировщик (10+ кодировок, файлы, пакетная обработка)
    5.  Метаданные (EXIF, IPTC, XMP, Office, PDF, миниатюры)
    6.  Анализ энтропии (обнаружение шифрования/сжатия)
    7.  Извлечение строк (regex, Unicode, экспорт)
    8.  Стеганоанализ (RS-анализ, chi-square, визуальный)
    9.  PE-анализатор (заголовки, секции, импорты, экспорты)
    10. Архив-анализатор (содержимое без распаковки)
    11. Генератор UUID/GUID (все версии, RFC 4122)
    12. Конвертер времени Unix (все форматы, часовые пояса)
    13. IP/Domain инструменты (валидация, конвертация)
    """

    # Классные переменные для кэширования
    _metadata_cache: Dict[str, Tuple[dict, float]] = {}
    _hash_history: List[dict] = []
    _password_history: List[dict] = []
    _CACHE_TTL = 300  # 5 минут

    # Расширенные алгоритмы хеширования
    HASH_ALGORITHMS = [
        'md5', 'sha1', 'sha224', 'sha256', 'sha384', 'sha512',
        'sha3_256', 'sha3_512', 'blake2b', 'blake2s', 'ripemd160'
    ]

    # Уровни безопасности паролей
    PASSWORD_STRENGTH = {
        0: ('Очень слабый', '#ff4444'),
        1: ('Слабый', '#ff8800'),
        2: ('Средний', '#ffcc00'),
        3: ('Хороший', '#88cc00'),
        4: ('Очень хороший', '#44cc44')
    }

    def __init__(self, parent, app):
        self.parent = parent
        self.app = app
        self.colors = app.colors
        self.log_manager = getattr(app, 'log_manager', None)

        # Переменные для инструментов
        self.hash_variables = {}
        self.password_variables = {}
        self.encoding_variables = {}
        self.metadata_variables = {}

        self.setup_ui()

    def setup_ui(self):
        """Создает улучшенный интерфейс вкладки с 13 инструментами"""
        # Основной контейнер с прокруткой
        main_canvas = tk.Canvas(self.parent, bg=self.colors["bg"], highlightthickness=0)
        main_scrollbar = ttk.Scrollbar(self.parent, orient="vertical", command=main_canvas.yview)
        scrollable_frame = ttk.Frame(main_canvas, style="Card.TFrame")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: main_canvas.configure(scrollregion=main_canvas.bbox("all"))
        )

        self.app._register_scroll_area(main_canvas, scrollable_frame)
        main_canvas.configure(yscrollcommand=main_scrollbar.set)

        main_canvas.pack(side="left", fill="both", expand=True, padx=5, pady=5)
        main_scrollbar.pack(side="right", fill="y")

        # Заголовок вкладки
        header_frame = ttk.Frame(scrollable_frame, style="Card.TFrame")
        header_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(
            header_frame,
            text="🛡️ Инструменты Информационной Безопасности Pro",
            font=("Segoe UI", 18, "bold"),
            foreground=self.colors["accent"]
        ).pack(anchor="w")

        ttk.Label(
            header_frame,
            text="Профессиональный набор утилит для цифровой криминалистики и анализа безопасности",
            style="Secondary.TLabel"
        ).pack(anchor="w", pady=(5, 0))

        # Создаем Notebook для группировки инструментов
        tools_notebook = ttk.Notebook(scrollable_frame, style="TNotebook")
        tools_notebook.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        # === ГРУППА 1: КРИПТОГРАФИЯ ===
        crypto_frame = ttk.Frame(tools_notebook, style="Card.TFrame")
        tools_notebook.add(crypto_frame, text="🔐 Криптография")
        crypto_notebook = ttk.Notebook(crypto_frame, style="TNotebook")
        crypto_notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Хеш-калькулятор
        self.hash_frame = ttk.Frame(crypto_notebook, style="Card.TFrame")
        crypto_notebook.add(self.hash_frame, text="🔐 Хеш-калькулятор")
        self.create_hash_tool()

        # Генератор паролей
        self.pass_frame = ttk.Frame(crypto_notebook, style="Card.TFrame")
        crypto_notebook.add(self.pass_frame, text="🔑 Генератор паролей")
        self.create_password_tool()

        # UUID/GUID генератор
        self.uuid_frame = ttk.Frame(crypto_notebook, style="Card.TFrame")
        crypto_notebook.add(self.uuid_frame, text="🆔 Генератор UUID/GUID")
        self.create_uuid_tool()

        # === ГРУППА 2: АНАЛИЗ ФАЙЛОВ ===
        analysis_frame = ttk.Frame(tools_notebook, style="Card.TFrame")
        tools_notebook.add(analysis_frame, text="🔬 Анализ файлов")
        analysis_notebook = ttk.Notebook(analysis_frame, style="TNotebook")
        analysis_notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Валидатор сигнатур
        self.sig_frame = ttk.Frame(analysis_notebook, style="Card.TFrame")
        analysis_notebook.add(self.sig_frame, text="🕵️ Валидатор сигнатур")
        self.create_signature_tool()

        # Анализ энтропии
        self.entropy_frame = ttk.Frame(analysis_notebook, style="Card.TFrame")
        analysis_notebook.add(self.entropy_frame, text="📊 Анализ энтропии")
        self.create_entropy_tool()

        # Извлечение строк
        self.strings_frame = ttk.Frame(analysis_notebook, style="Card.TFrame")
        analysis_notebook.add(self.strings_frame, text="🔤 Извлечение строк")
        self.create_strings_tool()

        # PE-анализатор
        self.pe_frame = ttk.Frame(analysis_notebook, style="Card.TFrame")
        analysis_notebook.add(self.pe_frame, text="💾 PE-анализатор")
        self.create_pe_tool()

        # Архив-анализатор
        self.archive_frame = ttk.Frame(analysis_notebook, style="Card.TFrame")
        analysis_notebook.add(self.archive_frame, text="📦 Архив-анализатор")
        self.create_archive_tool()

        # === ГРУППА 3: ДАННЫЕ И КОДИРОВАНИЕ ===
        data_frame = ttk.Frame(tools_notebook, style="Card.TFrame")
        tools_notebook.add(data_frame, text="🔄 Данные и кодирование")
        data_notebook = ttk.Notebook(data_frame, style="TNotebook")
        data_notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Кодировщик
        self.enc_frame = ttk.Frame(data_notebook, style="Card.TFrame")
        data_notebook.add(self.enc_frame, text="🔣 Кодировщик")
        self.create_encoding_tool()

        # Метаданные
        self.meta_frame = ttk.Frame(data_notebook, style="Card.TFrame")
        data_notebook.add(self.meta_frame, text="🔍 Метаданные")
        self.create_metadata_tool()

        # Конвертер времени
        self.time_frame = ttk.Frame(data_notebook, style="Card.TFrame")
        data_notebook.add(self.time_frame, text="⏱️ Конвертер времени")
        self.create_time_tool()

        # === ГРУППА 4: СЕТЕВЫЕ ИНСТРУМЕНТЫ ===
        network_frame = ttk.Frame(tools_notebook, style="Card.TFrame")
        tools_notebook.add(network_frame, text="🌐 Сетевые инструменты")
        network_notebook = ttk.Notebook(network_frame, style="TNotebook")
        network_notebook.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # IP/Domain инструменты
        self.ip_frame = ttk.Frame(network_notebook, style="Card.TFrame")
        network_notebook.add(self.ip_frame, text="🌐 IP/Domain")
        self.create_ip_tool()

        # Стеганоанализ
        self.steg_frame = ttk.Frame(network_notebook, style="Card.TFrame")
        network_notebook.add(self.steg_frame, text="🔎 Стеганоанализ")
        self.create_steganalysis_tool()

        # История операций
        self.history_frame = ttk.Frame(scrollable_frame, style="Card.TFrame")
        self.history_frame.pack(fill=tk.X, pady=(15, 0))
        self.create_history_panel()

    # =========================================================================
    # 1. ХЕШ-КАЛЬКУЛЯТОР (УЛУЧШЕННЫЙ)
    # =========================================================================

    def create_hash_tool(self):
        """Создаёт улучшенный хеш-калькулятор с пакетным хешированием"""
        # Выбор файлов
        file_frame = ttk.LabelFrame(self.hash_frame, text="📂 Файлы для хеширования", padding=10)
        file_frame.pack(fill=tk.X, padx=10, pady=10)

        self.hash_file_list = []
        file_listbox_frame = ttk.Frame(file_frame)
        file_listbox_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.hash_file_listbox = tk.Listbox(
            file_listbox_frame,
            height=6,
            font=("Consolas", 9),
            selectmode=tk.EXTENDED
        )
        hash_scrollbar = ttk.Scrollbar(file_listbox_frame, orient="vertical", command=self.hash_file_listbox.yview)
        self.hash_file_listbox.configure(yscrollcommand=hash_scrollbar.set)

        self.hash_file_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        hash_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        file_btn_frame = ttk.Frame(file_frame)
        file_btn_frame.pack(fill=tk.X)

        ttk.Button(file_btn_frame, text="📂 Добавить файлы", command=self.select_hash_files).pack(side=tk.LEFT, padx=2)
        ttk.Button(file_btn_frame, text="📁 Добавить папку", command=self.select_hash_folder).pack(side=tk.LEFT, padx=2)
        ttk.Button(file_btn_frame, text="🗑️ Удалить выбранное", command=self.remove_hash_files).pack(side=tk.LEFT,
                                                                                                     padx=2)
        ttk.Button(file_btn_frame, text="🗑️ Очистить всё", command=self.clear_hash_files).pack(side=tk.LEFT, padx=2)

        # Текст для хеширования
        text_frame = ttk.LabelFrame(self.hash_frame, text="📝 Или текст", padding=10)
        text_frame.pack(fill=tk.X, padx=10, pady=10)

        self.hash_text_input = scrolledtext.ScrolledText(
            text_frame,
            height=4,
            font=("Consolas", 10),
            bg=self.colors["card"],
            fg=self.colors["text"]
        )
        self.hash_text_input.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Выбор алгоритмов
        algo_frame = ttk.LabelFrame(self.hash_frame, text="🔐 Алгоритмы", padding=10)
        algo_frame.pack(fill=tk.X, padx=10, pady=10)

        self.hash_algos_vars = {}
        algo_container = ttk.Frame(algo_frame)
        algo_container.pack(fill=tk.X)

        for i, algo in enumerate(self.HASH_ALGORITHMS):
            var = tk.BooleanVar(value=True if algo in ['md5', 'sha256', 'sha512'] else False)
            self.hash_algos_vars[algo] = var
            chk = ttk.Checkbutton(algo_container, text=algo.upper(), variable=var)
            chk.grid(row=i // 4, column=i % 4, sticky="w", padx=5, pady=2)

        # Сравнение с эталоном
        compare_frame = ttk.LabelFrame(self.hash_frame, text="⚖️ Сравнение с эталоном", padding=10)
        compare_frame.pack(fill=tk.X, padx=10, pady=10)

        self.hash_compare_var = tk.StringVar()
        compare_entry = ttk.Entry(compare_frame, textvariable=self.hash_compare_var, width=80)
        compare_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        ttk.Button(compare_frame, text="🔍 Сравнить", command=self.compare_hash).pack(side=tk.LEFT)

        # Результаты
        res_frame = ttk.LabelFrame(self.hash_frame, text="📊 Результаты", padding=10)
        res_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        columns = ("Файл", "Алгоритм", "Хеш", "Статус")
        self.hash_tree = ttk.Treeview(res_frame, columns=columns, show="headings", height=10)

        for col in columns:
            self.hash_tree.heading(col, text=col)

        self.hash_tree.column("Файл", width=200, anchor=tk.W)
        self.hash_tree.column("Алгоритм", width=100, anchor=tk.CENTER)
        self.hash_tree.column("Хеш", width=400, anchor=tk.W)
        self.hash_tree.column("Статус", width=80, anchor=tk.CENTER)

        hash_scroll_y = ttk.Scrollbar(res_frame, orient="vertical", command=self.hash_tree.yview)
        self.hash_tree.configure(yscrollcommand=hash_scroll_y.set)

        self.hash_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        hash_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопки действий
        btn_frame = ttk.Frame(self.hash_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text="🚀 Рассчитать хеши", style="Accent.TButton",
                   command=self.calculate_hashes).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Копировать выбранное", command=self.copy_hash_selected).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Копировать всё", command=self.copy_all_hashes).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📤 Экспорт", command=self.export_hashes).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📚 История", command=self.show_hash_history).pack(side=tk.LEFT, padx=5)

    def select_hash_files(self):
        """Выбирает несколько файлов для хеширования"""
        files = filedialog.askopenfilenames(
            title="Выберите файлы",
            filetypes=[("Все файлы", "*.*")],
            initialdir=getattr(self.app, 'last_open_dir', os.path.expanduser("~"))
        )
        for f in files:
            if f not in self.hash_file_list:
                self.hash_file_list.append(f)
                self.hash_file_listbox.insert(tk.END, os.path.basename(f))
        if files:
            setattr(self.app, 'last_open_dir', os.path.dirname(files[0]))

    def select_hash_folder(self):
        """Выбирает папку для рекурсивного хеширования"""
        folder = filedialog.askdirectory(
            title="Выберите папку",
            initialdir=getattr(self.app, 'last_open_dir', os.path.expanduser("~"))
        )
        if folder:
            for root, dirs, files in os.walk(folder):
                for f in files:
                    path = os.path.join(root, f)
                    if path not in self.hash_file_list:
                        self.hash_file_list.append(path)
                        self.hash_file_listbox.insert(tk.END, os.path.relpath(path, folder))
            setattr(self.app, 'last_open_dir', folder)

    def remove_hash_files(self):
        """Удаляет выбранные файлы из списка"""
        selection = self.hash_file_listbox.curselection()
        for i in reversed(selection):
            del self.hash_file_list[i]
            self.hash_file_listbox.delete(i)

    def clear_hash_files(self):
        """Очищает весь список файлов"""
        self.hash_file_list.clear()
        self.hash_file_listbox.delete(0, tk.END)

    def calculate_hashes(self):
        """Рассчитывает хеши для файлов и/или текста"""
        # Очистка результатов
        for item in self.hash_tree.get_children():
            self.hash_tree.delete(item)

        selected_algos = [algo for algo, var in self.hash_algos_vars.items() if var.get()]
        if not selected_algos:
            messagebox.showwarning("⚠️ Внимание", "Выберите хотя бы один алгоритм хеширования")
            return

        results = []
        start_time = time.time()

        # Хеширование файлов
        for file_path in self.hash_file_list:
            if not os.path.exists(file_path):
                continue

            try:
                with open(file_path, 'rb') as f:
                    data = f.read()

                for algo in selected_algos:
                    try:
                        h = hashlib.new(algo)
                        h.update(data)
                        hex_digest = h.hexdigest()

                        # Проверка на совпадение с эталоном
                        status = "✅"
                        if self.hash_compare_var.get():
                            if hex_digest.lower() == self.hash_compare_var.get().lower():
                                status = "✅ СОВПАДЕНИЕ"
                            else:
                                status = "❌ НЕТ"

                        self.hash_tree.insert("", tk.END, values=(
                            os.path.basename(file_path),
                            algo.upper(),
                            hex_digest,
                            status
                        ))
                        results.append({
                            'file': file_path,
                            'algorithm': algo,
                            'hash': hex_digest,
                            'status': status,
                            'timestamp': datetime.now().isoformat()
                        })
                    except Exception as e:
                        self.hash_tree.insert("", tk.END, values=(
                            os.path.basename(file_path),
                            algo.upper(),
                            f"Ошибка: {str(e)}",
                            "❌"
                        ))
            except Exception as e:
                self.hash_tree.insert("", tk.END, values=(
                    os.path.basename(file_path),
                    "ERROR",
                    str(e),
                    "❌"
                ))

        # Хеширование текста
        text_data = self.hash_text_input.get("1.0", tk.END).strip().encode('utf-8')
        if text_data:
            for algo in selected_algos:
                try:
                    h = hashlib.new(algo)
                    h.update(text_data)
                    hex_digest = h.hexdigest()

                    status = "✅"
                    if self.hash_compare_var.get():
                        if hex_digest.lower() == self.hash_compare_var.get().lower():
                            status = "✅ СОВПАДЕНИЕ"
                        else:
                            status = "❌ НЕТ"

                    self.hash_tree.insert("", tk.END, values=(
                        "[Текст]",
                        algo.upper(),
                        hex_digest,
                        status
                    ))
                    results.append({
                        'file': '[TEXT]',
                        'algorithm': algo,
                        'hash': hex_digest,
                        'status': status,
                        'timestamp': datetime.now().isoformat()
                    })
                except Exception as e:
                    self.hash_tree.insert("", tk.END, values=(
                        "[Текст]",
                        algo.upper(),
                        f"Ошибка: {str(e)}",
                        "❌"
                    ))

        # Сохранение в историю
        if results:
            IBToolsTab._hash_history.extend(results)
            if len(IBToolsTab._hash_history) > 1000:
                IBToolsTab._hash_history = IBToolsTab._hash_history[-1000:]

        elapsed = time.time() - start_time
        getattr(self.app, 'show_toast', lambda x: None)(f"✅ Хеши рассчитаны за {elapsed:.2f}с")

    def compare_hash(self):
        """Сравнивает вычисленные хеши с эталоном"""
        if not self.hash_compare_var.get():
            messagebox.showwarning("⚠️ Внимание", "Введите хеш для сравнения")
            return

        self.calculate_hashes()

    def copy_hash_selected(self):
        """Копирует выбранный хеш в буфер обмена"""
        selection = self.hash_tree.selection()
        if not selection:
            messagebox.showwarning("⚠️ Внимание", "Выберите строку для копирования")
            return

        item = self.hash_tree.item(selection[0])
        values = item['values']
        if len(values) >= 3:
            self.parent.clipboard_clear()
            self.parent.clipboard_append(values[2])
            getattr(self.app, 'show_toast', lambda x: None)("✅ Хеш скопирован")

    def copy_all_hashes(self):
        """Копирует все хеши в буфер обмена"""
        text = ""
        for item in self.hash_tree.get_children():
            values = self.hash_tree.item(item, 'values')
            if len(values) >= 3:
                text += f"{values[0]} ({values[1]}): {values[2]}\n"

        if text:
            self.parent.clipboard_clear()
            self.parent.clipboard_append(text)
            getattr(self.app, 'show_toast', lambda x: None)("✅ Все хеши скопированы")

    def export_hashes(self):
        """Экспортирует результаты хеширования"""
        if not self.hash_tree.get_children():
            messagebox.showwarning("⚠️ Внимание", "Нет результатов для экспорта")
            return

        filetypes = [
            ("JSON", "*.json"),
            ("CSV", "*.csv"),
            ("Текст", "*.txt")
        ]

        path = filedialog.asksaveasfilename(
            title="Экспорт хешей",
            defaultextension=".json",
            filetypes=filetypes,
            initialdir=getattr(self.app, 'last_save_dir', os.path.expanduser("~"))
        )

        if not path:
            return

        try:
            ext = os.path.splitext(path)[1].lower()

            if ext == '.json':
                data = []
                for item in self.hash_tree.get_children():
                    values = self.hash_tree.item(item, 'values')
                    data.append({
                        'file': values[0],
                        'algorithm': values[1],
                        'hash': values[2],
                        'status': values[3]
                    })
                with open(path, 'w', encoding='utf-8') as f:
                    json.dump(data, f, indent=2, ensure_ascii=False)

            elif ext == '.csv':
                with open(path, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.writer(f)
                    writer.writerow(["Файл", "Алгоритм", "Хеш", "Статус"])
                    for item in self.hash_tree.get_children():
                        values = self.hash_tree.item(item, 'values')
                        writer.writerow(values)

            else:  # txt
                with open(path, 'w', encoding='utf-8') as f:
                    for item in self.hash_tree.get_children():
                        values = self.hash_tree.item(item, 'values')
                        f.write(f"{values[0]} ({values[1]}): {values[2]} [{values[3]}]\n")

            setattr(self.app, 'last_save_dir', os.path.dirname(path))
            getattr(self.app, 'show_toast', lambda x: None)(f"✅ Экспортировано в {os.path.basename(path)}")

            if self.log_manager:
                self.log_manager.add_entry("hash_export", "success", {"file": path, "format": ext})

        except Exception as e:
            messagebox.showerror("❌ Ошибка", f"Не удалось экспортировать: {str(e)}")

    def show_hash_history(self):
        """Показывает историю хеширования"""
        if not IBToolsTab._hash_history:
            messagebox.showinfo("ℹ️ История", "История пуста")
            return

        history_window = tk.Toplevel(self.parent)
        history_window.title("📚 История хеширования")
        history_window.geometry("800x500")
        history_window.transient(self.parent)

        text = scrolledtext.ScrolledText(
            history_window,
            font=("Consolas", 9),
            bg=self.colors["card"],
            fg=self.colors["text"]
        )
        text.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        for entry in reversed(IBToolsTab._hash_history[-100:]):
            text.insert(tk.END,
                        f"{entry['timestamp']} | {entry['file']} | {entry['algorithm']} | {entry['hash'][:16]}...\n")

        text.config(state='disabled')

        ttk.Button(
            history_window,
            text="🗑️ Очистить историю",
            command=lambda: self.clear_hash_history(history_window)
        ).pack(pady=10)

    def clear_hash_history(self, window):
        """Очищает историю хеширования"""
        IBToolsTab._hash_history.clear()
        window.destroy()
        getattr(self.app, 'show_toast', lambda x: None)("✅ История очищена")

    # =========================================================================
    # 2. ГЕНЕРАТОР ПАРОЛЕЙ (УЛУЧШЕННЫЙ)
    # =========================================================================

    def create_password_tool(self):
        """Создаёт улучшенный генератор паролей с проверкой стойкости"""
        # Настройки
        settings_frame = ttk.LabelFrame(self.pass_frame, text="⚙️ Настройки генерации", padding=10)
        settings_frame.pack(fill=tk.X, padx=10, pady=10)

        # Тип генератора
        type_frame = ttk.Frame(settings_frame)
        type_frame.pack(fill=tk.X, pady=5)

        ttk.Label(type_frame, text="Тип генератора:").pack(side=tk.LEFT, padx=(0, 10))

        self.pass_gen_type = tk.StringVar(value="random")
        ttk.Radiobutton(type_frame, text="Случайный", variable=self.pass_gen_type,
                        value="random", command=self.toggle_password_options).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(type_frame, text="Passphrase", variable=self.pass_gen_type,
                        value="passphrase", command=self.toggle_password_options).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(type_frame, text="PIN-код", variable=self.pass_gen_type,
                        value="pin", command=self.toggle_password_options).pack(side=tk.LEFT, padx=5)
        ttk.Radiobutton(type_frame, text="XKCD-стиль", variable=self.pass_gen_type,
                        value="xkcd", command=self.toggle_password_options).pack(side=tk.LEFT, padx=5)

        # Опции для случайного пароля
        self.random_opt_frame = ttk.Frame(settings_frame)
        self.random_opt_frame.pack(fill=tk.X, pady=5)

        # Длина
        len_frame = ttk.Frame(self.random_opt_frame)
        len_frame.pack(fill=tk.X, pady=5)

        ttk.Label(len_frame, text="Длина:").pack(side=tk.LEFT)
        self.pass_len = tk.IntVar(value=16)
        len_scale = ttk.Scale(len_frame, from_=8, to=128, variable=self.pass_len,
                              orient=tk.HORIZONTAL, command=lambda e: self.update_pass_preview())
        len_scale.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=10)
        self.pass_len_label = ttk.Label(len_frame, text="16", width=3)
        self.pass_len_label.pack(side=tk.LEFT)

        # Символы
        opt_frame = ttk.Frame(self.random_opt_frame)
        opt_frame.pack(fill=tk.X, pady=5)

        self.use_upper = tk.BooleanVar(value=True)
        self.use_lower = tk.BooleanVar(value=True)
        self.use_digits = tk.BooleanVar(value=True)
        self.use_special = tk.BooleanVar(value=True)
        self.exclude_ambiguous = tk.BooleanVar(value=False)

        ttk.Checkbutton(opt_frame, text="A-Z", variable=self.use_upper).pack(side=tk.LEFT, padx=5)
        ttk.Checkbutton(opt_frame, text="a-z", variable=self.use_lower).pack(side=tk.LEFT, padx=5)
        ttk.Checkbutton(opt_frame, text="0-9", variable=self.use_digits).pack(side=tk.LEFT, padx=5)
        ttk.Checkbutton(opt_frame, text="!@#", variable=self.use_special).pack(side=tk.LEFT, padx=5)
        ttk.Checkbutton(opt_frame, text="❌ Без похожих", variable=self.exclude_ambiguous).pack(side=tk.LEFT, padx=5)

        # Опции для passphrase
        self.passphrase_opt_frame = ttk.Frame(settings_frame)

        ttk.Label(self.passphrase_opt_frame, text="Количество слов:").pack(side=tk.LEFT, padx=(0, 10))
        self.passphrase_words = tk.IntVar(value=4)
        words_spin = ttk.Spinbox(self.passphrase_opt_frame, from_=3, to=10,
                                 textvariable=self.passphrase_words, width=5)
        words_spin.pack(side=tk.LEFT, padx=5)

        ttk.Label(self.passphrase_opt_frame, text="Язык:").pack(side=tk.LEFT, padx=(20, 10))
        self.passphrase_lang = tk.StringVar(value="mixed")
        ttk.Combobox(self.passphrase_opt_frame, textvariable=self.passphrase_lang,
                     values=["mixed", "russian", "english"], width=10).pack(side=tk.LEFT)

        ttk.Label(self.passphrase_opt_frame, text="Разделитель:").pack(side=tk.LEFT, padx=(20, 10))
        self.passphrase_sep = tk.StringVar(value="-")
        ttk.Entry(self.passphrase_opt_frame, textvariable=self.passphrase_sep, width=5).pack(side=tk.LEFT)

        # Опции для PIN
        self.pin_opt_frame = ttk.Frame(settings_frame)

        ttk.Label(self.pin_opt_frame, text="Длина PIN:").pack(side=tk.LEFT, padx=(0, 10))
        self.pin_len = tk.IntVar(value=6)
        pin_spin = ttk.Spinbox(self.pin_opt_frame, from_=4, to=12,
                               textvariable=self.pin_len, width=5)
        pin_spin.pack(side=tk.LEFT)

        # Пользовательские символы
        custom_frame = ttk.Frame(settings_frame)
        custom_frame.pack(fill=tk.X, pady=5)

        ttk.Label(custom_frame, text="Доп. символы:").pack(side=tk.LEFT)
        self.custom_chars = tk.StringVar(value="")
        ttk.Entry(custom_frame, textvariable=self.custom_chars, width=30).pack(side=tk.LEFT, padx=5)

        # Результат
        res_frame = ttk.LabelFrame(self.pass_frame, text="🔑 Результат", padding=10)
        res_frame.pack(fill=tk.X, padx=10, pady=10)

        self.pass_result_var = tk.StringVar()
        res_entry = ttk.Entry(res_frame, textvariable=self.pass_result_var,
                              font=("Consolas", 14), state='readonly')
        res_entry.pack(fill=tk.X, pady=5)

        # Индикатор стойкости
        strength_frame = ttk.Frame(res_frame)
        strength_frame.pack(fill=tk.X, pady=5)

        self.strength_label = ttk.Label(strength_frame, text="Стойкость: -", font=("Segoe UI", 11, "bold"))
        self.strength_label.pack(side=tk.LEFT, padx=(0, 10))

        self.entropy_label = ttk.Label(strength_frame, text="Энтропия: 0 бит")
        self.entropy_label.pack(side=tk.LEFT, padx=(0, 10))

        self.crack_time_label = ttk.Label(strength_frame, text="Время взлома: -")
        self.crack_time_label.pack(side=tk.LEFT)

        # Прогресс-бар стойкости
        self.strength_bar = ttk.Progressbar(res_frame, orient="horizontal",
                                            length=400, mode="determinate")
        self.strength_bar.pack(fill=tk.X, pady=5)

        # Кнопки
        btn_frame = ttk.Frame(self.pass_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text="🎲 Сгенерировать", style="Accent.TButton",
                   command=self.generate_password).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Копировать", command=self.copy_password).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Сохранить", command=self.save_password).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📊 Проверить стойкость", command=self.check_password_strength).pack(side=tk.LEFT,
                                                                                                       padx=5)

        # Поле для проверки существующего пароля
        check_frame = ttk.LabelFrame(self.pass_frame, text="🔍 Проверка стойкости пароля", padding=10)
        check_frame.pack(fill=tk.X, padx=10, pady=10)

        self.check_pass_var = tk.StringVar()
        check_entry = ttk.Entry(check_frame, textvariable=self.check_pass_var, show="●")
        check_entry.pack(fill=tk.X, pady=5)

        ttk.Button(check_frame, text="🔍 Проверить", command=self.check_password_strength).pack()

        self.toggle_password_options()

    def toggle_password_options(self):
        """Переключает видимость опций в зависимости от типа генератора"""
        gen_type = self.pass_gen_type.get()

        # Скрыть все
        self.random_opt_frame.pack_forget()
        self.passphrase_opt_frame.pack_forget()
        self.pin_opt_frame.pack_forget()

        # Показать нужные
        if gen_type == "random":
            self.random_opt_frame.pack(fill=tk.X, pady=5)
        elif gen_type == "passphrase" or gen_type == "xkcd":
            self.passphrase_opt_frame.pack(fill=tk.X, pady=5)
        elif gen_type == "pin":
            self.pin_opt_frame.pack(fill=tk.X, pady=5)

    def update_pass_preview(self):
        """Обновляет метку длины пароля"""
        self.pass_len_label.config(text=str(self.pass_len.get()))

    def generate_password(self):
        """Генерирует пароль выбранным методом"""
        gen_type = self.pass_gen_type.get()
        password = ""

        try:
            if gen_type == "random":
                password = self._generate_random_password()
            elif gen_type == "passphrase" or gen_type == "xkcd":
                password = self._generate_passphrase()
            elif gen_type == "pin":
                password = self._generate_pin()

            self.pass_result_var.set(password)
            self.evaluate_password_strength(password)

            # Сохранение в историю
            IBToolsTab._password_history.append({
                'password': password,
                'type': gen_type,
                'timestamp': datetime.now().isoformat(),
                'length': len(password)
            })
            if len(IBToolsTab._password_history) > 100:
                IBToolsTab._password_history = IBToolsTab._password_history[-100:]

            getattr(self.app, 'show_toast', lambda x: None)("✅ Пароль сгенерирован")

        except Exception as e:
            messagebox.showerror("❌ Ошибка", f"Не удалось сгенерировать пароль: {str(e)}")

    def _generate_random_password(self) -> str:
        """Генерирует случайный пароль"""
        chars = ""

        if self.use_upper.get():
            chars += string.ascii_uppercase
        if self.use_lower.get():
            chars += string.ascii_lowercase
        if self.use_digits.get():
            chars += string.digits
        if self.use_special.get():
            chars += string.punctuation

        custom = self.custom_chars.get()
        if custom:
            chars += custom

        if self.exclude_ambiguous.get():
            ambiguous = "l1IO0"
            chars = ''.join([c for c in chars if c not in ambiguous])

        if not chars:
            raise ValueError("Выберите хотя бы один набор символов")

        length = self.pass_len.get()
        return ''.join(secrets.choice(chars) for _ in range(length))

    def _generate_passphrase(self) -> str:
        """Генерирует passphrase (словосочетание)"""
        num_words = self.passphrase_words.get()
        separator = self.passphrase_sep.get()
        lang = self.passphrase_lang.get()

        words = []

        if lang == "russian":
            word_list = PASSPHRASE_WORDS_RU
        elif lang == "english":
            word_list = PASSPHRASE_WORDS_EN
        else:  # mixed
            word_list = PASSPHRASE_WORDS_RU + PASSPHRASE_WORDS_EN

        for _ in range(num_words):
            words.append(secrets.choice(word_list))

        # Для XKCD-стиля добавляем цифры и спецсимволы
        if self.pass_gen_type.get() == "xkcd":
            words[0] = words[0].capitalize()
            words.append(str(secrets.randbelow(100)))
            if secrets.choice([True, False]):
                words.insert(secrets.randbelow(len(words)), secrets.choice("!@#$%^&*"))

        return separator.join(words)

    def _generate_pin(self) -> str:
        """Генерирует PIN-код"""
        length = self.pin_len.get()
        return ''.join([str(secrets.randbelow(10)) for _ in range(length)])

    def evaluate_password_strength(self, password: str):
        """Оценивает стойкость пароля"""
        if not password:
            return

        # Расчёт энтропии
        charset_size = 0
        if any(c.isupper() for c in password):
            charset_size += 26
        if any(c.islower() for c in password):
            charset_size += 26
        if any(c.isdigit() for c in password):
            charset_size += 10
        if any(c in string.punctuation for c in password):
            charset_size += 32

        entropy = len(password) * math.log2(charset_size) if charset_size > 0 else 0

        # Оценка стойкости (0-4)
        strength = 0
        if len(password) >= 8:
            strength += 1
        if len(password) >= 12:
            strength += 1
        if charset_size >= 62:
            strength += 1
        if entropy >= 60:
            strength += 1

        strength = min(strength, 4)

        # Обновление UI
        strength_text, strength_color = self.PASSWORD_STRENGTH[strength]
        self.strength_label.config(text=f"Стойкость: {strength_text}", foreground=strength_color)
        self.entropy_label.config(text=f"Энтропия: {entropy:.1f} бит")

        # Расчёт времени взлома (грубая оценка)
        attempts_per_second = 1e12  # 1 триллион попыток в секунду
        seconds_to_crack = (2 ** entropy) / attempts_per_second

        if seconds_to_crack < 60:
            crack_time = f"{seconds_to_crack:.1f} сек"
        elif seconds_to_crack < 3600:
            crack_time = f"{seconds_to_crack / 60:.1f} мин"
        elif seconds_to_crack < 86400:
            crack_time = f"{seconds_to_crack / 3600:.1f} ч"
        elif seconds_to_crack < 31536000:
            crack_time = f"{seconds_to_crack / 86400:.1f} дн"
        else:
            years = seconds_to_crack / 31536000
            if years < 1e6:
                crack_time = f"{years:.1f} лет"
            elif years < 1e9:
                crack_time = f"{years / 1e6:.1f} млн лет"
            else:
                crack_time = f"{years / 1e9:.1f} млрд лет"

        self.crack_time_label.config(text=f"Время взлома: {crack_time}")

        # Прогресс-бар
        self.strength_bar["value"] = (strength / 4) * 100

    def check_password_strength(self):
        """Проверяет стойкость введённого пароля"""
        password = self.check_pass_var.get()
        if not password:
            messagebox.showwarning("⚠️ Внимание", "Введите пароль для проверки")
            return

        self.evaluate_password_strength(password)
        getattr(self.app, 'show_toast', lambda x: None)("✅ Проверка завершена")

    def copy_password(self):
        """Копирует пароль в буфер обмена"""
        pwd = self.pass_result_var.get()
        if pwd:
            self.parent.clipboard_clear()
            self.parent.clipboard_append(pwd)
            getattr(self.app, 'show_toast', lambda x: None)("✅ Пароль скопирован")

    def save_password(self):
        """Сохраняет пароль в файл"""
        pwd = self.pass_result_var.get()
        if not pwd:
            messagebox.showwarning("⚠️ Внимание", "Нет пароля для сохранения")
            return

        path = filedialog.asksaveasfilename(
            title="Сохранить пароль",
            defaultextension=".txt",
            filetypes=[("Текст", "*.txt"), ("JSON", "*.json")],
            initialdir=getattr(self.app, 'last_save_dir', os.path.expanduser("~"))
        )

        if path:
            try:
                ext = os.path.splitext(path)[1].lower()
                if ext == '.json':
                    with open(path, 'w', encoding='utf-8') as f:
                        json.dump({
                            'password': pwd,
                            'generated': datetime.now().isoformat(),
                            'type': self.pass_gen_type.get()
                        }, f, indent=2, ensure_ascii=False)
                else:
                    with open(path, 'w', encoding='utf-8') as f:
                        f.write(pwd)

                setattr(self.app, 'last_save_dir', os.path.dirname(path))
                getattr(self.app, 'show_toast', lambda x: None)(f"✅ Сохранено в {os.path.basename(path)}")
            except Exception as e:
                messagebox.showerror("❌ Ошибка", f"Не удалось сохранить: {str(e)}")

    # =========================================================================
    # 3. ВАЛИДАТОР СИГНАТУР (УЛУЧШЕННЫЙ)
    # =========================================================================

    def create_signature_tool(self):
        """Создаёт улучшенный валидатор сигнатур"""
        # Информация
        info_frame = ttk.LabelFrame(self.sig_frame, text="ℹ️ Информация", padding=10)
        info_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(info_frame,
                  text="Сравнивает сигнатуру файла с расширением. Обнаруживает внедрённые файлы (carving).",
                  style="Secondary.TLabel", justify=tk.LEFT).pack(anchor=tk.W)

        # Выбор файла
        select_frame = ttk.Frame(self.sig_frame)
        select_frame.pack(fill=tk.X, padx=10, pady=10)

        self.sig_file_path = tk.StringVar()
        sig_entry = ttk.Entry(select_frame, textvariable=self.sig_file_path, state='readonly')
        sig_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        ttk.Button(select_frame, text="📂 Выбрать файл", command=self.select_sig_file).pack(side=tk.LEFT)

        # Опции анализа
        options_frame = ttk.LabelFrame(self.sig_frame, text="⚙️ Опции анализа", padding=10)
        options_frame.pack(fill=tk.X, padx=10, pady=10)

        self.sig_deep_scan = tk.BooleanVar(value=False)
        ttk.Checkbutton(options_frame, text="Глубокий анализ (carving)",
                        variable=self.sig_deep_scan).pack(side=tk.LEFT, padx=10)

        self.sig_check_structure = tk.BooleanVar(value=True)
        ttk.Checkbutton(options_frame, text="Проверка структуры",
                        variable=self.sig_check_structure).pack(side=tk.LEFT, padx=10)

        # Результаты
        res_frame = ttk.LabelFrame(self.sig_frame, text="🔍 Результат анализа", padding=10)
        res_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.sig_result_text = scrolledtext.ScrolledText(res_frame, height=15,
                                                         font=("Consolas", 10),
                                                         bg=self.colors["card"],
                                                         fg=self.colors["text"],
                                                         state='disabled')
        self.sig_result_text.pack(fill=tk.BOTH, expand=True)

        # Кнопки
        btn_frame = ttk.Frame(self.sig_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text="🚀 Проверить", style="Accent.TButton",
                   command=self.check_signature).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Копировать отчёт",
                   command=self.copy_signature_report).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Сохранить отчёт",
                   command=self.save_signature_report).pack(side=tk.LEFT, padx=5)

    def select_sig_file(self):
        """Выбирает файл для анализа"""
        path = filedialog.askopenfilename(
            title="Выберите файл",
            filetypes=[("Все файлы", "*.*")],
            initialdir=getattr(self.app, 'last_open_dir', os.path.expanduser("~"))
        )
        if path:
            self.sig_file_path.set(path)
            setattr(self.app, 'last_open_dir', os.path.dirname(path))

    @staticmethod
    def _refine_zip_type(path: str):
        """Уточняет тип ZIP-контейнера без распаковки на диск."""
        default = ('.zip', 'ZIP Archive', 'application/zip')
        try:
            with zipfile.ZipFile(path, 'r') as archive:
                names = set(archive.namelist())
                if 'word/document.xml' in names or any(n.startswith('word/') for n in names):
                    return ('.docx', 'MS Office Word', 'application/vnd.openxmlformats-officedocument.wordprocessingml.document')
                if 'xl/workbook.xml' in names or any(n.startswith('xl/') for n in names):
                    return ('.xlsx', 'MS Office Excel', 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet')
                if 'ppt/presentation.xml' in names or any(n.startswith('ppt/') for n in names):
                    return ('.pptx', 'MS Office PowerPoint', 'application/vnd.openxmlformats-officedocument.presentationml.presentation')
                if 'mimetype' in names:
                    # ODF mimetype is tiny; bound the read to avoid decompression bombs.
                    with archive.open('mimetype') as mime_entry:
                        mime = mime_entry.read(128).decode('ascii', 'ignore').strip()
                    odf = {
                        'application/vnd.oasis.opendocument.text': ('.odt', 'OpenDocument Text'),
                        'application/vnd.oasis.opendocument.spreadsheet': ('.ods', 'OpenDocument Spreadsheet'),
                        'application/vnd.oasis.opendocument.presentation': ('.odp', 'OpenDocument Presentation'),
                    }
                    if mime in odf:
                        extension, file_type = odf[mime]
                        return (extension, file_type, mime)
                if 'META-INF/MANIFEST.MF' in names:
                    return ('.jar', 'Java Archive', 'application/java-archive')
        except (OSError, zipfile.BadZipFile, RuntimeError, ValueError):
            pass
        return default

    def check_signature(self):
        """Проверяет сигнатуру файла"""
        path = self.sig_file_path.get()
        if not path or not os.path.exists(path):
            messagebox.showwarning("⚠️ Ошибка", "Файл не выбран или не существует")
            return

        self.sig_result_text.config(state='normal')
        self.sig_result_text.delete("1.0", tk.END)

        try:
            with open(path, 'rb') as f:
                header = f.read(512)  # Читаем больше для глубокого анализа
                file_size = os.path.getsize(path)

            ext = os.path.splitext(path)[1].lower()

            # Поиск по сигнатурам
            detected_ext = "Неизвестно"
            detected_type = "Неизвестно"
            detected_mime = "application/octet-stream"
            is_match = False
            matched_signature = None
            signature_recognized = False

            # Берём самую длинную совпавшую сигнатуру: MZ не должен скрывать MZ/DLL/SYS,
            # а Rar! — формат RAR5. Порядок ключей в словаре не должен влиять на результат.
            matching = [
                (len(signature), signature, metadata)
                for signature, metadata in EXTENDED_MAGIC_SIGNATURES.items()
                if header.startswith(signature)
            ]
            if matching:
                signature_recognized = True
                _, matched_signature, (detected_ext, detected_type, detected_mime) = max(matching)
                if header[:4] == b'RIFF' and len(header) >= 12:
                    # RIFF — контейнер; WAV, AVI и WebP различаются по полю Form Type.
                    riff_type = header[8:12]
                    if riff_type == b'AVI ' or riff_type == b'AVIX':
                        detected_ext, detected_type, detected_mime = '.avi', 'AVI Video', 'video/x-msvideo'
                    elif riff_type == b'WEBP':
                        detected_ext, detected_type, detected_mime = '.webp', 'WebP Image', 'image/webp'
                    else:
                        detected_ext, detected_type, detected_mime = '.wav', 'WAV Audio', 'audio/wav'
                elif detected_ext == '.zip':
                    detected_ext, detected_type, detected_mime = self._refine_zip_type(path)
                elif detected_ext == '.exe' and header.startswith(b'MZ'):
                    # PE-производные нельзя различать по длине DOS-заглушки.
                    try:
                        pe = FileAnalyzer.parse_pe_header(path)
                        if pe.get('is_dll'):
                            detected_ext, detected_type = '.dll', 'Windows DLL'
                        elif pe.get('subsystem') == 1 or pe.get('characteristics', 0) & 0x1000:
                            detected_ext, detected_type = '.sys', 'Windows Driver'
                        else:
                            detected_ext, detected_type = '.exe', 'Windows Executable'
                        detected_mime = 'application/x-dosexec'
                    except (OSError, ValueError, struct.error):
                        pass  # повреждённый MZ: честно показываем как Windows PE/.exe
                elif matched_signature == b'\x30\x26\xb2\x75\x8e\x66\xcf\x11':
                    # ASF-контейнер: WMA и WMV имеют одинаковую сигнатуру.
                    if ext == '.wmv':
                        detected_ext, detected_type, detected_mime = '.wmv', 'Windows Media Video', 'video/x-ms-wmv'
                    elif ext == '.wma':
                        detected_ext, detected_type, detected_mime = '.wma', 'Windows Media Audio', 'audio/x-ms-wma'
                    else:
                        detected_ext, detected_type, detected_mime = '.asf', 'Advanced Systems Format', 'application/vnd.ms-asf'
                aliases = {'.jpeg': '.jpg', '.tif': '.tiff', '.jpe': '.jpg'}
                is_match = ext == detected_ext or aliases.get(ext) == detected_ext

            # Формирование отчёта
            res_text = "=" * 60 + "\n"
            res_text += "📊 ОТЧЁТ АНАЛИЗА ФАЙЛА\n"
            res_text += "=" * 60 + "\n\n"

            res_text += f"📁 Файл: {os.path.basename(path)}\n"
            res_text += f"📏 Размер: {self._format_size(file_size)}\n"
            res_text += f"📄 Расширение: {ext if ext else 'Нет'}\n"
            res_text += f"🔍 Сигнатура (Hex): {header[:32].hex(' ').upper()}\n"
            res_text += f"🏷️ Определённый тип: {detected_type}\n"
            res_text += f"📎 Расширение типа: {detected_ext}\n"
            res_text += f"🌐 MIME-тип: {detected_mime}\n"
            res_text += "\n" + "-" * 60 + "\n\n"

            if not signature_recognized:
                res_text += "❔ СТАТУС: СИГНАТУРА НЕ РАСПОЗНАНА\n"
                res_text += "Проверка соответствия расширения невозможна: сигнатура не входит в таблицу.\n"
                status_color = self.colors.get("text_secondary", "#888888")
            elif is_match:
                res_text += "✅ СТАТУС: СОВПАДЕНИЕ\n"
                res_text += "Расширение файла соответствует сигнатуре.\n"
                status_color = self.colors.get("success", "#44cc44")
            else:
                res_text += "❌ СТАТУС: НЕСОВПАДЕНИЕ\n"
                res_text += "⚠️ ВОЗМОЖНАЯ ПОДМЕНА РАСШИРЕНИЯ! Будьте осторожны.\n"
                res_text += f"Ожидалось: {ext}, Обнаружено: {detected_ext}\n"
                status_color = self.colors.get("error", "#ff4444")

            # Глубокий анализ (carving)
            if self.sig_deep_scan.get():
                res_text += "\n" + "=" * 60 + "\n"
                res_text += "🔎 ГЛУБОКИЙ АНАЛИЗ (CARVING)\n"
                res_text += "=" * 60 + "\n\n"

                embedded_files = []
                carving_done = False
                if file_size > CARVE_MAX_INPUT_BYTES:
                    res_text += (
                        "⚠️ Глубокий анализ пропущен: файл больше "
                        f"{self._format_size(CARVE_MAX_INPUT_BYTES)}. "
                        "Ограничение защищает программу от перегрузки.\n"
                    )
                else:
                    carving_done = True
                    self._carve_truncated = False
                    with open(path, 'rb') as deep_file:
                        embedded_files = self._find_embedded_files(deep_file.read())
                    if self._carve_truncated:
                        res_text += (
                            f"⚠️ Показаны первые {CARVE_MAX_MATCHES} совпадений; "
                            "остальные не отображаются.\n"
                        )
                if embedded_files:
                    res_text += f"📦 Найдено внедрённых файлов: {len(embedded_files)}\n\n"
                    for i, ef in enumerate(embedded_files, 1):
                        res_text += f"{i}. {ef['type']} на позиции {ef['offset']}\n"
                elif carving_done:
                    res_text += "✅ Внедрённые файлы не обнаружены\n"

            # Проверка структуры
            if self.sig_check_structure.get():
                res_text += "\n" + "=" * 60 + "\n"
                res_text += "🏗️ ПРОВЕРКА СТРУКТУРЫ\n"
                res_text += "=" * 60 + "\n\n"

                structure_issues = self._check_file_structure(path, detected_ext)
                if structure_issues:
                    res_text += "⚠️ Найдены проблемы структуры:\n"
                    for issue in structure_issues:
                        res_text += f"  • {issue}\n"
                else:
                    res_text += "✅ Структура файла корректна\n"

            self.sig_result_text.insert("1.0", res_text)
            self.sig_result_text.config(state='disabled')

            # Цветовая индикация
            self.sig_result_text.tag_add("status", "1.0", "2.0")
            self.sig_result_text.tag_configure("status", foreground=status_color,
                                               font=("Consolas", 10, "bold"))

            getattr(self.app, 'show_toast', lambda x: None)("✅ Анализ завершён")

        except Exception as e:
            self.sig_result_text.insert("1.0", f"❌ Ошибка чтения: {str(e)}")
            self.sig_result_text.config(state='disabled')

    def _find_embedded_files(self, data: bytes) -> List[dict]:
        """Ищет внедрённые файлы в ограниченном объёме данных.

        Короткие сигнатуры (2–3 байта) слишком часто встречаются в обычных
        данных и дают лавинообразные ложные совпадения, поэтому для carving
        используются только сигнатуры длиной от 4 байт. Количество
        результатов также ограничено.
        """
        embedded = []

        for signature, (extension, file_type, mime_type) in EXTENDED_MAGIC_SIGNATURES.items():
            if len(signature) < CARVE_MIN_SIGNATURE_LENGTH:
                continue
            # Нули/0xFF — обычный padding, а PK-заголовок встречается в каждом
            # OOXML/ODF/JAR-контейнере; без проверки целостности это не улика.
            if extension in {'.null', '.fill'} or signature.startswith(b'PK\x03\x04'):
                continue
            pos = data.find(signature, 1)  # Начинаем с 1, чтобы не найти основную сигнатуру
            while pos != -1:
                if len(embedded) >= CARVE_MAX_MATCHES:
                    self._carve_truncated = True
                    embedded.sort(key=lambda item: item['offset'])
                    return embedded
                embedded.append({
                    'type': file_type,
                    'extension': extension,
                    'offset': pos,
                    'mime': mime_type
                })
                pos = data.find(signature, pos + 1)

        embedded.sort(key=lambda item: item['offset'])
        return embedded

    def _check_file_structure(self, path: str, ext: str) -> List[str]:
        """Проверяет структуру файла на корректность"""
        issues = []

        try:
            file_size = os.path.getsize(path)

            # Проверка минимального размера
            min_sizes = {
                '.png': 33,
                '.jpg': 107,
                '.gif': 13,
                '.pdf': 64,
                '.zip': 22
            }

            if ext in min_sizes and file_size < min_sizes[ext]:
                issues.append(f"Файл слишком маленький для формата {ext}")

            # Проверка обрезанных файлов
            with open(path, 'rb') as f:
                f.seek(-10, 2)  # Последние 10 байт
                end = f.read()

                # Проверка окончаний форматов
                if ext == '.zip':
                    # EOCD может находиться в последних 65 557 байтах: после него
                    # допустим комментарий архива, поэтому startswith здесь неверен.
                    search_tail = max(0, file_size - 65557)
                    f.seek(search_tail)
                    zip_tail = f.read()
                    if b'PK\x05\x06' not in zip_tail:
                        issues.append("Возможно, ZIP-архив обрезан или повреждён")

                if ext == '.jpg' and not (end[0:2] == b'\xff\xd9' or b'\xff\xd9' in end):
                    issues.append("Возможно, JPEG повреждён (нет конечного маркера)")

        except Exception:
            pass

        return issues

    def _format_size(self, size: int) -> str:
        """Форматирует размер файла"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} PB"

    def copy_signature_report(self):
        """Копирует отчёт в буфер обмена"""
        report = self.sig_result_text.get("1.0", tk.END).strip()
        if report:
            self.parent.clipboard_clear()
            self.parent.clipboard_append(report)
            getattr(self.app, 'show_toast', lambda x: None)("✅ Отчёт скопирован")

    def save_signature_report(self):
        """Сохраняет отчёт в файл"""
        report = self.sig_result_text.get("1.0", tk.END).strip()
        if not report:
            messagebox.showwarning("⚠️ Внимание", "Нет отчёта для сохранения")
            return

        path = filedialog.asksaveasfilename(
            title="Сохранить отчёт",
            defaultextension=".txt",
            filetypes=[("Текст", "*.txt"), ("JSON", "*.json")],
            initialdir=getattr(self.app, 'last_save_dir', os.path.expanduser("~"))
        )

        if path:
            try:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(report)
                setattr(self.app, 'last_save_dir', os.path.dirname(path))
                getattr(self.app, 'show_toast', lambda x: None)(f"✅ Сохранено в {os.path.basename(path)}")
            except Exception as e:
                messagebox.showerror("❌ Ошибка", f"Не удалось сохранить: {str(e)}")

    # =========================================================================
    # 4. КОДИРОВЩИК (УЛУЧШЕННЫЙ)
    # =========================================================================

    def create_encoding_tool(self):
        """Создаёт улучшенный кодировщик"""
        # Входные данные
        input_frame = ttk.LabelFrame(self.enc_frame, text="📥 Входные данные", padding=10)
        input_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        # Переключатель текст/файл
        enc_input_type = tk.StringVar(value="text")
        ttk.Radiobutton(input_frame, text="Текст", variable=enc_input_type,
                        value="text", command=lambda: self.toggle_encoding_input("text")).pack(side=tk.LEFT, padx=10)
        ttk.Radiobutton(input_frame, text="Файл", variable=enc_input_type,
                        value="file", command=lambda: self.toggle_encoding_input("file")).pack(side=tk.LEFT, padx=10)

        # Текстовый ввод
        self.enc_text_input = scrolledtext.ScrolledText(input_frame, height=6,
                                                        font=("Consolas", 10),
                                                        bg=self.colors["card"],
                                                        fg=self.colors["text"])
        self.enc_text_input.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)

        # Файловый ввод (скрыт по умолчанию)
        self.enc_file_frame = ttk.Frame(input_frame)
        self.enc_file_path = tk.StringVar()
        file_entry = ttk.Entry(self.enc_file_frame, textvariable=self.enc_file_path, state='readonly')
        file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
        ttk.Button(self.enc_file_frame, text="📂 Выбрать", command=self.select_encoding_file).pack(side=tk.LEFT)

        # Операции
        ops_frame = ttk.LabelFrame(self.enc_frame, text="🔄 Операции", padding=10)
        ops_frame.pack(fill=tk.X, padx=10, pady=5)

        self.enc_mode = tk.StringVar(value="base64_encode")
        encoding_options = [
            ("Base64 →", "base64_encode"),
            ("→ Base64", "base64_decode"),
            ("Base32 →", "base32_encode"),
            ("→ Base32", "base32_decode"),
            ("Base85 →", "base85_encode"),
            ("→ Base85", "base85_decode"),
            ("Hex →", "hex_encode"),
            ("→ Hex", "hex_decode"),
            ("URL →", "url_encode"),
            ("→ URL", "url_decode"),
            ("HTML →", "html_encode"),
            ("→ HTML", "html_decode"),
            ("Unicode Escape →", "unicode_encode"),
            ("→ Unicode Escape", "unicode_decode"),
        ]

        for i, (text, value) in enumerate(encoding_options):
            ttk.Radiobutton(ops_frame, text=text, variable=self.enc_mode,
                            value=value).grid(row=i // 3, column=i % 3, sticky="w", padx=5, pady=2)

        # Результат
        output_frame = ttk.LabelFrame(self.enc_frame, text="📤 Результат", padding=10)
        output_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=5)

        self.enc_output = scrolledtext.ScrolledText(output_frame, height=6,
                                                    font=("Consolas", 10),
                                                    bg=self.colors["card"],
                                                    fg=self.colors["text"],
                                                    state='disabled')
        self.enc_output.pack(fill=tk.BOTH, expand=True)

        # Кнопки
        btn_frame = ttk.Frame(self.enc_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text="🔄 Конвертировать", style="Accent.TButton",
                   command=self.convert_encoding).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Копировать", command=self.copy_encoding_result).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Сохранить", command=self.save_encoding_result).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ Очистить", command=self.clear_encoding).pack(side=tk.LEFT, padx=5)

        # Статистика
        self.enc_stats_label = ttk.Label(self.enc_frame, text="", style="Secondary.TLabel")
        self.enc_stats_label.pack(fill=tk.X, padx=10, pady=5)

    def toggle_encoding_input(self, input_type: str):
        """Переключает между текстовым и файловым вводом"""
        if input_type == "text":
            self.enc_text_input.pack(fill=tk.BOTH, expand=True, padx=5, pady=5)
            self.enc_file_frame.pack_forget()
        else:
            self.enc_text_input.pack_forget()
            self.enc_file_frame.pack(fill=tk.X, padx=5, pady=5)

    def select_encoding_file(self):
        """Выбирает файл для кодирования"""
        path = filedialog.askopenfilename(
            title="Выберите файл",
            filetypes=[("Все файлы", "*.*")],
            initialdir=getattr(self.app, 'last_open_dir', os.path.expanduser("~"))
        )
        if path:
            self.enc_file_path.set(path)
            setattr(self.app, 'last_open_dir', os.path.dirname(path))

    def convert_encoding(self):
        """Выполняет конвертацию кодировки"""
        self.enc_output.config(state='normal')
        self.enc_output.delete("1.0", tk.END)

        mode = self.enc_mode.get()

        try:
            # Получение входных данных
            if hasattr(self, 'enc_text_input') and self.enc_text_input.winfo_ismapped():
                input_data = self.enc_text_input.get("1.0", tk.END).strip()
                is_file = False
            else:
                file_path = self.enc_file_path.get()
                if not file_path or not os.path.exists(file_path):
                    raise ValueError("Выберите файл для конвертации")
                with open(file_path, 'rb') as f:
                    input_data = f.read()
                is_file = True

            if not input_data:
                raise ValueError("Входные данные пусты")

            # Конвертация
            result = ""

            if mode == "base64_encode":
                if is_file:
                    result = base64.b64encode(input_data).decode('ascii')
                else:
                    result = base64.b64encode(input_data.encode('utf-8')).decode('ascii')

            elif mode == "base64_decode":
                if is_file:
                    result = base64.b64decode(input_data).decode('utf-8', errors='ignore')
                else:
                    result = base64.b64decode(input_data).decode('utf-8', errors='ignore')

            elif mode == "base32_encode":
                if is_file:
                    result = base64.b32encode(input_data).decode('ascii')
                else:
                    result = base64.b32encode(input_data.encode('utf-8')).decode('ascii')

            elif mode == "base32_decode":
                result = base64.b32decode(input_data).decode('utf-8', errors='ignore')

            elif mode == "base85_encode":
                if is_file:
                    result = base64.b85encode(input_data).decode('ascii')
                else:
                    result = base64.b85encode(input_data.encode('utf-8')).decode('ascii')

            elif mode == "base85_decode":
                result = base64.b85decode(input_data).decode('utf-8', errors='ignore')

            elif mode == "hex_encode":
                if is_file:
                    result = input_data.hex()
                else:
                    result = input_data.encode('utf-8').hex()

            elif mode == "hex_decode":
                text_input = input_data.decode('ascii') if is_file else input_data
                result = bytes.fromhex(''.join(text_input.split())).decode('utf-8', errors='ignore')

            elif mode == "url_encode":
                import urllib.parse
                result = urllib.parse.quote(input_data if not is_file else input_data.decode('utf-8', errors='ignore'))

            elif mode == "url_decode":
                import urllib.parse
                text_input = input_data.decode('utf-8', errors='ignore') if is_file else input_data
                result = urllib.parse.unquote(text_input)

            elif mode == "html_encode":
                import html
                result = html.escape(input_data if not is_file else input_data.decode('utf-8', errors='ignore'))

            elif mode == "html_decode":
                import html
                text_input = input_data.decode('utf-8', errors='ignore') if is_file else input_data
                result = html.unescape(text_input)

            elif mode == "unicode_encode":
                text = input_data if not is_file else input_data.decode('utf-8', errors='ignore')
                result = text.encode('unicode_escape').decode('ascii')

            elif mode == "unicode_decode":
                text_input = input_data.decode('utf-8') if is_file else input_data
                # Сначала представляем не-ASCII символы как \uXXXX, чтобы
                # unicode_escape не пытался кодировать строку в cp1251/latin-1.
                result = text_input.encode('latin-1', 'backslashreplace').decode('unicode_escape')

            self.enc_output.insert("1.0", result)
            self.enc_output.config(state='disabled')

            # Статистика
            input_size = len(input_data) if isinstance(input_data, bytes) else len(input_data.encode('utf-8'))
            output_size = len(result.encode('utf-8'))
            ratio = (output_size / input_size * 100) if input_size > 0 else 0

            self.enc_stats_label.config(
                text=f"📊 Вход: {input_size} байт | Выход: {output_size} байт | Изменение: {ratio:.1f}%"
            )

            getattr(self.app, 'show_toast', lambda x: None)("✅ Конвертация успешна")

        except Exception as e:
            self.enc_output.insert("1.0", f"❌ Ошибка: {str(e)}\nПроверьте формат входных данных.")
            self.enc_output.config(state='disabled')

    def copy_encoding_result(self):
        """Копирует результат в буфер обмена"""
        data = self.enc_output.get("1.0", tk.END).strip()
        if data:
            self.parent.clipboard_clear()
            self.parent.clipboard_append(data)
            getattr(self.app, 'show_toast', lambda x: None)("✅ Результат скопирован")

    def save_encoding_result(self):
        """Сохраняет результат в файл"""
        data = self.enc_output.get("1.0", tk.END).strip()
        if not data:
            messagebox.showwarning("⚠️ Внимание", "Нет результата для сохранения")
            return

        path = filedialog.asksaveasfilename(
            title="Сохранить результат",
            defaultextension=".txt",
            filetypes=[("Текст", "*.txt"), ("Все файлы", "*.*")],
            initialdir=getattr(self.app, 'last_save_dir', os.path.expanduser("~"))
        )

        if path:
            try:
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(data)
                setattr(self.app, 'last_save_dir', os.path.dirname(path))
                getattr(self.app, 'show_toast', lambda x: None)(f"✅ Сохранено в {os.path.basename(path)}")
            except Exception as e:
                messagebox.showerror("❌ Ошибка", f"Не удалось сохранить: {str(e)}")

    def clear_encoding(self):
        """Очищает поля кодировщика"""
        if hasattr(self, 'enc_text_input'):
            self.enc_text_input.delete("1.0", tk.END)
        if hasattr(self, 'enc_file_path'):
            self.enc_file_path.set("")
        self.enc_output.config(state='normal')
        self.enc_output.delete("1.0", tk.END)
        self.enc_output.config(state='disabled')
        self.enc_stats_label.config(text="")

    # =========================================================================
    # 5. МЕТАДАННЫЕ (УЛУЧШЕННЫЙ)
    # =========================================================================

    def create_metadata_tool(self):
        """Создаёт улучшенный инструмент извлечения метаданных"""
        # Выбор файла
        select_frame = ttk.LabelFrame(self.meta_frame, text="📁 Выбор файла", padding=10)
        select_frame.pack(fill=tk.X, padx=10, pady=10)

        self.meta_file_path = tk.StringVar()
        path_entry = ttk.Entry(select_frame, textvariable=self.meta_file_path, state='readonly')
        path_entry.pack(fill=tk.X, pady=(0, 10))

        btn_row = ttk.Frame(select_frame)
        btn_row.pack(fill=tk.X)

        ttk.Button(btn_row, text="📂 Обзор...", command=self.select_meta_file).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_row, text="🗑️ Очистить", command=self.clear_meta_selection).pack(side=tk.LEFT, padx=(0, 5))

        # Поддерживаемые форматы
        formats_frame = ttk.Frame(select_frame)
        formats_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Label(formats_frame,
                  text="📋 Поддерживаемые форматы: Изображения, PDF, Office (DOCX, XLSX, PPTX), Аудио, Видео",
                  style="Secondary.TLabel", wraplength=600).pack(anchor=tk.W)

        # Результаты
        result_frame = ttk.LabelFrame(self.meta_frame, text="📊 Результаты", padding=10)
        result_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        columns = ("Ключ", "Значение", "Тип")
        self.meta_tree = ttk.Treeview(result_frame, columns=columns, show="tree headings", height=15)

        self.meta_tree.heading("Ключ", text="Ключ")
        self.meta_tree.heading("Значение", text="Значение")
        self.meta_tree.heading("Тип", text="Тип")

        self.meta_tree.column("Ключ", width=250, anchor=tk.W)
        self.meta_tree.column("Значение", width=400, anchor=tk.W)
        self.meta_tree.column("Тип", width=100, anchor=tk.CENTER)

        tree_scroll_y = ttk.Scrollbar(result_frame, orient="vertical", command=self.meta_tree.yview)
        self.meta_tree.configure(yscrollcommand=tree_scroll_y.set)

        self.meta_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        tree_scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопки
        btn_frame = ttk.Frame(self.meta_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text="🔍 Извлечь метаданные", style="Accent.TButton",
                   command=self.extract_metadata).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Копировать", command=self.copy_metadata).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📤 Экспорт", command=self.export_metadata).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ Очистить результат", command=self.clear_metadata_result).pack(side=tk.LEFT,
                                                                                                     padx=5)

        # Статусная строка
        self.meta_status_label = ttk.Label(self.meta_frame, text="✅ Готов к работе", style="Secondary.TLabel")
        self.meta_status_label.pack(fill=tk.X, padx=10, pady=(0, 10))

        # Кэш для текущих данных
        self.current_metadata = {}
        self.current_file_hash = ""

    def select_meta_file(self):
        """Выбирает файл для анализа метаданных"""
        filetypes = [
            ("Все поддерживаемые", "*.png *.jpg *.jpeg *.bmp *.tiff *.tif *.wav *.mp3 *.pdf *.docx *.xlsx"),
            ("Изображения", "*.png *.jpg *.jpeg *.bmp *.tiff *.tif"),
            ("Аудио", "*.wav *.mp3 *.flac"),
            ("PDF документы", "*.pdf"),
            ("Office документы", "*.docx *.xlsx *.pptx"),
            ("Все файлы", "*.*")
        ]

        path = filedialog.askopenfilename(
            title="Выберите файл для анализа метаданных",
            filetypes=filetypes,
            initialdir=getattr(self.app, 'last_open_dir', os.path.expanduser("~"))
        )

        if path:
            self.meta_file_path.set(path)
            setattr(self.app, 'last_open_dir', os.path.dirname(path))
            self._preload_file_info(path)

    def _preload_file_info(self, path: str):
        """Быстрый предварительный анализ файла"""
        try:
            ext = os.path.splitext(path)[1].lower()
            size = os.path.getsize(path)

            info = f"📄 {os.path.basename(path)} • {self._format_size(size)}"

            if ext in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tif']:
                try:
                    with Image.open(path) as img:
                        info += f" • {img.width}x{img.height} • {img.mode}"
                except:
                    pass
            elif ext == '.wav':
                try:
                    import wave
                    with wave.open(path, 'rb') as wav:
                        dur = wav.getnframes() / wav.getframerate()
                        info += f" • {wav.getnchannels()}ch • {dur:.1f}с"
                except:
                    pass

            self.meta_status_label.config(text=info)
        except Exception as e:
            self.meta_status_label.config(text=f"⚠️ Ошибка предпросмотра: {str(e)}")

    def clear_meta_selection(self):
        """Очищает выбор файла"""
        self.meta_file_path.set("")
        self.clear_metadata_result()
        self.meta_status_label.config(text="✅ Готов к работе")

    def _get_file_hash(self, path: str) -> str:
        """Быстрый хеш для кэширования (первые 8KB + размер + mtime)"""
        try:
            stat = os.stat(path)
            with open(path, 'rb') as f:
                header = f.read(8192)
            data = f"{path}:{stat.st_size}:{stat.st_mtime}:{header.hex()}"
            return hashlib.sha256(data.encode()).hexdigest()[:16]
        except:
            return ""

    def _format_size(self, size: int) -> str:
        """Форматирует размер файла"""
        for unit in ['B', 'KB', 'MB', 'GB', 'TB']:
            if size < 1024.0:
                return f"{size:.2f} {unit}"
            size /= 1024.0
        return f"{size:.2f} PB"

    def extract_metadata(self):
        """Основной метод извлечения метаданных"""
        path = self.meta_file_path.get()

        if not path or not os.path.exists(path):
            messagebox.showwarning("⚠️ Ошибка", "Файл не выбран или не существует")
            return

        # Блокировка UI
        self.meta_status_label.config(text="⏳ Извлечение метаданных...")
        self.meta_tree.delete(*self.meta_tree.get_children())

        try:
            result = self._extract_metadata_core(path)
            self._display_metadata(result, path)
            self.meta_status_label.config(text=f"✅ Извлечено {len(result)} полей • {os.path.basename(path)}")
        except Exception as e:
            self.meta_status_label.config(text=f"❌ Ошибка: {str(e)}")
            messagebox.showerror("❌ Ошибка анализа", f"Не удалось извлечь метаданные:\n{str(e)}")

    def _extract_metadata_core(self, path: str) -> dict:
        """Ядро извлечения метаданных"""
        result = {
            "file": {},
            "image": {},
            "exif": {},
            "iptc": {},
            "xmp": {},
            "png": {},
            "audio": {},
            "pdf": {},
            "office": {},
            "gps": {},
            "warnings": []
        }

        ext = os.path.splitext(path)[1].lower()

        # Базовая информация о файле
        try:
            stat = os.stat(path)
            result["file"] = {
                "name": os.path.basename(path),
                "path": path,
                "size": stat.st_size,
                "size_formatted": self._format_size(stat.st_size),
                "created": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(stat.st_ctime)),
                "modified": time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(stat.st_mtime)),
                "extension": ext
            }
        except Exception as e:
            result["warnings"].append(f"Ошибка чтения файла: {e}")

        # Изображения
        if ext in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tif', '.webp']:
            try:
                with Image.open(path) as img:
                    result["image"] = {
                        "format": img.format,
                        "mode": img.mode,
                        "width": img.width,
                        "height": img.height,
                        "info": dict(img.info) if img.info else None
                    }

                    def store_exif(tag_id, value):
                        tag_name = Image.ExifTags.TAGS.get(tag_id, f"Unknown_{tag_id}")
                        if isinstance(value, bytes):
                            value = value.decode('utf-8', errors='replace').strip()
                        elif isinstance(value, tuple):
                            value = " × ".join(str(v) for v in value)
                        result["exif"][tag_name] = value

                    # EXIF есть не только в JPEG/TIFF: PNG eXIf и WebP EXIF
                    # Pillow также отдаёт через getexif().
                    exif = img.getexif()
                    if exif:
                        for tag_id, value in exif.items():
                            store_exif(tag_id, value)
                        for ifd_id in (0x8769, 0xA005):  # ExifIFD и InteropIFD
                            try:
                                sub_ifd = exif.get_ifd(ifd_id)
                            except (KeyError, TypeError, ValueError):
                                sub_ifd = None
                            if isinstance(sub_ifd, dict):
                                for tag_id, value in sub_ifd.items():
                                    store_exif(tag_id, value)
                        try:
                            gps_ifd = exif.get_ifd(0x8825)
                        except (KeyError, TypeError, ValueError):
                            gps_ifd = None
                        if isinstance(gps_ifd, dict) and gps_ifd:
                            self._parse_gps_data(gps_ifd, result["gps"])

                    # XMP (а не служебные PNG-чанки, которые раньше выдавались за XMP)
                    try:
                        xmp = img.getxmp()
                    except Exception:
                        xmp = None
                    if isinstance(xmp, dict) and xmp:
                        result["xmp"].update(xmp)
                    try:
                        iptc = img.getiptcinfo() if hasattr(img, 'getiptcinfo') else None
                    except Exception:
                        iptc = None
                    if isinstance(iptc, dict):
                        for key, value in iptc.items():
                            if isinstance(value, bytes):
                                value = value.decode('utf-8', errors='replace')
                            result["iptc"][str(key)] = value

                    # Служебные PNG-чанки — отдельная группа, не XMP.
                    if ext == '.png' and img.info:
                        for key, val in img.info.items():
                            if key.lower() not in ('exif', 'xmp'):
                                result["png"][key] = val

            except Exception as e:
                result["warnings"].append(f"Ошибка анализа изображения: {e}")

        # Аудио WAV
        elif ext == '.wav':
            try:
                import wave
                with wave.open(path, 'rb') as wav:
                    compression_types = {
                        'NONE': 'Без сжатия (PCM)',
                        'ULAW': 'μ-law (ITU-T G.711)',
                        'ALAW': 'A-law (ITU-T G.711)',
                        'IMA4': 'IMA ADPCM',
                        'MSADPCM': 'Microsoft ADPCM'
                    }

                    comptype = wav.getcomptype()
                    compname = compression_types.get(comptype, comptype or 'Неизвестно')

                    result["audio"] = {
                        "channels": wav.getnchannels(),
                        "sample_width": wav.getsampwidth(),
                        "framerate": wav.getframerate(),
                        "nframes": wav.getnframes(),
                        "duration_sec": wav.getnframes() / wav.getframerate(),
                        "duration_formatted": time.strftime("%M:%S",
                                                            time.gmtime(wav.getnframes() / wav.getframerate())),
                        "compression_type": comptype,
                        "compression": compname,
                        "sample_width_bits": wav.getsampwidth() * 8
                    }
            except Exception as e:
                result["warnings"].append(f"Ошибка анализа аудио: {e}")

        # PDF (базовый анализ)
        elif ext == '.pdf':
            try:
                # /Info обычно находится в конце файла. Читаем начало и хвост
                # (до 4 МБ каждый), а не только первые 1024 байта.
                import re
                with open(path, 'rb') as f:
                    f.seek(0, os.SEEK_END)
                    size = f.tell()
                    if size <= 8 * 1024 * 1024:
                        f.seek(0)
                        pdf_data = f.read()
                    else:
                        f.seek(0)
                        head = f.read(4 * 1024 * 1024)
                        f.seek(max(0, size - 4 * 1024 * 1024))
                        pdf_data = head + b'\n' + f.read()
                    pattern = re.compile(
                        rb'/(Title|Author|Creator|Producer|CreationDate)\s*'
                        rb'(\((?:\\[\s\S]|[^\\()])*\)|<[0-9A-Fa-f\s]+>)'
                    )
                    for match in pattern.finditer(pdf_data):
                        key = match.group(1).decode('ascii')
                        if key in result["pdf"]:
                            continue
                        raw = match.group(2)
                        if raw.startswith(b'('):
                            value_bytes = raw[1:-1]
                            value_bytes = re.sub(
                                rb'\\([nrtbf()\\])',
                                lambda m: {b'n': b'\n', b'r': b'\r', b't': b'\t',
                                           b'b': b'\b', b'f': b'\f'}.get(m.group(1), m.group(1)),
                                value_bytes,
                            )
                            if value_bytes.startswith((b'\xfe\xff', b'\xff\xfe')):
                                text = value_bytes.decode('utf-16', errors='replace')
                            else:
                                text = value_bytes.decode('utf-8', errors='replace')
                        else:
                            hex_data = re.sub(rb'\s+', b'', raw[1:-1])
                            if len(hex_data) % 2:
                                hex_data += b'0'
                            try:
                                value_bytes = bytes.fromhex(hex_data.decode('ascii'))
                            except ValueError:
                                continue
                            if value_bytes.startswith((b'\xfe\xff', b'\xff\xfe')):
                                text = value_bytes.decode('utf-16', errors='replace')
                            else:
                                text = value_bytes.decode('utf-8', errors='replace')
                        result["pdf"][key] = text.lstrip('\ufeff')

            except Exception as e:
                result["warnings"].append(f"Ошибка анализа PDF: {e}")

        # Office документы (DOCX, XLSX, PPTX)
        elif ext in ['.docx', '.xlsx', '.pptx']:
            try:
                import zipfile
                import xml.etree.ElementTree as ET

                with zipfile.ZipFile(path, 'r') as zip_ref:
                    try:
                        core_info = zip_ref.getinfo('docProps/core.xml')
                    except KeyError:
                        core_info = None
                    if core_info is not None:
                        # ZipInfo.file_size контролируется архивом, поэтому
                        # ограничиваем фактически распакованные байты.
                        with zip_ref.open(core_info) as core_stream:
                            core_xml = core_stream.read(OFFICE_METADATA_MAX_XML_BYTES + 1)
                        if len(core_xml) > OFFICE_METADATA_MAX_XML_BYTES:
                            raise ValueError(
                                "docProps/core.xml превышает безопасный лимит "
                                f"{OFFICE_METADATA_MAX_XML_BYTES // (1024 * 1024)} МБ"
                            )
                        root = ET.fromstring(core_xml)

                        ns = {
                            'dc': 'http://purl.org/dc/elements/1.1/',
                            'cp': 'http://schemas.openxmlformats.org/package/2006/metadata/core-properties',
                            'dcterms': 'http://purl.org/dc/terms/'
                        }

                        for elem in root.iter():
                            tag = elem.tag.split('}')[-1] if '}' in elem.tag else elem.tag
                            if elem.text and elem.text.strip():
                                result["office"][tag] = elem.text.strip()

            except Exception as e:
                result["warnings"].append(f"Ошибка анализа Office: {e}")

        return result

    def _parse_gps_data(self, gps_info: dict, target: dict):
        """Парсинг GPS данных из EXIF"""
        try:
            # LatRef и Latitude
            if 1 in gps_info and 2 in gps_info:
                lat_ref = gps_info[1]
                if isinstance(lat_ref, bytes):
                    lat_ref = lat_ref.decode('ascii', errors='ignore')
                lat_val = gps_info[2]

                if isinstance(lat_val, tuple) and len(lat_val) == 3:
                    deg, minute, sec = lat_val

                    if isinstance(deg, tuple):
                        deg = deg[0] / deg[1] if deg[1] else 0
                    if isinstance(minute, tuple):
                        minute = minute[0] / minute[1] if minute[1] else 0
                    if isinstance(sec, tuple):
                        sec = sec[0] / sec[1] if sec[1] else 0

                    latitude = deg + minute / 60 + sec / 3600
                    if lat_ref == 'S':
                        latitude = -latitude

                    target["latitude"] = round(latitude, 6)

            # LonRef и Longitude
            if 3 in gps_info and 4 in gps_info:
                lon_ref = gps_info[3]
                if isinstance(lon_ref, bytes):
                    lon_ref = lon_ref.decode('ascii', errors='ignore')
                lon_val = gps_info[4]

                if isinstance(lon_val, tuple) and len(lon_val) == 3:
                    deg, minute, sec = lon_val

                    if isinstance(deg, tuple):
                        deg = deg[0] / deg[1] if deg[1] else 0
                    if isinstance(minute, tuple):
                        minute = minute[0] / minute[1] if minute[1] else 0
                    if isinstance(sec, tuple):
                        sec = sec[0] / sec[1] if sec[1] else 0

                    longitude = deg + minute / 60 + sec / 3600
                    if lon_ref == 'W':
                        longitude = -longitude

                    target["longitude"] = round(longitude, 6)

            # Altitude
            if 6 in gps_info:
                alt = gps_info[6]
                try:
                    if isinstance(alt, tuple):
                        alt = alt[0] / alt[1] if alt[1] else 0
                    else:
                        alt = float(alt)
                except (TypeError, ValueError, ZeroDivisionError):
                    alt = 0
                # GPSAltitudeRef: 0 — над уровнем моря, 1 — ниже.
                if gps_info.get(5, 0) in (1, b'\x01'):
                    alt = -alt
                target["altitude_m"] = round(alt, 2)

        except Exception:
            pass

    def _display_metadata(self, data: dict, file_path: str):
        """Отображение метаданных в Treeview"""
        self.current_metadata = data
        self.current_file_hash = self._get_file_hash(file_path)

        # Очистка
        self.meta_tree.delete(*self.meta_tree.get_children())

        # Группы метаданных
        groups = [
            ("📁 Файл", data.get("file", {})),
            ("🖼️ Изображение", data.get("image", {})),
            ("🔖 PNG-информация", data.get("png", {})),
            ("📷 EXIF", data.get("exif", {})),
            ("🏷️ IPTC", data.get("iptc", {})),
            ("📄 XMP", data.get("xmp", {})),
            ("🎵 Аудио", data.get("audio", {})),
            ("📕 PDF", data.get("pdf", {})),
            ("📊 Office", data.get("office", {})),
            ("🌍 GPS", data.get("gps", {})),
        ]

        # Вставка данных с группировкой
        for group_name, group_data in groups:
            if group_data:
                parent = self.meta_tree.insert("", "end", text=group_name, values=("", "", ""), open=True,
                                               tags=("group",))

                for key, value in sorted(group_data.items()):
                    val_str = self._format_metadata_value(value)
                    val_type = type(value).__name__

                    self.meta_tree.insert(parent, "end", values=(key, val_str, val_type), tags=("item",))

        # Предупреждения
        if data.get("warnings"):
            warn_parent = self.meta_tree.insert("", "end", text="⚠️ Предупреждения", values=("", "", ""), open=True,
                                                tags=("warning_group",))

            for warn in data["warnings"]:
                self.meta_tree.insert(warn_parent, "end", values=(warn, "", "error"), tags=("warning",))

        # Применение стилей
        self.meta_tree.tag_configure("group", foreground=self.colors.get("accent", "#58A6FF"),
                                     font=("Segoe UI", 10, "bold"))
        self.meta_tree.tag_configure("warning_group", foreground=self.colors.get("warning", "#FFA500"),
                                     font=("Segoe UI", 10, "bold"))
        self.meta_tree.tag_configure("item", foreground=self.colors.get("text", "#FFFFFF"))
        self.meta_tree.tag_configure("warning", foreground=self.colors.get("error", "#FF4444"),
                                     font=("Segoe UI", 9, "italic"))

    def _format_metadata_value(self, value) -> str:
        """Форматирование значения метаданных для отображения"""
        if value is None:
            return "-"

        if isinstance(value, bool):
            return "✓" if value else "✗"

        if isinstance(value, (int, float)):
            return f"{value:,}" if isinstance(value, int) else f"{value:.3f}"

        if isinstance(value, bytes):
            try:
                decoded = value.decode('utf-8', errors='ignore').strip()
                return decoded if len(decoded) <= 100 else decoded[:97] + "..."
            except:
                return f"<binary:{len(value)}B>"

        if isinstance(value, (tuple, list)):
            if len(value) <= 3:
                return " × ".join(str(v) for v in value)
            return f"[{len(value)} items]"

        if isinstance(value, dict):
            return f"{{{len(value)} fields}}"

        text = str(value)
        return text if len(text) <= 150 else text[:147] + "..."

    def copy_metadata(self):
        """Копирование метаданных в буфер обмена"""
        if not self.current_metadata:
            messagebox.showwarning("⚠️ Нет данных", "Сначала извлеките метаданные")
            return

        # Формирование текста
        lines = [f"Metadata Export • {time.strftime('%Y-%m-%d %H:%M:%S')}"]
        lines.append(f"File: {self.current_metadata.get('file', {}).get('name', 'Unknown')}")
        lines.append("=" * 60)

        def add_section(title: str, data: dict, indent: int = 0):
            if not data:
                return
            prefix = "  " * indent
            lines.append(f"{prefix}{title}:")
            for key, value in sorted(data.items()):
                val = self._format_metadata_value(value)
                lines.append(f"{prefix}  {key}: {val}")
            lines.append("")

        sections = [
            ("📁 File", self.current_metadata.get("file", {})),
            ("🖼️ Image", self.current_metadata.get("image", {})),
            ("📷 EXIF", self.current_metadata.get("exif", {})),
            ("🏷️ IPTC", self.current_metadata.get("iptc", {})),
            ("📄 XMP", self.current_metadata.get("xmp", {})),
            ("🎵 Audio", self.current_metadata.get("audio", {})),
            ("📕 PDF", self.current_metadata.get("pdf", {})),
            ("📊 Office", self.current_metadata.get("office", {})),
            ("🌍 GPS", self.current_metadata.get("gps", {})),
        ]

        for title, data in sections:
            add_section(title, data)

        if self.current_metadata.get("warnings"):
            lines.append("⚠️ Warnings:")
            for w in self.current_metadata["warnings"]:
                lines.append(f"  • {w}")

        text = "\n".join(lines)

        self.parent.clipboard_clear()
        self.parent.clipboard_append(text)
        getattr(self.app, 'show_toast', lambda x: None)("✅ Метаданные скопированы")

    def export_metadata(self):
        """Экспорт метаданных в файл"""
        if not self.current_metadata:
            messagebox.showwarning("⚠️ Нет данных", "Сначала извлеките метаданные")
            return

        filetypes = [
            ("JSON", "*.json"),
            ("CSV", "*.csv"),
            ("Текст", "*.txt"),
            ("Все файлы", "*.*")
        ]

        path = filedialog.asksaveasfilename(
            title="Экспорт метаданных",
            defaultextension=".json",
            filetypes=filetypes,
            initialdir=getattr(self.app, 'last_save_dir', os.path.expanduser("~"))
        )

        if not path:
            return

        try:
            ext = os.path.splitext(path)[1].lower()

            if ext == '.json':
                with open(path, 'w', encoding='utf-8') as f:
                    json.dump(self.current_metadata, f, indent=2, ensure_ascii=False, default=str)

            elif ext == '.csv':
                import csv
                with open(path, 'w', newline='', encoding='utf-8-sig') as f:
                    writer = csv.writer(f)
                    writer.writerow(["Группа", "Ключ", "Значение", "Тип"])

                    for group_name in ["file", "image", "png", "exif", "iptc", "xmp", "audio", "pdf", "office", "gps"]:
                        group_data = self.current_metadata.get(group_name, {})
                        for key, value in group_data.items():
                            writer.writerow([group_name, key, self._format_metadata_value(value), type(value).__name__])

            else:  # txt
                with open(path, 'w', encoding='utf-8') as f:
                    f.write(f"Metadata Export • {time.strftime('%Y-%m-%d %H:%M:%S')}\n")
                    f.write(f"File: {self.current_metadata.get('file', {}).get('name', 'Unknown')}\n")
                    f.write("=" * 60 + "\n")

                    for group_name in ["file", "image", "png", "exif", "iptc", "xmp", "audio", "pdf", "office", "gps"]:
                        group_data = self.current_metadata.get(group_name, {})
                        if group_data:
                            f.write(f"### {group_name.upper()} ###\n")
                            for key, value in group_data.items():
                                f.write(f"{key}: {self._format_metadata_value(value)}\n")
                            f.write("\n")

            setattr(self.app, 'last_save_dir', os.path.dirname(path))
            getattr(self.app, 'show_toast', lambda x: None)(f"✅ Экспортировано в {os.path.basename(path)}")

            if hasattr(self, 'log_manager') and self.log_manager:
                self.log_manager.add_entry("metadata_export", "success", {"file": path, "format": ext})

        except Exception as e:
            messagebox.showerror("❌ Ошибка экспорта", f"Не удалось сохранить файл:\n{e}")

    def clear_metadata_result(self):
        """Очистка результатов"""
        self.meta_tree.delete(*self.meta_tree.get_children())
        self.current_metadata = {}
        self.meta_status_label.config(text="✅ Готов к работе")

    # =========================================================================
    # 6. ГЕНЕРАТОР UUID/GUID
    # =========================================================================
    def create_uuid_tool(self):
        """Создаёт генератор UUID/GUID"""
        # Настройки генерации
        settings_frame = ttk.LabelFrame(self.uuid_frame, text="⚙️ Настройки генерации", padding=10)
        settings_frame.pack(fill=tk.X, padx=10, pady=10)

        # Тип UUID
        type_frame = ttk.Frame(settings_frame)
        type_frame.pack(fill=tk.X, pady=5)

        ttk.Label(type_frame, text="Версия UUID:").pack(side=tk.LEFT, padx=(0, 10))
        self.uuid_version = tk.StringVar(value="4")

        for v in ["1", "3", "4", "5"]:
            ttk.Radiobutton(type_frame, text=f"v{v}", variable=self.uuid_version,
                            value=v).pack(side=tk.LEFT, padx=5)

        # Для v3 и v5
        self.uuid_ns_frame = ttk.Frame(settings_frame)
        ttk.Label(self.uuid_ns_frame, text="Namespace:").pack(side=tk.LEFT, padx=(0, 5))
        self.uuid_namespace = tk.StringVar(value="DNS")
        ttk.Combobox(self.uuid_ns_frame, textvariable=self.uuid_namespace,
                     values=["DNS", "URL", "OID", "X500"], width=10).pack(side=tk.LEFT, padx=5)

        ttk.Label(self.uuid_ns_frame, text="Name:").pack(side=tk.LEFT, padx=(10, 5))
        self.uuid_name = tk.StringVar(value="example.com")
        ttk.Entry(self.uuid_ns_frame, textvariable=self.uuid_name, width=30).pack(side=tk.LEFT)

        # Количество
        count_frame = ttk.Frame(settings_frame)
        count_frame.pack(fill=tk.X, pady=5)

        ttk.Label(count_frame, text="Количество:").pack(side=tk.LEFT, padx=(0, 10))
        self.uuid_count = tk.IntVar(value=1)
        ttk.Spinbox(count_frame, from_=1, to=100, textvariable=self.uuid_count,
                    width=5).pack(side=tk.LEFT, padx=5)

        # Формат вывода
        format_frame = ttk.Frame(settings_frame)
        format_frame.pack(fill=tk.X, pady=5)

        self.uuid_braces = tk.BooleanVar(value=True)
        self.uuid_urn = tk.BooleanVar(value=False)
        self.uuid_upper = tk.BooleanVar(value=False)

        ttk.Checkbutton(format_frame, text="Фигурные скобки {}", variable=self.uuid_braces).pack(side=tk.LEFT, padx=5)
        ttk.Checkbutton(format_frame, text="URN формат", variable=self.uuid_urn).pack(side=tk.LEFT, padx=5)
        ttk.Checkbutton(format_frame, text="Верхний регистр", variable=self.uuid_upper).pack(side=tk.LEFT, padx=5)

        # Результат
        res_frame = ttk.LabelFrame(self.uuid_frame, text="🔑 Сгенерированные UUID", padding=10)
        res_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.uuid_output = scrolledtext.ScrolledText(res_frame, height=10,
                                                     font=("Consolas", 10),
                                                     bg=self.colors["card"],
                                                     fg=self.colors["text"])
        self.uuid_output.pack(fill=tk.BOTH, expand=True)

        # Кнопки
        btn_frame = ttk.Frame(self.uuid_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text="🎲 Сгенерировать", style="Accent.TButton",
                   command=self.generate_uuid).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Копировать", command=self.copy_uuid).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Сохранить", command=self.save_uuid).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="🗑️ Очистить", command=lambda: self.uuid_output.delete("1.0", tk.END)).pack(
            side=tk.LEFT, padx=5)

    def generate_uuid(self):
        """Генерирует UUID"""
        import uuid

        self.uuid_output.delete("1.0", tk.END)
        count = self.uuid_count.get()
        version = self.uuid_version.get()
        uuids = []

        try:
            for _ in range(count):
                if version == "1":
                    u = uuid.uuid1()
                elif version == "3":
                    ns = self._get_namespace()
                    u = uuid.uuid3(ns, self.uuid_name.get())
                elif version == "4":
                    u = uuid.uuid4()
                elif version == "5":
                    ns = self._get_namespace()
                    u = uuid.uuid5(ns, self.uuid_name.get())
                else:
                    u = uuid.uuid4()

                # Форматирование
                uuid_str = str(u)
                if not self.uuid_braces.get():
                    uuid_str = uuid_str.replace("{", "").replace("}", "")
                if self.uuid_urn.get():
                    uuid_str = f"urn:uuid:{uuid_str}"
                if self.uuid_upper.get():
                    uuid_str = uuid_str.upper()

                uuids.append(uuid_str)
                self.uuid_output.insert(tk.END, uuid_str + "\n")

            getattr(self.app, 'show_toast', lambda x: None)(f"✅ Сгенерировано {count} UUID")
        except Exception as e:
            messagebox.showerror("❌ Ошибка", f"Не удалось сгенерировать UUID: {str(e)}")

    def _get_namespace(self):
        """Получает namespace для UUID v3/v5"""
        import uuid
        namespaces = {
            "DNS": uuid.NAMESPACE_DNS,
            "URL": uuid.NAMESPACE_URL,
            "OID": uuid.NAMESPACE_OID,
            "X500": uuid.NAMESPACE_X500
        }
        return namespaces.get(self.uuid_namespace.get(), uuid.NAMESPACE_DNS)

    def copy_uuid(self):
        """Копирует UUID в буфер обмена"""
        data = self.uuid_output.get("1.0", tk.END).strip()
        if data:
            self.parent.clipboard_clear()
            self.parent.clipboard_append(data)
            getattr(self.app, 'show_toast', lambda x: None)("✅ UUID скопированы")

    def save_uuid(self):
        """Сохраняет UUID в файл"""
        data = self.uuid_output.get("1.0", tk.END).strip()
        if not data:
            messagebox.showwarning("⚠️ Внимание", "Нет UUID для сохранения")
            return

        path = filedialog.asksaveasfilename(
            title="Сохранить UUID",
            defaultextension=".txt",
            filetypes=[("Текст", "*.txt"), ("Все файлы", "*.*")],
            initialdir=getattr(self.app, 'last_save_dir', os.path.expanduser("~"))
        )

        if path:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(data)
            setattr(self.app, 'last_save_dir', os.path.dirname(path))
            getattr(self.app, 'show_toast', lambda x: None)(f"✅ Сохранено в {os.path.basename(path)}")

    # =========================================================================
    # 7. АНАЛИЗ ЭНТРОПИИ
    # =========================================================================
    def create_entropy_tool(self):
        """Создаёт инструмент анализа энтропии"""
        # Выбор файла
        select_frame = ttk.LabelFrame(self.entropy_frame, text="📂 Выбор файла", padding=10)
        select_frame.pack(fill=tk.X, padx=10, pady=10)

        self.entropy_file_path = tk.StringVar()
        path_entry = ttk.Entry(select_frame, textvariable=self.entropy_file_path, state='readonly')
        path_entry.pack(fill=tk.X, pady=(0, 10))

        btn_row = ttk.Frame(select_frame)
        btn_row.pack(fill=tk.X)
        ttk.Button(btn_row, text="📂 Обзор...", command=self.select_entropy_file).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_row, text="🗑️ Очистить", command=lambda: self.entropy_file_path.set("")).pack(side=tk.LEFT)

        # Параметры анализа
        params_frame = ttk.LabelFrame(self.entropy_frame, text="⚙️ Параметры", padding=10)
        params_frame.pack(fill=tk.X, padx=10, pady=10)

        self.entropy_block_size = tk.IntVar(value=1024)
        ttk.Label(params_frame, text="Размер блока (байт):").pack(side=tk.LEFT, padx=(0, 5))
        ttk.Spinbox(params_frame, from_=256, to=65536, textvariable=self.entropy_block_size,
                    width=10, increment=256).pack(side=tk.LEFT, padx=5)

        # Результаты
        res_frame = ttk.LabelFrame(self.entropy_frame, text="📊 Результаты анализа", padding=10)
        res_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Общая энтропия
        summary_frame = ttk.Frame(res_frame)
        summary_frame.pack(fill=tk.X, pady=(0, 10))

        self.entropy_total_label = ttk.Label(summary_frame, text="Общая энтропия: -",
                                             font=("Segoe UI", 12, "bold"))
        self.entropy_total_label.pack(anchor=tk.W, pady=5)

        self.entropy_class_label = ttk.Label(summary_frame, text="Классификация: -")
        self.entropy_class_label.pack(anchor=tk.W)

        # График энтропии
        self.entropy_canvas = tk.Canvas(res_frame, height=200, bg=self.colors["card"])
        self.entropy_canvas.pack(fill=tk.X, pady=10)

        # Таблица по блокам
        columns = ("Смещение", "Энтропия", "Оценка")
        self.entropy_tree = ttk.Treeview(res_frame, columns=columns, show="headings", height=8)

        for col in columns:
            self.entropy_tree.heading(col, text=col)

        self.entropy_tree.column("Смещение", width=150, anchor=tk.W)
        self.entropy_tree.column("Энтропия", width=150, anchor=tk.CENTER)
        self.entropy_tree.column("Оценка", width=200, anchor=tk.W)

        scroll_y = ttk.Scrollbar(res_frame, orient="vertical", command=self.entropy_tree.yview)
        self.entropy_tree.configure(yscrollcommand=scroll_y.set)

        self.entropy_tree.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопки
        btn_frame = ttk.Frame(self.entropy_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text="🔍 Анализировать", style="Accent.TButton",
                   command=self.analyze_entropy).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Копировать отчёт", command=self.copy_entropy_report).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Сохранить", command=self.save_entropy_report).pack(side=tk.LEFT, padx=5)

    def select_entropy_file(self):
        """Выбирает файл для анализа энтропии"""
        path = filedialog.askopenfilename(
            title="Выберите файл",
            filetypes=[("Все файлы", "*.*")],
            initialdir=getattr(self.app, 'last_open_dir', os.path.expanduser("~"))
        )
        if path:
            self.entropy_file_path.set(path)
            setattr(self.app, 'last_open_dir', os.path.dirname(path))

    def analyze_entropy(self):
        """Анализирует энтропию файла"""
        path = self.entropy_file_path.get()
        if not path or not os.path.exists(path):
            messagebox.showwarning("⚠️ Ошибка", "Файл не выбран или не существует")
            return

        try:
            block_size = self.entropy_block_size.get()

            with open(path, 'rb') as f:
                data = f.read()

            file_size = len(data)

            # Расчёт общей энтропии
            total_entropy = self._calculate_entropy(data)

            # Классификация
            if total_entropy < 3.0:
                classification = "🟢 Низкая энтропия (текст, код)"
                color = "#44cc44"
            elif total_entropy < 6.0:
                classification = "🟡 Средняя энтропия (смешанные данные)"
                color = "#ffcc00"
            elif total_entropy < 7.5:
                classification = "🟠 Высокая энтропия (сжатые данные)"
                color = "#ff8800"
            else:
                classification = "🔴 Очень высокая энтропия (шифрование/случайные данные)"
                color = "#ff4444"

            self.entropy_total_label.config(text=f"Общая энтропия: {total_entropy:.4f} бит/байт")
            self.entropy_class_label.config(text=f"Классификация: {classification}", foreground=color)

            # Расчёт энтропии по блокам
            self.entropy_tree.delete(*self.entropy_tree.get_children())
            entropies = []
            offsets = []

            for i in range(0, file_size, block_size):
                block = data[i:i + block_size]
                if block:
                    entropy = self._calculate_entropy(block)
                    entropies.append(entropy)
                    offsets.append(i)

                    # Оценка блока
                    if entropy < 3.0:
                        eval_text = "Низкая (структурированные данные)"
                    elif entropy < 6.0:
                        eval_text = "Средняя (смешанные данные)"
                    elif entropy < 7.5:
                        eval_text = "Высокая (возможно сжатие)"
                    else:
                        eval_text = "Очень высокая (возможно шифрование)"

                    self.entropy_tree.insert("", tk.END, values=(
                        f"0x{i:08X}",
                        f"{entropy:.4f}",
                        eval_text
                    ))

            # Отрисовка графика
            self._draw_entropy_graph(offsets, entropies, total_entropy)

            getattr(self.app, 'show_toast', lambda x: None)("✅ Анализ завершён")

        except Exception as e:
            messagebox.showerror("❌ Ошибка", f"Не удалось проанализировать файл: {str(e)}")

    def _calculate_entropy(self, data: bytes) -> float:
        """Рассчитывает энтропию Шеннона"""
        if not data:
            return 0.0

        from collections import Counter
        import math

        counter = Counter(data)
        length = len(data)

        entropy = 0.0
        for count in counter.values():
            if count > 0:
                p = count / length
                entropy -= p * math.log2(p)

        return entropy

    def _draw_entropy_graph(self, offsets: list, entropies: list, total_entropy: float):
        """Отрисовывает график энтропии"""
        self.entropy_canvas.delete("all")

        if not entropies:
            return

        width = self.entropy_canvas.winfo_width()
        height = self.entropy_canvas.winfo_height()

        # Рисуем оси
        self.entropy_canvas.create_line(50, height - 30, width - 10, height - 30, fill=self.colors["text"])
        self.entropy_canvas.create_line(50, 10, 50, height - 30, fill=self.colors["text"])

        # Подписи осей
        self.entropy_canvas.create_text(width // 2, height - 10, text="Смещение (блоки)",
                                        fill=self.colors["text"])
        self.entropy_canvas.create_text(15, height // 2, text="Энтропия", angle=90,
                                        fill=self.colors["text"])

        # Масштабирование
        max_entropy = 8.0
        graph_width = width - 60
        graph_height = height - 50

        # Рисуем линию энтропии
        points = []
        for i, entropy in enumerate(entropies):
            x = 50 + (i / max(len(entropies) - 1, 1)) * graph_width
            y = height - 30 - (entropy / max_entropy) * graph_height
            points.append((x, y))

        if len(points) > 1:
            for i in range(len(points) - 1):
                x1, y1 = points[i]
                x2, y2 = points[i + 1]
                self.entropy_canvas.create_line(x1, y1, x2, y2, fill="#58A6FF", width=2)

        # Линия общей энтропии
        y_avg = height - 30 - (total_entropy / max_entropy) * graph_height
        self.entropy_canvas.create_line(50, y_avg, width - 10, y_avg,
                                        dash=(4, 4), fill="#ffcc00")
        self.entropy_canvas.create_text(width - 5, y_avg - 5, text=f"avg: {total_entropy:.2f}",
                                        fill="#ffcc00", anchor=tk.NE)

    def copy_entropy_report(self):
        """Копирует отчёт в буфер обмена"""
        report = f"Entropy Analysis Report\n"
        report += f"File: {self.entropy_file_path.get()}\n"
        report += f"{self.entropy_total_label.cget('text')}\n"
        report += f"{self.entropy_class_label.cget('text')}\n\n"

        for item in self.entropy_tree.get_children():
            values = self.entropy_tree.item(item, 'values')
            report += f"{values[0]}: {values[1]} - {values[2]}\n"

        self.parent.clipboard_clear()
        self.parent.clipboard_append(report)
        getattr(self.app, 'show_toast', lambda x: None)("✅ Отчёт скопирован")

    def save_entropy_report(self):
        """Сохраняет отчёт в файл"""
        path = filedialog.asksaveasfilename(
            title="Сохранить отчёт",
            defaultextension=".txt",
            filetypes=[("Текст", "*.txt"), ("Все файлы", "*.*")],
            initialdir=getattr(self.app, 'last_save_dir', os.path.expanduser("~"))
        )

        if path:
            report = f"{self.entropy_total_label.cget('text')}\n"
            report += f"{self.entropy_class_label.cget('text')}\n"

            with open(path, 'w', encoding='utf-8') as f:
                f.write(report)

            setattr(self.app, 'last_save_dir', os.path.dirname(path))
            getattr(self.app, 'show_toast', lambda x: None)(f"✅ Сохранено в {os.path.basename(path)}")

    # =========================================================================
    # 8. ИЗВЛЕЧЕНИЕ СТРОК
    # =========================================================================
    def create_strings_tool(self):
        """Создаёт инструмент извлечения строк"""
        # Выбор файла
        select_frame = ttk.LabelFrame(self.strings_frame, text="📂 Выбор файла", padding=10)
        select_frame.pack(fill=tk.X, padx=10, pady=10)

        self.strings_file_path = tk.StringVar()
        path_entry = ttk.Entry(select_frame, textvariable=self.strings_file_path, state='readonly')
        path_entry.pack(fill=tk.X, pady=(0, 10))

        btn_row = ttk.Frame(select_frame)
        btn_row.pack(fill=tk.X)
        ttk.Button(btn_row, text="📂 Обзор...", command=self.select_strings_file).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_row, text="🗑️ Очистить", command=lambda: self.strings_file_path.set("")).pack(side=tk.LEFT)

        # Параметры
        params_frame = ttk.LabelFrame(self.strings_frame, text="⚙️ Параметры поиска", padding=10)
        params_frame.pack(fill=tk.X, padx=10, pady=10)

        # Минимальная длина
        len_frame = ttk.Frame(params_frame)
        len_frame.pack(fill=tk.X, pady=5)

        ttk.Label(len_frame, text="Мин. длина:").pack(side=tk.LEFT, padx=(0, 10))
        self.strings_min_len = tk.IntVar(value=4)
        ttk.Spinbox(len_frame, from_=2, to=100, textvariable=self.strings_min_len,
                    width=5).pack(side=tk.LEFT, padx=5)

        # Кодировки
        enc_frame = ttk.Frame(params_frame)
        enc_frame.pack(fill=tk.X, pady=5)

        self.strings_ascii = tk.BooleanVar(value=True)
        self.strings_utf16 = tk.BooleanVar(value=True)
        self.strings_utf8 = tk.BooleanVar(value=False)

        ttk.Checkbutton(enc_frame, text="ASCII", variable=self.strings_ascii).pack(side=tk.LEFT, padx=5)
        ttk.Checkbutton(enc_frame, text="UTF-16 LE", variable=self.strings_utf16).pack(side=tk.LEFT, padx=5)
        ttk.Checkbutton(enc_frame, text="UTF-8", variable=self.strings_utf8).pack(side=tk.LEFT, padx=5)

        # Фильтр
        filter_frame = ttk.Frame(params_frame)
        filter_frame.pack(fill=tk.X, pady=5)

        ttk.Label(filter_frame, text="Фильтр (regex):").pack(side=tk.LEFT, padx=(0, 5))
        self.strings_filter = tk.StringVar()
        ttk.Entry(filter_frame, textvariable=self.strings_filter, width=40).pack(side=tk.LEFT)

        # Результаты
        res_frame = ttk.LabelFrame(self.strings_frame, text="📋 Найденные строки", padding=10)
        res_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        columns = ("Смещение", "Строка", "Длина")
        self.strings_tree = ttk.Treeview(res_frame, columns=columns, show="headings", height=15)

        for col in columns:
            self.strings_tree.heading(col, text=col)

        self.strings_tree.column("Смещение", width=120, anchor=tk.W)
        self.strings_tree.column("Строка", width=400, anchor=tk.W)
        self.strings_tree.column("Длина", width=80, anchor=tk.CENTER)

        scroll_y = ttk.Scrollbar(res_frame, orient="vertical", command=self.strings_tree.yview)
        self.strings_tree.configure(yscrollcommand=scroll_y.set)

        self.strings_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопки
        btn_frame = ttk.Frame(self.strings_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text="🔍 Извлечь строки", style="Accent.TButton",
                   command=self.extract_strings).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Копировать выбранное", command=self.copy_strings_selected).pack(side=tk.LEFT,
                                                                                                      padx=5)
        ttk.Button(btn_frame, text="📋 Копировать всё", command=self.copy_all_strings).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Сохранить", command=self.save_strings).pack(side=tk.LEFT, padx=5)

    def select_strings_file(self):
        """Выбирает файл для извлечения строк"""
        path = filedialog.askopenfilename(
            title="Выберите файл",
            filetypes=[("Все файлы", "*.*")],
            initialdir=getattr(self.app, 'last_open_dir', os.path.expanduser("~"))
        )
        if path:
            self.strings_file_path.set(path)
            setattr(self.app, 'last_open_dir', os.path.dirname(path))

    def extract_strings(self):
        """Извлекает строки из файла"""
        path = self.strings_file_path.get()
        if not path or not os.path.exists(path):
            messagebox.showwarning("⚠️ Ошибка", "Файл не выбран или не существует")
            return

        try:
            self.strings_tree.delete(*self.strings_tree.get_children())
            self._strings_full_by_item = {}

            with open(path, 'rb') as f:
                data = f.read()

            min_len = self.strings_min_len.get()
            strings_found = []

            # ASCII
            if self.strings_ascii.get():
                strings_found.extend(self._extract_ascii_strings(data, min_len))

            # UTF-16 LE
            if self.strings_utf16.get():
                strings_found.extend(self._extract_utf16_strings(data, min_len))

            # UTF-8
            if self.strings_utf8.get():
                strings_found.extend(self._extract_utf8_strings(data, min_len))

            # Одна и та же строка может быть найдена разными кодировками.
            # Убираем дубли, только если их байтовые диапазоны пересекаются:
            # одинаковый текст в разных местах файла — самостоятельная находка.
            unique_strings = []
            seen_strings = {}
            for offset, string in sorted(strings_found, key=lambda item: item[0]):
                byte_len = max(
                    len(string.encode('utf-8', errors='replace')),
                    len(string.encode('utf-16-le', errors='replace')),
                )
                intervals = seen_strings.setdefault(string, [])
                if any(old_start < offset + byte_len and offset < old_end
                       for old_start, old_end in intervals):
                    continue
                intervals.append((offset, offset + max(byte_len, 1)))
                unique_strings.append((offset, string))
            strings_found = unique_strings

            # Сортировка по смещению
            strings_found.sort(key=lambda x: x[0])

            # Фильтрация regex
            filter_pattern = self.strings_filter.get().strip()
            if filter_pattern:
                import re
                try:
                    pattern = re.compile(filter_pattern)
                    strings_found = [s for s in strings_found if pattern.search(s[1])]
                except re.error as e:
                    messagebox.showwarning("⚠️ Ошибка regex", f"Неверный шаблон: {str(e)}")
                    return

            # Вставка в таблицу
            for offset, string in strings_found:
                item_id = self.strings_tree.insert("", tk.END, values=(
                    f"0x{offset:08X}",
                    string[:100],  # Обрезаем длинные строки
                    len(string)
                ))
                self._strings_full_by_item[item_id] = string

            getattr(self.app, 'show_toast', lambda x: None)(f"✅ Найдено {len(strings_found)} строк")

        except Exception as e:
            messagebox.showerror("❌ Ошибка", f"Не удалось извлечь строки: {str(e)}")

    def _extract_ascii_strings(self, data: bytes, min_len: int) -> list:
        """Извлекает ASCII строки"""
        strings = []
        current_string = ""
        start_offset = 0

        for i, byte in enumerate(data):
            if 32 <= byte <= 126:  # Печатаемые ASCII символы
                if not current_string:
                    start_offset = i
                current_string += chr(byte)
            else:
                if len(current_string) >= min_len:
                    strings.append((start_offset, current_string))
                current_string = ""

        if len(current_string) >= min_len:
            strings.append((start_offset, current_string))

        return strings

    @staticmethod
    def _is_plausible_utf16_char(char: str) -> bool:
        """Допускает осмысленный текст (ASCII/латиница/кириллица), отсекая
        случайные CJK-иероглифы при неверном порядке байт."""
        if char == ' ':
            return True
        code = ord(char)
        if 0x20 <= code <= 0x7E:
            return True
        if 0x00A0 <= code <= 0x024F or 0x0370 <= code <= 0x052F:
            return True  # Latin-1/Extended, греческий, кириллица
        return False

    def _extract_utf16_strings(self, data: bytes, min_len: int) -> list:
        """Извлекает UTF-16 LE/BE строки (включая не-ASCII) с обоих выравниваний."""
        strings = []
        byte_len = len(data)
        for encoding in ('utf-16-le', 'utf-16-be'):
            for alignment in (0, 1):
                i = alignment
                while i + 1 < byte_len:
                    start = i
                    chars = []
                    while i + 1 < byte_len:
                        try:
                            char = data[i:i + 2].decode(encoding)
                        except UnicodeDecodeError:
                            break
                        # Пробел разрешён внутри строки, управляющие символы
                        # (включая NUL) служат границей.
                        if self._is_plausible_utf16_char(char):
                            chars.append(char)
                            i += 2
                        else:
                            break
                    if len(chars) >= min_len:
                        text = ''.join(chars)
                        strings.append((start, text))
                    if i == start:
                        i += 2
        # При неверном порядке байт ASCII-строка превращается в её суффикс со
        # сдвигом на 1 байт (LE→BE). Такой суффикс целиком содержится в уже
        # найденной строке — убираем дубликат.
        filtered = []
        accepted_ranges = []
        # В одном байтовом диапазоне строка имеет единственную верную
        # интерпретацию; пересекающиеся варианты — артефакт сдвига.
        for start, text in sorted(strings, key=lambda item: (item[0], -len(item[1]))):
            end = start + len(text) * 2
            if any(start < old_end and old_start < end for old_start, old_end in accepted_ranges):
                continue
            accepted_ranges.append((start, end))
            filtered.append((start, text))
        return filtered

    def _extract_utf8_strings(self, data: bytes, min_len: int) -> list:
        """Извлекает печатные ASCII/UTF-8 последовательности, включая многобайтные."""
        strings = []
        i = 0
        byte_len = len(data)
        while i < len(data):
            start_offset = i
            chars = []
            while i < byte_len:
                byte = data[i]
                if byte < 128:
                    if 32 <= byte <= 126:
                        chars.append(chr(byte))
                        i += 1
                        continue
                    break
                if 0xC2 <= byte <= 0xDF:
                    width = 2
                elif 0xE0 <= byte <= 0xEF:
                    width = 3
                elif 0xF0 <= byte <= 0xF4:
                    width = 4
                else:
                    break
                if i + width > byte_len:
                    break
                try:
                    char = data[i:i + width].decode("utf-8")
                except UnicodeDecodeError:
                    break
                if not char.isprintable():
                    break
                chars.append(char)
                i += width
            # Чистый ASCII возвращаем и здесь: метод остаётся самостоятельным
            # UTF-8/ASCII-сканером, а дубли с ASCII-сканером устраняются в
            # _extract_strings по пересечению байтовых диапазонов.
            if len(chars) >= min_len:
                strings.append((start_offset, "".join(chars)))
            if i == start_offset:
                i += 1
        return strings

    def _full_string_for_item(self, item_id: str, display_values) -> str:
        return getattr(self, "_strings_full_by_item", {}).get(item_id, display_values[1])

    def _all_extracted_strings_text(self) -> str:
        text = ""
        for item_id in self.strings_tree.get_children():
            values = self.strings_tree.item(item_id, 'values')
            if len(values) >= 2:
                text += f"{values[0]}: {self._full_string_for_item(item_id, values)}\n"
        return text

    def copy_strings_selected(self):
        """Копирует выбранную строку"""
        selection = self.strings_tree.selection()
        if not selection:
            messagebox.showwarning("⚠️ Внимание", "Выберите строку для копирования")
            return

        item = self.strings_tree.item(selection[0])
        values = item['values']
        if len(values) >= 2:
            self.parent.clipboard_clear()
            self.parent.clipboard_append(self._full_string_for_item(selection[0], values))
            getattr(self.app, 'show_toast', lambda x: None)("✅ Строка скопирована")

    def copy_all_strings(self):
        """Копирует все строки"""
        text = self._all_extracted_strings_text()

        if text:
            self.parent.clipboard_clear()
            self.parent.clipboard_append(text)
            getattr(self.app, 'show_toast', lambda x: None)("✅ Все строки скопированы")

    def save_strings(self):
        """Сохраняет строки в файл"""
        text = self._all_extracted_strings_text()

        if not text:
            messagebox.showwarning("⚠️ Внимание", "Нет строк для сохранения")
            return

        path = filedialog.asksaveasfilename(
            title="Сохранить строки",
            defaultextension=".txt",
            filetypes=[("Текст", "*.txt"), ("Все файлы", "*.*")],
            initialdir=getattr(self.app, 'last_save_dir', os.path.expanduser("~"))
        )

        if path:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(text)
            setattr(self.app, 'last_save_dir', os.path.dirname(path))
            getattr(self.app, 'show_toast', lambda x: None)(f"✅ Сохранено в {os.path.basename(path)}")

    # =========================================================================
    # 9. СТЕГАНОАНАЛИЗ
    # =========================================================================
    def create_steganalysis_tool(self):
        """Создаёт инструмент стеганоанализа"""
        # Выбор файла
        select_frame = ttk.LabelFrame(self.steg_frame, text="📂 Выбор изображения", padding=10)
        select_frame.pack(fill=tk.X, padx=10, pady=10)

        self.steg_file_path = tk.StringVar()
        path_entry = ttk.Entry(select_frame, textvariable=self.steg_file_path, state='readonly')
        path_entry.pack(fill=tk.X, pady=(0, 10))

        btn_row = ttk.Frame(select_frame)
        btn_row.pack(fill=tk.X)
        ttk.Button(btn_row, text="📂 Обзор...", command=self.select_steg_file).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_row, text="🗑️ Очистить", command=lambda: self.steg_file_path.set("")).pack(side=tk.LEFT)

        # Методы анализа
        methods_frame = ttk.LabelFrame(self.steg_frame, text="🔍 Методы анализа", padding=10)
        methods_frame.pack(fill=tk.X, padx=10, pady=10)

        self.steg_chi_square = tk.BooleanVar(value=True)
        self.steg_rsz = tk.BooleanVar(value=True)
        self.steg_visual = tk.BooleanVar(value=True)
        self.steg_histogram = tk.BooleanVar(value=True)

        ttk.Checkbutton(methods_frame, text="Chi-Square анализ", variable=self.steg_chi_square).pack(side=tk.LEFT,
                                                                                                     padx=10)
        ttk.Checkbutton(methods_frame, text="RS-анализ", variable=self.steg_rsz).pack(side=tk.LEFT, padx=10)
        ttk.Checkbutton(methods_frame, text="Визуальный анализ", variable=self.steg_visual).pack(side=tk.LEFT, padx=10)
        ttk.Checkbutton(methods_frame, text="Гистограмма", variable=self.steg_histogram).pack(side=tk.LEFT, padx=10)

        # Результаты
        res_frame = ttk.LabelFrame(self.steg_frame, text="📊 Результаты анализа", padding=10)
        res_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.steg_result_text = scrolledtext.ScrolledText(res_frame, height=15,
                                                          font=("Consolas", 10),
                                                          bg=self.colors["card"],
                                                          fg=self.colors["text"])
        self.steg_result_text.pack(fill=tk.BOTH, expand=True)

        # Кнопки
        btn_frame = ttk.Frame(self.steg_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text="🔍 Начать анализ", style="Accent.TButton",
                   command=self.analyze_stego).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Копировать отчёт", command=self.copy_steg_report).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Сохранить", command=self.save_steg_report).pack(side=tk.LEFT, padx=5)

    def select_steg_file(self):
        """Выбирает изображение для анализа"""
        path = filedialog.askopenfilename(
            title="Выберите изображение",
            filetypes=[("Изображения", "*.png *.jpg *.jpeg *.bmp *.tiff"), ("Все файлы", "*.*")],
            initialdir=getattr(self.app, 'last_open_dir', os.path.expanduser("~"))
        )
        if path:
            self.steg_file_path.set(path)
            setattr(self.app, 'last_open_dir', os.path.dirname(path))

    def analyze_stego(self):
        """Выполняет стеганоанализ"""
        path = self.steg_file_path.get()
        if not path or not os.path.exists(path):
            messagebox.showwarning("⚠️ Ошибка", "Файл не выбран или не существует")
            return

        try:
            from PIL import Image
            import numpy as np

            with Image.open(path) as img:
                img.load()
                img_width, img_height, img_mode = img.width, img.height, img.mode
                if img.mode not in ('RGB', 'RGBA', 'L'):
                    img = img.convert('RGB')
                img_array = np.array(img)

            self.steg_result_text.delete("1.0", tk.END)
            report = "=" * 60 + "\n"
            report += "🔍 ОТЧЁТ СТЕГАНОАНАЛИЗА\n"
            report += "=" * 60 + "\n\n"
            report += f"📁 Файл: {os.path.basename(path)}\n"
            report += f"📏 Размер: {img_width}x{img_height}\n"
            report += f"🎨 Режим: {img_mode}\n"
            report += "ℹ️ Результаты — статистические признаки, а не доказательство. " \
                      "Альфа-канал исключён из LSB-тестов.\n\n"

            # Chi-Square анализ
            if self.steg_chi_square.get():
                report += "-" * 60 + "\n"
                report += "📊 ПАРНЫЙ CHI-SQUARE АНАЛИЗ (Уэстфельд—Пфитцман)\n"
                report += "-" * 60 + "\n"

                chi = FileAnalyzer.analyze_lsb_chi_square(img_array)
                report += f"χ² статистика: {chi['chi_square']:.4f}\n"
                report += f"Степени свободы: {chi['degrees_of_freedom']}\n"
                report += f"P-value: {chi['p_value']:.6f}\n"
                report += f"Активных пар: {chi['active_pairs']}; значений: {chi.get('sample_values', 0)}\n"
                for channel in chi.get('channels', []):
                    report += (
                        f"  Канал {channel['channel']}: χ²={channel['chi_square']:.3f}, "
                        f"df={channel['degrees_of_freedom']}, p={channel['p_value']:.6f}\n"
                    )
                report += f"Вывод: {chi['interpretation']}\n"
                report += "\n"

            # RS-анализ
            if self.steg_rsz.get():
                report += "-" * 60 + "\n"
                report += "📊 RS-АНАЛИЗ\n"
                report += "-" * 60 + "\n"

                rs_result = self._rs_analysis(img_array)
                report += f"R_M: {rs_result['r_plus']:.4f} | S_M: {rs_result['s_plus']:.4f}\n"
                report += f"R_-M: {rs_result['r_minus']:.4f} | S_-M: {rs_result['s_minus']:.4f}\n"
                report += f"Асимметрия R_M−S_M: {rs_result['imbalance']:+.4f}\n"
                estimate = rs_result.get('estimated_payload_rate')
                if estimate is None:
                    report += "Оценка доли вложения: недоступна (условия применимости не выполнены)\n"
                else:
                    report += f"Оценка доли изменённых LSB: {estimate * 100:.1f}%\n"
                report += f"Вывод: {rs_result['interpretation']}\n"
                report += "\n"

            # Визуальный анализ
            if self.steg_visual.get():
                report += "-" * 60 + "\n"
                report += "📊 ВИЗУАЛЬНЫЙ АНАЛИЗ МЛАДШИХ БИТОВ\n"
                report += "-" * 60 + "\n"

                lsb_entropy = self._analyze_lsb_planes(img_array)
                report += f"Энтропия LSB плоскости: {lsb_entropy:.4f}\n"

                if lsb_entropy > 0.99:
                    report += "⚠️ ВЫВОД: LSB-плоскость почти равновероятна — совместимо с шифрованием/стеганографией, но также с шумом и насыщенными градиентами\n"
                else:
                    report += "ℹ️ ВЫВОД: В LSB-плоскости есть структура; это не исключает частичное или адаптивное вложение\n"
                report += "Визуальный тест оценивает только энтропию бинарной плоскости и не является детектором.\n"
                report += "\n"

            # Гистограмма — ранее флажок существовал, но раздел не строился.
            if self.steg_histogram.get():
                report += "-" * 60 + "\n"
                report += "📊 ГИСТОГРАММНЫЙ АНАЛИЗ\n"
                report += "-" * 60 + "\n"
                hist = FileAnalyzer.analyze_histogram(img_array)
                report += f"Значений: {hist.get('sample_values', 0)}\n"
                report += f"Пиков: {hist['peaks_count']} | Провалов: {hist['valleys_count']}\n"
                report += f"Периодичность: {hist['periodicity_score']:.4f}\n"
                report += f"χ² равномерности: {hist['chi_square_statistic']:.3f}, p={hist['chi_square_pvalue']:.6f}\n"
                report += f"Вывод: {hist['interpretation']}\n"
                report += "Равномерная гистограмма неспецифична (шум, шифр, градиент); оценивайте вместе с парным χ² и RS.\n"
                report += "\n"

            self.steg_result_text.insert("1.0", report)
            getattr(self.app, 'show_toast', lambda x: None)("✅ Анализ завершён")

        except Exception as e:
            messagebox.showerror("❌ Ошибка", f"Не удалось выполнить анализ: {str(e)}")

    def _chi_square_analysis(self, img_array: np.ndarray) -> tuple:
        """Совместимая обёртка: парный χ², возвращает (статистика, p)."""
        result = FileAnalyzer.analyze_lsb_chi_square(img_array)
        return result['chi_square'], result['p_value']

    def _rs_analysis(self, img_array: np.ndarray) -> dict:
        """Совместимая обёртка реального RS-анализа (без подсчёта чётности)."""
        return FileAnalyzer.analyze_rs(img_array)

    def _analyze_lsb_planes(self, img_array: np.ndarray) -> float:
        """Анализирует энтропию LSB плоскости"""
        import math
        from collections import Counter

        arr = np.asarray(img_array)
        if arr.ndim == 3:
            arr = arr[:, :, :min(3, arr.shape[2])]
        lsb_plane = (arr & 1).reshape(-1)

        counter = Counter(lsb_plane)
        total = len(lsb_plane)
        if total == 0:
            return 0.0

        entropy = 0.0
        for count in counter.values():
            if count > 0:
                p = count / total
                entropy -= p * math.log2(p)

        # Нормализация (максимальная энтропия для бинарного = 1)
        return entropy

    def copy_steg_report(self):
        """Копирует отчёт"""
        report = self.steg_result_text.get("1.0", tk.END).strip()
        if report:
            self.parent.clipboard_clear()
            self.parent.clipboard_append(report)
            getattr(self.app, 'show_toast', lambda x: None)("✅ Отчёт скопирован")

    def save_steg_report(self):
        """Сохраняет отчёт"""
        report = self.steg_result_text.get("1.0", tk.END).strip()
        if not report:
            messagebox.showwarning("⚠️ Внимание", "Нет отчёта для сохранения")
            return

        path = filedialog.asksaveasfilename(
            title="Сохранить отчёт",
            defaultextension=".txt",
            filetypes=[("Текст", "*.txt"), ("Все файлы", "*.*")],
            initialdir=getattr(self.app, 'last_save_dir', os.path.expanduser("~"))
        )

        if path:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(report)
            setattr(self.app, 'last_save_dir', os.path.dirname(path))
            getattr(self.app, 'show_toast', lambda x: None)(f"✅ Сохранено в {os.path.basename(path)}")

    # =========================================================================
    # 10. PE-АНАЛИЗАТОР
    # =========================================================================
    def create_pe_tool(self):
        """Создаёт PE-анализатор"""
        # Выбор файла
        select_frame = ttk.LabelFrame(self.pe_frame, text="📂 Выбор PE файла", padding=10)
        select_frame.pack(fill=tk.X, padx=10, pady=10)

        self.pe_file_path = tk.StringVar()
        path_entry = ttk.Entry(select_frame, textvariable=self.pe_file_path, state='readonly')
        path_entry.pack(fill=tk.X, pady=(0, 10))

        btn_row = ttk.Frame(select_frame)
        btn_row.pack(fill=tk.X)
        ttk.Button(btn_row, text="📂 Обзор...", command=self.select_pe_file).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_row, text="🗑️ Очистить", command=lambda: self.pe_file_path.set("")).pack(side=tk.LEFT)

        # Результаты
        res_frame = ttk.LabelFrame(self.pe_frame, text="📊 Результаты анализа", padding=10)
        res_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        self.pe_result_text = scrolledtext.ScrolledText(res_frame, height=20,
                                                        font=("Consolas", 10),
                                                        bg=self.colors["card"],
                                                        fg=self.colors["text"])
        self.pe_result_text.pack(fill=tk.BOTH, expand=True)

        # Кнопки
        btn_frame = ttk.Frame(self.pe_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text="🔍 Анализировать", style="Accent.TButton",
                   command=self.analyze_pe).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Копировать", command=self.copy_pe_report).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Сохранить", command=self.save_pe_report).pack(side=tk.LEFT, padx=5)

    def select_pe_file(self):
        """Выбирает PE файл"""
        path = filedialog.askopenfilename(
            title="Выберите PE файл",
            filetypes=[("PE файлы", "*.exe *.dll *.sys *.ocx"), ("Все файлы", "*.*")],
            initialdir=getattr(self.app, 'last_open_dir', os.path.expanduser("~"))
        )
        if path:
            self.pe_file_path.set(path)
            setattr(self.app, 'last_open_dir', os.path.dirname(path))

    def analyze_pe(self):
        """Анализирует PE файл"""
        path = self.pe_file_path.get()
        if not path or not os.path.isfile(path):
            messagebox.showwarning("⚠️ Ошибка", "Файл не выбран или не существует")
            return

        try:
            self.pe_result_text.delete("1.0", tk.END)
            info = FileAnalyzer.parse_pe_header(path)
            magic_name = "PE32+" if info['is_pe32_plus'] else "PE32"
            report = "=" * 62 + "\n"
            report += "💾 PE/COFF — АНАЛИЗ ЗАГОЛОВКА\n"
            report += "=" * 62 + "\n\n"
            report += f"Файл: {os.path.basename(path)}\n"
            report += f"Размер: {info['file_size']:,} байт\n"
            report += f"DOS-сигнатура: MZ; PE Offset: 0x{info['pe_offset']:08X}\n"
            report += f"Архитектура: {info['machine_name']}\n"
            report += f"Тип файла: {magic_name}; {'DLL' if info['is_dll'] else 'EXE/другой PE-образ'}\n"
            if 0 <= info['timestamp'] <= 0xFFFFFFFF:
                report += f"Timestamp (локальное время): {time.strftime('%Y-%m-%d %H:%M:%S', time.localtime(info['timestamp']))}\n"
            report += f"Секций: {info['num_sections']}; размер Optional Header: {info['optional_size']} байт (разобран корректно)\n"
            report += f"Точка входа: RVA 0x{info['entry_rva']:08X}"
            report += f" → секция {info['entry_section']}\n" if info['entry_section'] else " → не сопоставлена с секцией\n"
            report += f"ImageBase: 0x{info['image_base']:X}\n\n"

            report += "📋 СЕКЦИИ\n" + "-" * 62 + "\n"
            for section in info['sections']:
                report += f"\n{section['name'] or '<без имени>'}:\n"
                report += f"  Virtual Size: 0x{section['virtual_size']:08X} | Virtual Address: 0x{section['virtual_addr']:08X}\n"
                report += f"  Raw Size:     0x{section['raw_size']:08X} | Raw Address:     0x{section['raw_addr']:08X}\n"
                report += f"  Права/тип: {', '.join(section['flags']) or 'не указаны'}\n"

            report += "\n📋 ЗАЩИТНЫЕ ФЛАГИ ЗАГОЛОВКА\n" + "-" * 62 + "\n"
            report += f"NX/DEP (NX_COMPAT): {'установлен' if info['has_nx'] else 'НЕ установлен'}\n"
            report += f"ASLR (DYNAMIC_BASE): {'установлен' if info['has_aslr'] else 'НЕ установлен'}\n"
            report += f"Control Flow Guard: {'установлен' if info['has_cfg'] else 'НЕ установлен'}\n"
            report += f"Таблица сертификатов Authenticode: {'присутствует (НЕ проверена криптографически)' if info['has_certificate'] else 'отсутствует'}\n"
            report += "Флаги заголовка не гарантируют включение ASLR/DEP/CFG в системе. PE-разбор не заменяет антивирусную проверку.\n"

            report += "\n📋 ПРЕДУПРЕЖДЕНИЯ\n" + "-" * 62 + "\n"
            if info['warnings']:
                report += "\n".join(f"⚠️ {item}" for item in info['warnings'])
            else:
                report += "Структурных аномалий в разобранных полях не обнаружено."
            report += "\n"
            self.pe_result_text.insert("1.0", report)
            getattr(self.app, 'show_toast', lambda x: None)("✅ Анализ завершён")

        except Exception as e:
            self.pe_result_text.insert("1.0", f"❌ Ошибка разбора PE: {e}\n")
            messagebox.showerror("❌ Ошибка", f"Не удалось проанализировать файл: {str(e)}")

    def copy_pe_report(self):
        """Копирует отчёт"""
        report = self.pe_result_text.get("1.0", tk.END).strip()
        if report:
            self.parent.clipboard_clear()
            self.parent.clipboard_append(report)
            getattr(self.app, 'show_toast', lambda x: None)("✅ Отчёт скопирован")

    def save_pe_report(self):
        """Сохраняет отчёт"""
        report = self.pe_result_text.get("1.0", tk.END).strip()
        if not report:
            messagebox.showwarning("⚠️ Внимание", "Нет отчёта для сохранения")
            return

        path = filedialog.asksaveasfilename(
            title="Сохранить отчёт",
            defaultextension=".txt",
            filetypes=[("Текст", "*.txt"), ("Все файлы", "*.*")],
            initialdir=getattr(self.app, 'last_save_dir', os.path.expanduser("~"))
        )

        if path:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(report)
            setattr(self.app, 'last_save_dir', os.path.dirname(path))
            getattr(self.app, 'show_toast', lambda x: None)(f"✅ Сохранено в {os.path.basename(path)}")

    # =========================================================================
    # 11. АРХИВ-АНАЛИЗАТОР
    # =========================================================================
    def create_archive_tool(self):
        """Создаёт архив-анализатор"""
        # Выбор файла
        select_frame = ttk.LabelFrame(self.archive_frame, text="📂 Выбор архива", padding=10)
        select_frame.pack(fill=tk.X, padx=10, pady=10)

        self.archive_file_path = tk.StringVar()
        path_entry = ttk.Entry(select_frame, textvariable=self.archive_file_path, state='readonly')
        path_entry.pack(fill=tk.X, pady=(0, 10))

        btn_row = ttk.Frame(select_frame)
        btn_row.pack(fill=tk.X)
        ttk.Button(btn_row, text="📂 Обзор...", command=self.select_archive_file).pack(side=tk.LEFT, padx=(0, 5))
        ttk.Button(btn_row, text="🗑️ Очистить", command=lambda: self.archive_file_path.set("")).pack(side=tk.LEFT)

        # Результаты
        res_frame = ttk.LabelFrame(self.archive_frame, text="📦 Содержимое архива", padding=10)
        res_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        columns = ("Имя файла", "Размер", "Сжатие", "Дата")
        self.archive_tree = ttk.Treeview(res_frame, columns=columns, show="headings", height=15)

        for col in columns:
            self.archive_tree.heading(col, text=col)

        self.archive_tree.column("Имя файла", width=300, anchor=tk.W)
        self.archive_tree.column("Размер", width=100, anchor=tk.CENTER)
        self.archive_tree.column("Сжатие", width=100, anchor=tk.CENTER)
        self.archive_tree.column("Дата", width=150, anchor=tk.W)

        scroll_y = ttk.Scrollbar(res_frame, orient="vertical", command=self.archive_tree.yview)
        self.archive_tree.configure(yscrollcommand=scroll_y.set)

        self.archive_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        # Кнопки
        btn_frame = ttk.Frame(self.archive_frame)
        btn_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Button(btn_frame, text="🔍 Анализировать", style="Accent.TButton",
                   command=self.analyze_archive).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="📋 Копировать список", command=self.copy_archive_list).pack(side=tk.LEFT, padx=5)
        ttk.Button(btn_frame, text="💾 Сохранить список", command=self.save_archive_list).pack(side=tk.LEFT, padx=5)

    def select_archive_file(self):
        """Выбирает архив"""
        path = filedialog.askopenfilename(
            title="Выберите архив",
            filetypes=[("Архивы", "*.zip *.rar *.7z *.tar *.gz *.bz2"), ("Все файлы", "*.*")],
            initialdir=getattr(self.app, 'last_open_dir', os.path.expanduser("~"))
        )
        if path:
            self.archive_file_path.set(path)
            setattr(self.app, 'last_open_dir', os.path.dirname(path))

    def analyze_archive(self):
        """Анализирует архив"""
        path = self.archive_file_path.get()
        if not path or not os.path.exists(path):
            messagebox.showwarning("⚠️ Ошибка", "Файл не выбран или не существует")
            return

        try:
            ext = os.path.splitext(path)[1].lower()
            if ext in ['.zip', '.tar', '.gz', '.bz2'] and os.path.getsize(path) > ARCHIVE_MAX_INPUT_BYTES:
                raise ValueError(
                    "Архив больше безопасного лимита "
                    f"{ARCHIVE_MAX_INPUT_BYTES // (1024 * 1024)} МБ и не будет открыт."
                )

            notice = None
            if ext == '.zip':
                notice = self._analyze_zip(path)
            elif ext in ['.tar', '.gz', '.bz2']:
                notice = self._analyze_tar(path)
            else:
                messagebox.showinfo("ℹ️ Информация", f"Формат {ext} пока не поддерживается")
                return

            if notice:
                messagebox.showwarning("⚠️ Ограничение списка", notice)
            getattr(self.app, 'show_toast', lambda x: None)("✅ Анализ завершён")

        except Exception as e:
            messagebox.showerror("❌ Ошибка", f"Не удалось проанализировать архив: {str(e)}")

    @staticmethod
    def _check_zip_listing_limits(path: str) -> int:
        """Проверяет EOCD до открытия ZipFile, чтобы не загрузить огромный каталог."""
        import struct

        file_size = os.path.getsize(path)
        if file_size > ARCHIVE_MAX_INPUT_BYTES:
            raise ValueError(
                "ZIP-архив превышает безопасный лимит "
                f"{ARCHIVE_MAX_INPUT_BYTES // (1024 * 1024)} МБ."
            )

        with open(path, 'rb') as archive_file:
            tail_start = max(0, file_size - 65557)
            archive_file.seek(tail_start)
            tail = archive_file.read()
            candidate = tail.rfind(b'PK\x05\x06')
            while candidate != -1:
                if candidate + 22 <= len(tail):
                    (comment_len,) = struct.unpack_from('<H', tail, candidate + 20)
                    if candidate + 22 + comment_len == len(tail):
                        break
                candidate = tail.rfind(b'PK\x05\x06', 0, candidate)
            if candidate == -1 or candidate + 22 > len(tail):
                raise zipfile.BadZipFile("Не найден корректный конец центрального каталога ZIP")

            (_, _, _, _, entries_total, cd_size, cd_offset, _) = struct.unpack_from(
                '<4s4H2LH', tail, candidate
            )

            if entries_total == 0xFFFF or cd_size == 0xFFFFFFFF or cd_offset == 0xFFFFFFFF:
                eocd_offset = tail_start + candidate
                if eocd_offset < 20:
                    raise zipfile.BadZipFile("Некорректный ZIP64: отсутствует локатор")
                archive_file.seek(eocd_offset - 20)
                locator = archive_file.read(20)
                if len(locator) < 20:
                    raise zipfile.BadZipFile("Некорректный ZIP64: локатор обрезан")
                locator_sig, _, zip64_offset, _ = struct.unpack('<4sLQL', locator)
                if locator_sig != b'PK\x06\x07' or zip64_offset + 56 > file_size:
                    raise zipfile.BadZipFile("Некорректный ZIP64: неверный локатор")
                archive_file.seek(zip64_offset)
                zip64_record = archive_file.read(56)
                if len(zip64_record) < 56 or zip64_record[:4] != b'PK\x06\x06':
                    raise zipfile.BadZipFile("Некорректный ZIP64: не найдена запись EOCD")
                entries_total = struct.unpack_from('<Q', zip64_record, 32)[0]
                cd_size = struct.unpack_from('<Q', zip64_record, 40)[0]

        if entries_total > ARCHIVE_MAX_ENTRIES:
            raise ValueError(
                f"ZIP содержит {entries_total:,} записей; безопасный лимит — "
                f"{ARCHIVE_MAX_ENTRIES:,}."
            )
        if cd_size > ARCHIVE_MAX_CENTRAL_DIRECTORY_BYTES:
            raise ValueError(
                "Центральный каталог ZIP больше безопасного лимита "
                f"{ARCHIVE_MAX_CENTRAL_DIRECTORY_BYTES // (1024 * 1024)} МБ."
            )
        return entries_total

    def _analyze_zip(self, path: str):
        """Анализирует ZIP архив, выводя ограниченное число строк."""
        import zipfile

        self.archive_tree.delete(*self.archive_tree.get_children())
        expected_entries = self._check_zip_listing_limits(path)
        with zipfile.ZipFile(path, 'r') as zf:
            infos = zf.infolist()
        notice = None
        if len(infos) > ARCHIVE_MAX_ENTRIES or expected_entries > ARCHIVE_MAX_ENTRIES:
            notice = f"Показаны только первые {ARCHIVE_MAX_ENTRIES} записей ZIP."
        total_uncompressed = 0
        for info in infos[:ARCHIVE_MAX_ENTRIES]:
            total_uncompressed += max(info.file_size, 0)
            if total_uncompressed > ARCHIVE_MAX_UNCOMPRESSED_BYTES:
                notice = (
                    "Список ZIP остановлен: суммарный распакованный размер "
                    "превышает безопасный лимит."
                )
                break
            size = info.file_size
            compressed = info.compress_size
            ratio = (1 - compressed / size) * 100 if size > 0 else 0

            date = f"{info.date_time[0]}-{info.date_time[1]}-{info.date_time[2]} {info.date_time[3]}:{info.date_time[4]}"

            self.archive_tree.insert("", tk.END, values=(
                info.filename,
                f"{size:,} B",
                f"{ratio:.1f}%" if ratio > 0 else "0%",
                date
            ))
        return notice

    def _analyze_tar(self, path: str):
        """Анализирует TAR-архив потоково, не распаковывая его целиком."""
        import tarfile

        self.archive_tree.delete(*self.archive_tree.get_children())
        ext = os.path.splitext(path)[1].lower()
        if ext in ['.gz', '.bz2']:
            try:
                is_tar = tarfile.is_tarfile(path)
            except (tarfile.TarError, OSError, EOFError):
                is_tar = False
            if not is_tar:
                raise ValueError(
                    "Файл является одиночным сжатым файлом, а не TAR-архивом; "
                    "список его содержимого не поддерживается."
                )

        rows = []
        notice = None
        count = 0
        total_uncompressed = 0
        try:
            with tarfile.open(path, 'r:*') as tf:
                for member in tf:
                    if count >= ARCHIVE_MAX_ENTRIES:
                        notice = f"Показаны только первые {ARCHIVE_MAX_ENTRIES} записей TAR."
                        break
                    if total_uncompressed + max(member.size, 0) > ARCHIVE_MAX_UNCOMPRESSED_BYTES:
                        notice = (
                            "Список TAR остановлен: суммарный распакованный размер "
                            "превышает безопасный лимит."
                        )
                        break
                    size = member.size
                    total_uncompressed += max(size, 0)
                    date = time.strftime('%Y-%m-%d %H:%M', time.localtime(member.mtime))
                    rows.append((member.name, f"{size:,} B", "-", date))
                    count += 1
        except (tarfile.TarError, EOFError) as e:
            raise ValueError(f"Файл не является корректным TAR-архивом: {e}") from e

        for row in rows:
            self.archive_tree.insert("", tk.END, values=row)
        return notice

    def copy_archive_list(self):
        """Копирует список файлов"""
        text = ""
        for item in self.archive_tree.get_children():
            values = self.archive_tree.item(item, 'values')
            text += f"{values[0]}\t{values[1]}\t{values[2]}\t{values[3]}\n"

        if text:
            self.parent.clipboard_clear()
            self.parent.clipboard_append(text)
            getattr(self.app, 'show_toast', lambda x: None)("✅ Список скопирован")

    def save_archive_list(self):
        """Сохраняет список файлов"""
        text = ""
        for item in self.archive_tree.get_children():
            values = self.archive_tree.item(item, 'values')
            text += f"{values[0]}\t{values[1]}\t{values[2]}\t{values[3]}\n"

        if not text:
            messagebox.showwarning("⚠️ Внимание", "Нет данных для сохранения")
            return

        path = filedialog.asksaveasfilename(
            title="Сохранить список",
            defaultextension=".txt",
            filetypes=[("Текст", "*.txt"), ("Все файлы", "*.*")],
            initialdir=getattr(self.app, 'last_save_dir', os.path.expanduser("~"))
        )

        if path:
            with open(path, 'w', encoding='utf-8') as f:
                f.write(text)
            setattr(self.app, 'last_save_dir', os.path.dirname(path))
            getattr(self.app, 'show_toast', lambda x: None)(f"✅ Сохранено в {os.path.basename(path)}")

    # =========================================================================
    # 12. КОНВЕРТЕР ВРЕМЕНИ UNIX
    # =========================================================================
    def create_time_tool(self):
        """Создаёт конвертер времени Unix"""
        # Текущее время
        current_frame = ttk.LabelFrame(self.time_frame, text="⏱️ Текущее время", padding=10)
        current_frame.pack(fill=tk.X, padx=10, pady=10)

        self.time_current_label = ttk.Label(current_frame, text="", font=("Consolas", 14))
        self.time_current_label.pack(fill=tk.X, pady=5)

        ttk.Button(current_frame, text="🔄 Обновить", command=self.update_current_time).pack(pady=5)

        # Конвертация
        convert_frame = ttk.LabelFrame(self.time_frame, text="🔄 Конвертация", padding=10)
        convert_frame.pack(fill=tk.X, padx=10, pady=10)

        # Unix timestamp -> DateTime
        ttk.Label(convert_frame, text="Unix Timestamp:").pack(anchor=tk.W, pady=(0, 5))
        self.time_unix_input = tk.StringVar()
        unix_entry = ttk.Entry(convert_frame, textvariable=self.time_unix_input, width=30)
        unix_entry.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(convert_frame, text="→ Преобразовать в DateTime",
                   command=self.unix_to_datetime).pack(fill=tk.X, pady=(0, 10))

        self.time_datetime_result = ttk.Label(convert_frame, text="", font=("Consolas", 11))
        self.time_datetime_result.pack(anchor=tk.W, pady=(0, 10))

        ttk.Separator(convert_frame, orient=tk.HORIZONTAL).pack(fill=tk.X, pady=10)

        # DateTime -> Unix timestamp
        ttk.Label(convert_frame, text="DateTime (YYYY-MM-DD HH:MM:SS):").pack(anchor=tk.W, pady=(0, 5))
        self.time_datetime_input = tk.StringVar()
        datetime_entry = ttk.Entry(convert_frame, textvariable=self.time_datetime_input, width=30)
        datetime_entry.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(convert_frame, text="→ Преобразовать в Unix",
                   command=self.datetime_to_unix).pack(fill=tk.X, pady=(0, 10))

        self.time_unix_result = ttk.Label(convert_frame, text="", font=("Consolas", 11))
        self.time_unix_result.pack(anchor=tk.W)

        # Часовой пояс
        tz_frame = ttk.Frame(self.time_frame)
        tz_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(tz_frame, text="Часовой пояс:").pack(side=tk.LEFT, padx=(0, 5))
        self.time_timezone = tk.StringVar(value="UTC")

        timezones = ["UTC", "Europe/Moscow", "Europe/London", "America/New_York", "Asia/Tokyo"]
        ttk.Combobox(tz_frame, textvariable=self.time_timezone, values=timezones,
                     width=20).pack(side=tk.LEFT)

    def update_current_time(self):
        """Обновляет текущее время"""
        now = datetime.now()
        unix_time = int(now.timestamp())
        self.time_current_label.config(
            text=f"DateTime: {now.strftime('%Y-%m-%d %H:%M:%S')}\nUnix Timestamp: {unix_time}"
        )

    def unix_to_datetime(self):
        """Конвертирует Unix timestamp в DateTime"""
        try:
            unix_ts = int(self.time_unix_input.get().strip())
            dt = datetime.fromtimestamp(unix_ts)
            self.time_datetime_result.config(
                text=f"Result: {dt.strftime('%Y-%m-%d %H:%M:%S')} ({dt.strftime('%A, %B %d, %Y')})"
            )
        except ValueError:
            messagebox.showerror("❌ Ошибка", "Неверный формат Unix timestamp")

    def datetime_to_unix(self):
        """Конвертирует DateTime в Unix timestamp"""
        try:
            dt_str = self.time_datetime_input.get().strip()
            dt = datetime.strptime(dt_str, '%Y-%m-%d %H:%M:%S')
            unix_ts = int(dt.timestamp())
            self.time_unix_result.config(text=f"Result: {unix_ts}")
        except ValueError:
            messagebox.showerror("❌ Ошибка", "Неверный формат DateTime. Используйте: YYYY-MM-DD HH:MM:SS")

    # =========================================================================
    # 13. IP/DOMAIN ИНСТРУМЕНТЫ
    # =========================================================================
    def create_ip_tool(self):
        """Создаёт IP/Domain инструменты"""
        # Валидация IP
        validate_frame = ttk.LabelFrame(self.ip_frame, text="🔍 Валидация IP адреса", padding=10)
        validate_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(validate_frame, text="IP адрес:").pack(anchor=tk.W, pady=(0, 5))
        self.ip_input = tk.StringVar()
        ip_entry = ttk.Entry(validate_frame, textvariable=self.ip_input, width=40)
        ip_entry.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(validate_frame, text="🔍 Проверить",
                   command=self.validate_ip).pack(pady=(0, 10))

        self.ip_result_label = ttk.Label(validate_frame, text="", font=("Segoe UI", 10))
        self.ip_result_label.pack(anchor=tk.W, fill=tk.X)

        # Конвертация форматов
        convert_frame = ttk.LabelFrame(self.ip_frame, text="🔄 Конвертация форматов", padding=10)
        convert_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(convert_frame, text="IPv4:").pack(anchor=tk.W, pady=(0, 5))
        self.ip_v4_input = tk.StringVar()
        v4_entry = ttk.Entry(convert_frame, textvariable=self.ip_v4_input, width=40)
        v4_entry.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(convert_frame, text="→ Конвертировать",
                   command=self.convert_ip_formats).pack(pady=(0, 10))

        self.ip_converted_label = ttk.Label(convert_frame, text="", font=("Consolas", 10))
        self.ip_converted_label.pack(anchor=tk.W, fill=tk.X)

        # Domain tools
        domain_frame = ttk.LabelFrame(self.ip_frame, text="🌐 Domain инструменты", padding=10)
        domain_frame.pack(fill=tk.X, padx=10, pady=10)

        ttk.Label(domain_frame, text="Domain:").pack(anchor=tk.W, pady=(0, 5))
        self.domain_input = tk.StringVar()
        domain_entry = ttk.Entry(domain_frame, textvariable=self.domain_input, width=40)
        domain_entry.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(domain_frame, text="🔍 Проверить валидность",
                   command=self.validate_domain).pack(pady=(0, 10))

        self.domain_result_label = ttk.Label(domain_frame, text="", font=("Segoe UI", 10))
        self.domain_result_label.pack(anchor=tk.W, fill=tk.X)

    def validate_ip(self):
        """Валидирует IP адрес"""
        ip = self.ip_input.get().strip()
        import ipaddress

        try:
            address = ipaddress.ip_address(ip)  # строгая проверка синтаксиса и диапазонов
        except ValueError:
            self.ip_result_label.config(text="❌ Невалидный IP адрес")
            return

        version = f"IPv{address.version}"
        result = f"✅ Валидный {version} адрес\n"
        if address.version == 4:
            first_octet = int(address) >> 24
            klass = ('A (Unicast)' if first_octet < 128 else
                     'B (Unicast)' if first_octet < 192 else
                     'C (Unicast)' if first_octet < 224 else
                     'D (Multicast)' if first_octet < 240 else 'E (Reserved)')
            result += f"Класс: {klass}\n"

        # is_private у ipaddress охватывает и документационные/специальные сети,
        # поэтому для RFC1918 проверяем диапазоны отдельно.
        rfc1918 = (address.version == 4 and any(
            address in ipaddress.ip_network(net)
            for net in ('10.0.0.0/8', '172.16.0.0/12', '192.168.0.0/16')
        ))
        if address.is_unspecified:
            kind = 'Не указан (unspecified)'
        elif address.is_loopback:
            kind = 'Loopback (локальная петля)'
        elif address.is_link_local:
            kind = 'Link-local (канальный уровень)'
        elif address.is_multicast:
            kind = 'Multicast'
        elif rfc1918:
            kind = 'Приватный (RFC 1918)'
        elif address.is_private:
            kind = 'Специального назначения (не маршрутизируется в Интернете)'
        elif address.is_reserved:
            kind = 'Зарезервированный'
        elif address.is_global:
            kind = 'Публичный'
        else:
            kind = 'Не публичный / специального назначения'
        result += f"Тип: {kind}"
        self.ip_result_label.config(text=result)

    def convert_ip_formats(self):
        """Конвертирует IP между форматами"""
        ip = self.ip_v4_input.get().strip()

        try:
            import ipaddress
            address = ipaddress.IPv4Address(ip)
            octets = str(address).split('.')
            decimal = int(address)
            hex_ip = '.'.join(f'{int(o):02X}' for o in octets)
            binary_ip = '.'.join(f'{int(o):08b}' for o in octets)
            result = (f"Decimal: {decimal}\n"
                      f"Hex: {hex_ip}\n"
                      f"Binary: {binary_ip}")
            self.ip_converted_label.config(text=result)
        except ValueError as e:
            self.ip_converted_label.config(text=f"❌ Ошибка: неверный IPv4 адрес ({e})")

    def validate_domain(self):
        """Валидирует domain имя"""
        domain = self.domain_input.get().strip()
        try:
            if not domain or len(domain) > 254 or any(ch.isspace() for ch in domain):
                raise ValueError("пустое имя, пробелы или превышена длина")
            candidate = domain[:-1] if domain.endswith('.') else domain
            labels = candidate.split('.')
            if len(labels) < 2:
                raise ValueError("нужны минимум два уровня (пример: example.com)")
            ascii_labels = []
            for label in labels:
                if not label:
                    raise ValueError("пустая метка домена")
                encoded = label.encode('idna').decode('ascii')
                if not 1 <= len(encoded) <= 63:
                    raise ValueError("метка длиннее 63 символов")
                if encoded.startswith('-') or encoded.endswith('-'):
                    raise ValueError("метка не может начинаться или заканчиваться дефисом")
                if any(not (ch.isalnum() or ch == '-') for ch in encoded):
                    raise ValueError("недопустимый символ в метке")
                ascii_labels.append(encoded)
            ascii_domain = '.'.join(ascii_labels)
            if len(ascii_domain) > 253:
                raise ValueError("ASCII-форма длиннее 253 символов")
            result = f"✅ Валидный domain: {domain}\n"
            result += f"Длина: {len(domain)} символов\n"
            result += f"Уровней: {len(labels)}\n"
            result += f"TLD: {labels[-1]}"
            if ascii_domain != candidate.lower():
                result += f"\nPunycode: {ascii_domain}"
        except (ValueError, UnicodeError) as e:
            result = f"❌ Невалидный domain: {e}"

        self.domain_result_label.config(text=result)

    # =========================================================================
    # 14. ПАНЕЛЬ ИСТОРИИ
    # =========================================================================
    def create_history_panel(self):
        """Создаёт панель истории операций"""
        history_frame = ttk.LabelFrame(self.history_frame, text="📚 История операций", padding=10)
        history_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        # Фильтр
        filter_frame = ttk.Frame(history_frame)
        filter_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(filter_frame, text="🔍 Фильтр:").pack(side=tk.LEFT, padx=(0, 5))
        self.history_filter = tk.StringVar()
        filter_entry = ttk.Entry(filter_frame, textvariable=self.history_filter, width=30)
        filter_entry.pack(side=tk.LEFT, padx=(0, 10))

        ttk.Button(filter_frame, text="Применить", command=self.filter_history).pack(side=tk.LEFT, padx=5)
        ttk.Button(filter_frame, text="🗑️ Очистить историю", command=self.clear_history_panel).pack(side=tk.RIGHT)

        # Таблица истории
        columns = ("Время", "Операция", "Статус", "Детали")
        self.history_tree = ttk.Treeview(history_frame, columns=columns, show="headings", height=10)

        for col in columns:
            self.history_tree.heading(col, text=col)

        self.history_tree.column("Время", width=150, anchor=tk.W)
        self.history_tree.column("Операция", width=150, anchor=tk.W)
        self.history_tree.column("Статус", width=100, anchor=tk.CENTER)
        self.history_tree.column("Детали", width=300, anchor=tk.W)

        scroll_y = ttk.Scrollbar(history_frame, orient="vertical", command=self.history_tree.yview)
        self.history_tree.configure(yscrollcommand=scroll_y.set)

        self.history_tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        scroll_y.pack(side=tk.RIGHT, fill=tk.Y)

        # Загрузка истории
        self.load_history_panel()

    def load_history_panel(self):
        """Загружает историю из log_manager"""
        self.history_tree.delete(*self.history_tree.get_children())

        if hasattr(self, 'log_manager') and self.log_manager:
            entries = self.log_manager.get_entries(100)

            for entry in reversed(entries):
                status_icon = "✅" if entry.get('status') == 'success' else "❌"

                self.history_tree.insert("", tk.END, values=(
                    entry.get('formatted_time', ''),
                    entry.get('operation_type', ''),
                    f"{status_icon} {entry.get('status', '')}",
                    str(entry.get('details', {}))[:100]
                ))

    def filter_history(self):
        """Фильтрует историю"""
        filter_text = self.history_filter.get().lower()

        for item in self.history_tree.get_children():
            values = self.history_tree.item(item, 'values')
            text = ' '.join(str(v).lower() for v in values)

            if filter_text in text:
                self.history_tree.reattach(item, '', 'end')
            else:
                self.history_tree.detach(item)

    def clear_history_panel(self):
        """Очищает историю"""
        if messagebox.askyesno("⚠️ Подтверждение", "Очистить всю историю операций?"):
            if hasattr(self, 'log_manager') and self.log_manager:
                # Очищаем лог
                if hasattr(self.log_manager, 'log'):
                    self.log_manager.log.clear()

                self.history_tree.delete(*self.history_tree.get_children())
                getattr(self.app, 'show_toast', lambda x: None)("✅ История очищена")

    @property
    def root(self):
        return self.app.root


# ───────────────────────────────────────────────
# 📍 ФУНКЦИЯ АВТОМАТИЧЕСКОГО ОПРЕДЕЛЕНИЯ ЛОКАЦИИ
# ───────────────────────────────────────────────


def get_system_location():
    """
    Определяет местоположение пользователя на основе системных настроек.
    Работает полностью офлайн. Не требует интернета.
    Возвращает строку с названием города/региона.
    """
    try:
        # 1. Попытка определить город по часовому поясу (наиболее точно для РФ)
        tz_name = time.tzname[0] if time.tzname else ""
        timezone_offset = -time.timezone // 3600  # Смещение в часах

        # Словарь соответствия часовых поясов и городов (основные для РФ)
        # Время Moscow = UTC+3
        tz_to_city = {
            'MSK': 'Москва', 'FET': 'Москва', 'EET': 'Калининград',
            'SAMT': 'Самара', 'YEKT': 'Екатеринбург', 'OMST': 'Омск',
            'KRAT': 'Красноярск', 'IRKT': 'Иркутск', 'YAKT': 'Якутск',
            'VLAT': 'Владивосток', 'MAGT': 'Магадан', 'PETT': 'Петропавловск-Камчатский',
            'UTC+3': 'Москва', 'UTC+4': 'Самара', 'UTC+5': 'Екатеринбург',
            'UTC+6': 'Омск', 'UTC+7': 'Красноярск', 'UTC+8': 'Иркутск',
            'UTC+9': 'Якутск', 'UTC+10': 'Владивосток', 'UTC+11': 'Магадан',
            'UTC+12': 'Петропавловск-Камчатский'
        }

        # Проверка по имени.timezone
        for key, city in tz_to_city.items():
            if key in tz_name:
                return city

        # 2. Попытка определить по локали (язык/регион)
        try:
            loc = locale.getdefaultlocale()[0]
            if loc:
                lang, country = loc.split('_') if '_' in loc else (loc, '')
                country_map = {
                    'RU': 'Россия', 'BY': 'Беларусь', 'KZ': 'Казахстан',
                    'UA': 'Украина', 'US': 'USA', 'DE': 'Germany',
                    'FR': 'France', 'ES': 'Spain', 'IT': 'Italy'
                }
                if country in country_map:
                    # Если город не найден по TZ, возвращаем страну
                    return f"{country_map[country]} (по настройкам системы)"
        except:
            pass

        # 3. Резервный вариант по платформе
        try:
            # Иногда hostname содержит подсказки, но это редко
            node = platform.node()
            if node and len(node) > 3:
                # Не используем hostname напрямую из соображений приватности,
                # но можем отметить, что система определена
                pass
        except:
            pass

        # 4. Если ничего не найдено
        return "Не указано (авто)"

    except Exception as e:
        # В случае любой ошибки возвращаем нейтральное значение, чтобы не ломать приложение
        return "Не указано (ошибка определения)"


# ───────────────────────────────────────────────
# 🌐 ГИБРИДНАЯ СИСТЕМА ОПРЕДЕЛЕНИЯ ЛОКАЦИИ
# (ОНЛАЙН + ОФЛАЙН)
# ───────────────────────────────────────────────
# ───────────────────────────────────────────────
# 🔍 ПРОВЕРКА ПОДКЛЮЧЕНИЯ К ИНТЕРНЕТУ
# ───────────────────────────────────────────────
def check_internet_connection(timeout: int = 3) -> bool:
    """
    Проверяет наличие подключения к интернету.
    Использует несколько DNS-серверов для надёжности.
    Работает без внешних зависимостей.
    """
    dns_servers = [
        ("8.8.8.8", 53),  # Google DNS
        ("1.1.1.1", 53),  # Cloudflare DNS
        ("77.88.8.8", 53),  # Yandex DNS
    ]

    for host, port in dns_servers:
        try:
            with socket.create_connection((host, port), timeout=timeout):
                return True
        except OSError:
            continue

    return False


# ───────────────────────────────────────────────
# 🌍 ОНЛАЙН-ОПРЕДЕЛЕНИЕ ГОРОДА (IP-ГЕОЛОКАЦИЯ)
# ───────────────────────────────────────────────
def get_location_online(timeout: int = 5) -> Optional[Tuple[str, str]]:
    """
    Определяет город и страну через IP-геолокацию.
    Использует бесплатные API без ключей.
    Возвращает кортеж (город, страна) или None при ошибке.

    Проверенные источники (2026):
    - ipapi.co (HTTPS, без ключа, 1000 запросов/день)
    - ip-api.com (HTTP, без ключа, 45 запросов/минуту)
    - ipwhois.app (HTTPS, без ключа, лимиты)
    """
    apis = [
        {
            "url": "https://ipapi.co/json/",
            "city_key": "city",
            "country_key": "country_name",
            "protocol": "https"
        },
        {
            "url": "https://ipwhois.app/json/",
            "city_key": "city",
            "country_key": "country",
            "protocol": "https"
        }
    ]

    for api in apis:
        try:
            request = urllib.request.Request(
                api["url"],
                headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"}
            )
            with urllib.request.urlopen(request, timeout=timeout) as response:
                raw = response.read(65537)
                if len(raw) > 65536:
                    raise ValueError("Ответ сервиса геолокации слишком велик")
                data = json.loads(raw.decode("utf-8"))

                city = data.get(api["city_key"], "")
                country = data.get(api["country_key"], "")

                if city and country:
                    # Нормализация названий
                    city = city.strip().title()
                    country = country.strip()
                    return (city, country)

        except (OSError, ValueError, TypeError, UnicodeError, json.JSONDecodeError):
            # Пробуем следующий API
            continue

    return None


# ───────────────────────────────────────────────
# 🕐 ОФЛАЙН-ОПРЕДЕЛЕНИЕ ГОРОДА (ЧАСОВОЙ ПОЯС + ЛОКАЛЬ)
# ───────────────────────────────────────────────
def get_location_offline() -> Tuple[str, str]:
    """
    Определяет город и страну на основе системных настроек.
    Работает полностью без интернета.
    Возвращает кортеж (город, страна).
    """
    city = "Не определено"
    country = "Не определено"

    # ───────────────────────────────────────────
    # 1. Определение по часовому поясу (наиболее точно для РФ)
    # ───────────────────────────────────────────
    try:
        tz_name = time.tzname[0] if time.tzname else ""
        timezone_offset = -time.timezone // 3600  # Смещение UTC

        # Расширенная база городов по часовым поясам (РФ + СНГ)
        tz_to_location = {
            # UTC+2
            'EET': ('Калининград', 'Россия'),
            'FET': ('Калининград', 'Россия'),
            # UTC+3
            'MSK': ('Москва', 'Россия'),
            'MSD': ('Москва', 'Россия'),
            'UTC+3': ('Москва', 'Россия'),
            # UTC+4
            'SAMT': ('Самара', 'Россия'),
            'UTC+4': ('Самара', 'Россия'),
            # UTC+5
            'YEKT': ('Екатеринбург', 'Россия'),
            'UTC+5': ('Екатеринбург', 'Россия'),
            # UTC+6
            'OMST': ('Омск', 'Россия'),
            'UTC+6': ('Омск', 'Россия'),
            # UTC+7
            'KRAT': ('Красноярск', 'Россия'),
            'UTC+7': ('Красноярск', 'Россия'),
            # UTC+8
            'IRKT': ('Иркутск', 'Россия'),
            'UTC+8': ('Иркутск', 'Россия'),
            # UTC+9
            'YAKT': ('Якутск', 'Россия'),
            'UTC+9': ('Якутск', 'Россия'),
            # UTC+10
            'VLAT': ('Владивосток', 'Россия'),
            'UTC+10': ('Владивосток', 'Россия'),
            # UTC+11
            'MAGT': ('Магадан', 'Россия'),
            'UTC+11': ('Магадан', 'Россия'),
            # UTC+12
            'PETT': ('Петропавловск-Камчатский', 'Россия'),
            'UTC+12': ('Петропавловск-Камчатский', 'Россия'),
            # СНГ
            'ALMT': ('Алматы', 'Казахстан'),
            'QYZT': ('Астана', 'Казахстан'),
        }

        for key, location in tz_to_location.items():
            if key in tz_name:
                city, country = location
                break

    except Exception:
        pass

    # ───────────────────────────────────────────
    # 2. Уточнение страны по локали
    # ───────────────────────────────────────────
    try:
        loc = locale.getdefaultlocale()[0]
        if loc:
            parts = loc.split('_')
            if len(parts) == 2:
                lang_code, country_code = parts

                country_map = {
                    'RU': 'Россия', 'BY': 'Беларусь', 'KZ': 'Казахстан',
                    'UA': 'Украина', 'UZ': 'Узбекистан', 'AZ': 'Азербайджан',
                    'GE': 'Грузия', 'AM': 'Армения', 'MD': 'Молдова',
                    'US': 'США', 'DE': 'Германия', 'FR': 'Франция',
                    'ES': 'Испания', 'IT': 'Италия', 'GB': 'Великобритания',
                    'CN': 'Китай', 'JP': 'Япония', 'BR': 'Бразилия'
                }

                if country_code in country_map:
                    country = country_map[country_code]

    except Exception:
        pass

    # ───────────────────────────────────────────
    # 3. Резервное определение по платформе
    # ───────────────────────────────────────────
    if country == "Не определено":
        try:
            platform_system = platform.system()
            platform_release = platform.release()

            if platform_system == "Windows":
                country = "Россия (предположительно)"
            elif platform_system == "Darwin":
                country = "Не определено (macOS)"
            elif platform_system == "Linux":
                country = "Не определено (Linux)"

        except Exception:
            country = "Не определено"

    return (city, country)


# ───────────────────────────────────────────────
# 🎯 ГИБРИДНОЕ ОПРЕДЕЛЕНИЕ (ОНЛАЙН + ОФЛАЙН)
# ───────────────────────────────────────────────
def get_system_location_hybrid(allow_online: bool = False) -> Tuple[str, str, str]:
    """
    Определяет локацию без неявных сетевых запросов.

    По умолчанию используется только локальная эвристика (часовой пояс и
    локаль). Онлайн-геолокация передаёт IP-адрес пользователя сторонним
    сервисам, поэтому она выполняется только при явном allow_online=True.
    Этот параметр не следует включать без отдельного согласия пользователя.

    Возвращает кортеж: (город, страна, метод_определения)
    """
    # Кэширование результата (чтобы не запрашивать каждый раз)
    if hasattr(get_system_location_hybrid, '_cached_result'):
        cache_time, cached = get_system_location_hybrid._cached_result
        if time.time() - cache_time < 3600:  # Кэш на 1 час
            return cached

    # Конфиденциальность: при запуске приложения не обращаемся к сети и не
    # раскрываем IP сторонним сервисам геолокации.
    has_internet = allow_online and check_internet_connection(timeout=3)

    # ───────────────────────────────────────────
    # ШАГ 2: Определение локации
    # ───────────────────────────────────────────
    if has_internet:
        # Попытка онлайн-определения
        online_result = get_location_online(timeout=5)

        if online_result:
            city, country = online_result
            method = "🌐 IP-геолокация (онлайн)"
            result = (city, country, method)
        else:
            # Онлайн не сработал, fallback на офлайн
            city, country = get_location_offline()
            method = "🖥️ Системные настройки (офлайн-резерв)"
            result = (city, country, method)
    else:
        # Нет интернета - только офлайн
        city, country = get_location_offline()
        method = "🖥️ Системные настройки (офлайн)"
        result = (city, country, method)

    # ───────────────────────────────────────────
    # ШАГ 3: Кэширование результата
    # ───────────────────────────────────────────
    get_system_location_hybrid._cached_result = (time.time(), result)

    return result


# ───────────────────────────────────────────────
# 📜 ОБНОВЛЁННЫЙ КЛАСС ЛИЦЕНЗИОННОГО СОГЛАШЕНИЯ
# ───────────────────────────────────────────────
LICENSE_FILE = "license_accepted.txt"


class LicenseAgreementDialog:
    """
    Диалог лицензионного соглашения для некоммерческой версии ØccultoNG Pro
    Поле местоположения заполняется автоматически (гибридный метод).
    """
    LICENSE_TEXT = """
ЛИЦЕНЗИОННОЕ СОГЛАШЕНИЕ
о предоставлении права использования программы для ЭВМ
«ØccultoNG Pro» (некоммерческая версия)
г. _____________                                                            «___» _________ 20___ г.
1. ОБЩИЕ ПОЛОЖЕНИЯ
1.1. Настоящее Лицензионное соглашение (далее - «Соглашение») регулирует отношения
между правообладателем программы для ЭВМ «ØccultoNG Pro» (далее - «Программа»)
и пользователем (далее - «Лицензиат») относительно использования Программы.
1.2. Программа распространяется на условиях некоммерческой лицензии.
Использование Программы в коммерческих целях запрещено без приобретения
соответствующей коммерческой лицензии.
1.3. Акцептом настоящего Соглашения является установка, запуск или иное использование
Программы Лицензиатом.
2. ПРЕДМЕТ СОГЛАШЕНИЯ
2.1. Правообладатель предоставляет Лицензиату простое (неисключительное),
непередаваемое право использования Программы на территории всех стран мира.
2.2. Разрешённые способы использования:
• Воспроизведение Программы путём загрузки в память ЭВМ;
• Запись в память ЭВМ (в том числе в ПЗУ);
• Запуск и функционирование Программы для личных, образовательных,
исследовательских и иных некоммерческих целей;
• Модификация исходного кода для собственных нужд (при условии соблюдения
лицензии MIT для используемых компонентов).
2.3. Запрещается:
• Использование Программы в коммерческой деятельности, включая оказание
платных услуг на основе функционала Программы;
• Распространение модифицированных версий Программы под тем же названием
без явного указания на изменения;
• Удаление или изменение уведомлений об авторских правах;
• Обратная разработка (декомпиляция, дизассемблирование) с целью
создания конкурирующих продуктов.
3. ИНТЕЛЛЕКТУАЛЬНАЯ СОБСТВЕННОСТЬ
3.1. Все права на Программу, включая исходный код, документацию и сопутствующие
материалы, принадлежат правообладателю и охраняются законодательством об
интеллектуальной собственности.
3.2. Лицензиат не приобретает прав собственности на Программу, а получает
ограниченные права использования в соответствии с настоящим Соглашением.
4. ОТВЕТСТВЕННОСТЬ И ГАРАНТИИ
4.1. Программа предоставляется «как есть» (AS IS). Правообладатель не несёт
ответственности за любые прямые или косвенные убытки, возникшие в результате
использования или невозможности использования Программы.
4.2. Правообладатель не гарантирует, что Программа будет соответствовать
ожиданиям Лицензиата, работать без ошибок или быть совместимой со всем
оборудованием и программным обеспечением.
4.3. Лицензиат самостоятельно несёт ответственность за результаты использования
Программы, включая целостность и сохранность своих данных.
5. СРОК ДЕЙСТВИЯ И ПРЕКРАЩЕНИЕ
5.1. Соглашение вступает в силу с момента акцепта и действует бессрочно.
5.2. Соглашение может быть прекращено:
• По инициативе Лицензиата - путём удаления Программы с устройств;
• По инициативе Правообладателя - в случае нарушения Лицензиатом условий
настоящего Соглашения.
5.3. При прекращении Соглашения Лицензиат обязан прекратить использование
Программы и удалить все её копии.
6. ЗАКЛЮЧИТЕЛЬНЫЕ ПОЛОЖЕНИЯ
6.1. Настоящее Соглашение регулируется законодательством Российской Федерации.
6.2. Все споры и разногласия разрешаются путём переговоров, а при недостижении
согласия - в судебном порядке по месту нахождения Правообладателя.
6.3. Правообладатель оставляет за собой право вносить изменения в настоящее
Соглашение. Новая версия вступает в силу с момента её публикации.
7. КОНТАКТНАЯ ИНФОРМАЦИЯ
По вопросам приобретения коммерческой лицензии, технической поддержки и
внесения предложений обращайтесь:
📧 Email: tudubambam@ya.ru
🌐 Сайт: www.occulto.pro
─────────────────────────────────────────────────────────────────────────
НАЖИМАЯ КНОПКУ «ПРИНЯТЬ», ВЫ ПОДТВЕРЖДАЕТЕ, ЧТО:
• Ознакомились с условиями настоящего Соглашения;
• Полностью понимаете и принимаете все его условия;
• Имеете полномочия на заключение данного Соглашения;
• Согласны использовать Программу исключительно в некоммерческих целях.
─────────────────────────────────────────────────────────────────────────
"""

    def __init__(self, root, theme_colors):
        self.root = root
        self.colors = theme_colors
        self.accepted = False

        # Создаем модальное окно
        self.dialog = tk.Toplevel(root)
        self.dialog.title("📜 Лицензионное соглашение - ØccultoNG Pro")
        self.dialog.geometry("700x680")
        self.dialog.minsize(600, 550)
        self.dialog.resizable(True, True)
        self.dialog.configure(bg=self.colors["bg"])

        # Центрирование окна
        self.center_window()

        # Запрет закрытия через крестик без выбора
        self.dialog.protocol("WM_DELETE_WINDOW", self.on_decline)

        # Создание интерфейса
        self.setup_ui()

        # Модальность
        self.dialog.transient(root)
        self.dialog.grab_set()
        self.dialog.focus_set()

        # Ожидание закрытия окна
        root.wait_window(self.dialog)

    def center_window(self):
        """Центрирует окно на экране"""
        self.dialog.update_idletasks()
        width = 700
        height = 680
        x = (self.dialog.winfo_screenwidth() // 2) - (width // 2)
        y = (self.dialog.winfo_screenheight() // 2) - (height // 2)
        self.dialog.geometry(f"{width}x{height}+{x}+{y}")

    def setup_ui(self):
        """Создает пользовательский интерфейс диалога"""
        # Основной контейнер
        main_frame = ttk.Frame(self.dialog, style="Card.TFrame")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Заголовок
        header_frame = ttk.Frame(main_frame, style="Card.TFrame")
        header_frame.pack(fill=tk.X, pady=(0, 15))
        ttk.Label(
            header_frame,
            text="📜 ЛИЦЕНЗИОННОЕ СОГЛАШЕНИЕ",
            font=("Segoe UI", 16, "bold"),
            foreground=self.colors["accent"],
            style="Title.TLabel"
        ).pack(anchor="w")
        ttk.Label(
            header_frame,
            text="ØccultoNG Pro • Некоммерческая версия",
            style="Secondary.TLabel"
        ).pack(anchor="w", pady=(5, 0))

        # Текст соглашения с прокруткой
        text_container = ttk.LabelFrame(main_frame, text="Текст соглашения", padding=10, style="Card.TLabelframe")
        text_container.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        text_canvas = tk.Canvas(text_container, bg=self.colors["card"], highlightthickness=0)
        text_scrollbar = ttk.Scrollbar(text_container, orient="vertical", command=text_canvas.yview)
        text_scrollable = ttk.Frame(text_canvas, style="Card.TFrame")

        text_scrollable.bind("<Configure>", lambda e: text_canvas.configure(scrollregion=text_canvas.bbox("all")))
        text_canvas.create_window((0, 0), window=text_scrollable, anchor="nw")
        text_canvas.configure(yscrollcommand=text_scrollbar.set)

        text_canvas.pack(side="left", fill="both", expand=True)
        text_scrollbar.pack(side="right", fill="y")

        # Текст лицензии
        license_label = ttk.Label(
            text_scrollable,
            text=self.LICENSE_TEXT,
            font=("Consolas", 9),
            foreground=self.colors["text"],
            background=self.colors["card"],
            justify=tk.LEFT,
            wraplength=620
        )
        license_label.pack(padx=10, pady=10, anchor="w")

        # ───────────────────────────────────────
        # ПОЛЕ ДЛЯ ГОРОДА И ДАТА (АВТОМАТИЧЕСКОЕ ЗАПОЛНЕНИЕ)
        # ───────────────────────────────────────
        location_frame = ttk.Frame(main_frame, style="Card.TFrame")
        location_frame.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(location_frame, text="📍 Местоположение:", style="TLabel").pack(side=tk.LEFT, padx=(0, 5))

        # Получаем локацию гибридным методом
        city, country, method = get_system_location_hybrid()
        location_text = f"{city}, {country}"
        self.city_var = tk.StringVar(value=location_text)

        city_entry = ttk.Entry(
            location_frame,
            textvariable=self.city_var,
            width=35,
            style="TEntry",
            # Локальная оценка места приблизительна — пользователь должен
            # иметь возможность исправить её перед принятием соглашения.
            state="normal"
        )
        city_entry.pack(side=tk.LEFT, padx=(0, 10))

        # Индикатор метода определения (цветной)
        method_color = self.colors["success"] if "онлайн" in method.lower() else self.colors["warning"]
        ttk.Label(
            location_frame,
            text=f"ℹ️ {method}",
            style="Secondary.TLabel",
            foreground=method_color,
            font=("Segoe UI", 8)
        ).pack(side=tk.LEFT)

        # Автоматическая дата
        current_date = time.strftime("«%d» %B %Y г.")
        months_ru = {
            'January': 'января', 'February': 'февраля', 'March': 'марта',
            'April': 'апреля', 'May': 'мая', 'June': 'июня',
            'July': 'июля', 'August': 'августа', 'September': 'сентября',
            'October': 'октября', 'November': 'ноября', 'December': 'декабря'
        }
        for en, ru in months_ru.items():
            current_date = current_date.replace(en, ru)

        ttk.Label(
            location_frame,
            text=f"📅 Дата: {current_date}",
            style="Secondary.TLabel",
            foreground=self.colors["text_secondary"]
        ).pack(side=tk.RIGHT)

        # Разделитель
        ttk.Separator(main_frame, orient="horizontal").pack(fill=tk.X, pady=(10, 15))

        # Кнопки действий
        button_frame = ttk.Frame(main_frame, style="Card.TFrame")
        button_frame.pack(fill=tk.X)

        ttk.Button(
            button_frame,
            text="❌ Отказаться",
            style="TButton",
            command=self.on_decline
        ).pack(side=tk.LEFT, padx=(0, 10))

        ttk.Frame(button_frame, width=20).pack(side=tk.LEFT, fill=tk.X, expand=True)

        self.accept_btn = ttk.Button(
            button_frame,
            text="✅ Принять",
            style="Accent.TButton",
            command=self.on_accept
        )
        self.accept_btn.pack(side=tk.RIGHT)

        # Связывание клавиш
        self.dialog.bind("<Return>", lambda e: self.on_accept())
        self.dialog.bind("<Escape>", lambda e: self.on_decline())

        # Фокус на кнопке принятия
        self.accept_btn.focus_set()

    def on_accept(self):
        """Обработчик нажатия кнопки «Принять»"""
        try:
            with open(LICENSE_FILE, 'w', encoding='utf-8') as f:
                accepted_date = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(time.time()))
                f.write(f"accepted:{accepted_date}\n")
                f.write(f"city:{self.city_var.get() or 'Не указан'}\n")
                f.write(f"version:{VERSION}\n")
                f.write(f"timestamp:{time.time()}\n")
        except Exception as e:
            print(f"Ошибка сохранения лицензии: {e}")

        self.accepted = True
        self.dialog.destroy()

    def on_decline(self):
        """Обработчик нажатия кнопки «Отказаться»"""
        self.accepted = False
        self.dialog.destroy()


# ───────────────────────────────────────────────
# 🎯 ОСНОВНОЙ КЛАСС ПРИЛОЖЕНИЯ
# ───────────────────────────────────────────────
class SteganographyUltimatePro:
    def __init__(self):
        self.root = TkinterDnD.Tk()
        self._closing = False
        self._ui_queue = queue.Queue()
        self._ui_pump_id = None
        self._shutdown_action = None
        self._ui_pump_id = self.root.after(50, self._drain_ui_queue)
        self.root.title(f"ØccultoNG Pro v{VERSION}")
        self.root.geometry("1200x800")
        # На небольших экранах/при высоком DPI не требуем окно больше доступной области.
        min_width = min(1000, max(720, self.root.winfo_screenwidth() - 80))
        min_height = min(700, max(540, self.root.winfo_screenheight() - 120))
        self.root.minsize(min_width, min_height)

        # Инициализация менеджеров
        self.theme_manager = ThemeManager(self.root)
        self.animation_manager = AnimationManager(self.root, self.theme_manager)
        self.analytics_manager = AnalyticsManager()
        self.history_manager = HistoryManager()
        self.notification_manager = NotificationManager(self.root, self.theme_manager)
        self.plugin_manager = PluginManager()
        self.file_manager = FileManager(self.root)
        self.log_manager = HistoryLog()
        # Загрузка настроек
        self.settings = self.load_settings()
        self.history = self.load_history()

        # Применение темы
        self.theme_manager.set_theme(self.settings.get("theme", "Тёмная"))
        self.colors = self.theme_manager.colors
        # === ПРОВЕРКА ЛИЦЕНЗИОННОГО СОГЛАШЕНИЯ ===
        if not self._check_license_accepted():
            license_dialog = LicenseAgreementDialog(self.root, self.theme_manager.colors)
            if not license_dialog.accepted:
                self.root.destroy()
                return
        # Переменные
        self.img_path = tk.StringVar()
        self.last_progress_update_time = 0
        self.extract_img_path = tk.StringVar()
        # Пароль стеганографии никогда не сохраняется в настройках и не пишется в логи.
        self.stego_password = tk.StringVar()
        self.extract_stego_password = tk.StringVar()
        self.data_type = tk.StringVar(value=self.settings.get("data_type", "text"))
        self.method_var = tk.StringVar(value=self.settings.get("method", "lsb"))
        self.compression_level = tk.IntVar(value=self.settings.get("compression_level", 9))
        self.current_extracted = None
        self.is_dragging = False
        self.last_update_time = 0
        self.file_path_var = tk.StringVar()
        self.last_open_dir = self.settings.get("last_open_dir", os.path.expanduser("~"))
        self.last_save_dir = self.settings.get("last_save_dir", os.path.expanduser("~"))

        # Элементы интерфейса
        self.preview_img = None
        self.extract_preview = None
        self.text_input = None
        self.result_text = None
        self.progress_var = None
        self.progress_bar = None
        self.status_label = None
        self.history_labels = []
        self.size_info_frame = None
        self.required_size_label = None
        self.capacity_labels = {}
        self.usage_var = tk.DoubleVar(value=0.0)
        self.usage_bar = None
        self.usage_label = None

        # Для отмены операций
        self.cancel_event = threading.Event()
        self.operation_thread = None
        self.temp_extracted_file = None
        self._pending_temp_extraction = None
        self._temp_extraction_lock = threading.Lock()
        self.buttons_disabled = False

        # Toast
        self.toast_label = None
        self.toast_timer = None
        self._preview_photo = None
        self._extract_photo = None

        # Доп. элементы UX
        self.file_info_label = None
        self.file_entry_widget = None
        self.extract_drop_label = None
        self.text_menu = None
        self.result_menu = None
        self.history_menu = None
        self.open_file_button = None
        self.copy_hash_button = None
        self.last_extracted_hash = None

        # Статистика сессии
        self.session_start_time = time.time()
        self.operations_count = 0

        # Автосохранение
        self.autosave_id = None

        # Инициализация пароля (после принятия лицензии)
        password_dialog = ModernPasswordDialog(self.root, self.theme_manager.colors)
        if not password_dialog.password_correct:
            self.root.destroy()
            return

        # Настройка иконки
        try:
            self.root.iconbitmap(default=self.resource_path("../icon.ico"))
        except:
            pass

        # Создание интерфейса
        self.setup_ui()
        self.bind_drag_drop()
        self.bind_drag_drop_extract()
        self.bind_file_drop()
        self.refresh_history()
        self.bind_shortcuts()
        self.install_context_menus()
        self.install_tooltips()

        # Инициализация плагинов
        self.initialize_plugins()

        # Запуск автосохранения
        self.start_autosave()

        # Обновление статистики
        self.analytics_manager.stats["sessions"] = self.analytics_manager.stats.get("sessions", 0) + 1
        self.analytics_manager.save_stats()

        # Глобальный перехватчик ошибок
        def excepthook(exc_type, exc_value, exc_tb):
            import traceback
            traceback.print_exception(exc_type, exc_value, exc_tb)
            try:
                messagebox.showerror("Неожиданная ошибка", f"{exc_type.__name__}: {exc_value}")
                self.log_manager.add_entry("system_error", "error",
                                           {"error_type": exc_type.__name__, "error_message": str(exc_value)})
            except:
                pass

        sys.excepthook = excepthook

        # Показываем приветственное уведомление
        self.root.after(1000, self.show_welcome_notification)

    def resource_path(self, relative_path: str) -> str:
        """ Получает абсолютный путь к ресурсу """
        try:
            base_path = sys._MEIPASS
        except Exception:
            base_path = os.path.abspath("..")
        return os.path.join(base_path, relative_path)

    def load_settings(self) -> dict:
        defaults = {
            "theme": "Тёмная",
            "method": "lsb",
            "data_type": "text",
            "compression_level": 9,
            "window_size": "1200x800",
            "last_open_dir": os.path.expanduser("~"),
            "last_save_dir": os.path.expanduser("~"),
            "show_tips": True,
            "auto_backup": True,
            "confirm_before_exit": True,
        }
        try:
            if os.path.exists(CONFIG["SETTINGS_FILE"]):
                with open(CONFIG["SETTINGS_FILE"], 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    if isinstance(loaded, dict):
                        defaults.update(loaded)
                        return defaults
        except Exception as e:
            print(f"Ошибка загрузки настроек: {e}")
        return defaults

    def save_settings(self) -> None:
        settings = {
            "theme": self.theme_manager.current_theme,
            "method": self.method_var.get(),
            "data_type": self.data_type.get(),
            "compression_level": self.compression_level.get(),
            "window_size": self.root.geometry(),
            "last_open_dir": self.last_open_dir,
            "last_save_dir": self.last_save_dir,
            "show_tips": self.settings.get("show_tips", True),
            "auto_backup": self.settings.get("auto_backup", True),
            "confirm_before_exit": self.settings.get("confirm_before_exit", True),
        }
        try:
            _atomic_write_bytes(
                CONFIG["SETTINGS_FILE"],
                json.dumps(settings, indent=2, ensure_ascii=False).encode("utf-8"),
            )
        except Exception as e:
            print(f"Ошибка сохранения настроек: {e}")

    def load_history(self) -> list:
        try:
            if os.path.exists(CONFIG["HISTORY_FILE"]):
                with open(CONFIG["HISTORY_FILE"], 'r', encoding='utf-8') as f:
                    history = json.load(f)
                    valid_history = [h for h in history if os.path.exists(h)]
                    if len(valid_history) != len(history):
                        self.save_history(valid_history)
                    return valid_history[:MAX_HISTORY]
        except Exception as e:
            print(f"Ошибка загрузки истории: {e}")
        return []

    def save_history(self, history: list) -> None:
        try:
            _atomic_write_bytes(
                CONFIG["HISTORY_FILE"],
                json.dumps(history, ensure_ascii=False, indent=2).encode("utf-8"),
            )
        except Exception as e:
            print(f"Ошибка сохранения истории: {e}")

    def save_to_history(self, path: str) -> None:
        if not path:
            return
        hist = [path] + [h for h in self.history if h != path and os.path.exists(h)]
        self.history = hist[:MAX_HISTORY]
        self.save_history(self.history)
        self.refresh_history()
        self.file_manager.add_recent_file(path)

    def start_autosave(self):
        """Запускает автосохранение"""
        self.autosave_settings()
        self.autosave_id = self.root.after(CONFIG["AUTO_SAVE_INTERVAL"] * 1000, self.start_autosave)

    def autosave_settings(self):
        """Автосохранение настроек"""
        self.save_settings()

    def show_welcome_notification(self):
        """Показывает приветственное уведомление"""
        self.notification_manager.show_notification(
            f"Добро пожаловать в ØccultoNG Pro v{VERSION}!",
            "info",
            5000
        )

    def initialize_plugins(self):
        """Инициализирует плагины"""
        plugins = self.plugin_manager.get_plugins()
        if plugins:
            plugin_names = ", ".join(plugins.keys())
            self.notification_manager.show_notification(
                f"Загружены плагины: {plugin_names}",
                "info",
                3000
            )
        if self.plugin_manager.load_errors:
            failed = ", ".join(self.plugin_manager.load_errors)
            self.notification_manager.show_notification(
                f"Не удалось загрузить плагины: {failed}",
                "warning",
                5000
            )

    def setup_ui(self) -> None:
        # Основной фрейм
        main_frame = ttk.Frame(self.root, style="Card.TFrame")
        main_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)

        # Создаем заголовок
        self.create_header(main_frame)

        # Создаем вкладки
        self.notebook = ttk.Notebook(main_frame)
        self.notebook.pack(fill=tk.BOTH, expand=True, pady=(10, 0))

        # Создаем статусную панель
        self.create_status_bar(main_frame)

        # Создаем ВСЕ вкладки
        self.create_hide_tab()
        self.create_extract_tab()
        self.create_analysis_tab()
        self.create_encryption_tab()
        self.create_ib_tools_tab()
        self.create_batch_tab()
        self.create_statistics_tab()
        self.create_help_tab()
        self.create_settings_tab()

        self.create_toast()

    def _register_scroll_area(self, canvas: tk.Canvas, frame: ttk.Frame) -> None:
        """Регистрирует прокручиваемую область и растягивает её по ширине окна."""
        areas = getattr(self, '_scroll_areas', [])
        areas.append((canvas, frame))
        self._scroll_areas = areas
        content_window = canvas.create_window((0, 0), window=frame, anchor="nw")

        def sync_width(_event=None):
            try:
                width = max(canvas.winfo_width(), frame.winfo_reqwidth())
                canvas.itemconfigure(content_window, width=width)
                canvas.configure(scrollregion=canvas.bbox("all"))
            except tk.TclError:
                pass

        frame.bind("<Configure>", sync_width, add="+")
        canvas.bind("<Configure>", sync_width, add="+")

    def _dispatch_mousewheel(self, event):
        """Прокручивает только холст под курсором и никогда — поля ввода."""
        try:
            widget = self.root.winfo_containing(event.x_root, event.y_root)
        except (tk.TclError, KeyError, AttributeError):
            widget = getattr(event, 'widget', None)
        current = widget
        while current is not None:
            try:
                widget_class = current.winfo_class()
            except (tk.TclError, AttributeError):
                break
            if widget_class in {
                'Text', 'Entry', 'TEntry', 'TCombobox', 'Combobox', 'Spinbox',
                'TSpinbox', 'Listbox', 'Treeview', 'TTreeview',
            }:
                return None
            if widget_class == 'Canvas':
                bbox = current.bbox("all")
                if not bbox:
                    return None
                steps = -1 if getattr(event, 'delta', 0) > 0 else 1
                if getattr(event, 'state', 0) & 0x0001:
                    current.xview_scroll(steps, "units")
                else:
                    current.yview_scroll(steps, "units")
                return "break"
            current = getattr(current, 'master', None)
        return None

    def create_header(self, parent: ttk.Frame) -> None:
        header_frame = ttk.Frame(parent, style="Card.TFrame")
        header_frame.pack(fill=tk.X, pady=(0, 15))
        # Логотип и название
        title_frame = ttk.Frame(header_frame, style="Card.TFrame")
        title_frame.pack(side=tk.LEFT, fill=tk.X, expand=True)
        # Иконка приложения
        icon_label = tk.Label(
            title_frame,
            text="🔒",
            font=("Segoe UI", 24),
            bg=self.colors["bg"],
            fg=self.colors["accent"]
        )
        icon_label.pack(side=tk.LEFT, padx=(0, 10))
        title = ttk.Label(
            title_frame,
            text="ØccultoNG Pro",
            font=("Segoe UI Variable Display", 24, "bold"),
            foreground=self.colors["accent"]
        )
        exit_btn = ttk.Button(
            title_frame,
            text="🚪 Выход",
            command=self.on_close,
            style="IconButton.TButton"
        )
        exit_btn.pack(side=tk.LEFT, padx=5)
        title.pack(side=tk.LEFT)
        version_label = ttk.Label(
            title_frame,
            text=f"v{VERSION}",
            font=("Segoe UI", 11),
            foreground=self.colors["text_secondary"]
        )
        version_label.pack(side=tk.LEFT, padx=(8, 0), pady=(5, 0))

    def create_hide_tab(self) -> None:
        self.hide_tab = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(self.hide_tab, text="📦 Скрыть данные")

        # Создаем холст с прокруткой
        canvas = tk.Canvas(self.hide_tab, bg=self.colors["bg"], highlightthickness=0)
        v_scrollbar = ttk.Scrollbar(self.hide_tab, orient="vertical", command=canvas.yview)
        h_scrollbar = ttk.Scrollbar(self.hide_tab, orient="horizontal", command=canvas.xview)
        canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        # Создаем внутренний фрейм для контента
        content_frame = ttk.Frame(canvas, style="Card.TFrame")

        # Прокручиваемая область растягивается по ширине окна
        self._register_scroll_area(canvas, content_frame)

        # Размещаем элементы
        canvas.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")

        # Создаем две колонки
        left_frame = ttk.Frame(content_frame, style="Card.TFrame")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(20, 10), pady=20)
        right_frame = ttk.Frame(content_frame, style="Card.TFrame")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 20), pady=20)

        # Левая колонка - контейнер
        container_frame = ttk.LabelFrame(
            left_frame,
            text="🖼️ Изображение-контейнер",
            padding=15,
            style="Card.TLabelframe"
        )
        container_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # Путь к изображению
        path_frame = ttk.Frame(container_frame, style="Card.TFrame")
        path_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(path_frame, text="📂 Путь к файлу:", style="TLabel").pack(side=tk.LEFT)
        path_entry = ttk.Entry(
            path_frame, textvariable=self.img_path, state='readonly', width=50, style="TEntry"
        )
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        # Кнопки управления
        button_frame = ttk.Frame(path_frame, style="Card.TFrame")
        button_frame.pack(side=tk.RIGHT)
        browse_btn = ttk.Button(
            button_frame, text="🔍 Обзор...", command=self.select_image, style="IconButton.TButton"
        )
        browse_btn.pack(side=tk.LEFT)
        folder_btn = ttk.Button(
            button_frame, text="📁 Папка", command=lambda: Utils.open_in_file_manager(
                os.path.dirname(self.img_path.get()) if self.img_path.get() else "."), style="IconButton.TButton"
        )
        folder_btn.pack(side=tk.LEFT, padx=(5, 0))
        info_btn = ttk.Button(
            button_frame, text="ℹ️ Инфо", command=self.show_container_info, style="IconButton.TButton"
        )
        info_btn.pack(side=tk.LEFT, padx=(5, 0))

        # Дроп-зона
        drop_frame = ttk.Frame(container_frame, style="DropZone.TFrame")
        drop_frame.pack(fill=tk.X, pady=10)
        self.drop_label = ttk.Label(
            drop_frame,
            text="📥 Перетащите сюда файл-контейнер или кликните для выбора файла",
            anchor="center", font=("Segoe UI", 12, "bold"), cursor="hand2", style="DropLabel.TLabel"
        )
        self.drop_label.pack(fill=tk.BOTH, expand=True, padx=20, pady=20)
        self.drop_label.bind("<Button-1>", lambda e: self.select_image())

        # Предпросмотр
        preview_frame = ttk.LabelFrame(
            container_frame,
            text="🔍 Предпросмотр",
            padding=10,
            style="Card.TLabelframe"
        )
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        self.preview_img = ttk.Label(preview_frame)
        self.preview_img.pack(pady=5, fill=tk.BOTH, expand=True)

        # Правая колонка - данные
        data_frame = ttk.LabelFrame(
            right_frame, text="📋 Скрываемые данные", padding=15, style="Card.TLabelframe"
        )
        data_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # Тип данных
        type_frame = ttk.Frame(data_frame, style="Card.TFrame")
        type_frame.pack(fill=tk.X, pady=(0, 15))
        ttk.Label(type_frame, text="📄 Тип данных:", style="TLabel").pack(side=tk.LEFT, padx=(0, 10))
        ttk.Radiobutton(
            type_frame, text="Текст", variable=self.data_type, value="text", command=self.toggle_data_input,
            style="TRadiobutton"
        ).pack(side=tk.LEFT, padx=(0, 20))
        ttk.Radiobutton(
            type_frame, text="Файл", variable=self.data_type, value="file", command=self.toggle_data_input,
            style="TRadiobutton"
        ).pack(side=tk.LEFT)

        # Фреймы для текста и файла
        self.text_frame = ttk.Frame(data_frame, style="Card.TFrame")
        self.file_frame = ttk.Frame(data_frame, style="Card.TFrame")

        # Текстовый ввод
        text_toolbar = ttk.Frame(self.text_frame, style="Card.TFrame")
        text_toolbar.pack(fill=tk.X, pady=(0, 5))
        ttk.Button(text_toolbar, text="🗑️ Очистить", style="IconButton.TButton", command=self.clear_text).pack(
            side=tk.LEFT, padx=(0, 5))
        ttk.Button(text_toolbar, text="📋 Вставить", style="IconButton.TButton", command=self.paste_text).pack(
            side=tk.LEFT, padx=(0, 5))
        ttk.Button(text_toolbar, text="📝 Шаблоны", style="IconButton.TButton", command=self.show_templates).pack(
            side=tk.LEFT)
        self.text_input = scrolledtext.ScrolledText(
            self.text_frame, height=10, font=("Consolas", 10), wrap=tk.WORD,
            bg=self.colors["card"], fg=self.colors["text"], insertbackground=self.colors["fg"],
            selectbackground=self.colors["accent"], selectforeground="#ffffff", relief="flat", borderwidth=1
        )
        self.text_input.pack(fill=tk.BOTH, expand=True)
        self.text_input.bind("<KeyRelease>", lambda e: self.update_size_info())

        # Выбор файла
        file_input_frame = ttk.Frame(self.file_frame, style="Card.TFrame")
        file_input_frame.pack(fill=tk.X, pady=(10, 0))
        ttk.Label(file_input_frame, text="📎 Файл для скрытия:", style="TLabel").pack(side=tk.LEFT)
        file_entry = ttk.Entry(
            file_input_frame, textvariable=self.file_path_var, state='readonly', width=40, style="TEntry"
        )
        file_entry.pack(side=tk.LEFT, padx=5, fill=tk.X, expand=True)
        self.file_entry_widget = file_entry
        ttk.Button(
            file_input_frame, text="📂 Выбрать...", command=self.select_file, style="IconButton.TButton"
        ).pack(side=tk.LEFT, padx=(5, 0))
        self.file_info_label = ttk.Label(self.file_frame, text="ℹ️ Поддерживаемые форматы: любые файлы до 100 МБ",
                                         style="Secondary.TLabel")
        self.file_info_label.pack(fill=tk.X, pady=(6, 0))

        # Настройки метода
        method_frame = ttk.LabelFrame(
            right_frame, text="⚙️ Настройки метода", padding=15, style="Card.TLabelframe"
        )
        method_frame.pack(fill=tk.X, pady=(0, 15))

        # Выбор метода
        method_select_frame = ttk.Frame(method_frame, style="Card.TFrame")
        method_select_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(method_select_frame, text="Метод скрытия:", style="TLabel").pack(side=tk.LEFT)
        method_combo = ttk.Combobox(
            method_select_frame, textvariable=self.method_var, values=list(STEGANO_METHODS.keys()),
            state="readonly", width=30, style="TCombobox"
        )
        method_combo.pack(side=tk.LEFT, padx=5)
        method_combo.bind("<<ComboboxSelected>>", lambda e: self.update_size_info())

        # Пароль шифрует и аутентифицирует встроенное сообщение (AES-256-GCM).
        stego_password_frame = ttk.Frame(method_frame, style="Card.TFrame")
        stego_password_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(stego_password_frame, text="🔑 Пароль:", style="TLabel").pack(side=tk.LEFT)
        self.stego_password_entry = ttk.Entry(
            stego_password_frame, textvariable=self.stego_password, show="●", style="TEntry"
        )
        self.stego_password_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)
        ttk.Checkbutton(
            stego_password_frame, text="Показать", style="TCheckbutton",
            command=lambda: self.stego_password_entry.config(
                show="" if self.stego_password_entry.cget("show") else "●")
        ).pack(side=tk.LEFT)

        # Сжатие PNG
        compression_frame = ttk.Frame(method_frame, style="Card.TFrame")
        compression_frame.pack(fill=tk.X)
        ttk.Label(compression_frame, text="Степень сжатия PNG:", style="TLabel").pack(side=tk.LEFT, padx=(10, 0))
        compression_combo = ttk.Combobox(
            compression_frame, textvariable=self.compression_level, values=list(range(0, 10)),
            state="readonly", width=5, style="TCombobox"
        )
        compression_combo.pack(side=tk.LEFT, padx=5)

        # Анализ вместимости
        self.size_info_frame = ttk.LabelFrame(
            right_frame, text="📊 Анализ вместимости", padding=10, style="Card.TLabelframe"
        )
        self.size_info_frame.pack(fill=tk.X, pady=(0, 15))

        # Требуемый размер
        self.required_size_label = ttk.Label(self.size_info_frame, text="📏 Требуется: выберите данные", style="TLabel")
        self.required_size_label.pack(anchor="w", padx=5)
        ttk.Separator(self.size_info_frame, orient="horizontal").pack(fill=tk.X, pady=5)

        # Вместимость по методам
        self.capacity_labels = {}
        capacity_pairs = [(["lsb", "noise"], "🟢 LSB / Adaptive-Noise"), (["aelsb", "hill"], "🔵 AELSB / HILL")]
        for methods, label_text in capacity_pairs:
            lbl = ttk.Label(self.size_info_frame, text=f"{label_text}: ожидание...", style="Secondary.TLabel")
            lbl.pack(anchor="w", padx=5, pady=(2, 0))
            for method in methods:
                self.capacity_labels[method] = lbl

        # Индикатор заполнения
        ttk.Separator(self.size_info_frame, orient="horizontal").pack(fill=tk.X, pady=5)
        self.usage_label = ttk.Label(self.size_info_frame, text="📈 Заполнение выбранного метода: не рассчитано",
                                     style="TLabel")
        self.usage_label.pack(anchor="w", padx=5, pady=(0, 6))
        self.usage_bar = ttk.Progressbar(self.size_info_frame, variable=self.usage_var, maximum=100,
                                         style="UsageGreen.Horizontal.TProgressbar")
        self.usage_bar.pack(fill=tk.X, padx=5, pady=(0, 5))

        # Кнопка скрытия
        self.hide_button = ttk.Button(
            right_frame, text="🔐 Скрыть данные", style="Accent.TButton", command=self.start_hide
        )
        self.hide_button.pack(fill=tk.X, pady=(15, 0))

        # Инициализация ввода данных
        if self.data_type.get() == "text":
            self.text_frame.pack(fill=tk.BOTH, expand=True)
        else:
            self.file_frame.pack(fill=tk.X, pady=(10, 0))

    def create_extract_tab(self) -> None:
        self.extract_tab = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(self.extract_tab, text="🔍 Извлечь данные")

        # Создаем холст с прокруткой
        canvas = tk.Canvas(self.extract_tab, bg=self.colors["bg"], highlightthickness=0)
        v_scrollbar = ttk.Scrollbar(self.extract_tab, orient="vertical", command=canvas.yview)
        h_scrollbar = ttk.Scrollbar(self.extract_tab, orient="horizontal", command=canvas.xview)
        canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        # Создаем внутренний фрейм для контента
        content_frame = ttk.Frame(canvas, style="Card.TFrame")

        # Прокручиваемая область растягивается по ширине окна
        self._register_scroll_area(canvas, content_frame)

        # Размещаем элементы
        canvas.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")

        # Создаем две колонки
        left_frame = ttk.Frame(content_frame, style="Card.TFrame")
        left_frame.pack(side=tk.LEFT, fill=tk.BOTH, expand=True, padx=(20, 10), pady=20)
        right_frame = ttk.Frame(content_frame, style="Card.TFrame")
        right_frame.pack(side=tk.RIGHT, fill=tk.BOTH, expand=True, padx=(10, 20), pady=20)

        # Левая колонка - контейнер
        container_frame = ttk.LabelFrame(
            left_frame,
            text="🖼️ Изображение со скрытыми данными",
            padding=15,
            style="Card.TLabelframe"
        )
        container_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # Путь к изображению
        path_frame = ttk.Frame(container_frame, style="Card.TFrame")
        path_frame.pack(fill=tk.X, pady=(0, 10))
        ttk.Label(path_frame, text="📂 Путь к файлу:", style="TLabel").pack(side=tk.LEFT)
        path_entry = ttk.Entry(
            path_frame,
            textvariable=self.extract_img_path,
            state='readonly',
            width=50,
            style="TEntry"
        )
        path_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        # Кнопки управления
        button_frame = ttk.Frame(path_frame, style="Card.TFrame")
        button_frame.pack(side=tk.RIGHT)
        browse_btn = ttk.Button(
            button_frame,
            text="🔍 Обзор...",
            command=self.select_extract_image,
            style="IconButton.TButton"
        )
        browse_btn.pack(side=tk.LEFT)
        folder_btn = ttk.Button(
            button_frame,
            text="📁 Папка",
            command=lambda: Utils.open_in_file_manager(
                os.path.dirname(self.extract_img_path.get()) if self.extract_img_path.get() else "."),
            style="IconButton.TButton"
        )
        folder_btn.pack(side=tk.LEFT, padx=(5, 0))
        info_btn = ttk.Button(
            button_frame,
            text="ℹ️ Инфо",
            command=self.show_extract_container_info,
            style="IconButton.TButton"
        )
        info_btn.pack(side=tk.LEFT, padx=(5, 0))

        # Дроп-зона
        self.extract_drop_label = ttk.Label(
            container_frame,
            text="📥 Перетащите сюда файл со скрытыми данными или кликните для выбора файла",
            anchor="center", font=("Segoe UI", 11, "bold"), cursor="hand2", style="DropLabel.TLabel"
        )
        self.extract_drop_label.pack(fill=tk.X, padx=10, pady=(5, 10))
        self.extract_drop_label.bind("<Button-1>", lambda e: self.select_extract_image())

        # Предпросмотр
        preview_frame = ttk.LabelFrame(
            container_frame,
            text="🔍 Предпросмотр",
            padding=10,
            style="Card.TLabelframe"
        )
        preview_frame.pack(fill=tk.BOTH, expand=True, pady=(10, 0))
        self.extract_preview = ttk.Label(preview_frame)
        self.extract_preview.pack(pady=5, fill=tk.BOTH, expand=True)

        # Пароль нужен для расшифровки и проверки подлинности извлечённого сообщения.
        extract_password_frame = ttk.LabelFrame(
            right_frame, text="🔑 Пароль извлечения", padding=10, style="Card.TLabelframe"
        )
        extract_password_frame.pack(fill=tk.X, pady=(0, 15))
        self.extract_stego_password_entry = ttk.Entry(
            extract_password_frame, textvariable=self.extract_stego_password, show="●", style="TEntry"
        )
        self.extract_stego_password_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))
        ttk.Checkbutton(
            extract_password_frame, text="Показать", style="TCheckbutton",
            command=lambda: self.extract_stego_password_entry.config(
                show="" if self.extract_stego_password_entry.cget("show") else "●")
        ).pack(side=tk.LEFT)

        # Правая колонка - результаты
        result_frame = ttk.LabelFrame(
            right_frame,
            text="📋 Извлечённые данные",
            padding=15,
            style="Card.TLabelframe"
        )
        result_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # Панель инструментов результатов
        result_toolbar = ttk.Frame(result_frame, style="Card.TFrame")
        result_toolbar.pack(fill=tk.X, pady=(0, 5))
        ttk.Button(result_toolbar, text="📋 Копировать", style="IconButton.TButton", command=self.copy_extracted).pack(
            side=tk.LEFT, padx=(0, 5))
        ttk.Button(result_toolbar, text="💾 Сохранить", style="IconButton.TButton", command=self.save_extracted).pack(
            side=tk.LEFT, padx=(0, 5))
        ttk.Button(result_toolbar, text="🗂 Открыть", style="IconButton.TButton", command=self.open_extracted_file).pack(
            side=tk.LEFT, padx=(0, 5))
        ttk.Button(result_toolbar, text="🔑 Хеш", style="IconButton.TButton", command=self.copy_extracted_hash).pack(
            side=tk.LEFT, padx=(0, 5))
        ttk.Button(result_toolbar, text="📊 Анализ", style="IconButton.TButton",
                   command=self.analyze_extracted_data).pack(
            side=tk.LEFT, padx=(0, 5))

        # Текстовое поле результатов
        self.result_text = scrolledtext.ScrolledText(
            result_frame,
            height=12,
            font=("Consolas", 10),
            wrap=tk.WORD,
            state='disabled',
            bg=self.colors["card"],
            fg=self.colors["text"],
            insertbackground=self.colors["fg"],
            selectbackground=self.colors["accent"],
            selectforeground="#ffffff",
            relief="flat",
            borderwidth=1
        )
        self.result_text.pack(fill=tk.BOTH, expand=True)

        # Кнопки действий
        btn_frame = ttk.Frame(right_frame, style="Card.TFrame")
        btn_frame.pack(fill=tk.X, pady=(10, 0))
        self.extract_button = ttk.Button(
            btn_frame,
            text="🔍 Извлечь данные",
            style="Accent.TButton",
            command=self.start_extract
        )
        self.extract_button.pack(side=tk.LEFT, padx=5)

        self.copy_button = ttk.Button(
            btn_frame,
            text="📋 Копировать",
            style="TButton",
            command=self.copy_extracted
        )
        self.copy_button.pack(side=tk.LEFT, padx=5)

        self.save_button = ttk.Button(
            btn_frame,
            text="💾 Сохранить",
            style="TButton",
            command=self.save_extracted
        )
        self.save_button.pack(side=tk.LEFT, padx=5)

        self.open_file_button = ttk.Button(
            btn_frame,
            text="🗂 Открыть файл",
            style="TButton",
            command=self.open_extracted_file
        )
        self.open_file_button.pack(side=tk.LEFT, padx=5)

        self.copy_hash_button = ttk.Button(
            btn_frame,
            text="🔑 Копировать хеш",
            style="TButton",
            command=self.copy_extracted_hash
        )
        self.copy_hash_button.pack(side=tk.LEFT, padx=5)

        # История файлов
        hist_frame = ttk.LabelFrame(
            right_frame,
            text="📚 Последние использованные файлы",
            padding=10,
            style="Card.TLabelframe"
        )
        hist_frame.pack(fill=tk.X, pady=(15, 0))

        # Кнопка очистки истории
        clear_history_btn = ttk.Button(
            hist_frame,
            text="🗑️ Очистить историю",
            command=self.clear_history,
            style="IconButton.TButton"
        )
        clear_history_btn.pack(anchor="e", pady=(0, 5))

        # Метки истории
        self.history_labels = []
        for i in range(MAX_HISTORY):
            lbl = ttk.Label(
                hist_frame,
                text="",
                style="History.TLabel",
                cursor="hand2"
            )
            lbl.pack(anchor="w", pady=2)
            self.history_labels.append(lbl)

    def create_analysis_tab(self) -> None:
        """Создает вкладку анализа файла с прокруткой"""
        self.analysis_tab = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(self.analysis_tab, text="🔬 Анализ файла")

        # Создаем холст с прокруткой
        canvas = tk.Canvas(self.analysis_tab, bg=self.colors["bg"], highlightthickness=0)
        v_scrollbar = ttk.Scrollbar(self.analysis_tab, orient="vertical", command=canvas.yview)
        h_scrollbar = ttk.Scrollbar(self.analysis_tab, orient="horizontal", command=canvas.xview)
        canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        # Создаем внутренний фрейм для контента
        content_frame = ttk.Frame(canvas, style="Card.TFrame")

        # Прокручиваемая область растягивается по ширине окна
        self._register_scroll_area(canvas, content_frame)

        # Размещаем элементы
        canvas.pack(side="left", fill="both", expand=True)
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")

        # Инициализируем вкладку анализа
        self.analysis_ui = AnalysisTab(content_frame, self)

    def create_encryption_tab(self) -> None:
        """Создает полнофункциональную вкладку шифрования и дешифрования"""
        self.encryption_tab = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(self.encryption_tab, text="🔐 Шифрование")

        # Основной контейнер с прокруткой
        main_canvas = tk.Canvas(self.encryption_tab, bg=self.colors["bg"], highlightthickness=0)
        v_scrollbar = ttk.Scrollbar(self.encryption_tab, orient="vertical", command=main_canvas.yview)
        h_scrollbar = ttk.Scrollbar(self.encryption_tab, orient="horizontal", command=main_canvas.xview)
        main_canvas.configure(yscrollcommand=v_scrollbar.set, xscrollcommand=h_scrollbar.set)

        scrollable_frame = ttk.Frame(main_canvas, style="Card.TFrame")
        self._register_scroll_area(main_canvas, scrollable_frame)

        # Размещение элементов
        main_canvas.pack(side="left", fill="both", expand=True, padx=(10, 0), pady=10)
        v_scrollbar.pack(side="right", fill="y")
        h_scrollbar.pack(side="bottom", fill="x")

        # Создаем содержимое
        self._create_encryption_content(scrollable_frame)

    def create_batch_tab(self):
        """Создает вкладку пакетной обработки"""
        self.batch_tab = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(self.batch_tab, text="📦 Пакетная обработка")

        # Инициализация UI пакетной обработки
        self.batch_ui = BatchProcessingUI(self.batch_tab, self)

    def create_ib_tools_tab(self) -> None:
        """Создает вкладку новых инструментов ИБ"""
        self.ib_tools_tab = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(self.ib_tools_tab, text="🛡️ Инструменты ИБ")
        # Инициализация нового класса инструментов
        self.ib_tools_ui = IBToolsTab(self.ib_tools_tab, self)

    def _check_license_accepted(self) -> bool:
        """Проверяет, было ли принято лицензионное соглашение"""
        try:
            if not os.path.exists(LICENSE_FILE):
                return False

            with open(LICENSE_FILE, 'r', encoding='utf-8') as f:
                lines = f.readlines()

            accepted = False
            accepted_version = None

            for line in lines:
                if line.startswith("accepted:"):
                    # Теперь здесь читаемая дата, но для проверки нам важно только наличие
                    accepted = True
                elif line.startswith("version:"):
                    accepted_version = line.strip().split(":")[1]

            # Если версия изменилась, показываем соглашение снова
            if accepted and accepted_version != VERSION:
                return False

            return accepted
        except:
            return False

    def create_settings_tab(self) -> None:
        self.settings_tab = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(self.settings_tab, text="⚙️ Настройки")

        # Создаем canvas с прокруткой для настроек
        settings_canvas = tk.Canvas(self.settings_tab, bg=self.colors["bg"])
        scrollbar = ttk.Scrollbar(self.settings_tab, orient="vertical", command=settings_canvas.yview)
        scrollable_frame = ttk.Frame(settings_canvas, style="Card.TFrame")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: settings_canvas.configure(scrollregion=settings_canvas.bbox("all"))
        )

        settings_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        settings_canvas.configure(yscrollcommand=scrollbar.set)

        settings_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Тема интерфейса
        appearance_group = ttk.LabelFrame(
            scrollable_frame,
            text="🎨 Тема интерфейса",
            padding=15,
            style="Card.TLabelframe"
        )
        appearance_group.pack(fill=tk.X, pady=(0, 15))

        ttk.Label(
            appearance_group,
            text="🖌️ Выберите стиль оформления:",
            font=("Segoe UI", 11),
            style="TLabel"
        ).pack(anchor="w", pady=(0, 5))

        theme_var = tk.StringVar(value=self.theme_manager.current_theme)
        theme_combo = ttk.Combobox(
            appearance_group,
            textvariable=theme_var,
            values=list(THEMES.keys()),
            state="readonly",
            style="TCombobox"
        )
        theme_combo.pack(fill=tk.X, pady=(0, 10))
        theme_combo.bind("<<ComboboxSelected>>", lambda e: self.change_theme(theme_var.get()))

        # Параметры по умолчанию
        params_group = ttk.LabelFrame(
            scrollable_frame,
            text="🔧 Параметры по умолчанию",
            padding=15,
            style="Card.TLabelframe"
        )
        params_group.pack(fill=tk.X, pady=(0, 15))

        # Метод скрытия
        ttk.Label(
            params_group,
            text="🧪 Метод скрытия:",
            font=("Segoe UI", 11),
            style="TLabel"
        ).pack(anchor="w", pady=(0, 5))

        method_combo = ttk.Combobox(
            params_group,
            textvariable=self.method_var,
            values=list(STEGANO_METHODS.keys()),
            state="readonly",
            style="TCombobox"
        )
        method_combo.pack(fill=tk.X, pady=(0, 10))

        # Тип данных
        ttk.Label(
            params_group,
            text="📄 Тип данных:",
            font=("Segoe UI", 11),
            style="TLabel"
        ).pack(anchor="w", pady=(0, 5))

        data_type_combo = ttk.Combobox(
            params_group,
            textvariable=self.data_type,
            values=["text", "file"],
            state="readonly",
            style="TCombobox"
        )
        data_type_combo.pack(fill=tk.X, pady=(0, 10))

        # Степень сжатия PNG
        ttk.Label(
            params_group,
            text="💾 Степень сжатия PNG:",
            font=("Segoe UI", 11),
            style="TLabel"
        ).pack(anchor="w", pady=(0, 5))

        compression_combo = ttk.Combobox(
            params_group,
            textvariable=self.compression_level,
            values=list(range(0, 10)),
            state="readonly",
            style="TCombobox"
        )
        compression_combo.pack(fill=tk.X, pady=(0, 10))

        # Дополнительные настройки
        extra_group = ttk.LabelFrame(
            scrollable_frame,
            text="⚙️ Дополнительные настройки",
            padding=15,
            style="Card.TLabelframe"
        )
        extra_group.pack(fill=tk.X, pady=(0, 15))

        # Показывать подсказки
        self.show_tips_var = tk.BooleanVar(value=self.settings.get("show_tips", True))
        tips_check = ttk.Checkbutton(
            extra_group,
            text="Показывать подсказки и советы",
            variable=self.show_tips_var,
            style="TCheckbutton"
        )
        tips_check.pack(anchor="w", pady=(0, 5))

        # Автоматическое создание резервных копий
        self.auto_backup_var = tk.BooleanVar(value=self.settings.get("auto_backup", True))
        backup_check = ttk.Checkbutton(
            extra_group,
            text="Автоматически создавать резервные копии",
            variable=self.auto_backup_var,
            style="TCheckbutton"
        )
        backup_check.pack(anchor="w", pady=(0, 5))

        # Подтверждение перед выходом
        self.confirm_exit_var = tk.BooleanVar(value=self.settings.get("confirm_before_exit", True))
        exit_check = ttk.Checkbutton(
            extra_group,
            text="Подтверждать выход из программы",
            variable=self.confirm_exit_var,
            style="TCheckbutton"
        )
        exit_check.pack(anchor="w", pady=(0, 5))

        # Кнопки управления настройками
        btn_frame = ttk.Frame(scrollable_frame, style="Card.TFrame")
        btn_frame.pack(pady=20)

        button_configs = [
            ("💾 Сохранить настройки", self.save_settings_ui, "Accent.TButton"),
            ("🔄 Сбросить настройки", self.reset_settings, "TButton"),
            ("📤 Экспортировать настройки", self.export_settings, "TButton"),
            ("📥 Импортировать настройки", self.import_settings, "TButton")
        ]

        for text, command, style in button_configs:
            btn = ttk.Button(
                btn_frame,
                text=text,
                style=style,
                command=command
            )
            btn.pack(side=tk.LEFT, padx=10)

        # Информация о программе
        info_group = ttk.LabelFrame(
            scrollable_frame,
            text="ℹ️ О программе",
            padding=15,
            style="Card.TLabelframe"
        )
        info_group.pack(fill=tk.X, pady=(15, 0))

        info_text = f"""\
🌟 ØccultoNG Pro v{VERSION} • Made with ❤️ by {AUTHOR}
📅 Сборка от: {BUILD_DATE}
🧩 Что внутри?
• Python 3.10+ - платформа приложения
• Pillow - работа с изображениями (PNG/BMP/TIFF/TGA/JPG)
• NumPy + Numba - быстрые битовые операции/индексация
• SciPy (ndimage) - фильтры/карты стоимости для адаптивных методов
• tkinter + tkinterdnd2 - UI и drag‑and‑drop
• wave - чтение/запись PCM‑сэмплов для WAV‑LSB
📦 Контейнеры: PNG • BMP • TIFF • TGA • JPG • WAV
🛡 Методы: LSB • Adaptive‑Noise • AELSB(Hamming) • HILL‑CA • WAV LSB • JPEG DCT
📜 Лицензия: Community (некоммерческая) / Commercial (по запросу).
Для коммерческого использования: tudubambam@yandex.ru💡 Советы:
• Для изображений - используйте lossless‑форматы (PNG/BMP/TIFF).
• Для аудио - используйте несжатый WAV; любое перекодирование/сжатие может разрушить скрытые биты.
• Регулярно создавайте резервные копии важных файлов.
• Используйте историю для быстрого доступа к недавно использованным файлам.
"""
        info_label = ttk.Label(
            info_group,
            text=info_text,
            justify=tk.LEFT,
            font=("Segoe UI", 9),
            style="Secondary.TLabel"
        )
        info_label.pack(anchor="w")

    def create_statistics_tab(self) -> None:
        self.statistics_tab = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(self.statistics_tab, text="📊 Статистика")

        # Создаем canvas с прокруткой
        stats_canvas = tk.Canvas(self.statistics_tab, bg=self.colors["bg"])
        scrollbar = ttk.Scrollbar(self.statistics_tab, orient="vertical", command=stats_canvas.yview)
        scrollable_frame = ttk.Frame(stats_canvas, style="Card.TFrame")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: stats_canvas.configure(scrollregion=stats_canvas.bbox("all"))
        )

        stats_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        stats_canvas.configure(yscrollcommand=scrollbar.set)

        stats_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Общая статистика
        summary_group = ttk.LabelFrame(
            scrollable_frame,
            text="📈 Общая статистика",
            padding=15,
            style="Card.TLabelframe"
        )
        summary_group.pack(fill=tk.X, pady=(0, 15))

        # Получаем статистику
        summary = self.analytics_manager.get_summary()
        log_stats = self.log_manager.get_statistics()

        # Создаем информационные метки
        stats_info = [
            ("Всего операций", log_stats.get("total_operations", 0)),
            ("Успешных операций", log_stats.get("successful_operations", 0)),
            ("Операций с ошибками", log_stats.get("failed_operations", 0)),
            ("Процент успешных", f"{log_stats.get('success_rate', 0):.1f}%"),
            ("Операций скрытия", log_stats.get("operation_stats", {}).get("hide", {}).get("total", 0)),
            ("Операций извлечения", log_stats.get("operation_stats", {}).get("extract", {}).get("total", 0)),
            ("Последняя операция", log_stats.get("last_operation", "Никогда")),
            ("Сессий использования", self.analytics_manager.stats.get("sessions", 0)),
            ("Самый популярный метод", summary.get("most_used_method", "Нет данных")),
            ("Самый часто скрываемый тип файлов", summary.get("most_hidden_file_type", "Нет данных"))
        ]

        for i, (label, value) in enumerate(stats_info):
            row_frame = ttk.Frame(summary_group, style="Card.TFrame")
            row_frame.pack(fill=tk.X, pady=(5, 0))

            ttk.Label(
                row_frame,
                text=f"{label}:",
                font=("Segoe UI", 10, "bold"),
                style="TLabel"
            ).pack(side=tk.LEFT, padx=(0, 10))

            ttk.Label(
                row_frame,
                text=str(value),
                font=("Segoe UI", 10),
                style="Secondary.TLabel"
            ).pack(side=tk.LEFT)

        # График использования методов
        methods_group = ttk.LabelFrame(
            scrollable_frame,
            text="📊 Статистика по методам",
            padding=15,
            style="Card.TLabelframe"
        )
        methods_group.pack(fill=tk.X, pady=(0, 15))

        methods_data = self.analytics_manager.stats.get("methods_used", {})
        if methods_data:
            for method, count in methods_data.items():
                method_name = STEGANO_METHODS.get(method, method)
                method_frame = ttk.Frame(methods_group, style="Card.TFrame")
                method_frame.pack(fill=tk.X, pady=(2, 2))

                ttk.Label(
                    method_frame,
                    text=f"{method_name}:",
                    style="TLabel"
                ).pack(side=tk.LEFT, padx=(0, 10))

                # Прогресс-бар для метода
                progress = ttk.Progressbar(
                    method_frame,
                    orient="horizontal",
                    length=200,
                    mode="determinate",
                    style="TProgressbar"
                )
                progress.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

                # Рассчитываем процент от общего числа операций
                total = sum(methods_data.values())
                percentage = (count / total * 100) if total > 0 else 0
                progress["value"] = percentage

                ttk.Label(
                    method_frame,
                    text=f"{count} ({percentage:.1f}%)",
                    style="Secondary.TLabel"
                ).pack(side=tk.RIGHT)
        else:
            ttk.Label(
                methods_group,
                text="Нет данных для отображения",
                style="Secondary.TLabel"
            ).pack(pady=10)

        # История операций
        history_group = ttk.LabelFrame(
            scrollable_frame,
            text="📋 История операций",
            padding=15,
            style="Card.TLabelframe"
        )
        history_group.pack(fill=tk.BOTH, expand=True, pady=(0, 15))

        # Получаем последние операции
        recent_operations = self.log_manager.get_entries(20)

        if recent_operations:
            # Создаем текстовое поле для истории
            history_text = scrolledtext.ScrolledText(
                history_group,
                height=15,
                font=("Consolas", 9),
                wrap=tk.WORD,
                bg=self.colors["card"],
                fg=self.colors["text"],
                insertbackground=self.colors["fg"],
                selectbackground=self.colors["accent"],
                selectforeground="#ffffff",
                relief="flat",
                borderwidth=1
            )
            history_text.pack(fill=tk.BOTH, expand=True)

            # Заполняем историю
            for op in recent_operations:
                status_icon = "✅" if op["status"] == "success" else "❌"
                status_color = "success" if op["status"] == "success" else "error"

                history_text.insert(tk.END, f"{status_icon} {op['formatted_time']} | ", status_color)
                history_text.insert(tk.END, f"{op['operation_type']} | ")
                history_text.insert(tk.END, f"{op['status']}")

                # Добавляем детали если есть
                if op["details"]:
                    details_str = " | ".join([f"{k}: {v}" for k, v in op["details"].items()])
                    history_text.insert(tk.END, f"  Детали: {details_str}")

                history_text.insert(tk.END, "-" * 80 + "")

            # Настраиваем теги для цветов
            history_text.tag_configure("success", foreground=self.colors["success"])
            history_text.tag_configure("error", foreground=self.colors["error"])
            history_text.config(state='disabled')
        else:
            ttk.Label(
                history_group,
                text="История операций пуста",
                style="Secondary.TLabel"
            ).pack(pady=10)

        # Кнопки управления статистикой
        btn_frame = ttk.Frame(scrollable_frame, style="Card.TFrame")
        btn_frame.pack(pady=20)

        ttk.Button(
            btn_frame,
            text="🔄 Обновить статистику",
            style="TButton",
            command=self.refresh_statistics
        ).pack(side=tk.LEFT, padx=10)

        ttk.Button(
            btn_frame,
            text="📤 Экспортировать статистику",
            style="TButton",
            command=self.export_statistics
        ).pack(side=tk.LEFT, padx=10)

        ttk.Button(
            btn_frame,
            text="🗑️ Очистить историю",
            style="TButton",
            command=self.clear_statistics
        ).pack(side=tk.LEFT, padx=10)

    def create_help_tab(self) -> None:
        self.help_tab = ttk.Frame(self.notebook, style="Card.TFrame")
        self.notebook.add(self.help_tab, text="❓ Помощь")

        # Создаем основную сетку с двумя колонками
        main_container = ttk.Frame(self.help_tab, style="Card.TFrame")
        main_container.pack(fill=tk.BOTH, expand=True, padx=15, pady=15)

        # Настраиваем сетку для левой и правой колонок
        main_container.grid_columnconfigure(0, weight=1)  # Левая колонка с содержанием - теперь больше
        main_container.grid_columnconfigure(1, weight=3)  # Правая колонка с текстом - увеличена в 3 раза
        main_container.grid_rowconfigure(0, weight=1)

        # ЛЕВАЯ КОЛОНКА - СОДЕРЖАНИЕ
        left_frame = ttk.LabelFrame(
            main_container,
            text="📋 Содержание",
            padding=15,
            style="Card.TLabelframe"
        )
        left_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # Список разделов помощи
        contents = [
            ("1. Введение", self.show_help_intro),
            ("2. Поддерживаемые методы", self.show_help_methods),
            ("3. Быстрый старт", self.show_help_quickstart),
            ("4. Пакетная обработка", self.show_help_batch),
            ("5. 🔐 Шифрование данных", self.show_help_encryption),
            ("6. 🛡️ Инструменты ИБ", self.show_help_ib_tools),
            ("7. Советы и рекомендации", self.show_help_tips),
            ("8. Горячие клавиши", self.show_help_shortcuts),
            ("9. Часто задаваемые вопросы", self.show_help_faq),
            ("10. Техническая поддержка", self.show_help_support)
        ]

        for i, (title, command) in enumerate(contents):
            btn = ttk.Button(
                left_frame,
                text=title,
                style="CardButton.TButton",
                command=command
            )
            btn.pack(fill=tk.X, pady=2)

        # Добавим кнопку поиска внизу левой колонки
        search_btn = ttk.Button(
            left_frame,
            text="🔍 Поиск в помощи",
            style="IconButton.TButton",
            command=self.search_help
        )
        search_btn.pack(fill=tk.X, pady=(20, 5))

        # ПРАВАЯ КОЛОНКА - ТЕКСТ ПОМОЩИ (УВЕЛИЧЕННАЯ)
        right_frame = ttk.LabelFrame(
            main_container,
            text="📚 Информация",
            padding=10,  # Уменьшим отступы, чтобы было больше места для текста
            style="Card.TLabelframe"
        )
        right_frame.grid(row=0, column=1, sticky="nsew")
        right_frame.grid_rowconfigure(0, weight=1)
        right_frame.grid_columnconfigure(0, weight=1)

        # Используем ScrolledText для отображения текста помощи
        self.help_text = scrolledtext.ScrolledText(
            right_frame,
            wrap=tk.WORD,
            bg=self.colors["card"],
            fg=self.colors["text"],
            font=("Segoe UI", 10),
            padx=15,
            pady=15,
            relief="flat",
            borderwidth=0,
            highlightthickness=0
        )
        self.help_text.grid(row=0, column=0, sticky="nsew")

        # Создаем теги для форматирования
        self.help_text.tag_configure("title", font=("Segoe UI", 16, "bold"), foreground=self.colors["accent"])
        self.help_text.tag_configure("subtitle", font=("Segoe UI", 12, "bold"), foreground=self.colors["text"])
        self.help_text.tag_configure("normal", font=("Segoe UI", 10), foreground=self.colors["text"])
        self.help_text.tag_configure("tip", font=("Segoe UI", 10), foreground=self.colors["success"])
        self.help_text.tag_configure("warning", font=("Segoe UI", 10), foreground=self.colors["warning"])
        self.help_text.tag_configure("error", font=("Segoe UI", 10), foreground=self.colors["error"])
        self.help_text.tag_configure("code", font=("Consolas", 9), background=self.colors["secondary"])

        # Отключаем редактирование
        self.help_text.config(state='disabled')

        # ПАНЕЛЬ КНОПОК ВНИЗУ ПРАВОЙ КОЛОНКИ
        bottom_frame = ttk.Frame(right_frame, style="Card.TFrame")
        bottom_frame.grid(row=1, column=0, sticky="ew", pady=(10, 0))

        ttk.Button(
            bottom_frame,
            text="📥 Скачать PDF",
            style="IconButton.TButton",
            command=self.download_help_pdf
        ).pack(side=tk.LEFT, padx=5)
        ttk.Button(
            bottom_frame,
            text="📝 Отправить отзыв",  # Измененный текст
            style="IconButton.TButton",
            command=self.send_feedback  # Эта команда уже правильно указана
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            bottom_frame,
            text="🔄 Обновить",
            style="IconButton.TButton",
            command=self.refresh_help
        ).pack(side=tk.RIGHT, padx=5)

        # Показываем введение по умолчанию
        self.show_help_intro()

    def refresh_help(self):
        """Обновляет текст помощи"""
        current_tab = self.notebook.index(self.notebook.select())
        if current_tab == self.notebook.index(self.help_tab):
            # Если мы на вкладке помощи, обновляем текст
            self.show_help_intro()
            messagebox.showinfo("Обновление", "Текст помощи обновлен!")

    def show_help_intro(self):
        """Показывает введение в помощь"""
        help_text = f"""
    🎯 Добро пожаловать в ØccultoNG Pro v{VERSION}!

    ØccultoNG Pro - это профессиональный инструмент для стеганографии,
    позволяющий скрывать тексты и файлы внутри изображений и аудиофайлов
    без потерь, с автоматическим извлечением и проверкой целостности.

    🚀 ОСНОВНЫЕ ВОЗМОЖНОСТИ:
    • Поддержка различных методов скрытия данных
    • Работа с изображениями (PNG, BMP, TIFF, TGA, JPG) и аудио (WAV)
    • Автоматическое определение метода при извлечении
    • Пакетная обработка до 5 файлов одновременно
    • Расширенная статистика
    • Поддержка плагинов и расширений

    📋 ОСНОВНЫЕ ВКЛАДКИ:
    1. 📦 Скрыть данные - скрытие данных в одном контейнере
    2. 🔍 Извлечь данные - извлечение скрытых данных
    3. 📦 Пакетная обработка - одновременная обработка до 5 файлов
    4. ⚙️ Настройки - настройка программы и темы
    5. 📊 Статистика - просмотр статистики использования
    6. ❓ Помощь - это окно с руководством

    💡 СОВЕТ: Начните с выбора вкладки "Скрыть данные" или "Извлечь данные"
    в верхней части окна. Для работы с несколькими файлами используйте
    вкладку "Пакетная обработка".

    📈 СТАТИСТИКА: Отслеживайте свою активность и прогресс!
    """
        self.display_help_text(help_text)

    def show_help_batch(self):
        """Показывает помощь по пакетной обработке"""
        help_text = """
    📦 ПАКЕТНАЯ ОБРАБОТКА ФАЙЛОВ

    ØccultoNG Pro теперь поддерживает пакетную обработку до 5 файлов одновременно!
    Это позволяет значительно ускорить работу при необходимости обработки
    нескольких файлов.

    🚀 ВОЗМОЖНОСТИ ПАКЕТНОЙ ОБРАБОТКИ:
    • Скрытие данных в до 5 контейнерах одновременно
    • Извлечение данных из до 5 стего-файлов одновременно
    • Анализ до 5 файлов на наличие скрытых данных
    • Автоматическое сохранение результатов
    • Экспорт результатов обработки в JSON
    • Отслеживание прогресса в реальном времени

    📋 ТРИ РЕЖИМА РАБОТЫ:

    1. 📤 ПАКЕТНОЕ СКРЫТИЕ:
       • Выберите до 5 файлов-контейнеров
       • Укажите данные для скрытия (текст или файл)
       • Выберите метод и настройки
       • Начните обработку - все файлы будут обработаны автоматически

    2. 📥 ПАКЕТНОЕ ИЗВЛЕЧЕНИЕ:
       • Выберите до 5 стего-файлов
       • Укажите пароль (если требуется)
       • Выберите метод или используйте автоопределение
       • Результаты будут сохранены автоматически

    3. 🔍 ПАКЕТНЫЙ АНАЛИЗ:
       • Выберите до 5 файлов для анализа
       • Программа проверит наличие скрытых данных
       • Покажет информацию о вместимости контейнеров
       • Определит тип возможных скрытых данных

    🎯 ПРЕИМУЩЕСТВА ПАКЕТНОЙ ОБРАБОТКИ:
    • Экономия времени - не нужно обрабатывать каждый файл отдельно
    • Единые настройки для всех файлов
    • Автоматическое создание резервных копий
    • Подробный отчет о результатах
    • Возможность экспорта результатов

    ⚠️ ОГРАНИЧЕНИЯ:
    • Максимум 5 файлов за одну операцию
    • Все файлы обрабатываются с одинаковыми настройками
    • Для скрытия используется один набор данных для всех файлов
    • Требуется достаточно свободного места на диске

    💡 СОВЕТЫ ПО ИСПОЛЬЗОВАНИЮ:
    1. Убедитесь, что все выбранные файлы имеют одинаковый формат
    2. Проверьте достаточно ли свободного места на диске
    3. Используйте автоматическое резервное копирование
    4. Экспортируйте результаты для дальнейшего анализа
    5. Следите за прогрессом в статусной панели

    🔧 РЕШЕНИЕ ПРОБЛЕМ:
    • Если кнопки остаются заблокированными - нажмите "Очистить все"
    • Если обработка зависла - используйте кнопку "Остановить обработку"
    • Если файлы не обрабатываются - проверьте формат и права доступа
    • Для повторной обработки тех же файлов - очистите список и добавьте заново

    📊 ЭКСПОРТ РЕЗУЛЬТАТОВ:
    После завершения обработки вы можете экспортировать результаты в JSON:
    1. Нажмите "Экспорт результатов"
    2. Выберите место сохранения
    3. JSON-файл будет содержать:
       • Дату и время обработки
       • Статистику (успешно/ошибки)
       • Подробную информацию по каждому файлу
       • Настройки, использованные при обработке

    🚀 БЫСТРЫЙ СТАРТ:
    1. Перейдите на вкладку "📦 Пакетная обработка"
    2. Выберите нужный режим (скрытие/извлечение/анализ)
    3. Добавьте файлы (до 5 штук)
    4. Настройте параметры
    5. Нажмите соответствующую кнопку запуска
    6. Дождитесь завершения обработки
    7. Просмотрите или экспортируйте результаты
    """
        self.display_help_text(help_text)

    def show_help_methods(self):
        """Показывает информацию о методах"""
        help_text = """
🧩 Поддерживаемые методы скрытия данных

1) 🟢 Классический LSB (Макс. вместимость)
• Плюсы: максимальная вместимость и скорость
• Минусы: проще обнаружить стеганализом
• Рекомендуется для: больших объемов данных, когда важна вместимость

2) 🟡 Adaptive-Noise (Баланс вместимости/скрытности)
• Плюсы: лучше маскирует изменения, та же вместимость, что и LSB
• Минусы: чуть медленнее
• Рекомендуется для: баланса между вместимостью и скрытностью

3) 🔵 Adaptive-Edge-LSB + Hamming(7,3) (Устойчивость к ошибкам)
• Плюсы: устойчивость к шумам/ошибкам благодаря избыточности
• Минусы: вместимость ≈ 3/7 от классического LSB
• Рекомендуется для: условий с возможными помехами

4) 🟣 HILL-CA LSB Matching (Макс. скрытность)
• Плюсы: контент-адаптивный выбор позиций → лучшая скрытность
• Минусы: ниже скорость и вместимость
• Рекомендуется для: максимальной скрытности, когда важна незаметность

5) 🎵 WAV LSB (Аудио контейнеры)
• Идея: изменяются младшие биты PCM-сэмплов в WAV
• Плюсы: простота и прозрачность на слух при 1 LSB/сэмпл
• Минусы: уязвимость к сжатию/пересэмплированию
• Рекомендуется для: аудиофайлов, когда важна аудио-качество

6) 🖼️ JPEG DCT (Стойкость к сжатию)
• Идея: изменение среднечастотных коэффициентов DCT в блоках 8x8
• Плюсы: устойчивость к JPEG-сжатию, незаметность изменений
• Минусы: низкая вместимость (≈1 бит на блок 8x8)
• Рекомендуется для: JPEG изображений, когда важна совместимость
"""
        self.display_help_text(help_text)

    def show_help_quickstart(self):
        """Показывает быстрый старт"""
        help_text = """
    🚀 БЫСТРЫЙ СТАРТ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ОСНОВНАЯ РАБОТА:
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    Скрыть данные в изображении:
    1. Перейдите на вкладку "📦 Скрыть данные"
    2. Выберите изображение-контейнер (PNG/BMP/TIFF/TGA/JPG)
    3. Выберите тип данных: текст или файл
    4. Введите текст или выберите файл для скрытия
    5. Выберите метод скрытия (рекомендуется начать с "Классический LSB")
    6. Нажмите "🔐 Скрыть данные в изображении"
    7. Выберите место сохранения и имя файла

    Скрыть данные в аудио:
    1. Перейдите на вкладку "📦 Скрыть данные"
    2. Выберите аудиофайл WAV
    3. Выберите тип данных: текст или файл
    4. Введите текст или выберите файл для скрытия
    5. Метод автоматически изменится на "WAV LSB"
    6. Нажмите "🔐 Скрыть данные"
    7. Выберите место сохранения и имя файла

    Извлечь данные:
    1. Перейдите на вкладку "🔍 Извлечь данные"
    2. Выберите изображение или аудиофайл со скрытыми данными
    3. Нажмите "🔍 Извлечь данные"
    4. Дождитесь завершения операции
    5. Скопируйте или сохраните извлеченные данные

    🔐 ШИФРОВАНИЕ ДАННЫХ:
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    1. Перейдите на вкладку "🔐 Шифрование"
    2. Выберите тип данных: текст или файл
    3. Введите текст или выберите файл для шифрования
    4. Выберите алгоритм (рекомендуется AES-256 GCM)
    5. Введите надежный пароль (минимум 8 символов)
    6. Нажмите "🔐 Зашифровать"
    7. Сохраните результат в файл .ongcrypt

    ДЕШИФРОВАНИЕ ДАННЫХ:
    1. Перейдите на вкладку "🔐 Шифрование"
    2. Вставьте зашифрованные данные или загрузите файл
    3. Введите пароль
    4. Нажмите "🔓 Расшифровать"
    5. Скопируйте или сохраните результат

    Подробнее о шифровании см. раздел "🔐 Шифрование данных" в содержании.

    📦 ПАКЕТНАЯ ОБРАБОТКА:
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Пакетное скрытие (до 5 файлов):
    1. Перейдите на вкладку "📦 Пакетная обработка"
    2. Выберите вкладку "📤 Скрытие"
    3. Добавьте до 5 файлов-контейнеров
    4. Выберите тип данных и введите текст/выберите файл
    5. Настройте метод и параметры
    6. Нажмите "🚀 Начать пакетное скрытие"
    7. Дождитесь завершения обработки всех файлов

    Пакетное извлечение (до 5 файлов):
    1. Перейдите на вкладку "📦 Пакетная обработка"
    2. Выберите вкладку "📥 Извлечение"
    3. Добавьте до 5 стего-файлов
    4. Введите пароль (если требуется)
    5. Нажмите "🚀 Начать пакетное извлечение"
    6. Результаты будут сохранены автоматически

    Пакетный анализ (до 5 файлов):
    1. Перейдите на вкладку "📦 Пакетная обработка"
    2. Выберите вкладку "🔍 Анализ"
    3. Добавьте до 5 файлов для проверки
    4. Нажмите "🔍 Начать анализ"
    5. Просмотрите результаты в поле ниже

    ⚡ ПРОДВИНУТЫЕ ВОЗМОЖНОСТИ:
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Расширенная статистика:
    • Отслеживание всех операций
    • Анализ использования методов
    • История успешных и неудачных операций
    • Визуализация данных

    💡 СОВЕТЫ:
    • Используйте сочетания клавиш для ускорения работы!
    • Регулярно сохраняйте настройки
    • Создавайте резервные копии важных файлов
    • Экспортируйте результаты для отчетности
    • Используйте пакетную обработку для экономии времени

    """
        self.display_help_text(help_text)

    def show_help_tips(self):
        """Показывает советы и рекомендации"""
        help_text = """
    💡 СОВЕТЫ И РЕКОМЕНДАЦИИ

    🎯 ОБЩИЕ СОВЕТЫ:
    • Используйте lossless-форматы (PNG/BMP/TIFF) для максимального качества
      скрытия данных. Форматы с потерями (JPEG) могут повредить скрытую информацию.

    • Для аудио используйте несжатый WAV. Любое перекодирование или сжатие
      может разрушить скрытые биты.

    • Метод HILL-CA обеспечивает максимальную скрытность, но имеет меньшую
      вместимость. Используйте его когда важна незаметность.

    • Метод Adaptive-Noise лучше маскирует изменения в изображении.
      Хороший баланс между вместимостью и скрытностью.

    • Для больших файлов используйте классический LSB для максимальной
      вместимости.

    📦 СОВЕТЫ ПО ПАКЕТНОЙ ОБРАБОТКЕ:
    • Перед пакетной обработкой проверьте, что все файлы имеют одинаковый формат
    • Убедитесь в наличии достаточного свободного места на диске
    • Используйте одну и ту же папку для сохранения результатов
    • Экспортируйте результаты обработки для ведения учета
    • Ограничение в 5 файлов установлено для стабильности работы
    • Если нужно обработать больше файлов - разбейте на несколько партий

    🔐 СОВЕТЫ ПО БЕЗОПАСНОСТИ:
    • Всегда используйте пароли для конфиденциальных данных
    • Регулярно создавайте резервные копии важных файлов
    • Проверяйте контрольные суммы извлеченных файлов
    • Используйте разные пароли для разных операций
    • Храните пароли в безопасном месте

    ⚡ СОВЕТЫ ПО ПРОИЗВОДИТЕЛЬНОСТИ:
    • Закрывайте другие ресурсоемкие приложения во время обработки
    • Для пакетной обработки используйте SSD-диски для скорости
    • При работе с большими файлами увеличьте размер файла подкачки
    • Регулярно очищайте временные файлы программы

    🔄 СОВЕТЫ ПО НАСТРОЙКАМ:
    • Настройте тему интерфейса под свои предпочтения
    • Включите автоматическое резервное копирование
    • Настройте горячие клавиши для часто используемых операций
    • Используйте историю операций для быстрого доступа
    • Регулярно обновляйте программу для получения новых функций

    📊 СОВЕТЫ ПО СТАТИСТИКЕ:
    • Регулярно проверяйте статистику использования
    • Анализируйте наиболее часто используемые методы
    • Используйте историю операций для отладки проблем
    • Экспортируйте статистику для отчетов

    🚀 ПРОДВИНУТЫЕ СОВЕТЫ:
    • Комбинируйте разные методы для разных типов данных
    • Используйте сжатие данных перед скрытием для экономии места
    • Экспериментируйте с разными типами контейнеров
    • Тестируйте извлечение на разных устройствах
    • Документируйте использованные настройки для повторения
    """
        self.display_help_text(help_text)

    def show_help_shortcuts(self):
        """Показывает горячие клавиши"""
        help_text = """
    ⌨️ ГОРЯЧИЕ КЛАВИШИ

    Глобальные сочетания (работают в главном окне вне полей ввода и модальных окон):
    • F1 - Открыть помощь
    • Esc - Отменить текущую операцию (если она выполняется)
    • Ctrl+Enter - Скрыть данные на вкладке «Скрыть», извлечь — на вкладке «Извлечь»
    • Ctrl+O - Выбрать контейнер/файл на вкладке «Скрыть» или «Извлечь»
    • Ctrl+E - Извлечь данные
    • Ctrl+S - Сохранить извлеченные данные
    • Ctrl+L - Очистить текстовое поле
    • Ctrl+T - Переключить тему
    • Ctrl+1 - Выбрать метод "Классический LSB"
    • Ctrl+2 - Выбрать метод "Adaptive-Noise"
    • Ctrl+3 - Выбрать метод "Adaptive-Edge-LSB"
    • Ctrl+4 - Выбрать метод "HILL-CA"
    • Ctrl+5 - Выбрать метод "WAV LSB"
    • Ctrl+R - Обновить предпросмотр
    • Ctrl+C - Копировать извлеченные данные
    • Ctrl+H - Копировать хеш извлеченных данных
    • Ctrl+K - Перейти на вкладку шифрования
    • Ctrl+, - Открыть настройки
    • Ctrl+Tab - Переключиться на следующую вкладку
    • Ctrl+Shift+Tab - Переключиться на предыдущую вкладку
    • Ctrl+Q - Выйти из программы

    В полях ввода и модальных диалогах глобальные сочетания не перехватывают ввод:
    Ctrl+C/V/X/Z/Y/A и другие стандартные команды обрабатываются самим полем.
    В модальных диалогах Esc закрывает только этот диалог.
    """
        self.display_help_text(help_text)

    def show_help_faq(self):
        """Показывает часто задаваемые вопросы"""
        help_text = """
    ❓ ЧАСТО ЗАДАВАЕМЫЕ ВОПРОСЫ

    Q: Что делать, если данные не извлекаются?
    A: Попробуйте следующее:
       1. Убедитесь, что используете правильный файл-контейнер
       2. Попробуйте другой метод извлечения
       3. Проверьте, не был ли файл изменен после скрытия данных
       4. Убедитесь, что пароль (если используется) введен правильно
       5. Попробуйте извлечь данные на другом устройстве

    Q: Почему мой большой файл не помещается в контейнер?
    A: Каждый метод имеет ограничения по вместимости:
       • Классический LSB: максимальная вместимость
       • Adaptive-Noise: такая же вместимость, как у LSB
       • AELSB/HILL: вместимость примерно 3/7 от LSB
       Попробуйте:
       1. Использовать контейнер большего размера
       2. Выбрать метод с большей вместимостью
       3. Сжать файл перед скрытием

    Q: Можно ли использовать JPEG как контейнер?
    A: Технически можно, но не рекомендуется. JPEG использует сжатие
       с потерями, которое может повредить скрытые данные. Лучше
       использовать lossless-форматы: PNG, BMP, TIFF.

    Q: Как проверить целостность извлеченных данных?
    A: Программа автоматически проверяет контрольную сумму (CRC32).
       Также вы можете сравнить хеш SHA-256 извлеченных данных
       с оригиналом.

    Q: Можно ли скрывать данные в уже модифицированных файлах?
    A: Да, но с осторожностью. Каждая модификация файла может
       повредить скрытые данные. Лучше использовать оригинальные
       файлы-контейнеры.

    Q: Как восстановить данные, если что-то пошло не так?
    A: Если включено автоматическое создание резервных копий,
       проверьте папку "backups" в директории с файлом. Также
       можно попробовать извлечь данные другим методом.

    📦 ВОПРОСЫ ПО ПАКЕТНОЙ ОБРАБОТКЕ:

    Q: Почему ограничение в 5 файлов?
    A: Ограничение установлено для:
       1. Стабильности работы программы
       2. Предотвращения перегрузки системы
       3. Удобства управления процессом
       4. Оптимизации использования памяти

    Q: Что делать, если кнопки пакетной обработки заблокировались?
    A: Нажмите кнопку "Очистить все" или переключитесь на другую
       вкладку и обратно. Если не помогает - перезапустите программу.

    Q: Как обработать больше 5 файлов?
    A: Разделите файлы на группы по 5 штук и обработайте каждую
       группу отдельно. Используйте экспорт результатов для
       объединения отчетов.

    Q: Почему пакетное извлечение не работает, хотя по отдельности работает?
    A: Возможные причины:
       1. Разные пароли для разных файлов
       2. Разные методы скрытия в файлах
       3. Повреждение некоторых файлов
       4. Недостаточно прав доступа

    Q: Как отменить пакетную обработку?
    A: Нажмите кнопку "⏹️ Остановить обработку" в статусной панели.
       Обработка остановится после завершения текущего файла.

    Q: Где сохраняются результаты пакетной обработки?
    A: Результаты сохраняются в указанную вами папку. Каждому файлу
       присваивается уникальное имя на основе исходного имени.

    ⚙️ ТЕХНИЧЕСКИЕ ВОПРОСЫ:

    Q: Какие системные требования?
    A: Минимальные требования:
       • Windows 7 / macOS 10.12 / Ubuntu 18.04
       • 2 ГБ оперативной памяти
       • 100 МБ свободного места
       • Python 3.8+ (уже включен в сборку)

    Q: Как обновить программу?
    A: Скачайте новую версию с официального сайта и установите поверх
       старой. Настройки и история сохранятся.

    Q: Где хранятся настройки программы?
    A: Настройки хранятся в файле "stego_settings_pro.json" в папке
       с программой или в домашней директории пользователя.
    """
        self.display_help_text(help_text)

    def show_help_support(self):
        """Показывает информацию о технической поддержке"""
        help_text = f"""
✉️ Техническая поддержка

Если у вас возникли проблемы или есть предложения по улучшению,
вы можете связаться с нами:

📧 Email: tudubambam@ya.ru
🌐 Сайт: www.occulto.pro

🕒 Время ответа: обычно в течение 24 часов

💡 Перед обращением в поддержку, пожалуйста:
1. Проверьте, актуальна ли ваша версия программы (v{VERSION})
2. Попробуйте перезапустить программу
3. Проверьте, воспроизводится ли проблема на другом файле
4. Подготовьте подробное описание проблемы
5. Приложите файлы логов (если есть)

🔧 Файлы логов находятся в директории программы:
• stego_analytics.json - статистика использования
• stego_history_pro.json - история операций
• operation_log.json - подробный журнал операций

🙏 Благодарим за использование ØccultoNG Pro!
Ваше мнение помогает нам улучшать продукт.
"""
        self.display_help_text(help_text)

    def show_help_encryption(self):
        """Показывает подробную инструкцию по использованию вкладки шифрования"""
        help_text = f"""
    🔐 ПОДРОБНОЕ РУКОВОДСТВО ПО ШИФРОВАНИЮ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ОБЩАЯ ИНФОРМАЦИЯ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Вкладка "🔐 Шифрование" предоставляет профессиональные инструменты для
    защиты ваших данных с использованием современных криптографических алгоритмов.

    ОСНОВНЫЕ ВОЗМОЖНОСТИ:
    • Шифрование текста и файлов
    • Дешифрование зашифрованных данных
    • Поддержка 8 современных алгоритмов шифрования
    • Автоматическое определение алгоритма при загрузке
    • Сохранение зашифрованных данных в формате .ongcrypt
    • Подробная документация по каждому алгоритму

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ШИФРОВАНИЕ ДАННЫХ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ШАГ 1: ВЫБОР ТИПА ДАННЫХ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    В левой колонке выберите тип данных для шифрования:

    1️⃣ ТЕКСТ (по умолчанию)
    • Нажмите радиокнопку "Текст"
    • Введите или вставьте текст в поле ввода
    • Используйте кнопки на панели инструментов:
      • 📋 Вставить - вставить из буфера обмена (Ctrl+V)
      • 🗑️ Очистить - очистить поле ввода
      • 📝 Шаблоны - использовать готовые шаблоны текста

    2️⃣ ФАЙЛ
    • Нажмите радиокнопку "Файл"
    • Нажмите кнопку "📂 Выбрать..."
    • Выберите файл любого формата (до 100 МБ)
    • Информация о файле отобразится под полем выбора

    ШАГ 2: ВЫБОР АЛГОРИТМА ШИФРОВАНИЯ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Из выпадающего списка выберите алгоритм шифрования:

    РЕКОМЕНДУЕМЫЕ АЛГОРИТМЫ (высокая безопасность):
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    🟢 AES-256 GCM (рекомендуется по умолчанию)
    • Самый безопасный вариант для большинства задач
    • Встроенная аутентификация данных
    • Высокая скорость на современных процессорах
    • Используется в банковских и военных системах

    🟢 AES-256 CBC
    • Стандартный алгоритм, широко используемый в индустрии
    • Хороший баланс между безопасностью и производительностью
    • Требует надежного пароля

    🟢 ChaCha20-Poly1305
    • Отличный выбор для мобильных устройств
    • Высокая скорость на CPU без аппаратного ускорения AES
    • Используется в TLS 1.3 и современных мессенджерах

    ДРУГИЕ АЛГОРИТМЫ:
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    🟡 AES-256 CTR
    • Потоковый режим, поддерживает параллельную обработку
    • Очень высокая скорость
    • Требует уникального nonce для каждого шифрования

    🟡 AES-256 OFB
    • Устаревший режим, не рекомендуется для новых систем
    • Используйте только для совместимости со старыми системами

    🔴 XOR (ТОЛЬКО ДЛЯ ОБУЧЕНИЯ!)
    • НЕ ОБЕСПЕЧИВАЕТ РЕАЛЬНУЮ БЕЗОПАСНОСТЬ
    • Тривиально взламывается
    • Используйте только для образовательных целей

    🔴 Base64 (НЕ ШИФРОВАНИЕ!)
    • Это просто кодирование, НЕ шифрование
    • Данные легко декодируются без пароля
    • Используйте только для передачи бинарных данных в текстовых протоколах

    ШАГ 3: ВВОД ПАРОЛЯ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Для надежных алгоритмов (AES, ChaCha20) требуется пароль:

    ТРЕБОВАНИЯ К ПАРОЛЮ:
    • Минимум 8 символов (рекомендуется 12+)
    • Используйте смешанные регистры (заглавные и строчные буквы)
    • Добавьте цифры и специальные символы (!@#$%^&*)
    • Избегайте словарных слов и личной информации
    • Используйте уникальный пароль для каждой операции

    ПРИМЕРЫ ХОРОШИХ ПАРОЛЕЙ:
    • J7$mP9#kL2@nQ5
    • BlueDragon42!MountainSky
    • 9T$hK3pL8@wN5vX

    ПРИМЕРЫ ПЛОХИХ ПАРОЛЕЙ:
    • password123 (слишком простой)
    • qwerty (словарное слово)
    • 12345678 (только цифры)
    • admin (слишком короткий)

    ПАНЕЛЬ УПРАВЛЕНИЯ ПАРОЛЕМ:
    • Поле ввода пароля скрывает символы (●●●●●)
    • Чекбокс "Показать" позволяет временно увидеть пароль
    • ВНИМАНИЕ: никогда не показывайте пароль на публике!

    ШАГ 4: ВЫПОЛНЕНИЕ ШИФРОВАНИЯ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Нажмите кнопку "🔐 Зашифровать"

    ЧТО ПРОИСХОДИТ:
    1. Программа проверяет корректность введенных данных
    2. Генерируется случайная "соль" (salt) для защиты от атак по радужным таблицам
    3. Из пароля с помощью PBKDF2-HMAC-SHA256 (600 000 итераций) генерируется 256-битный ключ
    4. Данные шифруются выбранным алгоритмом
    5. Для некоторых алгоритмов генерируется контрольная сумма или тег аутентификации
    6. Результат сериализуется в формат JSON с метаданными

    РЕЗУЛЬТАТ:
    • Зашифрованные данные отображаются в нижнем поле результата
    • Данные представлены в формате JSON с Base64-кодированием бинарных частей
    • Формат включает: алгоритм, версию, временные метки, параметры шифрования

    ШАГ 5: СОХРАНЕНИЕ ЗАШИФРОВАННЫХ ДАННЫХ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Нажмите кнопку "💾 Сохранить"

    ВАРИАНТЫ СОХРАНЕНИЯ:
    1️⃣ Формат .ongcrypt (РЕКОМЕНДУЕТСЯ)
    • Специальный формат ØccultoNG Pro
    • Включает магические байты для идентификации
    • Поддерживает все метаданные и параметры
    • Автоматически распознается при загрузке

    2️⃣ Формат JSON
    • Стандартный текстовый формат
    • Может быть открыт в любом текстовом редакторе
    • Подходит для передачи через текстовые каналы

    ПРИМЕР СОДЕРЖИМОГО ФАЙЛА .ongcrypt:
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    {{
      "algorithm": "aes_256_gcm",
      "version": "1.0",
      "ciphertext": "U2FsdGVkX1+...",
      "salt": "aB3cD4eF5gH6...",
      "nonce": "iJ7kL8mN9oP0...",
      "tag": "qR2sT3uV4wX5...",
      "timestamp": "2026-02-11 14:30:45",
      "format": "occultong_encrypted_v1"
    }}
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ДЕШИФРОВАНИЕ ДАННЫХ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ШАГ 1: ЗАГРУЗКА ЗАШИФРОВАННЫХ ДАННЫХ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    В центральной колонке "🔓 Дешифрование данных":

    СПОСОБ 1: ВСТАВКА ИЗ БУФЕРА ОБМЕНА
    • Скопируйте зашифрованные данные (в формате JSON)
    • Нажмите кнопку "📋 Вставить" на панели инструментов
    • ИЛИ используйте сочетание клавиш Ctrl+V

    СПОСОБ 2: ЗАГРУЗКА ИЗ ФАЙЛА
    • Нажмите кнопку "📂 Загрузить"
    • Выберите файл .ongcrypt или .json
    • Данные автоматически загрузятся в поле ввода

    СПОСОБ 3: РУЧНОЙ ВВОД
    • Скопируйте содержимое файла .ongcrypt
    • Вставьте в поле ввода вручную

    АВТОМАТИЧЕСКОЕ ОПРЕДЕЛЕНИЕ АЛГОРИТМА:
    • Программа автоматически определяет алгоритм из метаданных
    • Информация об алгоритме отображается в документации справа
    • Если формат не распознан - будет показана ошибка

    ШАГ 2: ВВОД ПАРОЛЯ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    • Введите тот же пароль, который использовался для шифрования
    • Используйте чекбокс "Показать" для проверки правильности ввода
    • ВНИМАНИЕ: при неверном пароле дешифрование невозможно!

    ШАГ 3: ВЫПОЛНЕНИЕ ДЕШИФРОВАНИЯ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Нажмите кнопку "🔓 Расшифровать"

    ПРОЦЕСС ДЕШИФРОВАНИЯ:
    1. Программа проверяет формат данных
    2. Извлекает метаданные (алгоритм, параметры)
    3. Восстанавливает ключ из пароля и соли
    4. Проверяет целостность данных (контрольная сумма или тег)
    5. Расшифровывает данные
    6. Отображает результат

    ВОЗМОЖНЫЕ ОШИБКИ:
    • "Неверный пароль" - пароль не совпадает с использованным при шифровании
    • "Поврежденные данные" - файл был изменен после шифрования
    • "Несовместимый алгоритм" - алгоритм не поддерживается текущей версией

    ШАГ 4: РАБОТА С РЕЗУЛЬТАТОМ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Результат отображается в нижнем поле:

    ЕСЛИ РЕЗУЛЬТАТ - ТЕКСТ:
    • Текст отображается в читаемом виде
    • Доступны кнопки:
      • 📋 Копировать - скопировать в буфер обмена
      • 💾 Сохранить - сохранить в файл .txt или .json

    ЕСЛИ РЕЗУЛЬТАТ - БИНАРНЫЕ ДАННЫЕ:
    • Отображается информация о типе файла:
      • Тип данных (изображение, аудио, архив и т.д.)
      • Размер файла
      • Хеш SHA-256 для проверки целостности
    • Доступны кнопки:
      • 💾 Сохранить - сохранить в файл с правильным расширением
      • 🗂 Открыть файл - открыть в приложении по умолчанию
      • 🔑 Копировать хеш - скопировать хеш для проверки

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ПОДРОБНАЯ ДОКУМЕНТАЦИЯ ПО АЛГОРИТМАМ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    В правой колонке отображается подробная документация по выбранному алгоритму:

    ИНФОРМАЦИЯ ВКЛЮЧАЕТ:
    1. Полное название алгоритма
    2. Уровень безопасности (цветовая индикация)
    3. Подробное описание принципа работы
    4. Рекомендуемые сценарии использования
    5. Ограничения и предостережения
    6. Технические детали:
       • Ключевая производная функция (KDF)
       • Размер инициализирующего вектора (IV/nonce)
       • Аутентификация данных
       • Производительность

    ЦВЕТОВАЯ ИНДИКАЦИЯ БЕЗОПАСНОСТИ:
    • ✅ Зеленый - Очень высокий уровень безопасности (AES-256 GCM, ChaCha20-Poly1305)
    • 🟢 Синий - Высокий уровень безопасности (AES-256 CBC/CTR, ChaCha20)
    • 🟡 Желтый - Средний уровень безопасности (AES-256 OFB)
    • ⚠️ Оранжевый - Низкий уровень безопасности
    • ❌ Красный - НЕ БЕЗОПАСЕН (XOR, Base64)

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ПРАКТИЧЕСКИЕ ПРИМЕРЫ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ПРИМЕР 1: ШИФРОВАНИЕ КОНФИДЕНЦИАЛЬНОГО ТЕКСТА
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    1. Выберите тип данных: "Текст"
    2. Введите текст: "Код доступа к серверу: XYZ-789-ABC"
    3. Выберите алгоритм: "AES-256 GCM"
    4. Введите надежный пароль: "S3cur3P@ss!2026"
    5. Нажмите "🔐 Зашифровать"
    6. Сохраните результат в файл "secret.ongcrypt"
    7. Удалите исходный текст из поля ввода

    ПРИМЕР 2: ШИФРОВАНИЕ ФАЙЛА С ПАРОЛЯМИ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    1. Выберите тип данных: "Файл"
    2. Выберите файл: "passwords.xlsx"
    3. Выберите алгоритм: "ChaCha20-Poly1305"
    4. Введите пароль: "MyP@ssw0rdM@n@g3r!2026"
    5. Нажмите "🔐 Зашифровать"
    6. Сохраните в "passwords.ongcrypt"
    7. Храните пароль в надежном менеджере паролей

    ПРИМЕР 3: ДЕШИФРОВАНИЕ ПОЛУЧЕННЫХ ДАННЫХ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    1. Получите файл "message.ongcrypt" от отправителя
    2. Нажмите "📂 Загрузить" и выберите файл
    3. Введите пароль, полученный от отправителя (безопасным каналом!)
    4. Нажмите "🔓 Расшифровать"
    5. Проверьте результат
    6. Скопируйте или сохраните расшифрованный текст

    ПРИМЕР 4: ПЕРЕДАЧА ЗАШИФРОВАННЫХ ДАННЫХ ЧЕРЕЗ EMAIL
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    1. Зашифруйте текст с помощью AES-256 GCM
    2. Скопируйте результат (в формате JSON)
    3. Вставьте в письмо как обычный текст
    4. Отправьте письмо получателю
    5. Отправьте пароль отдельным каналом связи (мессенджер, звонок)
    6. Получатель вставит текст в поле дешифрования и введет пароль

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    СОВЕТЫ ПО БЕЗОПАСНОСТИ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ✅ РЕКОМЕНДУЕТСЯ:
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    1. Используйте только надежные алгоритмы (AES-256 GCM, ChaCha20-Poly1305)
    2. Создавайте уникальные надежные пароли для каждой операции
    3. Храните пароли в специализированных менеджерах паролей
    4. Регулярно меняйте пароли для критически важных данных
    5. Используйте двухфакторную аутентификацию при передаче паролей
    6. Проверяйте целостность расшифрованных данных по хешу
    7. Создавайте резервные копии зашифрованных файлов
    8. Тестируйте процесс дешифрования сразу после шифрования

    ❌ НЕ РЕКОМЕНДУЕТСЯ:
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    1. Использовать простые или повторяющиеся пароли
    2. Передавать пароль тем же каналом, что и зашифрованные данные
    3. Использовать алгоритмы XOR и Base64 для защиты реальных данных
    4. Хранить пароли в открытом виде на компьютере
    5. Использовать один пароль для разных наборов данных
    6. Забывать проверять результат дешифрования
    7. Использовать устаревшие алгоритмы (AES-OFB) для новых данных
    8. Игнорировать предупреждения о низком уровне безопасности

    ⚠️ КРИТИЧЕСКИЕ ПРЕДУПРЕЖДЕНИЯ:
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    • При потере пароля восстановление данных НЕВОЗМОЖНО!
    • Никогда не используйте XOR для защиты конфиденциальных данных
    • Base64 - это кодирование, НЕ шифрование
    • Даже самый надежный алгоритм бесполезен при слабом пароле
    • Всегда проверяйте целостность расшифрованных данных

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    РЕШЕНИЕ ПРОБЛЕМ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ПРОБЛЕМА: "Неверный пароль"
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    РЕШЕНИЕ:
    1. Проверьте раскладку клавиатуры (русская/английская)
    2. Проверьте регистр символов (Caps Lock)
    3. Проверьте наличие пробелов в начале или конце пароля
    4. Убедитесь, что используете правильный пароль
    5. Если пароль утерян - данные восстановить невозможно

    ПРОБЛЕМА: "Поврежденные данные"
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    РЕШЕНИЕ:
    1. Проверьте, не был ли файл изменен после шифрования
    2. Убедитесь, что файл загружен полностью (проверьте размер)
    3. Попробуйте загрузить файл заново
    4. Проверьте контрольную сумму файла (если доступна)

    ПРОБЛЕМА: "Несовместимый алгоритм"
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    РЕШЕНИЕ:
    1. Убедитесь, что используете последнюю версию программы
    2. Проверьте формат файла (должен быть .ongcrypt или JSON)
    3. Если файл создан в другой программе - конвертируйте формат

    ПРОБЛЕМА: "Данные слишком большие"
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    РЕШЕНИЕ:
    1. Разбейте большой файл на части поменьше
    2. Используйте архиватор для сжатия перед шифрованием
    3. Для очень больших файлов используйте специализированные инструменты

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ГОРЯЧИЕ КЛАВИШИ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    • Ctrl+K - Переключиться на вкладку шифрования
    • Ctrl+V - Вставить данные в поле шифрования/дешифрования
    • Ctrl+C - Скопировать результат дешифрования
    • Ctrl+S - Сохранить результат
    • Ctrl+E - Начать дешифрование
    • Enter - Выполнить шифрование (когда фокус на кнопке)

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ЧАСТО ЗАДАВАЕМЫЕ ВОПРОСЫ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ❓ Можно ли восстановить данные без пароля?
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    НЕТ. Современные алгоритмы шифрования (AES-256, ChaCha20) криптографически
    стойкие. Без правильного пароля восстановление данных вычислительно невозможно,
    даже с использованием суперкомпьютеров.

    ❓ Какой алгоритм самый безопасный?
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    На текущий момент наиболее безопасными являются:
    • AES-256 GCM - для большинства задач
    • ChaCha20-Poly1305 - для мобильных устройств и систем без аппаратного ускорения AES

    Оба алгоритма обеспечивают 256-битный уровень безопасности и встроенную
    аутентификацию данных.

    ❓ Можно ли использовать один пароль для нескольких файлов?
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    ТЕОРЕТИЧЕСКИ можно, но это снижает безопасность. Рекомендуется использовать
    уникальный пароль для каждого набора данных. Если нужно зашифровать много файлов,
    используйте менеджер паролей для генерации и хранения уникальных паролей.

    ❓ Что такое "соль" (salt) и зачем она нужна?
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Соль - это случайные данные, добавляемые к паролю перед генерацией ключа.
    Она предотвращает атаки по радужным таблицам и гарантирует, что даже при
    использовании одинаковых паролей будут сгенерированы разные ключи.

    ❓ Почему нужен такой сложный пароль?
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Длина и сложность пароля напрямую влияют на время, необходимое для взлома
    методом перебора (brute force). Пароль из 8 случайных символов может быть
    взломан за часы/дни, а пароль из 12+ символов со смешанными регистрами,
    цифрами и символами - за миллионы лет.

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ТЕХНИЧЕСКИЕ ДЕТАЛИ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ИСПОЛЬЗУЕМЫЕ СТАНДАРТЫ:
    • Криптография: библиотека `cryptography` (Python)
    • Алгоритмы: реализации соответствуют стандартам NIST и IETF
    • KDF: PBKDF2-HMAC-SHA256 с 600 000 итераций
    • Формат: собственный формат с поддержкой версионирования

    СИЛА КЛЮЧЕЙ:
    • AES-256: 256-битный ключ (2^256 возможных комбинаций)
    • ChaCha20: 256-битный ключ
    • Соль: 128 бит случайных данных

    ЗАЩИТА ОТ АТАК:
    • Атаки по времени: защищено сравнением через secrets.compare_digest()
    • Атаки по памяти: ключи очищаются после использования
    • Атаки по радужным таблицам: защищено использованием соли
    • Атаки повторного воспроизведения: защищено использованием nonce/IV

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    ЗАКЛЮЧЕНИЕ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Вкладка шифрования предоставляет профессиональные инструменты для защиты
    ваших данных. Следуя рекомендациям из этого руководства, вы сможете
    обеспечить высокий уровень безопасности вашей информации.

    ПОМНИТЕ:
    • Безопасность = Надежный алгоритм + Надежный пароль + Правильное использование
    • Никогда не экономьте на безопасности паролей
    • Регулярно тестируйте процесс дешифрования
    • Храните пароли отдельно от зашифрованных данных

    Успешного шифрования! 🔐
    """
        self.display_help_text(help_text)

    def show_help_ib_tools(self):
        """Показывает подробную документацию по инструментам ИБ"""
        help_text = f"""
    🛡️ ИНСТРУМЕНТЫ ИНФОРМАЦИОННОЙ БЕЗОПАСНОСТИ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    📋 ОБЗОР ВКЛАДКИ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Вкладка "🛡️ Инструменты ИБ" содержит профессиональный набор из 13 утилит
    для специалистов по информационной безопасности, цифровой криминалистики,
    анализа вредоносного ПО и расследования инцидентов.

    ✨ КЛЮЧЕВЫЕ ОСОБЕННОСТИ:
    • Все инструменты работают ОФФЛАЙН - данные не покидают ваш компьютер
    • Поддержка пакетной обработки для массового анализа
    • Экспорт результатов в JSON/CSV/TXT для отчётности
    • Кэширование результатов для ускорения повторных операций
    • Интуитивный интерфейс с группировкой по категориям

    🗂️ ГРУППЫ ИНСТРУМЕНТОВ:
    ┌────────────────────────────────────────────────────────────┐
    │ 🔐 Криптография          │ 🔬 Анализ файлов               
    │ • Хеш-калькулятор        │ • Валидатор сигнатур          
    │ • Генератор паролей      │ • Анализ энтропии             
    │ • Генератор UUID/GUID    │ • Извлечение строк            
    │                               │ • PE-анализатор               
    │                               │ • Архив-анализатор            
    ├────────────────────────────────────────────────────────────┤
    │ 🔄 Данные и кодирование  │ 🌐 Сетевые инструменты        
    │ • Кодировщик             │ • IP/Domain валидатор         
    │ • Метаданные             │ • Стеганоанализ               
    │ • Конвертер времени      │                               
    └────────────────────────────────────────────────────────────┘

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    🔐 ГРУППА 1: КРИПТОГРАФИЯ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    1.1 🔐 ХЕШ-КАЛЬКУЛЯТОР (HASH CALCULATOR)
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    НАЗНАЧЕНИЕ:
    • Расчёт криптографических хешей для файлов и текста
    • Проверка целостности данных (контрольные суммы)
    • Верификация скачанных файлов по опубликованным хешам
    • Подготовка данных для цифровых подписей и блокчейна

    ПОДДЕРЖИВАЕМЫЕ АЛГОРИТМЫ (11 шт.):
    ┌─────────────┬─────────┬──────────────┬─────────────────────────┐
    │ Алгоритм    │ Размер  │ Стойкость    │ Применение              
    ├─────────────┼─────────┼──────────────┼─────────────────────────┤
    │ MD5         │ 128 бит │ ⚠️ Низкая   │ Быстрая проверка        
    │ SHA-1       │ 160 бит │ ⚠️ Средняя  │ Совместимость           
    │ SHA-224     │ 224 бит │ ✅ Высокая  │ Цифровые подписи        
    │ SHA-256     │ 256 бит │ ✅✅ Очень  │ РЕКОМЕНДУЕМЫЙ СТАНДАРТ 
    │ SHA-384     │ 384 бит │ ✅✅ Очень  │ Критические данные      
    │ SHA-512     │ 512 бит │ ✅✅✅ Макс │ Долгосрочное хранение  
    │ SHA3-256    │ 256 бит │ ✅✅ Очень  │ Новые стандарты         
    │ SHA3-512    │ 512 бит │ ✅✅✅ Макс │ Будущие стандарты       
    │ BLAKE2b     │ 512 бит │ ✅✅ Очень  │ Высокая скорость        
    │ BLAKE2s     │ 256 бит │ ✅✅ Очень  │ Мобильные устройства    
    │ RIPEMD-160  │ 160 бит │ ✅ Высокая  │ Блокчейн-системы        
    └─────────────┴─────────┴──────────────┴─────────────────────────┘

    КАК ИСПОЛЬЗОВАТЬ:
    1️⃣ Хеширование файлов:
       • Нажмите "📂 Добавить файлы" или "📁 Добавить папку"
       • Выберите нужные алгоритмы (по умолчанию: MD5, SHA-256, SHA-512)
       • Нажмите "🚀 Рассчитать хеши"
       • Результаты отобразятся в таблице с возможностью копирования

    2️⃣ Хеширование текста:
       • Введите текст в поле или вставьте из буфера (Ctrl+V)
       • Хеш-суммы рассчитаются автоматически при изменении
       • Используйте "⚖️ Сравнение с эталоном" для верификации

    3️⃣ Работа с результатами:
       • 📋 Копировать выбранное - один хеш в буфер
       • 📋 Копировать всё - все алгоритмы в формате списка
       • 📤 Экспорт - сохранение в JSON/CSV/TXT
       • 📚 История - просмотр последних 1000 операций

    🎯 ПРАКТИЧЕСКИЕ СЦЕНАРИИ:
    ✅ Верификация ПО:
       1. Скачайте файл и SHA-256 хеш с официального сайта
       2. Рассчитайте хеш локально
       3. Сравните через поле "Сравнение с эталоном"
       4. Статус "✅ СОВПАДЕНИЕ" подтверждает целостность

    ✅ Криминалистический анализ:
       1. Создайте хеш файла-доказательства (SHA-256 + SHA-512)
       2. Зафиксируйте хеш в протоколе с датой и подписью
       3. Любое изменение файла изменит хеш - это будет доказательством

    ✅ Пакетная проверка:
       1. Добавьте папку с файлами для анализа
       2. Программа рекурсивно обработает все файлы
       3. Экспортируйте отчёт для аудита

    ⚠️ КРИТИЧЕСКИЕ ПРЕДУПРЕЖДЕНИЯ:
    • MD5 и SHA-1 НЕ подходят для криптографической защиты!
    • Хеш зависит от КАЖДОГО бита - даже пробел изменит результат
    • Сохраняйте хеши отдельно от файлов для безопасности

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    1.2 🔑 ГЕНЕРАТОР ПАРОЛЕЙ (PASSWORD GENERATOR)
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    НАЗНАЧЕНИЕ:
    • Создание криптостойких случайных паролей
    • Генерация ключей для шифрования и аутентификации
    • Создание passphrase для мнемонического запоминания
    • Оценка стойкости существующих паролей

    ТИПЫ ГЕНЕРАЦИИ:
    ┌─────────────────┬────────────────────────────────────────┐
    │ Тип             │ Описание                               │
    ├─────────────────┼────────────────────────────────────────┤
    │ 🎲 Случайный    │ Полный контроль над набором символов  
    │ 🔤 Passphrase   │ Словосочетания для лёгкого запоминания
    │ 🔢 PIN-код      │ Цифровые коды для устройств           
    │ 🎨 XKCD-стиль   │ Запоминаемые фразы с элементами       
    └─────────────────┴────────────────────────────────────────┘

    ПАРАМЕТРЫ СЛУЧАЙНОГО ПАРОЛЯ:
    📏 Длина: 8–128 символов (рекомендуется 16+)
    🔤 Наборы символов:
       ☑ A-Z (26 заглавных)
       ☑ a-z (26 строчных)
       ☑ 0-9 (10 цифр)
       ☑ !@#$%^&* (32 спецсимвола)
       ☑ Пользовательские символы

    ⚙️ Дополнительные опции:
       ☐ ❌ Без похожих (l,1,I,O,0) - для ручного ввода

    ПАРАМЕТРЫ PASSPHRASE:
    • Количество слов: 3–10 (рекомендуется 4–6)
    • Язык: русский / английский / смешанный
    • Разделитель: -, _, ., пробел или любой символ

    🔐 ИНДИКАТОР СТОЙКОСТИ:
    После генерации отображается:
    ┌────────────────┬─────────────┬────────────────────────┐
    │ Энтропия       │ Оценка      │ Рекомендация           │
    ├────────────────┼─────────────┼────────────────────────┤
    │ < 40 бит       │ 🔴 Слабый  │ Не использовать         
    │ 40–60 бит      │ 🟡 Средний │ Для второстепенных     
    │ 60–80 бит      │ 🟢 Хороший │ Для важных аккаунтов   
    │ > 80 бит       │ ✅✅ Отличный│ Для шифрования/ключей 
    └────────────────┴─────────────┴────────────────────────┘

    🧮 РАСЧЁТ ЭНТРОПИИ:
    Энтропия = длина × log₂(размер_алфавита)

    Примеры:
    • 16 символов, алфавит 94 знака:
      16 × log₂(94) ≈ 16 × 6.55 ≈ 105 бит ✅
    • 8 цифр (только 0-9):
      8 × log₂(10) ≈ 8 × 3.32 ≈ 27 бит ❌

    🎯 ПРАКТИЧЕСКИЕ СЦЕНАРИИ:
    ✅ Пароль для менеджера паролей:
       • Тип: Случайный, длина: 32, все наборы
       • Энтропия: ~200 бит - максимальная защита

    ✅ Ключ для AES-256:
       • Тип: Случайный, длина: 64, только hex-символы
       • Результат: 256-битный ключ в hex-формате

    ✅ Запоминаемый пароль:
       • Тип: Passphrase, 5 слов, русский язык, разделитель "-"
       • Пример: "гора-река-звезда-ключ-мечта"
       • Энтропия: ~65 бит - хороший баланс

    ⚠️ КРИТИЧЕСКИЕ ПРАВИЛА:
    • Никогда не используйте сгенерированные пароли повторно!
    • Не сохраняйте пароли в открытом виде
    • Используйте менеджер паролей (KeePass, Bitwarden)
    • Включайте двухфакторную аутентификацию

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    1.3 🆔 ГЕНЕРАТОР UUID/GUID
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    НАЗНАЧЕНИЕ:
    • Создание уникальных идентификаторов по стандарту RFC 4122
    • Генерация ID для баз данных, сессий, транзакций
    • Поддержка всех версий UUID (1, 3, 4, 5)

    ВЕРСИИ UUID:
    ┌───────┬────────────────────────────────────────────┐
    │ Версия│ Описание                                   │
    ├───────┼────────────────────────────────────────────┤
    │ v1    │ На основе времени + MAC-адреса            
    │ v3    │ На основе MD5 + namespace + name          
    │ v4    │ Криптографически случайный (РЕКОМЕНДУЕТСЯ)
    │ v5    │ На основе SHA-1 + namespace + name        
    └───────┴────────────────────────────────────────────┘

    НАСТРОЙКИ:
    • Namespace для v3/v5: DNS, URL, OID, X500
    • Name: произвольная строка для детерминированной генерации
    • Количество: 1–100 UUID за одну операцию
    • Формат вывода: с/без '{"{}"}', URN, верхний/нижний регистр

    ПРИМЕРЫ ВЫВОДА:
    • Стандарт: 550e8400-e29b-41d4-a716-446655440000
    • Без скобок: 550e8400e29b41d4a716446655440000
    • URN: urn:uuid:550e8400-e29b-41d4-a716-446655440000
    • Верхний регистр: 550E8400-E29B-41D4-A716-446655440000

    🎯 ПРИМЕНЕНИЕ:
    ✅ Уникальные ID в БД: UUID v4 для первичных ключей
    ✅ Идентификаторы сессий: UUID v4 для токенов
    ✅ Детерминированные ID: UUID v5 для хеширования имён

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    🔬 ГРУППА 2: АНАЛИЗ ФАЙЛОВ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    2.1 🕵️ ВАЛИДАТОР СИГНАТУР (FILE SIGNATURE VALIDATOR)
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    НАЗНАЧЕНИЕ:
    • Проверка соответствия расширения файла реальному содержимому
    • Выявление маскировки исполняемых файлов (.exe → .jpg)
    • Обнаружение внедрённых файлов (carving)
    • Проверка целостности структуры файла

    БАЗА СИГНАТУР: 100+ форматов
    • Изображения: PNG, JPEG, GIF, BMP, WebP, RAW-форматы
    • Документы: PDF, DOC/DOCX, XLS/XLSX, PPT/PPTX, RTF, ODF
    • Архивы: ZIP, RAR, 7z, GZ, BZ2, XZ, TAR, ISO, DMG
    • Исполняемые: EXE, DLL, ELF, Mach-O, Java class/jar
    • Аудио/Видео: WAV, MP3, FLAC, MP4, MKV, AVI, WebM
    • Базы данных: SQLite, MDB, MySQL, FileMaker
    • Шифрованные: GPG, PGP, VeraCrypt, BitLocker

    КАК РАБОТАЕТ:
    1️⃣ Чтение заголовка (первые 512 байт)
    2️⃣ Сравнение с базой магических байтов
    3️⃣ Определение типа, MIME, расширения
    4️⃣ Сравнение с расширением имени файла
    5️⃣ Формирование отчёта со статусом

    🔍 ГЛУБОКИЙ АНАЛИЗ (CARVING):
    При включённой опции программа ищет:
    • Внедрённые файлы внутри контейнера
    • Скрытые исполняемые в изображениях
    • Дополнительные сигнатуры после основной

    🏗️ ПРОВЕРКА СТРУКТУРЫ:
    • Минимальный размер для формата
    • Наличие конечных маркеров (JPEG, ZIP)
    • Целостность заголовков

    🎯 ПРАКТИЧЕСКИЕ СЦЕНАРИИ:
    ✅ Расследование фишинга:
       • Файл "отчёт.jpg" имеет сигнатуру MZ → это EXE!
       • Вывод: не открывать, отправить в песочницу

    ✅ Аудит вложений email:
       • Массовая проверка файлов на подмену расширений
       • Автоматическая изоляция подозрительных объектов

    ✅ Верификация архивов:
       • "документ.zip" имеет сигнатуру RAR
       • Возможно повреждение или переименование

    ⚠️ ОГРАНИЧЕНИЯ:
    • Проверяются только первые байты - полиморфные файлы
    • Текстовые файлы не имеют уникальных сигнатур
    • Некоторые форматы имеют вариативные заголовки

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    2.2 📊 АНАЛИЗ ЭНТРОПИИ (ENTROPY ANALYZER)
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    НАЗНАЧЕНИЕ:
    • Обнаружение зашифрованных или сжатых данных в файлах
    • Выявление стеганографических контейнеров
    • Анализ случайности данных для криминалистики

    ТЕОРИЯ:
    Энтропия Шеннона измеряет степень неопределённости/случайности:
    • Низкая (< 3.0 бит/байт): текст, код, структурированные данные
    • Средняя (3.0–6.0): смешанные данные, сжатие
    • Высокая (6.0–7.5): сильное сжатие, возможно шифрование
    • Очень высокая (> 7.5): шифрование, случайные данные

    НАСТРОЙКИ:
    • Размер блока: 256–65536 байт (по умолчанию 1024)
    • Меньший блок = детальнее, но медленнее

    РЕЗУЛЬТАТЫ:
    📊 Общая энтропия файла в бит/байт
    🎨 Графическое отображение энтропии по блокам
    📋 Таблица с оценкой каждого блока
    🔍 Цветовая индикация: 🟢🟡🟠🔴

    🎯 ПРАКТИЧЕСКИЕ СЦЕНАРИИ:
    ✅ Обнаружение шифрования:
       • Файл "image.png" имеет энтропию 7.9 бит/байт
       • Вывод: вероятно, зашифрован или содержит стеганографию

    ✅ Анализ вредоносного ПО:
       • Секция .rsrc имеет аномально высокую энтропию
       • Возможное наличие зашифрованного пейлоада

    ✅ Проверка стеганографии:
       • LSB-плоскость изображения имеет энтропию ~1.0
       • Если энтропия LSB близка к 1.0 - возможно скрытие данных

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    2.3 🔤 ИЗВЛЕЧЕНИЕ СТРОК (STRING EXTRACTOR)
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    НАЗНАЧЕНИЕ:
    • Поиск читаемого текста в бинарных файлах
    • Анализ дампов памяти, сетевого трафика, исполняемых файлов
    • Поиск URL, путей, ключей, паролей в raw-данных

    ПАРАМЕТРЫ ПОИСКА:
    📏 Минимальная длина: 2–100 символов (по умолчанию 4)
    🔤 Кодировки:
       ☑ ASCII (0x20–0x7E) - базовый латинский текст
       ☑ UTF-16 LE - Windows-строки, PE-файлы
       ☑ UTF-8 - современный мультиязычный текст

    🔍 Фильтр regex:
       • Поддержка регулярных выражений Python
       • Примеры: https?://\\S+, [A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\\.[A-Z|a-z]{2,}

    РЕЗУЛЬТАТЫ:
    ┌─────────────┬─────────────┬────────────┐
    │ Смещение    │ Строка      │ Длина      
    ├─────────────┼─────────────┼────────────┤
    │ 0x00001A40  │ C:\\Windows │ 11         
    │ 0x00002F10  │ admin       │ 5          
    └─────────────┴─────────────┴────────────┘

    🎯 ПРАКТИЧЕСКИЕ СЦЕНАРИИ:
    ✅ Анализ вредоносного EXE:
       • Извлечены URL C2-серверов, пути реестра, имена API
       • Помогает в IOC-составлении

    ✅ Восстановление данных:
       • Поиск текстов в повреждённых файлах
       • Извлечение фрагментов документов

    ✅ Сетевой анализ:
       • Поиск HTTP-заголовков в PCAP-дампах
       • Выявление передаваемых учётных данных

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    2.4 💾 PE-АНАЛИЗАТОР (PE ANALYZER)
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    НАЗНАЧЕНИЕ:
    • Анализ заголовков исполняемых файлов Windows (EXE, DLL, SYS)
    • Извлечение информации о компиляции, импортах, секциях
    • Базовая реверс-инженерия без внешних зависимостей

    АНАЛИЗИРУЕМЫЕ ДАННЫЕ:
    📋 DOS-заголовок:
       • Сигнатура MZ, PE offset

    📋 PE-заголовок:
       • Сигнатура PE\\0\\0, машина (x86/x64/ARM)
       • Количество секций, timestamp

    📋 COFF-заголовок:
       • Характеристики, размер опционального заголовка

    📋 Optional Header:
       • Magic (PE32/PE32+), entry point
       • Image base, section alignment

    📋 Секции:
       • Имя (.text, .data, .rsrc, .reloc)
       • Virtual/Raw size, Virtual/Raw address
       • Характеристика (execute/read/write)

    🎯 ПРАКТИЧЕСКИЕ СЦЕНАРИИ:
    ✅ Быстрый анализ подозрительного EXE:
       • Проверка timestamp на аномалии
       • Выявление упаковщиков по секциям
       • Поиск подозрительных импортов

    ✅ Верификация легитимности:
       • Сравнение характеристик с известными образцами
       • Проверка цифровых подписей (базовая)

    ✅ Обучение реверс-инженерии:
       • Визуализация структуры PE-файла
       • Понимание компоновки исполняемых

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    2.5 📦 АРХИВ-АНАЛИЗАТОР (ARCHIVE ANALYZER)
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    НАЗНАЧЕНИЕ:
    • Просмотр содержимого архивов БЕЗ распаковки
    • Проверка архивов на наличие подозрительных файлов
    • Анализ структуры и сжатия

    ПОДДЕРЖИВАЕМЫЕ ФОРМАТЫ:
    • ZIP - полный список файлов, сжатие, даты
    • TAR/TAR.GZ/TAR.BZ2 - список с метаданными
    • 7z, RAR - базовый просмотр (зависит от библиотек)

    РЕЗУЛЬТАТЫ:
    ┌─────────────────┬─────────┬─────────┬────────────┐
    │ Имя файла       │ Размер  │ Сжатие  │ Дата       
    ├─────────────────┼─────────┼─────────┼────────────┤
    │ document.pdf    │ 1.2 MB  │ 85%     │ 2024-01-15 
    │ config.ini      │ 2 KB    │ 10%     │ 2024-01-10 
    └─────────────────┴─────────┴─────────┴────────────┘

    🎯 ПРАКТИЧЕСКИЕ СЦЕНАРИИ:
    ✅ Безопасный аудит вложений:
       • Проверка ZIP из email без риска исполнения
       • Выявление EXE/JScript внутри архивов

    ✅ Анализ вредоносных архивов:
       • Поиск файлов с подменёнными расширениями
       • Выявление архивов-бомб (малый размер → огромный контент)

    ✅ Документирование:
       • Экспорт списка файлов для отчётности
       • Сравнение с ожидаемым содержимым

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    🔄 ГРУППА 3: ДАННЫЕ И КОДИРОВАНИЕ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    3.1 🔣 КОДИРОВЩИК (ENCODING CONVERTER)
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    НАЗНАЧЕНИЕ:
    • Конвертация между различными кодировками данных
    • Подготовка данных для API, логов, сетевого анализа
    • Декодирование obfuscated-строк

    ПОДДЕРЖИВАЕМЫЕ ПРЕОБРАЗОВАНИЯ (14 шт.):
    ┌────────────────────┬────────────────────────────┐
    │ Кодировка          │ Применение                 
    ├────────────────────┼────────────────────────────┤
    │ Base64 ↔           │ JSON, email, URL-передача  
    │ Base32 ↔           │ OTP-токены, DNS-имена      
    │ Base85/ASCII85 ↔   │ PDF, PostScript            
    │ Hex ↔              │ Дампы памяти, сетевые пакеты
    │ URL ↔              │ HTTP-параметры, формы      
    │ HTML ↔             │ Веб-контент, XSS-анализ    
    │ Unicode Escape ↔   │ JavaScript, Python-строки  
    └────────────────────┴────────────────────────────┘

    🎯 ПРАКТИЧЕСКИЕ СЦЕНАРИИ:
    ✅ Декодирование из логов:
       • Base64: "U2VjcmV0" → "Secret"
       • URL: "%D0%BF%D1%80%D0%B8%D0%B2%D0%B5%D1%82" → "привет"

    ✅ Подготовка API-запросов:
       • Бинарные данные → Base64 для JSON-тела
       • Спецсимволы → URL-encoding для параметров

    ✅ Анализ вредоносных скриптов:
       • Декодирование obfuscated JavaScript
       • Раскрытие скрытых payload-строк

    ⚠️ ВАЖНО:
    • Кодирование ≠ шифрование! Base64 легко декодируется
    • Проверяйте исходную кодировку перед декодированием
    • Некорректные данные вызовут ошибку - используйте try/except

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    3.2 🔍 МЕТАДАННЫЕ (METADATA EXTRACTOR)
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    НАЗНАЧЕНИЕ:
    • Извлечение скрытой информации из файлов
    • Криминалистический анализ цифрового следа
    • Проверка подлинности и авторства

    ПОДДЕРЖИВАЕМЫЕ ФОРМАТЫ:
    🖼️ Изображения (PNG/JPG/BMP/TIFF):
       • EXIF: камера, настройки, GPS, дата съёмки
       • IPTC: автор, права, описание, категории
       • XMP: история редактирования, Adobe-метаданные

    🎵 Аудио (WAV/MP3/FLAC):
       • Технические: частота, каналы, длительность
       • ID3-теги: исполнитель, альбом, жанр, год

    📄 Документы (PDF/DOCX/XLSX/PPTX):
       • Автор, заголовок, тема, ключевые слова
       • Дата создания/изменения, программа-создатель
       • История версий, комментарии

    🗂️ Группы метаданных в интерфейсе:
       📁 Файл - базовая информация (имя, размер, даты)
       🖼️ Изображение - размеры, режим, формат
       📷 EXIF - данные камеры, GPS, настройки
       🏷️ IPTC - авторские права, описание
       📄 XMP - расширенные метаданные, история
       🎵 Аудио - параметры звука, длительность
       📕 PDF/Office - автор, заголовок, программа
       🌍 GPS - координаты, высота, направление

    🎯 ПРАКТИЧЕСКИЕ СЦЕНАРИИ:
    ✅ Криминалистический анализ:
       • GPS: 55.751244, 37.618423 → Москва, Кремль
       • EXIF: iPhone 12, 14:32, 15.03.2024
       • Вывод: подтверждение времени и места

    ✅ Проверка подлинности документа:
       • PDF создан в Adobe Acrobat Pro
       • Модифицирован через 2 часа после создания
       • Автор отличается от отправителя → требует проверки

    ✅ Выявление сокрытия данных:
       • EXIF стёрт намеренно - признак манипуляции
       • XMP-история показывает 5 версий редактирования
       • IPTC указывает на коммерческое использование

    🔧 ФИЛЬТРАЦИЯ И ЭКСПОРТ:
    • 🔎 Поиск по ключам и значениям
    • ☑ Показать/скрыть пустые поля
    • 📋 Копировать в буфер
    • 📤 Экспорт в JSON/CSV/TXT для отчётности

    ⚠️ ВАЖНО:
    • Метаданные могут быть удалены или подделаны
    • Отсутствие метаданных ≠ отсутствие информации
    • Некоторые программы автоматически очищают метаданные

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    3.3 ⏱️ КОНВЕРТЕР ВРЕМЕНИ UNIX
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    НАЗНАЧЕНИЕ:
    • Конвертация между Unix timestamp и human-readable датой
    • Анализ временных меток в логах, файлах, метаданных
    • Работа с часовыми поясами

    ФУНКЦИОНАЛ:
    🔄 Unix → DateTime:
       • Ввод: 1709740800
       • Вывод: 2024-03-06 12:00:00 UTC (среда, 6 марта 2024)

    🔄 DateTime → Unix:
       • Ввод: 2024-03-06 12:00:00
       • Вывод: 1709740800

    🌍 Часовые пояса:
       • UTC, Europe/Moscow, Europe/London
       • America/New_York, Asia/Tokyo и др.

    🎯 ПРИМЕНЕНИЕ:
    ✅ Анализ логов:
       • Конвертация timestamp из syslog, Apache, Windows Event Log
       • Синхронизация событий из разных источников

    ✅ Криминалистика:
       • Проверка временных меток файлов на аномалии
       • Сравнение времени создания/изменения

    ✅ Отладка:
       • Быстрая проверка временных расчётов в коде
       • Конвертация для отладки API с timestamp

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    🌐 ГРУППА 4: СЕТЕВЫЕ ИНСТРУМЕНТЫ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━

    4.1 🌐 IP/DOMAIN ИНСТРУМЕНТЫ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    НАЗНАЧЕНИЕ:
    • Валидация IP-адресов и доменных имён
    • Конвертация между форматами IP
    • Базовый анализ сетевых индикаторов

    IP-ВАЛИДАЦИЯ:
    ✅ IPv4:
       • Проверка формата: xxx.xxx.xxx.xxx
       • Проверка диапазона октетов: 0–255
       • Определение класса: A/B/C/D/E
       • Выявление приватных адресов (RFC 1918)

    ✅ IPv6:
       • Проверка формата: xxxx:xxxx:...:xxxx
       • Поддержка сокращённой записи (::)

    🔄 КОНВЕРТАЦИЯ ФОРМАТОВ IPv4:
    ┌─────────────────┬────────────────────────────┐
    │ Формат          │ Пример                     
    ├─────────────────┼────────────────────────────┤
    │ Decimal         │ 3232235777                 
    │ Hex             │ C0.A8.01.01                
    │ Binary          │ 11000000.10101000.00000001 
    └─────────────────┴────────────────────────────┘

    DOMAIN-ВАЛИДАЦИЯ:
    ✅ Проверка формата домена:
       • Соответствие RFC 1035
       • Допустимые символы: a-z, 0-9, дефис
       • Проверка TLD (top-level domain)

    ✅ Анализ структуры:
       • Количество уровней: example.com (2), sub.example.com (3)
       • Длина: общее количество символов
       • Выделение TLD: .com, .ru, .org

    🎯 ПРИМЕНЕНИЕ:
    ✅ Фильтрация IOC:
       • Валидация IP из threat intelligence feeds
       • Отсев некорректных индикаторов

    ✅ Подготовка правил:
       • Конвертация IP для firewall-правил
       • Форматирование для SIEM-систем

    ✅ Обучение:
       • Понимание структуры IP-адресов
       • Практика с различными форматами

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    4.2 🔎 СТЕГАНОАНАЛИЗ (STEGANALYSIS)
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    НАЗНАЧЕНИЕ:
    • Обнаружение скрытых данных в изображениях
    • Выявление стеганографических контейнеров
    • Базовый анализ LSB-методов

    МЕТОДЫ АНАЛИЗА:
    📊 Chi-Square анализ:
       • Статистическая проверка распределения пар значений
       • P-value < 0.05 → возможное наличие скрытых данных
       • Эффективен против LSB-стеганографии

    📊 RS-анализ (Regular-Singular):
       • Анализ регулярных и сингулярных групп пикселей
       • Разница R+M и R-M > 0.05 → возможна LSB-модификация
       • Устойчив к простым методам сокрытия

    👁️ Визуальный анализ LSB:
       • Извлечение младшего бит-плана
       • Расчёт энтропии LSB-плоскости
       • Энтропия ~1.0 → случайные данные (возможно шифрование)

    📈 Гистограмма:
       • Визуализация распределения значений пикселей
       • Выявление аномалий в частотном распределении

    🎯 ПРАКТИЧЕСКИЕ СЦЕНАРИИ:
    ✅ Расследование утечек:
       • Подозрительное изображение с аномальной энтропией LSB
       • Chi-Square показывает p-value = 0.001
       • Вывод: вероятно, содержит скрытые данные

    ✅ Проверка артефактов:
       • Изображение из переписки с неизвестным
       • RS-анализ показывает асимметрию
       • Требуется углублённый анализ

    ✅ Обучение стеганографии:
       • Демонстрация уязвимостей LSB-методов
       • Понимание принципов обнаружения

    ⚠️ ОГРАНИЧЕНИЯ:
    • Эффективен преимущественно против LSB-методов
    • Современные адаптивные методы могут обходить детекцию
    • Для глубокого анализа требуются специализированные инструменты

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    🔐 ОБЩИЕ РЕКОМЕНДАЦИИ ПО БЕЗОПАСНОСТИ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    ✅ РЕКОМЕНДУЕТСЯ:
    • Работать с копиями файлов, а не оригиналами
    • Документировать все операции с метаданными и хешами
    • Использовать SHA-256/SHA-512 для критических данных
    • Хранить пароли в менеджере, а не в текстовых файлах
    • Регулярно обновлять базу сигнатур и программу

    ❌ НЕ РЕКОМЕНДУЕТСЯ:
    • Использовать MD5/SHA-1 для криптографической защиты
    • Открывать файлы с несовпадающими сигнатурами без проверки
    • Передавать пароли тем же каналом, что и данные
    • Игнорировать предупреждения о низкой энтропии паролей
    • Использовать инструменты в коммерческих целях без лицензии

    📊 ДОКУМЕНТИРОВАНИЕ:
    • Экспортируйте результаты в JSON/CSV для отчётности
    • Фиксируйте дату, время и хеши исходных файлов
    • Сохраняйте протоколы анализа для аудита

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    ❓ ЧАСТО ЗАДАВАЕМЫЕ ВОПРОСЫ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    ❓ Почему хеш файла не совпадает с опубликованным?
       • Файл мог быть изменён при скачивании
       • Проверьте целостность загрузки (повторите скачивание)
       • Убедитесь, что сравниваете хеши одного алгоритма
       • Проверьте кодировку (текст с пробелами даёт другой хеш)

    ❓ Можно ли восстановить удалённые метаданные?
       • Нет, если метаданные физически удалены из файла
       • Но можно найти следы в резервных копиях, кэше, логах
       • Используйте специализированные инструменты для глубокого анализа

    ❓ Почему генератор не предлагает кириллицу?
       • Латинские символы обеспечивают лучшую совместимость
       • Кириллица может вызвать проблемы в некоторых системах
       • При необходимости добавьте кириллицу в "Доп. символы"

    ❓ Как проверить файл, которого нет в базе сигнатур?
       • Используйте hex-редактор для ручного анализа заголовка
       • Сравните с документацией формата файла
       • Отправьте запрос на добавление сигнатуры разработчикам

    ❓ Почему энтропия высокая, но файл не зашифрован?
       • Высокая энтропия также у сжатых данных (ZIP, GZIP)
       • Некоторые форматы (RAW, RAW-фото) имеют высокую энтропию
       • Проверяйте сигнатуру и контекст файла

    ❓ Можно ли использовать эти инструменты в коммерческих целях?
       • Лицензия: Community (некоммерческая) / Commercial (по запросу)
       • Для коммерческого использования: tudubambam@yandex.ru
       • При использовании в продуктах укажите авторство

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    🔧 ТЕХНИЧЕСКАЯ ИНФОРМАЦИЯ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    ИСПОЛЬЗУЕМЫЕ БИБЛИОТЕКИ:
    • hashlib - криптографические хеш-функции (стандартная)
    • secrets - криптографически стойкая генерация случайных чисел
    • base64, urllib.parse, html - кодирование (стандартные)
    • PIL/Pillow - работа с изображениями и EXIF
    • wave - работа с WAV-аудио
    • re - регулярные выражения для парсинга
    • struct - разбор бинарных структур (PE, заголовки)
    • zipfile, tarfile - работа с архивами
    • xml.etree.ElementTree - парсинг Office-метаданных

    ФОРМАТЫ ЭКСПОРТА:
    • JSON - структурированные данные для программной обработки
    • CSV - табличный формат для Excel/Google Sheets
    • TXT - человекочитаемый отчёт для печати и архива

    КЭШИРОВАНИЕ:
    • Метаданные кэшируются на 5 минут для ускорения повторного анализа
    • Кэш очищается автоматически при изменении файла
    • Можно принудительно обновить кнопкой "🔄 Перезагрузить"

    ЗАВИСИМОСТИ:
    • Python 3.8+
    • Pillow (PIL) для работы с изображениями
    • Все остальные модули - стандартная библиотека Python

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    📞 ПОДДЕРЖКА И ОБРАТНАЯ СВЯЗЬ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    📧 Email: tudubambam@ya.ru
    🌐 Сайт: www.occulto.pro
    🐙 GitHub: https://github.com/Proffessor2008/-ccultoNG

    При обращении указывайте:
    • Версию программы (v{VERSION})
    • Описание проблемы или запроса
    • Шаги для воспроизведения (если баг)
    • Примеры файлов (если возможно и безопасно)
    • Логи ошибок (если доступны)

    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    🎯 ЗАКЛЮЧЕНИЕ
    ━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━
    Вкладка "🛡️ Инструменты ИБ" предоставляет профессиональный набор
    из 13 утилит для решения широкого спектра задач информационной
    безопасности: от криптографии и анализа файлов до сетевой валидации
    и стеганоанализа.

    ✨ КЛЮЧЕВЫЕ ПРЕИМУЩЕСТВА:
    • 🛡️ Полная автономность - работа без интернета
    • ⚡ Высокая производительность - оптимизированные алгоритмы
    • 🔍 Глубокая аналитика - от хешей до PE-структур
    • 📊 Профессиональная отчётность - экспорт в JSON/CSV/TXT
    • 🎨 Удобный интерфейс - интуитивная навигация и группировка

    ПОМНИТЕ:
    • Инструменты - это помощники, а не замена экспертизы
    • Всегда проверяйте результаты критически и перекрёстно
    • Документируйте свои действия для отчётности и аудита
    • Обновляйте знания о новых угрозах и методах защиты
    • Соблюдайте законодательство и этические нормы при анализе

    🔐 Безопасность начинается с понимания. Используйте инструменты
    ответственно и профессионально.

    Успешной работы! 🛡️🔐✅
    """
        self.display_help_text(help_text)

    def display_help_text(self, text):
        """Отображает текст помощи"""
        self.help_text.config(state='normal')
        self.help_text.delete("1.0", tk.END)
        self.help_text.insert("1.0", text)
        self.help_text.config(state='disabled')

    def search_help(self):
        """Поиск в помощи"""
        search_term = simpledialog.askstring("Поиск", "Введите текст для поиска:")
        if search_term:
            content = self.help_text.get("1.0", tk.END)
            if search_term.lower() in content.lower():
                messagebox.showinfo("Поиск", "Текст найден!")
                # Можно добавить подсветку найденного текста
            else:
                messagebox.showinfo("Поиск", "Текст не найден.")

    def download_help_pdf(self):
        """Скачивает помощь в PDF с поддержкой кириллицы"""
        try:
            # Импортируем необходимые модули
            from reportlab.lib import colors
            from reportlab.lib.pagesizes import A4
            from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
            from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, PageBreak
            from reportlab.pdfbase import pdfmetrics
            from reportlab.pdfbase.ttfonts import TTFont
            import os
            import sys
            import time

            # Используем только локальные проверенные шрифты. Автоматическая
            # загрузка файлов из сети во время экспорта недопустима.
            font_candidates = {
                'win32': [
                    os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts', 'arial.ttf'),
                    os.path.join(os.environ.get('WINDIR', r'C:\Windows'), 'Fonts', 'segoeui.ttf'),
                ],
                'darwin': ['/System/Library/Fonts/PingFang.ttc'],
            }.get(sys.platform, ['/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf'])
            font_path = next((path for path in font_candidates if os.path.isfile(path)), None)
            try:
                if not font_path:
                    raise FileNotFoundError("Не найден локальный шрифт с поддержкой кириллицы")
                pdfmetrics.registerFont(TTFont('OccultoFont', font_path))
                font_name = 'OccultoFont'
            except Exception as e:
                messagebox.showerror("Ошибка шрифта",
                                     f"Не удалось загрузить шрифт с кириллицей: {str(e)}\n\nУстановите шрифт DejaVu Sans или Arial в систему.")
                self.log_manager.add_entry("pdf_font_error", "error", {"error": str(e)})
                return

            # Получаем текущий текст помощи
            help_text = self.help_text.get("1.0", tk.END).strip()

            if not help_text:
                messagebox.showwarning("Предупреждение", "Нет текста для экспорта в PDF")
                return

            # Открываем диалог сохранения
            file_path = filedialog.asksaveasfilename(
                title="Сохранить помощь в PDF",
                defaultextension=".pdf",
                filetypes=[("PDF файлы", "*.pdf"), ("Все файлы", "*.*")],
                initialdir=self.last_save_dir,
                initialfile=f"OccultoNG_Pro_Pomosh_v{VERSION}.pdf"
            )

            if not file_path:
                return

            # Создаем PDF документ
            doc = SimpleDocTemplate(
                file_path,
                pagesize=A4,
                rightMargin=72,
                leftMargin=72,
                topMargin=72,
                bottomMargin=72
            )

            # Стили для PDF (с указанием шрифта)
            styles = getSampleStyleSheet()

            # Заголовок
            title_style = ParagraphStyle(
                'CustomTitle',
                parent=styles['Heading1'],
                fontName=font_name,
                fontSize=16,
                alignment=1,
                spaceAfter=30,
                textColor=colors.HexColor("#2563EB")
            )

            # Заголовки разделов
            heading_style = ParagraphStyle(
                'CustomHeading',
                parent=styles['Heading2'],
                fontName=font_name,
                fontSize=14,
                spaceBefore=20,
                spaceAfter=10,
                textColor=colors.HexColor("#1E3A8A")
            )

            # Обычный текст
            normal_style = ParagraphStyle(
                'CustomNormal',
                parent=styles['Normal'],
                fontName=font_name,
                fontSize=11,
                spaceAfter=6,
                leading=14
            )

            # Стиль для подсказок/советов
            tip_style = ParagraphStyle(
                'CustomTip',
                parent=styles['Normal'],
                fontName=font_name,
                fontSize=11,
                spaceAfter=6,
                leading=14,
                backColor=colors.HexColor("#F0F9FF"),
                borderColor=colors.HexColor("#3B82F6"),
                borderWidth=1,
                borderPadding=8,
                spaceBefore=10
            )

            # Стиль для кода
            code_style = ParagraphStyle(
                'CustomCode',
                parent=styles['Code'],
                fontName=font_name,
                fontSize=10,
                backColor=colors.HexColor("#F3F4F6"),
                borderPadding=6,
                spaceAfter=10
            )

            # Стиль для предупреждений
            warning_style = ParagraphStyle(
                'CustomWarning',
                parent=styles['Normal'],
                fontName=font_name,
                fontSize=11,
                spaceAfter=6,
                leading=14,
                textColor=colors.HexColor("#DC2626")
            )

            # Стиль для информации
            info_style = ParagraphStyle(
                'CustomInfo',
                parent=styles['Normal'],
                fontName=font_name,
                fontSize=11,
                spaceAfter=6,
                leading=14,
                textColor=colors.HexColor("#047857")
            )

            # Формируем содержание документа
            story = []

            # Титульная страница
            title = Paragraph(f"ØccultoNG Pro v{VERSION}", title_style)
            story.append(title)
            story.append(Spacer(1, 24))

            subtitle = Paragraph("Полное руководство пользователя",
                                 ParagraphStyle('Subtitle', parent=styles['Heading2'],
                                                fontName=font_name, fontSize=14, alignment=1))
            story.append(subtitle)
            story.append(Spacer(1, 48))

            author = Paragraph(f"Автор: {AUTHOR}",
                               ParagraphStyle('Author', parent=styles['Normal'],
                                              fontName=font_name, fontSize=12, alignment=1))
            story.append(author)
            story.append(Spacer(1, 12))

            date = Paragraph(f"Дата сборки: {BUILD_DATE}",
                             ParagraphStyle('Date', parent=styles['Normal'],
                                            fontName=font_name, fontSize=12, alignment=1))
            story.append(date)
            story.append(Spacer(1, 12))

            contact = Paragraph("Техническая поддержка: tudubambam@ya.ru",
                                ParagraphStyle('Contact', parent=styles['Normal'],
                                               fontName=font_name, fontSize=12, alignment=1))
            story.append(contact)
            story.append(PageBreak())

            # Содержание
            toc_title = Paragraph("Содержание", heading_style)
            story.append(toc_title)
            story.append(Spacer(1, 12))

            # Создаем оглавление
            contents = [
                "1. Введение",
                "2. Поддерживаемые методы",
                "3. Быстрый старт",
                "4. Пакетная обработка",
                "5. Советы и рекомендации",
                "6. Горячие клавиши",
                "7. Часто задаваемые вопросы",
                "8. Техническая поддержка"
            ]

            for item in contents:
                story.append(Paragraph(f"• {item}", normal_style))
                story.append(Spacer(1, 4))

            story.append(PageBreak())

            # Основное содержание
            story.append(Paragraph("1. Введение", heading_style))
            story.append(Spacer(1, 12))

            # Разбиваем текст на абзацы и форматируем их
            paragraphs = help_text.split("\n")
            for para in paragraphs:
                para = para.strip()
                if not para:
                    continue

                # Определяем тип абзаца по префиксам
                if para.startswith("🎯") or para.startswith("🚀") or para.startswith("📋"):
                    story.append(Paragraph(para, heading_style))
                elif para.startswith("💡") or para.startswith("✅") or para.startswith("🏆"):
                    story.append(Paragraph(para, tip_style))
                elif para.startswith("⚠️") or para.startswith("❌"):
                    story.append(Paragraph(para, warning_style))
                elif para.startswith("🔍") or para.startswith("📊") or para.startswith("🔄"):
                    story.append(Paragraph(para, info_style))
                elif para.startswith("```") or para.startswith("    "):
                    # Код или пример
                    code_text = para.replace("```", "").strip()
                    story.append(Paragraph(code_text, code_style))
                else:
                    # Обычный текст
                    story.append(Paragraph(para, normal_style))

            story.append(Spacer(1, 24))
            story.append(Paragraph(f"Документ сгенерирован: {time.strftime('%d.%m.%Y %H:%M')}",
                                   ParagraphStyle('Footer', parent=styles['Normal'],
                                                  fontName=font_name, fontSize=9, alignment=2)))

            # Создаем PDF
            doc.build(story)
            import subprocess
            # Показываем сообщение об успехе
            if messagebox.askyesno("Успех", f"Помощь успешно сохранена в PDF: {file_path}\n\nОткрыть файл сейчас?"):
                try:
                    if sys.platform.startswith('darwin'):
                        subprocess.call(['open', file_path])
                    elif os.name == 'nt':
                        os.startfile(file_path)
                    else:
                        subprocess.call(['xdg-open', file_path])
                except Exception as e:
                    messagebox.showwarning("Предупреждение", f"Не удалось открыть PDF файл: {str(e)}")

            self.log_manager.add_entry("help_exported", "success", {"format": "PDF", "file": file_path})
            self.show_toast("✅ Помощь экспортирована в PDF")

        except ImportError:
            # Обработка отсутствия reportlab
            messagebox.showerror(
                "Ошибка",
                "Библиотека reportlab не установлена.\n\n"
                "Установите её из доверенного источника: pip install reportlab\n"
                "Автоматическая установка из приложения отключена в целях безопасности."
            )
            self.log_manager.add_entry("pdf_library_missing", "error", {})
        except Exception as e:
            messagebox.showerror("Ошибка", f"Не удалось создать PDF файл: {str(e)}")
            self.log_manager.add_entry("help_export_failed", "error", {"error": str(e)})

    def send_feedback(self):
        """Предлагает несколько вариантов для обратной связи"""

        # Создаем окно выбора
        feedback_window = tk.Toplevel(self.root)
        feedback_window.title("Обратная связь")
        feedback_window.geometry("500x300")
        feedback_window.transient(self.root)
        _make_modal(feedback_window)
        feedback_window.configure(bg=self.colors["bg"])

        ttk.Label(
            feedback_window,
            text="📝 Обратная связь",
            font=("Segoe UI", 16, "bold"),
            foreground=self.colors["accent"],
            background=self.colors["bg"]
        ).pack(pady=(20, 10))

        ttk.Label(
            feedback_window,
            text="Пожалуйста, выберите способ обратной связи:",
            font=("Segoe UI", 11),
            background=self.colors["bg"],
            foreground=self.colors["text"]
        ).pack(pady=(0, 20))

        # Вариант 1: Google Forms (основной)
        forms_btn = ttk.Button(
            feedback_window,
            text="📊 Заполнить форму Google Forms",
            style="Accent.TButton",
            command=lambda: self.open_feedback_form(feedback_window)
        )
        forms_btn.pack(fill=tk.X, padx=50, pady=5)

        # Вариант 2: Email
        email_btn = ttk.Button(
            feedback_window,
            text="📧 Написать на email",
            style="TButton",
            command=lambda: self.send_email_feedback(feedback_window)
        )
        email_btn.pack(fill=tk.X, padx=50, pady=5)

        # Вариант 3: GitHub Issues
        github_btn = ttk.Button(
            feedback_window,
            text="🐙 Создать issue на GitHub",
            style="TButton",
            command=lambda: self.open_github_issues(feedback_window)
        )
        github_btn.pack(fill=tk.X, padx=50, pady=5)

        ttk.Separator(feedback_window, orient="horizontal").pack(fill=tk.X, padx=50, pady=20)

        # Кнопка отмены
        ttk.Button(
            feedback_window,
            text="❌ Отмена",
            style="TButton",
            command=feedback_window.destroy
        ).pack(pady=10)

    def open_feedback_form(self, parent_window=None):
        """Открывает форму Google Forms"""
        import webbrowser

        feedback_url = "https://docs.google.com/forms/d/1LrCMmimT_BCiVGekva2sbWgVfAUz6MbbzsPcZ3SgKKA"

        try:
            if parent_window:
                parent_window.destroy()

            webbrowser.open(feedback_url, new=2)

            messagebox.showinfo(
                "✅ Форма открыта",
                "Форма для отзыва открыта в вашем браузере.\n\n"
                "Пожалуйста, заполните форму, чтобы помочь нам улучшить программу!"
            )

            self.log_manager.add_entry("feedback", "info", {"type": "google_forms"})

        except Exception as e:
            messagebox.showerror(
                "❌ Ошибка",
                f"Не удалось открыть форму:\n{str(e)}\n\n"
                f"Скопируйте ссылку вручную:\n{feedback_url}"
            )

    def send_email_feedback(self, parent_window=None):
        """Предлагает отправить email"""
        import webbrowser

        if parent_window:
            parent_window.destroy()

        email_url = "mailto:tudubambam@ya.ru?subject=Отзыв%20о%20программе%20ØccultoNG%20Pro&body=Пожалуйста,%20опишите%20ваш%20отзыв%20или%20предложение..."

        try:
            webbrowser.open(email_url)
            messagebox.showinfo(
                "📧 Email",
                "Почтовый клиент открыт.\n\n"
                "Пожалуйста, отправьте ваш отзыв на адрес: tudubambam@ya.ru"
            )
        except Exception as e:
            messagebox.showerror(
                "❌ Ошибка",
                f"Не удалось открыть почтовый клиент:\n{str(e)}\n\n"
                "Напишите на адрес: tudubambam@ya.ru"
            )

    def open_github_issues(self, parent_window=None):
        """Открывает страницу Issues на GitHub"""
        import webbrowser

        if parent_window:
            parent_window.destroy()

        github_url = "https://github.com/Proffessor2008/-ccultoNG/issues"

        try:
            webbrowser.open(github_url, new=2)
            messagebox.showinfo(
                "🐙 GitHub Issues",
                "Страница Issues открыта в вашем браузере.\n\n"
                "Вы можете сообщить о баге или предложить новую функцию."
            )
        except Exception as e:
            messagebox.showerror(
                "❌ Ошибка",
                f"Не удалось открыть страницу GitHub:\n{str(e)}"
            )

    def create_status_bar(self, parent: ttk.Frame) -> None:
        status_frame = ttk.Frame(parent, style="StatusBar.TFrame")
        status_frame.pack(side=tk.BOTTOM, fill=tk.X, pady=(10, 0))

        # Индикатор состояния
        self.status_indicator = tk.Label(
            status_frame,
            text="●",
            font=("Segoe UI", 12),
            bg=self.colors["secondary"],
            fg=self.colors["success"]  # Зеленый для "готов"
        )
        self.status_indicator.pack(side=tk.LEFT, padx=(5, 10))

        self.status_label = ttk.Label(
            status_frame,
            text="✅ Готов к работе",
            font=("Segoe UI", 9),
            foreground=self.colors["text_secondary"],
            style="Secondary.TLabel"
        )
        self.status_label.pack(side=tk.LEFT, padx=(0, 20))

        # Индикатор операций
        self.operations_label = ttk.Label(
            status_frame,
            text="📊 Операций: 0",
            font=("Segoe UI", 9),
            foreground=self.colors["text_secondary"],
            style="Secondary.TLabel"
        )
        self.operations_label.pack(side=tk.LEFT, padx=(0, 20))

        # Индикатор времени сессии
        self.session_time_label = ttk.Label(
            status_frame,
            text="⏱️ Сессия: 00:00:00",
            font=("Segoe UI", 9),
            foreground=self.colors["text_secondary"],
            style="Secondary.TLabel"
        )
        self.session_time_label.pack(side=tk.LEFT, padx=(0, 20))

        # Прогресс-бар
        self.progress_var = tk.DoubleVar()
        self.progress_bar = AnimatedProgressbar(
            status_frame,
            variable=self.progress_var,
            mode="determinate",
            style="TProgressbar"
        )
        self.progress_bar.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))

        # Кнопка отмены
        self.cancel_button = ttk.Button(
            status_frame,
            text="⛔ Отмена",
            command=self.cancel_operation,
            style="TButton"
        )
        self.cancel_button.pack(side=tk.RIGHT, padx=(10, 0))

        # Скрыть прогресс-бар и кнопку отмены по умолчанию
        self.progress_bar.pack_forget()
        self.cancel_button.pack_forget()

        # Запускаем обновление времени сессии
        self.update_session_time()

    def update_session_time(self):
        """Обновляет индикатор времени сессии"""
        if hasattr(self, 'session_start_time'):
            elapsed = int(time.time() - self.session_start_time)
            hours = elapsed // 3600
            minutes = (elapsed % 3600) // 60
            seconds = elapsed % 60
            time_str = f"⏱️ Сессия: {hours:02d}:{minutes:02d}:{seconds:02d}"
            self.session_time_label.config(text=time_str)
            self.root.after(1000, self.update_session_time)

    def create_toast(self) -> None:
        self.toast_label = tk.Label(
            self.root,
            text="",
            font=("Segoe UI", 10, "bold"),
            padx=15,
            pady=8,
            relief="solid",
            bd=0,
            bg=self.colors.get("shadow", "#333333"),
            fg=self.colors.get("text", "#ffffff"),
            highlightthickness=1,
            highlightcolor=self.colors.get("accent", "#58A6FF")
        )
        self.toast_label.place_forget()

    def show_toast(self, message: str, duration: int = 2000) -> None:
        if self.toast_timer:
            self.root.after_cancel(self.toast_timer)
        self.toast_label.config(text=message)
        self.toast_label.place(relx=0.5, rely=0.9, anchor="center")
        self.toast_timer = self.root.after(duration, self.hide_toast)

    def hide_toast(self) -> None:
        self.toast_label.place_forget()
        self.toast_timer = None

    def on_drag_enter(self, event):
        self.drop_label.configure(style="DropLabelActive.TLabel")

    def on_drag_leave(self, event):
        self.drop_label.configure(style="DropLabel.TLabel")

    def animate_drop(self) -> None:
        original_text = self.drop_label.cget("text")
        self.drop_label.configure(text="✅ Файл успешно загружен!", style="DropLabelActive.TLabel")
        self.root.after(1500, lambda: self.drop_label.configure(text=original_text, style="DropLabel.TLabel"))

    def bind_drag_drop(self) -> None:
        """Привязывает обработчики drag-and-drop с защитой от AttributeError"""
        try:
            # tkinterdnd2 добавляет эти методы динамически
            if hasattr(self.drop_label, 'drop_target_register'):
                self.drop_label.drop_target_register(DND_FILES)
                self.drop_label.dnd_bind('<<DragEnter>>', self.on_drag_enter)
                self.drop_label.dnd_bind('<<DragLeave>>', self.on_drag_leave)
                self.drop_label.dnd_bind('<<Drop>>', self.on_drop_image)
        except AttributeError as e:
            print(f"⚠️ Drag-and-drop не поддерживается: {e}")
            # Fallback: оставляем только клик для выбора файла
            self.drop_label.bind("<Button-1>", lambda e: self.select_image())

    def bind_drag_drop_extract(self) -> None:
        """Привязывает обработчики drag-and-drop для вкладки извлечения"""
        if not hasattr(self, 'extract_drop_label') or self.extract_drop_label is None:
            return
        try:
            if hasattr(self.extract_drop_label, 'drop_target_register'):
                self.extract_drop_label.drop_target_register(DND_FILES)
                self.extract_drop_label.dnd_bind('<<DragEnter>>', lambda e:
                self.extract_drop_label.configure(style="DropLabelActive.TLabel"))
                self.extract_drop_label.dnd_bind('<<DragLeave>>', lambda e:
                self.extract_drop_label.configure(style="DropLabel.TLabel"))
                self.extract_drop_label.dnd_bind('<<Drop>>', self.on_drop_extract_image)
        except AttributeError:
            self.extract_drop_label.bind("<Button-1>", lambda e: self.select_extract_image())

    def bind_file_drop(self) -> None:
        if self.file_entry_widget:
            try:
                self.file_entry_widget.drop_target_register(DND_FILES)
                self.file_entry_widget.dnd_bind('<<Drop>>', self.on_drop_hide_file)
            except Exception as e:
                print(f"DnD для поля файла не поддерживается: {e}")

    def on_drop_image(self, event) -> None:  # Убрали строгую типизацию tk.Event
        import os
        # Безопасное получение данных из события tkinterdnd2
        event_data = getattr(event, 'data', '')
        path = event_data.strip('{}')

        if not path:
            return

        if os.path.isfile(path) and Utils.is_supported_container(path):
            self.img_path.set(path)
            self.last_open_dir = os.path.dirname(path)
            self.update_size_info()
            self.animate_drop()
            self.show_toast("✅ Контейнер загружен")
            self.update_thumbnail(path, self.preview_img)

            # Автоматический выбор метода в зависимости от формата
            if path.lower().endswith(".wav"):
                self.method_var.set("audio_lsb")
                self.update_method_combo_state("disabled")
            elif path.lower().endswith((".jpg", ".jpeg")):
                self.method_var.set("jpeg_dct")
                self.update_method_combo_state("readonly")
            else:
                self.method_var.set(self.settings.get("method", "lsb"))
                self.update_method_combo_state("readonly")
        else:
            messagebox.showwarning("❌ Неверный формат", "Допускаются файлы: PNG, BMP, TIFF, TGA, JPG, JPEG, WAV")

    def update_method_combo_state(self, state: str):
        """Обновляет состояние комбобокса методов"""
        for child in self.root.winfo_children():
            for subchild in child.winfo_children():
                if isinstance(subchild, ttk.Combobox) and subchild.cget("width") == 30:
                    if state == "disabled":
                        subchild['values'] = ["jpeg_dct"] if self.img_path.get().lower().endswith(
                            (".jpg", ".jpeg")) else ["audio_lsb"]
                    else:
                        subchild['values'] = list(STEGANO_METHODS.keys())
                    subchild.config(state=state)
                    break

    def on_drop_extract_image(self, event: tk.Event) -> None:
        path = event.data.strip('{}')
        if os.path.isfile(path) and Utils.is_supported_container(path):
            self._clear_extracted_result()
            self.extract_img_path.set(path)
            self.last_open_dir = os.path.dirname(path)
            self.show_toast("✅ Изображение для извлечения загружено")
            self.extract_drop_label.configure(style="DropLabel.TLabel")
            self.update_thumbnail(path, self.extract_preview)
        else:
            messagebox.showwarning(
                "❌ Неверный формат",
                "Поддерживаются только файлы в форматах:\
PNG, BMP, TIFF, TGA, JPG, JPEG, WAV"
            )

    def on_drop_hide_file(self, event: tk.Event) -> None:
        path = event.data.strip('{}')
        if os.path.isfile(path):
            size_mb = os.path.getsize(path) / (1024 * 1024)
            if size_mb > CONFIG["MAX_FILE_SIZE_MB"]:
                messagebox.showwarning("⚠️ Слишком большой файл",
                                       f"Максимальный размер файла: {CONFIG['MAX_FILE_SIZE_MB']} МБ")
                return
            self.file_path_var.set(path)
            self.last_open_dir = os.path.dirname(path)
            self.update_file_info_label()
            self.update_size_info()
            self.show_toast("✅ Файл для скрытия добавлен")
        else:
            messagebox.showwarning("❌ Ошибка", "Перетащен не файл.")

    def show_image_preview(self, image_path: str) -> None:
        if not os.path.exists(image_path):
            return
        preview_win = tk.Toplevel(self.root)
        preview_win.title(f"🖼️ Предпросмотр - {os.path.basename(image_path)}")
        preview_win.geometry("800x800")
        preview_win.minsize(400, 400)
        preview_win.resizable(True, True)
        preview_win.transient(self.root)
        _make_modal(preview_win)

        # Создаем canvas с прокруткой для большого изображения
        canvas = tk.Canvas(preview_win, bg=self.colors["bg"])
        scrollbar_y = ttk.Scrollbar(preview_win, orient="vertical", command=canvas.yview)
        scrollbar_x = ttk.Scrollbar(preview_win, orient="horizontal", command=canvas.xview)

        canvas.configure(yscrollcommand=scrollbar_y.set, xscrollcommand=scrollbar_x.set)

        with Image.open(image_path) as img:
            # Ограничиваем максимальный размер для предпросмотра
            img.thumbnail((1000, 1000), Image.Resampling.LANCZOS)
            photo = ImageTk.PhotoImage(img)

        frame = ttk.Frame(canvas, style="Card.TFrame")
        canvas.create_window((0, 0), window=frame, anchor="nw")

        lbl = ttk.Label(frame, image=photo, style="Card.TFrame")
        lbl.image = photo
        lbl.pack(pady=10, padx=10)

        # Информация о файле
        file_info = Utils.get_file_info(image_path)
        info_text = f"📁 Имя: {file_info['name']}\
📏 Размер: {file_info['size_formatted']}\
📅 Создан: {file_info['created']}\
📝 Тип: {file_info['type']}"

        if file_info['type'] == "image":
            info_text += f"\
🖼️ Размеры: {file_info.get('dimensions', 'N/A')}\
🎨 Режим: {file_info.get('mode', 'N/A')}"
        elif file_info['type'] == "audio":
            info_text += f"\
🎵 Каналы: {file_info.get('channels', 'N/A')}\
⏱️ Частота: {file_info.get('sample_rate', 'N/A')} Hz\
🔢 Сэмплов: {file_info.get('frames', 'N/A')}\
⏳ Длительность: {file_info.get('duration', 'N/A')}"

        info_label = ttk.Label(
            frame,
            text=info_text,
            font=("Segoe UI", 10),
            style="Secondary.TLabel",
            justify=tk.LEFT
        )
        info_label.pack(pady=10, padx=10)

        close_btn = ttk.Button(frame, text="❌ Закрыть", command=preview_win.destroy)
        close_btn.pack(pady=10)

        # Обновляем прокрутку
        frame.update_idletasks()
        canvas.configure(scrollregion=canvas.bbox("all"))

        # Размещаем элементы
        canvas.pack(side="left", fill="both", expand=True)
        scrollbar_y.pack(side="right", fill="y")
        scrollbar_x.pack(side="bottom", fill="x")

        # Центрируем окно
        self.root.update_idletasks()
        x = (self.root.winfo_screenwidth() - 800) // 2
        y = (self.root.winfo_screenheight() - 800) // 2
        preview_win.geometry(f"+{x}+{y}")

    def select_image(self) -> None:
        import os
        path = filedialog.askopenfilename(
            title="📂 Выберите контейнер",
            filetypes=SUPPORTED_FORMATS,
            initialdir=self.last_open_dir
        )
        if path:
            if not Utils.is_supported_container(path):
                messagebox.showwarning("❌ Неверный формат", "Допускаются файлы: PNG, BMP, TIFF, TGA, JPG, JPEG, WAV")
                return
            self.img_path.set(path)
            self.last_open_dir = os.path.dirname(path)
            self.update_size_info()
            self.update_thumbnail(path, self.preview_img)
            # Управление методами
            method_combo = None
            for child in self.root.winfo_children():
                for subchild in child.winfo_children():
                    if isinstance(subchild, ttk.Combobox) and subchild.cget("width") == 30:
                        method_combo = subchild
                        break
            if path.lower().endswith(".wav"):
                self.method_var.set("audio_lsb")
                if method_combo:
                    method_combo['values'] = ["audio_lsb"]
                    method_combo.config(state="disabled")
            else:
                self.method_var.set(self.settings.get("method", "lsb"))
                if method_combo:
                    method_combo['values'] = list(STEGANO_METHODS.keys())
                    method_combo.config(state="readonly")

    def select_extract_image(self) -> None:
        path = filedialog.askopenfilename(
            title="📂 Выберите файл с данными",
            filetypes=SUPPORTED_FORMATS,
            initialdir=self.last_open_dir
        )
        if path:
            self._clear_extracted_result()
            self.extract_img_path.set(path)
            self.last_open_dir = os.path.dirname(path)
            self.update_thumbnail(path, self.extract_preview)

    def select_file(self) -> None:
        path = filedialog.askopenfilename(title="📂 Выберите файл для скрытия", initialdir=self.last_open_dir)
        if path:
            file_size = os.path.getsize(path) / (1024 * 1024)
            if file_size > CONFIG["MAX_FILE_SIZE_MB"]:
                messagebox.showwarning(
                    "⚠️ Слишком большой файл",
                    f"Максимальный размер файла: {CONFIG['MAX_FILE_SIZE_MB']} МБ"
                )
                return
            self.file_path_var.set(path)
            self.last_open_dir = os.path.dirname(path)
            self.update_file_info_label()
            self.update_size_info()

            # Записываем статистику
            file_ext = os.path.splitext(path)[1].lower()
            self.analytics_manager.record_operation("file_selected", True, file_type=file_ext)

    def update_file_info_label(self) -> None:
        try:
            fp = self.file_path_var.get()
            if not fp or not os.path.exists(fp):
                self.file_info_label.config(text="ℹ️ Файл не выбран")
                return
            size = os.path.getsize(fp)
            name = os.path.basename(fp)
            file_info = Utils.get_file_info(fp)

            info_text = f"📄 {name} • {Utils.format_size(size)}"
            if file_info.get("type") == "image":
                info_text += f" • {file_info.get('dimensions', '')}"
            elif file_info.get("type") == "audio":
                info_text += f" • {file_info.get('duration', '')}"

            self.file_info_label.config(text=info_text)
        except Exception:
            self.file_info_label.config(text="❌ Ошибка чтения файла")

    def toggle_data_input(self) -> None:
        if self.data_type.get() == "text":
            self.file_frame.pack_forget()
            self.text_frame.pack(fill=tk.BOTH, expand=True)
            self.file_info_label.config(text="ℹ️ Введите текст для скрытия")
        else:
            self.text_frame.pack_forget()
            self.file_frame.pack(fill=tk.X, pady=(10, 0))
            self.file_info_label.config(text="ℹ️ Поддерживаемые форматы: любые файлы до 100 МБ")
        self.update_size_info()

    def update_size_info(self) -> None:
        """Обновляет информацию о размере с учётом JPEG DCT"""
        import os
        import time

        current_time = time.time()
        if current_time - self.last_update_time < 0.2:
            return
        self.last_update_time = current_time

        # Сброс всех меток
        self.required_size_label.config(text="📏 Требуется: выберите данные", style="TLabel")
        for _, lbl in self.capacity_labels.items():
            lbl.config(text=f"{lbl.cget('text').split(':')[0]}: ожидание...", style="Secondary.TLabel")

        if self.usage_label:
            self.usage_label.config(text="📈 Заполнение выбранного метода: не рассчитано")
        if self.usage_bar:
            self.usage_var.set(0)
            self.usage_bar.config(style="UsageGreen.Horizontal.TProgressbar")

        try:
            img_path = self.img_path.get()
            if not img_path or not os.path.exists(img_path):
                ext = os.path.splitext(img_path)[1].lower() if img_path else ""
                if ext == '.wav':
                    self.required_size_label.config(text="❌ Аудиофайл-контейнер не выбран", style="Error.TLabel")
                else:
                    self.required_size_label.config(text="❌ Изображение-контейнер не выбран", style="Error.TLabel")
                return

            # Получаем информацию о файле
            w, h, available_bits = ImageProcessor.get_image_info(img_path)

            # Рассчитываем требуемый размер данных
            if self.data_type.get() == "text":
                data_text = self.text_input.get("1.0", tk.END).strip()
                if not data_text:
                    required_bits = 0
                    required_text = "0 B"
                else:
                    # Добавляем заголовок
                    header_size = 12 if self.method_var.get() == "jpeg_dct" else HEADER_FULL_LEN
                    required_bytes = len(data_text.encode('utf-8')) + header_size
                    required_bits = required_bytes * 8
                    required_text = Utils.format_size(required_bytes)
            else:
                file_path = self.file_path_var.get()
                if not file_path or not os.path.exists(file_path):
                    required_bits = 0
                    required_text = "0 B"
                else:
                    file_size = os.path.getsize(file_path)
                    header_size = 12 if self.method_var.get() == "jpeg_dct" else HEADER_FULL_LEN
                    required_bytes = file_size + header_size
                    required_bits = required_bytes * 8
                    required_text = Utils.format_size(required_bytes)

            # Обновляем информацию о требуемом размере
            self.required_size_label.config(
                text=f"📏 Требуется: {required_text} ({required_bits} бит)",
                style="TLabel" if required_bits > 0 else "Warning.TLabel"
            )

            # Обновляем информацию о вместимости для каждого метода
            for method, label in self.capacity_labels.items():
                try:
                    capacity_bits = ImageProcessor.get_capacity_by_method(
                        available_bits, method, w, h
                    )
                    capacity_bytes = capacity_bits // 8

                    if method == "jpeg_dct":
                        method_name = "JPEG DCT"
                    else:
                        method_name = STEGANO_METHODS.get(method, method)

                    if capacity_bytes > 0:
                        label.config(
                            text=f"{method_name}: {Utils.format_size(capacity_bytes)} ({capacity_bits} бит)",
                            style="Success.TLabel" if capacity_bits >= required_bits else "Error.TLabel"
                        )
                    else:
                        label.config(
                            text=f"{method_name}: нет данных",
                            style="Error.TLabel"
                        )
                except Exception as e:
                    print(f"Ошибка расчёта для метода {method}: {e}")

            # Обновляем индикатор заполнения для выбранного метода
            selected_method = self.method_var.get()
            capacity_bits = ImageProcessor.get_capacity_by_method(
                available_bits, selected_method, w, h
            )

            if capacity_bits > 0 and required_bits > 0:
                usage_percent = min(100, (required_bits / capacity_bits) * 100)
                self.usage_var.set(usage_percent)

                # Выбираем цвет в зависимости от заполнения
                if usage_percent <= 70:
                    style = "UsageGreen.Horizontal.TProgressbar"
                    color_text = "🟢 Норма"
                elif usage_percent <= 90:
                    style = "UsageYellow.Horizontal.TProgressbar"
                    color_text = "🟡 Внимание"
                else:
                    style = "UsageRed.Horizontal.TProgressbar"
                    color_text = "🔴 Переполнение"

                self.usage_bar.config(style=style)
                self.usage_label.config(
                    text=f"📈 Заполнение: {usage_percent:.1f}% ({color_text})",
                    style="Success.TLabel" if usage_percent <= 70 else
                    "Warning.TLabel" if usage_percent <= 90 else "Error.TLabel"
                )
            else:
                self.usage_var.set(0)
                self.usage_label.config(
                    text="📈 Заполнение: не рассчитано",
                    style="Secondary.TLabel"
                )

        except Exception as e:
            print(f"Ошибка обновления информации о размере: {e}")
            self.required_size_label.config(
                text="❌ Ошибка расчёта размера",
                style="Error.TLabel"
            )

    def update_thumbnail(self, path: str, target_label: tk.Widget) -> None:
        ext = os.path.splitext(path)[1].lower()
        if ext == ".wav":
            target_label.configure(image='')
            target_label.image = None
            return
        try:
            with Image.open(path) as img:
                img.thumbnail((300, 300), Image.Resampling.BOX)
                if img.mode == 'RGBA':
                    background = Image.new('RGB', img.size, (255, 255, 255))
                    background.paste(img, mask=img.split()[3])
                    img = background
                tk_img = ImageTk.PhotoImage(img)
                target_label.configure(image=tk_img)
                target_label.image = tk_img
        except Exception as e:
            target_label.configure(image='')
            target_label.image = None

    def _create_encryption_content(self, parent: ttk.Frame) -> None:
        """Создает содержимое вкладки шифрования с оптимизированным интерфейсом и подробной документацией"""
        # Заголовок вкладки
        header_frame = ttk.Frame(parent, style="Card.TFrame")
        header_frame.pack(fill=tk.X, padx=20, pady=(20, 15))

        ttk.Label(
            header_frame,
            text="🔐 Продвинутое шифрование и дешифрование",
            font=("Segoe UI Variable Display", 24, "bold"),
            foreground=self.colors["accent"],
            style="Title.TLabel"
        ).pack(side=tk.LEFT)

        # Основной контент с тремя колонками
        content_frame = ttk.Frame(parent, style="Card.TFrame")
        content_frame.pack(fill=tk.BOTH, expand=True, padx=20, pady=(0, 20))

        # Настройка пропорций колонок: шифрование (2) | дешифрование (2) | документация (1)
        content_frame.grid_columnconfigure(0, weight=2)
        content_frame.grid_columnconfigure(1, weight=2)
        content_frame.grid_columnconfigure(2, weight=1)
        content_frame.grid_rowconfigure(0, weight=1)

        # === ЛЕВАЯ КОЛОНКА: ШИФРОВАНИЕ ===
        encrypt_frame = ttk.LabelFrame(
            content_frame,
            text="🔒 Шифрование данных",
            padding=15,
            style="Card.TLabelframe"
        )
        encrypt_frame.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        # Тип данных для шифрования
        data_type_frame = ttk.Frame(encrypt_frame, style="Card.TFrame")
        data_type_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(data_type_frame, text="Тип данных:", style="TLabel").pack(side=tk.LEFT)
        self.encrypt_data_type = tk.StringVar(value="text")
        ttk.Radiobutton(
            data_type_frame,
            text="Текст",
            variable=self.encrypt_data_type,
            value="text",
            command=self._toggle_encrypt_input,
            style="TRadiobutton"
        ).pack(side=tk.LEFT, padx=(10, 15))

        ttk.Radiobutton(
            data_type_frame,
            text="Файл",
            variable=self.encrypt_data_type,
            value="file",
            command=self._toggle_encrypt_input,
            style="TRadiobutton"
        ).pack(side=tk.LEFT)

        # Ввод текста
        self.encrypt_text_frame = ttk.Frame(encrypt_frame, style="Card.TFrame")
        self.encrypt_text_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        ttk.Label(
            self.encrypt_text_frame,
            text="Введите текст для шифрования:",
            style="Secondary.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        # Панель инструментов текста
        text_toolbar = ttk.Frame(self.encrypt_text_frame, style="Card.TFrame")
        text_toolbar.pack(fill=tk.X, pady=(0, 5))

        ttk.Button(
            text_toolbar,
            text="📋 Вставить",
            style="IconButton.TButton",
            command=self._paste_to_encrypt_text
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            text_toolbar,
            text="🗑️ Очистить",
            style="IconButton.TButton",
            command=lambda: self.encrypt_text_input.delete("1.0", tk.END)
        ).pack(side=tk.LEFT, padx=(0, 5))

        self.encrypt_text_input = scrolledtext.ScrolledText(
            self.encrypt_text_frame,
            height=6,
            font=("Consolas", 10),
            wrap=tk.WORD,
            bg=self.colors["card"],
            fg=self.colors["text"],
            insertbackground=self.colors["fg"],
            selectbackground=self.colors["accent"],
            selectforeground="#ffffff"
        )
        self.encrypt_text_input.pack(fill=tk.BOTH, expand=True)

        # Выбор файла
        self.encrypt_file_frame = ttk.Frame(encrypt_frame, style="Card.TFrame")
        self.encrypt_file_frame.pack(fill=tk.X, pady=(0, 10))
        self.encrypt_file_frame.pack_forget()

        file_input_frame = ttk.Frame(self.encrypt_file_frame, style="Card.TFrame")
        file_input_frame.pack(fill=tk.X)

        ttk.Label(file_input_frame, text="Файл для шифрования:", style="TLabel").pack(side=tk.LEFT)
        self.encrypt_file_path = tk.StringVar()
        file_entry = ttk.Entry(
            file_input_frame,
            textvariable=self.encrypt_file_path,
            state='readonly',
            style="TEntry"
        )
        file_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        ttk.Button(
            file_input_frame,
            text="📂 Выбрать...",
            command=self._select_encrypt_file,
            style="IconButton.TButton"
        ).pack(side=tk.LEFT, padx=(5, 0))

        # Выбор алгоритма с цветовой индикацией безопасности
        algorithm_frame = ttk.Frame(encrypt_frame, style="Card.TFrame")
        algorithm_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(algorithm_frame, text="Алгоритм шифрования:", style="TLabel").pack(side=tk.LEFT)
        self.encrypt_algorithm = tk.StringVar(value="aes_256_gcm")
        algorithm_combo = ttk.Combobox(
            algorithm_frame,
            textvariable=self.encrypt_algorithm,
            values=list(EncryptionManager.SUPPORTED_ALGORITHMS.keys()),
            state="readonly",
            width=25,
            style="TCombobox"
        )
        algorithm_combo.pack(side=tk.LEFT, padx=5)
        algorithm_combo.bind("<<ComboboxSelected>>", self._update_encrypt_params_and_docs)

        # Параметры шифрования
        self.encrypt_params_frame = ttk.LabelFrame(
            encrypt_frame,
            text="Параметры шифрования",
            padding=10,
            style="Card.TLabelframe"
        )
        self.encrypt_params_frame.pack(fill=tk.X, pady=(0, 15))

        # Пароль
        password_frame = ttk.Frame(self.encrypt_params_frame, style="Card.TFrame")
        password_frame.pack(fill=tk.X, pady=(0, 5))

        ttk.Label(password_frame, text="Пароль:", style="TLabel").pack(side=tk.LEFT)
        self.encrypt_password = tk.StringVar()
        self.encrypt_password_entry = ttk.Entry(
            password_frame,
            textvariable=self.encrypt_password,
            show="●",
            style="TEntry"
        )
        self.encrypt_password_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        self.encrypt_show_password = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            password_frame,
            text="Показать",
            variable=self.encrypt_show_password,
            command=self._toggle_encrypt_password_visibility,
            style="TCheckbutton"
        ).pack(side=tk.LEFT, padx=(5, 0))

        # Кнопки действий
        button_frame = ttk.Frame(encrypt_frame, style="Card.TFrame")
        button_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Button(
            button_frame,
            text="🔐 Зашифровать",
            style="Accent.TButton",
            command=self._start_encryption
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        # ДОБАВЛЕНА КНОПКА КОПИРОВАНИЯ
        ttk.Button(
            button_frame,
            text="📋 Копировать",
            style="TButton",
            command=self._copy_encrypted_data
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        ttk.Button(
            button_frame,
            text="💾 Сохранить",
            style="TButton",
            command=self._save_encrypted_data
        ).pack(side=tk.LEFT, fill=tk.X, expand=True)

        # Результат шифрования
        result_frame = ttk.LabelFrame(
            encrypt_frame,
            text="Результат шифрования",
            padding=10,
            style="Card.TLabelframe"
        )
        result_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.encrypt_result = scrolledtext.ScrolledText(
            result_frame,
            height=8,
            font=("Consolas", 9),
            wrap=tk.WORD,
            state='disabled',
            bg=self.colors["card"],
            fg=self.colors["text"]
        )
        self.encrypt_result.pack(fill=tk.BOTH, expand=True)

        # === ЦЕНТРАЛЬНАЯ КОЛОНКА: ДЕШИФРОВАНИЕ ===
        decrypt_frame = ttk.LabelFrame(
            content_frame,
            text="🔓 Дешифрование данных",
            padding=15,
            style="Card.TLabelframe"
        )
        decrypt_frame.grid(row=0, column=1, sticky="nsew", padx=(10, 10))

        # Ввод зашифрованных данных
        ttk.Label(
            decrypt_frame,
            text="Зашифрованные данные:",
            style="Secondary.TLabel"
        ).pack(anchor="w", pady=(0, 5))

        # Панель инструментов дешифрования
        decrypt_toolbar = ttk.Frame(decrypt_frame, style="Card.TFrame")
        decrypt_toolbar.pack(fill=tk.X, pady=(0, 5))

        ttk.Button(
            decrypt_toolbar,
            text="📋 Вставить",
            style="IconButton.TButton",
            command=self._paste_to_decrypt_input
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            decrypt_toolbar,
            text="📂 Загрузить",
            style="IconButton.TButton",
            command=self._load_encrypted_file
        ).pack(side=tk.LEFT, padx=(0, 5))

        ttk.Button(
            decrypt_toolbar,
            text="🗑️ Очистить",
            style="IconButton.TButton",
            command=lambda: self.decrypt_input.delete("1.0", tk.END)
        ).pack(side=tk.LEFT, padx=(0, 5))

        self.decrypt_input = scrolledtext.ScrolledText(
            decrypt_frame,
            height=10,
            font=("Consolas", 10),
            wrap=tk.WORD,
            bg=self.colors["card"],
            fg=self.colors["text"],
            insertbackground=self.colors["fg"],
            selectbackground=self.colors["accent"],
            selectforeground="#ffffff"
        )
        self.decrypt_input.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
        self.decrypt_input.bind("<<Modified>>", self._on_decrypt_input_modified)

        # Пароль для дешифрования
        decrypt_password_frame = ttk.Frame(decrypt_frame, style="Card.TFrame")
        decrypt_password_frame.pack(fill=tk.X, pady=(0, 10))

        ttk.Label(decrypt_password_frame, text="Пароль:", style="TLabel").pack(side=tk.LEFT)
        self.decrypt_password = tk.StringVar()
        self.decrypt_password.trace_add("write", lambda *_: self._clear_decrypt_result())
        self.decrypt_password_entry = ttk.Entry(
            decrypt_password_frame,
            textvariable=self.decrypt_password,
            show="●",
            style="TEntry"
        )
        self.decrypt_password_entry.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=5)

        self.decrypt_show_password = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            decrypt_password_frame,
            text="Показать",
            variable=self.decrypt_show_password,
            command=self._toggle_decrypt_password_visibility,
            style="TCheckbutton"
        ).pack(side=tk.LEFT, padx=(5, 0))

        # Результат дешифрования
        result_frame = ttk.LabelFrame(
            decrypt_frame,
            text="Результат дешифрования",
            padding=10,
            style="Card.TLabelframe"
        )
        result_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))

        self.decrypt_result = scrolledtext.ScrolledText(
            result_frame,
            height=8,
            font=("Consolas", 10),
            wrap=tk.WORD,
            state='disabled',
            bg=self.colors["card"],
            fg=self.colors["text"]
        )
        self.decrypt_result.pack(fill=tk.BOTH, expand=True)

        # Кнопки действий
        button_frame = ttk.Frame(decrypt_frame, style="Card.TFrame")
        button_frame.pack(fill=tk.X, pady=(10, 0))

        ttk.Button(
            button_frame,
            text="🔓 Расшифровать",
            style="Accent.TButton",
            command=self._start_decryption
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        ttk.Button(
            button_frame,
            text="📋 Копировать",
            style="TButton",
            command=self._copy_decrypt_result
        ).pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 5))

        ttk.Button(
            button_frame,
            text="💾 Сохранить",
            style="TButton",
            command=self._save_decrypt_result
        ).pack(side=tk.LEFT, fill=tk.X, expand=True)

        # === ПРАВАЯ КОЛОНКА: ДОКУМЕНТАЦИЯ (УМЕНЬШЕНА ПО ШИРИНЕ) ===
        docs_frame = ttk.LabelFrame(
            content_frame,
            text="📚 Детальная документация",
            padding=15,
            style="Card.TLabelframe"
        )
        docs_frame.grid(row=0, column=2, sticky="nsew", padx=(10, 0))

        # Заголовок документации
        self.docs_title = ttk.Label(
            docs_frame,
            text="Выберите алгоритм для просмотра документации",
            font=("Segoe UI", 14, "bold"),
            style="TLabel"
        )
        self.docs_title.pack(anchor="w", pady=(0, 10))

        # Фрейм для содержимого документации с прокруткой
        docs_canvas = tk.Canvas(docs_frame, bg=self.colors["card"], highlightthickness=0)
        docs_scrollbar = ttk.Scrollbar(docs_frame, orient="vertical", command=docs_canvas.yview)
        docs_scrollable = ttk.Frame(docs_canvas, style="Card.TFrame")

        docs_scrollable.bind(
            "<Configure>",
            lambda e: docs_canvas.configure(scrollregion=docs_canvas.bbox("all"))
        )

        docs_canvas.create_window((0, 0), window=docs_scrollable, anchor="nw")
        docs_canvas.configure(yscrollcommand=docs_scrollbar.set)

        # Размещение канваса и скроллбара
        docs_canvas.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        docs_scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

        # Уровень безопасности
        self.docs_security_label = ttk.Label(
            docs_scrollable,
            text="Уровень безопасности: ",
            font=("Segoe UI", 11, "bold"),
            style="Secondary.TLabel"
        )
        self.docs_security_label.pack(anchor="w", pady=(0, 5))

        # Описание алгоритма
        self.docs_desc_label = ttk.Label(
            docs_scrollable,
            text="Полное описание алгоритма...",
            wraplength=350,  # Уменьшено для узкой колонки
            justify=tk.LEFT,
            style="Secondary.TLabel"
        )
        self.docs_desc_label.pack(anchor="w", pady=(0, 10))

        ttk.Separator(docs_scrollable, orient="horizontal").pack(fill=tk.X, pady=10)

        # Сценарии использования
        self.docs_use_label = ttk.Label(
            docs_scrollable,
            text="Рекомендуемые сценарии:",
            font=("Segoe UI", 10, "bold"),
            style="TLabel"
        )
        self.docs_use_label.pack(anchor="w", pady=(0, 5))

        self.docs_use_cases = ttk.Label(
            docs_scrollable,
            text="• Общее шифрование файлов",
            wraplength=350,
            justify=tk.LEFT,
            style="Secondary.TLabel"
        )
        self.docs_use_cases.pack(anchor="w", pady=(0, 10))

        ttk.Separator(docs_scrollable, orient="horizontal").pack(fill=tk.X, pady=10)

        # Ключевая производная функция
        self.docs_kdf_label = ttk.Label(
            docs_scrollable,
            text="Ключевая функция (KDF): PBKDF2-HMAC-SHA256",
            wraplength=350,
            justify=tk.LEFT,
            style="Secondary.TLabel"
        )
        self.docs_kdf_label.pack(anchor="w", pady=(0, 5))

        ttk.Separator(docs_scrollable, orient="horizontal").pack(fill=tk.X, pady=10)

        # Размер инициализирующего вектора/нонса
        self.docs_iv_label = ttk.Label(
            docs_scrollable,
            text="Размер IV/nonce: 16 байт",
            wraplength=350,
            justify=tk.LEFT,
            style="Secondary.TLabel"
        )
        self.docs_iv_label.pack(anchor="w", pady=(0, 5))

        ttk.Separator(docs_scrollable, orient="horizontal").pack(fill=tk.X, pady=10)

        # Аутентификация данных
        self.docs_auth_label = ttk.Label(
            docs_scrollable,
            text="Аутентификация: Встроенная (128-битный тег)",
            wraplength=350,
            justify=tk.LEFT,
            style="Secondary.TLabel"
        )
        self.docs_auth_label.pack(anchor="w", pady=(0, 5))

        ttk.Separator(docs_scrollable, orient="horizontal").pack(fill=tk.X, pady=10)

        # Производительность
        self.docs_perf_label = ttk.Label(
            docs_scrollable,
            text="Производительность: Высокая скорость шифрования",
            wraplength=350,
            justify=tk.LEFT,
            style="Secondary.TLabel"
        )
        self.docs_perf_label.pack(anchor="w", pady=(0, 5))

        ttk.Separator(docs_scrollable, orient="horizontal").pack(fill=tk.X, pady=10)

        # Ограничения и предостережения
        self.docs_limit_label = ttk.Label(
            docs_scrollable,
            text="Ограничения:",
            font=("Segoe UI", 10, "bold"),
            style="TLabel"
        )
        self.docs_limit_label.pack(anchor="w", pady=(0, 5))

        self.docs_limitations = ttk.Label(
            docs_scrollable,
            text="• Требуется надежный пароль",
            wraplength=350,
            justify=tk.LEFT,
            style="Warning.TLabel"
        )
        self.docs_limitations.pack(anchor="w", pady=(0, 10))

        ttk.Separator(docs_scrollable, orient="horizontal").pack(fill=tk.X, pady=10)

        # Рекомендации по паролям
        self.docs_password_label = ttk.Label(
            docs_scrollable,
            text="Рекомендации по паролям:",
            font=("Segoe UI", 10, "bold"),
            style="TLabel"
        )
        self.docs_password_label.pack(anchor="w", pady=(0, 5))

        self.docs_password_recommendations = ttk.Label(
            docs_scrollable,
            text="• Минимум 12 символов\n• Смешанные регистры, цифры, спецсимволы",
            wraplength=350,
            justify=tk.LEFT,
            style="Secondary.TLabel"
        )
        self.docs_password_recommendations.pack(anchor="w", pady=(0, 10))

        # Инициализация интерфейса
        self._toggle_encrypt_input()
        self._update_encrypt_params_and_docs()
        self._update_algorithm_documentation("aes_256_gcm")

    def _copy_encrypted_data(self):
        """Копирует зашифрованные данные в буфер обмена"""
        data = self.encrypt_result.get("1.0", tk.END).strip()
        if not data:
            messagebox.showwarning("⚠️ Нет данных", "Нет зашифрованных данных для копирования")
            return

        try:
            self.root.clipboard_clear()
            self.root.clipboard_append(data)
            self.show_toast("✅ Зашифрованные данные скопированы в буфер обмена")
            self.log_manager.add_entry("copy_encrypted", "success", {"type": "encrypted_data"})
        except Exception as e:
            messagebox.showerror("❌ Ошибка", f"Не удалось скопировать данные: {str(e)}")
            self.log_manager.add_entry("copy_encrypted", "error", {"error": str(e)})

    def _update_encrypt_params_and_docs(self, event=None):
        """Обновляет параметры шифрования И документацию при смене алгоритма"""
        algorithm = self.encrypt_algorithm.get()
        self._reset_password_field()

        # Очищаем фрейм параметров
        for widget in self.encrypt_params_frame.winfo_children():
            widget.destroy()

        # Добавляем параметры в зависимости от алгоритма
        if algorithm in ['xor', 'base64']:
            # Для учебных алгоритмов пароль не обязателен
            password_frame = ttk.Frame(self.encrypt_params_frame, style="Card.TFrame")
            password_frame.pack(fill=tk.X, pady=(0, 5))
            ttk.Label(
                password_frame,
                text="Ключ/пароль (опционально):",
                style="TLabel"
            ).pack(side=tk.LEFT)
            self.encrypt_password_entry = ttk.Entry(
                password_frame,
                textvariable=self.encrypt_password,
                style="TEntry"
            )
            self.encrypt_password_entry.pack(
                side=tk.LEFT,
                fill=tk.X,
                expand=True,
                padx=5
            )

            # Предупреждение для ненадежных алгоритмов
            warning_label = ttk.Label(
                self.encrypt_params_frame,
                text="⚠️ ВНИМАНИЕ: Этот алгоритм НЕ обеспечивает реальную безопасность!",
                foreground=self.colors["error"],
                wraplength=300,
                justify=tk.LEFT,
                style="Error.TLabel"
            )
            warning_label.pack(fill=tk.X, pady=(5, 0))
        else:
            # Для надежных алгоритмов пароль обязателен
            password_frame = ttk.Frame(self.encrypt_params_frame, style="Card.TFrame")
            password_frame.pack(fill=tk.X, pady=(0, 5))
            ttk.Label(
                password_frame,
                text="Пароль (минимум 8 символов):",
                style="TLabel"
            ).pack(side=tk.LEFT)
            self.encrypt_password_entry = ttk.Entry(
                password_frame,
                textvariable=self.encrypt_password,
                show="●",
                style="TEntry"
            )
            self.encrypt_password_entry.pack(
                side=tk.LEFT,
                fill=tk.X,
                expand=True,
                padx=5
            )
            self.encrypt_show_password = tk.BooleanVar(value=False)
            ttk.Checkbutton(
                password_frame,
                text="Показать",
                variable=self.encrypt_show_password,
                command=self._toggle_encrypt_password_visibility,
                style="TCheckbutton"
            ).pack(side=tk.LEFT, padx=(5, 0))

        # Обновляем документацию
        self._update_algorithm_documentation(algorithm)

    def _update_algorithm_documentation(self, algorithm: str):
        """Обновляет панель документации в зависимости от выбранного алгоритма"""
        info = EncryptionManager.get_algorithm_info(algorithm)
        security_level = EncryptionManager.SECURITY_LEVELS.get(algorithm, "unknown")

        # Обновляем заголовок
        algo_name = EncryptionManager.SUPPORTED_ALGORITHMS.get(algorithm, algorithm)
        self.docs_title.config(text=f"Алгоритм: {algo_name}")

        # Цветовая индикация уровня безопасности
        security_colors = {
            "none": self.colors["error"],
            "low": "#FFA500",
            "medium": "#FFD700",
            "high": self.colors["success"],
            "very_high": "#00CED1",
            "unknown": self.colors["text_secondary"]
        }
        security_texts = {
            "none": "❌ НЕ БЕЗОПАСЕН (только для обучения)",
            "low": "⚠️ Низкий уровень безопасности",
            "medium": "🟡 Средний уровень безопасности",
            "high": "🟢 Высокий уровень безопасности",
            "very_high": "✅ Очень высокий уровень безопасности",
            "unknown": "❓ Уровень безопасности неизвестен"
        }

        # Обновляем метки документации
        self.docs_security_label.config(
            text=f"Уровень безопасности: {security_texts.get(security_level, security_texts['unknown'])}",
            foreground=security_colors.get(security_level, security_colors["unknown"])
        )
        self.docs_desc_label.config(
            text=info.get("description", "Описание недоступно")
        )

        # Форматируем сценарии использования
        use_cases = info.get("use_cases", "Неизвестно").split(". ")
        formatted_use = "\n".join([f"• {case.strip()}" for case in use_cases if case.strip()])
        self.docs_use_cases.config(text=formatted_use)

        # Форматируем ограничения
        limitations = info.get("limitations", "Неизвестно").split(". ")
        formatted_lim = "\n".join([f"⚠️ {lim.strip()}" for lim in limitations if lim.strip()])
        self.docs_limitations.config(text=formatted_lim)

        # Добавляем новые блоки документации:
        # 1. Ключевая производная функция
        kdf_info = info.get("key_derivation", "Неизвестно")
        if hasattr(self, 'docs_kdf_label'):
            self.docs_kdf_label.config(text=f"Ключевая производная функция: {kdf_info}")

        # 2. Размер инициализирующего вектора/нонса
        iv_info = info.get("iv_size", info.get("nonce_size", "Неизвестно"))
        if hasattr(self, 'docs_iv_label'):
            self.docs_iv_label.config(text=f"Размер инициализирующего вектора: {iv_info}")

        # 3. Аутентификация
        auth_info = info.get("authentication", "Неизвестно")
        if hasattr(self, 'docs_auth_label'):
            self.docs_auth_label.config(text=f"Аутентификация данных: {auth_info}")

        # 4. Производительность
        perf_info = info.get("performance", "Неизвестно")
        if hasattr(self, 'docs_perf_label'):
            self.docs_perf_label.config(text=f"Производительность: {perf_info}")

        # Добавляем предупреждения для ненадёжных алгоритмов
        if security_level in ["none", "low"]:
            warning_text = info.get("warning", "Не рекомендуется для защиты реальных данных")
            self.docs_limitations.config(
                text=f"❌ КРИТИЧЕСКОЕ ПРЕДУПРЕЖДЕНИЕ:\n{warning_text}",
                foreground=self.colors["error"],
                font=("Segoe UI", 10, "bold")
            )

    def _reset_password_field(self):
        """Сбрасывает состояние поля пароля при смене алгоритма"""
        self.encrypt_password.set("")
        self.encrypt_show_password.set(False)
        if hasattr(self, 'encrypt_password_entry'):
            self.encrypt_password_entry.config(show="●")

    def _toggle_encrypt_password_visibility(self):
        """Переключает видимость пароля для шифрования"""
        if not hasattr(self, 'encrypt_password_entry') or not self.encrypt_password_entry:
            return
        if self.encrypt_show_password.get():
            self.encrypt_password_entry.config(show="")
        else:
            self.encrypt_password_entry.config(show="●")

    def _toggle_decrypt_password_visibility(self):
        """Переключает видимость пароля для дешифрования"""
        if not hasattr(self, 'decrypt_password_entry') or not self.decrypt_password_entry:
            return
        if self.decrypt_show_password.get():
            self.decrypt_password_entry.config(show="")
        else:
            self.decrypt_password_entry.config(show="●")

    def _select_encrypt_file(self):
        """Выбирает файл для шифрования"""
        path = filedialog.askopenfilename(
            title="Выберите файл для шифрования",
            initialdir=self.last_open_dir
        )
        if path:
            self.encrypt_file_path.set(path)
            self.last_open_dir = os.path.dirname(path)
            self.show_toast("✅ Файл выбран для шифрования")
            # Автоматически переключаем тип данных на "файл"
            self.encrypt_data_type.set("file")
            self._toggle_encrypt_input()

    def _toggle_encrypt_input(self):
        """Переключает между вводом текста и выбором файла"""
        if self.encrypt_data_type.get() == "text":
            self.encrypt_text_frame.pack(fill=tk.BOTH, expand=True, pady=(0, 10))
            self.encrypt_file_frame.pack_forget()
        else:
            self.encrypt_text_frame.pack_forget()
            self.encrypt_file_frame.pack(fill=tk.X, pady=(0, 10))

    def _paste_to_encrypt_text(self):
        """Вставляет текст из буфера обмена в поле шифрования"""
        try:
            text = self.root.clipboard_get()
            self.encrypt_text_input.delete("1.0", tk.END)
            self.encrypt_text_input.insert("1.0", text)
            self.show_toast("✅ Текст вставлен из буфера обмена")
        except tk.TclError:
            messagebox.showwarning("⚠️ Буфер пуст", "Буфер обмена не содержит текста")

    def _paste_to_decrypt_input(self):
        """Вставляет данные из буфера обмена в поле дешифрования"""
        try:
            data = self.root.clipboard_get()
            self.decrypt_input.delete("1.0", tk.END)
            self.decrypt_input.insert("1.0", data)
            self.show_toast("✅ Данные вставлены из буфера обмена")
            # Автоматически пытаемся определить алгоритм из данных
            self._auto_detect_algorithm(data)
        except tk.TclError:
            messagebox.showwarning("⚠️ Буфер пуст", "Буфер обмена не содержит данных")

    def _auto_detect_algorithm(self, data: str):
        """Пытается автоматически определить алгоритм из сериализованных данных"""
        try:
            encrypted_data = EncryptionManager.deserialize_encrypted_data(data.strip())
            algorithm = encrypted_data.get('algorithm', 'unknown')
            if algorithm != 'unknown' and algorithm in EncryptionManager.SUPPORTED_ALGORITHMS:
                self.show_toast(
                    f"🔍 Обнаружен алгоритм: {EncryptionManager.SUPPORTED_ALGORITHMS.get(algorithm, algorithm)}")
        except:
            pass  # Не удалось определить алгоритм - игнорируем

    def _crypto_task_active(self) -> bool:
        """Возвращает True, пока фоновое шифрование/дешифрование ещё выполняется."""
        thread = getattr(self, "_crypto_thread", None)
        if thread is not None and not thread.is_alive():
            self._crypto_thread = None
        return bool(getattr(self, "_crypto_in_progress", False) or
                    (self._crypto_thread is not None and self._crypto_thread.is_alive()))

    def _clear_decrypt_result(self) -> None:
        """Удаляет прежний расшифрованный секрет перед новой попыткой."""
        self.decrypt_result_data = None
        self.decrypt_result_type = None
        result = getattr(self, "decrypt_result", None)
        if result is not None:
            result.config(state="normal")
            result.delete("1.0", tk.END)
            result.config(state="disabled")

    def _on_decrypt_input_modified(self, _event=None) -> None:
        """Любое изменение входных данных делает прежний результат неактуальным."""
        if self.decrypt_input.edit_modified():
            self.decrypt_input.edit_modified(False)
            self._clear_decrypt_result()

    def _run_crypto_job(self, work, on_success, error_title: str, error_hint: str = "", notice=None) -> None:
        """Выполняет CPU-ёмкую криптографию в фоне; Tk меняется только в главном потоке."""
        self._crypto_in_progress = True

        def runner() -> None:
            try:
                result = work()
            except Exception as exc:
                error = str(exc) or exc.__class__.__name__
                self._post_to_ui(self._finish_crypto_job, None, error, on_success, error_title, error_hint, notice)
            else:
                self._post_to_ui(self._finish_crypto_job, result, None, on_success, error_title, error_hint, notice)

        self._crypto_thread = threading.Thread(target=runner, name="occultong-crypto", daemon=True)
        self._crypto_thread.start()

    def _finish_crypto_job(self, result, error, on_success, error_title: str, error_hint: str, notice) -> None:
        try:
            if error is not None:
                messagebox.showerror(error_title, f"{error}{error_hint}")
                self.log_manager.add_entry("crypto_operation", "error", {"error": error})
                return
            if notice is not None:
                dialog_name, title, text = notice
                getattr(messagebox, dialog_name)(title, text)
            on_success(result)
        finally:
            self._crypto_in_progress = False
            self._crypto_thread = None

    def _start_encryption(self):
        """Запускает шифрование в фоне, не блокируя интерфейс на PBKDF2 и больших файлах."""
        if self._crypto_task_active():
            messagebox.showwarning("⏳ Операция выполняется", "Дождитесь завершения текущей криптографической операции.")
            return
        algorithm = self.encrypt_algorithm.get()
        input_mode = self.encrypt_data_type.get()
        text = self.encrypt_text_input.get("1.0", tk.END).strip() if input_mode == "text" else ""
        file_path = self.encrypt_file_path.get() if input_mode != "text" else ""
        password = self.encrypt_password.get()

        def work():
            if input_mode == "text":
                data = text.encode("utf-8")
                if not data:
                    raise ValueError("Введите текст для шифрования")
            else:
                if not file_path or not os.path.exists(file_path):
                    raise ValueError("Выберите файл для шифрования")
                with open(file_path, "rb") as stream:
                    data = stream.read()

            if algorithm in {
                "aes_256_cbc", "aes_256_gcm", "aes_256_ctr", "aes_256_ofb",
                "chacha20", "chacha20_poly1305",
            }:
                if not password or len(password) < 8:
                    raise ValueError("Для надёжного шифрования требуется пароль минимум из 8 символов")
                methods = {
                    "aes_256_cbc": EncryptionManager.encrypt_aes_cbc,
                    "aes_256_gcm": EncryptionManager.encrypt_aes_gcm,
                    "aes_256_ctr": EncryptionManager.encrypt_aes_ctr,
                    "aes_256_ofb": EncryptionManager.encrypt_aes_ofb,
                    "chacha20": EncryptionManager.encrypt_chacha20,
                    "chacha20_poly1305": EncryptionManager.encrypt_chacha20_poly1305,
                }
                encrypted = methods[algorithm](data, password)
            elif algorithm == "xor":
                if not password:
                    raise ValueError("Введите ключ для шифрования XOR")
                encrypted = EncryptionManager.encrypt_xor(data, password)
            elif algorithm == "base64":
                encrypted = EncryptionManager.encrypt_base64(data)
            else:
                raise ValueError(f"Неизвестный алгоритм: {algorithm}")
            return EncryptionManager.serialize_encrypted_data(encrypted), algorithm

        def on_success(result):
            serialized, used_algorithm = result
            self.encrypt_result.config(state="normal")
            self.encrypt_result.delete("1.0", tk.END)
            self.encrypt_result.insert("1.0", serialized)
            self.encrypt_result.config(state="disabled")
            self.show_toast("✅ Шифрование успешно завершено!")
            self.log_manager.add_entry("encryption", "success", {"algorithm": used_algorithm})

        notice = None
        if algorithm == "xor":
            notice = ("showwarning", "⚠️ Внимание",
                      "XOR НЕ ЯВЛЯЕТСЯ НАДЁЖНЫМ ШИФРОВАНИЕМ!\nИспользуйте только для образовательных целей.")
        elif algorithm == "base64":
            notice = ("showinfo", "ℹ️ Информация",
                      "Base64 - это кодирование, НЕ шифрование!\nДанные легко декодируются без пароля.")
        self._run_crypto_job(work, on_success, "❌ Ошибка шифрования", notice=notice)

    def _start_decryption(self):
        """Запускает дешифрование в фоне; прежний результат очищается заранее."""
        if self._crypto_task_active():
            messagebox.showwarning("⏳ Операция выполняется", "Дождитесь завершения текущей криптографической операции.")
            return
        serialized = self.decrypt_input.get("1.0", tk.END).strip()
        if not serialized:
            messagebox.showerror("❌ Ошибка дешифрования", "Введите зашифрованные данные или загрузите файл")
            return
        password = self.decrypt_password.get()
        self._clear_decrypt_result()

        def work():
            encrypted_data = EncryptionManager.deserialize_encrypted_data(serialized)
            algorithm = encrypted_data.get("algorithm", "aes_256_cbc")
            methods = {
                "aes_256_cbc": EncryptionManager.decrypt_aes_cbc,
                "aes_256_gcm": EncryptionManager.decrypt_aes_gcm,
                "aes_256_ctr": EncryptionManager.decrypt_aes_ctr,
                "aes_256_ofb": EncryptionManager.decrypt_aes_ofb,
                "chacha20": EncryptionManager.decrypt_chacha20,
                "chacha20_poly1305": EncryptionManager.decrypt_chacha20_poly1305,
            }
            if algorithm in methods:
                if not password:
                    raise ValueError("Введите пароль для дешифрования")
                decrypted = methods[algorithm](encrypted_data, password)
            elif algorithm == "xor":
                decrypted = EncryptionManager.decrypt_xor(encrypted_data)
            elif algorithm == "base64":
                decrypted = EncryptionManager.decrypt_base64(encrypted_data)
            else:
                raise ValueError(f"Неизвестный или неподдерживаемый алгоритм: {algorithm}")
            return decrypted, algorithm

        def on_success(result):
            decrypted, used_algorithm = result
            self.decrypt_result_data = decrypted
            self.decrypt_result.config(state="normal")
            self.decrypt_result.delete("1.0", tk.END)
            try:
                text = decrypted.decode("utf-8")
            except UnicodeDecodeError:
                self._display_binary_data(decrypted)
                self.decrypt_result_type = "binary"
            else:
                self.decrypt_result.insert("1.0", text)
                self.decrypt_result_type = "text"
            self.decrypt_result.config(state="disabled")
            if used_algorithm == "xor":
                messagebox.showwarning(
                    "⚠️ Внимание",
                    "Данные расшифрованы алгоритмом XOR.\nXOR НЕ ЯВЛЯЕТСЯ НАДЁЖНЫМ ШИФРОВАНИЕМ!",
                )
            self.show_toast("✅ Дешифрование успешно завершено!")
            self.log_manager.add_entry("decryption", "success", {"algorithm": used_algorithm})

        self._run_crypto_job(
            work, on_success, "❌ Ошибка дешифрования",
            "\n\nВозможные причины:\n• Неверный пароль\n• Повреждённые данные\n• Несовместимый алгоритм шифрования",
        )

    def _display_binary_data(self, data: bytes):
        """Отображает информацию о бинарных данных в поле результата"""
        info = EncryptionManager.identify_data_type(data)
        display_text = f"ТИП ДАННЫХ: {info['type'].upper()}\n\n"

        if info['type'] == 'image':
            display_text += f"Формат: {info['format']}\n"
            display_text += f"Размер: {info['dimensions']}\n"
            display_text += f"Режим: {info['mode']}\n"
            display_text += f"Размер файла: {info['size']} байт"
        elif info['type'] == 'audio':
            display_text += f"Каналы: {info['channels']}\n"
            display_text += f"Частота: {info['sample_rate']} Гц\n"
            display_text += f"Длительность: {info['duration']}\n"
            display_text += f"Размер файла: {info['size']} байт"
        elif info['type'] == 'archive':
            display_text += f"Тип архива: {info['type']}\n"
            display_text += f"Размер: {info['size']} байт"
        elif info['type'] == 'binary':
            display_text += f"Размер: {info['size']} байт\n"
            display_text += f"\nПервые 32 байта (hex):\n{data[:32].hex(' ')}"

        self.decrypt_result.insert("1.0", display_text)

    def _save_encrypted_data(self):
        """Сохраняет зашифрованные данные в файл"""
        data = self.encrypt_result.get("1.0", tk.END).strip()
        if not data:
            messagebox.showwarning("⚠️ Нет данных", "Нет зашифрованных данных для сохранения")
            return

        filepath = filedialog.asksaveasfilename(
            title="Сохранить зашифрованные данные",
            defaultextension=".ongcrypt",
            filetypes=[
                ("Occultong Encrypted", "*.ongcrypt"),
                ("JSON", "*.json"),
                ("Все файлы", "*.*")
            ],
            initialdir=self.last_open_dir
        )

        if filepath:
            try:
                # Если это .ongcrypt, сохраняем с сигнатурой
                if filepath.endswith('.ongcrypt'):
                    encrypted_data = EncryptionManager.deserialize_encrypted_data(data)
                    EncryptionManager.save_encrypted_file(encrypted_data, filepath)
                else:
                    # Сохраняем как обычный JSON
                    with open(filepath, 'w', encoding='utf-8') as f:
                        f.write(data)

                self.last_open_dir = os.path.dirname(filepath)
                self.show_toast(f"✅ Данные сохранены: {os.path.basename(filepath)}")
                self.log_manager.add_entry("file_save", "success", {"path": filepath, "type": "encrypted"})
            except Exception as e:
                messagebox.showerror("❌ Ошибка сохранения", str(e))
                self.log_manager.add_entry("file_save", "error", {"error": str(e)})

    def _load_encrypted_file(self):
        """Загружает зашифрованные данные из файла"""
        filepath = filedialog.askopenfilename(
            title="Загрузить зашифрованные данные",
            filetypes=[
                ("Occultong Encrypted", "*.ongcrypt"),
                ("JSON", "*.json"),
                ("Все файлы", "*.*")
            ],
            initialdir=self.last_open_dir
        )

        if filepath:
            try:
                if filepath.endswith('.ongcrypt'):
                    encrypted_data = EncryptionManager.load_encrypted_file(filepath)
                    serialized = EncryptionManager.serialize_encrypted_data(encrypted_data)
                else:
                    with open(filepath, 'r', encoding='utf-8') as f:
                        serialized = f.read()

                self.decrypt_input.delete("1.0", tk.END)
                self.decrypt_input.insert("1.0", serialized)
                self.last_open_dir = os.path.dirname(filepath)
                self.show_toast(f"✅ Данные загружены: {os.path.basename(filepath)}")
                self.log_manager.add_entry("file_load", "success", {"path": filepath, "type": "encrypted"})
            except Exception as e:
                messagebox.showerror("❌ Ошибка загрузки", str(e))
                self.log_manager.add_entry("file_load", "error", {"error": str(e)})

    def _copy_decrypt_result(self):
        """Копирует результат дешифрования в буфер обмена"""
        if not hasattr(self, 'decrypt_result_data') or not self.decrypt_result_data:
            messagebox.showwarning("⚠️ Нет данных", "Нет данных для копирования")
            return

        try:
            # Пытаемся скопировать как текст
            text = self.decrypt_result_data.decode('utf-8')
            self.root.clipboard_clear()
            self.root.clipboard_append(text)
            self.show_toast("✅ Результат скопирован в буфер обмена")
        except UnicodeDecodeError:
            messagebox.showinfo(
                "ℹ️ Бинарные данные",
                "Результат содержит бинарные данные.\n"
                "Используйте кнопку 'Сохранить' для сохранения в файл."
            )

    def _save_decrypt_result(self):
        """Сохраняет результат дешифрования в файл"""
        if not hasattr(self, 'decrypt_result_data') or not self.decrypt_result_data:
            messagebox.showwarning("⚠️ Нет данных", "Нет данных для сохранения")
            return

        # Определяем тип данных для предложения правильного расширения
        info = EncryptionManager.identify_data_type(self.decrypt_result_data)
        default_ext = ".txt"
        filetypes = [("Все файлы", "*.*")]

        if info['type'] == 'image':
            default_ext = f".{info['format'].lower()}"
            filetypes.insert(0, (f"Изображение {info['format']}", f"*{default_ext}"))
        elif info['type'] == 'audio':
            default_ext = ".wav"
            filetypes.insert(0, ("Аудио WAV", "*.wav"))
        elif info['type'] == 'text':
            default_ext = ".txt"
            filetypes.insert(0, ("Текст", "*.txt"))
            filetypes.insert(1, ("JSON", "*.json"))

        filepath = filedialog.asksaveasfilename(
            title="Сохранить расшифрованные данные",
            defaultextension=default_ext,
            filetypes=filetypes,
            initialdir=self.last_open_dir
        )

        if filepath:
            try:
                with open(filepath, 'wb') as f:
                    f.write(self.decrypt_result_data)

                self.last_open_dir = os.path.dirname(filepath)
                self.show_toast(f"✅ Данные сохранены: {os.path.basename(filepath)}")
                self.log_manager.add_entry("file_save", "success", {"path": filepath, "type": "decrypted"})
            except Exception as e:
                messagebox.showerror("❌ Ошибка сохранения", str(e))
                self.log_manager.add_entry("file_save", "error", {"error": str(e)})

    def validate_before_hide(self) -> bool:
        import os
        img_path = self.img_path.get()
        if not img_path or not os.path.exists(img_path):
            messagebox.showerror("❌ Ошибка", "Изображение/контейнер не выбран или не существует")
            return False

        ext = os.path.splitext(img_path)[1].lower()
        method = self.method_var.get()
        if method == "jpeg_dct" and ext not in (".jpg", ".jpeg"):
            messagebox.showerror("❌ Ошибка", "Метод JPEG DCT поддерживает только входные файлы .jpg/.jpeg.")
            return False
        if ext == ".wav":
            # WAV: не проверяем размер изображения.
            pass
        else:
            try:
                w, h, total_bits = ImageProcessor.get_image_info(img_path)
                if w < 100 or h < 100:
                    if messagebox.askyesno("⚠️ Предупреждение",
                                           "Изображение слишком маленькое. Рекомендуется использовать изображения размером не менее 100x100 пикселей.\
Все равно продолжить?"):
                        pass
                    else:
                        return False
            except Exception as e:
                messagebox.showerror("❌ Ошибка", f"Ошибка проверки изображения: {str(e)}")
                return False

        # Дальнейшая проверка без изменений:
        if self.data_type.get() == "text":
            text = self.text_input.get("1.0", tk.END).strip()
            if not text:
                messagebox.showerror("❌ Ошибка", "Текст для скрытия не введён")
                return False
        else:
            file_path = self.file_path_var.get()
            if not file_path or not os.path.exists(file_path):
                messagebox.showerror("❌ Ошибка", "Файл для скрытия не выбран или не существует")
                return False

        return True

    def start_hide(self) -> None:
        if self.buttons_disabled:
            return
        job = self._prepare_hide_job()
        if job is None:
            return
        cancel_event = threading.Event()
        self.cancel_event = cancel_event
        self._active_cancel_event = cancel_event
        job["cancel_event"] = cancel_event
        self.set_progress_mode(True, "⏳ Подготовка данных...")
        self.toggle_buttons(False)
        try:
            self.operation_thread = threading.Thread(target=self.hide_data, args=(job,), daemon=True)
            self.operation_thread.start()
        except Exception as e:
            self.set_progress_mode(False)
            self.toggle_buttons(True)
            messagebox.showerror("❌ Ошибка", f"Не удалось запустить операцию: {e}")

    def _prepare_hide_job(self):
        """Считывает параметры Tk в главном потоке до запуска обработчика."""
        if not self.validate_before_hide():
            return None
        img_path = self.img_path.get().strip()
        data_type = self.data_type.get()
        text = None
        file_path = None
        if data_type == "text":
            text = self.text_input.get("1.0", tk.END).strip()
            if not text:
                messagebox.showerror("❌ Ошибка", "Текст для скрытия не введён")
                return None
        else:
            file_path = self.file_path_var.get().strip()
            if not file_path or not os.path.isfile(file_path):
                messagebox.showerror("❌ Ошибка", "Файл для скрытия не выбран или не существует")
                return None

        password = self.stego_password.get()
        if not password:
            messagebox.showerror("❌ Ошибка", "Введите пароль стеганографии. Он потребуется для извлечения данных.")
            return None

        ext = os.path.splitext(img_path)[1].lower()
        method = self.method_var.get()
        if ext == ".wav":
            output = filedialog.asksaveasfilename(
                title="💾 Сохранить аудио с данными",
                defaultextension=".wav",
                filetypes=[("WAV аудиофайлы", "*.wav")],
                initialdir=self.last_save_dir
            )
        elif method == "jpeg_dct":
            output = filedialog.asksaveasfilename(
                title="💾 Сохранить JPEG с данными",
                defaultextension=".jpg",
                filetypes=[("JPEG изображения", "*.jpg *.jpeg")],
                initialdir=self.last_save_dir
            )
        else:
            output = filedialog.asksaveasfilename(
                title="💾 Сохранить изображение с данными",
                defaultextension=".png",
                filetypes=[("PNG изображения", "*.png")],
                initialdir=self.last_save_dir
            )
        if not output:
            return None
        if method == "jpeg_dct" and os.path.splitext(output)[1].lower() not in (".jpg", ".jpeg"):
            messagebox.showerror("❌ Ошибка", "Для метода JPEG DCT выходной файл должен иметь расширение .jpg или .jpeg.")
            return None
        self.last_save_dir = os.path.dirname(output)
        return {
            "img_path": img_path,
            "data_type": data_type,
            "text": text,
            "file_path": file_path,
            "password": password,
            "output": output,
            "method": method,
            "compression_level": self.compression_level.get(),
            "auto_backup": bool(self.settings.get("auto_backup", True)),
        }

    def _post_to_ui(self, callback, *args) -> bool:
        """Безопасно планирует изменение Tk-виджетов в главном цикле."""
        if self._closing:
            return False
        # Единственная точка входа из рабочих потоков в Tk — очередь,
        # которую разбирает главный поток в _drain_ui_queue.
        self._ui_queue.put_nowait((callback, args))
        return True

    def _drain_ui_queue(self) -> None:
        """Выполняет отложенные UI-callback'и только в главном потоке."""
        self._ui_pump_id = None
        if self._closing:
            return
        while not self._closing:
            try:
                callback, args = self._ui_queue.get_nowait()
            except queue.Empty:
                break
            try:
                callback(*args)
            except tk.TclError:
                if self._closing:
                    return
                traceback.print_exc()
            except Exception:
                traceback.print_exc()
                try:
                    self.log_manager.add_entry(
                        "system_error", "error",
                        {"error_type": "UI callback", "error_message": traceback.format_exc(limit=3)}
                    )
                except Exception:
                    pass
        if not self._closing:
            try:
                self._ui_pump_id = self.root.after(50, self._drain_ui_queue)
            except tk.TclError:
                pass

    def _update_operation_progress(self, progress: float, status_text: str) -> None:
        self.progress_var.set(progress)
        self.status_label.config(text=status_text)

    def _finish_operation(self, cancel_event=None) -> None:
        if cancel_event is None or cancel_event is getattr(self, '_active_cancel_event', None):
            self._active_cancel_event = None
        self.set_progress_mode(False)
        self.toggle_buttons(True)

    def hide_data(self, job) -> None:
        """Фоновая часть скрытия: не читает и не изменяет Tk-виджеты напрямую."""
        try:
            cancel_event = job.get("cancel_event") or self.cancel_event
            img_path = job["img_path"]
            data_type = job["data_type"]
            output = job["output"]
            password = job["password"]
            method = job["method"]
            if not os.path.isfile(img_path):
                raise ValueError("❌ Изображение не выбрано или не существует")
            if data_type == "text":
                data = job["text"].encode('utf-8')
            else:
                file_path = job["file_path"]
                if not file_path or not os.path.isfile(file_path):
                    raise ValueError("❌ Файл для скрытия не выбран или не существует")
                with open(file_path, 'rb') as f:
                    data = f.read()

            if job["auto_backup"]:
                backup_path = Utils.create_backup(img_path)
                if backup_path:
                    self._post_to_ui(self._record_backup_created, img_path, backup_path)

            ext = os.path.splitext(img_path)[1].lower()
            required_space_mb = os.path.getsize(img_path) / (1024 * 1024) * 1.1
            free_space_mb = Utils.get_free_space_mb(os.path.dirname(output) or '.')
            if free_space_mb < required_space_mb:
                raise ValueError(
                    f"❌ Недостаточно свободного места на диске.\n"
                    f"Требуется: {Utils.format_size(required_space_mb * 1024 * 1024)}\n"
                    f"Доступно: {Utils.format_size(free_space_mb * 1024 * 1024)}")

            start_time = time.time()

            def progress_callback(progress: float) -> None:
                if cancel_event.is_set():
                    raise InterruptedError("Операция отменена пользователем")
                current_time = time.time()
                if current_time - self.last_progress_update_time < 0.1 and progress < 100:
                    return
                self.last_progress_update_time = current_time
                elapsed_time = current_time - start_time
                speed = (len(data) * (progress / 100)) / elapsed_time if elapsed_time > 0 else 0
                status = f"⏳ Скрытие данных... {progress:.1f}% | Скорость: {Utils.format_size(speed)}/с"
                self._post_to_ui(self._update_operation_progress, progress, status)

            ImageProcessor.hide_data(
                img_path,
                data,
                password,
                output,
                method=method,
                compression_level=job["compression_level"],
                progress_callback=progress_callback,
                cancel_event=cancel_event
            )
            details = {
                "method": method,
                "data_type": data_type,
                "data_size": len(data),
                "container": img_path,
                "output": output,
                "is_audio": ext == ".wav",
            }
            self._post_to_ui(self._finish_hide_success, details)
        except Exception as e:
            self._post_to_ui(self._finish_hide_error, str(e), isinstance(e, InterruptedError))
        finally:
            self._post_to_ui(self._finish_operation, cancel_event)

    def _record_backup_created(self, original: str, backup: str) -> None:
        self.log_manager.add_entry("backup_created", "success",
                                   {"original": original, "backup": backup})

    def _finish_hide_success(self, details: dict) -> None:
        output = details["output"]
        self.stego_password.set("")
        self.analytics_manager.record_operation(
            "hide", True, method=details["method"],
            file_type=os.path.splitext(details["container"])[1].lower())
        self.log_manager.add_entry("hide", "success", {k: v for k, v in details.items() if k != "is_audio"})
        self.operations_count += 1
        self.operations_label.config(text=f"📊 Операций: {self.operations_count}")
        messagebox.showinfo(
            "✅ Успех",
            f"🎉 Данные успешно скрыты в {'аудиофайле' if details['is_audio'] else 'изображении'}!\n"
            f"Файл сохранён: {output}"
        )
        if messagebox.askyesno("📂 Открыть папку", "Открыть папку с сохраненным файлом?"):
            Utils.open_in_file_manager(output)

    def _finish_hide_error(self, error_text: str, was_cancelled: bool = False) -> None:
        if was_cancelled:
            messagebox.showinfo("⛔ Отмена", "Операция скрытия данных была отменена.")
            self.log_manager.add_entry("hide", "error", {"error": "Операция отменена пользователем"})
            return
        error_msg = f"Произошла ошибка при скрытии данных:\n{error_text}"
        lowered = error_text.lower()
        if "too small" in lowered or "слишком мало" in lowered:
            error_msg += (
                "\n💡 Возможные причины:\n- Изображение слишком маленькое для объема данных.\n"
                "- Выбран неверный метод скрытия."
                "\n🛠️ Решения:\n- Используйте изображение большего размера.\n"
                "- Попробуйте другой метод скрытия данных."
            )
        elif "not enough space" in lowered or "недостаточно" in lowered:
            error_msg += (
                "\n💡 Возможные причины:\n- Недостаточно свободного места на диске."
                "\n🛠️ Решения:\n- Освободите место на диске и повторите попытку."
            )
        elif "file not found" in lowered or "не найден" in lowered:
            error_msg += (
                "\n💡 Возможные причины:\n- Указанный файл не существует или был перемещен."
                "\n🛠️ Решения:\n- Проверьте путь к файлу и повторите попытку."
            )
        messagebox.showerror("❌ Ошибка", error_msg)
        self.log_manager.add_entry("hide", "error", {"error": error_text})

    def _discard_temporary_extraction(self) -> None:
        """Удаляет только созданный приложением временный файл результата."""
        lock = getattr(self, '_temp_extraction_lock', None) or threading.Lock()
        self._temp_extraction_lock = lock
        with lock:
            paths = {getattr(self, 'temp_extracted_file', None),
                     getattr(self, '_pending_temp_extraction', None)}
            self.temp_extracted_file = None
            self._pending_temp_extraction = None
        for temp_path in paths:
            if not temp_path or not os.path.isfile(temp_path):
                continue
            try:
                os.unlink(temp_path)
            except OSError:
                pass

    def _register_pending_temp(self, path: str) -> None:
        """Фиксирует файл до передачи в UI, чтобы закрытие окна его не потеряло."""
        lock = getattr(self, '_temp_extraction_lock', None) or threading.Lock()
        self._temp_extraction_lock = lock
        with lock:
            self._pending_temp_extraction = path

    def _claim_pending_temp(self, path: str) -> bool:
        lock = getattr(self, '_temp_extraction_lock', None) or threading.Lock()
        self._temp_extraction_lock = lock
        with lock:
            if getattr(self, '_pending_temp_extraction', None) != path:
                return False
            self._pending_temp_extraction = None
            return True

    @staticmethod
    def _guess_binary_extension(data: bytes) -> str:
        signatures = (
            (b'\x89PNG\r\n\x1a\n', '.png'),
            (b'\xff\xd8\xff', '.jpg'),
            (b'GIF87a', '.gif'), (b'GIF89a', '.gif'),
            (b'BM', '.bmp'), (b'%PDF-', '.pdf'),
            (b'PK\x03\x04', '.zip'), (b'\x1f\x8b\x08', '.gz'),
            (b'Rar!\x1a\x07', '.rar'), (b'7z\xbc\xaf\x27\x1c', '.7z'),
            (b'%!PS', '.ps'), (b'\x7fELF', '.elf'),
            (b'\x00\x00\x01\x00', '.ico'), (b'ID3', '.mp3'),
            (b'OggS', '.ogg'), (b'fLaC', '.flac'),
            (b'SQLite format 3\x00', '.sqlite'),
        )
        for magic, extension in signatures:
            if data.startswith(magic):
                return extension
        if len(data) >= 12 and data[:4] == b'RIFF':
            return {b'WEBP': '.webp', b'WAVE': '.wav', b'AVI ': '.avi'}.get(data[8:12], '.bin')
        return '.bin'

    def start_extract(self) -> None:
        if self.buttons_disabled:
            return
        path = self.extract_img_path.get().strip()
        if not path or not os.path.isfile(path):
            messagebox.showerror("❌ Ошибка", "Файл не выбран или не существует")
            return
        password = self.extract_stego_password.get()
        if not password:
            messagebox.showerror("❌ Ошибка", "Введите пароль стеганографии, использованный при скрытии данных.")
            return
        cancel_event = threading.Event()
        self.cancel_event = cancel_event
        self._active_cancel_event = cancel_event
        job = {"path": path, "password": password, "cancel_event": cancel_event}
        self._clear_extracted_result(clear_password=True)
        self.set_progress_mode(True, "⏳ Подготовка к извлечению...")
        self.toggle_buttons(False)
        try:
            self.operation_thread = threading.Thread(target=self.extract_data, args=(job,), daemon=True)
            self.operation_thread.start()
        except Exception as e:
            self.set_progress_mode(False)
            self.toggle_buttons(True)
            messagebox.showerror("❌ Ошибка", f"Не удалось запустить операцию: {e}")

    def extract_data(self, job) -> None:
        """Фоновая часть извлечения: UI обновляется только через главный поток."""
        cancel_event = job.get("cancel_event") or self.cancel_event
        try:
            path = job["path"]
            password = job["password"]
            if not os.path.isfile(path):
                raise ValueError("❌ Файл не выбран или не существует")

            def progress_callback(progress, message=None):
                if cancel_event.is_set():
                    raise InterruptedError("Операция отменена пользователем")
                current_time = time.time()
                if current_time - self.last_progress_update_time < 0.1 and progress < 100:
                    return
                self.last_progress_update_time = current_time
                status_text = message if message else f"⏳ Извлечение данных... {progress:.1f}%"
                self._post_to_ui(self._update_operation_progress, progress, status_text)

            ext = os.path.splitext(path)[1].lower()
            if ext == ".wav":
                extracted = ImageProcessor.extract_data(
                    path,
                    password,
                    "audio_lsb",
                    progress_callback,
                    cancel_event
                )
                method = "audio_lsb"
            else:
                extracted = ImageProcessor.extract_data(
                    path,
                    password,
                    None,
                    progress_callback,
                    cancel_event
                )
                method = "auto_detect"

            digest = hashlib.sha256(extracted).hexdigest()
            try:
                text = extracted.decode('utf-8')
                self._post_to_ui(self._finish_extract_text, text, digest, method, ext, path)
            except UnicodeDecodeError:
                tmp_file_path = None
                try:
                    with tempfile.NamedTemporaryFile(
                        delete=False, dir=_secure_temp_directory()
                    ) as tmp_file:
                        tmp_file_path = tmp_file.name
                        # регистрируем ДО записи: сбой/закрытие во время записи
                        # не оставит безымянный временный файл
                        self._register_pending_temp(tmp_file_path)
                        tmp_file.write(extracted)
                    extension = self._guess_binary_extension(extracted)
                    new_name = tmp_file_path + extension
                    os.replace(tmp_file_path, new_name)
                    tmp_file_path = new_name
                    self._register_pending_temp(tmp_file_path)
                except Exception:
                    self._discard_temporary_extraction()
                    raise
                if not self._post_to_ui(
                    self._finish_extract_binary, tmp_file_path, len(extracted),
                    digest, method, ext, path
                ):
                    self._claim_pending_temp(tmp_file_path)
                    try:
                        os.unlink(tmp_file_path)
                    except OSError:
                        pass
        except Exception as e:
            self._post_to_ui(self._finish_extract_error, str(e), isinstance(e, InterruptedError))
        finally:
            self._post_to_ui(self._finish_operation, cancel_event)

    def _clear_extracted_result(self, clear_password: bool = False) -> None:
        """Убирает прошлый результат, чтобы при ошибке не остались доступны старые секреты."""
        self._discard_temporary_extraction()
        self.current_extracted = None
        self.last_extracted_hash = None
        if getattr(self, "result_text", None) is not None:
            self.result_text.config(state='normal')
            self.result_text.delete("1.0", tk.END)
            self.result_text.config(state='disabled')
        for name in ("copy_button", "save_button", "copy_hash_button", "open_file_button"):
            button = getattr(self, name, None)
            if button is not None:
                try:
                    button.config(state="disabled")
                except tk.TclError:
                    pass
        if clear_password:
            try:
                self.extract_stego_password.set("")
            except tk.TclError:
                pass

    def _finish_extract_text(self, text: str, digest: str, method: str,
                             file_ext: str, path: str) -> None:
        self._discard_temporary_extraction()
        self.current_extracted = ('text', text)
        self.last_extracted_hash = digest
        self.result_text.config(state='normal')
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert("1.0", text)
        self.result_text.config(state='disabled')
        self.copy_button.config(state="normal")
        self.save_button.config(state="normal")
        self.copy_hash_button.config(state="normal")
        self.open_file_button.config(state="disabled")
        self._finish_extract_bookkeeping(method, file_ext, path, len(text.encode('utf-8')), "text")
        self.show_toast("✅ Текст успешно извлечён")

    def _finish_extract_binary(self, tmp_file_path: str, data_size: int, digest: str,
                               method: str, file_ext: str, path: str) -> None:
        if not self._claim_pending_temp(tmp_file_path):
            try:
                os.unlink(tmp_file_path)
            except OSError:
                pass
            return
        self._discard_temporary_extraction()
        self.temp_extracted_file = tmp_file_path
        self.current_extracted = ('binary', tmp_file_path)
        self.last_extracted_hash = digest
        self.result_text.config(state='normal')
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert(
            "1.0",
            f"📦 Бинарные данные: {data_size} байт\n"
            f"🔑 Хеш SHA-256: {digest}\n"
            f"📁 Временный файл: {tmp_file_path}"
        )
        self.result_text.config(state='disabled')
        self.save_button.config(state="normal")
        self.copy_button.config(state="disabled")
        self.copy_hash_button.config(state="normal")
        self.open_file_button.config(state="normal")
        self._finish_extract_bookkeeping(method, file_ext, path, data_size, "binary")
        self.show_toast("✅ Бинарные данные извлечены")

    def _finish_extract_bookkeeping(self, method: str, file_ext: str, path: str,
                                    data_size: int, data_type: str) -> None:
        self.extract_stego_password.set("")
        self.save_to_history(path)
        self.analytics_manager.record_operation("extract", True, method=method, file_type=file_ext)
        self.log_manager.add_entry("extract", "success", {
            "method": method,
            "data_size": data_size,
            "container": path,
            "data_type": data_type
        })
        self.operations_count += 1
        self.operations_label.config(text=f"📊 Операций: {self.operations_count}")

    def _finish_extract_error(self, error_text: str, was_cancelled: bool = False) -> None:
        if was_cancelled:
            messagebox.showinfo("⛔ Отмена", "Операция извлечения данных была отменена.")
            self.log_manager.add_entry("extract", "error", {"error": "Операция отменена пользователем"})
            return
        error_msg = f"Произошла ошибка при извлечении данных:\n{error_text}"
        lowered = error_text.lower()
        if "incorrect data length" in lowered or "некорректная длина данных" in lowered:
            error_msg += (
                "\n💡 Возможные причины:\n- В изображении нет скрытых данных.\n"
                "- Использован неверный пароль (если применяется).\n"
                "- Изображение повреждено или изменено после скрытия данных."
                "\n🛠️ Решения:\n- Убедитесь, что вы используете правильное изображение.\n"
                "- Проверьте правильность введенного пароля.\n"
                "- Попробуйте извлечь данные другим методом."
            )
        elif "file not found" in lowered or "не найден" in lowered:
            error_msg += (
                "\n💡 Возможные причины:\n- Указанный файл не существует или был перемещен."
                "\n🛠️ Решения:\n- Проверьте путь к файлу и повторите попытку."
            )
        messagebox.showerror("❌ Ошибка", error_msg)
        self.log_manager.add_entry("extract", "error", {"error": error_text})

    def save_extracted(self) -> None:
        if not self.current_extracted:
            messagebox.showerror("❌ Ошибка", "Сначала извлеките данные")
            return

        data_type, content = self.current_extracted
        if data_type == 'text':
            path = filedialog.asksaveasfilename(
                defaultextension=".txt",
                filetypes=[("Текстовые файлы", "*.txt"), ("Все файлы", "*.*")],
                initialdir=self.last_save_dir
            )
            if path:
                try:
                    _atomic_write_bytes(path, content.encode("utf-8"))
                    self.last_save_dir = os.path.dirname(path)
                    messagebox.showinfo("✅ Сохранено", f"Текст сохранён в файл: {path}")
                    self.log_manager.add_entry("save_extracted", "success", {"file": path, "type": "text"})
                except (OSError, UnicodeError) as exc:
                    self.log_manager.add_entry("save_extracted", "error", {"file": path, "error": str(exc)})
                    messagebox.showerror("❌ Ошибка сохранения", f"Не удалось сохранить файл:\n{exc}")
        else:
            mime_type, encoding = mimetypes.guess_type(content)
            default_ext = ".bin"
            filetypes = [("Бинарные файлы", "*.bin"), ("Все файлы", "*.*")]
            if mime_type:
                ext = mimetypes.guess_extension(mime_type)
                if ext:
                    default_ext = ext
                    desc = mime_type.split('/')[0].capitalize() + " файлы"
                    filetypes.insert(0, (desc, f"*{ext}"))

            path = filedialog.asksaveasfilename(
                defaultextension=default_ext,
                filetypes=filetypes,
                initialdir=self.last_save_dir
            )
            if path:
                try:
                    if os.path.abspath(content) != os.path.abspath(path):
                        shutil.copy(content, path)
                    self.last_save_dir = os.path.dirname(path)
                    messagebox.showinfo("✅ Сохранено", f"Данные сохранены в файл: {path}")
                    self.log_manager.add_entry("save_extracted", "success", {"file": path, "type": "binary"})
                except OSError as exc:
                    self.log_manager.add_entry("save_extracted", "error", {"file": path, "error": str(exc)})
                    messagebox.showerror("❌ Ошибка сохранения", f"Не удалось сохранить данные:\n{exc}")

    def copy_extracted(self) -> None:
        if not self.current_extracted:
            messagebox.showerror("❌ Ошибка", "Нет данных для копирования")
            return

        data_type, content = self.current_extracted
        if data_type == 'text':
            self.root.clipboard_clear()
            self.root.clipboard_append(content)
            self.status_label.config(text="📋 Текст скопирован в буфер обмена")
            self.show_toast("✅ Скопировано в буфер обмена")
            self.log_manager.add_entry("copy_extracted", "success", {"type": "text", "length": len(content)})
        else:
            messagebox.showwarning("⚠️ Внимание", "Бинарные данные нельзя скопировать в буфер")

    def open_extracted_file(self) -> None:
        if not self.current_extracted:
            return
        data_type, content = self.current_extracted
        if data_type == 'binary' and content and os.path.exists(content):
            Utils.open_in_default_app(content)
            self.log_manager.add_entry("open_extracted_file", "success", {"file": content})
        else:
            messagebox.showwarning("❌ Нет файла", "Нет бинарного файла для открытия.")

    def copy_extracted_hash(self) -> None:
        if self.last_extracted_hash:
            self.root.clipboard_clear()
            self.root.clipboard_append(self.last_extracted_hash)
            self.show_toast("✅ Хеш скопирован в буфер обмена")
            self.log_manager.add_entry("copy_hash", "success", {"hash": self.last_extracted_hash[:16] + "..."})

    def set_progress_mode(self, active: bool, message: str = None) -> None:
        if active:
            self.progress_bar.pack(fill=tk.X, side=tk.LEFT, expand=True)
            self.cancel_button.pack(side=tk.RIGHT, padx=(10, 0))
            self.progress_var.set(0)
            self.progress_bar.start_animation()
            if message:
                self.status_label.config(text=message)
                self.status_indicator.config(fg=self.colors["warning"])
        else:
            self.progress_bar.stop_animation()
            self.progress_bar.pack_forget()
            self.cancel_button.pack_forget()
            self.progress_var.set(0)
            self.status_label.config(text="✅ Готов к работе")
            self.status_indicator.config(fg=self.colors["success"])

    def toggle_buttons(self, enable: bool) -> None:
        self.buttons_disabled = not enable
        state = "normal" if enable else "disabled"

        # Основные кнопки
        if hasattr(self, 'hide_button'):
            self.hide_button.config(state=state)
        if hasattr(self, 'extract_button'):
            self.extract_button.config(state=state)

        # Кнопки извлечения
        if enable and self.current_extracted:
            data_type, content = self.current_extracted
            if hasattr(self, 'save_button'):
                self.save_button.config(state="normal")
            if hasattr(self, 'copy_hash_button'):
                self.copy_hash_button.config(state="normal")
            if data_type == 'text':
                if hasattr(self, 'copy_button'):
                    self.copy_button.config(state="normal")
                if hasattr(self, 'open_file_button'):
                    self.open_file_button.config(state="disabled")
            else:
                if hasattr(self, 'copy_button'):
                    self.copy_button.config(state="disabled")
                if hasattr(self, 'open_file_button'):
                    self.open_file_button.config(state="normal")
        else:
            if hasattr(self, 'save_button'):
                self.save_button.config(state=state if self.current_extracted else "disabled")
            if hasattr(self, 'copy_button'):
                self.copy_button.config(
                    state=state if (self.current_extracted and self.current_extracted[0] == 'text') else "disabled")
            if hasattr(self, 'open_file_button'):
                self.open_file_button.config(
                    state=state if (self.current_extracted and self.current_extracted[0] == 'binary') else "disabled")
            if hasattr(self, 'copy_hash_button'):
                self.copy_hash_button.config(state=state if self.current_extracted else "disabled")

        # Кнопки настроек
        if hasattr(self, 'save_settings_button'):
            self.save_settings_button.config(state=state)
        if hasattr(self, 'reset_settings_button'):
            self.reset_settings_button.config(state=state)

    def cancel_operation(self) -> None:
        cancelled = False
        active = getattr(self, "_active_cancel_event", None)
        thread = getattr(self, "operation_thread", None)
        if active is not None and thread is not None and thread.is_alive():
            active.set()
            cancelled = True
        analysis = getattr(self, "analysis_ui", None)
        if analysis is not None:
            analysis_thread = getattr(analysis, "analysis_thread", None)
            analysis_event = getattr(analysis, "cancel_event", None)
            if analysis_event is not None and analysis_thread is not None and analysis_thread.is_alive():
                analysis_event.set()
                cancelled = True
        batch = getattr(self, "batch_ui", None)
        if batch is not None:
            batch_processor = getattr(batch, "batch_processor", None)
            batch_thread = getattr(batch, "_batch_thread", None)
            batch_event = getattr(batch, "_batch_cancel_event", None)
            if batch_event is not None and batch_thread is not None and batch_thread.is_alive():
                batch_event.set()
                cancelled = True
            if batch_processor is not None and batch_thread is not None and batch_thread.is_alive():
                batch_processor.cancel_processing()
                cancelled = True
        if not cancelled:
            return
        self.status_label.config(text="⛔ Отмена операции...")
        self.status_indicator.config(fg=self.colors["error"])
        self.log_manager.add_entry("operation_cancelled", "info", {})

    def refresh_history(self) -> None:
        for i, lbl in enumerate(self.history_labels):
            if i < len(self.history):
                path = self.history[i]
                truncated_path = Utils.truncate_path(path)
                file_info = Utils.get_file_info(path)
                size_info = f" ({file_info['size_formatted']})" if 'size_formatted' in file_info else ""

                lbl.config(
                    text=f"📌 {i + 1}. {truncated_path}{size_info}",
                    style="History.TLabel"
                )
                lbl.bind("<Button-1>", lambda e, idx=i: self.load_from_history(idx))
                lbl.bind("<Button-3>", lambda e, idx=i: self.show_history_menu(e, idx))
                lbl.bind("<Double-Button-1>", lambda e, p=path: Utils.open_in_default_app(p))
            else:
                lbl.config(text="", cursor="")
                lbl.unbind("<Button-1>")
                lbl.unbind("<Button-3>")
                lbl.unbind("<Double-Button-1>")

    def show_history_menu(self, event, idx: int) -> None:
        if not self.history_menu:
            self.history_menu = tk.Menu(self.root, tearoff=0)
            self.history_menu.add_command(label="🔍 Открыть",
                                          command=lambda: self.load_from_history(self.history_menu.index))
            self.history_menu.add_command(label="🖼️ Предпросмотр",
                                          command=lambda: self.preview_from_history(self.history_menu.index))
            self.history_menu.add_command(label="📁 Открыть папку",
                                          command=lambda: self.open_history_folder(self.history_menu.index))
            self.history_menu.add_separator()
            self.history_menu.add_command(label="🗑️ Удалить из истории",
                                          command=lambda: self.remove_history_item(self.history_menu.index))
        self.history_menu.index = idx
        try:
            self.history_menu.tk_popup(event.x_root, event.y_root)
        finally:
            self.history_menu.grab_release()

    def preview_from_history(self, idx: int) -> None:
        if 0 <= idx < len(self.history):
            path = self.history[idx]
            if os.path.exists(path):
                self.show_image_preview(path)

    def open_history_folder(self, idx: int) -> None:
        if 0 <= idx < len(self.history):
            Utils.open_in_file_manager(self.history[idx])

    def remove_history_item(self, idx: int) -> None:
        if 0 <= idx < len(self.history):
            del self.history[idx]
            self.save_history(self.history)
            self.refresh_history()

    def load_from_history(self, idx: int) -> None:
        if idx < len(self.history):
            path = self.history[idx]
            if os.path.exists(path):
                self._clear_extracted_result()
                self.extract_img_path.set(path)
                self.update_thumbnail(path, self.extract_preview)
            else:
                messagebox.showwarning("❌ Файл не найден", "Файл был перемещён или удалён.")
                del self.history[idx]
                self.refresh_history()

    def change_theme(self, theme_name: str) -> None:
        self.theme_manager.set_theme(theme_name)
        self.colors = self.theme_manager.colors
        self.refresh_history()
        if hasattr(self, 'status_label'):
            self.status_label.config(foreground=self.colors["text_secondary"])
        self.check_theme_contrast()

        # Обновляем цвета для текстовых полей
        if self.text_input:
            self.text_input.config(
                bg=self.colors["card"],
                fg=self.colors["text"],
                insertbackground=self.colors["fg"],
                selectbackground=self.colors["accent"],
                selectforeground="#ffffff"
            )
        if self.result_text:
            self.result_text.config(
                bg=self.colors["card"],
                fg=self.colors["text"],
                insertbackground=self.colors["fg"],
                selectbackground=self.colors["accent"],
                selectforeground="#ffffff"
            )
        if self.toast_label:
            self.toast_label.config(
                bg=self.colors.get("shadow", "#333333"),
                fg=self.colors.get("text", "#ffffff"),
                highlightcolor=self.colors.get("accent", "#58A6FF")
            )

        # Сохраняем настройки
        self.settings["theme"] = theme_name
        self.save_settings()

    def check_theme_contrast(self) -> None:
        c = self.colors
        contrast_ratio = Utils.get_contrast_ratio(c["fg"], c["bg"])
        if contrast_ratio < 4.5:
            print(
                f"⚠️ Предупреждение: Низкая контрастность текста и фона в теме '{self.theme_manager.current_theme}'."
            )

    def save_settings_ui(self) -> None:
        # Обновляем настройки
        self.settings["show_tips"] = self.show_tips_var.get()
        self.settings["auto_backup"] = self.auto_backup_var.get()
        self.settings["confirm_before_exit"] = self.confirm_exit_var.get()

        self.save_settings()
        messagebox.showinfo(
            "✅ Настройки сохранены",
            "Настройки успешно применены.\
Некоторые изменения вступят в силу после перезапуска программы."
        )
        self.log_manager.add_entry("settings_saved", "success", {"settings": "user_interface"})

    def reset_settings(self) -> None:
        if messagebox.askyesno(
                "🔄 Подтверждение сброса",
                "Вы уверены, что хотите сбросить все настройки к значениям по умолчанию?\
Это действие нельзя отменить."
        ):
            try:
                if os.path.exists(CONFIG["SETTINGS_FILE"]):
                    os.remove(CONFIG["SETTINGS_FILE"])
                if os.path.exists(CONFIG["HISTORY_FILE"]):
                    os.remove(CONFIG["HISTORY_FILE"])
                messagebox.showinfo(
                    "🔄 Сброс настроек",
                    "Настройки сброшены. Программа будет закрыта."
                )
                self.log_manager.add_entry("settings_reset", "success", {})
                self._begin_shutdown(save_settings=False)
            except Exception as e:
                messagebox.showerror("❌ Ошибка", f"Не удалось сбросить настройки: {e}")

    def export_settings(self):
        """Экспортирует настройки в файл"""
        path = filedialog.asksaveasfilename(
            title="Экспортировать настройки",
            defaultextension=".json",
            filetypes=[("JSON файлы", "*.json"), ("Все файлы", "*.*")],
            initialdir=self.last_save_dir
        )
        if path:
            try:
                # Экспортируем только пользовательские настройки, без служебных
                export_settings = {
                    "theme": self.settings.get("theme", "Тёмная"),
                    "method": self.settings.get("method", "lsb"),
                    "data_type": self.settings.get("data_type", "text"),
                    "compression_level": self.settings.get("compression_level", 9),
                    "show_tips": self.settings.get("show_tips", True),
                    "auto_backup": self.settings.get("auto_backup", True),
                    "confirm_before_exit": self.settings.get("confirm_before_exit", True),
                    "export_date": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "version": VERSION
                }
                with open(path, 'w', encoding='utf-8') as f:
                    json.dump(export_settings, f, indent=2, ensure_ascii=False)
                messagebox.showinfo("✅ Экспорт", f"Настройки успешно экспортированы в файл:\
{path}")
                self.log_manager.add_entry("settings_exported", "success", {"file": path})
            except Exception as e:
                messagebox.showerror("❌ Ошибка", f"Не удалось экспортировать настройки: {e}")

    def import_settings(self):
        """Импортирует настройки из файла"""
        path = filedialog.askopenfilename(
            title="Импортировать настройки",
            filetypes=[("JSON файлы", "*.json"), ("Все файлы", "*.*")],
            initialdir=self.last_open_dir
        )
        if path:
            try:
                with open(path, 'r', encoding='utf-8') as f:
                    imported_settings = json.load(f)

                # Проверяем версию
                if imported_settings.get("version", "0.0.0") > VERSION:
                    if not messagebox.askyesno("⚠️ Внимание",
                                               "Импортируемые настройки созданы в более новой версии программы.\
                       Это может вызвать проблемы. Продолжить?"):
                        return

                # Обновляем настройки
                for key in ["theme", "method", "data_type", "compression_level",
                            "show_tips", "auto_backup", "confirm_before_exit"]:
                    if key in imported_settings:
                        self.settings[key] = imported_settings[key]

                # Применяем настройки
                self.theme_manager.set_theme(self.settings.get("theme", "Тёмная"))
                self.method_var.set(self.settings.get("method", "lsb"))
                self.data_type.set(self.settings.get("data_type", "text"))
                self.compression_level.set(self.settings.get("compression_level", 9))

                # Обновляем чекбоксы
                if hasattr(self, 'show_tips_var'):
                    self.show_tips_var.set(self.settings.get("show_tips", True))
                if hasattr(self, 'auto_backup_var'):
                    self.auto_backup_var.set(self.settings.get("auto_backup", True))
                if hasattr(self, 'confirm_exit_var'):
                    self.confirm_exit_var.set(self.settings.get("confirm_before_exit", True))

                # Сохраняем настройки
                self.save_settings()

                messagebox.showinfo("✅ Импорт", "Настройки успешно импортированы.\
Некоторые изменения вступят в силу после перезапуска программы.")
                self.log_manager.add_entry("settings_imported", "success", {"file": path})

            except Exception as e:
                messagebox.showerror("❌ Ошибка", f"Не удалось импортировать настройки: {e}")

    def refresh_statistics(self):
        """Обновляет статистику"""
        # 1. Перезагружаем данные
        self.analytics_manager = AnalyticsManager()
        self.log_manager = HistoryLog()

        # 2. Очищаем содержимое существующей вкладки (НЕ удаляем саму вкладку!)
        for widget in self.statistics_tab.winfo_children():
            widget.destroy()

        # 3. Воссоздаем UI ВНУТРИ существующей вкладки.
        # Этот код повторяет логику из create_statistics_tab, но не создает новую вкладку,
        # а наполняет уже существующую (self.statistics_tab).
        parent_frame = self.statistics_tab

        # Создаем canvas с прокруткой
        stats_canvas = tk.Canvas(parent_frame, bg=self.colors["bg"])
        scrollbar = ttk.Scrollbar(parent_frame, orient="vertical", command=stats_canvas.yview)
        scrollable_frame = ttk.Frame(stats_canvas, style="Card.TFrame")

        scrollable_frame.bind(
            "<Configure>",
            lambda e: stats_canvas.configure(scrollregion=stats_canvas.bbox("all"))
        )

        stats_canvas.create_window((0, 0), window=scrollable_frame, anchor="nw")
        stats_canvas.configure(yscrollcommand=scrollbar.set)

        stats_canvas.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        # Общая статистика
        summary_group = ttk.LabelFrame(
            scrollable_frame,
            text="📈 Общая статистика",
            padding=15,
            style="Card.TLabelframe"
        )
        summary_group.pack(fill=tk.X, pady=(0, 15))

        summary = self.analytics_manager.get_summary()
        log_stats = self.log_manager.get_statistics()

        stats_info = [
            ("Всего операций", log_stats.get("total_operations", 0)),
            ("Успешных операций", log_stats.get("successful_operations", 0)),
            ("Операций с ошибками", log_stats.get("failed_operations", 0)),
            ("Процент успешных", f"{log_stats.get('success_rate', 0):.1f}%"),
            ("Операций скрытия", log_stats.get("operation_stats", {}).get("hide", {}).get("total", 0)),
            ("Операций извлечения", log_stats.get("operation_stats", {}).get("extract", {}).get("total", 0)),
            ("Последняя операция", log_stats.get("last_operation", "Никогда")),
            ("Сессий использования", self.analytics_manager.stats.get("sessions", 0)),
            ("Самый популярный метод", summary.get("most_used_method", "Нет данных")),
            ("Самый часто скрываемый тип файлов", summary.get("most_hidden_file_type", "Нет данных"))
        ]

        for i, (label, value) in enumerate(stats_info):
            row_frame = ttk.Frame(summary_group, style="Card.TFrame")
            row_frame.pack(fill=tk.X, pady=(5, 0))
            ttk.Label(row_frame, text=f"{label}:", font=("Segoe UI", 10, "bold"), style="TLabel").pack(side=tk.LEFT,
                                                                                                       padx=(0, 10))
            ttk.Label(row_frame, text=str(value), font=("Segoe UI", 10), style="Secondary.TLabel").pack(side=tk.LEFT)

        # Статистика по методам
        methods_group = ttk.LabelFrame(scrollable_frame, text="📊 Статистика по методам", padding=15,
                                       style="Card.TLabelframe")
        methods_group.pack(fill=tk.X, pady=(0, 15))
        methods_data = self.analytics_manager.stats.get("methods_used", {})
        if methods_data:
            total = sum(methods_data.values())
            for method, count in methods_data.items():
                method_name = STEGANO_METHODS.get(method, method)
                method_frame = ttk.Frame(methods_group, style="Card.TFrame")
                method_frame.pack(fill=tk.X, pady=(2, 2))
                ttk.Label(method_frame, text=f"{method_name}:", style="TLabel").pack(side=tk.LEFT, padx=(0, 10))
                progress = ttk.Progressbar(method_frame, orient="horizontal", length=200, mode="determinate",
                                           style="TProgressbar")
                progress.pack(side=tk.LEFT, fill=tk.X, expand=True, padx=(0, 10))
                percentage = (count / total * 100) if total > 0 else 0
                progress["value"] = percentage
                ttk.Label(method_frame, text=f"{count} ({percentage:.1f}%)", style="Secondary.TLabel").pack(
                    side=tk.RIGHT)
        else:
            ttk.Label(methods_group, text="Нет данных для отображения", style="Secondary.TLabel").pack(pady=10)

        # История операций
        history_group = ttk.LabelFrame(scrollable_frame, text="📋 История операций", padding=15,
                                       style="Card.TLabelframe")
        history_group.pack(fill=tk.BOTH, expand=True, pady=(0, 15))
        recent_operations = self.log_manager.get_entries(20)
        if recent_operations:
            history_text = scrolledtext.ScrolledText(history_group, height=15, font=("Consolas", 9), wrap=tk.WORD,
                                                     bg=self.colors["card"], fg=self.colors["text"],
                                                     insertbackground=self.colors["fg"],
                                                     selectbackground=self.colors["accent"], selectforeground="#ffffff",
                                                     relief="flat", borderwidth=1)
            history_text.pack(fill=tk.BOTH, expand=True)
            for op in recent_operations:
                status_icon = "✅" if op["status"] == "success" else "❌"
                status_color = "success" if op["status"] == "success" else "error"
                history_text.insert(tk.END, f"{status_icon} {op['formatted_time']} | ", status_color)
                history_text.insert(tk.END, f"{op['operation_type']} | ")
                history_text.insert(tk.END, f"{op['status']}")
                if op["details"]:
                    details_str = " | ".join([f"{k}: {v}" for k, v in op["details"].items()])
                    history_text.insert(tk.END, f"  Детали: {details_str}")
                history_text.insert(tk.END, "\n" + "-" * 80 + "\n")
            history_text.tag_configure("success", foreground=self.colors["success"])
            history_text.tag_configure("error", foreground=self.colors["error"])
            history_text.config(state='disabled')
        else:
            ttk.Label(history_group, text="История операций пуста", style="Secondary.TLabel").pack(pady=10)

        # Кнопки управления
        btn_frame = ttk.Frame(scrollable_frame, style="Card.TFrame")
        btn_frame.pack(pady=20)
        ttk.Button(btn_frame, text="🔄 Обновить статистику", style="TButton", command=self.refresh_statistics).pack(
            side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="📤 Экспортировать статистику", style="TButton", command=self.export_statistics).pack(
            side=tk.LEFT, padx=10)
        ttk.Button(btn_frame, text="🗑️ Очистить историю", style="TButton", command=self.clear_statistics).pack(
            side=tk.LEFT, padx=10)

        # 4. Переключаемся на вкладку, чтобы пользователь видел результат
        self.notebook.select(self.statistics_tab)
        messagebox.showinfo("✅ Обновление", "Статистика успешно обновлена!")

    def export_statistics(self):
        """Экспортирует статистику в файл"""
        path = filedialog.asksaveasfilename(
            title="Экспортировать статистику",
            defaultextension=".json",
            filetypes=[("JSON файлы", "*.json"), ("Все файлы", "*.*")],
            initialdir=self.last_save_dir
        )
        if path:
            try:
                stats_data = {
                    "analytics": self.analytics_manager.stats,
                    "operation_log": self.log_manager.log,
                    "export_date": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "version": VERSION
                }
                with open(path, 'w', encoding='utf-8') as f:
                    json.dump(stats_data, f, indent=2, ensure_ascii=False)
                messagebox.showinfo("✅ Экспорт", f"Статистика успешно экспортирована в файл:\
{path}")
            except Exception as e:
                messagebox.showerror("❌ Ошибка", f"Не удалось экспортировать статистику: {e}")

    def clear_statistics(self):
        """Очищает статистику"""
        if messagebox.askyesno("🗑️ Подтверждение",
                               "Вы уверены, что хотите очистить всю статистику и историю операций?"):
            try:
                # Очищаем файлы
                if os.path.exists("stego_analytics.json"):
                    os.remove("stego_analytics.json")
                if os.path.exists("operation_log.json"):
                    os.remove("operation_log.json")

                # Пересоздаем менеджеры
                self.analytics_manager = AnalyticsManager()
                self.log_manager = HistoryLog()

                # Обновляем вкладку
                if hasattr(self, 'statistics_tab'):
                    for widget in self.statistics_tab.winfo_children():
                        widget.destroy()
                    self.create_statistics_tab()

                messagebox.showinfo("✅ Очистка", "Статистика и история операций успешно очищены!")
            except Exception as e:
                messagebox.showerror("❌ Ошибка", f"Не удалось очистить статистику: {e}")

    def show_help(self) -> None:
        """Показывает помощь"""
        self.notebook.select(self.help_tab)

    def show_container_info(self):
        path = self.img_path.get()
        if not path or not os.path.exists(path):
            messagebox.showwarning("❌ Ошибка", "Сначала выберите контейнер")
            return

        file_info = Utils.get_file_info(path)
        ext = os.path.splitext(path)[1].lower()

        info_text = f"""
    📁 Информация о контейнере
    Имя файла: {file_info['name']}
    Размер: {file_info['size_formatted']}
    Тип: {file_info['type']}
    Дата создания: {file_info['created']}
    Дата изменения: {file_info['modified']}
    """

        if ext in ['.jpg', '.jpeg']:
            info_text += """
    ⚠️ ВАЖНО ДЛЯ JPEG:
    • Для метода JPEG DCT требуется сохранение с качеством 100%
    • Любое пересохранение с качеством < 100% уничтожит скрытые данные
    • Рекомендуется использовать оригинальные JPEG файлы без повторной обработки
    """

        if file_info['type'] == "image":
            info_text += f"""
🖼️ Информация об изображении
Размеры: {file_info.get('dimensions', 'N/A')}
Цветовой режим: {file_info.get('mode', 'N/A')}
"""
        elif file_info['type'] == "audio":
            info_text += f"""
🎵 Информация об аудио
Каналы: {file_info.get('channels', 'N/A')}
Частота дискретизации: {file_info.get('sample_rate', 'N/A')} Hz
Количество сэмплов: {file_info.get('frames', 'N/A')}
Длительность: {file_info.get('duration', 'N/A')}
"""

        messagebox.showinfo("ℹ️ Информация о контейнере", info_text)

    def show_extract_container_info(self):
        """Показывает информацию о контейнере для извлечения"""
        path = self.extract_img_path.get()
        if not path or not os.path.exists(path):
            messagebox.showwarning("❌ Ошибка", "Сначала выберите контейнер")
            return

        self.show_container_info()

    def analyze_extracted_data(self):
        """Анализирует извлеченные данные"""
        if not self.current_extracted:
            messagebox.showwarning("❌ Ошибка", "Сначала извлеките данные")
            return

        data_type, content = self.current_extracted
        analysis_text = f"""
📊 Анализ извлеченных данных

Тип данных: {'Текст' if data_type == 'text' else 'Бинарные данные'}
"""

        if data_type == 'text':
            text = content
            lines = text.count('\n') + 1
            words = len(text.split())
            chars = len(text)
            bytes_size = len(text.encode('utf-8'))

            analysis_text += f"""
🔤 Текстовая статистика
Строк: {lines}
Слов: {words}
Символов: {chars}
Размер в байтах: {Utils.format_size(bytes_size)}

🔤 Частотный анализ (топ-5 символов)
"""
            # Подсчет частоты символов
            char_freq = {}
            for char in text:
                char_freq[char] = char_freq.get(char, 0) + 1

            # Сортировка по частоте
            sorted_chars = sorted(char_freq.items(), key=lambda x: x[1], reverse=True)[:5]

            for char, freq in sorted_chars:
                if char == '\n':
                    char_display = '\\n'
                elif char == '\t':
                    char_display = '\\t'
                elif char == ' ':
                    char_display = 'пробел'
                else:
                    char_display = char
                analysis_text += f"{char_display}: {freq} раз(а)"

        else:
            # Бинарные данные
            file_path = content
            file_size = os.path.getsize(file_path)
            file_ext = os.path.splitext(file_path)[1].lower()

            analysis_text += f"""
📦 Бинарные данные
Размер файла: {Utils.format_size(file_size)}
Расширение: {file_ext}
Хеш SHA-256: {self.last_extracted_hash}

"""

            # Попытка определить тип файла
            mime_type, encoding = mimetypes.guess_type(file_path)
            if mime_type:
                analysis_text += f"MIME тип: {mime_type}"

            # Если это изображение, показываем дополнительную информацию
            if file_ext in ['.png', '.jpg', '.jpeg', '.bmp', '.tiff', '.tga']:
                try:
                    with Image.open(file_path) as img:
                        analysis_text += f"""
🖼️ Информация об изображении
Размеры: {img.width}x{img.height}
Цветовой режим: {img.mode}
"""
                except:
                    pass
            elif file_ext == '.wav':
                try:
                    with wave.open(file_path, 'rb') as wav:
                        analysis_text += f"""
🎵 Информация об аудио
Каналы: {wav.getnchannels()}
Частота дискретизации: {wav.getframerate()} Hz
Количество сэмплов: {wav.getnframes()}
Длительность: {wav.getnframes() / wav.getframerate():.2f} сек
"""
                except:
                    pass

        analysis_window = tk.Toplevel(self.root)
        analysis_window.title("📊 Анализ данных")
        analysis_window.geometry("600x500")
        analysis_window.transient(self.root)
        _make_modal(analysis_window)

        text_area = scrolledtext.ScrolledText(
            analysis_window,
            wrap=tk.WORD,
            font=("Consolas", 10),
            bg=self.colors["card"],
            fg=self.colors["text"],
            insertbackground=self.colors["fg"],
            selectbackground=self.colors["accent"],
            selectforeground="#ffffff",
            relief="flat",
            borderwidth=1
        )
        text_area.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)
        text_area.insert(tk.END, analysis_text)
        text_area.config(state=tk.DISABLED)

        close_btn = ttk.Button(analysis_window, text="❌ Закрыть", command=analysis_window.destroy)
        close_btn.pack(pady=10)

    def clear_history(self):
        """Очищает историю"""
        if messagebox.askyesno("🗑️ Подтверждение", "Вы уверены, что хотите очистить историю файлов?"):
            self.history = []
            self.save_history(self.history)
            self.refresh_history()
            messagebox.showinfo("✅ Очистка", "История успешно очищена!")

    def show_templates(self):
        """Показывает шаблоны текста"""
        templates = {
            "Пустой шаблон": "",
            "Текстовое сообщение": "Секретное сообщение: \n\nДата: \n\nПодпись: ",
            "Координаты": "Координаты: \nШирота: \nДолгота: \n\nОписание: ",
            "Пароли": "Сервис: \nЛогин: \nПароль: \n\nПримечание: ",
            "Финансовые данные": "Сумма: \nВалюта: \nДата: \n\nНазначение: ",
            "Контактная информация": "Имя: \nТелефон: \nEmail: \n\nАдрес: ",
            "Заметка": "Заголовок: \n\nТекст: \n\nТеги: ",
            "Список задач": "Задачи:\n1. \n2. \n3. \n\nПриоритет: ",
            "Код доступа": "Код: \n\nДействует до: \n\nНазначение: ",
            "Секретный ключ": "Ключ: \n\nАлгоритм: \n\nДлина: "
        }

        template_window = tk.Toplevel(self.root)
        template_window.title("📝 Шаблоны текста")
        template_window.geometry("500x400")
        template_window.transient(self.root)
        _make_modal(template_window)

        ttk.Label(
            template_window,
            text="Выберите шаблон:",
            font=("Segoe UI", 12, "bold")
        ).pack(pady=(10, 5))

        template_var = tk.StringVar()
        template_combo = ttk.Combobox(
            template_window,
            textvariable=template_var,
            values=list(templates.keys()),
            state="readonly",
            width=40
        )
        template_combo.pack(pady=5)
        template_combo.set("Пустой шаблон")

        preview_frame = ttk.LabelFrame(template_window, text="Предпросмотр", padding=10)
        preview_frame.pack(fill=tk.BOTH, expand=True, padx=10, pady=10)

        preview_text = tk.Text(
            preview_frame,
            height=10,
            font=("Consolas", 10),
            wrap=tk.WORD,
            bg=self.colors["card"],
            fg=self.colors["text"]
        )
        preview_text.pack(fill=tk.BOTH, expand=True)
        preview_text.insert("1.0", templates["Пустой шаблон"])
        preview_text.config(state="disabled")

        def update_preview(event=None):
            selected = template_var.get()
            preview_text.config(state="normal")
            preview_text.delete("1.0", tk.END)
            preview_text.insert("1.0", templates[selected])
            preview_text.config(state="disabled")

        template_combo.bind("<<ComboboxSelected>>", update_preview)

        def insert_template():
            selected = template_var.get()
            self.text_input.delete("1.0", tk.END)
            self.text_input.insert("1.0", templates[selected])
            template_window.destroy()
            self.update_size_info()

        button_frame = ttk.Frame(template_window)
        button_frame.pack(pady=10)

        ttk.Button(
            button_frame,
            text="Вставить",
            style="Accent.TButton",
            command=insert_template
        ).pack(side=tk.LEFT, padx=5)

        ttk.Button(
            button_frame,
            text="Отмена",
            style="TButton",
            command=template_window.destroy
        ).pack(side=tk.LEFT, padx=5)

    def _restore_window_geometry(self) -> None:
        """Восстанавливает сохранённый размер, не оставляя окно вне экрана."""
        geometry = self.settings.get("window_size")
        if not isinstance(geometry, str):
            return
        match = re.fullmatch(r"(\d{1,5})x(\d{1,5})(?:([+-]\d+)([+-]\d+))?", geometry.strip())
        if not match:
            return
        min_width, min_height = self.root.minsize()
        screen_width = max(1, self.root.winfo_screenwidth())
        screen_height = max(1, self.root.winfo_screenheight())
        width = min(max(int(match.group(1)), min_width), max(min_width, screen_width))
        height = min(max(int(match.group(2)), min_height), max(min_height, screen_height - 80))

        def absolute_position(raw, screen, size):
            value = int(raw)
            # В Tk отрицательная координата задаёт отступ от правого/нижнего края.
            if raw.startswith("-"):
                value = screen - size + value
            return max(0, min(value, max(0, screen - size)))

        if match.group(3) is None:
            self.root.geometry(f"{width}x{height}")
            return
        x = absolute_position(match.group(3), screen_width, width)
        y = absolute_position(match.group(4), screen_height, height)
        self.root.geometry(f"{width}x{height}+{x}+{y}")

    def run(self) -> None:
        self._restore_window_geometry()

        if self.data_type.get() == "text":
            self.text_frame.pack(fill=tk.BOTH, expand=True)
            self.file_frame.pack_forget()
        else:
            self.text_frame.pack_forget()
            self.file_frame.pack(fill=tk.X, pady=(10, 0))

        self.root.protocol("WM_DELETE_WINDOW", self.on_close)
        self.root.mainloop()

    def on_close(self) -> None:
        if self._closing:
            return
        # Показываем подтверждение если включено
        if self.settings.get("confirm_before_exit", True):
            if not messagebox.askyesno("Выход", "Вы уверены, что хотите выйти из программы?"):
                return
        self._begin_shutdown(save_settings=True)

    def _background_work_running(self) -> bool:
        """True, пока хотя бы один фоновый обработчик может писать файл."""
        threads = [getattr(self, "operation_thread", None)]
        analysis_ui = getattr(self, "analysis_ui", None)
        if analysis_ui is not None:
            threads.append(getattr(analysis_ui, "analysis_thread", None))
        threads.append(getattr(self, "_crypto_thread", None))
        batch_ui = getattr(self, "batch_ui", None)
        if batch_ui is not None:
            threads.append(getattr(batch_ui, "_batch_thread", None))
        return any(thread is not None and thread.is_alive() for thread in threads)

    def _begin_shutdown(self, save_settings: bool = True) -> None:
        """Отменяет работу, дожидается записи файлов и только затем закрывает Tk."""
        if self._closing:
            return
        self._closing = True
        if save_settings:
            self.save_settings()
        active_cancel = getattr(self, "_active_cancel_event", self.cancel_event)
        active_cancel.set()
        self.cancel_event.set()
        analysis_ui = getattr(self, "analysis_ui", None)
        if analysis_ui is not None:
            analysis_event = getattr(analysis_ui, "cancel_event", None)
            if analysis_event is not None:
                analysis_event.set()
        batch_ui = getattr(self, "batch_ui", None)
        if batch_ui is not None:
            batch_cancel_event = getattr(batch_ui, "_batch_cancel_event", None)
            if batch_cancel_event is not None:
                batch_cancel_event.set()
            batch_processor = getattr(batch_ui, "batch_processor", None)
            if batch_processor is not None:
                batch_processor.cancel_processing()
        autosave_id = getattr(self, "autosave_id", None)
        if autosave_id:
            try:
                self.root.after_cancel(autosave_id)
            except tk.TclError:
                pass
            self.autosave_id = None
        if getattr(self, "status_label", None) is not None:
            try:
                self.status_label.config(text="⏳ Завершение фоновых операций...")
            except tk.TclError:
                pass
        self._finish_shutdown_when_idle()

    def _finish_shutdown_when_idle(self) -> None:
        if self._background_work_running():
            try:
                self.root.after(50, self._finish_shutdown_when_idle)
            except tk.TclError:
                pass
            return
        if hasattr(self, "notification_manager"):
            try:
                self.notification_manager.clear_all()
            except tk.TclError:
                pass
        self._discard_temporary_extraction()
        try:
            self.root.destroy()
        except tk.TclError:
            pass

    def bind_shortcuts(self) -> None:
        """Глобальные горячие клавиши не перехватывают ввод и модальные окна."""
        self.root.bind_all("<MouseWheel>", self._dispatch_mousewheel, add="+")
        self.root.bind_all("<Shift-MouseWheel>", self._dispatch_mousewheel, add="+")
        self.root.bind_all("<F1>", lambda e: self._shortcut(e, self.show_help, True))
        self.root.bind_all("<Escape>", lambda e: self._shortcut(e, self.cancel_operation, True))
        self.root.bind_all("<Control-Return>", lambda e: self._shortcut(e, self.on_ctrl_enter, True))
        self.root.bind_all("<Control-o>", lambda e: self._shortcut(e, self.on_ctrl_o))
        self.root.bind_all("<Control-e>", lambda e: self._shortcut(e, self.start_extract))
        self.root.bind_all("<Control-s>", lambda e: self._shortcut(e, self.save_extracted))
        self.root.bind_all("<Control-l>", lambda e: self._shortcut(e, self.clear_text))
        self.root.bind_all("<Control-t>", lambda e: self._shortcut(e, self.toggle_theme))
        for index, method in enumerate(("lsb", "noise", "aelsb", "hill", "audio_lsb"), 1):
            self.root.bind_all(f"<Control-{index}>",
                               lambda e, m=method: self._shortcut(e, lambda: self.set_method(m)))
        self.root.bind_all("<Control-r>", lambda e: self._shortcut(
            e, lambda: self.update_thumbnail(self.extract_img_path.get(), self.extract_preview)))
        self.root.bind_all("<Control-c>", lambda e: self._shortcut(e, self.copy_extracted))
        self.root.bind_all("<Control-h>", lambda e: self._shortcut(e, self.copy_extracted_hash))
        self.root.bind_all("<Control-,>", lambda e: self._shortcut(
            e, lambda: self.notebook.select(self.settings_tab)))
        self.root.bind_all("<Control-q>", lambda e: self._shortcut(e, self.on_close))
        self.root.bind_all("<Control-Tab>", lambda e: self._shortcut(e, self.next_tab))
        self.root.bind_all("<Control-Shift-Tab>", lambda e: self._shortcut(e, self.prev_tab))
        self.root.bind_all("<Control-k>", lambda e: self._shortcut(
            e, lambda: self.notebook.select(self.encryption_tab)))

    def _shortcut(self, event, callback, allow_in_text: bool = False):
        """Вызывает команду только для главного окна и возвращает 'break' при обработке."""
        try:
            focus = self.root.focus_get()
            if focus is not None and focus.winfo_toplevel() is not self.root:
                return None
            if self.root.grab_current() is not None:
                return None
            if not allow_in_text and focus is not None:
                if focus.winfo_class() in {"Entry", "TEntry", "Text", "TCombobox", "TSpinbox",
                                           "Listbox", "Treeview", "Spinbox"}:
                    return None
        except (tk.TclError, KeyError):
            pass
        callback()
        return "break"
    def toggle_theme(self, event=None):
        """Переключает между темной и светлой темой"""
        current_theme = self.theme_manager.current_theme
        if current_theme == "Тёмная":
            self.change_theme("Светлая")
        else:
            self.change_theme("Тёмная")

    def set_method(self, method, event=None):
        """Устанавливает метод скрытия"""
        self.method_var.set(method)
        self.update_size_info()
        self.show_toast(f"Метод изменен на: {STEGANO_METHODS.get(method, method)}")

    def next_tab(self, event=None):
        """Переключается на следующую вкладку"""
        current = self.notebook.index(self.notebook.select())
        next_tab = (current + 1) % self.notebook.index("end")
        self.notebook.select(next_tab)

    def prev_tab(self, event=None):
        """Переключается на предыдущую вкладку"""
        current = self.notebook.index(self.notebook.select())
        prev_tab = (current - 1) % self.notebook.index("end")
        self.notebook.select(prev_tab)

    def on_ctrl_enter(self, event=None):
        try:
            current = self.notebook.index(self.notebook.select())
            if current == 0:
                self.start_hide()
            elif current == 1:
                self.start_extract()
        except (tk.TclError, AttributeError) as exc:
            self.log_manager.add_entry("shortcut", "error", {"action": "ctrl_enter", "error": str(exc)})

    def on_ctrl_o(self, event=None):
        try:
            current = self.notebook.index(self.notebook.select())
            if current == 0:
                self.select_image()
            elif current == 1:
                self.select_extract_image()
        except (tk.TclError, AttributeError) as exc:
            self.log_manager.add_entry("shortcut", "error", {"action": "ctrl_o", "error": str(exc)})

    def clear_text(self) -> None:
        try:
            self.text_input.delete("1.0", tk.END)
            self.update_size_info()
        except tk.TclError:
            return

    def paste_text(self) -> None:
        try:
            self.text_input.insert(tk.INSERT, self.root.clipboard_get())
            self.update_size_info()
        except tk.TclError:
            self.show_toast("Буфер обмена пуст или недоступен")

    def install_context_menus(self) -> None:
        # Контекстное меню для текстового ввода
        self.text_menu = tk.Menu(self.root, tearoff=0)
        self.text_menu.add_command(label="📋 Копировать", command=lambda: self.text_input.event_generate("<<Copy>>"))
        self.text_menu.add_command(label="📋 Вставить", command=lambda: self.text_input.event_generate("<<Paste>>"))
        self.text_menu.add_command(label="✂️ Вырезать", command=lambda: self.text_input.event_generate("<<Cut>>"))
        self.text_menu.add_separator()
        self.text_menu.add_command(label="📝 Выделить всё",
                                   command=lambda: self.text_input.event_generate("<<SelectAll>>"))
        self.text_menu.add_command(label="🗑️ Очистить", command=self.clear_text)
        self.text_menu.add_separator()
        self.text_menu.add_command(label="🔍 Найти", command=self.find_text)
        self.text_menu.add_command(label="🔄 Заменить", command=self.replace_text)

        def show_text_menu(event):
            try:
                self.text_menu.tk_popup(event.x_root, event.y_root)
            finally:
                self.text_menu.grab_release()

        self.text_input.bind("<Button-3>", show_text_menu)

        # Контекстное меню для результата
        self.result_menu = tk.Menu(self.root, tearoff=0)
        self.result_menu.add_command(label="📋 Копировать", command=self.copy_extracted)
        self.result_menu.add_command(label="💾 Сохранить", command=self.save_extracted)
        self.result_menu.add_separator()
        self.result_menu.add_command(label="🔑 Копировать хеш", command=self.copy_extracted_hash)
        self.result_menu.add_command(label="🗂 Открыть файл", command=self.open_extracted_file)
        self.result_menu.add_separator()
        self.result_menu.add_command(label="🔍 Найти", command=self.find_in_result)
        self.result_menu.add_command(label="📊 Анализировать", command=self.analyze_extracted_data)

        def show_result_menu(event):
            try:
                self.result_menu.tk_popup(event.x_root, event.y_root)
            finally:
                self.result_menu.grab_release()

        self.result_text.bind("<Button-3>", show_result_menu)

        # Контекстное меню для истории
        self.history_menu = tk.Menu(self.root, tearoff=0)
        self.history_menu.add_command(label="🔍 Открыть",
                                      command=lambda: self.load_from_history(self.history_menu.index))
        self.history_menu.add_command(label="🖼️ Предпросмотр",
                                      command=lambda: self.preview_from_history(self.history_menu.index))
        self.history_menu.add_command(label="📁 Открыть папку",
                                      command=lambda: self.open_history_folder(self.history_menu.index))
        self.history_menu.add_separator()
        self.history_menu.add_command(label="🗑️ Удалить из истории",
                                      command=lambda: self.remove_history_item(self.history_menu.index))

        # Привязка к меткам истории
        for i, lbl in enumerate(self.history_labels):
            lbl.bind("<Button-3>", lambda e, idx=i: self.show_history_menu(e, idx))

    def find_text(self):
        """Поиск текста в текстовом поле"""
        find_window = tk.Toplevel(self.root)
        find_window.title("Поиск")
        find_window.geometry("300x100")
        find_window.transient(self.root)
        _make_modal(find_window)

        ttk.Label(find_window, text="Найти:").pack(pady=(10, 0))

        search_var = tk.StringVar()
        search_entry = ttk.Entry(find_window, textvariable=search_var, width=30)
        search_entry.pack(pady=5)
        search_entry.focus_set()

        def find_next():
            search_term = search_var.get()
            if search_term:
                content = self.text_input.get("1.0", tk.END)
                pos = self.text_input.search(search_term, tk.INSERT, tk.END)
                if pos:
                    end_pos = f"{pos}+{len(search_term)}c"
                    self.text_input.tag_remove("search", "1.0", tk.END)
                    self.text_input.tag_add("search", pos, end_pos)
                    self.text_input.tag_configure("search", background=self.colors["accent"], foreground="white")
                    self.text_input.mark_set(tk.INSERT, end_pos)
                    self.text_input.see(pos)
                else:
                    messagebox.showinfo("Поиск", "Текст не найден")

        ttk.Button(find_window, text="Найти", command=find_next).pack(pady=5)
        find_window.bind("<Return>", lambda e: find_next())

    def replace_text(self):
        """Замена текста в текстовом поле"""
        replace_window = tk.Toplevel(self.root)
        replace_window.title("Замена")
        replace_window.geometry("300x150")
        replace_window.transient(self.root)
        _make_modal(replace_window)

        ttk.Label(replace_window, text="Найти:").pack(pady=(5, 0))
        find_var = tk.StringVar()
        find_entry = ttk.Entry(replace_window, textvariable=find_var, width=30)
        find_entry.pack(pady=5)

        ttk.Label(replace_window, text="Заменить на:").pack(pady=(5, 0))
        replace_var = tk.StringVar()
        replace_entry = ttk.Entry(replace_window, textvariable=replace_var, width=30)
        replace_entry.pack(pady=5)

        def replace_next():
            find_term = find_var.get()
            replace_term = replace_var.get()
            if find_term:
                content = self.text_input.get("1.0", tk.END)
                pos = self.text_input.search(find_term, tk.INSERT, tk.END)
                if pos:
                    end_pos = f"{pos}+{len(find_term)}c"
                    self.text_input.delete(pos, end_pos)
                    self.text_input.insert(pos, replace_term)
                    self.text_input.tag_remove("search", "1.0", tk.END)
                    self.text_input.tag_add("search", pos, f"{pos}+{len(replace_term)}c")
                    self.text_input.tag_configure("search", background=self.colors["accent"], foreground="white")
                    self.text_input.mark_set(tk.INSERT, f"{pos}+{len(replace_term)}c")
                    self.text_input.see(pos)
                else:
                    messagebox.showinfo("Замена", "Текст не найден")

        ttk.Button(replace_window, text="Заменить", command=replace_next).pack(pady=5)
        replace_window.bind("<Return>", lambda e: replace_next())

    def find_in_result(self):
        """Поиск в результатах"""
        if not self.current_extracted:
            return

        find_window = tk.Toplevel(self.root)
        find_window.title("Поиск в результатах")
        find_window.geometry("300x100")
        find_window.transient(self.root)
        _make_modal(find_window)

        ttk.Label(find_window, text="Найти:").pack(pady=(10, 0))

        search_var = tk.StringVar()
        search_entry = ttk.Entry(find_window, textvariable=search_var, width=30)
        search_entry.pack(pady=5)
        search_entry.focus_set()

        def find_next():
            search_term = search_var.get()
            if search_term:
                content = self.result_text.get("1.0", tk.END)
                pos = self.result_text.search(search_term, tk.INSERT, tk.END)
                if pos:
                    end_pos = f"{pos}+{len(search_term)}c"
                    self.result_text.tag_remove("search", "1.0", tk.END)
                    self.result_text.tag_add("search", pos, end_pos)
                    self.result_text.tag_configure("search", background=self.colors["accent"], foreground="white")
                    self.result_text.mark_set(tk.INSERT, end_pos)
                    self.result_text.see(pos)
                else:
                    messagebox.showinfo("Поиск", "Текст не найден")

        ttk.Button(find_window, text="Найти", command=find_next).pack(pady=5)
        find_window.bind("<Return>", lambda e: find_next())

    def install_tooltips(self) -> None:
        """Устанавливает подсказки с проверкой существования виджетов"""
        if hasattr(self, 'drop_label') and self.drop_label:
            ToolTip(self.drop_label,
                    "Перетащите файл или кликните, чтобы выбрать\n"
                    "Поддерживаемые форматы: PNG, BMP, TIFF, TGA, JPG, JPEG, WAV")

        if hasattr(self, 'extract_drop_label') and self.extract_drop_label:
            ToolTip(self.extract_drop_label,
                    "Перетащите картинку с данными или кликните для выбора\n"
                    "Поддерживаемые форматы: PNG, BMP, TIFF, TGA, JPG, JPEG, WAV")

        if hasattr(self, 'hide_button') and self.hide_button:
            ToolTip(self.hide_button,
                    "Начать скрытие данных (Ctrl+Enter)\n"
                    "Проверьте вместимость контейнера перед началом")

        if hasattr(self, 'extract_button') and self.extract_button:
            ToolTip(self.extract_button,
                    "Извлечь данные (Ctrl+Enter)\n"
                    "Программа автоматически определит метод извлечения")

        if hasattr(self, 'save_button') and self.save_button:
            ToolTip(self.save_button,
                    "Сохранить извлечённые данные (Ctrl+S)\n"
                    "Поддерживается сохранение в различные форматы")

        if hasattr(self, 'copy_button') and self.copy_button:
            ToolTip(self.copy_button, "Скопировать извлечённый текст в буфер обмена")

        if hasattr(self, 'open_file_button') and self.open_file_button:
            ToolTip(self.open_file_button, "Открыть извлечённый файл в приложении по умолчанию")

        if hasattr(self, 'copy_hash_button') and self.copy_hash_button:
            ToolTip(self.copy_hash_button,
                    "Скопировать SHA-256 хеш извлечённых данных\n"
                    "Можно использовать для проверки целостности")

        if hasattr(self, 'usage_bar') and self.usage_bar:
            ToolTip(self.usage_bar,
                    "Индикатор заполнения контейнера\n"
                    "🟢 Зеленый: ≤70% (оптимально)\n"
                    "🟡 Желтый: 70-100% (максимально)\n"
                    "🔴 Красный: >100% (невозможно)")


if __name__ == "__main__":
    _cleanup_stale_temp_files()
    app = SteganographyUltimatePro()
    if hasattr(app, 'root') and app.root.winfo_exists():
        app.run()
