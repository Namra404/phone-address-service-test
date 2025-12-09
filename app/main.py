# app/main.py
import asyncio
from contextlib import asynccontextmanager

import uvicorn
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.api.routes.address import router as address_router
from app.infrastructure.redis_client import redis_client


@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    Lifespan-хендлер вместо on_event startup/shutdown.
    Здесь инициализируем и закрываем Redis-пул.
    """
    # startup
    await redis_client.init_pool()
    try:
        yield
    finally:
        # shutdown
        await redis_client.close()


app = FastAPI(
    title="test API",
    description="API для тестового задания",
    version="0.1.0",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(address_router)

async def start_app():
    config = uvicorn.Config(
        app=app,
        host="0.0.0.0",
        port=8000,
        log_level="info",
    )
    server = uvicorn.Server(config)
    await server.serve()


if __name__ == "__main__":
    asyncio.run(start_app())
