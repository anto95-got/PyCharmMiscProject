from __future__ import annotations

from dataclasses import dataclass

import pygame

from entities.character import Controls
from states.base_state import BaseState
from states.profile_creation import ProfileCreationState
from states.settings_menu import SettingsMenuState
from states.session_data import SessionSetup
from ui.button import Button


@dataclass(frozen=True, slots=True)
class PlayerControlSetup:
    up: int
    down: int
    left: int
    right: int
    action: int


class MainMenuState(BaseState):
    def __init__(self, game: "Game") -> None:
        super().__init__(game)
        self.title_font = pygame.font.SysFont("arial", 64, bold=True)
        self.text_font = pygame.font.SysFont("arial", 32)
        self.small_font = pygame.font.SysFont("arial", 24)

        self.player_count = 1
        self.background = self._load_background()

        self.start_button = Button(pygame.Rect(0, 0, 360, 62), "Continuer", self.text_font)
        self.one_player_btn = Button(pygame.Rect(0, 0, 170, 54), "Solo", self.text_font)
        self.two_player_btn = Button(pygame.Rect(0, 0, 170, 54), "Duo", self.text_font)
        self.settings_button = Button(pygame.Rect(0, 0, 220, 54), "Reglages", self.small_font)
        self.quit_button = Button(pygame.Rect(0, 0, 220, 54), "Quitter", self.small_font)

        self.p1 = self._from_controls(self.game.default_p1_controls)
        self.p2 = self._from_controls(self.game.default_p2_controls)
        self._capturing: tuple[int, str] | None = None
        self._control_rects: dict[tuple[int, str], pygame.Rect] = {}
        self.p1_ready = False
        self.p2_ready = False
        self.info_message = ""
        self.info_timer = 0.0

    def on_enter(self) -> None:
        self.p1 = self._from_controls(self.game.default_p1_controls)
        self.p2 = self._from_controls(self.game.default_p2_controls)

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

    def _layout(self, screen: pygame.Surface) -> None:
        w, h = screen.get_size()
        center_x = w // 2
        header_offset = 40 if self.game.logo_surface is not None else 0

        self.one_player_btn.rect.topleft = (center_x - 190, 130 + header_offset)
        self.two_player_btn.rect.topleft = (center_x + 20, 130 + header_offset)
        self.start_button.rect.topleft = (center_x - 180, h - 92)
        self.settings_button.rect.topleft = (center_x - 420, h - 88)
        self.quit_button.rect.topleft = (center_x + 200, h - 88)

        rows = ["up", "down", "left", "right", "action"]
        self._control_rects = {}
        left_x = max(80, center_x - 470)
        right_x = min(w - 330, center_x + 220)
        for index, action in enumerate(rows):
            y = 265 + header_offset + index * 64
            self._control_rects[(1, action)] = pygame.Rect(left_x, y, 250, 46)
            self._control_rects[(2, action)] = pygame.Rect(right_x, y, 250, 46)

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.one_player_btn.handle_event(event):
            self.player_count = 1
            self._reset_duo_ready()
        if self.two_player_btn.handle_event(event):
            self.player_count = 2
            self._reset_duo_ready()

        if self.start_button.handle_event(event):
            if self.player_count == 2 and not (self.p1_ready and self.p2_ready):
                self._show_info("Mode duo: les deux joueurs doivent confirmer avec ACTION.")
                return
            setup = SessionSetup(
                player_count=self.player_count,
                p1_controls=self._to_controls(self.p1),
                p2_controls=self._to_controls(self.p2) if self.player_count == 2 else None,
            )
            self.game.change_state(ProfileCreationState(self.game, setup))
            return

        if self.settings_button.handle_event(event):
            setup = SessionSetup(
                player_count=self.player_count,
                p1_controls=self._to_controls(self.p1),
                p2_controls=self._to_controls(self.p2),
            )
            self.game.change_state(
                SettingsMenuState(
                    self.game,
                    previous_state=self,
                    session_setup=setup,
                    apply_callback=self._apply_updated_setup,
                )
            )
            return

        if self.quit_button.handle_event(event):
            self.game.running = False
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for key, rect in self._control_rects.items():
                if rect.collidepoint(event.pos):
                    self._capturing = key
                    break

        if event.type == pygame.KEYDOWN and self._capturing is not None:
            player_index, action = self._capturing
            setup = self.p1 if player_index == 1 else self.p2
            updated = PlayerControlSetup(
                up=event.key if action == "up" else setup.up,
                down=event.key if action == "down" else setup.down,
                left=event.key if action == "left" else setup.left,
                right=event.key if action == "right" else setup.right,
                action=event.key if action == "action" else setup.action,
            )
            if player_index == 1:
                self.p1 = updated
            else:
                self.p2 = updated
            self.game.default_p1_controls = self._to_controls(self.p1)
            self.game.default_p2_controls = self._to_controls(self.p2)
            self._capturing = None
            self._reset_duo_ready()
            return

        if event.type == pygame.KEYDOWN and self.player_count == 2 and self._capturing is None:
            if event.key == self.p1.action:
                self.p1_ready = True
            if event.key == self.p2.action:
                self.p2_ready = True

    def update(self, dt: float) -> None:
        if self.info_timer > 0.0:
            self.info_timer = max(0.0, self.info_timer - dt)
            if self.info_timer == 0.0:
                self.info_message = ""

    def _reset_duo_ready(self) -> None:
        self.p1_ready = False
        self.p2_ready = False

    def _show_info(self, message: str) -> None:
        self.info_message = message
        self.info_timer = 2.5

    @staticmethod
    def _to_controls(setup: PlayerControlSetup) -> Controls:
        return Controls(
            up=setup.up,
            down=setup.down,
            left=setup.left,
            right=setup.right,
            action=setup.action,
        )

    @staticmethod
    def _from_controls(controls: Controls) -> PlayerControlSetup:
        return PlayerControlSetup(
            up=controls.up,
            down=controls.down,
            left=controls.left,
            right=controls.right,
            action=controls.action,
        )

    def _apply_updated_setup(self, setup: SessionSetup) -> None:
        self.p1 = self._from_controls(setup.p1_controls)
        if setup.p2_controls is not None:
            self.p2 = self._from_controls(setup.p2_controls)
        self.game.default_p1_controls = setup.p1_controls
        if setup.p2_controls is not None:
            self.game.default_p2_controls = setup.p2_controls
        self._reset_duo_ready()

    def render(self, screen: pygame.Surface) -> None:
        self._layout(screen)
        w, h = screen.get_size()

        if self.background is not None:
            bg = pygame.transform.smoothscale(self.background, screen.get_size())
            screen.blit(bg, (0, 0))
            veil = pygame.Surface(screen.get_size(), pygame.SRCALPHA)
            veil.fill((8, 20, 42, 120))
            screen.blit(veil, (0, 0))
        else:
            for y in range(screen.get_height()):
                t = y / max(1, screen.get_height())
                r = int(8 + 16 * t)
                g = int(28 + 68 * t)
                b = int(52 + 126 * t)
                pygame.draw.line(screen, (r, g, b), (0, y), (screen.get_width(), y))

        logo_rect = self.draw_brand_logo(
            screen,
            max_width=min(500, w - 120),
            max_height=88,
            center=(w // 2, 56),
        )
        if logo_rect is None:
            title = self.title_font.render("AJANA Ember Duel", True, (242, 248, 255))
            screen.blit(title, title.get_rect(center=(w // 2, 62)))
        else:
            subtitle = self.text_font.render("Menu principal", True, (227, 240, 255))
            screen.blit(subtitle, subtitle.get_rect(center=(w // 2, logo_rect.bottom + 26)))

        self.one_player_btn.bg_color = (76, 125, 188) if self.player_count == 1 else (26, 58, 107)
        self.two_player_btn.bg_color = (76, 125, 188) if self.player_count == 2 else (26, 58, 107)

        self.one_player_btn.draw(screen)
        self.two_player_btn.draw(screen)

        self._draw_controls(screen, 1, "Joueur 1", self.p1)
        if self.player_count == 2:
            self._draw_controls(screen, 2, "Joueur 2", self.p2)
            key_1 = pygame.key.name(self.p1.action).upper()
            key_2 = pygame.key.name(self.p2.action).upper()
            status_1 = "PRET" if self.p1_ready else "EN ATTENTE"
            status_2 = "PRET" if self.p2_ready else "EN ATTENTE"
            ready_1 = self.small_font.render(f"J1 [{key_1}] : {status_1}", True, (227, 240, 255))
            ready_2 = self.small_font.render(f"J2 [{key_2}] : {status_2}", True, (227, 240, 255))
            screen.blit(ready_1, (self._control_rects[(1, "action")].x, self._control_rects[(1, "action")].bottom + 14))
            screen.blit(ready_2, (self._control_rects[(2, "action")].x, self._control_rects[(2, "action")].bottom + 14))
        else:
            note = self.small_font.render("Mode solo: joueur 2 desactive", True, (217, 231, 247))
            note_y = self._control_rects[(2, "up")].y + 20
            screen.blit(note, (self._control_rects[(2, "up")].x, note_y))

        if self.player_count == 2 and not (self.p1_ready and self.p2_ready):
            self.start_button.bg_color = (45, 65, 92)
        else:
            self.start_button.bg_color = (26, 58, 107)
        self.start_button.draw(screen)
        self.settings_button.draw(screen)
        self.quit_button.draw(screen)

        if self._capturing:
            overlay = self.small_font.render("Appuie sur une touche...", True, (231, 244, 255))
            screen.blit(overlay, (w // 2 - 120, self.start_button.rect.y - 40))

        if self.info_message:
            info = self.small_font.render(self.info_message, True, (247, 202, 202))
            screen.blit(info, info.get_rect(center=(w // 2, h - 34)))

    def _draw_controls(
        self,
        screen: pygame.Surface,
        player_index: int,
        title: str,
        setup: PlayerControlSetup,
    ) -> None:
        title_surface = self.text_font.render(title, True, (232, 242, 255))
        x = self._control_rects[(player_index, "up")].x
        screen.blit(title_surface, (x, self._control_rects[(player_index, "up")].y - 50))

        for action in ["up", "down", "left", "right", "action"]:
            rect = self._control_rects[(player_index, action)]
            selected = self._capturing == (player_index, action)
            fill = (58, 103, 161) if selected else (14, 35, 66)
            pygame.draw.rect(screen, fill, rect, border_radius=8)
            pygame.draw.rect(screen, (184, 217, 252), rect, width=2, border_radius=8)
            key_value = getattr(setup, action)
            key_name = pygame.key.name(key_value)
            text = self.small_font.render(f"{action.upper()} : {key_name}", True, (245, 251, 255))
            screen.blit(text, (rect.x + 14, rect.y + 10))
