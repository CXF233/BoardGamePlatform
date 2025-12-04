# Phase 1 Status Snapshot

> **Document Purpose:** A precise, authoritative summary of the Board Game Platform implementation at the end of Phase 1. Designed to serve as high-quality context for future AI-assisted development.

**Generated:** 2025-12-03  
**Project:** Board Game Platform (Tsinghua OOP Coursework)

---

## Table of Contents

1. [Summary of Phase 1 Objectives](#1-summary-of-phase-1-objectives)
2. [Completed Features](#2-completed-features)
3. [Architecture Overview](#3-architecture-overview)
4. [Intentional Simplifications](#4-intentional-simplifications)
5. [Known Limitations](#5-known-limitations)
6. [Design Rationale](#6-design-rationale)
7. [Technical Notes](#7-technical-notes)
8. [Suggested Phase 2 Extensions](#8-suggested-phase-2-extensions)
9. [Appendix: Module Inventory](#9-appendix-module-inventory)

---

## 1. Summary of Phase 1 Objectives

Phase 1 aimed to establish a **functional, extensible board game platform** supporting two distinct games (Gomoku and Go) through a unified architecture. The primary goals were:

| Objective | Status | Implementation |
|-----------|--------|----------------|
| Support multiple board games in one platform | ✅ Complete | `Game` ABC with `GomokuGame` and `GoGame` implementations |
| Implement Gomoku (five-in-a-row) rules | ✅ Complete | Win detection, move validation, draw detection |
| Implement simplified Go rules | ✅ Complete | Capture logic, pass/scoring, suicide prevention |
| Provide console-based interaction | ✅ Complete | `ConsoleClient` with full command set |
| Provide graphical interaction | ✅ Complete | `GuiClient` using Tkinter |
| Save/load game state | ✅ Complete | Text-based file format for both games |
| Undo functionality | ✅ Complete | History stack (Gomoku) / snapshot-based (Go) |
| Clean separation of concerns | ✅ Complete | Layered architecture with factory pattern |

**Summary:** Phase 1 objectives have been fully achieved. The platform successfully demonstrates OOP principles (abstraction, polymorphism, encapsulation) while delivering playable implementations of both Gomoku and Go.

---

## 2. Completed Features

### 2.1 Game Logic

#### Gomoku (`GomokuGame`)
- ✅ Stone placement on N×N board (8–19)
- ✅ Alternating turns (Black starts)
- ✅ Five-in-a-row win detection (horizontal, vertical, both diagonals)
- ✅ Draw detection (board full, no winner)
- ✅ Move history tracking
- ✅ Single-move undo
- ✅ Resign functionality
- ✅ Pass explicitly disallowed (`pass_turn()` returns `False`)

#### Go (`GoGame`)
- ✅ Stone placement on standard board sizes (9, 13, 19)
- ✅ Alternating turns (Black starts)
- ✅ Group identification via flood-fill algorithm
- ✅ Liberty counting for groups
- ✅ Capture logic (remove opponent groups with zero liberties)
- ✅ Suicide prevention (reject moves that result in zero liberties without capture)
- ✅ Pass turn functionality
- ✅ Game end via two consecutive passes
- ✅ Simplified scoring: `stones_on_board + captured_stones`
- ✅ Full state snapshot for undo (board, captures, passes, status)
- ✅ Resign functionality

### 2.2 Board (`Board` & `Cell`)
- ✅ Square grid of configurable size
- ✅ `Cell` enum: `EMPTY`, `BLACK`, `WHITE` with character values (`.`, `X`, `O`)
- ✅ Boundary checking (`is_inside`)
- ✅ Get/set cell operations
- ✅ Deep copy (`copy()`)
- ✅ Reset functionality (`clear()`)

### 2.3 Undo & History

| Game | Implementation | Mechanism |
|------|----------------|-----------|
| Gomoku | `_move_history: list[tuple[int, int, Player]]` | Pop last move, restore cell to empty, revert player |
| Go | `_history: list[GoSnapshot]` | Full state snapshot via `@dataclass GoSnapshot` |

- ✅ Undo resets game status back to `RUNNING` if game had ended
- ✅ Undo count limited at client layer (3 per game session)

### 2.4 Save/Load

**Gomoku Format:**
```
gomoku
<size>
<current_player>   # "black" | "white"
<row_0>
<row_1>
...
```

**Go Format:**
```
go
<size>
<current_player>
<captured_by_black> <captured_by_white>
<row_0>
<row_1>
...
```

- ✅ Cell encoding: `.` = empty, `X` = black, `O` = white
- ✅ Validation on load (game type, size range, player, row length, valid characters)
- ✅ History cleared on load (undo unavailable for moves before load)

### 2.5 Console Client (`ConsoleClient`)

**Supported Commands:**
| Command | Description |
|---------|-------------|
| `move x y` | Place stone at (x, y) |
| `pass` | Pass turn (Go only) |
| `undo` | Undo last move (max 3/game) |
| `resign` | Current player resigns |
| `save <file>` | Save game to file |
| `load <file>` | Load game from file |
| `restart` | Start new game (re-select type/size) |
| `help` | Display command help |
| `showhint` / `hidehint` | Toggle command hints |
| `exit` | Quit program |

- ✅ Board display with coordinate labels
- ✅ Current player indication (`Black (X)` / `White (O)`)
- ✅ Game result announcement
- ✅ Input validation and error messages

### 2.6 GUI Client (`GuiClient`)

- ✅ Tkinter-based graphical interface
- ✅ Game type dropdown (gomoku/go)
- ✅ Board size dropdown (dynamic based on game type)
- ✅ Canvas-based board rendering
- ✅ Grid lines and coordinate labels
- ✅ Star points for Go boards (9×9, 13×13, 19×19)
- ✅ Click-to-place stone interaction
- ✅ Buttons: Undo, Pass, Resign, Save, Load, Restart, Exit
- ✅ Current player and status labels
- ✅ Undo counter display (`Undos: n/3`)
- ✅ Error message display area
- ✅ Confirmation dialog for resign
- ✅ File dialogs for save/load
- ✅ Canvas resizing on game start/load

### 2.7 Factory & Abstraction

- ✅ `GameFactory.create_game(type_str)` → `Game | None`
- ✅ `GameFactory.get_supported_games()` → `["gomoku", "go"]`
- ✅ Clients depend only on `Game` ABC, not concrete implementations

---

## 3. Architecture Overview

### 3.1 Layer Diagram

```
┌──────────────────────────────────────────────────────────────┐
│                     PRESENTATION LAYER                        │
│  ┌─────────────────────┐     ┌─────────────────────────────┐ │
│  │   ConsoleClient     │     │        GuiClient            │ │
│  │  (Text I/O, cmds)   │     │  (Tkinter Canvas, buttons)  │ │
│  └──────────┬──────────┘     └─────────────┬───────────────┘ │
└─────────────┼──────────────────────────────┼─────────────────┘
              │                              │
              │      ┌──────────────┐        │
              └──────►  GameFactory ◄────────┘
                     └──────┬───────┘
                            │ creates
              ┌─────────────┴─────────────┐
              ▼                           ▼
┌──────────────────────────────────────────────────────────────┐
│                       DOMAIN LAYER                           │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                    Game (ABC)                         │   │
│  │  start, play_move, pass_turn, undo, resign            │   │
│  │  save_to_file, load_from_file, get_status, get_board  │   │
│  └──────────────────────────────────────────────────────┘   │
│            ▲                           ▲                     │
│            │                           │                     │
│  ┌─────────┴──────────┐     ┌──────────┴─────────┐          │
│  │    GomokuGame      │     │      GoGame        │          │
│  │  (_move_history)   │     │  (_history,        │          │
│  │                    │     │   _captured_by_*, │          │
│  │                    │     │   _consecutive_   │          │
│  │                    │     │    passes)        │          │
│  └─────────┬──────────┘     └──────────┬─────────┘          │
└────────────┼────────────────────────────┼────────────────────┘
             │ uses                       │ uses
             ▼                            ▼
┌──────────────────────────────────────────────────────────────┐
│                       DATA LAYER                             │
│  ┌──────────────────────────────────────────────────────┐   │
│  │                     Board                             │   │
│  │  _grid: list[list[Cell]], size, get, set, is_inside   │   │
│  │  copy, clear                                          │   │
│  └───────────────────────┬──────────────────────────────┘   │
│                          │                                   │
│  ┌───────────────────────┴──────────────────────────────┐   │
│  │                     Cell (Enum)                       │   │
│  │  EMPTY=".", BLACK="X", WHITE="O"                      │   │
│  └──────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────┘
```

### 3.2 Class Diagram (Mermaid)

```mermaid
classDiagram
    direction LR

    class Game {
      <<abstract>>
      #_board: Board
      #_status: GameStatus
      #_current_player: Player
      +start(board_size: int)*
      +play_move(x: int, y: int)* bool
      +pass_turn()* bool
      +undo()* bool
      +resign()*
      +save_to_file(path: str)* bool
      +load_from_file(path: str)* bool
      +get_status() GameStatus
      +get_board() Board
      +get_current_player() Player
      +is_running() bool
    }

    class GomokuGame {
      -_move_history: list
      +start(board_size: int)
      +play_move(x: int, y: int) bool
      +pass_turn() bool
      +undo() bool
      +resign()
      -_check_win(x, y) bool
      -_count_in_direction(...) int
      -_is_board_full() bool
      +get_move_count() int
    }

    class GoGame {
      -_captured_by_black: int
      -_captured_by_white: int
      -_consecutive_passes: int
      -_history: list~GoSnapshot~
      +start(board_size: int)
      +play_move(x: int, y: int) bool
      +pass_turn() bool
      +undo() bool
      +resign()
      -_save_snapshot()
      -_restore_snapshot()
      -_get_group(x, y) set
      -_get_group_liberties(x, y) int
      -_capture_dead_groups(...) int
      -_count_stones(cell) int
      -_end_game_by_scoring()
      +get_captured_stones() tuple
    }

    class GoSnapshot {
      <<dataclass>>
      +board: Board
      +current_player: Player
      +captured_by_black: int
      +captured_by_white: int
      +consecutive_passes: int
      +status: GameStatus
    }

    class Board {
      -_size: int
      -_grid: list~list~Cell~~
      +size: int
      +is_inside(x, y) bool
      +get(x, y) Cell
      +set(x, y, value)
      +copy() Board
      +clear()
    }

    class Cell {
      <<enum>>
      EMPTY = "."
      BLACK = "X"
      WHITE = "O"
    }

    class GameStatus {
      <<enum>>
      RUNNING
      BLACK_WIN
      WHITE_WIN
      DRAW
      BLACK_RESIGNED
      WHITE_RESIGNED
    }

    class Player {
      <<enum>>
      BLACK
      WHITE
      +opposite() Player
      +to_cell() Cell
    }

    class GameFactory {
      +create_game(game_type: str)$ Game
      +get_supported_games()$ list~str~
    }

    class ConsoleClient {
      -_game: Game
      -_game_type: str
      -_show_hints: bool
      -_max_undos_per_game: int
      -_undo_count: int
      +run()
      -_game_loop()
      -_execute_command(cmd) bool
      -_print_board()
      -_print_result()
      -_print_help()
    }

    class GuiClient {
      -_game: Game
      -_game_type: str
      -_board_size: int
      -_max_undos_per_game: int
      -_undo_count: int
      -_root: Tk
      -_canvas: Canvas
      +run()
      -_build_ui()
      -_start_game()
      -_update_display()
      -_draw_board()
      -_on_canvas_click(event)
      -_on_undo()
      -_on_pass()
      -_on_resign()
      -_on_save()
      -_on_load()
    }

    Game <|-- GomokuGame
    Game <|-- GoGame
    GoGame --> GoSnapshot
    GomokuGame --> Board
    GoGame --> Board
    Board --> Cell
    Game --> GameStatus
    Game --> Player
    ConsoleClient --> Game
    ConsoleClient --> GameFactory
    GuiClient --> Game
    GuiClient --> GameFactory
    GameFactory ..> GomokuGame : creates
    GameFactory ..> GoGame : creates
```

### 3.3 Module Interaction Summary

| Module | Depends On | Depended By |
|--------|------------|-------------|
| `Cell` | (none) | `Board`, `Game`, clients |
| `Board` | `Cell` | `Game`, `GomokuGame`, `GoGame` |
| `Player`, `GameStatus` | `Cell` | `Game`, clients |
| `Game` (ABC) | `Board`, `Player`, `GameStatus` | `GameFactory`, clients |
| `GomokuGame` | `Game`, `Board`, `Cell` | `GameFactory` |
| `GoGame` | `Game`, `Board`, `Cell` | `GameFactory` |
| `GameFactory` | `GomokuGame`, `GoGame` | `ConsoleClient`, `GuiClient` |
| `ConsoleClient` | `Game`, `GameFactory` | `main.py` |
| `GuiClient` | `Game`, `GameFactory` | `main_gui.py` |

---

## 4. Intentional Simplifications

The following simplifications were made deliberately to meet Phase 1 scope:

### 4.1 Go Rules

| Feature | Simplification |
|---------|----------------|
| **Ko Rule** | Not implemented. Repeated board positions are allowed. |
| **Scoring** | `score = stones_on_board + captured_stones`. No territory counting, no komi. |
| **Seki** | Not detected; treated as normal groups. |
| **Life & Death** | No automatic detection; relies on manual pass agreement. |
| **Superko** | Not implemented (would require full position history). |

### 4.2 Gomoku Rules

| Feature | Simplification |
|---------|----------------|
| **Forbidden Moves** | No Renju-style forbidden moves (double-three, double-four, overline). |
| **Overline** | Any 5+ consecutive stones count as a win (not restricted to exactly 5). |

### 4.3 Undo System

| Aspect | Simplification |
|--------|----------------|
| **Limit Enforcement** | Undo limit (3) is enforced at the client layer, not in `Game`. |
| **History Persistence** | Move history is cleared on load; cannot undo moves from loaded game. |
| **Redo** | Not implemented. |

### 4.4 Save/Load

| Aspect | Simplification |
|--------|----------------|
| **History** | Move history / snapshots not persisted. |
| **Consecutive Passes** | Go resets `_consecutive_passes` to 0 on load. |
| **Undo Count** | Client resets `_undo_count` on load. |

### 4.5 User Interface

| Aspect | Simplification |
|--------|----------------|
| **Last Move Highlight** | Not implemented (no visual indicator of most recent move). |
| **Captured Stones Display** | Go capture count not shown in GUI (available via `get_captured_stones()`). |
| **Game Timer** | Not implemented. |
| **Sound Effects** | Not implemented. |

---

## 5. Known Limitations

### 5.1 Rule Completeness

- **Go without Ko**: Players can make repetitive capture moves indefinitely.
- **No territory scoring**: Final score doesn't reflect actual Go scoring rules.
- **No komi**: White has no compensation for going second.
- **Gomoku overline**: 6+ in a row also wins (some rulesets consider this invalid).

### 5.2 Robustness Issues

- **File I/O errors**: Basic exception handling; no detailed error messages on parse failure.
- **Large board performance**: No optimization for 19×19 Go (flood-fill on every move).
- **No input sanitization**: File paths passed directly to `open()`.
- **Concurrent access**: Not thread-safe; single-user assumption.

### 5.3 Edge Cases

- **Empty undo**: `undo()` returns `False` but clients handle this gracefully.
- **Resign after game end**: `resign()` is a no-op if game already ended.
- **Load wrong game type**: Loading a Go save into a Gomoku game fails silently (returns `False`).
- **0-size board**: Not validated at construction (will create empty grid).

### 5.4 Non-Generalized Features

- **Board size validation**: Hardcoded in each game class (`GomokuGame`: 8-19, `GoGame`: 9/13/19).
- **Undo limit**: Hardcoded to 3 in both clients.
- **Star point positions**: Hardcoded for 9×9, 13×13, 19×19 in `GuiClient`.

### 5.5 Save/Load Restrictions

- **Format version**: No version header; future format changes may break compatibility.
- **Game type mismatch**: No cross-loading between Gomoku and Go saves.
- **Encoding**: Assumes ASCII/UTF-8; no explicit encoding specification.

### 5.6 GUI Limitations

- **Fixed cell size**: `CELL_SIZE = 30` pixels, not responsive.
- **Window not resizable**: `resizable(False, False)`.
- **No keyboard shortcuts**: All interaction via mouse/buttons.
- **Single canvas**: No separate preview or analysis board.
- **No captured stones display**: Available in code but not rendered.

---

## 6. Design Rationale

### 6.1 Why the `Game` ABC Exists

The `Game` abstract base class serves as the **stable contract** between game logic and presentation layers:

1. **Polymorphism**: Clients can work with any `Game` subclass without type-checking.
2. **Extensibility**: New games can be added by implementing `Game` without modifying clients.
3. **Testability**: Mock implementations can substitute real games in tests.
4. **Documentation**: The ABC explicitly declares the required interface.

```python
# Clients only see this interface:
game: Game = GameFactory.create_game("gomoku")
game.start(15)
game.play_move(7, 7)  # Works for any Game
```

### 6.2 Why Clients Depend Only on `Game`

This follows the **Dependency Inversion Principle**:

- High-level modules (`ConsoleClient`, `GuiClient`) depend on abstractions (`Game`).
- Low-level modules (`GomokuGame`, `GoGame`) implement abstractions.
- Neither depends on the other directly.

**Benefits:**
- Clients don't need to import `GomokuGame` or `GoGame`.
- Adding a new game requires no changes to client code (only factory registration).
- Easier unit testing with mock `Game` implementations.

### 6.3 Why Factory Pattern Is Used

`GameFactory` provides a **single point of instantiation**:

```python
@staticmethod
def create_game(game_type: str) -> Game | None:
    if game_type == "gomoku":
        return GomokuGame()
    elif game_type == "go":
        return GoGame()
    return None
```

**Benefits:**
1. **Encapsulation**: Clients don't need to know concrete class names.
2. **Central Registration**: `get_supported_games()` provides a single source of truth.
3. **Future-Proofing**: Can add configuration, caching, or plugin loading without changing clients.

### 6.4 Why `Board` Is a Shared Component

Both Gomoku and Go use the same underlying grid structure:

- **N×N square grid** of cells (empty/black/white).
- **Same coordinate system** (x = column, y = row).
- **Same access patterns** (`get`, `set`, `is_inside`).

By sharing `Board`:
- No code duplication for grid management.
- Consistent coordinate handling across games.
- `Board.copy()` works uniformly for both undo implementations.

### 6.5 Why Undo Implementation Differs Between Games

**Gomoku**: Simple move-based undo.
- Only the last move needs reversal.
- Restoring a cell to `EMPTY` and switching player is sufficient.
- Lightweight: `list[tuple[int, int, Player]]`.

**Go**: Full state snapshot undo.
- A single move can trigger captures affecting multiple stones.
- Capture counts must be restored.
- `consecutive_passes` counter affects game end logic.
- Snapshot is necessary: `GoSnapshot` dataclass capturing entire state.

This divergence is an example of **appropriate complexity allocation**—Gomoku's simpler rules allow a simpler undo mechanism.

---

## 7. Technical Notes

### 7.1 Data Structures

#### `Cell` Enum
```python
class Cell(Enum):
    EMPTY = "."
    BLACK = "X"
    WHITE = "O"
```
- String values used directly in file format and console display.
- Conversion via `Player.to_cell()`.

#### `Board` Grid
```python
self._grid: list[list[Cell]] = [
    [Cell.EMPTY for _ in range(size)] for _ in range(size)
]
```
- Indexed as `_grid[y][x]` (row-major).
- Public access via `get(x, y)` and `set(x, y, value)`.

#### `GoSnapshot` Dataclass
```python
@dataclass
class GoSnapshot:
    board: Board           # Deep copy via Board.copy()
    current_player: Player
    captured_by_black: int
    captured_by_white: int
    consecutive_passes: int
    status: GameStatus
```

### 7.2 File Formats

**Gomoku Example:**
```
gomoku
15
black
...............
...............
.......X.......
...............
```

**Go Example:**
```
go
9
white
5 2
.........
....X....
...XOX...
....X....
```

**Parsing Logic:**
1. Line 1: Validate game type identifier.
2. Line 2: Parse and validate board size.
3. Line 3: Parse player ("black" | "white").
4. Line 4 (Go only): Parse capture counts.
5. Remaining lines: Parse board rows character-by-character.

### 7.3 Console Command Interface

```
> <command> [args...]
```

**Command Parsing (`_execute_command`):**
```python
parts = command.split()
cmd = parts[0]
if cmd == "move":
    x, y = int(parts[1]), int(parts[2])
    game.play_move(x, y)
```

**Error Handling:**
- Unknown commands display help hint.
- Invalid coordinates show specific error.
- File operations report success/failure.

### 7.4 Tkinter Interaction Flow

```
┌─────────────────────────────────────────────────────────┐
│                     GuiClient                            │
│                                                          │
│  _build_ui()                                             │
│      │                                                   │
│      ├── Create widgets (comboboxes, buttons, canvas)    │
│      └── Bind events (<Button-1>, button commands)       │
│                                                          │
│  run()  →  _root.mainloop()                              │
│                │                                         │
│                ▼                                         │
│  ┌─────────────────────────────────────────────────────┐ │
│  │              EVENT LOOP                              │ │
│  │                                                      │ │
│  │  Canvas Click ──► _on_canvas_click()                │ │
│  │      │              │                               │ │
│  │      │              ├── Calculate (x, y)            │ │
│  │      │              ├── game.play_move(x, y)        │ │
│  │      │              └── _update_display()           │ │
│  │      │                                              │ │
│  │  Button Click ──► _on_undo/pass/resign/save/load()  │ │
│  │      │              │                               │ │
│  │      │              ├── Call game method            │ │
│  │      │              └── _update_display()           │ │
│  │                                                      │ │
│  │  _update_display()                                   │ │
│  │      │                                              │ │
│  │      ├── _draw_board() (clear canvas, draw grid,    │ │
│  │      │                  draw stones, coordinates)   │ │
│  │      ├── _update_player_label()                     │ │
│  │      └── _update_status_label()                     │ │
│  │                                                      │ │
│  └─────────────────────────────────────────────────────┘ │
└─────────────────────────────────────────────────────────┘
```

**Coordinate Calculation:**
```python
x = round((event.x - self.PADDING) / self.CELL_SIZE)
y = round((event.y - self.PADDING) / self.CELL_SIZE)
```

---

## 8. Suggested Phase 2 Extensions

### 8.1 High Priority

| Extension | Description | Effort |
|-----------|-------------|--------|
| **Full Go Rules** | Implement Ko detection (simple or superko), proper territory scoring with komi | Medium |
| **AI Opponent** | Minimax with alpha-beta for Gomoku; MCTS for Go | High |
| **Move History Persistence** | Save/load complete history for replay and undo | Low |

### 8.2 Medium Priority

| Extension | Description | Effort |
|-----------|-------------|--------|
| **Network Multiplayer** | Client-server architecture for online play | High |
| **Plugin-like Game Registration** | Dynamic game discovery without hardcoded factory | Medium |
| **Configurable Rules** | UI options for board size, undo limits, rule variants | Low |
| **Game Replay** | Step through move history with forward/backward controls | Medium |

### 8.3 Lower Priority

| Extension | Description | Effort |
|-----------|-------------|--------|
| **Improved GUI** | Last move highlight, captured stones display, themes | Low |
| **Timer/Clock** | Per-move or total game time limits | Medium |
| **SGF Support** | Import/export Smart Game Format (Go standard) | Medium |
| **Renju Rules** | Forbidden moves for Gomoku variant | Medium |
| **Sound Effects** | Audio feedback for moves, captures, wins | Low |
| **Localization** | Multi-language support for UI strings | Low |

### 8.3 Architecture Extensions

```
Phase 2 Architecture (proposed)
───────────────────────────────

┌────────────────────────────────────────────────┐
│              NEW: AI Module                    │
│  ┌──────────────┐    ┌──────────────────────┐ │
│  │ AIPlayer     │    │ Strategy (ABC)       │ │
│  │ (adapter)    │───►│ - MinimaxStrategy    │ │
│  │              │    │ - MCTSStrategy       │ │
│  └──────────────┘    │ - RandomStrategy     │ │
│                      └──────────────────────┘ │
└────────────────────────────────────────────────┘

┌────────────────────────────────────────────────┐
│              NEW: Network Module               │
│  ┌──────────────┐    ┌──────────────────────┐ │
│  │ GameServer   │◄──►│ NetworkClient        │ │
│  │ (asyncio)    │    │ (extends GuiClient)  │ │
│  └──────────────┘    └──────────────────────┘ │
└────────────────────────────────────────────────┘

┌────────────────────────────────────────────────┐
│              NEW: Plugin Registry              │
│  ┌──────────────────────────────────────────┐ │
│  │ GameRegistry                              │ │
│  │ - register_game(name, cls)                │ │
│  │ - discover_games(path)                    │ │
│  │ - replaces static GameFactory             │ │
│  └──────────────────────────────────────────┘ │
└────────────────────────────────────────────────┘
```

---

## 9. Appendix: Module Inventory

### 9.1 `Board.py`

| Element | Type | Description |
|---------|------|-------------|
| `Cell` | Enum | Cell states: `EMPTY`, `BLACK`, `WHITE` |
| `Board` | Class | N×N grid container |
| `Board.__init__(size)` | Method | Create empty grid |
| `Board.size` | Property | Grid dimension |
| `Board.is_inside(x, y)` | Method | Bounds check |
| `Board.get(x, y)` | Method | Read cell |
| `Board.set(x, y, value)` | Method | Write cell |
| `Board.copy()` | Method | Deep copy |
| `Board.clear()` | Method | Reset to empty |

### 9.2 `Game.py`

| Element | Type | Description |
|---------|------|-------------|
| `GameStatus` | Enum | Game states (RUNNING, *_WIN, DRAW, *_RESIGNED) |
| `Player` | Enum | BLACK, WHITE with `opposite()` and `to_cell()` |
| `Game` | ABC | Abstract game interface |
| `Game.start(board_size)` | Abstract | Initialize new game |
| `Game.play_move(x, y)` | Abstract | Place stone |
| `Game.pass_turn()` | Abstract | Pass (Go) |
| `Game.undo()` | Abstract | Undo last action |
| `Game.resign()` | Abstract | Current player resigns |
| `Game.save_to_file(path)` | Abstract | Serialize to file |
| `Game.load_from_file(path)` | Abstract | Deserialize from file |
| `Game.get_status()` | Method | Return current status |
| `Game.get_board()` | Method | Return board reference |
| `Game.get_current_player()` | Method | Return current player |
| `Game.is_running()` | Method | Check if status == RUNNING |

### 9.3 `GomokuGame.py`

| Element | Type | Description |
|---------|------|-------------|
| `GomokuGame` | Class | Gomoku implementation |
| `DIRECTIONS` | Class Attr | 4 direction vectors for win check |
| `_move_history` | Instance Attr | List of (x, y, Player) |
| `start(board_size)` | Method | Init 8-19 board |
| `play_move(x, y)` | Method | Place stone, check win/draw |
| `pass_turn()` | Method | Always returns False |
| `undo()` | Method | Pop and restore last move |
| `resign()` | Method | Set *_RESIGNED status |
| `_check_win(x, y)` | Method | Check 5+ in line |
| `_count_in_direction(...)` | Method | Count consecutive stones |
| `_is_board_full()` | Method | Check for draw |
| `get_move_count()` | Method | Return history length |
| `save_to_file(path)` | Method | Write gomoku format |
| `load_from_file(path)` | Method | Parse gomoku format |

### 9.4 `GoGame.py`

| Element | Type | Description |
|---------|------|-------------|
| `GoSnapshot` | Dataclass | Full state for undo |
| `GoGame` | Class | Go implementation |
| `VALID_SIZES` | Class Attr | {9, 13, 19} |
| `DIRECTIONS` | Class Attr | 4 adjacency vectors |
| `_captured_by_black` | Instance Attr | Black's capture count |
| `_captured_by_white` | Instance Attr | White's capture count |
| `_consecutive_passes` | Instance Attr | Pass counter |
| `_history` | Instance Attr | List of GoSnapshot |
| `start(board_size)` | Method | Init 9/13/19 board |
| `play_move(x, y)` | Method | Place, capture, suicide check |
| `pass_turn()` | Method | Increment passes, end if 2 |
| `undo()` | Method | Restore snapshot |
| `resign()` | Method | Set *_RESIGNED status |
| `_save_snapshot()` | Method | Push state to history |
| `_restore_snapshot()` | Method | Pop and restore state |
| `_get_group(x, y)` | Method | Flood-fill group finding |
| `_get_group_liberties(x, y)` | Method | Count empty neighbors |
| `_capture_dead_groups(...)` | Method | Remove zero-liberty groups |
| `_count_stones(cell)` | Method | Count stones of color |
| `_end_game_by_scoring()` | Method | Calculate winner |
| `get_captured_stones()` | Method | Return (black, white) captures |
| `save_to_file(path)` | Method | Write go format |
| `load_from_file(path)` | Method | Parse go format |

### 9.5 `GameFactory.py`

| Element | Type | Description |
|---------|------|-------------|
| `GameFactory` | Class | Static factory |
| `create_game(game_type)` | Static | Return Game or None |
| `get_supported_games()` | Static | Return ["gomoku", "go"] |

### 9.6 `ConsoleClient.py`

| Element | Type | Description |
|---------|------|-------------|
| `ConsoleClient` | Class | Text-based UI |
| `HINT_LINE` | Class Attr | Command hint string |
| `_game` | Instance Attr | Current Game instance |
| `_game_type` | Instance Attr | "gomoku" or "go" |
| `_show_hints` | Instance Attr | Toggle hint display |
| `_max_undos_per_game` | Instance Attr | Limit (3) |
| `_undo_count` | Instance Attr | Current session count |
| `run()` | Method | Entry point |
| `_get_game_type()` | Method | Prompt for game selection |
| `_get_board_size()` | Method | Prompt for size |
| `_game_loop()` | Method | Main interaction loop |
| `_print_board()` | Method | Display board with coords |
| `_execute_command(cmd)` | Method | Parse and dispatch command |
| `_print_result()` | Method | Display game outcome |
| `_print_help()` | Method | Display help text |
| `main()` | Function | Create client and run |

### 9.7 `GuiClient.py`

| Element | Type | Description |
|---------|------|-------------|
| `GuiClient` | Class | Tkinter-based UI |
| `CELL_SIZE` | Class Attr | 30 pixels |
| `STONE_RADIUS` | Class Attr | 12 pixels |
| `PADDING` | Class Attr | 20 pixels |
| `_game`, `_game_type`, `_board_size` | Instance Attrs | Game state |
| `_max_undos_per_game`, `_undo_count` | Instance Attrs | Undo tracking |
| `_root`, `_canvas` | Instance Attrs | Tkinter widgets |
| `_build_ui()` | Method | Create all widgets |
| `_on_game_type_changed()` | Method | Update size options |
| `_set_game_buttons_state(state)` | Method | Enable/disable buttons |
| `_start_game()` | Method | Initialize new game |
| `_update_display()` | Method | Refresh all UI |
| `_draw_board()` | Method | Render grid and stones |
| `_draw_star_points(size)` | Method | Go star positions |
| `_draw_stone(x, y, cell)` | Method | Render single stone |
| `_draw_coordinates(size)` | Method | Render axis labels |
| `_update_player_label()` | Method | Update current player |
| `_update_status_label()` | Method | Update game status |
| `_update_undo_counter_label()` | Method | Update undo count |
| `_show_message(msg)` | Method | Display error/info |
| `_on_canvas_click(event)` | Method | Handle board click |
| `_on_undo/pass/resign/save/load()` | Methods | Button handlers |
| `run()` | Method | Start mainloop |
| `run_gui()` | Function | Entry point |

### 9.8 Entry Points

| File | Function | Description |
|------|----------|-------------|
| `main.py` | `main()` (via import) | Start console client |
| `main_gui.py` | `run_gui()` (via import) | Start GUI client |

### 9.9 Tests

| File | Tests |
|------|-------|
| `smoke-test-1.py` | `test_board_basic()` – Board init, bounds, get/set |
| `smoke-test-2.py` | `test_basic_flow()` – Move, undo, illegal move |
| | `test_win_condition()` – Horizontal five-in-a-row |
| | `test_draw()` – 3×3 board fills without winner |

---

*End of Phase 1 Status Snapshot*
