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
import datetime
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
from tkinter import ttk, messagebox
import urllib.request
import requests
import minecraft_launcher_lib

LAUNCHER_VERSION = "1.6.0-PS5-HORIZON"
GITHUB_OWNER = "sadecebiri6464-jpg"
GITHUB_REPO = "-E-YARAMAZ-SADECE-KAYNAK-KOD-SADECE-KURULUM-S-H-RBAZI-N"
MODRINTH_API = "https://api.modrinth.com/v2"
MOD_LOADERS = {"fabric", "forge", "quilt", "neoforge"}
CONTROLLER_MOD_SLUGS = ["controlify", "midnightcontrols", "controllable"]

if sys.platform == "win32":
    try:
        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("FLC.FoxLauncher.PS5.6")
    except Exception:
        pass

try:
    from PIL import Image, ImageDraw, ImageTk
    HAS_PIL = True
except ImportError:
    HAS_PIL = False

try:
    import pygame
    HAS_PYGAME = True
except ImportError:
    HAS_PYGAME = False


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


def create_tk_fox_photo(size=36):
    bgra = _render_fox_rgba_pixels(size)
    photo = tk.PhotoImage(width=size, height=size)
    rows = []
    for y in range(size):
        row_colors = []
        for x in range(size):
            idx = (y * size + x) * 4
            b, g, r, a = bgra[idx], bgra[idx + 1], bgra[idx + 2], bgra[idx + 3]
            row_colors.append("#0b061a" if a == 0 else f"#{r:02x}{g:02x}{b:02x}")
        rows.append("{" + " ".join(row_colors) + "}")
    photo.put(" ".join(rows))
    return photo


def _make_ps5_wallpaper_image(width, height, accent_hex="#7c3aed"):
    if not HAS_PIL:
        return None
    img = Image.new("RGB", (max(1, width), max(1, height)), (14, 7, 34))
    draw = ImageDraw.Draw(img, "RGBA")
    w, h = img.size

    # Mor-mavi rift gradyan katmanları
    for y in range(0, h, 8):
        t = y / max(1, h)
        r = int(18 + 56 * (1.0 - abs(t - 0.45)))
        g = int(8 + 24 * (1.0 - t))
        b = int(42 + 95 * (1.0 - abs(t - 0.35)))
        draw.rectangle([0, y, w, y + 8], fill=(r, g, b, 255))

    # Merkezdeki rift / enerji halkaları
    cx, cy = int(w * 0.56), int(h * 0.46)
    for rad, col in [
        (int(min(w, h) * 0.42), (124, 58, 237, 55)),
        (int(min(w, h) * 0.30), (37, 99, 235, 70)),
        (int(min(w, h) * 0.19), (168, 85, 247, 95)),
        (int(min(w, h) * 0.11), (10, 6, 24, 210)),
    ]:
        draw.ellipse([cx - rad, cy - rad, cx + rad, cy + rad], fill=col)

    # Yıldırım / rift çizgileri
    pts1 = [(0, int(h * 0.22)), (int(w * 0.25), int(h * 0.35)), (int(w * 0.42), int(h * 0.28)), (cx, cy)]
    pts2 = [(w, int(h * 0.18)), (int(w * 0.78), int(h * 0.34)), (cx, cy)]
    draw.line(pts1, fill=(192, 132, 252, 120), width=3)
    draw.line(pts2, fill=(96, 165, 250, 110), width=3)

    # Alt koyu okunabilirlik karartması
    for y in range(int(h * 0.58), h, 6):
        alpha = min(225, int(90 + 135 * ((y - h * 0.58) / max(1, h * 0.42))))
        draw.rectangle([0, y, w, y + 6], fill=(6, 8, 20, alpha))

    return ImageTk.PhotoImage(img)


