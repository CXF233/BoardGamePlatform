"""Factory helpers for creating supported game instances.

Use `GameFactory.create_game("gomoku")` or `("go")` to obtain a
concrete `Game` instance. `get_supported_games()` returns the list
of recognized game type strings.
"""

from Game import Game
from GomokuGame import GomokuGame
from GoGame import GoGame
from ReversiGame import ReversiGame


class GameFactory:
    """Factory class for creating game instances."""

    @staticmethod
    def create_game(game_type: str) -> Game | None:
        """
        Create a game instance based on the game type.

        Args:
            game_type: The type of game to create ("gomoku" or "go").

        Returns:
            A Game instance if the type is valid, None otherwise.
        """
        game_type = game_type.lower().strip()

        if game_type == "gomoku":
            return GomokuGame()
        elif game_type == "go":
            return GoGame()
        elif game_type == "reversi":
            return ReversiGame()
        else:
            return None

    @staticmethod
    def get_supported_games() -> list[str]:
        """
        Get the list of supported game types.

        Returns:
            A list of supported game type strings.
        """
        return ["gomoku", "go", "reversi"]
