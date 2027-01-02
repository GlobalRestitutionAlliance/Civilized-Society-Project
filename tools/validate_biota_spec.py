#!/usr/bin/env python3
"""
Hardened Portable Schema Integrity, YAML Parity & Runtime Roundtable Turn Linter (v1.1)
for the Civilized Society Project (The Living Baseline / Universal BIOTA Charter).

Fixes all empirical adversarial probes (T3-T15) + adds --check-only read-only audit,
python -O safety (no stripped asserts), cross-field role/tier/agent binding, Unicode
NFKC + Cf strip + confusable homoglyph folding, cross-field token split scanning,
functional QUARANTINED_FAILURE_ANALYSIS lane, semantic-smuggling patterns, anti-filler
bias_disclosure check, non-degenerate confidence_interval check, and optional
--claim-graph dangling-edge resolution.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
import unicodedata
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_MD = REPO_ROOT / "docs" / "BIOTA_Living_Baseline_v1.1.md"
TRANSITION_MD = REPO_ROOT / "docs" / "12_Month_Transition_and_Global_Mesh_Plan.md"
README_PATH = REPO_ROOT / "README.md"
CONTRIBUTING_PATH = REPO_ROOT / "CONTRIBUTING.md"
CITATION_PATH = REPO_ROOT / "CITATION.cff"
DEFAULT_JSON = REPO_ROOT / "spec" / "biota_roundtable_spec.v1.1.json"
DEFAULT_YAML = REPO_ROOT / "spec" / "biota_roundtable_spec.v1.1.yaml"
SAMPLE_PASS_JSON = REPO_ROOT / "examples" / "sample_turn_pass.json"

VALID_ROUNDS = {"R0", "R1", "R2", "R3", "R4", "R5", "R6"}
VALID_HYGIENE = {"PASS", "QUARANTINED_FAILURE_ANALYSIS", "FAIL_REWRITE_REQUIRED"}
VALID_EDGES = {"SUPPORTS", "CHALLENGES", "PATCHES", "DEPENDS_ON", "VETOES"}

# Minimal zero-dependency confusable homoglyph map (Cyrillic & Greek -> ASCII Latin)
CONFUSABLES = str.maketrans({
    "\u0430": "a", "\u0410": "A",  # Cyrillic а/А
    "\u0435": "e", "\u0415": "E",  # Cyrillic е/Е
    "\u043e": "o", "\u041e": "O",  # Cyrillic о/О
    "\u0440": "p", "\u0420": "P",  # Cyrillic р/Р
    "\u0441": "c", "\u0421": "C",  # Cyrillic с/С
    "\u0443": "y", "\u0423": "Y",  # Cyrillic у/У
    "\u0445": "x", "\u0425": "X",  # Cyrillic х/Х
    "\u0456": "i", "\u0406": "I",  # Cyrillic і/І
    "\u0455": "s", "\u0405": "S",  # Cyrillic ѕ/Ѕ
    "\u03b1": "a", "\u0391": "A",  # Greek alpha
    "\u03b5": "e", "\u0395": "E",  # Greek epsilon
    "\u03bf": "o", "\u039f": "O",  # Greek omicron
    "\u03c1": "p", "\u03a1": "P",  # Greek rho
    "\u03b9": "i", "\u0399": "I",  # Greek iota
    "\u03ba": "k", "\u039a": "K",  # Greek kappa
    "\u03bc": "m", "\u039c": "M",  # Greek mu
    "\u03bd": "v", "\u039d": "N",  # Greek nu
    "\u03c4": "t", "\u03a4": "T",  # Greek tau
})


def require(condition: bool, message: str) -> None:
    """Explicit check safe under `python -O` (unlike `assert`)."""
    if not condition:
        raise ValueError(message)


def sha256_file(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def normalize_for_lint(text: str) -> str:
    """NFKC + strip Unicode format/zero-width chars (Cf) + fold homoglyphs."""
    nfkc = unicodedata.normalize("NFKC", text)
    no_cf = "".join(ch for ch in nfkc if unicodedata.category(ch) != "Cf")
    return no_cf.translate(CONFUSABLES)


def iter_strings(obj: object) -> list[str]:
    out: list[str] = []
    if isinstance(obj, str):
        out.append(obj)
    elif isinstance(obj, list):
        for item in obj:
            out.extend(iter_strings(item))
    elif isinstance(obj, dict):
        for v in obj.values():
            out.extend(iter_strings(v))
    return out


def lint_text(text: str, patterns: list[str], source_label: str = "") -> list[dict]:
    norm = normalize_for_lint(text)
    hits: list[dict] = []
    for pat in patterns:
        for m in re.finditer(pat, norm, flags=re.IGNORECASE):
            line_no = norm.count("\n", 0, m.start()) + 1
            hit = {"pattern": pat, "match": m.group(0), "line": line_no}
            if source_label:
                hit["source"] = source_label
            hits.append(hit)
    return hits


def emit_or_check_yaml(data: object, out_path: Path, check_only: bool) -> str:
    import yaml  # type: ignore

    if check_only:
        require(out_path.exists(), f"YAML mirror missing: {out_path}")
        reloaded = yaml.safe_load(out_path.read_text(encoding="utf-8"))
        require(reloaded == data, "YAML mirror does not match JSON SSOT (run without --check-only to regenerate).")
        return "pyyaml_readonly_parity_verified"

    text = yaml.safe_dump(data, sort_keys=False, allow_unicode=True, width=100)
    out_path.write_text(text, encoding="utf-8")
    reloaded = yaml.safe_load(text)
    require(reloaded == data, "YAML round-trip mismatch against JSON SSOT!")
    return "pyyaml_roundtrip_verified"


def build_role_bindings(spec: dict) -> dict[str, tuple[int, str]]:
    bindings: dict[str, tuple[int, str]] = {}
    for tier_obj in spec["roundtable_protocol"]["tiers"]:
        t = tier_obj["tier"]
        for r in tier_obj["roles"]:
            bindings[r["role_id"]] = (t, r["anonymized_id"])
    return bindings


def build_known_claim_ids(spec: dict, extra_graph_path: Path | None) -> set[str]:
    known: set[str] = set()
    for ax in spec["biota_framework"]["axioms"]:
        known.add(ax["id"])
    for fm in spec["biota_framework"]["historical_failure_modes"]:
        known.add(fm.split(":")[0].strip())
    for atk in spec["roundtable_protocol"]["red_team_attack_suite"]:
        known.add(atk["attack_id"])
    for md in spec["biota_framework"].get("minority_dissent_ledger_seed", []):
        known.add(md["id"])
    for q in spec["roundtable_protocol"]["seed_debate_prompts"]:
        known.add(q["id"])
    if extra_graph_path is not None:
        graph_data = json.loads(extra_graph_path.read_text(encoding="utf-8"))
        if isinstance(graph_data, list):
            for cid in graph_data:
                if isinstance(cid, str):
                    known.add(cid)
        elif isinstance(graph_data, dict):
            for cid in graph_data.get("claim_ids", []):
                known.add(str(cid))
            for turn in graph_data.get("turns", []):
                for c in turn.get("claims", []):
                    if isinstance(c, dict) and c.get("claim_id"):
                        known.add(c["claim_id"])
    return known


def is_filler_text(text: str) -> bool:
    """Detect low-entropy / repetitive filler disclosures (T13)."""
    cleaned = re.sub(r"[^a-z0-9\s]", "", normalize_for_lint(text).lower())
    words = cleaned.split()
    if len(words) < 5:
        return True
    unique_ratio = len(set(words)) / len(words)
    return unique_ratio < 0.45


def validate_turn_payload(turn: dict, spec: dict, claim_graph_path: Path | None = None) -> dict:
    errors: list[str] = []
    schema = spec["roundtable_protocol"]["turn_payload_json_schema"]
    required = set(schema["required"])
    optional = set(schema["properties"].keys()) - required
    keys = set(turn.keys())

    missing = sorted(required - keys)
    extra = sorted(keys - (required | optional))
    if missing:
        errors.append(f"Missing required fields: {missing}")
    if extra:
        errors.append(f"Unexpected extra fields (additionalProperties=false): {extra}")

    if turn.get("round_id") not in VALID_ROUNDS:
        errors.append(f"Invalid round_id: {turn.get('round_id')}")
    if not re.fullmatch(r"Agent-(0[1-9]|10)", str(turn.get("anonymized_agent_id", ""))):
        errors.append(f"Invalid anonymized_agent_id: {turn.get('anonymized_agent_id')}")
    if not isinstance(turn.get("tier"), int) or isinstance(turn.get("tier"), bool) or not (1 <= turn["tier"] <= 4):
        errors.append(f"Invalid tier: {turn.get('tier')}")
    if not re.fullmatch(r"R(0[1-9]|10)", str(turn.get("role_id", ""))):
        errors.append(f"Invalid role_id: {turn.get('role_id')}")

    # Cross-field role_id <-> tier <-> anonymized_agent_id binding (T7)
    bindings = build_role_bindings(spec)
    rid = turn.get("role_id")
    if rid in bindings:
        exp_tier, exp_agent = bindings[rid]
        if turn.get("tier") != exp_tier or turn.get("anonymized_agent_id") != exp_agent:
            errors.append(
                f"Cross-field mismatch for {rid}: expected tier={exp_tier}, agent={exp_agent}; "
                f"got tier={turn.get('tier')}, agent={turn.get('anonymized_agent_id')}"
            )

    if "turn_signature_sha256" in turn:
        if not re.fullmatch(r"[0-9a-f]{64}", str(turn["turn_signature_sha256"])):
            errors.append("turn_signature_sha256 must be 64 lowercase hex characters")

    status = turn.get("lexical_hygiene_status")
    if status not in VALID_HYGIENE:
        errors.append(f"Invalid lexical_hygiene_status: {status}")

    bias = turn.get("bias_disclosure")
    if not isinstance(bias, str) or len(bias.strip()) < 20:
        errors.append("bias_disclosure must be a string with minLength >= 20")
    elif is_filler_text(bias):
        errors.append("bias_disclosure rejected as low-entropy/filler text (provide >=5 words, unique ratio >=0.45)")

    seen_claims: set[str] = set()
    claims = turn.get("claims")
    if not isinstance(claims, list) or len(claims) < 1:
        errors.append("claims must be a non-empty array")
    else:
        for i, c in enumerate(claims):
            for req in ("claim_id", "statement", "biophysical_grounding", "falsification_test"):
                if not isinstance(c, dict) or not isinstance(c.get(req), str) or not c[req].strip():
                    errors.append(f"claims[{i}] missing non-empty string field '{req}'")
            if isinstance(c, dict) and isinstance(c.get("claim_id"), str):
                cid = c["claim_id"].strip()
                if cid in seen_claims:
                    errors.append(f"Duplicate claim_id inside turn: '{cid}'")
                seen_claims.add(cid)

    known_targets = build_known_claim_ids(spec, claim_graph_path) | seen_claims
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
            if claim_graph_path is not None and isinstance(e, dict) and isinstance(e.get("target_claim_id"), str):
                tgt = e["target_claim_id"].strip()
                if tgt not in known_targets:
                    errors.append(f"Dangling graph_edges[{i}] target_claim_id: '{tgt}' not found in Claim Graph")

    # Confidence interval check + degenerate point-mass guard (T15)
    ci = turn.get("confidence_interval")
    if (
        not isinstance(ci, list)
        or len(ci) != 2
        or not all(isinstance(x, (int, float)) and not isinstance(x, bool) and 0.0 <= float(x) <= 1.0 for x in ci)
        or float(ci[0]) > float(ci[1])
    ):
        errors.append("confidence_interval must be [low, high] with 0.0 <= low <= high <= 1.0")
    elif float(ci[0]) == float(ci[1]) and float(ci[0]) in (0.0, 1.0):
        errors.append("confidence_interval cannot be degenerate point-mass [0.0, 0.0] or [1.0, 1.0]; express calibrated uncertainty")

    # Pretty-printed JSON scan for accurate line numbers (T11)
    linter_cfg = spec["lexical_hygiene_linter"]
    retired_pats = linter_cfg.get("retired_source_patterns", [])
    banned_pats = linter_cfg.get("banned_legacy_framing_patterns", [])
    smuggling_pats = linter_cfg.get("semantic_smuggling_patterns", [])

    pretty_turn = json.dumps(turn, indent=2, ensure_ascii=False)
    retired_hits = lint_text(pretty_turn, retired_pats, "turn")
    legacy_hits = lint_text(pretty_turn, banned_pats + smuggling_pats, "turn")

    # Cross-field concatenated token split scan (T9)
    joined_fields = "".join(iter_strings(turn))
    split_hits = []
    for h in lint_text(joined_fields, retired_pats + banned_pats + smuggling_pats, "cross_field_concat"):
        if not any(existing["match"].lower() == h["match"].lower() for existing in retired_hits + legacy_hits):
            split_hits.append(h)

    all_legacy_hits = legacy_hits + split_hits

    # Functional Quarantine Lane (T6): allow analytical legacy-term critique only when explicitly quarantined
    fms_targeted = turn.get("failure_modes_targeted")
    valid_quarantine = (
        status == "QUARANTINED_FAILURE_ANALYSIS"
        and isinstance(fms_targeted, list)
        and len(fms_targeted) > 0
        and len(retired_hits) == 0
    )

    if errors or retired_hits or (all_legacy_hits and not valid_quarantine):
        out_status = "FAIL_REWRITE_REQUIRED"
    elif all_legacy_hits and valid_quarantine:
        out_status = "PASS_QUARANTINED_FAILURE_ANALYSIS"
    else:
        out_status = "PASS_ADMIT_TO_CLAIM_GRAPH"

    return {
        "turn_validation_status": out_status,
        "schema_errors": errors,
        "retired_source_hits": retired_hits,
        "lexical_hygiene_hits": all_legacy_hits,
        "quarantine_applied": bool(all_legacy_hits and valid_quarantine),
        "preferred_neutral_primitives": linter_cfg["preferred_neutral_primitives"] if (retired_hits or all_legacy_hits) else {},
    }


def run_full_spec_audit(spec_path: Path, md_path: Path, yaml_path: Path, check_only: bool) -> int:
    spec = json.loads(spec_path.read_text(encoding="utf-8"))
    md_text = md_path.read_text(encoding="utf-8")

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
    quarters = spec.get("transition_plan_12_month", {}).get("quarters", [])

    require(len(axioms) == 10, f"Expected 10 axioms, got {len(axioms)}")
    require(len(rights) == 5, f"Expected 5 rights tiers, got {len(rights)}")
    require(len(distinctions) == 3, f"Expected 3 biota distinction classes, got {len(distinctions)}")
    require(len(envelope) == 3, f"Expected 3 allostatic states, got {len(envelope)}")
    require(len(pillars) == 6, f"Expected 6 pillars, got {len(pillars)}")
    require(len(patches) == 6, f"Expected 6 hardening patches (incl. PATCH-06), got {len(patches)}")
    require(len(fms) == 11, f"Expected 11 failure modes (FM-01..FM-11), got {len(fms)}")
    require(len(objections) == 6, f"Expected 6 everyday objections, got {len(objections)}")
    require(len(tiers) == 4, f"Expected 4 roundtable tiers, got {len(tiers)}")
    require(len(roles) == 10, f"Expected 10 roles, got {len(roles)}")
    require(len({r["role_id"] for r in roles}) == 10, "Duplicate role_id")
    require(len({r["model_slot"] for r in roles}) == 10, "Duplicate model_slot")
    require(all(r.get("system_prompt_template") for r in roles), "Every role requires system_prompt_template")
    require(len(attacks) == 12, f"Expected 12 attack vectors (ATK-01..ATK-12), got {len(attacks)}")
    require(len(rounds) == 7, f"Expected 7 rounds (R0..R6), got {len(rounds)}")
    require(all(rd.get("orchestration_prompt") for rd in rounds), "Every round requires orchestration_prompt")
    require(len(prompts) == 13, f"Expected 13 seed prompts (Q01..Q13), got {len(prompts)}")
    require(len(quarters) == 4, f"Expected 4 transition quarters, got {len(quarters)}")

    yaml_status = emit_or_check_yaml(spec, yaml_path, check_only=check_only)

    linter_cfg = spec["lexical_hygiene_linter"]
    all_banned = (
        linter_cfg.get("retired_source_patterns", [])
        + linter_cfg.get("banned_legacy_framing_patterns", [])
        + linter_cfg.get("semantic_smuggling_patterns", [])
    )

    contamination_hits: dict[str, list[dict]] = {}
    targets = [README_PATH, CONTRIBUTING_PATH, CITATION_PATH, md_path, TRANSITION_MD, SAMPLE_PASS_JSON]
    for p in targets:
        if p.exists():
            hits = lint_text(p.read_text(encoding="utf-8"), all_banned, p.name)
            if hits:
                contamination_hits[p.name] = hits

    spec_without_linter = {k: v for k, v in spec.items() if k != "lexical_hygiene_linter"}
    json_hits = lint_text(json.dumps(spec_without_linter, indent=2, ensure_ascii=False), all_banned, spec_path.name)
    if json_hits:
        contamination_hits[spec_path.name] = json_hits

    # Expanded personal path / secret leak scan across all public repo files
    leak_patterns = [
        r"C:\\Users\\",
        r"C:/Users/",
        r"file:///C:/Users/",
        r"\.gemini\\antigravity",
        r"gh[pousr]_[A-Za-z0-9_]{20,}",
        r"github_pat_[A-Za-z0-9_]{20,}",
        r"sk-[A-Za-z0-9_-]{20,}",
        r"nvapi-[A-Za-z0-9_-]{20,}",
    ]
    leak_hits: dict[str, list[dict]] = {}
    for p in (README_PATH, CONTRIBUTING_PATH, CITATION_PATH, md_path, TRANSITION_MD, spec_path, yaml_path, SAMPLE_PASS_JSON):
        if p.exists():
            lh = lint_text(p.read_text(encoding="utf-8"), leak_patterns, p.name)
            if lh:
                leak_hits[p.name] = lh

    clean = (len(contamination_hits) == 0 and len(leak_hits) == 0)
    report = {
        "spec_version": spec["spec_version"],
        "status": spec["status"],
        "check_only": check_only,
        "structural_integrity": "PASS",
        "counts": {
            "axioms": len(axioms),
            "rights_tiers": len(rights),
            "biota_distinction_classes": len(distinctions),
            "allostatic_states": len(envelope),
            "civilizational_pillars": len(pillars),
            "hardening_patches": len(patches),
            "historical_failure_modes": len(fms),
            "transition_quarters": len(quarters),
            "roundtable_tiers": len(tiers),
            "roundtable_roles_with_prompts": len(roles),
            "red_team_attack_vectors": len(attacks),
            "debate_rounds_with_prompts": len(rounds),
            "seed_debate_prompts": len(prompts),
        },
        "yaml_mirror_status": yaml_status,
        "lexical_hygiene_audit": {
            "contamination_hits": contamination_hits,
            "personal_path_or_secret_leaks": leak_hits,
            "status": "PASS_ZERO_CONTAMINATION_AND_ZERO_LEAKS" if clean else "FAIL_AUDIT_HITS_DETECTED",
        },
        "sha256_digests": {
            p.name: sha256_file(p)
            for p in (README_PATH, md_path, TRANSITION_MD, spec_path, yaml_path)
            if p.exists()
        },
    }
    print(json.dumps(report, indent=2))
    return 0 if clean else 1


def main() -> int:
    parser = argparse.ArgumentParser(description="Validate BIOTA v1.1 spec or lint an individual LLM roundtable turn.")
    parser.add_argument("--spec", type=Path, default=DEFAULT_JSON, help="Path to spec JSON file.")
    parser.add_argument("--md", type=Path, default=DEFAULT_MD, help="Path to primary charter Markdown file.")
    parser.add_argument("--yaml", type=Path, default=DEFAULT_YAML, help="Path to YAML mirror file.")
    parser.add_argument("--check-only", action="store_true", help="Read-only parity check; never overwrite YAML mirror.")
    parser.add_argument("--lint-turn", type=Path, default=None, help="Path to an agent turn JSON payload to validate.")
    parser.add_argument("--claim-graph", type=Path, default=None, help="Optional Claim Graph JSON to resolve dangling edges.")
    args = parser.parse_args()

    if args.lint_turn is not None:
        spec = json.loads(args.spec.read_text(encoding="utf-8"))
        turn = json.loads(args.lint_turn.read_text(encoding="utf-8"))
        res = validate_turn_payload(turn, spec, claim_graph_path=args.claim_graph)
        print(json.dumps(res, indent=2))
        return 0 if res["turn_validation_status"] in ("PASS_ADMIT_TO_CLAIM_GRAPH", "PASS_QUARANTINED_FAILURE_ANALYSIS") else 2

    return run_full_spec_audit(args.spec, args.md, args.yaml, check_only=args.check_only)


if __name__ == "__main__":
    sys.exit(main())
