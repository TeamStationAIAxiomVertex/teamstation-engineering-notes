---
title: TeamStation Resource Stewardship Harness Policy
policy_id: teamstation.agent_core.resource_stewardship
version: 1.0.0
status: active
sensitivity: internal
owner: TeamStation Agent Core
resource_uri: teamstation://agent-core/resource-stewardship
activation: always_on_for_browser_use
effective_date: 2026-08-27
source_system: github
source_id: TeamStationAIAxiomVertex/teamstation-agent-core-mcp
---

# TeamStation Resource Stewardship Harness Policy

## Purpose

This is the canonical TeamStation contract for limiting agent-created browser resources, closing eligible resources at deterministic checkpoints, and preventing browser automation from accumulating avoidable local memory pressure.

The policy uses browser-resource counts and verified lifecycle events as enforceable proxies. It does not claim measured RAM reduction, longer battery life, longer laptop life, or operating-system recovery without separate host telemetry.

This policy never authorizes production changes, external sends, submissions, purchases, authentication actions, destructive work, global browser cleanup, process termination outside exact task ownership, or closure of any resource whose ownership or state is uncertain.

## Authority and precedence

Apply instructions in this order:

1. System and developer instructions.
2. Non-overridable safety, privacy, legal, security, protected-data, approval, production, and destructive-action controls.
3. The current user request and exact approvals within those controls.
4. Active repository `AGENTS.md` files.
5. TeamStation Universal Agent Harness, MCO Meta Harness, Gauntlet Loop, and Agentic Squad policy when activated.
6. This policy and its receipt contract.
7. Host-specific browser, computer-use, preview, and process-control instructions.
8. Task-specific defaults.

A request to use a browser does not authorize closing the user's tabs. A request to reduce resource use does not authorize global cleanup, inferred ownership, termination of shared processes, acceptance of destructive dialogs, or abandonment of in-progress work.

## Contract identity

- Canonical resource: `teamstation://agent-core/resource-stewardship`
- Policy ID: `teamstation.agent_core.resource_stewardship`
- Policy version: `1.0.0`
- Activation: `always_on_for_browser_use`
- Receipt schema: `.agents/skills/teamstation-universal-agent-harness/references/resource-stewardship-receipt.schema.json`
- Receipt schema resource: `teamstation://agent-core/resource-stewardship/schema`
- Read-only context tool: `get_resource_stewardship_context`
- Receipt validator: `validate_resource_stewardship_receipt`
- Execution prompt: `teamstation_resource_stewardship_execution`

## Prime directive

An agent may automatically close a browser resource only when every condition below is proven:

1. the current task created the resource;
2. the current agent received and retained the exact stable handle from that creation operation;
3. the resource is no longer needed by the task;
4. the resource has no protected state;
5. closure is allowed by the active host instructions;
6. the agent can close that exact handle without using a global or inferred selector; and
7. a fresh post-close inventory can confirm that the exact handle is absent.

If any condition is unknown, the resource is not eligible for automatic closure.

Never automatically close:

- a tab or window that existed before the task;
- the user's current, claimed, pinned, or ambient tab;
- a user tab temporarily reused by the agent;
- a tab created by another task, agent, worker, extension, application, or automation;
- a resource identified only through title, URL, index, visible position, focus, or a before-and-after list difference;
- a resource with unknown ownership after a crash, reconnect, host restart, or lost handle;
- all tabs, all windows, all browser processes, or a browser profile as a cleanup shortcut.

The exact handle returned by the current task's own creation call is the ownership proof. A list diff is observation, not ownership proof, because another actor may create or remove resources concurrently.

## Scope and definitions

This policy applies whenever a TeamStation agent uses or starts:

- a visible browser tab or window;
- an in-app browser tab;
- a headless browser context, page, or worker;
- a local preview server used for browser validation; or
- a browser operator delegated within an agentic squad.

Definitions:

- **task-owned**: created by this task and bound to an exact creation-returned handle or exact task-started process identity;
- **preexisting**: present before the task's acquisition baseline;
- **user-owned**: opened, claimed, pinned, reused, or retained by the user;
- **other-agent-owned**: created by another agent, worker, task, or lease holder;
- **unknown-owned**: ownership cannot be proven from the current task ledger;
- **transient**: created for bounded retrieval, inspection, validation, or comparison and not retained as a deliverable;
- **protected state**: a condition where automatic closure could lose work, credentials, progress, money, consent, or an external action;
- **dirty candidate**: a resource in which the agent typed, filled, selected, uploaded, attached, edited, or otherwise changed interactive state;
- **host-attested event**: a close or stop event supported by a separately authenticated host channel; it is never represented or proven by the caller-authored resource receipt.

