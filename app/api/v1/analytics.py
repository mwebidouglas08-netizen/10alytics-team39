from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, Query

from app.schemas.common import ok
from app.schemas.analytics import (CountryIndicatorsEnvelope, TypedEnvelope, SyntheticObservationsData,
    CountryComparisonData, DecisionSupportData, IcuPredictionData, WhoAdmissionsCountryData, WhoAdmissionsData)

router = APIRouter(tags=["Analytics"])
ROOT = Path(__file__).resolve().parents[3]
WDI_FILE = ROOT / "data/processed/world_bank_health_indicators_2018_2024.csv"
WDI_MANIFEST = ROOT / "data/metadata/world_bank_manifest.json"
WHO_MANIFEST = ROOT / "data/metadata/who_covid_manifest.json"
SYNTHETIC_FILE = ROOT / "health_performance_clean.csv"
COMPARISON_FILE = ROOT / "analytics_summary.json"
PREDICTION_FILE = ROOT / "predictions_next_quarter.json"
MODEL_METRICS_FILE = ROOT / "metrics.json"
EXTRA_METRICS_FILE = ROOT / "extras_metrics.json"
WALKFORWARD_FILE = ROOT / "reports/walkforward_evaluation.json"
RECOMMENDATIONS_FILE = ROOT / "recommendations_by_band.json"
WHO_FILE = ROOT / "data/processed/who_covid_weekly_admissions.csv"


def read_json(path: Path, fallback: Any = None) -> Any:
    if not path.exists():
        return fallback
    return json.loads(path.read_text(encoding="utf-8"))


def csv_rows(path: Path):
    if not path.exists():
        raise HTTPException(status_code=503, detail=f"Versioned dataset is not present: {path.relative_to(ROOT)}")
    with path.open(encoding="utf-8-sig", newline="") as handle:
        yield from csv.DictReader(handle)


def parse_value(value: str) -> Any:
    if value == "":
        return None
    if value in ("True", "False"):
        return value == "True"
    try:
        number = float(value)
        return int(number) if number.is_integer() else number
    except ValueError:
        return value


@router.get("/metadata/datasets")
def datasets() -> dict[str, Any]:
    """Describe available sources and their distinct real/synthetic modes."""
    synthetic = {
        "dataset_id": "synthetic-quarterly-operations", "classification": "synthetic",
        "source": "Hackathon demonstration dataset", "frequency": "quarterly",
        "coverage": {"start": "2018 Q1", "end": "2024 Q4", "systems": 212, "country_labels": 32, "observations": 5936},
        "limitations": ["Fictional regional systems", "No staffed ICU capacity", "No reliable workforce availability"],
    }
    real = None
    if WDI_MANIFEST.exists() and WDI_FILE.exists():
        real = json.loads(WDI_MANIFEST.read_text(encoding="utf-8"))
        real["classification"] = "real-world country indicators"
    who = None
    if WHO_MANIFEST.exists():
        who = json.loads(WHO_MANIFEST.read_text(encoding="utf-8"))
        who["dataset_id"] = "who-weekly-covid-admissions"
        who["classification"] = "real-world admissions series; not integrated into prediction"
    return ok("Available dataset modes", {"datasets": [synthetic] + ([real] if real else []) + ([who] if who else [])})


