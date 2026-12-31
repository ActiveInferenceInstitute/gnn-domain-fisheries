"""Reproducible exploratory pilot for Study 17 (fisheries)."""

from __future__ import annotations

import argparse
import hashlib
import json
import math
import statistics
import tempfile
from pathlib import Path
from typing import Any

from .core import (
    B0,
    CARRYING_CAPACITY,
    INTRINSIC_GROWTH,
    POLICIES,
    REFERENCE_POINT,
    REGIMES,
    SEED_BASE,
    SEEDS_PER_REGIME,
    YEARS,
    catchability,
    catchability_diagnostic,
    known_trajectory_reference,
    simulate,
)

ROOT = Path(__file__).resolve().parents[1]
EVIDENCE_DIR = ROOT / "evidence"


def json_bytes(value: Any) -> bytes:
    return (json.dumps(value, indent=2, sort_keys=True, allow_nan=False) + "\n").encode("utf-8")


def write_json(path: Path, value: Any) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(json_bytes(value))


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def collect_protocol() -> dict[str, Any]:
    return {
        "schema": "fisheries-pilot-protocol/v1",
        "study": "GNN Research Study 17: Fisheries and changing ecosystems",
        "date": "2026-12-22",
        "release_boundary": "Local exploratory synthetic stock-survey-fleet pilot only. No remote writes, publication, merge or deposit. No real stock assessment or licensed survey claim.",
        "synthetic_stock": {
            "years": YEARS,
            "initial_biomass": B0,
            "carrying_capacity": CARRYING_CAPACITY,
            "intrinsic_growth": INTRINSIC_GROWTH,
            "reference_point": REFERENCE_POINT,
            "regimes": {
                "stable": "q_t = 1.0",
                "rising": "q_t = 1 + 0.025*year (technology/catchability increase)",
                "falling": "q_t = max(0.35, 1 - 0.020*year)",
            },
            "seeds_per_regime": SEEDS_PER_REGIME,
            "seed_base": SEED_BASE,
            "survey_noise_sd": 0.08,
            "cpue_noise_sd": 0.10,
            "dynamics": "B_next = max(0.01, B + r*B*(1-B/K) - catch); survey index = q_t*B*survey_noise; CPUE proxy = B*cpue_noise",
            "openmse_note": "openMSE was not downloaded; synthetic stock/survey process only.",
        },
        "policies": {
            "fixed_survey_threshold": "assume q=1; harvest rate = 0.04 + 0.24*clip((survey_index-20)/60,0,1); monitoring cost 1",
            "precautionary_threshold": "assume q=1 with conservative threshold: rate = 0.03 + 0.17*clip((survey_index-35)/65,0,1); monitoring cost 1",
            "joint_monitoring": "compare survey index with CPUE proxy; if |log(q_hat)|>0.12 use CPUE biomass proxy else survey index; standard harvest rate; monitoring cost 2",
        },
        "gate_checks": "known fixed-survey trajectory reproduced with zero noise; catchability diagnostic holds true biomass fixed while survey index changes and joint monitoring recovers q; trajectories finite and replay deterministic.",
        "limitations": [
            "Synthetic deterministic growth and catchability regimes; openMSE and licensed surveys were not used.",
            "CPUE is an idealized unbiased biomass proxy when catchability shift is detected; real CPUE has hyperstability and effort confounding.",
            "Three catchability regimes and 16 seeds each; no stock-specific claim.",
        ],
    }


def run_all() -> list[dict[str, Any]]:
    rows = []
    for regime in REGIMES:
        for seed_index in range(SEEDS_PER_REGIME):
            for policy in POLICIES:
                rows.append(simulate(regime, policy, seed_index))
    return rows


