from pydantic import BaseModel, Field

from app.utils.enums import (
    HotelLocation,
    MealType,
    RefundType,
    RegionType,
    SettlementType,
)


class Region(BaseModel):
    geo_id: int
    type: RegionType
    name: str
    description: str


class HotelShort(BaseModel):
    hotel_id: int
    name: str
    description: str


class BboxPoint(BaseModel):
    lon: float
    lat: float


class Bbox(BaseModel):
    lower_left: BboxPoint
    upper_right: BboxPoint


class Settlement(BaseModel):
    type: SettlementType
    name: str


class Location(BaseModel):
    country_name: str
    settlement: Settlement
    address: str
    lon: float
    lat: float


class ImageSize(BaseModel):
    size: str
    height: int
    width: int


class HotelImage(BaseModel):
    url_template: str
    sizes: list[ImageSize]


class Price(BaseModel):
    value: int
    currency: str = "RUB"


class MealInfo(BaseModel):
    id: MealType
    name: str


def get_default_meal():
    meal_enum = MealType.RO
    return MealInfo(id=meal_enum, name=meal_enum.name_ru)


class Penalty(BaseModel):
    value: int
    currency: str = "RUB"


class RefundRule(BaseModel):
    type: RefundType
    penalty: Penalty | None = None
    starts_at: str | None = None
    ends_at: str | None = None


class Cancellation(BaseModel):
    refund_type: RefundType
    refund_rules: list[RefundRule] = []


class Discount(BaseModel):
    strikethrough_price: int
    percent: int | None = Field(default=0, ge=0, le=100)
    reason: str | None = None


class TopOffer(BaseModel):
    name: str | None = None
    price: Price
    meal_type: MealInfo = Field(default_factory=get_default_meal)
    cancellation: Cancellation | None = None
    discount: Discount | None = None
    is_corporate: bool = False


class HotelSnippet(BaseModel):
    hotel_id: str
    name: str
    location: Location
    stars: int | None = Field(default=None, ge=1, le=5)
    rating: str | None = None  # validate (from 1 to 5, one or no digit after coma)
    total_review_count: int
    total_image_count: int
    images: list[HotelImage] = []
    top_offers: list[TopOffer] = []
    landing_url: str | None = None


class CheckTime(BaseModel):
    from_time: str | None = None
    until_time: str | None = None


class MetroLine(BaseModel):
    name: str
    color: str


class Amenity(BaseModel):
    id: str
    name: str
    is_important: bool = False


class AmenityGroup(BaseModel):
    name: str
    amenities: list[Amenity]


class LocationFeature(BaseModel):
    location_type: HotelLocation
    name: str
    coordinates: BboxPoint
    distance_meters: int | None = None
    metro_line: MetroLine | None = None


class Amenities(BaseModel):
    groups: list[AmenityGroup]


class FeatureRating(BaseModel):
    name: str
    positive_percent: int


class Rating(BaseModel):
    rating: str | None = (
        None  # validate (from 1 to 5. дробное число, один знак после запятой )
    )
    teaser: str | None = None
    feature_ratings: list[FeatureRating] = []


class HotelDetailResponse(BaseModel):
    hotel_id: str
    name: str
    location: Location
    stars: int | None = Field(default=None, ge=1, le=5)
    check_in: CheckTime | None = None
    check_out: CheckTime | None = None
    total_review_count: int
    total_image_count: int
    ratings: Rating | None = None
    location_features: list[LocationFeature] = []
    amenities: Amenities | None = None


class SuggestResponse(BaseModel):
    regions: list[Region]
    hotels: list[HotelShort]


class HotelsSearchResponse(BaseModel):
    complete: bool
    hotel_snippets: list[HotelSnippet]
    next_page_token: str | None = None
    bbox: Bbox


class HotelImagesResponse(BaseModel):
    total_image_count: int
    images: list[HotelImage]
    next_page_token: str | None = None
