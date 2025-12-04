#!/usr/bin/env python3
"""Replay console client for viewing recorded game sessions.

This script loads a replay JSON file (created by GameRecorder) and replays
the game move by move in the terminal, allowing the user to step through
each action.

Usage:
    python replay_console.py <replay_file.json>
    python replay_console.py  # will prompt for file path
"""

import json
import sys
from typing import TYPE_CHECKING

from Board import Cell
from Game import Game, GameStatus
from GameFactory import GameFactory

if TYPE_CHECKING:
    from Accounts import AccountRepository, UserAccount


def load_accounts() -> "AccountRepository | None":
    """
    Try to load the AccountRepository for looking up user stats.

    Returns:
        An AccountRepository instance if successful, None otherwise.
    """
    try:
        from Accounts import AccountRepository

        repo = AccountRepository()
        return repo
    except Exception:
        # If Accounts module is unavailable or accounts.json is missing/invalid,
        # just return None - stats won't be shown
        return None


def get_player_label(
    username: str | None,
    accounts: "AccountRepository | None",
) -> str:
    """
    Build a display label for a player based on username and account stats.

    Args:
        username: The player's username, or None for guest/unknown.
        accounts: The AccountRepository to look up stats, or None.

    Returns:
        A formatted label like "alice (3W/5L)" or "guest" or "unknown".
    """
    if username is None:
        return "guest"

    if accounts is None:
        # No accounts loaded, just show username
        return username

    user = accounts.get_user(username)
    if user is None:
        # Username not found in accounts
        return f"{username} (no stats)"

    # Format with wins/losses
    losses = user.total_games - user.wins
    return f"{username} ({user.wins}W/{losses}L)"


def load_replay(path: str) -> dict:
    """
    Load a replay JSON file and return its contents.

    Args:
        path: Path to the replay JSON file.

    Returns:
        A dictionary containing game_type, board_size, and moves.

    Raises:
        FileNotFoundError: If the file doesn't exist.
        json.JSONDecodeError: If the file is not valid JSON.
        ValueError: If required keys are missing.
    """
    with open(path, "r", encoding="utf-8") as f:
        data = json.load(f)

    # Validate required keys
    required_keys = ["game_type", "board_size", "moves"]
    for key in required_keys:
        if key not in data:
            raise ValueError(f"Missing required key in replay file: {key}")

    return data


def print_board(game: Game) -> None:
    """
    Print the current board state to stdout.

    Args:
        game: The Game instance to display.
    """
    board = game.get_board()
    size = board.size

    # Print column headers
    header = "   " + " ".join(f"{x:2}" for x in range(size))
    print(header)

    # Print each row
    for y in range(size):
        row_cells = [board.get(x, y).value for x in range(size)]
        row_str = "  ".join(row_cells)
        print(f"{y:2}  {row_str}")

    print()


def print_status(game: Game) -> None:
    """
    Print the current game status.

    Args:
        game: The Game instance to check.
    """
    status = game.get_status()
    status_messages = {
        GameStatus.RUNNING: "Game in progress",
        GameStatus.BLACK_WIN: "Black wins!",
        GameStatus.WHITE_WIN: "White wins!",
        GameStatus.DRAW: "Draw!",
        GameStatus.BLACK_RESIGNED: "Black resigned - White wins!",
        GameStatus.WHITE_RESIGNED: "White resigned - Black wins!",
    }
    print(f"Status: {status_messages.get(status, 'Unknown')}")


