---
title: TeamStation Website Experience Policy
policy_id: teamstation.agent_core.website_experience
version: 1.0.0
status: active
sensitivity: internal
owner: TeamStation Agent Core
resource_uri: teamstation://agent-core/website-experience
effective_date: 2026-08-19
source_system: github
source_id: TeamStationAIAxiomVertex/teamstation-agent-core-mcp
---

# TeamStation Website Experience Policy

## Purpose

This is the canonical TeamStation contract for planning, implementing, repairing, and verifying public website UX, UI, responsive layouts, component states, accessibility, performance, and purposeful animation.

It turns a broad visual request into a bounded experience plan, one representative vertical slice, deterministic validation, and a truthful result. It does not authorize production deployment, public publishing, analytics or tracking changes, brand repositioning, dependency additions, protected-data access, purchases, auth changes, or destructive work.

## Authority and precedence

Apply instructions in this order:

1. System and developer instructions.
2. Non-overridable safety, privacy, legal, security, protected-data, approval, and production controls.
3. The current user request and explicit approvals within those controls.
4. Active repository `AGENTS.md` files.
5. TeamStation Universal Agent Harness, MCO Meta Harness, Gauntlet Loop, and Agentic Squad policy when activated.
6. This policy and its typed contracts.
7. Project brand, page architecture, design-system, accessibility, motion, performance, and testing rules.
8. Task-specific defaults.

Current project facts and approved brand sources outrank generic design preferences. A plan, screenshot, model suggestion, or passing build never grants production or publishing authority.

## Contract identity

- Canonical resource: `teamstation://agent-core/website-experience`
- Policy ID: `teamstation.agent_core.website_experience`
- Policy version: `1.0.0`
- Skill: `.agents/skills/teamstation-web-experience-harness/SKILL.md`
- Plan schema: `.agents/skills/teamstation-web-experience-harness/references/website-experience-plan.schema.json`
- Plan schema resource: `teamstation://agent-core/website-experience/schemas/plan`
- Plan validator: `validate_website_experience_plan`
- Result schema: `.agents/skills/teamstation-web-experience-harness/references/website-experience-result.schema.json`
- Result schema resource: `teamstation://agent-core/website-experience/schemas/result`
- Result validator: `validate_website_experience_result`
- Read-only context tool: `get_website_experience_context`
- Execution prompt: `teamstation_website_experience_execution`

## Knowledge objects

- harness: TeamStation Website Experience Harness
- validation: Website Experience Plan Contract
- validation: Website Experience Result Contract
- instruction: TeamStation Website Experience Policy
- topic: UX Architecture
- topic: Responsive Layout
- topic: Component State Coverage
- topic: Purposeful Motion
- topic: Visual Regression
- topic: Web Accessibility
- topic: Web Performance
- topic: Focused UI Repair

## Governance rules

- Inspect the current implementation, instructions, brand sources, component system, motion stack, and validation scripts before proposing a redesign.
- Preserve user edits and existing architecture. Stop when overlapping dirty work cannot be separated safely.
- Lock routes, components, assets, copy sources, write paths, budgets, approvals, evidence, rollback, and stop conditions before implementation.
- Inventory every in-scope visible element and every applicable interaction state.
- Specify responsive behavior at `1440`, `1280`, `1024`, `768`, and `390` CSS pixels unless a stricter project matrix applies.
- Build one smallest representative vertical slice before multiplying a pattern across routes or components.
- Use motion only for feedback, hierarchy, orientation, continuity, spatial relationship, progress, or state change.
- Require an equivalent reduced-motion experience. Motion may never be required to understand or operate the page.
- Keep secrets and raw protected records out of screenshots, fixtures, browser traces, telemetry, prompts, repositories, and result packets.
- Run focused checks before broad builds. Do not loop on a full pipeline while the causal failure remains unknown.
- Use no more than two focused repairs for one immutable baseline and hypothesis.
- Never weaken a check, delete evidence, hide overflow, blindly update screenshots, or remove content to manufacture a pass.
- Do not claim visual completion from source inspection or a successful build. Inspect rendered behavior at the frozen routes, viewports, states, and motion settings.

## Website element contract

Every in-scope element must have one stable inventory ID and declare:

- route and source owner;
- element type, semantic purpose, user value, and business role;
- content and asset source;
- DOM or component locator;
- layout container and ordering dependencies;
- default, hover, focus-visible, active or pressed, selected, visited, disabled, loading, empty, error, success, expanded, offline, and no-JavaScript states when applicable;
- desktop, tablet, wide-mobile, and narrow-mobile behavior;
- keyboard behavior, accessible name, focus order, landmark or heading role, target size, and contrast expectations;
- motion trigger, property, duration, easing, cancellation, cleanup, reduced-motion equivalent, and semantic purpose;
- required checks and evidence artifacts.

An inapplicable state must be explicitly marked inapplicable with a reason. Silence is not coverage.

## Design-source gate

Every plan must select one design source:

- `approved_concept`: required for a new page, new visual system, or material redesign. Create fresh section and key-state concepts with the available visual-design or image-generation surface, obtain human acceptance, then lock the accepted concept, exact above-fold copy, tokens, components, assets, and motion inventory before implementation.
- `existing_baseline`: use when the task is implementation fidelity or repair against an already approved current design. Capture and identify that baseline before editing.
- `small_fix_waiver`: use only for a narrow defect where a new concept adds no decision value. Record the exact defect, affected element, expected behavior, governing basis, and why the waiver is safe.

A generated concept is design evidence, not authority to change public claims, brand strategy, production content, or deployment state. For `COMPLETE` visual fidelity, inspect the latest rendered desktop and mobile evidence with an available image-viewing surface, record at least five explicit comparison points, compare above-fold copy to the lock, and prove both normal and reduced-motion behavior. Build and test output alone cannot satisfy this gate.

## Page architecture

Treat each route as a coherent decision path rather than a pile of sections. Use an approved project architecture when present. Otherwise, map the route through:

1. orientation;
2. problem or user need;
3. proposed solution;
4. mechanism or operating model;
5. evidence and proof;
6. decision support or comparison;
7. primary action;
8. trust, provenance, and navigation closure.

Each section has one job, one dominant message, one primary visual hierarchy, and at most one primary action. Reuse existing tokens and components before adding variants. Use approved claims, copy, and assets; unsupported public claims are blockers.

## Motion contract

Every animation must have one named owner and a user-facing reason. Record:

- trigger and end condition;
- affected properties and elements;
- duration and easing token;
- interruption, cancellation, route-change, and unmount behavior;
- offscreen and background-tab behavior when relevant;
- reduced-motion behavior;
- layout, paint, main-thread, and loading impact;
- deterministic test or browser observation.

Prefer CSS for simple transitions and `transform` or `opacity` for continuous motion. Avoid layout animation on loading-critical elements, uncontrolled springs, moving text, infinite decoration, scroll-jacking, pointer-following effects that impair use, and paint-heavy filters. The logo is never an animation surface. Pause or remove nonessential motion when offscreen. Clean up timers, observers, listeners, and animation frames.

Recommended TeamStation defaults are `160ms` for micro-interactions and `280ms` for section transitions, using the existing project easing tokens. Project tokens remain authoritative.

## Responsive, accessibility, and resilience contract

- Reflow and reprioritize; do not merely shrink desktop composition.
- Preserve semantic DOM and reading order when visual order changes.
- Prevent clipping, horizontal runoff, unintended overlap, hidden focus, and obstructed controls.
- Preserve landmarks, heading order, labels, descriptions, keyboard operation, visible focus, contrast, target size, zoom, and screen-reader meaning.
- Verify menus, dialogs, drawers, tabs, accordions, forms, calculators, tables, carousels, tooltips, alerts, and live regions in their applicable states.
- Keep the route understandable and actionable when JavaScript, motion, images, video, fonts, analytics, or third-party embeds fail or load slowly.
- Do not place important text over unstable imagery or motion.
- Do not expose protected or customer-private data through accessibility labels, error messages, URLs, page source, screenshots, or telemetry.

## Performance contract

The plan must freeze project-specific budgets before implementation. At minimum, protect:

- loading-critical content and largest-contentful-paint candidates;
- cumulative layout shift;
- interaction responsiveness;
- initial JavaScript and route chunk size;
- image dimensions, formats, responsive sources, and loading priority;
- font loading and fallback behavior;
- animation main-thread, layout, and paint cost;
- third-party scheduling and failure isolation.

Prefer static-first rendering, platform capabilities, existing libraries, and lazy loading below the primary route experience. A visual effect that breaks a frozen performance or accessibility budget fails the contract.

## Execution loop

1. Lock intent, audience, business outcome, primary action, non-goals, authority, risk, approvals, and protected-data boundary.
2. Read instructions, package files, design sources, component patterns, motion code, routes, assets, and nearby tests.
3. Run the harness read-only audit and capture the exact current failure signature.
4. Select and satisfy `approved_concept`, `existing_baseline`, or `small_fix_waiver` as the design-source gate.
5. Create and validate the Website Experience Plan Contract.
6. Capture baseline browser evidence when a runnable preview exists. If browser evidence is unavailable, mark visual completion blocked.
7. Inventory all in-scope elements, states, responsive behavior, motion, evidence, and ownership.
8. Implement one representative vertical slice with the smallest correct change.
9. Run targeted tests, types, lint, build, route smoke, accessibility, visual, keyboard, reduced-motion, performance, and broader regressions in that order when applicable.
10. On failure, isolate one causal mechanism and apply at most two focused repairs.
11. Validate the Website Experience Result Contract and its cited evidence.
12. Run the frozen Gauntlet evaluation and any required independent verification.
13. End as `COMPLETE`, `PARTIAL`, `BLOCKED`, or `FAILED` with explicit evidence, remaining risk, and learning disposition.

