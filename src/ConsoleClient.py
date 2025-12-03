"""Console client for the board game platform.

This module provides `ConsoleClient`, a simple text-based interface that
interacts with `Game` implementations. It supports starting games,
executing commands (move, pass, undo, save, load, resign, etc.) and printing
the board to the terminal.
"""

from Game import Game, GameStatus, Player
from GameFactory import GameFactory


class ConsoleClient:
    """A simple console-based client for playing board games."""

    # Command hint line shown when hints are enabled
    HINT_LINE = "Commands: move x y | undo | pass | resign | save f | load f | restart | help | showhint | hidehint | exit"

    def __init__(self):
        """Initialize the console client."""
        self._game: Game | None = None
        self._game_type: str = ""
        self._show_hints: bool = True
        self._max_undos_per_game: int = 3
        self._undo_count: int = 0

    def run(self) -> None:
        """Main entry point to run the console client."""
        print("=" * 40)
        print("  Welcome to the Board Game Platform!")
        print("=" * 40)
        print()

        # Get game type from user
        self._game_type = self._get_game_type()

        # Create game instance using factory
        self._game = GameFactory.create_game(self._game_type)
        if self._game is None:
            print(f"Game type '{self._game_type}' is not yet implemented.")
            return

        # Get board size from user
        board_size = self._get_board_size()

        # Start the game
        self._game.start(board_size)
        self._undo_count = 0

        game_name = {"gomoku": "Gomoku", "go": "Go", "reversi": "Reversi"}.get(
            self._game_type, self._game_type.capitalize()
        )
        print(f"\n{game_name} game started with {board_size}x{board_size} board.")
        print("Type 'help' for a list of commands.")
        print()

        # Main game loop
        self._game_loop()

    def _get_game_type(self) -> str:
        """Prompt the user to select a game type."""
        supported = GameFactory.get_supported_games()
        while True:
            print(f"Available games: {', '.join(supported)}")
            game_type = input("Select game type: ").strip().lower()
            if game_type in supported:
                return game_type
            print(f"Invalid game type. Please choose from: {', '.join(supported)}")

    def _get_board_size(self) -> int:
        """Prompt the user for a valid board size."""
        if self._game_type == "reversi":
            # Reversi is fixed at 8x8
            print("Reversi uses a fixed 8x8 board.")
            return 8
        elif self._game_type == "go":
            default_size = 19
            valid_sizes = [9, 13, 19]
            prompt = "Enter board size (9, 13, or 19, default 19): "
        else:
            default_size = 15
            valid_sizes = list(range(8, 20))
            prompt = "Enter board size (8-19, default 15): "

        while True:
            try:
                size_str = input(prompt).strip()
                if size_str == "":
                    return default_size
                size = int(size_str)
                if size in valid_sizes:
                    return size
                if self._game_type == "go":
                    print("Board size must be 9, 13, or 19 for Go.")
                else:
                    print("Board size must be between 8 and 19.")
            except ValueError:
                print("Please enter a valid number.")

    def _game_loop(self) -> None:
        """Main game loop: print board, read command, execute."""
        while True:
            if self._game is None:
                break

            # Print the current board
            self._print_board()

            # Check if game has ended
            if not self._game.is_running():
                self._print_result()
                break

            # Show current player
            current = self._game.get_current_player()
            player_name = "Black (X)" if current == Player.BLACK else "White (O)"
            print(f"Current player: {player_name}")

            # Show command hints if enabled
            if self._show_hints:
                print(self.HINT_LINE)

            # Read and execute command
            command = input("> ").strip().lower()
            if not self._execute_command(command):
                break  # exit command was given

            print()

    def _print_board(self) -> None:
        """Print the current board state with coordinates."""
        if self._game is None:
            return

        board = self._game.get_board()
        size = board.size

        # Print column headers
        header = "   " + " ".join(f"{x:2}" for x in range(size))
        print(header)

        # Print each row with row number
        for y in range(size):
            row_cells = [board.get(x, y).value for x in range(size)]
            row_str = "  ".join(row_cells)
            print(f"{y:2}  {row_str}")

        print()

    def _execute_command(self, command: str) -> bool:
        """
        Execute a user command.

        Args:
            command: The command string from user input.

        Returns:
            True to continue the game loop, False to exit.
        """
        if self._game is None:
            return False

        parts = command.split()
        if not parts:
            print("Please enter a command.")
            return True

        cmd = parts[0]

        if cmd == "exit":
            print("Goodbye!")
            return False

        elif cmd == "move":
            if len(parts) != 3:
                print("Usage: move x y")
                return True
            try:
                x = int(parts[1])
                y = int(parts[2])
                if self._game.play_move(x, y):
                    print(f"Placed stone at ({x}, {y}).")
                else:
                    print(f"Invalid move at ({x}, {y}). Try again.")
            except ValueError:
                print("Coordinates must be integers. Usage: move x y")

        elif cmd == "pass":
            if self._game.pass_turn():
                print("Passed turn.")
            else:
                if self._game_type == "gomoku":
                    print("Pass is not allowed in Gomoku.")
                elif self._game_type == "reversi":
                    print("Cannot pass: you have legal moves available.")
                else:
                    print("Cannot pass right now.")

        elif cmd == "undo":
            if self._undo_count >= self._max_undos_per_game:
                print("You have reached the maximum number of undos for this game.")
            elif self._game.undo():
                self._undo_count += 1
                print("Undid the last move.")
            else:
                print("Nothing to undo.")

        elif cmd == "resign":
            current = self._game.get_current_player()
            self._game.resign()
            player_name = "Black" if current == Player.BLACK else "White"
            print(f"{player_name} resigned.")

        elif cmd == "save":
            if len(parts) != 2:
                print("Usage: save filename")
            else:
                filename = parts[1]
                if self._game.save_to_file(filename):
                    print(f"Game saved to {filename}.")
                else:
                    print("Failed to save game.")

        elif cmd == "load":
            if len(parts) != 2:
                print("Usage: load filename")
            else:
                filename = parts[1]
                if self._game.load_from_file(filename):
                    self._undo_count = 0
                    print(f"Game loaded from {filename}.")
                else:
                    print("Failed to load game (invalid file or format).")

        elif cmd == "restart":
            print("Restarting game...")
            print()
            # Ask for new game type
            self._game_type = self._get_game_type()
            new_game = GameFactory.create_game(self._game_type)
            if new_game is None:
                print(
                    f"Game type '{self._game_type}' is not available. Keeping current game."
                )
                return True
            # Ask for board size
            board_size = self._get_board_size()
            new_game.start(board_size)
            self._game = new_game
            self._undo_count = 0
            game_name = {"gomoku": "Gomoku", "go": "Go", "reversi": "Reversi"}.get(
                self._game_type, self._game_type.capitalize()
            )
            print(f"\n{game_name} game restarted with {board_size}x{board_size} board.")

        elif cmd == "help":
            self._print_help()

        elif cmd == "showhint":
            self._show_hints = True
            print("Hints are now ON.")

        elif cmd == "hidehint":
            self._show_hints = False
            print("Hints are now OFF.")

        else:
            print(f"Unknown command: {cmd}")
            print(self.HINT_LINE)

        return True

    def _print_result(self) -> None:
        """Print the game result."""
        if self._game is None:
            return

        status = self._game.get_status()

        print("=" * 40)
        if status == GameStatus.BLACK_WIN:
            print("  Game Over: Black (X) wins!")
        elif status == GameStatus.WHITE_WIN:
            print("  Game Over: White (O) wins!")
        elif status == GameStatus.DRAW:
            print("  Game Over: It's a draw!")
        elif status == GameStatus.BLACK_RESIGNED:
            print("  Game Over: Black resigned. White (O) wins!")
        elif status == GameStatus.WHITE_RESIGNED:
            print("  Game Over: White resigned. Black (X) wins!")
        print("=" * 40)

    def _print_help(self) -> None:
        """Print detailed help information about all available commands."""
        help_text = """
========================================
  Board Game Platform - Help
========================================

Game Commands:
  move x y    - Place a stone at position (x, y)
  pass        - Pass your turn (Go: anytime; Reversi: only when no legal moves)
  undo        - Undo the last move
  resign      - Resign the current game

File Commands:
  save <file> - Save the current game to a file
  load <file> - Load a game from a file

Session Commands:
  restart     - Start a new game (can change game type)
  exit        - Exit the program

Display Commands:
  help        - Show this help message
  showhint    - Show command hints before each turn
  hidehint    - Hide command hints

Board Symbols:
  .  - Empty cell
  X  - Black stone
  O  - White stone

========================================
"""
        print(help_text)


def main():
    """Entry point for the console client."""
    client = ConsoleClient()
    client.run()


if __name__ == "__main__":
    main()
