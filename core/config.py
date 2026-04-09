# core/config.py
# Central config — change here, affects entire system

N_RUNS = 10_000          # Monte Carlo iterations per chain
RANDOM_SEED = 42
DEFAULT_SPEC_LIMIT = 0.20  # mm — assembly spec (override per joint in data)

# Sensitivity perturbation step
DELTA_SIGMA_FRAC = 0.10  # 10% reduction in σ per perturbation step

# GNN
GNN_HIDDEN_DIM = 64
GNN_NUM_LAYERS = 3
SYNTH_N_ASSEMBLIES = 500
SYNTH_PARTS_MIN = 3
SYNTH_PARTS_MAX = 8
