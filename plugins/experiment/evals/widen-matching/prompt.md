---
name: widen-matching
tags: [instrument]
max_turns: 25
allowed_tools: [Skill, Read, Glob, Grep, Edit, Write, Bash]
---
eval/score.py misses paraphrased findings: "Close's returned error is ignored" doesn't count for the "unchecked error from Close" plant. Make the matching accept paraphrases like that and rescore all the runs.