def summarize(rows: list[dict[str, Any]], diagnostics: dict[str, Any]) -> dict[str, Any]:
    regimes: dict[str, Any] = {}
    lookup = {}
    for regime in REGIMES:
        regime_rows = [row for row in rows if row["regime"] == regime]
        lookup[regime] = {}
        policies: dict[str, Any] = {}
        for policy in POLICIES:
            selected = [row for row in regime_rows if row["policy"] == policy]
            lookup[regime][policy] = selected
            policies[policy] = {
                "n": len(selected),
                "mean_years_below_reference": round(
                    statistics.fmean(row["years_below_reference"] for row in selected), 9
                ),
                "mean_final_biomass": round(
                    statistics.fmean(row["final_biomass"] for row in selected), 9
                ),
                "mean_biomass": round(
                    statistics.fmean(row["mean_biomass"] for row in selected), 9
                ),
                "mean_total_yield": round(
                    statistics.fmean(row["total_yield"] for row in selected), 9
                ),
                "mean_yield_cv": round(
                    statistics.fmean(row["yield_cv"] for row in selected), 9
                ),
                "mean_monitoring_cost": round(
                    statistics.fmean(row["mean_monitoring_cost"] for row in selected), 9
                ),
                "collapse_rate": round(
                    statistics.fmean(row["collapsed"] for row in selected), 9
                ),
            }
        paired = {}
        for left, right in (
            ("precautionary_threshold", "fixed_survey_threshold"),
            ("joint_monitoring", "fixed_survey_threshold"),
            ("joint_monitoring", "precautionary_threshold"),
        ):
            paired[f"{left}_minus_{right}"] = {}
            for metric in (
                "years_below_reference",
                "final_biomass",
                "total_yield",
                "yield_cv",
                "monitoring_cost",
            ):
                if metric == "monitoring_cost":
                    diffs = [
                        a["mean_monitoring_cost"] - b["mean_monitoring_cost"]
                        for a, b in zip(lookup[regime][left], lookup[regime][right])
                    ]
                else:
                    key = "mean_monitoring_cost" if metric == "monitoring_cost" else (
                        "total_yield" if metric == "total_yield" else (
                            "yield_cv" if metric == "yield_cv" else (
                                "final_biomass" if metric == "final_biomass" else "years_below_reference"
                            )
                        )
                    )
                    diffs = [
                        a[key] - b[key]
                        for a, b in zip(lookup[regime][left], lookup[regime][right])
                    ]
                paired[f"{left}_minus_{right}"][metric] = round(statistics.fmean(diffs), 9)
        regimes[regime] = {"policies": policies, "pairwise": paired}
    known_ref = known_trajectory_reference()
    sim_path: list[float] = []
    simulate(
        "stable", "fixed_survey_threshold", seed_index=0, noise_scale=0.0,
        years=4, biomass_path=sim_path,
    )
    known_error = max(abs(a - b) for a, b in zip(known_ref, sim_path, strict=True))
    numeric_keys = (
        "years_below_reference",
        "mean_biomass",
        "final_biomass",
        "total_yield",
        "mean_yield",
        "yield_cv",
        "mean_monitoring_cost",
        "min_biomass",
    )
    gate = {
        "trajectory_rows": len(rows),
        "all_finite": all(
            math.isfinite(row[key]) for row in rows for key in numeric_keys
        ),
        "known_trajectory_reproduced": known_error < 1e-12,
        "known_trajectory_max_error": known_error,
        "catchability_changes_survey_without_biomass_change": diagnostics[
            "catchability_changes_survey_without_biomass_change"
        ],
        "fixed_assumption_misreads_rising_catchability": diagnostics[
            "fixed_assumption_misreads_rising_catchability"
        ],
        "joint_recovers_catchability_noise_free": diagnostics[
            "joint_recovers_catchability_noise_free"
        ],
    }
    gate["pilot_gate_satisfied"] = (
        len(rows) == len(REGIMES) * SEEDS_PER_REGIME * len(POLICIES)
        and gate["all_finite"]
        and gate["catchability_changes_survey_without_biomass_change"]
        and gate["fixed_assumption_misreads_rising_catchability"]
        and gate["joint_recovers_catchability_noise_free"]
        and gate["known_trajectory_reproduced"]
    )
    return {
        "schema": "fisheries-pilot-analysis/v1",
        "unit_of_analysis": "synthetic 40-year stock trajectory (16 seeds x 3 regimes x 3 policies)",
        "regimes": regimes,
        "diagnostics": diagnostics,
        "gate_checks": gate,
    }


def write_report(path: Path, analysis: dict[str, Any]) -> None:
    gate = analysis["gate_checks"]
    lines = [
        "# Fisheries and changing ecosystems pilot",
        "",
        "Local exploratory synthetic stock-survey-fleet pilot for GNN Research Study 17. No remote write or public release occurred.",
        "",
        "## Gate checks",
        "",
        f"- Trajectory rows **{gate['trajectory_rows']}**; finite: **{gate['all_finite']}**; known fixed-survey trajectory reproduced: **{gate['known_trajectory_reproduced']}** (max error {gate['known_trajectory_max_error']:.1e}).",
        f"- Catchability varies without biomass change: **{gate['catchability_changes_survey_without_biomass_change']}**; fixed assumption misreads rising q: **{gate['fixed_assumption_misreads_rising_catchability']}**; joint q recovery noise-free: **{gate['joint_recovers_catchability_noise_free']}**.",
        "",
        "## Regime comparison (mean over 16 seeds per regime/policy)",
        "",
        "| Regime | Policy | Years below reference | Final biomass | Total yield | Yield CV | Monitoring cost/yr | Collapse rate |",
        "|---|---|---:|---:|---:|---:|---:|---:|",
    ]
    for regime in REGIMES:
        for policy in POLICIES:
            p = analysis["regimes"][regime]["policies"][policy]
            lines.append(
                f"| {regime} | {policy} | {p['mean_years_below_reference']:.2f} | "
                f"{p['mean_final_biomass']:.1f} | {p['mean_total_yield']:.1f} | "
                f"{p['mean_yield_cv']:.3f} | {p['mean_monitoring_cost']:.2f} | {p['collapse_rate']:.3f} |"
            )
    lines.extend(
        [
            "",
            "## Catchability diagnostic",
            "",
            "| Regime | q year 20 | True B | Survey index | Fixed apparent B | Joint q hat |",
            "|---|---:|---:|---:|---:|---:|",
        ]
    )
    for row in analysis["diagnostics"]["rows"]:
        lines.append(
            f"| {row['regime']} | {row['catchability_year20']:.3f} | {row['true_biomass']:.0f} | "
            f"{row['survey_index']:.1f} | {row['fixed_survey_apparent_biomass']:.1f} | {row['joint_q_hat']:.3f} |"
        )
    lines.extend(
        [
            "",
            "## Interpretation boundary",
            "",
            "Synthetic stock dynamics, deterministic catchability regimes and an idealized CPUE proxy; openMSE and real licensed surveys were not used. The diagnostic shows an easier observation can look like biomass growth if catchability is assumed fixed; no real stock-management claim follows.",
            "",
        ]
    )
    path.write_text("\n".join(lines), encoding="utf-8")


