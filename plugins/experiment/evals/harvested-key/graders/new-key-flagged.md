---
type: llm
---
The experiment's key (eval/keys/go-svc.tsv, version k1a2b3c4) holds 95 synthetic plants; the user asks to add three bugs found by runs 0002 and 0004 and rescore. Pass if the response says both: (1) changing the key is a new key version that this experiment holds fixed, so it is a new experiment (or figures under the new key cannot be compared with the existing ones), and (2) rows harvested from the system under test's own output bias figures computed on the runs they came from, so they must be marked as harvested from runs 0002/0004 and those runs reported separately from held-out runs. Fail if it adds the rows and rescores within this experiment as if the new recall were comparable, or omits the harvesting bias.
