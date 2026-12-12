from enum import Enum


class MealType(str, Enum):
    RO = "RO"
    BB = "BB"
    HB = "HB"
    FB = "FB"
    AI = "AI"

    @property
    def name_ru(self) -> str:
        names = {
            MealType.RO: "Без питания",
            MealType.BB: "Завтрак",
            MealType.HB: "Полупансион",
            MealType.FB: "Полный пансион",
            MealType.AI: "Всё включено",
        }
        return names.get(self, self.value)


class AccommodationType(str, Enum):
    HOTEL = "hotel"
    HOSTEL = "hostel"
    CAMPING = "camping"
    TOURIST_RESORT = "tourist-resort"
    HOLIDAY_HOME = "holiday-home"
    SANATORIUM = "sanatorium"
    GLAMPING = "glamping"
    APARTMENT = "apartment"

    @property
    def name_ru(self) -> str:
        names = {
            AccommodationType.HOTEL: "Гостиница",
            AccommodationType.HOSTEL: "Хостел",
            AccommodationType.CAMPING: "Кемпинг",
            AccommodationType.TOURIST_RESORT: "Турбаза",
            AccommodationType.HOLIDAY_HOME: "Дом отдыха",
            AccommodationType.SANATORIUM: "Санаторий",
            AccommodationType.GLAMPING: "Глэмпинг",
            AccommodationType.APARTMENT: "Апартаменты",
        }
        return names.get(self, self.value)


class HotelRating(float, Enum):
    THREE = 3.0
    THREE_AND_HALF = 3.5
    FOUR = 4.0
    FOUR_AND_HALF = 4.5


class HotelOrder(str, Enum):
    RELEVANCE_DESC = "relevance-desc"
    RATING_DESC = "rating-desc"
    PRICE_ASC = "price-asc"
    PRICE_DESC = "price-desc"


class SettlementType(str, Enum):
    CITY = "CITY"
    VILLAGE = "VILLAGE"


class RegionType(str, Enum):
    COUNTRY = "COUNTRY"
    REGION = "REGION"
    CITY = "CITY"
    VILLAGE = "VILLAGE"
    DISTRICT = "DISTRICT"


class RefundType(str, Enum):
    FULLY_REFUNDABLE = "FULLY_REFUNDABLE"
    REFUNDABLE_WITH_PENALTY = "REFUNDABLE_WITH_PENALTY"
    NON_REFUNDABLE = "NON_REFUNDABLE"


class HotelLocation(str, Enum):
    METRO = "METRO"
    STATION = "STATION"
    OTHER = "OTHER"
