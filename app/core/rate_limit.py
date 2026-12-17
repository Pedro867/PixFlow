from fastapi import Request
from fastapi.responses import JSONResponse
from slowapi import Limiter
from slowapi.errors import RateLimitExceeded

from app.core.config import settings


def client_ip(request: Request) -> str:
    """IP do visitante, usado como chave do limite por IP.

    Por padrão é o endereço da conexão. Atrás de um proxy, esse endereço é o do proxy e todos os
    visitantes cairiam no mesmo limite; nesse caso `CLIENT_IP_HEADER` indica o cabeçalho que o
    proxy preenche. `X-Forwarded-For` não deve ser usado: o cliente consegue forjá-lo.
    """
    if settings.CLIENT_IP_HEADER:
        value = request.headers.get(settings.CLIENT_IP_HEADER, "").strip()
        if value:
            return value
    return request.client.host if request.client else "unknown"


def global_key(request: Request) -> str:
    return "global"


limiter = Limiter(key_func=client_ip)


def rate_limit_exceeded_handler(
    request: Request, exc: RateLimitExceeded
) -> JSONResponse:
    # Janela inteira do limite violado: um valor seguro (nunca menor que o necessário) para o cliente aguardar.
    retry_after = int(exc.limit.limit.get_expiry())
    return JSONResponse(
        {"detail": "Limite de requisições excedido. Tente novamente em instantes."},
        status_code=429,
        headers={"Retry-After": str(retry_after)},
    )
