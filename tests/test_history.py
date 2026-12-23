"""Unit tests for persistent match history."""

import unittest
import tempfile
import json
from pathlib import Path
from unittest.mock import patch

from src import history
from src.constants import DEFAULT_KOMI


class TestHistory(unittest.TestCase):
    """Verify saving, loading, removing and clearing match history."""

    def setUp(self) -> None:
        """Redirect storage to temp file."""
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.history_path = Path(self.temp_dir.name) / "game_history.json"
        self.patcher = patch.object(history, "HISTORY_FILE", self.history_path)
        self.patcher.start()
        self.addCleanup(self.patcher.stop)

    def test_load_missing_file(self) -> None:
        """Verify missing history."""
        self.assertEqual(history.load_history(), [])

    def test_save_and_load_match(self) -> None:
        """Verify saved matches."""
        history.save_match(
            mode="PVP",
            board_size=9,
            black_score=14.0,
            white_score=14.0 + DEFAULT_KOMI,
            winner="White",
            moves=24
        )

        matches = history.load_history()
        self.assertEqual(len(matches), 1)

        entry = matches[0]
        self.assertEqual(entry["mode"], "PVP")
        self.assertEqual(entry["board_size"], 9)
        self.assertEqual(entry["black_score"], 14.0)
        self.assertEqual(entry["white_score"], 20.5)
        self.assertEqual(entry["winner"], "White")
        self.assertEqual(entry["moves"], 24)
        self.assertIn("date", entry)

    def test_remove_last_match(self) -> None:
        """Verify removing last match."""
        history.save_match("PVP", 9, 14.0, 20.5, "White", 24)
        history.save_match("PVE", 13, 20.0, 6.5, "Black", 30)

        history.remove_last_match()

        matches = history.load_history()
        self.assertEqual(len(matches), 1)
        self.assertEqual(matches[0]["mode"], "PVP")

    def test_remove_last_empty_file(self) -> None:
        """Verify removing last match on empty file."""
        history.remove_last_match()
        self.assertEqual(history.load_history(), [])

    def test_clear_history(self) -> None:
        """Verify clearing history."""
        history.save_match("PVP", 9, 14.0, 20.5, "White", 24)
        history.clear_history()

        self.assertEqual(history.load_history(), [])

    def test_corrupt_json(self) -> None:
        """Verify corrupt json returns empty list."""
        self.history_path.write_text("{something", encoding="utf-8")

        self.assertEqual(history.load_history(), [])

    def test_fallback(self) -> None:
        """Verify that a non-list returns an empty list."""
        self.history_path.write_text(
            json.dumps({"winner": "Black"}),
            encoding="utf-8"
        )

        self.assertEqual(history.load_history(), [])


if __name__ == "__main__":
    unittest.main()
