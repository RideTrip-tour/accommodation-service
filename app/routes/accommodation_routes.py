from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query, status

from app.routes.query_params import (
    AccommodationServiceDep,
    SearchQuery,
    SuggestQuery,
)
from app.schemas.accommodation import HotelDetailResponse, HotelImagesResponse, HotelsSearchResponse, SuggestResponse

router = APIRouter(
    prefix="/api/accommodations",
    tags=["accommodations"],
)


def raise_not_found():
    raise HTTPException(
        status_code=status.HTTP_404_NOT_FOUND,
        detail="Страница не найдена",
    )


@router.get("/suggest", response_model=SuggestResponse)
async def suggest(params: SuggestQuery, service: AccommodationServiceDep):
    return service.generate_fake_suggest(
        params.query, params.region_limit, params.hotel_limit
    )


@router.get("/search", response_model=HotelsSearchResponse)
async def search(params: SearchQuery, service: AccommodationServiceDep):
    return service.search_hotels(params.query, params.geo_id, params.page_limit)


# @router.get("/top-offers")
# async def get_top_offers(
#     params: Annotated[AccommodationTopOffersParams, Query()],
# ):
#     raise_not_found()


@router.get("/filters")
async def get_filters():
    raise_not_found()


@router.get("/{hotel_id}/images", response_model=HotelImagesResponse)
async def get_hotel_images(
    hotel_id: Annotated[str, Path(min_length=1)],
    service: AccommodationServiceDep,
    page_limit: int = Query(default=10),
    page_token: str | None = Query(default=None)
):
    return service.get_hotel_images(hotel_id, page_limit, page_token)


# @router.get("/{hotel_id}/offers")
# async def get_hotel_offers(
#     hotel_id: Annotated[str, Path(min_length=1)],
#     params: Annotated[AccommodationOffersParams, Query()],
# ):
#     raise_not_found()


# @router.get("/{hotel_id}/reviews")
# async def get_hotel_reviews(
#     hotel_id: Annotated[str, Path(min_length=1)],
#     params: Annotated[AccommodationReviewsParams, Query()],
# ):
#     raise_not_found()


@router.get("/{hotel_id}", response_model=HotelDetailResponse)
async def get_hotel(
    hotel_id: Annotated[str, Path(min_length=1)],
    service: AccommodationServiceDep,
    query: Annotated[str | None, Query()] = None,
):
    return service.get_hotel_detail(hotel_id, query)
