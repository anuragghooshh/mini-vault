from fastapi import FastAPI
from app.core.config import settings
from app.api.routes import router

app = FastAPI(title=settings.APP_NAME,
description="A simple file storage service",
version="0.1.0",
openapi_url="/openapi.json",
docs_url="/docs",
redoc_url="/redoc",
)
app.include_router(router)

@app.get("/")
def read_root():
    return {"message": "Welcome to MiniVault App", "status": 1}