def format_move(
    move: dict, black_username: str | None, white_username: str | None
) -> str:
    """
    Format a move record for display, including username if available.

    Args:
        move: A move dictionary from the replay file.
        black_username: Username of the black player, or None.
        white_username: Username of the white player, or None.

    Returns:
        A formatted string describing the move.
    """
    index = move.get("move_index", "?")
    player = move.get("player", "?").lower()
    action = move.get("action", "?")
    x = move.get("x")
    y = move.get("y")

    # Determine player label with username
    if player == "black":
        if black_username:
            player_label = f"Black ({black_username})"
        else:
            player_label = "Black"
    elif player == "white":
        if white_username:
            player_label = f"White ({white_username})"
        else:
            player_label = "White"
    else:
        player_label = player.capitalize()

    if action == "move" and x is not None and y is not None:
        return f"Move {index}: {player_label} plays at ({x}, {y})"
    elif action == "pass":
        return f"Move {index}: {player_label} passes"
    elif action == "resign":
        return f"Move {index}: {player_label} resigns"
    else:
        return f"Move {index}: {player_label} {action}"


def replay_game(data: dict) -> None:
    """
    Replay a recorded game, stepping through each move.

    Args:
        data: The replay data dictionary containing game_type, board_size, moves,
              and optionally black_username and white_username.
    """
    game_type = data["game_type"]
    board_size = data["board_size"]
    moves = data["moves"]

    # Extract username metadata (may be None for older replay files or guests)
    black_username: str | None = data.get("black_username")
    white_username: str | None = data.get("white_username")

    # Load accounts for stats lookup (may return None if unavailable)
    accounts = load_accounts()

    # Create the game
    game = GameFactory.create_game(game_type)
    if game is None:
        print(f"Error: Unknown game type '{game_type}'")
        return

    # Start the game
    try:
        game.start(board_size)
    except ValueError as e:
        print(f"Error starting game: {e}")
        return

    # Print header with player information
    print("=" * 50)
    print(f"  Replay: {game_type.capitalize()} ({board_size}x{board_size})")
    print(f"  Total moves: {len(moves)}")
    print("=" * 50)
    print()

    # Print player summary with usernames and stats
    print("Players:")
    black_label = get_player_label(black_username, accounts)
    white_label = get_player_label(white_username, accounts)
    print(f"  Black: {black_label}")
    print(f"  White: {white_label}")
    print()

    # Show initial board
    print("Initial position:")
    print_board(game)

    if not moves:
        print("No moves to replay.")
        return

    print("Press Enter to step through moves, 'q' to quit.")
    print()

    # Sort moves by index to ensure correct order
    sorted_moves = sorted(moves, key=lambda m: m.get("move_index", 0))

    for move in sorted_moves:
        # Wait for user input
        user_input = input(">>> ").strip().lower()
        if user_input == "q":
            print("Replay stopped by user.")
            break

        # Apply the move
        action = move.get("action", "")
        x = move.get("x")
        y = move.get("y")

        if action == "move" and x is not None and y is not None:
            success = game.play_move(x, y)
            if not success:
                print(f"Warning: Failed to apply move at ({x}, {y})")
        elif action == "pass":
            success = game.pass_turn()
            if not success:
                print("Warning: Failed to apply pass")
        elif action == "resign":
            game.resign()
        else:
            print(f"Warning: Unknown action '{action}'")
            continue

        # Print the move (with username) and board
        print(format_move(move, black_username, white_username))
        print_board(game)
        print_status(game)
        print()

    # Final summary
    print("=" * 50)
    print("  Replay complete")
    print_status(game)
    print("=" * 50)


def main() -> None:
    """Main entry point for the replay console."""
    print("=" * 50)
    print("  Board Game Platform - Replay Mode")
    print("=" * 50)
    print()

    # Get replay file path
    if len(sys.argv) > 1:
        path = sys.argv[1]
    else:
        path = input("Enter replay file path: ").strip()

    if not path:
        print("Error: No file path provided.")
        return

    # Load and replay
    try:
        print(f"Loading replay from: {path}")
        data = load_replay(path)
        print()
        replay_game(data)
    except FileNotFoundError:
        print(f"Error: File not found: {path}")
    except json.JSONDecodeError as e:
        print(f"Error: Invalid JSON in replay file: {e}")
    except ValueError as e:
        print(f"Error: Invalid replay file format: {e}")
    except Exception as e:
        print(f"Error: {e}")


if __name__ == "__main__":
    main()
