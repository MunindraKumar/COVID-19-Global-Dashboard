# COVID EPIDEMIC DATASET

> Technical overview and specifications of dataset contents and design

---

---

### Dataset Overview:

| Component       | Detail                               |
| --------------- | ------------------------------------ |
| **Type**        | Tabular / Time-series                |
| **Rows**        | 210,000                              |
| **Columns**     | 79                                   |
| **Countries**   | 30 real + 120 synthetic = 150 total  |
| **Date range**  | 2020-01-22 → 2023-11-05 (1,400 days) |
| **Granularity** | Daily                                |

### Dataset Description:

A global epidemiological time-series dataset simulating disease spread across 150 countries with varying healthcare capacity, population density, and intervention strategies. It models multiple waves, vaccination rollouts, and reporting delays to reflect real-world pandemic behavior.

---

### Country stratification:

| Income group     | Healthcare mult | Testing rate | Vaccination speed |
| ---------------- | --------------- | ------------ | ----------------- |
| **High**         | 1.00            | 0.80%        | Fast              |
| **Upper-middle** | 0.70            | 0.40%        | Moderate          |
| **Lower-middle** | 0.38            | 0.15%        | Slow              |
| **Low**          | 0.18            | 0.05%        | Very slow         |

### Population density modelling:

| Density level | Transmission modifier |
| ------------- | --------------------- |
| **Low**       | 0.85×                 |
| **Medium**    | 1.00×                 |
| **High**      | 1.20×                 |
| **Very high** | 1.40×                 |

### Waves modelled:

| Wave         | Start day | Peak day | End day | R₀  | IFR   | Vaccine escape |
| ------------ | --------- | -------- | ------- | --- | ----- | -------------- |
| **Original** | 0         | 75       | 200     | 2.5 | 1.20% | 0%             |
| **Alpha**    | 210       | 280      | 400     | 3.0 | 0.90% | 5%             |
| **Delta**    | 450       | 530      | 680     | 5.5 | 0.65% | 15%            |
| **Omicron**  | 710       | 750      | 950     | 9.0 | 0.18% | 45%            |

Each wave uses a Gaussian temporal shape. Effective R₀ is reduced by susceptible fraction and vaccination coverage (adjusted for variant-specific escape).

### Vaccination rollout:

| Component                 | Behaviour                                                                                      |
| ------------------------- | ---------------------------------------------------------------------------------------------- |
| **Primary rollout curve** | Logistic growth per country: `target_vax = pop × max_coverage / (1 + exp(-speed × (t - 120)))` |
| **Rollout start**         | 280–480 days after epidemic start (income-stratified)                                          |
| **Maximum coverage**      | 30–92% depending on country income level and randomized uptake                                 |
| **Booster rollout**       | Begins 150–270 days after primary vaccination series                                           |

### Reporting artefacts modelled:

| Pattern                     | Implementation                                                                  |
| --------------------------- | ------------------------------------------------------------------------------- |
| **Weekend under-reporting** | Saturday/Sunday reported cases reduced to 45–70% of weekday baseline            |
| **Monday catch-up effect**  | 1.25–1.60× temporary reporting surge                                            |
| **Testing ramp-up**         | National testing capacity scales gradually from near-zero to maximum throughput |
| **Delayed reporting noise** | Country-specific stochastic reporting lag and smoothing behaviour               |

### Epidemiological dynamics:

| Component                  | Behaviour                                                                          |
| -------------------------- | ---------------------------------------------------------------------------------- |
| **Transmission scaling**   | Adjusted by population density, intervention policy, and susceptible fraction      |
| **Healthcare saturation**  | Severe waves increase fatality rates when ICU demand exceeds healthcare multiplier |
| **Variant transition**     | Overlapping variant waves create blended transmission periods                      |
| **Policy interventions**   | Dynamic restrictions reduce effective transmission and mobility                    |
| **Vaccination protection** | Reduces severe outcomes and effective transmission probability                     |

### Feature engineering:

| Group                | Features                                                                                                                |
| -------------------- | ----------------------------------------------------------------------------------------------------------------------- |
| **Rolling averages** | 7d / 14d / 30d means for new cases, deaths, vaccinations, positivity rate                                               |
| **Growth rates**     | 7-day percentage change for cases, deaths, vaccinations                                                                 |
| **Lag features**     | 7d / 14d / 21d / 28d lags for cases and deaths                                                                          |
| **Epidemiological**  | `rt_approx` (7d avg cases / 7d avg cases 7 days prior, clipped 0–10), `cases_acceleration_7d`, `deaths_acceleration_7d` |
| **Wave detection**   | `wave_phase` (0=none, 1=rising, 2=above-replacement, 3=falling), `in_wave` binary                                       |
| **Composite**        | `severity_index` (positivity × 0.35 + ICU rate × 0.35 + CFR × 0.30), `reporting_quality` (tests per case, clipped 0–1)  |
| **Per-capita**       | `cum_cases_pct_pop`, `cum_deaths_pct_pop`, `cases_per_million`, `deaths_per_million`                                    |
| **Policy**           | `policy_effectiveness` (high policy + falling cases = 1)                                                                |

### ML targets:

| Target                    | Task                                                             |
| ------------------------- | ---------------------------------------------------------------- |
| **target_new_cases_7d**   | Regression — new cases in 7 days                                 |
| **target_new_cases_14d**  | Regression — new cases in 14 days                                |
| **target_new_deaths_14d** | Regression — new deaths in 14 days                               |
| **target_rt_7d**          | Regression — effective reproduction number in 7 days             |
| **target_trend_7d**       | 3-class — significant rise (2), stable (1), significant fall (0) |
| **target_in_wave**        | Binary — is country currently in a wave?                         |

---

### Dataset implementation notes:

| Component                       | Detail                                                                     |
| ------------------------------- | -------------------------------------------------------------------------- |
| **Wave simulation**             | Multi-wave Gaussian epidemic modeling with overlapping variant transitions |
| **Temporal ordering**           | Fully chronological daily simulation without post-generation sorting       |
| **Train/validation/test split** | Temporal 80/10/10 split (168k / 21k / 21k rows)                            |
| **Vaccination realism**         | Income-stratified rollout delays and uptake variability                    |
| **Reporting realism**           | Weekend suppression, Monday catch-up, and testing limitations included     |

---

### Dataset Directory:

```text
.
├── data/
│   ├── full/
│   │   └── covid_full.csv.gz
│   │
│   ├── splits/
│   │   ├── covid_train.csv.gz
│   │   ├── covid_val.csv.gz
│   │   └── covid_test.csv.gz
│   │
│   ├── subsets/
│   │   ├── covid_forecast.csv.gz
│   │   ├── covid_policy_analysis.csv.gz
│   │   ├── covid_classification.csv.gz
│   │   └── covid_regression.csv.gz
│   │
│   └── features/
│       └── covid_features.csv.gz
│
├── LICENSE.txt
│
├── metadata/
│   └── metadata.json
│
├── notebooks/
│   └── demo.ipynb
│
└── README.md
```

---

### Subsets:

**Splits**: Train 80% / Validation 10% / Test 10%

**Featured:**

- Forecasting Subset

- Policy Analysis Subset

- Classification Subset

- Regression Subset

---

### Possible applications:

- Infection and death forecasting
- Reproduction rate (Rₜ) estimation
- Epidemic wave detection
- Policy effectiveness analysis
- Public health intervention modeling

---

### License

Released under CC0 1.0 Universal.
