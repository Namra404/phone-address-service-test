from fastapi import APIRouter, HTTPException, status, Response, Depends

from app.core.exceptions import PhoneAlreadyExistsError, PhoneNotFoundError
from app.infrastructure.dependency import get_address_service
from app.schemas.address import AddressCreate, AddressUpdate, AddressOut
from app.schemas.phone import PhoneBase
from app.services.address import AddressService

router = APIRouter(
    prefix="/addresses",
    tags=["addresses"],
)

@router.get(
    "/{phone}",
    response_model=AddressOut,
    status_code=status.HTTP_200_OK,
    summary="Получить адрес по номеру телефона",
)
async def get_address(
    data: PhoneBase = Depends(),
    service: AddressService = Depends(get_address_service),
):
    """
    Получить адрес по номеру телефона.

    Номер валидируется и нормализуется через PhoneBase:
    допустимы форматы вроде +7999..., 8 (999) ..., +7 999 ...
    внутри всегда будет +7999...
    """
    phone = data.phone

    try:
        address = await service.get_address_by_phone(phone)
    except PhoneNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=exc.msg,
        )

    return AddressOut(phone=phone, address=address)


@router.post(
    "",
    response_model=AddressOut,
    status_code=status.HTTP_201_CREATED,
    summary="Создать новую связку телефон-адрес",
)
async def create_address_endpoint(
    payload: AddressCreate,
    response: Response,
    service: AddressService = Depends(get_address_service),
):
    """
    Создать новую связку телефон-адрес.

    Тут PhoneBase уже «встроен» в AddressCreate, так что
    payload.phone тоже уже нормализован.
    """
    try:
        await service.create_address(payload.phone, payload.address)
    except PhoneAlreadyExistsError as exc:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=exc.msg,
        )

    response.headers["Location"] = f"/addresses/{payload.phone}"
    return AddressOut(phone=payload.phone, address=payload.address)


@router.put(
    "/{phone}",
    response_model=AddressOut,
    status_code=status.HTTP_200_OK,
    summary="Обновить адрес по номеру телефона",
)
async def update_address_endpoint(
    data: PhoneBase = Depends(),
    payload: AddressUpdate = Depends(),
    service: AddressService = Depends(get_address_service),
):
    phone = data.phone

    try:
        await service.update_address(phone, payload.address)
    except PhoneNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=exc.msg,
        )

    return AddressOut(phone=phone, address=payload.address)


@router.delete(
    "/{phone}",
    status_code=status.HTTP_200_OK,
    summary="Удалить запись по номеру телефона",
)
async def delete_address_endpoint(
    data: PhoneBase = Depends(),
    service: AddressService = Depends(get_address_service),
):
    phone = data.phone

    try:
        await service.delete_address(phone)
    except PhoneNotFoundError as exc:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=exc.msg,
        )

    return Response(status_code=status.HTTP_200_OK)
