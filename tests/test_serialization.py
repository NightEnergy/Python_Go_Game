"""Unit tests for serialization."""

import unittest
import json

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


class TestSerialization(unittest.TestCase):
    """Verify GameState and Game serialization and validation."""

    def test_game_state_round_trip(self) -> None:
        """Verify GameState fields survive JSON serialization."""
        game = Game(9)
        game.play_move(2, 2)
        game.play_move(2, 3)
        original_state = game.state

        payload = json.loads(json.dumps(original_state.to_dict()))
        restored_state = GameState.from_dict(payload)

        self.assertEqual(restored_state.board.size, original_state.board.size)
        self.assertEqual(restored_state.board.grid, original_state.board.grid)
        self.assertEqual(
            restored_state.current_player, original_state.current_player
        )
        self.assertEqual(restored_state.captures, original_state.captures)
        self.assertEqual(
            restored_state.consecutive_passes,
            original_state.consecutive_passes,
        )
        self.assertEqual(restored_state.last_move, original_state.last_move)
        self.assertEqual(
            restored_state.legal_moves, original_state.legal_moves
        )

    def test_game_round_trip_preserves_undo_and_redo(self) -> None:
        """Verify Game preserves history, redo stack, and pass state."""
        game = Game(9)
        game.play_move(1, 1)
        game.play_move(2, 2)
        game.pass_turn()
        game.undo()

        payload = json.loads(json.dumps(game.to_dict()))
        restored_game = Game.from_dict(payload)

        self.assertEqual(len(restored_game.history), 3)
        self.assertEqual(len(restored_game.redo_stack), 1)
        self.assertEqual(restored_game.state.last_move, (2, 2))
        self.assertEqual(restored_game.state.board.grid, game.state.board.grid)

        self.assertTrue(restored_game.redo())
        self.assertIsNone(restored_game.state.last_move)
        self.assertEqual(restored_game.state.consecutive_passes, 1)

        self.assertTrue(restored_game.undo())
        self.assertTrue(restored_game.undo())
        self.assertEqual(restored_game.state.last_move, (1, 1))

    def test_game_round_trip_preserves_ko_rule(self) -> None:
        """Verify ko restrictions hold after restoring from JSON."""
        game = build_ko_game()
        # white cannot immediately recapture at (1, 1)
        self.assertFalse(game.state.is_legal_move(1, 1))

        payload = json.loads(json.dumps(game.to_dict()))
        restored_game = Game.from_dict(payload)

        self.assertEqual(restored_game.state.captures, {BLACK: 1, WHITE: 0})
        self.assertFalse(restored_game.state.is_legal_move(1, 1))
        with self.assertRaises(ValueError):
            restored_game.play_move(1, 1)

    def test_game_round_trip_preserves_ko_after_redo(self) -> None:
        """Verify ko restrictions hold when redoing a restored capture."""
        game = build_ko_game()
        game.undo()

        payload = json.loads(json.dumps(game.to_dict()))
        restored_game = Game.from_dict(payload)

        self.assertTrue(restored_game.redo())
        self.assertEqual(restored_game.state.captures, {BLACK: 1, WHITE: 0})
        self.assertFalse(restored_game.state.is_legal_move(1, 1))

    def test_game_state_from_dict_rejects_bad_dimensions(self) -> None:
        """Verify mismatched grid dimensions raise ValueError."""
        payload = Game(9).state.to_dict()
        payload["board"]["grid"].pop()

        with self.assertRaises(ValueError):
            GameState.from_dict(payload)

    def test_game_state_from_dict_rejects_invalid_cell_value(self) -> None:
        """Verify unknown cell values raise ValueError."""
        payload = Game(9).state.to_dict()
        payload["board"]["grid"][0][0] = 99

        with self.assertRaises(ValueError):
            GameState.from_dict(payload)

    def test_game_state_from_dict_rejects_invalid_player(self) -> None:
        """Verify invalid current player raises ValueError."""
        payload = Game(9).state.to_dict()
        payload["current_player"] = 5

        with self.assertRaises(ValueError):
            GameState.from_dict(payload)

    def test_game_state_from_dict_rejects_negative_passes(self) -> None:
        """Verify negative consecutive pass counts raise ValueError."""
        payload = Game(9).state.to_dict()
        payload["consecutive_passes"] = -1

        with self.assertRaises(ValueError):
            GameState.from_dict(payload)

    def test_game_from_dict_rejects_empty_history(self) -> None:
        """Verify empty game history raises ValueError."""
        payload = {"board_size": 9, "history": [], "redo_stack": []}

        with self.assertRaises(ValueError):
            Game.from_dict(payload)

    def test_game_from_dict_rejects_board_size_mismatch(self) -> None:
        """Verify mismatched top-level board size raises ValueError."""
        payload = Game(9).to_dict()
        payload["board_size"] = 13

        with self.assertRaises(ValueError):
            Game.from_dict(payload)


if __name__ == "__main__":
    unittest.main()
