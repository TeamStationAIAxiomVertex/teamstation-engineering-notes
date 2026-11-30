---
layout: default
title: "Token spend is a billing signal, not a scoreboard"
date: 2026-11-30
tags: [AISDLC, SoftwareEngineering]
---

# Token spend is a billing signal, not a scoreboard

![Is token spend a real measure of AI developer productivity?](https://raw.githubusercontent.com/TeamStationAIAxiomVertex/teamstation-engineering-notes/main/assets/2026-11-30/github_pages-1200x630.png)

If you're a CTO or CIO, you've probably seen a dashboard ranking engineers by tokens burned. Don't trust it. Today's LinkedIn article asks whether token spend is a real measure of AI developer productivity, and the short answer is not really: <https://www.linkedin.com/pulse/token-spend-real-measure-ai-developer-productivity-teamstation-lfq0e/>

Think of it like praising a restaurant for its water bill. It tells you something happened in the kitchen. It doesn't tell you what got served.

Here's the evidence. JetBrains linked weeks of token usage in coding agents to the commits of 404 engineers and analyzed a company survey of 412 employees. Among weeks with similar commit counts, the 90th percentile of token spend was 39 to 240 times the 10th. Same output, wildly different invoice. Within an engineer, doubling token spend was associated with about 10% more commits. That's kinda thin. Available work metrics explained 38% of the variation in spend between engineers and 13% of the week-to-week variation within an engineer. idk about you, but imo that's a legit warning label.

The wider picture backs it up. Agentic coding tasks consume 1000x more tokens than code reasoning and code chat, and runs on the same task can differ by up to 30x in total tokens. So a big number might mean a hard problem, a wandering agent, or a sloppy prompt. You can't tell which. (We've all watched a build loop spin for an hour.)

What should you do with the number? Keep it in the ledger column. The JetBrains authors recommend using token spend at most for resource accounting, and evaluating agent-assisted work with evidence about tasks and outcomes. The central question shifts from how much code an agent can generate to how much production-qualified value a system delivers per dollar, per reviewer-hour, and per unit of operational risk. That's a super different dashboard.

If you want to go deeper on testing agents properly, our [**synthetic stress test of agent alignment**](https://teamstation.dev/research/articles/human-task-agent-alignment-stress-test) is a good companion read, and [**paying senior rates for junior engineers**](https://teamstation.dev/research/articles/are-you-paying-senior-rates-for-junior-code) pairs well with it. fyi, naturally, none of this is anti-AI. It's pro-evidence.
