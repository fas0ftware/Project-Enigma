"""FA Software black & white look for Project Enigma: colours, fonts and the saved light/dark choice."""

import json
import os
import sys
from pathlib import Path

HERE = Path(__file__).resolve().parent
THEME_FILE = HERE / "enigma_theme.json"
FONT_DIR = HERE / "fonts"

SANS = "Poppins"
MONO = "JetBrains Mono"

# (light, dark) pairs, as CustomTkinter expects them
BG = ("#ffffff", "#000000")
SURFACE = ("#f5f5f5", "#0e0e0e")
TEXT = ("#000000", "#ffffff")
MUTED = ("#4a4a4a", "#b5b5b5")
BORDER = ("#d4d4d4", "#2e2e2e")
INVERSE = ("#ffffff", "#000000")

MODES = ("system", "light", "dark")


def settings_path() -> Path:
    """Per-user settings file (the app's own settings, not the repository)."""
    if sys.platform.startswith("win"):
        root = Path(os.environ.get("APPDATA", Path.home()))
    elif sys.platform == "darwin":
        root = Path.home() / "Library" / "Application Support"
    else:
        root = Path(os.environ.get("XDG_CONFIG_HOME", Path.home() / ".config"))
    return root / "project-enigma" / "settings.json"


def load_mode(path: Path | None = None) -> str:
    """Saved appearance mode; 'system' until the user picks one."""
    try:
        mode = json.loads((path or settings_path()).read_text(encoding="utf-8")).get("theme")
    except (OSError, ValueError, AttributeError):
        return "system"
    return mode if mode in MODES else "system"


def save_mode(mode: str, path: Path | None = None) -> None:
    if mode not in MODES:
        raise ValueError(f"unknown theme mode: {mode}")
    path = path or settings_path()
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        if not isinstance(data, dict):
            data = {}
    except (OSError, ValueError):
        data = {}
    data["theme"] = mode
    try:
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    except OSError:
        pass  # a read-only home only loses the remembered choice


def load_fonts(ctk) -> None:
    """Register the bundled Poppins and JetBrains Mono files; falls back to system fonts if that fails."""
    for font in sorted(FONT_DIR.glob("*.ttf")):
        try:
            ctk.FontManager.load_font(str(font))
        except Exception as exc:  # noqa: BLE001 - a missing font must never stop the app
            print(f"enigma: font {font.name} not loaded ({exc}); using a system font", file=sys.stderr)


def apply(ctk) -> str:
    """Set fonts, colour theme and the saved mode before the first window exists (no wrong-theme flash)."""
    load_fonts(ctk)
    ctk.set_default_color_theme(str(THEME_FILE))
    mode = load_mode()
    ctk.set_appearance_mode(mode)
    return mode
