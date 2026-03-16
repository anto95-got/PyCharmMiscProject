from __future__ import annotations

import pygame


class OptionSelector:
    def __init__(
        self,
        rect: pygame.Rect,
        label: str,
        options: list[str],
        font: pygame.font.Font,
        value_labels: dict[str, str] | None = None,
    ) -> None:
        if not options:
            raise ValueError("OptionSelector requires at least one option.")
        self.rect = rect
        self.label = label
        self.options = options[:]
        self.font = font
        self.index = 0
        self.value_labels = value_labels or {}

        arrow_width = 36
        self.left_rect = pygame.Rect(rect.x, rect.y, arrow_width, rect.height)
        self.right_rect = pygame.Rect(rect.right - arrow_width, rect.y, arrow_width, rect.height)

    @property
    def value(self) -> str:
        return self.options[self.index]

    def set_options(self, options: list[str], default_value: str | None = None) -> None:
        if not options:
            raise ValueError("OptionSelector requires at least one option.")
        self.options = options[:]
        if default_value is None:
            self.index = 0
            return
        self.set_value(default_value)

    def set_value(self, value: str) -> None:
        if value in self.options:
            self.index = self.options.index(value)

    def _display_value(self) -> str:
        return self.value_labels.get(self.value, self.value)

    def handle_event(self, event: pygame.event.Event) -> bool:
        if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
            if self.left_rect.collidepoint(event.pos):
                self.index = (self.index - 1) % len(self.options)
                return True
            if self.right_rect.collidepoint(event.pos):
                self.index = (self.index + 1) % len(self.options)
                return True
        return False

    def draw(self, screen: pygame.Surface) -> None:
        pygame.draw.rect(screen, (13, 28, 48), self.rect, border_radius=8)
        pygame.draw.rect(screen, (174, 212, 249), self.rect, width=2, border_radius=8)

        pygame.draw.rect(screen, (31, 60, 96), self.left_rect, border_radius=8)
        pygame.draw.rect(screen, (31, 60, 96), self.right_rect, border_radius=8)

        left = self.font.render("<", True, (245, 250, 255))
        right = self.font.render(">", True, (245, 250, 255))
        screen.blit(left, left.get_rect(center=self.left_rect.center))
        screen.blit(right, right.get_rect(center=self.right_rect.center))

        text = self.font.render(f"{self.label}: {self._display_value()}", True, (245, 250, 255))
        text_rect = text.get_rect(center=self.rect.center)
        screen.blit(text, text_rect)
