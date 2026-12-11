from fastapi import APIRouter

from app.routes.common import raise_not_found
from app.routes.query_params import (
    AccommodationServiceDep,
    HotelDetailQuery,
    HotelIdQuery,
    ImagesQuery,
    SearchQuery,
    SuggestQuery,
)
from app.schemas.accommodation import (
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
    return service.generate_fake_suggest(
        params.query, params.region_limit, params.hotel_limit
    )


@router.get("/search", response_model=HotelsSearchResponse)
async def search(
    params: SearchQuery,
    service: AccommodationServiceDep,
):
    return service.search_hotels(params.query, params.geo_id, params.page_limit)


@router.get("/filters")
async def get_filters():
    raise_not_found()


@router.get("/{hotel_id}/images", response_model=HotelImagesResponse)
async def get_hotel_images(
    hotel_id: HotelIdQuery,
    service: AccommodationServiceDep,
    params: ImagesQuery,
):
    return service.get_hotel_images(hotel_id, params.page_limit, params.page_token)


@router.get("/{hotel_id}", response_model=HotelDetailResponse)
async def get_hotel(
    hotel_id: HotelIdQuery,
    service: AccommodationServiceDep,
    params: HotelDetailQuery,
):
    return service.get_hotel_detail(hotel_id, params.query)
