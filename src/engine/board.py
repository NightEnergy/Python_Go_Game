"""Board grid representation and stone connectivity queries."""

from typing import Optional

from src.constants import EMPTY


class Board:
    """A class to describe the board and only the board."""

    def __init__(self, 
                 size: int, 
                 grid: Optional[list] = None):
        """Initialize empty board or from another board."""
        self.size = size
        if grid is None:
            self.grid = [[EMPTY for _ in range(size)] for _ in range(size)]
        else:
            self.grid = grid

    def within_bounds(self, 
                      row: int, 
                      col: int) -> bool:
        """Check if a position is within bounds."""
        if 0 <= row < self.size and 0 <= col < self.size:
            return True
        return False

    def place_stone(self, 
                    row: int, 
                    col: int, 
                    player: int) -> bool:
        """Place a stone on the board."""
        if self.within_bounds(row, col):
            self.grid[row][col] = player
            return True
        return False

    def remove_stone(self, 
                     row: int, 
                     col: int):
        """Remove a stone on the board."""
        self.grid[row][col] = EMPTY

    def find_neighbours(self, 
                        row: int, 
                        col: int) -> list[tuple[int, int]]:
        """Find the list of available neighbours."""
        neighbours = []
        for offset in ((-1, 0), (0, -1), (1, 0), (0, 1)):
            new_row = row + offset[0]
            new_col = col + offset[1]
            if self.within_bounds(new_row, new_col):
                neighbours.append((new_row, new_col))
        return neighbours

    def find_group(self, 
                   row: int, 
                   col: int) -> set[tuple[int, int]]:
        """Find the group of stones connected to a position"""
        visited = set()
        if self.grid[row][col] == EMPTY:
            return visited
        target_colour = self.grid[row][col]
        return self._find_group_recursive(row, col, visited, target_colour)

    def _find_group_recursive(self, 
                             row: int, 
                             col: int, 
                             visited: set[tuple], 
                             target_colour: int
                             ) -> set[tuple[int, int]]:
        """Recursively go through stone neighbours."""
        visited.add((row, col))
        for n_row, n_col in self.find_neighbours(row, col):
            if (n_row, n_col) not in visited:
                if self.grid[n_row][n_col] == target_colour:
                    visited.update(
                        self._find_group_recursive(n_row, 
                                                   n_col, 
                                                   visited,
                                                   target_colour))
        return visited

    def find_liberties(self, 
                       row: int, 
                       col: int) -> list[tuple[int, int]]:
        """Find the liberties of a position."""
        liberties = []
        neighbours = self.find_neighbours(row, col)
        for n_row, n_col in neighbours:
            if self.grid[n_row][n_col] == EMPTY:
                liberties.append((n_row, n_col))
        return liberties

    def find_group_liberties(self, 
                             group: set[tuple[int, int]]
                             ) -> set[tuple[int, int]]:
        """Find the liberties of a group."""
        liberties = set()
        for row, col in group:
            liberties.update(self.find_liberties(row, col))
        return liberties

    def deep_copy(self) -> "Board":
        """Create a copy of the board."""
        new_grid = []
        for row in self.grid:
            new_row = list(row)
            new_grid.append(new_row)
        return Board(self.size, new_grid)

    def comparable(self) -> tuple[tuple[int, ...], ...]:
        """Easier comparison."""
        return tuple(tuple(row) for row in self.grid)
