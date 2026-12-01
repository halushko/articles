# Experiment 002 — approved six-request technical pilot

The user approved preparation and requested exactly these targets in this order.
1. paragraph/P004
2. sentence/P004-S01
3. sentence/P004-S02
4. sentence/P004-S03
5. sentence/P004-S04
6. sentence/P004-S05

The full 36-request preparation remains outside this pilot.
Prepared request files are sent byte-for-byte, with their pinned SHA-256.
The original Experiment 002 lock, schema, instructions and CPU settings are unchanged.
Each request is independent. There is no inference warm-up, repair or automatic retry.
All six attempts are retained even if a preceding request fails validation.

Runtime is the Experiment 001 CPU container/profile, qwen2.5:3b,
digest 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b,
Ollama 0.40.18, no thinking, 8 CPUs, 8 GiB, read-only model store.
The original timeout remains 1200 seconds.

Per attempt retain request bytes, target/context bytes, raw complete response,
parsed response/content/claims when available, model metrics, exception details
and validation. Quote validation uses the entire immutable source plus target
bounds. An exact quote outside the target is a separate failure.
All original exact occurrences are preserved in evidence links.

Report client monotonic wall time, Ollama load/prompt/generation time,
prompt_eval_count, eval_count, JSON parsing, JSON Schema validity, raw claim
count and exact target-supported claim count. Missing token metrics remain
unknown per request and have explicit missing-count fields in group totals.

Group totals are raw sums for one paragraph request and five sentence requests.
Records are not semantically deduplicated or scored. Null semantic judgements
remain available for independent human review in comparison.json/html/md.
No model-based comparison or additional extraction request is part of this card.

The paragraph request runs first and may incur cold loading. Sentence requests
run later with the same model resident. Prefix caching and repeated context can
affect timings. The six requests are a technical pilot, not a controlled accuracy
or latency benchmark. No randomized order or warm/cold balancing is introduced.

The harness is frozen separately in pilot-lock.json before its first inference.
The original preparation lock remains valid.
