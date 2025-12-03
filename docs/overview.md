# Architecture Overview

This document describes the high-level architecture of the **Board Game Platform** project.

---

## Diagram

```mermaid
classDiagram
    direction LR

    class Game {
      <<abstract>>
      +start(board_size:int) void
      +is_running() bool
      +get_current_player() Player
      +play_move(x:int, y:int) bool
      +pass_turn() bool
      +undo() bool
      +resign() void
      +get_status() GameStatus
      +get_board() Board
      +save_to_file(path:str) bool
      +load_from_file(path:str) bool
    }

    class GomokuGame {
      -board: Board
      -current_player: Player
      -status: GameStatus
      -move_history: list
      +start(board_size:int) void
      +play_move(x:int, y:int) bool
      +undo() bool
      +resign() void
      +get_status() GameStatus
      +get_board() Board
      +save_to_file(path:str) bool
      +load_from_file(path:str) bool
    }

    class GoGame {
      -board: Board
      -current_player: Player
      -status: GameStatus
      -captured_black:int
      -captured_white:int
      -consecutive_passes:int
      -snapshots: list
      +start(board_size:int) void
      +play_move(x:int, y:int) bool
      +pass_turn() bool
      +undo() bool
      +resign() void
      +get_status() GameStatus
      +get_board() Board
      +save_to_file(path:str) bool
      +load_from_file(path:str) bool
    }

    class Board {
      +size:int
      -cells: list
      +is_inside(x:int, y:int) bool
      +get(x:int, y:int) Cell
      +set(x:int, y:int, cell:Cell) void
    }

    class ConsoleClient {
      -_game: Game
      -_game_type: str
      -_show_hints: bool
      -_max_undos_per_game:int
      -_undo_count:int
      +run() void
      -_game_loop() void
      -_execute_command(cmd:str) bool
      -_print_board() void
      -_print_result() void
    }

    class GuiClient {
      -_game: Game
      -_game_type: str
      -_board_size:int
      -_max_undos_per_game:int
      -_undo_count:int
      -_root: Tk
      -_canvas: Canvas
      +run() void
      -_build_ui() void
      -_start_game() void
      -_update_display() void
      -_on_canvas_click(event) void
      -_on_undo() void
      -_on_pass() void
      -_on_resign() void
      -_on_save() void
      -_on_load() void
    }

    class GameFactory {
      +create_game(game_type:str) Game
      +get_supported_games() list~str~
    }

    class GameStatus {
    }
    class Player {
    }
    class Cell {
    }

    Game <|-- GomokuGame
    Game <|-- GoGame
    GomokuGame --> Board
    GoGame --> Board
    ConsoleClient --> Game
    ConsoleClient --> GameFactory
    GuiClient --> Game
    GuiClient --> GameFactory
    GameFactory --> GomokuGame
    GameFactory --> GoGame
    Game --> GameStatus
    Game --> Player
    Board --> Cell
```

---

## Modules

| File              | Purpose                                                        |
|-------------------|----------------------------------------------------------------|
| `Board.py`        | `Cell` enum (`EMPTY`, `BLACK`, `WHITE`) and `Board` class for a square grid. |
| `Game.py`         | Abstract base class `Game` and related enums (`GameStatus`, `Player`). |
| `GomokuGame.py`   | Implements `Game` for Gomoku; detects five-in-a-row win.        |
| `GoGame.py`       | Implements `Game` for Go; handles captures, passes, scoring.    |
| `GameFactory.py`  | Factory helper returning a concrete `Game` by name string.      |
| `ConsoleClient.py`| Text-based client: prompts, commands, board printing.           |
| `GuiClient.py`    | Tkinter client: canvas-based board, button controls.            |
| `main.py`         | Entry-point for `ConsoleClient`.                                |
| `main_gui.py`     | Entry-point for `GuiClient`.                                    |

---

## Key Classes & Responsibilities

### Board
- Holds a `size × size` 2-D list of `Cell` values.
- Provides `get`, `set`, `is_inside`, `copy`, `clear`.

### Game (ABC)
- Defines contract: `start`, `play_move`, `pass_turn`, `undo`, `resign`, `save_to_file`, `load_from_file`.
- Holds `_board`, `_status`, `_current_player`.

### GomokuGame
- Passes ban on `pass_turn` (always returns `False`).
- After each move checks four directions for 5+ consecutive stones.
- Maintains `_move_history` for undo.

### GoGame
- Maintains capture counts and consecutive-pass counter.
- Implements basic capture logic (flood-fill to find groups + count liberties).
- Two consecutive passes triggers scoring and game end.
- Stores snapshots for undo via `GoSnapshot` dataclass.

### GameFactory
- Static methods `create_game(type_str)` and `get_supported_games()`.

### ConsoleClient / GuiClient
- Depend only on `Game` ABC.
- Handle input and render board; do not contain game rules logic.

---

## File Format (Save / Load)

**Gomoku**

```
gomoku
<size>
<current_player>   # "black" | "white"
<row 0>
<row 1>
...
```

**Go**

```
go
<size>
<current_player>
<captured_by_black> <captured_by_white>
<row 0>
<row 1>
...
```

Characters: `.` = empty, `X` = black, `O` = white.

---

## Usage Examples

### Console

```bash
$ python src/main.py
========================================
  Welcome to the Board Game Platform!
========================================

Available games: gomoku, go
Select game type: gomoku
Enter board size (8-19, default 15): 15

Gomoku game started with 15x15 board.
Type 'help' for a list of commands.

Current player: Black (X)
Commands: move x y | undo | pass | resign | save f | load f | restart | help | showhint | hidehint | exit
> move 7 7
Placed stone at (7, 7).
...
```

### GUI

```bash
$ python src/main_gui.py
```
A window appears. Select game and size, click **Start Game**, click on intersection to play.

---

## Running Tests

```bash
# From repository root
python test/smoke-test-1.py
python test/smoke-test-2.py
# or
python -m pytest test/ -v
```

---

## Extension Ideas

- Implement Ko rule in `GoGame`.
- Add network play (client-server).
- Integrate AI opponent with Minimax / Monte-Carlo Tree Search.
