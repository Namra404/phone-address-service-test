from dataclasses import dataclass


@dataclass
class PhoneAlreadyExistsError(Exception):
    """Ошибка: запись с таким телефоном уже существует."""
    msg: str = "Phone already exists"

    def __str__(self) -> str:
        return self.msg


@dataclass
class PhoneNotFoundError(Exception):
    """Ошибка: запись с указанным телефоном не найдена."""
    msg: str = "Phone not found"

    def __str__(self) -> str:
        return self.msg
