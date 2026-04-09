# main.py — run this directly for demo, no API needed
from parsers.json_parser import load_assembly, assembly_to_dict
from simulation.failure_prob import analyze_assembly
from analytics.sensitivity import sensitivity_analysis

def run_demo(path: str = "demo_data/bracket_assembly.json"):
    print(f"\n{'='*60}")
    print("  StackSafe — Assembly Tolerance Failure Predictor")
    print(f"  Input: {path}")
    print(f"{'='*60}\n")

    raw = load_assembly(path)
    asm = assembly_to_dict(raw)

    print(f"Assembly: {asm['name']}")
    print(f"Parts: {len(asm['parts'])}  |  Joints: {len(asm['joints'])}\n")

    df = analyze_assembly(asm)
    print("RANKED JOINT RISK OUTPUT:")
    print(df[["chain", "p_fail", "risk_level", "spec_limit_mm"]].to_string(index=False))

    worst = df.iloc[0]
    print(f"\nSENSITIVITY ANALYSIS — worst chain: {worst['chain']}")
    print(f"Baseline P(fail): {worst['p_fail']*100:.1f}%\n")

    df_sens = sensitivity_analysis(asm, worst["chain_ids"])
    for _, row in df_sens.iterrows():
        print(f"  → {row['suggestion']}")

    print(f"\n{'='*60}")
    print("Top fix: " + df_sens.iloc[0]["suggestion"])
    print(f"{'='*60}\n")

if __name__ == "__main__":
    run_demo()