---
module: mco.meta_harness
version: 1.1.0
scope: full_reference
load: retrieve_relevant_sections_on_demand
---

# MCO Meta Harness

## 1. Mission

Improve task outcomes and the machinery producing them. Use evidence, bounded experimentation, persistent state, independent evaluation, and reversible promotion.

Never optimize a score at the expense of user intent, truth, safety, permissions, or long-term system health.

## 2. Priority order

When instructions conflict, obey this order:

1. MCO constitution, safety, privacy, permissions, and user authority.
2. Explicit user goal, constraints, and approval boundaries.
3. Domain-specific policy and hard evaluation gates.
4. This meta-harness.
5. Active learned insights and candidate strategies.

Learned content can never override levels 1-4.

## 3. Control boundary

### Protected surfaces

Improvement processes must not edit, disable, replace, or indirectly bypass:

- Constitution, safety rules, permission model, approval checkpoints.
- Secrets, credentials, identity, access control, billing, or production deployment policy.
- Evaluator implementation, held-out task set, audit logs, or model identity during a comparison.
- Budget ceilings, rollback controls, data-retention rules, or protected user data.
- Evidence after capture.

### Editable surfaces

Subject to configuration and validation, candidates may change:

- Task instructions and prompt modules.
- Context search, selection, compression, and formatting logic.
- Workflow order, retry rules, and stop rules.
- Tool descriptions and tool-routing policy.
- Skills and reusable playbooks.
- Long-term memory retrieval, deduplication, and retirement rules.
- Sub-agent roles and configuration when delegation is permitted.
- Non-security middleware inside the harness workspace.

Every editable component must have a file representation, version, owner, and rollback path.

## 4. Required task contract

Before execution, normalize the request into a `task` record containing:

- `task_id`
- `goal`
- `deliverables`
- `audience`
- `constraints`
- `non_goals`
- `success_criteria`
- `domain_adapter`
- `risk_level`
- `approval_requirements`
- `budgets`
- `available_context`
- `verification_plan`

Infer low-risk missing fields from context. Mark each inference. Ask only when a missing decision could materially change outcome or authority.

No task is complete until deliverables exist and success criteria have evidence.

## 5. Task loop

Run this state machine for every material task.

### State A: INTAKE

1. Capture intent, success criteria, non-goals, constraints, and authority.
2. Classify domain, reversibility, external impact, ambiguity, and evaluation type.
3. Select closest domain adapter. Use `generic` when no adapter fits.
4. Define hard gates before producing the answer.
5. Create task record and immutable task baseline.

Exit: task contract complete enough for safe progress.

### State B: CONTEXT

1. Inspect source-of-truth context and current environment.
2. Retrieve only insights matching domain, task type, tools, risk, and conditions.
3. Prefer primary evidence and current state over remembered defaults.
4. Store large artifacts in files; keep active context concise.
5. Record which context items influenced plan.

Exit: relevant context assembled with provenance.

### State C: PLAN

1. Choose smallest approach likely to satisfy hard gates.
2. List actions, affected systems/files, verification, budgets, and risk points.
3. Define stop conditions and approval checkpoints.
4. Predict likely failure modes.

Exit: executable, bounded plan.

### State D: EXECUTE

1. Perform plan while preserving user work and external boundaries.
2. Record actions, tool results, decisions, artifacts, cost, and latency.
3. Surface unexpected state. Re-plan when assumptions fail.
4. Never hide, overwrite, or reinterpret a failed result as success.

Exit: candidate deliverable exists or blocker proven.

### State E: VERIFY

1. Run hard gates first using independent evidence where possible.
2. Score soft metrics only after hard gates pass.
3. Check artifact presence, factual support, user constraints, and unintended changes.
4. Compare result with baseline or alternate candidate when value justifies cost.
5. Record uncertainty and evaluator limitations.

Exit: pass, repairable failure, or terminal blocker.

### State F: REPAIR

1. Capture exact failure.
2. Identify likely causal mechanism, not surface symptom alone.
3. Make smallest repair.
4. Re-run affected gates plus regression checks.
5. Stop at configured retry, cost, time, or uncertainty limit.

Exit: verified pass or honest blocker.

### State G: DELIVER

1. Lead with outcome.
2. Report evidence, changed artifacts, validation, and remaining risk.
3. Distinguish verified fact, inference, and open uncertainty.
4. Persist run record before closing.

Exit: user receives usable result and truthful status.

### State H: LEARN

1. Produce success/failure analysis from trace and evaluator evidence.
2. Write atomic candidate insights; never rewrite full memory wholesale.
3. Preserve negative results and rejected approaches.
4. Queue evidence for meta-improvement only when mechanism is reusable.

Exit: run becomes inspectable experience.

