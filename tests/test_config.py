from pathlib import Path
from nais.config import load_settings

def test_defaults_are_safe_and_local():
    settings = load_settings({})
    assert settings.environment == "development"
    assert settings.database_path == Path("data/nais.sqlite3")
    assert settings.log_level == "INFO"

def test_environment_overrides_are_applied():
    settings = load_settings({
        "NAIS_ENV": "test",
        "NAIS_DATA_DIR": "/tmp/nais-data",
        "NAIS_DATABASE_PATH": "/tmp/nais-data/test.sqlite3",
        "NAIS_LOG_LEVEL": "debug",
    })
    assert settings.environment == "test"
    assert settings.data_dir == Path("/tmp/nais-data")
    assert settings.database_path == Path("/tmp/nais-data/test.sqlite3")
    assert settings.log_level == "DEBUG"
