import importlib.util
import json
import os
import struct
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import urllib.parse
import urllib.request
import zipfile

# GitHub Repo Ayarları
REPO_OWNER = "sadecebiri6464-jpg"
REPO_NAME = "-E-YARAMAZ-SADECE-KAYNAK-KOD-SADECE-KURULUM-S-H-RBAZI-N"
PREFERRED_BRANCHES = ("main", "master")
CANDIDATE_FILES = ("ana", "FoxLauncher.py", "launcher.py", "foxlauncher.py", "main.py", "flc.py")

REQUIRED_PACKAGES = [
    ("minecraft_launcher_lib", "minecraft-launcher-lib"),
    ("requests", "requests"),
    ("PIL", "Pillow"),
]


def _point_in_triangle(px, py, ax, ay, bx, by, cx, cy):
    d1 = (px - bx) * (ay - by) - (ax - bx) * (py - by)
    d2 = (px - cx) * (by - cy) - (bx - cx) * (py - cy)
    d3 = (px - ax) * (cy - ay) - (cx - ax) * (py - ay)
    has_neg = (d1 < 0) or (d2 < 0) or (d3 < 0)
    has_pos = (d1 > 0) or (d2 > 0) or (d3 > 0)
    return not (has_neg and has_pos)


def _render_fox_rgba_pixels(size):
    buf = bytearray(size * size * 4)
    s = float(size)
    cx = s * 0.5

    def set_px(x, y, r, g, b, a=255):
        if 0 <= x < size and 0 <= y < size:
            idx = (y * size + x) * 4
            buf[idx] = b
            buf[idx + 1] = g
            buf[idx + 2] = r
            buf[idx + 3] = a

    pad = s * 0.05
    rad = s * 0.24
    for y in range(size):
        for x in range(size):
            px, py = x + 0.5, y + 0.5
            ix = max(pad + rad, min(s - pad - rad, px))
            iy = max(pad + rad, min(s - pad - rad, py))
            dist = ((px - ix) ** 2 + (py - iy) ** 2) ** 0.5
            if dist <= rad:
                if dist >= rad - max(1.2, s * 0.045):
                    set_px(x, y, 249, 115, 22, 255)
                else:
                    set_px(x, y, 24, 30, 44, 255)

            in_left_ear = _point_in_triangle(px, py, s * 0.20, s * 0.16, s * 0.43, s * 0.34, s * 0.19, s * 0.49)
            in_right_ear = _point_in_triangle(px, py, s * 0.80, s * 0.16, s * 0.57, s * 0.34, s * 0.81, s * 0.49)
            if in_left_ear or in_right_ear:
                set_px(x, y, 234, 88, 12, 255)

            in_face = (
                _point_in_triangle(px, py, s * 0.19, s * 0.44, cx, s * 0.31, s * 0.81, s * 0.44)
                or _point_in_triangle(px, py, s * 0.19, s * 0.44, s * 0.81, s * 0.44, s * 0.74, s * 0.67)
                or _point_in_triangle(px, py, s * 0.19, s * 0.44, s * 0.74, s * 0.67, s * 0.26, s * 0.67)
                or _point_in_triangle(px, py, s * 0.26, s * 0.67, s * 0.74, s * 0.67, cx, s * 0.85)
            )
            if in_face:
                set_px(x, y, 249, 115, 22, 255)

            in_l_cheek = (
                _point_in_triangle(px, py, s * 0.19, s * 0.48, s * 0.43, s * 0.62, cx, s * 0.85)
                or _point_in_triangle(px, py, s * 0.19, s * 0.48, cx, s * 0.85, s * 0.26, s * 0.67)
            )
            in_r_cheek = (
                _point_in_triangle(px, py, s * 0.81, s * 0.48, s * 0.57, s * 0.62, cx, s * 0.85)
                or _point_in_triangle(px, py, s * 0.81, s * 0.48, cx, s * 0.85, s * 0.74, s * 0.67)
            )
            if in_l_cheek or in_r_cheek:
                set_px(x, y, 248, 250, 252, 255)

            eye_r = max(1.1, s * 0.042)
            if ((px - s * 0.36) ** 2 + (py - s * 0.53) ** 2) ** 0.5 <= eye_r:
                set_px(x, y, 15, 23, 42, 255)
            if ((px - s * 0.64) ** 2 + (py - s * 0.53) ** 2) ** 0.5 <= eye_r:
                set_px(x, y, 15, 23, 42, 255)

            if _point_in_triangle(px, py, cx - s * 0.07, s * 0.75, cx + s * 0.07, s * 0.75, cx, s * 0.85):
                set_px(x, y, 15, 23, 42, 255)

    return bytes(buf)


