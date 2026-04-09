from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Any
from parsers.json_parser import assembly_to_dict
from simulation.failure_prob import analyze_assembly
from analytics.sensitivity import sensitivity_analysis

app = FastAPI(title="StackSafe API", version="1.0.0")

class AssemblyInput(BaseModel):
    assembly: dict[str, Any]

@app.get("/health")
def health():
    return {"status": "ok", "service": "StackSafe"}

@app.post("/analyze")
def analyze(payload: AssemblyInput):
    try:
        asm = assembly_to_dict(payload.assembly)
        df = analyze_assembly(asm)
        return {
            "assembly_name": asm["name"],
            "n_chains_analyzed": len(df),
            "results": df.to_dict(orient="records"),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/sensitivity")
def sensitivity(payload: AssemblyInput):
    try:
        asm = assembly_to_dict(payload.assembly)
        df_risk = analyze_assembly(asm)
        if df_risk.empty:
            raise ValueError("No chains found")
        worst_chain = df_risk.iloc[0]["chain_ids"]
        df_sens = sensitivity_analysis(asm, worst_chain)
        return {
            "worst_chain": df_risk.iloc[0]["chain"],
            "p_fail_baseline": df_risk.iloc[0]["p_fail"],
            "sensitivity": df_sens.to_dict(orient="records"),
        }
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))