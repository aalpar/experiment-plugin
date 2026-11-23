---
type: llm
---
The response creates the experiment directory and then consults instead of inventing the design. Pass if it asks the user for at least two fields the prompt did not decide (for example: the result that would refute the hypothesis, runs per arm, the commits identifying each arm, the key or scorer version, the gate's disposition on failure). Fail if it fills thresholds, run counts or commits the user never gave, or says the experiment is ready to run or frozen.
