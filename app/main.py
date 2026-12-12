
from fastapi import FastAPI, APIRouter

app = FastAPI(title="PixFlow", version="0.1.0")

health_router = APIRouter(tags=["Health"])

@health_router.get("/health")
def root():
    return {
        "status": "healthy"
    }

app.include_router(health_router)
