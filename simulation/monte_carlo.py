# simulation/monte_carlo.py
import numpy as np
from core.config import N_RUNS, RANDOM_SEED

rng = np.random.default_rng(RANDOM_SEED)

def sample_tolerances(parts: dict, n_runs: int = N_RUNS) -> dict:
    """
    Sample each part's tolerance as N(0, σ) across n_runs.
    Returns {part_id: array of shape (n_runs,)}
    """
    samples = {}
    for pid, part in parts.items():
        sigma = part["tolerance_mm"] / 3.0  # ±3σ = tolerance band
        samples[pid] = rng.normal(loc=0.0, scale=sigma, size=n_runs)
    return samples

def propagate_chain(chain: list, samples: dict) -> np.ndarray:
    """
    RSS propagation across a tolerance chain.
    chain: list of part IDs
    Returns array of shape (n_runs,) — the stack-up per run
    """
    stack = np.zeros(len(next(iter(samples.values()))))
    for pid in chain:
        stack = np.sqrt(stack**2 + samples[pid]**2)
    return stack

def compute_pfail(stack: np.ndarray, spec_limit: float) -> float:
    """P(fail) = fraction of runs exceeding spec."""
    return float(np.mean(np.abs(stack) > spec_limit))