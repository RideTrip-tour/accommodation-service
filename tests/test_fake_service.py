from unittest.mock import MagicMock

import pytest

from app.schemas.accommodation import (
    HotelDetailResponse,
    HotelShort,
    HotelsSearchResponse,
    Price,
    Region,
    TopOffer,
)
from app.services import fake_service as module
from app.services.fake_service import FakeAccommodationService
from app.utils.enums import MealType, RefundType


@pytest.fixture
def service():
    return FakeAccommodationService(MagicMock())


def test_suggest_returns_requested_counts(service):
    regions = [
        Region(geo_id=index, type="CITY", name="region", description="")
        for index in range(3)
    ]
    hotels = [
        HotelShort(hotel_id=index, name="hotel", description="") for index in range(4)
    ]
    service._generate_regions = lambda query, count=None: regions[:count]
    service._generate_hotels = lambda query, count=None: hotels[:count]

    response = service.generate_fake_suggest("query", regions_count=2, hotels_count=1)

    assert len(response.regions) == 2
    assert len(response.hotels) == 1


def test_suggest_uses_defaults_when_limits_omitted(service):
    service._generate_regions = lambda query, count=None: [
        Region(geo_id=index, type="CITY", name="region", description="")
        for index in range(count or 10)
    ]
    service._generate_hotels = lambda query, count=None: [
        HotelShort(hotel_id=index, name="hotel", description="")
        for index in range(count or 10)
    ]

    response = service.generate_fake_suggest("query")

    assert len(response.regions) == 10
    assert len(response.hotels) == 10


def test_query_matching_is_case_insensitive(service):
    assert service._matches_query("mos", "Moscow")
    assert service._matches_query("", "any text")
    assert not service._matches_query("paris", "Moscow")


def test_suggest_generators_filter_and_return_unique_ids(service):
    service.faker.city.side_effect = ["Moscow", "Omsk", "Moscow", "Moscow"]
    service.faker.random_int.side_effect = [1, 1, 2]
    service.faker.sentence.return_value = "Description"

    regions = service._generate_regions("mos", count=2)

    assert [region.name for region in regions] == ["Moscow", "Moscow"]
    assert [region.geo_id for region in regions] == [1, 2]
    assert all(region.description == "Description" for region in regions)

    service.faker.company.side_effect = [
        "Moscow Group",
        "Other",
        "Moscow Inn",
        "Moscow Inn",
    ]
    service.faker.random_int.side_effect = [1, 1, 2, 1, 1, 2]
    service.faker.text.return_value = "Hotel description"
    hotels = service._generate_hotels("mos", count=2)

    assert len(hotels) == 2
    assert len({hotel.hotel_id for hotel in hotels}) == 2
    assert all("Moscow" in hotel.name for hotel in hotels)


def test_suggest_generators_stop_after_retry_limit(service, monkeypatch):
    service.faker.city.return_value = "No match"
    service.faker.company.return_value = "No match"

    service.faker.random_int.side_effect = lambda min, max: min
    monkeypatch.setattr(module.random, "choice", lambda values: "Отель")

    assert service._generate_regions("missing", count=1) == []
    assert service.faker.city.call_count == 1000
    service.faker.city.reset_mock()
    service.faker.random_int.side_effect = None
    service.faker.random_int.return_value = 1
    assert service._generate_hotels("missing", count=1) == []
    assert service.faker.company.call_count == 1000


def test_meal_info_uses_enum_display_name(service, monkeypatch):
    monkeypatch.setattr(
        "app.services.fake_service.random.choice", lambda values: MealType.BB
    )

    meal = service._generate_meal_info()

    assert meal.id == MealType.BB
    assert meal.name == MealType.BB.name_ru


def test_cancellation_generates_rules_for_each_refund_type(service, monkeypatch):

    monkeypatch.setattr(
        "app.services.fake_service.random.choice",
        lambda values: RefundType.FULLY_REFUNDABLE,
    )
    refundable = service._generate_cancellation()
    assert len(refundable.refund_rules) == 1
    assert refundable.refund_rules[0].type == RefundType.FULLY_REFUNDABLE

    monkeypatch.setattr(
        "app.services.fake_service.random.choice",
        lambda values: RefundType.REFUNDABLE_WITH_PENALTY,
    )
    penalty = service._generate_cancellation()
    assert len(penalty.refund_rules) == 2
    assert penalty.refund_rules[0].penalty is not None
    assert penalty.refund_rules[1].type == RefundType.NON_REFUNDABLE

    monkeypatch.setattr(
        "app.services.fake_service.random.choice",
        lambda values: RefundType.NON_REFUNDABLE,
    )
    assert service._generate_cancellation().refund_rules == []


def test_offer_generation_preserves_discount_and_price_consistency(
    service, monkeypatch
):

    monkeypatch.setattr(module.random, "random", lambda: 0.99)
    monkeypatch.setattr(module.random, "choice", lambda values: values[0])
    service.faker.random_int.return_value = 10_000

    offer = service._generate_top_offer()

    assert offer.discount is not None
    assert offer.price.value == int(
        offer.discount.strikethrough_price * (1 - offer.discount.percent / 100)
    )
    assert offer.meal_type.name == offer.meal_type.id.name_ru

    monkeypatch.setattr(module.random, "random", lambda: 0.1)
    assert service._generate_top_offer().discount is None


def test_images_generation_creates_expected_count_and_sizes(service):
    images = service._generate_images(2)

    assert len(images) == 2
    assert [size.size for size in images[0].sizes] == ["XXXS", "XXL"]
    assert service._generate_images(0) == []


def test_search_hotels_returns_valid_response(service, monkeypatch):

    monkeypatch.setattr(module.random, "randint", lambda low, high: low)
    monkeypatch.setattr(module.random, "uniform", lambda low, high: 4.5)
    service.faker.company_suffix.return_value = "Group"
    service.faker.random_int.side_effect = [
        1_000_000_001,
        10,
        5,
        1_000_000_002,
        10,
        5,
    ]
    service.faker.address.return_value = "Address"
    service.faker.longitude.return_value = 37.6
    service.faker.latitude.return_value = 55.7
    service.faker.random_element.return_value = "random"

    service._generate_top_offer = lambda: TopOffer(price=Price(value=1000))
    service._generate_images = lambda count=3: []

    response = service.search_hotels("Moscow", geo_id=1, page_limit=2)

    assert isinstance(response, HotelsSearchResponse)
    assert response.complete is True
    assert len(response.hotel_snippets) == 2
    assert response.hotel_snippets[0].location.settlement.name == "Moscow"
    assert response.bbox.lower_left.lon == 37


def test_detail_generation_returns_expected_contract(service, monkeypatch):

    monkeypatch.setattr(module.random, "randint", lambda low, high: low)
    monkeypatch.setattr(module.random, "uniform", lambda low, high: 4.5)
    monkeypatch.setattr(module.random, "choice", lambda values: values[0])
    service.faker.company_suffix.return_value = "Group"
    service.faker.address.return_value = "Address"
    service.faker.longitude.return_value = 37.6
    service.faker.latitude.return_value = 55.7
    service.faker.street_name.return_value = "Main"
    service.faker.word.return_value = "red"

    response = service.get_hotel_detail("hotel-1", "Moscow")

    assert isinstance(response, HotelDetailResponse)
    assert response.hotel_id == "hotel-1"
    assert response.location.settlement.name == "Moscow"
    assert len(response.location_features) == 3
    assert len(response.amenities.groups) == 3
    assert response.ratings.rating == "4.5"
