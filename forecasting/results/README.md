# Forecast scores (SIMULATED data)

Run 11 Dec 2026: `python -m forecasting train --synthetic --target pv|demand` (default dates 2024-06-01 to 2024-08-29, chronological split, seed default).
Full output: `score_pv.txt`, `score_demand.txt`. Experiment records: `model_*/*/experiment.json`.
These are not measurements from a real roof or meter. They show the pipeline and the evaluation method work.

| Target | Test rows | Baseline MAE (kW) | LightGBM MAE (kW) | Baseline RMSE | LightGBM RMSE | Baseline nMAE | LightGBM nMAE |
|---|---|---|---|---|---|---|---|
| PV, all hours | 1008 | 0.0901 | 0.0589 | 0.1777 | 0.1144 | 0.0150 | 0.0098 |
| PV, cloudy hours | 144 | 0.1360 | 0.1225 | 0.1784 | 0.1600 | 0.0207 | 0.0186 |
| PV, midday | 126 | 0.2492 | 0.1417 | 0.3250 | 0.1971 | 0.0415 | 0.0236 |
| Demand, all hours | 1008 | 0.0888 | 0.0744 | 0.1412 | 0.1085 | 0.1318 | 0.1105 |
| Demand, evening | 126 | 0.1163 | 0.0975 | 0.1552 | 0.1256 | 0.0783 | 0.0657 |
| Demand, weekend | 288 | 0.0864 | 0.0774 | 0.1202 | 0.1072 | 0.1108 | 0.0992 |

LightGBM cuts PV MAE by 35% and demand MAE by 16% against the baseline on the held-out period.
