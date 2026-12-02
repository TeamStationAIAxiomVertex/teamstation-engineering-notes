# Experience Workflow and Element Inventory

## Contents

- [Freeze the working set](#freeze-the-working-set)
- [Run the workflow](#run-the-workflow)
- [Inventory routes](#inventory-routes)
- [Inventory global elements](#inventory-global-elements)
- [Inventory responsive behavior](#inventory-responsive-behavior)
- [Inventory interaction states](#inventory-interaction-states)
- [Enforce completion evidence](#enforce-completion-evidence)

## Freeze the working set

Record these fields before changing code:

| Field | Required evidence |
| --- | --- |
| Objective | One observable user or business outcome |
| Audience | Primary audience, context, knowledge, and device constraints |
| Primary action | One measurable action per route |
| Routes | Exact in-scope paths and locale variants |
| Sources | Approved copy, claims, assets, URLs, paths, versions, and sensitivity |
| Current state | Screenshots or browser observations at frozen viewports |
| Write scope | Exact allowed paths or path prefixes |
| Non-goals | Explicit exclusions |
| Risk | Low, medium, high, or critical with rationale |
| Approvals | Stable references for production, publishing, tracking, data, or brand gates |
| Validation | Exact scripts, viewports, states, budgets, and acceptance checks |

Reject a vague request such as “make it better.” Translate it into route, audience, hierarchy, action, state, metric, and evidence contracts.

## Run the workflow

### 1. Discover

1. Inspect the package manifest, lockfile, scripts, framework, routing, rendering mode, styles, tokens, components, assets, fonts, motion libraries, tests, and deployment boundaries.
2. Identify the canonical route and the smallest representative vertical slice.
3. Inventory every in-scope visible element and interaction.
4. Capture baseline evidence before modifying the page.
5. Record unknowns and conflicting sources as blockers or named assumptions.

### 2. Frame

1. Define one primary job for each route.
2. Define one primary action and any bounded secondary action.
3. Order the narrative: orientation, problem, solution, mechanism, evidence, decision support, action, and trust closure.
4. Separate content defects, information-architecture defects, visual defects, state defects, motion defects, accessibility defects, and performance defects.
5. Preserve correct existing behavior and user changes.

### 3. Contract

1. Create the website-experience plan.
2. Map every route to elements, breakpoints, states, motion, sources, and acceptance checks.
3. Freeze performance budgets and accessibility target.
4. Freeze write paths and side-effect approvals.
5. Validate the plan before implementation.

### 4. Prototype one vertical slice

1. Implement one meaningful section across structure, content, styling, responsive behavior, states, motion, reduced motion, accessibility, and performance.
2. Render it at every required viewport.
3. Test keyboard, focus, pointer, scroll, resize, and reduced-motion behavior.
4. Repair the exact causal defect.
5. Expand only after the slice passes.

### 5. Extend the system

1. Reuse passing tokens, primitives, components, state patterns, and motion recipes.
2. Keep section responsibilities distinct.
3. Preserve reading order and navigation continuity.
4. Avoid one-off exceptions unless documented in the plan.
5. Recheck dependent routes after each shared-component change.

### 6. Verify and receipt

1. Execute the visual, accessibility, performance, motion, responsive, and regression matrix.
2. Inspect rendered output rather than inferring appearance from source.
3. Compare results with the frozen baseline and budgets.
4. Record evidence and failures in the result receipt.
5. Return `COMPLETE`, `PARTIAL`, `BLOCKED`, or `FAILED` truthfully.

## Inventory routes

Record for each route:

- route ID and exact path;
- purpose and audience;
- primary and secondary actions;
- entry sources and expected next routes;
- server, client, static, or hybrid rendering boundary;
- authentication or personalization boundary;
- canonical URL, metadata, structured data, and social preview expectations;
- locale, region, consent, and legal variants;
- desktop and mobile baseline artifacts;
- content source IDs and claim provenance;
- owner and approval state.

Include, when present:

- home;
- product and platform;
- solutions and industry;
- science, research, methodology, and evidence;
- pricing, cost comparison, and engagement model;
- customer proof, case studies, and testimonials;
- talent, jobs, and application paths;
- company, leadership, contact, and trust;
- articles, resources, and individual content pages;
- legal, privacy, security, accessibility, and status routes;
- error, not-found, maintenance, and offline states.

## Inventory global elements

### Document shell

- HTML language and direction;
- metadata and canonical tags;
- viewport behavior;
- skip link;
- site banner or consent surface;
- header, navigation, main landmark, complementary landmarks, and footer;
- route transition and scroll restoration;
- global error and loading boundaries;
- analytics and consent boundary;
- structured data and social preview.

### Header and navigation

- logo and home link;
- desktop navigation groups;
- mobile navigation trigger and panel;
- active, hover, focus, expanded, and current-page states;
- submenu keyboard model;
- primary CTA;
- locale, theme, account, or contact controls;
- sticky, scrolled, transparent, and compact states;
- escape, outside-click, focus return, and body-scroll behavior.

### Hero

- eyebrow or context label;
- one H1;
- supporting value statement;
- primary and secondary actions;
- product visual, illustration, video, or evidence artifact;
- trust marker or proof line;
- initial-load, asset-failure, narrow-width, long-copy, and reduced-motion states.

### Narrative sections

- problem or tension;
- solution and differentiated mechanism;
- feature or capability grid;
- workflow or process;
- architecture or system diagram;
- science, model, method, or evaluation explanation;
- outcome or benefit proof;
- audience or use-case pathways;
- integration, security, operational, or delivery detail;
- comparison or decision-support table;
- objection handling and FAQ;
- closing CTA and trust closure.

### Evidence elements

- metric with definition, period, scope, and source;
- customer or stakeholder quote with approval;
- logo with permission and accessible name;
- case-study result with source locator;
- research citation and date;
- methodology caveat;
- comparison basis and assumptions;
- freshness or last-reviewed label.

### Conversion elements

- link, button, and button-link semantics;
- form label, hint, validation, error summary, success, and failure states;
- calendar, demo, contact, application, or download flow;
- privacy and consent disclosure;
- loading, disabled, retry, duplicate-submit, offline, and timeout behavior;
- external-link indication where useful;
- analytics event only when approved.

### Content and media

- headings and anchors;
- paragraphs, lists, block quotes, code, tables, and callouts;
- responsive images with intrinsic dimensions, formats, sizes, and alt decisions;
- video captions, transcript, poster, controls, autoplay policy, and fallback;
- diagrams with text alternative;
- icons with decorative or semantic treatment;
- embeds with loading, privacy, failure, and consent behavior.

### Footer

- brand closure;
- route groups;
- contact and social links;
- legal, privacy, security, and accessibility links;
- copyright and organization identity;
- locale or regional disclosure;
- keyboard order and mobile reflow.

### Overlays and feedback

- modal, dialog, drawer, popover, tooltip, toast, alert, and banner;
- trigger, labelled purpose, initial focus, focus trap where appropriate, close control, escape, outside-click policy, focus return, stacking, scroll locking, and reduced motion;
- loading, skeleton, progress, empty, error, success, warning, and offline feedback.

## Inventory responsive behavior

Freeze at least these experience classes even when exact widths differ by project:

| Class | Representative width | Required checks |
| --- | ---: | --- |
| Narrow mobile | 320 px | No horizontal overflow; actions and copy remain usable |
| Mobile | 390 px | Navigation, forms, media, tables, and section rhythm reflow |
| Wide mobile | 430 px | No accidental tablet layout or oversized whitespace |
| Tablet | 768 px | Grid transitions, navigation mode, and reading measure remain coherent |
| Small desktop | 1024 px | No clipped navigation or incomplete intermediate layout |
| Desktop | 1440 px | Intended hierarchy, density, and media composition appear |
| Wide desktop | 1920 px | Content does not stretch beyond readable or designed bounds |

Also verify 200% zoom, content expansion, landscape mobile, safe areas, browser chrome, and coarse pointer input when applicable.

## Inventory interaction states

Specify only applicable states, but never omit a state by accident:

- default;
- hover;
- focus-visible;
- active or pressed;
- current or selected;
- expanded or collapsed;
- visited;
- disabled;
- loading or pending;
- empty;
- success;
- warning;
- validation error;
- system error;
- offline or retry;
- reduced motion;
- high contrast or forced colors;
- slow, failed, or missing media;
- authenticated, unauthenticated, personalized, or consent-blocked.

## Enforce completion evidence

Require:

- all in-scope routes listed;
- all visible sections listed;
- all actionable elements mapped to states;
- all material claims mapped to approved sources;
- all motion mapped to a state transition and reduced-motion outcome;
- all responsive classes mapped to expected behavior;
- all changed routes rendered and observed;
- all frozen checks recorded with evidence;
- all unresolved issues named in remaining risk.
