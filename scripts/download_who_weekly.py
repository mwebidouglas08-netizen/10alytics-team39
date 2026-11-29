"""Download and normalize the WHO weekly COVID-19 hospital/ICU admissions release."""
from __future__ import annotations

import csv
import hashlib
import json
import statistics
from datetime import date, datetime, timezone
from pathlib import Path
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/who/WHO-COVID-19-global-hosp-icu-data.csv"
OUT = ROOT / "data/processed/who_covid_weekly_admissions.csv"
MANIFEST = ROOT / "data/metadata/who_covid_manifest.json"
URL = "https://srhdpeuwpubsa.blob.core.windows.net/whdh/COVID/WHO-COVID-19-global-hosp-icu-data.csv"
SOURCE = "https://data.who.int/dashboards/covid19/data"
FIELDS = ["Date_reported", "Country_code", "Country", "WHO_region",
          "Covid_new_hospitalizations_last_7days", "Covid_new_icu_admissions_last_7days",
          "Covid_new_hospitalizations_last_28days", "Covid_new_icu_admissions_last_28days"]


def main() -> None:
    RAW.parent.mkdir(parents=True, exist_ok=True)
    OUT.parent.mkdir(parents=True, exist_ok=True)
    MANIFEST.parent.mkdir(parents=True, exist_ok=True)
    request = Request(URL, headers={"User-Agent": "HealthPulseAI-hackathon/1.0"})
    with urlopen(request, timeout=90) as response:
        raw = response.read()
    RAW.write_bytes(raw)
    digest = hashlib.sha256(raw).hexdigest()
    rows: list[dict] = []
    observed: dict[str, int] = {field: 0 for field in FIELDS[4:]}
    dates: list[date] = []
    icu_week_dates: dict[str, list[date]] = {}
    with RAW.open(encoding="utf-8-sig", newline="") as source:
        reader = csv.DictReader(source)
        missing = set(FIELDS) - set(reader.fieldnames or [])
        if missing:
            raise RuntimeError(f"WHO source is missing expected fields: {sorted(missing)}")
        for row in reader:
            iso3 = (row.get("Country_code") or "").strip().upper()
            if len(iso3) != 3 or not iso3.isalpha():
                continue
            day = date.fromisoformat(row["Date_reported"])
            dates.append(day)
            item = {"iso3": iso3, "country_name": row["Country"], "who_region": row["WHO_region"],
                    "week_start": day.isoformat(), "source_date_field": "Date_reported"}
            for field in FIELDS[4:]:
                raw_value = (row.get(field) or "").strip()
                value = float(raw_value) if raw_value else None
                item[field] = value
                if value is not None:
                    observed[field] += 1
            if item["Covid_new_icu_admissions_last_7days"] is not None:
                icu_week_dates.setdefault(iso3, []).append(day)
            rows.append(item)
    columns = ["iso3", "country_name", "who_region", "week_start", "source_date_field", *FIELDS[4:]]
    with OUT.open("w", encoding="utf-8-sig", newline="") as target:
        writer = csv.DictWriter(target, fieldnames=columns)
        writer.writeheader()
        writer.writerows(rows)

    # Continuity check for weekly ICU admissions through 2024, before any model use.
    consecutive_countries = 0
    longest_by_country: dict[str, int] = {}
    for iso3, country_days in icu_week_dates.items():
        days = sorted(day for day in set(country_days) if day.year <= 2024)
        longest = current = 0
        previous = None
        for day in days:
            current = current + 1 if previous and (day - previous).days == 7 else 1
            longest = max(longest, current)
            previous = day
        longest_by_country[iso3] = longest
        if longest >= 52:
            consecutive_countries += 1
    retrieved = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    manifest = {
        "source": "WHO COVID-19 dashboard downloadable statistical release",
        "source_page": SOURCE, "download_url": URL, "retrieved_at_utc": retrieved,
        "license": "WHO data.who.int terms generally CC BY 4.0; third-party contributions may have separate terms",
        "raw_file": str(RAW.relative_to(ROOT)).replace("\\", "/"), "raw_sha256": digest,
        "processed_file": str(OUT.relative_to(ROOT)).replace("\\", "/"),
        "source_rows": len(rows), "countries_areas_territories": len({r["iso3"] for r in rows}),
        "observation_period": {"start": min(dates).isoformat(), "end": max(dates).isoformat()},
        "non_null_observations_by_source_field": observed,
        "countries_areas_territories_with_any_7day_icu_admission_value": len(icu_week_dates),
        "median_longest_consecutive_7day_icu_admission_run_through_2024_weeks": float(statistics.median(longest_by_country.values())) if longest_by_country else 0,
        "maximum_consecutive_7day_icu_admission_run_through_2024_weeks": max(longest_by_country.values(), default=0),
        "countries_with_at_least_52_consecutive_weekly_icu_admission_values_through_2024": consecutive_countries,
        "source_field_mapping": {"Date_reported": "week_start; WHO documentation says admissions data represent date of admission",
            "Covid_new_hospitalizations_last_7days": "new COVID-19 hospitalizations in preceding 7 days (reported count)",
            "Covid_new_icu_admissions_last_7days": "new COVID-19 ICU admissions in preceding 7 days (admissions, not occupancy)",
            "Covid_new_hospitalizations_last_28days": "new COVID-19 hospitalizations in preceding 28 days",
            "Covid_new_icu_admissions_last_28days": "new COVID-19 ICU admissions in preceding 28 days"},
        "limitations": ["Reporting completeness varies by country and over time", "Definitions and data sources can change",
            "WHO warns some admissions may be incidental", "Admissions are not occupancy or staffed-bed capacity",
            "Long gaps remain; continuous coverage threshold is not evidence of representativeness"],
    }
    MANIFEST.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    print(f"Saved {len(rows)} rows for {manifest['countries_areas_territories']} ISO-3-coded countries/areas/territories")
    print(f"Date range: {min(dates)} to {max(dates)}; ICU 7-day non-null: {observed['Covid_new_icu_admissions_last_7days']}")
    print(f"Countries with a 52-week consecutive ICU-admissions run through 2024: {consecutive_countries}")


if __name__ == "__main__":
    main()
