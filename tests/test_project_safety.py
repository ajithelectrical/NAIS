from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]

def test_gitignore_excludes_secrets_and_local_market_data():
    content = (ROOT / ".gitignore").read_text(encoding="utf-8")
    for entry in (".env", "data/", "raw_data/", "*.sqlite3", "*.db", ".venv/"):
        assert entry in content

def test_env_example_contains_only_non_secret_defaults():
    content = (ROOT / ".env.example").read_text(encoding="utf-8")
    assert "NAIS_ENV=development" in content
    assert "NAIS_DATABASE_PATH=./data/nais.sqlite3" in content
    assert "API_KEY=" not in content
    assert "TOKEN=" not in content

def test_project_targets_python_312():
    content = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    assert 'requires-python = ">=3.12,<3.13"' in content
