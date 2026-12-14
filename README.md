# PixFlow — PIX Payment Gateway

API REST para geração e gerenciamento de cobranças PIX, desenvolvida com Python, FastAPI e PostgreSQL.

O projeto tem como objetivo disponibilizar um serviço centralizado de pagamentos PIX para aplicações próprias, abstraindo a complexidade de geração de cobranças, acompanhamento de transações e comunicação de eventos de pagamento.

## Objetivos

- Disponibilizar uma API REST para criação de cobranças PIX.
- Gerar QR Codes e códigos PIX Copia e Cola.
- Suportar cobranças com valor definido e sem valor predefinido.
- Gerenciar o ciclo de vida das transações.
- Identificar a aplicação responsável por cada cobrança.
- Permitir consulta individual e listagem de pagamentos.
- Notificar aplicações consumidoras sobre alterações no status das transações.
- Permitir integração futura com diferentes provedores de pagamento.

## Funcionalidades

### Cobranças PIX

- Geração de QR Code estático.
- Geração de PIX Copia e Cola.
- Cobranças com valor definido.
- Cobranças sem valor predefinido, permitindo que o pagador informe o valor no aplicativo bancário, quando suportado pelo formato utilizado.
- Identificação única das transações.
- Identificação da aplicação de origem (`origin_application`).
- Definição de expiração.

### Gerenciamento de transações

- Criação de transações.
- Consulta de transação por identificador.
- Consulta de status.
- Listagem e histórico de transações.
- Cancelamento de cobranças pendentes.
- Registro de pagamentos confirmados.
- Controle de expiração.

### Simulação de pagamentos

O MVP contará com um mecanismo de simulação para permitir testar o ciclo completo de pagamentos sem movimentação financeira real.

Será disponibilizado um endpoint exclusivo para simular a confirmação de uma cobrança:

`POST /api/v1/payments/{id}/simulate-payment`

A simulação deverá:

1. Validar a existência da transação.
2. Verificar se a cobrança está pendente.
3. Registrar o evento de pagamento simulado.
4. Atualizar o status da transação para `PAID`.
5. Disparar as notificações configuradas para a aplicação de origem.

Esse endpoint será exclusivo do ambiente de desenvolvimento e testes, não devendo ficar disponível em produção.

### Notificações

- Webhooks para comunicação com aplicações consumidoras.
- Consulta de status por endpoint REST.
- Registro de eventos de pagamento.
- Identificação da aplicação destinatária de cada notificação.

## Ciclo de vida da transação

As transações poderão assumir os seguintes estados:

| Status | Descrição |
|---|---|
| PENDING | Aguardando pagamento |
| PAID | Pagamento confirmado |
| EXPIRED | Cobrança expirada |
| CANCELLED | Cobrança cancelada |
| REFUNDED | Pagamento devolvido |

## Arquitetura

O projeto utilizará uma abordagem de Modular Monolith, com separação de responsabilidades inspirada em Clean Architecture.

A comunicação com instituições financeiras será abstraída por meio de uma interface de provedor de pagamento (`PaymentProvider`).

Inicialmente, será utilizado um provedor simulado (`MockPaymentProvider`), permitindo desenvolver e testar o ciclo de vida das transações sem movimentação financeira real.

A arquitetura deverá permitir a implementação futura de provedores reais sem alterar os contratos públicos da API.

## Stack tecnológica

| Tecnologia | Responsabilidade |
|---|---|
| Python | Linguagem principal |
| FastAPI | API REST |
| SQLAlchemy | ORM e persistência |
| PostgreSQL | Banco de dados |
| uv | Gerenciamento de dependências |
| Alembic | Migrações |
| Pydantic | Validação de dados |
| Docker | Containerização |
| Pytest | Testes automatizados |
| HTTPX | Testes HTTP |
| Ruff | Lint e formatação |

## Estrutura planejada

```text
pixflow/
├── app/
│   ├── api/
│   │   ├── routes/
│   │   └── dependencies/
│   ├── core/
│   │   ├── config.py
│   │   └── exceptions.py
│   ├── domain/
│   │   ├── entities/
│   │   ├── enums/
│   │   └── interfaces/
│   ├── infrastructure/
│   │   ├── database/
│   │   └── payment_providers/
│   ├── repositories/
│   ├── schemas/
│   ├── services/
│   └── main.py
├── migrations/
├── tests/
│   ├── integration/
│   └── unit/
├── .env.example
├── .gitignore
├── Dockerfile
├── compose.yaml
├── pyproject.toml
├── uv.lock
└── README.md
```

## Identificação das aplicações consumidoras

O gateway poderá ser consumido por diferentes aplicações próprias.

