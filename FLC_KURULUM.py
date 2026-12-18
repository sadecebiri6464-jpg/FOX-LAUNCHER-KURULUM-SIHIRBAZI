import importlib.util
import io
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

REPO_OWNER = "sadecebiri6464-jpg"
REPO_NAME = "-E-YARAMAZ-SADECE-KAYNAK-KOD-SADECE-KURULUM-S-H-RBAZI-N"
PREFERRED_BRANCHES = ("main", "master")
CANDIDATE_FILES = ("ana", "FoxLauncher.py", "launcher.py", "foxlauncher.py", "main.py", "flc.py")

REQUIRED_PACKAGES = [
    ("minecraft_launcher_lib", "minecraft-launcher-lib"),
    ("requests", "requests"),
    ("PIL", "Pillow"),
]

BASE_LAUNCHER_CODE = '''import ctypes
import hashlib
import io
import json
import os
import re
import shutil
import struct
import subprocess
import sys
import threading
import time
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
import urllib.request
import zipfile
import requests
import minecraft_launcher_lib

LAUNCHER_VERSION = "1.4.0-PS5-BASE"
GITHUB_OWNER = "sadecebiri6464-jpg"
GITHUB_REPO = "-E-YARAMAZ-SADECE-KAYNAK-KOD-SADECE-KURULUM-S-H-RBAZI-N"

if sys.platform == "win32":
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("FLC.FoxLauncher.PS5.4")
    except Exception:
        pass

try:
    from PIL import Image, ImageDraw, ImageTk, ImageFont
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    import pygame
    HAS_PYGAME = True
except ImportError:
    HAS_PYGAME = False

MODRINTH_API = "https://api.modrinth.com/v2"
CURSEFORGE_API = "https://api.curseforge.com/v1"
DEFAULT_HEADERS = {
    "User-Agent": f"FLC-FoxLauncher/{LAUNCHER_VERSION}"
}
PS_SUPPORTED_LOADERS = {"fabric", "forge", "quilt", "neoforge"}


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
                    set_px(x, y, 0, 112, 209, 255)
                else:
                    set_px(x, y, 13, 21, 38, 255)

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
                set_px(x, y, 6, 10, 20, 255)
            if ((px - s * 0.64) ** 2 + (py - s * 0.53) ** 2) ** 0.5 <= eye_r:
                set_px(x, y, 6, 10, 20, 255)

            if _point_in_triangle(px, py, cx - s * 0.07, s * 0.75, cx + s * 0.07, s * 0.75, cx, s * 0.85):
                set_px(x, y, 6, 10, 20, 255)

    return bytes(buf)


def write_fox_ico_file(ico_path):
    sizes = [16, 32, 48, 64]
    images_data = []
    for sz in sizes:
        bgra = _render_fox_rgba_pixels(sz)
        rows = [bgra[y * sz * 4:(y + 1) * sz * 4] for y in range(sz - 1, -1, -1)]
        pixel_data = b"".join(rows)
        and_mask_row_bytes = ((sz + 31) // 32) * 4
        and_mask = b"\\x00" * (and_mask_row_bytes * sz)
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


def create_tk_fox_photo(size=38):
    bgra = _render_fox_rgba_pixels(size)
    photo = tk.PhotoImage(width=size, height=size)
    rows = []
    for y in range(size):
        row_colors = []
        for x in range(size):
            idx = (y * size + x) * 4
            b, g, r, a = bgra[idx], bgra[idx + 1], bgra[idx + 2], bgra[idx + 3]
            row_colors.append("#060a14" if a == 0 else f"#{r:02x}{g:02x}{b:02x}")
        rows.append("{" + " ".join(row_colors) + "}")
    photo.put(" ".join(rows))
    return photo


class FoxLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title(f"FOXLAUNCHER PS5 EDITION ({LAUNCHER_VERSION})")
        self.root.geometry("1180x740")
        self.root.minsize(920, 600)

        self.bg_main = "#060a14"
        self.bg_card = "#0d1526"
        self.bg_input = "#152238"
        self.ps_blue = "#0070d1"
        self.accent_green = "#10b981"
        self.text_main = "#f8fafc"
        self.text_muted = "#8da2c0"
        self.root.configure(bg=self.bg_main)

        self.http = requests.Session()
        self.http.headers.update(DEFAULT_HEADERS)
        self.default_mc_dir = minecraft_launcher_lib.utils.get_minecraft_directory()
        self.custom_profiles_root = os.path.join(self.default_mc_dir, "flc_profiles")
        os.makedirs(self.custom_profiles_root, exist_ok=True)
        os.makedirs(os.path.join(self.default_mc_dir, "mods"), exist_ok=True)

        self.active_game_dir = self.default_mc_dir
        self.active_profile_info = None
        self.game_process = None
        self.config_file = os.path.join(self.default_mc_dir, "flc_config.json")
        self.config = self._load_config()
        self.ps5_mode_active = bool(self.config.get("ps5_mode", False))
        self.all_profiles = []
        self.search_results = []
        self.installed_mods_data = []

        self.logo_img = create_tk_fox_photo(36)
        try:
            self.root.iconphoto(True, self.logo_img)
        except Exception:
            pass

        self._build_ui()
        self._refresh_accounts_ui()
        self.refresh_all_profiles()
        self.refresh_installed_mods()
        self._sync_ps5_mode_ui()
        self._init_controller()
        threading.Thread(target=self.load_versions, daemon=True).start()
        if self.config.get("auto_update_check", True):
            threading.Thread(target=self._check_update, args=(False,), daemon=True).start()

    def _load_config(self):
        default = {
            "active": "Thefoxx20",
            "users": ["Thefoxx20"],
            "ram_mb": 4096,
            "default_loader": "fabric",
            "ps5_mode": False,
            "auto_update_check": True,
            "auto_update_ask": True,
            "notify_mod_done": True,
            "notify_game_state": False,
        }
        if os.path.isfile(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    d = json.load(f)
                users = [u.strip() for u in d.get("users", []) if u.strip()] or ["Thefoxx20"]
                active = d.get("active", users[0])
                if active not in users:
                    active = users[0]
                return {**default, **d, "active": active, "users": users}
            except Exception:
                pass
        return default

    def _save_config(self):
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)

    def _init_controller(self):
        if not HAS_PYGAME:
            self.ctrl_label.config(text="PS3+ Kontrolcü: pygame yok")
            return
        try:
            if not pygame.get_init():
                pygame.init()
            pygame.joystick.init()
            count = pygame.joystick.get_count()
            if count > 0:
                js = pygame.joystick.Joystick(0)
                js.init()
                self.ctrl_label.config(text=f"Kontrolcü: {js.get_name()[:24]}", fg="#38bdf8")
            else:
                self.ctrl_label.config(text="PS3+ Kontrolcü: Bağlı değil", fg=self.text_muted)
        except Exception:
            self.ctrl_label.config(text="PS3+ Kontrolcü: Hazır değil", fg=self.text_muted)

    def _apply_controller_flag(self, game_dir, enabled):
        cfg_path = os.path.join(game_dir, "flc_controller.json")
        with open(cfg_path, "w", encoding="utf-8") as f:
            json.dump({"ps5_mode": enabled, "supported_controllers": ["PS3", "PS4", "PS5"]}, f, indent=2)

        opt_path = os.path.join(game_dir, "options.txt")
        lines = []
        if os.path.isfile(opt_path):
            with open(opt_path, "r", encoding="utf-8", errors="ignore") as f:
                lines = [ln for ln in f.read().splitlines() if not ln.startswith("flcPs5ControllerMode:")]
        lines.append(f"flcPs5ControllerMode:{\x27true\x27 if enabled else \x27false\x27}")
        with open(opt_path, "w", encoding="utf-8") as f:
            f.write("\\n".join(lines) + "\\n")

    def toggle_ps5_mode(self):
        self.ps5_mode_active = not self.ps5_mode_active
        self.config["ps5_mode"] = self.ps5_mode_active
        self._save_config()

        updated = 0
        for p in self.all_profiles:
            loader = (p.get("loader") or self.loader_combo.get() or "fabric").lower()
            if loader in PS_SUPPORTED_LOADERS and os.path.isdir(p["game_dir"]):
                self._apply_controller_flag(p["game_dir"], self.ps5_mode_active)
                p["ps5_controller_mode"] = self.ps5_mode_active
                updated += 1

        self._sync_ps5_mode_ui()
        self.refresh_all_profiles()
        state = "AÇIK" if self.ps5_mode_active else "KAPALI"
        self.log(f"[PS5 MODE] {state} — {updated} uyumlu profil güncellendi.")

    def _sync_ps5_mode_ui(self):
        if self.ps5_mode_active:
            self.ps5_btn.config(text="PS5 Mode: AÇIK", bg=self.ps_blue, fg="#ffffff")
            self.ps5_badge.config(text="PS5 MODE AKTİF", bg=self.ps_blue, fg="#ffffff")
        else:
            self.ps5_btn.config(text="PS5 Mode: KAPALI", bg=self.bg_input, fg=self.text_main)
            self.ps5_badge.config(text="PS5 MODE KAPALI", bg=self.bg_input, fg=self.text_muted)

    def _build_ui(self):
        top = tk.Frame(self.root, bg=self.bg_card, padx=16, pady=10)
        top.pack(fill="x", padx=12, pady=(10, 6))

        tk.Label(top, image=self.logo_img, bg=self.bg_card).pack(side="left", padx=(0, 10))
        tk.Label(top, text="FOXLAUNCHER", font=("Segoe UI", 14, "bold"), fg="#ffffff", bg=self.bg_card).pack(side="left")
        self.ps5_badge = tk.Label(top, text="PS5 MODE KAPALI", font=("Segoe UI", 8, "bold"), padx=10, pady=4)
        self.ps5_badge.pack(side="left", padx=(12, 0))
        self.ctrl_label = tk.Label(top, text="PS3+ Kontrolcü", font=("Segoe UI", 8, "bold"), bg=self.bg_input, fg=self.text_muted, padx=10, pady=4)
        self.ctrl_label.pack(side="left", padx=(8, 0))

        tk.Button(top, text="Güncelle", command=lambda: threading.Thread(target=self._check_update, args=(True,), daemon=True).start(),
                  bg=self.bg_input, fg="#ffffff", relief="flat", padx=12, pady=5, cursor="hand2").pack(side="right", padx=(8, 0))
        self.ps5_btn = tk.Button(top, text="PS5 Mode: KAPALI", command=self.toggle_ps5_mode,
                                 relief="flat", padx=14, pady=5, font=("Segoe UI", 8, "bold"), cursor="hand2")
        self.ps5_btn.pack(side="right")

        body = tk.Frame(self.root, bg=self.bg_main, padx=12, pady=6)
        body.pack(fill="both", expand=True)
        body.columnconfigure(0, weight=4)
        body.columnconfigure(1, weight=6)
        body.rowconfigure(0, weight=1)

        left = tk.Frame(body, bg=self.bg_main)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))
        left.rowconfigure(3, weight=1)
        left.columnconfigure(0, weight=1)

        acc_box = tk.Frame(left, bg=self.bg_card, padx=12, pady=10)
        acc_box.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        tk.Label(acc_box, text="HESAP", font=("Segoe UI", 8, "bold"), fg="#38bdf8", bg=self.bg_card).pack(anchor="w")
        r_acc = tk.Frame(acc_box, bg=self.bg_card)
        r_acc.pack(fill="x", pady=(4, 6))
        self.account_combo = ttk.Combobox(r_acc, state="readonly", font=("Segoe UI", 9))
        self.account_combo.pack(side="left", fill="x", expand=True, padx=(0, 6))
        self.account_combo.bind("<<ComboboxSelected>>", self._on_account_selected)
        tk.Button(r_acc, text="Sil", command=self.delete_account, bg="#7f1d1d", fg="#ffffff", relief="flat", padx=10).pack(side="left")

        r_new = tk.Frame(acc_box, bg=self.bg_card)
        r_new.pack(fill="x")
        self.new_account_entry = tk.Entry(r_new, bg=self.bg_input, fg="#ffffff", insertbackground="#ffffff", relief="flat", bd=5)
        self.new_account_entry.pack(side="left", fill="x", expand=True, padx=(0, 6))
        tk.Button(r_new, text="+ Ekle", command=self.add_account, bg=self.ps_blue, fg="#ffffff", relief="flat", padx=10).pack(side="left")

        ver_box = tk.Frame(left, bg=self.bg_card, padx=12, pady=10)
        ver_box.grid(row=1, column=0, sticky="ew", pady=(0, 8))
        ver_box.columnconfigure(0, weight=2)
        ver_box.columnconfigure(1, weight=2)
        ver_box.columnconfigure(2, weight=1)
        tk.Label(ver_box, text="Sürüm", fg=self.text_muted, bg=self.bg_card, font=("Segoe UI", 8)).grid(row=0, column=0, sticky="w")
        tk.Label(ver_box, text="Loader", fg=self.text_muted, bg=self.bg_card, font=("Segoe UI", 8)).grid(row=0, column=1, sticky="w", padx=(6, 0))
        tk.Label(ver_box, text="RAM", fg=self.text_muted, bg=self.bg_card, font=("Segoe UI", 8)).grid(row=0, column=2, sticky="w", padx=(6, 0))

        self.version_combo = ttk.Combobox(ver_box, state="readonly", font=("Segoe UI", 9))
        self.version_combo.grid(row=1, column=0, sticky="ew", pady=(3, 0))
        self.loader_combo = ttk.Combobox(ver_box, state="readonly", font=("Segoe UI", 9), values=["fabric", "forge", "quilt", "neoforge", "vanilla"])
        self.loader_combo.set(self.config.get("default_loader", "fabric"))
        self.loader_combo.grid(row=1, column=1, sticky="ew", padx=(6, 0), pady=(3, 0))
        self.ram_entry = tk.Entry(ver_box, bg=self.bg_input, fg="#ffffff", insertbackground="#ffffff", relief="flat", bd=5, width=7)
        self.ram_entry.insert(0, str(self.config.get("ram_mb", 4096)))
        self.ram_entry.grid(row=1, column=2, sticky="ew", padx=(6, 0), pady=(3, 0))

        play_box = tk.Frame(left, bg=self.bg_card, padx=12, pady=10)
        play_box.grid(row=2, column=0, sticky="ew", pady=(0, 8))
        self.status_label = tk.Label(play_box, text="Hazır", fg="#86efac", bg=self.bg_card, font=("Segoe UI", 9, "bold"))
        self.status_label.pack(anchor="w", pady=(0, 6))
        self.play_btn = tk.Button(play_box, text="OYNA", command=self.start_launch_thread, bg=self.ps_blue, fg="#ffffff",
                                  font=("Segoe UI", 10, "bold"), relief="flat", pady=9, cursor="hand2")
        self.play_btn.pack(fill="x")

        log_box = tk.Frame(left, bg=self.bg_card, padx=12, pady=10)
        log_box.grid(row=3, column=0, sticky="nsew")
        log_box.rowconfigure(0, weight=1)
        log_box.columnconfigure(0, weight=1)
        self.log_text = tk.Text(log_box, bg="#09101d", fg="#d4d4d4", font=("Consolas", 8), state="disabled", wrap="word", relief="flat", bd=6)
        self.log_text.grid(row=0, column=0, sticky="nsew")

        tabs = ttk.Notebook(body)
        tabs.grid(row=0, column=1, sticky="nsew")

        mod_tab = tk.Frame(tabs, bg=self.bg_card, padx=12, pady=12)
        tabs.add(mod_tab, text=" Mod İndir ")
        s_row = tk.Frame(mod_tab, bg=self.bg_card)
        s_row.pack(fill="x", pady=(0, 8))
        self.mod_search_entry = tk.Entry(s_row, bg=self.bg_input, fg="#ffffff", insertbackground="#ffffff", relief="flat", bd=6, font=("Segoe UI", 10))
        self.mod_search_entry.insert(0, "sodium")
        self.mod_search_entry.pack(side="left", fill="x", expand=True, padx=(0, 8))
        tk.Button(s_row, text="Ara", command=self.start_search_thread, bg=self.ps_blue, fg="#ffffff", relief="flat", padx=14).pack(side="left")

        self.results_listbox = tk.Listbox(mod_tab, bg="#09101d", fg="#ffffff", font=("Segoe UI", 9), relief="flat", bd=6)
        self.results_listbox.pack(fill="both", expand=True, pady=(0, 8))
        tk.Button(mod_tab, text="Seçili Modu İndir", command=self.start_mod_download_thread, bg=self.accent_green, fg="#ffffff",
                  font=("Segoe UI", 9, "bold"), relief="flat", pady=8).pack(fill="x")

        prof_tab = tk.Frame(tabs, bg=self.bg_card, padx=12, pady=12)
        tabs.add(prof_tab, text=" Profiller ")
        self.all_prof_listbox = tk.Listbox(prof_tab, bg="#09101d", fg="#ffffff", font=("Segoe UI", 9), relief="flat", bd=6)
        self.all_prof_listbox.pack(fill="both", expand=True, pady=(0, 8))
        tk.Button(prof_tab, text="Seçili Profili Aktif Yap", command=self.activate_selected_profile, bg=self.ps_blue, fg="#ffffff",
                  font=("Segoe UI", 9, "bold"), relief="flat", pady=8).pack(fill="x")

        inst_tab = tk.Frame(tabs, bg=self.bg_card, padx=12, pady=12)
        tabs.add(inst_tab, text=" Kurulu Modlarım ")
        self.installed_listbox = tk.Listbox(inst_tab, bg="#09101d", fg="#ffffff", font=("Segoe UI", 9), relief="flat", bd=6)
        self.installed_listbox.pack(fill="both", expand=True, pady=(0, 8))
        tk.Button(inst_tab, text="Listeyi Yenile", command=self.refresh_installed_mods, bg=self.bg_input, fg="#ffffff",
                  font=("Segoe UI", 9, "bold"), relief="flat", pady=7).pack(fill="x")

    def log(self, msg):
        def _a():
            self.log_text.config(state="normal")
            self.log_text.insert(tk.END, msg + "\\n")
            self.log_text.see(tk.END)
            self.log_text.config(state="disabled")
        self.root.after(0, _a)

    def _refresh_accounts_ui(self):
        self.account_combo["values"] = self.config["users"]
        self.account_combo.set(self.config["active"])

    def _on_account_selected(self, event=None):
        self.config["active"] = self.account_combo.get().strip()
        self._save_config()

    def add_account(self):
        name = self.new_account_entry.get().strip()
        if not name:
            return
        if name not in self.config["users"]:
            self.config["users"].append(name)
        self.config["active"] = name
        self.new_account_entry.delete(0, tk.END)
        self._save_config()
        self._refresh_accounts_ui()

    def delete_account(self):
        name = self.account_combo.get().strip()
        if len(self.config["users"]) <= 1:
            return
        if name in self.config["users"]:
            self.config["users"].remove(name)
            self.config["active"] = self.config["users"][0]
            self._save_config()
            self._refresh_accounts_ui()

    def refresh_all_profiles(self):
        self.all_profiles = [{
            "type": "default",
            "name": "Standart (.minecraft)",
            "game_dir": self.default_mc_dir,
            "loader": self.loader_combo.get().strip() if hasattr(self, "loader_combo") else "fabric",
            "ps5_controller_mode": self.ps5_mode_active,
        }]
        for entry in sorted(os.listdir(self.custom_profiles_root)):
            p_dir = os.path.join(self.custom_profiles_root, entry)
            meta_p = os.path.join(p_dir, "profile.json")
            if os.path.isfile(meta_p):
                try:
                    with open(meta_p, "r", encoding="utf-8") as f:
                        m = json.load(f)
                    m["game_dir"] = p_dir
                    self.all_profiles.append(m)
                except Exception:
                    pass

        self.all_prof_listbox.delete(0, tk.END)
        for p in self.all_profiles:
            mark = " [AKTİF]" if os.path.normpath(p["game_dir"]) == os.path.normpath(self.active_game_dir) else ""
            ps = " [PS5 KONTROLCÜ]" if p.get("ps5_controller_mode") else ""
            self.all_prof_listbox.insert(tk.END, f"{p[\x27name\x27]}{ps}{mark}")

    def activate_selected_profile(self):
        sel = self.all_prof_listbox.curselection()
        if not sel:
            return
        p = self.all_profiles[sel[0]]
        self.active_game_dir = p["game_dir"]
        self.active_profile_info = None if p["type"] == "default" else p
        self.refresh_all_profiles()
        self.refresh_installed_mods()
        self.log(f"Aktif profil: {p[\x27name\x27]}")

    def refresh_installed_mods(self):
        mods_dir = os.path.join(self.active_game_dir, "mods")
        os.makedirs(mods_dir, exist_ok=True)
        files = sorted([f for f in os.listdir(mods_dir) if f.lower().endswith((".jar", ".jar.disabled"))])
        self.installed_listbox.delete(0, tk.END)
        for f in files:
            self.installed_listbox.insert(tk.END, f)

    def load_versions(self):
        try:
            vers = minecraft_launcher_lib.utils.get_version_list()
            releases = [v["id"] for v in vers if v["type"] == "release"]
            self.root.after(0, lambda: (
                self.version_combo.configure(values=releases),
                releases and self.version_combo.current(0),
                self.status_label.config(text="Hazır")
            ))
        except Exception as e:
            self.log(f"Sürüm listesi alınamadı: {e}")

    def start_search_thread(self):
        q = self.mod_search_entry.get().strip()
        ver = self.version_combo.get().strip()
        loader = self.loader_combo.get().strip()
        if not q:
            return
        threading.Thread(target=self._search_mods, args=(q, ver, loader), daemon=True).start()

    def _search_mods(self, q, ver, loader):
        try:
            facets = [[f"versions:{ver}"], ["project_type:mod"]]
            if loader != "vanilla":
                facets.append([f"categories:{loader}"])
            r = self.http.get(f"{MODRINTH_API}/search", params={"query": q, "facets": json.dumps(facets), "limit": 20}, timeout=15)
            r.raise_for_status()
            self.search_results = r.json().get("hits", [])
            self.root.after(0, lambda: (
                self.results_listbox.delete(0, tk.END),
                [self.results_listbox.insert(tk.END, f"{h.get(\x27title\x27)} — {h.get(\x27author\x27)}") for h in self.search_results]
            ))
        except Exception as e:
            self.log(f"Mod arama hatası: {e}")

    def start_mod_download_thread(self):
        sel = self.results_listbox.curselection()
        if not sel:
            return
        hit = self.search_results[sel[0]]
        ver = self.version_combo.get().strip()
        loader = self.loader_combo.get().strip()
        threading.Thread(target=self._download_mod, args=(hit["project_id"], ver, loader), daemon=True).start()

    def _download_mod(self, project_id, ver, loader):
        try:
            r = self.http.get(f"{MODRINTH_API}/project/{project_id}/version", timeout=15)
            r.raise_for_status()
            vers = r.json()
            matched = next((v for v in vers if ver in v.get("game_versions", []) and (loader == "vanilla" or loader in v.get("loaders", []))), vers[0] if vers else None)
            if not matched or not matched.get("files"):
                return
            f_info = matched["files"][0]
            mods_dir = os.path.join(self.active_game_dir, "mods")
            os.makedirs(mods_dir, exist_ok=True)
            out_p = os.path.join(mods_dir, f_info["filename"])
            data = self.http.get(f_info["url"], timeout=30).content
            with open(out_p, "wb") as f:
                f.write(data)
            self.log(f"İndirildi: {f_info[\x27filename\x27]}")
            self.root.after(0, self.refresh_installed_mods)
        except Exception as e:
            self.log(f"Mod indirme hatası: {e}")

    def start_launch_thread(self):
        ver = self.version_combo.get().strip()
        loader = self.loader_combo.get().strip() or "fabric"
        user = self.account_combo.get().strip() or "Thefoxx20"
        if not ver:
            return
        try:
            ram = int(self.ram_entry.get().strip())
        except ValueError:
            ram = 4096
        self.play_btn.config(state="disabled", text="HAZIRLANIYOR...")
        threading.Thread(target=self._launch_mc, args=(user, ver, loader, ram), daemon=True).start()

    def _launch_mc(self, user, ver, loader, ram):
        try:
            minecraft_launcher_lib.install.install_minecraft_version(ver, self.default_mc_dir)
            launch_id = ver
            if loader == "fabric":
                minecraft_launcher_lib.fabric.install_fabric(ver, self.default_mc_dir)
                for entry in os.listdir(os.path.join(self.default_mc_dir, "versions")):
                    if "fabric-loader" in entry and entry.endswith(f"-{ver}"):
                        launch_id = entry
                        break
            if self.ps5_mode_active and loader in PS_SUPPORTED_LOADERS:
                self._apply_controller_flag(self.active_game_dir, True)
            opts = {
                "username": user,
                "uuid": "",
                "token": "",
                "gameDirectory": self.active_game_dir,
                "jvmArguments": [f"-Xmx{ram}M", f"-Xms1024M"],
            }
            cmd = minecraft_launcher_lib.command.get_minecraft_command(launch_id, self.default_mc_dir, opts)
            subprocess.Popen(cmd, cwd=self.active_game_dir)
            self.log(f"Oyun başlatıldı: {launch_id}")
        except Exception as e:
            self.log(f"Başlatma hatası: {e}")
        finally:
            self.root.after(0, lambda: self.play_btn.config(state="normal", text="OYNA"))

    def _check_update(self, manual=False):
        try:
            for branch in ("main", "master"):
                for name in ("FoxLauncher.py", "ana", "launcher.py", "main.py"):
                    url = f"https://raw.githubusercontent.com/{GITHUB_OWNER}/{GITHUB_REPO}/{branch}/{name}?t={int(time.time())}"
                    try:
                        req = urllib.request.Request(url, headers={"User-Agent": "FLC-Updater"})
                        with urllib.request.urlopen(req, timeout=10) as resp:
                            code = resp.read().decode("utf-8", errors="replace")
                        if "class FoxLauncher" in code and len(code) > 1000:
                            cur_file = os.path.abspath(sys.argv[0])
                            if cur_file.lower().endswith(".py") and os.path.isfile(cur_file):
                                with open(cur_file, "r", encoding="utf-8", errors="replace") as f:
                                    local_c = f.read()
                                if hashlib.sha256(code.encode("utf-8")).hexdigest() != hashlib.sha256(local_c.encode("utf-8")).hexdigest():
                                    with open(cur_file, "w", encoding="utf-8") as f:
                                        f.write(code)
                                    self.log("[GÜNCELLEME] Yeni sürüm indirildi, yeniden başlatılıyor...")
                                    subprocess.Popen([sys.executable, cur_file])
                                    self.root.after(0, self.root.destroy)
                                    return
                    except Exception:
                        continue
            if manual:
                self.log("[GÜNCELLEME] Güncel sürüm kontrolü tamamlandı.")
        except Exception as e:
            self.log(f"[GÜNCELLEME] Hata: {e}")


if __name__ == "__main__":
    root = tk.Tk()
    app = FoxLauncher(root)
    root.mainloop()
'''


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
        self.root.title("FOXLAUNCHER (FLC) — Kurulum ve Otomatik Güncelleyici")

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
            title_row, text="  TEMEL KURULUM + OTOMATİK GÜNCELLEME", font=("Segoe UI", 9, "bold"),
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
            title_row, text="AŞAMA 1 / 2 — Ayarlar",
            font=("Segoe UI", 9, "bold"), fg="#fed7aa", bg="#361408", padx=12, pady=5
        )
        self.stage_badge.pack(side="right")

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
            self.stage2_nav_frame, text="Temel Launcher'ı Kur ve Güncelle", command=self.start_install,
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
            left_card, text="GÜNCELLEME & BİLDİRİMLER",
            font=("Segoe UI", 9, "bold"), fg=self.accent_fox, bg=self.bg_card
        ).pack(anchor="w", pady=(0, 8))

        self._make_check(left_card, "Temel kurulum sonrası otomatik güncelle", self.auto_update_check_var, "GitHub'daki güncel sürümü indirip üzerine yazar.")
        self._make_check(left_card, "Güncelleme varsa sor", self.auto_update_ask_var, "Kapalıysa sormadan günceller.")
        self._make_check(left_card, "Güncelleme bildirimleri", self.notify_update_var, "Yeni sürüm uyarılarını gösterir.")
        self._make_check(left_card, "Mod indirme bildirimi", self.notify_mod_done_var, "İndirme tamamlanınca bilgi verir.")
        self._make_check(left_card, "Oyun durum bildirimi", self.notify_game_state_var, "Oyun kapanınca uyarı verir.")

        right_outer, right_card = self._make_card(grid, padx=14, pady=12)
        right_outer.grid(row=0, column=1, sticky="nsew", padx=(7, 0), pady=(0, 10))

        tk.Label(
            right_card, text="BAŞLANGIÇ & ÇALIŞTIRMA",
            font=("Segoe UI", 9, "bold"), fg="#60a5fa", bg=self.bg_card
        ).pack(anchor="w", pady=(0, 8))

        self._make_check(right_card, "Windows açılışında başlat", self.win_startup_var, "Bilgisayar açılışında başlatır.")
        self._make_check(right_card, "Sessiz Mod (pythonw.exe)", self.silent_launch_var, "Ek konsol penceresi açmadan başlatır.")
        self._make_check(right_card, "Kurulum bitince hemen aç", self.auto_open_after_var, "Kurulum tamamlanınca launcher'ı açar.")

        bottom_outer, bottom_card = self._make_card(self.settings_page, padx=14, pady=12)
        bottom_outer.pack(fill="x")
        bottom_card.columnconfigure(0, weight=2)
        bottom_card.columnconfigure(1, weight=1)
        bottom_card.columnconfigure(2, weight=1)

        path_row = tk.Frame(bottom_card, bg=self.bg_card)
        path_row.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 8))

        tk.Label(path_row, text="Kurulum Klasörü:", font=("Segoe UI", 8, "bold"),
                 fg=self.text_muted, bg=self.bg_card).pack(side="left", padx=(0, 8))
        tk.Entry(
            path_row, textvariable=self.install_dir_var, bg=self.bg_input, fg="#fdba74",
            insertbackground=self.text_main, relief="flat", bd=5, font=("Consolas", 9)
        ).pack(side="left", fill="x", expand=True, padx=(0, 8))
        tk.Button(
            path_row, text="Gözat...", command=self._choose_install_dir,
            bg=self.bg_input, fg=self.text_main, relief="flat", padx=12, pady=4,
            font=("Segoe UI", 8, "bold"), cursor="hand2"
        ).pack(side="left")

        tk.Label(bottom_card, text="Oyuncu Adı", font=("Segoe UI", 8), fg=self.text_muted, bg=self.bg_card).grid(row=1, column=0, sticky="w")
        tk.Label(bottom_card, text="RAM (MB)", font=("Segoe UI", 8), fg=self.text_muted, bg=self.bg_card).grid(row=1, column=1, sticky="w", padx=(10, 0))
        tk.Label(bottom_card, text="Loader", font=("Segoe UI", 8), fg=self.text_muted, bg=self.bg_card).grid(row=1, column=2, sticky="w", padx=(10, 0))

        tk.Entry(bottom_card, textvariable=self.default_user_var, bg=self.bg_input, fg=self.text_main,
                 insertbackground=self.text_main, relief="flat", bd=5, font=("Segoe UI", 9)).grid(row=2, column=0, sticky="ew", pady=(3, 0))
        ttk.Combobox(bottom_card, textvariable=self.default_ram_var, state="readonly",
                     values=["2048", "4096", "6144", "8192", "12288"], font=("Segoe UI", 9)).grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=(3, 0))
        ttk.Combobox(bottom_card, textvariable=self.default_loader_var, state="readonly",
                     values=["fabric", "forge", "neoforge", "quilt", "vanilla"], font=("Segoe UI", 9)).grid(row=2, column=2, sticky="ew", padx=(10, 0), pady=(3, 0))

    def _make_check(self, parent, title, var, subtitle):
        box = tk.Frame(parent, bg=self.bg_card)
        box.pack(fill="x", pady=(0, 6))
        tk.Checkbutton(
            box, text=title, variable=var, bg=self.bg_card, fg=self.text_main,
            selectcolor=self.bg_input, activebackground=self.bg_card,
            activeforeground=self.text_main, font=("Segoe UI", 9, "bold"),
            anchor="w", cursor="hand2"
        ).pack(fill="x")
        tk.Label(
            box, text=subtitle, font=("Segoe UI", 7), fg=self.text_muted,
            bg=self.bg_card, anchor="w", justify="left"
        ).pack(fill="x", padx=(24, 0))

    def _choose_install_dir(self):
        chosen = filedialog.askdirectory(title="Kurulum Klasörünü Seç")
        if chosen:
            self.install_dir_var.set(chosen)

    def _go_to_install_stage(self):
        target_dir = self.install_dir_var.get().strip() or os.path.join(self.mc_dir, "flc_app")
        self.launcher_py_path = os.path.join(target_dir, "FoxLauncher.py")
        self.desktop_shortcut_path = os.path.join(self.desktop_dir, "Fox Launcher.lnk")
        self.target_summary_label.config(
            text=f"Masaüstü Kısayolu: {self.desktop_shortcut_path}\nProgram Dosyası: {self.launcher_py_path}"
        )
        self.settings_page.pack_forget()
        self.stage1_nav_frame.pack_forget()
        self.install_page.pack(fill="both", expand=True)
        self.stage2_nav_frame.pack(fill="x")
        self.stage_badge.config(text="AŞAMA 2 / 2 — Kurulum & Güncelleme", bg="#172554", fg="#bfdbfe")

    def _go_back_to_settings(self):
        self.install_page.pack_forget()
        self.stage2_nav_frame.pack_forget()
        self.settings_page.pack(fill="both", expand=True)
        self.stage1_nav_frame.pack(fill="x")
        self.stage_badge.config(text="AŞAMA 1 / 2 — Ayarlar", bg="#361408", fg="#fed7aa")

    def _build_install_page(self):
        info_outer, info_box = self._make_card(self.install_page, padx=16, pady=12)
        info_outer.pack(fill="x", pady=(0, 12))

        self.launcher_py_path = os.path.join(self.mc_dir, "flc_app", "FoxLauncher.py")
        self.desktop_shortcut_path = os.path.join(self.desktop_dir, "Fox Launcher.lnk")
        self.target_summary_label = tk.Label(
            info_box,
            text=f"Masaüstü Kısayolu: {self.desktop_shortcut_path}\nProgram Dosyası: {self.launcher_py_path}",
            font=("Consolas", 9, "bold"), fg="#fdba74", bg=self.bg_card, justify="left"
        )
        self.target_summary_label.pack(anchor="w")

        self.step_label = tk.Label(
            self.install_page, text="Kuruluma başlamak için alttaki butona bas.",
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
        self.start_btn.config(state="disabled", text="Kuruluyor ve Güncelleniyor...")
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
            "$sc.Description = 'FOXLAUNCHER Minecraft Başlatıcı'; "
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
        self.log(f"[MASAÜSTÜ] Kısayol hazır: {shortcut_path}")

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
                else:
                    try:
                        winreg.DeleteValue(key, "FOXLAUNCHER_FLC")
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

    def _read_url_with_retry(self, url, headers, timeout=15, retries=1):
        last_err = None
        for attempt in range(retries + 1):
            try:
                req = urllib.request.Request(url, headers=headers)
                with urllib.request.urlopen(req, timeout=timeout) as resp:
                    return resp.read()
            except Exception as e:
                last_err = e
                if attempt < retries:
                    time.sleep(0.5)
        raise last_err

    def _looks_like_launcher_code(self, text):
        cleaned = text.strip()
        if len(cleaned) < 500 or cleaned.lstrip().startswith(("<!DOCTYPE html", "<html")):
            return False
        return "class FoxLauncher" in cleaned

    def _fetch_latest_remote_code(self):
        headers = {
            "User-Agent": "FLC-SetupWizard/3.1",
            "Accept": "application/vnd.github+json",
        }
        raw_urls = []

        for branch in PREFERRED_BRANCHES:
            tree_api = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/git/trees/{branch}?recursive=1"
            try:
                data = json.loads(self._read_url_with_retry(tree_api, headers, timeout=10, retries=0).decode("utf-8"))
                for item in data.get("tree", []):
                    path = item.get("path", "")
                    low = path.lower()
                    if item.get("type") == "blob" and "kurulum" not in low and not low.endswith((".md", ".png", ".jpg", ".ico", ".exe")):
                        raw_urls.append(self._make_raw_url(branch, path))
            except Exception:
                pass

        for branch in PREFERRED_BRANCHES:
            for name in CANDIDATE_FILES:
                raw_urls.append(self._make_raw_url(branch, name))

        for raw_url in dict.fromkeys(raw_urls):
            try:
                content = self._read_url_with_retry(raw_url, headers, timeout=12, retries=0).decode("utf-8", errors="replace")
                if self._looks_like_launcher_code(content):
                    return content
            except Exception:
                continue

        for branch in PREFERRED_BRANCHES:
            zip_url = f"https://codeload.github.com/{REPO_OWNER}/{REPO_NAME}/zip/refs/heads/{branch}"
            try:
                zip_bytes = self._read_url_with_retry(zip_url, headers, timeout=20, retries=0)
                with zipfile.ZipFile(io.BytesIO(zip_bytes)) as zf:
                    for member in zf.infolist():
                        if member.is_dir():
                            continue
                        low = member.filename.lower()
                        if "kurulum" in low or low.endswith((".md", ".png", ".jpg", ".ico", ".exe")):
                            continue
                        content = zf.read(member).decode("utf-8", errors="replace")
                        if self._looks_like_launcher_code(content):
                            return content
            except Exception:
                continue

        return None

    def _install_missing_packages(self):
        pip_python = self._get_python_executable(prefer_console=True)
        total = len(REQUIRED_PACKAGES)
        for idx, (import_name, pip_name) in enumerate(REQUIRED_PACKAGES, start=1):
            pct = 10 + int((idx / total) * 25)
            if self._is_package_installed(import_name):
                self.log(f"[OK] '{pip_name}' zaten kurulu.")
                self.set_step(f"'{pip_name}' hazır...", pct)
                continue

            self.log(f"[KURULUYOR] '{pip_name}'...")
            self.set_step(f"Kütüphane kuruluyor: {pip_name}...", pct)
            creation_flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            res = subprocess.run(
                [pip_python, "-m", "pip", "install", "--upgrade", pip_name],
                capture_output=True,
                text=True,
                creationflags=creation_flags,
            )
            if res.returncode != 0:
                res_user = subprocess.run(
                    [pip_python, "-m", "pip", "install", "--user", "--upgrade", pip_name],
                    capture_output=True,
                    text=True,
                    creationflags=creation_flags,
                )
                if res_user.returncode != 0:
                    raise RuntimeError(f"'{pip_name}' kurulamadı:\n{(res_user.stderr or res.stderr or '').strip()}")
            self.log(f"[TAMAM] '{pip_name}' kuruldu.")

    def _run_wizard(self):
        try:
            self.set_step("Adım 1/4: Gereksinimler kontrol ediliyor...", 10)
            self.log("=== ADIM 1: GEREKSİNİMLER ===")
            self._install_missing_packages()

            self.set_step("Adım 2/4: Temel launcher kuruluyor...", 45)
            self.log("\n=== ADIM 2: TEMEL LAUNCHER KURULUMU ===")
            target_dir = os.path.dirname(self.launcher_py_path)
            os.makedirs(target_dir, exist_ok=True)
            with open(self.launcher_py_path, "w", encoding="utf-8") as f:
                f.write(BASE_LAUNCHER_CODE)
            self.log(f"[TEMEL KURULDU] {self.launcher_py_path}")
            self._create_desktop_fox_shortcut()

            self.set_step("Adım 3/4: Ayarlar kaydediliyor...", 70)
            self.log("\n=== ADIM 3: AYARLAR ===")
            self._write_user_preferences()
            self._configure_windows_startup(self.win_startup_var.get(), self.launcher_py_path)

            self.set_step("Adım 4/4: Otomatik güncelleme denetleniyor...", 88)
            self.log("\n=== ADIM 4: OTOMATİK GÜNCELLEME ===")
            if self.auto_update_check_var.get():
                remote_code = self._fetch_latest_remote_code()
                if remote_code:
                    with open(self.launcher_py_path, "w", encoding="utf-8") as f:
                        f.write(remote_code)
                    self.log(f"[GÜNCELLENDİ] En güncel sürüm uygulandı ({len(remote_code)} karakter).")
                else:
                    self.log("[BİLGİ] GitHub'dan yeni sürüm alınamadı; temel launcher kullanıma hazır.")
            else:
                self.log("[BİLGİ] Otomatik güncelleme kapalı; temel launcher hazır.")

            self.set_step("Kurulum tamamlandı!", 100)
            self.log("\n=== KURULUM TAMAMLANDI ===")

            self.root.after(0, lambda: (
                self.start_btn.config(text="Kurulum Tamamlandı ✓"),
                self.back_btn.config(state="normal"),
                self.launch_now_btn.config(state="normal")
            ))

            if self.auto_open_after_var.get():
                self.root.after(500, self.launch_installed_app)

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
            messagebox.showerror("Hata", "FoxLauncher.py bulunamadı.")
            return
        python_exe = self._get_python_executable(prefer_console=False)
        subprocess.Popen([python_exe, self.launcher_py_path], cwd=os.path.dirname(self.launcher_py_path))
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = FoxSetupWizard(root)
    root.mainloop()
