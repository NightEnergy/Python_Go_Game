"""Persistent storage for completed matches."""

import json
from datetime import datetime
from pathlib import Path

HISTORY_FILE = Path("game_history.json")


def load_history() -> list[dict]:
    """Return all recorded matches."""

    if not HISTORY_FILE.exists():
        return []

    try:
        data = json.loads(HISTORY_FILE.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError):
        return []

    return data if isinstance(data, list) else []


def save_match(
        mode: str,
        board_size: int,
        black_score: float,
        white_score: float,
        winner: str,
        moves: int
):
    """Append a finished match to the history file."""

    matches = load_history()
    entry = {
        "date": datetime.now().strftime("%Y-%m-%d %H:%M"),
        "mode": mode,
        "board_size": board_size,
        "black_score": black_score,
        "white_score": white_score,
        "winner": winner,
        "moves": moves
    }
    matches.append(entry)
    HISTORY_FILE.write_text(json.dumps(matches, indent=2), encoding="utf-8")


def remove_last_match():
    """Remove the last match, used if using undo after game over."""

    matches = load_history()
    if not matches:
        return

    matches.pop()
    HISTORY_FILE.write_text(json.dumps(matches, indent=2), encoding="utf-8")


def clear_history():
    """Delete all recorded match entries."""

    HISTORY_FILE.write_text("[]", encoding="utf-8")
