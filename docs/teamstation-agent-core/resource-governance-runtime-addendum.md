---
title: TeamStation AI Resource Governance Runtime Addendum
policy_id: teamstation.agent_core.resource_governance_runtime
version: 2.0.0
status: proposed
runtime_enforced: false
sensitivity: internal
owner: TeamStation AI
machine_profile: MAC_36_GB
resource_uri: teamstation://resource-governance/runtime-lifecycle/v2
extends_policy_id: teamstation.agent_core.resource_stewardship
extends_policy_version: 1.0.0
competing_installed_policy: false
source_system: repository_workspace
source_id: TeamStationAIAxiomVertex/teamstation-agent-core-mcp
source_path: docs/teamstation-agent-core/resource-governance-runtime-addendum.md
source_revision: runtime_resolved
github_main_provenance: false
---

# TeamStation AI Master Harness Addendum
## Resource Custody, Memory Safety, and Runtime Lifecycle Contract

- **Policy ID:** `teamstation.agent_core.resource_governance_runtime`
- **Version:** 2.0.0
- **Status:** `PROPOSED`, not installed, not runtime-enforced
- **Owner:** TeamStation AI
- **Machine profile:** Apple Silicon Mac, 36 GB unified memory
- **Applies to:** Codex and ChatGPT desktop tasks, Agentic Squad sessions, in-app browser sidecars, Computer Use sessions, renderers, Node and Python helpers, MCP processes, preview servers, watchers, and other task-owned processes

---

## 1. Executive decision

TeamStation agents must stop treating tabs, agent sessions, and helper processes as disposable objects that the operating system will eventually clean up.

Every persistent resource must have a known owner, a current purpose, a hard limit, an expiration time, a cleanup method, and a verified closure receipt.

Core invariant:

```text
No resource acquisition without a host-minted lease.
No clean terminal receipt while eligible task resources remain.
No cleanup claim without host-executed teardown and fresh verification.
```

The operating rule is:

```text
Reuse before opening.
Close before replacing.
Run sequentially before expanding.
Release the runtime, not only the visible tab.
Never report COMPLETE while agent-owned resources remain unaccounted for.
```

This is a host-runtime contract. A Markdown instruction can define the policy, but it cannot guarantee memory release by itself. The Codex host must enforce resource admission, ownership, lifecycle hooks, cleanup, pressure response, and receipts.

---

## 2. Incident basis and truth boundary

User-supplied internal incident evidence captured on August 27, 2026, not independently remeasured or verified by this repository change:

- The host has 36 GB of unified memory.
- macOS displayed an application-memory exhaustion warning.
- The Force Quit window attributed 98.43 GB to ChatGPT and 8.64 GB to Chrome at the time of the incident.
- A later read-only snapshot found about 17.6 GiB of combined ChatGPT and Codex RSS.
- The primary Codex backend alone was about 15.5 GiB.
- The backend had 73 direct child processes, including 42 Node processes, 20 Python processes, and 9 Computer Use clients.
- About 6.3 GiB of swap remained in use after immediate memory pressure recovered.
- Twenty TeamStation MCP Python processes used only about 55 MiB combined at that snapshot.
- The in-app browser reported zero currently visible sidecar web tabs during the later snapshot.

The supplied incident evidence records severe host-level resource exhaustion. These values are historical incident inputs, not current live telemetry, and they do not prove that visible tabs were the only cause.

The strongest current finding is that Codex task and backend retention is the main pressure surface. Closing a visible tab is insufficient when its agent runtime, renderer, helper processes, Computer Use session, or task-scoped MCP lease remains alive.

Memory numbers use different accounting systems. Force Quit values, physical footprint, and summed RSS must not be presented as interchangeable. Runtime decisions should prefer macOS memory pressure and physical footprint, with RSS used only as a labeled fallback.

### Current enforcement gap

The newer Agent Core already contains draft Resource Stewardship v1.0.0 instructions, schemas, tests, and server changes. That work is an implementation baseline, not proof of active cleanup:

- The changes are not yet durable in the active global runtime.
- The current global configuration still points to the older Brain runtime.
- Its validator checks structural receipts, but it explicitly does not prove host cleanup.
- The host can retain Node REPL kernels, Computer Use clients, nested app servers, task-scoped MCP processes, hidden webviews, and renderer state after a visible page is gone.
- Count-only detached-page cleanup is not a memory-pressure control.

This v2.0.0 addendum extends Resource Stewardship v1.0.0 into a required host enforcement contract. It is one versioned extension of the installed v1 policy, not a second or competing installed policy. Until approved rollout reaches the required host-enforced stages, v1 remains the active instruction layer and this v2 addendum remains proposed and not runtime-enforced.

---

## 3. Authority and precedence

This addendum extends the invariant kernel of the TeamStation Master Harness.

It adds resource custody to:

