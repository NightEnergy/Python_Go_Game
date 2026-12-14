"""Description of the game and its functions."""

from src.constants import (
    EMPTY, 
    BLACK,
    WHITE, 
    DEFAULT_BOARD_SIZE, 
    DEFAULT_KOMI
)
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


    def _explore_territory(
            self,
            row: int,
            col: int,
            visited: set[tuple[int, int]],
            borders: set[int]
    ) -> int:
        """Recursively count connected empty cells."""

        board = self.state.board
        if not (0 <= row < board.size and 0 <= col < board.size):
            return 0

        cell = board.grid[row][col]
        if cell in (BLACK, WHITE):
            borders.add(cell)
            return 0

        if (row, col) in visited:
            return 0

        visited.add((row, col))
        count = 1
        for dr, dc in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            count += self._explore_territory(
                row + dr, col + dc, visited, borders
            )
        return count
    
    def calculate_score(self, komi: float = DEFAULT_KOMI) -> dict[int, float]:
        """Calculate final score."""

        board = self.state.board
        visited = set()
        territory = {BLACK: 0, WHITE: 0}

        for row in range(board.size):
            for col in range(board.size):
                if board.grid[row][col] != EMPTY or (row, col) in visited:
                    continue

                borders = set()
                region_size = self._explore_territory(
                    row, col, visited, borders
                )

                if borders == {BLACK}:
                    territory[BLACK] += region_size
                elif borders == {WHITE}:
                    territory[WHITE] += region_size

        return {
            BLACK: float(territory[BLACK] + self.state.captures[BLACK]),
            WHITE: float(territory[WHITE] + self.state.captures[WHITE]) + komi
        }
