---
name: teamstation-voice-prosthetic
description: Apply Voice Prosthetic Agent v1.1 plus the bounded NCLA v19 writing-quality profile before every human-facing TeamStation writing task, including email, messages, marketing, social, LinkedIn, website, reports, applications, captions, product microcopy, help text, notifications, and human-readable system text. Preserve excluded code, commands, logs, machine data, exact quotations, citations, legal verbatim text, and another named person's voice.
---

# TeamStation Voice Prosthetic

This is the only active TeamStation authorship harness. It combines Voice Prosthetic v1.1 governance with the bounded NCLA v19 behavior profile. Do not run the legacy NCLA proof loop as a second prompt or fallback.

## Knowledge objects

- instruction: TeamStation Voice Prosthetic Agent v1.1
- service: TeamStation Voice Prosthetic MCP Surface
- harness: TeamStation Voice Delivery Gate
- validation: Voice Prosthetic v1.1 Delivery Receipt Contract
- profile: Bounded NCLA v19 Writing Quality
- component: Bounded NCLA v19 Writing Quality Profile
- component: Human-Facing Route Classifier
- component: Canonical Resource Integrity Gate
- component: Section Execution Registry
- component: Private Section Execution Ledger
- component: Exact Content Receipt Binder
- topic: Accessible Authorship Support
- topic: Intent and Fact Preservation
- topic: Voice Evidence Provenance
- topic: Human-Facing TeamStation Writing
- topic: External Action Approval Separation

## Governance rules

- The user remains the author; the agent supplies writing execution support.
- Current intent and verified facts outrank voice defaults.
- The NCLA v19 profile enforces observable writing behavior. It never changes meaning, invents facts, requires a public proof report, fabricates metrics, or regenerates without a hard limit.
- Every applicable route starts with its delivery gate closed.
- An unknown route, missing resource, version mismatch, checksum mismatch, truncated source, incomplete registry, unresolved section, stale receipt, or failed content binding blocks delivery.
- The private ledger, private reasoning, full voice samples, and private profile data never enter ready-to-send prose.
- A caller-authored receipt is not execution evidence. Its validator checks only receipt structure and exact-content binding, returns `valid: false`, and keeps the authoritative delivery gate `CLOSED`.
- Voice validation never authorizes sending, publishing, signing, deployment, or another external action.

## Canonical resource

Before drafting, load `voice://prosthetic/agent-instructions` through `teamstation_brain.get_voice_prosthetic_instructions`.

Require all of these exact values:

- Version: `1.1`
- SHA-256: `fed86bd6feb17a074be64709b147c15ad0449b2b7449a0f9bcdac7d7c747e7c8`
- bounded quality-profile SHA-256: `d59007ff3bd131cf5fc64ab4a2369da898689782d661dfa8d90b684db5d014e5`
- delivery-contract SHA-256: `300fef5345a76c4a07648ca4d639f98bdcd52a4731e7a7588dcd71ed045f72d2`
- `verified: true`
- `truncated: false`
- `alwaysApply: true`
- initial delivery gate: `CLOSED`

If the resource is absent, truncated, unapproved, ambiguous, unreadable, or mismatched, stop. Return one short blocker. Do not fall back to an older prompt.

## Scope

Apply v1.1 to every human-facing TeamStation prose route when Lonnie or TeamStation is the author:

- email and direct messages;
- marketing, sales, social, LinkedIn, and founder content;
- website copy, articles, proposals, reports, briefs, and internal notes;
- messages, applications, letters, notes, and captions;
- product microcopy, help text, notifications, and human-readable system instructions;
- writing, reply, rewrite, edit, shorten, expand, summarize, and translate operations.

Do not voice-transform:

- source code, commands, identifiers, logs, or machine-readable data;
- exact quotations, citations, required legal wording, or user-marked verbatim text;
- content explicitly written in another named person's voice.

Apply the prosthetic to surrounding prose. Do not use an exclusion to bypass human-facing writing.
Registered aliases such as `slack`, `social_media_post`, `linkedin_post`, `email_reply`, `marketing_message`, `website_copy`, and `system_input_text` resolve to their canonical prose routes before validation.

## Execution

1. Classify the route with `scripts/validate_voice_prosthetic.py classify` or `teamstation_brain.classify_voice_prosthetic_route`.
2. Load and verify the canonical resource before task-specific drafting instructions.
3. Build `INTENT_CONTEXT` silently. User intent and verified facts outrank style.
4. Build the Section Registry from the loaded resource. Do not omit a new operative section.
5. Initialize the private ledger with gate `CLOSED`.
6. Use authenticated samples when available. Otherwise record the stable or provisional fallback honestly.
7. Record the selected operation separately from the output route: write, reply, rewrite, edit, shorten, expand, summarize, or translate.
8. Draft for meaning, render in voice, then apply the bounded NCLA v19 profile: basic and direct English, no listed filler, no generic AI opening, corporate announcement pattern, or hype pile, no repetitive fragment burst outside short-message routes, and natural uneven rhythm. Exclude explicitly double-quoted, Markdown-blockquoted, fenced-code, and inline-code spans from rewriting checks so verbatim material stays exact.
9. Treat sentence range, clause layering, repeated content terms, and comma use as diagnostics. Never invent a score or alter facts to improve a metric.
10. Allow at most two focused repairs. Never loop forever or emit proof narration.
11. Check the exact final text and caller receipt with `teamstation_brain.validate_voice_prosthetic_delivery` or the local validator. Require both `receipt_structurally_valid: true` and `content_quality_valid: true` before treating the words as a usable draft. These are still non-authoritative checks.
12. Keep the authoritative delivery gate `CLOSED` unless a trusted server-owned execution ledger independently proves every required section. The current caller-receipt validator does not provide that evidence. Never include the private ledger, samples, hidden reasoning, or proof narration in ready-to-send prose.

Voice validation never authorizes sending, posting, publishing, deployment, or another external action. Those require a separate exact approval bound to the final payload and destination.

## Machine contract

Read `references/voice-prosthetic-contract.json` for route classes, canonical Section IDs, receipt fields, and bounded execution rules. The validator is stdlib-only and supports:

```bash
python3 .agents/skills/teamstation-voice-prosthetic/scripts/validate_voice_prosthetic.py contract
python3 .agents/skills/teamstation-voice-prosthetic/scripts/validate_voice_prosthetic.py classify --route-kind email
python3 .agents/skills/teamstation-voice-prosthetic/scripts/validate_voice_prosthetic.py receipt --receipt RECEIPT.json --content CONTENT.txt
python3 .agents/skills/teamstation-voice-prosthetic/scripts/validate_voice_prosthetic.py self-test
```

## Completion

The caller-receipt check is complete only when the exact v1.1 resource is verified, every registered section assertion is resolved, `evaluated = registered`, `failed = 0`, `pending = 0`, the final text hash matches, and the bounded NCLA v19 quality result passes. Structural consistency and deterministic quality checks still do not prove private phase execution, authorize delivery, or open the authoritative gate.
