# Protocol, review and gate disposition

- **Question:** What happens when catchability changes and may be mistaken for
  biomass change?
- **Pinned synthetic protocol:** 40-year logistic stock, `B0=80`, `K=100`,
  `r=0.45`, reference point 40. Survey index `q_t·B·noise` (sd .08), CPUE proxy
  `B·noise` (sd .10), 16 seeds per regime × 3 regimes × 3 policies (144
  trajectories). Catchability: stable 1; rising `1+0.025t`; falling
  `max(.35,1−.020t)`. Policies: fixed survey threshold, precautionary survey
  threshold, joint monitoring (CPUE-proxy fallback when `|log q_hat|>.12`).
- **Gate satisfied locally:** zero-noise fixed-survey trajectory reproduced with
  zero error; catchability diagnostic keeps true biomass fixed while survey
  index changes and recovers `q` exactly; all values finite; deterministic
  replay.
- **Findings:** rising catchability under fixed survey policy yields 0.06 mean
  years below reference vs 0.00 for precautionary and joint policies; survey
  diagnostic misreads true biomass 100 as 147.5 rising / 62.0 falling. Joint
  monitoring restores yield (456.2 rising) at 2× monitoring cost; precautionary
  policy gives up yield for biomass buffer (56.3–57.8 final biomass).
- **Out of scope:** openMSE ingestion, licensed survey data, real CPUE
  hyperstability/effort confounding, multispecies and spatial dynamics,
  stochastic catchability learning.
- **Boundary:** synthetic protocol only; no remote/public/archive action; prior
  receipts preserved.
