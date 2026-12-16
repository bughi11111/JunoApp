"""Login and account creation screen."""

from __future__ import annotations

from kivy.app import App
from kivy.properties import ObjectProperty
from kivy.uix.screenmanager import Screen

from app.ui.theme import THEME
from app.viewmodels.auth_viewmodel import AuthViewModel


class LoginScreen(Screen):
    """Handles user login and registration UI interactions."""

    view_model: AuthViewModel | None = ObjectProperty(None, allownone=True)

    def on_pre_enter(self, *args) -> None:
        self._clear_feedback()

    def handle_login(self, username: str, password: str) -> None:
        """Authenticate via AuthViewModel and transition to home on success."""
        vm = self._resolve_vm()
        result = vm.login(username, password)
        if result.success:
            self._clear_inputs()
            self._clear_feedback()
            App.get_running_app().navigate_to("home")
        else:
            self._set_feedback(result.message, is_error=True)

    def handle_register(self, username: str, password: str) -> None:
        """Create account via AuthViewModel and display status feedback."""
        vm = self._resolve_vm()
        result = vm.register(username, password)
        self._set_feedback(result.message, is_error=not result.success)

    def _resolve_vm(self) -> AuthViewModel:
        if self.view_model is None:
            self.view_model = App.get_running_app().auth_vm
        return self.view_model

    def _set_feedback(self, message: str, is_error: bool) -> None:
        label = self.ids.feedback_label
        label.text = message
        label.color = THEME.danger if is_error else THEME.green

    def _clear_feedback(self) -> None:
        if "feedback_label" in self.ids:
            self.ids.feedback_label.text = ""

    def _clear_inputs(self) -> None:
        self.ids.user_input.text = ""
        self.ids.pass_input.text = ""
