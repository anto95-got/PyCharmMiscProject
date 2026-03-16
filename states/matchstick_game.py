from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pygame

from entities.character import Controls
from entities.player import PlayerProfile
from services.match_session import MatchSession
from states.base_state import BaseState
from states.settings_menu import SettingsMenuState
from states.session_data import SessionSetup
from ui.button import Button


@dataclass(frozen=True, slots=True)
class _Participant:
    name: str
    controls: Controls | None
    ai_kind: str | None = None  # "ia", "bot" or None

    @property
    def is_human(self) -> bool:
        return self.ai_kind is None


class MatchstickGameState(BaseState):
    def __init__(
        self,
        game: "Game",
        setup: SessionSetup,
        player_1: PlayerProfile,
        player_2: PlayerProfile | None,
        mode: str,
        map_name: str,
        previous_state: BaseState | None = None,
    ) -> None:
        super().__init__(game)
        self.setup = setup
        self.player_1 = player_1
        self.player_2 = player_2
        self.mode = mode
        self.map_name = map_name
        self.previous_state = previous_state

        self.match_service = game.match_service
        self.rules = self.match_service.rules

        self.title_font = pygame.font.SysFont("arial", 52, bold=True)
        self.text_font = pygame.font.SysFont("arial", 28)
        self.small_font = pygame.font.SysFont("arial", 21)

        map_specific: list[Path] = []
        if self.map_name == "EMBER_CANYON":
            map_specific = [
                self.game.project_root / "assets" / "sprites" / "match" / "background_ember.png",
                self.game.project_root / "assets" / "sprites" / "match" / "ember_canyon_background.png",
            ]
        elif self.map_name == "OBSIDIAN_GATE":
            map_specific = [
                self.game.project_root / "assets" / "sprites" / "match" / "background_obsidian.png",
                self.game.project_root / "assets" / "sprites" / "match" / "obsidian_gate_background.png",
            ]

        self.match_background = self._load_image_candidates(
            [
                *map_specific,
                self.game.project_root / "assets" / "sprites" / "match" / "background.png",
                self.game.project_root / "assets" / "sprites" / "match" / "match_background.png",
            ],
            with_alpha=False,
        )
        self.match_sprite = self._load_image_candidates(
            [
                self.game.project_root / "assets" / "sprites" / "match" / "matchstick.png",
                self.game.project_root / "assets" / "sprites" / "match" / "allumette.png",
            ],
            with_alpha=True,
        )
        self.back_button = Button(pygame.Rect(0, 0, 160, 46), "Retour", self.small_font)
        self.settings_button = Button(pygame.Rect(0, 0, 170, 46), "Reglages", self.small_font)
        self.quit_button = Button(pygame.Rect(0, 0, 160, 46), "Quitter", self.small_font)

        self.participants = self._build_participants()
        self.session = MatchSession(
            player_names=(self.participants[0].name, self.participants[1].name),
            initial_matches=self.rules.initial_matches,
            max_take=self.rules.max_take,
        )
        self.selected_take = 1
        self.ai_wait = 0.0

        self._saved = False
        self.recent_history = self.match_service.get_recent_matches(limit=5)

    @staticmethod
    def _load_image_candidates(
        candidates: list[Path], with_alpha: bool = True
    ) -> pygame.Surface | None:
        for path in candidates:
            if not path.exists():
                continue
            try:
                image = pygame.image.load(str(path))
                return image.convert_alpha() if with_alpha else image.convert()
            except pygame.error:
                continue
        return None

    def _build_participants(self) -> list[_Participant]:
        if self.mode == "VS LOCAL" and self.player_2 is not None and self.setup.p2_controls is not None:
            return [
                _Participant(self.player_1.username, self.setup.p1_controls),
                _Participant(self.player_2.username, self.setup.p2_controls),
            ]

        if self.mode == "VS BOT":
            return [
                _Participant(self.player_1.username, self.setup.p1_controls),
                _Participant("BOT", None, ai_kind="bot"),
            ]

        return [
            _Participant(self.player_1.username, self.setup.p1_controls),
            _Participant("IA", None, ai_kind="ia"),
        ]

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.back_button.handle_event(event):
            self._go_back()
            return
        if self.settings_button.handle_event(event):
            self.game.change_state(
                SettingsMenuState(
                    game=self.game,
                    previous_state=self,
                    session_setup=self.setup,
                    apply_callback=self._apply_updated_setup,
                )
            )
            return
        if self.quit_button.handle_event(event):
            self.game.running = False
            return

        if event.type != pygame.KEYDOWN:
            return

        if event.key == pygame.K_ESCAPE:
            self._go_back()
            return

        if self.session.finished:
            if event.key == pygame.K_RETURN:
                self.game.change_state(
                    MatchstickGameState(
                        self.game,
                        self.setup,
                        self.player_1,
                        self.player_2,
                        self.mode,
                        self.map_name,
                        self.previous_state,
                    )
                )
            return

        current = self.participants[self.session.current_turn]
        if not current.is_human or current.controls is None:
            return

        max_take = self.session.max_allowed_take()
        if event.key in {current.controls.left, pygame.K_LEFT, pygame.K_q}:
            self.selected_take = max(1, self.selected_take - 1)
        elif event.key in {current.controls.right, pygame.K_RIGHT, pygame.K_d}:
            self.selected_take = min(max_take, self.selected_take + 1)
        elif event.key in {current.controls.action, pygame.K_RETURN, pygame.K_SPACE}:
            self._apply_take(self.selected_take)

    def update(self, dt: float) -> None:
        if self.session.finished:
            self._save_result_if_needed()
            return

        current = self.participants[self.session.current_turn]
        if current.is_human:
            return

        self.ai_wait += dt
        if self.ai_wait < 0.75:
            return

        self.ai_wait = 0.0
        if current.ai_kind == "bot":
            take = self.match_service.choose_bot_take(self.session.remaining)
        else:
            take = self.match_service.choose_ai_take(self.session.remaining, difficulty="moyen")
        self._apply_take(take)

    def _apply_take(self, take: int) -> None:
        if self.session.finished:
            return
        if not self.session.apply_take(take):
            return

        if not self.session.finished:
            self.selected_take = min(self.selected_take, self.session.max_allowed_take())

    def _save_result_if_needed(self) -> None:
        if self._saved or not self.session.finished:
            return
        winner_index = self.session.winner_index
        loser_index = self.session.loser_index
        if winner_index is None or loser_index is None:
            return

        winner_name = self.participants[winner_index].name
        loser_name = self.participants[loser_index].name
        self.match_service.record_match(
            mode=self.mode,
            map_name=self.map_name,
            player_one=self.participants[0].name,
            player_two=self.participants[1].name,
            winner=winner_name,
            loser=loser_name,
            turns=self.session.turns_played,
        )
        self.recent_history = self.match_service.get_recent_matches(limit=5)
        self._saved = True

    def _go_back(self) -> None:
        if self.previous_state is not None:
            self.game.change_state(self.previous_state)
            return
        from states.main_menu import MainMenuState

        self.game.change_state(MainMenuState(self.game))

    def _apply_updated_setup(self, setup: SessionSetup) -> None:
        self.setup = setup
        self.participants = self._build_participants()

    def render(self, screen: pygame.Surface) -> None:
        width, height = screen.get_size()
        self._layout_buttons(width)
        self._draw_background(screen, width, height)
        self._draw_header(screen, width)
        self._draw_matches(screen, width, height)
        self._draw_status(screen, width, height)
        self._draw_history(screen, width, height)
        self.back_button.draw(screen)
        self.settings_button.draw(screen)
        self.quit_button.draw(screen)

    def _layout_buttons(self, width: int) -> None:
        self.back_button.rect.topleft = (16, 16)
        self.settings_button.rect.topleft = (188, 16)
        self.quit_button.rect.topleft = (width - 176, 16)

    def _draw_background(self, screen: pygame.Surface, width: int, height: int) -> None:
        if self.match_background is not None:
            bg = pygame.transform.smoothscale(self.match_background, (width, height))
            screen.blit(bg, (0, 0))
            veil = pygame.Surface((width, height), pygame.SRCALPHA)
            veil.fill((9, 28, 50, 88))
            screen.blit(veil, (0, 0))
        else:
            if self.map_name == "OBSIDIAN_GATE":
                top = (9, 17, 28)
                bottom = (28, 36, 52)
            else:
                top = (12, 30, 54)
                bottom = (39, 78, 128)
            for y in range(height):
                t = y / max(1, height)
                color = (
                    int(top[0] + (bottom[0] - top[0]) * t),
                    int(top[1] + (bottom[1] - top[1]) * t),
                    int(top[2] + (bottom[2] - top[2]) * t),
                )
                pygame.draw.line(screen, color, (0, y), (width, y))

        glow = pygame.Surface((width, height), pygame.SRCALPHA)
        pygame.draw.ellipse(
            glow,
            (120, 174, 236, 36),
            pygame.Rect(width // 2 - 460, height // 2 - 250, 920, 500),
        )
        screen.blit(glow, (0, 0))

    def _draw_header(self, screen: pygame.Surface, width: int) -> None:
        title = self.title_font.render("Duel Des Allumettes", True, (240, 248, 255))
        subtitle = self.text_font.render(f"{self.mode}  |  {self.map_name}", True, (206, 228, 248))
        screen.blit(title, title.get_rect(center=(width // 2, 64)))
        screen.blit(subtitle, subtitle.get_rect(center=(width // 2, 108)))

    def _draw_matches(self, screen: pygame.Surface, width: int, height: int) -> None:
        max_per_row = 7
        spacing_x = 56
        spacing_y = 44
        start_x = width // 2 - (max_per_row - 1) * spacing_x // 2
        start_y = height // 2 - 140

        for i in range(self.session.remaining):
            row = i // max_per_row
            col = i % max_per_row
            x = start_x + col * spacing_x + (row % 2) * 18
            y = start_y + row * spacing_y
            self._draw_match(screen, x, y, tilt=(i % 3) - 1)

        count_text = self.text_font.render(
            f"Allumettes restantes: {self.session.remaining}",
            True,
            (236, 246, 255),
        )
        screen.blit(count_text, count_text.get_rect(center=(width // 2, height // 2 + 170)))

    def _draw_match(self, screen: pygame.Surface, x: int, y: int, tilt: int) -> None:
        if self.match_sprite is not None:
            target_h = 52
            target_w = max(8, int(self.match_sprite.get_width() * (target_h / max(1, self.match_sprite.get_height()))))
            sprite = pygame.transform.smoothscale(self.match_sprite, (target_w, target_h))
            if tilt != 0:
                sprite = pygame.transform.rotate(sprite, tilt * 12)
            rect = sprite.get_rect(center=(x, y))
            screen.blit(sprite, rect)
            return

        dx = tilt * 5
        start = (x - dx, y + 24)
        end = (x + dx, y - 24)
        pygame.draw.line(screen, (188, 144, 98), start, end, 5)
        pygame.draw.line(screen, (232, 86, 61), (end[0], end[1] - 2), (end[0], end[1] + 5), 5)

    def _draw_status(self, screen: pygame.Surface, width: int, height: int) -> None:
        if self.session.finished:
            winner_name = self.participants[self.session.winner_index].name if self.session.winner_index is not None else "-"
            victory = self.text_font.render(f"Victoire: {winner_name}", True, (180, 239, 186))
            restart = self.small_font.render("ENTREE: rejouer | ESC: menu", True, (229, 241, 253))
            screen.blit(victory, victory.get_rect(center=(width // 2, height - 132)))
            screen.blit(restart, restart.get_rect(center=(width // 2, height - 96)))
            return

        current = self.participants[self.session.current_turn]
        turn_text = self.text_font.render(f"Tour: {current.name}", True, (240, 247, 255))
        screen.blit(turn_text, turn_text.get_rect(center=(width // 2, height - 150)))

        if current.is_human:
            action_key = pygame.key.name(current.controls.action).upper() if current.controls else "ENTREE"
            tip = self.small_font.render(
                f"Choix: {self.selected_take}  |  Gauche/Droite pour changer  |  {action_key} pour valider",
                True,
                (214, 234, 252),
            )
        else:
            tip = self.small_font.render(
                f"{current.name} reflechit...",
                True,
                (214, 234, 252),
            )
        screen.blit(tip, tip.get_rect(center=(width // 2, height - 112)))

    def _draw_history(self, screen: pygame.Surface, width: int, height: int) -> None:
        x = width - 440
        y = 170
        title = self.small_font.render("Historique recent", True, (220, 236, 252))
        screen.blit(title, (x, y))
        if not self.recent_history:
            none_text = self.small_font.render("Aucune partie enregistree", True, (170, 198, 224))
            screen.blit(none_text, (x, y + 32))
            return

        for idx, item in enumerate(self.recent_history[:5]):
            line = f"{item.winner} vs {item.loser} | {item.mode} | {item.map_name}"
            text = self.small_font.render(line, True, (193, 218, 242))
            screen.blit(text, (x, y + 32 + idx * 26))
