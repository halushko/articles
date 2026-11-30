# Experiment 001 — final card report

Date 2026-11-30. Status — stopped under the user's stopping rule.
Outcome — partial / negative. One complete candidate-claim JSON was obtained.
The original objective of three complete extraction sets was not achieved.

## Decision to stop

The user requested autonomous observation, preservation in GitHub, and stopping
after a repeated unsuccessful result. The first Qwen3 request timed out. The
Qwen2.5 CPU recovery returned valid JSON but failed the frozen exact-citation
criterion on 17 of 27 claims. I interpreted this as the second unsuccessful
observation and stopped the experiment. There were no further profiles, prompt
repairs or model inference calls after that decision.

The other documents' interrupted/connection-refused attempts are retained.
They resulted from deliberate controller shutdowns and are not independent
evidence that the models could not extract those documents.

## Inputs and preregistration

Exactly these sources were copied byte-for-byte from commit
633b36d879feaae0093a22afbb5b4729fcebd8a6.

- corpus/starting-service.md — 2224 bytes.
- corpus/network-handover.md — 1829 bytes.
- corpus/connection-catch-up.md — 1671 bytes.

SHA-256, Git blob IDs and paths are in sources/manifest.json. Both result sets
also retain their own exact source copies. Original line endings were preserved.
The corpus is synthetic. No product code, runtime behavior, archived specification
or hand-labelled expected claims was supplied to either reader.

The shared instruction/schema and initial runtime were frozen before inference
in d4fc5a86129d7d1ae724ff0d9c79bea16c3cef39.
The CPU fallback was frozen in e5fb855 before its first inference.
The instruction and schema remained byte-for-byte unchanged between profiles.

Each document had one independent HTTP inference attempt per profile, with only
the common system instruction/schema and its original document in messages.
There were no automatic inference retries, source-specific prompts, JSON repairs,
quote replacements or cross-document reconciliation.

## Environment and exact identities

WSL exposed AMD Ryzen 7 PRO 7840U, 16 logical CPUs, about 15 GiB RAM,
about 13 GiB initially available RAM and about 952 GiB free filesystem space.
No GPU execution device was exposed. Existing weights were used read-only.

Ollama was not initially running. The existing Docker image reported 0.40.18.
Both containers used image
sha256:1cabd20e1762a7a8444bf4a7110b346d923cd77ab6c97c984434140638c913ec.
Cloud access and pruning were disabled.

| Setting | Initial profile | CPU recovery |
| --- | --- | --- |
| Model | qwen3:4b | qwen2.5:3b |
| Parameters / quantization | 4.0B / Q4_K_M | 3.1B / Q4_K_M |
| Model digest | 359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7 | 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b |
| Thinking | true, required by installed metadata | false |
| Context | 24576 | 8192 |
| Generation ceiling | 12288 tokens | 6144 tokens |
| HTTP timeout | 1800 seconds | 1200 seconds |
| Container | 8 CPUs / 10 GiB | 8 CPUs / 8 GiB |
| Observed memory snapshot | about 5.9 GiB | about 2.3 GiB |

Both used temperature=0, seed=42, num_thread=8, num_batch=128, num_gpu=0,
top_k=1, top_p=1, repeat_penalty=1 and keep_alive=10m.
Full settings, image metadata, model templates and dependency snapshots are saved.
Different profiles changed several runtime factors together. This is a
feasibility recovery, not a controlled model-accuracy comparison.

## Observed results

| Profile / source | Elapsed seconds | Parsed claims | Exact quote matches | Outcome |
| --- | --- | --- | --- | --- |
| Qwen3 / starting-service | 1800.120 | 0 | 0 | Timeout, no response body |
| Qwen3 / network-handover | 38.817 | 0 | 0 | Interrupted by deliberate server stop |
| Qwen3 / connection-catch-up | 0.006 | 0 | 0 | Connection refused after stop |
| Qwen2.5 / starting-service | 580.974 | 27 | 10 | JSON/schema valid; 17 quote failures |
| Qwen2.5 / network-handover | 74.912 | 0 | 0 | Interrupted by deliberate server stop |
| Qwen2.5 / connection-catch-up | 0.005 | 0 | 0 | Connection refused after stop |

