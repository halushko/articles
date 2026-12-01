# Managed reading v1 — one minimal end-to-end pilot

This implements scheduling and candidate bookkeeping, not a process model or semantic truth checking. Input is exactly the nine documents copied byte-for-byte from Experiment 004, ultimately corpus commit 633b36d879feaae0093a22afbb5b4729fcebd8a6. Main document: front-desk.md. No other documents/examples enter the live corpus. Earlier artifacts are protected by preservation.json.

## Frozen decisions before inference

rules.json fixes the system instruction, four question templates, parsers, search/queue rules and ceilings. The system is exactly the user's short instruction. Model/settings are byte-identical to the last plain-reading diagnostic: qwen2.5:3b and its pinned digest, Ollama 0.40.18, CPU only, 512 generated tokens, no format/schema, 180 seconds per request. Runtime identity mismatch stops. No response repair or retry.

core.py reuses the original MarkdownRulePartitioner and split_sentences vendored in Experiment 002. All 198 corpus sentence IDs/text/spans must match Experiment 004. Normalization must leave source text unchanged. Eight main-document body paragraphs, including the metadata paragraph, yield sixteen independent primary tasks in paragraph order: mentions, then actions. Headings are indexed as source blocks but receive no primary task. Paragraph source slices and line wrapping remain unchanged. Paragraph order does not create process order.

The reader is asked for short original expressions, one per line, not a large event card. A lexical parser removes presentation bullets/numbers/category prefixes/balanced quotes; tries exact whole lines first, then comma/semicolon pieces if needed. It does not fix case, line wraps or wording. All raw answers and unmatched pieces remain. Matching source text establishes occurrence only, not role/type correctness. Explicit no-items answers do not force an extraction.

## Observable issue registry

- object_description_unknown: a bounded, non-pronoun literal mention was aligned, but no accepted description relation exists. This is expected from an initial naming task, not evidence that Qwen failed to understand it.
- reference_unbound: a frozen lexical pronoun pattern matches original text in a paragraph with a returned primary answer and no recorded referent binding. Relative/non-anaphoric uses can be false positives.
- reader_reported_insufficiency: one of the frozen insufficiency strings occurs in the answer. This is a lexical observation, not an independent semantic verdict.
- technical_error: HTTP/termination/empty-output or exact-expression alignment error. It is not a claim about comprehension.

Each issue records source position, trigger, completed tasks, reason and current state. Description established/completeness is separate from discovering a mention. All primary matches, candidate descriptions and referents stay semantically unverified. Accepted descriptions remain false even after a followup: a source-linked candidate answer is not automatically a verified description. No entities are merged.

## Explicit routing and search

After the primary pass, select once: earliest source-position reference; earliest source-position eligible object; then earliest remaining eligible issue. At most three followups. No recursive followup/extra pass. Deduplicate exact request payloads without merging the corresponding entities/issues. Insufficiency-only/technical issues without a specific target are retained but do not invent a search target.

Reference route: the selected sentence plus exactly one preceding and following indexed sentence where available, within the same document. Preserve all intervening text/paragraph breaks/headings. Record absent neighbors. The question identifies occurrence and sentence ordinal, not a fragment ID or a suggested referent.

Object route: search original blocks in all nine source documents for case-sensitive exact literal, with Unicode word boundaries. No stemming, case normalization, aliases, translations, learned relevance or expected answers. Keep all matches/positions. Rank: other-document first, non-origin block, descending exact-hit count, source path, original start. For this other-document pilot an object is eligible only if an exact match exists outside the main document; otherwise record no_other_document_exact_hit and retain the issue. Read one top-ranked full source block with the object question. Equal labels imply only a possible link.

Neither route receives previous answers, manual annotation, the registry or hypotheses. Only the original chosen text and one question enter a new independent request. New responses and snapshots append; old answers never change. A selected issue becomes candidate_answer_recorded_unverified, not semantically resolved. Newly reported insufficiency/errors remain open without recursive scheduling.

## Budget, reuse and stop

At most 24 chat requests total, 180 seconds each, 1200 seconds including input checks, setup and cleanup, 512 output tokens each. The planned pilot needs at most 16+3=19 calls. A ten-second reserve is kept for cleanup. On time/request exhaustion retain unexecuted tasks and exact primary-reading frontier. A transport or model/parameter violation stops inference rather than retrying. All primary responses delivered is not semantic completeness.

run.py imports the unchanged transport capture/Docker/metadata helpers from diagnostics/plain-reading-2026-12-01/run_once.py (feb704b); it never invokes that module's main or preflight. The new controller supplies its own short system/templates. It verifies the pinned runtime, saves each complete envelope/content/metrics/error, and stops only the dedicated experimental Ollama container. No warm-up generation.

Offline tests use isolated parsing/routing fixtures, never added to source/ or sent to the model. They check original positions, corpus/primary size, abstention/unmatched handling, both routes, issue separation, budget and plain independent messages.

~~~bash
python3 prototypes/managed-reading-v1/test_core.py
python3 prototypes/managed-reading-v1/prepare_inputs.py
~~~

These only inspect files. The single authorized live pilot uses run.py once and refuses an existing run/ directory. Future re-execution requires a separate task. The final report must distinguish code decisions, Qwen answers and post-run agent judgments. Semantic entity identity, correctness/completeness of descriptions, real pronoun resolution, contradiction/authority checks and process construction are not implemented here.
