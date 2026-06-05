"""
GIVE ME — YouTube Downloader v1.0
Python GUI Application for Windows 11
Requirements: pip install yt-dlp pystray Pillow
For .exe: pip install pyinstaller && pyinstaller --onefile --windowed --icon=give_me.ico --name "GIVE_ME" GIVE_ME.py
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox
import threading
import subprocess
import os
import sys
import json
import re
import queue
import datetime
import webbrowser
import zipfile
import urllib.request
from pathlib import Path


# ─────────────────────────────────────────────
#  AUTO-SETUP  (yt-dlp + ffmpeg ავტო-ჩამოტვირთვა)
# ─────────────────────────────────────────────
YTDLP_URL  = "https://github.com/yt-dlp/yt-dlp/releases/latest/download/yt-dlp.exe"
FFMPEG_URL = "https://github.com/yt-dlp/FFmpeg-Builds/releases/download/latest/ffmpeg-master-latest-win64-gpl.zip"

def _get_base_dir() -> Path:
    """yt-dlp და ffmpeg ინახება exe-ის გვერდით (ან script-ის გვერდით)."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent
    return Path(__file__).parent

def _needs_download(name: str) -> bool:
    return not (_get_base_dir() / f"{name}.exe").exists()

def _download_ytdlp(progress_cb) -> None:
    dest = _get_base_dir() / "yt-dlp.exe"
    progress_cb("yt-dlp.exe ჩამოტვირთვა…")
    urllib.request.urlretrieve(YTDLP_URL, dest)
    progress_cb("yt-dlp.exe ✔")

def _download_ffmpeg(progress_cb) -> None:
    base = _get_base_dir()
    zip_path = base / "ffmpeg_tmp.zip"
    progress_cb("ffmpeg ჩამოტვირთვა… (შეიძლება გაგრძელდეს)")
    urllib.request.urlretrieve(FFMPEG_URL, zip_path)
    progress_cb("ffmpeg.exe გახსნა…")
    with zipfile.ZipFile(zip_path, "r") as zf:
        for member in zf.namelist():
            if member.endswith("bin/ffmpeg.exe"):
                data = zf.read(member)
                (base / "ffmpeg.exe").write_bytes(data)
                break
    zip_path.unlink(missing_ok=True)
    progress_cb("ffmpeg.exe ✔")

def _get_icon_path(name: str) -> Path:
    """ლოგოს ფაილის გზა — exe-ის ან script-ის გვერდით."""
    if getattr(sys, "frozen", False):
        return Path(sys.executable).parent / name
    return Path(__file__).parent / name

def run_auto_setup() -> None:
    """
    თუ yt-dlp.exe ან ffmpeg.exe არ არის — აჩვენებს პატარა ფანჯარას
    და ფონში ჩამოტვირთავს. ბლოკავს სანამ არ დამთავრდება.
    """
    need_yt    = _needs_download("yt-dlp")
    need_ff    = _needs_download("ffmpeg")
    if not need_yt and not need_ff:
        return

    # ── splash window ──
    splash = tk.Tk()
    splash.title("GIVE ME — პირველი გაშვება")
    splash.geometry("420x180")
    splash.resizable(False, False)
    splash.configure(bg="#0d1117")
    splash.eval("tk::PlaceWindow . center")

    # ✅ Splash ხატულა
    ico_path = _get_icon_path("give_me.ico")
    if ico_path.exists():
        try:
            splash.iconbitmap(str(ico_path))
        except Exception:
            pass

    tk.Label(splash,
             text="GIVE ME",
             font=("Segoe UI", 18, "bold"),
             bg="#0d1117", fg="#1a78c2").pack(pady=(20, 4))

    status_var = tk.StringVar(value="მომზადება…")
    tk.Label(splash, textvariable=status_var,
             font=("Segoe UI", 10),
             bg="#0d1117", fg="#e6edf3").pack()

    bar = ttk.Progressbar(splash, mode="indeterminate", length=340)
    bar.pack(pady=14)
    bar.start(12)

    done_event = threading.Event()

    def worker():
        try:
            if need_yt:
                _download_ytdlp(lambda m: status_var.set(m))
            if need_ff:
                _download_ffmpeg(lambda m: status_var.set(m))
            status_var.set("მზადაა! გაშვება…")
        except Exception as e:
            status_var.set(f"შეცდომა: {e}")
        finally:
            done_event.set()
            splash.after(800, splash.destroy)

    threading.Thread(target=worker, daemon=True).start()
    splash.mainloop()


# ─────────────────────────────────────────────
#  CONSTANTS & CONFIG
# ─────────────────────────────────────────────
APP_NAME    = "GIVE ME"
APP_VERSION = "1.0"
CONFIG_FILE = Path.home() / "AppData" / "Local" / "GIVE_ME" / "config.json"
LOG_DIR     = Path.home() / "AppData" / "Local" / "GIVE_ME" / "logs"

