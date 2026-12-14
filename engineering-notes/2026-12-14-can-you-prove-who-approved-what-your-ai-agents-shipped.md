---
layout: default
title: "Who approved what your AI agents shipped?"
date: 2026-12-14
tags: [AISDLC, EngineeringLeadership, CTO]
---

# Who approved what your AI agents shipped?

![Can you prove who approved what your AI agents shipped?](https://raw.githubusercontent.com/TeamStationAIAxiomVertex/teamstation-engineering-notes/main/assets/2026-12-14/github_pages-1200x630.png)

Here's the thing, and tbh it's kinda uncomfortable. Kainan and Hershman argue in today's LinkedIn article that every governance framework, audit trail and compliance control in the SDLC was built around the assumption that a human made the decision. That assumption crumbles once AI agents act. Full piece: <https://www.linkedin.com/pulse/can-you-prove-who-approved-what-your-ai-agents-shipped-teamstation-qetnc/>

For a CTO or CIO, the practical read is simple. Your git log shows what changed. It doesn't show which model an agent used, which tools it called, or whether anyone was accountable for the outcome. Gotta say, that's a legit gap when an auditor, a regulator or your own board asks who signed off.

The evidence is super sobering. In a document study of 121 items covering four agentic coding tools, no collected artifact recorded that the verification the terms make the user's duty actually took place. At merge, only two of the four tools studied compel a person to act. One documents an agent approving below a configured risk threshold, and one only advises. A survey of 47 delivery platforms found none whose default record emits a content-addressed identity of the model, instructions, tools and configuration that was deployed (zero of 47 on the blind pass).

Another detail, imo worth a pause: seven of the 15 repositories chosen for adopting attestation tooling publish source-only releases, so the binding their workflows declare can't be checked where declared.

There's good news, naturally. A Governance-as-Code framework of 43 machine-checkable criteria in CI/CD reproduced all findings of a manual expert audit, including three penalty-triggering violations, and cut audit labor by roughly 75%.

So what do you do Monday? Ask where a human approval is actually enforced, not just documented. We've written about [**human code review capacity for AI agents**](https://teamstation.dev/research/articles/agentic-ai-review-capacity) and [**how to test AI agent skills**](https://teamstation.dev/research/articles/agentic-ai-sdlc-test-skills-your-team-ships), and fyi they pair well with the article.

#AISDLC #EngineeringLeadership #CTO
