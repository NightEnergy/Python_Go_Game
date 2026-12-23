# Python Go Game

A desktop Go (Baduk / Weiqi) application built with Python and PyQt6. Supports local Human vs. Human and Human vs. AI matches on 9×9, 13×13, and 19×19 boards, with full rule enforcement, undo/redo stacks, configurable themes and visuals, match history, and persistent save/resume.

## Features

- **Game Modes**
  - Human vs. Human (PVP)
  - Human vs. AI (PVE) using a random legal-move AI (`RandomAI`), with choice of starting player (Human/Black or AI/White)
  - Selectable board sizes: `9 × 9`, `13 × 13`, and `19 × 19`
- **Rules & Scoring**
  - Stone placement, group liberty detection, and captures
  - Suicide prevention and ko rule enforcement via board-state history
  - Double-pass game end detection
  - Territory flood-fill scoring plus captures and configurable komi (including draws / *jigo* on tied scores)
- **Undo / Redo & Session Persistence**
  - Full undo and redo stacks (preserving ko history across moves and passes)
  - Active match save & resume (`saved_game.json`), with a prompt on leaving to the main menu mid-game and auto-save on window close
  - Persistent match history table (`game_history.json`) recording date, mode, board size, scores, result, and move count—automatically removing the entry if a finished game is undone
- **Settings & Visuals**
  - Persistent configuration (`settings.json`) with configurable komi (`0.0`–`100.0`, step `0.5`) and AI move delay (`0`–`2000` ms)
  - 4 board themes: Classic Wood, Light Bamboo, Warm Kaya, and Slate Dark
  - Procedural cached board textures (wood grain for wood themes, subtle speckles for Slate Dark), radial-gradient shaded stones with drop shadows, and a classic serif UI font
  - 6 visual toggles: coordinates, star points, last-move highlight, hover preview, legal-move hints, and end-of-game territory markers

## Requirements

- Python 3.9+
- PyQt6

## Installation

```bash
git clone [https://github.com/NightEnergy/Python_Go_Game.git](https://github.com/NightEnergy/Python_Go_Game.git)
cd Python_Go_Game
pip install -r requirements.txt
pip install PyQt6
```

## Running the Game

```bash
python main.py
```

- **Left-click** an empty legal intersection to place a stone.
- Use **Pass**, **Undo**, and **Redo** in the side panel during a match.
- Two consecutive passes end the game and display final scores and territory markers.
- Click **Main Menu** mid-game to **Save & Leave**, **Discard**, or **Cancel** (closing the window during an active game auto-saves automatically).

## Running Tests

```bash
python -m unittest discover -s tests -v
```

## Project Structure

```text
Python_Go_Game/
├── main.py                       # Entry point and app font setup
├── src/
│   ├── constants.py              # Board constants, labels, and JSON file paths
│   ├── history.py                # Persistent completed match log
│   ├── save_game.py              # Active game save/load helpers
│   ├── settings.py               # Persistent settings and board themes
│   ├── ai/
│   │   └── random_ai.py          # Random legal-move AI opponent
│   ├── engine/
│   │   ├── board.py              # Grid, groups, and liberty tracking
│   │   ├── game_state.py         # Move validation, ko, captures, serialization
│   │   └── game.py               # Turn flow, undo/redo stacks, scoring
│   └── gui/
│       ├── board_widget.py       # Custom QPainter board, textures, and stones
│       └── main_window.py        # Stacked screens, menus, and game controls
└── tests/                        # Unit tests (including history, redo, and serialization)
```

## Runtime Data Files

The application creates three local JSON files at runtime, all excluded from Git via `.gitignore`:

- `game_history.json` — completed match records
- `settings.json` — saved user preferences
- `saved_game.json` — in-progress game snapshot (deleted when a match finishes or a new game starts)