## Resource budgets

The default visible-tab budget is one active task-owned transient tab per browser operator.

The hard visible-tab limit is two task-owned tabs across one task. The second tab is allowed only for one of these bounded reasons:

- `active_dependency`: one tab must remain active while the second supplies a required dependency;
- `controlled_comparison`: two live states must be compared and cannot be captured safely in one tab.

Close or reuse an eligible task-owned tab before opening another. Do not open a third task-owned visible tab. Do not treat preexisting or user-owned tabs as available cleanup budget.

One intentional retained tab is allowed for `user_requested_handoff`, including a user-requested deliverable review. `active_dependency` and `protected_state` retention are blockers, not budget workarounds.

## Acquisition gate

Before creating a visible tab or headless browser context:

1. verify that the host provides a fresh inventory operation;
2. capture the baseline inventory without recording raw URLs, titles, page content, form content, or authentication details;
3. verify that a creation operation returns a stable handle;
4. verify that an exact-handle close operation is available;
5. check the task ledger for a reusable task-owned resource;
6. reuse a safe task-owned resource when possible;
7. reuse the exact user-selected tab only when the task can do so without navigating away from or closing user state;
8. close an eligible finished task-owned resource and verify its absence when the budget is full; and
9. create a new resource only when the budget remains open.

If inventory, stable-handle creation, exact-handle closure, or close verification is unavailable, close the acquisition gate. Do not create another visible tab or headless context. Continue only through a safe existing resource, a non-browser connector, a bounded source fetch, or another lower-resource surface allowed by the task and host.

Missing capability never permits guessed cleanup. Report the cleanup blocker and do not claim that cleanup occurred.

## Ownership ledger

Record each task-owned resource immediately when it is created. The private runtime ledger must contain only:

- opaque task and resource identifiers;
- resource class;
- creation checkpoint;
- exact owner task and browser-operator lease;
- lifecycle state;
- protected-state code when applicable;
- close or stop attempt status; and
- runtime-reported close or stop status, which remains non-authoritative without separate authenticated host evidence.

Do not record raw URLs, titles, query strings, page text, form fields, authentication details, screenshots, customer data, or protected content in the stewardship ledger or receipt.

Allowed lifecycle states are:

```text
CREATED -> ACTIVE -> FINISHED -> CLOSE_ELIGIBLE -> CLOSE_REQUESTED -> CLOSE_VERIFIED
                         |              |
                         v              v
                  DIRTY_CANDIDATE   CLOSE_BLOCKED
                         |
                         v
                     PRESERVED
```

Typing, filling, selecting, file attachment, upload, edit, or state-changing interaction marks the resource `DIRTY_CANDIDATE`. Clear that state only after verified completion of the intended action, explicit approval to discard it, or a safe readback proving that closure cannot lose work or change an external outcome.

## Mandatory cleanup checkpoints

Evaluate the task-owned ledger at each applicable checkpoint:

- `PRE_OPEN`: before the first browser resource is created;
- `POST_EXTRACTION`: immediately after required data or evidence is captured;
- `PRE_NEW_TAB`: before every later tab or context creation;
- `PRE_DELEGATION`: before browser work is handed to another agent;
- `PRE_USER_WAIT`: before pausing for user input, approval, CAPTCHA, or authentication;
- `POST_SIDE_EFFECT`: after a verified send, submit, purchase, upload, or other approved side effect;
- `TASK_TERMINAL`: before reporting `COMPLETE`, `PARTIAL`, `BLOCKED`, or `FAILED`;
- `CRASH_RECOVERY`: after reconnecting when exact task handles and state can be recovered safely.

At every checkpoint, close only resources that meet the prime directive. Preserve protected resources, release no user claim by closing the tab, and record a bounded terminal state.

## Protected states

Automatic closure is forbidden when a resource contains or may contain:

- unsaved form, editor, draft, or composition state;
- a `beforeunload` warning or other possible discard confirmation;
- a pending upload, download, export, import, or file generation;
- authentication, SSO, password, passkey, OTP, recovery, or device-approval state;
- CAPTCHA, human verification, consent, or approval handoff;
- checkout, payment, purchase, billing, signature, submission, or destructive confirmation;
- an unverified or pending external side effect;
- an unfinished workflow or dependency;
- a user-requested handoff or deliverable review surface; or
- unknown state after a crash, disconnect, timeout, or lost host binding.

