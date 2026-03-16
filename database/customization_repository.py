from __future__ import annotations

import sqlite3
from dataclasses import dataclass


@dataclass(frozen=True, slots=True)
class CustomizationRecord:
    player_id: int
    top_style: str
    bottom_style: str
    hat_style: str
    shoes_style: str
    skin_tone: str
    gender: str
    top_color: str
    bottom_color: str
    hat_color: str
    shoes_color: str
    hair_style: str
    hair_color: str
    eye_color: str


class CustomizationRepository:
    def __init__(self, connection: sqlite3.Connection) -> None:
        self._connection = connection

    def create_for_player(
        self,
        player_id: int,
        top_style: str,
        bottom_style: str,
        hat_style: str,
        shoes_style: str,
        skin_tone: str,
        gender: str,
        top_color: str,
        bottom_color: str,
        hat_color: str,
        shoes_color: str,
        hair_style: str,
        hair_color: str,
        eye_color: str,
    ) -> None:
        cursor = self._connection.cursor()
        cursor.execute(
            """
            INSERT INTO player_customizations (
                player_id, top_style, bottom_style, hat_style, shoes_style, skin_tone,
                gender, top_color, bottom_color, hat_color, shoes_color,
                hair_style, hair_color, eye_color
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
            """,
            (
                player_id,
                top_style,
                bottom_style,
                hat_style,
                shoes_style,
                skin_tone,
                gender,
                top_color,
                bottom_color,
                hat_color,
                shoes_color,
                hair_style,
                hair_color,
                eye_color,
            ),
        )

    def get_by_player_id(self, player_id: int) -> CustomizationRecord | None:
        cursor = self._connection.cursor()
        cursor.execute(
            """
            SELECT
                player_id,
                top_style,
                bottom_style,
                hat_style,
                shoes_style,
                skin_tone,
                gender,
                top_color,
                bottom_color,
                hat_color,
                shoes_color,
                hair_style,
                hair_color,
                eye_color
            FROM player_customizations
            WHERE player_id = ?;
            """,
            (player_id,),
        )
        row = cursor.fetchone()
        if row is None:
            return None
        return CustomizationRecord(
            player_id=int(row["player_id"]),
            top_style=str(row["top_style"]),
            bottom_style=str(row["bottom_style"]),
            hat_style=str(row["hat_style"]),
            shoes_style=str(row["shoes_style"]),
            skin_tone=str(row["skin_tone"]),
            gender=str(row["gender"]),
            top_color=str(row["top_color"]),
            bottom_color=str(row["bottom_color"]),
            hat_color=str(row["hat_color"]),
            shoes_color=str(row["shoes_color"]),
            hair_style=str(row["hair_style"]),
            hair_color=str(row["hair_color"]),
            eye_color=str(row["eye_color"]),
        )

    def update_for_player(
        self,
        player_id: int,
        top_style: str,
        bottom_style: str,
        hat_style: str,
        shoes_style: str,
        skin_tone: str,
        gender: str,
        top_color: str,
        bottom_color: str,
        hat_color: str,
        shoes_color: str,
        hair_style: str,
        hair_color: str,
        eye_color: str,
    ) -> bool:
        cursor = self._connection.cursor()
        cursor.execute(
            """
            UPDATE player_customizations
            SET
                top_style = ?,
                bottom_style = ?,
                hat_style = ?,
                shoes_style = ?,
                skin_tone = ?,
                gender = ?,
                top_color = ?,
                bottom_color = ?,
                hat_color = ?,
                shoes_color = ?,
                hair_style = ?,
                hair_color = ?,
                eye_color = ?
            WHERE player_id = ?;
            """,
            (
                top_style,
                bottom_style,
                hat_style,
                shoes_style,
                skin_tone,
                gender,
                top_color,
                bottom_color,
                hat_color,
                shoes_color,
                hair_style,
                hair_color,
                eye_color,
                player_id,
            ),
        )
        return cursor.rowcount > 0
