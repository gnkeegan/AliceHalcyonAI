import tkinter as tk
from tkinter import ttk
import json
import os
import sys
from pathlib import Path

from core.file_manager import scan_folder, rename_file
from core.logger import log_action
from core.i18n import tr, set_language

# -------------------------
# Resource path helper (PyInstaller-safe)
# -------------------------
def resource_path(relative_path: str) -> str:
    """
    Returns absolute path to a bundled resource.
    Works in dev and in PyInstaller onefile (_MEIPASS).
    """
    base = getattr(sys, "_MEIPASS", os.path.abspath("."))
    return os.path.join(base, relative_path)

# -------------------------
# AppData paths (Windows-safe)
# -------------------------
APPDATA_DIR = Path(os.getenv("APPDATA", ".")) / "AliceHalcyonAI"
SETTINGS_PATH = APPDATA_DIR / "settings.json"

DEFAULT_SETTINGS = {
    "launch_on_startup": False,
    "dark_mode": True,
    "language": "en"
}

# -------------------------
# Settings helpers
# -------------------------
def load_settings():
    APPDATA_DIR.mkdir(parents=True, exist_ok=True)

    if SETTINGS_PATH.exists():
        try:
            settings = json.loads(SETTINGS_PATH.read_text(encoding="utf-8"))
        except json.JSONDecodeError:
            settings = DEFAULT_SETTINGS.copy()
    else:
        settings = DEFAULT_SETTINGS.copy()
        SETTINGS_PATH.write_text(json.dumps(settings, indent=4), encoding="utf-8")

    # Ensure required keys exist
    for k, v in DEFAULT_SETTINGS.items():
        settings.setdefault(k, v)

    return settings

def save_settings(settings):
    APPDATA_DIR.mkdir(parents=True, exist_ok=True)
    SETTINGS_PATH.write_text(json.dumps(settings, indent=4), encoding="utf-8")

def toggle_startup(enable: bool, exe_name: str = "AliceHalcyonAI"):
    """
    Adds/removes this app from HKCU Run.
    NOTE: In a onefile build, the exe lives wherever you place it.
    """
    import winreg
    key = r"Software\Microsoft\Windows\CurrentVersion\Run"
    app_name = exe_name

    # The running executable path (works better than hardcoding)
    exe_path = sys.executable if getattr(sys, "frozen", False) else os.path.abspath(__file__)

    with winreg.OpenKey(winreg.HKEY_CURRENT_USER, key, 0, winreg.KEY_ALL_ACCESS) as regkey:
        if enable:
            winreg.SetValueEx(regkey, app_name, 0, winreg.REG_SZ, exe_path)
        else:
            try:
                winreg.DeleteValue(regkey, app_name)
            except FileNotFoundError:
                pass

# -------------------------
# Views
# -------------------------
def clear_main(main_area):
    for widget in main_area.winfo_children():
        widget.destroy()

def show_home(main_area):
    clear_main(main_area)

    ttk.Label(
        main_area,
        text=tr("welcome"),
        style="Title.TLabel"
    ).pack(anchor="nw", padx=30, pady=(30, 10))

    ttk.Label(
        main_area,
        text=tr("home_sub"),
        style="Text.TLabel"
    ).pack(anchor="nw", padx=30)

    ttk.Label(
        main_area,
        text="Alpha v1.1 (stable build pipeline) ✅",
        style="Text.TLabel"
    ).pack(anchor="nw", padx=30, pady=(0, 30))

