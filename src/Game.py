"""Abstract game interface and shared enums.

This module defines the common `Game` abstract base class and related
enums (`GameStatus`, `Player`) that the concrete game implementations
(`GoGame`, `GomokuGame`) implement. Clients (console/gui) interact with
games through this interface.
"""

from abc import ABC, abstractmethod
from enum import Enum

from Board import Board, Cell


class GameStatus(Enum):
    """Represents the current status of a game."""

    RUNNING = 0
    BLACK_WIN = 1
    WHITE_WIN = 2
    DRAW = 3
    BLACK_RESIGNED = 4  # Black resigned, White wins
    WHITE_RESIGNED = 5  # White resigned, Black wins


class Player(Enum):
    """Represents a player in the game."""

    BLACK = 1
    WHITE = 2

    def opposite(self) -> "Player":
        """Return the opposite player."""
        return Player.WHITE if self == Player.BLACK else Player.BLACK

    def to_cell(self) -> Cell:
        """Convert player to corresponding cell value."""
        return Cell.BLACK if self == Player.BLACK else Cell.WHITE


class Game(ABC):
    """
    Abstract base class for board games.

    This defines the minimal interface that the console client needs
    to interact with any board game (Go, Gomoku, etc.).
    """

    def __init__(self):
        """Initialize the game with default state."""
        self._board: Board | None = None
        self._status: GameStatus = GameStatus.RUNNING
        self._current_player: Player = Player.BLACK

    @abstractmethod
    def start(self, board_size: int) -> None:
        """
        Start a new game with the given board size.

        Args:
            board_size: The dimension of the board (board_size x board_size).
        """
        pass

    @abstractmethod
    def play_move(self, x: int, y: int) -> bool:
        """
        Place a stone at the given coordinates for the current player.

        Args:
            x: The x-coordinate (column).
            y: The y-coordinate (row).

        Returns:
            True if the move was valid and executed, False otherwise.
        """
        pass

    @abstractmethod
    def pass_turn(self) -> bool:
        """
        Pass the current turn (only meaningful for Go).

        Returns:
            True if pass is allowed and executed, False otherwise.
        """
        pass

    @abstractmethod
    def undo(self) -> bool:
        """
        Undo the last move.

        Returns:
            True if undo was successful, False otherwise.
        """
        pass

    @abstractmethod
    def resign(self) -> None:
        """
        Current player resigns the game.
        """
        pass

    @abstractmethod
    def save_to_file(self, path: str) -> bool:
        """
        Serialize the current game state to a text file.

        Args:
            path: The file path to save to.

        Returns:
            True on success, False on failure.
        """
        pass

    @abstractmethod
    def load_from_file(self, path: str) -> bool:
        """
        Load the game state from a text file and replace the current state.

        Args:
            path: The file path to load from.

        Returns:
            True on success, False on failure.
        """
        pass

    def get_status(self) -> GameStatus:
        """
        Get the current game status.

        Returns:
            The current GameStatus.
        """
        return self._status

    def get_board(self) -> Board:
        """
        Get the current board state.

        Returns:
            The current Board instance.

        Raises:
            RuntimeError: If the game has not been started.
        """
        if self._board is None:
            raise RuntimeError("Game has not been started.")
        return self._board

    def get_current_player(self) -> Player:
        """
        Get the current player.

        Returns:
            The current Player.
        """
        return self._current_player

    def is_running(self) -> bool:
        """
        Check if the game is still running.

        Returns:
            True if the game status is RUNNING, False otherwise.
        """
        return self._status == GameStatus.RUNNING
