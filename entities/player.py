from __future__ import annotations

from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class PlayerCustomization:
    top_style: str
    bottom_style: str
    hat_style: str
    shoes_style: str
    skin_tone: str
    gender: str = "masculin"
    top_color: str = "bleu_nuit"
    bottom_color: str = "gris_ardoise"
    hat_color: str = "blanc_glace"
    shoes_color: str = "noir_charbon"
    hair_style: str = "short"
    hair_color: str = "dark_brown"
    eye_color: str = "blue"


@dataclass(frozen=True, slots=True)
class PlayerProfile:
    player_id: int
    username: str
    customization: PlayerCustomization
    created_at: datetime
    updated_at: datetime
