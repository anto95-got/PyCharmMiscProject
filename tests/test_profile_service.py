from __future__ import annotations

import tempfile
import unittest
from pathlib import Path

from database.database import Database
from entities.player import PlayerCustomization
from services.profile_service import DuplicateUsernameError, ProfileService


def _customization() -> PlayerCustomization:
    return PlayerCustomization(
        top_style="hoodie",
        bottom_style="cargo",
        hat_style="none",
        shoes_style="boots",
        skin_tone="warm_beige",
        gender="masculin",
        top_color="bleu_nuit",
        bottom_color="gris_ardoise",
        hat_color="blanc_glace",
        shoes_color="noir_charbon",
        hair_style="short",
        hair_color="dark_brown",
        eye_color="blue",
    )


class ProfileServiceTests(unittest.TestCase):
    def test_duplicate_username_is_case_insensitive(self) -> None:
        with tempfile.TemporaryDirectory() as tmpdir:
            db_path = Path(tmpdir) / "test.db"
            database = Database(db_path)
            database.initialize_schema()
            service = ProfileService(database)

            service.create_profile("Antony", _customization())

            with self.assertRaises(DuplicateUsernameError):
                service.create_profile("antony", _customization())


if __name__ == "__main__":
    unittest.main()
