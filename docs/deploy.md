# Deploy gratuito (Render + Neon)

A API roda no [Render](https://render.com) a partir do `Dockerfile`, e o PostgreSQL fica no [Neon](https://neon.com). O banco gratuito do próprio Render expira em 30 dias, por isso o banco fica separado. Confira os limites atuais dos planos gratuitos nas páginas dos dois serviços antes de começar.

## 1. Banco no Neon

1. Crie um projeto no Neon.
2. Copie a *connection string* (`postgresql://usuario:senha@host/banco?sslmode=require`). Não é preciso trocar o prefixo: a aplicação converte para o driver `psycopg`.

## 2. API no Render

1. Suba o repositório para o GitHub.
2. No Render, escolha **New > Blueprint** e selecione o repositório. O arquivo [render.yaml](../render.yaml) cria o serviço `pixflow-api` no plano gratuito.
3. Preencha as variáveis pedidas:

| Variável | Valor |
|---|---|
| `DATABASE_URL` | A string copiada do Neon |
| `PIX_KEY` | Chave Pix do recebedor |
| `PIX_MERCHANT_NAME` | Nome do recebedor (até 25 caracteres) |
| `PIX_MERCHANT_CITY` | Cidade do recebedor (até 15 caracteres) |

`ENVIRONMENT=production` já vem definido no `render.yaml`; com ele a API não registra as queries SQL no log.

A cada deploy o container executa `alembic upgrade head` antes de subir a API, então as migrations são aplicadas automaticamente. Se a migration falhar, o deploy falha.

Depois do deploy, a documentação interativa fica em `https://<seu-serviço>.onrender.com/docs`.

## Limitações do plano gratuito

- **A API dorme** após 15 minutos sem requisições, e a primeira chamada seguinte leva cerca de 1 minuto. O banco do Neon também pode demorar alguns segundos para acordar.
- **Sem autenticação:** qualquer pessoa com a URL consegue criar cobranças. Não divulgue o endereço enquanto isso não existir.
- **A chave Pix é de verdade:** com uma chave real, quem pagar o código gerado transfere dinheiro para ela, mas o PixFlow não é avisado e a cobrança continua `PENDING`.

## Desenvolvimento x produção

| | Desenvolvimento (`compose.yaml`) | Produção (padrão do `Dockerfile`) |
|---|---|---|
| Comando | `uvicorn --reload`, porta 8000 | `alembic upgrade head` e `uvicorn` na porta de `$PORT` |
| Migrations | Manuais | Automáticas a cada start |
| Código | Montado do disco | Copiado para a imagem |
