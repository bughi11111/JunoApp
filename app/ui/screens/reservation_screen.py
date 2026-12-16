"""Table reservation screen."""

from __future__ import annotations

from kivy.app import App
from kivy.properties import BooleanProperty, ObjectProperty, StringProperty
from kivy.uix.screenmanager import Screen

from app.ui.widgets.common import show_toast
from app.ui.widgets.table_widgets import SlotChipButton, TableButton
from app.viewmodels.reservation_viewmodel import ReservationViewModel


class ReservationScreen(Screen):
    """Interactive table booking screen backed by ReservationViewModel."""

    view_model: ReservationViewModel | None = ObjectProperty(None, allownone=True)
    status_message = StringProperty("Select a time slot, duration, and table")
    can_confirm = BooleanProperty(False)
    _initialized: bool = False

    def on_pre_enter(self, *args) -> None:
        if not self._initialized:
            self._build_dynamic_controls()
            self._initialized = True
        self._resolve_vm().refresh_availability()
        self._sync_ui()

    def _build_dynamic_controls(self) -> None:
        vm = self._resolve_vm()

        slots_container = self.ids.time_slots_grid
        slots_container.clear_widgets()
        for slot in vm.time_slots:
            btn = SlotChipButton(text=slot, value=slot, size_hint_x=None, width="78dp")
            btn.bind(on_release=lambda inst: self._on_select_slot(inst.value))
            slots_container.add_widget(btn)

        duration_container = self.ids.duration_box
        duration_container.clear_widgets()
        for dur in vm.durations:
            btn = SlotChipButton(text=dur, value=dur)
            btn.bind(on_release=lambda inst: self._on_select_duration(inst.value))
            duration_container.add_widget(btn)

        tables_grid = self.ids.tables_grid
        tables_grid.clear_widgets()
        for table_num in range(1, vm.table_count + 1):
            btn = TableButton(table_number=table_num, text=f"Table {table_num}")
            btn.bind(on_release=lambda inst: self._on_click_table(inst.table_number))
            tables_grid.add_widget(btn)

    def _on_select_slot(self, slot: str) -> None:
        self._resolve_vm().select_time_slot(slot)
        self._sync_ui()

    def _on_select_duration(self, duration: str) -> None:
        self._resolve_vm().select_duration(duration)
        self._sync_ui()

    def _on_click_table(self, table_number: int) -> None:
        self._resolve_vm().toggle_table(table_number)
        self._sync_ui()

    def confirm_booking(self) -> None:
        """Persist booking and display confirmation feedback."""
        result = self._resolve_vm().confirm()
        self._sync_ui()
        if result.success:
            show_toast("Table Reserved", result.message, duration=2.0)

    def _sync_ui(self) -> None:
        vm = self._resolve_vm()
        self.status_message = vm.status_message
        self.can_confirm = vm.can_confirm

        for child in self.ids.time_slots_grid.children:
            if isinstance(child, SlotChipButton):
                child.selected = "1" if child.value == vm.selected_time_slot else "0"

        for child in self.ids.duration_box.children:
            if isinstance(child, SlotChipButton):
                child.selected = "1" if child.value == vm.selected_duration else "0"

        for child in self.ids.tables_grid.children:
            if isinstance(child, TableButton):
                child.state_name = vm.get_table_state(child.table_number)

    def _resolve_vm(self) -> ReservationViewModel:
        if self.view_model is None:
            self.view_model = App.get_running_app().reservation_vm
        return self.view_model
