# Experiment 002 — segmentation and claim extraction

Status — the approved six-request technical pilot is complete.
See PILOT_REPORT.md and pilot-runs/20261201T074815Z-6a961ef7.
The original preparation below records the pre-inference inspection gate.
The other 30 prepared requests remain unexecuted.

## Fixed baseline

The input is the exact starting-service.md byte snapshot from Experiment 001,
originating at documentation commit 633b36d879feaae0093a22afbb5b4729fcebd8a6.
The source bytes, quote spelling, punctuation, case and physical line wrapping
are preserved. A header is recorded separately. Body metadata is a paragraph
and remains part of the prepared target set.

The schema and settings are byte-identical copies of Experiment 001 CPU-profile
artifacts. Model qwen2.5:3b, digest
357c53fb659c5076de1d65ccb0b397446227b71a42be9d1603d46168015c9e4b.
Ollama 0.40.18, think=false, temperature=0, seed=42, num_ctx=8192,
num_predict=6144, num_thread=8, num_batch=128, num_gpu=0, top_k=1,
top_p=1, repeat_penalty=1, keep_alive=10m, timeout=1200 seconds.

No engine or model request is needed to prepare or check these artifacts.

## Upstream reuse and exact positions

The standard-library segmenter is vendored unchanged from branch
2026-06-sermentation at commit 32d46b055c4d2dcbf01d92a3c87c3e49971c7328.
vendor/manifest.json records each original path, Git blob and SHA-256.
The original Segmenter, MarkdownRulePartitioner and split_sentences are invoked.
Its process/condition splitting output is retained for audit and is not sent to
the model in either proposed mode.

Two upstream behaviors require an explicit provenance adapter.
- The partitioner normalizes NFKC and line endings. This source is verified to be
  unchanged by that operation. Preparation stops if normalization would change it.
- Sentence fragments inherit their paragraph's source position, and a one-sentence
  paragraph may not receive a separate sentence fragment. The adapter reuses the
  original split_sentences function for every paragraph and finds its unchanged
  output sequentially inside the exact original parent span.

New exact spans are separate from upstream positions. They record zero-based
Unicode character and UTF-8 byte offsets, with end-exclusive bounds and one-based
line numbers. Separators and the heading remain in segmentation.json, enabling
source reconstruction. No whitespace-normalized string is used as source evidence.

## Proposed modes

Paragraph mode — one independent request for each complete body paragraph, with
no extra source context.

Sentence mode — one independent request for each sentence, with the entire
containing paragraph as context. The target sentence is explicitly delimited.
The context may resolve references but does not become an additional target.
Claims about other sentences are outside the extraction scope.
The source quote must lie wholly inside the target in both modes.

The user message carries actual source line breaks between explicit delimiters.
It is not a JSON-encoded document embedded inside the message. Delimiters and
IDs are explicitly excluded from source text.
Each prepared request has two messages, with no previous model answers.

The common instruction is versioned as target-common-v2, and mode instructions
as paragraph-v1 and sentence-context-v1. Experiment 001's instruction is preserved
verbatim. During assembly only its final complete-document wrapper is replaced.
The general extraction guidance, field schema and generation settings are retained.
All differences are inspectable before execution.

## Inspection artifacts

- prepared/segmentation-preview.md — readable paragraphs, sentences and coordinates.
- prepared/segmentation.json — all exact source units, parent links and separators.
- prepared/upstream-blocks.json and upstream-fragments.json — untouched segmenter output.
- prepared/request-examples.md — target/context messages from the two modes.
- prepared/request-examples.json — both full actual API request payloads.
- prepared/requests/ — all prepared requests, with no returned model claims.
- prepared/request-manifest.json — target/context spans, request paths and hashes.
- protocol/lock.json — frozen files, upstream/source commits and request counts.

The examples use the signature/payment paragraph and its second sentence,
whose amount reference illustrates contextual interpretation. This selection is
for inspection only. It does not select a favorable subset for the future batch.

## Important limits to review

- Segmentation changes the supplied context and adds scope instructions. A future
  comparison measures these combined conditions; it cannot isolate segmentation
  boundaries independently from instruction/context changes.
- Headings are recorded but not additional targets. Paragraph requests omit the
  document-wide title and other paragraphs. Missing authority or temporal context
  must remain unknown rather than being reconstructed from another request.
- The unchanged schema requires at least one claim. Empty-target outcomes would
  fail that inherited constraint. No filler claim is authorized to satisfy it.
- The unchanged schema lacks per-field context citations. A target quote alone
  cannot establish that context-derived participant/condition fields are correct.
  Manual review must inspect the containing paragraph.
- A sentence-mode quote can occur in the source and still be invalid if it is
  outside the target span. Future validation must retain this distinction.
- There is no controlled gold annotation or predeclared expected claim count.
  The preparation makes no prediction about improvement over Experiment 001.
- Future execution must preserve raw requests, complete answers, timing and every
  validation failure. A length limit or timeout must remain visible. No automatic
  prompt tuning, quote repair or model switching belongs to this protocol.

## Offline checks

From the scopus-2026-research worktree run:

    python3 experiments/002-segmentation/test_prepare.py
    python3 experiments/002-segmentation/prepare.py --check

The preparation was frozen once with prepare.py --freeze before any model call.
The checked-in artifacts are reproducible without Ollama or network access.
No full-run inference command is provided at this review gate.
