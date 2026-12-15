from pydantic_settings import BaseSettings, SettingsConfigDict


class Settings(BaseSettings):
    DATABASE_URL: str
    ENVIRONMENT: str = "development"

    # Dados do recebedor usados no Pix Copia e Cola e no QR Code.
    PIX_KEY: str
    PIX_MERCHANT_NAME: str
    PIX_MERCHANT_CITY: str

    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        extra="ignore",
    )


settings = Settings()
