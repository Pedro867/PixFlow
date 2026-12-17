from pydantic import field_validator
from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    ENVIRONMENT: str = "development"

    # Limites de requisição (formato "N/minute", "N/hour"...), contados por IP.
    RATE_LIMIT_CREATE: str = "10/minute"
    RATE_LIMIT_READ: str = "60/minute"
    # Teto de criações somando todos os visitantes: protege o banco mesmo se o IP for falsificado.
    RATE_LIMIT_CREATE_GLOBAL: str = "300/hour"
    # Cabeçalho com o IP do visitante, definido por um proxy confiável (ex.: "CF-Connecting-IP").
    # Vazio: usa o endereço da conexão. Só configure se o proxy sobrescrever esse cabeçalho.
    CLIENT_IP_HEADER: str = ""

    # Dados do recebedor usados no Pix Copia e Cola e no QR Code.
    PIX_KEY: str
    PIX_MERCHANT_NAME: str
    PIX_MERCHANT_CITY: str

    @field_validator("DATABASE_URL")
    @classmethod
    def use_psycopg_driver(cls, url: str) -> str:
        """Provedores como Neon e Render entregam `postgresql://`; o projeto usa o driver psycopg."""
        for prefix in ("postgres://", "postgresql://"):
            if url.startswith(prefix):
                return "postgresql+psycopg://" + url.removeprefix(prefix)
        return url

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