def write_fox_ico_file(ico_path):
    os.makedirs(os.path.dirname(ico_path), exist_ok=True)
    sizes = [16, 32, 48, 64, 128]
    images_data = []
    for sz in sizes:
        bgra = _render_fox_rgba_pixels(sz)
        rows = [bgra[y * sz * 4:(y + 1) * sz * 4] for y in range(sz - 1, -1, -1)]
        pixel_data = b"".join(rows)
        and_mask_row_bytes = ((sz + 31) // 32) * 4
        and_mask = b"\x00" * (and_mask_row_bytes * sz)
        bih = struct.pack(
            "<IIIHHIIIIII",
            40, sz, sz * 2, 1, 32, 0,
            len(pixel_data) + len(and_mask), 0, 0, 0, 0
        )
        images_data.append((sz, bih + pixel_data + and_mask))

    header = struct.pack("<HHH", 0, 1, len(images_data))
    offset = 6 + 16 * len(images_data)
    entries = []
    for sz, blob in images_data:
        w_byte = 0 if sz >= 256 else sz
        entries.append(struct.pack("<BBBBHHII", w_byte, w_byte, 0, 0, 1, 32, len(blob), offset))
        offset += len(blob)

    with open(ico_path, "wb") as f:
        f.write(header + b"".join(entries) + b"".join(b for _, b in images_data))
    return ico_path


def _ps_quote(val):
    return "'" + str(val).replace("'", "''") + "'"


class FoxSetupWizard:
    def __init__(self, root):
        self.root = root
        self.root.title("FOXLAUNCHER (FLC) — Modern Kurulum Sihirbazı")

        win_w, win_h = 880, 730
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        win_w = min(win_w, max(760, screen_w - 80))
        win_h = min(win_h, max(640, screen_h - 80))
        pos_x = max(0, (screen_w - win_w) // 2)
        pos_y = max(0, (screen_h - win_h) // 2)

        self.root.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")
        self.root.minsize(740, 620)
        self.root.resizable(True, True)
        self.is_fullscreen = False

        self.bg_main = "#0b0f17"
        self.bg_card = "#131924"
        self.bg_surface = "#0f141e"
        self.bg_input = "#1c2433"
        self.border_subtle = "#232d3f"
        self.accent_fox = "#f97316"
        self.accent_blue = "#3b82f6"
        self.accent_green = "#16a34a"
        self.text_main = "#f8fafc"
        self.text_muted = "#8b9bb4"
        self.root.configure(bg=self.bg_main)

        self.desktop_dir = self._get_desktop_path()
        self.mc_dir = self._get_minecraft_dir()
        os.makedirs(self.mc_dir, exist_ok=True)
        self.ico_path = os.path.join(self.mc_dir, "flc_fox_v3.ico")

        try:
            write_fox_ico_file(self.ico_path)
            self.root.iconbitmap(self.ico_path)
        except Exception:
            pass

        default_app_dir = os.path.join(self.mc_dir, "flc_app")
        self.install_dir_var = tk.StringVar(value=default_app_dir)
        self.default_user_var = tk.StringVar(value="Oyuncu")
        self.default_ram_var = tk.StringVar(value="4096")
        self.default_loader_var = tk.StringVar(value="fabric")

        self.auto_update_check_var = tk.BooleanVar(value=True)
        self.auto_update_ask_var = tk.BooleanVar(value=True)
        self.notify_update_var = tk.BooleanVar(value=True)
        self.notify_mod_done_var = tk.BooleanVar(value=True)
        self.notify_game_state_var = tk.BooleanVar(value=False)

        self.win_startup_var = tk.BooleanVar(value=False)
        self.silent_launch_var = tk.BooleanVar(value=True)
        self.auto_open_after_var = tk.BooleanVar(value=False)

        self._setup_styles()
        self._build_ui()

        self.root.bind("<F11>", lambda e: self.toggle_fullscreen())
        self.root.bind("<Escape>", lambda e: self.exit_fullscreen())

    def _make_card(self, parent, padx=14, pady=12, bg=None):
        card_bg = bg or self.bg_card
        outer = tk.Frame(parent, bg=self.border_subtle, padx=1, pady=1)
        inner = tk.Frame(outer, bg=card_bg, padx=padx, pady=pady)
        inner.pack(fill="both", expand=True)
        return outer, inner

    def toggle_fullscreen(self):
        self.is_fullscreen = not self.is_fullscreen
        self.root.attributes("-fullscreen", self.is_fullscreen)
        self.fs_btn.config(text="Pencere Modu (F11)" if self.is_fullscreen else "Tam Ekran (F11)")

    def exit_fullscreen(self):
        if self.is_fullscreen:
            self.is_fullscreen = False
            self.root.attributes("-fullscreen", False)
            self.fs_btn.config(text="Tam Ekran (F11)")

    def _get_desktop_path(self):
        home = os.path.expanduser("~")
        candidates = [
            os.path.join(home, "Desktop"),
            os.path.join(home, "OneDrive", "Desktop"),
            os.path.join(home, "Masaüstü"),
            os.path.join(home, "OneDrive", "Masaüstü"),
        ]
        for path in candidates:
            if os.path.isdir(path):
                return path
        return home

    def _get_minecraft_dir(self):
        if sys.platform == "win32":
            appdata = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Roaming")
            return os.path.join(appdata, ".minecraft")
        if sys.platform == "darwin":
            return os.path.expanduser("~/Library/Application Support/minecraft")
        return os.path.expanduser("~/.minecraft")

    def _setup_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(
            "Fox.Horizontal.TProgressbar",
            troughcolor=self.bg_input,
            background=self.accent_fox,
            bordercolor=self.bg_input,
            lightcolor=self.accent_fox,
            darkcolor=self.accent_fox,
            thickness=15,
        )
        style.configure(
            "TCombobox",
            fieldbackground=self.bg_input,
            background=self.bg_input,
            foreground=self.text_main,
            arrowcolor=self.accent_fox,
            borderwidth=0,
            padding=5,
        )

    def _build_ui(self):
        header_outer, header = self._make_card(self.root, padx=20, pady=12)
        header_outer.pack(side="top", fill="x", padx=14, pady=(12, 6))

        title_row = tk.Frame(header, bg=self.bg_card)
        title_row.pack(fill="x")

        tk.Label(
            title_row, text="FOXLAUNCHER", font=("Segoe UI", 16, "bold"),
            fg=self.accent_fox, bg=self.bg_card
        ).pack(side="left")

        tk.Label(
            title_row, text="  KURULUM SİHİRBAZI", font=("Segoe UI", 10, "bold"),
            fg=self.text_muted, bg=self.bg_card
        ).pack(side="left", pady=(4, 0))

        self.fs_btn = tk.Button(
            title_row, text="Tam Ekran (F11)", command=self.toggle_fullscreen,
            bg=self.bg_input, fg=self.text_main, activebackground="#263145",
            activeforeground="#ffffff", font=("Segoe UI", 8, "bold"),
            relief="flat", padx=12, pady=5, cursor="hand2"
        )
        self.fs_btn.pack(side="right", padx=(10, 0))

        self.stage_badge = tk.Label(
            title_row, text="AŞAMA 1 / 2 — Kurulum Öncesi Ayarlar",
            font=("Segoe UI", 9, "bold"), fg="#fed7aa", bg="#361408", padx=12, pady=5
        )
        self.stage_badge.pack(side="right")

        tk.Label(
            header, text="Otomatik güncelleme, bildirimler, başlangıç ve masaüstü 'Fox Launcher' kısayol ayarları",
            font=("Segoe UI", 9), fg=self.text_muted, bg=self.bg_card
        ).pack(anchor="w", pady=(3, 0))

        nav_outer, self.bottom_nav = self._make_card(self.root, padx=20, pady=12)
        nav_outer.pack(side="bottom", fill="x", padx=14, pady=(6, 12))

        self.stage1_nav_frame = tk.Frame(self.bottom_nav, bg=self.bg_card)
        self.stage1_nav_frame.pack(fill="x")

        self.next_btn = tk.Button(
            self.stage1_nav_frame, text="Sonraki: Kurulum Aşamasına Geç  →",
            command=self._go_to_install_stage,
            bg=self.accent_fox, fg="#ffffff", activebackground="#ea580c",
            activeforeground="#ffffff", font=("Segoe UI", 11, "bold"),
            relief="flat", padx=22, pady=11, cursor="hand2"
        )
        self.next_btn.pack(fill="x")

        self.stage2_nav_frame = tk.Frame(self.bottom_nav, bg=self.bg_card)

        self.back_btn = tk.Button(
            self.stage2_nav_frame, text="← Ayarlara Dön", command=self._go_back_to_settings,
            bg=self.bg_input, fg=self.text_main, activebackground="#263145",
            activeforeground="#ffffff", font=("Segoe UI", 10, "bold"),
            relief="flat", padx=16, pady=10, cursor="hand2"
        )
        self.back_btn.pack(side="left", padx=(0, 10))

        self.start_btn = tk.Button(
            self.stage2_nav_frame, text="Kurulumu Başlat", command=self.start_install,
            bg=self.accent_fox, fg="#ffffff", activebackground="#ea580c",
            activeforeground="#ffffff", font=("Segoe UI", 11, "bold"),
            relief="flat", padx=20, pady=10, cursor="hand2"
        )
        self.start_btn.pack(side="left", fill="x", expand=True)

        self.launch_now_btn = tk.Button(
            self.stage2_nav_frame, text="Fox Launcher'ı Aç", command=self.launch_installed_app,
            bg=self.accent_green, fg="#ffffff", activebackground="#15803d",
            activeforeground="#ffffff", font=("Segoe UI", 11, "bold"),
            relief="flat", padx=20, pady=10, cursor="hand2", state="disabled"
        )
        self.launch_now_btn.pack(side="left", fill="x", expand=True, padx=(10, 0))

        self.container = tk.Frame(self.root, bg=self.bg_main, padx=14, pady=6)
        self.container.pack(side="top", fill="both", expand=True)

        self.settings_page = tk.Frame(self.container, bg=self.bg_main)
        self.install_page = tk.Frame(self.container, bg=self.bg_main)

        self._build_settings_page()
        self._build_install_page()

        self.settings_page.pack(fill="both", expand=True)

    def _build_settings_page(self):
        grid = tk.Frame(self.settings_page, bg=self.bg_main)
        grid.pack(fill="both", expand=True)
        grid.columnconfigure(0, weight=1)
        grid.columnconfigure(1, weight=1)
        grid.rowconfigure(0, weight=1)

        left_outer, left_card = self._make_card(grid, padx=14, pady=12)
        left_outer.grid(row=0, column=0, sticky="nsew", padx=(0, 7), pady=(0, 10))

        tk.Label(
            left_card, text="OTOMATİK GÜNCELLEME & BİLDİRİMLER",
            font=("Segoe UI", 9, "bold"), fg=self.accent_fox, bg=self.bg_card
        ).pack(anchor="w", pady=(0, 8))

        self._make_check(
            left_card, "Açılışta otomatik güncelleme kontrolü yap",
            self.auto_update_check_var, "İnternet açıksa GitHub'dan yeni sürümü denetler."
        )
        self._make_check(
            left_card, "Güncelleme varsa Evet / Hayır sor",
            self.auto_update_ask_var, "Kapalıysa sormadan güncelleyip yeniden başlatır."
        )
        self._make_check(
            left_card, "Güncelleme ve sistem bildirimleri",
            self.notify_update_var, "Yeni sürüm ve kurulum uyarılarını gösterir."
        )
        self._make_check(
            left_card, "Mod indirme tamamlanınca bildirim ver",
            self.notify_mod_done_var, "Bağımlılıklarla indirme bitince bilgi verir."
        )
        self._make_check(
            left_card, "Oyun açılınca / kapanınca bildirim ver",
            self.notify_game_state_var, "Minecraft süreci kapanınca uyarı verir."
        )

        right_outer, right_card = self._make_card(grid, padx=14, pady=12)
        right_outer.grid(row=0, column=1, sticky="nsew", padx=(7, 0), pady=(0, 10))

        tk.Label(
            right_card, text="BAŞLANGIÇ & UYGULAMA AYARLARI",
            font=("Segoe UI", 9, "bold"), fg="#60a5fa", bg=self.bg_card
        ).pack(anchor="w", pady=(0, 8))

        self._make_check(
            right_card, "Windows açıldığında otomatik başlat",
            self.win_startup_var, "Bilgisayar açılışında arka planda otomatik başlar."
        )
        self._make_check(
            right_card, "Siyah konsol olmadan başlat (Sessiz Mod)",
            self.silent_launch_var, "pythonw.exe ile doğrudan arayüzü açar."
        )
        self._make_check(
            right_card, "Kurulum bitince Fox Launcher'ı hemen aç",
            self.auto_open_after_var, "Kurulum tamamlanınca otomatik başlatır."
        )

        shortcut_info = tk.Frame(
            right_card, bg=self.bg_surface, padx=10, pady=8,
            highlightthickness=1, highlightbackground=self.border_subtle
        )
        shortcut_info.pack(fill="x", pady=(8, 0))
        tk.Label(
            shortcut_info, text="✓ Masaüstü Simgesi: Fox Launcher (Tilki Logolu)",
            font=("Segoe UI", 8, "bold"), fg="#4ade80", bg=self.bg_surface, anchor="w"
        ).pack(fill="x")
        tk.Label(
            shortcut_info,
            text="Masaüstüne tilki ikonlu 'Fox Launcher' uygulama kısayolu oluşturulur.",
            font=("Segoe UI", 7), fg=self.text_muted, bg=self.bg_surface, anchor="w", justify="left", wraplength=330
        ).pack(fill="x", pady=(2, 0))

        bottom_outer, bottom_card = self._make_card(self.settings_page, padx=14, pady=12)
        bottom_outer.pack(fill="x")
        bottom_card.columnconfigure(0, weight=2)
        bottom_card.columnconfigure(1, weight=1)
        bottom_card.columnconfigure(2, weight=1)

        tk.Label(
            bottom_card, text="PROGRAM DOSYA KONUMU & VARSAYILAN OYUN AYARLARI",
            font=("Segoe UI", 9, "bold"), fg="#34d399", bg=self.bg_card
        ).grid(row=0, column=0, columnspan=3, sticky="w", pady=(0, 8))

        path_row = tk.Frame(bottom_card, bg=self.bg_card)
        path_row.grid(row=1, column=0, columnspan=3, sticky="ew", pady=(0, 8))

        tk.Label(path_row, text="Kurulum Klasörü:", font=("Segoe UI", 8, "bold"),
                 fg=self.text_muted, bg=self.bg_card).pack(side="left", padx=(0, 8))

        path_entry = tk.Entry(
            path_row, textvariable=self.install_dir_var, bg=self.bg_input, fg="#fdba74",
            insertbackground=self.text_main, relief="flat", bd=5, font=("Consolas", 9)
        )
        path_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))

        browse_btn = tk.Button(
            path_row, text="Gözat...", command=self._choose_install_dir,
            bg=self.bg_input, fg=self.text_main, activebackground="#263145",
            activeforeground="#ffffff", relief="flat", padx=12, pady=4,
            font=("Segoe UI", 8, "bold"), cursor="hand2"
        )
        browse_btn.pack(side="left")

        tk.Label(bottom_card, text="Varsayılan Oyuncu Adı", font=("Segoe UI", 8),
                 fg=self.text_muted, bg=self.bg_card).grid(row=2, column=0, sticky="w")
        tk.Label(bottom_card, text="Varsayılan RAM (MB)", font=("Segoe UI", 8),
                 fg=self.text_muted, bg=self.bg_card).grid(row=2, column=1, sticky="w", padx=(10, 0))
        tk.Label(bottom_card, text="Varsayılan Loader", font=("Segoe UI", 8),
                 fg=self.text_muted, bg=self.bg_card).grid(row=2, column=2, sticky="w", padx=(10, 0))

        tk.Entry(
            bottom_card, textvariable=self.default_user_var, bg=self.bg_input, fg=self.text_main,
            insertbackground=self.text_main, relief="flat", bd=5, font=("Segoe UI", 9)
        ).grid(row=3, column=0, sticky="ew", pady=(3, 0))

        ram_combo = ttk.Combobox(
            bottom_card, textvariable=self.default_ram_var, state="readonly",
            values=["2048", "4096", "6144", "8192", "12288"], font=("Segoe UI", 9)
        )
        ram_combo.grid(row=3, column=1, sticky="ew", padx=(10, 0), pady=(3, 0))

        loader_combo = ttk.Combobox(
            bottom_card, textvariable=self.default_loader_var, state="readonly",
            values=["fabric", "forge", "neoforge", "quilt", "vanilla"], font=("Segoe UI", 9)
        )
        loader_combo.grid(row=3, column=2, sticky="ew", padx=(10, 0), pady=(3, 0))

    def _make_check(self, parent, title, var, subtitle):
        box = tk.Frame(parent, bg=self.bg_card)
        box.pack(fill="x", pady=(0, 6))
        cb = tk.Checkbutton(
            box, text=title, variable=var, bg=self.bg_card, fg=self.text_main,
            selectcolor=self.bg_input, activebackground=self.bg_card,
            activeforeground=self.text_main, font=("Segoe UI", 9, "bold"),
            anchor="w", cursor="hand2"
        )
        cb.pack(fill="x")
        tk.Label(
            box, text=subtitle, font=("Segoe UI", 7), fg=self.text_muted,
            bg=self.bg_card, anchor="w", justify="left"
        ).pack(fill="x", padx=(24, 0))

    def _choose_install_dir(self):
        chosen = filedialog.askdirectory(title="FoxLauncher.py Klasörünü Seç")
        if chosen:
            self.install_dir_var.set(chosen)

    def _go_to_install_stage(self):
        target_dir = self.install_dir_var.get().strip() or os.path.join(self.mc_dir, "flc_app")
        self.launcher_py_path = os.path.join(target_dir, "FoxLauncher.py")
        self.desktop_shortcut_path = os.path.join(self.desktop_dir, "Fox Launcher.lnk")
        self.target_summary_label.config(
            text=f"Masaüstü Simgesi: {self.desktop_shortcut_path}\nProgram Dosyası: {self.launcher_py_path}"
        )

        summary_items = [
            f"Otomatik Güncelleme: {'Açık' if self.auto_update_check_var.get() else 'Kapalı'}",
            f"Windows Başlangıcı: {'Açık' if self.win_startup_var.get() else 'Kapalı'}",
            f"Oyuncu: {self.default_user_var.get().strip() or 'Oyuncu'}",
            f"RAM: {self.default_ram_var.get()} MB",
            f"Loader: {self.default_loader_var.get()}",
        ]
        self.chosen_settings_label.config(text=" • ".join(summary_items))

        self.settings_page.pack_forget()
        self.stage1_nav_frame.pack_forget()

        self.install_page.pack(fill="both", expand=True)
        self.stage2_nav_frame.pack(fill="x")
        self.stage_badge.config(text="AŞAMA 2 / 2 — Kurulum & Doğrulama", bg="#172554", fg="#bfdbfe")

    def _go_back_to_settings(self):
        self.install_page.pack_forget()
        self.stage2_nav_frame.pack_forget()

        self.settings_page.pack(fill="both", expand=True)
        self.stage1_nav_frame.pack(fill="x")
        self.stage_badge.config(text="AŞAMA 1 / 2 — Kurulum Öncesi Ayarlar", bg="#361408", fg="#fed7aa")

    def _build_install_page(self):
        info_outer, info_box = self._make_card(self.install_page, padx=16, pady=12)
        info_outer.pack(fill="x", pady=(0, 12))

        tk.Label(
            info_box, text="Kurulum Hedefleri:", font=("Segoe UI", 8, "bold"),
            fg=self.text_muted, bg=self.bg_card
        ).pack(anchor="w")

        self.launcher_py_path = os.path.join(self.mc_dir, "flc_app", "FoxLauncher.py")
        self.desktop_shortcut_path = os.path.join(self.desktop_dir, "Fox Launcher.lnk")
        self.target_summary_label = tk.Label(
            info_box,
            text=f"Masaüstü Simgesi: {self.desktop_shortcut_path}\nProgram Dosyası: {self.launcher_py_path}",
            font=("Consolas", 9, "bold"), fg="#fdba74", bg=self.bg_card, justify="left"
        )
        self.target_summary_label.pack(anchor="w", pady=(2, 6))

        self.chosen_settings_label = tk.Label(
            info_box, text="", font=("Segoe UI", 8, "bold"),
            fg="#93c5fd", bg=self.bg_card, wraplength=760, justify="left"
        )
        self.chosen_settings_label.pack(anchor="w")

        self.step_label = tk.Label(
            self.install_page, text="Kuruluma başlamak için alttaki 'Kurulumu Başlat' butonuna bas.",
            font=("Segoe UI", 9, "bold"), fg=self.text_main, bg=self.bg_main
        )
        self.step_label.pack(anchor="w", pady=(0, 6))

        self.progress = ttk.Progressbar(
            self.install_page, style="Fox.Horizontal.TProgressbar", mode="determinate", maximum=100
        )
        self.progress.pack(fill="x", pady=(0, 12))

        log_outer, log_inner = self._make_card(self.install_page, padx=6, pady=6, bg=self.bg_surface)
        log_outer.pack(fill="both", expand=True)

        self.log_box = tk.Text(
            log_inner, height=12, bg=self.bg_surface, fg="#d1d5db", font=("Consolas", 9),
            relief="flat", bd=6, state="disabled", wrap="word"
        )
        self.log_box.pack(fill="both", expand=True)

    def log(self, text):
        def _append():
            self.log_box.config(state="normal")
            self.log_box.insert(tk.END, text + "\n")
            self.log_box.see(tk.END)
            self.log_box.config(state="disabled")
        self.root.after(0, _append)

    def set_step(self, text, percent):
        def _update():
            self.step_label.config(text=text)
            self.progress["value"] = percent
        self.root.after(0, _update)

    def start_install(self):
        self.start_btn.config(state="disabled", text="Kurulum Devam Ediyor...")
        self.back_btn.config(state="disabled")
        threading.Thread(target=self._run_wizard, daemon=True).start()

    def _is_package_installed(self, import_name):
        return importlib.util.find_spec(import_name) is not None

    def _get_python_executable(self, prefer_console=False):
        py_exe = sys.executable
        if sys.platform == "win32":
            low = py_exe.lower()
            if prefer_console and low.endswith("pythonw.exe"):
                console_py = py_exe[:-11] + "python.exe"
                if os.path.isfile(console_py):
                    return console_py
            elif not prefer_console and self.silent_launch_var.get() and low.endswith("python.exe"):
                pyw = py_exe[:-10] + "pythonw.exe"
                if os.path.isfile(pyw):
                    return pyw
        return py_exe

    def _create_desktop_fox_shortcut(self):
        write_fox_ico_file(self.ico_path)
        os.makedirs(self.desktop_dir, exist_ok=True)

        old_bat = os.path.join(self.desktop_dir, "FoxLauncher_Baslat.bat")
        if os.path.isfile(old_bat):
            try:
                os.remove(old_bat)
            except Exception:
                pass

        if sys.platform != "win32":
            return

        py_exe = self._get_python_executable(prefer_console=False)
        shortcut_path = os.path.join(self.desktop_dir, "Fox Launcher.lnk")
        work_dir = os.path.dirname(self.launcher_py_path)

        ps_script = (
            "$ws = New-Object -ComObject WScript.Shell; "
            f"$sc = $ws.CreateShortcut({_ps_quote(shortcut_path)}); "
            f"$sc.TargetPath = {_ps_quote(py_exe)}; "
            f"$sc.Arguments = {_ps_quote(f'\"{self.launcher_py_path}\"')}; "
            f"$sc.WorkingDirectory = {_ps_quote(work_dir)}; "
            f"$sc.IconLocation = {_ps_quote(f'{self.ico_path},0')}; "
            "$sc.Description = 'FOXLAUNCHER (FLC) Minecraft Başlatıcı'; "
            "$sc.Save()"
        )

        res = subprocess.run(
            ["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps_script],
            capture_output=True,
            text=True,
            creationflags=subprocess.CREATE_NO_WINDOW,
        )
        if res.returncode != 0 or not os.path.isfile(shortcut_path):
            raise RuntimeError(f"Masaüstü kısayolu oluşturulamadı:\n{res.stderr.strip()}")

        self.log(f"[MASAÜSTÜ] Tilki ikonlu 'Fox Launcher' kısayolu oluşturuldu: {shortcut_path}")

    def _configure_windows_startup(self, enable, target_script):
        if sys.platform != "win32":
            return
        try:
            import winreg
            key_path = r"Software\Microsoft\Windows\CurrentVersion\Run"
            with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key_path, 0, winreg.KEY_SET_VALUE) as key:
                if enable:
                    py_exe = self._get_python_executable(prefer_console=False)
                    winreg.SetValueEx(key, "FOXLAUNCHER_FLC", 0, winreg.REG_SZ, f'"{py_exe}" "{target_script}"')
                    self.log("[BAŞLANGIÇ] Windows açılışında otomatik başlatma aktif edildi.")
                else:
                    try:
                        winreg.DeleteValue(key, "FOXLAUNCHER_FLC")
                        self.log("[BAŞLANGIÇ] Windows başlangıç kaydı temizlendi.")
                    except FileNotFoundError:
                        pass
        except Exception as e:
            self.log(f"[UYARI] Başlangıç kaydı güncellenemedi: {e}")

    def _write_user_preferences(self):
        os.makedirs(self.mc_dir, exist_ok=True)
        config_path = os.path.join(self.mc_dir, "flc_config.json")
        existing = {}
        if os.path.isfile(config_path):
            try:
                with open(config_path, "r", encoding="utf-8") as f:
                    existing = json.load(f)
            except Exception:
                existing = {}

        user_name = self.default_user_var.get().strip() or "Oyuncu"
        users = existing.get("users", [])
        if user_name not in users:
            users.insert(0, user_name)

        try:
            ram_val = max(1024, int(self.default_ram_var.get()))
        except ValueError:
            ram_val = 4096

        existing.update({
            "active": user_name,
            "users": users,
            "ram_mb": ram_val,
            "default_loader": self.default_loader_var.get(),
            "auto_update_check": self.auto_update_check_var.get(),
            "auto_update_ask": self.auto_update_ask_var.get(),
            "notify_update": self.notify_update_var.get(),
            "notify_mod_done": self.notify_mod_done_var.get(),
            "notify_game_state": self.notify_game_state_var.get(),
            "silent_launch": self.silent_launch_var.get(),
        })

        with open(config_path, "w", encoding="utf-8") as f:
            json.dump(existing, f, ensure_ascii=False, indent=2)
        self.log(f"[AYARLAR] Tercihler kaydedildi: {config_path}")

    def _make_raw_url(self, ref, path):
        encoded_path = urllib.parse.quote(path.lstrip("/"), safe="/")
        return f"https://raw.githubusercontent.com/{REPO_OWNER}/{REPO_NAME}/{ref}/{encoded_path}"

    def _read_url_with_retry(self, url, headers, timeout=15, retries=2):
        last_err = None
        for attempt in range(retries + 1):
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    return resp.read()
            except Exception as e:
                last_err = e
                if attempt < retries:
                    time.sleep(0.6 * (attempt + 1))
        raise last_err

    def _looks_like_launcher_code(self, text):
        cleaned = text.strip()
        if len(cleaned) < 200 or cleaned.lstrip().startswith(("<!DOCTYPE html", "<html")):
            return False
        return "class FoxLauncher" in cleaned or "def main" in cleaned or "tkinter" in cleaned

    def _fetch_code_from_github(self):
        headers = {
            "User-Agent": "FLC-SetupWizard/3.0",
            "Accept": "application/vnd.github+json",
        }
        raw_urls_to_try = []

        for branch in PREFERRED_BRANCHES:
            tree_api = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/git/trees/{branch}?recursive=1"
            try:
                raw_json = self._read_url_with_retry(tree_api, headers, timeout=12, retries=1)
                data = json.loads(raw_json.decode("utf-8"))
                for item in data.get("tree", []):
                    path = item.get("path", "")
                    low = path.lower()
                    skip_ext = (".md", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".exe", ".zip")
                    if item.get("type") == "blob" and "kurulum" not in low and not low.endswith(skip_ext):
                        raw_urls_to_try.append(self._make_raw_url(branch, path))
                if raw_urls_to_try:
                    break
            except Exception as e:
                self.log(f"[GITHUB API] {branch} ağacı okunamadı ({e}), doğrudan raw URL deneniyor.")

        for branch in PREFERRED_BRANCHES:
            for name in CANDIDATE_FILES:
                raw_urls_to_try.append(self._make_raw_url(branch, name))

        # Son çare: depo ZIP arşivi üzerinden kaynak kodu çek
        for branch in PREFERRED_BRANCHES:
            zip_url = f"https://codeload.github.com/{REPO_OWNER}/{REPO_NAME}/zip/refs/heads/{branch}"
            try:
                self.log(f"[GITHUB ZIP] Yedek arşiv deneniyor: {branch}")
                zip_bytes = self._read_url_with_retry(zip_url, headers, timeout=25, retries=1)
                with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
                    for member in zf.infolist():
                        if member.is_dir():
                            continue
                        low = member.filename.lower()
                        base = os.path.basename(low)
                        if "kurulum" in low or low.endswith((".md", ".png", ".jpg", ".jpeg", ".gif", ".ico", ".exe")):
                            continue
                        if base in ("ana", "foxlauncher.py", "launcher.py", "main.py") or low.endswith(".py"):
                            content = zf.read(member).decode("utf-8", errors="replace")
                            if self._looks_like_launcher_code(content):
                                return content
            except Exception as e:
                self.log(f"[GITHUB ZIP] {branch} arşivi alınamadı: {e}")

        last_err = ""
        for raw_url in dict.fromkeys(raw_urls_to_try):
            try:
                self.log(f"[GITHUB] İndiriliyor: {raw_url}")
                content = self._read_url_with_retry(raw_url, headers, timeout=15, retries=1).decode("utf-8", errors="replace")
                if self._looks_like_launcher_code(content):
                    return content
            except Exception as e:
                last_err = str(e)
                continue

        raise RuntimeError(
            "GitHub deposundan kaynak kod indirilemedi. İnternet bağlantısını, güvenlik duvarını veya "
            f"depo erişimini kontrol et. Son hata: {last_err or 'Dosya bulunamadı'}"
        )

    def _install_missing_packages(self):
        pip_python = self._get_python_executable(prefer_console=True)
        total_pkgs = len(REQUIRED_PACKAGES)
        for idx, (import_name, pip_name) in enumerate(REQUIRED_PACKAGES, start=1):
            pct = 10 + int((idx / total_pkgs) * 30)
            if self._is_package_installed(import_name):
                self.log(f"[OK] '{pip_name}' zaten kurulu.")
                self.set_step(f"'{pip_name}' zaten yüklü...", pct)
                continue

            self.log(f"[EKSİK] '{pip_name}' kuruluyor...")
            self.set_step(f"Eksik kütüphane kuruluyor: {pip_name}...", pct)
            creation_flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            res = subprocess.run(
                [pip_python, "-m", "pip", "install", "--upgrade", pip_name],
                capture_output=True,
                text=True,
                creationflags=creation_flags,
            )
            if res.returncode != 0:
                # Bazı sistemlerde --user gerekebilir
                res_user = subprocess.run(
                    [pip_python, "-m", "pip", "install", "--user", "--upgrade", pip_name],
                    capture_output=True,
                    text=True,
                    creationflags=creation_flags,
                )
                if res_user.returncode != 0:
                    err_msg = (res_user.stderr or res.stderr or "").strip()
                    raise RuntimeError(
                        f"'{pip_name}' kurulamadı. Python'da pip kurulu olduğundan emin ol.\nDetay: {err_msg}"
                    )
            self.log(f"[KURULDU] '{pip_name}' başarıyla yüklendi.")

    def _run_wizard(self):
        try:
            self.set_step("Adım 1/4: Python gereksinimleri kontrol ediliyor...", 10)
            self.log("=== ADIM 1: GEREKSİNİM KONTROLÜ ===")
            self._install_missing_packages()

            self.set_step("Adım 2/4: GitHub deposundan FoxLauncher kodu çekiliyor...", 55)
            self.log("\n=== ADIM 2: GITHUB KAYNAK KODU İNDİRME ===")
            launcher_code = self._fetch_code_from_github()
            self.log(f"[BAŞARILI] Kaynak kod indirildi ({len(launcher_code)} karakter).")

            self.set_step("Adım 3/4: FoxLauncher.py ve masaüstü kısayolu oluşturuluyor...", 75)
            self.log("\n=== ADIM 3: KURULUM & MASAÜSTÜ SİMGESİ ===")
            target_dir = os.path.dirname(self.launcher_py_path)
            os.makedirs(target_dir, exist_ok=True)

            with open(self.launcher_py_path, "w", encoding="utf-8") as f:
                f.write(launcher_code)
            self.log(f"[OLUŞTURULDU] {self.launcher_py_path}")

            self._create_desktop_fox_shortcut()

            self.set_step("Adım 4/4: Bildirim, güncelleme ve başlangıç ayarları uygulanıyor...", 90)
            self.log("\n=== ADIM 4: TERCİHLERİ KAYDETME ===")
            self._write_user_preferences()
            self._configure_windows_startup(self.win_startup_var.get(), self.launcher_py_path)

            self.set_step("Kurulum tamamlandı! Masaüstünde 'Fox Launcher' hazır.", 100)
            self.log("\n=== KURULUM TAMAMLANDI ===")

            self.root.after(0, lambda: (
                self.start_btn.config(text="Kurulum Tamamlandı ✓"),
                self.back_btn.config(state="normal"),
                self.launch_now_btn.config(state="normal")
            ))

            if self.auto_open_after_var.get():
                self.root.after(600, self.launch_installed_app)

        except Exception as e:
            self.log(f"\n[HATA] {e}")
            self.set_step("Kurulum sırasında hata oluştu.", 0)
            self.root.after(0, lambda: (
                messagebox.showerror("Kurulum Hatası", str(e)),
                self.start_btn.config(state="normal", text="Tekrar Dene"),
                self.back_btn.config(state="normal")
            ))

    def launch_installed_app(self):
        if not os.path.isfile(self.launcher_py_path):
            messagebox.showerror("Hata", "FoxLauncher.py dosyası bulunamadı.")
            return
        python_exe = self._get_python_executable(prefer_console=False)
        subprocess.Popen([python_exe, self.launcher_py_path], cwd=os.path.dirname(self.launcher_py_path))
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = FoxSetupWizard(root)
    root.mainloop()
