from .Board import Board, Cell
from .Game import Game, GameStatus, Player


class GomokuGame(Game):
    """
    Gomoku (Five in a Row) game implementation.

    The goal is to place 5 or more stones in a row (horizontally,
    vertically, or diagonally) to win.
    """

    # Directions for checking five-in-a-row: (dx, dy)
    # We only need 4 directions since we check both ways from the placed stone
    DIRECTIONS = [
        (1, 0),  # horizontal
        (0, 1),  # vertical
        (1, 1),  # main diagonal (top-left to bottom-right)
        (1, -1),  # anti-diagonal (bottom-left to top-right)
    ]

    def __init__(self):
        """Initialize the Gomoku game."""
        super().__init__()
        self._move_history: list[tuple[int, int, Player]] = []

    def start(self, board_size: int) -> None:
        """
        Start a new Gomoku game with the given board size.

        Args:
            board_size: The dimension of the board (typically 15 for Gomoku).
                        Should be between 8 and 19.
        """
        if board_size < 8 or board_size > 19:
            raise ValueError("Board size must be between 8 and 19.")

        self._board = Board(board_size)
        self._status = GameStatus.RUNNING
        self._current_player = Player.BLACK
        self._move_history.clear()

    def play_move(self, x: int, y: int) -> bool:
        """
        Place a stone at (x, y) for the current player.

        Args:
            x: The x-coordinate (column).
            y: The y-coordinate (row).

        Returns:
            True if the move was valid and executed, False otherwise.
        """
        # Check if game is still running
        if not self.is_running():
            return False

        # Check if position is valid
        if self._board is None:
            return False

        if not self._board.is_inside(x, y):
            return False

        # Check if cell is empty
        if self._board.get(x, y) != Cell.EMPTY:
            return False

        # Place the stone
        self._board.set(x, y, self._current_player.to_cell())

        # Record the move in history
        self._move_history.append((x, y, self._current_player))

        # Check for win
        if self._check_win(x, y):
            self._status = (
                GameStatus.BLACK_WIN
                if self._current_player == Player.BLACK
                else GameStatus.WHITE_WIN
            )
            return True

        # Check for draw (board is full)
        if self._is_board_full():
            self._status = GameStatus.DRAW
            return True

        # Switch to the other player
        self._current_player = self._current_player.opposite()
        return True

    def pass_turn(self) -> bool:
        """
        Pass the current turn. Not supported in Gomoku.

        Returns:
            Always False since Gomoku does not support passing.
        """
        return False

    def undo(self) -> bool:
        """
        Undo the last move.

        Returns:
            True if undo was successful, False if no moves to undo.
        """
        if not self._move_history:
            return False

        if self._board is None:
            return False

        # Pop the last move
        x, y, player = self._move_history.pop()

        # Restore the cell to empty
        self._board.set(x, y, Cell.EMPTY)

        # Restore the current player to the one who made the undone move
        self._current_player = player

        # Reset game status to running (in case the game had ended)
        self._status = GameStatus.RUNNING

        return True

    def resign(self) -> None:
        """
        Current player resigns the game.
        The opponent wins.
        """
        if not self.is_running():
            return

        if self._current_player == Player.BLACK:
            self._status = GameStatus.BLACK_RESIGNED
        else:
            self._status = GameStatus.WHITE_RESIGNED

    def _check_win(self, x: int, y: int) -> bool:
        """
        Check if the current player wins after placing a stone at (x, y).

        Args:
            x: The x-coordinate of the last placed stone.
            y: The y-coordinate of the last placed stone.

        Returns:
            True if the current player has 5 or more in a row.
        """
        if self._board is None:
            return False

        current_cell = self._current_player.to_cell()

        for dx, dy in self.DIRECTIONS:
            count = 1  # Count the stone just placed

            # Count in the positive direction
            count += self._count_in_direction(x, y, dx, dy, current_cell)

            # Count in the negative direction
            count += self._count_in_direction(x, y, -dx, -dy, current_cell)

            if count >= 5:
                return True

        return False

    def _count_in_direction(self, x: int, y: int, dx: int, dy: int, cell: Cell) -> int:
        """
        Count consecutive stones of the same color in a direction.

        Args:
            x: Starting x-coordinate.
            y: Starting y-coordinate.
            dx: X direction increment.
            dy: Y direction increment.
            cell: The cell color to count.

        Returns:
            Number of consecutive stones (not including the starting position).
        """
        if self._board is None:
            return 0

        count = 0
        nx, ny = x + dx, y + dy

        while self._board.is_inside(nx, ny) and self._board.get(nx, ny) == cell:
            count += 1
            nx += dx
            ny += dy

        return count

    def _is_board_full(self) -> bool:
        """
        Check if the board is completely filled.

        Returns:
            True if no empty cells remain, False otherwise.
        """
        if self._board is None:
            return False

        size = self._board.size
        for y in range(size):
            for x in range(size):
                if self._board.get(x, y) == Cell.EMPTY:
                    return False
        return True

    def get_move_count(self) -> int:
        """
        Get the number of moves played so far.

        Returns:
            The number of moves in the history.
        """
        return len(self._move_history)
