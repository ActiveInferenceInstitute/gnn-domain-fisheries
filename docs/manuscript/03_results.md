# Results

Primary evidence is shown in [@fig:results], secondary comparison in [@fig:sensitivity] and gate verification in [@fig:checks].

Local exploratory synthetic stock-survey-fleet pilot for GNN Research Study 17. No remote write or public release occurred.

## Gate checks

- Trajectory rows **144**; finite: **True**; known fixed-survey trajectory reproduced: **True** (max error 0.0e+00).
- Catchability varies without biomass change: **True**; fixed assumption misreads rising q: **True**; joint q recovery noise-free: **True**.

## Regime comparison (mean over 16 seeds per regime/policy)

| Regime | Policy | Years below reference | Final biomass | Total yield | Yield CV | Monitoring cost/yr | Collapse rate |
|---|---|---:|---:|---:|---:|---:|---:|
| stable | fixed_survey_threshold | 0.00 | 58.0 | 456.1 | 0.188 | 1.00 | 0.000 |
| stable | precautionary_threshold | 0.00 | 72.2 | 368.0 | 0.135 | 1.00 | 0.000 |
| stable | joint_monitoring | 0.00 | 57.6 | 456.2 | 0.197 | 2.00 | 0.000 |
| rising | fixed_survey_threshold | 0.06 | 41.1 | 478.3 | 0.166 | 1.00 | 0.000 |
| rising | precautionary_threshold | 0.00 | 56.3 | 435.1 | 0.101 | 1.00 | 0.000 |
| rising | joint_monitoring | 0.00 | 57.8 | 456.2 | 0.198 | 2.00 | 0.000 |
| falling | fixed_survey_threshold | 0.00 | 83.2 | 357.3 | 0.327 | 1.00 | 0.000 |
| falling | precautionary_threshold | 0.00 | 93.2 | 228.9 | 0.434 | 1.00 | 0.000 |
| falling | joint_monitoring | 0.00 | 57.8 | 456.0 | 0.201 | 2.00 | 0.000 |

## Catchability diagnostic

| Regime | q year 20 | True B | Survey index | Fixed apparent B | Joint q hat |
|---|---:|---:|---:|---:|---:|
| stable | 1.000 | 100 | 100.0 | 100.0 | 1.000 |
| rising | 1.475 | 100 | 147.5 | 147.5 | 1.475 |
| falling | 0.620 | 100 | 62.0 | 62.0 | 0.620 |

## Interpretation boundary

Synthetic stock dynamics, deterministic catchability regimes and an idealized CPUE proxy; openMSE and real licensed surveys were not used. The diagnostic shows an easier observation can look like biomass growth if catchability is assumed fixed; no real stock-management claim follows.