## Recovery and stop rules

Stop and report the exact blocker when:

- the current design or code overlaps dirty user work that cannot be safely preserved;
- an authoritative brand, asset, claim, copy source, route behavior, or approval is missing;
- the preview, browser, required viewport, accessibility tool, or performance tool is unavailable;
- production behavior cannot be reproduced safely;
- a required dependency, lockfile, analytics, auth, form-data, publishing, or deployment change lacks approval;
- the same failure survives two focused repairs;
- a new repair would require weakening a frozen budget, deleting content, hiding a defect, or regenerating visual baselines without review;
- evidence contradicts the proposed completion claim.

Do not start an open-ended redesign or retry loop. Preserve the last verified state and return the smallest actionable next step.

## Universal execution phrase

Replace the placeholders before use. This phrase controls website work; it does not grant separately gated authority.

<!-- TEAMSTATION_WEBSITE_EXPERIENCE_EXECUTION_PHRASE_START -->
```text
TEAMSTATION GOVERNED WEBSITE EXPERIENCE EXECUTION

Objective: {{OBJECTIVE}}
Approved routes/components: {{SCOPE}}
Primary audience and action: {{AUDIENCE_AND_ACTION}}

Use $teamstation-web-experience-harness. Read every active AGENTS.md and the approved brand, page architecture, design-system, accessibility, motion, performance, and testing sources. Preserve current user work and existing architecture.

Before editing, validate a Website Experience Plan. Choose one governed design source: an accepted fresh concept for a new page or redesign, an identified approved existing baseline for fidelity work, or an explicit small-fix waiver with a reason. Inventory every in-scope element, source owner, state, breakpoint behavior, accessibility behavior, motion purpose, performance budget, evidence requirement, write path, approval, rollback boundary, and stop condition. Use 1440, 1280, 1024, 768, and 390 CSS-pixel viewports unless the project requires more.

Capture the current failure signature and baseline evidence. Build the smallest representative vertical slice first. Run focused checks before broad builds. Extend only patterns that pass structure, responsive layout, interaction states, reduced motion, accessibility, browser inspection, visual regression, and performance gates.

Motion must explain feedback, hierarchy, orientation, continuity, spatial relationship, progress, or state change. Give every animation one owner, trigger, end state, cleanup rule, performance budget, deterministic check, and reduced-motion equivalent. Reject decorative or endless motion that adds no user value.

Do not claim visual success from code inspection or a clean build. Inspect the latest rendered desktop and mobile evidence at the frozen viewports and states, record at least five comparison points, compare above-fold copy to the lock, and prove normal and reduced-motion behavior. Never weaken checks, hide overflow, delete evidence, blindly update screenshots, or remove content to manufacture a pass.

Use at most two focused repairs for one immutable baseline and hypothesis. Stop on missing approval, protected data, dirty-work overlap, missing source, unavailable browser evidence, exhausted repair budget, or a frozen gate failure. Validate the result contract, run Gauntlet when material, and return one evidence-backed COMPLETE, PARTIAL, BLOCKED, or FAILED receipt.
```
<!-- TEAMSTATION_WEBSITE_EXPERIENCE_EXECUTION_PHRASE_END -->

## Installation and portability

Install the entire `.agents/skills/teamstation-web-experience-harness` tree, this policy, and the pinned Agent Core manifest as one managed set. The skill-local schemas, references, examples, and validator are required runtime artifacts. A portable install is incomplete unless its hashes match, its validator passes in installed mode, and the host project's own checks still pass.

Installation cannot alter global agent configuration, credentials, Git state, network settings, permissions, production configuration, analytics, or deployment state. Preserve unmanaged project instructions and existing design-system files.

## Ontology assignment

Use the existing TeamStation cognitive ontology.

1. This file is an internal `source_document` with direct GitHub provenance.
2. This policy is an asserted `instruction` that governs Agent Core and applicable website repositories.
3. TeamStation Website Experience Harness is a `harness`.
4. Website Experience Plan Contract and Website Experience Result Contract are `validation` objects.
5. UX architecture, responsive layout, component states, purposeful motion, visual regression, accessibility, performance, and focused repair are `topic` objects.
6. One run produces evidence only. It cannot silently become asserted policy, permanent memory, a visual baseline, or a design-system rule.

The grounding chain is canonical Markdown policy, governed GitHub source, OKF evidence, validated ontology projection, MCP resource, validated plan, rendered evidence, validated result, Gauntlet receipt, and governed learning disposition.

## Change control

Material changes require source review, brand and architecture review, accessibility and performance review, privacy and security review, plan/result contract tests, a read-only forward test on a representative website, portable installation validation, ontology grounding, regression tests, a passing Gauntlet evaluation, and a governed learning disposition.

Rotate policy and skill-tree checksums atomically with the manifest. Do not weaken viewports, states, budgets, provenance, approval gates, protected-data controls, or repair limits to accommodate a failing implementation.
