from fastapi import APIRouter

from app.routes.query_params import (
    AccommodationServiceDep,
    HotelDetailQuery,
    HotelIdQuery,
    ImagesQuery,
    SearchQuery,
    SuggestQuery,
)
from app.schemas.accommodation import (
    FilterResponse,
    HotelDetailResponse,
    HotelImagesResponse,
    HotelsSearchResponse,
    SuggestResponse,
)

router = APIRouter(
    prefix="/api/accommodations",
    tags=["accommodations"],
)


@router.get("/suggest", response_model=SuggestResponse)
async def suggest(
    params: SuggestQuery,
    service: AccommodationServiceDep,
):
    """Возвращает подсказки в виде списка регионов и отелей по введенному поисковому запросу."""
    return service.generate_fake_suggest(
        params.query, params.region_limit, params.hotel_limit
    )


@router.get("/search", response_model=HotelsSearchResponse)
async def search(
    params: SearchQuery,
    service: AccommodationServiceDep,
):
    """
    Возвращает список отельных сниппетов.
    Все фильтры принимаются для совместимости с контрактом,
    но в текущей версии моков не применяются.
    Сервис вернет случайные отели, игнорируя фильтры.
    """
    return service.search_hotels(params.query, params.geo_id, params.page_limit)


@router.get("/filters", response_model=FilterResponse)
async def get_filters(service: AccommodationServiceDep):
    """Возвращает справочники для фильтров (типы питания, размещения).
    Данные формируются из внутренних Enum-справочников сервиса."""
    return service.get_filters()


@router.get("/{hotel_id}/images", response_model=HotelImagesResponse)
async def get_hotel_images(
    hotel_id: HotelIdQuery,
    service: AccommodationServiceDep,
    params: ImagesQuery,
):
    """Возвращает список изображений (фотографий) отеля по идентификатору — метаинформация об изображении и URL изображения.
    url_template моковый"""
    return service.get_hotel_images(hotel_id, params.page_limit, params.page_token)


@router.get("/{hotel_id}", response_model=HotelDetailResponse)
async def get_hotel(
    hotel_id: HotelIdQuery,
    service: AccommodationServiceDep,
    params: HotelDetailQuery,
):
    """Возвращает детальную информацию об отеле по идентификатору отеля."""
    return service.get_hotel_detail(hotel_id, params.query)
