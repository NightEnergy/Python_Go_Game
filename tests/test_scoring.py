"""Unit tests for scoring."""

import unittest

from src.constants import BLACK, WHITE, DEFAULT_KOMI
from src.engine.game import Game


class TestScoring(unittest.TestCase):
    """Verify scoring."""

    def test_empty_board_score(self) -> None:
        """Verify the empty board score."""
        game = Game(9)

        scores = game.calculate_score()

        self.assertEqual(scores[BLACK], 0.0)
        self.assertEqual(scores[WHITE], float(DEFAULT_KOMI))

    def test_natural_region_score(self) -> None:
        """Verify the natural region score."""
        game = Game(9)
        game.play_move(0, 0)
        game.play_move(8, 8)

        scores = game.calculate_score()

        self.assertEqual(scores[BLACK], 0.0)
        self.assertEqual(scores[WHITE], float(DEFAULT_KOMI))

    def test_corner_territories(self) -> None:
        """Verify different territories score."""
        game = Game(9)
        game.play_move(0, 1)
        game.play_move(7, 8)
        game.play_move(1, 0)
        game.play_move(8, 7)

        scores = game.calculate_score()

        self.assertEqual(scores[BLACK], 1.0)
        self.assertEqual(scores[WHITE], 1.0 + float(DEFAULT_KOMI))

    def test_capture_score(self) -> None:
        """Verify capture score."""
        game = Game(9)
        game.play_move(0, 1)
        game.play_move(0, 0)
        game.play_move(1, 0)
        game.play_move(8, 8)

        scores = game.calculate_score()

        self.assertEqual(scores[BLACK], 2.0)
        self.assertEqual(scores[WHITE], float(DEFAULT_KOMI))

    def test_custom_komi(self) -> None:
        """Verify custom komi score."""
        game = Game(9)

        scores = game.calculate_score(komi=0.5)

        self.assertEqual(scores[BLACK], 0.0)
        self.assertEqual(scores[WHITE], 0.5)


if __name__ == "__main__":
    unittest.main()