Do not auto-accept a destructive `beforeunload` or discard dialog. Do not close a tab to release a user claim. Release a software claim or lease through its own non-destructive operation, then preserve the user tab unless the user explicitly directs otherwise and the host permits it.

## Exact close and verification protocol

For one eligible task-owned tab:

1. resolve the exact creation-returned handle from the private ledger;
2. confirm that its owner task and browser-operator lease match the current task;
3. confirm that it is `FINISHED` and not protected or dirty;
4. invoke the host's close operation on that exact handle;
5. request a fresh inventory after the close operation;
6. mark `CLOSE_VERIFIED` only when the exact opaque handle is absent;
7. discard the closed tab binding while preserving the browser binding; and
8. record failure or unknown state if confirmation is unavailable.

A successful close call without fresh inventory is not verified cleanup. A caller-authored receipt is not host evidence. An MCP structural validator may validate receipt shape and internal consistency, but it cannot prove that a browser action occurred.

## Terminal states

- `clean`: every task-owned browser resource was verified closed, no protected resource remains, no close failed, and ownership is known.
- `preserved`: exactly one task-owned tab remains intentionally for `user_requested_handoff`, with no close failure or unknown ownership.
- `blocked`: a protected resource remains, a close or verification failed, capability is missing, ownership is unknown, or the acquisition gate is closed.
- `not_applicable`: no browser, headless context, or task-owned preview resource was used.

Do not report a clean terminal state when any active task-owned resource, failed close, protected resource, unknown ownership, or unverified closure remains.

## Swarm and delegation rules

- Use one browser-operator lease per task by default.
- Give the browser operator a bounded packet containing the objective, allowed resources, tab budget, protected-state rules, cleanup checkpoints, and return schema.
- Each worker closes only exact resources it created under its own task and lease.
- A controller must not infer ownership from a worker's tab list, URL, title, focus, index, or timing.
- Before delegation, the current browser operator closes eligible task-owned resources or preserves them with a reason.
- A worker returns opaque resource lifecycle facts, not page content or credentials, in the stewardship receipt.
- Parallel browser operators require an explicit task reason and separate ownership ledgers. Shared cleanup authority is forbidden.

## Headless browser and preview-process rules

Create headless contexts inside bounded lifecycle control and close each exact task-created context, page, and browser instance in a `finally` or equivalent guaranteed-cleanup path. Do not terminate a shared browser daemon, remote browser, extension host, profile, or unknown process.

For a local preview server:

- capture the exact task-started process identity and bound port at creation;
- stop only that exact process after the final browser check when it is no longer needed;
- never stop a preexisting, shared, user-started, other-agent, or unknown preview process;
- verify that the exact process ended before claiming cleanup; and
- preserve the process with a reason when the user needs the preview for handoff or review.

Process-name search, broad port cleanup, `killall`, wildcard termination, and global browser shutdown are not ownership proof.

## Receipt and evidence contract

The Resource Stewardship Receipt is a privacy-minimized structural report. It records counts, fixed status codes, and opaque identifiers only. Its JSON Schema enforces bounded shapes and several local invariants. A semantic validator must also enforce:

1. every opened ID appears exactly once across verified-closed, retained, and close-failure sets;
2. every closed, retained, and failed ID belongs to the opened set;
3. those sets are pairwise disjoint and each resource ID is unique;
4. `active_agent_owned_remaining` equals retained plus close-failure resources;
5. `clean`, `preserved`, `blocked`, and `not_applicable` match their policy definitions;
6. the same partition and ownership rules hold for headless contexts and task-started preview processes;
7. `host_event_receipt_hash` remains null because future authenticated host evidence must be stored and validated outside the caller-authored receipt; and
8. structural validity never sets authoritative execution evidence or cleanup verification to true by itself.

The receipt must set `host_event_receipt_hash` to null and `external_action_authority` and `measured_ram_claimed` to false. It grants no authority, carries no host attestation, and makes no hardware-performance claim.

## Failure and recovery rules

When inventory, stable creation handles, exact close, verification, or process identity is missing:

1. stop acquiring new browser resources;
2. preserve user, preexisting, other-agent, and unknown resources;
3. close only still-valid exact task handles that remain independently eligible;
4. use a safe lower-resource route when the task permits it;
5. end `blocked` if the required browser work or cleanup cannot be proven; and
6. report the smallest actionable blocker without exposing sensitive browser state.

