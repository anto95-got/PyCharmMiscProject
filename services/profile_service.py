from __future__ import annotations

import sqlite3

from database.customization_repository import CustomizationRepository
from database.database import Database
from database.player_repository import PlayerRepository
from entities.player import PlayerCustomization, PlayerProfile


class ProfileError(Exception):
    pass


class DuplicateUsernameError(ProfileError):
    pass


class ProfileNotFoundError(ProfileError):
    pass


class InvalidProfileDataError(ProfileError):
    pass


class ProfileService:
    def __init__(self, database: Database) -> None:
        self._database = database

    def create_profile(self, username: str, customization: PlayerCustomization) -> PlayerProfile:
        normalized_username = self._validate_username(username)
        normalized_customization = self._validate_customization(customization)

        with self._database.connect() as connection:
            player_repo = PlayerRepository(connection)
            customization_repo = CustomizationRepository(connection)

            if player_repo.get_by_username(normalized_username) is not None:
                raise DuplicateUsernameError(
                    f"Le nom de profil '{normalized_username}' existe deja."
                )

            try:
                player_id = player_repo.create(normalized_username)
            except sqlite3.IntegrityError as exc:
                raise DuplicateUsernameError(
                    f"Le nom de profil '{normalized_username}' existe deja."
                ) from exc
            customization_repo.create_for_player(
                player_id=player_id,
                top_style=normalized_customization.top_style,
                bottom_style=normalized_customization.bottom_style,
                hat_style=normalized_customization.hat_style,
                shoes_style=normalized_customization.shoes_style,
                skin_tone=normalized_customization.skin_tone,
                gender=normalized_customization.gender,
                top_color=normalized_customization.top_color,
                bottom_color=normalized_customization.bottom_color,
                hat_color=normalized_customization.hat_color,
                shoes_color=normalized_customization.shoes_color,
                hair_style=normalized_customization.hair_style,
                hair_color=normalized_customization.hair_color,
                eye_color=normalized_customization.eye_color,
            )

            return self._build_profile_or_raise(player_id, player_repo, customization_repo)

    def get_or_create_profile(self, username: str, customization: PlayerCustomization) -> PlayerProfile:
        normalized_username = self._validate_username(username)
        with self._database.connect() as connection:
            player_repo = PlayerRepository(connection)
            customization_repo = CustomizationRepository(connection)

            existing = player_repo.get_by_username(normalized_username)
            if existing is not None:
                return self._build_profile_or_raise(existing.id, player_repo, customization_repo)

        return self.create_profile(normalized_username, customization)

    def get_profile_by_username(self, username: str) -> PlayerProfile:
        normalized_username = self._validate_username(username)
        with self._database.connect() as connection:
            player_repo = PlayerRepository(connection)
            customization_repo = CustomizationRepository(connection)

            player = player_repo.get_by_username(normalized_username)
            if player is None:
                raise ProfileNotFoundError(
                    f"Profil '{normalized_username}' introuvable."
                )
            return self._build_profile_or_raise(player.id, player_repo, customization_repo)

    def get_customization_dict(self, player_id: int) -> dict[str, str]:
        with self._database.connect() as connection:
            customization_repo = CustomizationRepository(connection)
            customization = customization_repo.get_by_player_id(player_id)
            if customization is None:
                return {}
            return {
                "top_style": customization.top_style,
                "bottom_style": customization.bottom_style,
                "hat_style": customization.hat_style,
                "shoes_style": customization.shoes_style,
                "skin_tone": customization.skin_tone,
                "gender": customization.gender,
                "top_color": customization.top_color,
                "bottom_color": customization.bottom_color,
                "hat_color": customization.hat_color,
                "shoes_color": customization.shoes_color,
                "hair_style": customization.hair_style,
                "hair_color": customization.hair_color,
                "eye_color": customization.eye_color,
            }

    def list_profiles(self) -> list[PlayerProfile]:
        with self._database.connect() as connection:
            player_repo = PlayerRepository(connection)
            customization_repo = CustomizationRepository(connection)

            profiles: list[PlayerProfile] = []
            for player in player_repo.list_all():
                customization = customization_repo.get_by_player_id(player.id)
                if customization is None:
                    continue
                profiles.append(
                    PlayerProfile(
                        player_id=player.id,
                        username=player.username,
                        customization=PlayerCustomization(
                            top_style=customization.top_style,
                            bottom_style=customization.bottom_style,
                            hat_style=customization.hat_style,
                            shoes_style=customization.shoes_style,
                            skin_tone=customization.skin_tone,
                            gender=customization.gender,
                            top_color=customization.top_color,
                            bottom_color=customization.bottom_color,
                            hat_color=customization.hat_color,
                            shoes_color=customization.shoes_color,
                            hair_style=customization.hair_style,
                            hair_color=customization.hair_color,
                            eye_color=customization.eye_color,
                        ),
                        created_at=player.created_at,
                        updated_at=player.updated_at,
                    )
                )
            return profiles

    def update_customization(self, username: str, customization: PlayerCustomization) -> PlayerProfile:
        normalized_username = self._validate_username(username)
        normalized_customization = self._validate_customization(customization)

        with self._database.connect() as connection:
            player_repo = PlayerRepository(connection)
            customization_repo = CustomizationRepository(connection)

            player = player_repo.get_by_username(normalized_username)
            if player is None:
                raise ProfileNotFoundError(
                    f"Profil '{normalized_username}' introuvable."
                )

            updated = customization_repo.update_for_player(
                player_id=player.id,
                top_style=normalized_customization.top_style,
                bottom_style=normalized_customization.bottom_style,
                hat_style=normalized_customization.hat_style,
                shoes_style=normalized_customization.shoes_style,
                skin_tone=normalized_customization.skin_tone,
                gender=normalized_customization.gender,
                top_color=normalized_customization.top_color,
                bottom_color=normalized_customization.bottom_color,
                hat_color=normalized_customization.hat_color,
                shoes_color=normalized_customization.shoes_color,
                hair_style=normalized_customization.hair_style,
                hair_color=normalized_customization.hair_color,
                eye_color=normalized_customization.eye_color,
            )
            if not updated:
                raise ProfileNotFoundError(
                    f"La personnalisation de '{normalized_username}' est introuvable."
                )

            player_repo.touch_updated_at(player.id)
            return self._build_profile_or_raise(player.id, player_repo, customization_repo)

    @staticmethod
    def _validate_username(username: str) -> str:
        normalized_username = username.strip()
        if not normalized_username:
            raise InvalidProfileDataError("Le nom de profil est obligatoire.")
        if len(normalized_username) > 20:
            raise InvalidProfileDataError(
                "Le nom de profil doit contenir 20 caracteres maximum."
            )
        return normalized_username

    @staticmethod
    def _validate_customization(customization: PlayerCustomization) -> PlayerCustomization:
        values = [
            customization.top_style,
            customization.bottom_style,
            customization.hat_style,
            customization.shoes_style,
            customization.skin_tone,
            customization.gender,
            customization.top_color,
            customization.bottom_color,
            customization.hat_color,
            customization.shoes_color,
            customization.hair_style,
            customization.hair_color,
            customization.eye_color,
        ]
        if any(not value.strip() for value in values):
            raise InvalidProfileDataError(
                "Les champs de personnalisation ne peuvent pas etre vides."
            )
        return PlayerCustomization(
            top_style=customization.top_style.strip(),
            bottom_style=customization.bottom_style.strip(),
            hat_style=customization.hat_style.strip(),
            shoes_style=customization.shoes_style.strip(),
            skin_tone=customization.skin_tone.strip(),
            gender=customization.gender.strip(),
            top_color=customization.top_color.strip(),
            bottom_color=customization.bottom_color.strip(),
            hat_color=customization.hat_color.strip(),
            shoes_color=customization.shoes_color.strip(),
            hair_style=customization.hair_style.strip(),
            hair_color=customization.hair_color.strip(),
            eye_color=customization.eye_color.strip(),
        )

    @staticmethod
    def _build_profile_or_raise(
        player_id: int,
        player_repo: PlayerRepository,
        customization_repo: CustomizationRepository,
    ) -> PlayerProfile:
        player = player_repo.get_by_id(player_id)
        customization = customization_repo.get_by_player_id(player_id)
        if player is None or customization is None:
            raise sqlite3.DatabaseError(
                "Donnees de profil incoherentes dans la base."
            )

        return PlayerProfile(
            player_id=player.id,
            username=player.username,
            customization=PlayerCustomization(
                top_style=customization.top_style,
                bottom_style=customization.bottom_style,
                hat_style=customization.hat_style,
                shoes_style=customization.shoes_style,
                skin_tone=customization.skin_tone,
                gender=customization.gender,
                top_color=customization.top_color,
                bottom_color=customization.bottom_color,
                hat_color=customization.hat_color,
                shoes_color=customization.shoes_color,
                hair_style=customization.hair_style,
                hair_color=customization.hair_color,
                eye_color=customization.eye_color,
            ),
            created_at=player.created_at,
            updated_at=player.updated_at,
        )
