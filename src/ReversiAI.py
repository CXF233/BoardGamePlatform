"""AI implementations for Reversi.

This module provides AI functions for the ReversiGame. Implements:
  - Level 1 AI: Random legal move selection
  - Level 2 AI: Positional weighted evaluation
  - Level 3 AI: Monte Carlo Tree Search (MCTS)

Functions:
    - choose_random_move: Level 1 AI that picks a random legal move
    - choose_weighted_move: Level 2 AI that uses positional weights
    - choose_mcts_move: Level 3 AI that uses MCTS for decision making
"""

import copy
import math
import random
from random import choice
from typing import TYPE_CHECKING

from Board import Cell
from Game import GameStatus, Player

if TYPE_CHECKING:
    from ReversiGame import ReversiGame


# Position weights for 8x8 Reversi board
# Corners are highly valuable, X-squares (diagonal to corners) are dangerous
# Edges are moderately good, center is neutral
POSITION_WEIGHTS: list[list[int]] = [
    [100, -20, 10, 5, 5, 10, -20, 100],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [10, -2, 1, 1, 1, 1, -2, 10],
    [5, -2, 1, 1, 1, 1, -2, 5],
    [5, -2, 1, 1, 1, 1, -2, 5],
    [10, -2, 1, 1, 1, 1, -2, 10],
    [-20, -50, -2, -2, -2, -2, -50, -20],
    [100, -20, 10, 5, 5, 10, -20, 100],
]


def choose_random_move(game: "ReversiGame") -> tuple[int, int] | None:
    """
    Choose a random legal move for the current player (Level 1 AI).

    This is a very basic AI that simply picks one of the available legal
    moves at random. It does not evaluate board positions or look ahead.

    Args:
        game: The ReversiGame instance to analyze.

    Returns:
        A tuple (x, y) representing a randomly chosen legal move,
        or None if the game is not running or there are no legal moves.
    """
    if not game.is_running():
        return None

    current_player = game.get_current_player()
    legal_moves = game.get_legal_moves(current_player)

    if not legal_moves:
        return None

    return choice(legal_moves)


def choose_weighted_move(game: "ReversiGame") -> tuple[int, int] | None:
    """
    Choose the best legal move using positional weights (Level 2 AI).

    This AI evaluates each legal move by simulating it on a copy of the game
    and scoring the resulting board position using a static weight table.
    Corners are highly valued, while dangerous X-squares (diagonal to corners)
    are avoided.

    Args:
        game: The ReversiGame instance to analyze.

    Returns:
        A tuple (x, y) representing the best move based on positional scoring,
        or None if the game is not running or there are no legal moves.
    """
    if not game.is_running():
        return None

    current_player = game.get_current_player()
    legal_moves = game.get_legal_moves(current_player)

    if not legal_moves:
        return None

    player_cell = current_player.to_cell()
    best_score = float("-inf")
    best_moves: list[tuple[int, int]] = []

    for x, y in legal_moves:
        # Deep copy the game to simulate the move
        game_copy = copy.deepcopy(game)
        game_copy.play_move(x, y)

        # Evaluate the board for the original player
        score = _evaluate_board(game_copy, player_cell)

        if score > best_score:
            best_score = score
            best_moves = [(x, y)]
        elif score == best_score:
            best_moves.append((x, y))

    # Randomly pick among equally-scored best moves
    return choice(best_moves)


def _evaluate_board(game: "ReversiGame", player_cell: Cell) -> int:
    """
    Evaluate the board position for a given player using positional weights.

    Args:
        game: The ReversiGame instance to evaluate.
        player_cell: The Cell value (BLACK or WHITE) of the player to score for.

    Returns:
        The total weighted score of all stones belonging to the player.
    """
    board = game.get_board()
    score = 0

    for y in range(8):
        for x in range(8):
            if board.get(x, y) == player_cell:
                score += POSITION_WEIGHTS[y][x]

    return score


# =============================================================================
# Level 3 AI: Monte Carlo Tree Search (MCTS)
# =============================================================================


