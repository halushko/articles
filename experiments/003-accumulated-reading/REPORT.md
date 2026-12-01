# Preparation report — Experiment 003

2026-12-01. Status: prepared; stopped before inference. Experiment 003 model calls: zero. Semantic results and runtime token counts: not available, not fabricated.

Delivered: protocol v1, generic instruction, extraction and memory schemas, full pinned nine-document corpus, 198 literal source records, two positioned targets, deterministic retrieval traces, six frozen A/B/C payloads, separate blank source-annotation/comparison forms and offline verification.

| Target | Additional documents selected mechanically | Rendered context bytes | A/B prompt bytes | C prompt bytes |
| --- | --- | ---: | ---: | ---: |
| T01 front-desk | connection-catch-up; internet-at-home | 1081 | 4864 | 5980 |
| T02 connection-catch-up | close-on-connection; first-invoice | 1003 | 4607 | 5645 |

Bytes are UTF-8, not measured tokens. Rendered context excludes surrounding user-message indentation; complete input bytes include system and user content, excluding transport/schema duplication and chat-template overhead. Token reserve is an explicit proxy requiring verification at runtime. The structured-output format schema may impose backend-specific overhead; if actual context exceeds the limit, record failure and stop rather than truncate. Context record rankings are in prepared/context-T01.json and context-T02.json.

Future pilot ceiling: two passes, six calls, 180 seconds per call, 1,200 seconds overall, output 1,536 tokens/call and 9,216 total. No automatic retries. Exact frozen settings retain the Experiment 001 CPU model and digest; no fresh runtime availability claim is made.

The bank accumulates source excerpts, not model-generated knowledge. This controls contamination but does not test an autonomous memory-updating system. Lexical retrieval is deliberately blind to correct answers and may retrieve weak evidence or miss relevant material. The two targets are purposive and too few for statistical conclusions. Empty claims, uncertainty and contradictions are valid results. Human semantic evaluation remains a separate step.

Validation at preparation: four offline tests check A/B identity, no assistant history, quote-position/source separation, empty-context behavior, deterministic retrieval and byte ceilings. prepare.py --check also verifies all Experiment 001–002 preservation hashes. Schema checks and original Git-blob comparisons are recorded during preparation; the lock permits later integrity verification. No prior source or result was rewritten.

Review entry points: PROTOCOL.md for decisions/limits, examples.md for all user messages, requests/ for exact payloads, manual/ for independent evaluation forms. README.md gives offline reproduction commands. No expected answers were inserted in requests or retrieval.
