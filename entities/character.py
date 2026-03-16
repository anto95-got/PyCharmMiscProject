from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class Appearance:
    gender: str = "masculin"
    top: str = "hoodie"
    bottom: str = "cargo"
    hat: str = "none"
    shoes: str = "boots"
    skin_tone: str = "warm_beige"
    top_color: str = "bleu_nuit"
    bottom_color: str = "gris_ardoise"
    hat_color: str = "blanc_glace"
    shoes_color: str = "noir_charbon"
    hair_style: str = "short"
    hair_color: str = "dark_brown"
    eye_color: str = "blue"


@dataclass(frozen=True, slots=True)
class Controls:
    up: int
    down: int
    left: int
    right: int
    action: int


@dataclass(slots=True)
class Avatar:
    x: float
    y: float
    speed: float
    appearance: Appearance
    username: str
    controls: Controls
