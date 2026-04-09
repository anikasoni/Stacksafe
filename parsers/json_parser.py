# parsers/json_parser.py
import json
from pathlib import Path

def load_assembly(path: str) -> dict:
    """
    Load and validate a JSON assembly file.
    Returns dict with keys: assembly_name, spec_limit_mm, parts, joints
    """
    data = json.loads(Path(path).read_text())
    _validate(data)
    return data

def _validate(data: dict):
    required = {"assembly_name", "parts", "joints"}
    missing = required - set(data.keys())
    if missing:
        raise ValueError(f"Assembly JSON missing keys: {missing}")
    for p in data["parts"]:
        assert "id" in p and "tolerance_mm" in p and "nominal_mm" in p, \
            f"Part missing fields: {p}"
    for j in data["joints"]:
        assert "id" in j and "from" in j and "to" in j, \
            f"Joint missing fields: {j}"

def assembly_to_dict(data: dict) -> dict:
    """Normalize into internal representation."""
    parts = {p["id"]: p for p in data["parts"]}
    joints = {j["id"]: j for j in data["joints"]}
    return {
        "name": data["assembly_name"],
        "global_spec": data.get("spec_limit_mm", 0.20),
        "parts": parts,
        "joints": joints,
    }