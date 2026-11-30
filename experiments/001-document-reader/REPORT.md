# Experiment 001 — card report

Status is running. Final observations will be appended after all three responses.
The protocol and source snapshots were frozen at research commit
d4fc5a86129d7d1ae724ff0d9c79bea16c3cef39 before the first inference at
2026-11-30T21:03:31.844Z.

## Objective and boundary

Exercise a domain-independent document reader returning candidate claims,
unknowns and ambiguities, with exact source provenance. This experiment covers
three synthetic source documents. It provides no measured precision, recall,
causal explanation, cross-document agreement or process-model quality.

The model receives the original text and frozen general instruction/schema.
Each document produces one independent request. No product source code,
execution trace, original archived specification or hand-labelled expected
claims are supplied to the model. Output is preserved without correction.

## Reproduction

From the scopus-2026-research worktree execute the following.

    docker compose -f experiments/001-document-reader/ollama.compose.yaml up -d
    python3 experiments/001-document-reader/run.py

The runner verifies the frozen protocol, source hashes, model digest and Ollama
version. A fresh run directory preserves every attempt. A failure yields an
error exit code and retained artifacts.

## Selection and environment

The checked-out base and component branches were fast-forwarded from origin.
The research branch started at 78e9b8c. Sources are exact Git blobs at
633b36d879feaae0093a22afbb5b4729fcebd8a6, with byte copies in sources/corpus.

The existing installation had Ollama Docker images and stored Qwen weights,
but no reachable running server. WSL exposed 16 logical CPUs, about 15 GiB RAM,
about 13 GiB initially available RAM, and about 952 GiB free filesystem space.
No GPU execution device was exposed.

The selected qwen3:4b model is 4.0B Q4_K_M with full digest
359d7dd4bcdab3d86b87d73ac27966f4dbb9f5efdfcc75d34a8764a09474fae7.
Ollama 0.40.18 runs from image
sha256:1cabd20e1762a7a8444bf4a7110b346d923cd77ab6c97c984434140638c913ec.
The dedicated container has 8 CPUs, a 10-GiB limit and read-only existing weights.
Cloud access and pruning are disabled.

The installed model supports thinking=true only. The request records that mode.
Settings include temperature 0, seed 42, num_ctx 24576, num_predict 12288,
num_thread 8, num_batch 128, num_gpu 0, top_k 1, top_p 1 and repeat_penalty 1.
Detailed metadata and all raw responses remain beside the results.

## Validation and review method

JSON Schema checks required fields, types and enumerated utterance classes.
Unknown scalar values use null. Citation matching uses exact original Unicode
text, without case or whitespace normalization. Character and UTF-8 byte offsets
are computed outside the model. Every occurrence of a repeated quote is retained.

A matching citation supports provenance. It does not validate the model's actor,
condition, negation, decision status or interpretation. Manual judgements start
unreviewed and can be saved/exported separately from immutable model results.
The HTML review pairs source highlighting with claim fields, unknowns, ambiguity
alternatives, validation diagnostics and the full response.
