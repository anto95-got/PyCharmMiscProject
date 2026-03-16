from __future__ import annotations

from pathlib import Path

import pygame

from core.state_manager import StateManager
from entities.character import Controls
from services.match_service import MatchService
from services.profile_service import ProfileService
from states.intro_loading import IntroLoadingState


class Game:
    def __init__(
        self,
        profile_service: ProfileService,
        match_service: MatchService,
        project_root: Path,
    ) -> None:
        pygame.init()
        pygame.display.set_caption("AJANA Ember Duel")
        self.screen = pygame.display.set_mode((0, 0), pygame.FULLSCREEN)
        self.clock = pygame.time.Clock()
        self.running = True
        self.project_root = project_root
        self.profile_service = profile_service
        self.match_service = match_service
        self.brightness = 50  # 0..100, 50 is neutral
        self.logo_surface = self._load_logo()
        self._logo_cache: dict[tuple[int, int], pygame.Surface] = {}
        if self.logo_surface is not None:
            try:
                pygame.display.set_icon(self.get_logo_scaled(64, 64) or self.logo_surface)
            except pygame.error:
                pass

        self.default_p1_controls = Controls(
            up=pygame.K_z,
            down=pygame.K_s,
            left=pygame.K_q,
            right=pygame.K_d,
            action=pygame.K_e,
        )
        self.default_p2_controls = Controls(
            up=pygame.K_UP,
            down=pygame.K_DOWN,
            left=pygame.K_LEFT,
            right=pygame.K_RIGHT,
            action=pygame.K_RCTRL,
        )

        initial_state = IntroLoadingState(self)
        self.state_manager = StateManager(initial_state)
        self.state_manager.state.on_enter()

    def change_state(self, next_state) -> None:
        self.state_manager.change_state(next_state)

    def run(self) -> None:
        while self.running:
            dt = self.clock.tick(60) / 1000.0
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    self.running = False
                    break
                self.state_manager.state.handle_event(event)

            self.state_manager.state.update(dt)
            self.state_manager.state.render(self.screen)
            self._apply_brightness_filter(self.screen)
            pygame.display.flip()

        pygame.quit()

    def _apply_brightness_filter(self, screen: pygame.Surface) -> None:
        value = max(0, min(100, int(self.brightness)))
        if value == 50:
            return

        if value < 50:
            alpha = int((50 - value) * 3.6)  # up to ~180
            overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            overlay.fill((0, 0, 0, alpha))
            screen.blit(overlay, (0, 0))
            return

        alpha = int((value - 50) * 3.2)  # up to ~160
        overlay = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
        overlay.fill((255, 255, 255, alpha))
        screen.blit(overlay, (0, 0))

    def _load_logo(self) -> pygame.Surface | None:
        candidates = [
            self.project_root / "assets" / "branding" / "logo.png",
            self.project_root / "assets" / "sprites" / "logo.png",
            self.project_root / "assets" / "logo.png",
        ]
        for path in candidates:
            if not path.exists():
                continue
            try:
                return pygame.image.load(str(path)).convert_alpha()
            except pygame.error:
                continue
        return None

    def get_logo_scaled(self, max_width: int, max_height: int) -> pygame.Surface | None:
        if self.logo_surface is None:
            return None
        key = (max_width, max_height)
        if key in self._logo_cache:
            return self._logo_cache[key]

        width, height = self.logo_surface.get_size()
        ratio = min(max_width / max(1, width), max_height / max(1, height))
        ratio = max(0.05, ratio)
        scaled_size = (max(1, int(width * ratio)), max(1, int(height * ratio)))
        scaled = pygame.transform.smoothscale(self.logo_surface, scaled_size)
        self._logo_cache[key] = scaled
        return scaled
