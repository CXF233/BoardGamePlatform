"""Tkinter-based GUI client for the board game platform.

This module provides `GuiClient`, a graphical alternative to the
`ConsoleClient`. It uses the same `Game` interface via `GameFactory`
without modifying any game logic.

Classes:
    - GuiClient: Main GUI class managing Tkinter widgets and game state
Functions:
    - run_gui: Convenience entry-point that instantiates and starts `GuiClient`
"""

import json
import tkinter as tk
from tkinter import ttk, filedialog, messagebox, simpledialog

from Accounts import AccountRepository, UserAccount
from Board import Cell
from Game import Game, GameStatus, Player
from GameFactory import GameFactory
from GameRecorder import GameRecorder
from ReversiAI import choose_mcts_move, choose_random_move, choose_weighted_move


class GuiClient:
    """A Tkinter-based GUI client for playing board games."""

    # Cell size in pixels
    CELL_SIZE = 30
    # Stone radius
    STONE_RADIUS = 12
    # Board padding
    PADDING = 20

    # Controller type constants
    CONTROLLER_HUMAN = "human"
    CONTROLLER_AI1 = "ai1"
    CONTROLLER_AI2 = "ai2"
    CONTROLLER_AI3 = "ai3"

    # AI move delay in milliseconds
    AI_DELAY_MS = 300

    def __init__(self):
        """Initialize the GUI client."""
        self._game: Game | None = None
        self._game_type: str = "gomoku"
        self._board_size: int = 15
        self._max_undos_per_game: int = 3
        self._undo_count: int = 0

        # Controller settings for each player (used for Reversi AI)
        self._black_controller: str = self.CONTROLLER_HUMAN
        self._white_controller: str = self.CONTROLLER_HUMAN
        self._ai_thinking: bool = False  # Prevent re-entry during AI turn

        # Account system
        self._accounts: AccountRepository = AccountRepository()
        self._black_user: UserAccount | None = None
        self._white_user: UserAccount | None = None
        self._black_is_guest: bool = True
        self._white_is_guest: bool = True

        # Game recorder for move history
        self._recorder: GameRecorder = GameRecorder()

        # Replay mode state
        self._replay_mode: bool = False
        self._replay_data: dict | None = None
        self._replay_index: int = 0

        # Create main window
        self._root = tk.Tk()
        self._root.title("Board Game Platform")
        self._root.resizable(False, False)

        # Build the UI
        self._build_ui()

    def _build_ui(self) -> None:
        """Build the main UI layout."""
        # Top frame: game selection and controls
        top_frame = ttk.Frame(self._root, padding="10")
        top_frame.grid(row=0, column=0, columnspan=2, sticky="ew")

        # Game type selection
        ttk.Label(top_frame, text="Game:").grid(row=0, column=0, padx=5)
        self._game_type_var = tk.StringVar(value="gomoku")
        self._game_type_combo = ttk.Combobox(
            top_frame,
            textvariable=self._game_type_var,
            values=GameFactory.get_supported_games(),
            state="readonly",
            width=10,
        )
        self._game_type_combo.grid(row=0, column=1, padx=5)
        self._game_type_combo.bind("<<ComboboxSelected>>", self._on_game_type_changed)

        # Board size selection
        ttk.Label(top_frame, text="Size:").grid(row=0, column=2, padx=5)
        self._board_size_var = tk.StringVar(value="15")
        self._size_combo = ttk.Combobox(
            top_frame,
            textvariable=self._board_size_var,
            values=[str(i) for i in range(8, 20)],
            state="readonly",
            width=5,
        )
        self._size_combo.grid(row=0, column=3, padx=5)

        # Start button
        self._start_btn = ttk.Button(
            top_frame, text="Start Game", command=self._start_game
        )
        self._start_btn.grid(row=0, column=4, padx=10)

        # Controller selection frame (second row, for Reversi AI)
        controller_frame = ttk.Frame(self._root, padding="5")
        controller_frame.grid(row=1, column=0, columnspan=2, sticky="ew")

        # Controller options
        controller_options = ["Human", "AI (Level 1)", "AI (Level 2)", "AI (Level 3)"]

        ttk.Label(controller_frame, text="Black:").grid(row=0, column=0, padx=5)
        self._black_controller_var = tk.StringVar(value="Human")
        self._black_controller_combo = ttk.Combobox(
            controller_frame,
            textvariable=self._black_controller_var,
            values=controller_options,
            state="disabled",
            width=12,
        )
        self._black_controller_combo.grid(row=0, column=1, padx=5)

        ttk.Label(controller_frame, text="White:").grid(row=0, column=2, padx=5)
        self._white_controller_var = tk.StringVar(value="Human")
        self._white_controller_combo = ttk.Combobox(
            controller_frame,
            textvariable=self._white_controller_var,
            values=controller_options,
            state="disabled",
            width=12,
        )
        self._white_controller_combo.grid(row=0, column=3, padx=5)

        # Middle: Canvas for the board
        self._canvas_frame = ttk.Frame(self._root, padding="10")
        self._canvas_frame.grid(row=2, column=0, sticky="nsew")

        # Initial canvas (will be resized when game starts)
        self._canvas = tk.Canvas(
            self._canvas_frame,
            width=400,
            height=400,
            bg="#DCB35C",
            highlightthickness=1,
            highlightbackground="black",
        )
        self._canvas.pack()
        self._canvas.bind("<Button-1>", self._on_canvas_click)

        # Right frame: buttons and status
        right_frame = ttk.Frame(self._root, padding="10")
        right_frame.grid(row=2, column=1, sticky="ns")

        # Player info labels
        self._black_info_label = ttk.Label(
            right_frame, text="Black: -", font=("Arial", 10)
        )
        self._black_info_label.pack(pady=2)

        self._white_info_label = ttk.Label(
            right_frame, text="White: -", font=("Arial", 10)
        )
        self._white_info_label.pack(pady=2)

        ttk.Separator(right_frame, orient="horizontal").pack(fill="x", pady=5)

        # Current player label
        self._player_label = ttk.Label(
            right_frame, text="Current: -", font=("Arial", 12, "bold")
        )
        self._player_label.pack(pady=5)

        # Status label
        self._status_label = ttk.Label(
            right_frame, text="Status: Not started", font=("Arial", 10)
        )
        self._status_label.pack(pady=5)

        # Separator
        ttk.Separator(right_frame, orient="horizontal").pack(fill="x", pady=10)

        # Action buttons
        btn_width = 12

        self._undo_btn = ttk.Button(
            right_frame, text="Undo", command=self._on_undo, width=btn_width
        )
        self._undo_btn.pack(pady=3)

        self._pass_btn = ttk.Button(
            right_frame, text="Pass", command=self._on_pass, width=btn_width
        )
        self._pass_btn.pack(pady=3)

        self._resign_btn = ttk.Button(
            right_frame, text="Resign", command=self._on_resign, width=btn_width
        )
        self._resign_btn.pack(pady=3)

        ttk.Separator(right_frame, orient="horizontal").pack(fill="x", pady=10)

        self._save_btn = ttk.Button(
            right_frame, text="Save", command=self._on_save, width=btn_width
        )
        self._save_btn.pack(pady=3)

        self._load_btn = ttk.Button(
            right_frame, text="Load", command=self._on_load, width=btn_width
        )
        self._load_btn.pack(pady=3)

        self._replay_btn = ttk.Button(
            right_frame, text="Replay...", command=self._on_replay, width=btn_width
        )
        self._replay_btn.pack(pady=3)

        ttk.Separator(right_frame, orient="horizontal").pack(fill="x", pady=10)

        # Replay control buttons (initially hidden/disabled)
        self._replay_next_btn = ttk.Button(
            right_frame,
            text="Next",
            command=self._apply_next_replay_move,
            width=btn_width,
        )
        self._replay_next_btn.pack(pady=3)
        self._replay_next_btn.pack_forget()  # Hide initially

        self._replay_exit_btn = ttk.Button(
            right_frame,
            text="Exit Replay",
            command=self._exit_replay_mode,
            width=btn_width,
        )
        self._replay_exit_btn.pack(pady=3)
        self._replay_exit_btn.pack_forget()  # Hide initially

        ttk.Separator(right_frame, orient="horizontal").pack(fill="x", pady=10)

        self._restart_btn = ttk.Button(
            right_frame, text="Restart", command=self._start_game, width=btn_width
        )
        self._restart_btn.pack(pady=3)

        self._exit_btn = ttk.Button(
            right_frame, text="Exit", command=self._root.quit, width=btn_width
        )
        self._exit_btn.pack(pady=3)

        # Message label at the bottom
        self._message_label = ttk.Label(
            right_frame, text="", foreground="red", wraplength=120
        )
        self._message_label.pack(pady=10)

        # Undo counter label
        self._undo_counter_label = ttk.Label(
            right_frame, text=f"Undos: 0/{self._max_undos_per_game}", font=("Arial", 9)
        )
        self._undo_counter_label.pack(pady=5)

        # Initially disable game buttons
        self._set_game_buttons_state("disabled")

    def _on_game_type_changed(self, event=None) -> None:
        """Update board size options and controller options when game type changes."""
        game_type = self._game_type_var.get()
        if game_type == "reversi":
            # Reversi is fixed at 8x8
            self._size_combo["values"] = ["8"]
            self._board_size_var.set("8")
            self._size_combo["state"] = "disabled"
            # Enable AI controller selection for Reversi
            self._black_controller_combo["state"] = "readonly"
            self._white_controller_combo["state"] = "readonly"
        elif game_type == "go":
            self._size_combo["values"] = ["9", "13", "19"]
            self._board_size_var.set("19")
            self._size_combo["state"] = "readonly"
            # Disable AI controller selection for non-Reversi
            self._black_controller_var.set("Human")
            self._white_controller_var.set("Human")
            self._black_controller_combo["state"] = "disabled"
            self._white_controller_combo["state"] = "disabled"
        else:
            self._size_combo["values"] = [str(i) for i in range(8, 20)]
            self._board_size_var.set("15")
            self._size_combo["state"] = "readonly"
            # Disable AI controller selection for non-Reversi
            self._black_controller_var.set("Human")
            self._white_controller_var.set("Human")
            self._black_controller_combo["state"] = "disabled"
            self._white_controller_combo["state"] = "disabled"

    def _set_game_buttons_state(self, state: str) -> None:
        """Enable or disable game action buttons."""
        self._undo_btn["state"] = state
        self._pass_btn["state"] = state
        self._resign_btn["state"] = state
        self._save_btn["state"] = state
        self._restart_btn["state"] = state

    def _start_game(self) -> None:
        """Start a new game with the selected settings."""
        # Block during replay mode
        if self._replay_mode:
            self._show_message("Exit replay first")
            return

        self._game_type = self._game_type_var.get()
        try:
            self._board_size = int(self._board_size_var.get())
        except ValueError:
            self._show_message("Invalid board size")
            return

        # Read controller settings from UI
        self._read_controller_settings()

        # Setup player accounts before starting
        if not self._setup_players_for_game_gui():
            # User cancelled player setup
            return

        # Start recording the game with username metadata
        black_username = self._black_user.username if self._black_user else None
        white_username = self._white_user.username if self._white_user else None
        self._recorder.start_new_game(
            self._game_type,
            self._board_size,
            black_username=black_username,
            white_username=white_username,
        )

        # Create game via factory
        self._game = GameFactory.create_game(self._game_type)
        if self._game is None:
            self._show_message(f"Game '{self._game_type}' not available")
            return

        # Start the game
        try:
            self._game.start(self._board_size)
        except ValueError as e:
            self._show_message(str(e))
            return

        # Reset undo counter
        self._undo_count = 0
        self._update_undo_counter_label()

        # Resize canvas
        canvas_size = self._board_size * self.CELL_SIZE + 2 * self.PADDING
        self._canvas.config(width=canvas_size, height=canvas_size)

        # Enable buttons
        self._set_game_buttons_state("normal")

        # Clear message and update display
        self._show_message("")
        self._update_display()
        self._update_player_info_labels()

        # If the first player is AI, schedule the AI turn
        if self._is_current_player_ai():
            self._root.after(self.AI_DELAY_MS, self._execute_ai_turn)

    def _update_display(self) -> None:
        """Update the board display and status labels."""
        if self._game is None:
            return

        self._draw_board()
        self._update_player_label()
        self._update_status_label()

    def _draw_board(self) -> None:
        """Draw the current board state on the canvas."""
        if self._game is None:
            return

        self._canvas.delete("all")
        board = self._game.get_board()
        size = board.size

        # Draw grid lines
        for i in range(size):
            # Horizontal lines
            x1 = self.PADDING
            y1 = self.PADDING + i * self.CELL_SIZE
            x2 = self.PADDING + (size - 1) * self.CELL_SIZE
            y2 = y1
            self._canvas.create_line(x1, y1, x2, y2, fill="black")

            # Vertical lines
            x1 = self.PADDING + i * self.CELL_SIZE
            y1 = self.PADDING
            x2 = x1
            y2 = self.PADDING + (size - 1) * self.CELL_SIZE
            self._canvas.create_line(x1, y1, x2, y2, fill="black")

        # Draw star points (for Go boards)
        if self._game_type == "go":
            self._draw_star_points(size)

        # Draw stones
        for y in range(size):
            for x in range(size):
                cell = board.get(x, y)
                if cell != Cell.EMPTY:
                    self._draw_stone(x, y, cell)

        # Draw coordinate labels
        self._draw_coordinates(size)

    def _draw_star_points(self, size: int) -> None:
        """Draw star points on Go boards."""
        star_points = []
        if size == 9:
            star_points = [(2, 2), (6, 2), (4, 4), (2, 6), (6, 6)]
        elif size == 13:
            star_points = [(3, 3), (9, 3), (6, 6), (3, 9), (9, 9)]
        elif size == 19:
            star_points = [
                (3, 3),
                (9, 3),
                (15, 3),
                (3, 9),
                (9, 9),
                (15, 9),
                (3, 15),
                (9, 15),
                (15, 15),
            ]

        for x, y in star_points:
            cx = self.PADDING + x * self.CELL_SIZE
            cy = self.PADDING + y * self.CELL_SIZE
            r = 3
            self._canvas.create_oval(cx - r, cy - r, cx + r, cy + r, fill="black")

    def _draw_stone(self, x: int, y: int, cell: Cell) -> None:
        """Draw a stone at the given position."""
        cx = self.PADDING + x * self.CELL_SIZE
        cy = self.PADDING + y * self.CELL_SIZE
        r = self.STONE_RADIUS

        if cell == Cell.BLACK:
            self._canvas.create_oval(
                cx - r, cy - r, cx + r, cy + r, fill="black", outline="black"
            )
        elif cell == Cell.WHITE:
            self._canvas.create_oval(
                cx - r, cy - r, cx + r, cy + r, fill="white", outline="black"
            )

    def _draw_coordinates(self, size: int) -> None:
        """Draw coordinate labels around the board."""
        for i in range(size):
            # Column labels (top)
            x = self.PADDING + i * self.CELL_SIZE
            self._canvas.create_text(x, 5, text=str(i), font=("Arial", 8))

            # Row labels (left)
            y = self.PADDING + i * self.CELL_SIZE
            self._canvas.create_text(5, y, text=str(i), font=("Arial", 8))

    def _update_player_label(self) -> None:
        """Update the current player label."""
        if self._game is None:
            self._player_label["text"] = "Current: -"
            return

        if not self._game.is_running():
            self._player_label["text"] = "Game Over"
            return

        player = self._game.get_current_player()
        if player == Player.BLACK:
            self._player_label["text"] = "Current: Black (●)"
        else:
            self._player_label["text"] = "Current: White (○)"

    def _update_status_label(self) -> None:
        """Update the game status label."""
        if self._game is None:
            self._status_label["text"] = "Status: Not started"
            return

        status = self._game.get_status()
        status_text = {
            GameStatus.RUNNING: "Running",
            GameStatus.BLACK_WIN: "Black wins!",
            GameStatus.WHITE_WIN: "White wins!",
            GameStatus.DRAW: "Draw!",
            GameStatus.BLACK_RESIGNED: "Black resigned",
            GameStatus.WHITE_RESIGNED: "White resigned",
        }
        self._status_label["text"] = f"Status: {status_text.get(status, 'Unknown')}"

        # Disable buttons and update stats if game ended
        if not self._game.is_running():
            self._undo_btn["state"] = "disabled"
            self._pass_btn["state"] = "disabled"
            self._resign_btn["state"] = "disabled"
            # Update account stats
            self._update_account_stats_on_game_end(self._game)
            self._update_player_info_labels()

    def _update_undo_counter_label(self) -> None:
        """Update the undo counter display."""
        self._undo_counter_label["text"] = (
            f"Undos: {self._undo_count}/{self._max_undos_per_game}"
        )

    def _show_message(self, message: str) -> None:
        """Show a message in the message label."""
        self._message_label["text"] = message

    def _on_canvas_click(self, event: tk.Event) -> None:
        """Handle click on the canvas to place a stone."""
        # Block during replay mode
        if self._replay_mode:
            return

        if self._game is None or not self._game.is_running():
            return

        # Ignore clicks if it's AI's turn
        if self._is_current_player_ai():
            return

        # Calculate board coordinates from click position
        x = round((event.x - self.PADDING) / self.CELL_SIZE)
        y = round((event.y - self.PADDING) / self.CELL_SIZE)

        # Check bounds
        if not self._game.get_board().is_inside(x, y):
            return

        # Try to play the move
        if self._game.play_move(x, y):
            # Record the move (current player has switched, so use opposite)
            self._recorder.record_move(
                self._game.get_current_player().opposite(), "move", x, y
            )
            self._show_message("")
            self._update_display()

            # If next player is AI, schedule AI turn
            if self._game.is_running() and self._is_current_player_ai():
                self._root.after(self.AI_DELAY_MS, self._execute_ai_turn)
        else:
            self._show_message(f"Invalid move at ({x}, {y})")

    def _on_undo(self) -> None:
        """Handle Undo button click."""
        # Block during replay mode
        if self._replay_mode:
            self._show_message("Disabled in replay")
            return

        if self._game is None:
            return

        if self._undo_count >= self._max_undos_per_game:
            self._show_message("Max undos reached")
            return

        if self._game.undo():
            self._undo_count += 1
            self._update_undo_counter_label()
            self._show_message("")
            self._update_display()
        else:
            self._show_message("Nothing to undo")

    def _on_pass(self) -> None:
        """Handle Pass button click."""
        # Block during replay mode
        if self._replay_mode:
            self._show_message("Disabled in replay")
            return

        if self._game is None:
            return

        # Ignore if it's AI's turn
        if self._is_current_player_ai():
            return

        # Capture current player before pass (it will switch after)
        current_player = self._game.get_current_player()

        if self._game.pass_turn():
            # Record the pass
            self._recorder.record_move(current_player, "pass")
            self._show_message("")
            self._update_display()

            # If next player is AI, schedule AI turn
            if self._game.is_running() and self._is_current_player_ai():
                self._root.after(self.AI_DELAY_MS, self._execute_ai_turn)
        else:
            if self._game_type == "gomoku":
                self._show_message("Pass not allowed in Gomoku")
            elif self._game_type == "reversi":
                self._show_message("You have legal moves")
            else:
                self._show_message("Cannot pass now")

    def _on_resign(self) -> None:
        """Handle Resign button click."""
        # Block during replay mode
        if self._replay_mode:
            self._show_message("Disabled in replay")
            return

        if self._game is None or not self._game.is_running():
            return

        player = self._game.get_current_player()
        result = messagebox.askyesno(
            "Confirm Resign",
            f"{'Black' if player == Player.BLACK else 'White'}, are you sure you want to resign?",
        )
        if result:
            # Record the resign before changing game state
            self._recorder.record_move(player, "resign")
            self._game.resign()
            self._show_message("")
            self._update_display()

    def _on_save(self) -> None:
        """Handle Save button click."""
        # Block during replay mode
        if self._replay_mode:
            self._show_message("Disabled in replay")
            return

        if self._game is None:
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Save Game",
        )
        if filepath:
            if self._game.save_to_file(filepath):
                # Generate replay filename and save replay
                replay_path = self._get_replay_filename(filepath)
                if self._recorder.save_to_file(replay_path):
                    self._show_message(f"Saved! Replay: {replay_path}")
                else:
                    self._show_message("Game saved, replay failed")
            else:
                self._show_message("Failed to save")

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

    def _on_load(self) -> None:
        """Handle Load button click."""
        # Block during replay mode
        if self._replay_mode:
            self._show_message("Disabled in replay")
            return

        if self._game is None:
            return

        filepath = filedialog.askopenfilename(
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Load Game",
        )
        if filepath:
            if self._game.load_from_file(filepath):
                # Reset undo counter on load
                self._undo_count = 0
                self._update_undo_counter_label()

                # Update board size from loaded game
                self._board_size = self._game.get_board().size
                self._board_size_var.set(str(self._board_size))

                # Resize canvas if needed
                canvas_size = self._board_size * self.CELL_SIZE + 2 * self.PADDING
                self._canvas.config(width=canvas_size, height=canvas_size)

                # Re-enable buttons if game is running
                if self._game.is_running():
                    self._set_game_buttons_state("normal")

                # Reset recorder for the loaded game (start fresh from this position)
                black_username = self._black_user.username if self._black_user else None
                white_username = self._white_user.username if self._white_user else None
                self._recorder.start_new_game(
                    self._game_type,
                    self._board_size,
                    black_username=black_username,
                    white_username=white_username,
                )

                self._show_message("Game loaded! Recording restarted.")
                self._update_display()

                # If next player is AI, schedule AI turn
                if self._game.is_running() and self._is_current_player_ai():
                    self._root.after(self.AI_DELAY_MS, self._execute_ai_turn)
            else:
                self._show_message("Failed to load")

    def _on_replay(self) -> None:
        """Handle Replay button click - enter replay mode."""
        # Block if already in replay mode
        if self._replay_mode:
            self._show_message("Already in replay mode")
            return

        # Open file dialog to select replay file
        filepath = filedialog.askopenfilename(
            filetypes=[
                ("Replay files", "*.replay.json"),
                ("JSON files", "*.json"),
                ("All files", "*.*"),
            ],
            title="Select Replay File",
        )
        if not filepath:
            return

        # Load replay data
        replay_data = self._load_replay_data(filepath)
        if replay_data is None:
            self._show_message("Failed to load replay")
            return

        # Validate required fields
        if "game_type" not in replay_data or "board_size" not in replay_data:
            self._show_message("Invalid replay format")
            return

        # Enter replay mode
        self._enter_replay_mode(replay_data)

    def _load_replay_data(self, path: str) -> dict | None:
        """
        Load replay data from a JSON file.

        Args:
            path: Path to the replay JSON file.

        Returns:
            The replay data dictionary, or None on error.
        """
        try:
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
        except (json.JSONDecodeError, IOError, OSError):
            return None

    def _enter_replay_mode(self, replay_data: dict) -> None:
        """
        Enter replay mode with the given replay data.

        Args:
            replay_data: The loaded replay JSON data.
        """
        # Store replay state
        self._replay_mode = True
        self._replay_data = replay_data
        self._replay_index = 0

        # Extract metadata
        self._game_type = replay_data.get("game_type", "gomoku")
        self._board_size = replay_data.get("board_size", 15)
        black_username = replay_data.get("black_username")
        white_username = replay_data.get("white_username")

        # Create a new Game instance
        self._game = GameFactory.create_game(self._game_type)
        if self._game is None:
            self._show_message(f"Game type '{self._game_type}' not available")
            self._replay_mode = False
            self._replay_data = None
            return

        # Start the game
        try:
            self._game.start(self._board_size)
        except ValueError as e:
            self._show_message(str(e))
            self._replay_mode = False
            self._replay_data = None
            return

        # Update UI vars
        self._game_type_var.set(self._game_type)
        self._board_size_var.set(str(self._board_size))

        # Resize canvas
        canvas_size = self._board_size * self.CELL_SIZE + 2 * self.PADDING
        self._canvas.config(width=canvas_size, height=canvas_size)

        # Disable normal game buttons
        self._set_game_buttons_state("disabled")
        self._start_btn["state"] = "disabled"
        self._game_type_combo["state"] = "disabled"
        self._size_combo["state"] = "disabled"
        self._black_controller_combo["state"] = "disabled"
        self._white_controller_combo["state"] = "disabled"
        self._replay_btn["state"] = "disabled"

        # Show replay control buttons
        self._replay_next_btn.pack(pady=3)
        self._replay_exit_btn.pack(pady=3)

        # Update player info labels with replay usernames
        black_label = black_username if black_username else "unknown"
        white_label = white_username if white_username else "unknown"
        self._black_info_label["text"] = f"Black: {black_label}"
        self._white_info_label["text"] = f"White: {white_label}"

        # Update display
        self._update_display()

        # Show replay info
        total_moves = len(replay_data.get("moves", []))
        self._show_message(f"Replay loaded ({total_moves} moves)")
        self._status_label["text"] = "Status: Replay - Press Next"

    def _apply_next_replay_move(self) -> None:
        """Apply the next move in the replay sequence."""
        if not self._replay_mode or self._replay_data is None:
            return

        moves = self._replay_data.get("moves", [])

        # Check if replay is finished
        if self._replay_index >= len(moves):
            self._show_message("Replay finished")
            self._status_label["text"] = "Status: Replay complete"
            return

        # Get the current move
        move = moves[self._replay_index]
        action = move.get("action", "")
        player_str = move.get("player", "black")
        move_index = move.get("move_index", self._replay_index)
        x = move.get("x")
        y = move.get("y")

        # Get username for display
        if player_str == "black":
            username = self._replay_data.get("black_username") or "Black"
        else:
            username = self._replay_data.get("white_username") or "White"

        # Apply the action
        success = False
        if action == "move" and x is not None and y is not None:
            success = self._game.play_move(x, y)
            action_desc = f"move ({x}, {y})"
        elif action == "pass":
            success = self._game.pass_turn()
            action_desc = "pass"
        elif action == "resign":
            self._game.resign()
            success = True
            action_desc = "resign"
        else:
            self._show_message(f"Unknown action: {action}")
            self._replay_index += 1
            return

        if success:
            self._replay_index += 1
            # Update display
            self._update_display()
            # Show move info
            player_label = player_str.capitalize()
            self._show_message(
                f"Move {move_index}: {player_label} ({username}) {action_desc}"
            )

            # Update status
            remaining = len(moves) - self._replay_index
            if remaining > 0:
                self._status_label["text"] = f"Status: Replay ({remaining} left)"
            else:
                self._status_label["text"] = "Status: Replay complete"
        else:
            self._show_message(f"Failed to apply move {move_index}")
            self._replay_index += 1  # Skip failed move

    def _exit_replay_mode(self) -> None:
        """Exit replay mode and return to normal state."""
        # Clear replay state
        self._replay_mode = False
        self._replay_data = None
        self._replay_index = 0

        # Clear game state
        self._game = None

        # Hide replay control buttons
        self._replay_next_btn.pack_forget()
        self._replay_exit_btn.pack_forget()

        # Re-enable normal controls
        self._start_btn["state"] = "normal"
        self._game_type_combo["state"] = "readonly"
        self._replay_btn["state"] = "normal"
        self._on_game_type_changed()  # Reset size combo state

        # Reset labels
        self._black_info_label["text"] = "Black: -"
        self._white_info_label["text"] = "White: -"
        self._player_label["text"] = "Current: -"
        self._status_label["text"] = "Status: Not started"
        self._show_message("")

        # Clear the canvas
        self._canvas.delete("all")

    def _read_controller_settings(self) -> None:
        """Read controller settings from the UI combo boxes."""
        # Map display text to internal controller strings
        controller_map = {
            "Human": self.CONTROLLER_HUMAN,
            "AI (Level 1)": self.CONTROLLER_AI1,
            "AI (Level 2)": self.CONTROLLER_AI2,
            "AI (Level 3)": self.CONTROLLER_AI3,
        }

        black_text = self._black_controller_var.get()
        white_text = self._white_controller_var.get()

        self._black_controller = controller_map.get(black_text, self.CONTROLLER_HUMAN)
        self._white_controller = controller_map.get(white_text, self.CONTROLLER_HUMAN)

    def _is_current_player_ai(self) -> bool:
        """
        Check if the current player is controlled by AI.

        Returns:
            True if current player is AI-controlled, False otherwise.
        """
        if self._game is None:
            return False
        if self._game_type != "reversi":
            return False

        current = self._game.get_current_player()
        if current == Player.BLACK:
            return self._black_controller != self.CONTROLLER_HUMAN
        else:
            return self._white_controller != self.CONTROLLER_HUMAN

    def _get_current_controller(self) -> str:
        """Get the controller type for the current player."""
        if self._game is None:
            return self.CONTROLLER_HUMAN
        current = self._game.get_current_player()
        if current == Player.BLACK:
            return self._black_controller
        else:
            return self._white_controller

    def _execute_ai_turn(self) -> None:
        """Execute an AI turn for the current player (Reversi only)."""
        # Guard conditions
        if self._game is None:
            return
        if not self._game.is_running():
            return
        if self._game_type != "reversi":
            return
        if not self._is_current_player_ai():
            return

        # Prevent re-entry
        if self._ai_thinking:
            return
        self._ai_thinking = True

        try:
            current = self._game.get_current_player()
            controller = self._get_current_controller()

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

            player_name = "Black" if current == Player.BLACK else "White"

            if move is not None:
                x, y = move
                if self._game.play_move(x, y):
                    # Record the AI move
                    self._recorder.record_move(current, "move", x, y)
                    self._show_message(f"{ai_label} ({player_name}): ({x}, {y})")
            else:
                # No legal moves, try to pass
                if self._game.pass_turn():
                    self._recorder.record_move(current, "pass")
                    self._show_message(f"{ai_label} ({player_name}) passes")

            # Update the display
            self._update_display()

            # If game is still running and next player is also AI, schedule next turn
            if self._game.is_running() and self._is_current_player_ai():
                self._root.after(self.AI_DELAY_MS, self._execute_ai_turn)

        finally:
            self._ai_thinking = False

    def _login_or_register_player_gui(
        self, role: str
    ) -> tuple[UserAccount | None, bool] | None:
        """
        Show a dialog for a player to login, register, or play as guest.

        Args:
            role: "Black" or "White" for display messages.

        Returns:
            A tuple of (UserAccount or None, is_guest: bool), or None if cancelled.
        """
        while True:
            # Ask user to choose action
            choice = simpledialog.askstring(
                f"Player Setup - {role}",
                f"Select option for {role}:\n\n"
                "  1 = Login with existing account\n"
                "  2 = Register new account\n"
                "  3 = Play as guest\n\n"
                "Enter 1, 2, or 3:",
                parent=self._root,
            )

            if choice is None:
                # User pressed Cancel
                return None

            choice = choice.strip()

            if choice == "1":
                # Login
                username = simpledialog.askstring(
                    f"{role} Login", "Username:", parent=self._root
                )
                if username is None:
                    continue  # Go back to choice

                password = simpledialog.askstring(
                    f"{role} Login", "Password:", parent=self._root, show="*"
                )
                if password is None:
                    continue

                user = self._accounts.authenticate(username.strip(), password)
                if user is not None:
                    messagebox.showinfo(
                        "Login Successful",
                        f"Welcome back, {user.username}!\n"
                        f"Wins: {user.wins}, Total: {user.total_games}",
                        parent=self._root,
                    )
                    return (user, False)
                else:
                    messagebox.showerror(
                        "Login Failed",
                        "Invalid username or password.",
                        parent=self._root,
                    )

            elif choice == "2":
                # Register
                username = simpledialog.askstring(
                    f"{role} Register", "Choose username:", parent=self._root
                )
                if username is None:
                    continue

                password = simpledialog.askstring(
                    f"{role} Register", "Choose password:", parent=self._root, show="*"
                )
                if password is None:
                    continue

                user = self._accounts.register(username.strip(), password)
                if user is not None:
                    messagebox.showinfo(
                        "Registration Successful",
                        f"Account created! Welcome, {user.username}!",
                        parent=self._root,
                    )
                    return (user, False)
                else:
                    messagebox.showerror(
                        "Registration Failed",
                        "Username already exists or is invalid.",
                        parent=self._root,
                    )

            elif choice == "3":
                # Guest
                return (None, True)

            else:
                messagebox.showwarning(
                    "Invalid Choice",
                    "Please enter 1, 2, or 3.",
                    parent=self._root,
                )

    def _setup_players_for_game_gui(self) -> bool:
        """
        Set up player accounts for both Black and White via GUI dialogs.

        Returns:
            True if setup completed, False if user cancelled.
        """
        # Setup Black player
        result = self._login_or_register_player_gui("Black")
        if result is None:
            return False
        self._black_user, self._black_is_guest = result

        # Setup White player
        result = self._login_or_register_player_gui("White")
        if result is None:
            return False
        self._white_user, self._white_is_guest = result

        return True

    def _get_player_info_text(self, user: UserAccount | None, is_guest: bool) -> str:
        """
        Build a display string for a player's info.

        Args:
            user: The UserAccount, or None.
            is_guest: Whether the player is a guest.

        Returns:
            A formatted string like "alice (3W/5L)" or "guest".
        """
        if user is not None:
            losses = user.total_games - user.wins
            return f"{user.username} ({user.wins}W/{losses}L)"
        elif is_guest:
            return "guest"
        else:
            return "-"

    def _update_player_info_labels(self) -> None:
        """Update the player info labels with current user data."""
        black_info = self._get_player_info_text(self._black_user, self._black_is_guest)
        white_info = self._get_player_info_text(self._white_user, self._white_is_guest)

        self._black_info_label["text"] = f"Black: {black_info}"
        self._white_info_label["text"] = f"White: {white_info}"

    def _update_account_stats_on_game_end(self, game: Game) -> None:
        """
        Update account statistics when a game ends.

        Args:
            game: The game instance that has ended.
        """
        # Don't update stats during replay mode
        if self._replay_mode:
            return

        status = game.get_status()

        # Determine winners based on game status
        black_win = False
        white_win = False
        is_over = True

        if status == GameStatus.BLACK_WIN:
            black_win = True
        elif status == GameStatus.WHITE_WIN:
            white_win = True
        elif status == GameStatus.BLACK_RESIGNED:
            white_win = True
        elif status == GameStatus.WHITE_RESIGNED:
            black_win = True
        elif status == GameStatus.DRAW:
            pass  # Both lose (is_win=False for both)
        elif status == GameStatus.RUNNING:
            is_over = False
        else:
            is_over = False

        if not is_over:
            return

        # Update stats for logged-in users (not guests)
        if self._black_user is not None and not self._black_is_guest:
            self._accounts.record_result(self._black_user.username, black_win)
            # Refresh user object to get updated stats
            self._black_user = self._accounts.get_user(self._black_user.username)

        if self._white_user is not None and not self._white_is_guest:
            self._accounts.record_result(self._white_user.username, white_win)
            # Refresh user object to get updated stats
            self._white_user = self._accounts.get_user(self._white_user.username)

    def run(self) -> None:
        """Start the GUI main loop."""
        self._root.mainloop()


def run_gui() -> None:
    """Entry point function to start the GUI client."""
    client = GuiClient()
    client.run()


if __name__ == "__main__":
    run_gui()
