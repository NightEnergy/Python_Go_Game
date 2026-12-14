"""Main app window."""

from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QVBoxLayout,
    QWidget,
    QPushButton
)

from src.constants import BLACK, WHITE
from src.engine.game import Game
from src.gui.board_widget import BoardWidget


class MainWindow(QMainWindow):
    """Main window of the app and game status."""

    def __init__(self):
        """Initialize the game engine and the UI."""

        super().__init__()
        self.setWindowTitle("Go Game")
        self.resize(750, 550)

        self.game = Game()

        central = QWidget()
        self.setCentralWidget(central)
        main_layout = QHBoxLayout(central)

        self.board_widget = BoardWidget(self.game.state)
        self.board_widget.intersection_clicked.connect(
            self._handle_intersection_click
        )
        main_layout.addWidget(self.board_widget, stretch=3)

        side_panel = QVBoxLayout()
        self.turn_label = QLabel()
        self.captures_label = QLabel()
        side_panel.addWidget(self.turn_label)
        side_panel.addWidget(self.captures_label)
        self.pass_button = QPushButton("Pass")
        self.pass_button.clicked.connect(self._handle_pass)
        side_panel.addWidget(self.pass_button)
        self.undo_button = QPushButton("Undo")
        self.undo_button.clicked.connect(self._handle_undo)
        side_panel.addWidget(self.undo_button)
        side_panel.addStretch()

        main_layout.addLayout(side_panel, stretch=1)
        self._refresh_labels()

    def _refresh_labels(self):
        """Synchronize the sidebar."""

        player = (
            "Black" if self.game.state.current_player == BLACK else "White"
        )
        black_caps = self.game.state.captures[BLACK]
        white_caps = self.game.state.captures[WHITE]

        self.turn_label.setText(f"Turn: {player}")
        self.captures_label.setText(
            f"Captures - Black: {black_caps} | White {white_caps}"
        )

        if self.game.is_game_over():
            self.turn_label.setText("Status: Game Over")
            self.pass_button.setEnabled(False)
            return
        self.pass_button.setEnabled(True)

        self.undo_button.setEnabled(False)
        if self.game.history_exists():
            self.undo_button.setEnabled(True)

    def _handle_intersection_click(self, row: int, col: int):
        """Attempt to place stone on click."""

        try:
            self.game.play_move(row, col)
        except (ValueError, RuntimeError):
            return

        self.board_widget.update_state(self.game.state)
        self._refresh_labels()

    def _handle_pass(self):
        """Attempt to pass the turn."""

        try:
            self.game.pass_turn()
        except RuntimeError:
            return

        self.board_widget.update_state(self.game.state)
        self._refresh_labels()

    def _handle_undo(self):
        """Attempt to undo last move."""

        if not self.game.undo():
            return

        self.board_widget.update_state(self.game.state)
        self._refresh_labels()