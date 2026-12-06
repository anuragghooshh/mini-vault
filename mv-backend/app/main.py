from fastapi import FastAPI
from app.core.config import settings
from app.api.routes import router
from fastapi.middleware.cors import CORSMiddleware

app = FastAPI(title=settings.APP_NAME,
description="A simple file storage service",
version="0.1.0",
openapi_url="/openapi.json",
docs_url="/docs",
redoc_url="/redoc",
)
app.include_router(router)
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)
@app.get("/")
def read_root():
    return {"message": "Welcome to MiniVault App", "status": 1}