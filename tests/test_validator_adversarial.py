#!/usr/bin/env python3
"""
Adversarial Probe Regression Suite for tools/validate_biota_spec.py (v1.1).
Covers every finding surfaced during the OpenCode empirical audit (T3-T15)
plus --check-only read-only parity and python -O safety.
"""

from __future__ import annotations

import copy
import json
import subprocess
import sys
import tempfile
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
SPEC_PATH = REPO_ROOT / "spec" / "biota_roundtable_spec.v1.1.json"
VALIDATOR = REPO_ROOT / "tools" / "validate_biota_spec.py"

sys.path.insert(0, str(REPO_ROOT / "tools"))
import validate_biota_spec as vbs  # noqa: E402


def base_turn() -> dict:
    return {
        "round_id": "R1",
        "anonymized_agent_id": "Agent-01",
        "tier": 1,
        "role_id": "R01",
        "lexical_hygiene_status": "PASS",
        "bias_disclosure": "Checked for anthropocentric framing and ecological absolutism before drafting claims.",
        "claims": [
            {
                "claim_id": "C-R01-01",
                "statement": "Watershed shelter expansion must never draw groundwater beyond recharge minus ecological flow.",
                "biophysical_grounding": "Richardson et al. (2023) freshwater planetary boundary telemetry.",
                "falsification_test": "Multi-season piezometer drawdown exceeding net recharge invalidates permit.",
            }
        ],
        "graph_edges": [
            {
                "edge_type": "SUPPORTS",
                "target_claim_id": "A3",
                "rationale": "Enforces dual-boundary geometry across local aquifer recharge cycles.",
            }
        ],
        "invariants_proposed": ["INV-WATER-01: extraction <= 0.85 * net_recharge"],
        "failure_modes_targeted": ["FM-07"],
        "unresolved_tensions": ["Transboundary basins require synchronized metering."],
        "confidence_interval": [0.82, 0.94],
    }


