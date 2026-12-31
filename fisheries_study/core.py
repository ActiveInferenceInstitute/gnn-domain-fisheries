"""Synthetic stock, survey catchability and fleet policy pilot for Study 17."""

from __future__ import annotations

import math
import random

YEARS = 40
B0 = 80.0
CARRYING_CAPACITY = 100.0
INTRINSIC_GROWTH = 0.45
REFERENCE_POINT = 40.0
REGIMES = ("stable", "rising", "falling")
POLICIES = ("fixed_survey_threshold", "precautionary_threshold", "joint_monitoring")
SEEDS_PER_REGIME = 16
SEED_BASE = 17100


def catchability(regime: str, year: int) -> float:
    if regime == "stable":
        return 1.0
    if regime == "rising":
        return 1.0 + 0.025 * year
    if regime == "falling":
        return max(0.35, 1.0 - 0.020 * year)
    raise ValueError(f"Unknown catchability regime {regime}")


def _clip(value: float, low: float, high: float) -> float:
    return max(low, min(high, value))


def simulate(
    regime: str,
    policy: str,
    seed_index: int = 0,
    noise_scale: float = 1.0,
    years: int = YEARS,
    *,
    biomass_path: list[float] | None = None,
) -> dict:
    if policy not in POLICIES:
        raise ValueError(f"Unknown policy {policy}")
    rng = random.Random(SEED_BASE + REGIMES.index(regime) * 1000 + seed_index)
    survey_noise = [max(0.25, 1.0 + noise_scale * rng.gauss(0.0, 0.08)) for _ in range(years)]
    cpue_noise = [max(0.25, 1.0 + noise_scale * rng.gauss(0.0, 0.10)) for _ in range(years)]
    biomass = B0
    if biomass_path is not None:
        biomass_path.append(biomass)
    biomass_values = []
    yields = []
    below = 0
    cost = 0.0
    collapsed = False
    for year in range(years):
        q_true = catchability(regime, year)
        survey_index = q_true * biomass * survey_noise[year]
        cpue_index = biomass * cpue_noise[year]
        if policy == "fixed_survey_threshold":
            estimated = survey_index
            rate = 0.04 + 0.24 * _clip((estimated - 20.0) / 60.0, 0.0, 1.0)
            cost += 1.0
        elif policy == "precautionary_threshold":
            estimated = survey_index
            rate = 0.03 + 0.17 * _clip((estimated - 35.0) / 65.0, 0.0, 1.0)
            cost += 1.0
        else:
            cpue_biomass = max(0.001, cpue_index)
            q_hat = max(0.001, survey_index / cpue_biomass)
            estimated = cpue_biomass if abs(math.log(q_hat)) > 0.12 else survey_index
            rate = 0.04 + 0.24 * _clip((estimated - 20.0) / 60.0, 0.0, 1.0)
            cost += 2.0
        catch = min(biomass, rate * biomass)
        yields.append(catch)
        biomass_values.append(biomass)
        biomass = max(
            0.01,
            biomass + INTRINSIC_GROWTH * biomass * (1.0 - biomass / CARRYING_CAPACITY) - catch,
        )
        if biomass_path is not None:
            biomass_path.append(biomass)
        if biomass < REFERENCE_POINT:
            below += 1
        if biomass < 10.0:
            collapsed = True
    mean_yield = sum(yields) / years
    variance = sum((value - mean_yield) ** 2 for value in yields) / years
    return {
        "years": years,
        "regime": regime,
        "policy": policy,
        "seed_index": seed_index,
        "years_below_reference": below,
        "mean_biomass": round(sum(biomass_values) / years, 9),
        "final_biomass": round(biomass, 9),
        "total_yield": round(sum(yields), 9),
        "mean_yield": round(mean_yield, 9),
        "yield_cv": round(math.sqrt(variance) / mean_yield if mean_yield > 0 else 0.0, 9),
        "mean_monitoring_cost": round(cost / years, 9),
        "collapsed": int(collapsed),
        "min_biomass": round(min(biomass_values), 9),
    }


def known_trajectory_reference() -> list[float]:
    """Independent recurrence for first five states, stable q=1, zero noise."""
    biomass = B0
    values = [biomass]
    for _ in range(4):
        estimated = biomass
        rate = 0.04 + 0.24 * _clip((estimated - 20.0) / 60.0, 0.0, 1.0)
        catch = min(biomass, rate * biomass)
        biomass = max(
            0.01,
            biomass + INTRINSIC_GROWTH * biomass * (1.0 - biomass / CARRYING_CAPACITY) - catch,
        )
        values.append(biomass)
    return values


def catchability_diagnostic() -> dict:
    true_biomass = 100.0
    rows = []
    for regime in REGIMES:
        q20 = catchability(regime, 19)
        survey_index = q20 * true_biomass
        fixed_estimate = survey_index
        cpue_proxy = true_biomass
        q_hat = survey_index / cpue_proxy
        rows.append(
            {
                "regime": regime,
                "true_biomass": true_biomass,
                "catchability_year20": round(q20, 9),
                "survey_index": round(survey_index, 9),
                "fixed_survey_apparent_biomass": round(fixed_estimate, 9),
                "joint_q_hat": round(q_hat, 9),
                "fixed_biomass_error": round(fixed_estimate - true_biomass, 9),
                "joint_biomass_proxy_error": round(cpue_proxy - true_biomass, 9),
            }
        )
    return {
        "true_biomass_held_fixed": true_biomass,
        "rows": rows,
        "catchability_changes_survey_without_biomass_change": all(
            row["survey_index"] != true_biomass for row in rows if row["regime"] != "stable"
        ),
        "fixed_assumption_misreads_rising_catchability": rows[1]["fixed_biomass_error"] > 0,
        "joint_recovers_catchability_noise_free": all(
            abs(row["joint_q_hat"] - row["catchability_year20"]) < 1e-9 for row in rows
        ),
    }
