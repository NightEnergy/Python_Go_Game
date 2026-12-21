"""Persistent configuration and board themes."""

import json
from pathlib import Path

from src.constants import DEFAULT_KOMI

SETTINGS_FILE = Path("settings.json")

BOARD_THEMES: dict[str, dict[str, str]] = {
    # generated with ai
    "classic_wood": {
        "label": "Classic Wood",
        "board": "#DCB35C",
        "grid": "#2B1E12",
        "star": "#2B1E12",
        "coord": "#3B2A1A",
        "border": "#8C6B32",
        "black_stone": "#1A1A1A",
        "white_stone": "#F5F5F0",
    },
    "bamboo": {
        "label": "Light Bamboo",
        "board": "#E8CFA0",
        "grid": "#403322",
        "star": "#403322",
        "coord": "#4F402D",
        "border": "#B3935D",
        "black_stone": "#222222",
        "white_stone": "#FFFFFF",
    },
    "warm_kaya": {
        "label": "Warm Kaya",
        "board": "#C9974F",
        "grid": "#24170D",
        "star": "#24170D",
        "coord": "#2E1E12",
        "border": "#7A5625",
        "black_stone": "#121212",
        "white_stone": "#F2EDE4",
    },
    "slate": {
        "label": "Slate Dark",
        "board": "#3B4252",
        "grid": "#8892A6",
        "star": "#A3B1C6",
        "coord": "#D8DEE9",
        "border": "#2E3440",
        "black_stone": "#14171D",
        "white_stone": "#ECEFF4",
    },
}

DEFAULT_SETTINGS: dict[str, object] = {
    "komi": float(DEFAULT_KOMI),
    "theme": "classic_wood",
    "ai_delay_ms": 300,
    "show_coordinates": True,
    "show_star_points": True,
    "show_last_move": True,
    "show_hover_preview": True,
    "show_legal_moves": False,
    "show_territory": True
}

TOGGLE_KEYS = (
    "show_coordinates",
    "show_star_points",
    "show_last_move",
    "show_hover_preview",
    "show_legal_moves",
    "show_territory"
)


def load_settings() -> dict[str, object]:
    """Load saved settings."""

    settings = dict(DEFAULT_SETTINGS)
    if not SETTINGS_FILE.exists():
        return settings

    try:
        raw_data = json.loads(SETTINGS_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return settings

    if not isinstance(raw_data, dict):
        return settings

    raw_komi = raw_data.get("komi")
    if isinstance(raw_komi, (int, float)) and not isinstance(raw_komi, bool):
        settings["komi"] = max(0.0, float(raw_komi))

    raw_theme = raw_data.get("theme")
    if isinstance(raw_theme, str) and raw_theme in BOARD_THEMES:
        settings["theme"] = raw_theme

    raw_delay = raw_data.get("ai_delay_ms")
    if isinstance(raw_delay, int) and not isinstance(raw_delay, bool):
        settings["ai_delay_ms"] = max(0, min(2000, raw_delay))

    for key in TOGGLE_KEYS:
        raw_value = raw_data.get(key)
        if isinstance(raw_value, bool):
            settings[key] = raw_value

    return settings


def save_settings(settings: dict[str, object]):
    """Write settings on disk."""

    SETTINGS_FILE.write_text(json.dumps(settings, indent=2), encoding="utf-8")
