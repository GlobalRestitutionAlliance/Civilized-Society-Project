# Contributing to the Civilized Society Project

This repository serves as a neutral, bias-stripped research and engineering foundation for **The Living Baseline**, the **Universal BIOTA Framework**, and the **10-LLM Multi-Tiered Roundtable Debate**.

## Core Contribution Rules

1. **Zero Legacy Ideological Framing:** All proposals, critiques, and agent turn submissions must pass the automated lexical-hygiene linter (`python tools/validate_biota_spec.py`). Restate structural mechanisms using biophysical, thermodynamic, ecological, game-theoretic, ethological, or cybernetic primitives.
2. **Falsifiability Required:** Every new invariant or countermeasure must specify an observable failure or breach signal (`falsification_test`).
3. **Preserve Minority Dissent:** Substantive unresolved trade-offs are never erased or smoothed over; log them explicitly in `unresolved_tensions` and the Minority Dissent Ledger.
4. **No Private or Local-Only Leaks:** Never commit personal filesystem paths, credentials, API keys, or non-public personal identifiers.
5. **Run Verification Before Opening a PR:**
   ```bash
   python tools/validate_biota_spec.py --check-only
   python tests/test_validator_adversarial.py
   python tools/validate_biota_spec.py --lint-turn examples/sample_turn_pass.json
   ```
