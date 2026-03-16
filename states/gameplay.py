from __future__ import annotations

import math
from dataclasses import dataclass
from pathlib import Path

import pygame

from entities.character import Appearance, Avatar
from entities.player import PlayerProfile
from states.base_state import BaseState
from states.settings_menu import SettingsMenuState
from states.session_data import SessionSetup
from ui.button import Button


@dataclass(frozen=True, slots=True)
class HubPortal:
    label: str
    x: float
    z: float
    color: tuple[int, int, int]


class GameplayState(BaseState):
    def __init__(
        self,
        game: "Game",
        setup: SessionSetup,
        player_1: PlayerProfile,
        player_2: PlayerProfile | None,
    ) -> None:
        super().__init__(game)
        self.setup = setup
        self.player_1_profile = player_1
        self.player_2_profile = player_2

        self.phase = "choose_mode" if setup.player_count == 1 else "choose_map"
        self.selected_mode: str | None = None
        self.selected_map: str | None = None

        self.font = pygame.font.SysFont("arial", 26)
        self.small_font = pygame.font.SysFont("arial", 20)

        self.hub_background = self._load_image_candidates(
            [
                self.game.project_root / "assets" / "sprites" / "hub_background.png",
                self.game.project_root / "assets" / "sprites" / "hub_backgroud.png",
                self.game.project_root / "assets" / "sprites" / "fond_ajana_buer_ember.png",
            ],
            with_alpha=False,
        )
        self.portal_sprites: dict[str, pygame.Surface] = {}
        self._load_portal_sprites()

        self.world_width = 1500.0
        self.world_depth = 1700.0
        self.max_depth = 1500.0

        self._camera_x = self.world_width * 0.5
        self._camera_z = 0.0

        self.avatars: list[Avatar] = [
            Avatar(
                x=650.0,
                y=260.0,
                speed=260.0,
                appearance=self._to_appearance(player_1),
                username=player_1.username,
                controls=setup.p1_controls,
            )
        ]

        if setup.player_count == 2 and player_2 is not None and setup.p2_controls is not None:
            self.avatars.append(
                Avatar(
                    x=820.0,
                    y=260.0,
                    speed=260.0,
                    appearance=self._to_appearance(player_2),
                    username=player_2.username,
                    controls=setup.p2_controls,
                )
            )

        self.mode_portals = [
            HubPortal("VS IA", 360.0, 760.0, (77, 115, 169)),
            HubPortal("VS BOT", 750.0, 760.0, (91, 132, 182)),
            HubPortal("VS LOCAL", 1140.0, 760.0, (112, 151, 195)),
        ]
        self.map_portals = [
            HubPortal("EMBER_CANYON", 560.0, 1240.0, (63, 128, 112)),
            HubPortal("OBSIDIAN_GATE", 940.0, 1240.0, (57, 104, 132)),
        ]

        self.feedback = "Deplace-toi dans le hub puis appuie ACTION devant un portail"
        self._action_cooldown = 0.0
        self.back_button = Button(pygame.Rect(0, 0, 160, 46), "Retour", self.small_font)
        self.settings_button = Button(pygame.Rect(0, 0, 170, 46), "Reglages", self.small_font)
        self.quit_button = Button(pygame.Rect(0, 0, 160, 46), "Quitter", self.small_font)

        self._walk_phase: dict[int, float] = {}
        self._move_strength: dict[int, float] = {}
        self._facing_back: dict[int, bool] = {}
        for avatar in self.avatars:
            self._facing_back[id(avatar)] = True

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

    def _load_portal_sprites(self) -> None:
        portal_candidates: dict[str, list[Path]] = {
            "VS IA": [
                self.game.project_root / "assets" / "sprites" / "portals" / "mode_portal_ia.png",
            ],
            "VS BOT": [
                self.game.project_root / "assets" / "sprites" / "portals" / "mode_portal_bot.png",
            ],
            "VS LOCAL": [
                self.game.project_root / "assets" / "sprites" / "portals" / "mode_portal_local.png",
            ],
            "EMBER_CANYON": [
                self.game.project_root / "assets" / "sprites" / "portals" / "map_portal_ember.png",
            ],
            "OBSIDIAN_GATE": [
                self.game.project_root / "assets" / "sprites" / "portals" / "map_portal_obsidian.png",
            ],
        }

        for label, candidates in portal_candidates.items():
            sprite = self._load_image_candidates(candidates, with_alpha=True)
            if sprite is not None:
                self.portal_sprites[label] = sprite

    @staticmethod
    def _to_appearance(profile: PlayerProfile) -> Appearance:
        c = profile.customization
        return Appearance(
            gender=c.gender,
            top=c.top_style,
            bottom=c.bottom_style,
            hat=c.hat_style,
            shoes=c.shoes_style,
            skin_tone=c.skin_tone,
            top_color=c.top_color,
            bottom_color=c.bottom_color,
            hat_color=c.hat_color,
            shoes_color=c.shoes_color,
            hair_style=c.hair_style,
            hair_color=c.hair_color,
            eye_color=c.eye_color,
        )

    def handle_event(self, event: pygame.event.Event) -> None:
        if self.back_button.handle_event(event):
            self._go_back_button()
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

        if event.type == pygame.KEYDOWN:
            if event.key == pygame.K_ESCAPE:
                from states.main_menu import MainMenuState

                self.game.change_state(MainMenuState(self.game))
            elif event.key == pygame.K_BACKSPACE:
                self._step_back()

    def update(self, dt: float) -> None:
        self._action_cooldown = max(0.0, self._action_cooldown - dt)
        keys = pygame.key.get_pressed()

        for avatar in self.avatars:
            previous_x = avatar.x
            previous_z = avatar.y

            move_x = float(keys[avatar.controls.right]) - float(keys[avatar.controls.left])
            # Inverse up/down to match perspective expectation:
            # UP goes deeper into scene, DOWN comes back to camera.
            move_z = float(keys[avatar.controls.up]) - float(keys[avatar.controls.down])

            magnitude = math.hypot(move_x, move_z)
            if magnitude > 0:
                move_x /= magnitude
                move_z /= magnitude
                avatar.x += move_x * avatar.speed * dt
                avatar.y += move_z * avatar.speed * dt

            avatar.x = max(90.0, min(self.world_width - 90.0, avatar.x))
            avatar.y = max(120.0, min(self.world_depth - 120.0, avatar.y))

            moved = math.hypot(avatar.x - previous_x, avatar.y - previous_z)
            key = id(avatar)

            if moved > 0.02:
                self._walk_phase[key] = self._walk_phase.get(key, 0.0) + moved * 0.11
                speed_denominator = max(0.001, avatar.speed * dt)
                ratio = moved / speed_denominator
                self._move_strength[key] = max(0.15, min(1.0, ratio))
            else:
                self._move_strength[key] = max(0.0, self._move_strength.get(key, 0.0) - dt * 3.4)

            if move_z > 0.05:
                self._facing_back[key] = True
            elif move_z < -0.05:
                self._facing_back[key] = False

            if keys[avatar.controls.action] and self._action_cooldown <= 0.0:
                self._interact_with_portal(avatar)
                self._action_cooldown = 0.2

        self._update_camera()

    def _update_camera(self) -> None:
        mean_x = sum(a.x for a in self.avatars) / len(self.avatars)
        nearest = min(a.y for a in self.avatars)

        self._camera_x = max(260.0, min(self.world_width - 260.0, mean_x))
        self._camera_z = max(0.0, min(self.world_depth - self.max_depth, nearest - 200.0))

    def _interact_with_portal(self, avatar: Avatar) -> None:
        if self.phase == "choose_mode":
            for portal in self.mode_portals:
                if self._is_close_to_portal(avatar, portal):
                    self.selected_mode = portal.label
                    self.phase = "choose_map"
                    self.feedback = f"Mode {portal.label} choisi. Maintenant choisis une map."
                    return

        if self.phase == "choose_map":
            for portal in self.map_portals:
                if self._is_close_to_portal(avatar, portal):
                    self.selected_map = portal.label
                    mode = self.selected_mode or ("VS LOCAL" if self.setup.player_count == 2 else "VS IA")
                    self.feedback = f"Pret: {mode} sur {portal.label}"
                    self._start_match(mode, portal.label)
                    return

    def _start_match(self, mode: str, map_name: str) -> None:
        from states.matchstick_game import MatchstickGameState

        self.game.change_state(
            MatchstickGameState(
                game=self.game,
                setup=self.setup,
                player_1=self.player_1_profile,
                player_2=self.player_2_profile,
                mode=mode,
                map_name=map_name,
                previous_state=self,
            )
        )

    def _step_back(self) -> None:
        if self.phase == "choose_map" and self.selected_map is not None:
            self.selected_map = None
            self.feedback = "Choix de map annule. Tu peux en choisir une autre."
            return

        if self.phase == "choose_map" and self.setup.player_count == 1 and self.selected_mode is not None:
            self.phase = "choose_mode"
            self.selected_mode = None
            self.selected_map = None
            self.feedback = "Retour au choix du mode."

    def _go_back_button(self) -> None:
        previous = (self.phase, self.selected_mode, self.selected_map)
        self._step_back()
        if previous == (self.phase, self.selected_mode, self.selected_map):
            from states.main_menu import MainMenuState

            self.game.change_state(MainMenuState(self.game))

    def _apply_updated_setup(self, setup: SessionSetup) -> None:
        self.setup = setup
        if self.avatars:
            self.avatars[0].controls = setup.p1_controls
        if len(self.avatars) > 1 and setup.p2_controls is not None:
            self.avatars[1].controls = setup.p2_controls

    @staticmethod
    def _portal_edge_distance(avatar: Avatar, portal: HubPortal) -> float:
        half_w = 95.0
        half_d = 85.0
        dx = max(0.0, abs(avatar.x - portal.x) - half_w)
        dz = max(0.0, abs(avatar.y - portal.z) - half_d)
        return math.hypot(dx, dz)

    def _is_close_to_portal(self, avatar: Avatar, portal: HubPortal) -> bool:
        return self._portal_edge_distance(avatar, portal) <= 55.0

    def render(self, screen: pygame.Surface) -> None:
        self._layout_buttons(screen)
        self._draw_background_3d(screen)

        if self.phase == "choose_mode":
            for portal in self.mode_portals:
                self._draw_portal_3d(screen, portal)

        if self.phase == "choose_map":
            for portal in self.map_portals:
                self._draw_portal_3d(screen, portal)

        for avatar in sorted(self.avatars, key=lambda a: a.y, reverse=True):
            self._draw_avatar_3d(screen, avatar)

        self._draw_interaction_hint(screen)
        self._draw_hud(screen)
        self.back_button.draw(screen)
        self.settings_button.draw(screen)
        self.quit_button.draw(screen)

    def _layout_buttons(self, screen: pygame.Surface) -> None:
        width, _ = screen.get_size()
        self.back_button.rect.topleft = (16, 16)
        self.settings_button.rect.topleft = (188, 16)
        self.quit_button.rect.topleft = (width - 176, 16)

    def _draw_background_3d(self, screen: pygame.Surface) -> None:
        width, height = screen.get_size()
        horizon = int(height * 0.2)
        ground_bottom = int(height * 0.94)

        if self.hub_background is not None:
            bg = pygame.transform.smoothscale(self.hub_background, (width, height))
            screen.blit(bg, (0, 0))
            veil = pygame.Surface((width, height), pygame.SRCALPHA)
            veil.fill((8, 24, 48, 88))
            screen.blit(veil, (0, 0))
        else:
            for y in range(horizon):
                t = y / max(1, horizon)
                color = (
                    int(12 + (30 - 12) * t),
                    int(32 + (72 - 32) * t),
                    int(61 + (122 - 61) * t),
                )
                pygame.draw.line(screen, color, (0, y), (width, y))

        if self.hub_background is not None:
            ground_overlay = pygame.Surface((width, ground_bottom - horizon), pygame.SRCALPHA)
            ground_overlay.fill((16, 38, 66, 128))
            screen.blit(ground_overlay, (0, horizon))
        else:
            pygame.draw.rect(screen, (16, 38, 66), pygame.Rect(0, horizon, width, ground_bottom - horizon))

    def _project_point(
        self,
        screen: pygame.Surface,
        world_x: float,
        world_z: float,
    ) -> tuple[int, int, float, float] | None:
        width, height = screen.get_size()
        horizon = int(height * 0.2)
        ground = int(height * 0.94)

        rel_z = world_z - self._camera_z
        if rel_z <= 1.0 or rel_z > self.max_depth + 240.0:
            return None

        depth_ratio = min(1.0, max(0.0, rel_z / self.max_depth))
        scale = max(0.25, 2.7 * (1.0 - depth_ratio) + 0.25)
        rel_x = world_x - self._camera_x

        screen_x = int(width * 0.5 + rel_x * scale * 0.9)
        screen_y = int(ground - depth_ratio * (ground - horizon))
        return screen_x, screen_y, scale, depth_ratio

    def _draw_portal_3d(self, screen: pygame.Surface, portal: HubPortal) -> None:
        projected = self._project_point(screen, portal.x, portal.z)
        if projected is None:
            return

        x, y, scale, _ = projected
        height = max(46, int(230 * scale))
        sprite = self.portal_sprites.get(portal.label)

        if sprite is not None:
            ratio = sprite.get_width() / max(1, sprite.get_height())
            width = max(26, int(height * ratio))
            rect = pygame.Rect(x - width // 2, y - height, width, height)
            scaled = pygame.transform.smoothscale(sprite, (rect.width, rect.height))
            screen.blit(scaled, rect)
            label_y = rect.y - max(10, int(10 * scale))
        else:
            label_y = y - max(44, int(58 * scale))

        label_font = pygame.font.SysFont("arial", max(12, int(18 * scale)))
        text = label_font.render(portal.label, True, (250, 252, 255))
        screen.blit(text, text.get_rect(center=(x, label_y)))

    def _draw_avatar_3d(self, screen: pygame.Surface, avatar: Avatar) -> None:
        projected = self._project_point(screen, avatar.x, avatar.y)
        if projected is None:
            return

        x, ground_y, scale, _ = projected

        key = id(avatar)
        phase = self._walk_phase.get(key, 0.0)
        move = self._move_strength.get(key, 0.0)
        facing_back = self._facing_back.get(key, True)

        swing = math.sin(phase) * 0.95 * move
        arm_swing = -swing

        skin = self._skin_color(avatar.appearance.skin_tone)
        top = self._cloth_color(avatar.appearance.top_color)
        bottom = self._cloth_color(avatar.appearance.bottom_color)
        hat = self._cloth_color(avatar.appearance.hat_color)
        shoes = self._cloth_color(avatar.appearance.shoes_color)
        hair = self._hair_color(avatar.appearance.hair_color)
        eyes = self._eye_color(avatar.appearance.eye_color)

        body_scale = scale * 0.9
        torso_w = max(10, int((22 if avatar.appearance.gender == "masculin" else 19) * body_scale))
        torso_h = max(22, int(47 * body_scale))
        leg_len = max(18, int(34 * body_scale))
        arm_len = max(16, int(29 * body_scale))
        head_r = max(7, int(12 * body_scale))

        hip_y = ground_y - leg_len
        torso_top = hip_y - torso_h
        shoulder_y = torso_top + int(8 * body_scale)

        shadow_w = max(14, int(34 * body_scale))
        shadow_h = max(5, int(9 * body_scale))
        pygame.draw.ellipse(screen, (0, 0, 0, 100), pygame.Rect(x - shadow_w // 2, ground_y - shadow_h // 2, shadow_w, shadow_h))

        left_hip = (x - int(torso_w * 0.22), hip_y)
        right_hip = (x + int(torso_w * 0.22), hip_y)
        stride_px = int(13 * body_scale)
        lift_px = int(8 * body_scale)

        left_foot = (x - int(8 * body_scale) + int(stride_px * swing), ground_y)
        right_foot = (x + int(8 * body_scale) - int(stride_px * swing), ground_y)

        left_knee = (
            int((left_hip[0] + left_foot[0]) * 0.5),
            int((left_hip[1] + left_foot[1]) * 0.5 - max(0.0, swing) * lift_px),
        )
        right_knee = (
            int((right_hip[0] + right_foot[0]) * 0.5),
            int((right_hip[1] + right_foot[1]) * 0.5 - max(0.0, -swing) * lift_px),
        )

        shoulder_left = (x - int(torso_w * 0.56), shoulder_y)
        shoulder_right = (x + int(torso_w * 0.56), shoulder_y)

        arm_stride = int(10 * body_scale)
        hand_left = (
            shoulder_left[0] + int(arm_stride * arm_swing),
            shoulder_left[1] + arm_len,
        )
        hand_right = (
            shoulder_right[0] - int(arm_stride * arm_swing),
            shoulder_right[1] + arm_len,
        )
        elbow_left = (
            int((shoulder_left[0] + hand_left[0]) * 0.5),
            int((shoulder_left[1] + hand_left[1]) * 0.5 - max(0.0, arm_swing) * int(4 * body_scale)),
        )
        elbow_right = (
            int((shoulder_right[0] + hand_right[0]) * 0.5),
            int((shoulder_right[1] + hand_right[1]) * 0.5 - max(0.0, -arm_swing) * int(4 * body_scale)),
        )

        thickness = max(2, int(4 * body_scale))
        self._draw_jointed_limb(screen, left_hip, left_knee, left_foot, bottom, thickness)
        self._draw_jointed_limb(screen, right_hip, right_knee, right_foot, bottom, thickness)

        pygame.draw.rect(
            screen,
            top,
            pygame.Rect(x - torso_w // 2, torso_top, torso_w, torso_h),
            border_radius=max(3, int(6 * body_scale)),
        )

        # Style overlays to keep visual identity from customization.
        top_dark = self._shade(top, -25)
        top_light = self._shade(top, 25)
        bottom_dark = self._shade(bottom, -20)
        shoes_light = self._shade(shoes, 28)

        if avatar.appearance.top == "tshirt":
            sleeve_h = int(6 * body_scale)
            pygame.draw.rect(screen, top, pygame.Rect(x - torso_w // 2 - int(5 * body_scale), shoulder_y, int(5 * body_scale), sleeve_h), border_radius=2)
            pygame.draw.rect(screen, top, pygame.Rect(x + torso_w // 2, shoulder_y, int(5 * body_scale), sleeve_h), border_radius=2)
        elif avatar.appearance.top == "chemise":
            pygame.draw.rect(screen, top_light, pygame.Rect(x - int(2 * body_scale), torso_top + int(2 * body_scale), int(4 * body_scale), torso_h - int(4 * body_scale)), border_radius=2)
            for i in range(3):
                pygame.draw.circle(screen, (235, 240, 246), (x, torso_top + int((8 + i * 10) * body_scale)), max(1, int(1.4 * body_scale)))
        elif avatar.appearance.top == "jacket":
            pygame.draw.rect(screen, top_dark, pygame.Rect(x - torso_w // 2, torso_top + int(2 * body_scale), int(4 * body_scale), torso_h - int(4 * body_scale)))
            pygame.draw.rect(screen, top_dark, pygame.Rect(x + torso_w // 2 - int(4 * body_scale), torso_top + int(2 * body_scale), int(4 * body_scale), torso_h - int(4 * body_scale)))
        elif avatar.appearance.top == "armor":
            plate = pygame.Rect(x - torso_w // 2 + int(2 * body_scale), torso_top + int(4 * body_scale), torso_w - int(4 * body_scale), torso_h - int(8 * body_scale))
            pygame.draw.rect(screen, top_dark, plate, border_radius=max(2, int(3 * body_scale)))
            pad_w = int(7 * body_scale)
            pygame.draw.rect(screen, top_dark, pygame.Rect(x - torso_w // 2 - int(2 * body_scale), shoulder_y - int(2 * body_scale), pad_w, int(6 * body_scale)), border_radius=2)
            pygame.draw.rect(screen, top_dark, pygame.Rect(x + torso_w // 2 - pad_w + int(2 * body_scale), shoulder_y - int(2 * body_scale), pad_w, int(6 * body_scale)), border_radius=2)
        elif avatar.appearance.top == "sweater":
            for stripe in range(3):
                sy = torso_top + int((6 + stripe * 10) * body_scale)
                pygame.draw.line(screen, top_dark, (x - torso_w // 2 + 2, sy), (x + torso_w // 2 - 2, sy), max(1, int(1 * body_scale)))
        elif avatar.appearance.top == "vest":
            inner = self._shade(top, 40)
            pygame.draw.rect(screen, inner, pygame.Rect(x - int(3 * body_scale), torso_top, int(6 * body_scale), torso_h), border_radius=2)
            pygame.draw.rect(screen, top_dark, pygame.Rect(x - int(1 * body_scale), torso_top + int(4 * body_scale), int(2 * body_scale), torso_h - int(8 * body_scale)))
        elif avatar.appearance.top == "hoodie":
            hood = pygame.Rect(x - int(7 * body_scale), torso_top - int(4 * body_scale), int(14 * body_scale), int(7 * body_scale))
            pygame.draw.ellipse(screen, top_dark, hood)
        elif avatar.appearance.top == "tunic":
            tunic_tail = pygame.Rect(x - torso_w // 2 + int(2 * body_scale), hip_y - int(2 * body_scale), torso_w - int(4 * body_scale), int(10 * body_scale))
            pygame.draw.rect(screen, top, tunic_tail, border_radius=3)
        elif avatar.appearance.top == "poncho":
            points = [
                (x - int((torso_w // 2 + 8) * body_scale / max(body_scale, 0.001)), shoulder_y - int(1 * body_scale)),
                (x + int((torso_w // 2 + 8) * body_scale / max(body_scale, 0.001)), shoulder_y - int(1 * body_scale)),
                (x, hip_y + int(8 * body_scale)),
            ]
            pygame.draw.polygon(screen, top, points)

        if avatar.appearance.top in {"robe", "kimono", "manteau", "poncho"}:
            skirt_w = torso_w + int(12 * body_scale)
            skirt_h = int(18 * body_scale)
            skirt = pygame.Rect(x - skirt_w // 2, hip_y - int(2 * body_scale), skirt_w, skirt_h)
            pygame.draw.rect(screen, top, skirt, border_radius=max(3, int(4 * body_scale)))
            if avatar.appearance.top == "kimono":
                pygame.draw.line(
                    screen,
                    top_dark,
                    (x - int(4 * body_scale), torso_top + int(3 * body_scale)),
                    (x + int(4 * body_scale), hip_y + int(6 * body_scale)),
                    max(1, int(2 * body_scale)),
                )
            if avatar.appearance.top == "manteau":
                pygame.draw.line(
                    screen,
                    top_dark,
                    (x, torso_top + int(2 * body_scale)),
                    (x, hip_y + int(12 * body_scale)),
                    max(1, int(2 * body_scale)),
                )

        if avatar.appearance.bottom in {"skirt", "kilt"}:
            overlay_w = torso_w + int(10 * body_scale)
            overlay_h = int(16 * body_scale)
            overlay = pygame.Rect(x - overlay_w // 2, hip_y - int(1 * body_scale), overlay_w, overlay_h)
            pygame.draw.rect(screen, bottom, overlay, border_radius=max(2, int(3 * body_scale)))
            if avatar.appearance.bottom == "kilt":
                for i in range(3):
                    px = overlay.x + int((i + 1) * overlay_w / 4)
                    pygame.draw.line(screen, bottom_dark, (px, overlay.y + 2), (px, overlay.y + overlay_h - 2), max(1, int(1 * body_scale)))
        elif avatar.appearance.bottom == "short":
            short_band = pygame.Rect(x - torso_w // 2, hip_y + int(2 * body_scale), torso_w, int(7 * body_scale))
            pygame.draw.rect(screen, bottom, short_band, border_radius=3)
        elif avatar.appearance.bottom == "cargo":
            pocket_w = int(4 * body_scale)
            pocket_h = int(5 * body_scale)
            pygame.draw.rect(screen, bottom_dark, pygame.Rect(left_knee[0] - pocket_w // 2, left_knee[1], pocket_w, pocket_h), border_radius=2)
            pygame.draw.rect(screen, bottom_dark, pygame.Rect(right_knee[0] - pocket_w // 2, right_knee[1], pocket_w, pocket_h), border_radius=2)
        elif avatar.appearance.bottom == "jeans":
            pygame.draw.line(screen, bottom_dark, left_hip, left_foot, max(1, int(1 * body_scale)))
            pygame.draw.line(screen, bottom_dark, right_hip, right_foot, max(1, int(1 * body_scale)))
        elif avatar.appearance.bottom == "training":
            pygame.draw.line(screen, self._shade(bottom, 30), left_hip, left_foot, max(1, int(1 * body_scale)))
            pygame.draw.line(screen, self._shade(bottom, 30), right_hip, right_foot, max(1, int(1 * body_scale)))
        elif avatar.appearance.bottom == "plate":
            guard_w = int(5 * body_scale)
            guard_h = int(11 * body_scale)
            pygame.draw.rect(screen, bottom_dark, pygame.Rect(left_knee[0] - guard_w // 2, left_knee[1] - int(3 * body_scale), guard_w, guard_h), border_radius=2)
            pygame.draw.rect(screen, bottom_dark, pygame.Rect(right_knee[0] - guard_w // 2, right_knee[1] - int(3 * body_scale), guard_w, guard_h), border_radius=2)

        self._draw_jointed_limb(screen, shoulder_left, elbow_left, hand_left, top, max(2, int(3 * body_scale)))
        self._draw_jointed_limb(screen, shoulder_right, elbow_right, hand_right, top, max(2, int(3 * body_scale)))

        hand_r = max(2, int(3 * body_scale))
        pygame.draw.circle(screen, skin, hand_left, hand_r)
        pygame.draw.circle(screen, skin, hand_right, hand_r)

        if avatar.appearance.shoes == "heels":
            left_shoe = pygame.Rect(left_foot[0] - int(3 * body_scale), left_foot[1] - int(2 * body_scale), int(5 * body_scale), int(4 * body_scale))
            right_shoe = pygame.Rect(right_foot[0] - int(2 * body_scale), right_foot[1] - int(2 * body_scale), int(5 * body_scale), int(4 * body_scale))
        elif avatar.appearance.shoes == "sandals":
            left_shoe = pygame.Rect(left_foot[0] - int(4 * body_scale), left_foot[1] - int(1 * body_scale), int(8 * body_scale), int(3 * body_scale))
            right_shoe = pygame.Rect(right_foot[0] - int(4 * body_scale), right_foot[1] - int(1 * body_scale), int(8 * body_scale), int(3 * body_scale))
        elif avatar.appearance.shoes == "greaves":
            left_shoe = pygame.Rect(left_foot[0] - int(4 * body_scale), left_foot[1] - int(6 * body_scale), int(8 * body_scale), int(8 * body_scale))
            right_shoe = pygame.Rect(right_foot[0] - int(4 * body_scale), right_foot[1] - int(6 * body_scale), int(8 * body_scale), int(8 * body_scale))
        else:
            left_shoe = pygame.Rect(left_foot[0] - int(4 * body_scale), left_foot[1] - int(2 * body_scale), int(8 * body_scale), int(4 * body_scale))
            right_shoe = pygame.Rect(right_foot[0] - int(4 * body_scale), right_foot[1] - int(2 * body_scale), int(8 * body_scale), int(4 * body_scale))
        pygame.draw.rect(screen, shoes, left_shoe, border_radius=max(1, int(2 * body_scale)))
        pygame.draw.rect(screen, shoes, right_shoe, border_radius=max(1, int(2 * body_scale)))
        if avatar.appearance.shoes in {"sneakers", "runner"}:
            pygame.draw.line(screen, shoes_light, (left_shoe.x + 1, left_shoe.bottom - 1), (left_shoe.right - 1, left_shoe.bottom - 1), max(1, int(1 * body_scale)))
            pygame.draw.line(screen, shoes_light, (right_shoe.x + 1, right_shoe.bottom - 1), (right_shoe.right - 1, right_shoe.bottom - 1), max(1, int(1 * body_scale)))

        head_center = (x, torso_top - head_r + int(2 * body_scale))
        pygame.draw.circle(screen, skin, head_center, head_r)
        self._draw_hair(screen, head_center, head_r, hair, avatar.appearance.hair_style, facing_back)

        if not facing_back:
            eye_r = max(1, int(2 * body_scale))
            pygame.draw.circle(screen, eyes, (head_center[0] - int(3 * body_scale), head_center[1]), eye_r)
            pygame.draw.circle(screen, eyes, (head_center[0] + int(3 * body_scale), head_center[1]), eye_r)

        if avatar.appearance.hat != "none":
            self._draw_hat(screen, head_center, head_r, hat, avatar.appearance.hat)

        name_font = pygame.font.SysFont("arial", max(12, int(15 * body_scale)))
        name_surface = name_font.render(avatar.username, True, (236, 244, 255))
        screen.blit(name_surface, name_surface.get_rect(center=(x, head_center[1] - head_r - max(8, int(10 * body_scale)))))

    def _draw_interaction_hint(self, screen: pygame.Surface) -> None:
        hint = self._nearest_interaction_hint(screen)
        if hint is None:
            return

        portal, key_name, owner_name, distance = hint
        projected = self._project_point(screen, portal.x, portal.z)
        if projected is None:
            return
        px, py, scale, _ = projected

        if distance <= 55.0:
            message = f"{owner_name}: appuie sur [{key_name.upper()}] pour entrer"
            bg = (12, 42, 72)
        else:
            message = f"{owner_name}: approche-toi et appuie sur [{key_name.upper()}]"
            bg = (12, 28, 52)

        text = self.small_font.render(message, True, (246, 250, 255))
        box = pygame.Rect(0, 0, text.get_width() + 24, text.get_height() + 14)
        box.center = (px, py - max(60, int(80 * scale)))

        pygame.draw.rect(screen, bg, box, border_radius=8)
        screen.blit(text, text.get_rect(center=box.center))

    def _nearest_interaction_hint(
        self, screen: pygame.Surface
    ) -> tuple[HubPortal, str, str, float] | None:
        if self.phase == "choose_map" and self.selected_map is not None:
            return None

        portals = self.mode_portals if self.phase == "choose_mode" else self.map_portals
        best: tuple[float, HubPortal, str, str] | None = None

        for avatar in self.avatars:
            for portal in portals:
                if self._is_close_to_portal(avatar, portal):
                    distance = self._portal_edge_distance(avatar, portal)
                    key_name = pygame.key.name(avatar.controls.action)
                    candidate = (distance, portal, key_name, avatar.username)
                    if best is None or candidate[0] < best[0]:
                        best = candidate
                else:
                    # Show hint when approaching the portal area (larger radius).
                    distance = self._portal_edge_distance(avatar, portal)
                    if distance <= 145.0:
                        key_name = pygame.key.name(avatar.controls.action)
                        candidate = (distance, portal, key_name, avatar.username)
                        if best is None or candidate[0] < best[0]:
                            best = candidate

        if best is None:
            return None
        return best[1], best[2], best[3], best[0]

    @staticmethod
    def _draw_jointed_limb(
        screen: pygame.Surface,
        start: tuple[int, int],
        joint: tuple[int, int],
        end: tuple[int, int],
        color: tuple[int, int, int],
        thickness: int,
    ) -> None:
        outline = (18, 24, 30)
        pygame.draw.line(screen, outline, start, joint, thickness + 2)
        pygame.draw.line(screen, outline, joint, end, thickness + 2)
        pygame.draw.line(screen, color, start, joint, thickness)
        pygame.draw.line(screen, color, joint, end, thickness)
        pygame.draw.circle(screen, color, joint, max(2, thickness // 2))

    @staticmethod
    def _draw_hair(
        screen: pygame.Surface,
        center: tuple[int, int],
        head_r: int,
        hair_color: tuple[int, int, int],
        hair_style: str,
        facing_back: bool,
    ) -> None:
        x, y = center
        top_rect = pygame.Rect(x - head_r, y - head_r - max(2, head_r // 3), head_r * 2, max(4, head_r // 2 + 2))
        pygame.draw.ellipse(screen, hair_color, top_rect)

        if hair_style == "long":
            pygame.draw.rect(screen, hair_color, pygame.Rect(x - head_r, y - head_r // 2, head_r // 2, head_r + 5), border_radius=4)
            pygame.draw.rect(screen, hair_color, pygame.Rect(x + head_r // 2, y - head_r // 2, head_r // 2, head_r + 5), border_radius=4)
        elif hair_style == "ponytail":
            tail_x = x + head_r - 2 if not facing_back else x - head_r
            pygame.draw.rect(screen, hair_color, pygame.Rect(tail_x, y - head_r // 2, max(3, head_r // 2), head_r + 3), border_radius=4)
        elif hair_style == "afro":
            pygame.draw.circle(screen, hair_color, (x, y - head_r), max(head_r, int(head_r * 1.15)))
        elif hair_style == "mohawk":
            pygame.draw.rect(screen, hair_color, pygame.Rect(x - max(2, head_r // 4), y - head_r - head_r, max(4, head_r // 2), head_r), border_radius=4)
        elif hair_style == "braid":
            braid_x = x + head_r - 2 if not facing_back else x - head_r
            pygame.draw.rect(screen, hair_color, pygame.Rect(braid_x, y - 2, max(3, head_r // 3), head_r + 5), border_radius=3)

    @staticmethod
    def _draw_hat(
        screen: pygame.Surface,
        center: tuple[int, int],
        head_r: int,
        hat_color: tuple[int, int, int],
        hat_style: str,
    ) -> None:
        x, y = center
        if hat_style == "cap":
            rect = pygame.Rect(x - head_r, y - head_r - 4, head_r * 2, max(4, head_r // 2))
            brim = pygame.Rect(x - head_r // 3, y - head_r // 2 - 4, head_r + 4, max(3, head_r // 3))
            pygame.draw.rect(screen, hat_color, rect, border_radius=4)
            pygame.draw.rect(screen, hat_color, brim, border_radius=3)
        elif hat_style == "helm":
            pygame.draw.ellipse(screen, hat_color, pygame.Rect(x - head_r - 2, y - head_r - 7, head_r * 2 + 4, head_r + 8))
        elif hat_style == "hood":
            pygame.draw.ellipse(screen, hat_color, pygame.Rect(x - head_r - 3, y - head_r - 6, head_r * 2 + 6, head_r + 10))
        elif hat_style == "crown":
            base = pygame.Rect(x - head_r, y - head_r - 6, head_r * 2, max(4, head_r // 3))
            pygame.draw.rect(screen, hat_color, base)
            pygame.draw.polygon(screen, hat_color, [(x - head_r + 2, y - head_r - 6), (x - head_r // 2, y - head_r - 12), (x - 2, y - head_r - 6)])
            pygame.draw.polygon(screen, hat_color, [(x + 2, y - head_r - 6), (x + head_r // 2, y - head_r - 12), (x + head_r - 2, y - head_r - 6)])
        elif hat_style == "beanie":
            pygame.draw.ellipse(screen, hat_color, pygame.Rect(x - head_r, y - head_r - 7, head_r * 2, head_r))
        elif hat_style == "bandana":
            pygame.draw.rect(screen, hat_color, pygame.Rect(x - head_r, y - head_r - 2, head_r * 2, max(4, head_r // 3)), border_radius=3)
        elif hat_style == "visor":
            pygame.draw.rect(screen, hat_color, pygame.Rect(x - head_r, y - head_r - 4, head_r * 2, max(4, head_r // 3)), border_radius=3)

    @staticmethod
    def _skin_color(skin_tone: str) -> tuple[int, int, int]:
        return {
            "porcelain": (235, 206, 179),
            "warm_beige": (212, 169, 133),
            "tan": (180, 137, 101),
            "olive": (148, 122, 92),
            "brown": (119, 85, 58),
            "dark_brown": (82, 56, 38),
            "ebony": (57, 36, 25),
            "ashen": (190, 176, 167),
        }.get(skin_tone, (212, 169, 133))

    @staticmethod
    def _hair_color(hair_color: str) -> tuple[int, int, int]:
        return {
            "black": (27, 27, 29),
            "dark_brown": (58, 46, 40),
            "brown": (95, 67, 47),
            "auburn": (137, 73, 59),
            "blonde": (202, 176, 114),
            "silver": (175, 183, 195),
            "blue": (62, 109, 175),
            "red": (169, 75, 67),
        }.get(hair_color, (58, 46, 40))

    @staticmethod
    def _eye_color(eye_color: str) -> tuple[int, int, int]:
        return {
            "blue": (76, 131, 201),
            "green": (74, 156, 114),
            "brown": (112, 84, 63),
            "gray": (138, 149, 162),
            "amber": (181, 135, 72),
            "violet": (129, 102, 181),
        }.get(eye_color, (76, 131, 201))

    @staticmethod
    def _cloth_color(color_name: str) -> tuple[int, int, int]:
        return {
            "bleu_nuit": (54, 84, 132),
            "bleu_royal": (73, 112, 185),
            "bleu_marine": (49, 74, 109),
            "blanc_glace": (227, 236, 248),
            "noir_charbon": (45, 49, 58),
            "gris_ardoise": (90, 104, 125),
            "argent": (161, 170, 184),
            "or_pale": (208, 185, 124),
            "rouge_braise": (170, 78, 73),
            "rouge_rouille": (144, 74, 64),
            "vert_sauge": (102, 142, 121),
            "vert_foret": (72, 108, 84),
            "brun_terre": (108, 82, 61),
            "violet_brun": (122, 98, 137),
            "violet_sombre": (93, 78, 115),
        }.get(color_name, (90, 104, 125))

    @staticmethod
    def _shade(color: tuple[int, int, int], delta: int) -> tuple[int, int, int]:
        return tuple(max(0, min(255, channel + delta)) for channel in color)

    def _draw_hud(self, screen: pygame.Surface) -> None:
        phase_label = "Choix mode" if self.phase == "choose_mode" else "Choix map"
        mode_label = self.selected_mode or "-"
        map_label = self.selected_map or "-"

        lines = [
            f"Phase: {phase_label}",
            f"Mode: {mode_label}",
            f"Map: {map_label}",
            self.feedback,
            "BACKSPACE: retour choix",
            "ESC: quitter",
        ]
        for idx, line in enumerate(lines):
            text = self.small_font.render(line, True, (241, 248, 255))
            screen.blit(text, (24, 18 + idx * 24))
