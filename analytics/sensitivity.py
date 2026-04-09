# analytics/sensitivity.py
import pandas as pd
from copy import deepcopy
from simulation.monte_carlo import sample_tolerances, propagate_chain, compute_pfail
from core.config import N_RUNS, DELTA_SIGMA_FRAC

def sensitivity_analysis(assembly: dict, chain: list, n_runs: int = N_RUNS) -> pd.DataFrame:
    """
    Compute ∂P(fail)/∂σᵢ for each part in the chain via finite perturbation.
    Returns DataFrame ranked by impact descending.
    """
    samples_base = sample_tolerances(assembly["parts"], n_runs)
    stack_base = propagate_chain(chain, samples_base)
    spec = assembly["global_spec"]
    pfail_base = compute_pfail(stack_base, spec)

    results = []
    for pid in chain:
        perturbed = deepcopy(assembly)
        orig_tol = perturbed["parts"][pid]["tolerance_mm"]
        new_tol = orig_tol * (1.0 - DELTA_SIGMA_FRAC)
        perturbed["parts"][pid]["tolerance_mm"] = new_tol

        samples_p = sample_tolerances(perturbed["parts"], n_runs)
        stack_p = propagate_chain(chain, samples_p)
        pfail_p = compute_pfail(stack_p, spec)

        delta = pfail_base - pfail_p
        part_name = assembly["parts"][pid]["name"]

        results.append({
            "part_id": pid,
            "part_name": part_name,
            "original_tolerance_mm": orig_tol,
            "tightened_tolerance_mm": round(new_tol, 4),
            "pfail_before": round(pfail_base, 4),
            "pfail_after": round(pfail_p, 4),
            "risk_reduction": round(delta, 4),
            "suggestion": _suggestion(part_name, orig_tol, new_tol, pfail_base, pfail_p),
        })

    df = pd.DataFrame(results).sort_values("risk_reduction", ascending=False)
    return df.reset_index(drop=True)

def _suggestion(name, orig, new, before, after) -> str:
    pct = round((before - after) / max(before, 1e-9) * 100, 1)
    return (
        f"Reducing {name} tolerance from ±{orig:.2f} mm to ±{new:.3f} mm "
        f"reduces failure probability from {before*100:.0f}% to {after*100:.0f}% "
        f"(↓ {pct}% relative risk reduction)"
    )