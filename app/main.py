
from fastapi import FastAPI

app = FastAPI(title="PixFlow", version="0.1.0")

@app.get("/", tags=["Root"])
def root():
    return {
        "Hello World"
    }
