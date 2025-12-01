from Game import GameStatus, Player
from GomokuGame import GomokuGame


class ConsoleClient:
    """A simple console-based client for playing Gomoku."""

    def __init__(self):
        """Initialize the console client."""
        self._game: GomokuGame | None = None

    def run(self) -> None:
        """Main entry point to run the console client."""
        print("=" * 40)
        print("  Welcome to Gomoku (Five in a Row)!")
        print("=" * 40)
        print()

        # Get board size from user
        board_size = self._get_board_size()

        # Create and start the game
        self._game = GomokuGame()
        self._game.start(board_size)

        print(f"\nGame started with {board_size}x{board_size} board.")
        print("Commands: move x y | undo | resign | exit")
        print()

        # Main game loop
        self._game_loop()

    def _get_board_size(self) -> int:
        """Prompt the user for a valid board size."""
        while True:
            try:
                size_str = input("Enter board size (8-19, default 15): ").strip()
                if size_str == "":
                    return 15
                size = int(size_str)
                if 8 <= size <= 19:
                    return size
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

        elif cmd == "undo":
            if self._game.undo():
                print("Undid the last move.")
            else:
                print("Nothing to undo.")

        elif cmd == "resign":
            current = self._game.get_current_player()
            self._game.resign()
            player_name = "Black" if current == Player.BLACK else "White"
            print(f"{player_name} resigned.")

        else:
            print(f"Unknown command: {cmd}")
            print("Commands: move x y | undo | resign | exit")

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


def main():
    """Entry point for the console client."""
    client = ConsoleClient()
    client.run()


if __name__ == "__main__":
    main()
