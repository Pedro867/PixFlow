import os

# Valores mínimos para importar `app.core.config` sem depender de um `.env`.
os.environ.setdefault("DATABASE_URL", "postgresql+psycopg://u:p@localhost:5432/test")
os.environ.setdefault("PIX_KEY", "teste@example.com")
os.environ.setdefault("PIX_MERCHANT_NAME", "TESTE")
os.environ.setdefault("PIX_MERCHANT_CITY", "SAO PAULO")
