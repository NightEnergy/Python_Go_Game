"""Custom Qt widget for rendering the board."""

from typing import Optional

from PyQt6.QtWidgets import QWidget
from PyQt6.QtCore import (
    QPointF,
    QRectF,
    Qt,
    pyqtSignal,
    QEvent
)
from PyQt6.QtGui import (
    QBrush,
    QColor,
    QPainter,
    QPaintEvent,
    QPen,
    QMouseEvent,
    QFont
)

from src.engine.game_state import GameState
from src.constants import (
    BLACK, EMPTY, WHITE, 
    BOARD_MARGIN_FACTOR,
    COLUMN_LABELS
)
from src.settings import BOARD_THEMES, DEFAULT_SETTINGS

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

        self.settings = dict(DEFAULT_SETTINGS)
        self.current_theme = BOARD_THEMES[str(self.settings["theme"])]
        
        self.hover_position: Optional[tuple[int, int]] = None
        self.setMouseTracking(True)

    def _board_geometry(self) -> tuple[float, float, float]:
        """Return grid origin and spacing."""

        board_size = self.state.board.size
        side = float(min(self.width(), self.height()))
        cell_size = side / (board_size - 1 + 2 * BOARD_MARGIN_FACTOR)
        padding = cell_size * BOARD_MARGIN_FACTOR

        origin_x = (self.width() - side) / 2 + padding
        origin_y = (self.height() - side) / 2 + padding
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
        padding = cell_size * BOARD_MARGIN_FACTOR
        game_over = self.state.is_game_over()

        board_rect = QRectF(
            origin_x - padding,
            origin_y - padding,
            grid_span + 2 * padding,
            grid_span + 2 * padding
        )
        painter.fillRect(board_rect, QColor(self.current_theme["board"]))
        painter.setPen(QPen(QColor(self.current_theme["border"]), 3))
        painter.drawRect(board_rect.adjusted(1.5, 1.5, -1.5, -1.5))

        # grid lines
        painter.setPen(QPen(QColor(self.current_theme["grid"]), 1.5))
        for i in range(board_size):
            start_h = self._grid_to_pixel(i, 0)
            end_h = self._grid_to_pixel(i, board_size - 1)
            painter.drawLine(QPointF(*start_h), QPointF(*end_h))

            start_v = self._grid_to_pixel(0, i)
            end_v = self._grid_to_pixel(board_size - 1, i)
            painter.drawLine(QPointF(*start_v), QPointF(*end_v))

        if self.settings.get("show_coordinates", True):
            self._draw_coordinates(
                painter, origin_x, origin_y, cell_size, board_size
            )

        # handicap spots
        if self.settings.get("show_star_points", True):
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QBrush(QColor(self.current_theme["star"])))
            dot_radius = max(3.0, cell_size * 0.1)
            for row, col in self._star_points():
                px, py = self._grid_to_pixel(row, col)
                painter.drawEllipse(QPointF(px, py), dot_radius, dot_radius)

        # legal moves
        if self.settings.get("show_legal_moves", False) and not game_over:
            hint_fill = QColor(self.current_theme["white_stone"])
            hint_fill.setAlpha(145)
            hint_border = QColor(self.current_theme["grid"])
            hint_border.setAlpha(95)
            painter.setPen(QPen(hint_border, 0.8))
            painter.setBrush(QBrush(hint_fill))
            hint_radius = max(3.5, cell_size * 0.15)
            for row in range(board_size):
                for col in range(board_size):
                    if self.state.is_legal_move(row, col):
                        px, py = self._grid_to_pixel(row, col)
                        painter.drawEllipse(
                            QPointF(px, py), hint_radius, hint_radius
                        )

        # territory
        if self.settings.get("show_territory", True) and game_over:
            marker_size = cell_size * 0.5
            half_marker = marker_size / 2
            territory_map = self._compute_territory_map()
            for (row, col), owner in territory_map.items():
                px, py = self._grid_to_pixel(row, col)
                marker_rect = QRectF(
                    px - half_marker,
                    py - half_marker,
                    marker_size,
                    marker_size
                )
                if owner == BLACK:
                    fill_color = QColor(self.current_theme["black_stone"])
                    fill_color.setAlpha(145)
                    painter.setPen(Qt.PenStyle.NoPen)
                    painter.setBrush(QBrush(fill_color))
                else:
                    fill_color = QColor(self.current_theme["white_stone"])
                    fill_color.setAlpha(145)
                    border_color = QColor(self.current_theme["grid"])
                    border_color.setAlpha(95)
                    painter.setPen(QPen(border_color, 1))
                    painter.setBrush(QBrush(fill_color))
                painter.drawRect(marker_rect)

        # preview stone
        stone_radius = cell_size * 0.45
        if (
            self.settings.get("show_hover_preview", True)
            and not game_over
            and self.hover_position is not None
        ):
            hrow, hcol = self.hover_position
            if self.state.is_legal_move(hrow, hcol):
                px, py = self._grid_to_pixel(hrow, hcol)
                if self.state.current_player == BLACK:
                    preview_color = QColor(self.current_theme["black_stone"])
                else:
                    preview_color = QColor(self.current_theme["white_stone"])
                preview_color.setAlpha(115)
                painter.setPen(Qt.PenStyle.NoPen)
                painter.setBrush(QBrush(preview_color))
                painter.drawEllipse(
                    QPointF(px, py), stone_radius, stone_radius
                )

        # stones
        last_move = getattr(self.state, "last_move", None)
        show_last_move = bool(self.settings.get("show_last_move", True))
        black_fill = QColor(self.current_theme["black_stone"])
        black_outline = black_fill.lighter(165)
        white_fill = QColor(self.current_theme["white_stone"])
        white_outline = white_fill.darker(165)

        for row in range(board_size):
            for col in range(board_size):
                cell = self.state.board.grid[row][col]
                if cell == EMPTY:
                    continue

                px, py = self._grid_to_pixel(row, col)
                if cell == BLACK:
                    painter.setPen(QPen(black_outline, 1))
                    painter.setBrush(QBrush(black_fill))
                else:
                    painter.setPen(QPen(white_outline, 1))
                    painter.setBrush(QBrush(white_fill))

                painter.drawEllipse(QPointF(px, py), stone_radius, stone_radius)

                if last_move == (row, col) and show_last_move:
                    painter.setPen(QPen(QColor(72, 209, 204), 2))
                    painter.setBrush(Qt.BrushStyle.NoBrush)
                    painter.drawEllipse(
                        QPointF(px, py),
                        stone_radius * 0.4,
                        stone_radius * 0.4
                    )

    def apply_settings(self, settings: dict[str, object]):
        """Update visual settings."""

        self.settings = dict(settings)
        theme_key = str(self.settings.get("theme", "classic_wood"))
        self.current_theme = BOARD_THEMES.get(
            theme_key, BOARD_THEMES["classic_wood"]
        )
        self.update()

    def _explore_territory_region(
        self,
        row: int,
        col: int,
        visited: set[tuple[int, int]],
        borders: set[int],
        region: list[tuple[int, int]]
    ):
        """Recursively collect connected empty cells and border."""

        board = self.state.board
        if not (0 <= row < board.size and 0 <= col < board.size):
            return

        cell = board.grid[row][col]
        if cell in (BLACK, WHITE):
            borders.add(cell)
            return

        if (row, col) in visited:
            return

        visited.add((row, col))
        region.append((row, col))
        for delta_row, delta_col in ((-1, 0), (1, 0), (0, -1), (0, 1)):
            self._explore_territory_region(
                row + delta_row, col + delta_col, visited, borders, region
            )

    def _compute_territory_map(self) -> dict[tuple[int, int], int]:
        """Map of each player's territory."""

        board = self.state.board
        visited: set[tuple[int, int]] = set()
        territory_map: dict[tuple[int, int], int] = {}

        for row in range(board.size):
            for col in range(board.size):
                if board.grid[row][col] != EMPTY or (row, col) in visited:
                    continue

                borders: set[int] = set()
                region: list[tuple[int, int]] = []
                self._explore_territory_region(
                    row, col, visited, borders, region
                )

                if borders == {BLACK}:
                    owner = BLACK
                elif borders == {WHITE}:
                    owner = WHITE
                else:
                    continue

                for cell_position in region:
                    territory_map[cell_position] = owner

        return territory_map

    def mouseMoveEvent(self, event: QMouseEvent):
        """Track the hovered position."""

        position = event.position()
        new_hover = self._pixel_to_grid(position.x(), position.y())
        if new_hover != self.hover_position:
            self.hover_position = new_hover
            if self.settings.get("show_hover_preview", True):
                self.update()

    def leaveEvent(self, event: Optional[QEvent]):
        """Clear hover preview."""

        if self.hover_position is not None:
            self.hover_position = None
            self.update()

    def _draw_coordinates(
        self,
        painter: QPainter,
        origin_x: float,
        origin_y: float,
        cell_size: float,
        board_size: int
    ):
        """Draw column letters and row numbers."""

        grid_span = (board_size - 1) * cell_size
        offset = cell_size * 0.85
        label_box = cell_size * 0.7

        font = QFont()
        font.setPointSize(max(7, int(cell_size * 0.3)))
        painter.setFont(font)
        painter.setPen(QPen(QColor(self.current_theme["coord"])))

        for index in range(board_size):
            column_text = COLUMN_LABELS[index]
            column_x = origin_x + index * cell_size
            for label_y in (origin_y - offset, origin_y + grid_span + offset):
                text_rect = QRectF(
                    column_x - label_box / 2,
                    label_y - label_box / 2,
                    label_box,
                    label_box
                )
                painter.drawText(
                    text_rect, Qt.AlignmentFlag.AlignCenter, column_text
                )

            row_text = str(board_size - index)
            row_y = origin_y + index * cell_size
            for label_x in (origin_x - offset, origin_x + grid_span + offset):
                text_rect = QRectF(
                    label_x - label_box / 2,
                    row_y - label_box / 2,
                    label_box,
                    label_box
                )
                painter.drawText(
                    text_rect, Qt.AlignmentFlag.AlignCenter, row_text
                )
