# Civilized Society Project — The Living Baseline & Universal BIOTA Framework

> **Answer-First Summary:** The **Civilized Society Project** is an open, non-ideological architectural prototype for a regenerative human civilization built on **The Living Baseline** (an inviolable biophysical floor for shelter, clean water, living nutrition, restorative care, and dignity) nested inside **The Biosphere Canopy** (Earth's nine Planetary Boundaries). Grounded in the universal **BIOTA** framework (rights for all life, ecosystems, and future generations), this repository provides both a human-readable charter and a machine-readable **10-LLM Multi-Tiered, Multi-Role Roundtable Protocol** with an automated lexical-hygiene linter to strip trained ideological bias.

---

## Why This Project Exists

Inspired by the core logical syllogism popularized by `@universalshelter` (*"your shelter deserves to be free."*):

1. No living being consents to entering existence.
2. Basic biophysical needs (safe thermal shelter, potable water, nourishment, ecological habitat, restorative care) are biologically mandatory.
3. When access to mandatory survival inputs is enclosed behind third-party toll-gates, life is forced to **rent back its own right to remain alive**.
4. **Core Invariant:** *When existence is universal, but the ability to sustain it is not, civilization suffers a critical structural failure.*

Rather than recycling legacy partisan or zero-sum institutional vocabularies, this project models a mature civilized society strictly from **biophysics, thermodynamics, ecology, evolutionary game theory, behavioral ethology, neurobiology, and organizational cybernetics**—anchored on six load-bearing pillars: **Wisdom, Morality, Unity, Solidarity, Symbiotic Collectivism, and Esprit de Corps**.

---

## System Architecture at a Glance

```mermaid
flowchart TD
    subgraph CANOPY["BIOSPHERE CANOPY (Hard Ecological Upper Bound — 9 Planetary Boundaries)"]
        C1["Climate · Biosphere Integrity · Land Systems · Freshwater · N/P Cycles · Novel Entities · Ocean pH · Aerosols · Ozone"]
    end

    subgraph ZONE["SAFE & FLOURISHING LIVING ZONE (Civilized Society Prototype)"]
        direction LR
        P1["WISDOM\n(VSM S4 · Open Foresight)"]
        P2["MORALITY\n(VSM S5 · Life Kernel)"]
        P3["UNITY\n(Nested Recursion)"]
        P4["SOLIDARITY\n(Mycorrhizal Gradient)"]
        P5["SYMBIOTIC COLLECTIVISM\n(Dual-Domain Commons)"]
        P6["ESPRIT DE CORPS\n(Craft Honor & Mastery)"]
    end

    subgraph FLOOR["THE LIVING BASELINE (Inviolable Biophysical Lower Bound)"]
        F1["Thermal Shelter · Potable Water · Living Nutrition · Restorative Care · Developmental Sanctuary · Ecosystem Continuity"]
    end

    subgraph IMMUNE["STRUCTURAL SOCIAL IMMUNE LAYER (Anti-Capture / Anti-Parasitism)"]
        I1["Zero Survival Leverage · Rotating Sortition · Anti-Clique Audits · BFT Open Telemetry + Analog Fallback · Protected Dissent & Exit"]
    end

    CANOPY --> ZONE
    ZONE --> FLOOR
    IMMUNE -.->|"Blocks Capture & Drift"| ZONE
    IMMUNE -.->|"Forbids Toll-Gating"| FLOOR
```

---

## Repository Contents

| Path | Description |
| :--- | :--- |
| [`docs/BIOTA_Living_Baseline_v1.1.md`](docs/BIOTA_Living_Baseline_v1.1.md) | Canonical **v1.1** charter: **The Living Baseline** naming suite, 6-objection Kitchen-Table Reframing Playbook, axioms `A0`–`A9`, 5-tier all-life rights matrix, 3-class Biota Distinction Matrix, climate/metabolic/disability adaptive calibration formulas, 3-state Allostatic Envelope, **`PATCH-01`–`PATCH-06`** (incl. AI/compute/weight sovereignty), pre-seeded **Minority Dissent Ledger (`MD-01`–`MD-05`)**, and 10-LLM roundtable spec. |
| [`docs/12_Month_Transition_and_Global_Mesh_Plan.md`](docs/12_Month_Transition_and_Global_Mesh_Plan.md) | Month-by-month **12-Month Transition & Global Biosphere Coordination Mesh Plan**: quarterly go/no-go telemetry gates (`G1`–`G4`), dual-layer cutover, rollback triggers, non-transitioned neighbor adapters, and the **90-day uninterrupted stability clock** required before dissolving legacy apparatuses. |
| [`docs/BIOTA_Living_Baseline_PreDraft_v1.0.md`](docs/BIOTA_Living_Baseline_PreDraft_v1.0.md) | Archived historical `v1.0` baseline. |
| [`spec/biota_roundtable_spec.v1.1.json`](spec/biota_roundtable_spec.v1.1.json) | Canonical machine-readable JSON Schema & orchestration spec (`4` tiers × `10` roles, `7` rounds, `ATK-01`–`ATK-12`, `Q01`–`Q13`, transition gates, adaptive calibration, AI sovereignty, upgraded lexical-hygiene & quarantine rules). |
| [`spec/biota_roundtable_spec.v1.1.yaml`](spec/biota_roundtable_spec.v1.1.yaml) | Verified semantic YAML mirror of the `v1.1` JSON spec. |
| [`tools/validate_biota_spec.py`](tools/validate_biota_spec.py) | Hardened portable Python validator & `--lint-turn` CLI (`--check-only`, `--claim-graph`, Unicode NFKC/`Cf`/homoglyph folding, cross-field binding, semantic-smuggling checks, working quarantine lane, leak scan). |
| [`tests/test_validator_adversarial.py`](tests/test_validator_adversarial.py) | Automated regression suite covering all adversarial probes (`T0`, `T3`–`T16`) including `python -O` read-only safety. |
| [`examples/sample_turn_pass.json`](examples/sample_turn_pass.json) | Clean passing agent turn fixture (`exit 0` → `PASS_ADMIT_TO_CLAIM_GRAPH`). |
| [`examples/sample_turn_fail_contaminated.json`](examples/sample_turn_fail_contaminated.json) | Intentionally contaminated fixture proving automated rejection (`exit 2` → `FAIL_REWRITE_REQUIRED`). |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Roundtable participation guidelines, lexical-hygiene & quarantine rules, and minority-dissent invariants. |
| [`CITATION.cff`](CITATION.cff) | Machine-readable citation metadata (`v1.1.0`, `CC-BY-NC-SA-4.0`). |

---

## Quickstart: Validate the Spec, Run Adversarial Probes & Lint Live LLM Turns

Requires Python `3.10+` (`pyyaml` recommended for YAML mirror round-trip checks):

```bash
# 1. Regenerate YAML mirror + run full structural, contamination, and leak audit
python tools/validate_biota_spec.py

# 2. Read-only audit check (never modifies files)
python -O tools/validate_biota_spec.py --check-only

# 3. Run all adversarial validator regression tests (T0, T3-T16)
python tests/test_validator_adversarial.py

# 4. Gate a clean LLM roundtable turn (expects exit 0: PASS_ADMIT_TO_CLAIM_GRAPH)
python tools/validate_biota_spec.py --lint-turn examples/sample_turn_pass.json

# 5. Verify automated contamination rejection (expects exit 2: FAIL_REWRITE_REQUIRED)
python tools/validate_biota_spec.py --lint-turn examples/sample_turn_fail_contaminated.json
```

---

## Key Search & Research Topics

`civilized-society` · `living-baseline` · `biota-framework` · `human-rights` · `rights-of-nature` · `affordable-housing` · `basic-needs` · `sustainable-living` · `regenerative-civilization` · `planetary-boundaries` · `polycentric-commons` · `viable-system-model` · `ai-agents` · `multi-agent-roundtable` · `ethical-ai` · `open-source-governance`
