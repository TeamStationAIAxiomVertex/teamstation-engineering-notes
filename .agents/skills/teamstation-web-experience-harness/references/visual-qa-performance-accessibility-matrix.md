# Visual QA, Performance, and Accessibility Matrix

## Contents

- [Freeze the matrix](#freeze-the-matrix)
- [Validate route and viewport coverage](#validate-route-and-viewport-coverage)
- [Validate visual integrity](#validate-visual-integrity)
- [Validate interaction and motion](#validate-interaction-and-motion)
- [Validate accessibility](#validate-accessibility)
- [Enforce performance budgets](#enforce-performance-budgets)
- [Diagnose performance by layer](#diagnose-performance-by-layer)
- [Run failure-state QA](#run-failure-state-qa)
- [Record evidence](#record-evidence)

## Freeze the matrix

Bind each planned check to one route, viewport, state, evidence method, and pass condition. Run the narrowest affected cases after each slice and the complete frozen matrix before completion.

## Validate route and viewport coverage

| Surface | Minimum evidence | Pass condition |
| --- | --- | --- |
| Every changed route | Production-like render and direct deep link | Route loads without console, runtime, or hydration failure |
| 320 px | Full-page and key-state observations | No horizontal overflow, clipping, overlap, or unreachable action |
| 390 px | Full-page and interaction observations | Mobile navigation, forms, media, and reading order work |
| 430 px | Full-page observation | Layout remains intentional between mobile and tablet |
| 768 px | Full-page and interaction observations | Grid, navigation, and content reflow without orphan states |
| 1024 px | Full-page observation | Intermediate layout remains complete and readable |
| 1440 px | Reference screenshot and interactions | Intended hierarchy, density, and composition appear |
| 1920 px | Full-page observation | Content width, media, and whitespace remain bounded |
| 200% zoom | Keyboard and overflow observation | Content and actions remain available without two-axis scrolling |

Add locale, browser, orientation, authenticated, personalized, consent, or embedded variants when the route supports them.

## Validate visual integrity

| Check | Method | Pass condition |
| --- | --- | --- |
| Hierarchy | Compare rendered route with plan | One clear H1, section order, primary action, and evidence path |
| Grid | Overlay or measured observation | Alignment, gutters, width, and rhythm remain consistent |
| Typography | Computed-style and screenshot review | Approved fonts, readable measure, stable wrapping, no synthetic mismatch |
| Color | Token and contrast review | Approved tokens; state and meaning do not depend on color alone |
| Media | Network, layout, and screenshot review | Correct crop, intrinsic size, alt decision, failure fallback, no shift |
| Actions | State sweep | Default, hover, focus, active, disabled, pending, success, and error remain distinct |
| Content stress | Long and short content cases | No clipping, overlap, broken grid, or inaccessible truncation |
| Layering | Overlay and sticky-state review | No unexpected occlusion; stacking remains bounded |
| Scroll | Full route, anchors, back/forward | No trap, jump, lost location, or hidden target |
| Theme or contrast mode | Applicable mode sweep | No invisible text, controls, icons, or focus indication |

Do not update visual baselines until the observed change matches the approved plan. Treat unexplained pixel changes as failures.

## Validate interaction and motion

| Check | Pass condition |
| --- | --- |
| State model | Every trigger reaches one valid state; no impossible combinations appear |
| Keyboard parity | Every pointer action has a keyboard path where applicable |
| Focus | Focus is visible, ordered, placed intentionally, trapped only when required, and returned |
| Interruption | Rapid repeat, reverse, resize, navigation, and unmount end in valid states |
| Reduced motion | Meaning remains; spatial and looping motion is removed or replaced |
| No JavaScript fallback | Core content, navigation, and actions remain understandable where architecture permits |
| Slow asset | Reserved space and fallback prevent broken hierarchy or layout shift |
| Background tab | Timelines pause or recover without a burst or stale state |
| Coarse pointer | Hover-only information disappears or gains a touch path |
| Motion performance | No repeated layout thrash, long task, runaway loop, or hidden animation |

## Validate accessibility

Target WCAG 2.2 AA unless a stricter project policy applies.

| Area | Deterministic or manual evidence | Pass condition |
| --- | --- | --- |
| Semantics | DOM inspection and automated scan | Correct landmarks, headings, lists, tables, buttons, links, and form structure |
| Names | Accessibility tree and label checks | Every control and meaningful image has an accurate accessible name |
| Keyboard | Full route traversal | No trap, missing action, illogical order, or invisible focus |
| Focus management | Modal, route, error, and dynamic-state tests | Focus moves only when needed and returns predictably |
| Contrast | Automated and token checks | Text, controls, graphics, states, and focus meet applicable ratios |
| Reflow | 320 px and 200% zoom | No loss of content or function; limited data tables may scroll locally |
| Target size | Computed dimensions and interaction | Targets meet project policy and remain separated |
| Forms | Submit empty, invalid, valid, slow, and failed | Labels, instructions, errors, summary, status, retry, and consent work |
| Status | Accessibility tree and screen-reader observation | Updates are announced once with appropriate urgency |
| Motion | Preference emulation and state inspection | Reduced-motion contract is honored in CSS and application logic |
| Media | Captions, transcript, alt, controls, and autoplay review | Equivalent content and user control remain available |
| Forced colors | Browser emulation when supported | Meaning, borders, controls, and focus remain visible |
| Language | Document and inline language inspection | Language metadata matches rendered content |

Treat automated accessibility scans as one signal. Keep keyboard, focus, reading order, screen-reader meaning, zoom, and reduced-motion checks mandatory.

## Enforce performance budgets

Use field data when current and representative. Use repeatable lab data for change validation. Record environment, route, build, device profile, network profile, sample count, and statistic.

Default upper budgets when the project has no stricter approved budget:

| Metric | Budget |
| --- | ---: |
| Largest Contentful Paint | 2500 ms |
| Interaction to Next Paint | 200 ms |
| Cumulative Layout Shift | 0.10 |
| Total Blocking Time, lab diagnostic | 200 ms |
| Critical-route transferred JavaScript | 250 kB compressed |
| Critical-route transferred CSS | 100 kB compressed |
| Initial critical image | 250 kB compressed |
| Long tasks during ordinary interaction | 0 over 200 ms |

Adjust budgets only before the baseline, with evidence and approval. Do not substitute Lighthouse score for individual budgets.

## Diagnose performance by layer

| Failure | Inspect first | Repair direction |
| --- | --- | --- |
| Slow LCP | Server latency, render blocking, hero asset, font, client gate | Prioritize response, critical CSS, image, font, and early content |
| High INP or TBT | Hydration, handlers, long tasks, third parties, animation loops | Reduce work, split execution, remove blocking dependencies |
| High CLS | Unsized media, font swap, injected content, sticky UI | Reserve space and stabilize fonts and dynamic regions |
| Large JavaScript | Route imports, motion library, widgets, duplicate packages | Remove, defer, split, or replace within current architecture |
| Large CSS | Global imports, duplicated utilities, unused effects | Scope and remove duplication without global reformatting |
| Scroll jank | Layout reads/writes, filters, shadows, canvas, fixed layers | Batch work and simplify paint/compositing |
| Mobile regression | Desktop-only media, hydration, density, effects | Reflow, prioritize content, gate optional effects |

## Run failure-state QA

Verify:

- slow and failed image;
- missing video or embed;
- webfont delay or failure;
- API timeout and error;
- empty result;
- invalid and duplicate form submission;
- offline or interrupted navigation;
- very long heading, paragraph, label, URL, and translated string;
- very short content;
- browser back and forward;
- reload on a deep route;
- no consent for optional services;
- blocked third-party script;
- JavaScript exception boundary;
- hydration mismatch or client-only state delay.

## Record evidence

For every check, record:

- stable check ID;
- route and component;
- viewport and interaction state;
- command or observation method;
- production or development mode;
- status: `passed`, `failed`, `blocked`, or `not_applicable`;
- artifact path or source locator;
- measured and budget values where applicable;
- failure mechanism;
- repair and regression evidence;
- reviewer identity or independent-verification state when required.

Reject completion when a required row lacks evidence, a metric exceeds budget, reduced motion is unverified, a material route has no rendered observation, or a protected regression exists.
