#!/usr/bin/env python3
"""Reversi AI Battle Script.

This script runs multiple games between Level 1 (random) and Level 2 (weighted)
AIs to empirically compare their performance. It alternates which AI plays as
Black/White to ensure fair comparison.

Usage:
    python3 reversi_ai_battle.py [num_games]

    num_games: Number of games to play (default: 20)
"""

import sys

from Game import GameStatus, Player
from ReversiGame import ReversiGame
from ReversiAI import choose_random_move, choose_weighted_move


def play_game(ai2_is_black: bool) -> str:
    """
    Play a single game between AI1 and AI2.

    Args:
        ai2_is_black: If True, AI2 plays Black; otherwise AI2 plays White.

    Returns:
        "ai2" if AI2 wins, "ai1" if AI1 wins, "draw" if tie.
    """
    game = ReversiGame()
    game.start(8)

    while game.is_running():
        current_player = game.get_current_player()

        # Determine which AI is playing
        if current_player == Player.BLACK:
            use_ai2 = ai2_is_black
        else:
            use_ai2 = not ai2_is_black

        # Get move from appropriate AI
        if use_ai2:
            move = choose_weighted_move(game)
        else:
            move = choose_random_move(game)

        if move is not None:
            game.play_move(move[0], move[1])
        else:
            # No legal move, must pass
            game.pass_turn()

    # Determine winner
    status = game.get_status()

    if status == GameStatus.BLACK_WIN:
        return "ai2" if ai2_is_black else "ai1"
    elif status == GameStatus.WHITE_WIN:
        return "ai1" if ai2_is_black else "ai2"
    else:
        return "draw"


def main(num_games: int = 20) -> None:
    """
    Run multiple games and report statistics.

    Args:
        num_games: Number of games to simulate.
    """
    print(f"Running {num_games} games: AI2 (weighted) vs AI1 (random)")
    print("=" * 50)

    ai2_wins = 0
    ai1_wins = 0
    draws = 0

    for i in range(num_games):
        # Alternate who plays Black
        ai2_is_black = i % 2 == 0
        ai2_color = "Black" if ai2_is_black else "White"

        result = play_game(ai2_is_black)

        if result == "ai2":
            ai2_wins += 1
            result_str = "AI2 wins"
        elif result == "ai1":
            ai1_wins += 1
            result_str = "AI1 wins"
        else:
            draws += 1
            result_str = "Draw"

        print(f"Game {i+1:2}: AI2={ai2_color:<5} -> {result_str}")

    print("=" * 50)
    print(f"Results after {num_games} games:")
    print(f"  AI2 (weighted) wins: {ai2_wins:3} ({100*ai2_wins/num_games:.1f}%)")
    print(f"  AI1 (random) wins:   {ai1_wins:3} ({100*ai1_wins/num_games:.1f}%)")
    print(f"  Draws:               {draws:3} ({100*draws/num_games:.1f}%)")
    print()

    if ai2_wins > ai1_wins:
        print("✓ AI2 (Level 2) is clearly stronger than AI1 (Level 1)!")
    elif ai2_wins == ai1_wins:
        print("≈ Results are tied. Try running more games.")
    else:
        print("✗ AI1 won more games. This is unexpected; check the AI2 implementation.")


if __name__ == "__main__":
    # Allow command-line argument for number of games
    n = 20
    if len(sys.argv) > 1:
        try:
            n = int(sys.argv[1])
        except ValueError:
            print(f"Usage: {sys.argv[0]} [num_games]")
            sys.exit(1)

    main(n)
