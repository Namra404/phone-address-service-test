from __future__ import annotations

from contextlib import asynccontextmanager
from dataclasses import dataclass
from typing import AsyncIterator

import orjson
from redis.asyncio import ConnectionPool, Redis

from app.core.config import settings


@dataclass
class RedisClient:
    """
    Обёртка над redis.asyncio с пулом соединений и удобными методами.
    """
    _pool: ConnectionPool | None = None

    async def init_pool(self) -> None:
        """
        Инициализирует пул подключений к Redis.
        Вызывается при старте приложения.
        """
        self._pool = ConnectionPool(
            host=settings.redis.host,
            port=settings.redis.port,
            db=settings.redis.db,
            encoding="utf-8",
            decode_responses=True,  # get() сразу вернет str
        )

    @asynccontextmanager
    async def get_connection(self) -> AsyncIterator[Redis]:
        """
        Асинхронный контекстный менеджер для клиента Redis.
        """
        if self._pool is None:
            await self.init_pool()

        redis = Redis(connection_pool=self._pool)
        try:
            yield redis
        finally:
            await redis.aclose()

    async def close(self) -> None:
        """
        Корректно закрывает пул подключений.
        """
        if self._pool is not None:
            await self._pool.disconnect()
            self._pool = None

    # --- Базовые операции ---

    async def get(self, key: str) -> str | None:
        """
        Получить значение по ключу.
        """
        async with self.get_connection() as connection:
            value = await connection.get(key)

        if value is None:
            return None

        return value.decode() if isinstance(value, bytes) else value

    async def set(self, key: str, value: str | dict, ex: int | None = None) -> None:
        """
        Установить значение по ключу.
        Если value — dict, сериализуем в JSON через orjson.
        """

        if not ex or ex <= 0:
            ex = None

        if isinstance(value, dict):
            value = orjson.dumps(value).decode("utf-8")

        async with self.get_connection() as connection:
            await connection.set(name=key, value=value, ex=ex)

    async def bulk_set(self, mapping: dict[str, str], ex: int | None = None) -> None:
        """
        Массовая установка ключ-значение через pipeline.
        """

        if not ex or ex <= 0:
            ex = None

        async with self.get_connection() as connection:
            pipe = connection.pipeline()
            for key, value in mapping.items():
                await pipe.set(key, value, ex=ex)
            await pipe.execute()

    async def exists(self, key: str) -> bool:
        """
        Проверить существование ключа.
        """
        async with self.get_connection() as connection:
            result = await connection.exists(key)
        return bool(result)

    async def delete(self, key: str) -> int:
        """
        Удалить ключ. Возвращает количество удалённых ключей.
        """
        async with self.get_connection() as connection:
            return await connection.delete(key)


redis_client = RedisClient()
