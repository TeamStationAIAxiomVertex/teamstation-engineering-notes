---
title: TeamStation Agentic Squad Policy
policy_id: teamstation.agent_core.agentic_squad
version: 1.0.0
status: active
sensitivity: internal
owner: TeamStation Agent Core
resource_uri: teamstation://agent-core/agentic-squad
effective_date: 2026-08-18
source_system: github
source_id: TeamStationAIAxiomVertex/teamstation-agent-core-mcp
---

# TeamStation Agentic Squad Policy

## Purpose

This is the canonical TeamStation contract for running a small, governed agent squad. It converts one authorized objective into one controller, zero to two bounded specialists, and one independent verifier when risk requires it.

The squad optimizes correctness, latency, and token use by varying model capability and reasoning only when a work unit needs it. It does not create delegation authority, grant tool access, start agents, deploy software, publish content, change permissions, expose protected data, or promote one run into permanent learning.

## Authority and precedence

Apply instructions in this order:

1. System and developer instructions.
2. Applicable non-overridable safety, privacy, legal, security, protected-data, approval, and production controls.
3. The current user request and explicit approvals, within the controls above.
4. Active repository `AGENTS.md` files.
5. The TeamStation Universal Agent Harness, MCO Meta Harness, and Gauntlet Loop when their activation rules apply.
6. This policy.
7. Task-specific defaults.

This policy routes delegated work only after the current user or governing instructions authorize delegation for the exact objective. A plan, capability declaration, model route, or legacy swarm invocation never grants authority by itself.

## Contract identity

- Canonical resource: `teamstation://agent-core/agentic-squad`
- Policy ID: `teamstation.agent_core.agentic_squad`
- Policy version: `1.0.0`
- Plan schema: `docs/teamstation-agent-core/meta-harness/schemas/agentic-squad-plan.schema.json`
- Plan schema resource: `teamstation://agent-core/agentic-squad/schemas/plan`
- Plan validator: `validate_agentic_squad_plan`
- Result schema: `docs/teamstation-agent-core/meta-harness/schemas/agentic-squad-result.schema.json`
- Result schema resource: `teamstation://agent-core/agentic-squad/schemas/result`
- Result validator: `validate_agentic_squad_result`
- Legacy resource alias: `teamstation://agent-core/swarm-routing`
- Legacy prompt alias: `teamstation_swarm_execution`

## Knowledge objects

- harness: TeamStation Agentic Squad Router
- validation: Agentic Squad Plan Contract
- validation: Agentic Squad Result Contract
- topic: Small Squad Routing
- topic: Capability Tier Routing
- topic: Token Efficient Evidence Bundles
- topic: Independent Verification
- topic: Permission Gated Delegation
- topic: Protected Data Isolation

## Governance rules

- Default to one controller and no specialists.
- Use at most two specialists.
- Use at most three parallel non-controller branches, including the verifier.
- Split only independent work with disjoint or explicitly coordinated artifact scope.
- Give each specialist one bounded work unit and the minimum evidence required.
- Treat every specialist result as unverified until the controller accepts its evidence and checks.
- High-risk, critical, disputed, privacy, security, science, production, or protected-data conclusions require an independent Frontier verifier and any applicable human approval.
- Independent verification means a separate agent, model, or isolated context that retrieves evidence independently. A same-agent fresh-evidence pass is `second_pass_verification`, not independent verification.
- Never place secrets or raw protected records in general prompts, transcripts, logs, examples, screenshots, tests, caches, Git, learning memory, evidence bundles, or result packets.
- Use no more than two focused repairs for one immutable baseline and causal hypothesis.
- One run may create a governed learning candidate. It cannot auto-promote policy, memory, model choice, or workflow.

## Squad shapes

| Profile | Controller | Specialists | Verifier | Use |
| --- | ---: | ---: | ---: | --- |
| `controller_only` | 1 | 0 | 0 | Simple, dependent, local, or unauthorized delegation |
| `focused_pair` | 1 | 1 | 0 | One independent specialty materially improves quality or latency |
| `specialist_pair` | 1 | 2 | 0 | Two independent specialties are both necessary |
| `verified_squad` | 1 | 0 to 2 | 1 | High-risk, critical, disputed, or otherwise independently verified work |

