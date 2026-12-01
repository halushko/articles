# Experiment 003 — accumulated source evidence, protocol v1

Preparation gate, 2026-12-01. No inference is authorized by this preparation card.

## Question and scope

Can additional independently sourced passages help interpret a target at a second reading? Measure corrections, persistent errors, degradation and unsupported inferences as well as justified uncertainty. Agreement and confidence do not establish truth. This is a technical, purposively selected two-target pilot, not a statistical estimate or a test of autonomous memory learning.

All nine documents listed in documentation.json at 633b36d879feaae0093a22afbb5b4729fcebd8a6 are copied byte for byte into source/. Their kinds are provenance, not automatic approval of every statement. Experiments 001–002 remain untouched and are protected by preservation-manifest.json. The original hierarchy segmenter vendored in Experiment 002 is reused read-only; normalization must be the identity, otherwise preparation stops. Unicode character and UTF-8 byte ranges are zero-based, end-exclusive; line numbers are one-based. Sentence strings are located sequentially within their original paragraphs. Headings are not memory assertions.

## Conditions and two-pass schedule

A: first independent reading of the fixed target, fixed local context and document provenance. B: another independent call with the exact A payload, including instruction, schema and parameters. C: independent call with the same target and local context, adding only the frozen retrieved source packet. No previous assistant output or conversation state enters B or C; C receives no correction instruction.

Pass 1: A/T01, A/T02. Pass 2: B/T01, C/T01, B/T02, C/T02. No third pass. The memory packet is frozen before A; it is accumulated literal source evidence, not an A-generated interpretation. This deliberate restriction removes answer-dependent selection and confirmation loops. A later study of learned memory requires a new protocol version.

T01 is the front-desk sentence beginning “For the end-of-shift list”, with its entire containing paragraph. T02 is “Sales: Okay, let's take that forward.” in connection-catch-up, with the preceding and containing paragraphs. These were chosen to exercise completion terminology and referential/modal ambiguity, before observing model answers. The same-document context remains fixed even if later paragraphs could clarify it. The pilot cannot establish general performance or causality beyond this selected setting.

## Literal evidence bank

prepared/memory.json contains 198 source sentence records. protocol/memory.schema.json defines term/object surface forms, literal assertion, source, exact quote, status and unresolved links. The literal assertion is deliberately an unchanged excerpt, not an approved fact. Canonical objects, semantic assertion type and approval status remain unknown. Pronoun detection is only a mechanical unresolved-reference hint and is incomplete.

reader_interpretation is null in this pilot. Future populated interpretations must be explicitly marked hypotheses, cite original excerpts and remain separate from literal text; they must never be silently promoted to facts. No interpretation or manual answer is used in retrieval. Source document metadata and its first body paragraph accompany selected quotations to preserve provenance and provisional status. First-paragraph metadata is not an exhaustive authority hierarchy.

## Deterministic additional-source selection

Versioned settings: protocol/selection-v1.json and stopwords-v1.txt; implementation: prepare.py.

1. Query only the target plus its fixed local context. Search Unicode word tokens after NFKC/casefold, length at least three, minus the frozen stoplist. Originals remain unchanged.
2. Search literal sentence records from the fixed corpus; exclude the entire target document. No model output, expected answer, human annotation, translation, synonyms or domain-specific answer dictionary participates.
3. Require two distinct shared tokens. Score the sum of shared-token inverse document frequencies divided by square root of candidate unique-token count. Exact formula and tie order are frozen in selection-v1.json. Document frequency here counts sentence records.
4. Sort descending score, then source path, source character start and record ID. Greedily retain at most two records from distinct documents, with rendered JSON context at most 1,800 UTF-8 bytes. Skip oversized records without truncating quotations. Save every eligible candidate, score, shared terms and selection/skip reason.
5. If none qualifies, save the empty packet and reason; never relax thresholds or call a model to fill it.

