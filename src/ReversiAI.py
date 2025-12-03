"""Simple AI implementations for Reversi.

This module provides AI functions for the ReversiGame. Currently implements
a Level 1 AI that chooses a random legal move.

Functions:
    - choose_random_move: Level 1 AI that picks a random legal move
"""

from random import choice
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    from ReversiGame import ReversiGame


def choose_random_move(game: "ReversiGame") -> tuple[int, int] | None:
    """
    Choose a random legal move for the current player (Level 1 AI).

    This is a very basic AI that simply picks one of the available legal
    moves at random. It does not evaluate board positions or look ahead.

    Args:
        game: The ReversiGame instance to analyze.

    Returns:
        A tuple (x, y) representing a randomly chosen legal move,
        or None if the game is not running or there are no legal moves.
    """
    if not game.is_running():
        return None

    current_player = game.get_current_player()
    legal_moves = game.get_legal_moves(current_player)

    if not legal_moves:
        return None

    return choice(legal_moves)
