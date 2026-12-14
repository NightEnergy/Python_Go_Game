"""Custom Qt widget for rendering the board."""

from typing import Optional

from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import QPointF, QRectF, Qt, pyqtSignal
from PyQt6.QtGui import QBrush, QColor, QPainter, QPaintEvent, QPen, QMouseEvent

from src.engine.game_state import GameState
from src.constants import BLACK, EMPTY, WHITE


class BoardWidget(QWidget):
    """Widget responsible for drawing the board."""
    
    intersection_clicked = pyqtSignal(int, int)

    def __init__(
            self,
            state: GameState,
            parent: Optional[QWidget] = None,) -> None:
        """Initialize the board widget."""

        super().__init__(parent)
        self.state = state
        self.setMinimumSize(500, 500)

    def _board_geometry(self) -> tuple[float, float, float]:
        """Return grid origin and spacing."""

        board_size = self.state.board.size
        side = float(min(self.width(), self.height()))
        cell_size = side / (board_size + 1)

        origin_x = (self.width() - side) / 2 + cell_size
        origin_y = (self.height() - side) / 2 + cell_size
        return origin_x, origin_y, cell_size

    def _grid_to_pixel(self, row: int, col: int) -> tuple[float, float]:
        """Convert a position to screen coordinates."""

        origin_x, origin_y, cell_size = self._board_geometry()
        x = origin_x + col * cell_size
        y = origin_y + row * cell_size
        return x, y

    def _pixel_to_grid(self, x: float, y:float) -> Optional[tuple[int, int]]:
        """Convert coordinates to postition."""

        board_size = self.state.board.size
        origin_x, origin_y, cell_size = self._board_geometry()

        col = round((x - origin_x) / cell_size)
        row = round((y - origin_y) / cell_size)

        if not (0 <= row < board_size and 0 <= col < board_size):
            return None

        snap_x, snap_y = self._grid_to_pixel(row, col)
        distance = ((x - snap_x) ** 2 + (y - snap_y) ** 2) ** 0.5
        if distance > cell_size * 0.45:
            return None

        return row, col

    def _star_points(self) -> list[tuple[int, int]]:
        """Return handicap stone coordinates."""

        size = self.state.board.size
        if size == 9:
            return [(2, 2), (2, 6), (4, 4), (6, 2), (6, 6)]
        if size == 13:
            return [(3, 3), (3, 9), (6, 6), (9, 3), (9, 9)]
        if size == 19:
            return [(3, 3), 
                    (3, 9), 
                    (3, 15), 
                    (9, 3), 
                    (9, 9), 
                    (9, 15), 
                    (15, 3), 
                    (15, 9), 
                    (15, 15)]
        return []

    def mousePressEvent(self, event: QMouseEvent) -> None:
        """Check when the mouse is pressed."""

        if event.button() != Qt.MouseButton.LeftButton:
            return

        pos = event.position()
        coords = self._pixel_to_grid(pos.x(), pos.y())
        if coords is not None:
            self.intersection_clicked.emit(*coords)

    def update_state(self, state: GameState) -> None:
        """Replace the current game state."""

        self.state = state
        self.update()

    def paintEvent(self, event: QPaintEvent) -> None:
        """Draw the board."""

        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)

        board_size = self.state.board.size
        origin_x, origin_y, cell_size = self._board_geometry()
        grid_span = (board_size - 1) * cell_size

        board_rect = QRectF(
            origin_x - cell_size,
            origin_y - cell_size,
            grid_span + 2 *  cell_size,
            grid_span + 2 *  cell_size
        )
        painter.fillRect(board_rect, QColor(139, 69, 19))

        # grid lines
        painter.setPen(QPen(Qt.GlobalColor.black, 1.5))
        for i in range(board_size):
            start_h = self._grid_to_pixel(i, 0)
            end_h = self._grid_to_pixel(i, board_size - 1)
            painter.drawLine(QPointF(*start_h), QPointF(*end_h))

            start_v = self._grid_to_pixel(0, i)
            end_v = self._grid_to_pixel(board_size - 1, i)
            painter.drawLine(QPointF(*start_v), QPointF(*end_v))

        # handicap spots
        painter.setPen(Qt.PenStyle.NoPen)
        painter.setBrush(QBrush(Qt.GlobalColor.black))
        dot_radius = max(3.0, cell_size * 0.1)
        for row, col in self._star_points():
            px, py = self._grid_to_pixel(row, col)
            painter.drawEllipse(QPointF(px, py), dot_radius, dot_radius)

        # legal moves
        painter.setBrush(QBrush(QColor(255, 255, 255)))
        hint_radius = max(3.5, cell_size * 0.15)
        for row in range(board_size):
            for col in range(board_size):
                if self.state.is_legal_move(row, col):
                    px, py = self._grid_to_pixel(row, col)
                    painter.drawEllipse(
                        QPointF(px, py), hint_radius, hint_radius
                    )

        # stones
        stone_radius = cell_size * 0.45
        last_move = getattr(self.state, "last_move", None)

        for row in range(board_size):
            for col in range(board_size):
                cell = self.state.board.grid[row][col]
                if cell == EMPTY:
                    continue

                px, py = self._grid_to_pixel(row, col)
                if cell == BLACK:
                    painter.setPen(QPen(QColor(27, 27, 27), 1))
                    painter.setBrush(QBrush(QColor(51, 51, 51)))
                else:
                    painter.setPen(QPen(QColor(175, 175, 175), 1))
                    painter.setBrush(QBrush(QColor(245, 245, 245)))

                painter.drawEllipse(QPointF(px, py), stone_radius, stone_radius)

                if last_move == (row, col):
                    painter.setPen(QPen(QColor(72, 209, 204), 2))
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawEllipse(
                        QPointF(px, py),
                        stone_radius * 0.4,
                        stone_radius * 0.4
                    )
