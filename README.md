# Board Game Platform

A multi-game board platform built for the Tsinghua University "Object-Oriented Technology and Applications" course. This project demonstrates OOP design principles (abstraction, polymorphism, encapsulation) and extensibility patterns through playable implementations of three classic board games.

## Project Overview

This platform supports three board games through a unified architecture:

| Game | Board Size | Rules |
|------|------------|-------|
| **Gomoku** | 8×8 to 19×19 | Five-in-a-row wins |
| **Go** | 9×9, 13×13, 19×19 | Simplified rules (no ko, territory scoring) |
| **Reversi** | 8×8 | Standard Othello rules |

Two client interfaces are available:
- **Console Client**: Text-based terminal interface with full command set
- **GUI Client**: Tkinter-based graphical interface with point-and-click interaction

## Features

### Core Gameplay

- **Gomoku**: Stone placement, five-in-a-row win detection, draw detection, undo support
- **Go (Simplified)**: Capture logic, suicide prevention, pass turns, simplified scoring (`stones + captures`)
- **Reversi**: Legal move validation, stone flipping in 8 directions, automatic pass when no moves, end-game scoring

### AI Opponents (Reversi)

Three levels of AI are available for Reversi:

| Level | Strategy | Description |
|-------|----------|-------------|
| **AI1** | Random | Selects randomly from legal moves |
| **AI2** | Positional | Uses weighted position evaluation (corners = high value, X-squares = danger) |
| **AI3** | MCTS | Monte Carlo Tree Search with UCB1 selection (strongest) |

Supported play modes:
- Human vs Human
- Human vs AI (any level)
- AI vs AI (any combination)

### User Accounts

- **Registration**: Create new accounts with username/password
- **Login**: Authenticate with existing accounts
- **Guest Mode**: Play without tracking statistics
- **Statistics**: Track total games played, wins, and win rate per user
- **Persistence**: Account data stored in `accounts.json`

### Recording & Replay

- **Automatic Recording**: All moves (move/pass/resign) are recorded during gameplay
- **Player Metadata**: Usernames are saved with replay files
- **Save Format**: `.replay.json` files alongside game state files
- **Console Replay**: Step-through replay via `replay_console.py`
- **GUI Replay**: Load and replay games with Next/Exit controls

### Architecture Highlights

- **Game ABC**: Abstract base class defining the common game interface
- **Factory Pattern**: `GameFactory` creates game instances without exposing concrete classes
- **Strategy Pattern**: AI strategies are independent functions, easily swappable
- **Repository Pattern**: `AccountRepository` encapsulates account persistence
- **Separation of Concerns**: Domain (Game/Board) → Service (AI/Accounts/Recorder) → UI (Console/GUI)

## Getting Started

### Prerequisites

- **Python**: 3.10 or higher (uses `match` statements and type hints like `X | None`)
- **Tkinter**: Usually bundled with Python; if not, install via system package manager
- **No external dependencies**: Standard library only

### Running the Console Client

```bash
cd src
python main.py
```

**Console Commands:**

| Command | Description |
|---------|-------------|
| `move x y` | Place stone at coordinates (x, y) |
| `pass` | Pass turn (Go: always; Reversi: only when no legal moves) |
| `undo` | Undo last move (max 3 per game) |
| `resign` | Current player resigns |
| `save <file>` | Save game state and replay to file |
| `load <file>` | Load game state from file |
| `restart` | Start a new game |
| `help` | Show all commands |
| `exit` | Quit the program |

### Running the GUI Client

```bash
cd src
python main_gui.py
```

**GUI Features:**
- Select game type and board size from dropdowns
- For Reversi: Choose controllers (Human/AI1/AI2/AI3) for each player
- Click on the board to place stones
- Use buttons for Undo, Pass, Resign, Save, Load, Replay

### Running the Replay Console

```bash
cd src
python replay_console.py path/to/game.replay.json
```

Interactive controls:
- Press `Enter` to step to the next move
- Type `q` and press Enter to quit

### Data Files

| File | Location | Description |
|------|----------|-------------|
| `accounts.json` | Project root | User account data (auto-created) |
| `*.txt` | User-specified | Game state save files |
| `*.replay.json` | Same as save file | Move history replay files |

## Repository Structure

```
BoardGamePlatform/
├── README.md                 # This file
├── accounts.json             # User account storage (auto-generated)
├── docs/
│   ├── design_phase1_status_snapshot.md   # Phase 1 design document
│   ├── design_phase2_snapshot.md          # Phase 2 design document
│   └── overview.md
├── src/
│   ├── Board.py              # Board grid and Cell enum
│   ├── Game.py               # Game ABC, Player, GameStatus enums
│   ├── GomokuGame.py         # Gomoku implementation
│   ├── GoGame.py             # Go implementation
│   ├── ReversiGame.py        # Reversi implementation
│   ├── ReversiAI.py          # AI strategies (random, weighted, MCTS)
│   ├── GameFactory.py        # Factory for creating game instances
│   ├── Accounts.py           # UserAccount, AccountRepository
│   ├── GameRecorder.py       # MoveRecord, GameRecorder for replay
│   ├── ConsoleClient.py      # Text-based game client
│   ├── GuiClient.py          # Tkinter GUI client
│   ├── replay_console.py     # Console replay viewer
│   ├── main.py               # Console entry point
│   └── main_gui.py           # GUI entry point
└── test/
    ├── smoke-test-1.py       # Board tests
    └── smoke-test-2.py       # Game flow tests
```

### Module Responsibilities

| Module | Responsibility |
|--------|----------------|
| `Board.py` | N×N grid storage, cell access, bounds checking |
| `Game.py` | Abstract game interface and shared enums |
| `GomokuGame.py` | Five-in-a-row rules, win/draw detection |
| `GoGame.py` | Capture logic, liberty counting, scoring |
| `ReversiGame.py` | Flip logic, legal move validation, pass rules |
| `ReversiAI.py` | AI strategies: `choose_random_move`, `choose_weighted_move`, `choose_mcts_move` |
| `Accounts.py` | User registration, authentication, stats tracking |
| `GameRecorder.py` | Move recording, JSON serialization |
| `GameFactory.py` | Game instance creation |
| `ConsoleClient.py` | Terminal-based UI, command parsing |
| `GuiClient.py` | Tkinter UI, event handling, canvas rendering |
| `replay_console.py` | Interactive replay viewer |

## Design Notes

### OOP Principles

- **Abstraction**: `Game` ABC hides implementation details from clients
- **Encapsulation**: Internal state (`_board`, `_history`) is protected
- **Polymorphism**: Clients work with any `Game` subclass uniformly
- **Single Responsibility**: Each module has a focused purpose

### Design Patterns

- **Factory Pattern**: `GameFactory.create_game("reversi")` returns appropriate instance
- **Strategy Pattern**: AI functions are interchangeable strategies
- **Repository Pattern**: `AccountRepository` manages account lifecycle and persistence
- **Snapshot Pattern**: `GoSnapshot` and `ReversiSnapshot` enable undo

### Detailed Design Documentation

For comprehensive design discussion, see:
- `docs/design_phase1_status_snapshot.md` - Phase 1 architecture and decisions
- `docs/design_phase2_snapshot.md` - Phase 2 extensions and additions

## License

This is a course project for Tsinghua University's "Object-Oriented Technology and Applications" class. Not licensed for commercial use.

## Acknowledgements

Thanks to the course instructors and TAs for providing the project requirements and guidance.