DEFAULT_CONFIG = {
    "download_path": str(Path.home() / "Desktop" / "GIVE_ME" / "downloads"),
    "ytdlp_path":    "",
    "ffmpeg_path":   "",
    "theme":         "dark",
    "auto_number":   True,
    "last_format":   "2",
}

FORMATS = {
    "1": {"label": "WAV — CD Quality (44100 Hz / 16-bit)", "icon": "🎵",
          "args": ["-x", "--audio-format", "wav", "--audio-quality", "0",
                   "--postprocessor-args", "ffmpeg:-ar 44100 -ac 2 -sample_fmt s16"]},
    "2": {"label": "MP3 — 320 kbps",                       "icon": "🎧",
          "args": ["-x", "--audio-format", "mp3", "--audio-quality", "0",
                   "--postprocessor-args", "ffmpeg:-b:a 320k"]},
    "3": {"label": "FLAC — Lossless Audio",                "icon": "💎",
          "args": ["-x", "--audio-format", "flac", "--audio-quality", "0"]},
    "4": {"label": "MP4 — Best Quality",                   "icon": "🎬",
          "args": ["-f", "bv*+ba/b", "--merge-output-format", "mp4"]},
    "5": {"label": "MP4 — 1080p Max",                      "icon": "📺",
          "args": ["-f", "bv*[height<=1080]+ba/b[height<=1080]", "--merge-output-format", "mp4"]},
}

DARK_THEME = {
    "bg":          "#0d1117",
    "panel":       "#161b22",
    "card":        "#1c2333",
    "border":      "#2d3a50",
    "accent":      "#e63946",
    "accent2":     "#1a78c2",
    "text":        "#e6edf3",
    "text_dim":    "#7d8590",
    "success":     "#2dc653",
    "warning":     "#ffb700",
    "error":       "#e63946",
    "progress_bg": "#2d3a50",
    "progress_fg": "#1a78c2",
    "entry_bg":    "#0d1117",
    "entry_fg":    "#e6edf3",
    "btn_bg":      "#e63946",
    "btn_fg":      "#ffffff",
    "btn_hover":   "#c1121f",
}

LIGHT_THEME = {
    "bg":          "#f0f4f8",
    "panel":       "#ffffff",
    "card":        "#e8eef5",
    "border":      "#c5d5e8",
    "accent":      "#e63946",
    "accent2":     "#1a78c2",
    "text":        "#0d1b2a",
    "text_dim":    "#5a7a9a",
    "success":     "#2dc653",
    "warning":     "#ffb700",
    "error":       "#e63946",
    "progress_bg": "#c5d5e8",
    "progress_fg": "#1a78c2",
    "entry_bg":    "#ffffff",
    "entry_fg":    "#0d1b2a",
    "btn_bg":      "#e63946",
    "btn_fg":      "#ffffff",
    "btn_hover":   "#c1121f",
}


# ─────────────────────────────────────────────
#  HELPERS
# ─────────────────────────────────────────────
def find_exe(name: str) -> str:
    base = Path(sys.executable).parent if getattr(sys, "frozen", False) else Path(__file__).parent
    candidate = base / f"{name}.exe"
    if candidate.exists():
        return str(candidate)
    for p in os.environ.get("PATH", "").split(os.pathsep):
        c = Path(p) / f"{name}.exe"
        if c.exists():
            return str(c)
    return name


def load_config() -> dict:
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    if CONFIG_FILE.exists():
        try:
            with open(CONFIG_FILE, encoding="utf-8") as f:
                cfg = json.load(f)
            for k, v in DEFAULT_CONFIG.items():
                cfg.setdefault(k, v)
            return cfg
        except Exception:
            pass
    return dict(DEFAULT_CONFIG)


def save_config(cfg: dict) -> None:
    CONFIG_FILE.parent.mkdir(parents=True, exist_ok=True)
    with open(CONFIG_FILE, "w", encoding="utf-8") as f:
        json.dump(cfg, f, indent=2)


def count_files(folder: str) -> int:
    try:
        return sum(1 for f in Path(folder).iterdir() if f.is_file())
    except Exception:
        return 0


