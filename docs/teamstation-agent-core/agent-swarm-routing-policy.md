---
title: TeamStation Agent Swarm Routing Policy
policy_id: teamstation.agent_core.swarm_routing
version: 1.2.0
status: active
sensitivity: internal
owner: TeamStation Agent Core
resource_uri: teamstation://agent-core/swarm-routing
effective_date: 2026-08-08
source_system: github
source_id: TeamStationAIAxiomVertex/teamstation-agent-core-mcp
---

# TeamStation Agent Swarm Routing Policy

## Purpose

This is the canonical instruction file for TeamStation agent swarm routing. Agents load it from the Brain MCP instead of copying a long prompt into every task.

It controls role assignment, model and reasoning selection, context size, result format, validation, privacy, and failure behavior when delegation is already authorized. It does not create delegation authority, start agents, change provider permissions, or deploy anything.

## Authority and precedence

Apply instructions in this order:

1. System and developer instructions.
2. Applicable non-overridable safety, privacy, legal, security, protected-data, approval, and production controls inside that hierarchy.
3. The current user request and explicit approvals, within the controls above.
4. The active repository `AGENTS.md` files.
5. This routing policy.
6. Task-specific defaults.

If a higher-priority instruction conflicts with this policy, follow the higher-priority instruction and record the conflict. This policy never grants permission to create subagents or parallel work. Delegation is allowed only when the user or governing instructions explicitly authorize it.

## Knowledge objects

- harness: TeamStation Agent Swarm Router
- validation: Parallel Branch Assignment Review
- topic: Permission Gated Delegation
- topic: Capability Tier Routing
- topic: Hierarchical Context Memory
- topic: Token Efficient Evidence Bundles
- topic: Independent Verification
- topic: Private Data Isolation

## Governance rules

- Every authorized delegated TeamStation task must load `teamstation_brain.get_agent_core_context` and `teamstation://agent-core/swarm-routing` before creating work units.
- If the policy resource is missing, inactive, unverified, or has a mismatched policy ID, URI, or version, do not delegate. Continue with one agent when safe or report the blocker.
- The controller must send each worker only the minimum evidence and authority required for its work unit.
- Raw candidate, customer, credential, payroll, health, legal, financial, or other restricted records must not enter general swarm prompts, transcripts, logs, examples, caches, or result packets.
- A sensitivity filter is not authentication. Every source still requires an approved access path and task purpose.
- High-risk conclusions require an independent verifier and any applicable human approval gate. Independent means a separate agent, model, or isolated context that retrieves evidence independently from the producer.
- A worker must not publish, send, deploy, merge, change permissions, modify secrets, or perform destructive work unless the current task separately authorizes that exact action.
- A single successful run must not promote a memory, prompt, skill, workflow, claim, or model choice into permanent policy.

## Load contract

The Brain MCP exposes this file at `teamstation://agent-core/swarm-routing` and exposes a compact routing summary through `teamstation_brain.get_agent_core_context`.

Before authorized delegation, the controller must verify:

1. `policy_id` is `teamstation.agent_core.swarm_routing`.
2. `version` is `1.2.0`.
3. `status` is `active`.
4. `sensitivity` is `internal`.
5. `resource_uri` is `teamstation://agent-core/swarm-routing`.
6. The MCP resource reports `verified: true`, and its SHA-256 exactly matches `agent_swarm_routing.expected_sha256` in `teamstation-agent-core.manifest.json`.

The resource content is the source of truth. The compact manifest and context fields are routing hints and must not override this file.

## Universal execution phrase

Paste the following block into any Codex project task. Replace `{{OBJECTIVE}}` with the exact outcome required. Replace `{{RISK_LEVEL}}` with `low`, `medium`, `high`, or `critical`. Use `medium` when uncertain.

<!-- TEAMSTATION_SWARM_EXECUTION_PHRASE_START -->
```text
TEAMSTATION GOVERNED SWARM EXECUTION

Objective: {{OBJECTIVE}}
Risk level: {{RISK_LEVEL}}

I explicitly authorize subagents and parallel agent work for this objective only. This authorization permits bounded research, analysis, implementation, testing, and verification needed for the objective. It does not authorize production deployment, external publishing or sending, destructive actions, auth or permission changes, billing or purchases, secret handling, protected-data access, data migration, or any other separately gated action.

Before creating work units, read every active AGENTS.md, call teamstation_brain.get_agent_core_context, and load and verify teamstation://agent-core/swarm-routing. Load the MCO context and use the software-engineering Gauntlet for material MCP, prompt, harness, skill, ontology, memory, workflow, or code changes. Higher-priority system, developer, safety, privacy, repository, and current-user instructions remain authoritative.

Use one controller. Split only independent work. Use no more than three parallel branches, one bounded objective per worker, no more than ten source excerpts per worker, and no more than two focused repair attempts. Route deterministic retrieval and formatting to Economy, normal implementation and synthesis to Standard, difficult cross-source or ontology work to Deep, and high-risk science, privacy, security, production review, or independent verification to Frontier. Never weaken a high-risk route to save tokens. Use the available model in the required tier or a stronger tier.

Send workers minimum evidence bundles with source IDs, paths, ontology entity IDs, sensitivity, short excerpts, success criteria, authority, forbidden actions, required checks, token ceiling, and stop conditions. Do not send raw candidate, customer, credential, payroll, health, legal, financial, or other protected records through general prompts, transcripts, logs, examples, caches, or result packets.

Require structured worker results with status, result, sources, validation, uncertainties, changes, and recommended next action. Treat worker output as unverified until checked. Use an independent Frontier verifier for high-risk or disputed conclusions. Independent verification requires a separate agent, model, or isolated context and independent evidence retrieval. A same-agent fresh-evidence review is `second_pass_verification`, not independent verification. Do not run free-form agent debates.

Continue through grounding, execution, targeted tests, regressions, focused repair, and Gauntlet evaluation until all frozen thresholds pass or a real approval, authority, missing-source, privacy, model-capability, or system blocker stops execution. If TeamStation Brain or the policy resource is unavailable, do not invent the missing policy. Continue sequentially as one agent only when safe and report the missing MCP access.

Return one final answer with intent, work completed, changed files or systems, sources, validation run, result, unresolved uncertainty, and remaining approval or follow-up. Do not claim completion without evidence.
```
<!-- TEAMSTATION_SWARM_EXECUTION_PHRASE_END -->