class MCTSNode:
    """
    A node in the MCTS tree.

    Each node represents a game state and stores statistics for MCTS:
      - game_state: A deep-copied ReversiGame instance at this node
      - parent: Parent node or None for root
      - move: The move (x, y) that led from parent to this node
      - children: List of child nodes
      - untried_moves: Legal moves not yet expanded
      - visits: Number of times this node has been visited
      - wins: Accumulated wins from the perspective of root_player
    """

    def __init__(
        self,
        game_state: "ReversiGame",
        parent: "MCTSNode | None" = None,
        move: tuple[int, int] | None = None,
    ):
        """
        Initialize an MCTS node.

        Args:
            game_state: The game state at this node (should be a deep copy).
            parent: The parent node, or None for root.
            move: The move that led to this state from the parent.
        """
        self.game_state = game_state
        self.parent = parent
        self.move = move
        self.children: list["MCTSNode"] = []
        self.visits: int = 0
        self.wins: float = 0.0

        # Get untried moves for the current player
        if game_state.is_running():
            current_player = game_state.get_current_player()
            self.untried_moves: list[tuple[int, int]] = list(
                game_state.get_legal_moves(current_player)
            )
        else:
            self.untried_moves = []

    def is_fully_expanded(self) -> bool:
        """Check if all legal moves from this node have been expanded."""
        return len(self.untried_moves) == 0

    def is_terminal(self) -> bool:
        """Check if this node represents a terminal game state."""
        return not self.game_state.is_running()

    def ucb1_score(self, exploration_constant: float = 1.414) -> float:
        """
        Calculate the UCB1 score for this node.

        UCB1 = Q + c * sqrt(log(N_parent) / N_child)

        Args:
            exploration_constant: The exploration parameter c (default sqrt(2)).

        Returns:
            The UCB1 score. Returns infinity if node has never been visited.
        """
        if self.visits == 0:
            return float("inf")

        if self.parent is None or self.parent.visits == 0:
            return float("inf")

        exploitation = self.wins / self.visits
        exploration = exploration_constant * math.sqrt(
            math.log(self.parent.visits) / (self.visits + 1e-9)
        )
        return exploitation + exploration

    def best_child(self, exploration_constant: float = 1.414) -> "MCTSNode":
        """
        Select the child with the highest UCB1 score.

        Args:
            exploration_constant: The exploration parameter for UCB1.

        Returns:
            The child node with the highest UCB1 score.
        """
        return max(self.children, key=lambda c: c.ucb1_score(exploration_constant))

    def expand(self) -> "MCTSNode":
        """
        Expand the node by adding a new child for an untried move.

        Returns:
            The newly created child node.
        """
        # Pop a random untried move
        move = self.untried_moves.pop()
        x, y = move

        # Create a deep copy of the game state
        new_game = copy.deepcopy(self.game_state)

        # Apply the move
        new_game.play_move(x, y)

        # Create and add the child node
        child = MCTSNode(new_game, parent=self, move=move)
        self.children.append(child)
        return child


def _simulate_random_playout(game: "ReversiGame", max_depth: int) -> GameStatus:
    """
    Perform a random playout from the given game state.

    Args:
        game: The game state to simulate from (will be mutated).
        max_depth: Maximum number of moves to simulate.

    Returns:
        The final game status after the playout.
    """
    depth = 0

    while game.is_running() and depth < max_depth:
        current_player = game.get_current_player()
        legal_moves = game.get_legal_moves(current_player)

        if legal_moves:
            # Pick a random move
            move = random.choice(legal_moves)
            game.play_move(move[0], move[1])
        else:
            # No legal moves, pass turn
            game.pass_turn()

        depth += 1

    return game.get_status()


def _get_reward(status: GameStatus, root_player: Player) -> float:
    """
    Calculate the reward for a terminal game status.

    Args:
        status: The final game status.
        root_player: The player from whose perspective we calculate reward.

    Returns:
        1.0 if root_player wins, 0.0 if root_player loses, 0.5 for draw.
    """
    if root_player == Player.BLACK:
        if status == GameStatus.BLACK_WIN:
            return 1.0
        elif status == GameStatus.WHITE_WIN or status == GameStatus.BLACK_RESIGNED:
            return 0.0
        elif status == GameStatus.WHITE_RESIGNED:
            return 1.0
        else:
            return 0.5  # Draw or running
    else:  # root_player == Player.WHITE
        if status == GameStatus.WHITE_WIN:
            return 1.0
        elif status == GameStatus.BLACK_WIN or status == GameStatus.WHITE_RESIGNED:
            return 0.0
        elif status == GameStatus.BLACK_RESIGNED:
            return 1.0
        else:
            return 0.5  # Draw or running


def choose_mcts_move(
    game: "ReversiGame",
    num_simulations: int = 200,
    max_depth: int = 60,
) -> tuple[int, int] | None:
    """
    Choose the best move using Monte Carlo Tree Search (Level 3 AI).

    This AI uses MCTS to explore the game tree through random simulations,
    building up statistics about which moves lead to better outcomes.

    The algorithm:
      1. Selection: Traverse the tree using UCB1 to balance exploration/exploitation
      2. Expansion: Add a new node for an untried move
      3. Simulation: Play a random game to completion
      4. Backpropagation: Update statistics back up the tree

    Args:
        game: The ReversiGame instance to analyze. Will NOT be modified.
        num_simulations: Number of MCTS iterations to run (default 200).
        max_depth: Maximum depth for random playouts (default 60).

    Returns:
        A tuple (x, y) representing the best move found by MCTS,
        or None if the game is not running or there are no legal moves.
    """
    if not game.is_running():
        return None

    root_player = game.get_current_player()
    legal_moves = game.get_legal_moves(root_player)

    if not legal_moves:
        return None

    # Create root node with a deep copy of the game
    root = MCTSNode(copy.deepcopy(game))

    for _ in range(num_simulations):
        # SELECTION: Start from root and select promising child nodes
        node = root

        while not node.is_terminal() and node.is_fully_expanded():
            if not node.children:
                # No children and fully expanded means no legal moves
                # This can happen when a pass is required
                break
            node = node.best_child()

        # EXPANSION: If node is not terminal and has untried moves, expand
        if not node.is_terminal() and node.untried_moves:
            node = node.expand()

        # SIMULATION: Run a random playout from this node
        sim_game = copy.deepcopy(node.game_state)
        final_status = _simulate_random_playout(sim_game, max_depth)

        # Calculate reward from root player's perspective
        reward = _get_reward(final_status, root_player)

        # BACKPROPAGATION: Update statistics back to root
        while node is not None:
            node.visits += 1
            node.wins += reward
            node = node.parent

    # Choose the child with the most visits
    if not root.children:
        # This shouldn't happen if there are legal moves, but handle it
        return legal_moves[0] if legal_moves else None

    best_child = max(root.children, key=lambda c: c.visits)
    return best_child.move
