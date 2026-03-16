from __future__ import annotations

from dataclasses import dataclass

from entities.character import Controls


@dataclass(frozen=True, slots=True)
class SessionSetup:
    player_count: int
    p1_controls: Controls
    p2_controls: Controls | None
