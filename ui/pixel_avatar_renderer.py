from __future__ import annotations

from pathlib import Path
from typing import Any

import pygame


class PixelAvatarRenderer:
    def __init__(self, size: int = 256, assets_root: Path | None = None) -> None:
        self._size = size
        self._assets_root = assets_root or Path.cwd() / "assets" / "sprites" / "character"
        self._surface = pygame.Surface((size, size), pygame.SRCALPHA)

    def render(self, customization: dict[str, Any]) -> pygame.Surface:
        self._surface.fill((0, 0, 0, 0))
        if not self._render_from_assets(customization):
            self._render_procedural(customization)
        return self._surface

    def _render_from_assets(self, customization: dict[str, Any]) -> bool:
        if not self._assets_root.exists():
            return False

        top_color = self._cloth_color(str(customization.get("top_color", "bleu_nuit")))
        bottom_color = self._cloth_color(str(customization.get("bottom_color", "gris_ardoise")))
        hat_color = self._cloth_color(str(customization.get("hat_color", "blanc_glace")))
        shoes_color = self._cloth_color(str(customization.get("shoes_color", "noir_charbon")))
        hair_color = self._hair_color(str(customization.get("hair_color", "dark_brown")))

        try:
            has_layer = self._blit_layer(self._assets_root / "base_body.png")
            missing_requested_layer = False

            requested_layers = [
                ("bottom", str(customization.get("bottom_style", "")), bottom_color),
                ("top", str(customization.get("top_style", "")), top_color),
                ("shoes", str(customization.get("shoes_style", "")), shoes_color),
                ("hat", str(customization.get("hat_style", "")), hat_color),
                ("hair", str(customization.get("hair_style", "")), hair_color),
            ]
            for folder, layer_name, tint in requested_layers:
                if not layer_name or layer_name == "none":
                    continue
                rendered = self._blit_optional_layer(folder, layer_name, tint)
                has_layer |= rendered
                if not rendered:
                    missing_requested_layer = True

            # If one selected style has no matching asset, fallback to procedural mode.
            # This guarantees visible customization even with partial asset packs.
            if missing_requested_layer:
                self._surface.fill((0, 0, 0, 0))
                return False

            return has_layer
        except pygame.error:
            return False

    def _blit_optional_layer(
        self,
        folder: str,
        layer_name: str,
        tint: tuple[int, int, int] | None = None,
    ) -> bool:
        if not layer_name or layer_name == "none":
            return False
        path = self._resolve_layer_path(folder, layer_name)
        if path is None:
            return False
        return self._blit_layer(path, tint)

    def _resolve_layer_path(self, folder: str, layer_name: str) -> Path | None:
        folder_path = self._assets_root / folder
        if not folder_path.exists():
            return None

        normalized = layer_name.strip().lower()

        exact = folder_path / f"{layer_name}.png"
        if exact.exists():
            return exact

        # Accept common variants: short1.png, short_1.png, short-1.png, SHORT.PNG ...
        png_files = sorted(folder_path.glob("*.png"))
        for path in png_files:
            stem = path.stem.lower()
            if stem == normalized:
                return path
            if stem.startswith(f"{normalized}_"):
                return path
            if stem.startswith(f"{normalized}-"):
                return path
            if stem.startswith(normalized) and stem[len(normalized):].isdigit():
                return path

        return None

    def _blit_layer(self, layer_path: Path, tint: tuple[int, int, int] | None = None) -> bool:
        if not layer_path.exists():
            return False

        image = pygame.image.load(str(layer_path)).convert_alpha()
        if image.get_size() != self._surface.get_size():
            image = pygame.transform.scale(image, self._surface.get_size())

        if tint is not None:
            image = self._tint_image(image, tint)

        self._surface.blit(image, (0, 0))
        return True

    @staticmethod
    def _tint_image(surface: pygame.Surface, tint: tuple[int, int, int]) -> pygame.Surface:
        tinted = surface.copy()
        overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
        overlay.fill((*tint, 255))
        tinted.blit(overlay, (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
        return tinted

    def _render_procedural(self, customization: dict[str, Any]) -> None:
        gender = str(customization.get("gender", "masculin"))
        top_style = str(customization.get("top_style", "hoodie"))
        bottom_style = str(customization.get("bottom_style", "cargo"))
        hat_style = str(customization.get("hat_style", "none"))
        shoes_style = str(customization.get("shoes_style", "boots"))
        hair_style = str(customization.get("hair_style", "short"))

        skin_color = self._skin_color(str(customization.get("skin_tone", "warm_beige")))
        hair_color = self._hair_color(str(customization.get("hair_color", "dark_brown")))
        eye_color = self._eye_color(str(customization.get("eye_color", "blue")))
        top_color = self._cloth_color(str(customization.get("top_color", "bleu_nuit")))
        bottom_color = self._cloth_color(str(customization.get("bottom_color", "gris_ardoise")))
        hat_color = self._cloth_color(str(customization.get("hat_color", "blanc_glace")))
        shoes_color = self._cloth_color(str(customization.get("shoes_color", "noir_charbon")))

        scale = max(4, self._size // 52)
        cx = self._size // 2
        cy = int(self._size * 0.73)

        outline = (18, 24, 30)
        skin_shadow = self._shade(skin_color, -18)
        top_shadow = self._shade(top_color, -22)
        bottom_shadow = self._shade(bottom_color, -22)

        def block(gx: int, gy: int, gw: int, gh: int, color: tuple[int, int, int]) -> None:
            pygame.draw.rect(
                self._surface,
                color,
                pygame.Rect(cx + gx * scale, cy + gy * scale, gw * scale, gh * scale),
            )

        # head
        head_w = 8 if gender != "feminin" else 7
        head_x = -4 if gender != "feminin" else -3
        block(head_x, -20, head_w, 7, skin_color)
        block(head_x, -14, 1, 2, skin_shadow)
        block(head_x + head_w - 1, -14, 1, 2, skin_shadow)
        block(-1, -13, 2, 1, skin_color)
        self._draw_hair(block, hair_style, hair_color)
        block(-2, -17, 1, 1, eye_color)
        block(1, -17, 1, 1, eye_color)
        block(-1, -15, 2, 1, skin_shadow)
        block(-1, -14, 2, 1, (110, 62, 56))

        self._draw_top_by_style(block, top_style, top_color, top_shadow, gender)
        self._draw_bottom_by_style(block, bottom_style, bottom_color, bottom_shadow, skin_color, gender)
        self._draw_shoes_by_style(block, shoes_style, shoes_color)

        if hat_style != "none":
            self._draw_hat(block, hat_style, hat_color)

        pygame.draw.rect(
            self._surface,
            outline,
            pygame.Rect(
                cx - 8 * scale,
                cy - 22 * scale,
                16 * scale,
                36 * scale,
            ),
            1,
        )

    @staticmethod
    def _draw_top_by_style(
        block: Any,
        top_style: str,
        top_color: tuple[int, int, int],
        top_shadow: tuple[int, int, int],
        gender: str,
    ) -> None:
        shoulder_w = 11 if gender == "masculin" else 10
        torso_w = 8 if gender != "feminin" else 7
        torso_x = -4 if gender != "feminin" else -3

        if top_style == "armor":
            block(-6, -12, 12, 3, top_color)
            block(torso_x, -9, torso_w, 10, top_color)
            block(-7, -9, 3, 8, top_color)
            block(4, -9, 3, 8, top_color)
            block(torso_x, -5, torso_w, 1, top_shadow)
        elif top_style in {"robe", "kimono"}:
            block(-5, -12, shoulder_w, 3, top_color)
            block(torso_x, -9, torso_w, 14, top_color)
            block(-7, -9, 3, 8, top_color)
            block(4, -9, 3, 8, top_color)
            block(-1, -2, 2, 7, top_shadow)
        elif top_style == "poncho":
            block(-7, -12, 14, 4, top_color)
            block(-6, -8, 12, 3, top_color)
            block(torso_x, -5, torso_w, 6, top_color)
            block(-7, -9, 3, 8, top_color)
            block(4, -9, 3, 8, top_color)
        elif top_style == "manteau":
            block(-5, -12, shoulder_w, 3, top_color)
            block(torso_x, -9, torso_w, 13, top_color)
            block(-7, -9, 3, 8, top_color)
            block(4, -9, 3, 8, top_color)
            block(-1, -4, 2, 8, top_shadow)
        elif top_style in {"tshirt", "chemise"}:
            block(-5, -12, shoulder_w, 3, top_color)
            block(torso_x, -9, torso_w, 8, top_color)
            block(-6, -9, 2, 6, top_color)
            block(4, -9, 2, 6, top_color)
            if top_style == "chemise":
                block(-1, -9, 2, 1, (235, 235, 235))
        else:
            block(-5, -12, shoulder_w, 3, top_color)
            block(torso_x, -9, torso_w, 9, top_color)
            block(-7, -9, 3, 8, top_color)
            block(4, -9, 3, 8, top_color)

        block(-7, -1, 3, 2, (215, 175, 145))
        block(4, -1, 3, 2, (215, 175, 145))

    @staticmethod
    def _draw_bottom_by_style(
        block: Any,
        bottom_style: str,
        bottom_color: tuple[int, int, int],
        bottom_shadow: tuple[int, int, int],
        skin_color: tuple[int, int, int],
        gender: str,
    ) -> None:
        leg_gap_x = 1
        left_leg_x = -4

        if bottom_style == "short":
            block(-4, 0, 8, 2, bottom_color)
            block(left_leg_x, 2, 3, 3, skin_color)
            block(left_leg_x + 5, 2, 3, 3, skin_color)
            block(left_leg_x, 5, 3, 5, bottom_color)
            block(left_leg_x + 5, 5, 3, 5, bottom_color)
        elif bottom_style in {"skirt", "kilt"}:
            skirt_w = 10 if gender != "feminin" else 9
            skirt_x = -5 if gender != "feminin" else -4
            block(skirt_x, 0, skirt_w, 5, bottom_color)
            block(skirt_x + 1, 5, 3, 5, bottom_color)
            block(skirt_x + skirt_w - 4, 5, 3, 5, bottom_color)
        elif bottom_style == "plate":
            block(-4, 0, 8, 2, bottom_color)
            block(left_leg_x, 2, 3, 8, bottom_color)
            block(left_leg_x + 5, 2, 3, 8, bottom_color)
            block(left_leg_x, 8, 3, 2, bottom_shadow)
            block(left_leg_x + 5, 8, 3, 2, bottom_shadow)
        else:
            block(-4, 0, 8, 2, bottom_color)
            block(left_leg_x, 2, 3, 8, bottom_color)
            block(left_leg_x + 5, 2, 3, 8, bottom_color)
            block(left_leg_x, 8, 3, 2, bottom_shadow)
            block(left_leg_x + 5, 8, 3, 2, bottom_shadow)

    @staticmethod
    def _draw_shoes_by_style(block: Any, shoes_style: str, shoes_color: tuple[int, int, int]) -> None:
        if shoes_style == "heels":
            block(-4, 10, 2, 2, shoes_color)
            block(2, 10, 2, 2, shoes_color)
            block(-4, 12, 1, 1, shoes_color)
            block(3, 12, 1, 1, shoes_color)
        elif shoes_style == "sandals":
            block(-4, 10, 3, 1, shoes_color)
            block(1, 10, 3, 1, shoes_color)
        else:
            block(-4, 10, 3, 2, shoes_color)
            block(1, 10, 3, 2, shoes_color)

    @staticmethod
    def _draw_hair(block: Any, hair_style: str, hair_color: tuple[int, int, int]) -> None:
        if hair_style == "short":
            block(-3, -21, 6, 2, hair_color)
        elif hair_style == "long":
            block(-3, -21, 6, 2, hair_color)
            block(-4, -19, 2, 7, hair_color)
            block(2, -19, 2, 7, hair_color)
        elif hair_style == "ponytail":
            block(-3, -21, 6, 2, hair_color)
            block(3, -19, 2, 5, hair_color)
        elif hair_style == "braid":
            block(-3, -21, 6, 2, hair_color)
            block(-4, -19, 2, 2, hair_color)
            block(2, -19, 2, 2, hair_color)
            block(3, -17, 1, 5, hair_color)
        elif hair_style == "mohawk":
            block(-1, -23, 2, 4, hair_color)
            block(-1, -19, 2, 2, hair_color)
        elif hair_style == "curly":
            block(-4, -21, 8, 3, hair_color)
        elif hair_style == "buzz":
            block(-3, -20, 6, 1, hair_color)
        elif hair_style == "afro":
            block(-5, -23, 10, 5, hair_color)
        else:
            block(-3, -21, 6, 2, hair_color)

    @staticmethod
    def _draw_hat(block: Any, hat_style: str, hat_color: tuple[int, int, int]) -> None:
        if hat_style == "cap":
            block(-4, -22, 8, 2, hat_color)
            block(-1, -20, 4, 1, hat_color)
        elif hat_style == "helm":
            block(-5, -22, 10, 3, hat_color)
        elif hat_style == "hood":
            block(-5, -22, 10, 3, hat_color)
        elif hat_style == "crown":
            block(-4, -23, 8, 1, hat_color)
            block(-3, -24, 1, 1, hat_color)
            block(0, -24, 1, 1, hat_color)
            block(3, -24, 1, 1, hat_color)
        elif hat_style == "beanie":
            block(-4, -22, 8, 3, hat_color)
        elif hat_style == "bandana":
            block(-4, -21, 8, 2, hat_color)
        elif hat_style == "visor":
            block(-4, -22, 8, 2, hat_color)
            block(-3, -20, 6, 1, (72, 94, 125))

    @staticmethod
    def _shade(color: tuple[int, int, int], delta: int) -> tuple[int, int, int]:
        return tuple(max(0, min(255, channel + delta)) for channel in color)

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
