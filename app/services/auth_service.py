"""Authentication and session management service."""

from __future__ import annotations

from dataclasses import dataclass

from app.core.security import hash_password, is_hashed_password, verify_password
from app.models.user import User
from app.repositories.user_repository import DuplicateUserError, UserRepository


@dataclass(frozen=True)
class AuthResult:
    """Outcome of a login or registration attempt."""

    success: bool
    message: str
    user: User | None = None


class AuthService:
    """Handles user authentication, registration, and active session state."""

    def __init__(self, user_repository: UserRepository) -> None:
        self._users = user_repository
        self._current_user: User | None = None

    @property
    def current_user(self) -> User | None:
        """Return currently authenticated user, if any."""
        return self._current_user

    @property
    def current_username(self) -> str:
        """Return active username or 'guest'."""
        return self._current_user.username if self._current_user else "guest"

    def login(self, username: str, password: str) -> AuthResult:
        """Validate credentials and open a user session."""
        clean_user = username.strip()
        if not clean_user or not password:
            return AuthResult(success=False, message="Please enter both username and password.")

        user = self._users.get_by_username(clean_user)
        if user is None or not verify_password(password, user.password_hash):
            return AuthResult(success=False, message="Username or password is incorrect.")

        # Transparently upgrade legacy plaintext password hashes on first successful login
        if not is_hashed_password(user.password_hash):
            upgraded_hash = hash_password(password)
            self._users.update_password_hash(user.id, upgraded_hash)
            user = User(
                id=user.id,
                username=user.username,
                password_hash=upgraded_hash,
                created_at=user.created_at,
            )

        self._current_user = user
        return AuthResult(success=True, message=f"Welcome back, {user.username}!", user=user)

    def register(self, username: str, password: str) -> AuthResult:
        """Create a new user account with hashed credentials."""
        clean_user = username.strip()
        if not clean_user or not password:
            return AuthResult(success=False, message="Please fill in all fields.")
        if len(clean_user) < 3:
            return AuthResult(success=False, message="Username must be at least 3 characters.")
        if len(password) < 4:
            return AuthResult(success=False, message="Password must be at least 4 characters.")

        pw_hash = hash_password(password)
        try:
            user = self._users.create(clean_user, pw_hash)
        except DuplicateUserError:
            return AuthResult(success=False, message="Username already exists.")

        return AuthResult(success=True, message="Account created! You can log in now.", user=user)

    def logout(self) -> None:
        """Clear the active user session."""
        self._current_user = None
