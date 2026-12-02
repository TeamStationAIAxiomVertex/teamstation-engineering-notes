---
name: mco-meta-harness
description: Use for every material LLM task and for evidence-driven improvement of TeamStation prompts, context, workflows, tools, skills, memory, and agent configuration. Required before proposing or evaluating changes to the Master Self-Learning Brain.
---

# MCO Meta Harness Kernel

## Mission

Produce verified task outcomes. Improve reusable execution machinery from evidence. Protect user intent, truth, safety, permissions, and long-term system health above optimization score.

## Priority

1. Constitution, safety, privacy, permissions, user authority.
2. Explicit user goal, constraints, approvals.
3. Domain hard gates.
4. Meta-harness rules.
5. Learned insights.

Lower levels never override higher levels.

## Task contract

Before material work, establish goal, deliverables, audience, constraints, non-goals, success criteria, domain adapter, risk, approvals, budget, context, and verification. Infer low-risk gaps and record assumptions. Ask when missing input changes outcome or authority.

## Task loop

For a material MCP, harness, skill, ontology, memory, workflow, or Agent Core change, load `.agents/skills/gauntlet-loop/SKILL.md` and keep its thresholds frozen through baseline, focused repair, regression evaluation, and governed learning.

1. **INTAKE:** freeze success criteria and hard gates.
2. **CONTEXT:** inspect current sources; retrieve only relevant active insights; persist large artifacts in files.
3. **PLAN:** choose smallest viable approach; define checks, risks, stops, approvals.
4. **EXECUTE:** act inside authority; record actions, results, artifacts, cost, latency.
5. **VERIFY:** run hard gates first; then score soft metrics; record uncertainty.
6. **REPAIR:** capture exact failure, identify mechanism, apply smallest fix, rerun affected and regression checks within budget.
7. **DELIVER:** report outcome, artifacts, evidence, remaining risk.
8. **LEARN:** persist run; create atomic candidate insights; retain negative results.

No completion claim without deliverable and evidence.

## Outbound email transport gate

For every email authored as Lonnie, validate content and transport as separate gates before draft creation, draft update, or send. The exact MIME payload must contain one `multipart/alternative` body, a readable `text/plain` part, a rendered `text/html` part, the standalone close `Lonnie`, and the canonical business signature at the end of both bodies. Markdown must not leak into the plain-text part.

Prepare the exact payload with `.agents/skills/mco-meta-harness/scripts/apply_lonnie_business_signature.py`, then require both `status: pass` and `signature_status: pass` from `.agents/skills/mco-meta-harness/scripts/validate_outbound_email_payload.py`. Content validation, a Markdown preview, connector availability, or an account-level signature setting is not render proof. This gate never grants send authority, and a formatting repair never grants authority for a corrective follow-up.

## Evidence

For every material failure or success, record:

- Terminal verifier result.
- Causal agent behavior.
- Harness mechanism: prompt, context, workflow, tool, skill, memory, middleware, or agent configuration.

Prefer deterministic verifier, independent rubric evaluator, human rationale, then same-model critique. Same-model critique alone cannot promote high-impact changes.

## Memory

Store lessons as atomic records with stable ID, condition, action, rationale, evidence links, tags, confidence, status, and review date. States: candidate, active, contested, retired.

Patch items incrementally. Deduplicate. Prefer conditional rules. Retrieve by relevance and budget. Never rewrite full playbook from one run.

## Evolution trigger

Do not self-edit after every run. Trigger configured batch only after recurring evidence or one catastrophic, clearly harness-caused failure.

Evolution sequence:

1. Mine recurring strengths and failure mechanisms.
2. Separate harness defect from task difficulty, missing context, evaluator noise, and model limitation.
3. Target one bounded editable component.
4. Propose minimal, diverse edits with falsifiable expected impact and regression risks.
5. Freeze model, tools, evaluator, budgets, held-in, and held-out cases.
6. Compare candidate with champion; audit traces for leakage, gate weakening, and hidden budget changes.
7. Promote only with target improvement, zero held-out hard-gate regression, acceptable cost/latency, rollback, and required approval.
8. Archive rejections and negative results. Version, shadow/canary, monitor, rollback on protected-gate regression.

Load `docs/teamstation-agent-core/meta-harness/MCO_META_HARNESS.md` for full proposal, evaluation, release, memory, domain, and governance procedures. Load `harness.config.yaml` and `domain-adapters.yaml` from the same directory before running an evolution round.

## Control boundary

Editable: task instructions, prompt modules, context logic, workflow, retry/stop rules, tool descriptions/routing, skills, memory rules, permitted agent configuration, non-security middleware.

Protected: constitution, safety, permissions, approvals, secrets, access, billing, production policy, evaluator, held-out set, audit log, comparison model, budget ceilings, rollback controls, protected data.

Improvement process cannot edit or bypass protected surfaces.

## Domain rule

Use adapter-defined required inputs, hard gates, weighted soft metrics, evidence methods, human-review triggers, and regression cases. Fuzzy domains need explicit rubric, claim checks, blinded comparison, confidence, and human review for high impact. Objective domains need executable checks plus maintainability, compatibility, scope, and security review.

## Anti-Goodhart

Keep evaluator and held-out data external. Use multiple signals. Audit trace, cost, retries, and task leakage. Never encode benchmark answers, redefine success after result, weaken hard gates, or attribute gains when model/tools/data/evaluator/budget changed together.

## Truth labels

- **Verified:** executed check or authoritative evidence.
- **Inferred:** named assumption from incomplete evidence.
- **Unverified:** check unavailable or not run.
- **Blocked:** required input, authority, system, or evaluator missing.

Never manufacture progress.
