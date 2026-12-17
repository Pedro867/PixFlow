# Especificação do PixFlow

Descreve o que está planejado para o gateway; o andamento está no [roadmap](../README.md#roadmap).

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

### Expiração de cobranças

Cada cobrança nasce com `expires_at`, calculado pelo servidor a partir de `expires_in_minutes` (padrão de 30 minutos, de 1 a 1440).

**Expiração sob demanda (implementada).** Ao consultar uma cobrança `PENDING` cujo `expires_at` já passou, o serviço muda o status para `EXPIRED` e grava a alteração no banco. Cobranças em outros estados (`PAID`, `CANCELLED`, `REFUNDED`) não são alteradas.

**Limitação.** Uma cobrança vencida que ninguém consulta continua `PENDING` no banco. Consultas em lote por status podem, por isso, devolver cobranças vencidas como pendentes.

**Decisão: a regra fica na aplicação.** Não usaremos procedures, triggers ou jobs no banco para expirar cobranças, para que a regra de negócio exista em um único lugar, versionada junto do código.

**Expiração em lote (não implementada).** Se for necessária, será código da aplicação:

- Um serviço `expire_overdue_payments()` aplica a regra: cobranças `PENDING` com `expires_at` vencido passam a `EXPIRED`.
- O repositório executa um único `UPDATE ... WHERE status = 'PENDING' AND expires_at <= now()`.
- Pode ser executada mais de uma vez ou por mais de uma instância sem efeito colateral.
- Quem dispara é decidido quando houver necessidade: no início da listagem de pagamentos, em uma tarefa agendada ou em um comando separado.

**Pontos de atenção para as próximas fases:**

- A listagem de pagamentos deve chamar a expiração em lote antes de consultar, ou filtrar também por `expires_at`.
- O `simulate-payment` deve verificar o prazo antes de marcar a cobrança como `PAID`, com a mesma regra do serviço. Do contrário, uma cobrança vencida que ninguém consultou poderia ser paga.

### Pix Copia e Cola e QR Code

Ao criar uma cobrança, a API gera e devolve as duas formas de pagamento:

| Campo | Conteúdo |
|---|---|
| `pix_copy_paste` | Código Pix Copia e Cola (BR Code estático, padrão do Banco Central, com CRC16) |
| `qr_code_base64` | Imagem PNG do QR Code em base64, pronta para `data:image/png;base64,...` |

- O código identifica a cobrança pelo `txid` (primeiros 25 caracteres do id, sem hifens) e inclui o valor apenas quando `amount` foi informado. Sem valor, o pagador o digita no app do banco.
- O recebedor (chave, nome e cidade) vem das variáveis `PIX_KEY`, `PIX_MERCHANT_NAME` e `PIX_MERCHANT_CITY`.
- Somente `pix_copy_paste` é gravado no banco, para que o código de uma cobrança não mude se a configuração mudar. O QR Code é gerado a partir dele a cada resposta.
- O código é estático: pagá-lo não confirma a cobrança sozinho. A confirmação no MVP é feita pelo `simulate-payment`.

### Limite de requisições

A API é pública e não exige autenticação, então o limite de requisições protege o banco e a API contra abuso. Ao exceder, a resposta é `429` com o cabeçalho `Retry-After` (em segundos).

| Rota | Limite padrão | Chave |
|---|---|---|
| `POST /api/v1/payments` | 10 por minuto | IP |
| `POST /api/v1/payments` | 300 por hora | Global, somando todos os IPs |
| `GET /api/v1/payments/{id}` | 60 por minuto | IP |
| `GET /health` | Sem limite | — |

- **Limite global:** é a proteção que não depende do IP. Mesmo que alguém falsifique o IP para escapar do limite individual, o total de cobranças criadas por hora continua limitado. O custo é que um abuso consegue esgotar o teto e impedir criações legítimas até a janela passar.
- **Identificação do IP:** por padrão vale o endereço da conexão. Atrás de um proxy é preciso indicar em `CLIENT_IP_HEADER` o cabeçalho que ele preenche. `X-Forwarded-For` é ignorado por ser forjável.
- **Contadores em memória:** valem para uma única instância da API e zeram quando ela reinicia. Com mais de uma instância seria preciso um armazenamento compartilhado, como o Redis (previsto nos estudos futuros).
- **Não substitui proteção de borda:** o limite na aplicação segura abuso, mas não um ataque de volume (DDoS), que precisa ser contido antes de chegar à API.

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

## Arquitetura

O projeto utilizará uma abordagem de Modular Monolith, com separação de responsabilidades inspirada em Clean Architecture.

A comunicação com instituições financeiras será abstraída por meio de uma interface de provedor de pagamento (`PaymentProvider`).

Inicialmente, será utilizado um provedor simulado (`MockPaymentProvider`), permitindo desenvolver e testar o ciclo de vida das transações sem movimentação financeira real.

A arquitetura deverá permitir a implementação futura de provedores reais sem alterar os contratos públicos da API.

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
│   │   ├── interfaces/
│   │   └── pix.py
│   ├── infrastructure/
│   │   ├── database/
│   │   │   └── models/
│   │   └── payment_providers/
│   ├── repositories/
│   ├── schemas/
│   ├── services/
│   └── main.py
├── docs/
├── migrations/
├── tests/
│   ├── integration/
│   └── unit/
├── .dockerignore
├── .env.example
├── .gitignore
├── Dockerfile
├── alembic.ini
├── compose.yaml
├── pyproject.toml
├── render.yaml
├── uv.lock
└── README.md
```
