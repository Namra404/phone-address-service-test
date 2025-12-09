import re
from pydantic import BaseModel, Field, field_validator

PHONE_REGEX = re.compile(
    r"""
    ^\s*
    (?:\+?7|8)             # код страны (+7, 7 или 8)
    [\s\-()]*
    (?:\d[\s\-()]*){10}    # ровно 10 цифр после кода страны
    \s*$
    """,
    re.VERBOSE,
)


class PhoneBase(BaseModel):
    phone: str = Field(..., examples=["+79991234567"])

    @field_validator("phone", mode="before")
    def validate_and_normalize_phone(cls, phone: str) -> str:
        if not isinstance(phone, str):
            raise ValueError("Поле phone должно быть строкой")

        raw = phone.strip()
        if not PHONE_REGEX.match(raw):
            raise ValueError(
                f"Некорректный формат номера: {phone}. Допустимые форматы: "
                f"+79991234567, 8 (999) 123-45-67, +7 999 123 4567"
            )

        digits = re.sub(r"\D", "", raw)

        if len(digits) != 11:
            raise ValueError("Номер должен содержать 11 цифр")

        if digits[0] in ("7", "8"):
            normalized = "+7" + digits[1:]
        else:
            raise ValueError("Номер должен начинаться с 7 или 8")

        return normalized