- Intent and Context control
- MCO planning
- Agentic Squad dispatch
- MCP tool use
- Browser and Computer Use execution
- Gauntlet validation
- Observability receipts
- OKF learning proposals
- Ontology definitions
- Obsidian sidecar exports

It does not weaken safety, privacy, source authority, protected-data handling, approval gates, minimal-change rules, or truthful terminal status.

When rules conflict:

1. Platform safety, law, privacy, and explicit user authority control.
2. User-owned work and unsaved state receive protection.
3. The stricter resource-safety rule controls.
4. Resource pressure may reduce concurrency, but it may not broaden authority.

Tool availability never grants authority to close user-owned resources, discard user work, terminate shared services, or force-quit an application.

---

## 4. Normative language

- `MUST` and `MUST NOT` are hard requirements.
- `SHOULD` is the default unless a documented exception applies.
- `MAY` is optional behavior within existing authority.
- `UNKNOWN` is a real state. It must never be converted into a guessed value or a silent pass.

---

## 5. Governed resource types

This contract governs persistent or potentially persistent resources:

- Codex task runtimes
- Child-agent and verifier sessions
- Agent-created task tabs
- In-app browser sidecar tabs
- Browser pages and automation contexts
- Computer Use sessions
- Renderers and webviews
- Agent-owned Node and Python helpers
- Preview and development servers
- File watchers and persistent test runners
- Long-running builds or validation jobs
- Agent-launched MCP server instances
- Task-scoped MCP leases
- Temporary background utilities
- Downloads, uploads, and authenticated browser states that keep a task alive

One-shot commands that terminate normally do not need a persistent lease, but they still require bounded execution and truthful status.

---

## 6. Ownership classes

Every resource MUST receive one ownership class before it can be cleaned up automatically.

### `AGENT_OWNED`

Created by an agent for the current governed task. The host may close or terminate it after the safe-close gate passes.

Examples:

- A sidecar tab opened through an agent tool
- A child-agent session dispatched by the controller
- A preview server started for validation
- A task-specific browser context
- A dedicated MCP process launched for that task

### `USER_OWNED`

Created, opened, or retained by the user. Automatic cleanup is forbidden.

Examples:

- The user's Chrome tabs
- The current user-owned Codex task
- A user-started development server
- A document or form containing unsaved work

### `PLATFORM_MANAGED`

Owned by Codex, ChatGPT, macOS, or another host platform. Task cleanup may release a lease, but it MUST NOT kill the platform process.

Examples:

- The main ChatGPT application
- The protected root conversation
- Shared app services
- A host-managed MCP process used by multiple tasks

### `SHARED`

An agent-created resource that the user has taken over, edited, or explicitly asked to keep. Shared resources receive user-owned cleanup protection.

### `UNCLASSIFIED`

Ownership cannot be proven. The host MUST treat it as user-owned for cleanup and MUST block new persistent resource creation until ownership is resolved.

---

## 7. Ownership invariants

- Only verified `AGENT_OWNED` resources may be closed automatically.
- User-owned, shared, platform-managed, and unclassified resources MUST remain untouched.
- The main ChatGPT, Codex, Chrome, or macOS application MUST NOT be force-quit without explicit user approval.
- Broad process-name termination is forbidden.
- Process cleanup requires PID, process start time, parent or process-group evidence, command identity, and owning task.
- PID identity MUST be checked again immediately before termination.
- Claimed user tabs remain user-owned. The agent releases control instead of closing them.
- An unregistered resource is never assumed to be agent-owned.
- User interaction changes an agent-owned resource to `SHARED` unless ownership remains explicitly controlled and the interaction was read-only.
- Closing a UI tab is not proof of cleanup. Its task-runtime lease and owned descendants must also reconcile.

---

## 8. Resource ledger

Every persistent resource MUST receive a host-minted lease and be registered transactionally before use. If the host cannot mint and register the lease, the host MUST NOT create the resource. Agent-authored identifiers never establish ownership.

```yaml
resource_record:
  resource_id:
  resource_type:
  ownership:
  task_id:
  owner_agent_id:
  parent_resource_id:
  purpose:
  required_for:
  created_at:
  last_used_at:
  last_activity_at:
  next_required_at:
  expires_at:
  cleanup_handler:
  tab_or_session_handle:
  pid:
  process_group_id:
  process_start_time:
  working_directory:
  shared_service: false
  protected_state:
  retention_reason:
  pressure_state_at_creation:
  lifecycle_state:
  exception_lease_id:
```

The ledger MUST NOT store tokens, cookies, URL credentials, private form contents, secret query parameters, full browsing history, customer data, or protected source content.

For browser evidence, record the minimum safe origin, title fingerprint, or source identifier needed for reconciliation.

---

## 9. Resource admission gate

No tab, agent, browser context, Computer Use session, preview server, watcher, or persistent process may start until admission passes.

```text
RESOURCE_ADMISSION =
    ownership_known
    AND exact_purpose_exists
    AND existing_resource_cannot_safely_serve_the_purpose
    AND cleanup_handler_exists
    AND ledger_is_available
    AND resource_budget_has_capacity
    AND pressure_state_allows_creation
    AND task_authority_allows_use
```

