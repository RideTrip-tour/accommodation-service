from re import fullmatch

from pydantic import Field, model_validator

from app.schemas.constants import (
    DEFAULT_IMAGES_LIMIT,
    MAX_IMAGES_LIMIT,
    MAX_LENGTH,
    MIN_IMAGES_LIMIT,
)
from app.schemas.query_params.base import (
    BaseAccommodationFilters,
    BaseAccommodationParams,
    BaseDateParams,
    BaseGuestsParams,
    BaseLocationParams,
    BasePaginationParams,
    BaseSearchPaginationParams,
)
from app.utils.enums import HotelOrder


class AccommodationSearchParams(
    BaseLocationParams,
    BaseDateParams,
    BaseSearchPaginationParams,
    BaseAccommodationFilters,
    BaseGuestsParams,
):
    query: str = Field(min_length=1, max_length=MAX_LENGTH)

    bbox: str | None = None
    order_by: HotelOrder = HotelOrder.RELEVANCE_DESC
    hotel_id: str | None = Field(default=None, min_length=1)

    images_limit: int = Field(
        default=DEFAULT_IMAGES_LIMIT,
        ge=MIN_IMAGES_LIMIT,
        le=MAX_IMAGES_LIMIT,
    )

    @model_validator(mode="after")
    def validate_bbox(self):
        if self.bbox is None:
            return self

        pattern = (
            r"^-?\d+(?:\.\d+)?,-?\d+(?:\.\d+)?"
            r"~-?\d+(?:\.\d+)?,-?\d+(?:\.\d+)?$"
        )
        if fullmatch(pattern, self.bbox) is None:
            raise ValueError("bbox must have format minLon,minLat~maxLon,maxLat")

        min_lon, min_lat, max_lon, max_lat = (
            float(value) for pair in self.bbox.split("~") for value in pair.split(",")
        )
        if not (
            -180 <= min_lon <= 180
            and -180 <= max_lon <= 180
            and -90 <= min_lat <= 90
            and -90 <= max_lat <= 90
        ):
            raise ValueError("bbox coordinates are out of range")
        if min_lon > max_lon or min_lat > max_lat:
            raise ValueError("bbox minimum coordinates cannot exceed maximum")
        return self


class AccommodationSuggestParams(BaseAccommodationParams):
    query: str = Field(min_length=1, max_length=MAX_LENGTH)
    region_limit: int | None = Field(default=None, ge=0, le=25)
    hotel_limit: int | None = Field(default=None, ge=0, le=25)


class AccommodationOffersParams(BaseDateParams, BaseGuestsParams):
    pass


class AccommodationReviewsParams(BasePaginationParams):
    pass


class AccommodationTopOffersParams(BaseDateParams, BasePaginationParams):
    hotel_ids: list[str] = Field(min_length=1)


class AccommodationImagesParams(BaseSearchPaginationParams):
    page_limit: int = Field(
        default=DEFAULT_IMAGES_LIMIT,
        ge=MIN_IMAGES_LIMIT,
        le=MAX_IMAGES_LIMIT,
    )


class AccommodationDetailParams(BaseAccommodationParams):
    query: str | None = None