Cada transação deverá possuir o campo `origin_application`, responsável por identificar qual aplicação originou a cobrança.

Exemplo:

```json
{
  "origin_application": "e-commerce",
  "amount": 149.90,
  "description": "Pedido #1024"
}
```

Essa identificação permitirá:

- Filtrar transações por aplicação.
- Identificar a origem de cada pagamento.
- Direcionar notificações para a aplicação responsável.
- Gerar futuramente relatórios individualizados.

O MVP não contará com cadastro ou gerenciamento de clientes e aplicações. A identificação será feita diretamente por meio do campo de origem.

## Endpoints planejados

| Método | Endpoint | Descrição |
|---|---|---|
| POST | `/api/v1/payments` | Criar cobrança |
| GET | `/api/v1/payments` | Listar transações |
| GET | `/api/v1/payments/{id}` | Consultar transação |
| GET | `/api/v1/payments/{id}/status` | Consultar status |
| POST | `/api/v1/payments/{id}/cancel` | Cancelar cobrança |
| POST | `/api/v1/payments/{id}/refund` | Solicitar devolução |
| POST | `/api/v1/payments/{id}/simulate-payment` | Simular pagamento |
| POST | `/api/v1/webhooks/provider` | Receber eventos do provedor |

Os contratos definitivos serão definidos durante a implementação.

## Banco de dados

O PostgreSQL será utilizado para persistir as transações e seus eventos.

A modelagem inicial deverá contemplar:

- **Payments:** registros principais das cobranças, incluindo valor, status e aplicação de origem.
- **Payment Events:** histórico de eventos e alterações de status.
- **Webhook Deliveries:** histórico das notificações enviadas às aplicações consumidoras.

Uma estrutura analítica baseada em tabelas fato e dimensão poderá ser adicionada futuramente para consultas e indicadores financeiros.

## Execução local

O ambiente é executado com Docker Compose, com a API e o PostgreSQL em containers separados.

### Pré-requisitos

- Docker com o plugin Docker Compose.

### Primeira execução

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

### Migrations

As migrations não são aplicadas automaticamente ao subir os containers. Execute `alembic upgrade head` sempre que houver uma nova.

| Ação | Comando |
|---|---|
| Gerar a partir dos modelos | `docker compose exec api alembic revision --autogenerate -m "descrição"` |
| Aplicar pendentes | `docker compose exec api alembic upgrade head` |
| Reverter a última | `docker compose exec api alembic downgrade -1` |
| Ver a versão atual | `docker compose exec api alembic current` |

Revise o arquivo gerado em `migrations/versions/` antes de aplicá-lo.

### Comandos úteis

| Ação | Comando |
|---|---|
| Ver logs da API | `docker compose logs -f api` |
| Parar os containers | `docker compose down` |
| Parar e **apagar os dados do banco** | `docker compose down -v` |

Alterações em `app/` recarregam a API automaticamente. Após mudar dependências (`pyproject.toml` ou `uv.lock`), reconstrua com `docker compose up -d --build`.

## Roadmap

### Fase 1 — Fundação
- Configuração do projeto com uv.
- Configuração do FastAPI.
- Docker e PostgreSQL.
- SQLAlchemy e Alembic.
- Organização da arquitetura.

### Fase 2 — Cobranças
- Modelagem das transações.
- Geração de QR Code estático.
- Geração do PIX Copia e Cola.
- Cobranças com e sem valor predefinido.
- Identificação da aplicação de origem.
- Identificação e expiração de cobranças.

### Fase 3 — Pagamentos
- Implementação do MockPaymentProvider.
- Confirmação simulada de pagamentos.
- Endpoint de simulação.
- Gerenciamento de estados.
- Consulta de transações.

### Fase 4 — Comunicação
- Implementação de webhooks.
- Consulta de status.
- Registro de eventos.
- Testes de integração.

### Fase 5 — Qualidade
- Testes unitários.
- Testes de integração.
- Documentação dos endpoints.
- CI com GitHub Actions.

### Estudos futuros — Maturidade profissional
- Integração com provedores reais de PIX.
- Avaliação de processamento assíncrono.
- Redis e filas de mensagens.
- Idempotência e resiliência.
- Autenticação e autorização.
- Segurança avançada de webhooks.
- Observabilidade e monitoramento.
- Modelo analítico com fatos e dimensões.
- Controles de segurança e requisitos regulatórios aplicáveis à operação real.

## Aviso

Este projeto é inicialmente educacional e experimental.

O provedor simulado não realiza transferências financeiras reais. A geração de QR Code estático não representa confirmação automática de pagamento.

A utilização em produção dependerá da integração com instituições ou provedores compatíveis, implementação dos controles de segurança e validação dos requisitos regulatórios aplicáveis.