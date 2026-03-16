from __future__ import annotations

import platform
import sys
from pathlib import Path

from core.game import Game
from core.settings import AppSettings
from database.database import Database
from services.match_service import MatchService
from services.profile_service import ProfileService


def _resolve_paths() -> tuple[Path, Path]:
    if getattr(sys, "frozen", False):
        if hasattr(sys, "_MEIPASS"):
            resources_root = Path(getattr(sys, "_MEIPASS")).resolve()
        else:
            resources_root = Path(sys.executable).resolve().parent

        if platform.system() == "Darwin":
            data_root = Path.home() / "Library" / "Application Support" / "AJANA_Ember_Duel"
        elif platform.system() == "Windows":
            data_root = Path.home() / "AppData" / "Local" / "AJANA_Ember_Duel"
        else:
            data_root = Path.home() / ".ajana_ember_duel"
        return resources_root, data_root

    project_root = Path(__file__).parent.resolve()
    return project_root, (project_root / "data")


def build_services(project_root: Path, data_root: Path) -> tuple[ProfileService, MatchService]:
    settings = AppSettings(project_root=project_root, data_root=data_root)
    settings.database_path.parent.mkdir(parents=True, exist_ok=True)
    database = Database(settings.database_path)
    database.initialize_schema()
    return ProfileService(database), MatchService(database)


def main() -> None:
    project_root, data_root = _resolve_paths()
    profile_service, match_service = build_services(project_root, data_root)
    game = Game(profile_service, match_service, project_root=project_root)
    game.run()


if __name__ == "__main__":
    main()
