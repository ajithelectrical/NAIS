"""Safe, dependency-free configuration loading."""
from __future__ import annotations
import os
from dataclasses import dataclass
from pathlib import Path

@dataclass(frozen=True, slots=True)
class Settings:
    environment: str
    data_dir: Path
    database_path: Path
    log_level: str

def load_settings(environ: dict[str, str] | None = None) -> Settings:
    """Load non-secret settings; credentials belong in a secret store."""
    env = os.environ if environ is None else environ
    data_dir = Path(env.get("NAIS_DATA_DIR", "./data")).expanduser()
    database_path = Path(env.get("NAIS_DATABASE_PATH", str(data_dir / "nais.sqlite3"))).expanduser()
    return Settings(
        environment=env.get("NAIS_ENV", "development"),
        data_dir=data_dir,
        database_path=database_path,
        log_level=env.get("NAIS_LOG_LEVEL", "INFO").upper(),
    )
