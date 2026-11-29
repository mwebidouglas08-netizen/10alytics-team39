# Project brief

HealthPulse AI is a hackathon decision-support prototype to understand historical system resilience, explore pressure and resource context, compare countries and review model outputs. It is exploratory analytics, not clinical guidance or live emergency operations software.

## Two separate data modes

1. **Real-world country intelligence:** annual World Bank WDI values by ISO-3 country. See the acquisition timestamp and actual coverage in `data/metadata/world_bank_manifest.json`.
2. **Synthetic operational demonstration:** quarterly simulated observations for 212 fictional regional systems carrying 32 country labels, from 2018 Q1–2024 Q4. This remains useful for the existing resilience, service-pressure and historical model-demo views.

WHO's weekly COVID hospital/ICU admissions release is also snapshotted for future country-specific analysis, but is not yet presented as an application view or used by the synthetic occupancy model. It is an admissions series with uneven reporting.

Never join these modes as if geography, definitions or frequency align. The 2025 Q1 Ridge output is a static historical forecast demonstration created from 2024 Q4 synthetic data.
