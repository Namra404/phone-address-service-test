from app.core.config import settings
from app.services.address import AddressService


def get_address_service() -> AddressService:
    """
    Dependency для FastAPI.

    Экземпляр сервиса создаётся на каждый запрос, но внутри он
    использует общий RedisClient с пулом соединений, поэтому
    с конкурентными запросами проблем не будет.
    """
    return AddressService(ttl_seconds=settings.redis.ttl_seconds)
