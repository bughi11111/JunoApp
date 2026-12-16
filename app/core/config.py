"""Centralized application configuration and path resolution."""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent.parent.parent
APP_DIR = BASE_DIR / "app"
ASSETS_DIR = APP_DIR / "assets"
IMAGES_DIR = ASSETS_DIR / "images"
DATA_ASSETS_DIR = ASSETS_DIR / "data"
KV_DIR = APP_DIR / "ui" / "kv"
RUNTIME_DATA_DIR = BASE_DIR / "data"
LEGACY_DB_PATH = BASE_DIR / "SDA" / "utilizatori.db"


@dataclass(frozen=True)
class AppConfig:
    """Immutable configuration for the Juno mobile client."""

    app_title: str = "Juno Wine Garden"
    window_width: int = 360
    window_height: int = 740
    resizable: bool = False
    db_path: Path = Path(os.environ.get("JUNO_DB_PATH", str(RUNTIME_DATA_DIR / "juno.db")))
    menu_file: Path = DATA_ASSETS_DIR / "menu.json"
    orders_fallback_file: Path = RUNTIME_DATA_DIR / "orders.json"
    api_base_url: str = os.environ.get("JUNO_API_URL", "http://127.0.0.1:5000")
    notification_poll_interval: float = 3.0
    table_count: int = 10
    time_slots: tuple[str, ...] = (
        "12:00", "13:00", "14:00", "15:00", "16:00",
        "17:00", "18:00", "19:00", "20:00", "21:00", "22:00",
    )
    durations: tuple[str, ...] = ("1 HOUR", "2 HOURS")

    def image_path(self, filename: str) -> str:
        """Return resolved filesystem path for an image asset."""
        return str(IMAGES_DIR / filename)
