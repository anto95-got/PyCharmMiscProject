from __future__ import annotations

import pygame


class InputBox:
    def __init__(
        self,
        rect: pygame.Rect,
        font: pygame.font.Font,
        placeholder: str = "Username",
        text_color: tuple[int, int, int] = (243, 249, 255),
        placeholder_color: tuple[int, int, int] = (165, 186, 210),
        border_color: tuple[int, int, int] = (126, 174, 224),
        active_border_color: tuple[int, int, int] = (211, 232, 255),
        bg_color: tuple[int, int, int] = (16, 33, 57),
        max_length: int = 20,
    ) -> None:
        self.rect = rect
        self.font = font
        self.placeholder = placeholder
        self.text_color = text_color
        self.placeholder_color = placeholder_color
        self.border_color = border_color
        self.active_border_color = active_border_color
        self.bg_color = bg_color
        self.max_length = max_length

        self.text = ""
        self.is_active = False

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN:
            self.is_active = self.rect.collidepoint(event.pos)
            return False

        if event.type == pygame.KEYDOWN and self.is_active:
            if event.key == pygame.K_RETURN:
                return True
            if event.key == pygame.K_BACKSPACE:
                self.text = self.text[:-1]
                return False
            if event.unicode and len(self.text) < self.max_length and event.unicode.isprintable():
                self.text += event.unicode
        return False

    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, self.bg_color, self.rect, border_radius=8)
        color = self.active_border_color if self.is_active else self.border_color
        pygame.draw.rect(screen, color, self.rect, width=2, border_radius=8)

        has_text = bool(self.text.strip())
        rendered = self.font.render(
            self.text if has_text else self.placeholder,
            True,
            self.text_color if has_text else self.placeholder_color,
        )

        text_y = self.rect.y + (self.rect.height - rendered.get_height()) // 2
        screen.blit(rendered, (self.rect.x + 12, text_y))

    def get_value(self) -> str:
        return self.text.strip()

    def set_value(self, value: str) -> None:
        self.text = value[: self.max_length]

    def clear(self) -> None:
        self.text = ""
