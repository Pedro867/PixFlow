
FROM python:3.12-slim

WORKDIR /app

# Instala o uv
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/

# Instala as dependências
COPY pyproject.toml uv.lock ./
RUN uv sync --frozen

# Copia o projeto
COPY . .

# Disponibiliza os executáveis do ambiente virtual
ENV PATH="/app/.venv/bin:$PATH"

EXPOSE 8000

# Produção: aplica as migrations e sobe a API na porta definida pela plataforma ($PORT).
# Em desenvolvimento o compose.yaml substitui este comando.
CMD ["sh", "-c", "alembic upgrade head && exec uvicorn app.main:app --host 0.0.0.0 --port ${PORT:-8000}"]
