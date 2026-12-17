from fastapi import APIRouter, FastAPI
from slowapi.errors import RateLimitExceeded

from app.api.routes import payments
from app.core.rate_limit import limiter, rate_limit_exceeded_handler

app = FastAPI(title="PixFlow", version="0.1.0")

app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, rate_limit_exceeded_handler)

health_router = APIRouter(tags=["Health"])


@health_router.get("/health")
def root():
    return {"status": "healthy"}


app.include_router(health_router)
app.include_router(payments.router)
