from app.config import Settings


def test_render_postgres_url_gets_psycopg_driver():
    s = Settings(database_url="postgresql://user:pw@host:5432/db")
    assert s.database_url == "postgresql+psycopg://user:pw@host:5432/db"


def test_legacy_postgres_scheme():
    s = Settings(database_url="postgres://user:pw@host/db")
    assert s.database_url.startswith("postgresql+psycopg://")


def test_empty_url_falls_back_to_sqlite():
    s = Settings(database_url="")
    assert s.database_url.startswith("sqlite")
