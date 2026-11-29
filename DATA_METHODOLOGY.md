# Data methodology and limitations

## WDI processing

The downloader queries each indicator separately for 2018–2024, stores the original API response, and normalizes reported records to one long-form row per ISO-3 country, year and indicator. It excludes World Bank aggregates using the region metadata, null values and invalid ISO-3 identifiers. No missing value is imputed. Reporting year stays on every observation. Annual national indicators are not merged with the synthetic quarterly regional panel.

PPP current international dollars are intended for cross-country purchasing-power comparisons. They are current-price, not constant-price, values: do not interpret changes as real expenditure growth. Current USD is also not inflation-adjusted. Workforce density and hospital beds do not describe current availability, staffed ICU capacity, waiting times or length of stay.

## Synthetic panel

The synthetic operational panel has 212 fictional systems carrying 32 country labels × 28 quarters (2018 Q1–2024 Q4), totalling 5,936 observations. Dataset documentation labels ICU target as occupancy percentage. The field is treated as a supplied synthetic measure; without occupied beds plus staffed capacity, the app does not recompute occupancy. No reliable workforce availability or staffed ICU denominator is present. LOS is observed in the simulation, but the spending analysis does not support a length-of-stay association. Waiting-time measures exist only in the synthetic panel. Original raw CSV inputs and a separate data dictionary for synthetic data generation were not present in the checked-in root tree; available definitions come from the normalized dataset fields, analysis outputs and project notes.

## Comparisons and decision support

Annual WDI country values must be aligned by year before a valid country comparison; if years differ, expose the observation years and coverage. Do not rank countries where methodology and aligned coverage do not support it. Any spending/resource relationships are descriptive and non-causal. The app does not manufacture waiting time, LOS, ICU staffing, or quarterly national utilization.

WHO weekly records are a separate exploratory admissions series. Keep the 7-day and 28-day admissions measures distinct, preserve gaps and source date semantics, and do not infer occupancy or capacity. Sparse/shift-changing reporting prevents treating missing rows as zero or using this snapshot as a globally comparable country ranking.
