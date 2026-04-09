import pytest
from parsers.json_parser import load_assembly, assembly_to_dict
from simulation.failure_prob import analyze_assembly
from analytics.sensitivity import sensitivity_analysis

@pytest.fixture
def bracket_asm():
    raw = load_assembly("demo_data/bracket_assembly.json")
    return assembly_to_dict(raw)

def test_pfail_is_probability(bracket_asm):
    df = analyze_assembly(bracket_asm)
    for pfail in df["p_fail"]:
        assert 0.0 <= pfail <= 1.0

def test_high_risk_chain_detected(bracket_asm):
    df = analyze_assembly(bracket_asm)
    assert df.iloc[0]["p_fail"] > 0.10

def test_sensitivity_reduces_risk(bracket_asm):
    df = analyze_assembly(bracket_asm)
    worst_chain = df.iloc[0]["chain_ids"]
    df_sens = sensitivity_analysis(bracket_asm, worst_chain)
    assert df_sens.iloc[0]["risk_reduction"] >= 0.0

def test_output_columns(bracket_asm):
    df = analyze_assembly(bracket_asm)
    assert "p_fail" in df.columns
    assert "risk_level" in df.columns
    assert "chain" in df.columns