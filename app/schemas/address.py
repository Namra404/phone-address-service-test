from pydantic import BaseModel, Field
from app.schemas.phone import PhoneBase


class AddressCreate(PhoneBase):
    address: str = Field(..., examples=["Москва, ул. Пушкина, д. 10"])

    model_config = {"json_schema_extra": {
        "examples": [
            {
                "phone": "8 (999) 123-45-67",
                "address": "Москва, ул. Пушкина, д. 10"
            }
        ]
    }}


class AddressUpdate(BaseModel):
    address: str = Field(..., examples=["Москва, ул. Лермонтова, д. 5"])


class AddressOut(PhoneBase):
    address: str
