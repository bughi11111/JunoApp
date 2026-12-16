"""Entry point for the Juno Wine Garden Kivy mobile application."""

from __future__ import annotations

import os
from pathlib import Path


def _configure_kivy_environment() -> None:
    """Ensure KIVY_HOME points to a writable directory and set mobile window size."""
    project_kivy_home = Path(__file__).resolve().parent / ".kivy"
    project_kivy_home.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("KIVY_HOME", str(project_kivy_home))

    from kivy.config import Config

    Config.set("graphics", "width", "360")
    Config.set("graphics", "height", "740")
    Config.set("graphics", "resizable", "0")


def main() -> None:
    """Configure environment and run JunoApp."""
    _configure_kivy_environment()
    from app.app import JunoApp

    JunoApp().run()


if __name__ == "__main__":
    main()
