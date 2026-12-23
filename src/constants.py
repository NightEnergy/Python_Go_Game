"""Constants for constant values."""

from pathlib import Path


EMPTY = 0
BLACK = 1
WHITE = 2

DEFAULT_BOARD_SIZE = 9
BOARD_SIZES = (9, 13, 19)
DEFAULT_KOMI = 6.5
BOARD_MARGIN_FACTOR = 1.2
COLUMN_LABELS = "ABCDEFGHJKLMNOPQRSTUVWXYZ"

PVP = 0
PVE = 1

HISTORY_FILE = Path("game_history.json")
SAVE_FILE = Path("saved_game.json")
SETTINGS_FILE = Path("settings.json")
