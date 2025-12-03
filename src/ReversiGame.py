"""Reversi (Othello) game implementation.

This module provides `ReversiGame` implementing the `Game` interface
using the project's `Board`, `Cell`, `Player` and `GameStatus` types.

File format for save/load:
Line 1: "reversi"
Line 2: board size (8)
Line 3: current player ("black" or "white")
Lines 4-11: 8 rows of board using '.', 'X', 'O'
"""

from dataclasses import dataclass
from typing import List, Tuple

from Board import Board, Cell
from Game import Game, GameStatus, Player


@dataclass
class ReversiSnapshot:
    board: Board
    current_player: Player
    status: GameStatus
    consecutive_no_move_passes: int


class ReversiGame(Game):
    """Reversi game implementation.

    Rules implemented:
      - fixed 8x8 board
      - standard initial 4 stones in center
      - flipping in 8 directions
      - pass allowed only when current player has no legal moves
      - game ends when board full or consecutive two passes
      - supports undo via snapshots
    """

    # 8 directions
    _DIRECTIONS: List[Tuple[int, int]] = [
        (-1, -1),
        (0, -1),
        (1, -1),
        (-1, 0),
        (1, 0),
        (-1, 1),
        (0, 1),
        (1, 1),
    ]

    def __init__(self):
        super().__init__()
        self._history: List[ReversiSnapshot] = []
        self._consecutive_no_move_passes: int = 0

    def start(self, board_size: int) -> None:
        if board_size != 8:
            raise ValueError("Reversi requires an 8x8 board")

        self._board = Board(8)
        self._status = GameStatus.RUNNING
        self._current_player = Player.BLACK
        self._history.clear()
        self._consecutive_no_move_passes = 0

        # standard initial position
        # coordinates: (3,3)=WHITE, (4,3)=BLACK, (3,4)=BLACK, (4,4)=WHITE
        self._board.set(3, 3, Player.WHITE.to_cell())
        self._board.set(4, 3, Player.BLACK.to_cell())
        self._board.set(3, 4, Player.BLACK.to_cell())
        self._board.set(4, 4, Player.WHITE.to_cell())

    def _find_flips(self, x: int, y: int, player: Player) -> List[Tuple[int, int]]:
        """Return list of opponent coordinates that would be flipped for move (x,y)."""
        flips: List[Tuple[int, int]] = []
        if self._board is None:
            return flips

        player_cell = player.to_cell()
        opponent_cell = player.opposite().to_cell()

        for dx, dy in self._DIRECTIONS:
            nx, ny = x + dx, y + dy
            line: List[Tuple[int, int]] = []

            # first cell in this direction must be opponent
            while (
                self._board.is_inside(nx, ny)
                and self._board.get(nx, ny) == opponent_cell
            ):
                line.append((nx, ny))
                nx += dx
                ny += dy

            if not line:
                continue

            # now we must have a player's stone to close the line
            if self._board.is_inside(nx, ny) and self._board.get(nx, ny) == player_cell:
                flips.extend(line)

        return flips

    def _get_legal_moves(self, player: Player) -> List[Tuple[int, int]]:
        moves: List[Tuple[int, int]] = []
        if self._board is None:
            return moves

        size = self._board.size
        for y in range(size):
            for x in range(size):
                if self._board.get(x, y) != Cell.EMPTY:
                    continue
                if self._find_flips(x, y, player):
                    moves.append((x, y))

        return moves

    def play_move(self, x: int, y: int) -> bool:
        if not self.is_running():
            return False

        if self._board is None:
            return False

        if not self._board.is_inside(x, y):
            return False

        if self._board.get(x, y) != Cell.EMPTY:
            return False

        flips = self._find_flips(x, y, self._current_player)
        if not flips:
            return False

        # save snapshot before changing state
        self._push_snapshot()

        # place stone and apply flips
        cell = self._current_player.to_cell()
        self._board.set(x, y, cell)
        for fx, fy in flips:
            self._board.set(fx, fy, cell)

        # successful move resets consecutive passes
        self._consecutive_no_move_passes = 0

        # switch player
        self._current_player = self._current_player.opposite()

        # check end condition: full board
        if self._is_board_full():
            self._finalize_game()

        return True

    def pass_turn(self) -> bool:
        if not self.is_running():
            return False

        if self._board is None:
            return False

        legal = self._get_legal_moves(self._current_player)
        if legal:
            return False

        # allowed to pass: save snapshot and switch
        self._push_snapshot()
        self._consecutive_no_move_passes += 1
        self._current_player = self._current_player.opposite()

        if self._consecutive_no_move_passes >= 2:
            self._finalize_game()

        return True

    def _push_snapshot(self) -> None:
        if self._board is None:
            return
        snap = ReversiSnapshot(
            board=self._board.copy(),
            current_player=self._current_player,
            status=self._status,
            consecutive_no_move_passes=self._consecutive_no_move_passes,
        )
        self._history.append(snap)

    def undo(self) -> bool:
        if not self._history:
            return False

        snap = self._history.pop()
        self._board = snap.board
        self._current_player = snap.current_player
        self._status = snap.status
        self._consecutive_no_move_passes = snap.consecutive_no_move_passes
        return True

    def resign(self) -> None:
        if not self.is_running():
            return

        if self._current_player == Player.BLACK:
            self._status = GameStatus.BLACK_RESIGNED
        else:
            self._status = GameStatus.WHITE_RESIGNED

    def _is_board_full(self) -> bool:
        if self._board is None:
            return False

        size = self._board.size
        for y in range(size):
            for x in range(size):
                if self._board.get(x, y) == Cell.EMPTY:
                    return False
        return True

    def _finalize_game(self) -> None:
        # count stones and set status
        if self._board is None:
            return

        black = 0
        white = 0
        size = self._board.size
        for y in range(size):
            for x in range(size):
                c = self._board.get(x, y)
                if c == Cell.BLACK:
                    black += 1
                elif c == Cell.WHITE:
                    white += 1

        if black > white:
            self._status = GameStatus.BLACK_WIN
        elif white > black:
            self._status = GameStatus.WHITE_WIN
        else:
            self._status = GameStatus.DRAW

    def save_to_file(self, path: str) -> bool:
        if self._board is None:
            return False

        try:
            with open(path, "w") as f:
                f.write("reversi\n")
                f.write(f"{self._board.size}\n")
                player_str = (
                    "black" if self._current_player == Player.BLACK else "white"
                )
                f.write(f"{player_str}\n")
                for y in range(self._board.size):
                    row = "".join(
                        self._board.get(x, y).value for x in range(self._board.size)
                    )
                    f.write(f"{row}\n")
            return True
        except (IOError, OSError):
            return False

    def load_from_file(self, path: str) -> bool:
        try:
            with open(path, "r") as f:
                lines = f.read().splitlines()

            if len(lines) < 11:
                return False

            if lines[0].strip().lower() != "reversi":
                return False

            try:
                size = int(lines[1].strip())
            except ValueError:
                return False

            if size != 8:
                return False

            player_str = lines[2].strip().lower()
            if player_str == "black":
                current_player = Player.BLACK
            elif player_str == "white":
                current_player = Player.WHITE
            else:
                return False

            new_board = Board(size)
            for y in range(size):
                row = lines[3 + y]
                if len(row) != size:
                    return False
                for x, ch in enumerate(row):
                    if ch == ".":
                        new_board.set(x, y, Cell.EMPTY)
                    elif ch == "X":
                        new_board.set(x, y, Cell.BLACK)
                    elif ch == "O":
                        new_board.set(x, y, Cell.WHITE)
                    else:
                        return False

            # apply parsed state
            self._board = new_board
            self._current_player = current_player
            self._status = GameStatus.RUNNING
            self._history.clear()
            self._consecutive_no_move_passes = 0
            return True
        except (IOError, OSError):
            return False

    # expose the helper for external checks (per spec)
    def get_legal_moves(self, player: Player) -> List[Tuple[int, int]]:
        return self._get_legal_moves(player)
