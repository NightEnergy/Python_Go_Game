"""Random AI opponent."""

import random
from typing import Optional

from src.engine.game_state import GameState


class RandomAI:
    """Selects a random legal move and plays it."""

    def choose_move(self, state: GameState) -> Optional[tuple[int, int]]:
        """Return a random legal move."""
        board_size = state.board.size
        legal_moves: list[tuple[int, int]] = []

        for row in range(board_size):
            for col in range(board_size):
                if state.is_legal_move(row, col):
                    legal_moves.append((row, col))

        if not legal_moves:
            return None

        return random.choice(legal_moves)