@router.get("/analytics/country-indicators", response_model=CountryIndicatorsEnvelope)
def country_indicators(
    iso3: str | None = Query(default=None, min_length=3, max_length=3, pattern="^[A-Za-z]{3}$"),
    indicator_code: str | None = Query(default=None, min_length=3, max_length=32),
    start_year: int = Query(default=2018, ge=1960, le=2100),
    end_year: int = Query(default=2024, ge=1960, le=2100),
) -> dict[str, Any]:
    """Serve the versioned annual World Bank snapshot; never join it to synthetic regions."""
    if start_year > end_year:
        raise HTTPException(status_code=422, detail="start_year must be less than or equal to end_year")
    if not WDI_FILE.exists():
        raise HTTPException(status_code=503, detail="World Bank snapshot is unavailable; run scripts/download_world_bank.py")
    manifest = json.loads(WDI_MANIFEST.read_text(encoding="utf-8")) if WDI_MANIFEST.exists() else {}
    wanted_iso3 = iso3.upper() if iso3 else None
    items: list[dict[str, Any]] = []
    with WDI_FILE.open(encoding="utf-8-sig", newline="") as handle:
        for row in csv.DictReader(handle):
            if wanted_iso3 and row["iso3"] != wanted_iso3:
                continue
            if indicator_code and row["indicator_code"] != indicator_code:
                continue
            year = int(row["year"])
            if start_year <= year <= end_year:
                items.append({**row, "year": year, "value": float(row["value"])})
    return ok("World Bank country indicators", {
        "dataset_id": "world-bank-wdi-health-2018-2024", "classification": "real-world country indicators",
        "frequency": "annual", "source_metadata": {"source": manifest.get("source", "World Bank WDI API v2"),
        "retrieved_at_utc": manifest.get("retrieved_at_utc"), "license": manifest.get("license"),
        "manifest": "data/metadata/world_bank_manifest.json"},
        "coverage": {"period": manifest.get("observation_period", "2018-2024"),
        "country_count_in_snapshot": manifest.get("country_count")}, "filters": {"iso3": wanted_iso3, "indicator_code": indicator_code,
        "start_year": start_year, "end_year": end_year}, "count": len(items), "items": items,
    })


@router.get("/analytics/observations", response_model=TypedEnvelope[SyntheticObservationsData])
def synthetic_observations(
    country_name: str | None = None,
    start_year: int = Query(default=2018, ge=2018, le=2024),
    end_year: int = Query(default=2024, ge=2018, le=2024),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=10000, ge=1, le=12000),
) -> dict[str, Any]:
    """Return the committed fictional regional system observations, with pagination."""
    if start_year > end_year:
        raise HTTPException(status_code=422, detail="start_year must be less than or equal to end_year")
    rows = []
    for raw in csv_rows(SYNTHETIC_FILE):
        if country_name and raw.get("country_name") != country_name:
            continue
        year = int(raw["year"])
        if start_year <= year <= end_year:
            rows.append({key: parse_value(value) for key, value in raw.items()})
    offset = (page - 1) * page_size
    return ok("Synthetic quarterly observations", {
        "dataset_id": "synthetic-quarterly-operations", "classification": "synthetic",
        "frequency": "quarterly", "source_metadata": {"source": "Committed cleaned hackathon demonstration dataset",
        "file": "health_performance_clean.csv", "original_generation_inputs": "not present in repository history"},
        "coverage": {"start": "2018 Q1", "end": "2024 Q4", "systems": 212, "country_labels": 32},
        "filters": {"country_name": country_name, "start_year": start_year, "end_year": end_year},
        "total": len(rows), "page": page, "page_size": page_size, "items": rows[offset:offset + page_size],
    })


@router.get("/analytics/country-comparison", response_model=TypedEnvelope[CountryComparisonData])
def synthetic_country_comparison() -> dict[str, Any]:
    """Serve the existing precomputed country summaries without recalculating their methodology."""
    summary = read_json(COMPARISON_FILE)
    if not summary:
        raise HTTPException(status_code=503, detail="Committed country comparison summary is unavailable")
    return ok("Synthetic country comparison summaries", {
        "dataset_id": "synthetic-quarterly-operations", "classification": "synthetic",
        "frequency": "summary periods defined per indicator", "source_metadata": {
            "source": "Committed analytics_summary.json", "file": "analytics_summary.json"},
        "definitions": summary.get("definitions", {}), "items": summary.get("countries", []),
        "count": len(summary.get("countries", [])),
    })


@router.get("/analytics/decision-support", response_model=TypedEnvelope[DecisionSupportData])
def synthetic_decision_support() -> dict[str, Any]:
    content = read_json(RECOMMENDATIONS_FILE)
    if not content:
        raise HTTPException(status_code=503, detail="Committed decision-support prompts are unavailable")
    return ok("Synthetic non-prescriptive planning prompts", {"classification": "synthetic", **content})


