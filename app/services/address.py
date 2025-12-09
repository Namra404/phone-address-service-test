from app.core.exceptions import PhoneAlreadyExistsError, PhoneNotFoundError
from app.infrastructure.redis_client import redis_client


class AddressService:
    """
    Сервис для работы со связками телефон-адрес.

    Сервис сам по себе статлесс: внутри только ссылки на redis-клиент и TTL.
    Его можно безопасно создавать на каждый запрос.
    """

    def __init__(self, ttl_seconds: int | None = None):
        self._redis_client = redis_client
        self._ttl_seconds = ttl_seconds

    async def get_address_by_phone(self, phone: str) -> str:
        """
        Получить адрес по номеру телефона.

        :raises PhoneNotFoundError: если запись не найдена.
        """
        address = await self._redis_client.get(phone)
        if address is None:
            raise PhoneNotFoundError()
        return address

    async def create_address(self, phone: str, address: str) -> None:
        """
        Создать новую запись.

        :raises PhoneAlreadyExistsError: если телефон уже существует.
        """
        exists = await self._redis_client.exists(phone)
        if exists:
            raise PhoneAlreadyExistsError()

        await self._redis_client.set(
            key=phone,
            value=address,
            ex=self._ttl_seconds,
        )

    async def update_address(self, phone: str, address: str) -> None:
        """
        Обновить существующую запись.

        :raises PhoneNotFoundError: если запись не найдена.
        """
        exists = await self._redis_client.exists(phone)
        if not exists:
            raise PhoneNotFoundError()

        await self._redis_client.set(
            key=phone,
            value=address,
            ex=self._ttl_seconds,
        )

    async def delete_address(self, phone: str) -> None:
        """
        Удалить запись.

        :raises PhoneNotFoundError: если записи не было.
        """
        deleted = await self._redis_client.delete(phone)
        if deleted == 0:
            raise PhoneNotFoundError()


