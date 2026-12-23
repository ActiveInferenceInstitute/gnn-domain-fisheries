# Discussion

## What the evidence supports

- **Gate passes:** known fixed-survey trajectory reproduced (max error 0.0);
  catchability diagnostic holds true biomass fixed at 100 while survey index
  moves (147.5 rising / 62.0 falling) and joint monitoring recovers `q` exactly
  noise-free; all trajectory values finite.
- **Rising catchability (mean 16 seeds):** fixed survey policy spends **0.06**
  mean years below the reference point and ends at 41.1 biomass vs **0.00** years
  and 56.3–57.8 final biomass under precautionary/joint policies; fixed policy
  reports the highest total yield (478.3) because it harvests harder on the
  inflated survey index. Joint monitoring matches fixed yield with 2× monitoring
  cost; precautionary policy trades yield (435.1) for lower biomass risk.
- **Falling catchability:** fixed survey ends at 83.2 biomass (357.3 yield),
  precautionary at 93.2 (228.9 yield), joint at 57.8 (456.0 yield, 2× cost).
- **Stable:** all policies have 0 years below reference; fixed and joint ~456
  total yield, precautionary 368.0 with higher final biomass (72.2).
- Full tables: evidence/report.md (`evidence/report.md`), analysis.json (`evidence/analysis.json`).

The comparison is bounded by the recorded gate and release boundary: Release scenario files with independent population and decision models. Vary catchability without changing biomass. Test whether agents mistake easier observation for population growth.

## Relation to prior work and program context

The anchors recorded for this study @anchor17x1 provide the domain framing; methodological and provenance practice follows [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. The pilot does not claim empirical or field validation beyond its synthetic or constructed fixtures.

## Threats to validity and limitations

Synthetic stock dynamics, deterministic catchability regimes and an idealized
CPUE proxy; **openMSE and real licensed surveys were not downloaded**. The
diagnostic shows an easier observation can look like biomass growth when
catchability is assumed fixed; no real stock-management or fisheries claim
follows. See docs/review.md (`docs/review.md`).

## Implications and next tests

The study's scale path is: Build a stock, survey and fleet loop, then add multiple stocks, regions and management bodies. Couple costly observation to slow recovery under competing ecological hypotheses. Next tests should preserve the committed gate, separate synthetic fixtures from empirical data, and evaluate acquisition, inference or policy alternatives under matched budgets.

## Conclusion

Fisheries and changing ecosystems is a verified, reproducible local study. Its headline results, gate checks and limitations are recorded in the committed evidence and summarized in the results; empirical and deployment claims remain outside this pilot unless independently validated.