# ─────────────────────────────────────────────
#  SYSTEM TRAY  (optional)
# ─────────────────────────────────────────────
def try_tray(app_ref: "GiveMeApp"):
    try:
        import pystray
        from PIL import Image

        # ✅ give_me_logo.png გამოყენება tray-ში
        png_path = _get_icon_path("give_me_logo.png")
        if png_path.exists():
            img = Image.open(str(png_path)).resize((64, 64))
        else:
            # fallback — თუ png არ არის, ხელით ვხატავთ
            from PIL import ImageDraw
            img = Image.new("RGB", (64, 64), "#1a78c2")
            d = ImageDraw.Draw(img)
            d.text((8, 18), "GM", fill="white")

        menu = pystray.Menu(
            pystray.MenuItem("Show",  lambda: app_ref.after(0, app_ref.deiconify)),
            pystray.MenuItem("Quit",  lambda: app_ref.after(0, app_ref.on_quit)),
        )
        icon = pystray.Icon("GIVE_ME", img, "GIVE ME Downloader", menu)
        threading.Thread(target=icon.run, daemon=True).start()
        return icon
    except ImportError:
        return None


# ─────────────────────────────────────────────
#  HISTORY STORE
# ─────────────────────────────────────────────
class HistoryStore:
    def __init__(self) -> None:
        self.path = LOG_DIR / "history.json"
        LOG_DIR.mkdir(parents=True, exist_ok=True)
        self._data: list[dict] = []
        self._load()

    def _load(self) -> None:
        if self.path.exists():
            try:
                with open(self.path, encoding="utf-8") as f:
                    self._data = json.load(f)
            except Exception:
                self._data = []

    def _save(self) -> None:
        with open(self.path, "w", encoding="utf-8") as f:
            json.dump(self._data, f, indent=2, ensure_ascii=False)

    def add(self, url: str, title: str, fmt: str, status: str) -> None:
        self._data.insert(0, {
            "date":   datetime.datetime.now().strftime("%Y-%m-%d %H:%M"),
            "url":    url,
            "title":  title,
            "format": fmt,
            "status": status,
        })
        self._data = self._data[:200]
        self._save()

    def all(self) -> list[dict]:
        return self._data

    def clear(self) -> None:
        self._data = []
        self._save()