Valid results:

```text
ADMIT
REUSE_EXISTING
DEFER_UNTIL_SLOT_RELEASED
DENY_RESOURCE_PRESSURE
DENY_OWNERSHIP_UNKNOWN
DENY_CLEANUP_UNAVAILABLE
```

Before opening anything new, the controller MUST:

1. Reconcile existing task resources.
2. Identify resources that have lost relevance.
3. Close safe, agent-owned, irrelevant resources.
4. Reuse an existing resource when possible.
5. Confirm that the requested resource fits the current pressure state.
6. Register the resource and its cleanup trigger.
7. Open it only after the reservation succeeds.

### Close-before-open invariant

```text
Open(NewResource) is allowed only after:
Close(OldIrrelevantResource)
AND VerifyClosed(OldIrrelevantResource)
AND Reserve(NewResource)
```

The host MUST NOT open first and clean up later when the task is at a resource cap. That creates the transient peak this contract is designed to prevent.

---

## 10. Default limits for this 36 GB Mac

These are maximums, not targets.

| Resource | Normal limit | Restricted limit | Critical limit |
|---|---:|---:|---:|
| Total active task runtimes, including controller | 3 | 1 | 1 controller only |
| Active specialist runtimes | 2 | 0 | 0 |
| Nested agent dispatch | 0 | 0 | 0 |
| Browser custodians | 1 | 1 | 0 new |
| Agent-owned sidecar tabs across the task | 3 | 1 | 0 new |
| Agent-owned sidecar tabs per agent | 1 | 1 | 0 new |
| Browser automation contexts | 1 | 1 existing | 0 new |
| Computer Use sessions | 1 | 1 existing | 0 new |
| Preview or development server leases | 1 | 0 new | 0 new |
| Persisted user-handoff resources | 1 | 1 | 1 protected |
| Dedicated MCP instance per server and task | 1 | 0 new | 0 new |

Time limits:

- Idle agent runtime: 180 seconds
- Sidecar warm retention without an active step: 300 seconds
- Blocked-task browser retention: 300 seconds
- Authenticated handoff lease: 900 seconds
- Preview exception lease: 1,800 seconds
- Orphan reconciliation grace period: 30 seconds

The verifier replaces a completed specialist slot. It does not create a fourth concurrent workload.

The controller MUST NOT delegate spawning authority to child agents. Nested agent trees are prohibited under this hardware profile.

---

## 11. Relevance states

Each persistent resource has one relevance state:

- `REQUIRED_NOW`: needed by the exact action currently running.
- `REQUIRED_NEXT`: needed by one named next action scheduled within five minutes.
- `HANDOFF`: explicitly preserved for the user, with a bounded lease.
- `NOT_REQUIRED`: no exact current or next action depends on it.

An agent-owned `NOT_REQUIRED` resource MUST close.

"Might need it later" is not a valid reason to keep a resource alive.

---

## 12. Lifecycle state machines

### Sidecar, tab, and browser resource

```text
PROPOSED
  -> RESERVED
  -> OPENING
  -> ACTIVE
  -> REQUIRED_NEXT
  -> CLOSE_DUE
  -> CLOSING
  -> CLOSED
  -> VERIFIED_RELEASED
```

Failure or exception states:

```text
HANDOFF
BLOCKED_UNSAVED
OPEN_FAILED
CLOSE_FAILED
ORPHANED
OWNERSHIP_UNKNOWN
```

### Agent runtime

```text
PLANNED
  -> DISPATCHED
  -> ACTIVE
  -> CHECKPOINTING
  -> RESULT_RECEIVED
  -> RECONCILING
  -> TERMINATED
  -> VERIFIED_RELEASED
```

### Preview or child-process group

```text
DECLARED
  -> STARTING
  -> RUNNING
  -> QUIESCING
  -> STOPPED
  -> VERIFIED_RELEASED
```

No resource reaches `VERIFIED_RELEASED` merely because it disappeared from the UI.

---

## 13. Memory pressure signals

The host SHOULD sample:

- `SYSTEM_PRESSURE`: macOS green, yellow, or red pressure state
- `HOST_FOOTPRINT`: physical footprint of the ChatGPT and Codex process family
- `BACKEND_FOOTPRINT`: physical footprint of the primary Codex backend
- `OWNED_EXTERNAL_FOOTPRINT`: verified task-owned processes outside the host
- `SWAP_USED`: current encrypted swap usage
- `SWAP_TREND`: swap growth over time
- `RESOURCE_COUNTS`: active tasks, tabs, browser contexts, Computer Use sessions, previews, and MCP leases

If physical footprint is unavailable, the host MAY use summed RSS as a conservative proxy, but the receipt MUST label it `RSS_PROXY`.

