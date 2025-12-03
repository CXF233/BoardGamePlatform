"""Console client for the board game platform.

This module provides `ConsoleClient`, a simple text-based interface that
interacts with `Game` implementations. It supports starting games,
executing commands (move, pass, undo, save, load, resign, etc.) and printing
the board to the terminal.
"""

import time

from Game import Game, GameStatus, Player
from GameFactory import GameFactory
from GameRecorder import GameRecorder
from ReversiAI import choose_mcts_move, choose_random_move, choose_weighted_move


class ConsoleClient:
    """A simple console-based client for playing board games."""

    # Command hint line shown when hints are enabled
    HINT_LINE = "Commands: move x y | undo | pass | resign | save f | load f | restart | help | showhint | hidehint | exit"

    # Valid controller types
    CONTROLLER_HUMAN = "human"
    CONTROLLER_AI1 = "ai1"
    CONTROLLER_AI2 = "ai2"
    CONTROLLER_AI3 = "ai3"

    def __init__(self):
        """Initialize the console client."""
        self._game: Game | None = None
        self._game_type: str = ""
        self._show_hints: bool = True
        self._max_undos_per_game: int = 3
        self._undo_count: int = 0
        # Controller settings for each player (used for Reversi AI)
        self._black_controller: str = self.CONTROLLER_HUMAN
        self._white_controller: str = self.CONTROLLER_HUMAN
        # Game recorder for move history
        self._recorder: GameRecorder = GameRecorder()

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

        # Get controller settings for Reversi
        if self._game_type == "reversi":
            self._get_controller_settings()
        else:
            # Default to human vs human for other games
            self._black_controller = self.CONTROLLER_HUMAN
            self._white_controller = self.CONTROLLER_HUMAN

        # Start the game
        self._game.start(board_size)
        self._undo_count = 0

        # Start recording the game
        self._recorder.start_new_game(self._game_type, board_size)

        game_name = {"gomoku": "Gomoku", "go": "Go", "reversi": "Reversi"}.get(
            self._game_type, self._game_type.capitalize()
        )
        print(f"\n{game_name} game started with {board_size}x{board_size} board.")
        self._print_controller_info()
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

    def _get_controller_settings(self) -> None:
        """Prompt the user to choose controllers for Black and White (Reversi only)."""
        valid_controllers = [
            self.CONTROLLER_HUMAN,
            self.CONTROLLER_AI1,
            self.CONTROLLER_AI2,
            self.CONTROLLER_AI3,
        ]

        print("\nSelect controllers for each player:")
        print("  human - Human player")
        print("  ai1   - Level 1 AI (random moves)")
        print("  ai2   - Level 2 AI (positional strategy)")
        print("  ai3   - Level 3 AI (MCTS, strongest)")

        # Get Black controller
        while True:
            ctrl = input("Controller for Black (human/ai1/ai2/ai3): ").strip().lower()
            if ctrl in valid_controllers:
                self._black_controller = ctrl
                break
            print(f"Invalid choice. Please enter: {', '.join(valid_controllers)}")

        # Get White controller
        while True:
            ctrl = input("Controller for White (human/ai1/ai2/ai3): ").strip().lower()
            if ctrl in valid_controllers:
                self._white_controller = ctrl
                break
            print(f"Invalid choice. Please enter: {', '.join(valid_controllers)}")

    def _print_controller_info(self) -> None:
        """Print information about the controllers for each player."""
        if self._game_type != "reversi":
            return

        def fmt(ctrl: str) -> str:
            if ctrl == self.CONTROLLER_AI1:
                return "ai1 (Level 1, random)"
            elif ctrl == self.CONTROLLER_AI2:
                return "ai2 (Level 2, positional)"
            elif ctrl == self.CONTROLLER_AI3:
                return "ai3 (Level 3, MCTS)"
            return "human"

        print(f"  Black: {fmt(self._black_controller)}")
        print(f"  White: {fmt(self._white_controller)}")

    def _get_current_controller(self) -> str:
        """Get the controller type for the current player."""
        if self._game is None:
            return self.CONTROLLER_HUMAN
        current = self._game.get_current_player()
        if current == Player.BLACK:
            return self._black_controller
        else:
            return self._white_controller

    def _is_current_player_ai(self) -> bool:
        """Check if the current player is controlled by AI."""
        return self._get_current_controller() != self.CONTROLLER_HUMAN

    def _get_replay_filename(self, game_filename: str) -> str:
        """
        Generate a replay filename from the game save filename.

        Args:
            game_filename: The original game save filename.

        Returns:
            A filename with .replay.json extension.
        """
        # Remove existing extension if present
        if "." in game_filename:
            base = game_filename.rsplit(".", 1)[0]
        else:
            base = game_filename
        return f"{base}.replay.json"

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

            # Check if current player is AI (Reversi only)
            if self._game_type == "reversi" and self._is_current_player_ai():
                self._execute_ai_turn()
                print()
                continue

            # Show command hints if enabled
            if self._show_hints:
                print(self.HINT_LINE)

            # Read and execute command
            command = input("> ").strip().lower()
            if not self._execute_command(command):
                break  # exit command was given

            print()

    def _execute_ai_turn(self) -> None:
        """Execute an AI turn for the current player (Reversi only)."""
        if self._game is None:
            return

        current = self._game.get_current_player()
        player_name = "Black" if current == Player.BLACK else "White"
        controller = self._get_current_controller()

        # Small delay for better UX in AI vs AI games
        time.sleep(0.3)

        # Get AI move based on controller type
        if controller == self.CONTROLLER_AI3:
            move = choose_mcts_move(self._game)
            ai_label = "AI3"
        elif controller == self.CONTROLLER_AI2:
            move = choose_weighted_move(self._game)
            ai_label = "AI2"
        else:  # ai1
            move = choose_random_move(self._game)
            ai_label = "AI1"

        if move is not None:
            x, y = move
            print(f"{ai_label} ({player_name}) plays: {x} {y}")
            self._game.play_move(x, y)
            # Record the AI move
            self._recorder.record_move(current, "move", x, y)
        else:
            # No legal moves, try to pass
            if self._game.pass_turn():
                print(f"{ai_label} ({player_name}) passes (no legal moves).")
                # Record the AI pass
                self._recorder.record_move(current, "pass")
            else:
                # This shouldn't happen in a valid Reversi game
                print(f"{ai_label} ({player_name}) cannot move or pass.")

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
                # Capture current player before move (it changes after play_move)
                current_player = self._game.get_current_player()
                if self._game.play_move(x, y):
                    print(f"Placed stone at ({x}, {y}).")
                    # Record the move
                    self._recorder.record_move(current_player, "move", x, y)
                else:
                    print(f"Invalid move at ({x}, {y}). Try again.")
            except ValueError:
                print("Coordinates must be integers. Usage: move x y")

        elif cmd == "pass":
            # Capture current player before pass
            current_player = self._game.get_current_player()
            if self._game.pass_turn():
                print("Passed turn.")
                # Record the pass
                self._recorder.record_move(current_player, "pass")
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
            # Record the resign before changing game state
            self._recorder.record_move(current, "resign")
            self._game.resign()
            player_name = "Black" if current == Player.BLACK else "White"
            print(f"{player_name} resigned.")

        elif cmd == "save":
            if len(parts) != 2:
                print("Usage: save filename")
            else:
                filename = parts[1]
                # Save the game state
                if self._game.save_to_file(filename):
                    # Generate replay filename and save replay
                    replay_filename = self._get_replay_filename(filename)
                    if self._recorder.save_to_file(replay_filename):
                        print(
                            f"Game saved to {filename} and replay to {replay_filename}."
                        )
                    else:
                        print(f"Game saved to {filename}, but failed to save replay.")
                else:
                    print("Failed to save game.")

        elif cmd == "load":
            if len(parts) != 2:
                print("Usage: load filename")
            else:
                filename = parts[1]
                if self._game.load_from_file(filename):
                    self._undo_count = 0
                    # Reset recorder for the loaded game (start fresh from this position)
                    board_size = self._game.get_board().size
                    self._recorder.start_new_game(self._game_type, board_size)
                    print(f"Game loaded from {filename}.")
                    print("Note: Replay recording restarted from loaded position.")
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
            # Ask for controller settings if Reversi
            if self._game_type == "reversi":
                self._get_controller_settings()
            else:
                self._black_controller = self.CONTROLLER_HUMAN
                self._white_controller = self.CONTROLLER_HUMAN
            new_game.start(board_size)
            self._game = new_game
            self._undo_count = 0
            # Start recording the new game
            self._recorder.start_new_game(self._game_type, board_size)
            game_name = {"gomoku": "Gomoku", "go": "Go", "reversi": "Reversi"}.get(
                self._game_type, self._game_type.capitalize()
            )
            print(f"\n{game_name} game restarted with {board_size}x{board_size} board.")
            self._print_controller_info()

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
  save <file> - Save the current game to a file (also saves replay)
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

AI Support (Reversi only):
  When starting a Reversi game, you can choose controllers:
    - human: You control this player
    - ai1:   Level 1 AI (random legal moves)
    - ai2:   Level 2 AI (positional strategy)
    - ai3:   Level 3 AI (MCTS, strongest)
  AI turns are executed automatically.

Replay Mode:
  To replay a saved game, run:
    python replay_console.py <replay_file.json>

========================================
"""
        print(help_text)


def main():
    """Entry point for the console client."""
    client = ConsoleClient()
    client.run()


if __name__ == "__main__":
    main()
