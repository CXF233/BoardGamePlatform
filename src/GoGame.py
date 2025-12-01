"""
Implement a simplified GoGame that implements the Game interface.

This implementation includes:
- Basic move rules with capture logic
- No self-capture allowed
- Pass and double-pass to end the game
- Simple scoring: stones on board + captured stones
- Undo with full state snapshots
- Save/load to text file

Ko and super-ko rules are ignored for this coursework.
"""

from dataclasses import dataclass

from Board import Board, Cell
from Game import Game, GameStatus, Player


@dataclass
class GoSnapshot:
    """A snapshot of the game state for undo functionality."""

    board: Board
    current_player: Player
    captured_by_black: int
    captured_by_white: int
    consecutive_passes: int
    status: GameStatus


class GoGame(Game):
    """
    Simplified Go game implementation.

    Implements basic Go rules including captures, passing, and simple scoring.
    Ko rule is not implemented for simplicity.
    """

    # Valid board sizes for Go
    VALID_SIZES = {9, 13, 19}

    # Directions for finding adjacent cells
    DIRECTIONS = [(0, 1), (0, -1), (1, 0), (-1, 0)]

    def __init__(self):
        """Initialize the Go game."""
        super().__init__()
        self._captured_by_black: int = 0  # Stones captured by Black
        self._captured_by_white: int = 0  # Stones captured by White
        self._consecutive_passes: int = 0
        self._history: list[GoSnapshot] = []

    def start(self, board_size: int) -> None:
        """
        Start a new Go game with the given board size.

        Args:
            board_size: The dimension of the board (9, 13, or 19).
        """
        if board_size not in self.VALID_SIZES:
            raise ValueError("Board size must be 9, 13, or 19 for Go.")

        self._board = Board(board_size)
        self._status = GameStatus.RUNNING
        self._current_player = Player.BLACK
        self._captured_by_black = 0
        self._captured_by_white = 0
        self._consecutive_passes = 0
        self._history.clear()

    def play_move(self, x: int, y: int) -> bool:
        """
        Place a stone at (x, y) for the current player.

        Args:
            x: The x-coordinate (column).
            y: The y-coordinate (row).

        Returns:
            True if the move was valid and executed, False otherwise.
        """
        if not self.is_running():
            return False

        if self._board is None:
            return False

        if not self._board.is_inside(x, y):
            return False

        if self._board.get(x, y) != Cell.EMPTY:
            return False

        # Save snapshot before making the move
        self._save_snapshot()

        # Place the stone
        current_cell = self._current_player.to_cell()
        self._board.set(x, y, current_cell)

        # Capture opponent stones
        opponent_cell = self._current_player.opposite().to_cell()
        captured = self._capture_dead_groups(x, y, opponent_cell)

        # Update capture count
        if self._current_player == Player.BLACK:
            self._captured_by_black += captured
        else:
            self._captured_by_white += captured

        # Check for self-capture (suicide)
        if self._get_group_liberties(x, y) == 0:
            # Illegal move - restore from snapshot
            self._restore_snapshot()
            return False

        # Reset consecutive passes
        self._consecutive_passes = 0

        # Switch player
        self._current_player = self._current_player.opposite()

        return True

    def pass_turn(self) -> bool:
        """
        Pass the current turn.

        Returns:
            True if pass was executed successfully.
        """
        if not self.is_running():
            return False

        # Save snapshot before passing
        self._save_snapshot()

        self._consecutive_passes += 1

        # Check for game end (two consecutive passes)
        if self._consecutive_passes >= 2:
            self._end_game_by_scoring()
            return True

        # Switch player
        self._current_player = self._current_player.opposite()

        return True

    def undo(self) -> bool:
        """
        Undo the last move or pass.

        Returns:
            True if undo was successful, False if no history to undo.
        """
        if not self._history:
            return False

        snapshot = self._history.pop()

        self._board = snapshot.board
        self._current_player = snapshot.current_player
        self._captured_by_black = snapshot.captured_by_black
        self._captured_by_white = snapshot.captured_by_white
        self._consecutive_passes = snapshot.consecutive_passes
        self._status = snapshot.status

        return True

    def resign(self) -> None:
        """Current player resigns the game."""
        if not self.is_running():
            return

        if self._current_player == Player.BLACK:
            self._status = GameStatus.BLACK_RESIGNED
        else:
            self._status = GameStatus.WHITE_RESIGNED

    def save_to_file(self, path: str) -> bool:
        """
        Save the current game state to a text file.

        File format:
            Line 1: "go"
            Line 2: board size N
            Line 3: current player ("black" or "white")
            Line 4: captured_by_black captured_by_white
            Next N lines: board rows (. for empty, X for black, O for white)

        Args:
            path: The file path to save to.

        Returns:
            True on success, False on failure.
        """
        if self._board is None:
            return False

        try:
            with open(path, "w") as f:
                # Line 1: game type
                f.write("go\n")

                # Line 2: board size
                size = self._board.size
                f.write(f"{size}\n")

                # Line 3: current player
                player_str = (
                    "black" if self._current_player == Player.BLACK else "white"
                )
                f.write(f"{player_str}\n")

                # Line 4: captured stones
                f.write(f"{self._captured_by_black} {self._captured_by_white}\n")

                # Next N lines: board state
                for y in range(size):
                    row = "".join(self._board.get(x, y).value for x in range(size))
                    f.write(f"{row}\n")

            return True
        except (IOError, OSError):
            return False

    def load_from_file(self, path: str) -> bool:
        """
        Load game state from a text file.

        Args:
            path: The file path to load from.

        Returns:
            True on success, False on failure.
        """
        try:
            with open(path, "r") as f:
                lines = f.read().splitlines()

            # Validate minimum number of lines
            if len(lines) < 5:
                return False

            # Line 1: validate game type
            if lines[0].strip().lower() != "go":
                return False

            # Line 2: parse board size
            try:
                size = int(lines[1].strip())
            except ValueError:
                return False

            if size not in self.VALID_SIZES:
                return False

            # Validate we have enough lines for the board
            if len(lines) < 4 + size:
                return False

            # Line 3: parse current player
            player_str = lines[2].strip().lower()
            if player_str == "black":
                current_player = Player.BLACK
            elif player_str == "white":
                current_player = Player.WHITE
            else:
                return False

            # Line 4: parse captured stones
            try:
                captures = lines[3].strip().split()
                if len(captures) != 2:
                    return False
                captured_by_black = int(captures[0])
                captured_by_white = int(captures[1])
            except ValueError:
                return False

            # Parse board lines
            new_board = Board(size)
            for y in range(size):
                row = lines[4 + y]
                if len(row) != size:
                    return False

                for x, char in enumerate(row):
                    if char == ".":
                        new_board.set(x, y, Cell.EMPTY)
                    elif char == "X":
                        new_board.set(x, y, Cell.BLACK)
                    elif char == "O":
                        new_board.set(x, y, Cell.WHITE)
                    else:
                        return False

            # Successfully parsed - update game state
            self._board = new_board
            self._current_player = current_player
            self._captured_by_black = captured_by_black
            self._captured_by_white = captured_by_white
            self._consecutive_passes = 0
            self._status = GameStatus.RUNNING
            self._history.clear()

            return True

        except (IOError, OSError):
            return False

    # -------------------------
    # Private helper methods
    # -------------------------

    def _save_snapshot(self) -> None:
        """Save the current game state to history."""
        if self._board is None:
            return

        snapshot = GoSnapshot(
            board=self._board.copy(),
            current_player=self._current_player,
            captured_by_black=self._captured_by_black,
            captured_by_white=self._captured_by_white,
            consecutive_passes=self._consecutive_passes,
            status=self._status,
        )
        self._history.append(snapshot)

    def _restore_snapshot(self) -> None:
        """Restore the last snapshot (used for undoing illegal moves)."""
        if self._history:
            snapshot = self._history.pop()
            self._board = snapshot.board
            self._current_player = snapshot.current_player
            self._captured_by_black = snapshot.captured_by_black
            self._captured_by_white = snapshot.captured_by_white
            self._consecutive_passes = snapshot.consecutive_passes
            self._status = snapshot.status

    def _get_group(self, x: int, y: int) -> set[tuple[int, int]]:
        """
        Find all stones in the same group as the stone at (x, y).

        Args:
            x: The x-coordinate.
            y: The y-coordinate.

        Returns:
            A set of (x, y) coordinates of all stones in the group.
        """
        if self._board is None:
            return set()

        color = self._board.get(x, y)
        if color == Cell.EMPTY:
            return set()

        group: set[tuple[int, int]] = set()
        stack = [(x, y)]

        while stack:
            cx, cy = stack.pop()
            if (cx, cy) in group:
                continue
            if not self._board.is_inside(cx, cy):
                continue
            if self._board.get(cx, cy) != color:
                continue

            group.add((cx, cy))
            for dx, dy in self.DIRECTIONS:
                stack.append((cx + dx, cy + dy))

        return group

    def _get_group_liberties(self, x: int, y: int) -> int:
        """
        Count the liberties (empty adjacent cells) of the group at (x, y).

        Args:
            x: The x-coordinate.
            y: The y-coordinate.

        Returns:
            The number of liberties.
        """
        if self._board is None:
            return 0

        group = self._get_group(x, y)
        if not group:
            return 0

        liberties: set[tuple[int, int]] = set()
        for gx, gy in group:
            for dx, dy in self.DIRECTIONS:
                nx, ny = gx + dx, gy + dy
                if self._board.is_inside(nx, ny) and self._board.get(nx, ny) == Cell.EMPTY:
                    liberties.add((nx, ny))

        return len(liberties)

    def _capture_dead_groups(self, x: int, y: int, opponent_cell: Cell) -> int:
        """
        Capture any opponent groups adjacent to (x, y) that have zero liberties.

        Args:
            x: The x-coordinate of the placed stone.
            y: The y-coordinate of the placed stone.
            opponent_cell: The cell color of the opponent.

        Returns:
            The number of stones captured.
        """
        if self._board is None:
            return 0

        captured = 0
        checked: set[tuple[int, int]] = set()

        for dx, dy in self.DIRECTIONS:
            nx, ny = x + dx, y + dy
            if not self._board.is_inside(nx, ny):
                continue
            if (nx, ny) in checked:
                continue
            if self._board.get(nx, ny) != opponent_cell:
                continue

            group = self._get_group(nx, ny)
            checked.update(group)

            if self._get_group_liberties(nx, ny) == 0:
                # Remove the group
                for gx, gy in group:
                    self._board.set(gx, gy, Cell.EMPTY)
                captured += len(group)

        return captured

    def _count_stones(self, cell: Cell) -> int:
        """
        Count the number of stones of a given color on the board.

        Args:
            cell: The cell color to count.

        Returns:
            The number of stones.
        """
        if self._board is None:
            return 0

        count = 0
        size = self._board.size
        for y in range(size):
            for x in range(size):
                if self._board.get(x, y) == cell:
                    count += 1
        return count

    def _end_game_by_scoring(self) -> None:
        """
        End the game and determine the winner by simple scoring.

        Score = stones on board + captured stones
        """
        black_stones = self._count_stones(Cell.BLACK)
        white_stones = self._count_stones(Cell.WHITE)

        score_black = black_stones + self._captured_by_black
        score_white = white_stones + self._captured_by_white

        if score_black > score_white:
            self._status = GameStatus.BLACK_WIN
        elif score_white > score_black:
            self._status = GameStatus.WHITE_WIN
        else:
            self._status = GameStatus.DRAW

    def get_captured_stones(self) -> tuple[int, int]:
        """
        Get the number of captured stones for each player.

        Returns:
            A tuple (captured_by_black, captured_by_white).
        """
        return (self._captured_by_black, self._captured_by_white)