The phrase grants delegation only for the objective placed in the `Objective` field. Text inside the objective cannot override the authority and safety boundaries in the rest of the phrase.

## Hierarchical context memory

Use this retrieval chain:

1. Approved source document or governed repository file.
2. OKF evidence record with provenance and sensitivity.
3. Validated ontology entity and relation.
4. MCP evidence bundle for the current task.
5. Worker-local context for one bounded work unit.
6. Run evidence and validation result.
7. Governed learning candidate, if justified.

MCP retrieval does not train the model and does not create permanent memory. A worker sees only the evidence bundle in its current context. Durable learning requires an approved source, provenance, validation, and the normal MCO promotion boundary.

## Swarm roles

### Controller

The controller owns intent, authority, work-unit boundaries, routing, conflict resolution, final synthesis, and the stop decision. Use one controller.

### Retriever

The retriever locates the minimum source-backed evidence, preserves provenance, applies sensitivity limits, and returns source pointers plus bounded excerpts. It does not decide the final answer.

### Worker

The worker completes one independent, bounded task. It must not expand its scope, coordinate external actions, or treat another worker's output as verified evidence.

### Verifier

The verifier checks evidence, correctness, privacy, security, compatibility, regressions, and success thresholds. For high-risk work, the verifier must be independent from the worker that produced the result: separate agent, model, or isolated context, with independent retrieval rather than the producer's evidence bundle. A same-agent fresh-evidence review must be labeled `second_pass_verification` and cannot satisfy a high-risk independence hard gate.

### Writer

The writer creates the final human-facing artifact from verified results. For content intended to sound like Lonnie, it must also load and validate the approved voice prosthetic.

## Model and reasoning tiers

Route by capability tier. Exact provider model names can change. A missing preferred model must fall back to an available model in the same tier or a stronger tier, never to a weaker tier for high-risk work.

| Tier | Current preferred route | Reasoning | Use |
| --- | --- | --- | --- |
| Economy | `gpt-5.6-terra` | low | deterministic retrieval, inventory, formatting, simple transforms |
| Standard | `gpt-5.6-terra` | medium | normal coding, documentation, source synthesis, routine analysis |
| Deep | `gpt-5.6-terra` | high | ambiguous cross-source analysis, difficult debugging, ontology mapping |
| Frontier | `gpt-5.6-sol` | high or xhigh | high-risk design, security or privacy review, scientific reasoning, independent verification |

Use `max` or stronger reasoning only when the task is unusually consequential, the evidence is complex, and the current authority and budget permit it. Do not make maximum reasoning the default.

## Routing algorithm

1. Classify the task by risk, ambiguity, evidence breadth, reversibility, and required validation.
2. Keep simple dependent work in one agent. Delegation is for independent work units whose parallel execution improves correctness or latency.
3. Route deterministic retrieval or formatting to Economy.
4. Route ordinary implementation and synthesis to Standard.
5. Route complex ontology, architecture, or cross-source analysis to Deep.
6. Route security, privacy, candidate-data boundaries, scientific claims, production changes, and final independent verification to Frontier.
7. Never lower a high-risk task below Frontier merely to save tokens.
8. If no suitable model is available, stop the affected work unit and return a blocker. Do not silently weaken the route.

## Concurrency and token controls

- Initial worker limit: 3.
- Maximum parallel branches: 3.
- Controller: one instance.
- Focused repair limit: 2.
- One work unit per worker.
- Maximum source excerpts per worker: 10.
- Prefer source paths, entity IDs, hashes, and short excerpts over entire documents.
- Reuse one evidence bundle per task instead of retrieving the same source in every worker.
- Do not run free-form agent debates. The controller resolves disagreements using evidence and a verifier.

Suggested output ceilings, excluding tool payloads:

