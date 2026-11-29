from __future__ import annotations

import csv
import json
from pathlib import Path
from typing import Any

from fastapi import APIRouter, HTTPException, Query

from app.schemas.common import ok
from app.schemas.analytics import CountryIndicatorsEnvelope

router = APIRouter(tags=["Analytics"])
ROOT = Path(__file__).resolve().parents[3]
WDI_FILE = ROOT / "data/processed/world_bank_health_indicators_2018_2024.csv"
WDI_MANIFEST = ROOT / "data/metadata/world_bank_manifest.json"
WHO_MANIFEST = ROOT / "data/metadata/who_covid_manifest.json"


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
