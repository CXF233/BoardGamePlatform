"""Simple AI implementations for Reversi.

This module provides AI functions for the ReversiGame. Implements:
  - Level 1 AI: Random legal move selection
  - Level 2 AI: Positional weighted evaluation

Functions:
    - choose_random_move: Level 1 AI that picks a random legal move
    - choose_weighted_move: Level 2 AI that uses positional weights
"""

import copy
from random import choice
from typing import TYPE_CHECKING

from Board import Cell

if TYPE_CHECKING:
    from ReversiGame import ReversiGame


# Position weights for 8x8 Reversi board
# Corners are highly valuable, X-squares (diagonal to corners) are dangerous
# Edges are moderately good, center is neutral
POSITION_WEIGHTS: list[list[int]] = [
    [100, -20, 10, 5, 5, 10, -20, 100],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [10, -2, 1, 1, 1, 1, -2, 10],
    [5, -2, 1, 1, 1, 1, -2, 5],
    [5, -2, 1, 1, 1, 1, -2, 5],
    [10, -2, 1, 1, 1, 1, -2, 10],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [100, -20, 10, 5, 5, 10, -20, 100],
]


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


def choose_weighted_move(game: "ReversiGame") -> tuple[int, int] | None:
    """
    Choose the best legal move using positional weights (Level 2 AI).

    This AI evaluates each legal move by simulating it on a copy of the game
    and scoring the resulting board position using a static weight table.
    Corners are highly valued, while dangerous X-squares (diagonal to corners)
    are avoided.

    Args:
        game: The ReversiGame instance to analyze.

    Returns:
        A tuple (x, y) representing the best move based on positional scoring,
        or None if the game is not running or there are no legal moves.
    """
    if not game.is_running():
        return None

    current_player = game.get_current_player()
    legal_moves = game.get_legal_moves(current_player)

    if not legal_moves:
        return None

    player_cell = current_player.to_cell()
    best_score = float("-inf")
    best_moves: list[tuple[int, int]] = []

    for x, y in legal_moves:
        # Deep copy the game to simulate the move
        game_copy = copy.deepcopy(game)
        game_copy.play_move(x, y)

        # Evaluate the board for the original player
        score = _evaluate_board(game_copy, player_cell)

        if score > best_score:
            best_score = score
            best_moves = [(x, y)]
        elif score == best_score:
            best_moves.append((x, y))

    # Randomly pick among equally-scored best moves
    return choice(best_moves)


def _evaluate_board(game: "ReversiGame", player_cell: Cell) -> int:
    """
    Evaluate the board position for a given player using positional weights.

    Args:
        game: The ReversiGame instance to evaluate.
        player_cell: The Cell value (BLACK or WHITE) of the player to score for.

    Returns:
        The total weighted score of all stones belonging to the player.
    """
    board = game.get_board()
    score = 0

    for y in range(8):
        for x in range(8):
            if board.get(x, y) == player_cell:
                score += POSITION_WEIGHTS[y][x]

    return score
