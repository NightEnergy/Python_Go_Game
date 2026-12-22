"""Game state snapshot and Go move validation rules."""

from typing import Optional

from src.constants import BLACK, WHITE, EMPTY
from src.engine.board import Board


class GameState:
    """A class to represent a game state snapshot."""

    def __init__(self,
                 board: Board,
                 current_player: int = BLACK,
                 captures: Optional[dict[int, int]] = None,
                 consecutive_passes: int = 0,
                 last_move: Optional[tuple[int, int]] = None,
                 previous_boards: Optional[
                     set[
                         tuple[tuple[int, ...], ...]
                        ]
                    ] = None):
        """Initialize an empty game state or from another one."""

        self.board = board
        self.current_player = current_player
        if captures is None:
            self.captures = {BLACK: 0, WHITE: 0}
        else:
            self.captures = captures
        self.consecutive_passes = consecutive_passes
        self.last_move = last_move
        if previous_boards is None:
            self.previous_boards = set()
            self.previous_boards.add(self.board.comparable())
        else:
            self.previous_boards = previous_boards
        self.legal_moves = self._compute_legal_moves()

    def _next_player(self) -> int:
        """Helper to get the next player."""
        if self.current_player == BLACK:
            next_player = WHITE
        else:
            next_player = BLACK
        return next_player

    def _simulate_move(self, row: int, col: int) -> Optional[tuple[Board, int]]:
        """Test a move on a simulated copy."""

        if not self.board.within_bounds(row, col):
            return None
        if self.board.grid[row][col] != EMPTY:
            return None

        captured_count = 0        
        simulator = self.board.deep_copy()
        simulator.place_stone(row, col, self.current_player)
        opponent = self._next_player()
        
        neighbours = simulator.find_neighbours(row, col)
        for o_row, o_col in neighbours:
            if simulator.grid[o_row][o_col] != opponent:
                continue
            o_group = simulator.find_group(o_row, o_col)
            o_liberties = simulator.find_group_liberties(o_group)

            if len(o_liberties) == 0:
                for r_row, r_col in o_group:
                    simulator.remove_stone(r_row, r_col)
                    captured_count += 1

        group = simulator.find_group(row, col)
        liberties = simulator.find_group_liberties(group)
        if len(liberties) == 0:
            return None

        if simulator.comparable() in self.previous_boards:
            return None

        return simulator, captured_count

    def _compute_legal_moves(self) -> set[tuple[int, int]]:
        """Find all legal moves."""
        
        legal_moves = set()
        for r in range(self.board.size):
            for c in range(self.board.size):
                if self._simulate_move(r, c) is not None:
                    legal_moves.add((r, c))
        return legal_moves

    def is_legal_move(self, row: int, col: int) -> bool:
        """Check if a move is legal."""

        return (row, col) in self.legal_moves

    def apply_move(self, row: int, col: int) -> "GameState":
        """Apply a move to the current game state."""
        
        result = self._simulate_move(row, col)
        if result is None:
            raise ValueError("Illegal move.")

        new_board, captured_count = result

        new_captures = self.captures.copy()
        new_captures[self.current_player] += captured_count

        new_history = self.previous_boards.copy()
        new_history.add(new_board.comparable())

        next_player = self._next_player()
        
        return GameState(new_board, 
                         next_player, 
                         new_captures, 
                         consecutive_passes=0,
                         last_move=(row, col),
                         previous_boards=new_history)

    def apply_pass(self) -> "GameState":
        """Apply a pass to the current game state."""
        
        next_player = self._next_player()
        return GameState(self.board.deep_copy(),
                         next_player,
                         self.captures.copy(),
                         consecutive_passes=self.consecutive_passes + 1,
                         last_move=None,
                         previous_boards=self.previous_boards.copy())

    def is_game_over(self) -> bool:
        """Check if the game is over."""

        return self.consecutive_passes >= 2

    def to_dict(self) -> dict[str, object]:
        """Serialize the game state."""

        return {
            "board": {
                "size": self.board.size,
                "grid": [row[:] for row in self.board.grid]
            },
            "current_player": self.current_player,
            "captures": {
                str(BLACK): self.captures[BLACK],
                str(WHITE): self.captures[WHITE]
            },
            "consecutive_passes": self.consecutive_passes,
            "last_move": (
                list(self.last_move) 
                if self.last_move is not None 
                else None
            )
        }

    @classmethod
    def from_dict(
        cls,
        data: dict[str, object],
        previous_boards: Optional[set[tuple[tuple[int, ...], ...]]] = None
    ) -> "GameState":
        """Rebuild a game state from serialized."""

        board_data = data["board"]
        if not isinstance(board_data, dict):
            raise ValueError("Invalid board data.")

        size = int(board_data["size"])
        raw_grid = board_data["grid"]
        if (len(raw_grid) != size 
            or any(len(row) != size for row in raw_grid)):
            raise ValueError("Grid dimensions don't match board size.")

        board = Board(size)
        parsed_grid = [[int(cell) for cell in row] for row in raw_grid]
        if any(
            cell not in (EMPTY, BLACK, WHITE)
            for row in parsed_grid
            for cell in row
        ):
            raise ValueError("Invalid cell value.")
        board.grid = parsed_grid

        current_player = int(data["current_player"])
        if current_player not in (BLACK, WHITE):
            raise ValueError("Invalid current player.")

        consecutive_passes = int(data["consecutive_passes"])
        if consecutive_passes < 0:
            raise ValueError("Invalid consecutive passes.")

        raw_captures = data["captures"]
        captures = {
            BLACK: int(raw_captures[str(BLACK)]),
            WHITE: int(raw_captures[str(WHITE)])
        }

        raw_last_move = data.get("last_move")
        last_move = (
            (int(raw_last_move[0]), int(raw_last_move[1]))
            if raw_last_move is not None
            else None
        )

        return cls(
            board=board,
            current_player=current_player,
            captures=captures,
            consecutive_passes=consecutive_passes,
            last_move=last_move,
            previous_boards=previous_boards
        )