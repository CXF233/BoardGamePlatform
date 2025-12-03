"""Smoke test 2 – GomokuGame core functionality.

This script verifies:
  - Basic game flow (start, play_move, undo)
  - Win condition detection (five in a row)
  - Draw detection on a small board

Run with::

    python -m pytest test/smoke-test-2.py -v
    # or directly
    python test/smoke-test-2.py
"""

from src.GomokuGame import GomokuGame
from src.Game import GameStatus


def print_board(game: GomokuGame) -> None:
    """Print the game board to stdout (debugging helper)."""
    b = game._board
    for y in range(b.size):
        row = "".join(b.get(x, y).value for x in range(b.size))
        print(row)
    print()


def test_basic_flow() -> None:
    """Test game start, move placement, player switching, undo, and illegal moves."""
    game = GomokuGame()
    game.start(10)

    assert game.is_running()
    assert game._board.size == 10

    # Black plays center
    assert game.play_move(3, 3)
    assert game._current_player.name == "WHITE"

    # White plays next to center
    assert game.play_move(4, 3)
    assert game._current_player.name == "BLACK"

    # Undo last move
    assert game.undo()
    assert game._current_player.name == "WHITE"

    # Illegal move: occupied cell
    assert not game.play_move(3, 3)  # already has black stone

    print("Basic flow test passed!")


def test_win_condition() -> None:
    """Black plays a horizontal five-in-a-row and wins."""
    game = GomokuGame()
    game.start(10)

    moves = [(0, 3), (0, 0), (1, 3), (1, 0), (2, 3), (2, 0), (3, 3), (3, 0), (4, 3)]
    # black moves: (0,3),(1,3),(2,3),(3,3),(4,3)

    for x, y in moves:
        game.play_move(x, y)

    print_board(game)

    assert game._status == GameStatus.BLACK_WIN
    print("Win condition test passed!")


def test_draw() -> None:
    """Force a 3×3 board to fill completely with no five-in-a-row (draw)."""
    game = GomokuGame()
    game.start(3)  # 3x3 small board = easy draw

    # fill 3x3 alternating
    for y in range(3):
        for x in range(3):
            game.play_move(x, y)

    assert game._status == GameStatus.DRAW
    print("Draw test passed!")


if __name__ == "__main__":
    test_basic_flow()
    test_win_condition()
    test_draw()
    print("ALL SMOKE TEST PASSED!")