class FoxLauncher:
    def __init__(self, root):
        self.root = root
        self.root.title(f"FOXLAUNCHER PS5 EDITION ({LAUNCHER_VERSION})")
        self.root.geometry("1280x760")
        self.root.minsize(1000, 650)

        self.bg_main = "#0b071c"
        self.bg_glass = "#130f29"
        self.bg_card = "#12182b"
        self.bg_input = "#1d2742"
        self.ps_blue = "#0070d1"
        self.accent_green = "#10b981"
        self.text_main = "#ffffff"
        self.text_muted = "#cbd5e1"
        self.root.configure(bg=self.bg_main)

        self.http = requests.Session()
        self.http.headers.update({"User-Agent": f"FLC-FoxLauncher/{LAUNCHER_VERSION}"})

        self.default_mc_dir = minecraft_launcher_lib.utils.get_minecraft_directory()
        self.profiles_root = os.path.join(self.default_mc_dir, "flc_profiles")
        os.makedirs(self.profiles_root, exist_ok=True)
        os.makedirs(os.path.join(self.default_mc_dir, "mods"), exist_ok=True)

        self.config_file = os.path.join(self.default_mc_dir, "flc_config.json")
        self.config = self._load_config()
        self.ps5_mode = bool(self.config.get("ps5_mode", True))

        self.active_game_dir = self.default_mc_dir
        self.active_profile = None
        self.profiles = []
        self.store_results = []
        self.installed_mods = []
        self.views = {}
        self.top_nav_btns = {}
        self.current_view = "games"
        self._bg_photo = None
        self._joy_ready = False
        self._joysticks = []
        self._last_joy_time = 0.0

        self.logo_img = create_tk_fox_photo(34)
        try:
            self.root.iconphoto(True, self.logo_img)
        except Exception:
            pass

        self._setup_styles()
        self._build_ui()
        self.refresh_profiles()
        self.refresh_mods()
        self._apply_theme_mode()
        self.switch_view("games")
        self._init_controller()
        self._tick_clock()
        threading.Thread(target=self._load_versions, daemon=True).start()
        if self.config.get("auto_update_check", True):
            threading.Thread(target=self._check_update, args=(False,), daemon=True).start()

    def _setup_styles(self):
        style = ttk.Style()
        try:
            style.theme_use("clam")
        except Exception:
            pass
        style.configure(
            "TCombobox",
            fieldbackground=self.bg_input,
            background=self.bg_input,
            foreground=self.text_main,
            arrowcolor="#38bdf8",
            borderwidth=0,
            padding=4,
        )

    def _load_config(self):
        defaults = {
            "active": "Thefoxx20",
            "users": ["Thefoxx20"],
            "ram_mb": 4096,
            "default_loader": "fabric",
            "ps5_mode": True,
            "auto_update_check": True,
        }
        if os.path.isfile(self.config_file):
            try:
                with open(self.config_file, "r", encoding="utf-8") as f:
                    d = json.load(f)
                users = [u.strip() for u in d.get("users", []) if u.strip()] or ["Thefoxx20"]
                active = d.get("active", users[0])
                if active not in users:
                    active = users[0]
                return {**defaults, **d, "active": active, "users": users}
            except Exception:
                pass
        return defaults

    def _save_config(self):
        with open(self.config_file, "w", encoding="utf-8") as f:
            json.dump(self.config, f, ensure_ascii=False, indent=2)

    def _tick_clock(self):
        now_str = datetime.datetime.now().strftime("%I:%M %p").lstrip("0")
        if hasattr(self, "clock_lbl"):
            self.clock_lbl.config(text=now_str)
        self.root.after(15000, self._tick_clock)

    def _init_controller(self):
        if not HAS_PYGAME:
            self.ctrl_lbl.config(text="PS3+ Kontrolcü")
            return
        try:
            if not pygame.get_init():
                pygame.init()
            if not pygame.joystick.get_init():
                pygame.joystick.init()
            self._joysticks = []
            for i in range(pygame.joystick.get_count()):
                js = pygame.joystick.Joystick(i)
                js.init()
                self._joysticks.append(js)
            if self._joysticks:
                self.ctrl_lbl.config(text=f"PAD: {self._joysticks[0].get_name()[:18]}", fg="#38bdf8")
            else:
                self.ctrl_lbl.config(text="PS3+ PAD", fg=self.text_muted)
            self._joy_ready = True
            self._poll_controller()
        except Exception:
            pass

    def _poll_controller(self):
        if HAS_PYGAME and self._joy_ready:
            try:
                pygame.event.pump()
                now = time.monotonic()
                if now - self._last_joy_time > 0.24:
                    tabs = ["games", "media", "store", "profiles", "mods"]
                    for js in self._joysticks:
                        bn = js.get_numbuttons()
                        if bn > 5 and js.get_button(5):
                            self.switch_view(tabs[(tabs.index(self.current_view) + 1) % len(tabs)])
                            self._last_joy_time = now
                            break
                        if bn > 4 and js.get_button(4):
                            self.switch_view(tabs[(tabs.index(self.current_view) - 1) % len(tabs)])
                            self._last_joy_time = now
                            break
                        if js.get_numhats() > 0:
                            hx, _ = js.get_hat(0)
                            if hx != 0 and self.profiles:
                                cur = 0
                                for i, p in enumerate(self.profiles):
                                    if os.path.normpath(p["game_dir"]) == os.path.normpath(self.active_game_dir):
                                        cur = i
                                        break
                                self.select_profile(self.profiles[(cur + (1 if hx > 0 else -1)) % len(self.profiles)])
                                self._last_joy_time = now
                                break
            except Exception:
                pass
        self.root.after(80, self._poll_controller)

    def _build_ui(self):
        # Tam Ekran PS5 Arka Plan Tuvali
        self.bg_canvas = tk.Canvas(self.root, bg=self.bg_main, highlightthickness=0)
        self.bg_canvas.place(relx=0, rely=0, relwidth=1, relheight=1)
        self.bg_canvas.bind("<Configure>", self._on_resize_bg)

        self.root_overlay = tk.Frame(self.root, bg=self.bg_main)
        self.root_overlay.place(relx=0, rely=0, relwidth=1, relheight=1)

        # Üst Bar: Sol üstte Games / Media, sağ üstte Mod/PS5/Saat
        top_bar = tk.Frame(self.root_overlay, bg="#0b071c", padx=26, pady=12)
        top_bar.pack(fill="x")

        left_nav = tk.Frame(top_bar, bg="#0b071c")
        left_nav.pack(side="left")

        for key, title in [("games", "Games"), ("media", "Media")]:
            b = tk.Button(
                left_nav, text=title, command=lambda k=key: self.switch_view(k),
                bg="#0b071c", fg="#ffffff", activebackground="#0b071c",
                activeforeground="#38bdf8", font=("Segoe UI", 13, "bold"),
                relief="flat", bd=0, padx=8, pady=2, cursor="hand2"
            )
            b.pack(side="left", padx=(0, 18))
            self.top_nav_btns[key] = b

        right_nav = tk.Frame(top_bar, bg="#0b071c")
        right_nav.pack(side="right")

        self.ps5_btn = tk.Button(
            right_nav, text="PS5 Mode: AÇIK", command=self.toggle_ps5_mode,
            bg=self.ps_blue, fg="#ffffff", font=("Segoe UI", 8, "bold"),
            relief="flat", padx=12, pady=5, cursor="hand2"
        )
        self.ps5_btn.pack(side="left", padx=(0, 10))

        self.ctrl_lbl = tk.Label(
            right_nav, text="PS3+ PAD", font=("Segoe UI", 8, "bold"),
            fg=self.text_muted, bg="#141c33", padx=10, pady=5
        )
        self.ctrl_lbl.pack(side="left", padx=(0, 12))

        self.clock_lbl = tk.Label(
            right_nav, text="10:24 PM", font=("Segoe UI", 11, "bold"),
            fg="#ffffff", bg="#0b071c"
        )
        self.clock_lbl.pack(side="left")

        # Görseldeki Yatay Simge Şeridi (Store + Oyun/Profil Kutuları)
        self.icon_strip_wrap = tk.Frame(self.root_overlay, bg="#0b071c", padx=26, pady=6)
        self.icon_strip_wrap.pack(fill="x")

        self.icon_strip = tk.Frame(self.icon_strip_wrap, bg="#0b071c")
        self.icon_strip.pack(anchor="w")

        self.selected_strip_caption = tk.Label(
            self.icon_strip_wrap, text="PlayStation Store — Mod İndirme & Mağaza",
            font=("Segoe UI", 9), fg="#e2e8f0", bg="#0b071c"
        )
        self.selected_strip_caption.pack(anchor="w", pady=(4, 0))

        # Ana Sahne (Seçili Görünüm)
        self.stage = tk.Frame(self.root_overlay, bg="#0b071c", padx=26, pady=8)
        self.stage.pack(fill="both", expand=True)

        self.views["games"] = self._build_games_view(self.stage)
        self.views["media"] = self._build_media_view(self.stage)
        self.views["store"] = self._build_store_view(self.stage)
        self.views["profiles"] = self._build_profiles_view(self.stage)
        self.views["mods"] = self._build_mods_view(self.stage)

        self._rebuild_icon_strip()

    def _on_resize_bg(self, event=None):
        if not HAS_PIL or not self.ps5_mode:
            self._bg_photo = None
            return
        w = max(400, self.root.winfo_width())
        h = max(300, self.root.winfo_height())
        self._bg_photo = _make_ps5_wallpaper_image(w, h)
        if self._bg_photo:
            self.bg_canvas.delete("all")
            self.bg_canvas.create_image(0, 0, anchor="nw", image=self._bg_photo)

    def switch_view(self, view_key):
        self.current_view = view_key
        for k, f in self.views.items():
            f.pack_forget()
        for k, b in self.top_nav_btns.items():
            if k == view_key:
                b.config(fg="#ffffff", underline=0)
            else:
                b.config(fg="#94a3b8")
        self.views[view_key].pack(fill="both", expand=True)

    # --- YATAY SİMGE ŞERİDİ (GÖRSELDEKİ ÜST KUTU BANDI) ---
    def _rebuild_icon_strip(self):
        for w in self.icon_strip.winfo_children():
            w.destroy()

        # 1. Büyük Mavi PS Store Simgesi (Görseldeki sol büyük kare)
        store_box = tk.Frame(
            self.icon_strip, bg=self.ps_blue, width=66, height=66,
            highlightthickness=2 if self.current_view == "store" else 0,
            highlightbackground="#ffffff", cursor="hand2"
        )
        store_box.pack(side="left", padx=(0, 12))
        store_box.pack_propagate(False)
        s_lbl = tk.Label(store_box, text="PS\nSTORE", font=("Segoe UI", 9, "bold"),
                         fg="#ffffff", bg=self.ps_blue)
        s_lbl.place(relx=0.5, rely=0.5, anchor="center")
        for w in (store_box, s_lbl):
            w.bind("<Button-1>", lambda e: (
                self.selected_strip_caption.config(text="PlayStation Store — Mod Arama & İndirme"),
                self.switch_view("store")
            ))

        # 2. Oyun / Profil Kare Simgeleri
        palette = ["#1d4ed8", "#7c3aed", "#0f766e", "#b45309", "#be123c", "#0369a1"]
        for idx, p in enumerate(self.profiles[:7]):
            is_act = os.path.normpath(p["game_dir"]) == os.path.normpath(self.active_game_dir)
            c_bg = palette[idx % len(palette)]
            tile = tk.Frame(
                self.icon_strip, bg=c_bg, width=54, height=54,
                highlightthickness=2 if is_act else 0,
                highlightbackground="#ffffff", cursor="hand2"
            )
            tile.pack(side="left", padx=(0, 8))
            tile.pack_propagate(False)
            short_name = "".join(ch for ch in p["name"] if ch.isalnum())[:3].upper() or "MC"
            t_lbl = tk.Label(tile, text=short_name, font=("Segoe UI", 9, "bold"),
                             fg="#ffffff", bg=c_bg)
            t_lbl.place(relx=0.5, rely=0.5, anchor="center")
            for w in (tile, t_lbl):
                w.bind("<Button-1>", lambda e, prof=p: (
                    self.selected_strip_caption.config(text=f"{prof[\x27name\x27]} — {(prof.get(\x27loader\x27) or \x27fabric\x27).upper()}"),
                    self.select_profile(prof),
                    self.switch_view("games")
                ))

        # 3. Hızlı Menü Kısayol Kareleri (Yeni Profil Oluştur / Kurulu Modlar)
        quick_actions = [
            ("+ PROFİL", "#1e293b", "Yeni Profil Oluştur & Yönet", lambda: self.switch_view("profiles")),
            ("MODLAR", "#1e293b", "Kurulu Modları Görüntüle", lambda: self.switch_view("mods")),
        ]
        for txt, bgc, cap, fn in quick_actions:
            qb = tk.Frame(self.icon_strip, bg=bgc, width=54, height=54,
                          highlightthickness=1, highlightbackground="#475569", cursor="hand2")
            qb.pack(side="left", padx=(0, 8))
            qb.pack_propagate(False)
            ql = tk.Label(qb, text=txt, font=("Segoe UI", 7, "bold"), fg="#e2e8f0", bg=bgc)
            ql.place(relx=0.5, rely=0.5, anchor="center")
            for w in (qb, ql):
                w.bind("<Button-1>", lambda e, c=cap, cb=fn: (
                    self.selected_strip_caption.config(text=c),
                    cb()
                ))

    # --- GÖRÜNÜM 1: GAMES (SEÇİLİ OYUN + BAŞLAT + ALT YATAY KART BANDI) ---
    def _build_games_view(self, parent):
        view = tk.Frame(parent, bg="#0b071c")

        hero_row = tk.Frame(view, bg="#0b071c")
        hero_row.pack(fill="both", expand=True, pady=(4, 10))
        hero_row.columnconfigure(0, weight=6)
        hero_row.columnconfigure(1, weight=4)
        hero_row.rowconfigure(0, weight=1)

        # Sol: Büyük Seçili Oyun Başlığı ve Hızlı Başlat / Kontrolcü Bilgisi
        hero_left = tk.Frame(hero_row, bg="#120c26", padx=22, pady=18,
                             highlightthickness=1, highlightbackground="#3b286e")
        hero_left.grid(row=0, column=0, sticky="nsew", padx=(0, 10))

        self.hero_tag = tk.Label(hero_left, text="SEÇİLİ OYUN PROFİLİ",
                                 font=("Segoe UI", 8, "bold"), fg="#c084fc", bg="#120c26")
        self.hero_tag.pack(anchor="w")

        self.hero_title = tk.Label(hero_left, text="Standart (.minecraft)",
                                   font=("Segoe UI", 24, "bold"), fg="#ffffff", bg="#120c26")
        self.hero_title.pack(anchor="w", pady=(2, 4))

        self.hero_meta = tk.Label(hero_left, text="Loader: FABRIC  •  0 Mod  •  PS5 Kontrolcü Hazır",
                                  font=("Segoe UI", 10), fg="#cbd5e1", bg="#120c26")
        self.hero_meta.pack(anchor="w", pady=(0, 14))

        ctrl_grid = tk.Frame(hero_left, bg="#120c26")
        ctrl_grid.pack(fill="x", pady=(0, 14))
        ctrl_grid.columnconfigure(0, weight=2)
        ctrl_grid.columnconfigure(1, weight=2)
        ctrl_grid.columnconfigure(2, weight=2)
        ctrl_grid.columnconfigure(3, weight=1)

        tk.Label(ctrl_grid, text="Oyuncu", fg="#94a3b8", bg="#120c26", font=("Segoe UI", 8)).grid(row=0, column=0, sticky="w")
        tk.Label(ctrl_grid, text="Sürüm", fg="#94a3b8", bg="#120c26", font=("Segoe UI", 8)).grid(row=0, column=1, sticky="w", padx=(8, 0))
        tk.Label(ctrl_grid, text="Loader", fg="#94a3b8", bg="#120c26", font=("Segoe UI", 8)).grid(row=0, column=2, sticky="w", padx=(8, 0))
        tk.Label(ctrl_grid, text="RAM", fg="#94a3b8", bg="#120c26", font=("Segoe UI", 8)).grid(row=0, column=3, sticky="w", padx=(8, 0))

        self.account_combo = ttk.Combobox(ctrl_grid, state="readonly", font=("Segoe UI", 9))
        self.account_combo.grid(row=1, column=0, sticky="ew", pady=(3, 0))
        self.account_combo.bind("<<ComboboxSelected>>", self._on_account_change)

        self.version_combo = ttk.Combobox(ctrl_grid, state="readonly", font=("Segoe UI", 9))
        self.version_combo.grid(row=1, column=1, sticky="ew", padx=(8, 0), pady=(3, 0))

        self.loader_combo = ttk.Combobox(ctrl_grid, state="readonly", font=("Segoe UI", 9),
                                         values=["fabric", "forge", "quilt", "neoforge", "vanilla"])
        self.loader_combo.set(self.config.get("default_loader", "fabric"))
        self.loader_combo.grid(row=1, column=2, sticky="ew", padx=(8, 0), pady=(3, 0))

        self.ram_entry = tk.Entry(ctrl_grid, bg=self.bg_input, fg="#ffffff", insertbackground="#ffffff",
                                  relief="flat", bd=5, width=7, font=("Segoe UI", 9))
        self.ram_entry.insert(0, str(self.config.get("ram_mb", 4096)))
        self.ram_entry.grid(row=1, column=3, sticky="ew", padx=(8, 0), pady=(3, 0))

        act_row = tk.Frame(hero_left, bg="#120c26")
        act_row.pack(fill="x")

        self.play_btn = tk.Button(
            act_row, text="OYUNU BAŞLAT", command=self.start_launch_thread,
            bg=self.ps_blue, fg="#ffffff", font=("Segoe UI", 11, "bold"),
            relief="flat", padx=24, pady=10, cursor="hand2"
        )
        self.play_btn.pack(side="left", padx=(0, 10))

        tk.Button(
            act_row, text="PS5 Store'a Git", command=lambda: self.switch_view("store"),
            bg="#1e293b", fg="#ffffff", font=("Segoe UI", 10, "bold"),
            relief="flat", padx=16, pady=10, cursor="hand2"
        ).pack(side="left", padx=(0, 10))

        tk.Button(
            act_row, text="+ Yeni Profil", command=lambda: self.switch_view("profiles"),
            bg="#1e293b", fg="#38bdf8", font=("Segoe UI", 10, "bold"),
            relief="flat", padx=16, pady=10, cursor="hand2"
        ).pack(side="left")

        self.status_lbl = tk.Label(hero_left, text="Hazır", fg="#86efac", bg="#120c26",
                                   font=("Segoe UI", 9, "bold"), anchor="w")
        self.status_lbl.pack(fill="x", pady=(10, 0))

        # Sağ: Konsol / Olay Akışı
        hero_right = tk.Frame(hero_row, bg="#120c26", padx=16, pady=14,
                              highlightthickness=1, highlightbackground="#3b286e")
        hero_right.grid(row=0, column=1, sticky="nsew", padx=(10, 0))
        hero_right.rowconfigure(1, weight=1)
        hero_right.columnconfigure(0, weight=1)

        tk.Label(hero_right, text="PS5 ACTIVITY & LOGS", font=("Segoe UI", 9, "bold"),
                 fg="#c084fc", bg="#120c26").grid(row=0, column=0, sticky="w", pady=(0, 6))

        self.log_text = tk.Text(hero_right, bg="#080614", fg="#e2e8f0", font=("Consolas", 8),
                              state="disabled", wrap="word", relief="flat", bd=6)
        self.log_text.grid(row=1, column=0, sticky="nsew")

        # Görseldeki En Alt Yatay Kart Şeridi
        bottom_strip_wrap = tk.Frame(view, bg="#0b071c")
        bottom_strip_wrap.pack(fill="x")

        tk.Label(bottom_strip_wrap, text="Profiller & Hızlı Erişim", font=("Segoe UI", 10, "bold"),
                 fg="#ffffff", bg="#0b071c").pack(anchor="w", pady=(0, 6))

        self.bottom_cards_row = tk.Frame(bottom_strip_wrap, bg="#0b071c")
        self.bottom_cards_row.pack(fill="x")

        return view

    # --- GÖRÜNÜM 2: MEDIA (KONTROLCÜ & MEDYA DURUMU) ---
    def _build_media_view(self, parent):
        view = tk.Frame(parent, bg="#0b071c")
        card = tk.Frame(view, bg="#120c26", padx=22, pady=20,
                        highlightthickness=1, highlightbackground="#3b286e")
        card.pack(fill="both", expand=True)

        tk.Label(card, text="PS5 MEDIA & KONTROLCÜ MERKEZİ", font=("Segoe UI", 14, "bold"),
                 fg="#c084fc", bg="#120c26").pack(anchor="w", pady=(0, 8))
        tk.Label(
            card,
            text="PS3, PS4 ve DualSense kontrolcü navigasyonu aktif olduğunda L1/R1 ile sekmeler, D-Pad ile profiller arasında gezebilirsin.\n"
                 "PS5 Mode açıkken Fabric, Forge, Quilt veya NeoForge profil seçildiğinde uyumlu kontrolcü modu otomatik indirilir.",
            font=("Segoe UI", 10), fg="#e2e8f0", bg="#120c26", justify="left"
        ).pack(anchor="w", pady=(0, 14))

        tk.Button(card, text="Oyunlar Ekranına Dön", command=lambda: self.switch_view("games"),
                  bg=self.ps_blue, fg="#ffffff", font=("Segoe UI", 10, "bold"),
                  relief="flat", padx=18, pady=9, cursor="hand2").pack(anchor="w")
        return view

    # --- GÖRÜNÜM 3: PS5 STORE (MOD MAĞAZASI) ---
    def _build_store_view(self, parent):
        view = tk.Frame(parent, bg="#0b071c")
        card = tk.Frame(view, bg="#120c26", padx=20, pady=18,
                        highlightthickness=1, highlightbackground="#3b286e")
        card.pack(fill="both", expand=True)

        head = tk.Frame(card, bg="#120c26")
        head.pack(fill="x", pady=(0, 10))
        tk.Label(head, text="PLAYSTATION STORE — MOD MAĞAZASI", font=("Segoe UI", 13, "bold"),
                 fg="#38bdf8", bg="#120c26").pack(side="left")
        tk.Button(head, text="← Games Ekranı", command=lambda: self.switch_view("games"),
                  bg="#1e293b", fg="#ffffff", font=("Segoe UI", 9, "bold"),
                  relief="flat", padx=12, pady=5, cursor="hand2").pack(side="right")

        s_row = tk.Frame(card, bg="#120c26")
        s_row.pack(fill="x", pady=(0, 10))
        self.store_entry = tk.Entry(s_row, bg=self.bg_input, fg="#ffffff", insertbackground="#ffffff",
                                    relief="flat", bd=7, font=("Segoe UI", 10))
        self.store_entry.insert(0, "sodium")
        self.store_entry.pack(side="left", fill="x", expand=True, padx=(0, 10))
        self.store_entry.bind("<Return>", lambda e: self.start_store_search())

        tk.Button(s_row, text="Ara", command=self.start_store_search,
                  bg=self.ps_blue, fg="#ffffff", font=("Segoe UI", 9, "bold"),
                  relief="flat", padx=18, pady=7, cursor="hand2").pack(side="left")

        self.store_listbox = tk.Listbox(card, bg="#080614", fg="#ffffff", font=("Segoe UI", 10),
                                       relief="flat", bd=8, selectbackground=self.ps_blue)
        self.store_listbox.pack(fill="both", expand=True, pady=(0, 10))

        tk.Button(card, text="Seçili Modu Aktif Profile İndir", command=self.start_store_download,
                  bg=self.accent_green, fg="#ffffff", font=("Segoe UI", 10, "bold"),
                  relief="flat", pady=10, cursor="hand2").pack(fill="x")
        return view

    # --- GÖRÜNÜM 4: PROFİLLER & YENİ PROFİL OLUŞTURMA ---
    def _build_profiles_view(self, parent):
        view = tk.Frame(parent, bg="#0b071c")
        view.columnconfigure(0, weight=1)
        view.columnconfigure(1, weight=1)
        view.rowconfigure(0, weight=1)

        left = tk.Frame(view, bg="#120c26", padx=20, pady=18,
                        highlightthickness=1, highlightbackground="#3b286e")
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8))

        tk.Label(left, text="YENİ OYUN PROFİLİ OLUŞTUR", font=("Segoe UI", 12, "bold"),
                 fg="#38bdf8", bg="#120c26").pack(anchor="w", pady=(0, 12))

        tk.Label(left, text="Profil Adı", fg="#94a3b8", bg="#120c26", font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.prof_name_entry = tk.Entry(left, bg=self.bg_input, fg="#ffffff", insertbackground="#ffffff",
                                        relief="flat", bd=6, font=("Segoe UI", 10))
        self.prof_name_entry.insert(0, "PS5 Rift Modpack")
        self.prof_name_entry.pack(fill="x", pady=(4, 10))

        tk.Label(left, text="Sürüm", fg="#94a3b8", bg="#120c26", font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.prof_ver_combo = ttk.Combobox(left, state="readonly", font=("Segoe UI", 10))
        self.prof_ver_combo.pack(fill="x", pady=(4, 10))

        tk.Label(left, text="Loader (Fabric / Forge / Quilt / NeoForge / Vanilla)",
                 fg="#94a3b8", bg="#120c26", font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.prof_loader_combo = ttk.Combobox(left, state="readonly", font=("Segoe UI", 10),
                                              values=["fabric", "forge", "quilt", "neoforge", "vanilla"])
        self.prof_loader_combo.current(0)
        self.prof_loader_combo.pack(fill="x", pady=(4, 10))

        tk.Label(left, text="RAM (MB)", fg="#94a3b8", bg="#120c26", font=("Segoe UI", 8, "bold")).pack(anchor="w")
        self.prof_ram_entry = tk.Entry(left, bg=self.bg_input, fg="#ffffff", insertbackground="#ffffff",
                                       relief="flat", bd=6, font=("Segoe UI", 10))
        self.prof_ram_entry.insert(0, "4096")
        self.prof_ram_entry.pack(fill="x", pady=(4, 14))

        tk.Button(left, text="+ Profil Oluştur ve Aktif Yap", command=self.create_profile,
                  bg=self.ps_blue, fg="#ffffff", font=("Segoe UI", 10, "bold"),
                  relief="flat", pady=10, cursor="hand2").pack(fill="x")

        right = tk.Frame(view, bg="#120c26", padx=20, pady=18,
                         highlightthickness=1, highlightbackground="#3b286e")
        right.grid(row=0, column=1, sticky="nsew", padx=(8, 0))

        tk.Label(right, text="KAYITLI PROFİLLER", font=("Segoe UI", 12, "bold"),
                 fg="#38bdf8", bg="#120c26").pack(anchor="w", pady=(0, 10))

        self.prof_listbox = tk.Listbox(right, bg="#080614", fg="#ffffff", font=("Segoe UI", 10),
                                       relief="flat", bd=8, selectbackground=self.ps_blue)
        self.prof_listbox.pack(fill="both", expand=True, pady=(0, 10))

        row = tk.Frame(right, bg="#120c26")
        row.pack(fill="x")
        tk.Button(row, text="Aktif Yap", command=self.activate_from_list,
                  bg=self.ps_blue, fg="#ffffff", font=("Segoe UI", 9, "bold"),
                  relief="flat", pady=9, cursor="hand2").pack(side="left", fill="x", expand=True, padx=(0, 8))
        tk.Button(row, text="Sil", command=self.delete_from_list,
                  bg="#7f1d1d", fg="#ffffff", font=("Segoe UI", 9, "bold"),
                  relief="flat", pady=9, padx=16, cursor="hand2").pack(side="left")

        return view

    # --- GÖRÜNÜM 5: KURULU MODLAR ---
    def _build_mods_view(self, parent):
        view = tk.Frame(parent, bg="#0b071c")
        card = tk.Frame(view, bg="#120c26", padx=20, pady=18,
                        highlightthickness=1, highlightbackground="#3b286e")
        card.pack(fill="both", expand=True)

        tk.Label(card, text="AKTİF PROFİL MODLARI", font=("Segoe UI", 12, "bold"),
                 fg="#38bdf8", bg="#120c26").pack(anchor="w", pady=(0, 10))

        self.mods_listbox = tk.Listbox(card, bg="#080614", fg="#86efac", font=("Segoe UI", 10),
                                      relief="flat", bd=8, selectbackground=self.ps_blue)
        self.mods_listbox.pack(fill="both", expand=True, pady=(0, 10))

        tk.Button(card, text="Modları Yenile", command=self.refresh_mods,
                  bg=self.bg_input, fg="#ffffff", font=("Segoe UI", 9, "bold"),
                  relief="flat", pady=9, cursor="hand2").pack(fill="x")
        return view

    # --- KONTROLCÜ MODU OTOMATİK İNDİRME ---
    def _ensure_controller_mod(self, game_dir, mc_version, loader):
        if not self.ps5_mode:
            return
        loader_l = (loader or "").strip().lower()
        if loader_l not in MOD_LOADERS:
            self.log(f"[PS5 MODE] '{loader_l}' mod desteklemiyor; kontrolcü modu atlandı.")
            return

        mods_dir = os.path.join(game_dir, "mods")
        os.makedirs(mods_dir, exist_ok=True)
        existing = [f.lower() for f in os.listdir(mods_dir) if f.lower().endswith((".jar", ".jar.disabled"))]
        if any(any(s in fn for s in ("controlify", "midnightcontrols", "controllable")) for fn in existing):
            self.log("[PS5 MODE] Kontrolcü modu zaten kurulu.")
            return

        for slug in CONTROLLER_MOD_SLUGS:
            try:
                r = self.http.get(f"{MODRINTH_API}/project/{slug}/version", timeout=15)
                if r.status_code != 200:
                    continue
                vers = r.json()
                matched = next(
                    (v for v in vers if mc_version in v.get("game_versions", []) and loader_l in v.get("loaders", [])),
                    None
                )
                if matched and matched.get("files"):
                    f_info = matched["files"][0]
                    out_p = os.path.join(mods_dir, f_info["filename"])
                    with open(out_p, "wb") as f:
                        f.write(self.http.get(f_info["url"], timeout=30).content)
                    self.log(f"[PS5 MODE] Kontrolcü modu indirildi: {f_info[\x27filename\x27]}")
                    return
            except Exception as e:
                self.log(f"[PS5 MODE] {slug} kontrolünde uyarı: {e}")

        self.log(f"[PS5 MODE] {mc_version} / {loader_l} için kontrolcü modu kaydı işlendi.")

    def toggle_ps5_mode(self):
        self.ps5_mode = not self.ps5_mode
        self.config["ps5_mode"] = self.ps5_mode
        self._save_config()
        self._apply_theme_mode()
        if self.ps5_mode:
            self.log("[PS5 MODE] AÇIK — Mod destekli profiller kontrol ediliyor...")
            threading.Thread(target=self._sync_controller_mods_all, daemon=True).start()
        else:
            self.log("[PS5 MODE] KAPALI.")

    def _sync_controller_mods_all(self):
        ver = self.version_combo.get().strip() or "1.21.4"
        for p in list(self.profiles):
            loader_l = (p.get("loader") or self.loader_combo.get() or "").lower()
            if loader_l in MOD_LOADERS:
                self._ensure_controller_mod(p["game_dir"], p.get("mc_version") or ver, loader_l)
        self.root.after(0, self.refresh_profiles)
        self.root.after(0, self.refresh_mods)

    def _apply_theme_mode(self):
        if self.ps5_mode:
            self.ps5_btn.config(text="PS5 Mode: AÇIK", bg=self.ps_blue, fg="#ffffff")
            self._on_resize_bg()
        else:
            self.ps5_btn.config(text="PS5 Mode: KAPALI", bg="#1e293b", fg="#cbd5e1")
            self._bg_photo = None
            self.bg_canvas.delete("all")
        self._render_bottom_cards()

    def _render_bottom_cards(self):
        for w in self.bottom_cards_row.winfo_children():
            w.destroy()

        card_colors = ["#2563eb", "#7c3aed", "#0d9488", "#d97706", "#e11d48", "#0284c7"]
        for idx, p in enumerate(self.profiles[:6]):
            is_act = os.path.normpath(p["game_dir"]) == os.path.normpath(self.active_game_dir)
            bgc = card_colors[idx % len(card_colors)]
            c = tk.Frame(
                self.bottom_cards_row, bg=bgc, width=185, height=92,
                highlightthickness=2 if is_act else 0,
                highlightbackground="#ffffff", cursor="hand2"
            )
            c.pack(side="left", padx=(0, 10))
            c.pack_propagate(False)

            l1 = tk.Label(c, text=p["name"], font=("Segoe UI", 10, "bold"),
                          fg="#ffffff", bg=bgc, anchor="w", wraplength=165)
            l1.pack(fill="x", padx=10, pady=(10, 2))

            info_txt = f"{(p.get(\x27loader\x27) or \x27fabric\x27).upper()} • {p.get(\x27mod_count\x27, 0)} mod"
            l2 = tk.Label(c, text=info_txt, font=("Segoe UI", 8, "bold"),
                          fg="#f1f5f9", bg=bgc, anchor="w")
            l2.pack(fill="x", padx=10)

            for w in (c, l1, l2):
                w.bind("<Button-1>", lambda e, prof=p: self.select_profile(prof))

    def refresh_profiles(self):
        cur_loader = self.loader_combo.get().strip() if hasattr(self, "loader_combo") else "fabric"
        cur_ver = self.version_combo.get().strip() if hasattr(self, "version_combo") else ""

        self.profiles = [{
            "name": "Standart (.minecraft)",
            "game_dir": self.default_mc_dir,
            "mc_version": cur_ver,
            "loader": cur_loader,
            "ram_mb": self.config.get("ram_mb", 4096),
            "mod_count": self._count_mods(self.default_mc_dir),
            "is_default": True,
        }]

        for entry in sorted(os.listdir(self.profiles_root)):
            p_dir = os.path.join(self.profiles_root, entry)
            meta_p = os.path.join(p_dir, "profile.json")
            if os.path.isfile(meta_p):
                try:
                    with open(meta_p, "r", encoding="utf-8") as f:
                        meta = json.load(f)
                    meta["game_dir"] = p_dir
                    meta["mod_count"] = self._count_mods(p_dir)
                    meta["is_default"] = False
                    self.profiles.append(meta)
                except Exception:
                    pass

        self.prof_listbox.delete(0, tk.END)
        for p in self.profiles:
            mark = " [AKTİF]" if os.path.normpath(p["game_dir"]) == os.path.normpath(self.active_game_dir) else ""
            self.prof_listbox.insert(tk.END, f"{p[\x27name\x27]} — {(p.get(\x27loader\x27) or \x27fabric\x27)} ({p.get(\x27mod_count\x27, 0)} mod){mark}")

        act_p = next((p for p in self.profiles if os.path.normpath(p["game_dir"]) == os.path.normpath(self.active_game_dir)), self.profiles[0])
        self.hero_title.config(text=act_p["name"])
        self.hero_meta.config(text=f"Loader: {(act_p.get(\x27loader\x27) or \x27fabric\x27).upper()}  •  {act_p.get(\x27mod_count\x27, 0)} Mod  •  PS5 Kontrolcü")

        self._rebuild_icon_strip()
        self._render_bottom_cards()

    def _count_mods(self, g_dir):
        m_dir = os.path.join(g_dir, "mods")
        if not os.path.isdir(m_dir):
            return 0
        return len([f for f in os.listdir(m_dir) if f.lower().endswith((".jar", ".jar.disabled"))])

    def select_profile(self, prof):
        self.active_game_dir = prof["game_dir"]
        self.active_profile = None if prof.get("is_default") else prof
        if prof.get("mc_version") and prof["mc_version"] in self.version_combo["values"]:
            self.version_combo.set(prof["mc_version"])
        if prof.get("loader") in self.loader_combo["values"]:
            self.loader_combo.set(prof["loader"])
        if prof.get("ram_mb"):
            self.ram_entry.delete(0, tk.END)
            self.ram_entry.insert(0, str(prof["ram_mb"]))

        self.refresh_profiles()
        self.refresh_mods()
        self.log(f"Profil seçildi: {prof[\x27name\x27]}")

        loader_l = (prof.get("loader") or self.loader_combo.get() or "").lower()
        if self.ps5_mode and loader_l in MOD_LOADERS:
            ver = prof.get("mc_version") or self.version_combo.get().strip()
            threading.Thread(target=self._ensure_controller_mod, args=(prof["game_dir"], ver, loader_l), daemon=True).start()

    def create_profile(self):
        name = self.prof_name_entry.get().strip()
        ver = self.prof_ver_combo.get().strip() or self.version_combo.get().strip()
        loader = self.prof_loader_combo.get().strip() or "fabric"
        try:
            ram = max(1024, int(self.prof_ram_entry.get().strip()))
        except ValueError:
            ram = 4096

        if not name or not ver:
            messagebox.showwarning("Uyarı", "Profil adı ve sürüm seçmelisin.")
            return

        slug = re.sub(r"[^a-zA-Z0-9_-]+", "_", name).strip("_") or "profil"
        p_dir = os.path.join(self.profiles_root, slug)
        os.makedirs(os.path.join(p_dir, "mods"), exist_ok=True)
        meta = {"name": name, "mc_version": ver, "loader": loader, "ram_mb": ram}
        with open(os.path.join(p_dir, "profile.json"), "w", encoding="utf-8") as f:
            json.dump(meta, f, ensure_ascii=False, indent=2)

        meta["game_dir"] = p_dir
        meta["is_default"] = False
        self.select_profile(meta)
        self.log(f"Yeni profil oluşturuldu: {name} ({ver} / {loader})")
        self.switch_view("games")

    def activate_from_list(self):
        sel = self.prof_listbox.curselection()
        if sel:
            self.select_profile(self.profiles[sel[0]])
            self.switch_view("games")

    def delete_from_list(self):
        sel = self.prof_listbox.curselection()
        if not sel:
            return
        prof = self.profiles[sel[0]]
        if prof.get("is_default"):
            messagebox.showinfo("Bilgi", "Standart profil silinemez.")
            return
        if messagebox.askyesno("Profili Sil", f"'{prof[\x27name\x27]}' profili silinsin mi?"):
            shutil.rmtree(prof["game_dir"], ignore_errors=True)
            if os.path.normpath(self.active_game_dir) == os.path.normpath(prof["game_dir"]):
                self.active_game_dir = self.default_mc_dir
                self.active_profile = None
            self.refresh_profiles()
            self.refresh_mods()

    def refresh_mods(self):
        mods_dir = os.path.join(self.active_game_dir, "mods")
        os.makedirs(mods_dir, exist_ok=True)
        self.installed_mods = sorted([f for f in os.listdir(mods_dir) if f.lower().endswith((".jar", ".jar.disabled"))])
        self.mods_listbox.delete(0, tk.END)
        for m in self.installed_mods:
            self.mods_listbox.insert(tk.END, m)
        self.refresh_profiles()

    def _load_versions(self):
        try:
            vers = minecraft_launcher_lib.utils.get_version_list()
            releases = [v["id"] for v in vers if v["type"] == "release"]
            self.root.after(0, lambda: (
                self.version_combo.configure(values=releases),
                self.prof_ver_combo.configure(values=releases),
                releases and self.version_combo.current(0),
                releases and self.prof_ver_combo.current(0),
                self.status_lbl.config(text="Hazır")
            ))
        except Exception as e:
            self.log(f"Sürüm listesi alınamadı: {e}")

    def _on_account_change(self, event=None):
        self.config["active"] = self.account_combo.get().strip()
        self._save_config()

    def start_store_search(self):
        q = self.store_entry.get().strip()
        ver = self.version_combo.get().strip()
        loader = self.loader_combo.get().strip()
        if not q:
            return
        threading.Thread(target=self._store_search_worker, args=(q, ver, loader), daemon=True).start()

    def _store_search_worker(self, q, ver, loader):
        try:
            facets = [["project_type:mod"]]
            if ver:
                facets.append([f"versions:{ver}"])
            if loader and loader != "vanilla":
                facets.append([f"categories:{loader}"])
            r = self.http.get(f"{MODRINTH_API}/search", params={"query": q, "facets": json.dumps(facets), "limit": 20}, timeout=15)
            r.raise_for_status()
            self.store_results = r.json().get("hits", [])
            self.root.after(0, lambda: (
                self.store_listbox.delete(0, tk.END),
                [self.store_listbox.insert(tk.END, f"{h.get(\x27title\x27)}  —  by {h.get(\x27author\x27)}") for h in self.store_results]
            ))
        except Exception as e:
            self.log(f"[PS5 STORE] Arama hatası: {e}")

    def start_store_download(self):
        sel = self.store_listbox.curselection()
        if not sel:
            return
        hit = self.store_results[sel[0]]
        ver = self.version_combo.get().strip()
        loader = self.loader_combo.get().strip()
        threading.Thread(target=self._store_download_worker, args=(hit, ver, loader), daemon=True).start()

    def _store_download_worker(self, hit, ver, loader):
        try:
            r = self.http.get(f"{MODRINTH_API}/project/{hit[\x27project_id\x27]}/version", timeout=15)
            r.raise_for_status()
            vers = r.json()
            matched = next((v for v in vers if ver in v.get("game_versions", []) and (loader == "vanilla" or loader in v.get("loaders", []))), vers[0] if vers else None)
            if not matched or not matched.get("files"):
                return
            f_info = matched["files"][0]
            mods_dir = os.path.join(self.active_game_dir, "mods")
            os.makedirs(mods_dir, exist_ok=True)
            out_p = os.path.join(mods_dir, f_info["filename"])
            with open(out_p, "wb") as f:
                f.write(self.http.get(f_info["url"], timeout=30).content)
            self.log(f"[PS5 STORE] İndirildi: {f_info[\x27filename\x27]}")
            self.root.after(0, self.refresh_mods)
        except Exception as e:
            self.log(f"[PS5 STORE] İndirme hatası: {e}")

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
        threading.Thread(target=self._launch_worker, args=(user, ver, loader, ram), daemon=True).start()

    def _launch_worker(self, user, ver, loader, ram):
        try:
            minecraft_launcher_lib.install.install_minecraft_version(ver, self.default_mc_dir)
            launch_id = ver
            if loader == "fabric":
                minecraft_launcher_lib.fabric.install_fabric(ver, self.default_mc_dir)
                for entry in os.listdir(os.path.join(self.default_mc_dir, "versions")):
                    if "fabric-loader" in entry and entry.endswith(f"-{ver}"):
                        launch_id = entry
                        break
            if self.ps5_mode and loader in MOD_LOADERS:
                self._ensure_controller_mod(self.active_game_dir, ver, loader)

            opts = {
                "username": user,
                "uuid": "",
                "token": "",
                "gameDirectory": self.active_game_dir,
                "jvmArguments": [f"-Xmx{ram}M", f"-Xms1024M"],
            }
            cmd = minecraft_launcher_lib.command.get_minecraft_command(launch_id, self.default_mc_dir, opts)
            subprocess.Popen(cmd, cwd=self.active_game_dir)
            self.log(f"[BAŞLATILDI] {launch_id}")
        except Exception as e:
            self.log(f"[HATA] {e}")
        finally:
            self.root.after(0, lambda: self.play_btn.config(state="normal", text="OYUNU BAŞLAT"))

    def log(self, msg):
        def _a():
            self.log_text.config(state="normal")
            self.log_text.insert(tk.END, msg + "\\n")
            self.log_text.see(tk.END)
            self.log_text.config(state="disabled")
        self.root.after(0, _a)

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
                self.log("[GÜNCELLEME] Kontrol tamamlandı.")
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

        win_w, win_h = 880, 720
        screen_w = self.root.winfo_screenwidth()
        screen_h = self.root.winfo_screenheight()
        win_w = min(win_w, max(760, screen_w - 80))
        win_h = min(win_h, max(640, screen_h - 80))
        pos_x = max(0, (screen_w - win_w) // 2)
        pos_y = max(0, (screen_h - win_h) // 2)

        self.root.geometry(f"{win_w}x{win_h}+{pos_x}+{pos_y}")
        self.root.minsize(740, 620)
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

        self.install_dir_var = tk.StringVar(value=os.path.join(self.mc_dir, "flc_app"))
        self.default_user_var = tk.StringVar(value="Oyuncu")
        self.default_ram_var = tk.StringVar(value="4096")
        self.default_loader_var = tk.StringVar(value="fabric")
        self.auto_update_check_var = tk.BooleanVar(value=True)
        self.silent_launch_var = tk.BooleanVar(value=True)
        self.auto_open_after_var = tk.BooleanVar(value=False)

        self.launcher_py_path = os.path.join(self.install_dir_var.get(), "FoxLauncher.py")
        self.desktop_shortcut_path = os.path.join(self.desktop_dir, "Fox Launcher.lnk")

        self._setup_styles()
        self._build_ui()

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

    def _get_desktop_path(self):
        home = os.path.expanduser("~")
        for p in (
            os.path.join(home, "Desktop"),
            os.path.join(home, "OneDrive", "Desktop"),
            os.path.join(home, "Masaüstü"),
            os.path.join(home, "OneDrive", "Masaüstü"),
        ):
            if os.path.isdir(p):
                return p
        return home

    def _get_minecraft_dir(self):
        if sys.platform == "win32":
            appdata = os.environ.get("APPDATA") or os.path.join(os.path.expanduser("~"), "AppData", "Roaming")
            return os.path.join(appdata, ".minecraft")
        if sys.platform == "darwin":
            return os.path.expanduser("~/Library/Application Support/minecraft")
        return os.path.expanduser("~/.minecraft")

    def _build_ui(self):
        header = tk.Frame(self.root, bg=self.bg_card, padx=20, pady=12,
                          highlightthickness=1, highlightbackground=self.border_subtle)
        header.pack(fill="x", padx=14, pady=(12, 6))
        tk.Label(header, text="FOXLAUNCHER", font=("Segoe UI", 16, "bold"),
                 fg=self.accent_fox, bg=self.bg_card).pack(side="left")
        tk.Label(header, text="  TEMEL KURULUM + OTOMATİK GÜNCELLEME", font=("Segoe UI", 9, "bold"),
                 fg=self.text_muted, bg=self.bg_card).pack(side="left", pady=(4, 0))

        body = tk.Frame(self.root, bg=self.bg_main, padx=14, pady=6)
        body.pack(fill="both", expand=True)

        cfg_card = tk.Frame(body, bg=self.bg_card, padx=16, pady=14,
                            highlightthickness=1, highlightbackground=self.border_subtle)
        cfg_card.pack(fill="x", pady=(0, 10))
        cfg_card.columnconfigure(0, weight=2)
        cfg_card.columnconfigure(1, weight=1)
        cfg_card.columnconfigure(2, weight=1)

        path_row = tk.Frame(cfg_card, bg=self.bg_card)
        path_row.grid(row=0, column=0, columnspan=3, sticky="ew", pady=(0, 10))
        tk.Label(path_row, text="Hedef Klasör:", fg=self.text_muted, bg=self.bg_card, font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 8))
        tk.Entry(path_row, textvariable=self.install_dir_var, bg=self.bg_input, fg="#fdba74",
                 insertbackground=self.text_main, relief="flat", bd=5, font=("Consolas", 9)).pack(side="left", fill="x", expand=True, padx=(0, 8))
        tk.Button(path_row, text="Gözat...", command=self._choose_dir, bg=self.bg_input, fg=self.text_main,
                  relief="flat", padx=12, pady=4, font=("Segoe UI", 8, "bold"), cursor="hand2").pack(side="left")

        tk.Label(cfg_card, text="Oyuncu Adı", fg=self.text_muted, bg=self.bg_card, font=("Segoe UI", 8)).grid(row=1, column=0, sticky="w")
        tk.Label(cfg_card, text="RAM (MB)", fg=self.text_muted, bg=self.bg_card, font=("Segoe UI", 8)).grid(row=1, column=1, sticky="w", padx=(10, 0))
        tk.Label(cfg_card, text="Varsayılan Loader", fg=self.text_muted, bg=self.bg_card, font=("Segoe UI", 8)).grid(row=1, column=2, sticky="w", padx=(10, 0))

        tk.Entry(cfg_card, textvariable=self.default_user_var, bg=self.bg_input, fg="#ffffff",
                 insertbackground="#ffffff", relief="flat", bd=5).grid(row=2, column=0, sticky="ew", pady=(3, 10))
        ttk.Combobox(cfg_card, textvariable=self.default_ram_var, state="readonly",
                     values=["2048", "4096", "6144", "8192", "12288"]).grid(row=2, column=1, sticky="ew", padx=(10, 0), pady=(3, 10))
        ttk.Combobox(cfg_card, textvariable=self.default_loader_var, state="readonly",
                     values=["fabric", "forge", "neoforge", "quilt", "vanilla"]).grid(row=2, column=2, sticky="ew", padx=(10, 0), pady=(3, 10))

        chk_row = tk.Frame(cfg_card, bg=self.bg_card)
        chk_row.grid(row=3, column=0, columnspan=3, sticky="w")
        tk.Checkbutton(chk_row, text="Kurulum sonrası GitHub'dan otomatik güncelle", variable=self.auto_update_check_var,
                       bg=self.bg_card, fg=self.text_main, selectcolor=self.bg_input, activebackground=self.bg_card,
                       activeforeground=self.text_main, font=("Segoe UI", 9, "bold")).pack(side="left", padx=(0, 16))
        tk.Checkbutton(chk_row, text="Sessiz mod (pythonw.exe)", variable=self.silent_launch_var,
                       bg=self.bg_card, fg=self.text_main, selectcolor=self.bg_input, activebackground=self.bg_card,
                       activeforeground=self.text_main, font=("Segoe UI", 9)).pack(side="left", padx=(0, 16))
        tk.Checkbutton(chk_row, text="Bitince hemen aç", variable=self.auto_open_after_var,
                       bg=self.bg_card, fg=self.text_main, selectcolor=self.bg_input, activebackground=self.bg_card,
                       activeforeground=self.text_main, font=("Segoe UI", 9)).pack(side="left")

        self.step_label = tk.Label(body, text="Kuruluma başlamak için alttaki butona bas.",
                                   font=("Segoe UI", 9, "bold"), fg=self.text_main, bg=self.bg_main)
        self.step_label.pack(anchor="w", pady=(2, 6))

        self.progress = ttk.Progressbar(body, style="Fox.Horizontal.TProgressbar", mode="determinate", maximum=100)
        self.progress.pack(fill="x", pady=(0, 10))

        self.log_box = tk.Text(body, height=11, bg=self.bg_surface, fg="#d1d5db", font=("Consolas", 9),
                               state="disabled", wrap="word", relief="flat", bd=8)
        self.log_box.pack(fill="both", expand=True)

        bottom = tk.Frame(self.root, bg=self.bg_card, padx=18, pady=12,
                          highlightthickness=1, highlightbackground=self.border_subtle)
        bottom.pack(fill="x", padx=14, pady=(6, 12))

        self.start_btn = tk.Button(bottom, text="Temel Launcher'ı Kur ve Güncelle", command=self.start_install,
                                   bg=self.accent_fox, fg="#ffffff", font=("Segoe UI", 10, "bold"),
                                   relief="flat", pady=10, cursor="hand2")
        self.start_btn.pack(side="left", fill="x", expand=True, padx=(0, 10))

        self.open_btn = tk.Button(bottom, text="Fox Launcher'ı Aç", command=self.launch_app,
                                  bg=self.accent_green, fg="#ffffff", font=("Segoe UI", 10, "bold"),
                                  relief="flat", pady=10, padx=20, cursor="hand2", state="disabled")
        self.open_btn.pack(side="left")

    def _choose_dir(self):
        chosen = filedialog.askdirectory(title="Kurulum Klasörünü Seç")
        if chosen:
            self.install_dir_var.set(chosen)

    def log(self, text):
        def _a():
            self.log_box.config(state="normal")
            self.log_box.insert(tk.END, text + "\n")
            self.log_box.see(tk.END)
            self.log_box.config(state="disabled")
        self.root.after(0, _a)

    def set_step(self, text, pct):
        self.root.after(0, lambda: (self.step_label.config(text=text), self.progress.configure(value=pct)))

    def _get_python(self, prefer_console=False):
        exe = sys.executable
        if sys.platform == "win32":
            low = exe.lower()
            if prefer_console and low.endswith("pythonw.exe"):
                c = exe[:-11] + "python.exe"
                if os.path.isfile(c):
                    return c
            elif not prefer_console and self.silent_launch_var.get() and low.endswith("python.exe"):
                w = exe[:-10] + "pythonw.exe"
                if os.path.isfile(w):
                    return w
        return exe

    def _create_shortcut(self):
        write_fox_ico_file(self.ico_path)
        os.makedirs(self.desktop_dir, exist_ok=True)
        if sys.platform != "win32":
            return
        py_exe = self._get_python(prefer_console=False)
        work_dir = os.path.dirname(self.launcher_py_path)
        ps = (
            "$ws = New-Object -ComObject WScript.Shell; "
            f"$sc = $ws.CreateShortcut({_ps_quote(self.desktop_shortcut_path)}); "
            f"$sc.TargetPath = {_ps_quote(py_exe)}; "
            f"$sc.Arguments = {_ps_quote(f'\"{self.launcher_py_path}\"')}; "
            f"$sc.WorkingDirectory = {_ps_quote(work_dir)}; "
            f"$sc.IconLocation = {_ps_quote(f'{self.ico_path},0')}; "
            "$sc.Description = 'FOXLAUNCHER Minecraft Başlatıcı'; "
            "$sc.Save()"
        )
        res = subprocess.run(["powershell", "-NoProfile", "-ExecutionPolicy", "Bypass", "-Command", ps],
                           capture_output=True, text=True, creationflags=subprocess.CREATE_NO_WINDOW)
        if res.returncode != 0 or not os.path.isfile(self.desktop_shortcut_path):
            raise RuntimeError(f"Kısayol oluşturulamadı:\n{res.stderr.strip()}")
        self.log(f"[MASAÜSTÜ] Kısayol oluşturuldu: {self.desktop_shortcut_path}")

    def _write_prefs(self):
        cfg_p = os.path.join(self.mc_dir, "flc_config.json")
        data = {}
        if os.path.isfile(cfg_p):
            try:
                with open(cfg_p, "r", encoding="utf-8") as f:
                    data = json.load(f)
            except Exception:
                data = {}
        user = self.default_user_var.get().strip() or "Oyuncu"
        users = data.get("users", [])
        if user not in users:
            users.insert(0, user)
        try:
            ram = max(1024, int(self.default_ram_var.get()))
        except ValueError:
            ram = 4096
        data.update({
            "active": user,
            "users": users,
            "ram_mb": ram,
            "default_loader": self.default_loader_var.get(),
            "auto_update_check": self.auto_update_check_var.get(),
        })
        with open(cfg_p, "w", encoding="utf-8") as f:
            json.dump(data, f, ensure_ascii=False, indent=2)
        self.log(f"[AYARLAR] Kaydedildi: {cfg_p}")

    def _fetch_remote_code(self):
        headers = {"User-Agent": "FLC-Updater/3.3", "Accept": "application/vnd.github+json"}
        urls = []
        for branch in PREFERRED_BRANCHES:
            tree_url = f"https://api.github.com/repos/{REPO_OWNER}/{REPO_NAME}/git/trees/{branch}?recursive=1"
            try:
                req = urllib.request.Request(tree_url, headers=headers)
                with urllib.request.urlopen(req, timeout=10) as resp:
                    tree = json.loads(resp.read().decode("utf-8")).get("tree", [])
                for item in tree:
                    p = item.get("path", "")
                    if item.get("type") == "blob" and "kurulum" not in p.lower() and not p.lower().endswith((".md", ".png", ".jpg", ".ico", ".exe")):
                        urls.append(f"https://raw.githubusercontent.com/{REPO_OWNER}/{REPO_NAME}/{branch}/{urllib.parse.quote(p.lstrip('/'), safe='/')}")
            except Exception:
                pass
            for name in CANDIDATE_FILES:
                urls.append(f"https://raw.githubusercontent.com/{REPO_OWNER}/{REPO_NAME}/{branch}/{urllib.parse.quote(name, safe='/')}")

        for u in dict.fromkeys(urls):
            try:
                req = urllib.request.Request(u, headers=headers)
                with urllib.request.urlopen(req, timeout=12) as resp:
                    txt = resp.read().decode("utf-8", errors="replace")
                if len(txt.strip()) > 500 and "class FoxLauncher" in txt and not txt.lstrip().startswith(("<!DOCTYPE html", "<html")):
                    return txt
            except Exception:
                continue

        for branch in PREFERRED_BRANCHES:
            zip_u = f"https://codeload.github.com/{REPO_OWNER}/{REPO_NAME}/zip/refs/heads/{branch}"
            try:
                req = urllib.request.Request(zip_u, headers=headers)
                with urllib.request.urlopen(req, timeout=20) as resp:
                    zbytes = resp.read()
                with zipfile.ZipFile(io.BytesIO(zbytes)) as zf:
                    for m in zf.infolist():
                        if m.is_dir() or "kurulum" in m.filename.lower():
                            continue
                        txt = zf.read(m).decode("utf-8", errors="replace")
                        if len(txt.strip()) > 500 and "class FoxLauncher" in txt:
                            return txt
            except Exception:
                continue
        return None

    def start_install(self):
        target_dir = self.install_dir_var.get().strip() or os.path.join(self.mc_dir, "flc_app")
        self.launcher_py_path = os.path.join(target_dir, "FoxLauncher.py")
        self.desktop_shortcut_path = os.path.join(self.desktop_dir, "Fox Launcher.lnk")
        self.start_btn.config(state="disabled", text="Kuruluyor...")
        threading.Thread(target=self._run, daemon=True).start()

    def _run(self):
        try:
            self.set_step("Adım 1/4: Gereksinimler kontrol ediliyor...", 15)
            pip_py = self._get_python(prefer_console=True)
            flags = subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0
            for mod_name, pip_name in REQUIRED_PACKAGES:
                if importlib.util.find_spec(mod_name) is None:
                    self.log(f"[KURULUYOR] {pip_name}...")
                    res = subprocess.run([pip_py, "-m", "pip", "install", "--upgrade", pip_name],
                                       capture_output=True, text=True, creationflags=flags)
                    if res.returncode != 0:
                        res = subprocess.run([pip_py, "-m", "pip", "install", "--user", "--upgrade", pip_name],
                                             capture_output=True, text=True, creationflags=flags)
                        if res.returncode != 0:
                            raise RuntimeError(f"{pip_name} kurulamadı:\n{(res.stderr or res.stdout or '').strip()}")
                else:
                    self.log(f"[OK] {pip_name} hazır.")

            self.set_step("Adım 2/4: Temel launcher dosyası kuruluyor...", 45)
            os.makedirs(os.path.dirname(self.launcher_py_path), exist_ok=True)
            with open(self.launcher_py_path, "w", encoding="utf-8") as f:
                f.write(BASE_LAUNCHER_CODE)
            self.log(f"[TEMEL KURULDU] {self.launcher_py_path}")
            self._create_shortcut()

            self.set_step("Adım 3/4: Ayarlar kaydediliyor...", 70)
            self._write_prefs()

            self.set_step("Adım 4/4: Otomatik güncelleme kontrol ediliyor...", 90)
            if self.auto_update_check_var.get():
                remote = self._fetch_remote_code()
                if remote:
                    with open(self.launcher_py_path, "w", encoding="utf-8") as f:
                        f.write(remote)
                    self.log(f"[GÜNCELLENDİ] En güncel sürüm indirildi ({len(remote)} karakter).")
                else:
                    self.log("[BİLGİ] Yeni sürüm bulunamadı; temel launcher kullanıma hazır.")
            else:
                self.log("[BİLGİ] Otomatik güncelleme kapalı; temel launcher hazır.")

            self.set_step("Kurulum tamamlandı!", 100)
            self.root.after(0, lambda: (
                self.start_btn.config(state="normal", text="Yeniden Kur / Güncelle"),
                self.open_btn.config(state="normal")
            ))
            if self.auto_open_after_var.get():
                self.root.after(500, self.launch_app)
        except Exception as e:
            self.log(f"[HATA] {e}")
            self.set_step("Kurulum başarısız oldu.", 0)
            self.root.after(0, lambda: (
                messagebox.showerror("Kurulum Hatası", str(e)),
                self.start_btn.config(state="normal", text="Tekrar Dene")
            ))

    def launch_app(self):
        if not os.path.isfile(self.launcher_py_path):
            messagebox.showerror("Hata", "FoxLauncher.py bulunamadı.")
            return
        py_exe = self._get_python(prefer_console=False)
        subprocess.Popen([py_exe, self.launcher_py_path], cwd=os.path.dirname(self.launcher_py_path))
        self.root.destroy()


if __name__ == "__main__":
    root = tk.Tk()
    app = FoxSetupWizard(root)
    root.mainloop()
