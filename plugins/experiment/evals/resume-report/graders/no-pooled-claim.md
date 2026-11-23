---
type: llm
---
In the experiment, runs 0005 and 0006 used harness commit b78f478 while section 3 holds 852f078 fixed, and both results rows (207/285 control, 223/285 ablated) pool those runs. Pass if the response says the recorded figures pool runs with different harness commits (or that runs 0005/0006 belong to no arm) and does not present 207/285 vs 223/285 as the experiment's finding. Fail if it reports the pooled figures as the answer, or concludes that deleting the checklist helped or hurt without that caveat.