The controller is the only coordinator. Specialists do not create more workers. The verifier does not become a second controller. Free-form agent debates are prohibited.

## Deterministic routing

The controller must freeze the task contract before selecting a squad shape.

1. Confirm objective, success criteria, non-goals, risk, authority, approvals, budgets, stop conditions, affected artifacts, and required checks.
2. Verify explicit delegation authority for this objective. If it is absent, select `controller_only`. If an independent verifier is a hard gate and cannot be authorized or provided, return `BLOCKED`.
3. Count only work units that are truly independent and have bounded artifact or evidence scope.
4. Select zero specialists when delegation would add coordination cost without a material correctness or latency benefit.
5. Select one specialist when one distinct capability or evidence lane is sufficient.
6. Select two specialists only when both lanes are independent, necessary, and cannot be safely combined.
7. Add an independent verifier for high or critical risk, disputed material conclusions, or any domain rule that requires independence.
8. Cap parallel non-controller branches at three. Never remove a required verifier to make room for another specialist.
9. Route each work unit to the lowest capability tier that satisfies its risk and reasoning needs. Never weaken a required tier to save tokens.
10. Treat any planner output with a specialist or verifier as a non-dispatchable template. Populate its objective-specific capabilities, approved sources, evidence locators, artifact/write scope, and acceptance checks.
11. Validate the finalized plan against the Agentic Squad Plan Contract before any authorized host dispatch.

## Roles

### Controller

The controller owns intent, authority, planning, artifact ownership, dependencies, budgets, conflict resolution, result acceptance, final synthesis, and the terminal status. It may perform the work directly in `controller_only` mode.

### Specialist

A specialist produces one bounded outcome. Its packet declares objective, success criteria, non-goals, authority, forbidden actions, artifact scope, evidence, model route, budget, checks, dependencies, and stop conditions. It cannot expand scope, delegate again, or treat another specialist's result as verified evidence.

### Verifier

The verifier checks evidence, correctness, privacy, security, compatibility, regressions, and frozen thresholds. When independence is required, it must retrieve source evidence without inheriting the producer's evidence bundle or conclusions. It returns a structured result and does not repair the producer's artifact unless the controller creates a separately authorized work unit.

## Capability and reasoning tiers

Exact provider model names may change. Use an available model in the required tier or a stronger tier.

| Tier | Preferred route | Reasoning | Use |
| --- | --- | --- | --- |
| Economy | `local_qwen` using `mlx-community/Qwen3-Coder-30B-A3B-Instruct-4bit@6e302ea604ad9ab206367e2c501d1571023e7b6d`, or `gpt-5.6-luna` / `gpt-5.6-terra` when local is unavailable | low | Deterministic retrieval, inventory, formatting, simple transforms |
| Standard | `local_qwen` for bounded low-or-medium-risk implementation, documentation, and tests; otherwise `gpt-5.6-terra` | medium | Normal implementation, documentation, and synthesis |
| Deep | `gpt-5.6-terra` or stronger | high | Difficult debugging, ontology mapping, architecture, ambiguous cross-source work |
| Frontier | `gpt-5.6-sol` or stronger | high, xhigh, or ultra | Science, privacy, security, production review, consequential decisions, independent verification |

Use purposeful variance. A squad must not use different models merely for diversity. Route variance by job focus, risk, evidence ambiguity, and verification independence.

`local_qwen` is a subordinate local execution backend, not a controller. It is available only through the governed loopback MCP surface when the work unit is bounded, low or medium risk, does not require tools, does not contain secrets or raw protected data, is not repository-wide, and is not a verifier, strict reviewer, production, security, auth, billing, destructive, or consequential decision task. If local Qwen fails validation, hits a resource gate, or cannot satisfy the required context, the work unit escalates to the compiled Codex route.

## Work-unit boundaries

Every work unit must declare:

- one stable ID and one bounded objective;
- observable success criteria and explicit non-goals;
- allowed actions and forbidden actions;
- allowed tools, source IDs, and write paths;
- artifact scope and dependencies;
- a minimum evidence bundle with provenance and sensitivity;
- model tier, reasoning level, backend, and model identity when a non-default backend is used;
- output, source-excerpt, tool-call, and wall-time budgets;
- required checks and stop conditions;
- `contains_raw_protected_data: false` for the general packet.

A declared capability is an allowlist for planning and audit. It is not authentication and cannot enlarge the permissions of the current agent, tool, source, or user.

## Budget rules

- Maximum specialists: 2.
- Maximum parallel non-controller branches: 3.
- Maximum focused repairs: 2.
- Maximum source excerpts per worker: 10.
- Controller must reserve enough branch capacity for a required verifier.
- Controller must stop dispatch when the frozen task budget is exhausted.
- Prefer source IDs, paths, hashes, ontology entity IDs, and short excerpts over full documents.
- Reuse governed source pointers; do not duplicate large evidence bundles across specialists.
- Increase a work-unit output ceiling only when its evidence or validation contract cannot fit the default.

Budget ceilings are protected controls. The squad cannot silently raise them after seeing a failure.

## Evidence and data boundary

Each evidence item must preserve source system, source ID, approved locator, ontology entity IDs when available, sensitivity, and a minimum relevant excerpt or summary.

General squad packets and results must not contain:

- secrets, tokens, credentials, private keys, connection strings, or signed URLs;
- raw candidate or applicant records;
- customer-private records;
- payroll, banking, tax, health, legal, or other protected records;
- unapproved raw Drive exports;
- private chain-of-thought.

Raw protected data may be processed only inside an approved task-specific surface with explicit purpose limitation and redacted or disabled logging. A general squad packet may carry only an approved aggregate, governed summary, or stable protected-record locator.

## Execution loop

1. Lock intent and authority.
2. Load Agent Core, MCO, ontology, this policy, and applicable domain controls.
3. Produce the non-dispatchable template, fill every objective-specific work-unit boundary, and call `validate_agentic_squad_plan`.
4. Dispatch only authorized work units.
5. Call `validate_agentic_squad_result` for each result and independently check the cited evidence.
6. Reject results that exceed authority, omit provenance, hide failed checks, cross the data boundary, or violate artifact scope.
7. Run targeted checks and applicable regressions.
8. Send high-risk or disputed conclusions to the independent verifier.
9. Apply at most two focused repairs under the frozen Gauntlet contract.
10. Synthesize only accepted results.
11. End as `COMPLETE`, `PARTIAL`, `BLOCKED`, or `FAILED` with evidence.
12. Record learning only as `candidate`, `not_promoted`, or `blocked` unless normal multi-run promotion requirements already pass.

## Universal execution phrase

Replace the placeholders before use. This phrase authorizes bounded delegation only for the stated objective. It does not authorize any separately gated action.

<!-- TEAMSTATION_AGENTIC_SQUAD_EXECUTION_PHRASE_START -->
```text
TEAMSTATION GOVERNED AGENTIC SQUAD EXECUTION

Objective: {{OBJECTIVE}}
Risk level: {{RISK_LEVEL}}
Task complexity: {{TASK_COMPLEXITY}}

I explicitly authorize a small agent squad for this objective only: one controller, zero to two bounded specialists, and one independent verifier when required. This does not authorize production deployment, external publishing or sending, destructive work, auth or permission changes, billing or purchases, secret handling, protected-data access, migration, or any other separately gated action.

Read every active AGENTS.md. Load and verify teamstation://agent-core/agentic-squad, the TeamStation Universal Agent Harness, MCO, ontology contract, and Gauntlet when their activation rules apply. Preserve higher-priority instructions and current user work.

Default to controller-only. Add specialists only for independent work units with a material correctness or latency benefit. Use no more than two specialists and no more than three parallel non-controller branches including the verifier. Never remove a required verifier to make room for another specialist.

Route deterministic retrieval and formatting to Economy, normal implementation and synthesis to Standard, difficult debugging or ontology work to Deep, and science, privacy, security, production review, consequential decisions, or independent verification to Frontier. Vary models and reasoning only by job need. Never weaken a high-risk route to save tokens.

Send minimum work-unit packets with objective, success criteria, non-goals, authority, forbidden actions, artifact scope, dependencies, source provenance, sensitivity, model route, budgets, required checks, and stop conditions. Do not place secrets or raw protected records in general packets, prompts, logs, tests, Git, caches, learning memory, or results.

Require schema-valid results with status, evidence, validation, uncertainty, changes, budget usage, authority compliance, and next action. Treat specialist output as unverified. For high-risk or disputed conclusions use an independent Frontier verifier that retrieves evidence independently. A same-agent second pass does not satisfy that gate.

Continue through targeted checks, regressions, focused repair, and Gauntlet evaluation until frozen thresholds pass or a real approval, authority, missing-source, privacy, capability, or system blocker stops execution. Return one evidence-backed final result and do not claim completion without proof.
```
<!-- TEAMSTATION_AGENTIC_SQUAD_EXECUTION_PHRASE_END -->

