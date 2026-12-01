# Experiment 004 preparation report

Status: **prepared, not run**. Model calls and Ollama probes: zero. No extraction pipeline, adaptive re-reading decision, process graph or risk analysis was added. Experiments 001–003 and knowledge-representation-v1 are unchanged.

The frozen lexical rule produced 64 occurrence candidates. The complete list is retained, including non-anaphoric possibilities. Four targets generate 12 distinct requests:

| Target | Reference / source sentence | Status in study | A/B/C preceding sentences |
| --- | --- | --- | --- |
| D01 | It — internet-at-home:P003-S02 | Previously discussed diagnostic | 0 / 1 / 2 |
| D02 | that — connection-catch-up:P010-S01 | Previously discussed diagnostic | 0 / 1 / 2 |
| S01 | it — checking-the-first-connections:P002-S05 | First remaining lexical candidate | 0 / 1 / 2 |
| S02 | that — checking-the-first-connections:P003-S01 | Next candidate from a distinct sentence | 0 / 1 / 2 |

The two mechanically selected targets already contain plausible antecedents in the target sentence. They were not replaced with cases expected to benefit from expansion. They share a source document, and S02/B,C contain S01's target. These are small, overlapping observations, not independent random tests. The diagnostics were previously analyzed and must be reported as such.

All selected windows have the requested predecessor count, with no shortfall. Exact source windows range from 37 to 208 UTF-8 bytes; full system+user content ranges from 3492 to 4229 bytes. All are below the 6000-byte preparation cap. These are byte counts, not measured model tokens. Paragraph breaks are preserved; no actual selected window crosses a heading. A synthetic heading/document-start test verifies explicit boundary behavior without inventing a corpus case.

Six offline tests pass: exact/monotone context composition; document/paragraph/heading handling; independent-message shape and 12 unique payloads; Unicode/UTF-8 positions and condition-scoped annotations; visible-only fragment restoration; deterministic complete-list selection. The response JSON Schema is valid, and all inherited model/runtime/generation values match Experiment 003. Frozen artifacts regenerate byte-identically. Source copies and all protected prior artifacts pass their hash checks.

The generic instruction and compact response format separate antecedent resolution from assertion force/scope. No quotation, source-position generation, full knowledge-design schema or previous answer is required from Qwen. External code can restore visible fragments by ID and check their bytes; semantic sufficiency is evaluated separately.

Twelve preliminary annotations are explicitly **analytical annotations by the agent, requiring human verification, not an answer key**. They preserve missing information and conditional alternatives. In D02/C, a coarse antecedent can be defensible without resolving authorization; a reasoned ambiguous/insufficient result is also admissible depending on claimed granularity. Missing context from earlier experiments is not counted as supplied evidence.

Future ceilings are unchanged per call: qwen2.5:3b with the pinned digest, Ollama 0.40.18, CPU only, 180 seconds and 1536 output tokens. Overall: at most 12 calls, 1200 seconds including setup, no retry, at most 18,432 output tokens. The batch budget can stop later requests. No current availability, expected runtime, semantic success or improvement is claimed. Different instructions/output schema/context conditions prevent treating this as a direct accuracy comparison with Experiment 003.

Review PROTOCOL.md, CANDIDATES.md, WINDOWS.md, requests/ and manual/. The protocol lock includes code, inputs, requests and separate annotation. Any revision requires a new retained version. This card stops before service startup or model execution; a later run requires a separate instruction.
