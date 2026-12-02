from src.config import Settings


def test_defaults_to_local_mongodb(monkeypatch):
    monkeypatch.delenv("MONGODB_URI", raising=False)
    monkeypatch.delenv("MONGODB_DATABASE", raising=False)

    settings = Settings()

    assert settings.mongodb_uri == "mongodb://localhost:27017"
    assert settings.mongodb_database == "fastapi-template"


def test_reads_environment_variables(monkeypatch):
    monkeypatch.setenv("MONGODB_URI", "mongodb://db.example:27017")
    monkeypatch.setenv("MONGODB_DATABASE", "inventory")

    settings = Settings()

    assert settings.mongodb_uri == "mongodb://db.example:27017"
    assert settings.mongodb_database == "inventory"
