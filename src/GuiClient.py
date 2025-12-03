"""Tkinter-based GUI client for the board game platform.

This module provides `GuiClient`, a graphical alternative to the
`ConsoleClient`. It uses the same `Game` interface via `GameFactory`
without modifying any game logic.

Classes:
    - GuiClient: Main GUI class managing Tkinter widgets and game state
Functions:
    - run_gui: Convenience entry-point that instantiates and starts `GuiClient`
"""

import tkinter as tk
from tkinter import ttk, filedialog, messagebox

from Board import Cell
from Game import Game, GameStatus, Player
from GameFactory import GameFactory


class GuiClient:
    """A Tkinter-based GUI client for playing board games."""

    # Cell size in pixels
    CELL_SIZE = 30
    # Stone radius
    STONE_RADIUS = 12
    # Board padding
    PADDING = 20

    def __init__(self):
        """Initialize the GUI client."""
        self._game: Game | None = None
        self._game_type: str = "gomoku"
        self._board_size: int = 15
        self._max_undos_per_game: int = 3
        self._undo_count: int = 0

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

        # Middle: Canvas for the board
        self._canvas_frame = ttk.Frame(self._root, padding="10")
        self._canvas_frame.grid(row=1, column=0, sticky="nsew")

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
        right_frame.grid(row=1, column=1, sticky="ns")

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
        """Update board size options when game type changes."""
        game_type = self._game_type_var.get()
        if game_type == "reversi":
            # Reversi is fixed at 8x8
            self._size_combo["values"] = ["8"]
            self._board_size_var.set("8")
            self._size_combo["state"] = "disabled"
        elif game_type == "go":
            self._size_combo["values"] = ["9", "13", "19"]
            self._board_size_var.set("19")
            self._size_combo["state"] = "readonly"
        else:
            self._size_combo["values"] = [str(i) for i in range(8, 20)]
            self._board_size_var.set("15")
            self._size_combo["state"] = "readonly"

    def _set_game_buttons_state(self, state: str) -> None:
        """Enable or disable game action buttons."""
        self._undo_btn["state"] = state
        self._pass_btn["state"] = state
        self._resign_btn["state"] = state
        self._save_btn["state"] = state
        self._restart_btn["state"] = state

    def _start_game(self) -> None:
        """Start a new game with the selected settings."""
        self._game_type = self._game_type_var.get()
        try:
            self._board_size = int(self._board_size_var.get())
        except ValueError:
            self._show_message("Invalid board size")
            return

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

        # Disable buttons if game ended
        if not self._game.is_running():
            self._undo_btn["state"] = "disabled"
            self._pass_btn["state"] = "disabled"
            self._resign_btn["state"] = "disabled"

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
        if self._game is None or not self._game.is_running():
            return

        # Calculate board coordinates from click position
        x = round((event.x - self.PADDING) / self.CELL_SIZE)
        y = round((event.y - self.PADDING) / self.CELL_SIZE)

        # Check bounds
        if not self._game.get_board().is_inside(x, y):
            return

        # Try to play the move
        if self._game.play_move(x, y):
            self._show_message("")
            self._update_display()
        else:
            self._show_message(f"Invalid move at ({x}, {y})")

    def _on_undo(self) -> None:
        """Handle Undo button click."""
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
        if self._game is None:
            return

        if self._game.pass_turn():
            self._show_message("")
            self._update_display()
        else:
            if self._game_type == "gomoku":
                self._show_message("Pass not allowed in Gomoku")
            elif self._game_type == "reversi":
                self._show_message("You have legal moves")
            else:
                self._show_message("Cannot pass now")

    def _on_resign(self) -> None:
        """Handle Resign button click."""
        if self._game is None or not self._game.is_running():
            return

        player = self._game.get_current_player()
        result = messagebox.askyesno(
            "Confirm Resign",
            f"{'Black' if player == Player.BLACK else 'White'}, are you sure you want to resign?",
        )
        if result:
            self._game.resign()
            self._show_message("")
            self._update_display()

    def _on_save(self) -> None:
        """Handle Save button click."""
        if self._game is None:
            return

        filepath = filedialog.asksaveasfilename(
            defaultextension=".txt",
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
            title="Save Game",
        )
        if filepath:
            if self._game.save_to_file(filepath):
                self._show_message("Game saved!")
            else:
                self._show_message("Failed to save")

    def _on_load(self) -> None:
        """Handle Load button click."""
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

                self._show_message("Game loaded!")
                self._update_display()
            else:
                self._show_message("Failed to load")

    def run(self) -> None:
        """Start the GUI main loop."""
        self._root.mainloop()


def run_gui() -> None:
    """Entry point function to start the GUI client."""
    client = GuiClient()
    client.run()


if __name__ == "__main__":
    run_gui()
