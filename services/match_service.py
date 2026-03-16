from __future__ import annotations

import random
from dataclasses import dataclass

from database.database import Database
from database.match_history_repository import MatchHistoryRecord, MatchHistoryRepository


@dataclass(frozen=True, slots=True)
class MatchRules:
    initial_matches: int = 21
    max_take: int = 3


class MatchService:
    def __init__(self, database: Database) -> None:
        self._database = database
        self._rules = MatchRules()

    @property
    def rules(self) -> MatchRules:
        return self._rules

    def choose_bot_take(self, remaining: int) -> int:
        return random.randint(1, min(self._rules.max_take, remaining))

    def choose_ai_take(self, remaining: int, difficulty: str = "moyen") -> int:
        if difficulty == "facile":
            return self.choose_bot_take(remaining)
        if difficulty == "difficile":
            return self._optimal_take(remaining)

        # moyen: mostly optimal but still beatable
        if random.random() < 0.7:
            return self._optimal_take(remaining)
        return self.choose_bot_take(remaining)

    def _optimal_take(self, remaining: int) -> int:
        # Misere variant (last match loses):
        # target leaving 1, 5, 9... matches to the opponent.
        if remaining <= 1:
            return 1

        take = (remaining - 1) % (self._rules.max_take + 1)
        if take == 0:
            take = random.randint(1, min(self._rules.max_take, remaining))
        return max(1, min(take, min(self._rules.max_take, remaining)))

    def record_match(
        self,
        mode: str,
        map_name: str,
        player_one: str,
        player_two: str,
        winner: str,
        loser: str,
        turns: int,
    ) -> None:
        with self._database.connect() as connection:
            repository = MatchHistoryRepository(connection)
            repository.create(
                mode=mode,
                map_name=map_name,
                player_one=player_one,
                player_two=player_two,
                winner=winner,
                loser=loser,
                turns=turns,
            )
            connection.commit()

    def get_recent_matches(self, limit: int = 5) -> list[MatchHistoryRecord]:
        with self._database.connect() as connection:
            repository = MatchHistoryRepository(connection)
            return repository.list_recent(limit=limit)
