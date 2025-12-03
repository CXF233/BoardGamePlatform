"""Smoke test 1 – Board basic operations.

This script verifies fundamental Board/Cell functionality:
  - Board creation and size property
  - is_inside bounds checking
  - get/set cell operations

Run with::

    python -m pytest test/smoke-test-1.py -v
    # or directly
    python test/smoke-test-1.py
"""

from src.Board import Board, Cell


def test_board_basic() -> None:
    """Test Board initialization, boundary checks, and cell read/write."""
    b = Board(8)
    assert b.size == 8

    # 合法范围
    assert b.is_inside(0, 0)
    assert b.is_inside(7, 7)
    assert not b.is_inside(-1, 0)
    assert not b.is_inside(8, 8)

    # 读写一个格子
    b.set(3, 4, Cell.BLACK)
    assert b.get(3, 4) == Cell.BLACK

    print("Board basic tests passed.")


if __name__ == "__main__":
    test_board_basic()
