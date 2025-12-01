from src.Board import Board, Cell


def test_board_basic():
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
