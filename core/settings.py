from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path


@dataclass(frozen=True, slots=True)
class AppSettings:
    project_root: Path
    data_root: Path | None = None
    database_filename: str = "ajana_ember_duel.db"

    @property
    def database_path(self) -> Path:
        root = self.data_root if self.data_root is not None else (self.project_root / "data")
        return root / self.database_filename
