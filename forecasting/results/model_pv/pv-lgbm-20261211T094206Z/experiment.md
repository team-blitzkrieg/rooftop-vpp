# PV forecast pv-lgbm-20261211T094206Z

Data: SIMULATED.

SIMULATED means the target was generated, not read from an inverter. A lower error on that series is not a result about the pilot homes. This run did not send a setpoint to any device.

## Window

- Time zone: Asia/Colombo
- Resolution: hourly
- From 2024-06-01T00:00:00+05:30 to 2024-08-29T23:00:00+05:30
- 6480 rows, 3 sites: home-dehiwala, home-moratuwa, home-nugegoda
- Rows dropped for missing weather: 0

## Split

Issue days stay whole. They are ordered in time and not shuffled. The last training day is before the first validation day, and the last validation day is before the first test day.

- Train: 63 issue days, 2024-06-01T00:00:00+05:30 to 2024-08-02T00:00:00+05:30
- Validation: 13 issue days, 2024-08-03T00:00:00+05:30 to 2024-08-15T00:00:00+05:30
- Test: 14 issue days, 2024-08-16T00:00:00+05:30 to 2024-08-29T00:00:00+05:30

## Features

Known at the issue time (local midnight).

hour, day_of_year, solar_zenith_deg, solar_azimuth_deg, solar_elevation_deg, ghi_wm2, dni_wm2, dhi_wm2, cloud_cover_pct, temp_c, lag_24h_norm, lag_48h_norm, recent_norm, system_kw, tilt_deg, azimuth_deg.

## Baseline

Plane-of-array irradiance times system kW times 0.85. The factor was not fitted. Night is zero. Output is clipped to the nameplate.

## Parameters

- Boosting rounds requested: 400
- Best iteration: 175
- Early stopping: 40 rounds
- objective: regression
- metric: l1
- learning_rate: 0.05
- num_leaves: 31
- min_child_samples: 20
- feature_fraction: 0.9
- bagging_fraction: 0.9
- bagging_freq: 1
- verbosity: -1
- seed: 7
- num_threads: 1
- force_row_wise: True
- deterministic: True

## Test metrics

MAE in kW divided by the mean system_kw on the same rows.

| slice | model | n | MAE kW | RMSE kW | nMAE |
| --- | --- | --- | --- | --- | --- |
| overall | baseline | 1008 | 0.0901 | 0.1777 | 0.0150 |
| overall | lightgbm | 1008 | 0.0589 | 0.1144 | 0.0098 |
| cloudy | baseline | 144 | 0.1360 | 0.1784 | 0.0207 |
| cloudy | lightgbm | 144 | 0.1225 | 0.1600 | 0.0186 |
| midday | baseline | 126 | 0.2492 | 0.3250 | 0.0415 |
| midday | lightgbm | 126 | 0.1417 | 0.1971 | 0.0236 |

Cloudy slice: Daylight hours (solar elevation > 0) on issue-days whose daylight forecast cloud cover averages at least 60 percent.

Midday slice: Local hours 11, 12 and 13 in Asia/Colombo

## Result

LightGBM test MAE is 0.0589 kW. The baseline is 0.0901 kW. LightGBM is ahead on this run. On cloudy hours LightGBM is ahead of the baseline (0.1225 vs 0.1360 kW MAE). On midday hours LightGBM is ahead of the baseline (0.1417 vs 0.2492 kW MAE).

Git sha `04f0e62651dadbd09dd379fad00c3042ac1bf437`. LightGBM 4.7.0, pvlib 0.16.1.
