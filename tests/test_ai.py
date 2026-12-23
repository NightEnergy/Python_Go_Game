"""Unit tests for random AI opponent."""

import unittest

from src.ai.random_ai import RandomAI
from src.constants import WHITE, EMPTY
from src.engine.game import Game
from src.engine.game_state import GameState


class TestRandomAI(unittest.TestCase):
    """Verify move selection and pass behaviour."""

    def setUp(self) -> None:
        """Prepare a RandomAI."""
        self.ai = RandomAI()

    def _fill_board(self, game: Game, color: int) -> None:
        """Fill the board."""
        board_size = game.state.board.size
        for row in range(board_size):
            for col in range(board_size):
                game.state.board.grid[row][col] = color

    def test_legal_move(self) -> None:
        """Verify AI picking legal moves."""
        game = Game(9)

        chosen_move = self.ai.choose_move(game.state)

        self.assertIsNotNone(chosen_move)
        assert chosen_move is not None
        self.assertTrue(
            game.state.is_legal_move(
                chosen_move[0],
                chosen_move[1]
            )
        )

    def test_last_piece_capture(self) -> None:
        """Verify that on a full board with an empty spot it captures."""
        game = Game(9)
        self._fill_board(game, WHITE)
        game.state.board.grid[0][0] = EMPTY

        new_state = GameState(game.state.board)

        chosen_move = self.ai.choose_move(new_state)

        self.assertEqual(chosen_move, (0, 0))

    def test_pass_full_board(self) -> None:
        """Verify AI passing on a full board."""
        game = Game(9)
        self._fill_board(game, WHITE)

        new_state = GameState(game.state.board)

        chosen_move = self.ai.choose_move(new_state)

        self.assertIsNone(chosen_move)

    def test_suicide(self) -> None:
        """Verify AI passing when no legal moves exist."""
        game = Game(9)
        self._fill_board(game, WHITE)
        game.state.board.grid[0][0] = EMPTY
        game.state.board.grid[8][8] = EMPTY

        new_state = GameState(game.state.board)

        chosen_move = self.ai.choose_move(new_state)

        self.assertIsNone(chosen_move)


if __name__ == "__main__":
    unittest.main()
