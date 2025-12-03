"""Board utilities: a small square board and cell enums used by games.

This module provides the `Cell` enum for representing empty/black/white
stones and the `Board` class which is a minimal square board used by the
game implementations (Go, Gomoku).

Classes:
    - Cell: Enum for cell contents (EMPTY, BLACK, WHITE)
    - Board: Mutable square grid with helpers for get/set and copying
"""

from enum import Enum


class Cell(Enum):
    """Represents the state of a cell on the board."""

    EMPTY = "."
    BLACK = "X"
    WHITE = "O"


class Board:
    """A simple square board for board games."""

    def __init__(self, size: int):
        """
        Initialize a square board of given size.

        Args:
            size: The dimension of the board (size x size).
        """
        self._size = size
        self._grid: list[list[Cell]] = [
            [Cell.EMPTY for _ in range(size)] for _ in range(size)
        ]

    @property
    def size(self) -> int:
        """Return the size of the board."""
        return self._size

    def is_inside(self, x: int, y: int) -> bool:
        """
        Check if the given coordinates are within the board boundaries.

        Args:
            x: The x-coordinate (column).
            y: The y-coordinate (row).

        Returns:
            True if (x, y) is inside the board, False otherwise.
        """
        return 0 <= x < self._size and 0 <= y < self._size

    def get(self, x: int, y: int) -> Cell:
        """
        Get the cell value at the given coordinates.

        Args:
            x: The x-coordinate (column).
            y: The y-coordinate (row).

        Returns:
            The Cell value at (x, y).

        Raises:
            IndexError: If (x, y) is outside the board.
        """
        if not self.is_inside(x, y):
            raise IndexError(f"Position ({x}, {y}) is outside the board.")
        return self._grid[y][x]

    def set(self, x: int, y: int, value: Cell) -> None:
        """
        Set the cell value at the given coordinates.

        Args:
            x: The x-coordinate (column).
            y: The y-coordinate (row).
            value: The Cell value to set.

        Raises:
            IndexError: If (x, y) is outside the board.
        """
        if not self.is_inside(x, y):
            raise IndexError(f"Position ({x}, {y}) is outside the board.")
        self._grid[y][x] = value

    def copy(self) -> "Board":
        """
        Create a deep copy of the board.

        Returns:
            A new Board instance with the same state.
        """
        new_board = Board(self._size)
        for y in range(self._size):
            for x in range(self._size):
                new_board._grid[y][x] = self._grid[y][x]
        return new_board

    def clear(self) -> None:
        """Reset all cells to EMPTY."""
        for y in range(self._size):
            for x in range(self._size):
                self._grid[y][x] = Cell.EMPTY
