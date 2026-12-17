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

## Variáveis de ambiente

Definidas no `.env` (modelo em `.env.example`):

| Variável | Descrição |
|---|---|
| `DATABASE_URL` | Conexão com o PostgreSQL (`db` é o host dentro do Docker). Aceita `postgresql://`, como as strings de Neon e Render |
| `ENVIRONMENT` | `development` ativa o log das queries |
| `RATE_LIMIT_CREATE` | Criações por IP (padrão `10/minute`) |
| `RATE_LIMIT_READ` | Consultas por IP (padrão `60/minute`) |
| `RATE_LIMIT_CREATE_GLOBAL` | Teto de criações somando todos os IPs (padrão `300/hour`) |
| `CLIENT_IP_HEADER` | Cabeçalho com o IP do visitante, preenchido por um proxy confiável. Vazio por padrão |
| `PIX_KEY` | Chave Pix do recebedor, usada no Pix Copia e Cola e no QR Code |
| `PIX_MERCHANT_NAME` | Nome do recebedor (até 25 caracteres, sem acentos) |
| `PIX_MERCHANT_CITY` | Cidade do recebedor (até 15 caracteres, sem acentos) |

Os valores de exemplo do `.env.example` servem só para desenvolvimento: o código gerado com eles não leva a uma conta real.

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

Os limites de requisição valem também no desenvolvimento: se `10/minute` atrapalhar seus testes, aumente `RATE_LIMIT_CREATE` no `.env`.

Alterações em `app/` recarregam a API automaticamente. Após mudar dependências (`pyproject.toml` ou `uv.lock`), reconstrua com `docker compose up -d --build`.

## Produção

A API publicada roda no [Render](https://render.com) (plano gratuito) a partir do `Dockerfile`, com o PostgreSQL no [Neon](https://neon.com). O serviço está descrito em [render.yaml](../render.yaml).

- **Variáveis:** as mesmas da tabela acima, definidas no painel do Render, com `ENVIRONMENT=production` (que desliga o log das queries). O `DATABASE_URL` é a string de conexão do Neon.
- **Comando:** o padrão do `Dockerfile` aplica `alembic upgrade head` e sobe o uvicorn na porta de `$PORT`. No desenvolvimento, o `compose.yaml` troca esse comando por `uvicorn --reload`, e as migrations continuam manuais.
- **Plano gratuito:** a API dorme após 15 minutos sem requisições, e a primeira chamada seguinte leva cerca de 1 minuto.
- **API pública com limite de requisições:** não há autenticação, mas as rotas de cobrança têm limite por IP e um teto global de criações (ver [Limite de requisições](especificacao.md#limite-de-requisições)). Sem `CLIENT_IP_HEADER`, todos os visitantes compartilham o limite por IP do proxy do Render, e só o teto global os protege individualmente. Configure o cabeçalho apenas se o proxy o sobrescrever; `X-Forwarded-For` não serve, pois o cliente consegue forjá-lo.
- **Chave Pix real:** quem pagar o código gerado transfere o dinheiro para ela, mas o PixFlow não é avisado e a cobrança continua `PENDING`.
