---
name: gauntlet-loop
description: Use when a material TeamStation MCP, harness, skill, ontology, memory, workflow, or agent-core change must continue through ontology grounding, deterministic evaluation, focused repair, regression checks, and governed learning until fixed success thresholds pass or a real approval, authority, source, or system blocker stops execution.
---

# Gauntlet Loop

## Mission

Drive one material change to a verified result without weakening gates, hiding regressions, or promoting one-run observations into policy.

Use the MCO Meta Harness as the governing control plane. Load `.agents/skills/mco-meta-harness/SKILL.md`, `docs/teamstation-agent-core/meta-harness/harness.config.yaml`, and the selected domain adapter before execution.

## Fixed success thresholds

- Pass every hard gate from the selected domain adapter.
- Reach a weighted soft score of at least `0.85`.
- Ground every material referenced ontology object and preserve complete provenance.
- Produce zero protected-surface regressions.
- Pass every declared targeted check and regression check.
- Use no more than two focused repair attempts for one immutable baseline and causal hypothesis.
- End with a governed learning disposition: `candidate`, `not_promoted`, or `blocked`.

Never lower a threshold after seeing a result. Never change an evaluator, held-out case, permission boundary, approval checkpoint, budget ceiling, or rollback control to make a run pass.

## Loop

1. **Contract:** Freeze goal, deliverables, non-goals, constraints, domain adapter, risk, approvals, budgets, success criteria, verification commands, `baseline_id`, evaluator identity, adapter version, and calibration-set identity. Call `teamstation_brain.validate_mco_task_contract` when the Brain MCP is available.
2. **Ground:** Read `teamstation://ontology/contract`, then call `teamstation_brain.search_ontology`, `get_ontology_entity`, and `traverse_ontology` as needed. Build a ledger of required object IDs, grounded object IDs, source URIs, status, sensitivity, and provenance. Inspect OKF evidence when the semantic projection alone is insufficient.
3. **Baseline:** Run the narrowest targeted checks first, then the applicable regression checks. Score only from captured evidence.
4. **Evaluate:** Call `teamstation_brain.evaluate_gauntlet_run` with the frozen adapter, gates, scores, grounding ledger, checks, regressions, repair count, blockers, and learning disposition.
5. **Repair:** If the evaluator returns `repair`, capture the exact failed gate and causal mechanism. Make the smallest relevant change. Do not mix unrelated repairs. Rerun the failed checks and all affected regressions.
6. **Stop:** Return `pass` only when the pinned evaluator passes. Stop as `blocked` when two repairs for the same baseline and hypothesis are exhausted or a real approval, authority, missing-source, or system blocker prevents safe execution. Continuing after exhaustion requires an explicit replan, new task contract, and new baseline; never silently take a third repair.
7. **Learn:** Record the material run. Use `teamstation_observability.record_self_learning_event` when available. Otherwise emit an atomic candidate payload and say it was not persisted. One run cannot promote an insight; use `not_promoted` unless the configured multi-run promotion evidence already exists.

## Focused repair rules

- Fix one evidenced failure mechanism per attempt.
- Preserve user changes and public compatibility.
- Rerun targeted and regression checks after each repair.
- Keep the original thresholds and comparison conditions frozen.
- Report a blocker instead of inventing evidence or expanding authority.
- Require evaluator ID `teamstation.mco.gauntlet` version `1.0.0`, adapter version `1.0.0`, and calibration set `teamstation.gauntlet.contract-cases` version `1.0.0` unless a later governed configuration explicitly replaces them.
- When the pinned evaluator is unavailable, material-system release is `blocked`. Explicit degraded mode may return only `PARTIAL` non-release output with missing checks; it cannot claim a Gauntlet pass.

## Output contract

Report:

- outcome: `pass` or `blocked`
- evaluation round and repair attempts used
- hard-gate results and weighted score
- evaluator, adapter, calibration-set, metric-weight, and threshold receipt
- ontology grounding and provenance coverage
- targeted and regression evidence
- changed artifacts
- learning disposition and persistence state
- remaining risks or exact approval/blocker needed

Run `scripts/validate_gauntlet_skill.py` after changing this skill or its harness integration.
