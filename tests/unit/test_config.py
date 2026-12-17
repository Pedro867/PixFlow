import pytest

from app.core.config import Settings


def make_settings(database_url: str) -> Settings:
    return Settings(
        _env_file=None,
        DATABASE_URL=database_url,
        PIX_KEY="chave",
        PIX_MERCHANT_NAME="NOME",
        PIX_MERCHANT_CITY="CIDADE",
    )


@pytest.mark.parametrize(
    "url",
    [
        "postgresql://u:p@host:5432/db?sslmode=require",
        "postgres://u:p@host:5432/db?sslmode=require",
        "postgresql+psycopg://u:p@host:5432/db?sslmode=require",
    ],
)
def test_database_url_uses_psycopg_driver(url):
    assert (
        make_settings(url).DATABASE_URL
        == "postgresql+psycopg://u:p@host:5432/db?sslmode=require"
    )
