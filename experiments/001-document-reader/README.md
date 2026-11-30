# Experiment 001 — independent document reading through local Qwen

**Observation stopped.** The final card report is REPORT.md.
The initial Qwen3 request timed out. The CPU recovery produced 27 candidate claims,
with 10 exact quotes and 17 rejected quotes, then was stopped under the user's
rule. Only one document has a complete extracted set. All unsuccessful attempts
are preserved. Investigator interpretation is in INVESTIGATOR_NOTES.md.

To explicitly repeat the final CPU profile later, use ollama-cpu.compose.yaml
and cpu_profile.py. The original configuration below remains available as the
preregistered initial attempt.

This first extraction experiment uses exactly three synthetic documents from
commit 633b36d879feaae0093a22afbb5b4729fcebd8a6. Their original bytes, SHA-256
and Git blob IDs are in sources/. No provider code, runtime results, archived
specification or other documents are supplied to the model.

## Protocol

Each source causes one POST /api/chat. Its messages consist of the common system
instruction/schema and that complete document alone. No preceding document,
few-shot example, hand-labelled answer, process graph or cross-document
reconciliation is part of the request. No automatic retries, JSON repairs,
quote normalizations or content corrections are performed.

protocol/instruction.txt, claims.schema.json and settings.json are frozen in
protocol/lock.json and committed before the first inference request.
Each response is validated against JSON Schema. Every quote is located
programmatically in its own original source using an exact character match.
All occurrences are kept with Unicode character, UTF-8 byte and line positions.
Repeated quotes do not silently select one location.

The model returns participant, speaker, action, object, condition, result,
negation, modality, utterance character, decision status, temporal/scope
qualifiers, exact quote, unknowns and ambiguities. Unknown scalar values are null.
The model's descriptions and classifications remain candidates for human review.
A matching quote does not establish semantic correctness or extraction completeness.

## Runtime and resources

The installed model is qwen3:4b, digest
359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7,
4.0B Q4_K_M. The existing Ollama image is version 0.40.18.
The image is pinned by SHA-256 in ollama.compose.yaml.

The machine exposes a Ryzen 7 PRO 7840U, 16 logical CPUs and about 15 GiB RAM
to WSL, with about 13 GiB initially available. GPU execution was not exposed.
The isolated container is limited to 8 CPUs and 10 GiB. Existing weights are
mounted read-only. Cloud access and pruning are disabled for this container.

The model metadata declares thinking.values=[true]. Thinking is explicitly on
and the full response envelope, including reasoning, is preserved.
Generation uses temperature 0, seed 42, num_ctx 24576, num_predict 12288,
num_thread 8, num_batch 128, num_gpu 0, top_k 1, top_p 1, repeat_penalty 1.
Requests are sequential with keep_alive 10m and timeout 1800 seconds.
The seed and pinned versions support reproducibility without guaranteeing
identical floating-point generation on different hardware.

## Repeat

Run from the scopus-2026-research worktree.

    docker compose -f experiments/001-document-reader/ollama.compose.yaml up -d
    python3 experiments/001-document-reader/run.py

The existing external model volume defaults to articles-llm-process-learning_models.
Set OLLAMA_MODEL_VOLUME to another already populated store if needed.
Its qwen3:4b digest must match the frozen value. No download or replacement is
performed by the runner. Port 11434 is published only on localhost.

The tested Python environment is 3.12.3 with jsonschema 4.10.3.
If jsonschema is absent, install requirements.txt in a dedicated virtual
environment, then run its Python interpreter.

A single source can be selected explicitly.

    python3 experiments/001-document-reader/run.py --document corpus/network-handover.md

Each invocation creates a new timestamp/UUID run directory, including on a
preflight failure. Existing outputs are retained. The command exits 1 when
format/provenance/transport checks fail, while keeping all three attempted
document results. No feedback is sent to Qwen after a validation error.

## Artifacts and manual review

Each document result includes its exact input copy, request.body/request.json,
response.body, parsed response envelope when available, content.txt,
claims.json when parseable, metadata.json and validation.json.
The raw response contains the model's complete answer and thinking.
Metadata includes HTTP status/headers, wall time, token counts/timings, model
identity and source provenance. Run-level snapshots record model metadata,
dependency versions, Git commit and loaded model allocation.

Open runs/<run-id>/review.html in a browser. It is self-contained and works
without an application server. Select a claim to highlight its exact source
quote. Unknown fields and ambiguity alternatives stay visible.
Manual judgements/notes are stored in the browser and can be exported as a
separate JSON artifact. All judgements initially say unreviewed.
review.md provides an alternative readable record.

Offline verification performs no inference and modifies no saved artifact.

    python3 experiments/001-document-reader/verify.py experiments/001-document-reader/runs/<run-id>
    python3 experiments/001-document-reader/test_reader.py

The synthetic transport-failure fixture in the unit tests is kept outside the
experiment's runs/ history and is labelled by the test. It is not model output.

## Ollama references

The official API supports JSON Schema through format and supplies separate
generation metrics. The installed model's metadata determines its thinking
controls. These pages informed the harness configuration.

- [Chat API](https://docs.ollama.com/api/chat)
- [Structured outputs](https://docs.ollama.com/capabilities/structured-outputs)
- [Thinking controls](https://docs.ollama.com/capabilities/thinking)
- [Qwen3 4B model](https://ollama.com/library/qwen3:4b)

The final report and outcome limits are recorded in REPORT.md.
