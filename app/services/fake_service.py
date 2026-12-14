import random
from typing import Annotated

from faker import Faker
from fastapi import Depends

from app.schemas.accommodation import (
    Amenities,
    Amenity,
    AmenityGroup,
    Bbox,
    BboxPoint,
    Cancellation,
    CheckTime,
    Discount,
    FeatureRating,
    FilterOption,
    FilterResponse,
    HotelDetailResponse,
    HotelImage,
    HotelImagesResponse,
    HotelShort,
    HotelSnippet,
    HotelsSearchResponse,
    ImageSize,
    Location,
    LocationFeature,
    MealInfo,
    MetroLine,
    Penalty,
    Price,
    Rating,
    RefundRule,
    Region,
    Settlement,
    SuggestResponse,
    TopOffer,
)
from app.utils.enums import (
    AccommodationType,
    HotelLocation,
    MealType,
    RefundType,
    RegionType,
    SettlementType,
)


class FakeAccommodationService:
    def __init__(self, faker: Faker):
        self.faker = faker

    @staticmethod
    def _matches_query(query: str, text: str) -> bool:
        return not query or query.casefold() in text.casefold()

    def _generate_regions(self, query: str, count: int | None = None) -> list[Region]:
        actual_count = 10 if count is None else count
        regions: list[Region] = []
        used_geo_ids: set[int] = set()

        attempt = 0
        max_attempts = 1000

        while len(regions) < actual_count and attempt < max_attempts:
            attempt += 1

            city_name = self.faker.city()

            if not self._matches_query(query, city_name):
                continue

            geo_id = self.faker.random_int(min=1, max=10_000)
            if geo_id in used_geo_ids:
                continue
            used_geo_ids.add(geo_id)

            regions.append(
                Region(
                    geo_id=geo_id,
                    type=random.choice(list(RegionType)),
                    name=city_name,
                    description=self.faker.sentence(nb_words=10),
                )
            )
        return regions

    def _generate_hotels(
        self, query: str, count: int | None = None
    ) -> list[HotelShort]:
        actual_count = 10 if count is None else count
        hotels: list[HotelShort] = []
        used_hotel_ids: set[int] = set()

        attempt = 0
        max_attempts = 1000

        while len(hotels) < actual_count and attempt < max_attempts:
            attempt += 1

            prefix = random.choice(["Отель", "Гостиница", "Хостел", "Апарт-отель"])
            company_name = self.faker.company()
            hotel_name = f"{prefix} «{company_name}»"

            if not self._matches_query(query, hotel_name):
                continue

            hotel_id = self.faker.random_int(min=1, max=100_000)
            if hotel_id in used_hotel_ids:
                continue
            used_hotel_ids.add(hotel_id)

            hotels.append(
                HotelShort(
                    hotel_id=hotel_id,
                    name=hotel_name,
                    description=self.faker.text(max_nb_chars=200),
                )
            )
        return hotels

    def generate_fake_suggest(
        self,
        query: str,
        regions_count: int | None = None,
        hotels_count: int | None = None,
    ) -> SuggestResponse:
        return SuggestResponse(
            regions=self._generate_regions(query, regions_count),
            hotels=self._generate_hotels(query, hotels_count),
        )

    def _generate_meal_info(self) -> MealInfo:
        meal = random.choice(list(MealType))
        return MealInfo(id=meal, name=meal.name_ru)

    def _generate_cancellation(self) -> Cancellation:
        refund_type = random.choice(list(RefundType))
        rules = []

        if refund_type == RefundType.FULLY_REFUNDABLE:
            rules.append(
                RefundRule(
                    type=RefundType.FULLY_REFUNDABLE, ends_at="2026-01-01T12:00:00Z"
                )
            )
        elif refund_type == RefundType.REFUNDABLE_WITH_PENALTY:
            rules.append(
                RefundRule(
                    type=RefundType.REFUNDABLE_WITH_PENALTY,
                    penalty=Penalty(value=self.faker.random_int(500, 5000)),
                    starts_at="2026-01-01T12:00:00Z",
                    ends_at="2026-01-05T12:00:00Z",
                )
            )
            rules.append(
                RefundRule(
                    type=RefundType.NON_REFUNDABLE, starts_at="2026-01-05T12:00:00Z"
                )
            )

        return Cancellation(refund_type=refund_type, refund_rules=rules)

    def _generate_top_offer(self) -> TopOffer:
        base_price = self.faker.random_int(2000, 50000)
        has_discount = random.random() > 0.7

        discount = None
        if has_discount:
            discount_percent = random.choice([10, 15, 20, 30])
            discount = Discount(
                strikethrough_price=base_price,
                percent=discount_percent,
                reason=random.choice(
                    ["Летнее предложение", "Раннее бронирование", "Черная пятница"]
                ),
            )
            base_price = int(base_price * (1 - discount_percent / 100))

        return TopOffer(
            name=random.choice(
                ["Стандартный номер", "Делюкс", "Люкс", "Двухместный с видом на море"]
            ),
            price=Price(value=base_price),
            meal_type=self._generate_meal_info(),
            cancellation=self._generate_cancellation(),
            discount=discount,
            is_corporate=random.choice([True, False]),
        )

    def _generate_images(self, count: int = 3) -> list[HotelImage]:
        return [
            HotelImage(
                url_template="https://avatars.mds.yandex.net/get-altay/200322/2a0000015b0b6a243dc584f534df710b4480/%s",
                sizes=[
                    ImageSize(size="XXXS", height=29, width=50),
                    ImageSize(size="XXL", height=640, width=1024),
                ],
            )
            for _ in range(count)
        ]

    def _generate_hotel_identity(self, query: str | None) -> tuple[str, str]:
        city_name = query.capitalize() if query else self.faker.city()
        hotel_name = (
            f"{random.choice(['Отель', 'Гостиница', 'Курорт'])} "
            f"{city_name} {self.faker.company_suffix()}"
        )
        return city_name, hotel_name

    def _generate_location(self, city_name: str) -> Location:
        return Location(
            country_name="Россия",
            settlement=Settlement(type=SettlementType.CITY, name=city_name),
            address=self.faker.address(),
            lon=float(self.faker.longitude()),
            lat=float(self.faker.latitude()),
        )

    def search_hotels(
        self, query: str | None, geo_id: int | None, page_limit: int = 10
    ) -> HotelsSearchResponse:
        snippets = []

        for i in range(page_limit):
            city_name, hotel_name = self._generate_hotel_identity(query)

            stars = random.randint(1, 5)
            rating = round(random.uniform(3.0, 5.0), 1)

            snippet = HotelSnippet(
                hotel_id=str(self.faker.random_int(min=1000000000, max=9999999999)),
                name=hotel_name,
                location=self._generate_location(city_name),
                stars=stars,
                rating=str(rating),
                total_review_count=self.faker.random_int(10, 5000),
                total_image_count=self.faker.random_int(5, 100),
                images=self._generate_images(),
                top_offers=[
                    self._generate_top_offer() for _ in range(random.randint(1, 3))
                ],
                landing_url=f"https://travel.yandex.ru/hotels/{city_name.lower()}/{i}?checkin_date=2026-01-01",
            )
            snippets.append(snippet)

        bbox = Bbox(
            lower_left=BboxPoint(lat=55.0, lon=37.0),
            upper_right=BboxPoint(lat=56.0, lon=38.0),
        )

        return HotelsSearchResponse(
            complete=True,
            hotel_snippets=snippets,
            next_page_token=str(random.randint(10, 50)) if page_limit < 20 else None,
            bbox=bbox,
        )

    def get_hotel_detail(
        self, hotel_id: str, query: str | None = ""
    ) -> HotelDetailResponse:
        city_name, hotel_name = self._generate_hotel_identity(query)
        location = self._generate_location(city_name)

        ratings = Rating(
            rating=str(round(random.uniform(3.0, 5.0), 1)),
            teaser=random.choice(
                [
                    "100% гостей понравилось питание",
                    "Отличное расположение",
                    "Чистые номера",
                ]
            ),
            feature_ratings=[
                FeatureRating(name="Питание", positive_percent=random.randint(70, 100)),
                FeatureRating(name="Чистота", positive_percent=random.randint(70, 100)),
                FeatureRating(
                    name="Расположение", positive_percent=random.randint(70, 100)
                ),
            ],
        )

        location_features = [
            LocationFeature(
                location_type=HotelLocation.METRO,
                name=self.faker.street_name(),
                coordinates=BboxPoint(
                    lon=float(self.faker.longitude()), lat=float(self.faker.latitude())
                ),
                distance_meters=random.randint(100, 1500),
                metro_line=MetroLine(
                    name=f"{self.faker.word().capitalize()} линия", color="#ff0000"
                ),
            ),
            LocationFeature(
                location_type=HotelLocation.STATION,
                name=f"ост. «{self.faker.street_name()}»",
                coordinates=BboxPoint(
                    lon=float(self.faker.longitude()), lat=float(self.faker.latitude())
                ),
                distance_meters=random.randint(50, 500),
            ),
            LocationFeature(
                location_type=HotelLocation.OTHER,
                coordinates=BboxPoint(
                    lon=float(self.faker.longitude()), lat=float(self.faker.latitude())
                ),
                name=f"{round(random.uniform(0.5, 5.0), 1)} км до центра",
            ),
        ]

        amenities = Amenities(
            groups=[
                AmenityGroup(
                    name="Интернет",
                    amenities=[
                        Amenity(id="wi_fi", name="Бесплатный Wi-Fi", is_important=True)
                    ],
                ),
                AmenityGroup(
                    name="Питание",
                    amenities=[
                        Amenity(id="restaurant", name="Ресторан", is_important=False),
                        Amenity(id="bar", name="Бар", is_important=False),
                    ],
                ),
                AmenityGroup(
                    name="Спорт и отдых",
                    amenities=[
                        Amenity(id="pool", name="Бассейн", is_important=True),
                        Amenity(id="gym", name="Тренажерный зал", is_important=False),
                    ],
                ),
            ]
        )

        return HotelDetailResponse(
            hotel_id=hotel_id,
            name=hotel_name,
            location=location,
            stars=random.randint(1, 5),
            check_in=CheckTime(from_time="14:00", until_time=None),
            check_out=CheckTime(from_time=None, until_time="12:00"),
            total_review_count=self.faker.random_int(10, 5000),
            total_image_count=self.faker.random_int(5, 100),
            ratings=ratings,
            location_features=location_features,
            amenities=amenities,
        )

    def get_hotel_images(
        self,
        hotel_id: str,
        page_limit: int = 10,
        page_token: str | None = None,
    ) -> HotelImagesResponse:
        total_count = random.randint(20, 500)
        images = self._generate_images(page_limit)
        next_token = str(random.randint(10, 50)) if page_limit < total_count else None

        return HotelImagesResponse(
            total_image_count=total_count, images=images, next_page_token=next_token
        )

    def get_filters(self) -> FilterResponse:
        meal_types = [
            FilterOption(id=meal.value, name=meal.name_ru) for meal in MealType
        ]
        accommodation_types = [
            FilterOption(id=accom.value, name=accom.name_ru)
            for accom in AccommodationType
        ]
        return FilterResponse(
            meal_types=meal_types, accommodation_types=accommodation_types
        )


def get_faker() -> Faker:
    return Faker("ru_RU")


def get_accommodation_service(
    faker: Annotated[Faker, Depends(get_faker)],
) -> FakeAccommodationService:
    return FakeAccommodationService(faker)
