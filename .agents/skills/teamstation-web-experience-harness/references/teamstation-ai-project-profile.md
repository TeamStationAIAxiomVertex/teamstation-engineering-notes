# TeamStation-AI Website Experience Control Profile

## Contents

- [Apply this profile](#apply-this-profile)
- [Read authoritative sources](#read-authoritative-sources)
- [Preserve architecture](#preserve-architecture)
- [Enforce route identity](#enforce-route-identity)
- [Preserve design tokens](#preserve-design-tokens)
- [Preserve motion and performance boundaries](#preserve-motion-and-performance-boundaries)
- [Audit every required viewport](#audit-every-required-viewport)
- [Run focused and final commands](#run-focused-and-final-commands)
- [Require stateful browser evidence](#require-stateful-browser-evidence)
- [Detect current hazard classes](#detect-current-hazard-classes)
- [Close known audit blind spots](#close-known-audit-blind-spots)

## Apply this profile

Apply this profile only when the target repository is `TeamStationAIAxiomVertex/TeamStation-AI` or its verified local checkout. Treat it as a reusable control profile, not evidence that one specific working tree passes.

Use the repository’s current files as authority. Re-inspect them before every plan because route inventory, generated output, components, scripts, and audit behavior can change.

## Read authoritative sources

Read before a material UI, copy, route, layout, motion, or generated-output change:

- `AGENTS.md` for repository authority, approvals, commands, performance rails, and release gates;
- `docs/TEAMSTATION_PRODUCT_DOCTRINE.md` for category and product truth;
- `docs/TEAMSTATION_BRAND_SYSTEM.md` for tokens, typography, layout, motion, media, and visual direction;
- `docs/TEAMSTATION_PAGE_ARCHITECTURE.md` for page narrative and section responsibilities;
- `docs/TEAMSTATION_WEBSITE_ARCHITECTURE_AND_MCP_STRATEGY.md` for static-first architecture and agent surfaces;
- `docs/TEAMSTATION_COPY_SEO_CONTRACT.md` for visible-copy and search contracts;
- `docs/TEAMSTATION_AUTHORSHIP_VOICE_DIRECTIVE.md` for public voice;
- `docs/TEAMSTATION_SDD_DDD_TDD_LLM_GOVERNANCE.md` for specification, design, test, motion, and performance constraints;
- `docs/TEAMSTATION_SCIENTIFIC_TRUST_ANTI_SPAM_DOCTRINE.md` for proof and claim limits;
- `seo-routes.js` for source route objects and `sectionId` values;
- `data/runtimeSeoClient.ts` and generated `public/runtime-seo-pages.json` for runtime resolution;
- `App.tsx` for the `sectionId` switch, wrapper behavior, home composition, lazy boundaries, and route shell;
- `index.css` and `components/styles/route-pages.css` for active tokens, breakpoints, visual lock, motion, and route styles;
- affected components for native root markers, headings, states, and motion;
- `scripts/ui-governance-audit.mjs`, `scripts/audit-rendered-layout.mjs`, `scripts/audit-mobile-usability.mjs`, `scripts/audit-performance-budget.mjs`, and `scripts/audit-lcp-lab.mjs` for what automated gates actually prove;
- `package.json` for current focused and final commands.

Do not treat generated `dist/`, screenshots, or runtime route JSON as the only source of truth. Trace them back to source and generators.

## Preserve architecture

1. Keep the static-first Vite and React export unless an explicit migration is approved.
2. Keep Cloudflare Pages build command `npm run build`, output `dist`, and production branch `main` unless separately approved.
3. Preserve one React app with route-specific authority driven by `seo-routes.js`, runtime route data, `App.tsx`, components, generated semantic HTML, Markdown, JSON-LD, sitemap, robots, OpenAPI, MCP discovery, and WebMCP surfaces.
4. Keep route existence, canonical ownership, index eligibility, schema eligibility, sitemap membership, and DOM rendering as separate checks.
5. Preserve source-backed visible copy across human and machine surfaces.
6. Keep production deployment, Cloudflare mutation, AI Search sync, DNS, WAF, cache, crawler, and indexing actions behind their repository approval gates.

## Enforce route identity

Require one exact chain for every changed route:

```text
seo-routes.js path
  -> exact sectionId
  -> literal App.tsx renderModule case
  -> expected component
  -> exact DOM marker matching sectionId
  -> one visible H1
  -> generated semantic HTML and runtime route parity
```

Reject fallback through the `default` App case as valid route support.

Apply wrapper behavior exactly:

- For IDs in `MODULES_WITHOUT_NATIVE_SECTION_IDS`, require `App.tsx` to render `<section id={sectionId}>` around the module.
- For every other ID, require the component to render a unique element whose `id` exactly equals `sectionId`.
- Require a live browser check with `document.getElementById(sectionId)` after direct navigation.
- Require the DOM marker, H1, canonical URL, and rendered route to describe the same route.

Use these core mapping expectations as examples, then derive the full map from the current source:

| Route | `sectionId` | App case | Required DOM marker |
| --- | --- | --- | --- |
| `/` | `status` | `case 'status'` | `#status` wrapper |
| `/cto` | `cto-platform-overview` | `case 'cto-platform-overview'` | `#cto-platform-overview` |
| `/cio` | `cio-nearshore-governance` | `case 'cio-nearshore-governance'` | `#cio-nearshore-governance` |
| `/pricing` | `pricing` | `case 'pricing'` | `#pricing` |
| `/pricing/capacity-planner` | `pricing-capacity-planner` | `case 'pricing-capacity-planner'` | `#pricing-capacity-planner` |
| `/distributed-engineering-os` | `distributed-engineering-os` | `case 'distributed-engineering-os'` | `#distributed-engineering-os` |
| `/nearshore-control-plane` | `nearshore-control-plane` | `case 'nearshore-control-plane'` | `#nearshore-control-plane` |
| `/nearshore-software-development` | `nearshore-software-development` | `case 'nearshore-software-development'` | `#nearshore-software-development` |
| `/nearshore-software-development-cost` | `tco` | `case 'tco'` | `#tco` wrapper |
| `/nearshore-engineering-governance` | `nearshore-engineering-governance` | `case 'nearshore-engineering-governance'` | `#nearshore-engineering-governance` |
| `/nearshore-compliance-latam` | `nearshore-compliance-latam` | `case 'nearshore-compliance-latam'` | `#nearshore-compliance-latam` |
| `/cto-proof-system` | `evidence-density-proof` | `case 'evidence-density-proof'` | `#evidence-density-proof` |
| `/case-studies/fortune-500-erp-delivery-acceleration` | `case-study-detail` | `case 'case-study-detail'` | `#case-study-detail` wrapper |
| `/research/articles` | `article-hub` | `case 'article-hub'` | `#article-hub` |
| `/comparisons` | `comparison-hub` | `case 'comparison-hub'` | `#comparison-hub` wrapper |
| `/hire/by-country/mexico` | `country-hire-page` | `case 'country-hire-page'` | `#country-hire-page` |

Treat any missing exact marker as a gate failure even when the component looks correct or an alternate internal ID exists.

For the homepage, also require the current explicit section markers and labels:

- `#status` for the hero wrapper;
- `#home-buyer-paths-title`;
- `#home-operating-layers-title`;
- `#home-decision-paths-title`;
- `#home-seat-inclusions-title`;
- `#roadmap` with `#home-cta-title`;
- one `#teamstation-home-hero-title` H1;
- `.ts-page.ts-visual-lock.ts-home-route` at the app shell.

## Preserve design tokens

Read actual values from `:root` and the Brand System. Freeze changes before implementation.

Current controlled baseline:

| Token | Value |
| --- | --- |
| `--bg` | `#0d1117` |
| `--panel` | `#11161d` |
| `--panel-2` | `#151b23` |
| `--ink` | `#e6edf3` |
| `--ink-dim` | `#9aa4b2` |
| `--line` | `#232b36` |
| `--accent` | `#6e8aff` |
| `--good` | `#3fb950` |
| page gutter | `28px` |
| content maximum | `1500px` |
| desktop section space | `120px` |
| tablet section space | `72px` |
| mobile section space | `48px` |
| card radius | `8px` |
| card padding | `32px` |
| fast motion | `160ms` |
| section motion | `280ms` |

Use Geist for display and body, Geist Mono for system metadata, and controlled Newsreader italic only where the current brand contract allows it. Preserve proof-first dark operational design. Reject generic SaaS gradients, stock-tech treatment, fake telemetry, dashboard cosplay, decorative glow, and nested cards.

## Preserve motion and performance boundaries

1. Keep hover motion between `120–180ms` and controlled transitions between `220–320ms` when the stricter existing token does not apply.
2. Use ease-out for TeamStation UI transitions unless an approved component contract says otherwise.
3. Reject bounce, parallax drift, floating cards, cyber flicker, glow pulse, and motion without meaning.
4. Respect reduced motion in CSS and application logic.
5. Keep `App.tsx` free of direct `framer-motion` imports.
6. Keep `Hero.tsx` free of `framer-motion` so the homepage LCP boundary stays lightweight.
7. Keep Framer Motion isolated in the `vendor-motion` manual chunk and lazy route or overlay modules. Verify the chunk is not requested above the fold unless the route requires it.
8. Keep `ScrollProgress` on lightweight requestAnimationFrame behavior rather than Framer Motion.
9. Preserve the responsive optimized homepage hero preload and local Geist font preload only when they remain real LCP resources.
10. Run `npm run audit:lcp` for local mobile lab evidence and `npm run audit:lcp -- --origin=https://teamstation.dev` only when production evidence is authorized.

Freeze the repository’s current public performance rails:

- mobile Lighthouse LCP below `3000ms`;
- mobile FCP below `2500ms`;
- desktop TBT below `200ms`;
- low CLS;
- global CSS moving toward `20–30 KiB` gzipped through route splitting;
- no unused motion-heavy route chunk above the fold.

Use the portable harness’s stricter `2500ms` LCP default for new plans unless a governed project contract explicitly establishes another threshold before baseline. A repository audit below `3000ms` does not by itself prove the stricter harness gate.

## Audit every required viewport

Freeze these widths for material route or shared-component work:

| Width | Role | Existing automated coverage |
| ---: | --- | --- |
| 1440 | reference desktop | rendered-layout audit and desktop LCP mode |
| 1280 | compact desktop | require stateful browser evidence |
| 1024 | desktop-to-tablet boundary | require stateful browser evidence; global CSS changes section tokens here |
| 900 | tablet reference | rendered-layout audit |
| 768 | tablet and stacked-grid boundary | require stateful browser evidence |
| 720 | repository mobile breakpoint boundary | require stateful browser evidence |
| 390 | primary mobile | rendered-layout and mobile-usability audits |
| 320 | strict minimum body width | require stateful browser evidence |

Add `412x915` when interpreting `audit:lcp`, because its mobile lab uses 412 rather than 390. Add 1920 for shared layout changes and 200% zoom for accessibility.

Do not claim coverage for 1280, 1024, 768, 720, or 320 from the current rendered-layout audit. Capture them explicitly.

## Run focused and final commands

Run from the TeamStation-AI repository. Inspect the current package manifest before assuming any command still exists.

Use focused gates by changed surface:

```bash
npm run coder:verify
npm run audit:ui
npm run audit:visual-layout
npm run audit:mobile-usability
npm run audit:performance
npm run audit:lcp
npm run audit:homepage-hygiene
npm run audit:headings
npm run audit:semantic-html
npm run audit:routes
```

Run `npm run build` for every material website implementation. Run the route, proof, positioning, content, internal-link, agentic, governance, and security audits affected by the change.

Before merge to `main`, run the final repository gate from `AGENTS.md`:

```bash
npm run build
npm run audit:seo
npm run audit:semantic-html
npm run audit:routes
npm run audit:seo-graph
npm run audit:internal-links
npm run audit:agentic
npm run audit:og
npm run audit:proof
npm run audit:positioning
npm run audit:content
npm run audit:content-uniqueness
npm run audit:headings
npm run audit:ui
npm run audit:governance
npm run audit:performance
```

Add `npm run audit:lcp` for a material above-fold or asset-loading change. Run `npm run audit:agent-ready:live` only after an authorized production deployment or an applicable agentic-discovery change.

Do not treat `npm run audit:ui`, `npm run build`, or the combined audit chain as visual acceptance without the stateful evidence below.

## Require stateful browser evidence

For every changed route:

1. Navigate directly to the route and verify status, canonical URL, route marker, H1, and no runtime or hydration error.
2. Capture full-page and above-fold screenshots in normal motion at 1440 and 390.
3. Capture corresponding reduced-motion evidence.
4. Inspect latest screenshots directly with image-viewing capability when available.
5. Exercise navigation, header menu, links, buttons, forms, disclosures, overlays, close, escape, focus return, scroll, resize, back, forward, and deep-link behavior where applicable.
6. Exercise hover, focus-visible, active, expanded, disabled, loading, success, error, asset-failure, and reduced-motion states where applicable.
7. Observe at least one real motion sequence from start through end. Verify interruption and rapid repeat.
8. Record above-fold copy diff against the locked source.
9. Record at least five explicit comparisons against the approved concept or baseline.
10. Capture all frozen widths, not only the first viewport.

Keep screenshots free of protected or private data. Do not disable animation for live-motion evidence.

## Detect current hazard classes

Fail or block completion when any of these patterns remain in the changed scope without an explicit approved contract:

- a broad `.ts-visual-lock *` or pseudo-element rule that forces `animation: none` or `transition-duration: 0ms` outside reduced motion;
- a route-specific exception that re-enables motion only for the homepage while other routes remain globally disabled;
- an animator primitive whose name promises motion but returns `null`, final static text, or unchanged children without state or animation;
- `repeat: Infinity`, CSS `infinite`, pulse, spin, scan, marquee, or loop behavior without reduced-motion, visibility, lifecycle, and purpose gates;
- an animation-disabled screenshot presented as proof of live motion;
- Framer Motion entering `App.tsx`, `Hero.tsx`, or the first-paint dependency path;
- a motion-heavy chunk preloaded by a route that does not use it above the fold;
- a route whose `sectionId`, App case, component, or DOM marker does not match exactly;
- a screenshot run that captures only the initial viewport and never exercises a state transition.

Inspect `components/ui/Animators.tsx` and every changed animator consumer. Names such as `NeuralBeam`, `DecryptionReveal`, and `CountUp` are contracts, not evidence that motion exists.

## Close known audit blind spots

Treat automated audits by what they observe:

- `audit:ui` uses static source-string assertions. It can count infinite motion without failing those counts. It can accept a global motion kill switch as governance. It does not prove live animation, component behavior, screenshots, focus, or human visual fidelity.
- `audit:visual-layout` uses 1440, 900, and 390 only. It captures `fullPage: false`, disables animations in screenshots, audits the first viewport, and does not click, hover, focus, scroll through states, emulate reduced motion, or inspect final screenshots as a human.
- `audit:mobile-usability` uses 390 and checks viewport metadata, overflow, target sizing, and readable text. It does not prove 320, navigation states, animation, or visual fidelity.
- `audit:lcp` uses 412 mobile or 1440 desktop and measures lab performance. It does not prove the 390 layout, interaction state matrix, or approved design fidelity.
- `npm run build` proves build and chained static checks. It does not prove rendered acceptance, route-marker parity, live motion, reduced-motion behavior, screenshot inspection, or exact visible-copy fidelity.

Add missing stateful checks rather than weakening or deleting existing audits. Report unsupported visual or motion claims as `PARTIAL` or `BLOCKED`, never `COMPLETE`.
