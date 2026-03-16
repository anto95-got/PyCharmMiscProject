from __future__ import annotations

from dataclasses import dataclass
from typing import Callable

import pygame

from entities.character import Controls
from states.base_state import BaseState
from states.session_data import SessionSetup
from ui.button import Button
from ui.dropdown import OptionSelector


@dataclass(frozen=True, slots=True)
class _EditableControls:
    up: int
    down: int
    left: int
    right: int
    action: int


class SettingsMenuState(BaseState):
    def __init__(
        self,
        game: "Game",
        previous_state: BaseState | None = None,
        session_setup: SessionSetup | None = None,
        apply_callback: Callable[[SessionSetup], None] | None = None,
    ) -> None:
        super().__init__(game)
        self.previous_state = previous_state
        self.session_setup = session_setup
        self.apply_callback = apply_callback

        self.title_font = pygame.font.SysFont("arial", 52, bold=True)
        self.text_font = pygame.font.SysFont("arial", 30)
        self.small_font = pygame.font.SysFont("arial", 22)

        brightness_options = [str(v) for v in range(10, 101, 10)]
        self.brightness_selector = OptionSelector(
            pygame.Rect(0, 0, 340, 44),
            "Luminosite",
            brightness_options,
            self.small_font,
            value_labels={str(v): f"{v}%" for v in range(10, 101, 10)},
        )
        rounded_brightness = str(max(10, min(100, int(round(game.brightness / 10.0) * 10))))
        self.brightness_selector.set_value(rounded_brightness)

        self.apply_button = Button(pygame.Rect(0, 0, 230, 56), "Appliquer", self.small_font)
        self.back_button = Button(pygame.Rect(0, 0, 230, 56), "Retour", self.small_font)
        self.quit_button = Button(pygame.Rect(0, 0, 230, 56), "Quitter", self.small_font)

        self.controls_p1 = self._from_controls(self.game.default_p1_controls)
        self.controls_p2 = self._from_controls(self.game.default_p2_controls)
        if self.session_setup is not None:
            self.controls_p1 = self._from_controls(self.session_setup.p1_controls)
            if self.session_setup.p2_controls is not None:
                self.controls_p2 = self._from_controls(self.session_setup.p2_controls)

        self._capturing: tuple[int, str] | None = None
        self._rects: dict[tuple[int, str], pygame.Rect] = {}
        self.info_message = ""

    @staticmethod
    def _from_controls(controls: Controls) -> _EditableControls:
        return _EditableControls(
            up=controls.up,
            down=controls.down,
            left=controls.left,
            right=controls.right,
            action=controls.action,
        )

    @staticmethod
    def _to_controls(data: _EditableControls) -> Controls:
        return Controls(
            up=data.up,
            down=data.down,
            left=data.left,
            right=data.right,
            action=data.action,
        )

    def _layout(self, screen: pygame.Surface) -> None:
        w, h = screen.get_size()
        self.brightness_selector.rect.topleft = (w // 2 - 170, 140)
        self.brightness_selector.left_rect.topleft = (
            self.brightness_selector.rect.x,
            self.brightness_selector.rect.y,
        )
        self.brightness_selector.right_rect.topleft = (
            self.brightness_selector.rect.right - self.brightness_selector.right_rect.width,
            self.brightness_selector.rect.y,
        )

        self.apply_button.rect.topleft = (w // 2 - 360, h - 90)
        self.back_button.rect.topleft = (w // 2 - 115, h - 90)
        self.quit_button.rect.topleft = (w // 2 + 130, h - 90)

        self._rects = {}
        for idx, action in enumerate(["up", "down", "left", "right", "action"]):
            y = 250 + idx * 68
            self._rects[(1, action)] = pygame.Rect(w // 2 - 510, y, 360, 50)
            self._rects[(2, action)] = pygame.Rect(w // 2 + 150, y, 360, 50)

    def handle_event(self, event: pygame.event.Event) -> None:
        if event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
            self._go_back()
            return

        self.brightness_selector.handle_event(event)

        if self.apply_button.handle_event(event):
            self._apply_settings()
            self._go_back()
            return
        if self.back_button.handle_event(event):
            self._go_back()
            return
        if self.quit_button.handle_event(event):
            self.game.running = False
            return

        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            for key, rect in self._rects.items():
                if rect.collidepoint(event.pos):
                    self._capturing = key
                    self.info_message = "Appuie sur une touche pour remapper."
                    return

        if event.type == pygame.KEYDOWN and self._capturing is not None:
            player_index, action = self._capturing
            source = self.controls_p1 if player_index == 1 else self.controls_p2
            updated = _EditableControls(
                up=event.key if action == "up" else source.up,
                down=event.key if action == "down" else source.down,
                left=event.key if action == "left" else source.left,
                right=event.key if action == "right" else source.right,
                action=event.key if action == "action" else source.action,
            )
            if player_index == 1:
                self.controls_p1 = updated
            else:
                self.controls_p2 = updated
            self._capturing = None
            self.info_message = "Touche mise a jour."

    def _apply_settings(self) -> None:
        self.game.brightness = int(self.brightness_selector.value)

        p1_controls = self._to_controls(self.controls_p1)
        p2_controls = self._to_controls(self.controls_p2)
        self.game.default_p1_controls = p1_controls
        self.game.default_p2_controls = p2_controls

        if self.session_setup is None or self.apply_callback is None:
            return

        p2_for_setup = (
            p2_controls
            if self.session_setup.p2_controls is not None or self.session_setup.player_count == 2
            else None
        )
        updated_setup = SessionSetup(
            player_count=self.session_setup.player_count,
            p1_controls=p1_controls,
            p2_controls=p2_for_setup,
        )
        self.apply_callback(updated_setup)

    def _go_back(self) -> None:
        if self.previous_state is not None:
            self.game.change_state(self.previous_state)
            return
        from states.main_menu import MainMenuState

        self.game.change_state(MainMenuState(self.game))

    def render(self, screen: pygame.Surface) -> None:
        self._layout(screen)
        w, h = screen.get_size()

        for y in range(h):
            t = y / max(1, h)
            color = (int(8 + 11 * t), int(23 + 49 * t), int(42 + 91 * t))
            pygame.draw.line(screen, color, (0, y), (w, y))

        self.draw_brand_logo(
            screen,
            max_width=min(240, w // 4),
            max_height=74,
            center=(150, 58),
        )
        title = self.title_font.render("Reglages", True, (242, 249, 255))
        screen.blit(title, title.get_rect(center=(w // 2, 70)))

        self.brightness_selector.draw(screen)
        self._draw_controls_block(screen, 1, "Joueur 1", self.controls_p1)
        self._draw_controls_block(screen, 2, "Joueur 2", self.controls_p2)

        self.apply_button.draw(screen)
        self.back_button.draw(screen)
        self.quit_button.draw(screen)

        if self._capturing is not None or self.info_message:
            info = self.small_font.render(self.info_message or " ", True, (226, 240, 255))
            screen.blit(info, info.get_rect(center=(w // 2, h - 128)))

    def _draw_controls_block(
        self,
        screen: pygame.Surface,
        player_index: int,
        title: str,
        controls: _EditableControls,
    ) -> None:
        title_rect = self._rects[(player_index, "up")]
        label = self.text_font.render(title, True, (234, 245, 255))
        screen.blit(label, (title_rect.x, title_rect.y - 40))

        for action in ["up", "down", "left", "right", "action"]:
            rect = self._rects[(player_index, action)]
            selected = self._capturing == (player_index, action)
            fill = (58, 103, 161) if selected else (13, 33, 58)
            pygame.draw.rect(screen, fill, rect, border_radius=9)
            pygame.draw.rect(screen, (190, 219, 247), rect, width=2, border_radius=9)

            key_value = getattr(controls, action)
            key_name = pygame.key.name(key_value).upper()
            text = self.small_font.render(f"{action.upper()} : {key_name}", True, (244, 251, 255))
            screen.blit(text, (rect.x + 14, rect.y + 12))