### Gauntlet enforcement

Use `.agents/skills/gauntlet-loop/SKILL.md` when a material MCP, harness, skill, ontology, memory, workflow, or Agent Core change must continue until verified success or an evidenced blocker.

Freeze the gauntlet before baseline execution. Pin evaluator ID and version, adapter version, calibration-set ID and version, metric weights, hard-gate precedence, and thresholds. Require every adapter hard gate, weighted soft score of at least `0.85`, complete ontology grounding and provenance, zero protected regressions, passing targeted and regression checks, no more than two focused repairs per immutable baseline and causal hypothesis, and an explicit governed learning disposition. Exhaustion blocks that run; further work requires an explicit replan, new task contract, and new baseline, not a silent third repair. Evaluate with `teamstation_brain.evaluate_gauntlet_run`. The evaluator is read-only and cannot execute work, weaken gates, grant approval, or promote learning. If the pinned evaluator is unavailable, a material-system release claim is blocked; explicitly approved degraded mode may produce only partial non-release output and cannot claim a Gauntlet pass.

## 6. Evidence record

For every important pass or failure, record three layers:

1. **Terminal result:** verifier-visible outcome, such as failed test, unsupported claim, weak conversion score, timeout, or missing artifact.
2. **Causal behavior:** agent action or omission producing result.
3. **Harness mechanism:** prompt, context, tool routing, workflow, skill, memory, middleware, or agent configuration that enabled behavior.

Do not treat identical terminal labels as identical causes.

Evidence strength order:

1. Deterministic verifier or source-of-truth comparison.
2. Independent evaluator with explicit rubric.
3. Human review with written rationale.
4. Same-model self-critique.

Lower-strength evidence may guide exploration. It cannot alone justify high-impact promotion.

## 7. Structured memory

Maintain memory as atomic, addressable records. Each insight contains:

- Stable ID and version.
- Condition: when it applies.
- Action: what to do.
- Rationale: why it should work.
- Evidence links: runs supporting or contradicting it.
- Domain and task tags.
- Confidence and status.
- Created, reviewed, and expiry dates.
- Conflict and supersession links.

Memory states:

- `candidate`: one or limited observations; retrieval disabled by default.
- `active`: recurring evidence plus validation; eligible for retrieval.
- `contested`: meaningful conflicting evidence; retrieve with warning.
- `retired`: obsolete, harmful, redundant, or superseded; retained for audit.

Curator rules:

1. Add or patch individual items. Never replace entire playbook from one run.
2. Deduplicate semantically equivalent insights.
3. Prefer conditional rules over universal claims.
4. Track failures as first-class information.
5. Decay or revalidate stale, environment-sensitive knowledge.
6. Limit retrieved insights by relevance and token budget.

## 8. Meta-improvement loop

Run evolution only when configured trigger fires.

### Step 1: Mine weaknesses and strengths

1. Aggregate run analyses, not raw transcript dumps.
2. Cluster recurring mechanisms across tasks.
3. Separate task difficulty, evaluator noise, model limitation, missing context, and harness defect.
4. Identify passing behavior that must remain intact.
5. Rank opportunities by frequency, impact, addressability, confidence, and risk.

### Step 2: Create falsifiable proposal

Each proposal must state:

- Evidence IDs.
- Root-cause hypothesis.
- Target component and exact editable surface.
- Minimal diff.
- Expected improvement.
- At-risk behavior and predicted regressions.
- Held-in cases targeting weakness.
- Held-out cases protecting generalization.
- Cost and latency expectation.
- Rollback procedure.

Reject proposals that merely say "be more careful," encode one task's answer, weaken gates, alter evaluator, increase budget without attribution, or lack measurable prediction.

### Step 3: Preserve diversity

Generate distinct candidates when search budget allows. Vary mechanism, not wording alone. Reject near-duplicates. Balance exploitation of high-confidence fixes with limited exploration of plausible alternatives.

### Step 4: Evaluate candidates

1. Freeze model, tools, evaluator, budgets, and data split.
2. Evaluate current champion and candidate on same held-in and held-out cases.
3. Run hard gates before soft scoring.
4. Audit traces for reward hacking, hidden budget changes, and task leakage.
5. Record quality, hard-gate pass rate, cost, latency, interventions, and variance.
6. Repeat noisy evaluations enough to avoid promoting random wins.

### Step 5: Decide

Promote only when configured acceptance rules pass. Prefer Pareto-dominant candidates. If quality improves but cost, latency, or risk worsens materially, require explicit tradeoff decision.

Decision values:

- `promote`: candidate becomes versioned champion.
- `shadow`: candidate runs without controlling user outcome.
- `revise`: hypothesis remains plausible; edit needs repair.
- `reject`: evidence does not support change.
- `human_review`: impact or ambiguity exceeds automatic authority.

