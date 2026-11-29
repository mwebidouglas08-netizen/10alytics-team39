"""Reproducibly download a small WDI health indicator snapshot and normalize it.

Run from repository root: python scripts/download_world_bank.py
No authentication is required. Raw API pages are retained verbatim.
"""
from __future__ import annotations

import csv
import json
import time
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import urlencode
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data/raw/world_bank"
PROCESSED = ROOT / "data/processed"
META = ROOT / "data/metadata"
START_YEAR, END_YEAR = 2018, 2024
INDICATORS = {
    "SH.XPD.CHEX.PP.CD": ("Current health expenditure per capita, PPP", "current international dollars per person", "annual"),
    "SH.XPD.CHEX.PC.CD": ("Current health expenditure per capita", "current US dollars per person", "annual"),
    "SH.MED.BEDS.ZS": ("Hospital beds", "per 1,000 people", "annual"),
    "SH.MED.PHYS.ZS": ("Physicians", "per 1,000 people", "annual"),
    "SH.MED.NUMW.P3": ("Nurses and midwives", "per 1,000 people", "annual"),
    "SH.XPD.CHEX.GD.ZS": ("Current health expenditure", "% of GDP", "annual"),
}


def get_json(url: str):
    request = Request(url, headers={"User-Agent": "HealthPulseAI-hackathon/1.0", "Accept": "application/json"})
    with urlopen(request, timeout=45) as response:
        return json.load(response)


def main() -> None:
    for folder in (RAW, PROCESSED, META):
        folder.mkdir(parents=True, exist_ok=True)
    retrieved = datetime.now(timezone.utc).replace(microsecond=0).isoformat()
    normalized: list[dict] = []
    manifest = {"source": "World Bank World Development Indicators (WDI) API v2",
                "api_documentation": "https://datahelpdesk.worldbank.org/knowledgebase/articles/889392",
                "terms_of_use": "https://data.worldbank.org/summary-terms-of-use", "retrieved_at_utc": retrieved,
                "observation_period": f"{START_YEAR}-{END_YEAR}", "classification": "real-world country-level annual indicators",
                "license": "Generally CC BY 4.0 with required attribution; check source and indicator-specific terms", "indicators": {}}

    for code, (name, unit, frequency) in INDICATORS.items():
        url = f"https://api.worldbank.org/v2/country/all/indicator/{code}?{urlencode({'date': f'{START_YEAR}:{END_YEAR}', 'format': 'json', 'per_page': 20000})}"
        payload = get_json(url)
        if not isinstance(payload, list) or len(payload) < 2 or not isinstance(payload[1], list):
            raise RuntimeError(f"Unexpected World Bank response for {code}: {payload!r}")
        meta, first_page = payload
        records = list(first_page)
        for page in range(2, int(meta.get("pages", 1)) + 1):
            page_url = url + f"&page={page}"
            page_payload = get_json(page_url)
            if len(page_payload) > 1 and page_payload[1]:
                records.extend(page_payload[1])
            time.sleep(0.1)
        raw_file = RAW / f"{code}_{START_YEAR}_{END_YEAR}.json"
        raw_file.write_text(json.dumps(payload if int(meta.get("pages", 1)) == 1 else {"metadata": meta, "records": records}, ensure_ascii=False, indent=2), encoding="utf-8")
        kept = 0
        for row in records:
            iso3 = row.get("countryiso3code")
            country = row.get("country") or {}
            region = row.get("region") or {}
            if not iso3 or len(iso3) != 3 or region.get("value") == "Aggregates" or row.get("value") is None:
                continue
            year = int(row["date"])
            normalized.append({"iso3": iso3, "country_name": country.get("value"), "year": year,
                               "indicator_code": code, "indicator_name": name, "value": row["value"],
                               "unit": unit, "frequency": frequency, "source": "World Bank WDI",
                               "observation_status": row.get("obs_status") or None})
            kept += 1
        manifest["indicators"][code] = {"name": name, "unit": unit, "frequency": frequency,
                                         "api_url": url,
                                         "records_received": len(records), "country_observations_kept": kept,
                                         "raw_file": str(raw_file.relative_to(ROOT)).replace("\\", "/")}
        print(f"{code}: kept {kept} country observations from {len(records)} API records")

    output = PROCESSED / "world_bank_health_indicators_2018_2024.csv"
    fields = ["iso3", "country_name", "year", "indicator_code", "indicator_name", "value", "unit", "frequency", "source", "observation_status"]
    with output.open("w", encoding="utf-8-sig", newline="") as handle:
        writer = csv.DictWriter(handle, fieldnames=fields)
        writer.writeheader()
        writer.writerows(sorted(normalized, key=lambda r: (r["iso3"], r["year"], r["indicator_code"])))
    manifest["processed_file"] = str(output.relative_to(ROOT)).replace("\\", "/")
    manifest["processed_rows"] = len(normalized)
    manifest["country_count"] = len({r["iso3"] for r in normalized})
    (META / "world_bank_manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=2), encoding="utf-8")
    print(f"Wrote {len(normalized)} observations for {manifest['country_count']} countries to {output}")


if __name__ == "__main__":
    main()
