This is a coursework project for an Object-Oriented Programming class.

Goal: implement a simple console-based board game platform in python that supports Gomoku and Go.
Requirements:
- Two players (black and white) take turns placing stones on a board.
- Support Gomoku and Go as two game types.
- Provide a console client that interacts with a generic Game interface.
- Support: start game, choose game type and board size (8-19), make moves, pass (Go only), undo, resign, save/load game state.
- Code should be reasonably object-oriented but does not need to be "perfect". Focus on:
  - A Game interface or abstract class,
  - Two concrete classes GomokuGame and GoGame,
  - A separate ConsoleClient handling user input/output.
We want simple, readable code, not over-engineered.
