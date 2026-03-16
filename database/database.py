from __future__ import annotations

import sqlite3
from pathlib import Path


class Database:
    def __init__(self, db_path: str | Path) -> None:
        self._db_path = Path(db_path)
        self._db_path.parent.mkdir(parents=True, exist_ok=True)

    def connect(self) -> sqlite3.Connection:
        connection = sqlite3.connect(self._db_path)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON;")
        return connection

    def initialize_schema(self) -> None:
        with self.connect() as connection:
            cursor = connection.cursor()
            cursor.executescript(
                """
                CREATE TABLE IF NOT EXISTS players (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    username TEXT NOT NULL UNIQUE,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
                    updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );

                CREATE TABLE IF NOT EXISTS player_customizations (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    player_id INTEGER NOT NULL UNIQUE,
                    top_style TEXT NOT NULL DEFAULT 'hoodie',
                    bottom_style TEXT NOT NULL DEFAULT 'cargo',
                    hat_style TEXT NOT NULL DEFAULT 'none',
                    shoes_style TEXT NOT NULL DEFAULT 'boots',
                    skin_tone TEXT NOT NULL DEFAULT 'warm_beige',
                    gender TEXT NOT NULL DEFAULT 'masculin',
                    top_color TEXT NOT NULL DEFAULT 'bleu_nuit',
                    bottom_color TEXT NOT NULL DEFAULT 'gris_ardoise',
                    hat_color TEXT NOT NULL DEFAULT 'blanc_glace',
                    shoes_color TEXT NOT NULL DEFAULT 'noir_charbon',
                    hair_style TEXT NOT NULL DEFAULT 'short',
                    hair_color TEXT NOT NULL DEFAULT 'dark_brown',
                    eye_color TEXT NOT NULL DEFAULT 'blue',
                    FOREIGN KEY (player_id) REFERENCES players (id) ON DELETE CASCADE
                );

                CREATE TABLE IF NOT EXISTS match_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    mode TEXT NOT NULL,
                    map_name TEXT NOT NULL,
                    player_one TEXT NOT NULL,
                    player_two TEXT NOT NULL,
                    winner TEXT NOT NULL,
                    loser TEXT NOT NULL,
                    turns INTEGER NOT NULL,
                    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
                );
                """
            )
            self._enforce_case_insensitive_username_uniqueness(cursor)
            self._migrate_customization_table(cursor)
            connection.commit()

    @staticmethod
    def _enforce_case_insensitive_username_uniqueness(cursor: sqlite3.Cursor) -> None:
        cursor.execute("UPDATE players SET username = TRIM(username);")

        # Keep the most recent profile when duplicates differ only by case
        # so latest customization is preserved (e.g. Antony/antony).
        cursor.execute(
            """
            SELECT LOWER(username) AS normalized_name, MAX(id) AS keep_id
            FROM players
            GROUP BY LOWER(username)
            HAVING COUNT(*) > 1;
            """
        )
        duplicates = cursor.fetchall()
        for row in duplicates:
            cursor.execute(
                """
                DELETE FROM players
                WHERE LOWER(username) = ? AND id <> ?;
                """,
                (str(row["normalized_name"]), int(row["keep_id"])),
            )

        cursor.execute(
            """
            CREATE UNIQUE INDEX IF NOT EXISTS idx_players_username_nocase
            ON players(LOWER(username));
            """
        )

    @staticmethod
    def _migrate_customization_table(cursor: sqlite3.Cursor) -> None:
        cursor.execute("PRAGMA table_info(player_customizations);")
        existing_columns = {row[1] for row in cursor.fetchall()}
        expected = {
            "top_style": "TEXT NOT NULL DEFAULT 'hoodie'",
            "bottom_style": "TEXT NOT NULL DEFAULT 'cargo'",
            "hat_style": "TEXT NOT NULL DEFAULT 'none'",
            "shoes_style": "TEXT NOT NULL DEFAULT 'boots'",
            "skin_tone": "TEXT NOT NULL DEFAULT 'warm_beige'",
            "gender": "TEXT NOT NULL DEFAULT 'masculin'",
            "top_color": "TEXT NOT NULL DEFAULT 'bleu_nuit'",
            "bottom_color": "TEXT NOT NULL DEFAULT 'gris_ardoise'",
            "hat_color": "TEXT NOT NULL DEFAULT 'blanc_glace'",
            "shoes_color": "TEXT NOT NULL DEFAULT 'noir_charbon'",
            "hair_style": "TEXT NOT NULL DEFAULT 'short'",
            "hair_color": "TEXT NOT NULL DEFAULT 'dark_brown'",
            "eye_color": "TEXT NOT NULL DEFAULT 'blue'",
        }
        for column, definition in expected.items():
            if column not in existing_columns:
                cursor.execute(
                    f"ALTER TABLE player_customizations ADD COLUMN {column} {definition};"
                )
