# Desenvolvimento

O ambiente é executado com Docker Compose, com a API e o PostgreSQL em containers separados.

## Pré-requisitos

- Docker com o plugin Docker Compose.

O container da API roda com o usuário `1000:1000`, para que os arquivos gerados por ele (como migrations) pertençam a você. Se `id -u` ou `id -g` retornarem outro valor, defina `HOST_UID` e `HOST_GID` no `.env`.

## Primeira execução

1. Crie o arquivo de ambiente:

   ```bash
   cp .env.example .env
   ```

2. Construa e suba os containers:

   ```bash
   docker compose up -d --build
   ```

3. Aplique as migrations:

   ```bash
   docker compose exec api alembic upgrade head
   ```

A API estará disponível em `http://localhost:8080`, com a documentação interativa em `http://localhost:8080/docs` e a verificação de saúde em `http://localhost:8080/health`.

## Migrations

As migrations não são aplicadas automaticamente ao subir os containers. Execute `alembic upgrade head` sempre que houver uma nova.

| Ação | Comando |
|---|---|
| Gerar a partir dos modelos | `docker compose exec api alembic revision --autogenerate -m "descrição"` |
| Aplicar pendentes | `docker compose exec api alembic upgrade head` |
| Reverter a última | `docker compose exec api alembic downgrade -1` |
| Ver a versão atual | `docker compose exec api alembic current` |

Revise o arquivo gerado em `migrations/versions/` antes de aplicá-lo.

## Comandos úteis

| Ação | Comando |
|---|---|
| Ver logs da API | `docker compose logs -f api` |
| Parar os containers | `docker compose down` |
| Parar e **apagar os dados do banco** | `docker compose down -v` |

Alterações em `app/` recarregam a API automaticamente. Após mudar dependências (`pyproject.toml` ou `uv.lock`), reconstrua com `docker compose up -d --build`.
