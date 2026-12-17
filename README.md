# PixFlow — PIX Payment Gateway

API REST para geração e gerenciamento de cobranças PIX, desenvolvida com Python, FastAPI e PostgreSQL.

O projeto tem como objetivo disponibilizar um serviço centralizado de pagamentos PIX para aplicações próprias, abstraindo a complexidade de geração de cobranças, acompanhamento de transações e comunicação de eventos de pagamento.

O MVP usa um provedor de pagamento simulado, sem movimentação financeira real.

## Demonstração online

- API: https://pixflow-kdhw.onrender.com
- Documentação interativa (Swagger): https://pixflow-kdhw.onrender.com/docs

A demonstração roda no plano gratuito do Render:
- Ela dorme após 15 minutos sem uso, e a primeira chamada seguinte leva cerca de 1 minuto.
- As rotas de cobrança têm limite de requisições (resposta `429` ao exceder).
- É um projeto de estudo, e não deve ser usado para pagamentos reais. Pagar o código gerado não confirma a cobrança.

## Como executar

Requer Docker com o plugin Docker Compose.

```bash
cp .env.example .env
docker compose up -d --build
docker compose exec api alembic upgrade head
```

A API fica em `http://localhost:8080` e a documentação interativa em `http://localhost:8080/docs`.

## Documentação

- [Especificação](docs/especificacao.md): funcionalidades, estados da transação, limite de requisições, endpoints, banco de dados e arquitetura.
- [Desenvolvimento](docs/desenvolvimento.md): ambiente local, migrations, comandos úteis e produção.

## Stack

Python, FastAPI, Pydantic, SQLAlchemy, Alembic e PostgreSQL, com Docker para o ambiente, uv para dependências, Pytest e HTTPX para testes e Ruff para lint e formatação. Hospedagem gratuita no Render (API) e Neon (PostgreSQL).

## Roadmap

### Fase 1 — Fundação ✅ concluída
- Configuração do projeto com uv.
- Configuração do FastAPI.
- Docker e PostgreSQL.
- SQLAlchemy e Alembic.
- Organização da arquitetura.

### Fase 2 — Cobranças ✅ concluída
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
