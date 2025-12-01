from Game import Game
from GomokuGame import GomokuGame

# GoGame import will be added once it's implemented
# from GoGame import GoGame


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
            # TODO: Implement GoGame and return it here
            # return GoGame()
            return None
        else:
            return None

    @staticmethod
    def get_supported_games() -> list[str]:
        """
        Get the list of supported game types.

        Returns:
            A list of supported game type strings.
        """
        return ["gomoku", "go"]
