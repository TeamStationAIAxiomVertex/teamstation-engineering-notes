---
name: teamstation-web-experience-harness
description: Govern the discovery, design, implementation, repair, and verification of TeamStation enterprise website UX, UI, responsive layouts, component states, interaction motion, accessibility, visual regression, and web performance. Use when creating or changing a public website route, landing page, navigation, hero, proof section, content module, form, pricing experience, conversion path, design system, animation, transition, responsive behavior, or visual quality gate, especially when an agent is stuck, repeatedly breaking the page, or producing an unverified redesign.
---

# TeamStation Web Experience Harness

## Mission

Deliver a coherent, fast, accessible TeamStation web experience without erasing existing work, inventing brand rules, hiding broken states, or claiming visual success from code inspection alone.

## Apply governing controls

1. Read every applicable `AGENTS.md` before inspecting or editing the website.
2. Classify the task with `.agents/skills/teamstation-universal-agent-harness/SKILL.md`.
3. Load `.agents/skills/mco-meta-harness/SKILL.md` for every material experience change.
4. Load `.agents/skills/gauntlet-loop/SKILL.md` for a material skill, workflow, production-path, public-route, or cross-project change.
5. Freeze the software-engineering Gauntlet thresholds before the baseline. Keep every hard gate, the `0.85` score threshold, full grounding, full provenance, and zero protected regressions unchanged.
6. Ask before production deployment, public publishing, material brand repositioning, analytics changes, new tracking, auth or form-data changes, purchases, secrets, destructive actions, or public API breaks.
7. Keep raw candidate, customer-private, financial, legal, health, credential, and secret data out of screenshots, fixtures, prompts, browser traces, telemetry, repositories, and worker packets.
8. Preserve current user edits. Stop when an overlapping dirty change cannot be separated safely.

When the target is the `TeamStation-AI` public-site repository, read `references/teamstation-ai-project-profile.md` before planning or auditing.

## Lock the experience contract

Create a plan conforming to `references/website-experience-plan.schema.json`. Validate it before implementation.

Lock:

- objective, audience, primary action, business outcome, and non-goals;
- approved routes, components, copy sources, assets, and write paths;
- current-state evidence at each required viewport;
- content hierarchy and page-level narrative;
- responsive behavior, interaction states, and motion purpose;
- performance and accessibility budgets;
- exact build, lint, type, test, visual, and performance checks;
- approvals, stop conditions, risk, and rollback boundary;
- pinned Gauntlet evaluator, adapter, calibration set, gates, and score threshold.

Choose exactly one design source:

- use `approved_concept` for a new page or material redesign; generate a fresh section and state concept when image generation is available, inspect it, obtain human acceptance, lock exact visible copy, and inventory tokens, components, and motion before implementation;
- use `existing_baseline` for implementation fidelity to an accepted current design;
- use `small_fix_waiver` only for a bounded correction and record why a new concept would add no decision value.

Treat missing brand assets, unsupported claims, unavailable source copy, unknown production behavior, or ambiguous approval as blockers. Do not fill them with guesses.

## Inspect before designing

1. Inspect package manifests, lockfiles, scripts, framework, router, styles, tokens, components, assets, fonts, image handling, motion libraries, tests, and deployment files.
2. Run the read-only audit:

   ```bash
   python3 .agents/skills/teamstation-web-experience-harness/scripts/validate_web_experience_harness.py audit --target /path/to/project
   ```

3. Read `references/experience-workflow-and-element-inventory.md` and map every in-scope route and visible module.
4. Capture baseline screenshots or browser evidence for required desktop and mobile viewports when a runnable preview exists.
5. Record broken, missing, duplicated, inaccessible, slow, or inconsistent states without redesigning them yet.
6. Identify one canonical route and one smallest representative vertical slice.

Do not replace the framework, package manager, animation system, design tokens, or component architecture unless the task requires it and the user approves the resulting risk.

## Design the complete system

1. Define the page narrative as one ordered sequence: orientation, problem, solution, mechanism, evidence, decision support, action, and trust closure.
2. Give every section one job, one dominant message, one primary visual hierarchy, and at most one primary action.
3. Reuse existing tokens and components before introducing variants.
4. Specify loading, empty, error, success, disabled, focus, hover, active, visited, expanded, and reduced-motion states where applicable.
5. Specify desktop, tablet, narrow mobile, and wide mobile behavior. Reflow content; do not merely shrink it.
6. Preserve semantic heading order, reading order, landmark structure, keyboard operation, visible focus, labels, target size, contrast, zoom, and screen-reader meaning.
7. Use real approved copy and assets. Mark unsupported claims as blocked.
8. Encode animation with `references/motion-and-state-contract.md`. Reject decorative motion without a user, hierarchy, orientation, feedback, or continuity purpose.
9. Bind every acceptance criterion to a deterministic command, browser observation, screenshot, metric, or authoritative source.
10. Keep the design-source gate unresolved until its source, copy lock, inventory, and required human acceptance are recorded.