After a crash or reconnect, recovered handles remain task-owned only when the host can bind them to the original task ledger. Otherwise mark ownership unknown and do not close them.

## Performance truth

The enforceable measurements in this contract are resource counts, lifecycle states, capability states, checkpoints, and verified host events. They are resource-hygiene proxies.

Do not claim that this policy reduced RAM, swap, energy use, browser renderer count, thermal load, battery drain, system crashes, or laptop wear unless separate host telemetry measured the claim against a defined baseline. Never translate a lower tab count into a fabricated memory or hardware-life estimate.

## Universal execution phrase

Replace the placeholders before use. This phrase controls browser-resource hygiene; it does not grant separately gated authority.

<!-- TEAMSTATION_RESOURCE_STEWARDSHIP_EXECUTION_PHRASE_START -->
```text
TEAMSTATION RESOURCE STEWARDSHIP EXECUTION

Task ID: {{TASK_ID}}
Objective: {{OBJECTIVE}}
Browser use: {{BROWSER_USE}}

Apply teamstation.agent_core.resource_stewardship version 1.0.0 before browser use. Capture a privacy-minimized baseline, keep one task-owned transient tab by default, and allow at most two only for an active dependency or controlled comparison.

Treat only the exact stable handles returned by this task's own creation calls as task-owned. Never auto-close preexisting, user, claimed, reused, other-agent, or unknown tabs. Never close all tabs. Never infer ownership from title, URL, index, focus, timing, or a list diff.

Before opening, reuse a safe task-owned resource, reuse the exact user tab without navigating away from user state when safe, or close and verify one eligible finished task-owned resource. If inventory, stable creation, exact close, or fresh-list verification is unavailable, close the acquisition gate and stop opening new resources.

Evaluate cleanup at PRE_OPEN, POST_EXTRACTION, PRE_NEW_TAB, PRE_DELEGATION, PRE_USER_WAIT, POST_SIDE_EFFECT, TASK_TERMINAL, and CRASH_RECOVERY when applicable. Protect unsaved work, beforeunload state, uploads, downloads, authentication, CAPTCHA, payments, submissions, pending side effects, unfinished workflows, handoffs, deliverables, and unknown crash state.

Each worker closes only what it created. Close headless contexts in guaranteed cleanup. Stop only exact task-started preview processes. Return a privacy-minimized receipt with opaque IDs and counts, never URLs, titles, content, form data, or credentials. Structural validation does not prove host actions, and tab counts do not prove RAM or laptop-life improvement.
```
<!-- TEAMSTATION_RESOURCE_STEWARDSHIP_EXECUTION_PHRASE_END -->

## Installation and portability

Install this policy, the Resource Stewardship Receipt schema, the Universal Agent Harness, and the pinned Agent Core manifest as one managed set. A portable install is incomplete unless the policy and schema hashes match, the schema parses, semantic contract tests pass, and host-specific browser instructions remain authoritative.

Installation cannot change global agent configuration, credentials, browser profiles, existing tabs, Git state, network settings, permissions, production configuration, or deployment state.

## Ontology assignment

Use the existing TeamStation cognitive ontology.

1. This file is an internal `source_document` with direct GitHub provenance.
2. This policy is an asserted `instruction` that governs Agent Core and browser-capable agents.
3. TeamStation Resource Stewardship Harness is a `harness`.
4. Resource Stewardship Receipt Contract is a `validation` object.
5. Resource ownership, browser lifecycle, cleanup checkpoints, protected state, browser budgets, headless cleanup, preview ownership, resource privacy, and performance truth are `topic` objects.
6. One runtime receipt is evidence only. It cannot silently become asserted policy, permanent memory, a host attestation, or a hardware-performance claim.

The grounding chain is canonical Markdown policy, governed GitHub source, OKF evidence, validated ontology projection, MCP resource, structural receipt validation, trusted host events when available, Gauntlet receipt, and governed learning disposition.

## Change control

Material changes require source review, browser-host contract review, privacy and security review, receipt-schema tests, semantic adversarial tests, portable installation validation, ontology grounding, regression tests, a passing Gauntlet evaluation, and a governed learning disposition.

Rotate policy and schema checksums atomically with the Agent Core manifest. Do not weaken ownership proof, protected states, acquisition gates, resource budgets, receipt privacy, post-close verification, host-attestation boundaries, or performance-truth rules to accommodate a failing implementation.
