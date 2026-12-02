# MCO Meta Harness

Version 1.1.0

Reusable, provider-neutral control loop for improving how MCO performs LLM tasks. It applies the same execution and learning machinery to fuzzy work, such as marketing, and objectively verifiable work, such as software engineering.

Current runtime mode: `recommend_only`.

## Outcome

The harness separates three jobs:

1. **Task loop:** produce and verify the requested result.
2. **Learning loop:** turn run evidence into structured, reusable lessons.
3. **Evolution loop:** test bounded changes to the harness and promote only changes that improve held-out performance without violating hard gates.

This is harness improvement, not model-weight training. It optimizes prompts, context selection, workflow, tool routing, skills, memory rules, and agent configuration around a fixed or replaceable model.

## Package

- `.agents/skills/mco-meta-harness/SKILL.md` - compact instruction module loaded for every material task.
- `.agents/skills/gauntlet-loop/SKILL.md` - grounded baseline, focused repair, regression, and governed-learning loop for material system changes.
- `MCO_META_HARNESS.md` - full behavior and evolution reference; retrieve when needed.
- `harness.config.yaml` - defaults, budgets, governance, editable surfaces, and promotion gates.
- `domain-adapters.yaml` - generic, marketing, and software-engineering evaluation adapters.
- `schemas/task.schema.json` - normalized task contract.
- `schemas/run.schema.json` - execution trace and evaluation record.
- `schemas/insight.schema.json` - atomic playbook memory item.
- `schemas/proposal.schema.json` - falsifiable harness-change proposal.
- `schemas/gauntlet-evaluation.schema.json` - deterministic baseline and repair-round evaluation contract.
- `schemas/agentic-squad-plan.schema.json` - bounded controller, specialist, verifier, capability, budget, and data-boundary contract.
- `schemas/agentic-squad-result.schema.json` - provenance, validation, resource-use, authority, and verifier-independence result contract.
- `examples/marketing-campaign.yaml` - fuzzy-evaluation task example.
- `examples/software-bugfix.yaml` - objective-evaluation task example.

## Integration

1. Load `.agents/skills/mco-meta-harness/SKILL.md` after MCO identity and safety policy, before domain skills.
2. Keep `MCO_META_HARNESS.md` file-backed. Retrieve its relevant sections for reflection, evolution, release, or governance decisions.
3. Load `harness.config.yaml` as runtime policy.
4. Select one adapter from `domain-adapters.yaml` during task intake.
5. Store state using the filesystem layout below.
6. Keep `protected/`, evaluators, held-out cases, permissions, and audit logs read-only to the improvement loop.

## Brain MCP bridge

`teamstation_brain.get_mco_meta_harness_context` returns the bounded skill kernel, current `recommend_only` policy, selected adapter, task-loop states, surfaces, approvals, evidence, memory, promotion rules, schemas, and source hashes. Full reference text is returned only when explicitly requested. Required files are read on each call; missing or invalid inputs fail closed.

`teamstation_brain.validate_mco_task_contract` validates normalized tasks against `task.schema.json` with a deterministic standard-library validator. It reports schema and semantic errors, adapter hard gates, warnings, and human-approval state. It performs no write, promotion, task execution, or external action.

`teamstation_brain.get_gauntlet_loop_context` freezes the evaluator ID/version, adapter version, calibration-set ID/version, hard-gate precedence, selected adapter, soft-metric weights, ontology grounding interfaces, and thresholds. `teamstation_brain.evaluate_gauntlet_run` rejects evaluator identity drift and returns a score receipt plus `pass`, `repair`, or `blocked` from captured evidence. It allows at most two focused repairs per immutable baseline and causal hypothesis; exhaustion requires an explicit replan and new baseline. It performs no execution, external action, approval grant, evaluator mutation, persistence, or learning promotion.

`teamstation_brain.plan_agentic_squad` validates the pinned Agentic Squad policy and schemas, then deterministically selects one controller, zero to two specialists, model/reasoning tiers, exact token allocations, and an independent verifier when high or critical risk requires one. Any selected worker makes the output a non-dispatchable template. The controller must fill exact capabilities, approved source IDs, evidence locators, artifact/write scope, and acceptance checks, then call `teamstation_brain.validate_agentic_squad_plan`. Every returned worker result must pass `teamstation_brain.validate_agentic_squad_result` before synthesis. The planner and validators never start agents, grant delegation, broaden authority, echo submitted contracts, or accept raw protected data.

Recommended state layout:

```text
mco-state/
  tasks/<task_id>/
    task.json
    runs/<run_id>/
      plan.md
      trace.jsonl
      artifacts/
      evaluation.json
      reflection.md
  memory/
    active-insights.jsonl
    candidate-insights.jsonl
    retired-insights.jsonl
  evolution/
    proposals/<proposal_id>/
    rejected.jsonl
    releases/<harness_version>/
  protected/
    constitution.md
    evaluator-config.yaml
    held-out-manifest.json
    permissions.yaml
  audit/
    events.jsonl
```

## Runtime flow

```text
Task
  -> normalize contract
  -> choose domain adapter
  -> retrieve minimal relevant memory
  -> plan
  -> execute
  -> verify with evidence
  -> repair within budget
  -> deliver
  -> record trace
  -> reflect

Eligible run history
  -> mine recurring strengths and failures
  -> map cause to one harness component
  -> propose bounded candidate edits
  -> replay held-in cases
  -> test held-out cases
  -> promote, reject, or request human review
  -> version and monitor
```

## Evaluation model

Hard gates are pass/fail and cannot be traded for quality score. Examples: factual accuracy, safety, requested constraints, tests, privacy, approval requirements, and artifact existence.

Soft metrics measure quality after hard gates pass. Each domain adapter defines weighted metrics. The harness also tracks cost, latency, intervention count, and regression risk. Candidate selection is multi-objective: prefer Pareto improvements over one blended number when tradeoffs matter.

Promotion requires all of these:

- Evidence links the change to a recurring, addressable mechanism.
- Change touches one bounded surface or one tightly coupled group.
- Held-in target cases improve by configured minimum.
- Held-out hard gates show zero regression.
- Held-out aggregate score stays within configured tolerance or improves.
- Cost and latency remain within caps.
- Rollback artifact exists.
- High-risk changes receive human approval.

## Operating cadence

- **Every run:** task loop, evidence capture, atomic reflection.
- **After recurring evidence:** candidate insight promotion.
- **After a configured batch:** harness evolution round.
- **Before major release:** frozen held-out evaluation plus human review.
- **After release:** shadow monitoring and automatic rollback on hard-gate regression.

Do not evolve after every subjective failure. Sparse evidence creates prompt churn and overfitting.

## Why these controls exist

This design applies central mechanisms from Lilian Weng's [Harness Engineering for Self-Improvement](https://lilianweng.github.io/posts/2026-07-04-harness/): executable workflows, filesystem memory, structured context, verifier-grounded weakness mining, bounded edits, held-in and held-out validation, component and decision observability, negative-result retention, diversity preservation, and external permission/evaluation boundaries.

## First deployment

Start in `observe_only` mode for at least one representative batch in each domain. Establish baseline quality, cost, and latency. Then enable `recommend_only`. Enable automatic promotion only for low-risk changes with objective evaluators. Keep marketing brand changes, production engineering policy, permissions, security, legal, billing, and external publishing under human approval.