## Implement in bounded slices

1. Make the smallest correct change that can prove the design direction.
2. Implement the canonical vertical slice first: structure, responsive layout, states, motion, reduced motion, accessibility, and validation.
3. Run the narrowest checks after the slice. Repair its exact failure before expanding scope.
4. Extend only passing patterns to the remaining inventory.
5. Keep layout, content, motion, and effects separable enough to diagnose failures.
6. Prefer CSS for deterministic responsive behavior and simple state transitions.
7. Prefer `transform` and `opacity` for continuous motion. Avoid animating layout, paint-heavy filters, or unbounded canvas work.
8. Load motion only where used. Respect server rendering and hydration boundaries.
9. Keep the page usable when JavaScript, animation, images, video, or third-party embeds fail.
10. Avoid new runtime dependencies unless the existing stack cannot meet the contract. Request approval before a production dependency or lockfile change.

## Verify visible behavior

Read `references/visual-qa-performance-accessibility-matrix.md`. Verify the full matrix for every changed route.

Run checks in this order:

1. Targeted component or regression tests.
2. Typecheck.
3. Lint.
4. Production build.
5. Route smoke tests.
6. Automated accessibility checks.
7. Visual checks at every frozen viewport and state.
8. Keyboard and focus-flow checks.
9. Reduced-motion checks.
10. Performance checks against the plan budgets.
11. Broader relevant regression suite.

Inspect the latest rendered desktop and mobile screenshots directly with an image-viewing capability when available. Compare at least five explicit points against the accepted concept or baseline. Record an exact above-fold copy diff. Capture separate normal-motion and reduced-motion proof. Do not accept a page based only on a clean build, static audit, or animation-disabled screenshot. Check initial load, navigation, resize, scroll, interaction, focus, return navigation, slow assets, failed assets, long copy, short copy, and direct deep links.

## Run the focused repair loop

1. Capture the exact failed route, viewport, state, interaction, metric, or command.
2. Separate content, layout, styling, state, motion, browser, asset, and performance causes.
3. Change one causal mechanism.
4. Rerun the failed check and affected regressions.
5. Use no more than two focused repairs for one immutable baseline and hypothesis.
6. Stop as `BLOCKED` when the repair budget is exhausted or required evidence, authority, source, runtime, or independent verification is unavailable.
7. Never remove a check, weaken a budget, regenerate a baseline blindly, hide overflow, disable reduced motion, or delete content to manufacture a pass.

## Produce a truthful receipt

Create a receipt conforming to `references/website-experience-result.schema.json`. Validate the plan and receipt together:

```bash
python3 .agents/skills/teamstation-web-experience-harness/scripts/validate_web_experience_harness.py pair \
  --plan /path/to/website-experience-plan.json \
  --result /path/to/website-experience-result.json
```

Return exactly one status:

- `COMPLETE`: pass every required check and hard gate; reach at least `0.85`; ground all material objects; preserve complete provenance; produce zero protected regressions.
- `PARTIAL`: deliver bounded useful output while naming every unavailable or unverified part.
- `BLOCKED`: stop on missing approval, authority, source, access, system capability, or exhausted repair budget.
- `FAILED`: stop on integrity, contract, execution, or validation failure.

Record changed files, rendered routes, viewports, states, commands, artifacts, metrics, accessibility findings, motion checks, failures, repairs, remaining risk, approvals consumed, and learning disposition. Keep one-run learning `not_promoted` unless governed multi-run evidence already supports another state.

## Validate this harness

Run:

```bash
python3 .agents/skills/teamstation-web-experience-harness/scripts/validate_web_experience_harness.py bundle
python3 .agents/skills/teamstation-web-experience-harness/scripts/validate_web_experience_harness.py self-test
python3 /path/to/skill-creator/scripts/quick_validate.py .agents/skills/teamstation-web-experience-harness
```

Use `references/examples/website-experience-plan.example.json` and `references/examples/website-experience-result.example.json` as contract examples. Replace their routes, sources, commands, metrics, and evidence with the actual project values.
