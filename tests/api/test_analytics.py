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


def test_synthetic_observations_filter_and_page_contract():
    response = client.get("/api/v1/analytics/observations", params={
        "country_name": "Kenya", "start_year": 2020, "end_year": 2020, "page_size": 5,
    })
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["classification"] == "synthetic"
    assert data["total"] > 0 and len(data["items"]) == 5
    assert all(row["country_name"] == "Kenya" and row["year"] == 2020 for row in data["items"])


def test_comparison_prediction_and_decision_contracts():
    comparison = client.get("/api/v1/analytics/country-comparison").json()["data"]
    assert comparison["classification"] == "synthetic"
    assert comparison["count"] == len(comparison["items"]) > 0
    assert "strain_score" in comparison["definitions"]
    forecast = client.get("/api/v1/predictions/icu", params={"country_name": "Kenya"}).json()["data"]
    assert forecast["is_current_forecast"] is False
    assert forecast["forecast_period"] == "2025 Q1"
    assert all(item["country_name"] == "Kenya" for item in forecast["items"])
    assert forecast["confidence_intervals"] is None
    decision = client.get("/api/v1/analytics/decision-support").json()["data"]
    assert decision["classification"] == "synthetic"
    assert "bands" in decision


def test_who_admissions_keeps_null_reporting_weeks_and_admissions_label():
    response = client.get("/api/v1/analytics/who-admissions", params={
        "iso3": "KEN", "start_year": 2020, "end_year": 2024,
        "measure": "Covid_new_icu_admissions_last_7days",
    })
    assert response.status_code == 200
    data = response.json()["data"]
    assert data["frequency"] == "weekly"
    assert data["unit"] == "reported admissions"
    assert data["coverage"]["reporting_gaps"] > 0
    assert any(item["value"] is None for item in data["items"])
    assert all(item["iso3"] == "KEN" for item in data["items"])
