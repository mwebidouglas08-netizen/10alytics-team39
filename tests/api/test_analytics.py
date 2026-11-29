from fastapi.testclient import TestClient

from app.main import app

client = TestClient(app)


def test_health_contracts():
    assert client.get("/api/v1/health").json() == {"status": "ok"}
    assert client.get("/health").json() == {"status": "ok"}


def test_world_bank_country_indicator_filter_and_metadata():
    response = client.get("/api/v1/analytics/country-indicators", params={
        "iso3": "KEN", "indicator_code": "SH.MED.BEDS.ZS", "start_year": 2018, "end_year": 2024,
    })
    assert response.status_code == 200
    payload = response.json()
    assert payload["success"] is True
    assert payload["data"]["classification"] == "real-world country indicators"
    assert payload["data"]["frequency"] == "annual"
    assert payload["data"]["count"] == len(payload["data"]["items"])
    assert all(row["iso3"] == "KEN" and row["indicator_code"] == "SH.MED.BEDS.ZS" for row in payload["data"]["items"])
    assert all(2018 <= row["year"] <= 2024 for row in payload["data"]["items"])


def test_inverted_years_are_rejected():
    response = client.get("/api/v1/analytics/country-indicators", params={"start_year": 2022, "end_year": 2020})
    assert response.status_code == 422


def test_dataset_metadata_separates_synthetic_and_real_data():
    payload = client.get("/api/v1/metadata/datasets").json()["data"]["datasets"]
    classifications = {item["classification"] for item in payload}
    assert classifications == {"synthetic", "real-world country indicators", "real-world admissions series; not integrated into prediction"}
