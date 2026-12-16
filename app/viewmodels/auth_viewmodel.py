"""ViewModel for Login and Registration."""

from __future__ import annotations

from app.services.auth_service import AuthResult, AuthService


class AuthViewModel:
    """Mediates authentication actions between LoginScreen and AuthService."""

    def __init__(self, auth_service: AuthService) -> None:
        self._auth = auth_service

    def login(self, username: str, password: str) -> AuthResult:
        """Attempt user sign-in."""
        return self._auth.login(username, password)

    def register(self, username: str, password: str) -> AuthResult:
        """Attempt new account creation."""
        return self._auth.register(username, password)

    def logout(self) -> None:
        """Clear session."""
        self._auth.logout()
