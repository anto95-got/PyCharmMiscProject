from __future__ import annotations

from dataclasses import dataclass, field


@dataclass(slots=True)
class MatchSession:
    player_names: tuple[str, str]
    initial_matches: int = 21
    max_take: int = 3
    current_turn: int = 0
    remaining: int = field(init=False)
    turns_played: int = field(init=False, default=0)
    finished: bool = field(init=False, default=False)
    winner_index: int | None = field(init=False, default=None)
    loser_index: int | None = field(init=False, default=None)

    def __post_init__(self) -> None:
        if len(self.player_names) != 2:
            raise ValueError("MatchSession requires exactly two players.")
        if self.initial_matches <= 0:
            raise ValueError("initial_matches must be > 0.")
        if self.max_take <= 0:
            raise ValueError("max_take must be > 0.")

        self.remaining = self.initial_matches
        self.turns_played = 0
        self.finished = False
        self.winner_index = None
        self.loser_index = None

    def max_allowed_take(self) -> int:
        return min(self.max_take, self.remaining)

    def can_take(self, take: int) -> bool:
        if self.finished:
            return False
        return 1 <= take <= self.max_allowed_take()

    def apply_take(self, take: int) -> bool:
        if not self.can_take(take):
            return False

        self.remaining -= take
        self.turns_played += 1

        if self.remaining <= 0:
            self.remaining = 0
            self.finished = True
            # Misere rule: the player who takes the last match loses.
            self.winner_index = 1 - self.current_turn
            self.loser_index = self.current_turn
            return True

        self.current_turn = 1 - self.current_turn
        return True