def show_settings(main_area, settings, rerender_sidebar):
    clear_main(main_area)

    ttk.Label(main_area, text=tr("settings"), style="Title.TLabel").pack(anchor="nw", padx=30, pady=20)

    # Startup toggle
    startup_var = tk.BooleanVar(value=settings.get("launch_on_startup", False))
    ttk.Checkbutton(
        main_area,
        text=tr("startup"),
        variable=startup_var
    ).pack(anchor="nw", padx=30, pady=(10, 20))

    # Language selector
    ttk.Label(main_area, text=tr("language"), style="Text.TLabel").pack(anchor="nw", padx=30)
    lang_var = tk.StringVar(value=settings.get("language", "en"))

    ttk.Radiobutton(main_area, text="English", variable=lang_var, value="en").pack(anchor="nw", padx=50)
    ttk.Radiobutton(main_area, text="Español", variable=lang_var, value="es").pack(anchor="nw", padx=50)

    def do_save():
        settings["launch_on_startup"] = startup_var.get()
        settings["language"] = lang_var.get()

        save_settings(settings)
        toggle_startup(settings["launch_on_startup"], exe_name="AliceHalcyonAI")

        set_language(settings["language"])
        rerender_sidebar()       # update button labels
        show_settings(main_area, settings, rerender_sidebar)  # re-render view with new language

    ttk.Button(main_area, text=tr("save"), command=do_save).pack(anchor="nw", padx=30, pady=20)

# -------------------------
# Main UI
# -------------------------
def launch_ui():
    settings = load_settings()
    set_language(settings.get("language", "en"))

    root = tk.Tk()
    root.title("Alice Halcyon AI — v1.1")
    root.state("zoomed")
    root.configure(bg="#0f1117")

    # Styles
    style = ttk.Style()
    style.theme_use("default")
    style.configure("TButton", font=("Segoe UI", 12), padding=10)
    style.configure("Sidebar.TFrame", background="#161b22")
    style.configure("Main.TFrame", background="#0f1117")
    style.configure("Title.TLabel", font=("Segoe UI", 20, "bold"), background="#0f1117", foreground="white")
    style.configure("Text.TLabel", font=("Segoe UI", 11), background="#0f1117", foreground="#c9d1d9")

    # Layout
    sidebar = ttk.Frame(root, width=250, style="Sidebar.TFrame")
    sidebar.pack(side="left", fill="y")

    main_area = ttk.Frame(root, style="Main.TFrame")
    main_area.pack(side="right", expand=True, fill="both")

    # ✅ Runtime icon: PNG only (stable in EXE)
    # EXE icon comes from PyInstaller --icon .ico
    try:
        icon_png = resource_path("alice_app/assets/alice_icon.png")
        icon_img = tk.PhotoImage(file=icon_png)
        root.iconphoto(True, icon_img)
    except Exception:
        # Don't crash the app because of an icon
        pass

    # Sidebar header
    tk.Label(
        sidebar,
        text="ALICE",
        font=("Segoe UI", 22, "bold"),
        fg="white",
        bg="#161b22"
    ).pack(pady=(30, 5))

    tk.Label(
        sidebar,
        text="Halcyon AI",
        font=("Segoe UI", 11),
        fg="#8b949e",
        bg="#161b22"
    ).pack(pady=(0, 30))

    # Sidebar buttons (language-aware)
    sidebar_buttons = {}

    def rerender_sidebar():
        for btn in sidebar_buttons.values():
            btn.destroy()
        sidebar_buttons.clear()

        sidebar_buttons["settings"] = ttk.Button(
            sidebar, text=f"⚙ {tr('settings')}",
            command=lambda: show_settings(main_area, settings, rerender_sidebar)
        )
        sidebar_buttons["settings"].pack(pady=10, fill="x", padx=20)

        sidebar_buttons["scan"] = ttk.Button(
            sidebar, text=f"📁 {tr('scan_folder')}",
            command=lambda: messagebox_show("Coming soon", "Folder scan UI is next. ✅")
        )
        sidebar_buttons["scan"].pack(pady=10, fill="x", padx=20)

        sidebar_buttons["log"] = ttk.Button(
            sidebar, text=f"🧾 {tr('activity_log')}",
            command=lambda: messagebox_show("Coming soon", "Activity Log UI is next. ✅")
        )
        sidebar_buttons["log"].pack(pady=10, fill="x", padx=20)

        sidebar_buttons["exit"] = ttk.Button(
            sidebar, text=f"❌ {tr('exit')}",
            command=root.quit
        )
        sidebar_buttons["exit"].pack(side="bottom", pady=20, fill="x", padx=20)

    def messagebox_show(title, msg):
        tk.messagebox.showinfo(title, msg)

    # Render initial UI
    rerender_sidebar()
    show_home(main_area)

    root.mainloop()
