"""Main app window."""

from PyQt6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QVBoxLayout,
    QWidget,
    QPushButton,
    QStackedWidget,
    QComboBox,

    QAbstractItemView,
    QHeaderView,
    QTableWidget,
    QTableWidgetItem
)
from PyQt6.QtCore import Qt, QTimer

from src.constants import BLACK, WHITE, BOARD_SIZES, PVE, PVP
from src.engine.game import Game
from src.gui.board_widget import BoardWidget
from src.ai.random_ai import RandomAI
from src.history import (
    clear_history,
    load_history,
    remove_last_match,
    save_match
)


class MainWindow(QMainWindow):
    """Main window of the app and game status."""

    def __init__(self):
        """Initialize the game engine and the UI."""

        super().__init__()
        self.setWindowTitle("Go Game")
        self.resize(750, 550)

        self.game = Game()
        self.game_mode = PVP
        self.human_colour = BLACK
        self.game_recorded = False

        self.ai = RandomAI()
        self.ai_timer = QTimer(self)
        self.ai_timer.setSingleShot(True)
        self.ai_timer.timeout.connect(self._play_ai_move)

        self.stack = QStackedWidget()
        self.setCentralWidget(self.stack)

        self.menu_page = self._build_menu_page()
        self.game_page = self._build_game_page()
        self.mode_page = self._build_mode_page()
        self.setup_page = self._build_setup_page()
        self.starter_page = self._build_starter_page()
        self.history_page = self._build_history_page()
        
        self.stack.addWidget(self.menu_page)
        self.stack.addWidget(self.game_page)
        self.stack.addWidget(self.mode_page)
        self.stack.addWidget(self.setup_page)
        self.stack.addWidget(self.starter_page)
        self.stack.addWidget(self.history_page)

        self.stack.setCurrentWidget(self.menu_page)

    def _default_menu(self) -> tuple[QWidget, QVBoxLayout]:
        """Create a default page and layout used in menus."""
        
        page = QWidget()
        layout = QVBoxLayout(page)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.setSpacing(15)

        return page, layout

    def _build_menu_page(self) -> QWidget:
        """Create the main menu screen."""

        page, layout = self._default_menu()

        title = QLabel("Go")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        font = title.font()
        font.setPointSize(28)
        font.setBold(True)
        title.setFont(font)

        play_button = QPushButton("Play")
        play_button.clicked.connect(
            lambda: self.stack.setCurrentWidget(self.mode_page)
        )

        history_button = QPushButton("Game History")
        history_button.clicked.connect(self._open_history)

        settings_button = QPushButton("Settings")
        settings_button.clicked.connect(self._open_settings)

        layout.addWidget(title)
        layout.addWidget(play_button)
        layout.addWidget(history_button)
        layout.addWidget(settings_button)
        return page

    def _build_mode_page(self) -> QWidget:
        """Create Game Mode Selection"""
        
        page, layout = self._default_menu()

        mode_label = QLabel("Select Game Mode:")
        mode_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        pvp_button = QPushButton("Human vs Human")
        pvp_button.clicked.connect(lambda: self._select_mode(PVP))

        pve_button = QPushButton("Human vs AI")
        pve_button.clicked.connect(lambda: self._select_mode(PVE))

        back_button = QPushButton("Back")
        back_button.clicked.connect(self._return_to_menu)

        layout.addWidget(mode_label)
        layout.addWidget(pvp_button)
        layout.addWidget(pve_button)
        layout.addWidget(back_button)
        return page

    def _build_setup_page(self) -> QWidget:
        """Create the board size screen."""

        page, layout = self._default_menu()

        size_label = QLabel("Select Board Size:")
        size_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.size_selector = QComboBox()
        for size in BOARD_SIZES:
            self.size_selector.addItem(f"{size} x {size}", size)

        continue_button = QPushButton("Continue")
        continue_button.clicked.connect(self._handle_setup_continue)

        back_button = QPushButton("Back")
        back_button.clicked.connect(
            lambda: self.stack.setCurrentWidget(self.mode_page)
        )

        layout.addWidget(size_label)
        layout.addWidget(self.size_selector)
        layout.addWidget(continue_button)
        layout.addWidget(back_button)
        return page

    def _build_starter_page(self) -> QWidget:
        """Create the "who starts" page for PVE."""

        page, layout = self._default_menu()

        starter_label = QLabel("Choose Who Starts:")
        starter_label.setAlignment(Qt.AlignmentFlag.AlignCenter)

        human_button = QPushButton("Human")
        human_button.clicked.connect(lambda: self._select_starter(BLACK))

        ai_button = QPushButton("AI")
        ai_button.clicked.connect(lambda: self._select_starter(WHITE))

        back_button = QPushButton("Back")
        back_button.clicked.connect(
            lambda: self.stack.setCurrentWidget(self.setup_page)
        )

        layout.addWidget(starter_label)
        layout.addWidget(human_button)
        layout.addWidget(ai_button)
        layout.addWidget(back_button)
        return page

    def _build_game_page(self) -> QWidget:
        """Create the game screen with the board."""

        page = QWidget()
        main_layout = QHBoxLayout(page)

        self.board_widget = BoardWidget(self.game.state)
        self.board_widget.intersection_clicked.connect(
            self._handle_intersection_click
        )
        main_layout.addWidget(self.board_widget, stretch=3)

        side_panel = QVBoxLayout()
        self.turn_label = QLabel()
        self.captures_label = QLabel()
        self.score_label = QLabel()

        side_panel.addWidget(self.turn_label)
        side_panel.addWidget(self.captures_label)
        side_panel.addWidget(self.score_label)
        side_panel.addSpacing(15)

        self.pass_button = QPushButton("Pass")
        self.pass_button.clicked.connect(self._handle_pass)
        side_panel.addWidget(self.pass_button)
        
        self.undo_button = QPushButton("Undo")
        self.undo_button.clicked.connect(self._handle_undo)
        side_panel.addWidget(self.undo_button)
        
        side_panel.addStretch()

        self.menu_button = QPushButton("Main Menu")
        self.menu_button.clicked.connect(self._return_to_menu)
        side_panel.addWidget(self.menu_button)

        main_layout.addLayout(side_panel, stretch=1)
        return page


    def _build_history_page(self) -> QWidget:
        """Create the history screen."""

        page, layout = self._default_menu()

        title = QLabel("Game History")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)

        self.history_table = QTableWidget(0, 7)
        self.history_table.setHorizontalHeaderLabels(
            ["Date", "Mode", "Size", "Black", "White", "Winner", "Moves"]
        )
        self.history_table.setEditTriggers(
            QAbstractItemView.EditTrigger.NoEditTriggers
        )
        self.history_table.horizontalHeader().setSectionResizeMode(
            QHeaderView.ResizeMode.Stretch
        )

        clear_button = QPushButton("Clear History")
        clear_button.clicked.connect(self._handle_clear_history)

        back_button = QPushButton("Back")
        back_button.clicked.connect(self._return_to_menu)

        layout.addWidget(title)
        layout.addWidget(self.history_table)
        layout.addWidget(clear_button)
        layout.addWidget(back_button)
        return page
        

    def _refresh_labels(self):
        """Synchronize the sidebar."""

        player = (
            "Black" if self.game.state.current_player == BLACK else "White"
        )
        black_caps = self.game.state.captures[BLACK]
        white_caps = self.game.state.captures[WHITE]

        self.captures_label.setText(
            f"Captures - Black: {black_caps} | White: {white_caps}"
        )

        min_history = (
            2 if (self.game_mode == PVE and self.human_colour == WHITE) else 1
        )
        self.undo_button.setEnabled(len(self.game.history) > min_history)

        if self.game.is_game_over():
            self.turn_label.setText("Status: Game Over")
            self.pass_button.setEnabled(False)

            scores = self.game.calculate_score()
            black_score = scores[BLACK]
            white_score = scores[WHITE]
            winner = "Black" if black_score > white_score else "White"
            self.score_label.setText(
                f"Final Score:\n"
                f"Black: {black_score:.1f}\n"
                f"White: {white_score:.1f}\n"
                f"Winner: {winner}"
            )

            if not self.game_recorded:
                mode_name = "PVP" if self.game_mode == PVP else "PVE"
                save_match(
                    mode = mode_name,
                    board_size = self.game.state.board.size,
                    black_score = black_score,
                    white_score = white_score,
                    winner = winner,
                    moves = len(self.game.history) -1
                )
                self.game_recorded = True
            return

        self.score_label.setText("")

        if self._is_ai_turn():
            self.turn_label.setText(f"Turn: {player} (AI is thinking...)")
            self.pass_button.setEnabled(False)
            return

        self.turn_label.setText(f"Turn: {player}")
        self.pass_button.setEnabled(True)

    def _handle_intersection_click(self, row: int, col: int):
        """Attempt to place stone on click."""

        if self._is_ai_turn():
            return

        try:
            self.game.play_move(row, col)
        except (ValueError, RuntimeError):
            return

        self.board_widget.update_state(self.game.state)
        self._refresh_labels()

        if self._is_ai_turn():
            self.ai_timer.start(300)

    def _handle_pass(self):
        """Attempt to pass the turn."""

        try:
            self.game.pass_turn()
        except RuntimeError:
            return

        self.board_widget.update_state(self.game.state)
        self._refresh_labels()

        if self._is_ai_turn():
            self.ai_timer.start(300)

    def _handle_undo(self):
        """Attempt to undo last move."""

        self.ai_timer.stop()
        was_game_over = self.game.is_game_over()

        if self.game_mode == PVP:
            if not self.game.undo():
                return
        else:
            if self.game.state.current_player != self.human_colour:
                if not self.game.undo():
                    return
            else:
                if len(self.game.history) <= 2 and self.human_colour == WHITE:
                    return
                self.game.undo()
                self.game.undo()

        if was_game_over and not self.game.is_game_over() and self.game_recorded:
            remove_last_match()
            self.game_recorded = False

        self.board_widget.update_state(self.game.state)
        self._refresh_labels()

    def _start_game(self):
        """Start a new game."""

        self.ai_timer.stop()
        self.game_recorded = False

        board_size = self.size_selector.currentData()
        self.game = Game(board_size)
        self.board_widget.update_state(self.game.state)
        self._refresh_labels()
        self.stack.setCurrentWidget(self.game_page)

        if self._is_ai_turn():
            self.ai_timer.start(300)

    def _return_to_menu(self):
        """Switch to menu screen."""

        self.ai_timer.stop()

        self.stack.setCurrentWidget(self.menu_page)

    def _open_settings(self):
        """I'll do it someday."""

        pass

    def _select_mode(self, mode: int):
        """Store selected mode and move on."""

        self.game_mode = mode
        self.stack.setCurrentWidget(self.setup_page)

    def _handle_setup_continue(self):
        """Handle choosing who starts if needed."""

        if self.game_mode == PVE:
            self.stack.setCurrentWidget(self.starter_page)
            return

        self._start_game()

    def _select_starter(self, human_colour: int):
        """Store human colour for PVE."""

        self.human_colour = human_colour
        self._start_game()


    def _is_ai_turn(self) -> bool:
        """Check whether the AI should make its move."""

        return (
            self.game_mode == PVE
            and not self.game.is_game_over()
            and self.game.state.current_player != self.human_colour
        )

    def _play_ai_move(self):
        """Lets the AI play its move."""

        if self.stack.currentWidget() != self.game_page:
            return
        if not self._is_ai_turn():
            return

        ai_move = self.ai.choose_move(self.game.state)
        if ai_move is None:
            self.game.pass_turn()
        else:
            target_row, target_col = ai_move
            self.game.play_move(target_row, target_col)

        self.board_widget.update_state(self.game.state)
        self._refresh_labels()


    def _open_history(self):
        """Populate the game history screen."""

        matches = list(reversed(load_history()))
        self.history_table.setRowCount(len(matches))

        for row_index, match in enumerate(matches):
            size = match["board_size"]
            values = [
                match["date"],
                match["mode"],
                f"{size} x {size}",
                f"{match['black_score']:.1f}",
                f"{match['white_score']:.1f}",
                match["winner"],
                str(match["moves"])
            ]
            for col_index, value in enumerate(values):
                self.history_table.setItem(
                    row_index, col_index, QTableWidgetItem(value)
                )

        self.stack.setCurrentWidget(self.history_page)


    def _handle_clear_history(self):
        """Clear saved history."""

        clear_history()
        self.history_table.setRowCount(0)