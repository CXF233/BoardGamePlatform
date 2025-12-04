"""Game recorder for recording and persisting move history.

This module provides a reusable recorder component that tracks all moves
(move/pass/resign) during a game session and can serialize them to JSON.

Classes:
    - MoveRecord: Data class representing a single move
    - GameRecorder: Recorder that accumulates moves and saves to file
"""

import json
from dataclasses import asdict, dataclass

from Game import Player


@dataclass
class MoveRecord:
    """Represents a single recorded move in a game."""

    game_type: str  # "gomoku", "go", or "reversi"
    player: str  # "black" or "white"
    action: str  # "move", "pass", or "resign"
    x: int | None  # column index (0-based), for "move" only
    y: int | None  # row index (0-based), for "move" only
    move_index: int  # 0-based index of the move in this game


class GameRecorder:
    """Records move history for a game session.

    This component is designed to be used by game clients (Console, GUI)
    to track all moves made during a game. It does not modify the Game
    instance itself.

    Usage:
        recorder = GameRecorder()
        recorder.start_new_game("reversi", 8, "alice", "bob")
        recorder.record_move(Player.BLACK, "move", 3, 2)
        recorder.record_move(Player.WHITE, "move", 2, 3)
        recorder.save_to_file("game.replay.json")
    """

    def __init__(self) -> None:
        """Initialize an empty game recorder."""
        self._moves: list[MoveRecord] = []
        self._game_type: str = ""
        self._board_size: int = 0
        self._black_username: str | None = None
        self._white_username: str | None = None

    @property
    def game_type(self) -> str:
        """Get the current game type."""
        return self._game_type

    @property
    def board_size(self) -> int:
        """Get the current board size."""
        return self._board_size

    @property
    def black_username(self) -> str | None:
        """Get the black player's username."""
        return self._black_username

    @property
    def white_username(self) -> str | None:
        """Get the white player's username."""
        return self._white_username

    @property
    def move_count(self) -> int:
        """Get the number of recorded moves."""
        return len(self._moves)

    def start_new_game(
        self,
        game_type: str,
        board_size: int,
        black_username: str | None = None,
        white_username: str | None = None,
    ) -> None:
        """
        Start recording a new game, clearing any previous history.

        Args:
            game_type: The type of game ("gomoku", "go", "reversi").
            board_size: The size of the board (e.g., 8, 9, 13, 15, 19).
            black_username: Username of the black player (None for guest).
            white_username: Username of the white player (None for guest).
        """
        self._moves.clear()
        self._game_type = game_type
        self._board_size = board_size
        self._black_username = black_username
        self._white_username = white_username

    def record_move(
        self,
        player: Player,
        action: str,
        x: int | None = None,
        y: int | None = None,
    ) -> None:
        """
        Record a single move, pass, or resign action.

        Args:
            player: The player who made the action (Player.BLACK or Player.WHITE).
            action: The type of action ("move", "pass", or "resign").
            x: The x-coordinate (column) for "move" actions, None otherwise.
            y: The y-coordinate (row) for "move" actions, None otherwise.
        """
        player_str = "black" if player == Player.BLACK else "white"
        move_index = len(self._moves)

        record = MoveRecord(
            game_type=self._game_type,
            player=player_str,
            action=action,
            x=x,
            y=y,
            move_index=move_index,
        )
        self._moves.append(record)

    def to_dict(self) -> dict:
        """
        Convert the recorded game to a JSON-serializable dictionary.

        Returns:
            A dictionary containing game metadata and move list.
        """
        return {
            "game_type": self._game_type,
            "board_size": self._board_size,
            "black_username": self._black_username,
            "white_username": self._white_username,
            "moves": [asdict(move) for move in self._moves],
        }

    def save_to_file(self, path: str) -> bool:
        """
        Save the recorded game to a JSON file.

        Args:
            path: The file path to save to.

        Returns:
            True on success, False if an error occurred.
        """
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(self.to_dict(), f, indent=2, ensure_ascii=False)
            return True
        except (IOError, OSError):
            return False

    def get_moves(self) -> list[MoveRecord]:
        """
        Get a copy of all recorded moves.

        Returns:
            A list of MoveRecord objects.
        """
        return list(self._moves)