# ─────────────────────────────────────────────
#  MAIN APPLICATION
# ─────────────────────────────────────────────
class GiveMeApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.cfg      = load_config()
        self.history  = HistoryStore()
        self.T        = DARK_THEME if self.cfg["theme"] == "dark" else LIGHT_THEME
        self.q: queue.Queue = queue.Queue()
        self._dl_proc: subprocess.Popen | None = None
        self._dl_thread: threading.Thread | None = None

        self._build_window()
        self._build_ui()
        self._apply_theme()
        self._poll_queue()
        self._tray = try_tray(self)
        self.protocol("WM_DELETE_WINDOW", self.on_quit)

    # ── Window ────────────────────────────────
    def _build_window(self) -> None:
        self.title(f"{APP_NAME}  v{APP_VERSION}")
        self.geometry("800x700")
        self.minsize(680, 560)

        # ✅ მთავარი ფანჯრის ხატულა (title bar + taskbar)
        ico_path = _get_icon_path("give_me.ico")
        if ico_path.exists():
            try:
                self.iconbitmap(str(ico_path))
            except Exception:
                pass

        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"800x700+{(sw-800)//2}+{(sh-700)//2}")

    # ── Theme ─────────────────────────────────
    def _apply_theme(self) -> None:
        T = self.T
        self.configure(bg=T["bg"])
        s = ttk.Style(self)
        s.theme_use("clam")

        s.configure("TFrame",        background=T["bg"])
        s.configure("Card.TFrame",   background=T["card"])
        s.configure("Panel.TFrame",  background=T["panel"])

        s.configure("TLabel",
                    background=T["bg"], foreground=T["text"],
                    font=("Segoe UI", 10))
        s.configure("Dim.TLabel",
                    background=T["bg"], foreground=T["text_dim"],
                    font=("Segoe UI", 9))
        s.configure("Title.TLabel",
                    background=T["bg"], foreground=T["accent"],
                    font=("Segoe UI", 20, "bold"))
        s.configure("Sub.TLabel",
                    background=T["bg"], foreground=T["text_dim"],
                    font=("Segoe UI", 9))
        s.configure("Card.TLabel",
                    background=T["card"], foreground=T["text"],
                    font=("Segoe UI", 10))
        s.configure("CardDim.TLabel",
                    background=T["card"], foreground=T["text_dim"],
                    font=("Segoe UI", 9))

        s.configure("Accent.TButton",
                    background=T["btn_bg"], foreground=T["btn_fg"],
                    font=("Segoe UI", 10, "bold"),
                    borderwidth=0, relief="flat", padding=(14, 8))
        s.map("Accent.TButton",
              background=[("active", T["btn_hover"]), ("disabled", T["border"])])

        s.configure("Blue.TButton",
                    background=T["accent2"], foreground="#ffffff",
                    font=("Segoe UI", 10, "bold"),
                    borderwidth=0, relief="flat", padding=(14, 8))
        s.map("Blue.TButton",
              background=[("active", "#155fa0"), ("disabled", T["border"])])

        s.configure("Ghost.TButton",
                    background=T["panel"], foreground=T["text"],
                    font=("Segoe UI", 9),
                    borderwidth=1, relief="flat", padding=(8, 5))
        s.map("Ghost.TButton",
              background=[("active", T["card"])])

        s.configure("TEntry",
                    fieldbackground=T["entry_bg"],
                    foreground=T["entry_fg"],
                    bordercolor=T["border"],
                    insertcolor=T["text"],
                    font=("Segoe UI", 10))

        s.configure("TRadiobutton",
                    background=T["card"], foreground=T["text"],
                    font=("Segoe UI", 10),
                    indicatorcolor=T["accent"])
        s.map("TRadiobutton",
              background=[("active", T["card"])],
              indicatorcolor=[("selected", T["accent"])])

        s.configure("TNotebook",       background=T["bg"], borderwidth=0)
        s.configure("TNotebook.Tab",
                    background=T["panel"], foreground=T["text_dim"],
                    font=("Segoe UI", 10), padding=(14, 6))
        s.map("TNotebook.Tab",
              background=[("selected", T["bg"])],
              foreground=[("selected", T["accent"])])

        s.configure("Horizontal.TProgressbar",
                    background=T["progress_fg"],
                    troughcolor=T["progress_bg"],
                    borderwidth=0, thickness=6)

        s.configure("Treeview",
                    background=T["card"], foreground=T["text"],
                    fieldbackground=T["card"],
                    rowheight=28, font=("Segoe UI", 9))
        s.configure("Treeview.Heading",
                    background=T["panel"], foreground=T["text_dim"],
                    font=("Segoe UI", 9, "bold"), relief="flat")
        s.map("Treeview",
              background=[("selected", T["accent"])],
              foreground=[("selected", "#ffffff")])

        s.configure("TScrollbar",
                    background=T["panel"], troughcolor=T["bg"],
                    borderwidth=0, arrowsize=12)
        s.configure("TCheckbutton",
                    background=T["bg"], foreground=T["text"],
                    font=("Segoe UI", 9))

    # ── UI ────────────────────────────────────
    def _build_ui(self) -> None:
        T = self.T

        # top bar
        top = ttk.Frame(self)
        top.pack(fill="x", padx=20, pady=(18, 0))

        # GIVE (blue) + ME (red) — ლოგოს სტილი
        title_fr = ttk.Frame(top)
        title_fr.pack(side="left")
        tk.Label(title_fr, text="GIVE",
                 font=("Segoe UI", 20, "bold"),
                 bg=self.T["bg"], fg=self.T["accent2"]).pack(side="left")
        tk.Label(title_fr, text=" ME",
                 font=("Segoe UI", 20, "bold"),
                 bg=self.T["bg"], fg=self.T["accent"]).pack(side="left")
        ttk.Label(top, text=f"  Downloader  v{APP_VERSION}",
                  style="Sub.TLabel").pack(side="left", pady=(8, 0))

        self._theme_btn = ttk.Button(
            top,
            text="☀" if self.cfg["theme"] == "dark" else "🌙",
            style="Ghost.TButton",
            command=self._toggle_theme,
            width=3,
        )
        self._theme_btn.pack(side="right")
        ttk.Button(top, text="⚙  Settings", style="Ghost.TButton",
                   command=self._open_settings).pack(side="right", padx=4)

        tk.Frame(self, height=1, bg=T["border"]).pack(fill="x", padx=20, pady=(12, 0))

        nb = ttk.Notebook(self)
        nb.pack(fill="both", expand=True, padx=20, pady=12)

        self._tab_dl      = ttk.Frame(nb)
        self._tab_history = ttk.Frame(nb)
        self._tab_log     = ttk.Frame(nb)

        nb.add(self._tab_dl,      text="  ⬇  Download  ")
        nb.add(self._tab_history, text="  📋  History  ")
        nb.add(self._tab_log,     text="  📄  Log  ")

        self._build_tab_download()
        self._build_tab_history()
        self._build_tab_log()

    # ── Download tab ──────────────────────────
    def _build_tab_download(self) -> None:
        fr = self._tab_dl

        # URL
        url_fr = ttk.Frame(fr, style="Card.TFrame", padding=(14, 12))
        url_fr.pack(fill="x", pady=(14, 8))

        ttk.Label(url_fr, text="YouTube URL / Playlist",
                  style="Card.TLabel",
                  font=("Segoe UI", 9, "bold")).pack(anchor="w")

        row = ttk.Frame(url_fr, style="Card.TFrame")
        row.pack(fill="x", pady=(6, 0))

        self._url_var = tk.StringVar()
        self._url_entry = ttk.Entry(row, textvariable=self._url_var,
                                    font=("Segoe UI", 10))
        self._url_entry.pack(side="left", fill="x", expand=True)
        self._url_entry.bind("<Return>", lambda _e: self._start_download())
        def _paste(_e):
            self._url_var.set(self.clipboard_get())
            return "break"
        self._url_entry.bind("<Control-v>", _paste)

        ttk.Button(row, text="Paste", style="Ghost.TButton",
                   command=lambda: self._url_var.set(self.clipboard_get())).pack(side="left", padx=(6, 0))
        ttk.Button(row, text="✕", style="Ghost.TButton",
                   command=lambda: self._url_var.set(""),
                   width=2).pack(side="left", padx=(4, 0))

        # Format
        fmt_fr = ttk.Frame(fr, style="Card.TFrame", padding=(14, 12))
        fmt_fr.pack(fill="x", pady=4)

        ttk.Label(fmt_fr, text="Format",
                  style="Card.TLabel",
                  font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(0, 8))

        self._fmt_var = tk.StringVar(value=self.cfg.get("last_format", "2"))
        cols = ttk.Frame(fmt_fr, style="Card.TFrame")
        cols.pack(fill="x")
        for i, (key, info) in enumerate(FORMATS.items()):
            ttk.Radiobutton(
                cols,
                text=f"{info['icon']}  {info['label']}",
                variable=self._fmt_var,
                value=key,
                style="TRadiobutton",
            ).grid(row=i // 2, column=i % 2, sticky="w", padx=6, pady=3)

        # Save path
        path_fr = ttk.Frame(fr, style="Card.TFrame", padding=(14, 10))
        path_fr.pack(fill="x", pady=4)

        ttk.Label(path_fr, text="Save to",
                  style="Card.TLabel",
                  font=("Segoe UI", 9, "bold")).pack(anchor="w")

        prow = ttk.Frame(path_fr, style="Card.TFrame")
        prow.pack(fill="x", pady=(6, 0))

        self._path_var = tk.StringVar(value=self.cfg["download_path"])
        ttk.Entry(prow, textvariable=self._path_var,
                  font=("Segoe UI", 9)).pack(side="left", fill="x", expand=True)
        ttk.Button(prow, text="Browse…", style="Ghost.TButton",
                   command=self._browse_path).pack(side="left", padx=(6, 0))
        ttk.Button(prow, text="Open", style="Ghost.TButton",
                   command=self._open_folder).pack(side="left", padx=(4, 0))

        # Progress
        prog_fr = ttk.Frame(fr)
        prog_fr.pack(fill="x", pady=(10, 0))

        self._prog_label = ttk.Label(prog_fr, text="Ready", style="Dim.TLabel")
        self._prog_label.pack(anchor="w")

        self._prog_bar = ttk.Progressbar(prog_fr, mode="determinate",
                                         style="Horizontal.TProgressbar",
                                         maximum=100)
        self._prog_bar.pack(fill="x", pady=(4, 0))

        self._speed_label = ttk.Label(prog_fr, text="", style="Dim.TLabel")
        self._speed_label.pack(anchor="e")

        # Buttons
        btn_row = ttk.Frame(fr)
        btn_row.pack(fill="x", pady=(14, 4))

        self._dl_btn = ttk.Button(btn_row, text="⬇   Download",
                                  style="Blue.TButton",
                                  command=self._start_download)
        self._dl_btn.pack(side="left")

        self._stop_btn = ttk.Button(btn_row, text="■  Stop",
                                    style="Ghost.TButton",
                                    command=self._stop_download,
                                    state="disabled")
        self._stop_btn.pack(side="left", padx=8)

        ttk.Button(btn_row, text="↻  Update yt-dlp",
                   style="Ghost.TButton",
                   command=self._update_ytdlp).pack(side="right")

        # Console
        ttk.Label(fr, text="Output", style="Dim.TLabel").pack(anchor="w", pady=(10, 2))

        console_frame = ttk.Frame(fr)
        console_frame.pack(fill="both", expand=True)

        self._console = tk.Text(
            console_frame,
            bg=self.T["card"], fg=self.T["text"],
            font=("Consolas", 8), relief="flat", bd=0,
            wrap="word", state="disabled", height=8,
        )
        sb = ttk.Scrollbar(console_frame, command=self._console.yview)
        self._console.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self._console.pack(side="left", fill="both", expand=True)

        self._console.tag_configure("ok",   foreground=self.T["success"])
        self._console.tag_configure("err",  foreground=self.T["error"])
        self._console.tag_configure("warn", foreground=self.T["warning"])
        self._console.tag_configure("info", foreground=self.T["accent2"])

    # ── History tab ───────────────────────────
    def _build_tab_history(self) -> None:
        fr = self._tab_history

        ctrl = ttk.Frame(fr)
        ctrl.pack(fill="x", pady=(10, 6))
        ttk.Button(ctrl, text="Refresh",       style="Ghost.TButton",
                   command=self._refresh_history).pack(side="left")
        ttk.Button(ctrl, text="Clear All",     style="Ghost.TButton",
                   command=self._clear_history).pack(side="left", padx=6)
        ttk.Button(ctrl, text="Open in browser", style="Ghost.TButton",
                   command=self._open_history_url).pack(side="right")

        cols = ("date", "title", "format", "status")
        self._hist_tree = ttk.Treeview(fr, columns=cols,
                                       show="headings", selectmode="browse")
        self._hist_tree.heading("date",   text="Date")
        self._hist_tree.heading("title",  text="Title / URL")
        self._hist_tree.heading("format", text="Format")
        self._hist_tree.heading("status", text="Status")
        self._hist_tree.column("date",   width=120, minwidth=100, anchor="w")
        self._hist_tree.column("title",  width=360, minwidth=180, anchor="w")
        self._hist_tree.column("format", width=130, minwidth=80,  anchor="w")
        self._hist_tree.column("status", width=80,  minwidth=60,  anchor="center")

        vsb = ttk.Scrollbar(fr, orient="vertical",   command=self._hist_tree.yview)
        hsb = ttk.Scrollbar(fr, orient="horizontal", command=self._hist_tree.xview)
        self._hist_tree.configure(yscrollcommand=vsb.set, xscrollcommand=hsb.set)

        hsb.pack(side="bottom", fill="x")
        vsb.pack(side="right",  fill="y")
        self._hist_tree.pack(fill="both", expand=True)

        self._hist_tree.tag_configure("success", foreground=self.T["success"])
        self._hist_tree.tag_configure("failed",  foreground=self.T["error"])

        self._refresh_history()

    def _refresh_history(self) -> None:
        for row in self._hist_tree.get_children():
            self._hist_tree.delete(row)
        for e in self.history.all():
            tag = "success" if e["status"] == "OK" else "failed"
            self._hist_tree.insert("", "end",
                                   values=(e["date"],
                                           e.get("title") or e["url"],
                                           e["format"],
                                           e["status"]),
                                   tags=(tag,))

    def _clear_history(self) -> None:
        if messagebox.askyesno("Clear History", "Delete all download history?"):
            self.history.clear()
            self._refresh_history()

    def _open_history_url(self) -> None:
        sel = self._hist_tree.selection()
        if not sel:
            return
        idx = self._hist_tree.index(sel[0])
        entries = self.history.all()
        if idx < len(entries):
            webbrowser.open(entries[idx]["url"])

    # ── Log tab ───────────────────────────────
    def _build_tab_log(self) -> None:
        fr = self._tab_log

        ctrl = ttk.Frame(fr)
        ctrl.pack(fill="x", pady=(10, 6))
        ttk.Button(ctrl, text="Open log folder", style="Ghost.TButton",
                   command=lambda: os.startfile(str(LOG_DIR))).pack(side="left")
        ttk.Button(ctrl, text="Clear",           style="Ghost.TButton",
                   command=self._clear_console).pack(side="left", padx=6)

        self._log_text = tk.Text(
            fr,
            bg=self.T["card"], fg=self.T["text"],
            font=("Consolas", 8), relief="flat",
            wrap="word", state="disabled",
        )
        sb = ttk.Scrollbar(fr, command=self._log_text.yview)
        self._log_text.configure(yscrollcommand=sb.set)
        sb.pack(side="right", fill="y")
        self._log_text.pack(fill="both", expand=True)

    def _clear_console(self) -> None:
        for w in (self._console, self._log_text):
            w.configure(state="normal")
            w.delete("1.0", "end")
            w.configure(state="disabled")

    # ── Settings ──────────────────────────────
    def _open_settings(self) -> None:
        win = tk.Toplevel(self)
        win.title("Settings — GIVE ME")
        win.geometry("480x340")
        win.configure(bg=self.T["bg"])
        win.grab_set()

        # ✅ Settings ფანჯრის ხატულაც
        ico_path = _get_icon_path("give_me.ico")
        if ico_path.exists():
            try:
                win.iconbitmap(str(ico_path))
            except Exception:
                pass

        ttk.Label(win, text="yt-dlp.exe path (blank = auto-detect)").pack(anchor="w", padx=14, pady=(14, 2))
        yt_var = tk.StringVar(value=self.cfg.get("ytdlp_path", ""))
        r1 = ttk.Frame(win)
        r1.pack(fill="x", padx=14)
        ttk.Entry(r1, textvariable=yt_var).pack(side="left", fill="x", expand=True)
        ttk.Button(r1, text="…", style="Ghost.TButton",
                   command=lambda: yt_var.set(
                       filedialog.askopenfilename(filetypes=[("exe", "*.exe")]) or yt_var.get()
                   )).pack(side="left", padx=4)

        ttk.Label(win, text="ffmpeg.exe path (blank = auto-detect)").pack(anchor="w", padx=14, pady=(10, 2))
        ff_var = tk.StringVar(value=self.cfg.get("ffmpeg_path", ""))
        r2 = ttk.Frame(win)
        r2.pack(fill="x", padx=14)
        ttk.Entry(r2, textvariable=ff_var).pack(side="left", fill="x", expand=True)
        ttk.Button(r2, text="…", style="Ghost.TButton",
                   command=lambda: ff_var.set(
                       filedialog.askopenfilename(filetypes=[("exe", "*.exe")]) or ff_var.get()
                   )).pack(side="left", padx=4)

        auto_var = tk.BooleanVar(value=bool(self.cfg.get("auto_number", True)))
        ttk.Checkbutton(win, text="Auto-number files",
                        variable=auto_var,
                        style="TCheckbutton").pack(anchor="w", padx=14, pady=10)

        def _save() -> None:
            self.cfg["ytdlp_path"]  = yt_var.get().strip()
            self.cfg["ffmpeg_path"] = ff_var.get().strip()
            self.cfg["auto_number"] = auto_var.get()
            save_config(self.cfg)
            win.destroy()
            messagebox.showinfo("Settings", "Saved ✔")

        ttk.Button(win, text="Save", style="Accent.TButton",
                   command=_save).pack(pady=16, padx=14, anchor="e")

    # ── Theme toggle ──────────────────────────
    def _toggle_theme(self) -> None:
        self.cfg["theme"] = "light" if self.cfg["theme"] == "dark" else "dark"
        self.T = LIGHT_THEME if self.cfg["theme"] == "light" else DARK_THEME
        save_config(self.cfg)
        self._theme_btn.configure(text="🌙" if self.cfg["theme"] == "light" else "☀")
        self._apply_theme()

    # ── Folder helpers ────────────────────────
    def _browse_path(self) -> None:
        d = filedialog.askdirectory(initialdir=self._path_var.get())
        if d:
            self._path_var.set(d)
            self.cfg["download_path"] = d
            save_config(self.cfg)

    def _open_folder(self) -> None:
        p = self._path_var.get()
        target = p if os.path.isdir(p) else str(Path.home())
        os.startfile(target)

    # ── Update yt-dlp ─────────────────────────
    def _update_ytdlp(self) -> None:
        ytdlp = (self.cfg.get("ytdlp_path") or "").strip() or find_exe("yt-dlp")
        self._log("Updating yt-dlp…", "info")

        def _run() -> None:
            try:
                r = subprocess.run([ytdlp, "-U"],
                                   capture_output=True, text=True, timeout=60)
                msg = r.stdout.strip() or r.stderr.strip()
                self.q.put(("log", msg, "ok" if r.returncode == 0 else "err"))
            except Exception as exc:
                self.q.put(("log", str(exc), "err"))

        threading.Thread(target=_run, daemon=True).start()

    # ── Exe paths ─────────────────────────────
    def _get_exe_paths(self) -> tuple[str, str]:
        ytdlp  = (self.cfg.get("ytdlp_path")  or "").strip() or find_exe("yt-dlp")
        ffmpeg = (self.cfg.get("ffmpeg_path") or "").strip() or find_exe("ffmpeg")
        return ytdlp, ffmpeg

    # ── Start download ────────────────────────
    def _start_download(self) -> None:
        url = self._url_var.get().strip()
        if not url:
            messagebox.showwarning("No URL", "Please paste a YouTube URL first.")
            return

        fmt_key = self._fmt_var.get()
        self.cfg["last_format"] = fmt_key
        save_config(self.cfg)

        out_dir = self._path_var.get().strip()
        Path(out_dir).mkdir(parents=True, exist_ok=True)

        ytdlp, ffmpeg = self._get_exe_paths()

        # Playlist check
        playlist_mode = False
        if "list=" in url:
            ans = messagebox.askyesnocancel(
                "Playlist detected",
                "Playlist URL detected.\n\n"
                "Yes    → Download entire playlist\n"
                "No     → This video only\n"
                "Cancel → Abort",
            )
            if ans is None:
                return
            playlist_mode = bool(ans)

        self._dl_btn.configure(state="disabled")
        self._stop_btn.configure(state="normal")
        self._prog_bar["value"] = 0
        self._prog_label.configure(text="Starting…")
        self._clear_console()

        fmt_args  = list(FORMATS[fmt_key]["args"])
        fmt_label = FORMATS[fmt_key]["label"]
        start_num = count_files(out_dir) + 1 if self.cfg.get("auto_number") else 1

        cmd = [ytdlp] + fmt_args + [
            "--ffmpeg-location", ffmpeg,
            "--console-title",
            "--progress",
            "--newline",
            "--autonumber-start", str(start_num),
            "-o", os.path.join(out_dir, "%(autonumber)d - %(title)s.%(ext)s"),
        ]
        if not playlist_mode:
            cmd.append("--no-playlist")
        cmd.append(url)

        self._dl_thread = threading.Thread(
            target=self._run_download,
            args=(cmd, url, fmt_label),
            daemon=True,
        )
        self._dl_thread.start()

    # ── Download worker ───────────────────────
    def _run_download(self, cmd: list[str], url: str, fmt_label: str) -> None:
        self.q.put(("log", "CMD: " + " ".join(cmd), "info"))
        title  = "Unknown"
        status = "FAILED"
        try:
            self._dl_proc = subprocess.Popen(
                cmd,
                stdout=subprocess.PIPE,
                stderr=subprocess.STDOUT,
                text=True,
                encoding="utf-8",
                errors="replace",
                creationflags=subprocess.CREATE_NO_WINDOW if sys.platform == "win32" else 0,
            )
            for line in (self._dl_proc.stdout or []):
                line = line.rstrip()
                if not line:
                    continue
                m = re.search(r"\[download\]\s+([\d.]+)%", line)
                if m:
                    self.q.put(("progress", float(m.group(1)), line))
                    continue
                mt = re.search(r"\[download\] Destination: .*?(\d+ - .+)\.\w+$", line)
                if mt:
                    title = mt.group(1)
                self.q.put(("log", line, self._classify_line(line)))

            self._dl_proc.wait()
            if self._dl_proc.returncode == 0:
                status = "OK"
                self.q.put(("done", True, title))
            else:
                self.q.put(("done", False, title))
        except Exception as exc:
            self.q.put(("log", str(exc), "err"))
            self.q.put(("done", False, title))
        finally:
            self._dl_proc = None
            self.history.add(url, title, fmt_label, status)
            self.after(0, self._refresh_history)

    @staticmethod
    def _classify_line(line: str) -> str:
        lo = line.lower()
        if "error" in lo or "failed" in lo:
            return "err"
        if "warning" in lo:
            return "warn"
        if "[download]" in lo or "merging" in lo:
            return "ok"
        return ""

    # ── Stop ──────────────────────────────────
    def _stop_download(self) -> None:
        if self._dl_proc and self._dl_proc.poll() is None:
            self._dl_proc.terminate()
            self._log("⏹ Stopped by user.", "warn")
        self._dl_btn.configure(state="normal")
        self._stop_btn.configure(state="disabled")
        self._prog_bar["value"] = 0
        self._prog_label.configure(text="Stopped")

    # ── Queue poll ────────────────────────────
    def _poll_queue(self) -> None:
        try:
            while True:
                msg = self.q.get_nowait()
                kind = msg[0]
                if kind == "log":
                    self._log(msg[1], msg[2])
                elif kind == "progress":
                    pct, line = msg[1], msg[2]
                    self._prog_bar["value"] = pct
                    m = re.search(r"([\d.]+\s*\w+/s).*?ETA\s+([\d:]+)", line)
                    if m:
                        self._speed_label.configure(
                            text=f"{m.group(1)}  ETA {m.group(2)}")
                    self._prog_label.configure(text=f"Downloading…  {pct:.1f}%")
                elif kind == "done":
                    ok, title = msg[1], msg[2]
                    self._dl_btn.configure(state="normal")
                    self._stop_btn.configure(state="disabled")
                    self._speed_label.configure(text="")
                    if ok:
                        self._prog_bar["value"] = 100
                        self._prog_label.configure(text="✔  Complete!")
                        self._log(f"✔ Done: {title}", "ok")
                    else:
                        self._prog_bar["value"] = 0
                        self._prog_label.configure(text="✘  Failed")
                        self._log("✘ Failed. Check output above.", "err")
        except queue.Empty:
            pass
        self.after(100, self._poll_queue)

    # ── Log helper ────────────────────────────
    def _log(self, text: str, tag: str = "") -> None:
        for w in (self._console, self._log_text):
            w.configure(state="normal")
            w.insert("end", text + "\n", (tag,) if tag else ())
            w.see("end")
            w.configure(state="disabled")

    # ── Quit ──────────────────────────────────
    def on_quit(self) -> None:
        if self._dl_proc and self._dl_proc.poll() is None:
            if not messagebox.askyesno("Quit", "Download in progress. Quit anyway?"):
                return
            self._dl_proc.terminate()
        self.destroy()


# ─────────────────────────────────────────────
#  ENTRY POINT
# ─────────────────────────────────────────────
if __name__ == "__main__":
    run_auto_setup()   # პირველ გაშვებაზე yt-dlp + ffmpeg ჩამოიტვირთება
    app = GiveMeApp()
    app.mainloop()