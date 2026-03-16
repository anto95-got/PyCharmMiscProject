from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class MatchHistoryRecord:
    id: int
    mode: str
    map_name: str
    player_one: str
    player_two: str
    winner: str
    loser: str
    turns: int
    created_at: datetime


class MatchHistoryRepository:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def create(
        self,
        mode: str,
        map_name: str,
        player_one: str,
        player_two: str,
        winner: str,
        loser: str,
        turns: int,
    ) -> None:
        cursor = self._connection.cursor()
        cursor.execute(
            """
            INSERT INTO match_history (
                mode, map_name, player_one, player_two, winner, loser, turns
            )
            VALUES (?, ?, ?, ?, ?, ?, ?);
            """,
            (mode, map_name, player_one, player_two, winner, loser, turns),
        )

    def list_recent(self, limit: int = 10) -> list[MatchHistoryRecord]:
        cursor = self._connection.cursor()
        cursor.execute(
            """
            SELECT
                id,
                mode,
                map_name,
                player_one,
                player_two,
                winner,
                loser,
                turns,
                created_at
            FROM match_history
            ORDER BY id DESC
            LIMIT ?;
            """,
            (max(1, limit),),
        )
        rows = cursor.fetchall()
        return [self._row_to_record(row) for row in rows]

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> MatchHistoryRecord:
        return MatchHistoryRecord(
            id=int(row["id"]),
            mode=str(row["mode"]),
            map_name=str(row["map_name"]),
            player_one=str(row["player_one"]),
            player_two=str(row["player_two"]),
            winner=str(row["winner"]),
            loser=str(row["loser"]),
            turns=int(row["turns"]),
            created_at=datetime.fromisoformat(str(row["created_at"])),
        )
