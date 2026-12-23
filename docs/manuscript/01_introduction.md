# Introduction

Release scenario files with independent population and decision models. Vary catchability without changing biomass. Test whether agents mistake easier observation for population growth.

This paper reports **Fisheries and changing ecosystems** in the GNN program's Resource allocation track at stage `Extend`. The motivating question is: **When should a manager buy a better survey?** The study tests the comparison "In openMSE scenarios compare fixed surveys and a biomass threshold rule to joint monitoring and management. Score time below a stock reference point, yield variability and monitoring cost across unseen regimes." in a bounded local design.

**Research questions and contributions.** The pilot builds: - 40-year synthetic stock with logistic growth (initial biomass 80, carrying
  capacity 100, intrinsic growth 0.45, reference point 40). Survey index is
  `q_t · B · survey_noise`; CPUE proxy is `B · cpue_noise` (idealized unbiased
  proxy; sd 0.08 and 0.10).
- Three deterministic catchability regimes: `stable` (`q=1`), `rising`
  (`q_t = 1 + 0.025·year`, e.g. technology/catchability increase), and
  `falling` (`q_t = max(0.35, 1 − 0.020·year)`).
- 16 seeds × 3 regimes × 3 policies = **144 trajectories**: fixed survey
  threshold (assumes `q=1`), precautionary survey threshold (`q=1`, conservative
  harvest rule), and joint monitoring (compares survey with CPUE; uses CPUE
  proxy when `|log(q_hat)| > 0.12`; 2× monitoring cost).
- 7 tests, 5 evidence files, deterministic replay manifest. It retains all local evidence and reports limitations and release boundaries explicitly.

## Relation to prior work

The study is anchored in the sources recorded with the proposal @anchor17x1 and follows simulation-study, preregistration, FAIR-data and software-citation practice [@morris2019simulation; @nosek2018preregistration; @gnnsoftware; @ontologyvfive; @fepsoftware]. These sources provide domain context and methodological discipline; they do not validate the synthetic pilot or imply field performance.

## Design at a glance

The study design is summarized in [@fig:design].

| Element | Choice |
|:---|:---|
| Question | When should a manager buy a better survey? |
| Field / program | Ecological governance / Resource allocation |
| Mechanism | Infer biomass, recruitment regime and sampling bias from surveys, effort and catch. Purchase a simulated survey, revise a harvest rule or wait. Use explicit preferences for stock persistence and stable yield. |
| Comparison | In openMSE scenarios compare fixed surveys and a biomass threshold rule to joint monitoring and management. Score time below a stock reference point, yield variability and monitoring cost across unseen regimes. |
| Data | Pinned openMSE operating models with separate recruitment, observation and management components, known recovery trajectories and recorded scenario seeds. |

The remainder describes the protocol and methods (Section 2), reports the committed results (Section 3), discusses validity boundaries and next tests (Section 4), and records reproduction and claim provenance (Section 5).
