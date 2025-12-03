"""User account system for the board game platform.

This module provides:
  - UserAccount: A dataclass representing a user with credentials and stats
  - AccountRepository: A class for managing user accounts with JSON persistence

The module is self-contained and does not depend on any UI code.
"""

import hashlib
import json
import os
from dataclasses import dataclass, field
from typing import Dict


def hash_password(password: str) -> str:
    """
    Hash a password using SHA-256.

    Args:
        password: The plaintext password to hash.

    Returns:
        The hexadecimal SHA-256 hash of the password.
    """
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


def verify_password(password: str, password_hash: str) -> bool:
    """
    Verify a password against a stored hash.

    Args:
        password: The plaintext password to verify.
        password_hash: The stored SHA-256 hash to compare against.

    Returns:
        True if the password matches the hash, False otherwise.
    """
    return hash_password(password) == password_hash


@dataclass
class UserAccount:
    """
    Represents a user account with credentials and game statistics.

    Attributes:
        username: The unique username for the account.
        password_hash: SHA-256 hash of the user's password.
        total_games: Total number of games played by this user.
        wins: Number of games won by this user.
    """

    username: str
    password_hash: str
    total_games: int = field(default=0)
    wins: int = field(default=0)

    def to_dict(self) -> dict:
        """
        Convert the UserAccount to a dictionary for JSON serialization.

        Returns:
            A dictionary representation of this account.
        """
        return {
            "username": self.username,
            "password_hash": self.password_hash,
            "total_games": self.total_games,
            "wins": self.wins,
        }

    @staticmethod
    def from_dict(data: dict) -> "UserAccount":
        """
        Create a UserAccount from a dictionary.

        Args:
            data: A dictionary containing user account fields.

        Returns:
            A UserAccount instance populated from the dictionary.

        Raises:
            KeyError: If required fields are missing from the dictionary.
        """
        return UserAccount(
            username=data["username"],
            password_hash=data["password_hash"],
            total_games=data.get("total_games", 0),
            wins=data.get("wins", 0),
        )

    @property
    def win_rate(self) -> float:
        """
        Calculate the win rate as a percentage.

        Returns:
            The win rate (0.0 to 100.0), or 0.0 if no games played.
        """
        if self.total_games == 0:
            return 0.0
        return (self.wins / self.total_games) * 100.0


class AccountRepository:
    """
    Repository for managing user accounts with JSON file persistence.

    This class handles:
      - Loading accounts from a JSON file on initialization
      - Saving accounts to disk after modifications
      - User registration with password hashing
      - Authentication with password verification
      - Recording game results (wins/losses)

    The JSON file structure:
        {
            "username1": {"username": "...", "password_hash": "...", ...},
            "username2": {...},
            ...
        }
    """

    def __init__(self, path: str = "accounts.json"):
        """
        Initialize the AccountRepository.

        Args:
            path: Path to the JSON file for storing accounts.
                  If the file exists, accounts are loaded from it.
        """
        self._path = path
        self._accounts: Dict[str, UserAccount] = {}
        self._load_from_disk()

    def _load_from_disk(self) -> None:
        """
        Load accounts from the JSON file.

        If the file does not exist or is invalid, the repository
        starts with an empty account dictionary.
        """
        if not os.path.exists(self._path):
            return

        try:
            with open(self._path, "r", encoding="utf-8") as f:
                data = json.load(f)

            if not isinstance(data, dict):
                # Invalid format, treat as empty
                return

            for username, user_data in data.items():
                try:
                    account = UserAccount.from_dict(user_data)
                    self._accounts[username] = account
                except (KeyError, TypeError):
                    # Skip invalid entries
                    continue

        except (json.JSONDecodeError, IOError, OSError):
            # File is invalid or unreadable, treat as empty
            pass

    def _save_to_disk(self) -> None:
        """
        Save all accounts to the JSON file.

        The file is created if it doesn't exist, or overwritten if it does.
        """
        data = {
            username: account.to_dict() for username, account in self._accounts.items()
        }

        try:
            with open(self._path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except (IOError, OSError):
            # Silently fail on write errors
            pass

    def get_user(self, username: str) -> UserAccount | None:
        """
        Retrieve a user account by username.

        Args:
            username: The username to look up.

        Returns:
            The UserAccount if found, None otherwise.
        """
        return self._accounts.get(username)

    def register(self, username: str, password: str) -> UserAccount | None:
        """
        Register a new user account.

        Args:
            username: The desired username (must be unique).
            password: The plaintext password (will be hashed before storage).

        Returns:
            The newly created UserAccount on success,
            None if the username already exists.
        """
        # Check if username already exists
        if username in self._accounts:
            return None

        # Validate username (non-empty)
        if not username or not username.strip():
            return None

        # Create new account with hashed password
        account = UserAccount(
            username=username,
            password_hash=hash_password(password),
            total_games=0,
            wins=0,
        )

        # Store and persist
        self._accounts[username] = account
        self._save_to_disk()

        return account

    def authenticate(self, username: str, password: str) -> UserAccount | None:
        """
        Authenticate a user with username and password.

        Args:
            username: The username to authenticate.
            password: The plaintext password to verify.

        Returns:
            The UserAccount if authentication succeeds,
            None if username not found or password incorrect.
        """
        account = self._accounts.get(username)

        if account is None:
            return None

        if verify_password(password, account.password_hash):
            return account

        return None

    def record_result(self, username: str, is_win: bool) -> None:
        """
        Record a game result for a user.

        Args:
            username: The username of the player.
            is_win: True if the player won, False if they lost.

        Note:
            If the username does not exist, this method does nothing.
        """
        account = self._accounts.get(username)

        if account is None:
            return

        account.total_games += 1
        if is_win:
            account.wins += 1

        self._save_to_disk()

    def get_all_users(self) -> list[UserAccount]:
        """
        Get a list of all registered user accounts.

        Returns:
            A list of all UserAccount instances, sorted by username.
        """
        return sorted(self._accounts.values(), key=lambda a: a.username)

    def delete_user(self, username: str) -> bool:
        """
        Delete a user account.

        Args:
            username: The username of the account to delete.

        Returns:
            True if the account was deleted, False if it didn't exist.
        """
        if username not in self._accounts:
            return False

        del self._accounts[username]
        self._save_to_disk()
        return True
