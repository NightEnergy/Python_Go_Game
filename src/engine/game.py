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
        self.redo_stack: list[GameState] = []

    def is_game_over(self) -> bool:
        """Check if the game is over."""

        return self.state.is_game_over()

    def play_move(self, row: int, col: int) -> None:
        """Play a move."""

        if self.is_game_over():
            raise RuntimeError("Played move after the game is over.")
        self.state = self.state.apply_move(row, col)
        self.history.append(self.state)
        self.redo_stack.clear()

    def pass_turn(self) -> None:
        """Pass the turn."""

        if self.is_game_over():
            raise RuntimeError("Passed after the game is over.")
        self.state = self.state.apply_pass()
        self.history.append(self.state)
        self.redo_stack.clear()

    def undo(self) -> bool:
        """Undo the last move/pass."""

        if len(self.history) > 1:
            undone_state = self.history.pop()
            self.redo_stack.append(undone_state)
            self.state = self.history[-1]
            return True
        return False

    def redo(self) -> bool:
        """Redo the last undone move/pass."""

        if not self.redo_stack:
            return False
        next_state = self.redo_stack.pop()
        self.history.append(next_state)
        self.state = next_state
        return True

    def history_exists(self) -> bool:
        """Check if we have more than 1 state in history."""

        return len(self.history) > 1

    def can_redo(self) -> bool:
        """Check if there is a state to redo."""

        return len(self.redo_stack) > 0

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

    def to_dict(self) -> dict[str, object]:
        """Serialize the game."""

        return {
            "board_size": self.state.board.size,
            "history": [state.to_dict() for state in self.history],
            "redo_stack": [state.to_dict() for state in self.redo_stack]
        }

    @classmethod
    def from_dict(cls, data: dict[str, object]) -> "Game":
        """Rebuild a game from serialized."""

        raw_history = data["history"]
        raw_redo = data.get("redo_stack", [])
        if not raw_history:
            raise ValueError("Saved history can't be empty.")

        seen_boards: set[tuple[tuple[int, ...], ...]] = set()
        history: list[GameState] = []
        for state_data in raw_history:
            board_grid = state_data["board"]["grid"]
            seen_boards.add(
                tuple(tuple(int(cell) for cell in row) for row in board_grid)
            )
            history.append(
                GameState.from_dict(
                    state_data, previous_boards=seen_boards.copy()
                )
            )

        redo_top_down: list[GameState] = []
        for state_data in reversed(raw_redo):
            board_grid = state_data["board"]["grid"]
            seen_boards.add(
                tuple(tuple(int(cell) for cell in row) for row in board_grid)
            )
            redo_top_down.append(
                GameState.from_dict(
                    state_data, previous_boards=seen_boards.copy()
                )
            )

        board_size = int(data["board_size"])
        game = cls(board_size)
        if history[-1].board.size != board_size:
            raise ValueError("Saved board size mismatch.")

        game.history = history
        game.redo_stack = list(reversed(redo_top_down))
        game.state = game.history[-1]
        return game