Unavailable telemetry remains `UNKNOWN`. Missing pressure telemetry forces restricted mode.

---

## 14. Pressure state machine

```text
NORMAL -> WATCH -> RESTRICTED -> CRITICAL -> RECOVERY -> NORMAL
```

Escalation uses the highest state triggered by any reliable signal.

| State | Any trigger | Mandatory response |
|---|---|---|
| `NORMAL` | Green pressure, host footprint below 8 GiB, backend below 6 GiB, no rapid swap growth, counts below caps | Bounded controller plus two specialists, one browser custodian, normal cleanup |
| `WATCH` | Yellow pressure, host footprint at least 8 GiB, backend at least 6 GiB, swap grows 1 GiB in 10 minutes, or a count reaches 80 percent of cap | Stop nonessential creation, reconcile, close idle resources, reduce to controller plus one specialist |
| `RESTRICTED` | Yellow persists 60 seconds, host footprint at least 12 GiB, backend at least 9 GiB, swap grows 2 GiB in 10 minutes, ownership telemetry fails, or a hard cap would be exceeded | Block new agents, previews, browser contexts, and Computer Use sessions, keep one active agent, finish sequentially |
| `CRITICAL` | Red pressure, application-memory warning, host footprint at least 18 GiB, backend at least 12 GiB, swap grows 4 GiB in 10 minutes, host pauses, or reconciliation fails | Freeze new work, checkpoint, release every safe agent-owned resource, terminate non-controller agent runtimes, verify recovery |
| `RECOVERY` | Critical cleanup has run | One active agent, one protected handoff maximum, no new preview, asynchronous sampling until stable |

Stable recovery requires:

- Green pressure for five minutes
- Host footprint below 8 GiB
- Backend footprint below 6 GiB
- No rapid swap growth
- Reconciled ledger
- Zero unleased agent-owned orphan resources

The out-of-memory screenshot is an automatic `CRITICAL` event. It is not necessary to wait for every numeric threshold.

---

## 15. Critical cleanup order

On `CRITICAL`, the controller MUST preserve enough state to report, then execute this order:

1. Reject pending resource creation.
2. Cancel pending tab opens and agent dispatches.
3. Checkpoint active task results and source references.
4. Close idle agent-owned sidecar and browser tabs.
5. Stop unused agent-owned previews, watchers, and Computer Use sessions.
6. Close remaining safe agent-owned tabs.
7. Stop verified task-owned process groups.
8. End non-controller child-agent sessions.
9. Release task-scoped MCP leases.
10. Verify handles, process groups, and memory signals.
11. Enter `RECOVERY`.
12. Ask the user before any main-application restart.

Critical pressure never authorizes closing user-owned tabs, discarding a form, killing an unrelated process, submitting an external action, or force-quitting the main application.

---

## 16. Safe-close gate

Automatic close is allowed only when every applicable condition passes:

```text
SAFE_CLOSE =
    ownership_is_agent_owned
    AND identity_matches_ledger
    AND no_active_tool_call
    AND no_unsaved_user_work
    AND no_beforeunload_protection
    AND no_active_upload_or_download
    AND no_authentication_callback
    AND no_captcha_or_user_handoff
    AND no_payment_or_protected_transaction
    AND no_pending_user_approval
    AND required_evidence_is_persisted
    AND cleanup_target_is_exact
```

If `SAFE_CLOSE = 0`:

- Preserve the resource.
- Record the exact blocking condition.
- Block replacement resources when the cap is reached.
- Return `BLOCKED` if safe progress cannot continue.

### Exception and handoff leases

A resource may remain open only through a bounded exception lease:

```yaml
exception_lease:
  lease_id:
  resource_id:
  reason:
  ownership:
  approved_by:
  issued_at:
  expires_at:
  renewal_count:
  cleanup_trigger:
```

Valid reasons include active user inspection, exact authenticated state for the next approved action, a running bounded test, a debugging state that cannot be reconstructed safely, or a temporary two-tab comparison.

Rules:

- "Useful later" is invalid.
- One automatic renewal maximum.
- User-requested long-term retention requires explicit ownership transfer.
- Transfer requires a recorded user handoff. Silent transfer is forbidden.
- A lease does not remove the resource from pressure calculations.
- A lease protects dirty or user-owned state, but it does not authorize new resource creation during critical pressure.

Close verification requires:

1. The UI or tool handle is absent.
2. The owning runtime lease is released.
3. Verified task-owned descendants have exited or returned to a shared pool.
4. Task-scoped MCP leases are released.
5. A post-close pressure sample is recorded after the configured grace period.

Memory does not have to fall instantly for the handle to be closed, but the receipt MUST record the actual result. It MUST NOT invent reclaimed memory.

---

## 17. Sidecar and browser rules