This is reproducible lexical retrieval, not relevance ground truth. It may miss aliases, Ukrainian/English equivalents or a crucial contradictory passage. A missed context is a result, not permission for manual rescue. Context selection effects and reading effects cannot be fully separated in this pilot.

## Frozen model and cost ceiling

Use qwen2.5:3b, digest 357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b, Ollama 0.40.18, CPU only. Full options and expected identities are in protocol/settings-v1.json, inherited from Experiment 001 CPU profile except output limit 1,536 and timeout 180 seconds. Temperature 0, seed 42, context 8,192, threads 8, batch 128, GPU 0. No model availability check or generation is performed at this gate. Future runner must verify version/digest and CPU execution before requests; mismatch stops, never substitutes a model.

Six calls maximum; 180 seconds each, hard pilot wall budget 1,200 seconds including setup; no retries. Failed and skipped requests remain records. Maximum generated tokens 9,216. Each prompt is capped at 6,000 UTF-8 bytes, with 256 token template reserve, giving a conservative byte-BPE proxy of 6,256 input tokens and 7,792 including output, below 8,192. This proxy is not a measured tokenizer count: actual counts are unknown until execution, and runtime must reject overflow rather than silently truncate. Aggregate proxy input ceiling 37,536; combined ceiling 46,752. Stop at any budget ceiling; do not chase a failed call.

Report C packet characters/bytes, actual prompt tokens, prompt-evaluation duration and total duration separately; compare C minus paired B costs without calling that delta a precise isolated tokenization measurement. Cache behavior and deterministic decoding limit independence: B reproducing A is not evidence of stubbornness or correctness. Record cold/warm load and cache metadata if available; do not secretly warm up with extra inference.

## Output and validation contract for the later run

The common instruction and reading.schema.json are fixed before inference. Unlike Experiments 001–002, empty claims are valid and output includes reference resolutions and alternatives. This schema/output-budget change prevents direct raw-count comparison with those experiments.

Retain exact request bytes, HTTP status, complete raw response including malformed/failed output, timestamps, wall duration, model/version/digest, load/prompt/evaluation durations, prompt_eval_count and eval_count (null if absent), validation errors and attempt outcome. Never overwrite or repair a failed answer in place.

Validate JSON and schema. For every claim require at least one exact TARGET evidence citation. Resolve each source_id only within that request's supplied target/local/provenance/extra-source map. Find every exact contiguous quote in that declared source fragment, then map all matches to original Unicode and UTF-8 positions and verify byte slices. Reject unknown source IDs, empty/missing quotes, context-only claims, and outside-fragment matches. Citation existence and JSON validity do not prove entailment, actor correctness or truth; those remain manual. Automated context-only detection means missing target evidence, not semantic entailment. Reference/alternative citations receive the same source and quote checks.

## Blinded manual review

manual/source-annotation.json is a blank source-first form, separate from model requests and outputs. An annotator reads originals and records actor, action, condition, negation, modality, referents and evidence sufficiency with quotes/positions; alternatives and unknowns are permitted. Establish acceptable readings before viewing model outputs where feasible. No expected answer is supplied in this preparation.

manual/comparison.json then aligns semantic units across A/B/C manually. Labels: error_corrected; error_persisted; correct_parse_degraded; justified_uncertainty_preserved; unsupported_inference_introduced. Also stable_correct, evidence_supported_resolution, unassessable. Multiple labels may apply to different units. Do not force one-to-one matching or use record count as accuracy. Report unmatched/new/missing units and evidence coverage. Evaluate A→B as repeatability control and A→C alongside B→C; source additions can justify changed uncertainty without showing that A was wrong given its narrower evidence. Classify semantic correctness only after manual review, never from JSON success or repeated wording.

## Versioning and stop gate

Run offline preparation checks using README commands. freeze uses exclusive creation and check compares regenerated bytes. protocol-lock-v1.json hashes protocol, source, code, requests and manual templates; changes require a new protocol version/lock, retaining v1 artifacts and failed attempts. Nothing in this preparation invokes Ollama. Model execution requires a subsequent task after reviewing examples and constraints.