@router.get("/predictions/icu", response_model=TypedEnvelope[IcuPredictionData])
def synthetic_icu_predictions(country_name: str | None = None, horizon_quarters: int = Query(default=1, ge=1, le=1)) -> dict[str, Any]:
    """Return only the existing historical 2025 Q1 snapshot and its evaluated metrics."""
    snapshot = read_json(PREDICTION_FILE)
    if not snapshot:
        raise HTTPException(status_code=503, detail="Historical prediction snapshot is unavailable")
    items = snapshot.get("predictions", [])
    if country_name:
        items = [row for row in items if row.get("country_name") == country_name]
    return ok("Historical synthetic ICU occupancy demonstration forecast", {
        "dataset_id": "synthetic-quarterly-operations", "classification": "synthetic historical forecast",
        "target": "next-quarter regional ICU occupancy", "unit": "percent",
        "model": snapshot.get("model"), "generated_from": snapshot.get("generated_from"),
        "forecast_origin": "2024 Q4", "forecast_period": "2025 Q1", "is_current_forecast": False,
        "horizon_quarters": horizon_quarters, "note": snapshot.get("note"),
        "risk_band_rule": snapshot.get("risk_band_rule"), "confidence_intervals": None,
        "filters": {"country_name": country_name}, "count": len(items), "items": items,
        "holdout_metrics": read_json(MODEL_METRICS_FILE, {}),
        "walkforward_metrics": read_json(WALKFORWARD_FILE, {}),
        "additional_metrics": read_json(EXTRA_METRICS_FILE, {}),
    })


@router.get("/analytics/who-admissions/countries", response_model=TypedEnvelope[WhoAdmissionsCountryData])
def who_admissions_countries() -> dict[str, Any]:
    countries: dict[str, dict[str, str]] = {}
    for row in csv_rows(WHO_FILE):
        code = row.get("iso3", "")
        if code:
            countries[code] = {"iso3": code, "country_name": row.get("country_name", code), "who_region": row.get("who_region", "")}
    return ok("Countries in WHO weekly admissions snapshot", {
        "dataset_id": "who-weekly-covid-admissions", "classification": "real-world weekly admissions",
        "source_metadata": read_json(WHO_MANIFEST, {}), "items": sorted(countries.values(), key=lambda item: item["country_name"]),
    })


@router.get("/analytics/who-admissions", response_model=TypedEnvelope[WhoAdmissionsData])
def who_admissions(
    iso3: str = Query(min_length=3, max_length=3, pattern="^[A-Za-z]{3}$"),
    start_year: int = Query(default=2020, ge=2020, le=2030),
    end_year: int = Query(default=2026, ge=2020, le=2030),
    measure: str = Query(default="Covid_new_icu_admissions_last_7days", pattern="^(Covid_new_hospitalizations_last_7days|Covid_new_icu_admissions_last_7days|Covid_new_hospitalizations_last_28days|Covid_new_icu_admissions_last_28days)$"),
) -> dict[str, Any]:
    if start_year > end_year:
        raise HTTPException(status_code=422, detail="start_year must be less than or equal to end_year")
    code = iso3.upper()
    rows = []
    for raw in csv_rows(WHO_FILE):
        if raw.get("iso3") != code or not raw.get("week_start"):
            continue
        year = int(raw["week_start"][:4])
        if start_year <= year <= end_year:
            rows.append({key: parse_value(value) for key, value in raw.items()})
    rows.sort(key=lambda row: row["week_start"])
    manifest = read_json(WHO_MANIFEST, {})
    non_null = sum(row.get(measure) is not None for row in rows)
    name = rows[0]["country_name"] if rows else code
    return ok("WHO reported COVID-19 admissions by country and week", {
        "dataset_id": "who-weekly-covid-admissions", "classification": "real-world country-level admissions",
        "frequency": "weekly", "measure": measure, "unit": "reported admissions",
        "source_metadata": {"source": manifest.get("source"), "source_page": manifest.get("source_page"),
        "retrieved_at_utc": manifest.get("retrieved_at_utc"), "license": manifest.get("license"),
        "source_field_mapping": manifest.get("source_field_mapping", {})},
        "coverage": {"country_name": name, "iso3": code, "start": rows[0]["week_start"] if rows else None,
        "end": rows[-1]["week_start"] if rows else None, "reported_weeks": non_null, "weeks_in_series": len(rows),
        "reporting_gaps": len(rows) - non_null, "limitations": manifest.get("limitations", [])},
        "filters": {"iso3": code, "start_year": start_year, "end_year": end_year},
        "items": [{"iso3": row["iso3"], "country_name": row["country_name"], "who_region": row["who_region"],
        "week_start": row["week_start"], "source_date_field": row["source_date_field"], "value": row.get(measure)} for row in rows],
        "count": len(rows),
    })
