from __future__ import annotations

import math

import pygame

from states.base_state import BaseState
from states.main_menu import MainMenuState


class IntroLoadingState(BaseState):
    def __init__(self, game: "Game") -> None:
        super().__init__(game)
        self.title_font = pygame.font.SysFont("arial", 62, bold=True)
        self.subtitle_font = pygame.font.SysFont("arial", 26)
        self.small_font = pygame.font.SysFont("arial", 20)

        self.elapsed = 0.0
        self.duration = 3.2
        self.progress = 0.0
        self.done = False

        self.background = self._load_background()

    def _load_background(self) -> pygame.Surface | None:
        sprites_root = self.game.project_root / "assets" / "sprites"
        candidates = [
            sprites_root / "fond_ajana_buer_ember.png",
            sprites_root / "intro_background.png",
            sprites_root / "intro_backgroud.png",
        ]
        for image_path in candidates:
            if not image_path.exists():
                continue
            try:
                return pygame.image.load(str(image_path)).convert()
            except pygame.error:
                continue
        return None

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and self.elapsed > 0.5:
            self.progress = 1.0
        if event.type == pygame.MOUSEBUTTONDOWN and self.elapsed > 0.5:
            self.progress = 1.0

    def update(self, dt: float) -> None:
        if self.done:
            return
        self.elapsed += dt
        self.progress = max(self.progress, min(1.0, self.elapsed / self.duration))
        if self.progress >= 1.0:
            self.done = True
            self.game.change_state(MainMenuState(self.game))

    def render(self, screen: pygame.Surface) -> None:
        width, height = screen.get_size()

        if self.background is not None:
            bg = pygame.transform.smoothscale(self.background, (width, height))
            screen.blit(bg, (0, 0))
            veil = pygame.Surface((width, height), pygame.SRCALPHA)
            veil.fill((8, 20, 42, 140))
            screen.blit(veil, (0, 0))
        else:
            for y in range(height):
                t = y / max(1, height)
                color = (int(9 + 14 * t), int(26 + 52 * t), int(46 + 98 * t))
                pygame.draw.line(screen, color, (0, y), (width, y))

        logo_rect = self.draw_brand_logo(
            screen,
            max_width=min(620, width - 180),
            max_height=180,
            center=(width // 2, height // 2 - 160),
        )
        title = self.title_font.render("AJANA Ember Duel", True, (244, 250, 255))
        subtitle = self.subtitle_font.render("Chargement du monde...", True, (216, 232, 248))

        alpha = int(255 * min(1.0, self.elapsed / 1.2))
        title.set_alpha(alpha)
        subtitle.set_alpha(alpha)

        title_y = height // 2 - 56
        if logo_rect is not None:
            title_y = logo_rect.bottom + 28
        screen.blit(title, title.get_rect(center=(width // 2, title_y)))
        screen.blit(subtitle, subtitle.get_rect(center=(width // 2, title_y + 46)))

        self._draw_loader(screen, width, height)
        self._draw_emblem_animation(screen, width, height)

        if self.elapsed > 1.0:
            tip = self.small_font.render("Appuie sur une touche pour passer", True, (228, 239, 251))
            screen.blit(tip, tip.get_rect(center=(width // 2, height - 62)))

    def _draw_loader(self, screen: pygame.Surface, width: int, height: int) -> None:
        bar_w = min(720, width - 160)
        bar_h = 18
        x = width // 2 - bar_w // 2
        y = height - 104

        pygame.draw.rect(screen, (12, 32, 59), pygame.Rect(x, y, bar_w, bar_h), border_radius=9)
        pygame.draw.rect(screen, (170, 210, 248), pygame.Rect(x, y, bar_w, bar_h), width=2, border_radius=9)

        fill = max(0, min(bar_w, int(bar_w * self.progress)))
        if fill > 0:
            pygame.draw.rect(screen, (95, 156, 222), pygame.Rect(x + 2, y + 2, fill - 4 if fill > 4 else fill, bar_h - 4), border_radius=7)

    def _draw_emblem_animation(self, screen: pygame.Surface, width: int, height: int) -> None:
        cx, cy = width // 2, height // 2 + 90
        base_radius = 28

        pulse = 1.0 + 0.14 * math.sin(self.elapsed * 4.2)
        orbit_r = int(38 * pulse)

        pygame.draw.circle(screen, (195, 227, 255), (cx, cy), int(base_radius * pulse), width=2)

        for i in range(3):
            angle = self.elapsed * 2.0 + i * 2.094
            px = int(cx + orbit_r * math.cos(angle))
            py = int(cy + orbit_r * math.sin(angle))
            pygame.draw.circle(screen, (116, 169, 226), (px, py), 6)
