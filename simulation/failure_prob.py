# simulation/failure_prob.py
from simulation.graph_builder import build_graph, get_tolerance_chains
from simulation.monte_carlo import sample_tolerances, propagate_chain, compute_pfail
from core.config import N_RUNS
import pandas as pd

def analyze_assembly(assembly: dict, n_runs: int = N_RUNS) -> pd.DataFrame:
    """
    Full pipeline: graph → chains → Monte Carlo → P(fail) per joint.
    Returns DataFrame sorted by P(fail) descending.
    """
    G = build_graph(assembly)
    chains = get_tolerance_chains(G)
    samples = sample_tolerances(assembly["parts"], n_runs)

    results = []
    for chain in chains:
        if len(chain) < 2:
            continue

        stack = propagate_chain(chain, samples)

        edges = list(zip(chain[:-1], chain[1:]))
        spec = assembly["global_spec"]
        for u, v in edges:
            edge_data = G.get_edge_data(u, v, default={})
            spec = edge_data.get("spec_limit_mm", spec)

        pfail = compute_pfail(stack, spec)
        chain_str = " → ".join(
            assembly["parts"][pid]["name"] for pid in chain
        )

        results.append({
            "chain": chain_str,
            "chain_ids": chain,
            "n_parts": len(chain),
            "spec_limit_mm": spec,
            "p_fail": pfail,
            "risk_level": _risk_label(pfail),
        })

    df = pd.DataFrame(results).sort_values("p_fail", ascending=False)
    return df.reset_index(drop=True)

def _risk_label(pfail: float) -> str:
    if pfail >= 0.50:
        return "CRITICAL"
    if pfail >= 0.20:
        return "HIGH"
    if pfail >= 0.05:
        return "MEDIUM"
    return "LOW"