"""Unit test for the core engine."""

import unittest

from src.constants import BLACK, WHITE, EMPTY
from src.engine.game import Game


class TestGoEngine(unittest.TestCase):
    """Test cases for engine."""

    def test_stone_placement_and_turn_switch(self) -> None:
        """Verify placing stones and updates."""
        game = Game()
        game.play_move(2, 2)

        self.assertEqual(game.state.board.grid[2][2], BLACK)
        self.assertEqual(game.state.current_player, WHITE)
        self.assertFalse(game.state.is_legal_move(2, 2))

    def test_single_stone_capture(self) -> None:
        """Verify surroundings and remove on capture."""
        game = Game()
        game.play_move(0, 1)  # Black
        game.play_move(1, 1)  # White (target)
        game.play_move(1, 0)  # Black
        game.play_move(8, 8)  # White elsewhere
        game.play_move(1, 2)  # Black
        game.play_move(8, 7)  # White elsewhere
        game.play_move(2, 1)  # Black captures (1, 1)

        self.assertEqual(game.state.board.grid[1][1], EMPTY)
        self.assertEqual(game.state.captures[BLACK], 1)

    def test_suicide_move(self) -> None:
        """Verify zero-liberty spot."""
        game = Game()
        game.play_move(8, 8)
        game.play_move(0, 1)
        game.play_move(8, 7)
        game.play_move(1, 0)

        self.assertFalse(game.state.is_legal_move(0, 0))
        with self.assertRaises(ValueError):
            game.play_move(0, 0)

    def test_capture_overrides_suicide(self) -> None:
        """Verify capturing from a suicide spot."""
        game = Game()
        game.play_move(0, 2)
        game.play_move(0, 1)
        game.play_move(1, 1)
        game.play_move(1, 0)
        game.play_move(2, 0)
        game.play_move(5, 5)

        self.assertTrue(game.state.is_legal_move(0, 0))
        game.play_move(0, 0)

        self.assertEqual(game.state.board.grid[0][1], EMPTY)
        self.assertEqual(game.state.board.grid[1][0], EMPTY)

    def test_ko_rule(self) -> None:
        """Verify repeating board states."""
        game = Game()
        game.play_move(4, 4)
        game.play_move(4, 3)
        game.play_move(5, 5)
        game.play_move(5, 2)
        game.play_move(6, 4)
        game.play_move(6, 3)
        game.play_move(1, 1)  # random move
        game.play_move(5, 4)
        game.play_move(5, 3)

        self.assertFalse(game.state.is_legal_move(5, 4))
        with self.assertRaises(ValueError):
            game.play_move(5, 4)

        game.play_move(2, 1)
        game.play_move(1, 2)

        self.assertTrue(game.state.is_legal_move(5, 4))

    def test_pass_and_undo(self) -> None:
        """Verify pass game over and undo."""
        game = Game()
        game.pass_turn()
        game.pass_turn()

        self.assertTrue(game.is_game_over())
        with self.assertRaises(RuntimeError):
            game.pass_turn()

        game.undo()
        self.assertFalse(game.is_game_over())
        game.play_move(1, 1)
        game.undo()
        self.assertEqual(game.state.board.grid[1][1], EMPTY)

    def test_undo(self) -> None:
        """Verify undo and history."""
        game = Game(9)

        self.assertFalse(game.history_exists())
        self.assertFalse(game.undo())

        game.play_move(4, 4)
        self.assertTrue(game.history_exists())

        self.assertTrue(game.undo())
        self.assertFalse(game.history_exists())

    def test_undo_after_game_over(self) -> None:
        """Verify undo after game over."""
        game = Game(9)
        game.pass_turn()
        game.pass_turn()
        self.assertTrue(game.is_game_over())

        self.assertTrue(game.undo())
        self.assertFalse(game.is_game_over())


if __name__ == "__main__":
    unittest.main()