The complete Qwen2.5 response ended normally with done_reason=stop.
It evaluated 1490 prompt tokens and generated 4414 tokens.
Ollama reported about 8.354 seconds loading, 31.428 seconds prompt evaluation
and 541.124 seconds generation. The returned envelope is preserved in full.
No claims were reconstructed from incomplete responses.

The strict exact-quote support rate is 10/27, about 37.0%. This is a provenance
check on returned strings and is not precision or recall of the extracted meaning.

A post-hoc diagnostic classified the 17 failures without changing any quote
or strict validation result.

- 13 match only after whitespace/line-break normalization.
- 2 additionally need case normalization.
- 2 still do not match after those transformations.

One of the last two quotations reorders and joins two source sentences.
The other replaces a source semicolon with a period.
posthoc-quote-diagnostics.json keeps each diagnostic classification.
Those normalized diagnostics do not create accepted evidence links.

## Manual inspection and limits

The returned claims preserve participant, speaker, action, object, condition,
result, negation, modality, utterance type, decision status, temporal/scope
qualifiers, quote, unknowns and ambiguities. The format alone does not guarantee
that missing information was treated correctly.

For example, the first claim assigns the document label
“Service conditions, revision 0.2” as participant and speaker, and “26 November”
as a condition. I regard those as likely semantic interpretation problems:
the header does not identify the actor who agreed the conditions, and the date
is not evidently an execution condition. This is an investigator observation,
not a completed expert gold annotation.

The six offline harness tests passed. Saved request/source/response hashes,
source positions and the frozen protocol were checked offline.
The HTML reader supports exact highlighting, errors, raw answers and separate
manual annotations. No systematic semantic accuracy or completeness score was
measured. The result does not establish that the wider research method is
impossible or that either model is universally unsuitable.

## Result locations

Initial failed run — runs/20261130T210331Z-60881a7a.
CPU run — runs/20261130T213556Z-bf44d3c9.

The CPU run's review.html and review.md contain the 27 candidate claims and all
diagnostics. Its starting-service/claims.json is the parsed model output.
The other two document tabs show their preserved unsuccessful attempts.
Each attempt includes source bytes, exact request, response body, metadata,
errors and exception details as available. Empty bodies remain explicitly empty.

INVESTIGATOR_NOTES.md records my reasoning, hypotheses, choices and stopping
decision separately from model output.
Server logs and recovery/stopping-decision files identify controlled effects.
The original Qwen3 UTC timestamps and monotonic elapsed time differ; both are
preserved and the cause is unverified. Durations above use the monotonic clock.

## Reproduction command

The observation is stopped and both experimental model containers were removed.
Existing model stores and the provider mockup remain available.
To explicitly repeat the CPU profile later, from scopus-2026-research run:

    docker compose -f experiments/001-document-reader/ollama-cpu.compose.yaml up -d
    python3 experiments/001-document-reader/cpu_profile.py

The command creates a fresh append-only result directory. It runs the same
three-document batch and can again fail the frozen checks. It does not silently
repair the recorded experiment.

Offline checks do not run the model.

    python3 experiments/001-document-reader/cpu_profile.py --verify experiments/001-document-reader/runs/20261130T213556Z-bf44d3c9
    python3 experiments/001-document-reader/verify.py experiments/001-document-reader/runs/20261130T210331Z-60881a7a
    python3 experiments/001-document-reader/test_reader.py

Formal source links are programmatically derived, with all exact occurrences,
zero-based Unicode and UTF-8 offsets, end-exclusive bounds and one-based lines.
Unknown values and ambiguities remain visible for subsequent human inspection.
