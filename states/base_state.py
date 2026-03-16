from __future__ import annotations

import pygame


class BaseState:
    def __init__(self, game: "Game") -> None:
        self.game = game

    def on_enter(self) -> None:
        pass

    def on_exit(self) -> None:
        pass

    def handle_event(self, event: pygame.event.Event) -> None:
        pass

    def update(self, dt: float) -> None:
        pass

    def render(self, screen: pygame.Surface) -> None:
        pass

    def draw_brand_logo(
        self,
        screen: pygame.Surface,
        max_width: int,
        max_height: int,
        center: tuple[int, int],
    ) -> pygame.Rect | None:
        logo = self.game.get_logo_scaled(max_width, max_height)
        if logo is None:
            return None
        rect = logo.get_rect(center=center)
        screen.blit(logo, rect)
        return rect
