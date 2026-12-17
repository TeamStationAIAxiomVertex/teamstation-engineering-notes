# Worth a second look: a popular skill library may do close to nothing for your coding agents.

Kishanthan Thangarajah, Boyuan Chen and Ahmed E. Hassan tested three popular skill libraries across three models, two agent tools and three benchmarks. Nine of 54 test setups showed a clear gain. Agents followed the steps more, e.g. running a failing test first, and scores still stayed flat. What helped was wider checks. When the checks covered more of what a task needs, the fix rate went up 11.3 points on one bug-fixing benchmark.

It's one study, and it has no peer review yet. The authors say a weak spot doesn't rule out gains and a strong one doesn't promise them. Their 30% cutoff for a weak spot is a rough pick.

This test is mine, not theirs. Before you roll out a library, replay five of your own tasks with and without it. For each one, note if the agent found the skill, followed it, and checked the full ask. The third check is the one I'd kinda start with, and I'd share it with the ppl on my team.

Source: Kishanthan Thangarajah et al., arXiv:2612.26833v1, posted Dec 16, 2026. https://arxiv.org/html/2612.26833v1

![workflow](https://github.com/user-attachments/assets/50019f49-03aa-496a-84a1-2596b1ac2483)
