#!/usr/bin/env python3
"""
Portable Schema Integrity, YAML Parity & Runtime Roundtable Turn Linter (v1.0)
for the Civilized Society Project (The Living Baseline / Universal BIOTA Charter).

Usage:
  # Full spec + markdown audit + YAML mirror generation:
  python tools/validate_biota_spec.py

  # Runtime gatekeeper for any LLM agent's JSON turn payload during Rounds R0..R6:
  python tools/validate_biota_spec.py --lint-turn path/to/agent_turn.json
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
MD_PATH = REPO_ROOT / "docs" / "BIOTA_Living_Baseline_PreDraft_v1.0.md"
README_PATH = REPO_ROOT / "README.md"
JSON_PATH = REPO_ROOT / "spec" / "biota_roundtable_spec.v1.0.json"
YAML_PATH = REPO_ROOT / "spec" / "biota_roundtable_spec.v1.0.yaml"

VALID_ROUNDS = {"R0", "R1", "R2", "R3", "R4", "R5", "R6"}
VALID_HYGIENE = {"PASS", "QUARANTINED_FAILURE_ANALYSIS", "FAIL_REWRITE_REQUIRED"}
VALID_EDGES = {"SUPPORTS", "CHALLENGES", "PATCHES", "DEPENDS_ON", "VETOES"}


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def emit_yaml_from_json(data: object, out_path: Path) -> str:
    import yaml  # type: ignore

    text = yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=100)
    out_path.write_text(text, encoding="utf-8")
    reloaded = yaml.safe_load(text)
    assert reloaded == data, "YAML round-trip mismatch against JSON SSOT!"
    return "pyyaml_roundtrip_verified"


def lint_text(text: str, patterns: list[str]) -> list[dict]:
    hits = []
    for pat in patterns:
        for m in re.finditer(pat, text, flags=re.IGNORECASE):
            line_no = text.count("\n", 0, m.start()) + 1
            hits.append({"pattern": pat, "match": m.group(0), "line": line_no})
    return hits


def validate_turn_payload(turn: dict, spec: dict) -> dict:
    errors: list[str] = []
    schema = spec["roundtable_protocol"]["turn_payload_json_schema"]
    required = set(schema["required"])
    keys = set(turn.keys())

    missing = sorted(required - keys)
    extra = sorted(keys - required)
    if missing:
        errors.append(f"Missing required fields: {missing}")
    if extra:
        errors.append(f"Unexpected extra fields (additionalProperties=false): {extra}")

    if turn.get("round_id") not in VALID_ROUNDS:
        errors.append(f"Invalid round_id: {turn.get('round_id')}")
    if not re.fullmatch(r"Agent-(0[1-9]|10)", str(turn.get("anonymized_agent_id", ""))):
        errors.append(f"Invalid anonymized_agent_id: {turn.get('anonymized_agent_id')}")
    if not isinstance(turn.get("tier"), int) or not (1 <= turn["tier"] <= 4):
        errors.append(f"Invalid tier: {turn.get('tier')}")
    if not re.fullmatch(r"R(0[1-9]|10)", str(turn.get("role_id", ""))):
        errors.append(f"Invalid role_id: {turn.get('role_id')}")
    if turn.get("lexical_hygiene_status") not in VALID_HYGIENE:
        errors.append(f"Invalid lexical_hygiene_status: {turn.get('lexical_hygiene_status')}")
    if not isinstance(turn.get("bias_disclosure"), str) or len(turn["bias_disclosure"]) < 20:
        errors.append("bias_disclosure must be a string with minLength >= 20")

    claims = turn.get("claims")
    if not isinstance(claims, list) or len(claims) < 1:
        errors.append("claims must be a non-empty array")
    else:
        for i, c in enumerate(claims):
            for req in ("claim_id", "statement", "biophysical_grounding", "falsification_test"):
                if not isinstance(c, dict) or not isinstance(c.get(req), str) or not c[req].strip():
                    errors.append(f"claims[{i}] missing non-empty string field '{req}'")

    edges = turn.get("graph_edges")
    if not isinstance(edges, list):
        errors.append("graph_edges must be an array")
    else:
        for i, e in enumerate(edges):
            if not isinstance(e, dict) or e.get("edge_type") not in VALID_EDGES:
                errors.append(f"graph_edges[{i}] has invalid edge_type")
            for req in ("target_claim_id", "rationale"):
                if not isinstance(e, dict) or not isinstance(e.get(req), str) or not e[req].strip():
                    errors.append(f"graph_edges[{i}] missing non-empty '{req}'")

    ci = turn.get("confidence_interval")
    if (
        not isinstance(ci, list)
        or len(ci) != 2
        or not all(isinstance(x, (int, float)) and 0.0 <= float(x) <= 1.0 for x in ci)
        or float(ci[0]) > float(ci[1])
    ):
        errors.append("confidence_interval must be [low, high] with 0.0 <= low <= high <= 1.0")

    linter_cfg = spec["lexical_hygiene_linter"]
    all_banned = linter_cfg["retired_source_patterns"] + linter_cfg["banned_legacy_framing_patterns"]
    lexical_hits = lint_text(json.dumps(turn, ensure_ascii=False), all_banned)

    passed = (len(errors) == 0) and (len(lexical_hits) == 0)
    return {
        "turn_validation_status": "PASS_ADMIT_TO_CLAIM_GRAPH" if passed else "FAIL_REWRITE_REQUIRED",
        "schema_errors": errors,
        "lexical_hygiene_hits": lexical_hits,
        "preferred_neutral_primitives": linter_cfg["preferred_neutral_primitives"] if lexical_hits else {},
    }


def run_full_spec_audit() -> int:
    spec = json.loads(JSON_PATH.read_text(encoding="utf-8"))
    md_text = MD_PATH.read_text(encoding="utf-8")
    readme_text = README_PATH.read_text(encoding="utf-8") if README_PATH.exists() else ""

    axioms = spec["biota_framework"]["axioms"]
    rights = spec["biota_framework"]["multi_scale_rights_tiers"]
    distinctions = spec["biota_framework"]["biota_ethical_distinction_matrix"]
    envelope = spec["biota_framework"]["allostatic_operating_envelope"]
    pillars = spec["biota_framework"]["civilizational_pillars"]
    patches = spec["biota_framework"]["structural_hardening_patches"]
    fms = spec["biota_framework"]["historical_failure_modes"]
    objections = spec["naming_architecture"]["everyday_objection_playbook"]
    tiers = spec["roundtable_protocol"]["tiers"]
    roles = [r for t in tiers for r in t["roles"]]
    attacks = spec["roundtable_protocol"]["red_team_attack_suite"]
    rounds = spec["roundtable_protocol"]["rounds"]
    prompts = spec["roundtable_protocol"]["seed_debate_prompts"]

    assert len(axioms) == 10
    assert len(rights) == 5
    assert len(distinctions) == 3
    assert len(envelope) == 3
    assert len(pillars) == 6
    assert len(patches) == 5
    assert len(fms) == 10
    assert len(objections) == 6
    assert len(tiers) == 4
    assert len(roles) == 10
    assert len({r["role_id"] for r in roles}) == 10
    assert len({r["model_slot"] for r in roles}) == 10
    assert all(r.get("system_prompt_template") for r in roles)
    assert len(attacks) == 10
    assert len(rounds) == 7
    assert all(rd.get("orchestration_prompt") for rd in rounds)
    assert len(prompts) == 12

    yaml_status = emit_yaml_from_json(spec, YAML_PATH)

    linter_cfg = spec["lexical_hygiene_linter"]
    all_banned = linter_cfg["retired_source_patterns"] + linter_cfg["banned_legacy_framing_patterns"]
    md_hits = lint_text(md_text, all_banned)
    readme_hits = lint_text(readme_text, all_banned)
    spec_without_linter = {k: v for k, v in spec.items() if k != "lexical_hygiene_linter"}
    json_hits = lint_text(json.dumps(spec_without_linter, ensure_ascii=False), all_banned)

    # Personal path / leak hygiene check across public repo files
    leak_patterns = [r"C:\\Users\\", r"file:///C:/Users/", r"\.gemini\\antigravity"]
    leak_hits = {}
    for p in (README_PATH, MD_PATH, JSON_PATH, YAML_PATH):
        if p.exists():
            lh = lint_text(p.read_text(encoding="utf-8"), leak_patterns)
            if lh:
                leak_hits[p.name] = lh

    clean = (len(md_hits) == 0 and len(readme_hits) == 0 and len(json_hits) == 0 and len(leak_hits) == 0)
    report = {
        "spec_version": spec["spec_version"],
        "status": spec["status"],
        "structural_integrity": "PASS",
        "counts": {
            "axioms": len(axioms),
            "rights_tiers": len(rights),
            "biota_distinction_classes": len(distinctions),
            "allostatic_states": len(envelope),
            "civilizational_pillars": len(pillars),
            "hardening_patches": len(patches),
            "historical_failure_modes": len(fms),
            "everyday_objections": len(objections),
            "roundtable_tiers": len(tiers),
            "roundtable_roles_with_prompts": len(roles),
            "red_team_attack_vectors": len(attacks),
            "debate_rounds_with_prompts": len(rounds),
            "seed_debate_prompts": len(prompts),
        },
        "yaml_mirror_status": yaml_status,
        "lexical_hygiene_audit": {
            "markdown_hits": len(md_hits),
            "readme_hits": len(readme_hits),
            "json_non_linter_hits": len(json_hits),
            "personal_path_leak_hits": leak_hits,
            "status": "PASS_ZERO_CONTAMINATION_AND_ZERO_LEAKS" if clean else "FAIL_AUDIT_HITS_DETECTED",
        },
        "sha256_digests": {
            README_PATH.name: sha256_file(README_PATH),
            MD_PATH.name: sha256_file(MD_PATH),
            JSON_PATH.name: sha256_file(JSON_PATH),
            YAML_PATH.name: sha256_file(YAML_PATH),
        },
    }
    print(json.dumps(report, indent=2))
    return 0 if clean else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate BIOTA v1.0 spec or lint an individual LLM roundtable turn.")
    parser.add_argument("--lint-turn", type=Path, default=None, help="Path to an agent turn JSON payload to validate.")
    args = parser.parse_args()

    if args.lint_turn is not None:
        spec = json.loads(JSON_PATH.read_text(encoding="utf-8"))
        turn = json.loads(args.lint_turn.read_text(encoding="utf-8"))
        res = validate_turn_payload(turn, spec)
        print(json.dumps(res, indent=2))
        return 0 if res["turn_validation_status"] == "PASS_ADMIT_TO_CLAIM_GRAPH" else 2

    return run_full_spec_audit()


if __name__ == "__main__":
    sys.exit(main())