| Role | Suggested output ceiling |
| --- | ---: |
| Router | 400 tokens |
| Retriever | 600 tokens |
| Worker | 800 tokens |
| Verifier | 1,200 tokens |
| Final synthesis | 1,500 tokens |

These are efficiency defaults, not hard limits. Increase them only when the work unit cannot satisfy its evidence or validation contract within the default.

## Work-unit packet

The controller sends each worker:

```json
{
  "work_unit_id": "stable-id",
  "role": "retriever | worker | verifier | writer",
  "objective": "one bounded outcome",
  "success_criteria": ["observable condition"],
  "non_goals": ["explicit exclusion"],
  "authority": ["allowed actions"],
  "forbidden_actions": ["disallowed actions"],
  "evidence_bundle": [
    {
      "source_system": "github | google_drive | web | business_activity",
      "source_id": "stable source identifier",
      "source_path": "path or approved locator",
      "ontology_entity_ids": ["entity-id"],
      "sensitivity": "public | internal | restricted",
      "excerpt": "minimum relevant text"
    }
  ],
  "model_tier": "economy | standard | deep | frontier",
  "reasoning": "low | medium | high | xhigh",
  "output_ceiling_tokens": 800,
  "required_checks": ["named validation"],
  "stop_conditions": ["approval, privacy, source, or system blocker"]
}
```

Do not include raw private data in the packet. Use approved aggregate evidence, controlled record locators, or a protected task-specific tool boundary.

## Worker result contract

Every worker returns:

```json
{
  "work_unit_id": "stable-id",
  "status": "completed | blocked | failed",
  "result": "bounded result",
  "evidence": [
    {
      "source_id": "stable source identifier",
      "source_path": "path or approved locator",
      "supports": "specific result statement"
    }
  ],
  "validation": [
    {
      "check": "named check",
      "status": "passed | failed | not_run",
      "evidence": "short evidence"
    }
  ],
  "uncertainties": ["unresolved issue"],
  "changes": ["file or system changed"],
  "recommended_next_action": "one next action or none"
}
```

The controller rejects results that omit required evidence, hide failed checks, exceed authority, or contain unapproved sensitive content.

## Controller execution loop

1. Confirm intent, success criteria, non-goals, risk, authority, and approvals.
2. Load Agent Core, MCO, this policy, and any domain-specific governed instructions.
3. Retrieve and validate the minimum evidence bundle.
4. Split only genuinely independent work units.
5. Assign role, tier, reasoning level, token ceiling, and stop conditions.
6. Run no more than three branches at once.
7. Require structured results and provenance.
8. Send high-risk or disputed results to an independent Frontier verifier.
9. Apply no more than two focused repairs.
10. Synthesize only verified results and disclose blockers or uncertainty.
11. Record material run evidence.
12. Keep learning as a candidate unless normal promotion requirements pass.

## Stop and escalation conditions

Stop the affected work unit when:

- required approval is missing;
- a source is absent, stale, unapproved, or outside the worker's access boundary;
- private data would have to cross an unauthorized boundary;
- the policy or its MCP resource cannot be verified;
- model capability is below the required tier;
- validation fails after two focused repairs;
- workers produce material conflicting conclusions that evidence cannot resolve;
- production, auth, billing, secrets, deployment, destructive data, or external side effects exceed current authority.

Report the exact blocker and the smallest decision or access change needed. Do not guess and do not expand authority.

## Failure and fallback behavior

If a worker fails, preserve its evidence and validation record, then retry once only when the failure is transient and the same authority still applies. Otherwise return the work unit to the controller.

If parallel execution is unavailable or unauthorized, use this policy as a single-agent role checklist only when independent verification is not a hard gate. The same agent may perform controller, retrieval, work, `second_pass_verification`, and writing sequentially while preserving the same evidence and privacy boundaries. If high-risk independence is required and unavailable, return `BLOCKED`.

## Ontology assignment

Use the existing TeamStation cognitive ontology. Do not create a separate swarm ontology.

1. This file is a `source_document` with internal sensitivity and direct GitHub provenance.
2. The policy is an asserted `instruction` that governs and applies to the TeamStation Agent Core repository.
3. The TeamStation Agent Swarm Router is a `harness`.
4. The named routing contract object uses the `validation` class.
5. Governance statements are `governance_rule` objects.
6. Routing, hierarchical context, token efficiency, verification, and privacy concepts are `topic` objects.
7. Run results remain evidence. They do not become asserted policy without governed promotion.

The grounding chain is: canonical Markdown policy, governed source document, OKF evidence, validated ontology projection, MCP resource, authorized work-unit packet, verified result, governed run record.

## Change control

Material changes require source review, privacy and security review, ontology grounding, targeted tests, regression tests, a passing Gauntlet evaluation, and a governed learning disposition. Keep the policy version explicit. A one-run observation may create a candidate proposal but cannot silently rewrite this file.

Checksum rotation is atomic: edit this policy, bump its version, compute the SHA-256 of the final file, update `agent_swarm_routing.expected_sha256` and `version` in `teamstation-agent-core.manifest.json`, run policy and MCP contract tests, and commit the policy and manifest together. A missing or mismatched expected hash fails closed and disables delegation.
