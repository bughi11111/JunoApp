"""Repository for loading the restaurant and wine catalog."""

from __future__ import annotations

import json
from collections import OrderedDict
from pathlib import Path

from app.models.menu_item import MenuItem


class MenuRepository:
    """Loads menu items from JSON data source."""

    def __init__(self, menu_file: Path) -> None:
        self._menu_file = Path(menu_file)

    def get_all_items(self) -> list[MenuItem]:
        """Return flat list of menu items."""
        if not self._menu_file.exists():
            return []
        with self._menu_file.open("r", encoding="utf-8") as handle:
            raw_items = json.load(handle)

        return [
            MenuItem(
                id=str(entry["id"]),
                category=str(entry["category"]),
                name=str(entry["name"]),
                price=int(entry["price"]),
                currency=str(entry.get("currency", "RON")),
                description=str(entry.get("description", "")),
            )
            for entry in raw_items
        ]

    def get_grouped_by_category(self) -> dict[str, list[MenuItem]]:
        """Return menu items grouped by category while preserving catalog order."""
        grouped: OrderedDict[str, list[MenuItem]] = OrderedDict()
        for item in self.get_all_items():
            grouped.setdefault(item.category, []).append(item)
        return dict(grouped)
