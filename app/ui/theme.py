"""Juno Wine Garden design system constants (colors, spacing, radii)."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class JunoPalette:
    """RGBA color tokens matching the Juno Wine Garden brand identity."""

    cream_bg: tuple[float, float, float, float] = (0.976, 0.969, 0.949, 1.0)      # #f9f7f2
    surface_white: tuple[float, float, float, float] = (1.0, 1.0, 1.0, 1.0)       # #ffffff
    surface_muted: tuple[float, float, float, float] = (0.945, 0.937, 0.918, 1.0)
    brown: tuple[float, float, float, float] = (0.243, 0.169, 0.149, 1.0)         # #3e2b26
    green: tuple[float, float, float, float] = (0.290, 0.404, 0.255, 1.0)         # #4a6741
    gold: tuple[float, float, float, float] = (0.773, 0.627, 0.349, 1.0)          # #c5a059
    amber: tuple[float, float, float, float] = (0.878, 0.565, 0.133, 1.0)
    danger: tuple[float, float, float, float] = (0.780, 0.235, 0.235, 1.0)
    text_primary: tuple[float, float, float, float] = (0.149, 0.149, 0.149, 1.0)
    text_secondary: tuple[float, float, float, float] = (0.420, 0.420, 0.420, 1.0)
    disabled: tuple[float, float, float, float] = (0.680, 0.680, 0.680, 1.0)


THEME = JunoPalette()
