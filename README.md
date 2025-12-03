# Board Game Platform

A simple, object-oriented board game platform written in Python supporting **Gomoku** (Five-in-a-Row) and **Go**.

> Coursework project for an Object-Oriented Programming class at Tsinghua University.

---

## Features

- Two players (Black and White) take turns placing stones on a square board.
- **Gomoku** – first player to connect 5+ stones in a line wins.
- **Go** (simplified) – basic capturing, pass, scoring, and resign support (no Ko rule).
- Console *and* graphical (Tkinter) clients sharing the same `Game` interface.
- Save / Load game state to / from plain text files.
- Undo support (limited per game).

---

## Quick Start

### Prerequisites

- Python 3.10+ (Tkinter bundled by default on most systems).

### Run the Console Client

```bash
python src/main.py
```

Follow the on-screen prompts to select game type, board size, and enter commands (`move x y`, `pass`, `undo`, `resign`, `save`, `load`, `exit`, etc.).

### Run the GUI Client

```bash
python src/main_gui.py
```

A Tkinter window will open. Select game type and board size, click **Start Game**, then click on the board intersections to place stones.

---

## Project Structure

```
homework-big/
├── docs/
│   ├── design_phase1.md   # Initial design document
│   ├── overview.md        # Architecture overview (generated)
│   └── report.md          # Course report
├── src/
│   ├── __init__.py        # Package docstring & exports
│   ├── Board.py           # Cell enum & Board class
│   ├── Game.py            # GameStatus, Player, Game ABC
│   ├── GomokuGame.py      # Gomoku implementation
│   ├── GoGame.py          # Go implementation
│   ├── GameFactory.py     # Factory to create game instances
│   ├── ConsoleClient.py   # Text-based CLI
│   ├── GuiClient.py       # Tkinter GUI
│   ├── main.py            # Entry-point (console)
│   └── main_gui.py        # Entry-point (GUI)
├── test/
│   ├── smoke-test-1.py    # Board basic tests
│   └── smoke-test-2.py    # Gomoku game tests
├── prompt.md
└── README.md              # (This file)
```

---

## Running Tests

From the repository root:

```bash
# Direct execution
python test/smoke-test-1.py
python test/smoke-test-2.py

# Or with pytest (if installed)
python -m pytest test/ -v
```

---

## Game Commands (Console)

| Command       | Description                              |
|---------------|------------------------------------------|
| `move x y`    | Place a stone at column *x*, row *y*     |
| `pass`        | Pass turn (Go only)                      |
| `undo`        | Undo the last move (limited uses)        |
| `resign`      | Current player resigns                   |
| `save <file>` | Save game state to a file                |
| `load <file>` | Load game state from a file              |
| `restart`     | Start a new game                         |
| `help`        | Show full command list                   |
| `exit`        | Quit the program                         |

---

## Design Overview

1. **Game (ABC)** – defines shared interface (`play_move`, `pass_turn`, `undo`, `resign`, etc.).
2. **GomokuGame / GoGame** – concrete implementations of `Game`.
3. **Board / Cell** – lightweight data classes managing the grid state.
4. **ConsoleClient / GuiClient** – presentation layer; depends only on `Game` interface.
5. **GameFactory** – simple factory to instantiate games by name.

See [docs/overview.md](docs/overview.md) for architecture diagrams and more details.

---

## License

This project is for educational purposes.  
Copyright © 2025 – Tsinghua University Course Project.