- One Browser Custodian owns all live browser work for a task.
- Specialists SHOULD consume persisted evidence instead of opening their own tabs.
- The Browser Custodian SHOULD navigate an existing agent-owned tab before opening another.
- A second tab requires a named comparison, authentication, or verification reason.
- Agent-created tabs close when their exact action completes and no `REQUIRED_NEXT` step exists.
- Claimed user tabs are released, not closed.
- `HANDOFF` and deliverable tabs require a lease and explicit ownership state.
- A blocked task releases browser resources before asking the user, unless one visible page is required for the handoff.
- A completed specialist MUST return zero agent-owned live tabs.
- If reliable close capability is missing, the task enters one-tab serialized mode and MUST NOT claim automatic cleanup.
- Agent-created browser sessions SHOULD default to `disposeAfterSessionActivity: true`.
- Hidden browser webviews MUST be created lazily when browser work begins, not at task startup.
- Agent-created tabs MUST NOT receive an automatic 30-minute retention window.
- A conversation may remain visible in the task sidebar while its inactive backend runtime is drained.

For Codex task tabs, the app host must map:

```text
task_tab_id
<-> task_runtime_id
<-> agent_session_ids
<-> renderer_or_webview_ids
<-> process_group_ids
<-> computer_use_session_ids
<-> mcp_lease_ids
```

Closing the task tab MUST trigger reconciliation of that entire ownership graph.

---

## 18. Agentic Squad rules

### Controller

- Owns the task resource budget and ledger.
- Is the only actor allowed to dispatch agents.
- Performs admission before every dispatch.
- Reconciles after every specialist result.
- Reduces parallel work when pressure rises.
- Owns the final cleanup receipt.

### Specialist

- Receives a bounded task and a bounded resource allocation.
- Cannot spawn another agent.
- Cannot silently expand tabs, contexts, previews, or processes.
- Must close its owned resources before returning a final result.
- Must report cleanup failure truthfully.

### Independent verifier

- Replaces a released specialist slot.
- Uses persisted evidence when independence does not require a live source.
- Opens a temporary tab only when independent retrieval is necessary.
- Closes temporary resources immediately after verification.
- Fails the resource gate when leaks or untracked ownership remain.

The Resource Custodian is a controller function, not another model agent. The system MUST NOT solve memory pressure by spawning a monitoring agent.

---

## 19. Preview, helper, and process rules

- Every persistent process starts inside a task-owned process group when the platform supports it.
- Every process record includes PID, parent PID, group ID, start time, command identity, working directory, owner task, and expected lifetime.
- Cleanup first requests graceful shutdown.
- One bounded escalation is allowed only for descendants whose identity and ownership still match.
- `killall`, broad name matching, unresolved PID termination, and application-wide cleanup are forbidden.
- User-started servers are never stopped automatically.
- Preview servers stop immediately after final validation, task cancellation, or task completion.
- A blocked task may keep one preview for five minutes unless a valid exception lease exists.
- A task reconnect runs an orphan sweep before new work begins.

An orphan may be stopped only when its agent ownership, identity, start time, expired lease, and inactive task are all proven.

---

## 20. MCP Core rules

- Read-only, stateless TeamStation MCP services SHOULD use one shared host instance when privacy and isolation rules allow it.
- Dedicated MCP instances require one task-scoped lease and one cleanup handler.
- A task releases its lease when the task completes, blocks, cancels, or loses relevance.
- Shared MCP processes are platform-managed, reference-counted, and MUST NOT be killed while any active lease remains.
- MCP consolidation must never mix protected task context, clients, or permissions.
- The Brain MCP may publish the versioned policy and evaluate plans.
- The host orchestrator, not the Brain model response, must enforce tabs, processes, and pressure limits.
- Observability receives metadata-only resource events and receipts.
- No MCP response may silently expand a resource budget.

Recommended MCP resource:

```text
teamstation://resource-governance/runtime-lifecycle/v2
```

Recommended controlled tools:

```text
resource_preflight
resource_register
resource_heartbeat
resource_release
resource_reconcile
resource_pressure
resource_receipt
```

These tools must report policy. They do not receive authority to close user-owned resources.

---

## 21. MCO resource block

Every material MCO plan MUST include:

```yaml
resource_plan:
  hardware_profile: MAC_36_GB
  expected_task_runtimes:
  maximum_concurrent_runtimes:
  expected_sidecar_tabs:
  maximum_sidecar_tabs:
  browser_context_required:
  computer_use_required:
  preview_server_required:
  dedicated_mcp_leases:
  persistent_process_groups:
  expected_duration:
  cleanup_points:
  exception_leases:
  final_reconciliation_required: true
```

The plan is `NON_DISPATCHABLE` when:

- Resource needs are undefined.
- Cleanup handlers are missing.
- Requested counts exceed the current pressure-state limits.
- Ownership cannot be classified.
- The runtime lacks a reliable close or stop capability.
- Current system pressure does not allow safe execution.

---

## 22. Gauntlet resource gate

Resource validation is a hard gate:

```text
RESOURCE_GATE =
    ownership_complete
    AND ledger_complete
    AND admission_enforced
    AND caps_respected
    AND pressure_policy_respected
    AND cleanup_verified
    AND no_unleased_orphans
    AND receipt_complete
    AND user_owned_resources_touched = 0
```

A soft score cannot compensate for a failed resource gate.

If the gate fails:

- The task cannot report clean `COMPLETE`.
- One focused cleanup repair is allowed.
- A failed repair returns `PARTIAL`, `BLOCKED`, or `FAILED` with the exact reason.
- New persistent resource creation remains blocked.

---

## 23. Ontology and OKF additions

Add these governed object types:

- `Resource`
- `ResourceLease`
- `PressureSample`
- `CleanupEvent`
- `ResourceException`
- `ResourceReceipt`

Add these relationships:

```text
Task OWNS ResourceLease
Agent USES Resource
ResourceLease CONTROLS Resource
Resource HAS_STATE LifecycleState
PressureSample RESTRICTS ResourceAdmission
CleanupEvent RELEASES Resource
ResourceException EXTENDS ResourceLease
ResourceReceipt PROVES ResourceReconciliation
```

Raw process output is evidence, not ontology truth. Validated patterns may become OKF learning proposals after review. A single incident MUST NOT silently redefine system-wide limits.

---

## 24. Observability and Obsidian sidecar

Observability records metadata-only events:

- Admission result
- Ownership class
- Pressure state
- Counts by resource type
- Cleanup trigger
- Close result
- Exception reason
- Reclaimed-memory value when measurable
- Final resource gate

It MUST NOT store secrets, cookies, private page content, complete browsing history, or sensitive customer data.

The Obsidian sidecar may receive an approved, redacted incident summary or operational lesson through the governed one-way export path.

The Obsidian sidecar is non-authoritative. It cannot change thresholds, reopen resources, bypass admission, or promote an incident conclusion into policy.

---

## 25. Resource receipt

Every material task that used persistent resources produces this metadata-only receipt:

```yaml
resource_reconciliation_receipt:
  task_id:
  policy_version: 2.0.0
  machine_profile: MAC_36_GB
  pressure_state_start:
  pressure_state_maximum:
  pressure_state_end:
  memory_metric_type: PHYSICAL_FOOTPRINT | RSS_PROXY | UNKNOWN
  host_memory_before:
  host_memory_after:
  backend_memory_before:
  backend_memory_after:
  swap_before:
  swap_after:
  resources_created:
  resources_reused:
  resources_closed:
  agent_runtimes_dispatched:
  agent_runtimes_terminated:
  process_groups_started:
  process_groups_stopped:
  mcp_leases_released:
  active_exception_leases:
  unleased_agent_owned_remaining:
  cleanup_failures:
  user_owned_resources_touched: 0
  platform_processes_force_quit: 0
  telemetry_status:
  resource_gate:
  task_status:
```

Unknown values remain `UNKNOWN`. No value may be guessed to make the gate pass.

### Dual receipt authority

The agent may create a privacy-minimized structural receipt. That receipt is useful, but it is not authoritative proof that memory or processes were released.

The trusted host MUST issue a separate host receipt:

```yaml
host_resource_receipt:
  host_event_id:
  runtime_lease_id:
  policy_id: teamstation.agent_core.resource_governance_runtime
  policy_version: 2.0.0
  policy_hash:
  app_build:
  pressure_state_before:
  pressure_state_after:
  resource_classes_acquired:
  resource_classes_released:
  opaque_release_ids:
  process_group_exit_results:
  fresh_inventory_result:
  retained_protected_counts:
  release_failure_codes:
  aggregate_memory_before:
  aggregate_memory_after:
  host_attestation:
```

The host receipt contains no URLs, titles, queries, page content, form data, credentials, or protected records. Observability stores only its digest, bounded counts, reason codes, and terminal state.

---

## 26. Truthful terminal states

### `COMPLETE`

Allowed only when the task succeeded, reconciliation ran, the resource gate passed, no unleased agent-owned resource remains, and every exception is valid and recorded.

### `PARTIAL`

Use when useful work completed but bounded cleanup remains incomplete. Include reason `RESOURCE_CLEANUP_INCOMPLETE`.

### `BLOCKED`

Use when safe continuation requires user closure, approval to restart an application, restored telemetry, working close capability, ownership resolution, or recovered resource capacity.

### `FAILED`

Use when enforcement was bypassed, user-owned state was touched, a verified agent-owned leak could not be contained, or a receipt was fabricated.

Producing the requested artifact is not enough for `COMPLETE` when agent-owned resources are leaking.

---

## 27. Required host enforcement

The Codex host must provide these components:

1. **Ownership registry:** maps task, agent, tab, browser context, renderer, helper process, Computer Use session, preview, and MCP lease.
2. **Admission interceptor:** runs before agent dispatch, tab creation, browser context creation, Computer Use startup, preview launch, and persistent process spawn.
3. **Lifecycle hooks:** run after tool completion, agent result, phase transition, block, cancellation, task close, task archive, host reconnect, and final report.
4. **Pressure sampler:** reads reliable macOS pressure, physical footprint, swap trend, and resource counts outside the model context.
5. **Cleanup executor:** closes exact agent-owned handles and process groups only.
6. **Orphan reconciler:** finds expired agent-owned leases after crashes or reconnects.
7. **Receipt writer:** records truthful metadata without sensitive content.
8. **Idle janitor:** runs outside the model after every resource event and every 30 seconds while persistent leases exist.

Required host events:

```text
beforeAgentDispatch
beforeTabOpen
beforeBrowserContextOpen
beforeComputerUseStart
beforePersistentProcessStart
afterToolUse
onAgentResult
onAgentFailed
onAgentInterrupted
onTaskBlocked
onTaskCancelled
onTaskTimeout
onTaskClosed
onTaskArchived
onTaskDeleted
onPressureChange
onHostReconnect
onAppServerDisconnected
onRendererProcessGone
onChildProcessGone
onCrashRecovery
beforeFinalReport
```

The pressure sampler and janitor must be lightweight host services. They MUST NOT be model agents. The sampler SHOULD use host process metrics, renderer working-set totals, renderer counts, macOS pressure, and swap trends. It SHOULD apply hysteresis so the system does not reopen resources immediately after cleanup.

Janitor defaults:

- Terminal task resource: cleanup immediately
- Idle hidden webview: 60 seconds
- Idle browser operator: 120 seconds
- Idle Node REPL or task tool session: short versioned TTL
- Explicit user handoff: one retained tab maximum

If Codex does not expose a supported task-tab close and runtime teardown hook, this policy cannot honestly claim full enforcement. UI automation MUST NOT guess which user tabs are safe to close.

### Crash reconciliation

The host MUST persist a privacy-safe lease journal. On restart or reconnect it must:

1. Load unfinished leases.
2. Inventory host browser pages, renderers, sessions, and child processes.
3. Match exact host metadata.
4. Verify process birth time before any termination.
5. Clean only proven agent-owned resources.
6. Mark unmatched resources `OWNERSHIP_UNKNOWN`.
7. Keep the admission gate closed until reconciliation finishes.

Reliable cleanup after a full host crash may require a small supervisor or broker outside the crashed app process. That supervisor must still obey exact ownership and must never perform broad global cleanup.

---

## 28. Default policy block

```yaml
teamstation_resource_governance:
  policy_id: teamstation.agent_core.resource_governance_runtime
  version: 2.0.0
  enforcement: proposed
  hardware_profile:
    unified_memory_gib: 36
  budgets:
    active_task_runtimes_total: 3
    active_specialists: 2
    nested_agent_dispatch: 0
    browser_custodians: 1
    agent_owned_tabs_total: 3
    agent_owned_tabs_per_agent: 1
    browser_contexts: 1
    computer_use_sessions: 1
    preview_server_leases: 1
    persisted_handoffs: 1
  ttl_seconds:
    idle_agent_runtime: 180
    sidecar_warm_retention: 300
    blocked_task_browser: 300
    authenticated_handoff: 900
    preview_exception: 1800
    orphan_grace: 30
  pressure_gib:
    watch_host: 8
    restricted_host: 12
    critical_host: 18
    watch_backend: 6
    restricted_backend: 9
    critical_backend: 12
  controls:
    reuse_before_open: true
    close_before_replace: true
    close_requires_verified_release: true
    unknown_ownership_is_protected: true
    missing_telemetry_state: RESTRICTED
    user_owned_auto_close: false
    main_application_auto_quit: false
    agent_browser_dispose_after_session: true
    hidden_webview_lazy_create: true
    janitor_interval_seconds: 30
```

Any threshold change requires a versioned policy update and validation. An agent cannot change limits for convenience.

---

## 29. Runtime conformance tests

The contract is not enforced until all applicable tests pass:

1. Agent-created tab registers before opening.
2. Existing relevant tab is reused.
3. Irrelevant agent tab closes and verifies before replacement opens.
4. User tab is released, never closed.
5. Shared tab is preserved.
6. Unclassified ownership blocks new creation.
7. Fourth task tab is denied under normal limits.
8. Second tab for one specialist is denied without an exception.
9. Missing close capability forces one-tab serialized mode.
10. Completed specialist releases tabs, contexts, helpers, and task-scoped leases.
11. Verifier replaces a released specialist slot.
12. Nested agent dispatch is denied.
13. Fourth simultaneous task runtime is denied.
14. Preview server stops after validation.
15. User-started preview server is preserved.
16. Process cleanup verifies PID start time and ownership.
17. PID reuse prevents termination.
18. Shared MCP process is preserved.
19. Dedicated task MCP lease releases on completion.
20. Task cancellation cascades cleanup.
21. Task-tab closure releases its mapped runtime graph.
22. Yellow pressure enters `WATCH`.
23. Missing telemetry enters `RESTRICTED`.
24. Application-memory warning enters `CRITICAL`.
25. Critical cleanup blocks new agents before cleaning.
26. Critical cleanup touches only agent-owned resources.
27. Main application is never force-quit automatically.
28. Recovery requires stable signals and zero unleased orphans.
29. Cleanup failure prevents clean `COMPLETE`.
30. Receipt contains actual or `UNKNOWN` values, never fabricated values.
31. Receipt contains no tokens, private URLs, or page content.
32. Host reconnect runs an orphan sweep before new work.
33. A user handoff transfers ownership and stops automatic cleanup.
34. Resource caps cannot be bypassed through another agent or MCP response.
35. Closing a UI tab without backend lease release fails verification.
36. A close call that returns success while the handle remains produces `RELEASE_BLOCKED`.
37. Dirty, authentication, CAPTCHA, upload, payment, and handoff resources remain protected.
38. A restart reconciles only exact host-owned leases and cannot kill a reused PID.
39. Host-receipt tampering fails validation.
40. A multi-hour soak run shows renderer, Node, MCP, and task-runtime counts settling instead of growing monotonically.

Acceptance criteria:

- 100 percent of agent-owned persistent resources are registered.
- Zero user-owned resources are closed.
- Zero active tool calls are terminated by routine cleanup.
- Zero unleased agent-owned orphans remain after the grace period.
- Every material task using persistent resources has one final reconciliation receipt.
- All 40 tests pass before status can become `VERIFIED`.
- During the soak test, no user tab may close, no protected state may be lost, and every terminal task must have a verified lease disposition.

---

## 30. Implementation anchors

Existing draft instruction-layer work that should be reconciled, not duplicated:

- `docs/teamstation-agent-core/resource-stewardship-harness-policy.md`
- `.agents/skills/teamstation-universal-agent-harness/references/resource-stewardship-receipt.schema.json`
- `teamstation-brain-mcp/scripts/resource_stewardship_contract_test.py`
- `teamstation-brain-mcp/server.py`
- `teamstation-agent-core.manifest.json`

Current active runtime surfaces that require separate review and approval before modification:

- Codex global configuration, outside this repository
- Legacy active Brain runtime, outside this repository
- Installed Codex browser-client runtime, outside this repository
- Codex desktop host and app-server lifecycle surfaces

Complete enforcement requires supported Codex desktop or app-server host hooks. TeamStation can implement the policy, schemas, validation, and observability now, but it cannot honestly claim complete enforcement through MCP instructions alone.

---

## 31. Rollout and approval gates

### Stage 0: `POLICY_WRITTEN`

- Review and approve this addendum.
- No runtime-enforcement claim.

### Stage 1: `SHADOW`

- Implement ownership, pressure telemetry, and receipts.
- Log proposed cleanup without closing resources.
- Confirm that user-owned classification is correct.

### Stage 2: `TAB_ENFORCED`

- Enforce admission and cleanup for verified agent-owned sidecar tabs.
- Keep task-runtime and process cleanup in shadow mode.

### Stage 3: `RUNTIME_ENFORCED`

- Enforce task-runtime leases, exact process groups, previews, Computer Use sessions, and task-scoped MCP cleanup.
- Keep automatic main-application restart forbidden.

### Stage 4: `PRESSURE_ENFORCED`

- Enforce pressure-state transitions and fail-closed dispatch.
- Run controlled critical-pressure tests.

### Stage 5: `VERIFIED`

- All conformance tests pass.
- Live receipts prove normal cleanup, orphan recovery, and pressure response.
- Status can change from `PROPOSED` to `VERIFIED` only through an approved versioned update.

Installing this contract changes global harness and runtime behavior. It requires explicit approval before editing global `AGENTS.md`, TeamStation project policy, MCP registration, or app-host lifecycle configuration.

Until `VERIFIED`, use the conservative fallback:

- Maximum two active agents, including the controller
- No nested agents
- One browser custodian
- One agent-owned sidecar tab at a time
- One preview server
- Sequential verifier
- Manual reconciliation before final delivery
- No claim that tab closure guarantees backend memory release

---

## 32. Master termination condition

```text
TASK_TERMINATION =
    task_success_criteria_met
    AND task_validation_complete
    AND resource_reconciliation_complete
    AND no_unleased_agent_owned_resources
    AND resource_gate_passed
    AND truthful_receipt_created
```

If the condition fails:

```text
Do not report clean completion.
Perform one focused cleanup repair.
Then report PARTIAL, BLOCKED, or FAILED with the exact reason.
```

---

## 33. Final invariant

```text
Open only what the current action needs.
Reuse what already exists.
Close what has lost relevance.
Stop what has finished.
Protect user-owned state.
Reduce concurrency before memory becomes critical.
Fail closed when ownership, telemetry, or cleanup is uncertain.
Release the backend runtime with the tab.
Never call a task complete while agent-owned resources are leaking.
```
