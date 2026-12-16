"""Table selection button widget for reservations."""

from __future__ import annotations

from kivy.properties import NumericProperty, StringProperty
from kivy.uix.button import Button


class TableButton(Button):
    """Interactive table tile showing availability state ('free', 'selected', 'reserved')."""

    table_number = NumericProperty(1)
    state_name = StringProperty("free")


class SlotChipButton(Button):
    """Selectable chip button for time slots and booking durations."""

    value = StringProperty("")
    selected = StringProperty("0")
