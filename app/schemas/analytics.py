from typing import Any, Literal

from pydantic import BaseModel


class CountryIndicatorItem(BaseModel):
    iso3: str
    country_name: str
    year: int
    indicator_code: str
    indicator_name: str
    value: float
    unit: str
    frequency: Literal["annual"]
    source: str
    observation_status: str | None = None


class CountryIndicatorsData(BaseModel):
    dataset_id: str
    classification: Literal["real-world country indicators"]
    frequency: Literal["annual"]
    source_metadata: dict[str, Any]
    coverage: dict[str, Any]
    filters: dict[str, Any]
    count: int
    items: list[CountryIndicatorItem]


class AnalyticsEnvelope(BaseModel):
    success: bool
    message: str
    data: CountryIndicatorsData | dict[str, Any]


class CountryIndicatorsEnvelope(BaseModel):
    success: bool
    message: str
    data: CountryIndicatorsData
