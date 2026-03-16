from __future__ import annotations

import sqlite3
from dataclasses import dataclass
from datetime import datetime


@dataclass(frozen=True, slots=True)
class PlayerRecord:
    id: int
    username: str
    created_at: datetime
    updated_at: datetime


class PlayerRepository:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def create(self, username: str) -> int:
        cursor = self._connection.cursor()
        cursor.execute(
            """
            INSERT INTO players (username)
            VALUES (?);
            """,
            (username,),
        )
        return int(cursor.lastrowid)

    def get_by_username(self, username: str) -> PlayerRecord | None:
        cursor = self._connection.cursor()
        cursor.execute(
            """
            SELECT id, username, created_at, updated_at
            FROM players
            WHERE username = ? COLLATE NOCASE
            ORDER BY id ASC
            LIMIT 1;
            """,
            (username,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return self._row_to_record(row)

    def get_by_id(self, player_id: int) -> PlayerRecord | None:
        cursor = self._connection.cursor()
        cursor.execute(
            """
            SELECT id, username, created_at, updated_at
            FROM players
            WHERE id = ?;
            """,
            (player_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return self._row_to_record(row)

    def list_all(self) -> list[PlayerRecord]:
        cursor = self._connection.cursor()
        cursor.execute(
            """
            SELECT id, username, created_at, updated_at
            FROM players
            ORDER BY username COLLATE NOCASE ASC;
            """
        )
        rows = cursor.fetchall()
        return [self._row_to_record(row) for row in rows]

    def touch_updated_at(self, player_id: int) -> None:
        cursor = self._connection.cursor()
        cursor.execute(
            """
            UPDATE players
            SET updated_at = CURRENT_TIMESTAMP
            WHERE id = ?;
            """,
            (player_id,),
        )

    @staticmethod
    def _row_to_record(row: sqlite3.Row) -> PlayerRecord:
        return PlayerRecord(
            id=int(row["id"]),
            username=str(row["username"]),
            created_at=datetime.fromisoformat(str(row["created_at"])),
            updated_at=datetime.fromisoformat(str(row["updated_at"])),
        )
