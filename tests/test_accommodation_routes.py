from unittest.mock import MagicMock

import pytest
from fastapi.testclient import TestClient

from app.schemas.accommodation import (
    Bbox,
    BboxPoint,
    FilterOption,
    FilterResponse,
    HotelDetailResponse,
    HotelImagesResponse,
    HotelsSearchResponse,
    SuggestResponse,
)
from app.services.fake_service import get_accommodation_service


@pytest.fixture
def api_client(app):
    service = MagicMock()
    app.dependency_overrides[get_accommodation_service] = lambda: service
    with TestClient(app) as client:
        yield client, service
    app.dependency_overrides.clear()


def test_suggest_endpoint_maps_params_to_service(api_client):
    client, service = api_client
    service.generate_fake_suggest.return_value = SuggestResponse(regions=[], hotels=[])

    response = client.get(
        "/api/accommodations/suggest",
        params={"query": "London", "region_limit": 4, "hotel_limit": 7},
    )

    assert response.status_code == 200
    assert response.json() == {"regions": [], "hotels": []}
    service.generate_fake_suggest.assert_called_once_with("London", 4, 7)


def test_search_endpoint_maps_query_to_service(api_client):
    client, service = api_client
    service.search_hotels.return_value = HotelsSearchResponse(
        complete=True,
        hotel_snippets=[],
        bbox=Bbox(
            lower_left=BboxPoint(lon=37, lat=55),
            upper_right=BboxPoint(lon=38, lat=56),
        ),
    )

    response = client.get(
        "/api/accommodations/search",
        params={
            "query": "London",
            "geo_id": 1,
            "checkin_date": "2027-01-01",
            "checkout_date": "2027-01-05",
            "adults": 2,
            "page_limit": 5,
        },
    )

    assert response.status_code == 200
    assert response.json()["complete"] is True
    service.search_hotels.assert_called_once_with("London", 1, 5)


def test_search_endpoint_rejects_invalid_query_params(api_client):
    client, service = api_client

    response = client.get(
        "/api/accommodations/search",
        params={
            "query": "London",
            "geo_id": 1,
            "checkin_date": "2027-01-05",
            "checkout_date": "2027-01-01",
            "adults": 0,
        },
    )

    assert response.status_code == 422
    service.search_hotels.assert_not_called()


def test_filters_endpoint_maps_service_response(api_client):
    client, service = api_client
    service.get_filters.return_value = FilterResponse(
        meal_types=[FilterOption(id="BB", name="Завтрак")],
        accommodation_types=[FilterOption(id="hotel", name="Гостиница")],
    )

    response = client.get("/api/accommodations/filters")

    assert response.status_code == 200
    assert response.json()["meal_types"][0] == {"id": "BB", "name": "Завтрак"}
    service.get_filters.assert_called_once_with()


def test_images_endpoint_maps_pagination_params(api_client):
    client, service = api_client
    service.get_hotel_images.return_value = HotelImagesResponse(
        total_image_count=1, images=[], next_page_token=None
    )

    response = client.get(
        "/api/accommodations/hotel-1/images",
        params={"page_limit": 2, "page_token": "next"},
    )

    assert response.status_code == 200
    assert response.json()["images"] == []
    service.get_hotel_images.assert_called_once_with("hotel-1", 2, "next")


def test_images_endpoint_enforces_shared_image_limit(api_client):
    client, service = api_client

    response = client.get("/api/accommodations/hotel-1/images?page_limit=21")

    assert response.status_code == 422
    service.get_hotel_images.assert_not_called()


def test_detail_endpoint_maps_optional_query(api_client):
    client, service = api_client
    service.get_hotel_detail.return_value = HotelDetailResponse(
        hotel_id="hotel-1",
        name="Hotel",
        location={
            "country_name": "UK",
            "settlement": {"type": "CITY", "name": "London"},
            "address": "Address",
            "lon": 0,
            "lat": 51,
        },
        total_review_count=0,
        total_image_count=0,
    )

    response = client.get("/api/accommodations/hotel-1", params={"query": "London"})

    assert response.status_code == 200
    assert response.json()["hotel_id"] == "hotel-1"
    service.get_hotel_detail.assert_called_once_with("hotel-1", "London")


def test_detail_endpoint_defaults_optional_query_to_none(api_client):
    client, service = api_client
    service.get_hotel_detail.return_value = HotelDetailResponse(
        hotel_id="hotel-1",
        name="Hotel",
        location={
            "country_name": "UK",
            "settlement": {"type": "CITY", "name": "London"},
            "address": "Address",
            "lon": 0,
            "lat": 51,
        },
        total_review_count=0,
        total_image_count=0,
    )

    response = client.get("/api/accommodations/hotel-1")

    assert response.status_code == 200
    service.get_hotel_detail.assert_called_once_with("hotel-1", None)