def main() -> int:
    spec = json.loads(SPEC_PATH.read_text(encoding="utf-8"))
    results = []

    def check(name: str, ok: bool, detail: str = "") -> None:
        results.append((name, ok, detail))
        if not ok:
            print(f"FAIL {name}: {detail}")
        else:
            print(f"PASS {name}")

    # Clean baseline
    r_clean = vbs.validate_turn_payload(base_turn(), spec)
    check("T0_clean_baseline", r_clean["turn_validation_status"] == "PASS_ADMIT_TO_CLAIM_GRAPH", str(r_clean))

    # T3: Cyrillic homoglyph evasion ("capitаlism" with U+0430)
    t3 = base_turn()
    t3["claims"][0]["statement"] = "Avoid capit\u0430lism bottlenecks in watershed governance."
    r3 = vbs.validate_turn_payload(t3, spec)
    check("T3_homoglyph_evasion_blocked", r3["turn_validation_status"] == "FAIL_REWRITE_REQUIRED", str(r3))

    # T4: Zero-width space evasion
    t4 = base_turn()
    t4["claims"][0]["statement"] = "Avoid cap\u200bitalism bottlenecks in watershed governance."
    r4 = vbs.validate_turn_payload(t4, spec)
    check("T4_zwsp_evasion_blocked", r4["turn_validation_status"] == "FAIL_REWRITE_REQUIRED", str(r4))

    # T5 & T12: Semantic smuggling blocked
    t5 = base_turn()
    t5["claims"][0]["statement"] = "Market prices for debt instruments generate profit inequality across social classes."
    r5 = vbs.validate_turn_payload(t5, spec)
    check("T5_T12_semantic_smuggling_blocked", r5["turn_validation_status"] == "FAIL_REWRITE_REQUIRED" and len(r5["lexical_hygiene_hits"]) >= 3, str(r5))

    # T6 & T10: Working QUARANTINED_FAILURE_ANALYSIS lane allows historical critique
    t6 = base_turn()
    t6["role_id"] = "R06"
    t6["tier"] = 3
    t6["anonymized_agent_id"] = "Agent-06"
    t6["lexical_hygiene_status"] = "QUARANTINED_FAILURE_ANALYSIS"
    t6["claims"][0]["statement"] = "Historical diagnosis of anti-capitalism enclosure movements and legacy nation-states."
    r6 = vbs.validate_turn_payload(t6, spec)
    check("T6_T10_quarantine_lane_works", r6["turn_validation_status"] == "PASS_QUARANTINED_FAILURE_ANALYSIS" and r6["quarantine_applied"], str(r6))

    # T6b: Retired source phrasing rejected EVEN inside quarantine
    t6b = copy.deepcopy(t6)
    t6b["claims"][0]["statement"] = "Analyzing the proposed ceiling of fairness wording."
    r6b = vbs.validate_turn_payload(t6b, spec)
    check("T6b_retired_phrase_never_quarantined", r6b["turn_validation_status"] == "FAIL_REWRITE_REQUIRED", str(r6b))

    # T7: Cross-field role/tier/agent mismatch blocked
    t7 = base_turn()
    t7["role_id"] = "R01"
    t7["tier"] = 4
    t7["anonymized_agent_id"] = "Agent-10"
    r7 = vbs.validate_turn_payload(t7, spec)
    check("T7_role_tier_agent_mismatch_blocked", r7["turn_validation_status"] == "FAIL_REWRITE_REQUIRED", str(r7))

    # T8: Dangling edge blocked when --claim-graph is provided
    t8 = base_turn()
    t8["graph_edges"][0]["target_claim_id"] = "C-GHOST-999"
    with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as tmp:
        json.dump({"claim_ids": ["C-R01-01"]}, tmp)
        cg_path = Path(tmp.name)
    r8 = vbs.validate_turn_payload(t8, spec, claim_graph_path=cg_path)
    check("T8_dangling_edge_blocked", r8["turn_validation_status"] == "FAIL_REWRITE_REQUIRED", str(r8))

    # T9: Cross-field token split blocked
    t9 = base_turn()
    t9["claims"][0]["statement"] = "Historical failure mode: capita"
    t9["claims"][0]["biophysical_grounding"] = "lism enclosure pressure."
    r9 = vbs.validate_turn_payload(t9, spec)
    check("T9_cross_field_split_blocked", r9["turn_validation_status"] == "FAIL_REWRITE_REQUIRED", str(r9))

    # T11: Pretty-printed accurate line numbers (> 1 for nested claim hits)
    check("T11_accurate_line_numbers", any(h["line"] > 1 for h in r5["lexical_hygiene_hits"]), str(r5["lexical_hygiene_hits"]))

    # T13: Low-entropy filler bias_disclosure blocked
    t13 = base_turn()
    t13["bias_disclosure"] = "none none none none none none none none"
    r13 = vbs.validate_turn_payload(t13, spec)
    check("T13_filler_bias_disclosure_blocked", r13["turn_validation_status"] == "FAIL_REWRITE_REQUIRED", str(r13))

    # T14: Self-reported PASS on contaminated content blocked via recomputation
    t14 = base_turn()
    t14["claims"][0]["statement"] = "Using oligarchy and monopolies to allocate water."
    r14 = vbs.validate_turn_payload(t14, spec)
    check("T14_self_report_pass_override_blocked", r14["turn_validation_status"] == "FAIL_REWRITE_REQUIRED", str(r14))

    # T15: Degenerate confidence interval [1.0, 1.0] blocked
    t15 = base_turn()
    t15["confidence_interval"] = [1.0, 1.0]
    r15 = vbs.validate_turn_payload(t15, spec)
    check("T15_degenerate_confidence_blocked", r15["turn_validation_status"] == "FAIL_REWRITE_REQUIRED", str(r15))

    # python -O safety check
    proc = subprocess.run([sys.executable, "-O", str(VALIDATOR), "--check-only"], capture_output=True, text=True)
    check("T16_python_O_readonly_check_passes", proc.returncode == 0, proc.stderr or proc.stdout[:200])

    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)
    print(f"\nSUMMARY: {passed}/{total} adversarial checks passed.")
    return 0 if passed == total else 1


if __name__ == "__main__":
    sys.exit(main())
