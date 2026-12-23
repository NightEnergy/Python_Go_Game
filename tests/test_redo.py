"""Unit tests for redo stack and serialization."""

import json
import unittest

from src.engine.game import Game
from src.engine.game_state import GameState
from src.constants import BLACK, WHITE


def build_ko_game() -> Game:
    """Create a 9x9 game with a ko state."""

    game = Game(9)
    moves = [
        (0, 1),
        (0, 2),
        (1, 0),
        (2, 2),
        (2, 1),
        (1, 3),
        (8, 8),
        (1, 1),
        (1, 2)
    ]
    for row, col in moves:
        game.play_move(row, col)
    return game


class TestRedo(unittest.TestCase):
    """Verify redo stack behaviour."""

    def test_redo_empty(self):
        """Verify redo on a new game."""
        
        game = Game(9)

        self.assertFalse(game.can_redo())
        self.assertFalse(game.redo())

    def test_undo_redo(self):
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

    def test_undo_redo_pass(self):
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

    def test_play_move_clears_redo(self):
        """Verify playing a move discards red   o."""

        game = Game(9)
        game.play_move(1, 1)
        game.undo()
        game.play_move(3, 3)

        self.assertFalse(game.can_redo())
        self.assertFalse(game.redo())

    def test_pass_clears_redo(self):
        """Verify passing discards redo."""

        game = Game(9)
        game.play_move(1, 1)
        game.undo()
        game.pass_turn()
        
        self.assertFalse(game.can_redo())
        self.assertFalse(game.redo())

    def test_multiple_undo_redo(self):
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