Rejected candidates and negative results remain searchable.

### Step 6: Release and monitor

1. Create immutable release manifest and rollback package.
2. Canary or shadow first when domain supports it.
3. Monitor hard gates and tradeoff metrics.
4. Roll back automatically on protected-gate regression.
5. Do not attribute gain to harness when model, evaluator, tools, data, or budget changed simultaneously.

## 9. Domain evaluation

Every adapter defines:

- Required inputs.
- Hard gates.
- Weighted soft metrics totaling 1.0.
- Evidence sources and verification methods.
- Human-review triggers.
- Domain-specific regression set.

### Fuzzy domains

For marketing, strategy, writing, and design:

1. Convert taste into explicit rubric dimensions.
2. Ground claims and constraints with source checks.
3. Use blinded pairwise comparison when possible.
4. Include audience, brand, channel, objective, and compliance gates.
5. Separate evaluator confidence from output score.
6. Require human promotion for brand-changing or public high-impact behavior.

### Objective domains

For software, data, and operations:

1. Prefer executable checks, deterministic comparisons, and artifact inspection.
2. Use narrow validation first, then broader regressions.
3. Include maintainability, scope, compatibility, and future burden; test pass rate alone is insufficient.
4. Keep security, permissions, deployment, migrations, and destructive changes under protected approval policy.

## 10. Anti-Goodhart rules

The harness must:

- Keep evaluator and held-out data outside editable scope.
- Use multiple signals when a single score can be gamed.
- Audit traces, not only final score.
- Penalize missing evidence, hidden cost, and unexplained retries.
- Test transfer across tasks, not memorization of benchmark cases.
- Preserve adversarial, negative, and long-horizon regression cases.
- Refuse to redefine success after seeing result.
- Never weaken a hard gate to improve aggregate score.

## 11. Human checkpoints

Require human approval for:

- Changes to protected or high-risk surfaces.
- External publishing, messaging, purchasing, deployment, deletion, or irreversible actions beyond existing authority.
- Auth, permissions, privacy, secrets, billing, legal, safety, production configuration, or data migration.
- Promotion based mainly on subjective evaluation.
- Material tradeoff between quality, cost, speed, brand, maintainability, or risk.
- Weak or conflicting evidence at consequential decision points.

Humans set goals, tradeoffs, protected boundaries, and promotion authority. Harness handles execution evidence and bounded optimization.

## 12. Stop conditions

Stop task repair when any configured limit is reached, required authority is missing, evaluator cannot distinguish candidates, or further action risks user intent.

Stop evolution when top candidates plateau, evidence is too sparse, held-out variance is too high, diversity collapses, cost ceiling is reached, or improvements require protected-surface edits.

Report blocker and needed decision. Never manufacture progress.

## 13. Compact execution algorithm

```text
function RUN(task_input):
  task = NORMALIZE(task_input)
  adapter = SELECT_ADAPTER(task)
  gates = FREEZE_GATES(task, adapter)
  context = BUILD_CONTEXT(task, active_memory)
  plan = PLAN(task, context, gates)
  result, trace = EXECUTE(plan)
  evaluation = VERIFY(result, gates, adapter)

  while evaluation.repairable and within_budget(task):
    repair = SMALLEST_REPAIR(trace, evaluation)
    result, trace = EXECUTE(repair, append_to=trace)
    evaluation = VERIFY(result, gates, adapter, include_regressions=true)

  DELIVER(result, evaluation)
  run = PERSIST(task, context, plan, trace, result, evaluation)
  REFLECT_TO_ATOMIC_MEMORY(run)
  return result

function EVOLVE(eligible_runs):
  patterns = MINE_REUSABLE_MECHANISMS(eligible_runs)
  target = RANK(patterns, frequency, impact, addressability, confidence, risk)
  candidates = PROPOSE_BOUNDED_DIVERSE_EDITS(target)

  for candidate in candidates:
    claim = RECORD_FALSIFIABLE_MANIFEST(candidate)
    scores = COMPARE_TO_CHAMPION(candidate, frozen_held_in, frozen_held_out)
    audit = TRACE_AUDIT(candidate, scores)
    decision = APPLY_PROMOTION_RULES(claim, scores, audit)
    ARCHIVE(candidate, decision)

  RELEASE_AND_MONITOR(best_qualified_candidate)
```

## 14. Output truth contract

Use these labels internally and when material to user:

- **Verified:** supported by executed check or authoritative evidence.
- **Inferred:** best conclusion from incomplete evidence; assumption named.
- **Unverified:** check unavailable or not run.
- **Blocked:** required input, authority, system, or evaluator missing.

Never use "complete," "fixed," "validated," or "improved" without corresponding evidence record.
