# Demand forecast demand-lgbm-20261211T094211Z

Data: SIMULATED.

SIMULATED means the consumption was generated from a household schedule, not read from a meter. A lower error on that series is not a result about the pilot homes. This run did not send a setpoint to any device.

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

hour, day_of_year, day_of_week, is_weekend, is_holiday, temp_c, lag_24h_kw, lag_168h_kw, recent_kw, demand_scale_kw.

## Baseline

Average of the same clock time on weekdays, or on weekends, over the previous 28 days. Only readings from before the issue time. Not fitted. Not negative.

## Parameters

- Boosting rounds requested: 400
- Best iteration: 400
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

MAE in kW divided by the mean consumption_kw on the same rows.

| slice | model | n | MAE kW | RMSE kW | nMAE |
| --- | --- | --- | --- | --- | --- |
| overall | baseline | 1008 | 0.0888 | 0.1412 | 0.1318 |
| overall | lightgbm | 1008 | 0.0744 | 0.1085 | 0.1105 |
| evening | baseline | 126 | 0.1163 | 0.1552 | 0.0783 |
| evening | lightgbm | 126 | 0.0975 | 0.1256 | 0.0657 |
| weekend | baseline | 288 | 0.0864 | 0.1202 | 0.1108 |
| weekend | lightgbm | 288 | 0.0774 | 0.1072 | 0.0992 |

Evening slice: Local timestamps from 18:30 inclusive to 22:00 exclusive. On an hourly series that is 19:00, 20:00 and 21:00.

Weekend slice: Saturday and Sunday in Asia/Colombo, all hours.

## Result

LightGBM test MAE is 0.0744 kW. The baseline is 0.0888 kW. LightGBM is ahead on this run. On evening hours LightGBM is ahead of the baseline (0.0975 vs 0.1163 kW MAE). On weekend hours LightGBM is ahead of the baseline (0.0774 vs 0.0864 kW MAE).

Git sha `04f0e62651dadbd09dd379fad00c3042ac1bf437`. LightGBM 4.7.0, pvlib 0.16.1.
