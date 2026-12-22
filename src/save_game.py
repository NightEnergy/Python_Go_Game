"""Persistent storage for an in-progress game."""

import json
from pathlib import Path
from typing import Optional

from src.constants import BLACK, WHITE, PVE, PVP
from src.engine.game import Game

SAVE_FILE = Path("saved_game.json")


def has_saved_game() -> bool:
    """Check if a saved game exists."""

    return SAVE_FILE.exists()


def save_active_game(game: Game, game_mode: int, human_colour: int):
    """Save the current game on disk."""

    payload = {
        "game_mode": game_mode,
        "human_colour": human_colour,
        "game": game.to_dict()
    }
    SAVE_FILE.write_text(json.dumps(payload), encoding="utf=8")


def load_active_game() -> Optional[tuple[Game, int, int]]:
    """Load a saved game."""

    if not SAVE_FILE.exists():
        return None

    try:
        payload = json.loads(SAVE_FILE.read_text(encoding="utf-8"))
        if not isinstance(payload, dict):
            return None

        game_mode = int(payload["game_mode"])
        human_colour = int(payload["human_colour"])
        if game_mode not in (PVE, PVP) or human_colour not in (BLACK, WHITE):
            return None

        game = Game.from_dict(payload["game"])
    except (OSError, json.JSONDecodeError, KeyError, TypeError, ValueError):
        return None

    return game, game_mode, human_colour


def clear_saved_game():
    """Delete saved game file."""

    if SAVE_FILE.exists():
        SAVE_FILE.unlink()
