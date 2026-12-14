"""Description of the game and its functions."""

from src.constants import EMPTY, BLACK, WHITE, DEFAULT_BOARD_SIZE
from src.engine.board import Board
from src.engine.game_state import GameState


class Game:
    """A class to represent the current game."""

    def __init__(self, board_size: int = DEFAULT_BOARD_SIZE):
        """Initialize the game on an empty board."""

        board = Board(board_size)
        self.state = GameState(board)
        self.history = [self.state]

    def is_game_over(self) -> bool:
        """Check if the game is over."""

        return self.state.consecutive_passes >= 2

    def play_move(self, row: int, col: int) -> None:
        """Play a move."""

        if self.is_game_over():
            raise RuntimeError("Played move after the game is over.")
        self.state = self.state.apply_move(row, col)
        self.history.append(self.state)

    def pass_turn(self) -> None:
        """Pass the turn."""

        if self.is_game_over():
            raise RuntimeError("Passed after the game is over.")
        self.state = self.state.apply_pass()
        self.history.append(self.state)

    def undo(self) -> bool:
        """Undo the last move/pass."""

        if len(self.history) > 1:
            self.history.pop()
            self.state = self.history[-1]
            return True
        return False

    def history_exists(self) -> bool:
        """Check if we have more than 1 state in history."""

        return len(self.history) > 1
