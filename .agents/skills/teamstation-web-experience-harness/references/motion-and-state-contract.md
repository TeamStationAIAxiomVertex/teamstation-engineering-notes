# Motion and State Contract

## Contents

- [Assign motion a job](#assign-motion-a-job)
- [Specify every motion unit](#specify-every-motion-unit)
- [Use a bounded timing system](#use-a-bounded-timing-system)
- [Model interaction as state](#model-interaction-as-state)
- [Preserve accessibility](#preserve-accessibility)
- [Preserve performance](#preserve-performance)
- [Handle common patterns](#handle-common-patterns)
- [Test interruption and failure](#test-interruption-and-failure)

## Assign motion a job

Approve motion only when it performs at least one job:

- preserve spatial continuity;
- show state change;
- confirm input;
- direct attention to newly available information;
- explain sequence or system behavior;
- maintain orientation during navigation;
- communicate progress without blocking work.

Remove motion that exists only to make the page feel busy, futuristic, premium, or alive.

## Specify every motion unit

Record:

| Field | Contract |
| --- | --- |
| ID | Stable unique identifier |
| Element | Exact component or selector responsibility |
| Trigger | Load, viewport entry, pointer, keyboard, focus, input, scroll, route, or data state |
| Start state | Visible properties before transition |
| End state | Visible properties after transition |
| Purpose | Orientation, hierarchy, feedback, continuity, explanation, or progress |
| Duration | Explicit milliseconds; zero allowed |
| Delay | Explicit milliseconds; avoid chained idle time |
| Easing | Named or cubic-bezier value with rationale |
| Properties | Prefer transform and opacity |
| Interruption | Cancel, reverse, finish, merge, or replace behavior |
| Replay | Never, once, on re-entry, or on each direct action |
| Reduced motion | Remove, replace, or shorten outcome |
| Fallback | Usable final state without JavaScript or animation |
| Performance | Main-thread, layout, paint, memory, and asset constraints |
| Verification | Exact state and observation method |

Reject an implementation when the contract lacks a final usable state.

## Use a bounded timing system

Use these defaults unless the existing design system defines stricter values:

| Purpose | Duration |
| --- | ---: |
| Instant feedback | 80–140 ms |
| Control state | 120–180 ms |
| Small reveal or collapse | 160–240 ms |
| Section or panel transition | 220–360 ms |
| Large explanatory sequence | 360–600 ms |

Keep user-triggered feedback faster than ambient or explanatory movement. Keep cumulative staged delay below 300 ms for ordinary section reveals. Avoid continuous ambient motion. Never delay access to content for choreography.

Use easing by behavior:

- use ease-out for entering or acknowledging;
- use ease-in for leaving when no continuity is needed;
- use ease-in-out for movement between visible states;
- use linear only for time, progress, rotation, or physically constant movement;
- avoid elastic, bounce, and overshoot around text, forms, navigation, or high-frequency actions.

## Model interaction as state

Define named states and valid transitions. Keep render state derived from product state rather than animation callbacks.

For each interactive component:

1. Define stable states.
2. Define allowed events.
3. Define transition guards.
4. Define visible and semantic output in every state.
5. Define focus placement and return.
6. Define interruption and rapid-repeat behavior.
7. Define failure and recovery.
8. Define reduced-motion output.

Prevent impossible combinations such as loading and success, collapsed and focus-trapped, hidden and keyboard-reachable, or visually disabled and semantically enabled.

## Preserve accessibility

1. Honor `prefers-reduced-motion: reduce` at CSS and application-state boundaries.
2. Remove parallax, smooth-scroll dependency, zooming, large spatial travel, looping motion, and rapid flashing under reduced motion.
3. Replace motion with an immediate state change, short opacity transition, static progress, or user-controlled playback.
4. Keep essential meaning available without motion.
5. Avoid more than three flashes per second.
6. Never move focus only visually. Update actual focus when context changes.
7. Announce asynchronous status with appropriate live semantics without duplicating speech.
8. Pause or provide controls for long, looping, auto-starting, or independently moving content.
9. Keep pointer hover effects available through keyboard focus and touch-appropriate states.
10. Preserve scroll position, focus, and reading order during route or layout transitions.

Use a CSS baseline such as:

```css
@media (prefers-reduced-motion: reduce) {
  *,
  *::before,
  *::after {
    scroll-behavior: auto !important;
    animation-duration: 0.01ms !important;
    animation-iteration-count: 1 !important;
    transition-duration: 0.01ms !important;
  }
}
```

Treat the baseline as a safety net. Also remove motion-specific application logic so scroll triggers, timelines, and animation loops do not keep consuming resources.

## Preserve performance

1. Prefer `transform` and `opacity`.
2. Avoid continuous animation of width, height, top, left, margin, padding, border radius, large shadows, filters, masks, gradients, and background position.
3. Give media intrinsic dimensions and reserve final layout space.
4. Limit `will-change` to the short active interval.
5. Stop animation outside the viewport and when the document is hidden.
6. Avoid scroll handlers that read and write layout in the same frame.
7. Prefer intersection observers, requestAnimationFrame batching, and CSS-native behavior.
8. Keep canvas, WebGL, particles, and video behind explicit purpose, device capability, energy, and reduced-motion gates.
9. Lazy-load noncritical motion assets without shifting content.
10. Verify the production build, not only a development preview.

## Handle common patterns

### Page and route transition

- keep direct navigation and deep links functional;
- preserve or intentionally reset scroll;
- keep the destination available if transition code fails;
- avoid holding the old route while data waits indefinitely;
- respect browser back and forward navigation;
- preserve focus meaningfully after navigation.

### Section reveal

- render content readable before animation;
- trigger once by default;
- use small distance and opacity when movement aids hierarchy;
- avoid making every paragraph and card animate separately;
- reveal immediately under reduced motion.

### Navigation and drawer

- synchronize visual open state with `aria-expanded` and visibility;
- place focus intentionally;
- prevent background interaction when modal behavior is used;
- support escape and explicit close;
- return focus to the trigger;
- avoid long staggered menus.

### Accordion and disclosure

- use a button trigger;
- synchronize expanded state;
- keep hidden content unavailable to focus;
- handle dynamic height without repeated layout thrashing;
- open immediately or with a short transition under reduced motion.

### Carousel and testimonial rail

- avoid autoplay by default;
- expose previous, next, position, and pause controls;
- support keyboard and touch without trapping horizontal page scroll;
- retain content access without animation;
- stop when hidden.

### Number, metric, and chart reveal

- display the final value in accessible text;
- do not use counting animation as the only evidence;
- avoid false precision;
- source the metric;
- make charts understandable without animated drawing.

### Cursor, magnetic, tilt, and parallax effects

- reject as defaults;
- exclude form controls, navigation, dense text, and touch interfaces;
- preserve native pointer feedback;
- disable under reduced motion and coarse pointer;
- verify no loss of target position, focus indication, or text selection.

## Test interruption and failure

Verify:

- repeated rapid activation;
- reverse direction before completion;
- resize during transition;
- route change during animation;
- component unmount;
- asset failure;
- slow CPU and network;
- tab backgrounding and restoration;
- reduced-motion preference change;
- keyboard and touch activation;
- browser back and forward;
- animation-library unavailable or JavaScript disabled.

Accept motion only when every tested interruption ends in a valid product state.
