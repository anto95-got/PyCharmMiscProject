from __future__ import annotations

import pygame

from entities.player import PlayerCustomization, PlayerProfile
from services.profile_service import (
    DuplicateUsernameError,
    InvalidProfileDataError,
    ProfileNotFoundError,
    ProfileService,
)
from states.base_state import BaseState
from states.gameplay import GameplayState
from states.settings_menu import SettingsMenuState
from states.session_data import SessionSetup
from ui.button import Button
from ui.dropdown import OptionSelector
from ui.input_box import InputBox
from ui.pixel_avatar_renderer import PixelAvatarRenderer


_NEW_PROFILE_KEY = "__new__"


class ProfileCreationState(BaseState):
    def __init__(self, game: "Game", setup: SessionSetup) -> None:
        super().__init__(game)
        self.setup = setup
        self.service: ProfileService = game.profile_service

        self.title_font = pygame.font.SysFont("arial", 44, bold=True)
        self.text_font = pygame.font.SysFont("arial", 24)
        self.small_font = pygame.font.SysFont("arial", 20)

        assets_root = self.game.project_root / "assets" / "sprites" / "character"
        self.avatar_renderer = PixelAvatarRenderer(size=320, assets_root=assets_root)

        self.error_message = ""
        self._panel_top = 92
        self._panel_width = 760
        self._panel_height = 680
        self._selector_width = 360
        self._preview_width = 300
        self._selector_height = 38

        self._options = self._build_options()

        self.username_1 = InputBox(pygame.Rect(90, 130, 360, 44), self.text_font, "Nom joueur 1")
        self.username_2 = InputBox(pygame.Rect(760, 130, 360, 44), self.text_font, "Nom joueur 2")

        self.p1_selectors = self._build_customization_selectors(start_x=90)
        self.p2_selectors = self._build_customization_selectors(start_x=760)

        profile_values = self._profile_choices()
        profile_labels = {_NEW_PROFILE_KEY: "Nouveau profil"}

        self.profile_choice_1 = OptionSelector(
            pygame.Rect(90, 96, 360, 40),
            "Profil",
            profile_values,
            self.small_font,
            value_labels=profile_labels,
        )
        self.profile_choice_2 = OptionSelector(
            pygame.Rect(760, 96, 360, 40),
            "Profil",
            profile_values,
            self.small_font,
            value_labels=profile_labels,
        )

        self.confirm_button = Button(
            pygame.Rect(470, 630, 400, 56),
            "Valider et entrer dans le hub",
            self.text_font,
        )
        self.back_button = Button(
            pygame.Rect(0, 0, 180, 50),
            "Retour",
            self.small_font,
        )
        self.settings_button = Button(
            pygame.Rect(0, 0, 180, 50),
            "Reglages",
            self.small_font,
        )
        self.quit_button = Button(
            pygame.Rect(0, 0, 180, 50),
            "Quitter",
            self.small_font,
        )

    def _build_options(self) -> dict[str, dict[str, object]]:
        return {
            "gender": {
                "label": "Genre",
                "values": ["masculin", "feminin", "non_binaire"],
                "labels": {
                    "masculin": "Masculin",
                    "feminin": "Feminin",
                    "non_binaire": "Non-binaire",
                },
            },
            "top_style": {
                "label": "Style haut",
                "values": [
                    "hoodie",
                    "tshirt",
                    "chemise",
                    "jacket",
                    "manteau",
                    "robe",
                    "armor",
                    "kimono",
                    "tunic",
                    "sweater",
                    "vest",
                    "poncho",
                ],
                "labels": {
                    "hoodie": "Sweat",
                    "tshirt": "T-shirt",
                    "chemise": "Chemise",
                    "jacket": "Veste",
                    "manteau": "Manteau",
                    "robe": "Robe",
                    "armor": "Armure",
                    "kimono": "Kimono",
                    "tunic": "Tunique",
                    "sweater": "Pull",
                    "vest": "Gilet",
                    "poncho": "Poncho",
                },
            },
            "top_color": {
                "label": "Couleur haut",
                "values": [
                    "bleu_nuit",
                    "bleu_royal",
                    "blanc_glace",
                    "noir_charbon",
                    "rouge_braise",
                    "vert_sauge",
                    "violet_brun",
                    "or_pale",
                ],
                "labels": {
                    "bleu_nuit": "Bleu nuit",
                    "bleu_royal": "Bleu royal",
                    "blanc_glace": "Blanc glace",
                    "noir_charbon": "Noir charbon",
                    "rouge_braise": "Rouge braise",
                    "vert_sauge": "Vert sauge",
                    "violet_brun": "Violet brun",
                    "or_pale": "Or pale",
                },
            },
            "bottom_style": {
                "label": "Style bas",
                "values": [
                    "cargo",
                    "jeans",
                    "short",
                    "pants",
                    "training",
                    "plate",
                    "skirt",
                    "kilt",
                ],
                "labels": {
                    "cargo": "Cargo",
                    "jeans": "Jean",
                    "short": "Short",
                    "pants": "Pantalon",
                    "training": "Survetement",
                    "plate": "Plaques",
                    "skirt": "Jupe",
                    "kilt": "Kilt",
                },
            },
            "bottom_color": {
                "label": "Couleur bas",
                "values": [
                    "gris_ardoise",
                    "bleu_marine",
                    "noir_charbon",
                    "blanc_glace",
                    "rouge_rouille",
                    "vert_foret",
                    "brun_terre",
                    "violet_sombre",
                ],
                "labels": {
                    "gris_ardoise": "Gris ardoise",
                    "bleu_marine": "Bleu marine",
                    "noir_charbon": "Noir charbon",
                    "blanc_glace": "Blanc glace",
                    "rouge_rouille": "Rouge rouille",
                    "vert_foret": "Vert foret",
                    "brun_terre": "Brun terre",
                    "violet_sombre": "Violet sombre",
                },
            },
            "hat_style": {
                "label": "Style chapeau",
                "values": ["none", "cap", "helm", "hood", "crown", "beanie", "bandana", "visor"],
                "labels": {
                    "none": "Aucun",
                    "cap": "Casquette",
                    "helm": "Heaume",
                    "hood": "Capuche",
                    "crown": "Couronne",
                    "beanie": "Bonnet",
                    "bandana": "Bandana",
                    "visor": "Visiere",
                },
            },
            "hat_color": {
                "label": "Couleur chapeau",
                "values": [
                    "blanc_glace",
                    "bleu_royal",
                    "bleu_nuit",
                    "noir_charbon",
                    "or_pale",
                    "argent",
                    "rouge_braise",
                    "vert_sauge",
                ],
                "labels": {
                    "blanc_glace": "Blanc glace",
                    "bleu_royal": "Bleu royal",
                    "bleu_nuit": "Bleu nuit",
                    "noir_charbon": "Noir charbon",
                    "or_pale": "Or pale",
                    "argent": "Argent",
                    "rouge_braise": "Rouge braise",
                    "vert_sauge": "Vert sauge",
                },
            },
            "shoes_style": {
                "label": "Style chaussures",
                "values": [
                    "boots",
                    "sneakers",
                    "sandals",
                    "greaves",
                    "heels",
                    "moccasins",
                    "combat",
                    "runner",
                ],
                "labels": {
                    "boots": "Bottes",
                    "sneakers": "Baskets",
                    "sandals": "Sandales",
                    "greaves": "Jambieres",
                    "heels": "Talons",
                    "moccasins": "Mocassins",
                    "combat": "Combat",
                    "runner": "Course",
                },
            },
            "shoes_color": {
                "label": "Couleur chaussures",
                "values": [
                    "noir_charbon",
                    "gris_ardoise",
                    "blanc_glace",
                    "brun_terre",
                    "bleu_marine",
                    "rouge_braise",
                    "argent",
                    "or_pale",
                ],
                "labels": {
                    "noir_charbon": "Noir charbon",
                    "gris_ardoise": "Gris ardoise",
                    "blanc_glace": "Blanc glace",
                    "brun_terre": "Brun terre",
                    "bleu_marine": "Bleu marine",
                    "rouge_braise": "Rouge braise",
                    "argent": "Argent",
                    "or_pale": "Or pale",
                },
            },
            "skin_tone": {
                "label": "Teinte peau",
                "values": [
                    "porcelain",
                    "warm_beige",
                    "tan",
                    "olive",
                    "brown",
                    "dark_brown",
                    "ebony",
                    "ashen",
                ],
                "labels": {
                    "porcelain": "Porcelaine",
                    "warm_beige": "Beige chaud",
                    "tan": "Hale",
                    "olive": "Olive",
                    "brown": "Brun",
                    "dark_brown": "Brun fonce",
                    "ebony": "Ebene",
                    "ashen": "Cendre",
                },
            },
            "hair_style": {
                "label": "Coiffure",
                "values": ["short", "long", "ponytail", "braid", "mohawk", "curly", "buzz", "afro"],
                "labels": {
                    "short": "Court",
                    "long": "Long",
                    "ponytail": "Queue de cheval",
                    "braid": "Tresse",
                    "mohawk": "Crete",
                    "curly": "Boucle",
                    "buzz": "Rase",
                    "afro": "Afro",
                },
            },
            "hair_color": {
                "label": "Couleur cheveux",
                "values": ["black", "dark_brown", "brown", "auburn", "blonde", "silver", "blue", "red"],
                "labels": {
                    "black": "Noir",
                    "dark_brown": "Brun fonce",
                    "brown": "Brun",
                    "auburn": "Auburn",
                    "blonde": "Blond",
                    "silver": "Argent",
                    "blue": "Bleu",
                    "red": "Rouge",
                },
            },
            "eye_color": {
                "label": "Couleur yeux",
                "values": ["blue", "green", "brown", "gray", "amber", "violet"],
                "labels": {
                    "blue": "Bleu",
                    "green": "Vert",
                    "brown": "Marron",
                    "gray": "Gris",
                    "amber": "Ambre",
                    "violet": "Violet",
                },
            },
        }

    def _profile_choices(self) -> list[str]:
        names = sorted({p.username for p in self.service.list_profiles()}, key=str.lower)
        return [_NEW_PROFILE_KEY, *names]

    def _refresh_profile_selectors(self) -> None:
        values = self._profile_choices()
        labels = {_NEW_PROFILE_KEY: "Nouveau profil"}
        self.profile_choice_1.value_labels = labels
        self.profile_choice_2.value_labels = labels
        default_1 = self.profile_choice_1.value if self.profile_choice_1.value in values else _NEW_PROFILE_KEY
        default_2 = self.profile_choice_2.value if self.profile_choice_2.value in values else _NEW_PROFILE_KEY
        self.profile_choice_1.set_options(values, default_value=default_1)
        self.profile_choice_2.set_options(values, default_value=default_2)

    def _build_customization_selectors(self, start_x: int) -> dict[str, OptionSelector]:
        selectors: dict[str, OptionSelector] = {}
        for idx, (key, cfg) in enumerate(self._options.items()):
            selectors[key] = OptionSelector(
                pygame.Rect(start_x, 245 + idx * 42, 360, self._selector_height),
                str(cfg["label"]),
                list(cfg["values"]),
                self.small_font,
                value_labels=dict(cfg["labels"]),
            )
        return selectors

    def _layout(self, screen: pygame.Surface) -> tuple[int, int | None]:
        w, h = screen.get_size()

        if self.setup.player_count == 2:
            gap = 20
            self._panel_width = min(860, max(620, (w - gap * 3) // 2))
            left_x = max(20, (w - (self._panel_width * 2 + gap)) // 2)
            right_x = left_x + self._panel_width + gap
        else:
            self._panel_width = min(1420, max(920, w - 40))
            left_x = max(20, (w - self._panel_width) // 2)
            right_x = None

        self._panel_height = min(840, max(620, h - 180))
        max_preview = 360 if self.setup.player_count == 1 else 300
        self._preview_width = min(max_preview, max(240, int(self._panel_width * 0.34)))
        self._selector_width = self._panel_width - self._preview_width - 70

        if self._selector_width < 260:
            self._preview_width = max(210, self._preview_width - (260 - self._selector_width))
            self._selector_width = self._panel_width - self._preview_width - 70

        self._layout_panel_widgets(left_x, self.username_1, self.profile_choice_1, self.p1_selectors)
        if right_x is not None:
            self._layout_panel_widgets(right_x, self.username_2, self.profile_choice_2, self.p2_selectors)

        button_y = min(h - 72, self._panel_top + self._panel_height + 18)
        self.confirm_button.rect.topleft = (w // 2 - 200, button_y)
        self.back_button.rect.topleft = (20, 20)
        self.settings_button.rect.topleft = (220, 20)
        self.quit_button.rect.topleft = (w - 200, 20)
        return left_x, right_x

    def _layout_panel_widgets(
        self,
        panel_x: int,
        username_box: InputBox,
        profile_selector: OptionSelector,
        selectors: dict[str, OptionSelector],
    ) -> None:
        left_col_x = panel_x + 20

        profile_selector.rect.topleft = (left_col_x, self._panel_top + 34)
        profile_selector.rect.width = self._selector_width
        profile_selector.left_rect.topleft = (profile_selector.rect.x, profile_selector.rect.y)
        profile_selector.right_rect.topleft = (
            profile_selector.rect.right - profile_selector.right_rect.width,
            profile_selector.rect.y,
        )

        username_box.rect.topleft = (left_col_x, self._panel_top + 82)
        username_box.rect.width = self._selector_width

        first_y = self._panel_top + 132
        last_allowed_bottom = self._panel_top + self._panel_height - 22
        selector_count = max(1, len(selectors))
        gap = self._selector_height + 4
        if selector_count > 1:
            available_for_gaps = max(0, (last_allowed_bottom - first_y - self._selector_height))
            gap = max(self._selector_height + 2, available_for_gaps // (selector_count - 1))

        for idx, selector in enumerate(selectors.values()):
            y = first_y + idx * gap
            selector.rect.topleft = (left_col_x, y)
            selector.rect.width = self._selector_width
            selector.rect.height = self._selector_height
            selector.left_rect.topleft = (selector.rect.x, selector.rect.y)
            selector.left_rect.height = selector.rect.height
            selector.right_rect.topleft = (selector.rect.right - selector.right_rect.width, selector.rect.y)
            selector.right_rect.height = selector.rect.height

    def handle_event(self, event: pygame.event.Event) -> None:
        self.username_1.handle_event(event)
        if self.setup.player_count == 2:
            self.username_2.handle_event(event)

        if self.profile_choice_1.handle_event(event):
            self._apply_profile_choice(self.profile_choice_1, self.username_1, self.p1_selectors)
        if self.setup.player_count == 2 and self.profile_choice_2.handle_event(event):
            self._apply_profile_choice(self.profile_choice_2, self.username_2, self.p2_selectors)

        for selector in self.p1_selectors.values():
            selector.handle_event(event)
        if self.setup.player_count == 2:
            for selector in self.p2_selectors.values():
                selector.handle_event(event)

        if self.confirm_button.handle_event(event):
            self._confirm_profiles()
            return

        if self.back_button.handle_event(event):
            from states.main_menu import MainMenuState

            self.game.change_state(MainMenuState(self.game))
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

    def _apply_updated_setup(self, setup: SessionSetup) -> None:
        self.setup = setup

    def _apply_profile_choice(
        self,
        profile_selector: OptionSelector,
        username_box: InputBox,
        selectors: dict[str, OptionSelector],
    ) -> None:
        selected = profile_selector.value
        if selected == _NEW_PROFILE_KEY:
            username_box.clear()
            return

        try:
            profile = self.service.get_profile_by_username(selected)
        except ProfileNotFoundError:
            return

        username_box.set_value(profile.username)
        selectors["gender"].set_value(profile.customization.gender)
        selectors["top_style"].set_value(profile.customization.top_style)
        selectors["top_color"].set_value(profile.customization.top_color)
        selectors["bottom_style"].set_value(profile.customization.bottom_style)
        selectors["bottom_color"].set_value(profile.customization.bottom_color)
        selectors["hat_style"].set_value(profile.customization.hat_style)
        selectors["hat_color"].set_value(profile.customization.hat_color)
        selectors["shoes_style"].set_value(profile.customization.shoes_style)
        selectors["shoes_color"].set_value(profile.customization.shoes_color)
        selectors["skin_tone"].set_value(profile.customization.skin_tone)
        selectors["hair_style"].set_value(profile.customization.hair_style)
        selectors["hair_color"].set_value(profile.customization.hair_color)
        selectors["eye_color"].set_value(profile.customization.eye_color)

    def _confirm_profiles(self) -> None:
        self.error_message = ""
        try:
            player_1 = self._save_profile(
                username=self.username_1.get_value(),
                selectors=self.p1_selectors,
                profile_choice=self.profile_choice_1.value,
            )

            player_2: PlayerProfile | None = None
            if self.setup.player_count == 2:
                username_2 = self.username_2.get_value()
                if not username_2:
                    raise InvalidProfileDataError("Le nom du Joueur 2 est obligatoire.")
                player_2 = self._save_profile(
                    username=username_2,
                    selectors=self.p2_selectors,
                    profile_choice=self.profile_choice_2.value,
                )

                if player_1.username.strip().lower() == player_2.username.strip().lower():
                    raise InvalidProfileDataError(
                        "Les joueurs doivent avoir des profils differents."
                    )

            self._refresh_profile_selectors()
            self.game.change_state(GameplayState(self.game, self.setup, player_1, player_2))
        except (InvalidProfileDataError, DuplicateUsernameError) as exc:
            self.error_message = str(exc)

    def _save_profile(
        self,
        username: str,
        selectors: dict[str, OptionSelector],
        profile_choice: str,
    ) -> PlayerProfile:
        customization = self._customization_from_selectors(selectors)

        if profile_choice == _NEW_PROFILE_KEY:
            # New profile must be unique (case-insensitive). If not unique, creation fails.
            return self.service.create_profile(username, customization)

        # Existing profile path: update only the selected profile.
        existing = self.service.get_profile_by_username(profile_choice)
        return self.service.update_customization(existing.username, customization)

    @staticmethod
    def _customization_from_selectors(selectors: dict[str, OptionSelector]) -> PlayerCustomization:
        return PlayerCustomization(
            gender=selectors["gender"].value,
            top_style=selectors["top_style"].value,
            top_color=selectors["top_color"].value,
            bottom_style=selectors["bottom_style"].value,
            bottom_color=selectors["bottom_color"].value,
            hat_style=selectors["hat_style"].value,
            hat_color=selectors["hat_color"].value,
            shoes_style=selectors["shoes_style"].value,
            shoes_color=selectors["shoes_color"].value,
            skin_tone=selectors["skin_tone"].value,
            hair_style=selectors["hair_style"].value,
            hair_color=selectors["hair_color"].value,
            eye_color=selectors["eye_color"].value,
        )

    def render(self, screen: pygame.Surface) -> None:
        left_x, right_x = self._layout(screen)
        w, _ = screen.get_size()

        for y in range(screen.get_height()):
            t = y / max(1, screen.get_height())
            r = int(8 + 12 * t)
            g = int(22 + 55 * t)
            b = int(44 + 95 * t)
            pygame.draw.line(screen, (r, g, b), (0, y), (screen.get_width(), y))

        title = self.title_font.render("Personnalisation avancee du personnage", True, (245, 251, 255))
        screen.blit(title, title.get_rect(center=(w // 2, 50)))

        self._draw_panel(screen, "Joueur 1", left_x, self.username_1, self.profile_choice_1, self.p1_selectors)
        if right_x is not None:
            self._draw_panel(screen, "Joueur 2", right_x, self.username_2, self.profile_choice_2, self.p2_selectors)

        self.confirm_button.draw(screen)
        self.back_button.draw(screen)
        self.settings_button.draw(screen)
        self.quit_button.draw(screen)
        if self.error_message:
            error = self.small_font.render(self.error_message, True, (255, 176, 176))
            screen.blit(error, (40, self.confirm_button.rect.y - 28))

    def _draw_panel(
        self,
        screen: pygame.Surface,
        title: str,
        x: int,
        input_box: InputBox,
        profile_selector: OptionSelector,
        selectors: dict[str, OptionSelector],
    ) -> None:
        panel = pygame.Rect(x, self._panel_top, self._panel_width, self._panel_height)
        pygame.draw.rect(screen, (11, 29, 54), panel, border_radius=12)
        pygame.draw.rect(screen, (180, 218, 252), panel, width=2, border_radius=12)

        label = self.text_font.render(title, True, (238, 247, 255))
        screen.blit(label, (x + 20, self._panel_top + 6))

        profile_selector.draw(screen)
        input_box.draw(screen)
        for selector in selectors.values():
            selector.draw(screen)

        preview_center_x = x + self._selector_width + 35 + self._preview_width // 2
        preview_center_y = self._panel_top + self._panel_height // 2 + 6
        self._draw_preview(screen, preview_center_x, preview_center_y, selectors)

    def _draw_preview(
        self,
        screen: pygame.Surface,
        x: int,
        y: int,
        selectors: dict[str, OptionSelector],
    ) -> None:
        frame_height = self._panel_height - 72
        frame = pygame.Rect(x - self._preview_width // 2, y - frame_height // 2, self._preview_width, frame_height)
        pygame.draw.rect(screen, (8, 22, 42), frame, border_radius=12)
        pygame.draw.rect(screen, (172, 211, 246), frame, width=2, border_radius=12)

        customization_dict = {key: selector.value for key, selector in selectors.items()}
        avatar_surface = self.avatar_renderer.render(customization_dict)

        max_w = frame.width - 24
        max_h = frame.height - 64
        scale_ratio = min(max_w / avatar_surface.get_width(), max_h / avatar_surface.get_height())
        scaled_size = (
            max(1, int(avatar_surface.get_width() * scale_ratio)),
            max(1, int(avatar_surface.get_height() * scale_ratio)),
        )
        avatar_scaled = pygame.transform.smoothscale(avatar_surface, scaled_size)
        avatar_rect = avatar_scaled.get_rect(center=(x, y + 16))
        screen.blit(avatar_scaled, avatar_rect)

        preview_text = self.small_font.render("Apercu en direct", True, (240, 248, 255))
        screen.blit(preview_text, (frame.x + 12, frame.y + 8))
