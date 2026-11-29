from typing import Any, Generic, Literal, TypeVar

from pydantic import BaseModel, ConfigDict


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


T = TypeVar("T")


class TypedEnvelope(BaseModel, Generic[T]):
    success: bool
    message: str
    data: T


class SyntheticObservation(BaseModel):
    model_config = ConfigDict(extra="allow")
    system_id: int
    system_name: str
    country_name: str
    iso3: str | None = None
    year: int
    quarter: int
    year_quarter: str
    pandemic_phase: str
    icu_occupancy_pct: float
    ed_4hr_pct: float
    elective_wait_weeks: float
    beds_per_1000: float
    health_spend_per_capita_usd: float
    respiratory_illness_pct: float
    excess_mortality_per_100k: float
    avg_length_of_stay_days: float
    readmission_30d_pct: float
    population_millions: float


class SyntheticObservationsData(BaseModel):
    dataset_id: str
    classification: Literal["synthetic"]
    frequency: Literal["quarterly"]
    source_metadata: dict[str, Any]
    coverage: dict[str, Any]
    filters: dict[str, Any]
    total: int
    page: int
    page_size: int
    items: list[SyntheticObservation]


class CountryComparisonItem(BaseModel):
    model_config = ConfigDict(extra="allow")
    country_name: str
    strain_score: float
    recovery_share: float
    recovery_status: str
    efficiency_residual: float


class CountryComparisonData(BaseModel):
    dataset_id: str
    classification: Literal["synthetic"]
    frequency: str
    source_metadata: dict[str, Any]
    definitions: dict[str, str]
    items: list[CountryComparisonItem]
    count: int


class DecisionSupportData(BaseModel):
    classification: Literal["synthetic"]
    note: str
    bands: dict[str, Any]
    strategic_notes: list[str]


class PredictionItem(BaseModel):
    system_id: int
    system_name: str
    country_name: str
    based_on_quarter: str
    forecast_quarter: str
    latest_icu_occupancy_pct: float
    predicted_icu_occupancy_pct: float
    risk_band: Literal["normal", "elevated", "high"]
    model: str


class IcuPredictionData(BaseModel):
    dataset_id: str
    classification: Literal["synthetic historical forecast"]
    target: str
    unit: Literal["percent"]
    model: str
    generated_from: str
    forecast_origin: str
    forecast_period: str
    is_current_forecast: Literal[False]
    horizon_quarters: Literal[1]
    note: str
    risk_band_rule: str
    confidence_intervals: None
    filters: dict[str, Any]
    count: int
    items: list[PredictionItem]
    holdout_metrics: dict[str, Any]
    walkforward_metrics: dict[str, Any]
    additional_metrics: dict[str, Any]


class WhoCountryItem(BaseModel):
    iso3: str
    country_name: str
    who_region: str


class WhoAdmissionsCountryData(BaseModel):
    dataset_id: str
    classification: Literal["real-world weekly admissions"]
    source_metadata: dict[str, Any]
    items: list[WhoCountryItem]


class WhoAdmissionItem(BaseModel):
    iso3: str
    country_name: str
    who_region: str
    week_start: str
    source_date_field: str
    value: int | float | None


class WhoAdmissionsData(BaseModel):
    dataset_id: str
    classification: Literal["real-world country-level admissions"]
    frequency: Literal["weekly"]
    measure: str
    unit: Literal["reported admissions"]
    source_metadata: dict[str, Any]
    coverage: dict[str, Any]
    filters: dict[str, Any]
    items: list[WhoAdmissionItem]
    count: int
