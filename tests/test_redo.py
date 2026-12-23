"""Unit tests for redo stack."""

import unittest

from src.engine.game import Game
from src.constants import BLACK, WHITE


class TestRedo(unittest.TestCase):
    """Verify redo stack behaviour."""

    def test_redo_empty(self) -> None:
        """Verify redo on a new game."""
        game = Game(9)

        self.assertFalse(game.can_redo())
        self.assertFalse(game.redo())

    def test_undo_redo(self) -> None:
        """Verify undo followed by redo."""
        game = Game(9)
        game.play_move(2, 2)
        game.play_move(4, 4)

        self.assertTrue(game.undo())
        self.assertTrue(game.can_redo())
        self.assertEqual(game.state.last_move, (2, 2))
        self.assertEqual(game.state.current_player, WHITE)

        self.assertTrue(game.redo())
        self.assertFalse(game.can_redo())
        self.assertEqual(game.state.last_move, (4, 4))
        self.assertEqual(game.state.current_player, BLACK)
        self.assertEqual(game.state.board.grid[4][4], WHITE)
        self.assertEqual(len(game.history), 3)

    def test_undo_redo_pass(self) -> None:
        """Verify undo-redo a pass."""
        game = Game(9)
        game.pass_turn()
        game.pass_turn()
        self.assertTrue(game.is_game_over())

        self.assertTrue(game.undo())
        self.assertFalse(game.is_game_over())
        self.assertEqual(game.state.consecutive_passes, 1)

        self.assertTrue(game.redo())
        self.assertTrue(game.is_game_over())
        self.assertEqual(game.state.consecutive_passes, 2)

    def test_play_move_clears_redo(self) -> None:
        """Verify playing a move discards redo."""
        game = Game(9)
        game.play_move(1, 1)
        game.undo()
        game.play_move(3, 3)

        self.assertFalse(game.can_redo())
        self.assertFalse(game.redo())

    def test_pass_clears_redo(self) -> None:
        """Verify passing discards redo."""
        game = Game(9)
        game.play_move(1, 1)
        game.undo()
        game.pass_turn()

        self.assertFalse(game.can_redo())
        self.assertFalse(game.redo())

    def test_multiple_undo_redo(self) -> None:
        """Verify multiple undo-redo."""
        game = Game(9)
        game.play_move(1, 1)
        game.play_move(2, 2)
        game.play_move(3, 3)

        game.undo()
        game.undo()
        self.assertEqual(game.state.last_move, (1, 1))

        self.assertTrue(game.redo())
        self.assertEqual(game.state.last_move, (2, 2))

        self.assertTrue(game.redo())
        self.assertEqual(game.state.last_move, (3, 3))
        self.assertFalse(game.can_redo())


if __name__ == "__main__":
    unittest.main()