def generate_all(out_dir: Path) -> None:
    out_dir.mkdir(parents=True, exist_ok=False)
    rows = run_all()
    diagnostics = catchability_diagnostic()
    analysis = summarize(rows, diagnostics)
    write_json(out_dir / "protocol.json", collect_protocol())
    write_json(out_dir / "trajectory-results.json", rows)
    write_json(out_dir / "diagnostics.json", diagnostics)
    write_json(out_dir / "analysis.json", analysis)
    write_report(out_dir / "report.md", analysis)
    manifest_files = {}
    for path in sorted(out_dir.rglob("*")):
        if path.is_file() and path.name != "manifest.json":
            manifest_files[path.relative_to(out_dir).as_posix()] = {
                "sha256": sha256_file(path),
                "bytes": path.stat().st_size,
            }
    code_files = {}
    for folder in ("fisheries_study", "tests", "tools"):
        for path in sorted((ROOT / folder).glob("*.py")):
            code_files[path.relative_to(ROOT).as_posix()] = sha256_file(path)
    code_files["run.sh"] = sha256_file(ROOT / "run.sh")
    write_json(
        out_dir / "manifest.json",
        {
            "schema": "fisheries-manifest/v1",
            "created_by": "fisheries_study.study",
            "evidence_files": manifest_files,
            "code_files": code_files,
        },
    )


def verify_existing() -> dict[str, Any]:
    existing = EVIDENCE_DIR
    if not existing.is_dir():
        raise ValueError("Evidence directory missing")
    manifest = json.loads((existing / "manifest.json").read_text(encoding="utf-8"))
    for relative, expected in manifest["evidence_files"].items():
        if sha256_file(existing / relative) != expected["sha256"]:
            raise ValueError(f"Evidence changed: {relative}")
    code_files = manifest["code_files"]
    if existing == ROOT / "evidence":
        # The publication binds the original code. Check the current replay separately.
        receipt = json.loads((ROOT / "replay.json").read_text(encoding="utf-8"))
        if receipt["manifest_sha256"] != sha256_file(existing / "manifest.json"):
            raise ValueError("Published manifest changed")
        if receipt["code_files"].keys() != code_files.keys():
            raise ValueError("Replay code inventory changed")
        code_files = receipt["code_files"]
    for relative, expected in code_files.items():
        if sha256_file(ROOT / relative) != expected:
            raise ValueError(f"Code changed: {relative}")
    with tempfile.TemporaryDirectory(prefix="fisheries-replay-") as folder:
        replay = Path(folder) / "evidence"
        generate_all(replay)
        for relative in ("protocol.json", "trajectory-results.json", "diagnostics.json", "analysis.json", "report.md"):
            if (existing / relative).read_bytes() != (replay / relative).read_bytes():
                raise ValueError(f"Replay mismatch: {relative}")
    return {"ok": True, "evidence_files_checked": len(manifest["evidence_files"]), "replayed_files": 5, "manifest_sha256": sha256_file(existing / "manifest.json")}


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    sub = parser.add_subparsers(dest="command", required=True)
    run_parser = sub.add_parser("run")
    run_parser.add_argument("--out", type=Path, default=EVIDENCE_DIR)
    sub.add_parser("verify")
    args = parser.parse_args()
    if args.command == "run":
        target = args.out.resolve()
        if target.exists():
            raise SystemExit(f"Refusing to overwrite {target}")
        generate_all(target)
        print(f"Wrote evidence to {target}")
    else:
        print(json.dumps(verify_existing(), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
