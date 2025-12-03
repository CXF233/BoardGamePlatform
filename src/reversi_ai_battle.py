#!/usr/bin/env python3
"""Reversi AI Battle Script.

This script runs multiple games between different AI levels to empirically
compare their performance. It alternates which AI plays as Black/White to
ensure fair comparison.

Supported matchups:
  - ai1 vs ai2: Level 1 (random) vs Level 2 (weighted)
  - ai2 vs ai3: Level 2 (weighted) vs Level 3 (MCTS)
  - ai1 vs ai3: Level 1 (random) vs Level 3 (MCTS)

Usage:
    python3 reversi_ai_battle.py [num_games] [matchup]

    num_games: Number of games to play (default: 20)
    matchup:   Which AIs to compare: "1v2", "2v3", or "1v3" (default: "1v2")

Examples:
    python3 reversi_ai_battle.py 20 1v2   # AI1 vs AI2, 20 games
    python3 reversi_ai_battle.py 10 2v3   # AI2 vs AI3, 10 games
"""

import sys

from Game import GameStatus, Player
from ReversiGame import ReversiGame
from ReversiAI import choose_mcts_move, choose_random_move, choose_weighted_move


def get_ai_move(game: ReversiGame, ai_level: int) -> tuple[int, int] | None:
    """
    Get a move from the specified AI level.

    Args:
        game: The current game state.
        ai_level: 1 for random, 2 for weighted, 3 for MCTS.

    Returns:
        A tuple (x, y) for the move, or None if no legal moves.
    """
    if ai_level == 1:
        return choose_random_move(game)
    elif ai_level == 2:
        return choose_weighted_move(game)
    elif ai_level == 3:
        return choose_mcts_move(game)
    else:
        raise ValueError(f"Unknown AI level: {ai_level}")


def play_game(higher_ai_level: int, lower_ai_level: int, higher_is_black: bool) -> str:
    """
    Play a single game between two AI levels.

    Args:
        higher_ai_level: The stronger AI level (e.g., 2 or 3).
        lower_ai_level: The weaker AI level (e.g., 1 or 2).
        higher_is_black: If True, the higher AI plays Black.

    Returns:
        "higher" if higher AI wins, "lower" if lower AI wins, "draw" if tie.
    """
    game = ReversiGame()
    game.start(8)

    while game.is_running():
        current_player = game.get_current_player()

        # Determine which AI level is playing
        if current_player == Player.BLACK:
            use_higher = higher_is_black
        else:
            use_higher = not higher_is_black

        # Get move from appropriate AI
        ai_level = higher_ai_level if use_higher else lower_ai_level
        move = get_ai_move(game, ai_level)

        if move is not None:
            game.play_move(move[0], move[1])
        else:
            # No legal move, must pass
            game.pass_turn()

    # Determine winner
    status = game.get_status()

    if status == GameStatus.BLACK_WIN:
        return "higher" if higher_is_black else "lower"
    elif status == GameStatus.WHITE_WIN:
        return "lower" if higher_is_black else "higher"
    else:
        return "draw"


def main(num_games: int = 20, matchup: str = "1v2") -> None:
    """
    Run multiple games and report statistics.

    Args:
        num_games: Number of games to simulate.
        matchup: Which AIs to compare ("1v2", "2v3", or "1v3").
    """
    # Parse matchup
    if matchup == "1v2":
        higher_level, lower_level = 2, 1
        higher_name = "AI2 (weighted)"
        lower_name = "AI1 (random)"
    elif matchup == "2v3":
        higher_level, lower_level = 3, 2
        higher_name = "AI3 (MCTS)"
        lower_name = "AI2 (weighted)"
    elif matchup == "1v3":
        higher_level, lower_level = 3, 1
        higher_name = "AI3 (MCTS)"
        lower_name = "AI1 (random)"
    else:
        print(f"Unknown matchup: {matchup}. Use '1v2', '2v3', or '1v3'.")
        sys.exit(1)

    print(f"Running {num_games} games: {higher_name} vs {lower_name}")
    print("=" * 60)

    higher_wins = 0
    lower_wins = 0
    draws = 0

    for i in range(num_games):
        # Alternate who plays Black
        higher_is_black = i % 2 == 0
        higher_color = "Black" if higher_is_black else "White"

        result = play_game(higher_level, lower_level, higher_is_black)

        if result == "higher":
            higher_wins += 1
            result_str = f"{higher_name} wins"
        elif result == "lower":
            lower_wins += 1
            result_str = f"{lower_name} wins"
        else:
            draws += 1
            result_str = "Draw"

        print(f"Game {i+1:2}: {higher_name}={higher_color:<5} -> {result_str}")

    print("=" * 60)
    print(f"Results after {num_games} games:")
    print(f"  {higher_name} wins: {higher_wins:3} ({100*higher_wins/num_games:.1f}%)")
    print(f"  {lower_name} wins:  {lower_wins:3} ({100*lower_wins/num_games:.1f}%)")
    print(f"  Draws:              {draws:3} ({100*draws/num_games:.1f}%)")
    print()

    if higher_wins > lower_wins:
        print(f"✓ {higher_name} is clearly stronger than {lower_name}!")
    elif higher_wins == lower_wins:
        print("≈ Results are tied. Try running more games.")
    else:
        print(f"✗ {lower_name} won more games. This is unexpected!")


if __name__ == "__main__":
    # Parse command-line arguments
    n = 20
    matchup = "1v2"

    if len(sys.argv) > 1:
        try:
            n = int(sys.argv[1])
        except ValueError:
            print(f"Usage: {sys.argv[0]} [num_games] [matchup]")
            print("  matchup: '1v2', '2v3', or '1v3'")
            sys.exit(1)

    if len(sys.argv) > 2:
        matchup = sys.argv[2]

    main(n, matchup)
