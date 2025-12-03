"""Board Game Platform – source package.

This package contains the core logic and clients for the console-based
and GUI-based board game platform supporting **Gomoku** and **Go**.

Modules:
    Board         – Cell enum and Board class (square grid logic)
    Game          – GameStatus/Player enums and Game abstract base class
    GomokuGame    – Gomoku (five-in-a-row) implementation
    GoGame        – Simplified Go implementation (no Ko rule)
    GameFactory   – Factory helper to instantiate games by name
    ConsoleClient – Text-based CLI interface
    GuiClient     – Tkinter graphical interface
    main          – Entry-point for console client
    main_gui      – Entry-point for GUI client

Quick Start:
    Console::

        python src/main.py

    GUI::

        python src/main_gui.py
"""

__all__ = [
    "Board",
    "Cell",
    "Game",
    "GameStatus",
    "Player",
    "GomokuGame",
    "GoGame",
    "GameFactory",
    "ConsoleClient",
    "GuiClient",
]
