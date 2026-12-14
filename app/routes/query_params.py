from typing import Annotated

from fastapi import Depends, Path, Query

from app.schemas.query_params import (
    AccommodationDetailParams,
    AccommodationImagesParams,
    AccommodationOffersParams,
    AccommodationReviewsParams,
    AccommodationSearchParams,
    AccommodationSuggestParams,
    AccommodationTopOffersParams,
    BaseAccommodationFilters,
    BaseAccommodationParams,
    BaseDateParams,
    BaseGuestsParams,
    BaseLocationParams,
    BasePaginationParams,
    BaseSearchPaginationParams,
)
from app.services.fake_service import (
    FakeAccommodationService,
    get_accommodation_service,
)

AccommodationServiceDep = Annotated[
    FakeAccommodationService, Depends(get_accommodation_service)
]
SuggestQuery = Annotated[AccommodationSuggestParams, Query()]
SearchQuery = Annotated[AccommodationSearchParams, Query()]
HotelIdQuery = Annotated[str, Path(min_length=1)]
ImagesQuery = Annotated[AccommodationImagesParams, Query()]
HotelDetailQuery = Annotated[AccommodationDetailParams, Query()]

__all__ = [
    "AccommodationDetailParams",
    "AccommodationImagesParams",
    "AccommodationOffersParams",
    "AccommodationReviewsParams",
    "AccommodationSearchParams",
    "AccommodationServiceDep",
    "AccommodationSuggestParams",
    "AccommodationTopOffersParams",
    "BaseAccommodationFilters",
    "BaseAccommodationParams",
    "BaseDateParams",
    "BaseGuestsParams",
    "BaseLocationParams",
    "BasePaginationParams",
    "BaseSearchPaginationParams",
    "HotelDetailQuery",
    "HotelIdQuery",
    "ImagesQuery",
    "SearchQuery",
    "SuggestQuery",
]