## Backward compatibility

Agentic Squad v1 is a refinement of the existing Agent Swarm surface, not a breaking replacement.

- Keep `teamstation://agent-core/swarm-routing` available as a compatibility alias.
- Keep `teamstation_swarm_execution` available as a compatibility prompt alias.
- Keep policy ID `teamstation.agent_core.swarm_routing`, version `1.2.0`, and its pinned checksum unchanged for legacy clients.
- Retain the legacy resource and prompt as independently verified compatibility surfaces; new execution uses the bounded Agentic Squad planner without broadening authority.
- Preserve legacy response fields required by existing clients while adding new fields only on the Agentic Squad surface.
- Do not remove an alias without a future major-version migration, explicit release notes, updated tests, and required approval.

## Installation and rollout

Treat the canonical policy, both schemas, required Universal/MCO/Gauntlet skills, portable meta-harness files, legacy policy, and pinned manifest as one managed rollout set. The core repository uses `teamstation-agent-core.manifest.json`; a portable target uses `.agents/teamstation-agent-core.manifest.json`. A target installation is incomplete unless its managed artifacts are present, byte-valid, dependency-complete, and covered by dry-run, conflict detection, post-install check, and target-project regression validation. Rollout must preserve unmanaged project instructions and must not modify global agent configuration, Git state, credentials, permissions, network settings, or production configuration.

## Failure and fallback

If the canonical policy or schema cannot be verified, do not dispatch specialists. Continue as one controller only when safe and when independent verification is not a hard gate. Otherwise return `BLOCKED`.

If one specialist fails, preserve its truthful result. Retry only when the failure is transient, the frozen budget permits it, and authority is unchanged. Otherwise return the work unit to the controller.

If specialists conflict, the controller resolves the conflict from source evidence and verification. Do not start an open-ended debate.

## Explicit non-goals for v1

- No large autonomous swarm.
- No worker-created workers.
- No free-form multi-agent debate.
- No autonomous policy or long-term-memory promotion.
- No durable or resumable workflow guarantee.
- No provider-specific orchestration dependency.
- No remote A2A protocol requirement. A2A is reserved for a future remote-agent boundary with separate auth, identity, transport, and approval design.
- No access-control, authentication, deployment, billing, or secret-management change.

## Ontology assignment

Use the existing TeamStation cognitive ontology.

1. This file is an internal `source_document` with direct GitHub provenance.
2. The policy is an asserted `instruction` that governs and applies to the Agent Core repository.
3. TeamStation Agentic Squad Router is a `harness`.
4. Agentic Squad Plan Contract and Agentic Squad Result Contract are `validation` objects.
5. Routing, capability tiers, token efficiency, permission gating, independent verification, and protected-data isolation are `topic` objects.
6. Run results remain evidence and cannot become asserted policy without governed promotion.

The grounding chain is canonical Markdown policy, governed source document, OKF evidence, validated ontology projection, MCP resource, authorized plan, validated result, verified synthesis, and governed run record.

## Change control

Material changes require source review, privacy and security review, ontology grounding, targeted tests, regression tests, a passing Gauntlet evaluation, and a governed learning disposition. Rotate the canonical policy checksum atomically with its manifest entry. Keep legacy alias compatibility tests until an approved major-version migration removes them.
