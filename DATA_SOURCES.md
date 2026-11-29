# Data sources and provenance

## World Bank World Development Indicators

Acquired from the public [World Bank Indicators API v2](https://datahelpdesk.worldbank.org/knowledgebase/articles/889392), which supports unauthenticated requests and JSON responses. The reproducible downloader is `scripts/download_world_bank.py`; it saves raw responses under `data/raw/world_bank/`, a normalized long-form CSV under `data/processed/`, and a retrieval manifest under `data/metadata/`.

Snapshot retrieval: `2026-11-29T11:11:17Z`. Requested period: 2018–2024. Each included record preserves actual year, country ISO-3, indicator code, value, unit, frequency and source. Aggregates, invalid ISO-3 codes and null values are excluded. The downloader does not forward-fill.

| Indicator | Meaning / unit | Country observations |
| --- | --- | ---: |
| `SH.XPD.CHEX.PP.CD` | Current health expenditure per capita, PPP current international dollars | 1,443 |
| `SH.XPD.CHEX.PC.CD` | Current health expenditure per capita, current US dollars | 1,441 |
| `SH.MED.BEDS.ZS` | Hospital beds per 1,000 people | 855 |
| `SH.MED.PHYS.ZS` | Physicians per 1,000 people | 777 |
| `SH.MED.NUMW.P3` | Nurses and midwives per 1,000 people | 798 |
| `SH.XPD.CHEX.GD.ZS` | Current health expenditure as percentage of GDP | 1,444 |

The snapshot has 6,758 observations across 243 country identifiers. Counts differ by indicator because source availability differs. The WDI uses third-party source material for some indicators; comply with the [World Bank data terms and attribution](https://data.worldbank.org/summary-terms-of-use) and indicator-specific conditions. The workforce series source includes WHO and OECD inputs; it is a density estimate, not staffing availability.

## Synthetic demonstration

`health_performance_clean.csv` is the supplied fictional quarterly dataset (5,936 rows, 212 fictional systems carrying 32 country labels, 28 quarters from 2018 Q1 to 2024 Q4). It contains synthetic ICU occupancy, ED four-hour performance, elective waits, hospital-bed density, spending, LOS, readmissions, mortality and other simulated fields. It is not official country data and has no real-world provenance. Workforce availability and staffed ICU beds are missing.

## WHO COVID-19 weekly admissions (acquired, not currently presented in the UI)

Downloaded the WHO [COVID-19 dashboard statistical release](https://data.who.int/dashboards/covid19/data) and retained the 3.2 MB source CSV at `data/raw/who/WHO-COVID-19-global-hosp-icu-data.csv`. The reproducible downloader `scripts/download_who_weekly.py` writes the normalized weekly records to `data/processed/who_covid_weekly_admissions.csv` and provenance/coverage to `data/metadata/who_covid_manifest.json`. Snapshot retrieval: `2026-11-29T11:35:29Z`; 85,920 country/area/territory weekly rows, 2020-01-05–2026-11-08. The source names its date column `Date_reported`; WHO documentation says hospitalization and ICU admission series represent date of admission. Four 7-day / 28-day count fields are kept distinct.

The ICU 7-day admissions field has 13,199 non-null values across 154 of the 240 coded country/area/territory series. Of those 154, 54 had at least one uninterrupted 52-week sequence through 2024; median longest run is 12 weeks. This supports further country-specific admissions research for a subset, but the coverage is too uneven for a defensible global all-country model in this delivery. It is **admissions, not occupancy**, and cannot be joined to the synthetic ICU target. WHO documents changing sources and definitions, delayed retrospective correction, incidental admissions, and variable completeness; analyze each territory independently. The source page lists CC BY 4.0 by default but says third-party materials may have separate terms.

The older OWID COVID repository was not used; it is an archived historical source, not a current data feed.

## WHO Global Health Observatory review

WHO currently documents an [OData API for GHO indicators](https://www.who.int/data/gho/info/gho-odata-api). WHO states that COVID-19 data is not currently provided by the GHO APIs; the dedicated COVID dashboard dataset above is the applicable weekly admissions source. General annual hospital-bed and workforce-density data are already represented in the selected WDI snapshot for this frontend, so a duplicate GHO indicator snapshot was not acquired in this delivery. WHO's legacy Athena API is retired; use current OData/documented data.who.int sources for future acquisition.
