# Fisheries and changing ecosystems: when should a manager buy a better survey?

[Read the paper](paper/gnn-domain-fisheries.pdf) · [Manuscript source](docs/manuscript/) · [Reproduce the work](docs/release.md) · [Evidence](evidence/) · [Source release v2026.12.23.1](https://github.com/ActiveInferenceInstitute/gnn-domain-fisheries/tree/v2026.12.23.1)

Daniel Ari Friedman · Active Inference Institute · [daniel@activeinference.institute](mailto:daniel@activeinference.institute)

**Preprint** · [DOI 10.5281/zenodo.25581605](https://doi.org/10.5281/zenodo.25581605) · [Concept DOI 10.5281/zenodo.25579918](https://doi.org/10.5281/zenodo.25579918) · [Zenodo record 25581605](https://zenodo.org/records/25581605) · [alphaXiv AI Track discussion](https://www.alphaxiv.org/abs/2612.fisheries-ecosystem-survey-decisions) · [Source release v2026.12.23.1](https://github.com/ActiveInferenceInstitute/gnn-domain-fisheries/releases/tag/v2026.12.23.1) · [Offline HTML](paper/gnn-domain-fisheries.html) · [Source on main](https://github.com/ActiveInferenceInstitute/gnn-domain-fisheries/tree/main)

**Status: published research preprint; DOI [10.5281/zenodo.25581605](https://doi.org/10.5281/zenodo.25581605) · Source release [v2026.12.23.1](https://github.com/ActiveInferenceInstitute/gnn-domain-fisheries/tree/v2026.12.23.1).** Publication-ready manuscript for Fisheries and changing ecosystems in the Active Inference Institute GNN domain series, with the verified pilot code, pinned evidence, tests, historical receipt, six-chapter manuscript and tracked PDF, HTML and offline receipt.

## Question

When should a manager buy a better survey?

## Findings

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

## Reproduce

```sh
PYTHON=python3.15 sh run.sh check
PYTHON=python3.14 sh run.sh check
PYTHON=python3.15 sh run.sh evidence
PYTHON=python3.15 sh run.sh paper   # requires TEMPLATE_ROOT pinned Template checkout
```

`sh run.sh check` runs the pilot tests plus publication checks. `sh run.sh evidence` verifies the committed evidence manifest and source hashes. The tracked artifacts are `paper/gnn-domain-fisheries.pdf`, `paper/gnn-domain-fisheries.html` and `paper/receipt.json`.

## Scope and boundary

Release scenario files with independent population and decision models. Vary catchability without changing biomass. Test whether agents mistake easier observation for population growth.

See `docs/review.md` and `docs/claims.md` for limitations and claim provenance. Data and software provenance follow citation and FAIR-data practice.

### Replay after the pilot gate correction

The published manifest and its source hashes describe the original release.
`replay.json` binds that manifest to the current source hashes. Run
`sh run.sh evidence` to check both bindings and `sh run.sh verify` to regenerate
the pilot in a temporary directory and compare the outputs byte for byte.
To reproduce the receipt, use the `code_files` from a fresh
`python -m fisheries_study.study run --out NEW_DIRECTORY` manifest and the SHA-256
of the published `evidence/manifest.json`. Confirm all evidence hashes match
before updating the replay receipt.
