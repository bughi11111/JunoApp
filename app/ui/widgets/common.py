"""Shared navigation and feedback widgets."""

from __future__ import annotations

from kivy.app import App
from kivy.clock import Clock
from kivy.properties import StringProperty
from kivy.uix.button import Button
from kivy.uix.dropdown import DropDown
from kivy.uix.label import Label
from kivy.uix.popup import Popup


class BackButton(Button):
    """Circular back arrow button for screen headers."""


class NavMenuDropdown(DropDown):
    """Top-left navigation dropdown menu."""

    def navigate_to(self, screen_name: str) -> None:
        """Navigate to a named screen and close dropdown."""
        App.get_running_app().navigate_to(screen_name)
        self.dismiss()

    def logout(self) -> None:
        """Sign out via app controller and close dropdown."""
        App.get_running_app().logout()
        self.dismiss()


class CartBadgeButton(Button):
    """Header shortcut button displaying cart icon and item count."""

    badge_text = StringProperty("0")


def show_toast(title: str, message: str, duration: float = 1.4) -> None:
    """Display a short auto-dismissing notification popup."""
    content = Label(
        text=message,
        halign="center",
        valign="middle",
        color=(1, 1, 1, 1),
    )
    content.bind(size=lambda lbl, sz: setattr(lbl, "text_size", (sz[0] - 20, None)))
    popup = Popup(
        title=title,
        content=content,
        size_hint=(None, None),
        size=("270dp", "140dp"),
        auto_dismiss=True,
    )
    popup.open()
    if duration > 0:
        Clock.schedule_once(lambda _dt: popup.dismiss(), duration)
